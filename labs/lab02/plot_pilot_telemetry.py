"""Plot saved RFT reward telemetry, without implying held-out model quality."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render(folder: Path) -> dict:
    source = folder / "terminal-artifacts.json"
    receipt = json.loads(source.read_text(encoding="utf-8"))
    result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
    job = result["response"]
    series = {"train_mean_reward": [], "full_valid_mean_reward": []}
    used_files = []
    for item in receipt.get("files", []):
        if item.get("file_id") not in (job.get("result_files") or []):
            raise ValueError("Telemetry file is not a result of the recorded job")
        used_files.append(item["file_id"])
        for row in item.get("data", []):
            step = float(row["step"])
            if not math.isfinite(step) or not step.is_integer():
                raise ValueError("Telemetry step must be a finite integer")
            for field in series:
                raw = row.get(field)
                if raw in (None, ""):
                    continue
                value = float(raw)
                if not math.isfinite(value) or not 0 <= value <= 1:
                    raise ValueError("Exact-code reward must be finite and between zero and one")
                series[field].append((int(step), value))
    if not series["train_mean_reward"]:
        raise ValueError("No measured reward telemetry was archived")
    for field, pairs in series.items():
        if len({step for step, _ in pairs}) != len(pairs):
            raise ValueError(f"Duplicate steps in {field}; reconcile the archive before plotting")
        pairs.sort()

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
    fig.patch.set_facecolor("#f8fafc")
    ax.set_facecolor("#ffffff")
    fig.subplots_adjust(left=0.09, right=0.965, bottom=0.28, top=0.78)
    train = series["train_mean_reward"]
    ax.plot(*zip(*train), color="#1d4ed8", marker="o", markersize=6, linewidth=2,
            label=f"Training mean reward ({len(train)} steps)")
    validation = series["full_valid_mean_reward"]
    if validation:
        ax.scatter(*zip(*validation), color="#9a3412", marker="D", s=68, zorder=4,
                   label=f"Validation mean reward ({len(validation)} observations)")
        for step, value in validation:
            ax.annotate(f"{value:.2f}", (step, value), xytext=(8, 10),
                        textcoords="offset points", color="#9a3412", fontsize=11)
    ax.set_xlim(min(s for s, _ in train) - 0.5, max(s for s, _ in train) + 0.5)
    ax.set_ylim(0, 1.08)
    ax.set_xticks([step for step, _ in train])
    ax.set_xlabel("Reported training step", labelpad=10)
    ax.set_ylabel("Mean exact-code reward", labelpad=10)
    ax.grid(axis="y", color="#e2e8f0", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=1)
    fig.text(0.09, 0.92, "Cancelled RFT pilot: service reward telemetry",
             fontsize=21, weight="bold", color="#0f172a")
    fig.text(0.09, 0.866, "Supporting observations only. No trained model was reported.",
             fontsize=13, color="#475569")
    steps = ", ".join(str(step) for step, _ in validation) or "none"
    fig.text(0.09, 0.115,
             f"Validation is reported only at steps {steps}. Missing values are not interpolated.\n"
             "No adapter, frozen-test comparison or paired confidence interval is available.",
             fontsize=11, color="#334155", linespacing=1.6)
    fig.text(0.09, 0.035, "Source: terminal-artifacts.json, archived service result file. Training ended by safety cancellation.",
             fontsize=9, color="#64748b")
    destination = folder / "training-telemetry.png"
    fig.savefig(destination, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    summary = {"kind": "supporting_training_telemetry", "job_id": job["id"],
        "source": source.name, "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "result_files": used_files, "chart": destination.name, "series": series,
        "missing_validation_policy": "omit; never interpolate or replace by zero",
        "quality_comparison": "unavailable", "paired_ci95": None,
        "qualification": "Service training telemetry is not evidence of held-out improvement."}
    (folder / "training-telemetry.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(render(args.folder)))


if __name__ == "__main__":
    main()
