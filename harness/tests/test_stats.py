import math

import pytest

from fsi_ft.stats import mcnemar, paired_bootstrap, paired_bootstrap_metric


def test_identical_pairs_have_exactly_zero_interval():
    result = paired_bootstrap([0, 1, 1, 0], [0, 1, 1, 0], n_resamples=250)
    assert result["difference"] == result["ci_low"] == result["ci_high"] == 0
    assert not result["significant"]
    assert result["conclusion"] == "no significant difference"


def test_pairing_preserves_constant_effect_despite_large_item_variance():
    base = [1, 100, -1000, 4000, 50]
    result = paired_bootstrap(base, [value + 2 for value in base], n_resamples=250)
    assert result["difference"] == pytest.approx(2)
    assert result["ci_low"] == pytest.approx(2)
    assert result["ci_high"] == pytest.approx(2)
    assert result["conclusion"] == "improvement"


def test_bootstrap_is_reproducible_and_can_declare_regression():
    first = paired_bootstrap([1] * 15, [0] * 15, seed=7, n_resamples=100)
    assert first == paired_bootstrap([1] * 15, [0] * 15, seed=7, n_resamples=100)
    assert first["conclusion"] == "regression"
    assert paired_bootstrap([1] * 15, [0] * 15, higher_is_better=False, n_resamples=100)["conclusion"] == "improvement"


def test_nonlinear_metric_is_recomputed_on_matched_gold_samples():
    gold = ["A", "B", "B", "A"]
    base = ["B", "A", "A", "B"]
    tuned = list(gold)

    def accuracy(labels, predictions):
        return sum(a == b for a, b in zip(labels, predictions)) / len(labels)

    result = paired_bootstrap_metric(gold, base, tuned, accuracy, n_resamples=100)
    assert result["difference"] == result["ci_low"] == result["ci_high"] == 1


@pytest.mark.parametrize("base,tuned", [([], []), ([1], [1, 0]), ([math.nan], [1]), ([1], [math.inf])])
def test_invalid_samples_are_rejected(base, tuned):
    with pytest.raises(ValueError):
        paired_bootstrap(base, tuned)


@pytest.mark.parametrize("kwargs", [{"confidence": 1}, {"confidence": 0}, {"n_resamples": 0}, {"n_resamples": True}])
def test_invalid_bootstrap_controls_are_rejected(kwargs):
    with pytest.raises(ValueError):
        paired_bootstrap([0], [1], **kwargs)


def test_mcnemar_exact_known_tail_and_no_discordance():
    result = mcnemar([0] * 10, [1] * 10)
    assert result["p_value"] == pytest.approx(2 / 1024)
    assert result["base_only_correct"] == 0
    assert result["tuned_only_correct"] == result["discordant"] == 10
    assert mcnemar([0, 1], [0, 1])["p_value"] == 1
    assert mcnemar([0, 1], [1, 0])["p_value"] == 1


def test_mcnemar_is_symmetric_and_stable_for_large_samples():
    base = [0] * 20 + [1] * 3
    tuned = [1] * 20 + [0] * 3
    assert mcnemar(base, tuned)["p_value"] == mcnemar(tuned, base)["p_value"]
    assert 0 <= mcnemar([0] * 2000, [1] * 2000)["p_value"] <= 1


def test_mcnemar_rejects_nonbinary_inputs():
    with pytest.raises(ValueError):
        mcnemar(["yes"], [1])
    with pytest.raises(ValueError):
        mcnemar([2], [0])
