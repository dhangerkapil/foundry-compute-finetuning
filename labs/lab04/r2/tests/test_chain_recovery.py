"""Round-5 regressions (offline): monitor state recovery (F620), acknowledged O32
delivery (F621), finish recovery (F619) and the seeded main2 submission (F622)."""
import contextlib
import json
import sys
from argparse import Namespace
from pathlib import Path
from unittest.mock import Mock

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "harness"))

import chain_r2  # noqa: E402
import run_r2  # noqa: E402
from fsi_ft import jobs  # noqa: E402

ACK = Namespace(returncode=0, stdout='{"ok": true}', stderr="")
REAL_BUS = chain_r2.bus  # before the autouse fixture replaces it
FAILED = Namespace(returncode=1, stdout="", stderr="BuildCoordinator unavailable")
ARGS = dict(run="main1", deadline="2026-12-15T08:51:05Z", watch="J1", finish="J2", stall_at=None,
            steps_expected=21, cap_hours=52)


@pytest.fixture(autouse=True)
def offline(monkeypatch, tmp_path):
    def refuse(*a, **k):
        raise AssertionError("a test reached a real child process: " + str(a)[:200])
    monkeypatch.setattr(chain_r2, "python", refuse)
    monkeypatch.setattr(chain_r2, "bus", refuse)
    monkeypatch.setattr(chain_r2, "start_job", refuse)
    monkeypatch.setattr(chain_r2, "JOBS", tmp_path / "jobs")
    monkeypatch.setattr(chain_r2, "EVIDENCE", tmp_path / "evidence")
    monkeypatch.setattr(chain_r2, "LOCAL", tmp_path / "local")
    (tmp_path / "evidence" / "main1").mkdir(parents=True)
    (tmp_path / "local" / "main1").mkdir(parents=True)


def registered(tmp_path, job_id, command, status, created):
    folder = tmp_path / "jobs" / job_id
    folder.mkdir(parents=True)
    (folder / "job.json").write_text(json.dumps({"id": job_id, "task": "T79", "command": command, "status": status,
                                                 "created": created}), encoding="utf-8")


def intent(tmp_path):
    (tmp_path / "evidence" / "main1" / "deployment-intent.json").write_text(json.dumps(
        {"at": "2026-12-14T10:00:00+00:00", "name": "dep", "delete_by": "2099-01-01T00:00:00+00:00"}), encoding="utf-8")


def test_torn_state_still_cleans_up_and_is_rebuilt(tmp_path, monkeypatch):
    intent(tmp_path)
    (tmp_path / "local" / "main1" / "chain.json").write_text("{", encoding="utf-8")  # torn
    registered(tmp_path, "J7", chain_r2.watch_command("main1", ARGS["deadline"]), "completed", "2026-12-14T01:00:00")
    registered(tmp_path, "J8", chain_r2.finish_command("main1", "J7"), "completed", "2026-12-14T02:00:00")
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "completed", "rc": 0, "seconds": 9000})
    calls = []
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(a) or 0)
    for _ in range(2):
        assert chain_r2.tick(Namespace(**ARGS)) == 0
    assert sum("delete" in a for a in calls) == 2  # no deletion receipt was written by the stub
    state = json.loads((tmp_path / "local" / "main1" / "chain.json").read_text(encoding="utf-8"))
    assert state["watch"] == "J7" and state["finish"] == "J8" and "rebuilt" in state["log"][0]
    assert not list((tmp_path / "local" / "main1").glob("*.part"))


def test_lost_state_never_deletes_under_a_running_finish_job(tmp_path, monkeypatch):
    intent(tmp_path)
    (tmp_path / "local" / "main1" / "chain.json").write_text("not json", encoding="utf-8")
    registered(tmp_path, "J8", chain_r2.finish_command("main1"), "running", "2026-12-14T02:00:00")
    states = {"J8": {"status": "running"}}
    monkeypatch.setattr(chain_r2, "job", lambda i: states.get(i, {"status": "completed", "rc": 0, "seconds": 9000}))
    calls = []
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(a) or 0)
    chain_r2.tick(Namespace(**ARGS))
    assert not any("delete" in a for a in calls)


def stalled_progress(tmp_path):
    (tmp_path / "local" / "main1" / "progress.json").write_text(json.dumps(
        {"at": "2026-12-14T06:10:00+00:00", "status": "running", "attempt": 2, "steps_seen": [], "steps_at": []}),
        encoding="utf-8")


def test_o32_delivery_is_retried_until_acknowledged(tmp_path, monkeypatch):
    stalled_progress(tmp_path)
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 0)
    replies, calls = [FAILED, FAILED, ACK, ACK], []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append(tool) or replies.pop(0))
    args = Namespace(**{**ARGS, "stall_at": "2026-12-14T06:00:00Z"})
    chain_r2.tick(args)
    decision = json.loads((tmp_path / "evidence" / "main1" / "o32-check.json").read_text(encoding="utf-8"))
    assert decision["stalled"] is True
    assert calls == ["post_notice", "update_task"]  # both failed
    chain_r2.tick(args)
    assert calls[2:] == ["post_notice", "update_task"]  # retried, now acknowledged
    chain_r2.tick(args)
    assert len(calls) == 4  # nothing more once acknowledged
    assert json.loads((tmp_path / "evidence" / "main1" / "o32-check.json").read_text(encoding="utf-8")) == decision


def test_o32_decision_survives_lost_state_and_is_sent_again(tmp_path, monkeypatch):
    stalled_progress(tmp_path)
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 0)
    calls = []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append(tool) or ACK)
    args = Namespace(**{**ARGS, "stall_at": "2026-12-14T06:00:00Z"})
    chain_r2.tick(args)
    (tmp_path / "local" / "main1" / "chain.json").write_text("{", encoding="utf-8")  # interrupted later
    chain_r2.tick(args)
    assert calls == ["post_notice", "update_task"] * 2  # at least once, never silently dropped


@pytest.mark.parametrize("out,ok", [(ACK, True), (FAILED, False), (Namespace(returncode=0, stdout="Not done", stderr=""), False),
                                    (Namespace(returncode=0, stdout='{"error": "x"}', stderr=""), False),
                                    (Namespace(returncode=0, stdout='{"ok": false}', stderr=""), False), (None, False)])
def test_acknowledged(out, ok):
    assert chain_r2.acknowledged(out) is ok


def test_finish_without_collect_receipt_exits_8(tmp_path, monkeypatch):
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "completed", "rc": 0})
    assert chain_r2.finish(Namespace(run="main1", after="J1", owner_hours=8)) == 8
    (tmp_path / "evidence" / "main1" / "collect.json").write_text("{", encoding="utf-8")  # torn
    assert chain_r2.finish(Namespace(run="main1", after="J1", owner_hours=8)) == 8


def ended_job(tmp_path, monkeypatch, finish_rc, collect=True, last="cancelled"):
    (tmp_path / "evidence" / "main1" / "watch.json").write_text(json.dumps({"status": last}), encoding="utf-8")
    if collect:
        (tmp_path / "evidence" / "main1" / "collect.json").write_text(json.dumps({"job": {"status": last}}),
                                                                      encoding="utf-8")
    states = {"J1": {"status": "completed", "rc": 0, "seconds": 9000}, "J2": {"status": "completed", "rc": finish_rc}}
    monkeypatch.setattr(chain_r2, "job", lambda i: states.get(i, {}))
    started, calls = [], []
    monkeypatch.setattr(chain_r2, "start_job", lambda name, command: started.append(command) or "J" + str(10 + len(started)))
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append((tool, arguments)) or ACK)
    return states, started, calls


@pytest.mark.parametrize("finish_rc,collect,expected", [
    (1, True, ["finish"]),                 # J1156's old code: deploy refused for a cancelled job
    (8, False, ["collect", "finish"]),     # collect.json missing
    (7, True, ["collect", "finish"])])     # the watcher's collection failed
def test_finish_without_a_result_is_rerun(tmp_path, monkeypatch, finish_rc, collect, expected):
    states, started, calls = ended_job(tmp_path, monkeypatch, finish_rc, collect)
    chain_r2.tick(Namespace(**ARGS))
    # The finish job never starts beside a collect started this tick; it follows once that ends.
    assert [("collect" if "chain_r2.py collect" in c else "finish") for c in started] == expected[:1]
    # The lead is told of the re-run and of how the job ended; the owner is not called back yet.
    assert [t for t, _ in calls] == ["post_notice", "post_notice"] and "ended cancelled" in calls[1][1]["text"]
    chain_r2.tick(Namespace(**ARGS))  # the stub shows the new collect J11 as ended
    assert [("collect" if "chain_r2.py collect" in c else "finish") for c in started] == expected
    assert started[-1] == chain_r2.finish_command("main1", "J11" if "collect" in expected else "J1")
    chain_r2.tick(Namespace(**ARGS))
    assert len(started) == len(expected)  # the new finish job has not ended: nothing more


def test_finish_reruns_are_bounded_then_the_owner_is_called_back(tmp_path, monkeypatch):
    states, started, calls = ended_job(tmp_path, monkeypatch, 1)
    for n in range(3):
        chain_r2.tick(Namespace(**ARGS))
        latest = json.loads((tmp_path / "local" / "main1" / "chain.json").read_text(encoding="utf-8"))["finish"]
        states[latest] = {"status": "completed", "rc": 1}
    assert len(started) == chain_r2.MAX_RECOVERIES
    assert [t for t, _ in calls][-2:] == ["post_notice", "update_task"]
    assert calls[-1][1]["status"] == "changes_requested"


def test_watcher_that_stopped_early_calls_the_owner_back(tmp_path, monkeypatch):
    states, started, calls = ended_job(tmp_path, monkeypatch, 7, last="running")
    states["J1"] = {"status": "completed", "rc": 1, "seconds": 30}
    chain_r2.tick(Namespace(**ARGS))
    chain_r2.tick(Namespace(**ARGS))
    assert not started and [t for t, _ in calls] == ["post_notice", "update_task"]


@pytest.mark.parametrize("last", ["running", "succeeded"])  # training, or the watcher's own collect
@pytest.mark.parametrize("used", [[], ["J1241", "J1274"]])  # main2's state when J1279 started
def test_finish_stopped_while_its_watcher_runs_waits_for_it(tmp_path, monkeypatch, last, used):
    # J1241, J1274: stopped from outside (rc 1, empty log) while watcher J1240 still ran.
    states, started, calls = ended_job(tmp_path, monkeypatch, 1, collect=False, last=last)
    states["J1"] = {"status": "running"}
    (tmp_path / "local" / "main1" / "chain.json").write_text(json.dumps(
        {"watch": "J1", "finish": "J2", "log": [], "outbox": {}, "recoveries": list(used)}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 0)  # the pace read
    for _ in range(2):
        chain_r2.tick(Namespace(**ARGS))
    # No finish job waits beside the watcher, and no second collect starts beside the watcher's own.
    assert not started and [t for t, _ in calls] == ["post_notice"] and "not a re-run" in calls[0][1]["text"]
    state = json.loads((tmp_path / "local" / "main1" / "chain.json").read_text(encoding="utf-8"))
    assert state["finish"] == "pending" and state["recoveries"] == used and state["replaced"] == ["J2"]
    assert sum("starts once J1 ends" in line for line in state["log"]) == 1
    states["J1"] = {"status": "completed", "rc": 0, "seconds": 9000}
    chain_r2.tick(Namespace(**ARGS))
    assert started == [chain_r2.finish_command("main1", "J1")]  # it reads the watcher's exit code
    chain_r2.tick(Namespace(**ARGS))
    assert len(started) == 1


def test_collect_stops_at_the_first_failure(monkeypatch):
    calls = []
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(Path(a[0]).name + " " + a[1]) or (2 if "per-task" in a else 0))
    assert chain_r2.collect(Namespace(run="main1")) == 2
    assert calls == ["run_r2.py collect", "run_r2.py per-task"]
    calls.clear()
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(list(a)) or 0)
    assert chain_r2.collect(Namespace(run="main1")) == 0
    assert calls[-1][1:] == ["--run", "main1", *chain_r2.REGRADE]


def test_new_watchers_exit_with_the_collection_result():
    command = chain_r2.watch_command("main2", "2026-12-15T12:00:00Z")
    assert command.endswith("chain_r2.py collect --run main2; exit $LASTEXITCODE")


# F622: main2 resubmits main1's recipe with main1's seed.

def submit_fixture(tmp_path, monkeypatch, earlier_hp=None):
    evidence = tmp_path / "evidence"
    monkeypatch.setattr(run_r2, "EVIDENCE", evidence)
    hp = {"n_epochs": 1, "batch_size": 4, "learning_rate_multiplier": 1.0, "compute_multiplier": 1.0,
          "eval_interval": 1, "eval_samples": 1}
    local = tmp_path / "local" / "main2"
    local.mkdir(parents=True)
    prepared = {}
    for name in ("train.jsonl", "validation.jsonl"):
        (local / name).write_bytes(b"{}\n")
        prepared[name] = {"rows": 1, "sha256": run_r2.sha_bytes(b"{}\n"), "bytes": 3}
    (evidence / "main2").mkdir(parents=True, exist_ok=True)
    (evidence / "main2" / "preparation.json").write_text(json.dumps({"prepared": prepared}), encoding="utf-8")
    (evidence / "main1").mkdir(parents=True, exist_ok=True)
    (evidence / "main1" / "training-request.json").write_text(json.dumps(
        {"model": run_r2.TRAINING_MODEL, "hyperparameters": earlier_hp or hp, "pass_threshold": 0.5,
         "grader_source_sha256": run_r2.sha_bytes(run_r2.grader()["source"].encode("utf-8")),
         "preparation": prepared}), encoding="utf-8")
    (evidence / "main1" / "training-submit.json").write_text(json.dumps(
        {"response": {"id": "ftjob-main1", "seed": 956002718}}), encoding="utf-8")
    sdk = Mock()
    sdk.with_options.return_value = sdk
    sdk.fine_tuning.jobs.create.return_value = {"id": "ftjob-main2", "status": "pending", "seed": 956002718}
    monkeypatch.setattr(run_r2, "clients", lambda settings: contextlib.nullcontext(sdk))
    monkeypatch.setattr(jobs, "upload_file", lambda settings, path, **k: {"id": "file-" + path.stem})
    import fsi_ft.cleanup
    monkeypatch.setattr(fsi_ft.cleanup, "record_resource", lambda *a, **k: None)
    monkeypatch.chdir(tmp_path)  # the default submission journal goes under outputs/ of the cwd
    settings = Namespace(openai_endpoint="https://example.invalid/")
    return settings, evidence, local, sdk


def test_main2_sends_main1_seed_and_records_it(tmp_path, monkeypatch):
    settings, evidence, local, sdk = submit_fixture(tmp_path, monkeypatch)
    run_r2.submit(settings, evidence / "main2", local, "main2", 1, 1.0, 30, training_type="global", same_as="main1")
    payload = sdk.fine_tuning.jobs.create.call_args.kwargs
    assert payload["seed"] == 956002718 and payload["extra_body"] == {"trainingType": "GlobalStandard"}
    request = json.loads((evidence / "main2" / "training-request.json").read_text(encoding="utf-8"))
    assert request["seed"] == 956002718 and request["same_recipe_as"] == "main1"
    receipt = json.loads((evidence / "main2" / "training-submit.json").read_text(encoding="utf-8"))
    assert receipt["seed_kept"] is True


def test_main2_refuses_a_different_recipe_before_any_upload(tmp_path, monkeypatch):
    settings, evidence, local, sdk = submit_fixture(tmp_path, monkeypatch, earlier_hp={"n_epochs": 2})
    monkeypatch.setattr(jobs, "upload_file", lambda *a, **k: (_ for _ in ()).throw(AssertionError("uploaded")))
    with pytest.raises(SystemExit, match="hyperparameters"):
        run_r2.submit(settings, evidence / "main2", local, "main2", 1, 1.0, 30, same_as="main1")
    with pytest.raises(SystemExit, match="differs"):
        run_r2.submit(settings, evidence / "main2", local, "main2", 1, 1.0, 30, seed=1, same_as="main1")
    sdk.fine_tuning.jobs.create.assert_not_called()


def test_cli_accepts_seed_and_same_as(monkeypatch):
    seen = {}
    monkeypatch.setattr(run_r2, "submit", lambda *a: seen.setdefault("args", a) or {"id": "x"})
    import fsi_ft.config
    monkeypatch.setattr(fsi_ft.config.Settings, "load", staticmethod(lambda: Namespace(azure_config_dir=None)))
    monkeypatch.setattr(sys, "argv", ["run_r2.py", "submit", "--run", "main2", "--training-type", "global",
                                      "--seed", "956002718", "--same-as", "main1"])
    run_r2.main()
    assert seen["args"][-2:] == (956002718, "main1")


@pytest.mark.parametrize("seed", [True, -1, 2**31, 1.5])
def test_bad_seed_never_posts(seed, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    sdk = Mock()
    sdk.with_options.return_value = sdk
    with pytest.raises(ValueError, match="seed"):
        jobs.submit_rft(Namespace(openai_endpoint="https://example.invalid/"), "file-train", model="m",
                        grader={"type": "python", "source": "x"}, client=sdk, seed=seed)
    sdk.fine_tuning.jobs.create.assert_not_called()


# F624: the O32 check decides on any unfinished status, and an ended job is reported with its error.

@pytest.mark.parametrize("status,watch_status,observed_at,outcome,owner", [
    ("queued", None, "2026-12-14T06:10:00+00:00", "stalled", True),      # re-queued for capacity
    ("pending", None, "2026-12-14T06:10:00+00:00", "stalled", True),
    ("failed", None, "2026-12-14T06:10:00+00:00", "ended failed", True),
    ("failed", None, "2026-12-14T03:00:00+00:00", "ended failed", True),  # before the cutoff: decided at once
    ("running", "cancelled", "2026-12-14T03:00:00+00:00", "ended cancelled", False),  # stale pace, watcher saw it
    ("succeeded", None, "2026-12-14T03:00:00+00:00", "succeeded", False),
    ("queued", None, "2026-12-14T05:50:00+00:00", None, False)])           # unfinished before the cutoff: wait
def test_o32_check_decides_on_any_status(tmp_path, monkeypatch, status, watch_status, observed_at, outcome, owner):
    error = {"code": "TrainingFailed", "message": "capacity"} if status == "failed" else None
    (tmp_path / "local" / "main1" / "progress.json").write_text(json.dumps(
        {"at": observed_at, "status": status, "attempt": 2, "steps_seen": [], "steps_at": [], "error": error}),
        encoding="utf-8")
    if watch_status:
        (tmp_path / "evidence" / "main1" / "watch.json").write_text(json.dumps({"status": watch_status}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 0)
    calls = []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append((tool, arguments)) or ACK)
    chain_r2.tick(Namespace(**{**ARGS, "stall_at": "2026-12-14T06:00:00Z"}))
    check = tmp_path / "evidence" / "main1" / "o32-check.json"
    if outcome is None:
        assert not check.exists() and not calls
        return
    decision = json.loads(check.read_text(encoding="utf-8"))
    assert outcome in decision["outcome"]
    assert [t for t, _ in calls] == (["post_notice", "update_task"] if owner else ["post_notice"])
    if status == "failed":
        assert "TrainingFailed" in calls[0][1]["text"] and decision["error"] == error


def test_a_run_without_the_o32_rule_reports_how_it_ended(tmp_path, monkeypatch):
    (tmp_path / "local" / "main1" / "progress.json").write_text(json.dumps(
        {"at": "2026-12-14T03:00:00+00:00", "status": "failed", "attempt": 1, "steps_at": [],
         "error": {"code": "E1", "message": "boom"}}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 0)
    calls = []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append((tool, arguments)) or ACK)
    chain_r2.tick(Namespace(**ARGS))
    chain_r2.tick(Namespace(**ARGS))
    assert [t for t, _ in calls] == ["post_notice", "update_task"] and "E1" in calls[0][1]["text"]
    assert not (tmp_path / "evidence" / "main1" / "o32-check.json").exists()


def test_the_stall_cancel_is_not_an_o31_event(tmp_path, monkeypatch):
    (tmp_path / "evidence" / "main1" / "o32-check.json").write_text(json.dumps(
        {"at": "2026-12-14T06:10:00+00:00", "outcome": "stalled: ...", "stalled": True, "ended": None, "pace": {}}),
        encoding="utf-8")
    (tmp_path / "evidence" / "main1" / "watch.json").write_text(json.dumps({"status": "cancelled"}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 2)
    state = {"watch": "J1", "finish": "J2", "log": [], "recoveries": [],
             "outbox": {"o32 2026-12-14T06:10:00+00:00": [{"tool": "post_notice", "arguments": {}, "done": "x"}]}}
    (tmp_path / "local" / "main1" / "chain.json").write_text(json.dumps(state), encoding="utf-8")
    calls = []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append((tool, arguments)) or ACK)
    chain_r2.tick(Namespace(**{**ARGS, "stall_at": "2026-12-14T06:00:00Z"}))
    assert [t for t, _ in calls] == ["post_notice"]  # F633: no owner call-back, no O31 rule 5 wording
    assert "main2 may proceed" in calls[0][1]["text"] and "O31" not in calls[0][1]["text"]


def test_an_error_that_arrives_later_is_sent_on_its_own(tmp_path, monkeypatch):
    (tmp_path / "local" / "main1" / "progress.json").write_text(json.dumps(
        {"at": "2026-12-14T06:10:00+00:00", "status": "running", "attempt": 2, "steps_at": []}), encoding="utf-8")
    (tmp_path / "evidence" / "main1" / "watch.json").write_text(json.dumps({"status": "failed"}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 2)  # pace read failed
    calls = []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append((tool, arguments)) or ACK)
    args = Namespace(**{**ARGS, "stall_at": "2026-12-14T06:00:00Z"})
    chain_r2.tick(args)
    assert [t for t, _ in calls] == ["post_notice", "update_task"] and "null" in calls[0][1]["text"]
    error = {"code": "TrainingFailed", "message": "capacity lost"}
    (tmp_path / "evidence" / "main1" / "collect.json").write_text(json.dumps(
        {"job": {"status": "failed", "error": error}}), encoding="utf-8")
    chain_r2.tick(args)
    chain_r2.tick(args)
    assert [t for t, _ in calls][2:] == ["post_notice"] and "capacity lost" in calls[2][1]["text"]  # F634, once
    decision = json.loads((tmp_path / "evidence" / "main1" / "o32-check.json").read_text(encoding="utf-8"))
    assert decision["error"] is None  # the decision itself stays as made


def test_the_forecast_follows_a_step0_keep_decision(tmp_path, monkeypatch):
    def progress(steps, forecast):
        (tmp_path / "local" / "main1" / "progress.json").write_text(json.dumps(
            {"at": "2026-12-14T05:00:00+00:00", "status": "running", "attempt": 2, "steps_seen": steps,
             "steps_at": [1797224000 + 60 * s for s in steps], "projected_finish": forecast}), encoding="utf-8")
    progress([0], None)
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 0)
    calls = []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append((tool, arguments)) or ACK)
    args = Namespace(**{**ARGS, "stall_at": "2026-12-14T06:00:00Z"})
    chain_r2.tick(args)
    assert len(calls) == 1 and "keep main1" in calls[0][1]["text"]
    progress([0, 1], "2026-12-14T13:30:00+00:00")
    chain_r2.tick(args)
    chain_r2.tick(args)
    assert len(calls) == 2 and "2026-12-14T13:30:00" in calls[1][1]["text"]  # F635, once


def test_the_bus_call_bypasses_cmd_exe(tmp_path, monkeypatch):
    wrapper = tmp_path / "coordinator.cmd"
    wrapper.write_text('@echo off\n"C:\\py\\python.exe" -X utf8 "C:\\ab\\cli.py" %*\n', encoding="utf-8")
    monkeypatch.setattr(chain_r2, "COORDINATOR_CLI", wrapper)
    seen = []
    monkeypatch.setattr(chain_r2.subprocess, "run", lambda argv, **k: seen.append(argv) or ACK)
    command = chain_r2.watch_command("main2", "2026-12-15T12:21:41Z")
    assert "&" in command
    REAL_BUS("start_job", {"task_id": "T79", "command": command})
    argv = seen[0]
    assert argv[:4] == ["C:\\py\\python.exe", "-X", "utf8", "C:\\ab\\cli.py"]  # never coordinator.cmd
    assert json.loads(argv[-1])["command"] == command  # one argument, & and quotes intact


def test_the_bus_call_fails_closed_without_the_cli_entry(tmp_path, monkeypatch):
    monkeypatch.setattr(chain_r2, "COORDINATOR_CLI", tmp_path / "missing.cmd")
    monkeypatch.setattr(chain_r2.subprocess, "run", lambda *a, **k: pytest.fail("ran a child process"))
    out = REAL_BUS("post_notice", {"task_id": "T79", "text": "x"})
    assert out.returncode is None and not chain_r2.acknowledged(out)


def test_an_error_on_the_stall_cancel_is_for_the_record(tmp_path, monkeypatch):
    (tmp_path / "evidence" / "main1" / "o32-check.json").write_text(json.dumps(
        {"at": "2026-12-14T06:10:00+00:00", "outcome": "stalled: ...", "stalled": True, "ended": None, "pace": {}}),
        encoding="utf-8")
    (tmp_path / "evidence" / "main1" / "watch.json").write_text(json.dumps({"status": "cancelled"}), encoding="utf-8")
    (tmp_path / "evidence" / "main1" / "collect.json").write_text(json.dumps(
        {"job": {"status": "cancelled", "error": {"code": "JobCancelled", "message": "cancelled by user"}}}),
        encoding="utf-8")
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 2)
    state = {"watch": "J1", "finish": "J2", "log": [], "recoveries": [],
             "outbox": {"o32 2026-12-14T06:10:00+00:00": [{"tool": "post_notice", "arguments": {}, "done": "x"}]}}
    (tmp_path / "local" / "main1" / "chain.json").write_text(json.dumps(state), encoding="utf-8")
    calls = []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append((tool, arguments)) or ACK)
    chain_r2.tick(Namespace(**{**ARGS, "stall_at": "2026-12-14T06:00:00Z"}))
    chain_r2.tick(Namespace(**{**ARGS, "stall_at": "2026-12-14T06:00:00Z"}))
    texts = [a["text"] for t, a in calls if t == "post_notice"]
    assert all(t == "post_notice" for t, _ in calls)  # no owner call-back for the directed cancel
    late = [x for x in texts if "known now" in x]
    assert len(late) == 1 and "JobCancelled" in late[0] and "O32 stall decision directed" in late[0]
    assert "O31" not in late[0]
