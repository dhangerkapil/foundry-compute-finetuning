"""Pre-cleanup failures retain deadline enforcement without replay or early deletion."""
from datetime import timedelta
import subprocess

import pytest

from labs.lab01 import pipeline
from labs.lab01.tests.test_pipeline_expiry import expiry_fixture, put


def set_short_deadline(fx):
    deadline = fx.now + timedelta(seconds=45)
    fx.receipt["delete_by"] = deadline.isoformat()
    fx.state["binding"]["delete_by"] = deadline.isoformat()
    put(fx.args.baseline_receipt, fx.receipt)
    put(fx.args.public_receipt, fx.receipt)
    return deadline


def inject_guard_clock(fx, monkeypatch, *, observer_closes=False):
    pauses = []
    actual = pipeline.guard_until_expiry

    def advance(seconds):
        pauses.append(seconds)
        fx.clock[0] += timedelta(seconds=seconds)
        if observer_closes:
            closed = {**fx.receipt, "status": "deleted", "deleted_at": fx.clock[0].isoformat()}
            put(fx.args.baseline_receipt, closed)
            put(fx.args.public_receipt, closed)

    monkeypatch.setattr(pipeline, "guard_until_expiry", lambda *args: actual(*args, sleep=advance))
    return pauses


def gate_message(command):
    return any(value.startswith("text=Baseline cleanup gate passed:") for value in command)


@pytest.mark.parametrize("failure", ["batch", "gate_notice", "saved_unknown", "public_evidence"])
def test_pre_cleanup_failure_keeps_guard_until_deadline(expiry_fixture, monkeypatch, failure):
    fx = expiry_fixture
    deadline = set_short_deadline(fx)
    pauses = inject_guard_clock(fx, monkeypatch)
    actual_external = pipeline.subprocess.run
    attempted = []

    def external(command, **kwargs):
        if command[1:3] == ["-m", "labs.lab01.batch"]:
            attempted.append("batch")
            assert kwargs["timeout"] == 45
            raise subprocess.CalledProcessError(1, command, stderr="mock stale observer stopped batch")
        if gate_message(command):
            attempted.append("gate_notice")
            if failure == "gate_notice":
                raise subprocess.TimeoutExpired(command, 60)
        if command[1:4] == ["-m", "labs.lab00.managed_base", "delete"]:
            assert fx.clock[0] >= deadline, "failure handler deleted before the fixed deadline"
        return actual_external(command, **kwargs)

    monkeypatch.setattr(pipeline.subprocess, "run", external)
    if failure == "batch":
        fx.args.baseline_already_started = False
    else:
        fx.state["gate"] = {"identity": fx.identity}
    if failure == "saved_unknown":
        fx.state["notices"] = {"T900": "unknown"}
    if failure == "public_evidence":
        actual_evidence = pipeline.save_evidence
        writes = []

        def fail_first_publication(*args):
            writes.append(True)
            if len(writes) == 1:
                raise PermissionError("mock public evidence is temporarily locked")
            return actual_evidence(*args)

        monkeypatch.setattr(pipeline, "save_evidence", fail_first_publication)
    put(fx.args.journal, fx.state)
    with pytest.raises(RuntimeError, match="lifetime ended"):
        pipeline.run_pipeline(fx.args)
    assert pauses == [20, 20, 5]
    assert fx.clock[0] == deadline
    assert [item["operation"] for item in fx.calls].count("delete") == 1
    assert attempted == {"batch": ["batch"], "gate_notice": ["gate_notice"],
                         "saved_unknown": [], "public_evidence": []}[failure]
    saved = pipeline.read(fx.args.journal)
    assert saved["phase"] == "failed_no_admission"
    assert saved["cleanup"]["status"] == "deleted"
    assert saved.get("admitted", {}) == {}
    assert saved["failure"]["reason"] == "baseline_deadline_expired"
    if failure == "gate_notice":
        assert saved["notices"]["T900"] == "unknown"
    if failure == "saved_unknown":
        assert saved["notices"] == {"T900": "unknown"}


def test_guard_exits_when_observer_closes_before_deadline_without_another_delete(expiry_fixture, monkeypatch):
    fx = expiry_fixture
    deadline = set_short_deadline(fx)
    pauses = inject_guard_clock(fx, monkeypatch, observer_closes=True)
    fx.state["gate"] = {"identity": fx.identity}
    fx.state["notices"] = {"T900": "unknown"}
    put(fx.args.journal, fx.state)
    with pytest.raises(RuntimeError, match="unknown send outcome"):
        pipeline.run_pipeline(fx.args)
    assert pauses == [20] and fx.clock[0] < deadline
    assert all(item["operation"] == "notice" for item in fx.calls)
    assert all("Pipeline paused" in item["message"] for item in fx.calls)
    assert pipeline.read(fx.args.baseline_receipt)["status"] == "deleted"
    saved = pipeline.read(fx.args.journal)
    assert saved.get("admitted", {}) == {} and "cleanup" not in saved
    assert saved["notices"] == {"T900": "unknown"}


def test_running_batch_timeout_is_bounded_by_remaining_lifetime(expiry_fixture, monkeypatch):
    fx = expiry_fixture
    deadline = set_short_deadline(fx)
    pauses = inject_guard_clock(fx, monkeypatch)
    fx.args.baseline_already_started = False
    actual_external = pipeline.subprocess.run
    attempts = []

    def batch_timeout(command, **kwargs):
        if command[1:3] == ["-m", "labs.lab01.batch"]:
            attempts.append(command)
            assert kwargs["timeout"] == (deadline - fx.clock[0]).total_seconds()
            fx.clock[0] += timedelta(seconds=kwargs["timeout"])
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])
        return actual_external(command, **kwargs)

    monkeypatch.setattr(pipeline.subprocess, "run", batch_timeout)
    with pytest.raises(RuntimeError, match="lifetime ended"):
        pipeline.run_pipeline(fx.args)
    assert len(attempts) == 1 and pauses == []
    assert fx.clock[0] == deadline
    assert [item["operation"] for item in fx.calls].count("delete") == 1
    assert pipeline.read(fx.args.journal).get("admitted", {}) == {}
