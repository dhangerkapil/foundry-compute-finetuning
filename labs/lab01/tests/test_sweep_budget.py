"""Offline admission checks for the original GPU lifetime and frozen requests."""
from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.lab01 import batch, evaluate
from labs.lab03_common import run as workflow_run, workflow


@pytest.fixture
def sweep_fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(batch, "ROOT", tmp_path)
    now = datetime(2026, 12, 11, 11, tzinfo=UTC)
    cfg = SimpleNamespace(account_resource_id="private-resource", openai_endpoint="https://private.invalid",
        project_endpoint="https://private-project.invalid", subscription_id="private-subscription",
        tenant_id="private-tenant", resource_group="private-group", account_name="private-account",
        project_name="private-project")
    receipt = {"name": "fsi-lab01-base-fixture", "status": "ready",
        "account_sha256": hashlib.sha256(cfg.account_resource_id.encode()).hexdigest(),
        "created_at": (now - timedelta(minutes=10)).isoformat(),
        "create_requested_at": (now - timedelta(minutes=10)).isoformat(),
        "accepted_at": (now - timedelta(minutes=9)).isoformat(), "request": {"fixture": True},
        "updated_at": now.isoformat(), "delete_by": (now + timedelta(hours=1)).isoformat()}
    path = tmp_path / "outputs/base.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(receipt), encoding="utf-8")
    manifest = {"sha256": {"fixture": "frozen"}, "taxonomies": {}}
    monkeypatch.setattr(evaluate, "verify_pack", lambda _: manifest)

    def rows(pack, splits=("val", "test", "realistic"), *, sweep=False):
        return [{"id": str(i), "messages": [{"role": "user", "content": pack + ":" + str(i)}]}
                for i in (range(10, 19) if sweep else range(2))]

    monkeypatch.setattr(evaluate, "load_records", rows)
    incarnation = canonical_hash(evaluate.receipt_identity(receipt, receipt["name"]))

    def response_path(pack, record):
        request = evaluate.request_contract(record, endpoint=cfg.openai_endpoint, deployment=receipt["name"],
            model_id="gpt-oss-20b", model_version="10", incarnation=incarnation, options=evaluate.OPTIONS)
        path = tmp_path / "outputs/pattern-evaluation" / pack / "base/responses" / (canonical_hash(request) + ".json")
        return path, request

    def cache(pack, record, latency=4):
        target, request = response_path(pack, record)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({"contract": request,
            "response": {"output": "{}", "latency_seconds": latency}}), encoding="utf-8")
        return target

    for pack in ("a-code", "b-code"):
        local = tmp_path / "outputs/pattern-evaluation" / pack / "base"
        local.mkdir(parents=True)
        contract = {"pack": pack, "deployment": receipt["name"], "model_id": "gpt-oss-20b",
            "model_version": "10", "base_model_id": "gpt-oss-20b", "base_model_version": "10",
            "serving": "managed", "incarnation_sha256": incarnation,
            "endpoint_sha256": canonical_hash(cfg.openai_endpoint), "options": evaluate.OPTIONS,
            "frozen_hashes": manifest["sha256"], "taxonomy_hashes": {}}
        (local / "contract.json").write_text(json.dumps(contract), encoding="utf-8")
        for i, record in enumerate(rows(pack)):
            cache(pack, record, latency=(4, 12)[i])
    configs = {lab: {"name": "lab0" + lab, "subtask": lab,
                    "extract_prompt": lab + " extract", "code_prompt": lab + " code"}
               for lab in ("3a", "3b")}
    monkeypatch.setattr(workflow_run, "lab_config", configs.__getitem__)
    monkeypatch.setattr(workflow_run, "frozen_files", lambda *_: {"fixture": "frozen-workflow"})

    def workflow_cases(subtask, split):
        count = 100 if split == "test" else {"3a": 9, "3b": 6}[subtask]
        return [{"id": subtask + split + str(i), "input": subtask + split + "input" + str(i)}
                for i in range(count)]

    monkeypatch.setattr(workflow, "load_cases", workflow_cases)
    handoff = {"deployment": receipt["name"], "incarnation": evaluate.receipt_identity(receipt, receipt["name"]),
               "delete_by": receipt["delete_by"], "workflows": {}}
    workflow_paths = {}
    for lab, cfg_lab in configs.items():
        calls = []
        for split in ("test", "realistic"):
            for case in workflow_cases(lab, split):
                for step in ("extract", "code"):
                    messages = [{"role": "system", "content": cfg_lab[step + "_prompt"]},
                                {"role": "user", "content": case["input"]}]
                    calls.append({"id": case["id"], "step": step, "deployment": receipt["name"],
                        "output": "{}", "error": None, "latency_seconds": 1,
                        "request_sha256": workflow.request_sha256(receipt["name"], messages, cfg.openai_endpoint),
                        "ts": (now - timedelta(seconds=10)).timestamp()})
        target = tmp_path / "outputs" / cfg_lab["name"] / "base/calls.jsonl"
        target.parent.mkdir(parents=True)
        target.write_text("\n".join(json.dumps(row) for row in calls), encoding="utf-8")
        workflow_paths[lab] = target
        handoff["workflows"][lab] = {"successful_unique_calls": len(calls),
            "requests_sha256": hashlib.sha256("\n".join(sorted(row["request_sha256"] for row in calls)).encode()).hexdigest()}
    handoff_path = tmp_path / "evidence/lab01/workflow-baseline-handoff.json"
    handoff_path.parent.mkdir(parents=True)
    handoff_path.write_text(json.dumps(handoff), encoding="utf-8")
    return SimpleNamespace(root=tmp_path, now=now, settings=cfg, receipt=receipt, path=path,
        rows=rows, cache=cache, workflow_paths=workflow_paths,
        report=tmp_path / "evidence/lab01/sweep-time-budget.json")


def run(fixture):
    return batch.preflight_sweeps(fixture.path, fixture.receipt, settings=fixture.settings,
                                 clock=lambda: fixture.now)


def test_admits_sufficient_time_and_reserves_workflows(sweep_fixture):
    f = sweep_fixture
    result = run(f)
    assert result["status"] == "admitted"
    assert result["estimated_sweep_seconds"] == 192
    assert result["available_sweep_seconds"] == 2820  # 3600 - 600 workflow - 180 fresh-call guard
    assert result["packs"]["a-code"]["remaining_sweep_requests"] == 9
    text = f.report.read_text(encoding="utf-8")
    assert "private" not in text and "messages" not in text
    assert json.loads(text) == result


def test_refusal_persists_budget_without_extending_deadline(sweep_fixture):
    f = sweep_fixture
    f.receipt["delete_by"] = (f.now + timedelta(seconds=900)).isoformat()
    f.path.write_text(json.dumps(f.receipt), encoding="utf-8")
    original = f.path.read_bytes()
    with pytest.raises(RuntimeError, match="preflight refused"):
        run(f)
    result = json.loads(f.report.read_text(encoding="utf-8"))
    assert result["status"] == "refused" and result["available_sweep_seconds"] == 120
    assert result["estimated_sweep_seconds"] == 192
    assert f.path.read_bytes() == original


def test_counts_only_matching_unique_cached_sweep_requests(sweep_fixture, monkeypatch):
    f = sweep_fixture
    first = f.rows("a-code", sweep=True)[0]
    f.cache("a-code", first)
    original = f.rows

    def repeated(pack, splits=("val", "test", "realistic"), *, sweep=False):
        records = original(pack, splits, sweep=sweep)
        return records + [records[0]] if sweep else records

    monkeypatch.setattr(evaluate, "load_records", repeated)
    # An unrelated old incarnation is not evidence of an expected cache hit.
    local = f.root / "outputs/pattern-evaluation/b-code/base/responses/unrelated.json"
    local.write_text(json.dumps({"contract": {"incarnation_sha256": "old"}}), encoding="utf-8")
    result = run(f)
    a, b = result["packs"]["a-code"], result["packs"]["b-code"]
    assert (a["frozen_sweep_rows"], a["unique_sweep_requests"], a["cached_sweep_requests"],
            a["remaining_sweep_requests"]) == (10, 9, 1, 8)
    assert b["cached_sweep_requests"] == 0 and b["remaining_sweep_requests"] == 9
    assert result["estimated_sweep_seconds"] == 174


@pytest.mark.parametrize("change", ["envelope", "incarnation", "latency", "deadline"])
def test_mismatches_fail_closed_with_saved_reason(sweep_fixture, change):
    f = sweep_fixture
    if change == "envelope":
        target = f.cache("a-code", f.rows("a-code", sweep=True)[0])
        data = json.loads(target.read_text(encoding="utf-8"))
        data["contract"]["incarnation_sha256"] = "different"
    elif change == "incarnation":
        target = f.root / "outputs/pattern-evaluation/a-code/base/contract.json"
        data = json.loads(target.read_text(encoding="utf-8"))
        data["incarnation_sha256"] = "different"
    elif change == "latency":
        target = f.cache("a-code", f.rows("a-code")[0], latency=float("nan"))
        data = json.loads(target.read_text(encoding="utf-8"))
    else:
        target, data = f.path, dict(f.receipt)
        data["delete_by"] = (f.now + timedelta(hours=2)).isoformat()
    target.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(RuntimeError, match="preflight refused"):
        run(f)
    result = json.loads(f.report.read_text(encoding="utf-8"))
    assert result["status"] == "refused" and result["reason"]


def test_cache_scan_time_consumes_the_fixed_lifetime(sweep_fixture):
    f = sweep_fixture
    ticks = iter([f.now, f.now + timedelta(seconds=120)])
    result = batch.preflight_sweeps(f.path, f.receipt, settings=f.settings, clock=lambda: next(ticks))
    assert result["available_sweep_seconds"] == 2700


def test_sweeps_fit_but_measured_workflow_reserve_does_not(sweep_fixture):
    f = sweep_fixture
    for path in f.workflow_paths.values():
        calls = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        for row in calls:
            row["latency_seconds"] = 20 if row["step"] == "extract" else 2
        path.write_text("\n".join(json.dumps(row) for row in calls), encoding="utf-8")
    f.receipt["delete_by"] = (f.now + timedelta(seconds=1200)).isoformat()
    f.path.write_text(json.dumps(f.receipt), encoding="utf-8")
    with pytest.raises(RuntimeError, match="preflight refused"):
        run(f)
    report = json.loads(f.report.read_text(encoding="utf-8"))
    assert report["estimated_sweep_seconds"] == 192 < 1200 - 180 - 600
    assert report["workflow_reserve_seconds"] == 1800
    assert report["available_sweep_seconds"] == -780
    basis = report["workflow_budget"]
    assert "sequentially" in basis["schedule"] and basis["dependent_steps_per_case"] == 2
    assert basis["workflows"]["3a"]["successful_unique_calls"] == 218
    assert basis["workflows"]["3b"]["successful_unique_calls"] == 212
    for lab, path in f.workflow_paths.items():
        assert basis["workflows"][lab]["source_cache_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
        assert basis["workflows"][lab]["step_latency_p95_seconds"] == {"extract": 20, "code": 2}


@pytest.mark.parametrize("change", ["request", "duplicate", "missing", "deployment", "latency"])
def test_workflow_observations_must_match_frozen_successes(sweep_fixture, change):
    f = sweep_fixture
    path = f.workflow_paths["3a"]
    calls = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    if change == "request":
        calls[0]["request_sha256"] = "mismatch"
    elif change == "duplicate":
        calls.append(calls[0])
    elif change == "missing":
        calls.pop()
    elif change == "deployment":
        calls[0]["deployment"] = "different"
    else:
        calls[0]["latency_seconds"] = None
    path.write_text("\n".join(json.dumps(row) for row in calls), encoding="utf-8")
    with pytest.raises(RuntimeError, match="preflight refused"):
        run(f)
    report = json.loads(f.report.read_text(encoding="utf-8"))
    assert report["status"] == "refused" and "workflow" in report["reason"]


@pytest.mark.parametrize("malformed", [None, [], {"response": None}, {"response": []}])
def test_malformed_envelope_always_saves_refusal(sweep_fixture, malformed):
    f = sweep_fixture
    target = f.cache("a-code", f.rows("a-code", sweep=True)[0])
    if isinstance(malformed, dict):
        value = json.loads(target.read_text(encoding="utf-8"))
        value.update(malformed)
    else:
        value = malformed
    target.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(RuntimeError, match="preflight refused"):
        run(f)
    report = json.loads(f.report.read_text(encoding="utf-8"))
    assert report["status"] == "refused" and report["error_type"] == "ValueError"
