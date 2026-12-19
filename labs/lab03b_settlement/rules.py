"""Lab 3B deterministic rules: compare the status message with the expected settlement
instructions, then route by break reason.

The expected instructions (place of settlement, counterparty BIC and quantity) come from
the firm's own trade and SSI records at ingest, not from the model. The rules never amend
an instruction, cancel a trade or move cash or securities: a ticket only proposes an
investigation for the owning desk.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAXONOMY_FILE = ROOT / "data/taxonomies/settlement_break_reasons.json"
TAXONOMY = json.loads(TAXONOMY_FILE.read_text(encoding="utf-8"))
BY_CODE = {label["code"]: label for label in TAXONOMY["labels"]}
UNKNOWN = "UNKNOWN"

# Which break reasons explain a difference in each compared field (same sets as the generator).
COMPARISONS = {
    "place_of_settlement": ("expected_pset", "PSET_MISMATCH", ("SBR-SSI-03",)),
    "counterparty_bic": ("expected_counterparty_bic", "COUNTERPARTY_MISMATCH", ("SBR-SSI-01", "SBR-SSI-02", "SBR-STA-02")),
    "quantity": ("expected_quantity", "QUANTITY_MISMATCH", ("SBR-TDM-01",)),
}
CRITICAL_FIELDS = ("sender_reference", "isin", "quantity", "counterparty_bic", "place_of_settlement",
                   "status", "settlement_date")
ESCALATE = {"SBR-CAH-03": "LEGAL_OR_REGULATORY_HOLD"}  # always a person, with Compliance informed
# The same hold read from the extracted reason text, so a wrong code cannot clear it. Broad on
# purpose: a false alarm costs a review, a missed hold does not.
HOLD_WORDS = re.compile(r"court|sanction|legal|regulator|compliance|garnish|seiz", re.IGNORECASE)


def system_data(case: dict) -> dict:
    meta = case["meta"]
    return {k: meta.get(k, UNKNOWN) for k in ("expected_pset", "expected_counterparty_bic", "expected_quantity", "market")}


def compare_fields(fields: dict, system: dict) -> tuple[list[str], list[str]]:
    """Return (differences, missing fields). An unknown field is missing, never a match."""
    differences, missing = [], []
    for field, (expected_key, finding, _) in COMPARISONS.items():
        value, expected = fields.get(field), system.get(expected_key)
        if value in (None, UNKNOWN) or expected in (None, UNKNOWN):
            missing.append(field)
        elif str(value) != str(expected):
            differences.append(finding)
    return sorted(differences), missing


def build_ticket(fields: dict | None, code: str | None, system: dict) -> dict:
    reasons, flags = [], []
    if fields is None:
        # Nothing is cleared without a valid record: the comparison is incomplete, and a hold code still flags.
        flags = ["COMPARISON_INCOMPLETE", "MANUAL_INTAKE"] + ([ESCALATE[code]] if code in ESCALATE else [])
        return {"desk": "Settlements", "queue": "intake-exception", "differences": [], "flags": sorted(flags),
                "reasons": ["extraction failed schema validation"], "stp": False,
                "action": "investigate only; no instruction or trade change"}
    unknown = [f for f in CRITICAL_FIELDS if fields.get(f) in (None, UNKNOWN)]
    if unknown:
        reasons.append("unknown critical fields: " + ", ".join(unknown))
    differences, missing = compare_fields(fields, system)
    if missing:
        flags.append("COMPARISON_INCOMPLETE")
    if code is None:
        reasons.append("code missing or not an allowed label")
    elif code == UNKNOWN:
        reasons.append("coder returned UNKNOWN")
    for field, (_, finding, codes) in COMPARISONS.items():
        if finding in differences and code not in codes:
            reasons.append(f"{finding} found but break reason {code} does not explain it")
    if code in ESCALATE:
        flags.append(ESCALATE[code])
    if HOLD_WORDS.search(str(fields.get("reason_text") or "")):
        flags.append("LEGAL_OR_REGULATORY_HOLD")
    label = BY_CODE.get(code or "")
    desk = label["typical_desk"] if label else "Settlements"
    queue = f"desk:{desk}" if not reasons else "intake-exception"
    return {"desk": desk, "queue": queue, "differences": differences, "flags": sorted(set(flags)),
            "reasons": reasons, "stp": not reasons and not flags,
            "action": "investigate only; no instruction or trade change"}


def compare_ticket(predicted: dict, gold: dict) -> bool:
    return all(predicted[k] == gold[k] for k in ("desk", "queue", "differences", "flags"))
