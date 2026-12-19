"""GET-only MAI access check in this project's mapped secondary environment.

Account names are supplied locally, never stored in public receipts. This probe
does not register features, copy models, deploy resources or invoke inference.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode

import httpx

from labs.lab04.probe_access import ARM, ARM_SCOPE, ensure_enabled, get_collection, summarize, summarize_features
from labs.lab00.run_cloud import save

ROOT = Path(__file__).resolve().parents[2]
TARGETS = ("MAI-Code-1.1-Flash", "MAI-Code-2-Flash")


def mapped_secondary(mapping):
    rows = [row for row in mapping.get("environments", []) if row.get("role") == "secondary"]
    if len(rows) != 1:
        raise ValueError("Project map must have one unambiguous secondary environment")
    row = rows[0]
    for key in ("tenant_id", "subscription_id", "azure_config_dir"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError("Secondary map lacks required connection information")
    return row


def compact_models(rows):
    if rows is None:
        return None
    output = []
    for row in rows:
        model = row.get("model", row)
        if model.get("name") not in TARGETS:
            continue
        # Explicit allowlist keeps resource IDs, owners and endpoints private.
        output.append({key: model.get(key) for key in (
            "name", "version", "format", "publisher", "lifecycleStatus",
            "deprecation", "capabilities", "finetuneCapabilities", "skus")})
    return output


def scrub(value, values):
    text = json.dumps(value, ensure_ascii=False)
    for token in sorted({v for v in values if isinstance(v, str) and v}, key=len, reverse=True):
        text = re.sub(re.escape(token), "[REDACTED]", text, flags=re.I)
    text = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "[REDACTED EMAIL]", text, flags=re.I)
    text = re.sub(r"[a-z0-9.-]+\.onmicrosoft\.com", "[REDACTED TENANT DOMAIN]", text, flags=re.I)
    return json.loads(text)


def probe(environment, *, account, location="eastus2", credential=None, transport=None):
    from azure.identity import AzureCliCredential

    if not re.fullmatch(r"[A-Za-z0-9_.-]+", account):
        raise ValueError("Account must be a single resource name")
    if not re.fullmatch(r"[a-z0-9]+", location):
        raise ValueError("Location must be a region identifier")
    os.environ["AZURE_CONFIG_DIR"] = environment["azure_config_dir"]
    credential = credential or AzureCliCredential(tenant_id=environment["tenant_id"], process_timeout=45)
    result = {"checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
              "environment": "mapped_secondary", "region": location,
              "azure_methods": ["GET"], "azure_mutations": 0, "paid_operations": 0,
              "checks": {}, "account_catalog": None, "regional_catalog": None}
    redactions = [account, *(environment.get(key) for key in (
        "tenant_id", "subscription_id", "azure_config_dir", "account", "domain",
        "name", "subscription_name", "env_id"))]
    try:
        token = credential.get_token(ARM_SCOPE, tenant_id=environment["tenant_id"]).token
    except Exception as exc:
        result.update(ok=False, authentication_error=type(exc).__name__,
                      summary={model: {"visible": None, "deployable": "UNVERIFIED"} for model in TARGETS})
        return scrub(result, redactions)
    prefix = f"{ARM}/subscriptions/{environment['subscription_id']}"
    provider = prefix + "/providers/Microsoft.CognitiveServices/locations/" + location
    routes = {
        "regional_models": provider + "/models?api-version=2025-06-01",
        "quota": provider + "/usages?api-version=2025-06-01",
        "features": prefix + "/providers/Microsoft.Features/providers/Microsoft.CognitiveServices/features?api-version=2021-07-01",
        "account_discovery": prefix + "/resources?" + urlencode({"api-version": "2021-04-01", "$filter": "name eq '" + account + "'"}),
    }
    collections = {}
    with httpx.Client(timeout=45, follow_redirects=False, transport=transport) as client:
        for kind, url in routes.items():
            rows, check = get_collection(client, url, token)
            collections[kind] = rows
            result["checks"][kind] = check
        matches = [row for row in (collections["account_discovery"] or [])
                   if row.get("name", "").casefold() == account.casefold()
                   and row.get("type", "").casefold() == "microsoft.cognitiveservices/accounts"]
        result["account_discovery"] = {"matching_accounts": len(matches), "catalog_checked": False}
        account_models = None
        if len(matches) == 1:
            account_id = matches[0].get("id", "")
            expected = f"/subscriptions/{environment['subscription_id']}/resourceGroups/"
            if (not account_id.lower().startswith(expected.lower()) or
                    not account_id.lower().endswith("/providers/microsoft.cognitiveservices/accounts/" + account.lower())):
                raise ValueError("Account discovery left the selected subscription/account")
            redactions.extend([account_id, account_id.split("/")[4]])
            account_models, check = get_collection(client, ARM + account_id + "/models?api-version=2025-06-01", token)
            result["checks"]["account_models"] = check
            result["account_discovery"]["catalog_checked"] = True
        else:
            result["checks"]["account_models"] = {"method": "GET", "complete": False,
                "not_attempted": "Exact secondary account discovery was unavailable or ambiguous"}
    result["regional_catalog"] = compact_models(collections["regional_models"])
    result["account_catalog"] = compact_models(account_models)
    result["mai_feature_registrations"] = summarize_features(collections["features"])
    result["mai_quotas"] = None if collections["quota"] is None else [
        {key: row.get(key) for key in ("name", "unit", "currentValue", "limit")}
        for row in collections["quota"] if "mai" in str(row.get("name", {})).lower()]
    result["summary"] = {model: {
        "account": summarize(account_models, collections["quota"], None, model_id=model),
        "regional": summarize(collections["regional_models"], collections["quota"], None, model_id=model),
    } for model in TARGETS}
    result["ok"] = all(value.get("complete") for value in result["checks"].values())
    result["interpretation"] = (
        "Read-only inventory. Catalog visibility, quota and generic feature registrations do not establish deployment admission. "
        "The primary environment's fine-tuned artifact was not copied or tested here. No second training run was submitted.")
    return scrub(result, redactions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--account", required=True, help="Secondary account named by this project's environment instructions")
    parser.add_argument("--location", default="eastus2")
    parser.add_argument("--out", type=Path, default=ROOT / "evidence/lab04/t75/secondary-access.json")
    args = parser.parse_args()
    ensure_enabled()
    mapping = json.loads((ROOT / ".agents/coord/environment.json").read_text(encoding="utf-8"))
    result = probe(mapped_secondary(mapping), account=args.account, location=args.location)
    save(args.out, result)
    print(json.dumps({"ok": result["ok"], "receipt": str(args.out.relative_to(ROOT)),
                      "summary": result["summary"]}, indent=2))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
