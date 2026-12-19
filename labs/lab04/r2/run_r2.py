"""T79 cloud steps: grader check, wire files, RFT submit, step-0 probe watch, collect.

Every action writes a receipt under evidence/lab04/t79/<run>/. Run from the
repository root with the repository .venv. Paid actions (submit) register the
job in evidence/RESOURCES.md before returning.

    run_r2.py grader-check
    run_r2.py prepare --run probe1 --validation calibration
    run_r2.py submit  --run probe1 --epochs 1
    run_r2.py watch   --run probe1 --cancel-after-step0
    run_r2.py collect --run probe1
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
import repo_grader  # noqa: E402

DATA = ROOT / "data" / "packs" / "mai-code-repair-r2"
EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
LOCAL = ROOT / "outputs" / "lab04-r2"
TRAINING_MODEL = "MAI-Code-1.1-Flash-2026-09-15"
GRADER_FIELDS = ("id", "repo_files", "hidden_tests", "reference_changed_lines")
SECRET_PATTERNS = (r"(?i)(/subscriptions/)[^/\s\"?]+", r"(?i)(/resourceGroups/)[^/\s\"?]+",
                   r"(?i)(/accounts/)[^/\s\"?]+", r"(?i)(/projects/)[^/\s\"?]+")


def stamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    text = json.dumps(value, ensure_ascii=False, indent=2, default=str)
    for pattern in SECRET_PATTERNS:
        text = re.sub(pattern, r"\1[REDACTED]", text)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Atomic: a stopped process leaves the old receipt or none, never a torn one (F619).
    part = path.with_name(path.name + ".part")
    part.write_text(text + "\n", encoding="utf-8")
    os.replace(part, path)


def as_dict(value):
    from fsi_ft.jobs import as_dict as convert
    return convert(value)


def grader():
    # The reward is 0 or 0.95 to 1.0, so 0.5 separates failure from success
    # under strict or inclusive threshold semantics (as in T75's correction).
    return {**repo_grader.python_grader(), "pass_threshold": 0.5}


def rows(name):
    return [json.loads(line) for line in (DATA / name).read_text(encoding="utf-8").splitlines()]


def wire(record):
    """Messages with developer instead of system (pinned MAI example), plus grader fields."""
    messages = [dict(m, role="developer" if m["role"] == "system" else m["role"]) for m in record["messages"]]
    return {"messages": messages, **{k: record[k] for k in GRADER_FIELDS}}


def clients(settings):
    from azure.identity import AzureCliCredential
    from fsi_ft.clients import make_client
    return make_client(settings, credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=240),
                       timeout=120, max_retries=2)


def grader_check(settings, folder):
    record = rows("validation.jsonl")[0]
    item = wire(record)
    reference = "".join("### FILE: " + p + "\n```python\n" + s + "```\n" for p, s in record["reference_patch"].items())
    buggy = "".join("### FILE: " + p + "\n```python\n" + record["repo_files"][p] + "```\n" for p in record["reference_patch"])
    local = {"reference": repo_grader.evaluate(reference, item), "buggy": repo_grader.evaluate(buggy, item)}
    value = {"at": stamp(), "grader_revision": repo_grader.GRADER_REVISION, "item_id": record["id"],
             "grader_source_sha256": sha_bytes(grader()["source"].encode("utf-8")), "local": local, "checks": []}
    with clients(settings) as client:
        for operation, sample in (("validate", None), ("run-reference", reference), ("run-buggy", buggy)):
            try:
                result = (client.fine_tuning.alpha.graders.validate(grader=grader()) if sample is None else
                          client.fine_tuning.alpha.graders.run(grader=grader(), item=item, model_sample=sample))
                value["checks"].append({"operation": operation, "response": as_dict(result)})
            except Exception as exc:
                value["checks"].append({"operation": operation, "type": type(exc).__name__,
                                        "status_code": getattr(exc, "status_code", None),
                                        "body": getattr(exc, "body", None), "message": str(exc)[:400]})
            save(folder / "grader-check.json", value)
    return value


def prepare(folder, local, validation):
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    source = {"calibration": "validation.jsonl", "test": "test.jsonl"}[validation]
    if validation == "test" and not manifest.get("frozen"):
        raise SystemExit("The test split must be frozen (manifest 'frozen') before it becomes a validation file")
    local.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, records in (("train.jsonl", rows("train.jsonl")), ("validation.jsonl", rows(source))):
        text = "".join(json.dumps(wire(r), ensure_ascii=False, sort_keys=True) + "\n" for r in records)
        (local / name).write_text(text, encoding="utf-8", newline="\n")
        out[name] = {"rows": len(records), "sha256": sha_bytes(text.encode("utf-8")), "bytes": len(text.encode("utf-8"))}
    value = {"at": stamp(), "validation_source": source, "pack_files": manifest["files"],
             "generator_version": manifest["generator_version"], "grader_revision": manifest["grader_revision"],
             "prepared": out, "transform": "system role becomes developer; only messages and grader fields are uploaded"}
    save(folder / "preparation.json", value)
    return value


def same_recipe(earlier, request, seed):
    """The seed for an identical resubmission of an earlier run (O32), or exit before any upload.

    Everything but the training tier must match the earlier run's request:
    model, hyperparameters, grader, threshold and the prepared files' hashes.
    The seed is the one the service reported for the earlier job.
    """
    before = json.loads((EVIDENCE / earlier / "training-request.json").read_text(encoding="utf-8"))
    used = json.loads((EVIDENCE / earlier / "training-submit.json").read_text(encoding="utf-8"))["response"].get("seed")
    if not isinstance(used, int) or isinstance(used, bool):
        raise SystemExit(earlier + " has no recorded seed; pass --seed")
    if seed is not None and seed != used:
        raise SystemExit("--seed " + str(seed) + " differs from " + earlier + "'s seed " + str(used))
    prepared = {k: {"rows": v["rows"], "sha256": v["sha256"]} for k, v in before["preparation"].items()}
    differs = [k for k in ("model", "hyperparameters", "grader_source_sha256", "pass_threshold") if before[k] != request[k]]
    if prepared != {k: {"rows": v["rows"], "sha256": v["sha256"]} for k, v in request["preparation"].items()}:
        differs.append("preparation")
    if differs:
        raise SystemExit("Not the same recipe as " + earlier + ": " + ", ".join(differs) + " differ")
    return used


def submit(settings, folder, local, run, epochs, lr, owner_hours, model=TRAINING_MODEL, training_type="developer",
           seed=None, same_as=None):
    from fsi_ft import jobs
    from fsi_ft.cleanup import record_resource
    preparation = json.loads((folder / "preparation.json").read_text(encoding="utf-8"))
    for name, meta in preparation["prepared"].items():
        if sha_bytes((local / name).read_bytes()) != meta["sha256"]:
            raise SystemExit(name + " changed since preparation")
    if (folder / "training-submit.json").exists():
        raise SystemExit("This run already submitted a job; use a new --run key")
    hp = {"n_epochs": epochs, "batch_size": 4, "learning_rate_multiplier": lr, "compute_multiplier": 1.0,
          "eval_interval": 1, "eval_samples": 1}
    delete_by = (datetime.now(UTC) + timedelta(hours=owner_hours)).isoformat(timespec="seconds")
    recipe = {"model": model, "hyperparameters": hp, "grader_source_sha256": sha_bytes(grader()["source"].encode("utf-8")),
              "pass_threshold": 0.5, "preparation": preparation["prepared"]}
    if same_as:
        seed = same_recipe(same_as, recipe, seed)

    def registered(kind):
        return lambda value: record_resource(value["id"], kind, owner_task="T79", delete_by=delete_by)
    # One upload journal per run: the default journal is keyed by file content,
    # so a run whose train.jsonl matches an earlier probe's would replay that
    # probe's upload ID, which the probe's cleanup has already deleted.
    with clients(settings) as client:
        training = jobs.upload_file(settings, local / "train.jsonl", client=client, on_created=registered("file"),
                                    journal_path=local / "upload-train.journal.json")
        validation = jobs.upload_file(settings, local / "validation.jsonl", client=client, on_created=registered("file"),
                                      journal_path=local / "upload-validation.journal.json")
        request = {"at": stamp(), "run": run, "training_type": training_type, "training_file": training["id"],
                   "validation_file": validation["id"], "seed": seed, "same_recipe_as": same_as, **recipe}
        save(folder / "training-request.json", request)
        result = jobs.submit_rft(settings, training["id"], model=model, grader=grader(),
                                 validation_file=validation["id"], training_type=training_type, hyperparameters=hp,
                                 suffix="fsi-lab04-t79-" + run, client=client, on_created=registered("job"), seed=seed)
        # The POST cannot be undone, so a seed the service did not keep is recorded, not hidden.
        save(folder / "training-submit.json", {"at": stamp(), "response": result, "seed_requested": seed,
                                               "seed_kept": None if seed is None else result.get("seed") == seed})
    return {"id": result["id"], "status": result.get("status"), "seed": result.get("seed")}


TRAINING_STARTED = re.compile(r"Training started( \(retry \d+\))?\.")


def attempt_starts(events):
    """created_at of each attempt's start. A retried job logs
    "Training started (retry N)." for each new attempt."""
    return sorted(e["created_at"] for e in events if TRAINING_STARTED.fullmatch(e.get("message") or ""))


def attempt_of(created_at, starts):
    """1-based attempt that an event or eval run belongs to (0 before any start)."""
    return sum(1 for s in starts if s <= (created_at or 0))


def step_zero(events):
    for event in events:
        data = event.get("data") or {}
        if data.get("step") == 0 and data.get("full_valid_mean_reward") is not None:
            return event
    return None


def watch(settings, folder, cancel_after_step0, cap_minutes, poll_seconds, local=None, deadline=None,
          handoff_minutes=None):
    from fsi_ft import jobs
    job_id = json.loads((folder / "training-submit.json").read_text(encoding="utf-8"))["response"]["id"]
    started = time.time()
    if deadline:
        # An absolute guard end (for example 52 h from submission, O31): a
        # restarted watcher keeps the same horizon instead of a fresh cap.
        end = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
        if end.tzinfo is None:
            raise SystemExit("--deadline needs a UTC offset, for example 2026-12-15T08:51:08Z")
        cap_minutes = (end.timestamp() - started) / 60
        save(folder / "watch-guard.json", {"at": stamp(), "job": job_id, "deadline": end.isoformat(timespec="seconds"),
                                           "cap_minutes_from_watch_start": round(cap_minutes, 1)})
    errors = []
    written = None

    def cancel(client, reason):
        for attempt in range(6):
            try:
                result = jobs.cancel_job(settings, job_id, client=client)
                save(folder / "cancel.json", {"at": stamp(), "reason": reason, "attempt": attempt + 1, "response": result})
                return result
            except Exception as exc:
                errors.append({"at": stamp(), "cancel_error": type(exc).__name__ + ": " + str(exc)[:200]})
                save(folder / "watch-errors.json", errors[-50:])
                time.sleep(20)
        raise SystemExit("cancel failed six times; cancel " + job_id + " by hand")
    with clients(settings) as client:
        while True:
            try:
                job = jobs.get_job(settings, job_id, client=client)
                events = jobs.list_events(settings, job_id, client=client)
            except Exception as exc:  # a transient read error must not end the guard
                errors.append({"at": stamp(), "error": type(exc).__name__ + ": " + str(exc)[:200]})
                save(folder / "watch-errors.json", errors[-50:])
                if (time.time() - started) / 60 > cap_minutes:
                    cancel(client, "watch cap reached")
                    return {"cancelled": True, "reason": "cap"}
                if handoff_minutes and (time.time() - started) / 60 > handoff_minutes:
                    value = {"at": stamp(), "job": job_id, "status": None, "handoff": True,
                             "last_error": errors[-1]["error"],
                             "note": "watch window ended while the job could not be read; "
                                     "start a new watcher with the same --deadline"}
                    save(folder / "watch-handoff.json", value)
                    return value
                time.sleep(poll_seconds)
                continue
            snapshot = {"at": stamp(), "status": job.get("status"), "events": len(events)}
            if job.get("error"):  # the service's reason for a failed job, for the lead (O31 rule 5)
                snapshot["error"] = job["error"]
            # Every poll goes to the git-ignored local folder; the tracked
            # receipt changes only when the job's state changes, so a long
            # run does not keep rewriting tracked evidence (O15).
            if local is not None:
                save(local / "watch.json", snapshot)
            if written != (snapshot["status"], snapshot["events"]):
                save(folder / "watch.json", snapshot)
                written = (snapshot["status"], snapshot["events"])
            if job.get("status") in jobs.TERMINAL_STATES:
                return snapshot
            first = step_zero(events)
            if cancel_after_step0 and first is not None:
                save(folder / "step0-event.json", {"at": stamp(), "event": first})
                cancel(client, "probe: step-0 validation reward observed")
                return {"cancelled": True, "step0": first.get("data")}
            if (time.time() - started) / 60 > cap_minutes:
                cancel(client, "watch cap reached")
                return {"cancelled": True, "reason": "cap"}
            # The job runner ends a job after 24 h, so a guard longer than that is
            # handed to a new watcher with the same --deadline; never a cancel.
            if handoff_minutes and (time.time() - started) / 60 > handoff_minutes:
                value = {"at": stamp(), "job": job_id, "status": job.get("status"), "handoff": True,
                         "note": "watch window ended before the job did; start a new watcher with the same --deadline"}
                save(folder / "watch-handoff.json", value)
                return value
            time.sleep(poll_seconds)


def collect(settings, folder):
    from fsi_ft import jobs
    job_id = json.loads((folder / "training-submit.json").read_text(encoding="utf-8"))["response"]["id"]
    with clients(settings) as client:
        job = jobs.get_job(settings, job_id, client=client)
        events = jobs.list_events(settings, job_id, client=client)
        try:
            checkpoints = jobs.list_checkpoints(settings, job_id, client=client)
        except Exception as exc:
            checkpoints = {"error": type(exc).__name__ + ": " + str(exc)[:200]}
    billed = [e.get("message") for e in events if "billed" in (e.get("message") or "").lower()]
    starts = attempt_starts(events)
    rewards = [{"step": (e.get("data") or {}).get("step"), "full_valid_mean_reward": (e.get("data") or {}).get("full_valid_mean_reward"),
                "train_mean_reward": (e.get("data") or {}).get("train_mean_reward"),
                "created_at": e.get("created_at"), "attempt": attempt_of(e.get("created_at"), starts)}
               for e in events if (e.get("data") or {}).get("step") is not None]
    value = {"at": stamp(), "job": job, "billed_events": billed, "attempt_starts": starts,
             "reward_events": sorted(rewards, key=lambda r: (r["attempt"], r["step"])),
             "checkpoints": checkpoints, "events": events}
    save(folder / "collect.json", value)
    return {"status": job.get("status"), "billed_events": billed, "rewards": value["reward_events"][:6]}


def per_task(settings, folder):
    """Per-task validation results from the eval the service links to the job.

    Each validation step is an eval run named "Step N"; its output items carry
    the uploaded row (so the task id) and the grader score. A retried job
    repeats the names, so every run is kept in "runs" with its attempt, and
    "steps" holds only the last attempt's runs (the attempt that produced the
    job's outcome). The last attempt comes from the job's training history,
    never from the eval runs, so a retry that has not evaluated yet leaves
    "steps" without a final step instead of falling back to the failed
    attempt. If that attempt has no Step 0 (it resumed), Step 0 comes from
    the latest earlier attempt: it is the base model before any update
    either way. Read-only.
    """
    from fsi_ft import jobs
    job_id = json.loads((folder / "training-submit.json").read_text(encoding="utf-8"))["response"]["id"]
    with clients(settings) as client:
        job = jobs.get_job(settings, job_id, client=client)
        eval_id = job.get("eval")
        if not eval_id:
            value = {"at": stamp(), "job": job_id, "eval": None, "note": "job exposes no linked eval"}
            save(folder / "per-task.json", value)
            return value
        starts = attempt_starts(jobs.list_events(settings, job_id, client=client))
        runs = []
        for run in (as_dict(r) for r in client.evals.runs.list(eval_id, limit=100)):
            items = [as_dict(i) for i in client.evals.runs.output_items.list(run["id"], eval_id=eval_id, limit=100)]
            runs.append({
                "name": run.get("name"), "run_id": run["id"], "created_at": run.get("created_at"),
                "attempt": attempt_of(run.get("created_at"), starts),
                "status": run.get("status"), "result_counts": run.get("result_counts"),
                "items": sorted([{"task_id": (i.get("datasource_item") or {}).get("id"),
                                  "row": i.get("datasource_item_id"), "status": i.get("status"),
                                  "score": ((i.get("results") or [{}])[0]).get("score")} for i in items],
                                key=lambda x: x["row"] if x["row"] is not None else -1)})
    runs.sort(key=lambda r: (r["created_at"] or 0, r["run_id"]))
    attempt = len(starts)
    current = [r for r in runs if r["attempt"] == attempt]
    names = [r["name"] for r in current]
    ambiguous = sorted({n for n in names if names.count(n) > 1})
    step0_attempt = attempt
    if "Step 0" not in names:
        earlier = [r for r in runs if r["name"] == "Step 0" and r["attempt"] < attempt]
        if earlier:
            current = [earlier[-1]] + current
            step0_attempt = earlier[-1]["attempt"]
    keep = ("run_id", "created_at", "attempt", "status", "result_counts", "items")
    steps = {r["name"]: {k: r[k] for k in keep} for r in current}
    value = {"at": stamp(), "job": job_id, "eval": eval_id, "job_status": job.get("status"),
             "fine_tuned_model": job.get("fine_tuned_model"), "attempt_starts": starts, "attempt": attempt,
             "step0_attempt": step0_attempt, "ambiguous_steps": ambiguous, "steps": steps, "runs": runs,
             "note": "Service validation results per task and step; step 0 precedes any training update. "
                     "'steps' is the last attempt; 'runs' keeps every eval run of every attempt."}
    save(folder / "per-task.json", value)
    return {"eval": eval_id, "attempt": attempt, "ambiguous_steps": ambiguous,
            "steps": {k: v["result_counts"] for k, v in steps.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["grader-check", "prepare", "submit", "watch", "collect", "per-task"])
    parser.add_argument("--run", default="checks")
    parser.add_argument("--validation", choices=["calibration", "test"], default="calibration")
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--lr", type=float, default=1.0)
    parser.add_argument("--owner-hours", type=float, default=6)
    parser.add_argument("--cancel-after-step0", action="store_true")
    parser.add_argument("--cap-minutes", type=float, default=90)
    parser.add_argument("--deadline", help="watch only: absolute UTC end of the cost guard (ISO 8601); replaces --cap-minutes")
    parser.add_argument("--handoff-minutes", type=float,
                        help="watch only: stop watching (exit 3, no cancel) after this many minutes if the job still runs")
    parser.add_argument("--poll-seconds", type=float, default=60)
    parser.add_argument("--model", default=TRAINING_MODEL,
                        help="base model to train (submit only), for example a MAI-Code-2-Flash version once admitted")
    parser.add_argument("--training-type", choices=["developer", "global", "standard", "datazone"], default="developer",
                        help="submit only: training tier (O32 prefers global or standard capacity when offered)")
    parser.add_argument("--seed", type=int, help="submit only: the service's reproducibility seed")
    parser.add_argument("--same-as", help="submit only: resubmit this earlier run's recipe and seed, for example main1; "
                                          "refuses before any upload unless model, hyperparameters, grader and data match")
    args = parser.parse_args()
    os.chdir(ROOT)
    from fsi_ft.config import Settings
    settings = Settings.load()
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    folder, local = EVIDENCE / args.run, LOCAL / args.run
    if args.action == "grader-check":
        value = grader_check(settings, folder)
        value = {"checks": [c["operation"] + ":" + str(c.get("status_code") or "ok") for c in value["checks"]], "local": value["local"]}
    elif args.action == "prepare":
        value = prepare(folder, local, args.validation)
    elif args.action == "submit":
        value = submit(settings, folder, local, args.run, args.epochs, args.lr, args.owner_hours, args.model,
                       args.training_type, args.seed, args.same_as)
    elif args.action == "watch":
        value = watch(settings, folder, args.cancel_after_step0, args.cap_minutes, args.poll_seconds, local, args.deadline,
                      args.handoff_minutes)
        if value.get("handoff"):
            print(json.dumps(value, indent=2, default=str))
            sys.exit(3)
    elif args.action == "per-task":
        value = per_task(settings, folder)
    else:
        value = collect(settings, folder)
    print(json.dumps(value, indent=2, default=str)[:4000])


if __name__ == "__main__":
    main()
