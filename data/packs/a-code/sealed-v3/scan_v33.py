"""Coherence scan for a-code sealed-v3.3. Reads src.jsonl only and checks the rendered text.

Run from the repo root:  .venv\\Scripts\\python.exe data\\packs\\a-code\\sealed-v3\\scan_v33.py [src.jsonl]
Classes: dispute balance identity, bond dirty cash and amount consistency, partial-settlement cash,
monotonic chat times, date ordering, fragment keyword conflicts.
v3.3 adds: fraud channel evidence (each DSP-FR-01 packet states card-not-present use, each DSP-FR-03
packet states card-present use) and merchant type (no delivery or courier wording for non-goods merchants). Prints counts and exits 1 on any failure.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dispute_part import DINE, GOODS, ATMS, ONLINE, STORES, SHOPS  # noqa: E402

DOC = re.compile(r"^=== Document (\d+) of \d+: ([^,\n]+), (.+), ([^,\n]+) ===$", re.M)
MONTHS = "January February March April May June July August September October November December".split()


def num(s):
    s = s.strip().replace("$", "").replace("\u00a3", "").replace("\u20ac", "").replace("EUR", "").strip()
    if re.fullmatch(r"-?[\d.]+,\d{2}", s):
        s = s.replace(".", "").replace(",", ".")
    return float(s.replace(",", ""))


def pdate(s, loc):
    s = s.strip()
    fmts = ["%Y-%m-%d", "%d.%m.%Y", "%d %B %Y", "%B %d, %Y", "%d %b %Y", "%Y%m%d"]
    fmts.insert(0, "%m/%d/%Y" if loc == "US" else "%d/%m/%Y")
    for f in fmts:
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    raise ValueError(s)


def docs(text):
    ms = list(DOC.finditer(text))
    out = []
    for k, m in enumerate(ms):
        end = ms[k + 1].start() if k + 1 < len(ms) else len(text)
        out.append({"type": m.group(2), "date": m.group(3), "source": m.group(4), "body": text[m.end():end]})
    return out


def times_increasing(body):
    ts = re.findall(r"^\[(\d{2}):(\d{2})\]", body, re.M)
    mins = [int(h) * 60 + int(m) for h, m in ts]
    return len(mins) > 1 and all(b > a for a, b in zip(mins, mins[1:])), len(mins)


CONTACT_TYPES = ("Web chat transcript", "Call note", "Voicemail transcript", "In-app dispute form screenshot", "Customer email",
                 "Customer letter", "Faxed letter")
REMOTE = re.compile(r"never used them|online charge|card details", re.I)
IN_PERSON = re.compile(r"in person|in-store|chip|at the till|terminal", re.I)


def scan_dispute(it, fail, cnt):
    loc = it["meta"]["locale"]
    ds = docs(it["input"])
    text = it["input"]
    # balance identity
    for d in ds:
        m = re.search(r"Previous balance ([\d,.]+) \| Payments ([\d,.]+) CR \| Purchases ([\d,.]+) \| Fees ([\d,.]+) \| "
                      r"Interest ([\d,.]+) \| New balance ([\d,.]+)", d["body"])
        if "Previous balance" not in d["body"]:
            continue
        cnt["balance_summaries"] += 1
        if not m:
            fail("balance", it["id"], "summary line incomplete")
            continue
        prev, paid, purch, fees, intr, newb = (num(x) for x in m.groups())
        if abs(prev - paid + purch + fees + intr - newb) > 0.005:
            fail("balance", it["id"], "summary identity")
        cm = re.search(r"Closing balance (.+)$", d["body"].strip())
        if not cm or abs(num(cm.group(1)) - newb) > 0.005:
            fail("balance", it["id"], "closing balance differs from new balance")
        av = re.search(r"Credit limit ([\d,]+) \| Available ([\d,.]+)", d["body"])
        if av and abs(max(0.0, num(av.group(1)) - newb) - num(av.group(2))) > 0.005:
            fail("balance", it["id"], "available credit")
        tot, introw, payrow = 0.0, 0.0, 0.0
        for line in d["body"].splitlines():
            cells = [c.strip() for c in line.split("|")]
            if len(cells) == 5 and re.fullmatch(r"[\d,]+\.\d{2}( CR)?", cells[-1]):
                if cells[-1].endswith("CR"):
                    payrow += num(cells[-1][:-3])
                elif "INTEREST CHARGED" in cells[3]:
                    introw += num(cells[-1])
                else:
                    tot += num(cells[-1])
        if abs(tot - purch) > 0.005 or abs(introw - intr) > 0.005 or abs(payrow - paid) > 0.005:
            fail("balance", it["id"], "table rows do not sum to the summary")
    # chat times
    for d in ds:
        if d["type"] == "Web chat transcript":
            cnt["dispute_chats"] += 1
            ok, n = times_increasing(d["body"])
            if not ok:
                fail("chat_times", it["id"], "dispute chat")
    # date ordering
    stmt = next((d for d in ds if d["type"].startswith("Statement extract") or d["type"].startswith("Statement download")
                 or d["type"].startswith("Banking app")), None)
    send = pdate(stmt["date"], loc)
    contacts = [d for d in ds if d["type"].split(" (")[0] in CONTACT_TYPES]
    cdates = [pdate(d["date"], loc) for d in contacts]
    cnt["dispute_date_checks"] += 1
    if any(c <= send for c in cdates):
        fail("dates", it["id"], "contact on or before statement end")
    if cdates != sorted(cdates):
        fail("dates", it["id"], "contacts out of order")
    first = min(cdates) if cdates else None
    for m in re.finditer(r"following up on my earlier contact of ([^.\n]+?)\.", text):
        if pdate(m.group(1), loc) != first:
            fail("dates", it["id"], "follow-up names the wrong first contact date")
    for d in contacts:
        for m in re.finditer(r"^> On (.+?), Card Services", d["body"], re.M):
            q = pdate(m.group(1), loc)
            if not (first <= q <= pdate(d["date"], loc)):
                fail("dates", it["id"], "quoted acknowledgement date")
    for d in ds:
        if d["type"] in ("Merchant response", "Case management export") and pdate(d["date"], loc) < first:
            fail("dates", it["id"], d["type"] + " before first contact")
        if d["type"].startswith("Pending transactions view"):
            pv = pdate(d["date"], loc)
            for m in re.finditer(r"PEND-\w+ \| ([^|]+) \|", d["body"]):
                if pdate(m.group(1), loc) > pv:
                    fail("dates", it["id"], "pending row after view date")
    # promised dates in customer words must be before the first contact
    for m in re.finditer(r"(?:promised by|refund of .{1,20} on|Dropped off|Estimated delivery: by) ([0-9A-Za-z/.,\- ]+?\d{4})", text):
        try:
            if pdate(m.group(1), loc) >= first:
                fail("dates", it["id"], "promised or refund date not before first contact")
        except ValueError:
            pass
    # fragment keyword conflicts
    merchants = {r.title() for r in DINE + GOODS + ATMS + ONLINE + STORES} | set(DINE + GOODS + ATMS + ONLINE + STORES)
    sents = re.split(r"(?<=[.!?])\s+", text)
    for m in merchants:
        ms = [s for s in sents if m in s and not s.startswith("Ignore") and "Statement" not in s]
        if any(REMOTE.search(s) for s in ms) and any(IN_PERSON.search(s) for s in ms):
            fail("fragments", it["id"], "remote and in-person claim for one merchant")
    for d in ds:
        b = d["body"]
        if "ITEMISED RECEIPT" in b and not any(x in b for x in DINE):
            fail("fragments", it["id"], "itemised restaurant receipt for a non-dining merchant")
        if d["type"] == "Card receipt" and not any(x in b for x in ("SILVERLEAF HOTEL", "HARBOURLINE FERRIES")):
            fail("fragments", it["id"], "terminal currency receipt for a remote merchant")
        if d["type"] == "ATM slip":
            for a in re.findall(r"WITHDRAWAL(?: REQUESTED)? (.+)", b):
                if num(a) % 10:
                    fail("fragments", it["id"], "ATM amount not a multiple of 10")
    for m in re.finditer(r"(ATM[^\n]*?|cash machine[^\n]*?)(?:took|debited|withdraw) ([$\u00a3\u20ac]?[\d.,]+(?: \u20ac)?)", text):
        try:
            if num(m.group(2)) % 10:
                fail("fragments", it["id"], "ATM amount not a multiple of 10")
        except ValueError:
            pass
    fraud = any(c.startswith("DSP-FR") for c in it["target"]["code"])
    if fraud and "no block requested" in text:
        fail("fragments", it["id"], "fraud claim with no card block")
    if re.search(r"(Tallpine|TALLPINE|Glowfit|GLOWFIT|Stackread|STACKREAD|Pixelpro|PIXELPRO)[^.]{0,80}(parcel|arrived|delivered)", text):
        fail("fragments", it["id"], "parcel story for a digital merchant")
    cnt["dispute_fragment_checks"] += 1


# v3.3 classes. Merchant types are fixed here, independent of the author script.
SHIPPED_M = set(GOODS) | {"VELOUR BEAUTY BOX", "TRUEFORM SUPPLEMENTS"}
NON_GOODS_M = (set(ONLINE) | set(SHOPS)) - SHIPPED_M - set(STORES)
DENIAL = re.compile(r"recognise|not me|did not make|never placed|never used them", re.I)
CNP = re.compile(r"\bonline\b|internet|website|by phone|over the phone|in-app|e-commerce|card-not-present|\bCNP\b", re.I)
CARD_PRESENT = re.compile(r"in person|in-store|at the till|card-present|chip|swiped|skimm|counterfeit|copied the card", re.I)
SHIP_WORDS = re.compile(r"deliver|courier|parcel|tracked|shipping|dispatch|consignment", re.I)


def contact_sentences(ds):
    out = []
    for d in ds:
        if d["type"].split(" (")[0] in CONTACT_TYPES:
            ss = re.split(r"(?<=[.!?])\s+|\n", d["body"])
            out.extend(s for s in ss if s.strip())
    return out


def names(m):
    return (m, m.title())


def scan_v33(it, fail, cnt):
    ds = docs(it["input"])
    codes = set(it["target"]["code"])
    sents = contact_sentences(ds)
    if "DSP-FR-01" in codes:
        cnt["fr01_packets"] += 1
        hits = []
        for k, s in enumerate(sents):
            for m in ONLINE:
                if any(n in s for n in names(m)) and DENIAL.search(s) and not s.startswith("Ignore"):
                    hits.append(s + " " + (sents[k + 1] if k + 1 < len(sents) else ""))
        if not hits:
            fail("fraud_channel", it["id"], "DSP-FR-01 label but no fraud denial for a merchant")
        for h in hits:
            if not CNP.search(h):
                fail("fraud_channel", it["id"], "DSP-FR-01 denial without a card-not-present channel")
            if CARD_PRESENT.search(h):
                fail("fraud_channel", it["id"], "DSP-FR-01 denial with card-present wording")
    if "DSP-FR-03" in codes:
        cnt["fr03_packets"] += 1
        hits = [s for s in sents for m in STORES if any(n in s for n in names(m)) and not s.startswith("Ignore")]
        if not hits:
            fail("fraud_channel", it["id"], "DSP-FR-03 label but no merchant sentence")
        for h in hits:
            if not CARD_PRESENT.search(h):
                fail("fraud_channel", it["id"], "DSP-FR-03 claim without card-present wording")
            if CNP.search(h):
                fail("fraud_channel", it["id"], "DSP-FR-03 claim with card-not-present wording")
    for s in sents:
        if any(n in s for m in NON_GOODS_M for n in names(m)) and SHIP_WORDS.search(s) \
                and not any(n in s for m in SHIPPED_M for n in names(m)):
            fail("merchant_type", it["id"], "delivery wording in a contact about a non-goods merchant")
    for d in ds:
        if d["type"].startswith(("Statement", "Banking app", "Pending")) or d["type"].split(" (")[0] in CONTACT_TYPES:
            continue
        named = {m for m in set(ONLINE) | set(SHOPS) if any(n in d["body"] for n in names(m))}
        if len(named) == 1:
            cnt["merchant_docs"] += 1
            if named <= NON_GOODS_M and SHIP_WORDS.search(d["body"]):
                fail("merchant_type", it["id"], d["type"] + " shows delivery wording for a non-goods merchant")


def scan_settlement(it, fail, cnt):
    loc = it["meta"]["locale"]
    text = it["input"]
    ds = docs(text)
    summ = ds[0]["body"]

    def field(name):
        m = re.search(rf"^{re.escape(name)}\s*\|?\s+(.+)$", summ, re.M)
        return m.group(1).strip() if m else None
    ccy = field("Settlement amount").split()[0]
    S = num(field("Settlement amount").split()[1])
    price = float(field("Price").split()[0])
    bond = field("Nominal") is not None
    qty = int((field("Nominal") or field("Quantity")).replace(",", ""))
    if bond:
        cnt["bond_packets"] += 1
        acc = num(field("Accrued interest").split()[1])
        cc = field("Clean consideration")
        clean = num(cc.split()[1]) if cc else round(qty * price / 100, 2)
        if not cc:
            fail("cash", it["id"], "bond summary has no clean consideration")
        if abs(round(qty * price / 100, 2) - clean) > 0.005 or abs(round(clean + acc, 2) - S) > 0.005:
            fail("cash", it["id"], "bond dirty cash identity")
        cp = re.search(r"(\d+(?:\.\d+)?)% ", field("Security"))
        days = int(re.search(r"\((\d+) days", field("Accrued interest")).group(1))
        if abs(round(qty * float(cp.group(1)) / 100 * days / 365, 2) - acc) > 0.005:
            fail("cash", it["id"], "accrued interest does not follow coupon and days")
    else:
        cnt["equity_packets"] += 1
        if abs(round(qty * price, 2) - S) > 0.005:
            fail("cash", it["id"], "equity cash identity")
    amounts = [num(x) for x in re.findall(r":19A::SETT//[A-Z]{3}([\d,]+)", text)]
    amounts += [float(x) for x in re.findall(r"<SttlmAmt><Amt Ccy=\"[A-Z]{3}\">([\d.]+)</Amt>", text)]
    amounts += [num(x) for x in re.findall(r"Settlement amount [A-Z]{3} ([\d,.]+)", text)]
    amounts += [num(x) for x in re.findall(r"This instruction \((?:RVP|DVP)\)\s*\|\s*-([\d,.]+)", text)]
    cnt["amount_mentions"] += len(amounts)
    if any(abs(a - S) > 0.005 for a in amounts):
        fail("cash", it["id"], "an advice or export shows a different settlement amount")
    for m in re.finditer(r"Settled so far: ([\d,]+) for [A-Z]{3} ([\d,.]+); open ([\d,]+) for [A-Z]{3} ([\d,.]+)", text):
        p, pa, o, oa = int(m.group(1).replace(",", "")), num(m.group(2)), int(m.group(3).replace(",", "")), num(m.group(4))
        cnt["partial_mentions"] += 1
        if p + o != qty or abs(round(S * p / qty, 2) - pa) > 0.005 or abs(pa + oa - S) > 0.005:
            fail("cash", it["id"], "partial settlement cash")
    for x in re.findall(r":19A::PSTT//[A-Z]{3}([\d,]+)", text) + re.findall(r"<SttldAmt><Amt Ccy=\"[A-Z]{3}\">([\d.]+)", text):
        p = int(re.search(r"(?::36B::PSTT//\w+/|<SttldQty>)(\d+)", text).group(1))
        cnt["partial_mentions"] += 1
        if abs(num(x) - round(S * p / qty, 2)) > 0.005:
            fail("cash", it["id"], "partial settlement cash")
    # dates and timeline
    td, isd = pdate(field("Trade date"), loc), pdate(field("Intended settlement date"), loc)
    cnt["settlement_date_checks"] += 1
    if not (td < isd and td.weekday() < 5 and isd.weekday() < 5 and (isd - td).days <= 4):
        fail("dates", it["id"], "trade date and settlement date")
    sent_s = field("Instruction sent")
    sent = dt.datetime.combine(pdate(sent_s.rsplit(" ", 1)[0], loc), dt.datetime.strptime(sent_s.rsplit(" ", 1)[1], "%H:%M").time())
    our = field("Our reference")
    advs = []
    for d in ds[1:]:
        b = d["body"]
        m = re.search(r":98C::PREP//(\d{8}T\d{6})", b)
        ts = dt.datetime.strptime(m.group(1), "%Y%m%dT%H%M%S") if m else None
        if not ts:
            m = re.search(r"<CreDt>([\dT:-]+)</CreDt>", b)
            ts = dt.datetime.fromisoformat(m.group(1)) if m else None
        if not ts:
            m = re.search(r"Last updated: (.+)$", b, re.M)
            ts = dt.datetime.strptime(m.group(1).strip(), "%d %b %Y %H:%M:%S") if m else None
        if not ts:
            continue
        rela = re.search(r"(?:RELA//|<AcctOwnrTxId>|Instruction )(SYNREF\w{8})", b).group(1)
        advs.append((ts, rela))
        if pdate(d["date"], loc) != ts.date():
            fail("dates", it["id"], "advice header date differs from its timestamp")
    live = [t for t, r in advs if r == our]
    old = [t for t, r in advs if r != our]
    if any(t <= sent for t in live) or any(t >= sent for t in old):
        fail("dates", it["id"], "advice before its instruction was sent")
    if max(live).date() < isd:
        fail("dates", it["id"], "latest advice before the settlement date")
    for m in re.finditer(r"(?:recall issued|recall went out|court order received|merger effective) ([0-9A-Za-z/., -]+?\d{4})", text):
        if pdate(m.group(1), loc) > td:
            fail("dates", it["id"], "past event dated after the trade")
    for m in re.finditer(r"counterparty instructs (\S+ ?\S* ?\d{4})", text):
        try:
            v = pdate(m.group(1), loc)
        except ValueError:
            continue
        if v == isd or v <= td or v.weekday() >= 5:
            fail("dates", it["id"], "counterparty settlement date")
    for d in ds:
        if d["type"] == "Desk chat export":
            cnt["desk_chats"] += 1
            ok, _ = times_increasing(d["body"])
            if not ok:
                fail("chat_times", it["id"], "desk chat")
            if pdate(d["date"], loc) < max(live).date():
                fail("dates", it["id"], "desk chat before the latest advice")


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "src.jsonl"
    items = [json.loads(l) for l in open(src, encoding="utf-8")]
    fails = {"balance": [], "cash": [], "chat_times": [], "dates": [], "fragments": [], "fraud_channel": [], "merchant_type": []}
    cnt = {k: 0 for k in ("balance_summaries", "dispute_chats", "dispute_date_checks", "dispute_fragment_checks", "bond_packets",
                          "equity_packets", "amount_mentions", "partial_mentions", "settlement_date_checks", "desk_chats",
                          "fr01_packets", "fr03_packets", "merchant_docs")}

    def fail(cls, iid, why):
        fails[cls].append((iid, why))
    for it in items:
        if it["subtask"] == "dispute":
            scan_dispute(it, fail, cnt)
            scan_v33(it, fail, cnt)
        elif it["subtask"] == "settlement_break":
            scan_settlement(it, fail, cnt)
    print(json.dumps({"items": len(items), "checked": cnt, "failures": {k: len(v) for k, v in fails.items()}}, indent=1))
    for k, v in fails.items():
        for iid, why in v[:10]:
            print("FAIL", k, iid, why)
    sys.exit(1 if any(fails.values()) else 0)


if __name__ == "__main__":
    main()
