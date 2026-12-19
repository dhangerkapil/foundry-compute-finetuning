"""Offline measurement semantics; no Azure connection or billable call."""
from collections import Counter
from contextlib import contextmanager
import json
from pathlib import Path
from types import SimpleNamespace
import threading
import time

import pytest

from labs.mc03 import operations as op


def records(n=4):
    return [{"case_id": str(i), "messages": [{"role": "user", "content": f"Original synthetic input {i}"}]}
            for i in range(n)]


def result(tokens=20):
    return SimpleNamespace(output="answer", prompt_tokens=10, completion_tokens=tokens,
                           response_diagnostics={"finish_reason": "stop"})


def test_load_uses_identical_workloads_and_never_overlaps_arms():
    calls, active = [], []
    lock = threading.Lock()
    def call(model, messages, **settings):
        with lock:
            assert all(a == model for a in active)
            active.append(model)
            calls.append((model, messages[0]["content"], tuple(sorted(settings.items()))))
        time.sleep(0.002)
        with lock:
            active.remove(model)
        return result()
    got = op.run_load_test(call, "target", "adapter", records(), concurrency=(1, 2, 4), repeats=2)
    assert got["status"] == "complete" and len(got["rows"]) == 48
    left = Counter((m, s) for a, m, s in calls if a == "target")
    right = Counter((m, s) for a, m, s in calls if a == "adapter")
    assert left == right
    assert [b["arm"] for b in got["batches"][:4]] == ["base", "adapter", "adapter", "base"]
    assert all(b["attempted"] == 4 for b in got["batches"])
    assert all(b["known_completion_tokens_per_second"] > 0 for b in got["batches"])


def test_errors_remain_in_denominator_without_untrusted_error_text():
    def call(model, messages, **settings):
        if model == "adapter":
            raise RuntimeError("sensitive endpoint must not enter the receipt")
        return result()
    got = op.run_load_test(call, "target", "adapter", records(2), concurrency=(1,), repeats=1)
    assert got["status"] == "incomplete"
    assert got["batches"][1]["failed"] == 2 and got["batches"][1]["success_rate"] == 0
    assert got["batches"][1]["latency_p95_seconds"] is None
    assert not got["batches"][1]["usage_complete"]
    assert "sensitive endpoint" not in json.dumps(got)


def test_deadline_records_every_unattempted_slot_without_calling(monkeypatch):
    ticks = iter(range(1000))
    monkeypatch.setattr(op.time, "perf_counter", lambda: next(ticks))
    got = op.run_load_test(lambda *a, **k: pytest.fail("after admission deadline"), "target", "adapter",
                           records(2), concurrency=(1,), repeats=1, duration_seconds=0.1)
    assert len(got["rows"]) == 4
    assert all(r["status"] == "not_attempted" for r in got["rows"])
    assert got["status"] == "incomplete"


def test_percentiles_and_aggregate_throughput_use_correct_denominators():
    rows = [{"error": None, "latency_seconds": 2.0, "completion_tokens": 100},
            {"error": None, "latency_seconds": 4.0, "completion_tokens": 100},
            {"error": {"type": "Timeout"}, "latency_seconds": 5.0, "completion_tokens": None}]
    got = op.summarize_rows(rows, batch_seconds=5)
    assert got["failed"] == 1 and got["attempted"] == 3
    assert got["latency_p50_seconds"] == 3 and got["latency_p95_seconds"] == 3.9
    assert got["known_completion_tokens_per_second"] == 40
    assert got["successful_requests_per_second"] == 0.4
    assert got["request_completion_tokens_per_second_p50"] == 37.5
    assert not got["usage_complete"]


def test_saved_serial_summary_does_not_invent_batch_duration(tmp_path):
    path = tmp_path / "rows.jsonl"
    path.write_text(json.dumps({"arm": "base", "error": None, "latency_seconds": 2,
                                "completion_tokens": 80}) + "\n", encoding="utf-8")
    got = op.summarize_saved_rows(path)
    assert got["arms"]["base"]["known_completion_tokens_per_second"] is None
    assert got["arms"]["base"]["request_completion_tokens_per_second_p50"] == 40
    assert len(got["source_sha256"]) == 64


@pytest.mark.parametrize("overrides", [{"concurrency": (0,)}, {"concurrency": (1, 1)}, {"repeats": 0},
                                        {"max_tokens": 0}, {"duration_seconds": float("nan")}])
def test_invalid_load_plan_never_calls(overrides):
    with pytest.raises(ValueError):
        op.run_load_test(lambda *a, **k: pytest.fail("must fail locally"), "target", "adapter", records(), **overrides)


def test_gold_answer_in_prompt_is_rejected():
    rows = records()
    rows[0]["messages"].append({"role": "assistant", "content": "gold"})
    with pytest.raises(ValueError, match="no gold"):
        op.run_load_test(lambda *a, **k: pytest.fail("must fail locally"), "target", "adapter", rows)


def test_live_call_disables_retries_and_closes_client(monkeypatch):
    configured, called = {}, {}
    client = SimpleNamespace(close=lambda: called.update(closed=True))
    def options(**kw):
        configured["options"] = kw
        return client
    client.with_options = options
    def make(settings, **kw):
        configured.update(kw)
        return client
    def chat(settings, deployment, messages, **kw):
        called.update(kw)
        return result()
    monkeypatch.setattr(op.clients, "make_client", make)
    monkeypatch.setattr(op.clients, "chat", chat)
    with op.live_call(object(), object(), timeout=23) as call:
        call("target", records(1)[0]["messages"], max_tokens=100, timeout=3)
    assert configured["max_retries"] == 0 and configured["timeout"] == 23
    assert configured["options"] == {"timeout": 3, "max_retries": 0}
    assert called["max_retries"] == 0 and called["client"] is client and called["closed"]


def test_load_safety_checks_all_outputs_and_blocks_failed_inputs():
    safety = SimpleNamespace(check_input=lambda messages: {"passed": messages[0]["content"].endswith("0")},
                             check_output=lambda text: {"passed": True})
    got = op.run_load_test(lambda *a, **kw: result(), "target", "adapter", records(2),
                           concurrency=(1,), repeats=1, safety=safety)
    assert got["status"] == "incomplete"
    assert sum(r["status"] == "attempted" for r in got["rows"]) == 2
    assert all(r.get("output_safety", {}).get("passed") for r in got["rows"] if r["status"] == "attempted")
    assert "_output_for_safety" not in json.dumps(got)


class Reply:
    def __init__(self, body, status=200):
        self.body, self.status_code = body, status
    def json(self):
        return self.body


def test_monitor_preserves_explicit_zero_and_empty_series_and_gpu_absence():
    calls = []
    def get(path, params):
        calls.append((path, params))
        if "/managedComputeDeployments/" in path:
            return Reply({}, 404)
        if path.endswith("metricDefinitions"):
            return Reply({"value": [{"name": {"value": n}, "unit": "Count",
                                       "dimensions": [{"value": "ModelDeploymentName"}],
                                       "supportedAggregationTypes": ["Total"]}
                                      for n in ("InputTokens", "OutputTokens")]})
        points = [{"timeStamp": "2026-12-15T00:00:00Z", "total": 0}] if params["metricnames"] == "InputTokens" else []
        return Reply({"value": [{"timeseries": [{"data": points}]}]})
    settings = SimpleNamespace(subscription_id="hidden", resource_group="hidden", account_name="hidden")
    got = op.collect_metrics(settings, None, "target", "2026-12-15T00:00:00Z", "2026-12-15T01:00:00Z", get=get)
    metrics = got["scopes"]["account"]["metrics"]
    assert metrics["InputTokens"]["status"] == "observed" and metrics["InputTokens"]["total"] == 0
    assert metrics["OutputTokens"]["status"] == "no_samples" and metrics["OutputTokens"]["total"] is None
    assert got["gpu_status"] == "not_observed" and got["token_status"] == "observed"
    assert got["scopes"]["target"]["definitions_http_status"] == 404
    assert "hidden" not in json.dumps(got)
    assert all(p["aggregation"] == "Total" and p["$filter"] == "ModelDeploymentName eq 'target'"
               for _, p in calls if "metricnames" in p)


def test_monitor_never_labels_unfiltered_account_gpu_as_target_usage():
    def get(path, params):
        assert path.endswith("metricDefinitions"), "unattributable GPU must not be queried"
        if "/managedComputeDeployments/" in path:
            return Reply({}, 404)
        return Reply({"value": [{"name": {"value": "GpuUtilization"}, "unit": "Percent",
                                   "supportedAggregationTypes": ["Average"], "dimensions": []}]})
    settings = SimpleNamespace(subscription_id="s", resource_group="r", account_name="a")
    got = op.collect_metrics(settings, None, "target", "2026-12-15T00:00:00Z", "2026-12-15T01:00:00Z", get=get)
    assert got["scopes"]["account"]["metrics"]["GpuUtilization"]["status"] == "cannot_attribute_to_target"


def test_serving_pair_is_checked_before_measurement():
    backend = SimpleNamespace(get_target=lambda n: {"properties": {"provisioningState": "Succeeded"}},
                              get_adapter=lambda n: {"properties": {"provisioningState": "Succeeded",
                                                                     "targetDeploymentName": "different"}})
    with pytest.raises(ValueError, match="not attached"):
        op.verify_live_pair(backend, "target", "adapter")


def test_registered_measurement_plan_and_synthetic_load_are_bounded():
    from labs.mc03.run_measurement import new_plan, neutral_records, validate_plan
    plan = new_plan("test93")
    validate_plan(plan)
    assert plan.owner_task == "T93" and len(plan.adapters) == 1
    assert plan.target.startswith("fsi-mc03-")
    assert plan.estimate_usd() == 13.18
    assert round(plan.gpus * plan.usd_per_gpu_hour * (plan.lifetime_minutes + 10) / 60, 2) == 15.82
    assert plan.lifetime_minutes == 50 and plan.max_usd == 16
    assert len(neutral_records()) == 8
    assert all(m["role"] in {"system", "user"} for r in neutral_records() for m in r["messages"])


def test_exact_preserves_only_reserved_synthetic_emails():
    from labs.mc03.run_measurement import _exact
    payload = {"prompt": "a@example.com b@dept.example.org c@example.net d@example.co.uk"}
    assert _exact(payload, SimpleNamespace()) is payload


def test_exact_rejects_private_email_and_settings_substitutions():
    from labs.mc03.run_measurement import _exact
    for text in ("a@unreserved.test", "a@example.com.evil.test", "private-resource"):
        with pytest.raises(ValueError, match="confidentiality"):
            _exact({"prompt": text}, SimpleNamespace(account_name="private-resource"))


def test_adapter_metrics_never_query_a_managed_compute_child():
    queried = []
    def get(path, params):
        queried.append((path, params))
        assert "/managedComputeDeployments/" not in path
        if path.endswith("metricDefinitions"):
            return Reply({"value": [{"name": {"value": "OutputTokens"}, "unit": "Count",
                                     "dimensions": [{"value": "ModelDeploymentName"}],
                                     "supportedAggregationTypes": ["Total"]}]})
        assert params["$filter"] == "ModelDeploymentName eq 'adapter'"
        return Reply({"value": [{"timeseries": [{"data": [{"total": 5}]}]}]})
    settings = SimpleNamespace(subscription_id="s", resource_group="r", account_name="a")
    got = op.collect_metrics(settings, None, "adapter", "2026-12-15T00:00:00Z",
                             "2026-12-15T01:00:00Z", get=get, resource_kind="adapter")
    assert set(got["scopes"]) == {"account"} and len(queried) == 2
    assert got["scopes"]["account"]["metrics"]["OutputTokens"]["total"] == 5


def test_active_metrics_passes_each_actual_resource_kind(tmp_path, monkeypatch):
    from datetime import UTC, datetime, timedelta
    from labs.mc03 import run_measurement as runner
    import httpx
    serving = SimpleNamespace(plan=runner.new_plan("future93"), receipt={
        "create_requested_at": "2026-12-15T00:00:00Z",
        "delete_by": (datetime.now(UTC) + timedelta(minutes=20)).isoformat()})
    calls, saved = [], []
    credential = SimpleNamespace(get_token=lambda scope: SimpleNamespace(token="unused-offline-token"))
    def collect(*args, **kw):
        calls.append((args[2], kw["resource_kind"]))
        return {"resource_kind": kw["resource_kind"]}
    monkeypatch.setattr(runner.operations, "collect_metrics", collect)
    monkeypatch.setattr(runner, "_save", lambda path, value, settings: saved.append(path.name))
    runner.active_metrics(serving, SimpleNamespace(), credential, tmp_path, phase="before-load")
    assert calls == [(serving.plan.target, "target"), (serving.plan.adapters[0].name, "adapter")]
    assert saved == ["metrics-target-before-load.json", "metrics-adapter-before-load.json"]
