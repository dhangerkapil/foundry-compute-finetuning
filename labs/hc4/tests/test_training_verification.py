"""Cache-boundary checks; no credentials, network, cloud or original evidence.

The registration fixture uses real payload/registration reconstruction with its
existing small R1 substitute. The continuation fixture uses real HC3 ledgers,
with an explicit full-verifier substitute for its small synthetic registration.
These tests do not establish full live admission timing.
"""
from copy import deepcopy
import json
import os
from pathlib import Path
import pickle

import pytest

from fsi_ft import hillclimb
from fsi_ft.gates import gate7
from fsi_ft.ledger import ExperimentLedger
from labs.hc4 import r0, training_continuation as continuation
from labs.hc4 import training_payload as payload, training_registration as registration
from labs.hc4 import training_verification as verification
from labs.hc4.tests.test_training_continuation import prepared, seal
from labs.hc4.tests.test_training_payload import prepared_input, write
from labs.hc4.tests.test_training_registration import registered_input
from labs.hc4.tests.test_training_transport import grader_evidence, settings, work


def copy_sources(root, monkeypatch, extra=()):
    paths = set(payload._sources()) | {verification.SOURCE,
        "labs/hc4/training_registration.py", "labs/hc4/training_continuation.py"} | set(extra)
    origin = Path(registration.__file__).resolve().parents[2]
    for relative in paths:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((origin / relative).read_bytes())
    monkeypatch.setattr(registration, "SOURCES", tuple(sorted(paths)))
    return {relative: r0.sha(root / relative) for relative in paths}


@pytest.fixture
def cached(registered_input, monkeypatch):
    state = registered_input
    copy_sources(state.root, monkeypatch)
    state.prepare()
    state.full_calls = []
    full = registration.verify
    def checked(path, *, root):
        state.full_calls.append(str(path))
        return full(path, root=root)
    state.cache = verification.InProcessVerifier(full_verify=checked)
    state.call = lambda: state.cache(state.registration_path, root=state.root)
    return state


def test_real_registration_reconstructed_once_but_every_return_is_detached(cached):
    first = cached.call()
    first["request_template"]["model"] = "caller mutation"
    assert cached.call() == cached.value
    assert len(cached.full_calls) == 1
    # The caller's unrelated runtime bookkeeping does not alter prerequisites.
    write(cached.registration_path.parent / "armed.json", {"fixture": "not authority"})
    assert cached.call() == cached.value
    assert {"primary", "secondary"} == set(cached.loaded)


@pytest.mark.parametrize("which", ["data", "original", "upload", "row_map", "manifest", "price", "source"])
def test_same_size_restored_mtime_dependency_drift_invalidates_permanently(cached, which):
    cached.call()
    manifest = cached.manifest
    paths = {
        "data": cached.root / next(iter(manifest["data_bindings"])),
        "original": cached.root / "outputs/original-r1/proof.json",
        "upload": cached.root / manifest["files"]["train"]["path"],
        "row_map": cached.root / manifest["files"]["train"]["row_map"]["path"],
        "manifest": cached.manifest_path, "price": cached.price,
        "source": cached.root / verification.SOURCE,
    }
    path = paths[which]
    before, metadata = path.read_bytes(), path.stat()
    changed = bytes([before[0] ^ 1]) + before[1:]
    path.write_bytes(changed)
    os.utime(path, ns=(metadata.st_atime_ns, metadata.st_mtime_ns))
    assert path.stat().st_size == metadata.st_size and path.stat().st_mtime_ns == metadata.st_mtime_ns
    with pytest.raises(ValueError):
        cached.call()
    path.write_bytes(before)
    with pytest.raises(ValueError, match="invalidated"):
        cached.call()
    assert len(cached.full_calls) == 1


@pytest.mark.parametrize("value", [True, 1.0])
def test_resealed_registration_numeric_type_change_cannot_reuse_proof(cached, value):
    cached.call()
    changed = deepcopy(cached.value)
    changed["request_template"]["method"]["supervised"]["hyperparameters"]["n_epochs"] = value
    write(cached.registration_path, seal(changed, "registration_sha256"))
    with pytest.raises(ValueError, match="Registration identity"):
        cached.call()


def test_new_original_capture_file_invalidates_cached_coverage(cached):
    cached.call()
    write(cached.root / "outputs/original-r1/foreign-result.json", {"score": 1})
    with pytest.raises(ValueError, match="directory membership"):
        cached.call()


def test_resource_identity_is_rederived_on_every_call(cached):
    cached.call()
    resources = deepcopy(cached.resources)
    resources["secondary"]["project_sha256"] = "e" * 64
    cached.cache._resources = lambda alias, root: resources[alias]
    with pytest.raises(ValueError, match="resource identities"):
        cached.call()


def test_loaded_module_path_change_refused_even_when_source_bytes_match(cached, monkeypatch):
    cached.call()
    monkeypatch.setattr(registration, "__file__", str(cached.source))
    with pytest.raises(ValueError, match="instance or path"):
        cached.call()


def test_first_full_verification_failure_is_not_cached_or_retried(cached):
    calls = []
    def fails(*args, **kwargs):
        calls.append(1)
        raise ValueError("full proof refused")
    cached.cache._full = fails
    with pytest.raises(ValueError, match="full proof refused"):
        cached.call()
    with pytest.raises(ValueError, match="invalidated"):
        cached.call()
    assert calls == [1]


def test_no_serialization_or_cross_process_reuse(cached, monkeypatch):
    cached.call()
    with pytest.raises(TypeError, match="cannot be serialized"):
        pickle.dumps(cached.cache)
    monkeypatch.setattr(verification.os, "getpid", lambda: cached.cache._pid + 1)
    with pytest.raises(ValueError, match="invalidated"):
        cached.call()


def test_prospective_helper_binding_required_before_full_proof(cached):
    changed = deepcopy(cached.value)
    changed["source_sha256"].pop(verification.SOURCE)
    write(cached.registration_path, seal(changed, "registration_sha256"))
    with pytest.raises(ValueError, match="bind this verifier"):
        cached.call()
    assert cached.full_calls == []


def test_historical_namespace_is_rehashed_under_coordinator_not_current_root(cached):
    # This boundary fixture substitutes full semantic replay; normal production
    # first use still invokes the original historical child through verify().
    coordination = cached.root.parent
    historical = cached.root / "outputs/historical-proof"
    write(historical / "preservation.json", {"fixture": "preserved sources"})
    write(historical / "operation.json", {"reward": 1})
    prefix = historical.relative_to(coordination).as_posix()
    proof = {"binding_domain": "coordination_root", "source_root": prefix,
        "preservation_sha256": r0.sha(historical / "preservation.json"),
        "evidence_sha256": {prefix + "/" + name: r0.sha(historical / name)
                            for name in ("preservation.json", "operation.json")},
        "runtime_sources": {verification.SOURCE: r0.sha(cached.root / verification.SOURCE)}}
    reg = deepcopy(cached.value)
    reg.update(coordination_root=str(coordination), grader_proof=seal(proof, "proof_sha256"))
    seal(reg, "registration_sha256")
    write(cached.registration_path, reg)
    checker = verification.InProcessVerifier(full_verify=lambda *a, **k: deepcopy(reg),
        resource_resolver=lambda alias, root: deepcopy(cached.resources[alias]))
    assert checker(cached.registration_path, root=cached.root) == reg
    write(historical / "operation.json", {"reward": 0})
    with pytest.raises(ValueError, match="Immutable"):
        checker(cached.registration_path, root=cached.root)


@pytest.fixture
def cached_continuation(prepared, monkeypatch):
    state = prepared()
    sources = copy_sources(state.root, monkeypatch)
    admission = continuation._read(state.root / "outputs/admission.json")
    admission_path = state.root / "outputs/cache-admission/receipt.json"
    write(admission_path, seal(admission, "receipt_sha256"))
    folder = state.root / "outputs/cache-payload"
    manifest = {"pack": "b-code", "rung": "sft", "adapter_slot": 5,
        "admission": {"path": admission_path.relative_to(state.root).as_posix(),
            "file_sha256": r0.sha(admission_path), "receipt_sha256": admission["receipt_sha256"]},
        "source_sha256": sources,
        "data_bindings": {"data/train.jsonl": r0.sha(state.root / "data/train.jsonl")}, "files": {}}
    for split in ("train", "validation"):
        for name in (split + ".jsonl", split + ".row-map.jsonl"):
            write(folder / name, [{"fixture": split}], lines=True)
        raw, mapping = folder / (split + ".jsonl"), folder / (split + ".row-map.jsonl")
        manifest["files"][split] = {"path": raw.relative_to(state.root).as_posix(), "sha256": r0.sha(raw),
            "row_map": {"path": mapping.relative_to(state.root).as_posix(), "sha256": r0.sha(mapping)}}
    payload_path = folder / "payload-manifest.json"
    write(payload_path, seal(manifest, "manifest_sha256"))
    monkeypatch.setattr(continuation.training_payload, "verify", lambda *a, **k: deepcopy(manifest))
    target = state.root / "outputs/cache-continuation"
    continued = continuation.prepare(payload_path, target, attempt_id="single-90a", root=state.root)
    continued_path = target / "continuation.json"
    price = state.root / "data/price.json"
    write(price, {"fixture": "price"})
    resources = {alias: {"alias": alias, "identity": alias} for alias in ("primary", "secondary")}
    reg = {"attempt_id": "single-90a", "pack": "b-code", "rung": "sft", "adapter_slot": 5,
        "coordination_root": str(state.root), "resources": resources, "source_sha256": sources,
        "payload": continued["payload"], "continuation": {
            "path": continued_path.relative_to(state.root).as_posix(), "file_sha256": r0.sha(continued_path),
            "manifest_sha256": continued["manifest_sha256"]},
        "cost_estimate": {"price_source": {"path": "data/price.json", "sha256": r0.sha(price)}},
        "grader_proof": None}
    registration_path = state.root / "outputs/cache-runtime/registration.json"
    write(registration_path, seal(reg, "registration_sha256"))
    calls = []
    def full(path, *, root):
        calls.append(1)
        assert path == registration_path and root == state.root
        continuation.verify(continued_path, root=root)
        return deepcopy(reg)
    state.cache = verification.InProcessVerifier(full_verify=full,
        resource_resolver=lambda alias, root: deepcopy(resources[alias]))
    state.call = lambda: state.cache(registration_path, root=state.root)
    state.target, state.calls, state.cache_reg = target, calls, reg
    return state


def test_real_mutable_hc3_start_and_result_remain_valid_without_full_replay(cached_continuation):
    state = cached_continuation
    assert state.call() == state.cache_reg
    def operation():
        assert ExperimentLedger(state.target).read()[-1]["decision"] == "training_started"
        assert state.call() == state.cache_reg
        return {"job_id": "fixture-no-cloud"}
    result = hillclimb.run_training(state.target, operation, attempt_id="single-90a", rung="sft",
        execute=True, approve_billable=True, root=state.root)
    assert result["decision"] == "training_submitted" and state.call() == state.cache_reg
    assert state.calls == [1]


@pytest.mark.parametrize("defect", ["wrong_rung", "boolean_type", "foreign_attempt", "export_marker"])
def test_mutable_continuation_tamper_is_independently_rejected(cached_continuation, defect):
    state = cached_continuation
    state.call()
    head = state.head
    row = {key: head[key] for key in ("package", "split_hashes", "configuration", "measurement_source")}
    row.update(kind="training", metrics={}, cost={}, latency={},
        gates={"G1": head["gates"]["G1"], "G7": gate7(execute=True, approve_billable=True)},
        headroom_event_id=head["event_id"], training_rung="sft", attempt_id="single-90a-start",
        decision="training_started", reason="Explicit offline fixture")
    if defect == "wrong_rung":
        row["training_rung"] = "rft"
    elif defect == "boolean_type":
        row["gates"]["G7"]["passed"] = 1
    elif defect == "foreign_attempt":
        row["attempt_id"] = "different-start"
    else:
        write(state.target / "ledger-snapshot.json", {"fixture": "export"})
    ExperimentLedger(state.target).append(row)
    with pytest.raises(ValueError):
        state.call()
    assert state.calls == [1]
