"""The two charts of each Lab 3 evidence pack, drawn from the lab's gate report (``gates.json``).

Run from the repository root after ``gates_report``:
    python -m labs.lab03_agents.charts --lab 3A
    python -m labs.lab03_agents.charts --lab 3A --run-dir outputs/lab03-runs   # a participant's own runs

- ``hillclimb.png``: each measured rung's development metrics (left), and the paired R1 minus R0 differences with
  their 95% case-clustered bootstrap intervals (right). A rung that was not measured is named, never drawn.
- ``pareto.png``: ticket accuracy against cost per case, one point per measured rung. Cost per accepted case is stated
  below the plot for each rung beside the cases released, correct or not (F1050), and named undefined for a rung
  whose release policy released no correct case.

The gold-input ceiling on ``hillclimb.png`` covers the same cases as the plotted whole-lab rate (F1028).

The shared hill-climb engine (``fsi_ft.hillclimb_reports``) is not used: it expects a ``metrics.primary`` score and
writes its own ``gates.md``, which would replace the T91 gate report. Colours are the first two categorical slots
of the workshop chart palette (validated for colour-vision deficiency); each rung also has its own marker shape.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from labs.lab03_agents.run_dir import participant as participant_dir

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence" / "v2" / "hc5"
SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
RUNGS = {"R0": {"color": "#2a78d6", "marker": "o", "label": "R0 baseline (base specialists)"},
         "R1": {"color": "#eb6834", "marker": "D", "label": "R1 Agent Optimizer candidate"}}
METRICS = [("ticket_accuracy", "Ticket accuracy"), ("correct_straight_through_rate", "Correct straight-through"),
           ("escaped_error_rate", "Escaped errors (lower is better)"), ("flag_recall", "Escalation-flag recall")]


def _accuracy(rung: dict) -> float:
    """Ticket accuracy against the scored gold, weighted by each family's cases."""
    fams = rung["ticket_accuracy"]
    weights = {f: rung["by_family"][f]["cases"] for f in fams}
    return sum(fams[f]["scored_gold"] * weights[f] for f in fams) / sum(weights.values())


def _accuracy_label(report: dict) -> str:
    bases = {v["scored_gold_basis"] for r in report["rungs"].values() for v in r["ticket_accuracy"].values()}
    if any(b.startswith("fallback B") for b in bases):
        return "Ticket accuracy (code-independent fields)"
    if any(b != "business gold" for b in bases):
        return "Ticket accuracy (scored gold)"
    return "Ticket accuracy"


def _ceiling(report: dict) -> tuple[int, int] | None:
    """Gold straight-through cases and the plotted population: every family's development cases (F1028).

    A family the gold never sends straight through (3D submissions) adds its cases to the denominator only, so the
    ceiling compares with the whole-lab correct straight-through rate beside it. None when a family is not counted.
    """
    lab = report["lab"]
    families = next(iter(report["rungs"].values()))["by_family"]
    cases = sum(v["cases"] for v in families.values())
    own = EVIDENCE / lab / "gold-stp-ceiling.json"
    if own.exists():
        split = json.loads(own.read_text(encoding="utf-8"))["splits"]["development"]
        if split["cases"] != cases:
            raise ValueError(f"{lab} ceiling counts {split['cases']} cases, the gate report {cases}")
        return split["gold_straight_through"], cases
    shared = json.loads((EVIDENCE / "gold-stp-ceiling.json").read_text(encoding="utf-8"))
    hits = 0
    for family, v in families.items():
        split = shared["splits"].get(f"{lab} {family} development")
        if split is None:
            if f"{lab} {family}" not in shared.get("by_design", {}):
                return None
            continue
        if split["cases"] != v["cases"]:
            raise ValueError(f"{lab} {family} ceiling counts {split['cases']} cases, the gate report {v['cases']}")
        hits += split["gold_straight_through"]
    return hits, cases


def released_cases(name: str, rung: dict, folder: Path) -> int:
    """Distinct cases with at least one released ticket, correct or not (F1050): the gate report's
    ``released_cases``, else counted from the rung receipt beside it. Accepted cases (released and correct) are
    only the cost denominator."""
    if rung.get("released_cases") is not None:
        return rung["released_cases"]
    receipt = json.loads((folder / f"{name}-development.json").read_text(encoding="utf-8"))
    return len({t["case_id"] for t in receipt["tickets"] if t["released"]})


def _release_note(report: dict, folder: Path | None = None) -> str:
    """One line per rung: what the cross-fitted release policy (target precision 0.95) let through."""
    folder = folder or EVIDENCE / report["lab"]
    lines = []
    for name, rung in report["rungs"].items():
        released, accepted = released_cases(name, rung, folder), rung.get("accepted_cases") or 0
        if not released:
            lines.append(f"{name}: released no case under the target-0.95 policy, so cost per accepted case is "
                         "undefined.")
        elif accepted and rung.get("cost_per_accepted_case_usd") is not None:
            lines.append(f"{name}: released {released} of {rung['cases']} cases at target precision 0.95; {accepted} "
                         f"accepted (released and correct), USD {rung['cost_per_accepted_case_usd']:.3f} each.")
        else:
            lines.append(f"{name}: released {released} of {rung['cases']} cases at target precision 0.95; none "
                         "accepted (released and correct), so cost per accepted case is undefined.")
    return "\n".join(lines)


def _style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _differences(report: dict) -> list[tuple[str, dict]]:
    r1 = report.get("R1")
    if not isinstance(r1, dict) or r1.get("status") != "measured":
        return []
    g2 = r1["gates"]["G2"]["details"]["interval"]
    return [("Correct straight-through", g2), ("Ticket accuracy", r1["ticket_accuracy_interval"]),
            ("Escaped errors", r1["escaped_error_interval"])]


def _r1_note(report: dict) -> str:
    r1 = report.get("R1")
    if isinstance(r1, dict):
        return "R1: " + (r1.get("status") or "pending") + ("; " + r1["reason"] if r1.get("reason") else "")
    return "R1: " + str(r1)


def hillclimb(report: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lab, rungs = report["lab"], report["rungs"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6), dpi=150, gridspec_kw={"width_ratios": [1.25, 1]})
    fig.patch.set_facecolor(SURFACE)
    labels = [_accuracy_label(report) if key == "ticket_accuracy" else text for key, text in METRICS]
    ys = list(range(len(METRICS)))[::-1]
    offsets = {name: (0.12 if i == 0 else -0.12) if len(rungs) > 1 else 0 for i, name in enumerate(rungs)}
    for name, rung in rungs.items():
        spec = RUNGS[name]
        values = [_accuracy(rung) if key == "ticket_accuracy" else rung[key] for key, _ in METRICS]
        for y, v in zip(ys, values):
            left.scatter(v, y + offsets[name], s=64, marker=spec["marker"], color=spec["color"], edgecolor=SURFACE,
                         linewidth=2, zorder=3, label=spec["label"] if y == ys[0] else None)
            left.annotate(f"{100 * v:.1f}%", (v, y + offsets[name]), xytext=(7, 0), textcoords="offset points",
                          va="center", fontsize=8, color=MUTED)
    ceiling = _ceiling(report)
    if ceiling is not None:
        # Its own sub-row under the rung dots, so it never collides with their value labels.
        hits, cases = ceiling
        y = ys[1] - 0.36
        left.scatter(hits / cases, y, s=70, marker="|", color=MUTED, linewidth=2, zorder=3)
        left.annotate(f"gold-input ceiling {100 * hits / cases:.1f}% ({hits} of {cases} cases)", (hits / cases, y),
                      xytext=(7, 0), textcoords="offset points", va="center", fontsize=7.5, color=MUTED)
    _style(left)
    left.set_xlim(-0.02, 1.12)
    left.set_yticks(ys, labels, color=INK)
    left.set_ylim(-0.7, len(METRICS) - 0.3)
    left.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    left.set_title("Development metrics per rung", loc="left", fontsize=10.5, color=INK)
    left.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=8.5,
                labelcolor=INK)
    diffs = _differences(report)
    _style(right)
    right.set_title("R1 minus R0, paired 95% intervals", loc="left", fontsize=10.5, color=INK)
    if diffs:
        ys2 = list(range(len(diffs)))[::-1]
        for y, (name, iv) in zip(ys2, diffs):
            d, lo, hi = (0.0 if abs(v) < 5e-5 else v for v in (iv["difference"], iv["ci_low"], iv["ci_high"]))
            right.plot([lo, hi], [y, y], color=RUNGS["R1"]["color"], linewidth=2, solid_capstyle="round")
            right.scatter(d, y, s=64, marker=RUNGS["R1"]["marker"], color=RUNGS["R1"]["color"], edgecolor=SURFACE,
                          linewidth=2, zorder=3)
            verdict = "interval excludes zero" if lo > 0 or hi < 0 else "no significant difference"
            right.annotate(f"{100 * d:+.1f} pts [{100 * lo:+.1f}, {100 * hi:+.1f}]\n{verdict}", (hi, y),
                           xytext=(8, 0), textcoords="offset points", va="center", fontsize=7.5, color=MUTED)
        right.axvline(0, color=MUTED, linewidth=1)
        span = max(0.05, *(max(abs(iv["ci_low"]), abs(iv["ci_high"])) for _, iv in diffs)) * 1.15
        right.set_xlim(-span, span * 2.6)
        right.set_yticks(ys2, [name for name, _ in diffs], color=INK)
        right.set_ylim(-0.7, len(diffs) - 0.3)
        right.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=4))  # wide tick labels; keep them apart
        right.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{100 * v:+.0f} pts"))
    else:
        right.set_xticks([])
        right.set_yticks([])
        right.spines["bottom"].set_visible(False)
        right.text(0.02, 0.5, "No paired comparison:\n" + _r1_note(report), transform=right.transAxes,
                   fontsize=9, color=MUTED, va="center", wrap=True)
    fig.suptitle(f"Lab {lab}: hill-climb on the development split (3 rollouts per case, rules-derived gold)",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.text(0.01, 0.01, "R2 (tuned adapters): " + str(report.get("R2")), fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def pareto(report: dict, path: Path, folder: Path | None = None) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    _style(ax)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    points = []
    for name, rung in report["rungs"].items():
        spec = RUNGS[name]
        x, y = rung["cost_per_case_usd"], _accuracy(rung)
        points.append((x, y))
        ax.scatter(x, y, s=80, marker=spec["marker"], color=spec["color"], edgecolor=SURFACE, linewidth=2, zorder=3,
                   label=spec["label"])
        # R0's label below its point and R1's above, so close rungs never print over each other's markers.
        ax.annotate(f"{name}: {100 * y:.1f}% at USD {x:.3f}", (x, y), xytext=(9, -13 if name == "R0" else 5),
                    textcoords="offset points", fontsize=8, color=MUTED)
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    ax.set_xlim(0, max(xs) * 1.6)
    ax.set_ylim(max(0, min(ys) - 0.15), min(1.02, max(ys) + 0.15))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:.3f}"))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("Cost per case (USD, token list prices)", fontsize=9, color=MUTED)
    ax.set_ylabel(_accuracy_label(report), fontsize=9, color=MUTED)
    ax.set_title(f"Lab {report['lab']}: quality against cost per case", loc="left", fontsize=10.5, color=INK)
    ax.legend(loc="lower right", frameon=False, fontsize=8, labelcolor=INK)
    note = _release_note(report, folder)
    fig.text(0.01, 0.01, note, fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04 * (note.count("\n") + 1), 1, 1))
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def render(lab: str, run_dir: Path | None = None) -> dict:
    """Draw both charts from ``<run_dir>/<lab>/gates.json`` into that folder. The default run folder is the
    published evidence; a participant's run folder keeps new runs apart from it (F1047). The gold-input ceiling
    always comes from the published evidence, a fixed fact of the development split."""
    folder = (run_dir or EVIDENCE) / lab
    report = json.loads((folder / "gates.json").read_text(encoding="utf-8"))
    if report["lab"] != lab:
        raise ValueError("gates.json belongs to another lab")
    hillclimb(report, folder / "hillclimb.png")
    pareto(report, folder / "pareto.png", folder)
    return {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in ("hillclimb.png", "pareto.png")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lab", choices=["3A", "3B", "3C", "3D"], required=True)
    parser.add_argument("--run-dir", type=Path, default=None,
                        help="folder holding <lab>/gates.json and the rung receipts (default: the published evidence)")
    args = parser.parse_args(argv)
    # An explicit folder is never the published evidence or inside it (F1047); leaving it out regenerates the workshop's.
    folder = participant_dir(args.run_dir, EVIDENCE) if args.run_dir is not None else None
    print(json.dumps(render(args.lab, folder), indent=1))


if __name__ == "__main__":
    main()
