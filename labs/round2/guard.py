"""Independent exact-job T78 watchdog. Never uploads or submits training.

Run ``watch`` in bounded durable process windows. BuildCoordinator currently caps a
job at 24 hours; existing longer job lifetimes also need scheduled safety.
Only admitted job IDs and recorded local POST responses can be guarded. A
pending POST with no returned ID raises an alert; it is never blindly repeated.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import UTC, datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time

from fsi_ft import jobs
from fsi_ft.config import Settings
from labs.lab00.run_cloud import enabled, safe, save, stamp
from labs.lab01.live import account_hash, client_for
from labs.round2 import training_deadline

ROOT = Path(__file__).resolve().parents[2]
MAX_WATCH_SECONDS = training_deadline.WATCH_HOURS * 3600
FRESH_SECONDS = 90
SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def recipe_hash(root=ROOT):
    return hashlib.sha256((root / "evidence/round2/recipe.json").read_bytes()).hexdigest()


def error_info(error):
    status = getattr(error, "status_code", None)
    return {"type": type(error).__name__, "status_code": status if type(status) is int else None}


def _identity(cid, intent, response, expected_recipe, expected_account, *, root, spec):
    if intent.get("recipe_sha256") != expected_recipe or intent.get("account_sha256") != expected_account:
        raise ValueError("Admission recipe/account binding differs from this guard")
    job_id = response.get("id")
    if not isinstance(job_id, str) or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", job_id):
        raise ValueError("Admission omitted an exact fine-tuning job ID")
    train, val = intent.get("training_file"), intent.get("validation_file")
    if (not isinstance(train, str) or not re.fullmatch(r"file-[A-Za-z0-9_-]+", train)
            or not isinstance(val, str) or not re.fullmatch(r"file-[A-Za-z0-9_-]+", val) or train == val):
        raise ValueError("Admission omitted distinct exact training and validation file IDs")
    for key, expected in (("training_file", train), ("validation_file", val)):
        if response.get(key) is not None and response[key] != expected:
            raise ValueError("Returned job differs from its admission file binding")
    created = response.get("created_at")
    if type(created) not in (int, float) or not math.isfinite(created) or created <= 0:
        raise ValueError("Admission omitted the service creation time")
    lifecycle = training_deadline.freeze(root, cid, intent, response, spec)
    return {"candidate_id": cid, "id": job_id, "training_file": train, "validation_file": val,
            "account_sha256": expected_account, "recipe_sha256": expected_recipe,
            "created_at": created, "cancel_at_epoch": lifecycle["cancel_at_epoch"],
            "lifecycle": lifecycle}


def discover(settings, expected_recipe, *, root=ROOT):
    """Read only this task's exact admission and one-POST journals."""
    public, local = root / "evidence/round2/training", root / "outputs/round2/training"
    found, alerts = {}, []
    expected_account = account_hash(settings)
    endpoint = hashlib.sha256(settings.openai_endpoint.encode()).hexdigest()
    spec = read(root / "evidence/round2/recipe.json")
    if recipe_hash(root) != expected_recipe:
        raise ValueError("Guard discovery recipe changed")

    def admit(cid, intent, response, source):
        value = _identity(cid, intent, response, expected_recipe, expected_account, root=root, spec=spec)
        old = found.get(value["id"])
        if old and old != value:
            raise ValueError("Conflicting identities for one returned job ID")
        found[value["id"]] = value

    for path in sorted(public.glob("*/submit.json")):
        try:
            if not path.resolve().is_relative_to(root.resolve()):
                raise ValueError("Admission path left this repository")
            value = read(path)
            admit(path.parent.name, value, value["response"], path)
        except Exception as error:
            alerts.append({"candidate_id": path.parent.name, "source": "public_admission",
                           "error": error_info(error)})
    for path in sorted(local.glob("*/job.json")):
        cid = path.parent.name
        try:
            if not path.resolve().is_relative_to(root.resolve()):
                raise ValueError("Journal path left this repository")
            value = read(path)
            contract = value.get("contract", {})
            if contract.get("endpoint_sha256") != endpoint:
                raise ValueError("Recorded POST belongs to another endpoint")
            if value.get("status") == "pending":
                alerts.append({"candidate_id": cid, "source": "local_post_journal",
                               "error": {"type": "UnknownTrainingPostOutcome"},
                               "action": "Reconcile the existing POST; never submit it again blindly"})
            elif value.get("status") == "recorded":
                intent = read(public / cid / "intent.json")
                if any(contract.get(k) != intent.get(k) for k in ("training_file", "validation_file")):
                    raise ValueError("Recorded POST differs from its pre-submission intent")
                admit(cid, intent, value["response"], path)
        except Exception as error:
            alerts.append({"candidate_id": cid, "source": "local_post_journal",
                           "error": error_info(error)})
    return found, alerts


def check_job(settings, identity, client, *, now, root=ROOT):
    """GET one exact job; cancel only that matching job at its creation-bound cap."""
    result = jobs.get_job(settings, identity["id"], client=client)
    for key in ("id", "training_file", "validation_file", "created_at"):
        if result.get(key) != identity[key]:
            raise ValueError("Live job differs from its pinned " + key)
    status = result.get("status")
    if not isinstance(status, str) or not status:
        raise ValueError("Live job omitted status")
    folder = root / "evidence/round2/training" / identity["candidate_id"]
    # Live poll timestamps are operational state, never tracked evidence.
    local = root / "outputs/round2/training" / identity["candidate_id"]
    save(local / "guard-status.json", {"at": stamp(), "identity": identity, "response": result}, settings)
    snapshot = folder / "guard-status.json"
    previous = read(snapshot) if snapshot.exists() else {}
    if previous.get("identity") != safe(identity, settings) or previous.get("response", {}).get("status") != status:
        save(snapshot, {"identity": identity, "response": result}, settings)
    observation = {"id": identity["id"], "candidate_id": identity["candidate_id"], "status": status,
                   "created_at": identity["created_at"], "cancel_at_epoch": identity["cancel_at_epoch"],
                   "checked_at_epoch": now}
    marker = folder / "operational-cancellation.json"
    if marker.exists():
        prior = read(marker)
        if prior.get("identity") != identity or prior.get("kind") != "training_deadline":
            raise ValueError("Operational cancellation belongs to another identity")
        observation.update(operational_interruption=True, cancellation_journal_status=prior["status"],
                           action="GET-only reconciliation; do not repeat a potentially sent cancellation")
        return observation
    if status not in jobs.TERMINAL_STATES and now >= identity["cancel_at_epoch"]:
        pending = {"at": stamp(), "kind": "training_deadline", "candidate_id": identity["candidate_id"],
                   "job_id": identity["id"], "recipe_sha256": identity["recipe_sha256"], "identity": identity,
                   "status": "dispatch_may_have_been_sent", "observed_status_before_cancel": status,
                   "reason": "Frozen size-based queue and training deadline reached; operational interruption, not model failure"}
        with marker.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(pending, handle, indent=2); handle.write("\n"); handle.flush(); os.fsync(handle.fileno())
        cancellation = jobs.cancel_job(settings, identity["id"], client=client)
        if cancellation.get("id") != identity["id"]:
            raise ValueError("Cancellation response named a different job")
        receipt = {**pending, "completed_at": stamp(), "status": "recorded", "response": cancellation}
        save(marker, receipt, settings)
        save(folder / ("guard-cancel-" + str(time.time_ns()) + ".json"), receipt, settings)
        observation["cancel_requested"] = True
        observation["operational_interruption"] = True
        observation["cancel_response_status"] = cancellation.get("status")
        summary_path = root / "evidence/round2/guard-cancellations.json"
        summary = read(summary_path) if summary_path.exists() else {"task": "T78", "attempts": []}
        summary["attempts"].append({"at": receipt["at"], "candidate_id": identity["candidate_id"],
                                    "job_id": identity["id"], "status": cancellation.get("status"),
                                    "kind": "training_deadline"})
        save(summary_path, summary, settings)
    return observation


@contextmanager
def guard_lock(root):
    path = root / "outputs/round2/guard.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b"0"); handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def watch(settings, expected_recipe, *, root=ROOT, **kwargs):
    """One process owns the guard receipt; an interrupted process frees the lock."""
    with guard_lock(root):
        return _watch(settings, expected_recipe, root=root, **kwargs)


def _watch(settings, expected_recipe, *, root=ROOT, timeout_hours=training_deadline.WATCH_HOURS, poll_seconds=30,
          client=None, clock=time.time, sleep=time.sleep, max_cycles=None):
    """Keep protecting known jobs through read failures and recipe drift."""
    if (type(timeout_hours) not in (int, float) or not math.isfinite(timeout_hours)
            or not 0 < timeout_hours <= training_deadline.WATCH_HOURS or not 1 <= poll_seconds <= 45):
        raise ValueError("Guard requires at most 49 hours and a poll interval of 1 to 45 seconds")
    enabled()
    if recipe_hash(root) != expected_recipe:
        raise ValueError("Guard startup recipe hash differs")
    started, known, observations = clock(), {}, {}
    deadline = started + timeout_hours * 3600
    recipe_matches, cycle_verified, alerts, errors = True, False, [], []
    guard_path = root / "outputs/round2/guard.json"

    def heartbeat(status="running"):
        now = clock()
        valid_until = min(now + FRESH_SECONDS, deadline)
        receipt = {"task": "T78", "status": status, "at": datetime.fromtimestamp(now, UTC).isoformat(),
                   "valid_until": datetime.fromtimestamp(valid_until, UTC).isoformat(),
                   "valid_until_epoch": valid_until, "recipe_sha256": expected_recipe,
                   "source_sha256": SOURCE_SHA256, "account_sha256": account_hash(settings),
                    "deadline_source_sha256": training_deadline.SOURCE_SHA256,
                   "started_at_epoch": started, "deadline_epoch": deadline,
                   "ready_for_admission": status == "running" and cycle_verified and recipe_matches and not alerts and not errors,
                   "jobs": observations, "known_job_ids": sorted(known), "alerts": alerts, "errors": errors}
        save(guard_path, receipt, settings)
        return receipt

    owned = client is None
    client = client or client_for(settings)
    if hasattr(client, "with_options"):
        client = client.with_options(max_retries=0, timeout=30)
    cycles = 0
    try:
        while clock() < deadline:
            enabled()
            cycle_verified = False
            errors, alerts = [], []
            try:
                recipe_matches = recipe_hash(root) == expected_recipe
                if recipe_matches:
                    discovered, alerts = discover(settings, expected_recipe, root=root)
                    for job_id, value in discovered.items():
                        if job_id in known and known[job_id] != value:
                            alerts.append({"job_id": job_id, "error": {"type": "ChangedAdmissionIdentity"}})
                        else:
                            known[job_id] = value
                else:
                    alerts.append({"error": {"type": "RecipeChanged"},
                                   "action": "New admissions disabled; existing pinned jobs remain guarded"})
            except Exception as error:
                recipe_matches = False
                errors.append({"stage": "discovery", **error_info(error)})
            heartbeat()
            for job_id, identity in sorted(known.items()):
                enabled()
                heartbeat()
                try:
                    observations[job_id] = check_job(settings, identity, client, now=clock(), root=root)
                except Exception as error:
                    errors.append({"job_id": job_id, "stage": "status_or_cancel", **error_info(error)})
                heartbeat()
            cycle_verified = True
            heartbeat()
            cycles += 1
            if max_cycles is not None and cycles >= max_cycles:
                return heartbeat("stopped")
            remaining = deadline - clock()
            if remaining > 0:
                sleep(min(poll_seconds, remaining))
        return heartbeat("expired")
    except BaseException:
        heartbeat("stopped")
        raise
    finally:
        if owned:
            client.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["watch"])
    parser.add_argument("--recipe-sha256", required=True)
    parser.add_argument("--timeout-hours", type=float, default=training_deadline.WATCH_HOURS)
    parser.add_argument("--poll-seconds", type=float, default=30)
    args = parser.parse_args(argv)
    enabled()
    result = watch(Settings.load(ROOT / ".env"), args.recipe_sha256,
                   timeout_hours=args.timeout_hours, poll_seconds=args.poll_seconds)
    print(json.dumps({"status": result["status"], "known_job_ids": result["known_job_ids"]}), flush=True)


if __name__ == "__main__":
    main()
