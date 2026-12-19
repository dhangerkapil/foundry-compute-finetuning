"""Offline checks for a finite, immutable training-guard scope."""
from contextlib import nullcontext
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from labs.round3 import guard, train


@pytest.fixture
def batch(tmp_path, monkeypatch):
    now = 1_800_000_000.0
    monkeypatch.setattr(guard, "ROOT", tmp_path)
    monkeypatch.setattr(guard, "LOCAL", tmp_path / "outputs/round3/training-guard")
    monkeypatch.setattr(train, "ROOT", tmp_path)
    monkeypatch.setattr(train, "PUBLIC", tmp_path / "evidence/round3")
    monkeypatch.setattr(train, "LOCAL", tmp_path / "outputs/round3")
    monkeypatch.setattr(guard, "enabled", lambda _: "enabled")
    monkeypatch.setattr(train, "lock", lambda *args: nullcontext())
    for relative in guard.SOURCES:
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixed source", encoding="utf-8")
    settings = SimpleNamespace(account_resource_id="the-one-training-account")
    admissions = {}
    for pack in train.PACKS:
        for epoch in (1, 2, 3):
            cid = train.candidate_id(pack, epoch)
            response = {"id": "ftjob-" + cid, "created_at": int(now - 120), "suffix": cid,
                        "model": "gpt-oss-20b-11", "training_file": "file-train-" + pack,
                        "validation_file": "file-val-" + pack, "status": "running"}
            admission = {"candidate_id": cid, "created_at": datetime.fromtimestamp(now - 120, UTC).isoformat(),
                         "preregistration_sha256": "registration", "response": response}
            admissions[cid] = admission
            public, local = train.PUBLIC / "training" / cid, train.LOCAL / "training" / cid
            train.save(public / "submit.json", admission)
            train.save(public / "intent.json", {"candidate_id": cid})
            train.save(local / "job.json", {"response": response})
    monkeypatch.setattr(train, "checked_admission", lambda settings, cid:
                        train.read(train.PUBLIC / "training" / cid / "submit.json"))
    sdk = MagicMock()
    sdk.__enter__.return_value = sdk
    sdk.with_options.return_value = sdk
    monkeypatch.setattr(train, "client_for", lambda _: sdk)
    monkeypatch.setattr(guard.jobs, "get_job", lambda settings, job_id, **kwargs:
                        {**next(a["response"] for a in admissions.values() if a["response"]["id"] == job_id),
                         "status": "succeeded"})
    return settings, admissions, sdk, [now]


def test_guard_freezes_twelve_ids_and_restart_does_not_extend(batch):
    settings, admissions, _, clock = batch
    first = guard.freeze(settings, now=clock[0])
    second = guard.freeze(settings, now=clock[0] + 120)
    assert first == second
    assert len(first["scope"]) == 12
    assert {row["job_id"] for row in first["scope"].values()} == {a["response"]["id"] for a in admissions.values()}
    assert first["until_epoch"] == clock[0] + 86400 - 60
    assert first["admission_authority"] is False


def test_guard_requires_complete_initial_batch(batch):
    settings, admissions, _, clock = batch
    cid = next(iter(admissions))
    (train.PUBLIC / "training" / cid / "submit.json").unlink()
    with pytest.raises(ValueError, match="exactly the twelve"):
        guard.freeze(settings, now=clock[0])


def test_guard_refuses_extra_admission_before_any_action(batch):
    settings, _, _, clock = batch
    plan = guard.freeze(settings, now=clock[0])
    train.save(train.PUBLIC / "training/foreign-candidate/submit.json", {"response": {"id": "ftjob-foreign"}})
    with pytest.raises(ValueError, match="exactly the twelve"):
        guard.check_scope(settings, plan)


def test_guard_rejects_changed_deadline_and_changed_source(batch):
    settings, admissions, _, clock = batch
    plan = guard.freeze(settings, now=clock[0])
    cid = next(iter(admissions))
    path = train.PUBLIC / "training" / cid / "submit.json"
    old = train.read(path)
    train.save(path, {**old, "created_at": datetime.fromtimestamp(clock[0] + 1000, UTC).isoformat()})
    with pytest.raises(ValueError, match="scope changed"):
        guard.check_scope(settings, plan)
    train.save(path, old)
    (guard.ROOT / "labs/round3/train.py").write_text("changed source", encoding="utf-8")
    with pytest.raises(ValueError, match="scope changed"):
        guard.check_scope(settings, plan)


def test_guard_horizon_must_fit_in_durable_twenty_four_hours(batch):
    settings, _, _, clock = batch
    with pytest.raises(ValueError, match="horizon must fit"):
        guard.freeze(settings, now=clock[0] - 61)


def test_guard_stops_only_after_twelve_get_verified_terminal_states(batch):
    settings, _, sdk, clock = batch
    expiries = []
    result = guard.run(settings, clock=lambda: clock[0], sleep=lambda _: pytest.fail("unexpected wait"),
                       expirer=lambda _: expiries.append(True))
    assert result["status"] == "done"
    assert result["verified_terminal_n"] == 12
    assert result["remaining"] == []
    assert len(result["jobs"]) == 12
    assert not expiries
    assert sdk.with_options.call_count == 12
    assert all(call.kwargs["max_retries"] == 0 for call in sdk.with_options.call_args_list)


def test_guard_stops_at_immutable_horizon_without_claiming_terminal(batch, monkeypatch):
    settings, admissions, _, clock = batch
    for cid, admission in admissions.items():
        admission["created_at"] = datetime.fromtimestamp(clock[0] - 86400 - 50, UTC).isoformat()
        train.save(train.PUBLIC / "training" / cid / "submit.json", admission)
    monkeypatch.setattr(guard.jobs, "get_job", lambda settings, job_id, **kwargs:
                        next(a["response"] for a in admissions.values() if a["response"]["id"] == job_id))
    expiries = []
    def sleep(seconds):
        clock[0] += seconds
    result = guard.run(settings, clock=lambda: clock[0], sleep=sleep,
                       expirer=lambda _: expiries.append(True))
    assert result["status"] == "deadline_reached"
    assert result["verified_terminal_n"] == 0
    assert len(result["remaining"]) == 12
    assert expiries == [True]


def test_changed_scope_never_reaches_expiry_action(batch, monkeypatch):
    settings, admissions, _, clock = batch
    for cid, admission in admissions.items():
        admission["created_at"] = datetime.fromtimestamp(clock[0] - 86400 + 1, UTC).isoformat()
        train.save(train.PUBLIC / "training" / cid / "submit.json", admission)
    def changed_get(settings, job_id, **kwargs):
        clock[0] += 2
        train.save(train.PUBLIC / "training/foreign-candidate/submit.json", {"id": "ftjob-foreign"})
        return next(a["response"] for a in admissions.values() if a["response"]["id"] == job_id)
    monkeypatch.setattr(guard.jobs, "get_job", changed_get)
    with pytest.raises(ValueError, match="exactly the twelve"):
        guard.run(settings, clock=lambda: clock[0], expirer=lambda _: pytest.fail("unfrozen expiry"))


def test_error_receipt_excludes_exception_message_and_credentials(batch):
    _, _, _, clock = batch
    value = guard.error_receipt(RuntimeError("Bearer secret; private.example"), phase="get", now=clock[0])
    assert value["error_type"] == "RuntimeError"
    assert "secret" not in str(value) and "private.example" not in str(value)
