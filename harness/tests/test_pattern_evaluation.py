"""Evidence-integrity checks for pattern-lab evaluation; no paid requests."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

from fsi_ft.artifacts import compress_json

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from labs.lab01 import evaluate as ev


def record(*, code="A", split="test", id="one"):
    return {"id": id, "split": split, "subtask": "coding", "difficulty": "clean",
            "messages": [{"role": "system", "content": "Use A, B or UNKNOWN"}, {"role": "user", "content": "input"}],
            "input": "input", "gold": {"code": code},
            "schema": {"type": "object", "properties": {"code": {"type": "string", "enum": ["A", "B", "UNKNOWN"]}},
                       "required": ["code"], "additionalProperties": False}}


def scored(code="A", output=None, **kwargs):
    r = record(code=code, **kwargs)
    return ev.score_row({**r, "output": output if output is not None else json.dumps(r["gold"])}, "code")


def test_all_frozen_packs_and_sweeps_validate():
    for pack in ev.PACKS:
        rows = ev.load_records(pack, sweep=pack.endswith("code"))
        assert sum(r["split"] == "test" for r in rows) == 300
        assert sum(r["split"] == "realistic" for r in rows) == 20
        assert sum(r["split"] == "val" for r in rows) == 100
        if pack.endswith("code"):
            assert any(r["split"].startswith("sweep/") for r in rows)


def test_cache_binds_endpoint_deployment_messages_options_and_incarnation(tmp_path):
    r = record()
    args = {"endpoint": "https://example.test", "deployment": "base", "model_id": "m", "model_version": "1", "incarnation": "creation1", "options": {"max_completion_tokens": 10}}
    contract = ev.request_contract(r, **args)
    calls = []
    def call(c):
        calls.append(c)
        return {"output": '{"code":"A"}'}
    first = ev.cached_call(r, contract, tmp_path, call)
    assert ev.cached_call(r, contract, tmp_path, call) == first
    assert len(calls) == 1
    for field, changed in (("endpoint", "https://other.test"), ("deployment", "tuned"), ("incarnation", "creation2"), ("options", {"max_completion_tokens": 11})):
        ev.cached_call(r, ev.request_contract(r, **{**args, field: changed}), tmp_path, call)
    changed_record = deepcopy(r); changed_record["messages"][1]["content"] = "changed"
    ev.cached_call(changed_record, ev.request_contract(changed_record, **args), tmp_path, call)
    assert len(calls) == 6


def test_empty_answers_are_cached_and_invalid(tmp_path):
    contract = {"messages": []}
    assert ev.cached_call(record(), contract, tmp_path, lambda _: {"output": ""})["output"] == ""
    def no_call(_):
        raise AssertionError("A cached empty answer must not be retried")
    assert ev.cached_call(record(), contract, tmp_path, no_call)["output"] == ""
    row = scored(output="")
    assert row["prediction"] == "<INVALID>" and not row["correct"]


def test_extra_fields_and_duplicate_json_keys_are_invalid():
    for output in ('{"code":"A","confidence":1}', '{"code":"B","code":"A"}', '```json\n{"code":"A"}\n```'):
        row = scored(output=output)
        assert not row["schema_valid"] and row["gate_score"] == 0


def test_validation_gate_does_not_use_test_labels_or_change_after_test():
    val = [scored(split="val", id="v1"), scored(split="val", id="v2")]
    test = [scored(code="B", output='{"code":"A"}', id="t1")]
    gate = ev.calibrate_gate(val + test)
    assert gate["threshold"] == 1
    observed = ev.gate_metrics(test, gate)
    assert observed["coverage"] == 1 and observed["precision"] == 0 and not observed["target_met"]
    assert observed["auto_share_at_99pct_precision"] == 0


def test_failed_validation_target_accepts_none_and_unknown_never_autocodes():
    val = [scored(split="val", id="v1"), scored(code="B", output='{"code":"A"}', split="val", id="v2")]
    gate = ev.calibrate_gate(val)
    assert gate["threshold"] is None
    assert ev.gate_metrics([scored()], gate)["accepted_n"] == 0
    assert scored(code="UNKNOWN")["gate_score"] == 0


def test_extraction_wrong_value_and_unknown_have_separate_metrics():
    schema = {"type": "object", "properties": {"amount": {"type": "string"}, "currency": {"type": "string"}}, "required": ["amount", "currency"], "additionalProperties": False}
    row = {**record(), "gold": {"amount": "12.00", "currency": "UNKNOWN"}, "schema": schema,
           "output": '{"amount":"99.00","currency":"USD"}'}
    result = ev.score_row(row, "extract")
    assert result["counts"]["fp"] == 2 and result["counts"]["fn"] == 1
    metric = ev.summarize([result], "extract")
    assert metric["field_f1"] == 0 and metric["invented_field_rate"] == .5
    row["output"] = '{"amount":"12.00","currency":"UNKNOWN"}'
    metric = ev.summarize([ev.score_row(row, "extract")], "extract")
    assert metric["record_exact_match"] == 1 and metric["abstention_precision"] == 1


def test_nested_unknown_is_counted_and_prevents_autoaccept():
    gold = {"issues": [{"page": "UNKNOWN", "quote": "delay"}]}
    row = {**record(), "gold": gold, "schema": {"type": "object"}, "output": json.dumps(gold)}
    result = ev.score_row(row, "extract")
    assert result["predicted_unknown"] == result["correct_unknown"] == 1
    assert result["correct"] and result["gate_score"] == 0


def make_run(model_id="gpt-oss-20b"):
    records = [record(split=s, id=s) for s in ("val", "test", "realistic")]
    rows = [scored(split=r["split"], id=r["id"]) for r in records]
    untuned = model_id == "gpt-oss-20b"
    return {"complete": True, "contract": {"pack": "a-code", "frozen_hashes": {"test": "hash"}, "taxonomy_hashes": {}, "options": {}, "model_id": model_id, "base_model_id": "gpt-oss-20b", "model_version": "10" if untuned else "1", "base_model_version": "10" if untuned else "11", "serving": "managed" if untuned else "serverless"}, "rows": rows, "data_sha256": ev.canonical_hash(records), "scoring_code_sha256": "code"}


def test_pair_requires_same_data_prompt_options_and_scoring():
    base, tuned = make_run(), make_run("ft:model")
    ev.check_pair(base, tuned)
    for what in ("prompt", "options", "scoring", "smoke"):
        changed = deepcopy(tuned)
        if what == "prompt": changed["rows"][0]["messages"][0]["content"] = "new prompt"
        if what == "options": changed["contract"]["options"] = {"temperature": 1}
        if what == "scoring": changed["scoring_code_sha256"] = "changed"
        if what == "smoke": changed["complete"] = False
        with pytest.raises(ValueError): ev.check_pair(base, changed)


def test_pair_rejects_missing_split_and_duplicate_id():
    base, tuned = make_run(), make_run("ft:model")
    for changed in (deepcopy(tuned), deepcopy(tuned)):
        changed["rows"] = changed["rows"][:-1]
        with pytest.raises(ValueError): ev.check_pair(base, changed)


def test_receipt_binding_excludes_mutable_updated_time(tmp_path):
    now = datetime.now(UTC)
    receipt = {"name": "base", "account_sha256": "acct", "created_at": "created", "create_requested_at": "requested", "accepted_at": "accepted", "request": {"x": 1}, "status": "ready", "updated_at": now.isoformat(), "delete_by": (now + timedelta(hours=1)).isoformat()}
    identity = ev.receipt_identity(receipt, "base")
    path = tmp_path / "receipt.json"; path.write_text(json.dumps(receipt))
    ev.check_live_receipt(path, identity, now=now)
    receipt["updated_at"] = (now - timedelta(seconds=181)).isoformat(); path.write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match="stale"): ev.check_live_receipt(path, identity, now=now)
    assert ev.receipt_identity(receipt, "base") == identity
    receipt["accepted_at"] = "new creation"; path.write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match="incarnation"): ev.check_live_receipt(path, identity, now=now)


def test_evaluator_receipt_read_retries_transient_windows_lock(tmp_path, monkeypatch):
    from labs.lab00 import managed_base
    now = datetime.now(UTC)
    receipt = {"name": "base", "account_sha256": "acct", "created_at": "created", "create_requested_at": "requested", "accepted_at": "accepted", "request": {"x": 1}, "status": "ready", "updated_at": now.isoformat(), "delete_by": (now + timedelta(hours=1)).isoformat()}
    path = tmp_path / "receipt.json"
    original = type(path).read_text
    attempts, sleeps = [], []
    path.write_text(json.dumps(receipt))
    def briefly_locked(self, *args, **kwargs):
        if self == path:
            attempts.append(1)
            if len(attempts) <= 2:
                raise PermissionError("Sharing violation")
        return original(self, *args, **kwargs)
    monkeypatch.setattr(type(path), "read_text", briefly_locked)
    monkeypatch.setattr(managed_base.time, "sleep", sleeps.append)
    ev.check_live_receipt(path, ev.receipt_identity(receipt, "base"), now=now)
    assert len(attempts) == 3 and sleeps == [.25, .5]
    receipt["status"] = "deleting"
    path.write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match="not ready"):
        ev.check_live_receipt(path, ev.receipt_identity(receipt, "base"), now=now)


def test_evaluator_receipt_read_stops_after_bounded_permission_retries(tmp_path, monkeypatch):
    from labs.lab00 import managed_base
    path = tmp_path / "receipt.json"
    attempts, sleeps = [], []
    def locked(self, *args, **kwargs):
        attempts.append(1)
        raise PermissionError("Persistent sharing violation")
    monkeypatch.setattr(type(path), "read_text", locked)
    monkeypatch.setattr(managed_base.time, "sleep", sleeps.append)
    with pytest.raises(PermissionError, match="Persistent"):
        ev.read_managed_receipt(path)
    assert len(attempts) == 8 and len(sleeps) == 7 and sum(sleeps) == 7


def test_paired_interval_does_not_claim_difference_when_outputs_identical():
    rows = [scored(id=str(i)) for i in range(5)]
    result = ev.compare_split(rows, rows, "code", resamples=20)
    assert result["accuracy"]["conclusion"] == "no significant difference"
    assert result["macro_f1"]["delta"] == 0


def test_final_run_validator_rejects_a_selected_subset():
    rows = ev.load_records("a-code")
    manifest = ev.verify_pack("a-code")
    run = {"complete": True, "contract": {"pack": "a-code", "frozen_hashes": manifest["sha256"]}, "rows": rows[:-1]}
    with pytest.raises(ValueError, match="every frozen"):
        ev.validate_frozen_run(run, "a-code")


def test_training_csv_retains_separate_validation_observations_and_only_safe_fields(tmp_path, monkeypatch):
    monkeypatch.setattr(ev, "ROOT", tmp_path)
    (tmp_path / "loss.csv").write_text("step,train_loss,eval_loss\n0,,0.4\n1,0.3,\n2,0.2,0.25\n", encoding="utf-8")
    summary = tmp_path / "summary.json"
    summary.write_text(json.dumps({"job_id": "ftjob-fixture", "result_files": ["loss.csv"], "private_connection": "omit"}))
    telemetry = ev.training_telemetry(summary)
    assert telemetry["training_curve"] == [{"step": 0., "valid_loss": .4}, {"step": 1., "train_loss": .3}, {"step": 2., "train_loss": .2, "valid_loss": .25}]
    assert "private_connection" not in telemetry
    assert telemetry["result_file_hashes"][0]["sha256"] == ev.hash_file(tmp_path / "loss.csv")


def test_inference_budget_reserves_inflight_and_survives_restart(tmp_path):
    price = {"input_per_million": 10., "output_per_million": 50.}
    request = ev.request_contract(record(), endpoint="https://fixture.test", deployment="frontier", model_id="m", model_version="1", incarnation="i", options=ev.OPTIONS)
    limit = .30
    with ev.CostBudget(tmp_path, price, limit) as budget:
        first = budget.reserve(request)
        with pytest.raises(ValueError, match="allowance reached"):
            budget.reserve(request)
        budget.settle({"_budget_attempt_id": first, "prompt_tokens": 100, "completion_tokens": 100})
        assert budget.spent() == pytest.approx(.006)
        budget.reserve(request)  # A lost/failed response retains its full ceiling.
        reserved = budget.spent()
    with ev.CostBudget(tmp_path, price, limit) as resumed:
        assert resumed.spent() == pytest.approx(reserved)
        assert resumed.report()["pending_reservations"] == 1
        with pytest.raises(ValueError, match="allowance reached"):
            resumed.reserve(request)


def test_budget_imports_pre_guard_cached_usage_and_locks_one_process(tmp_path):
    price = {"input_per_million": 10., "output_per_million": 50.}
    request = ev.request_contract(record(), endpoint="https://fixture.test", deployment="frontier", model_id="m", model_version="1", incarnation="i", options=ev.OPTIONS)
    digest = ev.canonical_hash(request)
    ev.save(tmp_path / "responses" / f"{digest}.json", {"contract": request, "response": {"output": "A", "prompt_tokens": 100, "completion_tokens": 100}})
    with ev.CostBudget(tmp_path, price, .30) as budget:
        assert budget.spent() == pytest.approx(.006)
        with pytest.raises(ValueError, match="Another process"):
            with ev.CostBudget(tmp_path, price, .30):
                pass
    with pytest.raises(ValueError, match="already exceeds"):
        with ev.CostBudget(tmp_path, price, .001):
            pass


def test_missing_usage_keeps_full_reservation(tmp_path):
    price = {"input_per_million": 10., "output_per_million": 50.}
    request = ev.request_contract(record(), endpoint="https://fixture.test", deployment="frontier", model_id="m", model_version="1", incarnation="i", options=ev.OPTIONS)
    with ev.CostBudget(tmp_path, price, 1.) as budget:
        attempt = budget.reserve(request)
        full = budget.spent()
        budget.settle({"_budget_attempt_id": attempt, "prompt_tokens": None, "completion_tokens": None})
        assert budget.spent() == full


def test_token_credential_serializes_warm_and_refresh_without_cross_tenant_reuse():
    class DummyCredential:
        calls = 0
        def get_token(self, *scopes, **kwargs):
            self.calls += 1
            return SimpleNamespace(expires_on=clock[0] + 3600, token="fixture-not-secret")
    clock = [1000]
    raw = DummyCredential()
    credential = ev.SerialTokenCredential(raw, "fixture-tenant", "fixture-scope", clock=lambda: clock[0])
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: credential.get_token("fixture-scope", tenant_id="fixture-tenant"), range(8)))
    assert raw.calls == 1 and all(token is results[0] for token in results)
    clock[0] += 3400
    credential.get_token("fixture-scope", tenant_id="fixture-tenant")
    assert raw.calls == 2
    with pytest.raises(ValueError, match="cross"):
        credential.get_token("fixture-scope", tenant_id="other-tenant")
    with pytest.raises(ValueError, match="cross"):
        credential.get_token("other-scope", tenant_id="fixture-tenant")


def test_legacy_lineage_repair_never_changes_request_identity_or_tuned_metadata():
    contract = {"model_id": "gpt-oss-120b", "model_version": "1", "base_model_id": "gpt-oss-20b", "base_model_version": "11"}
    correction = ev.correct_untuned_lineage(contract)
    assert correction["after"] == {"base_model_id": "gpt-oss-120b", "base_model_version": "1"}
    assert ev.correct_untuned_lineage(contract) is None
    tuned = {"model_id": "gpt-oss-20b-11.ft-fixture", "model_version": "1", "base_model_id": "gpt-oss-20b", "base_model_version": "11"}
    assert ev.correct_untuned_lineage(tuned) is None
    args = ev.parser().parse_args(["run", "--pack", "a-code", "--key", "base", "--deployment", "base", "--model-id", "gpt-oss-20b", "--model-version", "10", "--serving", "managed"])
    assert args.base_model_id is None and args.base_model_version is None


def test_pairing_caveat_uses_actual_versions_and_does_not_invent_mismatch():
    base, tuned = make_run(), make_run("ft:fixture")
    base["contract"].update(model_version="22", base_model_version="22")
    tuned["contract"]["base_model_version"] = "27"
    note = ev.pairing_caveat(base, tuned)
    assert "version 22" in note and "version 27" in note and "identifiers differ" in note
    assert "version 10" not in note and "version 11" not in note
    tuned["contract"].update(base_model_version="22", serving="managed")
    note = ev.pairing_caveat(base, tuned)
    assert "identifiers match" in note and "identifiers differ" not in note
    del tuned["contract"]["base_model_version"]
    with pytest.raises(ValueError, match="version and serving"):
        ev.check_pair(base, tuned)


def test_repository_links_resolve_from_custom_review_directory(tmp_path):
    output = tmp_path / "arbitrary" / "depth" / "review"
    for relative in ("evidence/CHECKS.md", "the build plan (not published)"):
        link = ev.repository_link(relative, output)
        assert (output / link).resolve() == (ev.ROOT / relative).resolve()


def test_scoring_source_hash_survives_platform_newlines_but_detects_code_change(tmp_path):
    source = tmp_path / "scorer.py"
    source.write_bytes(b"x = 1\nprint(x)\n")
    digest = ev.source_sha256(source)
    source.write_bytes(b"x = 1\r\nprint(x)\r\n")
    assert ev.source_sha256(source) == digest
    source.write_bytes(b"x = 2\nprint(x)\n")
    assert ev.source_sha256(source) != digest


@pytest.mark.parametrize("updates,message", [
    ({"status": "failed"}, "status succeeded"),
    ({"status": "cancelled"}, "status succeeded"),
    ({"model_id": "ft:other-pack"}, "model does not match"),
    ({"fine_tuned_model": "ft:other-pack"}, "model does not match"),
    ({"base_model_version": "12"}, "base model version does not match"),
    ({"base_model_version": None}, "base model version does not match"),
])
def test_render_refuses_unrelated_or_unsuccessful_training_receipt(tmp_path, monkeypatch, updates, message):
    evidence = tmp_path / "evidence"
    base, tuned = make_run(), make_run("ft:fixture")
    base["kind"] = tuned["kind"] = "extract"
    for key, run in (("base", base), ("tuned", tuned)):
        ev.save(evidence / "runs" / f"{key}.json", run)
    receipt = tmp_path / "training-summary.json"
    receipt.write_text(json.dumps({"status": "succeeded", "model_id": "ft:fixture", "base_model_version": "11", **updates}))
    monkeypatch.setattr(ev, "locations", lambda pack: (tmp_path, evidence))
    monkeypatch.setattr(ev, "validate_frozen_run", lambda run, pack: None)
    args = SimpleNamespace(pack="a-code", base_key="base", tuned_key="tuned", training_receipt=receipt, output_dir=tmp_path / "rendered")
    with pytest.raises(ValueError, match=message):
        ev.render_pack(args)
    assert not args.output_dir.exists()


def test_training_receipt_accepts_exact_lineage_and_marks_unreported_version():
    tuned = make_run("ft:fixture")
    receipt = {"status": "succeeded", "fine_tuned_model": "ft:fixture", "base_model_version": "11"}
    assert ev.check_training_lineage(receipt, tuned) is None
    receipt["base_model_version"] = "UNREPORTED"
    assert "UNREPORTED" in ev.check_training_lineage(receipt, tuned)
    del receipt["fine_tuned_model"]
    with pytest.raises(ValueError, match="model does not match"):
        ev.check_training_lineage(receipt, tuned)


@pytest.mark.parametrize("pack", ["a-extract", "a-code"])
def test_render_full_fixture_pack(tmp_path, monkeypatch, pack):
    monkeypatch.setattr(ev, "stamp", lambda: "2026-12-12T00:00:00+00:00")
    data, _ = ev.locations(pack)
    rows = ev.load_records(pack, sweep=pack.endswith("code"))
    manifest = ev.verify_pack(pack)
    parents = ev.parent_map(pack)
    evidence = tmp_path / "evidence"
    output = tmp_path / "rendered"
    for key, model in (("base", "gpt-oss-20b"), ("tuned", "ft:fixture"), ("oss120b", "gpt-oss-120b"), ("frontier", "fixture-frontier")):
        contract = {"pack": pack, "deployment": "fixture-" + key, "model_id": model,
                    "model_version": "10" if key == "base" else "1", "base_model_id": "gpt-oss-20b", "base_model_version": "10" if key == "base" else "11",
                    "serving": "managed" if key == "base" else "serverless", "options": ev.OPTIONS,
                    "frozen_hashes": manifest["sha256"], "taxonomy_hashes": {k: v["sha256"] for k, v in manifest["taxonomies"].items()},
                    "endpoint_sha256": ev.canonical_hash("https://fixture.test"), "incarnation_sha256": "fixture-only"}
        scored_rows = []
        for i, row in enumerate(rows):
            request = ev.request_contract(row, endpoint="https://fixture.test", deployment=contract["deployment"], model_id=model,
                model_version=contract["model_version"], incarnation="fixture-only", options=ev.OPTIONS)
            raw = {**row, "output": json.dumps(row["gold"]) if not (key == "base" and i % 3 == 0) else "invalid",
                   "request_sha256": ev.canonical_hash(request), "latency_seconds": .1, "prompt_tokens": 10,
                   "completion_tokens": 10, "total_tokens": 20, "finish_reason": "stop"}
            scored_rows.append(ev.score_row(raw, manifest["kind"]))
        gate = ev.calibrate_gate(scored_rows)
        splits = sorted({r["split"] for r in scored_rows})
        run = {"complete": True, "fixture": True, "kind": manifest["kind"], "contract": contract,
               "rows": scored_rows, "data_sha256": ev.canonical_hash(rows), "scoring_code_sha256": ev.SCORING_CODE_SHA256,
               "gate": gate, "metrics": {s: ev.summarize([r for r in scored_rows if r["split"] == s], manifest["kind"], gate=gate, parents=parents) for s in splits},
               "telemetry": {s: ev.summarize_telemetry([r for r in scored_rows if r["split"] == s]) for s in splits}}
        ev.save(evidence / "runs" / f"{key}.json", run)
    monkeypatch.setattr(ev, "locations", lambda selected: (data, evidence))
    receipt = tmp_path / "training-summary.json"
    receipt.write_text(json.dumps({"status": "succeeded", "model_id": "ft:fixture", "base_model_version": "UNREPORTED"}))
    args = SimpleNamespace(pack=pack, base_key="base", tuned_key="tuned", comparator_key=None, output_dir=output, resamples=30, training_receipt=receipt)
    result = ev.render_pack(args)
    assert result["pack"] == pack
    for name in ("manifest.json", "scorecard.md", "scorecard.html", "examples.md", "cost_latency.md", "training.png"):
        assert (output / name).is_file()
    assert "FIXTURE" in (output / "scorecard.md").read_text(encoding="utf-8")
    assert "Training receipt base model version is UNREPORTED" in (output / "scorecard.md").read_text(encoding="utf-8")
    rendered_manifest = json.loads((output / "manifest.json").read_text())
    assert "UNREPORTED" in rendered_manifest["training"]["lineage_caveat"]
    assert rendered_manifest["fixture"]
    if pack.endswith("code"):
        assert (output / "charts/label-space-sweep.png").is_file()
    plain_artifacts = {path.relative_to(output).as_posix(): path.read_bytes()
                       for path in output.rglob("*") if path.is_file()}
    for path in sorted((evidence / "runs").glob("*.json")):
        compress_json(path, threshold=0)
    assert len(list((evidence / "runs").glob("*.json.gz"))) == 4
    assert not list((evidence / "runs").glob("*.json"))
    assert ev.render_pack(args) == result
    compressed_artifacts = {path.relative_to(output).as_posix(): path.read_bytes()
                            for path in output.rglob("*") if path.is_file()}
    assert compressed_artifacts == plain_artifacts
    print("VISUAL_FIXTURE " + str(output))
