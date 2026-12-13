"""Explicit takeover of an existing T11 RFT watchdog. Never submits training.

Prepare a fresh local receipt after recording the added spend reservation. Start
``watch`` as a durable BuildCoordinator job. Keep both old durable processes alive until
this process publishes ``awaiting_handoff``. The parent checks that readiness and
stops the old jobs with BuildCoordinator; this module never stops another process.

The only service mutation is bounded cancellation of the exact recorded job.
Pause is not assumed from an SDK method: the pinned native RFT recipe does not
establish pause support for this model/route. No adapter usability is inferred.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shlex
import time
import uuid

from fsi_ft import jobs
from fsi_ft.data import hash_file
from labs.lab02 import run_preview as original

TRIGGER_SECONDS = 195 * 60
ABSOLUTE_SECONDS = 210 * 60
ALLOWANCE_USD = 280
FRESH_SECONDS = 300
MAX_CONSECUTIVE_READ_FAILURES = 3
SOURCE = ("https://github.com/microsoft-foundry/fine-tuning/tree/"
          "295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown")


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def transient_read_failure(exc):
    """Only GET transport failures and retryable HTTP responses may be retried."""
    from openai import APIConnectionError, APIStatusError
    return (isinstance(exc, (APIConnectionError, TimeoutError))
            or isinstance(exc, APIStatusError)
            and (exc.status_code in {408, 429} or exc.status_code >= 500))


def repository_path(value):
    path = (original.ROOT / value).resolve()
    if not path.is_relative_to(original.ROOT.resolve()):
        raise ValueError("Receipt path must remain inside this repository")
    return path


def legacy_status(spec, key, route, *, lookup=original.watchdog_status):
    status = lookup(spec["job_id"])
    command = status.get("command", "")
    tokens = [token.strip('\"\'') for token in shlex.split(command, posix=False)]
    prefix = ["-m", "labs.lab02.run_preview", spec["action"]]
    if (status.get("job_id") != spec["job_id"] or status.get("task") != "T11"
            or original.digest(command) != spec["command_sha256"]
            or not any(tokens[i:i + 3] == prefix for i in range(max(0, len(tokens) - 2)))):
        raise ValueError("Legacy durable process identity differs from the reviewed receipt")
    for flag, expected in [("--key", key), ("--route", route)]:
        if tokens.count(flag) != 1 or tokens.index(flag) + 1 >= len(tokens) or tokens[tokens.index(flag) + 1] != expected:
            raise ValueError("Legacy durable command targets a different key or route")
    return status


def inspect_origin(settings, folder, route, *, state_override=None):
    context = original.verify_origin(settings, folder, route)
    state = original.load(folder / "job.json") if state_override is None else state_override
    contract, response = state.get("contract", {}), state.get("response", {})
    if (state.get("status") != "recorded" or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", response.get("id", ""))
            or context.get("model") != original.MODEL or contract.get("model") != original.MODEL
            or response.get("model") != original.MODEL or not number(response.get("created_at"))
            or contract.get("endpoint_sha256") != hashlib.sha256(settings.openai_endpoint.encode()).hexdigest()
            or contract.get("method", {}).get("type") != "reinforcement"):
        raise ValueError("Only the exact recorded native RFT journal can be extended")
    reinforcement = contract["method"].get("reinforcement", {})
    if (original.digest(reinforcement.get("grader")) != context.get("grader_sha256")
            or reinforcement.get("hyperparameters") != context.get("hyperparameters")
            or contract.get("suffix") != context.get("suffix")):
        raise ValueError("Original context and submitted grader/hyperparameters differ")
    for label, field, digest_field in [("training", "training_file", "training_sha256"),
                                       ("validation", "validation_file", "validation_sha256")]:
        upload = original.load(folder / f"{label}.json")
        if (upload.get("status") != "recorded" or upload.get("contract", {}).get("sha256") != context.get(digest_field)
                or upload.get("contract", {}).get("endpoint_sha256") != contract["endpoint_sha256"]
                or upload.get("response", {}).get("id") != contract.get(field)
                or response.get(field) != contract.get(field)):
            raise ValueError("Original uploaded-file journal does not match the submitted job")
    return context, state


def verify_remote(job, state):
    reference, contract = state["response"], state["contract"]
    for field in ("id", "created_at", "model", "training_file", "validation_file"):
        if job.get(field) != reference.get(field):
            raise ValueError(f"Retrieved job differs from the recorded origin: {field}")
    observed = job.get("method", {})
    expected = contract["method"]["reinforcement"]
    actual = observed.get("reinforcement", {})
    if (observed.get("type") != "reinforcement" or actual.get("grader", {}).get("type") != "python"
            or actual.get("grader", {}).get("source") != expected["grader"]["source"]):
        raise ValueError("Retrieved job grader differs from the recorded origin")
    unreported = []
    for key, value in expected["hyperparameters"].items():
        reported = actual.get("hyperparameters", {}).get(key)
        if key == "compute_multiplier" and reported is None:
            unreported.append(key)
        elif reported != value:
            raise ValueError(f"Retrieved job hyperparameter differs from the recorded origin: {key}")
    return {"identity": "exact job ID, creation time, model, input files and grader verified",
            "unreported_hyperparameters": unreported,
            "compute_multiplier": "UNREPORTED" if "compute_multiplier" in unreported else actual.get("hyperparameters", {}).get("compute_multiplier")}


def validate_receipt(settings, folder, path, *, now=None):
    now = time.time() if now is None else now
    receipt = original.load(path)
    generation = receipt.get("generation", "")
    if not re.fullmatch(r"[a-f0-9]{32}", generation):
        raise ValueError("Fresh extension generation is required")
    expected_path = folder / "extensions" / generation / "budget.json"
    if path.resolve() != expected_path.resolve():
        raise ValueError("Extension receipt is outside its generation directory")
    route = receipt.get("route")
    if route not in {"openai", "project"} or receipt.get("key") != folder.name:
        raise ValueError("Extension route/key is invalid")
    context, state = inspect_origin(settings, folder, route)
    intent = original.load(folder / "watchdog-intent.json")
    start = original.load(folder / "watchdog-start.json")
    for filename, field in [("context.json", "context_sha256"), ("job.json", "journal_sha256"),
                            ("watchdog-intent.json", "watchdog_intent_sha256"),
                            ("watchdog-start.json", "watchdog_start_sha256")]:
        if receipt.get(field) != hash_file(folder / filename):
            raise ValueError(f"Original artifact changed: {filename}")
    issued = receipt.get("issued_at")
    created = state["response"]["created_at"]
    if (not number(issued) or not 0 <= now - issued <= FRESH_SECONDS
            or receipt.get("job_id") != state["response"]["id"]
            or receipt.get("endpoint_sha256") != context["endpoint_sha256"]
            or receipt.get("created_at") != created or receipt.get("old_deadline") != intent.get("deadline")
            or receipt.get("old_generation") != intent.get("generation")
            or intent.get("generation") != start.get("generation") or intent.get("route") != route
            or receipt.get("cancel_at") != created + TRIGGER_SECONDS
            or receipt.get("absolute_deadline") != created + ABSOLUTE_SECONDS
            or not number(intent.get("deadline")) or not now < intent["deadline"] < receipt["cancel_at"]):
        raise ValueError("Extension must be fresh and bind the exact original and absolute deadlines")
    fixed = {"owner_task": "T11", "estimate_usd": 280, "prior_estimate_usd": 80,
             "additional_reservation_usd": 200, "hourly_training_usd": 80,
             "cancellation_buffer_seconds": 900, "stop_policy": "cancel"}
    if any(receipt.get(k) != v for k, v in fixed.items()):
        raise ValueError("Extension requires USD 280 total, including the fifteen-minute cleanup buffer")
    total = receipt.get("project_total_after_usd")
    if not number(total) or not ALLOWANCE_USD <= total <= 1500:
        raise ValueError("Extension exceeds approved project spend or lacks a finite total")
    budget_path = repository_path(receipt.get("original_budget_path", ""))
    if hash_file(budget_path) != context.get("budget_sha256"):
        raise ValueError("Original budget receipt changed")
    original_budget = original.load(budget_path)
    if (original_budget.get("estimate_usd") != 80 or original_budget.get("owner_task") != "T11"
            or original_budget.get("spend_entry") != context.get("spend_entry")):
        raise ValueError("Original reservation does not match the context")
    entry = receipt.get("spend_entry")
    if (not isinstance(entry, str) or not entry.strip() or entry == context.get("spend_entry")
            or entry not in original.SPEND.read_text(encoding="utf-8")):
        raise ValueError("Fresh extension spend marker is absent")
    previous = receipt.get("previous_jobs", [])
    if (len(previous) != 2 or len({v.get("job_id") for v in previous}) != 2
            or sorted(v.get("action", "") for v in previous) not in [["monitor", "watchdog"], ["submit", "watchdog"]]
            or next(v for v in previous if v["action"] == "watchdog")["job_id"] != start.get("job_id")):
        raise ValueError("Receipt must name the original monitor and independent watchdog")
    return receipt, state


def prepare_receipt(settings, folder, route, original_budget, previous_ids, spend_entry, total, *, now=None,
                    lookup=original.watchdog_status):
    """Local receipt only. Queries BuildCoordinator jobs, never the training service."""
    now = time.time() if now is None else now
    context, state = inspect_origin(settings, folder, route)
    intent = original.load(folder / "watchdog-intent.json")
    previous = []
    for identifier in previous_ids:
        status = lookup(identifier)
        command = status.get("command", "")
        match = re.search(r"labs\.lab02\.run_preview\s+(submit|monitor|watchdog)\b", command)
        if not match:
            raise ValueError("Previous job is not an RFT monitor or watchdog")
        spec = {"job_id": identifier, "action": match.group(1), "command_sha256": original.digest(command)}
        checked = legacy_status(spec, folder.name, route, lookup=lookup)
        if checked.get("status") != "running" or checked.get("process_alive") is not True:
            raise ValueError("Keep both old durable jobs alive until the new watcher is ready")
        previous.append(spec)
    generation = uuid.uuid4().hex
    receipt = {"owner_task": "T11", "generation": generation, "issued_at": now,
        "key": folder.name, "route": route, "job_id": state["response"]["id"],
        "endpoint_sha256": context["endpoint_sha256"], "created_at": state["response"]["created_at"],
        "old_generation": intent["generation"], "old_deadline": intent["deadline"],
        "cancel_at": state["response"]["created_at"] + TRIGGER_SECONDS,
        "absolute_deadline": state["response"]["created_at"] + ABSOLUTE_SECONDS,
        "context_sha256": hash_file(folder / "context.json"), "journal_sha256": hash_file(folder / "job.json"),
        "watchdog_intent_sha256": hash_file(folder / "watchdog-intent.json"),
        "watchdog_start_sha256": hash_file(folder / "watchdog-start.json"),
        "original_budget_path": str(original_budget.resolve().relative_to(original.ROOT.resolve())),
        "estimate_usd": 280, "prior_estimate_usd": 80, "additional_reservation_usd": 200,
        "hourly_training_usd": 80, "cancellation_buffer_seconds": 900,
        "project_total_after_usd": total, "spend_entry": spend_entry, "previous_jobs": previous,
        "stop_policy": "cancel", "pause_assessment": {"status": "UNVERIFIED", "source": SOURCE,
            "basis": "Pinned native RFT recipe does not establish pause support for this model/route."},
        "checkpoint_usability": "UNVERIFIED; list observations are not proof of a deployable adapter",
        "checkpoint_query_policy": "terminal_only",
        "throughput_policy": {"minimum_observations": 2, "minimum_elapsed_seconds": 60,
            "required_event_fields": ["created_at", "data.step", "data.total_steps"],
            "action_if_forecast_after_cancel_at": "cancel this job; parent reviews a separate stratified-subset fallback"}}
    path = folder / "extensions" / generation / "budget.json"
    original.save(path, receipt)
    validate_receipt(settings, folder, path, now=now)
    return path


def claim_cancel(destination, job_id, reason, now):
    """A durable O_EXCL intent is the one shared permission to send a cancel POST.

    A crash after this claim has an uncertain outcome. Later callers only read;
    they never replay the mutation. The identity was verified by the caller.
    """
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / "cancel-intent.json"
    previous = destination / "cancel.json"
    if previous.exists() and original.load(previous).get("cancel_requested"):
        return False  # Also respect receipts created before durable intents existed.
    try:
        handle = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        try:
            recorded = original.load(path)
        except (OSError, json.JSONDecodeError):
            return False  # An in-flight or interrupted write never permits another POST.
        if recorded.get("job_id") != job_id:
            raise ValueError("Cancellation intent belongs to a different job")
        return False
    with os.fdopen(handle, "w", encoding="utf-8") as stream:
        json.dump({"job_id": job_id, "at": now, "reason": reason,
                   "outcome": "intent; do not replay after interruption"}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    return True


def cancel_bounded(settings, client, state, receipt, destination, reason, *, clock=time.time, sleep=time.sleep):
    """At most one durable cancel POST, including competing callers and restarts."""
    attempts, requested = [], (destination / "cancel-intent.json").exists()
    previous = destination / "cancel.json"
    if previous.exists():
        saved = original.load(previous)
        requested = requested or saved.get("cancel_requested", False)
    observed_at = clock()
    overdue = observed_at >= receipt["absolute_deadline"]
    # A dead guard discovered after its cap still has to stop the owned job.
    # This rescue window permits cancellation/GET only, never more training.
    until = (observed_at + receipt["cancellation_buffer_seconds"] if overdue else
             min(receipt["absolute_deadline"], observed_at + receipt["cancellation_buffer_seconds"]))
    if overdue:
        original.save(destination / "cancel-rescue.json", {"job_id": receipt["job_id"],
            "observed_at": observed_at, "original_absolute_deadline": receipt["absolute_deadline"],
            "cleanup_deadline": until, "policy": "cleanup only; training allowance is not extended"}, settings)
    while clock() < until:
        remaining = until - clock()
        if remaining < 1:
            break
        bounded = client.with_options(timeout=min(10, remaining), max_retries=0)
        operation = "retrieve"
        try:
            job = jobs.get_job(settings, receipt["job_id"], client=bounded)
            verification = verify_remote(job, state)
            attempts.append({"at": clock(), "operation": "retrieve", "response": job, "verification": verification})
            if job.get("status") in original.TERMINAL:
                original.mark_terminal(job)
                original.save(destination / "cancel.json", {"reason": reason, "confirmed": True,
                    "cancel_requested": requested, "attempts": attempts}, settings)
                return job
            if not requested and until - clock() >= 1:
                claimed = claim_cancel(destination, receipt["job_id"], reason, clock())
                requested = True  # Preserve uncertain POST; never replay it.
                if not claimed:
                    attempts.append({"at": clock(), "operation": "cancel",
                                     "outcome": "existing intent; read-only reconciliation"})
                    sleep(min(5, max(0, until - clock())))
                    continue
                operation = "cancel"
                attempt = {"at": clock(), "operation": "cancel", "outcome": "intent"}
                attempts.append(attempt)
                original.save(destination / "cancel.json", {"reason": reason, "confirmed": False,
                    "cancel_requested": True, "attempts": attempts}, settings)
                result = jobs.cancel_job(settings, receipt["job_id"],
                    client=client.with_options(timeout=min(10, until - clock()), max_retries=0))
                attempt.update(outcome="response_received", response=result)
        except ValueError:
            raise  # Never mutate an identity that no longer matches.
        except Exception as exc:
            if operation == "cancel":
                attempt.update(outcome="uncertain", error=original.error_receipt(exc))
            else:
                attempts.append({"at": clock(), "operation": operation, "error": original.error_receipt(exc)})
        original.save(destination / "cancel.json", {"reason": reason, "confirmed": False,
            "cancel_requested": requested, "attempts": attempts}, settings)
        sleep(min(5, max(0, until - clock())))
    original.save(destination / "cancel.json", {"reason": reason, "confirmed": False,
        "cancel_requested": requested, "attempts": attempts,
        "limitation": "Absolute client deadline reached; remote stop and billing unverified"}, settings)
    raise RuntimeError("Cancellation unconfirmed at absolute deadline; immediate reconciliation required")


def capture_telemetry(settings, client, job_id, evidence, iteration, clock, *, terminal=False, compact=False):
    pages = {}
    for label in (("events", "checkpoints") if terminal else ("events",)):
        try:
            bounded = client.with_options(timeout=10, max_retries=0)
            api = bounded.fine_tuning.jobs.list_events if label == "events" else bounded.fine_tuning.jobs.checkpoints.list
            page = jobs.as_dict(api(job_id, limit=100))
            pages[label] = page
            observed = {"at": clock(), "scope": "first page, at most 100; inspect has_more", "response": page}
            if compact:
                latest = evidence / f"{label}-latest.json"
                changed = not latest.exists() or original.load(latest).get("response") != page
                original.save(latest, observed, settings)
                if changed:
                    original.save(evidence / f"{label}-change-{int(clock() * 1000)}-{iteration:05d}.json", observed, settings)
                with (evidence / "telemetry-polls.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
                    stream.write(json.dumps({"at": clock(), "kind": label, "job_id": job_id,
                        "changed": changed, "response_sha256": original.digest(page)}) + "\n")
            else:
                original.save(evidence / f"{label}-{iteration:05d}.json", observed, settings)
        except Exception as exc:
            name = f"{label}-latest-error.json" if compact else f"{label}-{iteration:05d}-error.json"
            original.save(evidence / name, original.error_receipt(exc), settings)
    return pages


def throughput_forecast(events, now, cancel_at):
    """Conservative linear forecast from explicit service metrics, never row-count guesses."""
    observations = {}
    for event in events:
        data = event.get("data") or {}
        step, total, timestamp = data.get("step"), data.get("total_steps"), event.get("created_at")
        if (number(step) and number(total) and number(timestamp) and 0 <= step <= total and total > 0
                and float(step).is_integer() and float(total).is_integer() and timestamp <= now):
            observations[(timestamp, step, total)] = {"event_id": event.get("id"), "created_at": timestamp,
                                                    "step": step, "total_steps": total}
    ordered = sorted(observations.values(), key=lambda value: value["created_at"])
    report = {"status": "not_measurable", "observations": ordered,
        "reason": "Need explicit total_steps and at least two increasing service steps spanning 60 seconds",
        "cancel_at": cancel_at, "forecast_is_estimate": True}
    if len(ordered) < 2 or len({o["total_steps"] for o in ordered}) != 1:
        return report
    first, latest = ordered[0], ordered[-1]
    elapsed, progressed = latest["created_at"] - first["created_at"], latest["step"] - first["step"]
    if elapsed < 60 or progressed <= 0 or any(b["step"] < a["step"] for a, b in zip(ordered, ordered[1:])):
        return report
    seconds_per_step = elapsed / progressed
    # Anchor at the current observation time; stale progress never buys extra time.
    forecast = now + (latest["total_steps"] - latest["step"]) * seconds_per_step
    report.update(status="measured_step_forecast", seconds_per_step=seconds_per_step,
        remaining_steps=latest["total_steps"] - latest["step"], forecast_complete_at=forecast,
        exceeds_training_window=forecast > cancel_at,
        reason="Linear extrapolation from timestamped service metric steps; not a guaranteed completion time")
    return report


def watch(settings, client, folder, receipt_path, *, clock=time.time, sleep=time.sleep,
          lookup=original.watchdog_status, disabled=None):
    receipt, state = validate_receipt(settings, folder, receipt_path, now=clock())
    generation = receipt["generation"]
    local = receipt_path.parent
    evidence = original.EVIDENCE / folder.name / "extensions" / generation
    receipt_hash = hash_file(receipt_path)
    disabled = disabled or original.DisableCheck()
    ready = local / "ready.json"
    handed_off, last_telemetry, iteration = False, -math.inf, 0
    read_failures = 0
    owned, stopping, owners_absent = False, False, False
    observed_events = {}
    with original.lock(folder / "extension-owner.lock", timeout=0.1):
        if (local / "watch-intent.json").exists():
            raise RuntimeError("This extension generation already ran; reconcile instead of replaying")
        original.save(local / "watch-intent.json", {"generation": generation, "pid": os.getpid(),
            "started_at": clock(), "receipt_sha256": receipt_hash, "operation_id": f"{generation}:watch"})
        try:
            initial = jobs.get_job(settings, receipt["job_id"], client=client.with_options(timeout=10, max_retries=0))
            verification = verify_remote(initial, state)
            owned = True
            original.save(evidence / "status-initial.json", {"at": clock(), "response": initial,
                "generation": generation, "verification": verification,
                "basis": "Verified exact job identity before readiness"}, settings)
            statuses = [legacy_status(spec, folder.name, receipt["route"], lookup=lookup) for spec in receipt["previous_jobs"]]
            stopped_states = {"cancelled", "canceled", "stopped", "done", "failed"}
            owners_absent = all(s.get("status") in stopped_states and s.get("process_alive") is False for s in statuses)
            if any(s.get("status") != "running" or s.get("process_alive") is not True for s in statuses):
                raise RuntimeError("Old durable jobs stopped before new watcher readiness")
            original.save(evidence / "extension-budget.json", receipt, settings)
            while True:
                iteration += 1
                effective = receipt["cancel_at"] if handed_off else receipt["old_deadline"]
                if clock() >= effective or disabled():
                    stopping = True
                    result = cancel_bounded(settings, client, state, receipt, evidence,
                        "extended cap" if handed_off else "handoff incomplete at original cap", clock=clock, sleep=sleep)
                    break
                # Readiness means this process has proved exact remote ownership.
                original.save(ready, {"generation": generation, "pid": os.getpid(), "heartbeat": clock(),
                    "state": "watching" if handed_off else "awaiting_handoff", "job_id": receipt["job_id"],
                    "receipt_sha256": receipt_hash, "deadline": effective,
                    "absolute_deadline": receipt["absolute_deadline"]})
                bound_files = {"context.json": "context_sha256", "job.json": "journal_sha256",
                    "watchdog-intent.json": "watchdog_intent_sha256", "watchdog-start.json": "watchdog_start_sha256"}
                if (hash_file(receipt_path) != receipt_hash
                        or any(hash_file(folder / filename) != receipt[field] for filename, field in bound_files.items())):
                    raise RuntimeError("Extension receipt or original artifact changed while watching")
                if not handed_off:
                    statuses = [legacy_status(spec, folder.name, receipt["route"], lookup=lookup) for spec in receipt["previous_jobs"]]
                    owners_absent = all(s.get("status") in stopped_states and s.get("process_alive") is False for s in statuses)
                    if owners_absent:
                        original.save(evidence / "handoff.json", {"at": clock(), "generation": generation,
                            "old_generation": receipt["old_generation"], "operation_id": f"{generation}:handoff",
                            "old_jobs": statuses, "receipt_sha256": receipt_hash,
                            "basis": "Readiness published before both original durable processes were observed stopped"}, settings)
                        handed_off = True
                        effective = receipt["cancel_at"]
                try:
                    job = jobs.get_job(settings, receipt["job_id"],
                        client=client.with_options(timeout=min(10, max(1, effective - clock())), max_retries=0))
                except Exception as exc:
                    read_failures += 1
                    original.save(evidence / f"status-{iteration:05d}-error.json", {
                        "at": clock(), "generation": generation,
                        "consecutive_read_failures": read_failures,
                        "retryable": transient_read_failure(exc), "error": original.error_receipt(exc)}, settings)
                    if not transient_read_failure(exc) or read_failures >= MAX_CONSECUTIVE_READ_FAILURES:
                        raise
                    # Keep refreshing readiness and checking the absolute clock on every retry.
                    # This retries a read, never a create, cancel, upload or resume.
                    sleep(min(5, max(0, effective - clock())))
                    continue
                read_failures = 0
                verification = verify_remote(job, state)
                original.save(evidence / f"status-{iteration:05d}.json", {"at": clock(), "response": job,
                    "verification": verification}, settings)
                if job.get("status") in original.TERMINAL:
                    original.mark_terminal(job)
                    result = job
                    break
                if clock() - last_telemetry >= 60 and effective - clock() > 30:
                    pages = capture_telemetry(settings, client, receipt["job_id"], evidence, iteration, clock)
                    for event in pages.get("events", {}).get("data", []):
                        observed_events[original.digest(event)] = event
                    forecast = throughput_forecast(list(observed_events.values()), clock(), receipt["cancel_at"])
                    original.save(evidence / f"throughput-{iteration:05d}.json", forecast, settings)
                    if handed_off and forecast.get("exceeds_training_window") is True:
                        stopping = True
                        original.save(evidence / "subset-fallback.json", {"status": "not_submitted",
                            "reason": "Measured step forecast exceeds this job's bounded training window",
                            "next_action": "Parent reviews a documented stratified subset as a separate experiment",
                            "source_forecast": f"throughput-{iteration:05d}.json"}, settings)
                        result = cancel_bounded(settings, client, state, receipt, evidence,
                            "measured step forecast exceeds bounded training window", clock=clock, sleep=sleep)
                        break
                    last_telemetry = clock()
                sleep(min(10, max(0, effective - clock())))
            capture_telemetry(settings, client, receipt["job_id"], evidence, iteration + 1, clock, terminal=True)
            original.save(evidence / "result.json", {"at": clock(), "response": result, "generation": generation,
                "handoff_completed": handed_off, "adapter_verified": False,
                "limitation": "Job/checkpoint observations do not establish a deployable or evaluated adapter"}, settings)
            return result
        except BaseException as exc:
            original.save(evidence / "watcher-error.json", {"at": clock(), "generation": generation,
                "error": original.error_receipt(exc), "handoff_completed": handed_off}, settings)
            if owned and (handed_off or owners_absent) and not stopping:
                result = cancel_bounded(settings, client, state, receipt, evidence,
                                        "extension watcher interrupted or failed", clock=clock, sleep=sleep)
                capture_telemetry(settings, client, receipt["job_id"], evidence, iteration + 1, clock, terminal=True)
                original.save(evidence / "result.json", {"at": clock(), "response": result,
                    "generation": generation, "handoff_completed": handed_off, "adapter_verified": False,
                    "watcher_failed": True,
                    "limitation": "Exact job cancelled after watcher failure; no deployable adapter is presumed"}, settings)
            raise
        finally:
            original.save(ready, {"generation": generation, "pid": os.getpid(), "heartbeat": clock(), "state": "stopped"})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "watch"])
    parser.add_argument("--key", required=True)
    parser.add_argument("--route", choices=["openai", "project"], required=True)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--original-budget", type=Path)
    parser.add_argument("--previous-job", action="append", default=[])
    parser.add_argument("--spend-entry")
    parser.add_argument("--project-total-after-usd", type=float)
    args = parser.parse_args(argv)
    original.require_enabled()
    from fsi_ft.config import Settings
    settings = Settings.load(original.ROOT / ".env")
    folder = original.folder_for(args.key)
    if args.action == "prepare":
        if not args.original_budget or not args.spend_entry or args.project_total_after_usd is None:
            parser.error("prepare needs original-budget, previous-job twice, spend-entry and project-total-after-usd")
        path = prepare_receipt(settings, folder, args.route, args.original_budget, args.previous_job,
                               args.spend_entry, args.project_total_after_usd)
        print(path.relative_to(original.ROOT))
        return 0
    if not args.receipt:
        parser.error("watch needs a fresh --receipt")
    receipt, _ = validate_receipt(settings, folder, args.receipt)
    if receipt["route"] != args.route:
        parser.error("watch route differs from receipt")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    from azure.identity import AzureCliCredential
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=30)
    try:
        with original.live_client(settings, credential, args.route, timeout=10, max_retries=0) as client:
            watch(settings, client, folder, args.receipt)
    finally:
        credential.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
