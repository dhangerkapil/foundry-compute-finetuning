"""Synthetic validation-only adapter tests; no live or held-out evidence.

Selection reconstruction and lifecycle admission are explicitly mocked unit
boundaries. The full 200x2 capture is independently checked by the real
freeze_eval.capture scorer, not by a mocked freeze gate.
"""
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2 import calibration, capture, freeze_eval, infer
from labs.round2.evaluation_budget import UncertainDispatch
from labs.round2.tests.test_evaluate import record
from labs.round2.tests.test_infer import client_with, settings


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def reference(root, path):
    return {"path": path.relative_to(root).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


@pytest.fixture
def world(tmp_path, monkeypatch):
    config = settings()
    identity = {"deployment": "fsi-fixture-calibration", "model": {"name": "gpt-oss-20b-11.ft-fixture"},
        "created_at": "2026-12-11T00:00:00Z", "sku": {"name": "GlobalStandard", "capacity": 100},
        "account_sha256": hashlib.sha256(config.account_resource_id.encode()).hexdigest(),
        "endpoint_sha256": canonical_hash(config.openai_endpoint), "tenant_sha256": canonical_hash(config.tenant_id),
        "rate_limits": [{"key": "request", "count": 100, "renewalPeriod": 1},
                        {"key": "token", "count": 100000, "renewalPeriod": 1}]}
    options = {"max_completion_tokens": 100, "temperature": 1, "reasoning_effort": "medium"}
    public = tmp_path / "evidence/round2"
    put(public / "recipe.json", {"task": "T78", "variant": "round2", "held_out_unlock": False})
    recipe = reference(tmp_path, public / "recipe.json")
    selection = {"status": "selected", "recipe_sha256": recipe["sha256"], "validation_inputs": {},
                 "tracks": {track: {"request_options": options} for track in ("a", "b")}}
    put(public / "selection.json", selection)
    plan = {"schema_version": 1, "task": "T78", "pack": "a-code", "role": "round2",
        "recipe": recipe, "selection": reference(tmp_path, public / "selection.json"),
        "identity": identity, "request_options": options}
    put(public / "allowance.json", {"task": "T78", "inference_usd": 200,
                                    "recipe_sha256": recipe["sha256"]})
    shared = tmp_path / "outputs/round2/validation-allowance.json"
    legacy = {"contract_sha256": "b" * 64, "reserved_or_charged_usd": 50., "status": "complete"}
    put(shared, {"task": "T78", "runs": {"historical": legacy}})
    put(tmp_path / "evidence/lab00/prices.json", {"prices": {"tuned": {
        "input_per_million": 1., "output_per_million": 2., "hosting_per_hour": .3,
        "source": "invented unit-test rate", "as_of": "2026-12-11", "status": "fixture"}}})
    rows = [record(index) for index in range(200)]
    reads = []
    def load(pack, split, *, variant, root):
        assert (pack, split, variant, root) == ("a-code", "val", "round2", tmp_path)
        reads.append((pack, split, variant))
        return deepcopy(rows)
    checked = Mock()  # The real selection writer has separate tests.
    live = Mock(side_effect=lambda *a, **k: deepcopy(identity))
    admitted = Mock()  # No real lifecycle permission is implied by this test.
    monkeypatch.setattr(calibration, "enabled", lambda: None)
    monkeypatch.setattr(capture, "enabled", lambda: None)
    monkeypatch.setattr(calibration.select, "check", checked)
    monkeypatch.setattr(calibration.evaluate, "load_records", load)
    monkeypatch.setattr(calibration.infer, "deployment_identity", live)
    def make(outputs=None, **changes):
        client = client_with(outputs if outputs is not None else ['{"code":"A"}'] * 400)
        client.max_retries = 0
        args = {"root": tmp_path, "plan": deepcopy(plan), "settings": config, "maximum_usd": .1,
                "admit_dispatch": admitted, "client": client,
                "pacer": SimpleNamespace(acquire=Mock(return_value={"fixture": True}))}
        args.update(changes)
        return calibration.ServerlessCalibrationCapture(**args), args["client"]
    return SimpleNamespace(root=tmp_path, plan=plan, make=make, reads=reads, rows=rows,
        selection=selection, checked=checked, shared=shared, legacy=legacy, live=live, admitted=admitted)


def test_200_by_two_calibration_passes_real_freeze_gate_and_replays_without_network(world):
    adapter, client = world.make([""] + ['{"code":"A"}'] * 399)
    with adapter:
        saved = adapter.run()
        budget_contract = deepcopy(adapter.budget.contract)
    assert client.chat.completions.create.call_count == 400
    assert world.admitted.call_count == 800
    assert saved["complete"] and saved["selection_eligible"]
    assert saved["contract"]["split"] == "val" and saved["contract"]["n"] == 200
    assert saved["budget"]["attempts"] == 400 and saved["budget"]["pending_reservations"] == 0
    assert saved["summary"]["empty_n"] == saved["summary"]["invalid_n"] == 1
    assert saved["summary"]["invalid_below_one_percent"]
    assert budget_contract["binding"]["calibration_sha256"] == saved["contract_sha256"]
    assert "freeze_sha256" not in budget_contract["binding"]
    assert len(budget_contract["request_sha256s"]) == 400
    archive_bytes = adapter.archive_destination.read_bytes()
    archive = infer.read(adapter.archive_destination)
    assert len(archive["envelopes"]) == 400
    assert all("freeze_sha256" not in envelope["contract"]
               and "calibration_sha256" not in envelope["contract"]
               and "price_sha256" not in envelope["contract"] for envelope in archive["envelopes"])
    item = {"capture": reference(world.root, adapter.destination),
            "response_archive": reference(world.root, adapter.archive_destination),
            "identity": world.plan["identity"], "request_options": world.plan["request_options"]}
    proof = freeze_eval.capture(freeze_eval.Sources(world.root), "a-code", "round2", item,
                               world.rows, freeze_eval.source_hashes())
    assert proof["rows_sha256"] == saved["rows_sha256"]
    assert proof["gate"]["calibration_n"] == 200
    assert proof["gate"]["eligible_n"] == 199 and proof["gate"]["precision"] == 1.
    assert proof["gate"] == saved["summary"]["gate"]
    world.live.side_effect = AssertionError("A completed replay cannot require live serving")
    world.admitted.side_effect = AssertionError("A completed replay cannot admit new dispatches")
    resumed, replay_client = world.make()
    with resumed:
        assert resumed.run() == saved
    assert replay_client.chat.completions.create.call_count == 0
    assert adapter.archive_destination.read_bytes() == archive_bytes
    assert world.reads == [("a-code", "val", "round2")] * 2
    assert infer.read(world.shared)["runs"]["historical"] == world.legacy


@pytest.mark.parametrize("change,match", [
    ("selection", "Pinned source changed"),
    ("options", "validation-selected options"),
    ("environment", "mapped environment"),
    ("model", "declared role"),
])
def test_invalid_plan_refuses_before_loading_or_network(world, change, match):
    plan = deepcopy(world.plan)
    if change == "selection":
        plan["selection"]["sha256"] = "e" * 64
    elif change == "options":
        plan["request_options"]["reasoning_effort"] = "high"
    elif change == "environment":
        plan["identity"]["account_sha256"] = "e" * 64
    else:
        plan["identity"]["model"]["name"] = "gpt-oss-120b"
    adapter, client = world.make(plan=plan)
    before = world.shared.read_bytes()
    with pytest.raises(ValueError, match=match), adapter:
        pass
    assert client.chat.completions.create.call_count == 0 and world.reads == []
    assert world.shared.read_bytes() == before


def test_changed_selection_after_open_refuses_before_reservation(world):
    adapter, client = world.make()
    with adapter:
        put(world.root / "evidence/round2/selection.json", {})
        with pytest.raises(ValueError, match="Pinned calibration source changed"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.report()["attempts"] == 0
    assert client.chat.completions.create.call_count == 0


@pytest.mark.parametrize("wrong", ["count", "split"])
def test_incomplete_or_wrong_split_refuses_before_budget(world, monkeypatch, wrong):
    rows = deepcopy(world.rows)
    if wrong == "count":
        rows.pop()
    else:
        rows[0]["split"] = "test"
    monkeypatch.setattr(calibration.evaluate, "load_records", lambda *a, **k: rows)
    adapter, client = world.make()
    before = world.shared.read_bytes()
    with pytest.raises(ValueError, match="all 200 unique round2 validation"), adapter:
        pass
    assert client.chat.completions.create.call_count == 0
    assert world.shared.read_bytes() == before


def test_live_incarnation_change_refuses_before_reservation(world):
    adapter, client = world.make()
    changed = deepcopy(world.plan["identity"])
    changed["created_at"] = "2026-12-11T01:00:00Z"
    world.live.side_effect = lambda *a, **k: changed
    with adapter:
        with pytest.raises(ValueError, match="incarnation differs"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.report()["attempts"] == 0
    assert client.chat.completions.create.call_count == 0


def test_deadline_expires_during_budget_wait_keeps_uncertain_reservation(world, monkeypatch):
    adapter, client = world.make()
    remaining = [721]
    def admit(*args):
        if remaining[0] <= 720:
            raise ValueError("insufficient response and cleanup time")
    world.admitted.side_effect = admit
    with adapter:
        reserve = adapter.budget.reserve
        def waited(request):
            ticket = reserve(request)
            remaining[0] -= 30
            return ticket
        monkeypatch.setattr(adapter.budget, "reserve", waited)
        with pytest.raises(ValueError, match="cleanup time"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.report()["pending_reservations"] == 1
        assert list((adapter.directory / "pending").glob("*.json"))
        with pytest.raises(UncertainDispatch, match="Interrupted calibration"):
            adapter.sample_once(adapter.records[1], 0)
    assert world.admitted.call_count == 2 and client.chat.completions.create.call_count == 0
    assert infer.read(world.shared)["runs"][adapter.budget.key]["reserved_or_charged_usd"] == .1
    replay, replay_client = world.make()
    with pytest.raises(UncertainDispatch, match="historical dispatch"), replay:
        pass
    assert replay_client.chat.completions.create.call_count == 0


def test_lost_response_is_not_repeated_or_released(world, monkeypatch):
    adapter, client = world.make()
    writer = capture.infer.write_once
    def lost(path, value):
        if path.parent.name == "responses":
            raise OSError("synthetic lost durable response")
        return writer(path, value)
    with adapter:
        monkeypatch.setattr(capture.infer, "write_once", lost)
        with pytest.raises(OSError, match="lost durable response"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.report()["pending_reservations"] == 1
    monkeypatch.setattr(capture.infer, "write_once", writer)
    resumed, replay_client = world.make()
    with pytest.raises(UncertainDispatch, match="historical dispatch"), resumed:
        pass
    assert client.chat.completions.create.call_count == 1
    assert replay_client.chat.completions.create.call_count == 0


@pytest.mark.parametrize("change", ["base20b", "heldout", "lifecycle"])
def test_no_managed_or_heldout_route_and_no_default_lifecycle(world, change):
    args = {}
    if change == "lifecycle":
        args["admit_dispatch"] = None
    else:
        plan = deepcopy(world.plan)
        if change == "base20b":
            plan["role"] = "base20b"
        else:
            plan["split"] = "sealed-v2"
        args["plan"] = plan
    with pytest.raises(ValueError):
        world.make(**args)
    assert world.reads == []
