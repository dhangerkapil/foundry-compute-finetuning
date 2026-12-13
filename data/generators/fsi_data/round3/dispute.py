"""Round-3 card dispute packets (the round-3 build specification (not published) section 1).

One case is a packet of 3 to 6 documents: 1 to 3 cardholder contacts (call
note, chat, email, letter, web form, app message or branch note), a statement
extract table, a merchant reply in about 60% of cases (sometimes replaced by a
later reply), a receipt or other proof in about 40%, and now and then a bank
acknowledgement or a pending-transactions screen.

Two subtasks share the packet:
- ("a-extract", "dispute"): the grounded facts in data/schemas/round3/a-extract.dispute.schema.json.
- ("a-code", "dispute"): one dispute category per disputed transaction and the
  distinct case-level codes, primary first.

Gold is resolved by code from a list of claims (document k, value). The
authority rules in the system prompt decide conflicts, and every real conflict
is written to `consistency`. Regulation clocks (Reg E 12 CFR 1005.11 and
Reg Z 12 CFR 1026.13) are computed by dispute_rules() and kept in meta, never
in a target.
"""
from __future__ import annotations

import datetime as _dt
import json
import re
import random
from functools import lru_cache

from .. import UNKNOWN
from ..common import (TAXONOMY_DIR, email, fmt_amount, is_business_day, masked_card, money_str,
                      person, uk_address, us_address)
from ..common import fmt_date as _common_fmt_date
from .packet import Doc, appears, assemble, grounded, phone_for_state, scanned, split_documents, sv

NOT_APPLICABLE = "NOT_APPLICABLE"


def fmt_date(d: _dt.date, style: str) -> str:
    """common.fmt_date plus "us_short" (Jul 30, 2026): US writers put the month first
    (review round 17: "30 Jul 2026" written by an Ohio cardholder)."""
    if style == "us_short":
        return f"{d.strftime('%b')} {d.day}, {d.year}"
    return _common_fmt_date(d, style)

# ------------------------------------------------------------------ taxonomy


@lru_cache(maxsize=1)
def taxonomy() -> dict:
    data = json.loads((TAXONOMY_DIR / "dispute_categories.json").read_text(encoding="utf-8"))
    return {lab["code"]: lab for lab in data["labels"]}


# Codes a disputed card transaction on a statement can carry, with the
# claimed_issue the cardholder's words give and the rails the code arises on.
CODE_ISSUE = {
    "DSP-AC-01": "wrong_amount",
    "DSP-AC-02": "atm_cash_not_dispensed",
    "DSP-AP-01": "duplicate",
    "DSP-AP-02": "paid_by_other_means",
    "DSP-FR-01": "not_recognized",
    "DSP-FR-02": "not_recognized",
    "DSP-FR-03": "not_recognized",
    "DSP-FR-05": "other",
    "DSP-GS-01": "not_received",
    "DSP-GS-02": "not_received",
    "DSP-GS-03": "not_as_described",
    "DSP-GS-04": "not_as_described",
    "DSP-GS-05": "not_as_described",
    "DSP-GS-06": "cancelled_recurring",
    "DSP-GS-07": "other",
    "DSP-GS-08": "not_as_described",
    "DSP-RC-01": "refund_not_credited",
    "DSP-RC-02": "refund_not_credited",
}
CODE_WEIGHT = {"DSP-FR-01": 1.6, "DSP-GS-01": 1.4, "DSP-AP-01": 1.2, "DSP-AC-01": 1.0, "DSP-GS-06": 1.2,
               "DSP-GS-03": 1.0, "DSP-RC-01": 1.0, "DSP-RC-02": 0.9, "DSP-FR-02": 0.8, "DSP-FR-03": 0.8,
               "DSP-GS-02": 0.8, "DSP-GS-05": 0.8, "DSP-AP-02": 0.7, "DSP-GS-07": 0.7, "DSP-FR-05": 0.6,
               "DSP-GS-04": 0.5, "DSP-AC-02": 0.6, "DSP-GS-08": 0.5}
# Codes whose purchase happens at a terminal in person (type point_of_sale), online
# (not_point_of_sale) or either.
CODE_TYPE = {"DSP-AC-02": "atm", "DSP-FR-01": "cnp", "DSP-FR-02": "pos", "DSP-FR-03": "pos",
             "DSP-GS-01": "cnp", "DSP-GS-03": "cnp", "DSP-GS-04": "cnp", "DSP-GS-05": "cnp",
             "DSP-GS-06": "cnp", "DSP-GS-07": "cnp", "DSP-AP-02": "pos"}
# Codes whose story itself says how the card was used, so the type is always stated.
INHERENT_TYPE = {"DSP-FR-01", "DSP-FR-02", "DSP-FR-03", "DSP-GS-06", "DSP-GS-07"}
# Codes where the cardholder never dealt with the merchant (or the "merchant" is an
# ATM owner), so no merchant reply or merchant contact belongs in the packet.
NO_MERCHANT_CONTACT = {"DSP-FR-01", "DSP-FR-02", "DSP-FR-03", "DSP-AC-02"}
# Codes whose story the cardholder tells in the first person about paying, so a
# first-person channel sentence ("I ordered it online") fits.
FIRST_PERSON_TYPE = {"DSP-AC-01", "DSP-AP-01", "DSP-GS-01", "DSP-GS-02", "DSP-GS-03", "DSP-GS-04",
                     "DSP-GS-05", "DSP-GS-08", "DSP-RC-02"}
GOODS = {
    "Northfield Electronics": ["laptop", "pair of headphones"], "Voltmere Tech": ["tablet", "smart speaker"],
    "Pixelgrove Store": ["games console", "camera"], "Circuitry Outlet": ["monitor", "printer"],
    "Brightwire Audio": ["soundbar", "pair of earbuds"], "Brightloom Home Goods": ["table lamp", "set of bed linen"],
    "Cedar & Pine Outfitters": ["rain jacket", "pair of hiking boots"], "Marlow Shoe Co": ["pair of boots", "pair of trainers"],
    "Tidewater Apparel": ["winter coat", "pair of jeans"], "Quillmark Office Supply": ["desk chair", "filing cabinet"],
    "Fernhill Garden Center": ["garden bench", "patio set"],
    "Fernhill Garden Centre": ["garden bench", "patio set"],
}
# Damage and listing mismatches a cardholder reports, per kind of item, so a pair of
# headphones never arrives "with a cracked screen".
DAMAGE = {
    "laptop": ["the screen was cracked", "it will not switch on", "two keys were missing and the hinge was bent"],
    "pair of headphones": ["the headband was snapped", "the left side makes no sound"],
    "tablet": ["the screen was cracked", "it will not charge"],
    "smart speaker": ["it will not power on", "the casing was split"],
    "games console": ["the disc drive rattles and will not read discs", "it switches off after a few minutes"],
    "camera": ["the lens would not extend", "the battery door was broken off"],
    "monitor": ["the panel had a crack across one corner", "half the screen stays black"],
    "printer": ["the paper tray was snapped", "it shows a fault light and will not print"],
    "soundbar": ["the casing was dented and it buzzes", "it will not pair with anything"],
    "pair of earbuds": ["the charging case will not close", "one earbud does not charge"],
    "table lamp": ["the shade was crushed and the base cracked"], "set of bed linen": ["it was torn and stained"],
    "rain jacket": ["the zip was broken", "the seams had split"], "pair of hiking boots": ["one sole was coming away"],
    "pair of boots": ["one heel was split"], "pair of trainers": ["they were scuffed and the box was crushed"],
    "winter coat": ["the lining was torn", "the zip was broken"], "pair of jeans": ["they had a tear on one leg"],
    "desk chair": ["the gas lift was bent", "one of the castors was snapped off"],
    "filing cabinet": ["the side was dented so the drawers will not close"],
    "garden bench": ["one of the legs was snapped", "two slats were split"],
    "patio set": ["the table glass was shattered", "one chair frame was bent"],
}
# What each item costs, so a laptop is never cheaper than a pair of headphones.
GOOD_PRICE = {
    "laptop": (420, 1800), "pair of headphones": (60, 380), "tablet": (180, 1100), "smart speaker": (60, 320),
    "games console": (280, 650), "camera": (350, 1800), "monitor": (150, 900), "printer": (60, 420),
    "soundbar": (150, 900), "pair of earbuds": (60, 280), "table lamp": (25, 160), "set of bed linen": (40, 220),
    "rain jacket": (60, 280), "pair of hiking boots": (90, 260), "pair of boots": (70, 260),
    "pair of trainers": (45, 180), "winter coat": (90, 450), "pair of jeans": (30, 140),
    "desk chair": (90, 450), "filing cabinet": (80, 300), "garden bench": (120, 450), "patio set": (220, 450),
}
MISMATCH = {
    "electronics": ["it is an older model than the one listed", "it is the refurbished version, not the new one I paid for",
                    "it has half the storage the listing stated", "it is a US-plug version with no adapter"],
    "retail": ["it is a different size and colour from the listing", "the material is not what the listing said",
               "it is a cheaper version of the one in the photos"],
}
# What "never happened" means for each kind of booked service.
NOT_PROVIDED = {
    "Silverline Moving Co": "The movers never turned up on the booked day.",
    "Greenleaf Lawn Care": "Nobody came to do the work on the booked day.",
    "Ridgeway Auto Repair": "When I took the car in on the booked day they had no slot for me, and the work was never done.",
    "Summit Photography Studio": "The photographer did not come to the session.",
    "Evergreen Event Tickets": "The event was cancelled and I have had no refund for the tickets.",
    "Skyreach Air": "The flight was cancelled and they did not rebook me.",
    "Lumen Coach Lines": "The coach was cancelled and no replacement was offered.",
    "Bayside Suites Hotel": "When I arrived the hotel had no record of my booking and no room for me.",
    "Meridian Car Rental": "There was no car for me at the desk when I arrived.",
}


def rail_ok(code: str, rail: str) -> bool:
    r = taxonomy()[code]["rail"]
    return r == "both" or r == rail


# ------------------------------------------------------------------ merchants

MERCHANTS = {
    "restaurant": (["Harborview Bistro", "Saltgrass Kitchen", "Copperleaf Grill", "Juniper Noodle Bar",
                    "Lantern Street Diner", "Orchard Table Cafe"], 18, 240),
    "electronics": (["Northfield Electronics", "Voltmere Tech", "Pixelgrove Store", "Circuitry Outlet",
                     "Brightwire Audio"], 60, 1800),
    "retail": (["Brightloom Home Goods", "Cedar & Pine Outfitters", "Marlow Shoe Co", "Tidewater Apparel",
                "Quillmark Office Supply", "Fernhill Garden Center"], 20, 450),
    "travel": (["Skyreach Air", "Lumen Coach Lines", "Bayside Suites Hotel", "Meridian Car Rental"], 120, 1900),
    "subscription": (["Cedarline Streaming", "Pinecrest Fitness Club", "Readwise Digital Magazines",
                      "Cloudnest Storage Plan", "Kettlebell Online Coaching"], 8, 90),
    "services": (["Ridgeway Auto Repair", "Silverline Moving Co", "Greenleaf Lawn Care", "Evergreen Event Tickets",
                  "Summit Photography Studio"], 60, 1500),
    "grocery": (["Fieldstone Market", "Corner Basket Grocery", "Hearth & Harvest Foods"], 12, 220),
    "fuel": (["Roadmark Fuel", "Prairie Gas & Go"], 20, 110),
}
CODE_CATEGORIES = {
    "DSP-AC-01": ["restaurant", "retail", "services"], "DSP-AP-01": ["restaurant", "retail", "electronics", "travel"],
    "DSP-AP-02": ["restaurant", "retail", "services"], "DSP-FR-01": ["electronics", "retail", "travel"],
    "DSP-FR-02": ["electronics", "retail", "fuel", "grocery"], "DSP-FR-03": ["electronics", "retail", "fuel"],
    "DSP-FR-05": ["electronics", "retail", "subscription"], "DSP-GS-01": ["electronics", "retail"],
    "DSP-GS-02": ["services", "travel"], "DSP-GS-03": ["electronics", "retail"], "DSP-GS-04": ["retail"],
    "DSP-GS-05": ["electronics", "retail"], "DSP-GS-06": ["subscription"], "DSP-GS-07": ["subscription"],
    "DSP-GS-08": ["services", "retail"], "DSP-RC-01": ["retail", "electronics", "travel"],
    "DSP-RC-02": ["retail", "electronics"], "DSP-AC-02": ["atm"],
}
PREFIXES = {"restaurant": ["", "", "TST* ", "SQ *"], "retail": ["", "", "SQ *"], "services": ["", "SQ *"],
            "electronics": ["", ""], "travel": ["", ""], "subscription": ["", "PAYPAL *"], "grocery": [""],
            "fuel": [""], "online": ["", "PAYPAL *", "SP "]}
ATM_OWNERS = ["FIRST EXAMPLE BANK", "CITYLINE ATM NETWORK", "CORNERCASH ATM"]


def descriptor(rng: random.Random, name: str, city: str, state: str, cnp: bool, cat: str = "retail",
               cache: dict | None = None) -> str:
    """The merchant's statement descriptor. One per merchant per packet (cache), so a
    merchant never shows under two acquirers in the same month."""
    if cache is not None and name in cache:
        return cache[name]
    out = _descriptor(rng, name, city, state, cnp, cat)
    if cache is not None:
        cache[name] = out
    return out


def _descriptor(rng: random.Random, name: str, city: str, state: str, cnp: bool, cat: str) -> str:
    base = name.upper().replace("&", "AND").replace("'", "")
    if rng.random() < 0.35 and len(base) > 16:
        base = base[:rng.randint(14, 18)].rstrip()
    # A card-not-present merchant shows a web address or a service phone in the city
    # field, never the cardholder's own town (review round 15: a "website" fraud on a
    # plain local descriptor).
    if cnp:
        tail = rng.choice([f"{base.split()[0].lower()}.example {state}", f"555-01{rng.randint(0, 99):02d} {state}",
                           f"WWW.{base.split()[0]}.EXAMPLE"])
    else:
        tail = rng.choice([f"{city.upper()} {state}", f"{city.upper()[:11]} {state}", f"{city.upper()} {state}",
                           f"#{rng.randint(100, 9999)} {state}"])
    prefixes = PREFIXES["online"] if cnp and cat in ("retail", "electronics") else PREFIXES.get(cat, [""])
    return f"{rng.choice(prefixes)}{base} {tail}".strip()


# ------------------------------------------------------------------ rules stage

US_HOLIDAYS = {_dt.date.fromisoformat(d) for d in (
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
    "2026-10-12", "2026-11-11", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06",
    "2027-10-11", "2027-11-11", "2027-11-25", "2027-12-24")}


def _bank_day(d: _dt.date, market: str) -> _dt.date:
    """The first bank business day on or after d (a bank letter is never dated on a Sunday or holiday)."""
    while not is_business_day(d, market):
        d += _dt.timedelta(days=1)
    return d


def add_business_days(start: _dt.date, days: int) -> _dt.date:
    """Same definition as labs/lab03a_disputes/rules.py: Monday to Friday minus US federal holidays."""
    current, added = start, 0
    while added < days:
        current += _dt.timedelta(days=1)
        if current.weekday() < 5 and current not in US_HOLIDAYS:
            added += 1
    return current


def _d(value: str) -> _dt.date | None:
    try:
        return _dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def regulation_for(code: str, rail: str, locale: str) -> tuple[str, str]:
    label = taxonomy().get(code)
    if label is None or rail not in ("debit", "credit"):
        return UNKNOWN, ""
    want, part = ("Reg E", "1005") if rail == "debit" else ("Reg Z", "1026")
    if locale != "US" or want not in str(label.get("regulation") or ""):
        return "Card network rules", ""
    refs = [r.strip() for r in str(label.get("reg_ref") or "").split(";") if part in r]
    return want, "; ".join(refs)


def dispute_rules(facts: dict) -> dict:
    """Clocks per disputed transaction, from extracted facts and the codes.

    facts: card_rail, statement_date, first_deposit_date, notice_date, locale and
    transactions: [{code, transaction_date, transaction_type}]. Teaching
    simplifications, not legal advice:
    - Reg E, 12 CFR 1005.11: notice within 60 days of the statement (b)(1)(i);
      investigate or provisionally credit within 10 business days (c)(1), (c)(2);
      20 business days when the transfer was within 30 days after the first
      deposit (c)(3)(i); resolve within 45 days, or 90 days for a point-of-sale
      debit card transaction or a transfer within 30 days after the first
      deposit (c)(3)(ii). Out-of-state transfers also get 90 days, but the packet
      has no initiation-state fact, so the earlier deadline is kept (safe default).
    - Reg Z, 12 CFR 1026.13: notice within 60 days of the statement (b)(1);
      acknowledge within 30 days (c)(1); resolve within two complete billing
      cycles and never more than 90 days (c)(2); the 90-day bound is used.
      1026.12(c) quality claims have no 1026.13 clock.
    Unknown inputs give UNKNOWN, never a later deadline.
    Each transaction's clocks start from its own notice: the earliest contact that
    names it (tx notice_date), which is later than the case notice when a later
    contact adds the transaction (F529). The row then records that notice_date.
    """
    rail, locale = facts.get("card_rail", UNKNOWN), facts.get("locale", "US")
    statement, case_notice = _d(facts.get("statement_date")), _d(facts.get("notice_date"))
    first_dep = _d(facts.get("first_deposit_date"))
    out = []
    for tx in facts.get("transactions", []):
        notice = _d(tx.get("notice_date")) or case_notice
        reg, ref = regulation_for(tx.get("code"), rail, locale)
        row = {"code": tx.get("code"), "regulation": reg, "reg_ref": ref}
        if notice != case_notice:
            row["notice_date"] = notice.isoformat()
        if reg not in ("Reg E", "Reg Z"):
            out.append(row)
            continue
        if ("1005.11" if reg == "Reg E" else "1026.13") not in ref:
            row.update(statement_deadline=NOT_APPLICABLE, notice_timely=NOT_APPLICABLE)
            out.append(row)
            continue
        deadline = statement + _dt.timedelta(days=60) if statement else None
        row["statement_deadline"] = deadline.isoformat() if deadline else UNKNOWN
        row["notice_timely"] = (UNKNOWN if not (deadline and notice) else "yes" if notice <= deadline else "no")
        if notice is None:
            row["resolve_by"] = UNKNOWN
            out.append(row)
            continue
        if reg == "Reg E":
            txd = _d(tx.get("transaction_date"))
            if first_dep and txd:
                new_account = "yes" if _dt.timedelta(0) <= txd - first_dep <= _dt.timedelta(days=30) else "no"
            else:
                new_account = UNKNOWN
            pos = "yes" if tx.get("transaction_type") == "point_of_sale" else (
                UNKNOWN if tx.get("transaction_type") == UNKNOWN else "no")
            row["new_account"] = new_account
            row["pos_debit"] = pos
            row["provisional_credit_by"] = add_business_days(notice, 20 if new_account == "yes" else 10).isoformat()
            long_ = new_account == "yes" or pos == "yes"
            row["resolve_by"] = (notice + _dt.timedelta(days=90 if long_ else 45)).isoformat()
        else:
            row["acknowledge_by"] = (notice + _dt.timedelta(days=30)).isoformat()
            row["resolve_by"] = (notice + _dt.timedelta(days=90)).isoformat()
        out.append(row)
    return {"transactions": out}


# ------------------------------------------------------------------ claims and gold


class Claims:
    """Values documents state for each output path, resolved by the prompt's rules."""

    def __init__(self) -> None:
        self.items: dict[str, list[tuple[int, str, str]]] = {}
        self.superseded: set[int] = set()  # documents a later document says it replaces
        # A second copy of an attachment adds nothing (prompt rule; lead answer Q63): it is
        # never a source and never listed in consistency, even where the original conflicts.
        self.copies: set[int] = set()

    def add(self, path: str, doc: int, value: str, role: str) -> None:
        self.items.setdefault(path, []).append((doc, value, role))

    def resolve(self, path: str, authority: list[str], rule: str, consistency: list) -> dict:
        """Gold for path. The first authority role that states the field decides it
        (its lowest k; a role named latest_* takes its highest k, the replacing
        document, but only when the documents disagree: a later document that
        repeats the same value replaces nothing, so the lowest k states it).
        With no authority, the lowest k decides. Every document that states a
        different value is a real conflict and goes to consistency."""
        claims = [c for c in self.items.get(path, []) if c[0] not in self.copies]
        if not claims:
            return sv(UNKNOWN, None)
        agree = len({c[1] for c in claims}) == 1
        if agree and any(c[0] not in self.superseded for c in claims):
            # A replaced document is no longer a source, even where its replacement repeats it.
            claims = [c for c in claims if c[0] not in self.superseded]
        chosen = None
        for role in authority:
            if agree and role.startswith("latest"):
                continue
            hits = [c for c in claims if c[2] == role]
            if hits:
                chosen = max(hits) if role.startswith("latest") else min(hits)
                break
        if chosen is None:
            chosen = min(claims)
        value, doc = chosen[1], chosen[0]
        diff = sorted({c[0] for c in claims if c[1] != value})
        if diff:
            consistency.append({"field": path, "documents": sorted(set(diff) | {doc}),
                                "authoritative_document": doc, "rule": rule or "Lowest document that states it."})
        return sv(value, doc)


# ------------------------------------------------------------------ text helpers

LABEL_CREATED = "The tracking page still says label created."
FILLER_CUSTOMER = [
    "This has caused me a lot of stress and I would like it resolved.",
    "I have been a customer for years and this is the first time I have had to do this.",
    "Please let me know what else you need from me.",
    "I would appreciate it if someone could look into this quickly.",
    "I am travelling for work next week but can be reached by email.",
    "Can you confirm you have received this and tell me what happens next?",
    "Will the money be put back while you look into it?",
    "The best way to reach me is my mobile, any time after 5pm.",
    "How long does this usually take?",
    "I would rather sort this out by email if possible.",
    # wider variants so packets do not share one cardholder voice (review round 16)
    "If you need a copy of anything, tell me and I will send it over.",
    "Could someone please get back to me on this, as it is a fair amount of money.",
    "I am happy to answer any questions, just let me know.",
    "I need this money back before my next bill is due.",
    "Is there a form I need to fill in, or is this enough?",
    "Please keep me updated, I would prefer email to letters.",
    "I just want this put right as soon as possible.",
    "Thank you for looking into this for me.",
    "I can be reached on my phone during the day if anything is unclear.",
    "Do I need to do anything else at this point?",
]
FRAUD_CODES = {"DSP-FR-01", "DSP-FR-02", "DSP-FR-03", "DSP-FR-05"}
# Fraud stories in which the cardholder still holds the card (never paired with a stolen card).
STILL_HAVE_CARD = {"DSP-FR-01", "DSP-FR-03"}
# Counterfeit claims fit branded clothing and shoes, not a garden center (review round 17).
COUNTERFEIT_SELLERS = {"Cedar & Pine Outfitters", "Marlow Shoe Co", "Tidewater Apparel"}
# Lines that fit only some cases: fraud (the card was misused), statement-found
# (the cardholder first saw the charge on the statement) and merchant-dealt (the
# cardholder bought something and tried the merchant first).
FILLER_FRAUD = ["I check my account every week and I am careful with my card.",
                "I have also changed my online banking password just in case.",
                "I have checked with everyone in my household and nobody else uses this card."]
FILLER_STATEMENT = ["Honestly I am frustrated, because I only noticed this when I was going through my statement."]
STATEMENT_FOUND = (FRAUD_CODES - {"DSP-FR-02"}) | {"DSP-AP-01", "DSP-AC-01", "DSP-RC-01", "DSP-RC-02", "DSP-GS-06", "DSP-AP-02"}
FILLER_MERCHANT = ["I keep my receipts, so I can send anything you need.",
                   "I tried to sort this out myself first but I am getting nowhere."]


def filler_pool(codes: set[str]) -> list[str]:
    """Customer small talk that fits every disputed charge in the case."""
    pool = list(FILLER_CUSTOMER)
    if codes <= FRAUD_CODES:
        # A family-use claim names who used the card, so no "nobody else uses this card"
        # (review round 19, a-code-r3train-0405).
        pool += [x for x in FILLER_FRAUD if not ("DSP-FR-05" in codes and "household" in x)]
    if codes <= STATEMENT_FOUND:
        pool += FILLER_STATEMENT
    if not codes & (FRAUD_CODES | {"DSP-AC-02"}):
        pool += FILLER_MERCHANT
    return pool
DETAIL = {
    "DSP-FR-01": ["I have never shopped with {who} and I have no account with them.",
                  "I had never heard of {who} until I saw the charge.",
                  "{who} is not a company I have ever dealt with.",
                  "I only noticed when I went through my statement.",
                  "Please block the card number and send me a new card.",
                  "Can you stop the card and issue a new number?",
                  "I have not shared my card details with anyone and I have not lost my card.",
                  "The only places I use this card online are a couple of shops I know."],
    "DSP-FR-02": ["I reported the theft to the police and have a crime reference.",
                  "I have not used the card since it was stolen.",
                  "I only realised the wallet was gone when I got home.",
                  "My driving licence was in the wallet too."],
    "DSP-FR-03": ["The card has been in my wallet the whole time.",
                  "I was at work all that day, nowhere near the store.",
                  "A friend said card skimmers were found at fuel stations near me."],
    "DSP-FR-05": ["He has admitted it and I have taken the card back.", "I want it reversed; I never agreed to it."],
    "DSP-AC-01": ["I kept the receipt, which shows the correct total.", "I only noticed the difference when it posted."],
    "DSP-AC-02": ["The screen said the transaction could not be completed.", "There was nobody else at the machine."],
    "DSP-AP-01": ["Both charges are for exactly the same amount.", "I think the payment went through twice.",
                  "It looks like their system processed my card twice.",
                  "I only authorised one payment.",
                  "The second one posted shortly after the first."],
    "DSP-AP-02": ["I have the cash receipt from the till.", "The cashier said the card payment had failed, so I paid cash."],
    "DSP-GS-01": ["The order number was ORD-{ref} and delivery was promised within a week.",
                  LABEL_CREATED],
    "DSP-GS-02": ["I waited all day and nobody came.", "The booking reference was BK-{ref}."],
    "DSP-GS-03": ["I have photos of what arrived next to the listing.", "I offered to send it back at my own cost."],
    "DSP-GS-04": ["The stitching and labels are obviously fake.", "I compared it with a genuine one in a shop.",
                  "The logos are printed on, not sewn like the real ones."],
    "DSP-GS-05": ["I took photos before I sent it back.", "The courier's box was crushed on one side."],
    "DSP-GS-06": ["I cancelled through their website and got a confirmation email.",
                  "I have not used the account since I cancelled."],
    "DSP-GS-07": ["Nothing on the sign-up page said the trial would turn into a paid plan.",
                  "I never logged in after the first day."],
    "DSP-GS-08": ["I would like at least part of my money back.", "Other customers have posted similar complaints."],
    "DSP-RC-01": ["They gave me a refund reference and said it would take five days.", "It still has not appeared."],
    "DSP-RC-02": ["I have the courier's drop-off receipt for the return.", "The return was well within their 30-day window."],
}
# Detail lines that do one job; a packet carries at most one of each group.
SAME_FUNCTION = [{"Please block the card number and send me a new card.", "Can you stop the card and issue a new number?"},
                 {"I only noticed when I went through my statement.",
                  "Honestly I am frustrated, because I only noticed this when I was going through my statement."}]
# Detail lines that name a document the cardholder holds. They stay only when the packet
# attaches that document for the charge; otherwise the cardholder offers to send it
# (review round 15: "I kept the receipt" with no receipt, a "drop-off receipt" next
# to an order confirmation).
HOLDS_DOC = {"I kept the receipt, which shows the correct total.": ("Receipt", "I can send the receipt, which shows the correct total."),
             "I have the cash receipt from the till.": ("Receipt", "I can send you the cash receipt from the till."),
             "I have the courier's drop-off receipt for the return.": (None, "I can send the courier's drop-off receipt for the return.")}
# Detail lines that only fit a business that comes to the cardholder.
COME_TO_YOU = {"I waited all day and nobody came.": {"Silverline Moving Co", "Greenleaf Lawn Care",
                                                     "Summit Photography Studio"}}
# Detail lines that read wrong after several charges.
SINGLE_ONLY = {"Both charges are for exactly the same amount.", "The courier's box was crushed on one side.",
               "It looks like their system processed my card twice.", "I only authorised one payment.",
               "The second one posted shortly after the first.",
               "I think the payment went through twice.", "The booking reference was BK-{ref}.",
               "I compared it with a genuine one in a shop.",
               "The order number was ORD-{ref} and delivery was promised within a week."}
TYPE_PHRASES = {
    "pos": ["I paid at the till by tapping my card", "I paid in person with chip and PIN",
            "I paid at the counter with my card"],
    "cnp": ["I ordered it online", "it was an online order on their website", "I placed the order by phone"],
}
TYPE_PHRASES_PLURAL = {"pos": "I paid for all of them in person with my card",
                       "cnp": "they were all online orders"}
# A booked service is not paid at a till or ordered (review round 18, a-code-r3train-1913:
# "I paid at the counter with my card" for a moving booking).
TYPE_PHRASES_BOOKED = {
    "pos": ["I paid in person with my card", "I paid on their card reader"],
    "cnp": ["I booked it online", "I booked on their website", "I booked it by phone"],
}
TYPE_PHRASES_BOOKED_PLURAL = {"pos": "I paid for all of them in person with my card",
                              "cnp": "they were all booked online"}


def _join(parts: list[str]) -> str:
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def _ref(it: dict) -> str:
    """One charge as the cardholder names it: merchant, then amount and date when stated."""
    bits = [it["tx"]["brand"]]
    if it["amt"]:
        bits.append(f"for {it['amt']}")
    if it["date"]:
        bits.append(f"on {it['date']}")
    return " ".join(bits)


def _refs(items: list[dict], pairs: bool = False) -> str:
    """Several charges as the cardholder lists them, each merchant named once
    (review round 14: "Roadmark Fuel, Roadmark Fuel on February 5, 2026").
    Charges with a stated date come first, so a date after the last merchant is never
    read as the date of every merchant before it (review round 17). pairs: each charge
    is a separate duplicated purchase."""
    by: dict[str, list[dict]] = {}
    for it in sorted(items, key=lambda it: not it["date"]):
        by.setdefault(it["tx"]["brand"], []).append(it)
    out = []
    for brand, its in by.items():
        if len(its) == 1:
            out.append(_ref(its[0]))
            continue
        count = {2: "two", 3: "three", 4: "four"}.get(len(its), str(len(its)))
        details = [" ".join(b for b in ((it["amt"] or ""), (f"on {it['date']}" if it["date"] else "")) if b)
                   for it in its]
        details = [d for d in details if d]
        if pairs:
            out.append(f"{brand} ({count} separate purchases"
                       + (f": {_join(details)}" if len(details) == len(its) else "") + ")")
        elif not details:
            out.append(f"{brand} ({count} charges)")
        elif len(details) == len(its):
            out.append(f"{brand} ({count} charges: {_join(details)})")
        else:
            out.append(f"{brand} ({count} charges, one of them {details[0]})")
    return _join(out)


def _paras(rng: random.Random, lines: list[str]) -> str:
    """A written contact in short paragraphs, not one run-on block of claims (review round 18, 1913)."""
    out, i = [], 0
    while i < len(lines):
        n = len(lines) - i if len(lines) - i <= 3 else rng.choice([2, 3])
        out.append(" ".join(lines[i:i + n]))
        i += n
    return "\n\n".join(out)


def _goods(rng: random.Random, tx: dict) -> str:
    return tx.get("good") or rng.choice(GOODS.get(tx["brand"], ["order"]))


FR01_STILL_HAVE = ["I still have my card, so someone must have used the card number online.",
                   "My card is still in my wallet; it looks like my card details were used on a website.",
                   "The card has not left my possession, so someone must have used my details to buy online.",
                   "I have the card with me, so someone is using the number for online orders.",
                   "Nobody else has the card, so these must be online orders. I can only think the number was taken in a data breach.",
                   "I've still got the card, so it must have been used over the internet or by phone."]


def _fresh(rng: random.Random, options: list[str], said: set | None) -> str:
    """One of the options, preferring one this packet has not used yet, so two contacts
    from one cardholder do not repeat a sentence word for word (review round 15)."""
    pool = [o for o in options if said is None or o not in said] or options
    out = rng.choice(pool)
    if said is not None:
        said.add(out)
    return out


def group_story(rng: random.Random, code: str, items: list[dict],
                used: set | None = None, said: set | None = None,
                attached: dict | None = None) -> tuple[list[str], set[int]]:
    """The cardholder's account of every disputed charge with one code, told once.

    items: [{"tx", "ti", "amt", "date", "type"}]. said: sentences already used in this
    packet. attached: case index -> title of the proof document the packet attaches.
    Returns the sentences and the case indexes whose transaction type the sentences state."""
    many = len(items) > 1
    refs = _refs(items)
    s: list[str] = []
    typed: set[int] = set()
    if code == "DSP-FR-01":
        s.append(rng.choice([f"I do not recognise {'the charges' if many else 'the charge'} from {refs}.",
                             f"There {'are charges' if many else 'is a charge'} from {refs} that I did not make.",
                             f"{'Charges' if many else 'A charge'} from {refs} {'are' if many else 'is'} not mine."]))
        s.append(_fresh(rng, FR01_STILL_HAVE, said))
        typed = {it["ti"] for it in items}
    elif code == "DSP-FR-02":
        s.append(rng.choice([f"My wallet was stolen and the thief used my card in person at {refs}.",
                             f"My bag was stolen with my wallet in it, and the card was then used in shops: {refs}.",
                             f"After my wallet was stolen, someone used my card in store at {refs}."]))
        s.append("I did not make any of these purchases." if many else "I did not make this purchase.")
        # The report of a theft asks for the block at once (review round 22, a-extract-r3train-0535).
        s.append(rng.choice(["Please block the card straight away.", "Please block the card and send me a new one.",
                             "I need the card blocked as soon as possible."]))
        typed = {it["ti"] for it in items}
    elif code == "DSP-FR-03":
        s.append(f"I see in-store purchases at {refs} that I did not make.")
        s.append(rng.choice(["My card never left my possession, so I think it was copied at a card reader.",
                             "I still have the card; it must have been cloned."]))
        typed = {it["ti"] for it in items}
    elif code == "DSP-FR-05":
        how = ""
        if all(it["type"] for it in items) and len({it["tx"]["kind"] for it in items}) == 1:
            how = " in the store" if items[0]["tx"]["kind"] == "pos" else " on their website"
            typed = {it["ti"] for it in items}
        s.append(f"My teenage son used my card{how} without my permission to pay {refs}. I did not authorise "
                 + ("these payments." if many else "it."))
    elif code == "DSP-AC-01":
        for it in items:
            s.append(f"I was charged the wrong amount at {_ref(it)}. The bill I agreed was {it['tx']['agreed_say']}"
                     + rng.choice([", but more was posted.", ", and the posted amount is higher."]))
    elif code == "DSP-AC-02":
        s.append(f"I tried to withdraw cash at an ATM ({refs}). The machine debited my account but no cash came out."
                 if not many else
                 f"I tried to withdraw cash at ATMs several times ({refs}). Each time my account was debited but no cash came out.")
    elif code == "DSP-AP-01":
        if many:
            # one pair per purchase, never "charged twice by X (two charges: a and b)" when
            # the statement shows two separate pairs (review round 17)
            s.append(f"Each of these payments was taken twice: {_refs(items, pairs=True)}. I only made each purchase"
                     " once, so the second charge in each pair is wrong.")
        else:
            # varied wording so packets do not share one sentence (review round 18, reviewer AA)
            s.append(rng.choice([
                f"I was charged twice by {refs}. I only made one purchase, so the second charge is the wrong one.",
                f"{refs} took the payment twice. I bought once, so please reverse the second charge.",
                f"My card was charged two times by {refs} for a single purchase. The repeat charge is the one I am disputing.",
                f"There are two identical charges from {refs}, but I only paid once. The later one should not be there.",
                # no "statement" here: with a pending screen, story lines that name a statement are dropped
                f"I paid {refs} once, yet the same charge shows twice on my account. Please remove the duplicate."]))
    elif code == "DSP-AP-02":
        s.append(f"I paid in cash at {refs}, but {'each of them' if many else 'they'} also charged my card.")
    elif code == "DSP-GS-01":
        for n, it in enumerate(items):
            g = _goods(rng, it["tx"])
            if n == 0:
                s.append(rng.choice([f"I paid {_ref(it)} for a {g} that never arrived.",
                                     f"My {g} from {_ref(it)} has not been delivered.",
                                     f"The {g} I bought from {_ref(it)} never turned up."]))
            else:
                art = "an" if g[0] in "aeiou" else "a"
                s.append(rng.choice([f"I also ordered {art} {g} from {_ref(it)}, and that has not arrived either.",
                                     f"A second order, {art} {g} from {_ref(it)}, has not come either.",
                                     f"Separately, my {g} order with {_ref(it)} has not been delivered."]))
    elif code == "DSP-GS-02":
        s.append(f"I paid {refs} for {'bookings' if many else 'a booking'} that never happened.")
        s += [NOT_PROVIDED.get(b, "The booking was not honoured.")
              for b in dict.fromkeys(it["tx"]["brand"] for it in items)]
    elif code == "DSP-GS-03":
        left = {k: rng.sample(v, len(v)) for k, v in MISMATCH.items()}
        for n, it in enumerate(items):
            g = _goods(rng, it["tx"])
            kind = "electronics" if it["tx"]["cat"] == "electronics" else "retail"
            why = left[kind].pop() if left[kind] else rng.choice(MISMATCH[kind])
            if n == 0:
                s.append(rng.choice([f"The {g} from {_ref(it)} is not what the listing described: {why}.",
                                     f"The {g} I ordered from {_ref(it)} does not match the listing; {why}."]))
            else:
                s.append(f"I have a similar problem with the {g} from {_ref(it)}: {why}.")
    elif code == "DSP-GS-04":
        s.append(f"The goods from {refs} are fake copies, not the genuine branded items I paid for.")
    elif code == "DSP-GS-05":
        for n, it in enumerate(items):
            g = _goods(rng, it["tx"])
            dmg = rng.choice(DAMAGE.get(g, ["it was broken when it arrived"]))
            if n == 0:
                s.append(f"The {g} from {_ref(it)} arrived damaged: {dmg}."
                         + ((" I refused both deliveries and sent them back." if len(items) == 2
                    else " I refused every delivery and sent them back.") if many
                            else rng.choice([" I refused it and sent it back.", " I sent it straight back."])))
            else:
                s.append(f"The {g} from {_ref(it)} was damaged too: {dmg}.")
    elif code == "DSP-GS-06":
        brands = sorted({it["tx"]["brand"] for it in items})
        if any(it["amt"] or it["date"] for it in items):
            s.append(f"I cancelled my {_join(brands)} subscription{'s' if len(brands) > 1 else ''},"
                     f" but I was still charged: {refs}.")
        else:   # nothing to list after a colon
            s.append(f"I cancelled my {_join(brands)} subscription{'s' if len(brands) > 1 else ''},"
                     f" but {'they' if len(brands) > 1 else brands[0]} still charged me.")
        typed = {it["ti"] for it in items}
    elif code == "DSP-GS-07":
        s.append(f"I signed up for a free trial and it turned into a paid plan without my agreement: {refs}.")
        typed = {it["ti"] for it in items}
    elif code == "DSP-GS-08":
        for it in items:
            what = "the service" if it["tx"]["cat"] == "services" else "the " + _goods(rng, it["tx"])
            s.append(f"I used {what} from {_ref(it)}, but the quality was poor and I am unhappy with it.")
    elif code == "DSP-RC-01":
        for it in items:
            amount = f" of {it['amt']}" if it["amt"] else ""
            s.append(f"{it['tx']['brand']} confirmed a refund{amount} for my purchase"
                     f"{' on ' + it['date'] if it['date'] else ''}, but it has not appeared on my account.")
    elif code == "DSP-RC-02":
        s.append(f"I returned my {'purchases' if many else 'purchase'} ({refs}) under the return policy,"
                 " and I have not been credited.")
    if code in FIRST_PERSON_TYPE and not typed:
        kinds = {it["tx"]["kind"] for it in items}
        if all(it["type"] for it in items) and len(kinds) == 1 and kinds <= {"pos", "cnp"}:
            k = kinds.pop()
            used = set() if used is None else used
            booked = any(it["tx"]["cat"] in ("services", "travel") for it in items)
            single, plural = ((TYPE_PHRASES_BOOKED, TYPE_PHRASES_BOOKED_PLURAL) if booked
                              else (TYPE_PHRASES, TYPE_PHRASES_PLURAL))
            options = [plural[k]] if many else [x for x in single[k] if x not in used]
            if not options or options[0] in used:
                how = ("booked online" if booked else "an online order") if k == "cnp" else "paid in person with my card"
                phrase = f"the {_join(sorted({it['tx']['brand'] for it in items}))} payment was {how}"
            else:
                phrase = rng.choice(options)
            used.add(phrase)
            s.append(phrase[0].upper() + phrase[1:] + ".")
            typed = {it["ti"] for it in items}
    who = _join(sorted({it["tx"]["brand"] for it in items}))
    details = [d for d in DETAIL.get(code, []) if not (many and d in SINGLE_ONLY)
               and not (d in COME_TO_YOU and any(it["tx"]["brand"] not in COME_TO_YOU[d] for it in items))
               and not (d == LABEL_CREATED and any(it["tx"].get("part_delivered") for it in items))]
    fresh = [d for d in details if said is None or d not in said]
    details = fresh or details
    picked = rng.sample(details, k=min(len(details), rng.randint(1, 2)))
    # one sentence per function: never "stop the card" and "block the card" together (review round 17)
    kept: list[str] = []
    for d in picked:
        grp = next((g for g in SAME_FUNCTION if d in g), {d})
        if not any(x in grp for x in kept) and not (said is not None and any(x in said for x in grp - {d})):
            kept.append(d)
    picked = kept or picked[:1]
    if said is not None:
        said.update(picked)
    for d in picked:
        if d in HOLDS_DOC:
            title, offer = HOLDS_DOC[d]
            if title is None or not any((attached or {}).get(it["ti"]) == title for it in items):
                d = offer
        s.append(d)
    # A failed card attempt at the till states a card-present purchase (review round 20,
    # a-extract-r3train-2217: "The cashier said the card payment had failed" left UNKNOWN).
    if code == "DSP-AP-02" and any("cashier" in x for x in s):
        typed = {it["ti"] for it in items}
    ref = f"{rng.randint(100000, 999999)}"
    if len(items) == 1 and any("ORD-{ref}" in x for x in s):
        # The merchant's reply quotes the same order number (review round 16, a-extract-r3train-1461).
        ref = items[0]["tx"].setdefault("order_ref", ref)
    return [x.replace("{who}", who).replace("{ref}", ref) for x in s], typed


def say_date(rng: random.Random, d: _dt.date, locale: str) -> str:
    styles = ["uk", "short", "iso"] if locale == "UK" else ["us", "long", "iso", "us_short"]
    return fmt_date(d, rng.choice(styles))


def say_amount(rng: random.Random, v: float, cur: str) -> str:
    return fmt_amount(v, cur, rng.choice([0, 0, 1, 2]))



# ------------------------------------------------------------------ generator


def _pick_codes(rng: random.Random, n: int, rail: str) -> list[str]:
    allowed = [c for c in sorted(CODE_WEIGHT) if rail_ok(c, rail)]
    weights = [CODE_WEIGHT[c] for c in allowed]
    first = rng.choices(allowed, weights=weights, k=1)[0]
    if n == 1:
        return [first]
    if rng.random() >= 0.55:
        if n > 2 and first not in FRAUD_CODES:
            # Three or more charges at unrelated merchants with one reason read as a
            # compromised card, not as several merchants failing in the same month.
            fraud = [c for c in allowed if c in FRAUD_CODES]
            first = rng.choices(fraud, weights=[CODE_WEIGHT[c] for c in fraud], k=1)[0]
        return [first] * n
    rest = rng.choices([c for c in allowed if c != first], weights=[CODE_WEIGHT[c] for c in allowed if c != first],
                       k=n - 1)
    # A cardholder rarely has more than three kinds of problem in one statement cycle
    # (review round 15: theft, non-delivery, a duplicate, a cancelled flight and a wrong
    # amount in one message); extra charges repeat a reason already given.
    kinds = list(dict.fromkeys([first] + rest))[:3]
    # A stolen card and a card still in the cardholder's hands cannot both be true in one
    # case (review round 17: "my card never left my possession" beside "my wallet was stolen").
    # Nor can a stolen card and a family member's use of it ("I have taken the card back"),
    # and a stolen wallet with two more unrelated problems reads as stacked stories
    # (review round 22, a-extract-r3train-0535): a theft case has one other problem at most.
    held = STILL_HAVE_CARD | {"DSP-FR-05"}
    if "DSP-FR-02" in kinds and set(kinds) & held:
        drop = held if first == "DSP-FR-02" else {"DSP-FR-02"}
        kinds = [c for c in kinds if c not in drop]
    if "DSP-FR-02" in kinds:
        kinds = kinds[:2] if first == "DSP-FR-02" else [first, "DSP-FR-02"]
    return [first] + [c if c in kinds else rng.choice(kinds) for c in rest]


def _case(rng: random.Random) -> dict:
    """Draw the underlying facts of one case."""
    locale = "UK" if rng.random() < 0.15 else "US"
    cur = "GBP" if locale == "UK" else "USD"
    rail = rng.choice(["debit", "credit"])
    holder = person(rng)
    addr = uk_address(rng) if locale == "UK" else us_address(rng)
    n = rng.choices([1, 2, 3, 4, 5], weights=[45, 25, 15, 9, 6])[0]
    codes = _pick_codes(rng, n, rail)
    statement = _dt.date(2026, 1, 1) + _dt.timedelta(days=rng.randint(10, 300))
    period_start = statement - _dt.timedelta(days=rng.choice([29, 30, 30, 31]))
    txs = []
    used = set()
    cache: dict = {}
    for code in codes:
        cat = rng.choice(CODE_CATEGORIES[code])
        if cat == "atm":
            brand = rng.choice(ATM_OWNERS).title()
            lo, hi = 40, 500
        else:
            names, lo, hi = MERCHANTS[cat]
            if cat == "subscription":
                # one charge per subscription in a statement period
                names = [nm for nm in names if nm not in {t["brand"] for t in txs}] or names
            if code == "DSP-GS-04":
                names = [nm for nm in names if nm in COUNTERFEIT_SELLERS]
            # one merchant, one story: a merchant never carries two different claims in a packet
            # (review round 20, a-extract-r3train-0175: a fraud claim and a no-show booking at one rental firm)
            other = {t["brand"] for t in txs if t["code"] != code}
            names = [nm for nm in names if (UK_NAMES.get(nm, nm) if locale == "UK" else nm) not in other] or names
            brand = rng.choice(names)
            if locale == "UK":
                brand = UK_NAMES.get(brand, brand)
        good = None
        if code == "DSP-AC-02":
            value = float(rng.randint(2, 25) * 20)
        elif cat == "subscription":
            # a subscription bills a list price, not a random amount
            value = rng.choice(SUBSCRIPTION_PRICES)
        elif brand in GOODS:
            # two merchants do not both fail to deliver the same item (review round 18, 1156)
            taken = {t["good"] for t in txs}
            good = rng.choice([g for g in GOODS[brand] if g not in taken] or GOODS[brand])
            glo, ghi = GOOD_PRICE[good]
            value = round(rng.uniform(max(lo, glo), min(hi, ghi)), 2)
        else:
            value = round(rng.uniform(lo, hi), 2)
        kind = CODE_TYPE.get(code) or rng.choice(["pos", "cnp"])
        if cat == "restaurant" and not CODE_TYPE.get(code):
            # a restaurant bill is paid at the table or till, never "ordered online" (review round 18)
            kind = "pos"
        elif cat == "subscription" and not CODE_TYPE.get(code):
            # a subscription is never sold at a till (review round 19, a-code-r3train-0405:
            # a digital magazine replying about "the sale in store")
            kind = "cnp"
        tdate = period_start + _dt.timedelta(days=rng.randint(1, 25))
        pdate = tdate + _dt.timedelta(days=rng.choice([0, 1, 1, 2, 3]))
        while not is_business_day(pdate, "UK" if locale == "UK" else "US"):
            pdate += _dt.timedelta(days=1)
        market = "UK" if locale == "UK" else "US"
        orig_pdate = None
        if code == "DSP-AP-01":
            orig_pdate = tdate
            while not is_business_day(orig_pdate, market):
                orig_pdate += _dt.timedelta(days=1)
            pdate = orig_pdate + _dt.timedelta(days=1)
            while not is_business_day(pdate, market):
                pdate += _dt.timedelta(days=1)
        if pdate >= statement:
            statement = pdate + _dt.timedelta(days=rng.randint(1, 5))
        city = addr["city"]
        state = addr.get("state", "GB")
        if code == "DSP-AC-02":
            desc = f"ATM WITHDRAWAL {brand.upper()} {city.upper()}"
        else:
            desc = descriptor(rng, brand, city, state, kind == "cnp", cat, cache)
        key = (desc, money_str(value))
        if key in used:
            value = round(value + 1.17, 2)
        used.add((desc, money_str(value)))
        agreed = round(value - rng.choice([5, 10, 12.5, 20, 9.99]), 2) if code == "DSP-AC-01" else None
        if agreed is not None and agreed <= 1:
            agreed = round(value / 2, 2)
        txs.append({"code": code, "brand": brand, "cat": cat, "value": value, "tdate": tdate, "pdate": pdate,
                    "desc": desc, "kind": "atm" if code == "DSP-AC-02" else kind, "agreed": agreed,
                    "agreed_say": fmt_amount(agreed, cur) if agreed else "", "orig_pdate": orig_pdate,
                    "good": good})
    # A stolen card is used by the thief after the theft, and every charge the cardholder
    # made came before it (review round 15: "thief" charges dated before the theft, and
    # the cardholder tapping the same card for weeks afterwards).
    theft = None
    stolen = [t for t in txs if t["code"] == "DSP-FR-02"]
    if stolen:
        theft = max([period_start + _dt.timedelta(days=rng.randint(14, 22))]
                    + [t["tdate"] + _dt.timedelta(days=1) for t in txs if t["code"] != "DSP-FR-02"])
        for t in stolen:
            t["tdate"] = theft + _dt.timedelta(days=rng.randint(0, 2))
            t["pdate"] = t["tdate"] + _dt.timedelta(days=rng.choice([0, 1, 1, 2]))
            while not is_business_day(t["pdate"], "UK" if locale == "UK" else "US"):
                t["pdate"] += _dt.timedelta(days=1)
            if t["pdate"] >= statement:
                statement = t["pdate"] + _dt.timedelta(days=rng.randint(1, 5))
    txs.sort(key=lambda t: (t["pdate"], t["tdate"], t["desc"]))
    return {"locale": locale, "cur": cur, "rail": rail, "holder": holder, "addr": addr, "txs": txs,
            "statement": statement, "period_start": period_start, "desc_cache": cache, "theft": theft}


CHANNELS = {"call_note": "phone", "chat": "chat", "email": "email", "letter": "letter", "web_form": "web_form",
            "app_message": "mobile_app", "branch_note": "branch"}
CONTACT_TYPES = {"call_note": "Call note", "chat": "Chat transcript", "email": "Email", "letter": "Letter",
                 "web_form": "Web dispute form", "app_message": "Secure app message", "branch_note": "Branch visit note"}
AGENTS = ["Dana R.", "Priya S.", "Marcus T.", "Elena V.", "Sam O.", "Grace L.", "Tomas K."]


CHAT_OPEN = ["Hi, thanks for contacting us. How can I help today?", "Hello, you're through to Card Services. What can I do for you?",
             "Good {part}, thanks for waiting. How can I help?", "Hi {first}, I'm {agent_first}. What can I help you with today?",
             "Thanks for getting in touch. What's the reason for your chat today?",
             "Hello and thanks for your patience. How can I help you?"]
CHAT_INTENT = ["Hi, I need to dispute something on my card.", "Hi. There are charges on my card I don't recognise or agree with.",
               "I want to raise a dispute about some card payments.", "Hello, I have a problem with some transactions.",
               "hi i need help with charges on my card", "I'd like to report a problem with payments on my account."]
CHAT_FOLLOW_UP = ["Hi, I'm following up on a dispute I already raised.", "Hello, I have an open dispute and need to add to it.",
                  "hi, it's about my existing dispute"]
FOLLOW_UP_CUES = ("following up", "chasing this", "add to my dispute", "more charges I need", "again about")
CHAT_VERIFY = {
    "address": ("Before we go on, can you confirm your full name and the first line of your address?",
                "{full}, {line1}."),
    "postcode": ("Can I take your full name and {pc_word}, please?", "{full}, {pc}"),
    "otp": ("For security I've sent a one-time code to the mobile number we hold. Can you type it in when it arrives?",
            "Ok, done."),
}
CHAT_VERIFIED = ["Thank you, you are verified.", "Thanks, that's all matched.", "Great, thanks for confirming.",
                 "Thanks, I've verified the account."]
CHAT_ASK = ["Please tell me which transactions you want to dispute and what happened.",
            "Which payments are you querying, and what went wrong?",
            "Go ahead and tell me about the transactions.",
            "Can you give me the details of the charges, the merchant and what happened?",
            "What's happened with the payments?"]
CHAT_ACKS = ["Thanks, I have noted that on the case.", "I am sorry this happened. I have added it.",
             "Thank you. Is there anything else you want to dispute?", "Got it. I can see that charge on your account.",
             "Ok, noted.", "Thanks for explaining.", "Understood, I've added that.", "Right, I can see it.",
             "Thanks. Anything else?", "Ok. Bear with me while I add that."]
CHAT_HOLD = ["Bear with me a moment while I look at the account.", "One moment please, I'm just checking.",
             "Give me a couple of minutes to pull up the transactions."]
CHAT_CARD = ["I can see the account.", "I've got your account up.", "Looking at the account now.", ""]
CHAT_CLOSE = ["I have raised a dispute for you. You will get an update by email.",
              "That's the dispute logged. We'll be in touch by email with an update.",
              "I've opened the dispute now. You'll hear from our disputes team in writing.",
              "All done, the dispute is raised. Keep an eye on your email for updates.",
              "Ok, that is submitted to our disputes team. They will contact you if they need anything else."]
CHAT_BYE = ["Thanks for your help.", "ok thank you", "Great, thanks.", "Thank you, bye.", "Cheers."]
CHAT_END = ["Chat ended by customer.", "Session closed.", "Transcript saved to case.", ""]


def _render_chat(rng: random.Random, case: dict, dstr: str, agent: str, body_lines: list[str], filler: list[str],
                 card_line: str | None, bank_lines: list[str]) -> str:
    """A chat transcript. Openings, verification, prompts, acknowledgements and closings vary
    (review round 14: chats that ran on one script across items)."""
    holder, locale = case["holder"], case["locale"]
    a_first = agent.split()[0]
    a_label = rng.choice([f"Agent ({a_first})", f"{a_first} (Card Services)", agent, f"{a_first}"])
    c_label = rng.choice([holder["first"], holder["full"], "Customer"])
    t = rng.randint(8, 19)
    ts_style = rng.choice(["[{}]", "{}", "({})"])
    mm = 0

    def line(who: str, text: str, step: int = 1) -> str:
        nonlocal mm
        mm += step
        stamp = ts_style.format(f"{(t + mm // 60) % 24:02d}:{mm % 60:02d}")
        return f"{stamp} {who}: {text}"
    head = rng.choice([f"Chat session started {dstr} {t:02d}:00", f"Live chat transcript | {dstr} | queue: Card disputes",
                       f"Web chat, {dstr}, started {t:02d}:00", f"Chat transcript ({dstr})"])
    out = [head]
    part = "morning" if t < 12 else "afternoon" if t < 18 else "evening"
    signed_in = rng.random() < 0.3
    if signed_in:
        out.append(rng.choice(["Customer signed in to online banking before the chat.",
                               "Pre-chat: customer authenticated in the app. Topic: Dispute a card transaction."]))
    opener = rng.choice(CHAT_OPEN).format(part=part, first=holder["first"], agent_first=a_first)
    follow_up = any(x.lower() in " ".join(body_lines).lower() for x in FOLLOW_UP_CUES)
    intent = rng.choice(CHAT_FOLLOW_UP if follow_up else CHAT_INTENT)
    if rng.random() < 0.3:
        out += [line(c_label, intent, 0), line(a_label, opener.split(". ")[0].rstrip(".") + ". I can help with that.")]
    else:
        out += [line(a_label, opener), line(c_label, intent)]
    if not signed_in:
        mode = rng.choice(list(CHAT_VERIFY))
        ask, reply = CHAT_VERIFY[mode]
        a = case["addr"]
        pc = a.get("postcode") or a.get("zip") or ""
        if mode == "postcode" and (locale != "UK" or not pc):
            mode, (ask, reply) = "address", CHAT_VERIFY["address"]
        out.append(line(a_label, ask.format(pc_word="postcode" if locale == "UK" else "ZIP code")))
        out.append(line(c_label, reply.format(full=holder["full"], line1=a["line1"], pc=pc), rng.randint(1, 2)))
        verified = rng.choice(CHAT_VERIFIED)
    else:
        verified = rng.choice(["I can see you're signed in, so no need to verify again.", "You're already verified through the app."])
    ask_tx = rng.choice(CHAT_ASK)
    out.append(line(a_label, f"{verified} {ask_tx}" if rng.random() < 0.6 else verified))
    if not out[-1].endswith(ask_tx):
        out.append(line(a_label, ask_tx, 0))
    talk = body_lines + filler[:rng.randint(0, 2)]
    acks = rng.sample(CHAT_ACKS, k=min(len(CHAT_ACKS), rng.randint(1, 3)))
    gap = rng.choice([2, 3, 4])
    for n, s in enumerate(talk):
        out.append(line(c_label, s, rng.randint(1, 2)))
        if acks and n % gap == gap - 1 and n < len(talk) - 1:
            out.append(line(a_label, acks.pop()))
    if rng.random() < 0.5:
        out.append(line(a_label, rng.choice(CHAT_HOLD)))
    if card_line:
        lead = rng.choice(CHAT_CARD)
        out.append(line(a_label, f"{lead} {card_line}".strip(), rng.randint(1, 3)))
    for b in bank_lines:
        out.append(line(a_label, b))
    out.append(line(a_label, rng.choice(CHAT_CLOSE), 2))
    if rng.random() < 0.6:
        out.append(line(c_label, rng.choice(CHAT_BYE)))
    end = rng.choice(CHAT_END)
    if end:
        out.append(end)
    return "\n".join(out)


def _render_contact(rng: random.Random, kind: str, case: dict, when: _dt.date, sentences: list[str],
                    extra: list[str], card_line: str | None, bank_lines: list[str]) -> str:
    locale, holder = case["locale"], case["holder"]
    dstr = say_date(rng, when, locale)
    agent = rng.choice(AGENTS)
    # A writer does not repeat the same stock lines in a later contact.
    used = case.setdefault("filler_used", set())
    pool = [x for x in filler_pool({t["code"] for t in case["txs"]})
            if x not in used and not (case.get("seen_pending") and "statement" in x)
            and not ("statement" in x and any("noticed" in s and "statement" in s for s in sentences + extra))]
    filler = rng.sample(pool, k=min(len(pool), rng.randint(2, 4)))
    used.update(filler)
    body_lines = sentences + extra
    if kind == "call_note":
        lines = [f"Caller verified via security questions as {holder['full']}."]
        lines += [("Caller states: " + (s if s.startswith("I ") else s[0].lower() + s[1:])) if i == 0 else s
                  for i, s in enumerate(body_lines)]
        lines += bank_lines
        lines += [rng.choice(["Advised caller of the dispute process and that we may contact the merchant.",
                              "Explained provisional credit process. Caller understood.",
                              "Caller asked how long this takes; explained we will write with an update."])]
        if card_line:
            lines.insert(1, card_line)
        return (f"CALL NOTE | agent: {agent} | caller: {holder['full']} | {dstr}\n"
                + "\n".join(f"- {ln}" for ln in lines)
                + f"\n- Call duration {rng.randint(6, 24)} min. Wrap code: DISPUTE-INTAKE.")
    if kind == "chat":
        return _render_chat(rng, case, dstr, agent, body_lines, filler, card_line, bank_lines)
    if kind == "email":
        body = (f"Hello,\n\n" + _paras(rng, body_lines) + "\n\n" + " ".join(filler) + f"\n\nThanks,\n{holder['full']}")
        return (f"From: {holder['full']} <{case['email']}>\nTo: disputes@bank.example\nDate: {dstr}\n"
                f"Subject: {rng.choice(['Disputed charges', 'Card charge problem', 'Please help - wrong charges', 'Dispute'])}"
                f"\n\n{body}")
    if kind == "letter":
        a = case["addr"]
        sender = [holder["full"], a["line1"], f"{a['city']} {a.get('state', '')} {a.get('zip', a.get('postcode', ''))}".strip()]
        return ("\n".join(sender) + f"\n\n{dstr}\n\nCard Disputes Department\nFirst Example Bank\nPO Box 0100\n\n"
                "Dear Sir or Madam,\n\n" + _paras(rng, body_lines) + "\n\n" + " ".join(filler)
                + f"\n\nYours faithfully,\n{holder['full']}")
    if kind == "web_form":
        phone = f"07700 900{rng.randint(0, 999):03d}" if locale == "UK" else phone_for_state(rng, case["addr"]["state"])
        pairs = [("Submitted", dstr), ("Name", holder["full"]), ("Contact phone", phone),
                 ("What happened", " ".join(body_lines)), ("Anything else", " ".join(filler[:1]))]
        return "\n".join(f"{k}: {v}" for k, v in pairs)
    if kind == "app_message":
        return (f"Secure message from {holder['full']} via mobile app, {dstr}\n"
                f"Topic: Dispute a transaction\n\n" + " ".join(body_lines) + "".join(" " + x for x in filler[:1]))
    # branch note
    lines = [rng.choice([f"Customer {holder['full']} visited the branch and asked to dispute card transactions.",
                         f"{holder['full']} came into the branch to dispute card transactions.",
                         f"Walk-in: {holder['full']} wants to dispute charges on their card.",
                         f"Customer {holder['full']} attended the branch to raise a card dispute.",
                         f"{holder['full']} visited today about card payments they want to dispute."])]
    lines += ["Customer says: " + s for s in body_lines]
    if card_line:
        lines.append(card_line)
    lines += bank_lines
    lines.append("ID checked. Customer given dispute leaflet.")
    return f"BRANCH VISIT NOTE, {dstr}, banker {agent}\n" + "\n".join(lines)


FORWARD_LEADS = ["Forwarding the reply I got from them.", "This is what they sent me, see below.",
                 "Please see their reply below for my case.", "Their answer is below.", "FYI, below is what I received."]


BANK_REPLY_LEADS = ["Thanks, I have this. Quoting it below so it is on the case.", "Replying to your letter below.",
                    "Got this, thank you. Copy below for reference."]


def _cardholder_forward(rng: random.Random, body: str, sender: str, when: str, bank: bool = False) -> str:
    """The cardholder's own email to the bank, forwarding (or, for the bank's own
    letter, quoting back) a message they received."""
    quoted = "\n".join("> " + ln if ln.strip() else ">" for ln in body.strip().splitlines())
    subject, sep = ("Re: your dispute", "---------- Original message ----------") if bank else \
        ("Fwd: dispute", "---------- Forwarded message ----------")
    return (f"From: {sender}\nTo: disputes@bank.example\nDate: {when}\nSubject: {subject}\n\n"
            f"{rng.choice(BANK_REPLY_LEADS if bank else FORWARD_LEADS)}\n\n{sep}\n{quoted}")


SUBSCRIPTION_PRICES = [7.99, 9.99, 10.99, 12.99, 14.99, 15.49, 17.99, 22.99, 29.99, 39.00, 49.00]
RECURRING_BILLS = {"Brightcell Mobile": [35.00, 45.00, 55.00, 65.00], "Northwave Wireless": [40.00, 50.00, 72.50],
                   "Keystone Auto Insurance": [86.40, 112.75, 131.20, 148.90],
                   "Harborside Home Insurance": [38.25, 52.10, 61.80], "Fiberwave Broadband": [29.99, 39.99, 54.99]}
# A UK cardholder pays UK bills at UK prices and buys fuel at UK-named stations
# (review round 15: a GBP statement with "PRAIRIE GAS AND GO" and the US bill prices).
UK_RECURRING_BILLS = {"Brightcell Mobile": [12.00, 18.00, 25.00, 32.00], "Northwave Mobile": [10.00, 16.00, 22.50],
                      "Keystone Motor Insurance": [38.40, 52.75, 61.20, 74.90],
                      "Harbourside Home Insurance": [14.25, 19.80, 23.60], "Fibrewave Broadband": [24.99, 32.00, 45.00]}
UK_NAMES = {"Prairie Gas & Go": "Moorside Fuel", "Fernhill Garden Center": "Fernhill Garden Centre"}
# A US issuer's packet is written in US English (review round 16: "Centre", "Harbourside"
# and "Contact centre" in US packets). Applied to every document but the statement.
US_WORDS = {"recognise": "recognize", "recognised": "recognized", "realise": "realize", "realised": "realized",
            "authorise": "authorize", "authorised": "authorized", "authorisation": "authorization",
            "unauthorised": "unauthorized", "apologise": "apologize",
            "apologised": "apologized", "organise": "organize", "organised": "organized", "colour": "color",
            "centre": "center", "travelling": "traveling", "travelled": "traveled", "licence": "license",
            "cheque": "check", "enquiry": "inquiry", "enquiries": "inquiries", "whilst": "while",
            "fortnight": "two weeks", "parcel": "package", "parcels": "packages", "trainers": "sneakers",
            "favour": "favor", "behaviour": "behavior", "catalogue": "catalog", "programme": "program",
            "jewellery": "jewelry", "neighbour": "neighbor", "postcode": "ZIP code", "rang": "called",
            "current account": "checking account", "the till": "the register", "turned up": "showed up",
            "shops": "stores", "a shop": "a store", "driving licence": "driver's license",
            "driving license": "driver's license", "my mobile": "my cell phone",
            "dear sir or madam": "to whom it may concern", "yours faithfully": "sincerely"}
_US_RE = re.compile(r"\b(" + "|".join(sorted(map(re.escape, US_WORDS), key=len, reverse=True)) + r")\b",
                    re.IGNORECASE)


def us_english(text: str) -> str:
    def sub(m: "re.Match") -> str:
        word = m.group(0)
        out = US_WORDS[word.lower()]
        return out[0].upper() + out[1:] if word[0].isupper() else out
    return _US_RE.sub(sub, text)


def _statement(rng: random.Random, case: dict, layout: str, wrap: bool, show_card: bool,
               show_stmt_date: bool) -> tuple[str, str, dict]:
    """Statement extract text, its header date string, and row info for the disputed rows."""
    locale, cur, rail = case["locale"], case["cur"], case["rail"]
    holder = case["holder"]
    last4 = case["last4"]
    product = rng.choice(["Visa Debit", "Debit Mastercard"] if rail == "debit" else
                         ["Visa Platinum Credit Card", "Rewards Mastercard Credit Card"])
    rows = []
    disputed_brands = {t["brand"] for t in case["txs"]}

    def filler_day() -> tuple[_dt.date, _dt.date]:
        d = case["period_start"] + _dt.timedelta(days=rng.randint(1, 27))
        if d >= case["statement"]:
            d = case["statement"] - _dt.timedelta(days=2)
        p = d + _dt.timedelta(days=rng.choice([0, 1, 2]))
        return d, (d if p >= case["statement"] else p)
    # Recurring bills and subscriptions bill once a period at one fixed price per
    # cardholder (review round 14: filler merchants billed at random amounts).
    recurring = [("subscription", nm) for nm in rng.sample(MERCHANTS["subscription"][0], k=rng.randint(0, 2))]
    bills = UK_RECURRING_BILLS if locale == "UK" else RECURRING_BILLS
    recurring += [("bill", nm) for nm in rng.sample(list(bills), k=rng.randint(1, 3))]
    for cat, nm in recurring:
        if nm in disputed_brands:
            continue
        d, p = filler_day()
        price = case.setdefault("recurring_price", {}).setdefault(
            nm, rng.choice(bills.get(nm) or SUBSCRIPTION_PRICES))
        rows.append({"t": d, "p": p, "desc": descriptor(rng, nm, case["addr"]["city"], case["addr"].get("state", "GB"),
                                                        True, "subscription" if cat == "subscription" else "bill",
                                                        case["desc_cache"]),
                     "amt": price, "kind": "debit", "disputed": None})
    # everyday spending at varying amounts
    for _ in range(rng.randint(20, 34) if rng.random() < 0.7 else rng.randint(34, 50)):
        cat = rng.choice(["grocery", "grocery", "fuel", "restaurant", "retail"])
        names, lo, hi = MERCHANTS[cat]
        if locale == "UK":
            names = [UK_NAMES.get(nm, nm) for nm in names]
        names = [nm for nm in names if nm not in disputed_brands] or ["Corner Basket Grocery"]
        d, p = filler_day()
        if case.get("theft") and d >= case["theft"]:
            # the cardholder's own card spending stops when the card is stolen
            d = case["period_start"] + _dt.timedelta(days=rng.randint(1, max(1, (case["theft"] - case["period_start"]).days - 1)))
            p = min(d + _dt.timedelta(days=rng.choice([0, 1, 2])), case["theft"])
        rows.append({"t": d, "p": p, "desc": descriptor(rng, rng.choice(names), case["addr"]["city"],
                                                        case["addr"].get("state", "GB"), False,
                                                        cat, case["desc_cache"]),
                     "amt": round(rng.uniform(lo, hi), 2), "kind": "debit", "disputed": None})
    if rail == "credit":
        d = case["period_start"] + _dt.timedelta(days=rng.randint(3, 20))
        rows.append({"t": d, "p": d, "desc": "PAYMENT - THANK YOU", "amt": -round(rng.uniform(100, 1500), 2),
                     "kind": "payment", "disputed": None})
    if rng.random() < 0.3:
        # A fee the account itself carries (no foreign charge is on the statement).
        # Interest and monthly fees post on the closing date; interest follows a carried
        # balance at a card APR; late fees are flat (review round 15: 0.96 interest
        # mid-cycle, a 3.70 late fee on a UK card). UK overdrafts charge interest, not fees.
        uk = case["locale"] == "UK"
        fee = rng.choice(["PURCHASE INTEREST CHARGE", "LATE PAYMENT FEE"] if rail == "credit" else
                         ["MONTHLY MAINTENANCE FEE", "PAPER STATEMENT FEE"] if not uk else
                         ["MONTHLY ACCOUNT FEE", "OVERDRAFT INTEREST"])
        d = case["statement"]
        if fee == "PURCHASE INTEREST CHARGE":
            carried = rng.uniform(600, 4800)
            amt = round(carried * rng.choice([0.2124, 0.2449, 0.2699, 0.2924]) / 365 * (d - case["period_start"]).days, 2)
        elif fee == "OVERDRAFT INTEREST":
            amt = round(rng.uniform(80, 900) * 0.399 / 365 * rng.randint(4, 20), 2)
        elif fee == "LATE PAYMENT FEE":
            amt = 12.00 if uk else rng.choice([30.00, 32.00, 41.00])
            d = case["period_start"] + _dt.timedelta(days=rng.randint(3, 25))
        elif fee == "MONTHLY MAINTENANCE FEE":
            amt = rng.choice([5.00, 12.00, 15.00])
        elif fee == "PAPER STATEMENT FEE":
            amt = rng.choice([2.00, 3.00])
        else:
            amt = rng.choice([3.00, 5.00, 13.00, 15.00])
        rows.append({"t": d, "p": d, "desc": fee, "amt": amt, "kind": "fee", "disputed": None})
    for i, tx in enumerate(case["txs"]):
        if tx["code"] == "DSP-AP-01":
            # the original charge, then the repeat the cardholder disputes
            rows.append({"t": tx["tdate"], "p": tx["orig_pdate"], "desc": tx["desc"], "amt": tx["value"], "kind": "debit",
                         "disputed": None, "orig_of": i})
        rows.append({"t": tx["tdate"], "p": tx["pdate"], "desc": tx["desc"], "amt": tx["value"], "kind": "debit",
                     "disputed": i})
    rows.sort(key=lambda r: (r["p"], r["t"], r["disputed"] is not None, r["desc"]))
    # gold order follows the statement
    order = [r["disputed"] for r in rows if r["disputed"] is not None]
    dstyle = "uk" if locale == "UK" else rng.choice(["us", "us", "iso"])
    def f(d): return fmt_date(d, dstyle)
    width = 38 if wrap else 200
    table_rows = []
    wrapped_desc = {}
    for r in rows:
        desc = r["desc"]
        amt = f"{abs(r['amt']):,.2f}" + ("" if r["amt"] >= 0 else " CR")
        parts = [desc]
        if wrap and len(desc) > width - 10:
            cut = desc.rfind(" ", 0, width - 10)
            if cut > 8:
                parts = [desc[:cut], desc[cut + 1:]]
        if layout == "trans_post":
            table_rows.append([f(r["t"]), f(r["p"]), parts[0], amt])
            for extra in parts[1:]:
                table_rows.append(["", "", extra, ""])
        elif layout == "post_trans_ref":
            ref = f"{rng.randint(10**9, 10**10 - 1)}"
            table_rows.append([f(r["p"]), f(r["t"]), ref, parts[0], amt])
            for extra in parts[1:]:
                table_rows.append(["", "", "", extra, ""])
        else:  # posted only
            table_rows.append([f(r["p"]), parts[0], amt])
            for extra in parts[1:]:
                table_rows.append(["", extra, ""])
        if r["disputed"] is not None and len(parts) > 1:
            wrapped_desc[r["disputed"]] = parts
    headers = {"trans_post": ["Trans date", "Post date", "Description", f"Amount ({cur})"],
               "post_trans_ref": ["Posted", "Trans", "Reference", "Description", f"Amount ({cur})"],
               "posted_only": ["Posted", "Description", f"Amount ({cur})"]}[layout]
    from ..common import render_table
    table = render_table(headers, table_rows)
    head = [f"{'Statement extract' if show_stmt_date else 'Online transaction history (export)'} - {product}"]
    head.append(f"Cardholder: {holder['full']}")
    if show_card:
        head.append(f"Card number: {case['masked']}")
    else:
        head.append(f"Account reference: {case['acct_ref']}")
    if show_stmt_date:
        head.append(rng.choice(["Statement date", "Closing date"]) + f": {f(case['statement'])}")
        head.append(f"Statement period: {f(case['period_start'])} to {f(case['statement'] - _dt.timedelta(days=0))}")
    else:
        head.append(f"Showing transactions {f(case['period_start'])} to {f(case['statement'])}."
                    f" Printed {f(case['printed'])}.")
    head.append(f"All amounts in {cur}.")
    text = "\n".join(head) + "\n\n" + table
    hdate = f(case["statement"]) if show_stmt_date else f(case["printed"])
    return text, hdate, {"order": order, "wrapped": wrapped_desc, "dstyle": dstyle, "product": product}


def generate_packet(rng: random.Random) -> dict:
    case = _case(rng)
    locale, cur, rail, txs = case["locale"], case["cur"], case["rail"], case["txs"]
    case["last4"] = f"{rng.randint(0, 9999):04d}"
    case["email"] = email(rng, case["holder"])
    case["masked"] = masked_card(rng, case["last4"])
    case["acct_ref"] = f"{rng.randint(10**7, 10**8 - 1)}"
    noise: list[str] = []
    # ---- decide optional parts (independent of codes)
    n_contacts = rng.choices([1, 2, 3], weights=[40, 40, 20])[0]
    has_merchant = rng.random() < 0.60
    superseded = has_merchant and rng.random() < 0.25
    has_proof = rng.random() < 0.40
    has_pending = rng.random() < 0.12
    has_ack = rng.random() < 0.20
    dup_attachment = has_proof and rng.random() < 0.25
    wrap = rng.random() < 0.30
    correction = n_contacts >= 2 and rng.random() < 0.35
    earlier_call = rng.random() < 0.15
    show_card = rng.random() < 0.90
    show_stmt_date = rng.random() < 0.88
    layout_stmt = rng.choice(["trans_post", "trans_post", "post_trans_ref", "posted_only"])
    statement_first = rng.random() < 0.35
    case["printed"] = case["statement"] + _dt.timedelta(days=rng.randint(2, 20))
    new_account = rng.random() < 0.15
    states_opening = new_account or rng.random() < 0.30
    has_case_ref = rng.random() < 0.70
    # ---- dates of contacts
    last_post = max(t["pdate"] for t in txs)
    first_contact = case["statement"] + _dt.timedelta(days=rng.choice(
        [rng.randint(-8, 0), rng.randint(1, 30), rng.randint(1, 55), rng.randint(56, 80)]))
    first_contact = max(first_contact, last_post + _dt.timedelta(days=1))
    if case["theft"]:
        # a cardholder whose wallet was stolen reports it within days, not after the statement
        first_contact = last_post + _dt.timedelta(days=rng.randint(1, 3))
    contact_dates = [first_contact]
    for _ in range(n_contacts - 1):
        contact_dates.append(contact_dates[-1] + _dt.timedelta(days=rng.randint(2, 14)))
    kinds = [rng.choice(list(CHANNELS)) for _ in range(n_contacts)]
    # A branch visit falls on a day the branch is open: never a Sunday or a bank holiday
    # (review round 16, a-extract-r3train-1991). Later contacts keep their gap.
    market = "UK" if locale == "UK" else "US"
    for c in range(n_contacts):
        if c and contact_dates[c] < contact_dates[c - 1] + _dt.timedelta(days=2):
            contact_dates[c] = contact_dates[c - 1] + _dt.timedelta(days=2)
        while kinds[c] == "branch_note" and (contact_dates[c].weekday() == 6 or (
                contact_dates[c].weekday() < 5 and not is_business_day(contact_dates[c], market))):
            contact_dates[c] += _dt.timedelta(days=1)
    first_contact = contact_dates[0]
    if earlier_call:
        call_date = first_contact - _dt.timedelta(days=rng.randint(2, 9))
        call_date = max(call_date, last_post)
        if call_date >= first_contact:
            earlier_call = False
    new_account = new_account and rail == "debit"   # a first deposit belongs to a deposit account
    if new_account:
        # opened and funded before anything on the statement posted
        first_dep = case["period_start"] - _dt.timedelta(days=rng.randint(0, 12))
        opened = first_dep - _dt.timedelta(days=rng.randint(0, 4))
    else:
        opened = case["statement"] - _dt.timedelta(days=rng.randint(200, 3000))
        first_dep = opened + _dt.timedelta(days=rng.randint(0, 5))
    case_ref = f"CS-{rng.randint(2026000, 2026999)}-{rng.randint(100, 999)}"
    # ---- which contact introduces which transaction
    intro = [0] * len(txs)
    if n_contacts >= 2 and len(txs) >= 2 and rng.random() < 0.4:
        for i in rng.sample(range(len(txs)), k=rng.randint(1, len(txs) - 1)):
            intro[i] = rng.randint(1, n_contacts - 1)
    # A cardholder reports a stolen card, and asks for the block, in the first contact
    # after the theft, not in a later message (review round 22, a-extract-r3train-0535).
    for i, tx in enumerate(txs):
        if tx["code"] == "DSP-FR-02":
            intro[i] = 0
    # what the cardholder states about each transaction
    states = []
    for i, tx in enumerate(txs):
        st_amt = rng.random() < 0.7
        wrong_amt = None
        if correction and st_amt and intro[i] == 0 and n_contacts >= 2 and i == 0 and tx["code"] != "DSP-RC-01":
            wrong_amt = round(tx["value"] + rng.choice([-10, 10, -1, 1, 100, -0.9]), 2)
            if wrong_amt <= 0:
                wrong_amt = round(tx["value"] + 10, 2)
        st_date = rng.random() < 0.45
        st_type = tx["kind"] in ("pos", "cnp") and rng.random() < 0.6
        states.append({"amt": st_amt, "wrong": wrong_amt, "date": st_date, "type": st_type})
    # ---- merchant replies, proofs. A merchant only replies about a charge the
    # cardholder made; in an all-fraud or ATM case the slot is a bank letter.
    merchant_docs = []   # (date, tx index, response, refund)
    eligible = [i for i, t in enumerate(txs) if t["code"] not in NO_MERCHANT_CONTACT]
    bank_letter = has_merchant and not eligible
    if bank_letter:
        has_case_ref = True
        # The bank writes on a bank business day (review round 18, a-code-r3train-1913).
        when = _bank_day(contact_dates[0] + _dt.timedelta(days=rng.randint(2, 6)), market)
        if superseded:
            merchant_docs.append({"date": when, "bank": True, "ref": f"CS-{rng.randint(2026000, 2026999)}-"
                                  f"{rng.randint(100, 999)}", "replaced": True})
            when = _bank_day(when + _dt.timedelta(days=rng.randint(1, 4)), market)
        merchant_docs.append({"date": when, "bank": True, "ref": case_ref, "replaced": False, "replaces": superseded})
    elif has_merchant:
        i = rng.choice(eligible)
        tx = txs[i]
        resp = rng.choice(["accepted", "accepted", "declined"])
        refund = None
        if resp == "accepted" and tx["code"] == "DSP-AC-01" and tx["agreed"]:
            refund = round(tx["value"] - tx["agreed"], 2)
        elif resp == "accepted" and tx["code"] == "DSP-AP-01":
            refund = tx["value"]
        elif resp == "accepted":
            refund = tx["value"] if rng.random() < 0.6 else float(round(tx["value"] * rng.uniform(0.3, 0.8)))
        when = max(contact_dates[0] + _dt.timedelta(days=rng.randint(-6, 12)), tx["tdate"] + _dt.timedelta(days=8))
        if superseded:
            earlier_resp = rng.choice(["declined", "accepted"])
            earlier_refund = (float(round(tx["value"] * rng.uniform(0.15, 0.6))) if earlier_resp == "accepted"
                              else None)
            if earlier_resp == "accepted":
                resp, refund = "accepted", tx["value"]
            merchant_docs.append({"date": when - _dt.timedelta(days=rng.randint(2, 6)), "i": i, "resp": earlier_resp,
                                  "refund": earlier_refund, "replaced": True})
        merchant_docs.append({"date": when, "i": i, "resp": resp, "refund": refund, "replaced": False,
                              "replaces": superseded})
    # A part refund on a non-delivery means part of the order was delivered, so the
    # cardholder does not say the tracking still reads "label created" (review round 18, 1156).
    for md in merchant_docs:
        if (not md.get("bank") and md["refund"] is not None and txs[md["i"]]["code"] == "DSP-GS-01"
                and abs(md["refund"] - txs[md["i"]]["value"]) >= 0.005):
            txs[md["i"]]["part_delivered"] = True
    proof = None
    if has_proof:
        i = rng.randrange(len(txs))
        proof = {"i": i}
        for md in merchant_docs:
            if md.get("i") == i and txs[i]["code"] == "DSP-RC-01":
                md["resp"], md["refund"] = "accepted", txs[i]["value"]
    for md in merchant_docs:   # a merchant that confirmed a refund (RC-01) accepted it in full
        if "i" in md and txs[md["i"]]["code"] == "DSP-RC-01":
            md["resp"], md["refund"] = "accepted", txs[md["i"]]["value"]
    # A merchant that agreed a refund did so after the cardholder raised the charge with
    # the bank; otherwise the cardholder's later account would ignore the agreement
    # (review round 15: a refund agreed on 15 Nov, disputed as unagreed on 21 Nov).
    # A confirmed refund that never arrived (RC-01) is the exception: it comes first.
    for i in sorted({md["i"] for md in merchant_docs if "i" in md}):
        mine = [md for md in merchant_docs if md.get("i") == i]
        if txs[i]["code"] == "DSP-RC-01" or not any(md["resp"] == "accepted" for md in mine):
            continue
        floor = contact_dates[intro[i]] + _dt.timedelta(days=rng.randint(2, 6))
        first = min(md["date"] for md in mine)
        if first < floor:
            for md in mine:
                md["date"] += floor - first
    # what the cardholder says each merchant did, once per merchant; never for fraud,
    # ATM or confirmed-refund charges, and never "no reply" after a reply had arrived
    mresp: dict[str, str] = {}
    blocked = {t["brand"] for t in txs if t["code"] in NO_MERCHANT_CONTACT | {"DSP-RC-01"}}
    for brand in sorted({t["brand"] for t in txs} - blocked):
        if rng.random() < 0.35:
            mresp[brand] = rng.choice(["no_response", "declined"])
    # ---- assemble document list in order with numbers
    contacts_docs = []
    claims = Claims()
    consistency: list[dict] = []
    docs: list[Doc] = []
    slots: list[tuple[str, object]] = []
    contact_slots = [("contact", c) for c in range(n_contacts)]
    tail = [("statement", None)]
    for j, md in enumerate(merchant_docs):
        tail.append(("merchant", j))
    if proof:
        tail.append(("proof", None))
        if dup_attachment:
            tail.append(("proof_dup", None))
    if has_pending:
        tail.append(("pending", None))
    if has_ack:
        tail.append(("ack", None))
    # enforce 3 to 6 documents
    while len(contact_slots) + len(tail) > 6:
        for drop in ("ack", "pending", "proof_dup"):
            if any(s[0] == drop for s in tail):
                tail = [s for s in tail if s[0] != drop]
                break
        else:
            contact_slots = contact_slots[:-1]
    n_contacts = len(contact_slots)
    contact_dates, kinds = contact_dates[:n_contacts], kinds[:n_contacts]
    intro = [min(x, n_contacts - 1) for x in intro]
    if len(contact_slots) + len(tail) < 3:
        tail.append(("pending", None)) if not any(s[0] == "pending" for s in tail) else tail.append(("ack", None))
        if len(contact_slots) + len(tail) < 3:
            tail.append(("ack", None))
    if statement_first:
        slots = [tail[0]] + contact_slots + tail[1:]
    else:
        slots = contact_slots + tail
    k_of = {}
    for k, s in enumerate(slots, start=1):
        k_of[s] = k
    kst = k_of[("statement", None)]
    # ---- statement
    stext, sdate, sinfo = _statement(rng, case, layout_stmt, wrap, show_card, show_stmt_date)
    order = sinfo["order"]
    if wrap and sinfo["wrapped"]:
        noise.append("wrapped_table")
    # transactions appear in statement order; map case tx index -> gold position
    pos_of = {ti: p for p, ti in enumerate(order)}
    gold_txs = [None] * len(order)
    # statement claims
    claims.add("cardholder_name", kst, case["holder"]["full"], "statement")
    if show_card:
        claims.add("card_last4", kst, case["last4"], "statement")
    if show_stmt_date:
        claims.add("statement_date", kst, case["statement"].isoformat(), "statement")
    claims.add("card_rail", kst, rail, "statement")
    for ti, tx in enumerate(txs):
        p = pos_of[ti]
        base = f"transactions[{p}]"
        if layout_stmt != "posted_only":
            claims.add(base + ".transaction_date", kst, tx["tdate"].isoformat(), "statement")
        claims.add(base + ".posting_date", kst, tx["pdate"].isoformat(), "statement")
        claims.add(base + ".amount", kst, money_str(tx["value"]), "statement")
        claims.add(base + ".currency", kst, cur, "statement")
        claims.add(base + ".merchant_as_on_statement", kst, tx["desc"], "statement")
        if tx["kind"] == "atm":
            claims.add(base + ".transaction_type", kst, "not_point_of_sale", "statement")
    # ---- contacts
    reply_dates: dict[str, list[_dt.date]] = {}
    for md in merchant_docs:
        if "i" in md:
            reply_dates.setdefault(txs[md["i"]]["brand"], []).append(md["date"])
    case["seen_pending"] = ("pending", None) in k_of
    said_in_packet: set = set()
    attached: dict = {}
    if proof:
        ptx = txs[proof["i"]]
        special = ptx["code"] in ("DSP-GS-06", "DSP-RC-01", "DSP-AC-02") or ptx["code"] in FRAUD_CODES
        attached[proof["i"]] = "Receipt" if ptx["kind"] == "pos" and not special else "other"
    for c in range(n_contacts):
        kc = k_of[("contact", c)]
        kind = kinds[c]
        sentences = []
        extra = []
        groups: dict[str, list[dict]] = {}
        used_phrases: set = set()
        # One writer keeps one way of writing dates and amounts within a message.
        dstyle = rng.choice(["uk", "short"] if locale == "UK" else ["us", "long", "us_short"])
        astyle = rng.choice([0, 0, 0, 1])
        for ti, tx in enumerate(txs):
            p = pos_of[ti]
            base = f"transactions[{p}]"
            st = states[ti]
            if intro[ti] == c:
                amt_say = None
                if st["amt"]:
                    v = st["wrong"] if st["wrong"] is not None else tx["value"]
                    amt_say = fmt_amount(v, cur, astyle)
                    if tx["code"] == "DSP-RC-01":
                        claims.add(base + ".refund_amount", kc, money_str(v), "cardholder")
                    else:
                        claims.add(base + ".amount", kc, money_str(v), "cardholder")
                        if cur in amt_say:
                            claims.add(base + ".currency", kc, cur, "cardholder")
                if tx["code"] == "DSP-RC-01":
                    claims.add(base + ".merchant_response", kc, "accepted", "cardholder")
                date_say = fmt_date(tx["tdate"], dstyle) if st["date"] else None
                if st["date"]:
                    claims.add(base + ".transaction_date", kc, tx["tdate"].isoformat(), "cardholder")
                if tx["kind"] == "atm":
                    claims.add(base + ".transaction_type", kc, "not_point_of_sale", "cardholder")
                claims.add(base + ".claimed_issue", kc, CODE_ISSUE[tx["code"]], "cardholder")
                groups.setdefault(tx["code"], []).append(
                    {"tx": tx, "ti": ti, "amt": amt_say, "date": date_say, "type": st["type"]})
            elif c > intro[ti] and st["wrong"] is not None and c == intro[ti] + 1:
                extra.append(f"Correction to my earlier message: the {tx['brand']} charge is "
                             f"{fmt_amount(tx['value'], cur, astyle)}, not {fmt_amount(st['wrong'], cur, astyle)}.")
                claims.add(base + ".amount", kc, money_str(tx["value"]), "cardholder")
                if "correction" not in noise:
                    noise.append("correction")
        for code in sorted(groups, key=lambda cd: min(it["ti"] for it in groups[cd])):
            story, typed = group_story(rng, code, groups[code], used_phrases, said_in_packet, attached)
            if ("pending", None) in k_of:   # the cardholder saw it pending in the app, not on a statement
                story = [x for x in story if "statement" not in x] or story
            sentences += story
            for it in groups[code]:
                if it["ti"] in typed and it["tx"]["kind"] in ("pos", "cnp"):
                    claims.add(f"transactions[{pos_of[it['ti']]}].transaction_type", kc,
                               "point_of_sale" if it["tx"]["kind"] == "pos" else "not_point_of_sale", "cardholder")
        said = set()
        for code in groups:
            for it in groups[code]:
                brand = it["tx"]["brand"]
                if brand not in mresp or brand in said or any(d <= contact_dates[c] for d in reply_dates.get(brand, [])):
                    continue
                said.add(brand)
                if mresp[brand] == "no_response":
                    extra.append(rng.choice([f"I contacted {brand} about this and they never replied.",
                                             f"I emailed {brand} first, but they never replied."]))
                else:
                    extra.append(rng.choice([f"I asked {brand} for my money back and they refused.",
                                             f"{brand} refused to give me a refund."]))
                for ti2, tx2 in enumerate(txs):
                    if tx2["brand"] == brand and intro[ti2] == c:
                        claims.add(f"transactions[{pos_of[ti2]}].merchant_response", kc, mresp[brand], "cardholder")
        if c == 0 and earlier_call:
            extra.insert(0, f"I already phoned you about this on {fmt_date(call_date, dstyle)} but nothing has happened.")
        if c > 0:
            extra.insert(0, rng.choice(["I have found more charges I need to dispute.", "I need to add to my dispute."])
                         if groups else rng.choice(["I am following up on my earlier contact.", "Following up as promised.",
                                                    "I have not heard anything yet, so I am chasing this.",
                                                    "I am contacting you again about my dispute because nothing has changed.",
                                                    "I am following up because the charges are still on my account."
                                                    if len(txs) > 1 else
                                                    "I am following up because the charge is still on my account.",
                                                    "Just following up on the dispute I raised before.",
                                                    "I am chasing this up as I have had no update."]))
        card_line = None
        if kind in ("call_note", "branch_note", "chat") and states_opening and c == 0:
            card_line = f"Account opened {fmt_date(opened, dstyle)}."
            if new_account:
                card_line += f" First deposit received {fmt_date(first_dep, dstyle)}."
        if card_line:
            claims.add("account_opening_date", kc, opened.isoformat(), "bank")
            if new_account:
                claims.add("first_deposit_date", kc, first_dep.isoformat(), "bank")
        bank_lines = []
        if has_case_ref and kind in ("call_note", "chat", "branch_note") and c == 0:
            bank_lines.append(f"Case reference {case_ref} given to the customer." if kind != "chat"
                              else f"Your case reference is {case_ref}.")
            claims.add("case_reference", kc, case_ref, "bank")
        rail_word = "debit card" if rail == "debit" else "credit card"
        if rng.random() < 0.5:
            extra.append(f"This is on my {rail_word}.")
            claims.add("card_rail", kc, rail, "cardholder")
        what = "the charges" if len(txs) > 1 else "the charge"
        verb = "writing" if kind in ("email", "letter", "web_form", "app_message") else "getting in touch"
        if not sentences and c > 0:
            # the follow-up opener is the message; no second "I am writing again" beside it (review round 17)
            sentences = [extra.pop(0)]
        body = _render_contact(rng, kind, case, contact_dates[c], sentences or [
            f"I am {verb} again about {what} I reported."], extra, card_line, bank_lines)
        docs_entry = Doc(CONTACT_TYPES[kind], say_date(rng, contact_dates[c], locale),
                         "Cardholder" if kind in ("email", "letter", "web_form", "app_message") else
                         ("Contact centre" if locale == "UK" else "Contact center")
                         if kind in ("call_note", "chat") else "Branch", body)
        contacts_docs.append((kc, docs_entry))
    # notice: earliest contact; an earlier phone call the cardholder says they made counts.
    # notice_date drives the rendered block date below; the gold notice is resolved after
    # the merchant documents, because a cardholder's forwarding email to the bank is a
    # contact too and can come first (F552).
    if earlier_call:
        notice_date, notice_channel = call_date, "phone"
    else:
        notice_date, notice_channel = contact_dates[0], CHANNELS[kinds[0]]
    # (date, document, channel) of each customer-to-bank contact; a tie keeps the earlier entry
    notices = [(notice_date, k_of[("contact", 0)], notice_channel)]
    # the same per transaction: the contact that first names it, and later forwards of its reply (F529)
    tx_notices = {ti: [(call_date, k_of[("contact", 0)], "phone")] if earlier_call and intro[ti] == 0 else []
                  for ti in range(len(txs))}
    for ti in range(len(txs)):
        tx_notices[ti].append((contact_dates[intro[ti]], k_of[("contact", intro[ti])], CHANNELS[kinds[intro[ti]]]))
    # ---- merchant documents
    order_refs: dict = {}  # one order or receipt number per payment, however many replies quote it
    mdocs = {}
    for j, md in enumerate(merchant_docs):
        km = k_of[("merchant", j)]
        dstr = say_date(rng, md["date"], locale)
        if md.get("bank"):
            # all-fraud or ATM case: the bank's own letter, sometimes corrected by a later one
            lines = [f"Dear {case['holder']['full']},", "", "We have received your dispute and are investigating it."]
            if md.get("replaces"):
                lines.append(f"This letter replaces our letter of {say_date(rng, merchant_docs[j - 1]['date'], locale)},"
                             " which showed the wrong case reference.")
            lines += [f"Your case reference is {md['ref']}.", "Please quote it whenever you contact us.",
                      "We may ask you to confirm details of the transactions in writing.", "",
                      "Card Disputes Team, First Example Bank"]
            claims.add("case_reference", km, md["ref"], "latest_bank")
            body, source = "\n".join(lines), "First Example Bank"
            if rng.random() < 0.35:
                dstr = say_date(rng, md["date"] + _dt.timedelta(days=1), locale)
                body = _cardholder_forward(rng, body, f"{case['holder']['full']} <{case['email']}>", dstr, bank=True)
                source = "Cardholder email"
                noise.append("forwarded")
                notices.append((md["date"] + _dt.timedelta(days=1), km, "email"))
            mdocs[km] = Doc("Bank letter", dstr, source, body, ["superseded"] if md["replaced"] else [])
            continue
        tx = txs[md["i"]]
        base = f"transactions[{pos_of[md['i']]}]"
        lines = [f"Dear {case['holder']['full']},", "",
                 f"Thank you for contacting {tx['brand']} customer care about your payment of "
                 f"{say_amount(rng, tx['value'], cur)} on {say_date(rng, tx['tdate'], locale)}."]
        claims.add(base + ".amount", km, money_str(tx["value"]), "merchant_text")
        claims.add(base + ".transaction_date", km, tx["tdate"].isoformat(), "merchant_text")
        if md.get("replaces"):
            prev = merchant_docs[j - 1]["date"]
            lines.append(f"This email replaces our message of {say_date(rng, prev, locale)}.")
        in_person = tx["kind"] == "pos"
        ref_name = "receipt number" if in_person else "order reference"
        if md["resp"] == "accepted":
            full = md["refund"] is None or abs(md["refund"] - tx["value"]) < 0.005
            if tx["code"] == "DSP-AC-01" and not full:
                lines.append(rng.choice(["We have checked the bill against the till record and agree you were"
                                         " charged more than the agreed total.",
                                         "You are right that the amount charged was higher than the bill you agreed."]))
            elif tx["code"] == "DSP-AP-01":
                lines.append("We can see the payment was taken twice and have cancelled the second one.")
            elif full:
                lines.append(rng.choice(["We are sorry for the trouble this has caused.",
                                         "We have looked into this and agree that a refund is due."]))
            elif tx["code"] == "DSP-GS-01":
                # A part refund on a parcel that never arrived needs a reason (review round 16, 1461).
                lines.append(rng.choice(["Our courier shows part of the order as delivered, so we can refund the"
                                         " items that did not arrive.",
                                         "Some of the order was signed for, so we can refund the rest."]))
            else:
                lines.append(rng.choice(["We cannot refund the full amount, but as a goodwill gesture we can offer"
                                         " a partial refund.",
                                         "After review we can offer a partial refund."]))
            if md["refund"] is not None:
                lines.append(f"We have agreed to refund {say_amount(rng, md['refund'], cur)} to your card."
                             + rng.choice([" Please allow 5 to 10 business days for it to appear.",
                                           " It can take up to 10 business days to show on your account.",
                                           " Your card issuer may take a few days to post it.",
                                           " You should see it on your account within about a week.",
                                           " The refund was processed today.", ""]))
                claims.add(base + ".refund_amount", km, money_str(md["refund"]),
                           "latest_merchant")
            else:
                lines.append("We have agreed to refund you.")
        else:
            lines.append(rng.choice(["After review, we are unable to offer a refund for this purchase.",
                                     "We have reviewed your request and must decline it under our terms."]))
            if in_person:
                claims.add(base + ".transaction_type", km, "point_of_sale", "merchant_text")
            lines.append(rng.choice(
                ["Our till records show two separate sales in store, each with its own receipt."]
                if tx["code"] == "DSP-AP-01" and in_person else
                ["Our records show two separate orders, each with its own confirmation email."]
                if tx["code"] == "DSP-AP-01" else
                ["Our till records show the card payment in store was approved, and we have no record of a cash"
                 " payment for this sale."]
                if tx["code"] == "DSP-AP-02" else
                ["Our till records show the payment was completed in store and a receipt was issued at the time.",
                 "Our staff confirmed the sale in store was completed as agreed."] if in_person else
                ["Our records show the order was processed in line with the terms you accepted at checkout.",
                 "Our records show the order was dispatched to the address given at checkout."]
                if tx["cat"] in ("electronics", "retail") else
                ["Our records show the account was active and in use during the period charged.",
                 "Our records show no cancellation request before the renewal date."]
                if tx["cat"] == "subscription" else
                ["Our records show the booking was made under the terms you accepted at checkout.",
                 "Our records show the booking was confirmed and the service was available as booked."]))
        claims.add(base + ".merchant_response", km, md["resp"], "latest_merchant")
        lines.append(rng.choice([
            f"If you have any further questions, reply to this email and keep the {ref_name} in the subject line.",
            f"Please do not reply to this address; use the contact form on our website quoting your {ref_name}.",
            f"Please quote your {ref_name} if you contact us again.",
            f"Any questions, just reply to this email with your {ref_name}.",
            f"Our customer care team can help with anything else; please have your {ref_name} ready.",
        ]))
        ref_val = (f"{rng.randint(1000, 9999)}-{rng.randint(100, 999)}" if in_person
                   else f"ORD-{rng.randint(100000, 999999)}")
        if not in_person and tx.get("order_ref"):
            ref_val = f"ORD-{tx['order_ref']}"
        ref_val = order_refs.setdefault((md["i"], in_person), ref_val)
        lines += ["", f"{ref_name.capitalize()}: {ref_val}", "", "Kind regards,",
                  f"{tx['brand']} Customer Care"]
        body = (f"From: care@{tx['brand'].split()[0].lower()}.example\nTo: {case['email']}\n"
                f"Date: {dstr}\nSubject: Your request\n\n" + "\n".join(lines))
        source = tx["brand"]
        if rng.random() < 0.35:
            # The cardholder forwards the reply to the bank a day later: the document is
            # the cardholder's email, dated on the forward (review round 15: a reply
            # headed 15 Nov holding a forward of 16 Nov, under "the customer's email below").
            dstr = say_date(rng, md["date"] + _dt.timedelta(days=1), locale)
            body = _cardholder_forward(rng, body, f"{case['holder']['full']} <{case['email']}>", dstr)
            source = f"Cardholder email (forwarding {tx['brand']})"
            noise.append("forwarded")
            # the cardholder's email to the bank is a contact about this charge (F552, F529)
            fwd = (md["date"] + _dt.timedelta(days=1), km, "email")
            notices.append(fwd)
            tx_notices[md["i"]].append(fwd)
        mdocs[km] = Doc("Merchant reply", dstr, source, body,
                        ["superseded"] if md["replaced"] else [])
    if superseded:
        noise.append("superseded_document")
    gold_notice = min(notices, key=lambda n: n[0])
    claims.add("notice_date", gold_notice[1], gold_notice[0].isoformat(), "notice")
    claims.add("notice_channel", gold_notice[1], gold_notice[2], "notice")
    tx_notice = {ti: min(c, key=lambda n: n[0])[0] for ti, c in tx_notices.items()}
    # ---- proof
    proof_docs = {}
    if proof:
        tx = txs[proof["i"]]
        base = f"transactions[{pos_of[proof['i']]}]"
        kp = k_of[("proof", None)]
        dstr = say_date(rng, tx["tdate"], locale)
        code = tx["code"]
        protect = [tx["brand"], case["holder"]["full"]]
        if code == "DSP-GS-06":
            title = "Cancellation confirmation"
            cancelled = tx["tdate"] - _dt.timedelta(days=rng.randint(5, 30))
            dstr = say_date(rng, cancelled, locale)
            body = (f"{tx['brand']}\nYour subscription has been cancelled.\nCancelled on: "
                    f"{say_date(rng, cancelled, locale)}\n"
                    f"Member: {case['holder']['full']}\nNo further payments will be taken.")
        elif code == "DSP-RC-01":
            title = "Refund confirmation"
            dstr = say_date(rng, tx["tdate"] + _dt.timedelta(days=rng.randint(3, 15)), locale)
            refund = tx["value"]
            body = (f"{tx['brand']} refund notice\nRefund amount: {say_amount(rng, refund, cur)}\n"
                    f"Refund reference: RF{rng.randint(10**6, 10**7 - 1)}\nIssued to card: {case['masked']}")
            claims.add("card_last4", kp, case["last4"], "other")
            claims.add(base + ".refund_amount", kp, money_str(refund), "merchant_doc")
            claims.add(base + ".merchant_response", kp, "accepted", "merchant_doc")
            protect += [say_amount(rng, refund, cur)]
        elif code == "DSP-AC-02":
            title = "ATM receipt"
            body = (f"{tx['brand'].upper()}\nDATE {fmt_date(tx['tdate'], 'us' if locale == 'US' else 'uk')}\n"
                    f"WITHDRAWAL REQUESTED {money_str(tx['value'])}\nCASH DISPENSED 0.00\nTRANSACTION INCOMPLETE")
            # the receipt states the withdrawal's date and amount (F530); the statement still wins
            claims.add(base + ".amount", kp, money_str(tx["value"]), "receipt")
            claims.add(base + ".transaction_date", kp, tx["tdate"].isoformat(), "receipt")
        elif code in ("DSP-FR-01", "DSP-FR-02", "DSP-FR-03", "DSP-FR-05"):
            title = "Card status screen"
            dstr = say_date(rng, notice_date + _dt.timedelta(days=rng.randint(0, 2)), locale)
            claims.add("card_last4", kp, case["last4"], "other")
            body = (f"Card {case['masked']} status: BLOCKED\nBlock reason: suspected fraud\n"
                    f"Blocked on: {say_date(rng, notice_date, locale)}\nReplacement card ordered.")
        else:
            booked = tx["cat"] in ("services", "travel")
            title = ("Receipt" if tx["kind"] == "pos" else
                     "Booking confirmation" if booked else "Order confirmation")
            shown = tx["agreed"] if code == "DSP-AC-01" else tx["value"]
            entry = ("Contactless" if tx["kind"] == "pos" else "Online") if rng.random() < 0.5 else None
            lines = [tx["brand"], f"Date: {dstr}", f"Total: {say_amount(rng, shown, cur)}"]
            if code == "DSP-AP-02":
                lines.append("Paid: CASH")
            elif entry and tx["kind"] in ("pos", "cnp"):
                # Entry mode is a terminal field: only a card-present receipt prints it. An
                # online confirmation says where the order was placed (review round 18).
                lines.append(f"Entry mode: {entry}" if tx["kind"] == "pos" else
                             rng.choice(["Order placed online", "Placed on our website",
                                         "Payment: card, paid online"]))
                claims.add(base + ".transaction_type", kp,
                           "point_of_sale" if tx["kind"] == "pos" else "not_point_of_sale", "receipt")
            lines.append("Thank you for your booking" if booked and code != "DSP-AP-02" else "Thank you for your purchase")
            body = "\n".join(lines)
            if code != "DSP-AP-02":
                claims.add(base + ".amount", kp, money_str(shown), "receipt")
                claims.add(base + ".transaction_date", kp, tx["tdate"].isoformat(), "receipt")
            protect += [say_amount(rng, shown, cur)]
        # Only a paper slip is scanned or faxed; an emailed confirmation or an app screen is not.
        paper = title in ("Receipt", "ATM receipt") and rng.random() < 0.4
        if paper:
            body = scanned(rng, body, protect + [l for l in body.splitlines() if any(ch.isdigit() for ch in l)])
            noise.append("ocr")
        proof_docs[kp] = Doc(title, dstr, rng.choice(["Cardholder upload", "Scanned attachment"]) if paper
                             else rng.choice(["Cardholder upload", "Attachment"]), body)
        if ("proof_dup", None) in k_of:
            kd = k_of[("proof_dup", None)]
            proof_docs[kd] = Doc(title + " (second copy)", dstr, "Attachment", body)
            # a second copy repeats the same values but is never a source or a conflict (Q63)
            claims.copies.add(kd)
            noise.append("duplicate_attachment")
    # ---- pending screen and bank acknowledgement
    other_docs = {}
    if ("pending", None) in k_of:
        kpd = k_of[("pending", None)]
        ti = rng.randrange(len(txs))
        tx = txs[ti]
        # Only a tip, a fuel pre-authorisation or a travel hold posts at a different amount.
        pend = (tx["value"] if rng.random() < 0.5 or tx["cat"] not in ("restaurant", "fuel", "travel")
                else round(tx["value"] - rng.choice([5, 10, 15.5]), 2))
        if pend <= 0:
            pend = tx["value"]
        body = ("Pending transactions (screenshot)\n"
                f"{fmt_date(tx['tdate'], 'iso')}  {tx['desc']}  {money_str(pend)}  PENDING")
        claims.add(f"transactions[{pos_of[ti]}].amount", kpd, money_str(pend), "pending")
        other_docs[kpd] = Doc("Pending transactions screen", say_date(rng, tx["tdate"], locale), "Mobile app", body)
    if ("ack", None) in k_of:
        ka = k_of[("ack", None)]
        # never on a Sunday or bank holiday: a letter posted on Saturday is answered on Monday or later
        adate = _bank_day(contact_dates[0] + _dt.timedelta(days=rng.randint(1, 4)),
                          "UK" if locale == "UK" else "US")
        lines = [f"Dear {case['holder']['full']},", "", "We have received your dispute and are looking into it."]
        if has_case_ref:
            lines.append(f"Your case reference is {case_ref}.")
            claims.add("case_reference", ka, case_ref, "bank")
        lines += ["We may contact the merchant and ask you for more information while we investigate.",
                  "Please keep any receipts, emails or other evidence about the transactions.",
                  "We will write to you again when we have finished our review.", "",
                  "Card Disputes Team, First Example Bank"]
        other_docs[ka] = Doc("Bank acknowledgement letter", say_date(rng, adate, locale), "First Example Bank",
                             "\n".join(lines))
    # ---- order documents
    for s, k in sorted(k_of.items(), key=lambda kv: kv[1]):
        if s[0] == "contact":
            docs.append(dict(contacts_docs)[k])
        elif s[0] == "statement":
            docs.append(Doc("Statement extract" if show_stmt_date else "Transaction history export", sdate,
                            "Card system", stext))
        elif s[0] == "merchant":
            docs.append(mdocs[k])
        elif s[0] in ("proof", "proof_dup"):
            docs.append(proof_docs[k])
        else:
            docs.append(other_docs[k])
    if locale != "UK":
        docs = [d if d.doc_type in ("Statement extract", "Transaction history export") else
                Doc(d.doc_type, d.date, d.source, us_english(d.body), d.tags) for d in docs]
    text = assemble(docs)
    # ---- resolve gold
    stmt_rule = "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."
    claims.superseded = {k_of[("merchant", j)] for j, md in enumerate(merchant_docs) if md["replaced"]}
    top = {
        "cardholder_name": claims.resolve("cardholder_name", ["statement"], stmt_rule, consistency),
        "card_last4": claims.resolve("card_last4", ["statement"], stmt_rule, consistency),
        "card_rail": claims.resolve("card_rail", [], "", consistency),
        "statement_date": claims.resolve("statement_date", ["statement"], stmt_rule, consistency),
        "account_opening_date": claims.resolve("account_opening_date", [], "", consistency),
        "first_deposit_date": claims.resolve("first_deposit_date", [], "", consistency),
        "notice_channel": claims.resolve("notice_channel", [], "", consistency),
        "notice_date": claims.resolve("notice_date", [], "", consistency),
        "case_reference": claims.resolve("case_reference", ["latest_bank"],
                                         "A later bank letter replaces an earlier one.", consistency),
    }
    merchant_rule = "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."
    for p in range(len(order)):
        base = f"transactions[{p}]"
        g = {}
        for fld in ("transaction_date", "posting_date", "amount", "currency", "merchant_as_on_statement"):
            g[fld] = claims.resolve(f"{base}.{fld}", ["statement"], stmt_rule, consistency)
        g["transaction_type"] = claims.resolve(f"{base}.transaction_type", [], "", consistency)
        g["claimed_issue"] = claims.resolve(f"{base}.claimed_issue", [], "", consistency)
        g["merchant_response"] = claims.resolve(f"{base}.merchant_response", ["latest_merchant", "merchant_doc"],
                                                merchant_rule, consistency)
        g["refund_amount"] = claims.resolve(f"{base}.refund_amount", ["latest_merchant", "merchant_doc"],
                                            merchant_rule, consistency)
        gold_txs[p] = g
    consistency.sort(key=lambda c: (c["field"].startswith("transactions"), c["field"]))
    target = dict(top)
    target["transactions"] = gold_txs
    target["consistency"] = consistency
    codes_in_order = [txs[ti]["code"] for ti in order]
    amounts = [txs[ti]["value"] for ti in order]
    primary_pos = max(range(len(order)), key=lambda p: (amounts[p], -p))
    case_codes = [codes_in_order[primary_pos]]
    for c in codes_in_order:
        if c not in case_codes:
            case_codes.append(c)
    facts = {"card_rail": rail, "locale": locale, "statement_date": top["statement_date"]["value"],
             "first_deposit_date": top["first_deposit_date"]["value"], "notice_date": top["notice_date"]["value"],
             "transactions": [{"code": codes_in_order[p], "transaction_date": gold_txs[p]["transaction_date"]["value"],
                               "transaction_type": gold_txs[p]["transaction_type"]["value"],
                               "notice_date": tx_notice[order[p]].isoformat()}
                              for p in range(len(order))]}
    if len({d.date for d in docs}) >= 3:
        noise.append("mixed_date_formats")
    layout = ("statement_first" if statement_first else "contacts_first") + "/" + layout_stmt
    meta = {"workflow": "3A", "locale": locale, "noise_ops": sorted(set(noise)), "layout": layout,
            "gold_class": CODE_ISSUE[codes_in_order[primary_pos]], "linked_codes": {"dispute_category": case_codes},
            "transaction_codes": codes_in_order, "case_codes": case_codes, "rules": dispute_rules(facts),
            "documents": len(docs), "notice": {"date": gold_notice[0].isoformat(), "channel": gold_notice[2]}}
    return {"text": text, "target": target, "renderer": "packet", "meta": meta}


def gen_extract(rng: random.Random) -> dict:
    return generate_packet(rng)


def gen_code(rng: random.Random) -> dict:
    item = generate_packet(rng)
    meta = dict(item["meta"])
    meta["gold_class"] = meta["case_codes"][0]
    meta["extract_target"] = item["target"]
    target = {"code": meta["case_codes"], "transaction_codes": meta["transaction_codes"]}
    return {"text": item["text"], "target": target, "renderer": "packet", "meta": meta}


GENERATORS = {("a-extract", "dispute"): gen_extract, ("a-code", "dispute"): gen_code}


# ------------------------------------------------------------------ checks

DATE_FIELDS = ("statement_date", "account_opening_date", "first_deposit_date", "notice_date")
_HEAD = re.compile(r"=== Document \d+ of \d+: (.*?), (.*), (.*?) ===")
PROOF_TYPES = ("Receipt", "Order confirmation", "Booking confirmation", "ATM receipt")


def _day(s: str, locale: str) -> _dt.date | None:
    """A date as fmt_date or say_date writes it."""
    for f in ("%Y-%m-%d", "%B %d, %Y", "%d %b %Y", "%b %d, %Y", "%d/%m/%Y" if locale == "UK" else "%m/%d/%Y"):
        try:
            return _dt.datetime.strptime(s.strip(), f).date()
        except ValueError:
            pass
    return None


def _check_notice_and_proofs(docs: list[str], target: dict, meta: dict) -> list[str]:
    """F552: no customer-to-bank contact before notice_date. F529: each transaction's clocks
    start at a contact that names it, never before. F530: a proof's printed date is gold."""
    out = []
    locale = meta["locale"]
    heads = [_HEAD.match(body.splitlines()[0]) for body in docs]
    day = [_day(h.group(2), locale) if h else None for h in heads]
    contact = [bool(h) and (h.group(1) in CONTACT_TYPES.values() or h.group(3).startswith("Cardholder email"))
               for h in heads]
    notice = _d(target["notice_date"]["value"])
    for k, body in enumerate(docs, start=1):
        if contact[k - 1] and notice and day[k - 1] and day[k - 1] < notice:
            out.append(f"notice_date {notice} is after customer contact document {k} ({day[k - 1]})")
    rows = meta.get("rules", {}).get("transactions", [])
    for p, (tx, row) in enumerate(zip(target["transactions"], rows)):
        start = _d(row.get("notice_date")) or notice
        if start is None or "resolve_by" not in row or row["resolve_by"] == UNKNOWN:
            continue
        k_in = tx["claimed_issue"]["source_document"]
        if not k_in or not day[k_in - 1]:
            continue
        names = [day[k_in - 1]]
        call = re.search(r"I already phoned you about this on (.+?) but", docs[k_in - 1])
        if call and _day(call.group(1), locale):
            names.append(_day(call.group(1), locale))   # an earlier call reported in the introducing contact
        amt = tx["amount"]["value"]
        for k, body in enumerate(docs, start=1):
            if (amt != UNKNOWN and heads[k - 1] and heads[k - 1].group(3).startswith("Cardholder email (forwarding")
                    and day[k - 1] and appears(amt, body, "amount")):
                names.append(day[k - 1])
        if start < min(names):
            out.append(f"transactions[{p}]: clocks start {start}, before the first contact naming it ({min(names)})")
        if start > day[k_in - 1]:
            out.append(f"transactions[{p}]: clocks start {start}, after the contact that raises it")
        if "acknowledge_by" in row and row["acknowledge_by"] != (start + _dt.timedelta(days=30)).isoformat():
            out.append(f"transactions[{p}]: acknowledge_by does not follow its notice {start}")
        if "provisional_credit_by" in row:
            if row["provisional_credit_by"] != add_business_days(start, 20 if row["new_account"] == "yes" else 10).isoformat():
                out.append(f"transactions[{p}]: provisional_credit_by does not follow its notice {start}")
            if row["resolve_by"] not in ((start + _dt.timedelta(days=45)).isoformat(),
                                         (start + _dt.timedelta(days=90)).isoformat()):
                out.append(f"transactions[{p}]: resolve_by does not follow its notice {start}")
    for k, body in enumerate(docs, start=1):
        h = heads[k - 1]
        if not h or h.group(1) not in PROOF_TYPES:
            continue
        dm = re.search(r"^(?:DATE|Date:) (.+)$", body, re.M)
        am = re.search(r"^(?:WITHDRAWAL REQUESTED|Total:) (.+)$", body, re.M)
        printed = _day(dm.group(1), locale) if dm else None
        shown = re.search(r"\d[\d,]*\.\d{2}", am.group(1)) if am else None
        if not printed or not shown:
            continue
        codes = meta.get("transaction_codes", [])
        for p, tx in enumerate(target["transactions"]):
            if p < len(codes) and codes[p] == "DSP-AP-02":
                continue   # a cash receipt dates the cash payment, not the card charge
            if (tx["amount"]["value"] != UNKNOWN and float(tx["amount"]["value"]) == float(shown.group(0).replace(",", ""))
                    and tx["transaction_date"]["value"] == UNKNOWN):
                out.append(f"transactions[{p}].transaction_date UNKNOWN but proof document {k} prints {printed}")
    return out


def _check_extract(text: str, target: dict, meta: dict) -> list[str]:
    out = []
    docs = split_documents(text)
    n = len(docs)
    out += _check_notice_and_proofs(docs, target, meta)
    if not 3 <= n <= 6:
        out.append(f"{n} documents, expected 3 to 6")
    for f in DATE_FIELDS:
        p = grounded(target[f]["value"], target[f]["source_document"], text, "date")
        if p:
            out.append(f"{f}: {p}")
    for f in ("cardholder_name", "card_last4", "case_reference"):
        p = grounded(target[f]["value"], target[f]["source_document"], text, "text")
        if p:
            out.append(f"{f}: {p}")
    for i, tx in enumerate(target["transactions"]):
        for f, kind in (("transaction_date", "date"), ("posting_date", "date"), ("amount", "amount"),
                        ("refund_amount", "amount"), ("currency", "text")):
            p = grounded(tx[f]["value"], tx[f]["source_document"], text, kind)
            if p:
                out.append(f"transactions[{i}].{f}: {p}")
        m = tx["merchant_as_on_statement"]
        if m["value"] != UNKNOWN:
            body = docs[m["source_document"] - 1]
            if not appears(m["value"], body) and not all(appears(part, body) for part in m["value"].split(" ")):
                out.append(f"transactions[{i}].merchant_as_on_statement not in document {m['source_document']}")
    copies = {k for k, body in enumerate(docs, start=1) if "(second copy)" in body.splitlines()[0]}
    for f in DATE_FIELDS + ("cardholder_name", "card_last4", "case_reference", "card_rail", "notice_channel"):
        if target[f]["source_document"] in copies:
            out.append(f"{f}: source is a second copy")
    for i, tx in enumerate(target["transactions"]):
        if any(v["source_document"] in copies for v in tx.values()):
            out.append(f"transactions[{i}]: a source is a second copy")
    for c in target["consistency"]:
        if copies & set(c["documents"]) or c["authoritative_document"] in copies:
            out.append(f"consistency {c['field']}: lists a second copy")
        if c["authoritative_document"] not in c["documents"] or any(not 1 <= d <= n for d in c["documents"]):
            out.append(f"consistency {c['field']}: bad documents {c['documents']}")
        if c["documents"] != sorted(set(c["documents"])):
            out.append(f"consistency {c['field']}: documents not ascending")
    if meta["locale"] == "US" and "GBP" in text:
        out.append("US packet mentions GBP")
    if meta["locale"] == "UK" and "USD" in text:
        out.append("UK packet mentions USD")
    for k, body in enumerate(docs, start=1):
        if body.startswith(f"=== Document {k} of {n}: Call note") and "attached" in body.lower():
            out.append("call note says attached")
    for t in target["transactions"]:
        if t["claimed_issue"]["value"] == UNKNOWN or t["amount"]["value"] == UNKNOWN:
            out.append("a disputed transaction with no issue or amount")
    return out


def check(pack: str, subtask: str, item: dict) -> list[str]:
    text, target, meta = item["text"], item["target"], item["meta"]
    if pack == "a-extract":
        return _check_extract(text, target, meta)
    out = []
    codes = target["code"]
    if len(set(codes)) != len(codes):
        out.append("duplicate codes")
    if set(codes) != set(target["transaction_codes"]):
        out.append("case codes differ from transaction codes")
    unknown = [c for c in codes if c not in taxonomy()]
    if unknown:
        out.append(f"unknown codes {unknown}")
    out += _check_extract(text, meta["extract_target"], meta)
    return out
