r"""Reproduce T72's known inference subtotal and deleted-GPU lifetime estimate.

Offline only. Run from the repository root with:
    .venv\Scripts\python.exe -m labs.lab00.reconcile_run2_cost

Unreported usage and unlogged SDK retries are unknown additions, never zero.
This receipt excludes historical training and the existing T21 hosting charge.
"""
from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from fsi_ft.artifacts import read_bytes

from .run_cloud import save

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence/lab00"
RUN2 = EVIDENCE / "run2"
MILLION = Decimal(1_000_000)


def completed_usage(attempts, input_rate, output_rate):
    """Price only returned nonnegative integer usage; report all missing fields."""
    counts = {key: 0 for key in ("prompt_tokens", "completion_tokens", "total_tokens")}
    missing = {key: 0 for key in counts}
    incomplete = 0
    completed = 0
    for attempt in attempts:
        raw = attempt.get("raw_response")
        if isinstance(raw, dict):
            completed += 1
        usage = (raw or {}).get("usage") or {}
        valid = {}
        for key in counts:
            value = usage.get(key)
            valid[key] = type(value) is int and value >= 0
            if valid[key]:
                counts[key] += value
            else:
                missing[key] += 1
        if all(valid.values()) and usage["total_tokens"] != usage["prompt_tokens"] + usage["completion_tokens"]:
            raise ValueError("Returned token total differs from input plus output")
        incomplete += not all(valid.values())
    known = (Decimal(counts["prompt_tokens"]) * input_rate +
             Decimal(counts["completion_tokens"]) * output_rate) / MILLION
    return {"captured_model_attempts": len(attempts), "completed_responses": completed,
            "returned_usage_totals": counts, "unknown_usage_attempts": incomplete,
            "missing_usage_fields": missing,
            "known_returned_inference_usd": float(known)}, known


def reconcile():
    sources = {}

    def read(relative):
        path = EVIDENCE / relative
        # The receipt binds original JSON bytes, irrespective of gzip storage.
        contents = read_bytes(path)
        sources[path.relative_to(ROOT).as_posix()] = hashlib.sha256(contents).hexdigest()
        return json.loads(contents)

    receipt = read("run2/managed-base-deployment.json")
    if receipt.get("status") not in {"deleted", "already_absent"}:
        raise ValueError("Confirm terminal GPU deletion before cost reconciliation")
    rates = read("prices.json")["prices"]["tuned"]
    input_rate = Decimal(str(rates["input_per_million"]))
    output_rate = Decimal(str(rates["output_per_million"]))
    if (input_rate, output_rate) != (Decimal("0.07"), Decimal("0.30")):
        raise ValueError("The dated T72 inference rate card changed; reconcile explicitly")
    historical_gpu = read("managed-base-cost.json")  # rate provenance only
    gpu_rate = Decimal(str(historical_gpu["usd_per_gpu_hour"]))
    if gpu_rate != Decimal("3.95"):
        raise ValueError("The dated T72 GPU rate changed; reconcile explicitly")

    operations, known_inference = {}, Decimal(0)
    for mode in ("original", "low", "schema"):
        captured = read(f"diagnosis/{mode}-settings-responses.json")["responses"]
        if len(captured) != 44:
            raise ValueError(f"Expected all 44 {mode} diagnostic responses")
        values, amount = completed_usage(captured, input_rate, output_rate)
        values.update(sdk_max_retries=2, unlogged_sdk_retries_possible=True,
                      total_inference_usd=None,
                      limitation="Only returned completions were captured; hidden SDK resampling and unreported usage cannot be ruled out.")
        operations[f"diagnostic_{mode}"] = values
        known_inference += amount

    for name, relative, expected, sdk_retries in (
        ("superseded_preliminary_tuned", "run2/pre-sdk-audit/tuned-responses.json", 382, [2, 5]),
        ("final_audited_tuned", "run2/tuned-responses.json", 372, 0),
    ):
        captured = read(relative)
        attempts = [a for item in captured for a in item["attempts"]]
        if len(captured) != 300 or len(attempts) != expected:
            raise ValueError(f"Unexpected completeness/count for {name}")
        values, amount = completed_usage(attempts, input_rate, output_rate)
        rejections = [event for a in attempts for event in a.get("transport_rejections", [])]
        if sdk_retries == 0 and any(a["contract"]["transport_policy"]["sdk_max_retries"] != 0 for a in attempts):
            raise ValueError("Audited tuned capture contains SDK retries")
        values.update(sdk_max_retries=sdk_retries, unlogged_sdk_retries_possible=sdk_retries != 0,
                      captured_transport_rejections=len(rejections),
                      rejected_request_usage_status=("not fully captured; see unknown_additions" if sdk_retries != 0
                                                     else "unreported" if rejections else "none recorded"),
                      rejected_request_usage=None if rejections or sdk_retries != 0 else "not applicable")
        complete = sdk_retries == 0 and not rejections and not values["unknown_usage_attempts"]
        values["returned_usage_coverage"] = "all journalled attempts" if complete else "partial or unverified"
        values["total_inference_usd"] = float(amount) if complete else None
        operations[name] = values
        known_inference += amount

    unsupported = read("diagnosis/none-settings-error.json")
    history = read("run2/pre-sdk-audit/operation-events.json")
    if unsupported.get("status_code") != 400 or "HTTP429" not in history.get("latency_limit", ""):
        raise ValueError("Expected HTTP400 and preliminary HTTP429 provenance is absent")
    unknown = [
        {"operation": "reasoning_effort=none diagnostic", "status_code": 400,
         "source": "evidence/lab00/diagnosis/none-settings-error.json",
         "exact_request_count": None, "token_usage": None, "estimated_usd": None,
         "reason": "Rejected request returned no usage; the error receipt is not a complete HTTP attempt journal."},
        {"operation": "preliminary tuned J524 interruption", "status_code": 429,
         "source": "evidence/lab00/run2/pre-sdk-audit/operation-events.json",
         "exact_request_count": None, "token_usage": None, "estimated_usd": None,
         "reason": "Rejected requests returned no usage; SDK retries within preliminary calls were not individually logged."},
        {"operation": "original/low/schema diagnostics and preliminary tuned SDK retries",
         "exact_request_count": None, "token_usage": None, "estimated_usd": None,
         "reason": "Hidden resampling cannot be excluded. Known returned usage is a subtotal, not a complete inference bill."},
    ]

    base_captures = read("run2/base-responses.json")
    base_attempts = [a for item in base_captures for a in item["attempts"]]
    if len(base_captures) != 300 or not base_attempts:
        raise ValueError("Expected complete 300-item Managed Compute capture")
    for attempt in base_attempts:
        contract = attempt["contract"]
        incarnation = contract["incarnation"]
        if contract["deployment"] != receipt["name"] or any(
            incarnation[key] != receipt[key] for key in
            ("name", "account_sha256", "created_at", "create_requested_at", "accepted_at", "request")
        ):
            raise ValueError("GPU receipt does not match the scored deployment incarnation")
    created = datetime.fromisoformat(receipt["create_requested_at"])
    deleted = datetime.fromisoformat(receipt["deleted_at"])
    count = receipt["accelerators_per_instance"]
    if not created.tzinfo or not deleted.tzinfo or deleted < created or type(count) is not int or count != 1:
        raise ValueError("Invalid one-A100 lifetime receipt")
    duration = deleted - created
    seconds = Decimal(duration.days * 86400 + duration.seconds) + Decimal(duration.microseconds) / Decimal(1_000_000)
    hours = seconds / Decimal(3600)
    gpu_estimate = hours * count * gpu_rate
    base_rejections = sum(len(a.get("transport_rejections", [])) for a in base_attempts)
    result = {
        "schema_version": 1, "created_at": datetime.now(UTC).isoformat(), "currency": "USD",
        "scope": "T72 diagnostic calls, both preliminary and final tuned captures, and the new baseline GPU lifetime. Retail estimates, not invoice charges.",
        "inference_rate_card": {key: rates[key] for key in ("input_per_million", "output_per_million", "source", "as_of", "status")},
        "inference_operations": operations,
        "known_returned_inference_subtotal_usd": float(known_inference),
        "unknown_additions": unknown, "complete_inference_total_usd": None,
        "gpu_lifetime": {"deployment": receipt["name"], "deletion_status": receipt["status"],
            "window_start": receipt["create_requested_at"], "window_end": receipt["deleted_at"],
            "gpu_count": count, "gpu_family": "A100_80GB", "duration_hours": float(hours),
            "usd_per_gpu_hour": float(gpu_rate), "estimated_usd": float(gpu_estimate),
            "source": historical_gpu["source"], "rate_as_of": historical_gpu["as_of"],
            "base_captured_model_attempts": len(base_attempts), "base_captured_transport_rejections": base_rejections,
            "token_pricing": "not applicable; dedicated GPU lifetime is priced once, including provisioning, inference and idle time",
            "actual_billed_usd": None, "limitation": "Wall-clock lifetime estimate; invoiced duration, billing granularity and charge remain unverified."},
        "known_inference_plus_gpu_estimate_usd": float(known_inference + gpu_estimate),
        "complete_t72_total_usd": None,
        "excluded": {"original_training": "Historical run 1 charge; no new training in T72.",
            "existing_tuned_hosting": "Existing T21-owned hosting is tracked separately, not charged again here.",
            "report_planned_24h_allocation": "The report's USD 7.20 planned 24-hour hosting allocation is a comparison scenario, not a new T72 charge."},
        "source_sha256": sources,
        "generator": "labs/lab00/reconcile_run2_cost.py",
        "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "reproduce": ".venv\\Scripts\\python.exe -m labs.lab00.reconcile_run2_cost",
    }
    save(RUN2 / "cost-reconciliation.json", result)
    print(json.dumps({key: result[key] for key in (
        "known_returned_inference_subtotal_usd", "gpu_lifetime", "known_inference_plus_gpu_estimate_usd", "complete_t72_total_usd")}, indent=2))
    return result


if __name__ == "__main__":
    reconcile()
