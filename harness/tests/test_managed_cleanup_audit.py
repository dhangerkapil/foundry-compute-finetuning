"""Offline regressions for cleanup ownership, terminal receipts and readiness."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from types import SimpleNamespace

import pytest

from labs.lab00 import managed_base as mb


@pytest.fixture
def audit_lifecycle(tmp_path, monkeypatch):
    settings = SimpleNamespace(
        subscription_id="subscription-fixture", tenant_id="tenant-fixture",
        resource_group="group-fixture", account_name="account-fixture",
        project_name="project-fixture", project_endpoint="https://project.test/",
        openai_endpoint="https://account.test/", account_resource_id="/fixture/account",
    )
    start = datetime(2026, 12, 11, tzinfo=UTC)
    clock = [start]
    path, public = tmp_path / "receipt.json", tmp_path / "public.json"
    registry = tmp_path / "RESOURCES.md"

    def pause(seconds):
        clock[0] += timedelta(seconds=seconds)

    monkeypatch.setattr(mb, "ROOT", tmp_path)
    monkeypatch.setattr(mb, "PUBLIC_RECEIPT", public)
    monkeypatch.setattr(mb, "MAX_ACCELERATORS", 1)
    monkeypatch.setattr(mb, "utcnow", lambda: clock[0])
    monkeypatch.setattr(mb.time, "monotonic", lambda: (clock[0] - start).total_seconds())
    monkeypatch.setattr(mb.time, "sleep", pause)
    monkeypatch.setattr(mb, "mark_deleted", lambda *args, **kwargs: None)

    mb.prepare_receipt(path, settings, lifetime_seconds=1200)
    deployment = {
        "name": mb.NAME, **mb.deployment_body(),
        "systemData": {"createdAt": start.isoformat()},
    }
    deployment["properties"].update(provisioningState="Succeeded", acceleratorsPerInstance=1)
    receipt = mb.update_receipt(
        path, status="ready", create_requested_at=start.isoformat(), deployment=deployment,
    )
    mb.write_receipt(public, receipt)

    class FakeArm:
        def __init__(self):
            self.settings = settings
            self.current = deepcopy(deployment)
            self.methods = []

        def get(self):
            return deepcopy(self.current)

        def request(self, method, **kwargs):
            assert method == "DELETE"
            self.methods.append(method)
            self.current = None
            return {}

    return SimpleNamespace(
        path=path, public=public, registry=registry, clock=clock, pause=pause,
        arm=FakeArm(), receipt=receipt,
    )


def test_emergency_persistence_respects_existing_canonical_lock(audit_lifecycle, capsys):
    case = audit_lifecycle
    original = {target: target.read_bytes() for target in (case.path, case.public)}
    lock_path = case.path.with_suffix(case.path.suffix + ".lock")
    with mb.receipt_lock(case.path):
        result = mb.cleanup_without_receipts(
            case.arm, case.path, case.registry, case.receipt, sleep=case.pause,
        )
        assert lock_path.exists(), "Fallback must not remove another writer's lock"
        assert all(target.read_bytes() == data for target, data in original.items())
    assert result["status"] == "deleted"
    assert case.arm.methods == ["DELETE"]
    assert case.arm.current is None
    assert "cleanup_receipt_persistence_failed" in capsys.readouterr().err


@pytest.mark.parametrize("terminal_target", ["private", "public", "both"])
@pytest.mark.parametrize("terminal_status", ["deleted", "already_absent"])
def test_emergency_persistence_preserves_terminal_status_and_timestamp(
    audit_lifecycle, terminal_target, terminal_status,
):
    case = audit_lifecycle
    terminal = {
        **case.receipt, "status": terminal_status,
        "deleted_at": (case.clock[0] - timedelta(minutes=1)).isoformat(),
    }
    targets = {
        "private": [case.path], "public": [case.public], "both": [case.path, case.public],
    }[terminal_target]
    for target in targets:
        mb.write_receipt(target, terminal)
    original = {target: target.read_bytes() for target in targets}
    case.arm.current = None

    result = mb.cleanup_without_receipts(
        case.arm, case.path, case.registry, case.receipt, sleep=case.pause,
    )

    assert all(target.read_bytes() == data for target, data in original.items())
    assert result["status"] == terminal_status
    assert result["deleted_at"] == terminal["deleted_at"]
    assert case.arm.methods == []


@pytest.mark.parametrize("blocked_target", ["private", "public", "both"])
def test_emergency_persistence_skips_receipts_it_cannot_read(
    audit_lifecycle, monkeypatch, blocked_target,
):
    case = audit_lifecycle
    blocked = {
        "private": {case.path}, "public": {case.public}, "both": {case.path, case.public},
    }[blocked_target]
    original = {target: target.read_bytes() for target in blocked}
    read, write = mb.read_receipt, mb.write_receipt
    writes = []

    def unavailable(target):
        if target in blocked:
            raise PermissionError("receipt temporarily unreadable")
        return read(target)

    def record_write(target, value, **kwargs):
        writes.append(target)
        return write(target, value, **kwargs)

    monkeypatch.setattr(mb, "read_receipt", unavailable)
    monkeypatch.setattr(mb, "write_receipt", record_write)
    result = mb.cleanup_without_receipts(
        case.arm, case.path, case.registry, case.receipt, sleep=case.pause,
    )

    assert result["status"] == "deleted"
    assert case.arm.methods == ["DELETE"]
    assert not blocked.intersection(writes)
    assert all(target.read_bytes() == data for target, data in original.items())


@pytest.mark.parametrize("failed_target", ["private", "public"])
def test_delete_then_terminal_publish_failure_still_records_deleted(
    audit_lifecycle, monkeypatch, capsys, failed_target,
):
    case = audit_lifecycle
    target_to_fail = case.path if failed_target == "private" else case.public
    write = mb.write_receipt
    failures = []

    def fail_terminal_once(target, value, **kwargs):
        if target == target_to_fail and value.get("status") == "deleted" and not failures:
            assert case.arm.methods == ["DELETE"]
            failures.append(value["deleted_at"])
            case.clock[0] += timedelta(seconds=10)
            raise PermissionError("terminal receipt publish unavailable")
        return write(target, value, **kwargs)

    monkeypatch.setattr(mb, "write_receipt", fail_terminal_once)
    result = mb.delete_owned(case.arm, case.path, case.registry, sleep=case.pause)

    assert len(failures) == 1
    assert case.arm.methods == ["DELETE"]
    assert result["status"] == "deleted"
    for target in (case.path, case.public):
        assert mb.read_receipt(target)["status"] == "deleted"
    if failed_target == "public":
        assert result["deleted_at"] == failures[0]
    events = [json.loads(line) for line in capsys.readouterr().err.splitlines()]
    confirmed = [event for event in events if event["event"] == "owned_cleanup_confirmed_receipts_best_effort"]
    assert confirmed[-1]["status"] == "deleted"


@pytest.mark.parametrize("saved_status", ["deletion_requested", "deleting"])
@pytest.mark.parametrize("service_state", ["Succeeded", "Failed"])
def test_pending_deletion_is_observed_without_readiness_or_early_failure(
    audit_lifecycle, capsys, saved_status, service_state,
):
    case = audit_lifecycle
    receipt = mb.update_receipt(case.path, status=saved_status)
    case.arm.current["properties"]["provisioningState"] = service_state

    def complete_other_deletion(seconds):
        case.pause(seconds)
        case.arm.current = None
        mb.publish(case.path, case.arm.settings, {
            "status": "deleted", "deleted_at": case.clock[0].isoformat(),
        })

    result = mb.observe_until_deadline(
        case.arm, case.path, case.registry, receipt,
        datetime.fromisoformat(receipt["delete_by"]), sleep=complete_other_deletion,
    )

    assert result["status"] == "deleted"
    assert case.arm.methods == []
    assert capsys.readouterr().out == ""


def test_deletion_requested_during_publish_suppresses_ready_announcement(
    audit_lifecycle, monkeypatch, capsys,
):
    case = audit_lifecycle
    receipt = mb.update_receipt(case.path, status="accepted")
    publish = mb.publish
    raced = []

    def publish_after_delete_request(path, settings, value):
        if value.get("status") == "ready" and not raced:
            raced.append(True)
            mb.update_receipt(path, status="deletion_requested")
        return publish(path, settings, value)

    def complete_other_deletion(seconds):
        case.pause(seconds)
        case.arm.current = None
        publish(case.path, case.arm.settings, {
            "status": "deleted", "deleted_at": case.clock[0].isoformat(),
        })

    monkeypatch.setattr(mb, "publish", publish_after_delete_request)
    result = mb.observe_until_deadline(
        case.arm, case.path, case.registry, receipt,
        datetime.fromisoformat(receipt["delete_by"]), sleep=complete_other_deletion,
    )

    assert raced == [True]
    assert result["status"] == "deleted"
    assert case.arm.methods == []
    assert capsys.readouterr().out == ""
