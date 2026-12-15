"""Offline startup sequencing, timeout and OS-lock regression checks."""
from datetime import UTC, datetime, timedelta
import json
from threading import Event, Thread

import pytest

from labs.hc4 import r1, r1_startup as startup
from fsi_ft import managed


class Clock:
    def __init__(self):
        self.now = datetime(2026, 12, 15, tzinfo=UTC)

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += timedelta(seconds=seconds)


def registration():
    return {"registration_sha256": "a" * 64, "source_sha256": {"source.py": "b" * 64},
            "startup_policy": dict(startup.POLICY)}


def participants(path):
    clock, reg = Clock(), registration()
    guard = startup.Startup(path, reg, "guard", clock=clock, pid=11)
    capture = startup.Startup(path, reg, "capture", clock=clock, pid=22)
    return clock, reg, guard, capture


def armed(path):
    clock, reg, guard, capture = participants(path)
    guard.verified(reg)
    capture.verified(reg)
    ready = guard.wait_ready(lambda: True)
    assert capture.wait_ready(lambda: True) == ready
    return clock, reg, guard, capture, ready


@pytest.mark.parametrize("first", ["guard", "capture"])
def test_slow_complete_preflight_does_not_consume_no_create_window(tmp_path, first):
    clock, reg, guard, capture = participants(tmp_path)
    roles = {"guard": guard, "capture": capture}
    roles[first].verified(reg)
    assert not (tmp_path / "guard-ready.json").exists()
    assert not (tmp_path / "guard-heartbeat.json").exists()
    clock.advance(1200)  # slower than the old 15-minute startup timer
    roles["capture" if first == "guard" else "guard"].verified(reg)
    ready = guard.wait_ready(lambda: True)
    assert startup.stamp(ready["armed_at"]) == clock()
    assert startup.stamp(ready["create_before"]) == clock() + timedelta(seconds=900)
    assert capture.wait_ready(lambda: True) == ready
    for role in roles:
        progress = json.loads((tmp_path / (role + "-preflight-progress.json")).read_text())
        assert progress["stage"] == "verification_completed"
    assert not (tmp_path / "lifecycle.json").exists()


def test_verification_returning_after_deadline_never_becomes_ready(tmp_path, monkeypatch):
    reg = registration()
    (tmp_path / "registration.json").write_text(json.dumps(reg))
    clock = Clock()
    real = startup.Startup
    monkeypatch.setattr(startup, "Startup", lambda *a, **kw: real(*a, **kw, clock=clock, pid=11))
    calls = []
    def verify(*args, **kwargs):
        calls.append("full_verify")
        clock.advance(2701)
        return reg, {}, None
    monkeypatch.setattr(r1, "verify", verify)
    with pytest.raises(TimeoutError, match="preflight deadline"):
        r1.runtime_verify(tmp_path, "guard", root=tmp_path)
    assert calls == ["full_verify"]
    assert not (tmp_path / "guard-verified-ready.json").exists()
    assert not (tmp_path / "guard-ready.json").exists()
    assert startup.read(tmp_path / "guard-preflight-failed.json")["cloud_admitted"] is False


def test_failed_or_missing_peer_stops_at_finite_preflight_deadline(tmp_path):
    clock = Clock()
    reg = registration()
    guard = startup.Startup(tmp_path, reg, "guard", clock=clock, pid=11, sleep=lambda _: clock.advance(3000))
    guard.verified(reg)
    with pytest.raises(TimeoutError, match="preflight deadline"):
        guard.wait_ready(lambda: True)
    assert not (tmp_path / "guard-ready.json").exists()


def test_peer_failure_refuses_readiness(tmp_path):
    _, reg, guard, capture = participants(tmp_path)
    guard.verified(reg)
    capture.failed(ValueError("bad evidence"))
    with pytest.raises(ValueError, match="participant failed"):
        guard.wait_ready(lambda: True)


def test_one_process_cannot_supply_both_preflights(tmp_path):
    clock, reg = Clock(), registration()
    guard = startup.Startup(tmp_path, reg, "guard", clock=clock, pid=11)
    capture = startup.Startup(tmp_path, reg, "capture", clock=clock, pid=11)
    guard.verified(reg)
    capture.verified(reg)
    with pytest.raises(ValueError, match="separate processes"):
        guard.wait_ready(lambda: True)


def test_preflight_is_fresh_role_only_and_registration_bound(tmp_path):
    clock, reg, _, _ = participants(tmp_path)
    with pytest.raises(FileExistsError):
        startup.Startup(tmp_path, reg, "capture", clock=clock, pid=33)
    changed = {**reg, "source_sha256": {"source.py": "c" * 64}}
    with pytest.raises(ValueError, match="another registration or source"):
        startup.Startup(tmp_path, changed, "capture", clock=clock, pid=33)


def test_guard_retires_before_late_create_and_cannot_be_reopened(tmp_path):
    clock, _, guard, capture, ready = armed(tmp_path)
    clock.advance(900)
    result = guard.retire_without_create(True)
    assert result["status"] == "no_target_create"
    with pytest.raises(ValueError, match="already stopped"):
        with capture.create_admission(lambda: pytest.fail("Late create reached guard check"), lambda: True):
            pytest.fail("Late create admitted")
    assert startup.read(tmp_path / "guard-ready.json") == ready
    assert not (tmp_path / "startup-create-admission.json").exists()


def test_expired_create_refused_even_before_guard_retires(tmp_path):
    clock, _, _, capture, _ = armed(tmp_path)
    clock.advance(900)
    with pytest.raises(TimeoutError, match="no-create admission"):
        with capture.create_admission(lambda: None, lambda: True):
            pytest.fail("Expired create admitted")


def test_create_and_retirement_share_os_lock_and_lifetime_is_not_rebased(tmp_path):
    clock, _, guard, capture, _ = armed(tmp_path)
    entered, release, retired = Event(), Event(), Event()
    outcomes, errors = [], []
    delete_by = clock() + timedelta(minutes=240)
    def create():
        try:
            with capture.create_admission(lambda: None, lambda: True):
                entered.set()
                assert release.wait(5)
                managed.write_json(tmp_path / "lifecycle.json", {"create_requested_at": clock().isoformat(),
                    "delete_by": delete_by.isoformat()})
        except BaseException as exc:
            errors.append(exc)
    def retire():
        try:
            outcomes.append(guard.retire_without_create(False))
        except BaseException as exc:
            errors.append(exc)
        finally:
            retired.set()
    creator = Thread(target=create)
    creator.start()
    assert entered.wait(5)
    retiree = Thread(target=retire)
    retiree.start()
    assert not retired.wait(.1)
    release.set()
    creator.join(5)
    retiree.join(5)
    assert not creator.is_alive() and not retiree.is_alive()
    assert not errors
    assert outcomes == [None]  # caller proceeds to resource cleanup, never no_target_create
    assert not (tmp_path / "guard-result.json").exists()
    assert json.loads((tmp_path / "lifecycle.json").read_text())["delete_by"] == delete_by.isoformat()


def test_foreign_guard_heartbeat_refused_at_create(tmp_path):
    _, _, _, capture, _ = armed(tmp_path)
    beat = json.loads((tmp_path / "guard-heartbeat.json").read_text())
    managed.write_json(tmp_path / "guard-heartbeat.json", {**beat, "startup_claim_sha256": "c" * 64})
    with pytest.raises(ValueError, match="another startup"):
        with capture.create_admission(lambda: None, lambda: True):
            pytest.fail("Foreign guard admitted")


def test_disabled_bus_cannot_arm_or_create(tmp_path):
    _, reg, guard, capture = participants(tmp_path)
    guard.verified(reg)
    capture.verified(reg)
    with pytest.raises(RuntimeError, match="disabled"):
        guard.wait_ready(lambda: False)
    guard.wait_ready(lambda: True)
    with pytest.raises(RuntimeError, match="disabled"):
        with capture.create_admission(lambda: None, lambda: False):
            pytest.fail("Disabled create admitted")


@pytest.mark.parametrize("key,value", [("preflight_timeout_seconds", 0), ("preflight_timeout_seconds", 3601),
    ("preflight_timeout_seconds", True), ("no_create_timeout_seconds", 901), ("protocol", "unchecked")])
def test_unbounded_or_changed_startup_policy_refused(key, value):
    with pytest.raises(ValueError, match="bounded dual-preflight"):
        startup.validate_policy({**startup.POLICY, key: value})
