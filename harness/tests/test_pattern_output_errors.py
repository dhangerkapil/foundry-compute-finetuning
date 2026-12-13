"""Generated-output service failures remain frozen failed cases, never rerolls."""
from contextlib import nullcontext
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace

import httpx
from openai import APIStatusError, InternalServerError
import pytest

from labs.lab01 import evaluate as ev


def parser_error(*, status=500, message="Unknown role: assistant<|channel|>commentary", wrapped=True):
    body = {"code": "Internal Server Error", "status": 500,
            "message": json.dumps({"error": {"message": message, "type": "InternalServerError", "code": 500,
                                              "private_routing": "private-extra-field"}}),
            "private_metadata": "private-extra-field"}
    if wrapped:
        body = {"error": body}
    return InternalServerError("exception text with private-extra-field", response=httpx.Response(status,
        headers={"authorization": "Bearer private-extra-field", "x-request-id": "private-extra-field"},
        request=httpx.Request("POST", "https://private-extra-field.invalid")), body=body)


@pytest.mark.parametrize("wrapped", [True, False])
def test_exact_observed_nested_error_is_sanitized(wrapped):
    detail = ev.generated_output_error(parser_error(wrapped=wrapped))
    assert detail["code"] == "unknown_assistant_role" and detail["http_status"] == 500
    assert "private-extra-field" not in json.dumps(detail)


HEADER_MESSAGE = 'unexpected tokens remaining in message header: Some("<|constrain|>json>{ \\"private_field\\": \\"private-generated-value\\")'
HEADER_VARIANT_MESSAGE = 'unexpected tokens remaining in message header: Some("<|constrain|>JSON|analysis")'


@pytest.mark.parametrize("wrapped", [True, False])
@pytest.mark.parametrize("message", [HEADER_MESSAGE, HEADER_VARIANT_MESSAGE])
def test_second_observed_header_error_discards_generated_payload(wrapped, message):
    detail = ev.generated_output_error(parser_error(message=message, wrapped=wrapped))
    assert detail["code"] == "unexpected_message_header_tokens"
    assert detail["message"] == "unexpected tokens remaining in message header: Some(...)"
    assert detail["message_sha256"] == hashlib.sha256(message.encode()).hexdigest()
    assert detail["payload_redacted"] is True
    serialized = json.dumps(detail)
    assert "private-generated-value" not in serialized and "private-extra-field" not in serialized
    assert "private_field" not in serialized and "constrain" not in serialized


@pytest.mark.parametrize("message", [
    HEADER_MESSAGE.replace("Some(", "None("), HEADER_MESSAGE.replace("<|constrain|>", "<|other|>"),
    HEADER_MESSAGE.replace("<|constrain|>", ""), HEADER_MESSAGE[:-1], "prefix " + HEADER_MESSAGE,
    HEADER_MESSAGE.replace("Some(\"", "Some(", 1),
])
def test_malformed_header_near_matches_remain_fail_fast(message):
    assert ev.generated_output_error(parser_error(message=message)) is None


@pytest.mark.parametrize("status,message", [(401, "Unknown role: assistant<|channel|>commentary"),
    (403, "Unknown role: assistant<|channel|>commentary"), (400, "Unknown role: assistant<|channel|>commentary"),
    (500, "Unknown role: user"), (500, "Deployment not found"), (502, "Unknown role: assistant<|channel|>commentary")])
def test_auth_configuration_and_unrecognized_service_errors_fail_fast(status, message):
    error = parser_error(status=status, message=message)
    calls = []
    def create():
        calls.append(1)
        raise error
    with pytest.raises(APIStatusError) as caught:
        ev.rate_limited_request(create, {})
    assert caught.value is error and calls == [1]


@pytest.mark.parametrize("message", ["Unknown role: assistant<|channel|>commentary", HEADER_MESSAGE, HEADER_VARIANT_MESSAGE])
def test_error_cache_reuses_failed_case_and_retains_budget_even_with_zero_usage(tmp_path, message):
    request = {"messages": [{"role": "user", "content": "fixture"}], "options": {"max_completion_tokens": 100}}
    calls, waits = [], []
    price = {"input_per_million": 10., "output_per_million": 50.}
    with ev.CostBudget(tmp_path, price, 1.) as budget:
        def create():
            calls.append(1)
            raise parser_error(message=message)
        def call(contract):
            result, attempt = ev.rate_limited_request(create, contract, budget, sleep=waits.append)
            return ev.generated_output_response(result, None, attempt)
        row = ev.cached_call({"id": "fixture"}, request, tmp_path / "responses", call, after_save=budget.settle)
        ceiling = budget.ceiling(request)
        assert budget.spent() == ceiling and ceiling > 0
        assert row["latency_seconds"] is None and row["prompt_tokens"] is None
        budget.settle({**row, "prompt_tokens": 0, "completion_tokens": 0})
        assert budget.spent() == ceiling
        assert budget.report()["saved_error_reservations"] == 1
    with ev.CostBudget(tmp_path, price, 1.) as budget:
        again = ev.cached_call({"id": "fixture"}, request, tmp_path / "responses",
                               lambda _: pytest.fail("redispatched a cached failed case"), after_save=budget.settle)
        assert again == row and budget.spent() == ceiling and budget.report()["attempts"] == 1
    assert calls == [1] and waits == []


def test_cached_error_cannot_settle_another_requests_known_budget_attempt(tmp_path):
    first = {"messages": [{"role": "user", "content": "first"}], "options": {"max_completion_tokens": 100}}
    second = {**first, "messages": [{"role": "user", "content": "second"}]}
    price = {"input_per_million": 10., "output_per_million": 50.}
    with ev.CostBudget(tmp_path, price, 1.) as budget:
        budget.reserve(first)
        other_attempt = budget.reserve(second)
        failure = ev.GeneratedOutputFailure(ev.generated_output_error(parser_error(message=HEADER_MESSAGE)))
        response = ev.generated_output_response(failure, None, other_attempt)
        cache = tmp_path / "responses"
        ev.save(cache / (ev.canonical_hash(first) + ".json"),
                {"contract": first, "response": response, "captured_at": "fixture"})
        unchanged = deepcopy(budget.state)
        with pytest.raises(ValueError, match="belongs to another request"):
            ev.cached_call({"id": "first"}, first, cache,
                           lambda _: pytest.fail("redispatched a saved error"), after_save=budget.settle)
        assert budget.state == unchanged and budget.report()["pending_reservations"] == 2


@pytest.mark.parametrize("message", ["Unknown role: assistant<|channel|>commentary", HEADER_MESSAGE, HEADER_VARIANT_MESSAGE])
def test_historical_reconstruction_settles_original_pending_attempt_without_redispatch(tmp_path, message):
    request = {"messages": [{"role": "user", "content": "historical fixture"}], "options": {"max_completion_tokens": 100}}
    price = {"input_per_million": 10., "output_per_million": 50.}
    with ev.CostBudget(tmp_path, price, 1.) as budget:
        attempt = budget.reserve(request)
        ceiling = budget.ceiling(request)
    # The old process stopped after dispatch, before saving the error response.
    reconstruction = {"request_binding": "inferred from unique unmatched reservation",
                      "latency": "unknown", "usage": "unknown", "source": "fixture historical log"}
    response = ev.generated_output_response(ev.GeneratedOutputFailure(ev.generated_output_error(parser_error(message=message))), None, attempt)
    response["error_reconstruction"] = reconstruction
    cache = tmp_path / "responses"
    ev.save(cache / (ev.canonical_hash(request) + ".json"),
            {"contract": request, "response": response, "captured_at": "reconstructed, not original response time"})
    with ev.CostBudget(tmp_path, price, 1.) as budget:
        assert budget.report()["attempts"] == budget.report()["pending_reservations"] == 1
        row = ev.cached_call({"id": "historical"}, request, cache,
                             lambda _: pytest.fail("redispatched historical failed case"), after_save=budget.settle)
        assert row["error_reconstruction"] == reconstruction and row["latency_seconds"] is None
        assert budget.report()["pending_reservations"] == 0
        assert budget.report()["attempts"] == budget.report()["saved_error_reservations"] == 1
        assert budget.state["attempts"][0]["id"] == attempt and budget.spent() == ceiling


def test_missing_token_usage_preserves_independent_hosting_assumptions():
    price = {"input_per_million": 10., "output_per_million": 50., "hosting_per_hour": .3,
             "source": "https://fixture.test/price", "as_of": "2026-12-11"}
    rows = [{"prompt_tokens": 10, "completion_tokens": 5, "latency_seconds": .1},
            {"prompt_tokens": None, "completion_tokens": None, "latency_seconds": None}]
    telemetry = ev.summarize_telemetry(rows, price, hosting_hours=24, amortization_items=1000)
    cost = telemetry["cost"]
    assert cost["status"] == "unavailable" and cost["reason"] == "Token usage is missing for some rows"
    assert cost["hosting_hours"] == 24 and cost["hosting_amortization_items"] == 1000
    assert cost["hosting_usd"] == pytest.approx(7.2)
    assert cost["source"] == price["source"] and cost["as_of"] == price["as_of"] and cost["rate_card"] == price
    assert cost["token_usd"] is None and cost["total_usd"] is None and cost["per_1000_items_usd"] is None
    assert telemetry["token_observations"] == telemetry["latency_observations"] == 1


@pytest.mark.parametrize("kind", ["extract", "code"])
def test_live_run_keeps_error_in_denominator_continues_and_resumes_without_calls(tmp_path, monkeypatch, kind):
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    from fsi_ft import clients
    pack = "a-extract" if kind == "extract" else "a-code"
    gold = {"field": "correct"} if kind == "extract" else {"code": "A"}
    schema = {"type": "object", "properties": {next(iter(gold)): {"type": "string"}},
              "required": list(gold), "additionalProperties": False}
    if kind == "code":
        schema["properties"]["code"]["enum"] = ["A", "B", "UNKNOWN"]
    records = [{"id": name, "split": split, "subtask": "fixture", "difficulty": "clean",
                "messages": [{"role": "system", "content": "fixture"}, {"role": "user", "content": name}],
                "input": name, "gold": gold, "schema": schema}
               for name, split in (("v", "val"), ("bad", "test"), ("good", "test"), ("r", "realistic"))]
    cfg = SimpleNamespace(azure_config_dir=None, tenant_id="fixture", openai_endpoint="https://fixture.test")
    manifest = {"kind": kind, "sha256": {"test.jsonl": "fixture-test", "realistic.jsonl": "fixture-realistic"}, "taxonomies": {}}
    monkeypatch.setattr(ev, "ROOT", tmp_path)
    monkeypatch.setattr(ev, "enabled", lambda: None)
    monkeypatch.setattr(ev, "verify_pack", lambda _: manifest)
    monkeypatch.setattr(ev, "load_records", lambda *args, **kwargs: deepcopy(records))
    monkeypatch.setattr(ev, "parent_map", lambda _: {})
    monkeypatch.setattr(Settings, "load", lambda *_: cfg)
    monkeypatch.setattr(AzureCliCredential, "get_token", lambda *a, **k: SimpleNamespace(expires_on=ev.time.time() + 3600))
    calls = []
    def create(**kwargs):
        name = kwargs["messages"][-1]["content"]
        calls.append(name)
        if name == "bad":
            raise parser_error()
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(gold)), finish_reason="stop")],
                               usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5, total_tokens=15),
                               id="fixture-response", model="fixture-model")
    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    monkeypatch.setattr(clients, "make_client", lambda *a, **k: nullcontext(client))
    price = {"input_per_million": 10., "output_per_million": 50., "hosting_per_hour": 0,
             "source": "https://fixture.test/price", "as_of": "2026-12-11"}
    card = tmp_path / "price.json"
    card.write_text(json.dumps({"prices": {"tuned": price}}))
    args = ev.parser().parse_args(["run", "--pack", pack, "--key", "tuned", "--deployment", "fixture",
                                  "--model-id", "ft:fixture", "--model-version", "1", "--serving", "serverless",
                                  "--base-model-id", "gpt-oss-20b", "--base-model-version", "11",
                                  "--incarnation", "fixture-created", "--price-file", str(card), "--price-key", "tuned",
                                  "--max-cost-usd", "2", "--concurrency", "1"])
    ev.run_live(args)
    path = ev.locations(pack)[1] / "runs/tuned.json"
    run = json.loads(path.read_text())
    assert run["complete"] and len(run["rows"]) == 4 and calls == ["v", "bad", "good", "r"]
    test = run["metrics"]["test"]
    metric = "record_exact_match" if kind == "extract" else "accuracy"
    assert test["n"] == 2 and test[metric] == .5 and test["request_failures"] == 1
    failed = next(row for row in run["rows"] if row["id"] == "bad")
    assert failed["output"] == "" and not failed["correct"] and failed["gate_score"] == 0
    assert failed["latency_seconds"] >= 0 and failed["prompt_tokens"] is None
    assert run["telemetry"]["test"]["cost"]["per_1000_items_usd"] is None
    before = [ev.score_row({**row, "output": json.dumps(gold)}, kind) for row in run["rows"] if row["split"] == "test"]
    after = [row for row in run["rows"] if row["split"] == "test"]
    interval = ev.compare_split(before, after, kind, resamples=20)[metric]
    assert interval["n"] == 2 and interval["delta"] == -.5
    ev.run_live(args)
    assert calls == ["v", "bad", "good", "r"]
    resumed = json.loads(path.read_text())
    assert resumed["inference_allowance"]["attempts"] == 4
    assert resumed["inference_allowance"]["saved_error_reservations"] == 1
    assert "private-extra-field" not in json.dumps(resumed)
    if kind == "extract":
        # Render a labelled fixture with the historical unknown-latency form.
        # This verifies the visible report, beyond the raw row and JSON metrics.
        evidence = ev.locations(pack)[1]
        for key, model in (("base", "gpt-oss-20b"), ("tuned", "ft:fixture"),
                           ("oss120b", "gpt-oss-120b"), ("frontier", "fixture-frontier")):
            rendered = deepcopy(resumed)
            rendered["fixture"] = True
            contract = rendered["contract"]
            contract.update(deployment="fixture-" + key, model_id=model,
                            model_version="10" if key == "base" else "1",
                            base_model_version="10" if key == "base" else "11",
                            serving="managed" if key == "base" else "serverless")
            for row in rendered["rows"]:
                if key != "tuned":
                    row.pop("error", None)
                    row.update(output=json.dumps(gold), latency_seconds=.1,
                               prompt_tokens=10, completion_tokens=5, total_tokens=15, finish_reason="stop")
                elif row.get("error"):
                    row["latency_seconds"] = None
                request = ev.request_contract(row, endpoint=cfg.openai_endpoint, deployment=contract["deployment"],
                    model_id=model, model_version=contract["model_version"],
                    incarnation=contract["incarnation_sha256"], options=ev.OPTIONS)
                row["request_sha256"] = ev.canonical_hash(request)
            rendered["rows"] = [ev.score_row(row, kind) for row in rendered["rows"]]
            rendered["gate"] = ev.calibrate_gate(rendered["rows"])
            for split in rendered["metrics"]:
                selected = [row for row in rendered["rows"] if row["split"] == split]
                rendered["metrics"][split] = ev.summarize(selected, kind, gate=rendered["gate"])
                rendered["telemetry"][split] = ev.summarize_telemetry(selected, price, hosting_hours=24, amortization_items=1000)
            ev.save(evidence / "runs" / (key + ".json"), rendered)
        output = tmp_path / "rendered"
        ev.render_pack(SimpleNamespace(pack=pack, base_key="base", tuned_key="tuned", comparator_key=None,
                                      training_receipt=None, output_dir=output, resamples=20))
        scorecard = (output / "scorecard.md").read_text(encoding="utf-8")
        assert "## Request failures" in scorecard
        assert "| tuned | test | 1 / 2 | 1 / 2 | 1 / 2 |" in scorecard
        assert "Missing usage stays unavailable" in scorecard
        cost = (output / "cost_latency.md").read_text(encoding="utf-8")
        assert "missing values are not measured zeroes" in cost
        assert "Usage observations / n" in cost
        assert "unavailable when token usage is missing for some rows" in cost
        assert f"| tuned | {ev.fmt(24)} | {ev.fmt(1000)} | unavailable: Token usage is missing for some rows |" in cost
