"""A metadata rescore must not silently relabel different service evidence."""
import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.lab03_trackb import revalidate_service as revalidation


def sha(data):
    return hashlib.sha256(data).hexdigest()


@pytest.fixture
def saved(tmp_path, monkeypatch):
    prefix = "evidence/lab03c/base/"
    files = {}
    for name, content in (("manifest.json", b"new manifest"), ("summary.json", b"new summary"),
                          ("cases.jsonl", b"unchanged scored cases")):
        path = tmp_path / prefix / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        files[prefix + name] = sha(content)
    cache = "outputs/lab03c/base/complaint-complaint_us/calls.jsonl"
    (tmp_path / cache).parent.mkdir(parents=True)
    (tmp_path / cache).write_bytes(b"unchanged original calls")
    source = {"run": "base", "variant": "base", "model_note": "Current local metadata",
              "requests_sha256": "a" * 64, "appetite_calls_sha256": None,
              "source_files": files, "call_cache_sha256": {cache: sha(b"unchanged original calls")}}
    content = [{"item": {"item_id": "one", "response": "x", "ground_truth": "x"}},
               {"item": {"item_id": "two", "response": "x", "ground_truth": "y"}}]
    counts = {"total": 2, "passed": 1, "failed": 1, "errored": 0, "skipped": 0}
    part = {"content": content, "dataset_sha256": revalidation.evaluation.digest(content),
            "expected_counts": counts, "local_metric_parity": True}
    prepared = {"lab": "3c", "series_id": "b" * 64, "contract_sha256": "c" * 64,
                "projector_sha256": "d" * 64, "splits": ["test"],
                "runs": {"base": {"source": source, "role": "baseline", "splits": {"test": part}}}}
    old_source = copy.deepcopy(source)
    old_source["model_note"] = "Historical submitted metadata"
    for name in ("manifest.json", "summary.json"):
        old_source["source_files"][prefix + name] = sha(b"old " + name.encode())
    service = {"id": "evalrun_historical", "eval_id": "eval_historical", "status": "completed",
               "model_usage_present": False, "result_counts": copy.deepcopy(counts)}
    old_run = {"source": old_source, "role": "baseline", "split": "test",
               "dataset_sha256": part["dataset_sha256"], "expected_counts": copy.deepcopy(counts),
               "local_metric_parity": True, "verified": True, "service": service}
    series = {"contract_sha256": "e" * 64, "projector_sha256": "d" * 64, "status": "completed",
              "observed_at": "2026-12-11T12:00:00Z", "definitions": {"test": {"id": "eval_historical"}},
              "runs": {"test-base": old_run}}
    historical = {"kind": "saved-ticket-evaluation", "lab": "3c", "active_series": "f" * 64,
                  "series": {"f" * 64: series}}
    path = tmp_path / "evidence/lab03c/foundry-evaluation.json"
    original = json.dumps(historical).encode()
    path.write_bytes(original)
    monkeypatch.setattr(revalidation, "ROOT", tmp_path)
    monkeypatch.setattr(revalidation.evaluation, "prepare", lambda lab, names: copy.deepcopy(prepared))
    monkeypatch.setattr("labs.lab00.run_cloud.enabled", lambda: None)
    def forbidden(*args, **kwargs):
        raise AssertionError("Offline revalidation may not authenticate or execute a service evaluation")
    monkeypatch.setattr(revalidation.evaluation, "execute", forbidden)
    monkeypatch.setattr("azure.identity.AzureCliCredential", forbidden)
    return SimpleNamespace(root=tmp_path, prepared=prepared, historical=historical, series=series,
                           old=old_run, source=source, part=part, path=path, original=original, cache=cache)


def validate(saved):
    return revalidation.validate(saved.prepared, saved.historical,
                                 receipt_path="evidence/lab03c/foundry-evaluation.json",
                                 receipt_sha256=sha(saved.original))


def test_changed_metadata_has_additive_local_receipt_without_rewriting_history(saved):
    result = revalidation.main(["--labs", "3c", "--runs", "base"])[0]
    output = saved.root / "evidence/lab03c/service-revalidation.json"
    assert json.loads(output.read_text()) == result
    assert saved.path.read_bytes() == saved.original
    assert result["historical_receipt"]["sha256"] == sha(saved.original)
    assert result["historical_receipt"]["contract_sha256"] != result["current"]["contract_sha256"]
    checked = result["runs"]["test-base"]
    assert checked["historical_source"] == saved.old["source"]
    assert checked["current_source"] == saved.source
    assert checked["historical_source"]["source_files"] != checked["current_source"]["source_files"]
    assert checked["service_id"] == "evalrun_historical"
    assert checked["definition_id"] == "eval_historical"
    assert result["revalidator"]["sha256"] == sha(Path(revalidation.__file__).read_text(encoding="utf-8").encode())
    assert result["revalidator"]["hash_basis"] == "UTF-8 text with normalized newlines"
    assert (result["additional_cloud_calls"], result["additional_model_calls"], result["authentication_calls"]) == (0, 0, 0)
    assert "Local-only" in result["qualification"] and "not a newly submitted service run" in result["qualification"]


@pytest.mark.parametrize("field", ["projector_sha256", "requests_sha256", "call_cache_sha256", "cases.jsonl"])
def test_changed_projector_requests_cache_or_cases_cannot_reuse_service_result(saved, field):
    if field == "projector_sha256":
        saved.prepared[field] = "0" * 64
    elif field == "call_cache_sha256":
        saved.source[field][saved.cache] = "0" * 64
    elif field == "cases.jsonl":
        saved.source["source_files"]["evidence/lab03c/base/cases.jsonl"] = "0" * 64
    else:
        saved.source[field] = "0" * 64
    with pytest.raises(ValueError, match="changed"):
        validate(saved)


@pytest.mark.parametrize("update_hash", [False, True])
def test_changed_dataset_fails_even_when_totals_are_identical(saved, update_hash):
    saved.part["content"][1]["item"]["response"] = "different but still incorrect"
    if update_hash:
        saved.part["dataset_sha256"] = revalidation.evaluation.digest(saved.part["content"])
    with pytest.raises(ValueError, match="dataset"):
        validate(saved)


@pytest.mark.parametrize("target", ["expected", "service"])
def test_changed_expected_or_service_counts_cannot_reuse_result(saved, target):
    counts = saved.old["expected_counts"] if target == "expected" else saved.old["service"]["result_counts"]
    counts.update(passed=2, failed=0)
    with pytest.raises(ValueError, match="counts changed"):
        validate(saved)


@pytest.mark.parametrize("change", ["incomplete", "unverified", "usage", "definition", "coverage"])
def test_unverified_incomplete_or_unmatched_service_record_fails(saved, change):
    if change == "incomplete":
        saved.old["service"]["status"] = "running"
    elif change == "unverified":
        saved.old["verified"] = False
    elif change == "usage":
        saved.old["service"]["model_usage_present"] = True
    elif change == "definition":
        saved.old["service"]["eval_id"] = "eval_other"
    else:
        saved.series["runs"]["test-omitted"] = copy.deepcopy(saved.old)
    with pytest.raises(ValueError):
        validate(saved)


def test_failed_current_preparation_writes_no_receipt(saved, monkeypatch):
    def stale(*args):
        raise ValueError("Current scoring contract is stale")
    monkeypatch.setattr(revalidation.evaluation, "prepare", stale)
    with pytest.raises(ValueError, match="stale"):
        revalidation.main(["--labs", "3c", "--runs", "base"])
    assert not (saved.root / "evidence/lab03c/service-revalidation.json").exists()
    assert saved.path.read_bytes() == saved.original


@pytest.mark.parametrize("changed", ["cache", "history"])
def test_concurrent_source_edit_is_rejected_before_publication(saved, monkeypatch, changed):
    def prepare(*args):
        path = saved.root / saved.cache if changed == "cache" else saved.path
        path.write_bytes(b"changed during preparation")
        return copy.deepcopy(saved.prepared)
    monkeypatch.setattr(revalidation.evaluation, "prepare", prepare)
    with pytest.raises(ValueError, match="bytes changed"):
        revalidation.main(["--labs", "3c", "--runs", "base"])
    assert not (saved.root / "evidence/lab03c/service-revalidation.json").exists()
