import hashlib
import json
from pathlib import Path
import time

import pytest

from labs.round3 import measurement_host as h, o67_grace as g
from labs.round3.tests.test_measurement_host import world  # noqa: F401

ROOT = Path(__file__).resolve().parents[3]


def test_o67_grace_binds_1800_only_for_t107_round3_and_keeps_measurement_host_bytes(world, monkeypatch):
    def prepare(owner, operation, seconds=g.ROUND3_START_GRACE):
        return h.prepare(world.settings, "a-code", "round3", operation_id=operation,
            workload=world.workload, owner_task=owner, sku="DeveloperTier", capacity=1000,
            startup_grace_seconds=seconds, root=world.root)
    with pytest.raises(ValueError, match="Startup grace"):
        prepare("T107", "o67-unwrapped")
    monkeypatch.setattr(h, "startup_grace", g.startup_grace)
    spec = prepare("T107", "o67-round3")
    assert spec["startup_grace_seconds"] == 1800 and h.startup_grace(spec) == 1800
    reference = h.publish(spec, root=world.root)
    assert h.load_spec(world.settings, reference, root=world.root) == spec
    assert "startup_grace_seconds" not in prepare("T107", "o67-default", h.START_GRACE)
    for owner, seconds in (("T83", 1800), ("T107", 900), ("T107", 1801)):
        with pytest.raises(ValueError, match="Startup grace"):
            prepare(owner, "o67-rejected", seconds)
    with pytest.raises(ValueError, match="Startup grace"):
        h.startup_grace({"role": "validation", "operation_id": "a-code-e3-t107",
            "execution_owner": "T107", "startup_grace_seconds": 1800})
    assert world.calls == []
    pinned = json.loads((ROOT / "evidence/round3/recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1"
        "/continuations/b-code-e1-t107/registration.json").read_bytes())["source_hashes"]
    assert pinned["labs/round3/measurement_host.py"] == hashlib.sha256(
        (ROOT / "labs/round3/measurement_host.py").read_bytes()).hexdigest()


def test_o67_entry_rejects_unlisted_modules():
    with pytest.raises(SystemExit, match="usage"):
        g.main(["validation_resume", "run"])


def test_o67_state_lock_waits_briefly_but_other_locks_stay_nonblocking(tmp_path, monkeypatch):
    import threading
    held, release = threading.Event(), threading.Event()
    def holder(name):
        with g._original_process_lock("o67-lock", name, root=tmp_path):
            held.set()
            release.wait(10)
    def hold(name):
        held.clear(); release.clear()
        thread = threading.Thread(target=holder, args=(name,))
        thread.start(); held.wait(5)
        return thread
    thread = hold("state")
    with pytest.raises(h.ProcessLockBusy):
        with g._original_process_lock("o67-lock", "state", root=tmp_path):
            pass
    threading.Timer(0.5, release.set).start()
    started = time.monotonic()
    with g.process_lock("o67-lock", "state", root=tmp_path):
        waited = time.monotonic() - started
    thread.join()
    assert 0.3 <= waited < g.STATE_LOCK_PATIENCE_SECONDS
    monkeypatch.setattr(g, "STATE_LOCK_PATIENCE_SECONDS", 0.5)
    thread = hold("state")
    with pytest.raises(h.ProcessLockBusy):
        with g.process_lock("o67-lock", "state", root=tmp_path):
            pass
    release.set(); thread.join()
    thread = hold("cleanup")
    started = time.monotonic()
    with pytest.raises(h.ProcessLockBusy):
        with g.process_lock("o67-lock", "cleanup", root=tmp_path):
            pass
    assert time.monotonic() - started < 0.2
    release.set(); thread.join()
    monkeypatch.setattr(h, "startup_grace", h.startup_grace)
    monkeypatch.setattr(h, "process_lock", h.process_lock)
    monkeypatch.setattr(h, "enabled", h.enabled)
    g.install()
    assert h.process_lock is g.process_lock and h.startup_grace is g.startup_grace
    assert h.enabled is g.enabled


def test_o67_stop_switch_retries_a_transient_failure_but_honors_a_lasting_disable(monkeypatch):
    assert g.STOP_SWITCH_PATIENCE_SECONDS + g.STOP_SWITCH_RETRY_SECONDS + 30 + h.POLL_SECONDS < h.HEARTBEAT_MAX_AGE
    calls, outcomes = [], [SystemExit("transient"), "enabled"]
    def check(root=None):
        calls.append(root)
        outcome = outcomes.pop(0) if outcomes else SystemExit("disabled")
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome
    monkeypatch.setattr(g, "_original_enabled", check)
    monkeypatch.setattr(g, "STOP_SWITCH_RETRY_SECONDS", 0.01)
    assert g.enabled("r") == "enabled" and len(calls) == 2
    monkeypatch.setattr(g, "STOP_SWITCH_PATIENCE_SECONDS", 0.1)
    started = time.monotonic()
    with pytest.raises(SystemExit, match="disabled"):
        g.enabled("r")
    assert time.monotonic() - started < 1
