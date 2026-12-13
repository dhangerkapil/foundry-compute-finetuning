"""Owned cleanup and fixed expiry survive observation and receipt I/O outages."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from types import SimpleNamespace

from azure.core.exceptions import ClientAuthenticationError
import httpx
import pytest

from labs.lab00 import managed_base as mb


@pytest.fixture
def lifecycle(tmp_path, monkeypatch):
    cfg = SimpleNamespace(subscription_id="subscription-fixture", tenant_id="tenant-fixture", resource_group="group-fixture",
                          account_name="account-fixture", project_name="project-fixture", project_endpoint="https://project.test/",
                          openai_endpoint="https://account.test/", account_resource_id="/fixture/account")
    clock = [datetime(2026, 12, 11, tzinfo=UTC)]
    monkeypatch.setattr(mb, "ROOT", tmp_path)
    monkeypatch.setattr(mb, "PUBLIC_RECEIPT", tmp_path / "public.json")
    monkeypatch.setattr(mb, "MAX_ACCELERATORS", 1)
    monkeypatch.setattr(mb, "utcnow", lambda: clock[0])
    monkeypatch.setattr(mb, "record_resource", lambda *a, **kw: None)
    monkeypatch.setattr(mb, "mark_deleted", lambda *a, **kw: None)
    def pause(seconds):
        clock[0] += timedelta(seconds=seconds)
    monkeypatch.setattr(mb.time, "sleep", pause)
    path = tmp_path / "receipt.json"
    receipt = mb.prepare_receipt(path, cfg, lifetime_seconds=1200)
    value = {"name": mb.NAME, **mb.deployment_body(), "systemData": {"createdAt": clock[0].isoformat()}}
    value["properties"].update(provisioningState="Succeeded", acceleratorsPerInstance=1)
    receipt = mb.update_receipt(path, status="ready", create_requested_at=clock[0].isoformat(),
                                accepted_at=clock[0].isoformat(), deployment=value)
    class FakeArm:
        settings = cfg
        current = deepcopy(value)
        gets = 0
        methods = []
        failure = None
        def get(self):
            self.gets += 1
            if self.failure:
                self.failure(self.gets)
            return deepcopy(self.current)
        def request(self, method, **kwargs):
            assert method == "DELETE"
            self.methods.append((method, clock[0]))
            self.current = None
            return {}
    return path, tmp_path / "RESOURCES.md", clock, pause, FakeArm(), receipt


@pytest.mark.parametrize("kind", ["503", "429", "408", "timeout", "auth", "permission", "lock"])
def test_single_transient_observation_keeps_original_expiry(lifecycle, kind):
    path, registry, clock, pause, arm, receipt = lifecycle
    def fail(number):
        if number != 4:
            return
        if kind.isdigit():
            raise mb.ArmFailure(int(kind), "fixture", "temporary")
        if kind == "timeout":
            raise httpx.ReadTimeout("fixture")
        if kind == "auth":
            raise ClientAuthenticationError("fixture")
        if kind == "permission":
            raise PermissionError("fixture")
        raise RuntimeError("Managed baseline receipt is locked; reconcile the owning process")
    arm.failure = fail
    result = mb.run_bounded(arm, path, registry, sleep=pause)
    assert result["status"] == "deleted"
    assert arm.methods == [("DELETE", datetime.fromisoformat(receipt["delete_by"]))]
    assert result["delete_by"] == receipt["delete_by"]


def test_sustained_outage_reaches_bounded_cleanup(lifecycle, capsys):
    path, registry, clock, pause, arm, receipt = lifecycle
    start = clock[0]
    def fail(number):
        if 2 <= number <= 32:
            raise httpx.ReadTimeout("fixture ten-minute outage")
    arm.failure = fail
    with pytest.raises(TimeoutError, match="latest failure: ARM GET"):
        mb.run_bounded(arm, path, registry, sleep=pause)
    assert arm.methods == [("DELETE", start + timedelta(minutes=10))]
    assert mb.read_receipt(path)["status"] == "deleted"
    retries = [json.loads(line) for line in capsys.readouterr().err.splitlines()
               if json.loads(line).get("event") == "transient_observation_retry"]
    assert retries and all(event["failed_operation"] == "arm_get" for event in retries)


def test_persistent_read_failure_cleans_using_memory_and_live_creation(lifecycle, monkeypatch, capsys):
    path, registry, clock, pause, arm, receipt = lifecycle
    start = clock[0]
    original = mb.read_receipt
    def blocked(target):
        if clock[0] > start:
            raise PermissionError("persistent reader lock")
        return original(target)
    monkeypatch.setattr(mb, "read_receipt", blocked)
    with pytest.raises(TimeoutError, match="ten minutes .*latest failure: local receipt read"):
        mb.run_bounded(arm, path, registry, sleep=pause)
    assert len(arm.methods) == 1 and arm.current is None
    # A permanently unreadable receipt could contain another writer's terminal
    # result. Keep it intact, and use the recovery event to reconcile later.
    assert json.loads(path.read_text())["status"] == "ready"
    log = capsys.readouterr().err
    assert "finally_using_in_memory_ownership" in log
    assert "registry_recovery_path" in log and "owned_cleanup_confirmed_receipts_best_effort" in log
    events = [json.loads(line) for line in log.splitlines()]
    retries = [event for event in events if event.get("event") == "transient_observation_retry"]
    assert retries and all(event["failed_operation"] == "receipt_read" for event in retries)
    confirmed = next(event for event in events if event.get("event") == "owned_cleanup_confirmed_receipts_best_effort")
    assert confirmed["status"] == "deleted" and confirmed["persisted"] == []


def test_persistent_write_failure_cannot_prevent_delete(lifecycle, monkeypatch, capsys):
    path, registry, clock, pause, arm, receipt = lifecycle
    def blocked(*args, **kwargs):
        raise PermissionError("persistent write lock")
    monkeypatch.setattr(mb, "write_receipt", blocked)
    result = mb.run_bounded(arm, path, registry, sleep=pause)
    assert result["status"] == "deleted" and arm.current is None
    assert arm.methods == [("DELETE", datetime.fromisoformat(receipt["delete_by"]))]
    assert "cleanup_receipt_persistence_failed" in capsys.readouterr().err


@pytest.mark.parametrize("state,count,error_type", [("Failed", 1, RuntimeError), ("Succeeded", None, ValueError)])
def test_receipt_failure_does_not_hide_fatal_observation(lifecycle, monkeypatch, state, count, error_type):
    path, registry, clock, pause, arm, receipt = lifecycle
    start = clock[0]
    arm.current["properties"].update(provisioningState=state, acceleratorsPerInstance=count)
    def blocked(*args, **kwargs):
        raise PermissionError("persistent write lock")
    monkeypatch.setattr(mb, "write_receipt", blocked)
    with pytest.raises(error_type):
        mb.run_bounded(arm, path, registry, sleep=pause)
    assert arm.methods == [("DELETE", start)]


@pytest.mark.parametrize("changed", ["account", "name", "created_at", "missing_created", "model", "template"])
def test_emergency_cleanup_refuses_unverified_ownership(lifecycle, monkeypatch, changed):
    path, registry, _, pause, arm, receipt = lifecycle
    if changed == "account":
        receipt["account_sha256"] = "other"
    elif changed == "name":
        receipt["name"] = "fsi-lab01-other-fixture"
    elif changed == "created_at":
        arm.current["systemData"]["createdAt"] = "2026-12-12T00:00:00Z"
    elif changed == "missing_created":
        receipt["deployment"]["systemData"] = {}
    elif changed == "model":
        arm.current["properties"]["model"] = "other"
    else:
        arm.current["properties"]["deploymentTemplate"] = "other"
    monkeypatch.setattr(mb, "read_receipt", lambda _: (_ for _ in ()).throw(PermissionError("locked")))
    with pytest.raises(ValueError):
        mb.delete_owned(arm, path, registry, sleep=pause, fallback_receipt=receipt)
    assert arm.methods == []


@pytest.mark.parametrize("error", [mb.ArmFailure(403, "Forbidden", "fixture"), ValueError("ownership mismatch"),
                                    RuntimeError("Managed deployment entered Failed")])
def test_fatal_observation_errors_are_not_retried(lifecycle, error):
    path, registry, clock, pause, arm, _ = lifecycle
    start = clock[0]
    def fail(number):
        if number == 2:
            raise error
    arm.failure = fail
    with pytest.raises(type(error)):
        mb.run_bounded(arm, path, registry, sleep=pause)
    assert arm.methods == [("DELETE", start)]


def test_saved_accelerator_flag_is_in_resume_error(lifecycle, monkeypatch):
    path, _, _, _, arm, _ = lifecycle
    monkeypatch.setattr(mb, "MAX_ACCELERATORS", 8)
    with pytest.raises(ValueError, match="--max-accelerators 1"):
        mb.prepare_receipt(path, arm.settings)
