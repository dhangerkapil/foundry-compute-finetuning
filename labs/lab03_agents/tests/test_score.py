"""Release policy and metrics on hand-built tickets; no gold sidecar or model output is loaded."""
import pytest

from labs.lab03_agents import score


def tickets(case_ids, *, eligible=True, correct=True, repeats=3):
    return [{"case_id": c, "repeat_id": r, "family": "fnol", "eligible": eligible, "correct": correct}
            for c in case_ids for r in range(repeats)]


def test_folds_are_fixed_balanced_and_independent_of_input_order():
    families = {f"case-{i:03d}": ("fnol" if i % 2 else "submission") for i in range(150)}
    folds = score.assign_folds(families)
    assert folds == score.assign_folds(dict(reversed(list(families.items()))))
    for family in ("fnol", "submission"):
        sizes = [sum(1 for c, k in folds.items() if families[c] == family and k == fold) for fold in range(5)]
        assert sizes == [15] * 5


def test_floor_needs_twenty_eligible_tickets_from_ten_cases():
    assert score.calibrate(tickets([f"c{i}" for i in range(6)]))["release"] is False      # 18 tickets
    assert score.calibrate(tickets([f"c{i}" for i in range(7)]))["release"] is False      # 21 tickets, 7 cases
    ten = tickets([f"c{i}" for i in range(10)], repeats=2)
    assert score.calibrate(ten)["release"] is True                                        # 20 tickets, 10 cases
    ten[0]["correct"] = False
    assert score.calibrate(ten)["precision"] == 0.95 and score.calibrate(ten)["release"] is True
    ten[1]["correct"] = False
    assert score.calibrate(ten)["release"] is False


def test_a_cases_own_label_never_decides_its_fold():
    ids = [f"c{i:02d}" for i in range(60)]
    folds = score.assign_folds({c: "fnol" for c in ids})
    rows = tickets(ids)
    before = score.cross_fit(rows, folds)
    own = [c for c in ids if folds[c] == 0][0]
    flipped = [{**r, "correct": False} if r["case_id"] == own else r for r in rows]
    assert score.cross_fit(flipped, folds)[0] == before[0]
    assert score.cross_fit(flipped, folds)[1] != before[1]


def test_calibrated_target_is_not_observed_precision():
    # F899's example: 12 eligible cases per fold, 3 rollouts, three wrong cases only in fold 0.
    folds, rows = {}, []
    for fold in range(5):
        for i in range(12):
            case = f"f{fold}-{i:02d}"
            folds[case] = fold
            rows += tickets([case], correct=not (fold == 0 and i < 3))
    policies = score.cross_fit(rows, folds)
    assert [policies[k]["release"] for k in range(5)] == [True, False, False, False, False]
    assert policies[1]["precision"] == 45 / 48
    summary = score.summarize(rows, score.released(rows, folds=folds, policies=policies))
    assert summary["observed_precision"] == 0.75 and summary["observed_target_met"] is False
    assert summary["straight_through_at_fixed_precision"] is None
    assert summary["fixed_precision_note"] == "target missed" and summary["coverage"] == 36 / 180


def test_always_defined_rates_move_even_when_nothing_is_released():
    rows = tickets([f"c{i}" for i in range(4)]) + tickets([f"w{i}" for i in range(2)], correct=False)
    summary = score.summarize(rows, [False] * len(rows))
    assert summary["released_tickets"] == 0 and summary["fixed_precision_note"] == "nothing released"
    assert summary["correct_straight_through_rate"] == 12 / 18 and summary["escaped_error_rate"] == 6 / 18
    obs = score.observations(rows, "escaped_error")
    assert sum(o["score"] for o in obs) == 6 and {o["repeat_id"] for o in obs} == {"0", "1", "2"}


def test_frozen_policy_is_hashed_and_refuses_edits():
    dev = tickets([f"c{i}" for i in range(12)])
    frozen = score.freeze(dev)
    sealed = tickets([f"s{i}" for i in range(3)])
    assert score.released(sealed, frozen=frozen) == [True] * 9
    with pytest.raises(ValueError):
        score.released(sealed, frozen={**frozen, "release": False})
    with pytest.raises(ValueError):
        score.released(sealed, frozen=frozen, policies={})


def test_released_precision_interval_is_case_clustered():
    rows = tickets([f"c{i}" for i in range(20)]) + tickets(["w0"], correct=False)
    summary = score.summarize(rows, [r["eligible"] for r in rows])
    interval = summary["observed_precision_interval"]
    assert interval["n_cases"] == 21 and interval["ci_low"] <= summary["observed_precision"] <= interval["ci_high"]


def test_release_flags_must_match_the_tickets():
    """F906: a short, non-boolean or ineligible release vector is refused, never silently zipped."""
    rows = tickets(["c0"], repeats=1) + tickets(["w0"], correct=False, repeats=1)
    for flags in ([True], [True, 1], [True, None]):
        with pytest.raises(ValueError):
            score.summarize(rows, flags)
    with pytest.raises(ValueError):
        score.summarize([{**rows[0], "eligible": False}, rows[1]], [True, False])
    assert score.summarize(rows, [True, True])["observed_precision"] == 0.5
