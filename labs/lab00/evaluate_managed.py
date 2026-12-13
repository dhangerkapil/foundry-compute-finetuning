"""Evaluate the bounded Managed Compute baseline through the shared harness.

Run only after the owner confirms the deployment is ready. This command makes
paid inference calls; it neither creates nor extends the deployment. The separate
managed_base.py lifecycle job must remain alive until the deployment is deleted.

The resource OpenAI v1 route is documented at:
https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import threading
import time
from typing import Any

from azure.identity import AzureCliCredential
from fsi_ft.clients import make_client
from fsi_ft.config import Settings
from fsi_ft.data import read_jsonl
from fsi_ft.evaluate import run_evaluation

if __package__:
    from . import managed_base
    from .run_cloud import DATA, EVIDENCE, LOCAL, OPTIONS, ROOT, enabled, save, stamp, verify_frozen_data
else:
    import managed_base
    from run_cloud import DATA, EVIDENCE, LOCAL, OPTIONS, ROOT, enabled, save, stamp, verify_frozen_data


MODEL_ID = "gpt-oss-20b"
MODEL_VERSION = "10"
RATE_SOURCE = "https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/"
RECEIPT_MAX_AGE_SECONDS = 180


def timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("Deployment timestamps must include a timezone")
    return parsed


def ready_receipt(path: Path, settings: Any, *, now: datetime | None = None) -> dict:
    """Read the lifecycle job's current receipt, rejecting stale or foreign state."""
    now = now or datetime.now(UTC)
    receipt = json.loads(path.read_text(encoding="utf-8"))
    if (receipt.get("name") != managed_base.NAME or
            receipt.get("account_sha256") != managed_base.account_fingerprint(settings) or
            receipt.get("model_asset_version") != MODEL_VERSION or
            receipt.get("api_version") != managed_base.API_VERSION):
        raise ValueError("Managed baseline receipt does not match this environment and model")
    if receipt.get("status") != "ready" or not receipt.get("create_requested_at") or not receipt.get("accepted_at"):
        raise ValueError("Managed baseline has no ready, accepted creation receipt")
    request = receipt.get("request", {})
    template = request.get("properties", {}).get("deploymentTemplate", "")
    if request != managed_base.deployment_body(template):
        raise ValueError("Managed baseline request differs from the reviewed deployment")
    deployment = receipt.get("deployment", {})
    managed_base.verify_owned(deployment, request)
    if deployment.get("name") != managed_base.NAME or deployment.get("properties", {}).get("provisioningState") != "Succeeded":
        raise ValueError("Managed baseline deployment is not ready")
    count = managed_base.accelerator_count(deployment)
    if count is None or receipt.get("accelerators_per_instance") != count:
        raise ValueError("Managed baseline accelerator count is missing or inconsistent")
    if deployment.get("properties", {}).get("totalAccelerators") != count:
        raise ValueError("Managed baseline total accelerator count is missing or inconsistent")
    created = timestamp(receipt["created_at"])
    requested = timestamp(receipt["create_requested_at"])
    accepted = timestamp(receipt["accepted_at"])
    deadline = timestamp(receipt["delete_by"])
    updated = timestamp(receipt["updated_at"])
    if not created <= requested <= accepted <= updated <= now:
        raise ValueError("Managed baseline receipt timestamps are inconsistent")
    if not 0 < (deadline - created).total_seconds() <= managed_base.MAX_LIFETIME_SECONDS or now >= deadline:
        raise ValueError("Managed baseline deletion deadline is expired or exceeds the bound")
    if (now - updated).total_seconds() > RECEIPT_MAX_AGE_SECONDS:
        raise ValueError("Managed baseline lifecycle receipt is stale; verify its durable job")
    return receipt


def identity(receipt: dict) -> dict:
    """Bind cached calls to one accepted deployment incarnation, not a reused name."""
    return {key: receipt[key] for key in
            ("name", "account_sha256", "created_at", "create_requested_at", "accepted_at", "request")}


def cost_snapshot(receipt: dict, at: datetime) -> dict:
    count = receipt["accelerators_per_instance"]
    elapsed = max(0.0, (at - timestamp(receipt["create_requested_at"])).total_seconds()) / 3600
    hourly = count * managed_base.RATE_PER_GPU_HOUR
    return {"status": "ongoing estimate; reconcile after confirmed deletion",
            "billing_basis": "dedicated GPU lifetime, not token usage",
            "gpu_family": "A100_80GB", "gpu_count": count,
            "usd_per_gpu_hour": managed_base.RATE_PER_GPU_HOUR, "estimated_hourly_usd": hourly,
            "window_start": receipt["create_requested_at"], "window_end": at.isoformat(),
            "elapsed_hours_since_create_request": elapsed,
            "estimated_usd_through_snapshot": elapsed * hourly,
            "actual_billed_usd": None, "final_lifetime_usd": None,
            "token_usd": None, "token_price_status": "not applicable to dedicated GPU billing",
            "source": RATE_SOURCE, "as_of": "2026-12-10",
            "note": "Wall time includes provisioning and idle time. Billing granularity and invoiced duration are unverified. "
                    "This is an ongoing resource estimate, not an incremental per-request charge."}


class ManagedChat:
    """Cache full SDK completions and preserve absent usage and finish reasons."""

    def __init__(self, settings: Any, receipt_path: Path, client: Any, cache_dir: Path, *, clock=None):
        self.settings, self.receipt_path, self.client, self.cache_dir = settings, receipt_path, client, cache_dir
        self.clock = clock or (lambda: datetime.now(UTC))
        self.receipt = ready_receipt(receipt_path, settings, now=self.clock())
        self.incarnation = identity(self.receipt)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.responses: dict[str, dict] = {}
        self.lock = threading.Lock()

    def contract(self, messages: list[dict]) -> dict:
        cfg = self.settings
        return {"deployment": managed_base.NAME, "model": MODEL_ID, "version": MODEL_VERSION,
                "deployment_incarnation": self.incarnation,
                "endpoint_hash": hashlib.sha256(cfg.openai_endpoint.encode()).hexdigest(),
                "tenant_hash": hashlib.sha256(cfg.tenant_id.encode()).hexdigest(),
                "project_hash": hashlib.sha256(cfg.project_endpoint.encode()).hexdigest(),
                "route": "openai/v1", "messages": messages, "options": dict(OPTIONS)}

    def key(self, messages: list[dict]) -> str:
        return hashlib.sha256(json.dumps(self.contract(messages), sort_keys=True).encode()).hexdigest()

    def __call__(self, settings: Any, deployment: str, messages: list[dict], *,
                 timeout: float = 120, max_retries: int = 5, **options) -> dict:
        if deployment != managed_base.NAME or options != OPTIONS or timeout != 120 or max_retries != 5:
            raise ValueError("Managed baseline calls must use the frozen evaluation contract")
        if managed_base.account_fingerprint(settings) != self.incarnation["account_sha256"]:
            raise ValueError("Managed baseline call settings differ from the accepted receipt")
        contract = self.contract(messages)
        digest = self.key(messages)
        cached = self.cache_dir / (digest + ".json")
        if cached.exists():
            envelope = json.loads(cached.read_text(encoding="utf-8"))
            if envelope.get("contract") != contract:
                raise ValueError("Managed baseline response cache contract is inconsistent")
        else:
            current = ready_receipt(self.receipt_path, self.settings, now=self.clock())
            if identity(current) != self.incarnation:
                raise ValueError("Managed baseline changed during evaluation")
            if (timestamp(current["delete_by"]) - self.clock()).total_seconds() <= timeout + 60:
                raise ValueError("Managed baseline is too close to its deletion deadline for another request")
            started = time.perf_counter()
            response = self.client.chat.completions.create(model=deployment, messages=messages, **options)
            envelope = {"schema_version": 1, "contract": contract, "captured_at": self.clock().isoformat(),
                        "latency_seconds": time.perf_counter() - started,
                        "request_id": getattr(response, "_request_id", None),
                        "raw_response": response.model_dump(mode="json")}
            # Persist the raw completion before parsing; even malformed responses
            # are retained and never silently repeated on a resumed evaluation.
            save(cached, envelope)
            print(json.dumps({"event": "response_saved", "key": "base-managed", "cache_sha256": digest}), flush=True)
        raw = envelope["raw_response"]
        choices = raw.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ValueError("Managed completion omitted choices; raw response retained")
        output = choices[0].get("message", {}).get("content")
        if output is None:
            output = ""
        if not isinstance(output, str):
            raise ValueError("Managed completion content is not text; raw response retained")
        usage = raw.get("usage") or {}
        result = {"output": output, "latency_seconds": envelope["latency_seconds"],
                  "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                  "total_tokens": usage.get("total_tokens"), "request_id": envelope.get("request_id")}
        with self.lock:
            self.responses[digest] = envelope
        return result

    def annotate(self, run: dict) -> list[dict]:
        """Join complete response evidence to the harness's ordered test rows."""
        raw_responses = []
        finishes = Counter()
        diagnostics = {}
        for row in run["rows"]:
            messages = [{"role": "system", "content": run["prompt"]}, {"role": "user", "content": row["input"]}]
            digest = self.key(messages)
            envelope = self.responses[digest]
            raw = envelope["raw_response"]
            reason = raw["choices"][0].get("finish_reason")
            finishes[str(reason)] += 1
            row["raw_output"] = raw["choices"][0].get("message", {}).get("content")
            # The evidence harness reconstructs frozen inputs by excluding its
            # fixed result-field set. Keep extra diagnostics outside rows.
            diagnostics[str(row["id"])] = {"cache_sha256": digest, "finish_reason": reason,
                                           "usage": raw.get("usage"), "response_id": raw.get("id"),
                                           "model_reported": raw.get("model"), "captured_at": envelope["captured_at"]}
            raw_responses.append({"record_id": row["id"], "cache_sha256": digest,
                                  "captured_at": envelope["captured_at"], "request_id": envelope.get("request_id"),
                                  "raw_response": raw})
        run["serving"] = {"type": "GlobalManagedCompute", "model_asset_uri": managed_base.MODEL,
                          "model_asset_version": MODEL_VERSION,
                          "deployment_template": self.receipt["deployment"]["properties"]["deploymentTemplate"],
                          "template_version_status": self.receipt.get("template_version_status", "UNVERIFIED"),
                          "weight_lineage_equivalence": self.receipt.get("weight_lineage_equivalence", "UNVERIFIED"),
                          "training_catalog_version": self.receipt.get("training_catalog_version"),
                          "runtime_and_quantization_equivalence": "UNVERIFIED against the serverless tuned deployment",
                          "deployment_incarnation": self.incarnation,
                          "receipt": "evidence/lab00/managed-base-deployment.json"}
        run["response_evidence"] = diagnostics
        run["telemetry"]["finish_reasons"] = dict(finishes)
        run["telemetry"]["cost"] = {"status": "unavailable", "total_usd": None, "per_1000_items_usd": None,
                                     "reason": "Dedicated GPU cost is recorded separately and finalizes after deletion"}
        run["telemetry"]["dedicated_gpu_cost"] = cost_snapshot(self.receipt, self.clock())
        return raw_responses


def main() -> None:
    os.chdir(ROOT)
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path, default=LOCAL / "managed-base.json")
    parser.add_argument("--limit", type=int, help="Smoke-test the first N frozen rows; never overwrite base.json")
    args = parser.parse_args()
    settings = Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    manifest = verify_frozen_data()
    records = read_jsonl(DATA / "test.jsonl")
    if args.limit is not None:
        if not 1 <= args.limit <= len(records):
            raise ValueError("--limit must be within the frozen test set")
        records = records[:args.limit]
    prompt = (DATA / "prompt.txt").read_text(encoding="utf-8")
    labels = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))
    ready_receipt(args.receipt, settings)
    started = stamp()
    suffix = "-smoke" if args.limit is not None else ""
    receipt_path = EVIDENCE / ("base-managed-evaluate" + suffix + ".json")
    try:
        with make_client(settings, timeout=120, max_retries=5,
                         credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)) as client:
            call = ManagedChat(settings, args.receipt, client, LOCAL / "responses/base-managed")
            value = run_evaluation(settings, managed_base.NAME, records, prompt,
                                   model_id=MODEL_ID, model_version=MODEL_VERSION,
                                   base_model_id=MODEL_ID, base_model_version=MODEL_VERSION,
                                   labels=labels, dataset_type="benchmark", concurrency=4,
                                   timeout=120, max_retries=5, chat_options=OPTIONS, chat_fn=call, price=None)
            raw = call.annotate(value)
        raw_file = EVIDENCE / ("base-raw-responses" + suffix + ".json")
        value["raw_responses_file"] = raw_file.relative_to(ROOT).as_posix()
        value["frozen_file_sha256"] = {name: manifest["artifacts"][name]["sha256"]
                                       for name in ("test.jsonl", "prompt.txt", "labels.json")}
        save(raw_file, raw, settings)
        output = EVIDENCE / ("base" + suffix + ".json")
        save(output, value, settings)
        receipt = {"started": started, "finished": stamp(), "status": "succeeded",
                   "output": output.relative_to(ROOT).as_posix(), "items": len(records),
                   "model_id": MODEL_ID, "model_version": MODEL_VERSION,
                   "metrics": value["metrics"], "telemetry": value["telemetry"]}
        save(receipt_path, receipt, settings)
        print(json.dumps({"status": "succeeded", "items": len(records), "output": output.relative_to(ROOT).as_posix()}), flush=True)
    except Exception as exc:
        save(receipt_path, {"started": started, "finished": stamp(), "status": "failed",
                            "error_type": type(exc).__name__, "status_code": getattr(exc, "status_code", None),
                            "body": getattr(exc, "body", None), "message": str(exc)}, settings)
        raise


if __name__ == "__main__":
    main()
