"""Validation-only bs1-r1 selection with separate identities and raw proof.

All six original/recovery outcomes remain in the evidence. Only the complete
recovery epoch grid is ranked, using 300 first answers for every successful
candidate. Cancellations block the pack. Publication requires committed code
and terminal lineage, verifies every raw capture and uses the unchanged paired
co-primary tie rule. No cloud request or held-out reader is available here.
"""
from __future__ import annotations

from copy import deepcopy
import argparse
import hashlib
import json
from pathlib import Path
import re
from statistics import fmean

from fsi_ft.evaluate import canonical_hash
from labs.round2.model_identity import training_model_matches
from . import evaluate, recovery_validation as recovery

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ("labs/round3/recovery_select.py", "labs/round3/evaluate.py",
           "labs/round3/recovery_validation.py", "labs/round2/model_identity.py",
           "labs/round3/candidate_lineage.py", "labs/round3/score.py", "harness/fsi_ft/stats.py")
IDENTITY_FIELDS = ("id", "training_file", "validation_file", "created_at", "suffix")
RESOURCE_KIND = "round3-recovery-resource-q80"
CONTINUATION_SOURCE = "labs/round3/validation_resume.py"
CONTINUATION_KEYS = ("continuation_reference", "continuation_segment_reference")


def _continuation_references(candidate):
    """A continuation is an explicit pair, never a fallback for absent proof."""
    present = {key for key in CONTINUATION_KEYS if key in candidate}
    if not present:
        return None
    if present != set(CONTINUATION_KEYS) or candidate.get("status") != "complete":
        raise ValueError("Only a complete candidate may supply both continuation references")
    registration, segment = (candidate[key] for key in CONTINUATION_KEYS)
    for reference in (registration, segment):
        if (not isinstance(reference, dict) or set(reference) != {"path", "sha256"}
                or not isinstance(reference["path"], str)
                or re.fullmatch(r"[a-f0-9]{64}", str(reference["sha256"])) is None):
            raise ValueError("Continuation references need exact paths and file hashes")
    prefix = "evidence/round3/recovery/bs1-r1/validation/" + str(candidate.get("candidate_id")) + "/continuations/"
    match = re.fullmatch(re.escape(prefix) + r"([a-z0-9][a-z0-9-]{2,38})/registration\.json", registration["path"])
    if not match or segment["path"] != prefix + match[1] + "/segment-plan.json":
        raise ValueError("Continuation references must belong to this candidate and the same operation")
    return registration, segment


def _continuation_sources(candidates, root):
    continued = [_continuation_references(candidate) for candidate in candidates]
    if not any(reference is not None for reference in continued):
        return {}
    raw = recovery._committed(root, CONTINUATION_SOURCE)
    return {CONTINUATION_SOURCE: hashlib.sha256(raw).hexdigest()}


def _adapter(contract):
    if contract.get("kind") == RESOURCE_KIND:
        from . import resource_recovery
        resource_recovery.validate_contract(contract)
        return resource_recovery
    recovery._contract(contract)
    return recovery


def _original(admission, terminal, contract, epoch):
    cid = f"{contract['pack']}-e{epoch}-lr03"
    _adapter(contract).validate_original_schemas(admission, contract)
    expected = {"candidate_id": cid, "model": "gpt-oss-20b", "training_type": "global",
                "hyperparameters": {"n_epochs": epoch, "learning_rate_multiplier": .3}}
    initial = admission.get("response", {})
    if (any(admission.get(k) != v for k, v in expected.items())
            or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(initial.get("id", "")))
            or any(not re.fullmatch(r"file-[A-Za-z0-9_-]+", str(admission.get(k, "")))
                   for k in ("training_file", "validation_file"))
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", str(admission.get("suffix", "")))
            or any(initial.get(k) != admission.get(k) for k in ("training_file", "validation_file", "suffix"))
            or any(terminal.get(k) != initial.get(k) for k in IDENTITY_FIELDS)
            or not training_model_matches("gpt-oss-20b", initial.get("model"), terminal.get("model"))):
        raise ValueError("Original terminal history differs from its exact admission: " + cid)
    state = evaluate.require_completed_training(terminal, candidate_id=cid)
    observed = terminal.get("hyperparameters", {})
    if (type(observed.get("n_epochs")) is not int or observed.get("n_epochs") != epoch
            or observed.get("learning_rate_multiplier") != .3):
        raise ValueError("Original terminal epoch/LR differs from its registered request")
    nested = terminal.get("method", {}).get("supervised", {}).get("hyperparameters")
    if nested is not None and nested != observed:
        raise ValueError("Original service hyperparameter representations disagree")
    model = terminal.get("fine_tuned_model")
    expected_model = (r"gpt-oss-20b-\d+\.ft-" + re.escape(initial["id"].removeprefix("ftjob-"))
                      + "-" + re.escape(admission["suffix"]))
    if state == "succeeded" and (not isinstance(model, str) or re.fullmatch(expected_model, model) is None):
        raise ValueError("Original success requires its exact job and suffix model")
    if state == "failed" and model:
        raise ValueError("Failed original cannot supply a model")
    return {"candidate_id": cid, "job_id": initial["id"], "status": state,
            "fine_tuned_model": model, "observed_hyperparameters": deepcopy(observed),
            "terminal_content_sha256": canonical_hash(terminal), "role": "supplementary"}


def validate_terminal_pool(originals, recoveries, contract):
    """Pure metadata validation, never ranking or proof of capture completeness.

    Each mapping is keyed by exact candidate ID with admission and terminal
    objects. The loader below establishes their committed-byte provenance.
    Future ranking must additionally verify 300 raw sample-zero answers per
    successful recovery candidate against its dedicated capture contract.
    """
    adapter = _adapter(contract)
    pack = contract["pack"]
    original_ids = {f"{pack}-e{epoch}-lr03" for epoch in (1, 2, 3)}
    if set(originals) != original_ids or set(recoveries) != set(contract["candidate_ids"]):
        raise ValueError("All three originals and all three recovery outcomes are required")
    original_rows, recovery_rows, original_accounts, recovery_accounts, job_ids = [], [], set(), set(), set()
    for epoch in (1, 2, 3):
        cid = f"{pack}-e{epoch}-lr03"
        for recovery_attempt, key, entries in ((False, cid, originals), (True, cid + "-bs1-r1", recoveries)):
            admission, terminal = entries[key]["admission"], entries[key]["terminal"]
            account = admission.get("account_sha256")
            if not re.fullmatch(r"[a-f0-9]{64}", str(account)):
                raise ValueError("Every terminal history requires an account binding")
            (recovery_accounts if recovery_attempt else original_accounts).add(account)
            if recovery_attempt:
                evaluate.require_completed_training(terminal, candidate_id=key)
                row = adapter.checked_terminal(admission, terminal, contract)
                if row["attempt_id"] != key:
                    raise ValueError("Recovery mapping key differs from its admission")
                row = {**row, "batch_size": 1, "role": "recovery_validation_pool"}
                recovery_rows.append(row)
            else:
                row = _original(admission, terminal, contract, epoch)
                original_rows.append(row)
            if row["job_id"] in job_ids:
                raise ValueError("Two epoch histories name the same service job")
            job_ids.add(row["job_id"])
    if len(original_accounts) != 1 or len(recovery_accounts) != 1:
        raise ValueError("Each original and recovery epoch grid must have exactly one account")
    if contract.get("kind") == RESOURCE_KIND:
        if (original_accounts != {contract["primary_account_sha256"]}
                or recovery_accounts != {contract["target_account_sha256"]}):
            raise ValueError("Original and recovery accounts differ from the committed resource amendment")
    elif original_accounts != recovery_accounts:
        raise ValueError("Original and recovery histories belong to different accounts without a resource amendment")
    trigger = contract.get("oom_trigger")
    if pack != "a-extract":
        key = (trigger or {}).get("candidate_id")
        terminal = originals.get(key, {}).get("terminal", {})
        if (terminal.get("id") != (trigger or {}).get("job_id") or terminal.get("status") != "failed"
                or "out of memory" not in str((terminal.get("error") or {}).get("message", "")).casefold()
                or str((terminal.get("error") or {}).get("message", "")) != trigger.get("error_message")):
            raise ValueError("Conditional recovery trigger differs from the original terminal history")
    value = {"schema_version": 1, "kind": "round3-recovery-terminal-pool", "task": "T83",
             "pack": pack, "contract_sha256": contract["contract_sha256"],
             "selection_pool": "bs1-r1-only", "originals": original_rows, "recoveries": recovery_rows,
             "terminal_grid_complete": True, "capture_proof_complete": False,
             "selection_status": "not_implemented", "heldout_eligible": False,
             "note": "Terminal metadata only. No captured answers, ranking, selected model or gain claimed."}
    if contract.get("kind") == RESOURCE_KIND:
        value.update(resource_amendment_sha256=contract["resource_amendment_sha256"],
                     training_account_sha256=contract["target_account_sha256"])
    return {**value, "pool_sha256": canonical_hash(value)}


def _load_entry(root, folder, references):
    values = {}
    for name in ("intent.json", "submit.json", "status.json"):
        path = folder + "/" + name
        raw = recovery._committed(root, path)
        references[path] = hashlib.sha256(raw).hexdigest()
        values[name] = json.loads(raw)
    admission = values["submit.json"]
    if admission != {**values["intent.json"], "response": admission.get("response")}:
        raise ValueError("Committed terminal history differs from its exact operation intent")
    return {"admission": admission, "terminal": values["status.json"]}


def load_terminal_pool(pack, *, root=ROOT):
    """Read only committed metadata and the frozen Q79 contract's input hashes.

    Missing receipts and source changes stop before any pool is returned.
    This function does not call recover_grid or any admission/hosting code.
    """
    root = Path(root)
    if pack not in evaluate.PACKS:
        raise ValueError("Unknown recovery pack")
    sources = {name: hashlib.sha256(recovery._committed(root, name)).hexdigest() for name in SOURCES}
    references, originals, recoveries = {}, {}, {}
    for epoch in (1, 2, 3):
        cid = f"{pack}-e{epoch}-lr03"
        originals[cid] = _load_entry(root, "evidence/round3/training/" + cid, references)
        recovery_id = cid + "-bs1-r1"
        recoveries[recovery_id] = _load_entry(root, "evidence/round3/recovery/bs1-r1/training/" + recovery_id, references)
    trigger = None
    if pack != "a-extract":
        admitted = [entry["admission"].get("response", {}).get("created_at") for entry in recoveries.values()]
        if any(type(epoch) is not int for epoch in admitted):
            raise ValueError("Conditional recovery must retain exact service admission times")
        from . import candidate_lineage
        trigger = candidate_lineage._oom_trigger(root, pack, min(admitted))
    resource_amendments = {entry["admission"].get("resource_amendment_sha256") for entry in recoveries.values()}
    if len(resource_amendments) != 1:
        raise ValueError("One recovery grid cannot mix resource amendments")
    if resource_amendments != {None}:
        source = "labs/round3/resource_recovery.py"
        sources[source] = hashlib.sha256(recovery._committed(root, source)).hexdigest()
        from . import resource_recovery
        contract = resource_recovery.load_contract(pack, root=root, oom_trigger=trigger)
        if resource_amendments != {contract["resource_amendment_sha256"]}:
            raise ValueError("Recovery admissions differ from the committed resource amendment")
    else:
        contract = recovery.load_contract(pack, root=root, oom_trigger=trigger)
    pool = validate_terminal_pool(originals, recoveries, contract)
    if any(hashlib.sha256(recovery._committed(root, name)).hexdigest() != sha for name, sha in sources.items()):
        raise ValueError("Terminal-pool implementation changed during validation")
    return {"pool": pool, "receipt_sha256": references, "source_sha256": sources,
            "contract": contract, "ranking_performed": False, "published": False}


def candidate_for(pack, epoch, *, root=ROOT, terminal_bundle=None):
    """Load a captured success, or record a genuine training failure only."""
    root = Path(root)
    bundle = load_terminal_pool(pack, root=root) if terminal_bundle is None else terminal_bundle
    cid = recovery.candidate_id(pack, epoch)
    matches = [row for row in bundle["pool"]["recoveries"] if row["attempt_id"] == cid]
    if len(matches) != 1 or bundle["contract"]["pack"] != pack:
        raise ValueError("Recovery candidate is outside the checked terminal pool")
    outcome = matches[0]
    evaluate.require_completed_training(outcome, candidate_id=cid)
    folder = root / "evidence/round3/recovery/bs1-r1/validation" / cid
    target = folder / "candidate.json"
    if outcome["status"] == "succeeded":
        if not target.is_file():
            raise ValueError("Successful recovery has incomplete validation: " + cid)
        value = json.loads(target.read_bytes())
        if value.get("status") != "complete" or value.get("candidate_id") != cid:
            raise ValueError("Successful recovery cannot use a failed or relabelled candidate")
        return value
    relative = f"evidence/round3/recovery/bs1-r1/training/{cid}/status.json"
    reference = {"path": relative, "sha256": bundle["receipt_sha256"][relative]}
    value = evaluate.build_candidate(pack=pack, epochs=epoch, candidate_id=cid,
        job_id=outcome["job_id"], model=None, records=[], responses=[], raw_references=[],
        root=root, status="failed", failure={"type": "TerminalTrainingFailure", "status": "failed"},
        failure_reference=reference)
    evaluate.write_candidate(target, value)
    return value


def select_candidates(candidates, pack, *, root=ROOT, records=None, resamples=2000, seed=42):
    """Rebuild every candidate from its saved first answers before ranking."""
    root = Path(root)
    bundle = load_terminal_pool(pack, root=root)
    contract, pool = bundle["contract"], bundle["pool"]
    adapter = _adapter(contract)
    spec = evaluate.registration(root=root)
    prereg_sha = evaluate._registration_reference(spec, root)
    if (contract["original_preregistration_sha256"] != prereg_sha
            or contract["preregistration_content_sha256"] != canonical_hash(spec)
            or pool["contract_sha256"] != contract["contract_sha256"]):
        raise ValueError("Recovery terminal pool and registration differ")
    if (len(candidates) != 3 or len({c.get("candidate_id") for c in candidates}) != 3
            or {c.get("candidate_id") for c in candidates} != set(contract["candidate_ids"])):
        raise ValueError("Only the complete recovery-only epoch grid may be selected")
    continuation_sources = _continuation_sources(candidates, root)
    records = evaluate.load_validation(pack, spec, root=root) if records is None else records
    if len(records) != 300 or len({r["id"] for r in records}) != 300:
        raise ValueError("Recovery selection needs all 300 registered validation cases")
    for record in records:
        evaluate.check_record(record, validation=True)
        if record["pack"] != pack or record["request_options"] != spec["request_options"][pack]:
            raise ValueError("Recovery selection cases differ from the registered pack/options")
    expected = {row["id"]: row for row in records}
    outcomes = {row["attempt_id"]: row for row in pool["recoveries"]}
    reports, verified, pool_candidates = [], [], []
    primary, second = ("record_exact", "field_f1") if pack.endswith("extract") else ("code_exact", "code_set_f1")
    for candidate in sorted(candidates, key=lambda c: c["epochs"]):
        cid, rows = candidate["candidate_id"], candidate.get("rows", [])
        outcome = outcomes[cid]
        evaluate.require_completed_training(outcome, candidate_id=cid)
        if (candidate.get("pack") != pack or cid != recovery.candidate_id(pack, candidate.get("epochs"))
                or candidate.get("job_id") != outcome["job_id"]
                or candidate.get("model") != outcome.get("fine_tuned_model")
                or candidate.get("batch_size") != 1 or candidate.get("selection_pool") != "bs1-r1-only"
                or candidate.get("amendment_sha256") != contract["amendment_sha256"]
                or candidate.get("recovery_contract_sha256") != contract["contract_sha256"]
                or candidate.get("status") != ("complete" if outcome["status"] == "succeeded" else "failed")):
            raise ValueError("Recovery validation differs from its exact terminal model/recipe")
        if contract.get("kind") == RESOURCE_KIND and (
                candidate.get("resource_amendment_sha256") != contract["resource_amendment_sha256"]
                or candidate.get("training_account_sha256") != contract["target_account_sha256"]
                or candidate.get("training_endpoint_sha256") != contract["target_endpoint_sha256"]
                or candidate.get("training_endpoint_identity_sha256") != contract["target_serving_endpoint_sha256"]):
            raise ValueError("Recovery validation differs from its authorized training resource")
        if candidate["status"] == "complete":
            if (len(rows) != 300 or len({r["id"] for r in rows}) != 300
                    or {r["id"] for r in rows} != set(expected)
                    or any(r.get("binding_sha256") != expected[r["id"]]["binding_sha256"] for r in rows)):
                raise ValueError("Recovery candidate lacks the complete registered first-answer set")
            ordered_records = [expected[r["id"]] for r in rows]
        else:
            if rows:
                raise ValueError("Failed recovery training cannot claim validation answers")
            ordered_records = []
        continuation = _continuation_references(candidate)
        if continuation is not None:
            from . import validation_resume
            rebuilt = validation_resume.build_candidate(*continuation, root=root)
        else:
            rebuilt = evaluate.build_candidate(pack=pack, epochs=candidate["epochs"], candidate_id=cid,
                job_id=candidate["job_id"], model=candidate["model"], records=ordered_records,
                responses=[r["response"] for r in rows], raw_references=[r["raw_reference"] for r in rows],
                preregistration=spec, root=root, status=candidate["status"], failure=candidate.get("failure"),
                capture_plan_reference=candidate.get("capture_plan_reference"), failure_reference=candidate.get("failure_reference"))
        if rebuilt != candidate:
            raise ValueError("Recovery candidate does not reproduce from bound raw first answers")
        verified.append(rebuilt)
        invalid = sum(r["invalid"] for r in rows)
        report = {key: candidate[key] for key in ("candidate_id", "epochs", "learning_rate_multiplier", "job_id", "model", "status", "failure")}
        report.update(batch_size=1, amendment_sha256=contract["amendment_sha256"], validation_n=len(rows),
            invalid_n=invalid, empty_n=sum(r["empty"] for r in rows), request_error_n=sum(r["request_error"] for r in rows),
            eligible=candidate["status"] == "complete" and invalid <= 2,
            primary=fmean(r[primary] for r in rows) if rows else None,
            second=fmean(r[second] for r in rows) if rows else None, candidate_sha256=candidate["candidate_sha256"])
        reports.append(report)
        if contract.get("kind") == RESOURCE_KIND:
            report.update(resource_amendment_sha256=contract["resource_amendment_sha256"],
                          training_account_sha256=contract["target_account_sha256"])
        pool_candidates.append({"attempt_id": cid, "contract_sha256": contract["contract_sha256"],
            "split": "round3/val", "sample_index": 0, "status": candidate["status"],
            "validation_n": len(rows), "invalid_n": invalid})
    adapter.validate_selection_pool(pool_candidates, contract)
    choice = evaluate.rank_verified_candidates(verified, reports, primary=primary, second=second,
        request_options=spec["request_options"][pack], resamples=resamples, seed=seed)
    choice.update(batch_size=1, selection_pool="bs1-r1-only", original_outcomes=pool["originals"])
    if any(hashlib.sha256(recovery._committed(root, name)).hexdigest() != sha
            for name, sha in continuation_sources.items()):
        raise ValueError("Continuation verification implementation changed during selection")
    output = {"schema_version": 1, "kind": "round3-recovery-selection", "task": "T83", "split": "round3/val",
        "preregistration_sha256": prereg_sha, "preregistration_content_sha256": canonical_hash(spec),
        "amendment_sha256": contract["amendment_sha256"], "recovery_contract_sha256": contract["contract_sha256"],
        "terminal_pool_sha256": pool["pool_sha256"], "terminal_receipts": bundle["receipt_sha256"],
        "source_sha256": {**bundle["source_sha256"], **continuation_sources},
        "data_references": {pack: evaluate._data_reference(records)},
        "selections": {pack: choice}, "candidate_references": [{"candidate_id": c["candidate_id"], "sha256": c["candidate_sha256"]} for c in verified],
        "heldout_eligible": choice["status"] == "selected",
        "heldout_requirement": "Commit this selection, calibrate applicable validation gates, then commit the separate evaluation freeze."}
    if contract.get("kind") == RESOURCE_KIND:
        output.update(resource_amendment_sha256=contract["resource_amendment_sha256"],
                      training_account_sha256=contract["target_account_sha256"],
                      training_endpoint_sha256=contract["target_endpoint_sha256"],
                      training_endpoint_identity_sha256=contract["target_serving_endpoint_sha256"])
    return {**output, "selection_sha256": canonical_hash(output)}


def publish(pack, *, root=ROOT, enable_check=None):
    """Publish immutable recovery selection after all metadata/raw checks pass."""
    from . import train
    root = Path(root)
    (train.enabled if enable_check is None else enable_check)(root)
    source_hashes = {name: hashlib.sha256(recovery._committed(root, name)).hexdigest() for name in SOURCES}
    bundle = load_terminal_pool(pack, root=root)
    source_hashes.update(bundle["source_sha256"])
    candidates = [candidate_for(pack, epoch, root=root, terminal_bundle=bundle) for epoch in (1, 2, 3)]
    source_hashes.update(_continuation_sources(candidates, root))
    selection = select_candidates(candidates, pack, root=root)
    if selection["source_sha256"] != source_hashes:
        raise ValueError("Published selection and its implementation snapshot differ")
    if any(hashlib.sha256(recovery._committed(root, name)).hexdigest() != sha for name, sha in source_hashes.items()):
        raise ValueError("Recovery selection implementation changed during publication")
    if load_terminal_pool(pack, root=root)["pool"] != bundle["pool"]:
        raise ValueError("Recovery terminal pool changed during publication")
    target = root / "evidence/round3/recovery/bs1-r1/selection" / (pack + ".json")
    evaluate.write_candidate(target, selection)
    reference = {"path": target.relative_to(root).as_posix(), "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
    receipt = {"task": "T83", "selection_reference": reference, "source_sha256": source_hashes,
        "heldout_opened": False, "selection_pool": "bs1-r1-only", "batch_size": 1}
    evaluate.write_candidate(target.with_name(pack + "-publication.json"), receipt)
    return reference, selection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", choices=evaluate.PACKS, required=True)
    args = parser.parse_args()
    try:
        reference, value = publish(args.pack)
        choice = value["selections"][args.pack]
        print(json.dumps({"task": "T83", "selection_reference": reference, "status": choice["status"],
                          "candidate_id": choice["selected_candidate_id"], "batch_size": 1}))
    except Exception as error:
        print(json.dumps({"task": "T83", "action": "recovery-selection", "error_type": type(error).__name__}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
