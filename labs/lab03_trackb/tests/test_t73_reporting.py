"""T73 report regressions: source hosting stays attributed and CIs stay paired."""
from copy import deepcopy

import pytest

from labs.lab03_trackb import report


def mixed_scenario():
    rows = [{"split": split, "tokens": {"extract": [100, 10], "code": [200, 20], "appetite": [50, 5]}}
            for split in ("test", "test", "test", "realistic")]
    summaries = {}
    for split, n in (("test", 3), ("realistic", 1)):
        summaries[split] = {"n": n, "cost": {"hosting_usd": 6.6 * n / 4, "steps": {
            "extract": {"n": n, "token_usd": 0.0, "rate_card": {"hosting_per_hour": 3.95}},
            "code": {"n": n, "token_usd": .002 * n, "rate_card": {"hosting_per_hour": .3}},
            "appetite": {"n": n, "token_usd": .001 * n, "rate_card": {"hosting_per_hour": 0}},
        }}}
    return {"manifest": {"oracle": False, "step_hosting_usd": {"extract": 6.0, "code": .6, "appetite": 0.0}},
            "rows": rows, "summary": summaries}


def test_mixed_step_costs_preserve_source_attribution_and_total():
    scenario = mixed_scenario()
    before = deepcopy(scenario)
    for split, fraction in (("test", .75), ("realistic", .25)):
        costs = report.step_costs(scenario, split)
        assert costs["extract"]["hosting_usd"] == pytest.approx(6.0 * fraction)
        assert costs["code"]["hosting_usd"] == pytest.approx(.6 * fraction)
        assert costs["appetite"]["hosting_usd"] == 0
        # A cheap tuned step must not inherit half of the expensive base allocation.
        assert costs["extract"]["per_1000_cases_usd"] == pytest.approx(1500.0)
        assert costs["code"]["per_1000_cases_usd"] == pytest.approx(152.0)
        assert costs["appetite"]["per_1000_cases_usd"] == pytest.approx(1.0)
        assert sum(value["hosting_usd"] for value in costs.values()) == pytest.approx(
            scenario["summary"][split]["cost"]["hosting_usd"])
    assert scenario == before


def test_missing_source_allocation_or_token_usage_stays_unavailable():
    scenario = mixed_scenario()
    scenario["manifest"]["step_hosting_usd"]["extract"] = None
    scenario["summary"]["test"]["cost"]["steps"]["code"]["token_usd"] = None
    costs = report.step_costs(scenario, "test")
    assert costs["extract"]["hosting_usd"] is None
    assert costs["extract"]["per_1000_cases_usd"] is None
    assert costs["code"]["token_usd"] is None
    assert costs["code"]["per_1000_cases_usd"] is None
    assert costs["appetite"]["per_1000_cases_usd"] == pytest.approx(1.0)


def test_generic_baseline_keeps_original_hourly_call_allocation():
    scenario = mixed_scenario()
    scenario["manifest"].pop("step_hosting_usd")
    before = deepcopy(scenario)
    costs = report.step_costs(scenario, "test")
    # Existing non-composed evidence retains its original equal hourly-call split.
    assert costs["extract"]["hosting_usd"] == pytest.approx(6.6 * .75 / 2)
    assert costs["code"]["hosting_usd"] == pytest.approx(6.6 * .75 / 2)
    assert costs["appetite"]["hosting_usd"] == 0
    assert scenario == before


def paired_row(identity, split, correct):
    return {"id": identity, "split": split, "all_fields": correct, "critical_fields": correct,
            "code_correct": correct, "ticket_correct": correct}


def common_scenario(variant):
    models = {
        "base": (("base-gpu", 3.95), ("base-gpu", 3.95)),
        "mixed": (("base-gpu", 3.95), ("tuned-code", .3)),
        "tuned": (("tuned-extract", .3), ("tuned-code", .3)),
    }[variant]
    manifest = {"model_provenance": {}, "price_routes": {}, "oracle": False}
    steps = {}
    for step, (name, rate) in zip(("extract", "code"), models):
        manifest["model_provenance"][step] = {"name": name}
        manifest["price_routes"][step] = {"hosting_per_hour": rate}
        # Two cases: one millidollar per tuned call; Managed Compute has no token charge.
        steps[step] = {"token_usd": 0.0 if name == "base-gpu" else .002}
    return {"manifest": manifest, "summary": {"test": {"n": 2, "accepted_cases": 2,
        "cost": {"steps": steps, "labour_usd": 16.0, "hosting_usd": 12345.0}}}}


@pytest.mark.parametrize("variant,hosting,model,deployments", [
    ("base", {"extract": 4.74, "code": 4.74}, 9.48, 1),
    ("mixed", {"extract": 9.48, "code": .72}, 11.2, 2),
    ("tuned", {"extract": .72, "code": .72}, 3.44, 2),
])
def test_common_basis_charges_each_deployment_once_and_the_whole_mixed_gpu(variant, hosting, model, deployments):
    source = common_scenario(variant)
    original = deepcopy(source)
    cost = report.decision_costs(source, "test")
    assert cost["daily_cases"] == 10000
    assert cost["retained_hours"] == 24
    assert cost["distinct_deployments"] == deployments
    for step, amount in hosting.items():
        assert cost["steps"][step]["hosting_per_1000_usd"] == pytest.approx(amount)
    assert cost["model_per_1000_usd"] == pytest.approx(model)
    assert sum(s["per_1000_cases_usd"] for s in cost["steps"].values()) == pytest.approx(model)
    assert cost["per_accepted_case_usd"] == pytest.approx(8.0 + model / 1000)
    assert source == original  # Historical USD 12,345 allocation is not overwritten or used.


def test_common_basis_unknown_tokens_stay_unavailable_and_zero_acceptance_is_not_free():
    source = common_scenario("mixed")
    source["summary"]["test"]["cost"]["steps"]["code"]["token_usd"] = None
    costs = report.decision_costs(source, "test")
    assert costs["steps"]["extract"]["hosting_per_1000_usd"] == pytest.approx(9.48)
    assert costs["steps"]["code"]["per_1000_cases_usd"] is None
    assert costs["model_per_1000_usd"] is None
    assert costs["per_accepted_case_usd"] is None
    source = common_scenario("base")
    source["summary"]["test"]["accepted_cases"] = 0
    assert report.decision_costs(source, "test")["per_accepted_case_usd"] is None


def test_common_basis_rejects_two_prices_for_the_same_deployment():
    source = common_scenario("base")
    source["manifest"]["price_routes"]["code"]["hosting_per_hour"] = .3
    with pytest.raises(ValueError, match="conflicting hourly rates"):
        report.decision_costs(source, "test")


def test_variant_table_keeps_realistic_results_missing_costs_and_exact_paired_ci(tmp_path):
    before = {"rows": [paired_row("t1", "test", False), paired_row("t2", "test", False),
                        paired_row("r1", "realistic", True), paired_row("r2", "realistic", False)]}
    after = {"rows": [paired_row("r2", "realistic", False), paired_row("t2", "test", True),
                       paired_row("r1", "realistic", True), paired_row("t1", "test", True)]}
    comparison = {split: report.runner.wf.compare_runs(before, after, split=split)
                  for split in ("test", "realistic")}
    # The vectors are paired by case ID, even when the saved row order differs.
    assert comparison["test"]["ticket_correct"]["ci_low"] == 1
    assert comparison["realistic"]["ticket_correct"]["ci_low"] == 0
    assert comparison["realistic"]["ticket_correct"]["ci_high"] == 0
    scenario = common_scenario("mixed")
    run = {"manifest": {**scenario["manifest"], "run": "tuned-extract-only"}, "path": tmp_path / "tuned-extract-only",
           "summary": {split: {
               "n": 2, "accepted_cases": 2,
               "extract_all_fields_exact": 1.0 if split == "test" else .5,
               "code_accuracy": .75, "ticket_correct": 1.0 if split == "test" else .5,
               "flag_recall": 1.0, "stp_rate_at_target": None,
               "review_minutes_per_case": 8.0,
               "cost": deepcopy(scenario["summary"]["test"]["cost"])}
               for split in ("test", "realistic")}}
    run["summary"]["realistic"]["cost"]["steps"]["code"]["token_usd"] = None
    original = deepcopy((run, comparison))
    rendered = report.variants_markdown([run], {"tuned-extract-only": comparison}, tmp_path)
    assert "| test | 100.0% | 75.0% | 100.0% | 100.0% | unavailable | 8.0000 | USD 8.0112 |" in rendered
    assert "| realistic | 50.0% | 75.0% | 50.0% | 100.0% | unavailable | 8.0000 | unavailable |" in rendered
    assert "| tuned-extract-only | test | ticket_correct | +1.0000 | [+1.0000, +1.0000] | improvement |" in rendered
    assert "| tuned-extract-only | realistic | ticket_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |" in rendered
    assert "Replay is not a fresh service call" in rendered
    assert "these intervals do not isolate a causal fine-tuning effect" in rendered
    assert (run, comparison) == original
