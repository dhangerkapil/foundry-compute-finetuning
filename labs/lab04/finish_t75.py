"""Serve the final MAI model once, score frozen tasks, and remove owned serving."""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re
import time

from labs.lab04 import run_t75 as run
from labs.lab04.run_cloud import frozen, digest, sha, resource_lock
from labs.lab04.grader import evaluate
from labs.lab00.run_cloud import enabled, stamp, save

OPTIONS = {"max_completion_tokens": 4096}


def deployment_journal():
    path = run.LOCAL / "deployments.json"
    return run.read(path) if path.exists() else {"context_sha256": None, "rows": []}


def update_deployment(name, values):
    with resource_lock("t75-deployments.lock"):
        state = deployment_journal()
        found = next(row for row in state["rows"] if row["name"] == name)
        found.update(values)
        save(run.LOCAL / "deployments.json", state)


def owned_deployment(value, row):
    return (value.get("name") == row["name"] and value.get("tags", {}).get("workshop") == "fsi-ft"
            and value.get("tags", {}).get("owner_task") == "T75"
            and value.get("properties", {}).get("model", {}).get("name") == row["model"]
            and value.get("sku", {}).get("name") == row["sku"])


def confirm_absence(settings, credential, name):
    inventory = run.arm(settings, credential, "GET", "/deployments")
    if (inventory["status_code"] != 200 or inventory["response"].get("nextLink") or
            not isinstance(inventory["response"].get("value"), list) or
            any(item.get("name") == name for item in inventory["response"]["value"])):
        raise ValueError("Deployment absence is not verified by account inventory")
    return inventory


def delete_owned(settings, credential, row):
    with resource_lock("delete-" + row["name"] + ".lock"):
        return _delete_owned(settings, credential, row)


def _delete_owned(settings, credential, row):
    current = run.arm(settings, credential, "GET", "/deployments/" + row["name"])
    run.receipt("deployment-" + row["name"] + "-before-delete.json", current, settings)
    if current["status_code"] == 404:
        inventory = confirm_absence(settings, credential, row["name"])
        if row.get("status") in {"pending", "creating", "awaiting_create_reconciliation"} and row.get("put_outcome") != "rejected":
            # A late resource can appear after a lost/accepted PUT response.
            # Keep its original expiry and ownership until it can be deleted.
            result = {"name": row["name"], "status": "awaiting_create_reconciliation", "at": stamp(),
                      "inventory": inventory, "reason": "Absent now does not resolve an asynchronous creation outcome."}
            update_deployment(row["name"], {"status": result["status"], "last_absent_at": result["at"]})
            run.receipt("deployment-" + row["name"] + "-cleanup.json", result, settings)
            return result
        result = {"name": row["name"], "status": "already_absent", "at": stamp(), "inventory": inventory}
    else:
        if current["status_code"] != 200 or not owned_deployment(current["response"], row):
            raise ValueError("Deployment ownership cannot be verified; no DELETE issued")
        deletion = run.arm(settings, credential, "DELETE", "/deployments/" + row["name"])
        run.receipt("deployment-" + row["name"] + "-delete-request.json", deletion, settings)
        if deletion["status_code"] not in (200, 202, 204):
            raise RuntimeError("Deletion was not accepted")
        until = time.monotonic() + 180
        while True:
            absent = run.arm(settings, credential, "GET", "/deployments/" + row["name"])
            if absent["status_code"] == 404:
                inventory = confirm_absence(settings, credential, row["name"])
                result = {"name": row["name"], "status": "deleted", "at": stamp(), "confirmation": absent,
                          "inventory_confirmation": inventory}
                break
            if time.monotonic() > until:
                raise TimeoutError("Deployment deletion is not confirmed; independent monitor retains ownership")
            time.sleep(10)
    update_deployment(row["name"], {"status": result["status"], "deleted_at": result["at"]})
    run.receipt("deployment-" + row["name"] + "-cleanup.json", result, settings)
    from fsi_ft.cleanup import read_registry, _mark
    with resource_lock():
        for item in read_registry():
            if item.name == row["name"] and item.owner_task == "T75":
                _mark(run.ROOT / "evidence/RESOURCES.md", item, result["status"])
    return result


def guard_deployments(settings, credential, *, force=False):
    state = deployment_journal()
    if not state["rows"]:
        return []
    if state["context_sha256"] != run.context(settings):
        raise ValueError("Deployment journal belongs to another environment")
    results = []
    for row in state["rows"]:
        if not re.fullmatch(r"fsi-lab04-tuned-[a-z0-9-]+", row["name"]):
            raise ValueError("Unowned deployment name")
        if row["status"] in {"deleted", "already_absent", "rejected"}:
            continue
        if force or time.time() >= row["delete_at"]:
            results.append(delete_owned(settings, credential, row))
    return results


def deploy(settings, credential, model, sku_row):
    name = f"fsi-lab04-tuned-{run.RUN_KEY}a-" + sku_row["name"].lower()
    state = deployment_journal()
    if state["context_sha256"] not in {None, run.context(settings)}:
        raise ValueError("Deployment journal environment changed")
    old = next((row for row in state["rows"] if row["name"] == name), None)
    if old:
        if old["model"] != model:
            raise ValueError("Deployment journal model changed")
        if old["status"] in {"deleted", "already_absent", "rejected"}:
            return None
        # A pending PUT is reconciled, never blindly replayed.
        current = run.arm(settings, credential, "GET", "/deployments/" + name)
        if current["status_code"] != 200 or not owned_deployment(current["response"], old):
            raise RuntimeError("Previous deployment PUT has unknown outcome; do not replay")
        row = old
    else:
        guard = run.read(run.LOCAL / "guard-scheduled.json")
        if (guard.get("spec_sha256") != sha(run.LOCAL / "spec.json") or
                not 0 <= time.time() - guard.get("heartbeat", 0) < 360):
            raise ValueError("Independent scheduled guard must be fresh before a deployment PUT")
        inventory = run.arm(settings, credential, "GET", "/deployments")
        if (inventory["status_code"] != 200 or inventory["response"].get("nextLink") or
                not isinstance(inventory["response"].get("value"), list) or
                any(item.get("name") == name for item in inventory["response"]["value"])):
            raise ValueError("Cannot prove the proposed deployment name is unused")
        capacity = sku_row.get("capacity", {}).get("default", 10)
        body = {"sku": {"name": sku_row["name"], "capacity": capacity},
                "tags": {"workshop": "fsi-ft", "owner_task": "T75"},
                "properties": {"model": {"format": run.read(run.LOCAL / "spec.json")["model"]["format"], "name": model}}}
        row = {"name": name, "model": model, "sku": sku_row["name"], "status": "pending",
               "started_at": stamp(), "started_epoch": time.time(), "delete_at": time.time() + 50 * 60,
               "absolute_expiry": time.time() + 60 * 60, "request": body}
        state["context_sha256"] = run.context(settings)
        state["rows"].append(row)
        save(run.LOCAL / "deployments.json", state)
        # Named owner and absolute expiry are recorded before the paid PUT.
        from fsi_ft.cleanup import record_resource
        with resource_lock():
            record_resource(name, "deployment", owner_task="T75",
                            delete_by=datetime.fromtimestamp(row["absolute_expiry"], UTC).isoformat())
        run.receipt("deployment-" + name + "-intent.json", row, settings)
        current = run.arm(settings, credential, "PUT", "/deployments/" + name, body)
        run.receipt("deployment-" + name + "-put.json", current, settings)
        if 400 <= current["status_code"] < 500 and current["status_code"] != 408:
            row["put_outcome"] = "rejected"
            update_deployment(name, {"put_outcome": "rejected"})
            delete_owned(settings, credential, row)
            update_deployment(name, {"rejected": True})
            return None
        if current["status_code"] not in (200, 201, 202):
            raise RuntimeError("Uncertain deployment PUT; independent guard will reconcile it")
        row.update(status="creating", put_outcome="accepted")
        update_deployment(name, {"status": "creating", "put_outcome": "accepted"})
    limit = min(time.time() + 12 * 60, row["delete_at"])
    while time.time() < limit:
        current = run.arm(settings, credential, "GET", "/deployments/" + name)
        run.receipt("deployment-" + name + "-status.json", current, settings)
        if current["status_code"] == 200:
            if not owned_deployment(current["response"], row):
                raise ValueError("Returned deployment identity differs")
            status = current["response"].get("properties", {}).get("provisioningState")
            if status == "Succeeded":
                update_deployment(name, {"status": "ready", "ready_at": stamp()})
                return current["response"]
            if status in {"Failed", "Canceled"}:
                delete_owned(settings, credential, row)
                return None
        time.sleep(10)
    delete_owned(settings, credential, row)
    return None


def score(settings, credential, key, deployment):
    with resource_lock(f"score-{run.RUN_KEY}-{key}.lock"):
        return _score(settings, credential, key, deployment)


def _score(settings, credential, key, deployment):
    from fsi_ft.clients import chat
    frozen()
    records = [json.loads(line) for line in (run.DATA / "test.jsonl").read_text(encoding="utf-8").splitlines()]
    model = deployment["properties"]["model"]
    contract = {"deployment": deployment["name"], "model": model["name"], "version": model.get("version"),
                "dataset_sha256": sha(run.DATA / "test.jsonl"), "prompt_sha256": digest([r["messages"] for r in records]),
                "grader_sha256": sha(run.ROOT / "labs/lab04/grader.py"), "options": OPTIONS,
                "spec_sha256": sha(run.LOCAL / "spec.json"), "sample_count": len(records)}
    cache = run.LOCAL / "evaluations" / key
    cache.mkdir(parents=True, exist_ok=True)
    contract_file = cache / "contract.json"
    if contract_file.exists() and run.read(contract_file) != contract:
        raise ValueError("Evaluation contract changed; cannot reuse cached completions")
    save(contract_file, contract)
    rows = []
    with run.live_client(settings, credential, "openai", timeout=120, max_retries=0) as client:
        for item in records:
            enabled()
            path = cache / (item["id"] + ".json")
            if path.exists():
                envelope = run.read(path)
                if envelope["status"] == "pending":
                    raise RuntimeError("Previous scoring call outcome unknown; never resample pass@1")
                if (envelope.get("id") != item["id"] or envelope.get("request_sha256") !=
                        digest({"messages": item["messages"], **contract}) or
                        envelope.get("status") not in {"returned", "error"} or
                        not isinstance(envelope.get("response"), dict) or
                        not isinstance(envelope["response"].get("output"), str)):
                    raise ValueError("Cached completion is not bound to this exact case and request")
            else:
                envelope = {"status": "pending", "id": item["id"], "at": stamp(),
                            "request_sha256": digest({"messages": item["messages"], **contract})}
                save(path, envelope)
                try:
                    response = chat(settings, deployment["name"], item["messages"], client=client, **OPTIONS)
                    envelope.update(status="returned", response=response.to_dict())
                except Exception as exc:
                    envelope.update(status="error", response={"output": "", "prompt_tokens": None,
                        "completion_tokens": None, "latency_seconds": None},
                        error={"type": type(exc).__name__, "status_code": getattr(exc, "status_code", None)})
                save(path, envelope)
            result = evaluate(envelope["response"]["output"], item)
            rows.append({"id": item["id"], "topic": item["topic"], "cohort": item["cohort"],
                         **envelope, **result, "request_error": envelope.get("error")})
            run.receipt(key + ".json", {**contract, "at": stamp(), "complete": len(rows) == len(records), "rows": rows}, settings)
    return {"items": len(rows), "passed": sum(row["pass_at_1"] for row in rows),
            "request_errors": sum(row["status"] == "error" for row in rows)}


def finish(settings, credential):
    with resource_lock("finish-" + run.RUN_KEY + ".lock"):
        return _finish(settings, credential)


def _finish(settings, credential):
    from fsi_ft import jobs
    with run.live_client(settings, credential, "project", timeout=30, max_retries=0) as client:
        job = run.exact_job(settings, client)
        if not job or job["status"] not in jobs.TERMINAL_STATES:
            raise ValueError("Training has not reached a terminal state")
        run.collect(settings, client, job)
    previous_path = run.PUBLIC / "serving-outcome.json"
    if previous_path.exists():
        previous = run.read(previous_path)
        if previous.get("job_id") != job["id"]:
            raise ValueError("Serving outcome belongs to another job")
        if previous.get("status") in {"scored", "all_advertised_tuned_skus_rejected_or_unready", "no_final_model"}:
            if (run.LOCAL / "deployments.json").exists():
                guard_deployments(settings, credential, force=True)
            return previous
        if previous.get("status") == "partial":
            raise RuntimeError("Previous partial scoring needs reconciliation; no new deployment created")
    if not job.get("fine_tuned_model"):
        result = {"at": stamp(), "job_id": job["id"], "status": "no_final_model",
                  "training_status": job["status"], "deployment_attempts": 0,
                  "reason": "No final fine_tuned_model exists; no deployment identity can be submitted."}
        run.receipt("serving-outcome.json", result, settings)
        return result
    spec = run.read(run.LOCAL / "spec.json")
    catalog = run.arm(settings, credential, "GET", "/models")
    if catalog["status_code"] != 200 or catalog["response"].get("nextLink"):
        raise RuntimeError("Cannot obtain complete current tuned SKU catalog")
    matching = [r for r in catalog["response"].get("value", [])
                if r.get("name") == spec["model"]["model_id"] and r.get("version") == spec["model"]["version"]]
    skus = {s["name"]: s for r in matching for s in r.get("skus", []) if "finetune" in s.get("usageName", "").lower()}
    if "GlobalStandard" not in skus:
        raise ValueError("Current catalog does not advertise tuned GlobalStandard")
    run.receipt("tuned-serving-catalog.json", {"at": stamp(), "models": matching, "order":
                ["GlobalStandard"] + [s for s in sorted(skus) if s != "GlobalStandard"]}, settings)
    results = {"at": stamp(), "job_id": job["id"], "final_model": job["fine_tuned_model"], "attempts": []}
    try:
        for sku in ["GlobalStandard"] + [s for s in sorted(skus) if s != "GlobalStandard"]:
            ready = deploy(settings, credential, job["fine_tuned_model"], skus[sku])
            results["attempts"].append({"sku": sku, "ready": bool(ready)})
            run.receipt("serving-outcome.json", results, settings)
            if ready:
                results["tuned"] = score(settings, credential, "tuned", ready)
                frontier = run.arm(settings, credential, "GET", "/deployments/" + settings.frontier_deployment)
                run.receipt("frontier-deployment.json", frontier, settings)
                if frontier["status_code"] != 200:
                    raise ValueError("Configured frontier deployment unavailable")
                results["frontier"] = score(settings, credential, "frontier", frontier["response"])
                results["status"] = "scored"
                break
        else:
            results["status"] = "all_advertised_tuned_skus_rejected_or_unready"
    finally:
        if "status" not in results:
            results["status"] = "partial"
        results["cleanup"] = guard_deployments(settings, credential, force=True)
        run.receipt("serving-outcome.json", results, settings)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["finish", "cleanup", "score-base"])
    parser.add_argument("--run-key", default="t75")
    parser.add_argument("--name")
    args = parser.parse_args()
    run.configure_run(args.run_key)
    os.chdir(run.ROOT)
    enabled()
    from fsi_ft.config import Settings
    from azure.identity import AzureCliCredential
    settings = Settings.load()
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = run.CachedCredential(AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=45))
    try:
        if args.action == "cleanup":
            result = guard_deployments(settings, credential, force=True)
        elif args.action == "score-base":
            if not args.name:
                raise ValueError("A separately admitted base deployment name is required")
            value = run.arm(settings, credential, "GET", "/deployments/" + args.name)
            config = run.load_model_config()
            metadata = value["response"].get("properties", {}).get("model", {})
            if value["status_code"] != 200 or metadata.get("name") != config.model_id or metadata.get("version") != config.version:
                raise ValueError("Base deployment does not match exact config")
            result = score(settings, credential, "base", value["response"])
        else:
            result = finish(settings, credential)
        print(json.dumps({"ok": True, "result": result}), flush=True)
        return 0
    except Exception as exc:
        run.receipt("serving-error-" + str(time.time_ns()) + ".json", {"at": stamp(), "type": type(exc).__name__,
            "message": str(exc)}, settings)
        print(json.dumps({"ok": False, "type": type(exc).__name__}), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
