"""Rescore matched historical packages; no live calls or round-3 substitution.

python -m labs.mc03.historical_comparison --out evidence/v2/mc/mc03/historical
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
from fsi_ft.same_serving import code_score, load_records  # noqa: E402
from fsi_ft.evaluate import percentile  # noqa: E402
from labs.mc03.economics import load_default_rates  # noqa: E402

MC = "evidence/v2/mc/mc02"
SERVERLESS = "evidence/lab02/trackA/runs/tuned.json.gz"
DATA = "data/packs/a-code/test.jsonl"
INPUTS = (SERVERLESS, DATA, "data/packs/a-code/test.meta.jsonl", f"{MC}/rows.jsonl",
          f"{MC}/scores.json", f"{MC}/lifecycle.json", f"{MC}/plan.json",
          "labs/mc03/historical_comparison.py", "harness/fsi_ft/same_serving.py",
          "harness/fsi_ft/evaluate.py", "labs/mc03/economics.py",
          "evidence/v2/hc1/prices.json", "evidence/v2/hc1/training_prices.json",
          "evidence/v2/mai/retail-prices.json")


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def validate_matches(records, serverless, mc_rows, descriptor, dataset_hash):
    """Require all registered cases, all repeats and byte-exact prompt strings."""
    ids = descriptor["case_ids"]
    if len(ids) != 50 or len(set(ids)) != 50 or descriptor["subset_size"] != 50:
        raise ValueError("Expected the complete registered 50-case MC-2 subset")
    if descriptor["sha256"] != dataset_hash or serverless["contract"]["frozen_hashes"]["test.jsonl"] != dataset_hash:
        raise ValueError("Historical and MC-2 dataset hashes must match the current source bytes")
    if serverless.get("complete") is not True or serverless["contract"]["base_model_id"] != "gpt-oss-20b":
        raise ValueError("Expected completed historical gpt-oss-20b capture")
    by_id = {r["case_id"]: r for r in records}
    if len(by_id) != len(records) or not set(ids) <= set(by_id):
        raise ValueError("Missing or duplicate dataset cases")
    selected = [r for r in serverless["rows"] if r["id"] in ids]
    if Counter(r["id"] for r in selected) != Counter({i: 1 for i in ids}):
        raise ValueError("Serverless must have exactly one observation per registered case")
    checks = []
    for row in selected:
        current = by_id[row["id"]]
        if row["split"] != "test" or encoded(row["messages"]) != encoded(current["messages"]):
            raise ValueError("Historical prompt bytes differ from the MC-2 dataset")
        if row["gold"] != json.loads(current["gold"]):
            raise ValueError("Historical gold differs from the MC-2 dataset")
        checks.append({"case_id": row["id"], "prompt_sha256": sha(encoded(row["messages"])),
                       "gold_sha256": sha(encoded(row["gold"])), "exact_prompt_and_gold_match": True})
    arms = sorted({r["arm"] for r in mc_rows})
    if len(arms) != 3 or "base" not in arms:
        raise ValueError("Expected base and both historical adapters; do not select a winning arm")
    expected = Counter((case, repeat) for case in ids for repeat in ("1", "2"))
    for arm in arms:
        rows = [r for r in mc_rows if r["arm"] == arm]
        if Counter((r["case_id"], str(r["repeat_id"])) for r in rows) != expected:
            raise ValueError("MC-2 arm has duplicate, missing or unexpected case/repeat observations")
        for row in rows:
            if row["expected"] != json.loads(by_id[row["case_id"]]["gold"])["code"]:
                raise ValueError("MC-2 recorded gold does not match source")
    return by_id, sorted(selected, key=lambda r: r["id"]), sorted(checks, key=lambda r: r["case_id"])


def rescore(rows, gold, package_id, serverless=False):
    output = []
    for source in rows:
        case = source["id"] if serverless else source["case_id"]
        error = source.get("error")
        score = code_score(source.get("output") or "", gold[case]["gold"])
        if error is not None:
            score["score"] = 0.0
        output.append({"package_id": package_id, "case_id": case,
                       "repeat_id": "1" if serverless else str(source["repeat_id"]),
                       **score, "error": error, "latency_seconds": source.get("latency_seconds"),
                       "prompt_tokens": source.get("prompt_tokens"),
                       "completion_tokens": source.get("completion_tokens"),
                       "finish_reason": source.get("finish_reason"),
                       "output_sha256": sha((source.get("output") or "").encode())})
    return output


def package_summary(rows, name, total_cost, policy, settings):
    for row in rows:
        for field in ("prompt_tokens", "completion_tokens"):
            if type(row.get(field)) is not int or row[field] < 0:
                raise ValueError("Missing measured token usage; cannot calculate a complete package cost")
        latency = row.get("latency_seconds")
        if isinstance(latency, bool) or not isinstance(latency, (float, int)) or not math.isfinite(latency) or latency <= 0:
            raise ValueError("Missing measured latency")
    accepted = sum(r["score"] == 1 for r in rows)
    latencies = [r["latency_seconds"] for r in rows if r["error"] is None]
    return {"package_id": name, "observations": len(rows), "distinct_cases": len({r["case_id"] for r in rows}),
            "repeats": len({r["repeat_id"] for r in rows}), "accepted_observations": accepted,
            "quality": accepted / len(rows), "errors": sum(r["error"] is not None for r in rows),
            "prompt_tokens": sum(r["prompt_tokens"] for r in rows),
            "completion_tokens": sum(r["completion_tokens"] for r in rows),
            "p50_latency_seconds": percentile(latencies, 50) if latencies else None,
            "p95_latency_seconds": percentile(latencies, 95) if latencies else None,
            "estimated_serving_usd": total_cost,
            "cost_per_accepted_observation_usd": total_cost / accepted if accepted else None,
            "cost_policy": policy, "settings": settings}


def compare():
    """Derive every historical arm, retaining the unequal repeat counts."""
    read = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
    serverless = json.loads(gzip.decompress((ROOT / SERVERLESS).read_bytes()))
    mc_rows = [json.loads(line) for line in (ROOT / MC / "rows.jsonl").read_text(encoding="utf-8").splitlines()]
    descriptor = read(f"{MC}/scores.json")["dataset"]
    dataset_hash = sha((ROOT / DATA).read_bytes())
    gold, selected, checks = validate_matches(load_records(ROOT / DATA), serverless, mc_rows, descriptor, dataset_hash)
    lifecycle, plan, rates = read(f"{MC}/lifecycle.json"), read(f"{MC}/plan.json"), load_default_rates(ROOT)
    if lifecycle["status"] != "deleted":
        raise ValueError("MC-2 hosting interval requires confirmed deletion")
    start = datetime.fromisoformat(lifecycle["create_requested_at"])
    end = datetime.fromisoformat(lifecycle["teardown"]["target"]["confirmed_absent_at"])
    hours = (end - start).total_seconds() / 3600
    if hours <= 0:
        raise ValueError("Invalid hosting interval")
    mc_cost = hours * plan["gpus"] * plan["capacity"] * rates["managed_compute"]["global"]
    all_rows, packages = [], []
    oss_name = "20b round-1 SFT serverless"
    oss_rows = rescore(selected, gold, oss_name, True)
    # One explicitly assumed hosting hour, not an asserted historical billed period.
    oss_usage = sum(r["prompt_tokens"] for r in oss_rows) * rates["oss20b"]["input_per_million"] / 1e6 + sum(r["completion_tokens"] for r in oss_rows) * rates["oss20b"]["output_per_million"] / 1e6
    oss_policy = {"measured_input_and_output_tokens": True, "token_estimate_usd": oss_usage,
                  "assumed_hosted_hours": 1, "hosting_estimate_usd": rates["oss20b"]["hosting_per_hour"],
                  "hosting_period_status": "declared scenario; actual historical idle hosting is unknown"}
    packages.append(package_summary(oss_rows, oss_name, oss_usage + rates["oss20b"]["hosting_per_hour"], oss_policy, serverless["contract"]["options"]))
    all_rows.extend(oss_rows)
    for arm in sorted({r["arm"] for r in mc_rows}):
        saved = [r for r in mc_rows if r["arm"] == arm]
        name = "120b base MC" if arm == "base" else "120b partial " + ("RFT step 10 MC" if "rft10" in arm else "RFT step 5 MC")
        rows = rescore(saved, gold, name)
        policy = {"observed_full_target_hours": hours, "full_target_estimate_usd": mc_cost,
                  "allocated_fraction": 1 / 3, "gpus": plan["gpus"] * plan["capacity"],
                  "allocation": "equal thirds across three arms, each with 100 observations; includes all provisioning, idle, smoke and cleanup time",
                  "window": "create_requested_at to confirmed target absence; upper bound on billed time",
                  "start": start.isoformat(), "end": end.isoformat()}
        packages.append(package_summary(rows, name, mc_cost / 3, policy, saved[0]["settings"]))
        all_rows.extend(rows)
    for p in packages:
        p["dominated_by"] = [q["package_id"] for q in packages if q is not p
            and p["cost_per_accepted_observation_usd"] is not None and q["cost_per_accepted_observation_usd"] is not None
            and q["quality"] >= p["quality"] and q["cost_per_accepted_observation_usd"] <= p["cost_per_accepted_observation_usd"]
            and q["p95_latency_seconds"] <= p["p95_latency_seconds"]
            and (q["quality"] > p["quality"] or q["cost_per_accepted_observation_usd"] < p["cost_per_accepted_observation_usd"] or q["p95_latency_seconds"] < p["p95_latency_seconds"])]
        p["descriptive_pareto"] = p["cost_per_accepted_observation_usd"] is not None and not p["dominated_by"]
    return {"schema_version": 1, "status": "historical_descriptive_packages", "round3_status": "pending",
            "dataset_sha256": dataset_hash, "matched_cases": len(checks), "prompt_checks": checks,
            "prompt_binding": "MC-2 scores bind full dataset bytes; historical serverless messages compare exactly to that dataset, including UTF-8 content and order",
            "scorer": "fsi_ft.same_serving.code_score", "acceptance_policy": "exact code match for each saved observation; not a business release policy",
            "rates": rates, "packages": packages,
            "limitations": ["Historical development examples, not a sealed-final or round-3 result.",
                "All 50 registered cases and all four arms retained; no winner selection, tuning, promotion, or causal model-size or fine-tuning gain claim.",
                "Serverless has one repeat; Managed Compute has two. Quality weights cases equally within each package; no repeat is invented.",
                "Partial RFT steps 5 and 10 came from a stopped pilot. The 20b package is round-1 SFT.",
                "Decoding settings differ: serverless max_completion_tokens=4096; MC max_tokens=4000 and reasoning_effort=low.",
                "Serverless saved latency includes client retry/transport behavior; it is not a controlled engine-speed comparison with MC.",
                "Cost is a dated list-price serving estimate: MC observed hosting allocated equally, serverless one hosting hour assumed. Different accounting windows prevent a general cost-down claim.",
                "Acceptance counts correct code answers, not schema, safety or a downstream human approval. Training and ancillary services are excluded.",
                "The historical synthetic development subset has no matched realistic-set result here. No quality improvement or confidence claim is made."],
            "claims": {"quality_gain": False, "cost_down": False, "model_size_causality": False, "round3_complete": False}}, all_rows


def render(report, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    colors = ("#176B87", "#777777", "#C05814", "#765496")
    for index, (p, color) in enumerate(zip(report["packages"], colors)):
        cost = p["cost_per_accepted_observation_usd"]
        if cost is None:
            continue
        ax.scatter(cost, p["quality"], s=100, color=color, marker="o" if p["descriptive_pareto"] else "x")
        ax.annotate(f"{p['package_id']}\np95 {p['p95_latency_seconds']:.2f}s; n={p['observations']}",
                    (cost, p["quality"]), xytext=((9, 14), (9, -34), (9, 19), (9, -25))[index],
                    textcoords="offset points", fontsize=10)
    ax.set_xlabel("Estimated USD per correct observation (declared hosting allocation)")
    ax.set_ylabel("Exact code accuracy on the matched historical development cases")
    ax.set_title("Historical descriptive packages: quality, serving cost and latency\n50 exact matched prompts; T83 round-3 comparison remains pending")
    ax.set_ylim(0.55, 1.02)
    ax.margins(x=0.45)
    ax.grid(alpha=0.2)
    fig.text(0.5, 0.025, "Unequal repeats and settings; partial RFT checkpoints; different hosting accounting. No gain or cost-down claim.", ha="center", fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path, dpi=140)
    plt.close(fig)


def build(out):
    out = Path(out).resolve()
    out.relative_to(ROOT)
    if out == ROOT or out == ROOT / "evidence/v2/mc/mc03":
        raise ValueError("Use a dedicated historical output subdirectory")
    report, rows = compare()
    sources = [{"path": p, "sha256": sha((ROOT / p).read_bytes()), "bytes": (ROOT / p).stat().st_size} for p in INPUTS]
    table = "\n".join(f"| {p['package_id']} | {p['accepted_observations']}/{p['observations']} | {p['quality']:.3f} | {p['estimated_serving_usd']:.5f} | {p['cost_per_accepted_observation_usd']:.5f} | {p['p95_latency_seconds']:.3f} |" for p in report["packages"])
    readme = """# Historical descriptive package comparison

All 50 registered MC-2 development cases match the round-1 serverless prompts and gold exactly. All saved outputs are rescored with the same `code_score`; all arms are retained. The MC-2 receipt binds the input dataset hash. This is a historical descriptive comparison, not the pending T83 round-3 comparison.

| Package | Correct / observations | Accuracy | Serving estimate USD | USD / correct observation | p95 latency seconds |
|---|---:|---:|---:|---:|---:|
""" + table + "\n\n![Historical package trade-offs](pareto.png)\n\n"
    readme += "\n".join("- " + limit for limit in report["limitations"])
    readme += "\n\nMC hosting uses the full create-to-confirmed-delete interval, including idle time, divided equally among three arms with 100 observations each. Serverless adds exactly one **assumed** hosted hour to its 50 measured token usages. No serverless historical idle duration is asserted. A cost per correct observation permits unequal observation counts but does not make these hosting policies equivalent. Pareto markers use these declared quality, cost and latency figures only; they do not select a model.\n\n"
    readme += "[comparison.json](comparison.json) records each prompt hash, settings, exact Retail meter provenance and cost allocation. [rows.jsonl](rows.jsonl) retains every rescored observation. [sources.json](sources.json) binds all input bytes. No model output becomes training data.\n\nRebuild with `python -m labs.mc03.historical_comparison --out evidence/v2/mc/mc03/historical`. Existing different artifacts are refused.\n\n## Sources\n\n- [Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)\n- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)\n- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)\n- [Historical input hashes](sources.json)\n"
    pretty = lambda value: (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode()
    payloads = {"comparison.json": pretty(report), "rows.jsonl": b"\n".join(encoded(r) for r in rows) + b"\n",
                "README.md": readme.encode(), "sources.json": pretty({"inputs": sources, "network_calls": 0})}
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="historical-", dir=out.parent) as temp:
        chart = Path(temp) / "pareto.png"
        render(report, chart)
        payloads["pareto.png"] = chart.read_bytes()
    for name, raw in payloads.items():
        path = out / name
        if path.exists() and (not path.is_file() or path.read_bytes() != raw):
            raise FileExistsError(f"Preserving existing different artifact: {path}")
    out.mkdir(parents=True, exist_ok=True)
    for name, raw in payloads.items():
        path = out / name
        try:
            with path.open("xb") as handle:
                handle.write(raw)
        except FileExistsError:
            if not path.is_file() or path.read_bytes() != raw:
                raise
    return {"status": report["status"], "matched_cases": 50, "packages": len(report["packages"]),
            "observations": len(rows), "out": out.relative_to(ROOT).as_posix(), "round3_status": "pending"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.out), indent=2))


if __name__ == "__main__":
    main()
