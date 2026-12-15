"""Q99's two one-attempt chain completions and their raw-derived scores.

The frozen continuation implementation remains unchanged. Real answers use its
first-dispatch envelopes and the ordinary scorer. The one authorized unknown
dispatch uses a separate typed row, never a fabricated response envelope.
"""
from __future__ import annotations

from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from copy import deepcopy
import json
import math
from pathlib import Path
from statistics import fmean
import time

from fsi_ft.clients import TOKEN_SCOPE, make_client
from fsi_ft.data import _has_secret, hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, stamp
from labs.lab01.evaluate import SerialTokenCredential
from labs.round2 import infer
from labs.round2.scoped_eval import public_safe
from labs.round2.scoped_host import ScopedCliCredential
from . import candidate_lineage, capture as original, evaluate
from . import validation_chain as chain, validation_resume as frozen

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "labs/round3/validation_chain_capture.py"
KIND = chain.KIND
paths, load = chain.paths, chain.load
checked, reference = frozen.checked, frozen.reference
sanitized_failure = frozen.sanitized_failure
SLOT_KEYS = ("sample_index", "ordinal", "record_id", "binding_sha256")
OPERATIONS = {"a-extract-e2-lr03-bs1-r1": "a-extract-e2-cont3",
              "b-extract-e1-lr03-bs1-r1": "b-extract-e1-cont3"}
UNKNOWN_CID = "b-extract-e1-lr03-bs1-r1"
UNKNOWN_OPERATION = "b-extract-e1-cont1"
UNKNOWN_SLOT = {"sample_index": 0, "ordinal": 85,
    "record_id": "b-extract-r3val-0085",
    "binding_sha256": "9ea9059c7c172ad47bc20074203c295e6c16b94994ef8955fc2cf98526bc6fb5"}
UNKNOWN_PATH = ("evidence/round3/recovery/bs1-r1/validation/" + UNKNOWN_CID
    + "/continuations/" + UNKNOWN_OPERATION + "/lifecycle/Q99-unknown-dispatch-closure.json")


def _operation(value):
    if (value.get("kind") != KIND or value.get("task") != "T83"
            or OPERATIONS.get(value.get("candidate_id")) != value.get("operation_id")):
        raise ValueError("Only the two exact Q99 chain operations are supported")


def _missing(value):
    _operation(value)
    return [{key: slot[key] for key in SLOT_KEYS} for slot in value["slots"] if slot["source"] == "new"]


def _old_identities(value, root):
    refs = {}
    for slot in value["slots"]:
        if slot["source"] != "new":
            ref = slot["plan_reference"]
            if slot["origin"] in refs and refs[slot["origin"]] != ref:
                raise ValueError("An origin has more than one immutable plan")
            refs[slot["origin"]] = ref
    if set(refs) != {"original", "cont1"}:
        raise ValueError("Q99 requires both preserved deployment incarnations")
    return {origin: checked(ref, root)["identity"] for origin, ref in refs.items()}


def _host_binding(value, registration_ref, identity, intent, root):
    from . import measurement_host
    old = _old_identities(value, root)
    capacity = 400 if value["candidate_id"].startswith("a-") else 200
    deadline = intent.get("delete_by_epoch")
    if (intent.get("task") != "T83" or intent.get("operation_id") != value["operation_id"]
            or intent.get("role") != "validation" or intent.get("validation_reference") != registration_ref
            or intent.get("candidate_id") != value["candidate_id"] or intent.get("pack") != value["pack"]
            or intent.get("model", {}).get("name") != value["model"]
            or identity.get("model", {}).get("name") != value["model"]
            or identity.get("model", {}).get("format") != "OpenAI-OSS"
            or identity.get("deployment") != intent.get("name") or not identity.get("created_at")
            or identity.get("sku") != intent.get("sku")
            or identity.get("sku", {}).get("capacity") != capacity
            or any(identity.get("deployment") == item.get("deployment") for item in old.values())
            or any(not identity.get(key) or identity.get(key) != intent.get(key)
                   or any(identity.get(key) != item.get(key) for item in old.values())
                   for key in ("account_sha256", "endpoint_sha256", "tenant_sha256"))
            or intent.get("workload", {}).get("requests") != value["remaining_requests"]
            or type(intent.get("workload", {}).get("message_bytes_ceiling")) is not int
            or intent["workload"]["message_bytes_ceiling"] < value["minimum_message_bytes_ceiling"]
            or intent.get("latest_delete_by_epoch") != value["latest_delete_by_epoch"]
            or type(deadline) not in (int, float) or not math.isfinite(deadline)
            or deadline > value["latest_delete_by_epoch"]
            or intent.get("delete_by") != measurement_host.date(deadline)):
        raise ValueError("Q99 segment host differs from its exact fresh bounded lifecycle")


def bind_host(settings, registration_ref, *, root=ROOT, identity_reader=None):
    """Bind an already admitted host to exactly the never-dispatched slots."""
    from . import measurement_host
    root = Path(root)
    value = load(registration_ref, root=root, settings=settings)
    _operation(value)
    identity = (identity_reader or measurement_host.identity)(settings, value["operation_id"], root=root)
    _, host_public = measurement_host.paths(value["operation_id"], root=root)
    host_ref = reference(host_public / "intent.json", root)
    intent = checked(host_ref, root, committed=True)
    _host_binding(value, registration_ref, identity, intent, root)
    plan = {"schema_version": 1, "kind": KIND + "-segment", "task": "T83",
        "candidate_id": value["candidate_id"], "operation_id": value["operation_id"], "pack": value["pack"],
        "job_id": value["job_id"], "model": value["model"], "registration_reference": registration_ref,
        "registration_sha256": value["registration_sha256"], "identity": identity,
        "options": value["request_options"], "host_intent_reference": host_ref,
        "delete_by": intent["delete_by"], "delete_by_epoch": intent["delete_by_epoch"], "slots": _missing(value)}
    _, public = paths(value["candidate_id"], value["operation_id"], root=root)
    public_safe(plan, settings)
    evaluate.write_candidate(public / "segment-plan.json", plan)
    return reference(public / "segment-plan.json", root)


def _segment(value, segment_ref, root):
    from . import measurement_host
    root = Path(root)
    _operation(value)
    _, public = paths(value["candidate_id"], value["operation_id"], root=root)
    registration_ref = reference(public / "registration.json", root)
    plan = checked(segment_ref, root, expected=(public / "segment-plan.json").relative_to(root).as_posix(), committed=True)
    expected = {"schema_version": 1, "kind": KIND + "-segment", "task": "T83",
        "candidate_id": value["candidate_id"], "operation_id": value["operation_id"], "pack": value["pack"],
        "job_id": value["job_id"], "model": value["model"], "registration_reference": registration_ref,
        "registration_sha256": value["registration_sha256"], "options": value["request_options"], "slots": _missing(value)}
    if any(plan.get(key) != item for key, item in expected.items()):
        raise ValueError("Q99 segment differs from its exact registered missing set")
    _, host_public = measurement_host.paths(value["operation_id"], root=root)
    intent = checked(plan.get("host_intent_reference"), root,
        expected=(host_public / "intent.json").relative_to(root).as_posix(), committed=True)
    _host_binding(value, registration_ref, plan.get("identity", {}), intent, root)
    if any(plan.get(key) != intent.get(key) for key in ("delete_by", "delete_by_epoch")):
        raise ValueError("Q99 segment changes the immutable host deadline")
    return plan


def _journal_files(local, public):
    """Include all entries, so unexpected extensions cannot hide a dispatch."""
    result = []
    for base in (local, public):
        for index in (0, 1):
            for kind in ("intents", "responses"):
                directory = base / f"sample{index}" / kind
                for path in directory.iterdir() if directory.exists() else ():
                    if not path.is_file() or path.suffix != ".json":
                        raise ValueError("Unexpected entry in a Q99 dispatch journal")
                    result.append(path)
    return result


def new_journals(plan, records, local, public, *, complete=False):
    _journal_files(local, public)
    frozen.new_journals(plan, records, local, public, complete=complete)


def _dependencies(value, *refs):
    files = {}
    for entries in (value["artifact_files"], value["source_hashes"], *({r["path"]: r["sha256"]} for r in refs)):
        for name, digest in entries.items():
            if name in files and files[name] != digest:
                raise ValueError("Conflicting Q99 dependency hashes")
            files[name] = digest
    return files


def _capture(settings, registration_ref, segment_ref, *, root=ROOT, concurrency=4,
             client=None, identity_reader=None, enable_check=enabled):
    """One invocation, one call per never-dispatched slot, zero SDK retries."""
    from . import measurement_host
    root = Path(root)
    if type(concurrency) is not int or not 1 <= concurrency <= 4:
        raise ValueError("Concurrency must be one to four")
    enable_check(root)
    proof = chain.verify_registration(registration_ref, root=root, settings=settings)
    value, records = proof["registration"], proof["records"]
    plan = _segment(value, segment_ref, root)
    local, public = paths(value["candidate_id"], value["operation_id"], root=root)
    candidate_local, _ = original.paths(value["candidate_id"], root=root)
    identity_reader = identity_reader or measurement_host.identity
    dependencies = _dependencies(value, registration_ref, segment_ref, plan["host_intent_reference"])
    with infer.file_lock(candidate_local / "capture.lock"), ExitStack() as stack:
        # Even a failed pre-dispatch attempt cannot silently acquire a new run.
        if (_journal_files(local, public) or any((base / "capture-attempt.json").exists() for base in (local, public))):
            raise ValueError("Q99 capture already attempted; verify or reconcile, never capture again")
        attempt = {"task": "T83", "kind": KIND + "-attempt", "candidate_id": value["candidate_id"],
            "operation_id": value["operation_id"], "registration_reference": registration_ref,
            "segment_reference": segment_ref, "at": stamp(), "automatic_retry": False}
        infer.write_once(local / "capture-attempt.json", attempt)
        frozen.exact_archive(local / "capture-attempt.json", public / "capture-attempt.json")
        _, estimate = frozen._spend(value, plan, records, root)
        if client is None:
            credential = SerialTokenCredential(ScopedCliCredential(settings), settings.tenant_id, TOKEN_SCOPE)
            credential.get_token(TOKEN_SCOPE, tenant_id=settings.tenant_id)
            client = stack.enter_context(make_client(settings, timeout=120, max_retries=0, credential=credential))
        pacer = infer.QuotaPacer(plan["identity"]["rate_limits"], local / "pacing.json")
        by_id = {record["id"]: record for record in records}

        def before(record):
            pacer.acquire({"messages": record["messages"], "options": plan["options"]})
            enable_check(root)
            if time.time() >= plan["delete_by_epoch"]:
                raise TimeoutError("Q99 fixed host deadline reached")
            for name, digest in dependencies.items():
                if hash_file(root / name) != digest:
                    raise ValueError("Q99 dependency changed before dispatch")
            if identity_reader(settings, value["operation_id"], root=root) != plan["identity"]:
                raise ValueError("Q99 deployment incarnation changed before dispatch")

        def one(slot):
            record = by_id[slot["record_id"]]
            name = canonical_hash(frozen.contract(record, slot["sample_index"], plan)) + ".json"
            directory = local / f"sample{slot['sample_index']}"
            intent = directory / "intents" / name
            if intent.exists() or (directory / "responses" / name).exists():
                raise ValueError("A dispatched Q99 slot cannot be skipped or requested again")
            try:
                answer, raw = original.sample_once(record, slot["sample_index"], plan, directory,
                    before_call=lambda: before(record), call=lambda request: infer._capture(client, request))
            finally:
                if intent.exists():
                    public_safe(json.loads(intent.read_bytes()), settings)
                    frozen.exact_archive(intent, public / f"sample{slot['sample_index']}/intents" / name)
            public_safe(answer, settings)
            target = public / f"sample{slot['sample_index']}/responses" / raw.name
            frozen.exact_archive(raw, target)
            print(json.dumps({"operation_id": value["operation_id"], "sample_index": slot["sample_index"],
                "record_id": slot["record_id"], "captured": True}), flush=True)
            return reference(target, root)

        pending, refs, slots = deque(), [], iter(plan["slots"])
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            try:
                for _ in range(concurrency):
                    slot = next(slots, None)
                    if slot is not None:
                        pending.append(pool.submit(one, slot))
                while pending:
                    refs.append(pending.popleft().result())
                    slot = next(slots, None)
                    if slot is not None:
                        pending.append(pool.submit(one, slot))
            finally:
                for future in pending:
                    future.cancel()
        new_journals(plan, records, local, public, complete=True)
        receipt = {"task": "T83", "kind": KIND + "-capture", "registration_reference": registration_ref,
            "segment_reference": segment_ref, "attempt_reference": reference(public / "capture-attempt.json", root),
            "n": len(refs), "raw_references": refs, "planning_estimate_usd": estimate, "complete": True,
            "model_requests_retried": 0}
        evaluate.write_candidate(public / "segment-receipt.json", receipt)
        return receipt


def capture(settings, registration_ref, segment_ref, *, root=ROOT, **kwargs):
    """The fixed outer launcher records diagnostics and owns failure cleanup."""
    return _capture(settings, registration_ref, segment_ref, root=root, **kwargs)


def score_closure(record, closure, closure_reference):
    """Apply Q99's error disposition without inventing any service response."""
    evaluate.check_record(record, validation=True)
    slot = closure.get("slot")
    disposition = closure.get("scoring_disposition", {})
    if (closure.get("kind") != "round3-validation-dispatch-closure" or closure.get("task") != "T83"
            or closure.get("candidate_id") != UNKNOWN_CID or closure.get("operation_id") != UNKNOWN_OPERATION
            or closure.get("decision_id") != "Q99" or closure.get("permitted_successor_operation_id") != "b-extract-e1-cont2"
            or slot != UNKNOWN_SLOT or record["id"] != slot["record_id"]
            or record["binding_sha256"] != slot["binding_sha256"] or record["pack"] != "b-extract"
            or closure_reference != chain.CLOSURE_REFERENCE or closure_reference.get("path") != UNKNOWN_PATH
            or closure.get("closure_sha256") != canonical_hash({k: v for k, v in closure.items() if k != "closure_sha256"})
            or closure.get("permanent") is not True or closure.get("request_replay_permitted") is not False
            or closure.get("excluded_from_missing_set") is not True or closure.get("counts_as_filled_grid_position") is not True
            or closure.get("disposition") != "dispatched, outcome and usage unknown"
            or any(closure.get(key, "absent") is not None for key in ("service_response", "service_response_reference",
                "service_usage", "service_latency_seconds", "service_finish_reason"))
            or any(disposition.get(key) != expected for key, expected in
                   {"kind": "decision-authorized-error", "invalid": 1, "request_error": 1, "empty": 0, "answer_credit": 0}.items())):
        raise ValueError("Only the exact Q99 unknown dispatch may receive a closure score")
    values = evaluate.score_item(None, record["gold"])
    for key in evaluate.METRICS:
        if key in values:
            values[key] = 0.0
    values.update(record_exact=0.0, strict_field_f1=0.0, parsed=False)
    values["rows_f1"] = {key: 0.0 for key in values.get("rows_f1", {})}
    result = {**deepcopy(record), **values, "evidence_kind": "dispatch_closure", "prediction": None,
        "invalid": 1, "request_error": 1, "empty": 0, "schema_valid": False,
        "response": None, "service_response": None, "response_sha256": None, "raw_reference": None,
        "service_usage": None, "service_latency_seconds": None, "service_finish_reason": None,
        "closure_reference": deepcopy(closure_reference), "closure_sha256": closure["closure_sha256"],
        "closure_slot": deepcopy(slot), "origin_operation_id": UNKNOWN_OPERATION,
        "scoring_basis": "Q99 decision-authorized error; no observed model answer"}
    result["row_sha256"] = canonical_hash(result)
    return result


def check_rows(rows, *, closure=None, closure_reference=None, validation=True):
    """Ordinary rows retain the frozen checker; the closure rebuilds separately."""
    if not rows or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Nonempty unique case IDs are required")
    closures = 0
    for row in rows:
        if row.get("evidence_kind") != "dispatch_closure":
            if row.get("evidence_kind") not in (None, "service_response"):
                raise ValueError("Unknown scored evidence kind")
            evaluate._check_row(row, validation=validation)
            continue
        closures += 1
        if closure is None or closure_reference is None:
            raise ValueError("A closure row requires the separately verified Q99 receipt")
        record = {key: row[key] for key in (*evaluate.BINDING_KEYS, "binding_sha256")}
        if row != score_closure(record, closure, closure_reference):
            raise ValueError("Saved closure score differs from its exact Q99 disposition")
    if closures > 1 or len({(r["pack"], r["split"], r["source_sha256"]) for r in rows}) != 1:
        raise ValueError("Rows contain multiple closures or different dataset bindings")


def summarize(rows, *, closure=None, closure_reference=None):
    check_rows(rows, closure=closure, closure_reference=closure_reference)

    def one(items):
        vectors = evaluate._metric_vectors(items)
        result = {"n": len(items), "metrics": {k: fmean(v) for k, v in vectors.items()},
            "metric_n": {k: len(v) for k, v in vectors.items()}, "invalid_n": sum(r["invalid"] for r in items),
            "empty_n": sum(r["empty"] for r in items), "request_error_n": sum(r["request_error"] for r in items),
            "service_response_n": sum(r.get("response") is not None for r in items),
            "dispatch_closure_n": sum(r.get("evidence_kind") == "dispatch_closure" for r in items)}
        telemetry = {}
        for key in ("prompt_tokens", "completion_tokens", "total_tokens", "latency_seconds"):
            values = [(r.get("response") or {}).get(key) for r in items]
            known = [v for v in values if type(v) in (int, float) and math.isfinite(v) and v >= 0]
            telemetry[key] = {"known_n": len(known), "unknown_n": len(values) - len(known),
                "sum_known": sum(known) if known else None, "mean_known": fmean(known) if known else None}
        result["measured_telemetry"] = telemetry
        return result

    return {"overall": one(rows), "by_subtask": {
        sub: one([r for r in rows if r["subtask"] == sub]) for sub in sorted({r["subtask"] for r in rows})}}


def verify(registration_ref, segment_ref, *, root=ROOT, settings=None):
    """Reconstruct 600 outcomes from all three raw incarnations, with no call."""
    root = Path(root)
    retained = chain.verify_registration(registration_ref, root=root, settings=settings)
    value, records = retained["registration"], retained["records"]
    plan = _segment(value, segment_ref, root)
    local, public = paths(value["candidate_id"], value["operation_id"], root=root)
    new_journals(plan, records, local, public, complete=True)
    outcomes = {(item["slot"]["sample_index"], item["slot"]["ordinal"]): item for item in retained["retained_outcomes"]}
    if len(outcomes) != len(retained["retained_outcomes"]):
        raise ValueError("Retained Q99 outcomes overlap")
    rows, provenance = {0: [], 1: []}, []
    closure, closure_ref = None, None
    for slot in value["slots"]:
        index, ordinal = slot["sample_index"], slot["ordinal"]
        record = records[ordinal]
        if slot["record_id"] != record["id"] or slot["binding_sha256"] != record["binding_sha256"]:
            raise ValueError("Q99 outcome changes its registered case binding")
        if slot["source"] == "new":
            name = canonical_hash(frozen.contract(record, index, plan)) + ".json"
            raw_ref = reference(public / f"sample{index}/responses" / name, root)
            intent_ref = reference(public / f"sample{index}/intents" / name, root)
            response = frozen.envelope_check(checked(raw_ref, root), record, index, plan, filename=name)
            item = {"evidence_kind": "service_response", "response": response, "raw_reference": raw_ref,
                "intent_reference": intent_ref, "plan_reference": segment_ref,
                "identity_sha256": canonical_hash(plan["identity"]), "closure_reference": None}
        else:
            item = outcomes[(index, ordinal)]
            if item["slot"] != slot or item["record"] != record:
                raise ValueError("Retained Q99 outcome differs from its registered slot")
        if item["evidence_kind"] == "dispatch_closure":
            if closure is not None or item.get("response") is not None or item.get("raw_reference") is not None:
                raise ValueError("Q99 permits one closure and no synthetic response")
            closure, closure_ref = item["closure"], item["closure_reference"]
            row = score_closure(record, closure, closure_ref)
            raw_ref = None
        elif item["evidence_kind"] == "service_response":
            response = item["response"]
            raw_ref = {**item["raw_reference"], "response_sha256": canonical_hash(response)}
            row = evaluate.score_response(record, response, raw_ref)
        else:
            raise ValueError("Unexpected Q99 outcome kind")
        rows[index].append(row)
        provenance.append({**slot, "evidence_kind": item["evidence_kind"], "raw_reference": raw_ref,
            "intent_reference": item["intent_reference"], "plan_reference": item["plan_reference"],
            "identity_sha256": item["identity_sha256"], "closure_reference": item.get("closure_reference")})
    if (len(value["slots"]) != 600 or len({(s["sample_index"], s["ordinal"]) for s in value["slots"]}) != 600
            or any(len(rows[index]) != 300 for index in (0, 1))
            or (closure is not None) != (value["candidate_id"] == UNKNOWN_CID)):
        raise ValueError("Q99 requires exactly 600 unique outcomes and its candidate's exact closure count")
    for index in (0, 1):
        check_rows(rows[index], closure=closure, closure_reference=closure_ref)
    identities = {**retained["plans"], "new": plan}
    incarnations = []
    for origin in ("original", "cont1", "new"):
        slots = [p for p in provenance if ("new" if p["source"] == "new" else p["origin"]) == origin]
        identity = identities[origin]["identity"]
        incarnations.append({"source": origin, "identity": identity, "identity_sha256": canonical_hash(identity),
            "n": len(slots), "service_response_n": sum(p["evidence_kind"] == "service_response" for p in slots),
            "dispatch_closure_n": sum(p["evidence_kind"] == "dispatch_closure" for p in slots)})
    return {"task": "T83", "kind": KIND + "-verified", "candidate_id": value["candidate_id"],
        "registration_reference": registration_ref, "segment_reference": segment_ref, "complete": True,
        "samples": rows, "provenance": provenance, "n": 600, "service_response_n": 600 - int(closure is not None),
        "dispatch_closure_n": int(closure is not None), "incarnations": incarnations, "incarnation_count": 3,
        "registration": value, "preregistration": retained["preregistration"], "records": records,
        "closure": closure, "closure_reference": closure_ref}


def build_candidate(registration_ref, segment_ref, *, root=ROOT, settings=None):
    proof = verify(registration_ref, segment_ref, root=root, settings=settings)
    value, spec, records = proof["registration"], proof["preregistration"], proof["records"]
    rows = proof["samples"][0]
    result = {"schema_version": 1, "task": "T83", "candidate_id": value["candidate_id"],
        "pack": value["pack"], "epochs": value["epochs"], "learning_rate_multiplier": .3,
        "job_id": value["job_id"], "model": value["model"], "status": "complete", "failure": None,
        "preregistration_sha256": value["preregistration_sha256"], "preregistration_content_sha256": canonical_hash(spec),
        "capture_plan_reference": value["old_plan_reference"], "continuation_reference": registration_ref,
        "continuation_segment_reference": segment_ref, "training_reference": value["training_reference"],
        "failure_reference": None, "request_options": value["request_options"], "rows": rows,
        "rows_sha256": canonical_hash(rows), "data_reference": evaluate._data_reference(records),
        "summary": summarize(rows, closure=proof["closure"], closure_reference=proof["closure_reference"]),
        "batch_size": 1, "selection_pool": "bs1-r1-only", "validation_evidence_kind": KIND,
        "original_candidate_id": value["lineage"]["original_candidate_id"],
        "amendment_sha256": value["lineage"]["amendment_sha256"],
        "recovery_contract_sha256": value["lineage"]["recovery_contract_sha256"],
        "provenance_sha256": canonical_hash(proof["provenance"]),
        "closure_reference": proof["closure_reference"], "service_response_n": proof["service_response_n"],
        "dispatch_closure_n": proof["dispatch_closure_n"]}
    result.update({key: value["lineage"][key] for key in candidate_lineage.resource_keys(value["lineage"])})
    result["candidate_sha256"] = canonical_hash(result)
    return result
