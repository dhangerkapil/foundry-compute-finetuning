"""Finite expiry owner for the twelve initial round-3 training admissions.

Run through an AgentBus durable job carrying the mapped process environment,
after all twelve admissions exist and at least 61 seconds after the newest
intent timestamp. The frozen maximum deadline plus 60 seconds must fit in a
24-hour durable job. This process is not a recurring monitor or an admission
worker. Restarting it cannot add jobs or extend any deadline.

    python -m labs.round3.guard

Normal state and failures are written only below outputs/round3/training-guard.
train.expire writes public receipts only for consequential cancellations. The
guard stops scheduling work at its immutable horizon. An already executing
train.expire HTTP request retains that helper's 120-second transport timeout.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import UTC, datetime
import math
import os
from pathlib import Path
import time

from fsi_ft import jobs
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save
from labs.round2.model_identity import training_model_matches
from labs.round3 import train

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "outputs/round3/training-guard"
SOURCES = ("labs/round3/guard.py", "labs/round3/train.py", "harness/fsi_ft/jobs.py",
           "labs/round2/model_identity.py", "labs/round2/scoped_host.py")
MAX_PROCESS_SECONDS = 24 * 3600
FINAL_MARGIN_SECONDS = 60


def date(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat()


@contextmanager
def lock():
    """A guard-only OS lock; it never takes the long-running collector lock."""
    LOCAL.mkdir(parents=True, exist_ok=True)
    with (LOCAL / "owner.lock").open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b"0")
            handle.flush()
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


def discover():
    return {path.parent.name for path in (train.PUBLIC / "training").glob("*/submit.json")}


def exact_scope(settings):
    expected = {train.candidate_id(pack, epoch) for pack in train.PACKS for epoch in (1, 2, 3)}
    if discover() != expected:
        raise ValueError("Guard requires exactly the twelve initial round-3 admissions")
    scope, job_ids, registrations = {}, set(), set()
    for cid in sorted(expected):
        admission = train.checked_admission(settings, cid)
        job_id = admission["response"]["id"]
        if job_id in job_ids:
            raise ValueError("Two candidates name the same training job")
        job_ids.add(job_id)
        registrations.add(admission["preregistration_sha256"])
        deadline = datetime.fromisoformat(train._deadline(admission["created_at"]))
        if deadline.tzinfo is None:
            raise ValueError("Training deadline must have an explicit time zone")
        public = train.PUBLIC / "training" / cid
        local = train.LOCAL / "training" / cid
        scope[cid] = {"job_id": job_id, "delete_by": deadline.isoformat(),
                      "delete_by_epoch": deadline.timestamp(),
                      "admission_sha256": hash_file(public / "submit.json"),
                      "intent_sha256": hash_file(public / "intent.json"),
                      "journal_sha256": hash_file(local / "job.json")}
    if len(registrations) != 1:
        raise ValueError("Initial training batch does not share one registration")
    return scope, registrations.pop()


def freeze(settings, *, now=None):
    """Freeze or resume one immutable batch; no cloud requests."""
    now = time.time() if now is None else now
    if type(now) not in (int, float) or not math.isfinite(now):
        raise ValueError("Guard clock must be finite")
    scope, registration = exact_scope(settings)
    sources = {name: hash_file(ROOT / name) for name in SOURCES}
    path = LOCAL / "plan.json"
    if path.exists():
        plan = train.read(path)
        if (plan.get("task") != "T83" or plan.get("account_sha256") != train.account_hash(settings)
                or plan.get("scope") != scope or plan.get("source_hashes") != sources
                or plan.get("preregistration_sha256") != registration
                or plan.get("plan_sha256") != canonical_hash({k: v for k, v in plan.items() if k != "plan_sha256"})):
            raise ValueError("Frozen training guard scope, sources or account changed")
    else:
        until = max(item["delete_by_epoch"] for item in scope.values()) + FINAL_MARGIN_SECONDS
        if not 0 < until - now < MAX_PROCESS_SECONDS:
            raise ValueError("Guard horizon must fit within 24 hours; launch at least 61 seconds after the newest intent")
        plan = {"schema_version": 1, "task": "T83", "created_at": date(now),
                "created_epoch": now, "account_sha256": train.account_hash(settings),
                "preregistration_sha256": registration, "scope": scope, "source_hashes": sources,
                "until_epoch": until, "until": date(until), "admission_authority": False}
        plan["plan_sha256"] = canonical_hash(plan)
        train.write_once(path, plan)
    wanted_until = max(item["delete_by_epoch"] for item in scope.values()) + FINAL_MARGIN_SECONDS
    if (plan.get("until_epoch") != wanted_until or plan.get("until") != date(wanted_until)
            or not 0 < plan["until_epoch"] - plan["created_epoch"] < MAX_PROCESS_SECONDS):
        raise ValueError("Guard deadline differs from the frozen training batch")
    return plan


def check_scope(settings, plan):
    scope, registration = exact_scope(settings)
    if (scope != plan["scope"] or registration != plan["preregistration_sha256"]
            or train.account_hash(settings) != plan["account_sha256"]
            or any(hash_file(ROOT / name) != expected for name, expected in plan["source_hashes"].items())):
        raise ValueError("Frozen guard scope changed; no expiry action is allowed")


def checked_get(settings, cid, client):
    admission = train.checked_admission(settings, cid)
    original = admission["response"]
    observed = jobs.get_job(settings, original["id"], client=client)
    if (any(observed.get(key) != original.get(key) for key in
            ("id", "training_file", "validation_file", "created_at", "suffix"))
            or not training_model_matches("gpt-oss-20b", original.get("model"), observed.get("model"))
            or not isinstance(observed.get("status"), str)):
        raise ValueError("Observed training job differs from the frozen admission")
    return {key: observed.get(key) for key in
            ("id", "status", "model", "training_file", "validation_file", "created_at", "suffix")}


def error_receipt(error, *, phase, now, cid=None):
    status = getattr(error, "status_code", None)
    value = {"task": "T83", "at": date(now), "phase": phase, "candidate_id": cid,
             "error_type": type(error).__name__, "http_status": status if type(status) is int else None,
             "admission_authority": False}
    save(LOCAL / "errors" / (str(time.time_ns()) + ".json"), value)
    return value


def run(settings, *, poll_seconds=60, clock=time.time, sleep=time.sleep, expirer=None):
    if type(poll_seconds) not in (int, float) or not math.isfinite(poll_seconds) or not 0 < poll_seconds <= 60:
        raise ValueError("Guard polling must be positive and at most 60 seconds")
    enabled(ROOT)
    expirer = train.expire if expirer is None else expirer
    with lock():
        plan = freeze(settings, now=clock())
        terminal, observed = set(), {}
        with train.client_for(settings) as client:
            while True:
                enabled(ROOT)
                check_scope(settings, plan)
                errors = []
                if clock() >= plan["until_epoch"]:
                    state = {"task": "T83", "at": date(clock()), "status": "deadline_reached",
                             "plan_sha256": plan["plan_sha256"], "until": plan["until"],
                             "verified_terminal_n": len(terminal), "jobs": observed,
                             "remaining": sorted(set(plan["scope"]) - terminal), "admission_authority": False}
                    save(LOCAL / "state.json", state)
                    return state
                def expire_due():
                    check_scope(settings, plan)
                    try:
                        # Coordinate the short expiry action with M4, while
                        # keeping the long collector's separate lock untouched.
                        with train.lock("expiry"):
                            check_scope(settings, plan)
                            expirer(settings)
                            check_scope(settings, plan)
                    except Exception as error:
                        errors.append(error_receipt(error, phase="expire", now=clock()))

                # Due cancellation precedes the potentially slow twelve GETs.
                # The helper still performs its own identity GET before cancel.
                expired_this_cycle = any(item["delete_by_epoch"] <= clock() and cid not in terminal
                                         for cid, item in plan["scope"].items())
                if expired_this_cycle:
                    expire_due()
                for cid in plan["scope"]:
                    if cid in terminal or clock() >= plan["until_epoch"]:
                        continue
                    try:
                        bounded = client.with_options(timeout=min(30, max(.1, plan["until_epoch"] - clock())),
                                                      max_retries=0)
                        value = checked_get(settings, cid, bounded)
                        observed[cid] = {**value, "observed_at": date(clock())}
                        if value["status"] in jobs.TERMINAL_STATES:
                            terminal.add(cid)
                    except Exception as error:
                        errors.append(error_receipt(error, phase="get", cid=cid, now=clock()))
                status = "done" if len(terminal) == 12 else "guarding"
                # All GETs above bind to the frozen IDs. Cancellation requires
                # another scope check immediately before the existing helper.
                due = any(item["delete_by_epoch"] <= clock() and cid not in terminal
                          for cid, item in plan["scope"].items())
                if status != "done" and due and not expired_this_cycle and clock() < plan["until_epoch"]:
                    expire_due()
                state = {"task": "T83", "at": date(clock()), "status": status,
                         "plan_sha256": plan["plan_sha256"], "until": plan["until"],
                         "verified_terminal_n": len(terminal), "jobs": observed,
                         "remaining": sorted(set(plan["scope"]) - terminal), "errors": errors,
                         "admission_authority": False}
                save(LOCAL / "state.json", state)
                if status == "done":
                    return state
                sleep(min(poll_seconds, max(0, plan["until_epoch"] - clock())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--poll-seconds", type=float, default=60)
    args = parser.parse_args()
    import json
    from fsi_ft.config import Settings
    try:
        enabled(ROOT)
        settings = Settings.load(ROOT / ".env")
        result = run(settings, poll_seconds=args.poll_seconds)
        print(json.dumps({k: v for k, v in result.items() if k not in {"jobs", "errors"}}), flush=True)
        if result["status"] != "done":
            raise SystemExit(2)
    except Exception as error:
        value = error_receipt(error, phase="guard", now=time.time())
        print(json.dumps(value), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
