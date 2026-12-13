"""Windows receipt races must not terminate a healthy bounded GPU experiment."""
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from labs.lab00 import managed_base as mb


def settings():
    return SimpleNamespace(subscription_id="subscription-fixture", tenant_id="tenant-fixture",
        resource_group="group-fixture", account_name="account-fixture", project_name="project-fixture",
        project_endpoint="https://project-fixture.example.test", openai_endpoint="https://account-fixture.example.test",
        account_resource_id="/subscriptions/subscription-fixture/resourceGroups/group-fixture/providers/account-fixture")


def test_atomic_replace_retries_same_complete_receipt(tmp_path, monkeypatch):
    path = tmp_path / "receipt.json"
    path.write_text('{"status":"old"}')
    replace = Path.replace
    failures, pauses = [], []
    def flaky(source, target):
        if len(failures) < 2:
            assert json.loads(path.read_text())["status"] == "old"
            failures.append(source)
            raise PermissionError("fixture sharing violation")
        return replace(source, target)
    monkeypatch.setattr(Path, "replace", flaky)
    mb.write_receipt(path, {"status": "ready"}, sleep=pauses.append)
    assert pauses == [.25, .5]
    assert failures[0] == failures[1]
    assert json.loads(path.read_text())["status"] == "ready"
    assert not list(tmp_path.glob("*.tmp"))


def test_receipt_read_retries_permission_only(tmp_path, monkeypatch):
    path = tmp_path / "receipt.json"; path.write_text('{"status":"ready"}')
    read = Path.read_text
    calls, pauses = [], []
    def flaky(source, *args, **kwargs):
        if source == path and len(calls) < 2:
            calls.append(1)
            raise PermissionError("fixture read conflict")
        return read(source, *args, **kwargs)
    monkeypatch.setattr(Path, "read_text", flaky)
    monkeypatch.setattr(mb.time, "sleep", pauses.append)
    assert mb.read_receipt(path)["status"] == "ready"
    assert pauses == [.25, .5]
    with pytest.raises(ValueError):
        mb.receipt_io(lambda: (_ for _ in ()).throw(ValueError("fatal schema")), sleep=pauses.append)
    assert pauses == [.25, .5]


def test_persistent_permission_failure_is_bounded():
    pauses = []
    with pytest.raises(PermissionError):
        mb.receipt_io(lambda: (_ for _ in ()).throw(PermissionError("busy")), sleep=pauses.append)
    assert len(pauses) == 7 and sum(pauses) == 7


def fake_lifecycle(tmp_path, monkeypatch, *, count=1):
    path = tmp_path / "receipt.json"
    clock = [datetime(2026, 12, 11, tzinfo=UTC)]
    def advance(seconds): clock[0] += timedelta(seconds=seconds)
    monkeypatch.setattr(mb, "utcnow", lambda: clock[0])
    monkeypatch.setattr(mb.time, "sleep", advance)
    monkeypatch.setattr(mb, "PUBLIC_RECEIPT", tmp_path / "public.json")
    monkeypatch.setattr(mb, "record_resource", lambda *args, **kwargs: None)
    class FakeArm:
        settings = settings()
        created = False
        def get(self):
            return self.value() if self.created else None
        def value(self):
            return {"name": mb.NAME, "sku": {"name": "GlobalManagedCompute", "capacity": 1},
                "properties": {"model": mb.MODEL, "acceleratorType": "A100_80GB", "deploymentTemplate": mb.TEMPLATE,
                               "acceleratorsPerInstance": count, "provisioningState": "Succeeded"}}
        def request(self, method, **kwargs):
            assert method == "PUT"
            self.created = True
            return self.value()
    return path, clock, advance, FakeArm()


def test_transient_ready_receipt_write_does_not_trigger_early_cleanup(tmp_path, monkeypatch):
    path, clock, advance, arm = fake_lifecycle(tmp_path, monkeypatch)
    replace = Path.replace
    rejected = []
    def flaky(source, target):
        if Path(target) == path and json.loads(source.read_text()).get("status") == "ready" and not rejected:
            rejected.append(1)
            raise PermissionError("fixture polling reader holds receipt")
        return replace(source, target)
    monkeypatch.setattr(Path, "replace", flaky)
    cleanups = []
    def cleanup(arm, receipt_path, registry, **kwargs):
        receipt = mb.read_receipt(receipt_path)
        assert clock[0] >= datetime.fromisoformat(receipt["delete_by"])
        cleanups.append(clock[0])
        return mb.update_receipt(receipt_path, status="deleted")
    monkeypatch.setattr(mb, "delete_owned", cleanup)
    started = clock[0]
    result = mb.run_bounded(arm, path, tmp_path / "registry.md", lifetime_seconds=60, sleep=advance)
    assert rejected and len(cleanups) == 1 and result["status"] == "deleted"
    assert datetime.fromisoformat(result["delete_by"]) == started + timedelta(seconds=60)


def test_fatal_accelerator_bound_logs_original_error_before_cleanup(tmp_path, monkeypatch, capsys):
    path, clock, advance, arm = fake_lifecycle(tmp_path, monkeypatch, count=2)
    monkeypatch.setattr(mb, "MAX_ACCELERATORS", 1)
    events = []
    def cleanup(arm, receipt_path, registry, **kwargs):
        before_cleanup = capsys.readouterr().err
        assert '"event": "lifecycle_failure"' in before_cleanup
        assert "1-accelerator bound" in before_cleanup
        events.append("cleanup")
        return mb.update_receipt(receipt_path, status="deleted")
    monkeypatch.setattr(mb, "delete_owned", cleanup)
    with pytest.raises(ValueError, match="1-accelerator bound"):
        mb.run_bounded(arm, path, tmp_path / "registry.md", lifetime_seconds=60, sleep=advance)
    result = mb.read_receipt(path)
    assert events == ["cleanup"] and result["max_accelerators"] == 1
    assert result["maximum_estimated_usd"] == pytest.approx(3.95 / 60)
    assert result["lifecycle_error_type"] == "ValueError"


def test_resume_cannot_change_accelerator_bound(tmp_path, monkeypatch):
    path = tmp_path / "receipt.json"
    monkeypatch.setattr(mb, "MAX_ACCELERATORS", 1)
    receipt = mb.prepare_receipt(path, settings(), lifetime_seconds=60)
    monkeypatch.setattr(mb, "MAX_ACCELERATORS", 8)
    with pytest.raises(ValueError, match="original accelerator bound"):
        mb.prepare_receipt(path, settings(), lifetime_seconds=60)
    assert mb.read_receipt(path)["delete_by"] == receipt["delete_by"]
