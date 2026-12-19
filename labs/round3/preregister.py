"""Freeze T83 design from training/validation artifacts only, before training.

No held-out dataset is opened. Existing T82 validation captures establish the
control labels; they do not replace the matched base captures for evaluation.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from statistics import fmean
import subprocess

from labs.lab00.run_cloud import save, stamp

ROOT = Path(__file__).resolve().parents[2]
PACKS = ("a-extract", "a-code", "b-extract", "b-code")
FILES = ("train.jsonl", "val.jsonl", "train.meta.jsonl", "val.meta.jsonl", "manifest.json")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(root=ROOT):
    inputs, baselines = {}, {}
    for pack in PACKS:
        folder = root / "data/packs" / pack / "round3"
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        hashes = {name: sha(folder / name) for name in FILES}
        if manifest["generator_version"] != "1.7.8":
            raise ValueError("Review a new registration before changing generator version")
        if any(hashes[name] != expected for name, expected in manifest["sha256"].items()):
            raise ValueError("Training/validation bytes differ from their manifest")
        inputs[pack] = {"hashes": hashes, "generator_version": manifest["generator_version"],
                        "sizes": manifest["sizes"], "subtask_counts": manifest["subtask_counts"]}
        path = root / "evidence/round3/base" / (pack + "-val.json")
        base = json.loads(path.read_text(encoding="utf-8"))
        if base["build"]["val_jsonl_sha256"] != hashes["val.jsonl"]:
            raise ValueError("Base validation was not rescored against the frozen split")
        rows = base["per_item"]
        if len({r["id"] for r in rows}) != len(rows):
            raise ValueError("Duplicate base-validation observation")
        metrics = ["record_exact", "field_f1"] if pack.endswith("extract") else ["code_exact", "code_set_f1"]
        groups = {}
        for subtask, total in manifest["subtask_counts"]["val"].items():
            sample = [r for r in rows if r["subtask"] == subtask]
            if not sample:
                raise ValueError("A subtask has no base-validation evidence")
            missing = total - len(sample)
            if missing < 0:
                raise ValueError("Extra base-validation observations")
            values = {}
            for metric in metrics:
                value = fmean(r[metric] for r in sample)
                low = sum(r[metric] for r in sample) / total
                high = (sum(r[metric] for r in sample) + missing) / total
                if low < .90 <= high:
                    raise ValueError("Missing validation outputs could change the control label")
                values[metric] = {"value": value, "n": len(sample), "planned_n": total,
                    "missing_n": missing, "full_split_possible_mean": [low, high],
                    "designation": "control: no gain expected" if value >= .90 else "gain target"}
            groups[subtask] = values
        baselines[pack] = {"path": path.relative_to(root).as_posix(), "sha256": sha(path),
            "options": base["options"], "serving": base["serving"], "items": len(rows),
            "unmatched": base.get("rescored", {}).get("unmatched", []),
            "overall": base["overall"], "subtasks": groups}
    return {
        "schema_version": 1, "task": "T83", "created_at": stamp(),
        "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
        "model": "gpt-oss-20b", "training_type": "global", "learning_rate_multiplier": .3,
        "epochs": [1, 2, 3], "inputs": inputs,
        "request_options": {pack: {"reasoning_effort": "medium" if pack.endswith("extract") else "high",
            "max_completion_tokens": 8192, "temperature": 1} for pack in PACKS},
        "request_options_basis": "T78 selected a-extract medium and b-code high; carry by pattern to b-extract/a-code. No inference-setting search in this round.",
        "baseline_design_evidence": baselines,
        "baseline_design_limit": "T82 validation used 16384 tokens/default effort, different from T83 matched evaluation. Ten corrected b-code inputs have no cached answer; each possible full-split score remains below 0.90. Missing items are unmeasured, never wrong or guessed. Control labels stay fixed even if later matched base results differ.",
        "co_primary_metrics": {"extraction": ["record_exact", "field_f1"], "coding": ["code_exact", "code_set_f1"]},
        "metric_definitions": {
            "record_exact": "Whole output equals gold with unordered list multisets; extraction straight-through correctness ceiling, distinct from a deployable acceptance gate.",
            "field_f1": "Mean per-case F1 over path/leaf multisets including grounding. Parsed schema-invalid output retains field credit; strict schema-valid sensitivity also reported.",
            "code_exact": "Accuracy of the entire unordered code set; ordinary accuracy for single-label MCC.",
            "code_set_f1": "Mean per-case set F1; co-primary for all multi-label subtasks, supplemental for single-label MCC.",
            "primary_accuracy": "First-code accuracy, diagnostic only; ordering is not a primary criterion for unordered labels."},
        "control_rule": "Per-subtask, per-co-primary metric: base validation >=0.90 is control: no gain expected; lower is gain target. Mixed extraction subtasks retain a record-exact target and a field-F1 control. Never remove controls or alter realistic packets to reduce base scores.",
        "selection": {"split": "round3/val", "n_per_pack": 300,
            "candidate_grid": "independent jobs for 1, 2, 3 epochs at LR0.3, all four packs",
            "invalid_gate": "first-answer invalid rate strictly below 0.01 (at most 2/300); errors, empty finals and schema-invalid outputs count",
            "ranking": "Among eligible candidates, point-best record_exact (extraction) or code_exact (coding), then field_f1 or code_set_f1. Choose fewest epochs among candidates whose paired95% difference versus this point-best includes zero on BOTH co-primary metrics. Then higher primary, higher second metric, lower LR, candidate ID.",
            "fallback": {"learning_rate_multiplier": .1, "epochs": [1, 2, 3],
                "trigger": "Only for a pack where every LR0.3 candidate fails the invalid-output gate. Cost and commit an amendment before those admissions; never use held-out results. This is T78's deferred fallback.",
                "if_all_fail": "No qualified model. Preserve all runs; ask lead for explicitly exploratory measurement without calling the defect fixed."},
            "held_out_unlock": "Only after complete validation selection, per-role validation acceptance calibration and committed evaluation freeze."},
        "evaluation": {"splits": ["sealed-v3", "frozen-round1-test"],
            "roles": ["base-managed", "round1-historical", "round2-where-trained", "round3-selected", "gpt-oss-120b", "frontier"],
            "round2_absent": ["a-code", "b-extract"],
            "comparators": "R2 a-extract/b-code use T78 selected artifacts. Missing R2 models remain 'not run' pending lead disposition; no surrogate is labelled round2.",
            "pairing": "Same case IDs, prompts, schemas and request options for every role within a split/pack. Fresh matched base required; T82 control-design run cannot substitute.",
            "held_out_readers": "Evaluation code only; no held-out inputs available to selection, generator or training code.",
            "attempts": "First final answer; max_retries=0; no reasoning-to-final substitution; unresolved dispatch intent blocks replay. Two independently journalled samples only for predeclared agreement calibration/gate. Sample1 supplies primary metrics.",
            "statistics": {"confidence": .95, "resamples": 2000, "seed": 42, "unit": "case/packet, not fields or documents",
                "scope": "per pack and every subtask; tuned-minus-base paired percentile bootstrap; nominal descriptive intervals, not multiplicity-adjusted",
                "claim": "Improvement only if lower limit >0; regression if upper limit <0; otherwise no significant difference. Report both co-primary outcomes; mixed signs are mixed, never a blanket gain."},
            "serving_caveat": "Untuned Managed Compute and tuned serverless; weight/runtime identity UNVERIFIED. This compares served models, not a causal isolation of fine-tuning."},
        "workflow": {"labs": ["3A", "3B", "3C", "3D"],
            "stages": ["ingest", "extract", "deterministic rules", "code", "review queue"],
            "business_metrics": ["end-to-end correct-case rate", "straight-through at fixed empirical precision 0.99", "escalation recall", "review minutes", "cost per accepted correct case"],
            "acceptance": "Freeze two-sample agreement gates separately per workflow/role on round3 validation before evaluation. Both outputs schema-valid, canonical full JSON agreement, no UNKNOWN/null, rules allow release, no escalation flag. If accepted validation subset has empirical precision <0.99 or is empty, accept none. No held-out threshold fitting. Report held-out precision and sample size without a population guarantee.",
            "safety": "Rules stay deterministic and every required escalation survives. Routing assists a human; no money movement, credit, coverage or payment decisions."},
        "reporting": "Every candidate and request failure preserved; rounds1/2/3 side by side with set/schema/settings labels. Sealed-v3 beside frozen synthetic result, composition deviations cited. No comparison of scores across different schemas as if they were paired.",
        "source_bindings": {"labs/round3/score.py": sha(root / "labs/round3/score.py"),
            "evidence/round2/recipe.json": sha(root / "evidence/round2/recipe.json"),
            "evidence/round2/o20-a-extract-selection.json": sha(root / "evidence/round2/o20-a-extract-selection.json"),
            "evidence/round2/o20-b-code-selection.json": sha(root / "evidence/round2/o20-b-code-selection.json")},
        "status": "pre-training registration; no round3 result claimed"}


def main():
    destination = ROOT / "evidence/round3/preregistration.json"
    if destination.exists():
        raise SystemExit("Registration already exists; preserve it and use a reviewed amendment")
    result = build()
    save(destination, result)
    print(json.dumps({"path": destination.relative_to(ROOT).as_posix(), "sha256": sha(destination),
                      "baseline_items": sum(x["items"] for x in result["baseline_design_evidence"].values())}))


if __name__ == "__main__":
    main()
