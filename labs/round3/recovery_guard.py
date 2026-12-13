"""Finite per-pack guard for the separately approved batch-size-one recovery.

Start before uploads: python -m labs.round3.recovery_guard --pack a-extract
All guards inherit the amendment's fixed deadline. Only exact admitted recovery
IDs may be cancelled, beginning in the last five minutes. A lost cancellation
response is reconciled by GET, never by another POST. Routine state is ignored.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, UTC
import errno
import json
import os
from pathlib import Path
import re
import time

from fsi_ft import jobs
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.round2.model_identity import training_model_matches
from . import guard, train

ROOT = Path(__file__).resolve().parents[2]
MAX_SECONDS = 24 * 3600
CANCEL_MARGIN = 300
ADMISSION_MARGIN = 330
HEARTBEAT_MAX_AGE = 120
SOURCES = ("labs/round3/recovery_guard.py", "labs/round3/recover_grid.py", "labs/round3/train.py",
           "labs/round3/guard.py", "harness/fsi_ft/jobs.py", "labs/round2/model_identity.py", "labs/round2/scoped_host.py")
TERMINAL = jobs.TERMINAL_STATES | {"canceled"}


def paths(pack):
    if pack not in train.PACKS:
        raise ValueError("Unknown recovery pack")
    suffix = Path("round3/recovery/bs1-r1/guard") / pack
    return ROOT / "outputs" / suffix, ROOT / "evidence" / suffix


def pack_for(cid):
    match = re.fullmatch(r"(a-extract|a-code|b-extract|b-code)-e[123]-lr03-bs1-r1", str(cid))
    if not match:
        raise ValueError("Only an exact batch-size-one recovery candidate is supported")
    return match.group(1)


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Recovery deadline needs a timezone")
    return parsed.timestamp()


def locking(handle, release=False):
    handle.seek(0)
    if os.name == "nt":
        import msvcrt
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK if release else msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN if release else fcntl.LOCK_EX | fcntl.LOCK_NB)


@contextmanager
def owner_lock(pack):
    local, _ = paths(pack)
    local.mkdir(parents=True, exist_ok=True)
    with (local / "owner.lock").open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b"0")
            handle.flush()
        locking(handle)
        try:
            yield
        finally:
            locking(handle, release=True)


def owner_alive(pack):
    local, _ = paths(pack)
    try:
        handle = (local / "owner.lock").open("r+b")
    except FileNotFoundError:
        return False
    with handle:
        try:
            locking(handle)
        except OSError as error:
            if error.errno in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                return True
            raise
        locking(handle, release=True)
        return False


def freeze(settings, pack):
    """Metadata only; admission is forbidden until the guard also owns its lock."""
    train.enabled(ROOT)
    local, public = paths(pack)
    amendment_path = ROOT / "evidence/round3/recovery/bs1-r1/amendment.json"
    amendment = train.read(amendment_path)
    amendment_commit = train.committed_bytes(amendment_path)
    contract = amendment.get("versioned_validation_contract", {})
    name = contract.get("path", "")
    target = (ROOT / name).resolve()
    if (not name.startswith("labs/round3/") or not name.endswith(".py")
            or not target.is_relative_to(ROOT.resolve()) or hash_file(target) != contract.get("sha256")):
        raise ValueError("Recovery validation implementation is not bound")
    sources = {name: hash_file(ROOT / name) for name in (*SOURCES, name)}
    commits = {name: train.committed_bytes(ROOT / name) for name in sources}
    original = guard.freeze(settings)
    created, deadline = timestamp(amendment["created_at"]), timestamp(amendment["delete_by"])
    if (amendment.get("task") != "T83" or amendment.get("action") != "recover_oom_grid"
            or amendment.get("decision", {}).get("by") != "copilot"
            or amendment.get("decision", {}).get("question_id") != "Q79"
            or amendment.get("epochs") != [1, 2, 3]
            or amendment.get("hyperparameters") != {"batch_size": 1, "learning_rate_multiplier": .3}
            or amendment.get("metrics_unchanged") is not True
            or amendment.get("original_guard_plan_sha256") != original["plan_sha256"]
            or amendment.get("original_preregistration_sha256") != original["preregistration_sha256"]
            or not created <= time.time() or not 0 < deadline - created <= MAX_SECONDS):
        raise ValueError("Recovery amendment differs from the approved fixed grid/window")
    authorization = amendment.get("packs", {}).get(pack)
    if authorization != "immediate_full_grid":
        if authorization != "terminal_oom_only":
            raise ValueError("Pack is not authorized for recovery")
        failed = False
        for epoch in (1, 2, 3):
            path = ROOT / "evidence/round3/training" / train.candidate_id(pack, epoch) / "status.json"
            if path.is_file():
                value = train.read(path)
                original_cid = train.candidate_id(pack, epoch)
                if (value.get("id") == original["scope"][original_cid]["job_id"] and value.get("status") == "failed"
                        and "out of memory" in str((value.get("error") or {}).get("message", "")).lower()):
                    failed = True
        if not failed:
            raise ValueError("Conditional pack has no terminal original OOM receipt")
    expected = [train.candidate_id(pack, e) + "-bs1-r1" for e in (1, 2, 3)]
    value = {"task": "T83", "pack": pack, "expected_candidate_ids": expected,
        "account_sha256": train.account_hash(settings), "created_epoch": created,
        "delete_by_epoch": deadline, "delete_by": amendment["delete_by"],
        "amendment_sha256": hash_file(amendment_path), "amendment_commit": amendment_commit,
        "original_guard_plan_sha256": original["plan_sha256"],
        "original_preregistration_sha256": original["preregistration_sha256"],
        "source_hashes": sources, "implementation_commits": commits}
    value["scope_hash"] = canonical_hash(value)
    train.write_once(public / "plan.json", value)
    return value


def check(settings, plan):
    train.enabled(ROOT)
    if (plan.get("scope_hash") != canonical_hash({k: v for k, v in plan.items() if k != "scope_hash"})
            or plan.get("expected_candidate_ids") != [train.candidate_id(plan["pack"], e) + "-bs1-r1" for e in (1, 2, 3)]
            or train.account_hash(settings) != plan["account_sha256"]
            or hash_file(ROOT / "evidence/round3/recovery/bs1-r1/amendment.json") != plan["amendment_sha256"]
            or any(hash_file(ROOT / name) != sha for name, sha in plan["source_hashes"].items())):
        raise ValueError("Recovery account, amendment or sources changed")
    _, public = paths(plan["pack"])
    if train.read(public / "plan.json") != plan:
        raise ValueError("Frozen recovery scope changed")


def admission_ready(settings, cid):
    pack = pack_for(cid)
    local, public = paths(pack)
    plan, state = train.read(public / "plan.json"), train.read(local / "state.json")
    check(settings, plan)
    now = time.time()
    if (cid not in plan["expected_candidate_ids"] or not owner_alive(pack)
            or state.get("scope_hash") != plan["scope_hash"] or state.get("status") != "guarding"
            or not 0 <= now - state.get("heartbeat_epoch", 0) <= HEARTBEAT_MAX_AGE
            or plan["delete_by_epoch"] - now <= ADMISSION_MARGIN):
        raise ValueError("Recovery guard is absent, stale, stopped or lacks admission time")
    return plan


def identity(value, original):
    if (any(value.get(key) != original.get(key) for key in ("id", "training_file", "validation_file", "created_at", "suffix"))
            or not training_model_matches("gpt-oss-20b", original.get("model"), value.get("model"))
            or not isinstance(value.get("status"), str)):
        raise ValueError("Observed recovery job differs from its exact admission")
    return {key: value.get(key) for key in ("id", "model", "training_file", "validation_file", "created_at", "suffix", "status")}


def run(settings, pack, *, poll_seconds=15, admission_reader=None, client=None):
    if type(poll_seconds) not in (int, float) or not 0 < poll_seconds <= 30:
        raise ValueError("Polling must be positive and at most thirty seconds")
    with owner_lock(pack):
        plan = freeze(settings, pack)
        local, public = paths(pack)
        end = time.monotonic() + min(MAX_SECONDS, max(0., plan["delete_by_epoch"] - time.time()))
        known, terminal, observations = {}, set(), {}
        for path in (public / "jobs").glob("*.json"):
            recorded = train.read(path)
            cid, jid = recorded.get("candidate_id"), recorded.get("job_id")
            if (cid not in plan["expected_candidate_ids"] or path.name != cid + ".json"
                    or recorded.get("scope_hash") != plan["scope_hash"] or jid in known.values()
                    or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(jid))):
                raise ValueError("Known recovery job registry changed or contains a foreign slot")
            known[cid] = jid
        remaining = lambda: min(plan["delete_by_epoch"] - time.time(), end - time.monotonic())
        def state(status):
            value = {"task": "T83", "scope_hash": plan["scope_hash"], "status": status,
                "heartbeat_epoch": time.time(), "delete_by": plan["delete_by"],
                "known_job_ids": known, "terminal_candidate_ids": sorted(terminal), "observations": observations}
            train.save(local / "state.json", value)
            return value
        try:
            while remaining() > 0:
                check(settings, plan)
                state("guarding" if remaining() > ADMISSION_MARGIN else "expiring")
                for cid in plan["expected_candidate_ids"]:
                    if cid in terminal or remaining() <= 0:
                        continue
                    path = ROOT / "evidence/round3/recovery/bs1-r1/training" / cid / "submit.json"
                    if not path.is_file():
                        continue
                    try:
                        check(settings, plan)
                        if admission_reader is None:
                            from .recover_grid import checked_admission
                            admission_reader = checked_admission
                        admission = admission_reader(settings, cid)
                        original = admission["response"]
                        if (admission.get("attempt_id", admission.get("candidate_id")) != cid
                                or admission.get("guard_scope_hash") != plan["scope_hash"]
                                or admission.get("amendment_sha256") != plan["amendment_sha256"]
                                or admission.get("original_preregistration_sha256") != plan["original_preregistration_sha256"]
                                or admission.get("delete_by_epoch") != plan["delete_by_epoch"]
                                or original["id"] in {job for other, job in known.items() if other != cid}):
                            raise ValueError("Recovery admission is outside this guard's exact slots/deadline")
                        registry = {"scope_hash": plan["scope_hash"], "candidate_id": cid,
                            "job_id": original["id"], "admission_sha256": hash_file(path)}
                        train.write_once(public / "jobs" / (cid + ".json"), registry)
                        known[cid] = original["id"]
                        if client is None:
                            client = train.client_for(settings)
                        check(settings, plan)
                        if remaining() <= 0:
                            break
                        bounded = client.with_options(timeout=min(30., remaining()), max_retries=0)
                        observed = identity(jobs.get_job(settings, original["id"], client=bounded), original)
                        observations[cid] = observed
                        if observed["status"] in TERMINAL:
                            train.write_once(public / "terminal" / (cid + ".json"), {**registry, "observed": observed})
                            terminal.add(cid)
                            continue
                        intent = public / "cancel" / (cid + ".json")
                        if remaining() > CANCEL_MARGIN or intent.exists() or observed["status"] in {"cancelling", "canceling"}:
                            continue
                        check(settings, plan)
                        if admission_reader(settings, cid) != admission or hash_file(path) != registry["admission_sha256"]:
                            raise ValueError("Admission changed before recovery cancellation")
                        if remaining() <= 0:
                            break
                        train.write_once(intent, {**registry, "observed_before": observed, "status": "dispatch_may_have_been_sent"})
                        if remaining() <= 0:
                            break
                        bounded = client.with_options(timeout=min(30., remaining()), max_retries=0)
                        response = identity(jobs.cancel_job(settings, original["id"], client=bounded), original)
                        train.write_once(public / "cancel" / (cid + "-response.json"), {**registry, "response": response})
                    except Exception as error:
                        observations[cid] = {"status": "unconfirmed", "error_type": type(error).__name__}
                    state("guarding" if remaining() > ADMISSION_MARGIN else "expiring")
                if len(terminal) == 3:
                    return state("all_terminal")
                time.sleep(min(poll_seconds, max(0., remaining())))
            return state("deadline_reached")
        finally:
            if client is not None:
                client.close()
            if (local / "state.json").is_file():
                latest = train.read(local / "state.json")
                if latest.get("status") in {"guarding", "expiring"}:
                    state("stopped")


def main():
    from fsi_ft.config import Settings
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", choices=train.PACKS, required=True)
    args = parser.parse_args()
    try:
        result = run(Settings.load(ROOT / ".env"), args.pack)
        print(json.dumps({key: result[key] for key in ("status", "scope_hash", "delete_by")}), flush=True)
        return 0 if result["status"] == "all_terminal" else 2
    except BaseException as error:
        print(json.dumps({"status": "failed", "error_type": type(error).__name__}), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    raise SystemExit(main())
