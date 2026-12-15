"""Rebuild the MC-3 offline evidence without Azure calls or receipt overwrites.

Run from the repository root:
    python -m labs.mc03.build_evidence --out evidence/v2/mc/mc03

Only the explicitly named derived artifacts are written. An existing identical
artifact is retained; a different artifact is an error. Use a new output folder
after changing inputs. Live load, teacher, safety and metrics receipts are never
read as substitute evidence or overwritten by this builder.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

from labs.mc03.economics import compare_scenario, load_default_rates, pareto_report, render_pareto
from labs.mc03.operations import summarize_saved_rows

ROOT = Path(__file__).resolve().parents[2]
MC02 = "evidence/v2/mc/mc02"
SOURCE_PATHS = (
    f"{MC02}/rows.jsonl", f"{MC02}/scores.json", f"{MC02}/plan.json",
    f"{MC02}/serving.md", f"{MC02}/lifecycle.json",
    "evidence/v2/hc2/README.md",
    "evidence/lab02/preview/oss120b-pilot-v3/README.md",
    "evidence/v2/hc1/prices.json", "evidence/v2/hc1/training_prices.json",
    "evidence/v2/mai/retail-prices.json",
    "labs/mc03/build_evidence.py", "labs/mc03/economics.py", "labs/mc03/operations.py",
    "labs/lab05/serving_costs.py",
)
OUTPUT_NAMES = frozenset({
    "serial-summary.json", "rates.json", "economics-global.json", "economics-data-zone.json",
    "package-manifest.json", "package-report.json", "pareto.png", "sources.json", "README.md",
})


def _json(value: dict) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _hash(path: Path) -> dict:
    value = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(value).hexdigest(), "bytes": len(value)}


def _link(out: Path, relative: str, label: str | None = None) -> str:
    target = Path(os.path.relpath(ROOT / relative, out)).as_posix()
    return f"[{label or relative}]({target})"


def _readme(out: Path, serial: dict, global_estimate: dict, dz_estimate: dict, sources: dict) -> bytes:
    table = []
    for arm, row in serial["arms"].items():
        p50, p95 = row["latency_p50_seconds"], row["latency_p95_seconds"]
        speed = row["request_completion_tokens_per_second_p50"]
        display = lambda value: "unavailable" if value is None else f"{value:.3f}"
        table.append(f"| `{arm}` | {row['attempted']} | {row['failed']} | {display(p50)} | {display(p95)} | {display(speed)} |")
    costs = {r["id"]: r["total_usd"] for r in global_estimate["rows"]}
    dz = dz_estimate["rows"][0]["total_usd"]
    text = f"""# MC-3 operations and economics evidence

This is a deterministic offline rebuild of historical serving observations and dated list-price scenarios. It makes no Azure calls. Fresh load-test, teacher-label and Azure Monitor receipts, when captured, are separate artifacts; this report does not claim that those live steps have run.

## Historical measurements

The { _link(out, f'{MC02}/rows.jsonl', 'MC-2 rows') } contain a serial same-serving exercise with a base and two partial RFT checkpoints. The checkpoints came from a stopped pilot, not completed candidate models ({ _link(out, 'evidence/lab02/preview/oss120b-pilot-v3/README.md', 'pilot provenance') }, { _link(out, f'{MC02}/scores.json', 'MC-2 scope and settings') }). They support a serving lesson, not a general quality gain or a cost-down claim. The source used 50 development cases and two repeats per arm; it is not a sealed-final package comparison. No gold or held-out answer is used as a teacher label by this builder.

| Arm | Attempts | Failures | p50 wall latency (s) | p95 wall latency (s) | Median completion tokens / request wall second |
|---|---:|---:|---:|---:|---:|
{chr(10).join(table)}

See [serial-summary.json](serial-summary.json). Request wall latency includes a full completion, not time to first token. The historical row file has no per-arm batch wall duration, so aggregate concurrent throughput is unavailable. Dividing tokens by the sum of overlapping latencies would not establish it. The served base, template label, adapter identity and teardown are in { _link(out, f'{MC02}/serving.md', 'the serving record') } and { _link(out, f'{MC02}/lifecycle.json', 'the lifecycle receipt') }. The historical template is recorded as `labels/latest`, not falsely relabelled as a resolved immutable template version.

## List-price worksheet

[rates.json](rates.json) preserves exact public Retail meter names, original units, normalized units, retrieval dates, source paths and SHA-256 hashes. These are dated public list prices, not billed costs or proof of access ([Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)).

The illustrative workload is 100,000 requests, 1,500 input and 150 output tokens per request, and 730 hosted hours. Output tokens include any reported reasoning tokens. Managed Compute uses one instance with two H100 GPUs. Every hosted GPU-hour, including idle time, is included ([Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)). Tuned serverless models use hosting plus tokens ([fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

| Scenario | Estimated serving USD |
|---|---:|
| Managed Compute, Global GPU meter | {costs['managed_compute']:.2f} |
| Managed Compute, Data Zone GPU meter | {dz:.2f} |
| Tuned gpt-oss-20b serverless planning meters | {costs['oss20b']:.2f} |
| Tuned MAI-Code-1.1-Flash Global meters | {costs['mai']:.2f} |

The Global and Data Zone comparison is a GPU-meter scenario, not a live Data Zone deployment. Only the Managed Compute meter changes between [economics-global.json](economics-global.json) and [economics-data-zone.json](economics-data-zone.json); the serverless scenarios keep their stated rates. Capacity, latency SLA and acceptance remain UNVERIFIED for this workload. Cost per accepted item is absent until an acceptance rate is supplied. A mathematical break-even is not a capacity or quality guarantee.

Known limits: the older gpt-oss-20b meters omit a Global label, so the tier mapping remains a planning assumption. The unexplained Managed Compute hosting meters are excluded; their applicability is UNVERIFIED. Training, networking, storage, Content Safety and hosted-agent infrastructure are outside this serving-only worksheet. The rates and limitations are explicit in each scenario. Identical token assumptions do not establish equal outputs or quality across different models.

## Historical packages and the pending round-3 comparison

The separate {_link(out, 'evidence/v2/mc/mc03/historical/README.md', 'historical descriptive comparison')} rescored all 350 observations across four packages on 50 exactly matched prompts. It includes round-1 gpt-oss-20b serverless SFT and the MC-2 base and both partial RFT checkpoints, with one scorer and explicit unequal repeats, settings and hosting allocation. Its chart makes no quality-gain, general cost-down or model-size causal claim. Rebuild it with `python -m labs.mc03.historical_comparison --out <new-historical-folder>`.

[package-manifest.json](package-manifest.json), [package-report.json](package-report.json) and [pareto.png](pareto.png) retain the separate pending final round-3 comparison. Historical observations do not replace that missing result. Round-3 results require a matched dataset hash, quality metric, acceptance policy, priced period, complete measured usage and latency, and reviewable evidence sources. No winning model or distillation quality gain is asserted.

## Rebuild and source integrity

From the repository root:

```powershell
python -m labs.mc03.build_evidence --out evidence/v2/mc/mc03
```

Run rendering through the project's durable-job mechanism. Existing identical outputs are retained. Different existing outputs cause a refusal; use a new output folder after input changes. The builder writes only its nine named derived artifacts and never changes a live receipt. [sources.json](sources.json) binds every input byte sequence. No generated timestamp changes the results.

| Input | SHA-256 |
|---|---|
"""
    text += "\n".join(f"| {_link(out, entry['path'])} | `{entry['sha256']}` |" for entry in sources["inputs"])
    text += """

## Sources

- [Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Deploy LoRA adapters](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- The local evidence and source hashes linked above.
"""
    return text.encode("utf-8")


def build(out: Path | str) -> dict:
    """Prepare all nine derived files, then append safely without replacing any file."""
    destination = Path(out).resolve()
    try:
        destination.relative_to(ROOT)
    except ValueError as exc:
        raise ValueError("Output must stay inside this repository") from exc
    if destination == ROOT:
        raise ValueError("Choose a dedicated evidence output directory")
    inputs = [_hash(ROOT / path) for path in SOURCE_PATHS]
    serial = summarize_saved_rows(ROOT / MC02 / "rows.jsonl")
    serial.update({"scope": "historical serial serving lesson; partial RFT checkpoints; no quality claim",
                   "source_path": f"{MC02}/rows.jsonl", "concurrency": 1,
                   "aggregate_concurrent_throughput_status": "unavailable"})
    rates = load_default_rates(ROOT)
    global_estimate = compare_scenario(rates)
    dz_estimate = compare_scenario(rates, {"gpu_scope": "data_zone"})
    packages = {
        "status": "pending_comparable_final_packages", "measured_packages": [],
        "required_lanes": [
            {"package_id": "gpt-oss-20b-serverless-round3", "status": "pending", "measured": False,
             "reason": "T83 has no reviewed complete final package available for this comparison."},
            {"package_id": "gpt-oss-120b-managed-compute-adapter", "status": "pending", "measured": False,
             "reason": "A compatible completed adapter package with matched quality, usage and latency is required."},
        ],
        "excluded_historical_models": {
            "source": f"{MC02}/plan.json",
            "reason": "Excluded only from final round-3 comparison; included in the separate descriptive historical comparison.",
        },
        "historical_comparison": "evidence/v2/mc/mc03/historical/comparison.json",
        "no_quality_or_cost_down_claim": True,
    }
    report = pareto_report(packages["required_lanes"])
    sources = {"schema_version": 1, "builder": "labs.mc03.build_evidence",
               "inputs": inputs, "network_calls": 0, "billing_api_calls": 0,
               "generated_timestamp": None,
               "note": "Derived inputs only; live receipts are neither modified nor represented as completed by this rebuild."}
    payloads = {
        "serial-summary.json": _json(serial), "rates.json": _json(rates),
        "economics-global.json": _json(global_estimate), "economics-data-zone.json": _json(dz_estimate),
        "package-manifest.json": _json(packages), "package-report.json": _json(report),
        "sources.json": _json(sources), "README.md": _readme(destination, serial, global_estimate, dz_estimate, sources),
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mc3-offline-", dir=destination.parent) as staging:
        chart = Path(staging) / "pareto.png"
        render_pareto(report, chart)
        payloads["pareto.png"] = chart.read_bytes()
    if set(payloads) != OUTPUT_NAMES:
        raise AssertionError("Unexpected output name")
    # Check all collisions before writing the first artifact. Exclusive create
    # also protects against a second builder or live process racing this check.
    for name, raw in payloads.items():
        path = destination / name
        if path.exists() and (not path.is_file() or path.read_bytes() != raw):
            raise FileExistsError(f"Preserving different existing artifact: {path}. Use a new output folder.")
    destination.mkdir(parents=True, exist_ok=True)
    written, retained = [], []
    for name, raw in payloads.items():
        path = destination / name
        try:
            with path.open("xb") as handle:
                handle.write(raw)
            written.append(name)
        except FileExistsError:
            if not path.is_file() or path.read_bytes() != raw:
                raise
            retained.append(name)
    return {"status": "offline_evidence_built", "out": destination.relative_to(ROOT).as_posix(),
            "written": sorted(written), "retained_identical": sorted(retained),
            "live_receipts_modified": 0, "pareto_status": report["status"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    print(json.dumps(build(args.out), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
