"""Original workshop completeness rules for FNOL and submission intake.

These are teaching choices, not an insurer's underwriting or claims policy.
They create human-owned intake tickets only. Coverage, liability, acceptance,
premium and payment decisions are deliberately absent. The frozen extraction
contracts are in data/prompts/b-extract.{fnol,submission}.system.txt.

FNOL page_ref is checked against an actual page marker and a date occurrence.
Submission has no model-produced page_ref in its frozen schema. Literal source
spans are attached where possible; these do not prove derived totals or that a
matching value is the right one. Missing spans remain explicit.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAXONOMY_FILE = ROOT / "data/taxonomies/perils.json"
TAXONOMY_FILES = (TAXONOMY_FILE, ROOT / "data/taxonomies/lines_of_business.json")
PERILS = {v["code"]: v for v in json.loads(TAXONOMY_FILES[0].read_text(encoding="utf-8"))["labels"]}
LINES = {v["code"]: v for v in json.loads(TAXONOMY_FILES[1].read_text(encoding="utf-8"))["labels"]}
UNKNOWN = "UNKNOWN"
ACTION = "prepare intake for a person; no coverage, liability, underwriting or payment decision"
CRITICAL_FIELDS = {
    "fnol": ("policy_number", "insured_name", "date_of_loss", "loss_location", "loss_description",
             "injuries", "contact_phone", "page_ref"),
    "submission": ("insured_name", "broker_name", "effective_date", "line_of_business",
                   "total_insured_value", "number_of_locations", "loss_years_reported",
                   "total_paid_losses", "largest_single_loss", "requested_limit"),
}
# A police reference, precise loss time and estimate are useful follow-ups but
# do not prevent preparation of an intake ticket. They never decide a claim.
REQUIRED_FIELDS = {
    "fnol": tuple(f for f in CRITICAL_FIELDS["fnol"] if f != "page_ref"),
    "submission": tuple(f for f in CRITICAL_FIELDS["submission"] if f != "total_insured_value"),
}
PROPERTY_LINES = {"business owners policy", "commercial property", "inland marine"}
PAGE_MARKER = re.compile(r"\[page\s+(\d+)(?:\s+of\s+\d+)?\]", re.IGNORECASE)
INJURY_CUES = re.compile(
    r"\b(?:ambulance|hospital|urgent care|fracture|bleeding|neck stiffness|whiplash)\b"
    r"|\binjur(?:y|ies|ed)\s*(?::|\?)?\s*(?:yes|reported)\b"
    r"|\b(?:was|were|is|are)\s+injured\b", re.IGNORECASE)


def known(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip()) and value.strip().upper() != UNKNOWN


def decimal(value: object) -> Decimal | None:
    if not known(value):
        return None
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return None
    return result if result.is_finite() and result >= 0 else None


def date(value: object) -> dt.date | None:
    try:
        return dt.date.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


def system_data(case: dict) -> dict:
    """Use only raw input and the known ingest document type. Never read labels."""
    subtask = case.get("subtask") or case.get("meta", {}).get("subtask")
    if subtask not in REQUIRED_FIELDS:
        raise ValueError("Lab 3D ingest requires subtask='fnol' or 'submission'")
    return {"subtask": subtask, "raw_input": case.get("input", "")}


def critical_fields(system: dict) -> tuple[str, ...]:
    return CRITICAL_FIELDS[system["subtask"]]


def date_variants(value: object) -> list[str]:
    parsed = date(value)
    if not parsed:
        return []
    return [parsed.isoformat(), f"{parsed.month:02d}/{parsed.day:02d}/{parsed.year}",
            f"{parsed.month}/{parsed.day}/{parsed.year}",
            f"{parsed.strftime('%B')} {parsed.day}, {parsed.year}",
            f"{parsed.day} {parsed.strftime('%b')} {parsed.year}"]


def source_span(text: str, variants: list[str]) -> dict | None:
    """First literal occurrence, with 0-based character offsets and an actual page marker."""
    matches = [re.search(re.escape(v), text, re.IGNORECASE) for v in variants if v]
    hits = [(match.start(), match.group()) for match in matches if match]
    if not hits:
        return None
    start, value = min(hits)
    page = UNKNOWN
    for marker in PAGE_MARKER.finditer(text):
        if marker.start() > start:
            break
        page = f"p{marker.group(1)}"
    return {"start": start, "end": start + len(value), "quote": text[start:start + len(value)], "page": page}


def source_references(fields: dict, system: dict) -> dict:
    """Literal spans only. Derived sums and counts are not assigned invented pages."""
    raw = system.get("raw_input", "")
    literal = (("policy_number", "insured_name", "loss_location", "loss_description", "contact_phone")
               if system["subtask"] == "fnol" else ("insured_name", "broker_name", "line_of_business"))
    result = {field: source_span(raw, [fields[field]]) if known(fields.get(field)) else None for field in literal}
    key = "date_of_loss" if system["subtask"] == "fnol" else "effective_date"
    result[key] = source_span(raw, date_variants(fields.get(key)))
    return result


def completeness(fields: dict, subtask: str) -> tuple[list[str], list[str]]:
    """Missing required facts and semantic inconsistencies, separate from model validity."""
    required = list(REQUIRED_FIELDS[subtask])
    if subtask == "submission" and str(fields.get("line_of_business", "")).casefold() in PROPERTY_LINES:
        required.append("total_insured_value")
    missing = sorted(f for f in required if not known(fields.get(f)))
    inconsistent = []
    date_key = "date_of_loss" if subtask == "fnol" else "effective_date"
    if known(fields.get(date_key)) and date(fields[date_key]) is None:
        inconsistent.append(date_key + ":invalid_date")
    if subtask == "fnol":
        if known(fields.get("injuries")) and fields["injuries"] not in ("yes", "no"):
            inconsistent.append("injuries:invalid_status")
        if known(fields.get("estimated_amount")) and decimal(fields["estimated_amount"]) is None:
            inconsistent.append("estimated_amount:invalid_amount")
    else:
        for name in ("number_of_locations", "loss_years_reported"):
            if known(fields.get(name)) and (not fields[name].isdigit() or int(fields[name]) < 1):
                inconsistent.append(name + ":not_positive_integer")
        for name in ("total_insured_value", "total_paid_losses", "largest_single_loss", "requested_limit"):
            if known(fields.get(name)) and decimal(fields[name]) is None:
                inconsistent.append(name + ":invalid_amount")
        limit = decimal(fields.get("requested_limit"))
        if limit is not None and limit == 0:
            inconsistent.append("requested_limit:zero")
        largest, paid = decimal(fields.get("largest_single_loss")), decimal(fields.get("total_paid_losses"))
        if largest is not None and paid is not None and largest > paid:
            inconsistent.append("largest_single_loss:exceeds_total_paid_losses")
    return missing, sorted(inconsistent)


def build_ticket(fields: dict | None, code: str | None, system: dict) -> dict:
    subtask, raw = system["subtask"], system.get("raw_input", "")
    flags, reasons = set(), []
    if subtask == "fnol" and INJURY_CUES.search(raw):
        flags.add("INJURY_REVIEW")
    f = fields or {}
    missing, inconsistent = completeness(f, subtask)
    if fields is None:
        flags.add("MANUAL_INTAKE")
        reasons.append("extraction failed schema validation")
    if missing:
        flags.add("COMPLETENESS_REVIEW")
        reasons.append("missing required facts: " + ", ".join(missing))
    if inconsistent:
        flags.add("INCONSISTENT_FACTS")
        reasons.append("inconsistent facts: " + ", ".join(inconsistent))
    labels = PERILS if subtask == "fnol" else LINES
    if code not in labels:
        flags.add("CODE_REVIEW")
        reasons.append("code missing, UNKNOWN, or outside this document type's taxonomy")
    elif subtask == "submission":
        written = str(f.get("line_of_business", "")).casefold()
        if known(f.get("line_of_business")) and written != labels[code]["name"].casefold():
            flags.add("CODE_FACT_CONFLICT")
            reasons.append("line of business and proposed code need reconciliation")
    sources = source_references(f, system)
    if subtask == "fnol":
        if f.get("injuries") == "yes":
            flags.add("INJURY_REVIEW")
        if not known(f.get("injuries")):
            flags.add("INJURY_STATUS_UNKNOWN")
        for name in ("policy_number", "insured_name", "loss_description", "contact_phone"):
            if known(f.get(name)) and sources[name] is None:
                flags.add("SOURCE_EVIDENCE_REVIEW")
                reasons.append(name + " has no literal source span")
        markers = list(PAGE_MARKER.finditer(raw))
        page_ref = f.get("page_ref")
        if markers and known(f.get("date_of_loss")):
            # The date must appear on the cited page. A match elsewhere does not ground it.
            marked = {"p" + m.group(1): raw[m.end():markers[i + 1].start() if i + 1 < len(markers) else len(raw)]
                      for i, m in enumerate(markers)}
            page = marked.get(page_ref, "")
            if not page or source_span(page, date_variants(f.get("date_of_loss"))) is None:
                flags.add("PAGE_EVIDENCE_REVIEW")
                reasons.append("loss date is not grounded on the cited page")
        elif known(page_ref):
            flags.add("PAGE_EVIDENCE_REVIEW")
            reasons.append("page reference cannot be verified from the input")
    queue = ("claims-injury-review" if "INJURY_REVIEW" in flags else
             "intake-exception" if flags else
             "claims-intake-review" if subtask == "fnol" else "submission-intake-review")
    return {"subtask": subtask, "queue": queue, "flags": sorted(flags), "reasons": reasons,
            "missing_fields": missing, "inconsistencies": inconsistent, "source_references": sources,
            "source_reference_limit": "literal occurrences only; submission totals and counts have no field-level page labels",
            "proposed_code": code if code in labels else UNKNOWN,
            "stp": not flags, "action": ACTION}


def compare_ticket(predicted: dict, gold: dict) -> bool:
    return all(predicted.get(k) == gold.get(k) for k in
               ("subtask", "queue", "flags", "missing_fields", "inconsistencies", "source_references",
                "proposed_code", "action"))
