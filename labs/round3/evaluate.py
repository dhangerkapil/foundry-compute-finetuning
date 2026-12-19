"""Offline round-3 validation, selection and paired scoring.

Only ``load_validation`` opens dataset items, and it cannot open a held-out
split. Held-out capture code may pass already bound records to the pure
scoring/comparison functions. A first request error or empty final is never
replaced. Selection and workflow calibration accept validation records only.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import fmean

from jsonschema import Draft202012Validator

from fsi_ft.evaluate import canonical_hash, parse_json_object
from fsi_ft.stats import paired_bootstrap
from labs.round3.score import canon, score_item

ROOT = Path(__file__).resolve().parents[2]
PACKS = ("a-extract", "a-code", "b-extract", "b-code")
SPLIT = "round3/val"
EXPECTED_N = 300
BINDING_KEYS = ("id", "pack", "split", "subtask", "messages", "gold", "schema",
                "source_sha256", "schema_sha256", "request_options")
METRICS = ("record_exact", "field_f1", "field_precision", "field_recall", "value_f1",
           "strict_field_f1", "code_exact", "code_set_f1", "primary_accuracy",
           "invalid", "empty", "request_error")
CAPTURE_SOURCES = ("labs/round3/capture.py", "labs/round3/evaluate.py", "labs/round3/score.py",
                   "labs/round3/host.py", "labs/round2/infer.py", "harness/fsi_ft/clients.py",
                   "labs/round3/candidate_lineage.py")
RECOVERY_CAPTURE_SOURCES = (*CAPTURE_SOURCES, "labs/round3/recovery_validation.py")
RESOURCE_CAPTURE_SOURCES = (*RECOVERY_CAPTURE_SOURCES, "labs/round3/resource_recovery.py")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def registration(value=None, *, root=ROOT):
    if value is None:
        value = json.loads((root / "evidence/round3/preregistration.json").read_text(encoding="utf-8"))
    if (value.get("task") != "T83" or set(value.get("inputs", {})) != set(PACKS)
            or value.get("epochs") != [1, 2, 3]
            or value.get("learning_rate_multiplier") != 0.3
            or value.get("selection", {}).get("n_per_pack") != EXPECTED_N):
        raise ValueError("Unexpected round-3 validation registration")
    for pack in PACKS:
        expected = {"reasoning_effort": "medium" if pack.endswith("extract") else "high",
                    "max_completion_tokens": 8192, "temperature": 1}
        if value.get("request_options", {}).get(pack) != expected:
            raise ValueError("Request options differ from the inherited fixed recipe")
    return value


def _path(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Reference escapes this repository")
    return path


def _checked(root, relative, expected):
    path = _path(root, relative)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Registered input hash changed: " + relative)
    return raw


def _lines(raw):
    return [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]


def binding(record):
    """Bind every input, prompt, answer, schema and request setting in one case."""
    return canonical_hash({key: record[key] for key in BINDING_KEYS})


def check_record(record, *, validation=False):
    if record.get("pack") not in PACKS or not isinstance(record.get("id"), str) or not record["id"]:
        raise ValueError("Invalid case identity")
    if validation and record.get("split") != SPLIT:
        raise ValueError("Selection and calibration may read validation only")
    if ([m.get("role") for m in record.get("messages", [])] != ["system", "user"]
            or not all(isinstance(m.get("content"), str) for m in record["messages"])
            or not isinstance(record.get("gold"), dict) or not isinstance(record.get("schema"), dict)):
        raise ValueError("A case requires frozen system/user messages, object gold and schema")
    if record.get("binding_sha256") != binding(record):
        raise ValueError("Case binding changed")
    Draft202012Validator.check_schema(record["schema"])
    if list(Draft202012Validator(record["schema"]).iter_errors(record["gold"])):
        raise ValueError("Gold does not satisfy the bound schema")


def load_validation(pack, preregistration=None, *, root=ROOT, split=SPLIT):
    """Load all 300 registered validation cases. No train/test/sealed route."""
    if split != SPLIT or pack not in PACKS:
        raise ValueError("Only a known pack's round3/val split can be loaded")
    spec = registration(preregistration, root=root)
    inp = spec["inputs"][pack]
    directory = f"data/packs/{pack}/round3"
    raw = {name: _checked(root, directory + "/" + name, inp["hashes"][name])
           for name in ("val.jsonl", "val.meta.jsonl", "manifest.json")}
    scorer = "labs/round3/score.py"
    if scorer in spec.get("source_bindings", {}):
        _checked(root, scorer, spec["source_bindings"][scorer])
    chats, metas = _lines(raw["val.jsonl"]), _lines(raw["val.meta.jsonl"])
    if len(chats) != EXPECTED_N or len(metas) != EXPECTED_N or inp["sizes"]["val"] != EXPECTED_N:
        raise ValueError("Exactly 300 validation cases are required")
    manifest = json.loads(raw["manifest.json"])
    if (manifest.get("generator_version") != inp["generator_version"]
            or manifest.get("pack") != pack
            or any(manifest["sha256"].get(name) != inp["hashes"][name]
                   for name in ("val.jsonl", "val.meta.jsonl"))):
        raise ValueError("Manifest differs from registration")
    source = canonical_hash({name: inp["hashes"][name] for name in raw})
    records, schemas = [], {}
    for chat, meta in zip(chats, metas, strict=True):
        if meta.get("pack") != pack or meta.get("split") != "r3-val":
            raise ValueError("Metadata is not this pack's validation split")
        messages = chat.get("messages", [])
        if [m.get("role") for m in messages] != ["system", "user", "assistant"]:
            raise ValueError("Unexpected validation chat roles")
        if json.loads(messages[2]["content"]) != meta["target"]:
            raise ValueError("Assistant gold differs from metadata")
        subtask = meta["subtask"]
        if subtask not in inp["subtask_counts"]["val"]:
            raise ValueError("Unregistered subtask")
        if subtask not in schemas:
            relative = f"data/schemas/round3/{pack}.{subtask}.schema.json"
            schema_raw = _path(root, relative).read_bytes()
            schemas[subtask] = (json.loads(schema_raw), hashlib.sha256(schema_raw).hexdigest())
        schema, schema_sha = schemas[subtask]
        record = {"id": meta["id"], "pack": pack, "split": SPLIT, "subtask": subtask,
                  "messages": messages[:2], "gold": meta["target"], "schema": schema,
                  "source_sha256": source, "schema_sha256": schema_sha,
                  "request_options": spec["request_options"][pack]}
        record["binding_sha256"] = binding(record)
        check_record(record, validation=True)
        records.append(record)
    if len({r["id"] for r in records}) != EXPECTED_N:
        raise ValueError("Duplicate validation IDs")
    if dict(Counter(r["subtask"] for r in records)) != inp["subtask_counts"]["val"]:
        raise ValueError("Validation subtask composition changed")
    return records


def score_response(record, response, raw_reference=None):
    """Score one first final answer; a request error earns no answer credit."""
    check_record(record)
    if not isinstance(response.get("output"), str):
        raise ValueError("Raw response must preserve a text output, including empty text")
    if response.get("attempts", 1) != 1 or response.get("sdk_max_retries", 0) != 0:
        raise ValueError("Only the registered first answer may be scored")
    error = response.get("error") is not None
    empty = not error and not response["output"].strip()
    pred = None if error else parse_json_object(response["output"])
    valid = isinstance(pred, dict) and not list(Draft202012Validator(record["schema"]).iter_errors(pred))
    values = score_item(pred, record["gold"])
    if not valid:
        values["record_exact"] = 0.0
        for key in ("code_exact", "primary_accuracy"):
            if key in values:
                values[key] = 0.0
    row = {**record, **values, "prediction": pred, "invalid": int(not valid),
           "empty": int(empty), "request_error": int(error), "schema_valid": bool(valid),
           "strict_field_f1": values["field_f1"] if valid else 0.0,
           "response_sha256": canonical_hash(response), "response": response,
           "raw_reference": raw_reference}
    row["row_sha256"] = canonical_hash(row)
    return row


def _check_row(row, *, validation=False):
    check_record(row, validation=validation)
    payload = {k: v for k, v in row.items() if k != "row_sha256"}
    if row.get("row_sha256") != canonical_hash(payload):
        raise ValueError("Scored row changed")
    rebuilt = score_response(row, row["response"], row.get("raw_reference"))
    for key in (*METRICS, "parsed", "prediction", "rows_f1", "schema_valid", "response_sha256"):
        if row.get(key) != rebuilt.get(key):
            raise ValueError("Saved score differs from its first raw answer")


def _rows(rows, *, validation=False):
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Nonempty unique case IDs are required")
    for row in rows:
        _check_row(row, validation=validation)
    if len({(r["pack"], r["split"], r["source_sha256"]) for r in rows}) != 1:
        raise ValueError("Rows must share a pack, split and dataset binding")


def _metric_vectors(rows):
    vectors = {key: [float(r[key]) for r in rows] for key in METRICS if all(key in r for r in rows)}
    row_keys = sorted({key for r in rows for key in r.get("rows_f1", {})})
    for key in row_keys:
        vectors["rows_f1." + key] = [float(r["rows_f1"][key]) for r in rows if key in r.get("rows_f1", {})]
    if any(not math.isfinite(v) or not 0 <= v <= 1 for values in vectors.values() for v in values):
        raise ValueError("A metric is outside [0,1]")
    return vectors


def summarize(rows):
    _rows(rows)
    def one(items):
        vectors = _metric_vectors(items)
        return {"n": len(items), "metrics": {k: fmean(v) for k, v in vectors.items()},
                "metric_n": {k: len(v) for k, v in vectors.items()},
                "invalid_n": sum(r["invalid"] for r in items),
                "empty_n": sum(r["empty"] for r in items),
                "request_error_n": sum(r["request_error"] for r in items)}
    return {"overall": one(rows), "by_subtask": {
        sub: one([r for r in rows if r["subtask"] == sub]) for sub in sorted({r["subtask"] for r in rows})}}


def compare_rows(base, tuned, *, resamples=2000, seed=42):
    """Pure paired statistics per pack/subtask; does not load any dataset."""
    _rows(base)
    _rows(tuned)
    index = {r["id"]: r for r in tuned}
    if set(index) != {r["id"] for r in base}:
        raise ValueError("Paired case IDs differ")
    tuned = [index[r["id"]] for r in base]
    for a, b in zip(base, tuned, strict=True):
        if a["binding_sha256"] != b["binding_sha256"]:
            raise ValueError("Paired input, gold, schema, prompt or options differ")
        if set(a.get("rows_f1", {})) != set(b.get("rows_f1", {})):
            raise ValueError("Paired row-metric definitions differ")
    def one(before, after):
        left, right = _metric_vectors(before), _metric_vectors(after)
        if set(left) != set(right):
            raise ValueError("Paired metric definitions differ")
        return {key: paired_bootstrap(left[key], right[key], n_resamples=resamples, seed=seed,
                                     higher_is_better=key not in {"invalid", "empty", "request_error"})
                for key in left}
    return {"pack": base[0]["pack"], "split": base[0]["split"], "n": len(base),
            "overall": one(base, tuned), "by_subtask": {
                sub: one([r for r in base if r["subtask"] == sub], [r for r in tuned if r["subtask"] == sub])
                for sub in sorted({r["subtask"] for r in base})},
            "scope": "Nominal descriptive paired intervals; no multiplicity adjustment"}


def _data_reference(records):
    if not records or len({(r["pack"], r["split"], r["source_sha256"]) for r in records}) != 1:
        raise ValueError("A data reference must describe one complete dataset contract")
    return {"pack": records[0]["pack"], "split": SPLIT, "n": len(records),
            "source_sha256": records[0]["source_sha256"],
            "case_bindings_sha256": canonical_hash(sorted((r["id"], r["binding_sha256"]) for r in records)),
            "schema_sha256": {r["subtask"]: r["schema_sha256"] for r in records},
            "prompt_sha256": canonical_hash(sorted({canonical_hash(r["messages"][0]) for r in records}))}


def _registration_reference(spec, root):
    path = _path(root, "evidence/round3/preregistration.json")
    raw = path.read_bytes()
    if json.loads(raw) != spec:
        raise ValueError("Passed registration differs from its published bytes")
    return hashlib.sha256(raw).hexdigest()


def _training_evidence(root, cid, pack, epochs, job_id, prereg_sha, *, reference=None):
    if cid.endswith("-bs1-r1"):
        from . import candidate_lineage
        checked = candidate_lineage.checked_training(cid, root=root, require_success=False)
        refs, admission, status = checked["training_references"], checked["admission"], checked["status"]
        if (cid != f"{pack}-e{epochs}-lr03-bs1-r1"
                or admission.get("original_preregistration_sha256") != prereg_sha
                or admission.get("response", {}).get("id") != job_id
                or status.get("id") != job_id or (reference is not None and reference != refs)):
            raise ValueError("Recovery training candidate or bound terminal evidence changed")
        return refs, admission, status
    refs, values = {}, {}
    for kind, filename in (("admission", "submit.json"), ("status", "status.json")):
        relative = f"evidence/round3/training/{cid}/{filename}"
        if reference is None:
            raw = _path(root, relative).read_bytes()
        else:
            if reference.get(kind, {}).get("path") != relative:
                raise ValueError("Training reference names a different candidate")
            raw = _checked(root, relative, reference[kind]["sha256"])
        refs[kind] = {"path": relative, "sha256": hashlib.sha256(raw).hexdigest()}
        values[kind] = json.loads(raw)
    admission, status = values["admission"], values["status"]
    if (admission.get("task") != "T83" or admission.get("candidate_id") != cid
            or admission.get("pack") != pack or admission.get("preregistration_sha256") != prereg_sha
            or admission.get("hyperparameters") != {"n_epochs": epochs, "learning_rate_multiplier": 0.3}
            or admission.get("response", {}).get("id") != job_id or status.get("id") != job_id):
        raise ValueError("Training candidate, epochs, job or registration lineage differs")
    return refs, admission, status


def require_completed_training(terminal, *, candidate_id):
    """Fail closed on interrupted grids before candidate ranking.

    This policy was added after the initial and bs1-r1 admissions, before
    validation or selection. Cancellation is not evidence that an epoch's
    training recipe failed. Every cancellation blocks its pack, even if a
    terminal payload also contains a model. A later attempt requires a
    prospective amendment; dropping that epoch is never a selection rule.
    The recovery selector must apply this same check to its bound terminal
    receipt, while keeping cancelled jobs in the historical audit evidence.
    """
    state = terminal.get("status")
    if state in {"cancelled", "canceled"}:
        raise ValueError("Training grid not completed: operational cancellation "
                         "(including operational deadline); selection blocked: " + candidate_id)
    if state not in {"succeeded", "failed"}:
        raise ValueError("Training grid not completed: " + candidate_id)
    return state


def _capture_plan(reference, *, root, cid, pack, epochs, job_id, model, records, spec, prereg_sha,
                  training_reference=None):
    recovered = cid.endswith("-bs1-r1")
    folder = "evidence/round3/" + ("recovery/bs1-r1/" if recovered else "") + "validation/"
    relative = folder + cid + "/plan.json"
    if not isinstance(reference, dict) or reference.get("path") != relative:
        raise ValueError("Candidate needs its own published capture-plan reference")
    plan = json.loads(_checked(root, relative, reference.get("sha256")))
    expected = {"task": "T83", "candidate_id": cid, "pack": pack, "split": SPLIT,
                "job_id": job_id, "model": model, "preregistration_sha256": prereg_sha,
                "options": spec["request_options"][pack],
                "records_sha256": canonical_hash([r["binding_sha256"] for r in records])}
    if any(plan.get(key) != value for key, value in expected.items()):
        raise ValueError("Capture plan differs from candidate/model/job/data/registration")
    identity = plan.get("identity", {})
    if (not isinstance(identity, dict) or identity.get("model", {}).get("name") != model
            or not isinstance(identity.get("deployment"), str) or not identity["deployment"]
            or not re.fullmatch(r"[a-f0-9]{40}", str(plan.get("preregistration_commit", "")))):
        raise ValueError("Capture plan has no exact model/deployment/registration-commit identity")
    hashes = plan.get("source_hashes", {})
    resource_amended = recovered and plan.get("resource_amendment_sha256") is not None
    source_names = RESOURCE_CAPTURE_SOURCES if resource_amended else RECOVERY_CAPTURE_SOURCES if recovered else CAPTURE_SOURCES
    if set(hashes) != set(source_names):
        raise ValueError("Capture plan must bind all capture/scoring implementation bytes")
    for source, expected_sha in hashes.items():
        _checked(root, source, expected_sha)
    refs, admission, status = _training_evidence(root, cid, pack, epochs, job_id, prereg_sha,
                                                 reference=training_reference)
    require_completed_training(status, candidate_id=cid)
    if recovered:
        from . import candidate_lineage
        lineage = candidate_lineage.checked_training(cid, root=root, require_success=True)["lineage"]
        resource_keys = candidate_lineage.resource_keys(lineage)
        if (resource_amended != bool(resource_keys)
                or any(plan.get(key) != lineage[key] for key in resource_keys)
                or (resource_keys and (identity.get("account_sha256") != lineage["training_account_sha256"]
                                      or identity.get("endpoint_sha256") != lineage["training_endpoint_identity_sha256"]))):
            raise ValueError("Recovery capture resource differs from its committed training authorization")
        if (any(plan.get(key) != lineage[key] for key in
                ("batch_size", "amendment_sha256", "recovery_contract_sha256", "preregistration_commit"))
                or plan.get("training_summary_sha256") != refs["summary"]["sha256"]):
            raise ValueError("Recovery capture plan differs from its batch, amendment or terminal summary")
    if (plan.get("training_admission_sha256") != refs["admission"]["sha256"]
            or plan.get("training_status_sha256") != refs["status"]["sha256"]
            or (not recovered and admission.get("preregistration_commit") != plan["preregistration_commit"])
            or status.get("status") != "succeeded" or status.get("fine_tuned_model") != model):
        raise ValueError("Capture plan differs from successful training/model evidence")
    return plan, refs


def _raw_reference(reference, response, root, record, plan):
    """Verify saved validation raw bytes; never open a held-out response path."""
    if not isinstance(reference, dict) or reference.get("response_sha256") != canonical_hash(response):
        raise ValueError("Every validation answer needs a bound raw reference")
    relative = reference.get("path", "")
    cid = plan["candidate_id"]
    suffix = ("recovery/bs1-r1/" if cid.endswith("-bs1-r1") else "") + "validation/" + cid + "/"
    allowed = ("outputs/round3/" + suffix, "evidence/round3/" + suffix)
    if not isinstance(relative, str) or not relative.startswith(allowed):
        raise ValueError("Raw references must remain in round-3 validation folders")
    resolved = _path(root, relative)
    if not any(resolved.is_relative_to((root / prefix).resolve()) for prefix in allowed):
        raise ValueError("Raw reference escapes the validation folder")
    raw = _checked(root, relative, reference.get("sha256"))
    envelope = json.loads(raw)
    actual = envelope.get("response")
    if canonical_hash(actual) != reference["response_sha256"]:
        raise ValueError("Raw file does not contain the referenced first answer")
    contract = envelope.get("contract", {})
    expected_contract = {"plan_sha256": canonical_hash(plan), "record_id": record["id"],
        "source_sha256": record["source_sha256"], "binding_sha256": record["binding_sha256"],
        "sample_index": 0, "messages": record["messages"], "options": record["request_options"],
        "deployment": plan["identity"]["deployment"], "identity_sha256": canonical_hash(plan["identity"])}
    if contract != expected_contract:
        raise ValueError("Raw response request differs from its validation case")
    if (response.get("sample_index") != 0 or type(response.get("sample_index")) is not int
            or response.get("sample_id") != canonical_hash(contract)
            or envelope.get("response_sha256") != canonical_hash(response)):
        raise ValueError("Primary validation requires the exact first sample-zero response")


def build_candidate(*, pack, epochs, job_id, model, records, responses, raw_references,
                    preregistration=None, root=ROOT, status="complete", failure=None,
                    capture_plan_reference=None, failure_reference=None, candidate_id=None):
    """Build a content-bound candidate; complete means all 300 first answers."""
    spec = registration(preregistration, root=root)
    if pack not in PACKS or type(epochs) is not int or epochs not in spec["epochs"]:
        raise ValueError("Candidate is outside the registered grid")
    if status not in {"complete", "failed"}:
        raise ValueError("Only terminal candidate outcomes may be recorded")
    if not isinstance(job_id, str) or not job_id.startswith("ftjob-"):
        raise ValueError("Candidate needs its admitted job ID")
    if status == "complete" and (not model or len(records) != EXPECTED_N):
        raise ValueError("Complete candidate needs its model and all 300 validation cases")
    if status == "failed" and not failure:
        raise ValueError("Failed candidates need an explicit failure receipt")
    if len(records) != len(responses) or len(records) != len(raw_references):
        raise ValueError("Every recorded first answer requires its case and raw reference")
    prereg_sha = _registration_reference(spec, root)
    original_id = f"{pack}-e{epochs}-lr03"
    cid = original_id if candidate_id is None else candidate_id
    if cid not in {original_id, original_id + "-bs1-r1"}:
        raise ValueError("Candidate ID and registered epoch differ")
    plan = None
    if status == "complete":
        plan, training_reference = _capture_plan(capture_plan_reference, root=root, cid=cid, pack=pack,
            epochs=epochs, job_id=job_id, model=model, records=records, spec=spec, prereg_sha=prereg_sha)
    else:
        if records or capture_plan_reference is not None:
            raise ValueError("Failed training candidate cannot claim validation responses")
        training_reference, _, terminal = _training_evidence(root, cid, pack, epochs, job_id, prereg_sha)
        require_completed_training(terminal, candidate_id=cid)
        if (failure_reference != training_reference["status"]
                or terminal.get("status") != "failed"):
            raise ValueError("Failed candidate needs its exact terminal training failure receipt")
    rows = []
    for record, response, reference in zip(records, responses, raw_references, strict=True):
        check_record(record, validation=True)
        if record["pack"] != pack or record["request_options"] != spec["request_options"][pack]:
            raise ValueError("Candidate case/options differ from registration")
        _raw_reference(reference, response, root, record, plan)
        rows.append(score_response(record, response, reference))
    if rows:
        _rows(rows, validation=True)
    candidate = {"schema_version": 1, "task": "T83", "candidate_id": cid,
                 "pack": pack, "epochs": epochs, "learning_rate_multiplier": 0.3,
                 "job_id": job_id, "model": model, "status": status, "failure": failure,
                 "preregistration_sha256": prereg_sha, "preregistration_content_sha256": canonical_hash(spec),
                 "capture_plan_reference": capture_plan_reference,
                 "training_reference": training_reference, "failure_reference": failure_reference,
                 "request_options": spec["request_options"][pack], "rows": rows,
                 "rows_sha256": canonical_hash(rows),
                 "data_reference": _data_reference(records) if records else None,
                 "summary": summarize(rows) if rows else None}
    if cid.endswith("-bs1-r1"):
        from . import candidate_lineage
        checked = candidate_lineage.checked_training(cid, root=root, require_success=status == "complete")
        candidate.update({key: checked["lineage"][key] for key in
                          ("batch_size", "amendment_sha256", "recovery_contract_sha256")})
        candidate.update({key: checked["lineage"][key] for key in candidate_lineage.resource_keys(checked["lineage"])})
        candidate["original_candidate_id"] = original_id
        candidate["selection_pool"] = "bs1-r1-only"
    candidate["candidate_sha256"] = canonical_hash(candidate)
    return candidate


def write_candidate(path, candidate):
    """Immutable receipt publication; an identical re-run is a no-op."""
    path = Path(path)
    encoded = json.dumps(candidate, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != candidate:
            raise ValueError("A published candidate/selection cannot be replaced")
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(encoded)
    return path


def rank_verified_candidates(group, reports, *, primary, second, request_options, resamples=2000, seed=42):
    """Pure unchanged paired tie rule, after the caller verifies raw evidence.

    This helper grants no publication or held-out authority. Both original and
    recovery selectors must verify the complete three-epoch pool before use.
    """
    if (len(group) != 3 or len(reports) != 3 or {c["epochs"] for c in group} != {1, 2, 3}
            or {r["candidate_id"] for r in reports} != {c["candidate_id"] for c in group}):
        raise ValueError("Ranking requires the complete verified epoch grid")
    eligible = [r for r in reports if r["eligible"]]
    best = sorted(eligible, key=lambda r: (-r["primary"], -r["second"], r["epochs"], r["candidate_id"]))
    compatible = []
    if best:
        by_id = {c["candidate_id"]: c for c in group}
        best_rows = by_id[best[0]["candidate_id"]]["rows"]
        for report in eligible:
            candidate_rows = by_id[report["candidate_id"]]["rows"]
            candidate_index = {r["id"]: r for r in candidate_rows}
            intervals = {key: paired_bootstrap([r[key] for r in best_rows],
                [candidate_index[r["id"]][key] for r in best_rows], n_resamples=resamples, seed=seed)
                for key in (primary, second)}
            report["paired_delta_to_point_best"] = intervals
            report["within_both_intervals"] = all(v["ci_low"] <= 0 <= v["ci_high"] for v in intervals.values())
            if report["within_both_intervals"]:
                compatible.append(report)
    chosen = sorted(compatible, key=lambda r: (r["epochs"], -r["primary"], -r["second"], r["learning_rate_multiplier"], r["candidate_id"]))
    return {"status": "selected" if chosen else "fallback_required",
        "selected_candidate_id": chosen[0]["candidate_id"] if chosen else None,
        "point_best_candidate_id": best[0]["candidate_id"] if best else None,
        "co_primary_metrics": [primary, second], "runs": reports,
        "selected": chosen[0] if chosen else None, "request_options": request_options,
        "note": "Validation-only exploratory ranking; no held-out gain is implied"}


def select_candidates(candidates, preregistration=None, *, root=ROOT, records_by_pack=None,
                      resamples=2000, seed=42):
    """Select independently in each supplied pack, after its e1/e2/e3 grid ends.

    This initial selector admits LR 0.3 only. A no-eligible result requires the
    registered, costed LR 0.1 amendment; it never relaxes the invalid gate.
    """
    spec = registration(preregistration, root=root)
    prereg_sha = _registration_reference(spec, root)
    if not candidates or len({c["candidate_id"] for c in candidates}) != len(candidates):
        raise ValueError("Candidate IDs must be nonempty and unique")
    packs = sorted({c["pack"] for c in candidates})
    if any(pack not in PACKS for pack in packs):
        raise ValueError("Unknown candidate pack")
    output = {"task": "T83", "split": SPLIT, "preregistration_sha256": prereg_sha,
              "preregistration_content_sha256": canonical_hash(spec),
              "data_references": {}, "selections": {}, "candidate_references": [],
              "implementation_sha256": {relative: digest(ROOT / relative) for relative in
                  ("labs/round3/evaluate.py", "labs/round3/score.py", "harness/fsi_ft/stats.py")}}
    for pack in packs:
        records = (records_by_pack[pack] if records_by_pack is not None else load_validation(pack, spec, root=root))
        if len(records) != EXPECTED_N or len({r["id"] for r in records}) != EXPECTED_N:
            raise ValueError("Selection requires the complete validation split")
        for record in records:
            check_record(record, validation=True)
            if record["pack"] != pack or record["request_options"] != spec["request_options"][pack]:
                raise ValueError("Expected validation cases differ from the registered pack/options")
        expected = {r["id"]: r["binding_sha256"] for r in records}
        reference = _data_reference(records)
        output["data_references"][pack] = reference
        group = [c for c in candidates if c["pack"] == pack]
        if len(group) != 3 or {c["epochs"] for c in group} != {1, 2, 3}:
            raise ValueError("Wait for the complete registered e1/e2/e3 grid")
        primary, second = ("record_exact", "field_f1") if pack.endswith("extract") else ("code_exact", "code_set_f1")
        reports, eligible = [], []
        for candidate in group:
            if (candidate.get("candidate_sha256") != canonical_hash({k: v for k, v in candidate.items() if k != "candidate_sha256"})
                    or candidate.get("rows_sha256") != canonical_hash(candidate["rows"])
                    or candidate.get("preregistration_sha256") != prereg_sha
                    or candidate.get("preregistration_content_sha256") != canonical_hash(spec)
                    or candidate.get("request_options") != spec["request_options"][pack]
                    or candidate.get("learning_rate_multiplier") != 0.3
                    or candidate.get("status") not in {"complete", "failed"}):
                raise ValueError("Candidate receipt, registration or outcome changed")
            rows = candidate["rows"]
            cid = f"{pack}-e{candidate['epochs']}-lr03"
            if candidate["candidate_id"] != cid:
                raise ValueError("Candidate ID and registered epoch differ")
            if candidate["status"] == "complete":
                plan, _ = _capture_plan(candidate.get("capture_plan_reference"), root=root, cid=cid, pack=pack,
                    epochs=candidate["epochs"], job_id=candidate["job_id"], model=candidate["model"],
                    records=records, spec=spec, prereg_sha=prereg_sha,
                    training_reference=candidate.get("training_reference"))
            else:
                if rows or candidate.get("capture_plan_reference") is not None:
                    raise ValueError("Failed training candidate cannot claim validation responses")
                refs, _, terminal = _training_evidence(root, cid, pack, candidate["epochs"],
                    candidate["job_id"], prereg_sha, reference=candidate.get("training_reference"))
                require_completed_training(terminal, candidate_id=cid)
                if (candidate.get("failure_reference") != refs["status"]
                        or terminal.get("status") != "failed"):
                    raise ValueError("Failed candidate lacks its exact terminal failure receipt")
            if rows:
                _rows(rows, validation=True)
                if any(r["id"] not in expected or r["binding_sha256"] != expected[r["id"]] for r in rows):
                    raise ValueError("Candidate used a different validation contract")
                for row in rows:
                    _raw_reference(row["raw_reference"], row["response"], root, row, plan)
            complete = candidate["status"] == "complete"
            if complete and (len(rows) != EXPECTED_N or candidate["data_reference"] != reference):
                raise ValueError("Complete candidate is missing registered validation cases")
            if not complete and not candidate.get("failure"):
                raise ValueError("Failed candidate lacks its failure receipt")
            invalid = sum(r["invalid"] for r in rows)
            report = {key: candidate[key] for key in ("candidate_id", "epochs", "learning_rate_multiplier", "job_id", "model", "status", "failure")}
            report.update(validation_n=len(rows), invalid_n=invalid, empty_n=sum(r["empty"] for r in rows),
                          request_error_n=sum(r["request_error"] for r in rows), eligible=complete and invalid <= 2,
                          primary=fmean(r[primary] for r in rows) if rows else None,
                          second=fmean(r[second] for r in rows) if rows else None,
                          candidate_sha256=candidate["candidate_sha256"])
            reports.append(report)
            output["candidate_references"].append({"candidate_id": candidate["candidate_id"], "sha256": candidate["candidate_sha256"]})
            if report["eligible"]:
                eligible.append(report)
        output["selections"][pack] = rank_verified_candidates(group, reports, primary=primary, second=second,
            request_options=spec["request_options"][pack], resamples=resamples, seed=seed)
    output["selection_sha256"] = canonical_hash(output)
    return output


def _known(value):
    if value is None or isinstance(value, str) and value.strip().upper() == "UNKNOWN":
        return False
    if isinstance(value, dict):
        return all(_known(v) for v in value.values())
    if isinstance(value, list):
        return all(_known(v) for v in value)
    return True


def agreement_signal(samples):
    """Two independent first samples must agree in complete, known valid JSON."""
    if len(samples) != 2:
        raise ValueError("Agreement requires exactly two registered samples")
    for row in samples:
        _check_row(row)
    if samples[0]["binding_sha256"] != samples[1]["binding_sha256"]:
        raise ValueError("Agreement samples belong to different cases")
    if ({r["response"].get("sample_index") for r in samples} != {0, 1}
            or any(not isinstance(r["response"].get("sample_id"), str) or not r["response"]["sample_id"] for r in samples)
            or samples[0]["response"]["sample_id"] == samples[1]["response"]["sample_id"]):
        raise ValueError("Agreement requires independently journalled samples 0 and 1")
    return int(all(r["schema_valid"] and _known(r["prediction"]) for r in samples)
               and canon(samples[0]["prediction"]) == canon(samples[1]["prediction"]))


def workflow_case(*, case_id, split, workflow_id, role, samples_by_step, joint_correct,
                  rules_allow_release, escalation):
    """Bind explicit workflow truth and model steps; never infer linked gold."""
    if not samples_by_step or any(type(v) is not bool for v in (joint_correct, rules_allow_release, escalation)):
        raise ValueError("Workflow correctness, rule release and escalation must be explicit booleans")
    signals = [agreement_signal(samples) for samples in samples_by_step.values()]
    signal = all(signals)
    row = {"id": case_id, "split": split, "workflow_id": workflow_id, "role": role,
           "step_bindings": {step: [r["row_sha256"] for r in samples] for step, samples in samples_by_step.items()},
           "agreement": bool(signal), "joint_correct": joint_correct,
           "rules_allow_release": rules_allow_release, "escalation": escalation,
           "eligible": bool(signal and rules_allow_release and not escalation)}
    if any(sample["split"] != split for samples in samples_by_step.values() for sample in samples):
        raise ValueError("Workflow step split differs from its case")
    row["case_sha256"] = canonical_hash(row)
    return row


def _workflow_rows(rows):
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Workflow cases must be nonempty and unique")
    if len({(r["workflow_id"], r["role"], r["split"]) for r in rows}) != 1:
        raise ValueError("Calibrate/apply separately for every workflow, role and split")
    for row in rows:
        if (row.get("case_sha256") != canonical_hash({k: v for k, v in row.items() if k != "case_sha256"})
                or row["eligible"] != (row["agreement"] and row["rules_allow_release"] and not row["escalation"])):
            raise ValueError("Workflow case changed")


def calibrate_gate(rows, *, expected_ids):
    """One fixed 99% empirical gate. Validation only; no threshold search."""
    _workflow_rows(rows)
    if rows[0]["split"] != SPLIT:
        raise ValueError("Workflow calibration may use round3/val only")
    ids = list(expected_ids)
    if len(ids) != len(set(ids)) or set(ids) != {r["id"] for r in rows}:
        raise ValueError("Calibration requires every declared workflow validation case")
    eligible = [r for r in rows if r["eligible"]]
    correct = sum(r["joint_correct"] for r in eligible)
    precision = correct / len(eligible) if eligible else None
    gate = {"workflow_id": rows[0]["workflow_id"], "role": rows[0]["role"], "calibration_split": SPLIT,
            "calibration_n": len(rows), "calibration_sha256": canonical_hash(rows),
            "validation_ids_sha256": canonical_hash(sorted(ids)), "eligible_n": len(eligible),
            "joint_correct_n": correct, "precision": precision, "target_precision": 0.99,
            "accept_agreement": precision is not None and precision >= 0.99,
            "signal": "Two independent valid known complete JSON answers agree; rules allow release; no escalation",
            "note": "Empirical validation precision is not a population guarantee"}
    gate["gate_sha256"] = canonical_hash(gate)
    return gate


def apply_gate(rows, gate):
    """Apply a frozen gate unchanged; held-out outcomes cannot change it."""
    _workflow_rows(rows)
    if (gate.get("gate_sha256") != canonical_hash({k: v for k, v in gate.items() if k != "gate_sha256"})
            or gate.get("calibration_split") != SPLIT or gate.get("target_precision") != 0.99
            or gate.get("workflow_id") != rows[0]["workflow_id"] or gate.get("role") != rows[0]["role"]
            or type(gate.get("accept_agreement")) is not bool):
        raise ValueError("Gate is changed, uncalibrated or belongs to another workflow/role")
    n, correct = gate.get("eligible_n"), gate.get("joint_correct_n")
    if (type(n) is not int or type(correct) is not int or not 0 <= correct <= n <= gate.get("calibration_n", -1)
            or gate.get("precision") != (correct / n if n else None)
            or gate["accept_agreement"] != (n > 0 and correct / n >= 0.99)):
        raise ValueError("Gate decision differs from its frozen validation counts")
    accepted = [r for r in rows if gate["accept_agreement"] and r["eligible"]]
    correct = sum(r["joint_correct"] for r in accepted)
    precision = correct / len(accepted) if accepted else None
    coverage = len(accepted) / len(rows)
    return {"n": len(rows), "accepted_n": len(accepted), "correct_accepted_n": correct,
            "coverage": coverage, "precision": precision, "target_precision": 0.99,
            "observed_target_met": precision is not None and precision >= 0.99,
            "straight_through_at_fixed_precision": coverage if precision is not None and precision >= 0.99 else 0.0,
            "gate_sha256": gate["gate_sha256"],
            "note": "Frozen validation gate applied unchanged; observed precision is not guaranteed"}
