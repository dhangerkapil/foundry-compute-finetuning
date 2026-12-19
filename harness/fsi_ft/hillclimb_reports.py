"""Render hill-climb evidence without converting missing measurements to passes.

``metrics.primary`` is a score object with name, value, split and n. Optional
``metrics.splits`` maps split names to score objects. ``score_interval`` is a
score CI; ``interval`` is a paired candidate-minus-incumbent CI, never a score
CI. Costs use ``cost.per_accepted_item_usd`` and latency uses ``p95_seconds``.
The round-2 importer is a repository-only reconstruction, not a V2 acceptance.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import html
import json
import math
import os
from pathlib import Path
from typing import Any, Iterable, Mapping


_SPLITS = ("optimizer", "train", "validation", "development", "sealed_final")
_COLORS = {"validation": "#0072B2", "development": "#009E73", "realistic": "#D55E00",
           "sealed_v2": "#CC79A7", "sealed_final": "#6B5B95"}
_MARKERS = {"validation": "^", "development": "o", "realistic": "D", "sealed_v2": "s", "sealed_final": "P"}
_LABELS = {"development": "Development", "validation": "Validation",
           "realistic": "Realistic", "sealed_v2": "Historical sealed v2", "sealed_final": "Sealed final"}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def _number(value: Any, name: str) -> float | None:
    if value is None:
        return None
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number or null")
    return float(value)


def _interval(value: Any, name: str) -> tuple[float, float] | None:
    if value is None:
        return None
    low, high = [_number(value.get(k), name) for k in ("ci_low", "ci_high")]
    if low is None or high is None or low > high or value.get("confidence") != .95:
        raise ValueError(f"{name} must contain ordered 95% bounds")
    return low, high


def _scores(attempt: Mapping) -> dict[str, dict]:
    metrics = attempt.get("metrics", {})
    if attempt.get("kind") == "training" and not metrics:
        return {}
    primary = metrics.get("primary", {})
    scores = metrics.get("splits") or {primary.get("split", "development"): primary}
    for split, score in [*scores.items(), ("primary", primary)]:
        if not isinstance(score, dict) or not isinstance(split, str):
            raise ValueError("metrics.splits must map names to score objects")
        for key in ("value", "base"):
            number = _number(score.get(key), f"{split}.{key}")
            if number is not None and not 0 <= number <= 1:
                raise ValueError(f"{split}.{key} must be a score between 0 and 1")
        _interval(score.get("interval"), f"{split}.interval")
        _interval(score.get("score_interval"), f"{split}.score_interval")
        if score.get("status") == "measured" and score.get("value") is None:
            raise ValueError(f"Measured {split} requires a score")
    return scores


def _sealed_score(result: Any) -> dict:
    """Map a measured final comparison to a score without inventing a score CI."""
    if not isinstance(result, dict):
        raise ValueError("Sealed result is not an object")
    required = {"metric", "n", "base_score", "chosen_score", "paired_interval", "dataset_type"}
    if missing := required - result.keys():
        raise ValueError("Missing sealed comparison fields: " + ", ".join(sorted(missing)))
    if not isinstance(result["metric"], str) or not result["metric"].strip():
        raise ValueError("Sealed metric must be nonempty")
    if type(result["n"]) is not int or result["n"] <= 0:
        raise ValueError("Sealed n must be a positive integer")
    if result["dataset_type"] != "realistic":
        raise ValueError("Sealed comparison requires realistic dataset provenance")
    base, chosen = (_number(result[key], key) for key in ("base_score", "chosen_score"))
    if any(value is None or not 0 <= value <= 1 for value in (base, chosen)):
        raise ValueError("Sealed scores must be between 0 and 1")
    paired = result["paired_interval"]
    if not isinstance(paired, dict):
        raise ValueError("Sealed paired interval must be an object")
    bounds = _interval(paired, "sealed paired interval")
    difference = _number(paired.get("difference"), "sealed paired difference")
    if (bounds is None or any(not -1 <= bound <= 1 for bound in bounds) or difference is None or
            not math.isclose(difference, chosen - base, rel_tol=0, abs_tol=1e-9)):
        raise ValueError("Sealed paired interval must report the chosen-minus-base difference")
    return {"name": result["metric"], "split": "sealed_final", "n": result["n"], "base": base,
            "value": chosen, "status": "measured", "dataset_type": "realistic",
            "interval": deepcopy(paired), "score_interval": None}


def _gates(attempt: Mapping) -> list[dict]:
    values = attempt.get("gates", [])
    if isinstance(values, dict):
        values = [dict(value, gate=key) for key, value in values.items()]
    result = []
    for name in (f"G{i}" for i in range(1, 8)):
        rows = [gate for gate in values if gate.get("gate") == name]
        if len(rows) > 1:
            raise ValueError(f"Duplicate gate {name}")
        gate = rows[0] if rows else {"gate": name, "status": "not_evaluated", "passed": None,
                                   "reason": "No gate evidence supplied", "details": {}}
        expected = {"pass": True, "fail": False, "not_evaluated": None}
        if gate.get("status") not in expected or gate.get("passed") is not expected[gate["status"]]:
            raise ValueError(f"Inconsistent gate outcome for {name}")
        result.append(gate)
    return result


def _text(value: Any) -> str:
    return html.escape(str(value)).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _fmt(value: Any) -> str:
    return "unmeasured" if value is None else f"{value:.4f}"


def _label(row: Mapping) -> str:
    value = str(row.get("label", row.get("attempt_id", "attempt")))
    if row.get("historical_only"):
        value = value.replace("R1 reference", "Round 1").replace("R2 ", "Round 2 ")
    if row.get("kind") in {"baseline", "training"}:
        value = f"{row['kind'].capitalize()}: {value}"
    return value


def _split_label(row: Mapping, split: str, score: Mapping) -> str:
    dataset_type = score.get("dataset_type", row.get("dataset_type"))
    if split == "development" and (dataset_type == "synthetic" or
                                    (dataset_type is None and row.get("historical_only"))):
        return "Synthetic development"
    return _LABELS.get(split, split)


def _pareto_frontier(points: list[tuple[float, float]]) -> list[int]:
    """Return non-dominated points: lower cost and higher quality are better."""
    return [i for i, (cost, quality) in enumerate(points)
            if not any(c <= cost and q >= quality and (c < cost or q > quality)
                       for j, (c, q) in enumerate(points) if j != i)]


def render_hillclimb(attempts: Iterable[Mapping], output_dir: str | Path, *,
                     events: Iterable[Mapping] = ()) -> dict[str, str]:
    """Write charts and gates.md from all attempts, returning artifact hashes.

    Input order is retained. The plots never select a winner or promote a gate.
    A missing cost, interval or measurement remains missing. Source paths in
    ``sources`` are relative to the repository containing this module.
    """
    rows = [deepcopy(dict(row)) for row in attempts]
    if not rows:
        raise ValueError("At least one attempt is required")
    if any(not isinstance(row.get("attempt_id"), str) or not row["attempt_id"].strip() for row in rows):
        raise ValueError("Every attempt must have a nonempty attempt_id")
    if len({row.get("attempt_id") for row in rows}) != len(rows):
        raise ValueError("Every attempt must have a unique attempt_id")
    all_scores = [deepcopy(_scores(row)) for row in rows]
    final_records = [deepcopy(dict(event)) for event in events]
    for event in final_records:
        if event.get("event") != "final_test_completed":
            continue
        try:
            score = _sealed_score(event.get("result"))
            matches = [i for i, row in enumerate(rows) if event.get("package_hash") and
                       row.get("package_hash") == event["package_hash"]]
            if not matches:
                raise ValueError("No supplied attempt matches the completed package hash")
            if "sealed_final" in all_scores[matches[-1]]:
                raise ValueError("Multiple sealed comparisons were supplied for this package")
            all_scores[matches[-1]]["sealed_final"] = score
            event["structured_comparison"] = "measured"
        except ValueError as exc:
            event["structured_comparison"] = "unavailable"
            event["comparison_reason"] = str(exc)
    all_gates = [_gates(row) for row in rows]
    for row in rows:
        for group, key in (("cost", "per_accepted_item_usd"), ("latency", "p95_seconds")):
            number = _number(row.get(group, {}).get(key), f"{group}.{key}")
            if number is not None and number < 0:
                raise ValueError(f"{group}.{key} cannot be negative")
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    style = {"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
             "axes.grid": True, "grid.alpha": .2, "figure.facecolor": "white"}
    with plt.rc_context(style):
        fig, (score_ax, delta_ax) = plt.subplots(1, 2, figsize=(14, 7), gridspec_kw={"width_ratios": [1.1, 1]})
        seen = set()
        deltas = []
        missing = []
        splits = list(dict.fromkeys(split for scores in all_scores for split in scores))
        offsets = {split: .6 * (index / (len(splits) - 1) - .5) if len(splits) > 1 else 0
                   for index, split in enumerate(splits)}
        for i, (row, scores) in enumerate(zip(rows, all_scores, strict=True)):
            for split, score in scores.items():
                value = score.get("value")
                if value is None:
                    missing.append(f"{_label(row)}: {_split_label(row, split, score)}")
                    continue
                color = _COLORS.get(split, "#666666")
                label = _split_label(row, split, score)
                position = i + offsets[split]
                score_ax.scatter(position, value, color=color, marker=_MARKERS.get(split, "o"), s=50,
                                 label=label if label not in seen else None, zorder=3)
                seen.add(label)
                bounds = _interval(score.get("score_interval"), "score_interval")
                if bounds:
                    score_ax.vlines(position, *bounds, color=color, lw=2)
                paired = score.get("interval")
                if paired:
                    bounds = _interval(paired, "paired interval")
                    delta = _number(paired.get("difference", paired.get("delta")), "paired difference")
                    if delta is None:
                        raise ValueError("Paired interval requires its observed difference")
                    deltas.append((f"{_label(row)} / {label}", delta, bounds, color))
        score_ax.set_xticks(range(len(rows)), [_label(row) for row in rows], rotation=40, ha="right")
        score_ax.set_ylabel("Primary score (higher is better)")
        score_ax.set_title("Every package, with its measured sets")
        score_ax.set_ylim(0, 1.04)
        score_ax.set_xlim(-.55, len(rows) - .45)
        if seen:
            score_ax.legend(loc="lower left", fontsize=9)
        delta_ax.axvline(0, color="#555555", lw=1)
        for i, (label, delta, bounds, color) in enumerate(deltas):
            delta_ax.hlines(i, *bounds, color=color, lw=2)
            delta_ax.plot(delta, i, "o", color=color)
        delta_ax.set_yticks(range(len(deltas)), [item[0] for item in deltas], fontsize=9)
        delta_ax.invert_yaxis()
        delta_ax.set_xlabel("Candidate minus comparator, paired 95% interval")
        delta_ax.set_title("Held-out differences and uncertainty")
        if not deltas:
            delta_ax.text(.5, .5, "No paired intervals supplied", ha="center", transform=delta_ax.transAxes)
        title = rows[0].get("use_case", "Hill-climb")
        historical = any(row.get("historical_only") for row in rows)
        fig.suptitle(f"{title}: {'historical reconstruction' if historical else 'hill-climb evidence'}", fontsize=16)
        caveat = "Historical runs do not satisfy V2 gates. Cross-serving differences do not isolate tuning." if historical else "Promotion requires every applicable gate, not a higher point score alone."
        if missing:
            caveat += f"  {len(missing)} package/set measurements are unavailable; see gates.md."
        fig.text(.5, .08, "Markers are offset by set for visibility. Different sets are not directly comparable. Score intervals appear only when measured.",
                 ha="center", fontsize=9)
        fig.text(.5, .025, caveat, ha="center", fontsize=9)
        fig.tight_layout(rect=(0, .15, 1, .94))
        fig.savefig(output / "hillclimb.png", dpi=140, metadata={"Description": caveat})
        plt.close(fig)

        fig, (cost_ax, latency_ax) = plt.subplots(1, 2, figsize=(13, 6))
        points_by_group: dict[tuple, list] = {}
        cost_missing = latency_missing = 0
        for index, row in enumerate(rows, 1):
            primary = row.get("metrics", {}).get("primary", {})
            value = primary.get("value")
            cost = row.get("cost", {}).get("per_accepted_item_usd")
            latency = row.get("latency", {}).get("p95_seconds")
            color = _COLORS.get(primary.get("split"), "#666666")
            if value is not None and cost is not None:
                points_by_group.setdefault((primary.get("name"), primary.get("split")), []).append((cost, value, row))
                cost_ax.scatter(cost, value, color=color, s=45, label=f"{index}. {_label(row)}")
                distance = (12, 25, 38)[index % 3]
                offset = (6, -distance if value > .8 else distance)
                cost_ax.annotate(str(index), (cost, value), xytext=offset, textcoords="offset points", fontsize=9)
            else:
                cost_missing += 1
            if value is not None and latency is not None:
                latency_ax.scatter(latency, value, color=color, s=45, label=f"{index}. {_label(row)}")
                distance = (12, 25, 38)[index % 3]
                offset = (6, -distance if value > .8 else distance)
                latency_ax.annotate(str(index), (latency, value), xytext=offset, textcoords="offset points", fontsize=9)
            else:
                latency_missing += 1
        for group in points_by_group.values():
            pairs = [(item[0], item[1]) for item in group]
            frontier = sorted((pairs[i] for i in _pareto_frontier(pairs)))
            if len(frontier) > 1:
                cost_ax.plot([p[0] for p in frontier], [p[1] for p in frontier], "--", color="#777777", alpha=.7)
        cost_ax.set(xlabel="USD per accepted item", ylabel="Primary score (higher is better)", title="Quality and cost per accepted item")
        latency_ax.set(xlabel="p95 seconds per request", ylabel="Primary score (higher is better)", title="Separate quality and latency view")
        for ax in (cost_ax, latency_ax):
            ax.set_ylim(0, 1.04)
            ax.margins(x=.18)
        if not points_by_group:
            cost_ax.text(.5, .52, "Cost per accepted item is unavailable\nNo cost Pareto claim", ha="center", va="center", transform=cost_ax.transAxes, fontsize=13)
            cost_ax.set_xlim(0, 1)
            cost_ax.set_xticks([])
        else:
            cost_ax.set_xlim(left=0)
            cost_ax.legend(loc="lower left", fontsize=9, title="Package IDs")
        if latency_missing < len(rows):
            latency_ax.legend(loc="lower left", fontsize=9, title="Package IDs")
            latency_ax.set_xlim(left=0)
        fig.suptitle(f"{title}: measured trade-offs", fontsize=16)
        fig.text(.5, .045, f"Cost unavailable for {cost_missing}/{len(rows)} packages. Latency unavailable for {latency_missing}/{len(rows)}.\n"
                 "Unknown values are omitted, never zero. Frontiers only connect the same metric and split.", ha="center", fontsize=9)
        fig.tight_layout(rect=(0, .14, 1, .94))
        fig.savefig(output / "pareto.png", dpi=140)
        plt.close(fig)

    lines = ["# Hill-climb gates", "", "## Learn", "",
             "This report retains every supplied attempt. A missing check is **not evaluated**, never a pass. "
             "Charts show measurements; they do not authorize a promotion.", ""]
    if historical:
        lines += ["**Historical reconstruction only.** These earlier measurements do not establish V2 acceptance. "
                  "Round-2 validation chose the recipe. The historical sealed-v2 assessment is not the V2 sealed final. "
                  "One sample per item cannot establish repeat stability. No new model requests were sent. "
                  "An asterisk marks the original validation choice, not a V2 accepted package.", ""]
    source_root = Path(__file__).resolve().parents[2]
    caveats: dict[str, set[str]] = {}
    for row in rows:
        if row.get("caveat"):
            reports = caveats.setdefault(str(row["caveat"]), set())
            if row.get("historical_only"):
                # The historical importer binds the original serving report in sources.
                reports.update(source for source in row.get("sources", {})
                               if source.startswith("evidence/round2/scoped/") and source.endswith("/report.json"))
    for text, reports in caveats.items():
        citations = [f"[Original serving report]({Path(os.path.relpath(source_root / source, output)).as_posix()})"
                     for source in sorted(reports)]
        lines += [text + (" " + "; ".join(citations) + "." if citations else ""), ""]
    lines += ["| Attempt | G1 | G2 | G3 | G4 | G5 | G6 | G7 | Decision |", "|---|---|---|---|---|---|---|---|---|"]
    for row, gates in zip(rows, all_gates, strict=True):
        lines.append("| " + " | ".join([_text(_label(row)), *[g["status"].replace("_", " ") for g in gates], _text(row.get("decision", "unrecorded"))]) + " |")
    lines += ["", "### Measurements", "", "Paired intervals below are for the difference, not for either score. "
              "Realistic and synthetic results stay together. Missing intervals are unmeasured, not zero-width.", "",
              "![Every package score by measured set, with paired held-out differences and their 95% intervals.](hillclimb.png)", "",
              "![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows measured p95 latency.](pareto.png)", "",
              "| Attempt | Set | n | Base | Candidate | Difference [95% bounds] | Assessment |",
              "|---|---|---:|---:|---:|---|---|"]
    for row, scores in zip(rows, all_scores, strict=True):
        for split, score in scores.items():
            paired = score.get("interval")
            delta = "unmeasured"
            assessment = "unmeasured" if score.get("value") is None else "descriptive score only"
            if paired:
                low, high = _interval(paired, "interval")
                difference = paired.get("difference", paired.get("delta"))
                delta = f"{difference:+.4f} [{low:+.4f}, {high:+.4f}]"
                assessment = ("no significant difference" if low <= 0 <= high else
                              "observed favorable difference; tuning effect not isolated" if low > 0 and historical else
                              "positive paired difference" if low > 0 else "observed regression")
            lines.append("| " + " | ".join(map(_text, [_label(row), _split_label(row, split, score), score.get("n", "unmeasured"),
                         _fmt(score.get("base")), _fmt(score.get("value")), delta, assessment])) + " |")
    reliability = [(row, split, score) for row, scores in zip(rows, all_scores, strict=True)
                   for split, score in scores.items() if score.get("invalid_n") is not None]
    if reliability:
        lines += ["", "### Recorded output reliability", "",
                  "These counts are retained even when no complete V2 gate can be evaluated. A historical failed validation gate remains failed.", "",
                  "| Attempt | Set | n | Candidate invalid | Candidate empty | Candidate request errors | Base invalid |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for row, split, score in reliability:
            count = lambda key: "unmeasured" if score.get(key) is None else str(score[key])
            lines.append("| " + " | ".join(map(_text, [_label(row), _split_label(row, split, score), score.get("n"),
                         count("invalid_n"), count("empty_n"), count("request_error_n"), count("base_invalid_n")])) + " |")
    lines += ["", "### Reasons and provenance", ""]
    for row, gates in zip(rows, all_gates, strict=True):
        lines += [f"**{_text(_label(row))}**: {_text(row.get('reason', 'No reason supplied'))}", ""]
        lines += [f"- **{g['gate']}**: {_text(g.get('reason', 'No reason supplied'))}" for g in gates]
        parameters = {g["gate"]: g.get("details", {}) for g in gates}
        lines += ["", "<details><summary>Recorded gate definitions and parameters</summary>", "",
                  "<pre>" + html.escape(json.dumps(parameters, indent=2, sort_keys=True, allow_nan=False)) + "</pre>",
                  "</details>", ""]
        lines += [f"- Cost per accepted item: {_fmt(row.get('cost', {}).get('per_accepted_item_usd'))}. "
                  f"{_text(row.get('cost', {}).get('reason', ''))}",
                  f"- p95 latency: {_fmt(row.get('latency', {}).get('p95_seconds'))} seconds; "
                  f"latency ratio: {_fmt(row.get('latency', {}).get('ratio'))}.", ""]
    lifecycle_keys = ("event", "event_id", "sequence", "recorded_at_utc", "started_event_id",
                      "package_hash", "binding_hash", "error_type", "structured_comparison", "comparison_reason")
    final_events = []
    for event in final_records:
        if event.get("event") in {"final_test_started", "final_test_completed", "final_test_failed", "final_claim_voided"}:
            summary = {key: event[key] for key in lifecycle_keys if key in event}
            if "result" in event:
                summary["result"] = event["result"]
                summary["result_sha256"] = _canonical(event["result"])
            final_events.append(summary)
    lines += ["### Sealed-final events", ""]
    if final_events:
        lines += ["The ledger records these lifecycle events. A started or failed run is consumed, not reusable.", "",
                  "Structured completed results report the base and chosen scores and their paired interval. "
                  "An unrecognized result remains visible below without an invented score.", ""]
        lines += [f"- **Structured sealed comparison unavailable:** {_text(event['comparison_reason'])}."
                  for event in final_events if event.get("structured_comparison") == "unavailable"]
        lines += ["",
                  "<details><summary>Sealed-final event records</summary>", "", "<pre>" +
                  html.escape(json.dumps(final_events, indent=2, sort_keys=True, allow_nan=False)) + "</pre>", "</details>", ""]
    else:
        lines += ["No sealed-final lifecycle events were supplied. This is not evidence of an unused final split.", ""]
    module_path = Path(os.path.relpath(Path(__file__).resolve(), output)).as_posix()
    lines += ["## Do", "", "### 1. Rebuild the report", "",
              f"**Do this:** Pass the saved attempt rows to [render_hillclimb]({module_path}): "
              "`fsi_ft.hillclimb_reports.render_hillclimb(attempts, output_dir)`.", "",
              "**You should see:** `hillclimb.png`, `pareto.png` and this `gates.md`.", "",
              "**What just happened:** The renderer plotted saved metrics and copied gate decisions without selecting or scoring a model.", "",
              "**If it goes wrong:** Supply finite measurements and ordered 95% intervals. Leave an unavailable measurement null.", "",
              "## Sources", ""]
    sources = {}
    for row in rows:
        sources.update(row.get("sources", {}))
    for source, digest in sorted(sources.items()):
        target = Path(os.path.relpath(source_root / source, output)).as_posix()
        lines.append(f"- [{_text(source)}]({target}): SHA-256 `{digest}`")
    if not sources:
        lines.append("- Saved experiment ledger supplied to this renderer.")
    (output / "gates.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return {name: _sha(output / name) for name in ("hillclimb.png", "pareto.png", "gates.md")}


def _load_hashed(root: Path, relative: str, expected: str | None = None) -> tuple[dict, str]:
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Evidence source leaves the repository")
    digest = _sha(path)
    if expected is not None and digest != expected:
        raise ValueError(f"Evidence hash changed: {relative}")
    return json.loads(path.read_text(encoding="utf-8")), digest


def _historical_gates() -> list[dict]:
    reasons = ["No pre-training V2 development headroom decision was recorded.",
               "One sample per case; V2 repeats, case-clustered interval and run spread were not measured.",
               "Previously stable cases require repeated observations; V2 slice gates were not recorded.",
               "Escalation and Content Safety checks were not recorded; historical validity is retained separately.",
               "No use-case SLA or cost per accepted item was recorded. Latency alone is not a pass.",
               "No V2 final_test_started event exists; sealed-v2 is not sealed-v3.",
               "Historical report import has no billable operation and does not certify original approval flags."]
    return [{"gate": f"G{i}", "passed": None, "status": "not_evaluated", "reason": reason,
             "details": {"v2_definitions_and_parameters": "not recorded in historical experiment; no defaults applied retroactively"}}
            for i, reason in enumerate(reasons, 1)]


def import_round2(repo_root: str | Path, pack: str) -> list[dict]:
    """Reconstruct all six round-2 recipes plus round-1 reference, read-only.

    Requires this repository's ``labs.round2.scoped_report`` and its immutable
    presentation bundle. It verifies original report/plan/selection bindings.
    No source responses, private environment IDs or internal notes are copied.
    """
    from labs.round2.scoped_report import PACKS, bundle_inputs, historical
    root = Path(repo_root).resolve()
    if pack not in PACKS:
        raise ValueError("Round-2 reconstruction supports a-extract and b-code")
    bundle_path = "evidence/round2/o20-report-bundle.json"
    bundle, bundle_sha = _load_hashed(root, bundle_path)
    selection, selection_path, cells, components = bundle_inputs(bundle, root)
    metric, old_folder = PACKS[pack]
    component = next(item for item in components if pack in item["packs"])
    report = json.loads(component["report_path"].read_text(encoding="utf-8"))
    plan = json.loads(component["plan_path"].read_text(encoding="utf-8"))
    sources = {bundle_path: bundle_sha, selection_path.relative_to(root).as_posix(): _sha(selection_path)}
    for key in ("plan_path", "report_path", "selection_path"):
        path = component[key]
        sources[path.relative_to(root).as_posix()] = _sha(path)
    old_path = f"{old_folder}/manifest.json"
    old, old_sha = _load_hashed(root, old_path)
    sources[old_path] = old_sha
    sources[f"{old_folder}/scorecard.md"] = _sha(root / old_folder / "scorecard.md")
    printed = historical(root, pack)["values"]
    training = old["training"]
    contract = old["runs"]["tuned"]["contract"]
    frozen = contract["frozen_hashes"]
    prompt_hash = _canonical({k: v for k, v in frozen.items() if "prompts/" in k})
    splits = {}
    for source_split, target_split in (("test", "development"), ("realistic", "realistic")):
        splits[target_split] = {"name": metric, "split": target_split, "status": "measured", "n": 300 if source_split == "test" else 20,
                                "value": float(printed[("tuned", source_split)]), "base": float(printed[("base", source_split)]),
                                "interval": old["paired_intervals"][source_split][metric], "score_interval": None}
    common = {"use_case": pack, "historical_only": True, "gates": _historical_gates(), "decision": "historical_only",
              "caveat": report["caveat"], "sources": sources}
    rows = [{**deepcopy(common), "attempt_id": f"{pack}-round1-reference", "label": "R1 reference", "timestamp": old["created_at"],
             "package": {"model": contract["model_id"], "version": None if contract["model_version"] == "UNREPORTED" else contract["model_version"],
                         "prompt_hash": prompt_hash, "reasoning_setting": None, "adapter_id": None,
                         "job_id": training["job_id"], "hyperparameters": training["hyperparameters"],
                         "grader_version": old["runs"]["tuned"]["scoring_code_sha256"], "inference_options": contract["options"]},
             "split_hashes": {"optimizer": None, "train": frozen["train.jsonl"], "validation": frozen["val.jsonl"],
                              "development": frozen["test.jsonl"], "sealed_final": None},
             "metrics": {"primary": splits["development"], "splits": splits},
             "cost": {"per_accepted_item_usd": None, "training_estimate_usd": training.get("training_cost_estimate_usd"),
                      "reason": "No accepted-item measurement; original planning costs are not a measured cost per accepted item."},
             "latency": {"p95_seconds": None, "ratio": None},
             "reason": "Original printed round-1 synthetic and realistic scores retained. Inference settings differ from round 2; cross-round comparisons are descriptive."}]
    data_path = f"data/packs/{pack}/round2/manifest.json"
    data_manifest, data_sha = _load_hashed(root, data_path)
    data_hashes = data_manifest["sha256"]
    original_path = f"data/packs/{pack}/manifest.json"
    original, original_sha = _load_hashed(root, original_path, plan["files"][original_path])
    for run in selection["reports"][pack]["runs"]:
        path = run["validation_path"]
        report_run, report_sha = _load_hashed(root, path, run["validation_file_sha256"])
        if report_run.get("contract_sha256") != run["contract_sha256"] or report_run.get("rows_sha256") != run["rows_sha256"]:
            raise ValueError("Validation report no longer matches its selection receipt")
        contract = report_run["contract"]
        summary = report_run["summary"]
        identity = contract["identity"]
        system_prompts = {}
        for item in report_run["rows"]:
            system = [message["content"] for message in item["messages"] if message["role"] == "system"]
            if item["subtask"] in system_prompts and system_prompts[item["subtask"]] != system:
                raise ValueError("A validation subtask has inconsistent system prompts")
            system_prompts[item["subtask"]] = system
        per_split = {"validation": {"name": metric, "split": "validation", "status": "measured", "n": summary["n"],
                                    "value": summary[metric], "base": None, "interval": None, "score_interval": None,
                                    "invalid_n": summary["invalid_n"], "empty_n": summary["empty_n"],
                                    "request_error_n": summary["request_error_n"]}}
        chosen = bool(run["chosen_for_measurement"])
        if chosen:
            for source_split, target_split in (("test", "development"), ("realistic", "realistic"), ("sealed-v2", "sealed_v2")):
                cell = cells[(pack, source_split)]
                measured = cell["status"] == "measured"
                per_split[target_split] = {"name": metric, "split": target_split, "status": cell["status"],
                    "n": (300 if source_split == "test" else 20 if source_split == "realistic" else 100),
                    "value": cell["round2"][metric] if measured else None, "base": cell["base"][metric] if measured else None,
                    "interval": cell["comparison"][metric] if measured else None, "score_interval": None,
                    "invalid_n": cell["round2"]["invalid_n"] if measured else None,
                    "empty_n": cell["round2"]["empty_n"] if measured else None,
                    "request_error_n": cell["round2"]["request_error_n"] if measured else None,
                    "base_invalid_n": cell["base"]["invalid_n"] if measured else None}
        telemetry = summary.get("telemetry", {})
        token_cost = telemetry.get("cost", {})
        package_sources = {**sources, data_path: data_sha, original_path: original_sha, path: report_sha}
        training_path = f"evidence/round2/training/{pack}-e{run['epochs']}-lr03/status.json"
        training, training_sha = _load_hashed(root, training_path, run["training_status_sha256"])
        package_sources[training_path] = training_sha
        reason = ("Chosen for historical held-out measurement; " if chosen else "Not chosen for held-out measurement; ") + run["reason"]
        rows.append({**deepcopy(common), "attempt_id": run["candidate_id"],
                     "label": f"R2 e{run['epochs']} {run['request_options']['reasoning_effort']}" + (" *" if chosen else ""),
                     "timestamp": report_run["created_at"], "sources": package_sources,
                     "package": {"model": identity["model"]["name"], "version": identity["model"].get("version"),
                                 "prompt_hash": _canonical(system_prompts), "reasoning_setting": contract["options"]["reasoning_effort"],
                                 "adapter_id": None, "job_id": run["job_id"], "hyperparameters": training["hyperparameters"],
                                 "grader_version": contract["implementation_sha256"]["evaluate"], "inference_options": contract["options"]},
                     "split_hashes": {"optimizer": None, "train": data_hashes["train.jsonl"], "validation": data_hashes["val.jsonl"],
                                      "development": original["sha256"]["test.jsonl"], "sealed_final": None},
                     "metrics": {"primary": per_split["validation"], "splits": per_split,
                                 "historical_validation_eligible": run["eligible"], "chosen_for_measurement": chosen},
                     "cost": {"per_accepted_item_usd": None, "validation_token_estimate_usd": token_cost.get("token_usd"),
                              "validation_estimate_status": token_cost.get("status", "unavailable"),
                              "reason": "Accepted-case precision and total hosting allocation were not measured; token-only estimates are not total cost.",
                              "source": token_cost.get("source"), "as_of": token_cost.get("as_of")},
                     "latency": {"p95_seconds": telemetry.get("latency_p95_seconds"), "p50_seconds": telemetry.get("latency_p50_seconds"),
                                 "ratio": None, "scope": "validation requests only"}, "reason": reason})
    return rows


def build_round2_evidence(repo_root: str | Path, output_root: str | Path) -> dict:
    """Write new historical ledgers/charts; refuse to replace a changed attempt."""
    from .ledger import ExperimentLedger
    result = {}
    for pack in ("a-extract", "b-code"):
        directory = Path(output_root) / pack
        ledger = ExperimentLedger(directory)
        existing = {row["attempt_id"]: row for row in ledger.attempts()}
        rows = import_round2(repo_root, pack)
        for row in rows:
            if row["attempt_id"] in existing:
                if any(existing[row["attempt_id"]].get(key) != value for key, value in row.items()):
                    raise ValueError("Historical source changed after ledger import")
            else:
                ledger.append(row)
        result[pack] = render_hillclimb(ledger.attempts(), directory, events=ledger.read())
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    print(json.dumps(build_round2_evidence(args.repo, args.output), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
