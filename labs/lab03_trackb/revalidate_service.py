"""Bind current local evidence to unchanged historical service datasets.

This utility calls only foundry_eval.prepare(), never execute(). It leaves the
historical receipt untouched and writes a separate local verification receipt.
Matching saved data and counts do not establish current service availability,
rerun the service, or submit the current contract to Microsoft Foundry.

Source: the historical evidence/lab03c and lab03d/foundry-evaluation.json
receipts, and the saved-response projection in labs/lab03_trackb/foundry_eval.py.
"""
from __future__ import annotations

import argparse
import copy
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
import re

from . import foundry_eval as evaluation

ROOT = evaluation.ROOT
COUNT_KEYS = {"total", "passed", "failed", "errored", "skipped"}
QUALIFICATION = (
    "Local-only revalidation of unchanged saved datasets against historical "
    "completed service results. No authentication, service request, model call "
    "or new evaluation occurred. Historical service source fields and IDs are "
    "preserved. Current manifest, summary and contract hashes describe the "
    "local rescore, not a newly submitted service run. Service availability "
    "and current portal state were not checked."
)


def _equal(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label} changed; historical service evidence cannot be rebound")


def _sha(value, label):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError(f"Missing or invalid {label}")
    return value


def _counts(value, label):
    if (not isinstance(value, dict) or set(value) != COUNT_KEYS
            or any(type(n) is not int or n < 0 for n in value.values())
            or value["total"] <= 0 or value["errored"] or value["skipped"]
            or value["passed"] + value["failed"] != value["total"]):
        raise ValueError(f"Invalid {label}; complete error-free counts are required")
    return value


def validate(prepared: dict, historical: dict, *, receipt_path: str, receipt_sha256: str) -> dict:
    """Compare freshly prepared local data with one completed historical series."""
    lab = prepared["lab"]
    if lab not in {"3c", "3d"}:
        raise ValueError("Only Track B labs are supported")
    if historical.get("kind") != "saved-ticket-evaluation" or historical.get("lab") != lab:
        raise ValueError("Historical receipt belongs to a different operation")
    series_id = _sha(historical.get("active_series"), "historical series identity")
    series = historical.get("series", {}).get(series_id, {})
    if series.get("status") != "completed":
        raise ValueError("Historical evaluation series is not completed")
    projector = _sha(prepared.get("projector_sha256"), "current projector hash")
    _equal(projector, series.get("projector_sha256"), "Projector")
    splits = prepared.get("splits", [])
    if not splits or len(set(splits)) != len(splits):
        raise ValueError("Current splits must be nonempty and unique")
    _equal(set(splits), set(series.get("definitions", {})), "Evaluated splits")
    runs = prepared.get("runs", {})
    if not runs:
        raise ValueError("No current runs were prepared")
    expected_keys = {f"{split}-{name}" for split in splits for name in runs}
    _equal(expected_keys, set(series.get("runs", {})), "Evaluated run coverage")
    checks = {}
    for name, current in runs.items():
        evaluation.report.safe_name(name)
        _equal(set(current.get("splits", {})), set(splits), "Run split coverage")
        source = current["source"]
        _equal(source.get("run"), name, "Source run identity")
        prefix = f"evidence/lab0{lab}/{name}/"
        source_paths = {prefix + file for file in ("manifest.json", "cases.jsonl", "summary.json")}
        _equal(set(source.get("source_files", {})), source_paths, "Source file coverage")
        if not source.get("call_cache_sha256"):
            raise ValueError("Saved call cache hashes are required")
        _sha(source.get("requests_sha256"), "request hash")
        if lab == "3d":
            _sha(source.get("appetite_calls_sha256"), "appetite call hash")
        for value in (*source["source_files"].values(), *source["call_cache_sha256"].values()):
            _sha(value, "source/cache hash")
        for split, part in current["splits"].items():
            key = f"{split}-{name}"
            old = series["runs"][key]
            if old.get("verified") is not True or old.get("local_metric_parity") is not True:
                raise ValueError("Historical service run lacks verified local metric parity")
            _equal(old.get("split"), split, "Historical split")
            _equal(old.get("role"), current.get("role"), "Run role")
            old_source = old.get("source", {})
            for field in ("run", "variant", "requests_sha256", "appetite_calls_sha256", "call_cache_sha256"):
                _equal(source.get(field), old_source.get(field), f"Source {field}")
            _equal(set(old_source.get("source_files", {})), source_paths, "Historical source coverage")
            # Metadata byte hashes may change. Scored case bytes may not.
            _equal(source["source_files"][prefix + "cases.jsonl"],
                   old_source["source_files"][prefix + "cases.jsonl"], "Scored cases")
            dataset_hash = evaluation.digest(part["content"])
            _equal(dataset_hash, part.get("dataset_sha256"), "Prepared dataset digest")
            _equal(dataset_hash, old.get("dataset_sha256"), "Historical dataset")
            counts = _counts(part.get("expected_counts"), "current expected counts")
            _equal(counts, _counts(old.get("expected_counts"), "historical expected counts"), "Expected counts")
            if part.get("local_metric_parity") is not True:
                raise ValueError("Current preparation lacks local metric parity")
            passed = sum(item["item"]["response"] == item["item"]["ground_truth"] for item in part["content"])
            _equal((len(part["content"]), passed), (counts["total"], counts["passed"]), "Prepared dataset counts")
            service = old.get("service", {})
            if service.get("status") != "completed" or service.get("model_usage_present") is not False:
                raise ValueError("Historical service run must be completed without model usage")
            service_id, definition_id = service.get("id"), service.get("eval_id")
            if not isinstance(service_id, str) or not re.fullmatch(r"evalrun_[A-Za-z0-9_-]+", service_id):
                raise ValueError("Historical service run ID is invalid")
            if not isinstance(definition_id, str) or not re.fullmatch(r"eval_[A-Za-z0-9_-]+", definition_id):
                raise ValueError("Historical definition ID is invalid")
            _equal(definition_id, series["definitions"][split].get("id"), "Service definition")
            service_counts = _counts(service.get("result_counts"), "historical service counts")
            _equal(counts, service_counts, "Service counts")
            checks[key] = {
                "historical_source": copy.deepcopy(old_source), "current_source": copy.deepcopy(source),
                "dataset_sha256": dataset_hash, "expected_counts": copy.deepcopy(counts),
                "service_counts": copy.deepcopy(service_counts), "service_id": service_id,
                "definition_id": definition_id, "verified_locally": True,
            }
    return {
        "kind": "local-service-revalidation", "lab": lab, "at": datetime.now(UTC).isoformat(),
        "status": "passed locally against historical completed service results", "qualification": QUALIFICATION,
        "historical_receipt": {"path": receipt_path, "sha256": _sha(receipt_sha256, "historical receipt hash"),
                               "series_id": series_id, "contract_sha256": _sha(series.get("contract_sha256"), "historical contract hash"),
                               "observed_at": series.get("observed_at")},
        "current": {"series_id": _sha(prepared.get("series_id"), "current series identity"),
                    "contract_sha256": _sha(prepared.get("contract_sha256"), "current contract hash"),
                    "projector_sha256": projector},
        "runs": checks, "service_runs_checked": len(checks),
        "saved_rows_checked": sum(item["expected_counts"]["total"] for item in checks.values()),
        "additional_cloud_calls": 0, "additional_model_calls": 0, "authentication_calls": 0,
        "historical_receipt_unchanged": True,
        "revalidator": {"path": "labs/lab03_trackb/revalidate_service.py",
                        "sha256": hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest(),
                        "hash_basis": "UTF-8 text with normalized newlines"},
    }


def build_receipt(lab: str, names: list[str]) -> dict:
    """Prepare locally, validate equality, then recheck bytes for concurrent edits."""
    receipt_path = ROOT / "evidence" / f"lab0{lab}" / "foundry-evaluation.json"
    historical_bytes = receipt_path.read_bytes()
    prepared = evaluation.prepare(lab, names)
    result = validate(prepared, json.loads(historical_bytes),
                      receipt_path=receipt_path.relative_to(ROOT).as_posix(),
                      receipt_sha256=hashlib.sha256(historical_bytes).hexdigest())
    for item in result["runs"].values():
        source = item["current_source"]
        for relative, expected in {**source["source_files"], **source["call_cache_sha256"]}.items():
            path = (ROOT / relative).resolve()
            if not path.is_relative_to(ROOT.resolve()):
                raise ValueError("Source path escaped the repository")
            _equal(hashlib.sha256(path.read_bytes()).hexdigest(), expected, "Current source bytes")
    _equal(receipt_path.read_bytes(), historical_bytes, "Historical receipt bytes")
    return result


def main(argv=None):
    from labs.lab00.run_cloud import enabled
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labs", nargs="+", choices=("3c", "3d"), default=["3c", "3d"])
    parser.add_argument("--runs", nargs="+", default=["base", "base-repeat"])
    args = parser.parse_args(argv)
    if len(set(args.labs)) != len(args.labs):
        parser.error("labs must be unique")
    # Validate all requested labs before publishing any additive receipt.
    results = [build_receipt(lab, args.runs) for lab in args.labs]
    for result in results:
        enabled()
        path = ROOT / "evidence" / f"lab0{result['lab']}" / "service-revalidation.json"
        path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps([{key: result[key] for key in ("lab", "status", "service_runs_checked", "saved_rows_checked",
                                                    "additional_cloud_calls")} for result in results], indent=2))
    return results


if __name__ == "__main__":
    main()
