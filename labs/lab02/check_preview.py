"""Read-only preview capability checks. No uploads, training or deployments.

The session-list request follows azure-ai-finetuningsessions 1.0.0b3.
Listing authorization does not prove training admission or usable quota.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def summarize_models(body):
    rows = body.get("value", body.get("data", [])) if isinstance(body, dict) else body
    selected = []
    for row in rows:
        if isinstance(row, str):
            row = {"id": row}
        model = row.get("model", row)
        if isinstance(model, str):
            model = {**row, "name": model}
        name = model.get("name", model.get("id", ""))
        if "gpt-oss-120b" not in name.lower():
            continue
        selected.append({k: model[k] for k in (
            "id", "name", "version", "format", "lifecycleStatus", "capabilities",
            "fine_tune", "max_context_length", "skus") if k in model})
    return selected


def run(settings):
    import httpx
    from azure.identity import AzureCliCredential
    from labs.lab00.run_cloud import safe

    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=45)
    project = settings.project_endpoint.rstrip("/")
    account = settings.openai_endpoint.rstrip("/").removesuffix("/openai/v1")
    checks = [
        ("arm_models", "https://management.azure.com" + settings.account_resource_id
         + "/models?api-version=2025-06-01", "https://management.azure.com/.default", {}),
        ("project_models", project + "/openai/v1/models", "https://ai.azure.com/.default", {}),
        ("account_models", account + "/openai/v1/models", "https://cognitiveservices.azure.com/.default", {}),
        ("programmed_sessions", project + "/fine_tuning_sessions?api-version=v1&limit=1&offset=0",
         "https://ai.azure.com/.default", {"Foundry-Features": "FineTuningSessions=V1Preview"}),
    ]
    result = {"checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
              "region": settings.location, "method": "GET", "mutations": 0,
              "paid_operations": 0, "checks": {},
              "limitations": ["Catalog flags and successful list requests do not prove job admission.",
                              "No RFT or Programmed Training job was submitted by this probe."]}
    with httpx.Client(timeout=45, follow_redirects=False) as client:
        for name, url, scope, feature in checks:
            record = {"method": "GET", "route": url.split(".com", 1)[-1] if name == "arm_models"
                      else url.removeprefix(project).removeprefix(account),
                      "scope": scope, "feature_headers": feature}
            try:
                token = credential.get_token(scope).token
                response = client.get(url, headers={"Authorization": "Bearer " + token, **feature})
                record["status_code"] = response.status_code
                record["response_sha256"] = hashlib.sha256(response.content).hexdigest()
                try:
                    body = response.json()
                except ValueError:
                    body = {"non_json_body": response.text[:1200]}
                if response.is_success:
                    if name.endswith("models"):
                        record["models"] = summarize_models(body)
                        record["next_page_present"] = bool(body.get("nextLink") or body.get("has_more"))
                    else:
                        record["response_keys"] = sorted(body)
                        rows = body.get("data", body.get("value", []))
                        record["returned_session_count"] = len(rows) if isinstance(rows, list) else None
                        record["interpretation"] = "Session listing authorized; training admission unverified."
                else:
                    record["error"] = body
            except Exception as exc:
                record["error"] = {"type": type(exc).__name__, "message": str(exc)[:1500]}
            result["checks"][name] = safe(record, settings)
    return result


def main():
    from fsi_ft.config import Settings
    from labs.lab00.run_cloud import enabled, save

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/preview/capabilities.json")
    args = parser.parse_args()
    enabled()
    settings = Settings.load(ROOT / ".env")
    result = run(settings)
    save(args.out, result, settings)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
