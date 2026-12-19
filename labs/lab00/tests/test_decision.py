"""Offline contracts for the separate Microsoft-Decision comparator endpoint."""

import json
from types import SimpleNamespace

import httpx
import pytest

from fsi_ft.evaluate import run_evaluation
from labs.lab00.decision_client import DecisionChat


def settings():
    return SimpleNamespace(project_endpoint="https://example.services.ai.azure.com/api/projects/workshop",
                           tenant_id="test-tenant")


def messages():
    return [{"role": "system", "content": "Choose exactly one frozen banking intent."},
            {"role": "user", "content": "My card was declined."}]


def response(usage=None, choice="card_declined"):
    value = {"model": "microsoft-decision-1.1", "choices": {"intent": {
        "choice": choice, "probabilities": {"card_declined": .8, "cash_withdrawal": .2}}}}
    if usage is not None:
        value["usage"] = usage
    return value


def test_exact_request_shape_77_labels_raw_receipt_and_measured_usage(tmp_path):
    labels = ["card_declined", *[f"label_{i:02d}" for i in range(76)]]
    captured = []
    def handler(request):
        captured.append(request)
        return httpx.Response(200, json=response({"input_tokens": 120, "output_tokens": 0, "total_tokens": 120}),
                              headers={"apim-request-id": "request-1"})
    path = tmp_path / "raw.jsonl"
    with DecisionChat(settings(), labels, raw_output_path=path, token_provider=lambda: "test-token",
                      transport=httpx.MockTransport(handler)) as client:
        result = client(settings(), "fsi-lab0-decision-test", messages())
    request = captured[0]
    assert str(request.url) == "https://example.services.ai.azure.com/providers/microsoft/v1/systemone"
    assert request.headers["Authorization"] == "Bearer test-token"
    body = json.loads(request.content)
    assert set(body) == {"model", "state", "questions"}
    assert body["state"] == messages()[1]["content"]
    assert body["questions"]["intent"]["instructions"] == messages()[0]["content"]
    assert list(body["questions"]["intent"]["criteria"]) == labels
    assert body["questions"]["intent"]["criteria"]["card_declined"] == "card declined"
    assert result["prompt_tokens"] == 120 and result["completion_tokens"] == 0
    assert result["request_id"] == "request-1"
    receipt = json.loads(path.read_text())
    assert receipt["response"] == result["raw_response"]
    assert "test-token" not in path.read_text()


def test_missing_usage_stays_unknown_in_harness_and_full_response_is_retained(tmp_path):
    path = tmp_path / "raw.jsonl"
    with DecisionChat(settings(), ["card_declined", "cash_withdrawal"], raw_output_path=path,
                      token_provider=lambda: "test-token",
                      transport=httpx.MockTransport(lambda req: httpx.Response(200, json=response()))) as client:
        run = run_evaluation(settings(), "fsi-lab0-decision-test",
                             [{"id": "1", "input": messages()[1]["content"], "gold": "card_declined"}],
                             messages()[0]["content"], model_id="Microsoft-Decision-1.1", model_version="1",
                             labels=["card_declined", "cash_withdrawal"], chat_fn=client,
                             dataset_type="benchmark")
    assert run["metrics"]["accuracy"] == 1
    assert run["rows"][0]["prompt_tokens"] is None
    assert run["rows"][0]["completion_tokens"] is None
    assert run["telemetry"]["token_observations"] == 0
    assert run["telemetry"]["cost"]["status"] == "unavailable"
    assert json.loads(path.read_text())["response"]["choices"]["intent"]["probabilities"]


@pytest.mark.parametrize("usage", [{"input_tokens": 10}, {"total_tokens": 12}])
def test_partial_usage_does_not_invent_completion_tokens(tmp_path, usage):
    with DecisionChat(settings(), ["card_declined"], raw_output_path=tmp_path / "raw.jsonl",
                      token_provider=lambda: "t", transport=httpx.MockTransport(
                          lambda req: httpx.Response(200, json=response(usage)))) as client:
        result = client(settings(), "deployment", messages())
    assert result["completion_tokens"] is None


def test_bounded_retry_retains_error_and_success(tmp_path):
    calls, sleeps = [], []
    def handler(request):
        calls.append(request)
        return (httpx.Response(429, json={"error": "quota"}, headers={"retry-after": "120"})
                if len(calls) == 1 else httpx.Response(200, json=response()))
    path = tmp_path / "raw.jsonl"
    with DecisionChat(settings(), ["card_declined"], raw_output_path=path, token_provider=lambda: "t",
                      transport=httpx.MockTransport(handler), sleep=sleeps.append) as client:
        assert client(settings(), "deployment", messages(), max_retries=1)["output"] == "card_declined"
    assert sleeps == [60]
    assert [json.loads(x)["status_code"] for x in path.read_text().splitlines()] == [429, 200]


def test_bad_success_shape_is_retained_and_not_scored_as_empty_label(tmp_path):
    path = tmp_path / "raw.jsonl"
    with DecisionChat(settings(), ["card_declined"], raw_output_path=path, token_provider=lambda: "t",
                      transport=httpx.MockTransport(lambda req: httpx.Response(200, json={"choices": {}}))) as client:
        with pytest.raises(ValueError, match="omitted answers.intent.choice"):
            client(settings(), "deployment", messages())
    assert json.loads(path.read_text())["response"] == {"choices": {}}


def test_live_answers_shape_and_one_output_token_are_retained(tmp_path):
    payload = {"answers": {"intent": {"choice": "card_declined", "probabilities": {
        "card_declined": .8, "cash_withdrawal": .2}}},
        "usage": {"input_tokens": 1538, "output_tokens": 1}}
    path = tmp_path / "raw.jsonl"
    with DecisionChat(settings(), ["card_declined", "cash_withdrawal"], raw_output_path=path,
                      token_provider=lambda: "t", transport=httpx.MockTransport(
                          lambda req: httpx.Response(200, json=payload))) as client:
        value = client(settings(), "deployment", messages())
    assert value["output"] == "card_declined"
    assert value["total_tokens"] == 1539
    assert value["completion_tokens"] == 1
    assert json.loads(path.read_text())["response"] == payload


@pytest.mark.parametrize("usage", [{"input_tokens": -1}, {"output_tokens": True},
                                    {"input_tokens": 3, "prompt_tokens": 4},
                                    {"input_tokens": 2, "output_tokens": 3, "total_tokens": 9}])
def test_bad_token_counts_raise_after_retaining_raw_response(tmp_path, usage):
    path = tmp_path / "raw.jsonl"
    with DecisionChat(settings(), ["card_declined"], raw_output_path=path, token_provider=lambda: "t",
                      transport=httpx.MockTransport(lambda req: httpx.Response(200, json=response(usage)))) as client:
        with pytest.raises(ValueError, match="usage|token total"):
            client(settings(), "deployment", messages())
    assert json.loads(path.read_text())["response"]["usage"] == usage


def test_reject_chat_options_before_request(tmp_path):
    def handler(request):
        raise AssertionError("No request should be sent")
    with DecisionChat(settings(), ["card_declined"], raw_output_path=tmp_path / "raw.jsonl",
                      token_provider=lambda: "t", transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ValueError, match="chat inference options"):
            client(settings(), "deployment", messages(), temperature=0)
