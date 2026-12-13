"""Select illustrative pairs from already verified and re-scored saved rows.

``build(data, pack=..., fixture=...)`` accepts the in-memory role/split mapping
assembled by report.build after capture verification. It returns a JSON-ready
manifest. ``markdown(manifest)`` renders that manifest. Neither function opens
files, loads datasets, calls a model, or chooses training settings. The caller
must verify the capture provenance before calling this presentation helper.
"""
from __future__ import annotations

from copy import deepcopy
import json
import re

from labs.round2 import evaluate


SPLITS = ("test", "realistic", "sealed-v2")
PRIORITY = ("realistic", "sealed-v2", "test")
REFERENCES = ("base20b", "round1")
ROLES = (*REFERENCES, "round2")
NAMES = {"base20b": "Untuned 20B", "round1": "Round 1 tuned", "round2": "Round 2 tuned"}
CATEGORIES = ("win", "regression", "unchanged_correct", "unchanged_incorrect")
LABELS = {"test": "Synthetic test", "realistic": "Realistic; not human gold",
          "sealed-v2": "Sealed-v2; not human gold"}
RECORD_FIELDS = ("id", "pack", "split", "variant", "subtask", "difficulty", "messages",
                 "input", "gold", "schema", "source_sha256")
TARGETS = {"wins": 5, "non_improvements": 2}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _category(reference, tuned):
    if reference["correct"] != tuned["correct"]:
        return "win" if tuned["correct"] else "regression"
    return "unchanged_correct" if tuned["correct"] else "unchanged_incorrect"


def _validate_row(row, *, pack, split):
    _require(all(key in row for key in RECORD_FIELDS), "Example rows need complete saved record fields")
    _require(isinstance(row["id"], str) and row["id"], "Example rows need nonempty string IDs")
    _require(row["pack"] == pack and row["split"] == split, "Example row pack or split differs")
    _require(row.get("kind") == pack.split("-", 1)[1], "Example row task kind differs")
    _require(all(type(row.get(key)) is bool for key in ("correct", "empty", "invalid", "schema_valid")),
             "Example rows need verified boolean scores")
    samples = row.get("samples")
    _require(isinstance(samples, list) and len(samples) in (1, 2), "Examples need saved samples")
    first = samples[0]
    _require(isinstance(first, dict) and isinstance(first.get("output"), str),
             "The first saved final output must be an explicit string")
    _require(isinstance(first.get("sample_id"), str) and first["sample_id"],
             "The first saved sample needs its ID")
    _require(first.get("sample_index", 0) == 0, "Examples may use only the first sample")
    _require(row["empty"] == (first.get("error") is None and not first["output"].strip()),
             "Saved empty flag differs from the first sample")
    _require(row["invalid"] == (not row["schema_valid"] or first.get("error") is not None)
             and not (row["correct"] and row["invalid"]), "Saved failure flags are inconsistent")


def _example(rows, reference, fixture):
    tuned = rows["round2"]
    result = {key: deepcopy(tuned[key]) for key in RECORD_FIELDS}
    result.update({"reference": reference, "category": _category(rows[reference], tuned),
        "split_label": LABELS[tuned["split"]], "synthetic_test": tuned["split"] == "test",
        "fixture": fixture, "first_sample_only": True,
        "comparisons": {role: _category(rows[role], tuned) for role in REFERENCES},
        "models": {}})
    for role in ROLES:
        row = rows[role]
        result["models"][role] = {
            "correct": row["correct"], "schema_valid": row["schema_valid"],
            "failures": {"incorrect": not row["correct"], "empty": row["empty"],
                "invalid": row["invalid"], "request_error": row["samples"][0].get("error") is not None},
            # row["output"] may be an empty scorer sentinel after a request error.
            "first_sample": deepcopy(row["samples"][0])}
    return result


def build(data, *, pack, fixture=False):
    """Return five wins and two non-improvements per reference when available.

    All three splits and three 20B roles must be present and paired. Additional
    comparator roles are ignored. Counts cover every supplied row. Selection is
    deterministic: realistic, sealed-v2, synthetic test, then item ID. Among
    non-improvements, regressions come first, followed by unchanged incorrect
    cases and unchanged correct cases. A missing category produces a shortage,
    never a substitute described as a win. Correctness means exact record
    correctness, including for extraction; this is not field-F1 selection.
    """
    _require(pack in {"a-code", "a-extract", "b-code", "b-extract"}, "Unknown example pack")
    _require(type(fixture) is bool, "The fixture label must be explicit boolean")
    _require(isinstance(data, dict) and all(role in data for role in ROLES),
             "Examples require base20b, round1 and round2")
    for role in ROLES:
        _require(isinstance(data[role], dict) and set(data[role]) == set(SPLITS),
                 "Every example role requires all three evaluation splits")
        for split in SPLITS:
            _require(isinstance(data[role][split], list), "Example cells must be row lists")
            for row in data[role][split]:
                _validate_row(row, pack=pack, split=split)
    paired = {}
    for split in SPLITS:
        # Enforce complete, nonempty cohorts, unique IDs and identical saved
        # source, prompts, schema and gold. Never silently intersect captures.
        for reference in REFERENCES:
            left, right = evaluate._paired_rows(data[reference][split], data["round2"][split])
            _require(all(all(a[key] == b[key] for key in RECORD_FIELDS) for a, b in zip(left, right)),
                     "Paired saved record metadata or input differs")
        indexes = {role: {row["id"]: row for row in data[role][split]} for role in ROLES}
        paired[split] = [{role: indexes[role][key] for role in ROLES}
                         for key in sorted(indexes["round2"])]
    result = {"schema_version": 1, "pack": pack, "fixture": fixture,
        "evidence_label": "SYNTHETIC FIXTURE. Not workshop model results." if fixture
                          else "Illustrations from verified saved held-out captures",
        "first_sample_only": True,
        "criterion": "Exact first-sample record correctness, including for extraction; not field F1",
        "selection_policy": {"split_priority": list(PRIORITY), "tie_breaker": "item ID ascending",
            "negative_priority": ["regression", "unchanged_incorrect", "unchanged_correct"],
            "targets_per_reference": dict(TARGETS)},
        "limitations": ["Selected examples do not establish an aggregate gain or significance.",
            "The paired 95% intervals in the scorecard determine aggregate conclusions.",
            "Realistic and sealed-v2 labels are not human gold. Test is synthetic.",
            "The untuned 20B baseline runs on Managed Compute; tuned models run serverless. "
            "Weight identity, serving runtime and quantization equivalence are UNVERIFIED. "
            "Examples do not isolate the effect of fine-tuning.",
            "These examples are for reporting only, never for training or model selection."],
        "comparisons": {}}
    for reference in REFERENCES:
        counts, buckets = {}, {category: [] for category in CATEGORIES}
        for split in SPLITS:
            counts[split] = {"total": len(paired[split]), **dict.fromkeys(CATEGORIES, 0)}
            for rows in paired[split]:
                category = _category(rows[reference], rows["round2"])
                counts[split][category] += 1
            counts[split]["non_improvement"] = counts[split]["total"] - counts[split]["win"]
        for split in PRIORITY:
            for rows in paired[split]:
                buckets[_category(rows[reference], rows["round2"])].append(rows)
        chosen = {"wins": buckets["win"][:TARGETS["wins"]],
                  "non_improvements": (buckets["regression"] + buckets["unchanged_incorrect"]
                                       + buckets["unchanged_correct"])[:TARGETS["non_improvements"]]}
        result["comparisons"][reference] = {
            "available_by_split": counts,
            "available_totals": {key: sum(counts[s][key] for s in SPLITS) for key in counts[SPLITS[0]]},
            "selected": {group: [_example(rows, reference, fixture) for rows in values]
                         for group, values in chosen.items()},
            "shortage": {group: TARGETS[group] - len(values) for group, values in chosen.items()}}
    return result


def _json(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True)


def _block(value, language="text"):
    """A saved output containing Markdown fences cannot escape its code block."""
    fence = "`" * max(3, 1 + max((len(run) for run in re.findall(r"`+", value)), default=0))
    return f"{fence}{language}\n{value}\n{fence}"


def _cell(value):
    # JSON string notation keeps line endings and whitespace visible in tables.
    # Escape at the Markdown layer. Pre-escaping HTML here would be escaped
    # again by report's escape=True renderer and change visible saved text.
    text = json.dumps(value, ensure_ascii=False)
    return re.sub(r"([\\`*_\[\]{}()|~<>&])", r"\\\1", text)


def markdown(manifest):
    """Render examples with side-by-side outputs and exact JSON provenance."""
    lines = [f"# Round 2 examples: {manifest['pack']}", "", f"**{manifest['evidence_label']}**", "",
        "Each comparison aims to show five wins and two regressions or non-improvements. "
        "A win means the reference was incorrect and Round 2 was exactly correct on that item. "
        "A regression reverses that outcome. Unchanged cases are labeled correct or incorrect. "
        "For extraction, these categories use exact record correctness, not field F1.", "",
        "Examples prefer realistic, then sealed-v2, then synthetic test items, ordered by item ID. "
        "Negative examples prioritize regressions, then unchanged incorrect, then unchanged correct. "
        "A case may appear under both reference comparisons.", "",
        *manifest["limitations"], "",
        "Only the first saved final answer appears. A second sample never replaces a failure. "
        "Output cells use JSON string notation, so line breaks appear as \\n and empty output as \"\". "
        "The example manifest preserves exact saved strings and first-sample metadata.", ""]
    for reference in REFERENCES:
        comparison = manifest["comparisons"][reference]
        lines.extend([f"## Round 2 versus {NAMES[reference]}", "",
            "Available categories include every paired item, including all failures.", "",
            "| Set | Items | Wins | Regressions | Unchanged correct | Unchanged incorrect |",
            "|---|---:|---:|---:|---:|---:|"])
        for split in SPLITS:
            counts = comparison["available_by_split"][split]
            lines.append("| " + LABELS[split] + " | " + " | ".join(str(counts[key]) for key in
                ("total", "win", "regression", "unchanged_correct", "unchanged_incorrect")) + " |")
        for group, title in (("wins", "Wins"), ("non_improvements", "Regressions and non-improvements")):
            selected = comparison["selected"][group]
            shortage = comparison["shortage"][group]
            lines.extend(["", f"### {title}", "", f"Shown: {len(selected)} of {TARGETS[group]} requested. "
                f"Shortfall: {shortage}. " + ("Not enough qualifying saved examples exist; none were fabricated."
                                           if shortage else "The requested count is available."), ""])
            for index, example in enumerate(selected, 1):
                lines.extend([f"#### Example {index}: {example['category'].replace('_', ' ')}", "",
                    f"**{example['split_label']}**" + ("; SYNTHETIC FIXTURE." if example["fixture"] else "."), "",
                    "Record ID and source SHA-256:", "", _block(_json({"id": example["id"],
                        "source_sha256": example["source_sha256"]}), "json"), "", "Input:", "",
                    _block(example["input"] if isinstance(example["input"], str) else _json(example["input"])), "",
                    "Gold label:", "", _block(_json(example["gold"]), "json"), "",
                    "| First saved output | Untuned 20B | Round 1 tuned | Round 2 tuned |", "|---|---|---|---|",
                    "| Output (JSON string) | " + " | ".join(_cell(example["models"][role]["first_sample"]["output"])
                                                             for role in ROLES) + " |",
                    "| Exactly correct | " + " | ".join(str(example["models"][role]["correct"]).lower()
                                                        for role in ROLES) + " |", "",
                    "Category against each reference: " + "; ".join(NAMES[role] + ": " +
                        example["comparisons"][role].replace("_", " ") for role in REFERENCES) + ".", "",
                    "First-sample IDs, failures and saved metadata:", ""])
                metadata = {role: {"correct": example["models"][role]["correct"],
                    "failures": example["models"][role]["failures"],
                    "sample": {key: value for key, value in example["models"][role]["first_sample"].items()
                               if key != "output"}} for role in ROLES}
                lines.extend([_block(_json(metadata), "json"), ""])
    lines.extend(["## Sources", "", "- [Saved example manifest](examples.json).",
                  "- [Verified capture provenance and paired intervals](report.json).", ""])
    return "\n".join(lines)
