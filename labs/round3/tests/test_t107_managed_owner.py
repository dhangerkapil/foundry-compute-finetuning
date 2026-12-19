"""T107 ownership reuses the existing two-hour managed owner and transport."""
from contextlib import nullcontext
from copy import deepcopy
from datetime import timedelta
import json

import pytest

from fsi_ft.cleanup import read_registry
from labs.round3 import managed_owner as owner
from labs.round3 import managed_transport as mt
from labs.round3.tests.test_managed_owner import runner, workload, REAL_RUN_BOUNDED
from labs.round3.tests.test_managed_transport import world

REAL_PREPARE_RECEIPT = owner.managed.prepare_receipt


def adopt_fixture(world):
    world.receipt.update(execution_owner="T107", ownership="T107 create receipt, exact fixture")
    world.reference = world.write(world.reference["path"], world.receipt)
    world.write(world.local, world.receipt)
    world.model["lifecycle"]["receipt_reference"] = world.reference
    world.model["identity"] = mt.deployment_identity(world.settings, world.receipt)


def test_legacy_identity_omits_new_execution_owner_field(world):
    assert mt.execution_owner(world.receipt) == "T83"
    assert "execution_owner" not in mt.receipt_binding(world.receipt)
    assert "execution_owner" not in mt.deployment_identity(world.settings, world.receipt)
    assert owner.forecast(workload())["required_seconds"] == 6000


def test_t107_live_identity_binds_owner_in_outer_and_managed_fields(world):
    adopt_fixture(world)
    identity = world.identity()
    assert identity["execution_owner"] == "T107"
    assert identity["managed_compute"]["execution_owner"] == "T107"
    assert identity["model"]["version"] == "10"


@pytest.mark.parametrize("change", ["execution_owner", "ownership", "both", "missing_owner"])
def test_changed_t107_receipt_owner_is_rejected_before_live_arm(world, change):
    adopt_fixture(world)
    bad = deepcopy(world.receipt)
    if change in {"execution_owner", "both"}: bad["execution_owner"] = "T83"
    if change in {"ownership", "both"}: bad["ownership"] = "T83 create receipt, exact fixture"
    if change == "missing_owner": bad.pop("execution_owner")
    world.write(world.local, bad)
    with pytest.raises(ValueError):
        world.identity()
    assert world.calls == []


@pytest.mark.parametrize("owner_task", [None, "T78", "T107-other", True])
def test_unknown_execution_owner_cannot_admit_workload(owner_task):
    with pytest.raises(ValueError, match="execution owner"):
        owner.forecast({**workload(), "execution_owner": owner_task})


def test_t107_workload_keeps_two_hour_single_dispatcher_bound():
    value = {**workload(), "execution_owner": "T107"}
    assert owner.forecast(value) == owner.forecast(workload())
    for changes in ({"lifetime_seconds": 7201}, {"concurrency": 2}, {"task": "T107"}):
        with pytest.raises(ValueError):
            owner.forecast({**value, **changes})


def test_t107_gpu_spend_marker_is_shared_and_reproducible_after_delete(world, monkeypatch):
    adopt_fixture(world)
    monkeypatch.setattr(mt, "resource_lock", lambda *a, **k: nullcontext())
    path = world.root / "evidence/SPEND.md"
    original = b"# Fixture\r\nOther operation.\r\n"
    path.write_bytes(original)
    first = mt.record_hosting_estimate(world.model, root=world.root)
    assert mt.record_hosting_estimate(world.model, root=world.root) == first
    raw = path.read_bytes()
    assert raw.startswith(original) and raw.count(b"<!-- T107 managed-host") == 1
    assert b"T83 managed-host" not in raw
    (world.root / world.local).unlink()
    assert mt.cost_snapshot(world.model, root=world.root) == first


def test_workload_cannot_rebind_existing_legacy_receipt_to_t107(runner):
    value = {**workload(runner.name), "execution_owner": "T107"}
    runner.reference = runner.write(runner.reference["path"], value)
    with pytest.raises(ValueError, match="another execution owner's receipt"):
        owner.prepare(runner.settings, runner.reference, root=runner.root)
    assert not (runner.root / "evidence/round3/managed" / runner.name / "intent.json").exists()
    assert runner.calls == []


def test_t107_prepare_recovers_crash_after_first_receipt_write(runner, monkeypatch):
    w = runner
    w.reference = w.write(w.reference["path"], {**workload(w.name), "execution_owner": "T107"})
    path = w.root / w.local
    path.unlink()
    monkeypatch.setattr(owner.managed, "prepare_receipt", REAL_PREPARE_RECEIPT)
    monkeypatch.setattr(owner.managed, "utcnow", lambda: w.now)
    write_receipt = owner.managed.write_receipt

    def crash_before_owner_write(path, receipt):
        if "execution_owner" in receipt:
            raise RuntimeError("Simulated crash before execution owner write")
        write_receipt(path, receipt)

    monkeypatch.setattr(owner.managed, "write_receipt", crash_before_owner_write)
    with pytest.raises(RuntimeError, match="Simulated crash"):
        owner.prepare(w.settings, w.reference, root=w.root)
    original = json.loads(path.read_bytes())
    assert original["ownership"].startswith("T107 ")
    assert "execution_owner" not in original and "create_requested_at" not in original

    monkeypatch.setattr(owner.managed, "write_receipt", write_receipt)
    intent = owner.prepare(w.settings, w.reference, root=w.root)
    recovered = json.loads(path.read_bytes())
    assert recovered["execution_owner"] == intent["execution_owner"] == "T107"
    assert {key: recovered[key] for key in original} == original
    assert owner.prepare(w.settings, w.reference, root=w.root) == intent
    assert (w.root / "evidence/SPEND.md").read_bytes().count(b"<!-- T107 managed-host") == 1
    assert w.calls == []


@pytest.mark.parametrize("change", [
    {"ownership": "T83 create receipt, exact fixture"},
    {"ownership": "T107-other create receipt, exact fixture"},
    {"create_requested_at": "2026-12-13T22:00:00+00:00"},
    {"create_requested_at": None},
    {"execution_owner": "T83"},
])
def test_t107_prepare_does_not_relabel_foreign_or_dispatched_receipt(runner, monkeypatch, change):
    w = runner
    w.reference = w.write(w.reference["path"], {**workload(w.name), "execution_owner": "T107"})
    path = w.root / w.local
    path.unlink()
    monkeypatch.setattr(owner.managed, "prepare_receipt", REAL_PREPARE_RECEIPT)
    with owner.configured(w.name, path.parent, owner_task="T107"):
        receipt = REAL_PREPARE_RECEIPT(path, w.settings, template=workload(w.name)["template"], now=w.now)
    receipt.update(change)
    owner.managed.write_receipt(path, receipt)
    original = path.read_bytes()
    with pytest.raises(ValueError, match="another execution owner's receipt"):
        owner.prepare(w.settings, w.reference, root=w.root)
    assert path.read_bytes() == original
    assert not (w.root / "evidence/round3/managed" / w.name / "intent.json").exists()
    assert w.calls == []


def test_fresh_t107_owner_uses_existing_arm_lifecycle_and_closes_registry(runner, monkeypatch):
    w = runner
    value = {**workload(w.name), "execution_owner": "T107"}
    w.reference = w.write(w.reference["path"], value)
    (w.root / w.local).unlink()
    clock, live, calls = [w.now], {}, []
    before = owner.managed.NAME, owner.managed.OWNER_TASK, owner.managed.MAX_ACCELERATORS, owner.managed.PUBLIC_RECEIPT
    monkeypatch.setattr(owner.managed, "prepare_receipt", REAL_PREPARE_RECEIPT)
    monkeypatch.setattr(owner.managed, "run_bounded", REAL_RUN_BOUNDED)
    monkeypatch.setattr(owner.managed, "enabled", lambda: True)
    monkeypatch.setattr(owner.managed, "utcnow", lambda: clock[0])
    class Arm:
        def __init__(self, settings):
            self.settings = settings
            assert owner.managed.OWNER_TASK == "T107"
        def get(self):
            calls.append("GET")
            return deepcopy(live.get("deployment"))
        def request(self, method, **kwargs):
            calls.append(method)
            if method == "PUT":
                assert owner.managed.NAME == w.name and owner.managed.OWNER_TASK == "T107"
                live["deployment"] = {"name": w.name,
                    "id": w.settings.account_resource_id + "/managedComputeDeployments/" + w.name,
                    **deepcopy(kwargs["body"]), "systemData": {"createdAt": clock[0].isoformat()}}
                live["deployment"]["properties"].update(provisioningState="Succeeded",
                    acceleratorsPerInstance=1, totalAccelerators=1)
                return deepcopy(live["deployment"])
            assert method == "DELETE"
            live.clear()
            return {}
        def close(self): calls.append("CLOSE")
    result = owner.run(w.settings, w.reference, root=w.root,
        sleep=lambda seconds: clock.__setitem__(0, clock[0] + timedelta(hours=2)), arm_factory=Arm)
    assert result["status"] == "deleted" and result["execution_owner"] == "T107"
    assert result["ownership"].startswith("T107 ")
    assert calls.count("PUT") == calls.count("DELETE") == 1 and not live
    assert (owner.managed.NAME, owner.managed.OWNER_TASK, owner.managed.MAX_ACCELERATORS, owner.managed.PUBLIC_RECEIPT) == before
    folder = w.root / "evidence/round3/managed" / w.name
    intent, ready, terminal = [json.loads((folder / name).read_bytes())
        for name in ("intent.json", "ready.json", "terminal.json")]
    assert intent["task"] == "T83"
    assert intent["execution_owner"] == ready["execution_owner"] == terminal["execution_owner"] == "T107"
    assert intent["delete_by"] == ready["delete_by"] == terminal["delete_by"]
    assert owner.checked_intent(w.settings, w.reference, root=w.root)[0] == intent
    rows = read_registry(w.root / "evidence/RESOURCES.md")
    assert len(rows) == 1 and rows[0].owner_task == "T107" and rows[0].status == "deleted"
    assert (w.root / "evidence/SPEND.md").read_bytes().count(b"<!-- T107 managed-host") == 1


def test_pending_forecast_rejects_owner_changed_between_workload_and_receipt(runner):
    w = runner
    owner.prepare(w.settings, w.reference, root=w.root)
    current = json.loads((w.root / w.local).read_bytes())
    current.update(execution_owner="T107", ownership="T107 create receipt, exact fixture")
    ref = w.write(f"evidence/round3/managed/{w.name}/ready.json", current)
    model = deepcopy(w.model)
    model["lifecycle"]["receipt_reference"] = ref
    model["identity"] = mt.deployment_identity(w.settings, current)
    with pytest.raises(ValueError, match="execution owner"):
        owner.capture_preflight(model, 100, root=w.root, now=w.now)
