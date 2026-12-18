"""Managed transport fixtures only; no deployment or held-out dataset access."""
from contextlib import nullcontext
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import hashlib
import json
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round3 import managed_transport as mt


@pytest.fixture
def world(tmp_path, monkeypatch):
    settings = SimpleNamespace(account_resource_id="fixture-account", tenant_id="fixture-tenant",
        openai_endpoint="https://fixture.invalid/openai/v1", subscription_id="fixture-subscription")
    now = datetime(2026, 12, 13, 22, tzinfo=UTC)
    name = "fsi-lab03-base-fixture"
    template = mt.managed.TEMPLATE_PREFIX + "versions/1"
    receipt = {"name": name, "status": "ready", "api_version": mt.managed.API_VERSION,
        "account_sha256": mt.managed.account_fingerprint(settings), "model_asset_version": "10",
        "created_at": (now - timedelta(minutes=30)).isoformat(),
        "create_requested_at": (now - timedelta(minutes=29)).isoformat(),
        "accepted_at": (now - timedelta(minutes=25)).isoformat(), "updated_at": now.isoformat(),
        "delete_by": (now + timedelta(minutes=90)).isoformat(),
        "request": mt.managed.deployment_body(template), "max_accelerators": 1,
        "accelerators_per_instance": 1, "ownership": "T83 create receipt, exact fixture",
        "deployment": {"name": name, "id": settings.account_resource_id + "/managedComputeDeployments/" + name,
            "sku": {"name": "GlobalManagedCompute", "capacity": 1},
            "systemData": {"createdAt": (now - timedelta(minutes=26)).isoformat()},
            "properties": {"model": mt.managed.MODEL, "deploymentTemplate": template,
                "acceleratorType": "A100_80GB", "acceleratorsPerInstance": 1, "totalAccelerators": 1,
                "versionUpgradeOption": "NoAutoUpgrade", "provisioningState": "Succeeded"}}}
    def write(relative, value):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
        return {"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    reference = write(f"evidence/round3/managed/{name}/ready.json", receipt)
    local = f"outputs/round3/managed/{name}/managed.json"
    write(local, receipt)
    model = {"status": "ready", "serving": "managed", "delete_by": receipt["delete_by"],
        "identity": mt.deployment_identity(settings, receipt),
        "lifecycle": {"kind": mt.KIND, "receipt_reference": reference}}
    monkeypatch.setattr(mt, "owner_alive", lambda path: True)
    calls = []
    def arm(settings, name):
        calls.append(name)
        return deepcopy(receipt["deployment"])
    def identity(**kwargs):
        return mt.lifecycle_identity(settings, model, "a-code", "base-managed", root=tmp_path,
            now=now, arm_reader=kwargs.pop("arm_reader", arm), **kwargs)
    return SimpleNamespace(root=tmp_path, settings=settings, now=now, name=name,
        receipt=receipt, reference=reference, local=local, write=write, model=model, calls=calls, identity=identity)


def test_ready_owned_untuned_incarnation_matches_frozen_identity(world):
    assert world.identity() == world.model["identity"]
    assert world.calls == [world.name]
    identity = world.model["identity"]
    assert identity["model"]["name"] == "gpt-oss-20b"
    assert identity["model"]["version"] == "10"
    assert identity["endpoint_sha256"] == canonical_hash(world.settings.openai_endpoint)
    assert identity["rate_limits"] == []


@pytest.mark.parametrize("change", ["account", "deadline", "model", "template", "gpu", "stale", "future", "service", "owner"])
def test_changed_or_stale_runtime_fails_before_arm(world, change):
    value = deepcopy(world.receipt)
    if change == "account": value["account_sha256"] = "0" * 64
    elif change == "deadline": value["delete_by"] = (world.now + timedelta(minutes=91)).isoformat()
    elif change == "model": value["deployment"]["properties"]["model"] = "other-model"
    elif change == "template": value["deployment"]["properties"]["deploymentTemplate"] = mt.managed.TEMPLATE_PREFIX + "versions/2"
    elif change == "gpu": value["deployment"]["properties"]["totalAccelerators"] = 2
    elif change == "stale": value["updated_at"] = (world.now - timedelta(seconds=181)).isoformat()
    elif change == "future": value["updated_at"] = (world.now + timedelta(seconds=1)).isoformat()
    elif change == "service": value["deployment"]["systemData"]["createdAt"] = world.now.isoformat()
    else: value["ownership"] = "T78 borrowed host"
    world.write(world.local, value)
    with pytest.raises(ValueError): world.identity()
    assert world.calls == []


@pytest.mark.parametrize("live", ["labels/latest", "labels/other"])
def test_label_request_accepts_only_the_echoed_label(world, live):
    value = deepcopy(world.receipt)
    label = mt.managed.TEMPLATE_PREFIX + "labels/latest"
    value["request"] = mt.managed.deployment_body(label)
    value["deployment"]["properties"]["deploymentTemplate"] = mt.managed.TEMPLATE_PREFIX + live
    if live == "labels/latest":
        assert mt.validate_receipt(value, world.settings, name=world.name, delete_by=value["delete_by"],
            now=world.now)["deployment_template"] == label
    else:
        with pytest.raises(ValueError):
            mt.validate_receipt(value, world.settings, name=world.name, delete_by=value["delete_by"], now=world.now)


@pytest.mark.parametrize("reason", ["stopped", "lock_missing", "snapshot_changed"])
def test_owner_or_immutable_receipt_failure_precedes_arm(world, monkeypatch, reason):
    if reason == "stopped": world.write(world.local.replace("managed.json", "stop.json"), {})
    elif reason == "lock_missing": monkeypatch.setattr(mt, "owner_alive", lambda path: False)
    else: world.write(world.reference["path"], {})
    with pytest.raises(ValueError): world.identity()
    assert world.calls == []


@pytest.mark.parametrize("change", ["account", "service", "gpu", "template", "state"])
def test_changed_arm_child_cannot_inherit_saved_ready_receipt(world, change):
    def arm(settings, name):
        value = deepcopy(world.receipt["deployment"])
        if change == "account": value["id"] = "different-account/" + name
        elif change == "service": value["systemData"]["createdAt"] = world.now.isoformat()
        elif change == "gpu": value["properties"]["acceleratorsPerInstance"] = 2
        elif change == "template": value["properties"]["deploymentTemplate"] = mt.managed.TEMPLATE_PREFIX + "versions/2"
        else: value["properties"]["provisioningState"] = "Deleting"
        return value
    with pytest.raises(ValueError): world.identity(arm_reader=arm)


def test_wrong_role_and_traversal_are_rejected(world):
    with pytest.raises(ValueError, match="base-managed"):
        mt.lifecycle_identity(world.settings, world.model, "a-code", "round3", root=world.root)
    with pytest.raises(ValueError):
        mt.path_in(world.root, "outputs/round3/managed/../../outside.json", "outputs/round3/managed/")


def test_shared_gpu_cost_has_no_fabricated_token_or_per_cell_charge(world):
    value = mt.dedicated_cost(world.receipt, at=world.now)
    assert value["price_key"] == "managed-dedicated"
    assert value["rate"] is value["token_usd"] is value["cost_estimate_usd"] is value["planning_estimate_usd"] is None
    assert value["estimated_hourly_usd"] == 3.95
    assert value["estimated_lifetime_usd_through_snapshot"] == pytest.approx(29 / 60 * 3.95)
    assert value["maximum_host_window_usd"] == pytest.approx(119 / 60 * 3.95)


def test_dedicated_cost_refuses_outside_lifetime_and_missing_gpu_count(world):
    with pytest.raises(ValueError): mt.dedicated_cost(world.receipt, at=world.now + timedelta(hours=2))
    value = deepcopy(world.receipt); value["accelerators_per_instance"] = None
    with pytest.raises(ValueError): mt.dedicated_cost(value, at=world.now)


def test_host_ledger_records_once_and_preserves_line_endings(world, monkeypatch):
    path = world.root / "evidence/SPEND.md"
    original = b"# Fixture spend\r\n\r\nExisting operation.\r\n"
    path.write_bytes(original)
    monkeypatch.setattr(mt, "resource_lock", lambda *a, **k: nullcontext())
    first = mt.record_hosting_estimate(world.model, root=world.root)
    saved = path.read_bytes()
    assert saved.startswith(original) and saved.count(b"<!-- T83 managed-host") == 1
    assert b"\n" not in saved.replace(b"\r\n", b"")
    assert mt.record_hosting_estimate(world.model, root=world.root) == first
    assert path.read_bytes() == saved


def test_host_cost_cannot_borrow_another_models_receipt(world):
    model = deepcopy(world.model)
    model["identity"]["deployment"] = "fsi-another-host"
    with pytest.raises(ValueError, match="frozen model incarnation"):
        mt.record_hosting_estimate(model, root=world.root)


def test_frozen_cost_snapshot_rebuilds_after_host_deletion_without_ledger_write(world):
    first = mt.cost_snapshot(world.model, root=world.root)
    (world.root / world.local).unlink()
    assert mt.cost_snapshot(world.model, root=world.root) == first
    assert not (world.root / "evidence/SPEND.md").exists()


def test_transport_disables_sdk_retries_and_keeps_empty_failure(world, monkeypatch):
    configurations, calls = [], []
    class Client:
        def with_options(self, **options):
            configurations.append(options)
            return self
    client = Client()
    response = {"output": "", "error": {"type": "TimeoutError"}, "prompt_tokens": None,
                "completion_tokens": None, "attempts": 1, "sdk_max_retries": 0}
    monkeypatch.setattr(mt.infer, "_capture", lambda actual, contract: calls.append((actual, contract)) or response)
    contract = {"deployment": world.name, "messages": [{"role": "user", "content": "fixture only"}], "options": {}}
    assert mt.capture_once(client, contract) is response
    assert configurations == [{"timeout": 120, "max_retries": 0}]
    assert len(calls) == 1


def test_arm_get_uses_exact_name_without_changing_legacy_global(world, monkeypatch):
    urls, closed = [], []
    original_name = mt.managed.NAME
    class Arm:
        def __init__(self, settings):
            self.collection = "https://management.azure.com/fixture/managedComputeDeployments"
        def request(self, method):
            urls.append((method, self.url)); return {"fixture": True}
        def close(self): closed.append(True)
    monkeypatch.setattr(mt, "ScopedManagedArm", Arm)
    assert mt.get_live(world.settings, world.name) == {"fixture": True}
    assert urls == [("GET", "https://management.azure.com/fixture/managedComputeDeployments/" + world.name)]
    assert closed == [True] and mt.managed.NAME == original_name
