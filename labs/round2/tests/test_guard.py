"""Watchdog tests use only local receipts, mocked service calls and fake time."""
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from fsi_ft.config import Settings
from labs.round2 import guard, training_deadline


def cfg():
    return Settings(project_endpoint="https://guard-project.invalid/api/projects/guard-project",
        openai_endpoint="https://guard-account.invalid", subscription_id="guard-subscription-id",
        tenant_id="guard-tenant-id", resource_group="guard-resource-group",
        account_name="guard-account-name", project_name="guard-project-name", location="guard-region")


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    write(tmp_path / "evidence/round2/recipe.json", {"task": "T78", "model": "gpt-oss-20b",
        "learning_rate_multiplier": .3, "inputs": {"a-extract": {"estimated_tokens_per_epoch": 4_459_426}}})
    monkeypatch.setattr(guard, "enabled", lambda: None)
    return tmp_path


def admission(root, *, public=True, journal=None, account=None):
    cid = "a-extract-e1-lr03"
    intent = {"candidate_id": cid, "account_sha256": account or guard.account_hash(cfg()),
              "pack": "a-extract", "hyperparameters": {"n_epochs": 1, "learning_rate_multiplier": .3},
              "recipe_sha256": guard.recipe_hash(root), "training_file": "file-training",
              "validation_file": "file-validation"}
    response = {"id": "ftjob-test", "training_file": "file-training", "validation_file": "file-validation",
                "created_at": 1000, "status": "running"}
    folder = root / "evidence/round2/training" / cid
    write(folder / "intent.json", intent)
    if public:
        write(folder / "submit.json", {**intent, "response": response})
    if journal:
        write(root / "outputs/round2/training" / cid / "job.json", {"status": journal,
            "contract": {"training_file": intent["training_file"], "validation_file": intent["validation_file"],
                         "endpoint_sha256": hashlib.sha256(cfg().openai_endpoint.encode()).hexdigest()},
            **({"response": response} if journal == "recorded" else {})})
    return intent, response


def test_discovery_requires_exact_account_and_file_ids(sandbox):
    _, response = admission(sandbox)
    found, alerts = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)
    assert alerts == [] and list(found) == ["ftjob-test"]
    assert found["ftjob-test"]["cancel_at_epoch"] == response["created_at"] + 29 * 3600
    admission(sandbox, account="foreign")
    found, alerts = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)
    assert not found and alerts[0]["error"]["type"] == "ValueError"


def test_recorded_local_post_protects_job_when_public_callback_failed(sandbox):
    admission(sandbox, public=False, journal="recorded")
    found, alerts = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)
    assert alerts == [] and list(found) == ["ftjob-test"]


def test_pending_unknown_post_only_alerts(sandbox):
    admission(sandbox, public=False, journal="pending")
    found, alerts = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)
    assert found == {} and alerts[0]["error"]["type"] == "UnknownTrainingPostOutcome"


def test_matching_public_and_local_admissions_do_not_duplicate(sandbox):
    admission(sandbox, journal="recorded")
    found, alerts = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)
    assert len(found) == 1 and alerts == []


def test_cancel_only_at_frozen_size_deadline_and_after_exact_get(sandbox, monkeypatch):
    _, response = admission(sandbox)
    identity = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)[0]["ftjob-test"]
    monkeypatch.setattr(guard.jobs, "get_job", Mock(return_value=response))
    cancel = Mock(return_value={"id": "ftjob-test", "status": "cancelled"})
    monkeypatch.setattr(guard.jobs, "cancel_job", cancel)
    guard.check_job(cfg(), identity, object(), now=identity["cancel_at_epoch"] - 1, root=sandbox)
    cancel.assert_not_called()
    result = guard.check_job(cfg(), identity, object(), now=identity["cancel_at_epoch"], root=sandbox)
    cancel.assert_called_once()
    assert result["cancel_requested"] is True
    summary = guard.read(sandbox / "evidence/round2/guard-cancellations.json")
    assert summary["attempts"][0]["job_id"] == "ftjob-test"
    assert summary["attempts"][0]["kind"] == "training_deadline"
    marker = guard.read(sandbox / "evidence/round2/training/a-extract-e1-lr03/operational-cancellation.json")
    assert marker["status"] == "recorded" and marker["kind"] == "training_deadline"
    assert cfg().subscription_id not in json.dumps(summary)


@pytest.mark.parametrize("field,value", [("id", "ftjob-other"), ("training_file", "file-other"),
    ("validation_file", "file-other"), ("created_at", 999)])
def test_changed_live_identity_is_never_cancelled(sandbox, monkeypatch, field, value):
    _, response = admission(sandbox)
    identity = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)[0]["ftjob-test"]
    monkeypatch.setattr(guard.jobs, "get_job", Mock(return_value={**response, field: value}))
    cancel = Mock()
    monkeypatch.setattr(guard.jobs, "cancel_job", cancel)
    with pytest.raises(ValueError, match="pinned"):
        guard.check_job(cfg(), identity, object(), now=40000, root=sandbox)
    cancel.assert_not_called()


def test_terminal_job_is_not_cancelled(sandbox, monkeypatch):
    _, response = admission(sandbox)
    identity = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)[0]["ftjob-test"]
    monkeypatch.setattr(guard.jobs, "get_job", Mock(return_value={**response, "status": "succeeded"}))
    cancel = Mock()
    monkeypatch.setattr(guard.jobs, "cancel_job", cancel)
    guard.check_job(cfg(), identity, object(), now=40000, root=sandbox)
    cancel.assert_not_called()


def test_watch_survives_get_failures_and_recovers_without_resubmission(sandbox, monkeypatch):
    _, response = admission(sandbox)
    get = Mock(side_effect=[RuntimeError("private detail"), RuntimeError("second outage"), response])
    monkeypatch.setattr(guard.jobs, "get_job", get)
    cancel, submit = Mock(), Mock()
    monkeypatch.setattr(guard.jobs, "cancel_job", cancel)
    monkeypatch.setattr(guard.jobs, "submit_sft", submit)
    clock = [2000.]
    def sleep(seconds):
        clock[0] += seconds
    result = guard.watch(cfg(), guard.recipe_hash(sandbox), root=sandbox, client=object(),
        clock=lambda: clock[0], sleep=sleep, max_cycles=3)
    assert get.call_count == 3
    assert result["errors"] == [] and result["jobs"]["ftjob-test"]["status"] == "running"
    assert result["source_sha256"] == guard.SOURCE_SHA256
    assert result["status"] == "stopped" and result["ready_for_admission"] is False
    cancel.assert_not_called(); submit.assert_not_called()


def test_recipe_drift_disables_admission_but_keeps_known_job_guarded(sandbox, monkeypatch):
    _, response = admission(sandbox)
    get = Mock(return_value=response)
    monkeypatch.setattr(guard.jobs, "get_job", get)
    clock = [2000.]
    original = guard.recipe_hash(sandbox)
    def sleep(seconds):
        clock[0] += seconds
        write(sandbox / "evidence/round2/recipe.json", {"task": "changed"})
    result = guard.watch(cfg(), original, root=sandbox, client=object(), clock=lambda: clock[0],
                         sleep=sleep, max_cycles=2)
    assert get.call_count == 2 and result["known_job_ids"] == ["ftjob-test"]
    assert result["alerts"][0]["error"]["type"] == "RecipeChanged"
    assert result["recipe_sha256"] == original and result["ready_for_admission"] is False


def test_watch_expiry_and_bad_startup_hash_fail_closed(sandbox):
    with pytest.raises(ValueError, match="startup recipe"):
        guard.watch(cfg(), "wrong", root=sandbox, client=object())
    clock = [2000.]
    def sleep(seconds):
        clock[0] += seconds
    result = guard.watch(cfg(), guard.recipe_hash(sandbox), root=sandbox, client=object(),
                         timeout_hours=1 / 3600, poll_seconds=1, clock=lambda: clock[0], sleep=sleep)
    assert result["status"] == "expired" and result["ready_for_admission"] is False
    assert result["valid_until_epoch"] <= clock[0]


def test_second_guard_cannot_overwrite_live_heartbeat(sandbox):
    with guard.guard_lock(sandbox):
        with pytest.raises(OSError):
            guard.watch(cfg(), guard.recipe_hash(sandbox), root=sandbox, client=object(), max_cycles=1)
    assert not (sandbox / "outputs/round2/guard.json").exists()


def test_queued_job_is_not_cancelled_at_legacy_eight_hour_limit(sandbox, monkeypatch):
    _, response = admission(sandbox)
    identity = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)[0]["ftjob-test"]
    monkeypatch.setattr(guard.jobs, "get_job", Mock(return_value={**response, "status": "pending"}))
    cancel = Mock(); monkeypatch.setattr(guard.jobs, "cancel_job", cancel)
    guard.check_job(cfg(), identity, object(), now=response["created_at"] + 9 * 3600, root=sandbox)
    cancel.assert_not_called()


def test_uncertain_cancellation_is_journalled_before_send_and_not_repeated(sandbox, monkeypatch):
    _, response = admission(sandbox)
    identity = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)[0]["ftjob-test"]
    monkeypatch.setattr(guard.jobs, "get_job", Mock(return_value=response))
    marker = sandbox / "evidence/round2/training/a-extract-e1-lr03/operational-cancellation.json"
    def uncertain(*args, **kwargs):
        assert guard.read(marker)["status"] == "dispatch_may_have_been_sent"
        raise ConnectionError("unknown cancellation outcome")
    cancel = Mock(side_effect=uncertain); monkeypatch.setattr(guard.jobs, "cancel_job", cancel)
    with pytest.raises(ConnectionError):
        guard.check_job(cfg(), identity, object(), now=identity["cancel_at_epoch"], root=sandbox)
    resumed = guard.check_job(cfg(), identity, object(), now=identity["cancel_at_epoch"] + 30, root=sandbox)
    assert resumed["operational_interruption"] and cancel.call_count == 1


def test_guard_accepts_49_hour_window_and_pins_policy_source(sandbox):
    result = guard.watch(cfg(), guard.recipe_hash(sandbox), root=sandbox, client=object(),
        timeout_hours=49, clock=lambda: 1000., max_cycles=1)
    assert result["deadline_epoch"] == 1000 + 49 * 3600
    assert result["deadline_source_sha256"] == training_deadline.SOURCE_SHA256
    with pytest.raises(ValueError, match="49 hours"):
        guard.watch(cfg(), guard.recipe_hash(sandbox), root=sandbox, client=object(), timeout_hours=50)


def test_unchanged_training_cycles_keep_tracked_snapshots_stable(sandbox, monkeypatch):
    _, response = admission(sandbox)
    identity = guard.discover(cfg(), guard.recipe_hash(sandbox), root=sandbox)[0]["ftjob-test"]
    monkeypatch.setattr(guard.jobs, "get_job", Mock(return_value=response))
    guard.check_job(cfg(), identity, object(), now=2000, root=sandbox)
    snapshot = sandbox / "evidence/round2/training/a-extract-e1-lr03/guard-status.json"
    assert "at" not in guard.read(snapshot)
    def evidence():
        return {p.relative_to(sandbox): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in (sandbox / "evidence").rglob("*") if p.is_file()}
    before, ticks = evidence(), [2000.]
    guard.watch(cfg(), guard.recipe_hash(sandbox), root=sandbox, client=object(), max_cycles=2,
                clock=lambda: ticks[0], sleep=lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))
    assert evidence() == before
    assert (sandbox / "outputs/round2/guard.json").exists()
    assert (sandbox / "outputs/round2/training/a-extract-e1-lr03/guard-status.json").exists()
    response["status"] = "succeeded"
    guard.check_job(cfg(), identity, object(), now=2100, root=sandbox)
    assert guard.read(snapshot)["response"]["status"] == "succeeded"
    assert "at" not in guard.read(snapshot)
