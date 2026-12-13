"""Offline accounting boundaries; all requests and receipts are synthetic."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from threading import Barrier

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2.evaluation_budget import EvaluationBudget, BudgetBlocked, UncertainDispatch
from labs.round2 import evaluation_budget as module


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def world(tmp_path):
    public = tmp_path / "evidence/round2"
    put(public / "recipe.json", {"task": "T78", "fixture": True})
    recipe_sha = hashlib.sha256((public / "recipe.json").read_bytes()).hexdigest()
    put(public / "allowance.json", {"task": "T78", "recipe_sha256": recipe_sha, "inference_usd": 200})
    shared = tmp_path / "outputs/round2/validation-allowance.json"
    legacy = {"contract_sha256": "a" * 64, "reserved_or_charged_usd": 50., "status": "complete", "at": "historical"}
    put(shared, {"task": "T78", "runs": {"old-pack/old-validation": legacy}, "retained_metadata": "keep"})
    def make(name="first", maximum=.1, **kwargs):
        return EvaluationBudget(tmp_path, tmp_path / "outputs/round2/future" / name, name,
            freeze_sha256=kwargs.get("freeze_sha256", "b" * 64), incarnation_sha256="c" * 64,
            price=kwargs.get("price", {"input_per_million": 1., "output_per_million": 2.}), maximum=maximum)
    return make, shared, legacy


def request(budget, value="synthetic request"):
    return {**budget.binding, "messages": [{"role": "user", "content": value}],
            "options": {"max_completion_tokens": 100}}


def capture(budget, contract, ticket, **usage):
    response = {"prompt_tokens": 20, "completion_tokens": 10, "error": None,
                "_budget_attempt_id": ticket.attempt_id, **usage}
    put(budget.directory / "responses" / (ticket.request_sha256 + ".json"),
        {"contract": contract, "request_sha256": ticket.request_sha256,
         "response": response, "response_sha256": canonical_hash(response)})


def test_calibration_binds_legacy_request_hashes_without_a_fake_freeze(world):
    make, shared, legacy = world
    initial = make()
    contract = {"incarnation_sha256": "c" * 64,
        "messages": [{"role": "system", "content": "Return JSON"}, {"role": "user", "content": "Invented"}],
        "options": {"max_completion_tokens": 100}}
    kwargs = {"calibration_sha256": "d" * 64, "request_sha256s": [canonical_hash(contract)],
              "incarnation_sha256": "c" * 64, "price": initial.price, "maximum": .1}
    directory = initial.root / "outputs/round2/calibration-fixture"
    with EvaluationBudget(initial.root, directory, "calibration-fixture", **kwargs) as budget:
        assert "freeze_sha256" not in budget.binding
        assert budget.contract["binding"]["calibration_sha256"] == "d" * 64
        assert budget.contract["request_sha256s"] == [canonical_hash(contract)]
        changed = {**contract, "messages": [{"role": "user", "content": "Undeclared"}]}
        with pytest.raises(BudgetBlocked, match="predeclared calibration"):
            budget.reserve(changed)
        assert budget.local.report()["attempts"] == 0
        ticket = budget.reserve(contract)
        capture(budget, contract, ticket)
        budget.settle(ticket.request_sha256)
        first = budget.complete()
    with EvaluationBudget(initial.root, directory, "calibration-fixture", **kwargs) as replay:
        assert replay.reserve(contract).replay
        assert replay.complete() == first
    assert json.loads(shared.read_text())["runs"]["old-pack/old-validation"] == legacy
    changed_kwargs = {**kwargs, "request_sha256s": [canonical_hash(changed)]}
    with pytest.raises(BudgetBlocked, match="budget contract changed"):
        with EvaluationBudget(initial.root, directory, "calibration-fixture", **changed_kwargs):
            pass


@pytest.mark.parametrize("binding", [
    {},
    {"freeze_sha256": "b" * 64, "calibration_sha256": "d" * 64},
    {"calibration_sha256": "d" * 64},
    {"calibration_sha256": "d" * 64, "request_sha256s": []},
    {"calibration_sha256": "d" * 64, "request_sha256s": ["e" * 64, "e" * 64]},
    {"freeze_sha256": "b" * 64, "request_sha256s": ["e" * 64]},
])
def test_ambiguous_or_unbounded_calibration_mode_refused_before_ledger_write(world, binding):
    make, shared, _ = world
    initial = make()
    before = shared.read_bytes()
    with pytest.raises(BudgetBlocked):
        EvaluationBudget(initial.root, initial.directory, "bad-mode", incarnation_sha256="c" * 64,
                         price=initial.price, maximum=.1, **binding)
    assert shared.read_bytes() == before


def test_concurrent_reservations_preserve_history_and_respect_cumulative_boundary(world):
    make, shared, legacy = world
    barrier = Barrier(2)
    def enter(name):
        barrier.wait()
        try:
            with make(name, maximum=100):
                return "admitted"
        except BudgetBlocked:
            return "blocked"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(enter, ["one", "two"]))
    assert sorted(results) == ["admitted", "blocked"]
    state = json.loads(shared.read_text())
    assert state["runs"]["old-pack/old-validation"] == legacy
    assert state["retained_metadata"] == "keep"
    assert sum(x["reserved_or_charged_usd"] for x in state["runs"].values()) == 150


def test_shared_byte_lock_excludes_another_process_until_release(tmp_path):
    path = tmp_path / "shared.lock"
    code = """from pathlib import Path
import sys
from labs.round2.evaluation_budget import file_lock
print('ready', flush=True)
with file_lock(Path(sys.argv[1]), timeout_seconds=5):
    print('acquired', flush=True)
"""
    child = None
    try:
        with module.file_lock(path):
            assert path.stat().st_size == 1
            child = subprocess.Popen([sys.executable, "-c", code, str(path)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            assert child.stdout.readline().strip() == "ready"
            with pytest.raises(subprocess.TimeoutExpired):
                child.communicate(timeout=.2)
        stdout, stderr = child.communicate(timeout=10)
        assert child.returncode == 0, stderr
        assert stdout.strip() == "acquired"
    finally:
        if child is not None and child.poll() is None:
            child.terminate(); child.communicate(timeout=5)


def test_exact_200_dollar_boundary_and_next_run_block(world):
    make, shared, _ = world
    with make("a", maximum=100), make("b", maximum=50):
        with pytest.raises(BudgetBlocked, match="Cumulative"):
            with make("c", maximum=.01):
                pass
    assert sum(x["reserved_or_charged_usd"] for x in json.loads(shared.read_text())["runs"].values()) == 200


def test_dispatch_ceiling_is_reserved_before_send_and_unknown_blocks_retry(world):
    make, shared, _ = world
    with make() as budget:
        req = request(budget); ticket = budget.reserve(req)
        local = json.loads(budget.local.path.read_text())
        assert local["attempts"][0]["charged_usd"] == budget.local.ceiling(req)
        assert not ticket.replay
        with pytest.raises(UncertainDispatch):
            budget.reserve(req)
        with pytest.raises(UncertainDispatch):
            budget.complete()
    with make() as resumed:
        with pytest.raises(UncertainDispatch, match="historical"):
            resumed.reserve(request(resumed, "another request"))
        capture(resumed, req, ticket)
        resumed.settle(ticket.request_sha256)
        assert resumed.reserve(req).replay
        report = resumed.complete()
    assert report["attempts"] == 1
    assert json.loads(shared.read_text())["runs"]["evaluation/first"]["reserved_or_charged_usd"] == .00004


def test_completed_cache_replay_is_idempotent_and_cannot_admit_new_work(world):
    make, shared, _ = world
    with make() as budget:
        req = request(budget); ticket = budget.reserve(req); capture(budget, req, ticket)
        budget.settle(ticket.request_sha256); budget.complete()
    before = json.loads(shared.read_text())["runs"]["evaluation/first"]["reserved_or_charged_usd"]
    with make() as resumed:
        assert resumed.reserve(req).replay
        resumed.settle(ticket.request_sha256)
        with pytest.raises(BudgetBlocked, match="Completed"):
            resumed.reserve(request(resumed, "new request"))
        resumed.complete()
    assert json.loads(shared.read_text())["runs"]["evaluation/first"]["reserved_or_charged_usd"] == before


@pytest.mark.parametrize("usage", [{"prompt_tokens": None}, {"completion_tokens": None}, {"error": {"type": "TransportError"}}])
def test_missing_usage_and_errors_keep_full_request_ceiling(world, usage):
    make, _, _ = world
    with make() as budget:
        req = request(budget); ticket = budget.reserve(req); ceiling = budget.local.ceiling(req)
        capture(budget, req, ticket, **usage)
        assert budget.settle(ticket.request_sha256) == ceiling
        assert budget.complete()["charged_or_reserved_usd"] == ceiling


def test_observed_overage_blocks_other_already_admitted_runs_globally(world):
    make, shared, _ = world
    with make("a") as first, make("b") as second:
        req = request(first); ticket = first.reserve(req)
        capture(first, req, ticket, prompt_tokens=200000)
        with pytest.raises(BudgetBlocked, match="shared evaluation stopped"):
            first.settle(ticket.request_sha256)
        state = json.loads(shared.read_text())
        assert state["evaluation_block"]["reason"] == "observed_usage_exceeded_reservation"
        assert state["runs"]["evaluation/a"]["reserved_or_charged_usd"] > .1
        with pytest.raises(BudgetBlocked, match="blocked"):
            second.reserve(request(second))
    with pytest.raises(BudgetBlocked, match="blocked"):
        with make("third"):
            pass


@pytest.mark.parametrize("change", [{"freeze_sha256": "d" * 64}, {"price": {"input_per_million": 2., "output_per_million": 2.}}])
def test_same_run_cannot_switch_freeze_or_price(world, change):
    make, shared, _ = world
    with make():
        pass
    before = shared.read_bytes()
    with pytest.raises(BudgetBlocked, match="contract changed"):
        with make(**change):
            pass
    assert shared.read_bytes() == before


def test_same_key_cannot_reuse_shared_envelope_from_second_directory_even_on_retry(world):
    make, shared, _ = world
    with make() as original:
        first_contract = original.contract_sha
        alternate_directory = original.directory.with_name("alternate")
        before = shared.read_bytes()
        for _ in range(2):
            alternate = EvaluationBudget(original.root, alternate_directory, "first",
                freeze_sha256=original.binding["freeze_sha256"],
                incarnation_sha256=original.binding["incarnation_sha256"],
                price=original.price, maximum=original.maximum)
            with pytest.raises(BudgetBlocked, match="another immutable budget contract"):
                with alternate:
                    pytest.fail("Second directory acquired the same shared budget")
            assert alternate.contract_sha != first_contract
            assert shared.read_bytes() == before
        assert not (alternate_directory / "budget.json").exists()
        req = request(original)
        ticket = original.reserve(req)
        capture(original, req, ticket)
        original.settle(ticket.request_sha256)
        assert original.complete()["attempts"] == 1


@pytest.mark.parametrize("field", ["freeze_sha256", "incarnation_sha256", "price_sha256"])
def test_request_identity_drift_stops_before_reservation(world, field):
    make, _, _ = world
    with make() as budget:
        req = request(budget); req[field] = "e" * 64
        with pytest.raises(BudgetBlocked, match="differs"):
            budget.reserve(req)
        assert not budget.local.state["attempts"]


@pytest.mark.parametrize("bad", [-1, float("nan"), float("inf"), True, "2"])
def test_corrupt_shared_numeric_state_fails_closed(world, bad):
    make, shared, _ = world
    state = json.loads(shared.read_text()); state["runs"]["old-pack/old-validation"]["reserved_or_charged_usd"] = bad
    put(shared, state)
    with pytest.raises(BudgetBlocked, match="finite and nonnegative"):
        with make():
            pass


def test_unknown_shared_transaction_stops_and_remains_recorded(world):
    make, shared, _ = world
    state = json.loads(shared.read_text()); state["pending_transaction"] = {"status": "unknown"}; put(shared, state)
    before = shared.read_bytes()
    with pytest.raises(UncertainDispatch, match="Unknown shared"):
        with make():
            pass
    assert shared.read_bytes() == before


def test_changed_settled_response_cannot_release_or_replay(world):
    make, _, _ = world
    with make() as budget:
        req = request(budget); ticket = budget.reserve(req); capture(budget, req, ticket)
        budget.settle(ticket.request_sha256)
        capture(budget, req, ticket, prompt_tokens=1)
        with pytest.raises(BudgetBlocked, match="response changed"):
            budget.reserve(req)
        with pytest.raises(BudgetBlocked, match="response changed"):
            budget.complete()


def test_missing_authoritative_ledger_never_bootstraps_empty_history(world):
    make, shared, _ = world
    shared.unlink()
    for _ in range(2):
        with pytest.raises(BudgetBlocked, match="Authoritative.*missing"):
            with make():
                pass
        assert not shared.exists()


def test_missing_original_local_ledger_cannot_be_manufactured_on_retry(world):
    make, shared, _ = world
    with make() as original:
        original.reserve(request(original))
        local_path = original.local.path
    local_path.unlink()  # Unknown dispatch had no response before history was lost.
    before = shared.read_bytes()
    for _ in range(2):
        with pytest.raises(UncertainDispatch, match="lost its local ledger"):
            with make():
                pass
        assert not local_path.exists()
        assert shared.read_bytes() == before


@pytest.mark.parametrize("failure_stage,overage", [("local", False), ("shared_commit", False),
                                                    ("local", True), ("shared_commit", True)])
def test_interrupted_settlement_leaves_global_stop_and_never_unpins_local_response(world, monkeypatch, failure_stage, overage):
    make, shared, _ = world
    original_replace = module._replace
    with make("a") as first, make("b") as second:
        req = request(first); ticket = first.reserve(req)
        capture(first, req, ticket, prompt_tokens=200000 if overage else 20)
        shared_writes = [0]
        def failing(path, value):
            if path == shared:
                shared_writes[0] += 1
                if failure_stage == "shared_commit" and shared_writes[0] == 2:
                    raise OSError("synthetic interruption after atomic local settlement")
            if failure_stage == "local" and path == first.local.path:
                assert json.loads(shared.read_text())["pending_transaction"]["request_sha256"] == ticket.request_sha256
                raise OSError("synthetic interruption before atomic local settlement")
            return original_replace(path, value)
        monkeypatch.setattr(module, "_replace", failing)
        with pytest.raises(OSError):
            first.settle(ticket.request_sha256)
        state = json.loads(shared.read_text())
        assert state["pending_transaction"]["kind"] == "evaluation_settlement"
        local = json.loads(first.local.path.read_text())["attempts"][0]
        if failure_stage == "local":
            assert local["status"] == "reserved_before_dispatch" and "evaluation_response_sha256" not in local
        else:
            assert local["status"] == "response_saved"
            assert local["evaluation_response_sha256"] == state["pending_transaction"]["response_sha256"]
        with pytest.raises(UncertainDispatch, match="Unknown shared"):
            second.reserve(request(second))
    monkeypatch.setattr(module, "_replace", original_replace)
    with pytest.raises(UncertainDispatch, match="Unknown shared"):
        with make("a"):
            pass
    with pytest.raises(UncertainDispatch, match="Unknown shared"):
        with make("c"):
            pass
