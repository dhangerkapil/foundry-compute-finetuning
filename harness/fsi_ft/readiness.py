"""Read-only readiness checks with reports that omit environment identifiers."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import httpx

from .config import Settings, get_credential

ARM_SCOPE = "https://management.azure.com/.default"


def check_environment(settings: Settings, *, model: str = "gpt-oss-20b",
                      credential: Any = None, transport: Any = None) -> dict:
    """Check auth, project, deployment inventory, regional models and quota.

    Catalog/quota reads are prerequisites, not a guarantee that a later training
    submission will be accepted. No keys, tokens, tenant IDs or account names are
    included in the returned report.
    """
    checks: list[dict] = []
    report: dict = {"checked_at": datetime.now(timezone.utc).isoformat(),
                    "api_version": settings.arm_api_version, "model": model,
                    "checks": checks}
    credential = credential or get_credential(settings)
    try:
        token = credential.get_token(ARM_SCOPE, tenant_id=settings.tenant_id).token
        checks.append({"check": "authentication", "ok": True})
    except Exception as exc:
        checks.append({"check": "authentication", "ok": False, "error": type(exc).__name__})
        report["ok"] = False
        return report

    def get(path: str, *, paged: bool = False) -> Any:
        url = f"https://management.azure.com{path}?api-version={settings.arm_api_version}"
        values = []
        with httpx.Client(timeout=45, transport=transport,
                          headers={"Authorization": f"Bearer {token}"}) as client:
            while url:
                response = client.get(url)
                response.raise_for_status()
                body = response.json()
                if not paged:
                    return body
                values.extend(body.get("value", []))
                url = body.get("nextLink")
                if url:
                    parsed = urlparse(url)
                    if (parsed.scheme != "https" or parsed.hostname != "management.azure.com"
                            or parsed.username is not None or parsed.password is not None
                            or not parsed.path.startswith(f"/subscriptions/{settings.subscription_id}/")):
                        raise ValueError("Unexpected ARM pagination target")
            return values

    def attempt(name: str, fn: Any) -> Any:
        try:
            result = fn()
            checks.append({"check": name, "ok": True})
            return result
        except httpx.HTTPStatusError as exc:
            checks.append({"check": name, "ok": False,
                           "error": f"HTTP {exc.response.status_code}"})
        except Exception as exc:
            checks.append({"check": name, "ok": False, "error": type(exc).__name__})
        return None

    project = attempt("project", lambda: get(settings.account_resource_id + f"/projects/{settings.project_name}"))
    if project is not None:
        endpoints = project.get("properties", {}).get("endpoints", {})
        endpoint_matches = any(isinstance(value, str) and value.rstrip("/") == settings.project_endpoint.rstrip("/")
                               for value in endpoints.values())
        checks.append({"check": "configured_project_endpoint", "ok": endpoint_matches})
    deployments = attempt("deployments", lambda: get(settings.account_resource_id + "/deployments", paged=True))
    if deployments is not None:
        report["deployments"] = [{"name": d["name"], "model": {k: v for k, v in d.get("properties", {}).get("model", {}).items()
                                                                 if k in {"name", "version", "format"}},
                                   "state": d.get("properties", {}).get("provisioningState")}
                                  for d in deployments]
        if settings.frontier_deployment:
            exists = any(d["name"] == settings.frontier_deployment and
                         d.get("properties", {}).get("provisioningState") == "Succeeded"
                         for d in deployments)
            checks.append({"check": "configured_frontier_deployment", "ok": exists})
    models = attempt("model_catalog", lambda: get(settings.account_resource_id + "/models", paged=True))
    if models is not None:
        matches = [m for m in models if m.get("model", m).get("name", "").lower() == model.lower()]
        checks.append({"check": "base_model_in_catalog", "ok": bool(matches)})
        report["base_model_versions"] = [m.get("model", m).get("version") for m in matches]
    usages = attempt("quota_inventory", lambda: get(
        f"/subscriptions/{settings.subscription_id}/providers/Microsoft.CognitiveServices/locations/{settings.location}/usages",
        paged=True))
    if usages is not None:
        relevant = [u for u in usages if model.lower() in str(u.get("name", {})).lower()]
        report["model_quota"] = [{"name": u.get("name", {}).get("value"),
                                  "used": u.get("currentValue"), "limit": u.get("limit"),
                                  "unit": u.get("unit")} for u in relevant]
        report["quota_note"] = ("Inventory checked. Training admission and capacity remain UNVERIFIED until submission."
                                if relevant else "No matching model quota entry. Ask the facilitator to check training quota before submitting.")
    report["ok"] = all(c["ok"] for c in checks)
    report["training_submission_verified"] = False
    return report
