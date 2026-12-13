"""Bounded optional RFT operations. Invoke live actions through BuildCoordinator jobs.

No action is implicit. The submit command requires an existing spend reservation,
a checked grader and a running independent watchdog before the training POST.
The 55-minute cancellation trigger plus five-minute buffer estimates USD 80 at
the pinned USD 80/job-hour rate. This is a client-side bound, not a service cap.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

from fsi_ft import jobs
from fsi_ft.cleanup import record_resource, read_registry, _mark
from fsi_ft.data import hash_file
from labs.lab00.run_cloud import save as _save, stamp
from labs.lab04.run_cloud import agentbus_command, live_client, read_agentbus_status
from labs.lab02.preview_rft import grader_config, prepare

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "outputs/lab02/preview"
EVIDENCE = ROOT / "evidence/lab02/preview"
REGISTRY = ROOT / "evidence/RESOURCES.md"
SPEND = ROOT / "evidence/SPEND.md"
MODEL = "gpt-oss-120b"
CANCEL_AFTER = 55 * 60
CANCEL_BUFFER = 5 * 60
HYPERPARAMETERS = {"n_epochs": 1, "batch_size": 4, "eval_samples": 1, "compute_multiplier": 1}
TERMINAL = jobs.TERMINAL_STATES | {"canceled"}


def save(path, value, settings=None):
    if settings is not None:
        # Service metadata can contain scopes other than the configured project.
        # Preserve model/asset suffixes but never publish account/project names.
        value = json.loads(re.sub(r'azureai://accounts/[^/"\\]+/projects/[^/"\\]+',
            'azureai://accounts/[REDACTED]/projects/[REDACTED]',
            json.dumps(value, default=str)))
    return _save(path, value, settings)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def error_receipt(exc):
    code = getattr(exc, "code", None)
    return {"type": type(exc).__name__, "status_code": getattr(exc, "status_code", None),
            "code": code if isinstance(code, str) else None, "message": str(exc),
            "body": getattr(exc, "body", None)}


def require_enabled():
    if read_agentbus_status()["state"] not in {"enabled", "not_applicable"}:
        raise RuntimeError("BuildCoordinator is disabled or unavailable; no new operation started")


class DisableCheck:
    def __init__(self):
        self.count = 0

    def __call__(self):
        state = read_agentbus_status()["state"]
        self.count = self.count + 1 if state == "disabled" else 0
        return self.count >= 2


def folder_for(key):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,35}", key):
        raise ValueError("key must be a short lowercase workshop identifier")
    return LOCAL / "submissions" / key


@contextmanager
def lock(path, timeout=30):
    path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + timeout
    while True:
        try:
            handle = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(handle)
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise RuntimeError("Live operation is locked; reconcile its owner before retrying")
            time.sleep(0.1)
    try:
        yield
    finally:
        path.unlink()


def register(settings, key, kind):
    def created(value):
        prefix = "ftjob" if kind == "job" else "file"
        if not re.fullmatch(prefix + r"-[A-Za-z0-9_-]+", value.get("id", "")):
            raise ValueError("Unexpected resource identifier; preserve submission journal")
        # Preserve the service ID before touching the shared registry.
        save(EVIDENCE / key / f"created-{kind}-{value['id']}.json",
             {"at": stamp(), "type": kind, "response": value}, settings)
        with lock(LOCAL / "registry.lock"):
            record_resource(value["id"], kind, owner_task="T11", registry=REGISTRY,
                            delete_by=(datetime.now(UTC) + (timedelta(minutes=60) if kind == "job" else
                                                          timedelta(hours=48))).isoformat(timespec="seconds"))
    return created


def mark_terminal(job):
    with lock(LOCAL / "registry.lock"):
        for item in read_registry(REGISTRY):
            if item.type == "job" and item.name == job["id"] and item.owner_task == "T11":
                _mark(REGISTRY, item, "cancelled" if job["status"] in {"cancelled", "canceled"} else "terminal")


def check_budget(path):
    budget = load(path)
    required = {"owner_task": "T11", "estimate_usd": 80, "hourly_training_usd": 80,
                "cancel_after_minutes": 55, "cancellation_buffer_minutes": 5}
    if any(budget.get(key) != value for key, value in required.items()):
        raise ValueError("The budget receipt must reserve USD 80 for 55 minutes plus five-minute buffer")
    total = budget.get("project_total_after_usd")
    if isinstance(total, bool) or not isinstance(total, (float, int)) or not math.isfinite(total) or total < 80:
        raise ValueError("The budget receipt requires a finite total including this reservation")
    if total > 1500:
        raise ValueError("This bounded runner does not admit reservations above the USD 1500 project cap (O6)")
    entry = budget.get("spend_entry")
    if not isinstance(entry, str) or not entry.strip() or entry not in SPEND.read_text(encoding="utf-8"):
        raise ValueError("The budget receipt must identify its existing evidence/SPEND.md reservation")
    return budget


def context(settings, prepared, budget, route, key):
    # Reconstruct only an explicitly recorded transform, then require exact
    # source/output reuse. A tampered transform or changed artifact is refused.
    saved_manifest = load(prepared / "manifest.json")
    message_format = saved_manifest.get("training_message_transform", {}).get("name", "original")
    manifest = prepare(prepared, message_format=message_format)
    if {s: v["rows"] for s, v in manifest["prepared_splits"].items()} != {"train": 1000, "val": 100}:
        raise ValueError("Full RFT requires the 1000/100 frozen Track A train/validation rows")
    return {"schema_version": 1, "model": MODEL, "route": route, "suffix": f"fsi-lab02-rft-{key}",
            "endpoint_sha256": digest(settings.project_endpoint if route == "project" else settings.openai_endpoint),
            "prepared_manifest_sha256": hash_file(prepared / "manifest.json"),
            "training_sha256": hash_file(prepared / "train.rft.jsonl"),
            "validation_sha256": hash_file(prepared / "val.rft.jsonl"),
            "grader_sha256": digest(grader_config()), "hyperparameters": HYPERPARAMETERS,
            "budget_sha256": hash_file(budget), "spend_entry": check_budget(budget)["spend_entry"]}


def grader_check(settings, client, key, route="openai"):
    receipt = {"at": stamp(), "grader_sha256": digest(grader_config()), "checks": [], "route": route,
               "endpoint_sha256": digest(settings.project_endpoint if route == "project" else settings.openai_endpoint)}
    api = client.with_options(max_retries=0).fine_tuning.alpha.graders
    for operation, sample, expected in [("validate", None, None), ("known-pass", '{"code":"UNKNOWN"}', 1),
                                        ("known-fail", '{"code":"WRONG"}', 0),
                                        ("extra-field", '{"code":"UNKNOWN","extra":true}', 0)]:
        try:
            response = jobs.as_dict(api.validate(grader=grader_config()) if sample is None else
                                   api.run(grader=grader_config(), model_sample=sample,
                                           item={"reference_code": "UNKNOWN"}))
            passed = sample is None or response.get("reward") == expected
            receipt["checks"].append({"operation": operation, "response": response,
                                      "expected_reward": expected, "passed": passed})
        except Exception as exc:
            receipt["checks"].append({"operation": operation, "passed": False, "error": error_receipt(exc)})
        save(EVIDENCE / key / "grader-check.json", receipt, settings)
    receipt["passed"] = all(item["passed"] for item in receipt["checks"])
    save(EVIDENCE / key / "grader-check.json", receipt, settings)
    return receipt


def watchdog_status(job_id):
    result = subprocess.run([agentbus_command(), "job", "status", job_id], cwd=ROOT,
                            capture_output=True, text=True, timeout=20, check=True)
    return json.loads(result.stdout)


def ensure_ready(folder, generation):
    ready = load(folder / "watchdog-ready.json")
    start = load(folder / "watchdog-start.json")
    if (ready.get("generation") != generation or start.get("generation") != generation
            or ready.get("state") != "watching" or not 0 <= time.time() - ready.get("heartbeat", 0) < 30):
        raise RuntimeError("Independent watchdog readiness is stale or mismatched")
    status = watchdog_status(start["job_id"])
    if status.get("status") != "running" or status.get("process_alive") is not True or status.get("task") != "T11":
        raise RuntimeError("Independent BuildCoordinator watchdog is not running")
    if time.time() >= ready["deadline"]:
        raise RuntimeError("Training budget deadline has already passed")
    return ready


def start_watchdog(folder, route, key):
    intent_path = folder / "watchdog-intent.json"
    previous = load(intent_path) if intent_path.exists() else {}
    if previous and (folder / "watchdog-start.json").exists():
        prior_start = load(folder / "watchdog-start.json")
        prior_status = watchdog_status(prior_start["job_id"])
        if prior_status.get("status") == "running":
            # Never launch a second durable owner when the first is alive.
            return ensure_ready(folder, previous["generation"])
    start = time.time()
    intent = {"generation": uuid.uuid4().hex, "started": start, "route": route, "key": key,
              "deadline": min(previous.get("deadline", start + CANCEL_AFTER), start + CANCEL_AFTER)}
    save(intent_path, intent)
    command = [agentbus_command(), "job", "start", "--task", "T11", "--name", "lab02-rft-cap-watchdog",
               "--cwd", str(ROOT), "--timeout-minutes", "75", "--", sys.executable, "-m", "labs.lab02.run_preview",
               "watchdog", "--key", key, "--route", route]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=60, check=True)
    started = json.loads(result.stdout)
    save(folder / "watchdog-start.json", {"generation": intent["generation"], "job_id": started["job_id"], "at": stamp()})
    until = time.monotonic() + 120
    while time.monotonic() < until:
        try:
            return ensure_ready(folder, intent["generation"])
        except (FileNotFoundError, RuntimeError, json.JSONDecodeError):
            time.sleep(2)
    raise TimeoutError("Independent watchdog did not become ready; no training POST sent")


def bound_deadline(job, original_deadline):
    created = job.get("created_at")
    if isinstance(created, bool) or not isinstance(created, (int, float)) or not math.isfinite(created):
        raise ValueError("Job lacks a finite creation timestamp; cancel instead of extending the bound")
    return min(original_deadline, created + CANCEL_AFTER)


def cancellation(settings, client, job_id, key, reason):
    attempts = []
    until = time.monotonic() + CANCEL_BUFFER
    requested = False
    while time.monotonic() < until:
        bounded = client.with_options(timeout=min(20, max(1, until - time.monotonic())), max_retries=0)
        try:
            # Inspect first; a retry never blindly cancels an already terminal job.
            job = jobs.get_job(settings, job_id, client=bounded)
            attempts.append({"at": stamp(), "operation": "retrieve", "response": job})
            if job.get("status") in TERMINAL:
                mark_terminal(job)
                save(EVIDENCE / key / "training-cancel.json", {"reason": reason, "attempts": attempts, "confirmed": True}, settings)
                return job
            if not requested:
                result = jobs.cancel_job(settings, job_id, client=bounded)
                requested = True
                attempts.append({"at": stamp(), "operation": "cancel", "response": result})
                if result.get("status") in TERMINAL:
                    mark_terminal(result)
                    save(EVIDENCE / key / "training-cancel.json", {"reason": reason, "attempts": attempts, "confirmed": True}, settings)
                    return result
        except Exception as exc:
            attempts.append({"at": stamp(), "error": error_receipt(exc)})
        save(EVIDENCE / key / "training-cancel.json", {"reason": reason, "attempts": attempts, "confirmed": False}, settings)
        time.sleep(min(10, max(0, until - time.monotonic())))
    raise RuntimeError("Cancellation remains unconfirmed; preserve the job ID and escalate immediately")


def reconciled_job(client, state, intent):
    """Recover only an exact unique match to this attempt's unique uploaded files."""
    if state.get("response", {}).get("id"):
        return state["response"]["id"]
    contract = state.get("contract", {})
    expected_grader = contract.get("method", {}).get("reinforcement", {}).get("grader")
    matches = []
    for job in jobs._all_pages(client.fine_tuning.jobs.list(limit=100)):
        observed_method = job.get("method") or {}
        if observed_method.get("type") != "reinforcement":
            continue
        observed_grader = (observed_method.get("reinforcement") or {}).get("grader") or {}
        # The service drops the grader name and adds nullable union fields and
        # an image tag. Bind ownership to the executable type/source instead.
        same_grader = (isinstance(expected_grader, dict)
                       and expected_grader.get("type") == observed_grader.get("type") == "python"
                       and isinstance(expected_grader.get("source"), str)
                       and expected_grader["source"] == observed_grader.get("source"))
        if (job.get("model") == contract.get("model")
                and job.get("training_file") == contract.get("training_file")
                and job.get("validation_file") == contract.get("validation_file")
                and job.get("method", {}).get("type") == "reinforcement"
                and same_grader
                and isinstance(job.get("created_at"), (int, float))
                and job["created_at"] >= intent["started"] - 60):
            matches.append(job["id"])
    if len(matches) > 1:
        raise RuntimeError("Multiple jobs match the pending submission; no automatic ownership guess")
    return matches[0] if matches else None


def watchdog(settings, client, folder, key):
    intent = load(folder / "watchdog-intent.json")
    verify_origin(settings, folder, intent["route"])
    ready_path = folder / "watchdog-ready.json"
    disabled = DisableCheck()
    job_id = None
    # An overdue recovery still needs a cancellation window. It must not skip
    # the owned job merely because the original training deadline is past.
    stop_at = max(time.time(), intent["deadline"]) + CANCEL_BUFFER
    try:
        while time.time() < stop_at:
            if load(folder / "watchdog-intent.json")["generation"] != intent["generation"]:
                return {"status": "watchdog generation superseded"}
            save(ready_path, {"generation": intent["generation"], "state": "watching", "heartbeat": time.time(),
                              "deadline": intent["deadline"]})
            journal = folder / "job.json"
            state = load(journal) if journal.exists() else None
            if state and state.get("status") in {"rejected", "not_sent"}:
                return {"status": "submission rejected"}
            if not state:
                if disabled() or time.time() - intent["started"] >= 600:
                    return {"status": "no submission"}
            else:
                try:
                    job_id = reconciled_job(client, state, intent)
                    if job_id:
                        if "response" not in state:
                            save(folder / "reconciled-job.json", {"id": job_id, "at": stamp(),
                                                                  "basis": "exact unique files/model/grader/time match"})
                        if time.time() >= intent["deadline"] or disabled():
                            return cancellation(settings, client, job_id, key, "independent watchdog cap or confirmed BuildCoordinator disable")
                        job = jobs.get_job(settings, job_id, client=client.with_options(timeout=20, max_retries=0))
                        if job.get("status") in TERMINAL:
                            mark_terminal(job)
                            return job
                        intent["deadline"] = bound_deadline(job, intent["deadline"])
                        if time.time() >= intent["deadline"]:
                            return cancellation(settings, client, job_id, key, "original creation deadline already passed")
                    elif disabled():
                        save(EVIDENCE / key / "watchdog-unresolved.json", {"at": stamp(), "status": "pending POST outcome; no exact job match"}, settings)
                except Exception as exc:
                    save(EVIDENCE / key / "watchdog-error.json", {"at": stamp(), "job_id": job_id,
                                                                 "deadline": intent["deadline"], "error": error_receipt(exc)}, settings)
                    if job_id and isinstance(exc, ValueError):
                        return cancellation(settings, client, job_id, key, "cannot prove original job deadline")
            time.sleep(min(10, max(0, stop_at - time.time())))
        raise RuntimeError("Watchdog expired without confirmed terminal state; urgent reconciliation required")
    finally:
        if not ready_path.exists() or load(ready_path).get("generation") == intent["generation"]:
            save(ready_path, {"generation": intent["generation"], "state": "stopped", "heartbeat": time.time(),
                              "deadline": intent["deadline"]})


def verify_origin(settings, folder, route):
    identity = load(folder / "context.json")
    endpoint = settings.project_endpoint if route == "project" else settings.openai_endpoint
    if identity["route"] != route or identity["endpoint_sha256"] != digest(endpoint):
        raise ValueError("Recovery endpoint or route differs from the recorded origin")
    return identity


def monitor(settings, client, job_id, folder, key):
    deadline = load(folder / "watchdog-intent.json")["deadline"]
    disabled = DisableCheck()
    failures = 0
    try:
        while True:
            if time.time() >= deadline or disabled():
                return cancellation(settings, client, job_id, key, "monitor cap or confirmed BuildCoordinator disable")
            try:
                job = jobs.get_job(settings, job_id, client=client.with_options(timeout=20, max_retries=0))
                failures = 0
            except Exception as exc:
                failures += 1
                save(EVIDENCE / key / "monitor-error.json", {"at": stamp(), "consecutive_failures": failures,
                                                             "error": error_receipt(exc)}, settings)
                if failures >= 5:
                    raise RuntimeError("Five consecutive monitoring failures") from exc
                time.sleep(min(10, max(0, deadline - time.time())))
                continue
            save(EVIDENCE / key / "training-status.json", job, settings)
            if job.get("status") in TERMINAL:
                mark_terminal(job)
                for name, operation in [("training-events", jobs.list_events), ("training-checkpoints", jobs.list_checkpoints)]:
                    try:
                        save(EVIDENCE / key / f"{name}.json", operation(settings, job_id, client=client), settings)
                    except Exception as exc:
                        save(EVIDENCE / key / f"{name}-error.json", error_receipt(exc), settings)
                return job
            deadline = bound_deadline(job, deadline)
            time.sleep(min(15, max(0, deadline - time.time())))
    except BaseException:
        cancellation(settings, client, job_id, key, "monitor interrupted or failed")
        raise


def submit(settings, client, prepared, budget, route, key):
    folder = folder_for(key)
    with lock(folder / "submission.lock"):
        require_enabled()
        identity = context(settings, prepared, budget, route, key)
        context_path = folder / "context.json"
        if context_path.exists() and load(context_path) != identity:
            raise ValueError("Saved submission belongs to different data, grader, endpoint, route or budget")
        for other in folder.parent.glob("*/context.json"):
            if other != context_path and load(other).get("spend_entry") == identity["spend_entry"]:
                raise ValueError("This spend reservation already belongs to another submission")
        journal = folder / "job.json"
        if journal.exists():
            state = load(journal)
            if state.get("status") != "recorded":
                raise RuntimeError("Prior job POST was rejected or ambiguous; no automatic resubmission")
            intent_path = folder / "watchdog-intent.json"
            if intent_path.exists() and time.time() >= load(intent_path)["deadline"]:
                return cancellation(settings, client, state["response"]["id"], key, "resumed after original deadline")
            start_watchdog(folder, route, key)
            return monitor(settings, client, state["response"]["id"], folder, key)
        receipt = load(EVIDENCE / key / "grader-check.json")
        if (receipt.get("passed") is not True or receipt.get("grader_sha256") != identity["grader_sha256"]
                or receipt.get("route") != identity["route"] or receipt.get("endpoint_sha256") != identity["endpoint_sha256"]):
            raise ValueError("A passing live check of this exact grader is required before submission")
        save(context_path, identity)
        inputs = {}
        for split, label in [("train", "training"), ("val", "validation")]:
            require_enabled()
            inputs[label] = jobs.upload_file(settings, prepared / f"{split}.rft.jsonl", client=client,
                                            journal_path=folder / f"{label}.json", on_created=register(settings, key, "file"),
                                            timeout=180, poll_interval=5)
        ready = start_watchdog(folder, route, key)
        require_enabled()
        ensure_ready(folder, ready["generation"])
        save(EVIDENCE / key / "training-request.json", {"at": stamp(), **identity, "training_rows": 1000,
             "validation_rows": 100, "training_file": inputs["training"]["id"], "validation_file": inputs["validation"]["id"],
             "training_type": "GlobalStandard", "grader": grader_config(), "cancel_after_minutes": 55,
             "cancellation_buffer_minutes": 5, "estimate_usd": 80, "watchdog": ready}, settings)
        try:
            created = jobs.submit_rft(settings, inputs["training"]["id"], validation_file=inputs["validation"]["id"],
                                      model=MODEL, grader=grader_config(), training_type="global",
                                      hyperparameters=HYPERPARAMETERS, suffix=identity["suffix"], client=client,
                                      journal_path=journal, on_created=register(settings, key, "job"))
            save(EVIDENCE / key / "training-submit.json", {"at": stamp(), "response": created}, settings)
        except Exception as exc:
            save(EVIDENCE / key / "training-submit-error.json", {"at": stamp(), "error": error_receipt(exc)}, settings)
            state = load(journal) if journal.exists() else {}
            if state.get("response", {}).get("id"):
                cancellation(settings, client, state["response"]["id"], key, "submission receipt/registration failed")
            raise
        return monitor(settings, client, created["id"], folder, key)


def cleanup_files(settings, client, folder, key, route):
    """Delete only exact uploaded IDs whose origin and terminal job are proven."""
    with lock(folder / "submission.lock"):
        verify_origin(settings, folder, route)
        journal = folder / "job.json"
        if journal.exists():
            state = load(journal)
            if state.get("status") not in {"recorded", "rejected", "not_sent"}:
                raise RuntimeError("Unknown job outcome; preserve all uploaded files")
            if state.get("status") == "recorded":
                job = jobs.get_job(settings, state["response"]["id"], client=client)
                if job.get("status") not in TERMINAL:
                    raise RuntimeError("Job is still active; preserve its uploaded files")
                mark_terminal(job)
        deleted = []
        for label in ("training", "validation"):
            path = folder / f"{label}.json"
            if not path.exists():
                continue
            state = load(path)
            if state.get("status") != "recorded":
                raise RuntimeError("Upload outcome is unknown; no deletion")
            if state["contract"].get("endpoint_sha256") != hashlib.sha256(settings.openai_endpoint.encode()).hexdigest():
                raise ValueError("Upload endpoint binding differs")
            file_id = state["response"]["id"]
            with lock(LOCAL / "registry.lock"):
                owned = [item for item in read_registry(REGISTRY) if item.name == file_id and item.type == "file" and item.owner_task == "T11"]
                if not owned:
                    raise RuntimeError("Upload lacks T11 ownership in resource registry")
                if owned[-1].status in {"deleted", "already_absent"}:
                    continue
            from openai import NotFoundError
            try:
                response = jobs.as_dict(client.with_options(max_retries=0).files.delete(file_id))
                if response.get("deleted") is not True:
                    raise RuntimeError("File deletion was not confirmed")
            except NotFoundError:
                response = {"id": file_id, "deleted": True, "already_absent": True}
            deleted.append(response)
            save(EVIDENCE / key / "inputs-cleanup.json", {"at": stamp(), "deleted": deleted}, settings)
            with lock(LOCAL / "registry.lock"):
                current = next(item for item in read_registry(REGISTRY) if item.name == file_id and item.type == "file" and item.owner_task == "T11")
                _mark(REGISTRY, current, "deleted")
        return {"deleted": deleted}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["grader-check", "submit", "monitor", "watchdog", "cancel", "cleanup-files"])
    parser.add_argument("--key", default="oss120b-v1")
    parser.add_argument("--route", choices=["openai", "project"], default="openai")
    parser.add_argument("--prepared-dir", type=Path, default=LOCAL / "prepared/trackA")
    parser.add_argument("--budget-receipt", type=Path)
    args = parser.parse_args(argv)
    os.chdir(ROOT)
    folder = folder_for(args.key)
    # Recovery must still cancel/delete owned resources after BuildCoordinator is off.
    if args.action in {"grader-check", "submit"}:
        require_enabled()
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    settings = Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=30)
    try:
        with live_client(settings, credential, args.route, timeout=30, max_retries=0) as client:
            if args.action == "grader-check":
                result = grader_check(settings, client, args.key, args.route)
            elif args.action == "submit":
                if args.budget_receipt is None:
                    raise ValueError("submit requires --budget-receipt")
                result = submit(settings, client, args.prepared_dir.resolve(), args.budget_receipt.resolve(), args.route, args.key)
            elif args.action == "watchdog":
                result = watchdog(settings, client, folder, args.key)
            elif args.action == "cleanup-files":
                result = cleanup_files(settings, client, folder, args.key, args.route)
            else:
                state = load(folder / "job.json")
                if state.get("status") != "recorded":
                    raise RuntimeError("No recorded job; inspect pending/reconciled evidence before recovery")
                verify_origin(settings, folder, args.route)
                job_id = state["response"]["id"]
                result = (monitor(settings, client, job_id, folder, args.key) if args.action == "monitor" else
                          cancellation(settings, client, job_id, args.key, "explicit owned-job cancellation"))
            save(EVIDENCE / args.key / f"{args.action}-result.json", {"at": stamp(), "result": result}, settings)
            print(json.dumps({"action": args.action, "key": args.key, "status": result.get("status"), "passed": result.get("passed")}))
            return 1 if args.action == "grader-check" and result.get("passed") is not True else 0
    except Exception as exc:
        save(EVIDENCE / args.key / f"{args.action}-error.json", {"at": stamp(), "error": error_receipt(exc)}, settings)
        print(json.dumps({"action": args.action, "key": args.key, "status": "error", "type": type(exc).__name__}))
        return 1
    finally:
        credential.close()


if __name__ == "__main__":
    raise SystemExit(main())
