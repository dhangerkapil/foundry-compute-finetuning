"""Release policy and end-to-end metrics for the Lab 3 workflow agents.

A ticket is one rollout of one case. A ticket is *eligible* when the rules
mark it straight-through, the orchestrator did not send it to review and no
escalation flag is set. The release policy makes one decision per package:
release the eligible tickets, or release nothing ("not judged").

- **Floor and target.** Release when, in the calibration pool, eligible
  tickets reach precision 0.95 with at least 20 eligible tickets from at
  least 10 distinct cases. Twenty is the smallest count at which one wrong
  ticket still meets 0.95 (19 of 20); ten distinct cases stop a few cases'
  rollouts from carrying the decision.
- **Development: five-fold cross-fitting.** Cases get fixed folds before any
  run (``assign_folds``: SHA-256 of the case id within each family,
  round-robin). Fold k's decision is calibrated on the other folds only, so
  no case's own label decides its release.
- **Sealed final (G6).** ``freeze`` calibrates once on all of development and
  hashes the decision before the sealed job; ``apply`` uses it unchanged.

``summarize`` reports coverage (released over all tickets), the observed
precision of released tickets with a case-clustered 95% interval, and
whether that precision met 0.95. Coverage counts as the straight-through
rate at fixed precision only when the target was met; otherwise the report
says "target missed". It also reports the correct straight-through rate and
the escaped-error rate, which are defined whatever the policy decides, so a
rung that releases nothing still shows whether it moved.

Rows are plain dicts: ``case_id``, ``repeat_id``, ``family``, ``eligible``,
``correct`` (the ticket equals the gold ticket), ``gold_flags`` and
``predicted_flags``. Ticket correctness against gold is computed by the
caller from the reviewed gold sidecar; this module never sees gold tickets.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import random

from fsi_ft.evaluate import canonical_hash

TARGET = 0.95
MIN_TICKETS = 20
MIN_CASES = 10
FOLDS = 5


def assign_folds(families: dict[str, str], k: int = FOLDS) -> dict[str, int]:
    """Fixed folds: within each family, cases sorted by SHA-256 of their id, dealt round-robin."""
    by_family = defaultdict(list)
    for case_id, family in families.items():
        by_family[family].append(case_id)
    folds = {}
    for family in sorted(by_family):
        ordered = sorted(by_family[family], key=lambda c: hashlib.sha256(c.encode("utf-8")).hexdigest())
        folds.update({case_id: i % k for i, case_id in enumerate(ordered)})
    return folds


def _check(rows):
    keys = [(r["case_id"], str(r["repeat_id"])) for r in rows]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate case/repeat ticket")
    if any(type(r["eligible"]) is not bool or type(r["correct"]) is not bool for r in rows):
        raise ValueError("eligible and correct must be explicit booleans")


def _check_flags(rows, flags):
    """One explicit boolean release flag per ticket, or the metrics would silently drop tickets."""
    if len(flags) != len(rows) or any(type(flag) is not bool for flag in flags):
        raise ValueError("Release flags must be one explicit boolean per ticket")
    if any(flag and not r["eligible"] for r, flag in zip(rows, flags)):
        raise ValueError("Only eligible tickets can be released")


def calibrate(rows: list[dict]) -> dict:
    """One release decision from a labelled calibration pool."""
    _check(rows)
    eligible = [r for r in rows if r["eligible"]]
    correct = sum(r["correct"] for r in eligible)
    cases = len({r["case_id"] for r in eligible})
    precision = correct / len(eligible) if eligible else None
    floor_met = len(eligible) >= MIN_TICKETS and cases >= MIN_CASES
    return {"pool_tickets": len(rows), "pool_cases": len({r["case_id"] for r in rows}),
            "eligible_tickets": len(eligible), "eligible_cases": cases, "correct_eligible_tickets": correct,
            "precision": precision, "target": TARGET, "min_tickets": MIN_TICKETS, "min_cases": MIN_CASES,
            "floor_met": floor_met, "release": bool(floor_met and precision >= TARGET)}


def cross_fit(rows: list[dict], folds: dict[str, int]) -> dict[int, dict]:
    """Fold k's decision, calibrated on every other fold."""
    _check(rows)
    if any(r["case_id"] not in folds for r in rows):
        raise ValueError("Every case needs a fold assigned before the run")
    return {k: calibrate([r for r in rows if folds[r["case_id"]] != k]) for k in sorted(set(folds.values()))}


def freeze(rows: list[dict]) -> dict:
    """The sealed-final decision: calibrated on all of development, hashed before the sealed job."""
    policy = {**calibrate(rows), "calibration": "development, all folds", "rows_sha256": canonical_hash(rows)}
    return {**policy, "policy_sha256": canonical_hash(policy)}


def released(rows: list[dict], *, folds: dict[str, int] | None = None, policies: dict[int, dict] | None = None,
             frozen: dict | None = None) -> list[bool]:
    """Apply cross-fitted fold decisions (development) or one frozen decision (sealed)."""
    if (frozen is None) == (policies is None):
        raise ValueError("Pass cross-fitted fold policies or one frozen policy")
    if frozen is not None:
        if frozen.get("policy_sha256") != canonical_hash({k: v for k, v in frozen.items() if k != "policy_sha256"}):
            raise ValueError("Frozen policy changed after it was hashed")
        return [frozen["release"] and r["eligible"] for r in rows]
    return [policies[folds[r["case_id"]]]["release"] and r["eligible"] for r in rows]


def _clustered_ratio(rows, flags, *, seed=42, n_resamples=2000):
    """Case-clustered percentile interval for correct released tickets over released tickets."""
    _check_flags(rows, flags)
    by_case = defaultdict(lambda: [0, 0])
    for r, flag in zip(rows, flags):
        if flag:
            by_case[r["case_id"]][0] += r["correct"]
            by_case[r["case_id"]][1] += 1
    cases = sorted(by_case)
    if len(cases) < 2:
        return None
    rng, draws = random.Random(seed), []
    for _ in range(n_resamples):
        sample = [by_case[cases[rng.randrange(len(cases))]] for _ in cases]
        draws.append(sum(c for c, _ in sample) / sum(n for _, n in sample))
    draws.sort()
    return {"ci_low": draws[int(0.025 * (n_resamples - 1))], "ci_high": draws[int(0.975 * (n_resamples - 1))],
            "method": "case-clustered percentile bootstrap", "n_cases": len(cases)}


def summarize(rows: list[dict], flags: list[bool]) -> dict:
    """End-to-end metrics under the policy, plus the rates that are always defined."""
    _check(rows)
    _check_flags(rows, flags)
    n = len(rows)
    out = [r for r, flag in zip(rows, flags) if flag]
    correct = sum(r["correct"] for r in out)
    precision = correct / len(out) if out else None
    met = precision is not None and precision >= TARGET
    gold = sum(len(r.get("gold_flags", [])) for r in rows)
    hits = sum(len(set(r.get("gold_flags", [])) & set(r.get("predicted_flags", []))) for r in rows)
    return {"tickets": n, "cases": len({r["case_id"] for r in rows}), "released_tickets": len(out),
            "coverage": len(out) / n, "observed_precision": precision,
            "observed_precision_interval": _clustered_ratio(rows, flags), "target": TARGET,
            "observed_target_met": met if out else None,
            "straight_through_at_fixed_precision": len(out) / n if met else None,
            "fixed_precision_note": ("target met" if met else "target missed" if out else "nothing released"),
            "correct_straight_through_rate": sum(r["eligible"] and r["correct"] for r in rows) / n,
            "escaped_error_rate": sum(r["eligible"] and not r["correct"] for r in rows) / n,
            "flag_recall": hits / gold if gold else None}


def observations(rows: list[dict], metric: str) -> list[dict]:
    """Per-ticket observations for fsi_ft.gates: correct_straight_through or escaped_error."""
    score = {"correct_straight_through": lambda r: r["eligible"] and r["correct"],
             "escaped_error": lambda r: r["eligible"] and not r["correct"]}[metric]
    return [{"case_id": r["case_id"], "repeat_id": str(r["repeat_id"]), "score": float(score(r))} for r in rows]
