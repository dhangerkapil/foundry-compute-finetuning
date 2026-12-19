"""Offline safety checks for first-attempt inference and resume semantics."""
from argparse import Namespace
from copy import deepcopy
import json
import hashlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from fsi_ft.config import Settings
from fsi_ft.evaluate import canonical_hash
from labs.lab01.evaluate import CostBudget
from labs.round2 import infer


def settings():
    return Settings(project_endpoint="https://offline-project.invalid/api/projects/test-project",
        openai_endpoint="https://offline-foundry.invalid", subscription_id="offline-subscription-id",
        tenant_id="offline-tenant-id", resource_group="offline-resource-group",
        account_name="offline-foundry-account", project_name="offline-project-name", location="offline-region")


def identity():
    return {"deployment": "fsi-round2-mock-ab01", "model": {"name": "gpt-oss-20b-11.ft-mock", "format": "OpenAI-OSS"},
            "created_at": "2026-12-11T12:00:00Z", "sku": {"name": "GlobalStandard", "capacity": 100},
            "account_sha256": "a" * 64, "endpoint_sha256": "b" * 64, "tenant_sha256": "c" * 64}


def records():
    schema = {"type": "object", "properties": {"code": {"enum": ["A", "B", "UNKNOWN"]}},
              "required": ["code"], "additionalProperties": False}
    return [{"id": "val-" + str(i), "pack": "a-code", "split": "val", "variant": "round2",
             "subtask": "mock", "difficulty": "easy", "messages": [
                {"role": "system", "content": "Return JSON code A or B"},
                {"role": "user", "content": "Validation example " + str(i)}],
             "input": "Validation example " + str(i), "gold": {"code": "A"},
             "schema": schema, "source_sha256": "d" * 64} for i in range(200)]


def response(output, i=0):
    return SimpleNamespace(choices=[SimpleNamespace(index=0, finish_reason="stop",
        message=SimpleNamespace(content=output, reasoning_content="Reasoning is not the answer"))],
        usage=SimpleNamespace(prompt_tokens=20, completion_tokens=10, total_tokens=30),
        _request_id="request-" + str(i), id="response-" + str(i), model="gpt-oss-20b-11.ft-mock")


def client_with(outputs):
    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=Mock())))
    client.chat.completions.create.side_effect = [response(out, i) if not isinstance(out, BaseException) else out
                                                 for i, out in enumerate(outputs)]
    return client


def args(**changes):
    value = dict(pack="a-code", deployment=identity()["deployment"], key="mock-run", reasoning_effort="medium",
                 max_completion_tokens=8192, samples=1, limit=1, max_cost_usd=1., concurrency=1, expected_model=None)
    value.update(changes)
    return Namespace(**value)


@pytest.fixture
def sandbox(tmp_path):
    path = tmp_path / "evidence/lab00/prices.json"
    path.parent.mkdir(parents=True)
    path.write_text(infer.PRICE_FILE.read_text(encoding="utf-8"), encoding="utf-8")
    recipe = tmp_path / "evidence/round2/recipe.json"
    recipe.parent.mkdir(parents=True)
    recipe.write_text('{"task":"T78"}', encoding="utf-8")
    (recipe.parent / "allowance.json").write_text(json.dumps({"task": "T78", "inference_usd": 40.,
        "recipe_sha256": hashlib.sha256(recipe.read_bytes()).hexdigest()}), encoding="utf-8")
    with patch.object(infer, "enabled"):
        yield tmp_path


def run(root, client, **changes):
    return infer.run_validation(args(**changes), settings=settings(), client=client,
                                records=records(), provenance=identity(), root=root)


def test_empty_final_is_retained_and_never_retried(sandbox):
    client = client_with([None])
    result = run(sandbox, client)
    assert client.chat.completions.create.call_count == 1
    assert result["rows"][0]["output"] == ""
    assert result["summary"]["empty_n"] == result["summary"]["invalid_n"] == 1
    assert result["rows"][0]["samples"][0]["response_diagnostics"]["message"]["reasoning_content"]
    assert result["selection_eligible"] is False


def test_saved_empty_replays_without_network_or_cost_duplication(sandbox):
    client = client_with([""])
    first = run(sandbox, client)
    before = {p.name: p.read_bytes() for p in sandbox.rglob("responses/*.json")}
    second = run(sandbox, client)
    assert first == second
    assert client.chat.completions.create.call_count == 1
    assert first["budget"]["attempts"] == 1
    assert {p.name: p.read_bytes() for p in sandbox.rglob("responses/*.json")} == before


def test_two_samples_are_distinct_and_first_answer_keeps_score(sandbox):
    client = client_with(["", '{"code":"A"}'])
    result = run(sandbox, client, samples=2)
    assert client.chat.completions.create.call_count == 2
    row = result["rows"][0]
    assert row["correct"] is False and row["empty"] is True and row["agreement_score"] == 0
    assert len({s["sample_id"] for s in row["samples"]}) == 2
    sent = client.chat.completions.create.call_args_list
    assert sent[0].kwargs == sent[1].kwargs
    assert sent[0].kwargs["temperature"] == 1.0
    assert "seed" not in sent[0].kwargs
    assert all(m["role"] != "assistant" for m in sent[0].kwargs["messages"])


def test_request_failure_is_saved_with_unknown_usage_and_not_retried(sandbox):
    client = client_with([RuntimeError("private endpoint must not appear")])
    result = run(sandbox, client)
    sample = result["rows"][0]["samples"][0]
    assert client.chat.completions.create.call_count == 1
    assert sample["error"] == {"type": "RuntimeError", "status_code": None}
    assert sample["prompt_tokens"] is None
    assert result["budget"]["saved_error_reservations"] == 1
    assert result["summary"]["request_error_n"] == result["summary"]["sample_error_n"] == 1
    assert result["summary"]["empty_n"] == result["summary"]["sample_empty_n"] == 0
    assert result["summary"]["invalid_n"] == 1
    assert "private endpoint" not in json.dumps(result)
    run(sandbox, client)
    assert client.chat.completions.create.call_count == 1


def test_pending_interrupted_dispatch_refuses_network_on_resume(sandbox):
    client = client_with([KeyboardInterrupt()])
    with pytest.raises(KeyboardInterrupt):
        run(sandbox, client)
    assert client.chat.completions.create.call_count == 1
    with pytest.raises(infer.PendingInferenceError):
        run(sandbox, client)
    assert client.chat.completions.create.call_count == 1


def test_changed_request_contract_refuses_run_key_reuse(sandbox):
    client = client_with(['{"code":"A"}'])
    run(sandbox, client)
    with pytest.raises(ValueError, match="different immutable contract"):
        run(sandbox, client, reasoning_effort="high")
    assert client.chat.completions.create.call_count == 1


def test_changed_cached_response_is_rejected(sandbox):
    client = client_with(['{"code":"A"}'])
    run(sandbox, client)
    path = next(sandbox.rglob("responses/*.json"))
    value = json.loads(path.read_text(encoding="utf-8"))
    value["response"]["output"] = '{"code":"B"}'
    path.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(ValueError, match="immutable request contract"):
        run(sandbox, client)
    assert client.chat.completions.create.call_count == 1


def test_unjournaled_budget_reservation_is_also_pending(sandbox):
    directory = sandbox / "outputs/round2/a-code/validation/mock-run"
    contract = infer.request_contract(records()[0], identity(),
        {"reasoning_effort": "medium", "max_completion_tokens": 8192, "temperature": 1.0}, 0)
    _, price = infer.price_for(identity(), sandbox / "evidence/lab00/prices.json")
    with CostBudget(directory, price, 1.) as budget:
        budget.reserve(contract)
    client = client_with([])
    with pytest.raises(infer.PendingInferenceError):
        run(sandbox, client)
    assert client.chat.completions.create.call_count == 0


def test_full_split_is_required_even_for_smoke(sandbox):
    with pytest.raises(ValueError, match="200 unique"):
        infer.run_validation(args(), settings=settings(), client=client_with([]),
            records=records()[:1], provenance=identity(), root=sandbox)


def test_live_identity_requires_matching_account_creation_model_and_sku():
    cfg = settings()
    arm = {"name": "fsi-round2-mock-ab01", "id": infer.account_path(cfg) + "/deployments/fsi-round2-mock-ab01",
           "properties": {"provisioningState": "Succeeded", "model": identity()["model"]},
           "systemData": {"createdAt": identity()["created_at"]}, "sku": identity()["sku"]}
    with patch.object(infer, "get_deployment", return_value=arm):
        good = infer.deployment_identity(cfg, arm["name"], expected_model=identity()["model"]["name"])
    assert good["model"] == identity()["model"]
    assert cfg.subscription_id not in json.dumps(good)
    for bad in ({**arm, "id": "/another/account"}, {**arm, "systemData": {}},
                {**arm, "sku": {"name": "ManagedCompute"}}):
        with patch.object(infer, "get_deployment", return_value=bad), pytest.raises(ValueError):
            infer.deployment_identity(cfg, arm["name"])
    with patch.object(infer, "get_deployment", return_value=arm), pytest.raises(ValueError, match="expected trained artifact"):
        infer.deployment_identity(cfg, arm["name"], expected_model="another-artifact")


def test_unknown_model_rejected_before_price_use():
    value = deepcopy(identity())
    value["model"]["name"] = "unknown-model"
    with pytest.raises(ValueError, match="price card"):
        infer.price_for(value)


def test_reasoning_none_and_unsafe_key_are_refused():
    for value in (args(reasoning_effort="none"), args(key="../other"), args(samples=3)):
        with pytest.raises(ValueError):
            infer._check_arguments(value)


def test_pacing_uses_request_and_token_limits_without_real_sleep(tmp_path):
    clock = [100.]
    sleeps = []
    def sleep(seconds):
        sleeps.append(seconds)
        clock[0] += seconds
    limits = [{"key": "request", "count": 2, "renewalPeriod": 60},
              {"key": "token", "count": 100000, "renewalPeriod": 60}]
    request = infer.request_contract(records()[0], identity(), {"max_completion_tokens": 8192}, 0)
    with patch.object(infer, "enabled"):
        pacer = infer.QuotaPacer(limits, tmp_path / "pace.json", clock=lambda: clock[0], sleep=sleep)
        first = pacer.acquire(request)
        assert first["spacing_seconds"] == 30 and sleeps == []
        pacer.acquire(request)
        assert sleeps == [30.]
        # A fresh process shares the persisted next slot for this deployment.
        second = infer.QuotaPacer(limits, tmp_path / "pace.json", clock=lambda: clock[0], sleep=sleep)
        second.acquire(request)
        assert sleeps == [30., 30.]


def test_token_quota_can_be_stricter_than_request_quota(tmp_path):
    request = infer.request_contract(records()[0], identity(), {"max_completion_tokens": 8192}, 0)
    pacer = infer.QuotaPacer([{"key": "request", "count": 100, "renewalPeriod": 60},
                             {"key": "token", "count": 10000, "renewalPeriod": 60}], tmp_path / "pace.json")
    result = pacer.acquire(request)
    assert result["spacing_seconds"] > 50
    assert result["estimated_tokens"] > 8192 + 1024


def test_pacer_clock_crossing_deadline_never_passes_negative_sleep(tmp_path):
    path = tmp_path / "pace.json"
    path.write_text(json.dumps({"next_dispatch_at": 100.}), encoding="utf-8")
    times = iter([99., 99.999, 100.001, 100.001])
    sleeps = []
    def sleep(seconds):
        assert seconds > 0
        sleeps.append(seconds)
    request = infer.request_contract(records()[0], identity(), {"max_completion_tokens": 8192}, 0)
    limits = [{"key": "request", "count": 100, "renewalPeriod": 60},
              {"key": "token", "count": 100000, "renewalPeriod": 60}]
    with patch.object(infer, "enabled"):
        infer.QuotaPacer(limits, path, clock=lambda: next(times), sleep=sleep).acquire(request)
    assert len(sleeps) == 1 and sleeps[0] == pytest.approx(.001)


def test_pacing_failure_makes_no_reservation_intent_or_network_request(sandbox):
    directory = sandbox / "outputs/round2/a-code/validation/mock-run"
    _, price = infer.price_for(identity(), sandbox / "evidence/lab00/prices.json")
    client = client_with([])
    pacer = SimpleNamespace(acquire=Mock(side_effect=ValueError("pacing failed before dispatch")))
    with CostBudget(directory, price, 1.) as budget:
        with pytest.raises(ValueError, match="pacing failed"):
            infer.sample_once(records()[0], 0, identity(), {"max_completion_tokens": 8192},
                              directory, client, budget, pacer=pacer)
        assert budget.state["attempts"] == []
    assert not list(directory.glob("pending/*.json"))
    assert not list(directory.glob("responses/*.json"))
    client.chat.completions.create.assert_not_called()


@pytest.mark.parametrize("pending", [False, True])
def test_reconciled_not_sent_can_resume_only_without_pending_intent(sandbox, pending):
    directory = sandbox / "outputs/round2/a-code/validation/mock-run"
    contract = infer.request_contract(records()[0], identity(),
        {"reasoning_effort": "medium", "max_completion_tokens": 8192, "temperature": 1.0}, 0)
    _, price = infer.price_for(identity(), sandbox / "evidence/lab00/prices.json")
    with CostBudget(directory, price, 1.) as budget:
        budget.reserve(contract)
        # Fixture represents an external, evidenced pre-dispatch reconciliation.
        # The inference runner itself never marks historical attempts not_sent.
        budget.state["attempts"][0].update(status="not_sent", charged_usd=0.)
        infer.save(budget.path, budget.state)
    digest = canonical_hash(contract)
    if pending:
        infer.write_once(directory / "pending" / (digest + ".json"), {"status": "dispatch_may_have_been_sent"})
    client = client_with(['{"code":"A"}'])
    if pending:
        with pytest.raises(infer.PendingInferenceError):
            run(sandbox, client)
        client.chat.completions.create.assert_not_called()
    else:
        result = run(sandbox, client)
        assert result["rows"][0]["correct"] is True
        assert result["budget"]["attempts"] == 2
        assert client.chat.completions.create.call_count == 1
        attempts = infer.read(directory / "budget.json")["attempts"]
        assert attempts[0]["status"] == "not_sent" and attempts[0]["charged_usd"] == 0.
        assert attempts[1]["status"] == "response_saved"


def test_cumulative_allowance_and_completion_release(sandbox):
    infer.reserve_allowance(sandbox, "a/key", "a", 30.)
    with pytest.raises(ValueError, match="Cumulative"):
        infer.reserve_allowance(sandbox, "b/key", "b", 20.)
    infer.reserve_allowance(sandbox, "a/key", "a", 30., settled=2.)
    infer.reserve_allowance(sandbox, "b/key", "b", 20.)
    state = infer.read(sandbox / "outputs/round2/validation-allowance.json")
    assert sum(v["reserved_or_charged_usd"] for v in state["runs"].values()) == 22.


def test_changed_recipe_refuses_allowance_before_dispatch(sandbox):
    recipe = sandbox / "evidence/round2/recipe.json"
    recipe.write_text('{"task":"changed"}', encoding="utf-8")
    client = client_with([])
    with pytest.raises(ValueError, match="allowance"):
        run(sandbox, client)
    assert client.chat.completions.create.call_count == 0


def test_live_requires_exact_expected_model_before_arm_lookup(sandbox):
    with patch.object(infer, "deployment_identity") as lookup, pytest.raises(ValueError, match="expected-model"):
        infer.run_validation(args(), settings=settings(), client=client_with([]), records=records(), root=sandbox)
    lookup.assert_not_called()
