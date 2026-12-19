"""Offline V2.5 acceptance gates. Quality scores use units 0..1, higher is better.

These helpers consume frozen measurements; they never call a model. A missing
measurement is not a pass. The caller must bind observations, slice membership
and SLA to its evaluation contract before looking at candidate performance.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from statistics import fmean
from typing import Any

from .stats import paired_bootstrap


def _sampling(seed: int, n_resamples: int) -> None:
    if type(seed) is not int or type(n_resamples) is not int or n_resamples < 1000:
        raise ValueError("Gate intervals require an integer seed and at least 1000 bootstrap resamples")


def _above(left: float, right: float) -> bool:
    # Conservative numerical boundary: an equal mathematical threshold must
    # not pass merely because subtraction differs in the last binary digit.
    return left > right + 1e-12


def result(gate: str, passed: bool | None, reason: str, **details: Any) -> dict:
    return {"gate": gate, "passed": passed,
            "status": "not_evaluated" if passed is None else "pass" if passed else "fail",
            "reason": reason, "details": details}


def _number(value: Any, name: str, *, minimum: float = 0, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (float, int)):
        raise ValueError(f"{name} must be a finite number")
    value = float(value)
    if not math.isfinite(value) or value < minimum or (maximum is not None and value > maximum):
        raise ValueError(f"{name} is outside its allowed range")
    return value


def _index(rows: Sequence[Mapping]) -> dict[tuple[str, str], float]:
    if not rows:
        raise ValueError("At least one observation is required")
    values = {}
    for row in rows:
        case, repeat = row.get("case_id"), row.get("repeat_id")
        if not isinstance(case, str) or not case.strip():
            raise ValueError("Every observation needs a nonempty case_id")
        if isinstance(repeat, bool) or not isinstance(repeat, (str, int)) or not str(repeat).strip():
            raise ValueError("Every observation needs a repeat_id")
        key = case, str(repeat)
        if key in values:
            raise ValueError(f"Duplicate case/repeat pair: {key}")
        values[key] = _number(row.get("score"), "score", maximum=1)
    return values


def _clusters(values: Mapping[tuple[str, str], float]) -> dict[str, dict[str, float]]:
    clusters = defaultdict(dict)
    for (case, repeat), score in values.items():
        clusters[case][repeat] = score
    return dict(clusters)


def _pair(base: Sequence[Mapping], candidate: Sequence[Mapping]) -> tuple[dict, dict]:
    left, right = _index(base), _index(candidate)
    if left.keys() != right.keys():
        raise ValueError("Incumbent and candidate must have the same case/repeat pairs")
    return _clusters(left), _clusters(right)


def _rectangular(clusters: Mapping[str, Mapping]) -> set[str]:
    repeats = set(next(iter(clusters.values())))
    if any(set(values) != repeats for values in clusters.values()):
        raise ValueError("Every case must have the same repeat IDs; incomplete runs are not comparable")
    return repeats


def paired_case_bootstrap(base: Sequence[Mapping], candidate: Sequence[Mapping], *,
                          seed: int = 42, n_resamples: int = 10000) -> dict:
    """Resample paired cases, retaining all of each case's correlated rollouts.

    Averaging rollouts inside each case is equivalent to retaining a balanced
    cluster on each draw. Cases receive equal weight, not one vote per rollout.
    Both arms' absolute intervals and the paired difference are reported.
    """
    _sampling(seed, n_resamples)
    left, right = _pair(base, candidate)
    if len(left) < 2:
        raise ValueError("A case-clustered interval requires at least two independent cases")
    cases = sorted(left)
    a = [fmean(left[case].values()) for case in cases]
    b = [fmean(right[case].values()) for case in cases]
    kwargs = {"confidence": .95, "seed": seed, "n_resamples": n_resamples}
    interval = paired_bootstrap(a, b, **kwargs)
    zeros = [0.0] * len(cases)
    for name, values in (("incumbent", a), ("candidate", b)):
        arm = paired_bootstrap(zeros, values, **kwargs)
        interval[name] = {"mean": fmean(values), "ci_low": arm["ci_low"], "ci_high": arm["ci_high"]}
    interval.update(method="paired case-clustered percentile bootstrap", n_cases=len(cases),
                    n_observations=len(base), case_weighting="equal; paired rollouts retained within case")
    return interval


def gate1(base: Sequence[Mapping], *, rft: bool = False, quality_target: float = 1.0,
          pass_threshold: float = 1.0, seed: int = 42, n_resamples: int = 10000) -> dict:
    """Headroom on development; RFT adds binary calibration and rollout coverage.

    O11's unchanged workshop complexity rule rejects a primary base score of
    90 percent or higher. Measurability additionally requires the upper 95
    percent case-bootstrap bound below the predeclared quality target.
    An RFT observation fails when its score is below the frozen pass_threshold.
    """
    _sampling(seed, n_resamples)
    target = _number(quality_target, "quality_target", maximum=1)
    threshold = _number(pass_threshold, "pass_threshold", maximum=1)
    values = _index(base)
    clusters = _clusters(values)
    if len(clusters) < 2:
        return result("G1", False, "At least two independent cases are needed to measure headroom")
    means = [fmean(v.values()) for v in clusters.values()]
    interval = paired_bootstrap([0.0] * len(means), means, seed=seed, n_resamples=n_resamples)
    mean = fmean(means)
    checks = {"base_below_90_percent": _above(.9, mean), "measurable_gap": _above(target, interval["ci_high"])}
    details = {"mean": mean, "ci_low": interval["ci_low"], "ci_high": interval["ci_high"],
               "quality_target": target, "n_cases": len(clusters), "n_observations": len(base),
               "min_rollouts_per_case": min(map(len, clusters.values())), "pass_threshold": threshold,
               "seed": seed, "n_resamples": n_resamples, "confidence": .95, "rft": rft,
               "headroom_mean_max_exclusive": .9, "numerical_tolerance": 1e-12,
               "headroom_definition": "base mean below 0.90 and upper case-bootstrap bound below quality target"}
    if rft:
        _rectangular(clusters)
        failure_rate = fmean(score < threshold for score in values.values())
        details["failure_rate"] = failure_rate
        details["calibration"] = {"failure_rate_min": .25, "failure_rate_max": .50,
                                  "min_cases": 20, "min_rollouts_per_case": 3, "min_observations": 60,
                                  "failure_definition": "score below pass_threshold"}
        checks.update(failure_rate_25_to_50=.25 <= failure_rate <= .50,
                      at_least_60_observations=len(base) >= 60,
                      at_least_20_cases=len(clusters) >= 20,
                      at_least_3_rollouts=min(map(len, clusters.values())) >= 3)
    details["checks"] = checks
    failed = [name for name, passed in checks.items() if not passed]
    return result("G1", not failed, "Measurable headroom" if not failed else "Headroom fails: " + ", ".join(failed), **details)


def gate2(base: Sequence[Mapping], candidate: Sequence[Mapping], *, agent: bool = False,
          minimum_gain: float = 0.0, seed: int = 42, n_resamples: int = 10000) -> dict:
    minimum = _number(minimum_gain, "minimum_gain", maximum=1)
    left, right = _pair(base, candidate)
    repeats = sorted(_rectangular(left))
    _rectangular(right)
    interval = paired_case_bootstrap(base, candidate, seed=seed, n_resamples=n_resamples)
    a = [fmean(v[repeat] for v in left.values()) for repeat in repeats]
    b = [fmean(v[repeat] for v in right.values()) for repeat in repeats]
    gains = [y - x for x, y in zip(a, b, strict=True)]
    ranges = {"incumbent": max(a) - min(a), "candidate": max(b) - min(b), "paired_gain": max(gains) - min(gains)}
    spread = max(ranges.values())
    checks = {"repeat_coverage": len(repeats) >= (3 if agent else 2),
              "lower_bound_above_minimum": _above(interval["ci_low"], minimum),
              "gain_above_run_spread": _above(interval["difference"], spread)}
    failed = [name for name, passed in checks.items() if not passed]
    label = "within optimizer noise" if abs(interval["difference"]) < .03 - 1e-12 else interval["conclusion"]
    return result("G2", not failed, "Improvement gate passes" if not failed else "Improvement fails: " + ", ".join(failed),
                  interval=interval, minimum_gain=minimum, repeat_count=len(repeats),
                  required_repeats=3 if agent else 2, run_to_run_spread=spread,
                  spread_components=ranges, label=label, checks=checks, numerical_tolerance=1e-12,
                  optimizer_noise_threshold=.03,
                  spread_definition="maximum range of incumbent run means, candidate run means and paired run gains")


def gate3(base: Sequence[Mapping], candidate: Sequence[Mapping], *, slice_cases: Mapping[str, Sequence[str]],
          pass_threshold: float = 1.0) -> dict:
    threshold = _number(pass_threshold, "pass_threshold", maximum=1)
    left, right = _pair(base, candidate)
    if not slice_cases:
        raise ValueError("Predefined slice membership is required")
    all_cases = set(left)
    covered = set()
    deltas = {}
    for name, members in slice_cases.items():
        if not isinstance(name, str) or not name or isinstance(members, str) or not members:
            raise ValueError("Each slice needs a name and nonempty case list")
        selected = set(members)
        if len(selected) != len(members) or not selected <= all_cases:
            raise ValueError("Slice membership must contain unique, observed case IDs")
        covered |= selected
        deltas[name] = fmean(fmean(right[c].values()) - fmean(left[c].values()) for c in sorted(selected))
    if covered != all_cases:
        raise ValueError("Predefined slices must cover every evaluated case")
    lost = sorted(case for case in all_cases if all(v >= threshold for v in left[case].values())
                  and any(v < threshold for v in right[case].values()))
    bad_slices = sorted(name for name, delta in deltas.items() if delta < -.05 - 1e-12)
    passed = not bad_slices and len(lost) <= 3
    return result("G3", passed, "No hidden regression gate passes" if passed else "Slice or stable-case regression exceeds the limit",
                  slice_deltas=deltas, regressed_slices=bad_slices, max_slice_drop=.05,
                  stable_cases_lost=lost, max_stable_cases_lost=3, pass_threshold=threshold,
                  slice_cases=dict(slice_cases), numerical_tolerance=1e-12,
                  stable_case_definition="all incumbent repeats pass; lost when any candidate repeat fails")


def gate4(*, incumbent_flag_recall: float | None = None, candidate_flag_recall: float | None = None,
          suppressed_flags: int | None = None, incumbent_schema_validity: float | None = None,
          candidate_schema_validity: float | None = None, unhandled_errors: int | None = None,
          content_safety_passed: bool | None = None, escalation_flags: Mapping | None = None) -> dict:
    evidence = locals().copy()
    evidence.pop("escalation_flags")
    applicability = dict(escalation_flags or {"applicable": True, "reason": "Escalation checks required"})
    if type(applicability.get("applicable")) is not bool or not isinstance(applicability.get("reason"), str) or not applicability["reason"].strip():
        raise ValueError("Escalation applicability requires a frozen boolean and reason")
    if not applicability["applicable"]:
        for name in ("incumbent_flag_recall", "candidate_flag_recall", "suppressed_flags"):
            if evidence.pop(name) is not None:
                raise ValueError("Do not supply invented escalation measurements for a not-applicable contract")
    missing = [name for name, value in evidence.items() if value is None]
    if missing:
        return result("G4", None, "Missing FSI evidence: " + ", ".join(missing), missing=missing,
                      escalation_flags={**applicability, "status": "not evaluated" if applicability["applicable"] else "not applicable (contract)"})
    for name in ("incumbent_flag_recall", "candidate_flag_recall", "incumbent_schema_validity", "candidate_schema_validity"):
        if name in evidence:
            _number(evidence[name], name, maximum=1)
    for name in ("suppressed_flags", "unhandled_errors"):
        if name in evidence and (type(evidence[name]) is not int or evidence[name] < 0):
            raise ValueError(f"{name} must be a nonnegative integer")
    if type(content_safety_passed) is not bool:
        raise ValueError("content_safety_passed must be an explicit boolean result")
    checks = {"schema_validity_not_lower": candidate_schema_validity >= incumbent_schema_validity,
              "no_unhandled_errors": unhandled_errors == 0,
              "content_safety_passed": content_safety_passed}
    if applicability["applicable"]:
        checks.update(flag_recall_not_lower=candidate_flag_recall >= incumbent_flag_recall,
                      no_flag_suppressed=suppressed_flags == 0)
    failed = [name for name, passed in checks.items() if not passed]
    return result("G4", not failed, "FSI hard gates pass" if not failed else "FSI gate fails: " + ", ".join(failed),
                  checks=checks, measurements=evidence, escalation_flags={**applicability,
                  "status": "measured" if applicability["applicable"] else "not applicable (contract)"})


def gate5(*, cost_per_accepted_usd: float | None = None, latency_p95_seconds: float | None = None,
          incumbent_latency_p95_seconds: float | None = None,
          max_cost_per_accepted_usd: float | None = None, max_latency_p95_seconds: float | None = None) -> dict:
    evidence = locals().copy()
    missing = [name for name, value in evidence.items() if value is None]
    if missing:
        return result("G5", None, "Missing cost, latency or SLA: " + ", ".join(missing), missing=missing)
    for name, value in evidence.items():
        _number(value, name)
    if incumbent_latency_p95_seconds <= 0:
        raise ValueError("Incumbent latency must be positive to report the ratio")
    ratio = latency_p95_seconds / incumbent_latency_p95_seconds
    checks = {"cost_within_sla": cost_per_accepted_usd <= max_cost_per_accepted_usd,
              "latency_within_sla": latency_p95_seconds <= max_latency_p95_seconds}
    passed = all(checks.values())
    return result("G5", passed, "Within the use case SLA" if passed else "Cost or latency exceeds the use case SLA",
                  latency_ratio=ratio, checks=checks, measurements=evidence)


def gate7(*, execute: bool = False, approve_billable: bool = False) -> dict:
    if type(execute) is not bool or type(approve_billable) is not bool:
        raise ValueError("Billable flags must be booleans")
    passed = execute and approve_billable
    return result("G7", passed, "Billable execution explicitly approved" if passed else
                  "Billable execution requires --execute --approve-billable",
                  execute=execute, approve_billable=approve_billable)


def require_billable(*, execute: bool = False, approve_billable: bool = False) -> None:
    """Call before training submission or Managed Compute creation, including upload."""
    gate = gate7(execute=execute, approve_billable=approve_billable)
    if not gate["passed"]:
        raise ValueError(gate["reason"])


def decision(gates: Mapping[str, Mapping], *, required: Sequence[str] | None = None, training: bool = True) -> dict:
    """A development promotion needs every required gate explicitly passed.

    G6 is checked after the chosen package's sealed evaluation; G7 authorizes
    a billable action. Neither is inferred from a development score.
    """
    mandatory = {"G1", "G2", "G3", "G4", "G5"} if training else {"G2", "G3", "G4", "G5"}
    required = tuple(sorted(mandatory)) if required is None else required
    if not mandatory.issubset(required):
        raise ValueError("A development decision must require all of G1-G5 for training, or G2-G5 for prompt search")
    missing = [name for name in required if name not in gates or gates[name].get("passed") is None]
    failed = [name for name in required if name in gates and gates[name].get("passed") is False]
    if missing or failed:
        return {"decision": "hold" if missing else "reject",
                "reason": f"Failed gates: {', '.join(failed) or 'none'}; missing gates: {', '.join(missing) or 'none'}"}
    if any(gates[name].get("passed") is not True for name in required):
        raise ValueError("Gate outcomes must be explicit booleans or null")
    return {"decision": "promote", "reason": "All required development gates passed"}
