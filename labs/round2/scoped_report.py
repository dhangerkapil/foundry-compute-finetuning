"""Render O20 measurements beside unchanged historical round-1 scores.

Reads report, plan and selection receipts, and historical Markdown/manifests.
Never loads datasets, dispatches a request, or changes an earlier evidence pack.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path

from fsi_ft.evaluate import canonical_hash

ROOT = Path(__file__).resolve().parents[2]
PACKS = {"a-extract": ("field_f1", "evidence/lab01/trackA"),
         "b-code": ("accuracy", "evidence/lab02/trackB")}
SPLITS = {"test": (300, "Synthetic test"), "realistic": (20, "Realistic"),
          "sealed-v2": (100, "Sealed v2")}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def within(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Report input or output leaves this repository")
    return path


def link(path, output):
    return Path(os.path.relpath(path, output.parent)).as_posix()


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("A measured metric must be a finite number")
    return value


def fmt(value):
    return f"{number(value):.4f}"


def metric_cell(summary, metric):
    return (f"{fmt(summary[metric])}<br/>invalid {100 * summary['invalid_n'] / summary['n']:.2f}%, "
            f"empty {100 * summary['empty_n'] / summary['n']:.2f}%")


def esc(value):
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def interval(value, n):
    low, high, delta = (number(value[k]) for k in ("ci_low", "ci_high", "difference"))
    if low > high or value.get("n") != n or value.get("confidence") != .95 or value.get("n_resamples", 0) < 2000:
        raise ValueError("A measured comparison requires a complete paired 95% interval")
    conclusion = ("observed favorable difference; tuning effect not isolated" if low > 0 and delta > 0
                  else "observed regression" if high < 0 and delta < 0
                  else "no significant difference" if low <= 0 <= high
                  else "point estimate and interval disagree; no gain claimed")
    return f"{delta:+.4f} [{low:+.4f}, {high:+.4f}]", conclusion


def historical(root, pack):
    """Copy original printed values; do not silently regrade the historical run."""
    metric, folder = PACKS[pack]
    scorecard, manifest_path = root / folder / "scorecard.md", root / folder / "manifest.json"
    manifest = read(manifest_path)
    if manifest.get("pack") != pack or manifest.get("fixture") is not False:
        raise ValueError("Historical reference must be the measured round-1 pack")
    header, values = None, {}
    for line in scorecard.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[:2] == ["Model", "Split"] and metric in cells:
            header = cells
            continue
        if header and cells[0] in {"base", "tuned"} and len(cells) == len(header) and cells[1] in {"test", "realistic"}:
            row = dict(zip(header, cells, strict=True))
            key = (row["Model"], row["Split"])
            if key in values or int(row["n"]) != SPLITS[row["Split"]][0]:
                raise ValueError("Historical headline rows are duplicate or incomplete")
            number(float(row[metric]))
            values[key] = row[metric]
        if len(values) == 4:
            break
    if len(values) != 4:
        raise ValueError("Historical primary metrics are missing")
    return {"values": values, "manifest": manifest, "scorecard": scorecard, "manifest_path": manifest_path}


def validate_selection(selection, packs):
    if (selection.get("selection_sha256") != canonical_hash({k: v for k, v in selection.items() if k != "selection_sha256"})
            or selection.get("status") != "selected_for_measurement"
            or set(selection.get("tracks", {})) != {pack[0] for pack in packs}
            or set(selection.get("reports", {})) != set(packs)):
        raise ValueError("Expected complete immutable O20 validation selection for the declared packs")
    for pack in packs:
        rows = selection.get("reports", {}).get(pack, {}).get("runs", [])
        expected = {(epoch, effort) for epoch in (1, 2, 3) for effort in ("medium", "high")}
        if len(rows) != 6 or {(row["epochs"], row["request_options"]["reasoning_effort"]) for row in rows} != expected:
            raise ValueError("Report must retain every declared validation configuration")


def validate(report, plan, selection, selection_path, *, packs=None):
    packs = list(PACKS) if packs is None else packs
    if report.get("task") != "T78" or plan.get("task") != "T78" or report.get("plan_sha256") != canonical_hash(plan):
        raise ValueError("Report and frozen O20 plan do not match")
    if plan.get("selection_ref", {}).get("sha256") != sha(selection_path):
        raise ValueError("Selection differs from the frozen plan")
    validate_selection(selection, packs)
    cells = {}
    for cell in report.get("cells", []):
        pack, split = cell.get("pack"), cell.get("split")
        if pack not in packs or split not in SPLITS or (pack, split) in cells or cell.get("metric") != PACKS[pack][0]:
            raise ValueError("Unknown or duplicate report cell")
        if plan.get("splits") is not None and split not in plan["splits"]:
            raise ValueError("Report cell is outside its own frozen plan")
        if cell.get("status") not in {"measured", "unmeasured"}:
            raise ValueError("Report cell must distinguish measured and unmeasured")
        if cell["status"] == "measured":
            n, metric = SPLITS[split][0], PACKS[pack][0]
            for role in ("base", "round2"):
                summary = cell[role]
                if summary.get("n") != n:
                    raise ValueError("A measured cell must cover the complete frozen set")
                number(summary[metric])
                for count in ("empty_n", "invalid_n", "request_error_n"):
                    if type(summary.get(count)) is not int or not 0 <= summary[count] <= n:
                        raise ValueError("Measured output/error counts must remain available")
            ci = cell["comparison"][metric]
            interval(ci, n)
            if not math.isclose(ci["difference"], cell["round2"][metric] - cell["base"][metric], abs_tol=1e-10):
                raise ValueError("Paired point difference does not match measured summaries")
        cells[(pack, split)] = cell
    return cells


def bundle_inputs(bundle, root):
    """Validate independent captures without constructing a composite freeze."""
    if bundle.get("task") != "T78" or not isinstance(bundle.get("components"), list) or not bundle["components"]:
        raise ValueError("Expected a T78 presentation bundle with source components")
    selection_path = within(root, bundle["selection"])
    selection = read(selection_path)
    validate_selection(selection, list(PACKS))
    if selection.get("record_kind") == "combined_selection_with_metric_clarification":
        from . import o20_selection_record
        note = selection["metric_clarification"]
        if note != o20_selection_record.clarification(root, note["path"], note["sha256"]):
            raise ValueError("Combined selection Q66 clarification changed")
        core = {key: value for key, value in selection.items()
                if key not in o20_selection_record.ANNOTATION_FIELDS and key != "selection_sha256"}
        if canonical_hash(core) != selection.get("core_selection_sha256"):
            raise ValueError("Combined selection differs from its original validation core")
    cells, components = {}, []
    compared_fields = ("candidate_id", "model", "request_options", "validation_file_sha256",
                       "contract_sha256", "rows_sha256", "source_sha256", "gate_status",
                       "exploratory", "invalid_n", "validation_n")
    for item in bundle["components"]:
        plan_path, report_path = [within(root, item[key]) for key in ("plan", "report")]
        plan, report = read(plan_path), read(report_path)
        packs = list(plan.get("packs", {}))
        if not packs or set(packs) - set(PACKS):
            raise ValueError("Component plan must declare its exact O20 pack scope")
        component_selection_path = within(root, plan["selection_ref"]["path"])
        component_selection = read(component_selection_path)
        for pack in packs:
            original = component_selection["tracks"][pack[0]]
            combined = selection["tracks"][pack[0]]
            if any(key not in original or key not in combined or original[key] != combined[key] for key in compared_fields):
                raise ValueError("Combined selection differs from a component's actual selected model, options, validation or gate")
        component_cells = validate(report, plan, component_selection, component_selection_path, packs=packs)
        if set(cells) & set(component_cells):
            raise ValueError("Presentation components have overlapping pack/split cells")
        cells.update(component_cells)
        components.append({"plan_path": plan_path, "report_path": report_path,
                           "selection_path": component_selection_path, "plan_sha256": report["plan_sha256"],
                           "packs": packs, "splits": list(plan["splits"])})
    return selection, selection_path, cells, components


def sensitivity_inputs(bundle, cells, components, root):
    """Bind a secondary receipt to these exact original A capture plans."""
    from . import scoped_sensitivity
    reference = bundle.get("sensitivity_ref")
    measured_a = {key for key, cell in cells.items() if key[0] == "a-extract" and cell["status"] == "measured"}
    clarification_path = root / "evidence/round2/o20-metric-clarification.json"
    if reference is None:
        if measured_a and clarification_path.is_file():
            raise ValueError("Q66 requires strict field-F1 sensitivity beside measured A results")
        return None, None
    path = within(root, reference["path"])
    if sha(path) != reference.get("sha256"):
        raise ValueError("Sensitivity reference file hash changed")
    receipt = scoped_sensitivity.check(read(path), root=root)
    component = [item for item in components if item["plan_sha256"] == receipt["plan_sha256"]]
    if len(component) != 1 or "a-extract" not in component[0]["packs"]:
        raise ValueError("Sensitivity belongs to another original A capture plan")
    secondary_cells = {(cell["pack"], cell["split"]): cell for cell in receipt["cells"]}
    if set(secondary_cells) != {key for key in cells if key[0] == "a-extract"}:
        raise ValueError("Sensitivity must retain every A set in this reporting bundle")
    for key, secondary in secondary_cells.items():
        primary = cells[key]
        if secondary["status"] != primary["status"]:
            raise ValueError("Sensitivity and primary measurement availability differ")
        if secondary["status"] != "measured":
            continue
        for role in ("base", "round2"):
            if secondary["primary"][role] != primary[role]:
                raise ValueError("Sensitivity primary summaries differ from the original measured report")
        if secondary["primary"]["comparison"]["field_f1"] != primary["comparison"]["field_f1"]:
            raise ValueError("Sensitivity primary paired interval differs from the original report")
    return receipt, path


def render(report, plan, selection, *, root, report_path, plan_path, selection_path, output,
           components=None, validated_cells=None, bundle_path=None, sensitivity=None, sensitivity_path=None):
    cells = validate(report, plan, selection, selection_path) if components is None else validated_cells
    old = {pack: historical(root, pack) for pack in PACKS}
    rel = lambda path: link(path, output)
    rlink, plink = (rel(report_path), rel(plan_path)) if components is None else ("#source-components", "#source-components")
    slink = rel(selection_path)
    command_pairs = components or [{"plan_path": plan_path, "report_path": report_path}]
    rebuild_commands = "\n".join(
        f'.venv\\Scripts\\python.exe -m labs.round2.scoped_eval report --plan "{item["plan_path"].relative_to(root).as_posix()}" --output "{item["report_path"].relative_to(root).as_posix()}"'
        for item in command_pairs)
    if sensitivity is not None:
        rebuild_commands += ("\n" + '.venv\\Scripts\\python.exe -m labs.round2.scoped_sensitivity '
            f'--plan "{sensitivity["plan_ref"]["path"]}" --output "{sensitivity_path.relative_to(root).as_posix()}" '
            f'--clarification "{sensitivity["clarification_ref"]["path"]}"')
    clarification_path = root / "evidence/round2/o20-metric-clarification.json"
    if clarification_path.is_file():
        from .scoped_sensitivity import authority
        authority(clarification_path)
        if sensitivity is None and any(key[0] == "a-extract" and cell["status"] == "measured"
                                       for key, cell in cells.items()):
            raise ValueError("Q66 requires a presentation bundle with strict sensitivity for measured A results")
    clarification_text = (f"[Lead clarification Q66]({rel(clarification_path)}) requires the unchanged primary scorer "
        "and a secondary strict field-F1 sensitivity after the freeze, never used for selection."
        if clarification_path.is_file() else "The primary scorer remains unchanged.")
    render_command = (f'.venv\\Scripts\\python.exe -m labs.round2.scoped_report --bundle "{bundle_path.relative_to(root).as_posix()}" --output "{output.relative_to(root).as_posix()}"'
                      if components else
                      f'.venv\\Scripts\\python.exe -m labs.round2.scoped_report --report "{report_path.relative_to(root).as_posix()}" --plan "{plan_path.relative_to(root).as_posix()}" --selection "{selection_path.relative_to(root).as_posix()}" --output "{output.relative_to(root).as_posix()}"')
    lines = ["# Round 2: two-pack measurement", "",
        "This scorecard covers Track A extraction (`a-extract`) and Track B coding (`b-code`) under O20. "
        "The other two pattern packs, `a-code` and `b-extract`, are outside this scoped measurement. "
        "It does not complete the original four-pack experiment.", "",
        "## Learn", "",
        "### What this measures", "",
        "Extraction turns financial documents into fields that can be checked. Coding proposes a label from a closed taxonomy. "
        "Both feed a human review workflow; these scores do not authorize a financial decision "
        "([workshop use cases](../../the build plan (not published)#3-the-six-use-cases-and-their-labs)). "
        "The extraction primary metric is field F1, the balance of correct fields and missing or wrong fields. "
        "The coding primary metric is top-1 accuracy, the share of correct first labels "
        "([scoring implementation](../../labs/round2/evaluate.py)).", "",
        "Invalid or empty outputs always count as wrong for exact match and business metrics. Field F1 uses the unchanged "
        "pre-registered scorer: invalid and empty answers stay in the denominator, and correctly parsed fields from "
        "schema-invalid objects can still earn field credit "
        "([original extraction scorer](../../labs/lab01/evaluate.py)). " + clarification_text, "",
        "```mermaid", "flowchart LR", '  V["Frozen validation: 200 items"] --> S["Choose epoch and request settings"]',
        '  S --> F["Freeze models, prompts and held-out sets"]',
        '  F --> P["Untuned and round-2 first answers"]', '  P --> C["Paired 95% intervals and full error counts"]', "```", "",
        f"The [selection receipt]({slink}) uses validation only. The [original measurement plans]({plink}) freeze "
        "the same prompt and request settings for the current untuned and tuned model within each pack. "
        "Each item has one first answer, with no answer retry or reasoning-text substitution. "
        f"The [measured reports]({rlink}) pair the same item identities and retain request failures.", "",
        "An observed favorable difference requires a positive paired difference whose 95% interval excludes zero. "
        "An interval including zero means **no significant difference**. A missing measurement is **unmeasured**, "
        "which says nothing about statistical significance. These are document bootstrap intervals with 2,000 draws; "
        "template correlation and small realistic samples limit their interpretation "
        "([paired statistics](../../harness/fsi_ft/stats.py), [evidence standard](../../the build plan (not published)#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)).", "",
        "The untuned model runs on Managed Compute and the tuned model runs serverless. "
        "Weight identity, runtime and quantization equivalence are **UNVERIFIED**. The observed difference does not isolate "
        "the effect of fine-tuning ([serving provenance](../CHECKS.md)).", "",
        "### Selected recipes and their qualification", "",
        "| Pack | Selected validation configuration | Epochs | Learning-rate multiplier | Reasoning effort | Completion cap | Validation gate |",
        "|---|---|---:|---:|---|---:|---|"]
    for pack in PACKS:
        chosen = selection["tracks"][pack[0]]
        gate = ("passed" if chosen["gate_status"] == "passed" else
                f"exploratory: failed pre-registered validation invalid-output gate ({chosen['invalid_n']}/200)")
        lines.append(f"| {pack} | `{chosen['candidate_id']}` | {chosen['epochs']} | {chosen['learning_rate_multiplier']} | "
                     f"{chosen['request_options']['reasoning_effort']} | {chosen['request_options']['max_completion_tokens']} | {gate} |")
    lines += ["", "The preregistered validity gate requires fewer than 1% invalid first attempts: zero or one out of 200. "
        "An exploratory measurement does not repair or waive a failed gate. Epoch and request ranking uses the "
        "primary metric and paired validation intervals, then favors fewer epochs "
        "([selection implementation](../../labs/round2/scoped_select.py)).", "",
        "### Round 1 and round 2 beside each other", "",
        "Round-1 values below are copied exactly from the original scorecards. They are not rewritten or rescored. "
        "The historical contracts recorded a 4,096-token completion cap and omitted explicit `reasoning_effort`. "
        "The separate round-1 validation diagnostic used medium effort; it is not the historical held-out run. "
        "The new comparison uses the selected effort above and an 8,192-token cap. "
        "Direct paired round-2 minus round-1 statistics were not computed here. Cross-round columns are descriptive, "
        "not evidence that round 2 beat round 1. There is no round-1 sealed-v2 result in these original packs. "
        "The invalid and empty percentages beside current scores describe current captures, not the copied round-1 scores.", ""]
    for pack, (metric, _) in PACKS.items():
        historical_pack = old[pack]
        lines += [f"#### {pack}: {metric}", "",
            f"Historical evidence: [round-1 scorecard]({rel(historical_pack['scorecard'])}) and "
            f"[manifest]({rel(historical_pack['manifest_path'])}). Synthetic and realistic results stay together.", "",
            "| Set | n | Round-1 base | Round-1 tuned | Current base | Round-2 tuned | Round 2 minus current base, paired 95% interval | Assessment |",
            "|---|---:|---:|---:|---:|---:|---|---|"]
        for split, (n, label) in SPLITS.items():
            historical_values = [historical_pack["values"].get((role, split), "unmeasured") for role in ("base", "tuned")]
            cell = cells.get((pack, split))
            if cell and cell["status"] == "measured":
                current = [metric_cell(cell[role], metric) for role in ("base", "round2")]
                ci, assessment = interval(cell["comparison"][metric], n)
            else:
                current, ci, assessment = ["unmeasured"] * 2, "unmeasured", "unmeasured"
                if cell and cell.get("available_roles"):
                    assessment += "; only saved " + ", ".join(cell["available_roles"]) + " capture available"
            lines.append("| " + " | ".join([label, str(n), *historical_values, *current, ci, assessment]) + " |")
        lines.append("")
    lines += ["The 20-item realistic sets are agent-written, not human gold. The sealed-v2 set is a separate "
        "100-item assessment. Missing results are not zero scores. The original four-pack, five-model comparison "
        "and two-sample confidence experiment remain outside this scoped scorecard "
        "([original plan](../../an internal build note (not published))).", ""]
    if sensitivity is not None:
        lines += ["### Secondary sensitivity: strict extraction field F1", "",
            "This is computed after the capture freeze and is **never used for selection**. A schema-invalid record earns "
            "zero field credit: TP becomes zero, every known gold field is a false negative, and every original asserted "
            "field is a false positive. UNKNOWN and null retain the primary scorer's abstention convention. Valid records "
            "keep their original counts. Both models use the same rule and the same paired items, with 2,000 deterministic "
            f"bootstrap draws and a 95% interval ([saved-answer sensitivity]({rel(sensitivity_path)}), "
            "[implementation](../../labs/round2/scoped_sensitivity.py)).", "",
            "| Set | n | Current base strict F1 | Round-2 strict F1 | Round 2 minus base, paired 95% interval | Assessment | Agreement with primary |",
            "|---|---:|---:|---:|---|---|---|"]
        by_split = {cell["split"]: cell for cell in sensitivity["cells"]}
        for split, (n, label) in SPLITS.items():
            cell = by_split.get(split)
            if cell and cell["status"] == "measured":
                values = [metric_cell(cell[role], "strict_field_f1") for role in ("base", "round2")]
                ci, assessment = interval(cell["comparison"]["strict_field_f1"], n)
                differences = [key for key, differs in cell["disagrees_with_primary"].items() if differs]
                agreement = ("**DISAGREES with primary in " + " and ".join(differences) + "**"
                             if differences else "same sign and significance")
            else:
                values, ci, assessment, agreement = ["unmeasured"] * 2, "unmeasured", "unmeasured", "unmeasured"
            lines.append("| " + " | ".join([label, str(n), *values, ci, assessment, agreement]) + " |")
        lines += ["", "Invalid and empty counts below apply identically to the primary and strict sensitivity; "
                  "no answer is dropped or regenerated.", ""]
    lines += [
        "### Every validation configuration", "",
        "An empty answer is blank final content from a response without a request error. Invalid output also includes "
        "schema failures and request errors. Therefore zero empty answers can coexist with a failed validity gate. "
        "All 200 first attempts remain in the denominator "
        "([score_samples and summarize](../../labs/round2/evaluate.py)).", "",
        "| Pack | Epochs | Effort | Status | n | Primary metric | Empty | Invalid | Request errors | Chosen |",
        "|---|---:|---|---|---:|---:|---:|---:|---:|---|"]
    for pack in PACKS:
        for row in selection["reports"][pack]["runs"]:
            values = row if row["status"] == "complete" else row.get("available_completed_configuration")
            status = row["status"]
            if row["status"] != "complete" and values:
                status += "; this configuration captured, whole candidate incomplete"
            primary = fmt(values["primary_value"]) if values else "unmeasured"
            counts = [str(values[key]) if values else "unmeasured" for key in ("validation_n", "empty_n", "invalid_n", "request_error_n")]
            lines.append("| " + " | ".join([pack, str(row["epochs"]), row["request_options"]["reasoning_effort"],
                status, counts[0], primary, *counts[1:], "yes" if row["chosen_for_measurement"] else "no"]) + " |")
    if selection.get("a3_disposition"):
        lines += ["", "A3 disposition: " + esc(selection["a3_disposition"]["reason"]) +
                  f" ([bound receipt]({rel(root / selection['a3_disposition']['path'])}))."]
    lead_receipt = root / "evidence/round2/o20-approval.json"
    if lead_receipt.is_file():
        authority = read(lead_receipt)
        deviation = "fallback not run under lead instruction O20; carried into round 3 (T83)"
        if (authority.get("id") != "Q64" or authority.get("status") != "answered"
                or authority.get("answered_by") != "copilot" or deviation not in authority.get("answer", "")):
            raise ValueError("The declared fallback deviation must cite the actual answered Q64 receipt")
        lines += ["", "Declared deviation: **fallback not run under lead instruction O20; carried into round 3 (T83)** "
                  f"([lead instruction Q64]({rel(lead_receipt)})). "
                  "No other tuning is justified by these held-out results. A failed-gate extraction result is not an empty-answer defect fixed claim."]
    lines += ["", "### Held-out output reliability", "",
        "| Pack | Set | Model | n | Empty / n | Invalid / n | Request errors / n |",
        "|---|---|---|---:|---:|---:|---:|"]
    for pack in PACKS:
        for split, (n, label) in SPLITS.items():
            cell = cells.get((pack, split))
            for role in ("base", "round2"):
                if cell and cell["status"] == "measured":
                    summary = cell[role]
                    counts = [f"{summary[key]}/{n} ({100 * summary[key] / n:.2f}%)" for key in ("empty_n", "invalid_n", "request_error_n")]
                else:
                    counts = ["unmeasured"] * 3
                lines.append("| " + " | ".join([pack, label, role, str(n), *counts]) + " |")
    lines += ["", "### Design choices, time and cost", "",
        "The scoped comparison reuses the two trained pilot winners and measures the untuned base again under the same "
        "selected requests. Reusing historical base calls would mix request settings. Selecting on a sealed score, "
        "dropping failed requests, and retrying empty answers would change the experiment; none is part of this plan. "
        "One sample per item keeps this measurement separate from the planned agreement signal. **Auto-accept at 99% "
        "precision is not measured here**, so no auto-accept or review-time saving is claimed "
        f"([frozen scope]({plink})).", "",
        "Rendering this page makes no model calls. Capture timing depends on the recorded serving windows and throughput. "
        "Paid-operation estimates belong in [SPEND](../SPEND.md), and resource owners, deletion deadlines and cleanup receipts "
        "belong in [RESOURCES](../RESOURCES.md). No unavailable usage or hosting cost is treated as zero "
        "([Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).", "",
        "## Do", "",
        "### 1. Rebuild the measured comparison", "",
        f"**Do this:** From the repository root, run [scoped_eval.report](../../labs/round2/scoped_eval.py) against each original frozen plan. "
        "It reads saved answers and does not send model requests.", "", "```powershell",
        rebuild_commands,
        "```", "", "**You should see:** The existing immutable report, or a report containing measured and explicitly unmeasured cells.", "",
        "**What just happened:** The reporter checked saved response bindings and recomputed complete paired comparisons.", "",
        "**If it goes wrong:** Keep the original receipts. A changed hash or incomplete capture needs reconciliation; do not retry answered items.", "",
        "### 2. Render this scorecard", "",
        "**Do this:** Run [scoped_report.write](../../labs/round2/scoped_report.py) with the exact receipts.", "", "```powershell",
        render_command,
        "```", "", "**You should see:** This Markdown scorecard, including all twelve validation configurations and both historical packs.", "",
        "**What just happened:** The renderer copied the historical headline values and added the current measured evidence without rescoring round 1.", "",
        "**If it goes wrong:** Check the named report, plan and selection hashes. Missing measurements must remain unmeasured.", "",
        "### 3. Read the decision and verify cleanup", "",
        "**Do this:** Read the synthetic, realistic and sealed rows together. Then inspect the recorded cleanup using "
        "[the resource ledger](../RESOURCES.md), written by the owning lifecycle code.", "", "```powershell",
        'Get-Content -LiteralPath "evidence/round2/scorecard.md"', 'Get-Content -LiteralPath "evidence/RESOURCES.md"', "```", "",
        "**You should see:** Every claimed favorable result has a paired interval above zero. Failed validation gates stay failed, "
        "and deleted measurement deployments have receipts.", "",
        "**What just happened:** You separated quality, uncertainty, service reliability and resource cleanup before deciding what needs further work.", "",
        "**If it goes wrong:** An unresolved cleanup or missing set remains outstanding. Keep it visible in the task and evidence rather than marking the experiment complete.", ""]
    if components:
        lines += ["## Source components", "",
            "This is a presentation merge only. Each component retains its original frozen plan, model selection and measured report. "
            "No composite capture freeze was created. The bundle does not authorize requests or change a model choice. "
            f"The [reporting-only manifest]({rel(output.parent / (bundle_path.stem + '.manifest.json'))}) binds the presentation inputs.", "",
            "| Packs | Sets | Original plan | Frozen plan SHA-256 | Measured report | Original selection |",
            "|---|---|---|---|---|---|"]
        for item in components:
            lines.append(f"| {', '.join(item['packs'])} | {', '.join(item['splits'])} | "
                         f"[{item['plan_path'].parent.name}]({rel(item['plan_path'])}) | `{item['plan_sha256']}` | "
                         f"[report]({rel(item['report_path'])}) | [selection]({rel(item['selection_path'])}) |")
        lines.append("")
    lines += ["## Input receipts", "", "| Input | SHA-256 |", "|---|---|"]
    inputs = ([bundle_path, selection_path] + [item[key] for item in components for key in ("plan_path", "report_path", "selection_path")]
              if components else [report_path, plan_path, selection_path])
    if lead_receipt.is_file():
        inputs.append(lead_receipt)
    if clarification_path.is_file():
        inputs.append(clarification_path)
    if sensitivity_path is not None:
        inputs.append(sensitivity_path)
    for value in old.values():
        inputs.extend([value["scorecard"], value["manifest_path"]])
    lines.extend(f"| [{path.relative_to(root).as_posix()}]({rel(path)}) | `{sha(path)}` |" for path in dict.fromkeys(inputs))
    lines += ["", "## Sources", "",
        f"- [Current paired measurements]({rlink})", f"- [Frozen O20 measurement plan]({plink})",
        f"- [Validation-only model selection]({slink})",
        "- [Round-1 extraction evidence](../lab01/trackA/scorecard.md)",
        "- [Round-1 coding evidence](../lab02/trackB/scorecard.md)",
        "- [Selection implementation](../../labs/round2/scoped_select.py)",
        "- [Capture and paired-report implementation](../../labs/round2/scoped_eval.py)",
        "- [Scoring definitions](../../labs/round2/evaluate.py)",
        "- [Secondary strict field-F1 implementation](../../labs/round2/scoped_sensitivity.py)",
        "- [Paired bootstrap implementation](../../harness/fsi_ft/stats.py)",
        "- [Workshop evidence standard](../../the build plan (not published)#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)",
        "- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)", ""]
    return "\n".join(lines)


def write(*, report=None, plan=None, selection="evidence/round2/o20-selection.json",
          output="evidence/round2/scorecard.md", root=ROOT, bundle=None):
    root = Path(root).resolve()
    destination = within(root, output)
    if destination.suffix.lower() != ".md" or not destination.is_relative_to(root / "evidence/round2"):
        raise ValueError("Write the Markdown scorecard only under evidence/round2")
    if bundle is not None:
        if report is not None or plan is not None:
            raise ValueError("Use a presentation bundle or one report/plan pair, not both")
        bundle_path = within(root, bundle)
        bundle_value = read(bundle_path)
        selected, selection_path, cells, components = bundle_inputs(bundle_value, root)
        sensitivity, sensitivity_path = sensitivity_inputs(bundle_value, cells, components, root)
        text = render(None, None, selected, root=root, report_path=None, plan_path=None,
                      selection_path=selection_path, output=destination, components=components,
                      validated_cells=cells, bundle_path=bundle_path,
                      sensitivity=sensitivity, sensitivity_path=sensitivity_path)
        presentation_paths = [bundle_path, selection_path] + [
            item[key] for item in components for key in ("plan_path", "report_path", "selection_path")]
        presentation_paths.extend(root / folder / name for _, folder in PACKS.values()
                                  for name in ("scorecard.md", "manifest.json"))
        lead_path = root / "evidence/round2/o20-approval.json"
        if lead_path.is_file():
            presentation_paths.append(lead_path)
        clarification_path = root / "evidence/round2/o20-metric-clarification.json"
        if clarification_path.is_file():
            presentation_paths.append(clarification_path)
        if sensitivity_path is not None:
            presentation_paths.append(sensitivity_path)
        manifest = {"task": "T78", "reporting_only": True, "capture_authority": False,
                    "purpose": "Bind a presentation merge; each original capture freeze remains separate",
                    "inputs": {path.relative_to(root).as_posix(): sha(path) for path in presentation_paths}}
        manifest_path = destination.parent / (bundle_path.stem + ".manifest.json")
        if manifest_path.exists() and read(manifest_path) != manifest:
            raise ValueError("Presentation source/report changed after its immutable reporting manifest")
    else:
        if report is None or plan is None:
            raise ValueError("Provide a presentation bundle or both report and plan")
        report_path, plan_path, selection_path = [within(root, value) for value in (report, plan, selection)]
        text = render(read(report_path), read(plan_path), read(selection_path), root=root,
                      report_path=report_path, plan_path=plan_path, selection_path=selection_path, output=destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if bundle is not None and not manifest_path.exists():
        with manifest_path.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(manifest, handle, indent=2)
            handle.write("\n")
    if not destination.exists() or destination.read_text(encoding="utf-8") != text:
        destination.write_text(text, encoding="utf-8", newline="\n")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report")
    parser.add_argument("--plan")
    parser.add_argument("--bundle", help="Presentation-only JSON manifest of independently frozen source components")
    parser.add_argument("--selection", default="evidence/round2/o20-selection.json")
    parser.add_argument("--output", default="evidence/round2/scorecard.md")
    path = write(**vars(parser.parse_args()))
    print(json.dumps({"scorecard": path.relative_to(ROOT).as_posix(), "sha256": sha(path)}))


if __name__ == "__main__":
    main()
