"""Relaunch the committed Q80 guard/runner without renewing its horizon.

The monitor owns no cloud operation. It starts registered BuildCoordinator jobs only;
the unchanged resource runner still verifies its guard before every admission.
"""
from __future__ import annotations

import errno
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from labs.round3 import resource_recovery as resource

NAMES = {"guard": "t83-q80-resource-guard", "run": "t83-q80-resource-runner"}
COMMANDS = {
    action: ".venv\\Scripts\\python.exe -m labs.round3.resource_recovery "
    + action + " --target-env .env.round3-secondary"
    for action in NAMES
}


def bus_call(arguments, *, root=ROOT):
    executable = Path(os.environ["LOCALAPPDATA"]) / "BuildCoordinator/bin/coordinator.cmd"
    return subprocess.run([str(executable), *arguments], cwd=root, capture_output=True,
                          text=True, timeout=120, check=False)


def enabled(*, root=ROOT):
    result = bus_call(["is-enabled", str(root)], root=root)
    if result.returncode == 1:
        return False
    if result.returncode != 0:
        raise RuntimeError("BuildCoordinator enabled state is unconfirmed")
    return True


def list_jobs(*, root=ROOT):
    result = bus_call(["tool", "list_jobs", "--as", "agent_b", "--arg", "task_id=T83"], root=root)
    if result.returncode:
        raise RuntimeError("Existing durable resource owners are unconfirmed")
    value = json.loads(result.stdout)
    if not isinstance(value, list):
        raise ValueError("BuildCoordinator job list is not a list")
    # list_jobs is deliberately compact. Confirm the complete command through
    # job_status before treating a same-name process as our durable owner.
    for index, job in enumerate(value):
        if job.get("name") not in NAMES.values() or job.get("status") != "running":
            continue
        job_id = job.get("id", job.get("job_id"))
        if re.fullmatch(r"J[0-9]+", str(job_id)) is None:
            raise ValueError("A resource owner has no exact registered job ID")
        detail = bus_call(["tool", "job_status", "--as", "agent_b", "--arg", "job_id=" + job_id], root=root)
        if detail.returncode:
            raise RuntimeError("A named durable resource owner is unconfirmed")
        status = json.loads(detail.stdout)
        if status.get("job_id") != job_id or status.get("task") != "T83" or status.get("name") != job["name"]:
            raise ValueError("Detailed resource owner differs from its registered identity")
        value[index] = status
    return value


def launch(action, *, root=ROOT):
    result = bus_call(["tool", "start_job", "--as", "agent_b", "--arg", "task_id=T83",
        "--arg", "name=" + NAMES[action], "--arg", "command=" + COMMANDS[action],
        "--arg", "timeout_minutes=1440"], root=root)
    if result.returncode:
        raise RuntimeError("Durable resource relaunch was not confirmed")
    value = json.loads(result.stdout)
    if re.fullmatch(r"J[0-9]+", str(value.get("job_id", ""))) is None:
        raise ValueError("Durable resource relaunch has no recorded job ID")
    return value["job_id"]


def lock_alive(name, *, root=ROOT):
    """Probe the same nonblocking OS lock used by the immutable resource code."""
    local, _ = resource._guard_paths(root)
    try:
        handle = (local / (name + ".lock")).open("r+b")
    except FileNotFoundError:
        return False
    with handle:
        try:
            resource.recovery_guard.locking(handle)
        except OSError as error:
            if error.errno in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                return True
            raise
        resource.recovery_guard.locking(handle, release=True)
    return False


def state_complete(action, amendment, sha, *, root=ROOT):
    dirname = "resource-guard-q80" if action == "guard" else "resource-runner-q80"
    path = resource._base(root, False) / dirname / "state.json"
    if not path.is_file():
        return False
    value = json.loads(path.read_bytes())
    if (value.get("task") != "T83" or value.get("amendment_sha256") != sha
            or value.get("delete_by") != amendment["delete_by"]):
        return False
    candidates = value.get("candidates", {})
    expected_status = "all_terminal" if action == "guard" else "all_admitted"
    allowed = resource.TERMINAL if action == "guard" else {"admitted"}
    return (value.get("status") == expected_status
        and all(candidates.get(cid) in allowed for cid in amendment["expected_candidate_ids"]))


def registered_owner(action, registered):
    owners = [job for job in registered if job.get("name") == NAMES[action]
              and job.get("status") == "running"]
    if any(job.get("command") != COMMANDS[action] for job in owners):
        raise ValueError("A named durable owner has a different resource command")
    return bool(owners)


def record_launch(action, job_id, amendment, sha, *, root=ROOT):
    local, _ = resource._guard_paths(root)
    local.mkdir(parents=True, exist_ok=True)
    value = {"task": "T83", "action": action, "job_id": job_id,
        "at_epoch": time.time(), "amendment_sha256": sha,
        "fixed_delete_by": amendment["delete_by"], "deadline_renewed": False}
    with (local / "relaunches.jsonl").open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(value, sort_keys=True) + "\n")


def check(*, root=ROOT):
    """One bounded monitor pass. All external commands go through BuildCoordinator."""
    root = Path(root).resolve()
    if not enabled(root=root):
        return {"status": "disabled", "launched": []}
    # Do not generate an amendment or infer an environment if setup is incomplete.
    if not resource.amendment_path(root=root).is_file():
        return {"status": "amendment_missing", "launched": []}
    amendment = resource.load_amendment(root=root)
    sha = hashlib.sha256(resource.amendment_path(root=root).read_bytes()).hexdigest()
    final = resource._date(amendment["delete_by"])
    if time.time() >= final + resource.RECEIPT_DRAIN_SECONDS:
        return {"status": "fixed_window_ended", "launched": []}
    registered = list_jobs(root=root)
    launched = []
    if not state_complete("guard", amendment, sha, root=root):
        if not registered_owner("guard", registered) and not lock_alive("owner", root=root):
            job_id = launch("guard", root=root)
            record_launch("guard", job_id, amendment, sha, root=root)
            launched.append(job_id)
            # A registered launch is not yet a fresh guard heartbeat. A later
            # monitor pass will verify readiness before launching admissions.
            return {"status": "guard_started", "launched": launched}
    else:
        return {"status": "all_terminal", "launched": []}
    if time.time() >= final - resource.MARGIN:
        return {"status": "admission_window_ended", "launched": []}
    if state_complete("run", amendment, sha, root=root):
        return {"status": "all_admitted", "launched": []}
    if registered_owner("run", registered) or lock_alive("runner", root=root):
        return {"status": "runner_present", "launched": []}
    try:
        resource.guard_ready(amendment, root=root)
    except (ValueError, FileNotFoundError):
        return {"status": "guard_not_ready", "launched": []}
    job_id = launch("run", root=root)
    record_launch("run", job_id, amendment, sha, root=root)
    return {"status": "runner_started", "launched": [job_id]}


def main():
    # The entry-point check precedes creating even the local monitor lock.
    if not enabled(root=ROOT):
        print(json.dumps({"status": "disabled", "launched": []}))
        return
    try:
        with resource._lock("liveness", root=ROOT):
            result = check(root=ROOT)
    except OSError as error:
        if error.errno not in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
            raise
        result = {"status": "monitor_present", "launched": []}
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # BuildCoordinator errors can contain environment-specific paths or identifiers.
        # Preserve their type here; the registered job owns its detailed log.
        print(json.dumps({"status": "unconfirmed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None
