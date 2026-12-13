"""Build an auditable Lab 4 pack from saved single-completion evaluations.

No model calls are made here. Missing evaluations remain missing. A paired
comparison requires the complete frozen test set, identical inference contracts
and explicit tuned-model lineage. See --help for the offline command.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import UTC, datetime
import hashlib
import html
import json
import math
from pathlib import Path
from statistics import fmean
import sys
from typing import Any

from fsi_ft.stats import paired_bootstrap, mcnemar

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
COHORTS = ("synthetic", "realistic")
CONTRACT = ("dataset_sha256", "prompt_sha256", "grader_sha256", "options")
GENERATED = ("scorecard.md", "scorecard.html", "examples.md", "cost_latency.md", "manifest.json", "training.png")
CHARTS = ("pass_at_1.png", "topic_delta.png", "paired_transitions.png")
SOURCE = "https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management"


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a finite nonnegative number")
    return float(value)


def estimate_cost(*, job_hours: float, job_hour_price: float | None,
                  input_tokens: int, output_tokens: int,
                  input_per_million: float | None, output_per_million: float | None,
                  hosting_hours: float, hosting_per_hour: float | None) -> dict[str, float | None]:
    """Estimate USD. Unknown rates stay null; estimates are never invoices."""
    for name, value in (("job_hours", job_hours), ("hosting_hours", hosting_hours),
                        ("input_tokens", input_tokens), ("output_tokens", output_tokens)):
        _number(value, name)
    for name, value in (("job_hour_price", job_hour_price), ("input_per_million", input_per_million),
                        ("output_per_million", output_per_million), ("hosting_per_hour", hosting_per_hour)):
        if value is not None:
            _number(value, name)
    for value in (input_tokens, output_tokens):
        if type(value) is not int:
            raise ValueError("Token counts must be integers")
    parts = {
        "training_usd": job_hours * job_hour_price if job_hour_price is not None else None,
        "input_usd": input_tokens * input_per_million / 1_000_000 if input_per_million is not None else None,
        "output_usd": output_tokens * output_per_million / 1_000_000 if output_per_million is not None else None,
        "hosting_usd": hosting_hours * hosting_per_hour if hosting_per_hour is not None else None,
    }
    parts["known_subtotal_usd"] = sum(v for v in parts.values() if v is not None)
    parts["total_usd"] = sum(parts[k] for k in ("training_usd", "input_usd", "output_usd", "hosting_usd")) if all(
        parts[k] is not None for k in ("training_usd", "input_usd", "output_usd", "hosting_usd")) else None
    return parts


def _rows(data_path: Path) -> list[dict]:
    result = [json.loads(line) for line in data_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not result or any(not isinstance(r.get("id"), str) or not r["id"] for r in result):
        raise ValueError("Frozen data needs nonempty string IDs")
    if len({r["id"] for r in result}) != len(result):
        raise ValueError("Frozen data has duplicate IDs")
    if {r.get("cohort") for r in result} != set(COHORTS):
        raise ValueError("Frozen data must contain synthetic and realistic cohorts together")
    return result


def validate_receipt(receipt: dict, data: list[dict], digest: str) -> dict:
    """Require every frozen item exactly once, with no hidden denominator change."""
    if receipt.get("complete") is False:
        raise ValueError("An explicitly incomplete evaluation cannot be reported")
    for key in ("model", "version", "deployment", "at", *CONTRACT):
        if key not in receipt or receipt[key] is None or receipt[key] == "":
            raise ValueError(f"Evaluation receipt is missing {key}")
    if receipt["dataset_sha256"] != digest:
        raise ValueError("Evaluation does not match the frozen dataset SHA-256")
    prompt_digest = hashlib.sha256(json.dumps([r["messages"] for r in data], sort_keys=True,
                                              ensure_ascii=False).encode()).hexdigest()
    if receipt["prompt_sha256"] != prompt_digest:
        raise ValueError("Evaluation prompt SHA-256 does not match frozen messages")
    for key in CONTRACT[:3]:
        value = receipt[key]
        if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError(f"Invalid SHA-256 in {key}")
    if not isinstance(receipt["options"], dict):
        raise ValueError("Inference options must be an object")
    rows = receipt.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Evaluation receipt has no rows")
    ids = [r.get("id") for r in rows]
    if len(set(ids)) != len(ids) or set(ids) != {r["id"] for r in data}:
        raise ValueError("Evaluation must contain every frozen ID exactly once")
    expected = {r["id"]: r for r in data}
    for row in rows:
        item = expected[row["id"]]
        if row.get("cohort") != item["cohort"] or row.get("topic") != item["topic"]:
            raise ValueError(f"Topic/cohort mismatch for {row['id']}")
        passed, total, success = row.get("passed"), row.get("total"), row.get("pass_at_1")
        if type(passed) is not int or type(total) is not int or not 0 <= passed <= total or total < 1:
            raise ValueError("Invalid hidden-test counts")
        if "hidden_tests" in item and total != len(item["hidden_tests"]):
            raise ValueError("Hidden-test denominator differs from the frozen task")
        if type(success) not in (int, bool) or success not in (0, 1) or bool(success) != (passed == total):
            raise ValueError("pass_at_1 must mean all hidden tests passed")
        if success and row.get("error"):
            raise ValueError("An errored candidate cannot pass")
        if not isinstance(row.get("output"), str):
            raise ValueError("Every row must preserve its raw output string")
        _number(row.get("latency_seconds"), "latency_seconds")
        for key in ("prompt_tokens", "completion_tokens"):
            if type(row.get(key)) is not int or row[key] < 0:
                raise ValueError(f"Invalid row {key}")
        reward = _number(row.get("reward"), "reward")
        if reward > 1:
            raise ValueError("Reward must lie between zero and one")
    usage = receipt.get("usage", {})
    for key in ("prompt_tokens", "completion_tokens"):
        if usage.get(key) != sum(r[key] for r in rows):
            raise ValueError(f"Receipt usage does not reconcile for {key}")
    return {**receipt, "rows": sorted(rows, key=lambda r: r["id"])}


def compare(base: dict, tuned: dict, *, n_resamples: int = 10000) -> dict:
    for key in CONTRACT:
        if base[key] != tuned[key]:
            raise ValueError(f"Paired evaluations differ in {key}")
    if tuned.get("base_model") != base["model"] or tuned.get("base_version") != base["version"]:
        raise ValueError("Tuned receipt must identify the same base model and version")
    if bool(base.get("fixture")) != bool(tuned.get("fixture")):
        raise ValueError("Fixture and live receipts cannot be paired")
    pairs = list(zip(base["rows"], tuned["rows"], strict=True))
    if any(a["id"] != b["id"] for a, b in pairs):
        raise ValueError("Paired IDs differ")
    result = {}
    for cohort in (*COHORTS, "all"):
        chosen = [(a, b) for a, b in pairs if cohort == "all" or a["cohort"] == cohort]
        a, b = zip(*chosen, strict=True)
        before, after = [int(r["pass_at_1"]) for r in a], [int(r["pass_at_1"]) for r in b]
        result[cohort] = {
            "n": len(chosen), "base_pass_at_1": fmean(before), "tuned_pass_at_1": fmean(after),
            "paired_interval": paired_bootstrap(before, after, n_resamples=n_resamples, seed=42),
            "mcnemar": mcnemar(before, after),
        }
    return result


def _pct(value: float) -> str:
    return f"{100 * value:.1f}%"


def _cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def _write(path: Path, content: str) -> None:
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def _quantile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    point = (len(ordered) - 1) * p
    low = math.floor(point)
    return ordered[low] + (ordered[math.ceil(point)] - ordered[low]) * (point - low)


def _costs(receipt: dict, rate: dict | None) -> dict:
    rate = rate or {}
    input_rate, output_rate = rate.get("input_per_million"), rate.get("output_per_million")
    host_rate = rate.get("hosting_per_hour")
    for value in (input_rate, output_rate, host_rate):
        if value is not None:
            _number(value, "rate")
    usage = receipt["usage"]
    token_cost = None if input_rate is None or output_rate is None else (
        usage["prompt_tokens"] * input_rate + usage["completion_tokens"] * output_rate) / 1_000_000
    hours = receipt.get("hosting_hours")
    if hours is not None:
        _number(hours, "hosting_hours")
    hosting = 0.0 if host_rate == 0 else None if hours is None or host_rate is None else hours * host_rate
    total = None if token_cost is None or hosting is None else token_cost + hosting
    latencies = [r["latency_seconds"] for r in receipt["rows"]]
    return {"input_tokens": usage["prompt_tokens"], "output_tokens": usage["completion_tokens"],
            "token_usd": token_cost, "hosting_usd": hosting, "hosting_hours": hours,
            "evaluation_usd": total, "per_1000_usd": None if total is None else total * 1000 / len(latencies),
            "p50_seconds": _quantile(latencies, .5), "p95_seconds": _quantile(latencies, .95),
            "rate": rate}


def _chart(output: Path, receipts: dict, comparisons: dict | None) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    folder = output / "charts"
    folder.mkdir(exist_ok=True)
    colors = {"base": "#315a7d", "tuned": "#2b806b", "frontier": "#9d5b25"}
    label = "FIXTURE ONLY: " if any(r.get("fixture") for r in receipts.values()) else ""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True, layout="constrained")
    for axis, cohort in zip(axes, COHORTS, strict=True):
        keys = list(receipts)
        values = [fmean(int(r["pass_at_1"]) for r in receipts[k]["rows"] if r["cohort"] == cohort) for k in keys]
        bars = axis.bar(keys, values, color=[colors[k] for k in keys])
        axis.set(title=f"{cohort.title()} tasks (not human gold)", ylim=(0, 1.15), ylabel="Pass@1")
        axis.set_yticks([0, .25, .5, .75, 1], labels=["0%", "25%", "50%", "75%", "100%"])
        for bar, value, key in zip(bars, values, keys, strict=True):
            n = sum(r["cohort"] == cohort for r in receipts[key]["rows"])
            axis.text(bar.get_x() + bar.get_width()/2, value + .03, f"{_pct(value)}\nn={n}", ha="center", fontsize=9)
    fig.suptitle(label + "One completion per item; same frozen task set")
    fig.savefig(folder / "pass_at_1.png", dpi=170)
    plt.close(fig)
    if comparisons is None:
        return
    base, tuned = receipts["base"]["rows"], receipts["tuned"]["rows"]
    topics = sorted({r["topic"] for r in base})
    deltas, labels = [], []
    for topic in topics:
        pairs = [(a, b) for a, b in zip(base, tuned, strict=True) if a["topic"] == topic]
        deltas.append(fmean(int(b["pass_at_1"]) - int(a["pass_at_1"]) for a, b in pairs))
        labels.append(f"{topic} (n={len(pairs)})")
    fig, ax = plt.subplots(figsize=(10, max(4, len(topics) * .45)), layout="constrained")
    ax.barh(labels, deltas, color=["#2b806b" if v >= 0 else "#a94141" for v in deltas])
    ax.axvline(0, color="#444444", linewidth=1)
    ax.set(xlim=(-1, 1), xlabel="Tuned minus base pass@1", title=label + "Topic differences, exploratory small samples")
    fig.savefig(folder / "topic_delta.png", dpi=170)
    plt.close(fig)
    matrix = [[0, 0], [0, 0]]
    for a, b in zip(base, tuned, strict=True):
        matrix[int(a["pass_at_1"])][int(b["pass_at_1"]) ] += 1
    fig, ax = plt.subplots(figsize=(5, 4), layout="constrained")
    ax.imshow(matrix, cmap="Blues", vmin=0)
    ax.set(xticks=[0, 1], xticklabels=["Fail", "Pass"], yticks=[0, 1], yticklabels=["Fail", "Pass"],
           xlabel="Tuned result", ylabel="Base result", title=label + "Paired repair outcomes")
    for y in range(2):
        for x in range(2):
            text_color = "white" if matrix[y][x] > max(map(max, matrix)) / 2 else "#111111"
            ax.text(x, y, str(matrix[y][x]), ha="center", va="center", color=text_color, fontsize=16)
    fig.savefig(folder / "paired_transitions.png", dpi=170)
    plt.close(fig)


def _examples(receipts: dict, data: list[dict]) -> tuple[str, dict]:
    if "base" not in receipts or "tuned" not in receipts:
        return "# Repair examples\n\nPaired examples are unavailable until both evaluations exist. No wins are invented.\n", {"wins_available": None, "other_cases_available": None}
    pairs = list(zip(receipts["base"]["rows"], receipts["tuned"]["rows"], strict=True))
    wins = [(a, b) for a, b in pairs if not a["pass_at_1"] and b["pass_at_1"]]
    others = [(a, b) for a, b in pairs if not (not a["pass_at_1"] and b["pass_at_1"])]
    others.sort(key=lambda pair: (not (pair[0]["pass_at_1"] and not pair[1]["pass_at_1"]), pair[0]["id"]))
    expected = {r["id"]: r for r in data}
    chunks = ["# Repair examples", "Cases are selected deterministically by ID. Show up to five wins and two regressions or unchanged cases. Fewer are shown when fewer exist. These are generated task references, not human gold."]
    for label, items in (("Win", wins[:5]), ("Regression or unchanged", others[:2])):
        for a, b in items:
            item = expected[a["id"]]
            chunks.extend([f"## {label}: {_cell(a['id'])}",
                           f"Cohort: {a['cohort']}. Base pass: {bool(a['pass_at_1'])}. Tuned pass: {bool(b['pass_at_1'])}."])
            # HTML-escaped text also prevents output-supplied Markdown from creating links or scripts.
            def code(value):
                return "<pre>" + html.escape(str(value)).replace("|", "&#124;").replace("\n", "<br>") + "</pre>"
            chunks.append("| Input | Base output | Tuned output | Reference repair |\n|---|---|---|---|\n| " + " | ".join(code(v) for v in (item.get("buggy_code", "Unavailable"), a["output"], b["output"], item.get("reference_code", "Unavailable"))) + " |")
    return "\n\n".join(chunks), {"wins_available": len(wins), "other_cases_available": len(others), "wins_shown": min(5, len(wins)), "other_cases_shown": min(2, len(others))}


def build_pack(evidence_dir: str | Path, data_path: str | Path, output_dir: str | Path | None = None,
               *, blocker: str | Path | None = None, n_resamples: int = 10000) -> dict:
    """Generate artifacts, failing closed on mismatched or partial evaluations."""
    evidence, frozen = Path(evidence_dir), Path(data_path)
    output = Path(output_dir) if output_dir else evidence
    data, digest = _rows(frozen), sha256(frozen)
    receipts, inputs = {}, {"test.jsonl": digest}
    # This is the frozen configuration to use when serving is admitted. It is
    # recorded even for a blocked run and never presented as execution evidence.
    from labs.lab04.run_cloud import MODEL, VERSION, OPTIONS
    expected_contract = {
        "status": "expected configuration, not execution evidence",
        "base_model": MODEL, "base_version": VERSION,
        "dataset_sha256": digest,
        "prompt_sha256": hashlib.sha256(json.dumps([r["messages"] for r in data], sort_keys=True,
                                                   ensure_ascii=False).encode()).hexdigest(),
        "grader_sha256": sha256(ROOT / "labs/lab04/grader.py"),
        "options": dict(OPTIONS), "sample_count": len(data),
    }
    for role in ("base", "tuned", "frontier"):
        path = evidence / f"{role}.json"
        if path.exists():
            receipts[role] = validate_receipt(read_json(path), data, digest)
            if not receipts[role].get("fixture"):
                grader_file = ROOT / "labs/lab04/grader.py"
                if receipts[role]["grader_sha256"] != sha256(grader_file):
                    raise ValueError("Saved grader differs from current code; reconcile before reporting")
                # Recompute from preserved outputs and frozen tests. This is
                # offline bounded interpretation, with no new model sampling.
                from labs.lab04.grader import evaluate
                expected = {r["id"]: r for r in data}
                for row in receipts[role]["rows"]:
                    checked = evaluate(row["output"], expected[row["id"]])
                    for key in ("passed", "total", "pass_at_1", "reward", "error"):
                        if row[key] != checked[key]:
                            raise ValueError(f"Saved score differs from regraded output: {role}/{row['id']}/{key}")
            inputs[path.name] = sha256(path)
    if "tuned" in receipts and "base" not in receipts:
        raise ValueError("Tuned results cannot be reported without the same-model base")
    if receipts and len({bool(r.get("fixture")) for r in receipts.values()}) != 1:
        raise ValueError("Do not combine fixture and live evaluations")
    if "frontier" in receipts and "base" in receipts:
        for key in CONTRACT:
            if receipts["base"][key] != receipts["frontier"][key]:
                raise ValueError(f"Frontier comparison differs in {key}")
    comparisons = compare(receipts["base"], receipts["tuned"], n_resamples=n_resamples) if "tuned" in receipts else None
    blocker_path = Path(blocker) if blocker else evidence / "blocker.json"
    blocker_record = read_json(blocker_path) if blocker_path.exists() else None
    if blocker_record is not None:
        if not isinstance(blocker_record, dict) or not isinstance(blocker_record.get("reason"), str) or not blocker_record["reason"].strip() or not isinstance(blocker_record.get("evidence"), list) or not blocker_record["evidence"]:
            raise ValueError("A blocker record needs a reason and evidence references")
        for reference in blocker_record["evidence"]:
            if not isinstance(reference, str) or not reference:
                raise ValueError("Blocker evidence must name existing local receipt files")
            source_file = next((parent / reference for parent in (evidence, blocker_path.parent, ROOT)
                                if (parent / reference).is_file()), None)
            if source_file is None:
                raise ValueError("Blocker evidence must name existing local receipt files")
            inputs[reference] = sha256(source_file)
        inputs[blocker_path.name] = sha256(blocker_path)
    status = "paired_evaluation" if comparisons else "blocked" if blocker_record else "incomplete"
    output.mkdir(parents=True, exist_ok=True)
    # Delete only this generator's known artifacts, so a newly incomplete pack
    # cannot leave stale tuned charts or a training curve beside it.
    for name in GENERATED:
        (output / name).unlink(missing_ok=True)
    for name in CHARTS:
        (output / "charts" / name).unlink(missing_ok=True)
    fixture = bool(receipts and next(iter(receipts.values())).get("fixture"))
    heading = "# Lab 4 evidence: " + ("FIXTURE ONLY" if fixture else status.replace("_", " "))
    lines = [heading, "Pass@1 is the share of tasks whose first completion passes every hidden test. The edit penalty affects reward, not this correctness metric.",
             "Synthetic and realistic tasks are shown together. The realistic slice is original workshop material, not human gold. These small samples are smoke tests."]
    if not comparisons:
        missing = [role for role in ("base", "tuned") if role not in receipts]
        lines.append("**No before/after improvement is claimed.** Missing evaluation: " + ", ".join(missing) + ". A missing result is not a zero score, and no paired confidence interval can be calculated.")
        if blocker_record:
            lines.append("Recorded blocker: " + blocker_record["reason"])
            lines.append("Evidence references: " + "; ".join(str(x) for x in blocker_record["evidence"]))
    table = ["| Cohort | n | Base pass@1 | Tuned pass@1 | Frontier reference | Tuned minus base, paired 95% CI | Conclusion |", "|---|---:|---:|---:|---:|---|---|"]
    for cohort in (*COHORTS, "all"):
        count = sum(cohort == "all" or r["cohort"] == cohort for r in data)
        values = {}
        for role in ("base", "tuned", "frontier"):
            rows = [r for r in receipts.get(role, {}).get("rows", []) if cohort == "all" or r["cohort"] == cohort]
            values[role] = _pct(fmean(int(r["pass_at_1"]) for r in rows)) if rows else "Unavailable"
        interval, conclusion = "Unavailable", "Not evaluated"
        if comparisons:
            ci = comparisons[cohort]["paired_interval"]
            interval = f"{ci['difference']*100:+.1f} pp [{ci['ci_low']*100:+.1f}, {ci['ci_high']*100:+.1f}]"
            conclusion = ci["conclusion"]
        table.append(f"| {cohort} | {count} | {values['base']} | {values['tuned']} | {values['frontier']} | {interval} | {conclusion} |")
    lines.append("\n".join(table))
    lines.append("Intervals use a paired percentile bootstrap over task IDs, nominal 95% coverage, seed 42. They are exploratory: correlated finance topics, a constrained interpreter and the small set limit generalization. Report improvement only when that cohort's interval lies above zero; an interval containing zero means no significant difference.")
    if receipts:
        drops = [f"{role}: {100*(fmean(int(r['pass_at_1']) for r in receipt['rows'] if r['cohort']=='synthetic') - fmean(int(r['pass_at_1']) for r in receipt['rows'] if r['cohort']=='realistic')):+.1f} percentage-point drop" for role, receipt in receipts.items()]
        lines.append("Synthetic minus realistic pass rate: " + "; ".join(drops) + ". A negative drop means the realistic slice scored higher.")
        lines.append("| Role | Model | Version | Deployment | Evaluation date |\n|---|---|---|---|---|\n" + "\n".join(
            "| " + " | ".join(_cell(v) for v in (role, r["model"], r["version"], r["deployment"], r["at"])) + " |" for role, r in receipts.items()))
        failures = {role: dict(Counter(str(row.get("error")) for row in receipt["rows"] if row.get("error"))) for role, receipt in receipts.items()}
        lines.append("Candidate execution errors remain in the denominator. Unsupported syntax and limit rejections are evaluator limitations, not proof that a finance algorithm is wrong. Error counts: `" + json.dumps(failures, sort_keys=True) + "`.")
    lines.append(f"Frozen test SHA-256: `{digest}`. The current expected evaluation contract, including prompt and grader hashes and exact options, and the input receipt hashes are in [manifest.json](manifest.json). Expected configuration is not execution evidence; completed evaluations are recorded separately when available.")
    lines.append("## Sources\n\n- [Workshop evidence contract](../../the build plan (not published)#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)\n- [Microsoft Foundry cost management](" + SOURCE + ")\n- Local evaluation receipts and frozen test data named in the manifest.")
    markdown = "\n\n".join(lines)
    _write(output / "scorecard.md", markdown)
    import mistune
    body = mistune.create_markdown(escape=True, plugins=["table"])(markdown)
    _write(output / "scorecard.html", '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Lab 4 evidence</title><style>body{font:16px/1.55 system-ui;max-width:1120px;margin:36px auto;padding:0 24px;color:#183044}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:9px;border-bottom:1px solid #cdd9e0;text-align:left}th{background:#edf3f6}code{overflow-wrap:anywhere}a{color:#165b8f}</style><body>' + body + '</body></html>')
    examples, example_counts = _examples(receipts, data)
    _write(output / "examples.md", examples)
    price_path = evidence / "prices.json"
    rate_card = read_json(price_path) if price_path.exists() else {}
    prices = rate_card.get("prices", {})
    if price_path.exists():
        inputs[price_path.name] = sha256(price_path)
    costs = {role: _costs(receipt, prices.get(role)) for role, receipt in receipts.items()}
    money = lambda v: "UNVERIFIED" if v is None else f"{v:.6f}"
    cost_lines = ["# Cost and latency", "USD estimates use recorded successful usage and dated rates, not invoices. Missing rates or hosting duration remain UNVERIFIED. Cost per 1,000 allocates the recorded evaluation hosting window to this small run; it is not a steady-state rate.",
                  "| Role | Input tokens | Output tokens | Token USD | Hosting USD | USD per 1,000 | p50 seconds | p95 seconds |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for role, cost in costs.items():
        cost_lines.append(f"| {role} | {cost['input_tokens']} | {cost['output_tokens']} | {money(cost['token_usd'])} | {money(cost['hosting_usd'])} | {money(cost['per_1000_usd'])} | {cost['p50_seconds']:.3f} | {cost['p95_seconds']:.3f} |")
    if not costs:
        cost_lines.append("No evaluation usage is available.")
    cost_lines += ["", "Training estimate = job-hours × tier price. Serving estimate = input tokens × input rate / 1,000,000 + output tokens × output rate / 1,000,000 + hosting hours × hourly rate. Include grader calls, probes and retries separately. See [SPEND.md](../SPEND.md) for the complete operation ledger.",
                   "Break-even volume against a chosen reference = additional fixed training and hosting cost / (reference variable cost per item - tuned variable cost per item), only when the denominator is positive. No numeric break-even is claimed without all rates, a serving period and comparable quality.",
                   "## Rate assumptions", "```json\n" + json.dumps(rate_card, indent=2, sort_keys=True) + "\n```", "## Sources\n\n- [Microsoft Foundry cost management](" + SOURCE + ")\n- Dated rate sources in prices.json when present.\n- Local usage receipts named in manifest.json."]
    _write(output / "cost_latency.md", "\n".join(cost_lines))
    if receipts:
        _chart(output, receipts, comparisons)
    training_path = evidence / "training-metrics.json"
    training = None
    if training_path.exists():
        telemetry = read_json(training_path)
        if not isinstance(telemetry, dict) or not telemetry.get("job_id") or not telemetry.get("source_receipt"):
            raise ValueError("Training metrics need a job_id and source_receipt")
        source_reference = telemetry["source_receipt"]
        if not isinstance(source_reference, str):
            raise ValueError("Training source_receipt must name an existing local file")
        source_file = next((parent / source_reference for parent in (evidence, ROOT)
                            if (parent / source_reference).is_file()), None)
        if source_file is None:
            raise ValueError("Training source_receipt must name an existing local file")
        points = telemetry.get("points", [])
        if not points:
            raise ValueError("Training metrics contain no real points")
        metric = telemetry.get("metric")
        if metric not in {"reward", "loss"}:
            raise ValueError("Training metric must be reward or loss")
        for row in points:
            _number(row.get("step"), "training step")
            value = row.get("value")
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError("Training values must be finite")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
        ax.plot([r["step"] for r in points], [r["value"] for r in points], marker=".")
        ax.set(xlabel="Service step", ylabel=metric.title(), title="Recorded training telemetry, not heldout quality")
        fig.savefig(output / "training.png", dpi=170)
        plt.close(fig)
        inputs[training_path.name] = sha256(training_path)
        inputs[source_reference] = sha256(source_file)
        training = {"job_id": telemetry["job_id"], "metric": metric, "points": len(points), "source_receipt": telemetry["source_receipt"]}
    manifest = {
        "schema_version": 1, "status": status, "fixture": fixture,
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"), "n": len(data),
        "cohorts": dict(Counter(r["cohort"] for r in data)), "human_gold": False,
        "input_sha256": inputs, "expected_evaluation_contract": expected_contract,
        "paired_comparisons": comparisons, "blocker": blocker_record,
        "evaluations": {role: {k: v for k, v in r.items() if k != "rows"} for role, r in receipts.items()},
        "costs": costs, "rate_card": rate_card, "examples": example_counts,
        "training_telemetry": training,
        "unavailable": (["paired before/after results", "paired confidence interval"] if not comparisons else []) + ([] if training else ["training curve: no sourced telemetry provided"]),
        "artifacts_sha256": {},
    }
    for name in GENERATED[:-2]:
        path = output / name
        if path.exists():
            manifest["artifacts_sha256"][name] = sha256(path)
    for path in [output / "training.png", *(output / "charts" / name for name in CHARTS)]:
        if path.exists():
            manifest["artifacts_sha256"][path.relative_to(output).as_posix()] = sha256(path)
    _write(output / "manifest.json", json.dumps(manifest, indent=2, sort_keys=True))
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=ROOT / "evidence/lab04")
    parser.add_argument("--data", type=Path, default=ROOT / "data/packs/mai-code-repair/test.jsonl")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--blocker", type=Path)
    parser.add_argument("--resamples", type=int, default=10000)
    args = parser.parse_args()
    manifest = build_pack(args.evidence, args.data, args.output, blocker=args.blocker, n_resamples=args.resamples)
    print(json.dumps({"status": manifest["status"], "n": manifest["n"], "unavailable": manifest["unavailable"]}))


if __name__ == "__main__":
    main()
