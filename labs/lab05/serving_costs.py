"""Lab 5 serving cost models and break-even calculator. Offline: no cloud calls.

Three ways to serve a model, three billing models:

* Serverless (Standard, Data Zone Standard, Global Standard): pay per input and
  output token. A fine-tuned model also pays an hourly hosting fee while it is
  deployed.
* Developer deployment (tuned models that support it): per token, no hourly
  hosting fee, deleted after 24 hours, no SLA.
* Managed Compute: dedicated GPUs, billed per accelerator per hour whether or
  not you send traffic. Cost = accelerators per instance x instances x hours x rate.

Sources (checked 2026-12-11):
https://learn.microsoft.com/azure/foundry/fine-tuning/overview#deployment-options
https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#billing-quota-and-deployment-scopes
https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/
Rates are the dated retail estimates recorded in evidence/lab00/prices.json and
evidence/lab00/research.md (East US 2, 10 December 2026). They are planning
numbers, not an invoice. Replace them with your own region, contract and date.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math

HOURS_PER_MONTH = 730  # 365 x 24 / 12, the usual Azure monthly convention


def _check(**values: float) -> None:
    for name, value in values.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be a finite number of zero or more, got {value!r}")


def _check_positive(**values: float) -> None:
    _check(**values)
    for name, value in values.items():
        if value == 0:
            raise ValueError(f"{name} must be above zero to serve any traffic, got {value!r}")


def _check_count(**values: int) -> None:
    for name, value in values.items():
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise ValueError(f"{name} must be a whole number of 1 or more, got {value!r}")


@dataclass(frozen=True)
class TokenRate:
    """Per-token pricing, with an optional hourly hosting fee (tuned models)."""
    name: str
    input_per_million: float
    output_per_million: float
    hosting_per_hour: float = 0.0
    as_of: str = ""
    source: str = ""

    def __post_init__(self) -> None:
        _check(input_per_million=self.input_per_million, output_per_million=self.output_per_million,
               hosting_per_hour=self.hosting_per_hour)


@dataclass(frozen=True)
class GpuRate:
    """Managed Compute pricing for one accelerator family and scope."""
    name: str
    usd_per_gpu_hour: float
    as_of: str = ""
    source: str = ""

    def __post_init__(self) -> None:
        _check(usd_per_gpu_hour=self.usd_per_gpu_hour)


PRICING_PAGE = "https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/"
OPENAI_PRICING = "https://azure.microsoft.com/pricing/details/azure-openai/"

# Dated retail estimates copied from evidence/lab00/prices.json (T3, 2026-12-10).
TUNED_OSS20B_GLOBAL = TokenRate("tuned gpt-oss-20b, Global Standard", 0.07, 0.30, 0.30,
                                "2026-12-10", OPENAI_PRICING)
BASE_OSS120B_GLOBAL = TokenRate("base gpt-oss-120b, Global Standard", 0.15, 0.60, 0.0,
                                "2026-12-10", OPENAI_PRICING)
# Global column from evidence/lab00/research.md. The Data Zone column is 10% higher.
GPU_RATES = {
    "A100_80GB": GpuRate("A100 80GB, Global Managed Compute", 3.95, "2026-12-10", PRICING_PAGE),
    "H100_80GB": GpuRate("H100 80GB, Global Managed Compute", 7.91, "2026-12-10", PRICING_PAGE),
    "H200_141GB": GpuRate("H200 141GB, Global Managed Compute", 9.10, "2026-12-10", PRICING_PAGE),
    "MI300_192GB": GpuRate("MI300X 192GB, Global Managed Compute", 7.91, "2026-12-10", PRICING_PAGE),
}


def token_cost_per_item(rate: TokenRate, input_tokens: float, output_tokens: float) -> float:
    """USD for one request. Output tokens include any reasoning tokens."""
    _check(input_tokens=input_tokens, output_tokens=output_tokens)
    return (input_tokens * rate.input_per_million + output_tokens * rate.output_per_million) / 1_000_000


def serverless_cost(rate: TokenRate, items: float, input_tokens: float, output_tokens: float,
                    hosted_hours: float = HOURS_PER_MONTH) -> dict:
    """Serverless: tokens for every item, plus hosting for every hour the tuned model is deployed."""
    _check(items=items, hosted_hours=hosted_hours)
    tokens = items * token_cost_per_item(rate, input_tokens, output_tokens)
    hosting = hosted_hours * rate.hosting_per_hour
    return {"option": rate.name, "token_usd": tokens, "hosting_usd": hosting, "total_usd": tokens + hosting}


def developer_cost(rate: TokenRate, items: float, input_tokens: float, output_tokens: float) -> dict:
    """Developer deployment: tokens only. No hosting fee, 24-hour lifetime, no SLA."""
    _check(items=items)
    tokens = items * token_cost_per_item(rate, input_tokens, output_tokens)
    return {"option": "Developer deployment at " + rate.name + " token rates", "token_usd": tokens, "hosting_usd": 0.0, "total_usd": tokens}


def managed_compute_cost(rate: GpuRate, gpus_per_instance: int = 1, instances: int = 1,
                         hours: float = HOURS_PER_MONTH) -> dict:
    """Managed Compute: GPUs x instances x hours x rate. Tokens are not billed separately."""
    _check_count(gpus_per_instance=gpus_per_instance, instances=instances)
    _check(hours=hours)
    gpu_hours = gpus_per_instance * instances * hours
    total = gpu_hours * rate.usd_per_gpu_hour
    return {"option": rate.name, "gpu_hours": gpu_hours, "token_usd": 0.0, "hosting_usd": total, "total_usd": total}


def break_even_items(rate: TokenRate, gpu: GpuRate, input_tokens: float, output_tokens: float, *,
                     gpus_per_instance: int = 1, instances: int = 1,
                     hours: float = HOURS_PER_MONTH, serverless_hours: float | None = None) -> float | None:
    """Items per period where serverless and Managed Compute cost the same.

    `hours` is how long the GPUs run. `serverless_hours` is how long the tuned
    serverless deployment is deployed and pays hosting; it defaults to `hours`.
    Below the result, serverless is cheaper; above it, Managed Compute is cheaper.
    Returns 0.0 when serverless hosting alone already costs more than the GPUs,
    and None when tokens are free (no break-even exists).
    """
    _check_positive(hours=hours)
    serverless_hours = hours if serverless_hours is None else serverless_hours
    _check(serverless_hours=serverless_hours)
    per_item = token_cost_per_item(rate, input_tokens, output_tokens)
    fixed_gap = (managed_compute_cost(gpu, gpus_per_instance, instances, hours)["total_usd"]
                 - serverless_hours * rate.hosting_per_hour)
    if fixed_gap <= 0:
        return 0.0
    if per_item == 0:
        return None
    return fixed_gap / per_item


def required_instances(items: float, hours: float, items_per_instance_hour: float) -> int:
    """Instances needed to keep up with the volume, from a throughput you measured yourself."""
    _check(items=items, hours=hours, items_per_instance_hour=items_per_instance_hour)
    if items_per_instance_hour == 0 or hours == 0:
        raise ValueError("items_per_instance_hour and hours must be above zero")
    return max(1, math.ceil(items / (hours * items_per_instance_hour)))


def compare(items: float, input_tokens: float, output_tokens: float, *,
            serverless: TokenRate = TUNED_OSS20B_GLOBAL, gpu: GpuRate = GPU_RATES["A100_80GB"],
            gpus_per_instance: int = 1, instances: int = 1, hours: float = HOURS_PER_MONTH,
            serverless_hours: float | None = None) -> list[dict]:
    """One row per option for the same volume and period, cheapest first.

    `serverless_hours` is how long the tuned serverless deployment pays hosting; it defaults to `hours`.
    """
    _check_positive(hours=hours)
    rows = [serverless_cost(serverless, items, input_tokens, output_tokens,
                            hours if serverless_hours is None else serverless_hours),
            managed_compute_cost(gpu, gpus_per_instance, instances, hours)]
    return sorted(rows, key=lambda r: r["total_usd"])


def volume_table(volumes: list[float], input_tokens: float, output_tokens: float, **kwargs) -> list[dict]:
    """Serverless and Managed Compute totals at each volume, with the cheaper option named."""
    table = []
    for items in volumes:
        rows = {r["option"]: r["total_usd"] for r in compare(items, input_tokens, output_tokens, **kwargs)}
        cheaper = min(rows, key=rows.get)
        table.append({"items": items, **{k: round(v, 2) for k, v in rows.items()}, "cheaper": cheaper})
    return table


def rate_card() -> list[dict]:
    """The dated rates this calculator uses, for display beside every result."""
    return [asdict(TUNED_OSS20B_GLOBAL), asdict(BASE_OSS120B_GLOBAL), *(asdict(r) for r in GPU_RATES.values())]


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Serverless versus Managed Compute break-even")
    parser.add_argument("--items", type=float, default=100_000, help="requests per period")
    parser.add_argument("--input-tokens", type=float, default=1_500, help="prompt tokens per request")
    parser.add_argument("--output-tokens", type=float, default=150, help="output tokens per request, with reasoning")
    parser.add_argument("--hours", type=float, default=HOURS_PER_MONTH, help="hours deployed in the period")
    parser.add_argument("--serverless-hours", type=float, default=None,
                        help="hours the tuned serverless deployment pays hosting, if different from --hours")
    parser.add_argument("--gpu", choices=sorted(GPU_RATES), default="A100_80GB")
    parser.add_argument("--gpus-per-instance", type=int, default=1)
    parser.add_argument("--instances", type=int, default=1)
    args = parser.parse_args()
    gpu = GPU_RATES[args.gpu]
    print(json.dumps({
        "rows": compare(args.items, args.input_tokens, args.output_tokens, gpu=gpu,
                        gpus_per_instance=args.gpus_per_instance, instances=args.instances, hours=args.hours,
                        serverless_hours=args.serverless_hours),
        "break_even_items": break_even_items(TUNED_OSS20B_GLOBAL, gpu, args.input_tokens, args.output_tokens,
                                             gpus_per_instance=args.gpus_per_instance,
                                             instances=args.instances, hours=args.hours,
                                             serverless_hours=args.serverless_hours),
        "rates": rate_card()}, indent=2))
