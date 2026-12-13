"""Durable queue tests use temporary receipts and mocked validation only."""
from copy import deepcopy
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from labs.round2 import pilot_validation as q
from labs.round2.tests.test_run import world


@pytest.fixture
def queue(world, monkeypatch):
    ticks, calls, selections = [datetime(2026, 12, 11, 18, tzinfo=UTC).timestamp()], [], []
    monkeypatch.setattr(q, "enabled", lambda: None)
    monkeypatch.setattr(q.serving.time, "time", lambda: ticks[0])
    recipe_sha = q.hash_file(q.run.PUBLIC / "recipe.json")
    for cid, item in q._declared().items():
        folder = q.run.PUBLIC / "training" / cid
        admission = {"candidate_id": cid, "pack": item["pack"], "recipe_sha256": recipe_sha,
            "account_sha256": q.account_hash(world.settings),
            "hyperparameters": {"n_epochs": item["epochs"], "learning_rate_multiplier": .3},
            "training_file": f"train-{item['pack']}", "validation_file": f"val-{item['pack']}",
            "response": {"id": f"job-{cid}", "model": "gpt-oss-20b-11"}}
        status = {"id": f"job-{cid}", "status": "succeeded", "model": "gpt-oss-20b-11",
            "fine_tuned_model": f"model-{cid}", "training_file": admission["training_file"],
            "validation_file": admission["validation_file"]}
        q.save(folder / "submit.json", admission)
        q.save(folder / "status.json", status)
    guard = {"at": datetime.fromtimestamp(ticks[0], UTC).isoformat(), "status": "running",
        "ready_for_admission": True, "recipe_sha256": recipe_sha,
        "account_sha256": q.account_hash(world.settings), "source_sha256": q.serving.SOURCE_SHA256,
        "deadline_epoch": ticks[0] + 24 * 3600}
    q.save(q.run.LOCAL / "serving/guard.json", guard)

    def receipt(pack, epochs):
        cid = q.run.candidate_id(pack, epochs)
        source = q.serving.artifact(world.settings, pack, epochs)
        configurations = {}
        for effort in ("medium", "high"):
            path = q.run.PUBLIC / pack / "validation" / f"{cid}-{effort}-8192.json"
            q.save(path, {"fixture": True, "pack": pack, "epochs": epochs, "effort": effort})
            configurations[effort] = {"path": path.relative_to(world.root).as_posix(), "sha256": q.hash_file(path)}
        value = {"source": source, "status": "complete", "cleanup_status": "deleted", "configurations": configurations}
        q.save(q.run.PUBLIC / "serving" / cid / "validation.json", value)
        return value

    def validate(settings, pack, epochs):
        assert settings is world.settings
        cid = q.run.candidate_id(pack, epochs)
        journal = q.run.read(q.run.LOCAL / "pilot-validation/state.json")
        assert journal["candidates"][cid]["status"] == "validation_running"
        assert journal["candidates"][cid]["attempt_started_at"]
        calls.append(cid)
        return receipt(pack, epochs)

    def selection(*, root):
        assert root == world.root
        selections.append(True)
        state = q.run.read(q.run.LOCAL / "pilot-validation/state.json")
        assert all(item["status"] in {"complete", "training_failed"} for item in state["candidates"].values())
        value = {"status": "selected" if calls else "no_eligible_candidate", "selection_sha256": "fixture-selection"}
        q.save(q.run.PUBLIC / "selection.json", value)
        return value

    monkeypatch.setattr(q.serving, "validate_candidate", validate)
    monkeypatch.setattr(q.select, "write", selection)
    return SimpleNamespace(**vars(world), ticks=ticks, calls=calls, selections=selections, guard=guard,
                           receipt=receipt, validate=validate)


def poll(queue, **kwargs):
    return q.run_queue(queue.settings, once=True, clock=lambda: queue.ticks[0], **kwargs)


def training(cid, status):
    path = q.run.PUBLIC / "training" / cid / "status.json"
    value = q.run.read(path)
    value["status"] = status
    q.save(path, value)


def test_six_successes_validate_sequentially_then_write_selection_only(queue):
    result = poll(queue)
    assert result["status"] == "selected"
    assert queue.calls == list(q._declared()) and len(queue.selections) == 1
    assert all(item["status"] == "complete" for item in result["candidates"].values())
    assert not queue.service.uploads and not queue.service.submissions
    assert poll(queue) == result
    assert queue.calls == list(q._declared()) and len(queue.selections) == 1


def test_pilots_are_validated_as_they_finish_without_waiting_for_earlier_epochs(queue):
    for cid in q._declared():
        training(cid, "running")
    training("b-code-e2-lr03", "succeeded")
    assert poll(queue)["status"] == "waiting"
    assert queue.calls == ["b-code-e2-lr03"]
    training("a-extract-e1-lr03", "succeeded")
    assert poll(queue)["status"] == "waiting"
    assert queue.calls == ["b-code-e2-lr03", "a-extract-e1-lr03"]
    for cid in q._declared():
        training(cid, "succeeded")
    assert poll(queue)["status"] == "selected"
    assert len(queue.calls) == len(set(queue.calls)) == 6


def test_incomplete_training_receipts_remain_waiting(queue):
    (q.run.PUBLIC / "training/a-extract-e1-lr03/submit.json").unlink()
    (q.run.PUBLIC / "training/b-code-e1-lr03/status.json").unlink()
    result = poll(queue)
    assert result["status"] == "waiting" and len(queue.calls) == 4
    assert result["candidates"]["a-extract-e1-lr03"]["reason"] == "submission_receipt_missing"
    assert result["candidates"]["b-code-e1-lr03"]["reason"] == "training_status_missing"
    assert not queue.selections


def test_failed_training_is_retained_without_validation(queue):
    training("a-extract-e1-lr03", "failed")
    result = poll(queue)
    assert result["status"] == "selected" and len(queue.calls) == 5
    assert result["candidates"]["a-extract-e1-lr03"]["training_status"] == "failed"


@pytest.mark.parametrize("status", ["cancelled", "canceled"])
def test_service_cancellation_requires_disposition_and_is_not_validated(queue, status):
    training("a-extract-e1-lr03", status)
    result = poll(queue)
    assert result["status"] == "needs_reconciliation" and len(queue.calls) == 5
    assert "a-extract-e1-lr03" not in queue.calls and not queue.selections


@pytest.mark.parametrize("status", ["succeeded", "failed"])
def test_operational_cancellation_marker_blocks_validation_even_in_success_race(queue, status):
    cid = "a-extract-e1-lr03"
    training(cid, status)
    q.save(q.run.PUBLIC / "training" / cid / "operational-cancellation.json",
           {"kind": "training_deadline", "candidate_id": cid, "status": "dispatch_may_have_been_sent"})
    result = poll(queue)
    assert result["status"] == "needs_reconciliation" and len(queue.calls) == 5
    assert cid not in queue.calls and not queue.selections


@pytest.mark.parametrize("change", ["id", "model", "admission_alias"])
def test_mismatched_training_is_terminal_for_queue_but_other_pilots_continue(queue, change):
    path = q.run.PUBLIC / "training/a-extract-e1-lr03/status.json"
    value = q.run.read(path)
    if change == "admission_alias":
        path = path.with_name("submit.json")
        value = q.run.read(path)
        value["response"]["model"] = "gpt-oss-20b"
    else:
        value[change] = "another-job" if change == "id" else "gpt-oss-120b"
    q.save(path, value)
    result = poll(queue)
    assert result["status"] == "needs_reconciliation" and len(queue.calls) == 5
    assert not queue.selections
    poll(queue)
    assert len(queue.calls) == 5


@pytest.mark.parametrize("missing", [True, False])
def test_missing_or_unready_serving_guard_prevents_any_validation(queue, missing):
    path = q.run.LOCAL / "serving/guard.json"
    if missing:
        path.unlink()
    else:
        guard = deepcopy(queue.guard)
        guard["ready_for_admission"] = False
        q.save(path, guard)
    result = poll(queue)
    assert result["status"] == "waiting" and not queue.calls and not queue.selections
    assert all(item["status"] == "waiting_for_guard" for item in result["candidates"].values())
    q.save(path, queue.guard)
    assert poll(queue)["status"] == "selected"


def test_live_candidate_worker_is_skipped_then_reconciled_after_release(queue):
    with q.run.lock("validation-worker-a-extract-e1-lr03"):
        result = poll(queue)
    assert result["status"] == "waiting" and len(queue.calls) == 5
    assert result["candidates"]["a-extract-e1-lr03"]["status"] == "worker_busy"
    assert poll(queue)["status"] == "selected"
    assert queue.calls[-1] == "a-extract-e1-lr03" and len(queue.calls) == 6


def test_second_live_queue_cannot_mutate_receipts(queue):
    with q.run.lock("pilot-validation-queue"):
        result = poll(queue)
    assert result == {"status": "busy", "reason": "another_live_pilot_validation_queue"}
    assert not (q.run.LOCAL / "pilot-validation/state.json").exists()
    assert not queue.calls


@pytest.mark.parametrize("mode", ["raises", "incomplete"])
def test_uncertain_or_failed_validation_is_never_replayed(queue, monkeypatch, mode):
    def validate(settings, pack, epochs):
        if pack == "a-extract" and epochs == 1:
            queue.calls.append(q.run.candidate_id(pack, epochs))
            if mode == "raises":
                raise ConnectionError("invented uncertain operation")
            return {"status": "needs_reconciliation"}
        return queue.validate(settings, pack, epochs)
    monkeypatch.setattr(q.serving, "validate_candidate", validate)
    result = poll(queue)
    assert result["status"] == "needs_reconciliation" and len(queue.calls) == 6
    assert result["candidates"]["a-extract-e1-lr03"]["status"] == "needs_reconciliation"
    assert not queue.selections
    poll(queue)
    assert len(queue.calls) == 6


def test_interrupted_attempt_marker_is_not_replayed(queue):
    guard = q.run.LOCAL / "serving/guard.json"
    guard.unlink()
    state = poll(queue)
    item = state["candidates"]["a-extract-e1-lr03"]
    item.update(status="validation_running", attempt_started_at="fixture-interrupted-attempt")
    q.save(q.run.LOCAL / "pilot-validation/state.json", state)
    q.save(guard, queue.guard)
    result = poll(queue)
    assert result["status"] == "needs_reconciliation" and len(queue.calls) == 5
    assert "a-extract-e1-lr03" not in queue.calls


def test_preexisting_incomplete_serving_intent_is_not_recreated(queue):
    q.save(q.run.PUBLIC / "serving/a-extract-e1-lr03/intent.json", {"fixture": True})
    result = poll(queue)
    assert result["status"] == "needs_reconciliation"
    assert "a-extract-e1-lr03" not in queue.calls and len(queue.calls) == 5


def test_existing_complete_validation_is_reconciled_without_invocation(queue):
    queue.receipt("a-extract", 1)
    result = poll(queue)
    assert result["status"] == "selected" and len(queue.calls) == 5
    assert "a-extract-e1-lr03" not in queue.calls


def test_missing_adopted_completion_cannot_authorize_another_validation(queue):
    queue.receipt("a-extract", 1)
    training("b-code-e3-lr03", "running")
    assert poll(queue)["status"] == "waiting"
    (q.run.PUBLIC / "serving/a-extract-e1-lr03/validation.json").unlink()
    training("b-code-e3-lr03", "succeeded")
    result = poll(queue)
    assert result["status"] == "needs_reconciliation"
    assert "a-extract-e1-lr03" not in queue.calls and not queue.selections


def test_changed_completed_capture_stops_selection_without_replay(queue):
    training("b-code-e3-lr03", "running")
    assert poll(queue)["status"] == "waiting"
    path = q.run.PUBLIC / "a-extract/validation/a-extract-e1-lr03-medium-8192.json"
    q.save(path, {"fixture": "changed"})
    training("b-code-e3-lr03", "succeeded")
    result = poll(queue)
    assert result["status"] == "needs_reconciliation" and not queue.selections
    assert queue.calls.count("a-extract-e1-lr03") == 1


def test_original_deadline_survives_restart_and_stops_new_admission(queue):
    for cid in q._declared():
        training(cid, "running")
    first = poll(queue, hours=3)
    queue.ticks[0] += 3500
    result = poll(queue, hours=24)
    assert result["status"] == "deadline_reached"
    assert result["deadline_epoch"] == first["deadline_epoch"]
    assert not queue.calls and not queue.selections
    for cid in q._declared():
        training(cid, "succeeded")
    assert poll(queue, hours=24)["status"] == "deadline_reached" and not queue.calls


@pytest.mark.parametrize("hours", [58, 72])
def test_longer_declared_queue_window_remains_fixed_on_restart(queue, hours):
    for cid in q._declared():
        training(cid, "running")
    first = poll(queue, hours=hours)
    assert first["deadline_epoch"] - first["started_epoch"] == hours * 3600
    again = poll(queue, hours=12)
    assert again["deadline_epoch"] == first["deadline_epoch"] and not queue.calls


@pytest.mark.parametrize("hours", [72.001, float("inf"), float("nan"), True])
def test_queue_rejects_invalid_or_longer_than_72_hour_window(queue, hours):
    with pytest.raises(ValueError, match="at most 72 hours"):
        poll(queue, hours=hours)
    assert not queue.calls and not (q.run.LOCAL / "pilot-validation/state.json").exists()


def test_waits_are_short_and_process_pause_does_not_extend_deadline(queue):
    for cid in q._declared():
        training(cid, "running")
    sleeps = []
    def sleep(seconds):
        sleeps.append(seconds)
        queue.ticks[0] += 12 * 3600
    result = q.run_queue(queue.settings, hours=3, poll_seconds=60,
                         clock=lambda: queue.ticks[0], sleeper=sleep)
    assert result["status"] == "deadline_reached" and sleeps == [60]
    assert not queue.calls


def test_selection_failure_does_not_replay_completed_validation(queue, monkeypatch):
    def fail(**kwargs):
        raise ValueError("invented invalid capture")
    monkeypatch.setattr(q.select, "write", fail)
    result = poll(queue)
    assert result["status"] == "needs_reconciliation" and result["reason"] == "selection_failed"
    assert len(queue.calls) == 6
    poll(queue)
    assert len(queue.calls) == 6


def test_enabled_is_checked_before_work(queue, monkeypatch):
    def disabled():
        raise RuntimeError("disabled fixture")
    monkeypatch.setattr(q, "enabled", disabled)
    with pytest.raises(RuntimeError, match="disabled fixture"):
        poll(queue)
    assert not queue.calls and not (q.run.LOCAL / "pilot-validation/state.json").exists()
