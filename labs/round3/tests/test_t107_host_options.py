"""Execution ownership changes do not weaken exact-incarnation cleanup."""
from contextlib import nullcontext
from copy import deepcopy

import pytest

from fsi_ft.config import Settings
from labs.round3 import host as h, validate_one as v

CID = "a-code-e3-lr03-bs1-r1"


def settings():
    return Settings(project_endpoint="https://project.example/api/projects/demo",
        openai_endpoint="https://account.example/openai/v1", subscription_id="subscription-fixture",
        tenant_id="tenant-fixture", resource_group="resource-group-fixture", account_name="account-fixture",
        project_name="project-fixture", location="eastus2")


def bound_intent(config, *, sku="DeveloperTier", capacity=200):
    now = 10000.
    return {"schema_version": 1, "task": "T83", "candidate_id": CID,
        "name": h.name_for(CID, "T107"), "model": "gpt-oss-20b-11.ft-fixture",
        "account_sha256": h.train.account_hash(config), "requested_epoch": now,
        "delete_by_epoch": now + h.LIFETIME, "delete_by": h.date(now + h.LIFETIME),
        **h.hosting_options("T107", sku, capacity)}


def live(config, intent):
    return {"name": intent["name"], "id": h.deploy.account_path(config) + "/deployments/" + intent["name"],
        "properties": {"model": {"name": intent["model"], "format": "OpenAI-OSS"}},
        "systemData": {"createdAt": h.date(intent["requested_epoch"])}, "sku": deepcopy(intent["sku"]),
        "tags": {"workshop": "fsi-ft", "owner-task": "T107", h.TAG: h.canonical_hash(intent)}}


def test_t83_defaults_keep_original_names_and_intent_interpretation():
    assert h.name_for(CID) == "fsi-r3-a-code-e3-bs1-83v1"
    assert h.name_for(CID, "T107") == "fsi-r3-a-code-e3-bs1-107v1"
    assert h.intent_options({}) == h.hosting_options()


def test_t107_capture_identity_keeps_execution_owner_and_sku():
    config = settings()
    intent = bound_intent(config)
    identity = h.live_identity(config, intent, {}, live(config, intent))
    assert identity["execution_owner"] == "T107"
    assert identity["sku"] == {"name": "DeveloperTier", "capacity": 200}


@pytest.mark.parametrize("intent", [{"execution_owner": "T107"}, {"sku": {"name": "DeveloperTier", "capacity": 200}}])
def test_partial_execution_intent_cannot_change_legacy_defaults(intent):
    with pytest.raises(ValueError, match="bound together"):
        h.intent_options(intent)


@pytest.mark.parametrize("change", ["owner", "sku", "capacity", "tag"])
def test_t107_verification_rejects_another_owner_or_sku(change):
    config = settings()
    intent = bound_intent(config)
    value = live(config, intent)
    state = {}
    h.verify(config, intent, state, value)
    if change == "owner": value["tags"]["owner-task"] = "T83"
    elif change == "sku": value["sku"]["name"] = "GlobalStandard"
    elif change == "capacity": value["sku"]["capacity"] = 100
    else: value["tags"][h.TAG] = "wrong-intent"
    with pytest.raises(ValueError, match="exact T83"):
        h.verify(config, intent, state, value)


@pytest.mark.parametrize("options", [
    {"owner_task": "T108"}, {"sku": "Developer"}, {"capacity": True},
    {"capacity": 0}, {"capacity": 1001},
])
def test_unregistered_host_options_fail_before_work(options):
    with pytest.raises(ValueError):
        h.hosting_options(**options)


def test_t107_accounting_opens_and_closes_exact_owner(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "ROOT", tmp_path)
    monkeypatch.setattr(h, "resource_lock", lambda *args: nullcontext())
    intent = bound_intent(settings())
    h.account_start(intent)
    row, = h.read_registry(tmp_path / "evidence/RESOURCES.md")
    assert row.owner_task == "T107" and row.name == intent["name"]
    state = {"status": "deleted", "created_at": h.date(10000), "absent_at": h.date(10060)}
    h.account_end(intent, state)
    row, = h.read_registry(tmp_path / "evidence/RESOURCES.md")
    assert row.owner_task == "T107" and row.status == "deleted"
    spend = (tmp_path / "evidence/SPEND.md").read_text()
    assert "T107 validation hosting" in spend and "owner T107" in spend
    assert "DeveloperTier hourly rate is UNVERIFIED" in spend


def test_t107_put_keeps_bound_sku_owner_and_original_deadline(tmp_path, monkeypatch):
    config = settings()
    monkeypatch.setattr(h, "ROOT", tmp_path)
    monkeypatch.setattr(h, "enabled", lambda *args: None)
    monkeypatch.setattr(h, "checked_model", lambda *args: {"model": "gpt-oss-20b-11.ft-fixture"})
    monkeypatch.setattr(h, "account_start", lambda *args: None)
    monkeypatch.setattr(h.time, "time", lambda: 10000.)
    monkeypatch.setattr(h, "get", lambda *args: None)
    put = []
    def request(config, method, path, *, body, **kwargs):
        assert method == "PUT"
        put.append(deepcopy(body))
        h.save(h.paths(CID)[0] / "stop.json", {"task": "T83"})
        return {}
    monkeypatch.setattr(h.deploy, "arm_request", request)
    def cleanup(config, cid, **kwargs):
        intent, state = h.checked_state(config, cid)
        return {**state, "status": "never_created", "absent_at": h.date(10000.)}
    monkeypatch.setattr(h, "cleanup", cleanup)
    state = h.run(config, CID, owner_task="T107", sku="DeveloperTier", capacity=200)
    assert len(put) == 1 and put[0]["sku"] == {"name": "DeveloperTier", "capacity": 200}
    assert put[0]["tags"]["owner-task"] == "T107"
    assert state["task"] == "T83" and state["execution_owner"] == "T107"
    assert state["delete_by_epoch"] - state["requested_epoch"] == h.LIFETIME
    assert state["name"].endswith("107v1")


def test_validate_owner_passes_options_to_existing_host(monkeypatch):
    calls = []
    monkeypatch.setattr(h, "run", lambda *args, **kwargs: calls.append((args, kwargs)))
    owner = v.Owner(settings(), CID, owner_task="T107", sku="DeveloperTier", capacity=200)
    owner._run(settings(), CID)
    assert owner.done.is_set() and owner.error is None
    assert calls[0][1] == {"owner_task": "T107", "sku": "DeveloperTier", "capacity": 200}

