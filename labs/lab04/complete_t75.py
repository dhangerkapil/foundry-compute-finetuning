"""Durable exact-job waiter and once-only finalizer; never submits training.

Run as an BuildCoordinator durable job with an external timeout at creation + four hours.
The independent training and deployment guards remain responsible for resource
caps if this process is stopped during a blocking SDK operation.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time

from openai import APIConnectionError, APIStatusError
from azure.core.exceptions import ClientAuthenticationError

from fsi_ft import jobs
from labs.lab00.run_cloud import enabled, save, stamp
from labs.lab04 import run_t75 as run
from labs.lab04 import finish_t75, cleanup_t75, summarize_t75, account_serving_t75, report_t75
from labs.lab04.run_cloud import resource_lock, sha

FINALIZATION_SECONDS = 3600
MAX_READ_RETRY_SECONDS = 60


class NeedsReconciliation(RuntimeError):
    pass


def error_summary(exc):
    return {"type": type(exc).__name__, "status_code": getattr(exc, "status_code", None)}


def persist(state, settings):
    save(run.LOCAL / "completion.json", state)
    run.receipt("completion.json", state, settings)


def stage(state, settings, name, operation):
    old = state["stages"].get(name)
    if old and old.get("status") == "done":
        return
    if old:
        raise NeedsReconciliation("A previous stage has an uncertain outcome; no automatic replay")
    enabled()
    if time.time() >= state["finalization_deadline_epoch"]:
        raise NeedsReconciliation("Finalization deadline reached")
    state["stages"][name] = {"status": "pending", "started_at": stamp()}
    persist(state, settings)
    try:
        value = operation()
        if name == "serving" and value.get("status") not in cleanup_t75.SERVING_COMPLETE:
            raise NeedsReconciliation("Serving has no complete terminal outcome")
        if name == "artifacts" and value.get("status") != "complete":
            raise NeedsReconciliation("Artifact cleanup is not confirmed complete")
        state["stages"][name].update(status="done", finished_at=stamp(),
                                     result_status=value.get("status", value.get("job_status")))
        persist(state, settings)
    except (Exception, SystemExit) as exc:
        state["stages"][name].update(status="error", error=error_summary(exc))
        persist(state, settings)
        raise


def complete(settings, credential, *, poll_seconds=45):
    if not isinstance(poll_seconds, (int, float)) or not math.isfinite(poll_seconds) or not 1 <= poll_seconds <= 60:
        raise ValueError("Polling interval must be between one and sixty seconds")
    enabled()
    with resource_lock("complete-" + run.RUN_KEY + ".lock"):
        identity = {"run_key": run.RUN_KEY, "context_sha256": run.context(settings),
                    "spec_sha256": sha(run.LOCAL / "spec.json")}
        path = run.LOCAL / "completion.json"
        state = run.read(path) if path.exists() else {"identity": identity, "status": "waiting", "stages": {}}
        if state.get("identity") != identity:
            raise ValueError("Completion journal belongs to another run or environment")
        try:
            if state.get("status") == "complete":
                # Preserve the published source snapshot. The finally block
                # still verifies owned deployment cleanup before returning.
                return state
            with run.live_client(settings, credential, "project", timeout=30, max_retries=0) as client:
                while True:
                    enabled()
                    failures = state.get("consecutive_read_failures", 0)
                    read_client = client
                    if failures:
                        remaining = state["training_deadline_epoch"] - time.time()
                        if remaining <= 0:
                            raise NeedsReconciliation("Status-read retry would exceed the three-hour training bound")
                        read_client = client.with_options(timeout=min(30, remaining), max_retries=0)
                    try:
                        job = run.exact_job(settings, read_client)
                    except (APIConnectionError, APIStatusError, ClientAuthenticationError) as exc:
                        status = getattr(exc, "status_code", None)
                        if not isinstance(exc, (APIConnectionError, ClientAuthenticationError)) and status != 429 and not (status is not None and 500 <= status <= 599):
                            raise
                        failures += 1
                        state.setdefault("read_errors", []).append({"at": stamp(), "consecutive": failures, **error_summary(exc)})
                        state.update(status="waiting", consecutive_read_failures=failures)
                        # On an initial read failure, retain the accepted local
                        # job's creation bound. Never invent a new deadline.
                        created = state.get("created_at")
                        if created is None:
                            recorded = run.read(run.LOCAL / "job.json")
                            if recorded.get("status") != "recorded":
                                raise NeedsReconciliation("No accepted creation bound for status-read retry")
                            created = recorded["response"].get("created_at")
                        if type(created) not in (int, float) or not math.isfinite(created) or created <= 0:
                            raise NeedsReconciliation("Invalid accepted creation bound for status-read retry")
                        state["training_deadline_epoch"] = created + run.ABSOLUTE_SECONDS
                        persist(state, settings)
                        remaining = state["training_deadline_epoch"] - time.time()
                        if remaining <= 0:
                            raise NeedsReconciliation("Transient status reads reached the original training deadline") from exc
                        # Token refresh happens before the SDK sends a request,
                        # so it needs the same bounded retry as transport errors.
                        # A brief outage must not abandon the finalizer; neither
                        # a retry nor a restart may reset the accepted job bound.
                        delay = min(MAX_READ_RETRY_SECONDS, poll_seconds * 2 ** min(failures - 1, 6))
                        time.sleep(min(delay, remaining))
                        continue
                    if not job:
                        raise NeedsReconciliation("No exact owned training job exists; submission is never attempted")
                    if state.get("job_id", job["id"]) != job["id"] or state.get("created_at", job["created_at"]) != job["created_at"]:
                        raise NeedsReconciliation("Owned job identity changed during the wait")
                    state.update(job_id=job["id"], created_at=job["created_at"], training_status=job["status"],
                                 status="waiting", consecutive_read_failures=0,
                                 observed_at=stamp(), training_deadline_epoch=job["created_at"] + run.ABSOLUTE_SECONDS,
                                 finalization_deadline_epoch=job["created_at"] + run.ABSOLUTE_SECONDS + FINALIZATION_SECONDS)
                    state.pop("error", None)
                    state.pop("stopped_at", None)
                    run.receipt("training-status.json", job, settings)
                    persist(state, settings)
                    if job["status"] in jobs.TERMINAL_STATES:
                        break
                    remaining = state["training_deadline_epoch"] - time.time()
                    if remaining <= 0:
                        raise NeedsReconciliation("Training is not terminal at the three-hour bound; independent guard retains ownership")
                    time.sleep(min(poll_seconds, remaining))
            stage(state, settings, "serving", lambda: finish_t75.finish(settings, credential))
            stage(state, settings, "artifacts", lambda: cleanup_t75.cleanup(settings, credential, execute=True))
            stage(state, settings, "telemetry", lambda: summarize_t75.summarize(run.PUBLIC))

            def serving_accounting():
                result = account_serving_t75.build(run.ROOT, run.RUN_KEY)
                save(run.PUBLIC / "serving-accounting.json", result)
                return result

            stage(state, settings, "accounting", serving_accounting)
            stage(state, settings, "report", lambda: report_t75.build(run_key=run.RUN_KEY))
            state.update(status="complete", completed_at=stamp())
        except (Exception, SystemExit) as exc:
            state.update(status="needs_reconciliation", error=error_summary(exc), stopped_at=stamp())
        finally:
            # Even a failed serving/report stage must release owned hosting.
            try:
                finish_t75.guard_deployments(settings, credential, force=True)
                remaining = finish_t75.deployment_journal().get("rows", [])
                if any(row.get("status") not in {"deleted", "already_absent", "rejected"} for row in remaining):
                    raise NeedsReconciliation("Deployment cleanup is not confirmed; independent guard retains ownership")
                state["exit_deployment_guard"] = {"status": "confirmed", "at": stamp()}
            except (Exception, SystemExit) as exc:
                state.update(status="needs_reconciliation", exit_deployment_guard={"status": "error", **error_summary(exc)})
            persist(state, settings)
        return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-key", required=True)
    parser.add_argument("--poll-seconds", type=float, default=45)
    args = parser.parse_args()
    run.configure_run(args.run_key)
    os.chdir(run.ROOT)
    enabled()
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    settings = Settings.load()
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = run.CachedCredential(AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=45))
    result = complete(settings, credential, poll_seconds=args.poll_seconds)
    print(json.dumps({"ok": result["status"] == "complete", "status": result["status"],
                      "job_id": result.get("job_id"), "stages": result["stages"]}), flush=True)
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
