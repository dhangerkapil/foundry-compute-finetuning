"""Bounded rate-limit retries cannot bypass the durable per-attempt allowance."""
from datetime import UTC, datetime

import httpx
from openai import APIStatusError, RateLimitError
import pytest

from labs.lab01 import evaluate as ev


def limited(headers=None):
    return RateLimitError("rate limited", response=httpx.Response(429, headers=headers or {},
                          request=httpx.Request("POST", "https://fixture.test")), body={})


@pytest.mark.parametrize("headers,delay", [
    ({"retry-after-ms": "1500", "retry-after": "9"}, 1.5),
    ({"x-ms-retry-after-ms": "250"}, .25),
    ({"retry-after": "2.5"}, 2.5),
    ({"retry-after": "0"}, 0),
    ({"retry-after-ms": "invalid", "retry-after": "3"}, 3),
    ({"retry-after": "NaN"}, 4),
    ({"retry-after": "-1"}, 4),
])
def test_service_retry_headers_and_invalid_header_fallback(headers, delay):
    assert ev.rate_limit_delay(limited(headers), 2) == delay


def test_retry_after_http_date_and_elapsed_date():
    now = datetime(2025, 1, 1, tzinfo=UTC).timestamp()
    error = limited({"retry-after": "Wed, 01 Jan 2025 00:00:02 GMT"})
    assert ev.rate_limit_delay(error, 0, now=now) == 2
    assert ev.rate_limit_delay(error, 0, now=now + 3) == 0


def test_every_retry_reserves_again_and_prior_attempts_stay_charged(tmp_path):
    request = {"messages": [{"role": "user", "content": "sample"}], "options": {"max_completion_tokens": 100}}
    price = {"input_per_million": 10., "output_per_million": 50.}
    waits, attempts = [], []
    with ev.CostBudget(tmp_path, price, 1.) as budget:
        ceiling = budget.ceiling(request)
        def create():
            attempts.append(True)
            if len(attempts) < 3:
                raise limited({"retry-after-ms": "250"})
            return {"output": "not valid JSON", "prompt_tokens": 10, "completion_tokens": 2}
        response, attempt = ev.rate_limited_request(create, request, budget, sleep=waits.append)
        assert len(attempts) == 3 and waits == [.25, .25]
        assert budget.spent() == pytest.approx(3 * ceiling)
        budget.settle({**response, "_budget_attempt_id": attempt})
        assert budget.spent() == pytest.approx(2 * ceiling + .0002)
        assert budget.report()["pending_reservations"] == 2
        # An invalid answer succeeded at the API level and was not retried.
        assert response["output"] == "not valid JSON"


def test_rate_limits_stop_after_five_retries():
    attempts, waits = [], []
    def create():
        attempts.append(True)
        raise limited({"retry-after": "0"})
    with pytest.raises(RateLimitError):
        ev.rate_limited_request(create, {}, sleep=waits.append)
    assert len(attempts) == 6 and waits == [0] * 5


def test_budget_refusal_stops_before_an_additional_dispatch(tmp_path):
    request = {"messages": [], "options": {"max_completion_tokens": 4096}}
    price = {"input_per_million": 10., "output_per_million": 50.}
    calls = []
    with ev.CostBudget(tmp_path, price, .30) as budget:
        def create():
            calls.append(True)
            raise limited({"retry-after": "0"})
        with pytest.raises(ValueError, match="allowance reached"):
            ev.rate_limited_request(create, request, budget, sleep=lambda _: None)
        assert len(calls) == 1 and budget.report()["pending_reservations"] == 1


def test_non_rate_limit_error_is_propagated_without_retry():
    calls, waits = [], []
    def create():
        calls.append(True)
        raise APIStatusError("server error", response=httpx.Response(500,
            request=httpx.Request("POST", "https://fixture.test")), body={})
    with pytest.raises(APIStatusError):
        ev.rate_limited_request(create, {}, sleep=waits.append)
    assert len(calls) == 1 and waits == []


def test_cached_success_never_enters_the_retry_loop(tmp_path):
    contract = {"messages": [], "options": {"max_completion_tokens": 5}}
    calls = []
    def call(request):
        response, _ = ev.rate_limited_request(lambda: calls.append(True) or {"output": ""}, request)
        return response
    first = ev.cached_call({"id": "fixture"}, contract, tmp_path, call)
    again = ev.cached_call({"id": "fixture"}, contract, tmp_path, call)
    assert first == again and len(calls) == 1
