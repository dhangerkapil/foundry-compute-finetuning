"""Fixed offline raw-proof replay, loaded only in the historical source child.

The original project verifier reconstructs native inputs and source identity.
This additive verifier retains every operation and chronological check from
training_transport.verify_primary_grader_proof without its runtime imports.
"""
from datetime import datetime, timedelta
from pathlib import Path
from labs.hc4 import r0, grader_probe, grader_project_probe as probe
ROOT = r0.ROOT

def _require(condition, message):
    if not condition:
        raise ValueError(message)

def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    _require(isinstance(parsed, datetime) and parsed.tzinfo is not None, "A timezone-aware timestamp is required")
    return parsed

def _seal(value, key):
    value[key] = r0.canonical_hash(value)
    return value

def verify_primary_grader_proof(folder, expected_resource):
    """Recheck the original project registration and all fifteen raw rewards."""
    folder = (ROOT / folder).resolve()
    _require(folder.is_relative_to(ROOT / "outputs"), "Grader proof must use original local evidence")
    original_registration_sha256 = r0.sha(folder / "registration.json")
    reg = probe.verify(folder)
    request_timeout, duration = probe.registered_limits(reg)
    _require(expected_resource.get("alias") == "primary" and reg["resource"] == expected_resource,
             "RFT needs this primary project-route grader proof")
    bindings = {}
    def read(name):
        path = folder / name
        bindings[path.relative_to(ROOT).as_posix()] = r0.sha(path)
        return probe._read(path)
    _require(read("registration.json") == reg and bindings[(folder / "registration.json").relative_to(ROOT).as_posix()]
             == original_registration_sha256, "Grader registration changed during verification")
    claim, summary = read("capture-claim.json"), read("summary.json")
    start, deadline = timestamp(claim["started_at"]), timestamp(claim["deadline"])
    finished = timestamp(summary["finished_at"])
    _require(claim.get("registration_sha256") == reg["registration_sha256"]
             and deadline - start == timedelta(seconds=duration)
             and start <= finished <= deadline + timedelta(seconds=request_timeout)
             and summary.get("status") == "passed" and summary.get("registration_sha256") == reg["registration_sha256"]
             and summary.get("stage") == reg["stage"] and summary.get("stop_error_type") is None
             and summary.get("resource") == expected_resource and summary.get("training_authorized") is False
             and summary.get("model_inference_calls") == summary.get("resource_mutations") == 0
             and summary.get("expected_requests") == summary.get("attempted_requests") == probe.EXPECTED_REQUESTS
             and summary.get("grader_source_sha256") == reg["grader_source_sha256"]
             and summary.get("started_at") == claim["started_at"] and summary.get("deadline") == claim["deadline"],
             "Complete project grader claim and summary are required")
    checks = []
    previous_finished = start
    for op in [{"id": "validate"}] + reg["samples"]:
        key = "primary-" + op["id"]
        intent, result = read(key + ".intent.json"), read(key + ".result.json")
        _require(intent.get("registration_sha256") == reg["registration_sha256"]
                 and intent.get("operation_sha256") == r0.canonical_hash(op) and intent.get("resource") == expected_resource
                 and result.get("id") == key and result.get("passed") is True
                 and grader_probe.response_ok(op, result.get("response") or {}, reg["grader"])
                 and previous_finished <= timestamp(intent["at"]) < deadline
                 and timestamp(intent["at"]) <= timestamp(result["finished_at"]) <= finished,
                 "Project grader operation, chronology or native reward cannot be reproduced")
        checks.append({key: value for key, value in result.items() if key != "response"})
        previous_finished = timestamp(result["finished_at"])
    _require(summary.get("checks") == checks and len(checks) == 15, "Project grader summary differs from operation evidence")
    for relative, digest in {**reg["source_sha256"], **reg["inputs_sha256"]}.items():
        path = (ROOT / relative).resolve()
        _require(path.is_relative_to(ROOT) and r0.sha(path) == digest, "Grader proof source or data changed")
        bindings[relative] = digest
    _require(all(r0.sha(ROOT / path) == digest for path, digest in bindings.items()), "Grader proof changed during verification")
    return _seal({"task": "T90", "status": "verified_primary_project_grader", "training_authorized": False,
        "folder": folder.relative_to(ROOT).as_posix(), "resource": expected_resource,
        "registration_sha256": reg["registration_sha256"], "grader_source_sha256": reg["grader_source_sha256"],
        "operations": 15, "evidence_sha256": bindings, "verifier_sha256": r0.sha(__file__)}, "proof_sha256")
