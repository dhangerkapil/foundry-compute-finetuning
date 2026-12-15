"""Retried RFT jobs: attempt tracking, the before/after binding, deadlines and the chain (offline)."""
import contextlib
import json
import sys
from argparse import Namespace
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "harness"))

import chain_r2  # noqa: E402
import replay_bundle  # noqa: E402
import run_r2  # noqa: E402
import score_r2  # noqa: E402

EVENTS = [{"created_at": 100, "message": "Training started."},
          {"created_at": 150, "message": "Step 1: training mean reward=0.5", "data": {"step": 1}},
          {"created_at": 200, "message": "Job failed. (attempt 1)"},
          {"created_at": 300, "message": "Training started (retry 1)."},
          {"created_at": 350, "message": "Step 1: training mean reward=0.5", "data": {"step": 1}}]
IDS = ["t1", "t2"]


ACK = Namespace(returncode=0, stdout='{"ok": true}', stderr="")


@pytest.fixture(autouse=True)
def no_child_processes(monkeypatch, tmp_path):
    """Offline: chain_r2 may not start a real child process or BuildCoordinator call (F614),
    and reads an empty job registry, never the repo's live one."""
    def refuse(*a, **k):
        raise AssertionError("a test reached a real child process: " + str(a)[:200])
    # chain_r2 starts children only through these two; a test that needs one stubs it.
    monkeypatch.setattr(chain_r2, "python", refuse)
    monkeypatch.setattr(chain_r2, "bus", refuse)
    monkeypatch.setattr(chain_r2, "JOBS", tmp_path / "jobs")


def test_attempts_split_on_retry_start():
    starts = run_r2.attempt_starts(EVENTS)
    assert starts == [100, 300]
    assert [run_r2.attempt_of(e["created_at"], starts) for e in EVENTS] == [1, 1, 1, 2, 2]
    assert run_r2.attempt_of(50, starts) == 0


class FakeClient:
    """Eval runs and output items for run_r2.per_task."""
    def __init__(self, runs):
        self.evals = Namespace(runs=Namespace(list=lambda eval_id, limit: [r for r, _ in runs],
                                              output_items=Namespace(list=lambda run_id, eval_id, limit: dict(
                                                  (r["id"], i) for r, i in runs)[run_id])))


def per_task_with(tmp_path, monkeypatch, runs):
    from fsi_ft import jobs
    (tmp_path / "training-submit.json").write_text(json.dumps({"response": {"id": "ftjob-1"}}), encoding="utf-8")
    monkeypatch.setattr(run_r2, "clients", lambda settings: contextlib.nullcontext(FakeClient(runs)))
    monkeypatch.setattr(jobs, "get_job", lambda *a, **k: {"eval": "eval-1", "status": "running"})
    monkeypatch.setattr(jobs, "list_events", lambda *a, **k: EVENTS)
    run_r2.per_task(None, tmp_path)
    return json.loads((tmp_path / "per-task.json").read_text(encoding="utf-8"))


def items(score):
    return [{"datasource_item": {"id": i}, "datasource_item_id": n, "status": "pass" if score else "fail",
             "results": [{"score": score}]} for n, i in enumerate(IDS)]


def test_retry_without_evaluations_has_no_final_step(tmp_path, monkeypatch):
    # Two training starts, but only the failed attempt evaluated (F600 hold).
    value = per_task_with(tmp_path, monkeypatch, [({"id": "a1s0", "name": "Step 0", "created_at": 120}, items(0)),
                                                  ({"id": "a1s20", "name": "Step 20", "created_at": 190}, items(1))])
    assert value["attempt"] == 2
    assert list(value["steps"]) == ["Step 0"] and value["steps"]["Step 0"]["run_id"] == "a1s0"
    assert value["step0_attempt"] == 1 and len(value["runs"]) == 2


def test_retry_keeps_both_runs_and_binds_the_retry(tmp_path, monkeypatch):
    value = per_task_with(tmp_path, monkeypatch, [({"id": "a1s1", "name": "Step 1", "created_at": 160}, items(0)),
                                                  ({"id": "a2s1", "name": "Step 1", "created_at": 360}, items(1)),
                                                  ({"id": "a1s0", "name": "Step 0", "created_at": 120}, items(0))])
    assert value["steps"]["Step 1"]["run_id"] == "a2s1" and value["steps"]["Step 0"]["run_id"] == "a1s0"
    assert sorted(r["run_id"] for r in value["runs"]) == ["a1s0", "a1s1", "a2s1"] and not value["ambiguous_steps"]


def card(tmp_path, monkeypatch, status, model, ambiguous=(), change=None):
    monkeypatch.setattr(score_r2, "EVIDENCE", tmp_path)
    monkeypatch.setattr(score_r2, "frozen_test", lambda: (
        [{"id": i, "codebase": "c", "bug_class": "b", "files_touched": 1} for i in IDS],
        {"generator_version": "x", "files": {"test.jsonl": "0" * 64}}))
    monkeypatch.setattr(score_r2, "breakdown", lambda records, passed: {})

    def step(run_id, score):
        return {"run_id": run_id, "attempt": 2, "status": "completed", "result_counts": {"errored": 0},
                "items": [{"task_id": i, "score": score, "status": "pass" if score else "fail"} for i in IDS]}
    folder = tmp_path / "main1"
    folder.mkdir()
    per_task = {"job": "ftjob-1", "eval": "eval-1", "job_status": status, "fine_tuned_model": model,
                "attempt_starts": [100, 300], "attempt": 2, "step0_attempt": 2, "ambiguous_steps": list(ambiguous),
                "steps": {"Step 0": step("r0", 0.0), "Step 3": step("r3", 1.0)}}
    collected = {"job": {"id": "ftjob-1", "eval": "eval-1", "status": status, "fine_tuned_model": model},
                 "attempt_starts": [100, 300],
                 "reward_events": [{"step": 3, "full_valid_mean_reward": 0.1, "attempt": 1},
                                   {"step": 3, "full_valid_mean_reward": 0.9, "attempt": 2},
                                   {"step": 0, "full_valid_mean_reward": 0.2, "attempt": 2}]}
    if change:
        change(per_task, collected)
    (folder / "training-submit.json").write_text(json.dumps({"response": {"id": "ftjob-1"}}), encoding="utf-8")
    (folder / "per-task.json").write_text(json.dumps(per_task), encoding="utf-8")
    (folder / "collect.json").write_text(json.dumps(collected), encoding="utf-8")
    return score_r2.report(Namespace(run="main1", tuned="tuned-main1", frontier="frontier"))


def test_succeeded_job_gives_primary_result_from_last_attempt(tmp_path, monkeypatch):
    service = card(tmp_path, monkeypatch, "succeeded", "m-ft")["service"]
    assert service["primary"] and "paired_bootstrap" in service
    assert service["final_mean_reward"] == 0.9 and service["step0_mean_reward"] == 0.2
    assert service["binding"]["final_run"] == "r3" and service["binding"]["job"] == "ftjob-1"


@pytest.mark.parametrize("status,model", [("running", None), ("failed", None), ("cancelled", None),
                                          ("succeeded", None)])
def test_unfinished_job_is_descriptive_only(tmp_path, monkeypatch, status, model):
    service = card(tmp_path, monkeypatch, status, model)["service"]
    assert not service["primary"]
    assert "paired_bootstrap" not in service and "mcnemar" not in service


def retry_without_steps(p, c):
    # main1: attempt 1 evaluated Step 0 to Step 3, then failed; the retry (attempt 2) reported no step.
    def run(name, run_id, score):
        return {"name": name, **p["steps"]["Step 3"], "run_id": run_id, "attempt": 1,
                "items": [{"task_id": i, "score": score, "status": "pass" if score else "fail"} for i in IDS]}
    p["runs"] = [run("Step 0", "a1s0", 0.0), run("Step 1", "a1s1", 0.0), run("Step 3", "a1s3", 1.0)]
    p["steps"] = {"Step 0": {**p["runs"][0]}}
    p["step0_attempt"] = 1
    c["reward_events"] = [{"step": 0, "full_valid_mean_reward": 0.2, "attempt": 1},
                          {"step": 3, "full_valid_mean_reward": 0.7, "attempt": 1}]


@pytest.mark.parametrize("status", ["cancelled", "failed"])
def test_job_without_a_model_falls_back_to_its_last_complete_attempt(tmp_path, monkeypatch, status):
    service = card(tmp_path, monkeypatch, status, None, change=retry_without_steps)["service"]
    assert not service["primary"] and "paired_bootstrap" not in service and "mcnemar" not in service
    assert service["binding"]["attempt"] == 1 and service["binding"]["step0_attempt"] == 1
    assert service["binding"]["final_run"] == "a1s3" and service["final_step"] == 3
    assert service["final_mean_reward"] == 0.7 and service["step0_mean_reward"] == 0.2
    assert "attempt 1's own Step 0" in service["note"] and "(2) reached no trained step" in service["note"]


@pytest.mark.parametrize("change,message", [
    (lambda p, c: (retry_without_steps(p, c), p.update(runs=p["runs"][:1])), "lack Step 0 or a trained step"),
    (lambda p, c: (retry_without_steps(p, c), p["runs"].pop()), "not the last validation step"),
    (lambda p, c: (retry_without_steps(p, c), p["runs"].append({**p["runs"][2], "run_id": "dup"})),
     "repeated eval runs in attempt 1"),
    (lambda p, c: (retry_without_steps(p, c), c["reward_events"].append(
        {"step": 4, "full_valid_mean_reward": 0.5, "attempt": 1})), "not the last validation step")])
def test_the_fallback_fails_closed(tmp_path, monkeypatch, change, message):
    with pytest.raises(SystemExit, match=message):
        card(tmp_path, monkeypatch, "cancelled", None, change=change)


def test_a_job_with_a_model_never_falls_back(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="lack Step 0 or a trained step"):
        card(tmp_path, monkeypatch, "succeeded", "m-ft", change=retry_without_steps)


def test_repeated_step_names_are_refused(tmp_path, monkeypatch):
    with pytest.raises(SystemExit):
        card(tmp_path, monkeypatch, "succeeded", "m-ft", ambiguous=["Step 3"])


def failed_final(p, c):
    p["steps"]["Step 3"].update(status="failed", result_counts={"errored": 2},
                                items=[{"task_id": i, "score": None, "status": "error"} for i in IDS])


def stale_attempt(p, c):
    p["attempt"], p["steps"]["Step 3"]["attempt"] = 1, 1


@pytest.mark.parametrize("change,message", [
    (failed_final, "status is failed"),
    (lambda p, c: p.update(job="ftjob-other"), "job differs"),
    (lambda p, c: p.update(eval="eval-other"), "eval differs"),
    (lambda p, c: c["job"].update(id="ftjob-other"), "not the submitted"),
    (stale_attempt, "bound to attempt 1 but the job has 2"),
    (lambda p, c: c["reward_events"].append({"step": 5, "full_valid_mean_reward": 0.5, "attempt": 2}),
     "not the last validation step"),
    (lambda p, c: p["steps"]["Step 0"]["items"].pop(), "exactly once"),
])
def test_inconsistent_service_evidence_fails_closed(tmp_path, monkeypatch, change, message):
    with pytest.raises(SystemExit, match=message):
        card(tmp_path, monkeypatch, "succeeded", "m-ft-2", change=change)


def test_partial_or_foreign_tuned_score_is_refused(tmp_path, monkeypatch):
    (tmp_path / "test-tuned-main1.json").write_text(json.dumps({"complete": False}), encoding="utf-8")
    with pytest.raises(SystemExit, match="partial"):
        card(tmp_path, monkeypatch, "succeeded", "m-ft")
    (tmp_path / "test-tuned-main1.json").write_text(json.dumps(
        {"deployment": "d", "model": "other-model", "summary": {}, "rows": []}), encoding="utf-8")
    (tmp_path / "main1").rename(tmp_path / "first")
    with pytest.raises(SystemExit, match="not the job's model"):
        card(tmp_path, monkeypatch, "succeeded", "m-ft")


def test_score_sends_nothing_past_its_deadline(tmp_path, monkeypatch):
    from fsi_ft import clients, config
    sent = []
    monkeypatch.setattr(score_r2, "EVIDENCE", tmp_path)
    monkeypatch.setattr(score_r2, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(score_r2, "frozen_test", lambda: ([{"id": i, "messages": [{"role": "user", "content": i}],
                                                            "codebase": "c", "n_bugs": 2} for i in IDS], {}))
    monkeypatch.setattr(config.Settings, "load", staticmethod(lambda: Namespace(tenant_id="t", openai_endpoint="e")))
    monkeypatch.setattr(clients, "make_client", lambda *a, **k: Namespace(close=lambda: None))
    monkeypatch.setattr(clients, "chat", lambda *a, **k: sent.append(a) or None)
    args = Namespace(deployment="d", model="m", key="tuned-main1", max_tokens=10, workers=1, reasoning_effort=None,
                     deadline=score_r2.time.time() + score_r2.WORST_REQUEST_SECONDS - 5)
    assert score_r2.score(args) == {"complete": False, "scored": 0, "not_scored": 2}
    receipt = json.loads((tmp_path / "test-tuned-main1.json").read_text(encoding="utf-8"))
    assert not sent and receipt["complete"] is False and receipt["not_scored"] == IDS


def test_watch_hands_off_while_reads_fail(tmp_path, monkeypatch):
    from fsi_ft import jobs
    clock = [0.0]
    (tmp_path / "training-submit.json").write_text(json.dumps({"response": {"id": "ftjob-1"}}), encoding="utf-8")
    monkeypatch.setattr(run_r2, "clients", lambda settings: contextlib.nullcontext(None))
    monkeypatch.setattr(jobs, "get_job", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("401")))
    monkeypatch.setattr(run_r2.time, "time", lambda: clock[0])
    monkeypatch.setattr(run_r2.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    value = run_r2.watch(None, tmp_path, False, 100, 60, handoff_minutes=1)
    assert value["handoff"] and value["status"] is None and "401" in value["last_error"]
    assert (tmp_path / "watch-handoff.json").exists() and not (tmp_path / "cancel.json").exists()


def test_replay_refetches_answers_saved_from_another_run(tmp_path, monkeypatch):
    evidence, bundle = tmp_path / "evidence", tmp_path / "replay"
    (evidence / "main1").mkdir(parents=True)
    (bundle / "main1").mkdir(parents=True)
    rows = b'{"id": "t1"}\n'
    (bundle / "main1" / "test.jsonl").write_bytes(rows)
    (evidence / "main1" / "preparation.json").write_text(json.dumps(
        {"validation_source": "test.jsonl", "pack_files": {"test.jsonl": replay_bundle.sha256(rows)}}), encoding="utf-8")
    (evidence / "main1" / "per-task.json").write_text(json.dumps({"job": "j", "eval": "e", "steps": {
        "Step 20": {"run_id": "retry-20", "items": [{"task_id": "t1", "score": 0.0}]}}}), encoding="utf-8")
    monkeypatch.setattr(replay_bundle, "EVIDENCE", evidence)
    monkeypatch.setattr(replay_bundle, "REPLAY", bundle)
    monkeypatch.setattr(replay_bundle, "reports", lambda run: [{"label": "2731c3f", "steps": ["Step 20"],
                                                                "script": "regrade_steps.py", "args": [], "report": "r"}])

    def row(run_id, answer):
        return {"task_id": "t1", "eval_id": "e", "run_id": run_id, "service_score": 0.0, "sample_output": answer,
                "answer_sha256": "not checked here"}
    monkeypatch.setattr(replay_bundle, "load_outputs", lambda folder, name: [json.loads(x) for x in (
        Path(folder) / replay_bundle.step_file(name)).read_text(encoding="utf-8").splitlines()])
    old = bundle / "main1" / "step20-outputs.jsonl"
    old.write_text(json.dumps(row("attempt1-20", "old answer")) + "\n", encoding="utf-8")
    fetched = []
    monkeypatch.setattr(replay_bundle, "fetch_outputs", lambda client, eval_id, run_id: fetched.append(run_id) or [
        row(run_id, "new answer")])
    monkeypatch.setattr(replay_bundle, "save_outputs", lambda run, name, rows: (bundle / run / replay_bundle.step_file(
        name)).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8"))
    entry, _ = replay_bundle.build("main1", {"client": object()})
    out = entry["outputs"]["step20-outputs.jsonl"]
    assert fetched == ["retry-20"] and out["run_id"] == "retry-20" and out["matches_per_task_json"]
    assert json.loads(old.read_text(encoding="utf-8"))["sample_output"] == "new answer"
    kept = bundle / "main1" / "step20-outputs.attempt1-20.jsonl"
    assert json.loads(kept.read_text(encoding="utf-8"))["sample_output"] == "old answer"


def test_tick_starts_successors_and_cleans_up(tmp_path, monkeypatch):
    evidence, local = tmp_path / "evidence", tmp_path / "local"
    (evidence / "main1").mkdir(parents=True)
    (evidence / "main1" / "deployment-create.json").write_text(json.dumps(
        {"at": "2026-12-14T10:00:00+00:00", "name": "dep", "delete_by": "2026-12-14T18:00:00+00:00"}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "EVIDENCE", evidence)
    monkeypatch.setattr(chain_r2, "LOCAL", local)
    states = {"J1": {"status": "completed", "rc": 3}, "J2": {"status": "completed", "rc": 4}}
    monkeypatch.setattr(chain_r2, "job", lambda i: states.get(i, {"status": "running"}))
    calls, started = [], []
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(a) or 0)
    monkeypatch.setattr(chain_r2, "start_job", lambda name, command: started.append(command) or "J" + str(10 + len(started)))
    chain_r2.tick(Namespace(run="main1", deadline="2026-12-15T08:51:05Z", watch="J1", finish="J2", stall_at=None,
                            steps_expected=21, cap_hours=52))
    assert any("delete" in a for a in calls)  # the finish job ended with the deployment still recorded
    assert len(started) == 1 and "--deadline 2026-12-15T08:51:05Z" in started[0]
    state = json.loads((local / "main1" / "chain.json").read_text(encoding="utf-8"))
    assert state["watch"] == "J11" and state["finish"] == "pending"  # no finish job waits beside the watcher
    states["J11"] = {"status": "completed", "rc": 0, "seconds": 9000}
    chain_r2.tick(Namespace(run="main1", deadline="2026-12-15T08:51:05Z", watch="J1", finish="J2", stall_at=None,
                            steps_expected=21, cap_hours=52))
    assert "--after J11" in started[1]
    state = json.loads((local / "main1" / "chain.json").read_text(encoding="utf-8"))
    assert state["watch"] == "J11" and state["finish"] == "J12"


def test_start_job_reads_the_new_id_and_refuses_a_failed_call(monkeypatch):
    ok = Namespace(returncode=0, stdout='{\n "job_id": "J2001",\n "task": "T79"\n}', stderr="")
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: ok)
    assert chain_r2.start_job("n", "c") == "J2001"
    capped = Namespace(returncode=1, stdout="", stderr="Not done: 6 jobs are already running in this repo (J1148)")
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: capped)
    with pytest.raises(RuntimeError, match="already running"):
        chain_r2.start_job("n", "c")


@pytest.mark.parametrize("watcher,last,starts", [
    ({"status": "timed_out", "rc": None, "seconds": 86400}, "running", True),   # runner limit, job still running
    ({"status": "completed", "rc": 1, "seconds": 86000}, "succeeded", False),  # job ended; a later step failed
    ({"status": "completed", "rc": 1, "seconds": 30}, "running", False),       # crashed at once: no restart loop
    ({"status": "completed", "rc": 0, "seconds": 9000}, "succeeded", False)])
def test_tick_continues_the_guard_only_when_it_was_lost(tmp_path, monkeypatch, watcher, last, starts):
    evidence = tmp_path / "evidence"
    (evidence / "main1").mkdir(parents=True)
    (evidence / "main1" / "watch.json").write_text(json.dumps({"status": last}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "EVIDENCE", evidence)
    monkeypatch.setattr(chain_r2, "LOCAL", tmp_path / "local")
    monkeypatch.setattr(chain_r2, "job", lambda i: watcher if i == "J1" else {"status": "running"})
    started = []
    monkeypatch.setattr(chain_r2, "start_job", lambda name, command: started.append(command) or "J9")
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: None)
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 0)  # no live pace poll from a test
    chain_r2.tick(Namespace(run="main1", deadline="2026-12-15T08:51:05Z", watch="J1", finish="J2", stall_at=None,
                            steps_expected=21, cap_hours=52))
    assert bool(started) == starts


def test_tick_deletes_after_a_put_without_its_receipt(tmp_path, monkeypatch):
    # The finish job ended after the PUT but before deployment-create.json (F611 hold).
    evidence = tmp_path / "evidence"
    (evidence / "main1").mkdir(parents=True)
    (evidence / "main1" / "deployment-intent.json").write_text(json.dumps(
        {"at": "2026-12-14T10:00:00+00:00", "name": "dep", "delete_by": "2026-12-14T18:00:00+00:00"}), encoding="utf-8")
    (evidence / "main1" / "deployment-delete.json").write_text(json.dumps(
        {"at": "2026-12-13T10:00:00+00:00", "status": "deleted"}), encoding="utf-8")  # an older deletion
    monkeypatch.setattr(chain_r2, "EVIDENCE", evidence)
    monkeypatch.setattr(chain_r2, "LOCAL", tmp_path / "local")
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "completed", "rc": 1, "seconds": 60})
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: ACK)
    calls = []
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(a) or 0)
    chain_r2.tick(Namespace(run="main1", deadline="2026-12-15T08:51:05Z", watch="J1", finish="J2", stall_at=None,
                            steps_expected=21, cap_hours=52))
    assert any("delete" in a for a in calls)


@pytest.mark.parametrize("torn", ["deployment-create.json", "deployment-delete.json"])
def test_tick_cleans_up_from_the_intent_when_a_later_receipt_is_torn(tmp_path, monkeypatch, torn):
    evidence = tmp_path / "evidence"
    (evidence / "main1").mkdir(parents=True)
    (evidence / "main1" / "deployment-intent.json").write_text(json.dumps(
        {"at": "2026-12-14T10:00:00+00:00", "name": "dep", "delete_by": "2026-12-14T18:00:00+00:00"}), encoding="utf-8")
    (evidence / "main1" / torn).write_text("{", encoding="utf-8")  # stopped mid-write (F611 hold)
    monkeypatch.setattr(chain_r2, "EVIDENCE", evidence)
    monkeypatch.setattr(chain_r2, "LOCAL", tmp_path / "local")
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "completed", "rc": 1, "seconds": 60})
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: ACK)
    calls = []
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(a) or 0)
    chain_r2.tick(Namespace(run="main1", deadline="2026-12-15T08:51:05Z", watch="J1", finish="J2", stall_at=None,
                            steps_expected=21, cap_hours=52))
    assert sum("delete" in a for a in calls) == 1


def test_finish_receipts_are_written_atomically(tmp_path):
    import finish_r2
    finish_r2.save(tmp_path / "deployment-create.json", {"at": "x"})
    assert json.loads((tmp_path / "deployment-create.json").read_text(encoding="utf-8")) == {"at": "x"}
    assert not list(tmp_path.glob("*.part"))


CUTOFF = "2026-12-14T06:00:00Z"
C = 1797228000  # CUTOFF as epoch seconds


@pytest.mark.parametrize("attempt,steps_at,observed_at,pace_rc,outcome", [
    (2, [], C + 600, 0, "stalled"),
    (2, [C - 300], C + 600, 0, "keep main1"),
    (2, [C + 300], C + 600, 0, "stalled"),     # a step after the cutoff does not count (F616)
    (2, [], C - 600, 0, None),                 # observed before the cutoff: no decision yet
    (1, [C - 300], C + 600, 0, "stalled"),     # attempt 1's steps do not count for the retry
    (2, [], C + 600, 2, None)])                # failed read: no decision (F615)
def test_tick_o32_stall_check(tmp_path, monkeypatch, attempt, steps_at, observed_at, pace_rc, outcome):
    from datetime import UTC, datetime
    assert datetime.fromisoformat(CUTOFF.replace("Z", "+00:00")).timestamp() == C
    evidence, local = tmp_path / "evidence", tmp_path / "local"
    (evidence / "main1").mkdir(parents=True)
    (local / "main1").mkdir(parents=True)
    (local / "main1" / "progress.json").write_text(json.dumps(
        {"at": datetime.fromtimestamp(observed_at, UTC).isoformat(), "status": "running", "attempt": attempt,
         "steps_seen": list(range(len(steps_at))), "steps_at": steps_at}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "EVIDENCE", evidence)
    monkeypatch.setattr(chain_r2, "LOCAL", local)
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "running"})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: pace_rc)
    calls = []
    monkeypatch.setattr(chain_r2, "bus", lambda tool, arguments: calls.append(tool) or ACK)
    args = Namespace(run="main1", deadline="2026-12-15T08:51:05Z", watch="J1", finish="J2", stall_at=CUTOFF,
                     steps_expected=21, cap_hours=52)
    chain_r2.tick(args)
    check = evidence / "main1" / "o32-check.json"
    if outcome is None:
        assert not check.exists() and not calls
    else:
        assert outcome in json.loads(check.read_text(encoding="utf-8"))["outcome"]
        assert calls == (["post_notice", "update_task"] if outcome == "stalled" else ["post_notice"])
        chain_r2.tick(args)  # once only
        assert len(calls) == (2 if outcome == "stalled" else 1)


def test_progress_once_returns_on_a_failed_read(monkeypatch, tmp_path):
    import progress_r2
    from fsi_ft import config, jobs
    folder = tmp_path / "main1"
    folder.mkdir()
    (folder / "training-submit.json").write_text(json.dumps({"response": {"id": "ftjob-1"}}), encoding="utf-8")
    monkeypatch.setattr(progress_r2, "EVIDENCE", tmp_path)
    monkeypatch.setattr(progress_r2, "LOCAL", tmp_path / "local")
    monkeypatch.setattr(config.Settings, "load", staticmethod(lambda: None))
    monkeypatch.setattr(run_r2, "clients", lambda settings: contextlib.nullcontext(None))
    monkeypatch.setattr(jobs, "get_job", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("401")))
    monkeypatch.setattr(progress_r2.time, "sleep", lambda s: (_ for _ in ()).throw(AssertionError("slept")))
    monkeypatch.setattr(sys, "argv", ["progress_r2.py", "--run", "main1", "--steps-expected", "21",
                                      "--cap-hours", "52", "--once"])
    with pytest.raises(SystemExit) as stop:
        progress_r2.main()
    assert stop.value.code == 2


def test_tick_finish_waits_for_a_watcher_started_this_tick(tmp_path, monkeypatch):
    monkeypatch.setattr(chain_r2, "EVIDENCE", tmp_path / "evidence")
    monkeypatch.setattr(chain_r2, "LOCAL", tmp_path / "local")
    # The new watcher's job.json is not visible yet (F612).
    states = {"J1": {"status": "completed", "rc": 3}}
    monkeypatch.setattr(chain_r2, "job", lambda i: states.get(i, {}))
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 0)
    started = []
    monkeypatch.setattr(chain_r2, "start_job", lambda name, command: started.append(command) or "J" + str(10 + len(started)))
    args = Namespace(run="main1", deadline="2026-12-15T08:51:05Z", watch="J1", finish="J2", stall_at=None,
                     steps_expected=21, cap_hours=52)
    chain_r2.tick(args)
    assert len(started) == 1  # the finish job waits for the new watcher anyway
    states["J11"] = {"status": "running"}
    chain_r2.tick(args)
    assert len(started) == 1
    states["J11"] = {"status": "completed", "rc": 0, "seconds": 9000}
    chain_r2.tick(args)
    assert started[1] == chain_r2.finish_command("main1", "J11")


@pytest.mark.parametrize("status,expected", [("cancelled", ["score_r2.py report"]), ("failed", ["score_r2.py report"])])
def test_finish_without_a_model_writes_the_descriptive_report(tmp_path, monkeypatch, status, expected):
    (tmp_path / "main1").mkdir()
    (tmp_path / "main1" / "collect.json").write_text(json.dumps({"job": {"status": status}}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "EVIDENCE", tmp_path)
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "completed", "rc": 0})
    calls = []
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(Path(a[0]).name + " " + a[1]) or 0)
    assert chain_r2.finish(Namespace(run="main1", after="J1", owner_hours=8)) == 0
    assert calls == expected  # no deploy (F613)


def test_finish_reports_a_failed_replay(tmp_path, monkeypatch):
    (tmp_path / "main1").mkdir()
    (tmp_path / "main1" / "collect.json").write_text(json.dumps({"job": {"status": "succeeded"}}), encoding="utf-8")
    (tmp_path / "main1" / "deployment-create.json").write_text(json.dumps(
        {"delete_by": "2099-01-01T00:00:00+00:00"}), encoding="utf-8")
    monkeypatch.setattr(chain_r2, "EVIDENCE", tmp_path)
    monkeypatch.setattr(chain_r2, "job", lambda i: {"status": "completed", "rc": 0})
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: 2 if a[0].endswith("replay_bundle.py") else 0)
    assert chain_r2.finish(Namespace(run="main1", after="J1", owner_hours=8)) == 2  # F618


