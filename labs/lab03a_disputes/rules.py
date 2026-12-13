"""Lab 3A deterministic rules: Reg E and Reg Z clocks, evidence checklist and routing.

Teaching simplifications, not legal advice:
- Reg E error resolution, 12 CFR 1005.11: notice within 60 days of the statement that
  first shows the error (b)(1)(i); investigate within 10 business days (c)(1), or provisionally
  credit within 10 business days and take up to 45 days (c)(2); 90 days only for point-of-sale
  debit card transactions, including mail and telephone orders but never ATM transactions
  (c)(3)(ii) and its official interpretation. The lab gives 90 days only to a listed
  purchase category when the record also shows a merchant purchase (not an ATM). Every
  other case, and any code not listed below, gets 45 days: the earlier deadline is the
  safe default. The 20-business-day and
  90-day new-account and foreign-initiated rules (c)(3)(i) and (ii) need account-opening and
  origin data that this lab does not have.
- Reg Z billing errors, 12 CFR 1026.13: notice within 60 days of the first statement that
  shows the error (b)(1); acknowledge within 30 days (c)(1); resolve within two complete
  billing cycles and never more than 90 days (c)(2). The lab uses the 90-day upper bound.
- Business days are Monday to Friday, minus US federal holidays (a simplification of the
  definition in 12 CFR 1005.2(d)).
The rules only set clocks, checklists and queues. Credit, refund and filing decisions stay
with a person, and a flag is never suppressed: an unknown input raises a flag.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAXONOMY_FILE = ROOT / "data/taxonomies/dispute_categories.json"
TAXONOMY = json.loads(TAXONOMY_FILE.read_text(encoding="utf-8"))
BY_CODE = {label["code"]: label for label in TAXONOMY["labels"]}
UNKNOWN = "UNKNOWN"
NOT_APPLICABLE = "NOT_APPLICABLE"

# US federal holidays as observed (OPM). Extend before using dates outside 2026 and 2027.
HOLIDAYS = {dt.date.fromisoformat(d) for d in (
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
    "2026-10-12", "2026-11-11", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06",
    "2027-10-11", "2027-11-11", "2027-11-25", "2027-12-24")}

# Categories that can be a debit card purchase at a merchant. They get 90 days only when the
# record also shows a merchant purchase (point_of_sale below): a wrong amount, a lost, stolen
# or skimmed card, or household use can also be an ATM withdrawal, and ATM transactions never
# get 90 days. Anything else (ATM, transfers, fees, refunds, statement and account-takeover
# errors, or an unlisted code) gets 45 days. An allow-list, so a new code never gets the later deadline.
REG_E_90_DAY = {"DSP-AC-01", "DSP-AP-01", "DSP-AP-02", "DSP-FR-01", "DSP-FR-02", "DSP-FR-03", "DSP-FR-05"}
ATM = re.compile(r"\bATM\b", re.IGNORECASE)

# What the cardholder said happened, for each category the extractor and coder both cover.
try:
    from fsi_data.packs.a_extract import _CODE_ISSUE as CODE_ISSUE  # one source of truth with the generator
except ImportError:  # pragma: no cover - generator path missing
    CODE_ISSUE = {}

CRITICAL_FIELDS = ("transaction_date", "amount", "notice_date", "card_rail", "claimed_issue", "merchant_name")
# Claimed issues that signal fraud on their own, whatever code the coder proposes.
FRAUD_ISSUES = {"not_recognized"}
QUEUES = {"Reg E": "reg-e-error-resolution", "Reg Z": "reg-z-billing-error",
          "Card network rules": "network-dispute"}

# Evidence the investigator needs, by category family. present() reads the extracted record.
EVIDENCE = {
    "DSP-AC": [("receipt or agreed amount", lambda f: f.get("amount") != UNKNOWN)],
    "DSP-AP": [("proof of the other payment or the duplicate posting", lambda f: f.get("amount") != UNKNOWN)],
    "DSP-FR": [("signed statement that the cardholder did not authorize the charge", lambda f: False),
               ("card status (lost, stolen or still held)", lambda f: False)],
    "DSP-GS": [("merchant contact attempt and outcome", lambda f: f.get("merchant_response") not in (None, UNKNOWN))],
    "DSP-RC": [("refund confirmation or credit voucher", lambda f: f.get("refund_amount") not in (None, UNKNOWN) or
                f.get("merchant_response") == "accepted")],
    "DSP-ST": [("statement copy", lambda f: True)],
}
COMMON_EVIDENCE = [("transaction identified (date, amount, merchant)",
                    lambda f: all(f.get(k) not in (None, UNKNOWN) for k in ("transaction_date", "amount", "merchant_name"))),
                   ("notice date recorded", lambda f: f.get("notice_date") not in (None, UNKNOWN))]


def _date(value) -> dt.date | None:
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def add_business_days(start: dt.date, days: int) -> dt.date:
    current, added = start, 0
    while added < days:
        current += dt.timedelta(days=1)
        if current.weekday() < 5 and current not in HOLIDAYS:
            added += 1
    return current


def regulation_for(code: str | None, rail: str | None, locale: str = "US") -> tuple[str, str]:
    """Reg E covers debit at a US bank and Reg Z credit; anything else goes to network rules or bank policy."""
    label = BY_CODE.get(code or "")
    if label is None or rail not in ("debit", "credit"):
        return UNKNOWN, ""
    reg = str(label.get("regulation") or "")
    want, part = ("Reg E", "1005") if rail == "debit" else ("Reg Z", "1026")
    if locale != "US" or want not in reg:
        return "Card network rules", ""
    refs = [r.strip() for r in str(label.get("reg_ref") or "").split(";") if part in r]
    return want, "; ".join(refs)


def statement_deadline(regulation: str, reg_ref: str, statement_date: str) -> str:
    """60 days from the statement for 1005.11 and 1026.13 errors; none for 1026.12(c) claims."""
    statement = _date(statement_date)
    if statement is None or regulation not in ("Reg E", "Reg Z"):
        return UNKNOWN
    if ("1005.11" if regulation == "Reg E" else "1026.13") not in reg_ref:
        return NOT_APPLICABLE
    return (statement + dt.timedelta(days=60)).isoformat()


def point_of_sale(fields: dict) -> bool:
    """True only when the record shows a merchant purchase: a known merchant that is not an ATM, and no ATM claim."""
    merchant = fields.get("merchant_name")
    return (merchant not in (None, UNKNOWN) and not ATM.search(str(merchant))
            and fields.get("claimed_issue") != "atm_cash_not_dispensed")


def clocks(regulation: str, reg_ref: str, code: str | None, notice_date: str, statement_date: str,
           pos: bool = False) -> dict:
    """Regulation clocks. pos says the record shows a merchant purchase; without it Reg E gets 45 days."""
    if regulation == "Card network rules":
        # No Reg E or Reg Z clock applies; network and bank-policy timelines are set by the dispute team.
        return {"statement_deadline": NOT_APPLICABLE}
    deadline = statement_deadline(regulation, reg_ref, statement_date)
    notice = _date(notice_date)
    out = {"statement_deadline": deadline}
    if regulation not in ("Reg E", "Reg Z"):
        return out
    if notice is None:
        out["notice_timely"] = UNKNOWN
        return out
    out["notice_timely"] = (NOT_APPLICABLE if deadline == NOT_APPLICABLE else UNKNOWN if deadline == UNKNOWN
                            else "yes" if notice <= _date(deadline) else "no")
    if deadline == NOT_APPLICABLE:
        return out
    if regulation == "Reg E":
        ten = add_business_days(notice, 10).isoformat()
        out["investigate_or_provisional_credit_by"] = ten
        out["resolve_by"] = (notice + dt.timedelta(days=90 if code in REG_E_90_DAY and pos else 45)).isoformat()
    else:
        out["acknowledge_by"] = (notice + dt.timedelta(days=30)).isoformat()
        out["resolve_by"] = (notice + dt.timedelta(days=90)).isoformat()
    return out


def system_data(case: dict) -> dict:
    """What the bank's own systems know at ingest: the statement date and the customer locale."""
    meta = case["meta"]
    return {"statement_date": meta.get("statement_date", UNKNOWN), "locale": meta.get("locale", "US")}


def build_ticket(fields: dict | None, code: str | None, system: dict) -> dict:
    reasons, flags = [], []
    if fields is None:
        # Nothing is cleared without a valid record: the clocks are unknown, and a fraud code still flags.
        flags = ["CLOCK_UNKNOWN", "MANUAL_INTAKE"] + (["FRAUD_REVIEW"] if (code or "").startswith("DSP-FR") else [])
        return {"queue": "intake-exception", "regulation": UNKNOWN, "reg_ref": "", "clocks": {},
                "flags": sorted(flags), "reasons": ["extraction failed schema validation"],
                "evidence_requests": [], "stp": False, "action": "prepare case file for an investigator"}
    unknown = [f for f in CRITICAL_FIELDS if fields.get(f) in (None, UNKNOWN)]
    if unknown:
        reasons.append("unknown critical fields: " + ", ".join(unknown))
    if code is None:
        reasons.append("code missing or not an allowed label")
    elif code == UNKNOWN:
        reasons.append("coder returned UNKNOWN")
    rail = fields.get("card_rail")
    label = BY_CODE.get(code or "")
    if label and rail in ("debit", "credit") and str(label.get("rail", "both")) not in ("both", rail):
        reasons.append(f"code {code} does not apply to a {rail} card")
    if code in CODE_ISSUE and fields.get("claimed_issue") not in (None, UNKNOWN) and CODE_ISSUE[code] != fields["claimed_issue"]:
        reasons.append(f"code {code} conflicts with claimed issue {fields['claimed_issue']}")
    regulation, reg_ref = regulation_for(code, rail, system.get("locale", "US"))
    clock = clocks(regulation, reg_ref, code, fields.get("notice_date"), system.get("statement_date"),
                   pos=point_of_sale(fields))
    if regulation == UNKNOWN or UNKNOWN in clock.values():
        flags.append("CLOCK_UNKNOWN")
    if clock.get("notice_timely") == "no":
        flags.append("LATE_NOTICE")  # a person decides; never an automatic denial
    if (code or "").startswith("DSP-FR") or fields.get("claimed_issue") in FRAUD_ISSUES:
        flags.append("FRAUD_REVIEW")  # from the code or from the record, so a wrong code cannot clear it
    family = (code or "")[:6]
    checklist = COMMON_EVIDENCE + EVIDENCE.get(family, [])
    requests = [name for name, present in checklist if not present(fields)]
    queue = QUEUES.get(regulation, "intake-exception") if not reasons else "intake-exception"
    return {"queue": queue, "regulation": regulation, "reg_ref": reg_ref, "clocks": clock,
            "flags": sorted(set(flags)), "reasons": reasons, "evidence_requests": requests,
            "stp": not reasons and not flags, "action": "prepare case file for an investigator"}


def compare_ticket(predicted: dict, gold: dict) -> bool:
    """A ticket is correct when queue, regulation, clocks, flags and evidence requests all match the gold ticket."""
    return all(predicted[k] == gold[k] for k in ("queue", "regulation", "reg_ref", "clocks", "flags",
                                                 "evidence_requests"))
