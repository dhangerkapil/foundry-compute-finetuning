"""Build the Lab 3A or 3B evidence-pack files from saved runs: charts, manifest.json, cost_latency.md.

  python -m labs.lab03_common.report --lab 3a

Reads only evidence/<lab>/<run>/summary.json, cases.jsonl and compare-base-vs-<run>.json. It makes no
model call and does not change any scored file. The before is always `base`; `base-mc6c` is shown
only as a repeat of the same untuned model. Training curves are not redrawn: the workflow reuses the
Lab 1 and Lab 2 Track A models, so the manifest links their training.png and telemetry.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from labs.lab03_common import workflow as wf
from labs.lab03_common.run import LABS, load_pair

BEFORE = "base"
TUNED = ("tuned-extract-only", "tuned-code-only", "tuned")
REPEAT = "base-mc6c"
METRICS = {  # summary key, compare key, label
    "extract_all_fields_exact": ("extract_all_fields_exact", "Extract: all fields exact"),
    "extract_critical_fields_exact": ("extract_critical_fields_exact", "Extract: critical fields exact"),
    "code_accuracy": ("code_correct", "Code: accuracy"),
    "ticket_correct": ("ticket_correct", "Ticket correct"),
}
# Okabe-Ito colours, distinguishable with common colour-vision deficiencies.
COLOURS = {"base": "#7f7f7f", "tuned-extract-only": "#56B4E9", "tuned-code-only": "#E69F00",
           "tuned": "#0072B2", "base-mc6c": "#bbbbbb"}
TRACK_A = {
    "extract": {"handoff": "evidence/lab01/trackA/workflow-handoff.json", "manifest": "evidence/lab01/trackA/manifest.json",
                "training_png": "evidence/lab01/trackA/training.png",
                "telemetry": "evidence/lab01/trackA/training-telemetry.json"},
    "code": {"handoff": "evidence/lab02/trackA/workflow-handoff.json", "manifest": "evidence/lab02/trackA/manifest.json",
             "training_png": "evidence/lab02/trackA/training.png",
             "telemetry": "evidence/lab02/trackA/training-telemetry.json"},
}


def load_runs(lab: str) -> dict[str, dict]:
    """Every run, each checked against its own cases hash and against `base` for comparability."""
    runs = {}
    for name in (*TUNED, REPEAT):
        before, after = load_pair(lab, BEFORE, name)
        runs.setdefault(BEFORE, before)
        runs[name] = after
    return runs


def saved_compare(lab: str, name: str) -> dict:
    path = wf.ROOT / "evidence" / LABS[lab]["name"] / f"compare-{BEFORE}-vs-{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def compares(lab: str, runs: dict, splits=("test", "realistic")) -> dict[str, dict]:
    """Paired intervals recomputed from the loaded, hash-checked runs.

    The saved compare file must equal the recomputation, so a stale file (scored again, compared
    before) can never put old intervals beside new bars.
    """
    out = {}
    for name in (*TUNED, REPEAT):
        fresh = {s: wf.compare_runs(runs[BEFORE], runs[name], split=s) for s in splits}
        saved = saved_compare(lab, name)
        if any(saved.get(s) != json.loads(json.dumps(fresh[s])) for s in splits):
            raise SystemExit(f"compare-{BEFORE}-vs-{name}.json is stale: it does not match the paired intervals "
                             f"recomputed from the scored runs. Rerun: run compare --lab {lab} --before {BEFORE} "
                             f"--after {name}")
        out[name] = fresh
    return out


def check_lineage(runs: dict) -> dict[str, dict]:
    """The Track A handoff of each tuned step, refused unless it names the deployment that was scored."""
    handoffs = {}
    for step, paths in TRACK_A.items():
        handoff = json.loads((wf.ROOT / paths["handoff"]).read_text(encoding="utf-8"))
        uses = [name for name in TUNED if name == "tuned" or name == f"tuned-{step}-only"]
        scored = {runs[name]["manifest"][f"{step}_deployment"] for name in uses}
        if scored != {handoff["name"]}:
            raise SystemExit(f"The tuned {step} step was scored on {sorted(scored)}, but {paths['handoff']} names "
                             f"{handoff['name']}. Supply the handoff for the deployment that was scored before "
                             "attributing its training lineage.")
        handoffs[step] = handoff
    return handoffs


def charts(lab: str, runs: dict, comp: dict, out: Path) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out.mkdir(parents=True, exist_ok=True)
    title = {"3a": "Lab 3A disputes", "3b": "Lab 3B settlement"}[lab]
    written = []
    order = (BEFORE, *TUNED)

    for split in ("test", "realistic"):
        n = runs[BEFORE]["summary"][split]["n"]
        fig, ax = plt.subplots(figsize=(10, 5.2))
        width = 0.2
        for i, name in enumerate(order):
            vals = [100 * runs[name]["summary"][split][k] for k in METRICS]
            xs = [m + (i - 1.5) * width for m in range(len(METRICS))]
            bars = ax.bar(xs, vals, width, label=name, color=COLOURS[name])
            ax.bar_label(bars, labels=[f"{v:.0f}" for v in vals], fontsize=8, padding=2)
        ax.set_xticks(range(len(METRICS)), [v[1] for v in METRICS.values()], fontsize=9)
        ax.set_ylim(0, 120)
        ax.set_ylabel("Percent of cases")
        note = "synthetic smoke test" if split == "test" else "warning sign only, too few cases for a rate"
        ax.set_title(f"{title}: base against tuned, {split} split (n={n}, {note})", fontsize=11)
        ax.legend(loc="upper center", ncol=4, fontsize=9, frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        path = out / f"before-after-{split}.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        written.append(path.name)

    for split in ("test", "realistic"):
        fig, ax = plt.subplots(figsize=(10, 6))
        names = (*TUNED, REPEAT)
        height = 0.18
        for i, name in enumerate(names):
            ys, xs, lo, hi = [], [], [], []
            for m, (key, label) in enumerate(METRICS.values()):
                c = comp[name][split][key]
                ys.append(m + (i - 1.5) * height)
                xs.append(100 * c["difference"])
                lo.append(100 * (c["difference"] - c["ci_low"]))
                hi.append(100 * (c["ci_high"] - c["difference"]))
            ax.errorbar(xs, ys, xerr=[lo, hi], fmt="o", color=COLOURS[name], capsize=3,
                        label=name + (" (repeat of base, same model)" if name == REPEAT else ""))
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_yticks(range(len(METRICS)), [v[1] for v in METRICS.values()], fontsize=9)
        ax.invert_yaxis()
        ax.set_xlabel("After minus base, percentage points, with paired 95% bootstrap interval")
        n = comp["tuned"][split]["n"]
        ax.set_title(f"{title}: paired differences against base, {split} split (n={n})\n"
                     "An interval that includes 0 is no significant difference", fontsize=10)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=8, frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        path = out / f"paired-deltas-{split}.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        written.append(path.name)

    before = runs[BEFORE]["summary"]["test"]["extract_field_accuracy"]
    after = runs["tuned"]["summary"]["test"]["extract_field_accuracy"]
    fields = list(before)
    deltas = [100 * (after[f] - before[f]) for f in fields]
    fig, ax = plt.subplots(figsize=(9, 0.42 * len(fields) + 1.4))
    bars = ax.barh(fields, deltas, color=["#0072B2" if d >= 0 else "#D55E00" for d in deltas])
    ax.bar_label(bars, labels=[f"{d:+.1f} ({100 * before[f]:.0f} to {100 * after[f]:.0f})"
                               for d, f in zip(deltas, fields)], fontsize=8, padding=3)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.invert_yaxis()
    span = max(abs(d) for d in deltas) or 1
    ax.set_xlim(-span * 1.6, span * 1.6)
    ax.set_xlabel("Tuned minus base field accuracy, percentage points (test split; no interval per field)")
    ax.set_title(f"{title}: extraction field deltas, test split\n"
                 "A schema-invalid answer counts as wrong on every field", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = out / "field-deltas-test.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    written.append(path.name)

    rows = {name: [r for r in runs[name]["rows"] if r["split"] == "test"] for name in (BEFORE, "tuned")}
    gold = sorted({r["gold_code"] for rs in rows.values() for r in rs})
    pred = gold + sorted({(r["code"] or "INVALID") for rs in rows.values() for r in rs} - set(gold))
    for name, rs in rows.items():
        counts = Counter((r["gold_code"], r["code"] or "INVALID") for r in rs)
        grid = [[counts[(g, p)] for p in pred] for g in gold]
        fig, ax = plt.subplots(figsize=(0.42 * len(pred) + 3, 0.36 * len(gold) + 2.2))
        ax.imshow(grid, cmap="Blues")
        for i, row in enumerate(grid):
            for j, v in enumerate(row):
                if v:
                    ax.text(j, i, str(v), ha="center", va="center", fontsize=7,
                            color="white" if v > max(map(max, grid)) / 2 else "black")
        ax.set_xticks(range(len(pred)), pred, rotation=90, fontsize=7)
        ax.set_yticks(range(len(gold)), gold, fontsize=7)
        ax.set_xlabel("Predicted code")
        ax.set_ylabel("Gold code")
        acc = 100 * runs[name]["summary"]["test"]["code_accuracy"]
        ax.set_title(f"{title}: code confusion, {name}, test split ({acc:.1f}% accurate)", fontsize=10)
        fig.tight_layout()
        path = out / f"confusion-{name}-test.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        written.append(path.name)
    return written


def manifest(lab: str, runs: dict, comp: dict, chart_files: list[str]) -> dict:
    base_m = runs[BEFORE]["manifest"]
    track = {}
    for step, handoff in check_lineage(runs).items():
        paths = TRACK_A[step]
        track[step] = {k: handoff.get(k) for k in ("name", "job_id", "model_id", "model_version",
                                                   "base_model_id", "base_model_version", "serving")}
        track[step]["links"] = {k: "../../" + v for k, v in paths.items()}
    return {
        "lab": LABS[lab]["name"], "before": BEFORE, "repeat_of_before": REPEAT, "after": list(TUNED),
        "generated_by": "labs/lab03_common/report.py (no model call; reads saved runs only)",
        "data_sha256": base_m["hashes"], "prompts_and_schemas_sha256": base_m["prompts"],
        "scoring_code_sha256": base_m["scoring_code"], "chat_options": base_m["chat_options"],
        "base_model": {"deployment": base_m["extract_deployment"], "note": base_m["model_note"],
                       "catalog_version": "10 (Managed Compute); training used 11; equivalence UNVERIFIED"},
        "tuned_models": track,
        "hyperparameters": "set in Labs 1 and 2; see tuned_models.*.links.manifest",
        "runs": {name: {k: r["manifest"].get(k) for k in ("status", "date", "extract_deployment", "code_deployment",
                                                         "requests_sha256", "cases_sha256", "price_routes",
                                                         "hosting_usd", "model_note")}
                 for name, r in runs.items()},
        "cost_estimate_usd": {name: {split: {k: r["summary"][split]["cost"].get(k)
                                             for k in ("token_usd", "hosting_usd", "model_usd", "labour_usd",
                                                       "per_accepted_case_usd", "model_usd_per_1000_cases")}
                                     for split in ("test", "realistic")} for name, r in runs.items()},
        "paired_differences": {name: {split: {key: {k: c[split][key][k] for k in
                                                    ("difference", "ci_low", "ci_high", "conclusion")}
                                              for key, _ in METRICS.values()} | {"n": c[split]["n"]}
                                      for split in ("test", "realistic")} for name, c in comp.items()},
        "charts": ["charts/" + f for f in chart_files],
    }


def cost_latency(lab: str, runs: dict) -> str:
    cfg = LABS[lab]
    unit = "case" if lab == "3a" else "break"
    saved = cfg["minutes"]["review"] - cfg["minutes"]["stp_check"]
    lines = [f"# {cfg['name']} cost and latency", "",
             "Generated by `labs/lab03_common/report.py` from the saved runs; no model call. Model cost is tokens "
             "at the dated rate card plus each run's measured busy-time hosting share, so it is a floor for an "
             "always-on deployment. Review minutes and the labour rate are assumptions, not measurements.", "",
             f"| Run | Split | n | Model cost per 1,000 {unit}s (USD) | Cost per accepted {unit} (USD) | "
             "Review minutes per case | Straight-through at 95% precision | Latency p50 / p95 (s) |",
             "|---|---|---:|---:|---:|---:|---|---|"]
    for name in (BEFORE, *TUNED, REPEAT):
        for split in ("test", "realistic"):
            p = runs[name]["summary"][split]
            c = p["cost"]
            stp = "not judged (under 30 cases)" if not p["gate_judged"] else f"{100 * p['stp_rate_at_target']:.0f}%"
            per1k = "unavailable" if c["model_usd_per_1000_cases"] is None else f"{c['model_usd_per_1000_cases']:.2f}"
            acc = "unavailable" if c["per_accepted_case_usd"] is None else f"{c['per_accepted_case_usd']:.2f}"
            lines.append(f"| `{name}` | {split} | {p['n']} | {per1k} | {acc} | {p['review_minutes_per_case']:.1f} | "
                         f"{stp} | {p['latency_p50_seconds']:.1f} / {p['latency_p95_seconds']:.1f} |")
    month = 0.30 * 24 * 30
    lines += ["", "## Break-even volume", "",
              f"A tuned deployment bills USD 0.30 per hour while it exists, about USD {month:.0f} per 30-day month "
              "([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)). "
              f"Moving one {unit} from review ({cfg['minutes']['review']:.0f} minutes) to confirm "
              f"({cfg['minutes']['stp_check']:.0f} minutes) saves {saved:.0f} minutes, USD {saved:.2f} at the assumed "
              f"USD 1.00 per minute. Break-even is about {month / saved:.0f} {unit}s a month moved to straight-through "
              "for each tuned deployment.",
              "",
              "Measured today: 0. The gate misses 95% precision in every run, so no case goes straight through "
              "and the measured saving is zero. Break-even volume is therefore unavailable until the gate meets the "
              "target on a set agreed in advance.", "",
              "## Sources", "",
              "- [Dated rate card](../lab00/prices.json) and [spend ledger](../SPEND.md)",
              "- [Microsoft Learn: deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)",
              "- [Microsoft Learn: Managed Compute (billing formula)](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)",
              "- [Portal check in our test subscription: Managed Compute A100 hourly estimate](../CHECKS.md#portal-checks)", ""]
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--lab", choices=LABS, required=True)
    args = p.parse_args(argv)
    base = wf.ROOT / "evidence" / LABS[args.lab]["name"]
    runs = load_runs(args.lab)
    comp = compares(args.lab, runs)
    check_lineage(runs)
    files = charts(args.lab, runs, comp, base / "charts")
    (base / "manifest.json").write_text(json.dumps(manifest(args.lab, runs, comp, files), indent=2) + "\n",
                                        encoding="utf-8")
    (base / "cost_latency.md").write_text(cost_latency(args.lab, runs), encoding="utf-8")
    print(json.dumps({"charts": files, "manifest": "manifest.json", "cost_latency": "cost_latency.md"}))


if __name__ == "__main__":
    main()
