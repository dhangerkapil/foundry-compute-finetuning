"""Build a Track B evidence index from scored snapshots, without model calls.

python -m labs.lab03_trackb.report --lab 3c --run base
python -m labs.lab03_trackb.report --lab 3d --run tuned --before base
Use --out-dir outputs/tmp-report/3c to inspect an oracle fixture separately.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re

from labs.lab03_trackb import run as runner

ROOT = runner.ROOT
MEASURES = {
    "extract_json_valid": "Valid extraction JSON",
    "extract_all_fields_exact": "All fields exact",
    "extract_critical_fields_exact": "Critical fields exact",
    "code_accuracy": "Code accuracy",
    "ticket_correct": "Ticket exact reference agreement",
    "flag_recall": "Escalation flag recall",
    "flag_precision": "Escalation flag precision",
    "stp_rate_at_target": "Straight-through at target precision",
}


def measure_labels(lab: str) -> dict[str, str]:
    labels = dict(MEASURES)
    if lab == "3d":
        labels.update(flag_recall="Review flag recall", flag_precision="Review flag precision")
    return labels


def safe_name(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", value):
        raise ValueError("Run must be a simple directory name")
    return value


def link(path: Path, out: Path) -> str:
    return Path(os.path.relpath(path.resolve(), out.resolve())).as_posix()


def read_run(lab: str, name: str) -> dict:
    path = ROOT / "evidence" / runner.LABS[lab]["name"] / safe_name(name)
    result = json.loads((path / "summary.json").read_text(encoding="utf-8"))
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    if result["manifest"] != manifest:
        raise ValueError("Summary and standalone manifest differ")
    if manifest["cases_sha256"] != runner.wf.sha256(path / "cases.jsonl"):
        raise ValueError("Scored cases changed after the manifest was written")
    result["rows"] = runner.wf.read_jsonl(path / "cases.jsonl")
    result["path"] = path
    ids = [row["id"] for row in result["rows"]]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Scored case IDs must be nonempty and unique")
    if manifest["lab"] != runner.LABS[lab]["name"] or manifest["run"] != name:
        raise ValueError("Run identity does not match its folder")
    return result


def checked_cases(lab: str, runs: list[dict]) -> dict:
    cases = {case["id"]: case for case in runner.load_cases(lab, runs[0]["manifest"]["contract"]["splits"])}
    for run in runs:
        rows = {row["id"]: row for row in run["rows"]}
        if rows.keys() != cases.keys():
            raise ValueError("Report needs the complete frozen case set")
        for key, row in rows.items():
            digest = getattr(runner, "case_sha256", runner.wf.case_sha256)(cases[key])
            if row["case_sha256"] != digest:
                raise ValueError("Source case differs from its scored snapshot")
        for split, summary in run["summary"].items():
            if summary["n"] != sum(row["split"] == split for row in rows.values()):
                raise ValueError("Summary count differs from scored snapshots")
    return cases


def money(value: float | None) -> str:
    return "unavailable" if value is None else f"USD {value:,.4f}"


def number(value) -> str:
    return "unavailable" if value is None else f"{value:.4f}" if isinstance(value, float) else str(value)


def percent(value) -> str:
    return "unavailable" if value is None else f"{100 * value:.1f}%"


def step_costs(run: dict, split: str) -> dict:
    """Allocate shared hosting by the count of hourly model calls, a scenario.

    No claim is made that this allocation measures a step's GPU occupancy.
    A missing measured hosting total or token usage remains unavailable.
    """
    summary = run["summary"][split]
    cost = summary["cost"]
    recorded = cost.get("steps", {})
    names = sorted({step for row in run["rows"] if row["split"] == split for step in row["tokens"]})
    hourly_calls = sum(info["n"] for info in recorded.values() if info["rate_card"].get("hosting_per_hour"))
    result = {}
    for step in names:
        info = recorded.get(step)
        if info is None or run["manifest"].get("oracle"):
            result[step] = {"token_usd": None, "hosting_usd": None, "per_1000_cases_usd": None,
                            "n": sum(step in row["tokens"] for row in run["rows"] if row["split"] == split)}
            continue
        hourly = bool(info["rate_card"].get("hosting_per_hour"))
        if hourly and hourly_calls <= 0:
            raise ValueError("Hourly cost allocation needs a positive call count")
        hosting = (None if cost.get("hosting_usd") is None else cost["hosting_usd"] * info["n"] / hourly_calls) if hourly else 0.0
        source_hosting = run["manifest"].get("step_hosting_usd")
        if source_hosting is not None:
            allocated = source_hosting.get(step)
            hosting = None if allocated is None else allocated * summary["n"] / len(run["rows"])
        total = None if hosting is None or info.get("token_usd") is None else hosting + info["token_usd"]
        result[step] = {"token_usd": info.get("token_usd"), "hosting_usd": hosting,
                        "per_1000_cases_usd": total * 1000 / summary["n"] if total is not None else None,
                        "n": info["n"], "rate_card": info["rate_card"]}
    return result


def decision_costs(run: dict, split: str, *, daily_cases: int = 10000, retained_hours: float = 24.0) -> dict:
    """Common volume/retention scenario: charge each distinct deployment once."""
    summary = run["summary"][split]
    groups = {}
    for step, card in run["manifest"]["price_routes"].items():
        name = run["manifest"]["model_provenance"][step]["name"]
        item = groups.setdefault(name, {"rate": card.get("hosting_per_hour", 0.0), "steps": []})
        if item["rate"] != card.get("hosting_per_hour", 0.0):
            raise ValueError("Shared deployment has conflicting hourly rates")
        item["steps"].append(step)
    allocated = {step: item["rate"] * retained_hours / len(item["steps"]) / daily_cases * 1000
                 for item in groups.values() for step in item["steps"]}
    steps = {}
    for step, usage in summary["cost"]["steps"].items():
        token = usage["token_usd"]
        token = None if token is None else token / summary["n"] * 1000
        steps[step] = {"tokens_per_1000_usd": token, "hosting_per_1000_usd": allocated[step],
                       "per_1000_cases_usd": None if token is None else token + allocated[step]}
    known = all(s["per_1000_cases_usd"] is not None for s in steps.values())
    model = sum(s["per_1000_cases_usd"] for s in steps.values()) if known else None
    labour = summary["cost"]["labour_usd"] / summary["n"] * 1000
    accepted = summary["accepted_cases"] / summary["n"]
    return {"daily_cases": daily_cases, "retained_hours": retained_hours, "steps": steps,
            "distinct_deployments": len(groups), "model_per_1000_usd": model,
            "assumed_labour_per_1000_usd": labour,
            "per_accepted_case_usd": None if model is None or not accepted else (model + labour) / (1000 * accepted)}


def source_list(run: dict, out: Path, lab: str) -> list[str]:
    return ["## Sources", "", f"- [Scored manifest]({link(run['path'] / 'manifest.json', out)})",
            f"- [Per-case snapshots]({link(run['path'] / 'cases.jsonl', out)})",
            f"- [Frozen data provenance]({link(ROOT / 'data/packs/b-extract/README.md', out)})",
            f"- [Workshop evidence standard]({link(ROOT / 'the build plan (not published)', out)}#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)",
            f"- [Participant guide]({link(ROOT / ('docs/labs/lab0' + lab + '.md'), out)})",
            f"- [Dated price evidence]({link(ROOT / 'evidence/lab00/prices.json', out)})",
            "- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)",
            "- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)", ""]


def same_deployments(runs: list[dict]) -> bool:
    return len(runs) == 2 and runs[0]["manifest"]["deployments"] == runs[1]["manifest"]["deployments"]


def appetite_agreement_lines(comparison: dict, *, title: str) -> list[str]:
    independent = comparison.get("mode") == "independent_base_repeat"
    lines = ["### " + title, "",
             "These are fresh, independently sampled appetite responses from the same untuned deployment. "
             "Agreement measures sampling stability, not accuracy or a tuning benefit." if independent else
             "These appetite rows are frozen from the comparison source. Their agreement confirms controlled row reuse, "
             "not independently sampled stability or a tuning benefit.", "",
             "| Split | Submissions | Both valid | Raw output agreement | Valid advisory agreement | Recommendation agreement |",
             "|---|---:|---:|---:|---:|---:|"]
    for split in ("test", "realistic"):
        part = comparison.get("by_split", {}).get(split, {})
        n = part.get("n", 0)
        values = [percent(part.get(key) if n else None) for key in
                  ("raw_output_agreement", "valid_advisory_agreement", "recommendation_agreement")]
        lines.append(f"| {split} | {n} | {part.get('both_valid', 0)} | " + " | ".join(values) + " |")
    lines += ["", "Every agreement uses all submissions as its denominator. Invalid outputs count as disagreements "
              "for advisory and recommendation agreement. Matching raw text alone does not make an output valid.", ""]
    return lines


def scorecard(runs: list[dict], paired: dict | None, lab: str, out: Path, repeat: dict | None = None,
              appetite_pair: dict | None = None) -> str:
    current = runs[-1]
    measures = measure_labels(lab)
    oracle = current["manifest"].get("oracle")
    title = "Offline oracle fixture" if oracle else "Measured workflow evidence"
    lines = [f"# Lab {lab.upper()} {title.lower()}", "", f"Status: **{current['manifest']['status']}**.", "",
             "Synthetic test cases and agent-written realistic stand-ins are shown together. Neither is human gold.", ""]
    if oracle:
        lines += ["**These are supplied gold answers, not model scores. No paid model was called.**", ""]
    elif paired is None:
        lines += ["**Provisional: no paired tuned result is available. No improvement or significance claim is made.**", ""]
    for run in runs:
        manifest = run["manifest"]
        note = manifest["model_note"]
        if paired and manifest.get("variant") == "base":
            note = "Historical baseline note, preserved from before training completed: " + note
        lines += [f"## Run `{manifest['run']}`", "", note, "",
                  f"Deployment and model provenance: [manifest]({link(run['path'] / 'manifest.json', out)}). "
                  + manifest.get("lineage", {}).get("qualification", "Model equivalence is not established."), "",
                  "| Measure | Synthetic test | Realistic stand-ins |", "|---|---:|---:|"]
        for key, label in (("n", "Cases"), *measures.items(), ("review_minutes_per_case", "Assumed review minutes/case"),
                           ("call_errors", "Call errors")):
            values = [run["summary"].get(split, {}).get(key) for split in ("test", "realistic")]
            fmt = percent if key in MEASURES else number
            lines.append(f"| {label} | {fmt(values[0])} | {fmt(values[1])} |")
        grounding_key = "complaint_quotes_grounded" if lab == "3c" else "fnol_page_ref_exact"
        grounding_label = "Complaints with every issue quote grounded" if lab == "3c" else "FNOL page reference exact"
        grounded = [run["summary"].get(split, {}).get("grounding", {}).get(grounding_key) for split in ("test", "realistic")]
        lines.append(f"| {grounding_label} | {percent(grounded[0])} | {percent(grounded[1])} |")
        lines += ["", "A straight-through gate needs the recorded minimum case count and precision target. "
                  "An unavailable gate result is not evidence that the target was met.", ""]
        if lab == "3c":
            lines += ["The primary ticket measure requires exact issue arrays, including quote boundaries and order. "
                      "It is reference agreement, not a human judgement of semantic correctness. Alternative grounded spans can fail it "
                      f"([interpretation and post-hoc diagnostic]({link(ROOT / 'evidence/lab03c/INTERPRETATION.md', out)})).", ""]
            lines += ["### Notice flags against separate metadata labels", "", "| Flag | Test hits/gold | Realistic hits/gold |", "|---|---:|---:|"]
            for flag in runner.NOTICE_KEYS:
                cols = []
                for split in ("test", "realistic"):
                    entry = run["summary"].get(split, {}).get("per_flag_recall", {}).get(flag, {"gold": 0, "missed": 0})
                    cols.append(f"{entry['gold'] - entry['missed']}/{entry['gold']}" if entry["gold"] else "no positive cases")
                lines.append(f"| {flag} | {cols[0]} | {cols[1]} |")
            lines += ["", "The detector cues are template-derived. Initial rule development saw holdout text, so the "
                      "test and realistic sets are now diagnostics, not independent evidence of generalisation "
                      f"([rule provenance]({link(ROOT / 'labs/lab03c_complaints/rules.py', out)})). "
                      "Flags are scored against separate pack metadata labels. Extra flags are conservative review candidates, "
                      "not proven legal notices. Clock dates come only from the recorded ingress envelope; "
                      "missing receipt dates remain UNKNOWN "
                      f"([rule contract]({link(ROOT / 'labs/lab03c_complaints/rules.py', out)})).", ""]
        else:
            lines += ["### Review flags: completeness, injury and coding", "",
                      "| Flag | Test hits/gold | Test extra | Realistic hits/gold | Realistic extra |", "|---|---:|---:|---:|---:|"]
            extra = {split: Counter(flag for row in run["rows"] if row["split"] == split
                                    for flag in row.get("flags_extra", [])) for split in ("test", "realistic")}
            flags = sorted({flag for part in run["summary"].values() for flag in part.get("per_flag_recall", {})}
                           | {flag for counts in extra.values() for flag in counts})
            for flag in flags:
                cols = []
                for split in ("test", "realistic"):
                    entry = run["summary"].get(split, {}).get("per_flag_recall", {}).get(flag, {})
                    gold = entry.get("gold", 0)
                    cols.append(f"{gold - entry.get('missed', 0)}/{gold}" if gold else "no positive cases")
                    cols.append(str(extra[split][flag]))
                lines.append(f"| {flag} | " + " | ".join(cols) + " |")
            lines += ["", "These are intake review flags, not regulatory escalation flags. Hits count recovered gold flags; "
                      "extra flags are predicted without a matching gold flag. A split with no positive cases has no measurable recall. "
                      "Completeness rules read extracted fields, "
                      "so an invented value can hide a missing fact and suppress its review flag "
                      f"([rules]({link(ROOT / 'labs/lab03d_claims/rules.py', out)}), "
                      f"[scored cases]({link(run['path'] / 'cases.jsonl', out)})).", ""]
            lines += ["### Prompted appetite check on submissions", "", "| Measure | Synthetic test | Realistic stand-ins |", "|---|---:|---:|"]
            for key, label in (("n", "Submissions"), ("valid", "Valid advisory JSON"), ("correct", "Exact advisory result"),
                               ("recommendation_accuracy", "Recommendation accuracy")):
                values = [run["summary"].get(split, {}).get("appetite", {}).get(key) for split in ("test", "realistic")]
                fmt = number if key == "n" else percent
                lines.append(f"| {label} | {fmt(values[0])} | {fmt(values[1])} |")
            lines += ["", "| Gold recommendation class | Synthetic recall (n) | Realistic recall (n) |", "|---|---:|---:|"]
            for label in ("refer", "request_information", "manual_review"):
                values = []
                for split in ("test", "realistic"):
                    entry = run["summary"].get(split, {}).get("appetite", {}).get("per_recommendation_recall", {}).get(label, {})
                    n = entry.get("n", 0)
                    values.append(f"{percent(entry.get('recall') if n else None)} (n={n})")
                lines.append(f"| {label} | {values[0]} | {values[1]} |")
            lines += ["", "The appetite guideline stays prompted. It produces advisory review work and cannot determine "
                      f"coverage, liability or payment ([guideline]({link(ROOT / 'labs/lab03d_claims/appetite-guideline.md', out)})).", ""]
            lines += ["The frozen W5 submission schema has no gold page-reference target. Supplementary literal source spans "
                      f"are not trained or scored as gold pages ([schema]({link(ROOT / 'data/schemas/b-extract.submission.schema.json', out)})).", ""]
            appetite_source = manifest.get("appetite_source")
            if appetite_source:
                lines += [f"Appetite rows reused from run `{appetite_source['run']}`. The recorded source manifest, "
                          "case and call digests bind the exact advisory rows. Later tuned or mixed variants must use "
                          "these same rows to isolate extractor and coder changes "
                          f"([import provenance]({link(run['path'] / 'manifest.json', out)})).", ""]
            elif not oracle:
                lines += ["This run sampled its own appetite responses. A same-deployment repeat can change them. "
                          "The repeat diagnoses that variation; later tuned and mixed variants must import the chosen "
                          "base appetite rows rather than sample them again.", ""]
    if paired:
        lines += ["## Paired changes", "", "After minus before, using the same frozen cases, prompts and scoring contract. "
                  "A gain is an improvement only when the entire paired 95% confidence interval is above zero. "
                  "An interval containing zero means **no significant difference**.", "",
                  "| Split | Measure | Difference | Paired 95% CI | Conclusion |", "|---|---|---:|---|---|"]
        if same_deployments(runs):
            lines[-2:-2] = ["These runs use the same deployments. This is a repeatability comparison, not a fine-tuning gain.", ""]
        for split, comparisons in paired.items():
            for key, value in comparisons.items():
                if not isinstance(value, dict) or "ci_low" not in value:
                    continue
                conclusion = value["conclusion"]
                if same_deployments(runs) and conclusion != "no significant difference":
                    conclusion = "higher repeat score" if value["difference"] > 0 else "lower repeat score"
                lines.append(f"| {split} | {key} | {value['difference']:+.4f} | "
                             f"[{value['ci_low']:+.4f}, {value['ci_high']:+.4f}] | {conclusion} |")
        lines += ["", "These small, templated samples are smoke tests. The percentile bootstrap assumes independent cases; "
                  "shared templates and serving differences limit generalisation.", ""]
    if repeat:
        frozen_repeat_appetite = (repeat.get("appetite_comparison") or {}).get("mode") == "frozen_base_repeat"
        repeat_note = ("The extractor and coder are freshly sampled. Appetite rows are reused, so this pair "
                       "does not measure appetite sampling variation. " if frozen_repeat_appetite else
                       "Fresh calls to the same untuned deployments measure run-to-run variation. ")
        lines += ["## Untuned repeatability beside the workflow change", "",
                  repeat_note +
                  "Read this interval beside any base-to-tuned interval. A measured difference alone does not establish "
                  "a causal fine-tuning gain; model-version and serving differences also remain.", "",
                  "| Split | Measure | Base-repeat minus base | Repeat paired 95% CI | Selected after minus before | Selected paired 95% CI |",
                  "|---|---|---:|---|---:|---|"]
        for split, comparisons in repeat["comparisons"].items():
            for key, value in comparisons.items():
                if not isinstance(value, dict) or "ci_low" not in value:
                    continue
                selected = (paired or {}).get(split, {}).get(key)
                selected_delta = f"{selected['difference']:+.4f}" if selected else "unavailable"
                selected_ci = f"[{selected['ci_low']:+.4f}, {selected['ci_high']:+.4f}]" if selected else "unavailable"
                lines.append(f"| {split} | {key} | {value['difference']:+.4f} | "
                             f"[{value['ci_low']:+.4f}, {value['ci_high']:+.4f}] | {selected_delta} | {selected_ci} |")
        lines += ["", f"Repeat source: [base]({link(repeat['paths'][0] / 'manifest.json', out)}) and "
                  f"[base-repeat]({link(repeat['paths'][1] / 'manifest.json', out)}).", ""]
    repeat_appetite = (repeat or {}).get("appetite_comparison")
    if lab == "3d":
        if repeat_appetite:
            repeat_title = ("Independent appetite repeatability" if repeat_appetite.get("mode") == "independent_base_repeat"
                            else "Frozen appetite control in the base repeat")
            lines += appetite_agreement_lines(repeat_appetite, title=repeat_title)
        if appetite_pair and (not repeat_appetite or appetite_pair.get("mode") != "independent_base_repeat"):
            title = "Selected appetite row comparison" if appetite_pair.get("mode") == "independent_base_repeat" else "Frozen appetite row control"
            lines += appetite_agreement_lines(appetite_pair, title=title)
        if not repeat_appetite and not appetite_pair:
            lines += ["**Appetite repeat agreement: pending.** No validated independent base/base-repeat pair is included.", ""]
    lines += ["## Charts", "", "![Workflow metrics, with both data splits](charts/metrics.png)", "",
              "![Per-field exact match, with both data splits](charts/fields.png)", "",
              "![Code confusion counts, with both data splits](charts/confusion.png)", "",
              "The confusion chart groups less frequent labels as OTHER. Its OTHER diagonal can include errors "
              "between omitted labels. Use the [complete nonzero counts](charts/confusion-counts.csv) for class-level analysis.", ""]
    if paired:
        lines += ["### Paired field and class deltas", "", "After minus before, in percentage points. "
                  "Each label shows its denominator in each split. A class absent from a split is unavailable, "
                  "not a zero change. Class recall covers labels present in the scored gold set. These are point "
                  "differences, not confidence intervals or causal fine-tuning claims.", "",
                  "![Paired field exact-match deltas](charts/field-deltas.png)", "",
                  "![Paired class recall deltas](charts/class-deltas.png)", "",
                  "[Delta values, denominators and run provenance](charts/deltas.json)", ""]
    else:
        lines += ["**Field and class delta charts: unavailable.** A paired model after-run is required. "
                  "Missing before/after evidence is not plotted as zero change.", ""]
    lines += source_list(current, out, lab)
    return "\n".join(lines)


def costs_markdown(runs: list[dict], out: Path, lab: str) -> str:
    lines = [f"# Lab {lab.upper()} cost and latency", "",
             "Token charges come from each run's recorded rate card and usage. The whole-run hosting amount is "
             "allocated to splits by case count by the scorer, then to hourly model steps by call count here. "
             "That allocation is a scenario, not measured GPU occupancy. Missing hosting or usage stays unavailable "
             f"([price evidence]({link(ROOT / 'evidence/lab00/prices.json', out)}), "
             "[Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).", "",
             "Deterministic ingest, rules and queue code make no model calls; their CPU, storage and engineering costs "
             "were not measured. They are not priced as a free deployed service. Latency percentiles are per model call, "
             "not total workflow or human-review elapsed time.", "",
             "The saved base used concurrency 8 on one GPU; the tuned run used concurrency 2 on its serverless models. "
             "Latency differences therefore include request load and serving-route differences as well as model version "
             f"([base arguments]({link(ROOT / 'evidence/lab03c/live-phases.json', out)}), "
             f"[tuned arguments]({link(ROOT / ('evidence/lab0' + lab + '/tuned/execution.json'), out)})). "
             "Replayed variants reuse source call latencies and are not fresh latency benchmarks.", ""]
    allocation = ROOT / "evidence/lab03c/cost-allocation.json"
    if allocation.exists() and any(run["manifest"]["run"] in {"base", "base-repeat"} for run in runs):
        lines += ["The initial 3C/3D base and base-repeat GPU allocation includes the full recorded resource lifetime, "
                  "from creation through confirmed deletion, including provisioning, idle and deletion time. It is split "
                  "among the four sequential live phases by their wall-clock seconds, not measured GPU occupancy "
                  f"([shared lifetime allocation receipt]({link(allocation, out)})). The per-step call-count allocation "
                  "in this report is a further serving-cost scenario.", ""]
    lines += ["## Common basis for the priced decision", "",
              "The decision uses 10,000 workflow cases per day with every required deployment retained for 24 hours. "
              "These are planning assumptions, not a throughput benchmark. Each distinct deployment is charged once: "
              "both base steps share one GPU, the full tuned workflow has two tuned deployments, and a mixed workflow "
              "still needs the whole base GPU plus one tuned deployment. Shared hosting is allocated equally to its steps. "
              "Token usage comes from the frozen calls. Training amortisation and engineering costs are excluded. "
              "The same volume and retention apply to both arms; historical allocations below do not drive the decision.", "",
              "| Run | Split | Model USD/1,000 cases | Assumed review USD/1,000 | USD/accepted case |",
              "|---|---|---:|---:|---:|"]
    for value in runs:
        for split in ("test", "realistic"):
            if split in value["summary"] and value["manifest"].get("model_provenance"):
                scenario = decision_costs(value, split)
                lines.append(f"| {value['manifest']['run']} | {split} | {money(scenario['model_per_1000_usd'])} | "
                             f"{money(scenario['assumed_labour_per_1000_usd'])} | {money(scenario['per_accepted_case_usd'])} |")
    for run in runs:
        lines += [f"## `{run['manifest']['run']}`", "", "| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"]
        for split in ("test", "realistic"):
            if split not in run["summary"]:
                continue
            summary = run["summary"][split]
            for step, cost in step_costs(run, split).items():
                latency = summary.get("step_latency", {}).get(step, {})
                lines.append(f"| {split} | {step} | {cost['n']} | {money(cost['token_usd'])} | {money(cost['hosting_usd'])} | "
                             f"{money(cost['per_1000_cases_usd'])} | {number(latency.get('p50'))} | {number(latency.get('p95'))} |")
        if run["manifest"].get("hosting_allocation") and not run["manifest"].get("composition"):
            lines += ["", "Tuned hosting uses the measured busy window for the two existing deployments. "
                      "Idle retention is excluded and belongs to the shared lifecycle owner. The baseline includes its "
                      "full GPU lifetime, so these costs are serving scenarios with different allocation boundaries, "
                      "not a like-for-like deployment saving or additional paid hosting "
                      f"([allocation]({link(run['path'] / 'manifest.json', out)})).", ""]
        if run["manifest"].get("step_hosting_usd"):
            lines += ["", "This offline composition preserves each selected step's source hosting allocation. "
                      "Copied token usage and latency are serving scenarios; the composition made no new calls "
                      f"([source bindings]({link(run['path'] / 'manifest.json', out)})).", ""]
        if run["manifest"].get("appetite_source"):
            source = run["manifest"]["appetite_source"]["run"]
            lines += ["", f"Appetite samples are imported from `{source}`. The appetite row count, token cost and latency "
                      "above describe the source calls as a serving scenario. They are not new paid appetite calls or "
                      "new latency measurements in this variant. Incremental paid appetite calls for the import are zero "
                      f"([reuse provenance]({link(run['path'] / 'manifest.json', out)})).", ""]
        lines += ["", "| Measure | Synthetic test | Realistic stand-ins |", "|---|---:|---:|"]
        for key, label in (("model_usd_per_1000_cases", "All model steps/1,000 workflow cases"),
                           ("per_accepted_case_usd", "Model plus assumed review/accepted case")):
            vals = [run["summary"].get(split, {}).get("cost", {}).get(key) for split in ("test", "realistic")]
            lines.append(f"| {label} | {money(vals[0])} | {money(vals[1])} |")
        assumption = run["manifest"]["contract"]
        lines += ["", "Review assumptions recorded before scoring: " + json.dumps(assumption["minutes_assumptions"], sort_keys=True)
                  + "; labour USD/minute: " + number(assumption["assumptions"]["labour_usd_per_minute"]) + ". "
                  "Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, "
                  "correction rates and service quality were not measured.", ""]
    lines += ["## Break-even", "", "**Unavailable.** A defensible tuning break-even needs paired evidence, "
              "amortised training cost, comparable serving costs at the intended volume and measured human-review effort. "
              "A token-only saving or an assumed review saving is not enough.", ""]
    lines += source_list(runs[-1], out, lab)
    return "\n".join(lines)


def decision_markdown(runs: list[dict], paired: dict | None, out: Path, lab: str, repeat: dict | None = None) -> str:
    run = runs[-1]
    priced = {split: decision_costs(run, split)["steps"] if run["manifest"].get("model_provenance") else step_costs(run, split)
              for split in run["summary"]}
    def price(step):
        selected = " / ".join(money(priced.get(split, {}).get(step, {}).get("per_1000_cases_usd")) for split in ("test", "realistic"))
        if paired is None or not runs[0]["manifest"].get("model_provenance"):
            return selected
        base = " / ".join(money(decision_costs(runs[0], split)["steps"].get(step, {}).get("per_1000_cases_usd"))
                          for split in ("test", "realistic"))
        return "Base " + base + "; selected tuned " + selected
    pending = ("Defer tuning decision until a tuned pair is measured; the current pair measures sampling variation"
               if paired is not None and same_deployments(runs) else
               "Defer tuning decision until paired evidence is measured" if paired is None else
               "Inspect both paired intervals and realistic errors before selecting this after-run")
    def step_decision(metric):
        if paired is None or same_deployments(runs):
            return pending
        realistic = paired.get("realistic", {}).get(metric, {})
        synthetic = paired.get("test", {}).get(metric, {})
        evidence = "Synthetic: " + synthetic.get("conclusion", "unavailable") + "; realistic: " + realistic.get("conclusion", "unavailable") + ". "
        if "regression" in (realistic.get("conclusion"), synthetic.get("conclusion")):
            return evidence + "Keep the untuned base model; do not adopt a tuned step with a significant regression"
        if realistic.get("conclusion") == "improvement":
            return evidence + "Candidate for a larger human-labelled evaluation; keep human review and the fixed precision gate"
        return evidence + "Keep the untuned base model for this PoC; the realistic evidence does not establish a gain"
    rows = [
        ("Ingest", "Keep deterministic validation", "USD 0 model calls; CPU/storage unpriced", "Frozen manifests and case IDs are validated before scoring"),
        ("Extract", step_decision("extract_all_fields_exact"), price("extract"), "Compare all-field and critical-field exact match, plus quotes or page references"),
        ("Rules", "Keep deterministic rules and conservative review", "USD 0 model calls; CPU unpriced",
         "Model output cannot authorize an outcome or remove an ingress flag" if lab == "3c" else
         "Completeness depends on extracted facts; inspect missed review flags and invented values"),
        ("Code", step_decision("code_correct") + "; evaluate label-definition retrieval on validation data", price("code"), "Review invalid labels, class errors and whole-ticket accuracy"),
    ]
    if lab == "3d":
        rows.append(("Appetite", "Keep prompted and human-reviewed; do not tune", price("appetite"),
                     "Evaluate missing-data referrals and recommendation classes separately"))
    labour = []
    for split in ("test", "realistic"):
        part = run["summary"].get(split)
        labour.append(money(1000 * part["cost"]["labour_usd"] / part["n"]) if part else "unavailable")
    rows.append(("Route/review", "Keep the simulated human queue", " / ".join(labour) + " assumed labour/1,000 cases",
                 "No actual messages, claim outcomes, credit outcomes or payments are sent"))
    lines = [f"# Lab {lab.upper()} priced step decisions", "", f"Evidence run: `{run['manifest']['run']}`. "
             + ("This is an offline oracle fixture, not evidence for an investment decision." if run["manifest"].get("oracle") else
                "The recommendation remains provisional while W5 tuned evidence is missing." if paired is None else
                "A paired difference describes these runs only, subject to their serving qualification."), "",
             "Amounts below are USD per 1,000 workflow cases, shown as synthetic test / realistic stand-ins. "
             "The decision uses the common 10,000-cases/day, 24-hour-retention scenario in "
             "[cost and latency](cost_latency.md). Historical base-lifetime and tuned busy-window allocations "
             "are reported separately and do not drive these prices. Review labour is assumed; training amortisation is excluded.", "",
             "| Step | Decision | Price | Evidence required |", "|---|---|---|---|"]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    lines += ["", "## Repeatability beside the step prices", ""]
    if repeat:
        lines += ["The repeat uses the same untuned deployments with fresh calls. Its interval measures run-to-run "
                  "variation, not a tuning benefit. Compare it with any later tuned result before a priced decision; "
                  "neither interval alone establishes a causal fine-tuning gain.", "",
                  "| Split | Step | Selected model cost/1,000 cases | Repeat minus base | Repeat paired 95% CI |",
                  "|---|---|---:|---:|---|"]
        for split in ("test", "realistic"):
            for step, metric in (("extract", "extract_all_fields_exact"), ("code", "code_correct")):
                value = repeat["comparisons"].get(split, {}).get(metric)
                delta = f"{value['difference']:+.4f}" if value else "unavailable"
                interval = f"[{value['ci_low']:+.4f}, {value['ci_high']:+.4f}]" if value else "unavailable"
                cost = money(priced.get(split, {}).get(step, {}).get("per_1000_cases_usd"))
                lines.append(f"| {split} | {step} | {cost} | {delta} | {interval} |")
        lines += ["", f"Repeat receipts: [base]({link(repeat['paths'][0] / 'manifest.json', out)}) and "
                  f"[base-repeat]({link(repeat['paths'][1] / 'manifest.json', out)}).", ""]
    else:
        lines += ["**Pending:** no validated base/base-repeat receipt is available. Untuned repeat intervals must be "
                  "measured before interpreting a later apparent tuning gain.", ""]
    flag_kind = "escalation" if lab == "3c" else "review"
    lines += ["", "**MVP gate:** stop automatic acceptance if the fixed precision target is not demonstrated, "
              f"if any {flag_kind} flag is missed or if an outcome is proposed. Obtain subject-matter-expert gold data "
              "and measured review effort before an investment decision. A correct result can be to keep prompting.", ""]
    lines += source_list(run, out, lab)
    return "\n".join(lines)


def examples_markdown(runs: list[dict], cases: dict, out: Path, lab: str) -> str:
    paired = len(runs) == 2
    rows = [{row["id"]: row for row in run["rows"]} for run in runs]
    lines = [f"# Lab {lab.upper()} {'paired' if paired else 'baseline diagnostic'} examples", ""]
    if not paired:
        lines += ["No after-run exists. These examples diagnose the recorded run. They are not wins, regressions or proof of improvement.", ""]
        groups = [("Realistic diagnostic cases", [i for i in rows[0] if cases[i]["split"] == "realistic"], 3),
                  ("Synthetic diagnostic cases", [i for i in rows[0] if cases[i]["split"] == "test"], 4)]
        order = lambda i: (rows[0][i]["ticket_correct"], i)
    else:
        wins = [i for i in rows[0] if not rows[0][i]["ticket_correct"] and rows[1][i]["ticket_correct"]]
        rest = [i for i in rows[0] if i not in wins]
        groups = [("Wins", wins, 5), ("Regressed or unchanged", rest, 2)]
        if same_deployments(runs):
            lines += ["The same deployments were sampled again. These are sampling diagnostics, not tuned wins or losses.", ""]
            groups = [("Repeat disagreements: before incorrect, after correct", wins, 5),
                      ("Other repeat outcomes", rest, 2)]
        order = lambda i: (cases[i]["split"] != "realistic", rows[-1][i]["ticket_correct"], i)
    for title, ids, n in groups:
        lines += [f"## {title}", "", f"Available: {len(ids)}. Showing at most {n}; unavailable examples are not invented.", ""]
        for key in sorted(ids, key=order)[:n]:
            snapshot = {"id": key, "split": cases[key]["split"], "case_sha256": rows[0][key]["case_sha256"],
                        "input": cases[key]["input"], "gold_fields": cases[key]["fields"], "gold_code": cases[key]["gold_code"],
                        "gold_flags": rows[0][key]["gold_flags"]}
            for index, run_rows in enumerate(rows):
                row = run_rows[key]
                snapshot["before" if paired and index == 0 else "after" if paired else "recorded_output"] = {
                    k: row.get(k) for k in ("extracted", "code", "extract_valid", "ticket_correct", "flags_missed",
                                            "flags_extra", "ticket", "appetite_output", "appetite_evaluation")}
            lines += [f"### {key}", "", "```json", json.dumps(snapshot, indent=2, ensure_ascii=False), "```", ""]
    lines += source_list(runs[-1], out, lab)
    return "\n".join(lines)


def paired_delta_metrics(runs: list[dict]) -> dict | None:
    """Per-field exact-match and per-gold-class recall changes on paired rows."""
    if len(runs) == 1:
        return None
    if len(runs) != 2 or any(run["manifest"].get("oracle") for run in runs):
        raise ValueError("Delta charts require two non-oracle scored model runs")
    before, after = ({row["id"]: row for row in run["rows"]} for run in runs)
    if (before.keys() != after.keys() or len(before) != len(runs[0]["rows"])
            or len(after) != len(runs[1]["rows"])):
        raise ValueError("Delta charts require identical unique case IDs")
    for key in before:
        a, b = before[key], after[key]
        if (a["case_sha256"] != b["case_sha256"] or a["gold_code"] != b["gold_code"]
                or a["split"] != b["split"] or a["field_hits"].keys() != b["field_hits"].keys()):
            raise ValueError("Delta chart gold labels, cases or field denominators differ")
    def metric(ids, getter):
        n = len(ids)
        first = sum(float(getter(before[key])) for key in ids) / n if n else None
        second = sum(float(getter(after[key])) for key in ids) / n if n else None
        return {"n": n, "before": first, "after": second,
                "delta": second - first if n else None}
    fields = sorted({field for row in before.values() for field in row["field_hits"]})
    classes = sorted({row["gold_code"] for row in before.values()})
    return {"definition": "after minus before; fractions, multiply by 100 for percentage points",
            "before_run": runs[0]["manifest"]["run"], "after_run": runs[1]["manifest"]["run"],
            "before_cases_sha256": runs[0]["manifest"]["cases_sha256"],
            "after_cases_sha256": runs[1]["manifest"]["cases_sha256"],
            "class_population": "Labels present in the scored gold set; n=0 within a split is unavailable",
            "fields": {field: {split: metric([key for key, row in before.items()
                                                if row["split"] == split and field in row["field_hits"]],
                                               lambda row: row["field_hits"][field])
                               for split in ("test", "realistic")} for field in fields},
            "classes": {label: {split: metric([key for key, row in before.items()
                                                if row["split"] == split and row["gold_code"] == label],
                                               lambda row: row["code"] == row["gold_code"])
                                for split in ("test", "realistic")} for label in classes}}


def delta_charts(runs: list[dict], target: Path) -> dict | None:
    """Write only measured paired deltas; clear owned stale charts for a baseline."""
    metrics = paired_delta_metrics(runs)
    files = ("field-deltas.png", "class-deltas.png", "deltas.json")
    if metrics is None:
        for name in files:
            (target / name).unlink(missing_ok=True)
        return None
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    target.mkdir(parents=True, exist_ok=True)
    for kind, filename, label in (("fields", "field-deltas.png", "Field exact-match"),
                                  ("classes", "class-deltas.png", "Class recall")):
        entries = metrics[kind]
        names = list(entries)
        values = [abs(entry[split]["delta"] * 100) for entry in entries.values()
                  for split in ("test", "realistic") if entry[split]["delta"] is not None]
        bound = max(5.0, max(values, default=0.0) * 1.35)
        fig, ax = plt.subplots(figsize=(11, max(4.5, .43 * len(names) + 1.8)))
        for index, (split, color) in enumerate((("test", "#2869a5"), ("realistic", "#db7732"))):
            ys = np.arange(len(names)) + (index - .5) * .35
            valid = [i for i, name in enumerate(names) if entries[name][split]["delta"] is not None]
            ax.barh([ys[i] for i in valid], [entries[names[i]][split]["delta"] * 100 for i in valid],
                    height=.35, color=color, label=split)
            for i, name in enumerate(names):
                value = entries[name][split]["delta"]
                if value is None:
                    ax.text(bound * .65, ys[i], "unavailable (n=0)", va="center", ha="center", color=color, fontsize=7)
                else:
                    offset = bound * .025 if value >= 0 else -bound * .025
                    ax.text(value * 100 + offset, ys[i], f"{value * 100:+.1f}", va="center",
                            ha="left" if value >= 0 else "right", color=color, fontsize=7)
        labels = [f"{name} (test n={entries[name]['test']['n']}; real n={entries[name]['realistic']['n']})" for name in names]
        ax.set_yticks(range(len(names)), labels, fontsize=8)
        ax.set_ylim(len(names) + .8, -1)
        ax.set_xlim(-bound, bound)
        ax.axvline(0, color="#657587", linewidth=.8)
        ax.grid(axis="x", alpha=.2)
        ax.set_xlabel("After minus before (percentage points); point estimates only")
        ax.set_title(f"{label} deltas: {metrics['after_run']} minus {metrics['before_run']}")
        ax.legend(loc="lower right", fontsize=8)
        fig.tight_layout()
        fig.savefig(target / filename, dpi=160)
        plt.close(fig)
    runner.dump(target / "deltas.json", metrics)
    return metrics


def charts(runs: list[dict], out: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    target = out / "charts"
    target.mkdir(parents=True, exist_ok=True)
    palette = {"test": "#2869a5", "realistic": "#db7732"}
    quality = ["extract_all_fields_exact", "code_accuracy", "ticket_correct", "flag_recall", "flag_precision"]
    fig, axes = plt.subplots(1, len(runs), figsize=(7 * len(runs), 5.5), squeeze=False)
    for ax, run in zip(axes[0], runs):
        for index, split in enumerate(("test", "realistic")):
            values = [run["summary"].get(split, {}).get(k) for k in quality]
            xs = np.arange(len(quality)) + (index - .5) * .35
            ax.bar(xs, [v if v is not None else 0 for v in values], width=.35, color=palette[split], label=f"{split} n={run['summary'].get(split, {}).get('n', 0)}")
            for x, value in zip(xs, values):
                ax.text(x, .01 if value is None else min(value + .02, 1.05), "n/a" if value is None else f"{100*value:.0f}%", ha="center", fontsize=8)
        measures = measure_labels(run["manifest"]["lab"].removeprefix("lab0"))
        ax.set_xticks(np.arange(len(quality)), [measures[k].replace(" ", "\n", 1) for k in quality], fontsize=8)
        ax.set_ylim(0, 1.28)
        ax.set_ylabel("Fraction correct / flags recovered")
        status = "measured historical baseline" if run["manifest"].get("variant") == "base" else run["manifest"]["status"]
        ax.set_title(run["manifest"]["run"] + (" | OFFLINE ORACLE" if run["manifest"].get("oracle") else " | " + status))
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=.2)
    fig.suptitle("Workflow quality: synthetic beside realistic stand-ins")
    fig.tight_layout()
    fig.savefig(target / "metrics.png", dpi=160)
    plt.close(fig)
    field_names = sorted({f for run in runs for part in run["summary"].values() for f in part["extract_field_accuracy"]})
    fig, axes = plt.subplots(1, len(runs), figsize=(8 * len(runs), max(5, .38 * len(field_names) + 1.6)), squeeze=False)
    for ax, run in zip(axes[0], runs):
        for index, split in enumerate(("test", "realistic")):
            vals = [run["summary"].get(split, {}).get("extract_field_accuracy", {}).get(f) for f in field_names]
            ax.barh(np.arange(len(field_names)) + (index - .5) * .35, [v if v is not None else 0 for v in vals],
                    height=.35, color=palette[split], label=split)
        ax.set_yticks(np.arange(len(field_names)), field_names, fontsize=8)
        ax.invert_yaxis()
        ax.set_ylim(len(field_names) + 1, -1)
        ax.set_xlim(0, 1.08)
        ax.set_title(run["manifest"]["run"] + (" | OFFLINE ORACLE" if run["manifest"].get("oracle") else ""))
        ax.set_xlabel("Exact match; denominators differ by subtask")
        ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(target / "fields.png", dpi=160)
    plt.close(fig)
    # A bounded display remains readable; the complete nonzero counts are in CSV.
    counts = Counter(row["gold_code"] for run in runs for row in run["rows"])
    labels = [code for code, _ in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
              if code not in {"OTHER", "UNKNOWN", "INVALID"}][:12]
    labels += ["OTHER", "UNKNOWN", "INVALID"]
    maxima = [max(Counter((row["gold_code"] if row["gold_code"] in labels else "OTHER",
                          (row["code"] or "INVALID") if (row["code"] or "INVALID") in labels else "OTHER")
                         for row in run["rows"] if row["split"] == split).values(), default=0)
              for run in runs for split in ("test", "realistic")]
    color_max = max(maxima, default=1) or 1
    fig, axes = plt.subplots(len(runs), 2, figsize=(13, 6 * len(runs)), squeeze=False)
    records = []
    for index, run in enumerate(runs):
        for col, split in enumerate(("test", "realistic")):
            matrix = np.zeros((len(labels), len(labels)), dtype=int)
            exact = Counter((row["gold_code"], row["code"] or "INVALID") for row in run["rows"] if row["split"] == split)
            for (gold, pred), count in exact.items():
                records.append((run["manifest"]["run"], split, gold, pred, count))
                g = gold if gold in labels else "OTHER"
                p = pred if pred in labels else "OTHER"
                matrix[labels.index(g), labels.index(p)] += count
            ax = axes[index][col]
            ax.imshow(matrix, cmap="Blues", vmin=0, vmax=color_max)
            for (y, x), value in np.ndenumerate(matrix):
                if value:
                    ax.text(x, y, str(value), ha="center", va="center", fontsize=7,
                            color="white" if value > color_max / 2 else "black")
            ax.set_xticks(range(len(labels)), labels, rotation=65, ha="right", fontsize=7)
            ax.set_yticks(range(len(labels)), labels, fontsize=7)
            ax.set_xlabel("Predicted code")
            ax.set_ylabel("Gold code")
            ax.set_title(f"{run['manifest']['run']} | {split}" + (" | ORACLE" if run["manifest"].get("oracle") else ""))
    fig.suptitle("Code confusion counts: 12 most frequent gold labels; other labels grouped")
    fig.tight_layout()
    fig.savefig(target / "confusion.png", dpi=160)
    plt.close(fig)
    with (target / "confusion-counts.csv").open("w", newline="", encoding="utf-8") as sink:
        writer = csv.writer(sink)
        writer.writerow(("run", "split", "gold", "predicted", "count"))
        writer.writerows(records)
    return delta_charts(runs, target)


def variants_markdown(runs: list[dict], comparisons: dict, out: Path) -> str:
    lines = ["## Full and single-step comparisons", "",
             "The full tuned run calls the two tuned models. Single-step variants replay exact saved answers "
             "from the base and tuned runs. Each model sees the original document, so replay holds the other step "
             "constant. Replay is not a fresh service call or a new latency measurement. "
             "Lab 3D also holds the exact base appetite answers constant.", "",
             "| Run | Split | Exact extraction | Code accuracy | Ticket agreement | Flag recall | Straight-through at 95% precision | Review min/case | USD/accepted case |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for value in runs:
        name = value["manifest"]["run"]
        for split in ("test", "realistic"):
            s = value["summary"][split]
            columns = [f"[{name}]({link(value['path'] / 'manifest.json', out)})", split,
                       *(percent(s[k]) for k in ("extract_all_fields_exact", "code_accuracy", "ticket_correct", "flag_recall", "stp_rate_at_target")),
                       number(s["review_minutes_per_case"]), money(decision_costs(value, split)["per_accepted_case_usd"])]
            lines.append("| " + " | ".join(columns) + " |")
    lines += ["", "A gate needs at least 30 eligible cases and observed precision of 95%. Unavailable means "
              "the gate could not be judged; it does not mean acceptance is safe. Review times, perfect human "
              "correction and hosting allocations are scenarios. Costs use the common 10,000-cases/day, "
              "24-hour-retention basis in [cost and latency](cost_latency.md). Missing usage makes the full cost unavailable.", "",
              "| After minus base | Split | Measure | Difference | Paired 95% CI | Conclusion |",
              "|---|---|---|---:|---|---|"]
    for name, by_split in comparisons.items():
        for split, measures in by_split.items():
            for metric, value in measures.items():
                if isinstance(value, dict) and "ci_low" in value:
                    lines.append(f"| {name} | {split} | {metric} | {value['difference']:+.4f} | "
                                 f"[{value['ci_low']:+.4f}, {value['ci_high']:+.4f}] | {value['conclusion']} |")
    lines += ["", "All intervals resample the same case IDs 2,000 times (seed 42). They describe observed "
              "differences under the frozen scoring contract. Model-version and serving differences remain; "
              "these intervals do not isolate a causal fine-tuning effect.", ""]
    return "\n".join(lines)


def generate(lab: str, name: str, before: str | None = None, out_dir: Path | None = None,
             variants: list[str] | None = None) -> dict:
    current = read_run(lab, name)
    runs = [current]
    paired = None
    appetite_pair = None
    if before:
        safe_name(before)
        if before == name:
            raise ValueError("Before and after must be different runs")
        runner.load_pair(lab, before, name)  # verifies the full comparison contract and forbids oracle comparisons
        runs.insert(0, read_run(lab, before))
    cases = checked_cases(lab, runs)
    variant_runs, variant_comparisons = [], {}
    for variant in variants or []:
        if not before or variant in (name, before) or variant in variant_comparisons:
            raise ValueError("Additional variants need a distinct base and unique after-run names")
        left, right = runner.load_pair(lab, before, safe_name(variant))
        value = read_run(lab, variant)
        checked_cases(lab, [value])
        variant_runs.append(value)
        variant_comparisons[variant] = {split: runner.wf.compare_runs(left, right, split=split)
                                        for split in left["manifest"]["contract"]["splits"]}
    if before:
        paired = {split: runner.wf.compare_runs(runs[0], runs[1], split=split)
                  for split in runs[0]["manifest"]["contract"]["splits"]}
        if lab == "3d":
            appetite_pair = runner.appetite_comparison(runs[0], runs[1])
    repeat = None
    repeat_path = ROOT / "evidence" / runner.LABS[lab]["name"] / "compare-base-vs-base-repeat.json"
    if repeat_path.exists() and not current["manifest"].get("oracle"):
        recorded = json.loads(repeat_path.read_text(encoding="utf-8"))
        runner.load_pair(lab, "base", "base-repeat")
        repeat_runs = [read_run(lab, value) for value in ("base", "base-repeat")]
        checked_cases(lab, repeat_runs)
        if repeat_runs[0]["manifest"]["contract"] != current["manifest"]["contract"]:
            raise ValueError("Repeatability comparison differs from the selected scoring contract")
        if not same_deployments(repeat_runs):
            raise ValueError("Base-repeat must use the same deployments")
        if recorded.get("runs") != {"before": repeat_runs[0]["manifest"], "after": repeat_runs[1]["manifest"]}:
            raise ValueError("Repeat comparison receipt differs from source manifests")
        repeat = {"source_manifests": [value["manifest"] for value in repeat_runs],
                  "paths": [value["path"] for value in repeat_runs],
                  "comparisons": {split: runner.wf.compare_runs(repeat_runs[0], repeat_runs[1], split=split)
                                  for split in repeat_runs[0]["manifest"]["contract"]["splits"]}}
        if lab == "3d":
            repeat["appetite_comparison"] = runner.appetite_comparison(repeat_runs[0], repeat_runs[1])
    out = out_dir or ROOT / "evidence" / runner.LABS[lab]["name"]
    out.mkdir(parents=True, exist_ok=True)
    deltas = charts(runs, out)
    card = scorecard(runs, paired, lab, out, repeat, appetite_pair)
    if variant_runs:
        card = card.replace("## Charts", variants_markdown(runs + variant_runs,
                            {name: paired, **variant_comparisons}, out) + "\n## Charts", 1)
    import mistune
    rendered = mistune.create_markdown(escape=True, plugins=["table"])(card)
    (out / "scorecard.md").write_text(card, encoding="utf-8")
    (out / "scorecard.html").write_text("<!doctype html><html lang='en'><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'><title>Track B workflow evidence</title>"
        "<style>body{font:16px/1.5 system-ui;color:#172539;max-width:1100px;margin:2rem auto;padding:0 1rem}"
        "table{border-collapse:collapse;width:100%;margin:1rem 0}th,td{border:1px solid #cbd4df;padding:.45rem;text-align:left}"
        "th{background:#edf3fa}img{max-width:100%;height:auto}code{overflow-wrap:anywhere}a{color:#145a91}</style>"
        "<main>" + rendered + "</main></html>", encoding="utf-8")
    for filename, content in (("cost_latency.md", costs_markdown(runs + variant_runs, out, lab)),
                              ("decision.md", decision_markdown(runs, paired, out, lab, repeat)),
                              ("examples.md", examples_markdown(runs, cases, out, lab))):
        (out / filename).write_text(content, encoding="utf-8")
    training = [("extractor", ROOT / "evidence/lab01/trackB/training-status.json"),
                ("coder", ROOT / "evidence/lab02/trackB/training-status.json")]
    training_lines = []
    for label, path in training:
        status = json.loads(path.read_text(encoding="utf-8")).get("status", "unknown") if path.exists() else "unavailable"
        training_lines.append(f"- W5 {label}: recorded status `{status}`. [Job receipt]({link(path, out)}).")
        curve = path.with_name("training.png")
        if curve.exists():
            training_lines.append(f"- {label.title()} [recorded loss curve]({link(curve, out)}).")
    readme = [f"# Lab {lab.upper()} evidence pack", "", f"Run `{name}`. Status: **{current['manifest']['status']}**.", "",
              "- [Scorecard](scorecard.md) and [rendered scorecard](scorecard.html)",
              "- [Cost and latency](cost_latency.md)", "- [Priced step decisions](decision.md)",
              "- [Diagnostic or paired examples](examples.md)", "- [Report manifest](manifest.json)", "",
              "## Before/after status", "",
              "This same-deployment pair is a repeatability diagnostic. Its paired intervals do not measure a tuning benefit. "
              "No tuned after-run has been supplied." if paired and same_deployments(runs) else
              "Paired results are measured in the scorecard." if paired else
              "No tuned after-run has been supplied. Base-to-tuned confidence intervals, tuned gains and break-even are unavailable. "
              "This report does not treat missing evidence as no significant difference.", "",
              "## Training telemetry", "", *training_lines, "",
              "The links above reuse the original W5 telemetry. Loss is supporting telemetry, not proof of workflow quality "
              "([Microsoft Foundry fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).", ""]
    readme += source_list(current, out, lab)
    (out / "README.md").write_text("\n".join(readme), encoding="utf-8")
    manifest = {"kind": "workflow-evidence-index", "lab": lab, "created": datetime.now(UTC).isoformat(),
                "status": current["manifest"]["status"], "oracle": bool(current["manifest"].get("oracle")),
                "paired": paired, "appetite_comparison": appetite_pair,
                "variant_comparisons": variant_comparisons,
                "variant_manifests": [value["manifest"] for value in variant_runs],
                "decision_cost_scenarios": {value["manifest"]["run"]: {split: decision_costs(value, split)
                    for split in value["summary"]} for value in runs + variant_runs if value["manifest"].get("model_provenance")},
                "repeatability": {key: value for key, value in repeat.items() if key != "paths"} if repeat else None,
                "source_manifests": [run["manifest"] for run in runs],
                "delta_charts": {"available": deltas is not None,
                                 "values": "charts/deltas.json" if deltas is not None else None,
                                 "reason": "paired model snapshots" if deltas is not None else "no paired model after-run"},
                "training_curve": "linked original W5 Track B extractor and coder loss curves; never reconstructed",
                "files": {path.relative_to(out).as_posix(): runner.wf.sha256(path)
                          for path in sorted(out.glob("*")) if path.is_file() and path.name in
                          {"README.md", "scorecard.md", "scorecard.html", "cost_latency.md", "decision.md", "examples.md"}}}
    manifest["files"].update({path.relative_to(out).as_posix(): runner.wf.sha256(path) for path in sorted((out / "charts").glob("*")) if path.is_file()})
    runner.dump(out / "manifest.json", manifest)
    return {"lab": lab, "run": name, "output": str(out), "paired": paired is not None, "files": len(manifest["files"])}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab", choices=runner.LABS, required=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--before")
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--variants", nargs="*", default=[])
    args = parser.parse_args(argv)
    result = generate(args.lab, args.run, args.before, args.out_dir, args.variants)
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
