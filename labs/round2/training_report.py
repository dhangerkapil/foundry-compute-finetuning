"""Render saved pilot training telemetry without cloud or dataset reads.

Choose a-extract (default) or b-code. Each pack has three fixed pilot inputs.
Admission and status receipts must identify the exact saved result CSVs.
Every input and output is hashed, and published
artifacts are immutable. This is supporting training telemetry, not quality
or gain evidence. Missing validation measurements remain unavailable.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re

from labs.lab00.run_cloud import enabled

ROOT = Path(__file__).resolve().parents[2]
PACKS = {"a-extract": "A", "b-code": "B"}
CANDIDATES = tuple(f"a-extract-e{epoch}-lr03" for epoch in (1, 2, 3))
METRICS = ("epoch", "train_loss", "eval_loss", "learning_rate", "grad_norm",
           "avg_train_loss", "train_runtime")
LABEL = "Supporting training telemetry, not quality or gain evidence."


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _number(value, field):
    if value is None or not value.strip():
        return None
    try:
        number = float(value)
    except ValueError as error:
        raise ValueError("Invalid CSV number in " + field) from error
    require(math.isfinite(number) and number >= 0, "Nonfinite or negative CSV value in " + field)
    return number


def _rows(content, relative):
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""))
    columns = reader.fieldnames
    require(columns and len(set(columns)) == len(columns) and {"step", "train_loss"} <= set(columns),
            "Training CSV requires unique columns including step and train_loss")
    rows, previous_step = [], -1
    for line, row in enumerate(reader, start=2):
        require(None not in row and all(value is not None for value in row.values()),
                "Training CSV row has a different number of fields")
        step = _number(row["step"], "step")
        require(step is not None and step.is_integer() and step >= previous_step,
                "Training CSV steps must be nonnegative integers in order")
        previous_step = int(step)
        rows.append({"step": int(step), **{key: _number(row.get(key), key) for key in METRICS},
                     "source": {"path": relative, "row": line}})
    require(rows, "Training CSV contains no observations")
    return columns, rows


def _unchanged(root, hashes, implementation):
    for relative, expected in hashes.items():
        require(digest((root / relative).read_bytes()) == expected, "Training source changed during reporting")
    require(digest(Path(__file__).read_bytes()) == implementation, "Training renderer changed during reporting")


def build(*, root=ROOT, pack="a-extract"):
    require(pack in PACKS, "Training telemetry pack must be a-extract or b-code")
    root = Path(root).resolve()
    inputs, runs = {}, []
    implementation = digest(Path(__file__).read_bytes())
    def read(relative):
        path = (root / relative).resolve()
        require(path.is_relative_to(root / "evidence/round2/training"), "Training source escapes its evidence folder")
        content = path.read_bytes()
        inputs[relative] = digest(content)
        return content
    for epoch in (1, 2, 3):
        candidate = f"{pack}-e{epoch}-lr03"
        prefix = "evidence/round2/training/" + candidate
        admission_path = prefix + "/submit.json"
        admission = json.loads(read(admission_path))
        status_path = prefix + "/status.json"
        status = json.loads(read(status_path))
        hp = status.get("hyperparameters", {})
        require(status.get("status") == "succeeded" and type(hp.get("n_epochs")) is int and hp["n_epochs"] == epoch
                and type(hp.get("learning_rate_multiplier")) in (int, float) and hp["learning_rate_multiplier"] == .3,
                "Every pilot must be completed with its declared epoch and learning rate")
        require(isinstance(status.get("id"), str) and status["id"].startswith("ftjob-")
                and isinstance(status.get("fine_tuned_model"), str) and status["fine_tuned_model"],
                "Completed training receipt must identify its job and trained model")
        artifact_prefix = "gpt-oss-20b-11.ft-" + status["id"].removeprefix("ftjob-")
        require(admission.get("candidate_id") == candidate and admission.get("pack") == pack
                and admission.get("hyperparameters") == {"n_epochs": epoch, "learning_rate_multiplier": .3}
                and admission.get("response", {}).get("id") == status["id"]
                and admission["response"].get("model") == status.get("model") == "gpt-oss-20b-11"
                and (status["fine_tuned_model"] == artifact_prefix or status["fine_tuned_model"].startswith(artifact_prefix + "-"))
                and all(status.get(key) == admission.get(key) and isinstance(status.get(key), str) and status[key]
                        for key in ("training_file", "validation_file")),
                "Pilot admission, job, data-file or model lineage differs from its declared candidate")
        result_ids = status.get("result_files")
        require(isinstance(result_ids, list) and result_ids and all(
                isinstance(value, str) and re.fullmatch(r"file-[A-Za-z0-9_-]+", value) for value in result_ids)
                and len(set(result_ids)) == len(result_ids), "Training receipt needs unique exact result file IDs")
        files, points = [], {}
        for result_id in sorted(result_ids):
            relative = prefix + "/results/" + result_id + ".csv"
            columns, observations = _rows(read(relative), relative)
            files.append({"path": relative, "columns": columns, "rows": len(observations)})
            for observed in observations:
                point = points.setdefault(observed["step"], {"step": observed["step"],
                    **{key: None for key in METRICS}, "sources": []})
                for key in METRICS:
                    value = observed[key]
                    if value is not None:
                        require(point[key] is None or point[key] == value,
                                "Conflicting training measurements at the same step")
                        point[key] = value
                point["sources"].append(observed["source"])
        points = [points[step] for step in sorted(points)]
        train = [point for point in points if point["train_loss"] is not None]
        validation = [point for point in points if point["eval_loss"] is not None]
        require(train, "A completed pilot has no recorded train_loss measurements")
        def last(metric):
            return next((point[metric] for point in reversed(points) if point[metric] is not None), None)
        runs.append({"candidate": candidate, "status": "succeeded", "job_id": status["id"],
            "base_model": status.get("model"), "fine_tuned_model": status["fine_tuned_model"],
            "hyperparameters": {key: hp[key] for key in ("n_epochs", "learning_rate_multiplier", "batch_size") if key in hp},
            "admission_source": admission_path, "status_source": status_path, "result_files": files, "points": points,
            "summary": {"last_step": points[-1]["step"], "train_observations": len(train),
                "validation_observations": len(validation), "last_train_loss": train[-1]["train_loss"],
                "last_validation_loss": validation[-1]["eval_loss"] if validation else None,
                "last_validation_step": validation[-1]["step"] if validation else None,
                "validation_status": "recorded" if validation else "unavailable; no eval_loss measurements saved",
                "average_train_loss": last("avg_train_loss"), "reported_train_runtime_seconds": last("train_runtime")}})
    result = {"schema_version": 1, "task": "T78", "pack": pack, "track": PACKS[pack], "evidence_label": LABEL,
        "scope": "Saved training-service telemetry only; no dataset reads, candidate selection or quality conclusions",
        "source_files_sha256": dict(sorted(inputs.items())), "implementation_sha256": implementation,
        "input_sha256": digest(encoded(dict(sorted(inputs.items())))), "runs": runs}
    _unchanged(root, inputs, implementation)
    result["report_sha256"] = digest(encoded(result))
    return result


def _display(value):
    return "unavailable" if value is None else f"{value:.6g}"


def markdown(result):
    track, pack = result["track"], result["pack"]
    lines = [f"# {track}-pilot training telemetry", "", f"Pack: `{pack}`.", "", "**" + LABEL + "**", "",
        "These are loss measurements reported by the training service. They are not task accuracy, extraction quality or held-out results. Missing validation measurements remain unavailable. No candidate is selected here.", "",
        "| Candidate | Epochs | Last step | Train observations | Last train loss | Validation observations | Last validation loss (step) | Reported training seconds |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for run in result["runs"]:
        summary = run["summary"]
        validation = _display(summary["last_validation_loss"])
        if summary["last_validation_step"] is not None:
            validation += f" ({summary['last_validation_step']})"
        lines.append(f"| {run['candidate']} | {run['hyperparameters']['n_epochs']} | {summary['last_step']} | "
            f"{summary['train_observations']} | {_display(summary['last_train_loss'])} | "
            f"{summary['validation_observations']} | {validation} | {_display(summary['reported_train_runtime_seconds'])} |")
    lines.extend(["", f"![Recorded training loss and validation loss for all three {track} pilots](charts/training-loss.png)", "",
        "Training curves show recorded optimizer steps. Validation markers show only saved eval_loss observations; absent evaluations are not interpolated. Each pilot is a separate training run.", "",
        "Exact observations and job/model identifiers are in [training.json](training.json). Input and artifact SHA-256 hashes are in [manifest.json](manifest.json).", "", "## Sources", ""])
    for run in result["runs"]:
        for relative in [run["admission_source"], run["status_source"], *[value["path"] for value in run["result_files"]]]:
            link = "../../" + relative.removeprefix("evidence/round2/")
            lines.append(f"- [{run['candidate']}: {relative.rsplit('/', 1)[-1]}]({link}).")
    return "\n".join(lines) + "\n"


def _chart(result):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for run, color, marker in zip(result["runs"], ("#1565c0", "#b76d12", "#247447"), ("o", "s", "^"), strict=True):
        label = f"{run['hyperparameters']['n_epochs']} epoch(s)"
        train = [point for point in run["points"] if point["train_loss"] is not None]
        validation = [point for point in run["points"] if point["eval_loss"] is not None]
        axes[0].plot([point["step"] for point in train], [point["train_loss"] for point in train],
                     color=color, linewidth=1.7, label=label)
        axes[1].plot([point["step"] for point in validation], [point["eval_loss"] for point in validation],
                     color=color, marker=marker, linestyle="none", markersize=6,
                     label=label + ("; unavailable" if not validation else ""))
    for axis, title in zip(axes, ("Recorded training loss", "Recorded validation loss"), strict=True):
        axis.set(title=title, xlabel="Optimizer step", ylabel="Loss")
        axis.set_ylim(bottom=0)
        axis.grid(alpha=.2)
        axis.legend(frameon=False)
    if not any(run["summary"]["validation_observations"] for run in result["runs"]):
        axes[1].text(.5, .5, "No validation loss measurements saved", ha="center", transform=axes[1].transAxes)
    fig.suptitle(result["pack"] + ": " + LABEL, fontsize=12)
    fig.tight_layout()
    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=150, metadata={"Software": "FSI saved training telemetry"})
    plt.close(fig)
    return output.getvalue()


def render(*, root=ROOT, pack="a-extract"):
    root = Path(root).resolve()
    result = build(root=root, pack=pack)
    text = markdown(result)
    import mistune
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        f"<meta name='viewport' content='width=device-width, initial-scale=1'><title>{result['track']}-pilot training telemetry ({pack})</title>"
        "<style>body{font:16px system-ui;max-width:1250px;margin:2rem auto;padding:1rem;line-height:1.5}"
        "table{border-collapse:collapse;display:block;overflow-x:auto}td,th{border:1px solid #aaa;padding:.5rem}"
        "th{background:#eef2f8}img{max-width:100%;height:auto}</style></head><body>" +
        mistune.create_markdown(escape=True, plugins=["table"])(text) + "</body></html>")
    artifacts = {"training.json": encoded(result), "training.md": text.encode("utf-8"),
                 "training.html": page.encode("utf-8"), "charts/training-loss.png": _chart(result)}
    manifest = {"schema_version": 1, "task": "T78", "pack": pack, "track": result["track"], "evidence_label": LABEL,
        "report_sha256": result["report_sha256"], "input_sha256": result["input_sha256"],
        "implementation_sha256": result["implementation_sha256"],
        "source_files_sha256": result["source_files_sha256"],
        "artifacts_sha256": {name: digest(content) for name, content in artifacts.items()}}
    artifacts["manifest.json"] = encoded(manifest)
    _unchanged(root, result["source_files_sha256"], result["implementation_sha256"])
    folder = root / "evidence/round2/training-telemetry" / (result["track"].lower() + "-pilots-" + result["report_sha256"][:16])
    # Preflight the whole existing artifact set before writing any missing file.
    for name, content in artifacts.items():
        path = folder / name
        require(not path.exists() or path.read_bytes() == content, "Refusing to overwrite different training telemetry")
    for name, content in artifacts.items():
        path = folder / name
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as handle:
                handle.write(content)
    return {"output": folder.relative_to(root).as_posix(), "pack": pack, "report_sha256": result["report_sha256"],
            "manifest_sha256": digest(artifacts["manifest.json"]), "evidence_label": LABEL}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "render"))
    parser.add_argument("--pack", choices=tuple(PACKS), default="a-extract")
    args = parser.parse_args(argv)
    enabled()
    print(json.dumps((render if args.action == "render" else build)(pack=args.pack), indent=2), flush=True)


if __name__ == "__main__":
    main()
