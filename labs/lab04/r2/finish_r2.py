"""After the main T79 RFT run: deploy the tuned model, score the frozen test
split, build the scorecard and delete the deployment.

    finish_r2.py deploy --run main1
    finish_r2.py score  --run main1
    finish_r2.py delete --run main1
    finish_r2.py parity --run main2 --owner-hours 3 --window-minutes 180
    finish_r2.py parity-calibrated --run main2 --owner-hours 3 --window-minutes 180
    finish_r2.py delete --run main2 --lifecycle calibration

deploy reads the job's fine_tuned_model, registers the deployment in
evidence/RESOURCES.md (owner T79, delete-by) and creates it on Global
Standard, as T75 served its tuned model. score runs score_r2 for the tuned
deployment and the frontier reference, then builds the scorecard; with
--deadline a request starts only if its estimated worst case ends before it
(an estimate, not a bound), and an unfinished score exits 5. delete
removes the deployment of one lifecycle (default: the tuned one) and records
the receipt. Receipts go to evidence/lab04/t79/<run>/.

Every deployment here has an intent receipt written before any request, a
create receipt that says whether this run owns it, and a delete receipt
(LIFECYCLES). release() deletes only what this run owns (F759, F768): never
a deployment whose name was already taken, and otherwise only a live
deployment that matches the intent exactly and, when the create receipt
recorded it, has the same ARM creation time. chain_r2.py tick runs the
same release for every lifecycle once its runner has stopped or its
delete-by has passed (F760). --window-minutes is the durable job's
timeout_minutes: a request starts only if its estimated worst case ends
RESERVE_SECONDS before the earlier of that window's end and the delete-by.
"""
import argparse
import json
import os
import sys
import time
from argparse import Namespace
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
import score_r2  # noqa: E402

EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
FRONTIER = ("gpt-6-astra", "gpt-6-astra 2026-09-03")
PARTIAL = 5  # score stopped at its deadline with tasks still to ask
RESERVE_SECONDS = 30 * 60  # deletion and receipts after the last admitted request
CREATE_SECONDS = 600 + 120  # create_deployment's wait for Succeeded, plus its lookups and PUT
# lifecycle: (folder under the run, intent, create and delete receipt names)
LIFECYCLES = {
    "tuned": ("", "deployment-intent.json", "deployment-create.json", "deployment-delete.json"),
    "parity": ("parity", "deployment-intent.json", "deployment-create.json", "deployment-delete.json"),
    "parity-calibrated": ("parity", "deployment-intent-calibrated.json", "deployment-create-calibrated.json",
                          "deployment-delete-calibrated.json"),
    "calibration": ("parity", "calibration-intent.json", "calibration-create.json", "calibration-delete.json"),
}
RELEASED = ("deleted", "already_absent", "not_owned")


def stamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def save(path, value):
    # Atomic: a process stopped mid-write leaves the old receipt or none, never a torn one.
    part = path.with_name(path.name + ".part")
    part.write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")
    os.replace(part, path)


def receipt(path):
    """A receipt, or None when it is absent or unreadable (a torn write)."""
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else None
    except (OSError, ValueError):
        return None


def deployment_name(run):
    return "fsi-lab04-tuned-79" + run.replace("main", "m")


def lifecycle_paths(run, lifecycle, root=None):
    sub, *names = LIFECYCLES[lifecycle]
    folder = (root or EVIDENCE) / run / sub if sub else (root or EVIDENCE) / run
    return [folder / name for name in names]


def admission_end(delete_by, window_minutes, started):
    """Epoch seconds by which an admitted request must end: RESERVE_SECONDS
    before the earlier of the delete-by and the end of the runner's job window."""
    end = delete_by.timestamp()
    if window_minutes is not None:
        end = min(end, started + window_minutes * 60)
    return end - RESERVE_SECONDS


def pending(paths):
    """The newest intent or create receipt of a deployment not yet released, or None.

    A torn create receipt never hides a readable intent, and a deletion receipt
    counts only if it is newer than both and says deleted, absent or not ours."""
    intent_path, create_path, delete_path = paths
    found = [r for r in (receipt(intent_path), receipt(create_path))
             if r and r.get("at") and r.get("name") and r.get("delete_by")]
    if not found:
        return None
    latest = max(found, key=lambda r: r["at"])
    done = receipt(delete_path) or {}
    return None if done.get("at", "") >= latest["at"] and done.get("status") in RELEASED else latest


def create_owned(settings, paths, name, model, capacity, delete_by):
    """Create a deployment and record whether this run owns it (F759).

    The intent is written before any request. The create receipt's outcome is
    created (an accepted PUT, or a deployment with exactly this model, SKU,
    capacity and tag that create_deployment adopted), refused (the name
    belongs to a different deployment and nothing was sent) or unknown (it
    failed before the create was confirmed either way)."""
    from fsi_ft import deploy
    from fsi_ft.cleanup import record_resource
    intent_path, create_path, _ = paths
    spec = {"name": name, "model": model, "model_format": "Microsoft", "sku": "GlobalStandard",
            "capacity": capacity, "delete_by": delete_by}
    save(intent_path, {"at": stamp(), **spec})
    accepted = []

    def on_created(value):
        accepted.append(stamp())  # before the registry write, which can fail after an accepted PUT
        record_resource(name, "deployment", owner_task="T79", delete_by=delete_by)
    try:
        result = deploy.create_deployment(settings, name, model=model, model_format="Microsoft",
                                          sku="GlobalStandard", capacity=capacity, on_created=on_created)
    except BaseException as error:
        outcome = ("created" if accepted else "refused" if isinstance(error, deploy.DeploymentExists)
                   else "unknown")
        save(create_path, {"at": stamp(), **spec, "outcome": outcome,
                           "error": type(error).__name__ + ": " + str(error)[:300]})
        raise
    save(create_path, {"at": stamp(), **spec, "outcome": "created",
                       "state": result.get("properties", {}).get("provisioningState"),
                       "created_at": (result.get("systemData") or {}).get("createdAt")})
    return result


def matches(live, intent):
    """Whether a live deployment is exactly the one the intent asked for."""
    model, sku = live.get("properties", {}).get("model", {}), live.get("sku", {})
    actual = {"model": model.get("name"), "model_format": model.get("format"), "sku": sku.get("name"),
              "capacity": sku.get("capacity")}
    return (live.get("tags", {}).get("workshop") == "fsi-ft"
            and all(actual[k] == intent[k] for k in actual if intent.get(k) is not None))


def owns(live, intent, created):
    """Whether a live deployment is the one this run created (F768): exactly
    the intent, and the same instance when the create receipt recorded ARM's
    systemData.createdAt (a same-name replacement has a later one)."""
    stamped = (created or {}).get("created_at")
    return matches(live, intent) and (not stamped or (live.get("systemData") or {}).get("createdAt") == stamped)


def release(settings, paths):
    """Delete the deployment only if this run owns it, and write the deletion receipt (F759, F768).

    refused: left alone, whatever its tag. created or unknown: the one lookup
    the DELETE follows must show exactly the intent's model, SKU, capacity and
    workshop tag, and for a create receipt with created_at the same instance;
    absent is already_absent; anything else is left alone (not_owned), so a
    same-name replacement survives and this run's registry row closes as
    not_owned. A failed lookup after an unknown create keeps an open
    create_outcome_unknown registry row for the cleanup sweep and raises.
    Create receipts written before F759 have no outcome: they were written
    only after an accepted create."""
    from fsi_ft import cleanup, deploy
    intent_path, create_path, delete_path = paths
    latest = pending(paths)
    if latest is None:
        return None
    intent, created = receipt(intent_path), receipt(create_path)
    if created and intent and created.get("at", "") < intent.get("at", ""):
        created = None  # an earlier attempt's receipt
    outcome = (created or {}).get("outcome", "created" if created else "unknown")
    expected = intent or latest
    name = latest["name"]
    if outcome == "refused":
        value = {"status": "not_owned", "reason": "creation was refused because the name belongs to a different "
                                                  "deployment; no create was sent, so it is left alone"}
    else:
        try:
            value = deploy.delete_deployment(settings, name, owned=lambda live: owns(live, expected, created))
        except deploy.ArmError:
            if outcome == "unknown":
                cleanup.record_resource(name, "deployment", owner_task="T79", delete_by=latest["delete_by"],
                                        status="create_outcome_unknown")
            raise
        if value["status"] == "not_owned":
            value["reason"] = ("the live deployment with this name is not the one this run "
                               + ("created" if outcome == "created" else "asked for (create outcome unknown)")
                               + ", so it is left alone")
        item = next((r for r in cleanup.read_registry() if r.name == name and r.owner_task == "T79"
                     and r.status not in cleanup.DONE), None)
        if item:
            cleanup._mark(Path("evidence/RESOURCES.md"), item, value["status"])
    value = {"at": stamp(), "name": name, "create_outcome": outcome, **value}
    save(delete_path, value)
    return value


Q103_LABEL = ("Post-hoc parity check (Q103), decided after the pre-registered deployed score was seen: same "
              "final-step model, reasoning effort set to the RFT job's own sampling setting. Reported beside "
              "the pre-registered deployed score, never in its place; the primary result is the service's "
              "paired Step 0 against final-step comparison.")
Q104_LABEL = ("Post-hoc parity rescoring (Q104), the one allowed after the calibration-only diagnosis: same "
              "final-step model, message role and reasoning effort taken from the pre-registered decision in "
              "parity/calibration-diagnosis.json, not chosen here. Reported beside the pre-registered deployed "
              "score and the Q103 check, never in their place; no further iteration on the test set follows. "
              "The primary result is the service's paired Step 0 against final-step comparison.")


def calibrated_setting(run):
    """The winning (role, effort) from the calibration-only diagnosis, or None (no winner, or incomplete)."""
    value = json.loads((EVIDENCE / run / "parity" / "calibration-diagnosis.json").read_text(encoding="utf-8"))
    winner = (value.get("decision") or {}).get("winner") if value.get("complete") else None
    return (winner["role"], winner["reasoning_effort"]) if winner else None


def parity(args, settings, role=None, effort=None, tag="", label=Q103_LABEL):
    """A labelled post-hoc check: the same final-step model on its own
    short-lived deployment. Q103 (default): scored at the reasoning effort the
    RFT job sampled with (read from collect.json, not chosen here). Q104
    (tag "-calibrated"): the role and effort the calibration-only diagnosis
    decided. Each is reported beside the pre-registered deployed score, never
    in its place, and writes no other receipt. Receipts go to
    evidence/lab04/t79/<run>/parity/. Only a deployment this run owns is
    deleted (release); requests stop at admission_end (F760)."""
    started = time.time()
    folder, name = EVIDENCE / args.run / "parity", deployment_name(args.run) + ("q" if tag else "p")
    folder.mkdir(exist_ok=True)
    paths = lifecycle_paths(args.run, "parity" + tag)
    job = json.loads((EVIDENCE / args.run / "collect.json").read_text(encoding="utf-8"))["job"]
    effort = effort or job["method"]["reinforcement"]["hyperparameters"]["reasoning_effort"]
    model = job["fine_tuned_model"]
    delete_by = datetime.now(UTC) + timedelta(hours=args.owner_hours)
    deadline = admission_end(delete_by, args.window_minutes, started)
    if time.time() + CREATE_SECONDS + score_r2.WORST_REQUEST_SECONDS > deadline:
        raise SystemExit("too little window for one request after creation: nothing created (raise --owner-hours "
                         "or the job's --window-minutes)")
    key = "tuned-" + args.run + "-parity-" + effort + ("-" + role if role else "")
    try:
        create_owned(settings, paths, name, model, args.capacity, delete_by.isoformat(timespec="seconds"))
        summary = score_r2.score(Namespace(deployment=name, model=model, key=key, max_tokens=16000, workers=1,
                                           reasoning_effort=effort, role=role, deadline=deadline))
    finally:
        release(settings, paths)
    if summary.get("complete") is False:
        print(json.dumps(summary, indent=2))
        return PARTIAL
    # Same model, two harnesses: the deployed answers against the service's final-step answers, per task.
    rows = json.loads((EVIDENCE / ("test-" + key + ".json")).read_text(encoding="utf-8"))["rows"]
    deployed = {r["id"]: bool(r["pass_at_1"]) for r in rows}
    per_task = json.loads((EVIDENCE / args.run / "per-task.json").read_text(encoding="utf-8"))
    last = max(per_task["steps"], key=lambda s: int(s.split()[-1]))
    service = {i["task_id"]: i["status"] == "pass" for i in per_task["steps"][last]["items"]}
    value = {"at": stamp(), "run": args.run, "label": label, "reasoning_effort": effort,
             "message_role": role or "as in the frozen rows (system)",
             "source": ("parity/calibration-diagnosis.json decision" if tag
                        else "collect.json job.method.reinforcement.hyperparameters"),
             "deployed": summary, "service_final_step": last,
             "agreement": {"both_pass": sum(1 for t in service if service[t] and deployed[t]),
                           "service_only": sum(1 for t in service if service[t] and not deployed[t]),
                           "deployed_only": sum(1 for t in service if deployed[t] and not service[t]),
                           "neither": sum(1 for t in service if not (service[t] or deployed[t]))}}
    save(folder / ("scorecard" + tag + ".json"), value)
    print(json.dumps(value, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["deploy", "score", "delete", "parity", "parity-calibrated"])
    parser.add_argument("--run", required=True)
    parser.add_argument("--capacity", type=int, default=10)
    parser.add_argument("--owner-hours", type=float, default=8)
    parser.add_argument("--deadline", type=score_r2.epoch,
                        help="score only: absolute UTC time (ISO 8601); a request starts only if its estimated worst "
                             "case ends before it; exit 5 if unfinished")
    parser.add_argument("--window-minutes", type=float,
                        help="parity actions (required there): the durable job's timeout_minutes")
    parser.add_argument("--lifecycle", choices=sorted(LIFECYCLES), default="tuned",
                        help="delete only: which deployment of the run to release")
    args = parser.parse_args()
    if args.action.startswith("parity") and not args.window_minutes:
        parser.error(args.action + " needs --window-minutes (the durable job's timeout_minutes)")
    os.chdir(ROOT)
    from fsi_ft.config import Settings
    settings = Settings.load()
    if args.action == "parity":
        sys.exit(parity(args, settings))
    if args.action == "parity-calibrated":
        setting = calibrated_setting(args.run)
        if setting is None:
            print("no calibrated setting won (or the diagnosis is incomplete): stop, no test rescoring (Q104 option D)")
            sys.exit(0)
        sys.exit(parity(args, settings, role=setting[0], effort=setting[1], tag="-calibrated", label=Q104_LABEL))
    folder, name = EVIDENCE / args.run, deployment_name(args.run)
    if args.action == "deploy":
        from fsi_ft import jobs
        import run_r2
        job_id = json.loads((folder / "training-submit.json").read_text(encoding="utf-8"))["response"]["id"]
        with run_r2.clients(settings) as client:
            job = jobs.get_job(settings, job_id, client=client)
        model = job.get("fine_tuned_model")
        if job.get("status") != "succeeded" or not model:
            raise SystemExit("Job " + job_id + " has no deployable model (status " + str(job.get("status")) + ")")
        delete_by = (datetime.now(UTC) + timedelta(hours=args.owner_hours)).isoformat(timespec="seconds")
        # The intent is written before the PUT, so chain_r2.py tick can release
        # the deployment even if this process ends before the create receipt.
        create_owned(settings, lifecycle_paths(args.run, "tuned"), name, model, args.capacity, delete_by)
        value = receipt(lifecycle_paths(args.run, "tuned")[1])
    elif args.action == "score":
        created = json.loads((folder / "deployment-create.json").read_text(encoding="utf-8"))
        common = {"max_tokens": 16000, "workers": 1, "reasoning_effort": None, "deadline": args.deadline}
        tuned = score_r2.score(Namespace(deployment=name, model=created["model"], key="tuned-" + args.run, **common))
        frontier = score_r2.score(Namespace(deployment=FRONTIER[0], model=FRONTIER[1], key="frontier", **common))
        if tuned.get("complete") is False or frontier.get("complete") is False:
            # Partial: the cached answers stay; a later finish asks only for the rest.
            print(json.dumps({"tuned": tuned, "frontier": frontier}, indent=2))
            sys.exit(PARTIAL)
        report = score_r2.report(Namespace(run=args.run, tuned="tuned-" + args.run, frontier="frontier"))
        value = {"tuned": tuned, "frontier": frontier, "service": {k: report["service"][k] for k in
                 ("step0_mean_reward", "final_mean_reward", "step0_pass", "final_pass")}}
    else:
        value = release(settings, lifecycle_paths(args.run, args.lifecycle)) or {
            "lifecycle": args.lifecycle, "status": "nothing to release (no intent, or already released)"}
    print(json.dumps(value, indent=2, default=str)[:4000])


if __name__ == "__main__":
    main()
