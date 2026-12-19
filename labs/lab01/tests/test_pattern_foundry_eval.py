"""Saved-answer publication keeps failed cases, source identity and POST safety."""
import copy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.lab01 import foundry_eval as service, evaluate


@pytest.mark.parametrize("pack", service.live.PACKS)
def test_projection_matches_real_schemas_and_keeps_invalid_outputs(pack):
    kind = "extract" if pack.endswith("extract") else "code"
    records = evaluate.load_records(pack, splits=("test", "realistic"))
    for index, record in enumerate(records):
        output = json.dumps(record["gold"]) if index > 1 else "" if index == 0 else "not JSON"
        row = evaluate.score_row({**record, "output": output}, kind)
        if index == 0:
            row["error"] = {"kind": "generated_output_parser_error"}
        item = service.projected_item(row, kind)["item"]
        assert (item["response"] == item["ground_truth"]) is row["correct"]
        assert (item["response"] == service.INVALID) is (index < 2)


def test_projection_does_not_echo_a_tampered_saved_verdict():
    record = evaluate.load_records("a-extract", splits=("test",))[0]
    row = evaluate.score_row({**record, "output": ""}, "extract")
    row["correct"] = True
    with pytest.raises(ValueError, match="Saved correctness"):
        service.projected_item(row, "extract")


def test_projection_preserves_json_number_types_and_rejects_extra_properties():
    row = {"id": "one", "gold": {"value": 1}, "schema": {"type": "object",
        "properties": {"value": {"type": "number"}}, "required": ["value"], "additionalProperties": False}}
    for output, expected in [('{"value":1.0}', False), ('{"value":1,"extra":2}', False), ('{"value":1}', True)]:
        scored = evaluate.score_row({**row, "output": output}, "extract")
        item = service.projected_item(scored, "extract")["item"]
        assert (item["response"] == item["ground_truth"]) is expected


@pytest.fixture
def raw_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(service, "ROOT", tmp_path)
    contract = {"pack": "a-extract", "deployment": "fixture"}
    request = {"messages": [{"role": "user", "content": "one"}]}
    request_hash = service.canonical_hash(request)
    response = {"output": "", "latency_seconds": None, "prompt_tokens": None,
                "completion_tokens": None, "error": {"kind": "generated_output_parser_error"}}
    row = {**response, "id": "one", "request_sha256": request_hash, "captured_at": "2026-12-11T00:00:00Z"}
    directory = tmp_path / "outputs/pattern-evaluation/a-extract/tuned"
    (directory / "responses").mkdir(parents=True)
    (directory / "contract.json").write_text(json.dumps(contract))
    path = directory / "responses" / (request_hash + ".json")
    path.write_text(json.dumps({"contract": request, "response": response, "captured_at": row["captured_at"]}))
    return {"contract": contract, "rows": [row]}, path


def test_raw_error_envelope_is_bound_with_unknown_usage(raw_cache):
    run, path = raw_cache
    result = service.response_index("a-extract", "tuned", run)
    assert result[path.relative_to(service.ROOT).as_posix()] == service.file_hash(path)


def test_reconstruction_is_disclosed_without_changing_envelope_bytes(raw_cache):
    run, path = raw_cache
    envelope = json.loads(path.read_text())
    envelope["reconstruction"] = {"source_log_sha256": "a" * 64, "request_binding": "unit fixture"}
    path.write_text(json.dumps(envelope))
    original = path.read_bytes()
    reconstructions = {}
    service.response_index("a-extract", "tuned", run, reconstructions=reconstructions)
    assert reconstructions == {"one": {"item_id": "one", "request_sha256": run["rows"][0]["request_sha256"],
        "basis_sha256": service.digest(envelope["reconstruction"])}}
    assert path.read_bytes() == original


@pytest.mark.parametrize("field,value", [("output", "selected replacement"), ("latency_seconds", 0), ("error", None), ("captured_at", "changed")])
def test_mutated_scored_answer_cannot_be_published(raw_cache, field, value):
    run, _ = raw_cache
    run["rows"][0][field] = value
    with pytest.raises(ValueError, match="raw response envelope"):
        service.response_index("a-extract", "tuned", run)


def test_replaced_raw_contract_is_refused(raw_cache):
    run, path = raw_cache
    body = json.loads(path.read_text())
    body["contract"]["messages"][0]["content"] = "different"
    path.write_text(json.dumps(body))
    with pytest.raises(ValueError, match="raw response envelope"):
        service.response_index("a-extract", "tuned", run)


def test_invented_error_on_successful_raw_response_is_refused(raw_cache):
    run, path = raw_cache
    body = json.loads(path.read_text())
    body["response"].pop("error")
    path.write_text(json.dumps(body))
    with pytest.raises(ValueError, match="raw response envelope"):
        service.response_index("a-extract", "tuned", run)


def test_missing_raw_answer_cannot_be_replaced_with_scored_answer(raw_cache):
    run, path = raw_cache
    body = json.loads(path.read_text())
    body["response"].pop("output")
    path.write_text(json.dumps(body))
    with pytest.raises(ValueError, match="raw response envelope"):
        service.response_index("a-extract", "tuned", run)


def test_changed_source_after_preparation_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(service, "ROOT", tmp_path)
    source = tmp_path / "source.json"
    source.write_text("original")
    prepared = {"source_files": {"source.json": service.file_hash(source)}, "source_hashes": {}}
    service.verify_prepared(prepared)
    source.write_text("changed")
    with pytest.raises(ValueError, match="Prepared source"):
        service.verify_prepared(prepared)


def test_definition_uses_only_deterministic_exact_match():
    prepared = {"series_id": "a" * 64, "contract_sha256": "b" * 64, "metric": "record_exact_match"}
    value = service.definition_payload("a-extract", "realistic", prepared)
    assert value["testing_criteria"] == [{"type": "string_check", "name": "record_exact_match",
        "input": "{{item.response}}", "reference": "{{item.ground_truth}}", "operation": "eq"}]
    assert value["metadata"]["owner_task"] == "T6"
    assert "model" not in service.canonical(value)


def test_post_journal_refuses_uncertain_retry(tmp_path):
    attempts = []
    def request(*args):
        attempts.append(args)
        raise TimeoutError("response lost after POST")
    with pytest.raises(TimeoutError):
        service.post_once(request, tmp_path, "one", "/evals", {"name": "one"})
    with pytest.raises(RuntimeError, match="uncertain"):
        service.post_once(request, tmp_path, "one", "/evals", {"name": "one"})
    assert len(attempts) == 1


def test_post_journal_reuses_response_and_rejects_payload_change(tmp_path):
    calls = []
    def request(*args):
        calls.append(args)
        return {"id": "eval_one"}
    payload = {"name": "one"}
    assert service.post_once(request, tmp_path, "one", "/evals", payload) == {"id": "eval_one"}
    assert service.post_once(request, tmp_path, "one", "/evals", payload) == {"id": "eval_one"}
    with pytest.raises(ValueError, match="different inputs"):
        service.post_once(request, tmp_path, "one", "/evals", {"name": "two"})
    assert len(calls) == 1


@pytest.fixture
def paired_pack(tmp_path, monkeypatch):
    """Exercise real frozen validation using wholly local simulated responses."""
    original_root = service.ROOT
    pack = "a-extract"
    data = tmp_path / "data/packs" / pack
    folder = tmp_path / "evidence/lab01/trackA"
    frozen = evaluate.verify_pack(pack)
    for relative in service.SOURCE_PATHS:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((original_root / relative).read_bytes())
    for relative in frozen["sha256"]:
        target = (data / relative).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((original_root / "data/packs" / pack / relative).read_bytes())
    records = evaluate.load_records(pack)
    runs = {}
    for key in ("base", "tuned"):
        contract = {"pack": pack, "deployment": "fixture-" + key,
            "model_id": "gpt-oss-20b" if key == "base" else "gpt-oss-20b.ft-fixture",
            "model_version": "1", "base_model_id": "gpt-oss-20b", "base_model_version": "1",
            "serving": "fixture", "incarnation_sha256": "a" * 64, "endpoint_sha256": "b" * 64,
            "options": evaluate.OPTIONS, "frozen_hashes": frozen["sha256"], "taxonomy_hashes": {}}
        directory = tmp_path / "outputs/pattern-evaluation" / pack / key
        (directory / "responses").mkdir(parents=True)
        (directory / "contract.json").write_text(json.dumps(contract))
        rows = []
        for record in records:
            request = {field: contract[field] for field in ("endpoint_sha256", "deployment", "model_id",
                "model_version", "incarnation_sha256", "options")}
            request.update(messages=record["messages"], route="openai/v1")
            request_hash = service.canonical_hash(request)
            failed = key == "tuned" and record["id"].endswith("test-0000")
            response = {"output": "" if failed else json.dumps(record["gold"]),
                "latency_seconds": None if failed else 1,
                "prompt_tokens": None if failed else 10, "completion_tokens": None if failed else 10}
            if failed:
                response["error"] = {"kind": "generated_output_parser_error"}
                response["error_reconstruction"] = {"source_log_sha256": "c" * 64,
                    "request_binding": "Unit test reconstructed failure"}
            timestamp = "2026-12-11T00:00:00Z"
            envelope = {"contract": request, "response": response, "captured_at": timestamp}
            if failed:
                envelope["reconstruction"] = response["error_reconstruction"]
            (directory / "responses" / (request_hash + ".json")).write_text(json.dumps(envelope))
            rows.append(evaluate.score_row({**record, **response,
                "request_sha256": request_hash, "captured_at": timestamp}, "extract"))
        run = {"contract": contract, "kind": "extract", "key": key, "complete": True,
            "rows": rows, "data_sha256": service.canonical_hash(records),
            "scoring_code_sha256": evaluate.SCORING_CODE_SHA256,
            "metrics": {split: {"record_exact_match": sum(r["correct"] for r in rows if r["split"] == split) /
                sum(r["split"] == split for r in rows)} for split in service.SPLITS}}
        (folder / "runs").mkdir(parents=True, exist_ok=True)
        (folder / "runs" / (key + ".json")).write_text(json.dumps(run))
        runs[key] = run
    manifest = {"pack": pack, "fixture": False,
        "runs": {key: {field: run[field] for field in ("contract", "data_sha256", "scoring_code_sha256")}
                 for key, run in runs.items()},
        "training": {"status": "succeeded", "model_id": runs["tuned"]["contract"]["model_id"],
                     "base_model_version": "1"}, "pairing_caveat": "Unit test simulation only"}
    (folder / "manifest.json").write_text(json.dumps(manifest))
    monkeypatch.setattr(service, "ROOT", tmp_path)
    monkeypatch.setattr(service.live, "paths", lambda pack: (data, folder, tmp_path / "private", "fixture"))
    return folder


def test_prepare_binds_complete_frozen_pair_and_failed_denominator(paired_pack):
    prepared = service.prepare("a-extract")
    base = prepared["runs"]["base"]["splits"]
    tuned = prepared["runs"]["tuned"]["splits"]
    assert base["test"]["expected_counts"] == {"total": 300, "passed": 300, "failed": 0, "errored": 0, "skipped": 0}
    assert tuned["test"]["expected_counts"] == {"total": 300, "passed": 299, "failed": 1, "errored": 0, "skipped": 0}
    assert tuned["test"]["model_request_failures"] == 1
    assert tuned["test"]["reconstructed_response_count"] == 1
    assert tuned["test"]["reconstruction_basis_sha256"] == service.digest(tuned["test"]["reconstruction_bases"])
    assert tuned["realistic"]["reconstructed_response_count"] == 0
    assert tuned["realistic"]["expected_counts"]["total"] == 20
    assert all(part["local_metric_parity"] for role in prepared["runs"].values() for part in role["splits"].values())
    assert len(prepared["source_files"]) >= 845


@pytest.mark.parametrize("mutation,match", [("stale", "stale"), ("manifest", "manifest differs"),
    ("partial", "every frozen"), ("training", "Training receipt model"), ("metric", "Projected counts")])
def test_prepare_refuses_inconsistent_evidence(paired_pack, mutation, match):
    target = paired_pack / ("manifest.json" if mutation in {"manifest", "training"} else "runs/tuned.json")
    value = json.loads(target.read_text())
    if mutation == "stale":
        value["scoring_code_sha256"] = "stale"
    elif mutation == "manifest":
        value["runs"]["tuned"]["data_sha256"] = "tampered"
    elif mutation == "partial":
        value["rows"].pop()
    elif mutation == "training":
        value["training"]["model_id"] = "another-model"
    else:
        value["metrics"]["test"]["record_exact_match"] = 1
    target.write_text(json.dumps(value))
    with pytest.raises(ValueError, match=match):
        service.prepare("a-extract")


@pytest.fixture
def service_transport(paired_pack, monkeypatch):
    import azure.identity
    import httpx
    from fsi_ft.config import Settings
    from labs.lab00 import run_cloud
    settings = Settings(project_endpoint="https://fixture.invalid/api/projects/unit-test",
        openai_endpoint="https://fixture.invalid", subscription_id="unit-subscription", tenant_id="unit-tenant",
        resource_group="unit-group", account_name="unit-account", project_name="unit-project", location="unit-region")
    monkeypatch.setattr(Settings, "load", lambda *args: settings)
    monkeypatch.setattr(azure.identity, "AzureCliCredential", lambda **kwargs:
        SimpleNamespace(get_token=lambda *args: SimpleNamespace(token="unit-token")))
    monkeypatch.setattr(run_cloud, "enabled", lambda: None)
    posts, saved = [], {}
    state = {"drift": None}
    def respond(request):
        path = request.url.path.removeprefix("/api/projects/unit-test/openai/v1")
        if request.method == "POST":
            payload = json.loads(request.content)
            posts.append((path, payload))
            if path == "/evals":
                value = {**payload, "id": "eval_" + str(len(posts))}
                saved["/evals/" + value["id"]] = value
            else:
                content = payload["data_source"]["source"]["content"]
                count = sum(row["item"]["response"] == row["item"]["ground_truth"] for row in content)
                value = {**payload, "id": "evalrun_" + str(len(posts)), "eval_id": path.split("/")[2],
                    "status": "completed", "per_model_usage": [],
                    "result_counts": {"total": len(content), "passed": count,
                        "failed": len(content) - count, "errored": 0, "skipped": 0}}
                saved[path + "/" + value["id"]] = value
            return httpx.Response(200, json=value)
        if path == "/evals":
            return httpx.Response(200, json={"data": []})
        value = copy.deepcopy(saved[path])
        if "/runs/" in path:
            if state["drift"] == "counts":
                value["result_counts"]["passed"] += 1
            elif state["drift"] == "source":
                value["data_source"]["source"]["content"][0]["item"]["response"] = "changed"
            elif state["drift"] == "usage":
                value["per_model_usage"] = [{"model_name": "unexpected"}]
            elif state["drift"] == "failed":
                value["status"] = "failed"
        return httpx.Response(200, json=value)
    original_client = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: original_client(transport=httpx.MockTransport(respond), **kwargs))
    return posts, state


def test_execute_checks_real_wire_shape_and_resumes_without_posting(paired_pack, service_transport):
    from fsi_ft.cleanup import read_registry
    posts, _ = service_transport
    prepared = service.prepare("a-extract")
    deadline = (datetime.now(UTC) + timedelta(days=1)).isoformat()
    result = service.execute(prepared, delete_by=deadline)
    assert result["status"] == "completed"
    assert len(result["definitions"]) == 2 and len(result["runs"]) == 4
    assert all(run["verified"] for run in result["runs"].values())
    assert result["runs"]["test-tuned"]["reconstructed_response_count"] == 1
    assert result["runs"]["test-tuned"]["reconstruction_basis_sha256"]
    assert len(posts) == 6
    assert all(payload["name"].startswith("fsi-lab01-") for _, payload in posts)
    assert service.execute(prepared, delete_by=deadline)["status"] == "completed"
    assert len(posts) == 6
    assert len(read_registry(service.ROOT / "evidence/RESOURCES.md")) == 6
    public = (paired_pack / "foundry-evaluation.json").read_text()
    assert "fixture.invalid" not in public and "unit-token" not in public


@pytest.mark.parametrize("drift,match", [("counts", "counts differ"), ("source", "dataset differs"),
                                      ("usage", "model usage"), ("failed", "did not complete")])
def test_execute_refuses_service_drift(paired_pack, service_transport, drift, match):
    _, state = service_transport
    state["drift"] = drift
    with pytest.raises((ValueError, RuntimeError), match=match):
        service.execute(service.prepare("a-extract"), delete_by=(datetime.now(UTC) + timedelta(days=1)).isoformat())
    assert json.loads((paired_pack / "foundry-evaluation.json").read_text())["status"] == "incomplete"
    if drift == "failed":
        receipt = json.loads((paired_pack / "foundry-evaluation.json").read_text())
        assert receipt["runs"]["test-base"]["service"]["status"] == "failed"
