"""Notice outcomes and operator reconciliation, with every bus call mocked."""
from copy import deepcopy
import json
import subprocess
from types import SimpleNamespace

import pytest

from labs.lab01 import pipeline


@pytest.fixture
def notice_state(tmp_path, monkeypatch):
    (tmp_path / ".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(pipeline.subprocess, "run", lambda *a, **k: pytest.fail("unexpected external notice call"))
    state = {"binding": {"owner_task": "T900", "workflow_task": "T901"},
             "gate": {"identity": {"name": "fsi-lab01-base-fixture"}}}
    return state, tmp_path / "outputs/pipeline.json"


def saved(journal):
    return json.loads(journal.read_text(encoding="utf-8"))


def recipient(command):
    return next(part.removeprefix("task_id=") for part in command if part.startswith("task_id="))


def test_validation_rejection_is_retryable_without_repeating_successful_recipient(notice_state, monkeypatch):
    state, journal = notice_state
    calls = []

    def reject_once(command, **kwargs):
        task = recipient(command)
        calls.append(task)
        assert kwargs["capture_output"] and kwargs["text"] and kwargs["check"]
        assert saved(journal)["notices"][task] == "pending"
        if calls == ["T900", "T901"]:
            raise subprocess.CalledProcessError(2, command, stderr="Not done: unknown task T901")
        return SimpleNamespace(stdout='{"ok": true}')

    monkeypatch.setattr(pipeline.subprocess, "run", reject_once)
    with pytest.raises(RuntimeError, match="Notice failed"):
        pipeline.publish_gate(state, journal, "T900", "T901")
    resumed = saved(journal)
    assert resumed["notices"] == {"T900": "recorded", "T901": "failed"}
    assert resumed["notice_errors"][-1]["stderr"] == "Not done: unknown task T901"
    pipeline.publish_gate(resumed, journal, "T900", "T901")
    assert calls == ["T900", "T901", "T901"]
    assert saved(journal)["notices"] == {"T900": "recorded", "T901": "recorded"}


@pytest.mark.parametrize("failure", ["timeout", "crash", "unclassified_rejection", "os_error"])
def test_uncertain_send_is_journalled_and_never_replayed(notice_state, monkeypatch, failure):
    state, journal = notice_state
    calls = []

    def fail(command, **kwargs):
        calls.append(recipient(command))
        if failure == "timeout":
            raise subprocess.TimeoutExpired(command, 60, stderr=b"bus response unavailable")
        if failure == "crash":
            raise subprocess.CalledProcessError(1, command, stderr="Traceback after possible append")
        if failure == "unclassified_rejection":
            raise subprocess.CalledProcessError(2, command, stderr="Not done: storage write failed")
        raise OSError("process outcome unavailable")

    monkeypatch.setattr(pipeline.subprocess, "run", fail)
    with pytest.raises(RuntimeError, match="Notice unknown"):
        pipeline.publish_gate(state, journal, "T900", "T901")
    resumed = saved(journal)
    assert resumed["notices"] == {"T900": "unknown"}
    assert resumed["notice_errors"][-1]["status"] == "unknown"
    with pytest.raises(RuntimeError, match="unknown send outcome"):
        pipeline.publish_gate(resumed, journal, "T900", "T901")
    assert calls == ["T900"]
    assert saved(journal) == resumed


@pytest.mark.parametrize("outcome", ["recorded", "absent"])
@pytest.mark.parametrize("previous", ["pending", "unknown", "failed"])
def test_operator_reconciliation_is_saved_and_controls_retry(notice_state, monkeypatch, outcome, previous):
    state, journal = notice_state
    state["notices"] = {"T900": previous, "T901": "recorded"}
    pipeline.reconcile_notices(state, journal, ["T900=" + outcome])
    resumed = saved(journal)
    reconciliation = resumed["notice_reconciliations"][-1]
    assert reconciliation == {"at": reconciliation["at"], "task": "T900", "previous": previous,
                              "outcome": outcome, "basis": "operator checked BuildCoordinator history"}
    assert reconciliation["at"]
    assert resumed["notices"]["T900"] == ("recorded" if outcome == "recorded" else "failed")
    calls = []
    monkeypatch.setattr(pipeline.subprocess, "run", lambda command, **k: calls.append(recipient(command)))
    pipeline.publish_gate(resumed, journal, "T900", "T901")
    assert calls == ([] if outcome == "recorded" else ["T900"])
    assert saved(journal)["notices"] == {"T900": "recorded", "T901": "recorded"}
    assert saved(journal)["notice_reconciliations"] == [reconciliation]


@pytest.mark.parametrize("decision", ["T902=recorded", "T900=retry", "T0=absent", "T900", "T900=recorded=absent"])
def test_invalid_reconciliation_recipient_or_resolution_changes_nothing(notice_state, decision):
    state, journal = notice_state
    state["notices"] = {"T900": "unknown"}
    before = deepcopy(state)
    with pytest.raises(ValueError):
        pipeline.reconcile_notices(state, journal, [decision])
    assert state == before
    assert not journal.exists()


@pytest.mark.parametrize("previous", [None, "recorded"])
def test_reconciliation_cannot_invent_or_unrecord_a_notice(notice_state, previous):
    state, journal = notice_state
    state["notices"] = {} if previous is None else {"T900": previous}
    before = deepcopy(state)
    with pytest.raises(ValueError, match="failed or uncertain"):
        pipeline.reconcile_notices(state, journal, ["T900=absent"])
    assert state == before and not journal.exists()


def test_cli_accepts_repeated_reconciliation_decisions(notice_state, monkeypatch):
    _, journal = notice_state
    captured = []
    monkeypatch.setattr(pipeline, "run_pipeline", captured.append)
    monkeypatch.setattr(pipeline.os, "chdir", lambda _: None)
    monkeypatch.setattr(pipeline.sys, "argv", ["pipeline", "--baseline-receipt", str(journal.parent / "base.json"),
        "--public-receipt", str(pipeline.ROOT / "evidence/base.json"), "--journal", str(journal),
        "--owner-task", "T900", "--workflow-task", "T901", "--reconcile-notice", "T900=recorded",
        "--reconcile-notice", "T901=absent"])
    pipeline.main()
    assert len(captured) == 1
    assert captured[0].reconcile_notice == ["T900=recorded", "T901=absent"]
