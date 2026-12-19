"""Read-only check: can this project serve a gpt-oss-120b LoRA adapter on Managed Compute?

An adapter deployment needs a registered LoRA adapter from Foundry fine-tuning and a
target deployment that uses a LoRA-enabled template. This makes GET requests only:

1. fine-tuning jobs on the project and account routes (did a job finish with a model?);
2. models registered in the project (is a LoRA adapter on this base registered?);
3. the LoRA flag of each gpt-oss-120b deployment template in the azure-huggingface
   registry, at the label the portal uses.

Nothing is created, changed, deleted or billed.

    .venv\\Scripts\\python labs\\lab05\\check_adapter_source.py --out outputs/lab05/adapter-source.json

Sources checked 2026-12-11:
https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute#prerequisites
https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute#troubleshoot
https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#compatibility-and-capacity-requirements
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[2]
BASE = "gpt-oss-120b"
BASE_ASSET = "azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/"
ROUTES = ("project", "openai")
REGISTRY = "azure-huggingface"
REGISTRY_API = "2026-05-01-preview"
# The four templates the catalog deployment form offered for gpt-oss-120b (Lab 5 step 6), plus
# the LoRA variant that only the adapter flow's target creation window offered. The registry
# list call does not return every template, so names come from the portal.
TEMPLATES = ("openai--gpt-oss-120b--128k-nvidia-2xa100", "openai--gpt-oss-120b--128k-nvidia-2xh100",
             "openai--gpt-oss-120b--128k-nvidia-h200", "openai--gpt-oss-120b--128k-amd-mi300x",
             "openai--gpt-oss-120b--lora-64k-nvidia-2xh100")
TEMPLATE_LABEL = "labels/latest"
_SCOPE = re.compile(r'azureai://accounts/[^/"\\]+/projects/[^/"\\]+')


def summarize_jobs(jobs: Iterable[dict], base: str = BASE) -> list[dict]:
    """Keep jobs on the base model, with only the fields the adapter flow depends on."""
    rows = []
    for job in jobs:
        if not str(job.get("model") or "").startswith(base):
            continue
        options = (job.get("metadata") or {}).get("deployment_options") or []
        rows.append({
            "id": job.get("id"),
            "model": job.get("model"),
            "method": (job.get("method") or {}).get("type"),
            "status": job.get("status"),
            "fine_tuned_model": job.get("fine_tuned_model"),
            "created_at": job.get("created_at"),
            "finished_at": job.get("finished_at"),
            "managed_compute_base": [o.get("base_model_asset_id") for o in options
                                     if isinstance(o, dict) and o.get("format") == "ManagedCompute"],
            "managed_compute_source": [_SCOPE.sub("azureai://accounts/[REDACTED]/projects/[REDACTED]",
                                                  str(o.get("source_model_id")))
                                       for o in options if isinstance(o, dict) and o.get("format") == "ManagedCompute"
                                       and o.get("source_model_id")],
        })
    return sorted(rows, key=lambda r: (r["created_at"] or 0, str(r["id"])))


def summarize_models(models: Iterable[dict], base_asset: str = BASE_ASSET) -> list[dict]:
    """Registered LoRA models on the base, without blob URIs, creator IDs or scope names."""
    rows = []
    for model in models:
        base = (model.get("derivedModelInformation") or {}).get("baseModel") or ""
        if model.get("weightType") != "LoRA" or not base.startswith(base_asset):
            continue
        rows.append({
            "name": model.get("name"),
            "version": model.get("version"),
            "description": model.get("description"),
            "system_managed": model.get("systemManaged"),
            "managed_by": model.get("managedBy"),
            "session": (model.get("tags") or {}).get("session"),
            "base_model": base,
            "lora": model.get("loraConfig"),
            "created_at": (model.get("systemData") or {}).get("createdAt"),
        })
    return sorted(rows, key=lambda r: (str(r["created_at"]), str(r["name"])))


def summarize_template(name: str, body: dict) -> dict:
    """The LoRA flag decides whether a target on this template can host an adapter."""
    props = body.get("properties", body)
    lora = props.get("lora")
    return {
        "name": name,
        "label": TEMPLATE_LABEL,
        "version": props.get("version") or body.get("version"),
        "accelerators": props.get("acceleratorMaps"),
        "lora": lora,
        "lora_enabled": lora.get("enabled") if isinstance(lora, dict) else None,
    }


def verdict(routes: dict[str, Any], models: list[dict] | None, templates: list[dict] | None) -> dict:
    """Unknown stays None: a failed read never counts as "none found"."""
    listed = [r for r in routes.values() if isinstance(r, list)]
    completed = sorted({row["fine_tuned_model"] for rows in listed for row in rows
                        if row["status"] == "succeeded" and row["fine_tuned_model"]})
    lora_templates = None if templates is None else [t["name"] for t in templates if t["lora_enabled"] is True]
    unknown_templates = None if templates is None else [t["name"] for t in templates if t["lora_enabled"] is None]
    registered = None if models is None else [m["name"] for m in models]
    if registered is None or lora_templates is None:
        servable = None
    elif registered and lora_templates:
        servable = True
    elif unknown_templates:
        servable = None if registered else False
    else:
        servable = False
    return {
        "completed_fine_tuned_models": completed if listed else None,
        "registered_lora_adapters": registered,
        "lora_enabled_templates": lora_templates,
        "templates_with_unknown_lora_flag": unknown_templates,
        "adapter_deployment_possible": servable,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--env", type=Path, default=ROOT / ".env")
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/lab05/adapter-source.json")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "harness"))
    sys.path.insert(0, str(ROOT))
    import httpx
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    from labs.lab04.run_cloud import live_client

    settings = Settings.load(args.env)
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=30)
    errors: dict[str, str] = {}

    def get(url: str, scope: str) -> dict:
        token = credential.get_token(scope).token
        response = httpx.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=60)
        response.raise_for_status()
        return response.json()

    routes: dict[str, Any] = {}
    for route in ROUTES:
        try:
            client = live_client(settings, credential, route, timeout=60, max_retries=1)
            jobs = [j.model_dump(warnings=False) for j in client.fine_tuning.jobs.list(limit=100)]
            routes[route] = summarize_jobs(jobs)
        except Exception as exc:  # report and keep going: unknown is not "none"
            errors[f"jobs_{route}"] = type(exc).__name__

    models = None
    try:
        items, url = [], settings.project_endpoint.rstrip("/") + "/models?api-version=v1"
        while url:
            page = get(url, "https://ai.azure.com/.default")
            items += page["value"]
            url = page.get("nextLink")
        models = summarize_models(items)
    except Exception as exc:
        errors["models"] = type(exc).__name__

    templates = None
    try:
        arm = "https://management.azure.com/.default"
        found = get(f"https://{settings.location}.api.azureml.ms/registrymanagement/v1.0/registries/{REGISTRY}"
                    "/discovery?api-version=v1.0", arm)
        # Asset reads go to the registry's primary region, as the Azure ML CLI does.
        base = (f"https://{found['primaryRegion']}.api.azureml.ms/genericasset/v2.0/subscriptions/"
                f"{found['subscriptionId']}/resourceGroups/{found['resourceGroup']}/providers/"
                f"Microsoft.MachineLearningServices/registries/{REGISTRY}/deploymenttemplates")
        templates = [summarize_template(name, get(f"{base}/{name}/{TEMPLATE_LABEL}?api-version={REGISTRY_API}", arm))
                     for name in TEMPLATES]
    except Exception as exc:
        errors["templates"] = type(exc).__name__

    result = {
        "checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "base_model": BASE,
        "requests": ["GET fine_tuning/jobs on each route", "GET {project}/models?api-version=v1, all pages",
                     f"GET registry {REGISTRY} discovery, then each template at {TEMPLATE_LABEL}"],
        "mutations": 0,
        "paid_operations": 0,
        "errors": errors,
        "jobs_by_route": routes,
        "registered_lora_models": models,
        "templates": templates,
        "verdict": verdict(routes, models, templates),
    }
    text = _SCOPE.sub("azureai://accounts/[REDACTED]/projects/[REDACTED]", json.dumps(result, indent=2))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
