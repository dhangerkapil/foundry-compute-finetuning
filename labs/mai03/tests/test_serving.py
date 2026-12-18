"""Offline checks of MAI-3 serving: receipts, cached rollouts and the descriptive calibration summary. Nothing reaches Azure."""
import json
import socket
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import serving as s  # noqa: E402


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("serving opened a socket")
    monkeypatch.setattr(socket.socket, "connect", refuse)


@pytest.fixture
def receipts(tmp_path, monkeypatch):
    paths = tuple(tmp_path / n for n in ("intent.json", "create.json", "delete.json"))
    monkeypatch.setattr(s, "PATHS", paths)
    monkeypatch.setattr(s, "SERVING", tmp_path)
    monkeypatch.setattr(s, "WORKER", tmp_path / "worker.json")
    monkeypatch.setattr(s, "JOBS", tmp_path / "jobs")
    return paths


def episode(case, repeat, score, **extra):
    return {"case_id": case, "repeat_id": repeat, "score": score,
            "outcome": "passed" if score >= .95 else "incorrect", "finish_reason": "stop", **extra}


def test_the_summary_is_descriptive_and_excludes_request_errors():
    obs = [episode("a", r, sc, tool_calls=1, turns=2) for r, sc in enumerate([1.0, 0.0, 1.0])]
    obs += [episode("b", r, 1.0, turns=1) for r in range(3)]
    obs.append({"case_id": "c", "repeat_id": 0, "score": 0.0, "outcome": "request_error", "error": "Timeout"})
    out = s.summarize(obs, "validation", 3)
    assert out["episodes"] == 7 and out["request_errors"] == 1
    assert out["failure_rate"] == round(1 / 6, 4) and out["full_passes"] == 5
    assert out["episodes_with_tool_calls"] == 3 and out["outcomes"]["request_error"] == 1
    assert out["gate1_descriptive"]["details"]["rft"] is True


TRAIN = s.ROOT / "data" / "packs" / "mai-code-repair-r2" / "train.jsonl"


@pytest.fixture(scope="module")
def train_row():
    return json.loads(TRAIN.read_text(encoding="utf-8").splitlines()[0])


def rate_limited(message="Error code: 429"):
    return type("RateLimitError", (Exception,), {})(message)


def test_a_cached_episode_is_reused_never_rerun(tmp_path, monkeypatch):
    row = {"id": "case-1"}
    calls = []
    monkeypatch.setattr(s.al, "rollout", lambda row, call, max_turns: calls.append(1) or episode(row["id"], 0, 0.0))
    first = s.one(row, 0, None, tmp_path, "pkg-a")
    again = s.one(row, 0, None, tmp_path, "pkg-a")
    assert calls == [1] and first == again and "seconds" in first
    assert first["package_sha256"] == "pkg-a" and first["row_sha256"] == s.digest(row)


@pytest.mark.parametrize("change", ["model", "token cap", "turn cap", "grader source", "row"])
def test_a_changed_package_or_row_never_reuses_a_cached_episode(tmp_path, monkeypatch, change):
    """F797, F799: the model, settings, tool or grader code, and the row itself are all part of the key."""
    grader = tmp_path / "repo_grader.py"
    grader.write_text("REVISION = 1\n", encoding="utf-8")
    monkeypatch.setattr(s, "SOURCES", (grader,))
    monkeypatch.setattr(s, "ROOT", tmp_path)
    monkeypatch.setattr(s, "SETTINGS", dict(s.SETTINGS))
    calls = []
    monkeypatch.setattr(s.al, "rollout", lambda row, call, max_turns: calls.append(1) or episode(row["id"], 0, 1.0))
    row = {"id": "case-1", "messages": [{"role": "user", "content": "fix it"}]}
    s.one(row, 0, None, tmp_path, s.digest(s.package()))
    if change == "model":
        monkeypatch.setattr(s, "MODEL", "MAI-Code-2-Flash")
    elif change == "token cap":
        s.SETTINGS["max_completion_tokens"] = 1
    elif change == "turn cap":
        s.SETTINGS["max_turns"] = 1
    elif change == "grader source":
        grader.write_text("REVISION = 2\n", encoding="utf-8")
    else:
        row = {**row, "messages": [{"role": "user", "content": "fix it differently"}]}
    again = s.one(row, 0, None, tmp_path, s.digest(s.package()))
    assert calls == [1, 1] and again["package_sha256"] == s.digest(s.package())


def test_line_endings_alone_do_not_change_the_package(tmp_path, monkeypatch):
    source = tmp_path / "agent_loop.py"
    monkeypatch.setattr(s, "ROOT", tmp_path)
    monkeypatch.setattr(s, "SOURCES", (source,))
    source.write_bytes(b"A = 1\nB = 2\n")
    lf = s.digest(s.package())
    source.write_bytes(b"A = 1\r\nB = 2\r\n")
    assert s.digest(s.package()) == lf


def test_a_cached_episode_of_another_package_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(s.al, "rollout", lambda row, call, max_turns: episode(row["id"], 0, 1.0))
    row = {"id": "case-1"}
    first = s.one(row, 0, None, tmp_path, "pkg-a")
    (path,) = tmp_path.glob("*.json")
    path.write_text(json.dumps({**first, "package_sha256": "pkg-b"}), encoding="utf-8")
    with pytest.raises(RuntimeError, match="another package"):
        s.one(row, 0, None, tmp_path, "pkg-a")


def test_a_failure_outside_a_model_call_is_a_harness_defect_with_unknown_usage(tmp_path, monkeypatch):
    def broken(row, call, max_turns):
        raise TimeoutError("no answer")
    monkeypatch.setattr(s.al, "rollout", broken)
    out = s.one({"id": "case-2"}, 1, None, tmp_path, "k")
    assert out["outcome"] == "harness_error" and out["score"] == 0.0 and out["repeat_id"] == 1
    assert out["usage"] is None and out["usage_unknown"] is True and not s.unanswered(out)
    assert s.summarize([out], "train", 1)["harness_errors"] == 1


def test_malformed_tool_arguments_are_a_model_outcome_with_its_usage(tmp_path, train_row):
    """F811, the reviewer's reproduction through the real rollout(), one() and summarize(): files is an integer."""
    replies = iter([
        {"content": "", "finish_reason": "tool_calls", "usage": {"prompt_tokens": 1000, "completion_tokens": 500},
         "tool_calls": [{"id": "c1", "name": "run_tests", "arguments": json.dumps({"files": 123, "tests": []})}]},
        {"content": "no change", "finish_reason": "stop", "tool_calls": [],
         "usage": {"prompt_tokens": 200, "completion_tokens": 100}}])
    out = s.one(train_row, 0, lambda messages, tools: next(replies), tmp_path, "k")
    assert out["outcome"] not in ("request_error", "harness_error") and out["turns"] == 2 and out["tool_calls"] == 1
    assert out["usage"] == {"prompt_tokens": 1200, "completion_tokens": 600}
    assert "'files' must be a string" in out["trace"][0]["tool_results"][0]
    summary = s.summarize([out], "train", 1)
    assert summary["failure_rate"] == 1.0 and summary["prompt_tokens"] == 1200


def test_a_grader_failure_keeps_the_answer_and_usage_and_fails_the_run(tmp_path, train_row, monkeypatch):
    def crash(final, row):
        raise ValueError("grader defect")
    monkeypatch.setattr(s.al.repo_grader, "evaluate", crash)
    out = s.one(train_row, 0, lambda messages, tools: {"content": "my repair", "finish_reason": "stop", "tool_calls": [],
                                                       "usage": {"prompt_tokens": 7, "completion_tokens": 3}}, tmp_path, "k")
    assert out["outcome"] == "grader_error" and out["final"] == "my repair" and out["final_sha256"] == s.sha("my repair")
    assert out["usage"] == {"prompt_tokens": 7, "completion_tokens": 3} and out["unknown_usage_calls"] == 0
    summary = s.summarize([out], "train", 1)
    assert summary["harness_errors"] == 1 and summary["failure_rate"] is None


def test_a_later_turn_failure_keeps_the_known_usage_and_the_rerun_keeps_the_attempt(tmp_path, train_row):
    """F801, the reviewer's reproduction through the real rollout(): turn 1 calls run_tests with 1,000 prompt and
    500 completion tokens, turn 2 is refused with a rate limit."""
    def turn_one(messages, tools):
        if len(messages) > 2:
            raise rate_limited()
        return {"content": "", "finish_reason": "tool_calls", "usage": {"prompt_tokens": 1000, "completion_tokens": 500},
                "tool_calls": [{"id": "c1", "name": "run_tests", "arguments": json.dumps({"files": "", "tests": []})}]}
    first = s.one(train_row, 0, turn_one, tmp_path, "k")
    assert first["outcome"] == "request_error" and first["error"].startswith("RateLimitError")
    assert first["usage"] == {"prompt_tokens": 1000, "completion_tokens": 500}
    assert first["turns"] == 1 and first["tool_calls"] == 1 and first["unknown_usage_calls"] == 1
    assert s.unanswered(first)
    out = s.summarize([first], "train", 1)
    assert (out["prompt_tokens"], out["completion_tokens"], out["calls_with_unknown_usage"]) == (1000, 500, 1)

    def answer(messages, tools):
        return {"content": "no change", "finish_reason": "stop", "tool_calls": [],
                "usage": {"prompt_tokens": 200, "completion_tokens": 100}}
    second = s.one(train_row, 0, answer, tmp_path, "k")
    assert second["outcome"] != "request_error" and len(second["attempts"]) == 1
    assert second["attempts"][0]["usage"] == {"prompt_tokens": 1000, "completion_tokens": 500}
    assert second["attempts"][0]["seconds"] == first["seconds"]
    out = s.summarize([second], "train", 1)
    assert (out["prompt_tokens"], out["completion_tokens"], out["tool_calls"]) == (1200, 600, 1)
    assert out["earlier_attempts"] == 1 and out["calls_with_unknown_usage"] == 1
    assert s.one(train_row, 0, None, tmp_path, "k") == second  # a graded answer is never rerun


def test_two_refusals_keep_both_attempts(tmp_path, monkeypatch):
    answers = iter([rate_limited(), rate_limited(), episode("case-3", 0, 0.0)])

    def flaky(row, call, max_turns):
        value = next(answers)
        if isinstance(value, Exception):
            raise s.al.RolloutError(value, turns=0, tool_calls=0, usage={"prompt_tokens": 0, "completion_tokens": 0},
                                    finish_reason=None)
        return value
    monkeypatch.setattr(s.al, "rollout", flaky)
    for _ in range(3):
        last = s.one({"id": "case-3"}, 0, None, tmp_path, "k")
    assert last["outcome"] == "incorrect" and [a["outcome"] for a in last["attempts"]] == ["request_error"] * 2
    assert all(a["error"].startswith("RateLimitError") for a in last["attempts"])


class Clock:
    def __init__(self, now):
        self.now = now

    def __call__(self):
        return self.now


def test_the_lifecycle_refuses_past_the_delete_by_margin():
    clock = Clock(s.datetime(2026, 12, 15, 5, 0, tzinfo=s.UTC))
    life = s.Lifecycle("2026-12-15T06:00:00+00:00", clock=clock, is_enabled=lambda: True)
    life.check()
    clock.now = s.datetime(2026, 12, 15, 6, 0, tzinfo=s.UTC) - s.MARGIN
    with pytest.raises(s.Stopped, match="deadline"):
        life.check()


def test_the_lifecycle_refuses_when_agentbus_is_disabled_and_checks_at_most_once_a_minute():
    clock = Clock(s.datetime(2026, 12, 15, 5, 0, tzinfo=s.UTC))
    state = {"enabled": True, "checks": 0}

    def is_enabled():
        state["checks"] += 1
        return state["enabled"]
    life = s.Lifecycle("2026-12-15T17:00:00+00:00", clock=clock, is_enabled=is_enabled)
    life.check()
    state["enabled"] = False
    life.check()  # within the minute: not checked again
    assert state["checks"] == 1
    clock.now += s.timedelta(seconds=s.ENABLED_EVERY)
    with pytest.raises(s.Stopped, match="disabled"):
        life.check()


def live_receipts(receipts, delete_by):
    intent = {"at": "2026-12-15T05:00:00+00:00", "name": s.NAME, "model": s.MODEL, "model_format": "Microsoft",
              "sku": "GlobalStandard", "capacity": 100, "delete_by": delete_by}
    receipts[0].write_text(json.dumps(intent), encoding="utf-8")
    receipts[1].write_text(json.dumps({**intent, "at": "2026-12-15T05:01:00+00:00", "outcome": "created",
                                       "created_at": "2026-12-15T05:00:30Z"}), encoding="utf-8")
    return intent


def test_an_expired_lifecycle_is_refused_before_any_client_or_request(receipts, monkeypatch):
    """F800, the reviewer's reproduction: a created receipt with a delete_by in the past is no longer admitted."""
    live_receipts(receipts, "2000-01-01T01:00:00+00:00")
    monkeypatch.setattr(s, "settings", lambda: pytest.fail("settings loaded for an expired lifecycle"))
    with pytest.raises(s.Stopped, match="deadline"):
        s.run("validation", 1, 1, 1, receipts[0].parent / "out.json")


def test_a_call_past_the_deadline_stops_the_episode_and_keeps_it_rerunnable(tmp_path, train_row):
    clock = Clock(s.datetime(2026, 12, 15, 5, 0, tzinfo=s.UTC))
    life = s.Lifecycle("2026-12-15T17:00:00+00:00", clock=clock, is_enabled=lambda: True)

    def model(messages, tools):
        clock.now = s.datetime(2026, 12, 15, 17, 0, tzinfo=s.UTC)  # the next call is past the deadline
        return {"content": "", "finish_reason": "tool_calls", "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                "tool_calls": [{"id": "c1", "name": "run_tests", "arguments": json.dumps({"files": "", "tests": []})}]}
    out = s.one(train_row, 0, life.guard(model), tmp_path, "k")
    assert out["outcome"] == "stopped" and out["usage"] == {"prompt_tokens": 10, "completion_tokens": 5}
    assert out["unknown_usage_calls"] == 0 and s.unanswered(out) and len(list(tmp_path.glob("*.json"))) == 1
    summary = s.summarize([out], "train", 1)
    assert summary["stopped"] == 1 and summary["failure_rate"] is None
    fresh = tmp_path / "fresh"
    assert s.one(train_row, 0, life.guard(model), fresh, "k")["outcome"] == "stopped"
    assert not fresh.exists()  # nothing was sent, so nothing is cached


def test_a_deployment_of_another_model_is_refused(receipts, monkeypatch):
    intent = live_receipts(receipts, "2099-01-01T00:00:00+00:00")
    import fsi_ft.deploy as d
    live = {"properties": {"model": {"name": "MAI-Code-2-Flash", "format": "Microsoft"}, "provisioningState": "Succeeded"},
            "sku": {"name": "GlobalStandard", "capacity": 100}, "tags": {"workshop": "fsi-ft"},
            "systemData": {"createdAt": "2026-12-15T05:00:30Z"}}
    monkeypatch.setattr(d, "get_deployment", lambda conf, name: live)
    with pytest.raises(SystemExit, match="not this lane's instance"):
        s.verify_live(object())
    live["properties"]["model"]["name"] = intent["model"]
    assert s.verify_live(object())["model"] == s.MODEL
    live["systemData"]["createdAt"] = "2026-12-15T09:00:00Z"  # a same-name replacement
    with pytest.raises(SystemExit, match="not this lane's instance"):
        s.verify_live(object())


def test_results_of_another_package_are_never_overwritten(receipts):
    out = receipts[0].parent / "calibration.json"
    out.write_text(json.dumps({"failure_rate": 0.45}), encoding="utf-8")
    with pytest.raises(SystemExit, match="another package"):
        s.run("validation", 1, 1, 1, out)
    assert json.loads(out.read_text(encoding="utf-8")) == {"failure_rate": 0.45}


@pytest.mark.parametrize("action", ["calibrate", "smoke"])
def test_release_runs_after_a_failed_run(monkeypatch, action):
    """F800: with --release, the deployment is released whatever the run's outcome."""
    released = []
    monkeypatch.setattr(s, "settings", lambda: object())
    monkeypatch.setattr(s, "release", lambda conf: released.append(1) or {"status": "deleted"})

    def failing(*args, **kwargs):
        raise s.Stopped("past the lifecycle deadline")
    monkeypatch.setattr(s, "run", failing)
    with pytest.raises(s.Stopped):
        s.main([action, "--release", "--out", "unused.json"])
    assert released == [1]


def test_a_new_lifecycle_keeps_the_released_receipts(receipts, monkeypatch):
    for path, value in zip(receipts, ({"at": "2026-12-15T04:51:24+00:00", "name": s.NAME, "delete_by": "x"},
                                      {"at": "2026-12-15T04:51:40+00:00", "name": s.NAME, "delete_by": "x",
                                       "outcome": "created"},
                                      {"at": "2026-12-15T05:00:23+00:00", "name": s.NAME, "status": "deleted"})):
        path.write_text(json.dumps(value), encoding="utf-8")
    import fsi_ft.deploy as d

    def refuse(*args, **kwargs):
        raise d.DeploymentExists("taken")
    monkeypatch.setattr(d, "create_deployment", refuse)
    with pytest.raises(d.DeploymentExists):
        s.deploy(object(), 12, 100)
    kept = receipts[0].parent / "released-2026-12-15T045124"
    assert sorted(p.name for p in kept.iterdir()) == sorted(p.name for p in receipts)
    assert json.loads(receipts[1].read_text(encoding="utf-8"))["outcome"] == "refused"


def test_scoring_needs_a_live_deployment_of_this_lane(receipts):
    with pytest.raises(SystemExit, match="run deploy first"):
        s.run("validation", 1, 1, 1, receipts[0].parent / "out.json")


def test_a_second_deploy_is_refused_before_any_request(receipts, monkeypatch):
    receipts[0].write_text(json.dumps({"at": "2026-12-15T05:00:00+00:00", "name": s.NAME,
                                       "delete_by": "2026-12-15T17:00:00+00:00"}), encoding="utf-8")
    with pytest.raises(SystemExit, match="release first"):
        s.deploy(object(), 12, 10)


def test_release_without_a_pending_deployment_does_nothing(receipts):
    assert s.release(object()) is None


def test_the_incumbent_is_never_called_the_base():
    assert "never the base" in s.LABEL and s.OWNER == "T92"
    assert s.SETTINGS["role"] == "developer" and s.SETTINGS["reasoning_effort"] == "low"


def http_error(status, headers):
    import httpx
    import openai
    response = httpx.Response(status, headers=headers, request=httpx.Request("POST", "https://example.invalid/chat"))
    if status == 429:
        return openai.RateLimitError("Error code: 429", response=response, body=None)
    return openai.APIStatusError("Error code: %d" % status, response=response, body=None)


def test_retries_and_their_waits_end_before_the_delete_by_time():
    """F800 hold, the reviewer's reproduction: start 16:19:59, delete_by 17:00:00, every attempt takes 599 s and is
    refused with 429 and Retry-After 60. The guarded call must end before delete_by and keep checking BuildCoordinator."""
    clock = Clock(s.datetime(2026, 12, 15, 16, 19, 59, tzinfo=s.UTC))
    checks, attempts = [], []

    def sleep(seconds):
        clock.now += s.timedelta(seconds=seconds)

    def is_enabled():
        checks.append(clock.now)
        return True

    def refused(messages, tools):
        attempts.append(clock.now)
        clock.now += s.timedelta(seconds=599)
        raise http_error(429, {"retry-after": "60"})
    life = s.Lifecycle("2026-12-15T17:00:00+00:00", clock=clock, is_enabled=is_enabled, sleep=sleep)
    with pytest.raises(s.StoppedAfterCall, match="no time for a retry"):
        life.guard(refused)([], [])
    assert clock.now <= life.end and all(a < life.deadline for a in attempts)
    assert len(attempts) == 3 and len(checks) == 3


def test_a_retry_that_fits_is_sent_and_a_final_error_is_not_retried():
    clock = Clock(s.datetime(2026, 12, 15, 5, 0, tzinfo=s.UTC))
    waits, replies = [], iter([http_error(503, {}), http_error(429, {"retry-after-ms": "1500"}), {"content": "ok"}])

    def flaky(messages, tools):
        value = next(replies)
        if isinstance(value, Exception):
            raise value
        return value

    def refused(messages, tools):
        raise http_error(400, {})
    life = s.Lifecycle("2026-12-15T17:00:00+00:00", clock=clock, is_enabled=lambda: True, sleep=waits.append)
    assert life.guard(flaky)([], []) == {"content": "ok"} and waits == [0.5, 1.5]
    with pytest.raises(Exception, match="400"):
        life.guard(refused)([], [])
    assert waits == [0.5, 1.5]


def test_an_attempt_still_running_at_delete_by_is_abandoned():
    import threading
    import time
    release = threading.Event()
    end = s.datetime(2026, 12, 15, 17, 0, tzinfo=s.UTC)
    life = s.Lifecycle(end.isoformat(), clock=Clock(end - s.timedelta(seconds=.3)), is_enabled=lambda: True,
                       margin=s.timedelta(0))
    started = time.monotonic()
    try:
        with pytest.raises(s.StoppedAfterCall, match="abandoned"):
            life.guard(lambda messages, tools: release.wait(30))([], [])
        assert time.monotonic() - started < 5
    finally:
        release.set()


def test_an_abandoned_attempt_is_kept_as_a_stopped_episode_with_unknown_usage(tmp_path, train_row):
    def abandoned(messages, tools):
        raise s.StoppedAfterCall("abandoned")
    out = s.one(train_row, 0, abandoned, tmp_path, "k")
    assert out["outcome"] == "stopped" and out["unknown_usage_calls"] == 1 and s.unanswered(out)
    assert len(list(tmp_path.glob("*.json"))) == 1  # an attempt was sent, so it is kept


def test_the_client_leaves_retries_to_the_lifecycle(monkeypatch):
    import types
    import fsi_ft.clients as c
    seen = {}
    monkeypatch.setattr(c, "make_client", lambda conf, **kwargs: seen.update(kwargs) or "client")
    assert s.client(types.SimpleNamespace(tenant_id="tenant")) == "client"
    assert seen["max_retries"] == 0 and seen["timeout"] == s.REQUEST_TIMEOUT


def test_a_stop_in_a_retry_wait_keeps_the_sent_attempt(tmp_path, train_row):
    """F816: the first attempt was sent and failed with 503; BuildCoordinator is disabled during the retry wait. The stop
    says an attempt was sent, so the episode is kept with one call of unknown usage."""
    clock = Clock(s.datetime(2026, 12, 15, 5, 0, tzinfo=s.UTC))
    state = {"enabled": True}

    def sleep(seconds):
        clock.now += s.timedelta(seconds=s.ENABLED_EVERY)
        state["enabled"] = False

    def failing(messages, tools):
        raise http_error(503, {})
    life = s.Lifecycle("2026-12-15T17:00:00+00:00", clock=clock, is_enabled=lambda: state["enabled"], sleep=sleep)
    with pytest.raises(s.StoppedAfterCall, match="disabled.*earlier attempt was sent"):
        life.guard(failing)([], [])
    state["enabled"], clock.now = True, clock.now + s.timedelta(seconds=s.ENABLED_EVERY)
    out = s.one(train_row, 0, life.guard(failing), tmp_path, "k")
    assert out["outcome"] == "stopped" and out["unknown_usage_calls"] == 1 and s.unanswered(out)
    assert len(list(tmp_path.glob("*.json"))) == 1  # the sent attempt is kept


def sdk_client(monkeypatch, key, sent):
    """s.client over the real OpenAI client with key as its sign-in and a mock transport recording each send."""
    import types
    import httpx
    import openai
    import fsi_ft.clients as c
    monkeypatch.setattr(c, "make_client", lambda conf, **kwargs: openai.OpenAI(
        base_url="https://example.invalid/v1/", api_key=key, max_retries=kwargs["max_retries"]))

    def handler(request):
        sent.append(request.method)
        return httpx.Response(200, json={"id": "offline", "object": "chat.completion", "created": 0, "model": "m",
                                         "choices": [{"index": 0, "finish_reason": "stop",
                                                      "message": {"role": "assistant", "content": "ok"}}]})
    return lambda life: s.client(types.SimpleNamespace(tenant_id="tenant"), life.before_send,
                                 transport=httpx.MockTransport(handler))


def test_a_late_sign_in_never_sends_after_its_attempt_was_abandoned(monkeypatch):
    """The reviewer's reproduction (late sign-in): sign-in is still pending at delete_by, so the attempt is
    abandoned; when sign-in completes afterwards, the request hook stops the send."""
    import threading
    slow, signing_in, signed_in, finished = (threading.Event() for _ in range(4))
    sent = []

    def key():
        if slow.is_set():
            signing_in.set()
            signed_in.wait(30)
        return "offline-fixture"
    clients = []

    def caller(life):
        api = sdk_client(monkeypatch, key, sent)(life)
        clients.append(api)

        def call(messages, tools):
            try:
                return api.chat.completions.create(model="m", messages=[{"role": "user", "content": "x"}])
            finally:
                finished.set()
        return call
    warm = s.Lifecycle((s.datetime.now(s.UTC) + s.timedelta(hours=1)).isoformat(), margin=s.timedelta(0),
                       is_enabled=lambda: True)
    warm.guard(caller(warm))([], [])  # warm the SDK under its own generous lifecycle: a quick sign-in is sent
    assert sent == ["POST"]
    slow.set()
    finished.clear()
    end = s.datetime.now(s.UTC) + s.timedelta(seconds=8)  # the bounded lifecycle starts after the warm-up (F835)
    life = s.Lifecycle(end.isoformat(), margin=s.timedelta(0), is_enabled=lambda: True)
    call = caller(life)
    try:
        with pytest.raises(s.StoppedAfterCall, match="abandoned"):
            life.guard(call)([], [])
        assert signing_in.is_set() and not finished.is_set()
    finally:
        signed_in.set()
    assert finished.wait(30) and sent == ["POST"]  # the late sign-in sent nothing
    for api in clients:
        api.close()


def test_a_request_that_fits_is_sent_and_a_late_one_is_stopped_unsent(monkeypatch):
    sent = []
    clock = Clock(s.datetime(2026, 12, 15, 5, 0, tzinfo=s.UTC))
    life = s.Lifecycle("2026-12-15T17:00:00+00:00", clock=clock, is_enabled=lambda: True)

    def key():
        return "offline-fixture"
    api = sdk_client(monkeypatch, key, sent)(life)
    call = life.guard(lambda messages, tools: api.chat.completions.create(model="m", messages=messages))
    assert call([{"role": "user", "content": "x"}], []).choices[0].message.content == "ok" and sent == ["POST"]

    def slow_key():  # sign-in ends past the deadline for sending: the request's timeout would end after delete_by
        clock.now = life.end - life.send_margin
        return "offline-fixture"
    api = sdk_client(monkeypatch, slow_key, sent)(life)
    clock.now = s.datetime(2026, 12, 15, 5, 0, tzinfo=s.UTC)
    with pytest.raises(s.Stopped, match="deadline") as caught:
        life.guard(lambda messages, tools: api.chat.completions.create(model="m", messages=messages))(
            [{"role": "user", "content": "x"}], [])
    assert not isinstance(caught.value, s.StoppedAfterCall) and sent == ["POST"]  # nothing sent, nothing unknown
    api.close()


def offline_run(monkeypatch, tmp_path, receipts, row, answers):
    """Everything run() needs, offline: a live lifecycle, the row, and a scripted model."""
    live_receipts(receipts, "2099-01-01T00:00:00+00:00")
    replies = iter(answers)
    monkeypatch.setattr(s, "EVIDENCE", tmp_path / "evidence")
    monkeypatch.setattr(s, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(s, "settings", lambda: object())
    monkeypatch.setattr(s, "verify_live", lambda conf: {"name": s.NAME})
    monkeypatch.setattr(s, "client", lambda conf, *hooks: type("Api", (), {"close": lambda self: None})())
    monkeypatch.setattr(s, "rows", lambda split: [row])
    monkeypatch.setattr(s.al, "chat_caller", lambda api, name, **kwargs: lambda messages, tools: next(replies))
    real = s.Lifecycle
    monkeypatch.setattr(s, "Lifecycle", lambda delete_by: real(delete_by, is_enabled=lambda: True))


def repair(row, note=""):
    return "\n\n".join("### FILE: %s\n```python\n%s%s\n```" % (p, src.rstrip("\n"), note)
                       for p, src in row["reference_patch"].items())


def test_a_first_default_calibration_creates_its_folder_and_keeps_every_answer(tmp_path, receipts, train_row, monkeypatch):
    """F810: the default output folder does not exist yet. F812: the graded answer and the trace are kept beside the
    summary, and replay regrades them from that file alone."""
    answer = {"content": repair(train_row), "finish_reason": "stop", "tool_calls": [],
              "usage": {"prompt_tokens": 10, "completion_tokens": 5}}
    offline_run(monkeypatch, tmp_path, receipts, train_row, [answer])
    s.main(["calibrate", "--repeats", "1", "--workers", "1"])
    (out,) = (tmp_path / "evidence" / "calibration").glob("validation-*.json")
    summary = json.loads(out.read_text(encoding="utf-8"))
    assert summary["outcomes"] == {"passed": 1}
    assert summary["episodes_detail"][0]["final_sha256"] == s.sha(answer["content"])
    raw = out.with_name(summary["episodes_file"])
    (episode,) = [json.loads(line) for line in s.gzip.decompress(raw.read_bytes()).decode("utf-8").splitlines()]
    assert episode["final"] == answer["content"] and episode["trace"][0]["content"] == answer["content"]
    assert s.replay(out) == {"summary": out.name, "episodes": 1, "regraded": 1, "ungraded_episodes": 0, "mismatches": []}
    worker = json.loads(s.WORKER.read_text(encoding="utf-8"))
    assert worker["release"] is False and worker["lifecycle_at"] == "2026-12-15T05:00:00+00:00"


def test_two_different_passing_repairs_leave_different_records(tmp_path, receipts, train_row, monkeypatch):
    answers = [{"content": repair(train_row, note), "finish_reason": "stop", "tool_calls": [],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1}} for note in ("", "\n# checked")]
    offline_run(monkeypatch, tmp_path, receipts, train_row, answers)
    summary = s.run("validation", 2, 1, None, tmp_path / "out.json")
    first, second = summary["episodes_detail"]
    assert first["outcome"] == second["outcome"] == "passed" and first["final_sha256"] != second["final_sha256"]
    assert first["row_sha256"] == second["row_sha256"] == s.digest(train_row)  # F834: the scored row's content
    assert summary["split_file"] == "data/packs/mai-code-repair-r2/validation.jsonl" and len(summary["split_file_sha256"]) == 64


def test_replay_refuses_an_altered_episodes_file(tmp_path, receipts, train_row, monkeypatch):
    answer = {"content": repair(train_row), "finish_reason": "stop", "tool_calls": [], "usage": {}}
    offline_run(monkeypatch, tmp_path, receipts, train_row, [answer])
    out = tmp_path / "out.json"
    s.run("validation", 1, 1, None, out)
    raw = out.with_name(json.loads(out.read_text(encoding="utf-8"))["episodes_file"])
    raw.write_bytes(raw.read_bytes() + b"\0")
    with pytest.raises(SystemExit, match="does not match"):
        s.replay(out)


def scored_summary(tmp_path, receipts, train_row, monkeypatch):
    answer = {"content": repair(train_row), "finish_reason": "stop", "tool_calls": [], "usage": {}}
    offline_run(monkeypatch, tmp_path, receipts, train_row, [answer])
    out = tmp_path / "out.json"
    s.run("validation", 1, 1, None, out)
    return out, json.loads(out.read_text(encoding="utf-8"))


def test_replay_counts_a_graded_episode_without_its_answer_as_a_mismatch(tmp_path, receipts, train_row, monkeypatch):
    """F817: a graded episode must carry its answer; replay fails closed rather than skipping it."""
    out, summary = scored_summary(tmp_path, receipts, train_row, monkeypatch)
    raw = out.with_name(summary["episodes_file"])
    (episode,) = [json.loads(line) for line in s.gzip.decompress(raw.read_bytes()).decode("utf-8").splitlines()]
    del episode["final"]
    summary["episodes_sha256"] = s.write_episodes(raw, [episode])
    out.write_text(json.dumps(summary), encoding="utf-8")
    result = s.replay(out)
    assert result["regraded"] == 0 and result["ungraded_episodes"] == 0
    assert result["mismatches"] == [{"case_id": train_row["id"], "repeat_id": 0, "reason": "no final answer"}]


def test_replay_refuses_a_grader_other_than_the_scored_one(tmp_path, receipts, train_row, monkeypatch):
    """F817: replay regrades only with the grader source the summary's package records."""
    out, summary = scored_summary(tmp_path, receipts, train_row, monkeypatch)
    assert s.replay(out)["mismatches"] == []
    summary["package"]["sources"][s.GRADER.relative_to(s.ROOT).as_posix()] = "0" * 64
    out.write_text(json.dumps(summary), encoding="utf-8")
    with pytest.raises(SystemExit, match="refusing to replay"):
        s.replay(out)


INSTRUCTIONS = "Repair the defects the ticket reports. Use run_tests before you answer."


def candidate_summary(tmp_path, receipts, train_row, monkeypatch):
    """A candidate's summary, scored with INSTRUCTIONS in place of the row's system prompt, as R1 was."""
    s.use_instructions(INSTRUCTIONS)
    try:
        changed = {**train_row, "messages": [{**train_row["messages"][0], "content": INSTRUCTIONS}] + train_row["messages"][1:]}
        answer = {"content": repair(train_row), "finish_reason": "stop", "tool_calls": [], "usage": {}}
        offline_run(monkeypatch, tmp_path, receipts, changed, [answer])
        out = tmp_path / "r1" / "development-candidate.json"
        s.run("validation", 1, 1, None, out)
    finally:
        s.use_instructions(None)
    monkeypatch.setattr(s, "rows", lambda split: [json.loads(json.dumps(train_row))] if s.CANDIDATE is None else
                        [{**train_row, "messages": [{**train_row["messages"][0], "content": s.CANDIDATE}] + train_row["messages"][1:]}])
    return out


def retain(out, text, name="cand_opt_1"):
    path = out.parent / "candidates" / name / "instructions.md"
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_a_candidates_summary_replays_with_its_retained_instructions(tmp_path, receipts, train_row, monkeypatch):
    """F1020: a candidate's rows carry its instructions, so replay finds them beside the summary by their SHA-256,
    regrades every episode, and leaves the incumbent's prompt in place afterwards."""
    out = candidate_summary(tmp_path, receipts, train_row, monkeypatch)
    with pytest.raises(SystemExit, match="no candidates/\\*/instructions.md beside it matches"):
        s.replay(out)
    retain(out, "Another candidate's instructions.", "cand_opt_0")
    retain(out, INSTRUCTIONS)
    assert s.replay(out) == {"summary": out.name, "episodes": 1, "regraded": 1, "ungraded_episodes": 0, "mismatches": []}
    assert s.CANDIDATE is None


def test_replay_checks_given_instructions_against_the_package(tmp_path, receipts, train_row, monkeypatch):
    """F1020: --instructions must be the ones the summary's package records, and an incumbent's summary takes none."""
    out = candidate_summary(tmp_path, receipts, train_row, monkeypatch)
    given = tmp_path / "given.md"
    given.write_text(INSTRUCTIONS, encoding="utf-8")
    s.main(["replay", "--summary", str(out), "--instructions", str(given)])
    given.write_text(INSTRUCTIONS + " Be brief.", encoding="utf-8")
    with pytest.raises(SystemExit, match="is not the instructions"):
        s.main(["replay", "--summary", str(out), "--instructions", str(given)])
    summary = json.loads(out.read_text(encoding="utf-8"))
    del summary["package"]["instructions_sha256"]
    incumbent = out.with_name("development-incumbent.json")
    incumbent.write_text(json.dumps(summary), encoding="utf-8")
    with pytest.raises(SystemExit, match="incumbent's prompt"):
        s.replay(incumbent, given)
    with pytest.raises(SystemExit, match="--instructions only"):
        s.main(["replay", "--summary", str(out), "--instructions", str(given), "--tools", str(given)])
    assert s.CANDIDATE is None


def test_an_episode_whose_row_is_not_in_the_split_is_a_mismatch(tmp_path, receipts, train_row, monkeypatch):
    """F1020: an episode whose row hash is not among the replayed rows is reported, never a crash."""
    out, summary = scored_summary(tmp_path, receipts, train_row, monkeypatch)
    raw = out.with_name(summary["episodes_file"])
    (episode,) = [json.loads(line) for line in s.gzip.decompress(raw.read_bytes()).decode("utf-8").splitlines()]
    summary["episodes_sha256"] = s.write_episodes(raw, [{**episode, "row_sha256": "0" * 64}])
    out.write_text(json.dumps(summary), encoding="utf-8")
    assert s.replay(out)["mismatches"] == [{"case_id": train_row["id"], "repeat_id": 0,
                                            "reason": "row_sha256 not in the split"}]


R1 = s.EVIDENCE / "r1" / "development-34eb436e7438d011.json"


@pytest.mark.skipif(not R1.exists(), reason="the committed R1 summary is not in this copy")
def test_the_committed_r1_summary_replays_with_its_retained_candidate():
    """F1020: the documented command regrades all 120 R1 episodes from the retained candidate bundle."""
    assert s.replay(R1) == {"summary": R1.name, "episodes": 120, "regraded": 120, "ungraded_episodes": 0,
                            "mismatches": []}
    assert s.CANDIDATE is None


@pytest.fixture
def swept(receipts, monkeypatch):
    released = []
    monkeypatch.setattr(s, "settings", lambda: object())
    monkeypatch.setattr(s, "release", lambda conf: released.append(1) or {"status": "deleted"})
    return released


def dead_process():
    import subprocess
    import psutil
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    created = psutil.Process(child.pid).create_time()
    child.kill()
    child.wait()
    return {"pid": child.pid, "created": created}


def record(receipts, process, release):
    s.save(s.WORKER, {**process, "lifecycle_at": json.loads(receipts[0].read_text(encoding="utf-8"))["at"],
                      "release": release})


def test_the_sweep_with_nothing_pending_writes_nothing_and_signs_in_to_nothing(receipts, monkeypatch):
    monkeypatch.setattr(s, "settings", lambda: pytest.fail("signed in with nothing pending"))
    before = sorted(p.name for p in receipts[0].parent.iterdir())
    assert s.sweep(note=lambda text: None) is None
    assert sorted(p.name for p in receipts[0].parent.iterdir()) == before


def test_the_sweep_keeps_a_deployment_with_a_live_worker_before_delete_by(receipts, swept):
    import psutil
    live_receipts(receipts, "2099-01-01T00:00:00+00:00")
    me = psutil.Process()
    record(receipts, {"pid": me.pid, "created": me.create_time()}, True)
    assert s.sweep(note=lambda text: None) is None and swept == []


def test_the_sweep_releases_an_overdue_deployment_even_with_a_live_worker(receipts, swept):
    import psutil
    live_receipts(receipts, "2026-12-15T17:00:00+00:00")
    me = psutil.Process()
    record(receipts, {"pid": me.pid, "created": me.create_time()}, True)
    clock = Clock(s.datetime(2026, 12, 15, 17, 0, tzinfo=s.UTC))
    assert s.sweep(clock=clock, note=lambda text: None) == {"status": "deleted"} and swept == [1]


def test_the_sweep_releases_early_after_a_killed_worker_that_promised_a_release(receipts, swept):
    live_receipts(receipts, "2099-01-01T00:00:00+00:00")
    record(receipts, dead_process(), True)
    assert s.sweep(note=lambda text: None) == {"status": "deleted"} and swept == [1]


@pytest.mark.parametrize("case", ["no release promised", "serving job running", "older lifecycle"])
def test_the_sweep_waits_for_delete_by_otherwise(receipts, swept, case):
    live_receipts(receipts, "2099-01-01T00:00:00+00:00")
    record(receipts, dead_process(), case != "no release promised")
    if case == "serving job running":
        (s.JOBS / "J9").mkdir(parents=True)
        (s.JOBS / "J9" / "job.json").write_text(json.dumps({
            "id": "J9", "task": "T92", "status": "running",
            "command": "pwsh -File outputs\\t92-launch.ps1 -Steps \"calibrate --release\""}), encoding="utf-8")
    if case == "older lifecycle":
        value = json.loads(s.WORKER.read_text(encoding="utf-8"))
        s.save(s.WORKER, {**value, "lifecycle_at": "2026-12-15T04:51:24+00:00"})
    assert s.sweep(note=lambda text: None) is None and swept == []


@pytest.fixture
def candidate():
    yield s.use_instructions
    s.use_instructions(None)


def test_the_incumbent_package_and_rows_are_unchanged_without_a_candidate():
    assert s.CANDIDATE is None and "instructions_sha256" not in s.package()
    frozen = [json.loads(line) for line in s.split_path("development").read_text(encoding="utf-8").splitlines()
              if line.strip()]
    assert s.rows("development") == frozen


def test_a_candidate_changes_the_package_and_only_the_system_prompt(candidate):
    incumbent, frozen = s.digest(s.package()), s.rows("development")
    candidate("Repair the defects the ticket reports. Use run_tests before you answer.")
    assert s.package()["instructions_sha256"] and s.digest(s.package()) != incumbent
    changed = s.rows("development")
    assert len(changed) == len(frozen)
    for new, old in zip(changed, frozen):
        assert new["messages"][0] == {**old["messages"][0], "content": s.CANDIDATE}
        assert new["messages"][1:] == old["messages"][1:]
        assert {k: v for k, v in new.items() if k != "messages"} == {k: v for k, v in old.items() if k != "messages"}


def test_a_candidate_is_rescored_only_on_development_and_never_empty(candidate, tmp_path):
    path = tmp_path / "candidate.md"
    path.write_text("Fix it.", encoding="utf-8")
    for action in ("calibrate", "smoke", "deploy"):
        with pytest.raises(SystemExit, match="baseline or replay only"):
            s.main([action, "--instructions", str(path)])
    with pytest.raises(ValueError):
        candidate("  \n")


def described(tools, text):
    """The tools with new description texts only, as an optimizer candidate rewrites them."""
    value = json.loads(json.dumps(tools))
    value[0]["function"]["description"] = text
    value[0]["function"]["parameters"]["properties"]["files"]["description"] = text
    return value


def test_a_candidates_tool_descriptions_change_the_package_and_the_calls():
    incumbent = s.digest(s.package())
    tools = described(s.INCUMBENT_TOOLS, "Run your own tests on your changed files before you answer.")
    try:
        s.use_tools(tools)
        assert s.al.TOOLS is tools and s.package()["tools"] == tools and s.digest(s.package()) != incumbent
    finally:
        s.use_tools(None)
    assert s.al.TOOLS is s.INCUMBENT_TOOLS and s.CANDIDATE_TOOLS is None and s.digest(s.package()) == incumbent


@pytest.mark.parametrize("change", [
    lambda t: t[0]["function"].update(name="run_all_tests"),
    lambda t: t[0]["function"]["parameters"]["required"].pop(),
    lambda t: t[0]["function"]["parameters"]["properties"]["tests"].update(maxItems=200),
    lambda t: t.append(json.loads(json.dumps(t[0]))),
])
def test_a_candidate_may_change_tool_descriptions_only(change):
    tools = json.loads(json.dumps(s.INCUMBENT_TOOLS))
    change(tools)
    with pytest.raises(ValueError, match="beyond their descriptions"):
        s.use_tools(tools)
    assert s.al.TOOLS is s.INCUMBENT_TOOLS and s.CANDIDATE_TOOLS is None


def test_candidate_tools_need_the_candidates_instructions(tmp_path):
    path = tmp_path / "tools.json"
    path.write_text(json.dumps(s.INCUMBENT_TOOLS), encoding="utf-8")
    with pytest.raises(SystemExit, match="--instructions"):
        s.main(["baseline", "--tools", str(path)])


@pytest.fixture
def lane():
    yield s.use_model
    s.use_model("incumbent")


def test_the_incumbent_lane_keeps_its_deployment_receipts_and_package(lane):
    before = (s.NAME, s.MODEL, s.LABEL, s.SERVING, s.PATHS, s.WORKER, s.digest(s.package()))
    lane("code2")
    lane("incumbent")
    assert (s.NAME, s.MODEL, s.LABEL, s.SERVING, s.PATHS, s.WORKER, s.digest(s.package())) == before
    assert s.NAME == "fsi-mai03-agent-92a" and s.SERVING == s.EVIDENCE / "serving" and "model_version" not in s.package()


@pytest.mark.parametrize("key", ["code2", "thinking1"])
def test_a_comparator_lane_has_its_own_deployment_receipts_worker_and_package(lane, key):
    incumbent = (s.NAME, s.PATHS, s.WORKER, s.digest(s.package()))
    lane(key)
    assert s.NAME != incumbent[0] and s.NAME.startswith("fsi-mai03-") and s.MODEL == s.LANES[key]["model"]
    assert all(p.parent == s.EVIDENCE / "comparators" / key for p in s.PATHS) and s.WORKER != incumbent[2]
    assert s.package()["model_version"] == s.LANES[key]["model_version"] and s.digest(s.package()) != incumbent[3]
    assert "never training data" in s.LABEL and "never the base" not in s.LABEL


def test_a_comparator_deploy_sends_its_model_version(lane, tmp_path, monkeypatch):
    lane("code2")
    monkeypatch.setattr(s, "SERVING", tmp_path)
    monkeypatch.setattr(s, "PATHS", tuple(tmp_path / n for n in ("intent.json", "create.json", "delete.json")))
    import fsi_ft.deploy as d
    sent = {}

    def create(conf, name, **kwargs):
        sent.update(name=name, **kwargs)
        return {"properties": {"provisioningState": "Succeeded"}, "systemData": {"createdAt": "2026-12-16T07:00:00Z"}}
    monkeypatch.setattr(d, "create_deployment", create)
    monkeypatch.setattr("fsi_ft.cleanup.record_resource", lambda *a, **k: None)
    s.deploy(object(), 6, 100)
    assert sent["name"] == "fsi-mai03-code2-92b" and sent["model"] == "mai-code-2-flash"
    assert sent["model_version"] == "2026-11-17" and sent["capacity"] == 100
    intent = json.loads(s.PATHS[0].read_text(encoding="utf-8"))
    assert intent["model_version"] == "2026-11-17" and intent["owner_task"] == "T92"


def test_a_comparator_with_another_live_version_is_refused(lane, tmp_path, monkeypatch):
    lane("code2")
    paths = tuple(tmp_path / n for n in ("intent.json", "create.json", "delete.json"))
    monkeypatch.setattr(s, "PATHS", paths)
    intent = {"at": "2026-12-16T07:00:00+00:00", "name": s.NAME, "model": s.MODEL, "model_format": "Microsoft",
              "sku": "GlobalStandard", "capacity": 100, "delete_by": "2099-01-01T00:00:00+00:00"}
    paths[0].write_text(json.dumps(intent), encoding="utf-8")
    paths[1].write_text(json.dumps({**intent, "at": "2026-12-16T07:00:05+00:00", "outcome": "created",
                                    "created_at": "2026-12-16T07:00:02Z"}), encoding="utf-8")
    import fsi_ft.deploy as d
    live = {"properties": {"model": {"name": "mai-code-2-flash", "version": "2026-11-17", "format": "Microsoft"},
                           "provisioningState": "Succeeded"},
            "sku": {"name": "GlobalStandard", "capacity": 100}, "tags": {"workshop": "fsi-ft"},
            "systemData": {"createdAt": "2026-12-16T07:00:02Z"}}
    monkeypatch.setattr(d, "get_deployment", lambda conf, name: live)
    assert s.verify_live(object())["version"] == "2026-11-17"
    live["properties"]["model"]["version"] = "2027-01-01"
    with pytest.raises(SystemExit, match="not this lane's instance"):
        s.verify_live(object())


@pytest.mark.parametrize("argv", [["baseline", "--model", "code2", "--instructions", "x.md"],
                                  ["calibrate", "--model", "thinking1"]])
def test_a_comparator_runs_the_incumbents_agent_unchanged(lane, argv):
    with pytest.raises(SystemExit, match="comparator runs the incumbent's agent unchanged"):
        s.main(argv)
    assert s.LANE == "incumbent"


def test_a_comparator_summary_is_descriptive_and_kept_apart(lane, monkeypatch):
    seen = {}
    monkeypatch.setattr(s, "run", lambda split, repeats, workers, limit, out, release_after=False: seen.update(
        split=split, out=out, kind=s.COMPARATOR_KIND.format(split=split, label=s.LABEL)) or {
        "episodes": 0, "failure_rate": 0, "outcomes": {}, "tool_calls": 0})
    s.main(["baseline", "--model", "thinking1"])
    assert seen["split"] == "development" and seen["out"].parent == s.EVIDENCE / "comparators" / "thinking1"
    assert seen["kind"].startswith("comparator episodes on development") and "never a gate record" in seen["kind"]


def test_the_sweep_checks_every_lane(lane, monkeypatch):
    swept = []
    monkeypatch.setattr(s, "sweep", lambda: swept.append((s.LANE, s.PATHS[0].parent.name)))
    s.main(["sweep"])
    assert swept == [("incumbent", "serving"), ("code2", "code2"), ("thinking1", "thinking1")]
