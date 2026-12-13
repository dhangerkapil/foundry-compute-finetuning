"""Terminal GET receipts, lineage checks, immutable resume and registry splices."""
from contextlib import nullcontext
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace

import pytest

from fsi_ft.cleanup import HEADER, SEPARATOR, read_registry
from labs.round3 import ledger, terminal_collection as tc


DEADLINE = "2026-12-20T19:00:00+00:00"
ORIGINAL_CID = "a-extract-e1-lr03"


@pytest.fixture(params=["original", "recovery"])
def world(request, tmp_path, monkeypatch):
    kind = request.param
    cid = ORIGINAL_CID + ("-bs1-r1" if kind == "recovery" else "")
    monkeypatch.setattr(tc, "ROOT", tmp_path)
    monkeypatch.setattr(ledger, "ROOT", tmp_path)
    monkeypatch.setattr(tc, "enabled", lambda root: None)
    monkeypatch.setattr(tc, "resource_lock", lambda *args: nullcontext())
    monkeypatch.setattr(ledger, "resource_lock", lambda *args: nullcontext())
    settings = SimpleNamespace(account_resource_id="/fixture/account-resource",
        project_endpoint="https://project.private.example/projects/private-project",
        openai_endpoint="https://account.private.example/openai/v1", subscription_id="private-subscription",
        tenant_id="private-tenant", resource_group="private-group", account_name="private-account", project_name="private-project")
    parameters = {"n_epochs": 1, "learning_rate_multiplier": .3}
    if kind == "recovery": parameters["batch_size"] = 1
    observed_parameters = {**parameters, "batch_size": parameters.get("batch_size", 32)}
    response = {"id": "ftjob-fixture", "created_at": 1797186000, "model": "gpt-oss-20b-11",
        "training_file": "file-train", "validation_file": "file-val", "suffix": "fsi-fixture", "status": "pending"}
    admission = {"task": "T83", "pack": "a-extract", "candidate_id": cid, "model": "gpt-oss-20b", "training_type": "global",
        "response": response, "account_sha256": hashlib.sha256(settings.account_resource_id.encode()).hexdigest(),
        "hyperparameters": parameters, "created_at": "2026-12-13T18:00:00+00:00", "preregistration_sha256": "a" * 64,
        **{key: response[key] for key in ("training_file", "validation_file", "suffix")}}
    if kind == "recovery":
        admission.update(attempt_id=cid, original_candidate_id=ORIGINAL_CID, delete_by="2026-12-14T18:09:25+00:00",
                         original_preregistration_sha256="a" * 64, amendment_sha256="b" * 64)
    observed = {**response, "status": "succeeded", "hyperparameters": observed_parameters,
        "method": {"supervised": {"hyperparameters": observed_parameters}}, "trained_tokens": 1000000,
        "fine_tuned_model": "gpt-oss-20b-11.ft-fixture-fsi-fixture", "result_files": ["file-result"]}
    data = {"events": [{"message": "Training tokens billed: 1000000"}], "checkpoints": [],
            "result": b"step,loss,notes\r\n1,0.2,private-group\r\n", "calls": [], "budgets": []}
    def events(jid, **kwargs):
        data["calls"].append(("events", jid)); return {"data": deepcopy(data["events"])}
    def checkpoints(jid, **kwargs):
        data["calls"].append(("checkpoints", jid)); return {"data": deepcopy(data["checkpoints"])}
    def content(fid):
        data["calls"].append(("file", fid)); return data["result"]
    client = SimpleNamespace(files=SimpleNamespace(content=content),
        fine_tuning=SimpleNamespace(jobs=SimpleNamespace(list_events=events, checkpoints=SimpleNamespace(list=checkpoints))))
    def bounded(**kwargs):
        data["budgets"].append(kwargs); return client
    client.with_options = bounded
    registry = tmp_path / "evidence/RESOURCES.md"
    registry.parent.mkdir(parents=True)
    old_deadline = tc._old_deadline(admission, kind)
    prefix = ("# Resources\r\n\r\n" + HEADER + "\n" + SEPARATOR + "\n").encode()
    suffix = b"| unrelated | file | 2026-12-01T00:00:00Z | T1 | 2026-12-31T00:00:00Z | active |\r\n\r\nKeep this prose byte-identical.\n"
    registry.write_bytes(prefix + f"| ftjob-fixture | job | 2026-12-13T18:00:00Z | T83 | {old_deadline} | active |\r\n".encode() + suffix)
    if kind == "original":
        ledger.record_spend(cid, {**admission, "estimated_training_usd": 67., "estimate_basis": "fixture estimate"})
    else:
        ledger.spend(cid, 67., admission)
    return SimpleNamespace(root=tmp_path, kind=kind, cid=cid, settings=settings, admission=admission,
        observed=observed, client=client, data=data, registry=registry, prefix=prefix, suffix=suffix,
        folder=tc._folder(cid, kind), old_deadline=old_deadline)


def collect(world, **kwargs):
    return tc.collect_terminal(world.settings, world.admission, world.observed, world.kind,
                               client=world.client, delete_by=DEADLINE, **kwargs)


def test_live_terminal_gets_receipts_once_redacts_results_and_sets_resources(world):
    result = collect(world)
    assert result["status"] == "succeeded"
    assert result["cost_estimate_usd"] == 3.6
    assert result["billed_training_tokens"] == 1000000
    assert len(world.data["calls"]) == 3
    assert set(result["sources"]) == {"status.json", "events.json", "checkpoints.json"}
    raw_result = (world.root / result["results"][0]["path"]).read_bytes()
    assert b"private-group" not in raw_result and b"[REDACTED]" in raw_result
    rows = read_registry(world.registry)
    ours = {row.name: row for row in rows if row.owner_task == "T83"}
    assert set(ours) == {"ftjob-fixture", "file-result", world.observed["fine_tuned_model"]}
    assert all(row.delete_by == DEADLINE for row in ours.values())
    assert ours["ftjob-fixture"].status == "terminal"
    raw = world.registry.read_bytes()
    assert raw.startswith(world.prefix) and world.suffix in raw
    assert b"settled estimate USD 3.600000, replacing the earlier estimate" in (world.root / "evidence/SPEND.md").read_bytes()
    snapshot = {p: p.read_bytes() for p in world.folder.rglob("*") if p.is_file()}
    assert collect(world) == result
    assert tc.collect_existing(world.settings, world.admission, world.kind, delete_by=DEADLINE) == result
    assert len(world.data["calls"]) == 3
    assert snapshot == {p: p.read_bytes() for p in snapshot}


def test_old_summary_without_new_sources_is_verified_and_never_rewritten(world):
    result = collect(world)
    result.pop("sources")
    result["collected_at"] = "2026-12-13T18:30:00+00:00"
    path = world.folder / "summary.json"
    historic = (json.dumps(result, indent=3) + "\r\n").encode()
    path.write_bytes(historic)
    calls = list(world.data["calls"])
    assert tc.collect_existing(world.settings, world.admission, world.kind, delete_by=DEADLINE) == result
    assert path.read_bytes() == historic and world.data["calls"] == calls


def test_pure_cached_check_does_not_change_ledger_or_old_registry_deadline(world):
    result = collect(world)
    registry = world.registry.read_bytes().replace(DEADLINE.encode(), world.old_deadline.encode())
    world.registry.write_bytes(registry)
    spend = world.root / "evidence/SPEND.md"
    before_spend = spend.read_bytes()
    assert tc.check_existing(world.settings, world.admission, world.kind) == result
    assert world.registry.read_bytes() == registry and spend.read_bytes() == before_spend
    assert len(world.data["calls"]) == 3


@pytest.mark.parametrize("field,value", [("id", "ftjob-another"), ("training_file", "file-another"),
    ("suffix", "different"), ("created_at", 12), ("model", "gpt-oss-120b")])
def test_different_terminal_identity_fails_before_any_service_call(world, field, value):
    world.observed[field] = value
    with pytest.raises(ValueError, match="identity"):
        collect(world)
    assert not world.data["calls"] and not world.folder.exists()


def test_changed_hyperparameter_cannot_supply_a_model(world):
    world.observed["hyperparameters"] = {**world.observed["hyperparameters"], "learning_rate_multiplier": .1}
    with pytest.raises(ValueError, match="hyperparameters"):
        collect(world)
    assert not world.data["calls"]


def test_nested_hyperparameter_disagreement_is_rejected(world):
    world.observed["method"] = {"supervised": {"hyperparameters": {"n_epochs": 2}}}
    with pytest.raises(ValueError, match="representations"):
        collect(world)
    assert not world.data["calls"]


@pytest.mark.parametrize("state", ["failed", "cancelled", "canceled"])
def test_failed_or_cancelled_jobs_never_register_models_and_unknown_cost_stays_unknown(world, state):
    world.observed.update(status=state, fine_tuned_model=None, trained_tokens=None)
    world.data["events"] = [{"message": "Run ended; no token report"}]
    result = collect(world)
    assert result["billed_training_tokens"] is None and result["cost_estimate_usd"] is None
    assert not [row for row in read_registry(world.registry) if row.type == "fine-tuned model"]
    assert b"cost unknown; the earlier estimate remains unreconciled" in (world.root / "evidence/SPEND.md").read_bytes()


def test_failed_job_with_model_is_rejected_before_collection(world):
    world.observed["status"] = "failed"
    with pytest.raises(ValueError, match="cannot create"):
        collect(world)
    assert not world.data["calls"]


def test_tampered_result_or_cost_fails_cached_validation_without_redownload(world):
    result = collect(world)
    path = world.root / result["results"][0]["path"]
    raw = path.read_bytes()
    path.write_bytes(raw + b"tampered")
    with pytest.raises(ValueError, match="result-file bytes"):
        tc.collect_existing(world.settings, world.admission, world.kind, delete_by=DEADLINE)
    assert len(world.data["calls"]) == 3
    path.write_bytes(raw)
    result["cost_estimate_usd"] = 0
    (world.folder / "summary.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="token telemetry"):
        tc.collect_existing(world.settings, world.admission, world.kind, delete_by=DEADLINE)
    assert len(world.data["calls"]) == 3


def test_missing_result_reference_cannot_hide_downloaded_file(world):
    result = collect(world)
    result["results"] = []
    (world.folder / "summary.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="coverage"):
        tc.collect_existing(world.settings, world.admission, world.kind, delete_by=DEADLINE)


def test_unsafe_result_id_fails_before_cloud_or_public_receipt(world):
    world.observed["result_files"] = ["../outside"]
    with pytest.raises(ValueError, match="unsafe"):
        collect(world)
    assert not world.data["calls"] and not world.folder.exists()


def test_registry_other_owner_or_deadline_is_not_overwritten(world):
    raw = world.registry.read_bytes()
    world.registry.write_bytes(raw.replace(b"| T83 |", b"| T1 |"))
    before = world.registry.read_bytes()
    with pytest.raises(ValueError, match="owner"):
        collect(world)
    assert world.registry.read_bytes() == before
    world.registry.write_bytes(raw.replace(world.old_deadline.encode(), b"2026-12-25T00:00:00Z"))
    before = world.registry.read_bytes()
    with pytest.raises(ValueError, match="deadline"):
        tc.collect_existing(world.settings, world.admission, world.kind, delete_by=DEADLINE)
    assert world.registry.read_bytes() == before


def test_exact_deadline_update_is_idempotent_and_preserves_other_bytes(world):
    tc.update_resource_deadline("ftjob-fixture", "job", previous_delete_by=world.old_deadline, delete_by=DEADLINE)
    expected = world.prefix + f"| ftjob-fixture | job | 2026-12-13T18:00:00Z | T83 | {DEADLINE} | active |\r\n".encode() + world.suffix
    assert world.registry.read_bytes() == expected
    tc.update_resource_deadline("ftjob-fixture", "job", previous_delete_by=world.old_deadline, delete_by=DEADLINE)
    assert world.registry.read_bytes() == expected
    with pytest.raises(ValueError, match="owner or old deadline"):
        tc.update_resource_deadline("ftjob-fixture", "job", previous_delete_by="wrong", delete_by="2026-12-30T00:00:00Z")


def test_no_summary_returns_none_without_service_read(world):
    assert tc.collect_existing(world.settings, world.admission, world.kind, delete_by=DEADLINE) is None
    assert not world.data["calls"]


def test_expired_absolute_deadline_starts_no_service_request(world, monkeypatch):
    monkeypatch.setattr(tc.time, "time", lambda: 100.)
    with pytest.raises(TimeoutError, match="absolute deadline"):
        collect(world, deadline_epoch=100.)
    assert world.data["calls"] == [] and world.data["budgets"] == []
    assert not (world.folder / "summary.json").exists()


def test_each_service_request_gets_the_fresh_remaining_timeout(world, monkeypatch):
    clock = [100.]
    monkeypatch.setattr(tc.time, "time", lambda: clock[0])
    events = world.client.fine_tuning.jobs.list_events
    checkpoints = world.client.fine_tuning.jobs.checkpoints.list
    def take_events(jid, **kwargs):
        value = events(jid, **kwargs); clock[0] += 2; return value
    def take_checkpoints(jid, **kwargs):
        value = checkpoints(jid, **kwargs); clock[0] += 1; return value
    world.client.fine_tuning.jobs.list_events = take_events
    world.client.fine_tuning.jobs.checkpoints.list = take_checkpoints
    collect(world, deadline_epoch=105.)
    assert world.data["budgets"] == [{"timeout": 5., "max_retries": 0},
        {"timeout": 3., "max_retries": 0}, {"timeout": 2., "max_retries": 0}]


@pytest.mark.parametrize("boundary", ["events", "checkpoints", "first_result"])
def test_crossing_deadline_stops_the_next_cloud_request(world, monkeypatch, boundary):
    clock = [100.]
    monkeypatch.setattr(tc.time, "time", lambda: clock[0])
    if boundary == "events":
        holder, attribute = world.client.fine_tuning.jobs, "list_events"
    elif boundary == "checkpoints":
        holder, attribute = world.client.fine_tuning.jobs.checkpoints, "list"
    else:
        world.observed["result_files"].append("file-result-two")
        holder, attribute = world.client.files, "content"
    original = getattr(holder, attribute)
    def cross(*args, **kwargs):
        value = original(*args, **kwargs); clock[0] = 105.; return value
    setattr(holder, attribute, cross)
    with pytest.raises(TimeoutError, match="absolute deadline"):
        collect(world, deadline_epoch=105.)
    assert len(world.data["calls"]) == {"events": 1, "checkpoints": 2, "first_result": 3}[boundary]
    assert not (world.folder / "summary.json").exists()


def test_pagination_cannot_dispatch_after_deadline(world, monkeypatch):
    clock = [100.]
    monkeypatch.setattr(tc.time, "time", lambda: clock[0])
    def first_page(jid, **kwargs):
        world.data["calls"].append(("events", jid))
        clock[0] = 101.
        return {"data": [{"id": "event-one", "message": "first"}], "has_more": True}
    world.client.fine_tuning.jobs.list_events = first_page
    with pytest.raises(TimeoutError, match="absolute deadline"):
        collect(world, deadline_epoch=101.)
    assert world.data["calls"] == [("events", "ftjob-fixture")]
    assert not (world.folder / "events.json").exists()


def test_pagination_uses_new_bound_client_and_preserves_all_events(world, monkeypatch):
    monkeypatch.setattr(tc.time, "time", lambda: 100.)
    def page(jid, **kwargs):
        world.data["calls"].append(("events", kwargs))
        if not kwargs:
            return {"data": [{"id": "event-one", "message": "starting"}], "has_more": True}
        assert kwargs == {"after": "event-one"}
        return {"data": [{"id": "event-two", "message": "Training tokens billed: 1000000"}], "has_more": False}
    world.client.fine_tuning.jobs.list_events = page
    collect(world, deadline_epoch=1000.)
    assert len(world.data["calls"]) == 4
    assert world.data["budgets"] == [{"timeout": 30., "max_retries": 0}] * 4
    assert len(json.loads((world.folder / "events.json").read_bytes())) == 2


def test_cached_terminal_finishes_with_expired_cloud_deadline(world, monkeypatch):
    expected = collect(world)
    monkeypatch.setattr(tc.time, "time", lambda: 100.)
    assert collect(world, deadline_epoch=1.) == expected
    assert len(world.data["calls"]) == 3
