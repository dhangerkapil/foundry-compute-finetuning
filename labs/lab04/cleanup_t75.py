"""Archive and remove only this run's exact input uploads and result files.

The default is a read-only cloud plan. Run through an BuildCoordinator durable job.
Models, checkpoints and job history are retained because this runner has no
verified safe deletion API for those assets.
"""
from __future__ import annotations

import argparse
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import re
import time

from fsi_ft import jobs
from labs.lab04 import run_t75 as run
from labs.lab04.run_cloud import resource_lock, sha
from labs.lab00.run_cloud import enabled, save, stamp

COMPLETE = {"deleted", "already_absent"}
SERVING_COMPLETE = {"scored", "all_advertised_tuned_skus_rejected_or_unready", "no_final_model"}


def file_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"file-[A-Za-z0-9_-]+", value):
        raise ValueError("Unsafe file identifier; no cleanup permitted")
    return value


def error_summary(exc):
    # Do not retain exception messages or response bodies containing identities.
    return {"type": type(exc).__name__, "status_code": getattr(exc, "status_code", None)}


def verify_serving(settings, credential, job):
    outcome = run.read(run.PUBLIC / "serving-outcome.json")
    if outcome.get("job_id") != job["id"] or outcome.get("status") not in SERVING_COMPLETE:
        raise ValueError("Serving is not complete for this exact job")
    model = job.get("fine_tuned_model")
    if outcome["status"] == "no_final_model":
        if model:
            raise ValueError("A final model exists but serving was not completed")
    elif not model or outcome.get("final_model") != model:
        raise ValueError("Serving outcome does not identify the final model")
    if outcome["status"] == "scored":
        spec = run.read(run.LOCAL / "spec.json")
        frozen_ids = {json.loads(line)["id"] for line in
                      (run.DATA / "test.jsonl").read_text(encoding="utf-8").splitlines()}
        for key in ("tuned", "frontier"):
            score = run.read(run.PUBLIC / (key + ".json"))
            rows = score.get("rows", [])
            if (score.get("complete") is not True or score.get("sample_count") != spec["counts"]["test"]
                    or len(rows) != len(frozen_ids) or {r.get("id") for r in rows} != frozen_ids
                    or score.get("spec_sha256") != sha(run.LOCAL / "spec.json")
                    or score.get("dataset_sha256") != spec["data_sha256"]["test.jsonl"]
                    or sha(run.DATA / "test.jsonl") != spec["data_sha256"]["test.jsonl"]
                    or any(r.get("status") not in {"returned", "error"} for r in rows)
                    or key == "tuned" and score.get("model") != model):
                raise ValueError("Frozen scoring archive is incomplete or belongs to another run")
    journal_path = run.LOCAL / "deployments.json"
    journal = run.read(journal_path) if journal_path.exists() else {"rows": []}
    rows = journal.get("rows", [])
    if model and not rows:
        raise ValueError("A final model requires an owned deployment outcome journal")
    if rows:
        if journal.get("context_sha256") != run.context(settings):
            raise ValueError("Deployment cleanup belongs to another environment")
        if any(row.get("model") != model or row.get("status") not in COMPLETE | {"rejected"}
               or not re.fullmatch(r"fsi-lab04-tuned-[a-z0-9-]+", row.get("name", "")) for row in rows):
            raise ValueError("Owned deployment cleanup is incomplete")
        inventory = run.arm(settings, credential, "GET", "/deployments")
        values = inventory.get("response", {}).get("value")
        if (inventory.get("status_code") != 200 or not isinstance(values, list)
                or inventory["response"].get("nextLink")
                or {row["name"] for row in rows} & {row.get("name") for row in values}):
            raise ValueError("Owned deployment absence is not verified")
        run.receipt("artifact-deployment-absence.json", inventory, settings)
    return outcome


def candidates(job):
    spec = run.read(run.LOCAL / "spec.json")
    plans = []
    for key, filename, prepared in (("training_file", "training.json", "train.jsonl"),
                                    ("validation_file", "validation.json", "validation.jsonl")):
        upload = run.read(run.LOCAL / filename)
        identifier = file_id(job[key])
        expected = spec["prepared_sha256"][prepared]
        if (upload.get("status") != "recorded" or upload.get("response", {}).get("id") != identifier
                or upload.get("contract", {}).get("sha256") != expected
                or sha(run.LOCAL / prepared) != expected):
            raise ValueError("Input archive is not bound to the exact owned upload")
        plans.append({"id": identifier, "kind": "input", "source": prepared, "sha256": expected})
    for value in job.get("result_files") or []:
        identifier = file_id(value)
        filename = "result-" + identifier + ".csv"
        plans.append({"id": identifier, "kind": "result", "source": filename,
                      "sha256": sha(run.PUBLIC / filename)})
    if len({p["id"] for p in plans}) != len(plans):
        raise ValueError("File ownership roles overlap")
    return plans


def metadata(client, identifier):
    from openai import NotFoundError
    try:
        value = jobs.as_dict(client.files.retrieve(identifier))
    except NotFoundError:
        return None
    if value.get("id") != identifier:
        raise ValueError("Returned file identity differs from the owned identifier")
    return value


def confirm_file_absence(client, identifier):
    """Require a working file-list route, so a scope-level 404 is not absence."""
    if metadata(client, identifier) is not None:
        return False
    page = client.files.list(limit=100)
    pages = [page] if isinstance(page, dict) else page.iter_pages()
    values, seen = [], set()
    for part in pages:
        data = part.get("data") if isinstance(part, dict) else getattr(part, "data", None)
        more = part.get("has_more") if isinstance(part, dict) else getattr(part, "has_more", None)
        if (not isinstance(data, list) or more is not None and type(more) is not bool
                or more is True and (isinstance(part, dict) or not data or not part.has_next_page())):
            raise ValueError("File inventory is incomplete; absence cannot be confirmed")
        current = [jobs.as_dict(item) for item in data]
        identifiers = [item.get("id") for item in current]
        if (any(not isinstance(value, str) or not value for value in identifiers)
                or len(set(identifiers)) != len(identifiers) or seen.intersection(identifiers)):
            raise ValueError("File inventory is invalid or repeated; absence cannot be confirmed")
        seen.update(identifiers)
        values.extend(current)
    if any(row["id"] == identifier for row in values):
        raise ValueError("File lookup and inventory disagree")
    return True


def verify_remote_content(client, plan):
    value = metadata(client, plan["id"])
    if value is None:
        raise ValueError("A file disappeared before its content was archived and verified")
    response = client.files.content(plan["id"])
    data = response if isinstance(response, bytes) else response.read()
    if not isinstance(data, bytes) or hashlib.sha256(data).hexdigest() != plan["sha256"]:
        raise ValueError("Remote content does not match the retained archive")
    if value.get("bytes") is not None and value["bytes"] != len(data):
        raise ValueError("Remote file size does not match its content")
    return {key: value.get(key) for key in ("id", "bytes", "created_at", "purpose")}


def archive(settings, client, job, plans, outcome):
    """Write immutable snapshots before any deletion, including fresh telemetry."""
    path = run.LOCAL / "artifact-cleanup.json"
    identity = {"job_id": job["id"], "context_sha256": run.context(settings),
                "spec_sha256": sha(run.LOCAL / "spec.json"), "plans": plans}
    if path.exists():
        state = run.read(path)
        if state.get("identity") != identity:
            raise ValueError("Cleanup journal no longer matches this run and its archives")
        if sha(run.PUBLIC / "artifact-archive.json") != state.get("manifest_sha256"):
            raise ValueError("Retained artifact manifest changed")
        for name, expected in state["archive_sha256"].items():
            if Path(name).name != name or sha(run.PUBLIC / "artifact-archive" / name) != expected:
                raise ValueError("Retained artifact snapshot changed")
        if {row.get("id") for row in state["files"]} != {p["id"] for p in plans}:
            raise ValueError("Cleanup journal file set changed")
        return state
    accounting = run.read(run.PUBLIC / "accounting.json")
    if accounting.get("job_id") != job["id"] or accounting.get("status") != job["status"]:
        raise ValueError("Terminal accounting archive is missing or stale")
    events = jobs.list_events(settings, job["id"], client=client)
    checkpoints = jobs.list_checkpoints(settings, job["id"], client=client)
    if not isinstance(events, list) or not isinstance(checkpoints, list):
        raise ValueError("Training telemetry archive is incomplete")
    values = {"training-status.json": job, "training-events.json": events,
              "training-checkpoints.json": checkpoints, "accounting.json": accounting,
              "serving-outcome.json": outcome}
    if outcome["status"] == "scored":
        values.update({key + ".json": run.read(run.PUBLIC / (key + ".json")) for key in ("tuned", "frontier")})
    files = []
    for plan in plans:
        verified = verify_remote_content(client, plan)
        files.append({"id": plan["id"], "status": "verified", "metadata": verified, "attempts": []})
    for name, value in values.items():
        run.receipt("artifact-archive/" + name, value, settings)
    for plan in plans:
        if plan["kind"] == "result":
            target = run.PUBLIC / "artifact-archive" / plan["source"]
            target.write_bytes((run.PUBLIC / plan["source"]).read_bytes())
            if sha(target) != plan["sha256"]:
                raise ValueError("Result archive changed while taking its retained snapshot")
    names = list(values) + [p["source"] for p in plans if p["kind"] == "result"]
    state = {"identity": identity, "archived_at": stamp(), "files": files,
             "archive_sha256": {name: sha(run.PUBLIC / "artifact-archive" / name) for name in names},
             "retained": [{"kind": "job", "id": job["id"], "reason": "Terminal job history is retained."},
                 {"kind": "model", "id": job.get("fine_tuned_model"),
                  "reason": "No verified safe model deletion API; final model is retained."},
                 {"kind": "checkpoints", "count": len(checkpoints),
                  "reason": "No verified safe checkpoint deletion API; checkpoint assets are retained."}]}
    run.receipt("artifact-archive.json", {"at": state["archived_at"], **identity,
                "archive_sha256": state["archive_sha256"], "retained": state["retained"]}, settings)
    # A journal that admits deletion must never precede its public manifest.
    state["manifest_sha256"] = sha(run.PUBLIC / "artifact-archive.json")
    save(path, state)
    return state


def mark_registry(identifier, status):
    from fsi_ft.cleanup import _mark, read_registry
    path = run.ROOT / "evidence/RESOURCES.md"
    with resource_lock():
        for item in read_registry(path):
            if item.name == identifier and item.type == "file" and item.owner_task == "T75":
                _mark(path, item, status)


def delete_file(settings, client, state, plan):
    row = next(item for item in state["files"] if item["id"] == plan["id"])
    journal = run.LOCAL / "artifact-cleanup.json"
    if metadata(client, plan["id"]) is None:
        if not confirm_file_absence(client, plan["id"]):
            raise ValueError("File reappeared during absence reconciliation")
        row.update(status=row["status"] if row["status"] in COMPLETE else "already_absent", confirmed_at=stamp())
        save(journal, state)
        mark_registry(plan["id"], row["status"])
        return
    if row["status"] in COMPLETE:
        raise ValueError("A completed file deletion became visible again; manual reconciliation required")
    # Recheck exact bytes immediately before an initial or reconciled retry.
    verify_remote_content(client, plan)
    attempt = {"at": stamp(), "status": "intent", "sha256": plan["sha256"]}
    row["attempts"].append(attempt)
    row["status"] = "delete_pending"
    save(journal, state)
    try:
        result = jobs.as_dict(client.files.delete(plan["id"]))
        attempt["response"] = {"id": result.get("id"), "deleted": result.get("deleted")}
        attempt["status"] = "returned"
    except Exception as exc:
        attempt.update(status="error", error=error_summary(exc))
    save(journal, state)
    # A returned deleted:true also requires a working GET/list absence check.
    try:
        absent = confirm_file_absence(client, plan["id"])
    except Exception as exc:
        row.update(status="delete_unconfirmed", reconciliation_error=error_summary(exc))
        save(journal, state)
        raise
    row.update(status="deleted" if absent else "delete_unconfirmed", confirmed_at=stamp() if absent else None)
    save(journal, state)
    if not absent:
        raise RuntimeError("Deletion outcome remains unconfirmed; reconcile before retrying")
    mark_registry(plan["id"], row["status"])


def cleanup(settings, credential, *, execute=False, client=None):
    # Exclude the serving runner until all archive and file operations finish.
    with resource_lock("finish-" + run.RUN_KEY + ".lock"):
        connection = nullcontext(client.with_options(max_retries=0)) if client is not None else \
            run.live_client(settings, credential, "project", timeout=45, max_retries=0)
        with connection as sdk:
            job = run.exact_job(settings, sdk)
            if not job or job.get("status") not in jobs.TERMINAL_STATES:
                raise ValueError("Training must be terminal before artifact cleanup")
            outcome = verify_serving(settings, credential, job)
            plans = candidates(job)
            state = archive(settings, sdk, job, plans, outcome)
            try:
                if execute:
                    for plan in plans:
                        enabled()
                        delete_file(settings, sdk, state, plan)
            finally:
                result = {"at": stamp(), "job_id": job["id"], "execute": execute,
                          "status": "complete" if all(r["status"] in COMPLETE for r in state["files"]) else
                                    "partial" if execute else "planned",
                          "files": state["files"], "retained": state["retained"],
                          "archive_manifest": "artifact-archive.json"}
                run.receipt("artifact-cleanup.json", result, settings)
            return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-key", default="t75")
    parser.add_argument("--execute", action="store_true")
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
    try:
        result = cleanup(settings, credential, execute=args.execute)
        print(json.dumps({"ok": True, "status": result["status"]}), flush=True)
        return 0
    except Exception as exc:
        run.receipt("artifact-cleanup-error-" + str(time.time_ns()) + ".json",
                    {"at": stamp(), **error_summary(exc)}, settings)
        print(json.dumps({"ok": False, **error_summary(exc)}), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
