"""Check V4: read-only Managed Compute quota, capacity and inventory in your project.

Every request is an HTTP GET to Azure Resource Manager. Nothing is created,
changed or deleted, and nothing is billed. Run from the repository root:

    .venv\\Scripts\\python labs\\lab05\\check_v4.py --out outputs/lab05/v4.json

Sources checked 2026-12-11:
https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#billing-quota-and-deployment-scopes
https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#request-more-quota
https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#managed-compute-control-plane-operations
Lab 0 found the 2026-11-01 API version and the GlobalManagedCompute offer value
(evidence/lab00/research.md).
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Callable
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
MANAGED_API = "2026-11-01"
CATALOG_API = "2025-06-01"
OFFERS = ("GlobalManagedCompute", "DataZoneManagedCompute")
WATCHED_MODELS = ("gpt-oss-120b", "gpt-oss-20b")


def redact(value: Any, secrets: list[str]) -> Any:
    """Remove subscription, tenant, account and project identifiers from a result."""
    text = json.dumps(value, default=str)
    for part in sorted({s for s in secrets if s}, key=len, reverse=True):
        text = text.replace(part, "<redacted>")
    text = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "<redacted-email>", text, flags=re.I)
    text = re.sub(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "<redacted-guid>", text, flags=re.I)
    return json.loads(text)


def all_pages(get: Callable[[str], dict], url: str) -> list[dict]:
    """Follow nextLink until it is absent; refuse a repeated page."""
    items, seen = [], set()
    while url:
        if url in seen:
            raise ValueError("ARM pagination repeated a page")
        seen.add(url)
        body = get(url)
        if not isinstance(body.get("value"), list):
            raise ValueError("ARM list response omitted its value list")
        items.extend(body["value"])
        url = body.get("nextLink")
    return items


def summarize_quota(usages: list[dict]) -> list[dict]:
    rows = []
    for item in usages:
        name = item.get("name") or {}
        rows.append({
            "name": name.get("value") if isinstance(name, dict) else name,
            "label": name.get("localizedValue") if isinstance(name, dict) else None,
            "used": item.get("currentValue"),
            "limit": item.get("limit"),
            "unit": item.get("unit"),
        })
    return sorted(rows, key=lambda r: str(r["name"]))


def summarize_capacity(items: list[dict]) -> list[dict]:
    rows = []
    for item in items:
        props = item.get("properties", item)
        rows.append({key: props.get(key) for key in
                     ("acceleratorType", "offerScope", "scopeId", "availableAccelerators")
                     if key in props} or {"raw_keys": sorted(props)})
    return sorted(rows, key=lambda r: (str(r.get("offerScope")), str(r.get("scopeId")), str(r.get("acceleratorType"))))


def summarize_deployments(items: list[dict]) -> list[dict]:
    rows = []
    for item in items:
        props, sku = item.get("properties", {}), item.get("sku", {})
        rows.append({"name": item.get("name"), "sku": sku.get("name"), "capacity": sku.get("capacity"),
                     "model": props.get("model"), "template": props.get("deploymentTemplate"),
                     "accelerator": props.get("acceleratorType"), "state": props.get("provisioningState")})
    return rows


def summarize_catalog(models: list[dict]) -> list[dict]:
    rows = []
    for item in models:
        model = item.get("model", item)
        if model.get("name") not in WATCHED_MODELS:
            continue
        rows.append({"name": model.get("name"), "version": model.get("version"), "format": model.get("format"),
                     "lifecycle": model.get("lifecycleStatus"),
                     "skus": sorted({s.get("name") for s in model.get("skus", []) if isinstance(s, dict)})})
    return sorted(rows, key=lambda r: (r["name"], str(r["version"])))


def verdict(quota: list[dict] | None) -> dict:
    """Name every accelerator and scope with free GPUs. Quota is counted in GPUs.

    None means the quota read failed: the answer is unknown, not "no quota".
    """
    if quota is None:
        return {"quota_exists": None, "free": [], "note": "quota read failed; see errors.quota"}
    free = [{"name": r["name"], "free_gpus": r["limit"] - r["used"]} for r in quota
            if isinstance(r["limit"], (int, float)) and isinstance(r["used"], (int, float)) and r["limit"] > r["used"]]
    return {"quota_exists": bool(free), "free": free}


def run(settings: Any, get: Callable[[str], dict]) -> dict:
    sub = f"https://management.azure.com/subscriptions/{settings.subscription_id}"
    account = "https://management.azure.com" + settings.account_resource_id
    loc = settings.location
    result: dict[str, Any] = {"checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
                              "region": loc, "mutations": 0, "paid_operations": 0, "errors": {}}

    def attempt(key: str, url: str, summarize: Callable[[list[dict]], list[dict]]) -> None:
        try:
            result[key] = summarize(all_pages(get, url))
        except Exception as error:  # a missing permission must not hide the other checks
            result["errors"][key] = f"{type(error).__name__}: {error}"[:400]

    attempt("quota", f"{sub}/providers/Microsoft.CognitiveServices/locations/{loc}/managedComputeUsages"
            f"?api-version={MANAGED_API}", summarize_quota)
    for offer in OFFERS:
        attempt(f"capacity_{offer}", f"{sub}/providers/Microsoft.CognitiveServices/managedComputeCapacities"
                f"?api-version={MANAGED_API}&offer={offer}&location={loc}", summarize_capacity)
    attempt("managed_deployments", f"{account}/managedComputeDeployments?api-version={MANAGED_API}",
            summarize_deployments)
    attempt("catalog", f"{account}/models?api-version={CATALOG_API}", summarize_catalog)
    result["verdict"] = verdict(result.get("quota"))
    return result


def arm_getter(settings: Any) -> Callable[[str], dict]:
    import httpx
    from azure.identity import AzureCliCredential

    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)
    client = httpx.Client(timeout=60, follow_redirects=False)

    def get(url: str) -> dict:
        if urlsplit(url).netloc != "management.azure.com":
            raise ValueError("Refusing a request outside Azure Resource Manager")
        token = credential.get_token("https://management.azure.com/.default").token
        response = client.get(url, headers={"Authorization": "Bearer " + token})
        if not response.is_success:
            body = response.json() if response.content else {}
            error = body.get("error", {}) if isinstance(body, dict) else {}
            raise RuntimeError(f"HTTP {response.status_code} {error.get('code', '')}: {error.get('message', '')}")
        return response.json()

    return get


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--env", type=Path, default=ROOT / ".env")
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/lab05/v4.json")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "harness"))
    from fsi_ft.config import Settings

    settings = Settings.load(args.env)
    result = run(settings, arm_getter(settings))
    secrets = [settings.subscription_id, settings.tenant_id, settings.resource_group, settings.account_name,
               settings.project_name, urlsplit(settings.project_endpoint).hostname or "",
               urlsplit(settings.openai_endpoint).hostname or ""]
    safe = redact(result, secrets)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(safe, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(safe, indent=2))


if __name__ == "__main__":
    main()
