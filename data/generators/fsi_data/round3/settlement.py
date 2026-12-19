"""Round-3 securities settlement packets (ROUND3-SPEC section 2).

One packet is the life of one settlement instruction: the instruction summary
from the firm's settlement system, two to six status advices from the
custodian (MT548-style tag blocks and sese.024-style XML, mixed), and in some
cases a desk chat. Realistic noise: advices out of order, a duplicate advice,
a cancelled and re-sent instruction, an advice forwarded in a custodian email
and mixed date formats in the headers. Partial settlement follows the T2S
behaviour: part of the quantity settles, the rest stays pending and is
reported as settled and remaining quantity and cash.

Two items come from these packets:
- a-extract/settlement: instruction fields, a status timeline, the latest
  status, settled and remaining quantity and cash, and a consistency list;
- a-code/settlement_break: the break reasons still open at the latest advice,
  primary first, from data/taxonomies/settlement_break_reasons.json.

Message structures are described in our own words with synthetic values
(ZZ-country BICs and ISINs); no message standard text is copied.
"""
from __future__ import annotations

import datetime as _dt
import json
import random
import re

from .. import UNKNOWN
from ..common import (ROOT, TAXONOMY_DIR, business_days_after, fmt_date, is_business_day, person,
                      synthetic_bic, synthetic_isin)
from .packet import Doc, assemble, date_variants, forwarded, split_documents, sv

WORKFLOW = "3B"

# ------------------------------------------------------------------ markets

MARKETS = {
    # cycle: business days from trade to intended settlement in 2026 (US T+1
    # since May 2024; the UK and the EU are still T+2 in 2026).
    "US": {"ccy": "USD", "cycle": 1, "psets": ["CSDUZZN1", "CSDUZZN2XXX"], "styles": ("us", "long", "iso"),
           "open": 15, "instruct": (17, 21)},
    "UK": {"ccy": "GBP", "cycle": 2, "psets": ["CSDGZZL1", "ICSDZZB1XXX"], "styles": ("uk", "short", "iso"),
           "open": 9, "instruct": (11, 17)},
    "EU": {"ccy": "EUR", "cycle": 2, "psets": ["CSDEZZF1", "CSDEZZD2", "ICSDZZB1XXX"], "styles": ("iso", "short", "dot"),
           "open": 9, "instruct": (11, 17)},
}
# "open": the first UTC hour on trade date at which a trade can have been executed
# and booked (an hour or so after the market opens); "instruct": the UTC hours in
# which the instruction goes out on trade date. No message on trade date comes
# before the open (review round 13: an unmatch at 05:45Z and a cancellation at
# 06:59Z on trade date).
_EU_CLOSED = {_dt.date(2026, 1, 1), _dt.date(2026, 4, 3), _dt.date(2026, 4, 6), _dt.date(2026, 5, 1),
              _dt.date(2026, 12, 25), _dt.date(2026, 12, 26), _dt.date(2027, 1, 1)}


def bday(d: _dt.date, market: str) -> bool:
    if market == "EU":
        return d.weekday() < 5 and d not in _EU_CLOSED
    return is_business_day(d, market)


def bdays_after(d: _dt.date, n: int, market: str) -> _dt.date:
    if market == "EU":
        out = d
        while n > 0:
            out += _dt.timedelta(days=1)
            if bday(out, market):
                n -= 1
        return out
    return business_days_after(d, n, market)


def fdate(d: _dt.date, style: str) -> str:
    if style == "dot":
        return f"{d.day:02d}.{d.month:02d}.{d.year}"
    if style == "swift":
        return d.strftime("%Y%m%d")
    return fmt_date(d, style)


# -------------------------------------------------------------- vocabulary

ISSUERS = ["Exampleton Holdings", "Mockridge Industrial", "Placeholt Energy", "Synthby Telecom",
           "Demoworth Retail", "Quillfeather Pharma", "Sandboxer Logistics", "Templeby Utilities",
           "Notreal Capital", "Proxley Foods", "Fictor Mining", "Stubbington Media"]
FIRMS = ["Examplegate Asset Management", "Mockford Pension Fund", "Draftwell Capital Partners",
         "Samplefield Investments", "Testwood Wealth"]
CUSTODIANS = ["Custodian Bank Example", "Global Custody Example", "Sub-custodian Example"]
BROKERS = ["Example Securities", "Sampleton Brokers", "Mockridge Markets", "Placeholt Execution"]

STATUS_SWIFT = {"acknowledged": ("IPRC", "PACK"), "matched": ("MTCH", "MACH"), "unmatched": ("MTCH", "NMAT"),
                "pending": ("SETT", "PEND"), "failed": ("SETT", "PENF"), "partially_settled": ("SETT", "PEND"),
                "settled": ("SETT", "SETT"), "cancelled": ("CPRC", "CAND"), "rejected": ("IPRC", "REJT")}
STATUS_XML = {"acknowledged": ("PrcgSts", "AckdAccptd"), "matched": ("MtchgSts", "Mtchd"),
              "unmatched": ("MtchgSts", "Umtchd"), "pending": ("SttlmSts", "Pdg"), "failed": ("SttlmSts", "Flng"),
              "partially_settled": ("SttlmSts", "Pdg"), "settled": ("SttlmSts", "Sttld"),
              "cancelled": ("CxlSts", "Canc"), "rejected": ("PrcgSts", "Rjctd")}

# Four-letter reason codes we use, by status kind (our own short glosses).
UNMATCHED_CODES = ["CMIS", "DQUA", "DMON", "DDAT", "DSEC", "DDEA", "DCUR", "DEPT", "SAFE"]
NO_CPTY_INSTRUCTION = {"SBR-CPM-01", "SBR-CPM-04"}   # counterparty not instructed; counterparty DK
PENDING_CODES = ["LACK", "MONY", "CLAC", "CMON", "BLOC", "LATE", "FUTU", "CYCL"]

# Taxonomy code -> (status kind, reason code or None, narrative cues when the
# advice narrates the reason). A reason code alone is enough only when it maps
# to exactly one taxonomy code; shared codes always come with a narrative.
SIGNALS = {
    "SBR-CPM-01": ("unmatched", "CMIS", None),
    "SBR-TDM-01": ("unmatched", "DQUA", None),
    "SBR-TDM-02": ("unmatched", "DMON", "CONSIDERATION OUTSIDE MATCHING TOLERANCE VS COUNTERPARTY"),
    "SBR-TDM-03": ("unmatched", "DCUR", None),
    "SBR-TDM-04": ("unmatched", "DDEA", None),
    "SBR-TDM-05": ("unmatched", "DMON", "ACCRUED INTEREST DIFFERS, CPTY USES DIFFERENT DAY COUNT"),
    "SBR-TDM-06": ("unmatched", "DDAT", "COUNTERPARTY INSTRUCTED A DIFFERENT SETTLEMENT DATE"),
    "SBR-TDM-07": ("unmatched", "DSEC", None),
    "SBR-TDM-08": ("unmatched", None, "CPTY INSTRUCTED FREE OF PAYMENT, OURS IS AGAINST PAYMENT"),
    "SBR-SSI-03": ("unmatched", "DEPT", None),
    "SBR-SSI-04": ("unmatched", "SAFE", None),
    "SBR-SSI-05": ("pending", None, "CASH CORRESPONDENT ON INSTRUCTION INCORRECT FOR CASH LEG"),
    "SBR-SSI-01": ("pending", None, "NO SSI HELD FOR COUNTERPARTY IN THIS MARKET, PLEASE ADVISE"),
    "SBR-SSI-02": ("pending", None, "CPTY CHANGED SETTLEMENT AGENT, AGENT ON INSTRUCTION NO LONGER VALID"),
    "SBR-CPM-04": ("unmatched", None, "COUNTERPARTY DOES NOT KNOW THIS TRADE (DK)"),
    "SBR-OPS-03": ("unmatched", None, "DUPLICATE OF AN EARLIER INSTRUCTION FOR THE SAME TRADE"),
    # What a custodian can see: the counterparty's terms, not our front office (review round 14).
    "SBR-OPS-05": ("unmatched", None, "CPTY INSTRUCTED AMENDED TRADE TERMS, YOUR INSTRUCTION SHOWS ORIGINAL TERMS"),
    "SBR-CAH-04": ("unmatched", None, "ISIN REPLACED AFTER MERGER, INSTRUCTION QUOTES OLD LINE"),
    "SBR-SEC-01": ("pending", "LACK", None),
    "SBR-CPM-02": ("pending", "CLAC", None),
    "SBR-CSH-01": ("pending", "MONY", None),
    "SBR-CPM-03": ("pending", "CMON", None),
    "SBR-OPS-01": ("pending", "LATE", None),
    "SBR-SEC-04": ("pending", "BLOC", "POSITION PLEDGED AS COLLATERAL, NOT FREE TO DELIVER"),
    "SBR-CAH-01": ("pending", "BLOC", "SECURITIES BLOCKED FOR CORPORATE ACTION ELECTION PERIOD"),
    "SBR-CAH-03": ("pending", "BLOC", "REGULATORY FREEZE ON THE POSITION, SANCTIONS SCREENING HOLD"),
    "SBR-CAH-02": ("pending", None, "SETTLEMENT HALTED, SECURITY SUSPENDED FROM TRADING"),
    "SBR-CAH-05": ("pending", None, "AWAITING RE-REGISTRATION BY TRANSFER AGENT"),
    "SBR-SEC-02": ("pending", None, "AWAITING INCOMING DELIVERY ON LINKED PURCHASE, CHAIN FAIL"),
    "SBR-SEC-03": ("pending", None, "SECURITIES ON LOAN, RECALL NOT YET RETURNED"),
    "SBR-SEC-05": ("partially_settled", "PART", None),
    "SBR-SEC-06": ("pending", None, "POSITION IN TRANSIT BETWEEN DEPOSITORIES, REALIGNMENT NOT COMPLETE"),
    "SBR-CSH-02": ("pending", None, "CASH CAP REACHED AT SETTLEMENT AGENT, PAYMENT HELD"),
    "SBR-CSH-03": ("pending", None, "CURRENCY NOT FUNDED, FX SPOT FOR CASH LEG NOT SETTLED"),
    "SBR-CSH-04": ("failed", None, "CASH LEG RELEASED AFTER PAYMENT SYSTEM CUT-OFF"),
    "SBR-CPM-05": ("pending", "FUTU", "MARKET CLOSED ON INTENDED SETTLEMENT DATE, LOCAL HOLIDAY, WILL SETTLE NEXT BUSINESS DAY"),
    "SBR-CPM-06": ("pending", "CYCL", "DEPOSITORY BATCH DELAYED BY OUTAGE, AWAITING NEXT CYCLE"),
    "SBR-OPS-02": ("pending", None, "INSTRUCTION HELD IN REPAIR AT AGENT, NOT RELEASED TO DEPOSITORY"),
    "SBR-OPS-04": ("rejected", None, "INSTRUCTION REJECTED, MANDATORY FIELD MISSING"),
    "SBR-STA-01": ("pending", None, "SECURITY NOT ON AGENT STATIC, INSTRUCTION CANNOT BE PROCESSED"),
    "SBR-STA-02": ("pending", None, "ACCOUNT FOR THIS COUNTERPARTY NOT SET UP AT AGENT"),
    "SBR-STA-03": ("rejected", None, "ACCOUNT NOT ENABLED FOR THIS MARKET OR INSTRUMENT TYPE"),
    "SBR-STA-04": ("unmatched", "DDAT", "ISD ON YOUR INSTRUCTION DOES NOT FOLLOW THE MARKET SETTLEMENT CYCLE, CHECK YOUR CALENDAR"),
}
# Breaks the agent reports before it can accept or match the instruction: they
# never follow an acceptance or a match on the same instruction (review round 12).
PRE_MATCH = {"SBR-STA-01", "SBR-STA-02", "SBR-SSI-01", "SBR-SSI-02", "SBR-OPS-02"}
# Breaks that stand alone (review round 13): FUTU means the instruction is only
# awaiting its settlement date, so a market holiday is never reported beside
# another break, and it never turns into a fail.
SOLO = {"SBR-CPM-05"}
# Reason codes shared by several taxonomy codes: the advice always narrates them.
SHARED = sorted({rc for _, rc, _ in SIGNALS.values() if rc and
                 sum(1 for v in SIGNALS.values() if v[1] == rc) > 1})

AP, DEL, REC = {"DVP", "RVP"}, {"DVP", "DFP"}, {"RVP", "RFP"}
ALL_TYPES = {"DVP", "RVP", "DFP", "RFP"}
# Settlement types a reason can occur on. We deliver on DVP and DFP and pay on
# RVP; the counterparty delivers on RVP and RFP and pays on DVP. Free-of-payment
# instructions have no cash leg, so no cash or amount reasons.
REASON_FITS = {"LACK": DEL, "CLAC": REC, "MONY": {"RVP"}, "CMON": {"DVP"},
               "DMON": AP, "DDEA": AP, "DCUR": AP}
CODE_FITS = {"SBR-SEC-01": DEL, "SBR-CPM-02": REC, "SBR-CSH-01": {"RVP"}, "SBR-CPM-03": {"DVP"},
             "SBR-CSH-02": {"RVP"}, "SBR-CSH-03": {"RVP"}, "SBR-CSH-04": {"RVP"}, "SBR-SSI-05": AP,
             "SBR-TDM-02": AP, "SBR-TDM-03": AP, "SBR-TDM-04": AP, "SBR-TDM-05": AP, "SBR-TDM-08": AP,
             "SBR-SEC-02": DEL, "SBR-SEC-03": DEL, "SBR-SEC-04": DEL, "SBR-CAH-01": DEL, "SBR-CAH-05": DEL,
             "SBR-SEC-06": DEL}


def reason_fits(code: str, stype: str) -> bool:
    return stype in REASON_FITS.get(code, ALL_TYPES)


def code_fits(code: str, sc: dict) -> bool:
    if code == "SBR-TDM-05" and not sc["bond"]:
        return False
    return sc["stype"] in CODE_FITS.get(code, ALL_TYPES)


# Plain-words descriptions the desk uses in chat for each code.
CHAT_WORDS = {
    "SBR-CPM-01": "the counterparty still hasn't instructed", "SBR-TDM-01": "quantities don't agree with the broker",
    "SBR-TDM-02": "cash amount is out of tolerance vs the broker", "SBR-TDM-03": "they instructed in a different currency",
    "SBR-TDM-04": "the broker booked a different price", "SBR-TDM-05": "their accrued interest is different",
    "SBR-TDM-06": "they have a different settlement date", "SBR-TDM-07": "they booked a different ISIN",
    "SBR-TDM-08": "they sent it free of payment", "SBR-SSI-03": "place of settlement differs",
    "SBR-SSI-04": "the safekeeping account on one side is wrong", "SBR-SSI-05": "the cash correspondent is wrong",
    "SBR-SSI-01": "we have no SSI for them in this market", "SBR-SSI-02": "their SSI is stale, they moved agent",
    "SBR-CPM-04": "broker DK'd the trade", "SBR-OPS-03": "we instructed it twice",
    "SBR-OPS-05": "FO amended the trade after we instructed", "SBR-CAH-04": "the ISIN changed after the merger",
    "SBR-SEC-01": "we're short the position", "SBR-CPM-02": "the broker is short the stock",
    "SBR-CSH-01": "our cash account is underfunded", "SBR-CPM-03": "the counterparty is short of cash",
    "SBR-OPS-01": "we sent the instruction after the deadline", "SBR-SEC-04": "the position is pledged as collateral",
    "SBR-CAH-01": "the shares are blocked for the election period", "SBR-CAH-03": "there's a legal hold on the holding",
    "SBR-CAH-02": "the security is suspended", "SBR-CAH-05": "registrar hasn't re-registered the shares",
    "SBR-SEC-02": "the incoming leg from the other broker failed", "SBR-SEC-03": "the stock is out on loan",
    "SBR-SEC-05": "only part was available, the rest is still open",
    "SBR-SEC-06": "the position is still in transit between depositories",
    "SBR-CSH-02": "we hit the cash cap at the agent", "SBR-CSH-03": "the FX funding hasn't settled",
    "SBR-CSH-04": "we missed the cash cut-off", "SBR-CPM-05": "it's a market holiday there",
    "SBR-CPM-06": "the CSD had an outage", "SBR-OPS-02": "it's stuck in repair, never went out",
    "SBR-OPS-04": "it was rejected for a missing field", "SBR-STA-01": "the security isn't set up in static",
    "SBR-STA-02": "the counterparty account isn't set up", "SBR-STA-03": "our account isn't enabled in that market",
    "SBR-STA-04": "the settlement calendar in static is wrong",
}

_TAX = None


def taxonomy() -> dict[str, str]:
    global _TAX
    if _TAX is None:
        d = json.loads((TAXONOMY_DIR / "settlement_break_reasons.json").read_text(encoding="utf-8"))
        _TAX = {x["code"]: x["name"] for x in d["labels"]}
    return _TAX


# ------------------------------------------------------------------ helpers

def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def money_swift(cents: int) -> str:
    return f"{cents // 100},{cents % 100:02d}"


def money_disp(cents: int) -> str:
    return f"{cents / 100:,.2f}"


def ts_iso(t: _dt.datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%S")


# One reference format per source (review round 13): the firm's settlement
# system numbers every instruction with one prefix, and the custodian numbers
# every advice with one prefix.
REF_PREFIXES = ["SI", "STL", "INS", "BO"]
SEME_PREFIXES = ["CST", "S", "GC"]


def _ref(rng: random.Random, prefix: str) -> str:
    return prefix + f"{rng.randint(10 ** 7, 10 ** 8 - 1)}"


def _seme(rng: random.Random, prefix: str) -> str:
    return prefix + f"{rng.randint(10 ** 9, 10 ** 10 - 1)}"


def _account(rng: random.Random) -> str:
    return rng.choice(["", "SAFE-", "SK"]) + f"{rng.randint(10 ** 7, 10 ** 8 - 1)}"


# ----------------------------------------------------------------- scenario

def _scenario(rng: random.Random) -> dict:
    market = rng.choice(["US", "US", "UK", "EU", "EU"])
    m = MARKETS[market]
    trade = _dt.date(2026, 1, 5) + _dt.timedelta(days=rng.randint(0, 300))
    while not bday(trade, market):
        trade += _dt.timedelta(days=1)
    isd = bdays_after(trade, m["cycle"], market)
    bond = rng.random() < 0.35
    stype = rng.choices(["DVP", "RVP", "DFP", "RFP"], [0.42, 0.38, 0.1, 0.1])[0]
    if bond:
        qty = rng.randint(50, 20000) * 1000
        price_c = rng.randint(8500, 11500)          # per 100 face, in cents
        cents = qty * price_c // 100 + rng.randint(0, qty // 50)   # plus accrued interest
        desc = f"{rng.choice(ISSUERS).upper()} {rng.choice(['2.25', '3.5', '4.125', '5.0', '1.75'])}% {rng.randint(2028, 2041)}"
    else:
        qty = rng.choice([rng.randint(1, 500) * 100, rng.randint(1, 99) * 1000, rng.randint(1000, 250000)])
        price_c = rng.randint(500, 40000)
        cents = qty * price_c
        desc = f"{rng.choice(ISSUERS).upper()} {rng.choice(['ORD', 'COM', 'ORD SHS', 'CL A'])}"
    ref_prefix, seme_prefix = rng.choice(REF_PREFIXES), rng.choice(SEME_PREFIXES)
    # One print style per source: the settlement system prints every export the
    # same way and the custodian's gateway stamps every MT548 with one banner.
    export = {"stype_label": rng.randrange(3), "qty_commas": rng.random() < 0.6, "show_fund": rng.random() < 0.5,
              "show_custodian": rng.random() < 0.4, "banner": rng.randrange(3)}
    return {"export": export,
        "market": market, "ccy": m["ccy"], "trade": trade, "isd": isd, "bond": bond, "stype": stype,
        "qty": qty, "raw_cents": cents, "cents": cents if stype in ("DVP", "RVP") else None, "isin": synthetic_isin(rng), "desc": desc,
        "ref": _ref(rng, ref_prefix), "ref_prefix": ref_prefix, "seme_prefix": seme_prefix,
        "account": _account(rng), "cpty_bic": synthetic_bic(rng), "our_bic": synthetic_bic(rng),
        "cust_bic": synthetic_bic(rng), "pset": rng.choice(m["psets"]), "broker": rng.choice(BROKERS),
        "firm": rng.choice(FIRMS), "custodian": rng.choice(CUSTODIANS),
    }


def _partial_split(rng: random.Random, sc: dict) -> tuple[int, int | None]:
    lot = 1000 if sc["bond"] else 100 if sc["qty"] >= 1000 else 1
    steps = max(1, sc["qty"] // lot)
    part = max(1, int(steps * rng.uniform(0.2, 0.85))) * lot
    if part >= sc["qty"]:
        part = sc["qty"] - lot if sc["qty"] > lot else max(1, sc["qty"] // 2)
    cash = None if sc["cents"] is None else sc["cents"] * part // sc["qty"]
    return part, cash


# Status paths ending in each latest status. Each step: (status, reason pool).
def _path(rng: random.Random, final: str, partial_before_settle: bool) -> list[str]:
    head = ["acknowledged"] if rng.random() < 0.75 else []
    if final == "acknowledged":
        return ["acknowledged"] + (["acknowledged"] if rng.random() < 0.3 else [])
    if final == "unmatched":
        return head + ["unmatched"] * rng.randint(1 if head else 2, 3)
    pre = head + (["unmatched"] if rng.random() < 0.35 else [])
    if final == "matched":
        return pre + ["matched"] if pre else ["unmatched", "matched"]
    if final == "cancelled":
        return (pre or ["acknowledged"]) + ["cancelled"]
    body = pre + (["matched"] if rng.random() < 0.85 else [])
    if not body:
        body = ["acknowledged"]
    if final == "pending":
        return body + ["pending"] * rng.randint(1, 2)
    if final == "failed":
        return body + (["pending"] if rng.random() < 0.6 else []) + ["failed"]
    if final == "partially_settled":
        return body + (["pending"] if rng.random() < 0.5 else []) + ["partially_settled"]
    # settled
    mid = (["pending"] if rng.random() < 0.35 else []) + (["partially_settled"] if partial_before_settle else [])
    return body + mid + ["settled"]


CUSTODIAN_LEADS = ["Please see the advice from our settlements team below.",
                   "Our settlements team sent the status below on your instruction.",
                   "Forwarding the latest status from our settlements desk.",
                   "See below the advice our settlements area issued on this instruction."]
# Reasons that compare our instruction with the counterparty's: with no counterparty
# instruction (CMIS) there is nothing to compare (review round 17, a-extract-r3train-1308).
FIELD_MISMATCH = {"DQUA", "DMON", "DDAT", "DSEC", "DDEA", "DCUR", "DEPT", "SAFE"}


def _reasons(rng: random.Random, status: str, sc: dict) -> list[str]:
    if status in ("acknowledged", "matched", "settled"):
        return []
    if status == "cancelled":
        # Our own cancellation (CANI); the depository's system cancel (CANS) only
        # comes after weeks of recycling, which these packets never span.
        return ["CANI"]
    n = 1 if rng.random() < 0.86 else rng.choice([2, 2, 3])
    if status == "partially_settled":
        # T2S partials come from a securities shortfall on the delivering side.
        return ["PART"] + ([("LACK" if sc["stype"] in DEL else "CLAC")] if n > 1 else [])
    if status == "unmatched":
        pool = list(UNMATCHED_CODES)
    else:
        # No FUTU here: pending and later advices come on or after the ISD, when
        # "awaiting settlement date" no longer holds (review round 17, a-extract-r3train-1308).
        pool = ["LACK", "MONY", "CLAC", "CMON", "BLOC", "LATE", "CYCL"]
    pool = [c for c in pool if reason_fits(c, sc["stype"])]
    out = rng.sample(pool, min(n, len(pool)))
    if "CMIS" in out:
        return ["CMIS"]
    # Awaiting settlement date says nothing else is wrong: never beside another reason.
    return ["FUTU"] if out == ["FUTU"] else [c for c in out if c != "FUTU"]


def _times(rng: random.Random, sc: dict, statuses: list[str]) -> list[_dt.datetime]:
    """Increasing timestamps: acknowledgement and matching on trade date or the
    day after, settlement statuses from the intended settlement date on."""
    out = []
    lo, hi = MARKETS[sc["market"]]["instruct"]
    t = _dt.datetime.combine(sc["trade"], _dt.time(rng.randint(lo, hi), rng.randint(0, 59), rng.randint(0, 59)))
    settle_day = _dt.datetime.combine(sc["isd"], _dt.time(rng.randint(5, 9), rng.randint(0, 59), rng.randint(0, 59)))
    for st in statuses:
        if st in ("pending", "failed", "partially_settled", "settled") and t < settle_day:
            t = settle_day
        else:
            t = t + _dt.timedelta(minutes=rng.randint(3, 400), seconds=rng.randint(0, 59))
        if st == "failed" and t.hour < 16:
            t = t.replace(hour=rng.randint(16, 19))
        if t.weekday() >= 5:
            t += _dt.timedelta(days=7 - t.weekday())
        out.append(t)
    return out


# ------------------------------------------------------------------ renderers

def render_swift(rng: random.Random, sc: dict, adv: dict, inst: dict) -> str:
    rx = adv["received"]
    lines = [[f"Gateway receipt time: {rx.strftime('%Y-%m-%d %H:%M:%S')}",
              f"Received via SWIFT gateway {rx.strftime('%Y-%m-%d %H:%M:%S')} UTC",
              f"RCVD {rx.strftime('%Y-%m-%d %H:%M:%S')} INPUT QUEUE CUSTODY-IN"][sc["export"]["banner"]],
             f"{{1:F01{sc['our_bic'][:8]}XXXX0000000000}}{{2:O548{sc['cust_bic'][:8]}XXXXN}}{{4:",
             ":16R:GENL", f":20C::SEME//{adv['seme']}", ":23G:INST"]
    if adv.get("prep"):
        lines.append(f":98C::PREP//{adv['prep'].strftime('%Y%m%d%H%M%S')}")
    lines += [":16R:LINK", f":20C::RELA//{inst['ref']}", ":16S:LINK"]
    st = adv["status"]
    if adv.get("with_match") and st in ("pending", "failed", "partially_settled", "settled"):
        lines += [":16R:STAT", ":25D::MTCH//MACH", ":16S:STAT"]
    q, c = STATUS_SWIFT[st]
    lines += [":16R:STAT", f":25D::{q}//{c}"]
    for code, narr in zip(adv["reasons"], adv["narrs"]):
        lines += [":16R:REAS", f":24B::{c}//{code}"]
        if narr:
            lines.append(f":70D::REAS//{narr}")
        lines.append(":16S:REAS")
    full = adv["full"]
    lines += [":16S:STAT", ":16S:GENL", ":16R:SETTRAN", f":35B:ISIN {inst['isin']}"]
    if full:
        lines.append(sc["desc"])
    lines.append(f":36B::SETT//{'FAMT' if sc['bond'] else 'UNIT'}/{inst['qty']},")
    if adv.get("settled"):
        sq, rq, sa, ra = adv["settled"]
        lines += [f":36B::PSTA//{'FAMT' if sc['bond'] else 'UNIT'}/{sq},",
                  f":36B::RSTA//{'FAMT' if sc['bond'] else 'UNIT'}/{rq},"]
    if inst["cents"] is not None:
        if full:
            lines.append(f":19A::SETT//{sc['ccy']}{money_swift(inst['cents'])}")
        if adv.get("settled") and adv["settled"][2] is not None:
            lines += [f":19A::PSTA//{sc['ccy']}{money_swift(adv['settled'][2])}",
                      f":19A::RSTA//{sc['ccy']}{money_swift(adv['settled'][3])}"]
    deliver = inst["stype"] in ("DVP", "DFP")
    if full:
        lines += [":22F::SETR//TRAD", f":22H::REDE//{'DELI' if deliver else 'RECE'}",
                  f":22H::PAYM//{'APMT' if inst['cents'] is not None else 'FREE'}"]
    lines.append(f":98A::SETT//{inst['isd'].strftime('%Y%m%d')}")
    if full and inst["show_trade"]:
        lines.append(f":98A::TRAD//{inst['trade'].strftime('%Y%m%d')}")
    if full:
        lines += [":16R:SETPRTY", f":95P::{'REAG' if deliver else 'DEAG'}//{inst['cpty_bic']}", ":16S:SETPRTY",
                  ":16R:SETPRTY", f":95P::PSET//{inst['pset']}", ":16S:SETPRTY"]
        if inst["show_account"]:
            lines += [":16R:SETPRTY", f":97A::SAFE//{inst['account']}", ":16S:SETPRTY"]
    lines += [":16S:SETTRAN", "-}"]
    return "\n".join(lines)


def render_xml(rng: random.Random, sc: dict, adv: dict, inst: dict) -> str:
    cre = adv["received"]
    full = adv["full"]
    # Each message has its own identifier, but the custodian's transaction reference stays
    # the same for one instruction across its status advices (review round 18: the
    # AcctSvcrTxId changed on every sese.024). The first advice rendered for it sets it.
    svcr = inst.setdefault("svcr_ref", adv["seme"])
    x = [f"<AppHdr><BizMsgIdr>{adv['seme']}</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr>"
         f"<CreDt>{ts_iso(cre)}Z</CreDt></AppHdr>",
         '<Document xmlns="urn:example:sese.024">', " <SctiesSttlmTxStsAdvc>",
         f"  <TxId><AcctOwnrTxId>{inst['ref']}</AcctOwnrTxId><AcctSvcrTxId>{svcr}</AcctSvcrTxId></TxId>"]
    st = adv["status"]
    if adv.get("with_match") and st in ("pending", "failed", "partially_settled", "settled"):
        x.append("  <MtchgSts><Mtchd/></MtchgSts>")
    block, word = STATUS_XML[st]
    if adv["reasons"]:
        rs = []
        for code, narr in zip(adv["reasons"], adv["narrs"]):
            extra = f"<AddtlRsnInf>{narr}</AddtlRsnInf>" if narr else ""
            rs.append(f"<Rsn><Cd><Cd>{code}</Cd></Cd>{extra}</Rsn>")
        x.append(f"  <{block}><{word}>{''.join(rs)}</{word}></{block}>")
    else:
        x.append(f"  <{block}><{word}/></{block}>")
    unit = "FaceAmt" if sc["bond"] else "Unit"
    if adv.get("settled"):
        sq, rq, sa, ra = adv["settled"]
        x += ["  <PrtlSttlm>", f"   <SttldQty><{unit}>{sq}</{unit}></SttldQty>",
              f"   <RmngQty><{unit}>{rq}</{unit}></RmngQty>"]
        if sa is not None:
            x += [f'   <SttldAmt Ccy="{sc["ccy"]}">{money(sa)}</SttldAmt>',
                  f'   <RmngAmt Ccy="{sc["ccy"]}">{money(ra)}</RmngAmt>']
        x.append("  </PrtlSttlm>")
    deliver = inst["stype"] in ("DVP", "DFP")
    x.append("  <TxDtls>")
    if full:
        x.append(f"   <SctiesMvmntTp>{'DELI' if deliver else 'RECE'}</SctiesMvmntTp>"
                 f"<Pmt>{'APMT' if inst['cents'] is not None else 'FREE'}</Pmt>")
    x += [f"   <FinInstrmId><ISIN>{inst['isin']}</ISIN></FinInstrmId>",
          f"   <SttlmQty><{unit}>{inst['qty']}</{unit}></SttlmQty>"]
    if not full:
        x += [f"   <SttlmDt>{inst['isd'].isoformat()}</SttlmDt>", "  </TxDtls>", " </SctiesSttlmTxStsAdvc>",
              "</Document>"]
        return "\n".join(x)
    if inst["cents"] is not None:
        x.append(f'   <SttlmAmt><Amt Ccy="{sc["ccy"]}">{money(inst["cents"])}</Amt></SttlmAmt>')
    if inst["show_trade"]:
        x.append(f"   <TradDt>{inst['trade'].isoformat()}</TradDt>")
    x.append(f"   <SttlmDt>{inst['isd'].isoformat()}</SttlmDt>")
    if inst["show_account"]:
        x.append(f"   <SfkpgAcct>{inst['account']}</SfkpgAcct>")
    x += ["   <SttlmPties>", f"    <Dpstry><AnyBIC>{inst['pset']}</AnyBIC></Dpstry>",
          f"    <CtrPty Role=\"{'REAG' if deliver else 'DEAG'}\"><AnyBIC>{inst['cpty_bic']}</AnyBIC></CtrPty>",
          "   </SttlmPties>", "  </TxDtls>", " </SctiesSttlmTxStsAdvc>", "</Document>"]
    return "\n".join(x)


STYPE_WORDS = {"DVP": ["DVP", "Deliver vs payment (DVP)", "DELIVER AGAINST PAYMENT - DVP"],
               "RVP": ["RVP", "Receive vs payment (RVP)", "RECEIVE AGAINST PAYMENT - RVP"],
               "DFP": ["DFP", "Deliver free of payment (DFP)", "DELIVER FREE - DFP"],
               "RFP": ["RFP", "Receive free of payment (RFP)", "RECEIVE FREE - RFP"]}


def render_summary(rng: random.Random, sc: dict, inst: dict, layout: str, style: str, state: str,
                   replaces: str | None) -> str:
    ex = sc["export"]
    qty = f"{inst['qty']:,}" if ex["qty_commas"] else str(inst["qty"])
    unit = "FAMT" if sc["bond"] else "UNITS"
    rows = [("Our reference", inst["ref"]), ("Instruction status", state)]
    if replaces:
        rows.append(("Replaces", f"{replaces} (cancelled)"))
    if ex["show_fund"]:
        rows.append(("Fund / client", sc["firm"]))
    rows += [("Executing broker", sc["broker"]),
             ("Settlement type", STYPE_WORDS[inst["stype"]][ex["stype_label"]]),
             ("ISIN", inst["isin"]), ("Security", sc["desc"]), ("Quantity", f"{qty} {unit}")]
    if inst["cents"] is not None:
        rows += [("Settlement amount", money_disp(inst["cents"])), ("Currency", sc["ccy"])]
    else:
        rows += [("Settlement amount", "n/a (free of payment)")]
    if inst["show_trade"]:
        rows.append(("Trade date", fdate(inst["trade"], style)))
    rows.append(("Intended settlement date", fdate(inst["isd"], style)))
    if inst["show_account"]:
        rows.append(("Safekeeping account", inst["account"]))
    deliver = inst["stype"] in ("DVP", "DFP")
    rows += [(f"Counterparty {'receiving' if deliver else 'delivering'} agent", inst["cpty_bic"]),
             ("Place of settlement (PSET)", inst["pset"])]
    if ex["show_custodian"]:
        rows.append(("Our custodian", sc["custodian"]))
    # Booking details a settlement system export carries for the same trade, never gold.
    if "fo" not in sc:
        sc["fo"] = {"trade_id": f"{rng.choice(['FO', 'TRD', 'OMS'])}-{rng.randint(10**6, 10**7 - 1)}",
                    # Every issuer is a company, so shares sit in an equity book and bonds in a credit book.
                    "book": rng.choice(["EQ-CASH-01", "EQ-LONG-ONLY", "MULTI-ASSET-03", "CLIENT-SEG-07"])
                    if not sc["bond"] else rng.choice(["FI-CREDIT-01", "FI-CREDIT-IG-02", "MULTI-ASSET-03"]),
                    "user": f"{rng.choice('ABCDEFGHJKLMNPRSTW')}{rng.choice('ABCDEFGHJKLMNPRSTW')}{rng.randint(10, 99)}",
                    "show": rng.random() < 0.9}
    fo = sc["fo"]
    if fo["show"]:
        rows += [("Front office trade ID", fo["trade_id"]), ("Book", fo["book"]),
                 ("Instruction entered by", fo["user"] if not replaces else f"{fo['user']} (amendment)"),
                 ("Matching", "Required (CSD matching)")]
    if layout == "kv":
        return "\n".join(f"{k}: {v}" for k, v in rows)
    if layout == "screen":
        w = max(len(k) for k, _ in rows) + 3
        head = f"SETTLEMENT INSTRUCTION DETAIL  -  {sc['firm'].upper()}\n" + "=" * 60
        return head + "\n" + "\n".join(f"{k.upper():.<{w}} {v}" for k, v in rows)
    # two-column table export
    w = max(len(k) for k, _ in rows)
    vw = max(len(str(v)) for _, v in rows)
    return ("Field" .ljust(w) + " | Value\n" + "-" * w + "-+-" + "-" * vw + "\n"
            + "\n".join(f"{k.ljust(w)} | {v}" for k, v in rows))


def render_chat(rng: random.Random, sc: dict, inst: dict, when: _dt.datetime, lines: list[str]) -> str:
    # Three different people, none named after the firm or the custodian (review round 14:
    # two desk staff called Draftwell at Draftwell Capital Partners, two people called Kit).
    taken = " ".join(str(v) for v in sc.values() if isinstance(v, str)).lower()
    names: list[str] = []
    firsts: set[str] = set()
    for _ in range(50):
        p = person(rng)
        if p["first"] not in firsts and p["last"].lower() not in taken:
            firsts.add(p["first"])
            names.append(p["full"])
        if len(names) == 3:
            break
    while len(names) < 3:
        names.append(person(rng)["full"])
    # Who speaks next varies: two or three people, usually taking turns.
    people = names[:rng.choice([2, 3, 3])]
    t = when
    out = []
    who = 0
    for i, ln in enumerate(lines):
        t = t + _dt.timedelta(minutes=rng.randint(1, 9))
        if i and rng.random() < 0.75:
            who = rng.choice([j for j in range(len(people)) if j != who])
        out.append(f"[{t.strftime('%H:%M')}] {people[who]}: {ln}")
    return "\n".join(out)


# ------------------------------------------------------------------ builder

def _instruction(sc: dict, rng: random.Random) -> dict:
    return {"ref": sc["ref"], "account": sc["account"], "isin": sc["isin"], "stype": sc["stype"], "qty": sc["qty"],
            "cents": sc["cents"], "trade": sc["trade"], "isd": sc["isd"], "cpty_bic": sc["cpty_bic"],
            "pset": sc["pset"], "show_trade": rng.random() < 0.9, "show_account": rng.random() < 0.88}


def _build(rng: random.Random, code_task: bool) -> dict:
    primary = rng.choice(sorted(taxonomy())) if code_task else None
    sc = _scenario(rng)
    if code_task:
        while primary == "SBR-TDM-05" and not sc["bond"]:
            sc = _scenario(rng)
        if not code_fits(primary, sc):
            sc["stype"] = rng.choice(sorted(CODE_FITS[primary]))
            sc["cents"] = sc["raw_cents"] if sc["stype"] in AP else None
    if code_task and primary == "SBR-STA-04":
        # A wrong calendar in static gives an ISD off the market cycle, so the
        # instruction itself must show it (review round 17, a-code-r3train-2226).
        sc["isd"] = bdays_after(sc["trade"], MARKETS[sc["market"]]["cycle"] + rng.choice([1, 1, 2]), sc["market"])
    live = _instruction(sc, rng)
    noise: list[str] = []
    layout = rng.choice(["kv", "screen", "table"])
    style_hdr_mixed = rng.random() < 0.5
    if style_hdr_mixed:
        noise.append("mixed_date_formats")
    out_of_order = rng.random() < 0.45
    dup = rng.random() < 0.25
    resend = rng.random() < 0.2
    fwd = rng.random() < 0.25
    chat = rng.random() < 0.4
    conflict = chat and rng.random() < 0.5

    # ---- status path for the live instruction
    codes: list[str] = []
    if code_task:
        tax = sorted(taxonomy())
        kind = SIGNALS[primary][0]
        codes = [primary]
        if rng.random() < 0.30 and primary not in SOLO:
            # No counterparty instruction (CMIS) or a DK leaves nothing to compare fields with,
            # so neither pairs with another reason (review round 16, a-code-r3train-2217: SAFE
            # with CMIS; round 15, -0377: a DK with SAFE).
            comp = [c for c in tax if c != primary and SIGNALS[c][0] in (kind, "pending" if kind == "failed" else kind)
                    and SIGNALS[c][1] != SIGNALS[primary][1] and code_fits(c, sc) and c not in SOLO
                    and not NO_CPTY_INSTRUCTION & {c, primary} and c != "SBR-STA-04"
                    and (c in PRE_MATCH) == (primary in PRE_MATCH)]
            if comp:
                codes.append(rng.choice(comp))
        final = {"rejected": "rejected"}.get(kind, kind)
        if final == "pending" and primary not in SOLO and rng.random() < 0.3:
            final = "failed"
        gold_class = primary[:7]
    else:
        final = rng.choices(["settled", "pending", "failed", "partially_settled", "matched", "unmatched",
                             "acknowledged", "cancelled"], [0.33, 0.15, 0.1, 0.14, 0.09, 0.12, 0.03, 0.04])[0]
        gold_class = final
    pre_match = any(c in PRE_MATCH for c in codes)
    if final == "rejected":
        statuses = ["rejected"]
        if rng.random() < 0.5:
            statuses = ["acknowledged", "rejected"]
    elif pre_match:
        # The agent holds the instruction before accepting it, then it misses ISD or is chased.
        statuses = ["pending", "failed" if final == "failed" else "pending"]
    else:
        statuses = _path(rng, final, rng.random() < 0.32 and not code_task)
    if not code_task and sc["cents"] is None:
        pass
    if len(statuses) < 2:
        statuses = (["acknowledged"] + statuses) if statuses[0] != "acknowledged" else statuses + ["matched"]
    statuses = statuses[:6]
    times = _times(rng, sc, statuses)

    advices = []
    # The trailing run of advices with the final status: in a code task they all
    # carry the coded reasons, so a repeated advice never changes its reason
    # without an amendment in between.
    tail_from = len(statuses) - 1
    while tail_from > 0 and statuses[tail_from - 1] == statuses[-1]:
        tail_from -= 1
    for i, (st, t) in enumerate(zip(statuses, times)):
        # A break found before matching is reported from the first advice: an earlier advice never
        # carries a post-matching reason such as CMON (review round 20, a-code-r3train-0378).
        last = i >= tail_from or (code_task and pre_match)
        reasons = _reasons(rng, st, sc) if st != "rejected" else []
        narrs: list = [None] * len(reasons)
        if i > 0 and st == statuses[i - 1] and advices and not (code_task and last):
            reasons, narrs = list(advices[-1]["reasons"]), list(advices[-1]["narrs"])
        elif code_task and last and advices and i > tail_from:
            reasons, narrs = list(advices[-1]["reasons"]), list(advices[-1]["narrs"])
        elif code_task and last:
            blocks = []
            for c in codes:
                _, rc, narr = SIGNALS[c]
                if rc and narr is None:
                    blocks.append((rc, None))
                elif rc and rc in SHARED:
                    blocks.append((rc, narr))
                elif rc:
                    blocks.append((rc, narr if rng.random() < 0.6 else None))
                else:
                    blocks.append(("NARR", narr))
            reasons, narrs = [b[0] for b in blocks][:3], [b[1] for b in blocks][:3]
        elif not code_task and reasons and reasons != ["FUTU"] and rng.random() < 0.08 and len(reasons) < 3:
            pool = ["CHASED COUNTERPARTY, NO RESPONSE", "PLEASE CHECK YOUR SSI",
                    "CPTY ADVISES SETTLEMENT EXPECTED NEXT BUSINESS DAY"]
            if sc["stype"] == "RVP":
                pool.append("AWAITING FUNDS ON YOUR CASH ACCOUNT")
            if sc["stype"] in DEL:
                pool.append("AWAITING SECURITIES ON YOUR ACCOUNT")
            reasons.append("NARR")
            narrs.append(rng.choice(pool))
        settled = None
        if st == "partially_settled":
            pq, pc = _partial_split(rng, sc)
            settled = (pq, sc["qty"] - pq, pc, None if pc is None else sc["cents"] - pc)
        elif st == "settled" and (any(s == "partially_settled" for s in statuses) or rng.random() < 0.6):
            settled = (sc["qty"], 0, sc["cents"], None if sc["cents"] is None else 0)
        prep = t - _dt.timedelta(seconds=rng.randint(5, 240)) if rng.random() < 0.4 else None
        advices.append({"status": st, "reasons": reasons, "narrs": narrs, "received": t, "prep": prep,
                        "seme": _seme(rng, sc["seme_prefix"]), "with_match": rng.random() < 0.5 and not pre_match, "settled": settled,
                        "fmt": rng.choice(["swift", "xml"]), "inst": "live",
                        "full": rng.random() < 0.25})

    # ---- cancelled and re-sent instruction
    old = None
    changed: list[str] = []
    if resend:
        noise.append("cancel_resend")
        old = dict(live)
        old["ref"] = _ref(rng, sc["ref_prefix"])
        while old["ref"] == live["ref"]:
            old["ref"] = _ref(rng, sc["ref_prefix"])
        fld = rng.choice(["qty", "isd", "cpty_bic", "pset", "cents"] if live["cents"] is not None
                         else ["qty", "isd", "cpty_bic", "pset"])
        if fld == "qty":
            old["qty"] = live["qty"] + rng.choice([-1, 1]) * (1000 if sc["bond"] else 100) * rng.randint(1, 9)
            if old["qty"] <= 0:
                old["qty"] = live["qty"] + 100
        elif fld == "isd":
            old["isd"] = bdays_after(live["isd"], 1, sc["market"])
        elif fld == "cpty_bic":
            old["cpty_bic"] = synthetic_bic(rng)
        elif fld == "pset":
            alts = [p for p in MARKETS[sc["market"]]["psets"] if p != live["pset"]]
            old["pset"] = alts[0]
        else:
            old["cents"] = live["cents"] + rng.randint(100, 500000)
        changed = ["ref", fld]
        # The first instruction goes out after the open and is cancelled before the re-send.
        opened = _dt.datetime.combine(sc["trade"], _dt.time(MARKETS[sc["market"]]["open"]))
        t0 = opened + _dt.timedelta(minutes=rng.randint(0, max(0, int((times[0] - opened).total_seconds() // 60) - 100)))
        old_adv = [{"status": "unmatched", "reasons": [{"qty": "DQUA", "isd": "DDAT", "cpty_bic": "CMIS",
                                                        "pset": "DEPT", "cents": "DMON"}[fld]],
                    "narrs": [None], "received": t0, "prep": None, "seme": _seme(rng, sc["seme_prefix"]), "with_match": False,
                    "settled": None, "fmt": rng.choice(["swift", "xml"]), "inst": "old", "full": True},
                   {"status": "cancelled", "reasons": ["CANI"], "narrs": [None],
                    "received": t0 + _dt.timedelta(minutes=rng.randint(20, 90)), "prep": None, "seme": _seme(rng, sc["seme_prefix"]),
                    "with_match": False, "settled": None, "fmt": rng.choice(["swift", "xml"]), "inst": "old",
                    "full": rng.random() < 0.35}]
        if rng.random() < 0.5:
            old_adv = old_adv[1:]
        advices = old_adv + advices

    # ---- documents in chronological order, then noise on the order
    events = []   # (time, kind, payload)
    if old:
        events.append((min(a["received"] for a in advices) - _dt.timedelta(hours=1), "summary_old", None))
        cancel_t = [a["received"] for a in advices if a["inst"] == "old" and a["status"] == "cancelled"][0]
        events.append((cancel_t + _dt.timedelta(minutes=5), "summary_live", None))
    else:
        events.append((min(a["received"] for a in advices) - _dt.timedelta(hours=1), "summary_live", None))
    for i, a in enumerate(advices):
        events.append((a["received"], "advice", i))
    chat_t = None
    if chat:
        live_times = [a["received"] for a in advices if a["inst"] == "live"]
        base_t = max(live_times) if code_task else live_times[rng.randrange(len(live_times))]
        chat_t = base_t + _dt.timedelta(minutes=rng.randint(5, 60))
        events.append((chat_t, "chat", None))
    events.sort(key=lambda e: (e[0], e[1]))
    if out_of_order:
        adv_pos = [i for i, e in enumerate(events) if e[1] == "advice"]
        if len(adv_pos) >= 2:
            sub = [events[i] for i in adv_pos]
            for _ in range(10):
                rng.shuffle(sub)
                if [e[2] for e in sub] != sorted(e[2] for e in sub):
                    break
            for i, e in zip(adv_pos, sub):
                events[i] = e
            noise.append("out_of_order")
    dup_of = None
    if dup:
        live_adv = [i for i, e in enumerate(events) if e[1] == "advice" and advices[e[2]]["inst"] == "live"]
        pick = live_adv[rng.randrange(len(live_adv))]
        ins = rng.randint(pick + 1, len(events))
        events.insert(ins, (events[pick][0], "dup", events[pick][2]))
        dup_of = events[pick][2]
        noise.append("duplicate_advice")
    fwd_idx = None
    if fwd:
        cand = [e[2] for e in events if e[1] == "advice" and advices[e[2]]["fmt"] == "xml" and e[2] != dup_of]
        if cand:
            fwd_idx = cand[rng.randrange(len(cand))]
            noise.append("forwarded")

    # ---- render
    styles = MARKETS[sc["market"]]["styles"]
    base_style = rng.choice(styles)
    summary_style = rng.choice(styles)
    docs: list[Doc] = []
    doc_of_adv: dict[int, int] = {}
    dup_doc = dup_orig = None
    summary_k = {"live": None, "old": None}
    chat_k = None
    chat_conflict = None
    for t, kind, idx in events:
        hs = rng.choice(styles) if style_hdr_mixed else base_style
        if kind.startswith("summary"):
            which = "live" if kind == "summary_live" else "old"
            inst = live if which == "live" else old
            state = "CANCELLED" if which == "old" else rng.choice(["LIVE", "SENT", "LIVE - AWAITING SETTLEMENT"])
            body = render_summary(rng, sc, inst, layout, summary_style, state,
                                  old["ref"] if which == "live" and old else None)
            docs.append(Doc("Settlement instruction summary", fdate(t.date(), hs), "Settlement system export", body))
            summary_k[which] = len(docs)
        elif kind in ("advice", "dup"):
            a = advices[idx]
            inst = live if a["inst"] == "live" else old
            if kind == "dup":
                d0 = docs[doc_of_adv[idx] - 1]
                rx = a["received"]
                later = min(rx + _dt.timedelta(minutes=rng.randint(4, 90), seconds=rng.randint(0, 59)),
                            rx.replace(hour=23, minute=59, second=59))
                if a["fmt"] == "swift":
                    first, rest = d0.body.split("\n", 1)
                    body = (first.replace(rx.strftime("%Y-%m-%d %H:%M:%S"), later.strftime("%Y-%m-%d %H:%M:%S"))
                            + "\n" + rest + "{5:{PDE:}}")
                else:
                    body = f"Feed re-delivery received {later.strftime('%Y-%m-%d %H:%M:%S')} UTC\n" + d0.body
                docs.append(Doc(d0.doc_type, d0.date, d0.source + " (re-delivered)", body, ["duplicate"]))
                dup_doc, dup_orig = len(docs), doc_of_adv[idx]
                continue
            body = render_swift(rng, sc, a, inst) if a["fmt"] == "swift" else render_xml(rng, sc, a, inst)
            dtype = "MT548-style status advice" if a["fmt"] == "swift" else "sese.024-style status advice"
            src = f"{sc['custodian']} via SWIFT" if a["fmt"] == "swift" else f"{sc['custodian']} ISO 20022 feed"
            if idx == fwd_idx:
                body = forwarded(rng, body, f"settlements@{sc['custodian'].split()[0].lower()}.example",
                                 fdate(t.date(), hs))
                # Client service forwards its own settlements team's advice, not a
                # customer's email (review round 17, a-extract-r3train-1308).
                if body.startswith("Please see the customer's email below."):
                    body = rng.choice(CUSTODIAN_LEADS) + body[len("Please see the customer's email below."):]
                body = (f"From: client.service@{sc['custodian'].split()[0].lower()}.example\n"
                        f"Subject: Status advice for your ref {inst['ref']}\n\n" + body)
                dtype, src = "Custodian email", f"{sc['custodian']} client service"
            docs.append(Doc(dtype, fdate(t.date(), hs), src, body))
            doc_of_adv[idx] = len(docs)
        else:
            lines, chat_conflict = _chat_lines(rng, sc, live, advices, codes, conflict, chat_t)
            docs.append(Doc("Desk chat", fdate(t.date(), hs), "Settlements desk chat",
                            render_chat(rng, sc, live, t, lines)))
            chat_k = len(docs)
    if chat_conflict:
        noise.append("correction")
    text = assemble(docs)

    meta = {"workflow": WORKFLOW, "layout": layout, "noise_ops": sorted(set(noise)), "gold_class": gold_class,
            "trade_date": sc["trade"].isoformat(),
            "market": sc["market"], "stype": sc["stype"], "partial": any(a["status"] == "partially_settled" and a["inst"] == "live"
                                                    for a in advices),
            "n_live_advices": len([a for a in advices if a["inst"] == "live"]), "desk_chat": chat}
    if code_task:
        meta["primary_code"] = codes[0]
        return {"text": text, "target": {"code": codes}, "renderer": "packet", "meta": meta}

    # ---- extract gold
    k = summary_k["live"]
    def inst_sv(val):
        return sv(val, k)
    tgt = {
        "instruction_reference": inst_sv(live["ref"]),
        "safekeeping_account": inst_sv(live["account"] if live["show_account"] else UNKNOWN),
        "isin": inst_sv(live["isin"]),
        "settlement_type": inst_sv(live["stype"]),
        "quantity": inst_sv(str(live["qty"])),
        "settlement_amount": inst_sv(money(live["cents"]) if live["cents"] is not None else UNKNOWN),
        "currency": inst_sv(sc["ccy"] if live["cents"] is not None else UNKNOWN),
        "trade_date": inst_sv(live["trade"].isoformat() if live["show_trade"] else UNKNOWN),
        "intended_settlement_date": inst_sv(live["isd"].isoformat()),
        "counterparty_bic": inst_sv(live["cpty_bic"]),
        "place_of_settlement": inst_sv(live["pset"]),
    }
    timeline = []
    for i, a in enumerate(advices):
        if a["inst"] != "live":
            continue
        timeline.append({"status": a["status"], "reason_codes": list(a["reasons"]), "timestamp": ts_iso(a["received"]),
                         "source_document": doc_of_adv[i]})
    timeline.sort(key=lambda e: e["timestamp"])
    tgt["status_timeline"] = timeline
    tgt["latest_status"] = sv(timeline[-1]["status"], timeline[-1]["source_document"])
    stated = [(e, a) for e in timeline for i, a in enumerate(advices)
              if a["inst"] == "live" and doc_of_adv[i] == e["source_document"] and a["settled"]]
    if stated:
        e, a = stated[-1]
        sq, rq, sa, ra = a["settled"]
        kd = e["source_document"]
        tgt["settled_quantity"] = sv(str(sq), kd)
        tgt["remaining_quantity"] = sv(str(rq), kd)
        tgt["settled_amount"] = sv(money(sa) if sa is not None else UNKNOWN, kd)
        tgt["remaining_amount"] = sv(money(ra) if ra is not None else UNKNOWN, kd)
    else:
        for f in ("settled_quantity", "remaining_quantity", "settled_amount", "remaining_amount"):
            tgt[f] = sv(UNKNOWN, None)

    # ---- consistency: every instruction field where another document states a different value
    cons = []
    field_of = {"ref": "instruction_reference", "qty": "quantity", "isd": "intended_settlement_date",
                "cpty_bic": "counterparty_bic", "pset": "place_of_settlement", "cents": "settlement_amount"}
    if old:
        old_docs = [summary_k["old"]] + [doc_of_adv[i] for i, a in enumerate(advices) if a["inst"] == "old"]
        for f in changed:
            stating = [d for d in old_docs if _states(docs[d - 1].body, f, old)]
            cons.append({"field": field_of[f], "documents": sorted(set(stating + [k])), "authoritative_document": k,
                         "rule": "A cancelled instruction is replaced by its re-sent instruction."})
    if chat_conflict:
        f = chat_conflict
        cons.append({"field": field_of[f], "documents": sorted({k, chat_k}), "authoritative_document": k,
                     "rule": "The instruction summary wins over desk chat."})
    order = list(tgt)
    cons.sort(key=lambda c: order.index(c["field"]))
    tgt["consistency"] = cons
    meta["changed_by_resend"] = [field_of[f] for f in changed]
    meta["duplicate_document"] = dup_doc
    meta["duplicate_of_document"] = dup_orig
    meta["n_documents"] = len(docs)
    return {"text": text, "target": tgt, "renderer": "packet", "meta": meta}


def _states(body: str, f: str, inst: dict) -> bool:
    """Whether a document body states instruction field f with inst's value."""
    if f == "ref":
        return inst["ref"] in body
    if f == "qty":
        return _in([str(inst["qty"]) + "<", f"/{inst['qty']},", f"{inst['qty']:,} ", f"| {inst['qty']} ",
                    f": {inst['qty']} ", f". {inst['qty']} "], body)
    if f == "isd":
        d = inst["isd"]
        styles = ("us", "uk", "long", "short", "iso", "dot")
        return _in([d.strftime("%Y%m%d"), f"<SttlmDt>{d.isoformat()}"]
                   + [f"{pre}{fdate(d, s)}" for s in styles for pre in ("| ", ": ", ". ")], body)
    if f == "cents":
        return _in(_amt_forms(money(inst["cents"])), body)
    return inst[f] in body


STATUS_CHAT = {"acknowledged": "acknowledged, no match yet", "matched": "matched, should go on ISD",
               "unmatched": "unmatched at the CSD", "pending": "pending at the CSD", "failed": "failing, missed ISD",
               "partially_settled": "partially settled, the rest is still pending", "settled": "settled",
               "cancelled": "cancelled", "rejected": "rejected"}
REASON_CHAT = {"CMIS": "{broker} hasn't instructed yet", "DQUA": "quantity doesn't agree with {broker}",
               "DMON": "consideration is out of tolerance with {broker}", "DDAT": "{broker} has a different ISD",
               "DSEC": "{broker} booked a different ISIN", "DDEA": "price differs from the broker confirm",
               "DCUR": "{broker} instructed in another currency", "DEPT": "{broker} instructed at the other CSD",
               "SAFE": "safekeeping account mismatch at the depository", "LACK": "we're short the position to deliver",
               "MONY": "our cash account can't cover the purchase yet", "CLAC": "{broker} is short of stock to deliver",
               "CMON": "{broker}'s side isn't funded yet", "BLOC": "the position is blocked at the custodian",
               "LATE": "our instruction missed the CSD deadline", "FUTU": "the market is closed on ISD, it goes the next business day",
               "CYCL": "it's waiting for the next settlement cycle", "PART": "only part could settle"}
# Reasons the desk can call "fixed" once a later advice no longer reports them. A
# late instruction is only ever re-sent, and waiting for a date or a cycle is
# not an issue (review round 13).
UNFIXABLE = {"LATE", "FUTU", "CYCL", "PART"}
NEXT_STEP = {"TDM": "asked {broker} to check their booking and re-instruct",
             "SSI": "sent an SSI request to {broker}'s ops team", "SEC": "position team is looking at the stock",
             "CSH": "treasury is sorting out the cash", "CPM": "chased {broker} again",
             "CAH": "corporate actions team is confirming the event", "OPS": "repair team is on it",
             "STA": "static data team is setting it up"}


def _next_step_for(rng, sc, a) -> str:
    r = a["reasons"]
    if a["status"] == "settled":
        return rng.choice(["closing the break", "removing it from the fails report"])
    if a["status"] == "cancelled":
        return "taking it off the exceptions list"
    if "CMIS" in r or "CLAC" in r or "CMON" in r:
        return rng.choice([f"chased {sc['broker']}, they expect to fix it today", f"{sc['broker']} ops promised an ETA by noon"])
    if any(c in r for c in ("DQUA", "DMON", "DDAT", "DSEC", "DDEA", "DCUR", "DEPT", "SAFE")):
        return f"asked {sc['broker']} to compare against our instruction"
    if "LACK" in r or "PART" in r:
        return rng.choice(["stock loan desk is recalling to cover the shortfall", "incoming receipt due this afternoon"])
    if "MONY" in r:
        return "treasury is moving cash to the settlement account"
    if a["status"] in ("acknowledged", "matched"):
        return rng.choice(["nothing to do until ISD", "will check again after the night cycle"])
    return rng.choice(["will raise it on the 3pm fails call", "chased the custodian for an update"])


CHAT_OPENERS = ["anyone looking at {ref}? {broker} chasing",
                "{ref} still on the exceptions list, {desc}",
                "custodian pinged us about {ref}",
                "{ref} ({desc}) came up on the fails report this morning, who has it?",
                "quick one on {ref} - {broker} just called the desk",
                "can someone pick up {ref}? it's been open since yesterday",
                "who owns {ref}? came in on the overnight file",
                "{ref} for {broker}, anyone have context?",
                "picking up {ref} ({desc}), shout if someone already has it",
                "{ref} is sitting in my queue, {desc}. any history on it?",
                "{broker} emailed about {ref}, do we know where it is?",
                "got a query from the client team on {ref}",
                "{ref} - {desc}. flagged on the exceptions run"]
CHAT_LATEST = ["latest from the custodian: {first}", "custodian advice says {first}",
               "MT548 in overnight: {first}", "status just updated, {first}",
               "last advice we have: {first}", "{first}, per the latest advice"]
RULED_OUT = ["checked whether {w}: no", "ruled out that {w}", "fyi it isn't that {w}, I checked",
             "and no, it's not that {w}, already looked", "it isn't that {w}, checked that first"]
CHAT_SECOND = ["and on top of that {second}", "also {second}, both still open",
               "plus {second}, so two things to clear", "and {second} as well",
               "second reason on the same advice: {second}"]
CHAT_CLOSERS = ["ok thanks", "noted, will update the break log", "cc'ing the client team",
                "thanks, I'll put a note on the break", "ok, leave it with me",
                "thanks - will flag it on the fails call if it doesn't clear",
                "understood, I'll let the client team know", "ta, updating the exceptions sheet"]
CHAT_MIDDLE = [("has the client been told?", "not yet, waiting until we know more"),
               ("who's the contact on their side?", "their settlements group mailbox, same as usual"),
               ("is it on the fails report yet?", "yes, it's on today's"),
               ("do we need to escalate?", "not yet, give it until the afternoon cycle"),
               ("has anyone called the custodian?", "I spoke to them earlier, they're looking"),
               ("is the trader aware?", "yes, I let FO know")]


def _chat_lines(rng, sc, live, advices, codes, conflict, chat_t):
    """Desk chat about the trade. Returns (lines, field it mis-states or None).
    Openings, the way the status is reported and the sign-off vary (review round 14:
    desk chat lines repeated across items)."""
    ref = live["ref"]
    # A trade reaches the fails report only after its settlement date; one with no
    # problem yet is no break (review round 15, a-code-r3val-0110, a-extract-r3train-1100).
    failed = chat_t.date() > live["isd"]
    seen = [a for a in advices if a["inst"] == "live" and a["received"] <= chat_t]
    latest = max(seen, key=lambda x: x["received"]) if seen else None
    quiet = not codes and (latest is None or latest["status"] in ("acknowledged", "matched", "settled"))

    first_seen = min((a["received"] for a in advices if a["inst"] == "live"), default=chat_t)

    def fits(s: str) -> bool:
        if "fails" in s and not failed:
            return False
        # "Open since yesterday" needs an advice from an earlier day (review round 17).
        if "since yesterday" in s and chat_t.date() <= first_seen.date():
            return False
        return not (quiet and any(w in s for w in ("break", "exceptions", "queue", "escalate")))

    lines = [rng.choice([o for o in CHAT_OPENERS if fits(o)]).format(ref=ref, broker=sc["broker"], desc=sc["desc"])]
    bad = None
    if conflict:
        # Nobody quotes another ISD once the trade has settled (review round 17).
        settled_by_chat = any(a["inst"] == "live" and a["status"] == "settled" and a["received"] <= chat_t
                              for a in advices)
        choices = (["qty"] + ([] if settled_by_chat or chat_t.date() > live["isd"] else ["isd"])
                   + (["cents"] if live["cents"] is not None else []))
        bad = rng.choice(choices)
        if bad == "qty":
            wrong = live["qty"] + (1000 if sc["bond"] else 100) * rng.randint(1, 20)
            lines.append(f"isn't it {wrong:,} {'nominal' if sc['bond'] else 'shares'}? that's what I have on my blotter")
        elif bad == "isd":
            wrong = bdays_after(live["isd"], 1, sc["market"])
            lines.append(rng.choice(["I thought ISD was {d}, trader told me that this morning",
                                     "FO has {d} as ISD on their sheet, which is right?",
                                     "trader's ticket says settle {d}", "wasn't this one for {d}?"]
                                    ).format(d=fmt_date(wrong, 'short')))
        else:
            wrong = live["cents"] + rng.randint(1000, 900000)
            lines.append(f"consideration should be {money_disp(wrong)} {sc['ccy']} per the trader")
        lines.append(rng.choice(["checked the system, the instruction is right, ignore my blotter",
                                 "no - go with what's in the settlement system", "hmm, will check with FO",
                                 "the booking in the system is the one that counts", "FO sheet is stale, system has it right",
                                 "I'd trust the instruction, the blotter wasn't updated", "let me ask the trader to confirm",
                                 "the confirm matches the system, not the blotter"]))
    if codes:
        names = [CHAT_WORDS[c] for c in codes]
        lines.append(rng.choice(CHAT_LATEST).format(first=names[0]))
        lines.append(NEXT_STEP[codes[0][4:7]].format(broker=sc["broker"]))
        if len(names) > 1:
            lines.append(rng.choice(CHAT_SECOND).format(second=names[1]))
        if rng.random() < 0.5:
            # Only an issue an earlier advice reported, and the latest no longer
            # does, can be "fixed now" (review round 13).
            still = {SIGNALS[c][1] for c in codes}
            earlier = sorted({r for a in advices if a["received"] <= chat_t for r in a["reasons"]
                              if r in REASON_CHAT and r not in UNFIXABLE and r not in still})
            if earlier and rng.random() < 0.5:
                words = REASON_CHAT[rng.choice(earlier)].format(broker=sc["broker"])
                lines.append(f"the earlier issue ({words}) is fixed now")
            else:
                others = [c for c in sorted(CHAT_WORDS) if c not in codes and code_fits(c, sc)]
                # Said to a colleague, not to the reader (review round 16, a-code-r3train-2217).
                lines.append(rng.choice(RULED_OUT).format(w=CHAT_WORDS[rng.choice(others)]))
    else:
        seen = [a for a in advices if a["inst"] == "live" and a["received"] <= chat_t]
        a = max(seen, key=lambda x: x["received"]) if seen else None
        if a is not None:
            words = [REASON_CHAT[r].format(broker=sc["broker"]) for r in a["reasons"] if r in REASON_CHAT]
            lines.append(f"custodian shows it {STATUS_CHAT[a['status']]}" + (f": {' and '.join(words)}" if words else ""))
            lines.append(_next_step_for(rng, sc, a))
    if rng.random() < 0.4:
        lines[1:1] = list(rng.choice([p for p in CHAT_MIDDLE if fits(p[0])]))
    lines.append(rng.choice([c for c in CHAT_CLOSERS if fits(c)]))
    return lines, bad


def gen_extract(rng: random.Random) -> dict:
    return _build(rng, code_task=False)


def gen_code(rng: random.Random) -> dict:
    return _build(rng, code_task=True)


GENERATORS = {("a-extract", "settlement"): gen_extract, ("a-code", "settlement_break"): gen_code}


# ------------------------------------------------------------------ checks

def _qty_forms(v: str) -> list[str]:
    n = int(v)
    return [f"{n:,}", f"/{n},", f">{n}<"]


def _amt_forms(v: str) -> list[str]:
    whole, dec = v.split(".")
    n = int(whole)
    return [f"{n:,}.{dec}", f"{n},{dec}", f">{v}<"]


def _ts_forms(ts: str) -> list[str]:
    t = _dt.datetime.fromisoformat(ts)
    return [ts, t.strftime("%Y-%m-%d %H:%M:%S")]


def _in(forms: list[str], body: str) -> bool:
    return any(f in body for f in forms)


def check(pack: str, subtask: str, item: dict) -> list[str]:
    text, tgt, meta = item["text"], item["target"], item["meta"]
    docs = split_documents(text)
    n = len(docs)
    p: list[str] = []
    if not 3 <= n <= 12:
        p.append(f"{n} documents")
    if not 2 <= meta["n_live_advices"] <= 6:
        p.append(f"{meta['n_live_advices']} live advices")
    if re.search(r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b", text):
        p.append("card-like number in packet")
    st = meta.get("stype")
    if st:
        for r in re.findall(r"//([A-Z]{4})\n|<Cd><Cd>([A-Z]{4})</Cd>", text):
            code = r[0] or r[1]
            if code in REASON_FITS and not reason_fits(code, st):
                p.append(f"reason {code} does not fit a {st} instruction")
        if st not in AP and re.search(r"FUNDS|CASH (?:LEG|ACCOUNT)|FUNDING", text):
            p.append("cash wording on a free-of-payment instruction")
    for m in re.finditer(r"the earlier issue \((.+?)\) is fixed now", text):
        said = [r for r, w in REASON_CHAT.items()
                if re.fullmatch(re.escape(w).replace(re.escape("{broker}"), ".+"), m.group(1))]
        if not said or set(said) & UNFIXABLE or not any(f"//{r}\n" in text or f"<Cd>{r}</Cd>" in text for r in said):
            p.append(f"chat calls '{m.group(1)}' fixed but no advice reported it")
    refs = {r for r in re.findall(r"\b(SI|STL|INS|BO)\d{8}\b", text)}
    semes = set(re.findall(r"SEME//([A-Z]+)\d{10}\b|<AcctSvcrTxId>([A-Z]+)\d{10}<", text))
    if len(refs) > 1 or len({a or b for a, b in semes}) > 1:
        p.append("one source uses two reference formats")
    if meta.get("duplicate_document"):
        if docs[meta["duplicate_document"] - 1].split("\n", 1)[1] == docs[meta["duplicate_of_document"] - 1].split("\n", 1)[1]:
            p.append("re-delivered advice identical to the original, receipt time not later")
    if subtask == "settlement_break":
        tax = taxonomy()
        codes = tgt["code"]
        if not 1 <= len(codes) <= 3 or len(set(codes)) != len(codes) or any(c not in tax for c in codes):
            p.append(f"bad codes {codes}")
        return p

    body = lambda k: docs[k - 1] if k and 1 <= k <= n else ""
    for f in ("instruction_reference", "safekeeping_account", "isin", "counterparty_bic", "place_of_settlement",
              "currency"):
        v = tgt[f]
        if v["value"] != UNKNOWN and v["value"] not in body(v["source_document"]):
            p.append(f"{f} {v['value']} not in document {v['source_document']}")
    for f in ("trade_date", "intended_settlement_date"):
        v = tgt[f]
        if v["value"] != UNKNOWN:
            d = _dt.date.fromisoformat(v["value"])
            forms = date_variants(v["value"]) + [fdate(d, "dot")]
            if not _in(forms, body(v["source_document"])):
                p.append(f"{f} not in document {v['source_document']}")
            if not bday(d, meta["market"]):
                p.append(f"{f} {v['value']} not a business day in {meta['market']}")
    q = tgt["quantity"]
    if not _in([q["value"]] + _qty_forms(q["value"]), body(q["source_document"])):
        p.append("quantity not in its document")
    a = tgt["settlement_amount"]
    if a["value"] != UNKNOWN and not _in(_amt_forms(a["value"]), body(a["source_document"])):
        p.append("settlement_amount not in its document")
    if (a["value"] == UNKNOWN) != (tgt["settlement_type"]["value"] in ("DFP", "RFP")):
        p.append("amount presence does not match settlement type")
    tl = tgt["status_timeline"]
    if [e["timestamp"] for e in tl] != sorted(e["timestamp"] for e in tl):
        p.append("timeline not sorted")
    if len({e["source_document"] for e in tl}) != len(tl):
        p.append("timeline repeats a document")
    for e in tl:
        b = body(e["source_document"])
        if not _in(_ts_forms(e["timestamp"]), b):
            p.append(f"timestamp {e['timestamp']} not in document {e['source_document']}")
        for c in e["reason_codes"]:
            if f"//{c}" not in b and f"<Cd>{c}</Cd>" not in b:
                p.append(f"reason {c} not in document {e['source_document']}")
        if e["status"] == "partially_settled" and "PART" not in e["reason_codes"]:
            p.append("partial entry without PART")
    if tgt["latest_status"]["value"] != tl[-1]["status"] or tgt["latest_status"]["source_document"] != tl[-1]["source_document"]:
        p.append("latest_status is not the last timeline entry")
    sq, rq = tgt["settled_quantity"]["value"], tgt["remaining_quantity"]["value"]
    if sq != UNKNOWN:
        if int(sq) + int(rq) != int(q["value"]):
            p.append("settled + remaining quantity != quantity")
        k = tgt["settled_quantity"]["source_document"]
        if not _in([f"/{sq},", f">{sq}<"], body(k)):
            p.append("settled quantity not in its document")
    sa, ra = tgt["settled_amount"]["value"], tgt["remaining_amount"]["value"]
    if sa != UNKNOWN:
        tot = round(float(sa) + float(ra), 2)
        if a["value"] == UNKNOWN or abs(tot - float(a["value"])) > 0.001:
            p.append("settled + remaining amount != settlement amount")
        if not _in(_amt_forms(sa), body(tgt["settled_amount"]["source_document"])):
            p.append("settled amount not in its document")
    for c in tgt["consistency"]:
        if c["authoritative_document"] not in c["documents"] or c["documents"] != sorted(set(c["documents"])):
            p.append(f"consistency entry malformed {c}")
        if any(not 1 <= d <= n for d in c["documents"]):
            p.append("consistency document out of range")
    if meta.get("duplicate_document") and any(e["source_document"] == meta["duplicate_document"] for e in tl):
        p.append("duplicate advice used in the timeline")
    return p
