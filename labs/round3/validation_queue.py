"""A bounded T83 validation batch; local receipts only, no training polling.

    python -m labs.round3.validation_queue

Each invocation admits for at most four hours, owns at most two validate_one
children, and ends within eight hours twenty minutes. At observed pacing this
slice may admit only four candidates; start another explicit batch for those
never admitted. Shared immutable candidate intents prevent automatic retries,
including after an uncertain process launch. Queue state and child logs stay
under outputs; invocation plans, launch intents and final receipts are public.
Direct hosts also occupy a slot until matching terminal receipts prove absence.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid

from . import validate_one as v

ROOT = v.ROOT
ADMISSION_SECONDS = 4 * 3600
MAX_SECONDS = 500 * 60
MAX_CHILDREN = 2
POLL_SECONDS = 15
STOP_GRACE = v.CLEANUP_WAIT + 60
SHUTDOWN_MARGIN = 90
SOURCES = (*v.SOURCES, "labs/round3/validation_queue.py")
CANDIDATES = tuple(v.train.candidate_id(pack, epoch) for epoch in (1, 2, 3) for pack in v.train.PACKS)


def unclosed_host(settings, cid):
    """Count direct hosting too; an exited process is not an absence receipt."""
    local, public = v.host.paths(cid)
    if v.host.owner_alive(cid):
        return True
    if not (public / "intent.json").exists():
        return any(local.glob("*.json"))
    try:
        _, state = v.host.checked_state(settings, cid)
        published = v.host.read(public / "state.json")
        never_created = (state.get("status") == "never_created"
                         and state.get("put_dispatched") is False and not state.get("created_at"))
        observed_closed = state.get("status") in {"deleted", "already_absent"} and bool(state.get("created_at"))
        return not (published == state and state.get("absent_at") and (never_created or observed_closed)
                    and not v.host.owner_alive(cid))
    except (OSError, ValueError, KeyError, TypeError):
        return True


def probe(settings, cid, root):
    """Only successful terminal files can authorize host.checked_model."""
    local, public = v.host.paths(cid)
    if ((public / "intent.json").exists() or any(local.glob("*.json")) or v.host.owner_alive(cid)
            or any((root / "evidence/round3/validation" / cid).rglob("*.json"))):
        return {"status": "prior_validation"}, None
    directory = root / "evidence/round3/training" / cid
    if not all((directory / name).is_file() for name in ("status.json", "summary.json")):
        return {"status": "waiting_for_terminal_summary"}, None
    status, summary = (v.host.read(directory / name) for name in ("status.json", "summary.json"))
    if status.get("status") in {"failed", "cancelled", "canceled"} and summary.get("status") == status["status"]:
        return {"status": "training_failed", "training_status": v.reference(directory / "status.json", root)}, None
    if status.get("status") != "succeeded" or summary.get("status") != "succeeded":
        return {"status": "waiting_for_terminal_summary"}, None
    lineage = v.host.checked_model(settings, cid)
    return {"status": "ready"}, lineage


def request_stop(cid, worker):
    if worker.get("stop_at") is not None:
        return
    v.save(v.host.paths(cid)[0] / "stop.json", {"task": "T83", "at": v.host.date(time.time()),
                                               "reason": "validation_queue_stopping"})
    worker["stop_at"] = time.monotonic()


def terminate_tree(process):
    """Only an owned Popen handle, never a PID recovered from a stale journal."""
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=False)
    else:
        os.killpg(process.pid, signal.SIGKILL)
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        raise TimeoutError("Owned validation process tree has not stopped") from None


def child_receipt(cid, intent, worker, root):
    result = {"task": "T83", "candidate_id": cid, "status": "uncertain",
              "exit_code": worker["process"].poll(), "cleanup_confirmed": False,
              "launch_intent_sha256": v.canonical_hash(intent), "finished_at": v.host.date(time.time()),
              "stop_requested": worker.get("stop_at") is not None}
    paths = list((root / "evidence/round3/validation" / cid / "lifecycle").glob("*.json"))
    if len(paths) == 1:
        value = v.host.read(paths[0])
        result["lifecycle_receipt"] = v.reference(paths[0], root)
        if value.get("task") == "T83" and value.get("candidate_id") == cid:
            result["cleanup_confirmed"] = value.get("cleanup", {}).get("confirmed_absent") is True
            if value.get("status") == "failed":
                result["status"] = "failed"
            elif (result["exit_code"] == 0 and value.get("status") == "complete"
                  and value.get("binding", {}).get("lineage") == intent["lineage"]
                  and result["cleanup_confirmed"]
                  and [s.get("status") for s in value.get("samples", [])] == ["complete", "complete"]):
                result["status"] = "validated"
    return result


def run(settings, *, root=ROOT):
    v.enabled(root)
    local, public = root / "outputs/round3/validation-queue", root / "evidence/round3/validation-queue"
    with v.lock(local / "queue.lock"):
        started, now = time.time(), time.monotonic()
        admit_until, finish_by = now + ADMISSION_SECONDS, now + MAX_SECONDS
        queue_id = uuid.uuid4().hex
        hashes = {name: v.hash_file(root / name) for name in SOURCES}
        commits = {name: v.train.committed_bytes(root / name) for name in SOURCES}
        v.unchanged(root, hashes)
        plan = {"task": "T83", "queue_id": queue_id, "started_at": v.host.date(started),
            "admit_until": v.host.date(started + ADMISSION_SECONDS),
            "finish_by": v.host.date(started + MAX_SECONDS), "maximum_children": MAX_CHILDREN,
            "worker_maximum_seconds": v.MAX_RUNTIME, "source_hashes": hashes,
            "implementation_commits": commits}
        v.evaluate.write_candidate(public / "runs" / (queue_id + "-intent.json"), plan)
        states, children, failures, halt = {}, {}, [], None

        def occupied_unknown_slots():
            # A crashed queue may have left a child alive, and an exited child
            # may have left its paid host alive. Neither is proof of absence.
            # Never adopt a stale PID or release that slot without cleanup proof.
            count = 0
            for cid in CANDIDATES:
                if cid in children:
                    continue
                queue_uncertain = False
                if (public / cid / "intent.json").exists():
                    path = public / cid / "receipt.json"
                    receipt = v.host.read(path) if path.exists() else {}
                    queue_uncertain = receipt.get("exit_code") is None or receipt.get("cleanup_confirmed") is not True
                if queue_uncertain or unclosed_host(settings, cid):
                    count += 1
            return count

        def reap(cid):
            worker = children.pop(cid)
            worker["log"].close()
            try:
                value = child_receipt(cid, worker["intent"], worker, root)
            except Exception as error:
                value = {"task": "T83", "candidate_id": cid, "status": "uncertain",
                         "cleanup_confirmed": False, **v.failure("child_receipt", error)}
            v.public_safe(value, settings)
            v.evaluate.write_candidate(public / cid / "receipt.json", value)
            states[cid] = value

        try:
            while time.monotonic() < finish_by - SHUTDOWN_MARGIN:
                try:
                    v.enabled(root)
                    v.unchanged(root, hashes)
                except BaseException as error:
                    if halt is None:
                        halt = "source_or_enable_check_failed"
                        failures.append(v.failure(halt, error))
                for cid, worker in list(children.items()):
                    if worker["process"].poll() is not None:
                        reap(cid)
                        continue
                    if halt or time.monotonic() >= worker["deadline"] - STOP_GRACE:
                        request_stop(cid, worker)
                    stop_limit = worker["stop_at"] + STOP_GRACE if worker.get("stop_at") else float("inf")
                    if time.monotonic() >= min(worker["deadline"], stop_limit):
                        terminate_tree(worker["process"])
                        reap(cid)
                if not halt and time.monotonic() < admit_until:
                    for cid in CANDIDATES:
                        if cid in children:
                            continue
                        intent_path = public / cid / "intent.json"
                        if intent_path.exists():
                            receipt_path = public / cid / "receipt.json"
                            states[cid] = (v.host.read(receipt_path) if receipt_path.exists()
                                           else {"status": "uncertain_prior_launch"})
                            continue
                        try:
                            states[cid], lineage = probe(settings, cid, root)
                        except Exception as error:
                            states[cid] = {"status": "not_admitted", **v.failure("training_receipt", error)}
                            continue
                        if (lineage is None or len(children) + occupied_unknown_slots() >= MAX_CHILDREN
                                or time.monotonic() >= admit_until):
                            continue
                        v.enabled(root)
                        v.unchanged(root, hashes)
                        if time.monotonic() >= admit_until:
                            break
                        intent = {"task": "T83", "candidate_id": cid, "queue_id": queue_id,
                            "launched_at": v.host.date(time.time()), "lineage": lineage,
                            "queue_plan_sha256": v.canonical_hash(plan)}
                        v.evaluate.write_candidate(intent_path, intent)
                        log = (local / (cid + ".log")).open("ab")
                        try:
                            process = subprocess.Popen([sys.executable, "-m", "labs.round3.validate_one",
                                "--candidate", cid], cwd=root, stdout=log, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                                start_new_session=os.name != "nt")
                        except BaseException as error:
                            log.close()
                            states[cid] = {"task": "T83", "candidate_id": cid, "status": "uncertain_launch",
                                           "exit_code": None, "cleanup_confirmed": False, **v.failure("launch", error)}
                            v.evaluate.write_candidate(public / cid / "receipt.json", states[cid])
                            request_stop(cid, {})
                            continue
                        children[cid] = {"process": process, "log": log, "intent": intent,
                                         "deadline": time.monotonic() + v.MAX_RUNTIME}
                        states[cid] = {"status": "running", "pid": process.pid, "queue_id": queue_id}
                v.save(local / "state.json", {"queue_id": queue_id, "candidates": states, "halt": halt})
                finished = {"validated", "failed", "uncertain", "uncertain_launch", "uncertain_prior_launch",
                            "training_failed", "prior_validation"}
                if not children and (halt or time.monotonic() >= admit_until
                        or all(states.get(cid, {}).get("status") in finished for cid in CANDIDATES)):
                    break
                time.sleep(min(POLL_SECONDS, max(0., finish_by - SHUTDOWN_MARGIN - time.monotonic())))
        except BaseException as error:
            failures.append(v.failure("queue", error))
            halt = "queue_failed"
        finally:
            # Preserve host.run as the only delete owner, then bound the process tree.
            for cid, worker in children.items():
                try:
                    request_stop(cid, worker)
                except BaseException as error:
                    failures.append(v.failure("request_stop", error))
            until = min(finish_by - SHUTDOWN_MARGIN, time.monotonic() + STOP_GRACE)
            while children and time.monotonic() < until:
                for cid, worker in list(children.items()):
                    if worker["process"].poll() is not None:
                        reap(cid)
                if children:
                    time.sleep(min(1., max(0., until - time.monotonic())))
            for cid, worker in list(children.items()):
                try:
                    terminate_tree(worker["process"])
                except BaseException as error:
                    failures.append(v.failure("terminate_owned_child", error))
                reap(cid)
            result = {"task": "T83", "queue_id": queue_id, "status": "stopped" if halt else "finished",
                "halt": halt, "failures": failures, "candidates": states,
                "finished_at": v.host.date(time.time()), "elapsed_seconds": time.monotonic() - now,
                "remaining_candidates_need_an_explicit_follow_on_queue": True}
            # PIDs belong only in ignored live state, never in the public receipt.
            for state in result["candidates"].values():
                state.pop("pid", None)
            v.save(local / "state.json", result)
            v.public_safe(result, settings)
            v.evaluate.write_candidate(public / "runs" / (queue_id + "-receipt.json"), result)
        return result


def main():
    try:
        result = run(v.Settings.load(ROOT / ".env"))
        print(json.dumps({key: result[key] for key in ("queue_id", "status", "halt", "failures")}), flush=True)
        raise SystemExit(0 if result["status"] == "finished" else 1)
    except Exception as error:
        print(json.dumps({"status": "failed", **v.failure("queue_entry", error)}), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
