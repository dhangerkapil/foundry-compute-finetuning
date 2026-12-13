"""Idempotent T78 worker launch, invoked only by an BuildCoordinator command monitor.

The persistent watcher starts this short launcher. It starts a registered job
through the supported CLI tool route, never directly through subprocess.Popen.
An uncertain launch is reconciled by its exact operation name, never repeated.
This module cannot submit training jobs or change any resource deadline.
"""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import time

from fsi_ft.data import hash_file
from labs.lab00.run_cloud import enabled, save, stamp
from . import run

ROOT = Path(__file__).resolve().parents[2]
WORKERS = ("training-guard", "serving-watcher", "collector", "pilot-queue")
ACTIVE = {"starting", "running"}
TERMINAL = {"done", "failed", "timed_out", "cancelled", "lost"}
FAMILIES = {
    "training-guard": r"(?:^|\s)-m\s+labs\.round2\.guard\s+watch\b",
    "serving-watcher": r"(?:^|\s)-m\s+labs\.round2\.serving\s+watch\b",
    "collector": r"(?:^|\s)-m\s+labs\.round2\.run\s+collect-pilots\b",
    "pilot-queue": r"(?:^|\s)-m\s+labs\.round2\.pilot_validation\b",
}
MODULES = {
    "training-guard": ("guard.py", "run.py", "training_deadline.py"),
    "serving-watcher": ("serving.py", "run.py", "infer.py"),
    "collector": ("run.py", "training_deadline.py"),
    "pilot-queue": ("pilot_validation.py", "serving.py", "run.py", "infer.py", "select.py"),
}


class LaunchNeedsReconciliation(RuntimeError):
    pass


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_origin(root, environ):
    """Reject owner-run inheritance; monitor commands get a clean project env.

    This checks the documented watcher environment, not OS ancestry. The
    launch receipt therefore does not claim tested survival after owner exit.
    """
    if environ.get("AGENTBUS_RUN"):
        raise ValueError("Launch only through a watcher command monitor, outside an agent run")
    mapped = environ.get("AGENTBUS_REPO")
    if not mapped or Path(mapped).resolve() != root.resolve():
        raise ValueError("Watcher command must name this repository in AGENTBUS_REPO")


class BusCLI:
    def __init__(self, root=ROOT, *, runner=None, cli=None):
        self.root = Path(root)
        self.runner = runner or subprocess.run
        self.cli = Path(cli) if cli else Path(os.environ.get("LOCALAPPDATA", "")) / "BuildCoordinator/bin/coordinator.cmd"
        if not self.cli.is_file():
            raise ValueError("Installed BuildCoordinator CLI is required for registered worker launch")

    def __call__(self, tool, **arguments):
        if tool not in {"list_jobs", "job_status", "start_job"}:
            raise ValueError("Launcher permits only job inspection and registered job start")
        command = [str(self.cli), "tool", tool, "--as", "agent_b", "--path", str(self.root)]
        for key, value in arguments.items():
            command.extend(["--arg", f"{key}={value}"])
        result = self.runner(command, cwd=self.root, capture_output=True, text=True,
                             encoding="utf-8", timeout=60, stdin=subprocess.DEVNULL)
        if result.returncode:
            # CLI output can contain local settings. Retain only the error type.
            raise LaunchNeedsReconciliation("BuildCoordinator CLI call did not return successfully")
        try:
            return json.loads(result.stdout)
        except (TypeError, ValueError):
            raise LaunchNeedsReconciliation("BuildCoordinator CLI returned no valid JSON receipt") from None


def binding(operation, worker, root):
    if not isinstance(operation, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", operation):
        raise ValueError("Operation must be 1 to 40 lowercase letters, digits or dashes")
    if worker not in WORKERS:
        raise ValueError("Unknown fixed worker")
    recipe_path = root / "evidence/round2/recipe.json"
    recipe = _read(recipe_path)
    if recipe.get("task") != "T78" or recipe.get("model") != "gpt-oss-20b":
        raise ValueError("Worker requires the frozen T78 recipe")
    recipe_sha = hash_file(recipe_path)
    commands = {
        "training-guard": f".venv\\Scripts\\python.exe -m labs.round2.guard watch --recipe-sha256 {recipe_sha} --timeout-hours 23 --poll-seconds 20",
        "serving-watcher": ".venv\\Scripts\\python.exe -m labs.round2.serving watch --hours 23",
        "collector": ".venv\\Scripts\\python.exe -m labs.round2.run collect-pilots",
        # _load in pilot_validation retains the existing start and deadline.
        "pilot-queue": ".venv\\Scripts\\python.exe -m labs.round2.pilot_validation --hours 58 --poll-seconds 20",
    }
    files = ("worker_launch.py",) + MODULES[worker]
    return {"task": "T78", "operation": operation, "worker": worker,
            "name": f"T78 {worker} {operation}", "command": commands[worker], "timeout_minutes": 1440,
            "recipe_sha256": recipe_sha,
            "sources_sha256": {f"labs/round2/{name}": hash_file(root / "labs/round2" / name) for name in files},
            "resource_deadlines_renewed": False, "origin_environment": "watcher_command",
            "owner_exit_survival_verified": False}


def check_queue_ready(root, spec):
    """The queue is a separate explicit operation after completed A2 validation."""
    cid = "a-extract-e2-lr03"
    receipt = _read(root / f"evidence/round2/serving/{cid}/validation.json")
    if (receipt.get("status") != "complete" or receipt.get("cleanup_status") != "deleted"
            or receipt.get("source", {}).get("candidate_id") != cid
            or receipt.get("source", {}).get("recipe_sha256") != spec["recipe_sha256"]):
        raise ValueError("Pilot queue launch requires completed, cleaned A2 validation")
    for effort in ("medium", "high"):
        path = f"evidence/round2/a-extract/validation/{cid}-{effort}-8192.json"
        item = receipt.get("configurations", {}).get(effort, {})
        if item.get("path") != path or hash_file(root / path) != item.get("sha256"):
            raise ValueError("Completed A2 evidence differs from its validation receipt")
    state = _read(root / "outputs/round2/pilot-validation/state.json")
    start, deadline = state.get("started_epoch"), state.get("deadline_epoch")
    if (state.get("task") != "T78" or state.get("recipe_sha256") != spec["recipe_sha256"]
            or any(type(value) not in (int, float) or not math.isfinite(value) for value in (start, deadline))
            or not 0 < deadline - start <= 72 * 3600 or deadline <= time.time()):
        raise ValueError("Pilot queue must retain an existing, unexpired original deadline")


def _job(bus, job_id, spec, root):
    if not isinstance(job_id, str) or not re.fullmatch(r"J[1-9][0-9]*", job_id):
        raise LaunchNeedsReconciliation("Launch did not identify a registered job")
    observed = bus("job_status", job_id=job_id, tail_lines=1)
    if (not isinstance(observed, dict) or observed.get("job_id") != job_id
            or observed.get("task") != spec["task"] or observed.get("name") != spec["name"]
            or observed.get("agent") != "agent_b" or observed.get("run") is not None
            or observed.get("command") != spec["command"]
            or Path(observed.get("cwd") or "").resolve() != root.resolve()
            or observed.get("timeout_minutes") != spec["timeout_minutes"]
            or observed.get("status") not in ACTIVE | TERMINAL):
        raise LaunchNeedsReconciliation("Registered job differs from exact watcher launch identity")
    # Only these fields are copied into customer-safe evidence. No raw CLI
    # command line from an unrelated job, filesystem root, or log is copied.
    return {key: observed.get(key) for key in ("job_id", "status", "process_alive", "started", "ended", "rc")}


def launch(operation, worker, *, root=ROOT, bus=None, environ=None, lock=None):
    enabled()
    root = Path(root)
    check_origin(root, os.environ if environ is None else environ)
    spec = binding(operation, worker, root)
    bus = bus or BusCLI(root)
    local = root / "outputs/round2/worker-launch" / (operation + ".json")
    public = root / "evidence/round2/worker-launch" / (operation + ".json")
    if lock is None:
        if root.resolve() != run.ROOT.resolve():
            raise ValueError("Worker launch lock must belong to this repository")
        lock = run.lock("worker-launch")
    with lock:
        copies = [_read(path) for path in (local, public) if path.exists()]
        previous = copies[0] if copies else None
        if any(copy.get("binding") != spec for copy in copies):
            raise LaunchNeedsReconciliation("Operation binding changed; do not reuse its identity")
        receipt = previous or {"binding": spec, "status": "prepared", "prepared_at": stamp()}

        def persist():
            save(local, receipt)
            save(public, receipt)

        persist()
        try:
            rows = bus("list_jobs", task_id="T78")
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                raise LaunchNeedsReconciliation("Registered job listing is incomplete")
            matching = [row for row in rows if row.get("name") == spec["name"]]
            if len(matching) > 1:
                raise LaunchNeedsReconciliation("More than one job has this unique operation name")
            if matching:
                candidate = matching[0]
                if candidate.get("task") != "T78" or candidate.get("agent") != "agent_b":
                    raise LaunchNeedsReconciliation("Operation name belongs to a different task or agent")
                observed = _job(bus, candidate.get("id"), spec, root)
                if receipt.get("job") and receipt["job"]["job_id"] != observed["job_id"]:
                    raise LaunchNeedsReconciliation("Operation's previously recorded job changed")
                receipt.update(status="terminal" if observed["status"] in TERMINAL else "adopted",
                               job=observed, observed_at=stamp())
                persist()
                return receipt
            if receipt.get("status") != "prepared":
                raise LaunchNeedsReconciliation("Prior launch may have dispatched but no exact job is visible; never replay")
            for row in rows:
                if row.get("task") == "T78" and row.get("status") in ACTIVE:
                    observed = bus("job_status", job_id=row["id"], tail_lines=1)
                    if re.search(FAMILIES[worker], observed.get("command") or ""):
                        raise LaunchNeedsReconciliation("Another active T78 job already runs this worker")
            if worker == "pilot-queue":
                check_queue_ready(root, spec)
            enabled()
            if binding(operation, worker, root) != spec:
                raise LaunchNeedsReconciliation("Launch source changed during inspection")
            # This state precedes the only mutating CLI call. A timeout or
            # interrupted return is adoption-only on every subsequent invocation.
            receipt.update(status="dispatch_pending", dispatched_at=stamp())
            persist()
            result = bus("start_job", task_id="T78", name=spec["name"], command=spec["command"],
                         cwd=str(root), timeout_minutes=spec["timeout_minutes"])
            observed = _job(bus, result.get("job_id") if isinstance(result, dict) else None, spec, root)
            receipt.update(status="terminal" if observed["status"] in TERMINAL else "started",
                           job=observed, observed_at=stamp())
            persist()
            return receipt
        except Exception as error:
            # Keep the previous dispatch state. Pre-dispatch inspection errors
            # may be retried; ambiguous start_job calls may only be adopted.
            receipt.update(error={"type": type(error).__name__}, observed_at=stamp())
            persist()
            raise


def main(argv=None):
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operation", required=True)
    parser.add_argument("--worker", required=True, choices=WORKERS)
    args = parser.parse_args(argv)
    try:
        receipt = launch(args.operation, args.worker)
    except Exception as error:
        print(json.dumps({"status": "needs_reconciliation", "error_type": type(error).__name__}), flush=True)
        return 2
    print(json.dumps({"status": receipt["status"], "operation": args.operation,
                      "worker": args.worker, "job": receipt.get("job")}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
