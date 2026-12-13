"""Prompted advisory intake guideline. Never used as fine-tuning data.

This is an original, fictional workshop guideline. Thresholds are teaching
assumptions, not an insurer's appetite or evidence of insurability. The live
model reads the source submission; reference() reads gold fields only inside
the evaluator. Model output may only add review and cannot clear a rule flag.
"""
from __future__ import annotations

import copy
import json
from decimal import Decimal

from . import rules

REASON_CODES = ["MISSING_INFORMATION", "INCONSISTENT_INFORMATION", "LOSS_HISTORY_SHORT", "LARGE_REQUEST",
                "LARGE_LOSS", "SPECIALIST_LINE", "STANDARD_REVIEW"]
SPECIALIST_LINES = {"cyber", "crop", "professional liability", "ocean marine and cargo", "inland marine"}
OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "recommendation": {"type": "string", "enum": ["request_information", "refer", "manual_review"]},
        "reason_codes": {"type": "array", "items": {"type": "string", "enum": REASON_CODES},
                         "minItems": 1, "uniqueItems": True},
    },
    "required": ["recommendation", "reason_codes"],
    "additionalProperties": False,
}
GUIDELINE_VERSION = "1"
GUIDELINE_FILE = rules.ROOT / "labs/lab03d_claims/appetite-guideline.md"
GUIDELINE = GUIDELINE_FILE.read_text(encoding="utf-8")
SYSTEM_PROMPT = GUIDELINE + "\nJSON schema:\n" + json.dumps(OUTPUT_SCHEMA, separators=(",", ":"))


def request(raw_text: str) -> str:
    """Keep the original document unchanged across model and extraction swaps."""
    if not isinstance(raw_text, str):
        raise TypeError("appetite request requires original document text")
    return raw_text


def reference(fields: dict) -> dict:
    """Deterministic gold evaluator only. Never use this to replace a live model call."""
    missing, inconsistent = rules.completeness(fields, "submission")
    if missing or inconsistent:
        reasons = (["MISSING_INFORMATION"] if missing else []) + (["INCONSISTENT_INFORMATION"] if inconsistent else [])
        return {"recommendation": "request_information", "reason_codes": sorted(reasons)}
    reasons = []
    if int(fields["loss_years_reported"]) < 3:
        reasons.append("LOSS_HISTORY_SHORT")
    if rules.decimal(fields["requested_limit"]) > Decimal("5000000"):
        reasons.append("LARGE_REQUEST")
    if rules.decimal(fields["largest_single_loss"]) > Decimal("100000"):
        reasons.append("LARGE_LOSS")
    if fields["line_of_business"].casefold() in SPECIALIST_LINES:
        reasons.append("SPECIALIST_LINE")
    return {"recommendation": "refer" if reasons else "manual_review",
            "reason_codes": sorted(reasons) if reasons else ["STANDARD_REVIEW"]}


def parse(output: object) -> tuple[dict | None, list[str]]:
    """Strict JSON and closed schema. No markdown salvage or free-text decisions."""
    from jsonschema import Draft202012Validator
    value = output
    if isinstance(output, str):
        try:
            value = json.loads(output)
        except (ValueError, TypeError):
            return None, ["not strict JSON"]
    errors = sorted(e.message for e in Draft202012Validator(OUTPUT_SCHEMA).iter_errors(value))
    if errors:
        return None, errors
    reasons = set(value["reason_codes"])
    allowed = ({"MISSING_INFORMATION", "INCONSISTENT_INFORMATION"} if value["recommendation"] == "request_information"
               else {"STANDARD_REVIEW"} if value["recommendation"] == "manual_review"
               else {"LOSS_HISTORY_SHORT", "LARGE_REQUEST", "LARGE_LOSS", "SPECIALIST_LINE"})
    if not reasons <= allowed:
        return None, ["reason codes conflict with recommendation"]
    return {"recommendation": value["recommendation"], "reason_codes": sorted(reasons)}, []


def evaluate(output: object, gold_fields: dict) -> dict:
    value, errors = parse(output)
    gold = reference(gold_fields)
    return {"valid": value is not None, "correct": value == gold,
            "recommendation_correct": value is not None and value["recommendation"] == gold["recommendation"],
            "prediction": value, "gold": gold, "errors": errors}


def apply(ticket: dict, output: object) -> dict:
    """Append an advisory. Existing flags and exceptions cannot be cleared."""
    result = copy.deepcopy(ticket)
    if result.get("subtask") != "submission":
        return result
    value, errors = parse(output)
    flags = set(result.get("flags", []))
    existing_flags = bool(flags)
    result["appetite_advisory"] = value
    if value is None:
        flags.add("APPETITE_OUTPUT_INVALID")
        result.setdefault("reasons", []).append("appetite output failed validation; human review required")
        result["appetite_errors"] = errors
    else:
        flags.add("APPETITE_HUMAN_REVIEW")
        result.setdefault("reasons", []).append("appetite advisory: " + value["recommendation"])
        if not existing_flags:
            result["queue"] = {"request_information": "submission-information-review", "refer": "submission-specialist-review",
                               "manual_review": "submission-intake-review"}[value["recommendation"]]
    result["flags"] = sorted(flags)
    result["stp"] = False
    result["action"] = rules.ACTION
    return result
