"""Freeze and independently verify a proposed Q113 training operation.

This is offline preparation. It never uploads, arms a guard or creates a job.
The original R1 calibration ledger remains immutable. Live execution still
requires the separately reviewed owner, guard, lease and mutation transport.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

from labs.hc4 import grader_project_probe, r0, r1, rft_grader, training
from labs.hc4 import training_grader_proof, training_payload, training_transport

ROOT = r0.ROOT
POLICY = {"lifetime_seconds": 82500, "cancel_reserve_seconds": 1800,
          "admission_seconds": 1200}
RFT_RECIPE = {"batch_size": 1, "n_epochs": 1, "compute_multiplier": 1, "eval_samples": 1}
PRICE_PATH = "evidence/v2/hc1/training_prices.json"
SOURCES = tuple(sorted(set(r1.SOURCES) | set(grader_project_probe.SOURCES) | {
    "harness/fsi_ft/__init__.py", "labs/hc4/__init__.py",
    "labs/round2/__init__.py", "labs/round3/__init__.py",
    # ScopedCliCredential is imported lazily by live transports. Its module
    # imports these existing helpers before authentication, so pin that full
    # local source closure even when offline registration has not loaded it.
    "harness/fsi_ft/artifacts.py", "harness/fsi_ft/data.py", "harness/fsi_ft/jobs.py",
    "labs/lab00/managed_base.py", "labs/lab00/run_cloud.py",
    "labs/lab01/evaluate.py", "labs/lab01/live.py", "labs/lab04/run_cloud.py",
    "labs/round2/evaluate.py", "labs/round2/infer.py", "labs/round2/model_identity.py",
    "labs/round2/run.py", "labs/round2/scoped_select.py", "labs/round2/select.py",
    "labs/round2/training_deadline.py",
    "labs/hc4/training_registration.py", "labs/hc4/training_runtime.py",
    "labs/hc4/training_payload.py", "labs/hc4/training_admission.py",
    "labs/hc4/training_journal.py", "labs/hc4/training_transport.py",
    "labs/hc4/training_mutations.py", "labs/hc4/training_driver.py",
    "labs/hc4/training_continuation.py", "labs/hc4/training_verification.py",
    "labs/hc4/training_prearm.py"} | set(training_grader_proof.SOURCES)))


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _path(root, value, *, outputs=False):
    path = (root / value).resolve()
    _require(path.is_relative_to(root) and path != root, "Path left this repository")
    if outputs:
        _require(path.is_relative_to(root / "outputs") and path != root / "outputs",
                 "Training preparation belongs under this repository's outputs")
    return path


def _sources(root):
    bound = {relative: r0.sha(_path(root, relative)) for relative in SOURCES}
    # A caller's data root is not evidence that those are the executing helpers.
    # An isolated snapshot must load matching source, never attest another copy.
    loaded_root = Path(__file__).resolve().parents[2]
    _require(all(r0.sha(_path(loaded_root, relative)) == digest for relative, digest in bound.items()),
             "Registered source differs from the loaded helper bundle")
    return bound


def _read(path):
    return grader_project_probe._read(path)


def _estimate(manifest, root):
    """Recompute the approved sizing convention from the exact prepared bytes."""
    price = {"path": PRICE_PATH, "sha256": r0.sha(_path(root, PRICE_PATH))}
    entry = manifest["files"]["train"]
    raw = _path(root, entry["path"], outputs=True).read_bytes()
    _require(hashlib.sha256(raw).hexdigest() == entry["sha256"], "Prepared training bytes changed")
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    _require(len(rows) == entry["rows"] and rows, "Prepared training row count changed")
    if manifest["rung"] == "rft":
        return {"currency": "USD", "maximum_hours": 48, "rate_per_hour": 80,
                "estimate_usd": 3840, "price_source": price,
                "training_file_sha256": entry["sha256"],
                "limitation": "Finite planning maximum, not service runtime or measured charge"}
    message_bytes = sum(len(message["content"].encode("utf-8"))
                        for row in rows for message in row["messages"])
    planning_tokens = message_bytes + 32 * len(rows)
    return {"currency": "USD", "rows": len(rows), "message_utf8_bytes": message_bytes,
            "framing_tokens_per_row": 32, "planning_tokens": planning_tokens,
            "epochs": 1, "rate_per_million_tokens": 6,
            "estimate_usd": round(planning_tokens * 6 / 1_000_000, 6),
            "price_source": price, "training_file_sha256": entry["sha256"],
            "limitation": "One token per UTF-8 message byte plus 32 framing tokens per row; unverified sizing convention, not tokenizer output or measured charge"}


def _build(payload_path, *, attempt_id, suffix, coordination_root, grader_folder, root,
           grader_source_root=None, grader_preservation_sha256=None, continuation_folder=None):
    root = Path(root).resolve()
    coordination = Path(coordination_root).resolve()
    _require(root.is_relative_to(coordination), "Coordination root must contain this source snapshot")
    _require(isinstance(attempt_id, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", attempt_id),
             "A safe unique attempt identifier is required")
    _require(isinstance(suffix, str) and re.fullmatch(r"fsi-hc4-[a-z0-9-]{1,46}", suffix),
             "A unique workshop training suffix is required")
    payload_path = _path(root, payload_path, outputs=True)
    sources = _sources(root)
    payload_file_sha = r0.sha(payload_path)
    manifest = training_payload.verify(payload_path, root=root)
    bindings = dict(manifest["data_bindings"])
    admission = manifest["admission"]
    bindings[admission["path"]] = admission["file_sha256"]
    admission_value = _read(_path(root, admission["path"], outputs=True))
    _require(r0.sha(_path(root, admission["path"])) == admission["file_sha256"],
             "Verified admission changed before registration")
    for relative, digest in admission_value["evidence_sha256"].items():
        _require(relative not in bindings or bindings[relative] == digest,
                 "Admission evidence has conflicting bindings")
        bindings[relative] = digest
    for entry in manifest["files"].values():
        for artifact in (entry, entry["row_map"]):
            bindings[artifact["path"]] = artifact["sha256"]
    key = manifest["pack"], manifest["rung"]
    _require(key in training_payload.SLOTS, "Only Q113 eligible slots can register")
    slot, alias = training_payload.SLOTS[key]
    resources = {name: training_transport.expected_resource(name, coordination)
                 for name in ("primary", "secondary")}
    _require(len({value["account_sha256"] for value in resources.values()}) == 2
             and len({value["actual_base_url_sha256"] for value in resources.values()}) == 2,
             "Two distinct configured training resources are required")
    fingerprints = {name: value["account_sha256"] for name, value in resources.items()}
    _require(manifest["resource_hashes"] == fingerprints
             and manifest["resource_sha256"] == fingerprints[alias]
             and manifest["resource_alias"] == alias
             and manifest["resource_env_file"] == training.RESOURCE_ENV_FILES[alias]
             and manifest["adapter_slot"] == slot,
             "Payload fingerprints or slot route differ from the actual configured resources")
    recipe = training.SFT_RECIPE if key[1] == "sft" else RFT_RECIPE
    # JSON canonical equality distinguishes booleans from numeric recipe fields.
    _require(r0.canonical_hash(manifest["hyperparameters"]) == r0.canonical_hash(recipe),
             "Payload recipe differs from the explicit Q113 recipe")
    kind = "supervised" if key[1] == "sft" else "reinforcement"
    body, proof = {"hyperparameters": deepcopy(recipe)}, None
    historical_bindings = {}
    if kind == "reinforcement":
        _require(grader_folder is not None, "RFT requires exact primary project-route grader proof")
        if grader_source_root is not None:
            proof = training_grader_proof.verify(str(grader_folder), resources["primary"],
                proof_source_root=grader_source_root, preservation_sha256=grader_preservation_sha256,
                coordination_root=coordination, root=root)
            _require(proof.get("binding_domain") == "coordination_root"
                     and proof.get("grader") == rft_grader.grader_config(),
                     "Historical proof has an incorrect source domain or grader")
            historical_bindings = proof["evidence_sha256"]
        else:
            _require(grader_preservation_sha256 is None, "A preservation manifest needs its source root")
            grader_folder = _path(root, grader_folder, outputs=True)
            proof = training_transport.verify_primary_grader_proof(grader_folder, resources["primary"])
        _require(proof.get("status") == "verified_primary_project_grader"
                 and proof.get("grader_source_sha256") == manifest["grader_source_sha256"]
                 == rft_grader.source_sha256(), "Native grader proof or payload source differs")
        body["grader"] = rft_grader.grader_config()
        for relative, digest in ({} if historical_bindings else proof["evidence_sha256"]).items():
            _require(relative not in bindings or bindings[relative] == digest,
                     "Grader proof has conflicting bindings")
            bindings[relative] = digest
    else:
        _require(grader_folder is None and grader_source_root is None and grader_preservation_sha256 is None,
                 "SFT cannot bind an unused RFT proof")
    continuation = None
    if continuation_folder is not None:
        from labs.hc4 import training_continuation
        continuation_path = _path(root, continuation_folder, outputs=True) / "continuation.json"
        continuation_file_sha = r0.sha(continuation_path)
        continued = training_continuation.verify(continuation_path, root=root)
        _require(continued.get("attempt_id") == attempt_id
                 and continued.get("pack") == key[0] and continued.get("rung") == key[1]
                 and continued.get("adapter_slot") == slot
                 and continued.get("payload") == {"path": payload_path.relative_to(root).as_posix(),
                     "file_sha256": payload_file_sha, "manifest_sha256": manifest["manifest_sha256"]},
                 "Continuation differs from this exact payload or training attempt")
        _require(continued.get("ledger_path") not in continued["evidence_sha256"],
                 "Mutable continuation ledger cannot be frozen as immutable evidence")
        for relative, digest in continued["evidence_sha256"].items():
            _require(relative not in bindings or bindings[relative] == digest,
                     "Continuation has conflicting immutable evidence")
            bindings[relative] = digest
        _require(r0.sha(continuation_path) == continuation_file_sha, "Continuation changed during verification")
        continuation = {"path": continuation_path.relative_to(root).as_posix(),
            "file_sha256": continuation_file_sha, "manifest_sha256": continued["manifest_sha256"]}
        bindings[continuation["path"]] = continuation_file_sha
    estimate = _estimate(manifest, root)
    bindings[PRICE_PATH] = estimate["price_source"]["sha256"]
    _require(all(r0.sha(_path(root, relative)) == digest for relative, digest in bindings.items()),
             "Verified training or grader evidence changed during registration")
    _require(all(r0.sha(_path(coordination, relative, outputs=True)) == digest
                 for relative, digest in historical_bindings.items()),
             "Historical grader evidence changed during registration")
    _require(resources == {name: training_transport.expected_resource(name, coordination)
                           for name in ("primary", "secondary")},
             "Configured training resources changed during registration")
    _require(r0.sha(payload_path) == payload_file_sha and _sources(root) == sources,
             "Payload manifest or source changed during registration")
    value = {"schema_version": 1, "task": "T90", "stage": "training-runtime",
             "execution_enabled": False, "attempt_id": attempt_id, "adapter_slot": slot,
             "pack": key[0], "rung": key[1], "resource_alias": alias,
             "coordination_root": str(coordination), "resources": resources,
             "payload": {"path": payload_path.relative_to(root).as_posix(),
                         "file_sha256": payload_file_sha,
                         "manifest_sha256": manifest["manifest_sha256"]},
             "request_template": {"model": "gpt-oss-120b", "suffix": suffix,
                                  "method": {"type": kind, kind: body},
                                  "extra_body": {"trainingType": "GlobalStandard"}},
             "policy": dict(POLICY), "grader_proof": proof, "cost_estimate": estimate,
             "source_sha256": sources,
             "remaining_live_requirements": ["independent durable guard and exact resource lease",
                 "fresh complete two-resource queue admission", "G7 before first upload",
                 "restricted journalled mutation transport", "spend and resource records"],
             "ledger_policy": "Original R1 ledger immutable; training uses a separately bound continuation"}
    if continuation is not None:
        value["continuation"] = continuation
    value["registration_sha256"] = r0.canonical_hash(value)
    return value


def prepare(payload_path, out, *, attempt_id, suffix, coordination_root=None,
            grader_folder=None, root=ROOT, grader_source_root=None,
            grader_preservation_sha256=None, continuation_folder=None):
    """Create a fresh offline operation proposal. No guard or client is started."""
    root = Path(root).resolve()
    out = _path(root, out, outputs=True)
    _require(not out.exists(), "A fresh operation directory is required")
    value = _build(payload_path, attempt_id=attempt_id, suffix=suffix,
                   coordination_root=coordination_root or root, grader_folder=grader_folder, root=root,
                   grader_source_root=grader_source_root, grader_preservation_sha256=grader_preservation_sha256,
                   continuation_folder=continuation_folder)
    out.mkdir(parents=True, exist_ok=False)
    r0.freeze(out / "registration.json", value)
    return value


def verify(path, *, root=ROOT):
    """Reconstruct payload, actual resources, recipe, cost and proof read-only."""
    root = Path(root).resolve()
    path = _path(root, path, outputs=True)
    before = r0.sha(path)
    value = _read(path)
    _require(value.get("registration_sha256") == r0.canonical_hash(
        {key: item for key, item in value.items() if key != "registration_sha256"}),
        "Registration hash changed")
    proof = value.get("grader_proof")
    continuation = value.get("continuation")
    expected = _build(value["payload"]["path"], attempt_id=value["attempt_id"],
        suffix=value["request_template"]["suffix"], coordination_root=value["coordination_root"],
        grader_folder=proof["folder"] if proof is not None else None, root=root,
        grader_source_root=proof.get("source_root") if proof is not None else None,
        grader_preservation_sha256=proof.get("preservation_sha256") if proof is not None else None,
        continuation_folder=str(Path(continuation["path"]).parent) if continuation is not None else None)
    _require(expected == value and before == r0.sha(path),
             "Registration cannot be independently reproduced")
    return value
