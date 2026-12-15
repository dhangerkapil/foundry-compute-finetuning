"""Actual local-child checks for the preflight-only R1 watchdog."""
from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from threading import Event, Thread

import pytest

from labs.hc4 import r1_worker as worker


def registration(out):
    plan = {"lifetime_minutes": 240}
    (out / "serving-plan.json").write_text(json.dumps(plan), encoding="utf-8")
    reg = {"task": "T90", "stage": "R1-calibration", "execution_enabled": True,
        "startup_policy": {"protocol": "dual-preflight-v1", "preflight_timeout_seconds": 2700,
                           "no_create_timeout_seconds": 900},
        "source_sha256": {"labs/hc4/r1_worker.py": hashlib.sha256(Path(worker.__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()},
        "coordination_root": str(out.parent),
        "plan_sha256": hashlib.sha256((out / "serving-plan.json").read_bytes()).hexdigest()}
    reg["registration_sha256"] = worker.digest(reg)
    (out / "registration.json").write_text(json.dumps(reg), encoding="utf-8")
    return reg


def command(source):
    return [sys.executable, "-u", "-B", "-c", source]


def test_actual_stalled_child_is_terminated_before_readiness(tmp_path):
    reg = registration(tmp_path)
    processes = []
    def spawn(*args, **kwargs):
        child = subprocess.Popen(*args, **kwargs)
        processes.append(child)
        return child
    started = time.monotonic()
    result = worker.supervise(command("import time; print('preflight stalled', flush=True); time.sleep(30)"),
        tmp_path, "guard", reg, 240, cwd=tmp_path, poll_seconds=.02, preflight_limit_seconds=.2, popen=spawn)
    assert result["status"] == "preflight_timeout_terminated"
    assert result["exit_code"] == 124
    assert len(processes) == 1 and processes[0].poll() is not None
    assert time.monotonic() - started < 10
    assert result["child_pid"] == worker.read(tmp_path / "worker-guard-pid.json")["child_pid"]
    assert result == worker.read(tmp_path / "worker-guard-result.json")
    assert not any((tmp_path / path).exists() for path in worker.POSSIBLE_CLOUD)


def test_actual_child_exits_normally_with_separate_logs(tmp_path):
    reg = registration(tmp_path)
    result = worker.supervise(command("import sys; print('normal stdout'); print('normal stderr', file=sys.stderr); sys.exit(3)"),
        tmp_path, "capture", reg, 240, cwd=tmp_path, poll_seconds=.02, preflight_limit_seconds=5)
    assert result["status"] == "child_exited" and result["exit_code"] == 3
    assert (tmp_path / "worker-capture.stdout.log").read_text().strip() == "normal stdout"
    assert (tmp_path / "worker-capture.stderr.log").read_text().strip() == "normal stderr"
    with pytest.raises(ValueError, match="already exists"):
        worker.supervise(command("raise AssertionError('never respawn')"), tmp_path, "capture", reg, 240, cwd=tmp_path)


def test_owned_interpreter_pid_and_venv_packages_match_real_child(tmp_path):
    reg = registration(tmp_path)
    source = ("import json,os,sys,openai; "
              "print(json.dumps({'pid':os.getpid(),'prefix':sys.prefix,'openai':openai.__version__}))")
    result = worker.supervise(command(source), tmp_path, "guard", reg, 240,
                             cwd=tmp_path, poll_seconds=.05, preflight_limit_seconds=20)
    observed = json.loads((tmp_path / "worker-guard.stdout.log").read_text())
    assert result["exit_code"] == 0
    assert observed["pid"] == result["child_pid"]
    assert Path(observed["prefix"]).resolve() == Path(sys.prefix).resolve()
    assert observed["openai"]


def test_busy_lock_at_timeout_retries_then_stops_actual_owned_child(tmp_path):
    reg = registration(tmp_path)
    entered, release = Event(), Event()
    errors = []
    def briefly_hold():
        try:
            with worker.try_startup_lock(tmp_path) as acquired:
                assert acquired
                entered.set()
                assert release.wait(10)
        except BaseException as exc:
            errors.append(exc)
    holder = Thread(target=briefly_hold)
    holder.start()
    assert entered.wait(5)
    def sleep(_):
        if (tmp_path / "worker-guard-startup_lock_busy_child_preserved.json").exists():
            release.set()
        time.sleep(.02)
    source = "import os,time; print(os.getpid(),flush=True); time.sleep(30)"
    try:
        result = worker.supervise(command(source), tmp_path, "guard", reg, 240,
            cwd=tmp_path, poll_seconds=.02, preflight_limit_seconds=1, sleep=sleep)
    finally:
        release.set()
        holder.join(5)
    assert not holder.is_alive() and not errors
    assert result["status"] == "preflight_timeout_terminated"
    assert result["exit_code"] == 124
    assert int((tmp_path / "worker-guard.stdout.log").read_text()) == result["child_pid"]
    assert "startup_lock_busy_child_preserved" in result["warnings"]
    assert "preflight_expired_child_preserved" not in result["warnings"]
    assert not worker.possible_cloud(tmp_path)


def test_malformed_readiness_preserves_actual_guard_child(tmp_path):
    reg = registration(tmp_path)
    # Exist before launch so the shortest test deadline cannot race interpreter startup.
    (tmp_path / "guard-ready.json").write_text('{"invalid":true}')
    result = worker.supervise(command("import time; time.sleep(.3); print('guard preserved')"),
        tmp_path, "guard", reg, 240, cwd=tmp_path, poll_seconds=.02, preflight_limit_seconds=.1)
    assert result["status"] == "child_exited" and result["exit_code"] == 0
    assert not result["readiness_verified"]
    assert "preflight_expired_child_preserved" in result["warnings"]
    assert "guard preserved" in (tmp_path / "worker-guard.stdout.log").read_text()


def test_invalid_preflight_file_cannot_disable_hard_timeout(tmp_path):
    reg = registration(tmp_path)
    (tmp_path / "startup-window.json").write_text('{"invalid":true}')
    result = worker.supervise(command("import time; time.sleep(30)"), tmp_path, "capture", reg, 240,
        cwd=tmp_path, poll_seconds=.02, preflight_limit_seconds=.15)
    assert result["status"] == "preflight_timeout_terminated"
    assert "preflight_monitor_error" in result["warnings"]
    assert not worker.possible_cloud(tmp_path)


def test_known_cloud_evidence_prevents_timeout_kill(tmp_path):
    reg = registration(tmp_path)
    (tmp_path / "lifecycle.json").write_text('{"delete_by":"2099-01-01T00:00:00+00:00"}')
    result = worker.supervise(command("import time; time.sleep(.3)"), tmp_path, "capture", reg, 240,
        cwd=tmp_path, poll_seconds=.02, preflight_limit_seconds=.1)
    assert result["status"] == "child_exited" and result["exit_code"] == 0
    assert "preflight_expired_child_preserved" in result["warnings"]


def test_competing_readiness_at_timeout_preserves_actual_guard(tmp_path):
    reg = registration(tmp_path)
    entered, release = Event(), Event()
    errors = []
    def publish_readiness():
        try:
            with worker.try_startup_lock(tmp_path) as acquired:
                assert acquired
                entered.set()
                assert release.wait(10)
                (tmp_path / "guard-ready.json").write_text('{"possible_admission":true}')
        except BaseException as exc:
            errors.append(exc)
    publisher = Thread(target=publish_readiness)
    publisher.start()
    assert entered.wait(5)
    def sleep(_):
        if (tmp_path / "worker-guard-startup_lock_busy_child_preserved.json").exists():
            release.set()
        time.sleep(.02)
    source = "import pathlib,time\nend=time.monotonic()+10\nwhile not pathlib.Path('guard-ready.json').exists() and time.monotonic()<end: time.sleep(.02)\nprint('guard survived readiness race')"
    try:
        result = worker.supervise(command(source), tmp_path, "guard", reg, 240,
            cwd=tmp_path, poll_seconds=.02, preflight_limit_seconds=.1, sleep=sleep)
    finally:
        release.set()
        publisher.join(5)
    assert not publisher.is_alive() and not errors
    assert result["status"] == "child_exited" and result["exit_code"] == 0
    assert "startup_lock_busy_child_preserved" in result["warnings"]
    assert "guard survived" in (tmp_path / "worker-guard.stdout.log").read_text()


def write_bound(path, body):
    worker.write_once(path, {**body, "receipt_sha256": worker.digest(body)})


def readiness_fixture(out, reg, guard_pid, capture_pid, now):
    ident = worker.identity(reg)
    window = {**ident, "started_at": now.isoformat(), "preflight_deadline": (now + timedelta(seconds=2700)).isoformat()}
    write_bound(out / "startup-window.json", window)
    rows = {}
    for role, pid in (("guard", guard_pid), ("capture", capture_pid)):
        write_bound(out / (role + "-preflight-claim.json"), {**ident, "role": role, "pid": pid,
            "at": now.isoformat(), "nonce": role})
        claim = worker.read(out / (role + "-preflight-claim.json"))
        write_bound(out / (role + "-verified-ready.json"), {**ident, "role": role, "pid": pid,
            "claim_sha256": claim["receipt_sha256"], "verified_at": (now + timedelta(seconds=1)).isoformat(),
            "verification": "full_independent_r1_verify"})
        rows[role] = worker.read(out / (role + "-verified-ready.json"))
    write_bound(out / "guard-ready.json", {**ident, "guard_pid": guard_pid,
        "ready_sha256": {role: row["receipt_sha256"] for role, row in rows.items()},
        "armed_at": (now + timedelta(seconds=2)).isoformat(),
        "create_before": (now + timedelta(seconds=902)).isoformat()})


def test_late_valid_readiness_reports_and_preserves_actual_guard(tmp_path):
    reg = registration(tmp_path)
    def spawn(*args, **kwargs):
        child = subprocess.Popen(*args, **kwargs)
        # The old timestamps deliberately put the reporting horizon in the past.
        readiness_fixture(tmp_path, reg, child.pid, child.pid + 1, datetime(2020, 1, 1, tzinfo=UTC))
        return child
    source = "import time,pathlib\nend=time.monotonic()+10\nwhile not pathlib.Path('release').exists() and time.monotonic()<end: time.sleep(.02)"
    def release(_):
        (tmp_path / "release").touch()
        time.sleep(.02)
    result = worker.supervise(command(source), tmp_path, "guard", reg, 240,
        cwd=tmp_path, poll_seconds=.02, preflight_limit_seconds=.1, popen=spawn, sleep=release)
    assert result["exit_code"] == 0 and result["readiness_verified"]
    assert "late_runtime_child_preserved" in result["warnings"]
    assert worker.read(tmp_path / "worker-guard-readiness.json")["action"] == "preserve_child"


def test_foreign_child_readiness_is_untrusted(tmp_path):
    reg = registration(tmp_path)
    readiness_fixture(tmp_path, reg, 11, 22, datetime.now(UTC))
    window = worker.startup_window(tmp_path, reg)
    with pytest.raises(ValueError, match="another child"):
        worker.guard_ready(tmp_path, reg, "guard", 33, window)


@pytest.mark.parametrize("limit", [0, -1, 2701])
def test_external_preflight_limit_cannot_extend_registration(tmp_path, limit):
    reg = registration(tmp_path)
    with pytest.raises(ValueError, match="only shorten"):
        worker.supervise(command("raise AssertionError('never launched')"), tmp_path, "guard", reg, 240,
            cwd=tmp_path, preflight_limit_seconds=limit)


def test_launch_checks_agentbus_before_spawning(tmp_path, monkeypatch):
    out = tmp_path / "outputs/run"
    out.mkdir(parents=True)
    reg = registration(out)
    reg["coordination_root"] = str(tmp_path)
    reg["registration_sha256"] = worker.digest({k: v for k, v in reg.items() if k != "registration_sha256"})
    (out / "registration.json").write_text(json.dumps(reg))
    monkeypatch.setattr(worker, "enabled", lambda path: False)
    monkeypatch.setattr(worker, "supervise", lambda *a, **kw: pytest.fail("Disabled worker spawned a child"))
    with pytest.raises(RuntimeError, match="AgentBus disabled"):
        worker.launch("guard", out, root=tmp_path)


def test_capture_worker_requires_both_billable_flags(tmp_path):
    out = tmp_path / "outputs/run"
    with pytest.raises(ValueError, match="--execute --approve-billable"):
        worker.launch("capture", out, root=tmp_path)


def test_changed_serving_plan_refused_before_launch(tmp_path):
    registration(tmp_path)
    (tmp_path / "serving-plan.json").write_text('{"lifetime_minutes":999}')
    with pytest.raises(ValueError, match="plan changed"):
        worker.load_registration(tmp_path)
