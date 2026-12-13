"""Monitor saved T6 jobs, deploy successful artifacts and finish paired evidence.

Run as an BuildCoordinator durable job after at least one training submission exists.
Never submits training. Journalled inference can resume with the same run keys.
"""
from __future__ import annotations

from fsi_ft.artifacts import read_json, resolve_json, json_exists, content_sha256, compress_json
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from labs.lab00.run_cloud import enabled, save, stamp, coordination_present
from labs.lab01.live import ROOT, PACKS, paths, status, deploy, client_for, checked_submit, account_hash
from labs.lab01.batch import evaluate


def checked_ready(settings, pack, job):
    """Bind saved readiness to this job and the original deployment creation."""
    evidence = paths(pack)[1]
    deployment = read_json(evidence / "deployment.json")
    ready = read_json(evidence / "deployment-readiness.json")
    arm = deployment["deployment"]
    created = arm.get("systemData", {}).get("createdAt")
    if (job.get("status") != "succeeded" or not job.get("fine_tuned_model") or not created or
            deployment.get("account_sha256") != account_hash(settings) or
            deployment.get("name") != paths(pack)[3] or deployment.get("job_id") != job["id"] or
            ready.get("name") != deployment["name"] or ready.get("job_id") != job["id"] or
            ready.get("fine_tuned_model") != job["fine_tuned_model"] or
            arm.get("properties", {}).get("model", {}).get("name") != job["fine_tuned_model"] or
            arm.get("properties", {}).get("provisioningState") != "Succeeded"):
        raise ValueError("Saved deployment/readiness differs from the successful job or creation identity")
    return deployment, deployment["account_sha256"] + ":" + created


def publish_handoff(pack, deployment, training):
    evidence = paths(pack)[1]
    identity = {"pack": pack, "name": deployment["name"], "job_id": training["id"],
                "model_id": training["fine_tuned_model"],
                "created_at": deployment["deployment"]["systemData"]["createdAt"]}
    marker = evidence / "workflow-handoff-notice.json"
    coordinated = coordination_present(ROOT)
    if coordinated and marker.exists():
        previous = read_json(marker)
        if previous.get("identity") != identity:
            raise ValueError("Saved handoff notice belongs to another job or deployment creation")
        if previous.get("status") == "recorded":
            return
        raise RuntimeError("Handoff notice has an unknown send outcome; reconcile BuildCoordinator history and the pending receipt before retrying")
    value = {"at": stamp(), **identity, "model_version": "UNREPORTED",
             "base_model_id": "gpt-oss-20b", "base_model_version": "11",
             "route": "configured AZURE_OPENAI_ENDPOINT plus /openai/v1; Entra authentication",
             "serving": "GlobalStandard", "consumer_tasks": ["T8"] if pack.startswith("a-") else ["T9"],
             "readiness_receipt": (evidence / "deployment-readiness.json").relative_to(ROOT).as_posix(),
             "retention": "24 hours from creation; explicit consumer claim required to extend"}
    save(evidence / "workflow-handoff.json", value)
    if not coordinated:
        save(marker, {"at": stamp(), "identity": identity, "status": "not_applicable"})
        return "not_applicable"
    cli = Path(os.environ["LOCALAPPDATA"]) / "BuildCoordinator/bin/coordinator.cmd"
    notice = (f"T6 handoff: {pack} is callable as {value['name']} on configured OpenAI v1 route; "
              f"job {value['job_id']}, artifact {value['model_id']}. "
              f"Receipt {value['readiness_receipt']}. Retain for {','.join(value['consumer_tasks'])} up to the initial 24 hours.")
    # A lost CLI result is not proof that the notice was never posted.
    save(marker, {"at": stamp(), "identity": identity, "status": "pending"})
    subprocess.run([str(cli), "tool", "post_notice", "--as", "agent_b", "--arg", "task_id=T6", "--arg", "text=" + notice],
                   cwd=ROOT, check=True, timeout=60)
    save(marker, {"at": stamp(), "identity": identity, "status": "recorded"})


def finish_tuned_run(settings, pack, job):
    """Resume inference without repeating a successful deployment smoke or notice."""
    from fsi_ft.evaluate import canonical_hash
    from labs.lab01.evaluate import validate_frozen_run
    evidence = paths(pack)[1]
    tuned_path = evidence / "runs/tuned.json"
    has_ready = all((evidence / name).exists() for name in ("deployment.json", "deployment-readiness.json"))
    if not has_ready:
        if json_exists(tuned_path):
            raise ValueError("Saved tuned evidence has no matching deployment/readiness receipts")
        deploy(settings, pack)
    deployment, incarnation = checked_ready(settings, pack, job)

    def verify_current():
        from fsi_ft.deploy import get_deployment
        current = get_deployment(settings, deployment["name"])
        if (current.get("systemData", {}).get("createdAt") != deployment["deployment"]["systemData"]["createdAt"] or
                current.get("properties", {}).get("model", {}).get("name") != job["fine_tuned_model"] or
                current.get("properties", {}).get("provisioningState") != "Succeeded"):
            raise ValueError("Tuned deployment changed or is no longer ready; preserve the old run and reconcile")

    if json_exists(tuned_path):
        run = read_json(tuned_path)
        validate_frozen_run(run, pack)
        contract = run["contract"]
        if (contract.get("model_id") != job["fine_tuned_model"] or
                contract.get("deployment") != deployment["name"] or
                contract.get("incarnation_sha256") != canonical_hash(incarnation) or
                contract.get("endpoint_sha256") != canonical_hash(settings.openai_endpoint)):
            raise ValueError("Saved tuned evidence belongs to another job, deployment creation or endpoint")
        if not (evidence / "workflow-handoff-notice.json").exists():
            verify_current()
        publish_handoff(pack, deployment, job)
        return
    if has_ready:
        # Reusing a receipt alone cannot establish that this incarnation still exists.
        verify_current()
    publish_handoff(pack, deployment, job)
    extra = ["--serving", "serverless", "--incarnation", incarnation, "--price-key", "tuned",
             "--max-cost-usd", "2.5", "--base-model-id", "gpt-oss-20b", "--base-model-version", "11"]
    if pack.endswith("code"):
        extra.append("--sweep")
    evaluate(pack, "tuned", job["fine_tuned_model"], "UNREPORTED", deployment["name"], extra)


def account_scenarios(pack):
    """State a common horizon, independently of the measured experiment bill."""
    from fsi_ft.evaluate import summarize_telemetry
    evidence = paths(pack)[1]
    prices = read_json(ROOT / "evidence/lab00/prices.json")["prices"]
    prices["base"] = {"input_per_million": 0, "output_per_million": 0, "hosting_per_hour": 3.95,
        "source": "https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/",
        "as_of": "2026-12-10", "status": "dedicated one-A100 planning scenario; not token-metered",
        "hosting_assumptions": {"basis": "planned", "hours": 24, "amortization_items": 1000,
            "note": "Common 24-hour comparison horizon with 1000 documents; measured experiment lifetime is separate"}}
    for key in ("base", "tuned", "oss120b", "frontier"):
        path = evidence / "runs" / (key + ".json")
        run = read_json(path)
        price = dict(prices[key])
        hosted = key in {"base", "tuned"}
        if hosted:
            price["hosting_assumptions"] = {"basis": "planned", "hours": 24, "amortization_items": 1000,
                "note": "Same 24-hour horizon for base and tuned, 1000 records; not the actual paid experiment window"}
        run["telemetry"] = {split: summarize_telemetry([r for r in run["rows"] if r["split"] == split], price,
            hosting_hours=24 if hosted else 0, amortization_items=1000)
            for split in {r["split"] for r in run["rows"]}}
        run["accounting"] = {"basis": "planned common 24-hour/1000-item scenario", "price": price,
                             "actual_bill": "UNVERIFIED; SPEND.md tracks measured-use estimates separately"}
        save(path, run)
        compress_json(path, replace_existing=True)


def main():
    from fsi_ft.config import Settings
    from fsi_ft import jobs
    os.chdir(ROOT)
    enabled()
    cfg = Settings.load(ROOT / ".env")
    if cfg.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = cfg.azure_config_dir
    end = time.monotonic() + 5 * 3600
    complete = set()
    with client_for(cfg) as client:
        while len(complete) < len(PACKS):
            enabled()
            if time.monotonic() > end:
                raise TimeoutError("Saved jobs/evidence still pending; inspect receipts and resume")
            for pack in PACKS:
                if pack in complete or not (paths(pack)[1] / "training-submit.json").exists():
                    continue
                receipt = checked_submit(cfg, pack)
                job = jobs.get_job(cfg, receipt["response"]["id"], client=client.with_options(max_retries=3))
                save(paths(pack)[1] / "training-status.json", job, cfg)
                print(json.dumps({"pack": pack, "at": stamp(), "job_id": job["id"], "status": job["status"]}), flush=True)
                if job["status"] in {"failed", "cancelled"}:
                    status(cfg, pack)
                    raise RuntimeError(f"{pack} training ended {job['status']}; no replacement job was submitted")
                if job["status"] != "succeeded":
                    continue
                evidence = paths(pack)[1]
                finish_tuned_run(cfg, pack, job)
                required = [evidence / "runs" / (key + ".json") for key in ("base", "oss120b", "frontier", "tuned")]
                if not all(json_exists(path) for path in required):
                    continue
                base = read_json(required[0])
                if pack.endswith("code") and not any(r["split"].startswith("sweep/") for r in base["rows"]):
                    continue
                for key in ("base", "oss120b", "frontier", "tuned"):
                    subprocess.run([sys.executable, "-m", "labs.lab01.evaluate", "rescore", "--pack", pack, "--key", key],
                                   cwd=ROOT, check=True)
                account_scenarios(pack)
                subprocess.run([sys.executable, "-m", "labs.lab01.evaluate", "render", "--pack", pack,
                                "--training-receipt", str(evidence / "training-summary.json")], cwd=ROOT, check=True)
                complete.add(pack)
                save(ROOT / "evidence/lab01/finalization-progress.json", {"at": stamp(), "rendered_packs": sorted(complete),
                     "remaining": sorted(set(PACKS) - complete), "review_required": True})
            if len(complete) < len(PACKS):
                time.sleep(45)
    print("Four live evidence packs rendered. Visual inspection, spending reconciliation and review remain required.", flush=True)


if __name__ == "__main__":
    main()
