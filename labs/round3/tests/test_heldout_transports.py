"""Serving-route integration on generated fixtures; no real held-out reads."""
from contextlib import nullcontext
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
import sys
from types import SimpleNamespace

import pytest

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.round3 import heldout as ho, heldout_capture as hc
from labs.round3 import managed_owner as mo, managed_transport as mt, measurement_host as mh
from labs.round3.tests.test_heldout import world, forbid_item_reads  # noqa: F401


@pytest.fixture
def transport_world(world, monkeypatch):
    w = world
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
        "accelerators_per_instance": 1, "ownership": "T83 create receipt, fixture only",
        "deployment": {"name": name, "id": settings.account_resource_id + "/managedComputeDeployments/" + name,
            "sku": {"name": "GlobalManagedCompute", "capacity": 1},
            "systemData": {"createdAt": (now - timedelta(minutes=26)).isoformat()},
            "properties": {"model": mt.managed.MODEL, "deploymentTemplate": template,
                "acceleratorType": "A100_80GB", "acceleratorsPerInstance": 1, "totalAccelerators": 1,
                "versionUpgradeOption": "NoAutoUpgrade", "provisioningState": "Succeeded"}}}
    ready_ref = w.write(f"evidence/round3/managed/{name}/ready.json", receipt)
    model = {"status": "ready", "serving": "managed", "delete_by": receipt["delete_by"],
        "identity": mt.deployment_identity(settings, receipt),
        "lifecycle": {"kind": mt.KIND, "receipt_reference": ready_ref}}
    w.models["base-managed"] = model
    (w.root / "evidence/SPEND.md").write_bytes(b"# Fixture spend\r\n\r\nPrior entry.\r\n")
    monkeypatch.setattr(mt, "resource_lock", lambda *a, **k: nullcontext())
    monkeypatch.setattr(hc.time, "time", lambda: now.timestamp())
    calls, live_checks, preflights, ordering, client_options = [], [], [], [], []
    class Client:
        # Deliberately unsafe injected defaults must be rebound at dispatch.
        max_retries = 7
        timeout = None
        def with_options(self, **options):
            client_options.append(options)
            return SimpleNamespace(**options)
    client = Client()
    def paid(client, contract):
        assert client.max_retries == 0 and client.timeout == 120
        calls.append(deepcopy(contract)); ordering.append("request")
        return {"output": '{"code":["A"]}', "error": None, "attempts": 1, "sdk_max_retries": 0,
                "prompt_tokens": 10, "completion_tokens": 5, "finish_reason": "stop"}
    def live(settings, actual_model, pack, role, *, root):
        live_checks.append((pack, role)); ordering.append("identity")
        return deepcopy(actual_model["identity"])
    def preflight(actual_model, pending_count, *, root, dispatcher_concurrency):
        assert actual_model == model and root == w.root and dispatcher_concurrency == 1
        preflights.append(pending_count); ordering.append("managed_preflight")
        return {"fits_remaining_window": True, "pending_count": pending_count}
    def forbidden(*args, **kwargs):
        pytest.fail("Managed capture must not use serverless quota pacing")
    monkeypatch.setattr(hc.infer, "_capture", paid)
    monkeypatch.setattr(hc.infer, "QuotaPacer", forbidden)
    monkeypatch.setattr(hc.host, "pacing_preflight", forbidden)
    monkeypatch.setattr(mo, "capture_preflight", preflight)
    original_load = ho.load_records
    def load(*args, **kwargs):
        assert "managed_preflight" in ordering
        ordering.append("item_loader")
        return original_load(*args, **kwargs)
    monkeypatch.setattr(ho, "load_records", load)
    plan, ref = w.freeze()
    def run(**kwargs):
        return hc.capture(ref, w.pack, "sealed-v3", "base-managed", root=w.root,
            settings=settings, client=client, enable_check=lambda root: None,
            identity_reader=kwargs.pop("identity_reader", live), **kwargs)
    return SimpleNamespace(**vars(w), settings=settings, now=now, name=name, receipt=receipt,
        ready_ref=ready_ref, model=model, calls=calls, live_checks=live_checks, preflights=preflights,
        ordering=ordering, client_options=client_options, plan_value=plan, ref=ref, run=run, live=live)


def test_managed_route_checks_before_items_bypasses_quota_pacer_and_keeps_shared_cost(transport_world, monkeypatch):
    w = transport_world
    result = w.run()
    assert len(w.calls) == 100 and w.preflights == [100, 100]
    assert w.client_options == [{"timeout": 120, "max_retries": 0}] * 100
    assert w.ordering.index("identity") < w.ordering.index("managed_preflight") < w.ordering.index("item_loader")
    assert len(w.live_checks) == 101
    assert result["price_key"] == "managed-dedicated"
    assert result["cost_estimate_usd"] is result["planning_estimate_usd"] is None
    assert "no per-cell token cost" in result["cost_basis"]
    price = hc.read(w.root / result["price_reference"]["path"])
    assert price == mt.cost_snapshot(w.model, root=w.root)
    assert price["rate"] is price["token_usd"] is None
    assert price["estimated_hourly_usd"] == 3.95
    assert price["estimated_lifetime_usd_through_snapshot"] == pytest.approx(4 / 60 * 3.95)
    ledger = w.root / "evidence/SPEND.md"
    saved = ledger.read_bytes()
    assert saved.count(b"<!-- T83 managed-host") == 1
    assert b"\n" not in saved.replace(b"\r\n", b"")
    forbid_item_reads(monkeypatch)
    def no_live(*args, **kwargs):
        pytest.fail("Completed managed evidence must verify without host or ledger writes")
    monkeypatch.setattr(mt, "record_hosting_estimate", no_live)
    monkeypatch.setattr(mo, "capture_preflight", no_live)
    assert w.run(identity_reader=no_live) == result
    assert ledger.read_bytes() == saved and len(w.calls) == 100


def test_managed_preflight_failure_precedes_first_dataset_byte(transport_world, monkeypatch):
    w = transport_world
    def impossible(model, pending_count, **kwargs):
        assert pending_count == 100
        raise ValueError("pending workload cannot fit")
    monkeypatch.setattr(mo, "capture_preflight", impossible)
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="cannot fit"):
        w.run()
    assert not w.calls and "item_loader" not in w.ordering


def test_partial_managed_resume_forecasts_only_remaining_first_answers(transport_world, monkeypatch):
    w = transport_world
    checks = []
    def owner_stops(settings, model, pack, role, *, root):
        checks.append(True)
        if len(checks) == 3:
            raise ValueError("owner temporarily stopped before next intent")
        return deepcopy(model["identity"])
    with pytest.raises(ValueError, match="owner temporarily stopped"):
        w.run(identity_reader=owner_stops)
    assert len(w.calls) == 1
    pending_counts = []
    def remaining(model, pending_count, **kwargs):
        pending_counts.append(pending_count)
        if pending_count > 99:
            raise ValueError("only actual remaining calls fit")
        return {"fits_remaining_window": True, "pending_count": pending_count}
    monkeypatch.setattr(mo, "capture_preflight", remaining)
    result = w.run()
    assert pending_counts and set(pending_counts) == {99}
    assert result["complete"] and len(w.calls) == 100


def test_managed_offline_verifier_rebuilds_immutable_host_snapshot(transport_world, monkeypatch):
    w = transport_world
    result = w.run()
    price_path = w.root / result["price_reference"]["path"]
    price = hc.read(price_path)
    price["maximum_host_window_usd"] += 1
    price_path.write_text(json.dumps(price), encoding="utf-8")
    result["price_reference"]["sha256"] = hash_file(price_path)
    result["result_sha256"] = canonical_hash({k: v for k, v in result.items() if k != "result_sha256"})
    ledger = (w.root / "evidence/SPEND.md").read_bytes()
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="immutable incarnation receipt"):
        hc.verify_saved(w.ref, result, root=w.root)
    assert (w.root / "evidence/SPEND.md").read_bytes() == ledger


def test_managed_lifecycle_dispatch_delegates_exact_bound_role(world, monkeypatch):
    model = world.models["base-managed"] | {"lifecycle": {"kind": mt.KIND}}
    seen = []
    def identity(settings, actual, pack, role, *, root):
        seen.append((settings, actual, pack, role, root))
        return {"verified": True}
    monkeypatch.setattr(mt, "lifecycle_identity", identity)
    settings = object()
    assert hc.lifecycle_identity(settings, model, world.pack, "base-managed", root=world.root) == {"verified": True}
    assert seen == [(settings, model, world.pack, "base-managed", world.root)]


@pytest.mark.parametrize("live_upgrade", ["AutoUpgrade", None])
def test_managed_live_upgrade_policy_cannot_bypass_frozen_model_identity(transport_world, monkeypatch, live_upgrade):
    w = transport_world
    w.write(f"outputs/round3/managed/{w.name}/managed.json", w.receipt)
    monkeypatch.setattr(mt, "owner_alive", lambda path: True)
    def arm(settings, name):
        value = deepcopy(w.receipt["deployment"])
        if live_upgrade is None:
            value["properties"].pop("versionUpgradeOption")
        else:
            value["properties"]["versionUpgradeOption"] = live_upgrade
        return value
    with pytest.raises(ValueError):
        mt.lifecycle_identity(w.settings, w.model, w.pack, "base-managed", root=w.root, now=w.now, arm_reader=arm)


def test_managed_owner_stop_during_arm_read_prevents_dispatch_identity(transport_world, monkeypatch):
    w = transport_world
    w.write(f"outputs/round3/managed/{w.name}/managed.json", w.receipt)
    monkeypatch.setattr(mt, "owner_alive", lambda path: True)
    def arm(settings, name):
        w.write(f"outputs/round3/managed/{w.name}/stop.json", {"reason": "fixture owner stopped during GET"})
        return deepcopy(w.receipt["deployment"])
    with pytest.raises(ValueError):
        mt.lifecycle_identity(w.settings, w.model, w.pack, "base-managed", root=w.root, now=w.now, arm_reader=arm)


@pytest.fixture
def measurement_world(world, monkeypatch):
    w = world
    model = w.models["round3"]
    operation = "fixture-measurement"
    intent = {"task": "T83", "operation_id": operation, "pack": w.pack, "role": "round3",
        "name": model["identity"]["deployment"], "model": deepcopy(model["identity"]["model"]),
        "delete_by": model["delete_by"]}
    reference = w.write(f"evidence/round3/measurement-hosts/{operation}/intent.json", intent)
    model["lifecycle"] = {"kind": "round3.measurement_host", "operation_id": operation, "intent_reference": reference}
    seen = []
    def identity(settings, actual, *, root):
        seen.append((settings, actual, root))
        return deepcopy(model["identity"])
    monkeypatch.setattr(mh, "identity", identity)
    return SimpleNamespace(**vars(w), model=model, operation=operation, intent=intent,
                           intent_ref=reference, owner_calls=seen)


def test_measurement_descriptor_delegates_the_exact_durable_owner(measurement_world):
    w = measurement_world
    settings = object()
    assert hc.lifecycle_identity(settings, w.model, w.pack, "round3", root=w.root) == w.model["identity"]
    assert w.owner_calls == [(settings, w.operation, w.root)]


@pytest.mark.parametrize("change", ["pack", "role", "operation", "deployment", "model", "deadline", "path", "bytes"])
def test_measurement_descriptor_mismatch_never_calls_owner(measurement_world, change):
    w = measurement_world
    model = deepcopy(w.model)
    pack, role = w.pack, "round3"
    if change == "pack": pack = "b-code"
    elif change == "role": role = "oss120b"
    elif change == "operation": model["lifecycle"]["operation_id"] = "other-operation"
    elif change == "deployment": model["identity"]["deployment"] = "fsi-other-host"
    elif change == "model": model["identity"]["model"]["name"] = "other-model"
    elif change == "deadline": model["delete_by"] = "2099-01-02T00:00:00+00:00"
    elif change == "path": model["lifecycle"]["intent_reference"]["path"] = "evidence/round3/elsewhere.json"
    else: w.write(w.intent_ref["path"], w.intent | {"changed": True})
    with pytest.raises(ValueError):
        hc.lifecycle_identity(object(), model, pack, role, root=w.root)
    assert not w.owner_calls


def test_measurement_runtime_rejects_changed_incarnation_before_items(measurement_world, monkeypatch):
    w = measurement_world
    plan, reference = w.freeze()
    def different(settings, operation, *, root):
        return w.model["identity"] | {"created_at": "different-incarnation"}
    monkeypatch.setattr(mh, "identity", different)
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="incarnation differs"):
        hc.runtime_check(reference, plan, w.pack, "sealed-v3", "round3", object(), root=w.root,
                         enable_check=lambda root: None)


def test_capture_cli_propagates_only_repo_secondary_environment(world, monkeypatch):
    seen, settings = [], object()
    monkeypatch.setattr(hc, "ROOT", world.root)
    monkeypatch.setattr(hc.Settings, "load", lambda path: seen.append(("env", path)) or settings)
    monkeypatch.setattr(hc, "capture", lambda *args, **kwargs: seen.append(("capture", args, kwargs)) or {"complete": True})
    monkeypatch.setattr(sys, "argv", ["heldout_capture", "capture", "--plan", "evidence/round3/fixture.json",
        "--plan-sha256", "a" * 64, "--pack", "a-code", "--split", "sealed-v3", "--role", "round3",
        "--env-file", ".env.round3-secondary"])
    hc.main()
    assert seen[0] == ("env", world.root / ".env.round3-secondary")
    assert seen[1][0] == "capture" and seen[1][2] == {"settings": settings}


def test_capture_cli_rejects_foreign_environment_before_settings_or_capture(world, monkeypatch):
    monkeypatch.setattr(hc, "ROOT", world.root)
    def forbidden(*args, **kwargs):
        pytest.fail("Foreign environment must fail before loading settings")
    monkeypatch.setattr(hc.Settings, "load", forbidden)
    monkeypatch.setattr(hc, "capture", forbidden)
    monkeypatch.setattr(sys, "argv", ["heldout_capture", "capture", "--plan", "evidence/round3/fixture.json",
        "--plan-sha256", "a" * 64, "--pack", "a-code", "--split", "sealed-v3", "--role", "round3",
        "--env-file", "../foreign.env"])
    with pytest.raises(SystemExit) as error:
        hc.main()
    assert error.value.code == 1
