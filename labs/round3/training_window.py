"""Prospective, fixed successor window for already admitted T83 jobs.

This is a guard and GET-only collector, never an admission worker. The old
admissions and source files remain immutable. A committed window pins exact
job identities and a fixed deadline. Restarting cannot extend that deadline.
It starts passively so its ownership can be verified before old guards stop;
activation requires a committed handoff proving they stopped and M4 paused.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager, ExitStack
from datetime import UTC, datetime
import errno
import json
from pathlib import Path
import time

from fsi_ft import jobs
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.round2.model_identity import training_model_matches
from . import train, recover_grid, recovery_guard

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "evidence/round3/training-window-v2"
LOCAL = ROOT / "outputs/round3/training-window-v2"
PLAN = PUBLIC / "plan.json"
PREDECESSORS = ("J1066", "J1075", "J1098", "J1099")
SOURCE_NAMES = ("labs/round3/training_window.py", "labs/round3/terminal_collection.py",
    "labs/round3/ledger.py", "labs/round3/train.py", "labs/round3/recover_grid.py",
    "labs/round3/recovery_guard.py", "labs/round3/guard.py", "harness/fsi_ft/jobs.py",
    "harness/fsi_ft/cleanup.py", "labs/round2/model_identity.py", "labs/round2/scoped_host.py")
TERMINAL = {"succeeded", "failed", "cancelled", "canceled"}
MAX_WINDOW = 7 * 86400
CANCEL_MARGIN = 300
FINAL_MARGIN = 900


def iso(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat(timespec="seconds")


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None or parsed.utcoffset().total_seconds() != 0:
        raise ValueError("A training window needs an explicit UTC deadline")
    return parsed.timestamp()


@contextmanager
def lock():
    LOCAL.mkdir(parents=True, exist_ok=True)
    with (LOCAL / "owner.lock").open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b"0"); handle.flush()
        recovery_guard.locking(handle)
        try:
            yield
        finally:
            recovery_guard.locking(handle, release=True)


def owner_alive():
    try:
        handle = (LOCAL / "owner.lock").open("r+b")
    except FileNotFoundError:
        return False
    with handle:
        try:
            recovery_guard.locking(handle)
        except OSError as error:
            if error.errno in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                return True
            raise
        recovery_guard.locking(handle, release=True)
        return False


def paths(cid, kind):
    if kind == "original":
        if cid not in {train.candidate_id(p, e) for p in train.PACKS for e in (1, 2, 3)}:
            raise ValueError("Invalid original candidate")
        return train.PUBLIC / "training" / cid, train.LOCAL / "training" / cid
    if kind != "recovery":
        raise ValueError("Unknown training lineage")
    recover_grid.candidate(cid)
    return recover_grid.PUBLIC / "training" / cid, recover_grid.LOCAL / "training" / cid


def admission(settings, cid, kind):
    return (train.checked_admission(settings, cid) if kind == "original"
            else recover_grid.checked_admission(settings, cid))


def prepare(settings, *, until, question, now=None):
    """Freeze metadata only, after the recorded lead decision; no cloud calls."""
    train.enabled(ROOT)
    now = time.time() if now is None else now
    deadline = timestamp(until)
    if question != "Q80" or not CANCEL_MARGIN < deadline - now <= MAX_WINDOW:
        raise ValueError("Require Q80's finite prospective successor window")
    scope, resource_names = {}, set()
    for kind, folder in (("original", train.PUBLIC), ("recovery", recover_grid.PUBLIC)):
        for path in sorted((folder / "training").glob("*/submit.json")):
            cid = path.parent.name
            value = admission(settings, cid, kind)
            public, local = paths(cid, kind)
            old_deadline = value.get("delete_by") if kind == "recovery" else train._deadline(value["created_at"])
            if timestamp(old_deadline) - CANCEL_MARGIN <= now:
                raise ValueError("A successor must precede every original cancellation boundary")
            if list(public.glob("expiry-*.json")):
                raise ValueError("Prior expiry dispatch needs reconciliation before handoff")
            pack = value["pack"]
            if kind == "recovery" and (recover_grid.PUBLIC / "guard" / pack / "cancel" / (cid + ".json")).exists():
                raise ValueError("Prior recovery cancellation needs reconciliation")
            scope[cid] = {"kind": kind, "job_id": value["response"]["id"],
                "original_delete_by": old_deadline, "pack": pack,
                "admission_sha256": hash_file(path), "intent_sha256": hash_file(public / "intent.json"),
                "journal_sha256": hash_file(local / "job.json")}
            resource_names.add((value["response"]["id"], "job"))
            resource_names.update((value[k], "file") for k in ("training_file", "validation_file"))
    wanted = {train.candidate_id(p, e) for p in train.PACKS for e in (1, 2, 3)}
    if {cid for cid, row in scope.items() if row["kind"] == "original"} != wanted:
        raise ValueError("The original twelve jobs must all remain in the window")
    if len({row["job_id"] for row in scope.values()}) != len(scope):
        raise ValueError("Training jobs must have distinct identities")
    resources = []
    registry = train.read_registry(ROOT / "evidence/RESOURCES.md")
    for name, kind in sorted(resource_names):
        rows = [r for r in registry if (r.name, r.type) == (name, kind)]
        if len(rows) != 1 or rows[0].owner_task != "T83":
            raise ValueError("Every training input and job needs its exact T83 resource row")
        resources.append({"name": name, "type": kind, "original_delete_by": rows[0].delete_by})
    sources = {name: hash_file(ROOT / name) for name in SOURCE_NAMES}
    commits = {name: train.committed_bytes(ROOT / name) for name in SOURCE_NAMES}
    value = {"schema_version": 1, "task": "T83", "kind": "fixed-training-window-v2",
        "created_at": iso(now), "created_epoch": now, "delete_by": iso(deadline),
        "delete_by_epoch": deadline, "final_until_epoch": deadline + FINAL_MARGIN,
        "account_sha256": train.account_hash(settings), "scope": scope,
        "resources": resources,
        "decision": {"by": "copilot", "question": question},
        "predecessor_jobs": list(PREDECESSORS), "predecessor_monitor": "M4",
        "source_hashes": sources, "source_commits": commits,
        "admission_authority": False, "automatic_deadline_renewal": False,
        "selection_policy": "cancelled/canceled means not completed: operational interruption; block pack selection; never rank as training failure",
        "policy_timing": "After training admissions; before any tuned validation or selection"}
    value["plan_sha256"] = canonical_hash(value)
    train.write_once(PLAN, value)
    return value


def check(settings, plan):
    train.enabled(ROOT)
    if (plan.get("task") != "T83" or plan.get("kind") != "fixed-training-window-v2"
            or plan.get("decision") != {"by": "copilot", "question": "Q80"}
            or plan.get("plan_sha256") != canonical_hash({k:v for k,v in plan.items() if k != "plan_sha256"})
            or plan.get("account_sha256") != train.account_hash(settings)
            or plan.get("admission_authority") is not False
            or plan.get("automatic_deadline_renewal") is not False
            or plan.get("predecessor_jobs") != list(PREDECESSORS)
            or plan.get("predecessor_monitor") != "M4"
            or timestamp(plan["delete_by"]) != plan["delete_by_epoch"]
            or not 0 < plan["delete_by_epoch"] - plan["created_epoch"] <= MAX_WINDOW
            or plan["final_until_epoch"] != plan["delete_by_epoch"] + FINAL_MARGIN
            or set(plan["source_hashes"]) != set(SOURCE_NAMES)
            or any(hash_file(ROOT / n) != sha for n,sha in plan["source_hashes"].items())
            or train.read(PLAN) != plan):
        raise ValueError("Frozen successor window, source or account changed")
    wanted = {train.candidate_id(p,e) for p in train.PACKS for e in (1,2,3)}
    originals = {cid for cid,row in plan["scope"].items() if row.get("kind") == "original"}
    recovery_packs = {row["pack"] for row in plan["scope"].values() if row.get("kind") == "recovery"}
    recoveries = {recover_grid.candidate_id(p,e) for p in recovery_packs for e in (1,2,3)}
    if (originals != wanted or set(plan["scope"]) != wanted | recoveries
            or len({row["job_id"] for row in plan["scope"].values()}) != len(plan["scope"])):
        raise ValueError("Successor scope must retain every registered epoch")
    resource_names = set()
    for cid, row in plan["scope"].items():
        value = admission(settings, cid, row["kind"])
        public, local = paths(cid, row["kind"])
        if (value["response"]["id"] != row["job_id"] or value["pack"] != row["pack"]
                or hash_file(public / "submit.json") != row["admission_sha256"]
                or hash_file(public / "intent.json") != row["intent_sha256"]
                or hash_file(local / "job.json") != row["journal_sha256"]):
            raise ValueError("Exact admitted training scope changed")
        resource_names.add((row["job_id"], "job"))
        resource_names.update((value[k], "file") for k in ("training_file", "validation_file"))
    if (len(plan["resources"]) != len(resource_names)
            or {(r["name"],r["type"]) for r in plan["resources"]} != resource_names):
        raise ValueError("Successor resource scope differs from exact training admissions")


def predecessor_state():
    """Read this repo's own AgentBus receipts; never change coordination files."""
    states = {}
    for jid in PREDECESSORS:
        value = train.read(ROOT / ".agents/coord/jobs" / jid / "job.json")
        if (value.get("id") != jid or value.get("task") != "T83"
                or value.get("status") not in {"done", "failed", "cancelled"} or not value.get("ended")):
            raise ValueError("A predecessor still owns collection or cancellation")
        states[jid] = {"status": value["status"], "ended": value.get("ended")}
    monitor = train.read(ROOT / ".agents/coord/config.json").get("monitors", {}).get("t83-training-expiry", {})
    if monitor.get("id") != "M4" or monitor.get("enabled") is not False:
        raise ValueError("M4 must be paused before successor activation")
    return states


def activate(settings):
    plan = train.read(PLAN)
    check(settings, plan)
    train.committed_bytes(PLAN)
    with train.lock("expiry"):
        states = predecessor_state()
    state = train.read(LOCAL / "state.json")
    if (not owner_alive() or state.get("plan_sha256") != plan["plan_sha256"] or state.get("status") != "awaiting_handoff"
            or not 0 <= time.time() - state.get("heartbeat_epoch", 0) <= 120):
        raise ValueError("Successor ownership must be verified before activating")
    receipt = {"task":"T83", "plan_sha256":plan["plan_sha256"], "at":iso(time.time()),
        "predecessors": states, "M4":"paused", "cloud_training_cancelled_for_handoff": False}
    train.write_once(PUBLIC / "handoff.json", receipt)
    return receipt


def checked_observation(observed, original):
    if (any(observed.get(k) != original.get(k) for k in ("id", "created_at", "suffix", "training_file", "validation_file"))
            or not training_model_matches("gpt-oss-20b", original.get("model"), observed.get("model"))
            or not isinstance(observed.get("status"), str)):
        raise ValueError("Observed job differs from its exact admitted identity")
    return observed


def cancel_once(settings, plan, cid, value, client, *, now=None):
    now = time.time() if now is None else now
    if now < plan["delete_by_epoch"] - CANCEL_MARGIN:
        return "not_due"
    if now >= plan["final_until_epoch"]:
        return "outside_window"
    check(settings, plan)
    row = plan["scope"].get(cid)
    if (row is None or value != admission(settings,cid,row["kind"])
            or value["response"]["id"] != row["job_id"]):
        raise ValueError("Only the exact frozen admission can be cancelled")
    original = value["response"]
    observed = checked_observation(jobs.get_job(settings, original["id"], client=client), original)
    if observed["status"] in TERMINAL:
        return observed["status"]
    path = PUBLIC / "cancel" / (cid + ".json")
    if path.exists() or observed["status"] in {"cancelling", "canceling"}:
        if path.exists():
            saved = train.read(path)
            if any(saved.get(k) != v for k,v in {"candidate_id":cid,"job_id":original["id"],"plan_sha256":plan["plan_sha256"]}.items()):
                raise ValueError("Prior cancellation journal belongs to another scope")
        return "awaiting_terminal"
    check(settings, plan)
    if value != admission(settings,cid,row["kind"]):
        raise ValueError("Admission changed during cancellation GET")
    if time.time() >= plan["final_until_epoch"]:
        return "outside_window"
    intent = {"task":"T83", "candidate_id":cid, "job_id":original["id"], "at":iso(now),
        "plan_sha256":plan["plan_sha256"], "reason":"not completed: operational deadline",
        "status":"dispatch_may_have_been_sent"}
    train.write_once(path, intent)
    if time.time() >= plan["final_until_epoch"]:
        return "outside_window"
    response = checked_observation(jobs.cancel_job(settings, original["id"], client=client), original)
    train.write_once(PUBLIC / "cancel" / (cid + "-response.json"), {**intent,"response":response}, settings)
    return response["status"]


def run(settings, *, poll_seconds=60):
    from . import terminal_collection
    if type(poll_seconds) not in (int,float) or not 0 < poll_seconds <= 60:
        raise ValueError("Polling must be bounded by 60 seconds")
    plan = train.read(PLAN)
    check(settings, plan)
    train.committed_bytes(PLAN)
    observations, completed, errors = {}, set(), []
    activated = False
    handoff_hash = None
    def state(status):
        value = {"task":"T83", "status":status, "plan_sha256":plan["plan_sha256"],
            "heartbeat_epoch":time.time(), "at":iso(time.time()), "delete_by":plan["delete_by"],
            "jobs":observations, "collected_terminal":sorted(completed), "errors":errors,
            "admission_authority":False}
        train.save(LOCAL / "state.json", value)
        return value
    with lock(), ExitStack() as ownership, train.client_for(settings) as client:
        while time.time() < plan["final_until_epoch"]:
            check(settings, plan)
            errors = []
            handoff = PUBLIC / "handoff.json"
            if not handoff.exists():
                state("awaiting_handoff")
                time.sleep(min(poll_seconds, max(0, plan["final_until_epoch"]-time.time())))
                continue
            receipt = train.read(handoff)
            if receipt.get("plan_sha256") != plan["plan_sha256"] or receipt.get("predecessors") != predecessor_state():
                raise ValueError("Predecessor handoff changed")
            if not activated:
                try:
                    train.committed_bytes(handoff)
                except ValueError:
                    state("awaiting_handoff_commit")
                    time.sleep(min(poll_seconds, max(0, plan["final_until_epoch"]-time.time())))
                    continue
                try:
                    ownership.enter_context(train.lock("expiry"))
                except OSError:
                    state("awaiting_expiry_drain")
                    time.sleep(min(poll_seconds, max(0, plan["final_until_epoch"]-time.time())))
                    continue
                # Holding the legacy expiry lock also excludes a monitor
                # invocation that was scheduled just before M4 was paused.
                predecessor_state()
                for resource in plan["resources"]:
                    terminal_collection.update_resource_deadline(resource["name"], resource["type"],
                        previous_delete_by=resource["original_delete_by"], delete_by=plan["delete_by"])
                handoff_hash, activated = hash_file(handoff), True
            elif hash_file(handoff) != handoff_hash:
                raise ValueError("Committed activation receipt changed")
            for cid, row in plan["scope"].items():
                if cid in completed or time.time() >= plan["final_until_epoch"]:
                    continue
                try:
                    value = admission(settings, cid, row["kind"])
                    cached = terminal_collection.collect_existing(settings, value, row["kind"], delete_by=plan["delete_by"])
                    if cached is not None:
                        observations[cid] = {"status":cached["status"], "job_id":row["job_id"]}
                        completed.add(cid)
                        continue
                    bounded = client.with_options(timeout=min(30,max(.1,plan["final_until_epoch"]-time.time())), max_retries=0)
                    observed = checked_observation(jobs.get_job(settings, row["job_id"], client=bounded), value["response"])
                    observations[cid] = {"status":observed["status"], "job_id":row["job_id"]}
                    if observed["status"] in TERMINAL:
                        terminal_collection.collect_terminal(settings,value,observed,row["kind"],client=bounded,
                            delete_by=plan["delete_by"],deadline_epoch=plan["final_until_epoch"])
                        completed.add(cid)
                    else:
                        cancel_once(settings,plan,cid,value,bounded)
                except Exception as error:
                    errors.append({"candidate_id":cid,"error_type":type(error).__name__})
                state("collecting")
            if len(completed) == len(plan["scope"]):
                result = state("all_terminal_collected")
                train.write_once(PUBLIC / "completion.json",result)
                return result
            state("collecting")
            time.sleep(min(poll_seconds,max(0,plan["final_until_epoch"]-time.time())))
        return state("deadline_reached_incomplete")


def main():
    from fsi_ft.config import Settings
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare","activate","run"))
    parser.add_argument("--until")
    parser.add_argument("--question", default="Q80")
    args = parser.parse_args()
    settings = Settings.load(ROOT / ".env")
    try:
        result = (prepare(settings,until=args.until,question=args.question) if args.action == "prepare" else
                  activate(settings) if args.action == "activate" else run(settings))
        print(json.dumps({k:result[k] for k in ("task","status","plan_sha256","delete_by") if k in result}))
    except BaseException as error:
        print(json.dumps({"task":"T83","status":"failed","error_type":type(error).__name__}),flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
