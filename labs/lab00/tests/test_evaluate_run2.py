"""Run 2 must score final answers and retain failures without selective retries."""

from copy import deepcopy
import json
from types import SimpleNamespace

import httpx
from openai import APITimeoutError, InternalServerError, RateLimitError
import pytest

from fsi_ft.evaluate import canonical_hash, run_evaluation
from fsi_ft.evidence import _validate_pair, _validate_run
from labs.lab00 import evaluate_run2
from labs.lab00.evaluate_run2 import (CapturedChat, TRANSPORT_POLICY, final_output,
                                    output_for_attempt, transport_summary)


LABELS = ["cash_withdrawal", "card_payment"]
OPTIONS = {"max_completion_tokens": 2048}
MODEL = {"deployment": "fsi-test-tuned", "model_id": "test-tuned", "model_version": "1"}
MESSAGES = [{"role": "system", "content": "Return the label."},
            {"role": "user", "content": "I withdrew cash."}]


def policy(output_format="json_label", *, max_attempts=1):
    return {"output_format": output_format, "labels": LABELS, "options": deepcopy(OPTIONS),
            "max_attempts": max_attempts}


def settings():
    return SimpleNamespace(openai_endpoint="https://example.test", tenant_id="test-tenant")


def response(content, *, reasoning="The correct label is cash_withdrawal.", finish="stop"):
    return {"id": "completion-1", "choices": [{"index": 0, "finish_reason": finish,
            "message": {"role": "assistant", "content": content,
                        "reasoning_content": reasoning, "refusal": None}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 40, "total_tokens": 50,
                      "completion_tokens_details": {"reasoning_tokens": 35}}}


class Client:
    def __init__(self, raw):
        self.raw = deepcopy(raw)
        self.calls = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls.append(deepcopy(kwargs))
        return SimpleNamespace(_request_id="request-1",
                               model_dump=lambda **_: deepcopy(self.raw))


class SequenceClient:
    """Return an authored sequence; running past it fails instead of fabricating responses."""

    def __init__(self, outcomes):
        self.outcomes = iter(outcomes)
        self.calls = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls.append(deepcopy(kwargs))
        outcome = next(self.outcomes)
        if isinstance(outcome, BaseException):
            raise outcome
        raw = deepcopy(outcome)
        return SimpleNamespace(_request_id=f"request-{len(self.calls)}",
                               model_dump=lambda **_: deepcopy(raw))


@pytest.mark.parametrize("output_format", ["label", "json_label"])
def test_missing_final_answer_is_wrong_even_when_reasoning_contains_gold(tmp_path, output_format):
    cfg = settings()
    client = Client(response(None))
    fixed = policy(output_format)
    call = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    run = run_evaluation(cfg, MODEL["deployment"],
                         [{"id": "1", "input": MESSAGES[1]["content"], "gold": LABELS[0]}],
                         MESSAGES[0]["content"], model_id=MODEL["model_id"],
                         model_version=MODEL["model_version"], labels=LABELS,
                         chat_options=fixed["options"], chat_fn=call)
    captures = call.annotate(run)
    _validate_run(run)
    assert run["metrics"]["n"] == 1
    assert run["metrics"]["accuracy"] == 0
    assert run["metrics"]["invalid_label_rate"] == 1
    assert run["rows"][0]["prediction"] == ""
    assert run["rows"][0]["raw_output"] is None
    assert captures[0]["record_id"] == "1"
    assert len(captures[0]["attempts"]) == 1
    assert captures[0]["attempts"][0]["raw_response"] == client.raw
    assert "reasoning_content" not in run["rows"][0]


@pytest.mark.parametrize("content", [
    '{"label":"cash_withdrawal","label":"card_payment"}',
    '{"label":"cash_withdrawal","label":"cash_withdrawal"}',
    '{"label":"cash_withdrawal","explanation":"matches"}',
    '{"label": ["cash_withdrawal"]}',
    '{"label": 1}',
    '{"label": null}',
    '{"label": "unsupported_label"}',
    '{"label": " cash_withdrawal "}',
    '[{"label":"cash_withdrawal"}]',
    '"cash_withdrawal"',
    'cash_withdrawal',
    '```json\n{"label":"cash_withdrawal"}\n```',
    '{"label":"cash_withdrawal"} trailing text',
    '{}',
    '',
    None,
])
def test_json_transport_does_not_rescue_invalid_final_answers(content):
    assert final_output(response(content), policy()) == ""


@pytest.mark.parametrize("content", [
    '{"label":"cash_withdrawal"}',
    ' \n {"label": "cash_withdrawal"} \t',
])
def test_json_transport_accepts_only_the_exact_frozen_label(content):
    assert final_output(response(content), policy()) == LABELS[0]


def test_label_transport_does_not_extract_a_label_from_explanation():
    content = "The answer is cash_withdrawal."
    assert final_output(response(content), policy("label")) == content


@pytest.mark.parametrize("malformed", [
    {"choices": []},
    {"choices": [{"message": {"content": []}}]},
])
def test_malformed_response_is_saved_before_parsing_and_not_requeried(tmp_path, malformed):
    cfg = settings()
    client = Client(malformed)
    call = CapturedChat(cfg, client, policy(), MODEL, tmp_path)
    for _ in range(2):
        with pytest.raises(ValueError):
            call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert len(client.calls) == 1
    saved = list(tmp_path.glob("*.json"))
    assert len(saved) == 1
    assert json.loads(saved[0].read_text(encoding="utf-8"))["raw_response"] == malformed


def test_invalid_json_response_preserves_full_capture_and_replays_without_network(tmp_path):
    cfg = settings()
    raw = response('{"label":"cash_withdrawal","label":"card_payment"}', finish="length")
    raw["choices"][0]["message"]["refusal"] = "refusal diagnostic"
    client = Client(raw)
    first = CapturedChat(cfg, client, policy(), MODEL, tmp_path)
    result = first(cfg, MODEL["deployment"], MESSAGES, timeout=120, max_retries=2, **OPTIONS)
    second = CapturedChat(cfg, client, policy(), MODEL, tmp_path)
    assert second(cfg, MODEL["deployment"], MESSAGES, **OPTIONS) == result
    assert result["output"] == ""
    assert result["completion_tokens"] == 40
    assert len(client.calls) == 1
    envelope = json.loads(next(tmp_path.glob("*.json")).read_text(encoding="utf-8"))
    assert envelope["raw_response"] == raw
    assert envelope["contract"]["options"] == OPTIONS
    assert envelope["request_id"] == "request-1"


@pytest.mark.parametrize("deployment, options", [
    ("other-deployment", OPTIONS),
    (MODEL["deployment"], {}),
    (MODEL["deployment"], {**OPTIONS, "max_completion_tokens": 4096}),
    (MODEL["deployment"], {**OPTIONS, "temperature": 0}),
])
def test_request_contract_mismatch_is_rejected_before_network(tmp_path, deployment, options):
    cfg = settings()
    client = Client(response('{"label":"cash_withdrawal"}'))
    call = CapturedChat(cfg, client, policy(), MODEL, tmp_path)
    with pytest.raises(ValueError, match="frozen run 2 policy"):
        call(cfg, deployment, MESSAGES, **options)
    assert client.calls == []
    assert list(tmp_path.glob("*.json")) == []


def test_existing_cache_contract_mismatch_is_not_reused_or_overwritten(tmp_path):
    cfg = settings()
    client = Client(response('{"label":"cash_withdrawal"}'))
    call = CapturedChat(cfg, client, policy(), MODEL, tmp_path)
    call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    path = next(tmp_path.glob("*.json"))
    envelope = json.loads(path.read_text(encoding="utf-8"))
    envelope["contract"]["options"]["max_completion_tokens"] = 1
    path.write_text(json.dumps(envelope), encoding="utf-8")
    tampered = path.read_bytes()
    with pytest.raises(ValueError, match="Cache contract differs"):
        call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert len(client.calls) == 1
    assert path.read_bytes() == tampered


def test_changing_policy_uses_a_new_cache_entry(tmp_path):
    cfg = settings()
    client = Client(response('{"label":"cash_withdrawal"}'))
    original = policy()
    call = CapturedChat(cfg, client, original, MODEL, tmp_path)
    call(cfg, MODEL["deployment"], MESSAGES, **original["options"])
    changed = policy()
    changed["options"]["max_completion_tokens"] = 4096
    next_call = CapturedChat(cfg, client, changed, MODEL, tmp_path)
    next_call(cfg, MODEL["deployment"], MESSAGES, **changed["options"])
    assert len(client.calls) == 2
    assert len(list(tmp_path.glob("*.json"))) == 2


@pytest.mark.parametrize("invalid", [None, "", "The answer is cash_withdrawal.", "unknown_label"])
def test_retry_accepts_first_valid_wrong_label_without_looking_at_gold(tmp_path, invalid):
    cfg = settings()
    client = SequenceClient([response(invalid), response(LABELS[1]), response(LABELS[0])])
    fixed = policy("label", max_attempts=5)
    call = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    run = run_evaluation(cfg, MODEL["deployment"],
                         [{"id": "1", "input": MESSAGES[1]["content"], "gold": LABELS[0]}],
                         MESSAGES[0]["content"], model_id=MODEL["model_id"],
                         model_version=MODEL["model_version"], labels=LABELS,
                         chat_options=fixed["options"], chat_fn=call)
    captures = call.annotate(run)
    _validate_run(run)
    assert run["rows"][0]["prediction"] == LABELS[1]
    assert run["rows"][0]["raw_output"] == LABELS[1]
    assert run["metrics"]["accuracy"] == 0
    assert run["metrics"]["invalid_label_rate"] == 0
    assert len(client.calls) == 2
    assert client.calls[0] == client.calls[1] == {
        "model": MODEL["deployment"], "messages": MESSAGES, **OPTIONS}
    attempts = captures[0]["attempts"]
    assert [item["attempt"] for item in attempts] == [1, 2]
    assert [item["raw_response"]["choices"][0]["message"]["content"]
            for item in attempts] == [invalid, LABELS[1]]
    assert all("gold" not in item["contract"] for item in attempts)


def test_first_valid_answer_is_not_duplicated_or_retried_on_resume(tmp_path):
    cfg = settings()
    client = SequenceClient([response(LABELS[1])])
    fixed = policy("label", max_attempts=5)
    first = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    result = first(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    second = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    assert second(cfg, MODEL["deployment"], MESSAGES, **OPTIONS) == result
    assert result["output"] == LABELS[1]
    assert len(client.calls) == 1
    assert len(list(tmp_path.glob("*.json"))) == 1


def test_retry_exhaustion_keeps_the_failure_and_all_five_attempts(tmp_path):
    cfg = settings()
    raw = [response(None), response("explanation"), response(""),
           response(None), response("unsupported_label")]
    client = SequenceClient(raw)
    fixed = policy("label", max_attempts=5)
    first = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    result = first(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    second = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    assert second(cfg, MODEL["deployment"], MESSAGES, **OPTIONS) == result
    assert result["output"] == "unsupported_label"
    assert result["output"] not in LABELS
    assert len(client.calls) == 5
    assert len(list(tmp_path.glob("*.json"))) == 5
    attempts = next(iter(second.responses.values()))
    assert [item["raw_response"] for item in attempts] == raw
    assert [item["attempt"] for item in attempts] == [1, 2, 3, 4, 5]


def test_retry_usage_and_latency_include_every_completed_attempt(tmp_path, monkeypatch):
    cfg = settings()
    invalid, valid = response(None), response(LABELS[0])
    valid["usage"] = {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18}
    clock = iter([100.0, 100.25, 101.0, 101.75])
    monkeypatch.setattr(evaluate_run2, "time", SimpleNamespace(perf_counter=lambda: next(clock), sleep=lambda _: None))
    client = SequenceClient([invalid, valid])
    call = CapturedChat(cfg, client, policy("label", max_attempts=5), MODEL, tmp_path)
    result = call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert result["prompt_tokens"] == 21
    assert result["completion_tokens"] == 47
    assert result["total_tokens"] == 68
    assert result["latency_seconds"] == pytest.approx(1.0)
    assert result["request_id"] == "request-2"


def test_missing_usage_in_any_retry_does_not_become_zero(tmp_path):
    cfg = settings()
    invalid, valid = response(None), response(LABELS[0])
    invalid["usage"].pop("completion_tokens")
    invalid["usage"].pop("total_tokens")
    client = SequenceClient([invalid, valid])
    call = CapturedChat(cfg, client, policy("label", max_attempts=5), MODEL, tmp_path)
    result = call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert result["prompt_tokens"] == 20
    assert result["completion_tokens"] is None
    assert result["total_tokens"] is None


def test_resume_replays_saved_invalid_attempt_and_only_sends_remaining_attempt(tmp_path, monkeypatch):
    cfg = settings()
    fixed = policy("label", max_attempts=5)
    interrupted = SequenceClient([response(None)])
    first = CapturedChat(cfg, interrupted, fixed, MODEL, tmp_path)
    capture = first.capture

    def interrupt_before_next_attempt(contract, key, attempt, *args):
        if attempt == 2:
            raise RuntimeError("stopped before sending next attempt")
        return capture(contract, key, attempt, *args)

    monkeypatch.setattr(first, "capture", interrupt_before_next_attempt)
    with pytest.raises(RuntimeError, match="stopped before sending"):
        first(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    paths = list(tmp_path.glob("*.json"))
    assert len(paths) == 1
    original_bytes = paths[0].read_bytes()
    resumed = SequenceClient([response(LABELS[1])])
    second = CapturedChat(cfg, resumed, fixed, MODEL, tmp_path)
    result = second(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert result["output"] == LABELS[1]
    assert result["prompt_tokens"] == 20
    assert result["completion_tokens"] == 80
    assert len(resumed.calls) == 1
    assert paths[0].read_bytes() == original_bytes
    assert len(list(tmp_path.glob("*.json"))) == 2
    attempts = next(iter(second.responses.values()))
    assert [item["attempt"] for item in attempts] == [1, 2]
    assert second(cfg, MODEL["deployment"], MESSAGES, **OPTIONS) == result
    assert len(resumed.calls) == 1


@pytest.mark.parametrize("maximum", [0, -1, 6, True, 2.5, "5", None])
def test_retry_bound_is_checked_before_any_request(tmp_path, maximum):
    cfg = settings()
    client = SequenceClient([])
    call = CapturedChat(cfg, client, policy("label", max_attempts=maximum), MODEL, tmp_path)
    with pytest.raises(ValueError, match="bounded at 1 to 5"):
        call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert client.calls == []
    assert list(tmp_path.glob("*.json")) == []


def test_retry_policy_changes_cache_identity_even_when_inference_options_match(tmp_path):
    cfg = settings()
    client = SequenceClient([response(LABELS[0]), response(LABELS[0])])
    once = CapturedChat(cfg, client, policy("label", max_attempts=1), MODEL, tmp_path)
    bounded = CapturedChat(cfg, client, policy("label", max_attempts=5), MODEL, tmp_path)
    assert once.contract(MESSAGES)["options"] == bounded.contract(MESSAGES)["options"]
    assert once.contract(MESSAGES)["policy_sha256"] != bounded.contract(MESSAGES)["policy_sha256"]
    once(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    bounded(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert len(client.calls) == 2
    assert len(list(tmp_path.glob("*.json"))) == 2


def paired_runs():
    """Minimal authored runs isolate pairing policy from cloud and cost metadata."""
    records = [{"id": "1", "input": MESSAGES[1]["content"], "gold": LABELS[0]}]
    base = {"deployment": "base", "model_id": "base", "model_version": "1",
            "base_model_id": "base", "base_model_version": "1",
            "kind": "classification", "dataset_type": "benchmark", "labels": LABELS,
            "fields": [], "inference_options": deepcopy(OPTIONS),
            "prompt": MESSAGES[0]["content"], "prompt_sha256": canonical_hash(MESSAGES[0]["content"]),
            "test_set_sha256": canonical_hash(records),
            "rows": [{**records[0], "prediction": LABELS[0]}]}
    tuned = {**deepcopy(base), "deployment": "tuned", "model_id": "tuned"}
    return base, tuned


def test_paired_evidence_accepts_equal_frozen_retry_policy_hashes():
    base, tuned = paired_runs()
    digest = canonical_hash(policy("label", max_attempts=5))
    base["policy_sha256"] = tuned["policy_sha256"] = digest
    assert _validate_pair(base, tuned) is None


@pytest.mark.parametrize("legacy", ["absent", "null"])
def test_paired_evidence_preserves_legacy_runs_without_policy_hashes(legacy):
    base, tuned = paired_runs()
    if legacy == "null":
        base["policy_sha256"] = tuned["policy_sha256"] = None
    assert _validate_pair(base, tuned) is None


@pytest.mark.parametrize("missing_role", ["base", "tuned"])
def test_paired_evidence_refuses_one_missing_retry_policy_hash(missing_role):
    base, tuned = paired_runs()
    base["policy_sha256"] = tuned["policy_sha256"] = canonical_hash(policy("label", max_attempts=5))
    (base if missing_role == "base" else tuned).pop("policy_sha256")
    with pytest.raises(ValueError, match="same policy_sha256"):
        _validate_pair(base, tuned)


def test_paired_evidence_refuses_different_retry_policies_with_identical_request_options():
    base, tuned = paired_runs()
    base["policy_sha256"] = canonical_hash(policy("label", max_attempts=1))
    tuned["policy_sha256"] = canonical_hash(policy("label", max_attempts=5))
    assert base["inference_options"] == tuned["inference_options"]
    with pytest.raises(ValueError, match="same policy_sha256"):
        _validate_pair(base, tuned)


@pytest.mark.parametrize("malformed", ["", "a" * 63, "a" * 65, "G" * 64,
                                        "A" * 64, "a" * 63 + " ", 123, True, []])
def test_paired_evidence_refuses_equal_but_malformed_policy_hashes(malformed):
    base, tuned = paired_runs()
    base["policy_sha256"] = tuned["policy_sha256"] = malformed
    with pytest.raises(ValueError, match="policy_sha256 must be a SHA-256 digest"):
        _validate_pair(base, tuned)


def service_error(kind="parser", *, retry_after="0"):
    status = 429 if kind == "rate" else 500
    body = {"error": {"message": "unrecognized server failure"}}
    if kind == "parser":
        body["error"]["message"] = json.dumps({"error": {
            "message": "Unknown role: assistant<|channel|>commentary",
            "type": "InternalServerError", "code": 500}})
    request = httpx.Request("POST", "https://example.test/chat/completions")
    result = httpx.Response(status, request=request, json=body,
                            headers={"x-request-id": "failed-request-1", "retry-after": retry_after})
    cls = RateLimitError if status == 429 else InternalServerError
    return cls("authored offline HTTP error", response=result, body=body)


def test_parser_500_consumes_model_attempt_without_fabricating_response(tmp_path):
    cfg = settings()
    error = service_error()
    client = SequenceClient([error, response(LABELS[1])])
    fixed = policy("label", max_attempts=5)
    call = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    result = call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert result["output"] == LABELS[1]
    assert result["prompt_tokens"] is None
    assert result["completion_tokens"] is None
    attempts = next(iter(call.responses.values()))
    assert len(attempts) == len(client.calls) == 2
    failed = attempts[0]
    assert failed["state"] == "model_output_error"
    assert "raw_response" not in failed
    assert failed["error"]["body"] == error.body
    assert failed["error"]["status_code"] == 500
    assert failed["error"]["request_id"] == "failed-request-1"
    assert output_for_attempt(failed, fixed) == ""
    summary = transport_summary([{"attempts": attempts}])
    assert summary["total_model_attempts"] == 2
    assert summary["completed_responses"] == summary["parser_error_attempts"] == 1
    assert summary["unknown_usage_model_attempts"] == 1
    assert summary["returned_usage_totals"]["total_tokens"] == 50


def test_five_parser_errors_exhaust_bound_and_retain_failed_item(tmp_path):
    cfg = settings()
    client = SequenceClient([service_error() for _ in range(5)])
    fixed = policy("label", max_attempts=5)
    call = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    run = run_evaluation(cfg, MODEL["deployment"],
                         [{"id": "1", "input": MESSAGES[1]["content"], "gold": LABELS[0]}],
                         MESSAGES[0]["content"], model_id=MODEL["model_id"],
                         model_version=MODEL["model_version"], labels=LABELS,
                         chat_options=fixed["options"], chat_fn=call)
    captures = call.annotate(run)
    assert run["rows"][0]["prediction"] == ""
    assert run["rows"][0]["raw_output"] is None
    assert run["metrics"]["n"] == run["metrics"]["invalid_label_rate"] == 1
    assert len(captures[0]["attempts"]) == len(client.calls) == 5
    assert all("raw_response" not in a for a in captures[0]["attempts"])
    call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert len(client.calls) == 5


def test_429_journal_and_backoff_do_not_resample_a_valid_label(tmp_path, monkeypatch):
    cfg = settings()
    error = service_error("rate", retry_after="0.2")
    client = SequenceClient([error, response(LABELS[1])])
    clock = iter([100.0, 100.1, 100.1, 100.3, 100.4, 100.9])
    waits = []
    monkeypatch.setattr(evaluate_run2, "time", SimpleNamespace(
        perf_counter=lambda: next(clock), sleep=waits.append))
    call = CapturedChat(cfg, client, policy("label", max_attempts=5), MODEL, tmp_path)
    result = call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert result["output"] == LABELS[1]
    assert result["total_tokens"] == 50
    assert result["latency_seconds"] == pytest.approx(0.8)
    attempts = next(iter(call.responses.values()))
    assert len(attempts) == 1 and len(client.calls) == 2
    assert client.calls[0] == client.calls[1]
    rejection = attempts[0]["transport_rejections"][0]
    assert rejection["error"]["status_code"] == 429
    assert rejection["error"]["body"] == error.body
    assert rejection["wait_seconds"] == pytest.approx(0.2)
    assert rejection["backoff_completed"] is True
    assert waits == [0.1, 0.2, 0.1]
    summary = transport_summary([{"attempts": attempts}])
    assert summary["total_model_attempts"] == summary["completed_responses"] == 1
    assert summary["rejected_429_requests"] == 1 and summary["total_http_requests"] == 2
    assert call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS) == result
    assert len(client.calls) == 2


@pytest.mark.parametrize("kind", ["server", "timeout"])
def test_other_errors_are_saved_then_fail_closed_without_resume_resample(tmp_path, kind):
    cfg = settings()
    error = (service_error("server") if kind == "server" else
             APITimeoutError(request=httpx.Request("POST", "https://example.test")))
    client = SequenceClient([error])
    fixed = policy("label", max_attempts=5)
    call = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    with pytest.raises(type(error)):
        call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    path = next(tmp_path.glob("*.json"))
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["state"] == "failed_transport"
    assert saved["error"]["type"] == type(error).__name__
    assert "raw_response" not in saved
    replay = CapturedChat(cfg, client, fixed, MODEL, tmp_path)
    with pytest.raises(RuntimeError, match="reconcile"):
        replay(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    assert len(client.calls) == 1


@pytest.mark.parametrize("delays", [["0"] * 9, ["61"]])
def test_rate_limit_retry_and_delay_bounds_fail_closed(tmp_path, delays, monkeypatch):
    cfg = settings()
    monkeypatch.setattr(evaluate_run2.time, "sleep", lambda _: None)
    client = SequenceClient([service_error("rate", retry_after=value) for value in delays])
    call = CapturedChat(cfg, client, policy("label", max_attempts=5), MODEL, tmp_path)
    with pytest.raises(RuntimeError, match="429 retry bound"):
        call(cfg, MODEL["deployment"], MESSAGES, **OPTIONS)
    saved = json.loads(next(tmp_path.glob("*.json")).read_text(encoding="utf-8"))
    assert saved["state"] == "failed_transport"
    assert len(saved["transport_rejections"]) == len(client.calls) == len(delays)


def test_sdk_retries_are_disabled_at_construction_and_live_callsite(tmp_path):
    import ast
    import inspect

    client = Client(response(LABELS[0]))
    client.max_retries = 1
    with pytest.raises(ValueError, match="SDK max_retries=0"):
        CapturedChat(settings(), client, policy("label"), MODEL, tmp_path)
    tree = ast.parse(inspect.getsource(evaluate_run2.main))
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and
             isinstance(node.func, ast.Name) and node.func.id in {"make_client", "run_evaluation"}]
    assert {node.func.id for node in calls} == {"make_client", "run_evaluation"}
    assert all(next(kw.value.value for kw in node.keywords if kw.arg == "max_retries") == 0
               for node in calls)
    assert TRANSPORT_POLICY["sdk_max_retries"] == 0


def test_paired_evidence_refuses_different_transport_policy_hashes():
    base, tuned = paired_runs()
    base["transport_policy_sha256"] = canonical_hash(TRANSPORT_POLICY)
    tuned["transport_policy_sha256"] = canonical_hash({**TRANSPORT_POLICY, "sdk_max_retries": 3})
    with pytest.raises(ValueError, match="same transport_policy_sha256"):
        _validate_pair(base, tuned)
