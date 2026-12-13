"""Lossless completed-run packaging with an auditable scorer-source refresh.

Run once through an BuildCoordinator durable job. Active round-2 files are not changed.
"""
from __future__ import annotations

import argparse
import ast
import copy
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace

from fsi_ft.artifacts import read_json, resolve_json, read_bytes, compress_json
from labs.lab00.run_cloud import enabled
from labs.lab01 import evaluate as ev

ROOT = Path(__file__).resolve().parents[1]
PACKAGING = ROOT / "evidence/packaging"


def sha(value):
    return hashlib.sha256(value).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def migrate(baseline: Path):
    enabled()
    receipt_path = PACKAGING / "compression.json"
    if receipt_path.exists():
        receipt = read_json(receipt_path)
        for item in receipt["files"]:
            path = ROOT / item["stored_path"]
            if sha(path.read_bytes()) != item["stored_sha256"] or sha(read_bytes(path)) != item["content_sha256"]:
                raise ValueError("Packaged file changed: " + item["stored_path"])
        if receipt["scoring_source_after"] != ev.SCORING_CODE_SHA256:
            raise ValueError("Evaluator changed after migration; reconcile explicitly")
        return receipt

    # Evaluate in ignored scratch folders first. Do not mutate published files
    # until every value except the named provenance fields is proven equal.
    staged = []
    before_scorers = set()
    locations = ev.locations
    for pack in ev.PACKS:
        data, evidence = locations(pack)
        scratch = ROOT / "outputs/t74/rescore" / pack
        scratch.mkdir(parents=True, exist_ok=True)
        for key in ("base", "tuned", "oss120b", "frontier"):
            logical = evidence / "runs" / (key + ".json")
            relative = logical.relative_to(ROOT).as_posix()
            original = (baseline / relative).read_bytes()
            if read_bytes(logical) != original:
                raise ValueError("Completed evidence changed since baseline: " + relative)
            previous = json.loads(original)
            before_scorers.add(previous["scoring_code_sha256"])
            target = scratch / "runs" / (key + ".json")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(original)
            ev.locations = lambda name, data=data, scratch=scratch: (data, scratch)
            try:
                ev.rescore_run(SimpleNamespace(pack=pack, key=key))
            finally:
                ev.locations = locations
            current = read_json(target)
            comparable = copy.deepcopy(current)
            comparable["scoring_code_sha256"] = previous["scoring_code_sha256"]
            if "rescored_at" in previous:
                comparable["rescored_at"] = previous["rescored_at"]
            else:
                comparable.pop("rescored_at", None)
            if comparable != previous:
                differing = [name for name in previous.keys() | comparable.keys() if previous.get(name) != comparable.get(name)]
                raise ValueError(f"Packaging changed values in {relative}: {differing}")
            # The migration is a source identity change. Preserve the historical
            # rescore timestamp and record this operation separately.
            current = copy.deepcopy(previous)
            current["scoring_code_sha256"] = ev.SCORING_CODE_SHA256
            payload = (json.dumps(current, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            staged.append((logical, original, payload))

    files = []
    mapping = {}
    for logical, original, payload in staged:
        relative = logical.relative_to(ROOT).as_posix()
        historical = PACKAGING / "originals" / (relative + ".gz")
        historical.parent.mkdir(parents=True, exist_ok=True)
        archived = gzip.compress(original, compresslevel=9, mtime=0)
        if historical.exists() and historical.read_bytes() != archived:
            raise ValueError("Historical archive conflicts: " + str(historical))
        historical.write_bytes(archived)
        # All staged current files were verified against the baseline above.
        logical.write_bytes(payload)
        stored = compress_json(logical)
        mapping[relative] = {"current_path": stored.relative_to(ROOT).as_posix(),
                             "historical_path": historical.relative_to(ROOT).as_posix(),
                             "historical_content_sha256": sha(original)}
        files.append({"logical_path": relative, "stored_path": stored.relative_to(ROOT).as_posix(),
                      "content_sha256": sha(payload), "content_bytes": len(payload),
                      "stored_sha256": sha(stored.read_bytes()), "stored_bytes": stored.stat().st_size,
                      "original_path": historical.relative_to(ROOT).as_posix(),
                      "original_content_sha256": sha(original), "original_bytes": len(original),
                      "original_stored_sha256": sha(archived),
                      "value_changes": ["scoring_code_sha256"],
                      "response_prediction_metric_cost_values_unchanged": True})

    for relative in ("evidence/lab00/decision-api-receipts.json",
                     "evidence/lab00/run2/base-responses.json",
                     "evidence/lab00/run2/tuned-responses.json",
                     "evidence/lab00/run2/pre-sdk-audit/tuned-responses.json"):
        logical = ROOT / relative
        original = read_bytes(logical)
        if original != (baseline / relative).read_bytes():
            raise ValueError("Lab0 capture changed since baseline: " + relative)
        stored = compress_json(logical)
        mapping[relative] = {"current_path": stored.relative_to(ROOT).as_posix()}
        files.append({"logical_path": relative, "stored_path": stored.relative_to(ROOT).as_posix(),
                      "content_sha256": sha(original), "content_bytes": len(original),
                      "stored_sha256": sha(stored.read_bytes()), "stored_bytes": stored.stat().st_size,
                      "value_changes": [], "payload_byte_identical": True})

    # Current pack manifests use the new evaluator identity. Historical audit
    # and service receipts stay unchanged, with old raw bytes retained above.
    for pack in ev.PACKS:
        _, evidence = locations(pack)
        manifest = read_json(evidence / "manifest.json")
        for run in manifest["runs"].values():
            run["scoring_code_sha256"] = ev.SCORING_CODE_SHA256
        write(evidence / "manifest.json", manifest)

    receipt = {"schema": 1, "scope": "Completed Lab0/1/2 raw evidence only; active round2 files unchanged",
               "baseline_commit": "6c095cdba64337fbb8fbd6ba60c6c262be41addd",
               "compression": "gzip level9, mtime0; SHA256 content hashes refer to decompressed original bytes",
               "scoring_source_before": sorted(before_scorers), "scoring_source_after": ev.SCORING_CODE_SHA256,
               "scoring_change": "JSON storage reader only; every original value except source identity verified equal by offline rescore",
               "files": files, "path_mapping": mapping,
               "logical_bytes_before": sum(item.get("original_bytes", item["content_bytes"]) for item in files),
               "stored_bytes_after": sum(item["stored_bytes"] for item in files),
               "historical_bytes_preserved": sum(len(gzip.compress(original, compresslevel=9, mtime=0)) for _, original, _ in staged)}
    write(receipt_path, receipt)
    return receipt


def refresh_source(baseline: Path):
    """Refresh only source identity after a verified storage-writer correction."""
    enabled()
    receipt_path = PACKAGING / "compression.json"
    receipt = read_json(receipt_path)
    old_source, new_source = receipt["scoring_source_after"], ev.SCORING_CODE_SHA256
    if old_source == new_source:
        return receipt
    names = {"scalar_leaves", "score_row", "calibrate_gate", "gate_metrics",
             "correct_untuned_lineage", "summarize", "check_pair",
             "validate_frozen_run", "compare_split", "check_training_lineage"}
    def scoring_nodes(path):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        return {node.name: ast.dump(node, include_attributes=False) for node in tree.body
                if isinstance(node, ast.FunctionDef) and node.name in names}
    before = scoring_nodes(baseline / "labs/lab01/evaluate.py")
    after = scoring_nodes(ROOT / "labs/lab01/evaluate.py")
    if before.keys() != names or before != after:
        raise ValueError("Scoring or comparison logic changed; full explicit rescore is required")
    # Statistics are used when rendering paired intervals, not by rescore_run.
    # Refuse a shared implementation change even if these saved rows happen to
    # produce the same values under it.
    for relative in ("harness/fsi_ft/evaluate.py", "harness/fsi_ft/stats.py"):
        if ((baseline / relative).read_text(encoding="utf-8")
                != (ROOT / relative).read_text(encoding="utf-8")):
            raise ValueError("Shared scoring or statistics source changed; full explicit rescore is required")
    staged = []
    scratch_parent = ROOT / "outputs/t74/source-refresh"
    if not scratch_parent.resolve().is_relative_to((ROOT / "outputs").absolute()):
        raise ValueError("Source-refresh scratch folder escaped the repository outputs")
    scratch_parent.mkdir(parents=True, exist_ok=True)
    locations = ev.locations
    expected_paths = {(locations(pack)[1] / "runs" / (key + ".json")).relative_to(ROOT).as_posix()
                      for pack in ev.PACKS for key in ("base", "tuned", "oss120b", "frontier")}
    recorded_paths = [item["logical_path"] for item in receipt["files"] if "original_path" in item]
    if len(recorded_paths) != len(expected_paths) or set(recorded_paths) != expected_paths:
        raise ValueError("Refresh requires each completed pattern run exactly once")
    with tempfile.TemporaryDirectory(prefix="verify-", dir=scratch_parent) as scratch_name:
        for item in receipt["files"]:
            if "original_path" not in item:
                continue
            path = ROOT / item["stored_path"]
            if sha(path.read_bytes()) != item["stored_sha256"]:
                raise ValueError("Current run changed outside packaging")
            value = read_json(path)
            if value["scoring_code_sha256"] != old_source:
                raise ValueError("Current scorer provenance differs from packaging receipt")
            pack = value["contract"]["pack"]
            logical = ROOT / item["logical_path"]
            key = logical.stem
            if pack not in ev.PACKS or key not in {"base", "tuned", "oss120b", "frontier"}:
                raise ValueError("Refresh requires a known completed pattern run")
            data, evidence = locations(pack)
            if logical.resolve() != (evidence / "runs" / (key + ".json")).resolve():
                raise ValueError("Refresh run path differs from its recorded pack")
            scratch = Path(scratch_name) / pack
            target = scratch / "runs" / (key + ".json")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(read_bytes(path))
            ev.locations = lambda name, data=data, scratch=scratch: (data, scratch)
            try:
                ev.rescore_run(SimpleNamespace(pack=pack, key=key))
            finally:
                ev.locations = locations
            rescored = read_json(target)
            comparable = copy.deepcopy(rescored)
            comparable["scoring_code_sha256"] = old_source
            if "rescored_at" in value:
                comparable["rescored_at"] = value["rescored_at"]
            else:
                comparable.pop("rescored_at", None)
            if comparable != value:
                differing = [name for name in value.keys() | comparable.keys()
                             if value.get(name) != comparable.get(name)]
                raise ValueError(f"Source refresh changed values in {item['logical_path']}: {differing}")
            value["scoring_code_sha256"] = new_source
            payload = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            staged.append((item, payload))
    manifests = []
    for pack in ev.PACKS:
        _, evidence = ev.locations(pack)
        manifest = read_json(evidence / "manifest.json")
        for run in manifest["runs"].values():
            if run["scoring_code_sha256"] != old_source:
                raise ValueError("Current manifest source changed outside packaging")
            run["scoring_code_sha256"] = new_source
        manifests.append((evidence / "manifest.json", manifest))
    # Every run and manifest has passed before any published byte is changed.
    for item, payload in staged:
        logical = ROOT / item["logical_path"]
        logical.write_bytes(payload)
        stored = compress_json(logical, replace_existing=True)
        item.update(content_sha256=sha(payload), content_bytes=len(payload),
                    stored_sha256=sha(stored.read_bytes()), stored_bytes=stored.stat().st_size)
    for path, manifest in manifests:
        write(path, manifest)
    receipt.setdefault("storage_source_refreshes", []).append({
        "before": old_source, "after": new_source,
        "reason": "Allow explicit atomic replacement when rerunning a completed compressed run",
        "scoring_functions_ast_identical_to_baseline": sorted(names),
        "shared_scoring_sources_identical_to_baseline": True,
        "dry_rescored_runs": len(staged),
        "response_prediction_metric_cost_values_unchanged": True,
        "original_archives_changed": False})
    receipt["scoring_source_after"] = new_source
    receipt["stored_bytes_after"] = sum(item["stored_bytes"] for item in receipt["files"])
    write(receipt_path, receipt)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--refresh-source", action="store_true")
    args = parser.parse_args()
    result = (refresh_source if args.refresh_source else migrate)(args.baseline.resolve())
    print(json.dumps({key: result[key] for key in ("logical_bytes_before", "stored_bytes_after", "historical_bytes_preserved")}), flush=True)
