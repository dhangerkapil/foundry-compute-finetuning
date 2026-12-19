"""Run one T73 tuned workflow once; all later variants reuse these receipts."""
from datetime import UTC, datetime
import argparse
import json
import os
import time

from . import run


def direct_provenance(settings, deployments, routes):
    """Bounded read-only ARM GETs; avoid starting az rest for every deployment."""
    import requests
    from azure.identity import AzureCliCredential
    from fsi_ft.deploy import account_path
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)
    token = credential.get_token("https://management.azure.com/.default", tenant_id=settings.tenant_id).token
    checked, result = {}, {}
    for step, name in deployments.items():
        if name not in checked:
            if routes[step]["route"] != "tuned":
                raise ValueError("T73 live preflight permits existing tuned deployments only")
            url = "https://management.azure.com" + account_path(settings) + "/deployments/" + name
            for attempt in range(3):
                try:
                    response = requests.get(url, params={"api-version": settings.arm_api_version},
                                            headers={"Authorization": "Bearer " + token}, timeout=30)
                    if response.status_code == 200:
                        value = response.json()
                        break
                    if response.status_code not in (429, 500, 502, 503, 504):
                        raise RuntimeError(f"Deployment preflight failed with HTTP {response.status_code}")
                except requests.RequestException:
                    pass
                if attempt == 2:
                    raise RuntimeError("Read-only deployment preflight exhausted three bounded attempts")
                time.sleep(2 ** attempt)
            properties = value.get("properties", {})
            if properties.get("provisioningState") != "Succeeded":
                raise RuntimeError("Existing tuned deployment is not ready")
            model = properties.get("model", {})
            checked[name] = {"name": name, "model": {k: model[k] for k in ("format", "name", "version") if k in model},
                             "sku": value.get("sku"), "created_at": value.get("systemData", {}).get("createdAt"),
                             "deployment_template": properties.get("deploymentTemplate"), "state": "Succeeded"}
        result[step] = checked[name]
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab", choices=run.LABS, required=True)
    args = parser.parse_args(argv)
    from labs.lab00.run_cloud import enabled
    enabled()
    folder = run.ROOT / "evidence" / run.LABS[args.lab]["name"] / "tuned"
    cache = run.ROOT / "outputs" / run.LABS[args.lab]["name"] / "tuned"
    if folder.exists() or any(cache.glob("*/calls.jsonl")):
        raise RuntimeError("Tuned evidence/cache already exists. Inspect it; never silently repeat paid attempts.")
    started = datetime.now(UTC).isoformat()
    clock = time.perf_counter()
    command = ["score", "--lab", args.lab, "--run", "tuned",
               "--extract-deployment", "fsi-lab01-b-extract-6a01",
               "--code-deployment", "fsi-lab02-b-code-6a01",
               "--extract-price", "tuned", "--code-price", "tuned",
               "--status", "measured", "--concurrency", "2"]
    if args.lab == "3d":
        command += ["--appetite-deployment", "fsi-lab00-oss120b-b77a",
                    "--appetite-price", "oss120b", "--appetite-source-run", "base"]
    run.deployment_provenance = direct_provenance
    result = run.main(command)
    elapsed = time.perf_counter() - clock
    manifest = result["manifest"]
    # A busy-window serving scenario, not a second charge for T35-owned hosting.
    hourly = sum(manifest["price_routes"][step]["hosting_per_hour"] for step in ("extract", "code"))
    hosting = elapsed / 3600 * hourly
    manifest["hosting_usd"] = hosting
    manifest["hosting_allocation"] = {
        "method": "Both existing tuned deployments at their recorded hourly rates for this run's elapsed wall time",
        "elapsed_seconds": elapsed, "combined_hourly_usd": hourly,
        "status": "busy-window serving scenario; excludes idle retention; already owned/accounted by T35, not incremental T73 spend"}
    result["summary"] = run.summarize(result["rows"], args.lab, manifest["price_routes"], hosting)
    if args.lab == "3d":
        for part in result["summary"].values():
            part["appetite"]["inference_origin"] = "reused_serving_scenario"
            if "appetite" in part["cost"]["steps"]:
                part["cost"]["steps"]["appetite"]["usage_note"] = "Frozen base appetite receipts: serving scenario only, zero new paid calls."
    run.dump(folder / "manifest.json", manifest)
    run.dump(folder / "summary.json", {"manifest": manifest, "summary": result["summary"]})
    card = run.scorecard(manifest, result["summary"])
    (folder / "scorecard.md").write_text(card, encoding="utf-8")
    import html
    (folder / "scorecard.html").write_text("<!doctype html><meta charset='utf-8'><title>Track B scorecard</title><pre>" + html.escape(card) + "</pre>", encoding="utf-8")
    calls = [row for path in cache.glob("*/calls.jsonl") for row in run.wf.read_jsonl(path)
             if row["step"] in ("extract", "code")]
    known = [r for r in calls if isinstance(r.get("prompt_tokens"), int) and isinstance(r.get("completion_tokens"), int)]
    token_cost = sum((r["prompt_tokens"] * manifest["price_routes"][r["step"]]["input_per_million"]
                     + r["completion_tokens"] * manifest["price_routes"][r["step"]]["output_per_million"]) / 1e6 for r in known)
    receipt = {"task": "T73", "lab": args.lab, "started_at": started,
               "completed_at": datetime.now(UTC).isoformat(), "args": command,
               "logical_call_receipts": len(calls), "error_receipts": sum(bool(r.get("error")) for r in calls),
               "known_usage_receipts": len(known), "missing_usage_receipts": len(calls) - len(known),
               "prompt_tokens": sum(r["prompt_tokens"] for r in known),
               "completion_tokens": sum(r["completion_tokens"] for r in known),
               "known_usage_estimate_usd": token_cost,
               "usage_complete": len(known) == len(calls),
               "accounting_note": "SDK transport retries do not expose separate usage; known usage is an estimate, not an invoice. Missing usage is not zero. No new hosting resource, training or appetite inference.",
               "hosting_scenario": manifest["hosting_allocation"],
               "cases_sha256": manifest["cases_sha256"],
               "cache_sha256": {p.relative_to(run.ROOT).as_posix(): run.wf.sha256(p) for p in cache.glob("*/calls.jsonl")}}
    run.dump(folder / "execution.json", receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
