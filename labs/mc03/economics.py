"""MC-3 list-price scenarios and evidence-only package Pareto comparisons.

No billing APIs or Azure credentials are used. Rates come from committed public
Retail Prices API responses; a listed meter is not proof of deployment access.
Sources: https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices
https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview
https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

from labs.lab05.serving_costs import GpuRate, TokenRate, managed_compute_cost, serverless_cost

RETAIL_API = "https://prices.azure.com/api/retail/prices"
DEFAULT_SCENARIO = {
    "items": 100_000,
    "input_tokens_per_item": 1500,
    "output_tokens_per_item": 150,
    "mc_hosted_hours": 730,
    "mc_service_hours": 730,
    "oss20b_hosted_hours": 730,
    "mai_hosted_hours": 730,
    "gpus_per_instance": 2,
    "instances": 1,
    "gpu_scope": "global",
    "mc_items_per_instance_second": None,
    "throughput_source": None,
    "acceptance_rates": {"managed_compute": None, "oss20b": None, "mai": None},
}


def _number(value: Any, name: str, *, positive: bool = False) -> float:
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or value < 0 or (positive and value == 0)):
        raise ValueError(f"{name} must be a finite {'positive' if positive else 'nonnegative'} number")
    return float(value)


def normalize_retail_rate(item: dict, dimension: str) -> float:
    """Normalize an exact retail meter to USD/million tokens or USD/hour.

    Reject unknown units instead of silently making a 1,000-fold price error.
    Snapshots without currencyCode were collected with the API's USD default.
    """
    if item.get("currencyCode", "USD") != "USD" or item.get("type") != "Consumption":
        raise ValueError("Only USD Consumption meters are supported")
    price = _number(item.get("retailPrice"), "retailPrice")
    unit = item.get("unitOfMeasure")
    factors = {"1K": 1000, "1M": 1} if dimension == "tokens" else {"1 Hour": 1, "1/Hour": 1}
    if dimension not in {"tokens", "hours"} or unit not in factors:
        raise ValueError(f"Unsupported {dimension} unit: {unit!r}")
    return price * factors[unit]


def _snapshot(root: Path, relative: str) -> tuple[dict, dict]:
    path = root / relative
    raw = path.read_bytes()
    value = json.loads(raw)
    return value, {
        "path": relative, "sha256": hashlib.sha256(raw).hexdigest(),
        "retrieved_at": value.get("checked_at", value.get("retrieved_utc")),
        "source_url": RETAIL_API, "currency": "USD", "region": "eastus2",
    }


def _meter(items: list[dict], name: str, product: str, dimension: str, source: dict) -> dict:
    matches = [item for item in items if item.get("meterName") == name
               and item.get("productName") == product
               and item.get("armRegionName", source["region"]) == source["region"]]
    if len(matches) != 1:
        raise ValueError(f"Expected one exact meter {name!r}; found {len(matches)}")
    item = matches[0]
    return {
        **source, "meter_name": name, "product_name": product,
        "effective_start": item["effectiveStartDate"],
        "listed_price": item["retailPrice"], "listed_unit": item["unitOfMeasure"],
        "rate": normalize_retail_rate(item, dimension),
        "rate_unit": "USD per million tokens" if dimension == "tokens" else "USD per hour",
    }


def load_default_rates(repo_root: Path | str | None = None) -> dict:
    """Load dated raw Retail API snapshots, keeping exact meter provenance.

    OSS20b's older meters do not say Global in their names. This is the same
    planning mapping retained in evidence/lab00/prices.json; it is not billing
    reconciliation. The two unexplained Managed Compute Hosting meters are
    disclosed, not silently added to or substituted for the GPU-hour model.
    """
    root = Path(repo_root) if repo_root is not None else Path(__file__).resolve().parents[2]
    gpu, gpu_source = _snapshot(root, "evidence/v2/hc1/prices.json")
    oss, oss_source = _snapshot(root, "evidence/v2/hc1/training_prices.json")
    mai, mai_source = _snapshot(root, "evidence/v2/mai/retail-prices.json")
    gpu_items = gpu["queries"]["productName eq 'Managed Compute'"]["items"]
    region = oss["regions"]["eastus2"]
    if region["error"]:
        raise ValueError("OSS rate snapshot reports an incomplete query")
    oss_items = region["watched"]
    mai_items = mai["items"]
    meters = {
        "gpu_global": _meter(gpu_items, "Mngd H100_80GB Gl", "Managed Compute", "hours", gpu_source),
        "gpu_data_zone": _meter(gpu_items, "Mngd H100_80GB Dz", "Managed Compute", "hours", gpu_source),
        "oss_input": _meter(oss_items, "GPT-OSS-20b-IN-FT Tokens", "Azure OpenAI OSS Models", "tokens", oss_source),
        "oss_output": _meter(oss_items, "GPT-OSS-20b-Out-FT Tokens", "Azure OpenAI OSS Models", "tokens", oss_source),
        "oss_hosting": _meter(oss_items, "OSS-20b FT Deployment Hosting Unit", "Azure OpenAI OSS Models", "hours", oss_source),
        "mai_input": _meter(mai_items, "MAI code flash 11 Inp FT Gl 1M Tokens", "MAI Models", "tokens", mai_source),
        "mai_output": _meter(mai_items, "MAI code flash 11 Opt FT Gl 1M Tokens", "MAI Models", "tokens", mai_source),
        "mai_hosting": _meter(mai_items, "MAI code flash 11 FT host Gl Unit", "MAI Models", "hours", mai_source),
    }
    return {
        "currency": "USD", "status": "dated_public_list_price_estimate",
        "managed_compute": {"global": meters["gpu_global"]["rate"], "data_zone": meters["gpu_data_zone"]["rate"]},
        "oss20b": {"input_per_million": meters["oss_input"]["rate"], "output_per_million": meters["oss_output"]["rate"], "hosting_per_hour": meters["oss_hosting"]["rate"]},
        "mai": {"input_per_million": meters["mai_input"]["rate"], "output_per_million": meters["mai_output"]["rate"], "hosting_per_hour": meters["mai_hosting"]["rate"]},
        "meters": meters,
        "limitations": [
            "List-price scenario, not an invoice, quote, or proof of access or capacity.",
            "OSS20b tier mapping is a planning assumption: these older meter names omit Global; separate regional and Data Zone meters cost more.",
            "Managed Compute is modeled by GPU-hours. Unexplained Mngd Hosting Gl / Mangd Hosting DZ meters are not included; applicability remains UNVERIFIED.",
            "Training, networking, storage, Content Safety and hosted agent infrastructure are outside this serving-only estimate.",
        ],
    }


def linear_break_even(left_fixed: float, left_per_item: float, right_fixed: float,
                      right_per_item: float) -> dict:
    """Compare two fixed + per-item cost lines over nonnegative volumes."""
    values = [left_fixed, left_per_item, right_fixed, right_per_item]
    for value in values:
        _number(value, "cost component")
    fixed = left_fixed - right_fixed
    slope = left_per_item - right_per_item
    if slope == 0:
        return {"status": "equal_at_all_volumes" if fixed == 0 else "no_crossing",
                "items": None, "cheaper": "equal" if fixed == 0 else ("left" if fixed < 0 else "right")}
    crossing = -fixed / slope
    if crossing < 0:
        return {"status": "no_nonnegative_crossing", "items": None,
                "cheaper": "left" if fixed < 0 else "right"}
    return {"status": "equal_at_zero" if crossing == 0 else "positive_crossing",
            "items": crossing,
            "cheaper_below": None if crossing == 0 else ("left" if fixed < 0 else "right"),
            "cheaper_above": "left" if slope < 0 else "right"}


def compare_scenario(rates: dict, scenario: dict | None = None) -> dict:
    """Price a declared workload, including idle hours; never infer equal quality.

    Throughput, when supplied, must be measured per instance at the intended
    workload/concurrency. Feasibility is unknown without it. A break-even that
    exceeds fixed capacity remains mathematical only; autoscaling is not implied.
    """
    if scenario is not None and not isinstance(scenario, dict):
        raise ValueError("scenario must be a JSON object")
    given = scenario or {}
    unknown = set(given) - set(DEFAULT_SCENARIO)
    if unknown:
        raise ValueError(f"Unknown scenario keys: {sorted(unknown)}")
    config = {**DEFAULT_SCENARIO, **given}
    if not isinstance(given.get("acceptance_rates", {}), dict):
        raise ValueError("acceptance_rates must be an object")
    config["acceptance_rates"] = {**DEFAULT_SCENARIO["acceptance_rates"], **given.get("acceptance_rates", {})}
    for key in ("items", "input_tokens_per_item", "output_tokens_per_item", "mc_hosted_hours",
                "mc_service_hours", "oss20b_hosted_hours", "mai_hosted_hours"):
        _number(config[key], key)
    for key in ("gpus_per_instance", "instances"):
        if isinstance(config[key], bool) or not isinstance(config[key], int) or config[key] < 1:
            raise ValueError(f"{key} must be a positive integer")
    if config["mc_service_hours"] > config["mc_hosted_hours"]:
        raise ValueError("mc_service_hours cannot exceed billed mc_hosted_hours")
    if config["items"] and any(config[key] == 0 for key in
                               ("mc_service_hours", "oss20b_hosted_hours", "mai_hosted_hours")):
        raise ValueError("Positive traffic requires a positive serving interval for every option")
    if config["gpu_scope"] not in {"global", "data_zone"}:
        raise ValueError("gpu_scope must be global or data_zone")
    if set(config["acceptance_rates"]) != set(DEFAULT_SCENARIO["acceptance_rates"]):
        raise ValueError("Unknown acceptance-rate option")
    for key, rate in config["acceptance_rates"].items():
        if rate is not None and _number(rate, f"{key} acceptance rate") > 1:
            raise ValueError("Acceptance rates must be within [0, 1]")
    items, inp, out = (config[key] for key in ("items", "input_tokens_per_item", "output_tokens_per_item"))
    gpu = GpuRate("gpt-oss-120b Managed Compute", rates["managed_compute"][config["gpu_scope"]])
    mc = managed_compute_cost(gpu, config["gpus_per_instance"], config["instances"], config["mc_hosted_hours"])
    rows = [{**mc, "id": "managed_compute", "fixed_usd": mc["total_usd"], "per_item_usd": 0.0}]
    for key, label in (("oss20b", "tuned gpt-oss-20b serverless"), ("mai", "tuned MAI-Code-1.1-Flash")):
        rate = TokenRate(label, **rates[key])
        result = serverless_cost(rate, items, inp, out, config[f"{key}_hosted_hours"])
        rows.append({**result, "id": key, "fixed_usd": result["hosting_usd"],
                     "per_item_usd": (inp * rate.input_per_million + out * rate.output_per_million) / 1_000_000})
    for row in rows:
        acceptance = config["acceptance_rates"][row["id"]]
        accepted = None if acceptance is None else items * acceptance
        row.update({"accepted_items": accepted,
                    "cost_per_accepted_item_usd": None if not accepted else row["total_usd"] / accepted,
                    "acceptance_status": "UNVERIFIED" if acceptance is None else ("zero_accepted_items" if accepted == 0 else "scenario_assumption")})
    throughput = config["mc_items_per_instance_second"]
    capacity = None
    if throughput is not None:
        _number(throughput, "mc_items_per_instance_second", positive=True)
        if not isinstance(config["throughput_source"], str) or not config["throughput_source"].strip():
            raise ValueError("Measured throughput requires throughput_source")
        capacity = throughput * config["instances"] * config["mc_service_hours"] * 3600
    required_busy_hours = None if throughput is None else items / (throughput * config["instances"] * 3600)
    crossings = []
    for index, left in enumerate(rows):
        for right in rows[index + 1:]:
            crossing = linear_break_even(left["fixed_usd"], left["per_item_usd"], right["fixed_usd"], right["per_item_usd"])
            includes_mc = "managed_compute" in {left["id"], right["id"]}
            feasible = None if not includes_mc or capacity is None or crossing["items"] is None else crossing["items"] <= capacity
            crossings.append({"left": left["id"], "right": right["id"], **crossing,
                              "within_measured_mc_capacity": feasible})
    return {"status": "illustrative_workload_at_dated_list_prices", "currency": "USD",
            "scenario": config, "rows": rows, "break_even": crossings,
            "capacity": {"status": "UNVERIFIED" if capacity is None else ("feasible" if items <= capacity else "infeasible"),
                         "items": capacity, "required_busy_hours": required_busy_hours,
                         "idle_hosted_hours": None if required_busy_hours is None or items > capacity else config["mc_hosted_hours"] - required_busy_hours,
                         "note": "All hosted GPU-hours are charged. Capacity uses measured workload throughput; latency SLA and serverless quotas need separate checks."},
            "rates": rates,
            "limitations": [*rates.get("limitations", []),
                            "Identical traffic assumptions do not establish equal output length, acceptance, quality, or latency across different packages.",
                            "Break-even is for fixed instance count and hosted hours. Recalculate after any capacity, prompt, model or workload change."]}


def pareto_report(packages: list[dict]) -> dict:
    """Keep only comparable completed measurements; pending data never becomes zero.

    A comparison_id is insufficient by itself. The dataset hash, quality metric,
    acceptance policy and priced period must also match. Cost is an estimate from
    measured usage, not actual billing. Each source is a reviewable evidence path.
    """
    if not isinstance(packages, list):
        raise ValueError("packages must be a JSON list")
    eligible, excluded = [], []
    identities: set[str] = set()
    contract_keys = ("comparison_id", "split_sha256", "quality_metric", "acceptance_policy", "cost_period")
    for package in packages:
        if not isinstance(package, dict):
            raise ValueError("Every package must be a JSON object")
        name = package.get("package_id")
        reason = None
        if not isinstance(name, str) or not name.strip() or name in identities:
            raise ValueError("Each package needs a unique nonempty package_id")
        identities.add(name)
        if package.get("status") != "complete" or package.get("measured") is not True:
            reason = "pending_or_unmeasured"
        elif not all(isinstance(package.get(k), str) and package[k].strip() for k in contract_keys):
            reason = "missing_comparison_contract"
        elif len(package["split_sha256"]) != 64 or any(c not in "0123456789abcdef" for c in package["split_sha256"]):
            reason = "invalid_split_hash"
        elif (not isinstance(package.get("sources"), dict)
              or not all(isinstance(package["sources"].get(k), str) and package["sources"][k].strip()
                         for k in ("quality", "usage", "latency", "rates"))):
            reason = "missing_evidence_sources"
        elif package.get("cost_status") != "measured_usage_list_price_estimate":
            reason = "cost_not_based_on_measured_usage"
        else:
            try:
                n = _number(package.get("evaluated_items"), "evaluated_items", positive=True)
                accepted = _number(package.get("accepted_items"), "accepted_items")
                quality = _number(package.get("quality"), "quality")
                cost = _number(package.get("total_cost_usd"), "total_cost_usd")
                latency = _number(package.get("p95_latency_seconds"), "p95_latency_seconds", positive=True)
                if n != int(n) or accepted != int(accepted) or accepted > n or quality > 1:
                    raise ValueError("Invalid observed counts or quality")
            except ValueError:
                reason = "invalid_or_missing_measurement"
            else:
                if accepted == 0:
                    reason = "zero_accepted_items"
                else:
                    eligible.append({**package, "cost_per_accepted_item_usd": cost / accepted,
                                     "quality": quality, "p95_latency_seconds": latency})
        if reason:
            excluded.append({"package_id": name, "reason": reason})
    grouped: dict[tuple, list[dict]] = {}
    for row in eligible:
        grouped.setdefault(tuple(row[k] for k in contract_keys), []).append(row)
    groups = []
    for contract, candidates in grouped.items():
        if len(candidates) < 2:
            excluded.extend({"package_id": p["package_id"], "reason": "no_comparable_complete_peer"} for p in candidates)
            continue
        for row in candidates:
            row["dominated_by"] = [other["package_id"] for other in candidates if other is not row
                and other["quality"] >= row["quality"]
                and other["cost_per_accepted_item_usd"] <= row["cost_per_accepted_item_usd"]
                and other["p95_latency_seconds"] <= row["p95_latency_seconds"]
                and (other["quality"] > row["quality"]
                     or other["cost_per_accepted_item_usd"] < row["cost_per_accepted_item_usd"]
                     or other["p95_latency_seconds"] < row["p95_latency_seconds"])]
            row["pareto"] = not row["dominated_by"]
        groups.append({"contract": dict(zip(contract_keys, contract)), "packages": candidates})
    return {"status": "measured_package_comparison" if groups else "pending_comparable_measurements",
            "groups": groups, "excluded": excluded,
            "note": "Descriptive package trade-off only; serving and model size both change. A Pareto position is not a causal fine-tuning gain or a significance test."}


def render_pareto(report: dict, path: Path | str) -> None:
    """Draw quality versus cost, labelling latency; draw no invented pending points."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    groups = report["groups"]
    fig, axes = plt.subplots(1, max(1, len(groups)), figsize=(8 * max(1, len(groups)), 5), squeeze=False)
    if not groups:
        axes[0][0].axis("off")
        axes[0][0].text(0.5, 0.57, "Package comparison pending", ha="center", fontsize=18)
        axes[0][0].text(0.5, 0.40, "No compatible completed quality, usage and latency measurements.\nNo cost-down claim is available.", ha="center", fontsize=12)
    for ax, group in zip(axes[0], groups):
        for row in group["packages"]:
            ax.scatter(row["cost_per_accepted_item_usd"], row["quality"], s=85,
                       marker="o" if row["pareto"] else "x", color="#176B87" if row["pareto"] else "#777777")
            ax.annotate(f"{row['package_id']}\np95 {row['p95_latency_seconds']:.2f}s", (row["cost_per_accepted_item_usd"], row["quality"]), xytext=(6, 6), textcoords="offset points", fontsize=9)
        ax.set_xlabel("Estimated USD per accepted item (measured usage)")
        ax.set_ylabel(group["contract"]["quality_metric"] + " (higher is better)")
        ax.set_title(group["contract"]["comparison_id"] + "\nPareto uses quality, cost and p95 latency")
        ax.margins(x=0.3, y=0.3)
        ax.grid(alpha=0.2)
    fig.tight_layout()
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", type=Path, help="JSON object overriding DEFAULT_SCENARIO")
    parser.add_argument("--packages", type=Path, help="JSON list of measured package records")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--chart", type=Path)
    args = parser.parse_args()
    scenario = json.loads(args.scenario.read_text(encoding="utf-8")) if args.scenario else None
    packages = json.loads(args.packages.read_text(encoding="utf-8")) if args.packages else []
    report = {"economics": compare_scenario(load_default_rates(), scenario), "pareto": pareto_report(packages)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if args.chart:
        render_pareto(report["pareto"], args.chart)
    print(json.dumps({"output": str(args.output), "pareto_status": report["pareto"]["status"]}))


if __name__ == "__main__":
    main()
