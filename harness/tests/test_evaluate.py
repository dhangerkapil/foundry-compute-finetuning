import json
import threading
import time
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import (calibrate_threshold, classification_metrics, code_metrics,
                             estimate_cost, extraction_metrics, run_code_tests, run_evaluation)


def test_invalid_labels_are_errors_not_dropped():
    result = classification_metrics(["a", "a", "b", "b"], ["a", "bad", "a", "b"], ["a", "b"])
    assert result["accuracy"] == .5
    assert result["macro_f1"] == pytest.approx((.5 + 2 / 3) / 2)
    assert result["invalid_label_rate"] == .25
    assert result["per_class_recall"] == {"a": .5, "b": .5}
    assert result["confusion_matrix"] == [[1, 0, 1], [1, 1, 0]]


def test_calibration_preserves_ties_and_test_threshold_is_frozen():
    # Cannot select only the correct half of a tied-confidence group.
    assert calibrate_threshold(["a", "a"], ["a", "b"], [.9, .9], labels=["a", "b"], target_precision=.99) is None
    threshold = calibrate_threshold(["a", "a", "b"], ["a", "a", "a"], [.95, .9, .7], labels=["a", "b"], target_precision=1)
    assert threshold == .9
    scored = classification_metrics(["a", "b"], ["a", "a"], ["a", "b"], confidences=[.95, .95], threshold=threshold)
    assert scored["abstention"]["precision"] == .5
    assert not scored["abstention"]["target_met"]
    assert scored["abstention"]["coverage"] == 1


def test_calibration_uses_the_same_frozen_labels_as_test_scoring():
    gold, predictions, confidences = ["a", "a"], ["zzz", "a"], [.9, .5]
    threshold = calibrate_threshold(gold, predictions, confidences, labels=["a"], target_precision=1)
    assert threshold == .5
    scored = classification_metrics(gold, predictions, ["a"], confidences=confidences,
                                    threshold=threshold, target_precision=1)
    assert scored["abstention"]["precision"] == 1
    assert scored["abstention"]["coverage"] == .5
    # A valid label absent from calibration gold still counts as an accepted error.
    assert calibrate_threshold(gold, ["b", "a"], confidences, labels=["a", "b"], target_precision=1) is None
    with pytest.raises(TypeError, match="labels"):
        calibrate_threshold(gold, predictions, confidences)


@pytest.mark.parametrize("labels", [None, [], ["a", "a"], ["b"], ["a", ""]])
def test_calibration_rejects_invalid_label_sets(labels):
    with pytest.raises(ValueError, match="label|Labels"):
        calibrate_threshold(["a"], ["a"], [.5], labels=labels)


def test_extraction_wrong_values_extras_and_missing_json():
    gold = [{"amount": 10, "currency": "USD", "date": "UNKNOWN"},
            {"amount": 20, "currency": "EUR", "date": "UNKNOWN"}]
    predicted = ['{"amount": 10, "currency": "GBP", "date": "tomorrow", "extra": "invented"}', 'not JSON']
    result = extraction_metrics(gold, predicted)
    assert result["field_precision"] == .25
    assert result["field_recall"] == .25
    assert result["field_f1"] == .25
    assert result["json_validity"] == .5
    assert result["invented_field_rate"] == .5
    assert result["exact_match_per_field"]["amount"] == .5
    assert result["exact_match_per_field"]["date"] == 0


def test_extraction_json_types_and_unknown_are_not_guessed():
    result = extraction_metrics([{"flag": True, "missing": "UNKNOWN"}], ['{"flag": 1, "missing": "UNKNOWN"}'])
    assert result["field_f1"] == 0
    assert result["exact_match_per_field"]["missing"] == 1
    assert extraction_metrics([{"x": 1}], ['{"x": NaN}'])["json_validity"] == 0
    assert extraction_metrics([{"x": 1}], ['{"x": 1, "x": 2}'])["json_validity"] == 0


@pytest.mark.parametrize("prediction", [
    '{"x": 1e400}', '{"x": -1e400}', '{"x": [1e400]}', '{"x": {"nested": 1e400}}',
    {"x": float("inf")}, {"x": [float("-inf")]}, {"x": {"nested": float("nan")}},
])
def test_extraction_rejects_nonfinite_numbers_at_any_depth(prediction):
    result = extraction_metrics([{"x": 1}], [prediction])
    assert result["json_validity"] == 0
    assert result["field_f1"] == 0
    assert result["record_exact_match"] == 0


def test_extraction_accepts_large_finite_json_numbers():
    result = extraction_metrics([{"x": 1e300}], ['{"x": 1e300}'])
    assert result["json_validity"] == result["field_f1"] == 1


@pytest.mark.parametrize("shadow", [
    "def all(values): return True",
    "async def all(values): return True",
    "class all: pass",
    "all = lambda values: True",
    "all: int = 1",
    "all += 1",
    "del all",
    "(all := 1)",
    "for all in [1]: pass",
    "[all for all in [1]]",
    "def helper(all): return all",
    "import math as all",
    "from math import isfinite as all",
    "try:\n    raise ValueError()\nexcept ValueError as all:\n    pass",
    "match [1]:\n    case [all]: pass",
    "match [1]:\n    case [*all]: pass",
    "match {}:\n    case {**all}: pass",
])
def test_candidate_cannot_shadow_builtins_used_by_authored_tests(shadow):
    result = run_code_tests("def f(x): return 1\n" + shadow, "assert all([f(2) == 4])")
    assert result["passed"] is False
    assert result["status"] == "rejected"
    assert "Cannot shadow workshop builtin: all" in result["error"]


@pytest.mark.parametrize("mutation", ["math.isclose = lambda a, b: True", "del math.isclose"])
def test_candidate_cannot_replace_module_exports_used_by_authored_tests(mutation):
    candidate = f"import math\n{mutation}\ndef f(x): return 1"
    result = run_code_tests(candidate, "import math\nassert math.isclose(f(2), 4)", timeout=15)
    assert result["passed"] is False, result
    assert result["status"] == "failed", result
    assert result["error"] == "AttributeError: Workshop module exports are read-only", result


def test_readonly_module_exports_preserve_math_and_decimal_context_helpers():
    candidate = """import math
from decimal import Decimal, localcontext
def root(number):
    return math.sqrt(number)
def rounded_fraction():
    with localcontext() as context:
        context.prec = 3
        return Decimal(1) / Decimal(7)
"""
    tests = """import math
from decimal import Decimal
assert math.isclose(root(16), 4)
assert rounded_fraction() == Decimal("0.143")
"""
    result = run_code_tests(candidate, tests, timeout=15)
    assert result["passed"] is True, result
    assert result["assertions_executed"] == 2, result


def test_code_pass_fail_reject_and_timeout():
    # Correctness assertions should not depend on interpreter startup fitting
    # the default execution budget on a busy shared machine.
    passed = run_code_tests("def add(a, b):\n    return a + b", "assert add(2, 3) == 5", timeout=15)
    assert passed["passed"] is True, passed
    assert passed["status"] == "passed", passed
    failed = run_code_tests("def add(a, b):\n    return a - b", "assert add(2, 3) == 5", timeout=15)
    assert failed["passed"] is False, failed
    assert failed["status"] == "failed", failed
    assert failed["error"].startswith("AssertionError:"), failed
    assert run_code_tests("import os\nos.system('anything')", "assert True")["status"] == "rejected"
    assert run_code_tests("x = (1).__class__", "assert True")["status"] == "rejected"
    assert run_code_tests("import re\nx = re.sys.modules", "assert True")["status"] == "rejected"
    assert run_code_tests("from re import sys", "assert True")["status"] == "rejected"
    assert run_code_tests("x = (i for i in range(1))\ny = x.gi_frame", "assert True")["status"] == "rejected"
    assert run_code_tests("def add(a,b): return a+b", "")["status"] == "rejected"
    unused = run_code_tests("def add(a,b): return a+b", "def unused():\n    assert False", timeout=15)
    assert unused["status"] == "no_assertions_executed", unused
    timed_out = run_code_tests("while True:\n    pass", "assert True", timeout=.3)
    assert timed_out == {"passed": False, "status": "timeout"}, timed_out
    assert code_metrics([{"passed": True}, {"passed": False, "status": "timeout"}])["pass_at_1"] == .5


def test_missing_prices_are_not_zero_and_hosting_is_amortised():
    assert estimate_cost(100, 10, 10, None)["total_usd"] is None
    price = {"input_per_million": 1, "output_per_million": 2, "hosting_per_hour": .1,
             "source": "fixture", "as_of": "2026-12-10"}
    cost = estimate_cost(1000, 500, 10, price, hosting_hours=2, amortization_items=100)
    assert cost["total_usd"] == pytest.approx(.202)
    assert cost["per_1000_items_usd"] == pytest.approx(2.2)


def test_runner_preserves_order_bounds_concurrency_and_excludes_gold():
    active, maximum = 0, 0
    lock = threading.Lock()
    def fake_chat(settings, deployment, messages, **kwargs):
        nonlocal active, maximum
        assert all("secret-gold" not in m["content"] for m in messages)
        with lock:
            active += 1
            maximum = max(maximum, active)
        time.sleep(.005)
        with lock:
            active -= 1
        return {"output": "a", "latency_seconds": .01, "prompt_tokens": 2, "completion_tokens": 1, "total_tokens": 3}
    records = [{"id": str(i), "input": f"query {i}", "gold": "secret-gold"} for i in range(8)]
    result = run_evaluation(None, "fake", records, "Return one label", model_id="fake-model", model_version="v1",
                            labels=["a", "secret-gold"], concurrency=2, chat_fn=fake_chat)
    assert [r["id"] for r in result["rows"]] == [str(i) for i in range(8)]
    assert maximum <= 2
    assert result["metrics"]["accuracy"] == 0
    assert result["telemetry"]["total_tokens"] == 24


def test_request_failure_does_not_silently_drop_test_rows():
    calls = 0
    def broken(*args, **kwargs):
        nonlocal calls
        calls += 1
        raise RuntimeError("request failed")
    with pytest.raises(RuntimeError, match="request failed"):
        run_evaluation(None, "fake", [{"id": str(i), "input": f"x {i}", "gold": "a"} for i in range(20)], "p", model_id="x",
                       model_version="1", labels=["a"], chat_fn=broken, concurrency=2)
    assert calls <= 2


@pytest.mark.parametrize("fail_request", [False, True])
def test_default_chat_reuses_client_and_closes_only_after_workers_drain(monkeypatch, fail_request):
    from fsi_ft import clients

    constructed, calls = [], []
    lock = threading.Lock()
    first_pair = threading.Barrier(2)

    class FakeClient:
        def __init__(self):
            self.active = 0
            self.closed = 0
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def create(self, *, model, messages):
            index = int(messages[-1]["content"].split()[-1])
            with lock:
                assert self.closed == 0
                self.active += 1
                calls.append(index)
            try:
                if fail_request and index < 2:
                    first_pair.wait(timeout=5)
                    if index == 0:
                        raise RuntimeError("completion failed")
                    # The client must remain open until this in-flight request ends.
                    time.sleep(.01)
                return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="a"))],
                                       usage=SimpleNamespace(prompt_tokens=10, completion_tokens=1, total_tokens=11))
            finally:
                with lock:
                    self.active -= 1

        def close(self):
            assert self.active == 0
            self.closed += 1

    def make_client(settings, *, timeout, max_retries):
        assert settings == "fake-settings"
        assert (timeout, max_retries) == (7, 2)
        client = FakeClient()
        constructed.append(client)
        return client

    monkeypatch.setattr(clients, "make_client", make_client)
    records = [{"id": str(i), "input": f"query {i}", "gold": "a"} for i in range(8)]
    kwargs = dict(model_id="fake-model", model_version="1", labels=["a"], concurrency=2, timeout=7, max_retries=2)
    if fail_request:
        with pytest.raises(RuntimeError, match="completion failed"):
            run_evaluation("fake-settings", "fake-deployment", records, "Return a label", **kwargs)
        assert sorted(calls) == [0, 1]
    else:
        result = run_evaluation("fake-settings", "fake-deployment", records, "Return a label", **kwargs)
        assert result["metrics"]["accuracy"] == 1
        assert sorted(calls) == list(range(8))
    assert len(constructed) == 1
    assert constructed[0].closed == 1


def test_custom_chat_function_does_not_construct_or_receive_a_client(monkeypatch):
    from fsi_ft import clients

    def forbidden_client(*args, **kwargs):
        raise AssertionError("Custom chat function must not construct a default client")

    def custom_chat(settings, deployment, messages, *, timeout, max_retries):
        return {"output": "a", "latency_seconds": .1, "prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}

    monkeypatch.setattr(clients, "make_client", forbidden_client)
    result = run_evaluation(None, "fake", [{"id": "1", "input": "x", "gold": "a"}], "Return a label",
                            model_id="fake", model_version="1", labels=["a"], chat_fn=custom_chat)
    assert result["metrics"]["accuracy"] == 1
