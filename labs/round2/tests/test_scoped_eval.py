"""O20 first-response and freeze checks use invented fixtures only."""
from copy import deepcopy
from datetime import datetime, UTC, timedelta
import json
from types import SimpleNamespace

import pytest

from labs.round2 import scoped_eval as s
from labs.round2.tests.test_evaluate import record


def fixture(tmp_path, monkeypatch):
    selection = tmp_path / "selection.json"
    options = {"reasoning_effort": "high", "max_completion_tokens": 8192, "temperature": 1}
    selection.write_text(json.dumps({"packs": ["b-code"], "tracks": {"b": {"pack": "b-code", "model": "fixture-model",
        "request_options": options, "gate_status": "passed", "exploratory": False}}}), encoding="utf-8")
    monkeypatch.setattr(s.scoped_select, "check", lambda receipt, root: receipt)
    authority = tmp_path / "approval.json"
    answer = {"id": "Q64", "task": "T78", "status": "answered", "answered_by": "copilot",
              "decision": "approve_o20_scoped_measurement", "answer": "invented test only"}
    authority.write_text(json.dumps(answer), encoding="utf-8")
    monkeypatch.setattr(s, "dataset_files", lambda *args: {})
    monkeypatch.setitem(s.evaluate.SIZES, "sealed-v2", 3)
    end = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
    plan = {"schema_version": 1, "task": "T78", "id": "fixture-scoped", "samples_per_item": 1,
            "approval": {"approved_by": "copilot", "status": "approved", "question_id": "Q64", "scope": answer["answer"],
                         "answer_sha256": s.canonical_hash(answer["answer"])},
            "approval_ref": {"path": "approval.json", "sha256": s.digest(authority)},
            "selection_ref": {"path": "selection.json", "sha256": s.digest(selection)},
            "sources": s.source_files(tmp_path), "files": {}, "splits": ["sealed-v2"],
            "packs": {"b-code": {"qualification": "passes_validation_gate",
                "options": options,
                "models": {role: {"deployment": "fixture-" + role, "serving": "managed" if role == "base" else "serverless",
                    "model": "fixture-model", "identity": {"id": "fixture-" + role}, "delete_by": end,
                    "lifecycle_receipt": "fixture-receipt.json"} for role in s.ROLES}}}}
    records = [record(i, split="sealed-v2", pack="b-code") for i in range(3)]
    loaded = []
    def loader(*args, **kwargs):
        loaded.append(True)
        return deepcopy(records)
    calls = []
    def capture(client, contract, settings=None):
        assert settings is None  # Never sanitize or rewrite model answers before scoring.
        calls.append(deepcopy(contract))
        return {"output": '{"code":"A"}', "error": None, "attempts": 1, "sdk_max_retries": 0,
                "prompt_tokens": 5, "completion_tokens": 4, "total_tokens": 9,
                "latency_seconds": .1, "finish_reason": "stop"}
    monkeypatch.setattr(s.infer, "_capture", capture)
    opts = {"root": tmp_path, "settings": SimpleNamespace(), "client": object(),
            "identity_reader": lambda settings, model: model["identity"], "loader": loader,
            "enabled_check": lambda: None, "concurrency": 1}
    return plan, opts, calls, loaded, records


def test_scope_approval_and_freeze_precede_loader(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match="Freeze the plan"):
        s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert loaded == [] and calls == []
    plan["approval"]["status"] = "pending"
    with pytest.raises(ValueError, match="lead must approve"):
        s.freeze(plan, tmp_path)
    assert loaded == []


def test_failed_gate_measurement_requires_explicit_disposition(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    plan["packs"]["b-code"]["qualification"] = "failed_gate_exploratory"
    with pytest.raises(ValueError, match="exploratory measurement approval"):
        s.freeze(plan, tmp_path)
    plan["approval"]["allow_failed_gate_measurement"] = True
    with pytest.raises(ValueError, match="did not authorize"):
        s.freeze(plan, tmp_path)
    authority = tmp_path / "approval.json"
    answer = s.read(authority)
    answer["decision"] = "allow_failed_gate_measurement"
    authority.write_text(json.dumps(answer), encoding="utf-8")
    plan["approval_ref"]["sha256"] = s.digest(authority)
    selection = tmp_path / "selection.json"
    selected = s.read(selection)
    selected["tracks"]["b"].update(gate_status="failed", exploratory=True)
    selection.write_text(json.dumps(selected), encoding="utf-8")
    plan["selection_ref"]["sha256"] = s.digest(selection)
    s.freeze(plan, tmp_path)


def test_full_capture_reuses_first_answers_without_retry(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    s.freeze(plan, tmp_path)
    first = s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    second = s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert first == second and len(calls) == 3 and len(loaded) == 1
    assert first["summary"]["accuracy"] == 1
    assert all([m["role"] for m in c["messages"]] == ["system", "user"] for c in calls)
    assert all(c["options"] == plan["packs"]["b-code"]["options"] for c in calls)


def test_partial_dispatch_blocks_replay_and_new_items(tmp_path, monkeypatch):
    plan, opts, calls, loaded, records = fixture(tmp_path, monkeypatch)
    plan_sha = s.freeze(plan, tmp_path)
    directory = tmp_path / "outputs/round2/scoped/fixture-scoped/b-code/round2/sealed-v2"
    def crash(contract):
        raise RuntimeError("lost process after dispatch")
    with pytest.raises(RuntimeError):
        s.response_once(records[1], plan_sha=plan_sha, pack="b-code", role="round2", split="sealed-v2",
            spec=plan["packs"]["b-code"], directory=directory, call=crash, before_call=lambda: None)
    with pytest.raises(s.infer.PendingInferenceError, match="entire capture cell"):
        s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert calls == []


def test_error_and_empty_outputs_stay_in_denominator(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    def capture(client, contract, settings=None):
        calls.append(contract)
        n = len(calls)
        return {"output": '' if n < 3 else '{"code":"A"}',
                "error": {"type": "TimeoutError"} if n == 1 else None,
                "latency_seconds": .1, "prompt_tokens": None, "completion_tokens": None,
                "finish_reason": None, "attempts": 1, "sdk_max_retries": 0}
    monkeypatch.setattr(s.infer, "_capture", capture)
    s.freeze(plan, tmp_path)
    result = s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert len(calls) == 3 and result["summary"]["first_attempt_n"] == 3
    assert result["summary"]["request_error_n"] == 1
    assert result["summary"]["empty_n"] == 1 and result["summary"]["invalid_n"] == 2


def test_report_distinguishes_unmeasured_from_no_difference(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    s.freeze(plan, tmp_path)
    missing = s.report(plan, tmp_path)
    assert missing["cells"][0]["status"] == "unmeasured"
    assert "comparison" not in missing["cells"][0]
    for role in s.ROLES:
        s.capture(plan, "b-code", role, "sealed-v2", **opts)
    report = s.report(plan, tmp_path)
    cell = report["cells"][0]
    assert cell["comparison"]["accuracy"]["conclusion"] == "no significant difference"
    assert cell["comparison"]["accuracy"]["n"] == 3
    assert len(loaded) == 2  # Reporting opened no dataset.


def test_report_rejects_altered_raw_response(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    s.freeze(plan, tmp_path)
    s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    path = tmp_path / "evidence/round2/scoped/fixture-scoped/b-code/round2/sealed-v2/raw.json"
    raw = s.read(path)
    raw[0]["response"]["output"] = '{"code":"B"}'
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="content changed"):
        s.report(plan, tmp_path)


def test_changed_selection_or_source_blocks_load(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    s.freeze(plan, tmp_path)
    plan["sources"]["labs/round2/scoped_eval.py"] = "changed"
    with pytest.raises(ValueError, match="source changed"):
        s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert not loaded and not calls


def test_expired_identity_blocks_load(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    plan["packs"]["b-code"]["models"]["round2"]["delete_by"] = datetime.now(UTC).isoformat()
    s.freeze(plan, tmp_path)
    with pytest.raises(ValueError, match="deletion deadline"):
        s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert not loaded and not calls


def test_live_incarnation_change_blocks_load(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    opts["identity_reader"] = lambda *args: {"changed": True}
    s.freeze(plan, tmp_path)
    with pytest.raises(ValueError, match="incarnation differs"):
        s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert not loaded and not calls


def test_approval_scope_is_exactly_bound_to_answer(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    plan["approval"]["scope"] = "different permission"
    with pytest.raises(ValueError, match="answered Q64 receipt"):
        s.freeze(plan, tmp_path)
    assert not loaded and not calls


@pytest.mark.parametrize("change", ["model", "options", "qualification"])
def test_plan_cannot_substitute_validation_winner(tmp_path, monkeypatch, change):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    spec = plan["packs"]["b-code"]
    if change == "model":
        spec["models"]["round2"]["model"] = "other-trained-model"
    elif change == "options":
        spec["options"]["reasoning_effort"] = "medium"
    else:
        selection = tmp_path / "selection.json"
        value = s.read(selection)
        value["tracks"]["b"].update(gate_status="failed", exploratory=True)
        selection.write_text(json.dumps(value), encoding="utf-8")
        plan["selection_ref"]["sha256"] = s.digest(selection)
    with pytest.raises(ValueError, match="differs from validation selection"):
        s.freeze(plan, tmp_path)
    assert not loaded and not calls


def test_capture_rebuilds_selection_but_report_reads_no_dataset(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    s.freeze(plan, tmp_path)
    def reject(*args, **kwargs):
        raise ValueError("raw validation changed")
    monkeypatch.setattr(s.scoped_select, "check", reject)
    with pytest.raises(ValueError, match="raw validation changed"):
        s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert s.report(plan, tmp_path)["cells"][0]["status"] == "unmeasured"
    assert not loaded and not calls


def test_public_scan_never_rewrites_invented_email():
    value = {"output": '{"email":"synthetic@example.test"}'}
    original = deepcopy(value)
    s.public_safe(value, SimpleNamespace())
    assert value == original
    with pytest.raises(ValueError, match="public archive refused"):
        s.public_safe({"output": "private-account-marker"}, SimpleNamespace(account_name="private-account-marker"))


def test_managed_live_service_creation_is_pinned(tmp_path, monkeypatch):
    from labs.lab00 import managed_base as mb
    from labs.round2 import scoped_host
    created = datetime.now(UTC).isoformat()
    receipt = {"name": "fixture-base", "account_sha256": "fixture-account", "created_at": created,
               "create_requested_at": created, "accepted_at": created, "request": {"fixture": True},
               "delete_by": created, "deployment": {"systemData": {"createdAt": "original-service-creation"}}}
    monkeypatch.setattr(s, "ROOT", tmp_path)
    monkeypatch.setattr(s.previous, "read_managed_receipt", lambda path: receipt)
    monkeypatch.setattr(s.previous, "check_live_receipt", lambda *args: None)
    monkeypatch.setattr(mb, "account_fingerprint", lambda cfg: "fixture-account")
    monkeypatch.setattr(mb, "verify_owned", lambda *args: None)
    class FakeArm:
        client = SimpleNamespace(close=lambda: None)
        def __init__(self, settings):
            pass
        def get(self):
            return {"name": "fixture-base", "properties": {"provisioningState": "Succeeded"},
                    "systemData": {"createdAt": "replacement-service-creation"}}
    monkeypatch.setattr(scoped_host, "ScopedManagedArm", FakeArm)
    with pytest.raises(ValueError, match="creation differs"):
        s.live_identity(SimpleNamespace(), {"serving": "managed", "deployment": "fixture-base",
            "lifecycle_receipt": "ignored-receipt.json", "model": mb.MODEL, "delete_by": created})


def o20_authority(plan, tmp_path):
    path = tmp_path / "approval.json"
    value = {"id": "O20", "task_id": "T78", "approved_by": "copilot",
             "text": "Invented fixture: measure passed-gate pilots against base on sealed-v2."}
    path.write_text(json.dumps(value), encoding="utf-8")
    plan["approval_ref"]["sha256"] = s.digest(path)
    plan["approval"].update(question_id="O20", scope=value["text"], answer_sha256=s.canonical_hash(value["text"]))


def test_o20_directly_authorizes_passed_b_without_pending_q64(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    o20_authority(plan, tmp_path)
    s.freeze(plan, tmp_path)
    result = s.capture(plan, "b-code", "round2", "sealed-v2", **opts)
    assert result["complete"] and len(calls) == 3
    assert "Q64" not in json.dumps(plan["approval"])


@pytest.mark.parametrize("change", ["extra_split", "failed_gate", "failed_gate_permission"])
def test_o20_direct_scope_cannot_expand(tmp_path, monkeypatch, change):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    o20_authority(plan, tmp_path)
    if change == "extra_split":
        plan["splits"].append("test")
    elif change == "failed_gate":
        plan["packs"]["b-code"]["qualification"] = "failed_gate_exploratory"
    else:
        plan["approval"]["allow_failed_gate_measurement"] = True
    with pytest.raises(ValueError, match="passed-gate sealed-v2 measurement only"):
        s.freeze(plan, tmp_path)
    assert not loaded and not calls


def test_o20_exact_instruction_and_task_binding(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    o20_authority(plan, tmp_path)
    plan["approval"]["scope"] += " plus extra work"
    with pytest.raises(ValueError, match="exact O20 instruction"):
        s.freeze(plan, tmp_path)
    assert not loaded and not calls


def test_selection_tracks_cannot_exceed_capture_plan(tmp_path, monkeypatch):
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    selection = tmp_path / "selection.json"
    value = s.read(selection)
    value["packs"].append("a-extract")
    value["tracks"]["a"] = {"pack": "a-extract"}
    selection.write_text(json.dumps(value), encoding="utf-8")
    plan["selection_ref"]["sha256"] = s.digest(selection)
    with pytest.raises(ValueError, match="exactly the plan's packs and tracks"):
        s.freeze(plan, tmp_path)
    assert not loaded and not calls


def test_managed_capture_identity_preserves_inherited_cli_environment(tmp_path, monkeypatch):
    import os
    from labs.lab00 import managed_base as mb
    from labs.round2 import scoped_host
    created = datetime.now(UTC).isoformat()
    receipt = {"name": "fixture-base", "account_sha256": "fixture-account", "created_at": created,
               "create_requested_at": created, "accepted_at": created, "request": {"fixture": True},
               "delete_by": created, "deployment": {"systemData": {"createdAt": created}}}
    monkeypatch.setattr(s, "ROOT", tmp_path)
    monkeypatch.setattr(s.previous, "read_managed_receipt", lambda path: receipt)
    monkeypatch.setattr(s.previous, "check_live_receipt", lambda *args: None)
    monkeypatch.setattr(mb, "account_fingerprint", lambda cfg: "fixture-account")
    monkeypatch.setattr(mb, "verify_owned", lambda *args: None)
    credentials = []
    def credential(**kwargs):
        credentials.append(kwargs)
        return object()
    monkeypatch.setattr(mb, "AzureCliCredential", credential)
    monkeypatch.setattr(mb, "get_bearer_token_provider", lambda *args: lambda: "fixture-unused-token")
    monkeypatch.setattr(mb.httpx, "Client", lambda **kwargs: SimpleNamespace(close=lambda: None))
    monkeypatch.setattr(scoped_host.ScopedManagedArm, "get", lambda self: {
        "name": "fixture-base", "properties": {"provisioningState": "Succeeded"},
        "systemData": {"createdAt": created}})
    monkeypatch.setenv("AZURE_CONFIG_DIR", "inherited-profile")
    settings = SimpleNamespace(tenant_id="fixture-tenant", subscription_id="fixture-subscription",
                               account_resource_id="/fixture/account",
                               azure_config_dir="must-not-replace-inherited-profile")
    result = s.live_identity(settings, {"serving": "managed", "deployment": "fixture-base",
        "lifecycle_receipt": "ignored-receipt.json", "model": mb.MODEL, "delete_by": created})
    assert result["service_created_at"] == created
    assert credentials == [{"subscription": "fixture-subscription", "process_timeout": 120}]
    assert os.environ["AZURE_CONFIG_DIR"] == "inherited-profile"


def test_capture_credential_pins_tenant_and_subscription_without_profile_change(tmp_path, monkeypatch):
    import os
    import base64
    from contextlib import nullcontext
    from labs.lab00 import managed_base as mb
    from fsi_ft import clients
    plan, opts, calls, loaded, _ = fixture(tmp_path, monkeypatch)
    credentials, warmed = [], []
    def get_token(*scopes, **kwargs):
        warmed.append((scopes, kwargs))
        payload = base64.urlsafe_b64encode(json.dumps({"tid": "fixture-tenant"}).encode()).decode().rstrip("=")
        return SimpleNamespace(token="e30." + payload + ".fixture", expires_on=4_000_000_000)
    def credential(**kwargs):
        credentials.append(kwargs)
        return SimpleNamespace(get_token=get_token)
    monkeypatch.setattr(mb, "AzureCliCredential", credential)
    monkeypatch.setattr(clients, "make_client", lambda *args, **kwargs: nullcontext(object()))
    monkeypatch.setenv("AZURE_CONFIG_DIR", "inherited-profile")
    opts.update(client=None, settings=SimpleNamespace(tenant_id="fixture-tenant", subscription_id="fixture-subscription",
        azure_config_dir="must-not-replace-inherited-profile"))
    s.freeze(plan, tmp_path)
    assert s.capture(plan, "b-code", "round2", "sealed-v2", **opts)["complete"]
    assert credentials == [{"subscription": "fixture-subscription", "process_timeout": 120}]
    assert warmed == [((clients.TOKEN_SCOPE,), {})]
    assert os.environ["AZURE_CONFIG_DIR"] == "inherited-profile"


def test_source_freeze_includes_runtime_client_host_and_scoring_dependencies():
    sources = s.source_files()
    assert {"labs/round2/scoped_host.py", "labs/lab00/managed_base.py", "labs/round2/scoped_select.py",
            "harness/fsi_ft/clients.py", "harness/fsi_ft/evaluate.py"} <= set(sources)
