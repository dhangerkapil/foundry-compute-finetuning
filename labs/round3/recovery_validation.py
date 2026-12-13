"""Version 1 validation and lineage contract for the Q79 batch-size-1 grid.

No cloud calls and no held-out reads. Recovery IDs end in ``-bs1-r1`` and
never enter the original selector or host lifecycle implicitly. This module
checks admission/terminal lineage and the future validation contract only;
it does not supply a live recovery host, capture runner or selected result.

The recovery-only e1/e2/e3 pool inherits 300 validation cases, sample index 0,
at most two invalid answers, LR 0.3, request options and the original paired
95% co-primary tie rule. Original jobs remain supplementary for a recovered
pack and continue to be the primary pool for packs with no terminal OOM.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess

from fsi_ft.evaluate import canonical_hash
from labs.round2.model_identity import training_model_matches
from . import evaluate

ROOT = Path(__file__).resolve().parents[2]
AMENDMENT = "evidence/round3/recovery/bs1-r1/amendment.json"
SOURCE = "labs/round3/recovery_validation.py"
REGISTRATION = "evidence/round3/preregistration.json"
INPUTS = {"train.jsonl", "val.jsonl", "train.meta.jsonl", "val.meta.jsonl", "manifest.json"}
SHA = re.compile(r"[0-9a-f]{64}")
RECOVERY = re.compile(r"(a-extract|a-code|b-extract|b-code)-e([123])-lr03-bs1-r1")


def _sha(value):
    return isinstance(value, str) and bool(SHA.fullmatch(value))


def _epoch(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, ValueError) as exc:
        raise ValueError("Recovery deadlines need explicit UTC dates") from exc
    if parsed.utcoffset() is None or parsed.utcoffset().total_seconds() != 0:
        raise ValueError("Recovery deadlines need explicit UTC dates")
    return parsed.timestamp()


def candidate_id(pack, epochs):
    if pack not in evaluate.PACKS or type(epochs) is not int or epochs not in (1, 2, 3):
        raise ValueError("Recovery requires a registered pack and epoch 1, 2 or 3")
    return f"{pack}-e{epochs}-lr03-bs1-r1"


def _oom(trigger, pack):
    if (not isinstance(trigger, dict) or trigger.get("status") != "failed"
            or not _sha(trigger.get("status_sha256"))
            or trigger.get("candidate_id") not in {f"{pack}-e{e}-lr03" for e in (1, 2, 3)}
            or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(trigger.get("job_id", "")))
            or "out of memory" not in str(trigger.get("error_message", "")).casefold()):
        raise ValueError("Other packs require exact original terminal OOM evidence")
    return deepcopy(trigger)


def build_contract(spec, amendment, *, original_preregistration_sha256, amendment_sha256,
                   pack, schema_hashes, oom_trigger=None):
    """Pure contract builder; caller must establish committed byte receipts first.

    For other packs oom_trigger has candidate_id, job_id, status='failed',
    error_message and status_sha256. The recovery runner first verifies those
    terminal bytes against their original admission and passes this binding.
    """
    evaluate.registration(spec)
    if pack not in evaluate.PACKS or not _sha(original_preregistration_sha256) or not _sha(amendment_sha256):
        raise ValueError("Recovery contract requires its original registration and amendment hashes")
    decision = amendment.get("decision", {})
    if (amendment.get("action") != "recover_oom_grid" or decision.get("by") != "copilot"
            or decision.get("question_id") != "Q79" or amendment.get("metrics_unchanged") is not True
            or amendment.get("original_preregistration_sha256") != original_preregistration_sha256
            or not _sha(amendment.get("original_guard_plan_sha256"))
            or amendment.get("epochs") != [1, 2, 3] or any(type(e) is not int for e in amendment["epochs"])
            or amendment.get("hyperparameters") != {"batch_size": 1, "learning_rate_multiplier": 0.3}
            or type(amendment["hyperparameters"].get("batch_size")) is not int):
        raise ValueError("Recovery amendment differs from Q79's fixed batch-size-1 grid")
    policies = {p: "immediate_full_grid" if p == "a-extract" else "terminal_oom_only" for p in evaluate.PACKS}
    if amendment.get("packs") != policies:
        raise ValueError("Recovery pack scope differs from Q79")
    if (any(amendment.get(key) != spec[key] for key in ("inputs", "request_options", "selection"))
            or amendment.get("model") != "gpt-oss-20b" or amendment.get("training_type") != "global"
            or amendment.get("primary_sample_index") != 0 or type(amendment.get("primary_sample_index")) is not int
            or amendment.get("agreement_sample_index") != 1 or type(amendment.get("agreement_sample_index")) is not int):
        raise ValueError("Recovery must preserve registered data, options, selection and sample indices")
    source = amendment.get("versioned_validation_contract", {})
    if source.get("path") != SOURCE or not _sha(source.get("sha256")):
        raise ValueError("Recovery amendment must pin this versioned validation contract")
    created, deadline = _epoch(amendment.get("created_at")), _epoch(amendment.get("delete_by"))
    if not 0 < deadline - created <= 86400:
        raise ValueError("Recovery uses one fixed deadline at most 24 hours from creation")
    inputs = spec["inputs"][pack]
    if (set(inputs.get("hashes", {})) != INPUTS or any(not _sha(v) for v in inputs["hashes"].values())
            or inputs.get("sizes") != {"train": 2400, "val": 300}):
        raise ValueError("Recovery must preserve the complete registered train/validation data")
    expected_schemas = {f"data/schemas/round3/{pack}.{s}.schema.json" for s in inputs["subtask_counts"]["val"]}
    if set(schema_hashes) != expected_schemas or any(not _sha(v) for v in schema_hashes.values()):
        raise ValueError("Recovery must bind every registered per-subtask schema")
    trigger = _oom(oom_trigger, pack) if pack != "a-extract" else deepcopy(oom_trigger)
    value = {"schema_version": 1, "kind": "round3-recovery-validation-bs1-r1", "task": "T83",
        "pack": pack, "original_preregistration_sha256": original_preregistration_sha256,
        "preregistration_content_sha256": canonical_hash(spec), "amendment_sha256": amendment_sha256,
        "original_guard_plan_sha256": amendment["original_guard_plan_sha256"],
        "implementation_sha256": source["sha256"], "input_hashes": deepcopy(inputs["hashes"]),
        "schema_hashes": deepcopy(schema_hashes), "request_options": deepcopy(spec["request_options"][pack]),
        "candidate_ids": [candidate_id(pack, e) for e in (1, 2, 3)], "epochs": [1, 2, 3],
        "batch_size": 1, "learning_rate_multiplier": 0.3, "split": "round3/val", "n": 300,
        "sample_index": 0, "max_invalid": 2, "selection": deepcopy(spec["selection"]),
        "co_primary_metrics": ["record_exact", "field_f1"] if pack.endswith("extract") else ["code_exact", "code_set_f1"],
        "selection_pool": "bs1-r1-only", "original_jobs": "supplementary; retained and never relabelled",
        "created_epoch": created, "delete_by_epoch": deadline, "oom_trigger": trigger,
        "live_host_compatible": False}
    return {**value, "contract_sha256": canonical_hash(value)}


def _contract(contract):
    if (contract.get("contract_sha256") != canonical_hash({k: v for k, v in contract.items() if k != "contract_sha256"})
            or contract.get("kind") != "round3-recovery-validation-bs1-r1"):
        raise ValueError("Recovery validation contract changed")


def validate_admission(intent, contract):
    """Pure pre-POST check of recovery identity and frozen request parameters."""
    _contract(contract)
    cid = intent.get("attempt_id")
    match = RECOVERY.fullmatch(str(cid))
    if not match or cid not in contract["candidate_ids"]:
        raise ValueError("Only distinct recovery candidate IDs may use this contract")
    pack, epoch = match[1], int(match[2])
    expected = {"task": "T83", "original_candidate_id": cid.removesuffix("-bs1-r1"), "pack": pack,
        "model": "gpt-oss-20b", "hyperparameters": {"batch_size": 1, "n_epochs": epoch, "learning_rate_multiplier": 0.3},
        **{k: contract[k] for k in ("original_preregistration_sha256", "amendment_sha256", "input_hashes", "schema_hashes",
                                  "created_epoch", "delete_by_epoch")}}
    if (any(intent.get(k) != v for k, v in expected.items())
            or any(type(intent.get("hyperparameters", {}).get(k)) is not int for k in ("batch_size", "n_epochs"))):
        raise ValueError("Recovery admission differs from the frozen validation contract")
    if (not _sha(intent.get("account_sha256"))
            or any(not re.fullmatch(r"file-[A-Za-z0-9_-]+", str(intent.get(k, ""))) for k in ("training_file", "validation_file"))
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", str(intent.get("suffix", "")))):
        raise ValueError("Recovery admission needs exact account, files and suffix")
    return {"attempt_id": cid, "contract_sha256": contract["contract_sha256"], "eligible_for_validation": False}


def validate_original_schemas(original, contract):
    """Bind recovery schemas/data to an original, separately checked admission."""
    _contract(contract)
    pack = contract["pack"]
    if (original.get("task") != "T83" or original.get("pack") != pack
            or original.get("candidate_id") not in {f"{pack}-e{e}-lr03" for e in (1, 2, 3)}
            or original.get("preregistration_sha256") != contract["original_preregistration_sha256"]
            or original.get("input_hashes") != contract["input_hashes"]
            or original.get("schema_hashes") != contract["schema_hashes"]):
        raise ValueError("Recovery schemas/data must match the original pack admission")
    return True


def checked_terminal(admission, terminal, contract):
    """Validate an exact terminal model lineage for a future recovery capture.

    Admission is intent plus SDK response. Failed/cancelled jobs remain valid
    historical outcomes but never authorize capture. Successful jobs need
    explicit observed batch_size=1, exact epoch/LR and their tuned model ID.
    """
    validate_admission(admission, contract)
    initial = admission.get("response", {})
    if (not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(initial.get("id", "")))
            or any(initial.get(k) != admission.get(k) for k in ("training_file", "validation_file", "suffix"))
            or any(terminal.get(k) != initial.get(k) for k in ("id", "training_file", "validation_file", "suffix", "created_at"))
            or not training_model_matches("gpt-oss-20b", initial.get("model"), terminal.get("model"))):
        raise ValueError("Recovery terminal identity differs from its exact admission")
    state = terminal.get("status")
    if state not in {"succeeded", "failed", "cancelled", "canceled"}:
        raise ValueError("Recovery terminal receipt is not terminal")
    observed = terminal.get("hyperparameters")
    nested = terminal.get("method", {}).get("supervised", {}).get("hyperparameters")
    if observed != admission["hyperparameters"] or any(type((observed or {}).get(k)) is not int for k in ("batch_size", "n_epochs")):
        raise ValueError("Observed recovery hyperparameters must be batch_size 1 and exact epoch/LR")
    if nested is not None and nested != observed:
        raise ValueError("Recovery service hyperparameter representations disagree")
    model = terminal.get("fine_tuned_model")
    expected_model = (r"gpt-oss-20b-\d+\.ft-" + re.escape(initial["id"].removeprefix("ftjob-"))
                      + "-" + re.escape(admission["suffix"]))
    if state == "succeeded" and (not isinstance(model, str) or re.fullmatch(expected_model, model) is None):
        raise ValueError("Successful recovery requires its exact job and suffix tuned model identity")
    if state != "succeeded" and model:
        raise ValueError("Failed recovery cannot authorize a tuned model")
    return {"attempt_id": admission["attempt_id"], "job_id": initial["id"], "status": state,
            "fine_tuned_model": model, "contract_sha256": contract["contract_sha256"],
            "terminal_sha256": canonical_hash(terminal), "eligible_for_validation": state == "succeeded",
            "live_host_compatible": False}


def validate_selection_pool(candidates, contract):
    """Check future pool identity; no ranking or live capture is performed here."""
    _contract(contract)
    ids = [c.get("attempt_id") for c in candidates]
    if len(ids) != 3 or set(ids) != set(contract["candidate_ids"]):
        raise ValueError("Selection requires the complete recovery-only epoch grid; originals are supplementary")
    for candidate in candidates:
        if (candidate.get("contract_sha256") != contract["contract_sha256"]
                or candidate.get("split") != "round3/val" or candidate.get("sample_index") != 0
                or type(candidate.get("sample_index")) is not int
                or candidate.get("status") not in {"complete", "failed"}
                or type(candidate.get("invalid_n")) is not int or not 0 <= candidate["invalid_n"] <= 300
                or (candidate["status"] == "complete" and candidate.get("validation_n") != 300)
                or (candidate["status"] == "failed" and (candidate.get("validation_n") != 0 or candidate["invalid_n"] != 0))):
            raise ValueError("Recovery selection must retain 300 validation first answers")
    return {"eligible_ids": [c["attempt_id"] for c in candidates if c["status"] == "complete" and c["invalid_n"] <= 2],
            "selection": deepcopy(contract["selection"]), "co_primary_metrics": contract["co_primary_metrics"],
            "note": "Eligibility only; future capture proof and paired selection implementation still required"}


def _committed(root, relative):
    raw = (root / relative).read_bytes()
    result = subprocess.run(["git", "show", "HEAD:" + relative], cwd=root, capture_output=True, check=False)
    if result.returncode or result.stdout != raw:
        raise ValueError("Recovery evidence must be committed with exact bytes: " + relative)
    return raw


def load_contract(pack, *, root=ROOT, oom_trigger=None):
    """Read committed registration, amendment, this source and fixed train/val hashes."""
    root = Path(root)
    if pack not in evaluate.PACKS:
        raise ValueError("Unknown recovery pack")
    reg_raw, amendment_raw = _committed(root, REGISTRATION), _committed(root, AMENDMENT)
    spec, amendment = json.loads(reg_raw), json.loads(amendment_raw)
    source_raw = _committed(root, SOURCE)
    if hashlib.sha256(source_raw).hexdigest() != amendment.get("versioned_validation_contract", {}).get("sha256"):
        raise ValueError("Versioned recovery validation source differs from committed amendment")
    for filename, expected in spec["inputs"][pack]["hashes"].items():
        if filename not in INPUTS:
            raise ValueError("Recovery may read only registered train/validation files")
        if hashlib.sha256((root / f"data/packs/{pack}/round3/{filename}").read_bytes()).hexdigest() != expected:
            raise ValueError("Recovery data differs from original registration")
    schemas = {}
    for subtask in spec["inputs"][pack]["subtask_counts"]["val"]:
        if not re.fullmatch(r"[a-z_]+", subtask):
            raise ValueError("Unsafe recovery subtask")
        relative = f"data/schemas/round3/{pack}.{subtask}.schema.json"
        schemas[relative] = hashlib.sha256(_committed(root, relative)).hexdigest()
    contract = build_contract(spec, amendment, original_preregistration_sha256=hashlib.sha256(reg_raw).hexdigest(),
        amendment_sha256=hashlib.sha256(amendment_raw).hexdigest(), pack=pack, schema_hashes=schemas,
        oom_trigger=oom_trigger)
    original = json.loads(_committed(root, f"evidence/round3/training/{pack}-e1-lr03/submit.json"))
    validate_original_schemas(original, contract)
    return contract
