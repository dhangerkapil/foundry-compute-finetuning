"""T83 launcher; root commits registration/spec/intent/segment separately.

Use guard and owner as supervised durable processes. Capture is single-use,
always fences the owner on exit, and never starts a deployment or repeats a
request. This file is an operational wrapper, not a new evidence contract.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid

from t83_diagnostics import safe_failure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("guard", "owner", "bind", "capture", "_capture"))
    parser.add_argument("--root", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--operation", required=True)
    parser.add_argument("--env-file", choices=(".env", ".env.round3-secondary"), required=True)
    parser.add_argument("--registration-sha256", required=True)
    parser.add_argument("--spec-sha256", required=True)
    parser.add_argument("--segment-sha256")
    args = parser.parse_args()
    main_root = Path(__file__).resolve().parents[1]
    root = Path(args.root).resolve()
    if root != main_root and not root.is_relative_to(main_root / "outputs/T83"):
        raise ValueError("Use only this project's main or pinned T83 checkout")
    sys.path[:0] = [str(root / "harness"), str(root)]
    os.chdir(root)
    from labs.lab00.run_cloud import enabled
    enabled(root)
    from fsi_ft.config import Settings
    from labs.round2.scoped_eval import public_safe
    from labs.round3 import capture, evaluate, measurement_host as mh, validation_resume as vr
    if any(not Path(module.__file__).resolve().is_relative_to(root)
           for module in (capture, evaluate, mh, vr)):
        raise ValueError("Launcher imported a different checkout")
    settings = Settings.load(capture.env_file_path(args.env_file, root=root))
    local, public = vr.paths(args.candidate, args.operation, root=root)
    host_local, host_public = mh.paths(args.operation, root=root)
    registration_ref = {"path": (public / "registration.json").relative_to(root).as_posix(),
                        "sha256": args.registration_sha256}
    spec_ref = {"path": (host_public / "spec.json").relative_to(root).as_posix(),
                "sha256": args.spec_sha256}
    segment_ref = {"path": (public / "segment-plan.json").relative_to(root).as_posix(),
                   "sha256": args.segment_sha256}

    if args.action in {"guard", "owner"}:
        result = (mh.guard if args.action == "guard" else mh.run)(settings, spec_ref, root=root)
        print(json.dumps({"task": "T83", "operation_id": args.operation,
                          "action": args.action, "status": result.get("status")}), flush=True)
        return 0 if result.get("status") in (mh.CLOSED | {"closed"}) else 1
    if args.action == "bind":
        print(json.dumps(vr.bind_host(settings, registration_ref, root=root)), flush=True)
        return 0
    if args.action == "_capture":
        vr.capture(settings, registration_ref, segment_ref, root=root, concurrency=4)
        return 0

    # The parent needs only a committed identity to authorize its finally stop.
    # Detailed admission remains in the frozen library and spawned capture.
    registration = vr.checked(registration_ref, root, committed=True)
    if (registration.get("candidate_id") != args.candidate
            or registration.get("operation_id") != args.operation
            or registration.get("kind") != vr.KIND or registration.get("task") != "T83"):
        raise ValueError("No exact continuation authorizes this launch")
    attempt = uuid.uuid4().hex
    receipt = {"task": "T83", "kind": "round3-validation-continuation-launcher",
               "candidate_id": args.candidate, "operation_id": args.operation,
               "attempt_id": attempt, "started_at": datetime.now(UTC).isoformat(),
               "registration_reference": registration_ref, "spec_reference": spec_ref,
               "segment_reference": segment_ref, "automatic_retry": False,
               "capture_complete": False, "cleanup": {"confirmed_absent": False}}
    worker = None
    try:
        spec = mh.load_spec(settings, spec_ref, root=root)
        intent, _ = mh.checked_state(settings, args.operation, root=root)
        if (spec.get("validation_reference") != registration_ref
                or intent.get("spec_reference") != spec_ref):
            raise ValueError("Owner does not match the committed continuation")
        vr.load(registration_ref, root=root, settings=settings)
        vr._segment(registration, segment_ref, root)
        # Stop capture before the owner's cleanup window, retaining 150 seconds
        # for uncertain in-flight requests. The child has SDK timeout 120s.
        timeout = intent["delete_by_epoch"] - time.time() - mh.CLEANUP_MARGIN - 150
        if timeout <= 0:
            raise TimeoutError("No bounded capture window remains")
        child_args = [sys.executable, "-u", str(Path(__file__).resolve()), "_capture",
                      "--root", str(root), "--candidate", args.candidate,
                      "--operation", args.operation, "--env-file", args.env_file,
                      "--registration-sha256", args.registration_sha256,
                      "--spec-sha256", args.spec_sha256,
                      "--segment-sha256", args.segment_sha256]
        local.mkdir(parents=True, exist_ok=True)
        with (local / ("launcher-capture-" + attempt + ".log")).open("x", encoding="utf-8") as output:
            worker = subprocess.Popen(child_args, cwd=root, stdout=output, stderr=subprocess.STDOUT)
            work_until = time.monotonic() + timeout
            while worker.poll() is None:
                if (host_local / "stop.json").exists():
                    raise RuntimeError("External supervisor fenced this capture")
                if time.monotonic() >= work_until:
                    raise subprocess.TimeoutExpired("single_capture", timeout)
                time.sleep(1)
            code = worker.returncode
        receipt["capture_exit_code"] = code
        if code:
            raise RuntimeError("Single capture invocation failed")
        receipt["capture_complete"] = True
    except BaseException as error:
        receipt.update(safe_failure(error, main_root))
    finally:
        # Fence first. Never retry the child, even when its outcome is uncertain.
        try:
            mh.request_stop(args.operation, "continuation_launcher_finished", root=root)
            receipt["stop_requested"] = True
        except BaseException as error:
            receipt["stop_error"] = safe_failure(error, main_root)
        if worker is not None and worker.poll() is None:
            worker.terminate()
            try:
                worker.wait(timeout=10)
            except subprocess.TimeoutExpired:
                worker.kill()
                worker.wait(timeout=10)
            receipt["capture_stopped"] = True
        until = time.monotonic() + 900
        while time.monotonic() < until:
            try:
                intent, state = mh.checked_state(settings, args.operation, root=root)
                owner_closed = not mh.owner_alive(args.operation, root=root)
                admission_closed = not mh.process_alive(args.operation, "admission", root=root)
                guard_closed = not mh.process_alive(args.operation, "guard", root=root)
                guard_state = mh.read(host_public / "guard-state.json") if (host_public / "guard-state.json").is_file() else {}
                if (state.get("status") in mh.CLOSED and state.get("absent_at")
                        and owner_closed and admission_closed and guard_closed
                        and guard_state.get("status") == "closed"
                        and (host_public / "state.json").is_file()
                        and mh.read(host_public / "state.json") == state):
                    receipt["cleanup"] = {"confirmed_absent": True, "owner_lock_released": True,
                        "admission_lock_released": True, "guard_lock_released": True,
                        "guard_closed": True, "status": state["status"], "absent_at": state["absent_at"],
                        "intent": vr.reference(host_public / "intent.json", root),
                        "receipt": vr.reference(host_public / "state.json", root),
                        "guard_receipt": vr.reference(host_public / "guard-state.json", root)}
                    break
            except BaseException as error:
                receipt["cleanup"]["last_error"] = safe_failure(error, main_root)
            time.sleep(5)
        if not receipt["cleanup"]["confirmed_absent"]:
            receipt["cleanup"]["status"] = "cleanup_unconfirmed"
        receipt["status"] = ("complete" if receipt["capture_complete"]
                             and receipt["cleanup"]["confirmed_absent"] else "failed")
        receipt["finished_at"] = datetime.now(UTC).isoformat()
        public_safe(receipt, settings)
        target = public / "lifecycle" / ("launcher-" + attempt + ".json")
        evaluate.write_candidate(target, receipt)
        print(json.dumps({"status": receipt["status"], "candidate_id": args.candidate,
                          "receipt": vr.reference(target, root), "cleanup": receipt["cleanup"]}), flush=True)
    return 0 if receipt["status"] == "complete" else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(json.dumps({"task": "T83", "status": "failed", **safe_failure(error, Path(__file__).resolve().parents[1])}), flush=True)
        raise SystemExit(1) from None
