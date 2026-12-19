"""Offline serving usage and list-price estimates from this run's receipts."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re

from fsi_ft.evaluate import percentile
from labs.lab00.run_cloud import enabled, save, stamp
from labs.lab04.run_cloud import digest

ROOT = Path(__file__).resolve().parents[2]
CONTRACT_FIELDS = ("deployment", "model", "version", "dataset_sha256", "prompt_sha256",
                   "grader_sha256", "options", "spec_sha256", "sample_count")


class Sources:
    def __init__(self, root):
        self.root = Path(root)
        self.hashes = {}

    def read(self, name, default=None):
        path = self.root / name
        if not path.exists():
            return default
        data = path.read_bytes()
        self.hashes[name] = hashlib.sha256(data).hexdigest()
        return json.loads(data)


def number(value, *, integer=False):
    return (type(value) is int if integer else type(value) in (int, float)) and math.isfinite(value) and value >= 0


def timestamp(value):
    if number(value):
        return float(value)
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.timestamp() if parsed.tzinfo is not None else None
    except ValueError:
        return None


def rate_card(sources, key, preparation, score=None, deployment=None):
    path = "evidence/lab04/prices.json" if key == "tuned" else "evidence/lab00/prices.json"
    book = sources.read(path, {})
    row = book.get("prices", {}).get(key) or {}
    fields = ("input_per_million", "output_per_million", "hosting_per_hour")
    valid = (book.get("currency") == "USD" and all(number(row.get(field)) for field in fields)
             and isinstance(row.get("as_of"), str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["as_of"])
             and isinstance(row.get("source"), str) and row["source"].startswith("https://"))
    if key == "tuned":
        # The existing rate card explicitly covers MAI Code Flash 1.1 only.
        model = preparation.get("model", {})
        valid = valid and row.get("verified") is True and model.get("model_id") == row.get("model_id", "MAI-Code-1.1-Flash")
        valid = valid and model.get("version") == row.get("model_version", "2026-09-15")
    elif score:
        remote = (deployment or {}).get("response", {})
        model = remote.get("properties", {}).get("model", {})
        valid = (valid and score.get("model") == row.get("model_id")
                 and score.get("version") == row.get("model_version")
                 and model.get("name") == score.get("model") and model.get("version") == score.get("version")
                 and remote.get("name") == score.get("deployment") and remote.get("sku", {}).get("name") == "GlobalStandard")
    return {"status": "dated_list_rate" if valid else "unavailable_or_scope_unverified", "evidence": path,
            "as_of": row.get("as_of"), "source": row.get("source"),
            **{field: row.get(field) if valid else None for field in fields},
            "assumption": "All input is priced at the uncached rate; cache-write surcharges and invoice adjustments are excluded."}


def inference(sources, public, local, key, job, outcome, preparation, intent, no_inference):
    score = sources.read(public + key + ".json")
    attempts = [p for p in (sources.root / local / "evaluations" / key).glob("*.json") if p.name != "contract.json"]
    rate = rate_card(sources, key, preparation, score, sources.read(public + "frontier-deployment.json"))
    if score is None:
        known_zero = no_inference and not attempts
        return {"status": "not_run" if known_zero else "unreported", "attempted_requests": 0 if known_zero else None,
                "reported_requests": 0, "request_errors": 0 if known_zero else None,
                "private_attempt_receipts": len(attempts), "prompt_tokens": 0 if known_zero else None,
                "completion_tokens": 0 if known_zero else None, "reported_prompt_tokens": 0,
                "reported_completion_tokens": 0, "missing_token_rows": 0 if known_zero else None,
                "latency_observations": 0, "latency_p50_seconds": None, "latency_p95_seconds": None,
                "inference_estimate_usd": 0.0 if known_zero else None,
                "reported_usage_estimate_usd": 0.0 if known_zero else None, "rate": rate}
    if no_inference:
        raise ValueError("A no-serving outcome contradicts an inference receipt")
    rows = score.get("rows")
    count = preparation.get("counts", {}).get("test")
    if (not isinstance(rows, list) or not number(count, integer=True) or count < 1
            or score.get("sample_count") != count or score.get("spec_sha256") != intent.get("spec_sha256")
            or score.get("dataset_sha256") != preparation.get("data_sha256", {}).get("test.jsonl")
            or key == "tuned" and score.get("model") != job.get("fine_tuned_model")):
        raise ValueError("Inference receipt is not bound to this run's frozen request contract")
    data_path = sources.root / "data/packs/mai-code-repair/test.jsonl"
    data = data_path.read_bytes()
    if hashlib.sha256(data).hexdigest() != score["dataset_sha256"]:
        raise ValueError("Frozen scoring input changed")
    records = {item["id"]: item for item in (json.loads(line) for line in data.decode("utf-8").splitlines())}
    ids = [row.get("id") for row in rows]
    if (len(set(ids)) != len(ids) or not set(ids).issubset(records)
            or score.get("complete") is True and len(rows) != count):
        raise ValueError("Inference receipt contains duplicate, foreign or missing completed cases")
    contract = {name: score[name] for name in CONTRACT_FIELDS}
    for row in rows:
        if (row.get("request_sha256") != digest({"messages": records[row["id"]]["messages"], **contract})
                or row.get("status") not in {"returned", "error"} or not isinstance(row.get("response"), dict)):
            raise ValueError("First-attempt receipt changed or has an unknown response state")
    sums, missing = {}, {}
    for field in ("prompt_tokens", "completion_tokens"):
        values = [row["response"].get(field) for row in rows]
        if any(value is not None and not number(value, integer=True) for value in values):
            raise ValueError("Invalid reported token count")
        sums[field] = sum(value for value in values if value is not None)
        missing[field] = sum(value is None for value in values)
    latencies = [row["response"].get("latency_seconds") for row in rows]
    if any(value is not None and not number(value) for value in latencies):
        raise ValueError("Invalid reported latency")
    measured = [value for value in latencies if value is not None]
    complete = score.get("complete") is True and len(rows) == count
    missing_rows = sum(any(row["response"].get(field) is None for field in sums) for row in rows)
    priced = rate["status"] == "dated_list_rate"
    subtotal = ((sums["prompt_tokens"] * rate["input_per_million"] +
                 sums["completion_tokens"] * rate["output_per_million"]) / 1e6) if priced else None
    return {"status": "complete" if complete else "partial", "attempted_requests": len(rows) if complete else None,
            "reported_requests": len(rows), "expected_requests": count,
            "request_errors": sum(row["status"] == "error" for row in rows),
            "private_attempt_receipts": len(attempts),
            **{field: sums[field] if complete and missing[field] == 0 else None for field in sums},
            **{"reported_" + field: value for field, value in sums.items()},
            **{"missing_" + field + "_rows": value for field, value in missing.items()},
            "missing_token_rows": missing_rows, "latency_observations": len(measured),
            "missing_latency_rows": len(rows) - len(measured),
            "latency_p50_seconds": percentile(measured, 50), "latency_p95_seconds": percentile(measured, 95),
            "inference_estimate_usd": subtotal if complete and missing_rows == 0 else None,
            "reported_usage_estimate_usd": subtotal, "rate": rate}


def hosting(sources, public, local, job, preparation, no_serving):
    journal = sources.read(local + "deployments.json")
    rows = (journal or {}).get("rows", [])
    rate = rate_card(sources, "tuned", preparation)
    if no_serving and rows:
        raise ValueError("No-serving outcome contradicts a deployment journal")
    if not rows:
        return {"status": "not_run" if no_serving else "unreported", "deployment_attempts": 0 if no_serving else None,
                "deployments": [], "hosting_estimate_usd": 0.0 if no_serving else None, "rate": rate}
    if not isinstance(rows, list) or journal.get("context_sha256") != preparation.get("context_sha256"):
        raise ValueError("Deployment journal belongs to another environment")
    values = []
    for row in rows:
        name = row.get("name", "")
        if (not re.fullmatch(r"fsi-lab04-tuned-[a-z0-9-]+", name)
                or not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,63}", row.get("sku", ""))
                or row.get("model") != job.get("fine_tuned_model")):
            raise ValueError("Unowned deployment in serving accounting")
        receipt = sources.read(public + "deployment-" + name + "-cleanup.json", {})
        inventory = receipt.get("inventory_confirmation", receipt.get("inventory", {}))
        listed = inventory.get("response", {}).get("value")
        confirmed = (row.get("status") in {"deleted", "already_absent", "rejected"}
                     and receipt.get("name") == name and receipt.get("status") in {"deleted", "already_absent"}
                     and inventory.get("status_code") == 200 and isinstance(listed, list)
                     and not inventory.get("response", {}).get("nextLink")
                     and all(item.get("name") != name for item in listed))
        start = timestamp(row.get("started_epoch", row.get("started_at")))
        end = timestamp(receipt.get("at")) if confirmed else None
        duration = end - start if start is not None and end is not None and end >= start else None
        rejected = (row.get("put_outcome") == "rejected" and confirmed
                    and receipt.get("status") == "already_absent" and not row.get("ready_at"))
        estimate = 0.0 if rejected else duration / 3600 * rate["hosting_per_hour"] if (
            duration is not None and rate["status"] == "dated_list_rate") else None
        values.append({"name": name, "sku": row.get("sku"), "status": "rejected_and_absent" if rejected else
                       "confirmed_absent" if confirmed else "cleanup_unconfirmed",
                       "intent_epoch": start, "confirmed_absent_epoch": end,
                       "intent_to_absence_seconds": duration, "hosting_estimate_usd": estimate,
                       "lifetime_basis": "Intent to inventory-confirmed absence includes provisioning, idle and deletion time; not billed hosting duration."})
    known = all(row["hosting_estimate_usd"] is not None for row in values)
    return {"status": "estimated" if known else "partial", "deployment_attempts": len(rows), "deployments": values,
            "hosting_estimate_usd": sum(row["hosting_estimate_usd"] for row in values) if known else None, "rate": rate}


def build(root=ROOT, run_key="t75"):
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,24}", run_key):
        raise ValueError("Invalid run key")
    sources = Sources(root)
    public, local = "evidence/lab04/" + run_key + "/", "outputs/lab04/" + run_key + "/"
    job = sources.read(public + "training-status.json", {})
    outcome = sources.read(public + "serving-outcome.json", {})
    preparation = sources.read(public + "preparation.json", {})
    intent = sources.read(public + "intent.json", {})
    if not job.get("id") or outcome.get("job_id") != job["id"]:
        raise ValueError("Serving and training receipts do not identify the same job")
    no_serving = (outcome.get("status") == "no_final_model" and not job.get("fine_tuned_model")
                  and job.get("status") in {"succeeded", "failed", "cancelled"}
                  and outcome.get("deployment_attempts") == 0)
    attempts = outcome.get("attempts")
    no_inference = no_serving or (outcome.get("status") == "all_advertised_tuned_skus_rejected_or_unready"
        and bool(attempts) and isinstance(attempts, list) and all(row.get("ready") is False for row in attempts)
        and outcome.get("final_model") == job.get("fine_tuned_model") and bool(job.get("fine_tuned_model")))
    inference_runs = {key: inference(sources, public, local, key, job, outcome, preparation, intent, no_inference)
                      for key in ("tuned", "frontier")}
    deployment_cost = hosting(sources, public, local, job, preparation, no_serving)
    costs = [inference_runs[key]["inference_estimate_usd"] for key in inference_runs] + [deployment_cost["hosting_estimate_usd"]]
    return {"schema_version": 1, "at": stamp(), "job_id": job["id"], "training_status": job.get("status"),
            "serving_status": outcome.get("status"), "currency": "USD", "inference": inference_runs,
            "owned_hosting": deployment_cost,
            "serving_estimate_usd": sum(costs) if all(value is not None for value in costs) else None,
            "status": "proven_no_serving_operations" if no_serving and all(value == 0 for value in costs) else
                      "estimated" if all(value is not None for value in costs) else "partial_or_unreported",
            "sources_sha256": sources.hashes,
            "limitations": ["Offline first-attempt receipts only. No inference calls, resampling or cloud inventory calls were made.",
                "Missing token usage or unconfirmed deployment lifetimes are unknown, never zero.",
                "All monetary values are dated list-price estimates, not invoices. Training is accounted for separately.",
                "Hosting estimates apply the recorded MAI 1.1 rate to elapsed owned-deployment time; SKU billing, rounding and discounts remain unverified.",
                "Latency uses reported response observations with linear-interpolated percentiles; failed requests with no latency are excluded."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-key", default="t75")
    args = parser.parse_args()
    enabled()
    result = build(run_key=args.run_key)
    save(ROOT / "evidence/lab04" / args.run_key / "serving-accounting.json", result)
    print(json.dumps({"ok": True, "status": result["status"], "serving_estimate_usd": result["serving_estimate_usd"]}))


if __name__ == "__main__":
    main()
