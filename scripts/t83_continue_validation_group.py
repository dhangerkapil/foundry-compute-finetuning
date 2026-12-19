"""One durable job supervises two unchanged Q86 guard/owner/capture wrappers.

Root commits the registration and spec before launch, then commits each live
intent, binds its segment, and commits that segment. This script creates no
manifest, extends no deadline, and never retries a child or a capture.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from t83_diagnostics import safe_failure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--config-sha256", required=True)
    args = parser.parse_args()
    if not os.environ.get("AZURE_CONFIG_DIR"):
        raise ValueError("The inherited mapped Azure CLI profile is missing")
    main_root = Path(__file__).resolve().parents[1]
    config_path = Path(args.config).resolve()
    if not config_path.is_relative_to(main_root / "outputs/T83"):
        raise ValueError("Group configuration must be in this project's ignored T83 folder")
    raw = config_path.read_bytes()
    config_sha = hashlib.sha256(raw).hexdigest()
    if config_sha != args.config_sha256:
        raise ValueError("Group configuration bytes changed")
    config = json.loads(raw)
    root = Path(config["root"]).resolve()
    if root != main_root and not root.is_relative_to(main_root / "outputs/T83"):
        raise ValueError("Use only this project's main or pinned checkout")
    group = config["group_id"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,38}", group):
        raise ValueError("Use a unique safe group ID")
    sys.path[:0] = [str(root / "harness"), str(root)]
    os.chdir(root)
    from fsi_ft.config import Settings
    from labs.lab00.run_cloud import enabled
    enabled(root)
    from labs.round3 import capture, measurement_host as mh, validation_resume as vr
    if any(not Path(module.__file__).resolve().is_relative_to(root) for module in (capture, mh, vr)):
        raise ValueError("Group imported another checkout")
    rows = config["candidates"]
    if (not isinstance(rows, list) or len(rows) != 2
            or len({row["candidate_id"] for row in rows}) != 2
            or len({row["operation_id"] for row in rows}) != 2):
        raise ValueError("Group needs exactly two distinct candidates and operations")
    directory = root / "outputs/T83/continuation-groups" / group
    directory.mkdir(parents=True, exist_ok=False)
    wrapper = main_root / "scripts/t83_continue_validation_once.py"
    started = time.time()
    hard_end = started + 30 * 60  # Offline preflight only; no children exist yet.
    runtime, handles = [], []
    status = {"task": "T83", "group_id": group, "config_sha256": config_sha,
              "started_at": datetime.now(UTC).isoformat(), "automatic_retry": False,
              "status": "preflight", "candidates": []}

    def persist():
        status["updated_at"] = datetime.now(UTC).isoformat()
        temp = directory / "state.tmp"
        temp.write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")
        temp.replace(directory / "state.json")

    def launch(item, action):
        command = [sys.executable, "-u", str(wrapper), action, "--root", str(root),
                   "--candidate", item["row"]["candidate_id"], "--operation", item["row"]["operation_id"],
                   "--env-file", item["row"]["env_file"],
                   "--registration-sha256", item["row"]["registration_sha256"],
                   "--spec-sha256", item["row"]["spec_sha256"]]
        if action == "capture":
            command += ["--segment-sha256", item["view"]["segment_reference"]["sha256"]]
        output = (directory / (item["row"]["operation_id"] + "-" + action + ".log")).open("x", encoding="utf-8")
        handles.append(output)
        process = subprocess.Popen(command, cwd=root, stdout=output, stderr=subprocess.STDOUT)
        item["children"][action] = process
        item["view"]["children"][action] = {"started": True, "exit_code": None}

    def committed_segment(item):
        path = item["public"] / "segment-plan.json"
        if not path.is_file():
            return None
        observed = path.read_bytes()
        ref = {"path": path.relative_to(root).as_posix(), "sha256": hashlib.sha256(observed).hexdigest()}
        head = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=root,
                              capture_output=True, check=True, timeout=60).stdout.strip().decode("ascii")
        blob = subprocess.run(["git", "show", head + ":" + ref["path"]], cwd=root,
                              capture_output=True, timeout=60)
        if blob.returncode or blob.stdout != observed:
            return None
        if item["row"].get("segment_sha256") not in (None, ref["sha256"]):
            raise ValueError("Committed segment differs from the configured hash")
        vr._segment(item["registration"], ref, root)
        return ref

    try:
        # Finish both offline preflights before either fixed guard clock starts.
        for row in rows:
            settings = Settings.load(capture.env_file_path(row["env_file"], root=root))
            local, public = vr.paths(row["candidate_id"], row["operation_id"], root=root)
            host_local, host_public = mh.paths(row["operation_id"], root=root)
            reg_ref = {"path": (public / "registration.json").relative_to(root).as_posix(),
                       "sha256": row["registration_sha256"]}
            spec_ref = {"path": (host_public / "spec.json").relative_to(root).as_posix(),
                        "sha256": row["spec_sha256"]}
            spec = mh.load_spec(settings, spec_ref, root=root)
            registration = vr.checked(reg_ref, root, committed=True)
            if (spec.get("role") != "validation" or spec.get("candidate_id") != row["candidate_id"]
                    or spec.get("validation_reference") != reg_ref
                    or registration.get("operation_id") != row["operation_id"]
                    or (host_public / "intent.json").exists() or (host_public / "guard-intent.json").exists()
                    or (host_local / "stop.json").exists()):
                raise ValueError("Group requires two fresh exact continuation operations")
            view = {"candidate_id": row["candidate_id"], "operation_id": row["operation_id"],
                    "registration_reference": reg_ref, "spec_reference": spec_ref,
                    "stage": "preflight_complete", "children": {}}
            status["candidates"].append(view)
            runtime.append({"row": row, "settings": settings, "spec": spec, "spec_ref": spec_ref,
                            "registration": registration, "local": local, "public": public,
                            "host_local": host_local, "host_public": host_public,
                            "view": view, "children": {}, "guard_launch": time.time()})
        if time.time() >= hard_end:
            raise TimeoutError("Both offline preflights exceeded their fixed budget")
        longest_lifetime = max(item["spec"]["lifetime_seconds"] for item in runtime)
        startup_grace = max(mh.startup_grace(item["spec"]) for item in runtime)
        # Fix the supervisor horizon once, from explicit committed specs. Its
        # extra time covers child offline startup, original guard grace and
        # final process joins; it never changes a hosting deletion deadline.
        hard_end = time.time() + 900 + startup_grace + longest_lifetime + 2 * mh.CLEANUP_MARGIN + 120 + 60
        status["supervisor_final_until"] = mh.date(hard_end)
        for item in runtime:
            if time.time() + 900 + startup_grace + longest_lifetime + 2 * mh.CLEANUP_MARGIN + 120 >= hard_end:
                raise TimeoutError("Too little supervisor time remains for the unchanged guard horizon")
            launch(item, "guard")
            item["guard_launch"] = time.time()
            item["view"]["stage"] = "guard_starting"
        status["status"] = "running"
        persist()
        next_gate = 0
        while not all(item["view"]["stage"] == "complete" for item in runtime):
            now = time.time()
            if now >= hard_end:
                raise TimeoutError("Supervisor reached its fixed final horizon")
            if now >= next_gate:
                enabled(root)
                next_gate = now + 30
            for item in runtime:
                view, children = item["view"], item["children"]
                for action, process in children.items():
                    code = process.poll()
                    view["children"][action]["exit_code"] = code
                    if code is not None and (code != 0 or action != "capture" and "capture" not in children):
                        raise RuntimeError("A group child stopped before successful capture cleanup")
                stage = view["stage"]
                if stage == "guard_starting":
                    if now > item["guard_launch"] + 900:
                        raise TimeoutError("Guard did not finish offline admission within the supervisor budget")
                    if ((item["host_public"] / "guard-intent.json").is_file()
                            and (item["host_local"] / "guard-state.json").is_file()):
                        mh.guard_ready(item["spec"], item["spec_ref"], root=root, admission=True)
                        launch(item, "owner")
                        view["stage"] = "owner_starting"
                elif stage in {"owner_starting", "awaiting_committed_segment"}:
                    if (item["host_public"] / "intent.json").is_file():
                        intent, state = mh.checked_state(item["settings"], item["row"]["operation_id"], root=root)
                        view["intent_reference"] = vr.reference(item["host_public"] / "intent.json", root)
                        view["delete_by"] = intent["delete_by"]
                        if now >= intent["delete_by_epoch"] - mh.CLEANUP_MARGIN - 150:
                            raise TimeoutError("Committed segment did not arrive within the fixed capture window")
                        if state.get("status") == "ready" and mh.owner_alive(item["row"]["operation_id"], root=root):
                            view["stage"] = "awaiting_committed_segment"
                            segment = committed_segment(item)
                            if segment is not None:
                                view["segment_reference"] = segment
                                launch(item, "capture")
                                view["stage"] = "capturing"
                    elif now > item["guard_launch"] + 1200:
                        raise TimeoutError("Owner never published its bounded intent")
                elif stage == "capturing" and children["capture"].poll() == 0:
                    view["stage"] = "complete"
            persist()
            time.sleep(2)
        status["status"] = "complete"
    except BaseException as error:
        status.update(status="failed", **safe_failure(error, main_root))
    finally:
        # A sibling failure fences both operations. Existing owners/guards keep
        # their original cleanup authority and fixed horizons; nothing restarts.
        for item in runtime:
            try:
                mh.request_stop(item["row"]["operation_id"], "continuation_group_finished", root=root)
                item["view"]["stop_requested"] = True
            except BaseException as error:
                item["view"]["stop_error"] = safe_failure(error, main_root)
        join_until = min(hard_end, time.time() + 900)
        for item in runtime:
            path = item["host_public"] / "guard-intent.json"
            if path.is_file():
                # Keep an independent guard alive through its existing horizon
                # if early cleanup is not yet confirmed; no horizon is extended.
                join_until = min(hard_end, max(join_until, mh.read(path)["final_until_epoch"] + 120))
        while any(p.poll() is None for item in runtime for p in item["children"].values()) and time.time() < join_until:
            for item in runtime:
                for action, process in item["children"].items():
                    item["view"]["children"][action]["exit_code"] = process.poll()
            persist()
            time.sleep(2)
        for item in runtime:
            for action, process in item["children"].items():
                if process.poll() is None:
                    status["status"] = "failed"
                    item["view"]["children"][action]["forced_stop_after_fixed_horizon"] = True
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=10)
                item["view"]["children"][action]["exit_code"] = process.returncode
                if process.returncode != 0:
                    status["status"] = "failed"
            item["view"]["children_joined"] = all(p.poll() is not None for p in item["children"].values())
        for output in handles:
            output.close()
        status["finished_at"] = datetime.now(UTC).isoformat()
        persist()
        print(json.dumps({"task": "T83", "group_id": group, "status": status["status"],
                          "state": (directory / "state.json").relative_to(root).as_posix()}), flush=True)
    return 0 if status["status"] == "complete" else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(json.dumps({"task": "T83", "status": "failed", **safe_failure(error, Path(__file__).resolve().parents[1])}), flush=True)
        raise SystemExit(1) from None
