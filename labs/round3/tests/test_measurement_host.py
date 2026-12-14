"""Fresh selected/comparator lifecycle tests with fake ARM and metadata only."""
from contextlib import nullcontext
from copy import deepcopy
from dataclasses import replace
import errno
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.round3 import measurement_host as h
from labs.round3.tests.test_host import config

OP = "a-extract-r3-01"


@pytest.fixture
def world(tmp_path, monkeypatch):
    settings = config()
    ticks, calls, resources = [10000.], [], {}
    monkeypatch.setattr(h, "enabled", lambda *a: None)
    monkeypatch.setattr(h, "resource_lock", lambda name="resources.lock": nullcontext())
    monkeypatch.setattr(h.time, "time", lambda: ticks[0])
    monkeypatch.setattr(h.time, "monotonic", lambda: ticks[0])
    monkeypatch.setattr(h.recovery_validation, "_committed", lambda root, name: (root / name).read_bytes())
    def put(relative, value, *, raw=False):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        content = value if raw else json.dumps(value).encode()
        path.write_bytes(content)
        return {"path": relative, "sha256": hashlib.sha256(content).hexdigest()}
    for source in h.SOURCES:
        put(source, ("# fixture " + source).encode(), raw=True)
    put(h.PRICE_FILE, {"prices": {"tuned": {"hosting_per_hour": .3}, "oss120b": {"hosting_per_hour": 0.},
        "frontier": {"hosting_per_hour": 0., "model_version": "2026-09-03"}}})
    artifact_ref = put("evidence/round3/fixture-artifact.json", {"fixture": "artifact lineage"})
    selected = {"model": {"format": "OpenAI-OSS", "name": "gpt-oss-20b-11.ft-fixture-model"},
        "candidate_id": "a-extract-e1-lr03-bs1-r1", "selection_reference": None,
        "request_options": {"max_completion_tokens": 8192, "reasoning_effort": "medium", "temperature": 1},
        "artifact_files": {artifact_ref["path"]: artifact_ref["sha256"]}}
    original_artifact = h.artifact
    def artifact(settings, pack, role, selection_reference, **kwargs):
        result = deepcopy(selected)
        result["selection_reference"] = selection_reference
        if role == "oss120b": result["model"] = {"format": "OpenAI-OSS", "name": "gpt-oss-120b"}
        elif role == "frontier": result["model"] = {"format": "OpenAI", "name": "gpt-6-astra", "version": "2026-09-03"}
        return result
    monkeypatch.setattr(h, "artifact", artifact)
    limits = [{"key": "request", "count": 100, "renewalPeriod": 60},
              {"key": "token", "count": 100000, "renewalPeriod": 60}]
    workload = {"requests": 400, "message_bytes_ceiling": 10000, "latency_seconds": 2, "rate_limits": limits}
    def prepare(role="round3", *, cfg=settings, operation=OP):
        value = h.prepare(cfg, "a-extract", role, operation_id=operation, workload=workload, root=tmp_path)
        return h.publish(value, root=tmp_path), value
    reference, spec = prepare()
    original_guard_ready = h.guard_ready
    def guard_plan(spec, reference):
        return {"task": "T83", "operation_id": spec["operation_id"], "spec_reference": reference,
            "spec_sha256": spec["spec_sha256"], "created_epoch": 10000.,
            "launch_until_epoch": 10000. + h.START_GRACE,
            "final_until_epoch": 10000. + h.START_GRACE + spec["lifetime_seconds"] + 2 * h.CLEANUP_MARGIN}
    monkeypatch.setattr(h, "guard_ready", lambda spec, reference, **kwargs: guard_plan(spec, reference))
    def get(settings, name, **kwargs):
        assert settings.azure_config_dir == ""
        calls.append(("GET", name))
        if name not in resources:
            raise h.deploy.ArmError("fixture absent", not_found=True)
        return deepcopy(resources[name])
    def request(settings, method, path, *, body=None, **kwargs):
        assert settings.azure_config_dir == ""
        name = path.rsplit("/", 1)[-1]
        calls.append((method, name))
        if method == "PUT":
            operation = name.removeprefix("fsi-r3-measure-")
            local, public = h.paths(operation, root=tmp_path)
            intent, state = h.read(public / "intent.json"), h.read(local / "state.json")
            assert state["put_dispatched"] and state["intent_sha256"] == h.canonical_hash(intent)
            rows = h.read_registry(tmp_path / "evidence/RESOURCES.md")
            assert any(row.name == name and row.owner_task == "T83" for row in rows)
            assert "T83 measurement hosting" in (tmp_path / "evidence/SPEND.md").read_text()
            resources[name] = {"name": name, "id": path, **deepcopy(body), "systemData": {"createdAt": h.date(ticks[0])}}
            resources[name]["properties"].update(provisioningState="Succeeded", rateLimits=deepcopy(limits))
        elif method == "DELETE": resources.pop(name, None)
        else: raise AssertionError(method)
        return deepcopy(resources.get(name, {}))
    monkeypatch.setattr(h.deploy, "get_deployment", get)
    monkeypatch.setattr(h.deploy, "arm_request", request)
    def sleep(seconds): ticks[0] += seconds
    return SimpleNamespace(root=tmp_path, settings=settings, ticks=ticks, calls=calls, resources=resources,
        put=put, selected=selected, spec=spec, reference=reference, sleep=sleep, prepare=prepare,
        original_artifact=original_artifact, workload=workload, original_guard_ready=original_guard_ready,
        guard_plan=guard_plan)


def run(world, sleep=None, *, cfg=None, reference=None):
    return h.run(cfg or world.settings, reference or world.reference, root=world.root,
        sleep=sleep or (lambda seconds: world.sleep(max(900, seconds))))


def stop_on_ready(world, callback=None, *, operation=OP):
    def stop(seconds):
        if callback: callback()
        h.save(h.paths(operation, root=world.root)[0] / "stop.json", {"task": "T83"})
        world.sleep(seconds)
    return stop


def test_full_lifetime_has_one_put_exact_cleanup_and_single_settled_entry(world):
    (world.root / "evidence/SPEND.md").write_bytes(b"# Unrelated\r\nretained\r\n")
    result = run(world)
    assert result["status"] == "deleted" and result["delete_by_epoch"] == 24400
    assert not world.resources
    assert [method for method, _ in world.calls].count("PUT") == 1
    assert [method for method, _ in world.calls].count("DELETE") == 1
    spend = (world.root / "evidence/SPEND.md").read_bytes()
    assert spend.startswith(b"# Unrelated\r\nretained\r\n")
    assert spend.count(b"<!-- T83 measurement hosting") == 1 and b"settled estimate" in spend
    assert h.read_registry(world.root / "evidence/RESOURCES.md")[0].status == "deleted"
    with pytest.raises(ValueError, match="cannot be reused"):
        run(world)
    assert [method for method, _ in world.calls].count("PUT") == 1


@pytest.mark.parametrize("role", ["round1", "round2", "round3", "oss120b", "frontier"])
def test_generic_serverless_role_preserves_model_format_version_and_identity(world, role):
    operation = "role-" + role
    reference, spec = world.prepare(role, operation=operation)
    observed = []
    def check():
        identity = h.identity(world.settings, operation, root=world.root)
        assert identity["model"] == spec["model"] and identity["sku"] == spec["sku"]
        assert set(identity) == {"deployment", "model", "created_at", "sku", "account_sha256",
            "endpoint_sha256", "tenant_sha256", "rate_limits"}
        assert not (h.paths(operation, root=world.root)[1] / "state.json").exists()
        observed.append(identity)
    assert run(world, stop_on_ready(world, check, operation=operation), reference=reference)["status"] == "deleted"
    assert len(observed) == 1


def test_secondary_settings_bind_only_their_exact_account_and_endpoint(world):
    secondary = replace(world.settings, account_name="secondary-fixture", openai_endpoint="https://secondary.example/openai/v1")
    reference, _ = world.prepare(cfg=secondary, operation="secondary-01")
    with pytest.raises(ValueError, match="identity changed"):
        run(world, cfg=world.settings, reference=reference)
    assert not world.calls
    result = run(world, stop_on_ready(world, operation="secondary-01"), cfg=secondary, reference=reference)
    assert result["status"] == "deleted" and result["account_sha256"] == h.binding(secondary)["account_sha256"]


def test_existing_name_never_adopted(world):
    world.resources[world.spec["name"]] = {"foreign": True}
    with pytest.raises(ValueError, match="existing deployment"):
        run(world)
    assert all(method == "GET" for method, _ in world.calls)
    assert not (h.paths(OP, root=world.root)[1] / "intent.json").exists()


@pytest.mark.parametrize("field", ["model", "format", "version", "created", "tag", "owner", "account", "capacity"])
def test_foreign_or_replaced_incarnation_never_deleted(world, field):
    def corrupt():
        value = world.resources[world.spec["name"]]
        if field == "model": value["properties"]["model"]["name"] = "foreign"
        elif field == "format": value["properties"]["model"]["format"] = "foreign"
        elif field == "version":
            # Add then change an originally requested version in intent: a
            # changed immutable intent cannot agree with its state/tag.
            local, public = h.paths(OP, root=world.root)
            intent = h.read(public / "intent.json"); intent["model"]["version"] = "foreign"
            (public / "intent.json").write_text(json.dumps(intent))
        elif field == "created": value["systemData"]["createdAt"] = h.date(world.ticks[0] + 1)
        elif field == "tag": value["tags"][h.TAG] = "foreign"
        elif field == "owner": value["tags"]["owner-task"] = "another"
        elif field == "account": value["id"] = "/foreign/account/deployments/" + world.spec["name"]
        else: value["sku"]["capacity"] = 1
    with pytest.raises(ValueError):
        run(world, stop_on_ready(world, corrupt))
    assert not any(method == "DELETE" for method, _ in world.calls)
    assert h.read_registry(world.root / "evidence/RESOURCES.md")[0].status == "active"


def test_ambiguous_put_never_replayed_or_settled_to_zero(world, monkeypatch):
    original = h.deploy.arm_request
    def uncertain(settings, method, path, **kwargs):
        if method == "PUT":
            world.calls.append((method, path.rsplit("/", 1)[-1]))
            raise TimeoutError("fixture ambiguity")
        return original(settings, method, path, **kwargs)
    monkeypatch.setattr(h.deploy, "arm_request", uncertain)
    with pytest.raises(TimeoutError, match="readiness window"):
        run(world)
    public = h.paths(OP, root=world.root)[1]
    state, before = h.read(public / "state.json"), (public / "intent.json").read_bytes()
    assert state["status"] == "needs_reconciliation"
    assert "settled" not in (world.root / "evidence/SPEND.md").read_text()
    world.ticks[0] = state["delete_by_epoch"]
    with pytest.raises(ValueError, match="cannot be renewed"):
        run(world)
    assert (public / "intent.json").read_bytes() == before
    assert [method for method, _ in world.calls].count("PUT") == 1


def test_lost_delete_response_is_reconciled_by_get(world, monkeypatch):
    original = h.deploy.arm_request
    def lost(settings, method, path, **kwargs):
        value = original(settings, method, path, **kwargs)
        if method == "DELETE": raise TimeoutError("fixture response lost")
        return value
    monkeypatch.setattr(h.deploy, "arm_request", lost)
    result = run(world, stop_on_ready(world))
    assert result["status"] == "deleted" and result["delete_error_type"] == "TimeoutError"


def test_failed_get_is_not_absence(world, monkeypatch):
    def fail():
        def get(*a, **kw): raise h.deploy.ArmError("fixture throttled", error_code="TooManyRequests")
        monkeypatch.setattr(h.deploy, "get_deployment", get)
    with pytest.raises(h.deploy.ArmError):
        run(world, stop_on_ready(world, fail))
    state = h.read(h.paths(OP, root=world.root)[1] / "state.json")
    assert state["status"] == "cleanup_unconfirmed" and "absent_at" not in state
    assert "settled" not in (world.root / "evidence/SPEND.md").read_text()


@pytest.mark.parametrize("defect", ["stale", "stopped", "margin", "source"])
def test_dispatch_requires_current_owner_margin_and_frozen_implementation(world, defect):
    def check():
        local, _ = h.paths(OP, root=world.root)
        if defect == "stale": world.ticks[0] += h.HEARTBEAT_MAX_AGE + 1
        elif defect == "stopped": h.save(local / "stop.json", {})
        elif defect == "margin": world.ticks[0] = 24400 - h.CLEANUP_MARGIN - 150
        else: (world.root / h.SOURCES[0]).write_bytes(b"# changed")
        with pytest.raises(ValueError):
            h.identity(world.settings, OP, root=world.root)
    result = run(world, stop_on_ready(world, check))
    assert result["status"] == "deleted"


def test_process_lock_is_exclusive_and_does_not_treat_file_as_live(world):
    assert not h.owner_alive(OP, root=world.root)
    with h.owner_lock(OP, root=world.root):
        assert h.owner_alive(OP, root=world.root)
        with pytest.raises(OSError): run(world)
    assert not h.owner_alive(OP, root=world.root)
    assert not world.calls


def test_low_live_quota_cleans_up_before_capture(world, monkeypatch):
    original = h.deploy.get_deployment
    def limited(settings, name, **kwargs):
        value = original(settings, name, **kwargs)
        value["properties"]["rateLimits"][1]["count"] = 1
        return value
    monkeypatch.setattr(h.deploy, "get_deployment", limited)
    with pytest.raises(ValueError, match="Live quota"):
        run(world)
    assert h.read(h.paths(OP, root=world.root)[1] / "state.json")["status"] == "deleted"


def test_preparation_refuses_unaffordable_time_envelope_without_cloud(world):
    workload = {**world.workload, "requests": 50000}
    with pytest.raises(ValueError, match="do not fit"):
        h.prepare(world.settings, "a-extract", "round3", operation_id="too-many", workload=workload, root=world.root)
    assert not world.calls


def test_changed_or_uncommitted_spec_prevents_first_cloud_read(world, monkeypatch):
    path = world.root / world.reference["path"]
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="bytes changed"):
        run(world)
    assert not world.calls


def test_real_artifact_adapter_uses_recovery_selection_and_secondary_lineage(world, monkeypatch):
    spec = {"task": "T83", "inputs": {pack: {} for pack in h.evaluate.PACKS}, "epochs": [1, 2, 3],
        "learning_rate_multiplier": .3, "selection": {"n_per_pack": 300},
        "request_options": {pack: {"max_completion_tokens": 8192, "temperature": 1,
            "reasoning_effort": "medium" if pack.endswith("extract") else "high"} for pack in h.evaluate.PACKS}}
    world.put(h.recovery_validation.REGISTRATION, spec)
    chosen = {"candidate_id": "a-extract-e1-lr03-bs1-r1", "model": world.selected["model"]["name"], "job_id": "ftjob-fixture"}
    selection_ref = world.put("evidence/round3/recovery/bs1-r1/selection/a-extract.json", {"fixture": "choice"})
    monkeypatch.setattr(h.heldout, "_selection", lambda *a, **k: ({"selections": {"a-extract": {"selected": chosen}}}, spec, {}))
    training_ref = world.put("evidence/round3/recovery/bs1-r1/training/a-extract-e1-lr03-bs1-r1/status.json",
        {"status": "succeeded", "fine_tuned_model": chosen["model"], "id": chosen["job_id"]})
    calls = []
    def checked(cid, *, root, settings):
        calls.append((cid, settings.account_name))
        return {"status": h.read(root / training_ref["path"]), "training_references": {"status": training_ref}}
    monkeypatch.setattr(h.candidate_lineage, "checked_training", checked)
    target = replace(world.settings, account_name="secondary-fixture", openai_endpoint="https://secondary.example/openai/v1")
    result = world.original_artifact(target, "a-extract", "round3", selection_ref, root=world.root)
    assert result["model"]["name"] == chosen["model"] and training_ref["path"] in result["artifact_files"]
    assert calls == [(chosen["candidate_id"], "secondary-fixture")]


@pytest.fixture
def original_choice(world, monkeypatch):
    """Use the real original admission and host proof, with invented metadata."""
    cid, suffix = "a-extract-e1-lr03", "fsi-r3-a-extract-e1-lr03-fixture"
    spec = {"task": "T83", "inputs": {pack: {} for pack in h.evaluate.PACKS}, "epochs": [1, 2, 3],
        "learning_rate_multiplier": .3, "selection": {"n_per_pack": 300},
        "request_options": {pack: {"max_completion_tokens": 8192, "temperature": 1,
            "reasoning_effort": "medium" if pack.endswith("extract") else "high"} for pack in h.evaluate.PACKS}}
    world.put(h.recovery_validation.REGISTRATION, spec)
    intent = {"task": "T83", "candidate_id": cid, "pack": "a-extract", "account_sha256": h.train.account_hash(world.settings),
        "hyperparameters": {"n_epochs": 1, "learning_rate_multiplier": .3}, "training_file": "file-train",
        "validation_file": "file-val", "suffix": suffix, "preregistration_sha256": "b" * 64}
    response = {"id": "ftjob-original", "created_at": 1000, "model": "gpt-oss-20b",
        **{key: intent[key] for key in ("training_file", "validation_file", "suffix")}}
    model = "gpt-oss-20b-11.ft-original-" + suffix
    status = {**response, "status": "succeeded", "fine_tuned_model": model}
    summary = {"task": "T83", "candidate_id": cid, "status": "succeeded", "job_id": response["id"],
        "fine_tuned_model": model, "model": response["model"], "requested_hyperparameters": intent["hyperparameters"],
        "preregistration_sha256": intent["preregistration_sha256"]}
    directory = "evidence/round3/training/" + cid + "/"
    for name, value in (("intent.json", intent), ("submit.json", {**intent, "response": response}),
                        ("status.json", status), ("summary.json", summary)):
        world.put(directory + name, value)
    contract = {"api_version": h.train.jobs.API_VERSION,
        "endpoint_sha256": hashlib.sha256(world.settings.openai_endpoint.encode()).hexdigest(),
        "extra_body": {"trainingType": "GlobalStandard"}, "model": "gpt-oss-20b",
        **{key: intent[key] for key in ("suffix", "training_file", "validation_file")},
        "method": {"type": "supervised", "supervised": {"hyperparameters": intent["hyperparameters"]}}}
    journal = "outputs/round3/training/" + cid + "/job.json"
    world.put(journal, {"status": "recorded", "contract": contract, "response": response})
    monkeypatch.setattr(h.train, "PUBLIC", world.root / "evidence/round3")
    monkeypatch.setattr(h.train, "LOCAL", world.root / "outputs/round3")
    chosen = {"candidate_id": cid, "model": model, "job_id": response["id"]}
    reference = world.put("evidence/round3/selection/a-extract.json", {"fixture": "original validation choice"})
    monkeypatch.setattr(h.heldout, "_selection", lambda *a, **k: ({"selections": {"a-extract": {"selected": chosen}}}, spec, {}))
    monkeypatch.setattr(h.candidate_lineage, "checked_training", lambda *a, **k: pytest.fail("Original proof is not recovery proof"))
    return SimpleNamespace(chosen=chosen, reference=reference, directory=directory, journal=journal)


def test_original_selection_uses_original_admission_and_all_committed_training_receipts(world, original_choice):
    result = world.original_artifact(world.settings, "a-extract", "round3", original_choice.reference, root=world.root)
    assert result["candidate_id"] == original_choice.chosen["candidate_id"]
    assert result["model"]["name"] == original_choice.chosen["model"]
    for name in ("intent.json", "submit.json", "status.json", "summary.json"):
        relative = original_choice.directory + name
        assert result["artifact_files"][relative] == hashlib.sha256((world.root / relative).read_bytes()).hexdigest()
    assert not world.calls


@pytest.mark.parametrize("change", ["selected_model", "selected_job", "account", "journal", "committed_receipt"])
def test_original_selection_rejects_different_identity_journal_or_committed_receipt(world, original_choice, monkeypatch, change):
    settings = world.settings
    if change == "selected_model": original_choice.chosen["model"] += "-different"
    elif change == "selected_job": original_choice.chosen["job_id"] = "ftjob-different"
    elif change == "account": settings = replace(settings, account_name="secondary-fixture")
    elif change == "journal":
        value = h.read(world.root / original_choice.journal)
        value["contract"]["endpoint_sha256"] = "c" * 64
        world.put(original_choice.journal, value)
    else:
        committed = h.recovery_validation._committed
        monkeypatch.setattr(h.recovery_validation, "_committed", lambda root, name:
            committed(root, name) + (b"\n" if name == original_choice.directory + "status.json" else b""))
    with pytest.raises(ValueError):
        world.original_artifact(settings, "a-extract", "round3", original_choice.reference, root=world.root)
    assert not world.calls


@pytest.mark.parametrize("role", ["round1", "round2", "oss120b", "frontier"])
def test_real_primary_artifact_adapter_checks_inventory_source_and_forbids_secondary(world, monkeypatch, role):
    options = {pack: {"max_completion_tokens": 8192, "temperature": 1,
        "reasoning_effort": "medium" if pack.endswith("extract") else "high"} for pack in h.evaluate.PACKS}
    world.put(h.recovery_validation.REGISTRATION, {"task": "T83", "inputs": {pack: {} for pack in h.evaluate.PACKS},
        "epochs": [1, 2, 3], "learning_rate_multiplier": .3, "selection": {"n_per_pack": 300}, "request_options": options})
    model = world.selected["model"]["name"]
    job = "ftjob-historical"
    if role == "round1":
        source = world.put("evidence/lab01/trackA/training-status.json", {"status": "succeeded", "fine_tuned_model": model, "id": job})
    else:
        source = world.put("evidence/round2/o20-a-extract-selection.json", {"tracks": {"a": {"model": model, "job_id": job}}})
    inventory = {"task": "T83", "packs": {"a-extract": {"round1": {"status": "historical", "model": model,
        "job_id": job, "reference": source}, "round2": {"status": "artifact_available", "model": model,
        "job_id": job, "reference": source}}}, "comparators": {"oss120b": {"model": "gpt-oss-120b"},
        "frontier": {"model": "gpt-6-astra", "model_version": "2026-09-03"}}}
    world.put(h.INVENTORY, inventory)
    monkeypatch.setattr(h.Settings, "load", lambda path: world.settings)
    result = world.original_artifact(world.settings, "a-extract", role, None, root=world.root)
    expected = model if role.startswith("round") else inventory["comparators"][role]["model"]
    assert result["model"]["name"] == expected
    if role == "frontier": assert result["model"]["version"] == "2026-09-03"
    target = replace(world.settings, account_name="secondary-fixture", openai_endpoint="https://secondary.example/openai/v1")
    with pytest.raises(ValueError, match="primary account"):
        world.original_artifact(target, "a-extract", role, None, root=world.root)
    if role.startswith("round"):
        (world.root / source["path"]).write_bytes(b"{}")
        with pytest.raises(ValueError, match="committed inventory"):
            world.original_artifact(world.settings, "a-extract", role, None, root=world.root)


def test_absent_independent_guard_blocks_every_initial_cloud_call(world, monkeypatch):
    monkeypatch.setattr(h, "guard_ready", world.original_guard_ready)
    with pytest.raises(FileNotFoundError):
        run(world)
    assert world.calls == []


def test_guard_requires_its_live_os_owner_and_fixed_unexpired_window(world):
    plan = world.guard_plan(world.spec, world.reference)
    local, public = h.paths(OP, root=world.root)
    h.save(public / "guard-intent.json", plan)
    h.save(local / "guard-state.json", {"guard_intent_sha256": h.canonical_hash(plan),
        "status": "guarding", "heartbeat_epoch": world.ticks[0]})
    with pytest.raises(ValueError, match="Independent measurement guard"):
        world.original_guard_ready(world.spec, world.reference, root=world.root, admission=True)
    with h.process_lock(OP, "guard", root=world.root):
        assert world.original_guard_ready(world.spec, world.reference, root=world.root, admission=True) == plan
        world.ticks[0] += h.START_GRACE
        h.save(local / "guard-state.json", {"guard_intent_sha256": h.canonical_hash(plan),
            "status": "guarding", "heartbeat_epoch": world.ticks[0]})
        with pytest.raises(ValueError, match="Independent measurement guard"):
            world.original_guard_ready(world.spec, world.reference, root=world.root, admission=True)


def test_guard_cleans_exact_orphan_after_abrupt_owner_exit(world, monkeypatch):
    original_cleanup = h.cleanup
    # Simulate process death after a real mocked PUT/ready receipt: local
    # finally does no cleanup, leaving its lock released and deployment live.
    monkeypatch.setattr(h, "cleanup", lambda *a, **k: {"status": "simulated_process_exit"})
    run(world, stop_on_ready(world))
    assert world.resources
    monkeypatch.setattr(h, "cleanup", original_cleanup)
    plan = world.guard_plan(world.spec, world.reference)
    h.save(h.paths(OP, root=world.root)[1] / "guard-intent.json", plan)
    result = h.guard(world.settings, world.reference, root=world.root, sleep=world.sleep)
    assert result["status"] == "closed" and result["owner_status"] == "deleted"
    assert not world.resources
    assert [method for method, _ in world.calls].count("PUT") == 1


def test_guard_no_owner_start_expires_without_creating_or_renewing(world):
    result = h.guard(world.settings, world.reference, root=world.root, sleep=lambda seconds: world.sleep(300))
    assert result["status"] == "no_owner_started" and not world.calls
    path = h.paths(OP, root=world.root)[1] / "guard-intent.json"
    original = path.read_bytes()
    again = h.guard(world.settings, world.reference, root=world.root, sleep=world.sleep)
    assert again["status"] == "no_owner_started" and path.read_bytes() == original


@pytest.mark.parametrize("lock_name", ["host", "guard"])
def test_permission_error_opening_lock_is_not_live_ownership(world, monkeypatch, lock_name):
    original = Path.open
    def denied(path, mode="r", *args, **kwargs):
        if path.name == lock_name + ".lock" and mode == "r+b":
            raise PermissionError(errno.EACCES, "fixture unreadable lock")
        return original(path, mode, *args, **kwargs)
    monkeypatch.setattr(Path, "open", denied)
    with pytest.raises(PermissionError):
        h.process_alive(OP, lock_name, root=world.root)


def test_guard_keeps_ambiguous_put_owned_until_late_creation_is_deleted(world, monkeypatch):
    original_request = h.deploy.arm_request
    def uncertain(settings, method, path, **kwargs):
        if method == "PUT":
            world.calls.append((method, path.rsplit("/", 1)[-1]))
            raise TimeoutError("fixture ambiguous dispatch")
        return original_request(settings, method, path, **kwargs)
    monkeypatch.setattr(h.deploy, "arm_request", uncertain)
    with pytest.raises(TimeoutError, match="readiness window"):
        run(world)
    local, public = h.paths(OP, root=world.root)
    intent = h.read(public / "intent.json")
    h.save(public / "guard-intent.json", world.guard_plan(world.spec, world.reference))
    first_terminal = (public / "state.json").read_bytes()
    first_mtime = (public / "state.json").stat().st_mtime_ns
    sleeps = []
    def late(seconds):
        assert h.read(local / "guard-state.json")["status"] == "guarding"
        # Repeated absent GETs do not churn tracked terminal evidence.
        assert (public / "state.json").read_bytes() == first_terminal
        assert (public / "state.json").stat().st_mtime_ns == first_mtime
        sleeps.append(seconds)
        world.sleep(seconds)
        world.resources[intent["name"]] = {"name": intent["name"],
            "id": h.deploy.account_path(world.settings) + "/deployments/" + intent["name"],
            "sku": intent["sku"], "tags": {"workshop": "fsi-ft", "owner-task": "T83", h.TAG: h.canonical_hash(intent)},
            "properties": {"model": intent["model"], "provisioningState": "Succeeded"},
            "systemData": {"createdAt": h.date(world.ticks[0])}}
    result = h.guard(world.settings, world.reference, root=world.root, sleep=late)
    assert result["status"] == "closed" and result["owner_status"] == "deleted" and len(sleeps) == 1
    assert not world.resources
    assert [method for method, _ in world.calls].count("PUT") == 1
    assert [method for method, _ in world.calls].count("DELETE") == 1


@pytest.mark.parametrize("trigger", ["deadline", "stale_heartbeat"])
def test_guard_deletes_exact_host_while_stalled_owner_keeps_live_os_lock(world, trigger):
    seen = []
    def stalled():
        local, public = h.paths(OP, root=world.root)
        intent, state = h.checked_state(world.settings, OP, root=world.root)
        if trigger == "deadline":
            world.ticks[0] = intent["delete_by_epoch"] - h.CLEANUP_MARGIN
            state["heartbeat_epoch"] = world.ticks[0]  # expiry must work even with a fresh heartbeat
            h.persist(OP, state, root=world.root)
        else:
            world.ticks[0] += h.HEARTBEAT_MAX_AGE + 1
        assert h.owner_alive(OP, root=world.root)
        h.save(public / "guard-intent.json", world.guard_plan(world.spec, world.reference))
        result = h.guard(world.settings, world.reference, root=world.root, sleep=world.sleep)
        assert result["status"] == "closed" and result["owner_status"] == "deleted"
        assert h.owner_alive(OP, root=world.root) and not world.resources
        assert h.read(local / "stop.json")["reason"] == ("guard_expiry" if trigger == "deadline" else "owner_stale")
        seen.append(h.read(public / "state.json"))
    result = run(world, stop_on_ready(world, stalled))
    assert len(seen) == 1 and result["status"] == "deleted"
    assert [method for method, _ in world.calls].count("PUT") == [method for method, _ in world.calls].count("DELETE") == 1


def test_delayed_put_response_cannot_overwrite_guard_cleanup_or_publish_ready(world, monkeypatch):
    original, observations = h.deploy.arm_request, []
    def delayed(settings, method, path, **kwargs):
        value = original(settings, method, path, **kwargs)
        if method == "PUT":
            assert h.owner_alive(OP, root=world.root) and h.process_alive(OP, "admission", root=world.root)
            cleaned = h.cleanup(world.settings, OP, root=world.root, sleep=world.sleep)
            assert cleaned["status"] == "needs_reconciliation" and cleaned["error_type"] == "AdmissionInFlight"
            assert not world.resources
            observations.append(deepcopy(cleaned))
        return value  # The owner receives success only after cleanup fenced and deleted the resource.
    monkeypatch.setattr(h.deploy, "arm_request", delayed)
    result = run(world)
    local, public = h.paths(OP, root=world.root)
    assert len(observations) == 1 and result["status"] == h.read(public / "state.json")["status"] == "deleted"
    assert not (local / "ready.json").exists() and not world.resources
    assert [method for method, _ in world.calls].count("PUT") == [method for method, _ in world.calls].count("DELETE") == 1


def test_cleanup_fences_owner_after_preput_get_and_before_journal_dispatch(world, monkeypatch):
    original, before = h.get, []
    def intercepted(settings, name, runner=None):
        local, public = h.paths(OP, root=world.root)
        if public.joinpath("intent.json").exists() and not before and h.process_alive(OP, "admission", root=world.root):
            before.append(True)
            assert h.checked_state(world.settings, OP, root=world.root)[1]["put_dispatched"] is False
            assert h.cleanup(world.settings, OP, root=world.root, sleep=world.sleep)["status"] == "needs_reconciliation"
        return original(settings, name, runner)
    monkeypatch.setattr(h, "get", intercepted)
    with pytest.raises(ValueError, match="admission stopped"):
        run(world)
    state = h.read(h.paths(OP, root=world.root)[1] / "state.json")
    assert before == [True] and state["status"] == "never_created" and state["put_dispatched"] is False
    assert not any(method in {"PUT", "DELETE"} for method, _ in world.calls)


def test_cleanup_lock_prevents_competing_delete_without_blocking_owner_guard_liveness(world):
    def check():
        with h.process_lock(OP, "cleanup", root=world.root):
            with pytest.raises(h.ProcessLockBusy):
                h.cleanup(world.settings, OP, root=world.root, sleep=world.sleep)
        assert world.resources and not any(method == "DELETE" for method, _ in world.calls)
    assert run(world, stop_on_ready(world, check))["status"] == "deleted"
