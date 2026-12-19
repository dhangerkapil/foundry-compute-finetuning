"""Offline checks for the Lab 5 cost models, the V4 summaries and the call receipt."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import call_base  # noqa: E402
import check_v4  # noqa: E402
import serving_costs as sc  # noqa: E402

RATE = sc.TokenRate("t", input_per_million=1.0, output_per_million=2.0, hosting_per_hour=0.5)
GPU = sc.GpuRate("g", usd_per_gpu_hour=4.0)


def test_token_cost_per_item():
    assert sc.token_cost_per_item(RATE, 1_000_000, 500_000) == pytest.approx(2.0)


def test_serverless_adds_hosting_for_every_hour():
    row = sc.serverless_cost(RATE, items=1000, input_tokens=1000, output_tokens=0, hosted_hours=10)
    assert row["token_usd"] == pytest.approx(1.0)
    assert row["hosting_usd"] == pytest.approx(5.0)
    assert row["total_usd"] == pytest.approx(6.0)


def test_developer_has_no_hosting_fee():
    row = sc.developer_cost(RATE, items=1000, input_tokens=1000, output_tokens=0)
    assert row["hosting_usd"] == 0.0 and row["total_usd"] == pytest.approx(1.0)


def test_managed_compute_is_gpus_times_instances_times_hours():
    row = sc.managed_compute_cost(GPU, gpus_per_instance=2, instances=3, hours=10)
    assert row["gpu_hours"] == 60 and row["total_usd"] == pytest.approx(240.0)


def test_break_even_makes_both_options_equal():
    items = sc.break_even_items(RATE, GPU, 1000, 100, hours=100)
    serverless = sc.serverless_cost(RATE, items, 1000, 100, hosted_hours=100)["total_usd"]
    managed = sc.managed_compute_cost(GPU, hours=100)["total_usd"]
    assert serverless == pytest.approx(managed)


def test_break_even_edge_cases():
    expensive_hosting = sc.TokenRate("h", 1.0, 1.0, hosting_per_hour=10.0)
    assert sc.break_even_items(expensive_hosting, GPU, 1000, 100, hours=10) == 0.0
    free_tokens = sc.TokenRate("f", 0.0, 0.0)
    assert sc.break_even_items(free_tokens, GPU, 1000, 100, hours=10) is None


def test_volume_table_names_the_cheaper_option():
    table = sc.volume_table([0, 10_000_000], 1000, 100, serverless=RATE, gpu=GPU, hours=100)
    assert table[0]["cheaper"] == "t" and table[1]["cheaper"] == "g"


def test_required_instances_rounds_up():
    assert sc.required_instances(items=1001, hours=1, items_per_instance_hour=1000) == 2
    with pytest.raises(ValueError):
        sc.required_instances(items=10, hours=1, items_per_instance_hour=0)


@pytest.mark.parametrize("bad", [-1, float("nan"), float("inf"), True])
def test_rejects_bad_inputs(bad):
    with pytest.raises(ValueError):
        sc.serverless_cost(RATE, items=bad, input_tokens=1, output_tokens=1)


def test_rate_card_is_dated_and_sourced():
    for row in sc.rate_card():
        assert row["as_of"] and row["source"].startswith("https://")


def test_v4_verdict_counts_free_gpus():
    quota = [{"name": "ManagedCompute.Global.A100_80GB", "used": 1, "limit": 8},
             {"name": "ManagedCompute.DataZone.A100_80GB", "used": 0, "limit": 0}]
    assert check_v4.verdict(quota) == {"quota_exists": True,
                                       "free": [{"name": "ManagedCompute.Global.A100_80GB", "free_gpus": 7}]}
    assert check_v4.verdict([quota[1]])["quota_exists"] is False


def test_v4_pagination_and_redaction():
    pages = {"a": {"value": [{"x": 1}], "nextLink": "b"}, "b": {"value": [{"x": 2}]}}
    assert check_v4.all_pages(pages.__getitem__, "a") == [{"x": 1}, {"x": 2}]
    loop = {"a": {"value": [], "nextLink": "a"}}
    with pytest.raises(ValueError):
        check_v4.all_pages(loop.__getitem__, "a")
    safe = check_v4.redact({"id": "/subscriptions/00000000-0000-0000-0000-000000000000/acct-x"}, ["acct-x"])
    assert "acct-x" not in str(safe) and "00000000" not in str(safe)


def test_developer_rejects_bad_volumes():
    for bad in (-100, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            sc.developer_cost(RATE, items=bad, input_tokens=1, output_tokens=1)


@pytest.mark.parametrize("field", ["gpus_per_instance", "instances"])
@pytest.mark.parametrize("bad", [0, -1, 1.5, True])
def test_managed_compute_needs_whole_positive_capacity(field, bad):
    with pytest.raises(ValueError):
        sc.managed_compute_cost(GPU, **{field: bad})
    with pytest.raises(ValueError):
        sc.compare(100_000, 1500, 150, serverless=RATE, gpu=GPU, **{field: bad})
    with pytest.raises(ValueError):
        sc.break_even_items(RATE, GPU, 1500, 150, **{field: bad})


def test_comparisons_need_running_hours():
    with pytest.raises(ValueError):
        sc.compare(100_000, 1500, 150, hours=0)
    with pytest.raises(ValueError):
        sc.break_even_items(RATE, GPU, 1500, 150, hours=0)


def test_break_even_with_a_different_serverless_hosting_period():
    items = sc.break_even_items(RATE, GPU, 1000, 100, hours=100, serverless_hours=730)
    serverless = sc.serverless_cost(RATE, items, 1000, 100, hosted_hours=730)["total_usd"]
    managed = sc.managed_compute_cost(GPU, hours=100)["total_usd"]
    assert serverless == pytest.approx(managed)
    assert items < sc.break_even_items(RATE, GPU, 1000, 100, hours=100)
    rows = sc.compare(items, 1000, 100, serverless=RATE, gpu=GPU, hours=100, serverless_hours=730)
    assert rows[0]["total_usd"] == pytest.approx(rows[1]["total_usd"])


@pytest.mark.parametrize("bad", [-1, float("nan"), float("inf"), "0.1"])
def test_rates_reject_bad_prices(bad):
    with pytest.raises(ValueError):
        sc.TokenRate("custom", bad, 0.0)
    with pytest.raises(ValueError):
        sc.TokenRate("custom", 0.0, 0.0, hosting_per_hour=bad)
    with pytest.raises(ValueError):
        sc.GpuRate("custom", bad)


def test_v4_failed_quota_read_is_unknown_not_negative():
    settings = SimpleNamespace(subscription_id="s", account_resource_id="/a", location="eastus2")

    def get(url):
        if "managedComputeUsages" in url:
            raise RuntimeError("HTTP 403 AuthorizationFailed")
        return {"value": []}

    result = check_v4.run(settings, get)
    assert "quota" not in result and result["errors"]["quota"].startswith("RuntimeError")
    assert result["verdict"]["quota_exists"] is None
    assert result["managed_deployments"] == [] and result["catalog"] == []


def test_call_base_needs_a_rate_for_other_deployments():
    assert call_base.pick_rate("fsi-lab00-oss120b-b77a", None) == "base-oss120b-global"
    assert call_base.pick_rate("my-managed-20b", "none") == "none"
    with pytest.raises(SystemExit):
        call_base.pick_rate("my-managed-20b", None)
    summary = call_base.summarize([{"prompt_tokens": 1000, "completion_tokens": 100, "latency_seconds": 1.0}], None)
    assert summary["estimated_usd"] is None and "GPU-hours" in summary["rate"]


def _run_call_base(monkeypatch, tmp_path, argv, replies):
    import fsi_ft.clients
    import fsi_ft.config

    calls = iter(replies)

    def chat(*args, **kwargs):
        reply = next(calls)
        if isinstance(reply, Exception):
            raise reply
        return SimpleNamespace(output=reply, latency_seconds=0.5, prompt_tokens=100, completion_tokens=10)

    monkeypatch.setattr(fsi_ft.config.Settings, "load", staticmethod(lambda path: object()))
    monkeypatch.setattr(fsi_ft.clients, "make_client", lambda settings: SimpleNamespace(close=lambda: None))
    monkeypatch.setattr(fsi_ft.clients, "chat", chat)
    out = tmp_path / "receipt.json"
    monkeypatch.setattr(sys, "argv", ["call_base.py", *argv, "--out", str(out)])
    return out


def test_call_base_keeps_completed_calls_when_a_later_call_fails(monkeypatch, tmp_path):
    out = _run_call_base(monkeypatch, tmp_path, ["--calls", "2"], ["card_arrival", RuntimeError("HTTP 500")])
    with pytest.raises(RuntimeError):
        call_base.main()
    receipt = json.loads(out.read_text(encoding="utf-8"))
    assert receipt["status"] == "partial" and receipt["error"] == "RuntimeError: HTTP 500"
    assert receipt["summary"]["calls"] == 1 and receipt["summary"]["prompt_tokens"] == 100


def test_call_base_does_not_token_price_managed_compute(monkeypatch, tmp_path):
    out = _run_call_base(monkeypatch, tmp_path, ["--deployment", "my-managed-20b", "--rate", "none", "--calls", "1"],
                         ["card_arrival"])
    call_base.main()
    receipt = json.loads(out.read_text(encoding="utf-8"))
    assert receipt["status"] == "complete" and receipt["summary"]["estimated_usd"] is None
