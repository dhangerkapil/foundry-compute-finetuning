"""Historical source-domain boundaries; mocked children are labelled explicitly.

The optional preserved-snapshot test executes the real isolated verifier when
the local ignored evidence exists. Other tests use synthetic source bytes and
a mocked child result to challenge parent binding and reconstruction checks.
"""
from copy import deepcopy
import ast
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from labs.hc4 import rft_grader, training_grader_proof as proof
from labs.hc4 import training_registration as registration
from labs.hc4.tests.test_training_registration import registered_input
from labs.hc4.tests.test_training_payload import prepared_input
from labs.hc4.tests.test_training_transport import work, grader_evidence


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


@pytest.fixture
def preserved(tmp_path, monkeypatch):
    root, source = tmp_path, "outputs/history"
    folder = "outputs/grader"
    snapshot, captured = root / source, root / source / folder
    for relative in proof.SOURCE_PATHS | proof.INPUT_PATHS:
        path = snapshot / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(("# Synthetic source-domain fixture: " + relative + "\n").encode())
    resource = {"alias": "primary", "route": "project", "account_sha256": "a" * 64}
    reg = {"coordination_root": str(root), "resource": resource,
        "grader": rft_grader.grader_config(), "grader_source_sha256": rft_grader.source_sha256(),
        "samples": [{"id": "native-" + str(i)} for i in range(14)],
        "source_sha256": {p: proof._sha(snapshot / p) for p in proof.SOURCE_PATHS},
        "inputs_sha256": {p: proof._sha(snapshot / p) for p in proof.INPUT_PATHS}}
    reg["registration_sha256"] = proof._canonical(reg)
    write(captured / "registration.json", reg)
    for name in ("summary.json", "capture-claim.json"):
        write(captured / name, {"fixture": name})
    for op in [{"id": "validate"}] + reg["samples"]:
        for suffix in (".intent.json", ".result.json"):
            write(captured / ("primary-" + op["id"] + suffix), {"fixture": op})
    saved = {"status": "historical_source_and_inputs_preserved", "source_files": len(proof.SOURCE_PATHS),
        "input_files": len(proof.INPUT_PATHS), "registration_sha256": reg["registration_sha256"],
        "bindings": {**reg["source_sha256"], **reg["inputs_sha256"]},
        "raw_capture_sha256": {p.name: proof._sha(p) for p in captured.iterdir()}}
    write(snapshot / "preservation.json", saved)
    for relative in proof.SOURCES:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((proof.ROOT / relative).read_bytes())
    state = SimpleNamespace(root=root, source=source, folder=folder, snapshot=snapshot,
        captured=captured, reg=reg, saved=saved, resource=resource, calls=[])
    state.manifest_sha = proof._sha(snapshot / "preservation.json")
    def child(contract, *, snapshot, coordination):
        state.calls.append(deepcopy(contract))
        raw_bindings = {**reg["source_sha256"], **reg["inputs_sha256"],
            **{folder + "/" + name: digest for name, digest in saved["raw_capture_sha256"].items()}}
        raw = {"task": "T90", "status": "verified_primary_project_grader", "training_authorized": False,
            "folder": folder, "resource": resource, "registration_sha256": reg["registration_sha256"],
            "grader_source_sha256": reg["grader_source_sha256"], "operations": 15,
            "evidence_sha256": raw_bindings, "verifier_sha256": contract["runtime_sources"][proof.REPLAY]}
        raw["proof_sha256"] = proof._canonical(raw)
        loaded = {name: {"relative_path": relative, "sha256": reg["source_sha256"][relative]} for name, relative in (
            ("labs.hc4.grader_project_probe", "labs/hc4/grader_project_probe.py"),
            ("labs.hc4.rft_grader", "labs/hc4/rft_grader.py"))}
        loaded.update({"labs": {"namespace_paths": ["labs"]},
            "fsi_ft.stats": {"runtime_path": proof.STATS, "sha256": contract["runtime_sources"][proof.STATS]}})
        result = {"status": "verified_historical_grader_child", "contract_sha256": proof._canonical(contract),
            "refusal_checks": ["network", "subprocess", "write"], "source_files": len(proof.SOURCE_PATHS),
            "input_files": len(proof.INPUT_PATHS), "proof": raw, "loaded_modules": loaded}
        return SimpleNamespace(returncode=0, stdout=json.dumps(result), stderr="")
    state.child = child
    monkeypatch.setattr(proof, "_run_child", child)
    def verify():
        return proof.verify(folder, resource, proof_source_root=source,
            preservation_sha256=state.manifest_sha, coordination_root=root, root=root)
    state.verify = verify
    return state


def test_parent_namespaces_every_original_binding_and_replays_on_each_verification(preserved):
    first = preserved.verify()
    assert first == preserved.verify()
    assert len(preserved.calls) == 2
    assert first["binding_domain"] == "coordination_root"
    assert first["source_root"] == preserved.source
    assert len(first["evidence_sha256"]) == 72
    assert all(path.startswith("outputs/history/") for path in first["evidence_sha256"])
    assert "harness/fsi_ft/cleanup.py" not in first["evidence_sha256"]
    assert first["runtime_sources"] == proof._runtime_sources(preserved.root)
    assert first["proof_sha256"] == proof._canonical({k: v for k, v in first.items() if k != "proof_sha256"})


@pytest.mark.parametrize("path", ["../history", "/outputs/history", "outputs//history", "outputs/history/",
    "outputs/../history", "C:/other", "outputs\\history"])
def test_path_variants_cannot_escape_or_alias_a_source_domain(preserved, path):
    with pytest.raises(ValueError):
        proof.verify(preserved.folder, preserved.resource, proof_source_root=path,
            preservation_sha256=preserved.manifest_sha, coordination_root=preserved.root, root=preserved.root)
    assert not preserved.calls


@pytest.mark.parametrize("relative", ["harness/fsi_ft/cleanup.py", "data/packs/b-code/round3/train.jsonl",
    "outputs/grader/primary-native-0.result.json", "preservation.json"])
def test_original_artifact_drift_refuses_before_child(preserved, relative):
    path = preserved.snapshot / relative
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="changed"):
        preserved.verify()
    assert not preserved.calls


def test_source_root_symlink_cannot_rebind_snapshot_identity(preserved):
    alias = preserved.root / "outputs/alias"
    try:
        alias.symlink_to(preserved.snapshot, target_is_directory=True)
    except OSError:
        pytest.skip("Local OS does not permit directory symlink creation")
    with pytest.raises(ValueError, match="alias"):
        proof.verify(preserved.folder, preserved.resource, proof_source_root="outputs/alias",
            preservation_sha256=preserved.manifest_sha, coordination_root=preserved.root, root=preserved.root)
    assert not preserved.calls


def test_rehashed_manifest_cannot_name_a_sealed_input(preserved, monkeypatch):
    forbidden = "data/packs/b-code/sealed-v3/items.jsonl"
    preserved.saved["bindings"][forbidden] = "a" * 64
    write(preserved.snapshot / "preservation.json", preserved.saved)
    preserved.manifest_sha = proof._sha(preserved.snapshot / "preservation.json")
    original = proof._sha
    def guarded(path):
        assert forbidden not in Path(path).as_posix()
        return original(path)
    monkeypatch.setattr(proof, "_sha", guarded)
    with pytest.raises(ValueError, match="allowlist"):
        preserved.verify()
    assert not preserved.calls


@pytest.mark.parametrize("field", ["resource", "grader", "grader_source_sha256"])
def test_rebound_history_cannot_replace_current_resource_or_native_grader(preserved, field):
    value = preserved.reg
    value[field] = {"fixture": "other"} if field != "grader_source_sha256" else "f" * 64
    value["registration_sha256"] = proof._canonical({k: v for k, v in value.items() if k != "registration_sha256"})
    write(preserved.captured / "registration.json", value)
    preserved.saved["registration_sha256"] = value["registration_sha256"]
    preserved.saved["raw_capture_sha256"]["registration.json"] = proof._sha(preserved.captured / "registration.json")
    write(preserved.snapshot / "preservation.json", preserved.saved)
    preserved.manifest_sha = proof._sha(preserved.snapshot / "preservation.json")
    with pytest.raises(ValueError, match="configured primary or current native grader"):
        preserved.verify()
    assert not preserved.calls


@pytest.mark.parametrize("relative", ["labs/hc4/training_grader_proof.py", "labs/hc4/training_grader_replay.py",
                                      "harness/fsi_ft/stats.py"])
def test_current_runtime_helpers_must_match_loaded_bundle(preserved, relative):
    path = preserved.root / relative
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="executing helper"):
        preserved.verify()
    assert not preserved.calls


@pytest.mark.parametrize("defect", ["exit", "stderr", "status", "contract", "operations", "source",
    "loaded-alias", "namespace", "refusal", "evidence", "duplicate-json", "raw-hash", "timeout"])
def test_child_success_is_not_a_sufficient_proof(preserved, monkeypatch, defect):
    def child(*args, **kwargs):
        if defect == "timeout":
            raise subprocess.TimeoutExpired("fixed child", proof.CHILD_TIMEOUT_SECONDS)
        completed = preserved.child(*args, **kwargs)
        if defect == "exit":
            completed.returncode = 1
        elif defect == "stderr":
            completed.stderr = "unexpected diagnostics"
        elif defect == "duplicate-json":
            completed.stdout = '{"status":"a","status":"b"}'
        else:
            value = json.loads(completed.stdout)
            if defect == "status": value["status"] = "passed"
            elif defect == "contract": value["contract_sha256"] = "f" * 64
            elif defect == "operations": value["proof"]["operations"] = 14
            elif defect == "source": value["proof"]["verifier_sha256"] = "f" * 64
            elif defect == "loaded-alias": value["loaded_modules"]["labs.hc4.rft_grader"] = value["loaded_modules"]["labs.hc4.grader_project_probe"]
            elif defect == "namespace": value["loaded_modules"]["labs"]["namespace_paths"] = ["foreign"]
            elif defect == "refusal": value["refusal_checks"] = ["network"]
            elif defect == "evidence": value["proof"]["evidence_sha256"].pop("harness/fsi_ft/cleanup.py")
            elif defect == "raw-hash": value["proof"]["proof_sha256"] = "f" * 64
            if defect == "evidence":
                value["proof"]["proof_sha256"] = proof._canonical({k: v for k, v in value["proof"].items() if k != "proof_sha256"})
            completed.stdout = json.dumps(value)
        return completed
    monkeypatch.setattr(proof, "_run_child", child)
    with pytest.raises((ValueError, subprocess.TimeoutExpired)):
        preserved.verify()


def test_parent_postcheck_detects_original_source_changed_during_child(preserved, monkeypatch):
    def child(*args, **kwargs):
        answer = preserved.child(*args, **kwargs)
        path = preserved.snapshot / "harness/fsi_ft/cleanup.py"
        path.write_bytes(path.read_bytes() + b"\n")
        return answer
    monkeypatch.setattr(proof, "_run_child", child)
    with pytest.raises(ValueError, match="changed"):
        preserved.verify()


def test_child_launcher_uses_fixed_isolated_command_and_finite_timeout(tmp_path, monkeypatch):
    received = []
    monkeypatch.setattr(proof.subprocess, "run", lambda *args, **kwargs: received.append((args, kwargs)))
    proof._run_child({"command": "ignored-receipt-command"}, snapshot=tmp_path, coordination=tmp_path)
    args, kwargs = received[0]
    assert args[0] == [str(Path(proof.sys._base_executable).resolve()), "-I", "-S", "-B",
                       str(Path(proof.__file__).resolve()), "--child"]
    assert kwargs["shell"] is False and kwargs["timeout"] == 45
    assert set(kwargs["env"]).issubset({"SystemRoot", "WINDIR", "TEMP", "TMP"})


def test_raw_replay_preserves_every_original_transport_verifier_ast():
    from labs.hc4 import training_transport, training_grader_replay
    original = ast.parse(Path(training_transport.__file__).read_text(encoding="utf-8-sig"))
    extracted = ast.parse(Path(training_grader_replay.__file__).read_text(encoding="utf-8-sig"))
    for name in ("_require", "timestamp", "_seal", "verify_primary_grader_proof"):
        before = next(node for node in original.body if isinstance(node, ast.FunctionDef) and node.name == name)
        after = next(node for node in extracted.body if isinstance(node, ast.FunctionDef) and node.name == name)
        assert ast.dump(before, include_attributes=False) == ast.dump(after, include_attributes=False)


def test_real_preserved_snapshot_replays_without_service_operations():
    """Local integration evidence, explicitly skipped when ignored history is absent."""
    from labs.hc4 import training_transport
    source = "outputs/t90-resume/grader-project-90b-source"
    manifest = proof.ROOT / source / "preservation.json"
    if not manifest.exists() or not (proof.ROOT / ".env").exists():
        pytest.skip("This integration needs locally preserved, ignored historical proof and mapped configuration")
    before = proof._sha(manifest)
    resource = training_transport.expected_resource("primary", proof.ROOT)
    value = proof.verify("outputs/hc4/grader-project-90b", resource, proof_source_root=source,
        preservation_sha256=before, coordination_root=proof.ROOT, root=proof.ROOT)
    assert value["operations"] == 15 and value["training_authorized"] is False
    assert value["refusal_checks"] == ["network", "subprocess", "write"]
    assert proof._sha(manifest) == before


def historical_registration(state, monkeypatch):
    """Mock only the isolated proof boundary; exercise real registration reconstruction."""
    state.build_payload(rung="rft")
    artifact = state.root / "outputs/history/harness/fsi_ft/cleanup.py"
    artifact.parent.mkdir(parents=True)
    artifact.write_text("# A separately preserved historical cleanup version.\n", encoding="utf-8")
    recorded = {"folder": "outputs/grader", "source_root": "outputs/history",
        "preservation_sha256": "b" * 64, "binding_domain": "coordination_root",
        "status": "verified_primary_project_grader", "grader": rft_grader.grader_config(),
        "grader_source_sha256": rft_grader.source_sha256(), "operations": 15,
        "evidence_sha256": {artifact.relative_to(state.root).as_posix(): proof._sha(artifact)}}
    calls = []
    def verify(folder, expected, **kwargs):
        assert folder == "outputs/grader" and expected == state.resources["primary"]
        assert kwargs == {"proof_source_root": "outputs/history", "preservation_sha256": "b" * 64,
                          "coordination_root": state.root, "root": state.root}
        calls.append(True)
        return deepcopy(recorded)
    monkeypatch.setattr(proof, "verify", verify)
    path = state.root / "outputs/training-attempt/registration.json"
    value = registration.prepare(state.manifest_path, path.parent, attempt_id="fixture-90a",
        suffix="fsi-hc4-fixture-90a", grader_folder="outputs/grader", grader_source_root="outputs/history",
        grader_preservation_sha256="b" * 64, root=state.root)
    return path, value, calls, artifact


def test_registration_reconstruction_retains_separate_source_domain(registered_input, monkeypatch):
    path, value, calls, _ = historical_registration(registered_input, monkeypatch)
    assert registration.verify(path, root=registered_input.root) == value
    assert len(calls) == 2
    assert value["grader_proof"]["source_root"] == "outputs/history"
    assert value["grader_proof"]["binding_domain"] == "coordination_root"


def test_registration_postchecks_historical_domain_after_child(registered_input, monkeypatch):
    path, _, _, artifact = historical_registration(registered_input, monkeypatch)
    artifact.write_bytes(artifact.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Historical grader evidence changed"):
        registration.verify(path, root=registered_input.root)


def test_sft_cannot_carry_unused_historical_proof(registered_input):
    state = registered_input
    state.build_payload()
    with pytest.raises(ValueError, match="unused RFT proof"):
        registration.prepare(state.manifest_path, state.root / "outputs/training-attempt",
            attempt_id="fixture-90a", suffix="fsi-hc4-fixture-90a", root=state.root,
            grader_source_root="outputs/history", grader_preservation_sha256="b" * 64)


def continuation_registration(state, monkeypatch, *, defect=None):
    """Mock expensive continuation replay; exercise exact registration reference checks."""
    from labs.hc4 import training_continuation
    state.build_payload()
    directory = state.root / "outputs/continuation"
    measurement = directory / "measurements/head.json"
    write(measurement, {"fixture": "immutable copied measurement"})
    directory.joinpath("ledger.jsonl").write_text("original prefix\n", encoding="utf-8")
    continued = {"attempt_id": "fixture-90a", "pack": "b-code", "rung": "sft", "adapter_slot": 5,
        "payload": {"path": state.manifest_path.relative_to(state.root).as_posix(),
                    "file_sha256": proof._sha(state.manifest_path), "manifest_sha256": state.manifest["manifest_sha256"]},
        "ledger_path": "outputs/continuation/ledger.jsonl",
        "evidence_sha256": {measurement.relative_to(state.root).as_posix(): proof._sha(measurement)}}
    if defect == "attempt": continued["attempt_id"] = "another-attempt"
    elif defect == "slot": continued["adapter_slot"] = 1
    elif defect == "payload": continued["payload"]["file_sha256"] = "f" * 64
    elif defect == "mutable-ledger": continued["evidence_sha256"][continued["ledger_path"]] = proof._sha(directory / "ledger.jsonl")
    continued["manifest_sha256"] = proof._canonical(continued)
    write(directory / "continuation.json", continued)
    calls = []
    def verify(path, *, root):
        assert path == directory / "continuation.json" and root == state.root
        calls.append(True)
        return deepcopy(continued)
    monkeypatch.setattr(training_continuation, "verify", verify)
    path = state.root / "outputs/training-attempt/registration.json"
    value = registration.prepare(state.manifest_path, path.parent, attempt_id="fixture-90a",
        suffix="fsi-hc4-fixture-90a", continuation_folder=directory, root=state.root)
    return path, value, calls, directory, measurement


def test_registration_replays_continuation_and_freezes_only_immutable_lineage(registered_input, monkeypatch):
    state = registered_input
    path, value, calls, directory, _ = continuation_registration(state, monkeypatch)
    assert value["continuation"]["path"] == "outputs/continuation/continuation.json"
    assert registration.verify(path, root=state.root) == value and len(calls) == 2
    # The continuation verifier owns the allowed suffix policy. Registration
    # must not bind the full destination ledger, which necessarily changes.
    directory.joinpath("ledger.jsonl").write_text("original prefix\ntraining start\n", encoding="utf-8")
    assert registration.verify(path, root=state.root) == value and len(calls) == 3


@pytest.mark.parametrize("defect", ["attempt", "slot", "payload", "mutable-ledger"])
def test_registration_rejects_foreign_or_mutable_continuation_binding(registered_input, monkeypatch, defect):
    with pytest.raises(ValueError, match="Continuation differs|Mutable continuation ledger"):
        continuation_registration(registered_input, monkeypatch, defect=defect)
    assert not (registered_input.root / "outputs/training-attempt").exists()


def test_registration_postchecks_copied_continuation_measurements(registered_input, monkeypatch):
    path, _, _, _, measurement = continuation_registration(registered_input, monkeypatch)
    measurement.write_bytes(measurement.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="evidence changed"):
        registration.verify(path, root=registered_input.root)
