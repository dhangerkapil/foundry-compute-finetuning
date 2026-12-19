"""Paired statistical comparisons with deterministic, dependency-free sampling."""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from statistics import fmean
from typing import Any


def _validate_lengths(*values: Sequence[Any]) -> int:
    if not values or not len(values[0]):
        raise ValueError("At least one paired observation is required")
    n = len(values[0])
    if any(len(value) != n for value in values):
        raise ValueError("Paired observations must have equal lengths")
    return n


def _quantile(sorted_values: list[float], probability: float) -> float:
    position = (len(sorted_values) - 1) * probability
    left = math.floor(position)
    right = math.ceil(position)
    return sorted_values[left] + (sorted_values[right] - sorted_values[left]) * (position - left)


def _finite(value: Any) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Metrics must be finite for every bootstrap sample")
    return result


def _bootstrap(
    n: int, statistic: Callable[[list[int]], float], *, confidence: float,
    n_resamples: int, seed: int, higher_is_better: bool,
) -> dict[str, Any]:
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between 0 and 1")
    if type(n_resamples) is not int or n_resamples < 1:
        raise ValueError("n_resamples must be a positive integer")
    rng = random.Random(seed)
    difference = _finite(statistic(list(range(n))))
    draws = sorted(_finite(statistic(rng.choices(range(n), k=n))) for _ in range(n_resamples))
    alpha = (1.0 - confidence) / 2
    low, high = _quantile(draws, alpha), _quantile(draws, 1 - alpha)
    significant = low > 0 or high < 0
    improvement = low > 0 if higher_is_better else high < 0
    conclusion = "improvement" if significant and improvement else "regression" if significant else "no significant difference"
    return {
        "difference": difference, "ci_low": low, "ci_high": high,
        "delta": difference, "low": low, "high": high,
        "n": n, "confidence": confidence, "n_resamples": n_resamples, "seed": seed,
        "method": "paired percentile bootstrap", "significant": significant,
        "higher_is_better": higher_is_better, "conclusion": conclusion,
    }


def paired_bootstrap(
    base: Sequence[Any], tuned: Sequence[Any], *,
    metric: Callable[[Sequence[Any]], float] | None = None,
    confidence: float = 0.95, n_resamples: int = 2000, seed: int = 42,
    higher_is_better: bool = True,
) -> dict[str, Any]:
    """CI for tuned minus base, resampling the same item indices for both.

    The default metric is a mean, suitable for correctness/pass@1 vectors.
    Supply a function of a sample for other per-item summary statistics.
    This percentile interval assumes independent items; use group-level
    sampling outside this helper for correlated documents or templates.
    """
    n = _validate_lengths(base, tuned)
    selected_metric = metric or fmean

    def statistic(indices: list[int]) -> float:
        return _finite(selected_metric([tuned[i] for i in indices])) - _finite(selected_metric([base[i] for i in indices]))

    return _bootstrap(n, statistic, confidence=confidence, n_resamples=n_resamples, seed=seed, higher_is_better=higher_is_better)


def paired_bootstrap_metric(
    gold: Sequence[Any], base: Sequence[Any], tuned: Sequence[Any],
    metric: Callable[[Sequence[Any], Sequence[Any]], float], *,
    confidence: float = 0.95, n_resamples: int = 2000, seed: int = 42,
    higher_is_better: bool = True,
) -> dict[str, Any]:
    """Paired CI for a nonlinear metric, recomputed against gold each draw.

    For macro-F1, close over the complete, frozen class set in metric so its
    denominator stays fixed when a resample happens to omit a class.
    """
    n = _validate_lengths(gold, base, tuned)

    def statistic(indices: list[int]) -> float:
        sampled_gold = [gold[i] for i in indices]
        return _finite(metric(sampled_gold, [tuned[i] for i in indices])) - _finite(metric(sampled_gold, [base[i] for i in indices]))

    return _bootstrap(n, statistic, confidence=confidence, n_resamples=n_resamples, seed=seed, higher_is_better=higher_is_better)


def mcnemar(base_correct: Sequence[bool | int], tuned_correct: Sequence[bool | int]) -> dict[str, Any]:
    """Exact two-sided McNemar binomial test of discordant correctness pairs.

    With no discordance p=1. This test does not measure the size of the effect;
    report the paired difference and interval alongside it.
    """
    n = _validate_lengths(base_correct, tuned_correct)
    if any(type(value) not in {bool, int} or value not in (0, 1) for seq in (base_correct, tuned_correct) for value in seq):
        raise ValueError("McNemar inputs must be boolean correctness or integers 0/1")
    base_only = sum(bool(a) and not bool(b) for a, b in zip(base_correct, tuned_correct, strict=True))
    tuned_only = sum(bool(b) and not bool(a) for a, b in zip(base_correct, tuned_correct, strict=True))
    discordant = base_only + tuned_only
    if discordant == 0:
        p_value = 1.0
    else:
        # Integer arithmetic avoids loss of precision from underflow in 2**-n.
        numerator = 2 * sum(math.comb(discordant, k) for k in range(min(base_only, tuned_only) + 1))
        p_value = min(1.0, numerator / (1 << discordant))
    return {"n": n, "base_only_correct": base_only, "tuned_only_correct": tuned_only,
            "discordant": discordant, "p_value": p_value, "method": "exact two-sided McNemar"}
