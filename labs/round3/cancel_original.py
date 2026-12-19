"""One-time, lead-authorized cancellation of the twelve original T83 jobs.

Run as an AgentBus durable job after the amendment and this source are committed:
    python -m labs.round3.cancel_original

No admissions, collection, input changes or deadline extensions occur here.
The original collector owns terminal evidence. A cancellation intent is saved
before its only POST; lost responses permit GET reconciliation, never replay.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import time

from fsi_ft import jobs
from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from labs.round2.model_identity import training_model_matches
from . import guard, train

ROOT = Path(__file__).resolve().parents[2]
AMENDMENT = ROOT / "evidence/round3/recovery/bs1-r1/amendment.json"
PUBLIC = AMENDMENT.parent / "original-cancellation"
LOCAL = ROOT / "outputs/round3/recovery/bs1-r1/original-cancellation"
SOURCES = ("labs/round3/cancel_original.py", *guard.SOURCES)
MAX_SECONDS = 30 * 60
TERMINAL = jobs.TERMINAL_STATES | {"canceled"}
IDENTITY_FIELDS = ("id", "model", "training_file", "validation_file", "created_at", "suffix")


def epoch(value):
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if moment.tzinfo is None:
        raise ValueError("Cancellation timestamps require an explicit time zone")
    return moment.timestamp()


def authorize(settings):
    """Offline checks: committed decision, source bytes and unchanged original scope."""
    if not (guard.LOCAL / "plan.json").is_file():
        raise ValueError("The original frozen guard must already exist")
    source_hashes = {name: hash_file(ROOT / name) for name in SOURCES}
    commits = {name: train.committed_bytes(ROOT / name) for name in SOURCES}
    amendment_hash = hash_file(AMENDMENT)
    amendment_commit = train.committed_bytes(AMENDMENT)
    value, plan = train.read(AMENDMENT), guard.freeze(settings)
    created, until = epoch(value["created_at"]), epoch(value["cancel_by"])
    wanted = {item["job_id"] for item in plan["scope"].values()}
    ids = value.get("original_job_ids")
    if (value.get("task") != "T83" or value.get("action") != "cancel_original_grid"
            or value.get("decision", {}).get("by") != "copilot"
            or value.get("decision", {}).get("question_id") != "Q79"
            or value.get("original_guard_plan_sha256") != plan["plan_sha256"]
            or value.get("original_preregistration_sha256") != plan["preregistration_sha256"]
            or not isinstance(ids, list) or len(ids) != 12 or set(ids) != wanted
            or not created <= time.time() or not 0 < until - created <= MAX_SECONDS
            or until > min(item["delete_by_epoch"] for item in plan["scope"].values())):
        raise ValueError("Committed amendment does not authorize this exact original grid and fixed window")
    binding = {"task": "T83", "amendment_sha256": amendment_hash, "amendment_commit": amendment_commit,
        "guard_plan_sha256": plan["plan_sha256"], "cancel_by": value["cancel_by"],
        "source_hashes": source_hashes, "implementation_commits": commits}
    return plan, binding, until


def check(settings, plan, binding):
    train.enabled(ROOT)
    if hash_file(AMENDMENT) != binding["amendment_sha256"] or any(
            hash_file(ROOT / name) != sha for name, sha in binding["source_hashes"].items()):
        raise ValueError("Cancellation decision or source bytes changed")
    guard.check_scope(settings, plan)


def identity(value, admission):
    original = admission["response"]
    if (any(value.get(k) != original.get(k) for k in IDENTITY_FIELDS if k != "model")
            or not training_model_matches("gpt-oss-20b", original.get("model"), value.get("model"))
            or not isinstance(value.get("status"), str)):
        raise ValueError("Cancellation identity differs from the frozen original admission")
    return {key: value.get(key) for key in (*IDENTITY_FIELDS, "status")}


def run(settings, *, poll_seconds=15):
    if type(poll_seconds) not in (int, float) or not 0 < poll_seconds <= 30:
        raise ValueError("Polling must be positive and no more than thirty seconds")
    train.enabled(ROOT)
    with train.lock("expiry"):
        plan, binding, until = authorize(settings)
        # Both wall time and monotonic time bound work; clock changes cannot renew it.
        end = time.monotonic() + min(MAX_SECONDS, max(0., until - time.time()))
        states, terminal = {}, set()

        def remaining():
            return min(until - time.time(), end - time.monotonic())

        with train.client_for(settings) as client:
            while remaining() > 0:
                for cid, item in plan["scope"].items():
                    if cid in terminal or remaining() <= 0:
                        continue
                    contract = {**binding, "candidate_id": cid, "job_id": item["job_id"],
                                "original_admission_sha256": item["admission_sha256"]}
                    path = PUBLIC / (cid + ".json")
                    try:
                        check(settings, plan, binding)
                        admission = train.checked_admission(settings, cid)
                        if path.exists() and train.read(path).get("contract") != contract:
                            raise ValueError("A prior cancellation intent has a different contract")
                        if remaining() <= 0:
                            break
                        bounded = client.with_options(timeout=min(30., remaining()), max_retries=0)
                        observed = identity(jobs.get_job(settings, item["job_id"], client=bounded), admission)
                        states[cid] = {"job_id": item["job_id"], "status": observed["status"],
                                       "observed_at": guard.date(time.time())}
                        if observed["status"] in TERMINAL:
                            terminal_path = PUBLIC / (cid + "-terminal.json")
                            proof = {"contract": contract, "observed": observed, "via": "identity_checked_get"}
                            train.write_once(terminal_path, proof)
                            terminal.add(cid)
                            continue
                        if path.exists() or observed["status"] in {"cancelling", "canceling"}:
                            # At most one POST, even for a confirmed rejection.
                            states[cid]["cancellation"] = "reconciliation_only"
                            continue
                        check(settings, plan, binding)
                        if train.checked_admission(settings, cid) != admission:
                            raise ValueError("Original admission changed before cancellation")
                        if remaining() <= 0:
                            break
                        train.write_once(path, {"contract": contract, "observed_before": observed,
                            "at": guard.date(time.time()), "status": "dispatch_may_have_been_sent"})
                        # A deadline crossed during intent persistence authorizes no POST.
                        if remaining() <= 0:
                            states[cid]["cancellation"] = "intent_written_deadline_reached"
                            break
                        bounded = client.with_options(timeout=min(30., remaining()), max_retries=0)
                        response = identity(jobs.cancel_job(settings, item["job_id"], client=bounded), admission)
                        train.write_once(PUBLIC / (cid + "-response.json"), {"contract": contract, "response": response})
                        states[cid]["cancellation"] = "request_recorded"
                    except Exception as error:
                        states[cid] = {"job_id": item["job_id"], "status": "unconfirmed",
                                       "error_type": type(error).__name__, "post_intent_exists": path.exists()}
                    train.save(LOCAL / "state.json", {"task": "T83", "cancel_by": binding["cancel_by"],
                        "guard_plan_sha256": plan["plan_sha256"], "candidates": states, "admission_authority": False})
                if len(terminal) == 12 or remaining() <= 0:
                    break
                time.sleep(min(poll_seconds, max(0., remaining())))
        result = {"task": "T83", "status": "all_terminal" if len(terminal) == 12 else "deadline_reached",
            "cancel_by": binding["cancel_by"], "guard_plan_sha256": plan["plan_sha256"],
            "candidates": states, "verified_terminal_n": len(terminal), "admission_authority": False}
        train.save(LOCAL / "state.json", result)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--poll-seconds", type=float, default=15)
    args = parser.parse_args()
    try:
        value = run(Settings.load(ROOT / ".env"), poll_seconds=args.poll_seconds)
        print(json.dumps({key: value[key] for key in ("status", "verified_terminal_n", "cancel_by")}), flush=True)
        raise SystemExit(0 if value["status"] == "all_terminal" else 2)
    except BaseException as error:
        if isinstance(error, SystemExit) and type(error.code) is int:
            raise
        print(json.dumps({"task": "T83", "status": "failed", "error_type": type(error).__name__}), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
