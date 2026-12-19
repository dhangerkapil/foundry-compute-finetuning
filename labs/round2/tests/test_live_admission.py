"""Common hosting accounting uses invented funding receipts and no cloud/data."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2 import live_admission as live, managed_slots
from labs.round2.tests.test_final_serving import world as final_world


def put(root, relative, value):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    return {"path": relative, "sha256": hashlib.sha256(raw).hexdigest()}


def make_world(tmp_path, monkeypatch):
    monkeypatch.setattr(live.run, "enabled", lambda: None)
    root = tmp_path
    recipe_path = root / "evidence/round2/recipe.json"
    recipe = ({"path": "evidence/round2/recipe.json", "sha256": hashlib.sha256(recipe_path.read_bytes()).hexdigest()}
              if recipe_path.exists() else
              put(root, "evidence/round2/recipe.json", {"task": "T78", "held_out_unlock": False}))
    forecast = put(root, "evidence/round2/forecast.json", {"task": "T78",
        "sources_sha256": {"evidence/round2/recipe.json": recipe["sha256"]},
        "recommendation": {"proposed_total_task_reserve_usd": 635, "admission_project_envelope_usd": 1388.03}})
    previous = put(root, "evidence/round2/previous-allowance.json", {"task": "T78",
        "recipe_sha256": recipe["sha256"], "training_usd": 400, "inference_usd": 200, "hosting_usd": 35,
        "total_reserve_usd": 635, "forecast_path": forecast["path"], "forecast_sha256": forecast["sha256"]})
    prior_state = {"recipe_sha256": recipe["sha256"], "candidates": {
        "pilot": 3.6, "actual_prior_gpu": 4., live.MANAGED_KEY: 15.8}}
    prior = put(root, "evidence/round2/prior-hosting.json", prior_state)
    put(root, "evidence/round2/serving/reservations.json", prior_state)
    spec = {"schema_version": 1, "task": "T78", "owner_task": "T78", "lifetime_seconds": 7200,
        "capture_slots_per_pack": {pack: 1 for pack in live.run.PACKS}, "probe_ordinals": list(range(20)),
        "price": {"hosting_per_hour": 3.95, "source": "invented test price", "as_of": "2026-12-12"},
        "allowance": {}, "prior_hosting": prior, "calibration_controls": {}}
    cost = managed_slots.costing(spec, recipe["sha256"])
    allowance = {"task": "T78", "recipe_sha256": recipe["sha256"], "training_usd": 400,
        "inference_usd": 200, "hosting_usd": 100, "managed_compute_usd": cost["maximum_usd"],
        "managed_compute_costing_sha256": canonical_hash(cost), "total_reserve_usd": 700,
        "previous_allowance": previous, "forecast": forecast,
        "prior_project_commitments_usd": {"prior_envelope": 597.03, "retained_t75": 126, "later_work": 30},
        "project_envelope_usd": 1453.03}
    spec["allowance"] = put(root, live.ALLOWANCE_PATH, allowance)
    ref = put(root, "evidence/round2/managed-hosting-spec.json", spec)
    ledger = live.HostingLedger(root, ref)
    prepared = {"pack": "a-extract", "recipe_sha256": recipe["sha256"], "model": "fixture-selected-model",
        "selection_sha256": "1" * 64, "workload": {"managed_gpu_reserve_usd": cost["maximum_usd"],
                                                   "hosting_reservation_usd": 1.2}}
    return SimpleNamespace(root=root, recipe=recipe, spec=spec, ref=ref, cost=cost, allowance=allowance,
                           prior=prior_state, ledger=ledger, prepared=prepared)


@pytest.fixture
def world(tmp_path, monkeypatch):
    return make_world(tmp_path, monkeypatch)


def state(world):
    return live.run.read(world.ledger.path)


def write_state(world, value):
    put(world.root, "evidence/round2/serving/reservations.json", value)


def test_placeholder_replaced_once_and_actual_history_preserved(world):
    before = world.ledger.path.read_bytes()
    first = world.ledger.reserve()
    value = state(world)
    assert first["total_reserved_or_charged_usd"] == pytest.approx(70.8)
    assert value["candidates"]["actual_prior_gpu"] == 4.
    assert value["candidates"][live.MANAGED_KEY] == pytest.approx(63.2)
    assert value["managed_compute"]["migration"] == {
        "prior_ledger_sha256": hashlib.sha256(before).hexdigest(),
        "superseded_planning_placeholder_usd": 15.8, "actual_prior_charges_preserved_separately": True}
    fixed = world.ledger.path.read_bytes()
    assert world.ledger.reserve() == first
    assert world.ledger.path.read_bytes() == fixed
    assert first["cloud_admission"] is False


def test_missing_ledger_never_creates_empty_history(world):
    world.ledger.path.unlink()
    with pytest.raises(ValueError, match="never reset history"):
        world.ledger.reserve()
    assert not world.ledger.path.exists()


def test_newer_reservations_are_counted_instead_of_stale_prior_snapshot(world):
    value = state(world)
    value["candidates"]["new-concurrent-host"] = 35
    write_state(world, value)
    before = world.ledger.path.read_bytes()
    with pytest.raises(ValueError, match="exceed the hosting allowance"):
        world.ledger.reserve()
    assert world.ledger.path.read_bytes() == before


@pytest.mark.parametrize("key,value", [("pending_transaction", {"unknown": True}), ("hosting_block", {"reason": "overage"})])
def test_uncertain_or_blocked_ledger_cannot_admit(world, key, value):
    current = state(world)
    current[key] = value
    write_state(world, current)
    with pytest.raises(ValueError, match="requires reconciliation"):
        world.ledger.reserve()


@pytest.mark.parametrize("amount", [0, 7.9, 20, True, float("inf"), -1])
def test_only_exact_legacy_placeholder_can_be_superseded(world, amount):
    value = state(world)
    value["candidates"][live.MANAGED_KEY] = amount
    world.ledger.path.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(ValueError):
        world.ledger.reserve()


def test_historical_actual_charge_cannot_disappear(world):
    value = state(world)
    value["candidates"].pop("actual_prior_gpu")
    write_state(world, value)
    with pytest.raises(ValueError, match="lost a historical"):
        world.ledger.reserve()


def test_every_window_allocates_inside_one_top_level_reserve(world):
    for pack in live.run.PACKS:
        for window in ("calibration/" + pack, "capture/" + pack + "/1"):
            proof = world.ledger.reserve_window(window, canonical_hash(window))
            assert proof["maximum_usd"] == pytest.approx(7.9)
            assert proof["cloud_admission"] is False
    current = state(world)
    assert len(current["managed_compute"]["windows"]) == 8
    assert sum(current["candidates"].values()) == pytest.approx(70.8)


def test_existing_window_is_idempotent_but_cannot_adopt_another_incarnation(world):
    first = world.ledger.reserve_window("calibration/a-code", "a" * 64)
    assert world.ledger.reserve_window("calibration/a-code", "a" * 64) == first
    with pytest.raises(ValueError, match="another incarnation"):
        world.ledger.reserve_window("calibration/a-code", "b" * 64)


@pytest.mark.parametrize("window", ["capture/a-code/2", "capture/foreign/1", "calibration/foreign", ""])
def test_unplanned_window_is_rejected_without_changing_ledger(world, window):
    before = world.ledger.path.read_bytes()
    with pytest.raises(ValueError, match="not declared"):
        world.ledger.reserve_window(window, "a" * 64)
    assert world.ledger.path.read_bytes() == before


def test_concurrent_allocations_cannot_lose_updates_or_double_count(world):
    windows = ["calibration/" + pack for pack in live.run.PACKS]
    with ThreadPoolExecutor(max_workers=4) as workers:
        results = list(workers.map(lambda key: world.ledger.reserve_window(key, canonical_hash(key)), windows))
    assert len(results) == 4
    assert set(state(world)["managed_compute"]["windows"]) == set(windows)
    assert sum(state(world)["candidates"].values()) == pytest.approx(70.8)


def test_changed_allowance_during_locked_admission_is_rejected(world, monkeypatch):
    original = world.ledger._install
    def changed(state, contract):
        original(state, contract)
        altered = deepcopy(world.allowance)
        altered["hosting_usd"] = 1
        put(world.root, live.ALLOWANCE_PATH, altered)
    monkeypatch.setattr(world.ledger, "_install", changed)
    before = world.ledger.path.read_bytes()
    with pytest.raises(ValueError, match="Funding source changed"):
        world.ledger.reserve()
    assert world.ledger.path.read_bytes() == before


def test_pinned_spec_refuses_changed_current_allowance(world):
    put(world.root, live.ALLOWANCE_PATH, {**world.allowance, "hosting_usd": 1000})
    with pytest.raises(ValueError, match="Pinned source changed"):
        world.ledger.reserve()


def test_side_allowance_cannot_authorize_spending(world):
    spec = deepcopy(world.spec)
    spec["allowance"] = put(world.root, "evidence/round2/unapproved-allowance.json", world.allowance)
    ref = put(world.root, "evidence/round2/side-spec.json", spec)
    with pytest.raises(ValueError, match="current canonical allowance"):
        live.HostingLedger(world.root, ref).reserve()


def test_project_envelope_checks_run_before_hosting_commit(world):
    spec = deepcopy(world.spec)
    allowance = deepcopy(world.allowance)
    allowance["project_envelope_usd"] = 1
    spec["allowance"] = put(world.root, live.ALLOWANCE_PATH, allowance)
    ref = put(world.root, "evidence/round2/changed-spec.json", spec)
    before = world.ledger.path.read_bytes()
    with pytest.raises(ValueError, match="Project envelope"):
        live.HostingLedger(world.root, ref).reserve()
    assert world.ledger.path.read_bytes() == before


def test_reserved_window_metadata_and_prior_charges_cannot_be_removed(world):
    world.ledger.reserve_window("calibration/a-code", "a" * 64)
    value = state(world)
    value["managed_compute"]["windows"]["calibration/a-code"]["maximum_usd"] = .01
    write_state(world, value)
    with pytest.raises(ValueError, match="reservation changed"):
        world.ledger.reserve()


def test_final_workload_reserves_its_hosting_once_without_second_gpu_envelope(world):
    first = world.ledger.reserve_final("a-extract", world.prepared)
    assert first["total_reserved_or_charged_usd"] == pytest.approx(72.)
    assert world.ledger.reserve_final("a-extract", world.prepared) == first
    assert state(world)["candidates"][live.MANAGED_KEY] == pytest.approx(63.2)


def test_final_workload_cannot_keep_old_placeholder(world):
    world.prepared["workload"]["managed_gpu_reserve_usd"] = 15.8
    with pytest.raises(ValueError, match="authoritative Q38"):
        world.ledger.reserve_final("a-extract", world.prepared)


def test_final_model_workload_and_existing_reservation_cannot_change(world):
    world.ledger.reserve_final("a-extract", world.prepared)
    world.prepared["model"] = "changed-model"
    with pytest.raises(ValueError, match="workload/model changed"):
        world.ledger.reserve_final("a-extract", world.prepared)
    value = state(world)
    value["candidates"].pop("final/a-extract")
    write_state(world, value)
    with pytest.raises(ValueError, match="amounts must be finite|removed or changed"):
        world.ledger.reserve()


def test_dispatch_wrapper_runs_concrete_lifecycle_and_rechecks_current_ledger(world, monkeypatch):
    monkeypatch.setattr(live.run, "ROOT", world.root)
    monkeypatch.setattr(live.final, "load", lambda *a: (deepcopy(world.prepared), {}))
    calls = []
    class Lifecycle:
        def __init__(self, settings, pack, runner=None):
            assert pack == "a-extract"
        def __call__(self, identity, request):
            calls.append((identity, request))
            value = state(world)
            value["candidates"]["new-live-reservation"] = 40
            write_state(world, value)
    monkeypatch.setattr(live.final, "FinalDispatchAdmission", Lifecycle)
    admission = live.FinalDispatchAdmission(object(), "a-extract", world.ref)
    with pytest.raises(ValueError, match="exceeds the authoritative allowance"):
        admission({"fixture": "identity"}, {"fixture": "request"})
    assert len(calls) == 1


def test_lifecycle_failure_cannot_be_replaced_by_caller_supplied_proof(world, monkeypatch):
    monkeypatch.setattr(live.run, "ROOT", world.root)
    monkeypatch.setattr(live.final, "load", lambda *a: (deepcopy(world.prepared), {}))
    class Lifecycle:
        def __init__(self, *a, **kw):
            pass
        def __call__(self, *a):
            raise ValueError("actual cleanup monitor is stale")
    monkeypatch.setattr(live.final, "FinalDispatchAdmission", Lifecycle)
    admission = live.FinalDispatchAdmission(object(), "a-extract", world.ref)
    with pytest.raises(ValueError, match="actual cleanup monitor"):
        admission({}, {"cleanup_proof": {"status": "active"}})


def test_create_wrapper_uses_real_selected_lifecycle_and_one_current_reserve(final_world, monkeypatch):
    funding = make_world(live.run.ROOT, monkeypatch)
    final_world.plan["managed_gpu_reserve_usd"] = funding.cost["maximum_usd"]
    first = live.create_final(final_world.settings, final_world.pack, final_world.plan,
                              funding.ref, runner=final_world.arm)
    second = live.create_final(final_world.settings, final_world.pack, final_world.plan,
                               funding.ref, runner=final_world.arm)
    assert first == second
    assert first["state"]["status"] == "ready"
    assert sum(method == "PUT" for method, _ in final_world.arm.calls) == 1
    assert sum(state(funding)["candidates"].values()) == pytest.approx(72.)


def test_create_wrapper_rechecks_funding_immediately_before_forwarded_put(final_world, monkeypatch):
    funding = make_world(live.run.ROOT, monkeypatch)
    final_world.plan["managed_gpu_reserve_usd"] = funding.cost["maximum_usd"]
    original = live.final.ensure_registered
    def register_and_add_competing_reserve(intent):
        original(intent)
        current = state(funding)
        current["candidates"]["concurrent-hosting"] = 40
        write_state(funding, current)
    monkeypatch.setattr(live.final, "ensure_registered", register_and_add_competing_reserve)
    with pytest.raises(ValueError, match="exceeds the authoritative allowance"):
        live.create_final(final_world.settings, final_world.pack, final_world.plan,
                          funding.ref, runner=final_world.arm)
    assert not any(method == "PUT" for method, _ in final_world.arm.calls)
    _, public = live.final.paths(final_world.pack)
    receipt = live.run.read(public / "state.json")
    # The existing lifecycle wrote its conservative dispatch journal before
    # invoking the supplied runner. The failed call must not erase or replay it.
    assert receipt["put_dispatched"] is True
    assert receipt["status"] == "needs_reconciliation"


def test_create_wrapper_refuses_changed_second_preparation_before_cloud_put(final_world, monkeypatch):
    funding = make_world(live.run.ROOT, monkeypatch)
    final_world.plan["managed_gpu_reserve_usd"] = funding.cost["maximum_usd"]
    original = live.final.prepare
    calls = []
    def changed(*args, **kwargs):
        result = original(*args, **kwargs)
        calls.append(True)
        if len(calls) == 2:
            result["job_id"] = "ftjob-changed-second-preparation"
        return result
    monkeypatch.setattr(live.final, "prepare", changed)
    with pytest.raises(ValueError):
        live.create_final(final_world.settings, final_world.pack, final_world.plan,
                          funding.ref, runner=final_world.arm)
    assert not any(method == "PUT" for method, _ in final_world.arm.calls)


def test_recipe_changed_during_admission_is_detected_before_ledger_commit(world, monkeypatch):
    original = world.ledger._install
    def changed(state, contract):
        original(state, contract)
        put(world.root, "evidence/round2/recipe.json", {"task": "T78", "changed": True})
    monkeypatch.setattr(world.ledger, "_install", changed)
    before = world.ledger.path.read_bytes()
    with pytest.raises(ValueError, match="Funding source changed"):
        world.ledger.reserve()
    assert world.ledger.path.read_bytes() == before
