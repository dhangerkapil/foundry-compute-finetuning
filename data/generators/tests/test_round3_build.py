"""Round-3 build checks: the noise and layout balance test (lead answer Q67)."""
from __future__ import annotations

import random

from fsi_data.round3.build import balance


def _rows(share_by_class: dict[str, float], per_class: int = 100, seed: int = 7,
          op: str = "quoted_thread") -> list[dict]:
    rng = random.Random(seed)
    rows = []
    for cls, share in share_by_class.items():
        hits = round(share * per_class)
        flags = [True] * hits + [False] * (per_class - hits)
        rng.shuffle(flags)
        for f in flags:
            rows.append({"subtask": "complaint",
                         "meta": {"gold_class": cls, "layout": "email", "noise_ops": [op] if f else []}})
    return rows


CLASSES = ["poor_service", "fees_charged", "billing_error", "servicing_delay",
           "account_closure", "collection_contact", "credit_reporting_error", "unauthorized_transaction"]


def test_planted_leak_only_in_one_class_fails():
    shares = {c: 0.0 for c in CLASSES}
    shares["poor_service"] = 0.9
    problems = balance(_rows(shares))
    assert any("noise:quoted_thread" in p and "poor_service" in p for p in problems)


def test_planted_share_gap_of_a_quarter_fails():
    shares = {c: 0.30 for c in CLASSES}
    shares["poor_service"] = 0.60
    problems = balance(_rows(shares))
    assert any("noise:quoted_thread" in p and "poor_service" in p for p in problems)


def test_chance_sized_gap_passes():
    # 0.53 against about 0.36, n = 70: the flag seen in the 1.7.0 b-extract build (Q67)
    shares = {c: 0.33 for c in CLASSES}
    shares["poor_service"] = 0.53
    problems = balance(_rows(shares, per_class=70))
    assert not any("poor_service" in p for p in problems)
