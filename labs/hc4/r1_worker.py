"""Supervise one owned R1 child through a hard preflight timeout.

Run this worker inside the detached O43 console. Before readiness, a timeout
terminates only its own child, under the startup lock. Once readiness or any
possible cloud-operation evidence exists, it preserves the child and records
an overdue runtime instead. In particular, it never kills an independent
cleanup guard merely because the outer AgentBus job stopped waiting.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[2]
POSSIBLE_CLOUD = ("guard-ready.json", "guard-heartbeat.json", "capture-claim.json",
                  "startup-create-admission.json", "lifecycle.json", "proposer-lifecycle.json")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def timestamp(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("A timezone-aware startup timestamp is required")
    return result


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_once(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def identity(reg):
    return {"registration_sha256": reg["registration_sha256"],
            "source_bundle_sha256": digest(reg["source_sha256"]),
            "policy_sha256": digest(reg["startup_policy"])}


def bound(path, reg):
    value = read(path)
    if (value.get("receipt_sha256") != digest({k: v for k, v in value.items() if k != "receipt_sha256"})
            or any(value.get(k) != v for k, v in identity(reg).items())):
        raise ValueError("Startup monitoring receipt is untrusted")
    return value


def load_registration(out):
    """Small local metadata check; the child still performs every full hash check."""
    out = Path(out)
    reg = read(out / "registration.json")
    policy = reg.get("startup_policy") or {}
    if (reg.get("registration_sha256") != digest({k: v for k, v in reg.items() if k != "registration_sha256"})
            or reg.get("task") != "T90" or reg.get("stage") != "R1-calibration"
            or reg.get("execution_enabled") is not True
            or policy.get("protocol") != "dual-preflight-v1"
            or set(policy) != {"protocol", "preflight_timeout_seconds", "no_create_timeout_seconds"}
            or type(policy.get("preflight_timeout_seconds")) is not int
            or not 1 <= policy["preflight_timeout_seconds"] <= 3600
            or type(policy.get("no_create_timeout_seconds")) is not int
            or not 1 <= policy["no_create_timeout_seconds"] <= 900):
        raise ValueError("A valid bounded R1 startup registration is required")
    plan_path = out / "serving-plan.json"
    if hashlib.sha256(plan_path.read_bytes()).hexdigest() != reg.get("plan_sha256"):
        raise ValueError("Registered serving plan changed")
    lifetime = read(plan_path).get("lifetime_minutes")
    if type(lifetime) not in (int, float) or not 0 < lifetime <= 240:
        raise ValueError("The worker requires a target lifetime of at most 240 minutes")
    return reg, lifetime


def startup_window(out, reg):
    window = bound(Path(out) / "startup-window.json", reg)
    if timestamp(window["preflight_deadline"]) != timestamp(window["started_at"]) + timedelta(seconds=reg["startup_policy"]["preflight_timeout_seconds"]):
        raise ValueError("Shared preflight deadline differs from the registration")
    return window


def guard_ready(out, reg, role, child_pid, window):
    """Validate the same two-process receipts before leaving preflight monitoring."""
    out = Path(out)
    ready = bound(out / "guard-ready.json", reg)
    pair = {}
    for participant in ("guard", "capture"):
        row = bound(out / (participant + "-verified-ready.json"), reg)
        claim = bound(out / (participant + "-preflight-claim.json"), reg)
        if (row.get("role") != participant or claim.get("role") != participant
                or type(row.get("pid")) is not int or row["pid"] != claim.get("pid")
                or row.get("claim_sha256") != claim["receipt_sha256"]
                or row.get("verification") != "full_independent_r1_verify"
                or not timestamp(window["started_at"]) <= timestamp(claim["at"]) <= timestamp(row["verified_at"]) < timestamp(window["preflight_deadline"])):
            raise ValueError("Readiness does not establish both complete preflights")
        pair[participant] = row
    if (pair[role]["pid"] != child_pid or pair["guard"]["pid"] == pair["capture"]["pid"]
            or ready.get("guard_pid") != pair["guard"]["pid"]
            or ready.get("ready_sha256") != {name: row["receipt_sha256"] for name, row in pair.items()}
            or not max(timestamp(row["verified_at"]) for row in pair.values()) <= timestamp(ready["armed_at"]) < timestamp(window["preflight_deadline"])
            or timestamp(ready["create_before"]) != timestamp(ready["armed_at"]) + timedelta(seconds=reg["startup_policy"]["no_create_timeout_seconds"])):
        raise ValueError("Readiness belongs to another child or startup window")
    return ready


@contextmanager
def try_startup_lock(out):
    """Match the child lock; never terminate through a concurrent admission."""
    stream = (Path(out) / "startup.lock").open("a+b")
    acquired = False
    try:
        if stream.seek(0, os.SEEK_END) == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            acquired = True
        except OSError:
            pass
        yield acquired
    finally:
        if acquired:
            stream.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        stream.close()


def possible_cloud(out):
    out = Path(out)
    return any((out / name).exists() for name in POSSIBLE_CLOUD) or any(out.rglob("*.intent.json"))


def terminate_owned(child):
    """Only the Popen object this worker created can be terminated here."""
    if child.poll() is not None:
        child.wait()
        return
    child.terminate()
    try:
        child.wait(timeout=5)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait(timeout=5)


def owned_python_command(command):
    """On Windows, own the interpreter rather than the venv redirector.

    CPython's virtual-environment launcher otherwise creates another process,
    so Popen.pid is not os.getpid() in the child. The launcher environment keeps
    this exact venv while the base executable runs as the owned process. No
    inherited environment is recorded in evidence.
    """
    command = list(command)
    env = None
    mode = "direct"
    if (os.name == "nt" and sys.prefix != sys.base_prefix
            and Path(command[0]).resolve() == Path(sys.executable).resolve()):
        executable = Path(getattr(sys, "_base_executable", ""))
        if (sys.implementation.name != "cpython" or not executable.is_file()
                or executable.resolve() == Path(sys.executable).resolve()):
            raise RuntimeError("Cannot establish direct ownership of the venv interpreter")
        command[0] = str(executable)
        env = dict(os.environ)
        env["__PYVENV_LAUNCHER__"] = sys.executable
        mode = "cpython_base_with_venv_launcher_environment"
    return command, env, mode


def supervise(command, out, role, reg, lifetime_minutes, *, cwd, poll_seconds=1,
              preflight_limit_seconds=None, clock=lambda: datetime.now(UTC), monotonic=time.monotonic,
              sleep=time.sleep, popen=subprocess.Popen):
    """Testable owned-child supervisor. Only launch() builds the live command."""
    if role not in {"guard", "capture"}:
        raise ValueError("Unknown R1 child role")
    out = Path(out)
    prefix = "worker-" + role
    launch_path = out / (prefix + "-launch.json")
    stdout_path, stderr_path = out / (prefix + ".stdout.log"), out / (prefix + ".stderr.log")
    if launch_path.exists() or stdout_path.exists() or stderr_path.exists():
        raise ValueError("Worker attempt already exists; inspect it before a fresh successor")
    limit = reg["startup_policy"]["preflight_timeout_seconds"]
    if preflight_limit_seconds is not None:
        if not 0 < preflight_limit_seconds <= limit:
            raise ValueError("A worker preflight limit may only shorten the registration")
        limit = preflight_limit_seconds
    started, start_mono = clock(), monotonic()
    preflight_deadline = start_mono + limit
    command, child_env, launch_mode = owned_python_command(command)
    # These logs remain internal. Do not print environment, headers or credentials.
    with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        child = popen(command, cwd=str(cwd), stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                      env=child_env)
        launch = {"task": "T90", "role": role, "worker_pid": os.getpid(), "child_pid": child.pid,
            "started_at": started.isoformat(), "registration_sha256": reg["registration_sha256"],
            "worker_source_sha256": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "command_sha256": digest(command), "python_launch_mode": launch_mode,
            "stdout": stdout_path.name, "stderr": stderr_path.name,
            "preflight_limit_seconds": limit, "post_ready_action": "preserve_child_and_report_late_runtime"}
        write_once(launch_path, launch)
        write_once(out / (prefix + "-pid.json"), {"child_pid": child.pid, "worker_pid": os.getpid(), "started_at": started.isoformat()})
        print(json.dumps({"child_pid": child.pid, "stdout": stdout_path.name, "stderr": stderr_path.name}), flush=True)
        window, readiness, potential = None, None, False
        late_deadline, timeout_killed, warned = None, False, set()

        def warn(kind, error=None):
            if kind in warned:
                return
            warned.add(kind)
            value = {"at": clock().isoformat(), "role": role, "child_pid": child.pid, "status": kind,
                     "child_preserved": True, "registration_sha256": reg["registration_sha256"]}
            if error is not None:
                value["error_type"] = type(error).__name__
            write_once(out / (prefix + "-" + kind + ".json"), value)
            print(json.dumps(value), flush=True)

        while child.poll() is None:
            if readiness is not None:
                # The accepted reporting horizon is immutable. The child and
                # independent guard own subsequent lifecycle verification.
                if monotonic() >= late_deadline:
                    warn("late_runtime_child_preserved")
                sleep(poll_seconds)
                continue
            try:
                if possible_cloud(out):
                    potential = True  # A malformed readiness file is still a reason to preserve the guard.
            except Exception as exc:
                potential = True
                warn("monitor_error_child_preserved", exc)
            try:
                with try_startup_lock(out) as acquired:
                    if acquired:
                        if possible_cloud(out):
                            potential = True
                        if (out / "startup-window.json").exists():
                            current = startup_window(out, reg)
                            if window is not None and current != window:
                                raise ValueError("Shared startup window changed while supervised")
                            window = current
                            remaining = (timestamp(window["preflight_deadline"]) - clock()).total_seconds()
                            preflight_deadline = min(preflight_deadline, monotonic() + max(0, remaining))
                        if window is not None and (out / "guard-ready.json").exists():
                            current_ready = guard_ready(out, reg, role, child.pid, window)
                            if readiness is not None and current_ready != readiness:
                                raise ValueError("Guard readiness changed while supervised")
                            if readiness is None:
                                readiness = current_ready
                                # A reporting horizon, never permission to extend target delete_by.
                                latest_end = timestamp(readiness["create_before"]) + timedelta(minutes=lifetime_minutes + 20)
                                late_deadline = monotonic() + max(0, (latest_end - clock()).total_seconds())
                                write_once(out / (prefix + "-readiness.json"), {"at": clock().isoformat(),
                                    "child_pid": child.pid, "guard_ready_sha256": readiness["receipt_sha256"],
                                    "late_runtime_after": latest_end.isoformat(), "action": "preserve_child"})
            except Exception as exc:
                # A bad preflight file cannot disable the hard timeout, but any
                # possible admission makes child preservation mandatory.
                warn("monitor_error_child_preserved" if potential else "preflight_monitor_error", exc)
            if readiness is None and monotonic() >= preflight_deadline:
                if not potential:
                    try:
                        with try_startup_lock(out) as acquired:
                            if acquired:
                                if possible_cloud(out):
                                    potential = True
                                elif child.poll() is None:
                                    terminate_owned(child)
                                    timeout_killed = True
                                    break
                            else:
                                # A busy lock is not evidence of admission. Retry
                                # next poll and recheck possible_cloud under it.
                                warn("startup_lock_busy_child_preserved")
                    except Exception as exc:
                        potential = True
                        warn("monitor_error_child_preserved", exc)
                if potential:
                    warn("preflight_expired_child_preserved")
            if late_deadline is not None and monotonic() >= late_deadline:
                warn("late_runtime_child_preserved")
            sleep(poll_seconds)
        child_rc = child.wait()
    result = {"task": "T90", "role": role, "child_pid": child.pid, "finished_at": clock().isoformat(),
        "status": "preflight_timeout_terminated" if timeout_killed else "child_exited",
        "child_return_code": child_rc, "exit_code": 124 if timeout_killed else child_rc,
        "registration_sha256": reg["registration_sha256"], "readiness_verified": readiness is not None,
        "warnings": sorted(warned)}
    write_once(out / (prefix + "-result.json"), result)
    print("EXIT=" + str(result["exit_code"]), flush=True)
    return result


def enabled(coordination_root):
    command = Path(os.environ["LOCALAPPDATA"]) / "AgentBus/bin/agentbus.cmd"
    result = subprocess.run([str(command), "is-enabled", str(coordination_root)],
                            capture_output=True, timeout=30)
    return result.returncode == 0


def launch(role, out, *, execute=False, approve_billable=False, root=ROOT):
    root, out = Path(root).resolve(), Path(out).resolve()
    if not out.is_relative_to(root / "outputs"):
        raise ValueError("R1 worker output must be inside this source snapshot's outputs")
    if role == "capture" and not (execute and approve_billable):
        raise ValueError("Capture needs --execute --approve-billable")
    reg, lifetime = load_registration(out)
    source = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    if reg["source_sha256"].get("labs/hc4/r1_worker.py") != hashlib.sha256(source).hexdigest():
        raise ValueError("Worker source is not bound to this registration")
    coordination = Path(reg["coordination_root"]).resolve()
    if not root.is_relative_to(coordination):
        raise ValueError("Registered coordination root must contain the source snapshot")
    if not enabled(coordination):
        raise RuntimeError("AgentBus disabled before child launch")
    command = [sys.executable, "-u", "-B", "-m", "labs.hc4.r1", role, "--out", out.relative_to(root).as_posix()]
    if role == "capture":
        command.extend(["--execute", "--approve-billable"])
    return supervise(command, out, role, reg, lifetime, cwd=root)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("role", choices=["guard", "capture"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    args = parser.parse_args()
    result = launch(args.role, args.out, execute=args.execute, approve_billable=args.approve_billable)
    raise SystemExit(result["exit_code"])


if __name__ == "__main__":
    main()
