"""Raise only the existing workshop OSS120B token quota; no new deployment.

Token-metered Global Standard rates and inference allowances remain unchanged.
The receipt records the prior capacity for undo after the workshop evaluations.
"""
import json
import os
from pathlib import Path
import sys

import httpx
from azure.identity import AzureCliCredential
from fsi_ft.config import Settings
from labs.lab00.run_cloud import enabled, save, stamp

ROOT = Path(__file__).resolve().parents[2]
NAME = "fsi-lab00-oss120b-b77a"


def main():
    os.chdir(ROOT)
    enabled()
    capacity = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    if capacity not in {100, 500, 1000}:
        raise ValueError("Capacity must be100 (undo),500 or1000")
    cfg = Settings.load(ROOT / ".env")
    if cfg.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = cfg.azure_config_dir
    token = AzureCliCredential(tenant_id=cfg.tenant_id, process_timeout=120).get_token("https://management.azure.com/.default").token
    url = "https://management.azure.com" + cfg.account_resource_id + "/deployments/" + NAME
    params, headers = {"api-version": cfg.arm_api_version}, {"Authorization": "Bearer " + token}
    with httpx.Client(timeout=90) as client:
        response = client.get(url, params=params, headers=headers)
        response.raise_for_status()
        value = response.json()
        expected = {"format": "OpenAI-OSS", "name": "gpt-oss-120b", "version": "1"}
        if value["properties"]["model"] != expected or value["sku"]["name"] != "GlobalStandard" or value.get("tags", {}).get("workshop") != "fsi-ft":
            raise ValueError("Existing comparator does not match workshop ownership/model/SKU")
        receipt = {"at": stamp(), "name": NAME, "prior_capacity": value["sku"]["capacity"],
                   "requested_capacity": capacity, "model": expected, "undo_capacity": 100,
                   "source": "https://azure.microsoft.com/en-us/pricing/details/azure-openai/",
                   "status": "intent", "note": "Request quota change only; inference remains bounded by recorded allowances"}
        path = ROOT / "evidence/lab01" / f"oss120b-scale-{capacity}.json"
        save(path, receipt, cfg)
        if value["sku"]["capacity"] != capacity:
            body = {"sku": {"name": "GlobalStandard", "capacity": capacity}, "tags": value["tags"],
                    "properties": {"model": expected}}
            if value["properties"].get("raiPolicyName"):
                body["properties"]["raiPolicyName"] = value["properties"]["raiPolicyName"]
            response = client.put(url, params=params, headers=headers, json=body)
            save(path, {**receipt, "http_status": response.status_code, "response": response.json()}, cfg)
            response.raise_for_status()
        print(json.dumps({"name": NAME, "capacity": capacity, "receipt": str(path.relative_to(ROOT))}), flush=True)


if __name__ == "__main__":
    main()
