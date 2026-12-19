from copy import deepcopy

import pytest

from fsi_ft.gates import decision, gate1, gate2, gate3, gate4, gate5, gate7, paired_case_bootstrap, require_billable


def observations(scores, repeats=2):
    return [{"case_id": f"c{i}", "repeat_id": r, "score": score}
            for i, score in enumerate(scores) for r in range(repeats)]


def test_g1_measurable_headroom_and_too_easy():
    assert gate1(observations([.5] * 20))["passed"]
    assert not gate1(observations([.9] * 20))["passed"]
    assert not gate1(observations([1] * 20))["passed"]
    assert not gate1(observations([.5]), quality_target=1)["passed"]
    assert not gate1(observations([.5] * 20), quality_target=.5)["passed"]


@pytest.mark.parametrize("successes,passes", [(10, True), (15, True), (9, False), (16, False)])
def test_g1_rft_failure_boundaries(successes, passes):
    rows = observations([1] * successes + [0] * (20 - successes), repeats=3)
    assert gate1(rows, rft=True)["passed"] is passes


@pytest.mark.parametrize("cases,repeats", [(19, 4), (20, 2), (10, 6)])
def test_g1_rft_coverage(cases, repeats):
    rows = observations([i % 2 for i in range(cases)], repeats=repeats)
    assert not gate1(rows, rft=True)["passed"]


def test_g1_rft_graded_scores_use_frozen_pass_threshold():
    rows = observations([.6] * 12 + [.2] * 8, repeats=3)
    assert not gate1(rows, rft=True)["passed"]
    assert gate1(rows, rft=True, pass_threshold=.5)["passed"]


def test_g2_positive_paired_gain_passes_with_required_repeats():
    base, tuned = observations([.4] * 20), observations([.7] * 20)
    g = gate2(base, tuned, n_resamples=1000)
    assert g["passed"]
    assert g["details"]["interval"]["difference"] == pytest.approx(.3)
    assert g["details"]["interval"]["ci_low"] == pytest.approx(.3)
    assert g["details"]["run_to_run_spread"] == 0
    assert not gate2(base, tuned, agent=True, n_resamples=1000)["passed"]
    assert gate2(observations([.4] * 20, 3), observations([.7] * 20, 3), agent=True)["passed"]


def test_g2_requires_interval_strictly_above_minimum():
    base, tuned = observations([.25] * 20), observations([.5] * 20)
    assert gate2(base, tuned, minimum_gain=.249)["passed"]
    assert not gate2(base, tuned, minimum_gain=.25)["passed"]
    assert not gate2(base, base)["passed"]
    assert not gate2(tuned, base)["passed"]
    assert not gate2(observations([0, 1]), observations([1, 1]))["passed"]


def test_g2_gain_must_exceed_run_spread_even_with_positive_ci():
    base = observations([.2] * 20)
    tuned = observations([.4] * 20)
    for row in tuned:
        if row["repeat_id"] == 1:
            row["score"] = .8
    gate = gate2(base, tuned)
    assert gate["details"]["interval"]["ci_low"] > 0
    assert not gate["passed"]


def test_g2_small_gain_is_labeled_without_an_invented_three_point_gate():
    gate = gate2(observations([.4] * 20), observations([.42] * 20))
    assert gate["passed"]
    assert gate["details"]["label"] == "within optimizer noise"
    assert not gate2(observations([.4] * 20, 1), observations([.8] * 20, 1))["passed"]


def test_bootstrap_retains_case_correlation_and_is_deterministic():
    base = observations([.2, .2, .2, .2], 2)
    tuned = observations([.1, .3, .7, .9], 2)
    a = paired_case_bootstrap(base, tuned, seed=177, n_resamples=1777)
    b = paired_case_bootstrap(base, tuned, seed=177, n_resamples=1777)
    assert a == b
    # Duplicating correlated rollouts must not narrow the confidence interval.
    c = paired_case_bootstrap(observations([.2] * 4, 8), observations([.1, .3, .7, .9], 8), seed=177, n_resamples=1777)
    assert (a["ci_low"], a["ci_high"]) == (c["ci_low"], c["ci_high"])
    assert a["n_cases"] == 4 and a["n_observations"] == 8


def test_pairing_rejects_mismatched_duplicated_and_incomplete_runs():
    base, tuned = observations([.4, .5]), observations([.7, .8])
    with pytest.raises(ValueError, match="same case/repeat"):
        gate2(base, tuned[:-1])
    with pytest.raises(ValueError, match="Duplicate"):
        gate2(base + [base[0]], tuned)
    with pytest.raises(ValueError, match="same repeat IDs"):
        gate2(base[:-1], tuned[:-1])
    with pytest.raises(ValueError, match="at least two"):
        paired_case_bootstrap(observations([0]), observations([1]))


def test_g3_slice_drop_limit_and_stable_case_count():
    base = observations([.5] * 20)
    slices = {"group": [f"c{i}" for i in range(20)]}
    assert gate3(base, observations([.45] * 20), slice_cases=slices)["passed"]
    assert not gate3(base, observations([.449] * 20), slice_cases=slices)["passed"]
    base = observations([1] * 100)
    slices = {"all": [f"c{i}" for i in range(100)]}
    assert gate3(base, observations([0] * 3 + [1] * 97), slice_cases=slices)["passed"]
    g = gate3(base, observations([0] * 4 + [1] * 96), slice_cases=slices)
    assert not g["passed"] and len(g["details"]["stable_cases_lost"]) == 4


def test_g3_slice_regression_not_hidden_by_population_gain():
    base, tuned = observations([.8] * 5 + [.2] * 95), observations([.7] * 5 + [.8] * 95)
    slices = {"small": [f"c{i}" for i in range(5)], "large": [f"c{i}" for i in range(5, 100)]}
    assert not gate3(base, tuned, slice_cases=slices)["passed"]


def test_g3_no_missing_or_invented_slice_membership():
    base = observations([.5, .5])
    for slices in ({}, {"x": ["c0"]}, {"x": ["unknown"]}, {"x": ["c0", "c0", "c1"]}):
        with pytest.raises(ValueError):
            gate3(base, base, slice_cases=slices)


def test_g3_graded_stability_uses_frozen_pass_threshold():
    base, candidate = observations([.9] * 100), observations([.85] * 4 + [.9] * 96)
    slices = {"all": [f"c{i}" for i in range(100)]}
    assert gate3(base, candidate, slice_cases=slices)["passed"]
    assert not gate3(base, candidate, slice_cases=slices, pass_threshold=.9)["passed"]


FSI = dict(incumbent_flag_recall=.9, candidate_flag_recall=.9, suppressed_flags=0,
           incumbent_schema_validity=.99, candidate_schema_validity=.99, unhandled_errors=0,
           content_safety_passed=True)


def test_g4_all_hard_gates_pass():
    assert gate4(**FSI)["passed"]


@pytest.mark.parametrize("key,value", [("candidate_flag_recall", .89), ("suppressed_flags", 1),
    ("candidate_schema_validity", .98), ("unhandled_errors", 1), ("content_safety_passed", False)])
def test_g4_individual_failure_cannot_be_offset(key, value):
    assert not gate4(**{**FSI, key: value})["passed"]


@pytest.mark.parametrize("key", list(FSI))
def test_g4_missing_measurement_is_not_evaluated(key):
    gate = gate4(**{**FSI, key: None})
    assert gate["passed"] is None and gate["status"] == "not_evaluated"


SLA = dict(cost_per_accepted_usd=.1, latency_p95_seconds=2, incumbent_latency_p95_seconds=1,
           max_cost_per_accepted_usd=.1, max_latency_p95_seconds=2)


def test_g5_sla_boundaries_pass_even_when_latency_ratio_above_1_point_2():
    gate = gate5(**SLA)
    assert gate["passed"] and gate["details"]["latency_ratio"] == 2


@pytest.mark.parametrize("key,value", [("cost_per_accepted_usd", .1001), ("latency_p95_seconds", 2.001)])
def test_g5_sla_fails(key, value):
    assert not gate5(**{**SLA, key: value})["passed"]


def test_g5_missing_sla_cannot_pass():
    assert gate5(**{**SLA, "max_cost_per_accepted_usd": None})["passed"] is None
    with pytest.raises(ValueError):
        gate5(**{**SLA, "incumbent_latency_p95_seconds": 0})


@pytest.mark.parametrize("execute,approve,passed", [(False, False, False), (False, True, False),
                                                 (True, False, False), (True, True, True)])
def test_g7_all_flag_combinations(execute, approve, passed):
    assert gate7(execute=execute, approve_billable=approve)["passed"] is passed
    if passed:
        require_billable(execute=execute, approve_billable=approve)
    else:
        with pytest.raises(ValueError, match="--execute --approve-billable"):
            require_billable(execute=execute, approve_billable=approve)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -.1, 1.01, "0.9", True])
def test_nonfinite_or_invalid_scores_rejected(bad):
    with pytest.raises(ValueError):
        gate2(observations([.2] * 2), observations([bad] * 2))


def test_decision_requires_all_explicit_outcomes():
    gates = {f"G{i}": {"passed": True} for i in range(1, 6)}
    assert decision(gates)["decision"] == "promote"
    gates["G4"]["passed"] = None
    assert decision(gates)["decision"] == "hold"
    gates["G4"]["passed"] = False
    assert decision(gates)["decision"] == "reject"
    gates.pop("G2")
    assert decision(gates)["decision"] == "hold"


def test_strict_threshold_equality_does_not_pass_from_binary_rounding():
    assert not gate2(observations([.1] * 20), observations([.4] * 20), minimum_gain=.3)["passed"]
    base, candidate = observations([0] * 20), observations([0] * 20)
    for row in candidate:
        row["score"] = .1 if row["repeat_id"] == 0 else .3
    assert not gate2(base, candidate)["passed"]


def test_noise_label_does_not_hide_regression_or_exact_three_point_gain():
    assert gate2(observations([.8] * 20), observations([.2] * 20))["details"]["label"] == "regression"
    assert gate2(observations([.4] * 20), observations([.43] * 20))["details"]["label"] == "improvement"


def test_too_few_bootstrap_draws_cannot_manufacture_a_pass():
    with pytest.raises(ValueError, match="1000"):
        gate2(observations([.5, 0]), observations([0, 1]), seed=0, n_resamples=1)


def test_rft_calibration_rejects_unequal_case_rollout_counts():
    rows = observations([0] * 4 + [1] * 16, repeats=3)
    rows += [{"case_id": f"c{i}", "repeat_id": r, "score": 0} for i in range(4) for r in range(3, 6)]
    with pytest.raises(ValueError, match="same repeat IDs"):
        gate1(rows, rft=True)


@pytest.mark.parametrize("required", [(), ("G7",), ("G2", "G3", "G4", "G5")])
def test_required_gates_cannot_be_weakened(required):
    with pytest.raises(ValueError, match="G1-G5"):
        decision({"G7": {"passed": True}}, required=required)
@pytest.mark.parametrize("change,passed", [(None, True), ("schema", False), ("safety", False), ("missing", None)])
def test_contract_not_applicable_flags_do_not_invent_measurements(change, passed):
    values = {"incumbent_schema_validity": 1, "candidate_schema_validity": 1,
              "unhandled_errors": 0, "content_safety_passed": True,
              "escalation_flags": {"applicable": False, "reason": "Frozen task has no escalation labels"}}
    if change == "schema":
        values["candidate_schema_validity"] = .9
    elif change == "safety":
        values["content_safety_passed"] = False
    elif change == "missing":
        values.pop("content_safety_passed")
    outcome = gate4(**values)
    assert outcome["passed"] is passed
    if change != "missing":
        assert outcome["details"]["escalation_flags"]["status"] == "not applicable (contract)"
        assert "candidate_flag_recall" not in outcome["details"]["measurements"]


def test_not_applicable_flags_reject_fabricated_recall():
    with pytest.raises(ValueError, match="invented"):
        gate4(escalation_flags={"applicable": False, "reason": "No flag taxonomy"}, candidate_flag_recall=1)
