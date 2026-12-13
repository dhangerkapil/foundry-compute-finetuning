"""Offline amendments preserve captures and reject changes beyond F406."""
from copy import deepcopy
import json

import pytest

from fsi_ft.evaluate import canonical_hash, summarize_telemetry
from labs.round2 import describe_validation as d, evaluate, infer
from labs.round2.tests.test_infer import identity, records


@pytest.fixture
def completed(tmp_path):
    pack, key = "a-code", "original-complete"
    directory = tmp_path / "outputs/round2" / pack / "validation" / key
    (directory / "responses").mkdir(parents=True)
    (directory / "pending").mkdir()
    rows = records()
    old_sources = {}
    for kind, filename in d.OLD_MODULES.items():
        path = tmp_path / "evidence/round2/reconciliation" / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((d.ROOT / "evidence/round2/reconciliation" / filename).read_bytes())
        old_sources[kind] = infer.source_hash(path)
    contract = {"schema_version": 1, "pack": pack, "key": key, "split": "val", "variant": "round2",
                "n": 200, "limit": None, "samples_per_item": 1, "sdk_max_retries": 0,
                "implementation_sha256": old_sources, "identity": identity(),
                "options": {"reasoning_effort": "medium", "max_completion_tokens": 4096, "temperature": 1.0},
                "source_sha256": rows[0]["source_sha256"], "records_sha256": canonical_hash(rows),
                "price": {"input_per_million": .07, "output_per_million": .3}}
    def write(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value) + "\n", encoding="utf-8")
    write(directory / "contract.json", contract)
    write(directory / "budget.json", {"fixture": "unchanged original budget"})
    scored, all_samples = [], []
    for i, record in enumerate(rows):
        request = infer.request_contract(record, contract["identity"], contract["options"], 0)
        sha = canonical_hash(request)
        response = {"output": "" if i < 2 else '{"code":"A"}',
                    "error": {"type": "RateLimitError", "status_code": 429} if i == 0 else None,
                    "prompt_tokens": 20, "completion_tokens": 10, "total_tokens": 30,
                    "latency_seconds": .1, "attempts": 1, "sdk_max_retries": 0}
        envelope = {"contract": request, "request_sha256": sha, "response": response,
                    "response_sha256": canonical_hash(response), "captured_at": "fixture-time"}
        write(directory / "responses" / (sha + ".json"), envelope)
        write(directory / "pending" / (sha + ".json"), {"fixture": "original dispatch receipt"})
        sample = {**response, "sample_id": sha, "sample_index": 0, "request_sha256": sha, "captured_at": "fixture-time"}
        row = evaluate.score_samples(record, [sample], "code")
        row["empty"] = not response["output"].strip()  # The old reporting defect only.
        scored.append(row)
        all_samples.append(sample)
    summary = evaluate.summarize(scored, "code")
    summary.pop("request_error_n")
    summary.update(sample_count=200, sample_error_n=1, sample_empty_n=2,
                   telemetry=summarize_telemetry(all_samples, contract["price"]),
                   telemetry_unit="independent requests; two-sample runs use two requests per item")
    result = {"complete": True, "contract": contract, "contract_sha256": canonical_hash(contract),
              "rows": scored, "rows_sha256": canonical_hash(scored), "summary": summary}
    result_path = tmp_path / "evidence/round2" / pack / "validation" / (key + ".json")
    write(result_path, result)
    return tmp_path, pack, key, rows, result_path, directory


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_inspect_corrects_only_empty_counts_without_writing(completed):
    root, pack, key, rows, _, _ = completed
    before = snapshot(root)
    result, _ = d.inspect(pack, key, root=root, records=rows)
    assert result["summary"]["empty_n"] == result["summary"]["sample_empty_n"] == 1
    assert result["summary"]["request_error_n"] == 1
    assert result["summary"]["invalid_n"] == 2 and result["summary"]["first_attempt_n"] == 200
    assert result["descriptive_only"] and not result["selection_eligible"] and result["network_calls"] == 0
    assert snapshot(root) == before


def test_publish_preserves_all_original_bytes_and_is_idempotent(completed):
    root, pack, key, rows, _, _ = completed
    before = snapshot(root)
    output, result = d.publish(pack, key, root=root, records=rows)
    assert (output / "report.md").exists()
    assert all((root / name).read_bytes() == content for name, content in before.items())
    after = snapshot(root)
    assert d.publish(pack, key, root=root, records=rows)[0] == output
    assert snapshot(root) == after


def test_incomplete_original_is_never_resumed_or_scored(completed):
    root, pack, key, rows, path, _ = completed
    value = infer.read(path)
    value["complete"] = False
    path.write_text(json.dumps(value), encoding="utf-8")
    before = snapshot(root)
    with pytest.raises(ValueError, match="original complete"):
        d.publish(pack, key, root=root, records=rows)
    assert snapshot(root) == before


def test_quality_change_is_refused_even_with_rehashed_result(completed):
    root, pack, key, rows, path, _ = completed
    value = infer.read(path)
    value["rows"][2]["correct"] = False
    value["rows_sha256"] = canonical_hash(value["rows"])
    path.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(ValueError, match="other than empty"):
        d.inspect(pack, key, root=root, records=rows)


def test_cached_output_tampering_is_refused(completed):
    root, pack, key, rows, _, directory = completed
    path = next((directory / "responses").glob("*.json"))
    value = infer.read(path)
    value["response"]["output"] = "changed"
    path.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(ValueError, match="Cached response differs"):
        d.inspect(pack, key, root=root, records=rows)
