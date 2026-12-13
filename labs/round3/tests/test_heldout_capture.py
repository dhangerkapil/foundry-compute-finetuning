"""Fixture-only capture tests: no cloud and no repository held-out item reads."""
from contextlib import nullcontext
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round3 import evaluate as ev
from labs.round3 import heldout as ho
from labs.round3 import heldout_capture as hc
from labs.round3.tests.test_heldout import world, forbid_item_reads  # noqa: F401


@pytest.fixture
def capture_world(world, monkeypatch):
    settings = SimpleNamespace(tenant_id="private-tenant", openai_endpoint="https://private.invalid")
    calls, live_checks, pacing = [], [], []
    identity = world.models["round3"]["identity"]
    identity["rate_limits"] = [{"key": "request", "count": 100, "renewalPeriod": 1},
                               {"key": "token", "count": 1000000, "renewalPeriod": 1}]
    world.models["base-managed"]["identity"]["rate_limits"] = deepcopy(identity["rate_limits"])
    world.models["round3"]["lifecycle"] = {"kind": "round3.host", "candidate_id": "a-code-e1-lr03",
        "intent_reference": {"path": "evidence/round3/hosting/a-code-e1-lr03/intent.json", "sha256": "a" * 64}}
    def live(settings, model, pack, role, *, root):
        live_checks.append((pack, role))
        return deepcopy(model["identity"])
    def paid(client, contract):
        calls.append(deepcopy(contract))
        return {"output": '{"code":["A"]}', "error": None, "attempts": 1, "sdk_max_retries": 0,
                "prompt_tokens": 10, "completion_tokens": 5, "finish_reason": "stop"}
    class Pacer:
        def __init__(self, limits, path):
            pass
        def acquire(self, contract):
            pacing.append(deepcopy(contract))
    monkeypatch.setattr(hc.infer, "_capture", paid)
    monkeypatch.setattr(hc.infer, "QuotaPacer", Pacer)
    monkeypatch.setattr(hc, "record_spend", lambda *a, **kw: {"price_key": "tuned", "planning_estimate_usd": 0.01,
        "rate": {"input_per_million": .07, "output_per_million": .3}})
    plan, ref = world.freeze()
    def run(**kwargs):
        return hc.capture(ref, world.pack, "sealed-v3", "round3", root=world.root,
            settings=settings, client=object(), enable_check=lambda root: None,
            identity_reader=kwargs.pop("identity_reader", live), **kwargs)
    return SimpleNamespace(**vars(world), settings=settings, calls=calls, live_checks=live_checks,
                           pacing=pacing, plan_value=plan, ref=ref, run=run, live=live)


def test_complete_capture_first_answers_and_offline_resume(capture_world, monkeypatch):
    w = capture_world
    result = w.run()
    assert len(w.calls) == len(w.pacing) == 100
    assert len(w.live_checks) == 101
    assert result["summary"]["overall"]["metrics"]["code_exact"] == 1
    assert result["workflow_claim"] is False and result["sample_index"] == 0
    row = result["rows"][0]
    raw = hc.read(w.root / row["raw_reference"]["path"])
    assert raw["contract"] == w.calls[0]
    assert w.calls[0]["messages"] == row["messages"]
    assert w.calls[0]["options"] == w.spec["request_options"][w.pack]
    assert raw["response"]["sample_id"] == canonical_hash(w.calls[0])
    forbid_item_reads(monkeypatch)
    def no_live(*args, **kwargs):
        pytest.fail("Completed archive must resume without a live host")
    assert w.run(identity_reader=no_live) == result
    assert len(w.calls) == 100
    report = hc.report(w.ref, root=w.root)
    cells = report["packs"][w.pack]["splits"]["sealed-v3"]
    assert cells["roles"]["round1"]["status"] == "historical"
    assert cells["roles"]["round2"]["status"] == "unavailable"
    assert cells["roles"]["round3"]["status"] == "complete"
    assert cells["roles"]["base-managed"]["status"] == "missing"
    assert cells["paired_against_base"] == {}


def test_last_answer_crash_can_finalize_after_host_deleted(capture_world, monkeypatch):
    w = capture_world
    result = w.run()
    _, public = hc.locations(w.plan_value, w.pack, "sealed-v3", "round3", root=w.root)
    (public / "result.json").unlink()
    forbid_item_reads(monkeypatch)
    def no_live(*args, **kwargs):
        pytest.fail("Raw-complete recovery must not need a live host")
    assert w.run(identity_reader=no_live) == result
    assert len(w.calls) == 100


def test_report_pairs_complete_saved_roles_with_frozen_controls(capture_world, monkeypatch):
    w = capture_world
    w.run()
    # Injected fixture identity/price adapters exercise the offline report's
    # multi-role format. No managed lifecycle adapter or cloud call is used.
    def wrong(client, contract):
        return {"output": '{"code":["B"]}', "error": None, "attempts": 1, "sdk_max_retries": 0,
                "prompt_tokens": 10, "completion_tokens": 5}
    monkeypatch.setattr(hc.infer, "_capture", wrong)
    hc.capture(w.ref, w.pack, "sealed-v3", "base-managed", root=w.root, settings=w.settings,
               client=object(), enable_check=lambda root: None, identity_reader=w.live)
    forbid_item_reads(monkeypatch)
    result = hc.report(w.ref, root=w.root)
    pack = result["packs"][w.pack]
    assert pack["controls"] == w.plan_value["packs"][w.pack]["controls"]
    paired = pack["splits"]["sealed-v3"]["paired_against_base"]["round3"]["paired"]
    assert paired["n"] == 100
    assert paired["overall"]["code_exact"]["difference"] == 1
    assert paired["by_subtask"]["mcc"]["code_exact"]["ci_low"] == 1


@pytest.mark.parametrize("failure", ["identity", "expired", "unsupported", "unfrozen"])
def test_admission_failure_precedes_first_item_read(capture_world, monkeypatch, failure):
    w = capture_world
    reader = w.live
    if failure == "identity":
        reader = lambda *a, **kw: {"model": {"name": "different-model"}}
    elif failure == "expired":
        monkeypatch.setattr(hc.time, "time", lambda: 4102444800.)  # 2100, past fixture deadline
    elif failure == "unsupported":
        reader = hc.lifecycle_identity
        # Existing modeled candidate has no real host in this fixture root.
    else:
        (w.root / "outputs/round3/heldout/fixture-heldout/freeze.json").unlink()
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError):
        w.run(identity_reader=reader)
    assert not w.calls


def test_unsupported_comparator_fails_before_item_read(capture_world, monkeypatch):
    w = capture_world
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="lifecycle adapter"):
        hc.capture(w.ref, w.pack, "sealed-v3", "frontier", root=w.root,
            settings=w.settings, client=object(), enable_check=lambda root: None)
    assert not w.calls


def test_failed_and_empty_first_answers_remain_in_denominator(capture_world, monkeypatch):
    w = capture_world
    def paid(client, contract):
        w.calls.append(contract)
        error = {"type": "TimeoutError"} if len(w.calls) == 1 else None
        output = "" if len(w.calls) <= 2 else '{"code":["A"]}'
        return {"output": output, "error": error, "attempts": 1, "sdk_max_retries": 0,
                "prompt_tokens": None if error else 10, "completion_tokens": None if error else 5}
    monkeypatch.setattr(hc.infer, "_capture", paid)
    result = w.run()
    summary = result["summary"]["overall"]
    assert summary["n"] == 100 and summary["invalid_n"] == 2
    assert summary["empty_n"] == summary["request_error_n"] == 1
    assert summary["metrics"]["code_exact"] == .98
    assert result["cost_estimate_usd"] is None


def test_intent_precedes_dispatch_and_uncertain_dispatch_never_replays(capture_world, monkeypatch):
    w = capture_world
    local, public = hc.locations(w.plan_value, w.pack, "sealed-v3", "round3", root=w.root)
    def interrupted(client, contract):
        key = canonical_hash(contract)
        intent = hc.read(local / "intents" / (key + ".json"))
        assert intent["contract"] == contract
        w.calls.append(contract)
        raise KeyboardInterrupt()
    monkeypatch.setattr(hc.infer, "_capture", interrupted)
    with pytest.raises(KeyboardInterrupt):
        w.run()
    forbid_item_reads(monkeypatch)
    with pytest.raises(hc.infer.PendingInferenceError):
        w.run()
    assert len(w.calls) == 1 and not (public / "result.json").exists()
    cell = hc.report(w.ref, root=w.root)["packs"][w.pack]["splits"]["sealed-v3"]["roles"]["round3"]
    assert cell["status"] == "partial" and cell["unresolved_dispatch_n"] == 1
    assert cell["captured_n"] == 0


def test_owner_stop_between_calls_retains_first_answer(capture_world):
    w = capture_world
    checks = []
    def stops(settings, model, pack, role, *, root):
        checks.append(role)
        if len(checks) >= 3:
            raise ValueError("owner stopped")
        return model["identity"]
    with pytest.raises(ValueError, match="owner stopped"):
        w.run(identity_reader=stops)
    assert len(w.calls) == 1
    local, public = hc.locations(w.plan_value, w.pack, "sealed-v3", "round3", root=w.root)
    assert len(list((local / "intents").glob("*.json"))) == 1
    assert len(list((public / "responses").glob("*.json"))) == 1
    # The valid first response is reused, and only the remaining 99 dispatch.
    result = w.run()
    assert len(w.calls) == 100 and result["complete"]


def test_preflight_rejects_overlong_cell_without_dispatch(capture_world, monkeypatch):
    w = capture_world
    monkeypatch.setattr(hc.host, "pacing_preflight", lambda *a, **kw: {"fits_remaining_window": False})
    with pytest.raises(ValueError, match="immutable hosting window"):
        w.run()
    assert not w.calls


def test_private_environment_response_is_kept_local_without_rewrite(capture_world, monkeypatch):
    w = capture_world
    def private(client, contract):
        w.calls.append(contract)
        return {"output": '{"code":["private-tenant"]}', "error": None,
                "attempts": 1, "sdk_max_retries": 0}
    monkeypatch.setattr(hc.infer, "_capture", private)
    with pytest.raises(ValueError, match="Private environment"):
        w.run()
    local, public = hc.locations(w.plan_value, w.pack, "sealed-v3", "round3", root=w.root)
    paths = list((local / "responses").glob("*.json"))
    assert len(paths) == 1 and "private-tenant" in hc.read(paths[0])["response"]["output"]
    assert not list((public / "responses").glob("*.json"))
    with pytest.raises(ValueError, match="Private environment"):
        w.run()
    assert len(w.calls) == 1


@pytest.mark.parametrize("corruption", ["raw", "plan", "row", "extra"])
def test_offline_report_rejects_corrupt_or_unreported_evidence(capture_world, monkeypatch, corruption):
    w = capture_world
    result = w.run()
    _, public = hc.locations(w.plan_value, w.pack, "sealed-v3", "round3", root=w.root)
    if corruption == "raw":
        path = w.root / result["rows"][0]["raw_reference"]["path"]
        path.write_text("{}", encoding="utf-8")
    elif corruption == "plan":
        (public / "capture-plan.json").write_text("{}", encoding="utf-8")
    elif corruption == "row":
        result["rows"][0]["code_exact"] = 0
        (public / "result.json").write_text(json.dumps(result), encoding="utf-8")
    else:
        (public / "responses" / "unreported.json").write_text("{}", encoding="utf-8")
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError):
        hc.report(w.ref, root=w.root)


def test_default_lifecycle_uses_exact_owner_intent_and_identity(capture_world, monkeypatch):
    w = capture_world
    model = deepcopy(w.models["round3"])
    cid = model["lifecycle"]["candidate_id"]
    intent = {"task": "T83", "candidate_id": cid, "name": model["identity"]["deployment"],
              "model": model["identity"]["model"]["name"], "delete_by": model["delete_by"]}
    model["lifecycle"]["intent_reference"] = w.write(f"evidence/round3/hosting/{cid}/intent.json", intent)
    monkeypatch.setattr(hc.host, "ROOT", w.root)
    checked = []
    monkeypatch.setattr(hc.host, "identity", lambda settings, candidate: checked.append(candidate) or model["identity"])
    assert hc.lifecycle_identity(w.settings, model, w.pack, "round3", root=w.root) == model["identity"]
    assert checked == [cid]
    model["delete_by"] = "2099-01-02T00:00:00+00:00"
    with pytest.raises(ValueError, match="original deadline"):
        hc.lifecycle_identity(w.settings, model, w.pack, "round3", root=w.root)
    assert checked == [cid]


def test_price_missing_usage_unknown_and_managed_price_rejected(world, monkeypatch):
    assert hc.usage_cost([{"prompt_tokens": None, "completion_tokens": 0}],
                         {"input_per_million": .07, "output_per_million": .3}) is None
    monkeypatch.setattr(hc, "resource_lock", lambda *a, **kw: nullcontext())
    with pytest.raises(ValueError, match="dedicated hosting"):
        hc.record_spend(world.plan(), world.pack, "sealed-v3", "base-managed", [], root=world.root)


def test_live_plan_change_prevents_next_request(capture_world, monkeypatch):
    w = capture_world
    original = hc.infer._capture
    def changed(client, contract):
        response = original(client, contract)
        w.write("labs/round3/heldout_capture.py", "# changed after first request", text=True)
        return response
    monkeypatch.setattr(hc.infer, "_capture", changed)
    with pytest.raises(ValueError, match="source changed"):
        w.run()
    assert len(w.calls) == 1


def test_candidate_drift_stops_without_reparsing_large_receipts(capture_world, monkeypatch):
    w = capture_world
    original = hc.infer._capture
    def changed(client, contract):
        response = original(client, contract)
        path = w.root / next(iter(w.plan_value["validation_candidate_files"]))
        with path.open("a", encoding="utf-8") as handle:
            handle.write("\n")
        return response
    monkeypatch.setattr(hc.infer, "_capture", changed)
    with pytest.raises(ValueError, match="candidate file changed"):
        w.run()
    assert len(w.calls) == 1


def test_complete_admission_is_not_repeated_per_request(capture_world, monkeypatch):
    w = capture_world
    checks = []
    original = ho.validate_plan_reference
    def counted(*args, **kwargs):
        checks.append(True)
        return original(*args, **kwargs)
    monkeypatch.setattr(ho, "validate_plan_reference", counted)
    w.run()
    assert len(w.calls) == 100 and len(checks) == 3


def test_recomputed_cost_must_match_raw_telemetry(capture_world):
    w = capture_world
    result = w.run()
    result["cost_estimate_usd"] = 999.
    result["result_sha256"] = canonical_hash({k: v for k, v in result.items() if k != "result_sha256"})
    with pytest.raises(ValueError, match="dated rate snapshot"):
        hc.verify_saved(w.ref, result, root=w.root)
