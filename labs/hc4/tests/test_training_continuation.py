"""Real HC3 ledger tests with explicitly substituted costly R1/payload boundary."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft import hillclimb, splits
from fsi_ft.ledger import ExperimentLedger
from labs.hc4 import r0, training_continuation as continuation, training_registration


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True) + "\n", encoding="utf-8")


def seal(value, field):
    value[field] = r0.canonical_hash({k: v for k, v in value.items() if k != field})
    return value


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    def create(rung="sft", promote=False):
        root = tmp_path
        source = root / "outputs/r1/b-code"
        paths = {}
        for split in splits.SPLIT_NAMES:
            paths[split] = root / f"data/{split}.jsonl"
            paths[split].parent.mkdir(parents=True, exist_ok=True)
            paths[split].write_text("".join(json.dumps({"input": f"{split} {i}"}) + "\n" for i in range(20)))
        contract = splits.build_contract(paths, {name: n for n, name in enumerate(paths)}, root=root)
        package = {"model": "fixture", "version": "1", "prompt_hash": "a" * 64,
                   "reasoning_setting": "low", "adapter_id": None, "job_id": None,
                   "hyperparameters": {}, "grader_version": "fixture"}
        ids = [splits.input_identity({"input": f"development {i}"}) for i in range(20)]
        arm = {"package": package, "metric": "accuracy", "split": "development",
               "split_sha256": contract["splits"]["development"]["sha256"],
               "observations": [{"case_id": c, "repeat_id": r, "score": int(i < 12)}
                                for i, c in enumerate(ids) for r in range(3)]}
        policy = splits.freeze_evaluation_policy(contract, root=root, output=source, policy={
            "metric": "accuracy", "minimum_gain": 0, "pass_threshold": 1, "agent": False,
            "fixture": True, "slice_cases": {"even": ids[::2], "odd": ids[1::2]}, "seed": 42, "n_resamples": 1000,
            "sla": {"max_cost_per_accepted_usd": 1, "max_latency_p95_seconds": 60},
            "escalation_flags": {"applicable": False, "reason": "Fixture"}})
        config = {"split_contract": contract, "evaluation_policy": str(source / "evaluation-policy.json")}
        if promote:
            prior = deepcopy(arm)
            prior["package"]["prompt_hash"] = "b" * 64
            for i, row in enumerate(prior["observations"]):
                row["score"] = int(i < 4 * 3)
            hillclimb.evaluate_baseline({**config, "attempt_id": "old-baseline", "incumbent": prior}, source, root=root)
            decision = hillclimb.evaluate_attempt({**config, "attempt_id": "prompt-choice", "incumbent": prior,
                "candidate": arm, "fsi": {"incumbent_flag_recall": None, "candidate_flag_recall": None,
                    "suppressed_flags": None, "incumbent_schema_validity": 1, "candidate_schema_validity": 1,
                    "unhandled_errors": 0, "content_safety_passed": True},
                "sla": {"cost_per_accepted_usd": .1, "latency_p95_seconds": 2, "incumbent_latency_p95_seconds": 2}},
                source, root=root)
            assert decision["attempt"]["decision"] == "promote"
            if rung == "rft":
                hillclimb.evaluate_baseline({**config, "attempt_id": "fresh-sft-headroom", "incumbent": arm}, source, root=root)
        head = hillclimb.evaluate_baseline({"attempt_id": "fresh-headroom", "split_contract": contract,
            "evaluation_policy": str(source / "evaluation-policy.json"), "incumbent": arm,
            "rft": rung == "rft"}, source, root=root)
        assert head["gates"]["G1"]["passed"] is True
        bindings = {p.relative_to(root).as_posix(): r0.sha(p) for p in source.rglob("*") if p.is_file()}
        admission = {"receipt_sha256": "a" * 64, "status": "offline_admissible", "execution_enabled": False,
            "G1": head["gates"]["G1"], "pack": "b-code", "rung": rung, "adapter_slot": 5 if rung == "sft" else 7,
            "calibration": "outputs/r1", "headroom_event_id": head["event_id"],
            "incumbent_package": package, "evidence_sha256": bindings}
        admission_path = root / "outputs/admission.json"
        write(admission_path, admission)
        payload = {"manifest_sha256": "b" * 64, "pack": "b-code", "rung": rung,
            "adapter_slot": admission["adapter_slot"], "admission": {
                "path": admission_path.relative_to(root).as_posix(), "file_sha256": r0.sha(admission_path)}}
        payload_path = root / "outputs/payload.json"
        write(payload_path, payload)
        def verify_payload(path, *, root):
            assert Path(path) == payload_path
            assert json.loads(path.read_text()) == payload
            return deepcopy(payload)
        monkeypatch.setattr(continuation.training_payload, "verify", verify_payload)
        manifest = continuation.prepare(payload_path, root / "outputs/continuation",
            attempt_id="single-90a", root=root)
        path = root / "outputs/continuation/continuation.json"
        helper = root / "labs/hc4/training_continuation.py"
        helper.parent.mkdir(parents=True)
        helper.write_bytes(Path(continuation.__file__).read_bytes())
        registration_path = root / "outputs/operation/registration.json"
        reg = seal({"attempt_id": "single-90a", "pack": "b-code", "rung": rung,
            "adapter_slot": admission["adapter_slot"], "payload": manifest["payload"],
            "continuation": {"path": path.relative_to(root).as_posix(), "file_sha256": r0.sha(path),
                             "manifest_sha256": manifest["manifest_sha256"]},
            "source_sha256": {"labs/hc4/training_continuation.py": r0.sha(helper)}}, "registration_sha256")
        write(registration_path, reg)
        def verified(path, *, root):
            assert path == registration_path
            assert json.loads(path.read_text()) == reg
            continuation.verify(root / reg["continuation"]["path"], root=root)
            return deepcopy(reg)
        monkeypatch.setattr(training_registration, "verify", verified)
        return SimpleNamespace(root=root, source=source, manifest=manifest, path=path, reg=reg,
            registration_path=registration_path, destination=path.parent, head=head)
    return create


@pytest.mark.parametrize("rung", ["sft", "rft"])
def test_continuation_preserves_original_and_start_precedes_first_upload(prepared, rung):
    state = prepared(rung)
    original = {p: p.read_bytes() for p in state.source.rglob("*") if p.is_file()}
    assert (state.destination / "ledger.jsonl").read_bytes() == original[state.source / "ledger.jsonl"]
    calls = []
    def operation():
        head = continuation.assert_started(state.registration_path, root=state.root)
        assert head["decision"] == "training_started" and head["gates"]["G7"]["passed"]
        assert head["training_rung"] == rung
        calls.append("first-upload")
        return {"job_id": "ftjob-fixture"}
    result = continuation.run(state.registration_path, operation, root=state.root, execute=True, approve_billable=True)
    assert calls == ["first-upload"] and result["decision"] == "training_submitted"
    assert original == {p: p.read_bytes() for p in original}
    assert continuation.verify(state.path, root=state.root) == state.manifest
    with pytest.raises(ValueError, match="consumed"):
        continuation.run(state.registration_path, operation, root=state.root, execute=True, approve_billable=True)
    with pytest.raises(ValueError, match="persisted"):
        continuation.assert_started(state.registration_path, root=state.root)
    assert calls == ["first-upload"]


def test_failure_is_retained_and_single_start_is_not_replayed(prepared):
    state = prepared()
    def error():
        continuation.assert_started(state.registration_path, root=state.root)
        raise TimeoutError("fixture no response")
    with pytest.raises(TimeoutError):
        continuation.run(state.registration_path, error, root=state.root, execute=True, approve_billable=True)
    rows = ExperimentLedger(state.destination).read()
    assert rows[-1]["decision"] == "training_failed" and rows[-1]["error_type"] == "TimeoutError"
    continuation.verify(state.path, root=state.root)
    with pytest.raises(ValueError, match="consumed"):
        continuation.run(state.registration_path, lambda: pytest.fail("replayed"), root=state.root,
                         execute=True, approve_billable=True)


def test_interrupted_start_without_dispatch_claim_is_already_consumed(prepared):
    state = prepared()
    head = state.head
    row = {key: head[key] for key in ("package", "split_hashes", "configuration", "measurement_source")}
    from fsi_ft.gates import gate7
    row.update(kind="training", metrics={}, cost={}, latency={},
        gates={"G1": head["gates"]["G1"], "G7": gate7(execute=True, approve_billable=True)},
        headroom_event_id=head["event_id"], training_rung="sft", attempt_id="single-90a-start",
        decision="training_started", reason="Fixture interrupted after start")
    ExperimentLedger(state.destination).append(row)
    with pytest.raises((ValueError, FileNotFoundError)):
        continuation.assert_started(state.registration_path, root=state.root)
    with pytest.raises(ValueError, match="consumed"):
        continuation.run(state.registration_path, lambda: pytest.fail("replayed"), root=state.root,
                         execute=True, approve_billable=True)


@pytest.mark.parametrize("execute,approve", [(False, False), (True, False), (False, True)])
def test_billable_flags_precede_any_training_ledger_mutation(prepared, execute, approve):
    state = prepared()
    before = (state.destination / "ledger.jsonl").read_bytes()
    with pytest.raises((ValueError, PermissionError)):
        continuation.run(state.registration_path, lambda: pytest.fail("sent"), root=state.root,
                         execute=execute, approve_billable=approve)
    assert (state.destination / "ledger.jsonl").read_bytes() == before


@pytest.mark.parametrize("which", ["source-ledger", "target-ledger", "source-measurement", "target-measurement", "payload", "admission"])
def test_tampered_lineage_is_rejected_before_send(prepared, which):
    state = prepared()
    ref = next(iter(state.manifest["files"].items()))
    path = {"source-ledger": state.source / "ledger.jsonl", "target-ledger": state.destination / "ledger.jsonl",
        "source-measurement": state.root / ref[1]["source"], "target-measurement": state.root / ref[0],
        "payload": state.root / state.manifest["payload"]["path"],
        "admission": state.root / state.manifest["admission"]["path"]}[which]
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises((ValueError, AssertionError)):
        continuation.run(state.registration_path, lambda: pytest.fail("sent"), root=state.root,
                         execute=True, approve_billable=True)


def test_extra_valid_hash_chained_event_cannot_change_incumbent(prepared):
    state = prepared()
    row = {k: deepcopy(v) for k, v in state.head.items() if k not in {
        "event", "event_id", "sequence", "previous_hash", "event_hash", "schema_version", "recorded_at_utc", "package_hash"}}
    row["attempt_id"] = "unexpected-baseline"
    ExperimentLedger(state.destination).append(row)
    with pytest.raises(ValueError, match="Unrecognized"):
        continuation.verify(state.path, root=state.root)


def test_final_send_detects_original_evidence_drift_after_start(prepared):
    state = prepared()
    sends = []
    def operation():
        path = state.source / "ledger.jsonl"
        path.write_bytes(path.read_bytes() + b" ")
        continuation.assert_started(state.registration_path, root=state.root)
        sends.append(True)
        return {"job_id": "unused"}
    with pytest.raises(ValueError, match="changed"):
        continuation.run(state.registration_path, operation, root=state.root, execute=True, approve_billable=True)
    assert sends == []


def test_unregistered_loaded_source_is_refused(prepared):
    state = prepared()
    (state.root / "labs/hc4/training_continuation.py").write_bytes(b"changed")
    with pytest.raises(ValueError, match="helper"):
        continuation.run(state.registration_path, lambda: pytest.fail("sent"), root=state.root,
                         execute=True, approve_billable=True)


def test_existing_destination_is_never_overwritten(prepared):
    state = prepared()
    with pytest.raises(ValueError, match="already exists"):
        continuation.prepare(state.root / state.manifest["payload"]["path"], state.destination,
                             attempt_id="another", root=state.root)


def test_rehashed_manifest_cannot_misname_the_mutable_ledger(prepared):
    state = prepared()
    altered = deepcopy(state.manifest)
    altered["ledger_path"] = "outputs/continuation/unrelated.jsonl"
    write(state.path, seal(altered, "manifest_sha256"))
    with pytest.raises(ValueError, match="exact ledger"):
        continuation.verify(state.path, root=state.root)


@pytest.mark.parametrize("rung", ["sft", "rft"])
def test_promoted_package_uses_the_fresh_headroom_for_its_own_rung(prepared, rung):
    state = prepared(rung, promote=True)
    result = continuation.run(state.registration_path, lambda: {"job_id": "ftjob-promoted"},
                             root=state.root, execute=True, approve_billable=True)
    assert result["headroom_event_id"] == state.head["event_id"]
    assert result["package"]["prompt_hash"] == "a" * 64
    assert result["configuration"]["rft"] == (rung == "rft")
    assert continuation.verify(state.path, root=state.root) == state.manifest


def test_concurrent_starts_dispatch_at_most_one_operation(prepared, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    state = prepared()
    rendezvous = Barrier(2)
    original = hillclimb.run_training
    calls = []
    def paused(*args, **kwargs):
        rendezvous.wait(timeout=15)
        return original(*args, **kwargs)
    monkeypatch.setattr(hillclimb, "run_training", paused)
    def operation():
        continuation.assert_started(state.registration_path, root=state.root)
        calls.append(True)
        return {"job_id": "ftjob-single"}
    def run():
        try:
            return continuation.run(state.registration_path, operation, root=state.root,
                                    execute=True, approve_billable=True)
        except (ValueError, RuntimeError, FileExistsError) as error:
            return error
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: run(), range(2)))
    assert calls == [True]
    assert sum(isinstance(result, dict) for result in results) == 1
    continuation.verify(state.path, root=state.root)


@pytest.mark.parametrize("defect", ["missing", "partial", "duplicate", "wrong-event"])
def test_partial_or_foreign_dispatch_claim_refuses_final_send(prepared, defect):
    state = prepared()
    sends = []
    def operation():
        path = state.destination / "training-dispatch.json"
        if defect == "missing":
            path.unlink()
        elif defect == "partial":
            path.write_bytes(b'{"registration_sha256":')
        elif defect == "duplicate":
            raw = path.read_text()
            path.write_text(raw.replace('{', '{"attempt_id":"foreign",', 1))
        else:
            value = json.loads(path.read_text())
            value["training_start_event_id"] = "foreign"
            write(path, seal(value, "receipt_sha256"))
        continuation.assert_started(state.registration_path, root=state.root)
        sends.append(True)
        return {"job_id": "never"}
    with pytest.raises((ValueError, FileNotFoundError)):
        continuation.run(state.registration_path, operation, root=state.root, execute=True, approve_billable=True)
    assert not sends


@pytest.mark.parametrize("defect", ["missing-flags", "execute-false", "approve-false", "wrong-status", "wrong-gate",
                                   "numeric-passed", "numeric-execute"])
def test_rehashed_training_tail_requires_the_exact_complete_G7(prepared, defect):
    from fsi_ft.gates import gate7
    state = prepared()
    head = state.head
    row = {key: head[key] for key in ("package", "split_hashes", "configuration", "measurement_source")}
    gate = gate7(execute=True, approve_billable=True)
    if defect == "missing-flags": gate.pop("details")
    elif defect == "execute-false": gate["details"]["execute"] = False
    elif defect == "approve-false": gate["details"]["approve_billable"] = False
    elif defect == "wrong-status": gate["status"] = "fail"
    elif defect == "wrong-gate": gate["gate"] = "G1"
    elif defect == "numeric-passed": gate["passed"] = 1
    elif defect == "numeric-execute": gate["details"]["execute"] = 1
    assert gate["passed"] == True
    row.update(kind="training", metrics={}, cost={}, latency={}, gates={"G1": head["gates"]["G1"], "G7": gate},
        headroom_event_id=head["event_id"], training_rung="sft", attempt_id="single-90a-start",
        decision="training_started", reason="Fixture rehashed contradictory G7")
    ExperimentLedger(state.destination).append(row)
    with pytest.raises(ValueError, match="Unrecognized training event"):
        continuation.verify(state.path, root=state.root)
