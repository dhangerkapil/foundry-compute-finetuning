"""Pack a-code: code card transactions, disputes and settlement breaks.

Three coding subtasks over the fictional taxonomies in data/taxonomies/:

* ``mcc`` (workflow 3A): a card descriptor with a little context, coded to a
  4-digit merchant category code (``irs_mcc``).
* ``dispute`` (workflow 3A): a cardholder narrative coded to a dispute
  category (``dispute_categories``).
* ``settlement_break`` (workflow 3B): an ops note, custodian email or
  MT548/sese.024-style status excerpt coded to a break reason
  (``settlement_break_reasons``).

All text is built from the taxonomy cues with invented names and references.
Gold labels are drawn uniformly over each taxonomy's sorted codes so every
class appears. Only ``missing`` items have the gold ``UNKNOWN``.
"""

from __future__ import annotations

import datetime as _dt
import math
import random
import re

from .. import UNKNOWN
from .. import common

PACK = "a-code"
KIND = "code"
TRAIN_SIZE = 1000

SUBTASKS = {"mcc": 0.5, "dispute": 0.25, "settlement_break": 0.25}
WORKFLOW = {"mcc": "3A", "dispute": "3A", "settlement_break": "3B"}
TAXONOMY = {"mcc": "irs_mcc", "dispute": "dispute_categories", "settlement_break": "settlement_break_reasons"}
SWEEP = {"mcc": [10, 50, 150, "full"], "dispute": [10, "full"], "settlement_break": [10, "full"]}
LINK_KEY = {"mcc": "mcc", "dispute": "dispute_category", "settlement_break": "settlement_break_reason"}

TASK_TEXT = {
    "mcc": (
        "You read a card transaction descriptor with a little context: a statement line, an "
        "authorization log row, a merchant onboarding note or a support call note. Assign the "
        "4-digit merchant category code (MCC) that fits the merchant's business. Payment "
        "aggregator prefixes before the merchant name (such as PAYFAC*, SP * or TST*) say nothing "
        "about the business, so ignore them. When the text describes more than one line of "
        "business, code the primary one: the activity stated as main or core, or the one with the "
        "largest share of sales. When the trading name and the stated business description "
        "disagree, the description wins: a word in the name such as Hotel or Fuel does not decide "
        "the code, and activities the text explicitly rules out are ignored. Return UNKNOWN when "
        "the text does not give enough information to choose a code."
    ),
    "dispute": (
        "You read a cardholder or customer message about a payment: an email, a letter, a call "
        "note or a chat, sometimes with the transaction line. Assign the dispute category that "
        "matches the customer's main complaint, meaning what they are asking the bank to fix now. "
        "Background events, issues the customer says were already resolved, things they "
        "explicitly say are not the problem (for example \"I am not saying this is fraud\") and "
        "text quoted from older or closed complaints do not decide the code. The transaction line "
        "only identifies the payment; the narrative decides the category. Return UNKNOWN when the "
        "text does not give enough information to choose a code."
    ),
    "settlement_break": (
        "You read an operations note, a custodian or counterparty email, or an MT548 or "
        "sese.024-style settlement status excerpt about a trade that has not settled. Assign the "
        "settlement break reason that is still open, meaning the reason currently stopping "
        "settlement. Reasons described as resolved, fixed or cleared are background, as are "
        "reasons the sender explicitly rules out and text quoted from older messages about other "
        "trades. A status reason narrative in the excerpt counts as stated by the custodian. "
        "Return UNKNOWN when the text does not give enough information to choose a code."
    ),
}

# ------------------------------------------------------------------ taxonomy

_TAX_CACHE: dict[str, list[dict]] = {}


def _labels(subtask: str) -> list[dict]:
    stem = TAXONOMY[subtask]
    if stem not in _TAX_CACHE:
        _TAX_CACHE[stem] = common.load_taxonomy(stem)["labels"]  # sorted by code
    return _TAX_CACHE[stem]


def _pick(rng: random.Random, subtask: str) -> dict:
    return rng.choice(_labels(subtask))


def _other(rng: random.Random, subtask: str, label: dict, sibling: bool = True) -> dict:
    """A different label, preferably one with the same parent."""
    labels = _labels(subtask)
    pool = []
    if sibling and label.get("parent"):
        pool = [lab for lab in labels if lab["code"] != label["code"] and lab.get("parent") == label.get("parent")]
    if not pool:
        pool = [lab for lab in labels if lab["code"] != label["code"]]
    return rng.choice(pool)


def _near(rng: random.Random, label: dict, k: int = 3) -> dict:
    """A different MCC close in the code list, so a sales mix or a misleading name stays a
    plausible neighbor business (cars and tires, not cars and fasteners)."""
    n = int(label["code"])
    pool = [lab for lab in _labels("mcc") if lab["code"] != label["code"]
            and set(_stems(lab)).isdisjoint(_stems(label))]
    same = [lab for lab in pool if lab.get("parent") == label.get("parent")]
    pool = sorted(same if len(same) >= 2 else pool, key=lambda lab: (abs(int(lab["code"]) - n), lab["code"]))
    return rng.choice(pool[:k])


def _cues(label: dict) -> list[str]:
    cues = [c.strip().rstrip(".") for c in label.get("cues", []) if c and c.strip()]
    cues = cues or [label.get("definition", label.get("name", "")).strip().rstrip(".")]
    if label["code"][:1].isdigit() or label["code"].startswith("DSP-"):
        # Card and dispute documents are US documents: US spelling and words.
        cues = [_us(_us_dsp(c)) for c in cues]
    return cues


def _cue(rng: random.Random, label: dict) -> str:
    return _low(rng.choice(_cues(label)))


def _two_cues(rng: random.Random, label: dict) -> tuple[str, str]:
    cues = _cues(label)
    if len(cues) == 1:
        return _low(cues[0]), _low(cues[0])
    a, b = rng.sample(cues, 2)
    return _low(a), _low(b)


def _low(s: str) -> str:
    s = s.strip()
    if len(s) > 1 and not s[:2].isupper() and not s[1:2].isdigit():
        return s[0].lower() + s[1:]
    return s


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


_CLAUSE_START = ("i ", "i'", "my ", "the ", "they ", "it ", "we ", "this ", "that ", "someone", "nobody", "there ",
                 "a ", "an ", "both ", "card ", "merchant ", "our ", "he ", "she ")
# Cue words that cannot both be true of one transaction.
_CLASH = [("at home", "abroad"), ("at home", "another city"), ("abroad", "another city"),
          ("online", "in-store"), ("online", "atm"), ("in-store", "atm")]


def _is_clause(cue: str) -> bool:
    return cue.lower().startswith(_CLAUSE_START)


def _cues_clash(c1: str, c2: str) -> bool:
    a, b = c1.lower(), c2.lower()
    return any((x in a and y in b) or (y in a and x in b) for x, y in _CLASH)


def _fmt_cues(rng: random.Random, templates: list[str], c1: str, c2: str) -> str:
    """Fill a template; when the label has only one cue, avoid saying it twice."""
    pool = templates if c1 != c2 else [t for t in templates if "{c2}" not in t]
    return rng.choice(pool).format(c1=c1, c2=c2)


# -------------------------------------------------------------- small helpers

# One date style per document. US documents use ISO, MM/DD/YYYY or "May 4, 2026";
# UK documents use ISO, DD/MM/YYYY or "4 May 2026"; euro documents ISO or "4 May 2026".
US_STYLES = ("iso", "us", "long")
UK_STYLES = ("iso", "uk", "short")
EU_STYLES = ("iso", "short")


def _date(rng: random.Random, d: _dt.date | None = None, style: str | None = None) -> str:
    return common.fmt_date(d or common.date_between(rng), style or rng.choice(US_STYLES))


def _log_amount(rng: random.Random, lo: float, hi: float) -> float:
    """Log-uniform amount, so small tickets are as common as large ones."""
    return round(math.exp(rng.uniform(math.log(lo), math.log(hi))), 2)


def _amt(rng: random.Random, lo: float = 4.0, hi: float = 900.0, currency: str = "USD") -> str:
    return common.fmt_amount(_log_amount(rng, lo, hi), currency, rng.randint(0, 2))


def _time(rng: random.Random, first: int = 0, last: int = 23) -> str:
    return f"{rng.randint(first, last):02d}:{rng.randint(0, 59):02d}"


_ABBREV = {
    "please": "pls", "transaction": "txn", "counterparty": "cpty", "settlement": "stlmt",
    "quantity": "qty", "account": "acct", "merchant": "mrch", "amount": "amt",
    "received": "rcvd", "customer": "cust", "because": "bc", "regarding": "re",
    "reference": "ref", "business": "biz", "statement": "stmt", "thanks": "thx",
    "message": "msg", "instruction": "instr", "securities": "secs", "information": "info",
}


def _abbreviate(rng: random.Random, text: str, protect: list[str]) -> str:
    keep = set()
    for p in protect:
        keep.update(w.lower() for w in re.findall(r"[A-Za-z]+", p))

    def repl(m: re.Match) -> str:
        w = m.group(0)
        if w.lower() in keep or rng.random() < 0.3:
            return w
        short = _ABBREV[w.lower()]
        return short.upper() if w.isupper() else short

    pattern = r"\b(" + "|".join(sorted(_ABBREV)) + r")\b"
    return re.sub(pattern, repl, text, flags=re.IGNORECASE)


# Layout markers stay readable after noise, so the renderer label still matches the text.
_MARKERS = ["CALL NOTE", "CHAT TRANSCRIPT", "From:", "Subject:", "Dear", "To whom", "MERCHANT ONBOARDING FORM",
            "OPS BREAK NOTE", "AUTH_TS", "Agent:", "Post date"]


def _noisy(rng: random.Random, text: str, protect: list[str], ocr: bool) -> str:
    protect = list(protect) + _MARKERS + [m.upper() for m in _MARKERS]
    before = text
    text = _abbreviate(rng, text, protect)
    if ocr:
        text = common.ocr_noise(rng, text, rate=0.02, protect=protect)
    else:
        text = common.typo_noise(rng, text, rate=0.02, protect=protect)
    if text == before:
        # Guarantee visible noise: drop a letter from one unprotected word.
        keep = " ".join(protect).lower()
        words = [m for m in re.finditer(r"[A-Za-z]{5,}", text) if m.group(0).lower() not in keep]
        if words:
            m = rng.choice(words)
            i = m.start() + rng.randint(1, len(m.group(0)) - 2)
            text = text[:i] + text[i + 1:]
        else:
            text = text.lower() if text != text.lower() else text.upper()
    return text


def _noise_human(rng: random.Random, text: str, parts: list[str], protect: list[str], ocr: bool) -> str:
    """OCR noise over a whole scanned page; otherwise typing noise only in the human-typed parts."""
    if ocr:
        return _noisy(rng, text, protect + _fixed_spans(text), True)
    for part in parts:
        if part and part in text:
            text = text.replace(part, _noisy(rng, part, protect + _fixed_spans(part), False), 1)
    return text


def _result(subtask: str, difficulty: str, text: str, code: str, renderer: str, **extra) -> dict:
    meta = {"workflow": WORKFLOW[subtask], "difficulty": difficulty, "renderer": renderer,
            "linked_codes": {LINK_KEY[subtask]: code}}
    meta.update({k: v for k, v in extra.items() if v is not None})
    return {"input": text.strip(), "target": {"code": code}, "renderer": renderer, "meta": meta}


# ======================================================================= MCC

_AGG_PREFIXES = ["PAYFAC*", "SP *", "TST*", "PFX*", "MKTPL*", "AGGR*", "SUBM*", "ZZPAY*", "PP-ZZ*", "QPAY *"]
# No bare " CO" suffix: after a town name it reads as the Colorado state code.
_NAME_SUFFIX = ["", "", "", " LLC", " INC", " & CO", " GROUP"]
_ENTRY = ["CHIP", "CTLS", "CNP-ECOM", "MAG", "MOTO", "TOKEN-WALLET"]


def _stems(label: dict) -> list[str]:
    stems = [s for s in label.get("name_stems", []) if s]
    return stems or [label.get("name", "Store").split()[0]]


def _merchant(rng: random.Random, stem: str, town: str, lead: str | None = None) -> str:
    """A trading name; a town in the name is always the merchant's own town."""
    sur = rng.choice(common.SURNAMES)
    head = f"{lead} {stem}" if lead else stem
    pattern = rng.randint(0, 6)
    name = [f"{sur} {head}", f"{town} {head}", f"{head} by {sur}", f"{sur}'s {head}",
            f"The {head} at {town}", f"{sur} & {rng.choice(common.SURNAMES)} {head}", f"{head} {town}"][pattern]
    return name + rng.choice(_NAME_SUFFIX)


def _descriptor(rng: random.Random, name: str, town: str, state: str) -> tuple[str, str, str]:
    prefix = rng.choice(_AGG_PREFIXES) if rng.random() < 0.6 else ""
    desc = f"{prefix}{name.upper()}"
    if not prefix and rng.random() < 0.3:  # aggregator sub-merchants have no chain store number
        desc += f" #{rng.randint(10, 9999)}"
    return desc, town, state


# Plausible card amounts in USD per MCC, "code low high" or "first-last low high".
# The first matching entry wins, so single codes come before wide ranges.
_MCC_AMOUNTS_SPEC = """
0742 40 1500; 0763 20 3000; 0780 40 2500; 1520-1799 150 9500; 2741 15 2000; 2791 25 1500; 2842 20 800;
4011 100 5000; 4111 1.5 150; 4112 10 450; 4119 150 2500; 4121 6 180; 4131 5 250; 4214 80 6000; 4215 5 350;
4225 30 900; 4411 300 9000; 4457 60 2500; 4468 20 3000; 4511 60 3500; 4582 5 400; 4722-4723 80 6000;
4784 1 60; 4789 10 800; 4812 15 1500; 4814 10 350; 4816 5 400; 4821 5 200; 4829 20 3000; 4899 8 250;
4900 20 900; 5094 100 9500; 5111 10 2500; 5122 20 5000; 5172 100 9000; 5192 10 1500; 5193 20 2500;
5013-5199 25 9000; 5200 10 2500; 5211 20 5000; 5231 10 1500; 5251 3 800; 5261 5 1200; 5271 500 9500;
5300 15 900; 5309 10 1500; 5310 3 500; 5311 10 1500; 5331 2 150; 5399 3 800; 5411 3 450; 5422 15 800;
5441 2 120; 5451 2 120; 5462 2 200; 5499 2 150; 5511-5521 200 9500; 5531 10 1500; 5532 50 1600;
5533 5 1200; 5541 5 200; 5542 5 150; 5551 200 9500; 5561-5599 100 9500; 5681 200 9000; 5697 10 400;
5698 30 2500; 5611-5699 8 900; 5712 40 6000; 5713 50 6000; 5714 30 3000; 5718 30 4000; 5719 5 1500;
5722 30 4000; 5732 10 3500; 5733 10 5000; 5734 5 1500; 5735 5 250; 5811 100 6000; 5812 6 600; 5813 5 400;
5814 2.5 80; 5912 3 400; 5921 5 500; 5931 3 1500; 5932 10 6000; 5933 10 3000; 5935 20 3000; 5937 20 4000;
5940 10 5000; 5941 5 2500; 5942 3 300; 5943 2 400; 5944 20 9000; 5945 3 500; 5946 10 5000; 5947 3 300;
5948 20 1500; 5949 3 600; 5950 10 1500; 5960 15 900; 5962 50 4000; 5963 10 1500; 5968 5 150;
5964-5969 5 1000; 5970 3 600; 5971 50 9500; 5972 5 5000; 5973 5 500; 5975 50 6000; 5976 20 5000;
5977 5 400; 5978 20 1500; 5983 100 3000; 5992 15 400; 5993 5 400; 5994 1 50; 5995 3 600; 5996 100 9500;
5997 10 400; 5998 50 6000; 5999 5 1000; 6010-6011 20 1000; 6012 10 5000; 6051 10 5000; 6211 50 9500;
6300-6399 20 3000; 6513 300 6000; 7011 60 3500; 7012 100 6000; 7032 50 4000; 7033 15 1200; 7217 50 1000;
7210-7216 5 400; 7221 25 2500; 7230 10 350; 7251 5 150; 7261 300 9500; 7273 10 500; 7276 30 1200;
7277 40 500; 7278 10 3000; 7296 20 600; 7297 30 300; 7298 25 800; 7299 10 1500; 7321 1 100; 7338 1 500;
7342 50 1000; 7349 40 2000; 7375 5 500; 7379 30 1500; 7393 100 5000; 7394 20 3000; 7395 2 200;
7311-7399 20 9000; 7511 10 1200; 7512 30 2500; 7513 20 1500; 7519 100 5000; 7523 2 80; 7531 100 6000;
7534 15 800; 7535 100 5000; 7538 20 3500; 7542 5 60; 7549 50 800; 7692 30 3000; 7622-7699 15 1500;
7829 50 9000; 7832 6 120; 7841 2 60; 7911 10 600; 7922 15 1200; 7929 100 6000; 7932 5 200; 7933 5 250;
7941 10 1500; 7991 5 400; 7992 15 500; 7993 1 150; 7994 1 100; 7995 5 2000; 7996 10 600; 7997 50 4000;
7998 10 300; 7999 5 800; 8050 100 8000; 8062 50 9500; 8071 15 1500; 8011-8099 15 4000; 8111 100 9500;
8211 25 9000; 8220 50 9500; 8241 20 3000; 8244-8249 50 6000; 8299 15 3000; 8351 30 3000; 8398 5 2000;
8641 10 1500; 8651 5 3000; 8661 5 2000; 8675 20 400; 8699 10 1500; 8734 30 3000; 8911 100 9500;
8931 50 5000; 8999 50 9000; 9211 25 6000; 9222 10 1500; 9223 100 9500; 9311 25 9500; 9399 2 800;
9402 1 300; 9405 5 3000; 9950 20 9500
"""
_MCC_AMOUNTS: list[tuple[int, int, float, float]] = []
for _entry in _MCC_AMOUNTS_SPEC.split(";"):
    _codes, _lo, _hi = _entry.split()
    _first, _, _last = _codes.partition("-")
    _MCC_AMOUNTS.append((int(_first), int(_last or _first), float(_lo), float(_hi)))
# A missing item never names the business, so it carries an everyday amount.
UNKNOWN_MCC_RANGE = (1.0, 600.0)


def mcc_amount_range(code: str) -> tuple[float, float]:
    """Plausible USD card amount range for an MCC (UNKNOWN: everyday amounts)."""
    if not code.isdigit():
        return UNKNOWN_MCC_RANGE
    n = int(code)
    for first, last, lo, hi in _MCC_AMOUNTS:
        if first <= n <= last:
            return lo, hi
    return (5.0, 600.0)


# Merchant-side context (underwriting, onboarding, acquirer data) and
# cardholder-side context (what the cardholder saw or bought).
# Context per layout: what an onboarding file, an applicant, a merchant on the phone
# or a cardholder on the phone would actually say.
_MCC_CONTEXT_FORM = ["{Cue}.", "Mainly {cue}.", "We offer {cue}."]
_MCC_CONTEXT_MERCHANT_CALL = ["Merchant says it is mainly {cue}.", "Merchant describes the business as {cue}.",
                              "Per the merchant, most sales are {cue}."]
_MCC_CONTEXT_FILE = ["Acquirer file lists the business as {cue}.", "Merchant file: {cue}."]
_MCC_CONTEXT_MERCHANT = [
    "Business description: {cue}.",
    "Merchant says it is mainly {cue}.",
    "Website (www.{site}.example.com) lists {cue}.",
    "Sub-merchant describes its activity as {cue}.",
    "Site visit notes: {cue}.",
    "Products and services: {cue}.",
    "Underwriter comment - {cue}.",
    "Acquirer file lists the business as {cue}.",
]
_MCC_CONTEXT_CARDHOLDER = [
    "Cardholder recalls the purchase was {cue}.",
    "Receipt line items point to {cue}.",
    "Cardholder says the merchant's website (www.{site}.example.com) offers {cue}.",
    "Per the merchant's website the business is {cue}.",
]

# UK words that would be out of place for a US merchant.
_US_WORDS = [
    ("Panel Beaters", "Collision Center"), ("Cruise Holidays", "Cruise Vacations"),
    ("Holiday Planners", "Vacation Planners"), ("package holidays", "vacation packages"),
    ("package holiday", "vacation package"), ("Holiday Tours", "Vacation Tours"), ("Holiday Direct", "Vacation Direct"),
    ("Holiday Ownership", "Vacation Ownership"), ("holiday property shares", "vacation timeshares"),
    ("Caravan Park", "RV Park"), ("Doctors Surgery", "Doctors Office"), ("Tenpin Centre", "Bowling Center"),
    ("Typing Bureau", "Typing Service"), ("Advice Centre", "Counseling Center"), ("Car Garage", "Auto Repair Shop"),
    ("Lettings Agency", "Rental Agency"), ("Lettings", "Rentals"), ("lettings", "rentals"),
    ("Estate Agents", "Realtors"), ("Estate Agent", "Realtor"), ("estate agent", "realtor"),
    ("Plant Hire", "Heavy Equipment Rental"), ("plant hire", "heavy equipment rental"), ("Film Hire", "Video Rental"),
    ("film hire", "video rental"), ("Motorhome Hire", "RV Rental"), ("motorhome hire", "RV rental"),
    ("Hire", "Rental"), ("vehicle hire", "vehicle rental"), ("equipment hire", "equipment rental"),
    ("car hire", "car rental"), ("van hire", "van rental"), ("boat hire", "boat rental"), ("costume hire", "costume rental"),
    ("camper hire", "camper rental"), ("trailer hire", "trailer rental"), ("wear hire", "wear rental"),
    ("Car Park", "Parking Garage"), ("car park", "parking lot"), (" Ltd", ""), (" LTD", ""),
    ("Off-Licence", "Liquor Store"), ("off-licence", "liquor store"), ("Pound Shop", "Dollar Store"),
    ("pound shop", "dollar store"), ("Jewellers", "Jewelers"), ("Jewellery", "Jewelry"),
    ("jewellery", "jewelry"), ("Joinery", "Millwork"), ("joinery", "millwork"), ("Chemist", "Drugstore"),
    ("chemist", "drugstore"), ("Newsagent", "Newsstand"), ("newsagent", "newsstand"),
    ("Removals", "Movers"), ("removals", "moving"), ("Solicitors", "Attorneys"), ("solicitors", "attorneys"),
    ("Haulage", "Trucking"), ("haulage", "trucking"), ("Takeaway", "Takeout"), ("takeaway", "takeout"),
    ("Tyres", "Tires"), ("tyres", "tires"), ("Tyre", "Tire"), ("tyre", "tire"), ("Centre", "Center"),
    ("centre", "center"), ("Theatre", "Theater"), ("theatre", "theater"), ("Catalogue", "Catalog"),
    ("catalogue", "catalog"), ("licences", "licenses"), ("Licence", "License"), ("licence", "license"),
    ("Cinema", "Movie Theater"), ("cinema", "movie theater"), ("Colour", "Color"), ("colour", "color"),
    ("Programme", "Program"), ("programme", "program"), ("Butchery", "Butcher Shop"),
    ("Cheque", "Check"), ("cheque", "check"), ("Neighbourhood", "Neighborhood"), ("neighbourhood", "neighborhood"),
    ("Favour", "Favor"), ("favour", "favor"), ("recognise", "recognize"), ("categorise", "categorize"),
    ("organis", "organiz"), ("Organis", "Organiz"), ("unauthorised", "unauthorized"),
    ("authorisation", "authorization"), ("authorised", "authorized"),
]

# Dispute cue words a US cardholder would not use.
_US_DSP_WORDS = [
    ("bag nicked", "purse stolen"), ("flatmate", "roommate"), ("trainers", "sneakers"),
    ("no notes", "no bills"), ("my notes", "my bills"), ("cash machine", "ATM"),
    ("wrong sort code", "wrong routing number"), ("parcel", "package"),
]


def _us_dsp(s: str) -> str:
    for uk, us in _US_DSP_WORDS:
        s = s.replace(uk, us)
    return s


def _us(s: str) -> str:
    for uk, us in _US_WORDS:
        s = s.replace(uk, us)
    s = re.sub(r"\bpetrol\b", "gas", s)  # never inside "petroleum"
    # "machinery hire" and the like; "to hire" stays a verb.
    return re.sub(r"\b(?<!to )(?<!we )(?<!They )(?<!they )([a-z]+) hire\b", r"\1 rental", s)


_MCC_PRIMARY = [
    ("Primary business: {g} (about {p}% of sales). Secondary: {s}.", True),
    ("Core activity is {g}; it also offers {s} on the side.", False),
    ("Roughly {p}% of card volume is {g}, the remaining {q}% is {s}.", True),
    ("Main line of business: {g}. Some {s} as an add-on.", False),
    ("Mostly {g} ({p}% of turnover), with a small amount of {s}.", True),
    ("Merchant states its main business is {g}; {s} accounts for only {q}% of sales.", True),
    ("Only a small share of revenue is {s}; the bulk ({p}%) comes from {g}.", True),
    ("Declared activities: {s} (secondary), {g} (primary).", False),
]

_MCC_NEGATED = [
    "We kept the trading name from the previous owner's business; we do not offer {d}. What we do: {g}.",
    "The name is our parent company's. This location does not offer {d}; our business is {g}.",
    "We bought the business and kept its old name, but we no longer offer {d}. Our business is {g}.",
]
# Said by the caller on a cardholder call only, never printed on a statement or log line.
_MCC_NEGATED_CARDHOLDER = [
    "Caller thought it was {d}, but the merchant confirmed it is {g}.",
    "Caller assumed {d} from the name; the receipt shows {g}.",
]

# Layouts: 0 statement, 1 auth log, 2 onboarding email, 3 onboarding form,
# 4 call note, 5 raw descriptor line.
# Merchant-side context (onboarding, underwriting) never appears on a cardholder
# call or statement, and cardholder context never on an onboarding form.
_LAYOUTS = {"merchant": [1, 2, 3, 4], "applicant": [3, 4], "cardholder": [0, 1, 4, 5], "caller": [4], "file": [1, 2, 3],
            "any": [0, 1, 2, 3, 4, 5]}
# Area codes that belong to a town's state (555-01NN is fictional only under a regular area code).
_STATE_AREA = {"TX": "512", "IL": "312", "NC": "919", "AZ": "602", "CO": "303", "GA": "404", "MN": "612",
               "OH": "614", "PA": "215", "WA": "206"}


def _phone_for(rng: random.Random, state: str) -> str:
    area = _STATE_AREA.get(state, "312")
    return f"({area}) 555-01{rng.randint(0, 99):02d}"


def _context_for(rng: random.Random, audience: str, layout: int, cue: str, site: str) -> str:
    """A clean or noisy item's business signal, worded for the layout that carries it."""
    if audience == "merchant":
        pool = {1: _MCC_CONTEXT_FILE, 3: _MCC_CONTEXT_FORM, 4: _MCC_CONTEXT_MERCHANT_CALL}.get(layout, _MCC_CONTEXT_MERCHANT)
    else:
        pool = _MCC_CONTEXT_CARDHOLDER
    return rng.choice(pool).format(cue=cue, Cue=_cap(cue), site=site)


def _mcc_wrap(rng: random.Random, desc: str, town: str, state: str, context,
              audience: str = "any", amount_range: tuple[float, float] = UNKNOWN_MCC_RANGE) -> tuple[str, str, str | None]:
    """Wrap a descriptor and optional context in a layout that would carry it. The context
    may be a function of the layout; the text, renderer and context used are returned."""
    d = common.date_between(rng)
    style = rng.choice(US_STYLES)
    amt = _amt(rng, *amount_range)
    layout = rng.choice(_LAYOUTS[audience])
    if callable(context):
        context = context(layout)
    text, renderer = _mcc_layout(rng, layout, d, style, amt, desc, town, state, context, audience, amount_range)
    return text, renderer, context


def _mcc_layout(rng: random.Random, layout: int, d: _dt.date, style: str, amt: str, desc: str, town: str,
                state: str, context: str | None, audience: str,
                amount_range: tuple[float, float]) -> tuple[str, str]:
    who = common.person(rng)
    while who["last"].upper() in desc.upper():
        who = common.person(rng)
    if layout == 0:
        table = common.render_table(["Post date", "Description", "Location", "Amount"],
                                    [[_date(rng, d, style), desc, f"{town} {state}", amt]])
        head = rng.choice(["Statement extract", "Card statement - line under review", "STMT LINE",
                           "Monthly statement, card " + common.masked_card(rng)])
        out = f"{head}\n{table}"
        if context:
            out += f"\n{rng.choice(['Note', 'Analyst note', 'Comment', 'Context'])}: {context}"
        return out, "table"
    if layout == 1:
        pairs = [("AUTH_TS", f"{d.isoformat()}T{_time(rng)}:{rng.randint(0, 59):02d}Z"),
                 ("MERCH_DESC", desc), ("MERCH_CITY", town.upper()), ("MERCH_ST", state),
                 ("AMT", amt), ("ENTRY", rng.choice(_ENTRY)), ("TERM_ID", f"T{rng.randint(100000, 999999)}"),
                 ("RESP", rng.choice(["00 APPROVED", "00", "APPROVED"]))]
        if context:
            pairs.append(("ANALYST_NOTE", context))
        return common.render_kv(pairs, sep=rng.choice([": ", "=", " | "])), "auth_log"
    # an expected average ticket is an estimate, so whole dollars
    ticket = common.fmt_amount(float(max(1, round(_log_amount(rng, *amount_range)))), "USD", rng.randint(0, 2))
    if layout == 2:
        body = rng.choice([
            "New sub-merchant boarded under our aggregator program.",
            "Please review the MCC for this newly onboarded merchant.",
            "Onboarding summary for the merchant below.",
            "Flagging a merchant from this week's boarding batch.",
        ])
        body += f"\n\nDescriptor: {desc}\nLocation: {town}, {state}\nExpected average ticket: {ticket}"
        if context:
            body += f"\n{context}"
        body += "\n\n" + rng.choice(["Thanks,", "Regards,", "Best,", "Thank you,"]) + f"\n{who['first']}"
        text = common.render_email(rng, common.email(rng, who), "mcc-review@example.com",
                                   rng.choice(["MCC review", "Boarding check", "Merchant onboarding note", "New merchant - category?"]),
                                   body, _date(rng, d, style))
        return text, "email"
    if layout == 3:
        addr = common.us_address(rng)
        pairs = [("Application ID", f"ONB-{rng.randint(100000, 999999)}"),
                 ("DBA / descriptor", desc),
                 ("Address", f"{addr['line1']}, {town}, {state} {addr['zip']}"),
                 ("Contact phone", _phone_for(rng, state)),
                 ("Average ticket", ticket)]
        if context is not None:
            pairs.append(("Business description", context.removeprefix("Business description: ") or "(blank)"))
        return "MERCHANT ONBOARDING FORM\n" + common.render_kv(pairs), "form"
    if layout == 4:
        merchant_call = audience in ("merchant", "applicant") or (audience == "any" and rng.random() < 0.25)
        if audience == "merchant" and context and not context.startswith(("Merchant", "Per the merchant")):
            context = f"Merchant says: {context}"
        if audience == "applicant" and context:
            context = f"Merchant says: {context}"
        call_d = d + _dt.timedelta(days=rng.randint(1, 25))
        if merchant_call:
            lines = [rng.choice(["Merchant called support about how its sales are categorized.",
                                 "Merchant asked why its MCC differs from a competitor's.",
                                 "New merchant called to confirm its category before going live."]),
                     f"Merchant descriptor: {desc} ({town} {state})."]
        else:
            lines = [rng.choice(["Caller asked what a charge on the statement is.",
                                 "Cardholder does not recognize the descriptor at first.",
                                 "Caller wants the merchant category for an expense report."]),
                     f"Descriptor shown: {desc} ({town} {state}), amount {amt}, {_date(rng, d, style)}."]
        if context:
            lines.append(context)
        lines.append(rng.choice(["Sent to MCC review.", "Call closed.", "Ticket logged for the merchant team."]
                                if merchant_call else
                                ["Caller satisfied; no dispute raised.", "Call closed.", "Sent to MCC review.",
                                 "Explained how the merchant name appears on statements."]))
        return common.render_call_note(rng, f"agent {rng.randint(100, 999)}", who["full"],
                                       f"{_date(rng, call_d, style)} {_time(rng, 8, 19)}", lines), "call_note"
    line = f"{d.strftime('%m/%d')} {desc} {town.upper()} {state} {amt}"
    out = rng.choice(["Descriptor to code:", "Txn:", "Line:", "Raw descriptor"]) + f" {line}"
    if context:
        out += f"\n{context}"
    return out, "raw_line"


def _gen_mcc(rng: random.Random, difficulty: str) -> dict:
    label = _pick(rng, "mcc")
    code = label["code"]
    stem = _us(rng.choice(_stems(label)))
    site = re.sub(r"[^a-z]", "", stem.lower()) + str(rng.randint(1, 99))

    if difficulty == "missing":
        token = rng.choice([f"MRCH {rng.randint(100000, 9999999)}", f"ORDER {rng.randint(1000, 9999)}-{rng.randint(10, 99)}",
                            f"REF{rng.randint(1000000, 9999999)}", common.card_token(rng).upper(),
                            f"POS {rng.randint(1000, 9999)}", f"ID{rng.randint(100, 999)}X{rng.randint(10, 99)}"])
        desc = rng.choice(_AGG_PREFIXES) + token
        town, state = rng.choice(common.TOWNS_US)
        context, audience = rng.choice([(None, "any"), (None, "any"),
                                         ("Business description: pending, questionnaire not returned.", "file"),
                                         ("Cardholder cannot remember the purchase.", "cardholder"),
                                         ("No website or business description on file.", "file"),
                                         ("Sub-merchant details not yet received from the aggregator.", "file")])
        if audience == "file":
            # a form shows the empty field itself; notes and emails say what is missing
            context = (lambda layout, c=context: "" if layout == 3 else c)  # noqa: E731
        text, renderer, _c = _mcc_wrap(rng, desc, town, state, context, audience)
        return _result("mcc", difficulty, text, UNKNOWN, renderer)

    distractor = None
    protect = [stem, stem.upper()]
    g = _us(_cue(rng, label))
    town, state = rng.choice(common.TOWNS_US)
    if difficulty == "ambiguous":
        other = _near(rng, label)
        distractor = other["code"]
        name = stem  # one business per trading name; the sales mix is in the text
        p = rng.randint(60, 90)
        tmpl = rng.choice(_MCC_PRIMARY)[0]
        context = tmpl.format(g=g, s=_us(_cue(rng, other)), p=p, q=100 - p)
        audience = "merchant"  # a sales mix comes from the merchant, never from a statement line
        desc, town, state = _descriptor(rng, _merchant(rng, name, town), town, state)
    elif difficulty == "adversarial":
        other = _near(rng, label)
        distractor = other["code"]
        # The misleading trading name is the other label's stem alone, never two businesses joined.
        o_stem = _us(rng.choice(_stems(other)))
        name = _merchant(rng, o_stem, town)
        if rng.random() < 0.3:
            context = rng.choice(_MCC_NEGATED_CARDHOLDER).format(d=_us(_cue(rng, other)), g=g)
            audience = "caller"
        else:
            context = rng.choice(_MCC_NEGATED).format(d=_us(_cue(rng, other)), g=g)
            audience = "applicant"
        desc, town, state = _descriptor(rng, name, town, state)
    else:
        # Clean and noisy items always carry a business signal beyond the trading name.
        desc, town, state = _descriptor(rng, _merchant(rng, stem, town), town, state)
        audience = "merchant" if rng.random() < 0.6 else "cardholder"
        context = lambda layout, a=audience: _context_for(rng, a, layout, g, site)  # noqa: E731

    text, renderer, context = _mcc_wrap(rng, desc, town, state, context, audience, mcc_amount_range(code))
    protect += [g] + [c for c in _cues(label) if c.lower() in context.lower()]
    if difficulty == "noisy":
        # A scanned statement or form gets OCR noise all over; otherwise only the human-typed
        # context gets typing noise, never the bank's descriptor, table or log fields.
        ocr = renderer in ("table", "form") and rng.random() < 0.6
        if rng.random() < 0.5:
            protect = [p.upper() for p in protect] + protect
            if ocr:
                text = text.upper()
            else:
                text = text.replace(context, context.upper(), 1)
                context = context.upper()
        text = _noise_human(rng, text, [context], protect, ocr)
        if ocr:
            renderer = "ocr"
    return _result("mcc", difficulty, text, code, renderer, distractor_code=distractor)


# =================================================================== dispute

# Merchant types for card disputes and their plausible card amounts in USD.
_SHOPS = {
    "Airways": (60.0, 2500.0), "Auto Parts": (10.0, 900.0), "Boutique": (15.0, 600.0),
    "Builders": (300.0, 9000.0), "Electronics": (15.0, 2500.0), "Fitness Club": (15.0, 250.0),
    "Fuel Stop": (10.0, 120.0), "Furniture": (80.0, 4500.0), "Gadgets": (10.0, 900.0), "Games": (2.0, 150.0),
    "Grill": (12.0, 400.0), "Hair Studio": (15.0, 200.0), "Home Goods": (8.0, 600.0), "Hotel": (80.0, 2500.0),
    "Learning": (15.0, 1500.0), "Magazines": (5.0, 90.0), "Online Market": (5.0, 900.0),
    "Outfitters": (15.0, 450.0), "Pet Supplies": (5.0, 300.0), "Repair Shop": (40.0, 1500.0),
    "Streaming": (5.0, 30.0), "Tickets": (20.0, 800.0), "Travel": (80.0, 3000.0),
}
_SHOP_NOUNS = sorted(_SHOPS)
# Direct debit (ACH) billers; a narrative can also name a shop above.
_BILLERS = {"Insurance": (20.0, 900.0), "Lending": (50.0, 2000.0), "Utilities": (20.0, 600.0),
            "Wireless": (15.0, 250.0)}
MERCHANT_AMOUNTS = {**_SHOPS, **_BILLERS}
_GOODS = ["Auto Parts", "Boutique", "Electronics", "Furniture", "Gadgets", "Home Goods", "Online Market",
          "Outfitters", "Pet Supplies"]
_IN_PERSON = ["Auto Parts", "Boutique", "Electronics", "Fitness Club", "Fuel Stop", "Furniture", "Gadgets", "Grill",
              "Hair Studio", "Home Goods", "Hotel", "Outfitters", "Pet Supplies", "Repair Shop"]
_SUBSCRIPTION = ["Fitness Club", "Games", "Learning", "Magazines", "Streaming"]

# What a narrative mentions limits which merchant can have taken the payment.
# Every matching rule applies, so "gym membership" leaves only "Fitness Club".
PRODUCT_SHOPS = [
    (r"\bblender\b", ["Electronics", "Home Goods", "Online Market"]),
    (r"\b(?:tv|phone|laptop)\b", ["Electronics", "Gadgets", "Online Market"]),
    (r"\bsofa\b", ["Furniture", "Home Goods"]),
    (r"\blamp\b", ["Furniture", "Home Goods", "Online Market"]),
    (r"\b(?:handbag|perfume)\b", ["Boutique", "Online Market"]),
    (r"\b(?:sneakers|trainers|shoes|jacket)\b", ["Boutique", "Online Market", "Outfitters"]),
    (r"\bmeal\b|(?<!')\bate\b(?!')|\btip\b", ["Grill"]),  # not "ate" split off a noisy word
    (r"\bhotel\b|\bthe room\b", ["Hotel", "Travel"]),
    (r"\bflight\b|\bairline\b", ["Airways", "Travel"]),
    (r"\bconcert\b", ["Tickets"]),
    (r"\bbuilder\b", ["Builders"]),
    (r"\bcourse\b", ["Learning"]),
    (r"\bgym\b", ["Fitness Club"]),
    (r"\bstreaming\b", ["Streaming"]),
    (r"\bmagazine\b", ["Magazines"]),
    (r"\bgame credits\b", ["Games", "Online Market"]),
    (r"\bhaircut\b", ["Hair Studio"]),
    (r"\bthe repair\b", ["Auto Parts", "Repair Shop"]),
    (r"\b(?:gas|petrol) station\b", ["Fuel Stop"]),
    (r"\b(?:free trial|the trial|day trial|subscription|subscribed|unsubscribed|membership|cancellation)\b", _SUBSCRIPTION),
    (r"\b(?:my order|ordered|package|parcel|delivered|delivery|shipped|tracking|the item|item does|defective item|"
     r"my stuff|sent it back|sent the item back|returned it|knock-off|replica|fake|counterfeit|not genuine)\b", _GOODS),
    (r"\b(?:shop|store|counter|in-store)\b", _IN_PERSON + ["Online Market"]),
]


def shops_for(text: str) -> list[str] | None:
    """Merchant types consistent with the text, or None when the text names nothing."""
    low = text.lower()
    allowed: list[str] | None = None
    for pattern, shops in PRODUCT_SHOPS:
        if re.search(pattern, low):
            allowed = list(shops) if allowed is None else [s for s in allowed if s in shops]
    return allowed


# Amounts a cue states, which the transaction line must then show.
_CUE_AMOUNT = [(r"\bcharged (\d+)\b", 1), (r"\bbilled (\d+)\b", 1), (r"\bwithdrawal of (\d+)\b", 1),
               (r"\basked for (\d+)\b", 1), (r"\bdebited (\d+)\b", 1), (r"\bonly (\d+) was credited\b", 1)]


def _cue_amount(text: str) -> float | None:
    for pattern, group in _CUE_AMOUNT:
        m = re.search(pattern, text)
        if m:
            return float(m.group(group))
    return None


# Openers by channel: spoken lines never say "writing" or point at a block "below".
_DSP_OPEN_WRITTEN = [
    "I'm writing about a payment on my account.",
    "I would like to raise a dispute.",
    "I have a problem with a recent transaction.",
    "Please treat this as a formal complaint about a payment.",
    "I'm writing to query a charge on my card.",
    "I am contacting you about the transaction below.",
]
_DSP_OPEN_SPOKEN = [
    "Hello, I need help with a charge.",
    "I would like to raise a dispute.",
    "Hi there - hoping you can sort something out for me.",
    "I have a problem with a recent transaction.",
    "Hi, I want to query a payment.",
    "Sorry to bother you, but something is wrong with a payment.",
]

_DSP_MAIN = [
    "The problem is this: {c1}.",
    "In short: {c1}.",
    "What happened: {c1}. On top of that: {c2}.",
    "To explain - {c1}. Also, {c2}.",
    "Basically, {c1}.",
    "My issue: {c1}. Also: {c2}.",
    "The reason I'm disputing it: {c1}.",
    "Here is the situation: {c2}. Most importantly: {c1}.",
    "I'll keep it short - {c1}.",
]

_DSP_ASK = [
    "Please investigate and refund me.",
    "Can you reverse this charge?",
    "I would like my money back.",
    "Please open a dispute on my behalf.",
    "Let me know what you need from me.",
    "I expect this to be corrected promptly.",
    "Could you look into it and get back to me?",
    "Please credit my account while you investigate.",
]

_DSP_ASK_NONCARD = [
    "Please investigate and put this right.",
    "Let me know what you need from me.",
    "I expect this to be corrected promptly.",
    "Could you look into it and get back to me?",
    "Please sort this out as soon as you can.",
]

_DSP_SIGN = ["Thanks,", "Kind regards,", "Regards,", "Best,", "Sincerely,", "Thank you,"]

# Background issues and rebuttals quote the other cue, so they read correctly
# whether the cue is a clause ("my order never arrived") or a phrase ("double charged").
_DSP_AMBIG = [
    "Earlier there was another issue (\"{s}\"), but that was sorted out. What I need help with now: {g}.",
    "At first I thought it was \"{s}\". Looking again, the real problem: {g}.",
    "Some background: \"{s}\" - the merchant fixed that. My complaint: {g}.",
    "There was also \"{s}\", but that is resolved and not why I'm in touch. I'm disputing it because: {g}.",
    "Separately, \"{s}\" - I've already dealt with that. The thing I want you to fix: {g}.",
]

_DSP_ADV = [
    "I am not saying \"{d}\". The problem is: {g}.",
    "To be clear, my complaint is not \"{d}\". {G}.",
    "Your agent asked whether it was \"{d}\" - no, that is not it. {G}.",
    "Please do not file this as \"{d}\"; that is not what happened. {G}.",
    "This has nothing to do with \"{d}\". Simply: {g}.",
]

_DSP_QUOTED = [
    "\n\n> On {date} I wrote about a different payment:\n> {D}. (that case was closed)",
    "\n\n-----Original message ({date}, case {ref}, closed)-----\n{D}.",
    "\n\nPS: my older complaint from {date} (ref {ref}, closed) said: \"{D}\". That one is settled.",
]

_DSP_QUOTED_SPOKEN = [
    " Caller mentioned an older case from {date} (ref {ref}, closed) about: {D}. Not part of this dispute.",
    " Caller also referred to a closed case ({ref}, {date}): {D}. Told them that one is settled.",
]
_DSP_QUOTED_CHAT = [
    " I had a different case on {date} (ref {ref}): {D}. That one is closed, it is not what I am asking about.",
]

_DSP_MISSING_WRITTEN = [
    "Please look at the charge on my card.",
    "There is a payment on my statement I want to query. Can someone call me?",
    "I want to dispute a transaction.",
    "Something isn't right with my account this month, please check.",
    "Please review this transaction and call me back.",
    "Not happy about a recent payment. Call me.",
]
_DSP_MISSING_SPOKEN = [
    "I want to dispute a transaction.",
    "Something isn't right with my account this month, can you check?",
    "There is a payment on my statement I want to query.",
    "I need to talk to someone about a charge.",
    "I'm not happy about a recent payment.",
]
# Only with a transaction line after the text.
_DSP_MISSING_BELOW = ["Can you look into the payment below? Thanks."]


# Transaction line style per dispute category. Anything not listed is a card charge.
_DSP_LINE_KIND = {
    "DSP-AC-02": "atm", "DSP-AC-03": "atm", "DSP-AC-04": "atm_deposit",
    "DSP-AC-05": "interest", "DSP-AC-06": "fee",
    "DSP-AP-03": "transfer", "DSP-AP-04": "transfer", "DSP-AP-05": "ach",
    "DSP-FR-04": "transfer", "DSP-FR-06": "ach", "DSP-FR-07": "transfer",
    "DSP-RC-03": "card_payment", "DSP-RC-04": "card_payment",
    "DSP-ST-01": "statement", "DSP-ST-04": "statement", "DSP-ST-05": "statement",
}

# Plausible USD amounts per transaction line kind (card charges use _SHOPS).
LINE_AMOUNTS = {"ach": (10.0, 3000.0), "transfer": (25.0, 5000.0), "atm": (20.0, 800.0),
                "atm_deposit": (50.0, 3000.0), "interest": (1.0, 150.0), "fee": (2.0, 40.0),
                "card_payment": (25.0, 5000.0), "statement": (1.0, 10000.0)}


def _line_kind(code: str) -> str:
    return _DSP_LINE_KIND.get(code, "card")


def _rail_line(rng: random.Random, kind: str, merchant: str, last4: str, doc_d: _dt.date, style: str,
               value: float | None = None, story: str = "") -> str | None:
    """A transaction line of the given kind, dated a few days to a few weeks before doc_d."""
    td = doc_d - _dt.timedelta(days=rng.randint(2, 40))
    d = _date(rng, td, style)
    if value is None:
        if kind in ("card", "ach"):
            value = _log_amount(rng, *MERCHANT_AMOUNTS[merchant.split(" ", 1)[1]])
        elif kind == "atm":
            value = float(20 * rng.randint(1, 40))
        else:
            value = _log_amount(rng, *LINE_AMOUNTS[kind])
    amt = common.fmt_amount(value, "USD", rng.randint(0, 2))
    acct = f"account ending {last4}"
    if kind == "ach":
        return rng.choice([f"ACH debit {d} {merchant.upper()} {amt}",
                           f"Transaction: ACH DEBIT {merchant.upper()} PPD ID {rng.randint(1000000, 9999999)} {amt} on {d}",
                           f"{d} | ELECTRONIC WITHDRAWAL {merchant.upper()} | {amt} | {acct}"])
    if kind == "transfer":
        payee = common.person(rng)["full"]
        return rng.choice([f"Online transfer {d} to {payee} {amt}, ref {common.case_ref(rng, 'TRF')}",
                           f"Wire transfer {d} to {payee} {amt}, ref {common.case_ref(rng, 'WIR')}",
                           f"Instant payment {d} to {payee} {amt}, ref {common.case_ref(rng, 'RTP')} ({acct})",
                           f"Transfer confirmation {common.case_ref(rng, 'TRF')}: {amt} from {acct} on {d}"])
    if kind == "atm":
        return rng.choice([f"ATM WITHDRAWAL {d} ATM #{rng.randint(1000, 9999)} {amt} ({acct})",
                           f"{d} | ATM cash withdrawal, terminal {rng.randint(10000, 99999)} | {amt} | card ending {last4}"])
    if kind == "atm_deposit":
        return f"ATM DEPOSIT {d} ATM #{rng.randint(1000, 9999)} credited {amt} ({acct})"
    if kind == "interest":
        return rng.choice([f"INTEREST CHARGE ON PURCHASES {d} {amt} (card ending {last4})",
                           f"{d} | Finance charge | {amt} | card ending {last4}"])
    if kind == "fee" and "credit as a debit" in story:
        return f"{d} | Deposit posted as debit | {amt} | {acct}"
    if kind == "fee" and "overdraft" in story:
        return f"{d} OVERDRAFT FEE {amt} ({acct})"
    if kind == "fee" and "monthly fee" in story:
        return f"{d} | Monthly service fee | {amt} | {acct}"
    if kind == "fee":
        return rng.choice([f"{d} OVERDRAFT FEE {amt} ({acct})", f"{d} | Monthly service fee | {amt} | {acct}",
                           f"Fee posted {d}: {amt} ({acct})"])
    if kind == "card_payment":
        return rng.choice([f"Online payment from checking {d} {amt} to card ending {last4}, conf {common.case_ref(rng, 'PAY')}",
                           f"Bill payment {d} {amt} to credit card ending {last4}"])
    if kind == "statement":
        return rng.choice([f"Card ending {last4}, statement period ending {d}",
                           f"Account: {acct}, statement date {d}"])
    return rng.choice([
        f"Transaction: {d} {merchant.upper()} {amt} card {common.masked_card(rng, last4)}",
        f"{d} | {merchant} | {amt} | card ending {last4}",
        f"Charge of {amt} from {merchant} on {d} (card ending {last4})",
        f"Card {common.masked_card(rng, last4)} - {merchant} - {amt} - posted {d}",
    ])


def _dispute_render(rng: random.Random, layout: str, body_sents: list[str], txn: str | None, quoted: str,
                    doc_d: _dt.date, style: str, merchant: str = "") -> tuple[str, str]:
    p = common.person(rng)
    while merchant and p["last"] == merchant.split(" ", 1)[0]:
        p = common.person(rng)
    d = _date(rng, doc_d, style)
    if layout == "email":
        body = " ".join(body_sents)
        if txn:
            body += f"\n\n{txn}"
        body += f"\n\n{rng.choice(_DSP_SIGN)}\n{p['full']}\n{common.phone_us(rng)}" + quoted
        subject = rng.choice(["Dispute", "Charge query", "Problem with a payment", "Complaint", "Please help",
                              "Transaction dispute", "Re: my statement", "Refund request"])
        return common.render_email(rng, common.email(rng, p), "disputes@example.com", subject, body, d), "email"
    if layout == "letter":
        a = common.us_address(rng)
        body = " ".join(body_sents) + (f"\n\n{txn}" if txn else "") + quoted
        return common.render_letter(rng, [p["full"], a["line1"], f"{a['city']}, {a['state']} {a['zip']}"],
                                    ["Card Disputes Team", "PO Box 0100", "Sampleton, OH 00011"], d,
                                    rng.choice(["To whom it may concern,", "Dear Disputes Team,", "Dear Card Services,"]),
                                    body, rng.choice(["Sincerely,", "Yours truly,", "Respectfully,"]), p["full"]), "letter"
    if layout == "call_note":
        lines = [f"Caller verified ({rng.choice(['DOB + last4', 'OTP', 'security questions'])})."]
        lines += [f"Cust says: {s}" if i == 0 else s for i, s in enumerate(body_sents)]
        if txn:
            lines.append(f"Txn confirmed with caller: {txn}")
        if quoted:
            lines.append(quoted.strip().replace("\n", " "))
        lines.append(rng.choice(["Advised 10 business days.", "Dispute form sent.", "Provisional credit discussed.", "Escalated to disputes."]))
        return common.render_call_note(rng, f"{rng.choice(common.FIRST_NAMES)} (ext {rng.randint(100, 999)})",
                                       p["full"], f"{d} {_time(rng, 7, 22)}", lines), "call_note"
    t = rng.randint(8, 20)
    m = rng.randint(0, 40)
    chat = [f"[{t:02d}:{m:02d}] Agent: Hi, thanks for contacting us. How can I help?"]
    for i, s in enumerate(body_sents):
        chat.append(f"[{t:02d}:{m + 1 + i:02d}] {p['first']}: {s}")
    if txn:
        chat.append(f"[{t:02d}:{m + 2 + len(body_sents):02d}] {p['first']}: it's this one - {txn}")
    if quoted:
        chat.append(f"[{t:02d}:{m + 3 + len(body_sents):02d}] {p['first']}: {quoted.strip()}")
    chat.append(f"[{t:02d}:{m + 4 + len(body_sents):02d}] Agent: Thanks, I'll get that logged.")
    return "CHAT TRANSCRIPT\n" + "\n".join(chat), "chat"


def _pick_merchant(rng: random.Random, story: str, kind: str, value: float | None = None) -> str:
    """A merchant whose type fits the story and, when the story states one, the amount."""
    shops = shops_for(story) or (_SHOP_NOUNS if kind == "card" else sorted(_BILLERS) + _SUBSCRIPTION)
    if value is not None:
        shops = [s for s in shops if MERCHANT_AMOUNTS[s][0] <= value <= MERCHANT_AMOUNTS[s][1]] or shops
    return f"{rng.choice(common.SURNAMES)} {rng.choice(shops)}"


def _gen_dispute(rng: random.Random, difficulty: str) -> dict:
    label = _pick(rng, "dispute")
    code = label["code"]
    last4 = common.card_last4(rng)
    layout = rng.choice(["email", "letter", "call_note", "chat"])
    spoken = layout in ("call_note", "chat")
    style = rng.choice(US_STYLES)  # one date style for the whole document
    doc_d = common.date_between(rng) + _dt.timedelta(days=45)
    # A letter always quotes the transaction; other channels do most of the time.
    with_txn = layout == "letter" or rng.random() < 0.6

    if difficulty == "missing":
        pool = _DSP_MISSING_SPOKEN if spoken else _DSP_MISSING_WRITTEN + (_DSP_MISSING_BELOW if with_txn else [])
        sents = [rng.choice(pool)]
        if rng.random() < 0.5:
            sents.append(rng.choice(["Thanks.", "It's urgent.", "I've been a customer for years."]))
        kind = rng.choice(["card", "card", "card", "ach", "transfer"])
        if "charge" in sents[0] or "card" in sents[0]:
            kind = "card"
        merchant = _pick_merchant(rng, "", kind)
        txn = _rail_line(rng, kind, merchant, last4, doc_d, style) if with_txn else None
        text, renderer = _dispute_render(rng, layout, sents, txn, "", doc_d, style, merchant)
        return _result("dispute", difficulty, text, UNKNOWN, renderer)

    c1, c2 = _two_cues(rng, label)
    if c1 != c2 and (_cue_amount(c1) is not None and _cue_amount(c2) is not None or shops_for(f"{c1} {c2}") == []
                     or _cues_clash(c1, c2) or not (_is_clause(c1) and _is_clause(c2))):
        c2 = c1  # two amounts, two shops, contradicting places, or a fragment with no subject: one cue only
    distractor = None
    quoted = ""
    kind = _line_kind(code)
    opens = _DSP_OPEN_SPOKEN if spoken else _DSP_OPEN_WRITTEN
    if kind != "card":
        opens = [o for o in opens if "charge" not in o]
    if not with_txn:
        opens = [o for o in opens if "below" not in o]
    sents = [rng.choice(opens)]
    story = f"{c1} {c2}"
    value = _cue_amount(story)
    if difficulty == "ambiguous":
        other, s = _distractor(rng, label, story, kind, True, value)
        distractor = other["code"]
        story += " " + s
        sents.append(rng.choice(_DSP_AMBIG).format(s=s, g=c1))
    elif difficulty == "adversarial":
        other, d = _distractor(rng, label, story, kind, rng.random() < 0.6, value)
        distractor = other["code"]
        if rng.random() < 0.55:
            story += " " + d
            sents.append(rng.choice(_DSP_ADV).format(d=d, g=c1, G=_cap(c1)))
        else:
            sents.append(_fmt_cues(rng, _DSP_MAIN, c1, c2))
            old_d = doc_d - _dt.timedelta(days=rng.randint(60, 240))
            pool = {"call_note": _DSP_QUOTED_SPOKEN, "chat": _DSP_QUOTED_CHAT}.get(layout, _DSP_QUOTED)
            quoted = rng.choice(pool).format(date=_date(rng, old_d, style), ref=common.case_ref(rng, "DSP"),
                                                    D=_cap(_cue(rng, other)))
    else:
        sents.append(_fmt_cues(rng, _DSP_MAIN, c1, c2))
    sents.append(rng.choice(_DSP_ASK if kind == "card" else _DSP_ASK_NONCARD))
    sents = [_cap(s) for s in sents]
    merchant = _pick_merchant(rng, story if kind in ("card", "ach") else "", kind, value)
    txn = None
    if with_txn:
        txn = _rail_line(rng, kind, merchant, last4, doc_d, style, value, story)
    text, renderer = _dispute_render(rng, layout, sents, txn, quoted, doc_d, style, merchant)
    if difficulty == "noisy":
        ocr = renderer == "letter" and rng.random() < 0.6  # only a posted letter gets scanned
        protect = [c for c in _cues(label) if _low(c) in (c1, c2)] + [c1, c2, merchant]
        text = _noise_human(rng, text, sents, protect, ocr)
        if ocr:
            renderer = "ocr"
    return _result("dispute", difficulty, text, code, renderer, distractor_code=distractor,
                   regulation=label.get("regulation"), rail=label.get("rail"))


def _distractor(rng: random.Random, label: dict, story: str, kind: str, sibling: bool,
                value: float | None) -> tuple[dict, str]:
    """A distractor label and one of its cues that names no merchant type clashing with the story."""
    for _ in range(40):
        other = _other(rng, "dispute", label, sibling=sibling)
        cues = [_low(c) for c in _cues(other)]
        rng.shuffle(cues)
        for c in cues:
            if kind not in ("card", "ach"):
                return other, c
            shops = shops_for(f"{story} {c}")
            if shops is None and value is None:
                return other, c
            pool = _SHOP_NOUNS if shops is None else shops
            if any(value is None or MERCHANT_AMOUNTS[x][0] <= value <= MERCHANT_AMOUNTS[x][1] for x in pool):
                return other, c
        sibling = False
    raise RuntimeError("no compatible distractor cue")


# ========================================================== settlement break

_SB_OPEN = [
    "Trade below has not settled on intended settlement date.",
    "Flagging a fail on the trade below.",
    "Settlement break raised for the following trade.",
    "Please see the pending settlement below.",
    "Morning team, another one stuck in the queue.",
    "Following up on the unsettled trade below.",
    "Custodian reports the instruction below as pending.",
    "Break opened during the pre-settlement match review.",
]

_SB_REASON = [
    "Reason: {c1}.",
    "Custodian says: {c1}.",
    "Per counterparty: {c1}.",
    "Root cause looks to be this: {c1}; {c2}.",
    "Status narrative: {c1}.",
    "We checked: {c1}.",
    "Investigation so far: {c2}. Cause: {c1}.",
    "Cpty ops confirm: {c1}.",
    "Agent comment - {c1}.",
    "Break reason as reported: {c1}.",
]

# Resolved issues and rebuttals quote the other cue, so they read correctly
# whether the cue is a clause or a short phrase.
_SB_AMBIG = [
    "Earlier issue (\"{s}\") resolved {date}. Still open: {g}.",
    "Earlier issue (\"{s}\") was fixed on {date}. Current blocker: {g}.",
    "First reported as \"{s}\", now cleared. Trade still pending: {g}.",
    "\"{S}\" - cleared on {date}. Remaining reason the trade is failing: {g}.",
    "Update: \"{s}\" no longer applies (fixed). Outstanding: {g}.",
    "Two issues were raised. The first (\"{s}\") was corrected on {date}; still open: {g}.",
]

_SB_ADV = [
    "Cpty confirmed the cause is not \"{d}\". Actual cause: {g}.",
    "Not a case of \"{d}\" - checked twice. {G}.",
    "Please don't code this as \"{d}\". The real issue: {g}.",
    "Initial guess was \"{d}\", but that's ruled out. Actual: {g}.",
]

_SB_QUOTED = [
    "\n\n----- Forwarded message ({date}) re trade {ref} -----\n{D}. Settled since.",
    "\n\n> {date} (other trade {ref}): {D}.",
    "\n\nFor reference, an earlier break on {ref} ({date}) was: {D} (closed).",
]

_SB_MISSING = [
    "Trade {ref} did not settle on {date}. Please investigate.",
    "Pending settlement on {ref}, no reason given yet.",
    "Can someone look at {ref}? Still unsettled as of {date}.",
    "Fail on {ref}. Waiting for custodian feedback.",
    "{ref} still showing as unmatched/pending. Reason TBC.",
    "Chasing status for {ref}; nothing back from the agent.",
]

# Settlement cycle in business days in 2026: US T+1 (since May 2024); UK and EU T+2.
_SB_CYCLE = {"USD": 1, "GBP": 2, "EUR": 2}
_SB_STYLES = {"USD": US_STYLES, "GBP": UK_STYLES, "EUR": EU_STYLES}


_SB_CASH_RE = re.compile(r"cash|amount|fund|money|payment|price|consideration|currency|nostro|accrued")
_SB_FREE = ("FOP", "DFP", "RFP")


def sb_is_cash(label: dict) -> bool:
    """A break reason about money needs a trade against payment (DVP or RVP)."""
    text = " ".join([label.get("name", ""), label.get("definition", ""), *label.get("cues", [])]).lower()
    return bool(_SB_CASH_RE.search(text))


_SB_BOND_RE = re.compile(r"accrued|coupon|nominal|bond|face amount")


def _sb_trade(rng: random.Random, cash: bool, bond: bool = False) -> dict:
    """Trade, settlement and note dates on business days in both the US and UK calendars."""
    side = rng.choice(["DVP", "RVP"] if cash else ["DVP", "RVP", "FOP", "DFP", "RFP"])
    cur = rng.choice(["USD", "EUR", "GBP"])
    td = common.business_date_between(rng, market="BOTH")
    isd = common.business_days_after(td, _SB_CYCLE[cur], "BOTH")
    doc = common.business_days_after(isd, rng.randint(0, 3), "BOTH")
    layout = rng.randint(0, 3)
    if bond:
        qty = rng.randint(1, 500) * 10_000
        value = round(qty * rng.uniform(90.0, 110.0) / 100, 2)
    else:
        qty = rng.randint(5, 900) * 100
        value = round(qty * _log_amount(rng, 10.0, 400.0), 2)
    return {
        "ref": f"TRD{rng.randint(10000000, 99999999)}",
        "isin": common.synthetic_isin(rng),
        "qty": f"{qty:,}",
        "td": td,
        "isd": isd,
        "doc": doc,
        "cur": cur,
        # Messages (MT548, sese.024) carry ISO dates; notes and emails follow the currency's
        # locale. A free-of-payment trade shows no currency, so it uses ISO or "4 May 2026",
        # and ISO only when it settles T+1 in USD, so the date style never suggests a T+2 market.
        "style": "iso" if layout >= 2 or (side in _SB_FREE and cur == "USD") else
                 rng.choice(EU_STYLES if side in _SB_FREE else _SB_STYLES[cur]),
        "layout": layout,
        "cash": common.fmt_amount(value, cur, rng.randint(0, 2)),
        "bic_a": common.synthetic_bic(rng),
        "bic_b": common.synthetic_bic(rng),
        "side": side,
        "bond": bond,
        "matching": False,
    }


def _sb_date(tr: dict, d: _dt.date) -> str:
    return common.fmt_date(d, tr["style"])


def _sb_render(rng: random.Random, desk: str, tr: dict, sents: list[str], narrative: str, quoted: str) -> tuple[str, str]:
    layout = tr["layout"]
    isd = _sb_date(tr, tr["isd"])
    tdt = _sb_date(tr, tr["td"])
    if layout == 0:
        p = common.person(rng)
        body = " ".join(sents) + "\n\n" + common.render_kv(
            [("Our ref", tr["ref"]), ("ISIN", tr["isin"]), ("Quantity", tr["qty"]), ("Trade date", tdt), ("ISD", isd)]
            + ([] if tr["side"] in _SB_FREE else [("Settlement amount", tr["cash"])]) + [("Type", tr["side"])])
        body += f"\n\n{rng.choice(['Regards,', 'Thanks,', 'Best regards,', 'Kind regards,'])}\n{p['full']}\nAsset Servicing" + quoted
        subject = rng.choice([f"Pending settlement {tr['ref']}", f"FAIL - {tr['ref']}", "Settlement status update",
                              f"RE: unsettled trade {tr['isin']}"])
        return common.render_email(rng, common.email(rng, p), f"{desk.lower().replace(' ', '-')[:20] or 'ops'}@example.com",
                                   subject, body, _sb_date(tr, tr["doc"])), "email"
    if layout == 1:
        pairs = [("Ticket", common.case_ref(rng, "BRK")), ("Desk", desk), ("Trade ref", tr["ref"]),
                 ("ISIN", tr["isin"]), ("Qty", tr["qty"]), ("Trade date", tdt), ("ISD", isd), ("Type", tr["side"])]
        if tr["side"] not in _SB_FREE:
            pairs.append(("Settlement amount", tr["cash"]))
        pairs += [("Cpty BIC", tr["bic_b"]), ("Notes", " ".join(sents))]
        out = "OPS BREAK NOTE\n" + common.render_kv(pairs)
        return out + (quoted.replace("\n\n", "\n") if quoted else ""), "form"
    if layout == 2:
        reas = narrative.upper() if narrative else ""
        # The reason qualifier matches the status: unmatched at matching, else pending or failing.
        status, qual = ("MTCH//NMAT", "NMAT") if tr["matching"] else (lambda q: (f"SETT//{q}", q))(
            rng.choice(["PEND", "PENF"]))
        lines = [":16R:GENL", f":20C::SEME//{tr['ref']}", ":23G:INST", ":16S:GENL", ":16R:STAT",
                 f":25D::{status}", ":16R:REAS", f":24B::{qual}//NARR"]
        if reas:
            lines.append(f":70D::REAS//{reas[:200]}")
        lines += [":16S:REAS", ":16S:STAT", ":16R:SETTRAN", f":35B:ISIN {tr['isin']}",
                  f":36B::SETT//{'FAMT' if tr['bond'] else 'UNIT'}/{tr['qty'].replace(',', '')},",
                  f":98A::TRAD//{tr['td'].strftime('%Y%m%d')}",
                  f":98A::SETT//{tr['isd'].strftime('%Y%m%d')}", f":95P::DEAG//{tr['bic_b']}", ":16S:SETTRAN"]
        head = rng.choice(["MT548 settlement status (excerpt)", "Custodian MT548 received:", "{1:F01" + tr["bic_a"][:8] + "} MT548"])
        extra = " ".join(s for s in sents if s and s.upper() != reas)
        out = head + "\n" + "\n".join(lines)
        if extra:
            out += f"\nOps comment: {extra}"
        return out + quoted, "swift"
    reas = narrative
    xml = ["<SctiesSttlmTxStsAdvc>", f"  <TxId><AcctOwnrTxId>{tr['ref']}</AcctOwnrTxId></TxId>",
           f"  <FinInstrmId><ISIN>{tr['isin']}</ISIN></FinInstrmId>",
           f"  <SttlmSts><Pdg><Rsn><Cd><Prtry>NARR</Prtry></Cd>"
           + (f"<AddtlRsnInf>{reas[:200]}</AddtlRsnInf>" if reas else "") + "</Rsn></Pdg></SttlmSts>",
           f"  <TradDt>{tr['td'].isoformat()}</TradDt>",
           f"  <IntndSttlmDt>{tr['isd'].isoformat()}</IntndSttlmDt>", "</SctiesSttlmTxStsAdvc>"]
    out = rng.choice(["sese.024 status advice (excerpt)", "Received sese.024:", "ISO 20022 status advice"]) + "\n" + "\n".join(xml)
    extra = " ".join(s for s in sents if s and s != reas)
    if extra:
        out += f"\nAnalyst: {extra}"
    return out + quoted, "swift"


def _sb_other(rng: random.Random, tr: dict, label: dict, sibling: bool) -> dict:
    """A distractor reason; a free-of-payment trade never mentions a money break."""
    other = _other(rng, "settlement_break", label, sibling=sibling)
    while tr["side"] in _SB_FREE and sb_is_cash(other):
        other = _other(rng, "settlement_break", label, sibling=False)
    return other


def _gen_settlement(rng: random.Random, difficulty: str) -> dict:
    label = _pick(rng, "settlement_break")
    code = label["code"]
    text_all = " ".join([label.get("name", ""), label.get("definition", ""), *label.get("cues", [])]).lower()
    tr = _sb_trade(rng, difficulty != "missing" and sb_is_cash(label), bool(_SB_BOND_RE.search(text_all)))
    tr["matching"] = label["code"] in ("SBR-CPM-01", "SBR-CPM-04", "SBR-SSI-04")  # breaks found at matching

    if difficulty == "missing":
        desk = rng.choice(_labels("settlement_break")).get("typical_desk", "Settlements")
        msg = rng.choice(_SB_MISSING).format(ref=tr["ref"], date=_sb_date(tr, tr["isd"]))
        narrative = rng.choice(["", "NO REASON PROVIDED", "SEE PREVIOUS", "STATUS PENDING", ""])
        text, renderer = _sb_render(rng, desk, tr, [rng.choice(_SB_OPEN), msg], narrative, "")
        return _result("settlement_break", difficulty, text, UNKNOWN, renderer)

    desk = label.get("typical_desk") or "Settlements"
    c1, c2 = _two_cues(rng, label)
    distractor = None
    quoted = ""
    if difficulty == "ambiguous":
        other = _sb_other(rng, tr, label, True)
        distractor = other["code"]
        s = _cue(rng, other)
        # The earlier issue was fixed between the trade date and the note.
        days = [tr["td"] + _dt.timedelta(days=i) for i in range((tr["doc"] - tr["td"]).days + 1)]
        fixed_d = rng.choice([d for d in days if common.is_business_day(d, "BOTH")])
        narrative = rng.choice(_SB_AMBIG).format(s=s, S=_cap(s), g=c1, date=_sb_date(tr, fixed_d))
    elif difficulty == "adversarial":
        other = _sb_other(rng, tr, label, rng.random() < 0.6)
        distractor = other["code"]
        if rng.random() < 0.5:
            narrative = rng.choice(_SB_ADV).format(d=_cue(rng, other), g=c1, G=_cap(c1))
        else:
            narrative = _fmt_cues(rng, _SB_REASON, c1, c2)
            old_d = common.next_business_day(tr["td"] - _dt.timedelta(days=rng.randint(7, 45)), "BOTH")
            quoted = rng.choice(_SB_QUOTED).format(date=_sb_date(tr, old_d), ref=f"TRD{rng.randint(10000000, 99999999)}",
                                                   D=_cap(_cue(rng, other)))
    else:
        narrative = _fmt_cues(rng, _SB_REASON, c1, c2)
    narrative = _cap(narrative)
    sents = [rng.choice(_SB_OPEN), narrative]
    if rng.random() < 0.4:
        sents.append(rng.choice(["Pls advise.", "Escalating if not fixed by EOD.", "Chasing cpty.",
                                 "Will update the ticket.", "Penalty clock running (CSDR).", "Next check 14:00."]))
    text, renderer = _sb_render(rng, desk, tr, sents, narrative, quoted)
    if difficulty == "noisy":
        ocr = renderer == "form" and rng.random() < 0.6  # a printed break note can be scanned; messages cannot
        protect = [c for c in _cues(label) if _low(c) in (c1, c2)] + [c1, c2, c1.upper(), c2.upper()]
        text = _noise_human(rng, text, sents, protect, ocr)
        if ocr:
            renderer = "ocr"
    return _result("settlement_break", difficulty, text, code, renderer, distractor_code=distractor,
                   typical_desk=label.get("typical_desk"))


# ================================================================ interface

_GEN = {"mcc": _gen_mcc, "dispute": _gen_dispute, "settlement_break": _gen_settlement}


def generate_one(rng: random.Random, subtask: str, difficulty: str) -> dict:
    """Return {"input": str, "target": dict, "renderer": str, "meta": dict}."""
    if subtask not in _GEN:
        raise ValueError(f"unknown subtask {subtask!r}")
    if difficulty not in common.DIFFICULTIES:
        raise ValueError(f"unknown difficulty {difficulty!r}")
    return _GEN[subtask](rng, difficulty)


def realistic() -> list[dict]:
    """Twenty agent-written stand-ins (not human gold), from realistic/a-code.jsonl."""
    return common.read_jsonl(common.REALISTIC_DIR / f"{PACK}.jsonl")


# ============================================================ realism checks

_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December")
_DATE_RES = {
    "iso": re.compile(r"(?<![\d-])(\d{4})-(\d{2})-(\d{2})(?![\d-])"),
    "slash": re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})(?![\d/])"),
    "long": re.compile(r"\b(" + "|".join(_MONTHS) + r") (\d{1,2}), (\d{4})\b", re.IGNORECASE),
    "short": re.compile(r"(?<![\d,])\b(\d{1,2}) (" + "|".join(m[:3] for m in _MONTHS) + r")[a-z]* (\d{4})\b",
                        re.IGNORECASE),
}
_MACHINE_DATE_RES = [re.compile(r"//(\d{8})(?!\d)"), re.compile(r"<\w*Dt>(\d{4}-\d{2}-\d{2})</")]
_AMOUNT_RES = [re.compile(r"(?:\$|\bUSD |\bUSD|\bGBP ?|\bEUR ?|£|€)\s?(\d[\d,]*(?:\.\d+)?)"),
               re.compile(r"(?<![\d,.])(\d[\d,]*\.\d{2}) (?:USD|GBP|EUR)\b")]
_WELL_FORMED_AMOUNT = re.compile(r"^(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{2})?$")

_SPOKEN_BAD = re.compile(r"\b(?:I am|I'm|am) writing\b|\bwrite to you\b|\battach(?:ed|ment)\b|\benclos(?:ed|ure)\b"
                         r"|\bbelow\b", re.IGNORECASE)
_WRITTEN_BAD = re.compile(r"\bCaller\b|\bCust says\b|\bcaller reports\b")
_UK_IN_US = re.compile(r"\b(?:colour|cheque|petrol|nicked|flatmate|sort code|unauthorised|authorisation|recognise|"
                       r"categorised|neighbourhood|favour|programme|centre|theatre|licence|jewellery|tyres?|"
                       r"lettings|estate agents?|car park|hire|ltd|chemist|off-licence|newsagent|solicitors|"
                       r"panel beaters?|caravan|doctors surgery|package holidays?|cruise holidays|"
                       r"holiday (?:planners|tours|direct|ownership|property)|"
                       r"Yours faithfully)\b|^Cheers,", re.IGNORECASE | re.MULTILINE)
_QUOTED_RES = [re.compile(r"> On .*? I wrote about a different payment:.*?\(that case was closed\)", re.DOTALL),
               re.compile(r"-----Original message[^\n]*-----\s*[^\n]*"),
               re.compile(r"PS: my older complaint from .*?That one is settled\.", re.DOTALL),
               re.compile(r"Caller mentioned an older case from .*?Not part of this dispute\.", re.DOTALL),
               re.compile(r"Caller also referred to a closed case .*?that one is settled\.", re.DOTALL),
               re.compile(r"I had a different case on .*?not what I am asking about\.", re.DOTALL)]
_MERCHANT_RE = re.compile(r"\b(?:" + "|".join(re.escape(s) for s in common.SURNAMES) + r") ("
                          + "|".join(re.escape(n) for n in sorted(MERCHANT_AMOUNTS, key=len, reverse=True)) + r")\b",
                          re.IGNORECASE)
_RENDERER_RES = {
    "call_note": re.compile(r"^(?:\[[^\]]*\]\n)?CALL NOTE", re.IGNORECASE),
    "chat": re.compile(r"^(?:\[[^\]]*\]\n)?CHAT TRANSCRIPT|^\[\d\d:\d\d\] Agent:", re.IGNORECASE | re.MULTILINE),
    "email": re.compile(r"^From: .*\n(?:.*\n)*?Subject: ", re.IGNORECASE | re.MULTILINE),
    "letter": re.compile(r"^(?:Dear |To whom)", re.IGNORECASE | re.MULTILINE),
    "table": re.compile(r"^-+\+-|\||\bstatement\b|\bstmt\b", re.IGNORECASE | re.MULTILINE),
    "auth_log": re.compile(r"\bAUTH", re.IGNORECASE),
    "swift": re.compile(r"^:\d\d[A-Z]?:|^\s*<\w+>", re.IGNORECASE | re.MULTILINE),
    "form": re.compile(r"\b(?:FORM|NOTE|Ticket|Application ID|Trade ref|DBA)\b", re.IGNORECASE),
}


_US_STATES = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM "
                 "NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split())


def _fixed_spans(text: str) -> list[str]:
    """Dates and amounts in a document, so noise never turns them into other valid values."""
    spans = []
    for rx in [*_DATE_RES.values(), *_MACHINE_DATE_RES]:
        spans += [m.group(0) for m in rx.finditer(text)]
    for rx in _AMOUNT_RES:
        spans += [x for m in rx.finditer(text) for x in (m.group(0), m.group(1))]
    spans += [c for c in ("USD", "GBP", "EUR") if c in text]
    return spans


def _parse_date(kind: str, m: re.Match, locale: str) -> _dt.date | None:
    try:
        if kind == "iso":
            return _dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if kind == "slash":
            a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            return _dt.date(y, b, a) if locale == "UK" else _dt.date(y, a, b)
        if kind == "long":
            return _dt.date(int(m.group(3)), [x.lower() for x in _MONTHS].index(m.group(1).lower()) + 1, int(m.group(2)))
        mon = [x[:3].lower() for x in _MONTHS].index(m.group(2)[:3].lower()) + 1
        return _dt.date(int(m.group(3)), mon, int(m.group(1)))
    except ValueError:
        return None


def _labelled_date(text: str, label: str, locale: str) -> _dt.date | None:
    m = re.search(r"\b" + label + r"\s*[:=]?\s*", text)
    if not m:
        return None
    for kind, rx in _DATE_RES.items():
        dm = rx.match(text, m.end())
        if dm:
            return _parse_date(kind, dm, locale)
    return None


def _amounts(text: str) -> list[float]:
    out = []
    for rx in _AMOUNT_RES:
        for m in rx.finditer(text):
            if _WELL_FORMED_AMOUNT.match(m.group(1)):
                out.append(float(m.group(1).replace(",", "")))
    return out


def check_item(subtask: str, text: str, target: dict, meta: dict) -> list[str]:
    """Plausibility and gold-consistency problems in one built item (empty list when it is fine)."""
    if subtask not in TAXONOMY:
        return [f"unknown subtask {subtask!r}"]
    problems: list[str] = []
    codes = {lab["code"] for lab in _labels(subtask)}
    gold = target.get("code") if isinstance(target, dict) else None
    if gold != UNKNOWN and gold not in codes:
        problems.append(f"gold code {gold!r} is not in {TAXONOMY[subtask]}")
    if meta.get("workflow") != WORKFLOW[subtask]:
        problems.append(f"workflow {meta.get('workflow')!r} should be {WORKFLOW[subtask]}")
    linked = meta.get("linked_codes") or {}
    if linked.get(LINK_KEY[subtask]) != gold:
        problems.append(f"linked_codes.{LINK_KEY[subtask]} does not equal the gold code")
    for sub, key in LINK_KEY.items():
        if key in linked and linked[key] != UNKNOWN and linked[key] not in {lab["code"] for lab in _labels(sub)}:
            problems.append(f"linked code {key}={linked[key]!r} is not in {TAXONOMY[sub]}")
    dc = meta.get("distractor_code")
    if dc is not None and (dc not in codes or dc == gold):
        problems.append(f"distractor code {dc!r} is not a different label of the taxonomy")
    if re.search(r"\{[a-zA-Z_]\w*\}", text):
        problems.append("unfilled template field")

    low = text.lower()
    first_line = text.lstrip().split("\n", 1)[0]
    renderer = meta.get("renderer")
    if renderer in _RENDERER_RES and not _RENDERER_RES[renderer].search(text):
        problems.append(f"text does not look like renderer {renderer!r}")
    spoken = first_line.upper().startswith(("CALL NOTE", "CHAT TRANSCRIPT")) or renderer in ("call_note", "chat")
    written = first_line.upper().startswith("FROM: ") or renderer in ("email", "letter")
    if spoken and _SPOKEN_BAD.search(text):
        problems.append(f"spoken channel uses written wording: {_SPOKEN_BAD.search(text).group(0)!r}")
    if written and _WRITTEN_BAD.search(text):
        problems.append(f"written channel uses call-note wording: {_WRITTEN_BAD.search(text).group(0)!r}")

    # Locale: currency, date order, spelling and sign-offs never mix in one document.
    # Currency comes from amounts, not from words such as "the USD leg".
    uk = bool("£" in text or re.search(r"\bGBP ?\d|\d GBP\b|\bZZ99\b", text)
              or any(t.lower() in low for t in common.TOWNS_UK))
    usd = bool("$" in text or re.search(r"\bUSD ?\d|\d USD\b", text))
    if subtask in ("mcc", "dispute"):
        locale = "UK" if uk else "US"
    else:
        locale = "UK" if uk else "US" if usd else "EU"
    if uk and usd:
        problems.append("document mixes UK markers or GBP with USD")
    if locale == "US" and _UK_IN_US.search(text):
        problems.append(f"US document uses UK wording: {_UK_IN_US.search(text).group(0)!r}")

    human = "\n".join(ln for ln in text.split("\n") if not re.match(r"\s*<|:\d\d[A-Z]?:", ln))
    found: list[tuple[int, str, _dt.date]] = []
    for kind, rx in _DATE_RES.items():
        for m in rx.finditer(human):
            d = _parse_date(kind, m, locale)
            if d is None:
                problems.append(f"impossible {locale} date {m.group(0)!r}")
                continue
            found.append((m.start(), kind, d))
    allowed = {"US": {"iso", "slash", "long"}, "UK": {"iso", "slash", "short"}, "EU": {"iso", "short"}}[locale]
    for _, kind, _d in found:
        if kind not in allowed:
            problems.append(f"{kind} date style in a {locale} document")
            break
    if len({kind for _, kind, _d in found}) > 1:
        problems.append("more than one date style in one document")
    found.sort()
    if found and (first_line.upper().startswith(("FROM: ", "CALL NOTE")) or renderer == "letter"):
        head = found[0][2]
        if any(d > head for _, _, d in found[1:]):
            problems.append("a date in the document is later than the document date")

    # Town and state agree, and an MCC item names one place only.
    towns = [t for t, _s in common.TOWNS_US if t.lower() in low]
    for town, state in common.TOWNS_US:
        for m in re.finditer(re.escape(town) + r",?\s+([A-Z]{2})\b", text, re.IGNORECASE):
            if m.group(1).upper() != state and m.group(1).upper() in _US_STATES:
                problems.append(f"{town} is in {state}, not {m.group(1)}")
    if subtask == "mcc" and len(towns) > 1:
        problems.append(f"descriptor and location name different towns: {towns}")

    amounts = _amounts(text)
    if subtask == "mcc":
        lo, hi = mcc_amount_range(gold or UNKNOWN)
        bad = [a for a in amounts if not lo * 0.99 <= a <= hi * 1.01]
        if bad:
            problems.append(f"amount {bad[0]:,.2f} out of range {lo:,.2f}-{hi:,.2f} for MCC {gold}")
    elif subtask == "dispute":
        story = text
        for rx in _QUOTED_RES:
            story = rx.sub(" ", story)
        m = _MERCHANT_RE.search(story)
        noun = None
        if m:
            noun = next(n for n in MERCHANT_AMOUNTS if n.lower() == m.group(1).lower())
        lo, hi = MERCHANT_AMOUNTS[noun] if noun else (1.0, 10000.0)
        bad = [a for a in _amounts(story) if not lo * 0.99 <= a <= hi * 1.01]
        if bad:
            problems.append(f"amount {bad[0]:,.2f} out of range {lo:,.2f}-{hi:,.2f} for merchant type {noun}")
        shops = shops_for(story)
        if noun in _SHOPS and shops is not None and noun not in shops:
            problems.append(f"the narrative names goods or services a {noun} merchant does not sell")
        if m:
            sur = m.group(0).split(" ", 1)[0]
            first = "|".join(common.FIRST_NAMES)
            if re.search(r"\b(?:" + first + r") " + re.escape(sur) + r"\b", story, re.IGNORECASE):
                problems.append("the merchant shares the customer's surname")
    else:
        bad = [a for a in amounts if not 1000 <= a <= 50_000_000]
        if bad:
            problems.append(f"settlement amount {bad[0]:,.2f} out of range")
        side = re.search(r"\bType\s*[:=]\s*(DVP|RVP|FOP|DFP|RFP)\b", text)
        if side and side.group(1) in _SB_FREE:
            if amounts:
                problems.append("a free-of-payment trade shows a settlement amount")
            if gold != UNKNOWN and sb_is_cash(next(lab for lab in _labels(subtask) if lab["code"] == gold)):
                problems.append("a free-of-payment trade cannot have a money break")
        cycle = {"US": 1, "UK": 2, "EU": 2}[locale]
        market = {"US": "US", "UK": "UK"}.get(locale, "BOTH")
        td = _labelled_date(text, "Trade date", locale)
        isd = _labelled_date(text, "ISD", locale)
        for rx_td, rx_sd in ((r":98A::TRAD//(\d{8})", r":98A::SETT//(\d{8})"),
                             (r"<TradDt>(\d{4}-\d{2}-\d{2})<", r"<IntndSttlmDt>(\d{4}-\d{2}-\d{2})<")):
            for name, rx in (("td", rx_td), ("isd", rx_sd)):
                mm = re.search(rx, text)
                if mm:
                    raw = mm.group(1).replace("-", "")
                    try:
                        d = _dt.date(int(raw[:4]), int(raw[4:6]), int(raw[6:]))
                    except ValueError:
                        problems.append(f"impossible date {mm.group(0)!r}")
                        continue
                    if name == "td":
                        td = d
                    else:
                        isd = d
        for name, d in (("trade date", td), ("settlement date", isd)):
            if d is not None and not common.is_business_day(d, market):
                problems.append(f"{name} {d.isoformat()} is not a {market} business day")
        if td is not None and isd is not None and isd < td:
            problems.append("settlement date is before the trade date")
        if (td is not None and isd is not None and (usd or uk) and not (side and side.group(1) in _SB_FREE)
                and isd != common.business_days_after(td, cycle, "BOTH")):
            problems.append(f"settlement date is not T+{cycle} for a {locale} trade")
    return problems
