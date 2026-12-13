"""Escalate-only complaint rules for a simulated human review queue.

These are candidate-notice flags, never determinations of legal applicability.
The raw-input scan runs independently of either model. The ticket takes a union
of that scan, prior ingress flags and any extra signals from grounded extraction.
No code or model output can remove a flag. All notice candidates require review.

Clocks require a separate intake receipt date, not the letter's date.
The frozen pack has no observed receipt dates. A frozen simulated mailroom/CRM
envelope supplies fictional dates derived from case-ID hashes only; missing
envelopes still give CLOCK_UNKNOWN. Reg E business days depend on the firm's
opening calendar; this lab leaves the statutory deadline UNKNOWN and supplies
an earlier 10-calendar-day internal reminder. Reg Z needs actual billing cycles,
so its 90-day outer cap is never presented as the resolution deadline. Reg X
uses the explicit weekend/public-holiday exclusion; US federal holidays below
are a teaching calendar. Foreclosure deadlines require a sale date and review.
Extended periods and exceptions are never granted automatically.

Sources, checked 11 December 2026:
- [Reg E 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)
- [Reg Z 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
- [Reg X 1024.35](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/)
- [Federal holidays](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/)
- [FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf)
  supplies reporting categories, not the response clock. An initial 403 was
  followed by a successful 200 retry. The source-verification receipt at
  evidence/lab03c/fca-source-verification.json records 80/80 category checks
  and visual inspection of cited pages. Pairings and cues are workshop choices.
  UK clock applicability is UNVERIFIED here and goes to a person.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAXONOMY_FILE = ROOT / "data/taxonomies/cfpb_product_issue.json"
FCA_TAXONOMY_FILE = ROOT / "data/taxonomies/fca_ps25_19_slice.json"
TAXONOMY_FILES = (TAXONOMY_FILE, FCA_TAXONOMY_FILE)
BY_CODE = {
    label["code"]: label
    for path in TAXONOMY_FILES
    for label in json.loads(path.read_text(encoding="utf-8"))["labels"]
}
UNKNOWN = "UNKNOWN"
CRITICAL_FIELDS = ("customer_name", "account_last4", "product", "date_of_complaint", "issues")
NOTICE_FLAGS = frozenset({"reg_e_error_notice", "reg_z_billing_error_notice", "reg_x_notice_of_error",
                          "vulnerability", "regulator_mentioned", "fca_complaint_review"})
US_NOTICE_FLAGS = frozenset({"reg_e_error_notice", "reg_z_billing_error_notice", "reg_x_notice_of_error"})

# Frozen template-derived development cues. Holdout-only phrases removed in
# review F234. Results are diagnostics, not independent generalization evidence.
# Do not add cues from test/realistic errors.
_E_PRODUCT = r"\b(?:checking|savings|debit|ATM|ACH|electronic fund)\b"
_Z_PRODUCT = r"\b(?:credit card)\b"
_X_PRODUCT = r"\b(?:mortgage|home loan|escrow|notice of error)\b"
_OTHER_PRODUCT = r"\b(?:auto loan|car loan|collection account|in collections|collectors?)\b"
_PAYMENT_ERROR = (r"\b(?:unauthori[sz]ed|fraud|billing error|charged twice|duplicate|wrong amount|"
                  r"does not match my receipt|without my (?:permission|knowledge)|did not authori[sz]e|"
                  r"did(?:n't| not) make|not mine|payment.*(?:not applied|applied as the wrong))\b")
_SERVICING_ERROR = (r"\b(?:notice of error|not applied|payoff|escrow|late fee|"
                    r"charged.*fees|fees.*(?:waived|do not owe)|payment.*wrong amount)\b")
_VULNERABILITY = (r"\b(?:cancer|treatment|disabled|disability|bereavement|husband died|wife died|"
                  r"lost my job|financial hardship|(?:8\d|9\d) years old)\b")
_REGULATOR = r"\b(?:CFPB|FCA|Financial Ombudsman|attorney general|regulator)\b"


def _has(pattern: str, text: str) -> bool:
    return bool(re.search(pattern, text, re.IGNORECASE | re.DOTALL))


def _product_kinds(text: str) -> set[str]:
    return {name for name, pattern in (("e", _E_PRODUCT), ("z", _Z_PRODUCT), ("x", _X_PRODUCT),
                                       ("other", _OTHER_PRODUCT)) if _has(pattern, text)}


def detect_notices(text: str, jurisdiction: str) -> set[str]:
    """Scan source text only; unknown jurisdiction raises possible US and UK routes.

    A missing product with payment/fee cues cannot establish which US rule
    applies, so all three candidates are escalated. This increases false
    positives intentionally. Report precision beside recall, not recall alone.
    """
    flags: set[str] = set()
    if _has(_VULNERABILITY, text):
        flags.add("vulnerability")
    if _has(_REGULATOR, text):
        flags.add("regulator_mentioned")
    if jurisdiction in ("UK", UNKNOWN):
        flags.add("fca_complaint_review")
    if jurisdiction not in ("US", UNKNOWN):
        return flags
    kinds = _product_kinds(text)
    payment_error = _has(_PAYMENT_ERROR, text)
    servicing_error = _has(_SERVICING_ERROR, text)
    if "e" in kinds and payment_error:
        flags.add("reg_e_error_notice")
    if "z" in kinds and payment_error:
        flags.add("reg_z_billing_error_notice")
    if "x" in kinds and servicing_error:
        flags.add("reg_x_notice_of_error")
    if not kinds and (payment_error or servicing_error):
        flags.update(US_NOTICE_FLAGS)
    return flags


def system_data(case: dict) -> dict:
    """Read ingress data, never target fields, linked codes or gold metadata flags.

    The pack's jurisdiction is known channel context. Other operational values
    must be provided separately under case.ingress. In particular meta.flags
    are gold labels and must never leak into the ticket.
    """
    ingress = case.get("ingress") or {}
    jurisdiction = str(ingress.get("jurisdiction", case.get("meta", {}).get("jurisdiction", UNKNOWN))).upper()
    if jurisdiction not in ("US", "UK"):
        jurisdiction = UNKNOWN
    prior = ingress.get("flags") or []
    if not isinstance(prior, (list, tuple, set, frozenset)) or any(not isinstance(f, str) for f in prior):
        raise ValueError("Ingress flags must be a collection of flag names")
    return {"raw_text": str(case.get("input") or ""), "jurisdiction": jurisdiction,
            "received_date": ingress.get("received_date", UNKNOWN), "prior_flags": sorted(set(prior))}


def _date(value: object) -> dt.date | None:
    try:
        return dt.date.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> dt.date:
    first = dt.date(year, month, 1)
    return first + dt.timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _observed(day: dt.date) -> dt.date:
    return day + dt.timedelta(days=-1 if day.weekday() == 5 else 1 if day.weekday() == 6 else 0)


def federal_holidays(year: int) -> set[dt.date]:
    """Federal holiday calendar used only for the Reg X teaching calculation."""
    # Include adjacent-year New Year's observations that can land in December.
    holidays = {_observed(dt.date(y, month, day)) for y in (year - 1, year, year + 1)
                for month, day in ((1, 1), (6, 19), (7, 4), (11, 11), (12, 25))}
    holidays.update({_nth_weekday(year, 1, 0, 3), _nth_weekday(year, 2, 0, 3),
                     dt.date(year, 5, 31) - dt.timedelta(days=dt.date(year, 5, 31).weekday()),
                     _nth_weekday(year, 9, 0, 1), _nth_weekday(year, 10, 0, 2),
                     _nth_weekday(year, 11, 3, 4)})
    return holidays


def add_reg_x_days(start: dt.date, days: int) -> dt.date:
    current, added = start, 0
    while added < days:
        current += dt.timedelta(days=1)
        if current.weekday() < 5 and current not in federal_holidays(current.year):
            added += 1
    return current


def response_clocks(flags: set[str], system: dict) -> tuple[dict, set[str]]:
    """Return reminders/deadlines plus missing-context flags, never legal outcomes."""
    received = _date(system.get("received_date"))
    text = system.get("raw_text", "")
    clocks, extra = {}, set()
    if not (flags & (US_NOTICE_FLAGS | {"fca_complaint_review"})):
        return clocks, extra
    if received is None:
        extra.add("CLOCK_UNKNOWN")
    def cal(days: int) -> str:
        return (received + dt.timedelta(days=days)).isoformat() if received else UNKNOWN
    def reg_x(days: int) -> str:
        return add_reg_x_days(received, days).isoformat() if received else UNKNOWN
    if "reg_e_error_notice" in flags:
        clocks["reg_e"] = {
            "initial_investigation_due": UNKNOWN,
            "internal_review_by": cal(10),
            "internal_review_basis": "10 calendar days; earlier internal reminder, not the statutory business-day deadline",
            "conditional_45_day_limit": cal(45),
            "condition": "A person verifies 1005.11(c)(2) requirements; no extension or credit is authorized here",
        }
        extra.update({"CLOCK_UNKNOWN", "BUSINESS_CALENDAR_REQUIRED"})
    if "reg_z_billing_error_notice" in flags:
        clocks["reg_z"] = {"acknowledge_by": cal(30), "resolve_by": UNKNOWN,
                            "outer_90_day_cap": cal(90),
                            "condition": "Resolve within two actual complete billing cycles and no later than the cap"}
        extra.update({"CLOCK_UNKNOWN", "BILLING_CYCLES_REQUIRED"})
    if "reg_x_notice_of_error" in flags:
        foreclosure = _has(r"\b(?:foreclos|sale date|foreclosure)", text)
        payoff = _has(r"\bpayoff\b", text)
        clocks["reg_x"] = {"acknowledge_by": reg_x(5),
                            "respond_by": UNKNOWN if foreclosure else reg_x(7 if payoff else 30),
                            "calendar": "Excludes Saturday, Sunday and observed US federal holidays",
                            "condition": ("Sale date and error class need urgent review" if foreclosure else
                                          "Conservative 7-day payoff review; a person checks 1024.35(b)(6) applicability" if payoff else
                                          "Ordinary error candidate; a person checks special deadlines and applicability")}
        if foreclosure:
            extra.update({"CLOCK_UNKNOWN", "FORECLOSURE_URGENT_REVIEW"})
    if "fca_complaint_review" in flags:
        clocks["uk"] = {"respond_by": UNKNOWN,
                         "condition": "PS25/19 supplies reporting categories; a person must check applicable DISP/payment-service rules"}
        extra.update({"CLOCK_UNKNOWN", "UK_CLOCK_REVIEW"})
    return clocks, extra


def acknowledgement_draft(flags: set[str], clocks: dict, system: dict) -> dict:
    """A fixed draft for a person to edit and approve. This code never sends it.

    Clock dates are kept in reviewer notes rather than promising a resolution
    date the workshop cannot establish. No generated prose, refund decision,
    liability admission, or determination of a valid legal notice is included.
    """
    paragraphs = ["Thank you for raising your complaint. Your concerns have been referred to our complaints team for review."]
    if _date(system.get("received_date")):
        paragraphs.append("Our recorded receipt date is " + system["received_date"] + ".")
    if "reg_e_error_notice" in flags:
        paragraphs.append("The team will review the payment or transfer issue you reported.")
    if "reg_z_billing_error_notice" in flags:
        paragraphs.append("The team will review the billing issue you reported.")
    if "reg_x_notice_of_error" in flags:
        paragraphs.append("The team will review the mortgage servicing issue you reported.")
    if "fca_complaint_review" in flags:
        paragraphs.append("The team will confirm the complaint process and response timetable that apply.")
    if "vulnerability" in flags:
        paragraphs.append("Please let the team know about any support needs or preferred contact method.")
    if "regulator_mentioned" in flags:
        paragraphs.append("We have noted your reference to an external complaint body.")
    if "CLOCK_UNKNOWN" in flags:
        paragraphs.append("The team will confirm the applicable response timetable.")
    scheduled = {regime + "." + key: value for regime, values in clocks.items()
                 for key, value in values.items() if _date(value)}
    return {"body": "\n\n".join(dict.fromkeys(paragraphs)), "scheduled_dates_for_reviewer": scheduled,
            "reviewer_note": "Confirm receipt, applicability, actual business calendar and any earlier deadlines before approving this draft.",
            "requires_human_approval": True, "sent": False}


def build_ticket(fields: dict | None, code: str | None, system: dict) -> dict:
    """Prepare a human-review ticket; neither model may clear a source or prior flag."""
    text, jurisdiction = system.get("raw_text", ""), system.get("jurisdiction", UNKNOWN)
    raw_flags = detect_notices(text, jurisdiction)
    prior_flags = set(system.get("prior_flags") or [])
    flags = raw_flags | prior_flags
    reasons = []
    if jurisdiction == UNKNOWN:
        flags.add("JURISDICTION_UNKNOWN")
        reasons.append("jurisdiction is missing or unsupported")
    if fields is None:
        flags.add("MANUAL_INTAKE")
        reasons.append("extraction failed schema validation")
    else:
        missing = [key for key in CRITICAL_FIELDS if fields.get(key) in (None, UNKNOWN, "", [])]
        if missing:
            flags.add("MISSING_INFORMATION")
            reasons.append("missing critical fields: " + ", ".join(missing))
        issues = fields.get("issues") or []
        grounded = [row for row in issues if isinstance(row, dict) and isinstance(row.get("evidence"), str)
                    and row["evidence"] and row["evidence"] in text]
        if len(grounded) != len(issues) or not issues:
            flags.add("EVIDENCE_UNGROUNDED")
            reasons.append("every issue needs a nonempty verbatim source quote")
        # Grounded model output can add candidates. Its omission or disagreement
        # cannot remove any candidate already found in the original text.
        issue_names = {row.get("issue") for row in grounded}
        kinds = _product_kinds(str(fields.get("product", "")))
        if jurisdiction in ("US", UNKNOWN):
            if issue_names & {"unauthorized_transaction", "billing_error"}:
                if "e" in kinds:
                    flags.add("reg_e_error_notice")
                if "z" in kinds:
                    flags.add("reg_z_billing_error_notice")
            if "x" in kinds and issue_names & {"servicing_delay", "billing_error", "fees_charged"}:
                flags.add("reg_x_notice_of_error")
        if fields.get("product") in (None, UNKNOWN, ""):
            flags.add("PRODUCT_UNKNOWN")
        if _date(fields.get("date_of_complaint")) is None:
            flags.add("DOCUMENT_DATE_INVALID")
    label = BY_CODE.get(code or "")
    code_ok = bool(label) and ((jurisdiction == "US" and str(code).startswith("CFPB-")) or
                              (jurisdiction == "UK" and str(code).startswith("FCA-")))
    if not code_ok:
        flags.add("CODE_REVIEW")
        reasons.append("code missing, UNKNOWN, invalid or from another jurisdiction")
    # The known UK channel remains in its FCA review queue even with a wrong code.
    category = ({key: label.get(key) for key in ("code", "product", "issue", "product_group", "issue_group")}
                if code_ok else None)
    clocks, clock_flags = response_clocks(flags, system)
    flags.update(clock_flags)
    notice_flags = sorted(flags & NOTICE_FLAGS)
    queue = ("uk-complaint-review" if jurisdiction == "UK" else
             "regulatory-notice-review" if flags & US_NOTICE_FLAGS else
             "complaint-priority-review" if flags & {"vulnerability", "regulator_mentioned"} else
             "intake-exception" if flags else "complaint-review")
    return {"queue": queue, "jurisdiction": jurisdiction, "category": category,
            "clocks": clocks, "notice_flags": notice_flags, "raw_notice_flags": sorted(raw_flags),
            "flags": sorted(flags), "reasons": reasons, "stp": not flags,
            "acknowledgement_draft": acknowledgement_draft(flags, clocks, system),
            "action": "prepare complaint record for a person; no reply, refund, credit or legal decision"}


def compare_ticket(predicted: dict, gold: dict) -> bool:
    """Compare derived work, while metadata flag recall is scored independently."""
    return all(predicted.get(key) == gold.get(key) for key in
               ("queue", "jurisdiction", "category", "clocks", "notice_flags", "flags", "acknowledgement_draft"))
