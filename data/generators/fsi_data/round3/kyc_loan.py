"""Round-3 KYC and loan packets (b-extract/kyc_loan), per the round-3 build specification (not published) section 5.

A packet holds 4 to 8 documents: an application summary, identity document
scans (with OCR noise), pay stubs, a bank statement extract, and in some cases
an employer letter, a cover note, a beneficial ownership certification (business
borrowers) and a duplicate upload. The extractor target follows
data/schemas/round3/b-extract.kyc_loan.schema.json and its system prompt.

The rules stage (`kyc_rules`) is code and its outputs stay in meta["rules"]:
owners at 25% or more (31 CFR 1010.230), credit documents older than four
months on the note date (Fannie Mae Selling Guide B1-1-03, used here as a
stated workshop rule) and income mismatch between the application and the pay
stubs (workshop rule: annualised gross differs by more than 10%).
"""
from __future__ import annotations

import calendar
import datetime as _dt
import math
import random
import re

from .. import UNKNOWN
from ..common import (BASE_DATE, SURNAMES, date_between, fmt_amount, fmt_date, money_str,
                      person, us_address)
from .packet import Doc, appears, assemble, date_style, phone_for_state, scanned, split_documents, sv

PACK, SUBTASK = "b-extract", "kyc_loan"
WORKFLOW = "1B"

CASE_TYPES = {"individual": 0.40, "joint": 0.30, "entity": 0.30}
LAYOUTS = ("application_first", "cover_first", "upload_order")
PERIODS = {"weekly": 52, "biweekly": 26, "semi_monthly": 24, "monthly": 12}
FREQ_TEXT = {
    "weekly": ["Weekly", "WEEKLY", "Weekly (52)"],
    "biweekly": ["Biweekly", "Bi-weekly", "Every two weeks", "BIWEEKLY"],
    "semi_monthly": ["Semi-monthly", "Semimonthly", "Twice monthly (15th and last day)"],
    "monthly": ["Monthly", "MONTHLY", "Monthly (last business day)"],
}
INCOME_TOLERANCE = 0.10      # workshop rule for the income mismatch flag
OWNERSHIP_THRESHOLD = 25.0   # 31 CFR 1010.230(d)(1)
DOC_AGE_MONTHS = 4           # Fannie Mae B1-1-03, used as a stated workshop rule
CREDIT_DOCS = ("pay_stub", "bank_statement", "employer_letter")

PURPOSES = {
    "vehicle_purchase": ["Purchase of a used vehicle", "New car purchase", "Buy a 2023 pickup truck from a dealer",
                         "Vehicle purchase (private sale)"],
    "debt_consolidation": ["Consolidate two credit card balances", "Debt consolidation", "Pay off store cards and an overdraft",
                           "Refinance existing personal loans into one payment"],
    "home_improvement": ["Kitchen remodel", "Roof replacement", "Home improvements: new windows and siding",
                         "Basement waterproofing and finishing"],
    "education": ["Tuition for a nursing program", "Graduate school tuition and fees", "Coding bootcamp tuition"],
    "medical": ["Dental surgery costs", "Fertility treatment costs", "Out-of-network surgery bills"],
    "other": ["Wedding costs", "Relocation for a new job", "Moving costs and deposit on a rental", "Funeral expenses"],
    "business": ["Working capital", "Equipment purchase for the workshop", "Inventory financing ahead of the season",
                 "Fit-out of a second location", "Refinance an equipment lease"],
}
BUSINESS_VEHICLE = ["Purchase of two service vans", "Fleet vehicles: three pickup trucks for the crews",
                    "Replace two delivery vans", "Box truck purchase for deliveries"]
PURPOSES["vehicle_purchase"] += BUSINESS_VEHICLE
PERSONAL_AMOUNT = {"vehicle_purchase": (6_000, 45_000), "debt_consolidation": (3_000, 40_000),
                   "home_improvement": (5_000, 60_000), "education": (3_000, 30_000), "medical": (2_000, 25_000),
                   "other": (2_000, 20_000)}
MIDDLE = ["Jo", "Lee", "Mae", "Ray", "Ann", "Kai", "Rose", "J.", "M."]
NICKNAMES = {"Avery": "Ave", "Cyrus": "Cy", "Luca": "Luke", "Hugo": "Hugh", "Esme": "Ez", "Milo": "Mi",
             "Yusuf": "Joe", "Femi": "Olufemi"}
TRADES = ["Freight", "Bakery", "Dental Studio", "Logistics", "Tooling", "Print Works", "Landscaping",
          "Auto Body", "Coffee Roasters", "Cabinetry", "Data Services", "Veterinary Clinic"]
EMPLOYER_SUFFIX = ["LLC", "Inc.", "Co.", "Group", "Partners LLC", "Holdings Inc."]
TITLES = ["Operations Manager", "Registered Nurse", "Warehouse Lead", "Account Executive", "Lab Technician",
          "Software Developer", "Teacher", "Electrician", "Office Administrator", "Pharmacist"]
TRADE_TITLES = {
    "Freight": [("Warehouse Lead", 42_000, 62_000), ("Dispatcher", 45_000, 65_000),
                ("Operations Manager", 70_000, 115_000)],
    "Bakery": [("Production Baker", 34_000, 48_000), ("Shift Supervisor", 40_000, 55_000),
               ("Office Administrator", 38_000, 52_000)],
    "Dental Studio": [("Dental Hygienist", 70_000, 98_000), ("Dental Assistant", 38_000, 52_000),
                      ("Office Administrator", 38_000, 52_000)],
    "Logistics": [("Logistics Coordinator", 45_000, 65_000), ("Operations Manager", 70_000, 115_000),
                  ("Account Executive", 55_000, 95_000)],
    "Tooling": [("CNC Machinist", 45_000, 70_000), ("Toolmaker", 55_000, 80_000),
                ("Quality Inspector", 45_000, 65_000)],
    "Print Works": [("Press Operator", 38_000, 55_000), ("Account Executive", 50_000, 85_000),
                    ("Prepress Technician", 42_000, 60_000)],
    "Landscaping": [("Crew Lead", 38_000, 55_000), ("Office Administrator", 36_000, 50_000),
                    ("Account Manager", 50_000, 75_000)],
    "Auto Body": [("Collision Technician", 45_000, 75_000), ("Service Advisor", 42_000, 65_000),
                  ("Paint Technician", 45_000, 70_000)],
    "Coffee Roasters": [("Roaster", 38_000, 52_000), ("Account Executive", 50_000, 80_000),
                        ("Operations Manager", 60_000, 95_000)],
    "Cabinetry": [("Cabinet Maker", 42_000, 62_000), ("Project Estimator", 55_000, 80_000),
                  ("Installer", 40_000, 58_000)],
    "Data Services": [("Software Developer", 85_000, 160_000), ("Data Analyst", 65_000, 105_000),
                      ("Account Executive", 60_000, 120_000)],
    "Veterinary Clinic": [("Veterinary Technician", 38_000, 55_000), ("Practice Manager", 55_000, 80_000),
                          ("Veterinarian", 100_000, 165_000)],
}
SOURCES = ["Loan origination system", "Customer upload portal", "Branch scan", "Email from broker",
           "Mobile app upload", "Secure message attachment"]
DOC_TYPE_LABEL = {
    "application_summary": ["Application summary", "Loan application summary", "Application"],
    "pay_stub": ["Pay stub", "Earnings statement", "Payslip"],
    "bank_statement": ["Bank statement extract", "Account statement", "Bank statement"],
    "employer_letter": ["Employer letter", "Verification of employment letter", "Letter"],
    "beneficial_ownership_table": ["Beneficial ownership certification", "Ownership certification"],
    "cover_note": ["Cover note", "Broker cover note", "Loan officer note"],
}
# States with no wage income tax, so a pay stub there withholds none (review round 14,
# b-extract-r3train-1998: a Washington employer withholding state income tax).
NO_STATE_TAX = {"AK", "FL", "NH", "NV", "SD", "TN", "TX", "WA", "WY"}
ID_VALID_YEARS = {"drivers_license": 8, "state_id": 8, "passport": 10, "residence_permit": 10,
                  "national_id_card": 10}
ID_TYPES = {"drivers_license": 0.45, "state_id": 0.15, "passport": 0.30, "residence_permit": 0.06,
            "national_id_card": 0.04}
ID_LABEL = {"drivers_license": "Driver's license scan", "state_id": "State ID scan", "passport": "Passport scan",
            "residence_permit": "Permanent resident card scan", "national_id_card": "National ID card scan"}
# State income tax withholding (review round 15, b-extract-r3train-2090 and -2382: PA stubs at
# 2.30% and 4.19% where Pennsylvania is a flat 3.07% on gross). Flat-rate states withhold the
# statutory rate on wages less 401(k) deferrals and a per-year allowance or standard deduction;
# Pennsylvania taxes deferrals and allows no exemption, so it is 3.07% of gross. Arizona
# employees elect a flat percentage on Form A-4. MN and OH are progressive, so an effective rate.
STATE_TAX = {  # state: (kind, rate or choices or (lo, hi), annual allowance)
    "PA": ("gross", 0.0307, 0), "IL": ("flat", 0.0495, 2_850), "CO": ("flat", 0.044, 0),
    "NC": ("flat", 0.0399, 12_750), "GA": ("flat", 0.0519, 12_000),
    "AZ": ("elected", (0.005, 0.010, 0.015, 0.020, 0.025, 0.030, 0.035), 0),
    "MN": ("effective", (0.045, 0.058), 0), "OH": ("effective", (0.018, 0.0275), 0),
}
# Local wage taxes a reviewer expects on the stub (round 15: a PA stub with no local earned
# income tax line, an Ohio stub with no city income tax line). On gross, as both tax Medicare wages.
LOCAL_TAX = {"PA": ("Local earned income tax", (0.010, 0.010, 0.012, 0.0155)),
             "OH": ("City income tax", (0.020, 0.0225, 0.025, 0.025))}
# Federal Reserve (ACH) holidays 2025 to 2027. A Saturday holiday is not observed; a Sunday
# one moves to Monday. Payroll credits and ACH debits only post on these banks' business days
# (round 15, b-extract-r3train-2090: a loan payment on 12/25/2026 and rent on 01/01/2027).
FED_HOLIDAYS = {_dt.date(*d) for d in [
    (2025, 1, 1), (2025, 1, 20), (2025, 2, 17), (2025, 5, 26), (2025, 6, 19), (2025, 7, 4), (2025, 9, 1),
    (2025, 10, 13), (2025, 11, 11), (2025, 11, 27), (2025, 12, 25),
    (2026, 1, 1), (2026, 1, 19), (2026, 2, 16), (2026, 5, 25), (2026, 6, 19), (2026, 9, 7),
    (2026, 10, 12), (2026, 11, 11), (2026, 11, 26), (2026, 12, 25),
    (2027, 1, 1), (2027, 1, 18), (2027, 2, 15), (2027, 5, 31), (2027, 7, 5), (2027, 9, 6),
    (2027, 10, 11), (2027, 11, 11), (2027, 11, 25)]}
# Driver licence class and term by state (round 15: a PA licence "CLASS: D" for eight years,
# where Pennsylvania issues class C for four). A state ID uses the same term here.
DL_RULES = {"PA": ("C", 4), "OH": ("D", 4), "TX": ("C", 8), "WA": ("", 6), "MN": ("D", 4), "AZ": ("D", 12),
            "CO": ("R", 5), "IL": ("D", 4), "GA": ("C", 8), "NC": ("C", 8)}


# ------------------------------------------------------------------ rules

def minus_months(d: _dt.date, months: int) -> _dt.date:
    y, m = d.year, d.month - months
    while m <= 0:
        m += 12
        y -= 1
    return _dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def kyc_rules(facts: dict) -> dict:
    """Deterministic rules outputs. Never part of the extractor target.

    facts: {"note_date": ISO or None,
            "owners": [{"name", "percent": str number or None}],
            "documents": [{"k", "type", "date": ISO or None}],
            "stated_annual": [{"applicant", "amount"}],
            "stubs": [{"applicant", "amount", "frequency", "date"}]}
    """
    owners = [o["name"] for o in facts.get("owners", [])
              if o.get("percent") not in (None, UNKNOWN) and float(o["percent"]) >= OWNERSHIP_THRESHOLD]
    note = facts.get("note_date")
    old = None
    if note:
        cutoff = minus_months(_dt.date.fromisoformat(note), DOC_AGE_MONTHS)
        old = [d["k"] for d in facts.get("documents", [])
               if d["type"] in CREDIT_DOCS and d.get("date") and _dt.date.fromisoformat(d["date"]) < cutoff]
    mismatch = {}
    for row in facts.get("stated_annual", []):
        applicant, stated = row["applicant"], row["amount"]
        stubs = [s for s in facts.get("stubs", []) if s["applicant"] == applicant]
        if not stubs:
            continue
        latest = max(stubs, key=lambda s: (s["date"], s["amount"]))
        annualised = float(latest["amount"]) * PERIODS[latest["frequency"]]
        mismatch[str(applicant)] = abs(annualised - float(stated)) > INCOME_TOLERANCE * float(stated)
    return {"owners_at_or_above_25_percent": owners, "credit_documents_older_than_four_months": old,
            "income_mismatch_by_applicant": mismatch}


# ---------------------------------------------------------------- helpers

ANCHOR_FRIDAY = _dt.date(2026, 1, 9)


def bank_day(d: _dt.date) -> bool:
    """A day the ACH network settles: a weekday that is not a Federal Reserve holiday."""
    return d.weekday() < 5 and d not in FED_HOLIDAYS


def _prev_business_day(d: _dt.date) -> _dt.date:
    while not bank_day(d):
        d -= _dt.timedelta(days=1)
    return d


def _next_bank_day(d: _dt.date) -> _dt.date:
    while not bank_day(d):
        d += _dt.timedelta(days=1)
    return d


def _pay_schedule(a: dict, start: _dt.date, end: _dt.date) -> list[tuple[_dt.date, _dt.date]]:
    """(nominal, actual) pay dates with start <= actual <= end, ascending. A pay
    date on a weekend or holiday moves to the previous business day."""
    out = []
    f = a["freq"]
    d = start - _dt.timedelta(days=7)
    while d <= end + _dt.timedelta(days=7):
        last = calendar.monthrange(d.year, d.month)[1]
        nominal = ((f == "weekly" and d.weekday() == 4)
                   or (f == "biweekly" and d.weekday() == 4 and ((d - ANCHOR_FRIDAY).days // 7) % 2 == a["parity"])
                   or (f == "semi_monthly" and d.day in (15, last))
                   or (f == "monthly" and d.day == last))
        if nominal:
            actual = _prev_business_day(d)
            if start <= actual <= end:
                out.append((d, actual))
        d += _dt.timedelta(days=1)
    return out


def _pay_period(a: dict, nominal: _dt.date) -> tuple[_dt.date, _dt.date]:
    f = a["freq"]
    if f in ("weekly", "biweekly"):
        end = nominal - _dt.timedelta(days=a["lag"])
        return end - _dt.timedelta(days=6 if f == "weekly" else 13), end
    if f == "semi_monthly":
        return nominal.replace(day=1 if nominal.day == 15 else 16), nominal
    return nominal.replace(day=1), nominal


def _net(a: dict, gross: float) -> tuple[float, list[list[str]]]:
    """Net pay and the deduction rows, from the employee's fixed withholding rates."""
    fed, ss, med = round(gross * a["fed_rate"], 2), round(gross * 0.062, 2), round(gross * 0.0145, 2)
    ret = round(gross * a["ret_rate"], 2)
    state, local = _state_tax(a, gross, ret), round(gross * a.get("local_rate", 0.0), 2)
    rows = [["Federal income tax", f"{fed:,.2f}"], ["Social Security", f"{ss:,.2f}"], ["Medicare", f"{med:,.2f}"]]
    if state:
        rows.append(["State income tax", f"{state:,.2f}"])
    if local:
        rows.append([a["local_label"], f"{local:,.2f}"])
    if ret:
        rows.append(["401(k)", f"{ret:,.2f}"])
    return round(gross - fed - ss - med - state - local - ret, 2), rows


def _state_tax(a: dict, gross: float, ret: float) -> float:
    """State withholding for one period under the work state's rule (STATE_TAX)."""
    rule = STATE_TAX.get(a.get("work_state", ""))
    if rule is None:
        return 0.0
    kind, _, allowance = rule
    if kind == "gross":
        return round(gross * a["state_rate"], 2)
    taxable = gross - ret - allowance / PERIODS[a["freq"]]
    return round(max(0.0, taxable) * a["state_rate"], 2)


def _withholding(rng: random.Random, state: str) -> dict:
    """The employee's fixed state and local withholding settings for a work state."""
    out = {"work_state": state, "state_rate": 0.0, "local_rate": 0.0, "local_label": ""}
    rule = STATE_TAX.get(state)
    if rule is not None:
        kind, rate, _ = rule
        out["state_rate"] = (rate if kind in ("gross", "flat") else rng.choice(rate) if kind == "elected"
                             else round(rng.uniform(*rate), 4))
    if state in LOCAL_TAX:
        out["local_label"], rates = LOCAL_TAX[state]
        out["local_rate"] = rng.choice(rates)
    return out


LENDERS = {
    "Mortgage": ["{s} Home Loans", "{s} Mortgage Company", "{s} Mortgage Servicing"],
    "Credit card": ["{s} Card Services", "{s} Bank"],
    "Auto loan": ["{s} Auto Finance", "{s} Credit Union"],
    "Student loan": ["{s} Student Loan Servicing"],
    "Personal loan": ["{s} Finance", "{s} Credit Union"],
    "Store card": ["{s} Store Card"],
    "Line of credit": ["{s} Bank"],
}
DEBT_RANGES = {  # balance range, monthly payment as a share of balance, payment floor
    "Credit card": ((300, 12_000), (0.025, 0.035), 25), "Auto loan": ((4_000, 36_000), (0.018, 0.026), 180),
    "Student loan": ((5_000, 60_000), (0.008, 0.012), 90), "Personal loan": ((1_000, 15_000), (0.025, 0.04), 60),
    "Store card": ((200, 3_000), (0.03, 0.045), 25), "Line of credit": ((1_000, 20_000), (0.02, 0.03), 40),
}


def _party_surnames(apps: list[dict]) -> set[str]:
    """Surnames of the case's parties: the applicants and the firms named after a
    surname (employers, the borrowing business)."""
    return {a["person"]["last"] for a in apps} | {a["employer_printed"].split()[0] for a in apps}


def _outsider(rng: random.Random, avoid: set[str]) -> dict:
    """A person outside the household (HR, loan officer, a co-owner): never shares
    a party's surname, so no unstated family tie (review round 13)."""
    p = person(rng)
    while p["last"] in avoid:
        p = person(rng)
    return p


def _household(rng: random.Random, apps: list[dict], members: list[int] | None = None) -> dict:
    """Housing and liabilities that fit the household's gross income. Only owners
    with a mortgage have a mortgage line (from a mortgage lender) and no rent.
    Lenders and landlords are never named after a party (review round 13). The household
    is the applicants who share the first applicant's address."""
    names = [x for x in SURNAMES if x not in _party_surnames(apps)]
    gross_month = sum(a["salary"] for i, a in enumerate(apps) if members is None or i in members) / 12
    housing = rng.choices(["Rent", "Own with mortgage", "Own (no mortgage)", "Living with family"],
                          weights=[0.42, 0.38, 0.08, 0.12])[0]
    payment = round(gross_month * rng.uniform(0.15, 0.28), 2) if housing in ("Rent", "Own with mortgage") else 0.0
    debts = []
    if housing == "Own with mortgage":
        debts.append({"creditor": rng.choice(LENDERS["Mortgage"]).format(s=rng.choice(names)), "kind": "Mortgage",
                      "balance": round(payment * rng.uniform(110, 260), 2), "payment": payment})
    budget = gross_month * rng.uniform(0.05, 0.15)
    for _ in range(rng.randint(1, 6)):
        kind = rng.choice(sorted(DEBT_RANGES))
        (lo, hi), (plo, phi), floor = DEBT_RANGES[kind]
        bal = round(rng.uniform(lo, hi), 2)
        pay = round(max(floor, bal * rng.uniform(plo, phi)), 2)
        if pay > budget and any(d["kind"] != "Mortgage" for d in debts):
            continue
        budget -= pay
        debts.append({"creditor": rng.choice(LENDERS[kind]).format(s=rng.choice(names)), "kind": kind,
                      "balance": bal, "payment": pay})
    landlord = f"{rng.choice(names)} {rng.choice(['Property Management', 'Apartments', 'Realty'])}"
    return {"housing": housing, "payment": payment, "debts": debts, "landlord": landlord}


def _employer_name(rng: random.Random, avoid: str | set[str] = "") -> tuple[str, str, str]:
    """(name on the application, name as printed on payroll documents, trade). The
    employer never carries an applicant's surname."""
    avoid = {avoid} if isinstance(avoid, str) else set(avoid)
    trade = rng.choice(TRADES)
    base = f"{rng.choice([x for x in SURNAMES if x not in avoid])} {trade}"
    printed = f"{base} {rng.choice(EMPLOYER_SUFFIX)}"
    return (base if rng.random() < 0.5 else printed), printed, trade


def _id_number(rng: random.Random) -> str:
    return "TEST-ID-" + "".join(rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789") for _ in range(6))


def _amt(v: float, style: int = 0) -> str:
    return fmt_amount(v, "USD", style)


class _Doc:
    """A document before ordering: its rendered body and the facts it states."""

    def __init__(self, doc_type: str, label: str, date: _dt.date | None, received: _dt.date, body: str,
                 source: str, facts: dict | None = None, tags: list[str] | None = None):
        self.doc_type, self.label, self.date, self.received = doc_type, label, date, received
        self.body, self.source, self.facts, self.tags = body, source, facts or {}, tags or []
        self.copy_of: _Doc | None = None


# --------------------------------------------------------------- generator

def _add_years(d: _dt.date, years: int) -> _dt.date:
    try:
        return d.replace(year=d.year + years)
    except ValueError:  # 29 February
        return d.replace(year=d.year + years, day=28)


def _payoff_options(hh: dict, earned: float) -> list[tuple[str, float]]:
    """Debt consolidation wording that fits the listed debts, with the balance it pays off
    (review round 19, b-extract-r3train-0527: "two credit card balances" with one card listed)."""
    by_kind: dict[str, list[float]] = {}
    for d in hh["debts"]:
        by_kind.setdefault(d["kind"], []).append(d["balance"])
    out = []
    if len(by_kind.get("Credit card", [])) == 2:
        out.append(("Consolidate two credit card balances", sum(by_kind["Credit card"])))
    if len(by_kind.get("Personal loan", [])) >= 2:
        out.append(("Refinance existing personal loans into one payment", sum(by_kind["Personal loan"])))
    revolving = [b for k in ("Credit card", "Store card", "Personal loan", "Line of credit") for b in by_kind.get(k, [])]
    if len(revolving) >= 2:
        out.append(("Debt consolidation", sum(revolving)))
    cap = max(4_000.0, min(40_000.0, 0.45 * earned))
    return [(t, round(v, 2)) for t, v in out if 2_000 <= v and v * 1.02 + 100 <= cap]


def _purpose_texts(purpose: str, hh: dict, business: bool = False) -> list[str]:
    """Purpose wording the packet can support: no relocation for a new job when no new job is
    shown, and a rental deposit only for renters (review round 19, -0740 and -0172). A business
    loan buys business vehicles, never "New car purchase" (review round 20, -0576)."""
    if purpose == "vehicle_purchase":
        return BUSINESS_VEHICLE if business else [t for t in PURPOSES[purpose] if t not in BUSINESS_VEHICLE]
    texts = [t for t in PURPOSES[purpose] if t not in ("Relocation for a new job", "Pay off store cards and an overdraft")]
    if hh["housing"] != "Rent":
        texts = [t for t in texts if t != "Moving costs and deposit on a rental"]
    return texts or PURPOSES[purpose]


def _applicant(rng: random.Random, case_type: str, idx: int, app_date: _dt.date, address: dict,
               business: str | None, noise: list[str], want_variant: bool, avoid: set[str] = frozenset(),
               allow_initial: bool = True) -> dict:
    p = _outsider(rng, set(avoid))
    middle = rng.choice(MIDDLE) if rng.random() < 0.3 else None
    canonical = f"{p['first']} {p['last']}"
    on_id_title = f"{p['first']} {middle} {p['last']}" if middle else canonical
    has_id = rng.random() < (0.88 if idx == 0 else 0.6)
    id_type = rng.choices(sorted(ID_TYPES), weights=[ID_TYPES[k] for k in sorted(ID_TYPES)])[0]
    upper = id_type in ("drivers_license", "state_id", "passport") and rng.random() < 0.6
    printed = on_id_title.upper() if upper else on_id_title
    app_name = canonical
    variant = initial = False
    if want_variant and has_id:
        # At most one applicant is named by an initial (review round 19, b-extract-r3train-0527:
        # both applicants named by initials only).
        if p["first"] in NICKNAMES and (rng.random() < 0.6 or not allow_initial):
            app_name = f"{NICKNAMES[p['first']]} {p['last']}"
            variant = True
        elif allow_initial:
            app_name = f"{p['first'][0]}. {p['last']}"
            variant = initial = True
    dob = _dt.date(rng.randint(1958, 2002), rng.randint(1, 12), rng.randint(1, 28))
    freq = rng.choices(sorted(PERIODS), weights=[0.15, 0.45, 0.2, 0.2])[0]
    if business:
        employer_app, employer_printed = business, business
        title = rng.choice(TITLES)
        salary = round(rng.uniform(38_000, 165_000) / 100) * 100.0
    else:
        employer_app, employer_printed, trade = _employer_name(rng, set(avoid) | {p["last"]})
        title, lo, hi = rng.choice(TRADE_TITLES[trade])
        salary = round(rng.uniform(lo, hi) / 100) * 100.0
    payroll = {"employer_addr": f"{rng.randint(10, 990)} {rng.choice(['Commerce Way', 'Industrial Parkway', 'Main Street', 'Corporate Drive'])}, "
                                f"{address['city']}, {address['state']}",
               "employee_id": f"E{rng.randint(10000, 99999)}", "fed_rate": rng.uniform(0.08, 0.14),
               **_withholding(rng, address["state"]), "ret_rate": rng.choice([0, 0.03, 0.05, 0.06]),
               "lag": rng.choice([0, 6]), "parity": rng.randint(0, 1),
               "deposit_desc": rng.choice(["PAYROLL DEP", "DIRECT DEP", "ACH CREDIT PAYROLL"])}
    # An identity document that is current on the application date (review round 14,
    # b-extract-r3train-1574 and -1998: licences that expired in 2014 and 2017), with the
    # state's own licence term (round 15).
    valid = (DL_RULES[address["state"]][1] if id_type in ("drivers_license", "state_id")
             else ID_VALID_YEARS[id_type])
    issue = app_date - _dt.timedelta(days=rng.randint(60, valid * 365 - 60))
    issue = max(issue, _add_years(dob, 16) + _dt.timedelta(days=rng.randint(0, 200)))
    return {**payroll, "person": p, "canonical": canonical, "printed": printed, "app_name": app_name, "variant": variant,
            "initial": initial,
            "has_id": has_id, "id_type": id_type, "id_number": _id_number(rng), "dob": dob,
            "id_issue": issue, "id_expiry": _add_years(issue, valid),
            "id_issue_shown": rng.random() < 0.75, "dob_shown": idx == 0 or rng.random() < 0.9, "address": address, "employer_app": employer_app,
            "employer_printed": employer_printed, "freq": freq, "salary": salary,
            "title": title, "hire": app_date - _dt.timedelta(days=rng.randint(400, 4000))}


def _render_application(rng, case_type, apps, business, amount, purpose_text, note, app_date, style,
                        stated, ref, hh) -> str:
    lines = [f"Application reference: {ref}", f"Application date: {fmt_date(app_date, style)}",
             f"Product: {'Small business term loan' if case_type == 'entity' else 'Unsecured personal loan'}"]
    if business:
        lines += [f"Borrower (legal name): {business}", "Entity type: limited liability company"
                  if business.endswith("LLC") else "Entity type: corporation"]
    lines.append(f"Amount requested: {_amt(amount, rng.choice([0, 0, 1]))}")
    lines.append(f"Purpose: {purpose_text if purpose_text else '(left blank)'}")
    if note:
        lines.append(f"{rng.choice(['Anticipated note date', 'Expected note date', 'Note date (scheduled)'])}: "
                     f"{fmt_date(note, style)}")
    for i, a in enumerate(apps):
        role = "Guarantor" if business else ("Primary applicant" if i == 0 else "Co-applicant")
        addr = a["address"]
        dob = fmt_date(a["dob"], style) if a["dob_shown"] else "(not provided)"
        block = [f"{role} {i + 1}", f"  Name: {a['app_name']}", f"  Date of birth: {dob}",
                 f"  Home address: {addr['line1']}", f"  City / State / ZIP: {addr['city']}, {addr['state']} {addr['zip']}",
                 f"  Phone: {phone_for_state(rng, addr['state'])}",
                 f"  Employer: {a['employer_app'] if a['employer_app'] else '(not provided)'}"]
        if a["employer_app"]:
            block.append(f"  Position: {('Owner and ' + a['owner_title'].lower()) if business else a['title']}")
        if i in stated:
            block.append(f"  Stated annual income (gross): {_amt(stated[i], 0)}")
        else:
            block.append("  Stated annual income: see attached documents")
        lines += block
    from ..common import render_table
    pay_text = f", monthly payment {_amt(hh['payment'])}" if hh["payment"] else ""
    lines += ["", f"Housing: {hh['housing']}{pay_text}", "", "Liabilities (monthly payments)"]
    debts = [[d["creditor"], d["kind"], f"{d['balance']:,.2f}", f"{d['payment']:,.2f}"] for d in hh["debts"]]
    lines.append(render_table(["Creditor", "Type", "Balance", "Monthly payment"], debts) if debts else "  None reported")
    lines += ["", "Assets", f"  Checking and savings: {_amt(round(rng.uniform(500, 40_000), 2))}",
              f"  Retirement accounts: {_amt(round(rng.uniform(0, 150_000), 2))}", "",
              "Declarations: applicant(s) certify the information above is true and complete.",
              rng.choice(["Signed electronically.", "Wet signature on file.", "E-signed via portal."])]
    return "\n".join(lines)


def _render_id(rng, a, style) -> tuple[str, list[str]]:
    t = a["id_type"]
    # US cards print dates as MM/DD/YYYY (review round 14, b-extract-r3train-1998: a WA
    # licence with ISO dates); passports use their own day-month-year style.
    style = "short" if t == "passport" else "us" if t in ("drivers_license", "state_id", "residence_permit") else style
    dob = fmt_date(a["dob"], style)
    iss = fmt_date(a["id_issue"], style)
    exp = fmt_date(a["id_expiry"], style)
    if t == "passport":
        dob, iss, exp = dob.upper(), iss.upper(), exp.upper()
    addr = a["address"]
    head = {"drivers_license": f"STATE OF {addr['state']}  DRIVER LICENSE", "state_id": f"STATE OF {addr['state']}  IDENTIFICATION CARD",
            "passport": "PASSPORT  Type P  Issuing country: USA (specimen)", "residence_permit": "PERMANENT RESIDENT CARD",
            "national_id_card": "NATIONAL IDENTITY CARD"}[t]
    num_label = {"drivers_license": "DL NO", "state_id": "ID NO", "passport": "Passport No.",
                 "residence_permit": "USCIS #", "national_id_card": "Card No."}[t]
    lines = [head, f"{num_label}: {a['id_number']}", f"Name: {a['printed']}", f"DOB: {dob}"]
    if t in ("drivers_license", "state_id"):
        lines.append(f"ADDRESS: {addr['line1'].upper()}, {addr['city'].upper()} {addr['state']} {addr['zip']}")
        cls = DL_RULES[addr["state"]][0] if t == "drivers_license" else "ID"
        lines.append((f"CLASS: {cls}  " if cls else "") + f"SEX: {rng.choice('FMX')}  HGT: 5-{rng.randint(0, 11):02d}")
    if a["id_issue_shown"]:
        lines.append(f"Issued: {iss}    Expires: {exp}")
    else:
        lines.append(f"Expires: {exp}")
    lines.append("[image of holder]  [signature]")
    protect = [a["id_number"], a["printed"], dob, head]
    if a["id_issue_shown"]:
        protect.append(iss)
    return "\n".join(lines), protect


def _reg_rate(base: float, hours: float) -> str:
    """A four-decimal hourly rate whose product with the hours rounds to the period pay;
    blank, as on many salaried stubs, when no such rate exists (173.33 monthly hours)."""
    r = round(base / hours, 4)
    for step in (0, 1, -1, 2, -2):
        if round(hours * (r + step / 10000) + 1e-9, 2) == base:
            return f"{r + step / 10000:.4f}"
    return ""


def _cents(x: float) -> float:
    """Half-up to the cent, as a payroll clerk rounds 7.5 x 41.61 = 312.075 to 312.08."""
    return math.floor(x * 100 + 0.5 + 1e-7) / 100


def _ot_rate(a: dict) -> float:
    return round(round(a["salary"] / 2080, 2) * 1.5, 2)


def _render_stub(rng, a, nominal: _dt.date, pay: _dt.date, gross: float, ytd_gross: float, ytd_ot: float,
                 style: int, date_st: str, ytd_net: float) -> tuple[str, float]:
    start, end = _pay_period(a, nominal)
    hours = {"weekly": 40, "biweekly": 80, "semi_monthly": 86.67, "monthly": 173.33}[a["freq"]]
    base = round(a["salary"] / PERIODS[a["freq"]], 2)
    ot = round(gross - base, 2)
    ot_rate = _ot_rate(a)
    net, ded_rows = _net(a, gross)
    # Hours x rate gives the amount on every row (review round 14, b-extract-r3train-1574:
    # 3.06 x 31.59 shown as 96.58). Overtime is whole quarter hours at a cent rate.
    earn_rows = ([["Salary", "", "", f"{base:,.2f}", f"{ytd_gross - ytd_ot:,.2f}"]] if a.get("owner_title") else
                 [["Regular", f"{hours:.2f}", _reg_rate(base, hours), f"{base:,.2f}", f"{ytd_gross - ytd_ot:,.2f}"]])
    if ot > 0:
        earn_rows.append(["Overtime", f"{ot / ot_rate:.2f}", f"{ot_rate:.2f}", f"{ot:,.2f}", f"{ytd_ot:,.2f}"])
    from ..common import render_table
    lines = [a["employer_printed"], a["employer_addr"],
             f"Employee: {a['canonical']}    Employee ID: {a['employee_id']}",
             f"Pay period: {fmt_date(start, date_st)} - {fmt_date(end, date_st)}",
             f"Pay date: {fmt_date(pay, date_st)}    Pay frequency: {rng.choice(FREQ_TEXT[a['freq']])}",
             "", render_table(["Earnings", "Hours", "Rate", "Current", "YTD"], earn_rows), "",
             render_table(["Deductions", "Current"], ded_rows), "",
             f"Gross pay (current): {_amt(gross, style)}",
             f"Net pay: {_amt(net, style)}    Paid by direct deposit",
             f"YTD gross: {_amt(ytd_gross, style)}    YTD net: {_amt(ytd_net, style)}"]
    return "\n".join(lines), net


STREAMING = [("STREAMFLIX", 15.49), ("TUNEBOX MUSIC", 10.99), ("CLOUDDRIVE STORAGE", 2.99),
             ("NEWSPAPER DIGITAL", 7.99), ("VIDEOHUB PREMIUM", 22.99)]
VARIABLE = {"grocery": ((25, 220), 30), "fuel": ((25, 75), 18), "pharmacy": ((8, 60), 6),
            "cafe": ((6, 45), 16), "ATM WITHDRAWAL": ((20, 200), 8), "TRANSFER TO SAVINGS": ((100, 500), 6),
            "hardware": ((12, 160), 6)}
# A household shops at a few regular places near home (review round 16, reviewer V: a new
# "GROCERY OUTLET #nnn" or "CAFE nnn" number on almost every line). Each statement draws a
# small set of local merchants and reuses them; a chain keeps one store number. Payees are
# never gold.
MERCHANTS = {
    "grocery": ["HARVEST FRESH MARKET", "VALLEY FOODS", "GREENLEAF GROCERS", "SUNRISE SUPERMARKET",
                "HOMETOWN FOODS", "FRESHWAY MARKET", "PRAIRIE FOODS", "MAPLE LEAF MARKET", "COUNTY LINE FOODS",
                "SAV-MOR GROCERY"],
    "fuel": ["QUIKFILL", "ROADRUNNER FUEL", "SUMMIT GAS", "EXPRESS FUEL MART", "CROSSROADS GAS", "STAR STOP FUEL",
             "PIONEER PETROLEUM"],
    "pharmacy": ["CORNER DRUG", "WELLCARE PHARMACY", "MAIN ST PHARMACY", "FAMILY RX", "PARKSIDE APOTHECARY"],
    "cafe": ["BEAN THERE COFFEE", "DAILY GRIND CAFE", "LUCKY NOODLE", "TACO CORNER", "PIZZA PALACE",
             "BLUE PLATE DINER", "GOLDEN WOK", "MAIN ST BAGELS", "SMOKEHOUSE BBQ", "THE SANDWICH SHOP",
             "SUNNY SIDE CAFE", "BURGER BARN"],
    "hardware": ["HANDY HARDWARE", "BUILDRIGHT HOME CENTER", "TOOLBOX HARDWARE", "VALLEY LUMBER & SUPPLY"],
}
MERCHANT_COUNT = {"grocery": (1, 2), "fuel": (1, 2), "pharmacy": (1, 1), "cafe": (2, 4), "hardware": (1, 1)}
CARD_PREFIX = ["POS ", "DEBIT CARD PURCHASE ", "CHECKCARD ", ""]
UTILITIES = ["CONSOLIDATED POWER", "TRISTATE ELECTRIC", "NORTHERN GAS CO", "COUNTY ELECTRIC COOP",
             "METRO WATER & SEWER", "PEOPLES ENERGY CO"]
CARRIERS = ["SKYLINE WIRELESS", "NOVA MOBILE", "BEACON CELLULAR", "CLEARWAVE MOBILE"]


def _household_merchants(rng, city: str, state: str) -> dict[str, list[tuple[str, float]]]:
    """{kind: [(descriptor, weight)]}: the household's regular merchants, the first one most used."""
    prefix = rng.choice(CARD_PREFIX)
    out = {}
    for kind, names in MERCHANTS.items():
        lo, hi = MERCHANT_COUNT[kind]
        picks = rng.sample(names, rng.randint(lo, hi))
        rows = []
        for j, name in enumerate(picks):
            store = f" #{rng.randint(100, 4999):04d}" if kind in ("grocery", "fuel", "pharmacy") and rng.random() < 0.5 else ""
            town = city.upper()[:13] if j == 0 or rng.random() < 0.6 else rng.choice(["", city.upper()[:13]])
            rows.append((f"{prefix}{name}{store} {town} {state}".replace("  ", " ").strip(), 3.0 if j == 0 else 1.0))
        out[kind] = rows
    return out


def _render_bank(rng, apps, hh: dict, start: _dt.date, end: _dt.date, date_st: str, stub_gross: dict,
                 members: list[int] | None = None) -> str:
    """A checking statement whose payroll credits are each employee's net pay on
    each pay date, and whose spending stays within the household's income. A joint account
    holds only applicants who live at one address (review round 19, b-extract-r3train-2251
    and -0172: guarantors in two states sharing one joint account and one rent)."""
    from ..common import render_table
    members = list(range(len(apps))) if members is None else members
    holder = " and ".join(apps[i]["canonical"] for i in members)
    events = []        # (date, order, description, debit, credit)
    income = 0.0
    for i, a in enumerate(apps):
        if i not in members:
            continue
        base = round(a["salary"] / PERIODS[a["freq"]], 2)
        for _, actual in _pay_schedule(a, start + _dt.timedelta(days=1), end):
            net = _net(a, stub_gross.get((i, actual), base))[0]
            income += net
            events.append((actual, 0, f"{a['deposit_desc']} {a['employer_printed'].upper()[:24]}", 0.0, net))
    months = []
    d = start.replace(day=1)
    while d <= end:
        months.append(d)
        d = (d + _dt.timedelta(days=32)).replace(day=1)
    phone = round(rng.uniform(45, 140), 2)
    subs = rng.sample(STREAMING, rng.randint(1, 3))
    utility_day, phone_day = rng.randint(8, 20), rng.randint(10, 26)
    home = apps[0]["address"]
    utility, carrier = rng.choice(UTILITIES), rng.choice(CARRIERS)
    regular = _household_merchants(rng, home["city"], home["state"])
    debt_days = [3 if debt["kind"] == "Mortgage" else rng.randint(5, 25) for debt in hh["debts"]]
    sub_days = [rng.randint(1, 28) for _ in subs]
    fixed = []
    for m in months:
        last = calendar.monthrange(m.year, m.month)[1]
        if hh["housing"] == "Rent":
            fixed.append((m.replace(day=1), f"RENT PMT {hh['landlord'].upper()[:22]}", hh["payment"]))
        for debt, day in zip(hh["debts"], debt_days):
            fixed.append((m.replace(day=min(last, day)), f"{debt['creditor'].upper()[:26]} PAYMENT", debt["payment"]))
        fixed.append((m.replace(day=min(last, phone_day)), f"{carrier} AUTOPAY", phone))
        fixed.append((m.replace(day=min(last, utility_day)), f"{utility} AUTOPAY", round(rng.uniform(60, 240), 2)))
        for (name, price), day in zip(subs, sub_days):
            fixed.append((m.replace(day=day), name, price))
    for day, desc, amount in fixed:
        day = _next_bank_day(day)    # an ACH debit due on a weekend or holiday posts the next bank day
        if start < day <= end:
            events.append((day, 1, desc, amount, 0.0))
    span = (end - start).days
    budget = income * rng.uniform(0.70, 0.95) - sum(e[3] for e in events)
    kinds = sorted(VARIABLE)
    for _ in range(rng.randint(8, 30) * span // 30):
        kind = rng.choices(kinds, weights=[VARIABLE[k][1] for k in kinds])[0]
        value = round(rng.uniform(*VARIABLE[kind][0]), 2)
        if kind in ("ATM WITHDRAWAL", "TRANSFER TO SAVINGS"):
            value = float(max(20, round(value / 20) * 20))
        if kind in regular:
            names, weights = zip(*regular[kind])
            desc = rng.choices(names, weights=weights)[0]
        else:
            desc = kind
        day = start + _dt.timedelta(days=rng.randint(1, span))
        if day in FED_HOLIDAYS and day < end:    # card spending is quiet on Christmas or New Year's Day
            day += _dt.timedelta(days=1)
        if value <= budget:
            budget -= value
            events.append((day, 2, desc, value, 0.0))
    events.sort(key=lambda e: (e[0], e[1], e[2]))
    running, low = 0.0, 0.0
    for e in events:
        running += e[4] - e[3]
        low = min(low, running)
    bal = round(-low + rng.uniform(250, 2500), 2)    # the account never dips below a small cushion
    opening = bal
    rows = []
    for day, _, desc, debit, credit in events:
        bal = round(bal - debit + credit, 2)
        rows.append([fmt_date(day, date_st), desc, f"{debit:,.2f}" if debit else "", f"{credit:,.2f}" if credit else "",
                     f"{bal:,.2f}"])
    acct = f"****{rng.randint(1000, 9999)}"
    return "\n".join([
        "Example Community Bank (specimen)", f"Account holder(s): {holder}", f"Checking account {acct}",
        f"Statement period: {fmt_date(start + _dt.timedelta(days=1), date_st)} to {fmt_date(end, date_st)}",
        f"Opening balance: {_amt(opening)}", "",
        render_table(["Date", "Description", "Debit", "Credit", "Balance"], rows), "",
        f"Closing balance: {_amt(bal)}"])


def _render_letter(rng, a, date: _dt.date, date_st: str, avoid: set[str] = frozenset()) -> str:
    hr = _outsider(rng, set(avoid))
    return "\n".join([
        a["employer_printed"], a["employer_addr"], f"Human Resources | hr@{a['employer_printed'].split()[0].lower()}.example.com", "",
        fmt_date(date, date_st), "", "To whom it may concern,", "",
        f"This letter confirms that {a['canonical']} has been employed by {a['employer_printed']} since "
        f"{fmt_date(a['hire'], date_st)} as a full-time {a['title']}. "
        f"{rng.choice(['Their current annual base salary is', 'Current base salary (annual):', 'Annual base compensation is'])} "
        f"{_amt(a['salary'])}. Bonus and overtime are not guaranteed and are not included in this figure.",
        "", "Please contact the HR office with any further questions.", "", "Sincerely,", hr["full"],
        "HR Generalist"])


def _render_bo(rng, business, owners, date: _dt.date, date_st: str) -> str:
    from ..common import render_table
    rows = []
    for o in owners:
        pct = o["percent_text"]
        rows.append([o["name"], o["title"], f"{pct}%" if pct != "" else "", o["control_text"]])
    return "\n".join([
        "CERTIFICATION REGARDING BENEFICIAL OWNERS OF LEGAL ENTITY CUSTOMERS (summary)",
        f"Legal name of entity: {business}",
        "Section I: individuals owning 25 percent or more, and Section II: one individual with significant control, as listed by the certifying person.",
        "", render_table(["Name", "Title", "Ownership %", "Control person"], rows), "",
        f"Certified by: {owners[0]['name']}", f"Date of certification: {fmt_date(date, date_st)}"])


COVER_OPENERS = ["Attached is the application package for {who}.", "Please find the full package for {who} attached.",
                 "Sending over {who}'s application with supporting documents.",
                 "Package for {who} is complete and ready for underwriting.",
                 "{who}: application and supporting documents attached for review."]


def _render_cover(rng, apps, business, amount, note, date: _dt.date, date_st: str, states_amount: bool,
                  role: str = "loan officer", by_customer: bool = False, has_scans: bool = False,
                  ctx: dict | None = None) -> str:
    ctx = ctx or {}
    officer = _outsider(rng, _party_surnames(apps))
    who = business or " and ".join(a["app_name"] for a in apps)
    body = ([f"Date: {fmt_date(date, date_st)}"] if date else []) + [
        rng.choice(["To: Underwriting queue", "To: Consumer underwriting", "To: Credit desk"]) if not business
        else rng.choice(["To: Underwriting queue", "To: Business banking credit", "To: Small business underwriting"]),
        f"From: {officer['full']}, {role}", "", rng.choice(COVER_OPENERS).format(who=who)]
    if states_amount:
        body.append(rng.choice(["Requested amount is {a}.", "The customer is asking for {a}.",
                                "Loan amount requested: {a}."]).format(a=_amt(amount)))
    if note:
        body.append(rng.choice(["Closing and note signing are scheduled for {d}.",
                                "We are targeting note signing on {d}.",
                                "Note signing is booked for {d}."]).format(d=fmt_date(note, date_st)))
    # Only what the package shows (review round 14, b-extract-r3train-1574: "uploaded by the
    # customer" beside a branch scan and a statement emailed by the broker), and not one stock
    # line on every note (round 15, -2090 and -2382: "Customer asked for a quick turnaround.").
    closers = ["Let me know if you need anything else from the customer.", "Happy to discuss on a call if anything is unclear.",
               "Please send any conditions to me and I will collect them.",
               "I can get anything missing from the customer within a day or two.",
               "Call me if the file needs more before it goes to credit."]
    if note and ctx.get("days_to_note", 99) <= 30:
        closers += ["Customer asked for a quick turnaround.", "Timing is tight, so an early look would help."]
    if by_customer:
        closers.append("Pay stubs and the bank statement were uploaded by the customer.")
    if has_scans:
        closers.append("Please review the identity scans; quality is poor on one page.")
    if ctx.get("joint"):
        closers.append("Both applicants signed the application and will attend closing.")
    if ctx.get("business"):
        closers += ["The ownership certification is in the package.",
                    "The guarantor's pay stubs come from the business payroll."]
    if ctx.get("letter"):
        closers.append("The employer sent the verification letter directly.")
    if ctx.get("branch") and role == "loan officer":
        closers.append("I met the customer at the branch to take the scans.")
    if ctx.get("purpose") == "debt_consolidation":
        closers.append("The customer wants the cards paid off directly at funding.")
    if ctx.get("purpose") == "vehicle_purchase":
        closers.append("The dealer's buyer's order will follow before closing.")
    picked = rng.sample(closers, min(len(closers), rng.choice([1, 1, 2])))
    body += picked
    return "\n".join(body)


def generate(rng: random.Random) -> dict:
    case_type = rng.choices(sorted(CASE_TYPES), weights=[CASE_TYPES[k] for k in sorted(CASE_TYPES)])[0]
    layout = rng.choice(LAYOUTS)
    noise = ["ocr"]
    mixed = rng.random() < 0.5
    if mixed:
        noise.append("mixed_date_formats")
    want_variant = rng.random() < 0.3
    want_stale = rng.random() < 0.3
    want_dup = rng.random() < 0.2
    for flag, op in ((want_variant, "name_variant"), (want_stale, "stale_document"),
                     (want_dup, "duplicate_attachment")):
        if flag:
            noise.append(op)
    base_style = date_style(rng)

    def st() -> str:
        return date_style(rng) if mixed else base_style

    app_date = date_between(rng, BASE_DATE + _dt.timedelta(days=150), 300)
    # Closings and note signings happen on bank days (review round 17, -1470: a Sunday signing).
    note = _next_bank_day(app_date + _dt.timedelta(days=rng.randint(21, 60)))
    note_in = rng.choices(["application", "cover", "both", "none"], weights=[0.30, 0.13, 0.12, 0.45])[0]
    if layout == "cover_first" and note_in == "application":
        note_in = rng.choice(["application", "both"])
    business = None
    if case_type == "entity":
        business = f"{rng.choice(SURNAMES)} {rng.choice(TRADES)} {rng.choice(['LLC', 'Inc.', 'LLC', 'Corp.'])}"
    n_apps = 2 if case_type == "joint" or (case_type == "entity" and rng.random() < 0.35) else 1
    home = us_address(rng)
    apps = []
    for i in range(n_apps):
        addr = home if (case_type == "joint" and rng.random() < 0.8) or i == 0 else us_address(rng)
        # No party shares a surname with another: applicants, their employers and the
        # business (no family tie is ever stated).
        taken = _party_surnames(apps) | ({business.split()[0]} if business else set())
        apps.append(_applicant(rng, case_type, i, app_date, addr, business, noise,
                               want_variant and (i == 0 or rng.random() < 0.3), taken,
                               allow_initial=not any(a["initial"] for a in apps)))
    if want_variant and not any(a["variant"] for a in apps):
        noise.remove("name_variant")
    if business and len(apps) > 1:
        apps[1]["employer_addr"] = apps[0]["employer_addr"]    # one employer, one address
        # withholding follows the employer's state
        if apps[1]["work_state"] != apps[0]["work_state"]:
            apps[1].update(_withholding(rng, apps[0]["work_state"]))
    if business:
        # Guarantors are owner-officers: each is in the ownership certification with the title
        # the application gives, draws a salary (no hourly weekly pay with overtime), and two
        # owners draw roughly the same pay (review round 19, b-extract-r3train-2251 and -1297).
        lead, _ = OWNER_TITLES[_entity_kind(business)]
        for i, a in enumerate(apps):
            a["owner_title"] = lead if i == 0 else rng.choice(OFFICER_TITLES[_entity_kind(business)])
            a["title"] = a["owner_title"]
            if a["freq"] == "weekly":
                a["freq"] = rng.choice(["biweekly", "semi_monthly", "monthly"])
        if len(apps) > 1:
            apps[1]["salary"] = round(apps[0]["salary"] * rng.uniform(0.8, 1.0) / 100) * 100.0
    household = [i for i, a in enumerate(apps) if a["address"] == apps[0]["address"]]
    hh = _household(rng, apps, household)
    # The purpose fits the borrower (review round 15, b-extract-r3train-2090: renters asking for
    # "Basement waterproofing and finishing"): only owners improve a home, and tuition is for
    # applicants of study age.
    personal = ["vehicle_purchase", "debt_consolidation", "education", "medical", "other"]
    if hh["housing"].startswith("Own"):
        personal.insert(2, "home_improvement")
    if app_date.year - apps[0]["dob"].year >= 50:
        personal.remove("education")
    purpose = "business" if business and rng.random() < 0.85 else rng.choice(personal)
    if business and purpose not in ("business", "vehicle_purchase"):
        purpose = "vehicle_purchase"
    earned = sum(a["salary"] for a in apps)
    payoff = _payoff_options(hh, earned) if purpose == "debt_consolidation" else []
    if purpose == "debt_consolidation" and not payoff:
        purpose = rng.choice([x for x in personal if x != "debt_consolidation"])
    if payoff:
        purpose_text, owed = rng.choice(payoff)
    else:
        purpose_text = rng.choice(_purpose_texts(purpose, hh, bool(business)))
    if rng.random() < 0.08:
        purpose, purpose_text = UNKNOWN, ""
    # An unsecured personal ask stays within what the purpose costs and what the household
    # earns (round 15, -1071: $45,100 unsecured on $49,800 income).
    lo, hi = PERSONAL_AMOUNT.get(purpose, (3_000, 40_000))
    hi = max(lo + 1_000, min(hi, 0.45 * earned))
    amount = (round(rng.uniform(*((60_000, 280_000) if purpose == "vehicle_purchase" else (50_000, 750_000))) / 500) * 500.0
              if business
              else round(rng.uniform(lo, hi) / 100) * 100.0)
    if payoff and purpose == "debt_consolidation":
        # A consolidation loan pays off the debts it names, plus at most a small fee (review
        # round 19, b-extract-r3train-0527: $38,400 asked against $31,008.61 of listed debt).
        amount = math.ceil(owed * rng.uniform(1.0, 1.02) / 100) * 100.0
    stated = {}
    for i, a in enumerate(apps):
        roll = rng.random()
        if roll < 0.70:
            stated[i] = a["salary"]
        elif roll < 0.85:
            stated[i] = round(a["salary"] * rng.uniform(1.12, 1.35) / 100) * 100.0
    ref = f"LA-{app_date.year}-{rng.randint(100000, 999999)}"    # round 15: "LA-2026-..." on a 2027 application
    # A broker-introduced case is the only one with documents emailed by a broker (round 15,
    # -1071: a direct application whose bank extract came as "Email from broker").
    via_broker = rng.random() < 0.3
    sources = SOURCES if via_broker else [x for x in SOURCES if x != "Email from broker"]

    docs: list[_Doc] = []
    src = lambda: rng.choice(sources)  # noqa: E731
    recv = lambda d: (d or app_date) + _dt.timedelta(days=rng.randint(0, 6))  # noqa: E731
    app_recv = app_date + _dt.timedelta(days=rng.randint(0, 3))
    app_facts = {"amount": True, "purpose": purpose != UNKNOWN, "note": note_in in ("application", "both"),
                 "business": bool(business)}
    s_app = st()
    application = _Doc("application_summary", rng.choice(DOC_TYPE_LABEL["application_summary"]), app_date, app_recv,
                       _render_application(rng, case_type, apps, business, amount, purpose_text,
                                           note if app_facts["note"] else None, app_date, s_app, stated, ref, hh),
                       "Loan origination system", app_facts)
    application.style = s_app
    docs.append(application)
    for i, a in enumerate(apps):
        if not a["has_id"]:
            continue
        s = st()
        body, protect = _render_id(rng, a, s)
        body = scanned(rng, body, protect, rate=rng.uniform(0.02, 0.05))
        d = _Doc("identity_document", ID_LABEL[a["id_type"]], a["id_issue"] if a["id_issue_shown"] else None,
                 recv(None), body, rng.choice(["Branch scan", "Customer upload portal", "Mobile app upload"]),
                 {"applicant": i}, ["scanned"])
        d.style = s
        docs.append(d)
    stubs = []
    stub_gross: dict = {}
    for i, a in enumerate(apps):
        n_stubs = 2 if i == 0 else (rng.choice([0, 1]) if business else rng.choice([1, 2]))
        cutoff = app_date - _dt.timedelta(days=rng.randint(0, 20))
        year_sched = _pay_schedule(a, _dt.date(cutoff.year - 1, 1, 1), cutoff)
        chosen = year_sched[-n_stubs:][::-1] if n_stubs else []
        if want_stale and i == 0 and len(chosen) == 2:
            # The customer uploaded an old stub instead of the previous one.
            old = minus_months(note, rng.randint(5, 8))
            chosen[-1] = [x for x in year_sched if x[1] <= old][-1]
        base = round(a["salary"] / PERIODS[a["freq"]], 2)
        ot_by_date = {pay: (_cents(rng.randint(4, 48) * 0.25 * _ot_rate(a)) if rng.random() < 0.3 and not business
                            else 0.0)
                      for _, pay in chosen}
        net_base = _net(a, base)[0]
        for nominal, pay in chosen:
            gross = round(base + ot_by_date[pay], 2)
            stub_gross[(i, pay)] = gross
            n_year = sum(1 for _, x in year_sched if x.year == pay.year and x <= pay)
            ytd_ot = round(sum(v for k, v in sorted(ot_by_date.items()) if k.year == pay.year and k <= pay), 2)
            ytd_gross = round(base * n_year + ytd_ot, 2)
            # YTD net is the sum of the period nets, so consecutive stubs differ by exactly
            # one net pay (review round 14: YTD net drifting by 2 to 3 cents).
            ot_ytd = [v for k, v in ot_by_date.items() if k.year == pay.year and k <= pay and v]
            ytd_net = round(net_base * (n_year - len(ot_ytd)) + sum(_net(a, round(base + v, 2))[0] for v in ot_ytd), 2)
            s = st()
            sty = rng.choice([0, 0, 1])
            body, net = _render_stub(rng, a, nominal, pay, gross, ytd_gross, ytd_ot, sty, s, ytd_net)
            tags = []
            if rng.random() < 0.25:
                body = scanned(rng, body, [a["employer_printed"], _amt(gross, sty), fmt_date(pay, s), a["canonical"],
                                           a["employee_id"], a["employer_addr"], _amt(net, sty)]
                               + FREQ_TEXT[a["freq"]], rate=0.015)
                tags.append("scanned")
            d = _Doc("pay_stub", rng.choice(DOC_TYPE_LABEL["pay_stub"]), pay, recv(None), body, src(),
                     {"applicant": i, "gross": money_str(gross), "net": money_str(net), "freq": a["freq"],
                      "payer": a["employer_printed"]}, tags)
            d.style = s
            docs.append(d)
            stubs.append(d)
    s = st()
    bank_end = app_date - _dt.timedelta(days=rng.randint(5, 40))
    # Whole calendar months, so every monthly payment falls in the period once per month (review
    # round 17, -1470: a 12/03 to 01/02 statement with no mortgage payment due on the 3rd).
    bank_start = minus_months(bank_end, 2 if rng.random() < 0.35 else 1)
    bank = _Doc("bank_statement", rng.choice(DOC_TYPE_LABEL["bank_statement"]), bank_end, recv(None),
                _render_bank(rng, apps, hh, bank_start, bank_end, s, stub_gross, household), src())
    docs.append(bank)
    optional = []
    if business:
        s = st()
        owners = _owners(rng, apps, business)
        cert = app_date - _dt.timedelta(days=rng.randint(0, 10))
        docs.append(_Doc("beneficial_ownership_table", rng.choice(DOC_TYPE_LABEL["beneficial_ownership_table"]),
                             cert, recv(None), _render_bo(rng, business, owners, cert, s), src(),
                             {"owners": owners, "business": True}))
    else:
        owners = []
    letter_for = [i for i, a in enumerate(apps) if not business and rng.random() < 0.35]
    for i in letter_for:
        s = st()
        # The lender asks the employer to verify employment once the application is in, and HR
        # emails the letter back a few days later (review round 16, reviewer V: letters dated two
        # to three weeks before the application, b-extract-r3train-2377 and -0907).
        # HR writes on a bank day (review round 19, b-extract-r3train-0740: a letter dated Saturday).
        ld = _next_bank_day(app_date + _dt.timedelta(days=rng.randint(1, 7)))
        optional.append(_Doc("employer_letter", rng.choice(DOC_TYPE_LABEL["employer_letter"]), ld,
                             ld if rng.random() < 0.5 else _next_bank_day(ld + _dt.timedelta(days=1)),
                             _render_letter(rng, apps[i], ld, s, _party_surnames(apps)), "Email from employer",
                             {"applicant": i, "salary": money_str(apps[i]["salary"]), "payer": apps[i]["employer_printed"]}))
    want_cover = layout == "cover_first" or note_in in ("cover", "both") or rng.random() < 0.25
    cover = None
    if want_cover:
        s = st()
        # The note covers the package, so it is written once the last document is in, and
        # it arrives the way its author sends it (review round 14, b-extract-r3train-1998: a
        # "Loan officer note" as an "Email from broker", dated before the stubs arrived).
        cd = max(d.received for d in docs + optional) + _dt.timedelta(days=rng.randint(0, 2))
        states_amount = rng.random() < 0.5
        dated = rng.random() < 0.65
        by_broker = via_broker
        label = rng.choice(["Broker cover note", "Cover note"] if by_broker else ["Loan officer note", "Cover note"])
        uploads = [d.source for d in docs if d.doc_type in ("pay_stub", "bank_statement")]
        ctx = {"joint": len(apps) > 1 and not business, "business": bool(business),
               "letter": bool(optional), "branch": any(d.source == "Branch scan" for d in docs),
               "purpose": purpose, "days_to_note": (note - cd).days}
        cover = _Doc("cover_note", label, cd if dated else None, cd,
                     _render_cover(rng, apps, business, amount, note if note_in in ("cover", "both") else None,
                                   cd if dated else None, s, states_amount,
                                   ("business loan broker" if business else "loan broker") if by_broker else "loan officer",
                                   all(x in ("Customer upload portal", "Mobile app upload") for x in uploads),
                                   any(d.doc_type == "identity_document" for d in docs), ctx),
                     "Email from broker" if by_broker else "Loan origination system",
                     {"amount": states_amount, "note": note_in in ("cover", "both")})
        if note_in == "cover":
            cover.facts["note"] = True
    # Assemble within the 8-document cap: drop optional documents first.
    core = docs + optional
    while len(core) + (1 if cover else 0) > 8 and optional:
        core.remove(optional.pop())
    if len(core) + (1 if cover else 0) > 8 and cover is not None and layout != "cover_first":
        cover = None
    while len(core) + (1 if cover else 0) > 8:
        extra = [d for d in core if d.doc_type == "pay_stub" and d.facts["applicant"] > 0]
        if not extra:
            extra = [d for d in core if d.doc_type == "pay_stub"][1:]
        core.remove(extra[-1])
    if cover is None and note_in == "cover":
        note_in = "none"
    if layout == "application_first":
        ordered = core + ([cover] if cover else [])
    elif layout == "cover_first":
        ordered = ([cover] if cover else []) + core
    else:
        rest = core[1:] + ([cover] if cover else [])
        rng.shuffle(rest)
        pos = rng.randint(0, min(2, len(rest)))
        ordered = rest[:pos] + [core[0]] + rest[pos:]
    if want_dup and len(ordered) < 8:
        orig = rng.choice([d for d in ordered if d.doc_type in ("pay_stub", "bank_statement")])
        dup = _Doc(orig.doc_type, orig.label, orig.date, orig.received + _dt.timedelta(days=rng.randint(0, 3)),
                   orig.body, rng.choice(sources), dict(orig.facts), list(orig.tags) + ["duplicate"])
        dup.style = getattr(orig, "style", base_style)
        dup.copy_of = orig
        ordered.insert(rng.randint(ordered.index(orig) + 1, len(ordered)), dup)
    elif want_dup:
        noise.remove("duplicate_attachment")
    if want_stale and not any(d.doc_type == "pay_stub" and d.date and d.date < minus_months(note, DOC_AGE_MONTHS)
                              for d in ordered):
        noise.remove("stale_document")
    if not any(d.doc_type == "identity_document" for d in ordered):
        noise.remove("ocr")

    packet_docs = [Doc(d.label, fmt_date(d.received, rng.choice(["iso", "us", "long"])), d.source, d.body)
                   for d in ordered]
    text = assemble(packet_docs)
    pos = {id(d): k for k, d in enumerate(ordered, start=1)}

    def first(pred) -> int | None:
        ks = [pos[id(d)] for d in ordered if pred(d)]
        return min(ks) if ks else None

    # source_document is the earliest document whose text states the value, as the prompt says
    # (review round 17, b-extract-r3train-1470: a cover note first in the packet names the business,
    # so the business name comes from it, not from the application behind it).
    bodies = [b.split("\n", 1)[1] if "\n" in b else "" for b in split_documents(text)]

    def first_stating(value: str, kind: str, fallback: int | None) -> int | None:
        # A name counts only as written (an upper-case payroll descriptor on a statement does not
        # state the legal name); dates and amounts in any written form.
        ks = [k for k, b in enumerate(bodies, start=1)
              if (value in " ".join(b.split()) if kind == "name" else appears(value, b, kind))]
        return ks[0] if ks else fallback

    target = {}
    k_bus = first_stating(business, "name", first(lambda d: d.facts.get("business"))) if business else None
    target["business_name"] = sv(business or UNKNOWN, k_bus)
    target["loan_amount_requested"] = sv(money_str(amount), first_stating(money_str(amount), "amount",
                                                                          first(lambda d: d.facts.get("amount"))))
    # The same earliest-exact-text rule for every wrapped field without a per-field document rule
    # (lead answer Q65): the purpose is stated where its words are written.
    target["loan_purpose"] = sv(purpose, first_stating(purpose_text, "name", pos[id(application)])
                                if purpose != UNKNOWN else None)
    note_k = first(lambda d: d.facts.get("note"))
    note_k = first_stating(note.isoformat(), "date", note_k) if note_k else None
    target["note_date"] = sv(note.isoformat() if note_k else UNKNOWN, note_k)
    k_app = pos[id(application)]
    applicants, consistency = [], []
    for i, a in enumerate(apps):
        k_id = next((pos[id(d)] for d in ordered if d.doc_type == "identity_document" and d.facts.get("applicant") == i), None)
        addr = a["address"]
        row = {
            "full_name": sv(a["printed"], k_id) if k_id else sv(a["app_name"], k_app),
            "date_of_birth": sv(a["dob"].isoformat() if a["dob_shown"] else UNKNOWN, k_app if a["dob_shown"] else None),
            "id_document_type": sv(a["id_type"] if k_id else UNKNOWN, k_id),
            "id_document_number": sv(a["id_number"] if k_id else UNKNOWN, k_id),
            "address_line1": sv(addr["line1"], k_app),
            "city": sv(addr["city"], k_app),
            "postcode_or_zip": sv(addr["zip"], k_app),
            "employer": sv(a["employer_app"] or UNKNOWN, k_app if a["employer_app"] else None),
        }
        applicants.append(row)
        if a["variant"] and k_id:
            consistency.append({"field": f"applicants[{i}].full_name", "documents": sorted([k_app, k_id]),
                                "authoritative_document": k_id, "rule": "identity_document_wins"})
    target["applicants"] = applicants
    k_bo = first(lambda d: d.doc_type == "beneficial_ownership_table")
    target["beneficial_owners"] = ([{"name": o["name"], "ownership_percent": o["percent_text"] or UNKNOWN,
                                     "control_person": o["control"], "source_document": k_bo} for o in owners]
                                   if k_bo else [])
    income = []
    for d in ordered:
        k = pos[id(d)]
        if d.copy_of is not None and pos[id(d.copy_of)] < k:
            continue
        if d.doc_type == "application_summary":
            for i in sorted(stated):
                income.append({"applicant": i + 1, "payer": apps[i]["employer_app"] or UNKNOWN,
                               "amount": money_str(stated[i]), "frequency": "annual", "basis": "gross",
                               "source_document": k})
        elif d.doc_type == "pay_stub":
            if d.copy_of is None and any(c.copy_of is d and pos[id(c)] < k for c in ordered):
                continue
            income.append({"applicant": d.facts["applicant"] + 1, "payer": d.facts["payer"], "amount": d.facts["gross"],
                           "frequency": d.facts["freq"], "basis": "gross", "source_document": k})
        elif d.doc_type == "employer_letter":
            income.append({"applicant": d.facts["applicant"] + 1, "payer": d.facts["payer"], "amount": d.facts["salary"],
                           "frequency": "annual", "basis": "gross", "source_document": k})
    target["income"] = income
    target["documents"] = [{"source_document": pos[id(d)], "type": d.doc_type,
                            "date": d.date.isoformat() if d.date else UNKNOWN} for d in ordered]
    target["consistency"] = consistency

    date_of = {x["source_document"]: x["date"] for x in target["documents"]}
    facts = {"note_date": note.isoformat() if note_k else None,
             "owners": [{"name": o["name"], "percent": o["percent_text"] or None} for o in owners] if k_bo else [],
             "documents": [{"k": x["source_document"], "type": x["type"],
                            "date": None if x["date"] == UNKNOWN else x["date"]} for x in target["documents"]],
             "stated_annual": [{"applicant": r["applicant"], "amount": r["amount"]} for r in income
                               if r["source_document"] == k_app],
             "stubs": [{"applicant": r["applicant"], "amount": r["amount"], "frequency": r["frequency"],
                        "date": date_of[r["source_document"]]} for r in income
                       if ordered[r["source_document"] - 1].doc_type == "pay_stub"]}
    payroll = {"bank_period": [bank_start.isoformat(), bank_end.isoformat()], "housing": hh["housing"],
               "stubs": [{"applicant": d.facts["applicant"], "pay_date": d.date.isoformat(), "net": d.facts["net"]}
                         for d in ordered if d.doc_type == "pay_stub" and d.copy_of is None
                         and d.facts["applicant"] in household]}
    meta = {"workflow": WORKFLOW, "layout": layout, "noise_ops": sorted(noise), "gold_class": case_type,
            "payroll": payroll,
            "locale": "US", "documents": len(ordered), "applicants": len(apps), "owners": len(target["beneficial_owners"]),
            "rules": kyc_rules(facts), "rules_facts": facts}
    return {"text": text, "target": target, "renderer": "packet", "meta": meta}


def _entity_kind(business: str) -> str:
    return "llc" if business.endswith("LLC") else "corp"


# Titles that fit the entity (review round 17, -1470: a "Corp." with a managing member, a partner and
# members). The first owner is the guarantor who runs the business and is the one control person.
OWNER_TITLES = {"llc": ("Managing member", ["Member", "Member", "Manager"]),
                "corp": ("President", ["Vice President", "Secretary", "Treasurer", "Shareholder", "Director"])}
# A second guarantor is an officer who owns part of the business.
OFFICER_TITLES = {"llc": ["Member", "Manager"], "corp": ["Vice President", "Secretary", "Treasurer"]}


def _owners(rng: random.Random, apps: list[dict], business: str = "") -> list[dict]:
    n = rng.randint(len(apps), 4)     # every guarantor is an owner (review round 19, -2251)
    names = [a["canonical"] for a in apps][:n]
    avoid = _party_surnames(apps)
    while len(names) < n:
        p = _outsider(rng, avoid)
        names.append(p["full"])
        avoid.add(p["last"])
    remaining = 100.0
    owners = []
    for j, name in enumerate(names):
        if j == n - 1 and n > 1 and j >= len(apps) and rng.random() < 0.2:
            pct_text, pct = "", None          # a control person listed without an ownership share
        else:
            choices = [25.0, 20.0, 10.0, 33.3, 40.0, 50.0, 51.0, 30.0, 15.0, 24.9, 60.0, 12.5]
            if j >= len(apps):
                # An owner of 25% or more guarantees and is identified like the applicants; one who
                # does neither holds less (review round 20, b-extract-r3train-0576: a 60% owner with no KYC).
                choices = [c for c in choices if c < 25]
            pct = rng.choice([c for c in choices if c <= remaining - 5 * (n - j - 1)] or [round(remaining / (n - j), 1)])
            remaining -= pct
            if pct != int(pct):
                pct_text = f"{pct:g}"
            else:
                pct_text = f"{pct:.0f}" if rng.random() < 0.8 else f"{pct:.2f}"
        control = rng.choices(["no", UNKNOWN], weights=[0.7, 0.3])[0] if j else "yes"
        control_text = {"yes": rng.choice(["Yes", "YES"]), "no": rng.choice(["No", "NO"]), UNKNOWN: ""}[control]
        lead, others = OWNER_TITLES[_entity_kind(business)]
        title = apps[j].get("owner_title", lead if j == 0 else None) if j < len(apps) else None
        owners.append({"name": name, "title": title or (lead if j == 0 else rng.choice(others)),
                       "percent_text": pct_text, "control": control, "control_text": control_text})
    return owners


GENERATORS = {(PACK, SUBTASK): generate}


# ------------------------------------------------------------------- check

def _body(text: str, k: int) -> str:
    docs = split_documents(text)
    return docs[k - 1].split("\n", 1)[1] if 1 <= k <= len(docs) and "\n" in docs[k - 1] else ""


def _coherence(text: str, t: dict, meta: dict) -> list[str]:
    """Financial coherence that a reviewer would notice (round-3 realism review)."""
    out = []
    k_bank = next(d["source_document"] for d in t["documents"] if d["type"] == "bank_statement")
    rows = [ln.split(" | ") for ln in _body(text, k_bank).splitlines() if ln.count(" | ") == 4]
    for r in rows[1:]:
        if r[4].strip().startswith("-"):
            out.append("bank statement balance goes negative")
            break
        if any(name in r[1] for name, _ in STREAMING) and float(r[2].replace(",", "")) > 25:
            out.append(f"implausible subscription amount {r[2].strip()}")
    pr = meta["payroll"]
    start, end = (_dt.date.fromisoformat(x) for x in pr["bank_period"])
    credits = [(r[0].strip(), r[3].strip()) for r in rows[1:] if r[3].strip()]
    for st in pr["stubs"]:
        if start < _dt.date.fromisoformat(st["pay_date"]) <= end:
            net = f"{float(st['net']):,.2f}"
            if not any(c == net and appears(st["pay_date"], day, "date") for day, c in credits):
                out.append(f"no payroll credit of {net} on stub pay date {st['pay_date']}")
    if pr["housing"] != "Rent" and "RENT PMT" in text:
        out.append("rent payments for a household that does not rent")
    for ln in text.splitlines():
        if " | Mortgage " in ln and not re.search(r"Mortgage|Home Loans", ln.split(" | ")[0]):
            out.append("mortgage owed to a non-mortgage lender")
    stub_applicants = {r["applicant"] for r in t["income"]
                       if t["documents"][r["source_document"] - 1]["type"] == "pay_stub"}
    for i in stub_applicants:
        if t["applicants"][i - 1]["employer"]["value"] == UNKNOWN:
            out.append(f"applicants[{i - 1}].employer UNKNOWN although pay stubs name the employer")
    ids = {}
    for m in re.finditer(r"Employee: (.+?)    Employee ID: (E\d{5})", text):
        ids.setdefault(m.group(1), set()).add(m.group(2))
    if any(len(v) > 1 for v in ids.values()):
        out.append("one employee shows different employee IDs")
    return out


def check(pack: str, subtask: str, item: dict) -> list[str]:
    text, t, meta = item["text"], item["target"], item["meta"]
    n = len(split_documents(text))
    out = []
    if not 4 <= n <= 8:
        out.append(f"{n} documents, expected 4 to 8")

    def g(path: str, node: dict, kind: str = "text"):
        v, k = node["value"], node["source_document"]
        if v == UNKNOWN:
            return
        if k is None or not appears(v, _body(text, k), kind):
            out.append(f"{path}={v!r} not found in document {k}")

    g("business_name", t["business_name"])
    g("loan_amount_requested", t["loan_amount_requested"], "amount")
    g("note_date", t["note_date"], "date")
    if t["loan_purpose"]["value"] != UNKNOWN:
        body = _body(text, t["loan_purpose"]["source_document"])
        if not any(p in body for p in PURPOSES[t["loan_purpose"]["value"]]):
            out.append("loan_purpose phrase not in its source document")
    for i, a in enumerate(t["applicants"]):
        for f in ("full_name", "id_document_number", "address_line1", "city", "postcode_or_zip", "employer"):
            g(f"applicants[{i}].{f}", a[f])
        g(f"applicants[{i}].date_of_birth", a["date_of_birth"], "date")
        if (a["id_document_type"]["value"] == UNKNOWN) != (a["id_document_number"]["value"] == UNKNOWN):
            out.append(f"applicants[{i}]: id type and number disagree on UNKNOWN")
    for j, o in enumerate(t["beneficial_owners"]):
        body = _body(text, o["source_document"])
        if o["name"] not in body:
            out.append(f"beneficial_owners[{j}].name not in document {o['source_document']}")
        if o["ownership_percent"] != UNKNOWN and f"{o['ownership_percent']}%" not in body:
            out.append(f"beneficial_owners[{j}].ownership_percent not stated as written")
    for j, r in enumerate(t["income"]):
        body = _body(text, r["source_document"])
        if not appears(r["amount"], body, "amount"):
            out.append(f"income[{j}].amount {r['amount']} not in document {r['source_document']}")
        if r["payer"] != UNKNOWN and r["payer"] not in body:
            out.append(f"income[{j}].payer not in document {r['source_document']}")
    docs = t["documents"]
    if [d["source_document"] for d in docs] != list(range(1, n + 1)):
        out.append("documents list does not cover every document in order")
    for d in docs:
        if d["date"] != UNKNOWN and not appears(d["date"], _body(text, d["source_document"]), "date"):
            out.append(f"documents[{d['source_document']}].date not written inside the document")
    for c in t["consistency"]:
        if c["authoritative_document"] not in c["documents"] or any(not 1 <= k <= n for k in c["documents"]):
            out.append(f"consistency {c['field']}: documents out of range")
        if c["documents"] != sorted(c["documents"]):
            out.append(f"consistency {c['field']}: documents not ascending")
        m = re.match(r"applicants\[(\d)\]\.full_name$", c["field"])
        if not m:
            out.append(f"consistency field {c['field']} not expected")
    for d in docs:
        if d["date"] == UNKNOWN and d["type"] not in ("identity_document", "cover_note"):
            out.append(f"document {d['source_document']} ({d['type']}) undated")
    if not t["income"]:
        out.append("no income rows")
    out.extend(_coherence(text, t, meta))
    rules = kyc_rules(meta["rules_facts"])
    if rules != meta["rules"]:
        out.append("rules outputs differ from a recomputation")
    return out
