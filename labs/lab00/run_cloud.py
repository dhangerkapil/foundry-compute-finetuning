"""Resumable Lab 0 live operations. Invoke through BuildCoordinator durable jobs.

Connection values come only from .env. Receipts omit connection identifiers.
Cost estimates must be recorded in evidence/SPEND.md before a paid operation.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import UTC, datetime
import hashlib
import json
import math
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/lab00"
EVIDENCE = ROOT / "evidence/lab00"
LOCAL = ROOT / "outputs/lab00"
OPTIONS = {"max_completion_tokens": 2048}


def coordination_present(root=None):
    """Customer copies omit project coordination; installed machine tools do not opt them in."""
    try:
        (Path(root) if root is not None else ROOT).joinpath(".agents/coord").stat()
    except FileNotFoundError:
        return False
    return True  # Permission/I/O errors must not be mistaken for an uncoordinated copy.


def enabled(root=None):
    """Honor the source project's stop switch; customer copies have no coordination gate."""
    root = Path(root) if root is not None else ROOT
    if not coordination_present(root):
        return "not_applicable"
    cli = Path(os.environ.get("LOCALAPPDATA", "")) / "BuildCoordinator/bin/coordinator.cmd"
    command = str(cli) if cli.is_file() else shutil.which("coordinator")
    if not command:
        raise RuntimeError("BuildCoordinator project detected, but its stop-switch check is unavailable")
    result = subprocess.run([command, "is-enabled", str(root)], capture_output=True, timeout=30)
    if result.returncode:
        raise SystemExit("BuildCoordinator is disabled; no live operation started")
    return "enabled"


def stamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def safe(value, settings):
    from urllib.parse import urlparse
    text = json.dumps(value, ensure_ascii=False, default=str)
    values = [settings.project_endpoint, settings.openai_endpoint, settings.subscription_id,
              settings.tenant_id, settings.resource_group, settings.account_name, settings.project_name,
              urlparse(settings.project_endpoint).hostname, urlparse(settings.openai_endpoint).hostname]
    for item in sorted(set(values), key=len, reverse=True):
        if item:
            text = text.replace(item, "[REDACTED]")
    text = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "[REDACTED EMAIL]", text, flags=re.I)
    text = re.sub(r"[a-z0-9.-]+\.onmicrosoft\.com", "[REDACTED TENANT DOMAIN]", text, flags=re.I)
    return json.loads(text)


def save(path, value, settings=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if settings:
        value = safe(value, settings)
    temporary = path.with_suffix(path.suffix + "." + uuid.uuid4().hex + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    for attempt in range(8):
        try:
            temporary.replace(path)
            break
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(0.25 * (attempt + 1))


def verify_frozen_data():
    """Reject changed inputs before starting any paid data operation."""
    from fsi_ft.data import hash_file
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    required = ("train.jsonl", "validation.jsonl", "test.jsonl", "v2_probe.jsonl",
                "prompt.txt", "labels.json", "split-membership.jsonl", "validation.json")
    for filename in required:
        expected = manifest.get("artifacts", {}).get(filename, {}).get("sha256")
        if not isinstance(expected, str) or hash_file(DATA / filename) != expected:
            raise ValueError(f"Frozen artifact hash mismatch: {filename}; rebuild and review the data first")
    return manifest


def price_for(key):
    """Optional sourced rates; absent or null rates remain unavailable."""
    path = EVIDENCE / "prices.json"
    if not path.exists():
        return None
    from fsi_ft.evaluate import estimate_cost
    document = json.loads(path.read_text(encoding="utf-8"))
    price = document.get("prices", document).get(key)
    if price is not None and not isinstance(price, dict):
        raise ValueError(f"Price entry {key} must be an object or null")
    estimate_cost(0, 0, 1, price)  # Fail before inference if a complete rate card is malformed.
    return price


def hosting_for(price, *, key, hours=None, items=None, basis=None, note=None, receipt=None):
    """Require an explicit allocation before pricing a hosted evaluation.

    Keep the assumption in the rate card: the evidence harness recomputes costs
    from saved rows and preserves this metadata in its manifest. Changing only
    accounting inputs can therefore reuse the same cached model responses.
    Measured windows require a local receipt; its bytes are hashed, not changed.
    """
    from fsi_ft.evaluate import estimate_cost
    estimate_cost(0, 0, 1, price)
    values = (hours, items, basis, note)
    has_charge = price is not None and (price.get("hosting_per_hour") or 0) > 0
    if not has_charge and all(value is None for value in values) and receipt is None:
        # A missing rate card stays unavailable in the harness, not free.
        return price, 0, None
    if any(value is None for value in values):
        raise ValueError(f"Hosting charges for {key} require --hosting-hours, --amortization-items, "
                         "--hosting-basis and --hosting-note before evaluation")
    if (type(hours) not in (int, float) or not math.isfinite(hours) or hours <= 0 or
            type(items) is not int or items <= 0 or basis not in {"planned", "measured"} or
            not isinstance(note, str) or not note.strip()):
        raise ValueError("Hosting hours and amortization items must be positive; "
                         "hosting hours must be finite, basis planned or measured, and provenance note nonempty")
    if price is None or any(price.get(key) is None for key in
                            ("input_per_million", "output_per_million", "hosting_per_hour")):
        raise ValueError("Explicit hosting allocation requires a complete sourced rate card")
    if basis == "measured" and receipt is None:
        raise ValueError("Measured hosting requires --hosting-receipt naming an existing file in this repository")
    provenance = {}
    if receipt is not None:
        if not isinstance(receipt, (str, os.PathLike)) or not str(receipt).strip():
            raise ValueError("Hosting receipt must name an existing file in this repository")
        proof = (ROOT / receipt).resolve()
        try:
            relative = proof.relative_to(ROOT.resolve())
        except ValueError:
            raise ValueError("Hosting receipt must resolve inside this repository") from None
        if not proof.is_file():
            raise ValueError("Hosting receipt must be an existing file")
        provenance = {"receipt": relative.as_posix(),
                      "receipt_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
    price = dict(price)
    price["hosting_assumptions"] = {
        "basis": basis, "hours": hours, "amortization_items": items, "note": note.strip(), **provenance,
    }
    price["status"] = (price.get("status", "estimate") +
                       f"; {basis} hosting window with explicit allocation")
    return price, hours, items


def cancel_probe(settings, accepted, client, receipt, started, jobs_module):
    """Cancel immediately, then confirm with at most three short request pairs.

    Save the accepted ID before cancellation so a failed or interrupted cancel
    resumes against the existing journalled job rather than submitting again.
    """
    attempts = []
    latest = None
    status = "accepted, cancellation unconfirmed"

    def persist():
        value = {"creation": accepted, "cancellation": latest, "attempts": attempts,
                 "status": status}
        save(receipt, {"started": started, "finished": stamp(), "response": value}, settings)
        return value

    persist()
    bounded = client.with_options(timeout=10, max_retries=0)
    for attempt in range(3):
        # The first service request after accepting a probe must be cancellation.
        for operation, call in (("cancel", jobs_module.cancel_job), ("status", jobs_module.get_job)):
            try:
                latest = call(settings, accepted["id"], client=bounded)
                attempts.append({"at": stamp(), "operation": operation, "response": latest})
                if latest.get("status") == "cancelled":
                    status = "cancelled"
                    return persist()
                if latest.get("status") in {"succeeded", "failed"}:
                    status = "terminal without confirmed cancellation"
                    return persist()
            except Exception as exc:
                attempts.append({"at": stamp(), "operation": operation, "type": type(exc).__name__,
                                 "status_code": getattr(exc, "status_code", None),
                                 "body": getattr(exc, "body", None), "message": str(exc)})
            persist()
        if attempt < 2:
            time.sleep(attempt + 1)
    return persist()


def main():
    os.chdir(ROOT)
    enabled()
    from fsi_ft.config import Settings
    from fsi_ft import jobs
    from fsi_ft.cleanup import record_resource
    from fsi_ft.clients import ChatResult, chat, make_client
    from fsi_ft.data import read_jsonl, validate_jsonl, validate_split_isolation
    from fsi_ft.deploy import create_deployment, get_deployment, arm_request, account_path, wait_for_deployment
    from fsi_ft.evaluate import run_evaluation
    from azure.identity import AzureCliCredential

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["deploy", "scale", "evaluate", "submit", "monitor", "v2"])
    p.add_argument("--name", default="fsi-lab00-base-b77a")
    p.add_argument("--model", required=True)
    p.add_argument("--version")
    p.add_argument("--format", default="OpenAI")
    p.add_argument("--capacity", type=int, default=100)
    p.add_argument("--key", default="base")
    p.add_argument("--job-id")
    p.add_argument("--base-version")
    p.add_argument("--mai", action="store_true")
    p.add_argument("--limit", type=int)
    p.add_argument("--hosting-hours", type=float,
                   help="Explicit positive hosting window, required for a positive hosting rate")
    p.add_argument("--amortization-items", type=int,
                   help="Item count across which to allocate that hosting window")
    p.add_argument("--hosting-basis", choices=["planned", "measured"],
                   help="Whether the hosting window is an assumption or an observed duration")
    p.add_argument("--hosting-note", help="Explain the window and allocation, with receipt provenance if measured")
    p.add_argument("--hosting-receipt", help="Existing repo-local evidence file, required for measured hosting")
    args = p.parse_args()
    settings = Settings.load()
    # The mapped CLI already owns this project's sign-in. Slow shared hosts can
    # exceed the default chain's 30-second CLI timeout without an expired login.
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir

    def make_live_client(**kwargs):
        return make_client(settings, credential=AzureCliCredential(tenant_id=settings.tenant_id,
                                                                  process_timeout=120), **kwargs)
    started = stamp()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    LOCAL.mkdir(parents=True, exist_ok=True)
    receipt = EVIDENCE / (args.key + "-" + args.action + ".json")

    def registered(kind):
        return lambda value: record_resource(value.get("id", args.name) if kind != "deployment" else args.name,
                                               kind, owner_task="T3")

    try:
        if args.limit is not None and args.limit <= 0:
            raise ValueError("--limit must be positive")
        if args.action == "evaluate" and args.key == "tuned" and not args.base_version:
            raise ValueError("--base-version is required for a tuned evaluation")
        if args.action in {"evaluate", "submit", "v2"}:
            verify_frozen_data()
        if args.action in {"deploy", "scale"}:
            # Reuse one mapped Entra token across ARM reads and PUT. Spawning
            # Azure CLI for each poll exceeded the harness's shared timeout on
            # this busy host. The harness still enforces names, parent scope,
            # complete inventory, tags and idempotency.
            import httpx
            token = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120).get_token(
                "https://management.azure.com/.default").token
            def runner(command, **kwargs):
                url = command[command.index("--url") + 1]
                method = command[command.index("--method") + 1]
                body = None
                if "--body" in command:
                    body = json.loads(Path(command[command.index("--body") + 1][1:]).read_text(encoding="utf-8"))
                response = httpx.request(method, url, json=body,
                                         headers={"Authorization": "Bearer " + token},
                                         timeout=kwargs.get("timeout", 60))
                result = subprocess.CompletedProcess(command, 0 if response.is_success else 1,
                                                     response.text if response.is_success else "",
                                                     "" if response.is_success else response.text)
                if result.returncode:
                    save(EVIDENCE / (args.key + "-arm-error.json"),
                         {"at": stamp(), "returncode": result.returncode, "stderr": result.stderr}, settings)
                return result
            if args.action == "scale":
                existing = get_deployment(settings, args.name, runner=runner)
                expected_model = {"format": args.format, "name": args.model, "version": args.version}
                if (not args.name.startswith("fsi-lab00-") or existing.get("tags", {}).get("workshop") != "fsi-ft"
                        or existing.get("properties", {}).get("model") != expected_model
                        or existing.get("sku", {}).get("name") != "GlobalStandard" or args.capacity < 1):
                    raise ValueError("Scale target must match the recorded Lab 0 model and ownership")
                properties = {"model": expected_model}
                if existing.get("properties", {}).get("raiPolicyName"):
                    properties["raiPolicyName"] = existing["properties"]["raiPolicyName"]
                arm_request(settings, "PUT", account_path(settings) + "/deployments/" + args.name,
                            body={"sku": {"name": "GlobalStandard", "capacity": args.capacity},
                                  "tags": existing["tags"], "properties": properties}, runner=runner)
                value = wait_for_deployment(settings, args.name, runner=runner)
            else:
                value = create_deployment(settings, args.name, model=args.model, model_version=args.version,
                                          model_format=args.format, capacity=args.capacity,
                                          on_created=registered("deployment"), runner=runner)
            value = {"name": args.name, "sku": value.get("sku"), "tags": value.get("tags"),
                     "model": value.get("properties", {}).get("model"),
                     "state": value.get("properties", {}).get("provisioningState")}
        elif args.action == "evaluate":
            if not args.version:
                raise ValueError("--version is required")
            name = settings.frontier_deployment if args.key == "frontier" else args.name
            records = read_jsonl(DATA / "test.jsonl")
            if args.limit is not None:
                if args.limit > len(records):
                    raise ValueError("--limit exceeds the frozen test set size")
                records = records[:args.limit]
            prompt = (DATA / "prompt.txt").read_text(encoding="utf-8")
            labels = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))
            price, hosting_hours, amortization_items = hosting_for(
                price_for(args.key), key=args.key, hours=args.hosting_hours,
                items=args.amortization_items, basis=args.hosting_basis, note=args.hosting_note,
                receipt=args.hosting_receipt)
            client = make_live_client(timeout=120, max_retries=5)
            if args.mai:
                client = client.with_options(base_url=settings.openai_endpoint.rstrip("/") + "/mai/v1/")
            cache = LOCAL / "responses" / args.key
            cache.mkdir(parents=True, exist_ok=True)

            def call(cfg, deployment, messages, **kwargs):
                contract = {"deployment": deployment, "model": args.model, "version": args.version,
                            "endpoint_hash": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest(),
                            "tenant_hash": hashlib.sha256(settings.tenant_id.encode()).hexdigest(),
                            "project_hash": hashlib.sha256(settings.project_endpoint.encode()).hexdigest(),
                            "route": "mai/v1" if args.mai else "openai/v1",
                            "messages": messages, "options": OPTIONS}
                digest = hashlib.sha256(json.dumps(contract, sort_keys=True).encode()).hexdigest()
                cached = cache / (digest + ".json")
                if cached.exists():
                    return ChatResult(**json.loads(cached.read_text(encoding="utf-8")))
                result = chat(cfg, deployment, messages, client=client, **kwargs)
                save(cached, result.to_dict())
                print(json.dumps({"event": "response_saved", "key": args.key,
                                  "completed": len(list(cache.glob("*.json"))), "tokens": result.total_tokens}), flush=True)
                return result

            try:
                value = run_evaluation(settings, name, records, prompt, model_id=args.model,
                                       model_version=args.version, base_model_id="gpt-oss-20b" if args.key == "tuned" else args.model,
                                       base_model_version=args.base_version or args.version,
                                       labels=labels, dataset_type="benchmark", concurrency=4,
                                       hosting_hours=hosting_hours, amortization_items=amortization_items,
                                       timeout=120, max_retries=5, chat_options=OPTIONS, chat_fn=call, price=price)
            finally:
                client.close()
            save(EVIDENCE / (args.key + ("-smoke" if args.limit else "") + ".json"), value, settings)
            value = {"output": str(EVIDENCE.relative_to(ROOT) / (args.key + ("-smoke" if args.limit else "") + ".json")),
                     "items": len(records), "metrics": value.get("metrics"), "telemetry": value.get("telemetry")}
        elif args.action in {"submit", "v2"}:
            probe = args.action == "v2"
            train = DATA / ("v2_probe.jsonl" if probe else "train.jsonl")
            validation = DATA / "validation.jsonl"
            validate_jsonl(train).require_valid()
            if not probe:
                validate_jsonl(validation).require_valid()
                validate_split_isolation({"train": train, "validation": validation, "test": DATA / "test.jsonl"},
                                         key=lambda row: row["input"] if "input" in row else
                                         next(m["content"] for m in row["messages"] if m["role"] == "user"))
            folder = LOCAL / "submissions" / ("v2" if probe else "sft-default")
            with make_live_client(timeout=120, max_retries=0) as client:
                training = jobs.upload_file(settings, train, client=client, journal_path=folder / "training.json",
                                            on_created=registered("file"))
                val = None if probe else jobs.upload_file(settings, validation, client=client,
                                                         journal_path=folder / "validation.json", on_created=registered("file"))
                value = jobs.submit_sft(settings, training["id"], model=args.model,
                                        validation_file=val["id"] if val else None,
                                        training_type="global", suffix="fsi-lab00-v2-b77a" if probe else "fsi-lab00-sft-b77a",
                                        client=client, journal_path=folder / "job.json", on_created=registered("job"))
                # Save accepted ID before cancellation or subsequent network work.
                save(receipt, {"started": started, "finished": stamp(), "response": value}, settings)
                if probe:
                    value = cancel_probe(settings, value, client, receipt, started, jobs)
                    if value["status"] != "cancelled":
                        raise RuntimeError(f"V2 job {value['creation']['id']} accepted; {value['status']}. "
                                           "Resume the same v2 command to retry cancellation of this saved job.")
        else:
            if not args.job_id:
                raise ValueError("--job-id is required")
            with make_live_client(timeout=60, max_retries=3) as client:
                deadline = time.monotonic() + 3 * 3600
                while True:
                    enabled()
                    value = jobs.get_job(settings, args.job_id, client=client)
                    save(EVIDENCE / "training-status.json", value, settings)
                    print(json.dumps({"at": stamp(), "job_id": args.job_id, "status": value.get("status")}), flush=True)
                    if value.get("status") in jobs.TERMINAL_STATES:
                        save(EVIDENCE / "training-events.json", jobs.list_events(settings, args.job_id, client=client), settings)
                        save(EVIDENCE / "training-checkpoints.json", jobs.list_checkpoints(settings, args.job_id, client=client), settings)
                        files = jobs.download_results(settings, args.job_id, EVIDENCE / "training-results", client=client)
                        value = {"job": value, "result_files": [str(f.relative_to(ROOT)) for f in files]}
                        break
                    if time.monotonic() > deadline:
                        raise TimeoutError("Training remains active; resume monitoring using the saved ID")
                    time.sleep(45)
        save(receipt, {"started": started, "finished": stamp(), "response": value}, settings)
        print(json.dumps({"ok": True, "receipt": str(receipt.relative_to(ROOT))}), flush=True)
    except Exception as exc:
        body = getattr(exc, "body", None)
        save(receipt.with_name(receipt.stem + "-error.json"),
             {"started": started, "finished": stamp(), "type": type(exc).__name__,
              "status_code": getattr(exc, "status_code", None), "body": body, "message": str(exc)}, settings)
        print(json.dumps({"ok": False, "error_type": type(exc).__name__,
                          "receipt": str(receipt.with_name(receipt.stem + "-error.json").relative_to(ROOT))}), flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
