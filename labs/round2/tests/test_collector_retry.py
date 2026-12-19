"""GET-only recovery uses real SDK error classes and no network operations."""
from contextlib import nullcontext
from copy import deepcopy

import httpx
from openai import APIConnectionError, APIStatusError, APITimeoutError
import pytest

from labs.round2 import run
from labs.round2.tests.test_run import world, recorded_pilots


def failure(kind):
    request = httpx.Request("GET", "https://private.invalid/private-job")
    if kind == "connection":
        return APIConnectionError(message="private request URL must not be logged", request=request)
    if kind == "timeout":
        return APITimeoutError(request=request)
    if kind == "httpx-connection":
        return httpx.ConnectError("private connection details", request=request)
    if kind == "httpx-timeout":
        return httpx.ReadTimeout("private connection details", request=request)
    if kind == "identity":
        return ValueError("identity mismatch")
    if kind == "local-connection":
        return ConnectionError("not a known SDK/HTTP transport exception")
    if kind.startswith("httpx-"):
        response = httpx.Response(int(kind.split("-")[1]), request=request)
        return httpx.HTTPStatusError("private response details", request=request, response=response)
    response = httpx.Response(int(kind), request=request)
    return APIStatusError("private response details", response=response, body={"private": "body"})


@pytest.fixture
def clock(monkeypatch):
    now, sleeps = [0.0], []
    monkeypatch.setattr(run.time, "monotonic", lambda: now[0])
    def sleep(seconds):
        sleeps.append(seconds)
        now[0] += seconds
    monkeypatch.setattr(run.time, "sleep", sleep)
    return now, sleeps


def receipts():
    return [run.read(path) for path in sorted((run.PUBLIC / "collection-retries").glob("*.json"))]


@pytest.mark.parametrize("kind", ["connection", "timeout", "429", "500", "503", "httpx-connection", "httpx-timeout", "httpx-429", "httpx-502"])
def test_transient_get_recovers_without_admission_or_lost_receipts(world, recorded_pilots, clock, monkeypatch, kind):
    rows, paths, calls = recorded_pilots
    before = {path: path.read_bytes() for path in paths}
    get = run.jobs.get_job
    attempted = []
    def flaky(settings, job_id, *, client):
        attempted.append(job_id)
        if len(attempted) == 1:
            raise failure(kind)
        return get(settings, job_id, client=client)
    monkeypatch.setattr(run.jobs, "get_job", flaky)
    result = run.collect_pilots(world.settings, monitor=False)
    assert len(result) == 6 and set(result.values()) == {"running"}
    assert clock[1] == [5] and calls == list(rows)
    assert {path: path.read_bytes() for path in paths} == before
    history = receipts()
    assert len(history) == 1 and history[0]["consecutive_failures"] == 1
    assert history[0]["model_failure_inferred"] is False
    assert "private" not in str(history)
    assert not world.service.uploads and not world.service.submissions


@pytest.mark.parametrize("kind", ["identity", "local-connection", "400", "401", "403", "404", "httpx-401"])
def test_nontransient_identity_configuration_or_auth_failure_stops_immediately(world, recorded_pilots, clock, monkeypatch, kind):
    attempted = []
    def broken(*args, **kwargs):
        attempted.append(True)
        raise failure(kind)
    monkeypatch.setattr(run.jobs, "get_job", broken)
    with pytest.raises(type(failure(kind))):
        run.collect_pilots(world.settings, monitor=False)
    assert len(attempted) == 1 and not clock[1] and not receipts()


def test_get_retry_count_is_bounded_and_does_not_replace_previous_status(world, recorded_pilots, clock, monkeypatch):
    previous = {"at": "previous", "statuses": {"known": "running"}}
    run.save(run.PUBLIC / "pilot-status.json", previous)
    attempted = []
    def broken(*args, **kwargs):
        attempted.append(True)
        raise failure("connection")
    monkeypatch.setattr(run.jobs, "get_job", broken)
    with pytest.raises(APIConnectionError):
        run.collect_pilots(world.settings, monitor=False)
    assert len(attempted) == 5 and clock[1] == [5, 10, 20, 40]
    history = receipts()
    assert [value["consecutive_failures"] for value in history] == [1, 2, 3, 4, 5]
    assert history[-1]["status"] == "exhausted" and history[-1]["retry_delay_seconds"] is None
    assert run.read(run.PUBLIC / "pilot-status.json") == previous
    assert not world.service.uploads and not world.service.submissions


def test_retry_window_stops_before_another_get_when_sleep_consumes_it(world, recorded_pilots, clock, monkeypatch):
    attempted = []
    def broken(*args, **kwargs):
        attempted.append(True)
        raise failure("timeout")
    monkeypatch.setattr(run.jobs, "get_job", broken)
    monkeypatch.setattr(run.time, "sleep", lambda seconds: clock[0].__setitem__(0, run.COLLECT_RETRY_WINDOW_SECONDS))
    with pytest.raises(RuntimeError, match="recovery window exhausted"):
        run.collect_pilots(world.settings, monitor=False)
    assert len(attempted) == 1 and len(receipts()) == 1


def test_admission_drift_between_retry_cycles_fails_closed_before_next_get(world, recorded_pilots, clock, monkeypatch):
    attempted = []
    def broken(*args, **kwargs):
        attempted.append(True)
        raise failure("connection")
    monkeypatch.setattr(run.jobs, "get_job", broken)
    path = run.PUBLIC / "training/a-extract-e1-lr03/intent.json"
    monkeypatch.setattr(run.time, "sleep", lambda seconds: run.save(path, {"changed": True}))
    with pytest.raises(ValueError, match="admission or recipe changed"):
        run.collect_pilots(world.settings, monitor=False)
    assert len(attempted) == 1 and len(receipts()) == 1


def test_legacy_post_submission_loop_does_not_gain_implicit_retries(world, clock, monkeypatch):
    attempted = []
    def broken(*args, **kwargs):
        attempted.append(True)
        raise failure("connection")
    monkeypatch.setattr(run, "collect", broken)
    with pytest.raises(APIConnectionError):
        run._collect_pilot_loop(world.settings, world.spec, poll_seconds=45, monitor=False)
    assert len(attempted) == 1 and not clock[1] and not receipts()


def install_terminal_telemetry(monkeypatch):
    calls = {"events": [], "checkpoints": [], "results": []}
    def events(settings, job_id, *, client):
        calls["events"].append(job_id)
        return []
    def checkpoints(settings, job_id, *, client):
        calls["checkpoints"].append(job_id)
        return []
    def results(settings, job_id, output_dir, *, client):
        calls["results"].append(job_id)
        return []
    monkeypatch.setattr(run.jobs, "list_events", events)
    monkeypatch.setattr(run.jobs, "list_checkpoints", checkpoints)
    monkeypatch.setattr(run.jobs, "download_results", results)
    monkeypatch.setattr(run, "resource_lock", nullcontext)
    return calls


def test_finished_pilot_telemetry_is_not_redownloaded_every_cycle(world, recorded_pilots, clock, monkeypatch):
    rows, _, calls = recorded_pilots
    first = next(iter(rows))
    rows[first]["status"] = "succeeded"
    telemetry = install_terminal_telemetry(monkeypatch)
    def finish_others(seconds):
        clock[1].append(seconds)
        clock[0][0] += seconds
        for row in rows.values():
            row["status"] = "succeeded"
    monkeypatch.setattr(run.time, "sleep", finish_others)
    result = run.collect_pilots(world.settings, monitor=True)
    assert set(result.values()) == {"succeeded"} and clock[1] == [45]
    assert calls.count(first) == 1 and len(calls) == 11
    assert all(values.count(first) == 1 and len(values) == 6 for values in telemetry.values())


def test_terminal_status_is_not_cached_before_failed_telemetry_finishes(world, recorded_pilots, clock, monkeypatch):
    rows, _, calls = recorded_pilots
    first = next(iter(rows))
    rows[first]["status"] = "succeeded"
    telemetry = install_terminal_telemetry(monkeypatch)
    normal = run.jobs.list_events
    attempted = []
    def flaky(settings, job_id, *, client):
        attempted.append(job_id)
        if len(attempted) == 1:
            raise failure("503")
        return normal(settings, job_id, client=client)
    monkeypatch.setattr(run.jobs, "list_events", flaky)
    result = run.collect_pilots(world.settings, monitor=False)
    assert result[first.removeprefix("ftjob-")] == "succeeded"
    assert calls.count(first) == 2 and telemetry["results"] == [first]
    assert run.read(run.PUBLIC / "training" / first.removeprefix("ftjob-") / "status.json")["status"] == "succeeded"
    assert receipts()[0]["status"] == "retrying"
