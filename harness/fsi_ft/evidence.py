"""Build the paired before/after pack specified in the build plan (not published) section 7."""

from __future__ import annotations

from fsi_ft.artifacts import read_json, resolve_json, json_exists, content_sha256, compress_json

from datetime import date, datetime, timezone
from collections import Counter
import hashlib
import html
import json
import math
import os
from pathlib import Path
import tempfile
from typing import Any, Mapping
from urllib.parse import urlsplit

from .evaluate import (canonical_hash, classification_metrics, extraction_metrics,
                       metrics_for_rows, summarize_telemetry)
from .stats import paired_bootstrap, paired_bootstrap_metric, mcnemar


_RESULT_FIELDS = {"prediction", "raw_output", "confidence", "latency_seconds", "prompt_tokens", "completion_tokens",
                  "total_tokens", "request_id", "code_result"}
_LOWER_IS_BETTER = {"invalid_label_rate", "invented_field_rate", "timeout_rate"}
_PRIMARY = {"classification": "accuracy", "extraction": "field_f1", "code": "pass_at_1"}
_CROSS_SERVING_WARNING = (
    "Weight identity is UNVERIFIED. Serving runtime and quantization may differ. "
    "This observed cross-serving difference does not isolate the effect of fine-tuning."
)
_SOURCES = [
    ("Workshop evidence contract", "the build plan (not published)#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab"),
    ("Training telemetry is supporting evidence", "https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown"),
    ("Microsoft Foundry cost management", "https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management"),
]


def _read(value: Any, directory: Path) -> dict:
    if isinstance(value, Mapping):
        return dict(value)
    path = Path(value)
    return read_json(path if path.is_absolute() else directory / path)


def _validate_run(run: dict) -> None:
    required = {"deployment", "model_id", "model_version", "base_model_id", "base_model_version",
                "kind", "rows", "test_set_sha256", "prompt_sha256", "prompt"}
    if missing := required - run.keys():
        raise ValueError(f"Evaluation run lacks: {', '.join(sorted(missing))}")
    if run["kind"] not in _PRIMARY or not run["rows"]:
        raise ValueError("A supported kind and nonempty rows are required")
    rows = run["rows"]
    if any(not {"id", "input", "gold", "prediction"} <= row.keys() for row in rows):
        raise ValueError("Every result row needs id, input, gold, and prediction")
    if len({str(r["id"]) for r in rows}) != len(rows):
        raise ValueError("Duplicate evaluation IDs cannot be paired")
    frozen = [{k: v for k, v in row.items() if k not in _RESULT_FIELDS} for row in rows]
    if canonical_hash(frozen) != run["test_set_sha256"]:
        raise ValueError("Frozen test-set hash does not match recorded inputs and gold")
    if canonical_hash(run["prompt"]) != run["prompt_sha256"]:
        raise ValueError("Prompt hash does not match the recorded prompt")


def _validate_pairing_caveat(value: Any, base: dict, tuned: dict) -> dict:
    """Validate the explicit exception without relabelling either model version."""
    if not isinstance(value, Mapping) or value.get("allow_distinct_version_systems") is not True:
        raise ValueError("pairing_caveat requires allow_distinct_version_systems=true")
    if value.get("weight_identity") != "UNVERIFIED":
        raise ValueError("Cross-serving pairing requires weight_identity='UNVERIFIED'")
    for field in ("reason", "source"):
        if not isinstance(value.get(field), str) or not value[field].strip():
            raise ValueError(f"pairing_caveat requires a nonempty {field}")
    source = urlsplit(value["source"])
    if (source.scheme not in {"", "https", "http"} or source.username or source.password or
            (source.scheme and not source.netloc) or (not source.scheme and (source.netloc or not source.path))):
        raise ValueError("pairing_caveat source must be a public HTTP(S) URL or a relative evidence path")
    if not source.scheme and Path(source.path).is_absolute():
        raise ValueError("pairing_caveat local source must be relative")
    expected = {"base": (base["model_id"], base["model_version"]),
                "tuned_base": (tuned["base_model_id"], tuned["base_model_version"])}
    sides = {}
    for side, identifiers in expected.items():
        metadata = value.get(side)
        required = ("model_id", "version", "version_system", "serving")
        if not isinstance(metadata, Mapping) or any(
                not isinstance(metadata.get(key), str) or not metadata[key].strip() for key in required):
            raise ValueError(f"pairing_caveat {side} requires model_id, version, version_system, and serving")
        if (metadata["model_id"], metadata["version"]) != identifiers:
            raise ValueError(f"pairing_caveat {side} must match the recorded run identifiers")
        sides[side] = {key: metadata[key] for key in required}
    for field in ("version_system", "serving"):
        if sides["base"][field].strip().casefold() == sides["tuned_base"][field].strip().casefold():
            raise ValueError(f"Cross-serving pairing requires distinct {field} identifiers")
    return {"allow_distinct_version_systems": True, "weight_identity": "UNVERIFIED",
            **sides, "reason": value["reason"], "source": value["source"],
            "interpretation_warning": _CROSS_SERVING_WARNING}


def _validate_pair(base: dict, tuned: dict, *, lineage: bool = True,
                   pairing_caveat: Mapping | None = None) -> dict | None:
    _validate_run(base)
    _validate_run(tuned)
    for key in ("test_set_sha256", "prompt_sha256", "kind", "dataset_type", "labels", "fields", "inference_options", "policy_sha256", "transport_policy_sha256"):
        if base.get(key) != tuned.get(key):
            raise ValueError(f"Paired comparison requires the same {key}")
    for key in ("policy_sha256", "transport_policy_sha256"):
        policy = base.get(key)
        if policy is not None and (not isinstance(policy, str) or len(policy) != 64 or
                                   any(c not in "0123456789abcdef" for c in policy)):
            raise ValueError(f"Paired {key} must be a SHA-256 digest")
    base_abstention, tuned_abstention = base.get("abstention"), tuned.get("abstention")
    if (base_abstention is None) != (tuned_abstention is None):
        raise ValueError("Paired runs must use the same abstention evaluation contract")
    if base_abstention is not None:
        for key in ("target_precision", "calibration_sha256", "calibration_n"):
            if base_abstention[key] != tuned_abstention[key]:
                raise ValueError("Abstention thresholds must be frozen on the same calibration set and target")
    if lineage:
        if base["base_model_id"] != base["model_id"] or base["base_model_version"] != base["model_version"]:
            raise ValueError("Base run must describe the untuned base model")
        if tuned["base_model_id"] != base["model_id"]:
            raise ValueError("Fine-tuned model must have the same base model and version")
        if tuned["model_id"] == base["model_id"]:
            raise ValueError("Fine-tuned model ID must be distinct from its base model ID")
        if pairing_caveat is not None:
            return _validate_pairing_caveat(pairing_caveat, base, tuned)
        if tuned["base_model_version"] != base["model_version"]:
            raise ValueError("Fine-tuned model must have the same base model and version")
    elif pairing_caveat is not None:
        raise ValueError("pairing_caveat applies only to the base/tuned lineage comparison")
    return None


def _qualify_intervals(intervals: dict, caveat: dict | None) -> dict:
    if caveat is not None:
        for interval in intervals.values():
            original = interval["conclusion"]
            interval["conclusion"] = {
                "improvement": "observed favorable difference; tuning effect not isolated",
                "regression": "observed unfavorable difference; tuning effect not isolated",
                "no significant difference": "no significant difference in this cross-serving observation",
            }[original]
            interval["comparison_scope"] = "observed cross-serving difference"
            interval["interpretation_warning"] = _CROSS_SERVING_WARNING
    return intervals


def _pairing_notice(caveat: dict | None, directory: Path, output: Path) -> tuple[str, str, str]:
    if caveat is None:
        return "", "", ""
    base, tuned = caveat["base"], caveat["tuned_base"]
    description = (f"Base: {base['model_id']}, {base['version_system']} version {base['version']}, "
                   f"{base['serving']}. Tuned lineage: {tuned['model_id']}, {tuned['version_system']} "
                   f"version {tuned['version']}, {tuned['serving']}.")
    source = caveat["source"]
    parsed = urlsplit(source)
    if not parsed.scheme:
        path = (directory / parsed.path).resolve()
        if not path.is_file():
            raise ValueError("pairing_caveat local source does not exist")
        source = Path(os.path.relpath(path, output.resolve())).as_posix()
        if parsed.fragment:
            source += "#" + parsed.fragment
    markdown = (f"**Cross-serving pairing caveat. {_CROSS_SERVING_WARNING}**\n\n"
                f"{_safe(description)} {_safe(caveat['reason'])} "
                f"[Pairing provenance]({source}).")
    rendered = ("<aside aria-label='Cross-serving pairing caveat'><p><strong>Cross-serving pairing caveat. "
                f"{html.escape(_CROSS_SERVING_WARNING)}</strong></p><p>{html.escape(description)} "
                f"{html.escape(caveat['reason'])} <a href='{html.escape(source, quote=True)}'>"
                "Pairing provenance</a>.</p></aside>")
    return markdown, rendered, source


def _interval_assessment(interval: dict) -> str:
    return interval["conclusion"] + (" " + interval["interpretation_warning"]
                                     if interval.get("interpretation_warning") else "")


def _metric_values(run: dict) -> dict:
    return metrics_for_rows(run["rows"], run["kind"], labels=run.get("labels"), fields=run.get("fields") or None,
                            abstention=run.get("abstention"))


def _gpu_reference(value: Any, name: str, directory: Path, *, local_only: bool = False) -> tuple[str, Path | None]:
    if (not isinstance(value, str) or not value or any(c.isspace() for c in value) or
            any(c in value for c in '<>"[]()\\')):
        raise ValueError(f"dedicated_gpu_cost {name} requires a safe source reference")
    parsed = urlsplit(value)
    if parsed.username or parsed.password or parsed.scheme not in {"", "https", "http"}:
        raise ValueError(f"dedicated_gpu_cost {name} requires a public URL or relative evidence file")
    if parsed.scheme:
        try:
            parsed.port
        except ValueError as exc:
            raise ValueError(f"dedicated_gpu_cost {name} has an invalid URL port") from exc
        if local_only or not parsed.hostname:
            raise ValueError(f"dedicated_gpu_cost {name} must be a local evidence file" if local_only else
                             f"dedicated_gpu_cost {name} has no URL host")
        return value, None
    if parsed.netloc or Path(parsed.path).is_absolute() or not parsed.path or parsed.query or parsed.fragment:
        raise ValueError(f"dedicated_gpu_cost {name} requires a relative evidence file")
    path = (directory / parsed.path).resolve()
    if not path.is_file():
        raise ValueError(f"dedicated_gpu_cost {name} source does not exist")
    return value, path


def _gpu_number(value: Any, name: str) -> float:
    try:
        valid = type(value) in (int, float) and math.isfinite(value) and value >= 0
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError(f"dedicated_gpu_cost {name} must be finite and nonnegative")
    return float(value)


def _gpu_timestamp(value: Any, name: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None:
            raise ValueError("missing timezone")
        return parsed
    except (TypeError, ValueError) as exc:
        raise ValueError(f"dedicated_gpu_cost {name} requires a timezone-aware timestamp") from exc


def _dedicated_gpu_cost(value: Any, run: dict, directory: Path) -> dict:
    """Validate an optional GPU lifetime estimate without creating token prices.

    Existing snapshot fields from the Managed Compute evaluator are accepted.
    A final estimate additionally requires deletion_status, deleted_at and a
    local deletion_receipt. That receipt must match the deployment, creation and
    deletion timestamps, and accelerator count. Managed Compute runs also bind
    the proof to their recorded deployment incarnation. Generic fixture runs
    without serving provenance use the name/window/count checks alone. An absent
    final amount stays unavailable even when deletion exists. Neither is an invoice.
    """
    if not isinstance(value, Mapping):
        raise ValueError("dedicated_gpu_cost must be an object")
    count = value.get("gpu_count")
    if type(count) is not int or count <= 0:
        raise ValueError("dedicated_gpu_cost gpu_count must be a positive integer")
    _gpu_number(count, "gpu_count")
    family = value.get("gpu_family")
    if not isinstance(family, str) or not family.strip():
        raise ValueError("dedicated_gpu_cost gpu_family is required")
    rate = _gpu_number(value.get("usd_per_gpu_hour"), "usd_per_gpu_hour")
    source, _ = _gpu_reference(value.get("source"), "source", directory)
    try:
        as_of = date.fromisoformat(value.get("as_of"))
    except (TypeError, ValueError) as exc:
        raise ValueError("dedicated_gpu_cost as_of requires a dated rate") from exc
    start = _gpu_timestamp(value.get("window_start"), "window_start")
    end = _gpu_timestamp(value.get("window_end"), "window_end")
    if end < start:
        raise ValueError("dedicated_gpu_cost window_end precedes window_start")
    serving = run.get("serving", {})
    incarnation = serving.get("deployment_incarnation")
    if incarnation is not None or serving.get("type") == "GlobalManagedCompute":
        if (not isinstance(incarnation, Mapping) or incarnation.get("name") != run["deployment"] or
                not isinstance(incarnation.get("account_sha256"), str) or len(incarnation["account_sha256"]) != 64 or
                any(c not in "0123456789abcdef" for c in incarnation["account_sha256"]) or
                not isinstance(incarnation.get("request"), Mapping)):
            raise ValueError("dedicated_gpu_cost requires the Managed Compute deployment incarnation")
        created, requested, accepted = [_gpu_timestamp(incarnation.get(key), f"incarnation {key}")
                                        for key in ("created_at", "create_requested_at", "accepted_at")]
        if not created <= requested <= accepted or requested != start:
            raise ValueError("dedicated_gpu_cost window must match the evaluation's deployment incarnation")
    duration = (end - start).total_seconds() / 3600
    hourly = _gpu_number(count * rate, "estimated_hourly_usd")
    estimate = _gpu_number(hourly * duration, "estimated_usd_through_snapshot")
    for key, expected in (("duration_hours", duration), ("elapsed_hours_since_create_request", duration),
                          ("estimated_hourly_usd", hourly), ("estimated_usd_through_snapshot", estimate)):
        if key in value and not math.isclose(_gpu_number(value[key], key), expected, rel_tol=1e-9, abs_tol=1e-6):
            raise ValueError(f"dedicated_gpu_cost {key} does not match its rate, count and time window")
    if value.get("token_usd") is not None or value.get("actual_billed_usd") is not None:
        raise ValueError("dedicated_gpu_cost records an estimate, not token prices or an invoice")
    final = value.get("final_lifetime_usd")
    deletion_fields = ("deletion_status", "deleted_at", "deletion_receipt")
    deletion = {}
    if final is not None or any(value.get(key) is not None for key in deletion_fields):
        if value.get("deletion_status") not in {"deleted", "already_absent"}:
            raise ValueError("dedicated_gpu_cost final lifetime requires confirmed deletion")
        deleted = _gpu_timestamp(value.get("deleted_at"), "deleted_at")
        if deleted != end:
            raise ValueError("dedicated_gpu_cost final window must end at confirmed deletion")
        reference, path = _gpu_reference(value.get("deletion_receipt"), "deletion_receipt", directory, local_only=True)
        receipt_bytes = path.read_bytes()
        receipt = json.loads(receipt_bytes)
        if (not isinstance(receipt, Mapping) or receipt.get("name") != run["deployment"] or
                receipt.get("status") != value["deletion_status"] or
                type(receipt.get("accelerators_per_instance")) is not int or
                receipt["accelerators_per_instance"] != count or
                _gpu_timestamp(receipt.get("create_requested_at"), "receipt creation") != start or
                _gpu_timestamp(receipt.get("deleted_at"), "receipt deletion") != end):
            raise ValueError("dedicated_gpu_cost deletion receipt does not confirm this deployment and lifetime")
        if incarnation is not None:
            for key in ("account_sha256", "request"):
                if receipt.get(key) != incarnation[key]:
                    raise ValueError("dedicated_gpu_cost deletion receipt belongs to another deployment incarnation")
            for key in ("created_at", "create_requested_at", "accepted_at"):
                if _gpu_timestamp(receipt.get(key), f"receipt {key}") != _gpu_timestamp(incarnation[key], f"incarnation {key}"):
                    raise ValueError("dedicated_gpu_cost deletion receipt belongs to another deployment incarnation")
        deletion = {"deletion_status": value["deletion_status"], "deleted_at": deleted.isoformat(),
                    "deletion_receipt": reference,
                    "deletion_receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest()}
        if final is not None:
            final = _gpu_number(final, "final_lifetime_usd")
            if not math.isclose(final, estimate, rel_tol=1e-9, abs_tol=1e-6):
                raise ValueError("dedicated_gpu_cost final_lifetime_usd does not match the confirmed lifetime")
    note = value.get("note", "")
    if not isinstance(note, str):
        raise ValueError("dedicated_gpu_cost note must be text")
    return {"status": "final lifetime estimate" if final is not None else
                      "final estimate unavailable" if deletion else "ongoing estimate; final lifetime unavailable",
            "billing_basis": "dedicated GPU lifetime, not token usage", "gpu_family": family,
            "gpu_count": count, "usd_per_gpu_hour": rate, "estimated_hourly_usd": hourly,
            "window_start": start.isoformat(), "window_end": end.isoformat(), "duration_hours": duration,
            "elapsed_hours_since_create_request": duration, "estimated_usd_through_snapshot": estimate,
            "final_lifetime_usd": final, "actual_billed_usd": None, "token_usd": None,
            "source": source, "as_of": as_of.isoformat(), "note": note, **deletion,
            **({"deployment_incarnation_sha256": canonical_hash(incarnation)} if incarnation is not None else {}),
            "experiment_items": len(run["rows"]),
            "experiment_only_full_lifetime_per_1000_items_usd":
                _gpu_number(final * (1000 / len(run["rows"])), "experiment allocation") if final is not None else None,
            "allocation_note": "Entire recorded GPU lifetime allocated to this experiment only; "
                               "not a steady-state per-item rate or a break-even input."}


def _telemetry(run: dict, directory: Path | None = None) -> dict:
    cost = run.get("telemetry", {}).get("cost", {})
    result = summarize_telemetry(run["rows"], cost.get("rate_card"),
                                 hosting_hours=cost.get("hosting_hours", 0),
                                 amortization_items=cost.get("hosting_amortization_items"))
    dedicated = run.get("telemetry", {}).get("dedicated_gpu_cost")
    if dedicated is not None:
        if cost.get("rate_card") is not None:
            raise ValueError("dedicated_gpu_cost cannot be combined with a token rate card")
        result["dedicated_gpu_cost"] = _dedicated_gpu_cost(dedicated, run, directory or Path.cwd())
        result["cost"] = {"status": "unavailable", "total_usd": None, "per_1000_items_usd": None,
                          "reason": "Dedicated GPU lifetime is recorded separately; no token price is assigned"}
    return result


def _intervals(base: dict, tuned: dict, *, resamples: int, seed: int) -> dict:
    metrics = _metric_values(base)
    names = [key for key, val in metrics.items() if isinstance(val, (int, float)) and key not in
             {"n", "invented_assertions", "asserted_fields"}]
    gold = [row["gold"] for row in base["rows"]]
    before = [row["prediction"] for row in base["rows"]]
    after = [row["prediction"] for row in tuned["rows"]]
    result = {}
    extraction_before = extraction_after = None
    if base["kind"] == "extraction":
        fixed_fields = list(metrics["per_field"])
        extraction_before = [extraction_metrics([g], [p], fixed_fields)["counts"] for g, p in zip(gold, before)]
        extraction_after = [extraction_metrics([g], [p], fixed_fields)["counts"] for g, p in zip(gold, after)]

    def extraction_statistic(sample, name):
        if name in {"json_validity", "record_exact_match"}:
            key = "valid" if name == "json_validity" else "exact"
            return sum(row[key] for row in sample) / len(sample)
        if name == "invented_field_rate":
            denominator = sum(row["asserted"] for row in sample)
            return sum(row["invented"] for row in sample) / denominator if denominator else 0.0
        tp = sum(row["tp"] for row in sample)
        if name == "field_precision":
            denominator = tp + sum(row["fp"] for row in sample)
            return tp / denominator if denominator else 0.0
        if name == "field_recall":
            denominator = tp + sum(row["fn"] for row in sample)
            return tp / denominator if denominator else 0.0
        if name == "field_f1":
            denominator = 2 * tp + sum(row["fp"] + row["fn"] for row in sample)
            return 2 * tp / denominator if denominator else 0.0
        raise ValueError(f"Unsupported extraction scalar: {name}")
    def classification_metric(g, p, name):
        if name == "accuracy":
            return sum(a == b for a, b in zip(g, p)) / len(g)
        labels = set(base["labels"])
        if name == "invalid_label_rate":
            return sum(value not in labels for value in p) / len(p)
        counts_g, counts_p = Counter(g), Counter(p)
        correct = Counter(a for a, b in zip(g, p) if a == b)
        if name == "macro_f1":
            return sum(2 * correct[label] / (counts_g[label] + counts_p[label])
                       if counts_g[label] + counts_p[label] else 0 for label in labels) / len(labels)
        if name == "lowest_per_class_recall":
            return min(correct[label] / counts_g[label] if counts_g[label] else 0 for label in labels)
        raise ValueError(f"Unsupported scalar classification metric: {name}")
    for name in names:
        if base["kind"] == "classification":
            metric = lambda g, p: classification_metric(g, p, name)
        elif base["kind"] == "extraction":
            result[name] = paired_bootstrap(extraction_before, extraction_after,
                                            metric=lambda sample: extraction_statistic(sample, name),
                                            n_resamples=resamples, seed=seed)
            continue
        else:
            key = "passed" if name == "pass_at_1" else "status"
            before_scores = [int(r["code_result"].get(key) is True) if key == "passed" else
                             int(r["code_result"].get(key) == "timeout") for r in base["rows"]]
            after_scores = [int(r["code_result"].get(key) is True) if key == "passed" else
                            int(r["code_result"].get(key) == "timeout") for r in tuned["rows"]]
            result[name] = paired_bootstrap(before_scores, after_scores, n_resamples=resamples, seed=seed)
            continue
        result[name] = paired_bootstrap_metric(gold, before, after, metric, n_resamples=resamples, seed=seed)
    for name, interval in result.items():
        lower_is_better = name in _LOWER_IS_BETTER
        favorable = interval["ci_high"] < 0 if lower_is_better else interval["ci_low"] > 0
        unfavorable = interval["ci_low"] > 0 if lower_is_better else interval["ci_high"] < 0
        interval["conclusion"] = "improvement" if favorable else "regression" if unfavorable else "no significant difference"
        interval["direction"] = "lower is better" if lower_is_better else "higher is better"
        interval["higher_is_better"] = not lower_is_better
    return result


def _format(value: Any) -> str:
    if value is None:
        return "unavailable"
    return f"{value:.4f}" if isinstance(value, float) else str(value)


def _safe(value: Any) -> str:
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return html.escape(value).replace("|", "&#124;").replace("\n", "<br>")


def _source_links(output: Path, extra_sources=()) -> list[tuple[str, str]]:
    plan = Path(__file__).resolve().parents[2] / "docs" / "PLAN.md"
    plan_url = Path(os.path.relpath(plan, output.resolve())).as_posix() + "#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab"
    return [(_SOURCES[0][0], plan_url)] + _SOURCES[1:] + list(extra_sources)


def _sources(output: Path, extra_sources=()) -> str:
    return "\n## Sources\n\n" + "\n".join(f"- [{name}]({url})" for name, url in _source_links(output, extra_sources)) + "\n"


def _example_quality(row: dict, kind: str, fields=None) -> float:
    if kind == "classification":
        return float(row["gold"] == row["prediction"])
    if kind == "code":
        return float(row["code_result"].get("passed") is True)
    return extraction_metrics([row["gold"]], [row["prediction"]], fields or None)["field_f1"]


def _write_examples(base: dict, tuned: dict, path: Path, fixture: bool, pairing_notice: str = "", extra_sources=()) -> dict:
    groups = {"Wins": [], "Regressed or unchanged": []}
    for before, after in zip(base["rows"], tuned["rows"]):
        change = _example_quality(after, base["kind"], base.get("fields")) - _example_quality(before, base["kind"], base.get("fields"))
        groups["Wins" if change > 0 else "Regressed or unchanged"].append((before, after))
    lines = ["# Paired examples", "", "FIXTURE ONLY. These outputs were authored for offline tests." if fixture else
             "Examples are selected from the frozen paired results. They are illustrative, not a separate metric."]
    if pairing_notice:
        lines.extend(["", pairing_notice])
    for name, count in (("Wins", 5), ("Regressed or unchanged", 2)):
        lines.extend(["", f"## {name}", ""])
        if len(groups[name]) < count:
            lines.append(f"Only {len(groups[name])} observed cases are available; the requested {count} cannot be fabricated.")
        lines.extend(["", "| ID | Input | Base output | Tuned output | Gold |", "|---|---|---|---|---|"])
        for before, after in groups[name][:count]:
            lines.append("| " + " | ".join(_safe(v) for v in (before["id"], before["input"], before["prediction"],
                                                               after["prediction"], before["gold"])) + " |")
    path.write_text("\n".join(lines) + _sources(path.parent, extra_sources), encoding="utf-8")
    return {"wins_available": len(groups["Wins"]), "other_cases_available": len(groups["Regressed or unchanged"])}


def _plots(base: dict, tuned: dict, metrics: dict, intervals: dict, config: dict, directory: Path) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    files = []
    chart_dir = directory / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)
    banner = "Fixture only: " if config.get("fixture") else ""
    if config.get("pairing_caveat") is not None:
        banner += "Cross-serving observation: "
    for name in intervals:
        fig, ax = plt.subplots(figsize=(7, 4))
        bars = ax.bar(["Base (no fine-tuning)", "Fine-tuned"], [metrics["base"][name], metrics["tuned"][name]],
                      color=["#4B6A9B", "#158A75"])
        ax.set_ylim(0, 1.08)
        ax.set_ylabel(name.replace("_", " "))
        ax.set_title(banner + name.replace("_", " "))
        ax.bar_label(bars, fmt="%.3f", padding=4)
        fig.tight_layout()
        relative = f"charts/{name}.png"
        fig.savefig(directory / relative, dpi=140)
        plt.close(fig)
        files.append(relative)
    if base["kind"] in {"classification", "extraction"}:
        key = "per_class_recall" if base["kind"] == "classification" else "exact_match_per_field"
        names = list(metrics["base"][key])
        deltas = [metrics["tuned"][key][n] - metrics["base"][key][n] for n in names]
        fig, ax = plt.subplots(figsize=(9, max(4, min(22, len(names) * .28))))
        ax.barh(names, deltas, color=["#158A75" if d >= 0 else "#C45454" for d in deltas])
        ax.axvline(0, color="black", linewidth=.7)
        ax.set_xlim(-1, 1)
        ax.set_xlabel("Fine-tuned minus base")
        ax.set_title(banner + key.replace("_", " ") + " differences")
        fig.tight_layout()
        fig.savefig(chart_dir / "per_class_or_field_delta.png", dpi=140)
        plt.close(fig)
        files.append("charts/per_class_or_field_delta.png")
    if base["kind"] == "classification":
        maximum_count = max(1, max(max(row) for tag in ("base", "tuned") for row in metrics[tag]["confusion_matrix"]))
        for tag in ("base", "tuned"):
            values = metrics[tag]
            labels = values["confusion_labels"]
            size = max(6, min(20, len(labels) * .35))
            fig, ax = plt.subplots(figsize=(size + 1, size))
            plot = ax.imshow(values["confusion_matrix"], cmap="Blues", vmin=0, vmax=maximum_count)
            if len(labels) <= 20:
                for y, row in enumerate(values["confusion_matrix"]):
                    for x, count in enumerate(row):
                        ax.text(x, y, str(count), ha="center", va="center",
                                color="white" if count > maximum_count / 2 else "black")
            ax.set_xticks(range(len(labels)), labels, rotation=60, ha="right", fontsize=max(5, 10 - len(labels) // 20))
            ax.set_yticks(range(len(labels) - 1), labels[:-1], fontsize=max(5, 10 - len(labels) // 20))
            ax.set_xlabel("Predicted label")
            ax.set_ylabel("Gold label")
            ax.set_title(banner + f"{tag} confusion counts")
            fig.colorbar(plot, ax=ax, fraction=.045)
            fig.tight_layout()
            relative = f"charts/confusion_{tag}.png"
            fig.savefig(directory / relative, dpi=140)
            plt.close(fig)
            files.append(relative)
    sweep = config.get("label_space_sweep", [])
    if sweep:
        if any(not {"size", "base_accuracy", "tuned_accuracy"} <= r.keys() or
               not 0 <= r["base_accuracy"] <= 1 or not 0 <= r["tuned_accuracy"] <= 1 for r in sweep):
            raise ValueError("Invalid label-space sweep")
        sweep = sorted(sweep, key=lambda r: r["size"])
        fig, ax = plt.subplots(figsize=(7, 4))
        for tag in ("base", "tuned"):
            ax.plot([r["size"] for r in sweep], [r[f"{tag}_accuracy"] for r in sweep], marker="o", label=tag)
        ax.set(xlabel="Number of labels", ylabel="Accuracy", ylim=(0, 1.05), title=banner + "Label-space sweep")
        ax.legend()
        fig.tight_layout()
        fig.savefig(chart_dir / "label_space_sweep.png", dpi=140)
        plt.close(fig)
        files.append("charts/label_space_sweep.png")
    telemetry = config.get("training", [])
    fig, ax = plt.subplots(figsize=(8, 4))
    plotted = False
    for key in ("loss", "validation_loss", "reward"):
        points = [(row["step"], row[key]) for row in telemetry if row.get(key) is not None]
        if points:
            if any(not math.isfinite(x) or not math.isfinite(y) for x, y in points):
                raise ValueError("Training telemetry must be finite")
            ax.plot([p[0] for p in points], [p[1] for p in points], label=key.replace("_", " "))
            plotted = True
    if plotted:
        ax.legend()
        ax.set(xlabel="Training step", ylabel="Recorded value")
    else:
        ax.text(.5, .5, "Training telemetry unavailable\nNo curve has been inferred", ha="center", va="center", transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])
    ax.set_title(banner + "Training telemetry (not proof of quality)")
    fig.tight_layout()
    fig.savefig(directory / "training.png", dpi=140)
    plt.close(fig)
    files.append("training.png")
    return files


def _journal_snapshot(path: Path) -> tuple[bytes, list[dict]]:
    """Verify one byte capture, so appending writers cannot mix two snapshots."""
    from .ledger import ExperimentLedger
    raw = path.read_bytes()
    with tempfile.TemporaryDirectory(prefix=".hillclimb-source-") as temporary:
        captured = ExperimentLedger(temporary)
        captured.path.write_bytes(raw)
        return raw, captured.read()


def _journal_reference(raw: bytes, events: list[dict]) -> dict:
    return {"path": "source-ledger.jsonl", "sha256": hashlib.sha256(raw).hexdigest(),
            "event_count": len(events)}


def _archived_journal(directory: Path) -> tuple[bytes, list[dict]] | None:
    """Read a hash-bound archive, retaining original lineage across re-exports."""
    marker = directory / "ledger-snapshot.json"
    archive = directory / "source-ledger.jsonl"
    reference = None
    if marker.exists():
        snapshot = json.loads(marker.read_bytes())
        if not isinstance(snapshot, dict):
            raise ValueError("Invalid evidence snapshot marker")
        reference = snapshot.get("source_ledger")
    if reference is None:
        if archive.exists() or archive.is_symlink():
            raise ValueError("Archived source ledger has no snapshot binding")
        return None
    if not isinstance(reference, dict) or reference.get("path") != archive.name:
        raise ValueError("Invalid archived source ledger reference")
    if not archive.resolve().is_relative_to(directory.resolve()):
        raise ValueError("Archived source ledger must stay inside its evidence directory")
    if not archive.is_file():
        raise ValueError("Archived source ledger is missing")
    raw, events = _journal_snapshot(archive)
    if reference != _journal_reference(raw, events):
        raise ValueError("Archived source ledger binding mismatch")
    return raw, events


def _hillclimb_snapshot(config: Mapping, directory: Path, output: Path) -> tuple[dict[str, bytes], int] | None:
    """Validate and stage optional V2 artifacts before touching an old pack."""
    if "hillclimb_attempts" not in config and "hillclimb_ledger" not in config:
        if _archived_journal(output) is not None:
            raise ValueError("Preserve archived source ledger history; a source ledger is required")
        return None
    if "hillclimb_attempts" in config and "hillclimb_ledger" in config:
        raise ValueError("Provide hillclimb_attempts or hillclimb_ledger, not both")
    from .ledger import ExperimentLedger
    from .hillclimb_reports import render_hillclimb
    source_raw = None
    if "hillclimb_ledger" in config:
        source = ExperimentLedger(directory / config["hillclimb_ledger"])
        source_directory = source.directory
        if source_directory.resolve() == output.resolve():
            raise ValueError("Export into a separate directory from the authoritative source ledger")
        archived = _archived_journal(source_directory)
        source_raw, source_events = archived if archived is not None else _journal_snapshot(source.path)
        attempts = [event for event in source_events if event["event"] == "attempt"]
    else:
        attempts, source_events = config["hillclimb_attempts"], []
        source_directory = directory
    if not isinstance(attempts, list) or not attempts or any(not isinstance(row, dict) for row in attempts):
        raise ValueError("V2 evidence requires at least one recorded attempt object")
    reserved = {"event", "event_id", "sequence", "previous_hash", "event_hash",
                "schema_version", "recorded_at_utc", "package_hash"}
    previous_ledger = ExperimentLedger(output)
    old_events = previous_ledger.read()
    if old_events and not (output / "ledger-snapshot.json").exists():
        raise ValueError("Export into a separate directory; an authoritative development ledger already exists here")
    if any(row["event"] != "attempt" for row in old_events):
        raise ValueError("Export into a separate directory; do not overwrite an authoritative sealed journal")
    old_archive = _archived_journal(output)
    if old_archive is not None and (source_raw is None or not source_raw.startswith(old_archive[0])):
        raise ValueError("Preserve archived source ledger history; it cannot be removed, truncated or replaced")
    existing = {row["attempt_id"]: row for row in old_events}
    incoming_ids = [row.get("attempt_id") for row in attempts]
    if any(not isinstance(value, str) or not value for value in incoming_ids) or len(set(incoming_ids)) != len(incoming_ids):
        raise ValueError("Evidence attempts require unique explicit attempt_id values")
    if set(existing) - set(incoming_ids):
        raise ValueError("Output ledger contains attempts absent from this evidence configuration")
    payloads = [{key: value for key, value in attempt.items() if key not in reserved} for attempt in attempts]
    measurement_files = {}
    for payload in payloads:
        previous = existing.get(payload["attempt_id"])
        if previous is not None and {key: value for key, value in previous.items() if key not in reserved} != payload:
            raise ValueError("An existing evidence attempt changed; preserve its original ledger")
        if payload.get("measurement_source"):
            reference = payload["measurement_source"]
            digest = reference.get("sha256", "")
            name = reference.get("path")
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest) or name != f"measurements/{digest}.json":
                raise ValueError("Invalid measurement snapshot reference")
            measurement = source_directory / name
            if not measurement.resolve().is_relative_to(source_directory.resolve()):
                raise ValueError("Measurement snapshot must stay inside its source ledger")
            content = measurement.read_bytes()
            if hashlib.sha256(content).hexdigest() != digest:
                raise ValueError("Measurement snapshot hash mismatch")
            measurement_files[name] = content
    output.parent.mkdir(parents=True, exist_ok=True)
    # A sibling has the same relative-link depth as the final output folder.
    with tempfile.TemporaryDirectory(prefix=".hillclimb-stage-", dir=output.parent) as temporary:
        stage = Path(temporary)
        if previous_ledger.path.exists():
            (stage / "ledger.jsonl").write_bytes(previous_ledger.path.read_bytes())
        ledger = ExperimentLedger(stage)
        for payload in payloads:
            if payload["attempt_id"] not in existing:
                ledger.append(payload)
        ledger.rebuild_markdown()
        render_hillclimb(ledger.attempts(), stage, events=source_events)
        names = ("ledger.jsonl", "ledger.md", "hillclimb.png", "pareto.png", "gates.md")
        files = {name: (stage / name).read_bytes() for name in names}
        snapshot = {"sealed_authority": False, "purpose": "read-only evidence projection"}
        if source_raw is not None:
            snapshot["source_ledger"] = _journal_reference(source_raw, source_events)
            files["source-ledger.jsonl"] = source_raw
        files["ledger-snapshot.json"] = (json.dumps(snapshot, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        files.update(measurement_files)
        return files, len(ledger.attempts())


def build_evidence(config: str | Path | Mapping, output_dir: str | Path) -> dict:
    """Build a pack from saved run_evaluation results, without network calls.

    Config: base/tuned run paths or objects; optional comparators list,
    realistic={base,tuned}, training=[{step,loss,validation_loss,reward}],
    job_ids, hyperparameters, grader, data_hashes, training_cost_usd,
    label_space_sweep, fixture, lab, bootstrap_resamples, seed.
    Optional pairing_caveat explicitly permits different version systems only:
    {allow_distinct_version_systems: true, weight_identity: 'UNVERIFIED',
     base: {model_id, version, version_system, serving},
     tuned_base: {model_id, version, version_system, serving}, reason, source}.
    Identifiers must match the original runs. Model identity, inputs, prompt,
    evaluator and inference settings still match. Such intervals describe an
    observed cross-serving difference, never an isolated tuning effect.
    Optional run.telemetry.dedicated_gpu_cost keeps GPU lifetime estimates
    separate. A final amount requires a matching local deletion receipt; it
    never supplies a token price or participates in break-even arithmetic.
    Optional hillclimb_attempts (a list of complete ledger attempt objects) or
    hillclimb_ledger (a ledger directory relative to this config) adds the V2
    ledger, hillclimb.png, pareto.png and gates.md. Historical scores are never
    automatically treated as V2 gate passes.
    Paths inside a config file are relative to that file. Synthetic live runs
    require paired realistic results; fixture packs may show them unavailable.
    """
    if isinstance(config, (str, Path)):
        config_path = Path(config).resolve()
        directory = config_path.parent
        config = read_json(config_path)
    else:
        directory, config = Path.cwd(), dict(config)
    hillclimb_snapshot = _hillclimb_snapshot(config, directory, Path(output_dir).resolve())
    base, tuned = _read(config["base"], directory), _read(config["tuned"], directory)
    pairing_caveat = _validate_pair(base, tuned, pairing_caveat=config.get("pairing_caveat"))
    fixture = bool(config.get("fixture", False))
    if not fixture and base.get("dataset_type") not in {"benchmark", "synthetic", "realistic"}:
        raise ValueError("Nonfixture evidence requires an explicit dataset_type: benchmark, synthetic, or realistic")
    if base.get("dataset_type") == "synthetic" and not config.get("realistic") and not fixture:
        raise ValueError("Synthetic results require a paired realistic-set result beside them")
    if config.get("lab") in {"lab02", "lab2", "Lab 2"} and not config.get("label_space_sweep"):
        raise ValueError("Lab 2 evidence requires label-space sweep results")
    resamples, seed = int(config.get("bootstrap_resamples", 2000)), int(config.get("seed", 42))
    if resamples < 100:
        raise ValueError("Use at least 100 bootstrap resamples")
    runs = {"base": base, "tuned": tuned}
    for index, value in enumerate(config.get("comparators", []), 1):
        run = _read(value, directory)
        _validate_pair(base, run, lineage=False)
        runs[f"comparator_{index}"] = run
    metrics = {key: _metric_values(run) for key, run in runs.items()}
    telemetry = {key: _telemetry(run, directory) for key, run in runs.items()}
    intervals = _qualify_intervals(_intervals(base, tuned, resamples=resamples, seed=seed), pairing_caveat)
    primary = _PRIMARY[base["kind"]]
    realistic = None
    if config.get("realistic"):
        realistic_base = _read(config["realistic"]["base"], directory)
        realistic_tuned = _read(config["realistic"]["tuned"], directory)
        _validate_pair(realistic_base, realistic_tuned, pairing_caveat=pairing_caveat)
        if realistic_base["kind"] != base["kind"]:
            raise ValueError("Realistic evaluation must use the same task kind")
        if any(not str(run.get("dataset_type", "")).startswith("realistic") for run in (realistic_base, realistic_tuned)):
            raise ValueError("Reality-check runs must be marked as a realistic dataset")
        if not fixture and realistic_base["dataset_type"] != "realistic":
            raise ValueError("Nonfixture reality-check runs require dataset_type='realistic'")
        main_inputs = {" ".join(row["input"].split()).casefold() for row in base["rows"]}
        realistic_inputs = {" ".join(row["input"].split()).casefold() for row in realistic_base["rows"]}
        if base["test_set_sha256"] == realistic_base["test_set_sha256"] or main_inputs & realistic_inputs:
            raise ValueError("Realistic and main evaluation inputs must be independent")
        for name, main, check in (("base", base, realistic_base), ("tuned", tuned, realistic_tuned)):
            if any(main.get(k) != check.get(k) for k in ("model_id", "model_version", "prompt_sha256", "labels", "fields", "inference_options", "abstention")):
                raise ValueError(f"Realistic {name} must use the same model/version/prompt/evaluator/inference configuration")
        realistic_metrics = {"base": _metric_values(realistic_base), "tuned": _metric_values(realistic_tuned)}
        realistic = {"n": len(realistic_base["rows"]), "test_set_sha256": realistic_base["test_set_sha256"],
                     "metrics": realistic_metrics,
                     "intervals": _qualify_intervals(
                         _intervals(realistic_base, realistic_tuned, resamples=resamples, seed=seed), pairing_caveat),
                     "realistic_minus_main": {tag: realistic_metrics[tag][primary] - metrics[tag][primary]
                                              for tag in ("base", "tuned")},
                     "note": "Realistic workshop examples are not human gold unless independently documented."}
    output = Path(output_dir)
    pairing_markdown, pairing_html, pairing_source = _pairing_notice(pairing_caveat, directory, output)
    extra_sources = [("Cross-serving pairing provenance", pairing_source)] if pairing_source else []
    dedicated_costs = {name: values["dedicated_gpu_cost"] for name, values in telemetry.items()
                       if "dedicated_gpu_cost" in values}
    gpu_source_urls = {}
    for name, values in dedicated_costs.items():
        for field, title in (("source", "GPU rate"), ("deletion_receipt", "GPU deletion receipt")):
            if values.get(field):
                reference, path = _gpu_reference(values[field], field, directory, local_only=field == "deletion_receipt")
                url = Path(os.path.relpath(path, output.resolve())).as_posix() if path else reference
                gpu_source_urls[name, field] = url
                extra_sources.append((f"{name} {title}", url))
    output.mkdir(parents=True, exist_ok=True)
    created = config.get("created_at") or datetime.now(timezone.utc).isoformat()
    headline = "FIXTURE ONLY: authored outputs, no model-quality claim" if fixture else intervals[primary]["conclusion"]
    if not fixture and base.get("dataset_type") == "synthetic" and realistic:
        headline = (f"Synthetic-set result: {intervals[primary]['conclusion']}; "
                    f"realistic-set result: {realistic['intervals'][primary]['conclusion']}")
    lines = ["# Before/after scorecard", "", f"**{headline}.**", "",
             f"Date: {created}. Paired items: {len(base['rows'])}. Dataset type: {base.get('dataset_type', 'unspecified')}.",
             f"Test-set SHA-256: `{base['test_set_sha256']}`.", f"Prompt SHA-256: `{base['prompt_sha256']}`.", ""]
    if pairing_caveat:
        lines.extend([pairing_markdown, ""])
    if realistic:
        lines.extend(["## Reality check beside the main result", "",
                      f"Primary metric: {primary}. Realistic n={realistic['n']}. {realistic['note']}", "",
                      "| Set | Base | Tuned | Tuned minus base (95% paired CI) |",
                      "|---|---:|---:|---|"])
        for name, values, cis in (("Main set", metrics, intervals), ("Realistic set", realistic["metrics"], realistic["intervals"])):
            ci = cis[primary]
            lines.append(f"| {name} | {_format(values['base'][primary])} | {_format(values['tuned'][primary])} | "
                         f"{_format(ci['difference'])} [{_format(ci['ci_low'])}, {_format(ci['ci_high'])}]; {_interval_assessment(ci)} |")
        lines.extend(["", "Realistic minus main: " + "; ".join(f"{k}={v:+.4f}" for k, v in realistic["realistic_minus_main"].items()) +
                      ". A negative value means lower quality on the realistic set; a positive value means higher quality.", ""])
    else:
        lines.extend(["Reality-check result: unavailable. These results do not establish performance on realistic cases.", ""])
    order = ["base"] + [key for key in runs if key.startswith("comparator")] + ["tuned"]
    lines.extend(["## Metrics", "", "| Metric | " + " | ".join(order) + " | Tuned minus base (95% paired CI) | Assessment |",
                  "|---|" + "---:|" * len(order) + "---|---|"])
    table_rows = []
    for name, ci in intervals.items():
        cells = [name] + [_format(metrics[tag][name]) for tag in order] + [
            f"{ci['difference']:.4f} [{ci['ci_low']:.4f}, {ci['ci_high']:.4f}]", _interval_assessment(ci)]
        table_rows.append(cells)
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend(["", "Intervals use paired resampling of items, with 95% percentile bounds. "
                  "A difference that includes zero is reported as no significant difference. "
                  "Multiple metrics are exploratory; intervals are not adjusted for multiple comparisons.", "",
                  "## Models and deployments", "", "| Role | Deployment | Model | Version |", "|---|---|---|---|"])
    for name in order:
        run = runs[name]
        lines.append("| " + " | ".join(_safe(v) for v in (name, run["deployment"], run["model_id"], run["model_version"])) + " |")
    if base.get("abstention") is not None:
        lines.extend(["", "## Abstention at a frozen precision target", "",
                      "Thresholds were selected on a separate calibration split. The test-set precision below is observed, "
                      "not a guarantee. A target marked false was not met; coverage must not be advertised at that target.", "",
                      "| Run | Frozen threshold | Target precision | Observed precision | Accepted share | Target met |",
                      "|---|---:|---:|---:|---:|---|"])
        for tag in order:
            abst = metrics[tag].get("abstention")
            if abst:
                lines.append("| " + " | ".join(_format(v) for v in (tag, abst["threshold"], abst["target_precision"],
                             abst["precision"], abst["coverage"], abst["target_met"])) + " |")
    lines.extend(["", "Workshop smoke tests support a PoC discussion. They do not replace a larger, independently reviewed MVP evaluation."])
    chart_files = _plots(base, tuned, metrics, intervals, config, output)
    lines.extend(["", "## Charts", ""] + [f"![{name}]({name})" for name in chart_files])
    markdown = "\n".join(lines) + _sources(output, extra_sources)
    (output / "scorecard.md").write_text(markdown, encoding="utf-8")
    # Escape all content. Raw model outputs can never inject HTML or scripts.
    header = "".join(f"<th>{html.escape(v)}</th>" for v in (["Metric"] + order + ["Difference (95% CI)", "Assessment"]))
    body = "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in row) + "</tr>" for row in table_rows)
    reality_html = "<p>Reality-check result: unavailable. Performance on realistic cases is not established.</p>"
    if realistic:
        reality_rows = []
        for name, values, cis in (("Main set", metrics, intervals), ("Realistic set", realistic["metrics"], realistic["intervals"])):
            ci = cis[primary]
            cells = [name, _format(values["base"][primary]), _format(values["tuned"][primary]),
                     f"{ci['difference']:.4f} [{ci['ci_low']:.4f}, {ci['ci_high']:.4f}]", _interval_assessment(ci)]
            reality_rows.append("<tr>" + "".join(f"<td>{html.escape(cell)}</td>" for cell in cells) + "</tr>")
        reality_html = (f"<h2>Reality check beside the main result</h2><p>Primary metric: {html.escape(primary)}. "
                        f"Realistic n={realistic['n']}. {html.escape(realistic['note'])}</p>"
                        "<table><thead><tr><th>Set</th><th>Base</th><th>Tuned</th><th>Difference (95% CI)</th><th>Assessment</th>"
                        "</tr></thead><tbody>" + "".join(reality_rows) + "</tbody></table><p>Realistic minus main: "
                        + "; ".join(f"{tag}={value:+.4f}" for tag, value in realistic["realistic_minus_main"].items())
                        + ". A negative value means lower quality on the realistic set; a positive value means higher quality.</p>")
    abstention_html = ""
    if base.get("abstention") is not None:
        abstention_rows = []
        for tag in order:
            abst = metrics[tag].get("abstention")
            if abst:
                values = (tag, abst["threshold"], abst["target_precision"], abst["precision"], abst["coverage"], abst["target_met"])
                abstention_rows.append("<tr>" + "".join(f"<td>{html.escape(_format(v))}</td>" for v in values) + "</tr>")
        abstention_html = ("<h2>Abstention at a frozen precision target</h2><p>Thresholds were selected on separate "
                           "calibration data. Observed test precision is not a guarantee. A target marked false was not met.</p>"
                           "<table><thead><tr><th>Run</th><th>Frozen threshold</th><th>Target precision</th><th>Observed precision</th>"
                           "<th>Accepted share</th><th>Target met</th></tr></thead><tbody>" + "".join(abstention_rows) + "</tbody></table>")
    html_doc = ("<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
                "<title>Before/after scorecard</title><style>body{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:1rem;color:#16232d}"
                "table{border-collapse:collapse;width:100%}td,th{border:1px solid #bbc;padding:.5rem;text-align:left}"
                "img{max-width:100%;height:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style><body>"
                f"<h1>Before/after scorecard</h1><p><strong>{html.escape(headline)}</strong></p>"
                f"<p>Date: {html.escape(str(created))}. Paired items: {len(base['rows'])}. "
                f"Dataset type: {html.escape(str(base.get('dataset_type', 'unspecified')))}.</p>"
                + pairing_html + reality_html +
                "<h2>Metrics</h2>"
                f"<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>"
                "<p>Intervals use paired item resampling and 95% percentile bounds. A difference that includes zero "
                "is reported as no significant difference. Multiple metrics are exploratory; intervals are not adjusted "
                "for multiple comparisons.</p>" + abstention_html + "<h2>Reproducibility</h2>"
                f"<p>Test-set SHA-256: <code>{base['test_set_sha256']}</code><br>"
                f"Prompt SHA-256: <code>{base['prompt_sha256']}</code></p>"
                "<table><thead><tr><th>Role</th><th>Deployment</th><th>Model</th><th>Version</th></tr></thead><tbody>"
                + "".join("<tr>" + "".join(f"<td>{html.escape(str(value))}</td>" for value in
                           (tag, runs[tag]["deployment"], runs[tag]["model_id"], runs[tag]["model_version"])) + "</tr>" for tag in order)
                + "</tbody></table><p>Workshop smoke tests support a PoC discussion. They do not replace a larger, "
                "independently reviewed MVP evaluation. See <a href='examples.md'>paired examples</a> and "
                "<a href='cost_latency.md'>cost and latency assumptions</a>.</p>"
                + "".join(f"<figure><img src='{name}' alt='{html.escape(name)}'></figure>" for name in chart_files)
                + "<h2>Sources</h2><ul>" + "".join(f"<li><a href='{html.escape(url)}'>{html.escape(name)}</a></li>" for name, url in _source_links(output, extra_sources))
                + "</ul></body></html>")
    (output / "scorecard.html").write_text(html_doc, encoding="utf-8")
    examples = _write_examples(base, tuned, output / "examples.md", fixture, pairing_markdown, extra_sources)
    cost_lines = ["# Cost and latency", "", "FIXTURE ONLY. Rates and latencies are illustrative." if fixture else
                  "Costs are estimates from the dated rate cards below, not an Azure invoice.", ""]
    if pairing_caveat:
        cost_lines.extend([pairing_markdown,
                           "Cost and latency compare the observed serving configurations. "
                           "Their differences cannot be attributed solely to fine-tuning.", ""])
    cost_lines.extend([
                  "| Run | Input tokens | Output tokens | p50 seconds | p95 seconds | USD / 1,000 items including amortised hosting |",
                  "|---|---:|---:|---:|---:|---:|"])
    rate_notes = []
    for name in order:
        t = telemetry[name]
        cost_lines.append(f"| {name} | {t['prompt_tokens']} | {t['completion_tokens']} | {_format(t['latency_p50_seconds'])} | "
                          f"{_format(t['latency_p95_seconds'])} | {_format(t['cost']['per_1000_items_usd'])} |")
        c = t["cost"]
        if c.get("source"):
            source_url = c["source"]
            source_path = Path(__file__).resolve().parents[2] / source_url
            if not source_url.startswith(("https://", "http://")) and source_path.is_file():
                source_url = Path(os.path.relpath(source_path, output.resolve())).as_posix()
            rate_notes.append(f"{name} rate source: [{c['source']}]({source_url}); as of {c.get('as_of', 'unavailable')}. "
                              f"Rate status: {c['status']}. Hosting hours: {c.get('hosting_hours', 'unavailable')}; "
                              f"amortisation items: {c.get('hosting_amortization_items', 'unavailable')}.")
    cost_lines.extend(["", "## Rate assumptions", "", "\n\n".join(rate_notes) or "Complete dated rate cards were not supplied."])
    if dedicated_costs:
        cost_lines.extend(["", "## Dedicated GPU lifetime estimates", "",
                           "GPU charges below are separate from the token-derived per-item table. "
                           "The recorded window includes provisioning and idle time. These are estimates, not invoice charges. "
                           "A final lifetime estimate requires the matching confirmed deletion receipt.", "",
                           "| Run | State | GPUs | USD / GPU-hour | Recorded hours | Estimate through window end, USD | Final lifetime estimate, USD | Experiment-only full lifetime / 1,000 items, USD |",
                           "|---|---|---:|---:|---:|---:|---:|---:|"])
        for name in order:
            if name not in dedicated_costs:
                continue
            gpu = dedicated_costs[name]
            cells = (name, gpu["status"], gpu["gpu_count"], gpu["usd_per_gpu_hour"], gpu["duration_hours"],
                     gpu["estimated_usd_through_snapshot"], gpu["final_lifetime_usd"],
                     gpu["experiment_only_full_lifetime_per_1000_items_usd"])
            cost_lines.append("| " + " | ".join(_safe(_format(value)) for value in cells) + " |")
        cost_lines.extend(["", "The experiment-only allocation is final lifetime USD / scored items × 1,000. "
                           "It assigns this entire recorded GPU lifetime to the experiment. "
                           "It is not a steady-state per-item rate and is not used for break-even.", ""])
        for name in order:
            if name not in dedicated_costs:
                continue
            gpu = dedicated_costs[name]
            text = (f"{name}: {_safe(gpu['gpu_family'])}; window {_safe(gpu['window_start'])} to {_safe(gpu['window_end'])}; "
                    f"{gpu['experiment_items']} scored items. [GPU rate]({gpu_source_urls[name, 'source']}) "
                    f"as of {gpu['as_of']}.")
            if gpu.get("deletion_receipt"):
                text += (f" Deletion status: {gpu['deletion_status']}; "
                         f"[confirmed receipt]({gpu_source_urls[name, 'deletion_receipt']}).")
            else:
                text += " Confirmed deletion is unavailable; the final lifetime estimate remains unavailable."
            if gpu["note"]:
                text += " " + _safe(gpu["note"])
            cost_lines.extend([text, ""])
    training_cost = config.get("training_cost_usd")
    break_even = None
    if training_cost is not None:
        if not isinstance(training_cost, (float, int)) or training_cost < 0 or not math.isfinite(training_cost):
            raise ValueError("training_cost_usd must be finite and nonnegative")
        before_cost, after_cost = telemetry["base"]["cost"], telemetry["tuned"]["cost"]
        if before_cost.get("token_usd") is not None and after_cost.get("token_usd") is not None:
            saving = (before_cost["token_usd"] - after_cost["token_usd"]) / len(base["rows"])
            fixed_cost = training_cost + after_cost["hosting_usd"] - before_cost["hosting_usd"]
            if saving > 0:
                break_even = max(0, math.ceil(fixed_cost / saving))
    cost_lines.extend(["", f"Break-even volume: {break_even if break_even is not None else 'unavailable or no positive token saving'} items.",
                      "Break-even uses (training cost + extra hosting over the stated time window) / token saving per item. "
                      "It assumes the measured average token use remains constant. Review labour and quality costs are excluded."])
    (output / "cost_latency.md").write_text("\n".join(cost_lines) + _sources(output, extra_sources), encoding="utf-8")
    manifest = {"schema_version": 1, "created_at": created, "fixture": fixture, "lab": config.get("lab"),
                "n": len(base["rows"]), "kind": base["kind"], "dataset_type": base.get("dataset_type"),
                "data_hashes": {**config.get("data_hashes", {}), "test": base["test_set_sha256"]},
                "prompt_sha256": base["prompt_sha256"], "inference_options": base.get("inference_options", {}),
                "abstention": {tag: run.get("abstention") for tag, run in runs.items()},
                "models": {tag: {key: run[key] for key in ("deployment", "model_id", "model_version", "base_model_id", "base_model_version")}
                           for tag, run in runs.items()},
                "job_ids": config.get("job_ids", []), "hyperparameters": config.get("hyperparameters", {}),
                "grader": config.get("grader", {}), "metrics": metrics, "paired_intervals": intervals,
                "primary_metric": primary, "conclusion": headline, "realistic": realistic,
                "telemetry": telemetry, "cost_estimate": {tag: t["cost"] for tag, t in telemetry.items()},
                "training_cost_usd": training_cost, "break_even_items": break_even,
                "training_telemetry_available": bool(config.get("training")), "examples": examples,
                "bootstrap": {"confidence": .95, "resamples": resamples, "seed": seed}, "sources": dict(_source_links(output, extra_sources))}
    if pairing_caveat:
        manifest["pairing_caveat"] = pairing_caveat
        manifest["comparison_scope"] = "observed cross-serving difference; tuning effect not isolated"
    if dedicated_costs:
        manifest["dedicated_gpu_cost_estimate"] = dedicated_costs
    if base["kind"] == "classification":
        manifest["mcnemar"] = mcnemar([r["gold"] == r["prediction"] for r in base["rows"]],
                                      [r["gold"] == r["prediction"] for r in tuned["rows"]])
    artifact_names = ["scorecard.md", "scorecard.html", "examples.md", "cost_latency.md"] + chart_files
    if hillclimb_snapshot is not None:
        files, count = hillclimb_snapshot
        for name, content in files.items():
            (output / name).parent.mkdir(parents=True, exist_ok=True)
            (output / name).write_bytes(content)
        additions = list(files)
        artifact_names += additions
        manifest["hillclimb"] = {"attempts": count, "artifacts": additions,
                                 "sealed_authority": False}
        snapshot = json.loads(files["ledger-snapshot.json"])
        if "source_ledger" in snapshot:
            manifest["hillclimb"]["source_ledger"] = snapshot["source_ledger"]
    manifest["artifacts_sha256"] = {name: hashlib.sha256((output / name).read_bytes()).hexdigest()
                                   for name in sorted(artifact_names)}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return manifest
