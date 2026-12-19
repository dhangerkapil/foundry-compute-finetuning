"""Read-only MAI-Code-2-Flash access monitor. Azure requests are GET only.

Visibility, advertised SKUs and quota do not prove deployment admission. An
existing Succeeded deployment is reported separately; no inference is invoked.
MAI feature registrations are also read so an access-related registration
change is visible even if the catalog and quota are unchanged. A generic
feature name never proves model access. The optional BuildCoordinator notice is a
local coordination message, not a cloud write.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlparse

import httpx

from labs.lab04.model_config import explicit_techniques, model_rows
from labs.lab00.run_cloud import coordination_present

ROOT = Path(__file__).resolve().parents[2]
TARGET_MODEL = "MAI-Code-2-Flash"
ARM = "https://management.azure.com"
ARM_SCOPE = ARM + "/.default"
LOCAL = ROOT / "outputs/lab04/mai-code-2-access"


def agentbus_command() -> str:
    candidate = Path(os.environ.get("LOCALAPPDATA", "")) / "BuildCoordinator/bin/coordinator.cmd"
    command = str(candidate) if candidate.exists() else shutil.which("coordinator")
    if not command:
        raise RuntimeError("BuildCoordinator CLI is required for the scheduled probe")
    return command


def ensure_enabled() -> str | None:
    if not coordination_present(ROOT):
        return "not_applicable"
    result = subprocess.run([agentbus_command(), "is-enabled", str(ROOT)],
                            capture_output=True, text=True, timeout=15)
    if result.returncode == 1:
        raise SystemExit("BuildCoordinator is disabled; probe skipped")
    if result.returncode != 0:
        raise RuntimeError("BuildCoordinator enabled state is unknown; probe skipped")


def verify_primary_environment(settings) -> None:
    """Do not silently probe the fallback environment under a test-subscription label."""
    mapping = ROOT / ".agents/coord/environment.json"
    if not mapping.exists():
        raise ValueError("Project environment map is required for the test-subscription monitor")
    value = json.loads(mapping.read_text(encoding="utf-8"))
    primaries = [row for row in value.get("environments", []) if row.get("role") == "primary"]
    if len(primaries) != 1:
        raise ValueError("Project map must identify one primary environment")
    primary = primaries[0]
    if (settings.subscription_id != primary.get("subscription_id")
            or settings.tenant_id != primary.get("tenant_id")):
        raise ValueError("Configured environment is not this project's mapped primary")
    configured = os.path.normcase(os.path.normpath(settings.azure_config_dir))
    mapped = os.path.normcase(os.path.normpath(primary.get("azure_config_dir", "")))
    if configured != mapped:
        raise ValueError("Configured Azure CLI profile differs from the mapped primary")


def _error_code(body) -> str | None:
    code = (body.get("error", {}) if isinstance(body, dict) else {}).get("code")
    return code if isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", code) else None


def get_collection(client, url: str, token: str) -> tuple[list[dict] | None, dict]:
    """Follow only the exact collection's pagination, never another resource."""
    first = urlparse(url)
    expected_path = first.path
    record = {"method": "GET", "pages": [], "complete": False}
    values = []
    seen = set()
    try:
        while url:
            parsed = urlparse(url)
            if (parsed.scheme != "https" or parsed.netloc != "management.azure.com"
                    or parsed.path != expected_path or parsed.fragment):
                raise ValueError("Pagination left the exact ARM collection")
            if url in seen or len(seen) >= 100:
                raise ValueError("Invalid or excessive catalog pagination")
            seen.add(url)
            response = client.get(url, headers={"Authorization": "Bearer " + token})
            page = {"status_code": response.status_code,
                    "response_sha256": hashlib.sha256(response.content).hexdigest()}
            record["pages"].append(page)
            try:
                body = response.json()
            except ValueError:
                body = None
            if not response.is_success:
                page["error_code"] = _error_code(body)
                return None, record
            if not isinstance(body, dict) or not isinstance(body.get("value"), list):
                raise ValueError("ARM collection response has no value list")
            if not all(isinstance(row, dict) for row in body["value"]):
                raise ValueError("ARM collection contains non-object rows")
            values.extend(body["value"])
            url = body.get("nextLink")
            if url is not None and not isinstance(url, str):
                raise ValueError("Invalid ARM nextLink")
        record["complete"] = True
        record["row_count"] = len(values)
        return values, record
    except Exception as exc:
        # Exception messages may contain URLs/headers. Save only the class.
        record["error_type"] = type(exc).__name__
        return None, record


def summarize(models, usages, deployments, *, model_id=TARGET_MODEL) -> dict:
    matching = None if models is None else [row for row in model_rows(models) if row.get("name") == model_id]
    quotas = None if usages is None else [row for row in usages
              if model_id.lower() in str(row.get("name", {}).get("value", "")).lower()]
    quota_by_name = {row.get("name", {}).get("value"): row for row in (quotas or [])}
    versions = []
    for row in matching or []:
        skus = []
        for sku in row.get("skus", []):
            usage_name = sku.get("usageName", "")
            quota = quota_by_name.get(usage_name)
            available = None
            if quota and isinstance(quota.get("limit"), (int, float)) and isinstance(quota.get("currentValue"), (int, float)):
                available = max(0, quota["limit"] - quota["currentValue"])
            # A finetune quota SKU must not become evidence for base serving.
            target = "tuned" if "finetune" in usage_name.lower() else "base_or_unspecified"
            skus.append({"name": sku.get("name"), "usage_name": usage_name,
                         "target": target, "quota_available_units": available,
                         "quota_unit": quota.get("unit") if quota else None})
        versions.append({"version": row.get("version"), "format": row.get("format"),
                         "lifecycle_status": row.get("lifecycleStatus"),
                         "deprecation": row.get("deprecation", {}), "skus": skus,
                         "explicit_techniques": explicit_techniques(row),
                         "training_tiers": [name for name, key in (
                             ("Developer", "devTierFineTune"), ("Global", "globalFineTune"),
                             ("Standard", "fineTune"), ("DataZone", "dataZoneFineTune"))
                             if any(str(row.get(bag, {}).get(key, "")).lower() == "true"
                                    for bag in ("capabilities", "finetuneCapabilities"))]})
    existing = []
    for row in deployments or []:
        properties = row.get("properties", {})
        model = properties.get("model", {})
        if model.get("name") == model_id:
            existing.append({"name": row.get("name"), "version": model.get("version"),
                             "sku": row.get("sku", {}).get("name"),
                             "state": properties.get("provisioningState")})
    observed = any(row["state"] == "Succeeded" for row in existing)
    return {
        "visible": None if matching is None else bool(matching), "versions": versions,
        "catalog_base_or_unspecified_sku_advertised": any(
            sku["target"] == "base_or_unspecified" for v in versions for sku in v["skus"]),
        "catalog_tuned_sku_advertised": any(sku["target"] == "tuned" for v in versions for sku in v["skus"]),
        "existing_base_deployment_observed": None if deployments is None else observed,
        "existing_base_deployments": existing,
        "deployable": "observed_existing_deployment" if observed else "UNVERIFIED",
        "inference_verified": False,
        "interpretation": ("An existing deployment is Succeeded; this probe sent no inference request."
                           if observed else "Deployment admission is UNVERIFIED. Catalog flags and quota do not prove access."),
    }


def summarize_features(rows) -> list[dict] | None:
    if rows is None:
        return None
    selected = [{"name": row.get("name"), "state": row.get("properties", {}).get("state")}
                for row in rows if str(row.get("name", "")).rsplit("/", 1)[-1].lower().startswith("mai")]
    return sorted(selected, key=lambda row: str(row["name"]))


def run(settings, *, credential=None, transport=None) -> dict:
    from azure.identity import AzureCliCredential
    from labs.lab00.run_cloud import safe

    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = credential or AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=30)
    result = {"checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
              "environment": "mapped_primary", "region": settings.location, "model": TARGET_MODEL,
              "azure_methods": ["GET"], "azure_mutations": 0, "paid_operations": 0, "checks": {}}
    try:
        token = credential.get_token(ARM_SCOPE, tenant_id=settings.tenant_id).token
    except Exception as exc:
        result.update(ok=False, summary=summarize(None, None, None), mai_feature_registrations=None,
                      authentication_error=type(exc).__name__)
        return result
    base = ARM + settings.account_resource_id
    routes = {
        "models": base + "/models",
        "quota": (ARM + f"/subscriptions/{settings.subscription_id}/providers/Microsoft.CognitiveServices"
                  f"/locations/{settings.location}/usages"),
        "deployments": base + "/deployments",
        "features": (ARM + f"/subscriptions/{settings.subscription_id}/providers/Microsoft.Features"
                     "/providers/Microsoft.CognitiveServices/features"),
    }
    collections = {}
    with httpx.Client(timeout=45, follow_redirects=False, transport=transport) as client:
        for key, route in routes.items():
            version = "2021-07-01" if key == "features" else settings.arm_api_version
            rows, record = get_collection(client, route + "?api-version=" + version, token)
            collections[key] = rows
            result["checks"][key] = record
    result["summary"] = summarize(collections["models"], collections["quota"], collections["deployments"])
    result["mai_feature_registrations"] = summarize_features(collections["features"])
    result["feature_interpretation"] = ("Read-only registration states. A changed generic MAI flag is a signal "
                                        "to investigate, not proof of MAI-Code-2-Flash deployment access.")
    result["ok"] = all(check["complete"] for check in result["checks"].values())
    return safe(result, settings)


def signal(result: dict) -> dict:
    summary = result["summary"]
    return {"visible": summary["visible"],
            "base_sku": summary["catalog_base_or_unspecified_sku_advertised"],
            "tuned_sku": summary["catalog_tuned_sku_advertised"],
            "deployed": summary["existing_base_deployment_observed"],
            "versions": sorted(str(v["version"]) for v in summary["versions"]),
            "techniques": sorted({t for v in summary["versions"] for t in v["explicit_techniques"]})}


def should_notify(result: dict, previous: dict) -> bool:
    current = signal(result)
    if not result["ok"]:
        return False
    features = result.get("mai_feature_registrations")
    if features is not None:
        if ("last_observed_features" in previous and
                features != previous["last_observed_features"]):
            return True
        if ("last_observed_features" not in previous and
                any(row["state"] == "Registered" for row in features)):
            return True
    return bool(current["visible"] and current != previous.get("last_announced_signal"))


def post_notice(result: dict) -> str | None:
    if not coordination_present(ROOT):
        return "not_applicable"
    summary = result["summary"]
    # Fixed wording and integer counts avoid passing server text through a .cmd.
    registered = sum(row["state"] == "Registered" for row in (result.get("mai_feature_registrations") or []))
    text = ("T75 MAI access probe changed: catalog evidence or MAI feature registration changed. "
            + ("MAI-Code-2-Flash is visible in the primary catalog. " if summary["visible"] else
               "MAI-Code-2-Flash is not visible in the primary catalog. ")
            + f"{len(summary['versions'])} model version(s); {registered} MAI feature(s) Registered. "
            + ("An existing Succeeded base deployment was observed. "
               if summary["existing_base_deployment_observed"] else
               "Deployment admission is still UNVERIFIED; catalog and quota are not proof. ")
            + "Generic feature registrations do not prove model access. No cloud changes or inference calls were made. "
            + "Receipt: outputs/lab04/mai-code-2-access/latest.json")
    response = subprocess.run([agentbus_command(), "tool", "post_notice", "--as", "agent_b",
                               "--arg", "task_id=T75", "--arg", "text=" + text],
                              capture_output=True, text=True, timeout=30)
    if response.returncode:
        raise RuntimeError("BuildCoordinator notice failed; next probe will retry")
    # A tool error can be returned as JSON with a successful process exit.
    body = json.loads(response.stdout)
    if isinstance(body, dict) and (body.get("error") or body.get("isError") or body.get("ok") is False):
        raise RuntimeError("BuildCoordinator rejected notice; next probe will retry")


def main(argv=None) -> int:
    from fsi_ft.config import Settings
    from labs.lab00.run_cloud import save

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=LOCAL / "latest.json")
    parser.add_argument("--state", type=Path, default=LOCAL / "notice-state.json")
    parser.add_argument("--notify", action="store_true",
                        help="Post a notice when positive catalog evidence or a MAI registration changes")
    args = parser.parse_args(argv)
    ensure_enabled()  # Always the first external action, before auth or Azure reads.
    settings = Settings.load(ROOT / ".env")
    verify_primary_environment(settings)
    result = run(settings)
    save(args.out, result, settings)
    previous = json.loads(args.state.read_text(encoding="utf-8")) if args.state.exists() else {}
    notice = "not_requested"
    if args.notify:
        notice = "unchanged_or_unavailable"
        if should_notify(result, previous):
            outcome = post_notice(result)
            if outcome == "not_applicable":
                notice = outcome
            else:
                previous["last_announced_signal"] = signal(result)
                notice = "posted"
        elif result["ok"] and result["summary"]["visible"] is False:
            # A later return of the model is worth another notice.
            previous["last_announced_signal"] = None
        if result["ok"]:
            previous["last_observed_features"] = result.get("mai_feature_registrations")
        previous.update(last_checked_at=result["checked_at"], last_check_ok=result["ok"], notice=notice)
        save(args.state, previous)
    print(json.dumps({**result, "notice": notice}, indent=2))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
