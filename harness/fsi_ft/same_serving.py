"""Same-serving scorer (V2 HC-2): the base and the tuned arms on one Managed Compute target.

The base is called by the target's name and each tuned arm by its adapter
deployment's name, over Chat Completions, one call at a time (arm by arm, so
the arms never compete for the same GPUs). Each arm has its own settings, for
example ``reasoning_effort``, because reasoning settings are per model.

Every row records usage, latency and errors. The echoed ``model`` field is
never validated: the service returns the base model or an ``rp-<hash>`` name,
never the deployment name (docs/PLAN.md V2.6).

Rows carry ``case_id``, ``repeat_id`` and ``score`` so gates.py can pair them.
A call or parse failure scores 0 and stays in the denominator.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median
from typing import Any

from .evaluate import parse_json_object, percentile
from .gates import paired_case_bootstrap


@dataclass(frozen=True)
class Arm:
    label: str
    model: str
    settings: Mapping[str, Any] = field(default_factory=dict)


def load_records(path: str | Path, limit: int | None = None) -> list[dict]:
    """Rows of a chat JSONL file: system and user turns are the prompt, the last assistant turn is gold.

    Case IDs come from the row's ``id``, else the line-aligned ``<stem>.meta.jsonl`` sidecar, else the line number.
    """
    path = Path(path)
    sidecar = path.with_name(path.stem + ".meta.jsonl")
    meta_ids = ([json.loads(x).get("id") for x in sidecar.read_text(encoding="utf-8").splitlines() if x.strip()]
                if sidecar.exists() else [])
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        row = json.loads(line)
        messages = row["messages"]
        if messages[-1].get("role") != "assistant":
            raise ValueError(f"Line {number + 1} has no gold assistant turn")
        case = row.get("id") or (meta_ids[number] if number < len(meta_ids) else None) or f"{path.stem}-{number:04d}"
        rows.append({"case_id": case,
                     "messages": messages[:-1], "gold": messages[-1]["content"]})
        if limit is not None and len(rows) >= limit:
            break
    return rows


def code_score(output: str, gold: str) -> dict:
    """Exact match of the ``code`` key (Lab 2 and the coding packs)."""
    expected = (parse_json_object(gold) or {}).get("code")
    parsed = parse_json_object(output.strip())
    predicted = parsed.get("code") if parsed else None
    return {"score": float(predicted is not None and predicted == expected), "parsed": parsed is not None,
            "predicted": predicted, "expected": expected}


def score_arms(records: Sequence[Mapping], arms: Sequence[Arm], call: Callable[..., Any], *,
               scorer: Callable[[str, str], Mapping] = code_score, safety: Any = None,
               repeat_id: str = "1", progress: Callable[[dict], None] | None = None) -> list[dict]:
    """Call every arm on every record, sequentially. ``call(model, messages, **settings)`` returns a ChatResult."""
    rows = []
    for arm in arms:
        for record in records:
            row: dict[str, Any] = {"arm": arm.label, "model_requested": arm.model, "case_id": record["case_id"],
                                   "repeat_id": repeat_id, "settings": dict(arm.settings)}
            if safety is not None:
                row["input_safety"] = safety.check_input(record["messages"])
            started = time.perf_counter()
            try:
                result = call(arm.model, list(record["messages"]), **arm.settings)
            except Exception as exc:
                row.update(score=0.0, parsed=False, error=f"{type(exc).__name__}: {str(exc)[:300]}",
                           latency_seconds=round(time.perf_counter() - started, 3),
                           prompt_tokens=None, completion_tokens=None, total_tokens=None)
            else:
                graded = dict(scorer(result.output, record["gold"]))
                diagnostics = result.response_diagnostics or {}
                row.update(graded, error=None, latency_seconds=round(result.latency_seconds, 3),
                           prompt_tokens=result.prompt_tokens, completion_tokens=result.completion_tokens,
                           total_tokens=result.total_tokens, finish_reason=diagnostics.get("finish_reason"),
                           reasoning_tokens=((diagnostics.get("usage_details") or {}).get("completion_tokens_details")
                                             or {}).get("reasoning_tokens"),
                           output_chars=len(result.output))
                if safety is not None:
                    row["output_safety"] = safety.check_output(result.output)
            rows.append(row)
            if progress is not None:
                progress(row)
    return rows


def summarize(rows: Sequence[Mapping], *, base_label: str, seed: int = 42, n_resamples: int = 10000) -> dict:
    """Per-arm accuracy, usage and latency, plus each tuned arm minus the base on the same cases (paired)."""
    arms: dict[str, list[Mapping]] = {}
    for row in rows:
        arms.setdefault(row["arm"], []).append(row)
    if base_label not in arms:
        raise ValueError("The base arm has no rows")
    summary: dict[str, Any] = {"arms": {}, "paired_vs_base": {}}
    for label, items in arms.items():
        latencies = [r["latency_seconds"] for r in items if r.get("error") is None]
        summary["arms"][label] = {
            "model_requested": items[0]["model_requested"], "n": len(items),
            "accuracy": round(sum(r["score"] for r in items) / len(items), 4),
            "parsed": sum(bool(r.get("parsed")) for r in items),
            "errors": sum(r.get("error") is not None for r in items),
            "prompt_tokens": sum(r.get("prompt_tokens") or 0 for r in items),
            "completion_tokens": sum(r.get("completion_tokens") or 0 for r in items),
            # None when the service reported no reasoning count at all, so absence is never read as zero.
            "reasoning_tokens": (sum(r["reasoning_tokens"] for r in items if r.get("reasoning_tokens") is not None)
                                 if any(r.get("reasoning_tokens") is not None for r in items) else None),
            "latency_p50_seconds": round(median(latencies), 3) if latencies else None,
            "latency_p95_seconds": round(percentile(latencies, 95), 3) if latencies else None,
            "settings": items[0].get("settings"),
        }
    keys = {label: sorted((r["case_id"], str(r["repeat_id"])) for r in items) for label, items in arms.items()}
    for label, items in arms.items():
        if len(set(keys[label])) != len(keys[label]):
            raise ValueError(f"Arm {label} has duplicate case/repeat observations")
        if label == base_label:
            continue
        if keys[label] != keys[base_label]:
            raise ValueError(f"Arm {label} does not cover the same case/repeat pairs as the base")
        # Every repeat is kept: cases are resampled with their repeats (gates.paired_case_bootstrap).
        interval = paired_case_bootstrap(arms[base_label], items, seed=seed, n_resamples=n_resamples)
        summary["paired_vs_base"][label] = {"cases": interval["n_cases"], **interval}
    return summary
