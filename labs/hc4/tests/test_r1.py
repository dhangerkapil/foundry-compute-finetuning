"""No-network regression checks for R1 identity, admission and cleanup boundaries."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.hc4 import r0, r1
from fsi_ft import deploy, managed


NOW = datetime(2026, 12, 15, 3, tzinfo=UTC)


def settings():
    return SimpleNamespace(account_resource_id="/subscriptions/test/resourceGroups/test/providers/Microsoft.CognitiveServices/accounts/test",
        subscription_id="test", resource_group="test", account_name="test", arm_api_version="test", azure_config_dir=None)


def spec(mode="owned"):
    return {"mode": mode, "deployment": "fsi-hc4-proposer-test", "model": "gpt-5.4", "version": "test-version",
            "sku": {"name": "GlobalStandard", "capacity": 100}, "settings": deepcopy(r1.PROPOSER_SETTINGS)}


def resource(*, at=NOW, state="Succeeded", model="gpt-5.4"):
    return {"name": spec()["deployment"], "id": settings().account_resource_id + "/deployments/" + spec()["deployment"],
        "properties": {"model": {"format": "OpenAI", "name": model, "version": "test-version"}, "provisioningState": state},
        "sku": {"name": "GlobalStandard", "capacity": 100}, "tags": {"workshop": "fsi-ft"},
        "systemData": {"createdAt": at.isoformat()}}


def test_proposer_preserves_real_settings_computed_resource_identity():
    from fsi_ft.config import Settings
    configured = Settings(project_endpoint="https://project.example.invalid",
        openai_endpoint="https://account.example.invalid", subscription_id="test", tenant_id="tenant-fixture",
        resource_group="test", account_name="test", project_name="project-fixture", location="eastus2",
        frontier_deployment="existing-reference")
    selected = r1.proposer_settings(configured, spec()["deployment"])
    assert isinstance(selected, Settings)
    assert selected.account_resource_id == configured.account_resource_id
    assert selected.frontier_deployment == spec()["deployment"]
    assert configured.frontier_deployment == "existing-reference"
    assert selected.tenant_id == configured.tenant_id
    identity = r1.references.identity_from_resource(resource(), selected, checked_at=NOW.isoformat())
    assert identity["deployment"] == spec()["deployment"]
    assert identity["provisioning_state"] == "Succeeded"


def native():
    row = {"case_id": "case", "source_id": "case", "messages": [{"role": "system", "content": "Choose."}, {"role": "user", "content": "Input"}],
           "gold": "yes", "subtask": "yes", "schema": {"type": "string", "enum": ["yes", "no"]},
           "schema_path": "labels.json", "schema_sha256": "a" * 64}
    row["binding_sha256"] = r0.canonical_hash(row)
    return row


def rows(record=None):
    record = record or native()
    answer = {"case_id": record["case_id"], "repeat_id": "1", "record_sha256": record["binding_sha256"],
        "model_requested": "target", "settings": deepcopy(r0.SETTINGS), "output": "yes", "error": None,
        "response_diagnostics": {"finish_reason": "stop"}, "latency_seconds": 1.0,
        "input_safety": {"passed": True}, "output_safety": {"passed": True}, **r0.grade("yes", record, "banking77")}
    answer["row_sha256"] = r0.canonical_hash(answer)
    return [answer]


def test_fresh_claim_never_resumes(tmp_path):
    reg = {"registration_sha256": "a" * 64}
    r1.fresh_claim(tmp_path, reg)
    before = (tmp_path / "capture-claim.json").read_bytes()
    with pytest.raises(FileExistsError):
        r1.fresh_claim(tmp_path, reg)
    assert (tmp_path / "capture-claim.json").read_bytes() == before


@pytest.mark.parametrize("old_path", ["lifecycle.json", "pack/captures/case-1.intent.json"])
def test_old_operations_refused_before_claim(tmp_path, old_path):
    p = tmp_path / old_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{}")
    with pytest.raises(ValueError, match="prior operation"):
        r1.fresh_claim(tmp_path, {"registration_sha256": "a" * 64})
    assert not (tmp_path / "capture-claim.json").exists()


@pytest.mark.parametrize("defect", ["stale", "future", "same_process", "other_registration", "finished"])
def test_guard_cannot_be_fabricated_or_reused(tmp_path, defect):
    reg = {"registration_sha256": "a" * 64}
    heartbeat = {"at": NOW.isoformat(), "pid": os.getpid() + 100, "status": "watching", **reg}
    if defect == "stale":
        heartbeat["at"] = (NOW - timedelta(seconds=r1.GUARD_FRESH_SECONDS + 1)).isoformat()
    elif defect == "future":
        heartbeat["at"] = (NOW + timedelta(seconds=1)).isoformat()
    elif defect == "same_process":
        heartbeat["pid"] = os.getpid()
    elif defect == "other_registration":
        heartbeat["registration_sha256"] = "b" * 64
    else:
        (tmp_path / "guard-result.json").write_text("{}")
    (tmp_path / "guard-heartbeat.json").write_text(json.dumps(heartbeat))
    with pytest.raises(ValueError):
        r1.require_guard(tmp_path, reg, now=NOW)


def test_fresh_separate_guard_admitted(tmp_path):
    reg = {"registration_sha256": "a" * 64}
    (tmp_path / "guard-heartbeat.json").write_text(json.dumps({"at": NOW.isoformat(), "pid": os.getpid() + 100,
                                                           "status": "watching", **reg}))
    r1.require_guard(tmp_path, reg, now=NOW)


def test_suffix_keeps_input_gold_schema_and_case_identity():
    record = native()
    changed = r1.with_suffix([record], "Review the vocabulary.")[0]
    assert changed["messages"][0]["content"] == "Choose.\n\nReview the vocabulary."
    assert changed["messages"][1] == record["messages"][1]
    assert {k: v for k, v in changed.items() if k not in {"messages", "binding_sha256"}} == {k: v for k, v in record.items() if k not in {"messages", "binding_sha256"}}
    assert record["messages"][0]["content"] == "Choose."
    assert changed["binding_sha256"] != record["binding_sha256"]


@pytest.mark.parametrize("defect", ["missing", "duplicate", "model", "settings", "record", "hash"])
def test_complete_rows_refuses_missing_repeated_or_changed_identity(defect):
    record, captured = native(), rows()
    if defect == "missing":
        captured.clear()
    elif defect == "duplicate":
        captured *= 2
    else:
        key = {"model": "model_requested", "settings": "settings", "record": "record_sha256", "hash": "row_sha256"}[defect]
        captured[0][key] = "changed"
    with pytest.raises(ValueError):
        r1.complete_rows(captured, [record], 1, "target")


def test_valid_complete_rows_pass():
    r1.complete_rows(rows(), [native()], 1, "target")


def test_operational_failure_blocks_hard_gates_and_unknown_cost_stays_none():
    left, right = rows(), rows()
    right[0].update(output="", score=0.0, schema_valid=False, latency_seconds=None)
    measured = r1.comparison_measurements(left, right, SimpleNamespace(estimate_usd=lambda: 63.28))
    assert measured["fsi"]["unhandled_errors"] == 1
    assert measured["sla"]["cost_per_accepted_usd"] is None
    assert measured["sla"]["latency_p95_seconds"] is None


@pytest.mark.parametrize("change", [{"model": "gpt-6-astra"}, {"mode": "adopt"}, {"version": ""},
                                     {"settings": {"max_tokens": 4096}}, {"sku": {"name": "GlobalStandard", "capacity": True}}])
def test_invalid_proposer_config_refused(change):
    value = {**spec(), **change}
    with pytest.raises(ValueError):
        r1.validate_proposer(value)


def test_proposer_ownership_requires_accepted_incarnation(tmp_path):
    p = r1.Proposer(settings(), spec(), tmp_path / "proposer.json", tmp_path / "resources.md", clock=lambda: NOW)
    assert not p.owned(resource())
    p.receipt.update(requested_at=(NOW - timedelta(seconds=1)).isoformat(), accepted_at=(NOW + timedelta(seconds=1)).isoformat())
    assert p.owned(resource())
    assert not p.owned(resource(at=NOW + timedelta(minutes=2)))
    assert not p.owned(resource(model="other"))
    p.receipt["created_at"] = NOW.isoformat()
    assert not p.owned(resource(at=NOW + timedelta(seconds=1)))


def test_existing_proposer_get_only_and_cleanup_never_deletes(tmp_path, monkeypatch):
    value = spec("existing")
    value["observation"] = r1.references.identity_from_resource(resource(), r1.proposer_settings(settings(), value["deployment"]), checked_at=NOW.isoformat())
    p = r1.Proposer(settings(), value, tmp_path / "proposer.json", tmp_path / "resources.md", clock=lambda: NOW)
    monkeypatch.setattr(p, "get", lambda: resource())
    monkeypatch.setattr(deploy, "arm_request", lambda *a, **kw: pytest.fail("Existing deployment mutated"))
    p.start(NOW + timedelta(hours=1), 0)
    assert p.cleanup()["status"] == "existing_not_owned"
    assert not (tmp_path / "resources.md").exists()


def test_owned_proposer_never_adopts_existing_name(tmp_path, monkeypatch):
    p = r1.Proposer(settings(), spec(), tmp_path / "proposer.json", tmp_path / "resources.md", clock=lambda: NOW)
    monkeypatch.setattr(p, "get", lambda: resource())
    monkeypatch.setattr(deploy, "arm_request", lambda *a, **kw: pytest.fail("Existing name received PUT"))
    with pytest.raises(ValueError, match="fresh-name-only"):
        p.start(NOW + timedelta(hours=1), 600)


def test_unknown_proposer_create_never_becomes_owned(tmp_path, monkeypatch):
    p = r1.Proposer(settings(), spec(), tmp_path / "proposer.json", tmp_path / "resources.md", clock=lambda: NOW)
    monkeypatch.setattr(p, "get", lambda: None)
    calls = []
    def timeout(*args, **kwargs):
        calls.append(args[1])
        raise TimeoutError("transport")
    monkeypatch.setattr(deploy, "arm_request", timeout)
    with pytest.raises(TimeoutError):
        p.start(NOW + timedelta(hours=1), 600)
    assert calls == ["PUT"]
    assert p.receipt["status"] == "create_outcome_unknown"
    assert not p.owned(resource())
    with pytest.raises(managed.OwnershipError, match="outcome unknown"):
        p.cleanup()
    assert p.receipt["possible_orphan"]["observed"] == "absent"
    assert p.receipt["status"] == "manual_cleanup_required"
    monkeypatch.setattr(p, "get", lambda: resource())
    with pytest.raises(managed.OwnershipError):
        p.cleanup()
    assert calls == ["PUT"]


def test_owned_proposer_create_and_cleanup_preserve_deadline(tmp_path, monkeypatch):
    p = r1.Proposer(settings(), spec(), tmp_path / "proposer.json", tmp_path / "resources.md", clock=lambda: NOW)
    live, calls = [None], []
    monkeypatch.setattr(p, "get", lambda: live[0])
    def request(settings_, method, path, **kwargs):
        calls.append(method)
        live[0] = resource() if method == "PUT" else None
        return {}
    monkeypatch.setattr(deploy, "arm_request", request)
    deadline = NOW + timedelta(hours=2)
    p.start(deadline, 600)
    assert p.receipt["delete_by"] == deadline.isoformat()
    assert p.receipt["status"] == "ready"
    p.cleanup()
    assert calls == ["PUT", "DELETE"]
    assert p.receipt["status"] == "deleted"
    assert p.receipt["delete_by"] == deadline.isoformat()


def test_proposer_expired_admission_sends_no_create(tmp_path, monkeypatch):
    p = r1.Proposer(settings(), spec(), tmp_path / "proposer.json", tmp_path / "resources.md", clock=lambda: NOW)
    monkeypatch.setattr(p, "get", lambda: None)
    monkeypatch.setattr(deploy, "arm_request", lambda *a, **kw: pytest.fail("Expired create dispatched"))
    with pytest.raises(TimeoutError):
        p.start(NOW + timedelta(hours=1), 600, admission_deadline=NOW)


@pytest.mark.parametrize("constructor_failure", [False, True])
def test_cleanup_of_target_still_runs_when_proposer_cleanup_fails(tmp_path, monkeypatch, constructor_failure):
    calls = []
    reg = {"coordination_root": str(tmp_path), "proposer": spec()}
    class Serving:
        receipt = {}
        def __init__(self, *a, **kw):
            assert kw["registry"] == tmp_path / "evidence/RESOURCES.md"
        def teardown(self):
            calls.append("target")
    class Proposer:
        def __init__(self, *a, **kw):
            if constructor_failure:
                calls.append("proposer")
                raise managed.OwnershipError("receipt mismatch")
        def cleanup(self):
            calls.append("proposer")
            raise managed.OwnershipError("uncertain")
    monkeypatch.setattr(managed, "ManagedServing", Serving)
    monkeypatch.setattr(managed, "make_backend", lambda *a, **kw: None)
    monkeypatch.setattr(managed, "write_serving_md", lambda *a, **kw: None)
    monkeypatch.setattr(r1, "Proposer", Proposer)
    result = r1.cleanup(tmp_path, reg, None, None, None)
    assert calls == ["proposer", "target"]
    assert result["complete"] is False
    assert result["errors"] == [{"resource": "proposer", "error_type": "OwnershipError"}]
    assert (tmp_path / "cleanup-attempt-001.json").exists()


def test_cleanup_lock_releases_after_exception(tmp_path):
    with pytest.raises(RuntimeError):
        with r1.cleanup_lock(tmp_path):
            raise RuntimeError("interrupted")
    with r1.cleanup_lock(tmp_path):
        pass


@pytest.mark.parametrize("execute,approve", [(False, False), (True, False), (False, True)])
def test_capture_rejects_billable_flags_before_any_verification(tmp_path, monkeypatch, execute, approve):
    monkeypatch.setattr(r1, "verify", lambda *a, **kw: pytest.fail("Verification reached without both flags"))
    with pytest.raises(ValueError, match="Billable execution"):
        r1.capture(tmp_path, execute=execute, approve_billable=approve)


@pytest.mark.parametrize("enabled,reserve", [(False, False), (True, True)])
def test_guard_cleans_when_disabled_or_at_cleanup_reserve(tmp_path, monkeypatch, enabled, reserve):
    out = tmp_path / "outputs/run"
    out.mkdir(parents=True)
    now = datetime.now(UTC)
    delete_by = now + timedelta(minutes=10 if reserve else 120)
    (out / "lifecycle.json").write_text(json.dumps({"delete_by": delete_by.isoformat()}))
    reg = {"registration_sha256": "a" * 64, "coordination_root": str(tmp_path)}
    scheduled = {"schedule": {"cleanup_reserve_seconds": 1200}}
    monkeypatch.setattr(r1, "verify", lambda *a, **kw: (reg, scheduled, None))
    from fsi_ft.config import Settings
    monkeypatch.setattr(Settings, "load", lambda *a, **kw: settings())
    monkeypatch.setattr(managed, "_credential", lambda *a: None)
    monkeypatch.setattr(r0, "enabled", lambda path: enabled)
    calls = []
    monkeypatch.setattr(r1, "cleanup", lambda *a, **kw: calls.append("cleanup") or {"complete": True})
    result = r1.guard(out, root=tmp_path, sleep=lambda _: pytest.fail("Guard waited past cleanup trigger"))
    assert calls == ["cleanup"]
    assert result["trigger"] == ("cleanup_reserve" if reserve else "disabled")
    assert datetime.now(UTC) < delete_by


@pytest.mark.parametrize("real_engine,close_error", [(False, False), (True, False), (False, True)])
def test_full_capture_records_all_candidate_arms_and_fresh_headroom(tmp_path, monkeypatch, real_engine, close_error):
    """Exercise the live orchestration with simulated cloud and real prompt-search journals."""
    from fsi_ft import clients, content_safety
    from fsi_ft.config import Settings
    import azure.identity
    from labs.hc4 import prompt_search
    data = tmp_path / "data/lab00"
    (data / "hillclimb").mkdir(parents=True)
    count = 20 if real_engine else 2
    native_rows = [{"input": ("Change a PIN " if i % 2 == 0 else "Card stolen ") + str(i),
                    "gold": "yes" if i % 2 == 0 else "no"} for i in range(count)]
    split_paths = {}
    for name in ("optimizer", "development", "train", "validation", "sealed_final"):
        split_paths[name] = data / "hillclimb" / (name + ".jsonl")
        split_paths[name].write_text("\n".join(json.dumps({**r, "input": name + ": " + r["input"]}) for r in native_rows) + "\n")
    (data / "prompt.txt").write_text("Choose yes or no.")
    (data / "labels.json").write_text('["yes", "no"]')
    from fsi_ft import splits
    contract = splits.build_contract(split_paths, {name: i for i, name in enumerate(split_paths)}, root=tmp_path,
        provenance={"development_dataset_type": "synthetic", "sealed_final_dataset_type": "realistic"})
    (data / "hillclimb/contract-status.json").write_text(json.dumps(contract))
    out = tmp_path / "outputs/run"
    out.mkdir(parents=True)
    reg = {"registration_sha256": "b" * 64, "coordination_root": str(tmp_path), "timeout_seconds": 120,
        "proposer": spec(), "source_sha256": {"labs/hc4/r0.py": r0.sha(r0.ROOT / "labs/hc4/r0.py")},
        "optimizer_error_rule": prompt_search.OPTIMIZER_ERROR_RULE, "cost_policy": "planning fixture"}
    plan = SimpleNamespace(target="target", estimate_usd=lambda: 1.0)
    stages = ["optimizer_incumbent", "proposer", "optimizer_p01", "optimizer_p02", "optimizer_p03",
              "development_incumbent", "development_selected_candidate", "fresh_training_admission_G1"]
    scheduled = {"options": {"proposer_timeout_seconds": 120}, "assessment": {"packs": {"banking77": {"development_repeats": 2}}},
                 "schedule": {"selected_packs": ["banking77"], "workers": 2, "optimizer_repeats": 2,
                    "cleanup_reserve_seconds": 1200, "proposer_provisioning_seconds": 600,
                    "stages": [{"pack": "banking77", "stage": stage, "seconds": 10} for stage in stages]}}
    prompt_search.register(out / "banking77/search", "banking77", model="target", version="7", root=tmp_path,
        repeat_ids=["1", "2"], proposer={k: reg["proposer"][k] for k in ("model", "version", "deployment", "settings")})
    ids = [r["case_id"] for r in r0.load_records("banking77", root=tmp_path)]
    splits.freeze_evaluation_policy(contract, root=tmp_path, output=out / "banking77", policy={
        "metric": "accuracy", "minimum_gain": 0, "pass_threshold": 1, "agent": False, "quality_target": 1,
        "fixture": True, "slice_cases": {"yes": ids[::2], "no": ids[1::2]}, "seed": 42, "n_resamples": 1000,
        "sla": {"max_cost_per_accepted_usd": 1, "max_latency_p95_seconds": 60},
        "escalation_flags": {"applicable": False, "reason": "Synthetic fixture has no flags"}})
    monkeypatch.setattr(r1, "verify", lambda *a, **kw: (reg, scheduled, plan))
    monkeypatch.setattr(r0, "enabled", lambda *a: True)
    monkeypatch.setattr(r1, "require_guard", lambda *a: None)
    monkeypatch.setattr(Settings, "load", lambda *a, **kw: SimpleNamespace(openai_endpoint="https://example.invalid"))
    monkeypatch.setattr(managed, "_credential", lambda *a: None)
    monkeypatch.setattr(managed, "make_backend", lambda *a: None)
    class Serving:
        receipt = {"delete_by": (datetime.now(UTC) + timedelta(hours=4)).isoformat()}
        def __init__(self, *a, **kw): pass
        def create_target(self): pass
        def wait_target(self): return {"properties": {"deploymentTemplate": r0.TEMPLATE}}
    monkeypatch.setattr(managed, "ManagedServing", Serving)
    class Proposer:
        def __init__(self, *a, **kw): pass
        def start(self, *a, **kw): pass
        def observe(self): return {"observation_sha256": "a" * 64}
    monkeypatch.setattr(r1, "Proposer", Proposer)
    monkeypatch.setattr(r0, "bound_template_observation", lambda *a, **kw: {})
    monkeypatch.setattr(r0, "capture_template_observation", lambda *a, **kw: {})
    monkeypatch.setattr(r0.template_identity, "compare", lambda *a, **kw: {"status": "verified"})
    monkeypatch.setattr(azure.identity, "get_bearer_token_provider", lambda *a: lambda: "unused")
    class Client:
        def with_options(self, **kw):
            assert kw["max_retries"] == 0
            return self
        def close(self):
            if close_error:
                raise OSError("injected close failure")
    monkeypatch.setattr(clients, "make_client", lambda *a, **kw: Client())
    class Safety:
        def __init__(self, *a, **kw): pass
        def check_input(self, messages): return {"passed": True}
        def check_output(self, output): return {"passed": True}
    monkeypatch.setattr(content_safety, "ContentSafety", Safety)
    calls = []
    def chat(settings_, model, messages, **kwargs):
        calls.append((model, deepcopy(messages)))
        if model == reg["proposer"]["deployment"]:
            output = json.dumps({"candidates": [{"id": name, "suffix": "Suffix " + name} for name in prompt_search.CANDIDATE_IDS]})
        elif "Suffix" in messages[0]["content"]:
            output = "yes" if "PIN" in messages[1]["content"] else "no"
        else:
            output = "wrong"
        return clients.ChatResult(output, .01, 10, 2, 12, response_diagnostics={"finish_reason": "stop"})
    monkeypatch.setattr(clients, "chat", chat)
    heads = []
    def head(config, *args, **kwargs):
        heads.append(config)
        return {"event_id": str(len(heads)), "gates": {"G1": {"passed": True}}}
    if not real_engine:
        monkeypatch.setattr(r1.hillclimb, "evaluate_baseline", head)
        monkeypatch.setattr(r1.hillclimb, "evaluate_attempt", lambda *a, **kw: {"attempt": {"decision": "reject"}})
        monkeypatch.setattr(r0, "render_hillclimb", lambda *a, **kw: None)
    clean = []
    monkeypatch.setattr(r1, "cleanup", lambda *a, **kw: clean.append(True) or {"complete": True})
    if close_error:
        with pytest.raises(OSError, match="injected close failure"):
            r1.capture(out, execute=True, approve_billable=True, root=tmp_path)
    else:
        r1.capture(out, execute=True, approve_billable=True, root=tmp_path)
    assert len(calls) == 7 * count * 2 + 1
    assert sum(model == reg["proposer"]["deployment"] for model, _ in calls) == 1
    assert len(r1.ExperimentLedger(out / "banking77/search").attempts()) == 3
    if real_engine:
        attempts = r1.ExperimentLedger(out / "banking77").attempts()
        assert [x["attempt_id"] for x in attempts] == ["calibration-R1-incumbent", "calibration-R1-prompt", "calibration-R1-fresh-sft"]
        assert attempts[1]["decision"] == "promote"
        assert all(attempts[1]["gates"][g]["passed"] is True for g in ("G2", "G3", "G4", "G5"))
        assert attempts[2]["package"] == attempts[1]["package"]
        assert attempts[2]["gates"]["G1"]["passed"] is False  # perfect prompt leaves no training headroom
        assert (out / "banking77/hillclimb.png").exists()
        assert (out / "banking77/pareto.png").exists()
    else:
        assert [x["attempt_id"] for x in heads] == ["calibration-R1-incumbent", "calibration-R1-fresh-sft"]
    assert clean == [True]
    assert r1.read(out / "summary.json")["status"] == "complete"
    assert r1.read(out / "banking77/search/optimizer-selection.json")["winner"]["id"] == "p01"
