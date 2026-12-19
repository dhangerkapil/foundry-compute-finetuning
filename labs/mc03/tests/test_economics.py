"""Arithmetic and evidence gates for MC-3. Fixture values are not measurements."""
from copy import deepcopy
import math

import pytest

from labs.mc03.economics import (
    compare_scenario, linear_break_even, load_default_rates, normalize_retail_rate, pareto_report,
)


def test_retail_units_and_exact_snapshot_rates():
    rates = load_default_rates()
    assert rates["oss20b"]["input_per_million"] == pytest.approx(0.07)
    assert rates["oss20b"]["output_per_million"] == pytest.approx(0.30)
    assert rates["oss20b"]["hosting_per_hour"] == 0.30
    assert rates["mai"]["hosting_per_hour"] == 0.36
    assert rates["managed_compute"] == {"global": 7.91, "data_zone": 8.701}
    assert rates["meters"]["oss_input"]["listed_unit"] == "1K"
    assert len(rates["meters"]["oss_input"]["sha256"]) == 64


@pytest.mark.parametrize("item,dimension", [
    ({"type": "Consumption", "retailPrice": 1, "unitOfMeasure": "unknown"}, "tokens"),
    ({"type": "Reservation", "retailPrice": 1, "unitOfMeasure": "1M"}, "tokens"),
    ({"type": "Consumption", "retailPrice": 1, "unitOfMeasure": "1 Hour"}, "tokens"),
    ({"type": "Consumption", "retailPrice": float("nan"), "unitOfMeasure": "1M"}, "tokens"),
    ({"type": "Consumption", "retailPrice": 1, "unitOfMeasure": "1M", "currencyCode": "EUR"}, "tokens"),
])
def test_retail_rejects_ambiguous_rate(item, dimension):
    with pytest.raises(ValueError):
        normalize_retail_rate(item, dimension)


def test_default_scenario_prices_all_idle_hours_but_not_unknown_acceptance():
    result = compare_scenario(load_default_rates())
    rows = {row["id"]: row for row in result["rows"]}
    assert rows["managed_compute"]["total_usd"] == pytest.approx(2 * 730 * 7.91)
    assert rows["oss20b"]["total_usd"] == pytest.approx(730 * .30 + 100000 * (1500 * .07 + 150 * .30) / 1e6)
    assert rows["mai"]["total_usd"] == pytest.approx(730 * .36 + 100000 * (1500 * .2 + 150 * 1.2) / 1e6)
    assert all(row["cost_per_accepted_item_usd"] is None for row in rows.values())
    assert result["capacity"]["status"] == "UNVERIFIED"


def test_capacity_and_cost_per_accept_do_not_hide_infeasible_crossing():
    result = compare_scenario(load_default_rates(), {
        "items": 100, "mc_hosted_hours": 2, "mc_service_hours": 1,
        "mc_items_per_instance_second": 0.01, "throughput_source": "fixture",
        "oss20b_hosted_hours": 2, "mai_hosted_hours": 2,
        "acceptance_rates": {"managed_compute": .5, "oss20b": 0},
    })
    assert result["capacity"]["items"] == 36
    assert result["capacity"]["status"] == "infeasible"
    assert result["capacity"]["idle_hosted_hours"] is None
    assert result["rows"][0]["cost_per_accepted_item_usd"] == pytest.approx(2 * 2 * 7.91 / 50)
    assert result["rows"][1]["cost_per_accepted_item_usd"] is None
    assert result["break_even"][0]["within_measured_mc_capacity"] is False


def test_feasible_capacity_keeps_idle_and_startup_hours_billable():
    result = compare_scenario(load_default_rates(), {
        "items": 3600, "mc_hosted_hours": 3, "mc_service_hours": 2,
        "mc_items_per_instance_second": 1, "throughput_source": "fixture",
    })
    assert result["capacity"]["required_busy_hours"] == 1
    assert result["capacity"]["idle_hosted_hours"] == 2
    assert result["rows"][0]["total_usd"] == pytest.approx(6 * 7.91)


@pytest.mark.parametrize("scenario", [
    {"items": -1}, {"input_tokens_per_item": math.inf}, {"gpus_per_instance": 0},
    {"instances": True}, {"acceptance_rates": {"mai": 1.1}},
    {"mc_hosted_hours": 2, "mc_service_hours": 3},
    {"mc_items_per_instance_second": 1}, {"unknown": 0},
    {"mc_service_hours": 0}, {"mai_hosted_hours": 0}, {"acceptance_rates": None},
])
def test_scenario_rejects_bad_assumptions(scenario):
    with pytest.raises(ValueError):
        compare_scenario(load_default_rates(), scenario)


def test_break_even_handles_all_line_relationships():
    assert linear_break_even(10, 0, 0, 2)["items"] == 5
    assert linear_break_even(10, 0, 0, 2)["cheaper_above"] == "left"
    assert linear_break_even(0, 2, 10, 0)["cheaper_above"] == "right"
    assert linear_break_even(0, 0, 10, 2)["status"] == "no_nonnegative_crossing"
    assert linear_break_even(10, 1, 10, 1)["status"] == "equal_at_all_volumes"
    assert linear_break_even(10, 0, 0, 0)["cheaper"] == "right"
    assert linear_break_even(0, 0, 0, 1)["status"] == "equal_at_zero"


def _package(name, **changes):
    return {
        "package_id": name, "status": "complete", "measured": True,
        "comparison_id": "fixture-workload", "split_sha256": "a" * 64,
        "quality_metric": "accuracy", "acceptance_policy": "fixture-policy",
        "cost_period": "fixture-one-hour", "quality": .8, "evaluated_items": 100,
        "accepted_items": 80, "total_cost_usd": 10, "p95_latency_seconds": 2,
        "cost_status": "measured_usage_list_price_estimate",
        "sources": {"quality": "fixture", "usage": "fixture", "latency": "fixture", "rates": "fixture"},
        **changes,
    }


def test_pareto_considers_latency_and_does_not_claim_tie_dominance():
    result = pareto_report([
        _package("a"), _package("a-tie"), _package("bad", total_cost_usd=20),
        _package("slow-cheap", total_cost_usd=5, p95_latency_seconds=4),
    ])
    rows = {p["package_id"]: p for p in result["groups"][0]["packages"]}
    assert rows["a"]["pareto"] is True
    assert rows["a-tie"]["pareto"] is True
    assert rows["bad"]["dominated_by"] == ["a", "a-tie"]
    assert rows["slow-cheap"]["pareto"] is True


def test_pareto_pending_and_mismatches_are_not_invented_points():
    result = pareto_report([
        _package("a"), _package("other-set", split_sha256="b" * 64),
        _package("pending", status="pending", quality=None),
        _package("zero", accepted_items=0), _package("no-source", sources={}),
        _package("scenario", cost_status="illustrative"),
    ])
    assert result["status"] == "pending_comparable_measurements"
    assert result["groups"] == []
    assert {p["reason"] for p in result["excluded"]} == {
        "no_comparable_complete_peer", "pending_or_unmeasured", "zero_accepted_items",
        "missing_evidence_sources", "cost_not_based_on_measured_usage",
    }


def test_pareto_does_not_mutate_input_or_accept_invalid_numbers():
    rows = [_package("a"), _package("b", quality=float("nan"))]
    original = deepcopy(rows[0])
    result = pareto_report(rows)
    assert rows[0] == original
    assert result["excluded"][0]["reason"] == "invalid_or_missing_measurement"
    with pytest.raises(ValueError):
        pareto_report([_package("a"), _package("a")])


def test_null_sources_are_excluded_and_zero_traffic_is_not_divided():
    result = pareto_report([_package("null-source", sources=None)])
    assert result["excluded"] == [{"package_id": "null-source", "reason": "missing_evidence_sources"}]
    result = compare_scenario(load_default_rates(), {"items": 0, "acceptance_rates": {"mai": 1}})
    assert result["rows"][2]["cost_per_accepted_item_usd"] is None
