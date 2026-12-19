"""Summarize saved MAI RFT telemetry and costs without making live requests.

Validation rewards are aggregate training telemetry, not deployed pass@1.
Observed event durations remain estimates unless the service reports an explicit
billed duration with units. No missing point or billing value is filled with zero.
"""
from __future__ import annotations

import argparse
import csv
from datetime import UTC, datetime
import hashlib
import io
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FOLDER = ROOT / "evidence/lab04/t75"
TERMINAL = {"succeeded", "failed", "cancelled"}
REWARD_FIELDS = {
    "training": ("train_mean_reward", "train_reward_mean"),
    "validation": ("full_valid_mean_reward", "valid_reward_mean", "valid_mean_reward", "validation_reward_mean"),
}
BILLED_SECONDS = ("billed_duration_seconds", "billable_duration_seconds", "billed_training_seconds")
BILLED_HOURS = ("billed_job_hours", "billed_training_hours", "billable_training_hours")
COST_SOURCE = "https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class SnapshotReader:
    """Parse and hash the same bytes even while the scheduled guard refreshes files."""
    def __init__(self):
        self.contents = {}

    def read(self, path):
        path = Path(path)
        if path not in self.contents:
            self.contents[path] = path.read_bytes()
        return self.contents[path]

    def load(self, path):
        return json.loads(self.read(path).decode("utf-8"))

    def sha(self, path):
        return hashlib.sha256(self.read(path)).hexdigest()

    def preserve(self, folder, names):
        sources = []
        for name in names:
            content = self.read(folder / name)
            digest = hashlib.sha256(content).hexdigest()
            snapshot = "summary-inputs/" + digest + "-" + Path(name).name
            target = folder / snapshot
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                if target.read_bytes() != content:
                    raise ValueError("A retained summary input changed")
            else:
                target.write_bytes(content)
            sources.append({"file": name, "snapshot_file": snapshot, "sha256": digest})
        return sources


def finite(value, name, *, minimum=0):
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite number")
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a finite number") from None
    if not math.isfinite(result) or result < minimum:
        raise ValueError(f"{name} must be finite and at least {minimum}")
    return result


def timestamp(value):
    if value is None:
        return None
    if isinstance(value, str) and not value.replace(".", "", 1).isdigit():
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError("Event timestamp must include a timezone")
        return finite(parsed.timestamp(), "timestamp", minimum=1)
    return finite(value, "timestamp", minimum=1)


def event_rows(value):
    """Accept the harness's fully paged list or a complete saved API page."""
    while isinstance(value, dict) and "response" in value:
        value = value["response"]
    if isinstance(value, dict):
        if value.get("has_more") or value.get("nextLink") or value.get("next_page"):
            raise ValueError("Incomplete event pages cannot establish first/final validation")
        value = value.get("data")
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError("Expected a complete list of service events")
    return value


def reward_points(events, result_rows):
    """Merge agreeing CSV/events observations, preserving each exact source."""
    points = {name: {} for name in REWARD_FIELDS}
    records = [(event.get("data"), f"event:{event.get('id', index)}", event.get("created_at"))
               for index, event in enumerate(events)]
    records += [(row, source, row.get("timestamp")) for source, row in result_rows]
    for row, source, observed_at in records:
        if not isinstance(row, dict):
            continue
        bags = [("", row)]
        if isinstance(row.get("scores"), dict):
            bags.append(("scores.", row["scores"]))
        present = [(name, prefix + field, bag.get(field))
                   for prefix, bag in bags for name, aliases in REWARD_FIELDS.items()
                   for field in aliases if bag.get(field) not in (None, "")]
        if not present:
            continue
        outer_step = row.get("step")
        nested_step = row.get("scores", {}).get("step") if isinstance(row.get("scores"), dict) else None
        if outer_step is not None and nested_step is not None and finite(outer_step, "reward step") != finite(nested_step, "nested reward step"):
            raise ValueError("Conflicting outer and nested reward steps")
        step = finite(outer_step if outer_step is not None else nested_step, "reward step")
        if not step.is_integer():
            raise ValueError("Reward step must be an integer")
        for name, field, raw in present:
            reward = finite(raw, field)
            if reward > 1:
                raise ValueError("Lab 4 grader rewards must be between zero and one")
            observation = {"source": source, "field": field, "value": reward,
                           "timestamp": observed_at}
            old = points[name].get(int(step))
            if old is None:
                points[name][int(step)] = {"step": int(step), "reward": reward, "observations": [observation]}
            else:
                # Event text can be rounded relative to CSV. Larger differences
                # require reconciliation instead of silently selecting a source.
                if not math.isclose(old["reward"], reward, rel_tol=0, abs_tol=1e-6):
                    raise ValueError(f"Conflicting {name} rewards at step {int(step)}")
                old["observations"].append(observation)
                if source.startswith("csv:"):
                    old["reward"] = reward
    return {name: [values[step] for step in sorted(values)] for name, values in points.items()}


def event_kind(event):
    """Recognize explicit phase labels only, never infer phases from reward rows."""
    message = " ".join(str(event.get("message", "")).strip().lower().split()).rstrip(".")
    phases = {
        "training_start": {"training started"},
        "finetuning_start_proxy": {"finetuning started", "fine-tuning started", "fine tuning started"},
        "training_end": {"finetuning completed", "fine-tuning completed", "fine tuning completed", "training completed",
                         "finetuning finished", "fine-tuning finished", "training finished"},
        "model_creation": {"model creation started", "creating fine-tuned model", "fine-tuned model creation started"},
        "pause": {"training paused", "fine-tuning paused", "finetuning paused", "job paused"},
        "resume": {"training resumed", "fine-tuning resumed", "finetuning resumed", "job resumed"},
        "running_proxy": {"job started", "job is running", "job entered running state"},
    }
    for kind, labels in phases.items():
        if message in labels:
            return kind
    data = event.get("data") or {}
    if isinstance(data, dict) and data.get("status") == "running" and event.get("type") != "metrics":
        return "running_proxy"
    return None


def timeline(job, events):
    observations = []
    for event in events:
        kind = event_kind(event)
        if kind:
            at = timestamp(event.get("created_at"))
            if at is not None:
                observations.append({"kind": kind, "at": at, "event_id": event.get("id"),
                                     "message": event.get("message")})
    # Retries or overlapping pages can repeat events. Retain distinct observations.
    observations = list({(x["kind"], x["at"], x["event_id"]): x for x in observations}.values())
    observations.sort(key=lambda x: (x["at"], x["kind"]))
    starts = [x for x in observations if x["kind"] == "training_start"]
    if not starts:
        starts = [x for x in observations if x["kind"] == "finetuning_start_proxy"]
    if not starts:
        starts = [x for x in observations if x["kind"] == "running_proxy"]
    start = starts[0] if starts else None
    finish = timestamp(job.get("finished_at"))
    created = timestamp(job.get("created_at"))
    if finish is not None and created is not None and finish < created:
        raise ValueError("Job finish precedes creation")
    end = None
    if start:
        ends = [x for x in observations if x["kind"] in {"training_end", "model_creation"} and x["at"] >= start["at"]]
        if ends:
            end = ends[0]
        elif job.get("status") in TERMINAL and finish is not None:
            end = {"kind": "terminal_finish_proxy", "at": finish, "event_id": None,
                   "message": "Job finished_at; may include nontraining work"}
        if end and end["at"] < start["at"]:
            raise ValueError("Training interval ends before it starts")
    pairs, unmatched = [], []
    pending = None
    if start and end:
        for item in observations:
            if not start["at"] <= item["at"] <= end["at"] or item["kind"] not in {"pause", "resume"}:
                continue
            if item["kind"] == "pause":
                if pending:
                    unmatched.append({**item, "reason": "Repeated pause without an intervening resume"})
                else:
                    pending = item
            elif pending:
                pairs.append({"paused_at": pending["at"], "resumed_at": item["at"],
                              "seconds": item["at"] - pending["at"],
                              "pause_event_id": pending["event_id"], "resume_event_id": item["event_id"]})
                pending = None
            else:
                unmatched.append({**item, "reason": "Resume without an observed pause"})
        if pending:
            unmatched.append({**pending, "reason": "Pause without an observed resume; no time subtracted"})
    duration = end["at"] - start["at"] if start and end else None
    paused = sum(pair["seconds"] for pair in pairs)
    return {"start": start, "end": end, "observations": observations, "paired_pauses": pairs,
            "unpaired_pause_events": unmatched, "known_paired_pause_seconds": paused,
            "training_timeline_proxy_seconds": duration - paused if duration is not None else None,
            "creation_to_finish_seconds": finish - created if created is not None and finish is not None else None,
            "interpretation": "Prefer the explicit Training started event over broader Finetuning/Job started phases. Observed interval, less only explicit pause/resume pairs; not a billed-duration measurement."}


def service_billing(job, events=()):
    """Use explicit unit-bearing billing fields or the service's billed-hours event."""
    fields, messages = [], []
    for container_name, container in (("job", job), ("job.usage", job.get("usage") or {}),
                                      ("job.billing", job.get("billing") or {})):
        if not isinstance(container, dict):
            continue
        for field in (*BILLED_SECONDS, *BILLED_HOURS):
            if container.get(field) is not None:
                value = finite(container[field], field)
                fields.append({"field": container_name + "." + field, "raw": value,
                               "seconds": value * 3600 if field in BILLED_HOURS else value})
    for index, event in enumerate(events):
        message = event.get("message")
        if not isinstance(message, str):
            continue
        # This precise service label supplies both billing semantics and units.
        # Elapsed-time, training-time and estimated-hours messages are not usage.
        match = re.fullmatch(r"Training hours billed:\s*(.*?)\s*", message.strip(), flags=re.IGNORECASE)
        if match is None:
            continue
        raw = match.group(1)
        hours = finite(raw, "Training hours billed event")
        messages.append({"source": f"event:{event.get('id', index)}", "event_id": event.get("id"),
                         "field": "message", "message": message, "created_at": event.get("created_at"),
                         "raw": raw, "unit": "hours", "hours": hours, "seconds": hours * 3600})
    candidates = fields + messages
    seconds = candidates[0]["seconds"] if candidates else None
    if any(not math.isclose(row["seconds"], seconds, rel_tol=0, abs_tol=0.01) for row in candidates):
        raise ValueError("Conflicting service-reported billable durations require reconciliation")
    return {"billed_duration_seconds": seconds, "billed_job_hours": seconds / 3600 if seconds is not None else None,
            "fields_used": fields, "events_used": messages, "invoice_verified": False,
            "status": "service_reported_duration_not_invoice" if candidates else "not_reported",
            "raw_billing_or_duration_fields": {k: v for k, v in job.items()
                if any(term in k.lower() for term in ("bill", "duration", "hour", "usage"))}}


def price(pricing, job):
    if job.get("trainingType", "").lower() != "developertier":
        raise ValueError("This approved run and cost allowance use Developer training")
    model = job.get("model", "")
    key = "MAI code flash 11 RFT Dev" if model.startswith("MAI-Code-1.1-Flash-") else (
          "MAI code 2 flash RFT Dev" if model.startswith("MAI-Code-2-Flash-") else None)
    matches = [row for row in pricing.get("retained_items", []) if row.get("skuName") == key
               and row.get("type") == "Consumption" and row.get("currencyCode") == "USD"
               and row.get("unitOfMeasure") == "1 Hour"]
    if len(matches) != 1:
        raise ValueError("Need one exact USD Developer job-hour retail meter for this model")
    return {"usd_per_job_hour": finite(matches[0]["unitPrice"], "hourly rate"),
            "meter_name": matches[0]["meterName"], "effective_start": matches[0].get("effectiveStartDate"),
            "retrieved_at": pricing.get("retrieved_at"), "source": pricing["source"],
            "interpretation": "Public list price, not an invoice or negotiated price."}


def render_plot(telemetry, destination):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    series = telemetry["series"]
    if not any(series.values()):
        return False
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
    fig.patch.set_facecolor("#f8fafc")
    fig.subplots_adjust(left=0.085, right=0.96, bottom=0.23, top=0.78)
    for name, color, marker in (("training", "#2563eb", "o"), ("validation", "#b45309", "D")):
        points = series[name]
        if points:
            ax.scatter([p["step"] for p in points], [p["reward"] for p in points], color=color,
                       marker=marker, s=60, label=f"{name.title()} mean reward ({len(points)} observations)")
    ax.set_ylim(-0.025, 1.075)
    ax.set_xlabel("Service-reported training step")
    ax.set_ylabel("Mean grader reward")
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", color="#e2e8f0")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="best", framealpha=0.95)
    fig.text(0.085, 0.92, "MAI RFT: observed service rewards", fontsize=22, weight="bold", color="#0f172a")
    fig.text(0.085, 0.865, f"{telemetry['job_status'].capitalize()} job. Validation uses {telemetry['validation_tasks']} held-out synthetic tasks.",
             fontsize=13, color="#475569")
    step_note = "Validation at service step 0 was reported." if telemetry["step_zero_validation_reported"] else "No validation reward at service step 0 was reported."
    fig.text(0.085, 0.105, step_note + "\nAggregate rewards include an edit penalty. These are not deployed pass@1 scores.",
             fontsize=11, color="#334155", linespacing=1.55)
    fig.text(0.085, 0.027, "Source: saved service events and job result CSVs. Only observed points are shown; no paired significance test is available.",
             fontsize=9, color="#64748b")
    fig.savefig(destination, facecolor=fig.get_facecolor())
    plt.close(fig)
    return True


def status_snapshots(folder, current, *, reader=None):
    """Preserve cleanup-time status provenance when the service later revises it."""
    reader = reader or SnapshotReader()
    snapshots, extra_sources = [], []
    archive_path = folder / "artifact-archive/training-status.json"
    if archive_path.exists():
        manifest = reader.load(folder / "artifact-archive.json")
        archived = reader.load(archive_path)
        if (manifest.get("job_id") != current["id"] or archived.get("id") != current["id"] or
                archived.get("created_at") != current.get("created_at") or
                manifest.get("archive_sha256", {}).get("training-status.json") != reader.sha(archive_path)):
            raise ValueError("Archived status is not bound to the accepted job and immutable archive hash")
        snapshots.append({"role": "immutable_cleanup_archive", "file": "artifact-archive/training-status.json",
                          "sha256": reader.sha(archive_path), "archived_at": manifest.get("at"),
                          "status": archived.get("status"), "created_at": archived.get("created_at"),
                          "finished_at": archived.get("finished_at"),
                          "creation_to_finish_seconds": timeline(archived, [])["creation_to_finish_seconds"],
                          "used_for_current_elapsed_totals": False})
        extra_sources.extend(["artifact-archive.json", "artifact-archive/training-status.json"])
    snapshots.append({"role": "current_saved_service_status", "file": "training-status.json",
                      "sha256": reader.sha(folder / "training-status.json"), "status": current.get("status"),
                      "created_at": current.get("created_at"), "finished_at": current.get("finished_at"),
                      "creation_to_finish_seconds": timeline(current, [])["creation_to_finish_seconds"],
                      "used_for_current_elapsed_totals": True})
    return snapshots, extra_sources


def summarize(folder=DEFAULT_FOLDER, *, plot=True):
    folder = Path(folder)
    reader = SnapshotReader()
    job = reader.load(folder / "training-status.json")
    accepted = reader.load(folder / "training-submit.json")["response"]
    if job.get("id") != accepted.get("id") or job.get("created_at") != accepted.get("created_at"):
        raise ValueError("Status belongs to a different accepted job")
    request = reader.load(folder / "training-request.json")
    if any(job.get(k) != request.get(k) for k in ("training_file", "validation_file")):
        raise ValueError("Status input files differ from the recorded request")
    sources = ["training-status.json", "training-submit.json", "training-request.json", "pricing.json"]
    snapshots, extra_sources = status_snapshots(folder, job, reader=reader)
    sources.extend(extra_sources)
    event_path = folder / "training-events.json"
    if not event_path.exists():
        event_path = folder / "training-events-live.json"
    events_available = event_path.exists()
    events = event_rows(reader.load(event_path)) if events_available else []
    if events_available:
        sources.append(event_path.name)
    rows, missing_results = [], []
    for file_id in job.get("result_files") or []:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", file_id):
            raise ValueError("Unsafe result file identifier")
        path = folder / f"result-{file_id}.csv"
        if not path.exists():
            missing_results.append(file_id)
            continue
        sources.append(path.name)
        with io.StringIO(reader.read(path).decode("utf-8-sig"), newline="") as handle:
            rows.extend((f"csv:{path.name}:row{index}", row) for index, row in enumerate(csv.DictReader(handle), 2))
    series = reward_points(events, rows)
    validation = series["validation"]
    first = validation[0] if validation else None
    last = validation[-1] if validation else None
    terminal = job["status"] in TERMINAL
    telemetry = {"schema_version": 1, "job_id": job["id"], "job_status": job["status"],
        "snapshot_status": "terminal" if terminal else "provisional_live_observations",
        "kind": "aggregate_service_reward_telemetry", "training_tasks": request["counts"]["train"],
        "validation_tasks": request["counts"]["validation"], "frozen_test_tasks": request["counts"]["test"],
        "validation_source": "Ten synthetic training-validation tasks; frozen test tasks were not uploaded.",
        "series": series, "first_validation": first, "last_observed_validation": last,
        "final_observed_validation": last if terminal else None,
        "observed_first_to_latest_reward_difference": last["reward"] - first["reward"] if len(validation) >= 2 else None,
        "observed_first_to_final_reward_difference": last["reward"] - first["reward"] if terminal and len(validation) >= 2 else None,
        "step_zero_validation_reported": any(point["step"] == 0 for point in validation),
        "step_zero_interpretation": "Service step labels only; no deployed untuned-base score is inferred.",
        "reward_contract": "Mean grader reward, including a small edit penalty for successful code. It is not a pass rate.",
        "paired_ci95": None, "significance": "Not estimable from aggregate rewards; no paired significance test was performed.",
        "missing_value_policy": "Missing rewards remain absent. No interpolation, zero filling or inferred step 0.",
        "events_available": events_available, "missing_result_files": missing_results,
        "sources": reader.preserve(folder, sources), "chart": None}
    phases = timeline(job, events)
    billing = service_billing(job, events)
    rates = price(reader.load(folder / "pricing.json"), job)
    retained_paths = {source["file"]: source["snapshot_file"] for source in telemetry["sources"]}
    for snapshot in snapshots:
        snapshot["snapshot_file"] = retained_paths[snapshot["file"]]
    seconds = phases["training_timeline_proxy_seconds"]
    accounting = {"schema_version": 1, "job_id": job["id"], "job_status": job["status"],
        "training_tasks": request["counts"]["train"], "validation_tasks": request["counts"]["validation"],
        "trained_tokens": job.get("trained_tokens"), "trained_tokens_are_pricing_basis": False,
        "service_billing": billing, "timeline": phases, "rate": rates,
        "status_snapshots": snapshots,
        "training_timeline_estimate_job_hours": seconds / 3600 if seconds is not None else None,
        "training_timeline_estimate_usd": seconds / 3600 * rates["usd_per_job_hour"] if seconds is not None else None,
        "service_reported_duration_cost_estimate_usd": billing["billed_job_hours"] * rates["usd_per_job_hour"]
            if billing["billed_job_hours"] is not None else None,
        "wall_clock_hours": phases["creation_to_finish_seconds"] / 3600
            if phases["creation_to_finish_seconds"] is not None else None,
        "completion_cost_established": job["status"] == "succeeded" and billing["billed_job_hours"] is not None,
        "invoice_cost_usd": None, "allowance_usd": request["training_allowance_usd"],
        "billing_source": COST_SOURCE, "sources": telemetry["sources"],
        "caveats": ["Timeline estimates are not billed duration or an invoice.",
                    "Each source hash binds the exact parsed bytes retained at snapshot_file; scheduled refreshes may change the original file later.",
                    "Current saved status supplies elapsed totals; any earlier cleanup snapshot is retained with its original hash and timestamp.",
                    "Terminal-finish and running-event boundaries can include nontraining work.",
                    "Only explicit paired pauses are subtracted; unobserved or unmatched pauses are not invented.",
                    "A capped or otherwise incomplete run cannot establish cost to complete training.",
                    "Hosting and inference require separate accounting."]}
    if plot and render_plot(telemetry, folder / "training.png"):
        telemetry["chart"] = "training.png"
    write(folder / "telemetry.json", telemetry)
    write(folder / "accounting-summary.json", accounting)
    return {"job_id": job["id"], "job_status": job["status"],
            "training_points": len(series["training"]), "validation_points": len(validation),
            "first_validation_step": first["step"] if first else None,
            "last_observed_validation_step": last["step"] if last else None,
            "final_validation_step": last["step"] if terminal and last else None,
            "step_zero_validation_reported": telemetry["step_zero_validation_reported"],
            "billed_job_hours": billing["billed_job_hours"],
            "training_timeline_estimate_job_hours": accounting["training_timeline_estimate_job_hours"],
            "training_timeline_estimate_usd": accounting["training_timeline_estimate_usd"], "chart": telemetry["chart"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=DEFAULT_FOLDER)
    parser.add_argument("--no-plot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(summarize(args.folder, plot=not args.no_plot), indent=2))


if __name__ == "__main__":
    main()
