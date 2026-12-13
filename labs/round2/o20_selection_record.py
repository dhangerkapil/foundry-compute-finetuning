"""Annotate the combined O20 selection for Q66 without changing its scorer.

This report-bundle receipt is not a host or capture admission. Those continue
to use the unchanged, independently frozen per-pack scoped_select receipts.
Only the existing validation selector runs here; no held-out set is opened.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from . import infer, run, scoped_select

ANNOTATION_FIELDS = {"metric_clarification", "core_selection_sha256", "record_kind",
                     "annotation_scope", "record_implementation_sha256"}
RECORD_KIND = "combined_selection_with_metric_clarification"
SCOPE = ("Report-bundle annotation only. The original validation ranking, chosen models and primary scorer "
         "are unchanged. Host and capture admission use the independent, unannotated per-pack receipts.")


def clarification(root, path, sha256):
    value, binding = scoped_select._bound(root, path, sha256)
    answer = value.get("answer")
    if (value.get("id") != "Q66" or value.get("task") != "T78"
            or value.get("status") != "answered" or value.get("answered_by") != "copilot"
            or not isinstance(answer, str) or not answer.startswith("Confirmed.")
            or "It does not change the frozen pre-registered field F1 scorer." not in answer
            or "never used for selection" not in answer):
        raise ValueError("The answered Q66 authority must preserve the primary scorer and exclude sensitivity from selection")
    return {**binding, "question_id": "Q66", "related_question_id": "Q64",
            "answered_by": "copilot", "answer_sha256": canonical_hash(answer),
            "primary_scorer": "unchanged pre-registered field F1 and coding accuracy",
            "record_metrics": "invalid or empty outputs count as wrong for exact match, correctness and business metrics",
            "strict_sensitivity": "secondary strict field F1 with paired 95% interval; schema-invalid records earn zero field credit; never used for selection",
            "rates": "report first-attempt invalid and empty rates beside base and tuned results",
            "changes_selection": False}


def annotate(core, note):
    if (core.get("status") != "selected_for_measurement"
            or core.get("packs") != list(run.PILOTS) or set(core.get("tracks", {})) != {"a", "b"}):
        raise ValueError("The combined report record requires complete A and B selections")
    original = deepcopy(core)
    core_sha = original.pop("selection_sha256")
    if canonical_hash(original) != core_sha:
        raise ValueError("The core validation selection hash is invalid")
    record = {**original, "core_selection_sha256": core_sha,
              "metric_clarification": note, "record_kind": RECORD_KIND,
              "annotation_scope": SCOPE, "record_implementation_sha256": hash_file(Path(__file__))}
    record["selection_sha256"] = canonical_hash(record)
    return record


def build(*, metric_clarification, metric_clarification_sha256, root=run.ROOT, **selection_options):
    root = Path(root).resolve()
    if any(key in selection_options for key in ("packs", "preview", "resamples")):
        raise ValueError("The report wrapper preserves the default two-pack, 2000-resample selector")
    note = clarification(root, metric_clarification, metric_clarification_sha256)
    core = scoped_select.build(root=root, **selection_options)
    return annotate(core, note)


def check(receipt, *, root=run.ROOT):
    """Rebuild the core on validation and validate the independently bound Q66."""
    root = Path(root).resolve()
    value = deepcopy(receipt)
    full_sha = value.pop("selection_sha256", None)
    if canonical_hash(value) != full_sha:
        raise ValueError("Combined selection record hash changed")
    if (value.get("record_kind") != RECORD_KIND or value.get("annotation_scope") != SCOPE
            or value.get("record_implementation_sha256") != hash_file(Path(__file__))):
        raise ValueError("Combined receipt annotation scope or implementation changed")
    bound = value["metric_clarification"]
    note = clarification(root, bound["path"], bound["sha256"])
    if note != bound:
        raise ValueError("Metric clarification differs from its recorded Q66 authority")
    core = {key: item for key, item in value.items() if key not in ANNOTATION_FIELDS}
    core["selection_sha256"] = value["core_selection_sha256"]
    scoped_select.check(core, root=root)
    if receipt != annotate(core, note):
        raise ValueError("Annotated receipt differs from its unchanged core validation selection")
    return receipt


def write(**kwargs):
    record = build(**kwargs)
    root = Path(kwargs.get("root", run.ROOT)).resolve()
    path = root / "evidence/round2/o20-selection.json"
    if path.exists():
        if run.read(path) != record:
            raise ValueError("Refusing to overwrite immutable combined O20 selection")
    else:
        infer.write_once(path, record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metric-clarification", default="evidence/round2/o20-metric-clarification.json")
    parser.add_argument("--metric-clarification-sha256", required=True)
    parser.add_argument("--a3-not-evaluated")
    parser.add_argument("--a3-disposition-sha256")
    parser.add_argument("--failed-a-approval")
    parser.add_argument("--failed-a-approval-sha256")
    record = write(**vars(parser.parse_args()))
    print(json.dumps({"status": record["status"], "record_kind": record["record_kind"],
                      "core_selection_sha256": record["core_selection_sha256"],
                      "selection_sha256": record["selection_sha256"],
                      "selected": {key: value["candidate_id"] for key, value in record["tracks"].items()}}), flush=True)


if __name__ == "__main__":
    main()
