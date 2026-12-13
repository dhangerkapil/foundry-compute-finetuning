"""Pack b-extract: field extraction from complaints, FNOL notes, commercial
submissions and KYC / loan application packets.

All identities, numbers and documents are synthetic. Labels are computed by
code from the scenario, never by a model.
"""

from __future__ import annotations

import datetime as _dt
import random
import re

from .. import UNKNOWN
from .. import common

PACK = "b-extract"
KIND = "extract"
TRAIN_SIZE = 900
SUBTASKS = {"complaint": 0.30, "fnol": 0.25, "submission": 0.25, "kyc_loan": 0.20}
WORKFLOW = {"complaint": "3C", "fnol": "3D", "submission": "3D", "kyc_loan": "3C"}

ISSUES = ["account_closure", "billing_error", "collection_contact", "credit_reporting_error",
          "fees_charged", "poor_service", "servicing_delay", "unauthorized_transaction"]
OUTCOMES = ["apology_compensation", "correct_credit_report", "fix_servicing", "refund",
            "reopen_account", "reverse_charge", "stop_contact", "waive_fees"]
ID_TYPES = ["drivers_license", "national_id_card", "passport", "residence_permit", "state_id"]
PURPOSES = ["business", "debt_consolidation", "education", "home_improvement", "medical",
            "other", "vehicle_purchase"]

TASK_TEXT = {
    "complaint": (
        "Read a customer complaint letter or email sent to a bank or card issuer (US or UK) and return "
        "customer_name (the complainant, not bank staff), account_last4 (last four digits of the account "
        "or card the complaint is about), product (the product as the customer names it, short), "
        "date_of_complaint (the date the letter or email was written, YYYY-MM-DD, not a transaction date), "
        "amount_disputed (the amount the customer disputes, two decimals, no symbol; not a balance, an "
        "original purchase total or a refund already received), desired_outcome (the first remedy the "
        "customer asks for: " + ", ".join(OUTCOMES) + ") and issues: one to three objects "
        "{issue, evidence} with issue from " + ", ".join(ISSUES) + " and evidence copied exactly, "
        "character for character, from the document. Use only the newest message: ignore quoted earlier "
        "complaints and previous cards. Any field the document does not state is UNKNOWN."
    ),
    "fnol": (
        "Read a first notice of loss (call note, email or web form) for a property or auto claim and "
        "return policy_number (the number labelled as the policy; claim, reference or lapsed policy numbers "
        "are not it), insured_name, date_of_loss (when the loss happened, not when it was reported, "
        "YYYY-MM-DD), time_of_loss (24-hour HH:MM, the time of the loss, not of the call), loss_location, "
        "loss_description (the short phrase describing the loss, copied exactly), police_report_number, "
        "injuries (yes, no or UNKNOWN when not stated), estimated_amount (two decimals, no symbol), "
        "contact_phone (the insured's callback number as written, not the agent's), and page_ref (p<N> for "
        "the [page N] marker of the page where the date of loss appears; UNKNOWN for single-page input). "
        "Prior losses mentioned for history are ignored. Anything not stated is UNKNOWN."
    ),
    "submission": (
        "Read a broker's commercial insurance submission email with a schedule of locations and a loss "
        "run, and return insured_name, broker_name (the brokerage firm), effective_date (proposed inception "
        "of the new policy, YYYY-MM-DD, not a quote deadline), line_of_business (as written), "
        "total_insured_value (the schedule's stated total; if no total row, the sum of the location values; "
        "an approximate figure in the email text does not win over the schedule), number_of_locations (rows "
        "in the schedule; the broker's own office is not a location), loss_years_reported (number of policy "
        "years in the loss run), total_paid_losses (sum of the Paid column only, not reserves or incurred), "
        "largest_single_loss (the largest individual loss stated within the loss-run years; losses before "
        "the loss-run period are ignored) and requested_limit (the per-occurrence or per-claim limit when an "
        "aggregate is also given). Amounts have two decimals and no symbol; counts are plain integers. "
        "Anything not stated is UNKNOWN."
    ),
    "kyc_loan": (
        "Read a KYC and loan application packet (form-like key-value pages, sometimes a poor scan) and "
        "return the primary applicant's applicant_name, date_of_birth (YYYY-MM-DD), id_document_type (one of "
        + ", ".join(ID_TYPES) + "), id_document_number, address_line1, city and postcode_or_zip of the "
        "current address (not a previous address), employer (current employer), annual_income (the stated "
        "annual figure, two decimals, no symbol; a monthly figure is not the annual income), "
        "loan_amount_requested, and loan_purpose (one of " + ", ".join(PURPOSES) + "). Ignore co-applicant "
        "details and application reference numbers. Anything not stated is UNKNOWN."
    ),
}

# ------------------------------------------------------------------ schemas

_DATE = r"\d{4}-\d{2}-\d{2}"
_MONEY = r"\d+\.\d{2}"
_S = {"type": "string"}


def _obj(fields: dict) -> dict:
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def schema(subtask: str) -> dict:
    s = common.str_or_unknown
    if subtask == "complaint":
        return _obj({
            "customer_name": dict(_S), "account_last4": s(r"\d{4}"), "product": dict(_S),
            "date_of_complaint": s(_DATE), "amount_disputed": s(_MONEY),
            "desired_outcome": {"type": "string", "enum": OUTCOMES + [UNKNOWN]},
            "issues": {"type": "array", "minItems": 1, "maxItems": 3, "items": _obj({
                "issue": {"type": "string", "enum": list(ISSUES)}, "evidence": dict(_S)})},
        })
    if subtask == "fnol":
        return _obj({
            "policy_number": dict(_S), "insured_name": dict(_S), "date_of_loss": s(_DATE),
            "time_of_loss": s(r"([01]\d|2[0-3]):[0-5]\d"), "loss_location": dict(_S),
            "loss_description": dict(_S), "police_report_number": dict(_S),
            "injuries": {"type": "string", "enum": ["yes", "no", UNKNOWN]},
            "estimated_amount": s(_MONEY), "contact_phone": dict(_S), "page_ref": s(r"p\d+"),
        })
    if subtask == "submission":
        return _obj({
            "insured_name": dict(_S), "broker_name": dict(_S), "effective_date": s(_DATE),
            "line_of_business": dict(_S), "total_insured_value": s(_MONEY),
            "number_of_locations": s(r"\d+"), "loss_years_reported": s(r"\d+"),
            "total_paid_losses": s(_MONEY), "largest_single_loss": s(_MONEY), "requested_limit": s(_MONEY),
        })
    if subtask == "kyc_loan":
        return _obj({
            "applicant_name": dict(_S), "date_of_birth": s(_DATE),
            "id_document_type": {"type": "string", "enum": ID_TYPES + [UNKNOWN]},
            "id_document_number": s(r"TEST-ID-[A-Z0-9]{6}"), "address_line1": dict(_S), "city": dict(_S),
            "postcode_or_zip": dict(_S), "employer": dict(_S), "annual_income": s(_MONEY),
            "loan_amount_requested": s(_MONEY),
            "loan_purpose": {"type": "string", "enum": PURPOSES + [UNKNOWN]},
        })
    raise ValueError(subtask)


# --------------------------------------------------------------- utilities

_TAX: dict = {}


def _tax(name: str):
    """Taxonomy labels, or None while the file does not exist yet."""
    if name not in _TAX:
        try:
            _TAX[name] = common.load_taxonomy(name)["labels"]
        except (OSError, ValueError, KeyError):
            return None
    return _TAX[name]


def _cues(label: dict) -> list[str]:
    cues = label.get("cues") or []
    return sorted(c for c in cues if isinstance(c, str) and c.strip()) or [label.get("name", label["code"])]


def _dstyle(rng: random.Random, uk: bool = False) -> str:
    # US documents use ISO, MM/DD/YYYY or "March 3, 2026"; UK documents use ISO,
    # DD/MM/YYYY or "3 Mar 2026". The two locales never mix.
    return rng.choice(["iso", "uk", "short"] if uk else ["iso", "us", "long"])


def _money(rng: random.Random, v: float, cur: str = "USD") -> str:
    return common.fmt_amount(v, cur, rng.choice([0, 0, 1, 2]))


def _time_str(rng: random.Random, h: int, m: int) -> str:
    style = rng.randint(0, 2)
    if style == 0:
        return f"{h:02d}:{m:02d}"
    h12 = h % 12 or 12
    ap = "AM" if h < 12 else "PM"
    return f"{h12}:{m:02d} {ap}" if style == 1 else f"{h12}:{m:02d}{ap.lower()}"


def _noise(rng: random.Random, text: str, protect: list[str], strip_page_header: bool = False,
           ocr_ok: bool = True) -> str:
    """OCR noise only for scanned paper (ocr_ok); typed channels get typing noise."""
    keep = sorted({p for p in protect if p and p != UNKNOWN}, key=len, reverse=True)
    if ocr_ok and rng.random() < 0.55:
        out = common.ocr_noise(rng, text, rate=0.02, protect=keep)
        if strip_page_header and out.startswith("[page 1 of ") and not text.startswith("[page 1 of "):
            out = out.split("\n", 1)[1]
        return out
    # Typo noise works on words, so punctuation next to a protected phrase can
    # leak edits into it; noise only the gaps between protected spans.
    spans: list[tuple[int, int]] = []
    for k in keep:
        for mt in re.finditer(re.escape(k), text):
            spans.append((mt.start(), mt.end()))
    merged: list[list[int]] = []
    for a, b in sorted(spans):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    out, pos = [], 0
    for a, b in merged:
        out.append(common.typo_noise(rng, text[pos:a], rate=0.015, protect=keep) if a > pos else "")
        out.append(text[a:b])
        pos = b
    out.append(common.typo_noise(rng, text[pos:], rate=0.015, protect=keep) if pos < len(text) else "")
    return "".join(out)


# One area code per synthetic town's state, so a callback number fits the address.
_STATE_AREA = {"OH": "614", "TX": "512", "PA": "215", "WA": "206", "MN": "612", "AZ": "602", "CO": "303",
               "IL": "312", "GA": "404", "NC": "919"}


def _phone(rng: random.Random, state: str) -> str:
    return f"({_STATE_AREA.get(state, '312')}) 555-01{rng.randint(0, 99):02d}"


def _email(rng: random.Random, sender: str, to: str, subject: str, body: str, date: str) -> str:
    """A customer or broker email never copies the insurer's internal ops queue."""
    return common.render_email(rng, sender, to, subject, body, date).replace("Cc: ops-queue@example.com\n", "")


def _locate(text: str, phrase: str) -> str:
    """The exact span of ``phrase`` in ``text`` (case-insensitive match)."""
    if phrase in text:
        return phrase
    i = text.lower().find(phrase.lower())
    return text[i:i + len(phrase)] if i >= 0 else phrase


def _drop(rng: random.Random, candidates: list[str], k: int = 1) -> list[str]:
    return rng.sample(sorted(candidates), min(k, len(candidates)))


# --------------------------------------------------------------- complaint

_PRODUCTS = {
    "checking": ["checking account", "debit card", "Everyday Checking account", "checking account and debit card"],
    "credit_card": ["credit card", "Rewards credit card", "Platinum credit card", "store credit card"],
    "mortgage": ["mortgage", "home loan", "mortgage loan"],
    "auto_loan": ["auto loan", "car loan"],
    "debt_collection": ["collection account", "old credit card debt in collections"],
    "current_account": ["current account", "Classic current account"],
    "debit_card_uk": ["debit card", "Visa debit card"],
    "overdraft_uk": ["overdraft", "arranged overdraft"],
}
_PRODUCT_ISSUES = {
    "checking": ["unauthorized_transaction", "billing_error", "fees_charged", "account_closure"],
    "credit_card": ["billing_error", "unauthorized_transaction", "fees_charged", "credit_reporting_error"],
    "mortgage": ["servicing_delay", "fees_charged", "billing_error", "credit_reporting_error"],
    "auto_loan": ["servicing_delay", "fees_charged", "billing_error", "credit_reporting_error"],
    "debt_collection": ["collection_contact", "credit_reporting_error"],
    "current_account": ["unauthorized_transaction", "fees_charged", "account_closure"],
    "debit_card_uk": ["unauthorized_transaction", "billing_error"],
    "overdraft_uk": ["fees_charged"],
}
_CFPB_PRODUCT = {
    "checking": ["checking", "savings", "bank account"],
    "credit_card": ["credit card"], "mortgage": ["mortgage"],
    "auto_loan": ["vehicle", "auto"], "debt_collection": ["debt collection"],
}
_CFPB_ISSUE = {
    "unauthorized_transaction": ["unauthorized", "fraud"], "billing_error": ["billing", "purchase", "dispute", "incorrect"],
    "fees_charged": ["fee", "interest"], "servicing_delay": ["payment", "servicing"],
    "credit_reporting_error": ["credit report", "incorrect information"],
    "collection_contact": ["communication", "contact", "tactics"], "account_closure": ["clos"],
    "poor_service": ["managing", "service"],
}
_EVIDENCE = {
    "unauthorized_transaction": ["I did not authorize the {amt} payment to {merchant} on {tdate}",
                                 "someone used my card at {merchant} for {amt} without my permission",
                                 "a payment to {merchant} on {tdate} was taken without my knowledge",
                                 "someone used my card at {merchant} on {tdate} without my permission"],
    "billing_error": ["I was charged twice for the same {merchant} purchase on {tdate}",
                      "the {amt} charge from {merchant} does not match my receipt",
                      "a payment I made on {tdate} was posted for the wrong amount"],
    "fees_charged": ["a late fee was added even though my payment arrived on time",
                     "I was charged fees I was told would be waived",
                     "you charged me {n} fees in a single month that I do not owe"],
    "servicing_delay": ["my payment sent on {tdate} was not applied to my loan for {n} weeks",
                        "my payoff request has been pending for {n} weeks",
                        "my escrow refund has still not been issued"],
    "credit_reporting_error": ["you reported me as 30 days late to the credit bureaus when I was not",
                               "my credit report shows a balance I paid off in full"],
    "collection_contact": ["your collector called me {n} times in one day",
                           "a collector keeps calling me at work after I asked them to stop"],
    "account_closure": ["you closed my account without any notice",
                        "my account was closed on {tdate} and my balance has not been returned"],
    "poor_service": ["I spent {n} hours on hold and was disconnected twice",
                     "nobody has replied to my last {n} messages"],
}
# Product-specific evidence wins over the generic _EVIDENCE: a loan has no
# merchant receipt, and a card dispute is a charge, not a transfer. Every pool
# has at least one template without {amt}, used when the amount is not stated.
_PRODUCT_EVIDENCE = {
    ("mortgage", "billing_error"): ["my escrow account was charged {amt} for a tax bill that was already paid",
                                    "my payment of {amt} on {tdate} was applied as the wrong amount",
                                    "my escrow account was charged for a tax bill that was already paid",
                                    "my payment on {tdate} was applied as the wrong amount"],
    ("auto_loan", "billing_error"): ["my payment of {amt} on {tdate} was applied as the wrong amount",
                                     "my payment on {tdate} was applied as the wrong amount"],
    ("checking", "fees_charged"): ["I was charged {amt} in overdraft fees even though I had money in my account",
                                   "you charged me {n} fees in a single month that I do not owe",
                                   "I was charged fees I was told would be waived"],
    ("current_account", "fees_charged"): ["I was charged a monthly account fee I was never told about",
                                          "you charged me {amt} in fees for a simple transfer",
                                          "you charged me {n} fees in a single month that I do not owe"],
    ("overdraft_uk", "fees_charged"): ["I was charged {amt} in overdraft fees after going a few pounds over my limit",
                                       "the overdraft fees keep piling up even though I asked for help",
                                       "I was charged overdraft fees I was told would be waived"],
    ("debt_collection", "credit_reporting_error"): [
        "my credit report still shows this debt as unpaid even though I settled it",
        "you reported a debt to the credit bureaus that I do not owe"],
    ("auto_loan", "servicing_delay"): ["my payment sent on {tdate} was not applied to my loan for {n} weeks",
                                       "my payoff request has been pending for {n} weeks"],
    ("credit_card", "unauthorized_transaction"): ["I did not authorize the {amt} charge from {merchant} on {tdate}",
                                                  "someone used my card at {merchant} for {amt} without my permission",
                                                  "someone used my card at {merchant} on {tdate} without my permission"],
    ("debit_card_uk", "unauthorized_transaction"): ["I did not authorise the {amt} payment to {merchant} on {tdate}",
                                                    "someone used my card at {merchant} for {amt} without my permission",
                                                    "someone used my card at {merchant} on {tdate} without my permission"],
}
# Plausible single-transaction ranges per merchant (same in USD or GBP), and per
# product and issue when no merchant is involved. check_item enforces them too.
_MERCHANT_RANGE = {"Sample Mart": (12.0, 400.0), "Example Electronics": (40.0, 2400.0), "Mock Coffee Co": (3.0, 45.0),
                   "Demo Fitness Club": (15.0, 120.0), "Stub Streaming": (6.0, 30.0), "Testville Travel": (120.0, 2800.0)}
_ISSUE_RANGE = {
    ("mortgage", "billing_error"): (150.0, 4000.0), ("mortgage", "servicing_delay"): (900.0, 4200.0),
    ("mortgage", "fees_charged"): (25.0, 150.0), ("auto_loan", "billing_error"): (220.0, 900.0),
    ("auto_loan", "servicing_delay"): (220.0, 900.0), ("auto_loan", "fees_charged"): (15.0, 120.0),
}
_FEE_RANGE = (8.0, 300.0)
_CLOSURE_RANGE = (50.0, 4000.0)


def _amount_range(pkey: str, issue: str, merchant: str) -> tuple[float, float]:
    if (pkey, issue) in _ISSUE_RANGE:
        return _ISSUE_RANGE[(pkey, issue)]
    if issue == "fees_charged":
        return _FEE_RANGE
    if issue == "account_closure":
        return _CLOSURE_RANGE
    return _MERCHANT_RANGE[merchant]


def _evidence_template(rng: random.Random, pkey: str, issue: str, with_amount: bool, uk: bool) -> str:
    pool = _PRODUCT_EVIDENCE.get((pkey, issue)) or _EVIDENCE[issue]
    if not with_amount:  # the amount is not stated anywhere, so no evidence may carry it
        pool = [t for t in pool if "{amt}" not in t]
    else:  # a pending payoff request has no amount in dispute
        pool = [t for t in pool if "payoff" not in t] or pool
    t = rng.choice(pool)
    return t.replace("authoriz", "authoris") if uk else t
# Issues that would describe the same payment two contradictory ways.
_CONFLICT = {"unauthorized_transaction": {"billing_error"}, "billing_error": {"unauthorized_transaction"}}
_AMOUNT_ISSUES = {"unauthorized_transaction", "billing_error", "fees_charged", "account_closure", "servicing_delay"}
_DEFAULT_OUTCOME = {
    "unauthorized_transaction": "refund", "billing_error": "reverse_charge", "fees_charged": "waive_fees",
    "servicing_delay": "fix_servicing", "credit_reporting_error": "correct_credit_report",
    "collection_contact": "stop_contact", "account_closure": "reopen_account", "poor_service": "apology_compensation",
}
_OUTCOME_TEXT = {
    "refund": "Please refund the money to my account.", "reverse_charge": "I want the charge reversed.",
    "waive_fees": "I am asking you to waive these fees.",
    "correct_credit_report": "Please correct what you reported to the credit bureaus.",
    "stop_contact": "I want these calls to stop.", "reopen_account": "Please reopen my account.",
    "fix_servicing": "Please apply my payment correctly and fix my account.",
    "apology_compensation": "I expect an apology and compensation for my time.",
}
def _outcome_text(outcome: str, evidence: str) -> str:
    """The remedy sentence follows the issue the customer describes."""
    if outcome == "waive_fees" and re.search(r"\ba (?:late|monthly account) fee\b", evidence):
        return "I am asking you to waive this fee."
    if outcome == "fix_servicing" and "payoff" in evidence:
        return "Please send my payoff statement now and fix my account."
    if outcome == "fix_servicing" and "escrow refund" in evidence:
        return "Please issue my escrow refund and fix my account."
    return _OUTCOME_TEXT[outcome]


_LEADS = ["The problem is that {ev}.", "Specifically, {ev}.", "To be clear, {ev}.", "In short, {ev}."]
_MORE = ["In addition, {ev}.", "Also, {ev}.", "On top of that, {ev}."]
_MERCHANTS = ["Sample Mart", "Example Electronics", "Mock Coffee Co", "Demo Fitness Club", "Stub Streaming",
              "Testville Travel"]
_VULN = ["I am recovering from cancer treatment and this has caused me real distress.",
         "My husband died in March and I am dealing with this on my own.",
         "I am 84 years old and I find your phone menus very hard to use.",
         "I lost my job last month and cannot afford to lose this money."]
_REG_US = ["I have sent a copy of this {doc} to the CFPB.", "I will file a complaint with the CFPB if this is not fixed.",
           "I have also contacted my state attorney general."]
_REG_UK = ["I will refer this to the Financial Ombudsman Service if it is not resolved.",
           "I am aware I can complain to the FCA."]
_BANKS_US = {"checking": ["Example National Bank", "Sample Federal Credit Union"],
             "credit_card": ["Mockridge Card Services", "Example National Bank"],
             "mortgage": ["Demo Mortgage Servicing", "Example National Bank"],
             "auto_loan": ["Sample Auto Finance", "Sample Federal Credit Union"],
             "debt_collection": ["Stubbington Recovery Services"]}
_BANKS_UK = ["Testbury Building Society", "Demo Bank plc", "Exampleford Card Services"]


# Explicit CFPB product-issue mapping (codes from data/taxonomies/cfpb_product_issue.json).
_CFPB_MAP = {
    ("checking", "unauthorized_transaction"): "CFPB-CSA-001", ("checking", "billing_error"): "CFPB-CSA-001",
    ("checking", "fees_charged"): "CFPB-CSA-004", ("checking", "account_closure"): "CFPB-CSA-002",
    ("credit_card", "billing_error"): "CFPB-CC-001", ("credit_card", "unauthorized_transaction"): "CFPB-CC-001",
    ("credit_card", "fees_charged"): "CFPB-CC-005", ("credit_card", "credit_reporting_error"): "CFPB-CC-002",
    ("mortgage", "servicing_delay"): "CFPB-MTG-001", ("mortgage", "fees_charged"): "CFPB-MTG-001",
    ("mortgage", "billing_error"): "CFPB-MTG-001", ("mortgage", "credit_reporting_error"): "CFPB-MTG-005",
    ("auto_loan", "servicing_delay"): "CFPB-VL-001", ("auto_loan", "fees_charged"): "CFPB-VL-001",
    ("auto_loan", "billing_error"): "CFPB-VL-001",
    ("auto_loan", "credit_reporting_error"): "CFPB-VL-005",
    ("debt_collection", "collection_contact"): "CFPB-DC-005", ("debt_collection", "credit_reporting_error"): "CFPB-CR-001",
}
# UK complaints link to the FCA complaints slice (data/taxonomies/fca_ps25_19_slice.json),
# the taxonomy b-code uses for its complaint_uk subtask. Every UK product here is
# covered by the slice (personal current account, debit card, overdraft).
_FCA_MAP = {
    ("current_account", "unauthorized_transaction"): "FCA-PCA-07", ("current_account", "fees_charged"): "FCA-PCA-03",
    ("current_account", "account_closure"): "FCA-PCA-01",
    ("debit_card_uk", "unauthorized_transaction"): "FCA-DCC-03", ("debit_card_uk", "billing_error"): "FCA-DCC-02",
    ("overdraft_uk", "fees_charged"): "FCA-OD-02",
}


def _codes(name: str) -> set:
    return {lab["code"] for lab in (_tax(name) or [])}


def _fca(product_key: str, issue: str) -> dict:
    """{"fca_code": code}; UNKNOWN only when the slice lacks the mapped code."""
    code = _FCA_MAP.get((product_key, issue))
    return {"fca_code": code if code in _codes("fca_ps25_19_slice") else UNKNOWN}


def _cfpb(product_key: str, issue: str) -> dict:
    labels = _tax("cfpb_product_issue")
    if not labels:
        return {}
    # Codes are read from the taxonomy at build time: a mapped code that the
    # file no longer has (for example a merged alias) falls through to the
    # keyword search below, which only returns codes present in the file.
    code = _CFPB_MAP.get((product_key, issue))
    if code and any(lab["code"] == code for lab in labels):
        return {"cfpb_code": code}
    pk, ik = _CFPB_PRODUCT[product_key], _CFPB_ISSUE[issue]
    best, best_score = None, 0
    for lab in labels:
        prod = str(lab.get("product", "")).lower()
        text = (str(lab.get("issue", "")) + " " + " ".join(_cues(lab))).lower()
        score = 2 * any(k in prod for k in pk) + sum(k in text for k in ik)
        if score > best_score:
            best, best_score = lab, score
    return {"cfpb_code": best["code"]} if best is not None and best_score >= 2 else {}


def _complaint(rng: random.Random, difficulty: str) -> dict:
    uk = rng.random() < 0.25
    pkey = rng.choice(["current_account", "debit_card_uk", "overdraft_uk"] if uk else
                      ["checking", "credit_card", "mortgage", "auto_loan", "debt_collection"])
    cur = "GBP" if uk else "USD"
    product = rng.choice(_PRODUCTS[pkey])
    p = common.person(rng)
    last4 = common.card_last4(rng)
    style = _dstyle(rng, uk)
    renderer = rng.choice(["letter", "email"])
    doc = renderer  # "this letter" or "this email"
    d_comp = common.date_between(rng, common.BASE_DATE + _dt.timedelta(days=40), 280)
    d_tx = d_comp - _dt.timedelta(days=rng.randint(5, 50))
    merchant = rng.choice(_MERCHANTS)
    primary = rng.choice(_PRODUCT_ISSUES[pkey])
    amt = common.amount(rng, *_amount_range(pkey, primary, merchant))
    issues = [primary]
    for _ in range(rng.choice([0, 0, 1, 2])):
        cand = [i for i in _PRODUCT_ISSUES[pkey] + ["poor_service"]
                if i not in issues and not any(i in _CONFLICT.get(j, ()) for j in issues)]
        if cand:
            issues.append(rng.choice(sorted(set(cand))))
    has_amount = primary in _AMOUNT_ISSUES
    vulnerable = rng.random() < 0.2
    regulator = rng.random() < 0.25
    present = {"account_last4": True, "product": True, "amount": has_amount, "outcome": True}
    if difficulty == "missing":
        for f in _drop(rng, [k for k, v in present.items() if v], rng.randint(1, 2)):
            present[f] = False
    # The amount appears in the document only when it is gold: only the primary
    # issue's evidence may carry it, and only when the amount is stated.
    fill = {"amt": _money(rng, amt, cur), "merchant": merchant, "tdate": common.fmt_date(d_tx, style),
            "n": str(rng.randint(3, 9))}
    evid = []
    for k, i in enumerate(issues):
        tpl = _evidence_template(rng, pkey, i, k == 0 and present["amount"], uk)
        n = rng.randint(2, 3) if "fees in a single month" in tpl else rng.randint(3, 9)
        if k == 0 and primary == "fees_charged" and "{amt}" not in tpl:
            # The amount must fit the fees the customer names: one late or monthly
            # fee is a few tens, and n fees in a month are n such fees.
            unit = (common.amount(rng, 5, 15) if "monthly account fee" in tpl else
                    common.amount(rng, 25, 41) if "late fee" in tpl else common.amount(rng, 12, 39))
            amt = round(unit * (n if "fees in a single month" in tpl else 1), 2)
            fill["amt"] = _money(rng, amt, cur)
        evid.append(tpl.format(**{**fill, "n": str(n)}))
    outcome = _DEFAULT_OUTCOME[primary]

    card = pkey not in ("mortgage", "auto_loan", "debt_collection")  # a loan has an account number, not a card
    acct = rng.choice([f" ending in {last4}", f" (account ending {last4})"]
                      + ([f", card {common.masked_card(rng, last4)}"] if card else []))
    acct = acct if present["account_last4"] else ""
    if present["product"]:
        opening = rng.choice(["I am writing to complain about my {p}{a}.", "This is a formal complaint about my {p}{a}.",
                              "I need to raise a complaint regarding my {p}{a}."]).format(p=product, a=acct)
    else:
        opening = "I am writing to make a formal complaint" + (f" about the account{acct}" if acct else "") + "."
    parts = [opening]
    if difficulty == "adversarial":
        other4 = common.card_last4(rng)
        while other4 == last4:
            other4 = common.card_last4(rng)
        parts.append(f"(My previous {'card' if card else 'account'} ending {other4} was "
                     f"{'cancelled' if card else 'closed'} last year, so please do not mix them up.)")
    parts.append(rng.choice(_LEADS).format(ev=evid[0]))
    for ev in evid[1:]:
        parts.append(rng.choice(_MORE).format(ev=ev))
    if present["amount"]:
        parts.append(rng.choice(["The amount in dispute is {a}.", "I am disputing {a}.", "This comes to {a} in total."])
                     .format(a=fill["amt"]))
    if difficulty == "ambiguous":
        if pkey in ("mortgage", "auto_loan"):
            bal = common.amount(rng, *((60000, 450000) if pkey == "mortgage" else (3000, 35000)))
            parts.append(f"My loan balance is {_money(rng, bal, cur)}, which is not what I am disputing.")
        else:
            bal = round(amt + common.amount(rng, 400, 6000), 2)
            parts.append(rng.choice([f"My balance is now {_money(rng, bal, cur)}, which is not what I am disputing.",
                                     f"My statement total was {_money(rng, bal, cur)}."]))
        if rng.random() < 0.5:
            parts.append(f"I first called you about this on {common.fmt_date(d_tx + _dt.timedelta(days=2), style)}.")
    if difficulty == "adversarial":
        old = common.amount(rng, 20, 900)
        parts.append(f"Last year you refunded {_money(rng, old, cur)} for a different problem; that matter is closed.")
    if not uk and pkey == "mortgage" and rng.random() < 0.6:
        parts.append(f"Please treat this {doc} as a notice of error.")
    if not uk and pkey == "credit_card" and primary in ("billing_error", "unauthorized_transaction") and rng.random() < 0.6:
        parts.append("I am disputing this billing error in writing within 60 days of the statement.")
    if vulnerable:
        parts.append(rng.choice(_VULN))
    if present["outcome"]:
        parts.append(_outcome_text(outcome, evid[0]))
        if difficulty == "ambiguous" and outcome != "apology_compensation":
            parts.append("If that is not possible, I expect compensation for the trouble.")
    if regulator:
        parts.append(rng.choice(_REG_UK if uk else _REG_US).format(doc=doc))
    body = " ".join(parts[:2]) + "\n\n" + " ".join(parts[2:])

    bank = rng.choice(_BANKS_UK if uk else _BANKS_US[pkey])
    dstr = common.fmt_date(d_comp, style)
    if renderer == "letter":
        a = common.uk_address(rng) if uk else common.us_address(rng)
        tail = a["postcode"] if uk else f"{a['state']} {a['zip']}"
        text = common.render_letter(rng, [p["full"], a["line1"], f"{a['city']} {tail}"],
                                    ["Customer Relations", bank], dstr, "Dear Sir or Madam,", body,
                                    "Yours faithfully," if uk else "Sincerely,", p["full"])
    else:
        text = _email(rng, f"{p['full']} <{common.email(rng, p)}>", "complaints@example.com",
                                   rng.choice(["Formal complaint", "Complaint - please read", "Dispute"]),
                                   body + f"\n\n{'Kind regards' if uk else 'Regards'},\n{p['full']}", dstr)
    if difficulty == "adversarial":
        staff = common.person(rng)
        old_d = common.fmt_date(d_comp - _dt.timedelta(days=rng.randint(200, 330)), style)
        # The quoted earlier complaint is about the same previous card named above.
        old4, old_amt = other4, _money(rng, common.amount(rng, 20, 900), cur)
        if renderer == "letter":  # a postal letter encloses a copy; it has no email quote block
            text += (f"\n\nEnclosure - copy of my earlier letter dated {old_d}:\n\"I am writing about my account ending "
                     f"{old4}. The amount in dispute is {old_amt}.\"\nYour reply from {staff['full']}, Customer Care, "
                     "said that complaint was closed.")
        else:
            text += (f"\n\n-----Original Message-----\nOn {old_d}, {p['full']} wrote:\n> I am writing about my account "
                     f"ending {old4}. The amount in dispute is {old_amt}.\n"
                     f"> Reply from {staff['full']}, Customer Care: we have closed this complaint.")

    gold_amt = common.money_str(amt) if present["amount"] else UNKNOWN
    if difficulty == "noisy":
        text = _noise(rng, text, [p["full"], last4, product, dstr, fill["amt"], *evid],
                      ocr_ok=renderer == "letter")  # a scanned letter can carry OCR noise; an email cannot
    target = {
        "customer_name": p["full"],
        "account_last4": last4 if present["account_last4"] else UNKNOWN,
        "product": product if present["product"] else UNKNOWN,
        "date_of_complaint": d_comp.isoformat(),
        "amount_disputed": gold_amt,
        "desired_outcome": outcome if present["outcome"] else UNKNOWN,
        "issues": [{"issue": i, "evidence": _locate(text, ev)} for i, ev in zip(issues, evid)],
    }
    written = True  # letters and emails are written notices
    us = not uk
    flags = {
        "reg_e_error_notice": us and pkey == "checking" and bool({"unauthorized_transaction", "billing_error"} & set(issues)),
        "reg_z_billing_error_notice": us and written and pkey == "credit_card"
        and bool({"unauthorized_transaction", "billing_error"} & set(issues)),
        "reg_x_notice_of_error": us and written and pkey == "mortgage"
        and bool({"servicing_delay", "billing_error", "fees_charged"} & set(issues)),
        "vulnerability": vulnerable,
        "regulator_mentioned": regulator,
    }
    return {"input": text, "target": target, "renderer": renderer,
            "meta": {"linked_codes": _fca(pkey, primary) if uk else _cfpb(pkey, primary), "flags": flags,
                     "jurisdiction": "UK" if uk else "US"}}


# -------------------------------------------------------------------- FNOL

_FALLBACK_LOB = [{"code": "LOB-AUTO", "name": "Personal Auto", "cues": ["auto"]},
                 {"code": "LOB-HOME", "name": "Homeowners", "cues": ["home"]}]
_FALLBACK_PERILS = [
    {"code": "PRL-COLL", "name": "Collision", "cues": ["rear-end collision", "hit another vehicle"], "lines": ["LOB-AUTO"]},
    {"code": "PRL-THEFT", "name": "Theft", "cues": ["vehicle broken into", "items stolen"], "lines": ["LOB-AUTO", "LOB-HOME"]},
    {"code": "PRL-WATER", "name": "Water damage", "cues": ["burst pipe", "water leak"], "lines": ["LOB-HOME"]},
    {"code": "PRL-FIRE", "name": "Fire", "cues": ["kitchen fire", "smoke damage"], "lines": ["LOB-HOME"]},
    {"code": "PRL-WIND", "name": "Wind and hail", "cues": ["hail", "wind damage"], "lines": ["LOB-AUTO", "LOB-HOME"]},
]
_AUTO_RX = re.compile(r"auto|motor|vehicle|car\b", re.I)
_PERSONAL_LOB_RX = re.compile(r"homeowner|renter|condo|dwelling|personal auto|private (car|motor)", re.I)
_FNOL_SKIP_RX = re.compile(r"-(LIA|PET|TRV|CYB|AGR|MAR|BIT)-")  # liability, pet, travel etc. are not property/auto FNOL


# FNOL documents are US personal lines: skip peril cues with UK-only wording or
# a commercial setting (a shop, warehouse or staff on a homeowners claim).
_UK_WORDS_RX = re.compile(r"\b(lorry|motorway|bonnet|tyres?|windscreen|jewellery|jemmied|car park|roundabout|"
                          r"brigade|loft|neighbour\w*|satnav|cooker|junction|mould|bushfire|shunt|wing mirrors?)\b", re.I)
_COMMERCIAL_CUE_RX = re.compile(r"restaurant|shop|store\b|warehouse|stock|dealer|crop|lab samples|mezzanine|racking|"
                                r"office|parking lot|canopy|\btill\b|plant room|production|conveyor|staff|employee|"
                                r"lift motor|switchgear|cold room|chiller|cash box|sprinkler|compressor|walk-in|"
                                r"servers|machines|forklift|beachfront|building|barn|yard|delivery|van\b|"
                                r"roller shutter|control panel|motor windings|transformer|HVAC", re.I)
# UK household words that slip past the list above (US forms say extension cord,
# wood stove, water heater, first floor).
_UK_HOME_RX = re.compile(r"extension lead|log burner|hot water cylinder|damp patch|ground floor|spilt", re.I)
# Cues that name a car belong on personal auto; every other cue belongs on a home policy.
_CAR_CUE_RX = re.compile(r"\bcar\b|vehicle|windshield|tailgate|catalytic|wheels|dashboard|headlight|bumper|"
                         r"sunroof|engine|keyed|\blane\b|traffic|at the lights|red light|in front of me|bollard|"
                         r"lamp post|gate post|backing out|highway|back road|hit from behind|truck behind|deer|"
                         r"wild boar|cow wandering|rear window", re.I)
# A renter insures contents, not the building: no roof, foundation or garage cues.
_STRUCT_RX = re.compile(r"roof|ceiling|stains|icicles|upstairs|shingle|siding|foundation|chimney|gutter|fence|garage|driveway|awning|eaves|"
                        r"brickwork|door frame|flashing|skylight|carport|trusses|slab|crawl space|cellar|balcony|"
                        r"joists|beam|house|shed|front\b|sinking|cracks|seawall|walls?\b|flue|basement", re.I)
# Losses away from home (on the road, in the street) happen at a street location.
_STREET_CUE_RX = re.compile(r"in the street|on the way home|at the lights|in traffic|red light|changing lanes|"
                            r"in front of me|car in front|truck behind|highway|back road|lane|leaving the road|"
                            r"lamp post|bollard|on ice|deer|wild boar|parked on the street", re.I)
_NIGHT_CUE_RX = re.compile(r"overnight|at night", re.I)
# States (of the synthetic towns) where a climate-driven peril can happen.
_COLD = {"MN", "OH", "PA", "IL", "CO", "WA"}
_PERIL_STATES = {"PRL-WTH-06": _COLD, "PRL-WTH-07": _COLD, "PRL-WTH-08": _COLD | {"NC", "GA", "TX"},
                 "PRL-WTH-02": {"TX", "NC", "GA"}, "PRL-FLD-02": {"TX", "NC", "GA"},
                 "PRL-FIR-03": {"AZ", "CO", "WA", "TX"}, "PRL-ERT-01": {"WA"}, "PRL-ERT-03": {"GA", "TX", "PA"},
                 "PRL-WTH-03": {"TX", "OH", "IL", "MN", "GA", "NC", "PA", "CO"},
                 "PRL-WTH-04": {"TX", "CO", "MN", "IL", "OH", "GA", "NC", "AZ"}}
_RENTER_MAX = 30000  # a renters policy covers contents only
# Damage that builds up over weeks has no time of loss.
_GRADUAL_CUE_RX = re.compile(r"for months|for a while|over time|getting wider|after the dry summer|sinking|"
                             r"after every|damp coming|weeping|seeping|water table", re.I)
# Crime perils: a police report is usual and, when no number is given, the
# document says so. Collisions often have one; weather, water and fire do not.
_CRIME_PERILS = ("PRL-CRM-01", "PRL-CRM-02", "PRL-CRM-03", "PRL-CRM-06", "PRL-VEH-04", "PRL-VEH-07",
                 "PRL-VEH-08", "PRL-VEH-09", "PRL-FIR-04")
_COLLISION_PERILS = ("PRL-VEH-01", "PRL-VEH-02", "PRL-VEH-03", "PRL-VEH-05")
# Value of the item named in the cue (USD), checked before the peril-level range.
_CUE_EST = [
    (r"phone grabbed", (300, 1400)), (r"bag snatched", (150, 2500)), (r"laptops taken", (1500, 12000)),
    (r"laptop", (400, 2500)), (r"camera", (200, 3000)), (r"engagement ring", (1500, 15000)),
    (r"bike", (300, 4000)), (r"\bTVs ", (500, 5000)), (r"TV is gone|TV dropped", (300, 3000)),
    (r"from the shed", (200, 3000)), (r"toppling onto the shed", (500, 6000)), (r"toy thrown", (300, 2500)),
    (r"sofa|carpet", (200, 3000)), (r"lost somewhere", (100, 2000)), (r"by a visitor", (200, 5000)),
    (r"fence", (500, 6000)), (r"graffiti", (300, 4000)), (r"windows smashed by", (300, 5000)),
    (r"modem", (200, 2500)), (r"keyed", (300, 2500)), (r"catalytic", (1000, 3500)),
    (r"tailgate", (1000, 4000)), (r"wheels stolen", (1500, 5000)), (r"oven controller", (200, 1500)),
    (r"windshield|chip that turned|sunroof|rear window", (150, 1500)), (r"headlight", (500, 4000)),
    (r"skylight|broken window", (1500, 15000)), (r"smoke smell", (500, 6000)), (r"ceiling stains|icicles", (500, 8000)),
]
# Plausible estimate ranges by peril code prefix, auto and home (USD).
_EST_AUTO = {"PRL-VEH-06": (150, 1500), "PRL-VEH-07": (300, 4000), "PRL-VEH-08": (4000, 45000),
             "PRL-VEH-09": (300, 4000), "PRL-VEH-10": (2000, 40000), "PRL-WTH-04": (800, 9000)}
_EST_HOME = {"PRL-OTH-04": (100, 5000), "PRL-EQB": (300, 12000), "PRL-CRM": (500, 25000), "PRL-FIR-03": (20000, 400000),
             "PRL-FIR-06": (1500, 25000), "PRL-FIR": (3000, 90000), "PRL-FLD": (5000, 120000), "PRL-ERT": (5000, 150000),
             "PRL-WTR": (1500, 45000), "PRL-WTH": (1500, 60000), "PRL-OTH": (1000, 40000)}


# Months in which a seasonal peril is plausible across the US; other perils any month.
_SEASONS = {"PRL-WTH-08": {11, 12, 1, 2, 3}, "PRL-WTH-07": {12, 1, 2, 3}, "PRL-WTH-06": {11, 12, 1, 2, 3},
            "PRL-WTH-04": {3, 4, 5, 6, 7, 8, 9}, "PRL-WTH-02": {6, 7, 8, 9, 10, 11},
            "PRL-WTH-03": {3, 4, 5, 6, 7}, "PRL-FIR-03": {6, 7, 8, 9, 10}, "PRL-FLD-02": {6, 7, 8, 9, 10, 11}}


def _season(peril_code: str) -> set:
    return _SEASONS.get(peril_code, set(range(1, 13)))


def _est_range(peril_code: str, auto: bool, phrase: str = "", renter: bool = False) -> tuple[float, float]:
    lo, hi = _est_base(peril_code, auto, phrase)
    if renter and hi > _RENTER_MAX:
        lo, hi = min(lo, _RENTER_MAX / 5), _RENTER_MAX
    return lo, hi


def _est_base(peril_code: str, auto: bool, phrase: str) -> tuple[float, float]:
    for rx, span in _CUE_EST:
        if phrase and re.search(rx, phrase):
            return span
    table = _EST_AUTO if auto else _EST_HOME
    for key in sorted(table, key=len, reverse=True):
        if peril_code.startswith(key):
            return table[key]
    return (800, 25000) if auto else (1000, 40000)


def _fnol_cues(peril: dict, lob_code: str = "") -> list[str]:
    out = [c for c in _cues(peril) if not _UK_WORDS_RX.search(c) and not _COMMERCIAL_CUE_RX.search(c)
           and not _UK_HOME_RX.search(c)]
    if lob_code == "LOB-PA":
        return [c for c in out if _CAR_CUE_RX.search(c)]
    if lob_code:
        out = [c for c in out if not _CAR_CUE_RX.search(c)]
    if lob_code == "LOB-RN":
        out = [c for c in out if not _STRUCT_RX.search(c)]
    return out


def _lob_text(lab: dict) -> str:
    return f"{lab.get('code', '')} {lab.get('name', '')} {' '.join(_cues(lab))}"


def _pick_fnol_codes(rng: random.Random) -> tuple[dict, dict, bool, bool]:
    lobs, perils = _tax("lines_of_business"), _tax("perils")
    real = bool(lobs and perils)
    if not real:
        lobs, perils = _FALLBACK_LOB, _FALLBACK_PERILS
    personal = [lab for lab in lobs if _PERSONAL_LOB_RX.search(str(lab.get("name", "")))] or lobs
    codes = {lab["code"]: lab for lab in personal}
    # A peril is offered on a line only when it has a cue that fits that line.
    fits = {pr["code"]: sorted(c for c in set(pr.get("lines", [])) & set(codes) if _fnol_cues(pr, c))
            for pr in perils} if real else {}
    eligible = [pr for pr in perils if not _FNOL_SKIP_RX.search(pr["code"]) and fits.get(pr["code"])] \
        if real else perils
    peril = rng.choice(eligible or perils)
    lob_codes = fits.get(peril["code"]) or sorted(set(peril.get("lines", [])) & set(codes)) or sorted(codes)
    lob = codes[rng.choice(lob_codes)]
    return lob, peril, bool(_AUTO_RX.search(str(lob.get("name", lob["code"])))), real


def _paginate(rng: random.Random, blocks: list[str], anchor: int) -> tuple[str, str]:
    """Split blocks into 2-3 pages with [page N] markers; return text and page of ``anchor``."""
    n = rng.randint(2, min(3, len(blocks)))
    cuts = sorted(rng.sample(range(1, len(blocks)), n - 1))
    pages, start, ref = [], 0, UNKNOWN
    for k, end in enumerate(cuts + [len(blocks)], start=1):
        if start <= anchor < end:
            ref = f"p{k}"
        pages.append(f"[page {k}]\n" + "\n".join(blocks[start:end]))
        start = end
    return "\n\n".join(pages), ref


def _fnol(rng: random.Random, difficulty: str) -> dict:
    lob, peril, auto, real = _pick_fnol_codes(rng)
    p = common.person(rng)
    a = common.us_address(rng)
    for _ in range(60):  # no ice dams in Texas, no hurricanes in Minnesota
        if a["state"] in _PERIL_STATES.get(peril["code"], {a["state"]}):
            break
        a = common.us_address(rng)
    phrase = rng.choice(_fnol_cues(peril, lob["code"] if real else "") or _cues(peril))  # the peril cue, verbatim
    if _STREET_CUE_RX.search(phrase):  # on the road or in the street, not at the insured's home
        s1, s2 = rng.sample(common.STREETS, 2)
        loc = f"{s1} and {s2}, {a['city']}, {a['state']}"
    else:
        loc = f"{a['line1']}, {a['city']}, {a['state']} {a['zip']}"
    pol = f"{'PA' if auto else 'HO'}-{rng.randint(1000000, 9999999)}"
    d_loss = common.date_between(rng)
    months = _season(peril["code"])
    for _ in range(60):  # seasonal perils happen in their season (no frozen pipes in June)
        if d_loss.month in months:
            break
        d_loss = common.date_between(rng)
    d_rep = d_loss + _dt.timedelta(days=rng.randint(1, 4))
    h = rng.choice([21, 22, 23, 0, 1, 2, 3, 4, 5]) if _NIGHT_CUE_RX.search(phrase) else rng.randint(0, 23)
    m = rng.choice(range(0, 60, 5))
    style = _dstyle(rng)
    dstr, tstr = common.fmt_date(d_loss, style), _time_str(rng, h, m)
    crime, collision = peril["code"] in _CRIME_PERILS, peril["code"] in _COLLISION_PERILS
    p_police = 0.8 if crime else 0.5 if collision else 0.0
    police = f"{rng.choice(['PD', 'SO', 'RPT'])}-{rng.randint(100000, 999999)}" if rng.random() < p_police else None
    injuries = rng.choice(["yes", "no", "no"]) if collision else "no"
    est = common.amount(rng, *_est_range(peril["code"], auto, phrase, lob["code"] == "LOB-RN"))
    est = float(round(est, -2) if est < 10000 else round(est, -3)) or 100.0  # a caller gives a round figure
    estr = f"${est:,.0f}"
    phone = _phone(rng, a["state"])
    present = {"police": police is not None, "injuries": True, "estimate": True, "phone": True,
               "time": not _GRADUAL_CUE_RX.search(phrase)}
    if difficulty == "missing":
        for f in _drop(rng, [k for k, v in present.items() if v], rng.randint(1, 2)):
            present[f] = False

    # The wording follows the channel: a call note reports what the caller said,
    # an email is written by the insured in the first person.
    renderer = rng.choice(["call_note", "email", "form"])
    call = renderer == "call_note"
    inj_text = {"yes": rng.choice(["Driver reports minor neck pain", "Passenger taken to urgent care"]),
                "no": rng.choice(["No injuries", "Nobody was hurt"])}[injuries]
    facts = [("Policy number", pol, f"Policy number {pol}."),
             ("Insured", p["full"], f"Insured {p['full']} reporting the loss." if call else f"Insured: {p['full']}.")]
    if difficulty == "ambiguous":
        facts.append(("Date reported", common.fmt_date(d_rep, style), f"Reported on {common.fmt_date(d_rep, style)}."))
    facts.append(("Date of loss", dstr, f"Loss occurred on {dstr}."))
    if present["time"]:
        facts.append(("Time of loss", tstr, f"Time of loss approx. {tstr}."))
    if difficulty == "ambiguous":
        rt = _time_str(rng, (h + rng.randint(2, 9)) % 24, rng.choice(range(0, 60, 5)))
        facts.append(("Submitted at" if renderer == "form" else "Call received", rt,
                      f"Call received at {rt}." if call else f"I am sending this at {rt}."))
    facts += [("Loss location", loc, f"Location of loss: {loc}."),
              ("Description", phrase, f"Caller reports {phrase}." if call else f"What happened: {phrase}.")]
    if present["police"]:
        facts.append(("Police report no.", police, f"Police report filed, report number {police}."))
    elif crime:
        facts.append(("Police report no.", "pending", "Police have been told; no report number yet." if call
                      else "I have told the police but do not have a report number yet."))
    elif collision and rng.random() < 0.5:
        facts.append(("Police report no.", "none", "No police report was made."))
    if present["injuries"]:
        facts.append(("Injuries", inj_text, f"{inj_text}."))
    if present["estimate"]:
        facts.append(("Estimated damage", estr, f"Caller estimates damage at about {estr}." if call
                      else f"I estimate the damage at about {estr}."))
    if present["phone"]:
        facts.append(("Callback number", phone, f"Best callback number {phone}."))
    if difficulty == "adversarial":
        ref = f"{'PA' if auto else 'HO'}-{rng.randint(1000000, 9999999)}"
        prior = common.fmt_date(d_loss.replace(year=d_loss.year - rng.randint(1, 3)) if not (d_loss.month == 2 and d_loss.day == 29)
                                else d_loss - _dt.timedelta(days=700), style)
        agent_phone = _phone(rng, a["state"])
        facts += [("Claim reference", ref, f"Our claim reference is {ref} (not the policy number)." if call
                   else f"Claim reference from an earlier letter: {ref} (not the policy number)."),
                  ("Prior loss", f"{prior} (closed)", f"Prior claim on {prior} for a different loss, closed."),
                  ("Agent phone", agent_phone, f"Agent desk line {agent_phone}." if call
                   else f"My agent's desk line is {agent_phone}.")]
        rng.shuffle(facts)
        facts.sort(key=lambda f: f[0] not in ("Policy number", "Insured"))  # a report still opens with who

    anchor = next(i for i, f in enumerate(facts) if f[0] == "Date of loss")
    page_ref = UNKNOWN
    if renderer == "call_note":
        agent = common.person(rng)
        text = common.render_call_note(rng, agent["full"], p["full"], common.fmt_date(d_rep, style),
                                       [f[2] for f in facts])
    else:
        blocks = [f"{k}: {v}" for k, v, _ in facts] if renderer == "form" else [f[2] for f in facts]
        if rng.random() < 0.4:
            body, page_ref = _paginate(rng, blocks, anchor)
        else:
            body = "\n".join(blocks)
        if renderer == "form":
            text = "FIRST NOTICE OF LOSS - ONLINE FORM\n" + body
        else:
            text = _email(rng, common.email(rng, p), "claims@example.com",
                                       f"New claim - {lob.get('name', 'loss')}", body, common.fmt_date(d_rep, style))
    if difficulty == "noisy":
        markers = [f"[page {k}]" for k in range(1, 4)]
        text = _noise(rng, text, [pol, p["full"], dstr, tstr, loc, phrase, police or "", estr, phone, *markers,
                                  "CALL NOTE |", common.fmt_date(d_rep, style)], ocr_ok=False,
                      strip_page_header=True)
    target = {
        "policy_number": pol, "insured_name": p["full"], "date_of_loss": d_loss.isoformat(),
        "time_of_loss": f"{h:02d}:{m:02d}" if present["time"] else UNKNOWN,
        "loss_location": loc, "loss_description": _locate(text, phrase),
        "police_report_number": police if present["police"] else UNKNOWN,
        "injuries": injuries if present["injuries"] else UNKNOWN,
        "estimated_amount": common.money_str(est) if present["estimate"] else UNKNOWN,
        "contact_phone": phone if present["phone"] else UNKNOWN,
        "page_ref": page_ref,
    }
    linked = {"peril": peril["code"], "lob": lob["code"]} if real else {}
    return {"input": text, "target": target, "renderer": renderer, "meta": {"linked_codes": linked}}


# -------------------------------------------------------------- submission

_FALLBACK_CLOB = [{"code": "LOB-CPROP", "name": "Commercial Property", "cues": []},
                  {"code": "LOB-GL", "name": "General Liability", "cues": []}]
_COMM_RX = re.compile(r"commercial|general liability|workers|umbrella|business owners|inland marine|professional|cyber",
                      re.I)
_PERSONAL_RX = re.compile(r"personal|home|renter|condo|dwelling|private", re.I)
_INDUSTRY = ["Fabrication", "Logistics", "Bakery", "Plastics", "Hardware", "Printing", "Cold Storage"]
_OCCUPANCY = ["Office", "Warehouse", "Manufacturing", "Retail", "Distribution"]
_CONSTRUCTION = ["Frame", "Joisted masonry", "Non-combustible", "Fire resistive"]
_IND_SMALL = ["Bakery", "Hardware", "Printing", "Florist", "Bookshop", "Dental Practice"]
_IND_PROF = ["Accounting", "Architects", "Engineering Consultants", "Consulting", "Law Group", "Surveyors"]
# Per line of business: insured industries, schedule occupancies, loss-run
# descriptions, location count, per-location value (x 10,000) and largest-loss
# range. Only property-type lines carry a TIV schedule.
_PROP = {"industry": _INDUSTRY, "occupancy": _OCCUPANCY, "locs": (1, 6), "tiv": (5, 400), "big": (15000, 180000),
         "loss": ["water damage", "roof collapse", "small fire", "theft of equipment", "wind damage"]}
_LOB_PROFILE = {
    "LOB-CP": _PROP, "LOB-CPROP": _PROP,
    "LOB-BOP": {"industry": _IND_SMALL, "occupancy": ["Office", "Retail"], "locs": (1, 2), "tiv": (5, 120),
                "big": (5000, 60000), "loss": ["water damage", "slip and fall", "theft of equipment", "small fire",
                                               "broken shop window"]},
    "LOB-IM": {"industry": ["Fabrication", "Logistics", "Hardware", "Printing", "Contracting"],
               "occupancy": ["Warehouse", "Distribution", "Office"], "locs": (1, 4), "tiv": (5, 150),
               "big": (10000, 120000), "loss": ["theft of equipment", "contractor's equipment damage",
                                                "cargo damaged in transit"]},
    "LOB-GL": {"industry": _INDUSTRY, "occupancy": _OCCUPANCY, "locs": (1, 6), "big": (15000, 180000),
               "loss": ["slip and fall", "customer injury on premises", "product liability claim",
                        "property damage at a client site"]},
    "LOB-PL": {"industry": _IND_PROF, "occupancy": ["Office"], "locs": (1, 3), "big": (20000, 250000),
               "loss": ["claim alleging a missed filing deadline", "design error claim",
                        "client claim over negligent advice"]},
    "LOB-CY": {"industry": _INDUSTRY + _IND_PROF[:2], "occupancy": _OCCUPANCY, "locs": (1, 4), "big": (15000, 200000),
               "loss": ["ransomware incident", "fraudulent funds transfer after phishing",
                        "data breach notification costs"]},
    "LOB-WC": {"industry": _INDUSTRY, "occupancy": ["Warehouse", "Manufacturing", "Distribution", "Retail"],
               "locs": (1, 6), "big": (15000, 180000),
               "loss": ["forklift injury to an employee", "employee back strain", "hand laceration on a machine",
                        "employee slip and fall"]},
    "LOB-CA": {"industry": ["Logistics", "Courier", "Hardware", "Bakery", "Fabrication"],
               "occupancy": ["Warehouse", "Distribution", "Office"], "locs": (1, 4), "big": (15000, 180000),
               "loss": ["delivery van collision", "rear-end collision", "backing accident in a loading yard"]},
    "LOB-UMB": {"industry": _INDUSTRY, "occupancy": _OCCUPANCY, "locs": (1, 6), "big": (15000, 180000),
                "loss": ["slip and fall", "auto liability claim", "product liability claim"]},
}
# Largest-loss range (USD) per loss-run description, so a "small fire" is never
# six figures. check_item applies the same table.
_LOSS_RANGE = {
    "water damage": (8000, 120000), "roof collapse": (40000, 250000), "small fire": (3000, 35000),
    "theft of equipment": (3000, 60000), "wind damage": (8000, 150000), "slip and fall": (5000, 150000),
    "broken shop window": (800, 6000), "contractor's equipment damage": (5000, 90000),
    "cargo damaged in transit": (3000, 80000), "customer injury on premises": (5000, 150000),
    "product liability claim": (10000, 250000), "property damage at a client site": (3000, 80000),
    "claim alleging a missed filing deadline": (20000, 250000), "design error claim": (25000, 250000),
    "client claim over negligent advice": (20000, 250000), "ransomware incident": (15000, 200000),
    "fraudulent funds transfer after phishing": (10000, 150000), "data breach notification costs": (8000, 120000),
    "forklift injury to an employee": (10000, 150000), "employee back strain": (2000, 40000),
    "hand laceration on a machine": (2000, 30000), "employee slip and fall": (3000, 60000),
    "delivery van collision": (5000, 120000), "rear-end collision": (3000, 50000),
    "backing accident in a loading yard": (1000, 20000), "auto liability claim": (10000, 250000),
}
# Occupancies each kind of insured can have (a dental practice is an office,
# cold storage is a warehouse, never retail).
_IND_OCC = {
    "Fabrication": ["Manufacturing", "Warehouse", "Office"], "Logistics": ["Warehouse", "Distribution", "Office"],
    "Bakery": ["Retail", "Manufacturing"], "Plastics": ["Manufacturing", "Warehouse"],
    "Hardware": ["Retail", "Warehouse"], "Printing": ["Manufacturing", "Office"],
    "Cold Storage": ["Warehouse", "Distribution"], "Florist": ["Retail"], "Bookshop": ["Retail"],
    "Dental Practice": ["Office"], "Contracting": ["Warehouse", "Office"], "Courier": ["Distribution", "Office"],
}
# Limits a firm would ask for on each line (the largest is checked in check_item).
_LIMITS = {"LOB-BOP": [300000.0, 500000.0, 1000000.0], "LOB-PL": [1000000.0, 2000000.0, 3000000.0, 5000000.0],
           "LOB-CY": [500000.0, 1000000.0, 2000000.0, 3000000.0, 5000000.0], "LOB-WC": [500000.0, 1000000.0],
           "LOB-IM": [250000.0, 500000.0, 1000000.0], "LOB-GL": [1000000.0, 2000000.0],
           "LOB-CA": [500000.0, 1000000.0], "LOB-UMB": [1000000.0, 2000000.0, 5000000.0, 10000000.0]}
# Loss-run descriptions that only fit some trades (no design error at an accounting firm).
_LOSS_TRADES = {
    "design error claim": ("Architects", "Engineering Consultants"),
    "claim alleging a missed filing deadline": ("Accounting", "Law Group"),
    "client claim over negligent advice": ("Accounting", "Consulting", "Law Group", "Surveyors"),
    "product liability claim": ("Fabrication", "Bakery", "Plastics", "Hardware", "Printing"),
    "forklift injury to an employee": ("Fabrication", "Logistics", "Plastics", "Hardware", "Cold Storage"),
    "hand laceration on a machine": ("Fabrication", "Plastics", "Printing", "Bakery"),
    "broken shop window": ("Florist", "Bookshop", "Bakery", "Hardware"),
    "contractor's equipment damage": ("Contracting", "Fabrication"),
}


def _losses_for(prof: dict, industry: str) -> list[str]:
    return [d for d in prof["loss"] if industry in _LOSS_TRADES.get(d, (industry,))] or prof["loss"]


def _limit_request(rng: random.Random, code: str, has_tiv: bool, tiv_total: float, staff: int,
                   both: bool) -> tuple[float, str]:
    """The requested limit and the sentence a broker would write for that line.
    Property lines ask for a blanket or loss limit tied to the values; liability
    lines use occurrence wording, professional and cyber lines claim wording."""
    m = lambda v: common.fmt_amount(v, "USD", 0)  # noqa: E731
    if has_tiv and code not in ("LOB-BOP", "LOB-IM"):
        if rng.random() < 0.6:
            return tiv_total, f"Requesting a blanket limit of {m(tiv_total)} across all locations."
        share = rng.uniform(0.5, 0.8)
        # A loss limit never exceeds the values: small schedules round to 10,000.
        occ = (min(tiv_total, max(100000.0, float(round(tiv_total * share, -5)))) if tiv_total >= 100000
               else max(10000.0, float(round(tiv_total * share, -4))))
        return occ, f"Requesting a loss limit of {m(occ)} per occurrence."
    if code == "LOB-IM":
        occ = max([v for v in _LIMITS["LOB-IM"] if v <= tiv_total] or [float(round(tiv_total, -4))])
        return occ, f"Requested limit: {m(occ)} any one occurrence."
    if code in ("LOB-PL", "LOB-CY"):
        size = [1000000.0] if staff <= 25 else [1000000.0, 2000000.0] if staff <= 75 else [2000000.0, 3000000.0, 5000000.0]
        occ = rng.choice(size)
        if both:
            return occ, f"Requesting limits of {m(occ)} per claim / {m(occ * rng.choice([1, 2]))} aggregate."
        return occ, f"Requested limit: {m(occ)} per claim."
    if code == "LOB-WC":
        occ = rng.choice(_LIMITS["LOB-WC"])
        return occ, f"Requesting employers liability limits of {m(occ)} each accident."
    if code == "LOB-CA":
        occ = rng.choice(_LIMITS["LOB-CA"])
        return occ, f"Requesting a combined single limit of {m(occ)}."
    if code == "LOB-UMB":
        occ = rng.choice(_LIMITS["LOB-UMB"])
        return occ, f"Requesting an umbrella limit of {m(occ)} each occurrence and in the aggregate."
    occ = rng.choice(_LIMITS.get(code, [1000000.0, 2000000.0]))
    if both:
        return occ, f"Requesting liability limits of {m(occ)} per occurrence / {m(occ * 2)} aggregate."
    return occ, f"Requested liability limit: {m(occ)} per occurrence."


_PROPERTY_RX = re.compile(r"property|business owners|inland marine", re.I)


def _is_property(lob: dict) -> bool:
    return bool(_PROPERTY_RX.search(str(lob.get("name", ""))))


def _submission(rng: random.Random, difficulty: str) -> dict:
    clobs = _tax("lines_of_business")
    real = bool(clobs)
    pool = [lab for lab in clobs if _COMM_RX.search(str(lab.get("name", "")))
            and not _PERSONAL_RX.search(str(lab.get("name", "")))] if real else []
    pool = (pool or clobs or _FALLBACK_CLOB) if real else _FALLBACK_CLOB
    # Weight property-type lines so most submissions still carry a TIV schedule.
    prop_pool = [lab for lab in pool if _is_property(lab)]
    other_pool = [lab for lab in pool if not _is_property(lab)]
    lob = rng.choice(prop_pool if prop_pool and (not other_pool or rng.random() < 0.55) else other_pool)
    lob_written = lob.get("name", lob["code"])
    has_tiv = _is_property(lob)
    prof = _LOB_PROFILE.get(lob["code"]) or (_PROP if has_tiv else _LOB_PROFILE["LOB-GL"])
    industry = rng.choice(prof["industry"])
    insured = f"{rng.choice(common.SURNAMES)} {industry} {rng.choice(['LLC', 'Inc.', 'Co.'])}"
    # A professional firm works from offices, whatever line it is buying.
    allowed = ["Office"] if industry in _IND_PROF else _IND_OCC.get(industry, prof["occupancy"])
    occs = [o for o in prof["occupancy"] if o in allowed] or allowed
    bp = common.person(rng)
    broker = rng.choice([f"{rng.choice(common.SURNAMES)} Risk Partners", f"{rng.choice(common.SURNAMES)} & Co Insurance Brokers",
                         f"{rng.choice(common.TOWNS_US)[0]} Insurance Services"])
    eff = common.date_between(rng, common.BASE_DATE + _dt.timedelta(days=60), 300)
    style = _dstyle(rng)
    n_loc = rng.randint(*prof["locs"])
    rows, tivs, staff = [], [], 0
    for i in range(n_loc):
        a = common.us_address(rng)
        addr = f"{a['line1']}, {a['city']}, {a['state']} {a['zip']}"
        if has_tiv:
            tiv = float(rng.randint(*prof["tiv"]) * 10000)
            tivs.append(tiv)
            row = [str(i + 1), addr, rng.choice(occs), rng.choice(_CONSTRUCTION), common.fmt_amount(tiv, "USD", 0)]
            rows.append(row[:3] + row[4:] if lob["code"] == "LOB-IM" else row)
        else:  # liability-type lines schedule premises and headcount, not values
            heads = rng.randint(3, 120 // n_loc + 3)
            staff += heads
            rows.append([str(i + 1), addr, rng.choice(occs), str(heads)])
    tiv_total = sum(tivs)
    if has_tiv:
        if rng.random() < 0.6:
            rows.append(["", "TOTAL", ""] + ([] if lob["code"] == "LOB-IM" else [""]) +
                        [common.fmt_amount(tiv_total, "USD", 0)])
        # Inland marine schedules equipment kept at each site, not buildings.
        sched = common.render_table(["Loc", "Address", "Kept at", "Equipment value"] if lob["code"] == "LOB-IM"
                                    else ["Loc", "Address", "Occupancy", "Construction", "TIV"], rows)
    else:
        sched = common.render_table(["Loc", "Address", "Occupancy", "Employees"], rows)

    n_years = rng.randint(3, 5)
    first = eff.year - n_years
    big_year = rng.randrange(n_years)
    big_desc = rng.choice(_losses_for(prof, industry))
    big = common.amount(rng, *_LOSS_RANGE.get(big_desc, prof["big"]))
    lrows, paid_total = [], 0.0
    with_incurred = difficulty == "ambiguous" or rng.random() < 0.3
    for k in range(n_years):
        # Frequency follows the line: a small firm rarely has more than one cyber,
        # professional or umbrella claim a year; quiet years happen on every line.
        low_freq = lob["code"] in ("LOB-CY", "LOB-PL", "LOB-UMB")
        claims = rng.choice([0, 0, 0, 1] if low_freq else [0, 0, 1, 1, 2, 3, 4])
        paid = round(sum(common.amount(rng, 300, min(12000, big * 0.9)) for _ in range(claims)), 2)
        if k == big_year:
            claims += 1
            paid = round(paid + big, 2)
        # The current policy year still has open claims with reserves; older
        # years are mostly closed.
        if not claims:
            reserved = 0.0
        elif k == n_years - 1:
            reserved = common.amount(rng, 1000, 20000)
        else:
            reserved = common.amount(rng, 500, 8000) if rng.random() < 0.15 else 0.0
        # No single claim may exceed the stated largest loss, on paid or incurred:
        # the big claim is closed, and reserves keep every other claim below it.
        others = claims - (1 if k == big_year else 0)
        room = round(others * big * 0.9 - (paid - (big if k == big_year else 0)), 2)
        reserved = min(reserved, room)
        reserved = reserved if reserved >= 300 else 0.0
        paid_total = round(paid_total + paid, 2)
        row = [f"{first + k}-{first + k + 1}", str(claims), common.fmt_amount(paid, "USD", 0),
               common.fmt_amount(reserved, "USD", 0)]
        if with_incurred:
            row.append(common.fmt_amount(paid + reserved, "USD", 0))
        lrows.append(row)
    lheads = ["Policy year", "Claims", "Paid", "Reserved"] + (["Incurred"] if with_incurred else [])
    lossrun = common.render_table(lheads, lrows)

    occ, limit_line = _limit_request(rng, lob["code"], has_tiv, tiv_total, staff,
                                     difficulty == "ambiguous" or rng.random() < 0.4)
    present = {"effective": True, "limit": True, "largest": True, "broker_name": True}
    if difficulty == "missing":
        for f in _drop(rng, list(present), rng.randint(1, 2)):
            present[f] = False
    eff_s = common.fmt_date(eff, style)
    big_s = common.fmt_amount(big, "USD", rng.choice([0, 1]))
    lines = [f"Please find attached our submission for {insured}" + (f", {lob_written}." if True else ".")]
    lines.append(f"Line of business: {lob_written}")
    if lob["code"] in ("LOB-CY", "LOB-PL"):
        # Cyber and professional underwriters rate on revenue (and records held), not values.
        revenue = round(max(staff, 3) * rng.randint(90, 220), -1) * 1000
        lines.append(f"Annual revenue: {common.fmt_amount(float(revenue), 'USD', 0)}" +
                     (f"; about {rng.randint(2, 60) * 1000:,} customer records held." if lob["code"] == "LOB-CY" else "."))
    if present["effective"]:
        lines.append(f"Proposed effective date: {eff_s}")
    if difficulty in ("ambiguous", "adversarial"):
        lines.append(f"We need quotes by {common.fmt_date(eff - _dt.timedelta(days=rng.randint(10, 30)), style)}.")
    if present["limit"]:
        lines.append(limit_line)
    if difficulty == "ambiguous" and has_tiv:
        lines.append(f"Total values are roughly {common.fmt_amount(round(tiv_total, -5) or 100000.0, 'USD', 0)}; "
                     "see the schedule for exact figures.")
    if present["largest"]:
        lines.append(f"Largest single loss: {first + big_year}-{first + big_year + 1} {big_desc}, {big_s} paid.")
    if difficulty == "adversarial":
        old_desc = rng.choice(_losses_for(prof, industry))
        old = common.amount(rng, *_LOSS_RANGE.get(old_desc, prof["big"]))
        lines.append(f"For full disclosure, the insured had a {common.fmt_amount(old, 'USD', 0)} "
                     f"loss ({old_desc}) in "
                     f"{first - rng.randint(2, 5)}, before the loss-run period; it is closed.")
    ba = common.us_address(rng)
    sig = [bp["full"], broker if present["broker_name"] else "Commercial lines team"]
    if difficulty == "adversarial" or rng.random() < 0.3:
        sig.append(f"{ba['line1']}, {ba['city']}, {ba['state']} {ba['zip']}")
    sig.append(_phone(rng, ba["state"]))
    intro = "\n".join(lines)
    sched_block = "SCHEDULE OF LOCATIONS\n" + sched
    sent = eff - _dt.timedelta(days=50)
    valued = sent - _dt.timedelta(days=rng.randint(3, 30))  # a loss run is valued before the email is sent
    loss_block = f"LOSS RUN ({n_years} years, valued {common.fmt_date(valued, style)})\n" + lossrun
    paged = n_loc >= 3 or rng.random() < 0.5
    if paged:
        body = (f"[page 1]\nHi team,\n\n{intro}\n\nThanks,\n" + "\n".join(sig) +
                f"\n\n[page 2]\n{sched_block}\n\n[page 3]\n{loss_block}")
    else:
        body = f"Hi team,\n\n{intro}\n\n{sched_block}\n\n{loss_block}\n\nThanks,\n" + "\n".join(sig)
    text = _email(rng, common.email(rng, bp), "submissions@example.com",
                               f"Submission - {insured} - {lob_written}", body, common.fmt_date(sent, style))
    if difficulty == "noisy":
        protect = [insured, broker, lob_written, eff_s, big_s, sched, lossrun, "[page 1]", "[page 2]", "[page 3]",
                   common.fmt_amount(occ, "USD", 0)]
        text = _noise(rng, text, protect, strip_page_header=True, ocr_ok=False)
    target = {
        "insured_name": insured, "broker_name": broker if present["broker_name"] else UNKNOWN,
        "effective_date": eff.isoformat() if present["effective"] else UNKNOWN,
        "line_of_business": lob_written,
        "total_insured_value": common.money_str(tiv_total) if has_tiv else UNKNOWN,
        "number_of_locations": str(n_loc), "loss_years_reported": str(n_years),
        "total_paid_losses": common.money_str(paid_total),
        "largest_single_loss": common.money_str(big) if present["largest"] else UNKNOWN,
        "requested_limit": common.money_str(occ) if present["limit"] else UNKNOWN,
    }
    return {"input": text, "target": target, "renderer": "email",
            "meta": {"linked_codes": {"lob": lob["code"]} if real else {}}}


# ----------------------------------------------------------------- KYC/loan

_ID_WRITTEN = {"drivers_license": ["Driver's license", "DL"], "passport": ["Passport", "PASSPORT"],
               "state_id": ["State ID card"], "national_id_card": ["National identity card"],
               "residence_permit": ["Residence permit"]}
_PURPOSE_WRITTEN = {"home_improvement": ["Home improvements", "Kitchen renovation"],
                    "debt_consolidation": ["Consolidate credit cards", "Debt consolidation"],
                    "vehicle_purchase": ["Buy a used car", "Vehicle purchase"], "education": ["Tuition fees"],
                    "business": ["Start-up costs for my side business"], "medical": ["Medical bills"],
                    "other": ["Wedding costs", "Other - moving costs"]}
# Loan size per purpose, in thousands (moving or wedding costs are small loans).
_LOAN_RANGE = {"home_improvement": (3, 40), "debt_consolidation": (2, 35), "vehicle_purchase": (4, 40),
               "education": (2, 30), "business": (5, 60), "medical": (1, 20), "other": (1, 12)}
_EMPLOYERS = ["Mockridge Logistics", "Sample Health Partners", "Testwood Engineering", "Demo Retail Group",
              "Placeholt School District", "Fixture County Government"]
_EMPLOYERS_UK = ["Mockridge Logistics Ltd", "Sample Health Partners", "Testwood Engineering Ltd", "Demo Retail Group plc",
                 "Placeholt Academy Trust", "Fixture City Council"]
_ID_WRITTEN_UK = {"drivers_license": ["Driving licence", "Photocard driving licence"],
                  "national_id_card": ["EU national identity card"]}


def _fake_id(rng: random.Random) -> str:
    return "TEST-ID-" + "".join(rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789") for _ in range(6))


def _kyc(rng: random.Random, difficulty: str) -> dict:
    uk = rng.random() < 0.3
    p = common.person(rng)
    dob = _dt.date(rng.randint(1958, 2003), rng.randint(1, 12), rng.randint(1, 28))
    style = _dstyle(rng, uk)
    a = common.uk_address(rng) if uk else common.us_address(rng)
    pc = a["postcode"] if uk else a["zip"]
    id_type = rng.choice(["passport", "drivers_license", "national_id_card", "residence_permit"] if uk else
                         ["passport", "drivers_license", "state_id"])
    id_written = rng.choice((_ID_WRITTEN_UK if uk else {}).get(id_type) or _ID_WRITTEN[id_type])
    employers = _EMPLOYERS_UK if uk else _EMPLOYERS
    id_no = _fake_id(rng)
    employer = rng.choice(employers)
    age = common.BASE_DATE.year - dob.year
    income = float(rng.randint(*((18, 48) if age < 25 else (22, 85) if age < 30 else (18, 180))) * 1000)
    cur = "GBP" if uk else "USD"
    # UK personal loans exclude business purposes.
    purpose = rng.choice([x for x in PURPOSES if not (uk and x == "business")])
    lo, hi = _LOAN_RANGE[purpose]
    hi = max(lo, min(hi, int(income * 0.35 // 1000)))  # at most about a third of the annual income
    loan = float(rng.randint(lo, hi) * 1000)
    mstyle = rng.choice([0, 0, 1, 2])  # one money format for the whole packet
    purpose_written = rng.choice(_PURPOSE_WRITTEN[purpose])
    present = {"employer": True, "id_no": True, "purpose": True, "income": True}
    if difficulty == "missing":
        for f in _drop(rng, list(present), rng.randint(1, 2)):
            present[f] = False
    inc_s, loan_s = common.fmt_amount(income, cur, mstyle), common.fmt_amount(loan, cur, mstyle)
    dob_s = common.fmt_date(dob, style)
    state = "" if uk else f"State: {a['state']}"
    page1 = [("Full name", p["full"]), ("Date of birth", dob_s), ("ID document", id_written),
             ("ID number", id_no if present["id_no"] else ""),
             ("Address", a["line1"]), ("Town/City", a["city"]), ("Postcode" if uk else "ZIP", pc)]
    if state:
        page1.insert(6, ("State", a["state"]))
    if difficulty == "ambiguous":
        pa = common.uk_address(rng) if uk else common.us_address(rng)
        page1.append(("Previous address (if under 3 years)", f"{pa['line1']}, {pa['city']}"))
    page2 = [("Employer", employer if present["employer"] else ""),
             ("Annual gross income", inc_s if present["income"] else "")]
    if difficulty == "ambiguous":
        page2.insert(1, ("Previous employer", rng.choice([e for e in employers if e != employer])))
        page2.append(("Monthly net income", common.fmt_amount(round(income / 12 * 0.72, 2), cur, mstyle)))
    page3 = [("Loan amount requested", loan_s), ("Purpose of loan", purpose_written if present["purpose"] else "")]
    pages = [("APPLICANT DETAILS", page1), ("EMPLOYMENT AND INCOME", page2), ("LOAN REQUEST", page3)]
    if difficulty == "adversarial":
        cp = common.person(rng)
        cdob = _dt.date(rng.randint(1950, 2000), rng.randint(1, 12), rng.randint(1, 28))
        pages.append(("CO-APPLICANT", [("Full name", cp["full"]), ("Date of birth", common.fmt_date(cdob, style)),
                                       ("ID number", _fake_id(rng)), ("Employer", rng.choice(employers)),
                                       ("Annual gross income",
                                        common.fmt_amount(float(rng.randint(18, 90) * 1000), cur, mstyle))]))
    blocks = [f"[page {k}] {title}\n" + common.render_kv(kv) for k, (title, kv) in enumerate(pages, start=1)]
    head = f"LOAN APPLICATION AND KYC PACKET\nApplication ref: TEST-AP-{rng.randint(100000, 999999)}\n"
    text = head + "\n\n".join(blocks)
    renderer = "form"
    if difficulty == "noisy":
        renderer = "ocr"
        text = common.ocr_noise(rng, text, rate=0.025, protect=[p["full"], dob_s, id_no, a["line1"], a["city"], pc,
                                                                 employer, inc_s, loan_s, purpose_written])
    target = {
        "applicant_name": p["full"], "date_of_birth": dob.isoformat(),
        "id_document_type": id_type, "id_document_number": id_no if present["id_no"] else UNKNOWN,
        "address_line1": a["line1"], "city": a["city"], "postcode_or_zip": pc,
        "employer": employer if present["employer"] else UNKNOWN,
        "annual_income": common.money_str(income) if present["income"] else UNKNOWN,
        "loan_amount_requested": common.money_str(loan),
        "loan_purpose": purpose if present["purpose"] else UNKNOWN,
    }
    return {"input": text, "target": target, "renderer": renderer,
            "meta": {"linked_codes": {}, "jurisdiction": "UK" if uk else "US"}}


# -------------------------------------------------------------------- API

_GEN = {"complaint": _complaint, "fnol": _fnol, "submission": _submission, "kyc_loan": _kyc}


def generate_one(rng: random.Random, subtask: str, difficulty: str) -> dict:
    """Return {"input": str, "target": dict, "renderer": str, "meta": dict}."""
    if difficulty not in common.DIFFICULTIES:
        raise ValueError(difficulty)
    item = _GEN[subtask](rng, difficulty)
    item["meta"] = {"workflow": WORKFLOW[subtask], "subtask": subtask, "difficulty": difficulty, **item["meta"]}
    return item


# ------------------------------------------------------------- check_item

_MONEY_RX = re.compile(r"(?:[$£]\s?(\d[\d,]*(?:\.\d{1,2})?)|\b(\d[\d,]*\.\d{2})\s?(?:USD|GBP)\b|"
                       r"\b(?:USD|GBP)\s?(\d[\d,]*(?:\.\d{1,2})?))")
_MONTHS = {m.lower(): i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
     "November", "December"], start=1)}
_MONTHS.update({k[:3]: v for k, v in list(_MONTHS.items())})
_MON = r"(January|February|March|April|May|June|July|August|September|October|November|December|" \
       r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
_ISO_RX = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_SLASH_RX = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b")
_LONG_RX = re.compile(_MON + r"\.? (\d{1,2}), (\d{4})")
_SHORT_RX = re.compile(r"\b(\d{1,2}) " + _MON + r" (\d{4})")
_CALL_BAD_RX = re.compile(r"\b(writing|written|attached|enclosed|enclosure)\b", re.I)
_EXACT = {
    "complaint": ["customer_name", "account_last4", "product"],
    "fnol": ["policy_number", "insured_name", "loss_location", "loss_description", "police_report_number",
             "contact_phone"],
    "submission": ["insured_name", "broker_name", "line_of_business"],
    "kyc_loan": ["applicant_name", "id_document_number", "address_line1", "city", "postcode_or_zip", "employer"],
}


def _amounts(text: str) -> list[float]:
    out = []
    for mt in _MONEY_RX.finditer(text):
        raw = next(g for g in mt.groups() if g)
        try:
            out.append(float(raw.replace(",", "")))
        except ValueError:
            pass
    return out


def _dates(text: str, uk: bool) -> list[_dt.date]:
    found = []
    for y, m, d in _ISO_RX.findall(text):
        found.append((int(y), int(m), int(d)))
    for a, b, y in _SLASH_RX.findall(text):
        found.append((int(y), int(b), int(a)) if uk else (int(y), int(a), int(b)))
    for mon, d, y in _LONG_RX.findall(text):
        found.append((int(y), _MONTHS[mon.lower()[:3]], int(d)))
    for d, mon, y in _SHORT_RX.findall(text):
        found.append((int(y), _MONTHS[mon.lower()[:3]], int(d)))
    out = []
    for y, m, d in found:
        try:
            out.append(_dt.date(y, m, d))
        except ValueError:
            pass
    return out


def _header_date(text: str, uk: bool) -> _dt.date | None:
    """The sent or call date: the email Date line or the call note header."""
    mt = re.search(r"^Date: (.+)$", text, re.M) or re.search(r"^CALL NOTE \|.*\| ([^|]+)$", text, re.M)
    ds = _dates(mt.group(1), uk) if mt else []
    return ds[0] if ds else None


def _locale_problems(text: str, uk: bool) -> list[str]:
    errs = []
    if uk:
        if re.search(r"\$|\bUSD\b", text):
            errs.append("UK document shows USD")
        if _LONG_RX.search(text):
            errs.append("UK document uses a US long date")
        if any(int(b) > 12 for _a, b, _y in _SLASH_RX.findall(text)):
            errs.append("UK document uses an MM/DD date")
        if re.search(r"\bauthoriz", text, re.I):
            errs.append("UK document uses US spelling")
    else:
        if re.search(r"£|\bGBP\b", text):
            errs.append("US document shows GBP")
        if _SHORT_RX.search(text):
            errs.append("US document uses a UK day-month date")
        if any(int(a) > 12 for a, _b, _y in _SLASH_RX.findall(text)):
            errs.append("US document uses a DD/MM date")
        if "Yours faithfully" in text:
            errs.append("US document uses a UK sign-off")
    return errs


def _newest(text: str) -> str:
    """The newest message only: quoted earlier emails and enclosures removed."""
    return re.split(r"\n-----Original Message-----|\nEnclosure - |\n> ", text)[0]


def check_item(subtask: str, text: str, target: dict, meta: dict) -> list[str]:
    """Plausibility and gold-consistency problems in one built item (empty when fine)."""
    errs: list[str] = []
    meta = meta or {}
    uk = meta.get("jurisdiction") == "UK"
    for f in _EXACT.get(subtask, []):
        v = target.get(f, UNKNOWN)
        if v != UNKNOWN and v not in text:
            errs.append(f"{f} {v!r} is not copied verbatim from the input")
    errs += _locale_problems(text, uk)
    call_note = meta.get("renderer") == "call_note" or bool(re.match(r"CALL NOTE \|", text))
    if call_note and _CALL_BAD_RX.search(text):
        errs.append("call note uses written-channel wording")
    if (call_note or re.search(r"^From: ", text, re.M)) and "[scan quality" in text:
        errs.append("OCR scan marker on a typed call note or email")
    if not call_note and re.search(r"\bcaller (reports|estimates)\b", text, re.I):
        errs.append("written document uses call-note wording")
    if text.startswith("From:") and re.search(r"\bthis letter\b", text):
        errs.append("email calls itself a letter")
    if not text.startswith("From:") and "-----Original Message-----" in text:
        errs.append("letter carries an email quote block")
    links = meta.get("linked_codes") or {}
    tax_for = {"cfpb_code": "cfpb_product_issue", "fca_code": "fca_ps25_19_slice", "peril": "perils",
               "lob": "lines_of_business"}
    for k, code in sorted(links.items()):
        stem = tax_for.get(k)
        if stem and _tax(stem) is not None and code not in _codes(stem):
            errs.append(f"linked {k} {code!r} is not in {stem}")

    if subtask == "complaint":
        if uk and ("cfpb_code" in links or "fca_code" not in links):
            errs.append("UK complaint must link an FCA slice code, not a CFPB code")
        if not uk and ("fca_code" in links or "cfpb_code" not in links):
            errs.append("US complaint must link a CFPB code, not an FCA code")
        new = _newest(text)
        issues = target.get("issues") or []
        for it in issues:
            ev = it.get("evidence", "")
            if ev not in text:
                errs.append(f"evidence {ev!r} is not copied verbatim from the input")
        amt = target.get("amount_disputed", UNKNOWN)
        if amt == UNKNOWN:
            for it in issues:
                ev = it.get("evidence", "")
                i = new.find(ev)
                if i < 0:
                    continue
                s0 = max(new.rfind(".", 0, i), new.rfind("\n", 0, i)) + 1
                s1 = new.find(".", i + len(ev))
                sentence = new[s0:s1 if s1 >= 0 else len(new)]
                if _amounts(sentence):
                    errs.append("amount stated next to the issue evidence but amount_disputed is UNKNOWN")
            if re.search(r"(amount in dispute is|I am disputing|This comes to)\s*(?:[$£]|USD|GBP|\d)", new):
                errs.append("disputed amount stated but amount_disputed is UNKNOWN")
        else:
            val = float(amt)
            if not any(abs(a - val) < 0.005 for a in _amounts(text)):
                errs.append("amount_disputed does not appear in the input")
            prim = issues[0] if issues else {}
            if prim.get("issue") in ("unauthorized_transaction", "billing_error"):
                for merch, (lo, hi) in sorted(_MERCHANT_RANGE.items()):
                    if merch in prim.get("evidence", ""):
                        if not lo <= val <= 2 * hi:
                            errs.append(f"amount {amt} implausible for {merch}")
            if prim.get("issue") == "fees_charged" and val > 400:
                errs.append(f"fee dispute of {amt} is implausible")
            if val > 6000:
                errs.append(f"complaint amount {amt} is implausible")
        if re.search(r"\bcollect(?:ion|ions|or)\b", text, re.I) and re.search(r"30 days late", text):
            errs.append("'30 days late' wording on a debt in collections")
        d = target.get("date_of_complaint", UNKNOWN)
        if d != UNKNOWN:
            dc = _dt.date.fromisoformat(d)
            if any(x > dc for x in _dates(new, uk)):
                errs.append("a date in the complaint falls after date_of_complaint")

    elif subtask == "fnol":
        dl = target.get("date_of_loss", UNKNOWN)
        win = re.search(r"between ([^\n]{4,30}?) and ([^\n]{4,30}?)(?:[,.;\n]|$)", text)
        if win:
            a, b = _dates(win.group(1), uk), _dates(win.group(2), uk)
            if a and b and a[0] != b[0] and dl != UNKNOWN:
                errs.append("loss window spans two dates but date_of_loss is not UNKNOWN")
        rep = _header_date(text, uk)
        if dl != UNKNOWN and rep and _dt.date.fromisoformat(dl) > rep:
            errs.append("date_of_loss is after the report date")
        est = target.get("estimated_amount", UNKNOWN)
        auto = str(target.get("policy_number", "")).startswith("PA") or links.get("lob") in ("LOB-PA", "LOB-CA")
        if est == UNKNOWN:
            if re.search(r"estimat\w*[^.\n]{0,30}?(?:[$£]|USD|GBP)\s?\d", text, re.I):
                errs.append("estimate stated but estimated_amount is UNKNOWN")
        elif links.get("peril"):
            desc = target.get("loss_description", "")
            cues = {c for pr in (_tax("perils") or []) if pr["code"] == links["peril"] for c in _cues(pr)}
            lo, hi = _est_range(links["peril"], auto, desc if desc in cues else "", links.get("lob") == "LOB-RN")
            if not lo <= float(est) <= hi:
                errs.append(f"estimate {est} implausible for {links['peril']}")
            if float(est) % 100:
                errs.append("a caller's estimate should be a round figure")
        st = re.search(r", ([A-Z]{2})(?: \d{5})?$", target.get("loss_location", ""))
        if st and st.group(1) not in _PERIL_STATES.get(links.get("peril", ""), {st.group(1)}):
            errs.append(f"{links['peril']} does not happen in {st.group(1)}")
        if dl != UNKNOWN and links.get("peril") and _dt.date.fromisoformat(dl).month not in _season(links["peril"]):
            errs.append(f"{links['peril']} out of season")
        if target.get("time_of_loss") == UNKNOWN and re.search(r"Time of loss\W+\d", text, re.I):
            errs.append("time of loss stated but gold is UNKNOWN")
        if target.get("police_report_number") == UNKNOWN and re.search(
                r"report (?:number|no\.?|#)\s*:?\s*[A-Z]{2,4}-\d", text):
            errs.append("police report number stated but gold is UNKNOWN")
        vehicles = set(re.findall(r"\b(?:my|our|insured's|the insured) (car|van|truck|pickup|sedan|suv|motorcycle)\b",
                                  text, re.I))
        if len({v.lower() for v in vehicles}) > 1:
            errs.append(f"insured vehicle type changes within the document: {sorted(vehicles)}")
        if not auto and _COMMERCIAL_CUE_RX.search(target.get("loss_description", "")) and not links.get("lob", "").startswith("LOB-C"):
            errs.append("commercial loss description on a personal-lines FNOL")

    elif subtask == "submission":
        sent = _header_date(text, uk)
        eff = target.get("effective_date", UNKNOWN)
        if eff != UNKNOWN and sent and _dt.date.fromisoformat(eff) <= sent:
            errs.append("effective_date is not after the submission date")
        if eff == UNKNOWN and re.search(r"effective date:? \S*\d", text, re.I):
            errs.append("effective date stated but gold is UNKNOWN")
        mt = re.search(r"Largest single loss: \d{4}-\d{4} (.+?), [$£]", text)
        big = target.get("largest_single_loss", UNKNOWN)
        if mt and big == UNKNOWN:
            errs.append("largest loss stated but gold is UNKNOWN")
        if mt and big != UNKNOWN and mt.group(1) in _LOSS_RANGE:
            lo, hi = _LOSS_RANGE[mt.group(1)]
            if not lo <= float(big) <= hi:
                errs.append(f"largest loss {big} implausible for {mt.group(1)!r}")
        if big != UNKNOWN:
            # the stated largest loss must not be beaten by any claim in the loss run
            for row in re.finditer(r"(?m)^\s*\d{4}-\d{4}\s*\|\s*(\d+)\s*\|([^|\n]+)\|([^|\n]+)", text):
                n_cl = int(row.group(1))
                vals = [float(re.sub(r"[^\d.]", "", v) or 0) for v in (row.group(2), row.group(3))]
                if n_cl and sum(vals) > n_cl * float(big) + 0.01:
                    errs.append(f"loss-run year with {n_cl} claims incurring {sum(vals):.2f} beats the largest loss {big}")
        if any(ind in target.get("insured_name", "") for ind in _IND_PROF) and re.search(
                r"\|\s*(?:Warehouse|Distribution|Manufacturing|Retail)\s*(\||$)", text, re.M):
            errs.append("professional firm scheduled with a non-office occupancy")
        tiv, n = target.get("total_insured_value", UNKNOWN), target.get("number_of_locations", UNKNOWN)
        if tiv != UNKNOWN and n not in (UNKNOWN, "0") and not 20000 <= float(tiv) / int(n) <= 30000000:
            errs.append("TIV per location is implausible")
        for ind, occs in sorted(_IND_OCC.items()):
            if ind in target.get("insured_name", ""):
                # Any firm can have an office; a shop front must fit the trade.
                if re.search(r"\| Retail\s*\|", text) and "Retail" not in occs:
                    errs.append(f"{ind} insured with Retail occupancy")
        lim = target.get("requested_limit", UNKNOWN)
        lob_code = links.get("lob", "")
        if lim != UNKNOWN and lob_code in _LIMITS and float(lim) > max(_LIMITS[lob_code]):
            errs.append(f"requested limit {lim} implausible for {lob_code}")
        if lim != UNKNOWN and tiv != UNKNOWN and lob_code not in ("LOB-BOP",) and float(lim) > float(tiv):
            errs.append("requested property limit exceeds the total insured value")
        if lob_code in ("LOB-CP", "LOB-CPROP") and re.search(r"aggregate|liability limit", text):
            errs.append("liability-style limit wording on a property submission")
        if lob_code in ("LOB-PL", "LOB-CY") and re.search(r"per occurrence", text):
            errs.append("occurrence wording on a claims-made professional or cyber submission")
        for desc in re.findall(r"(?:\d{4}-\d{4} |loss \()([a-z' ]+?)(?:, [$£]|\))", text):
            trades = _LOSS_TRADES.get(desc)
            if trades and not any(t in target.get("insured_name", "") for t in trades):
                errs.append(f"{desc!r} does not fit the insured's trade")

    elif subtask == "kyc_loan":
        dob = target.get("date_of_birth", UNKNOWN)
        if dob != UNKNOWN:
            age = (common.BASE_DATE - _dt.date.fromisoformat(dob)).days / 365.25
            if not 18 <= age <= 90:
                errs.append("applicant age is implausible")
        inc = target.get("annual_income", UNKNOWN)
        if inc != UNKNOWN and not 5000 <= float(inc) <= 1000000:
            errs.append("annual income is implausible")
        loan = target.get("loan_amount_requested", UNKNOWN)
        if loan != UNKNOWN and inc != UNKNOWN and float(loan) > 0.6 * float(inc):
            errs.append("loan amount out of scale with income")
        purpose = target.get("loan_purpose", UNKNOWN)
        if uk and purpose == "business":
            errs.append("UK personal loan for a business purpose")
        if dob != UNKNOWN and inc != UNKNOWN and common.BASE_DATE.year - int(dob[:4]) < 25 and float(inc) > 60000:
            errs.append("income out of scale for the applicant's age")
        if loan != UNKNOWN and purpose in _LOAN_RANGE and float(loan) > _LOAN_RANGE[purpose][1] * 1000:
            errs.append(f"loan amount out of scale for {purpose}")
        if sum(1 for s in [re.search(r"[$£]\d", text), re.search(r"\d (?:USD|GBP)\b", text),
                           re.search(r"\b(?:USD|GBP) \d", text)] if s) > 1:
            errs.append("more than one money format in the packet")
        if inc == UNKNOWN and re.search(r"Annual (?:gross )?income(?: \(gross\))?: *(?:[$£]|USD|GBP)", text.split("CO-APPLICANT")[0].split("JOINT APPLICANT")[0], re.I):
            errs.append("annual income stated but gold is UNKNOWN")
    return errs


def realistic() -> list[dict]:
    """Twenty agent-written stand-ins (not human gold), loaded from realistic/b-extract.jsonl."""
    return common.read_jsonl(common.REALISTIC_DIR / f"{PACK}.jsonl")
