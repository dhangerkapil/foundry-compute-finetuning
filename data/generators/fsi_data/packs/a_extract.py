"""Pack a-extract: card dispute bundles, settlement status messages and card
transaction descriptors, extracted to fixed JSON records (Labs 3A and 3B).

Every identity, BIC, ISIN, phone and URL is obviously synthetic (see common).
Gold values are fixed before the document is rendered, so labels come from
code, never from a model.
"""

from __future__ import annotations

import datetime as _dt
import json
import random
import re

from .. import UNKNOWN
from .. import common

PACK = "a-extract"
KIND = "extract"
TRAIN_SIZE = 900
SUBTASKS = {"dispute": 0.34, "settlement": 0.33, "descriptor": 0.33}
WORKFLOW = {"dispute": "3A", "settlement": "3B", "descriptor": "3A"}

CLAIMED_ISSUES = [
    "not_recognized", "not_received", "not_as_described", "duplicate", "refund_not_credited",
    "wrong_amount", "cancelled_recurring", "atm_cash_not_dispensed", "paid_by_other_means", "other",
]
MERCHANT_RESPONSES = ["accepted", "declined", "no_response"]
STATUSES = ["matched", "unmatched", "pending", "failed", "partially_settled"]
MESSAGE_TYPES = ["MT548", "sese.024", "email"]
CHANNELS = ["online", "in_store", "recurring"]
DESCRIPTOR_TYPES = ["direct", "aggregated", "atm"]

TASK_TEXT = {
    "dispute": (
        "You read a card dispute bundle: a cardholder narrative (email, letter or call note), a transaction "
        "record (table or key-value list) and sometimes a merchant response email. Return one JSON object with "
        "cardholder_name, card_last4 (4 digits from the masked card), transaction_date, posting_date and "
        "notice_date (YYYY-MM-DD), amount and refund_amount (digits with two decimals, no symbol or commas), "
        "currency (ISO 4217), merchant_name (Title Case, as named in the transaction record), card_rail "
        "(debit or credit), claimed_issue (not_recognized, not_received, not_as_described, duplicate, "
        "refund_not_credited, wrong_amount, cancelled_recurring, atm_cash_not_dispensed, paid_by_other_means "
        "or other) and merchant_response (accepted, declined or no_response). Rules: if the narrative and the "
        "transaction record disagree on amount or a date, the transaction record wins; if the record lists "
        "several transactions, use the one the cardholder disputes and ignore balances, payments and other rows; "
        "notice_date is the earliest date the cardholder contacted the bank about this transaction (a dated "
        "email, letter or call, or an earlier call the cardholder says they made), never a date of a message "
        "from the bank or merchant; card_last4 comes only from the masked card number, never from case or "
        "reference numbers; claimed_issue follows what the cardholder says happened, not what they say it is "
        "not; merchant_response is accepted if the merchant agreed to refund all or part, declined if it "
        "refused, no_response if the cardholder says the merchant never replied, and a merchant email wins over "
        "the narrative; refund_amount is the amount the merchant refunded or agreed to refund. Any field the "
        "bundle does not state is the string UNKNOWN."
    ),
    "settlement": (
        "You read one settlement status message: an MT548-style SWIFT block, a sese.024-style XML fragment or a "
        "custodian email about a settlement break. Return one JSON object with message_type (MT548, sese.024 or "
        "email), sender_reference (SEME or the custodian's own reference), related_reference (RELA or the "
        "client's instruction reference), isin, quantity (units, or face amount for bonds, as plain digits), settlement_date and trade_date "
        "(YYYY-MM-DD), counterparty_bic, place_of_settlement (the PSET BIC), status (matched, unmatched, pending, "
        "failed or partially_settled), reason_text (the reason narrative copied verbatim), settlement_amount "
        "(digits with two decimals) and currency (ISO 4217). Status codes: MACH = matched, NMAT = unmatched, "
        "PEND = pending, PENF = failed, PART = partially_settled. Rules: when a message carries both a matching "
        "status and a settlement status, the settlement status wins; settlement_date is the intended settlement "
        "date (SETT), not an effective or actual date (ESET); related_reference is RELA, not a previous "
        "reference (PREV); counterparty_bic is the delivering or receiving agent of the counterparty, never the "
        "sender or receiver BIC in the message header; quoted or superseded earlier messages are ignored and "
        "the latest message wins. Any field the message does not state is the string UNKNOWN."
    ),
    "descriptor": (
        "You read one raw card transaction descriptor, either as a single line or as a short statement table. "
        "Return one JSON object with merchant_name (Title Case, without aggregator prefix, store number, "
        "location, phone or URL), aggregator (the payment facilitator prefix before the asterisk, such as SP, "
        "TST or PAYFAC, or none), city (Title Case), state (2-letter US code), country (ISO 3166 alpha-2; a US "
        "state code means US, GBR or UK means GB), phone (NNN-555-01NN), url (lower case), store_number (digits "
        "after # or STORE, leading zeros kept), channel (online if a URL, WWW or ONLINE appears; recurring if "
        "RECURRING, SUBSCR or MEMBERSHIP appears, and recurring wins over online; in_store if only a store "
        "number, a city and state, or (outside the US) a city and country code such as GBR appear) and "
        "descriptor_type (atm for ATM withdrawals, aggregated if there is "
        "an aggregator prefix, otherwise direct). Rules: in a statement table use the purchase row and ignore "
        "balance, payment, interest and fee rows; if both a transaction location and a head office address "
        "are shown, the transaction location wins; if two prefixes appear, the first one is the aggregator; "
        "AUTH, REF and TRACE numbers are neither phones nor store numbers. Any field the descriptor does not "
        "state is the string UNKNOWN."
    ),
}

DATE_RE = r"\d{4}-\d{2}-\d{2}"
AMOUNT_RE = r"\d+\.\d{2}"
BIC_RE = r"[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?"


def _s(pattern: str | None = None) -> dict:
    return common.str_or_unknown(pattern)


def _enum(values: list[str]) -> dict:
    return {"type": "string", "enum": list(values) + [UNKNOWN]}


def _obj(props: dict) -> dict:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def schema(subtask: str) -> dict:
    if subtask == "dispute":
        return _obj({
            "cardholder_name": _s(), "card_last4": _s(r"\d{4}"),
            "transaction_date": _s(DATE_RE), "posting_date": _s(DATE_RE),
            "amount": _s(AMOUNT_RE), "currency": _s(r"[A-Z]{3}"), "merchant_name": _s(),
            "notice_date": _s(DATE_RE), "card_rail": _enum(["debit", "credit"]),
            "claimed_issue": _enum(CLAIMED_ISSUES), "merchant_response": _enum(MERCHANT_RESPONSES),
            "refund_amount": _s(AMOUNT_RE),
        })
    if subtask == "settlement":
        return _obj({
            "message_type": _enum(MESSAGE_TYPES), "sender_reference": _s(), "related_reference": _s(),
            "isin": _s(r"[A-Z]{2}[A-Z0-9]{9}\d"), "quantity": _s(r"\d+(\.\d+)?"),
            "settlement_date": _s(DATE_RE), "trade_date": _s(DATE_RE),
            "counterparty_bic": _s(BIC_RE), "place_of_settlement": _s(BIC_RE),
            "status": _enum(STATUSES), "reason_text": _s(),
            "settlement_amount": _s(AMOUNT_RE), "currency": _s(r"[A-Z]{3}"),
        })
    if subtask == "descriptor":
        return _obj({
            "merchant_name": _s(), "aggregator": _s(), "city": _s(), "state": _s(r"[A-Z]{2}"),
            "country": _s(r"[A-Z]{2}"), "phone": _s(r"\d{3}-555-01\d{2}"), "url": _s(),
            "store_number": _s(r"\d+"), "channel": _enum(CHANNELS), "descriptor_type": _enum(DESCRIPTOR_TYPES),
        })
    raise ValueError(f"unknown subtask {subtask}")


# ------------------------------------------------------------- taxonomies

_TAX: dict[str, list[dict]] = {}


def _labels(name: str) -> list[dict]:
    if name not in _TAX:
        _TAX[name] = common.load_taxonomy(name)["labels"]
    return _TAX[name]


def _text(lab: dict) -> str:
    return " ".join([lab.get("code", ""), lab.get("name", ""), lab.get("parent", "") or "",
                     lab.get("definition", "")]).lower()


_ISSUE_KEYWORDS = [
    ("atm_cash_not_dispensed", ("atm", "cash not dispensed", "dispens")),
    ("duplicate", ("duplicate", "charged twice", "processed twice")),
    ("paid_by_other_means", ("other means", "paid by cash", "alternate payment")),
    ("cancelled_recurring", ("recurring", "cancelled", "canceled", "subscription")),
    ("refund_not_credited", ("credit not processed", "refund", "credit not")),
    ("not_received", ("not received", "non-receipt", "not provided", "never arrived", "undelivered")),
    ("not_as_described", ("not as described", "defective", "damaged", "counterfeit", "quality")),
    ("not_recognized", ("fraud", "unauthori", "recogni", "stolen", "lost card", "takeover", "card not present")),
    ("wrong_amount", ("incorrect amount", "wrong amount", "amount differs", "currency", "altered amount")),
]


def _issue_for(lab: dict) -> str:
    t = _text(lab)
    for issue, kws in _ISSUE_KEYWORDS:
        if any(k in t for k in kws):
            return issue
    return "other"


def _card_labels() -> list[dict]:
    out = []
    for lab in _labels("dispute_categories"):
        rail = str(lab.get("rail", "")).lower()
        if any(x in rail for x in ("ach", "wire", "check", "cheque", "zelle", "p2p")) and "card" not in rail:
            continue
        out.append(lab)
    return out or _labels("dispute_categories")


def _rail_for(rng: random.Random, lab: dict) -> str:
    rail = str(lab.get("rail", "")).lower()
    if "debit" in rail and "credit" not in rail:
        return "debit"
    if "credit" in rail and "debit" not in rail:
        return "credit"
    return rng.choice(["credit", "debit"])


# ------------------------------------------------------------- small helpers

# Merchant stem -> plausible purchase range; the dispute bank is US, so US spellings throughout.
_STEM_AMOUNTS = {"Electronics": (25, 2400), "Outfitters": (20, 450), "Travel Co": (120, 2400),
                 "Fitness Club": (15, 180), "Streaming": (6, 30), "Furniture": (120, 2400), "Bistro": (12, 260),
                 "Hardware": (9, 1500), "Pet Supply": (9, 300), "Books": (9, 150), "Garden Center": (12, 700),
                 "Auto Repair": (60, 1900)}
_MERCHANT_STEMS = sorted(_STEM_AMOUNTS)
_GOODS_STEMS = sorted(["Electronics", "Outfitters", "Furniture", "Hardware", "Pet Supply", "Books", "Garden Center"])
_BANKS = ["Example Bank", "Sample Federal Credit Union", "Mock National Bank", "Testwood Savings Bank"]


def _merchant(rng: random.Random, stems: list[str] | None = None) -> str:
    return f"{rng.choice(common.SURNAMES)} {rng.choice(stems or _MERCHANT_STEMS)}"


def _other_merchant(rng: random.Random, avoid: str, surname: str = "") -> str:
    for _ in range(20):
        o = _merchant(rng)
        if o != avoid and o.split(" ", 1)[0] != avoid.split(" ", 1)[0] and (not surname or surname not in o):
            return o
    return "Placeholder General Store"


def _slug(name: str) -> str:
    return "".join(c for c in name.lower() if c.isalnum())


def _money(rng: random.Random, value: float, cur: str) -> str:
    return common.fmt_amount(value, cur, rng.randint(0, 2))


def _cap(s: str) -> str:
    s = s.strip().rstrip(".")
    return (s[:1].upper() + s[1:] + ".") if s else s


def _dates_for(d: _dt.date) -> list[str]:
    return [common.fmt_date(d, st) for st in common.DATE_STYLES]


def _bundle(parts: list[tuple[str, str]]) -> str:
    return "\n\n".join(f"=== {title} ===\n{body.strip()}" for title, body in parts)


# =================================================================== dispute

# Each dispute category gets its own story, so the rendered narrative always
# supports the linked category and its regulation metadata. issue: the
# claimed_issue; text: main sentence; cues: extra sentences that fit; stems:
# merchant stems that fit; resp: merchant-contact outcomes; require and forbid:
# phrases check_item looks for in the document.
_IN_PERSON = sorted(["Bistro", "Electronics", "Hardware", "Outfitters", "Pet Supply", "Books", "Garden Center",
                     "Auto Repair"])
_RESP_DEFAULT = {"email_accept": 0.25, "email_decline": 0.25, "no_reply": 0.2, "none": 0.3}
_SERVICE_STEMS = ("Auto Repair", "Bistro", "Fitness Club", "Streaming", "Travel Co")
_BOOKING_STEMS = ("Travel Co", "Bistro", "Auto Repair")  # where "hold the booking" makes sense
_CODE_SPEC: dict[str, dict] = {
    "DSP-FR-01": {"issue": "not_recognized", "stems": _MERCHANT_STEMS, "resp": {"none": 1.0},
                  "text": "I do not recognize an online charge from {m} for {a} on {d}. I still have my card and I "
                          "did not make or authorize this purchase.",
                  "cues": ["I have never shopped with this merchant.", "Nobody else has access to my card details.",
                           "Please send me a replacement card as well."],
                  "require": ["online charge"], "forbid": ["copied", "skimm", "stolen"]},
    "DSP-FR-03": {"issue": "not_recognized", "stems": _IN_PERSON, "resp": {"none": 1.0},
                  "text": "There is an in-store charge from {m} for {a} on {d}, but I was not there and my card has "
                          "been with me the whole time. I think my card was copied.",
                  "cues": ["I have never been to that store.", "Please send me a replacement card as well."],
                  "require": ["card was copied"], "forbid": ["online"]},
    "DSP-GS-01": {"issue": "not_received", "stems": _GOODS_STEMS, "resp": _RESP_DEFAULT,
                  "text": "I paid {m} {a} on {d} for an order that never arrived, and the delivery date has long "
                          "passed.",
                  "cues": ["The tracking page has not updated in weeks.",
                           "I have emailed the seller asking where it is.",
                           "Nothing was left with a neighbor or at the front desk."],
                  "require": ["never arrived"], "forbid": []},
    "DSP-GS-03": {"issue": "not_as_described", "stems": ["Electronics", "Furniture", "Garden Center", "Hardware",
                                                         "Outfitters"], "resp": _RESP_DEFAULT,
                  "text": "On {d} I paid {m} {a}. What arrived is a different model and size from the one listed "
                          "on the website.",
                  "cues": ["It is still in its original packaging and I can send it back.",
                           "I have a screenshot of the listing I ordered from."],
                  "require": ["different model"], "forbid": ["arrived broken", "used it for"]},
    "DSP-GS-05": {"issue": "not_as_described", "stems": ["Electronics", "Hardware"], "resp": _RESP_DEFAULT,
                  "text": "On {d} I paid {m} {a}. It arrived broken and does not work, so I sent it straight back.",
                  "cues": ["I have photos showing the condition it arrived in.",
                           "The box was crushed when it was delivered."],
                  "require": ["arrived broken"], "forbid": ["used it for"]},
    "DSP-GS-08": {"issue": "not_as_described", "stems": ["Furniture", "Garden Center", "Hardware", "Outfitters",
                                                         "Pet Supply"], "resp": _RESP_DEFAULT,
                  "text": "On {d} I paid {m} {a}. I have used it for a few weeks, but the quality is far below "
                          "what was promised and it is already coming apart.",
                  "cues": ["I have photos showing the wear after normal use.",
                           "I would accept a partial refund for the poor quality."],
                  "require": ["used it for"], "forbid": ["original packaging", "arrived broken", "straight back"]},
    "DSP-AP-01": {"issue": "duplicate", "stems": _MERCHANT_STEMS, "resp": _RESP_DEFAULT,
                  "text": "{m} charged me twice for one purchase. I only bought once; the second charge of {a} on "
                          "{d} is the duplicate I am disputing.",
                  "cues": ["Both charges show the same merchant and the same amount.",
                           "I have the receipt for the single purchase I made."],
                  "require": ["charged me twice"], "forbid": []},
    "DSP-RC-01": {"issue": "refund_not_credited", "stems": _GOODS_STEMS, "resp": {"narrative_refund": 1.0},
                  "text": "I returned my purchase to {m} (charged {a} on {d}). They confirmed a refund of {r} but "
                          "it has never been credited to my account.",
                  "cues": ["I have the return receipt from the store.",
                           "The merchant says the refund was sent from their side.",
                           "It has been more than two weeks since they confirmed the refund."],
                  "require": ["confirmed a refund"], "forbid": []},
    "DSP-RC-02": {"issue": "refund_not_credited", "stems": _GOODS_STEMS,
                  "resp": {"email_decline": 0.3, "no_reply": 0.4, "none": 0.3},
                  "text": "I returned my purchase to {m} (charged {a} on {d}) within their return policy, but they "
                          "have not issued any refund.",
                  "cues": ["I kept the proof of return.",
                           "The tracking shows they received the parcel back."],
                  "require": ["not issued any refund"],
                  "forbid": ["confirmed a refund", "refund was sent", "refund of", "refunded"]},
    "DSP-AC-01": {"issue": "wrong_amount",
                  "stems": ["Auto Repair", "Bistro", "Electronics", "Furniture", "Hardware", "Travel Co"],
                  "resp": _RESP_DEFAULT,
                  "text": "At {m} on {d} I agreed to pay {x}, but I was charged {a}.",
                  "cues": ["My receipt shows the lower amount.", "Nobody told me about any extra charge."],
                  "require": ["agreed to pay"], "forbid": []},
    "DSP-GS-06": {"issue": "cancelled_recurring", "stems": ["Fitness Club", "Streaming"], "resp": _RESP_DEFAULT,
                  "text": "I cancelled my membership with {m} on {c}, but they still took {a} on {d}.",
                  "cues": ["I have the cancellation confirmation email.",
                           "I have not used the service since I cancelled.",
                           "They gave me a cancellation confirmation number."],
                  "require": ["cancelled my membership"], "forbid": []},
    "DSP-AC-02": {"issue": "atm_cash_not_dispensed", "stems": [], "resp": {"none": 1.0},
                  "text": "On {d} I tried to take out cash at {m}. My account was debited {a} but no cash came out.",
                  "cues": ["The machine showed an error and returned my card.",
                           "I kept the receipt the machine printed.",
                           "Nobody else was at the machine at the time."],
                  "require": ["no cash came out"], "forbid": []},
    "DSP-AP-02": {"issue": "paid_by_other_means",
                  "stems": ["Auto Repair", "Bistro", "Electronics", "Furniture", "Hardware", "Travel Co"],
                  "resp": _RESP_DEFAULT,
                  "text": "I paid {m} for this purchase by bank transfer, yet my card was also charged {a} on {d}.",
                  "cues": ["I have the bank transfer confirmation.",
                           "The merchant's invoice shows it as paid in full.",
                           "I only gave my card details to hold the booking."],
                  "require": ["by bank transfer"], "forbid": []},
    "DSP-ST-02": {"issue": "other", "stems": _MERCHANT_STEMS, "resp": {"no_reply": 0.3, "none": 0.7},
                  "text": "A charge of {a} on {d} appears on my statement as {m} with no location or other detail, "
                          "so I cannot work out which purchase it is. I am not saying it is fraud; I need it "
                          "identified.",
                  "cues": ["Other charges on the same statement show a town and a phone number, but this one does "
                           "not."],
                  "require": ["no location or other detail"], "forbid": []},
    "DSP-ST-03": {"issue": "other", "stems": _MERCHANT_STEMS, "resp": {"no_reply": 0.3, "none": 0.7},
                  "text": "Please send me the receipt or sales slip for the {a} charge from {m} on {d}, so I can "
                          "check whether it is right.",
                  "cues": ["I would like a copy of the sales record for this charge."],
                  "require": ["sales slip"], "forbid": []},
}
_CODE_ISSUE = {code: spec["issue"] for code, spec in _CODE_SPEC.items()}
# Days that must pass between the purchase and the first contact for the story to
# hold ("the delivery date has long passed", "used it for a few weeks", "more than
# two weeks since they confirmed the refund", a return that has reached the seller).
_MIN_GAP = {"DSP-GS-01": 24, "DSP-GS-08": 24, "DSP-RC-01": 21, "DSP-RC-02": 14, "DSP-GS-03": 7,
            "DSP-GS-05": 7, "DSP-GS-06": 4}
_SUBJECT = {"Auto Repair": "repair", "Bistro": "visit", "Fitness Club": "membership", "Streaming": "subscription",
            "Travel Co": "booking"}
# The floor check_item enforces (looser than the generator, so hand-written stand-ins can vary).
_MIN_GAP_CHECK = {"DSP-GS-01": 14, "DSP-GS-08": 14, "DSP-RC-01": 14, "DSP-RC-02": 7}
_CLOSING = {"atm_cash_not_dispensed": "Please put the money back into my account.",
            "duplicate": "Please refund the duplicate charge.",
            "refund_not_credited": "Please make sure the refund reaches my account.",
            "wrong_amount": "Please refund the difference.",
            "other": "Please look into it and let me know."}
_ISSUE_WEIGHTS = {i: (0.06 if i == "other" else 0.08 if i == "atm_cash_not_dispensed" else 0.86 / 8)
                  for i in CLAIMED_ISSUES}
# The few words the narratives spell differently in the US and the UK.
_UK_SPELLING = [("recognize", "recognise"), ("authorize", "authorise"), ("neighbor", "neighbour")]
_LOCALE = {
    "US": {"cur": "USD", "styles": ("iso", "us", "long"), "rec_styles": ("iso", "us"),
           "signoff": "Sincerely,", "close": "Regards,", "banks": _BANKS},
    "UK": {"cur": "GBP", "styles": ("iso", "uk", "short"), "rec_styles": ("iso", "uk", "short"),
           "signoff": "Yours faithfully,", "close": "Kind regards,",
           "banks": ["Example Bank", "Mock National Bank", "Testwood Savings Bank"]},
}


def _locale_text(s: str, locale: str) -> str:
    if locale == "UK":
        for us, uk in _UK_SPELLING:
            s = s.replace(us, uk)
    return s


def _dispute_label(rng: random.Random, issue: str, rail: str) -> dict:
    by_code = {lab["code"]: lab for lab in _labels("dispute_categories")}
    fits = [by_code[c] for c in sorted(_CODE_SPEC) if _CODE_SPEC[c]["issue"] == issue
            and c in by_code and str(by_code[c].get("rail", "both")).lower() in ("both", rail)]
    if not fits:
        raise ValueError(f"no dispute category fits {issue} on {rail}")
    return rng.choice(fits)


def _regulation(lab: dict, rail: str, locale: str = "US") -> tuple[str, str]:
    """Reg E covers debit cards and Reg Z credit cards at a US bank; anything else
    (including a UK issuer) falls to card network rules."""
    reg = str(lab.get("regulation") or "")
    want, part = ("Reg E", "1005") if rail == "debit" else ("Reg Z", "1026")
    if locale != "US" or want not in reg:
        return "Card network rules", ""
    refs = [r.strip() for r in str(lab.get("reg_ref") or "").split(";") if part in r]
    return want, "; ".join(refs)


NOT_APPLICABLE = "NOT_APPLICABLE"


def _statement_deadline(regulation: str, reg_ref: str, statement: str) -> str:
    """The 60-day clock from the statement belongs to the error-resolution procedures only:
    Reg E 1005.11(b)(1) and Reg Z 1026.13(b)(1). A Reg Z claim or defense under 1026.12(c)
    (a quality dispute about goods the cardholder accepted) is not a billing error, so it
    has no statement clock and the deadline is NOT_APPLICABLE."""
    if statement == UNKNOWN or regulation not in ("Reg E", "Reg Z"):
        return UNKNOWN
    if ("1005.11" if regulation == "Reg E" else "1026.13") not in reg_ref:
        return NOT_APPLICABLE
    return (_dt.date.fromisoformat(statement) + _dt.timedelta(days=60)).isoformat()


def _dispute_scenario(rng: random.Random) -> dict:
    issue = common.weighted(rng, _ISSUE_WEIGHTS)
    rail = "debit" if issue == "atm_cash_not_dispensed" else rng.choice(["credit", "debit"])
    lab = _dispute_label(rng, issue, rail)
    spec = _CODE_SPEC[lab["code"]]
    locale = "UK" if rng.random() < 0.12 else "US"
    who = common.person(rng)
    last4 = common.card_last4(rng)
    cur = _LOCALE[locale]["cur"]
    if issue == "atm_cash_not_dispensed":
        bank_name = rng.choice([x for x in common.SURNAMES if x != who["last"]])
        merchant = f"{bank_name} {rng.choice(['Savings Bank', 'Credit Union', 'Trust'])} ATM"
        amt = float(rng.choice([40, 60, 80, 100, 200, 300, 400, 500]))
    else:
        merchant = _merchant(rng, spec["stems"])
        while merchant.split(" ", 1)[0] == who["last"]:
            merchant = _merchant(rng, spec["stems"])
        lo, hi = _STEM_AMOUNTS[merchant.split(" ", 1)[1]]
        amt = common.amount(rng, lo, hi)
    txn = common.date_between(rng, days=250)
    market = "UK" if locale == "UK" else "US"
    post = txn if rng.random() < 0.25 and common.is_business_day(txn, market) else \
        common.business_days_after(txn, rng.randint(1, 2), market)  # banks post on business days
    statement = post + _dt.timedelta(days=rng.randint(1, 28))
    resp_mode = common.weighted(rng, spec["resp"])
    min_gap = _MIN_GAP.get(lab["code"], 4) + (14 if resp_mode == "email_accept" else 0)
    notice = max(post + _dt.timedelta(days=4), txn + _dt.timedelta(days=min_gap + 2)) + \
        _dt.timedelta(days=rng.randint(0, 30))
    refund = None
    if resp_mode in ("email_accept", "narrative_refund"):
        refund = round(amt * rng.uniform(0.3, 0.8), 2) if issue == "not_as_described" and rng.random() < 0.4 \
            else amt
    response = {"email_accept": "accepted", "narrative_refund": "accepted", "email_decline": "declined",
                "no_reply": "no_response"}.get(resp_mode, UNKNOWN)
    agreed = None
    if issue == "wrong_amount":  # agreed price below the charge; a merchant refund is the difference
        extra = common.amount(rng, 5, min(400, amt * 0.4))
        agreed = round(max(1.0, amt - extra), 2)
        if refund is not None:
            refund = round(amt - agreed, 2)
    regulation, reg_ref = _regulation(lab, rail, locale)
    return {"agreed": agreed, "lab": lab, "spec": spec, "issue": issue, "rail": rail, "who": who, "last4": last4, "cur": cur,
            "merchant": merchant, "amt": amt, "txn": txn, "post": post, "statement": statement, "notice": notice,
            "resp_mode": resp_mode, "refund": refund, "response": response, "regulation": regulation,
            "reg_ref": reg_ref, "email": common.email(rng, who), "locale": locale,
            "min_gap": _MIN_GAP.get(lab["code"], 4)}


# Layout words that say what kind of document this is; noise never touches them.
_LAYOUT_WORDS = ["CALL NOTE", "Caller said", "Caller is asking", "From:", "To:", "Subject:", "Date:",
                 "Cardholder narrative", "Transaction record", "Merchant response", "Status:", "Reason:"]


def _customer_email(rng: random.Random, sender: str, to: str, subject: str, body: str, date: str) -> str:
    """An email between a cardholder and a bank or merchant: no internal ops-queue copy."""
    out = common.render_email(rng, sender, to, subject, body, date)
    return out.replace("Cc: ops-queue@example.com\n", "")


def _with_noise(rng: random.Random, text: str, kind: str, protect: list[str], must: list[str],
                rate: float = 0.015) -> str:
    """Noise that keeps every exact-copy gold string verbatim. Word-level typos
    can still touch a value glued to a newline, so retry with the same rng
    (still deterministic) and fall back to the clean text."""
    must = [x for x in must if x and x != UNKNOWN and x in text]
    for _ in range(8):
        out = (common.ocr_noise(rng, text, rate=rate, protect=protect) if kind == "ocr"
               else common.typo_noise(rng, text, protect=protect))
        if all(x in out for x in must):
            return out
    return text


def _dispute(rng: random.Random, difficulty: str) -> dict:
    s = _dispute_scenario(rng)
    who, cur, m, spec, locale = s["who"], s["cur"], s["merchant"], s["spec"], s["locale"]
    loc = _LOCALE[locale]
    gold = {
        "cardholder_name": who["full"], "card_last4": s["last4"], "transaction_date": s["txn"].isoformat(),
        "posting_date": s["post"].isoformat(), "amount": common.money_str(s["amt"]), "currency": cur,
        "merchant_name": m, "notice_date": s["notice"].isoformat(), "card_rail": s["rail"],
        "claimed_issue": s["issue"], "merchant_response": s["response"],
        "refund_amount": common.money_str(s["refund"]) if s["refund"] is not None else UNKNOWN,
    }
    variant = ""
    if difficulty == "ambiguous":
        variant = rng.choice(["amount", "date", "notice"])
    elif difficulty == "missing":
        variant = rng.choice(["posting", "last4", "notice"])
    adversarial = difficulty == "adversarial"

    # ---- narrative
    style = rng.choice(["email", "letter", "call_note"])
    if variant == "notice" and difficulty == "missing":
        style = "letter"  # an undated letter; a call log always carries a timestamp
    call = style == "call_note"
    ds = rng.choice(loc["styles"])
    nar_amt = s["amt"]
    nar_txn = s["txn"]
    if variant == "amount":
        nar_amt = round(s["amt"] + rng.choice([-1, 1]) * rng.choice([1.0, 10.0, 0.9, 100.0]), 2)
        if nar_amt <= 0:
            nar_amt = round(s["amt"] + 10.0, 2)
    if variant == "date":
        nar_txn = s["txn"] + _dt.timedelta(days=rng.choice([-2, -1, 1, 2]))
    issue_line = spec["text"].format(
        m=m, a=_money(rng, nar_amt, cur), d=common.fmt_date(nar_txn, ds),
        r=_money(rng, s["refund"], cur) if s["refund"] is not None else "",
        x=_money(rng, s["agreed"], cur) if s["agreed"] is not None else "",
        c=common.fmt_date(s["txn"] - _dt.timedelta(days=rng.randint(5, 40)), ds))
    stem = m.split(" ", 1)[1] if " " in m else m
    cues = [c for c in spec["cues"] if "booking" not in c or stem in _BOOKING_STEMS]
    cue_lines = rng.sample(cues, k=min(len(cues), rng.randint(1, 2)))
    card = f"{s['rail']} card ending in {s['last4']}" if variant != "last4" else f"{s['rail']} card"
    said = [issue_line, *cue_lines]
    gap = (s["notice"] - s["post"]).days  # >= 4, so every date below falls after posting and before notice
    if s["resp_mode"] == "no_reply":
        asked = s["notice"] - _dt.timedelta(days=rng.randint(2, min(15, gap - 1)))
        said.append(f"I contacted {m} on {common.fmt_date(asked, ds)} and they never replied.")
    reply_date = None
    if s["resp_mode"] == "email_accept":
        span = min(25, (s["notice"] - s["post"]).days - 1)
        reply_date = s["notice"] - _dt.timedelta(days=rng.randint(min(15, span), span))
        # the cardholder writes because the promised credit never arrived
        said.append(f"{m} emailed me on {common.fmt_date(reply_date, ds)} to say they had processed a refund, "
                    "but it has still not reached my account.")
    elif s["resp_mode"] == "email_decline":
        reply_date = s["notice"] - _dt.timedelta(days=rng.randint(1, min(10, gap - 1)))
    if variant == "notice" and difficulty == "ambiguous":
        room = (s["notice"] - s["txn"]).days - s["min_gap"]
        first = s["notice"] - _dt.timedelta(days=rng.randint(1, max(1, min(20, gap - 1, room))))
        gold["notice_date"] = first.isoformat()
        said.append(f"I first phoned your card team about this on {common.fmt_date(first, ds)}"
                    + (" but the call dropped." if call else " and was told to put it in writing."))
    if adversarial:
        other = _other_merchant(rng, m, who["last"])
        said.append(f"To be clear, this is not about the {other} charge, which is mine. Your case reference "
                    f"{rng.randint(1000, 9999)}-{rng.randint(1000, 9999)} was quoted on my last call.")
    said.append("Please refund the charge." if s["lab"]["code"] == "DSP-RC-02" else
                _CLOSING.get(s["issue"], "Please refund the charge."))
    said = [_locale_text(x, locale) for x in said]
    old = min(s["statement"] - _dt.timedelta(days=rng.choice([30, 31])), s["txn"] - _dt.timedelta(days=1))
    old_bal = _money(rng, common.amount(rng, 100, 3000), cur)
    debit = s["rail"] == "debit"
    bal_word = "opening balance" if debit else "previous balance"
    old_ref = rng.randint(1000, 9999)
    if difficulty == "missing" and variant == "notice":
        when = ""
    else:
        when = common.fmt_date(s["notice"], ds)
    bank = rng.choice(loc["banks"])
    if call:
        agent = f"{rng.choice(common.FIRST_NAMES)} (desk {rng.randint(10, 99)})"
        lines = [f"Caller is asking about their {card}.", f'Caller said: "{" ".join(said)}"']
        if adversarial:
            lines.append(f"Agent check: the {common.fmt_date(old, ds)} statement message on file shows {bal_word} "
                         f"{old_bal}, reference {old_ref}; not related to this dispute.")
        narrative = common.render_call_note(rng, agent, who["full"], when, lines)
    else:
        body_text = "\n\n".join([f"I am writing about my {card}.", *said])
        if adversarial:
            body_text += (f"\n\n> On {common.fmt_date(old, ds)}, {bank} {'Customer' if debit else 'Card'} Services "
                          f"wrote:\n> Your {'account ' if debit else ''}statement is ready. {bal_word[:1].upper() + bal_word[1:]} "
                          f"{old_bal}.\n> Reference {old_ref}.")
        if style == "email":
            narrative = _customer_email(rng, s["email"], "card.disputes@example.com", f"Disputed charge {m}",
                                            f"Hello,\n\n{body_text}\n\n{loc['close']}\n{who['full']}", when)
        else:
            if locale == "UK":
                addr = common.uk_address(rng)
                sender = [who["full"], addr["line1"], addr["city"], addr["postcode"]]
            else:
                addr = common.us_address(rng)
                sender = [who["full"], addr["line1"], f"{addr['city']}, {addr['state']} {addr['zip']}"]
            narrative = common.render_letter(rng, sender, [bank, "Card Disputes", "PO Box 0001"], when,
                                             "Dear Sir or Madam,", body_text, loc["signoff"], who["full"])
            narrative = narrative.replace("\n\n\n\n", "\n\n")  # undated letter: no empty date block

    # ---- transaction record
    rec_card = common.masked_card(rng, s["last4"]) if variant != "last4" else "on file"
    abbrev = difficulty == "noisy"
    keys = (["TXN DT", "PST DT", "CARD", "CARD TYPE", "MRCH", "AMT", "CCY", "AUTH"] if abbrev else
            ["Transaction date", "Posting date", "Card", "Card type", "Merchant", "Amount", "Currency", "Auth code"])
    rds = ds if ds in loc["rec_styles"] else "us"
    post_txt = common.fmt_date(s["post"], rds) if variant != "posting" else ""
    if variant == "posting":
        gold["posting_date"] = UNKNOWN
    if variant == "last4":
        gold["card_last4"] = UNKNOWN
    if variant == "notice" and difficulty == "missing":
        gold["notice_date"] = UNKNOWN
    row = [common.fmt_date(s["txn"], rds), post_txt, rec_card, s["rail"].title(), m.upper(),
           f"{s['amt']:,.2f}", cur, f"{rng.randint(100000, 999999)}"]
    dup = s["issue"] == "duplicate"
    if adversarial or dup or rng.random() < 0.3:
        rows = [row]
        if dup:  # the same purchase posted twice: same merchant, date and amount, a new auth code
            rows.append([*row[:7], f"{rng.randint(100000, 999999)}"])
        for _ in range(rng.randint(2, 4) if adversarial else 0 if dup else 1):
            od = s["txn"] - _dt.timedelta(days=rng.randint(1, 25))
            om = _other_merchant(rng, m, who["last"])
            olo, ohi = _STEM_AMOUNTS.get(om.split(" ", 1)[-1], (5, 300))
            rows.append([common.fmt_date(od, rds), common.fmt_date(od + _dt.timedelta(days=1), rds), rec_card,
                         s["rail"].title(), om.upper(), f"{common.amount(rng, olo, ohi):,.2f}", cur,
                         f"{rng.randint(100000, 999999)}"])
        rows = sorted(rows, key=lambda r: (r[0], r[4]))
        if variant == "posting":
            keys = [k for k in keys if k not in ("Posting date", "PST DT")]
            rows = [[c for i, c in enumerate(r) if i != 1] for r in rows]
        record = common.render_table(keys, rows)
        if adversarial:
            record = (f"{'Opening balance' if debit else 'Previous statement balance'}: "
                      f"{common.fmt_amount(common.amount(rng, 200, 4000), cur)}\n"
                      f"Statement date: {common.fmt_date(s['statement'], rds)}\n" + record)
    else:
        pairs = list(zip(keys, row))
        if variant == "posting":
            pairs = [p for p in pairs if p[0] not in ("Posting date", "PST DT")]
        record = common.render_kv(pairs)

    parts = [("Cardholder narrative", narrative), ("Transaction record", record)]
    if s["resp_mode"] in ("email_accept", "email_decline"):
        msl = _slug(m)
        service = stem in _SERVICE_STEMS
        if s["resp_mode"] == "email_accept":
            rb = (f"We have reviewed your request and processed a refund of {_money(rng, s['refund'], cur)} to the card "
                  f"ending {s['last4'] if variant != 'last4' else 'on file'}. Please allow 5 to 10 business days.")
        else:
            why = {"duplicate": "one sale and one payment for this purchase",
                   "paid_by_other_means": "no bank transfer received for this purchase, so the card payment stands",
                   "wrong_amount": "that the amount charged matches the final bill",
                   "cancelled_recurring": "that the membership was still active on the billing date"}.get(
                s["issue"], ("the service was provided" if service else "the order was fulfilled") + " in line with our terms")
            rb = f"We have reviewed your request and are unable to offer a refund. Our records show {why}."
        parts.append(("Merchant response", _customer_email(
            rng, f"support@{msl}.example.com", s["email"], f"Re: your {_SUBJECT.get(stem, 'order')} with {m}", rb,
            common.fmt_date(reply_date, ds))))

    renderer = style
    if difficulty == "noisy":
        amt_forms = [f"{s['amt']:,.2f}", *[common.fmt_amount(s["amt"], cur, k) for k in range(3)]]
        protect = [who["full"], s["last4"], m, m.upper(), cur, *amt_forms,
                   *_dates_for(s["txn"]), *_dates_for(s["post"]), *_dates_for(s["notice"]),
                   s["rail"], s["rail"].title(), *spec["require"], *spec["forbid"], *_LAYOUT_WORDS]
        if gold["notice_date"] != UNKNOWN:
            protect += _dates_for(_dt.date.fromisoformat(gold["notice_date"]))
        if s["refund"] is not None:
            protect += [common.fmt_amount(s["refund"], cur, k) for k in range(3)]
        must = [who["full"], s["last4"], m, m.upper(), f"{s['amt']:,.2f}", *spec["require"], *_LAYOUT_WORDS]
        kind = "ocr" if style == "letter" else "typo"
        renderer = "ocr" if style == "letter" else renderer
        # only the cardholder's own text is noisy: bank records and merchant emails are system or agent text
        parts = [(title, _with_noise(rng, body, kind, protect, must, rate=0.015) if title == "Cardholder narrative"
                  else body) for title, body in parts]
    text = _bundle(parts)
    statement = s["statement"].isoformat()
    meta = {
        "workflow": WORKFLOW["dispute"],
        "linked_codes": {"dispute_category": s["lab"]["code"]},
        "regulation": s["regulation"],
        "reg_ref": s["reg_ref"],
        "notice_date": gold["notice_date"] if gold["notice_date"] != UNKNOWN else s["notice"].isoformat(),
        "statement_date": statement,
        "statement_deadline": _statement_deadline(s["regulation"], s["reg_ref"], statement),
        "transaction_date": s["txn"].isoformat(),
        "card_rail": s["rail"],
        "locale": locale,
        "narrative_style": style,
        "variant": variant or difficulty,
    }
    return {"input": text, "target": gold, "renderer": renderer, "meta": meta}


# ================================================================ settlement

_STATUS_CODE = {"matched": ("MTCH", "MACH"), "unmatched": ("MTCH", "NMAT"), "pending": ("SETT", "PEND"),
                "failed": ("SETT", "PENF"), "partially_settled": ("SETT", "PART")}
# Breaks found at matching (the two instructions disagree, or one is missing or
# not recognised) are unmatched; a partial settlement is partially_settled;
# every other break is a settlement-side hold, so pending or failed.
_UNMATCHED_CODES = ("SBR-CPM-01", "SBR-CPM-04", "SBR-SSI-04")
_PARTIAL_CODES = ("SBR-SEC-05",)
# Golden-source (expected) values differ from the message only when the break is about them.
_EXPECTED_CPTY_CODES = ("SBR-SSI-01", "SBR-SSI-02", "SBR-STA-02")
_EXPECTED_PSET_CODES = ("SBR-SSI-03",)
_EXPECTED_QTY_CODES = ("SBR-TDM-01",)
_MARKET = {"USD": "US", "GBP": "UK"}  # anything else must be open in both
# A rejected instruction is repaired and re-sent, so the trade is pending again.
_RESENT_CODES = ("SBR-OPS-04",)
# Reasons that only make sense when there is a cash leg (never on a free-of-payment status).
_CASH_CODES = ("SBR-CSH-01", "SBR-CSH-02", "SBR-CSH-03", "SBR-CSH-04", "SBR-CPM-03", "SBR-SSI-05",
               "SBR-TDM-02", "SBR-TDM-03", "SBR-TDM-04", "SBR-TDM-05", "SBR-TDM-08")
# Who moves the securities: we deliver (the counterparty is the receiving agent, REAG)
# or we receive (the counterparty is the delivering agent, DEAG). Others can be either.
_WE_DELIVER = ("SBR-SEC-01", "SBR-SEC-02", "SBR-SEC-03", "SBR-SEC-04", "SBR-SEC-06", "SBR-CPM-03",
               "SBR-CAH-01", "SBR-CAH-05")
_WE_RECEIVE = ("SBR-CPM-02", "SBR-CSH-01", "SBR-CSH-02", "SBR-CSH-03", "SBR-CSH-04")
# The settlement date in these messages is always a valid business day at the market's
# cycle, so a "market closed" break would contradict the message itself.
_SKIP_CODES = ("SBR-CPM-05",)
# Cue phrases that state facts the message would contradict (a different cycle, price,
# quantity or currency from the one shown).
_SKIP_CUES = ("they have T+1, we booked T+2", "we have 101.25, they have 101.52",
              "we have 10,000 shares, they have 1,000", "they instructed in USD, we have EUR",
              "we hold no settlement instructions for them in JPY", "FX for the yen leg has not settled yet")
_CUE_CCY = {"usd": "USD", "euro": "EUR", "eur": "EUR", "gbp": "GBP", "sterling": "GBP", "yen": "JPY", "jpy": "JPY"}
_BOND_WORDS = ("bond", "nominal", "accrued", "day count", "interest")
_EQUITY_WORDS = ("share", "stock", "units")
_RESENT_TAIL = ["; corrected instruction re-sent", "; repaired and re-released to the depository",
                "; amended instruction resubmitted today"]
_CLOSE = {"CPM": "We are chasing the counterparty and will update you.",
          "CAH": "We will confirm once the hold is lifted.",
          "SEC-05": "The balance remains open; we will confirm when it settles.",
          "CPM-06": "No action needed from you; we will confirm once the depository has caught up.",
          "CAH-02": "We will update you once the suspension is resolved.",
          "CAH-04": "Please re-instruct on the new line."}


def _cue_fits(cue: str, cur: str) -> bool:
    low = cue.lower()
    if cue in _SKIP_CUES or re.search(r"\b(we|our|us)\b", low):  # the custodian is writing, not the client
        return False
    named = {c for w, c in _CUE_CCY.items() if re.search(rf"\b{w}\b", low)}
    return not named or named == {cur}


def _side_for(rng: random.Random, code: str) -> str:
    if code in _WE_DELIVER:
        return "REAG"
    if code in _WE_RECEIVE:
        return "DEAG"
    return rng.choice(["DEAG", "REAG"])
_CYCLE = {"US": 1, "UK": 2, "BOTH": 2}  # 2026 settlement cycles: US T+1, UK and EU T+2


def _fixed_status(lab: dict) -> str | None:
    """The status a break reason always implies, or None when it can be pending or failed."""
    code = str(lab.get("code", ""))
    if code in _PARTIAL_CODES:
        return "partially_settled"
    if code in _RESENT_CODES:
        return "pending"
    if code.startswith("SBR-TDM-") or code in _UNMATCHED_CODES:
        return "unmatched"
    return None


def _status_for(rng: random.Random, lab: dict) -> str:
    return _fixed_status(lab) or rng.choice(["pending", "failed"])


def _settlement(rng: random.Random, difficulty: str) -> dict:
    variant = ""
    if difficulty == "ambiguous":
        variant = rng.choice(["two_status", "eset"])
    elif difficulty == "missing":
        variant = rng.choice(["no_rela", "fop", "no_trade", "no_reason"])
    labs = [x for x in _labels("settlement_break_reasons") if x["code"] not in _SKIP_CODES]
    if variant == "fop":  # no cash leg, so no cash break
        labs = [x for x in labs if x["code"] not in _CASH_CODES]
    if variant == "two_status":  # matched at matching level, so the break must be a settlement-side reason
        labs = [x for x in labs if _fixed_status(x) is None] or labs
    elif variant == "eset":  # an effective settlement date only exists once something has settled
        labs = [x for x in labs if _fixed_status(x) == "partially_settled"] or labs
    lab = rng.choice(labs)
    status = _status_for(rng, lab)
    if variant == "eset":
        status = "partially_settled"
    t = _text(lab)
    name = str(lab.get("name", "")).lower()
    our_bic = common.synthetic_bic(rng)
    cpty = common.synthetic_bic(rng)
    pset = common.synthetic_bic(rng)
    isin = common.synthetic_isin(rng)
    cur = common.weighted(rng, {"USD": 0.5, "EUR": 0.3, "GBP": 0.2})
    cues = [c for c in (lab.get("cues") or []) if _cue_fits(str(c), cur)]
    reason = (rng.choice(cues) if cues else lab.get("name", "Instruction not matched")).strip().rstrip(".")
    reason = reason[:1].upper() + reason[1:]
    if lab["code"] in _RESENT_CODES:
        reason += rng.choice(_RESENT_TAIL)
    why = (reason + " " + str(lab.get("name", ""))).lower()
    if any(k in why for k in _BOND_WORDS):
        bond = True
    elif any(k in why for k in _EQUITY_WORDS):
        bond = False
    else:
        bond = rng.random() < 0.25
    if bond:  # face amount, price per 100 of face
        qty = rng.randint(1, 500) * rng.choice([1000, 10000])
        price = common.amount(rng, 90, 110) / 100
    else:
        qty = rng.randint(1, 400) * rng.choice([10, 100, 250])
        price = common.amount(rng, 2, 180)
    sett_amt = round(qty * price, 2)
    market = _MARKET.get(cur, "BOTH")
    trade = common.business_date_between(rng, days=280, market=market)
    sett = common.business_days_after(trade, _CYCLE[market], market)
    seme = f"{rng.choice(['CST', 'SR', 'OPS'])}{rng.randint(10 ** 7, 10 ** 8 - 1)}"
    rela = f"{rng.choice(['CLI', 'INS', 'ORD'])}-{rng.randint(100000, 999999)}"
    # The expected (golden-source) values differ from the message only when the break itself is about them.
    exp_pset, exp_cpty, exp_qty = pset, cpty, qty
    if lab["code"] in _EXPECTED_PSET_CODES:
        exp_pset = common.synthetic_bic(rng)
    if lab["code"] in _EXPECTED_CPTY_CODES:
        exp_cpty = common.synthetic_bic(rng)
    if lab["code"] in _EXPECTED_QTY_CODES:
        exp_qty = qty + rng.choice([-1, 1]) * rng.choice([10, 100, 500])
        exp_qty = exp_qty if exp_qty > 0 else qty * 2

    mtype = common.weighted(rng, {"MT548": 0.4, "sese.024": 0.3, "email": 0.3})
    gold = {
        "message_type": mtype, "sender_reference": seme, "related_reference": rela, "isin": isin,
        "quantity": str(qty), "settlement_date": sett.isoformat(), "trade_date": trade.isoformat(),
        "counterparty_bic": cpty, "place_of_settlement": pset, "status": status, "reason_text": reason,
        "settlement_amount": common.money_str(sett_amt), "currency": cur,
    }
    if variant == "two_status" and status in ("matched", "unmatched"):
        status = rng.choice(["pending", "failed"])
        gold["status"] = status
    adversarial = difficulty == "adversarial"
    if variant == "no_rela":
        gold["related_reference"] = UNKNOWN
    if variant == "fop":
        gold["settlement_amount"] = UNKNOWN
        gold["currency"] = UNKNOWN
    if variant == "no_trade":
        gold["trade_date"] = UNKNOWN
    if variant == "no_reason":
        gold["reason_text"] = UNKNOWN
    eset = common.business_days_after(sett, rng.randint(1, 3), market)
    prev_ref = f"{rng.choice(['CST', 'SR', 'OPS'])}{rng.randint(10 ** 7, 10 ** 8 - 1)}"
    amt_swift = f"{sett_amt:.2f}".replace(".", ",")
    side = _side_for(rng, lab["code"])
    deliver = side == "REAG"

    if mtype == "MT548":
        lines = [f"Message: MT548 (synthetic training sample)",
                 f"{{1:F01{our_bic[:8]}XXXX0000000000}}{{2:O548{common.synthetic_bic(rng)[:8]}XXXXN}}{{4:",
                 ":16R:GENL", f":20C::SEME//{seme}", ":23G:INST"]
        if variant != "no_rela" or adversarial:
            lines += [":16R:LINK", f":20C::RELA//{rela}" if variant != "no_rela" else f":20C::PREV//{prev_ref}",
                      ":16S:LINK"]
        if adversarial and variant != "no_rela":
            lines += [":16R:LINK", f":20C::PREV//{prev_ref}", ":16S:LINK"]
        if variant == "two_status":
            lines += [":16R:STAT", ":25D::MTCH//MACH", ":16S:STAT"]
        q, c = _STATUS_CODE[status]
        lines += [":16R:STAT", f":25D::{q}//{c}"]
        if variant != "no_reason" and status != "matched":
            lines += [":16R:REAS", f":24B::{c}//NARR", f":70D::REAS//{reason}", ":16S:REAS"]
        lines += [":16S:STAT", ":16S:GENL", ":16R:SETTRAN", f":35B:ISIN {isin}", f":36B::SETT//{'FAMT' if bond else 'UNIT'}/{qty},"]
        if variant != "fop":
            lines.append(f":19A::SETT//{cur}{amt_swift}")
        lines += [":22F::SETR//TRAD", f":22H::REDE//{'DELI' if deliver else 'RECE'}",
                  f":22H::PAYM//{'FREE' if variant == 'fop' else 'APMT'}"]
        lines.append(f":98A::SETT//{sett.strftime('%Y%m%d')}")
        if variant == "eset":
            lines.append(f":98A::ESET//{eset.strftime('%Y%m%d')}")
        if variant != "no_trade":
            lines.append(f":98A::TRAD//{trade.strftime('%Y%m%d')}")
        lines += [":16R:SETPRTY", f":95P::{side}//{cpty}", ":16S:SETPRTY",
                  ":16R:SETPRTY", f":95P::PSET//{pset}", ":16S:SETPRTY", ":16S:SETTRAN", "-}"]
        text = "\n".join(lines)
        renderer = "swift"
    elif mtype == "sese.024":
        q, c = _STATUS_CODE[status]
        tag = "MtchgSts" if q == "MTCH" else "SttlmSts"
        x = ['<Document xmlns="urn:example:synthetic:sese.024">', " <SctiesSttlmTxStsAdvc>",
             f"  <TxId><AcctOwnrTxId>{rela if variant != 'no_rela' else ''}</AcctOwnrTxId>"
             f"<AcctSvcrTxId>{seme}</AcctSvcrTxId></TxId>"]
        if adversarial:
            x.append(f"  <PrvsTxId>{prev_ref}</PrvsTxId>")
        if variant == "two_status":
            x.append("  <MtchgSts><Sts>MACH</Sts></MtchgSts>")
        rsn = (f"<Rsn><AddtlRsnInf>{reason}</AddtlRsnInf></Rsn>"
               if variant != "no_reason" and status != "matched" else "")
        x.append(f"  <{tag}><Sts>{c}</Sts>{rsn}</{tag}>")
        x += ["  <TxDtls>", f"   <SctiesMvmntTp>{'DELI' if deliver else 'RECE'}</SctiesMvmntTp>"
              f"<Pmt>{'FREE' if variant == 'fop' else 'APMT'}</Pmt>",
              f"   <FinInstrmId><ISIN>{isin}</ISIN></FinInstrmId>",
              (f"   <SttlmQty><Qty><FaceAmt>{qty}</FaceAmt></Qty></SttlmQty>" if bond else
               f"   <SttlmQty><Qty><Unit>{qty}</Unit></Qty></SttlmQty>")]
        if variant != "fop":
            x.append(f'   <SttlmAmt><Amt Ccy="{cur}">{sett_amt:.2f}</Amt></SttlmAmt>')
        if variant != "no_trade":
            x.append(f"   <TradDt>{trade.isoformat()}</TradDt>")
        x.append(f"   <SttlmDt>{sett.isoformat()}</SttlmDt>")
        if variant == "eset":
            x.append(f"   <FctvSttlmDt>{eset.isoformat()}</FctvSttlmDt>")
        x += ["   <SttlmPties>", f"    <Dpstry><AnyBIC>{pset}</AnyBIC></Dpstry>",
              f"    <CtrPty Role=\"{side}\"><AnyBIC>{cpty}</AnyBIC></CtrPty>", "   </SttlmPties>",
              "  </TxDtls>", " </SctiesSttlmTxStsAdvc>", "</Document>"]
        text = "\n".join(x)
        renderer = "xml"
    else:
        ds = rng.choice({"US": ("iso", "us", "long"), "UK": ("iso", "uk", "short")}.get(market, ("iso", "short")))
        pretty = {"matched": "matched", "unmatched": "unmatched at the depository", "pending": "pending settlement",
                  "failed": "failed to settle", "partially_settled": "partially settled"}[status]
        body = ["Hello team,", "",
                f"Please see the settlement break below (our ref {seme}"
                + (f", your ref {rela})." if variant != "no_rela" else ")."),
                "",
                f"ISIN: {isin}", (f"Nominal (face amount): {qty:,}" if bond else f"Quantity: {qty:,} units"),
                f"Trade date: {common.fmt_date(trade, ds)}" if variant != "no_trade" else "Trade date: n/a",
                f"Settlement date: {common.fmt_date(sett, ds)}"]
        if variant == "eset":
            body.append(f"Effective settlement date (ESET): {common.fmt_date(eset, ds)}")
        if variant != "fop":
            body.append(f"Settlement amount: {cur} {sett_amt:,.2f}")
        else:
            body.append("Settlement amount: free of payment")
        body.append("Settlement type: " + ("delivery" if deliver else "receipt")
                    + (" free of payment" if variant == "fop" else " against payment"))
        body += [f"Counterparty ({side}): {cpty}", f"Place of settlement (PSET): {pset}", ""]
        if variant == "two_status":
            body.append(f"Matching status: matched. Settlement status: {pretty}.")
        else:
            body.append(f"Status: {pretty}.")
        if variant != "no_reason" and status != "matched":
            body.append(f"Reason: {reason}")
        close = _CLOSE.get(lab["code"][4:], _CLOSE.get(lab["code"][4:7], "Please check your instruction and amend or confirm."))
        if status == "matched":
            close = "For information only; no action needed."
        body += ["", close, "", "Settlements Operations",
                 f"Custodian Ops Desk, BIC {our_bic}"]
        if adversarial:
            body += ["", f"> Earlier advice (superseded), ref {prev_ref}:",
                     f"> {'Nominal' if bond else 'Quantity'} {exp_qty + 1000:,}{'' if bond else ' units'}, status pending, counterparty {common.synthetic_bic(rng)}"]
        text = common.render_email(rng, "settlement.ops@custodian.example.com", "middle.office@example.org",
                                   f"Settlement break {isin} our ref {seme}", "\n".join(body),
                                   common.fmt_date(eset if variant == "eset" else sett, ds))
        renderer = "email"
    if difficulty == "noisy":
        protect = [seme, rela, isin, str(qty), f"{qty:,}", cpty, pset, reason, amt_swift, f"{sett_amt:.2f}",
                   f"{sett_amt:,.2f}", cur, sett.strftime("%Y%m%d"), trade.strftime("%Y%m%d"),
                   *_dates_for(sett), *_dates_for(trade), "MACH", "NMAT", "PEND", "PENF", "PART", "SEME", "RELA",
                   "PSET", "SETT", "TRAD", side, "MTCH", "matched", "unmatched", "pending", "failed",
                   "partially settled", "MT548", "sese.024"]
        protect += _LAYOUT_WORDS
        must = [seme, rela, isin, cpty, pset, reason, str(qty), *_LAYOUT_WORDS]
        if mtype == "email":
            text = _with_noise(rng, text, "typo", protect, must)
        elif mtype == "MT548":  # pasted from the SWIFT viewer into a ticket: trailing spaces, stray blank lines
            text = "\n".join(ln + (" " * rng.randint(1, 3) if rng.random() < 0.4 else "")
                             + ("\n" if rng.random() < 0.12 else "") for ln in text.split("\n"))
        else:  # typed XML is never scanned: odd layout only (indentation lost, stray blank lines)
            text = "\n".join(ln.strip() if rng.random() < 0.5 else ln + ("\n" if rng.random() < 0.15 else "")
                             for ln in text.split("\n"))
    meta = {
        "workflow": WORKFLOW["settlement"],
        "linked_codes": {"break_reason": lab["code"]},
        "expected_pset": exp_pset, "expected_counterparty_bic": exp_cpty, "expected_quantity": str(exp_qty),
        "market": market,
        "variant": variant or difficulty,
    }
    return {"input": text, "target": gold, "renderer": renderer, "meta": meta}


# ================================================================ descriptor

_AGGREGATORS = ["SP", "TST", "PAYFAC", "XPY", "MPAY"]  # invented facilitator prefixes
_EATING_PLACES = ("5811", "5812", "5813", "5814")


def _aggregators_for(code: str) -> list[str]:
    """TST reads as a restaurant point-of-sale facilitator, so it only serves eating places."""
    return list(_AGGREGATORS) if code in _EATING_PLACES else [a for a in _AGGREGATORS if a != "TST"]
_STATES_FULL = sorted({st for _, st in common.TOWNS_US})


# Plausible card purchase range by MCC band (upper code bound, low, high), so a
# descriptor never shows a cable bill in the thousands or a car dealer at 3.00.
_MCC_RANGES = [(999, 5, 600), (1799, 100, 5000), (2999, 50, 3000), (4111, 2, 150), (4131, 2, 150),
               (4511, 80, 2500), (4799, 5, 900), (4899, 10, 300), (4999, 30, 500), (5199, 20, 2500),
               (5299, 5, 1500), (5399, 5, 500), (5499, 2, 300), (5510, 10, 1500), (5521, 200, 5000),
               (5540, 10, 1500), (5542, 10, 150), (5599, 10, 1500), (5699, 10, 500), (5799, 15, 2500),
               (5814, 3, 250), (5818, 1, 80), (5943, 3, 900), (5944, 30, 3000), (5999, 3, 900),
               (6010, 10, 1000), (6011, 20, 500), (6999, 10, 1000), (7010, 5, 600), (7011, 80, 1500),
               (7299, 5, 600), (7999, 5, 800), (8099, 20, 1500), (8999, 20, 1500), (9999, 5, 1000)]


def _mcc_range(code: str) -> tuple[float, float]:
    try:
        n = int(code)
    except ValueError:
        return (1.0, 5000.0)
    for top, lo, hi in _MCC_RANGES:
        if n <= top:
            return (float(lo), float(hi))
    return (1.0, 5000.0)


def _in(code: str, spans: tuple) -> bool:
    try:
        n = int(code)
    except ValueError:
        return False
    return any(lo <= n <= hi for lo, hi in spans)


# Merchants with no premises a cardholder visits (remote, mail, phone or billing only).
_REMOTE_ONLY = ((2741, 2791), (4011, 4011), (4214, 4214), (4411, 4411), (4511, 4511), (4723, 4723),
                (4784, 4784), (4814, 4816), (4821, 4821), (4899, 4900), (5960, 5969), (6012, 6012),
                (6211, 6211), (6300, 6399), (7273, 7273), (7311, 7311), (7321, 7321), (7361, 7361),
                (7372, 7375), (7392, 7393), (7399, 7399), (7829, 7829), (8241, 8241), (8398, 8398),
                (8641, 8651), (8675, 8675), (8699, 8699), (9211, 9223), (9311, 9311), (9405, 9405),
                (9950, 9950))
# Chains that number their stores: retail, food and fuel outlets (not dealers, trades or services).
_STORE_CHAINS = ((5200, 5261), (5300, 5499), (5531, 5542), (5611, 5699), (5712, 5735), (5812, 5814),
                 (5912, 5912), (5921, 5921), (5940, 5947), (5977, 5977), (5992, 5995), (5999, 5999),
                 (7230, 7230), (7542, 7542), (7832, 7832), (7841, 7841))
# Merchants that bill on a schedule (subscriptions, memberships, utilities, regular services).
_RECURRING_OK = ((780, 780), (4225, 4225), (4814, 4816), (4899, 4900), (5734, 5735), (5960, 5969),
                 (5994, 5994), (6300, 6399), (6513, 6513), (7273, 7273), (7297, 7298), (7342, 7342),
                 (7349, 7349), (7372, 7375), (7523, 7523), (7911, 7911), (7941, 7941), (7991, 7999),
                 (8211, 8299), (8351, 8351), (8398, 8398), (8641, 8699))
# Places that only take cards in person (no web shop, no subscription).
_IN_PERSON_ONLY = ((5541, 5542), (5813, 5813), (5933, 5935), (6010, 6011), (7211, 7216), (7230, 7230),
                   (7251, 7251), (7297, 7297), (7542, 7542), (7932, 7933), (7994, 7994))


def _channel_fits(code: str, channel: str) -> bool:
    if channel == "in_store":
        return not _in(code, _REMOTE_ONLY)
    if channel == "recurring":
        return _in(code, _RECURRING_OK)
    if channel == "online":
        return not _in(code, _IN_PERSON_ONLY)
    return True


def _mcc_pool() -> list[dict]:
    return [lab for lab in _labels("irs_mcc") if lab.get("name_stems")]


# Stems that read as British (spelling or concept) are kept out of US descriptors, and the reverse.
_UK_WORDS = {"ltd", "limited", "plc", "centre", "theatre", "jewellers", "jewellery", "colour", "tyre", "catalogue", "harbour", "counselling",
             "orthopaedic", "chemist", "joinery", "newsagent", "takeaway", "cashpoint", "laundrette", "solicitors",
             "lettings", "surgery", "removals", "hire", "council", "holiday", "holidays", "caravan", "pub",
             "snooker", "chiropody", "coaches", "spares", "haulier", "opticians", "off-licence", "valet",
             "bookshop", "fines", "penalty", "breakers", "beaters", "society"}
_UK_PHRASES = ("pound shop", "heel bar", "corner shop", "betting shop", "county court", "car park", "coach lines",
               "motor traders", "fun fair", "doorstep traders", "building society")
_US_WORDS = {"federal", "bail", "dime", "candy", "drug", "rv", "camper", "trailer", "lumber", "creamery"}


def _stem_fits(stem: str, uk: bool) -> bool:
    low = stem.lower()
    words = set(low.replace("&", " ").split())
    if uk:
        return not (words & _US_WORDS)
    return not (words & _UK_WORDS) and not any(p in low for p in _UK_PHRASES)


def _head_office(rng: random.Random, city: str, uk: bool) -> str:
    if uk:
        return rng.choice([t for t in common.TOWNS_UK if t != city])
    hcity, hst = rng.choice([t for t in common.TOWNS_US if t[0] != city])
    return f"{hcity} {hst}"


def _descriptor(rng: random.Random, difficulty: str) -> dict:
    pool = _mcc_pool()
    atm_labs = [lab for lab in pool if str(lab.get("code")) == "6011"] or \
               [lab for lab in _labels("irs_mcc") if str(lab.get("code")) == "6011"]
    dtype = common.weighted(rng, {"direct": 0.5, "aggregated": 0.38, "atm": 0.12 if atm_labs else 0.0})
    if dtype == "atm":
        lab = atm_labs[0]
        name = f"{rng.choice(common.SURNAMES)} {rng.choice(['Savings Bank', 'Credit Union', 'Trust'])}"
        channel = "in_store"
        uk = False
    else:
        channel = common.weighted(rng, {"in_store": 0.5, "online": 0.3, "recurring": 0.2})
        uk = channel == "in_store" and rng.random() < 0.1
        labs = [x for x in pool if str(x.get("code")) != "6011" and _channel_fits(str(x["code"]), channel)] or pool
        fitting = [x for x in labs if any(_stem_fits(str(st), uk) for st in x["name_stems"])] or labs
        lab = rng.choice(fitting)
        stems = sorted(str(st) for st in lab["name_stems"])
        stem = str(rng.choice([st for st in stems if _stem_fits(st, uk)] or stems))
        stem = " ".join(w.capitalize() for w in stem.replace("_", " ").split())
        name = f"{rng.choice(common.SURNAMES)} {stem}"
    aggs = _aggregators_for(str(lab["code"]))
    agg = rng.choice(aggs) if dtype == "aggregated" else "none"
    if uk:
        city, state, country = rng.choice(common.TOWNS_UK), UNKNOWN, "GB"
    else:
        city, state = rng.choice(common.TOWNS_US)
        country = "US"
    chain = dtype == "direct" and _in(str(lab["code"]), _STORE_CHAINS)  # payfac sub-merchants have no store numbers
    store = f"{rng.randint(1, 9999):0{rng.choice([3, 4])}d}" if (channel == "in_store" and chain and rng.random() < 0.75) \
        or dtype == "atm" else UNKNOWN
    phone = UNKNOWN
    url = UNKNOWN
    loc = f"{city.upper()} {state}" if not uk else f"{city.upper()} {rng.choice(['GBR', 'GB', 'UK'])}"
    show_loc = True
    up = name.upper()
    if channel == "online":
        if rng.random() < 0.5:
            url = rng.choice([f"{_slug(name)}.example", f"example.com/{_slug(name)}"])
        else:
            raw = common.phone_us(rng)
            phone = raw.replace("(", "").replace(") ", "-")
        if rng.random() < 0.5:
            show_loc = False
    elif channel == "recurring":
        raw = common.phone_us(rng)
        phone = raw.replace("(", "").replace(") ", "-")
        if rng.random() < 0.4:
            url = f"{_slug(name)}.example"
    gold = {"merchant_name": name, "aggregator": agg, "city": city, "state": state, "country": country,
            "phone": phone, "url": url, "store_number": store, "channel": channel, "descriptor_type": dtype}
    variant = ""
    if difficulty == "ambiguous":
        variant = rng.choice(["head_office", "two_prefix"] if dtype == "aggregated" else ["head_office"])
    elif difficulty == "missing":
        variant = rng.choice(["no_location", "name_only"]) if dtype != "atm" else "no_location"
    adversarial = difficulty == "adversarial"
    if variant in ("no_location", "name_only") or not show_loc:
        show_loc = False
        gold.update(city=UNKNOWN, state=UNKNOWN, country=UNKNOWN)
    if variant == "name_only":
        gold.update(phone=UNKNOWN, url=UNKNOWN, store_number=UNKNOWN, channel=UNKNOWN)
        phone = url = store = UNKNOWN

    if channel == "in_store" and dtype != "atm" and store == UNKNOWN and not show_loc:
        gold["channel"] = UNKNOWN  # no store number and no location left: nothing shows it was in store
    toks: list[str] = []
    if dtype == "atm":
        toks += ["ATM WITHDRAWAL", up]
    else:
        prefix = f"{agg}*" if agg != "none" else ""
        if variant == "two_prefix":
            other = rng.choice([a for a in aggs if a != agg])
            prefix = f"{agg}*{other}*"
        toks.append(f"{prefix}{up}" if rng.random() < 0.5 or not prefix else f"{prefix} {up}")
    if store != UNKNOWN:
        toks.append(f"#{store}" if dtype == "atm" else rng.choice([f"#{store}", f"STORE {store}"]))
    if channel == "recurring" and variant != "name_only":
        toks.append(rng.choice(["RECURRING", "SUBSCR", "MEMBERSHIP"]))
    if url != UNKNOWN:
        toks.append(url.upper() if rng.random() < 0.5 else url)
    if phone != UNKNOWN:
        toks.append(rng.choice([phone, phone.replace("-", "")]))
    if channel == "online" and url == UNKNOWN and variant != "name_only":
        toks.append("ONLINE")
    if adversarial:
        toks.append(rng.choice([f"AUTH {rng.randint(100000, 999999)}", f"REF {rng.randint(10 ** 7, 10 ** 8 - 1)}",
                                f"TRACE {rng.randint(10 ** 9, 10 ** 10 - 1)}"]))
    if show_loc:
        toks.append(loc)
    line = " ".join(toks)
    if difficulty == "noisy":
        sep = rng.choice(["  ", " ", "   "])
        line = line.replace(" ", sep)
        prot = [x.replace(" ", sep) for x in (up, store, phone, phone.replace("-", ""), url, url.upper(),
                                               loc, city.upper(), agg, f"#{store}", f"STORE {store}",
                                               "ATM WITHDRAWAL", "RECURRING", "SUBSCR", "MEMBERSHIP", "ONLINE")]
        line = common.ocr_noise(rng, line, rate=0.02, protect=prot)
        if line.startswith("[page 1 of"):
            line = line.split("\n", 1)[1]
        line = line.replace("\n", " ")

    when = common.date_between(rng, days=280)
    if dtype == "atm":
        amt = float(rng.choice([20, 40, 60, 80, 100, 120, 200, 300]))
    else:
        lo, hi = _mcc_range(str(lab["code"]))
        amt = common.amount(rng, lo, hi)
    renderer = "form"
    sds = "short" if uk else "us"
    if adversarial or (difficulty != "noisy" and rng.random() < 0.4):  # a scanned (noisy) line is never a table
        rows = [[common.fmt_date(when, sds), line, f"{amt:,.2f}"]]
        if adversarial:
            rows.insert(0, [common.fmt_date(when - _dt.timedelta(days=20), sds), "PREVIOUS BALANCE",
                            f"{common.amount(rng, 100, 3000):,.2f}"])
            rows.insert(1, [common.fmt_date(when - _dt.timedelta(days=3), sds), "PAYMENT - THANK YOU",
                            f"-{common.amount(rng, 50, 900):,.2f}"])
            rows.append([common.fmt_date(when + _dt.timedelta(days=2), sds), "INTEREST CHARGE PURCHASES",
                         f"{common.amount(rng, 1, 40):,.2f}"])
        text = common.render_table(["Date", "Description", "Amount"], rows)
        renderer = "table"
    else:
        pairs = [("Raw descriptor", line), ("Amount", f"{amt:,.2f}"), ("Date", common.fmt_date(when, "iso"))]
        if variant == "head_office":
            pairs.append(("Merchant head office", f"{rng.randint(10, 999)} {rng.choice(common.STREETS)}, "
                                                  f"{_head_office(rng, city, uk)}"))
        text = common.render_kv(pairs)
    if variant == "head_office" and renderer == "table":
        text += f"\nMerchant head office: {_head_office(rng, city, uk)}"
    if renderer == "form" and difficulty == "noisy":
        renderer = "ocr"
    meta = {"workflow": WORKFLOW["descriptor"], "linked_codes": {"mcc": str(lab["code"])},
            "amount": common.money_str(amt), "locale": "UK" if uk else "US", "variant": variant or difficulty}
    return {"input": text, "target": gold, "renderer": renderer, "meta": meta}


# ================================================================ checks

_MONTHS = ("January|February|March|April|May|June|July|August|September|October|November|December|"
           "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec")
_DAY_FIRST_RE = re.compile(rf"\b\d{{1,2}} (?:{_MONTHS})\.? \d{{4}}\b")
_MONTH_FIRST_RE = re.compile(rf"\b(?:{_MONTHS})\.? \d{{1,2}}(?:st|nd|rd|th)?,? \d{{4}}\b")
_NUM_DATE_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})/\d{4}\b")
_OCR_FOLD = str.maketrans({"l": "1", "I": "1", "|": "1", "O": "0", "o": "0", "S": "5", "B": "8"})
_STORE_RE = re.compile(r"(?:#|\bSTORE\s+)(\d{1,5})\b(?![-\d])")
_CALL_FORBID = ("writing", "attached", "enclosed", "dear sir", "yours faithfully", "sincerely")


def _date_forms(iso: str) -> list[str]:
    d = _dt.date.fromisoformat(iso)
    return [*_dates_for(d), d.strftime("%Y%m%d"), f"{d.month}/{d.day}/{d.year}", f"{d.day}/{d.month}/{d.year}",
            f"{d.strftime('%b')} {d.day}, {d.year}", f"{d.strftime('%B')} {d.day} {d.year}",
            f"{d.day} {d.strftime('%B')} {d.year}", f"{d.month:02d}/{d.day:02d}", f"{d.month}/{d.day}",
            f"{d.strftime('%B')} {d.day}", f"{d.day} {d.strftime('%B')}", f"{d.strftime('%b')} {d.day}",
            f"{d.day} {d.strftime('%b')}", f"{d.strftime('%B')} {d.day}{'th' if 4 <= d.day <= 20 else ''}"]


def _has_date(text: str, iso: str) -> bool:
    low, fold = text.lower(), text.translate(_OCR_FOLD)
    for f in _date_forms(iso):
        if f.lower() in low or f.translate(_OCR_FOLD) in fold:
            return True
    d = _dt.date.fromisoformat(iso)
    return f"{d.strftime('%B')} {d.day}".lower() in low  # "march 2nd"


def _has_amount(text: str, value: str) -> bool:
    v = float(value)
    fold = text.translate(_OCR_FOLD)
    forms = [f"{v:,.2f}", f"{v:.2f}", f"{v:.2f}".replace(".", ","), f"{v:,.2f}".replace(".", ",")]
    return any(f in text or f in fold for f in forms)


def _locale_problems(text: str, locale: str) -> list[str]:
    out = []
    nums = [(int(a), int(b)) for a, b in _NUM_DATE_RE.findall(text)]
    if locale == "US":
        if "£" in text or "yours faithfully" in text.lower():
            out.append("US document with a UK currency sign or sign-off")
        if _DAY_FIRST_RE.search(text) or any(a > 12 for a, _ in nums):
            out.append("US document with a day-first date")
    elif locale == "UK":
        if "$" in text or "sincerely" in text.lower():
            out.append("UK document with a US currency sign or sign-off")
        if _MONTH_FIRST_RE.search(text) or any(b > 12 for _, b in nums):
            out.append("UK document with a month-first date")
    return out


def _code_ok(tax: str, code: str) -> bool:
    return any(str(lab["code"]) == code for lab in _labels(tax))


def _check_dispute(text: str, t: dict, meta: dict) -> list[str]:
    out = []
    low = text.lower()
    narrative = text.split("=== Transaction record ===")[0]
    for f in ("cardholder_name", "card_last4"):
        if t[f] != UNKNOWN and t[f] not in text:
            out.append(f"{f} {t[f]!r} not verbatim in the input")
    if t["merchant_name"] != UNKNOWN and t["merchant_name"].lower() not in low:
        out.append("merchant_name not in the input")
    for f in ("amount", "refund_amount"):
        if t[f] != UNKNOWN and not _has_amount(text, t[f]):
            out.append(f"{f} {t[f]} not in the input")
    for f in ("transaction_date", "posting_date", "notice_date"):
        if t[f] != UNKNOWN and not _has_date(text, t[f]):
            out.append(f"{f} {t[f]} not in the input")
    if t["currency"] != UNKNOWN and t["currency"] not in text and \
            {"USD": "$", "GBP": "£", "EUR": "€"}.get(t["currency"], "?") not in text:
        out.append("currency not stated")
    # a stated value is never UNKNOWN
    if t["card_last4"] == UNKNOWN and re.search(r"XXXX-XXXX-XXXX-\d{4}|card ending (?:in )?\d{4}", text):
        out.append("card_last4 UNKNOWN but a masked card is shown")
    if t["posting_date"] == UNKNOWN and re.search(r"(?i)\b(posting date|pst dt|post date)\b", text):
        out.append("posting_date UNKNOWN but a posting date column is shown")
    if t["merchant_response"] == UNKNOWN and ("=== Merchant response ===" in text or "never replied" in low):
        out.append("merchant_response UNKNOWN but the merchant's reply is stated")
    if t["refund_amount"] == UNKNOWN and "processed a refund of" in low:
        out.append("refund_amount UNKNOWN but a refund amount is stated")
    # linked category: exists, fits the rail and the claimed issue, and the story supports it
    code = (meta.get("linked_codes") or {}).get("dispute_category", "")
    by_code = {lab["code"]: lab for lab in _labels("dispute_categories")}
    if code not in by_code:
        out.append(f"dispute_category {code!r} not in the taxonomy")
    else:
        rail = str(by_code[code].get("rail", "both")).lower()
        if t["card_rail"] != UNKNOWN and rail not in ("both", t["card_rail"]):
            out.append(f"{code} is {rail}-only but the card is {t['card_rail']}")
        spec = _CODE_SPEC.get(code)
        if spec is None:
            out.append(f"{code} is not a card dispute category this pack renders")
        else:
            if t["claimed_issue"] != spec["issue"]:
                out.append(f"{code} implies {spec['issue']}, gold says {t['claimed_issue']}")
            reg, ref = _regulation(by_code[code], t["card_rail"], meta.get("locale", "US"))
            if meta.get("regulation") != reg:
                out.append(f"regulation {meta.get('regulation')!r} does not fit {code} on {t['card_rail']}")
            if meta.get("reg_ref") != ref:
                out.append(f"reg_ref {meta.get('reg_ref')!r} does not fit {code} on {t['card_rail']}")
            if meta.get("statement_deadline") != _statement_deadline(reg, ref, meta.get("statement_date", UNKNOWN)):
                out.append("statement_deadline does not follow the statement date and the error procedure")
            for bad in spec["forbid"]:
                if bad in low:
                    out.append(f"{code} with contradicting text {bad!r}")
    marks = {"DSP-RC-01": ("refund",), "DSP-GS-01": ("never arrived", "nothing has come", "not received"),
             "DSP-FR-01": ("online", "never shopped", "still in my wallet", "still have my card"),
             "DSP-RC-02": ("returned",), "DSP-GS-08": ("used",),
             "DSP-GS-05": ("broken", "damaged", "cracked", "does not work", "not working"),
             "DSP-GS-03": ("different", "not what", "sold as", "wrong"), "DSP-FR-03": ("in-store", "copied", "skimm"),
             "DSP-AP-01": ("twice", "double", "duplicat"), "DSP-AC-02": ("atm",), "DSP-GS-06": ("cancel",)}
    req = list(_CODE_SPEC.get(code, {}).get("require", [])) + list(marks.get(code, ()))
    if req and not any(k in low for k in req):
        out.append(f"{code} not supported by the narrative")
    record = text.split("=== Transaction record ===")[-1].split("=== Merchant response ===")[0]
    if t["merchant_name"] != UNKNOWN and t["merchant_name"].upper() not in record.upper():
        out.append("merchant not shown verbatim in the transaction record")
    if code in ("DSP-AP-01",) and t["amount"] != UNKNOWN:
        v = float(t["amount"])
        rows = [ln for ln in record.upper().split("\n") if t["merchant_name"].upper() in ln
                and (f"{v:,.2f}" in ln or f"{v:.2f}" in ln)]
        if len(rows) < 2:
            out.append("duplicate charge but the record does not show two matching rows")
        if t["refund_amount"] not in (UNKNOWN, t["amount"]):
            out.append("refund for a duplicate differs from the duplicate amount")
    last = t["cardholder_name"].split()[-1] if t["cardholder_name"] != UNKNOWN else ""
    if last and (last.upper() in record.upper() or last in t["merchant_name"]):
        out.append("a merchant reuses the cardholder's surname")
    if meta.get("locale") == "US" and re.search(r"\b(LTD|PLC)\b", text.upper()):
        out.append("US document with a UK company suffix")
    if "order was fulfilled" in low and any(t["merchant_name"].endswith(x) for x in _SERVICE_STEMS):
        out.append("goods reply template on a services merchant")
    # calendar
    txn = meta.get("transaction_date", t["transaction_date"])
    for f in ("statement_date", "notice_date"):
        v = meta.get(f, UNKNOWN)
        if v != UNKNOWN and txn != UNKNOWN and v < txn:
            out.append(f"{f} {v} before the transaction date {txn}")
    if t["posting_date"] != UNKNOWN and t["posting_date"] < t["transaction_date"]:
        out.append("posting date before the transaction date")
    if t["claimed_issue"] == "wrong_amount" and t["refund_amount"] not in (UNKNOWN,) and \
            t["refund_amount"] == t["amount"]:
        out.append("full refund on an overcharge dispute")
    if "ops-queue@" in low:
        out.append("a cardholder or merchant email copies an internal queue")
    if meta.get("notice_date", UNKNOWN) != UNKNOWN and txn != UNKNOWN:
        days = (_dt.date.fromisoformat(meta["notice_date"]) - _dt.date.fromisoformat(txn)).days
        if days < _MIN_GAP_CHECK.get(code, 0):
            out.append(f"first contact {days} days after the purchase is too soon for {code}")
    # channel wording matches the narrative's format
    style = meta.get("narrative_style", "")
    nlow = narrative.lower()
    if style == "call_note":
        if "call note" not in nlow:
            out.append("call_note narrative is not a call note")
        out += [f"call note says {w!r}" for w in _CALL_FORBID if w in nlow]
    elif style in ("email", "letter"):
        if "caller" in nlow:
            out.append(f"{style} says 'caller'")
        if (style == "email") != ("from:" in nlow.split("\n\n")[0]):
            out.append(f"{style} narrative does not look like an {style}")
    # amounts fit the merchant
    if t["amount"] != UNKNOWN:
        v = float(t["amount"])
        if t["merchant_name"].endswith(" ATM") or t["claimed_issue"] == "atm_cash_not_dispensed":
            if v % 20 or v > 1000:
                out.append(f"ATM amount {v} is not a plausible withdrawal")
        else:
            stem = next((k for k in _STEM_AMOUNTS if t["merchant_name"].endswith(k)), None)
            lo, hi = _STEM_AMOUNTS.get(stem, (1, 5000))
            if not lo <= v <= hi:
                out.append(f"amount {v} outside {lo}-{hi} for {stem or 'this merchant'}")
    out += _locale_problems(text, meta.get("locale") or {"USD": "US", "GBP": "UK"}.get(t["currency"], ""))
    return out


def _check_settlement(text: str, t: dict, meta: dict, renderer: str) -> list[str]:
    out = []
    for f in ("sender_reference", "related_reference", "isin", "counterparty_bic", "place_of_settlement",
              "reason_text"):
        if t[f] != UNKNOWN and t[f] not in text:
            out.append(f"{f} {t[f]!r} not verbatim in the input")
    fold = text.translate(_OCR_FOLD)
    if t["quantity"] != UNKNOWN:
        q = int(t["quantity"])
        if not any(x in text or x in fold for x in (str(q), f"{q:,}")):
            out.append("quantity not in the input")
    if t["settlement_amount"] != UNKNOWN and not _has_amount(text, t["settlement_amount"]):
        out.append("settlement_amount not in the input")
    for f in ("settlement_date", "trade_date"):
        if t[f] != UNKNOWN and not _has_date(text, t[f]):
            out.append(f"{f} not in the input")
    if t["related_reference"] == UNKNOWN and (":20C::RELA//" in text or "your ref" in text.lower()
                                              or re.search(r"<AcctOwnrTxId>[^<]+<", text)):
        out.append("related_reference UNKNOWN but RELA is stated")
    if t["trade_date"] == UNKNOWN and (":98A::TRAD//" in text or "<TradDt>" in text
                                       or re.search(r"Trade date: \d", text)):
        out.append("trade_date UNKNOWN but a trade date is stated")
    if t["reason_text"] == UNKNOWN and (":70D::REAS//" in text or "<AddtlRsnInf>" in text
                                        or re.search(r"(?m)^Reason:", text)):
        out.append("reason_text UNKNOWN but a reason is stated")
    if t["settlement_amount"] == UNKNOWN and (":19A::SETT//" in text or "<SttlmAmt" in text
                                              or re.search(r"Settlement amount: [A-Z]{3}", text)):
        out.append("settlement_amount UNKNOWN but an amount is stated")
    # calendar: business days in the settlement market, settlement on or after trade
    market = meta.get("market") or _MARKET.get(t["currency"], "BOTH")
    for f in ("trade_date", "settlement_date"):
        if t[f] != UNKNOWN and not common.is_business_day(_dt.date.fromisoformat(t[f]), market):
            out.append(f"{f} {t[f]} is not a {market} business day")
    if UNKNOWN not in (t["trade_date"], t["settlement_date"]):
        td, sd = _dt.date.fromisoformat(t["trade_date"]), _dt.date.fromisoformat(t["settlement_date"])
        if sd != common.business_days_after(td, _CYCLE.get(market, 2), market):
            out.append(f"settlement date is not T+{_CYCLE.get(market, 2)} for {market}")
    # amount plausible for the quantity: bonds 80 to 120 per 100 of face, equities 0.5 to 2,000 a unit
    bond = re.search(r"FAMT/|<FaceAmt>|(?i:nominal)", text) is not None
    if re.search(r"(?i)\bbonds?\b|nominal|accrued", t["reason_text"]) and not bond:
        out.append("bond break but the quantity is not a face amount")
    if UNKNOWN not in (t["quantity"], t["settlement_amount"]) and int(t["quantity"]) > 0:
        price = float(t["settlement_amount"]) / int(t["quantity"])
        if bond and not 0.8 <= price <= 1.2 or not bond and not 0.5 <= price <= 2000:
            out.append(f"implied price {price:.4f} is implausible")
    # linked break reason
    code = (meta.get("linked_codes") or {}).get("break_reason", "")
    if code == UNKNOWN:
        if t["status"] != "matched":
            out.append("break_reason UNKNOWN on a break")
    elif not _code_ok("settlement_break_reasons", code):
        out.append(f"break_reason {code!r} not in the taxonomy")
    else:
        fixed = _fixed_status({"code": code})
        if fixed and t["status"] != fixed:
            out.append(f"{code} implies {fixed}, gold status {t['status']}")
        if t["status"] == "partially_settled" and code not in _PARTIAL_CODES:
            out.append(f"partially_settled with {code}")
        if meta.get("expected_pset") != t["place_of_settlement"] and code not in _EXPECTED_PSET_CODES:
            out.append("expected_pset differs but the break is not about the PSET")
        if meta.get("expected_counterparty_bic") != t["counterparty_bic"] and code not in _EXPECTED_CPTY_CODES:
            out.append("expected_counterparty_bic differs but the break is not about the counterparty")
        if meta.get("expected_quantity") != t["quantity"] and code not in _EXPECTED_QTY_CODES:
            out.append("expected_quantity differs but the break is not about the quantity")
    # format and locale
    xml, swift = "<Document" in text, ":16R:" in text
    want = {"MT548": swift, "sese.024": xml, "email": "from:" in text.lower() and "subject:" in text.lower()}
    if t["message_type"] in want and not want[t["message_type"]]:
        out.append(f"message_type {t['message_type']} does not match the layout")
    if renderer:
        if renderer == "xml" and not xml or renderer in ("swift", "ocr") and xml or renderer == "swift" and not swift:
            out.append(f"renderer {renderer} does not match the layout")
    if t["message_type"] == "email":
        out += _locale_problems(text, {"US": "US", "UK": "UK"}.get(market, ""))
    if code in _CASH_CODES and t["settlement_amount"] == UNKNOWN and re.search(r"(?i)free of payment|PAYM//FREE|<Pmt>FREE", text):
        out.append(f"{code} is a cash-leg break on a free-of-payment status")
    if code in _SKIP_CODES:
        out.append(f"{code} contradicts a business-day settlement date")
    side = re.search(r"\b(DEAG|REAG)\b", text)
    if side and (code in _WE_DELIVER and side.group(1) != "REAG" or code in _WE_RECEIVE and side.group(1) != "DEAG"):
        out.append(f"counterparty role {side.group(1)} does not fit the direction of {code}")
    if t["reason_text"] != UNKNOWN and re.search(r"\b(we|our|us)\b", t["reason_text"].lower()):
        out.append("reason written from the client's side in a custodian message")
    if ":98A::ESET//" in text or "<FctvSttlmDt>" in text or "(ESET)" in text:
        if t["status"] != "partially_settled":
            out.append("effective settlement date on a message that has not settled")
    return out


def _check_descriptor(text: str, t: dict, meta: dict) -> list[str]:
    out = []
    up = text.upper()
    name = t["merchant_name"]
    flat = re.sub(r"\s+", " ", up)
    if name != UNKNOWN and name.upper() not in flat:
        out.append("merchant_name not in the input")
    rest = flat.replace(name.upper(), " ") if name != UNKNOWN else flat
    if t["phone"] != UNKNOWN and t["phone"] not in text and t["phone"].replace("-", "") not in text:
        out.append("phone not in the input")
    if t["url"] != UNKNOWN and t["url"].upper() not in up:
        out.append("url not in the input")
    stores = _STORE_RE.findall(rest)
    if t["store_number"] != UNKNOWN and t["store_number"] not in stores:
        out.append("store_number not in the input")
    if t["store_number"] == UNKNOWN and stores:
        out.append("store_number UNKNOWN but a store number is shown")
    if t["phone"] == UNKNOWN and re.search(r"\d{3}-?555-?01\d\d", text):
        out.append("phone UNKNOWN but a phone is shown")
    if t["url"] == UNKNOWN and re.search(r"(?i)\.example\b|\bwww\.", text):
        out.append("url UNKNOWN but a URL is shown")
    if t["aggregator"] not in (UNKNOWN, "none") and f"{t['aggregator']}*" not in flat.replace(" *", "*"):
        out.append("aggregator prefix not in the input")
    if t["city"] != UNKNOWN:
        if t["city"].upper() not in flat:
            out.append("city not in the input")
        elif t["state"] != UNKNOWN and f"{t['city'].upper()} {t['state']}" not in flat:
            out.append("city and state are not shown together")
    # channel must follow the cues that survive in the text
    cue = UNKNOWN
    if t["descriptor_type"] == "atm" or "ATM WITHDRAWAL" in rest:
        cue = "in_store"
    elif re.search(r"\b(RECURRING|SUBSCR|MEMBERSHIP)\b", rest):
        cue = "recurring"
    elif re.search(r"\.EXAMPLE\b|\bWWW\b|\bONLINE\b", rest) or t["url"] != UNKNOWN:
        cue = "online"
    elif stores or t["city"] != UNKNOWN or (t["state"] != UNKNOWN and t["channel"] == "in_store"):
        cue = "in_store"
    if t["channel"] != cue:
        out.append(f"channel {t['channel']} but the text supports {cue}")
    code = str((meta.get("linked_codes") or {}).get("mcc", ""))
    if not _code_ok("irs_mcc", code):
        out.append(f"mcc {code!r} not in the taxonomy")
    else:
        lab = next(x for x in _labels("irs_mcc") if str(x["code"]) == code)
        words = {w for st in lab.get("name_stems") or [] for w in str(st).lower().replace("&", " ").split()
                 if len(w) >= 3}
        if t["descriptor_type"] != "atm" and name != UNKNOWN and words and \
                not any(w in name.lower() for w in words):
            out.append(f"merchant {name!r} does not fit mcc {code}")
        if stores and t["descriptor_type"] != "atm" and not _in(code, _STORE_CHAINS):
            out.append(f"store number on a merchant that does not number stores (mcc {code})")
        if t["channel"] != UNKNOWN and not _channel_fits(code, t["channel"]):
            out.append(f"channel {t['channel']} does not fit mcc {code}")
        amt = meta.get("amount", UNKNOWN)
        if amt == UNKNOWN or not _has_amount(text, amt):
            out.append("meta amount not shown in the input")
        else:
            lo, hi = _mcc_range(code)
            if not lo <= float(amt) <= hi:
                out.append(f"amount {amt} outside {lo}-{hi} for mcc {code}")
    if t["country"] == "GB" and "$" in text:
        out.append("UK descriptor with a dollar sign")
    out += _locale_problems(text, meta.get("locale", ""))
    if meta.get("locale") == "US" and re.search(r"\b(LTD|PLC)\b", up):
        out.append("US descriptor with a UK company suffix")
    return out


def check_item(subtask: str, text: str, target: dict, meta: dict, renderer: str = "") -> list[str]:
    """Plausibility and gold-consistency problems in one built item (empty when fine)."""
    meta = meta or {}
    if subtask == "dispute":
        return _check_dispute(text, target, meta)
    if subtask == "settlement":
        return _check_settlement(text, target, meta, renderer or meta.get("renderer", ""))
    if subtask == "descriptor":
        return _check_descriptor(text, target, meta)
    return [f"unknown subtask {subtask}"]


# ================================================================ interface

def generate_one(rng: random.Random, subtask: str, difficulty: str) -> dict:
    if difficulty not in common.DIFFICULTIES:
        raise ValueError(f"unknown difficulty {difficulty}")
    if subtask == "dispute":
        return _dispute(rng, difficulty)
    if subtask == "settlement":
        return _settlement(rng, difficulty)
    if subtask == "descriptor":
        return _descriptor(rng, difficulty)
    raise ValueError(f"unknown subtask {subtask}")


def realistic() -> list[dict]:
    path = common.REALISTIC_DIR / f"{PACK}.jsonl"
    rows = common.read_jsonl(path)
    for r in rows:
        r.setdefault("meta", {})
    return rows


if __name__ == "__main__":  # pragma: no cover - quick manual look
    r = random.Random(1)
    for st in SUBTASKS:
        print(json.dumps(generate_one(r, st, "clean"), indent=1)[:1500])
