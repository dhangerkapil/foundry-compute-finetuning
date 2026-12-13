"""Offline contract checks for one batch-size-one T83 technical recovery pilot.

    python -m labs.round3.recover_train check

This module has NO upload, submit, cancel, collector or live guard entrypoint.
Execution stays disabled until a separate finite exact-ID guard and journalled
admission/collection implementation are independently tested and reviewed.

The separate committed pilot-amendment.json must contain task T83,
action recover_batch1_pilot, decision {by: copilot, question_id: Q79},
original_candidate_id, attempt_id, the exact hyperparameters below,
original_guard_plan_sha256, original_preregistration_sha256,
oom_status_sha256 and oom_summary_sha256. It never replaces the cancellation
amendment or any original training receipt. Only the failed extraction e1 job
is eligible; a successful pilot does not authorize expanding the training grid.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.round2.model_identity import training_model_matches
from . import guard, train

ROOT = Path(__file__).resolve().parents[2]
CID = "a-extract-e1-lr03"
ATTEMPT = "a-extract-e1-lr03-bs1-r1"
PACK = "a-extract"
HYPERPARAMETERS = {"batch_size": 1, "learning_rate_multiplier": .3, "n_epochs": 1}
AMENDMENT = ROOT / "evidence/round3/recovery/bs1-r1/pilot-amendment.json"
PUBLIC = AMENDMENT.parent
LOCAL = ROOT / "outputs/round3/recovery/bs1-r1"
SOURCES = ("labs/round3/recover_train.py", *guard.SOURCES)
SUFFIX = "fsi-r3-a-extract-e1-lr03-bs1-83r1"


def reference(path):
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hash_file(path)}


def contract(settings):
    """Validate only local files, then return an execution-disabled proposal."""
    train.enabled(ROOT)
    source_hashes = {name: hash_file(ROOT / name) for name in SOURCES}
    commits = {name: train.committed_bytes(ROOT / name) for name in SOURCES}
    amendment_hash, amendment_commit = hash_file(AMENDMENT), train.committed_bytes(AMENDMENT)
    amendment = train.read(AMENDMENT)
    if not (guard.LOCAL / "plan.json").is_file():
        raise ValueError("The original frozen guard plan is required")
    plan = guard.freeze(settings)
    spec, registration = train.preregistration()
    folder = train.PUBLIC / "training" / CID
    status_path, summary_path = folder / "status.json", folder / "summary.json"
    status_hash, summary_hash = hash_file(status_path), hash_file(summary_path)
    if (amendment.get("task") != "T83" or amendment.get("action") != "recover_batch1_pilot"
            or amendment.get("decision", {}).get("by") != "copilot"
            or amendment.get("decision", {}).get("question_id") != "Q79"
            or amendment.get("original_candidate_id") != CID or amendment.get("attempt_id") != ATTEMPT
            or amendment.get("hyperparameters") != HYPERPARAMETERS
            or type(amendment["hyperparameters"]["batch_size"]) is not int
            or type(amendment["hyperparameters"]["n_epochs"]) is not int
            or amendment.get("original_guard_plan_sha256") != plan["plan_sha256"]
            or amendment.get("original_preregistration_sha256") != registration["preregistration_sha256"]
            or amendment.get("oom_status_sha256") != status_hash
            or amendment.get("oom_summary_sha256") != summary_hash):
        raise ValueError("Committed pilot amendment does not bind this one recovery attempt")
    admission = train.checked_admission(settings, CID)
    original = admission["response"]
    status, summary = train.read(status_path), train.read(summary_path)
    if (admission.get("candidate_id") != CID or admission.get("pack") != PACK
            or admission.get("hyperparameters") != {"n_epochs": 1, "learning_rate_multiplier": .3}
            or admission.get("preregistration_sha256") != registration["preregistration_sha256"]
            or original["id"] != plan["scope"][CID]["job_id"]
            or status.get("status") != "failed" or status.get("fine_tuned_model") is not None
            or "out of memory" not in str(status.get("error", {}).get("message", "")).casefold()
            or status.get("hyperparameters") != {"batch_size": 32, "learning_rate_multiplier": .3, "n_epochs": 1}
            or any(status.get(k) != original.get(k) for k in ("id", "training_file", "validation_file", "created_at", "suffix"))
            or not training_model_matches("gpt-oss-20b", original.get("model"), status.get("model"))
            or summary.get("task") != "T83" or summary.get("candidate_id") != CID
            or summary.get("status") != "failed" or summary.get("job_id") != original["id"]
            or summary.get("fine_tuned_model") is not None or summary.get("model") != status.get("model")
            or summary.get("requested_hyperparameters") != admission["hyperparameters"]
            or summary.get("preregistration_sha256") != registration["preregistration_sha256"]):
        raise ValueError("Recovery requires the exact original failed batch-32 OOM job")
    checked = train.validate_inputs(PACK, spec)
    if admission.get("input_hashes") != checked["hashes"] or admission.get("schema_hashes") != checked["schemas"]:
        raise ValueError("Recovery cannot change the original training, validation or schema bytes")
    guard.check_scope(settings, plan)
    if (hash_file(AMENDMENT) != amendment_hash or hash_file(status_path) != status_hash
            or hash_file(summary_path) != summary_hash or any(hash_file(ROOT / name) != sha
                for name, sha in source_hashes.items())):
        raise ValueError("Pilot authorization, OOM proof or source changed during checks")
    public, local = PUBLIC / "training" / ATTEMPT, LOCAL / "training" / ATTEMPT
    result = {"schema_version": 1, "task": "T83", "status": "offline_contract_only",
        "execution_enabled": False, "admission_authority": False, "original_candidate_id": CID,
        "attempt_id": ATTEMPT, "pack": PACK, "model": "gpt-oss-20b", "training_type": "global",
        "hyperparameters": dict(HYPERPARAMETERS), "suffix": SUFFIX,
        "amendment": reference(AMENDMENT), "amendment_commit": amendment_commit,
        **registration, "original_guard_plan_sha256": plan["plan_sha256"],
        "original_training": {name: reference(folder / name) for name in
                              ("intent.json", "submit.json", "status.json", "summary.json")},
        "input_hashes": checked["hashes"], "schema_hashes": checked["schemas"],
        "estimated_training_usd": checked["estimated_usd_per_epoch"], "estimate_basis": checked["estimate_basis"],
        "source_hashes": source_hashes, "implementation_commits": commits,
        "future_paths": {"intent": (public / "intent.json").relative_to(ROOT).as_posix(),
            "admission": (public / "submit.json").relative_to(ROOT).as_posix(),
            "job_journal": (local / "job.json").relative_to(ROOT).as_posix(),
            "fresh_upload_journals": {split: (LOCAL / "uploads" / PACK / (split + ".json")).relative_to(ROOT).as_posix()
                                      for split in ("train", "val")},
            "guard_plan": (LOCAL / "guard/plan.json").relative_to(ROOT).as_posix()},
        "remaining_before_execution": [
            "Independent finite guard with exact recovery identity and immutable expiry, separate from the original twelve",
            "Fresh upload journals, immutable intent before one POST, and rejection of unresolved POST replay",
            "Unique recovery spend marker and T83 resource rows with immutable deletion deadlines",
            "GET-only collector that preserves original receipts and publishes recovery terminal evidence once",
            "Offline failure-path tests, committed executable sources, and independent review before any upload or admission",
            "Separate recovery hosting/validation contract; the original pipeline cannot hide the added batch_size"],
        "technical_claim": "Batch size one is proposed for memory recovery; acceptance and successful training are untested"}
    result["contract_sha256"] = canonical_hash(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check",))
    parser.parse_args()
    try:
        value = contract(Settings.load(ROOT / ".env"))
        train.save(LOCAL / "pilot-contract-check.json", value)
        print(json.dumps({key: value[key] for key in ("status", "execution_enabled", "attempt_id", "contract_sha256")}), flush=True)
    except BaseException as error:
        print(json.dumps({"task": "T83", "status": "failed", "error_type": type(error).__name__}), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
