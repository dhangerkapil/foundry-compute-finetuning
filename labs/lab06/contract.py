"""Integration demonstration: mechanics only, no quality claim.

Synthetic proposals, not laws or model measurements. Q157/F908 lead decision
exempts this demonstration from O1 rule 5 / PLAN section 7's full quality pack.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

PIN = "295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6"
MODEL = "openai/gpt-oss-120b"
RENDERER = "gpt_oss_no_sysprompt"
WEIGHTS = {"factual_consistency": .40, "coverage": .30, "relevance": .15,
           "clarity": .10, "concision": .05}


def examples() -> dict[str, list[dict]]:
    """Generate original multi-section fictional proposals and references in code."""
    topics = [
        ("dispute evidence", "payment service desks", "duplicate-charge records", "fraud concerns"),
        ("settlement exceptions", "custody desks", "unmatched instructions", "changed payment details"),
        ("complaint intake", "complaint teams", "repeated notices", "court documents"),
        ("claim intake", "insurance intake desks", "missing loss schedules", "litigation notices"),
        ("transfer investigations", "transfer operations teams", "missing intermediary references", "identity concerns"),
        ("premium adjustments", "policy administration teams", "conflicting effective dates", "coverage disputes"),
    ]
    rows = []
    for index, (topic, actor, records, flag) in enumerate(topics):
        days, retention = 3 + index, 18 + index * 3
        title = f"Fictional proposal {index + 1}: {topic} evidence register"
        text = (
            "DRAFT ONLY. This original workshop proposal is not enacted law or legal advice.\n\n"
            f"Section 1. Scope. Covered {actor} shall maintain an evidence register for {topic}. "
            f"An open case may contain several {records}. Record each source separately and preserve its date, "
            "author role, version and case reference. An absent value must remain UNKNOWN; staff must not infer it "
            "from another customer's record. Personal contact details are excluded from the public register.\n\n"
            f"Section 2. Intake. A reviewer shall acknowledge an eligible case within {days} business days after "
            "the last required source arrives. A receipt for an incomplete packet is not that acknowledgement. "
            "The desk must send a missing-evidence notice within two business days of initial receipt. "
            "Weekend and local holiday days do not count. No acknowledgement decides entitlement or payment.\n\n"
            f"Section 3. Exception. Cases involving {flag} must be referred immediately to a human specialist. "
            "The referral does not suspend an existing legal deadline or authorize money movement. If two "
            "sources conflict, retain both, record the disagreement and mark the relevant field unresolved. "
            "A later corrected source supersedes an earlier value only after the specialist records the reason.\n\n"
            f"Section 4. Retention. Keep the internal evidence and change log for {retention} months after closure. "
            "A documented preservation hold overrides routine deletion until the specialist releases it. "
            "Quarterly aggregate reporting counts unresolved cases separately; a case reopened in the same quarter "
            "counts once in the unique-case total but each reopening appears in the event total.\n\n"
            "Section 5. Commencement. The proposal would apply to new cases from 1 July 2027. Existing cases "
            "remain under the prior desk procedure until closure. There is no appropriation, new penalty, "
            "coverage decision or automated approval authority in this draft.\n\n"
            "Schedule A. A case received Friday with a required document arriving Tuesday starts its "
            "acknowledgement clock on Tuesday, subject to the local holiday calendar. The separate missing-evidence "
            "notice clock starts at initial receipt. Schedule A illustrates section 2 and does not change section 3."
        )
        reference = (
            f"The fictional draft would require {actor} to keep source-level {topic} evidence, preserve conflicts "
            f"and use UNKNOWN for missing values. New cases from 1 July 2027 receive acknowledgement within {days} "
            "business days of the last required source, with a separate two-business-day incomplete-packet notice. "
            f"Refer {flag} immediately to a human without suspending legal deadlines. Retain internal records "
            f"for {retention} months after closure unless a preservation hold applies. Report unique cases and "
            "reopening events separately. Existing cases retain their prior procedure. The proposal authorizes "
            "no payment, automated approval, new penalty or appropriation."
        )
        rows.append({"id": f"proposal-{index + 1:02d}", "title": title, "text": text,
                     "reference_summary": reference})
    return {"train": rows[:4], "validation": rows[4:]}


def manifest() -> dict:
    sets = examples()
    return {"recipe_commit": PIN, "model": MODEL, "renderer": RENDERER,
            "provenance": "Original fictional proposals and references generated by code; not human gold",
            "purpose": "Integration smoke; validation is for checkpoint selection, not independent final evaluation",
            "sets": {k: [r["id"] for r in rows] for k, rows in sets.items()},
            "sha256": {k: hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
                       for k, rows in sets.items()}}


def illustrate_reward(scores: dict, *, eligible: bool = True) -> dict:
    """Explain the pinned rubric with scripted inputs, never measured outputs."""
    if set(scores) != set(WEIGHTS) or any(type(v) is not int or not 0 <= v <= 4 for v in scores.values()):
        raise ValueError("Exactly five integer rubric scores from 0 to 4 are required")
    raw = sum(scores[k] / 4 * weight for k, weight in WEIGHTS.items())
    capped = min(raw, .5) if scores["factual_consistency"] < 2 else raw
    return {"raw_weighted": raw, "after_factuality_cap": capped,
            "eligible_reward": capped if eligible else 0.0, "kind": "scripted rubric fixture"}


def select_checkpoint(points: list[dict], expected_ids: list[str]) -> dict:
    """Complete fixed validation only; an equal score keeps the earlier checkpoint."""
    if not points or len(set(expected_ids)) != len(expected_ids) or not expected_ids:
        raise ValueError("Need validation points and unique expected IDs")
    import math
    for point in points:
        rows = point["rows"]
        if len(rows) != len(expected_ids) or {r["id"] for r in rows} != set(expected_ids):
            raise ValueError("Partial or duplicate validation is not a selection point")
        if any(isinstance(r["reward"], bool) or not math.isfinite(r["reward"]) or not 0 <= r["reward"] <= 1 for r in rows):
            raise ValueError("Invalid validation reward")
    best = max(points, key=lambda p: sum(r["reward"] for r in p["rows"]) / len(expected_ids))
    return {"step": best["step"], "checkpoint": best["checkpoint"],
            "mean_validation_reward": sum(r["reward"] for r in best["rows"]) / len(expected_ids),
            "qualification": "Selected on validation; independent quality improvement is UNMEASURED"}


def read_evidence(path: str | Path) -> dict:
    """Read a saved receipt; never turn missing evidence into a zero score."""
    return json.loads(Path(path).read_text(encoding="utf-8"))
