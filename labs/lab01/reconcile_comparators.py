"""Offline comparator-only reconciliation. Never performs model inference.

Compare frozen rows, saved requests/responses, deployment inventory, rate cards
and durable allowance ledgers before rescoring. The result certifies comparator
progress only; it cannot certify a paired base/tuned evidence pack.
"""
from __future__ import annotations

from fsi_ft.artifacts import read_json, resolve_json, json_exists, content_sha256, compress_json

import argparse
from collections import Counter
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
from types import SimpleNamespace

from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save, stamp
from labs.lab01 import evaluate as ev

ROOT = ev.ROOT
ROLES = ("frontier", "oss120b")
USAGE_KEYS = ("prompt_tokens", "completion_tokens", "total_tokens")
RESPONSE_KEYS = ("output", *USAGE_KEYS, "latency_seconds", "request_id", "response_id", "model_reported", "finish_reason")


def money(response, price) -> Decimal:
    for key in USAGE_KEYS:
        if type(response.get(key)) is not int or response[key] < 0:
            raise ValueError("Every retained comparator response must have nonnegative integer usage")
    if response["total_tokens"] != response["prompt_tokens"] + response["completion_tokens"]:
        raise ValueError("Response total usage differs from input plus output")
    return (Decimal(response["prompt_tokens"]) * Decimal(str(price["input_per_million"])) +
            Decimal(response["completion_tokens"]) * Decimal(str(price["output_per_million"]))) / Decimal(1_000_000)


def close(a, b):
    return math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-9)


def reconcile(pack: str, role: str, proof: dict, price: dict, *, endpoint_sha256: str, rescore=False) -> dict:
    _, directory = ev.locations(pack)
    run_path = directory / "runs" / f"{role}.json"
    before_hash = content_sha256(run_path)
    run = read_json(run_path)
    ev.validate_frozen_run(run, pack)
    rows = run["rows"]
    counts = Counter(row["split"] for row in rows)
    if counts != {"val": 100, "test": 300, "realistic": 20}:
        raise ValueError(f"{pack}/{role} must contain precisely 100 validation, 300 test and 20 realistic rows")
    contract = run["contract"]
    if contract["endpoint_sha256"] != endpoint_sha256:
        raise ValueError("Run endpoint differs from the configured project")
    expected_incarnation = canonical_hash(proof["account_sha256"] + ":" + proof["created_at"])
    if (contract["deployment"] != proof["name"] or contract["model_id"] != proof["model"]["name"] or
        contract["model_version"] != proof["model"]["version"] or contract["incarnation_sha256"] != expected_incarnation):
        raise ValueError("Run deployment identity differs from saved ARM inventory")
    local = ROOT / "outputs/pattern-evaluation" / pack / role
    local_contract = read_json(local / "contract.json")
    for field in ("pack", "deployment", "model_id", "model_version", "incarnation_sha256", "endpoint_sha256", "options", "frozen_hashes", "taxonomy_hashes"):
        if contract[field] != local_contract[field]:
            raise ValueError(f"Saved cache contract differs in {field}")
    row_by_hash = {row["request_sha256"]: row for row in rows}
    cached = {}
    cache_hashes = {}
    cached_cost = Decimal(0)
    cached_usage = Counter()
    for path in sorted((local / "responses").glob("*.json")):
        envelope = read_json(path)
        if canonical_hash(envelope["contract"]) != path.stem:
            raise ValueError("Cache filename is not the hash of its actual request")
        request = envelope["contract"]
        for field in ("deployment", "model_id", "model_version", "incarnation_sha256", "endpoint_sha256", "options"):
            if request[field] != contract[field]:
                raise ValueError(f"Response cache mixes inference contracts: {field}")
        response = envelope["response"]
        response_cost = money(response, price)
        cached_cost += response_cost
        cached_usage.update({key: response[key] for key in USAGE_KEYS})
        cached[path.stem] = {"response": response, "cost": response_cost}
        cache_hashes[path.stem] = hash_file(path)
    for row in rows:
        item = cached.get(row["request_sha256"])
        if item is None:
            raise ValueError("A scored row has no saved response")
        response = item["response"]
        if any(row.get(key) != response.get(key) for key in RESPONSE_KEYS):
            raise ValueError("Run output/usage differs from its actual cached response")
    ledger_path = local / "budget.json"
    ledger_hash = hash_file(ledger_path)
    ledger = read_json(ledger_path)
    if any(ledger["rates"][key] != price[key] for key in ("input_per_million", "output_per_million")):
        raise ValueError("Guard and published rate card differ")
    settled_cost = Decimal(0)
    unresolved_cost = Decimal(0)
    status_counts = Counter()
    seen_attempts = set()
    reconciled_successes = set()
    for attempt in ledger["attempts"]:
        if attempt["id"] in seen_attempts:
            raise ValueError("Budget attempt IDs are not unique")
        seen_attempts.add(attempt["id"])
        status_counts[attempt["status"]] += 1
        charged = Decimal(str(attempt["charged_usd"]))
        reserved = Decimal(str(attempt["reserved_usd"]))
        if not charged.is_finite() or not reserved.is_finite() or charged < 0 or reserved < 0 or charged > reserved + Decimal("0.000000001"):
            raise ValueError("Invalid budget charge/reservation")
        if attempt["status"] in {"response_saved", "imported_cached_response"}:
            item = cached.get(attempt["request_sha256"])
            if item is None or not close(charged, item["cost"]):
                raise ValueError("Settled budget cost lacks matching cached usage")
            if attempt["status"] == "response_saved" and item["response"].get("_budget_attempt_id") != attempt["id"]:
                raise ValueError("Saved response and settled budget attempt IDs differ")
            settled_cost += charged
            reconciled_successes.add(attempt["request_sha256"])
        elif attempt["status"] == "reserved_before_dispatch":
            if not close(charged, reserved):
                raise ValueError("Unresolved attempts must retain their full reservation")
            unresolved_cost += charged
        else:
            raise ValueError(f"Unknown budget status {attempt['status']}")
    if reconciled_successes != set(cached):
        raise ValueError("Some cached responses are absent from the cost ledger")
    if not close(settled_cost, cached_cost):
        raise ValueError("Budget settled total double counts or omits cached usage")
    charged_total = settled_cost + unresolved_cost
    maximum = Decimal(str(ledger["limit_usd"]))
    if charged_total > maximum + Decimal("0.000000001"):
        raise ValueError("Guard ledger exceeds its allowance")
    usage = {split: {key: sum(row[key] for row in rows if row["split"] == split) for key in USAGE_KEYS} for split in counts}
    for split, values in usage.items():
        telemetry = run["telemetry"][split]
        if any(telemetry[key] != value for key, value in values.items()):
            raise ValueError("Saved telemetry does not match response usage")
        expected_cost = sum((money(row, price) for row in rows if row["split"] == split), Decimal(0))
        if not close(telemetry["cost"]["token_usd"], expected_cost):
            raise ValueError("Saved token estimate differs from actual retained usage")
    if rescore:
        ev.rescore_run(SimpleNamespace(pack=pack, key=role))
        run = read_json(run_path)
        ev.validate_frozen_run(run, pack)
    if run["scoring_code_sha256"] != ev.SCORING_CODE_SHA256:
        raise ValueError("Run uses an earlier scorer; rerun reconciliation with --rescore")
    if hash_file(ledger_path) != ledger_hash or any(hash_file(local / "responses" / f"{digest}.json") != value for digest, value in cache_hashes.items()):
        raise ValueError("Source responses or budget ledger changed during offline reconciliation")
    primary = "field_f1" if run["kind"] == "extract" else "accuracy"
    return {"pack": pack, "role": role, "status": "COMPARATOR_VERIFIED", "run_file": run_path.relative_to(ROOT).as_posix(),
            "run_sha256_before_rescore": before_hash, "run_sha256": content_sha256(run_path),
            "deployment": contract["deployment"], "model_id": contract["model_id"], "model_version": contract["model_version"],
            "counts": dict(counts), "rows": len(rows), "data_sha256": run["data_sha256"],
            "frozen_split_sha256": {key: contract["frozen_hashes"][key + ".jsonl"] for key in counts},
            "scoring_code_sha256": run["scoring_code_sha256"], "rescored_at": run.get("rescored_at"),
            "request_set_sha256": canonical_hash(sorted(row_by_hash)), "cached_response_files": len(cached),
            "cache_set_sha256": canonical_hash(cache_hashes), "cache_files_sha256": cache_hashes,
            "unused_cached_responses": len(set(cached) - set(row_by_hash)),
            "usage_by_split": usage, "unique_cached_usage": dict(cached_usage),
            "cost": {"successful_inference_estimate_usd": float(cached_cost),
                     "unresolved_attempt_reservations_usd": float(unresolved_cost),
                     "charged_or_reserved_usd": float(charged_total), "limit_usd": float(maximum),
                     "remaining_guard_allowance_usd": float(maximum - charged_total),
                     "attempts": len(ledger["attempts"]), "attempt_status_counts": dict(status_counts),
                     "ledger_sha256": ledger_hash, "rate_card": price,
                     "note": "Retail estimate, not invoice. Unresolved reservations are conservative ceilings, not proof of charges."},
            "quality_snapshot": {"metric": primary, "synthetic_test": run["metrics"]["test"][primary],
                                 "realistic_not_human_gold": run["metrics"]["realistic"][primary]},
            "rescore_made_inference_calls": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rescore", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/lab01/comparator-progress.json")
    args = parser.parse_args()
    enabled()
    inventory_path = ROOT / "evidence/lab01/comparator-deployments.json"
    prices_path = ROOT / "evidence/lab00/prices.json"
    inventory = read_json(inventory_path)
    prices = read_json(prices_path)["prices"]
    cfg = Settings.load(ROOT / ".env")
    if any(item["account_sha256"] != hashlib.sha256(cfg.account_resource_id.encode()).hexdigest()
           for item in inventory["deployments"].values()):
        raise ValueError("Saved comparator inventory belongs to another configured account")
    runs = []
    for pack in ev.PACKS:
        for role in ROLES:
            result = reconcile(pack, role, inventory["deployments"][role], prices[role],
                               endpoint_sha256=canonical_hash(cfg.openai_endpoint), rescore=args.rescore)
            runs.append(result)
            print(json.dumps({"pack": pack, "role": role, "rows": result["rows"], "usage_cost_usd": result["cost"]["successful_inference_estimate_usd"], "held_usd": result["cost"]["charged_or_reserved_usd"]}), flush=True)
    by_role = {}
    for role in ROLES:
        selected = [run for run in runs if run["role"] == role]
        by_role[role] = {"runs": len(selected), "rows": sum(run["rows"] for run in selected),
            **{key: sum(run["unique_cached_usage"][key] for run in selected) for key in USAGE_KEYS},
            **{key: sum(run["cost"][key] for run in selected) for key in ("successful_inference_estimate_usd", "unresolved_attempt_reservations_usd", "charged_or_reserved_usd", "limit_usd")}}
    totals = {key: sum(value[key] for value in by_role.values()) for key in next(iter(by_role.values()))}
    report = {"schema_version": 1, "created_at": stamp(), "owner_task": "T33", "status": "COMPARATOR_ONLY_PROGRESS",
        "comparator_runs_complete": len(runs), "comparator_runs_required": 8,
        "paired_evidence": {"status": "INCOMPLETE", "complete": 0, "required": 4,
            "reason": "This receipt proves comparator-only runs. It does not contain untuned 20b/tuned pairing, SFT completion, or finished before/after packs."},
        "training_use": "Evaluation comparators only. No comparator output was used as training data by this reconciliation.",
        "inference_calls_made": 0, "rescore_requested": args.rescore, "inventory_sha256": hash_file(inventory_path),
        "execution_jobs": {"frontier": "J219", "oss120b": "J227"},
        "prices_sha256": hash_file(prices_path), "totals_by_role": by_role, "totals": totals, "runs": runs,
        "accounting_limits": ["Known successful usage and guarded unresolved attempts are reconciled for these eight run keys.",
            "Cancelled attempts before durable guards existed, including any unrecorded J214 requests, remain outside these totals; retain the owner's separate allowance.",
            "Deployment hosting, training, baseline GPU operations and other tasks are outside these comparator totals."]}
    save(args.output, report)
    print(json.dumps({"output": args.output.relative_to(ROOT).as_posix(), "totals": totals, "paired_evidence": report["paired_evidence"]}), flush=True)


if __name__ == "__main__":
    main()
