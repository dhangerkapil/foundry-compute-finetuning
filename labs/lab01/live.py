"""Facilitator's resumable four-pack SFT lifecycle. Use BuildCoordinator durable jobs.

Cloud operations require this project's .env and prior SPEND.md allowances.
Participant jobs use the harness CLI with their own journals, as in the guides.
"""
from __future__ import annotations

from fsi_ft.artifacts import read_json, resolve_json, json_exists, content_sha256, compress_json

import argparse
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

from labs.lab00.run_cloud import enabled, safe, save, stamp

ROOT = Path(__file__).resolve().parents[2]
PACKS = ("a-extract", "a-code", "b-extract", "b-code")


def paths(pack):
    if pack not in PACKS:
        raise ValueError("Unknown frozen pack")
    lab = "lab01" if pack.endswith("extract") else "lab02"
    return (ROOT / "data/packs" / pack,
            ROOT / "evidence" / lab / ("trackA" if pack.startswith("a-") else "trackB"),
            ROOT / "outputs" / lab / pack,
            f"fsi-{lab}-{pack}-6a01")


def validate(pack, *, record_evidence=False):
    """Check a frozen pack; only training admission records public evidence.

    Routine guide and notebook checks write under ignored outputs so they do
    not replace the original pre-submission validation timestamp.
    """
    from fsi_ft.data import hash_file, read_jsonl, validate_jsonl, validate_split_isolation
    from jsonschema import Draft202012Validator
    data, evidence, local, _ = paths(pack)
    manifest = read_json(data / "manifest.json")
    for name, expected in manifest["sha256"].items():
        if hash_file(data / name) != expected:
            raise ValueError(f"Frozen file changed: {pack}/{name}")
    for spec in manifest.get("taxonomies", {}).values():
        if hash_file(ROOT / spec["file"]) != spec["sha256"]:
            raise ValueError("Frozen taxonomy changed")
    splits = {split: data / (split + ".jsonl") for split in ("train", "val", "test", "realistic")}
    reports = {}
    for split, path in splits.items():
        report = validate_jsonl(path).require_valid().to_dict()
        report["path"] = path.relative_to(ROOT).as_posix()
        rows, meta = read_jsonl(path), read_jsonl(data / (split + ".meta.jsonl"))
        if len(rows) != len(meta) or len(rows) != manifest["counts"][split]["total"]:
            raise ValueError("Split length differs from frozen manifest")
        for row, metadata in zip(rows, meta):
            schema = read_json(ROOT / "data/schemas" / f"{pack}.{metadata['subtask']}.schema.json")
            Draft202012Validator(schema).validate(json.loads(row["messages"][-1]["content"]))
        reports[split] = report
    isolation = validate_split_isolation(splits, key=lambda row: next(m["content"] for m in row["messages"] if m["role"] == "user"))
    isolation["splits"] = {split: path.relative_to(ROOT).as_posix() for split, path in splits.items()}
    result = {"pack": pack, "at": stamp(), "frozen_manifest_sha256": hash_file(data / "manifest.json"),
              "splits": reports, "isolation": isolation, "valid": True}
    save((evidence if record_evidence else local) / "validation.json", result)
    return result


def account_hash(settings):
    return hashlib.sha256(settings.account_resource_id.encode()).hexdigest()


def client_for(settings):
    from azure.identity import AzureCliCredential
    from fsi_ft.clients import make_client
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    return make_client(settings, credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120),
                       timeout=120, max_retries=0)


def checked_submit(settings, pack):
    from fsi_ft.data import hash_file
    receipt = read_json(paths(pack)[1] / "training-submit.json")
    if receipt.get("account_sha256") != account_hash(settings):
        raise ValueError("Saved job belongs to a different environment")
    if receipt.get("pack") != pack or receipt.get("data_manifest_sha256") != hash_file(paths(pack)[0] / "manifest.json"):
        raise ValueError("Saved job belongs to a different frozen pack")
    if not isinstance(receipt.get("response", {}).get("id"), str) or not receipt["response"]["id"].strip():
        raise ValueError("Saved job receipt has no job ID")
    return receipt


def checked_baseline(settings, pack):
    """Require the complete frozen untuned run before any training upload or POST."""
    from labs.lab01 import evaluate
    from fsi_ft.evaluate import canonical_hash
    baseline = paths(pack)[1] / "runs/base.json"
    if not json_exists(baseline):
        raise ValueError("Evaluate this pack's untuned baseline before submitting training")
    run = read_json(baseline)
    contract = run.get("contract", {})
    manifest = evaluate.verify_pack(pack)
    if (run.get("complete") is not True or run.get("key") != "base" or
            contract.get("pack") != pack or contract.get("model_id") != "gpt-oss-20b" or
            contract.get("serving") != "managed" or
            contract.get("endpoint_sha256") != canonical_hash(settings.openai_endpoint) or
            contract.get("frozen_hashes") != manifest["sha256"] or
            contract.get("taxonomy_hashes") != {k: v["sha256"] for k, v in manifest["taxonomies"].items()}):
        raise ValueError("Baseline is incomplete or belongs to another model, environment or frozen pack")
    rows = run.get("rows", [])
    splits = {r["split"] for r in rows}
    if not {"val", "test", "realistic"} <= splits:
        raise ValueError("Baseline must cover val, test and realistic before training")
    expected = evaluate.load_records(pack, sorted(s for s in splits if not s.startswith("sweep/")),
                                     sweep=any(s.startswith("sweep/") for s in splits))
    wanted = {r["id"]: r for r in expected}
    if (len(rows) != len(wanted) or {r["id"] for r in rows} != set(wanted) or
            run.get("data_sha256") != canonical_hash([wanted[r["id"]] for r in rows])):
        raise ValueError("Baseline coverage or frozen-data digest does not match")
    for row in rows:
        record = wanted.get(row["id"])
        if record is None or any(row.get(k) != v for k, v in record.items()) or not isinstance(row.get("output"), str):
            raise ValueError("Baseline row does not match frozen data or has no model output")
        request = evaluate.request_contract(record, endpoint=settings.openai_endpoint,
            deployment=contract["deployment"], model_id=contract["model_id"], model_version=contract["model_version"],
            incarnation=contract["incarnation_sha256"], options=contract["options"])
        if row.get("request_sha256") != canonical_hash(request):
            raise ValueError("Baseline response does not match its recorded inference request")
    return run


def submit(settings, pack, epochs=1):
    from fsi_ft import jobs
    from fsi_ft.cleanup import record_resource
    data, evidence, local, name = paths(pack)
    validation = validate(pack, record_evidence=True)
    checked_baseline(settings, pack)
    # Fixed design: all four jobs use one epoch. Changes need a new experiment.
    if type(epochs) is not int or epochs != 1:
        raise ValueError("This frozen experiment predeclares exactly one epoch")
    folder = local / "submissions/one-epoch"
    def register(kind):
        return lambda result: record_resource(result["id"], kind, owner_task="T6")
    with client_for(settings) as client:
        train = jobs.upload_file(settings, data / "train.jsonl", client=client,
                                 journal_path=folder / "training.json", on_created=register("file"))
        val = jobs.upload_file(settings, data / "val.jsonl", client=client,
                               journal_path=folder / "validation.json", on_created=register("file"))
        job = jobs.submit_sft(settings, train["id"], model="gpt-oss-20b", validation_file=val["id"],
                              training_type="global", hyperparameters={"n_epochs": epochs}, suffix=name,
                              client=client, journal_path=folder / "job.json", on_created=register("job"))
    result = {"at": stamp(), "pack": pack, "account_sha256": account_hash(settings),
              "data_manifest_sha256": validation["frozen_manifest_sha256"],
              "training_file": train["id"], "validation_file": val["id"],
              "requested_hyperparameters": {"n_epochs": epochs}, "requested_training_type": "global",
              "selection": "final artifact of one predeclared epoch; no test-based checkpoint selection",
              "response": job}
    save(evidence / "training-submit.json", result, settings)
    return result


def status(settings, pack, monitor=False):
    from fsi_ft import jobs
    from fsi_ft.cleanup import record_resource, read_registry, _mark
    receipt = checked_submit(settings, pack)
    evidence = paths(pack)[1]
    job_id = receipt["response"]["id"]
    deadline = time.monotonic() + 4 * 3600
    with client_for(settings) as client:
        while True:
            enabled()
            result = jobs.get_job(settings, job_id, client=client.with_options(max_retries=3))
            save(evidence / "training-status.json", result, settings)
            print(json.dumps({"pack": pack, "at": stamp(), "job_id": job_id, "status": result["status"]}), flush=True)
            if result["status"] in jobs.TERMINAL_STATES:
                events = jobs.list_events(settings, job_id, client=client)
                checkpoints = jobs.list_checkpoints(settings, job_id, client=client)
                save(evidence / "training-events.json", events, settings)
                save(evidence / "training-checkpoints.json", checkpoints, settings)
                files = jobs.download_results(settings, job_id, evidence / "training-results", client=client) if result.get("result_files") else []
                for file_id in result.get("result_files") or []:
                    record_resource(file_id, "file", owner_task="T6")
                billed = []
                for event in events:
                    match = re.search(r"Training tokens billed:\s*(\d+)", event.get("message", ""))
                    if match:
                        billed.append(int(match.group(1)))
                count = billed[-1] if billed else result.get("trained_tokens")
                summary = {"at": stamp(), "job_id": job_id, "status": result["status"],
                           "model": result.get("model"), "fine_tuned_model": result.get("fine_tuned_model"),
                           "model_id": result.get("fine_tuned_model"), "model_version": "UNREPORTED",
                           "base_model_version": (result.get("metadata") or {}).get("model_version", "UNREPORTED"),
                           "training_type": result.get("trainingType", "UNREPORTED"),
                           "hyperparameters": result.get("hyperparameters"), "trained_tokens": result.get("trained_tokens"),
                           "requested_hyperparameters": receipt.get("requested_hyperparameters", {"n_epochs": 1}),
                           "requested_training_type": "global", "seed": result.get("seed"),
                           "billed_training_tokens": billed[-1] if billed else None,
                           "training_cost_estimate_usd": count / 1e6 * 3.60 if count is not None else None,
                           "cost_basis": "reported billed tokens" if billed else "reported trained tokens, billable token count unverified",
                           "price_source": "https://azure.microsoft.com/en-us/pricing/details/azure-openai/",
                           "rate_as_of": "2026-12-10", "rate_usd_per_million": 3.60,
                           "result_files": [p.relative_to(ROOT).as_posix() for p in files]}
                save(evidence / "training-summary.json", summary, settings)
                for item in read_registry(ROOT / "evidence/RESOURCES.md"):
                    if item.name == job_id and item.status != "terminal":
                        _mark(ROOT / "evidence/RESOURCES.md", item, "terminal")
                return result
            if not monitor:
                return result
            if time.monotonic() >= deadline:
                raise TimeoutError("Training still active; resume monitoring the saved ID")
            time.sleep(45)


def deploy(settings, pack):
    from azure.identity import AzureCliCredential
    import httpx
    from fsi_ft.cleanup import record_resource
    from fsi_ft.deploy import create_deployment
    from fsi_ft.clients import chat
    receipt = checked_submit(settings, pack)
    evidence, local, name = paths(pack)[1:]
    result = status(settings, pack)
    if result["status"] != "succeeded" or not result.get("fine_tuned_model"):
        raise ValueError("A successful saved job with a model artifact is required")
    token = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120).get_token("https://management.azure.com/.default").token
    def runner(command, **kwargs):
        url, method = command[command.index("--url") + 1], command[command.index("--method") + 1]
        body = read_json(Path(command[command.index("--body") + 1][1:])) if "--body" in command else None
        response = httpx.request(method, url, json=body, headers={"Authorization": "Bearer " + token}, timeout=kwargs.get("timeout", 60))
        return subprocess.CompletedProcess(command, 0 if response.is_success else 1,
                                           response.text if response.is_success else "", "" if response.is_success else response.text)
    def register(value):
        record_resource(name, "deployment", owner_task="T6")
        save(evidence / "deployment.json", {"at": stamp(), "account_sha256": account_hash(settings),
             "name": name, "job_id": result["id"], "deployment": value}, settings)
    value = create_deployment(settings, name, model=result["fine_tuned_model"], model_format="OpenAI-OSS", capacity=100,
                              runner=runner, on_created=register, timeout=900)
    register(value)
    with client_for(settings) as client:
        ready = chat(settings, name, [{"role": "user", "content": "Reply with READY."}],
                     client=client, max_completion_tokens=64, max_retries=5, timeout=120)
    save(evidence / "deployment-readiness.json", {"at": stamp(), "name": name, "job_id": result["id"],
         "fine_tuned_model": result["fine_tuned_model"], "smoke": ready.to_dict() if hasattr(ready, "to_dict") else vars(ready)}, settings)
    return {"name": name, "model": result["fine_tuned_model"], "state": value.get("properties", {}).get("provisioningState")}


def main():
    os.chdir(ROOT)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["validate", "submit", "status", "monitor", "deploy"])
    p.add_argument("--pack", required=True, choices=PACKS)
    p.add_argument("--epochs", type=int, default=1)
    args = p.parse_args()
    if args.action == "validate":
        value = validate(args.pack)
    else:
        enabled()
        from fsi_ft.config import Settings
        settings = Settings.load(ROOT / ".env")
        if settings.azure_config_dir:
            os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
        try:
            if args.action == "submit":
                value = submit(settings, args.pack, args.epochs)
            elif args.action in {"status", "monitor"}:
                value = status(settings, args.pack, args.action == "monitor")
            else:
                value = deploy(settings, args.pack)
        except Exception as exc:
            save(paths(args.pack)[1] / (args.action + "-error.json"),
                 {"at": stamp(), "type": type(exc).__name__, "message": str(exc), "body": getattr(exc, "body", None)}, settings)
            raise RuntimeError(f"{args.action} failed; see sanitized {args.action}-error.json") from None
        value = safe(value, settings)
    print(json.dumps(value, ensure_ascii=False, default=str), flush=True)


if __name__ == "__main__":
    main()
