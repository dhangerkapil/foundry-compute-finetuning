"""V2 HC-1 read-only checks: Managed Compute quota, catalog status, LoRA templates and prices.

Makes GET requests only (no mutations, no paid operations):

    quota      Managed Compute GPU usage and limits per accelerator and scope (SDK).
    catalog    the account's model list: lifecycle, deprecation dates, SKUs and
               fine-tuning capability for gpt-oss-120b, the MAI-Code models and the
               preview open-weight models.
    templates  the azure-huggingface registry: model assets and LoRA deployment
               templates for the four preview open-weight models.
    prices     the public Azure Retail Prices API for Managed Training and Managed
               Compute meters. No Cost Management or other billing API (O30).
    training_prices  every Foundry Models meter in East US 2 and Global that names a
               watched model or training (opt-in; not in the default set).

Sources checked 2026-12-14:
https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview
https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
import re
from urllib.parse import quote
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc1_spike import EVIDENCE, as_dict, client, credential, save, settings  # noqa: E402

REGISTRY = "azure-huggingface"
REGISTRY_API = "2026-05-01-preview"
WATCH = re.compile(r"gpt-oss|mai-|qwen|muse|glimmer", re.I)
# Registry asset names: gpt-oss-120b's is verified (T41). The others follow the same
# publisher--model pattern and are probed; a 404 is recorded, never assumed.
MODEL_ASSETS = ("openai--gpt-oss-120b", "qwen--qwen3-8-27b", "qwen--qwen3-6-35b-a3b", "meta--muse-glimmer-30b")
TEMPLATE_GUESSES = (
    "openai--gpt-oss-120b--lora-64k-nvidia-2xh100",
    "qwen--qwen3-8-27b--lora-256k-nvidia-2xh100",
    "qwen--qwen3-6-35b-a3b--lora-256k-nvidia-2xh100", "qwen--qwen3-6-35b-a3b--lora-256k-nvidia-h100",
    "qwen--qwen3-6-35b-a3b--lora-128k-nvidia-2xh100", "qwen--qwen3-6-35b-a3b--lora-64k-nvidia-2xh100",
    "meta--muse-glimmer-30b--lora-128k-nvidia-2xh100", "meta--muse-glimmer-30b--lora-64k-nvidia-2xh100",
    "meta--muse-glimmer-30b--lora-256k-nvidia-2xh100", "meta--muse-glimmer-30b--lora-128k-nvidia-h100",
)
PRICE_FILTERS = (
    "contains(productName, 'Managed Training')",
    "contains(meterName, 'Managed Training')",
    "productName eq 'Managed Compute'",
    "contains(productName, 'gpt-oss')",
    "contains(productName, 'Qwen')",
    "contains(productName, 'Muse')",
    "contains(productName, 'MAI')",
)


def stamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def quota(s) -> dict:
    c = client(s)
    usages = [as_dict(u) for u in c.managed_compute_usages_operation_group.list(s.location)]
    return {"checked_at": stamp(), "location": s.location, "count": len(usages), "usages": usages}


def catalog(s) -> dict:
    c = client(s)
    rows = []
    for m in c.accounts.list_models(s.resource_group, s.account_name):
        d = as_dict(m)
        model = d.get("model") or d
        name = model.get("name") or d.get("name") or ""
        if WATCH.search(name):
            rows.append(d)
    return {"checked_at": stamp(), "count": len(rows), "models": rows}


_TOKENS: dict[str, str] = {}


def registry_get(url: str, s) -> tuple[int, Any]:
    import httpx
    # One token for every read: each AzureCliCredential call starts the Azure CLI.
    token = _TOKENS.get("arm") or _TOKENS.setdefault(
        "arm", credential(s).get_token("https://management.azure.com/.default").token)
    r = httpx.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=60)
    try:
        return r.status_code, r.json()
    except ValueError:
        return r.status_code, r.text[:300]


def templates(s) -> dict:
    status, found = registry_get(f"https://{s.location}.api.azureml.ms/registrymanagement/v1.0/registries/"
                                 f"{REGISTRY}/discovery?api-version=v1.0", s)
    if status != 200:
        return {"checked_at": stamp(), "discovery_status": status, "discovery": found}
    root = (f"https://{found['primaryRegion']}.api.azureml.ms/genericasset/v2.0/subscriptions/"
            f"{found['subscriptionId']}/resourceGroups/{found['resourceGroup']}/providers/"
            f"Microsoft.MachineLearningServices/registries/{REGISTRY}")
    out: dict[str, Any] = {"checked_at": stamp(), "registry": REGISTRY, "api_version": REGISTRY_API,
                           "models": {}, "templates": {}, "template_list": None}
    for asset in MODEL_ASSETS:
        status, body = registry_get(f"{root}/models/{asset}/labels/latest?api-version={REGISTRY_API}", s)
        props = body.get("properties", body) if isinstance(body, dict) else {}
        out["models"][asset] = {"status": status, "version": (props or {}).get("version") or
                                (body.get("version") if isinstance(body, dict) else None),
                                "tags": (props or {}).get("tags"), "properties": (props or {}).get("properties"),
                                "body_keys": sorted(body) if isinstance(body, dict) else None}
    for name in TEMPLATE_GUESSES:
        status, body = registry_get(f"{root}/deploymenttemplates/{name}/labels/latest?api-version={REGISTRY_API}", s)
        props = body.get("properties", body) if isinstance(body, dict) and status == 200 else {}
        out["templates"][name] = {"status": status, **({k: props.get(k) for k in
                                  ("version", "lora", "acceleratorMaps", "modelMaps", "environmentVariables",
                                   "tags", "description") if k in props} if props else {})}
    # The list pages with continuationToken; keep the watched models' templates.
    listed, token, pages, status = [], None, 0, None
    while pages < 200:
        url = f"{root}/deploymenttemplates?api-version={REGISTRY_API}"
        if token:
            url += "&continuationToken=" + quote(token, safe="")
        status, body = registry_get(url, s)
        pages += 1
        if status != 200 or not isinstance(body, dict):
            break
        listed += [x.get("properties", x) for x in body.get("value", []) if isinstance(x, dict)]
        token = body.get("continuationToken")
        if not token:
            break
    watched = [{"name": p.get("name"), "version": p.get("version"), "displayName": p.get("displayName"),
                "lora": p.get("lora"), "acceleratorMaps": p.get("acceleratorMaps"),
                "max_sequence": (re.search(r"Max sequence length\*\*\s*\|\s*([^|]+)\|", p.get("description") or "")
                                 or [None, None])[1]}
               for p in listed if WATCH.search(p.get("name") or "")]
    out["template_list"] = {"status": status, "pages": pages, "count": len(listed), "watched": watched}
    return out


def prices() -> dict:
    import httpx
    out: dict[str, Any] = {"checked_at": stamp(), "api": "https://prices.azure.com/api/retail/prices",
                           "api_version": "2023-01-01-preview", "queries": {}}
    for f in PRICE_FILTERS:
        items, url, params = [], "https://prices.azure.com/api/retail/prices", {
            "api-version": "2023-01-01-preview", "$filter": f}
        try:
            for _ in range(10):
                r = httpx.get(url, params=params, timeout=60)
                r.raise_for_status()
                body = r.json()
                items += body.get("Items", [])
                url, params = body.get("NextPageLink"), None
                if not url:
                    break
            keep = ("productName", "skuName", "meterName", "armRegionName", "retailPrice", "unitOfMeasure",
                    "type", "effectiveStartDate", "serviceName", "meterId")
            out["queries"][f] = {"count": len(items), "items": [{k: i.get(k) for k in keep} for i in items
                                                                 if i.get("armRegionName") in ("eastus2", "Global", "")
                                                                 or not i.get("armRegionName")][:200],
                                 "regions_seen": sorted({i.get("armRegionName") or "" for i in items})[:40]}
        except Exception as exc:
            out["queries"][f] = {"error": f"{type(exc).__name__}: {str(exc)[:200]}"}
    return out


TRAINING_WATCH = re.compile(r"qwen|muse|glimmer|gpt[- ]oss|train|\bft\b|rft|sample|prefill|fine", re.I)


def training_prices() -> dict:
    """Every Foundry Models meter in East US 2 and Global, kept where it names a watched model or training.

    The first pass (prices) hit HTTP 429 on broad contains() filters, so this pages one
    narrow filter per region and honours Retry-After.
    """
    import httpx
    out: dict[str, Any] = {"checked_at": stamp(), "api": "https://prices.azure.com/api/retail/prices",
                           "api_version": "2023-01-01-preview", "regions": {}}
    keep = ("productName", "skuName", "meterName", "armRegionName", "retailPrice", "unitOfMeasure",
            "type", "effectiveStartDate", "serviceName", "meterId")
    for region in ("eastus2", "Global", ""):
        items, url = [], "https://prices.azure.com/api/retail/prices"
        params: dict | None = {"api-version": "2023-01-01-preview",
                               "$filter": f"serviceName eq 'Foundry Models' and armRegionName eq '{region}'"}
        error = None
        for _ in range(60):
            r = httpx.get(url, params=params, timeout=60)
            if r.status_code == 429:
                time.sleep(int(r.headers.get("Retry-After", "20") or 20))
                continue
            if r.status_code != 200:
                error = f"HTTP {r.status_code}: {r.text[:200]}"
                break
            body = r.json()
            items += body.get("Items", [])
            url, params = body.get("NextPageLink"), None
            if not url:
                break
        products = sorted({i.get("productName") or "" for i in items})
        watched = [{k: i.get(k) for k in keep} for i in items
                   if TRAINING_WATCH.search(" ".join(str(i.get(k) or "") for k in ("productName", "skuName",
                                                                                   "meterName")))]
        out["regions"][region or "(blank)"] = {"count": len(items), "error": error, "products": products,
                                               "watched": watched}
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("checks", nargs="*", default=["quota", "catalog", "templates", "prices"])
    args = parser.parse_args()
    s = settings()
    for check in args.checks:
        try:
            result = prices() if check == "prices" else training_prices() if check == "training_prices" else {
                "quota": quota, "catalog": catalog, "templates": templates}[check](s)
        except Exception as exc:
            result = {"checked_at": stamp(), "error": f"{type(exc).__name__}: {str(exc)[:400]}"}
        result.update(mutations=0, paid_operations=0)
        save(f"{check}.json", result, s)
        print(check, json.dumps(result, default=str)[:600])


if __name__ == "__main__":
    main()
