"""MC-3 load measurements and read-only Azure Monitor capture.

Reuse MC-2 to create a target and adapter, and MC-2 ``teardown`` to delete
adapters before the target. This module never creates or deletes a deployment.
The load test measures Chat Completions wall latency, not time to first token.
Source: https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute
Metrics: https://learn.microsoft.com/rest/api/monitor/metrics/list
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import time
from typing import Any, Callable, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[2]
for _path in (ROOT, ROOT / "harness"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from fsi_ft import clients, managed, same_serving  # noqa: E402
from labs.mc01 import mc01  # noqa: E402

DEFAULT_CONCURRENCY = (1, 2, 4)
METRIC_API = "2023-10-01"
TOKEN_METRICS = {"InputTokens", "OutputTokens", "PromptTokens", "GeneratedTokens"}
REQUEST_METRICS = {"ModelRequests", "TimeToResponse", "TokensPerSecond"}
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")


def stamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def percentile(values: Sequence[float], percent: float) -> float | None:
    """Linear interpolation on sorted observations (including n=1)."""
    if not values:
        return None
    ordered = sorted(values)
    index = (len(ordered) - 1) * percent / 100
    lo, hi = math.floor(index), math.ceil(index)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (index - lo)


def _error(exc: Exception) -> dict:
    # Arbitrary service messages may contain private routing or account data.
    code = getattr(exc, "status_code", None)
    return {"type": type(exc).__name__, "http_status": code if type(code) is int else None}


def _name(value: str) -> str:
    if not isinstance(value, str) or not NAME_RE.fullmatch(value):
        raise ValueError("deployment names must use letters, digits, '.', '_' or '-'")
    return value


@contextmanager
def live_call(settings: Any, credential: Any = None, *, timeout: float = 120):
    """HC-2 client with retries disabled. Caller owns lease, cost log and lifecycle.

    The timeout bounds network phases. The load-test duration caps admission;
    already admitted requests finish under the transport timeout. An external
    durable-job timeout and MC-2 delete-by guard provide the outer bound.
    """
    if not 0 < timeout <= 180:
        raise ValueError("timeout must be in (0, 180] seconds")
    client = clients.make_client(settings, timeout=timeout, max_retries=0, credential=credential)
    try:
        def call(deployment, messages, **kw):
            residual = kw.pop("timeout", timeout)
            if not isinstance(residual, (int, float)) or not math.isfinite(residual) or not 0 < residual <= timeout:
                raise ValueError("per-call timeout must be positive and no greater than the client bound")
            # clients.chat's timeout configures an owned client only. Apply it
            # to the shared transport explicitly for a residual-time call.
            bounded = client.with_options(timeout=residual, max_retries=0)
            return clients.chat(settings, deployment, messages, client=bounded,
                                timeout=residual, max_retries=0, **kw)
        yield call
    finally:
        client.close()


def verify_live_pair(backend: Any, target: str, adapter: str) -> dict:
    """GET-only check that the adapter and base share a ready target."""
    _name(target), _name(adapter)
    if target == adapter:
        raise ValueError("base and adapter names must differ")
    base, tuned = backend.get_target(target), backend.get_adapter(adapter)
    if managed.state_of(base) != "Succeeded" or managed.state_of(tuned) != "Succeeded":
        raise ValueError("both target and adapter must be ready")
    if managed.target_of(tuned) != target:
        raise ValueError("adapter is not attached to the requested target")
    props = base.get("properties") or {}
    return {"verified_at": stamp(), "target": target, "adapter": adapter,
            "base_model": props.get("model"), "template": props.get("deploymentTemplate"),
            "accelerator": props.get("acceleratorType"), "same_target": True}


def summarize_rows(rows: Sequence[Mapping], *, batch_seconds: float | None = None) -> dict:
    """Keep failures in counts; unknown usage or batch time remains unknown.

    Completion tokens / request wall time describes a request. Aggregate
    throughput instead divides the batch's tokens by elapsed batch wall time.
    Never substitute the sum of overlapping request times for batch duration.
    """
    attempted = [r for r in rows if r.get("status") != "not_attempted"]
    succeeded = [r for r in attempted if r.get("error") is None]
    latencies = [r["latency_seconds"] for r in succeeded if r.get("latency_seconds") is not None]
    usage_known = bool(attempted) and all(type(r.get("completion_tokens")) is int for r in attempted)
    known_tokens = sum(r["completion_tokens"] for r in attempted if type(r.get("completion_tokens")) is int)
    per_request = [r["completion_tokens"] / r["latency_seconds"] for r in succeeded
                   if type(r.get("completion_tokens")) is int and r.get("latency_seconds", 0) > 0]
    usable_time = batch_seconds is not None and math.isfinite(batch_seconds) and batch_seconds > 0
    return {"planned": len(rows), "attempted": len(attempted), "succeeded": len(succeeded),
            "failed": len(attempted) - len(succeeded), "not_attempted": len(rows) - len(attempted),
            "success_rate": len(succeeded) / len(attempted) if attempted else None,
            "latency_p50_seconds": percentile(latencies, 50), "latency_p95_seconds": percentile(latencies, 95),
            "latency_population": "successful requests only; failed request wall times are retained in rows",
            "request_completion_tokens_per_second_p50": percentile(per_request, 50),
            "known_completion_tokens": known_tokens, "usage_complete": usage_known,
            "batch_wall_seconds": batch_seconds,
            "successful_requests_per_second": len(succeeded) / batch_seconds if usable_time else None,
            "known_completion_tokens_per_second": known_tokens / batch_seconds if usable_time else None,
            "throughput_note": "known returned completion tokens only; failed calls may have unreported usage"}


def run_load_test(call: Callable, target: str, adapter: str, records: Sequence[Mapping], *,
                  concurrency: Sequence[int] = DEFAULT_CONCURRENCY, repeats: int = 2,
                  max_tokens: int = 600, reasoning: str = "low", duration_seconds: float = 900,
                  progress: Callable[[dict], None] | None = None, safety: Any = None) -> dict:
    """Compare equal workloads, with arms isolated and their order alternated.

    No warm-up is discarded: cold calls stay in the measurements. Each arm
    receives exactly the same case order and settings. Gold labels are unused.
    ``call`` must have a bounded timeout and must not retry. No model call is
    admitted after the common deadline; those slots remain ``not_attempted``.
    """
    _name(target), _name(adapter)
    if target == adapter:
        raise ValueError("target and adapter must differ")
    levels = tuple(concurrency)
    if not levels or len(set(levels)) != len(levels) or any(type(c) is not int or not 1 <= c <= 16 for c in levels):
        raise ValueError("concurrency needs distinct integers from 1 to 16")
    if type(repeats) is not int or not 1 <= repeats <= 20 or not 1 <= len(records) <= 500:
        raise ValueError("use 1-20 repeats and 1-500 records")
    if not 0 < duration_seconds <= 3600 or type(max_tokens) is not int or not 1 <= max_tokens <= 8192:
        raise ValueError("duration must be at most one hour and max_tokens in 1-8192")
    if reasoning not in {"low", "medium", "high"}:
        raise ValueError("unknown reasoning setting")
    ids = [r.get("case_id") for r in records]
    if any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("records need unique nonempty case_id values")
    for row in records:
        if not row.get("messages") or any(m.get("role") not in {"system", "user"} for m in row["messages"]):
            raise ValueError("measurement prompts must contain system/user messages only, no gold answers")
    settings = {"max_tokens": max_tokens, "reasoning_effort": reasoning}
    prompts_hash = hashlib.sha256(json.dumps([
        {"case_id": r["case_id"], "messages": r["messages"]} for r in records
    ], sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    inputs = {r["case_id"]: safety.check_input(r["messages"]) for r in records} if safety is not None else {}
    out = {"schema_version": 1, "started_at": stamp(), "target": target, "adapter": adapter,
           "configuration": {"concurrency": levels, "repeats": repeats, "settings": settings,
                             "duration_seconds": duration_seconds, "sdk_retries": 0,
                             "prompts_sha256": prompts_hash, "case_ids": ids,
                             "safety_timing": "input checks before test, output checks after each timed batch" if safety else "not included",
                             "cold_calls": "included", "arm_order": "alternates each repeat/level"},
           "batches": [], "rows": []}
    deadline = time.perf_counter() + duration_seconds

    def invoke(record: Mapping, arm: str, deployment: str, level: int, repeat: int, batch: int) -> dict:
        row = {"batch_id": batch, "arm": arm, "model_requested": deployment, "case_id": record["case_id"],
               "concurrency": level, "repeat_id": str(repeat), "settings": settings}
        if safety is not None:
            row["input_safety"] = inputs[record["case_id"]]
            if row["input_safety"].get("passed") is not True:
                return {**row, "status": "not_attempted", "error": {"type": "InputSafetyNotPassed"},
                        "latency_seconds": None, "completion_tokens": None, "prompt_tokens": None}
        started = time.perf_counter()
        if started >= deadline:
            return {**row, "status": "not_attempted", "error": {"type": "AdmissionDeadline"},
                    "latency_seconds": None, "completion_tokens": None, "prompt_tokens": None}
        row.update(status="attempted", started_at=stamp())
        try:
            result = call(deployment, list(record["messages"]), **settings)
            if type(result.completion_tokens) is not int or result.completion_tokens < 0:
                raise ValueError("completion token count is missing or invalid")
            row.update(error=None, prompt_tokens=result.prompt_tokens, completion_tokens=result.completion_tokens,
                       output_chars=len(result.output), finish_reason=(result.response_diagnostics or {}).get("finish_reason"))
            if safety is not None:
                row["_output_for_safety"] = result.output
        except Exception as exc:
            row.update(error=_error(exc), completion_tokens=None, prompt_tokens=None)
        row["latency_seconds"] = time.perf_counter() - started
        return row

    for level_index, level in enumerate(levels):
        for repeat in range(1, repeats + 1):
            arms = [("base", target), ("adapter", adapter)]
            if (level_index + repeat - 1) % 2:
                arms.reverse()
            for arm, deployment in arms:
                batch_id = len(out["batches"])
                started = time.perf_counter()
                batch_rows = []
                with ThreadPoolExecutor(max_workers=level) as pool:
                    futures = [pool.submit(invoke, r, arm, deployment, level, repeat, batch_id) for r in records]
                    for future in as_completed(futures):
                        row = future.result()
                        batch_rows.append(row)
                elapsed = time.perf_counter() - started
                for row in batch_rows:
                    if "_output_for_safety" in row:
                        row["output_safety"] = safety.check_output(row.pop("_output_for_safety"))
                    if progress is not None:
                        progress(row)
                batch_rows.sort(key=lambda r: ids.index(r["case_id"]))
                out["rows"].extend(batch_rows)
                out["batches"].append({"batch_id": batch_id, "arm": arm, "concurrency": level,
                                       "repeat_id": str(repeat), **summarize_rows(batch_rows, batch_seconds=elapsed)})
    out["finished_at"] = stamp()
    out["status"] = "complete" if all(r["status"] == "attempted" and r["error"] is None
                                        and (safety is None or r.get("output_safety", {}).get("passed") is True)
                                        for r in out["rows"]) else "incomplete"
    return out


def summarize_saved_rows(path: Path) -> dict:
    """Describe T100/HC-2 serial records without inventing concurrency timings."""
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    groups = sorted({r["arm"] for r in rows})
    return {"source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "measurement_type": "saved serial same-serving evaluation, not a concurrent load test",
            "aggregate_throughput": "unavailable: source has no batch wall duration",
            "arms": {a: summarize_rows([r for r in rows if r["arm"] == a]) for a in groups}}


def collect_metrics(settings: Any, credential: Any, target: str, since: str, until: str | None = None,
                    *, get: Callable | None = None, resource_kind: str = "target") -> dict:
    """GET-only Monitor capture with explicit target/adapter kind; no billing API.

    Discover token/GPU metrics instead of guessing names. Account metrics need
    a deployment dimension; unscoped account totals are never labelled as the
    target's. Empty series, explicit zeros, errors and unsupported GPU metrics
    are distinct outcomes. Adapter metrics use the account deployment dimension;
    an adapter is never queried as a managedComputeDeployments child. GPU metrics
    belong to its shared target, which must be queried separately.
    There is no polling or automatic retry.
    """
    if resource_kind not in {"target", "adapter"}:
        raise ValueError("resource_kind must be target or adapter")
    _name(target)
    lo = datetime.fromisoformat(since.replace("Z", "+00:00"))
    hi = datetime.fromisoformat(until.replace("Z", "+00:00")) if until else datetime.now(UTC)
    if lo.tzinfo is None or hi.tzinfo is None or hi <= lo:
        raise ValueError("since/until need time zones and a positive time window")
    fmt = lambda d: d.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    get = get or (lambda path, params: mc01._arm_get(credential, path, params))
    account = mc01.account_id(settings)
    result = {"captured_at": stamp(), "target": target, "resource_kind": resource_kind,
              "timespan": f"{fmt(lo)}/{fmt(hi)}",
              "interval": "PT1M", "billing_api_calls": 0, "scopes": {}}
    scopes = [("account", account)]
    if resource_kind == "target":
        scopes.append(("target", account + "/managedComputeDeployments/" + target))
    else:
        result["scope_note"] = "Adapter uses account dimension only; query its target separately for GPU telemetry"
    for scope, resource in scopes:
        entry: dict[str, Any] = {"definitions": [], "metrics": {}}
        result["scopes"][scope] = entry
        try:
            reply = get(resource + "/providers/Microsoft.Insights/metricDefinitions", {"api-version": METRIC_API})
            entry["definitions_http_status"] = reply.status_code
            if reply.status_code != 200:
                entry["status"] = "definitions_unavailable"
                continue
            definitions = reply.json().get("value", [])
            for definition in definitions:
                name = (definition.get("name") or {}).get("value")
                if not name:
                    continue
                dims = [d.get("value") for d in definition.get("dimensions", [])]
                gpu = bool(re.search(r"gpu|accelerator", name, re.I))
                if name not in TOKEN_METRICS | REQUEST_METRICS and not gpu:
                    continue
                aggregations = definition.get("supportedAggregationTypes") or [definition.get("primaryAggregationType")]
                wanted = [a for a in ("Total", "Average", "Maximum") if a in aggregations]
                summary = {"name": name, "unit": definition.get("unit"), "dimensions": dims,
                           "kind": "gpu" if gpu else "token" if name in TOKEN_METRICS else "request",
                           "aggregations": wanted}
                entry["definitions"].append(summary)
                metric: dict[str, Any] = {"kind": summary["kind"], "unit": summary["unit"]}
                entry["metrics"][name] = metric
                params = {"api-version": METRIC_API, "metricnames": name, "interval": "PT1M",
                          "timespan": result["timespan"], "aggregation": ",".join(wanted)}
                dimension = next((d for d in ("ModelDeploymentName", "DeploymentName") if d in dims), None)
                if scope == "account" and dimension is None:
                    metric["status"] = "cannot_attribute_to_target"
                    continue
                if not wanted:
                    metric["status"] = "aggregation_unavailable"
                    continue
                if dimension:
                    params["$filter"] = f"{dimension} eq '{target}'"
                response = get(resource + "/providers/Microsoft.Insights/metrics", params)
                metric["http_status"] = response.status_code
                if response.status_code != 200:
                    metric["status"] = "query_failed"
                    continue
                series = [ts for m in response.json().get("value", []) for ts in m.get("timeseries", [])]
                # Retain dimensions to distinguish GPUs and replicas, and retain explicit zero samples.
                metric["timeseries"] = [{"metadata": ts.get("metadatavalues", []), "data": ts.get("data", [])} for ts in series]
                points = [p for ts in series for p in ts.get("data", [])
                          if any(p.get(k) is not None for k in ("total", "average", "maximum"))]
                metric["status"] = "observed" if points else "no_samples"
                totals = [p["total"] for p in points if p.get("total") is not None]
                metric["total"] = sum(totals) if totals else None
                metric["sample_count"] = len(points)
            entry["status"] = "queried"
        except Exception as exc:
            entry.update(status="error", error=_error(exc))
    all_metrics = [m for scope in result["scopes"].values() for m in scope["metrics"].values()]
    for kind in ("gpu", "token"):
        matching = [m for m in all_metrics if m["kind"] == kind]
        result[kind + "_status"] = ("observed" if any(m.get("status") == "observed" for m in matching)
                                    else "not_observed")
    return result


def content_safety(settings: Any, credential: Any, prompt: str, output: str) -> dict:
    """Reuse MC-1's actual Content Safety calls; an error remains an unknown verdict."""
    return mc01.content_safety(settings, credential, prompt, output)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    summary = sub.add_parser("summarize")
    summary.add_argument("--rows", type=Path, required=True)
    metrics = sub.add_parser("metrics")
    metrics.add_argument("--target", required=True)
    metrics.add_argument("--resource-kind", choices=("target", "adapter"), default="target")
    metrics.add_argument("--since", required=True)
    metrics.add_argument("--until")
    load = sub.add_parser("load")
    load.add_argument("--target", required=True)
    load.add_argument("--adapter", required=True)
    load.add_argument("--data", type=Path, required=True)
    load.add_argument("--limit", type=int, default=20)
    load.add_argument("--concurrency", type=int, nargs="+", default=list(DEFAULT_CONCURRENCY))
    load.add_argument("--repeats", type=int, default=2)
    load.add_argument("--timeout", type=float, default=120)
    load.add_argument("--duration", type=float, default=900)
    load.add_argument("--max-tokens", type=int, default=600)
    load.add_argument("--execute", action="store_true")
    load.add_argument("--approve-billable", action="store_true")
    for item in (summary, metrics, load):
        item.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.out.exists():
        parser.error("output already exists; preserve it and choose a fresh path")
    if args.action == "summarize":
        result = summarize_saved_rows(args.rows)
    else:
        s, credential = mc01.settings(), None
        credential = mc01.credential(s)
        if args.action == "metrics":
            result = collect_metrics(s, credential, args.target, args.since, args.until, resource_kind=args.resource_kind)
        else:
            from fsi_ft.gates import require_billable
            require_billable(execute=args.execute, approve_billable=args.approve_billable)
            records = same_serving.load_records(args.data, limit=args.limit)
            pair = verify_live_pair(managed.make_backend(s, credential, "sdk"), args.target, args.adapter)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            journal_path = args.out.with_suffix(".rows.jsonl")
            with journal_path.open("x", encoding="utf-8") as journal:
                def save_row(row):
                    journal.write(json.dumps(row, ensure_ascii=False) + "\n")
                    journal.flush()
                with live_call(s, credential, timeout=args.timeout) as call:
                    result = run_load_test(call, args.target, args.adapter, records,
                                           concurrency=args.concurrency, repeats=args.repeats,
                                           max_tokens=args.max_tokens, duration_seconds=args.duration,
                                           progress=save_row)
            result["serving_check"] = pair
        result = managed.sanitized(result, s)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.out), "status": result.get("status", "recorded")}))
    return 1 if result.get("status") == "incomplete" else 0


if __name__ == "__main__":
    raise SystemExit(main())
