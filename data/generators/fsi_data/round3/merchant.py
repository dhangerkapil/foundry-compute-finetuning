"""Round-3 card descriptors (a-extract) and merchant onboarding packets coded to an MCC (a-code).

ROUND3-SPEC section 1b:
- descriptor: keep the single-descriptor format and schema; add realistic variants
  (payment-facilitator and marketplace prefixes, truncated names, phone or URL in the
  city field, mixed token order, foreign-currency lines).
- mcc: a merchant onboarding packet of 2 to 3 documents (application summary, a website
  or catalogue excerpt, 3 to 8 sample transaction descriptors), one label: the MCC that
  most accurately describes the primary business (Visa Merchant Data Standards Manual).
  10 to 15% are mixed-business merchants whose primary business must be inferred.
"""
from __future__ import annotations

import datetime as _dt
import math
import random
import re

from .. import UNKNOWN
from .. import common
from ..packs import a_code as AC
from ..packs import a_extract as AX
from .packet import Doc, assemble, phone_for_state, scanned, split_documents

WORKFLOW = "3A"

# ================================================================ descriptor

# Invented facilitator and marketplace prefixes. The round-1 five, plus marketplace
# sub-merchant prefixes, all fictional.
_PAYFAC = ["SP", "TST", "PAYFAC", "XPY", "MPAY", "PFX", "QPAY"]
_MARKETPLACE = ["MKTPL", "SHOPHUB", "BAZR"]

# Foreign merchants: alpha-2, alpha-3, currency, invented towns.
_FOREIGN = [
    ("FR", "FRA", "EUR", ["Exempleville", "Demonville"]),
    ("DE", "DEU", "EUR", ["Beispielstadt", "Musterdorf"]),
    ("ES", "ESP", "EUR", ["Ejemplar", "Muestrales"]),
    ("IT", "ITA", "EUR", ["Esempiano", "Campionello"]),
    ("NL", "NLD", "EUR", ["Voorbeeldam", "Proefwijk"]),
    ("IE", "IRL", "EUR", ["Sampleford", "Testmore"]),
    ("CH", "CHE", "CHF", ["Beispielberg", "Musterwil"]),
    ("JP", "JPN", "JPY", ["Reiwamachi", "Shirabeshi"]),
    ("GB", "GBR", "GBP", None),
]
_FX_RATE = {"EUR": (1.02, 1.16), "CHF": (1.05, 1.22), "JPY": (0.0062, 0.0074), "GBP": (1.21, 1.36)}
_NAME_FIELD = (22, 25)   # merchant name field width on a clearing record
_NAME_MAX, _CITY_MAX = 25, 13   # name field (prefix included) and city field on a clearing record
# Words merchants shorten so the name fits the 25-character field (review round 18,
# a-extract-r3train-0594: names and cities longer than the fixed widths).
_ABBREV = {"Services": "Svcs", "Service": "Svc", "Supplies": "Sups", "Supply": "Sply", "Institute": "Inst",
           "College": "Coll", "Company": "Co", "Center": "Ctr", "Centre": "Ctr", "International": "Intl",
           "Associates": "Assoc", "Association": "Assn", "Equipment": "Equip", "Management": "Mgmt",
           "Restaurant": "Rest", "Hardware": "Hdwr", "Furniture": "Furn", "Appliances": "Appl",
           "Accessories": "Acc", "Department": "Dept", "Professional": "Prof", "Laboratories": "Labs",
           "Laboratory": "Lab", "Insurance": "Ins", "Medical": "Med", "Electronics": "Elec",
           "Entertainment": "Ent", "Construction": "Constr", "Distribution": "Dist", "Products": "Prods",
           "Contractors": "Contr", "Contractor": "Contr", "Building": "Bldg", "Research": "Rsch",
           "Coverings": "Cvrgs", "Activities": "Actv", "Vocational": "Voc", "Inspection": "Insp",
           "Amusement": "Amuse", "Transportation": "Transp", "Maintenance": "Maint", "Repairs": "Rpr",
           "Repair": "Rpr", "Rentals": "Rntl", "Rental": "Rntl", "Fashion": "Fash", "Clothing": "Cloth",
           "Store": "Str", "Stores": "Strs", "Shop": "Shp", "Foundations": "Fdns", "Foundation": "Fdn"}
# Typical card amounts (USD) where the round-2 block range is far too wide for the trade
# (review round 18, a-extract-r3train-0594: 786.77 at an in-store movie rental).
_TICKET = {"4111": (2, 40), "4112": (20, 400), "4121": (8, 120), "4131": (5, 150), "4215": (8, 300),
           "4225": (30, 400), "4411": (300, 6000), "4457": (40, 1500), "4468": (20, 1500), "4582": (10, 1500),
           "4722": (50, 5000), "4784": (1, 40), "4789": (10, 500), "4814": (20, 300), "4816": (5, 200),
           "4821": (5, 100), "4829": (20, 2000), "4899": (20, 300), "4900": (30, 600), "5411": (5, 300),
           "5422": (10, 400), "5441": (2, 60), "5451": (2, 60), "5462": (3, 120), "5499": (3, 150),
           "5541": (10, 150), "5811": (100, 3000), "5812": (8, 300), "5813": (6, 250), "5814": (3, 60),
           "5912": (3, 200), "5921": (8, 300), "5993": (3, 150), "5994": (1, 40), "6051": (20, 1000),
           "6300": (30, 2000), "6513": (400, 4000), "7012": (100, 3000), "7032": (50, 2000), "7033": (20, 400),
           "7210": (5, 150), "7211": (3, 80), "7216": (6, 150), "7217": (80, 600), "7221": (25, 800),
           "7230": (15, 300), "7251": (8, 120), "7261": (500, 9000), "7273": (15, 150), "7276": (50, 900),
           "7297": (40, 250), "7298": (40, 600), "7333": (100, 3000), "7338": (2, 300), "7342": (60, 600),
           "7349": (60, 800), "7523": (2, 60), "7531": (150, 5000), "7534": (50, 1200), "7535": (150, 4000),
           "7538": (40, 2500), "7542": (5, 60), "7549": (60, 400), "7832": (8, 120), "7841": (2, 40),
           "7911": (10, 300), "7922": (20, 600), "7929": (100, 3000), "7932": (5, 100), "7933": (5, 150),
           "7941": (10, 400), "7991": (10, 300), "7992": (15, 400), "7993": (2, 80), "7994": (2, 80),
           "7995": (5, 500), "7996": (15, 500), "7997": (25, 1200), "7998": (10, 200), "7999": (5, 500),
           "8220": (100, 5000), "8241": (50, 2000), "8244": (100, 5000), "8249": (100, 5000),
           "8351": (40, 1500), "8398": (5, 1000), "8641": (10, 500), "8661": (5, 500)}


def _ticket_range(code: str) -> tuple[float, float]:
    lo, hi = _TICKET.get(code, AX._mcc_range(code))
    return float(lo), float(hi)


def _fit_name(name: str, lead: int) -> str:
    """Shorten words, last first, until the prefix and name fit the name field."""
    words = name.split(" ")
    for i in range(len(words) - 1, 0, -1):
        if lead + len(" ".join(words)) <= _NAME_MAX:
            break
        words[i] = _ABBREV.get(words[i], words[i])
    return " ".join(words)


def _title(s: str) -> str:
    return " ".join(w.capitalize() for w in s.split())


def _phone_gold(rng: random.Random) -> str:
    return common.phone_us(rng).replace("(", "").replace(") ", "-")


def _rule_channel(line: str, has_store: bool, has_loc: bool) -> str:
    up = line.upper()
    if any(w in up for w in ("RECURRING", "SUBSCR", "MEMBERSHIP")):
        return "recurring"
    if ".EXAMPLE" in up or "EXAMPLE.COM/" in up or "WWW" in up or "ONLINE" in up:
        return "online"
    if has_store or has_loc:
        return "in_store"
    return UNKNOWN


def _descriptor(rng: random.Random) -> dict:
    pool = AX._mcc_pool()
    atm_labs = [lab for lab in AX._labels("irs_mcc") if str(lab.get("code")) == "6011"]
    dtype = common.weighted(rng, {"direct": 0.45, "aggregated": 0.43, "atm": 0.12})
    # Variant draws are made before and independently of the gold class.
    layout = common.weighted(rng, {"form": 0.5, "table": 0.5})
    ops: list[str] = []
    for op, p in (("fx_line", 0.2), ("truncated", 0.25), ("mixed_order", 0.3), ("auth_ref", 0.15),
                  ("ocr", 0.2), ("head_office", 0.1), ("missing_location", 0.03)):
        if rng.random() < p:
            ops.append(op)
    if layout == "table" and rng.random() < 0.4:
        ops.append("statement_rows")
    foreign = None
    if "fx_line" in ops:
        foreign = rng.choice(_FOREIGN)

    if dtype == "atm":
        lab = atm_labs[0]
        name = f"{rng.choice(common.SURNAMES)} {rng.choice(['Savings Bank', 'Credit Union', 'Trust'])}"
        channel = "in_store"
    else:
        channel = common.weighted(rng, {"in_store": 0.5, "online": 0.3, "recurring": 0.2})
        uk = foreign is not None and foreign[0] == "GB"
        labs = [x for x in pool if str(x.get("code")) != "6011" and AX._channel_fits(str(x["code"]), channel)] or pool
        fitting = [x for x in labs if any(AX._stem_fits(str(st), uk) for st in x["name_stems"])] or labs
        lab = rng.choice(fitting)
        stems = sorted(str(st) for st in lab["name_stems"])
        stem = _title(str(rng.choice([st for st in stems if AX._stem_fits(st, uk)] or stems)).replace("_", " "))
        name = f"{rng.choice(common.SURNAMES)} {stem}"
    code = str(lab["code"])
    agg = "none"
    prefix_kind = "none"
    if dtype == "aggregated":
        prefix_kind = "marketplace" if rng.random() < 0.3 else "payfac"
        aggs = _MARKETPLACE if prefix_kind == "marketplace" else AX._aggregators_for(code) + ["PFX", "QPAY"]
        agg = rng.choice(sorted(set(aggs)))

    # Location
    if foreign is not None:
        a2, a3, fx_ccy, towns = foreign
        if a2 == "GB":
            city, state, country = rng.choice(common.TOWNS_UK), UNKNOWN, "GB"
            ctoken = rng.choice(["GBR", "GB", "UK"])
        else:
            city, state, country = rng.choice(towns), UNKNOWN, a2
            ctoken = rng.choice([a2, a3, a3])
        city = city[:_CITY_MAX].rstrip()
        loc = f"{city.upper()} {ctoken}"
    else:
        fx_ccy = None
        city, state = rng.choice(common.TOWNS_US)
        city = city[:_CITY_MAX].rstrip()   # the city field holds 13 characters
        country = "US"
        loc = f"{city.upper()} {state}"

    chain = dtype == "direct" and AX._in(code, AX._STORE_CHAINS)
    store = (f"{rng.randint(1, 9999):0{rng.choice([3, 4])}d}"
             if (channel == "in_store" and chain and rng.random() < 0.75) or dtype == "atm" else UNKNOWN)
    phone = url = UNKNOWN
    show_loc = True
    phone_in_city = False
    if channel == "online":
        if rng.random() < 0.5:
            url = rng.choice([f"{AX._slug(name)}.example", f"example.com/{AX._slug(name)}"])
        else:
            phone = _phone_gold(rng)
            # Card-not-present records often carry the service phone in the city field.
            phone_in_city = foreign is None and rng.random() < 0.5
        if not phone_in_city and rng.random() < 0.4:
            show_loc = False
    elif channel == "recurring":
        phone = _phone_gold(rng)
        phone_in_city = foreign is None and rng.random() < 0.5
        if rng.random() < 0.4:
            url = f"{AX._slug(name)}.example"
    if phone_in_city:
        loc = f"{rng.choice([phone, phone.replace('-', '')])} {state}"
        city = UNKNOWN

    name_only = False
    if "missing_location" in ops and dtype != "atm":
        if rng.random() < 0.5:
            name_only = True
        show_loc = False
    elif "missing_location" in ops:
        show_loc = False
    if not show_loc:
        city = state = country = UNKNOWN
        phone_in_city = False
    if name_only:
        phone = url = store = UNKNOWN

    # Merchant segment. The prefix and name share the 25-character name field, so long
    # names are shortened the way merchants register them, and cut at the field width if
    # still too long; the variant below cuts some names to a narrower field.
    two_prefix = dtype == "aggregated" and rng.random() < 0.15
    pre = ""
    if dtype != "atm":
        sep = rng.choice(["*", "*", " *"])
        pre = f"{agg}{sep}" if agg != "none" else ""
        if two_prefix:
            other = rng.choice([a for a in _PAYFAC if a != agg])
            pre = f"{agg}*{other}*"
    name = _fit_name(name, len(pre))
    if len(pre) + len(name) > _NAME_MAX:
        name = name[:_NAME_MAX - len(pre)].rstrip(" -&")
    up = name.upper()
    merchant_seg = f"ATM WITHDRAWAL {up}" if dtype == "atm" else f"{pre}{up}"
    shown_name = name
    if "truncated" in ops:
        width = rng.randint(*_NAME_FIELD)
        lead = len(merchant_seg) - len(up)
        keep = width - lead
        if 4 <= keep < len(up):
            cut = up[:keep].rstrip()
            if not cut.endswith(" ") and len(cut) >= 4:
                merchant_seg = merchant_seg[:lead] + cut
                shown_name = name[:len(cut)].rstrip()
        else:
            ops.remove("truncated")
    toks: list[str] = []
    if store != UNKNOWN:
        toks.append(f"#{store}" if dtype == "atm" else rng.choice([f"#{store}", f"STORE {store}"]))
    rec_word = None
    if channel == "recurring" and not name_only:
        rec_word = rng.choice(["RECURRING", "SUBSCR", "MEMBERSHIP"])
        toks.append(rec_word)
    if url != UNKNOWN:
        toks.append(url.upper() if rng.random() < 0.5 else url)
    if phone != UNKNOWN and not phone_in_city:
        toks.append(rng.choice([phone, phone.replace("-", "")]))
    if channel == "online" and url == UNKNOWN and not name_only:
        toks.append("ONLINE")
    ref_tok = None
    if "auth_ref" in ops:
        ref_tok = rng.choice([f"AUTH {rng.randint(100000, 999999)}", f"REF {rng.randint(10 ** 7, 10 ** 8 - 1)}",
                              f"TRACE {rng.randint(10 ** 9, 10 ** 10 - 1)}"])
        toks.append(ref_tok)
    if show_loc:
        if "mixed_order" in ops and toks:
            toks.insert(rng.randint(0, len(toks) - 1), loc)
        else:
            toks.append(loc)
    elif "mixed_order" in ops and len(toks) > 1:
        rng.shuffle(toks)
    elif "mixed_order" in ops:
        ops.remove("mixed_order")
    line = " ".join([merchant_seg, *toks])

    protect = [x for x in (merchant_seg, up, store, phone, phone.replace("-", ""), url, url.upper(), loc,
                           f"#{store}", f"STORE {store}", "ATM WITHDRAWAL", rec_word, "ONLINE", ref_tok,
                           city.upper() if city != UNKNOWN else None) if x and x != UNKNOWN]
    if "ocr" in ops:
        noisy = scanned(rng, line, protect, rate=0.02)
        if noisy.startswith("[") and "]\n" in noisy:   # drop a scan marker: one line has no page header
            noisy = noisy.split("]\n", 1)[1]
        line = noisy.replace("\n", " ")

    has_store = store != UNKNOWN
    has_loc = show_loc and (city != UNKNOWN or country != UNKNOWN)
    gold_channel = _rule_channel(line, has_store, has_loc) if not name_only else UNKNOWN
    if dtype == "atm":
        gold_channel = "in_store"
    gold = {"merchant_name": shown_name, "aggregator": agg, "city": city, "state": state, "country": country,
            "phone": phone, "url": url, "store_number": store, "channel": gold_channel, "descriptor_type": dtype}

    when = common.date_between(rng, days=280)
    if dtype == "atm":
        amt = float(rng.choice([20, 40, 60, 80, 100, 120, 200, 300]))
    else:
        lo, hi = _ticket_range(code)
        amt = AC._log_amount(rng, lo, hi)   # small tickets as common as large ones
    ds = rng.choice(["us", "iso", "short"])
    fx_note = None
    if fx_ccy is not None:
        rate = round(rng.uniform(*_FX_RATE[fx_ccy]), 5)
        local = round(amt / rate, 0 if fx_ccy == "JPY" else 2)
        local_s = f"{local:,.0f}" if fx_ccy == "JPY" else f"{local:,.2f}"
        fx_note = rng.choice([f"{local_s} {fx_ccy} @ {rate:.5f}", f"FOREIGN AMT {local_s} {fx_ccy} RATE {rate:.5f}",
                              f"Original amount {local_s} {fx_ccy}, exchange rate {rate:.5f}"])
    if layout == "table":
        rows = [[common.fmt_date(when, ds), line, f"{amt:,.2f}"]]
        if fx_note:
            rows.append(["", fx_note, ""])
            if rng.random() < 0.6:
                rows.append([common.fmt_date(when, ds), "FOREIGN TRANSACTION FEE", f"{amt * 0.03:,.2f}"])
        if "statement_rows" in ops:
            rows.insert(0, [common.fmt_date(when - _dt.timedelta(days=20), ds), "PREVIOUS BALANCE",
                            f"{common.amount(rng, 100, 3000):,.2f}"])
            rows.insert(1, [common.fmt_date(when - _dt.timedelta(days=3), ds), "PAYMENT - THANK YOU",
                            f"-{common.amount(rng, 50, 900):,.2f}"])
            rows.append([common.fmt_date(when + _dt.timedelta(days=2), ds), "INTEREST CHARGE PURCHASES",
                         f"{common.amount(rng, 1, 40):,.2f}"])
        text = common.render_table(["Date", "Description", "Amount"], rows)
        if "head_office" in ops:
            text += f"\nMerchant head office: {_head_office(rng, city, country)}"
    else:
        pairs = [("Raw descriptor", line), ("Amount", f"{amt:,.2f}"), ("Date", common.fmt_date(when, "iso"))]
        if fx_note:
            pairs.insert(2, ("Foreign currency", fx_note))
        if "head_office" in ops:
            pairs.append(("Merchant head office", f"{rng.randint(10, 999)} {rng.choice(common.STREETS)}, "
                                                  f"{_head_office(rng, city, country)}"))
        text = common.render_kv(pairs)
    renderer = "ocr" if "ocr" in ops and layout == "form" else layout
    meta = {"workflow": WORKFLOW, "linked_codes": {"mcc": code}, "amount": common.money_str(amt),
            "locale": "UK" if country == "GB" else ("US" if foreign is None else "foreign"),
            "noise_ops": sorted(ops), "layout": layout, "gold_class": dtype, "line": line,
            "prefix_kind": prefix_kind, "two_prefix": two_prefix, "phone_in_city": phone_in_city,
            "name_only": name_only, "fx_currency": fx_ccy or "USD"}
    return {"text": text, "target": gold, "renderer": renderer, "meta": meta}


def _head_office(rng: random.Random, city: str, country: str) -> str:
    if country == "GB":
        return rng.choice([t for t in common.TOWNS_UK if t != city])
    hcity, hst = rng.choice([t for t in common.TOWNS_US if t[0] != city])
    return f"{hcity} {hst}"


# ================================================================ MCC onboarding packet

# Codes an acquirer would never assign to a US merchant from an onboarding packet:
# a country-specific code (4723 is a Germany-only package tour code), a default no
# longer valid for first presentment (6399), financial-institution cash and ATM codes,
# and government or intra-company codes.
_NOT_ONBOARDING = {"4723", "6010", "6011", "6012", "6399", "9211", "9222", "9311", "9399", "9402", "9405", "9950"}

_SOURCES = ["Acquirer onboarding portal", "ISO sales agent upload", "Underwriting queue", "Partner referral file"]
_OWNERSHIP = ["Sole proprietorship", "LLC", "Corporation", "Partnership", "S corporation"]
_LEGAL_SUFFIX = ["LLC", "Inc.", "Holdings LLC", "Enterprises Inc.", "Group LLC", "& Sons LLC"]
# Ownership type that a legal-name suffix implies (review round 12: an LLC filed as a corporation).
_SUFFIX_OWNERSHIP = {"LLC": ["LLC"], "Inc.": ["Corporation", "S corporation"]}
_CORP_TAIL = re.compile(r"\s+(?:INC|Inc\.?|LLC|L\.L\.C\.|CORP|Corp\.?|GROUP|& CO)$")
_ABOUT = [
    "{trading} has served customers in {town} and the surrounding area since {year}.",
    "Founded in {year}, {trading} is an independent business based in {town}, {state}.",
    "Welcome to {trading}. We are family-run and have been based in {town} since {year}.",
    "About us: {trading} started in {town}, {state} in {year} and is still locally owned.",
    "{trading} is locally owned and has operated from {town} since {year}. Our team looks forward to serving you.",
    "{trading}: {cue}, from a team that has worked in {town} since {year}.",
    "Since {year} we have specialised in {cue}. {trading} serves {town} and nearby {state} towns.",
    "We are {trading}, a small business based in {town}, {state}. Most of what we do is {cue}.",
    "{trading} opened in {year}. We focus on {cue} and keep our prices clear.",
]
# Review lines are built per merchant (review round 12: identical reviews and initials
# in unrelated merchants read as fabricated).
# (text, where it fits): "goods" for sellers of goods, "service" for service businesses
# (review round 15: "Second order with them for laundry service").
_REVIEW_FORMS = [
    ("\"Good experience with the {cue}. Would come back.\"", "any"),
    ("\"They sorted out our {cue} quickly and the price matched the quote.\"", "service"),
    ("\"Second order with them for {cue}. No problems either time.\"", "goods"),
    ("\"Used them twice now for {cue}. Just as good the second time.\"", "service"),
    ("\"Helpful when I asked about {cue}.\"", "any"),
    ("\"Fair prices for {cue} compared with others nearby.\"", "any"),
    ("\"Took longer than promised, but the {cue} was right in the end.\"", "any"),
    ("\"Clear about what {cue} would cost before we paid.\"", "any"),
    ("\"Friendly staff, and they got the {cue} right first time.\"", "service"),
]
# Lines on the same topic, so a site never says the same thing twice (review round 15,
# a-code-r3train-2016 and round 14, -1004: free parking printed twice).
_TOPICS = ("parking", "gift", "payment methods", "phone line")


def _topic(line: str) -> str | None:
    low = line.lower()
    if "accept all major cards" in low:
        return "payment methods"
    return next((t for t in _TOPICS if t in low), None)
# (text, where it fits): "store" needs premises customers visit, "remote" needs
# card-not-present selling, "any" fits both.
_CLOSERS = [
    ("Opening hours: Mon-Fri 9:00-18:00, Sat 10:00-16:00.", "store"),
    ("Gift cards available in store and online.", "store"),
    ("Free parking at the rear of the building.", "store"),
    ("Appointments recommended; walk-ins welcome when we can fit you in.", "store_service"),
    ("We accept all major cards and contactless payments.", "store"),
    ("Questions? Call us at {phone} or email {email}.", "any"),
    ("Follow us for seasonal offers.", "any"),
    ("Orders placed by 2 p.m. ship the same working day.", "remote_goods"),
    ("Order online at any time; our phone line is open Mon-Fri 9:00-17:00.", "remote_goods"),
    ("Book online at any time; our phone line is open Mon-Fri 9:00-17:00.", "remote_service"),
]
_EXTRA_SECTIONS = [
    ("Frequently asked questions", [
        ("Is there parking? Yes, free parking at the rear of the building.", "store"),
        ("Do you offer gift vouchers? Yes, in any amount.", "any"),
        ("What payment methods do you accept? All major cards, contactless and bank transfer.", "store"),
        ("What payment methods do you accept? All major cards and bank transfer.", "remote"),
        ("Do you deliver? Yes, locally. Ask us about anything further out.", "goods"),
        ("Can I get a quote first? Yes, send us the details and we will come back within one working day.", "service"),
        ("How far ahead should I book? A week is usually enough; call us for anything urgent.", "service"),
    ]),
    ("Customer reviews (from our site)", []),
    ("Terms", [
        ("Returns: contact us within 30 days with proof of purchase.", "goods"),
        ("Cancellations: tell us at least 48 hours before the booked date for a full refund.", "service"),
        ("Quotes are valid for 30 days.", "service"),
        ("Sales tax is added at checkout where it applies.", "any"),
        ("Orders over $500 may need a signature on delivery.", "remote_goods"),
        ("We keep card details on file only with written consent.", "any"),
    ]),
]
_UW_NOTES = [
    ("Site inspection completed; premises consistent with the description.", "store"),
    ("Website reviewed: refund policy, contact details and terms are displayed.", "remote"),
    ("Owner has prior processing history with another acquirer; statements on file.", "any"),
    ("Chargeback ratio on prior statements below 0.5%.", "any"),
    ("Requested next-day funding.", "any"),
    ("Seasonal business; volume peaks in the fourth quarter.", "any"),
    ("Refund policy published on the website; returns accepted within 30 days.", "any"),
    ("Business banking account verified against a voided check.", "any"),
    ("Principal credit check passed; no adverse filings found.", "any"),
    ("Deposits from card sales go to the account named on the application.", "any"),
]
_STORE_WORDS = ("in store", "walk-in", "site inspection", "parking", "contactless", "opening hours", "by appointment")
_CP_ENTRY = ["CHIP", "CHIP", "CTLS", "CTLS", "TOKEN-WALLET", "MAG"]
_CNP_ENTRY = ["CNP-ECOM", "CNP-ECOM", "MOTO"]


# Round-3 correction of the shared taxonomy, which names 5561 like 5571 and gives it motorcycle
# cues, so a motorcycle dealer had two codes (review round 23, a-code 0999; lead answer Q71).
# 5561 is camper, recreational and utility trailer dealers. Rounds 1 and 2 keep the shared file.
_LABEL_FIX = {"5561": {"name": "Camper, Recreational and Utility Trailer Dealers",
                       "cues": ["camper trailers", "travel trailers and pop-up campers", "utility and cargo trailers"],
                       "name_stems": ["Trailer Sales", "Camper Centre", "Trailer Depot"]}}


def _mcc_taxonomy() -> list[dict]:
    return [{**lab, **_LABEL_FIX.get(lab["code"], {})} for lab in AC._labels("mcc")]


def _mcc_labels() -> list[dict]:
    return [lab for lab in _mcc_taxonomy()
            if lab.get("name_stems") and lab.get("cues") and lab["code"] not in _NOT_ONBOARDING]


def _near(rng: random.Random, lab: dict, k: int = 3) -> dict:
    """A neighbouring onboarding code (same parent when possible, no shared trade names)."""
    n = int(lab["code"])
    pool = [x for x in _mcc_labels() if x["code"] != lab["code"] and set(AC._stems(x)).isdisjoint(AC._stems(lab))]
    same = [x for x in pool if x.get("parent") == lab.get("parent")]
    pool = sorted(same if len(same) >= 2 else pool, key=lambda x: (abs(int(x["code"]) - n), x["code"]))
    return rng.choice(pool[:k])


def _cue_list(lab: dict) -> list[str]:
    return [AC._low(c) for c in AC._cues(lab)]


def _fits(where: str, profile: str, goods: bool = True) -> bool:
    """Whether a website line fits the selling profile and what the business sells
    (review round 14: delivery and shipping lines on a bus line and a PR firm)."""
    if where.endswith("goods") and not goods or where.endswith("service") and goods:
        return False
    where = {"goods": "any", "service": "any", "remote_goods": "remote", "remote_service": "remote",
             "store_service": "store"}.get(where, where)
    return where == "any" or (where == "store" and profile != "remote") or (where == "remote" and profile != "storefront")


# Retail is the 5xxx block; a few 5xxx codes sell a service (alterations, pawn loans,
# insurance and travel by phone). The taxonomy parents put laundries, spas and salons
# under "Miscellaneous stores" (review round 15: a laundrette with a "catalogue"), so the
# parent does not tell goods from services.
_SERVICE_5XXX = {"5697", "5933", "5960", "5962"}
_FOOD = {"5811", "5812", "5813", "5814"}
# Dealers of homes, vehicles and boats sell by contract: the card takes a deposit or a
# down payment, so no small "from" prices, gift vouchers, 30-day returns or checkout tax
# (review round 17, a-code-r3val-0123: "Manufactured home sales (from $640)").
BIG_TICKET = {"5271", "5511", "5521", "5551", "5561", "5571", "5592", "5598", "5599"}
_BIG_FORMS = [("{Cue}. Deposits accepted by card; financing arranged through our lenders.", None),
              ("{Cue}, with delivery and set-up quoted for your site.", None),
              ("{Cue}. Prices on request; every sale is under a written purchase agreement.", None),
              ("{Cue}: card deposits from {price}, balance at closing.", "deposit")]
_RETAIL_ONLY = ("gift voucher", "Gift cards", "within 30 days", "added at checkout", "Orders over $500",
                "ship the same working day", "most lines in stock")
_BIG_LINES = ["Every sale is made under a written purchase agreement; titles and registration are handled for you.",
              "Financing is arranged through our partner lenders, subject to credit approval.",
              "Delivery and set-up are quoted separately after a site visit."]
_US_WORDS = {"valeting": "detailing", "Valeting": "Detailing"}
_GIFT_WORDS = ("gift voucher", "Gift cards")
# Consumer services that do sell gift cards (meals, salons, spas, hotels, cinemas, leisure).
_GIFT_OK = ((5811, 5814), (7011, 7033), (7221, 7221), (7230, 7230), (7297, 7298), (7542, 7542),
            (7832, 7832), (7911, 7999))


# Services that go out to the customer in an emergency: no premises to visit, no
# appointments, quotes or offers, and billed after the call, mostly by phone or invoice
# (review round 19, a-code-r3train-0511: an ambulance service with office hours,
# "walk-ins welcome" and a large contactless tap).
_DISPATCHED = {"4119"}
_VISIT_WORDS = ("Opening hours", "Appointments", "walk-in", "parking", "Book online", "by appointment",
                "Ask us for a quote", "Can I get a quote", "How far ahead should I book", "Gift cards",
                "gift voucher", "contactless", "Cancellations:", "Quotes are valid", "seasonal offers")


def _sells_goods(lab: dict) -> bool:
    return str(lab["code"]).startswith("5") and lab["code"] not in _SERVICE_5XXX


def _boiler_fits(line: str, labs: list[dict]) -> bool:
    """Retail boilerplate (gift cards, 30-day returns, tax at checkout, delivery
    signatures) only on a retail seller of goods; gift cards also at consumer services
    such as salons and cinemas. Review round 18: retail lines on an airfield's website."""
    if labs[0]["code"] in _DISPATCHED and any(w in line for w in _VISIT_WORDS):
        return False
    if not any(w in line for w in _RETAIL_ONLY):
        return True
    if labs[0]["code"] in BIG_TICKET:   # dealers sell by contract (review round 17)
        return False
    if any(_sells_goods(lab) and lab["code"] not in BIG_TICKET for lab in labs):
        return True
    return any(w in line for w in _GIFT_WORDS) and any(AX._in(lab["code"], _GIFT_OK) for lab in labs)


def _annual_sales(rng: random.Random, ticket: float) -> int:
    """Card sales a year for the average ticket: many small sales or a few large ones
    (review round 14 and 15: 972 sales a year for a laundrette, 3,650 resprays)."""
    for cap, per_day in ((15, (40, 250)), (40, (15, 120)), (100, (6, 50)), (300, (2, 18)),
                         (1000, (0.6, 6)), (math.inf, (0.15, 2))):
        if ticket < cap:
            break
    lo, hi = per_day
    return max(12, int(math.exp(rng.uniform(math.log(lo), math.log(hi))) * rng.randint(250, 310)))


def _profile(rng: random.Random, code: str, cues: list[str] | None = None) -> tuple[str, int]:
    """Selling profile and card-present share, consistent with the kind of business."""
    on_site = any(w in c for c in cues or [] for w in _STORE_WORDS)   # "garage parking" is never remote
    if code in _DISPATCHED:
        # paid after the call, mostly by phone or invoice; a few crews carry a terminal
        return "mixed", rng.choice([5, 10, 15, 20])
    if AX._in(code, AX._REMOTE_ONLY) and not on_site:
        profile = "remote"
    elif AX._in(code, AX._IN_PERSON_ONLY):
        profile = "storefront"
    else:
        profile = common.weighted(rng, {"storefront": 0.5, "mixed": 0.3, "remote": 0.2})
        if profile == "remote" and on_site:
            profile = "mixed"
        # Nobody phones or mails in a card payment for one newspaper: small-ticket trades sell
        # mostly over the counter (review round 20, a-code-r3train-0417: a newsagent at 0% card present).
        if profile == "remote" and _TICKET.get(code, (0, math.inf))[1] <= 60:
            profile = "storefront"
    cp = rng.choice({"storefront": [100, 95, 90, 85, 80, 70], "mixed": [65, 60, 50, 40, 30],
                     "remote": [0, 0, 5, 10]}[profile])
    return profile, cp


# Line forms for goods and for services. No "Popular: <cue>" line: it echoed the
# application word for word (review round 15, a-code-r3train-2007 and -2016).
_ITEM_FORMS = [("{Cue}", None), ("{Cue} (from {price})", "from"), ("{Cue}: {price} and up", "from"),
               ("{Cue}, typical order {price}", "typical"), ("{Cue}, most lines in stock", None),
               ("{Cue}. Ask us for a quote on larger orders.", None)]
_SERVICE_FORMS = [("{Cue}", None), ("{Cue} (from {price})", "from"), ("{Cue}: {price} and up", "from"),
                  ("{Cue}, by appointment", None), ("{Cue}. Ask us for a quote.", None),
                  ("{Cue}, typical price {price}", "typical")]


def _items_for(rng: random.Random, lab: dict, ticket: float, profile: str, primary: bool = True,
               dispatched: bool = False) -> list[str]:
    """One catalogue line per cue. Prices sit at or below the average ticket, so the
    cheapest listed product never exceeds it."""
    lines = []
    forms = [f for f in (_BIG_FORMS if lab["code"] in BIG_TICKET else _ITEM_FORMS if _sells_goods(lab) else _SERVICE_FORMS)
             if (profile != "remote" or "appointment" not in f[0])
             and not ((dispatched or lab["code"] in _DISPATCHED) and any(w in f[0] for w in _VISIT_WORDS))]
    lo = AC.mcc_amount_range(lab["code"])[0]
    heads: set[str] = set()
    for cue in rng.sample(_cue_list(lab), len(_cue_list(lab))):
        # Cues that end in the same noun name one service ("car rental", "vehicle rental"),
        # so the page lists it once (review round 16, a-code-r3train-1550).
        if cue.split()[-1].lower() in heads:
            continue
        heads.add(cue.split()[-1].lower())
        form, kind = rng.choice(forms)
        price = ticket * (rng.uniform(0.25, 0.35) if kind == "from" else rng.uniform(0.8, 1.0))
        if kind == "deposit":
            price = ticket * rng.uniform(0.5, 0.8)
        # A "from" price never sits above the smallest sale on the samples. Main-line samples
        # are at least 0.35 times the average ticket, so the floor stays near the ticket
        # (review round 16, a-code-r3train-0792: white goods "from $30" on a $414.47 ticket).
        if kind == "from":
            price = max(price, lo) if primary else min(price, lo)
        # Listed prices are round figures, rounded down so a "from" price stays a floor.
        shown = max(1, int(price // 5 * 5) if price >= 20 else int(price))
        line = form.format(Cue=AC._cap(cue), cue=cue, price=f"${shown:,}")
        for uk, us in _US_WORDS.items():
            line = line.replace(uk, us)
        lines.append("- " + line)
    return lines


def _mcc(rng: random.Random) -> dict:
    labels = _mcc_labels()
    lab = rng.choice(labels)
    code = lab["code"]
    layout = common.weighted(rng, {"three_docs": 0.75, "app_and_samples": 0.15, "app_and_site": 0.10})
    ops: list[str] = []
    for op, p in (("misleading_name", 0.1), ("agent_suggested_code", 0.1), ("ocr", 0.15),
                  ("underwriter_notes", 0.4), ("aggregator_prefix", 0.35),
                  ("processing_history", 0.2)):
        if rng.random() < p:
            ops.append(op)
    mixed = rng.random() < 0.125
    second = _near(rng, lab) if mixed else None
    sold = [lab] + ([second] if second else [])
    profile, cp = _profile(rng, code, _cue_list(lab) + (_cue_list(second) if second else []))
    town, state = rng.choice(common.TOWNS_US)
    name_lab = second if (mixed and rng.random() < 0.5) else (_near(rng, lab) if "misleading_name" in ops else lab)
    stem = rng.choice(AC._stems(name_lab))
    trading = AC._merchant(rng, stem, town).strip()
    owner = common.person(rng)
    trading = _CORP_TAIL.sub("", trading)
    suffix = rng.choice(_LEGAL_SUFFIX)
    legal = f"{owner['last']} {suffix}"
    ownership = rng.choice(_SUFFIX_OWNERSHIP["LLC" if suffix.endswith("LLC") else "Inc."])
    year = rng.randint(1988, 2025)
    phone = phone_for_state(rng, state)
    mail = f"info@{AX._slug(trading)}.example"
    app_date = common.date_between(rng, days=280)
    style = rng.choice(["us", "long", "iso"])
    cues_p = _cue_list(lab)
    primary_cue = rng.choice(cues_p)
    share = rng.randint(55, 85) if mixed else None

    # Document 1: application summary
    desc_lines = []
    if mixed:
        cue_s = rng.choice(_cue_list(second))
        order = [(primary_cue, share), (cue_s, 100 - share)]
        if rng.random() < 0.5:
            order.reverse()
        # Two lines that already contain "and" read as a run-on list when joined by "and"
        # (review round 16, a-code-r3train-0792: "Washing machines and fridges and curtains and blinds.").
        joint = "; also " if " and " in order[0][0] + order[1][0] else " and "
        desc_lines.append(f"Description of business: {AC._cap(order[0][0])}{joint}{order[1][0]}.")
        split_form = rng.choice(["Approximate share of card sales: {a} {x}%, {b} {y}%.",
                                 "Sales mix (card volume): {a} about {x}%; {b} about {y}%.",
                                 "Estimated split of annual card sales: {x}% {a}, {y}% {b}."])
        desc_lines.append(split_form.format(a=order[0][0], x=order[0][1], b=order[1][0], y=order[1][1]))
    else:
        # The other cues of one code are synonyms of the primary one, so "A, plus B" restates
        # the business (review round 16, a-code-r3train-1550: "Vehicle rental, plus car rental").
        desc_lines.append(f"Description of business: {AC._cap(primary_cue)}.")
    lo, hi = AC.mcc_amount_range(code)
    # An average ticket near the middle of the code's range; the sample sales centre on it
    # (review round 15, a-code-r3train-2007: a $162.49 average against $5 prices and $37 sales).
    geo = (lo * hi) ** 0.5
    ticket = AC._log_amount(rng, max(lo, geo * 0.5), min(hi, geo * 2.5))
    volume = max(1000, round(ticket * _annual_sales(rng, ticket), -3))
    pairs = [("Legal name", legal), ("Doing business as (DBA)", trading),
             ("Business address", f"{rng.randint(10, 9999)} {rng.choice(common.STREETS)}, {town}, {state}"),
             ("Ownership type", ownership), ("Years in business", str(max(1, 2026 - year))),
             ("Principal", f"{owner['first']} {owner['last']}"), ("Phone", phone), ("Email", mail)]
    pairs += [(k, v) for k, v in (ln.split(": ", 1) for ln in desc_lines)]
    pairs += [("Average ticket", f"${ticket:,.2f}"), ("Projected annual card volume", f"${volume:,.0f}"),
              ("Sales channels", f"card present {cp}%, card not present {100 - cp}%")]
    suggested = None
    if "agent_suggested_code" in ops:
        suggested = _near(rng, lab)["code"]
        pairs.append(("MCC suggested by sales agent (not verified)", suggested))
    app = common.render_kv(pairs)
    if "processing_history" in ops:
        # Prior processor statements summarised by month, as underwriters record them.
        rows = []
        for m in range(rng.choice([6, 6, 12, 12]), 0, -1):
            y, mo = divmod(app_date.year * 12 + app_date.month - 1 - m, 12)
            month = _dt.date(y, mo + 1, 1).strftime("%b %Y")
            count = max(1, int(volume / ticket / 12 * rng.uniform(0.6, 1.4)))
            rows.append([month, str(count), f"${count * ticket * rng.uniform(0.85, 1.15):,.2f}",
                         str(min(rng.choice([0, 0, 0, 1, 1, 2]), int(count * 0.005))),
                         str(rng.randint(0, max(1, count // 40)))])
        app += ("\n\nPrior processing history (from statements on file):\n"
                + common.render_table(["Month", "Sales count", "Volume", "Chargebacks", "Refunds"], rows))
    if "underwriter_notes" in ops:
        notes = [n for n, where in _UW_NOTES if _fits(where, profile)
                 and _boiler_fits(n, sold)]
        app += "\n\nUnderwriter notes:\n" + "\n".join(f"- {n}" for n in rng.sample(notes, rng.randint(1, 3)))
    docs = [Doc("Merchant application summary", common.fmt_date(app_date, style), rng.choice(_SOURCES), app)]

    # Document 2: website or catalogue excerpt
    if layout in ("three_docs", "app_and_site"):
        goods = _sells_goods(lab)
        food = code in _FOOD
        # Only a seller of goods publishes a catalogue (review round 15: a laundrette's catalogue).
        kind = (rng.choice(["Website excerpt", "Catalogue excerpt", "Website excerpt"]) if goods and not food
                else "Website excerpt")
        about = rng.choice(_ABOUT).format(trading=trading, town=town, state=state, year=year, cue=primary_cue)
        items = _items_for(rng, lab, ticket, profile)
        if mixed:
            items_s = _items_for(rng, second, ticket, profile, primary=False,
                                 dispatched=code in _DISPATCHED)[:rng.randint(1, 2)]
            # The website often features the secondary line first; the application states the split.
            items = items_s + items if rng.random() < 0.5 else items + items_s
        if kind == "Catalogue excerpt":
            head = "Selected lines (current catalogue):"
        elif food:
            head = rng.choice(["Menu highlights:", "From our menu:"])
        elif goods:
            head = rng.choice(["Our products and services:", "What we sell:"])
        else:
            # "Services and prices" only above a list that shows a price (review round 16, 1550).
            head = rng.choice(["Our services:", "What we offer:"]
                              + (["Services and prices:"] if any("$" in it for it in items) else []))
        big = code in BIG_TICKET
        closer_pool = [c.format(phone=phone, email=mail) for c, where in _CLOSERS if _fits(where, profile, goods)
                       and _boiler_fits(c, sold)]
        if big:
            closer_pool += _BIG_LINES
        if code in _DISPATCHED:
            closer_pool += ["Crews are on call 24 hours a day, every day of the year.",
                            f"We bill after the service; questions about a bill go to our billing office at {phone}."]
        closers = rng.sample(closer_pool, min(len(closer_pool), rng.randint(1, 2)))
        extra: list[str] = []
        for title, lines in rng.sample(_EXTRA_SECTIONS, rng.choice([0, 0, 0, 1, 1, 2])):
            if not lines:   # reviews: own wording, the merchant's products and fresh initials
                fit = [f for f, where in _REVIEW_FORMS if where == "any" or (where == "goods") == goods]
                if big:
                    fit = [f for f in fit if "Second order" not in f and "Fair prices" not in f]
                forms = rng.sample(fit, rng.randint(2, 3))
                picked = [f.format(cue=rng.choice(cues_p)) + " - " + ". ".join(rng.sample("ABCDEFGHJKLMNPRSTW", 2)) + "."
                          + (f", {town}" if rng.random() < 0.4 else "") for f in forms]
                extra += ["", title + ":", *picked]
                continue
            # A restaurant takes no returns; a line never repeats one already on the page.
            fitting = [ln for ln, where in lines if _fits(where, profile, goods)
                       and not (food and ln.startswith("Returns"))
                       and _boiler_fits(ln, sold)]
            if len(fitting) < 2:
                continue
            picked, topics = [], {_topic(ln) for ln in extra} - {None}
            for ln in rng.sample(fitting, rng.randint(2, len(fitting))):
                t = _topic(ln)
                if t is None or t not in topics:   # one payment-methods answer, even for a mixed seller
                    picked.append(ln.format(town=town))
                    topics.add(t)
            extra += ["", title + ":", *picked]
        used = {_topic(ln) for ln in extra} - {None}
        kept = [c for c in closers if _topic(c) not in used]
        if not kept:
            spare = [c for c in closer_pool if _topic(c) not in used]
            kept = [rng.choice(spare)] if spare else []
        closers = kept
        body = "\n".join([about, "", head, *items, *extra, *([""] + closers if closers else [])])
        src = f"www.{AX._slug(trading)}.example" if kind == "Website excerpt" else "Merchant upload (PDF)"
        docs.append(Doc(kind, common.fmt_date(app_date - _dt.timedelta(days=rng.randint(1, 30)), style), src, body))

    # Document 3: sample transaction descriptors. The merchant name field is 22 or 25
    # characters (prefix included); the city field carries the town (13 characters) or,
    # for card-not-present merchants, the customer-service phone.
    name_field = desc_line = None
    if layout in ("three_docs", "app_and_samples"):
        n_rows = rng.randint(3, 8)
        n_rows = min(8, n_rows + (rng.randint(0, 3) if rng.random() < 0.4 else 0))
        # A marketplace prefix only fronts online sales, never a card-present terminal.
        aggs = AC._AGG_PREFIXES if profile == "remote" else [p for p in AC._AGG_PREFIXES if p != "MKTPL*"]
        prefix = rng.choice(aggs) if "aggregator_prefix" in ops else ""
        name_field = (prefix + trading.upper())[:rng.choice([22, 25])].rstrip()
        city_field = phone.replace("(", "").replace(") ", "-") if profile == "remote" else town.upper()[:13].rstrip()
        desc_line = f"{name_field} {city_field} {state}"
        rows = []
        d0 = app_date - _dt.timedelta(days=rng.randint(10, 60))
        for i in range(n_rows):
            src_lab = second if (mixed and rng.random() < (100 - share) / 100) else lab
            lo2, hi2 = AC.mcc_amount_range(src_lab["code"])
            # Most sales sit near the average ticket; none above 2.5 times it (review round 15,
            # a-code-r3train-2016: two of five samples at four times the average).
            if src_lab is lab:
                amt = round(min(max(ticket * math.exp(rng.gauss(0, 0.35)), lo2, ticket * 0.35), hi2, ticket * 2.5), 2)
            else:
                amt = AC._log_amount(rng, lo2, max(lo2, min(hi2, ticket * 2.5)))
            d = min(d0 + _dt.timedelta(days=rng.randint(0, 9) * (i + 1) // 2), app_date - _dt.timedelta(days=1))
            # A marketplace sub-merchant sells online only, so its rows are never card present.
            present = rng.random() < cp / 100 and not prefix.startswith("MKTPL")
            entry = rng.choice(_CP_ENTRY) if present else rng.choice(_CNP_ENTRY)
            if entry == "MOTO" and d.weekday() >= 5:   # phone orders are taken on weekdays (review round 20)
                entry = "CNP-ECOM"
            rows.append([common.fmt_date(d, "iso"), desc_line, f"{amt:,.2f}", entry])
        rows.sort(key=lambda r: r[0])
        # The rows predate the application, so they come from the prior processor or gateway.
        source = rng.choice(["Prior processor statement", "Gateway export"])
        body = ("Sample transactions from the prior processor statement:\n" if source.startswith("Prior")
                else "Recent authorizations (gateway export):\n") + common.render_table(["Date", "Descriptor", "Amount", "Entry"], rows)
        docs.append(Doc("Sample transaction descriptors", common.fmt_date(app_date, style),
                        source, body))

    if "ocr" in ops:
        k = rng.randrange(len(docs))
        protect = [*cues_p, trading, mail, phone, f"${ticket:,.2f}"]
        if mixed:
            protect += _cue_list(second) + [f"{share}%", f"{100 - share}%"]
        protect += [AC._cap(c) for c in protect]   # cues also open a sentence
        docs[k].body = scanned(rng, docs[k].body, protect, rate=0.02)
        docs[k].tags.append("scanned")
    text = assemble(docs)
    meta = {"workflow": WORKFLOW, "noise_ops": sorted(ops), "layout": layout, "gold_class": lab.get("parent", "?"),
            "mixed_business": mixed, "secondary_code": second["code"] if mixed else None,
            "primary_share": share, "primary_cue": primary_cue, "suggested_code": suggested,
            "name_from": name_lab["code"], "trading_name": trading, "profile": profile, "card_present": cp,
            "average_ticket": f"{ticket:.2f}", "descriptor_name_field": name_field, "descriptor": desc_line}
    return {"text": text, "target": {"code": [code]}, "renderer": "packet", "meta": meta}


# ================================================================ checks

_PHONE_RE = re.compile(r"\(?\d{3}\)?[ .-]?\d{3}-\d{4}")
_COUNTRY_TOKENS = {a2: {a2, a3} for a2, a3, _, _ in _FOREIGN}
_COUNTRY_TOKENS["GB"] = {"GB", "GBR", "UK"}
_COUNTRY_TOKENS["US"] = set()


def _check_descriptor(item: dict) -> list[str]:
    g, meta, text = item["target"], item["meta"], item["text"]
    line = meta["line"]
    up = line.upper()
    out = []
    if line not in text:
        out.append("descriptor line not in input")
    if g["merchant_name"] == UNKNOWN or g["merchant_name"].upper() not in up:
        out.append("merchant_name not verbatim in the line")
    if g["merchant_name"] != g["merchant_name"].strip():
        out.append("merchant_name has stray spaces")
    if g["descriptor_type"] == "aggregated":
        if not re.search(rf"\b{re.escape(g['aggregator'])}\s?\*", up):
            out.append("aggregator prefix not in the line")
        if not up.startswith(g["aggregator"]):
            out.append("aggregator is not the first prefix")
    elif g["aggregator"] != "none":
        out.append("aggregator set on a non-aggregated descriptor")
    if g["descriptor_type"] == "atm" and "ATM" not in up:
        out.append("atm without ATM in the line")
    for f in ("city", "url"):
        if g[f] != UNKNOWN and g[f].upper() not in up:
            out.append(f"{f} not in the line")
    if g["phone"] != UNKNOWN and g["phone"] not in line and g["phone"].replace("-", "") not in line:
        out.append("phone not in the line")
    if g["phone"] != UNKNOWN and not re.fullmatch(r"\d{3}-555-01\d{2}", g["phone"]):
        out.append("phone outside 555-01xx")
    if g["store_number"] != UNKNOWN and not re.search(rf"(#|STORE ){g['store_number']}\b", up):
        out.append("store number not in the line")
    if g["state"] != UNKNOWN:
        if not re.search(rf"\b{g['state']}\b", up) or g["country"] != "US":
            out.append("state not in the line or country not US")
    if g["country"] not in (UNKNOWN, "US"):
        if not any(re.search(rf"\b{t}\b", up) for t in _COUNTRY_TOKENS.get(g["country"], {g["country"]})):
            out.append("country token not in the line")
    if g["country"] == UNKNOWN and (g["city"] != UNKNOWN or g["state"] != UNKNOWN):
        out.append("location without a country")
    expected = _rule_channel(line, g["store_number"] != UNKNOWN,
                             g["city"] != UNKNOWN or g["country"] != UNKNOWN)
    if meta.get("name_only"):
        expected = UNKNOWN
    if g["descriptor_type"] == "atm":
        expected = "in_store"
    if g["channel"] != expected:
        out.append(f"channel {g['channel']} but the stated rule gives {expected}")
    for m in re.finditer(r"\b(?:AUTH|REF|TRACE) (\d+)", up):
        if m.group(1) in (g["store_number"], g["phone"].replace("-", "")):
            out.append("reference number reused as a gold value")
    if "$" in text and meta.get("locale") == "UK":
        out.append("UK descriptor with a dollar sign")
    return out


def _check_mcc(item: dict) -> list[str]:
    code = item["target"]["code"]
    meta, text = item["meta"], item["text"]
    out = []
    codes = {lab["code"]: lab for lab in _mcc_taxonomy()}
    if len(code) != 1 or code[0] not in codes:
        return [f"gold {code} not one taxonomy code"]
    lab = codes[code[0]]
    low = text.lower()
    if not any(c.lower() in low for c in _cue_list(lab)):
        out.append("no statement of the primary business in the packet")
    n = len(split_documents(text))
    if not 2 <= n <= 3:
        out.append(f"{n} documents, expected 2 to 3")
    if meta.get("mixed_business"):
        share = meta["primary_share"]
        if f"{share}%" not in text or f"{100 - share}%" not in text or share <= 50:
            out.append("mixed business without a stated majority share")
        if meta["secondary_code"] == code[0]:
            out.append("secondary code equals the primary")
    if code[0] in _NOT_ONBOARDING:
        out.append(f"gold {code[0]} is not a code an acquirer assigns from an onboarding packet")
    if meta.get("card_present", 100) <= 10:
        for w in _STORE_WORDS:
            if w in low:
                out.append(f"card-not-present merchant but the packet says {w!r}")
    if meta.get("profile") == "storefront" and meta.get("card_present", 100) < 70:
        out.append("storefront merchant with a low card-present share")
    ticket = float(meta.get("average_ticket", "0") or 0)
    docs = split_documents(text)
    site = next((d for d in docs if "excerpt" in d.split("\n", 1)[0]), "")
    prices = [float(m.replace(",", "")) for m in re.findall(r"^- .*?\$([\d,]+\.\d{2})", site, re.M)]
    if prices and ticket and min(prices) > ticket:
        out.append(f"cheapest listed price {min(prices):.2f} above the average ticket {ticket:.2f}")
    if not _sells_goods(lab):
        for bad in ("Catalogue excerpt", "Second order with them", "Do you deliver?", "proof of purchase"):
            if bad in text:
                out.append(f"service business with a goods line: {bad!r}")
    if re.search(r"^- Popular: ", site, re.M):
        out.append("website line echoes the application ('Popular: ...')")
    seen_lines = [ln.strip() for ln in site.splitlines()[1:] if ln.strip() and not ln.strip().endswith(":")]
    if len(seen_lines) != len(set(seen_lines)):
        out.append("a website line is printed twice")
    if site and sum(1 for ln in site.lower().splitlines() if "free parking" in ln) > 1:
        out.append("free parking printed twice")
    if meta.get("descriptor_name_field") is not None:
        if len(meta["descriptor_name_field"]) > 25:
            out.append("descriptor name field longer than 25 characters")
        if len(meta["descriptor"]) > 25 + 1 + 13 + 1 + 2:
            out.append("descriptor longer than name, city and state fields allow")
    if meta.get("suggested_code") == code[0]:
        out.append("agent-suggested code equals gold")
    for m in re.finditer(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", text):
        if not m.group(1).endswith(".example"):
            out.append(f"email domain not reserved: {m.group(1)}")
    for m in _PHONE_RE.finditer(text):
        if "555-01" not in m.group(0).replace(") ", "-").replace(" ", "-")[-8:] and "555-01" not in m.group(0):
            out.append(f"phone outside 555-01xx: {m.group(0)}")
    if "£" in text:
        out.append("US onboarding packet with a pound sign")
    if re.search(r"\b\d{13,19}\b", text):
        out.append("possible full card number")
    return out


GENERATORS = {("a-extract", "descriptor"): _descriptor, ("a-code", "mcc"): _mcc}


def check(pack: str, subtask: str, item: dict) -> list[str]:
    if (pack, subtask) == ("a-extract", "descriptor"):
        return _check_descriptor(item)
    if (pack, subtask) == ("a-code", "mcc"):
        return _check_mcc(item)
    return [f"merchant module has no check for {pack}/{subtask}"]
