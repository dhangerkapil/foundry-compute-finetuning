"""Offline lifecycle tests: bounded wait, once-only stages and cleanup on errors."""
from contextlib import nullcontext
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest
import httpx
from azure.core.exceptions import ClientAuthenticationError
from azure.identity import CredentialUnavailableError
from openai import APIConnectionError, APIStatusError, APITimeoutError

from labs.lab04 import complete_t75 as complete
from labs.lab04 import run_cloud


@pytest.fixture
def lab(tmp_path, monkeypatch):
    run = complete.run
    local, public = tmp_path / "outputs", tmp_path / "evidence"
    local.mkdir()
    public.mkdir()
    (local / "spec.json").write_text("{}", encoding="utf-8")
    for name, value in (("ROOT", tmp_path), ("LOCAL", local), ("PUBLIC", public), ("RUN_KEY", "t75-retry1")):
        monkeypatch.setattr(run, name, value)
    monkeypatch.setattr(run_cloud, "LOCAL", tmp_path / "locks")
    monkeypatch.setattr(run, "context", lambda settings: "context")
    monkeypatch.setattr(run, "receipt", lambda name, value, settings: complete.save(public / name, value))
    monkeypatch.setattr(run, "live_client", lambda *args, **kwargs: nullcontext(SimpleNamespace()))
    monkeypatch.setattr(complete, "enabled", lambda: None)
    calls, sleeps = [], []
    clock = [1000.0]
    monkeypatch.setattr(complete.time, "time", lambda: clock[0])
    def sleep(seconds):
        sleeps.append(seconds)
        clock[0] += seconds
    monkeypatch.setattr(complete.time, "sleep", sleep)
    terminal = {"id": "ftjob-retry", "created_at": 1000, "status": "failed", "fine_tuned_model": None}
    jobs = [terminal]
    def exact(*args):
        calls.append("get")
        return deepcopy(jobs.pop(0) if len(jobs) > 1 else jobs[0])
    monkeypatch.setattr(run, "exact_job", exact)
    def operation(name, result):
        def perform(*args, **kwargs):
            calls.append(name)
            state = run.read(local / "completion.json")
            assert state["stages"][name]["status"] == "pending"
            return result
        return perform
    monkeypatch.setattr(complete.finish_t75, "finish", operation("serving", {"status": "no_final_model"}))
    monkeypatch.setattr(complete.cleanup_t75, "cleanup", operation("artifacts", {"status": "complete"}))
    monkeypatch.setattr(complete.summarize_t75, "summarize", operation("telemetry", {"job_status": "failed"}))
    monkeypatch.setattr(complete.account_serving_t75, "build", operation("accounting", {"status": "proven_no_serving_operations"}))
    monkeypatch.setattr(complete.report_t75, "build", operation("report", {"status": "training_failed"}))
    monkeypatch.setattr(complete.finish_t75, "guard_deployments", lambda *args, **kwargs: calls.append("guard"))
    monkeypatch.setattr(complete.finish_t75, "deployment_journal", lambda: {"rows": []})
    # Any accidental submission is a test failure.
    monkeypatch.setattr(run, "submit", lambda *args, **kwargs: pytest.fail("Never submit training from a terminal waiter"))
    return SimpleNamespace(local=local, public=public, calls=calls, sleeps=sleeps, clock=clock, jobs=jobs,
                           terminal=terminal, settings=SimpleNamespace())


def invoke(lab):
    return complete.complete(lab.settings, None, poll_seconds=10)


def test_failure_without_model_finalizes_all_stages_once(lab):
    state = invoke(lab)
    assert state["status"] == "complete"
    assert lab.calls == ["get", "serving", "artifacts", "telemetry", "accounting", "report", "guard"]
    assert (lab.public / "serving-accounting.json").exists()
    assert invoke(lab)["status"] == "complete"
    assert lab.calls.count("serving") == lab.calls.count("artifacts") == lab.calls.count("report") == 1
    assert lab.calls.count("guard") == 2


def test_exact_owned_job_is_polled_until_terminal_without_submission(lab):
    lab.jobs[:] = [{**lab.terminal, "status": "running"}, {**lab.terminal, "status": "running"}, lab.terminal]
    assert invoke(lab)["status"] == "complete"
    assert lab.sleeps == [10, 10]
    assert lab.calls.count("get") == 3


def test_nonterminal_at_three_hours_stops_and_runs_exit_guard(lab):
    lab.jobs[:] = [{**lab.terminal, "status": "running"}]
    lab.clock[0] = 1000 + complete.run.ABSOLUTE_SECONDS
    state = invoke(lab)
    assert state["status"] == "needs_reconciliation"
    assert lab.calls == ["get", "guard"]
    assert not lab.sleeps


def test_no_stage_starts_after_four_hour_finalization_bound(lab):
    lab.clock[0] = 1000 + complete.run.ABSOLUTE_SECONDS + complete.FINALIZATION_SECONDS
    state = invoke(lab)
    assert state["status"] == "needs_reconciliation"
    assert lab.calls == ["get", "guard"]


def test_uncertain_serving_stage_is_never_replayed_on_restart(lab, monkeypatch):
    def fail(*args):
        lab.calls.append("serving")
        raise TimeoutError("PRIVATE_SECRET")
    monkeypatch.setattr(complete.finish_t75, "finish", fail)
    assert invoke(lab)["status"] == "needs_reconciliation"
    assert invoke(lab)["status"] == "needs_reconciliation"
    assert lab.calls.count("serving") == 1
    assert lab.calls.count("guard") == 2
    assert "PRIVATE_SECRET" not in (lab.public / "completion.json").read_text(encoding="utf-8")


def test_partial_serving_outcome_prevents_artifact_cleanup(lab, monkeypatch):
    monkeypatch.setattr(complete.finish_t75, "finish", lambda *args: {"status": "partial"})
    state = invoke(lab)
    assert state["status"] == "needs_reconciliation"
    assert "artifacts" not in lab.calls
    assert lab.calls[-1] == "guard"


def test_artifact_error_blocks_later_stages_but_releases_hosting(lab, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("archive incomplete")
    monkeypatch.setattr(complete.cleanup_t75, "cleanup", fail)
    state = invoke(lab)
    assert state["status"] == "needs_reconciliation"
    assert state["stages"]["serving"]["status"] == "done"
    assert state["stages"]["artifacts"]["status"] == "error"
    assert "telemetry" not in lab.calls
    assert lab.calls[-1] == "guard"


def test_changed_remote_job_is_not_finalized(lab):
    lab.jobs[:] = [{**lab.terminal, "status": "running"}, {**lab.terminal, "id": "ftjob-foreign"}]
    assert invoke(lab)["status"] == "needs_reconciliation"
    assert lab.calls == ["get", "get", "guard"]


def test_guard_unconfirmed_prevents_false_completion(lab, monkeypatch):
    monkeypatch.setattr(complete.finish_t75, "deployment_journal", lambda: {"rows": [{"status": "awaiting_create_reconciliation"}]})
    state = invoke(lab)
    assert state["status"] == "needs_reconciliation"
    assert state["exit_deployment_guard"]["status"] == "error"


def test_disabled_during_polling_stops_stages_and_runs_cleanup(lab, monkeypatch):
    lab.jobs[:] = [{**lab.terminal, "status": "running"}]
    checks = [0]
    def enabled():
        checks[0] += 1
        if checks[0] > 2:
            raise SystemExit("BuildCoordinator disabled")
    monkeypatch.setattr(complete, "enabled", enabled)
    assert invoke(lab)["status"] == "needs_reconciliation"
    assert lab.calls == ["get", "guard"]


def test_completed_reentry_preserves_report_sources_without_remote_refresh(lab, monkeypatch):
    assert invoke(lab)["status"] == "complete"
    original = (lab.public / "training-status.json").read_bytes()
    monkeypatch.setattr(complete.run, "live_client", lambda *_a, **_k: pytest.fail("No status refresh after publication"))
    lab.calls.clear()
    assert invoke(lab)["status"] == "complete"
    assert lab.calls == ["guard"]
    assert (lab.public / "training-status.json").read_bytes() == original


def test_completed_reentry_cleanup_failure_revokes_completion(lab, monkeypatch):
    assert invoke(lab)["status"] == "complete"
    monkeypatch.setattr(complete.run, "live_client", lambda *_a, **_k: pytest.fail("No status refresh after publication"))
    def unconfirmed(*_a, **_k):
        raise RuntimeError("cleanup not confirmed")
    monkeypatch.setattr(complete.finish_t75, "guard_deployments", unconfirmed)
    state = invoke(lab)
    assert state["status"] == "needs_reconciliation"
    assert state["exit_deployment_guard"]["status"] == "error"


def read_error(kind):
    request = httpx.Request("GET", "https://fixture.invalid/fine_tuning/jobs/ftjob-retry")
    if kind == "timeout":
        return APITimeoutError(request=request)
    if kind == "connection":
        return APIConnectionError(request=request)
    return APIStatusError("offline status", response=httpx.Response(kind, request=request), body={"error": "fixture"})


def status_reads(lab, monkeypatch, values):
    complete.save(lab.local / "job.json", {"status": "recorded", "response": lab.terminal})
    client = SimpleNamespace()
    client.with_options = lambda **kwargs: client
    monkeypatch.setattr(complete.run, "live_client", lambda *_a, **_k: nullcontext(client))
    def exact(*_):
        lab.calls.append("get")
        value = values.pop(0)
        if isinstance(value, Exception):
            raise value
        return deepcopy(value)
    monkeypatch.setattr(complete.run, "exact_job", exact)


@pytest.mark.parametrize("kind", ["timeout", "connection", 429, 503])
def test_transient_sdk_read_recovers_without_replaying_stages(lab, monkeypatch, kind):
    status_reads(lab, monkeypatch, [read_error(kind), lab.terminal])
    state = invoke(lab)
    assert state["status"] == "complete"
    assert state["consecutive_read_failures"] == 0
    assert len(state["read_errors"]) == 1
    assert lab.calls.count("get") == 2
    assert lab.calls.count("serving") == lab.calls.count("artifacts") == 1
    assert lab.sleeps == [10]


def test_prolonged_transient_outage_recovers_with_capped_backoff(lab, monkeypatch):
    status_reads(lab, monkeypatch, [read_error("timeout") for _ in range(5)] + [lab.terminal])
    state = invoke(lab)
    assert state["status"] == "complete"
    assert state["consecutive_read_failures"] == 0
    assert len(state["read_errors"]) == 5
    assert lab.calls.count("get") == 6
    assert lab.calls.count("serving") == lab.calls.count("artifacts") == 1
    assert lab.sleeps == [10, 20, 40, 60, 60]
    assert state["training_deadline_epoch"] == lab.terminal["created_at"] + complete.run.ABSOLUTE_SECONDS


@pytest.mark.parametrize("error_type", [ClientAuthenticationError, CredentialUnavailableError])
def test_token_refresh_failure_recovers_without_leaking_credential_details(lab, monkeypatch, error_type):
    status_reads(lab, monkeypatch, [error_type(message="PRIVATE_TOKEN_DETAILS"), lab.terminal])
    state = invoke(lab)
    assert state["status"] == "complete"
    assert lab.calls.count("get") == 2
    assert lab.calls.count("serving") == lab.calls.count("artifacts") == 1
    assert lab.sleeps == [10]
    assert state["read_errors"][0]["type"] == error_type.__name__
    assert "PRIVATE_TOKEN_DETAILS" not in (lab.public / "completion.json").read_text(encoding="utf-8")


def test_persisted_failure_count_does_not_abandon_resumed_wait(lab, monkeypatch):
    status_reads(lab, monkeypatch, [lab.terminal])
    complete.save(lab.local / "completion.json", {
        "identity": {"run_key": complete.run.RUN_KEY, "context_sha256": "context",
                     "spec_sha256": complete.sha(lab.local / "spec.json")},
        "status": "waiting", "stages": {}, "consecutive_read_failures": 8,
        "training_deadline_epoch": lab.terminal["created_at"] + complete.run.ABSOLUTE_SECONDS,
    })
    state = invoke(lab)
    assert state["status"] == "complete"
    assert state["consecutive_read_failures"] == 0
    assert lab.calls.count("get") == 1
    assert not lab.sleeps


@pytest.mark.parametrize("error", [read_error("timeout"), ClientAuthenticationError(message="offline refresh")])
def test_transient_retry_stops_at_original_creation_deadline(lab, monkeypatch, error):
    lab.clock[0] = lab.terminal["created_at"] + complete.run.ABSOLUTE_SECONDS - 2
    status_reads(lab, monkeypatch, [error])
    state = invoke(lab)
    assert state["status"] == "needs_reconciliation"
    assert lab.sleeps == [2]
    assert lab.calls == ["get", "guard"]
    assert state["stages"] == {}


def test_definitive_sdk_read_error_is_not_retried(lab, monkeypatch):
    status_reads(lab, monkeypatch, [read_error(403)])
    state = invoke(lab)
    assert state["status"] == "needs_reconciliation"
    assert lab.calls == ["get", "guard"]
    assert not lab.sleeps
