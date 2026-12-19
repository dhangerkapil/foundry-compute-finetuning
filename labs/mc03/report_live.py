"""Derive MC-3 reporting from a terminal, deleted measurement run.

This helper never changes capture code or receipts and makes no Azure calls.
Render as a durable job after the target and adapter teardown has completed:
    python -m labs.mc03.report_live --live evidence/v2/mc/mc03/live --out evidence/v2/mc/mc03/report
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

from labs.mc03.operations import summarize_rows

ROOT = Path(__file__).resolve().parents[2]
OPTIONAL_INPUTS = (
    "load.json", "teacher.json", "student/student-manifest.json", "student/student.train.jsonl",
    "metrics-target-active.json", "metrics-adapter-active.json",
    "metrics-target-before-load.json", "metrics-adapter-before-load.json",
)


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _json_bytes(value) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _positive(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0


def summarize_load(load: dict | None) -> dict:
    """Pool repetitions, retaining their distinct batch wall-clock denominators."""
    if load is None:
        return {"status": "not_captured", "groups": [], "reason": "load.json is absent"}
    config = load["configuration"]
    rows, batches = load["rows"], load["batches"]
    levels, cases, repeats = config["concurrency"], config["case_ids"], config["repeats"]
    if (not cases or len(set(cases)) != len(cases) or type(repeats) is not int or repeats < 1
            or not levels or len(set(levels)) != len(levels)):
        raise ValueError("Invalid recorded load configuration")
    lookup = {}
    for batch in batches:
        if batch["batch_id"] in lookup:
            raise ValueError("Repeated batch ID would double-count throughput time")
        if (batch.get("arm") not in {"base", "adapter"} or batch.get("concurrency") not in levels
                or str(batch.get("repeat_id")) not in {str(i) for i in range(1, repeats + 1)}):
            raise ValueError("Batch is outside the recorded load plan")
        lookup[batch["batch_id"]] = batch
    observed = set()
    for row in rows:
        key = (row["arm"], row["concurrency"], str(row["repeat_id"]), row["case_id"])
        if (key in observed or key[0] not in {"base", "adapter"} or key[1] not in levels
                or key[2] not in {str(i) for i in range(1, repeats + 1)} or key[3] not in cases):
            raise ValueError("Duplicate or unregistered load observation")
        observed.add(key)
        batch = lookup.get(row["batch_id"])
        if batch is None or (batch["arm"], batch["concurrency"], str(batch["repeat_id"])) != key[:3]:
            raise ValueError("Load observation does not match its batch")
        if row.get("status") not in {"attempted", "not_attempted"}:
            raise ValueError("Unknown load admission status")
        if row["status"] == "attempted" and row.get("error") is None:
            if not _positive(row.get("latency_seconds")):
                raise ValueError("Successful observation lacks finite positive latency")
            if type(row.get("completion_tokens")) is not int or row["completion_tokens"] < 0:
                raise ValueError("Successful observation lacks measured completion usage")
    groups = []
    expected = len(cases) * repeats
    for level in sorted(levels):
        for arm in ("base", "adapter"):
            chosen = [r for r in rows if r["arm"] == arm and r["concurrency"] == level]
            corresponding = [b for b in batches if b["arm"] == arm and b["concurrency"] == level]
            batch_repeats = [str(b["repeat_id"]) for b in corresponding]
            if len(set(batch_repeats)) != len(batch_repeats):
                raise ValueError("Duplicate batch for the same arm, concurrency and repeat")
            if any(r not in {str(i) for i in range(1, repeats + 1)} for r in batch_repeats):
                raise ValueError("Batch repeat is outside the recorded plan")
            # Batches can be absent in incomplete evidence. An unknown duration
            # remains unknown instead of disappearing from the denominator.
            wall_known = bool(corresponding) and all(_positive(b.get("batch_wall_seconds")) for b in corresponding)
            wall = sum(b["batch_wall_seconds"] for b in corresponding) if wall_known else None
            summary = summarize_rows(chosen, batch_seconds=wall)
            successful = [r for r in chosen if r["status"] == "attempted" and r.get("error") is None]
            summary.update({
                "arm": arm, "concurrency": level, "expected_slots": expected,
                "recorded_slots": len(chosen), "unrecorded_slots": expected - len(chosen),
                "batch_ids": [b["batch_id"] for b in corresponding],
                "recorded_repeats": sorted(batch_repeats),
                "coverage_complete": len(chosen) == expected and len(corresponding) == repeats,
                "successful_output_safety_not_passed": sum(r.get("output_safety", {}).get("passed") is not True for r in successful),
                "attempted_input_safety_not_passed": sum(r.get("input_safety", {}).get("passed") is not True
                                                         for r in chosen if r["status"] == "attempted"),
                "finish_reasons": dict(sorted(Counter(str(r.get("finish_reason")) for r in successful).items())),
                "denominator": "sum of corresponding arm/concurrency batch_wall_seconds, once per repeat",
            })
            groups.append(summary)
    complete = all(g["coverage_complete"] and g["succeeded"] == g["expected_slots"]
                   and g["successful_output_safety_not_passed"] == 0
                   and g["attempted_input_safety_not_passed"] == 0 for g in groups)
    return {"status": "complete" if load.get("status") == "complete" and complete else "incomplete",
            "recorded_status": load.get("status", "unknown"), "configuration": config,
            "started_at": load.get("started_at"), "finished_at": load.get("finished_at"),
            "content_safety": load.get("content_safety"), "groups": groups,
            "limitations": [
                "Successful-call latency only; errors, not-attempted slots and unrecorded slots remain separate.",
                "Cold calls are retained. At most two repeats of eight cases per point in this registration.",
                "Returned completion-token throughput is tokens divided by corresponding elapsed batch time; no request-latency summation or arithmetic averaging of per-batch rates.",
                "Missing usage is not zero. These short arithmetic prompts and small samples establish no capacity, quality, or workload SLA guarantee.",
                "Input safety checks precede the load timer and output safety checks follow each timed batch; model latency excludes those checks.",
            ]}


def summarize_teacher(teacher: dict | None, student: dict | None, student_bytes: bytes | None) -> dict:
    """Check saved counts and hash links, without selecting or regenerating labels."""
    if teacher is None:
        if student is not None or student_bytes is not None:
            raise ValueError("Student evidence exists without its teacher capture")
        return {"status": "not_captured", "successful": None, "captured": None, "accepted": None,
                "rejected": None, "training_status": "not_reported", "evaluation_status": "not_reported"}
    rows = teacher["rows"]
    captured = len(rows)
    ids = [r.get("case_id") for r in rows]
    if (type(teacher.get("requested")) is not int or teacher["requested"] < 1
            or captured > teacher["requested"] or any(not isinstance(i, str) or not i for i in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("Teacher requested count or case identities are invalid")
    if teacher["captured"] != captured:
        raise ValueError("Teacher captured count disagrees with rows")
    successful = sum(r.get("error") is None and r.get("finish_reason") == "stop"
                     and r.get("input_safety", {}).get("passed") is True
                     and r.get("output_safety", {}).get("passed") is True for r in rows)
    if teacher.get("successful") != successful:
        raise ValueError("Teacher successful count disagrees with outcomes")
    result = {"status": "complete" if teacher.get("status") == "complete" and successful == teacher["requested"] else "incomplete",
              "recorded_status": teacher.get("status", "unknown"), "requested": teacher["requested"], "captured": captured,
              "successful": successful, "unsuccessful": captured - successful,
              "not_captured": teacher["requested"] - captured, "accepted": None, "rejected": None,
              "training_status": "not_reported", "evaluation_status": "not_reported",
              "teacher": teacher.get("teacher"),
              "claim": "Teacher labels prepared for a student. No student training or quality comparison was performed."}
    if student is None:
        if student_bytes is not None:
            raise ValueError("Student labels exist without a manifest")
        result["student_status"] = "manifest_not_captured"
        return result
    capture_hash = _sha(json.dumps(teacher, sort_keys=True).encode())
    if capture_hash != student["teacher_capture_sha256"]:
        raise ValueError("Student manifest is not bound to this teacher capture")
    if student_bytes is None or _sha(student_bytes) != student["student_train_sha256"]:
        raise ValueError("Student labels do not match their manifest")
    decisions = student["decisions"]
    accepted = sum(d.get("accepted") is True for d in decisions)
    ids = [d["case_id"] for d in decisions]
    if (len(set(ids)) != len(ids) or set(ids) != {r["case_id"] for r in rows}
            or student["captured"] != captured or student["accepted"] != accepted
            or student["rejected"] != captured - accepted
            or len([line for line in student_bytes.splitlines() if line.strip()]) != accepted):
        raise ValueError("Student decision or row counts disagree")
    result.update({"student_status": "hash_and_counts_verified", "accepted": accepted,
                   "rejected": captured - accepted, "training_status": student["training_status"],
                   "evaluation_status": student["evaluation_status"],
                   "rejection_reasons": dict(sorted(Counter(reason for d in decisions for reason in d.get("reasons", [])).items())),
                   "quality_warning": student.get("quality_warning")})
    return result


def hosting_from_lifecycle(summary: dict, lifecycle: dict, absent_at: str) -> dict | None:
    """Use actual cleanup timestamps, including cleanup completed by a later guard."""
    source = summary.get("hosting_estimate")
    if source is None or not lifecycle.get("create_requested_at"):
        return None
    if not _positive(source.get("gpus")) or not _positive(source.get("usd_per_gpu_hour")):
        raise ValueError("Hosting estimate needs a positive saved GPU count and rate")
    start = datetime.fromisoformat(lifecycle["create_requested_at"].replace("Z", "+00:00"))
    end = datetime.fromisoformat(absent_at.replace("Z", "+00:00"))
    if start.tzinfo is None or end.tzinfo is None or end < start:
        raise ValueError("Hosting lifecycle timestamps must be ordered and timezone-aware")
    hours = (end - start).total_seconds() / 3600
    return {"window": "target create request to observed target absence, including later guard cleanup",
            "hours": round(hours, 3), "gpus": source["gpus"], "usd_per_gpu_hour": source["usd_per_gpu_hour"],
            "estimate_usd": round(hours * source["gpus"] * source["usd_per_gpu_hour"], 2),
            "rate_source": "saved run summary; duration recomputed from lifecycle receipts"}


def reconcile_status(summary: dict, load: dict, teacher: dict) -> dict:
    """Describe verified evidence separately from the preserved runner outcome."""
    complete = (load["status"] == teacher["status"] == "complete"
                and teacher.get("student_status") == "hash_and_counts_verified"
                and teacher.get("accepted", 0) > 0)
    result = {"recorded_run_status": summary["status"],
              "recorded_cleanup_status": summary.get("cleanup_status"),
              "verified_measurement_evidence": "complete" if complete else "incomplete",
              "verified_cleanup_status": "deleted", "raw_receipts_changed": False}
    if (complete and summary["status"] == "incomplete" and summary.get("cleanup_status") is None
            and not summary.get("error") and not summary.get("cleanup_error")):
        result["explanation"] = ("The recorded runner outcome remains incomplete. Its cleanup-status lookup read the MC-2 teardown detail, "
                                 "which has no status field, instead of the lifecycle receipt. The preserved lifecycle verifies deletion; "
                                 "load coverage and safety, teacher outcomes and student hashes independently verify complete measurement evidence. "
                                 "This reconciliation does not change the original exit code or claim student training or model quality.")
    else:
        result["explanation"] = "Recorded run outcome and independently verified measurement coverage are retained separately."
    return result


def summarize_metrics(value: dict | None, *, resource_kind: str = "target") -> dict:
    """Preserve observed, unsupported, empty and failed telemetry outcomes separately."""
    if value is None:
        return {"status": "not_captured", "token_status": "not_captured", "gpu_status": "not_captured", "scopes": {}}
    scopes = {}
    for name, scope in value.get("scopes", {}).items():
        scopes[name] = {"status": scope.get("status"), "definitions_http_status": scope.get("definitions_http_status"),
                        "error": scope.get("error"), "metrics": {}}
        for metric, result in scope.get("metrics", {}).items():
            scopes[name]["metrics"][metric] = {k: result.get(k) for k in
                ("kind", "unit", "status", "http_status", "sample_count", "total")}
        if name == "target" and resource_kind == "adapter" and value.get("resource_kind") is None:
            scopes[name]["recorded_status"] = scopes[name]["status"]
            scopes[name]["status"] = "invalid_adapter_resource_scope"
            scopes[name]["note"] = "Legacy capture queried the adapter name under managedComputeDeployments; this wrong-scope result does not establish GPU telemetry availability."
    return {"status": "receipt_present", "target": value.get("target"), "captured_at": value.get("captured_at"),
            "timespan": value.get("timespan"), "token_status": value.get("token_status", "unknown"),
            "gpu_status": value.get("gpu_status", "unknown"), "scopes": scopes,
            "note": "No utilization is inferred from token counts or absence of GPU samples. See raw series for dimensions and values; phases, account and target scopes are not summed."}


def render(report: dict, path: Path) -> None:
    """Plot observed successful-call latencies and returned-token throughput only."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (latency, throughput) = plt.subplots(1, 2, figsize=(13.5, 5.8))
    groups = report["load"].get("groups", [])
    for arm, color in (("base", "#176B87"), ("adapter", "#C05814")):
        rows = [r for r in groups if r["arm"] == arm and r["succeeded"] > 0]
        for metric, label, style in (("latency_p50_seconds", "p50", "-"), ("latency_p95_seconds", "p95", "--")):
            available = [r for r in rows if r.get(metric) is not None]
            if available:
                latency.plot([r["concurrency"] for r in available], [r[metric] for r in available],
                             marker="o" if label == "p50" else "s", linestyle=style, color=color, label=f"{arm} {label}")
        measured = [r for r in rows if r.get("known_completion_tokens_per_second") is not None]
        if measured:
            throughput.plot([r["concurrency"] for r in measured], [r["known_completion_tokens_per_second"] for r in measured],
                            marker="o" if arm == "base" else "s", color=color, label=arm)
            for r in measured:
                throughput.annotate(f"n={r['succeeded']}", (r["concurrency"], r["known_completion_tokens_per_second"]),
                                    xytext=(4, 7 if arm == "base" else -14), textcoords="offset points", fontsize=9, color=color)
    for axis in (latency, throughput):
        axis.set_xlabel("Configured concurrency")
        axis.set_xticks(sorted({r["concurrency"] for r in groups}) or [1, 2, 4])
        axis.grid(alpha=0.2)
        if axis.lines:
            axis.legend()
            axis.set_ylim(bottom=0)
        else:
            axis.text(0.5, 0.5, "No successful measurements available", transform=axis.transAxes, ha="center")
    latency.set_title("Successful request wall latency")
    latency.set_ylabel("Seconds (full completion)")
    throughput.set_title("Measured returned-token throughput")
    throughput.set_ylabel("Known completion tokens / summed batch wall seconds")
    fig.suptitle("MC-3 base and partial RFT adapter: operations measurement", fontsize=15)
    fig.text(0.5, 0.025, "Cold calls retained; at most 16 successful calls per point. Small sample; no quality or capacity claim.", ha="center", fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 0.94))
    fig.savefig(path, dpi=140)
    plt.close(fig)


def _readme(report: dict, out: Path) -> bytes:
    def show(value):
        return "unavailable" if value is None else f"{value:.3f}" if isinstance(value, float) else str(value)
    rows = report["load"].get("groups", [])
    table = "\n".join(
        f"| {r['arm']} | {r['concurrency']} | {r['succeeded']} / {r['failed']} / {r['not_attempted']} / {r['unrecorded_slots']} | {show(r['latency_p50_seconds'])} | {show(r['latency_p95_seconds'])} | {show(r['known_completion_tokens_per_second'])} | {show(r['batch_wall_seconds'])} |"
        for r in rows)
    teacher, metrics = report["teacher"], report["metrics"]
    before = report["metrics_before_load"]
    hosting = report["hosting_estimate"]
    cost = "unavailable" if hosting is None else f"USD {hosting['estimate_usd']:.2f}"
    text = f"""# MC-3 measured operations report

Recorded run status: **{report['run_status']}**. Verified measurement evidence: **{report['status_reconciliation']['verified_measurement_evidence']}**. Lifecycle status: **deleted**. This report is derived after teardown from preserved receipts. The adapter is a partial RFT checkpoint from a stopped pilot. This is an operations and teacher-label preparation demonstration, with no model-quality or cost-down claim.

{report['status_reconciliation']['explanation']}

## Load measurements

Load status: **{report['load']['status']}**. Both arms use the same eight original arithmetic prompts, two repeats and concurrency 1, 2 and 4. A complete point has 16 observations. Cold calls remain included. Failed or missing calls do not become successful samples.

| Arm | Concurrency | Successful / failed / not attempted / unrecorded | p50 (s) | p95 (s) | Returned completion tokens/s | Summed batch wall (s) |
|---|---:|---|---:|---:|---:|---:|
{table or '| unavailable | | | | | | |'}

![Measured latency and throughput](latency-throughput.png)

Latency percentiles pool successful requests from both repeats and measure full completion wall time, not time to first token. Throughput divides known returned completion tokens by the sum of the matching arm/concurrency batch wall durations. It does not add overlapping request latencies or average per-batch rates. Input Content Safety checks precede the load timer; output checks follow each timed batch. Unreported usage remains unknown. These are small samples with short prompts, not workload sizing or SLA guarantees. [report.json](report.json) preserves coverage, errors, finish reasons and safety outcomes.

## Teacher-label preparation

Teacher status: **{teacher['status']}**. Captured: **{show(teacher.get('captured'))}**; successful, safely finished calls: **{show(teacher.get('successful'))}**. Student labels accepted: **{show(teacher.get('accepted'))}**; rejected: **{show(teacher.get('rejected'))}**. Student training: **{teacher.get('training_status')}**; evaluation: **{teacher.get('evaluation_status')}**.

The teacher uses a registered gpt-oss-120b adapter and the student target is gpt-oss-20b. Captured labels come only from the declared training split; gold assistant turns were removed before inference. Safety and schema validity do not establish label correctness. No student improvement is claimed. The report verifies the saved teacher-capture, student-data and decision counts where those artifacts exist ([data generation](https://learn.microsoft.com/azure/foundry/fine-tuning/data-generation), [gpt-oss model card](https://huggingface.co/openai/gpt-oss-120b)).

## Telemetry and serving estimate

| Capture phase | Receipt | Token metrics | GPU metrics |
|---|---|---|---|
| Before load | Target deployment | {before['target']['token_status']} | {before['target']['gpu_status']} |
| Before load | Adapter deployment | {before['adapter']['token_status']} | {before['adapter']['gpu_status']} |
| Active, before cleanup | Target deployment | {metrics['target']['token_status']} | {metrics['target']['gpu_status']} |
| Active, before cleanup | Adapter deployment | {metrics['adapter']['token_status']} | {metrics['adapter']['gpu_status']} |

Availability is reported independently from load-client usage. Empty series, query errors, unsupported scopes and explicit zero samples remain separate in the raw metrics receipts. No GPU utilization is invented from token counts. Capture phases and account/target series are not summed. Legacy adapter receipts without a resource-kind field queried the wrong child-resource scope; that scope is labelled invalid in report.json and is not evidence that GPU telemetry is unavailable ([Azure Monitor metrics](https://learn.microsoft.com/rest/api/monitor/metrics/list)).

The GPU hosting estimate is **{cost}**, using the saved summary's GPU count and hourly rate with target create request through observed target absence, including later guard cleanup, as an upper bound on billed time. This is a list-price estimate, not an invoice. It includes provisioning and idle time but is not allocated as a quality-adjusted cost per item; Content Safety, training and other infrastructure are outside it ([Managed Compute pricing model](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

## Reproduce and verify

```powershell
python -m labs.mc03.report_live --live {report['live_path']} --out {out.relative_to(ROOT).as_posix()}
```

The helper refuses a lifecycle that is not deleted or has no confirmed target absence. A terminal incomplete run can still be reported, with unavailable components preserved. Existing identical reports are retained; different outputs require a fresh directory. No live receipt is altered.

| Source | SHA-256 |
|---|---|
"""
    for source in report["sources"]:
        relative = Path(os.path.relpath(ROOT / source["path"], out)).as_posix()
        text += f"| [{source['path']}]({relative}) | `{source['sha256']}` |\n"
    if report["missing_inputs"]:
        text += "\nUnavailable inputs: " + ", ".join(f"`{name}`" for name in report["missing_inputs"]) + ".\n"
    text += """

## Sources

- [Azure Monitor metrics](https://learn.microsoft.com/rest/api/monitor/metrics/list)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Fine-tuning data generation](https://learn.microsoft.com/azure/foundry/fine-tuning/data-generation)
- [gpt-oss-120b model card](https://huggingface.co/openai/gpt-oss-120b)
- The preserved local receipts and hashes listed above.
"""
    return text.encode("utf-8")


def build(live: Path | str, out: Path | str) -> dict:
    """Create derived reports only after terminal teardown; never rewrite live inputs."""
    live, out = Path(live).resolve(), Path(out).resolve()
    for path in (live, out):
        path.relative_to(ROOT)
    if live == out or live in out.parents or out in live.parents:
        raise ValueError("Report output must be separate from the live receipt directory")
    source_rows, inputs, missing = [], {}, []
    for name in ("summary.json", "lifecycle.json", *OPTIONAL_INPUTS):
        path = live / name
        if not path.exists():
            if name in {"summary.json", "lifecycle.json"}:
                raise FileNotFoundError(f"Terminal run evidence is required: {name}")
            missing.append(name)
            continue
        raw = path.read_bytes()
        source_rows.append({"path": path.relative_to(ROOT).as_posix(), "bytes": len(raw), "sha256": _sha(raw)})
        inputs[name] = raw if name.endswith(".jsonl") else json.loads(raw)
    lifecycle, summary = inputs["lifecycle.json"], inputs["summary.json"]
    target_receipt = lifecycle.get("teardown", {}).get("target", {})
    target_absent = target_receipt.get("confirmed_absent_at") or target_receipt.get("already_absent_at")
    if lifecycle.get("status") != "deleted" or not target_absent:
        raise ValueError("Report requires lifecycle deleted with confirmed target absence")
    if not summary.get("finished_at") or summary.get("status") not in {"complete", "incomplete", "interrupted_by_owner"}:
        raise ValueError("Summary is not a terminal measurement outcome")
    for path in (Path(__file__).resolve(), ROOT / "labs/mc03/operations.py"):
        raw = path.read_bytes()
        source_rows.append({"path": path.relative_to(ROOT).as_posix(), "bytes": len(raw), "sha256": _sha(raw)})
    report = {
        "schema_version": 1, "kind": "measured_operations_report", "run_status": summary["status"],
        "live_path": live.relative_to(ROOT).as_posix(), "started_at": summary.get("started_at"),
        "finished_at": summary["finished_at"], "source_error": summary.get("error"),
        "lifecycle_status": "deleted", "confirmed_target_absent_at": target_absent,
        "target_absence_evidence": "confirmed_absent_at" if target_receipt.get("confirmed_absent_at") else "already_absent_at",
        "hosting_estimate": hosting_from_lifecycle(summary, lifecycle, target_absent),
        "load": summarize_load(inputs.get("load.json")),
        "teacher": summarize_teacher(inputs.get("teacher.json"), inputs.get("student/student-manifest.json"),
                                      inputs.get("student/student.train.jsonl")),
        "metrics": {label: summarize_metrics(inputs.get(f"metrics-{label}-active.json"), resource_kind=label)
                    for label in ("target", "adapter")},
        "metrics_before_load": {label: summarize_metrics(inputs.get(f"metrics-{label}-before-load.json"), resource_kind=label)
                                for label in ("target", "adapter")},
        "sources": source_rows, "missing_inputs": missing,
        "claim": "Measured serving behavior and teacher-label preparation only; partial RFT adapter, no student training, quality gain, or cost-down claim.",
    }
    report["status_reconciliation"] = reconcile_status(summary, report["load"], report["teacher"])
    payloads = {"report.json": _json_bytes(report), "README.md": _readme(report, out)}
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mc3-report-", dir=out.parent) as staging:
        chart = Path(staging) / "latency-throughput.png"
        render(report, chart)
        payloads[chart.name] = chart.read_bytes()
    for name, raw in payloads.items():
        path = out / name
        if path.exists() and (not path.is_file() or path.read_bytes() != raw):
            raise FileExistsError(f"Preserving different existing report: {path}; choose a fresh directory")
    out.mkdir(parents=True, exist_ok=True)
    for name, raw in payloads.items():
        path = out / name
        try:
            with path.open("xb") as handle:
                handle.write(raw)
        except FileExistsError:
            if not path.is_file() or path.read_bytes() != raw:
                raise
    return {"out": out.relative_to(ROOT).as_posix(), "run_status": report["run_status"],
            "load_status": report["load"]["status"], "teacher_status": report["teacher"]["status"],
            "live_receipts_modified": 0}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--live", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    print(json.dumps(build(args.live, args.out), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
