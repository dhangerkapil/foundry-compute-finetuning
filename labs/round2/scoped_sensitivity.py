"""Q66 reporting-only strict field F1 from immutable saved answer archives.

No dataset loader, model request or selection routine is called. The primary
scorer and frozen captures stay unchanged; this secondary result cannot select
a model. Invalid answers lose all field credit on both sides of each pair.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

from fsi_ft import evaluate as shared_evaluate, stats
from fsi_ft.evaluate import canonical_hash
from labs.lab01 import evaluate as previous
from . import evaluate

ROOT = Path(__file__).resolve().parents[2]
ROLES = ("base", "round2")
SIZES = {"test": 300, "realistic": 20, "sealed-v2": 100}
RULE = ("Secondary strict field F1: invalid records have TP=0, FN=original TP+FN, "
        "and FP=original TP+FP. All original asserted fields become false positives; "
        "all known gold fields become false negatives. UNKNOWN/null retain the "
        "frozen scorer's abstention convention. Valid records keep their counts.")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def within(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Sensitivity input or output leaves this repository")
    return path


def scoring_sources():
    return {Path(module.__file__).resolve().relative_to(ROOT).as_posix(): sha(Path(module.__file__))
            for module in (evaluate, previous, shared_evaluate, stats)}


def authority(path):
    value = read(path)
    answer = value.get("answer", "")
    if (value.get("id") != "Q66" or value.get("task") != "T78"
            or value.get("status") != "answered" or value.get("answered_by") != "copilot"
            or not isinstance(answer, str)
            or "It does not change the frozen pre-registered field F1 scorer." not in answer
            or "never used for selection" not in answer):
        raise ValueError("Strict sensitivity needs the answered Q66 authority preserving primary selection")
    return value


def strict_counts(row):
    """Remove invalid-row credit without changing known/UNKNOWN gold support."""
    counts = {key: row["counts"][key] for key in ("tp", "fp", "fn")}
    if any(type(value) is not int or value < 0 for value in counts.values()):
        raise ValueError("Saved field counts must be nonnegative integers")
    if row["invalid"]:
        tp = counts["tp"]
        counts.update(tp=0, fp=tp + counts["fp"], fn=tp + counts["fn"])
    return counts


def micro(values):
    tp, fp, fn = (sum(row[key] for row in values) for key in ("tp", "fp", "fn"))
    denominator = 2 * tp + fp + fn
    return 2 * tp / denominator if denominator else 0.0


def disagreement(primary, secondary):
    def sign(value):
        return (value > 0) - (value < 0)
    def significant(value):
        return value["ci_low"] > 0 or value["ci_high"] < 0
    return {"sign": sign(primary["difference"]) != sign(secondary["difference"]),
            "significance": significant(primary) != significant(secondary)}


def load_capture(plan, role, split, root):
    """Verify original content hashes and every request/response/row binding."""
    path = within(root, f"evidence/round2/scoped/{plan['id']}/a-extract/{role}/{split}/result.json")
    if not path.exists():
        return None, {}
    raw_path = path.with_name("raw.json")
    result, raw = read(path), read(raw_path)
    spec, plan_sha = plan["packs"]["a-extract"], canonical_hash(plan)
    rows = result["rows"]
    if (result.get("schema_version") != 1 or result.get("task") != "T78"
            or result.get("complete") is not True or result.get("plan_sha256") != plan_sha
            or result.get("pack") != "a-extract" or result.get("role") != role
            or result.get("split") != split or result.get("options") != spec["options"]
            or result.get("identity") != spec["models"][role]["identity"]
            or result.get("rows_sha256") != canonical_hash(rows)
            or result.get("raw_sha256") != canonical_hash(raw)):
        raise ValueError("Saved capture content, role or frozen identity changed")
    if len(rows) != SIZES[split] or len(raw) != len(rows):
        raise ValueError("Strict sensitivity requires complete saved captures")
    evaluate._rows(rows)
    for row, envelope in zip(rows, raw, strict=True):
        expected = {"plan_sha256": plan_sha, "pack": "a-extract", "role": role, "split": split,
                    "record_id": row["id"], "source_sha256": row["source_sha256"],
                    "messages": row["messages"], "options": spec["options"],
                    "deployment": spec["models"][role]["deployment"],
                    "identity_sha256": canonical_hash(spec["models"][role]["identity"])}
        response = envelope["response"]
        if (row["pack"] != "a-extract" or row["split"] != split
                or envelope.get("contract") != expected
                or envelope.get("request_sha256") != canonical_hash(expected)
                or response.get("sample_id") != envelope["request_sha256"]
                or envelope.get("response_sha256") != canonical_hash(response)):
            raise ValueError("Saved request, response or record identity differs")
        if canonical_hash(evaluate.score_samples(row, [response], "extract")) != canonical_hash(row):
            raise ValueError("Saved scores differ from unchanged first-response scoring")
    return rows, {path.relative_to(root).as_posix(): sha(path), raw_path.relative_to(root).as_posix(): sha(raw_path)}


def build(plan_path, *, root=ROOT, clarification_path="evidence/round2/o20-metric-clarification.json"):
    root = Path(root).resolve()
    plan_path, clarification_path = (within(root, value) for value in (plan_path, clarification_path))
    plan, clarification = read(plan_path), authority(clarification_path)
    if (plan.get("task") != "T78" or plan.get("schema_version") != 1
            or plan.get("samples_per_item") != 1
            or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,80}", plan.get("id", ""))
            or "a-extract" not in plan.get("packs", {})
            or not plan.get("splits") or set(plan["splits"]) - set(SIZES)
            or len(plan["splits"]) != len(set(plan["splits"]))):
        raise ValueError("Sensitivity requires an original one-sample A held-out plan")
    sources = scoring_sources()
    if any(plan.get("sources", {}).get(key) != value for key, value in sources.items()):
        raise ValueError("The primary scoring sources changed after capture freeze")
    if set(plan["packs"]["a-extract"]["models"]) != set(ROLES):
        raise ValueError("Both frozen model roles are required")
    inputs, cells = {}, []
    for split in plan["splits"]:
        captures = {}
        for role in ROLES:
            rows, bindings = load_capture(plan, role, split, root)
            inputs.update(bindings)
            if rows is not None:
                captures[role] = rows
        cell = {"pack": "a-extract", "split": split, "metric": "strict_field_f1",
                "status": "unmeasured", "available_roles": list(captures)}
        if set(captures) == set(ROLES):
            base, tuned = evaluate._paired_rows(captures["base"], captures["round2"])
            strict = {role: [strict_counts(row) for row in values]
                      for role, values in zip(ROLES, (base, tuned), strict=True)}
            primary = {role: evaluate.summarize(values, "extract")
                       for role, values in zip(ROLES, (base, tuned), strict=True)}
            primary_ci = stats.paired_bootstrap([row["counts"] for row in base],
                [row["counts"] for row in tuned], metric=micro, confidence=.95, n_resamples=2000, seed=42)
            strict_ci = stats.paired_bootstrap(strict["base"], strict["round2"], metric=micro,
                                               confidence=.95, n_resamples=2000, seed=42)
            summaries = {}
            for role in ROLES:
                summaries[role] = {"n": len(captures[role]), "strict_field_f1": micro(strict[role]),
                    "counts": {key: sum(row[key] for row in strict[role]) for key in ("tp", "fp", "fn")},
                    **{key: primary[role][key] for key in ("invalid_n", "empty_n", "request_error_n")}}
            cell.update(status="measured", **summaries, comparison={"strict_field_f1": strict_ci},
                        primary={**primary, "comparison": {"field_f1": primary_ci}},
                        disagrees_with_primary=disagreement(primary_ci, strict_ci),
                        paired_ids_sha256=canonical_hash([row["id"] for row in base]))
        cells.append(cell)
    result = {"schema_version": 1, "task": "T78", "reporting_only": True, "selection_use": False,
              "rule": RULE, "metric": "strict_field_f1", "plan_sha256": canonical_hash(plan),
              "plan_ref": {"path": plan_path.relative_to(root).as_posix(), "sha256": sha(plan_path)},
              "clarification_ref": {"path": clarification_path.relative_to(root).as_posix(),
                                    "sha256": sha(clarification_path), "question_id": "Q66",
                                    "answer_sha256": canonical_hash(clarification["answer"])},
              "implementation_sha256": sha(Path(__file__)), "primary_scoring_sources": sources,
              "capture_inputs": inputs, "cells": cells}
    result["sensitivity_sha256"] = canonical_hash(result)
    return result


def check(receipt, *, root=ROOT):
    original = deepcopy(receipt)
    digest = original.pop("sensitivity_sha256", None)
    if canonical_hash(original) != digest:
        raise ValueError("Sensitivity receipt hash changed")
    rebuilt = build(receipt["plan_ref"]["path"], root=root,
                    clarification_path=receipt["clarification_ref"]["path"])
    if receipt != rebuilt:
        raise ValueError("Sensitivity receipt differs from saved captures or reporting implementation")
    return receipt


def write(plan_path, output, *, root=ROOT, clarification_path="evidence/round2/o20-metric-clarification.json"):
    root = Path(root).resolve()
    path = within(root, output)
    if path.suffix != ".json" or not path.is_relative_to(root / "evidence/round2"):
        raise ValueError("Write sensitivity evidence only as JSON under evidence/round2")
    result = build(plan_path, root=root, clarification_path=clarification_path)
    if path.exists():
        if read(path) != result:
            raise ValueError("Refusing to overwrite immutable sensitivity evidence")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(result, handle, indent=2)
            handle.write("\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", dest="plan_path", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--clarification", dest="clarification_path", default="evidence/round2/o20-metric-clarification.json")
    result = write(**vars(parser.parse_args()))
    print(json.dumps({"sensitivity_sha256": result["sensitivity_sha256"],
                      "measured_cells": sum(cell["status"] == "measured" for cell in result["cells"])}))


if __name__ == "__main__":
    main()
