"""Reproduce the saved Lab 0 output-failure breakdown without inference.

Run from the repository root. This reads the original result files and writes
only a separate diagnostic receipt. The full frozen scores stay unchanged.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path


def analyze(base: dict, tuned: dict) -> dict:
    for key in ("test_set_sha256", "prompt_sha256", "labels", "inference_options"):
        if base[key] != tuned[key]:
            raise ValueError(f"Mismatched comparison contract: {key}")
    before = {row["id"]: row for row in base["rows"]}
    after = {row["id"]: row for row in tuned["rows"]}
    if len(before) != len(base["rows"]) or len(after) != len(tuned["rows"]) or before.keys() != after.keys():
        raise ValueError("Expected identical, unique paired item IDs")
    labels = set(tuned["labels"])
    groups = {name: {"items": 0, "base_correct": 0, "tuned_correct": 0,
                     "base_only_correct": 0, "tuned_only_correct": 0}
              for name in ("valid_tuned_label", "invalid_tuned_output", "all_items")}
    categories: Counter = Counter()
    invalid = []
    for item_id, row in after.items():
        original = before[item_id]
        if (row["input"], row["gold"]) != (original["input"], original["gold"]):
            raise ValueError(f"Mismatched paired input or gold: {item_id}")
        prediction = row["prediction"]
        valid = prediction in labels
        base_ok = original["prediction"] == row["gold"]
        tuned_ok = prediction == row["gold"]
        for name in ("all_items", "valid_tuned_label" if valid else "invalid_tuned_output"):
            group = groups[name]
            group["items"] += 1
            group["base_correct"] += base_ok
            group["tuned_correct"] += tuned_ok
            group["base_only_correct"] += base_ok and not tuned_ok
            group["tuned_only_correct"] += tuned_ok and not base_ok
        if not valid:
            # Descriptive surface categories, not an inferred service cause.
            category = ("empty" if prediction == "" else
                        "unsupported_label" if len(prediction.split()) == 1 else
                        "explanatory_text")
            categories[category] += 1
            invalid.append({"id": item_id, "category": category,
                            "base_correct": base_ok,
                            "completion_tokens": row["completion_tokens"]})
    for group in groups.values():
        group["difference_in_correct_answers"] = group["tuned_correct"] - group["base_correct"]
    empty_tokens = [row["completion_tokens"] for row in invalid if row["category"] == "empty"]
    cap = tuned["inference_options"]["max_completion_tokens"]
    return {"scope": "Saved paired rows only; no new inference or filtering of frozen scores",
            "groups": groups, "invalid_output_categories": dict(sorted(categories.items())),
            "empty_completion_tokens": {"min": min(empty_tokens) if empty_tokens else None,
                                        "max": max(empty_tokens) if empty_tokens else None,
                                        "at_request_limit": sum(value == cap for value in empty_tokens)},
            "request_completion_token_limit": cap, "invalid_rows": invalid,
            "cause": "UNVERIFIED: original tuned cache has no finish reason or reasoning content",
            "interpretation": "The valid-label subset is selected using tuned outputs. It is diagnostic, not evidence of improved classification. All paired scores retain the full test set."}


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    paths = [root / "evidence/lab00" / name for name in ("base.json", "tuned.json")]
    raw = [path.read_bytes() for path in paths]
    report = analyze(*(json.loads(value) for value in raw))
    report["source_file_sha256"] = {path.relative_to(root).as_posix(): hashlib.sha256(value).hexdigest()
                                    for path, value in zip(paths, raw)}
    destination = root / "evidence/lab00/output-failures.json"
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({key: report[key] for key in ("groups", "invalid_output_categories", "empty_completion_tokens")}))


if __name__ == "__main__":
    main()
