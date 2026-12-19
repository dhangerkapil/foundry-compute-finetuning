"""Integrated capture tests use invented records and fake service clients only."""
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2 import capture, evaluate, infer
from labs.round2.evaluation_budget import BudgetBlocked, UncertainDispatch
from labs.round2.tests.test_evaluate import cohort, record
from labs.round2.tests.test_infer import client_with, settings


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def world(tmp_path, monkeypatch):
    config = settings()
    identity = {"deployment": "fsi-fixture-eval", "model": {"name": "gpt-oss-20b-11.ft-fixture"},
        "created_at": "2026-12-11T12:00:00Z", "sku": {"name": "GlobalStandard", "capacity": 100},
        "account_sha256": hashlib.sha256(config.account_resource_id.encode()).hexdigest(),
        "endpoint_sha256": canonical_hash(config.openai_endpoint), "tenant_sha256": canonical_hash(config.tenant_id),
        "rate_limits": [{"key": "request", "count": 100, "renewalPeriod": 1},
                        {"key": "token", "count": 100000, "renewalPeriod": 1}]}
    gate = evaluate.calibrate_gate(cohort())
    frozen = {"freeze_sha256": "f" * 64, "packs": {"a-code": {"roles": {"round2": {
        "identity": identity, "request_options": {"max_completion_tokens": 100, "temperature": 1,
                                                     "reasoning_effort": "medium"}, "gate": gate}}}}}
    freeze_path = tmp_path / "evidence/round2/evaluation-freeze.json"
    put(freeze_path, frozen)
    recipe = tmp_path / "evidence/round2/recipe.json"
    put(recipe, {"task": "T78", "held_out_unlock": False})
    put(recipe.with_name("allowance.json"), {"task": "T78", "inference_usd": 200,
        "recipe_sha256": hashlib.sha256(recipe.read_bytes()).hexdigest()})
    shared = tmp_path / "outputs/round2/validation-allowance.json"
    legacy = {"contract_sha256": "b" * 64, "reserved_or_charged_usd": 50., "status": "complete"}
    put(shared, {"task": "T78", "runs": {"historical": legacy}})
    put(tmp_path / "evidence/lab00/prices.json", {"prices": {"tuned": {
        "input_per_million": 1., "output_per_million": 2.}}})
    rows = [record(i, split="realistic") for i in range(20)]
    events = []
    def checked(*args, **kwargs):
        events.append("freeze")
        return deepcopy(frozen)
    def loaded(pack, split, **kwargs):
        assert events[0] == "freeze"
        assert pack == "a-code" and split == "realistic"
        events.append("records")
        return deepcopy(rows)
    live = Mock(side_effect=lambda *a, **k: deepcopy(identity))
    monkeypatch.setattr(capture, "enabled", lambda: events.append("enabled"))
    monkeypatch.setattr(capture.freeze_eval, "check", checked)
    monkeypatch.setattr(capture.evaluate, "load_records", loaded)
    monkeypatch.setattr(capture.infer, "deployment_identity", live)
    monkeypatch.setattr(capture, "enabled", lambda: None)
    admitted = Mock(side_effect=lambda *a: events.append("admit"))
    pacer = SimpleNamespace(acquire=Mock(side_effect=lambda *a: events.append("pace") or {"fixture": True}))
    def make(outputs=None, **changes):
        client = client_with(outputs if outputs is not None else ['{"code":"A"}'] * 40)
        client.max_retries = 0
        args = {"root": tmp_path, "freeze_path": "evidence/round2/evaluation-freeze.json",
            "pack": "a-code", "role": "round2", "split": "realistic", "settings": config,
            "maximum_usd": .1, "admit_dispatch": admitted, "pacer": pacer, "client": client}
        args.update(changes)
        return capture.FrozenServerlessCapture(**args), args["client"]
    return SimpleNamespace(root=tmp_path, make=make, frozen=frozen, freeze_path=freeze_path,
        rows=rows, shared=shared, legacy=legacy, events=events, live=live, admitted=admitted, pacer=pacer)


def test_budget_reservation_and_intent_exist_before_real_capture_call(world):
    adapter, client = world.make()
    original = client.chat.completions.create.side_effect
    def observe(**kwargs):
        attempts = infer.read(adapter.budget.local.path)["attempts"]
        assert len(attempts) == 1 and attempts[0]["status"] == "reserved_before_dispatch"
        assert list((adapter.directory / "pending").glob("*.json"))
        shared = infer.read(world.shared)
        assert shared["runs"][adapter.budget.key]["reserved_or_charged_usd"] == .1
        assert shared["runs"]["historical"] == world.legacy
        assert world.events[-3:] == ["pace", "admit", "admit"]
        assert [m["role"] for m in kwargs["messages"]] == ["system", "user"]
        return next(original)
    client.chat.completions.create.side_effect = observe
    with adapter:
        response = adapter.sample_once(adapter.records[0], 0)
        assert response["output"] == '{"code":"A"}'
        assert adapter.budget.local.state["attempts"][0]["status"] == "response_saved"
    assert client.chat.completions.create.call_count == 1


def test_complete_capture_replay_makes_no_network_and_never_double_charges(world):
    adapter, client = world.make()
    with adapter:
        first = adapter.run()
    assert first["complete"] and not first["selection_eligible"]
    assert first["budget"]["attempts"] == 40
    assert first["summary"]["gate"]["accepted_n"] == 20
    archive_bytes = adapter.archive_destination.read_bytes()
    archive = infer.read(adapter.archive_destination)
    assert archive["capture_contract_sha256"] == first["contract_sha256"]
    assert len(archive["envelopes"]) == 40
    for envelope in archive["envelopes"]:
        original = adapter.directory / "responses" / (envelope["request_sha256"] + ".json")
        assert envelope == infer.read(original)
    world.live.side_effect = AssertionError("Completed cache cannot consult live serving")
    replay, replay_client = world.make()
    with replay:
        second = replay.run()
    assert first == second
    assert client.chat.completions.create.call_count == 40
    assert replay_client.chat.completions.create.call_count == 0
    assert replay.archive_destination.read_bytes() == archive_bytes
    assert infer.read(world.shared)["runs"][adapter.budget.key]["reserved_or_charged_usd"] == pytest.approx(.0016)
    assert infer.read(world.shared)["runs"]["historical"] == world.legacy


def test_changed_published_archive_is_never_replaced(world):
    adapter, _ = world.make()
    with adapter:
        adapter.run()
    archive = infer.read(adapter.archive_destination)
    archive["envelopes"].pop()
    put(adapter.archive_destination, archive)
    before = adapter.archive_destination.read_bytes()
    replay, client = world.make()
    with replay, pytest.raises(ValueError, match="overwrite published held-out response archive"):
        replay.run()
    assert client.chat.completions.create.call_count == 0
    assert adapter.archive_destination.read_bytes() == before


@pytest.mark.parametrize("first", ["", RuntimeError("private fixture URL must not escape")])
def test_failed_first_sample_is_recorded_and_second_never_replaces_it(world, first):
    adapter, client = world.make([first, '{"code":"A"}'])
    with adapter:
        samples = [adapter.sample_once(adapter.records[0], i) for i in (0, 1)]
        row = evaluate.score_samples(adapter.records[0], samples, "code")
        assert row["invalid"] and not row["correct"] and row["agreement_score"] == 0
        assert len({s["request_sha256"] for s in samples}) == 2
        assert adapter.sample_once(adapter.records[0], 0) == samples[0]
    assert client.chat.completions.create.call_count == 2


def test_freeze_failure_precedes_any_heldout_load_or_budget_reservation(world, monkeypatch):
    def denied(*args, **kwargs):
        raise ValueError("incomplete freeze")
    monkeypatch.setattr(capture.freeze_eval, "check", denied)
    before = world.shared.read_bytes()
    adapter, client = world.make()
    with pytest.raises(ValueError, match="incomplete freeze"):
        with adapter:
            pass
    assert "records" not in world.events
    assert world.shared.read_bytes() == before
    assert client.chat.completions.create.call_count == 0


@pytest.mark.parametrize("field", ["created_at", "model", "sku", "account_sha256"])
def test_exact_live_identity_drift_refuses_before_dispatch_reservation(world, field):
    adapter, client = world.make()
    bad = deepcopy(world.frozen["packs"]["a-code"]["roles"]["round2"]["identity"])
    bad[field] = "changed"
    world.live.side_effect = lambda *a, **k: bad
    with adapter:
        with pytest.raises(ValueError, match="incarnation differs"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.state["attempts"] == []
    assert client.chat.completions.create.call_count == 0


def test_deadline_recheck_after_pacing_refuses_without_paid_attempt(world):
    adapter, client = world.make()
    def expired(*args):
        assert world.pacer.acquire.call_count == 1
        raise ValueError("original deployment deadline expired")
    world.admitted.side_effect = expired
    with adapter:
        with pytest.raises(ValueError, match="deadline expired"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.state["attempts"] == []
    assert client.chat.completions.create.call_count == 0


def test_deadline_rechecked_after_budget_wait_retains_uncertain_attempt(world, monkeypatch):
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
        assert not list((adapter.directory / "responses").glob("*.json"))
        with pytest.raises(UncertainDispatch, match="Interrupted capture"):
            adapter.sample_once(adapter.records[1], 0)
    assert world.admitted.call_count == 2 and client.chat.completions.create.call_count == 0
    assert infer.read(world.shared)["runs"][adapter.budget.key]["reserved_or_charged_usd"] == .1
    replay, replay_client = world.make()
    with pytest.raises(UncertainDispatch, match="historical dispatch"), replay:
        pass
    assert replay_client.chat.completions.create.call_count == 0


def test_unknown_dispatch_retains_reservation_and_blocks_all_new_calls(world, monkeypatch):
    adapter, client = world.make()
    original_write = capture.infer.write_once
    def interrupted(path, value):
        if path.parent.name == "responses":
            raise OSError("synthetic power loss after service response")
        return original_write(path, value)
    with adapter:
        monkeypatch.setattr(capture.infer, "write_once", interrupted)
        with pytest.raises(OSError, match="power loss"):
            adapter.sample_once(adapter.records[0], 0)
        with pytest.raises(UncertainDispatch, match="Interrupted capture"):
            adapter.sample_once(adapter.records[1], 0)
        assert adapter.budget.local.state["attempts"][0]["status"] == "reserved_before_dispatch"
    monkeypatch.setattr(capture.infer, "write_once", original_write)
    resumed, resumed_client = world.make()
    with pytest.raises(UncertainDispatch, match="historical dispatch is never retried"):
        with resumed:
            pass
    assert client.chat.completions.create.call_count == 1
    assert resumed_client.chat.completions.create.call_count == 0
    assert infer.read(world.shared)["runs"][adapter.budget.key]["reserved_or_charged_usd"] == .1


def test_saved_later_response_settles_before_earlier_cached_replay(world, monkeypatch):
    adapter, client = world.make()
    with adapter:
        adapter.sample_once(adapter.records[0], 0)
        def interrupted(*args):
            raise OSError("synthetic interruption before settlement")
        monkeypatch.setattr(adapter.budget, "settle", interrupted)
        with pytest.raises(OSError, match="before settlement"):
            adapter.sample_once(adapter.records[0], 1)
    resumed, resumed_client = world.make()
    with resumed:
        assert resumed.sample_once(resumed.records[0], 0)["output"] == '{"code":"A"}'
        assert resumed.sample_once(resumed.records[0], 1)["output"] == '{"code":"A"}'
        assert resumed.budget.local.report()["attempts"] == 2
        assert not resumed.budget.uncertain
    assert client.chat.completions.create.call_count == 2
    assert resumed_client.chat.completions.create.call_count == 0


def test_orphan_dispatch_intent_blocks_all_new_work_on_reopen(world):
    adapter, _ = world.make()
    with adapter:
        put(adapter.directory / "pending" / ("e" * 64 + ".json"), {"status": "unknown"})
    resumed, resumed_client = world.make()
    with pytest.raises(UncertainDispatch, match="Orphan"):
        with resumed:
            pass
    assert resumed_client.chat.completions.create.call_count == 0


def test_shared_block_stops_actual_client_dispatch_after_run_was_admitted(world):
    adapter, client = world.make()
    with adapter:
        state = infer.read(world.shared)
        state["evaluation_block"] = {"reason": "fixture stop"}
        put(world.shared, state)
        with pytest.raises(BudgetBlocked, match="blocked"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.state["attempts"] == []
    assert client.chat.completions.create.call_count == 0


def test_published_freeze_changed_during_pacing_stops_before_admission(world):
    adapter, client = world.make()
    def change(*args):
        world.freeze_path.write_text("{}", encoding="utf-8")
    world.pacer.acquire.side_effect = change
    with adapter:
        with pytest.raises(ValueError, match="receipt or capture implementation changed"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.state["attempts"] == []
    assert world.admitted.call_count == client.chat.completions.create.call_count == 0


def test_forged_record_cannot_reach_dispatch(world):
    adapter, client = world.make()
    with adapter:
        forged = deepcopy(adapter.records[0])
        forged["messages"][1]["content"] = "replacement"
        with pytest.raises(ValueError, match="unchanged member"):
            adapter.sample_once(forged, 0)
    assert client.chat.completions.create.call_count == 0


def test_retrying_client_refused_before_budget_dispatch_reservation(world):
    adapter, client = world.make()
    client.max_retries = 2
    with adapter:
        with pytest.raises(ValueError, match="retries explicitly disabled"):
            adapter.sample_once(adapter.records[0], 0)
        assert adapter.budget.local.state["attempts"] == []
    assert client.chat.completions.create.call_count == 0


@pytest.mark.parametrize("changes", [{"role": "base20b"}, {"admit_dispatch": None}, {"split": "val"}])
def test_missing_lifecycle_and_unsupported_routes_fail_before_open(world, changes):
    with pytest.raises(ValueError):
        world.make(**changes)
    assert world.events == []
