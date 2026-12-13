"""Durable multi-pack execution. Every invocation first checks BuildCoordinator enabled.

Baseline waits for the separately owned GPU lifecycle, then evaluates every pack
and coding sweep without submitting training. The pipeline owns gated admission.
Comparator mode only performs inference.
"""
from __future__ import annotations
import argparse
from datetime import UTC, datetime
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

from labs.lab01.live import ROOT, PACKS
from labs.lab00.managed_base import read_receipt
from labs.lab00.run_cloud import enabled, save, stamp


def workflow_time_budget(settings):
    """Estimate sequential workflow runs from retained, frozen mc6b requests."""
    from labs.lab03_common import run as runner, workflow as wf
    source = ROOT / "evidence/lab01/workflow-baseline-handoff.json"
    handoff_bytes = source.read_bytes()
    handoff = json.loads(handoff_bytes)
    identity = handoff["incarnation"]
    if (identity["name"] != handoff["deployment"] or
            identity["account_sha256"] != hashlib.sha256(settings.account_resource_id.encode()).hexdigest()):
        raise ValueError("Workflow latency handoff belongs to another deployment or account")
    accepted = datetime.fromisoformat(identity["accepted_at"].replace("Z", "+00:00"))
    deadline = datetime.fromisoformat(handoff["delete_by"].replace("Z", "+00:00"))
    result = {"source_handoff": source.relative_to(ROOT).as_posix(),
        "source_handoff_sha256": hashlib.sha256(handoff_bytes).hexdigest(),
        "source_deployment": handoff["deployment"], "case_concurrency": 8,
        "dependent_steps_per_case": 2, "latency_percentile": 95, "latency_safety_factor": 1.5,
        "schedule": "Sum 3A and 3B sequentially; each has eight concurrent cases and extract then code",
        "basis": "Use the larger step p95 for both dependent steps, plus 60 seconds per workflow; planning estimate only",
        "workflows": {}}
    for lab, count in (("3a", 218), ("3b", 212)):
        cfg = runner.lab_config(lab)
        frozen = runner.frozen_files(cfg, ["test", "realistic"])
        cases = [case for split in ("test", "realistic") for case in wf.load_cases(cfg["subtask"], split)]
        expected = {}
        for case in cases:
            for step in ("extract", "code"):
                messages = [{"role": "system", "content": cfg[step + "_prompt"]},
                            {"role": "user", "content": case["input"]}]
                expected[(case["id"], step)] = wf.request_sha256(handoff["deployment"], messages,
                                                               settings.openai_endpoint)
        requests_hash = hashlib.sha256("\n".join(sorted(expected.values())).encode()).hexdigest()
        if (len(expected) != count or handoff["workflows"][lab]["successful_unique_calls"] != count or
                handoff["workflows"][lab]["requests_sha256"] != requests_hash):
            raise ValueError(lab + " workflow latency source differs from the frozen request set")
        path = ROOT / "outputs" / cfg["name"] / "base/calls.jsonl"
        raw = path.read_bytes()
        successes, latency = set(), {"extract": [], "code": []}
        for line in raw.decode("utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(lab + " workflow cache row must be an object")
            if row.get("error") is not None:
                continue
            key = (row.get("id"), row.get("step"))
            elapsed = row.get("latency_seconds")
            if (key not in expected or key in successes or row.get("deployment") != handoff["deployment"] or
                    row.get("request_sha256") != expected[key] or not isinstance(row.get("output"), str) or
                    type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed <= 0):
                raise ValueError(lab + " workflow latency response is missing, duplicated or mismatched")
            if not accepted <= datetime.fromtimestamp(row["ts"], UTC) < deadline:
                raise ValueError(lab + " workflow latency source falls outside its deployment lifetime")
            successes.add(key)
            latency[key[1]].append(elapsed)
        if successes != set(expected):
            raise ValueError(lab + " workflow latency cache is incomplete")
        p95 = {step: sorted(values)[math.ceil(.95 * len(values)) - 1] for step, values in latency.items()}
        batches = math.ceil(len(cases) / 8)
        result["workflows"][lab] = {"successful_unique_calls": count, "case_count": len(cases),
            "source_cache": path.relative_to(ROOT).as_posix(), "source_cache_sha256": hashlib.sha256(raw).hexdigest(),
            "frozen_files": frozen, "requests_sha256": requests_hash, "step_latency_p95_seconds": p95,
            "latency_observations": {step: len(values) for step, values in latency.items()},
            "case_batches": batches, "estimated_seconds": batches * 2 * max(p95.values()) * 1.5 + 60}
    result["estimated_seconds"] = sum(item["estimated_seconds"] for item in result["workflows"].values())
    result["reserve_seconds"] = max(600, result["estimated_seconds"])
    result["minimum_reserve_seconds"] = 600
    return result


def preflight_sweeps(receipt_path, original_receipt, *, settings=None, clock=None):
    """Refuse sweeps that cannot plausibly fit the unchanged paid lifetime.

    This is a planning estimate, not a completion guarantee. The evaluator's
    fresh-call and lifecycle guards remain authoritative on every new request.
    """
    from fsi_ft.config import Settings
    from fsi_ft.evaluate import canonical_hash
    from labs.lab01.evaluate import (OPTIONS, check_live_receipt, load_records,
                                    receipt_identity, request_contract, verify_pack)
    settings = settings or Settings.load(ROOT / ".env")
    clock = clock or (lambda: datetime.now(UTC))
    result = {"at": clock().isoformat(), "status": "refused", "packs": {},
              "concurrency": 8, "latency_percentile": 95, "latency_safety_factor": 1.5,
              "per_pack_overhead_seconds": 60,
              "fresh_call_guard_seconds": 180,
              "basis": "Measured main coding latencies; conservative planning estimate, not a guarantee"}
    try:
        identity = receipt_identity(original_receipt, original_receipt["name"])
        incarnation = canonical_hash(identity)
        result.update(deployment=identity["name"], incarnation_sha256=incarnation,
                      delete_by=original_receipt["delete_by"])
        if identity["account_sha256"] != hashlib.sha256(settings.account_resource_id.encode()).hexdigest():
            raise ValueError("Sweep receipt belongs to another account")
        result["workflow_budget"] = workflow_time_budget(settings)
        result["workflow_reserve_seconds"] = result["workflow_budget"]["reserve_seconds"]
        total_seconds = 0.0
        for pack in ("a-code", "b-code"):
            manifest = verify_pack(pack)
            local = ROOT / "outputs/pattern-evaluation" / pack / "base"
            expected_contract = {
                "pack": pack, "deployment": identity["name"], "model_id": "gpt-oss-20b",
                "model_version": "10", "base_model_id": "gpt-oss-20b", "base_model_version": "10",
                "serving": "managed", "incarnation_sha256": incarnation,
                "endpoint_sha256": canonical_hash(settings.openai_endpoint), "options": OPTIONS,
                "frozen_hashes": manifest["sha256"],
                "taxonomy_hashes": {k: v["sha256"] for k, v in manifest["taxonomies"].items()}}
            if read_receipt(local / "contract.json") != expected_contract:
                raise ValueError(pack + " cache belongs to another request contract or incarnation")

            def cached(record):
                request = request_contract(record, endpoint=settings.openai_endpoint,
                    deployment=identity["name"], model_id="gpt-oss-20b", model_version="10",
                    incarnation=incarnation, options=OPTIONS)
                key = canonical_hash(request)
                path = local / "responses" / (key + ".json")
                if not path.exists():
                    return key, None
                envelope = read_receipt(path)
                if (not isinstance(envelope, dict) or envelope.get("contract") != request or
                        not isinstance(envelope.get("response"), dict) or
                        not isinstance(envelope["response"].get("output"), str)):
                    raise ValueError(pack + " cached response does not match its frozen request")
                return key, envelope["response"]

            latencies = []
            for record in load_records(pack):
                _, response = cached(record)
                latency = response.get("latency_seconds") if response is not None else None
                if type(latency) not in (int, float) or not math.isfinite(latency) or latency <= 0:
                    raise ValueError(pack + " main coding cache lacks a valid measured latency")
                latencies.append(latency)
            if not latencies:
                raise ValueError(pack + " has no main coding latency observations")
            expected, present = set(), set()
            records = load_records(pack, splits=(), sweep=True)
            for record in records:
                key, response = cached(record)
                expected.add(key)
                if response is not None:
                    present.add(key)
            remaining = len(expected - present)
            p95 = sorted(latencies)[math.ceil(.95 * len(latencies)) - 1]
            estimated = math.ceil(remaining / 8) * p95 * 1.5 + 60
            total_seconds += estimated
            result["packs"][pack] = {"frozen_sweep_rows": len(records),
                "unique_sweep_requests": len(expected), "cached_sweep_requests": len(present),
                "remaining_sweep_requests": remaining, "main_latency_observations": len(latencies),
                "main_latency_p95_seconds": p95, "estimated_seconds": estimated}
        # Time spent inspecting caches consumes the same fixed deadline.
        now = clock()
        current = read_receipt(receipt_path)
        if current.get("delete_by") != original_receipt["delete_by"]:
            raise ValueError("Sweep lifecycle deadline changed; no extension is authorized")
        check_live_receipt(receipt_path, identity, now=now)
        deadline = datetime.fromisoformat(current["delete_by"].replace("Z", "+00:00"))
        available = (deadline - now).total_seconds() - 180 - result["workflow_reserve_seconds"]
        result.update(at=now.isoformat(), estimated_sweep_seconds=total_seconds,
                      available_sweep_seconds=available, margin_seconds=available - total_seconds)
        if total_seconds > available:
            raise ValueError("Insufficient fixed lifetime for remaining sweeps and reserved workflow time")
        result["status"] = "admitted"
    except (ValueError, KeyError, TypeError, OSError) as error:
        result.update(error_type=type(error).__name__, reason=str(error))
        save(ROOT / "evidence/lab01/sweep-time-budget.json", result, settings)
        raise RuntimeError("Sweep time preflight refused; inspect evidence/lab01/sweep-time-budget.json") from error
    save(ROOT / "evidence/lab01/sweep-time-budget.json", result, settings)
    return result


def inventory():
    from azure.identity import AzureCliCredential
    import httpx
    from fsi_ft.config import Settings
    cfg = Settings.load(ROOT / ".env")
    if cfg.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = cfg.azure_config_dir
    token = AzureCliCredential(tenant_id=cfg.tenant_id, process_timeout=120).get_token("https://management.azure.com/.default").token
    result = {"at": stamp(), "deployments": {}}
    for key, name in {"oss120b": "fsi-lab00-oss120b-b77a", "frontier": cfg.frontier_deployment}.items():
        url = "https://management.azure.com" + cfg.account_resource_id + "/deployments/" + name
        response = httpx.get(url, params={"api-version": cfg.arm_api_version},
                            headers={"Authorization": "Bearer " + token}, timeout=90)
        response.raise_for_status()
        data = response.json()
        result["deployments"][key] = {"name": name, "model": data["properties"]["model"],
              "sku": data["sku"], "state": data["properties"]["provisioningState"],
              "created_at": data.get("systemData", {}).get("createdAt"),
              "account_sha256": hashlib.sha256(cfg.account_resource_id.encode()).hexdigest()}
    save(ROOT / "evidence/lab01/comparator-deployments.json", result, cfg)
    return result


def evaluate(pack, key, model, version, name, extra=()):
    enabled()
    concurrency = int(os.environ.get("FSI_PATTERN_EVAL_CONCURRENCY", "8"))
    if not 1 <= concurrency <= 8:
        raise ValueError("FSI_PATTERN_EVAL_CONCURRENCY must be between 1 and 8")
    command = [sys.executable, "-m", "labs.lab01.evaluate", "run", "--pack", pack, "--key", key,
               "--deployment", name, "--model-id", model, "--model-version", version,
               "--concurrency", str(concurrency), *extra]
    subprocess.run(command, check=True, cwd=ROOT)


def main():
    os.chdir(ROOT)
    enabled()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["inventory", "baseline", "comparators"])
    p.add_argument("--key", choices=["oss120b", "frontier"])
    p.add_argument("--baseline-receipt", type=Path, default=ROOT / "outputs/lab01/managed-base.json")
    p.add_argument("--no-submit", action="store_true",
                   help="Compatibility option; baseline always saves evaluations without submitting training")
    args = p.parse_args()
    if args.action == "inventory":
        print(json.dumps(inventory()), flush=True)
        return
    if args.action == "comparators":
        if not args.key:
            p.error("comparators requires --key")
        proof = json.loads((ROOT / "evidence/lab01/comparator-deployments.json").read_text(encoding="utf-8"))
        item = proof["deployments"][args.key]
        if item["state"] != "Succeeded" or not item["created_at"]:
            raise ValueError("Comparator has no ready creation receipt")
        incarnation = item["account_sha256"] + ":" + item["created_at"]
        for pack in PACKS:
            evaluate(pack, args.key, item["model"]["name"], item["model"]["version"], item["name"],
                     ["--serving", "serverless", "--incarnation", incarnation, "--price-key", args.key,
                      "--max-cost-usd", "25" if args.key == "frontier" else "2.5"])
        return
    receipt_path = args.baseline_receipt.resolve()
    receipt_path.relative_to(ROOT / "outputs")
    end = time.monotonic() + 30 * 60
    while True:
        enabled()
        if not receipt_path.exists():
            if time.monotonic() > end:
                raise TimeoutError("Baseline lifecycle has not created its receipt")
            time.sleep(5)
            continue
        receipt = read_receipt(receipt_path)
        if receipt["status"] == "ready":
            break
        if receipt["status"] in {"deleted", "already_absent", "rejected", "cleanup_unconfirmed", "deletion_requested", "deleting"}:
            raise RuntimeError("Baseline lifecycle closed before scoring")
        if time.monotonic() > end:
            raise TimeoutError("Baseline still not ready; inspect its lifecycle job")
        time.sleep(20)
    extra = ["--serving", "managed", "--deployment-receipt", str(receipt_path)]
    for pack in PACKS:
        evaluate(pack, "base", "gpt-oss-20b", "10", receipt["name"], extra)
        enabled()
    preflight_sweeps(receipt_path, receipt)
    for pack in ("a-code", "b-code"):
        evaluate(pack, "base", "gpt-oss-20b", "10", receipt["name"], [*extra, "--sweep"])
    from fsi_ft.evaluate import canonical_hash
    from labs.lab01.evaluate import receipt_identity
    save(ROOT / "evidence/lab01/baseline-complete.json", {"at": stamp(), "deployment": receipt["name"],
         "baseline_incarnation_sha256": canonical_hash(receipt_identity(receipt, receipt["name"])),
         "packs": list(PACKS), "coding_sweeps": ["a-code", "b-code"], "ready_for_owner_cleanup": True,
         "admissions": "not_requested"})


if __name__ == "__main__":
    main()
