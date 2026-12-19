"""Bounded GET-only HC4 R1 target/proposer/template preflight.

No resource mutation, inference, billing API or CLI environment mutation.
Only fresh ignored output directories are accepted. The parent owns execution.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import quote, urlparse

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "harness"))
from labs.hc4 import r0, references, template_identity
from fsi_ft import managed

TARGET = "fsi-hc4-r1-90c"
PROPOSER = "fsi-hc4-proposer-90c"
MODEL = "gpt-5.4"
PROPOSER_SETTINGS = {"reasoning_effort": "low", "max_completion_tokens": 4096}
MAX_SECONDS = 420
MAX_PAGES = 30
SKU_FIELDS = {"name", "tier", "size", "family", "capacity"}


def identity_hash(value):
    return hashlib.sha256(value.casefold().encode()).hexdigest()


def safe_deployment(resource, account_id):
    props = resource.get("properties") or {}
    model = props.get("model") or {}
    name = resource.get("name")
    resource_id = resource.get("id")
    if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", name)
            or not isinstance(resource_id, str)
            or resource_id.casefold() != (account_id + "/deployments/" + name).casefold()):
        raise ValueError("Deployment inventory returned an unexpected identity")
    sku = resource.get("sku") or {}
    return {"deployment": name, "model_name": model.get("name"),
            "model_version": model.get("version"), "model_format": model.get("format"),
            "provisioning_state": props.get("provisioningState"),
            "sku": {key: value for key, value in sku.items() if key in SKU_FIELDS},
            "resource_id_sha256": identity_hash(resource_id)}


def safe_offer(resource):
    model = resource.get("model") or resource
    sku_rows = []
    for sku in model.get("skus") or resource.get("skus") or []:
        capacity = sku.get("capacity") or {}
        sku_rows.append({"name": sku.get("name"), "scope": sku.get("scope"),
            "capacity": {k: v for k, v in capacity.items()
                         if k in {"minimum", "maximum", "step", "default"}}})
    return {"model_name": model.get("name"), "model_version": model.get("version"),
            "model_format": model.get("format"), "is_default_version": model.get("isDefaultVersion"),
            "lifecycle_status": model.get("lifecycleStatus"), "skus": sku_rows,
            "raw_model_sha256": r0.canonical_hash(resource)}


def run(out: Path, *, target: str = TARGET, proposer: str = PROPOSER):
    if not r0.enabled():
        raise RuntimeError("AgentBus is disabled")
    if not os.environ.get("AZURE_CONFIG_DIR"):
        raise RuntimeError("Mapped owner Azure CLI environment was not inherited")
    if (not managed.NAME_RE.fullmatch(target) or not managed.NAME_RE.fullmatch(proposer)
            or target == proposer):
        raise ValueError("Distinct workshop target and proposer names are required")
    out = out.resolve()
    if not out.is_relative_to(ROOT / "outputs") or out.exists():
        raise ValueError("Choose a fresh directory inside repository outputs")
    out.mkdir(parents=True)
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    import httpx
    settings = Settings.load(ROOT / ".env")
    started = datetime.now(UTC)
    deadline = started + timedelta(seconds=MAX_SECONDS)
    account = settings.account_resource_id.rstrip("/")
    base = "https://management.azure.com" + account
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=90)
    token = credential.get_token("https://management.azure.com/.default").token
    sequence = 0
    raw_paths = []

    with httpx.Client(transport=httpx.HTTPTransport(retries=0), follow_redirects=False) as http:
        def get(url, *, registry=False):
            nonlocal sequence
            remaining = (deadline - datetime.now(UTC)).total_seconds()
            if remaining <= 0:
                raise TimeoutError("R1 preflight admission deadline expired")
            parsed = urlparse(url)
            if (parsed.scheme != "https" or parsed.username or parsed.password or parsed.fragment
                    or (not registry and (parsed.netloc != "management.azure.com"
                        or not parsed.path.casefold().startswith(account.casefold() + "/")))
                    or (registry and not parsed.netloc.endswith(".api.azureml.ms"))):
                raise ValueError("GET URL left the approved account or registry")
            sequence += 1
            response = http.get(url, headers={"Authorization": "Bearer " + token},
                                timeout=min(60, remaining))
            try:
                body = response.json()
            except ValueError:
                body = {"non_json_response": True}
            raw_path = out / f"get-{sequence:03d}-raw.json"
            # No tokens, request headers, account URL or discovery URL are retained.
            r0.freeze(raw_path, {"at": r0.stamp(), "status": response.status_code, "body": body})
            raw_paths.append({"path": raw_path.relative_to(ROOT).as_posix(), "sha256": r0.sha(raw_path)})
            return response.status_code, body

        def pages(path):
            url = base + path + "?api-version=" + quote(settings.arm_api_version, safe="")
            rows, seen = [], set()
            for _ in range(MAX_PAGES):
                if url in seen:
                    raise ValueError("Repeated catalog or deployment pagination URL")
                seen.add(url)
                status, body = get(url)
                if status != 200 or not isinstance(body, dict) or not isinstance(body.get("value"), list):
                    raise RuntimeError(f"Inventory GET failed with HTTP {status}")
                rows.extend(body["value"])
                url = body.get("nextLink")
                if not url:
                    return rows
                if not isinstance(url, str):
                    raise ValueError("Invalid pagination URL")
            raise ValueError("Catalog/deployment pagination exceeded the bounded page cap")

        deployments = pages("/deployments")
        catalog = pages("/models")
        deployment_observations = [safe_deployment(row, account) for row in deployments]
        offers = [safe_offer(row) for row in catalog if (row.get("model") or row).get("name") == MODEL]
        absence = {}
        for name, kind, api in ((target, "managedComputeDeployments", managed.SDK_API_VERSION),
                                (proposer, "deployments", settings.arm_api_version)):
            status, body = get(base + "/" + kind + "/" + name + "?api-version=" + quote(api, safe=""))
            absence[name] = {"resource_kind": kind, "http_status": status,
                "confirmed_absent": status == 404,
                "resource_id_sha256": identity_hash(account + "/" + kind + "/" + name),
                "checked_at": r0.stamp()}
        r0.freeze(out / "unique-name-checks.json", absence)
        if not all(row["confirmed_absent"] for row in absence.values()):
            raise ValueError("Proposed unique target or owned proposer is not confirmed absent")
        try:
            observation = template_identity.resolve_label(
                lambda url: get(url, registry=True), location=settings.location,
                template_uri=r0.TEMPLATE, expected_version=r0.EXPECTED_TEMPLATE_VERSION)
            r0.validate_template_observation(observation)
        except template_identity.TemplateIdentityError as error:
            r0.freeze(out / "template-observation.json", error.receipt)
            raise
        r0.freeze(out / "template-observation.json", observation)

    existing = []
    for row in deployments:
        props = row.get("properties") or {}
        model = props.get("model") or {}
        sku = row.get("sku") or {}
        if (model.get("name") != MODEL or model.get("format") != "OpenAI"
                or props.get("provisioningState") != "Succeeded"
                or sku.get("name") != "GlobalStandard"
                or set(sku) - SKU_FIELDS or type(sku.get("capacity")) is not int or sku["capacity"] <= 0):
            continue
        configured = replace(settings, frontier_deployment=row["name"])
        identity = references.identity_from_resource(row, configured)
        existing.append({"mode": "existing", "deployment": row["name"], "model": MODEL,
            "version": model["version"], "sku": sku, "settings": PROPOSER_SETTINGS,
            "observation": identity})
    value = {"schema_version": 1, "task": "T90", "stage": "R1-read-only-preflight",
        "status": "verified_observations", "started_at": started.isoformat(),
        "finished_at": r0.stamp(), "admission_deadline": deadline.isoformat(),
        "account_sha256": hashlib.sha256(account.encode()).hexdigest(), "location": settings.location,
        "arm_api_version": settings.arm_api_version, "target_api_version": managed.SDK_API_VERSION,
        "method": "GET", "get_operations": sequence, "sdk_retries": 0, "http_retries": 0,
        "resource_mutations": False, "inference_calls": 0,
        "deployment_count": len(deployments), "catalog_count": len(catalog),
        "deployments": deployment_observations,
        "matching_gpt54_deployments": [d for d in deployment_observations if d["model_name"] == MODEL],
        "gpt54_catalog_offers": offers, "existing_proposer_specs": existing,
        "unique_name_checks": absence,
        "template_observation_path": (out / "template-observation.json").relative_to(ROOT).as_posix(),
        "template_observation_sha256": r0.sha(out / "template-observation.json"),
        "template_resolved_version": observation["resolved_version"],
        "template_properties_sha256": observation["properties_sha256"],
        "raw_receipts": raw_paths, "script_sha256": r0.sha(Path(__file__)),
        "limitations": ["Absence and readiness are dated GET observations, not a lease or create authorization",
            "Catalog offers do not demonstrate quota or available regional capacity",
            template_identity.LIMITATION]}
    value["receipt_sha256"] = r0.canonical_hash(value)
    r0.freeze(out / "summary.json", value)
    return value


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--target", default=TARGET)
    parser.add_argument("--proposer", default=PROPOSER)
    args = parser.parse_args()
    result = run(args.out, target=args.target, proposer=args.proposer)
    print(json.dumps({k: result[k] for k in ("status", "deployment_count", "get_operations",
        "matching_gpt54_deployments", "gpt54_catalog_offers", "template_resolved_version",
        "template_properties_sha256", "resource_mutations", "inference_calls")}, indent=2))
