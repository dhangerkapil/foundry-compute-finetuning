"""Render round-2 evidence from frozen saved captures, without dataset reads.

Input is one per-pack JSON spec: schema_version=1, task=T78, pack, fixture,
freeze={path,sha256}, captures={role:{split:{capture:REF,response_archive:REF}}}.
All five roles and all three held-out sets are mandatory. Response archives
use {schema_version:1,capture_contract_sha256,envelopes:[original envelopes]}.
Only repository evidence/ and outputs/ JSON files can be referenced. The
freeze verifier reads validation evidence; this renderer never opens a dataset.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import re

from fsi_ft.evaluate import canonical_hash, summarize_telemetry
from fsi_ft.stats import paired_bootstrap
from labs.lab01.evaluate import CostBudget
from labs.round2 import evaluate, freeze_eval, infer, report_details

ROOT = Path(__file__).resolve().parents[2]
SPLITS = ("test", "realistic", "sealed-v2")
ROLES = freeze_eval.ROLES
REFERENCES = ("base20b", "round1", "oss120b", "frontier")
NAMES = {"base20b": "Untuned 20B", "round1": "Round 1 tuned", "round2": "Round 2 tuned",
         "oss120b": "Untuned 120B", "frontier": "Frontier"}
RECORD_FIELDS = ("id", "pack", "split", "variant", "subtask", "difficulty", "messages",
                 "input", "gold", "schema", "source_sha256")
CAVEAT = ("The untuned 20B baseline runs on Managed Compute. The tuned models run serverless. "
          "Weight identity, serving runtime and quantization equivalence are UNVERIFIED. "
          "The observed paired difference does not isolate the effect of fine-tuning.")


def require(condition, message):
    if not condition:
        raise ValueError(message)


class EvidenceFiles:
    """Pinned evidence only; never accept a data/, private or escaping path."""
    def __init__(self, root):
        self.root, self.files = Path(root).resolve(), {}

    def path(self, relative):
        require(isinstance(relative, str) and "\\" not in relative and ":" not in relative,
                "Use a repository-relative evidence JSON path")
        parts = PurePosixPath(relative).parts
        require(parts and parts[0] in {"evidence", "outputs"} and not any(p in {".", ".."} for p in parts)
                and relative.endswith(".json"), "Report accepts evidence or output JSON, never dataset paths")
        path = (self.root / relative).resolve()
        require(path.is_relative_to(self.root), "Evidence path escapes the repository")
        return path

    def read(self, reference):
        require(isinstance(reference, dict) and set(reference) == {"path", "sha256"}
                and isinstance(reference["sha256"], str)
                and re.fullmatch(r"[0-9a-f]{64}", reference["sha256"]), "Expected an exact path and SHA-256 reference")
        path = self.path(reference["path"])
        raw = path.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == reference["sha256"], "Referenced evidence bytes changed")
        self.files[reference["path"]] = reference["sha256"]
        return freeze_eval.read_json(raw)

    def unchanged(self):
        for path, digest in self.files.items():
            require(hashlib.sha256(self.path(path).read_bytes()).hexdigest() == digest,
                    "Evidence changed during report construction")


def _capture(files, references, frozen, pack, role, split, *, fixture):
    require(isinstance(references, dict) and set(references) == {"capture", "response_archive"},
            "Every capture needs its immutable original response archive")
    saved, archive = files.read(references["capture"]), files.read(references["response_archive"])
    contract = saved.get("contract", {})
    model = frozen["packs"][pack]["roles"][role]
    n, kind = evaluate.SIZES[split], pack.split("-", 1)[1]
    require(saved.get("complete") is True and saved.get("selection_eligible") is False
            and saved.get("contract_sha256") == canonical_hash(contract)
            and contract.get("schema_version") == 1 and contract.get("task") == "T78"
            and contract.get("pack") == pack and contract.get("split") == split and contract.get("role") == role
            and contract.get("freeze_sha256") == frozen["freeze_sha256"]
            and contract.get("identity") == model["identity"] and contract.get("options") == model["request_options"]
            and contract.get("gate_sha256") == model["gate"]["sha256"]
            and contract.get("fixture", False) is fixture
            and contract.get("n") == n and contract.get("samples_per_item") == 2
            and type(contract.get("sdk_max_retries")) is int and contract["sdk_max_retries"] == 0,
            "Capture is incomplete or differs from the frozen model, settings or gate")
    require(all(contract.get("implementation_sha256", {}).get(k) == frozen["implementation_sha256"][k]
                for k in ("infer", "evaluate")), "Capture scorer or request implementation differs from the freeze")
    rows = saved.get("rows", [])
    require(len(rows) == n and len({r.get("id") for r in rows}) == n
            and saved.get("rows_sha256") == canonical_hash(rows), "Capture rows are changed, duplicate or incomplete")
    records = [{k: row[k] for k in RECORD_FIELDS} for row in rows]
    require(canonical_hash(records) == contract.get("records_sha256")
            and all(r["pack"] == pack and r["split"] == split and r["variant"] is None
                    and r["source_sha256"] == contract.get("source_sha256") for r in records),
            "Saved records differ from the complete frozen capture contract")
    envelopes = archive.get("envelopes", [])
    require(archive.get("schema_version") == 1 and archive.get("capture_contract_sha256") == canonical_hash(contract)
            and isinstance(envelopes, list) and len(envelopes) == 2 * n, "Response archive is incomplete or belongs to another capture")
    by_request = {e.get("request_sha256"): e for e in envelopes}
    require(len(by_request) == 2 * n, "Response archive repeats an independent sample")
    price = contract.get("price", {})
    budget = saved.get("budget", {})
    require(type(budget.get("attempts")) is int and budget["attempts"] == 2 * n
            and budget.get("pending_reservations") == 0 and budget.get("sdk_max_retries") == 0,
            "Complete captures must account for every first-attempt request without pending charges")
    accountant = CostBudget(files.root / "outputs/round2/offline-report-no-writes", price, budget.get("limit_usd", 0))
    rescored, used, charged, all_samples, captured_at = [], set(), 0., [], []
    for record, original in zip(records, rows, strict=True):
        samples = []
        for index in (0, 1):
            request = {**infer.request_contract(record, model["identity"], model["request_options"], index),
                "freeze_sha256": frozen["freeze_sha256"], "incarnation_sha256": canonical_hash(model["identity"]),
                "price_sha256": canonical_hash(price)}
            digest = canonical_hash(request)
            require(digest in by_request, "Missing exact original first-attempt request")
            envelope = by_request[digest]
            response = envelope.get("response", {})
            require(envelope.get("contract") == request and envelope.get("response_sha256") == canonical_hash(response)
                    and isinstance(response.get("output"), str)
                    and type(response.get("attempts")) is int and response["attempts"] == 1
                    and type(response.get("sdk_max_retries")) is int and response["sdk_max_retries"] == 0
                    and isinstance(response.get("_budget_attempt_id"), str) and response["_budget_attempt_id"],
                    "Saved response or one-dispatch policy differs from its immutable request")
            at = freeze_eval.timestamp(envelope["captured_at"])
            require(at >= freeze_eval.timestamp(frozen["frozen_at"])
                    and at >= freeze_eval.timestamp(model["identity"]["created_at"]),
                    "Held-out response predates the freeze or its deployment incarnation")
            managed = model["identity"].get("managed_compute")
            if managed:
                require(freeze_eval.timestamp(managed["accepted_at"]) <= at < freeze_eval.timestamp(managed["delete_by"]),
                        "Managed response is outside its original admitted lifetime")
            sample = {**response, "sample_id": digest, "sample_index": index,
                      "request_sha256": digest, "captured_at": envelope["captured_at"]}
            samples.append(sample)
            charged += accountant.actual(response, accountant.ceiling(request))
            used.add(digest)
            captured_at.append(envelope["captured_at"])
        rebuilt = evaluate.score_samples(record, samples, kind)
        require(canonical_hash(rebuilt) == canonical_hash(original), "Saved score or sample differs from independent first-attempt rescoring")
        rescored.append(rebuilt)
        all_samples.extend(samples)
    require(used == set(by_request), "Archive contains unexpected requests")
    recorded_charge = budget.get("charged_or_reserved_usd")
    require(type(recorded_charge) in (int, float) and math.isfinite(recorded_charge)
            and math.isclose(recorded_charge, charged, rel_tol=1e-9, abs_tol=1e-9),
            "Recorded cost does not match saved usage and retained error ceilings")
    summary = evaluate.summarize(rescored, kind)
    gate = evaluate.gate_metrics(rescored, model["gate"])
    telemetry = summarize_telemetry(all_samples, price)
    token_usd = telemetry["cost"].get("token_usd")
    token_usd_per_1000_items = None if token_usd is None else 1000 * token_usd / n
    # summarize_telemetry defaults to zero hosting hours and treats each input
    # row as an item. Here those rows are requests, and hosting is unmeasured.
    # Keep unavailable totals explicit instead of publishing a numeric all-in
    # cost or the per-request amount under a per-item field.
    telemetry["cost"].update(
        status="partial" if token_usd is not None else "unavailable",
        scope="token usage only; training and hosting are not included",
        token_usd=token_usd, token_usd_per_1000_items=token_usd_per_1000_items,
        hosting_usd=None, hosting_hours=None, hosting_amortization_items=None,
        total_usd=None, per_1000_items_usd=None)
    telemetry.update(requests=2 * n, items=n, unit="independent requests; two requests per item",
        token_usd_per_1000_items=token_usd_per_1000_items,
        token_usd_per_accepted_item=None if token_usd is None or not gate["accepted_n"] else token_usd / gate["accepted_n"],
        recorded_charge_or_retained_ceiling_usd=charged,
        hosting_cost_status="not included; requires separate owned deployment lifetime receipts",
        total_cost_status="unavailable; training and hosting are not added to token usage here")
    summary.update(gate=gate, telemetry=telemetry,
        sample_error_n=sum(s.get("error") is not None for s in all_samples),
        sample_empty_n=sum(s.get("error") is None and not s["output"].strip() for s in all_samples),
        finish_reasons=dict(Counter(str(s.get("finish_reason")) for s in all_samples)))
    return rescored, {"capture": references["capture"], "response_archive": references["response_archive"],
        "contract_sha256": canonical_hash(contract), "rows_sha256": canonical_hash(rescored),
        "source_sha256": contract["source_sha256"], "identity": model["identity"],
        "request_options": model["request_options"], "gate_sha256": model["gate"]["sha256"],
        "captured_at": {"first": min(captured_at), "last": max(captured_at)}, "summary": summary}


def build(spec_path, *, root=ROOT, resamples=2000):
    require(type(resamples) is int and resamples >= 1, "Use a positive bootstrap sample count")
    files = EvidenceFiles(root)
    path = files.path(str(spec_path))
    spec_reference = {"path": str(spec_path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    spec = files.read(spec_reference)
    require(set(spec) == {"schema_version", "task", "pack", "fixture", "freeze", "captures"}
            and spec["schema_version"] == 1 and spec["task"] == "T78" and spec["pack"] in evaluate.PACKS
            and type(spec["fixture"]) is bool and set(spec["captures"]) == set(ROLES), "Invalid complete per-pack report specification")
    frozen = files.read(spec["freeze"])
    require(frozen == freeze_eval.check(spec["freeze"]["path"], root=Path(root)), "Frozen evidence audit differs from supplied manifest")
    pack, fixture = spec["pack"], spec["fixture"]
    require(fixture or resamples >= 2000, "Measured reports require at least2000 paired bootstrap draws")
    kind = pack.split("-", 1)[1]
    primary = "field_f1" if kind == "extract" else "accuracy"
    data, runs, seen = {}, {}, set()
    for role in ROLES:
        require(set(spec["captures"][role]) == set(SPLITS), "Every role requires all three evaluation sets")
        data[role], runs[role] = {}, {}
        for split in SPLITS:
            ref = spec["captures"][role][split]
            require(ref["capture"]["path"] not in seen, "Two evaluation cells reuse the same capture")
            seen.add(ref["capture"]["path"])
            data[role][split], runs[role][split] = _capture(files, ref, frozen, pack, role, split, fixture=fixture)
    comparisons = {}
    for split in SPLITS:
        # Every comparator sees the same IDs, prompts, schemas and labels.
        for role in ROLES[1:]:
            evaluate._paired_rows(data["base20b"][split], data[role][split])
        for role in ("round1", "round2"):
            require(runs[role][split]["request_options"] == runs["base20b"][split]["request_options"],
                    "The three20B comparisons require identical frozen request settings")
    for reference in REFERENCES:
        comparisons[reference] = {}
        for split in SPLITS:
            left, right = evaluate._paired_rows(data[reference][split], data["round2"][split])
            metrics = evaluate.compare_rows(left, right, kind,
                base_gate=frozen["packs"][pack]["roles"][reference]["gate"],
                tuned_gate=frozen["packs"][pack]["roles"]["round2"]["gate"], resamples=resamples)
            metrics["request_error_rate"] = paired_bootstrap(
                [r["samples"][0].get("error") is not None for r in left],
                [r["samples"][0].get("error") is not None for r in right],
                n_resamples=resamples, higher_is_better=False)
            if reference != "round1":
                for interval in metrics.values():
                    interval["statistical_conclusion"] = interval["conclusion"]
                    interval["conclusion"] = {"improvement": "observed favorable difference; tuning effect not isolated",
                        "regression": "observed unfavorable difference; tuning effect not isolated",
                        "no significant difference": "no significant difference"}[interval["conclusion"]]
                    interval["comparison_scope"] = ("cross-serving observation" if reference == "base20b"
                                                    else "different-model observation")
            comparisons[reference][split] = metrics
    result = {"schema_version": 1, "task": "T78", "pack": pack, "fixture": fixture,
        "evidence_label": "SYNTHETIC FIXTURE. Not workshop model results." if fixture else "Measured held-out captures",
        "spec": spec_reference, "freeze": spec["freeze"], "freeze_sha256": frozen["freeze_sha256"],
        "primary_metric": primary, "runs": runs, "comparisons": comparisons,
        "examples": report_details.build(data, pack=pack, fixture=fixture),
        "sealed_round2_vs_round1_conclusion": comparisons["round1"]["sealed-v2"][primary]["conclusion"],
        "cross_serving_caveat": CAVEAT, "round1_preserved": True,
        "grading": {"sample": "First final answer only; errors and empty answers remain in denominator",
            "agreement": "Two independent samples; frozen validation gate; second sample never replaces first",
            "bootstrap": {"confidence": .95, "resamples": resamples, "seed": 42, "unit": "paired document"},
            "precision": "Wilson95% interval for accepted precision; no 99% population guarantee",
            "scope": "All saved cells re-scored; no dataset reads or parameter selection"},
        "source_files_sha256": dict(sorted(files.files.items())),
        "implementation_sha256": {"report": infer.source_hash(Path(__file__)),
                                  "report_details": infer.source_hash(Path(report_details.__file__)),
                                  "evaluate": infer.source_hash(Path(evaluate.__file__))}}
    files.unchanged()
    result["report_sha256"] = canonical_hash(result)
    return result


def _pct(value):
    return "unavailable" if value is None else f"{100 * value:.1f}%"


def _number(value, digits=3):
    return "unavailable" if value is None else f"{value:.{digits}f}"


def _interval(value):
    return (f"{100 * value['difference']:+.1f} pp [{100 * value['ci_low']:+.1f}, "
            f"{100 * value['ci_high']:+.1f}]; {value['conclusion']}")


def markdown(result):
    primary = result["primary_metric"]
    metric_name = "field F1" if primary == "field_f1" else "accuracy"
    lines = [f"# Round 2: {result['pack']}", "", f"**{result['evidence_label']}**", "",
        f"Round 2 versus round 1 on sealed-v2: **{result['sealed_round2_vs_round1_conclusion']}**.", "",
        "The three sets appear beside one another. Test is synthetic; realistic and sealed-v2 are not human gold.", "",
        f"| Model: {metric_name} | Synthetic test (300) | Realistic (20) | Sealed-v2 (100) |",
        "|---|---:|---:|---:|"]
    for role in ROLES:
        lines.append("| " + NAMES[role] + " | " + " | ".join(_pct(result["runs"][role][s]["summary"][primary]) for s in SPLITS) + " |")
    lines.extend(["", "![All five model scores on all three sets](charts/primary.png)", "",
        "## Paired differences", "", "Differences are round 2 minus the named reference, in percentage points (pp), with paired 95% intervals. An interval containing zero means no significant difference. Lower empty, invalid and request-error rates are better. The 120B and frontier comparisons measure differences between models; they do not isolate a tuning effect.", "",
        "| Reference and metric | Synthetic test | Realistic | Sealed-v2 |", "|---|---|---|---|"])
    shown = (primary, "empty_rate", "invalid_rate", "request_error_rate", "acceptance_coverage", "correctly_accepted_share")
    for reference in REFERENCES:
        for metric in shown:
            lines.append("| " + NAMES[reference] + ": " + metric.replace("_", " ") + " | " +
                " | ".join(_interval(result["comparisons"][reference][s][metric]) for s in SPLITS) + " |")
    lines.extend(["", "## First-attempt failures and the frozen acceptance gate", "",
        "Each cell shows empty / invalid / request-error counts, followed by accepted coverage and precision. Invalid includes request errors. Acceptance uses two schema-valid matching answers without UNKNOWN or null. The gate was fixed on validation; observed 99% precision is not a population guarantee.", "",
        "| Model | Synthetic test | Realistic | Sealed-v2 |", "|---|---|---|---|"])
    for role in ROLES:
        cells = []
        for split in SPLITS:
            m = result["runs"][role][split]["summary"]
            g = m["gate"]
            ci = g["precision_ci95"]
            cells.append(f"{m['empty_n']} / {m['invalid_n']} / {m['request_error_n']}; "
                f"coverage {_pct(g['coverage'])}; precision {_pct(g['precision'])} "
                f"[{_pct(ci['low'])}, {_pct(ci['high'])}]; share at observed99% {_pct(g['auto_share_at_99pct_precision'])}")
        lines.append("| " + NAMES[role] + " | " + " | ".join(cells) + " |")
    lines.extend(["", "## Token cost and request latency", "",
        "Each cell shows estimated token USD per 1,000 items and request p50 / p95 seconds. Each item uses two requests. Missing usage stays unavailable. Token cost excludes training and hosting; this is not an all-in cost or an invoice. Retained error ceilings and detailed observations are in report.json.", "",
        "| Model | Synthetic test | Realistic | Sealed-v2 |", "|---|---|---|---|"])
    for role in ROLES:
        cells = []
        for split in SPLITS:
            t = result["runs"][role][split]["summary"]["telemetry"]
            cells.append(f"USD {_number(t['token_usd_per_1000_items'])}; "
                f"{_number(t['latency_p50_seconds'])} / {_number(t['latency_p95_seconds'])} s")
        lines.append("| " + NAMES[role] + " | " + " | ".join(cells) + " |")
    lines.extend(["", "## Model and serving provenance", "", result["cross_serving_caveat"], "",
        "The participant comparison is the model you can run without fine-tuning compared with the model you run after fine-tuning. Round-1 evidence is unchanged; these are fresh calls on its retained model.", "",
        "| Role | Model | Version | Serving |", "|---|---|---|---|"])
    for role in ROLES:
        identity = result["runs"][role]["test"]["identity"]
        model = identity["model"]
        # These values are plain text in the escaped Markdown renderer.
        cells = [NAMES[role], model["name"], model.get("version", "not separately reported"), identity["sku"]["name"]]
        lines.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in cells) + " |")
    lines.extend(["", f"Freeze SHA-256: `{result['freeze_sha256']}`.", "",
        "Hashes, all capture references, per-set source hashes, actual sample dates, prices and paired metrics are in [report.json](report.json). All runs are reported, including non-improvements.", "",
        "[Traceable first-answer examples](examples.md) show wins, regressions and unchanged outcomes against untuned 20B and round 1. They disclose every set's available counts and any shortage of qualifying cases. Examples illustrate exact record correctness; paired intervals determine the aggregate conclusion.", "",
        "## Sources", "", "- [Verified saved evidence and source hashes](report.json).",
        "- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management).",
        "- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview).",
        "- [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types).", ""])
    return "\n".join(lines)


def _write_unchanged(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(path.read_bytes() == content, "Refusing to replace a different published round2 artifact")
        return
    with path.open("xb") as handle:
        handle.write(content)


def render(spec_path, *, root=ROOT, resamples=2000):
    result = build(spec_path, root=root, resamples=resamples)
    pack = result["pack"]
    if result["fixture"]:
        output = Path(root) / "outputs/round2/report-fixtures" / pack
    else:
        output = Path(root) / "evidence" / ("lab01" if pack.endswith("extract") else "lab02") / ("track" + pack[0].upper()) / "round2"
    text = markdown(result)
    import mistune
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'><title>Round 2 evidence</title>"
        "<style>body{font:16px system-ui;max-width:1320px;margin:2rem auto;padding:1rem;line-height:1.5}"
        "table{border-collapse:collapse;display:block;overflow-x:auto}th,td{border:1px solid #aaa;padding:.5rem}"
        "th{background:#eef2f8}img{max-width:100%;height:auto}code{overflow-wrap:anywhere}</style></head><body>" +
        mistune.create_markdown(escape=True, plugins=["table"])(text) + "</body></html>")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(12, 4.8))
    colors = ("#607d8b", "#a86418", "#1565c0", "#6a4691", "#247447")
    for index, role in enumerate(ROLES):
        xs = [x + (index - 2) * .16 for x in range(3)]
        ax.bar(xs, [100 * result["runs"][role][s]["summary"][result["primary_metric"]] for s in SPLITS],
               width=.15, label=NAMES[role], color=colors[index])
    ax.set_xticks(range(3), ["Synthetic test (n=300)", "Realistic (n=20)\nNot human gold", "Sealed-v2 (n=100)\nNot human gold"])
    ax.set_ylabel(result["primary_metric"].replace("_", " ") + " (%)")
    ax.set_ylim(0, 105)
    ax.set_title(("SYNTHETIC FIXTURE: " if result["fixture"] else "") + pack + ": all three held-out sets")
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(.5, -.2), frameon=False)
    ax.grid(axis="y", alpha=.2)
    ax.set_axisbelow(True)
    fig.tight_layout()
    image = io.BytesIO()
    fig.savefig(image, format="png", dpi=150, bbox_inches="tight", metadata={"Software": "FSI round2 offline report"})
    plt.close(fig)
    _write_unchanged(output / "report.json", (json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode())
    _write_unchanged(output / "scorecard.md", text.encode())
    _write_unchanged(output / "scorecard.html", page.encode())
    _write_unchanged(output / "charts/primary.png", image.getvalue())
    _write_unchanged(output / "examples.json", (json.dumps(result["examples"], indent=2,
        ensure_ascii=False, allow_nan=False) + "\n").encode())
    _write_unchanged(output / "examples.md", report_details.markdown(result["examples"]).encode())
    return {"output": output.relative_to(Path(root)).as_posix(), "report_sha256": result["report_sha256"],
            "fixture": result["fixture"], "sealed_round2_vs_round1_conclusion": result["sealed_round2_vs_round1_conclusion"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "render"))
    parser.add_argument("--spec", required=True)
    parser.add_argument("--resamples", type=int, default=2000)
    args = parser.parse_args(argv)
    result = (render if args.action == "render" else build)(args.spec, resamples=args.resamples)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
