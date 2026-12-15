"""Preserve R1 evidence and record G1/G7 before the first training mutation.

The calibration ledger is copied byte for byte into a separately registered
continuation. Its original files never change. Only one training operation can
append to the continuation; an interrupted start is consumed, never resumed.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from fsi_ft import hillclimb
from fsi_ft.gates import gate7, require_billable
from fsi_ft.ledger import ExperimentLedger
from labs.hc4 import r0, training_journal as journal, training_payload

ROOT = r0.ROOT


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _path(root, value, *, outputs=False):
    path = (root / value).resolve()
    _require(path != root and path.is_relative_to(root), "Continuation path left source snapshot")
    if outputs:
        _require(path != root / "outputs" and path.is_relative_to(root / "outputs"),
                 "Continuation must be inside source snapshot outputs")
    return path


def _read(path):
    return journal.reject_rehearsal(json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=journal._unique))


def _ref(root, path, field):
    value = _read(path)
    return {"path": path.relative_to(root).as_posix(), "file_sha256": r0.sha(path), field: value[field]}


def _original(root, payload_path, attempt_id):
    """Verify complete admission before reading the already bound R1 ledger."""
    journal._id(attempt_id)
    payload = training_payload.verify(payload_path, root=root)
    admission_path = _path(root, payload["admission"]["path"], outputs=True)
    _require(r0.sha(admission_path) == payload["admission"]["file_sha256"], "Admission changed")
    admission = _read(admission_path)
    _require(admission.get("G1", {}).get("passed") is True
             and admission.get("status") == "offline_admissible"
             and admission.get("execution_enabled") is False,
             "Complete fresh R1 headroom is required")
    for key in ("pack", "rung", "adapter_slot"):
        _require(payload[key] == admission[key], "Payload and admission identity differ")
    source = _path(root, admission["calibration"], outputs=True) / admission["pack"]
    source = _path(root, source, outputs=True)
    _require(not (source / "ledger-snapshot.json").exists(), "An export cannot authorize training")
    ledger = ExperimentLedger(source)
    events = ledger.read()
    _require(events and all(event["event"] == "attempt" for event in events),
             "A complete unsealed R1 ledger is required")
    _require(all(event.get("kind") != "training" for event in events), "Original R1 ledger already has training")
    relative = ledger.path.relative_to(root).as_posix()
    _require(admission["evidence_sha256"].get(relative) == r0.sha(ledger.path),
             "R1 source ledger is not bound to verified admission")
    head = next((row for row in events if row["event_id"] == admission["headroom_event_id"]), None)
    _require(head is not None and head.get("kind") == "baseline"
             and head.get("gates", {}).get("G1") == admission["G1"]
             and head.get("configuration", {}).get("rft", False) == (admission["rung"] == "rft")
             and head.get("package") == admission["incumbent_package"]
             and hillclimb._current_incumbent(events) == admission["incumbent_package"],
             "The copied headroom must describe this training incumbent and rung")
    return payload, admission, source, events


def _write_bytes(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())


def prepare(payload_path, out, *, attempt_id, root=ROOT):
    """Prepare a fresh continuation; there are no clients or service calls."""
    root = Path(root).resolve()
    payload_path, out = _path(root, payload_path, outputs=True), _path(root, out, outputs=True)
    _require(not out.exists(), "Continuation destination already exists")
    payload, admission, source, events = _original(root, payload_path, attempt_id)
    _require(not out.is_relative_to(source) and not source.is_relative_to(out),
             "Continuation and original ledger must be disjoint")
    originals, files = {}, {}
    for event in events:
        hillclimb._measurement(event, source)
        ref = event["measurement_source"]
        original = _path(root, source / ref["path"])
        target = _path(root, out / ref["path"], outputs=True)
        _require(original.is_relative_to(source / "measurements")
                 and target.is_relative_to(out / "measurements"), "Unexpected measurement path")
        digest = r0.sha(original)
        _require(digest == ref["sha256"]
                 and admission["evidence_sha256"].get(original.relative_to(root).as_posix()) == digest,
                 "Original measurement is not in verified admission")
        files[target.relative_to(root).as_posix()] = {"source": original.relative_to(root).as_posix(), "sha256": digest}
        originals[original] = original.read_bytes()
    raw = (source / "ledger.jsonl").read_bytes()
    out.mkdir(parents=True, exist_ok=False)
    for target, ref in files.items():
        _write_bytes(_path(root, target), originals[_path(root, ref["source"])])
    _write_bytes(out / "ledger.jsonl", raw)
    admission_path = _path(root, payload["admission"]["path"])
    bindings = {payload_path.relative_to(root).as_posix(): r0.sha(payload_path),
                admission_path.relative_to(root).as_posix(): r0.sha(admission_path),
                (source / "ledger.jsonl").relative_to(root).as_posix(): hashlib.sha256(raw).hexdigest()}
    for target, ref in files.items():
        bindings[target] = bindings[ref["source"]] = ref["sha256"]
    value = {"schema_version": 1, "task": "T90", "status": "prepared_continuation",
             "execution_enabled": False, "attempt_id": attempt_id,
             **{key: payload[key] for key in ("pack", "rung", "adapter_slot")},
             "payload": _ref(root, payload_path, "manifest_sha256"),
             "admission": _ref(root, admission_path, "receipt_sha256"),
             "source_directory": source.relative_to(root).as_posix(),
             "source_ledger": {"path": (source / "ledger.jsonl").relative_to(root).as_posix(),
                "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
                "events": len(events), "tip": events[-1]["event_hash"]},
             "ledger_path": (out / "ledger.jsonl").relative_to(root).as_posix(),
             "headroom_event_id": admission["headroom_event_id"],
             "incumbent_package": admission["incumbent_package"],
             "files": files, "evidence_sha256": dict(sorted(bindings.items()))}
    value["manifest_sha256"] = r0.canonical_hash(value)
    r0.freeze(out / "continuation.json", value)
    verify(out / "continuation.json", root=root)
    return value


def _verify_local(path, root):
    """Recheck immutable lineage and the only permitted training suffix."""
    value = _read(path)
    _require(value.get("schema_version") == 1 and value.get("task") == "T90"
             and value.get("status") == "prepared_continuation" and value.get("execution_enabled") is False
             and value.get("manifest_sha256") == r0.canonical_hash({k: v for k, v in value.items() if k != "manifest_sha256"}),
             "Continuation manifest changed")
    journal._id(value["attempt_id"])
    source = _path(root, value["source_directory"], outputs=True)
    ledger_path = _path(root, value["ledger_path"], outputs=True)
    destination = ledger_path.parent
    _require(ledger_path.name == "ledger.jsonl", "Continuation must name its exact ledger.jsonl")
    _require(path.parent == destination and not destination.is_relative_to(source)
             and not source.is_relative_to(destination), "Continuation lineage overlaps or moved")
    _require(not (destination / "ledger-snapshot.json").exists(), "Exported continuation is not executable")
    expected_bindings = {value["payload"]["path"]: value["payload"]["file_sha256"],
                         value["admission"]["path"]: value["admission"]["file_sha256"],
                         value["source_ledger"]["path"]: value["source_ledger"]["sha256"]}
    for relative, ref in value["files"].items():
        target, original = _path(root, relative), _path(root, ref["source"])
        _require(target.is_relative_to(destination / "measurements")
                 and original.is_relative_to(source / "measurements")
                 and target.relative_to(destination) == original.relative_to(source),
                 "Copied measurement lineage changed")
        expected_bindings[relative] = expected_bindings[ref["source"]] = ref["sha256"]
    _require(expected_bindings == value["evidence_sha256"], "Continuation binding set changed")
    for relative, digest in expected_bindings.items():
        _require(r0.sha(_path(root, relative)) == digest, "Immutable continuation evidence changed")
    source_raw = (source / "ledger.jsonl").read_bytes()
    src = value["source_ledger"]
    _require(src["path"] == (source / "ledger.jsonl").relative_to(root).as_posix()
             and src["bytes"] == len(source_raw), "Original ledger size or location changed")
    source_events = ExperimentLedger(source).read()
    _require(source_events and len(source_events) == src["events"]
             and source_events[-1]["event_hash"] == src["tip"], "Original ledger chain changed")
    target_raw = (destination / "ledger.jsonl").read_bytes()
    _require(target_raw.startswith(source_raw), "Continuation changed its original ledger prefix")
    events = ExperimentLedger(destination).read()
    for event in events:
        journal.reject_rehearsal(event)
    _require(events[:len(source_events)] == source_events, "Continuation original events changed")
    expected_measurements = {}
    for event in source_events:
        hillclimb._measurement(event, source)
        hillclimb._measurement(event, destination)
        rel = event["measurement_source"]["path"]
        expected_measurements[(destination / rel).relative_to(root).as_posix()] = {
            "source": (source / rel).relative_to(root).as_posix(), "sha256": event["measurement_source"]["sha256"]}
    _require(expected_measurements == value["files"], "Continuation measurement set changed")
    heads = [e for e in source_events if e["event_id"] == value["headroom_event_id"]]
    _require(len(heads) == 1 and heads[0].get("kind") == "baseline"
             and heads[0].get("gates", {}).get("G1", {}).get("passed") is True
             and heads[0]["configuration"].get("rft", False) == (value["rung"] == "rft")
             and heads[0]["package"] == value["incumbent_package"]
             and hillclimb._current_incumbent(source_events) == value["incumbent_package"],
             "Continuation headroom or incumbent changed")
    tail = events[len(source_events):]
    _require(len(tail) <= 2, "Unexpected training continuation events")
    head = heads[0]
    for index, event in enumerate(tail):
        decision = event.get("decision")
        suffix = "-start" if index == 0 else "-failed" if decision == "training_failed" else ""
        _require(event.get("event") == "attempt" and event.get("kind") == "training"
                 and decision in ({"training_started"} if index == 0 else {"training_submitted", "training_failed"})
                 and event.get("attempt_id") == value["attempt_id"] + suffix
                 and event.get("headroom_event_id") == head["event_id"]
                 and event.get("training_rung") == value["rung"]
                 and event.get("gates", {}).get("G1") == head["gates"]["G1"]
                 and r0.canonical_hash(event.get("gates", {}).get("G7"))
                     == r0.canonical_hash(gate7(execute=True, approve_billable=True))
                 and all(event.get(key) == head[key] for key in ("package", "split_hashes", "configuration", "measurement_source")),
                 "Unrecognized training event after the original R1 prefix")
        if index:
            _require(event.get("training_start_event_id") == tail[0]["event_id"], "Training result refers to another start")
            if decision == "training_submitted":
                _require(isinstance(event.get("training_job_id"), str) and event["training_job_id"].strip(),
                         "Training submitted without an explicit service job identity")
    return value, tail


def verify(manifest_path, *, root=ROOT):
    root = Path(root).resolve()
    path = _path(root, manifest_path, outputs=True)
    before = r0.sha(path)
    value, _ = _verify_local(path, root)
    payload, admission, source, _ = _original(root, _path(root, value["payload"]["path"]), value["attempt_id"])
    _require(value["source_directory"] == source.relative_to(root).as_posix()
             and value["payload"] == _ref(root, _path(root, value["payload"]["path"]), "manifest_sha256")
             and value["admission"] == _ref(root, _path(root, payload["admission"]["path"]), "receipt_sha256")
             and value["headroom_event_id"] == admission["headroom_event_id"]
             and value["incumbent_package"] == admission["incumbent_package"]
             and all(value[key] == payload[key] for key in ("pack", "rung", "adapter_slot")),
             "Continuation cannot be reconstructed from original admission")
    _require(_verify_local(path, root)[0] == value and r0.sha(path) == before,
             "Continuation changed during full verification")
    return value


def _registered(registration_path, root):
    path = _path(root, registration_path, outputs=True)
    reg = _read(path)
    _require(reg.get("registration_sha256") == r0.canonical_hash({k: v for k, v in reg.items() if k != "registration_sha256"}),
             "Training registration changed")
    ref = reg.get("continuation")
    _require(isinstance(ref, dict) and set(ref) == {"path", "file_sha256", "manifest_sha256"},
             "Live training requires a registered continuation")
    manifest_path = _path(root, ref["path"], outputs=True)
    _require(r0.sha(manifest_path) == ref["file_sha256"], "Registered continuation changed")
    manifest, tail = _verify_local(manifest_path, root)
    _require(manifest["manifest_sha256"] == ref["manifest_sha256"]
             and manifest["payload"] == reg["payload"]
             and all(manifest[key] == reg[key] for key in ("attempt_id", "pack", "rung", "adapter_slot")),
             "Continuation belongs to another training operation")
    source = "labs/hc4/training_continuation.py"
    _require(reg["source_sha256"].get(source) == r0.sha(__file__) == r0.sha(root / source),
             "Loaded continuation helper is not registered")
    return reg, manifest, tail


def assert_started(registration_path, *, root=ROOT):
    """Cheap final-send check. Full independent verification precedes run()."""
    root = Path(root).resolve()
    reg, manifest, tail = _registered(registration_path, root)
    claim = journal._read(_path(root, manifest["ledger_path"]).parent / "training-dispatch.json")
    _require(len(tail) == 1 and claim.get("registration_sha256") == reg["registration_sha256"]
             and claim.get("registration_file_sha256") == r0.sha(_path(root, registration_path))
             and claim.get("attempt_id") == reg["attempt_id"]
             and claim.get("training_start_event_id") == tail[0]["event_id"]
             and claim.get("training_start_event_hash") == tail[0]["event_hash"],
             "First mutation requires this operation's persisted G1/G7 start")
    return tail[0]


def run(registration_path, operation, *, execute=False, approve_billable=False, root=ROOT,
        verify_registration=None):
    """Wrap the first upload and create; never replay a used continuation."""
    require_billable(execute=execute, approve_billable=approve_billable)
    _require(callable(operation), "A first-upload/submission callback is required")
    from labs.hc4 import training_registration
    root = Path(root).resolve()
    path = _path(root, registration_path, outputs=True)
    verifier = verify_registration or training_registration.verify
    checked = verifier(path, root=root)
    reg, manifest, tail = _registered(path, root)
    _require(reg == checked and not tail, "Training continuation was already consumed")
    directory = _path(root, manifest["ledger_path"]).parent
    _require(not (directory / "training-dispatch.json").exists(), "Training dispatch claim already exists")

    def first_mutation():
        current, original, events = _registered(path, root)
        _require(current == reg and original == manifest and len(events) == 1,
                 "Training start did not retain the registered lineage")
        journal._write(directory / "training-dispatch.json", {
            "registration_sha256": reg["registration_sha256"], "registration_file_sha256": r0.sha(path),
            "attempt_id": reg["attempt_id"], "training_start_event_id": events[0]["event_id"],
            "training_start_event_hash": events[0]["event_hash"]})
        assert_started(path, root=root)
        return operation()

    return hillclimb.run_training(directory, first_mutation, attempt_id=reg["attempt_id"],
        rung=reg["rung"], execute=execute, approve_billable=approve_billable, root=root)
