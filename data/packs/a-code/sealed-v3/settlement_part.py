"""Securities settlement break packets (spec 2). Gold: open break reasons at the latest advice, primary first."""
import datetime as dt
import re
from common import R, pick, person, phone, email, fdate, dstyles, money, table, ocr, alnum

# code -> (reason code in the advice, matching status, narratives, chat phrasing when this is an extra open issue)
B = {
    "SBR-CAH-01": ("BLOC", "MACH", ["Position blocked for voluntary corporate event, election period open until record date {d}",
                                    "Securities blocked in connection with the tender offer; blocking period runs to {d}"],
                   "the shares are also tied up in the tender offer election window, blocked until {d}"),
    "SBR-CAH-02": ("NARR", "MACH", ["Settlement in this security suspended by the exchange pending announcement",
                                    "Security suspended from trading and settlement at the depository"], None),
    "SBR-CAH-03": ("BLOC", "MACH", ["Account frozen under court order received {dp}; no movements permitted",
                                    "Holding frozen by regulator instruction (sanctions screening hold)"], None),
    "SBR-CAH-04": ("NARR", "NMAT", ["Identifier no longer valid: ISIN replaced after merger effective {dp}, instruction quotes old ISIN"], None),
    "SBR-CAH-05": ("NARR", "MACH", ["Registered shares awaiting re-registration by the registrar; delivery not possible until complete"],
                   "registrar still hasn't re-registered the certificates either, so even if the rest clears it can't deliver"),
    "SBR-CPM-01": ("CMIS", "NMAT", ["No matching instruction from the counterparty found at the depository",
                                    "Counterparty instruction not received"], None),
    "SBR-CPM-02": ("CLAC", "MACH", ["Counterparty has insufficient securities to deliver", "Delivering party short of securities"], None),
    "SBR-CPM-03": ("CMON", "MACH", ["Counterparty has insufficient cash to settle", "Receiving counterparty cash not available"], None),
    "SBR-CPM-04": ("NARR", "NMAT", ["Counterparty DK: states no record of this trade", "Counterparty does not recognise trade, disputes terms"], None),
    "SBR-CPM-05": ("NARR", "MACH", ["Intended settlement date {d} is a market holiday; currency closed, settlement rolls"], None),
    "SBR-CPM-06": ("NARR", "MACH", ["Depository night batch delayed by technical outage; settlement did not run",
                                    "Payment system outage at the central bank, cash leg not processed"],
                   "the depository had an outage this morning as well, their batch hasn't run yet"),
    "SBR-CSH-01": ("MONY", "MACH", ["Insufficient cash in our settlement account", "Cash balance in settlement account too low"],
                   "treasury says our cash account is short for this one too, funding not arrived"),
    "SBR-CSH-02": ("NARR", "MACH", ["Credit line for the account fully used; payment held by settlement agent",
                                    "Cash cap reached on account, payment queued"],
                   "the agent has also capped our credit line for the day, payment is sitting in their queue"),
    "SBR-CSH-03": ("NARR", "MACH", ["Payment currency not funded: related FX trade not yet settled"],
                   "and the FX that funds the cash leg hasn't settled, so we don't have the currency yet"),
    "SBR-CSH-04": ("NARR", "MACH", ["Cash leg released after payment system cut-off for the day"],
                   "payments released our cash after the cut-off as well, so the money side missed today"),
    "SBR-OPS-01": ("LATE", "NMAT", ["Instruction received after depository deadline for intended settlement date"], None),
    "SBR-OPS-03": ("NARR", "NMAT", ["Possible duplicate: identical instruction {r} already received for same trade"], None),
    "SBR-OPS-04": ("NARR", "NMAT", ["Instruction rejected: place of trade field missing", "Rejected for format: invalid settlement party identifier field"], None),
    "SBR-SEC-01": ("LACK", "MACH", ["Insufficient securities in our account to deliver", "Lack of securities, no receipt expected"], None),
    "SBR-SEC-02": ("NARR", "MACH", ["Awaiting receipt of securities from purchase {r}, which has itself failed",
                                    "Delivery dependent on incoming receipt {r} (failing)"],
                   "also we're waiting on the inbound from {r} which failed yesterday, that's the stock we need"),
    "SBR-SEC-03": ("LALO", "MACH", ["Securities on loan; recall issued {dp}, not yet returned"],
                   "part of the position is out on loan too, recall went out {dp} but nothing back yet"),
    "SBR-SEC-04": ("BLOC", "MACH", ["Securities pledged as collateral, not free for delivery", "Position blocked as collateral pledge"], None),
    "SBR-SEC-05": ("NARR", "MACH", ["Partially settled: {p} of {q} delivered; balance remains open",
                                    "Partial settlement executed for {p}; remaining {rem} pending"], None),
    "SBR-SEC-06": ("NARR", "MACH", ["Securities in transit between depositories (realignment), not yet credited at place of settlement"], None),
    "SBR-SSI-01": ("NARR", "NMAT", ["No standing settlement instruction held for counterparty in this market"], None),
    "SBR-SSI-02": ("NARR", "NMAT", ["Counterparty SSI on file is out of date; counterparty changed local agent"], None),
    "SBR-SSI-03": ("DEPT", "NMAT", ["Place of settlement differs between instructions", "Counterparty instructs a different depository"], None),
    "SBR-SSI-04": ("SAFE", "NMAT", ["Safekeeping account differs from counterparty instruction", "Securities account number for delivering party does not match"], None),
    "SBR-SSI-05": ("NARR", "MACH", ["Cash correspondent for payment leg missing or invalid"], None),
    "SBR-STA-03": ("NARR", "NMAT", ["Account not enabled for settlement in this market"], None),
    "SBR-TDM-01": ("DQUA", "NMAT", ["Quantity differs: counterparty instructs {q2}", "Nominal amount does not match counterparty instruction"], None),
    "SBR-TDM-02": ("DMON", "NMAT", ["Settlement amount differs by more than the matching tolerance", "Cash amount out of tolerance against counterparty"], None),
    "SBR-TDM-03": ("NARR", "NMAT", ["Settlement currency mismatch: counterparty instructs {c2}"], None),
    "SBR-TDM-04": ("DDEA", "NMAT", ["Deal price differs from counterparty instruction", "Counterparty booked a different price"], None),
    "SBR-TDM-05": ("DMON", "NMAT", ["Amount difference due to accrued interest calculation", "Accrued interest differs between instructions"], None),
    "SBR-TDM-06": ("DDAT", "NMAT", ["Intended settlement date differs: counterparty instructs {d}"], None),
    "SBR-TDM-07": ("DSEC", "NMAT", ["Security identifier differs from counterparty instruction"], None),
    "SBR-TDM-08": ("DTRD", "NMAT", ["Settlement type differs: counterparty instructed free of payment"], None),
}
CHAT_EXTRA = [c for c, v in B.items() if v[3]]
UNMATCHED = [c for c, v in B.items() if v[1] == "NMAT"]
MATCHED = [c for c, v in B.items() if v[1] == "MACH"]
# second-block pairs that make sense together (primary, secondary)
PAIRS = [("SBR-TDM-04", "SBR-TDM-02"), ("SBR-SEC-05", "SBR-SEC-01"), ("SBR-CPM-03", "SBR-SEC-02"), ("SBR-SSI-04", "SBR-TDM-06"),
         ("SBR-CSH-01", "SBR-CSH-02"), ("SBR-SEC-04", "SBR-SEC-01"), ("SBR-TDM-01", "SBR-TDM-05"), ("SBR-SSI-03", "SBR-SSI-02")]
DECOY_FIXED = {"SBR-CPM-01": "counterparty has now instructed, the unmatched is gone",
               "SBR-SSI-04": "the account mismatch from yesterday is fixed, we amended the safekeeping account",
               "SBR-TDM-06": "date difference sorted, they amended to our ISD"}
RULED_OUT = {"SBR-CPM-05": "it's not a holiday issue, the market was open, I checked the calendar",
             "SBR-SEC-01": "we definitely hold the stock, position report shows plenty free",
             "SBR-CSH-01": "cash is fine, account is funded"}
SECS = [("Corvane Industrial plc ord", "equity"), ("Halden Utilities 3.25% 2031", "bond"), ("Mirelle Foods SA", "equity"),
        ("Brightwater Capital 4.1% 2029", "bond"), ("Tessaro Logistics NV", "equity"), ("Kelso Rail Finance 2.75% 2034", "bond"),
        ("Quillon Pharma Inc com", "equity"), ("Ardent Grid AG", "equity")]
CPTY = ["Harrowgate Securities", "Lumina Capital Markets", "Ostrava Brokers", "Pinecrest Prime", "Valemont Securities", "Kittering & Hale"]
CSDS = {"US": ["DTC"], "UK": ["CREST"], "EU": ["Euroclear Bank", "Clearstream Banking", "Euroclear France"]}
CCY = {"US": "USD", "UK": "GBP", "EU": "EUR"}
PSET_BIC = {"DTC": "SYNDTCUS33", "CREST": "SYNCRSGB22", "Euroclear Bank": "SYNECLBEBB", "Clearstream Banking": "SYNCSBLULL",
            "Euroclear France": "SYNEFRFRPP"}
CHAT_NEUTRAL = ["PM is asking whether this goes today, I said not before the next batch",
                "I've put it on the fails report for the morning meeting",
                "custodian client service has a query open on it, ref {q}",
                "ops risk want the fail logged if it rolls past tomorrow",
                "counterparty ops desk picked up the phone this time, they're looking at it"]


def bic(cc):
    return "SYN" + pick("ABCDEFGHJKLMNPQRSTUVWXYZ") + cc + pick(["2L", "2X", "3P", "22"])


def isin(cc):
    return cc + "SYN" + "".join(pick("0123456789") for _ in range(6)) + pick("0123456789")


def bday(d, n):
    """Add n business days (Mon-Fri) to d."""
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def coupon(sec):
    m = re.search(r"(\d+(?:\.\d+)?)% ", sec)
    return float(m.group(1)) if m else 0.0


def fill(t, f):
    return t.format(**f)


def mt548(adv, f, recv):
    lines = [f"Received: {recv} (gateway)", "{1:F01SYNCUSTXXXXX}{2:O548}{4:", ":16R:GENL", f":20C::SEME//{adv['seme']}",
             f":23G:{'INST' if not adv.get('cancel') else 'CAST'}", f":98C::PREP//{adv['ts'].strftime('%Y%m%dT%H%M%S')}",
             ":16R:LINK", f":20C::RELA//{adv['rela']}", ":16S:LINK", ":16R:STAT"]
    if adv["match"]:
        lines.append(f":25D::MTCH//{adv['match']}")
    lines.append(f":25D::{adv['statq']}//{adv['stat']}")
    for code, narr in adv["blocks"]:
        lines += [":16R:REAS", f":24B::{adv['reasq']}//{code}"]
        if narr:
            lines.append(f":70D::REAS//{narr[:35]}")
            for k in range(35, len(narr), 35):
                lines.append(narr[k:k + 35])
        lines.append(":16S:REAS")
    lines += [":16S:STAT", ":16S:GENL", ":16R:SETTRAN", f":35B:ISIN {f['isin']}",
              f":36B::SETT//{'FAMT' if f['bond'] else 'UNIT'}/{f['qty']:,}".replace(",", ""),
              f":19A::SETT//{f['ccy']}{f['amt']:.2f}".replace(".", ","), f":97A::SAFE//{f['safe']}",
              f":22H::REDE//{f['rede']}", f":22H::PAYM//APMT",
              f":98A::TRAD//{f['td'].strftime('%Y%m%d')}", f":98A::SETT//{f['isd'].strftime('%Y%m%d')}"]
    if adv.get("partial"):
        lines.append(f":36B::PSTT//{'FAMT' if f['bond'] else 'UNIT'}/{adv['partial']}")
        lines.append(f":19A::PSTT//{f['ccy']}{f['pamt']:.2f}".replace(".", ","))
    lines += [":16R:SETPRTY", f":95P::PSET//{f['pset_bic']}", ":16S:SETPRTY",
              ":16S:SETTRAN", "-}"]
    return "\n".join(lines)


def sese024(adv, f):
    x = ["<Document>", " <SctiesSttlmTxStsAdvc>", "  <TxId>", f"   <AcctOwnrTxId>{adv['rela']}</AcctOwnrTxId>", "  </TxId>",
         f"  <CreDt>{adv['ts'].strftime('%Y-%m-%dT%H:%M:%S')}</CreDt>"]
    if adv["match"]:
        x.append(f"  <MtchgSts><Cd>{adv['match']}</Cd></MtchgSts>")
    tag = {"PEND": "Pdg", "PENF": "Flng", "REJT": "Rjctd", "CAND": "Canc", "PPRC": "PrtlySttld", "PACK": "Accptd"}.get(adv["stat"], "Pdg")
    if adv["blocks"]:
        x.append(f"  <SttlmSts><{tag}>")
        for code, narr in adv["blocks"]:
            x.append(f"   <Rsn><Cd><Cd>{code}</Cd></Cd>" + (f"<AddtlRsnInf>{narr}</AddtlRsnInf>" if narr else "") + "</Rsn>")
        x.append(f"  </{tag}></SttlmSts>")
    else:
        x.append(f"  <SttlmSts><{tag}><NoSpcfdRsn>NORE</NoSpcfdRsn></{tag}></SttlmSts>")
    x += ["  <TxDtls>", f"   <FinInstrmId><ISIN>{f['isin']}</ISIN></FinInstrmId>",
          f"   <SctiesMvmntTp>{f['rede']}</SctiesMvmntTp>", "   <Pmt>APMT</Pmt>",
          f"   <SttlmQty><Qty><{'FaceAmt' if f['bond'] else 'Unit'}>{f['qty']}</{'FaceAmt' if f['bond'] else 'Unit'}></Qty></SttlmQty>"]
    if adv.get("partial"):
        x.append(f"   <SttldQty>{adv['partial']}</SttldQty>")
        x.append(f"   <SttldAmt><Amt Ccy=\"{f['ccy']}\">{f['pamt']:.2f}</Amt></SttldAmt>")
    x += [f"   <SttlmAmt><Amt Ccy=\"{f['ccy']}\">{f['amt']:.2f}</Amt><CdtDbtInd>{'CRDT' if f['rede'] == 'DELI' else 'DBIT'}</CdtDbtInd></SttlmAmt>",
          f"   <SfkpgAcct><Id>{f['safe']}</Id></SfkpgAcct>", f"   <TradDt>{f['td'].isoformat()}</TradDt>",
          f"   <IntnddSttlmDt>{f['isd'].isoformat()}</IntnddSttlmDt>",
          f"   <PlcOfSttlm><AnyBIC>{f['pset_bic']}</AnyBIC></PlcOfSttlm>",
          "  </TxDtls>", " </SctiesSttlmTxStsAdvc>", "</Document>"]
    return "\n".join(x)


def portal(adv, f):
    rs = " | ".join(f"{c} - {n}" if n else c for c, n in adv["blocks"]) or "none"
    return (f"[Custodian portal screenshot, transcribed]\nClient account {f['safe']}   Market {f['pset']}   View: Transaction detail\n"
            f"Instruction {adv['rela']}   Status: {adv['stat']}   Matching: {adv['match'] or '-'}\n"
            f"Last updated: {adv['ts'].strftime('%d %b %Y %H:%M:%S')}\nReasons (in order): {rs}\n"
            + (f"Settled so far: {int(adv['partial']):,} for {f['ccy']} {f['pamt']:,.2f}; open {f['qty'] - int(adv['partial']):,} for {f['ccy']} {f['amt'] - f['pamt']:,.2f}\n" if adv.get("partial") else "")
            + f"ISIN {f['isin']}  {f['sec']}  Qty {f['qty']:,}  {'Deliver' if f['rede'] == 'DELI' else 'Receive'} against payment\n"
            f"Settlement amount {f['ccy']} {f['amt']:,.2f}  Trade date {f['td'].isoformat()}  ISD {f['isd'].isoformat()}\n"
            f"Counterparty agent {f['cp_agent']}  Counterparty {f['cp_bic']}\n[Export]  [Raise query]  [History]")


def position_doc(f, codes, qty, amt, ds, when):
    """Holdings or cash projection export. Only rendered where it is neutral or supports the gold code."""
    cs = set(codes)
    unit = "nominal" if f["bond"] else "units"
    when = when + dt.timedelta(minutes=R.randint(5, 50))
    if f["rede"] == "DELI":
        fam = {c for c in cs if c.startswith("SBR-SEC") or c.startswith("SBR-CAH")}
        oth = [(f"SYN{alnum(3)} {pick(['Holdings', 'Group', 'Energy', 'Bank'])}", R.randint(2, 90) * 1000) for _ in range(R.randint(2, 4))]
        if not fam:
            free, blocked, loan = qty + R.choice([1, 2, 5]) * qty // 2, 0, 0
        elif fam == {"SBR-SEC-01"}:
            free, blocked, loan = qty * R.choice([2, 3, 4]) // 10, 0, 0
        elif fam == {"SBR-SEC-04"}:
            free, blocked, loan = qty * R.choice([1, 2]) // 10, qty, 0
        else:
            return None
        rows = [[f["isin"], f["sec"][:28], f"{free + blocked + loan:,}", f"{free:,}", f"{blocked:,}", f"{loan:,}", "0"]]
        rows += [[isin(f["isin"][:2]), n, f"{q:,}", f"{q:,}", "0", "0", "0"] for n, q in oth]
        body = (f"HOLDINGS EXPORT | account {f['safe']} | place {f['pset']} | as of {when.strftime('%Y-%m-%d %H:%M')} | {unit}\n"
                + table(["ISIN", "Security", "Total", "Free", "Pledged/blocked", "On loan", "Pending in"], rows))
        return {"type": "Custodian holdings export", "date": fdate(when.date(), ds), "source": "custodian web portal", "body": body,
                "ch": "position export"}
    if any(c.startswith("SBR-CSH") for c in cs) and cs & {"SBR-CSH-01"} != cs & {c for c in cs if c.startswith("SBR-CSH")}:
        return None
    opening = round(amt * (R.uniform(1.3, 2.5) if "SBR-CSH-01" not in cs else R.uniform(0.2, 0.6)), 2)
    others = [round(R.uniform(0.02, 0.1) * amt, 2) for _ in range(R.randint(1, 3))]
    if "SBR-CSH-01" not in cs:
        others = [o for o in others if opening - sum(others) >= amt * 1.1] or []
    rows = [["Opening available", f"{opening:,.2f}", ""]]
    for o in others:
        rows.append(["Debit, other trade " + alnum(6), f"-{o:,.2f}", "settled"])
    rows.append([f"This instruction ({'RVP' if f['rede'] == 'RECE' else 'DVP'})", f"-{amt:,.2f}", "pending"])
    bal = opening - sum(others) - amt
    rows.append(["Projected closing", f"{bal:,.2f}", ""])
    body = (f"CASH PROJECTION | {f['ccy']} settlement account | value date {f['isd'].isoformat()} | as of {when.strftime('%Y-%m-%d %H:%M')}\n"
            + table(["Item", f"Amount {f['ccy']}", "Status"], rows))
    return {"type": "Cash projection export", "date": fdate(when.date(), ds), "source": "treasury cash system", "body": body, "ch": "cash statement"}


def build_settlement(i, plan):
    loc = pick(["US", "UK", "EU", "UK", "US"])
    ds = pick(dstyles(loc))
    cc = {"US": "US", "UK": "GB", "EU": pick(["DE", "FR", "NL", "BE"])}[loc]
    want = "bond" if "SBR-TDM-05" in plan["codes"] else ("equity" if any(c.startswith("SBR-CAH") for c in plan["codes"]) else None)
    sec, kind = pick([x for x in SECS if want in (None, x[1])])
    bond = kind == "bond"
    qty = R.choice([5000, 12000, 25000, 40000, 100000, 250000]) * (10 if bond else 1)
    price = round(R.uniform(92, 104), 4) if bond else round(R.uniform(4, 180), 2)
    ccy = CCY[loc]
    td = dt.date(2026, R.randint(9, 11), R.randint(2, 24))
    while td.weekday() >= 5:
        td += dt.timedelta(days=1)
    isd = bday(td, 2 if loc != "US" else 1)
    our = "SYNREF" + alnum(8)
    cpty = pick(CPTY)
    deliver = {"SBR-SEC-01", "SBR-SEC-02", "SBR-SEC-03", "SBR-SEC-04", "SBR-SEC-05", "SBR-SEC-06", "SBR-CAH-01", "SBR-CAH-03",
               "SBR-CAH-05", "SBR-CPM-03"}
    receive = {"SBR-CSH-01", "SBR-CSH-02", "SBR-CSH-03", "SBR-CSH-04", "SBR-CPM-02"}
    if set(plan["codes"]) & deliver:
        rede = "DELI"
    elif set(plan["codes"]) & receive:
        rede = "RECE"
    else:
        rede = pick(["DELI", "RECE"])
    pset = pick(CSDS[loc])
    f = {"isin": isin(cc), "qty": qty, "bond": bond, "safe": f"{R.randint(10000, 99999)}-{alnum(3)}", "isd": isd, "td": td,
         "sec": sec, "ccy": ccy, "rede": rede, "pset": pset, "pset_bic": PSET_BIC[pset], "cp_bic": bic(cc), "cp_agent": bic(cc),
         "cust_bic": bic(cc), "our_bic": bic(cc)}
    # bonds settle dirty: nominal x clean price / 100 plus accrued interest (ACT/365 on the coupon in the name)
    acc_days = R.randint(18, 160) if bond else 0
    acc = round(qty * coupon(sec) / 100 * acc_days / 365, 2) if bond else 0.0
    clean = round(qty * price / (100 if bond else 1), 2)
    amt = round(clean + acc, 2)
    f["amt"] = amt
    side = "DVP (we deliver)" if rede == "DELI" else "RVP (we receive)"
    codes = plan["codes"]
    blocks_codes = plan["blocks"]
    noise, chans = [], []
    rem = None
    p_set = None
    if "SBR-SEC-05" in codes:
        p_set = qty * R.choice([3, 4, 6]) // 10
        rem = qty - p_set
        f["pamt"] = round(amt * p_set / qty, 2)
    fmt = {"d": fdate(bday(isd, R.randint(1, 6)), ds), "dp": fdate(td - dt.timedelta(days=R.randint(1, 9)), ds), "r": "SYNREF" + alnum(8), "q": f"{qty:,}", "q2": f"{qty + R.choice([500, 1000, -1000]) * (10 if bond else 1):,}",
           "p": f"{p_set:,}" if p_set else "", "rem": f"{rem:,}" if rem else "", "c2": pick([c for c in ["USD", "EUR", "GBP"] if c != ccy])}

    def blk(c):
        rc, _, narrs, _ = B[c]
        n = fill(pick(narrs), fmt)
        if rc in ("NARR", "BLOC", "DDAT", "DMON"):
            return (rc, n)
        if plan.get("bare"):
            return (rc, "")
        return (rc, n if R.random() < 0.6 else "")

    sent0 = dt.datetime.combine(td, dt.time(R.randint(14, 16), R.randint(0, 59), R.randint(0, 59)))
    if plan.get("cancelled"):
        # first instruction, its status advice, its cancellation, then the re-sent instruction
        c_ts = sent0 + dt.timedelta(minutes=R.randint(5, 25), seconds=R.randint(1, 59))
        x_ts = c_ts + dt.timedelta(minutes=R.randint(30, 80), seconds=R.randint(1, 59))
        sent = x_ts + dt.timedelta(minutes=R.randint(5, 20))
    else:
        sent = sent0
    t0 = sent + dt.timedelta(minutes=R.randint(2, 15), seconds=R.randint(1, 59))
    advs = []
    # early advice: accepted, or an earlier reason that the later advice supersedes
    early = plan.get("early")
    advs.append({"rela": our, "blocks": [], "stat": "PACK", "statq": "IPRC", "reasq": "PACK", "match": None})
    if early:
        rc, st, narrs, _ = B[early]
        advs.append({"rela": our, "blocks": [blk(early)], "stat": "PEND", "statq": "SETT", "reasq": "NMAT" if st == "NMAT" else "PEND", "match": "NMAT" if st == "NMAT" else "MACH"})
    prim = blocks_codes[0]
    st = B[prim][1]
    for _ in range(plan.get("interim", 0)):
        if st == "MACH" and not any(a["blocks"] and a["blocks"][0][0] == "FUTU" for a in advs):
            # matched and waiting for the settlement date: a normal step before the fail
            advs.append({"rela": our, "blocks": [("FUTU", "Awaiting intended settlement date")], "stat": "PEND", "statq": "SETT",
                         "reasq": "PEND", "match": "MACH", "futu": True})
        else:
            advs.append({"rela": our, "blocks": [blk(blocks_codes[0])], "stat": "PEND", "statq": "SETT",
                         "reasq": "NMAT" if st == "NMAT" else "PEND", "match": "NMAT" if st == "NMAT" else "MACH"})
    if plan.get("repeat"):
        advs.append({"rela": our, "blocks": [blk(blocks_codes[0])], "stat": "PEND", "statq": "SETT",
                     "reasq": "NMAT" if st == "NMAT" else "PEND", "match": "NMAT" if st == "NMAT" else "MACH"})
    stat = "PPRC" if prim == "SBR-SEC-05" else ("REJT" if prim == "SBR-OPS-04" else ("PENF" if R.random() < 0.5 else "PEND"))
    latest = {"rela": our, "blocks": [blk(c) for c in blocks_codes], "stat": stat, "statq": "IPRC" if stat == "REJT" else "SETT",
              "reasq": "NMAT" if st == "NMAT" else ("REJT" if stat == "REJT" else "PEND"), "match": "NMAT" if st == "NMAT" else "MACH",
              "partial": f"{p_set}" if prim == "SBR-SEC-05" else None}
    advs.append(latest)
    # strictly increasing timestamps; the latest advice is on the intended settlement date or the day after
    cur = t0
    for a in advs[:-1]:
        a["ts"] = cur
        a["seme"] = "ADV" + alnum(10)
        cur = cur + dt.timedelta(hours=R.randint(1, 4), minutes=R.randint(0, 59), seconds=R.randint(1, 59))
    lt = dt.datetime.combine(isd if R.random() < 0.67 else bday(isd, 1), dt.time(R.randint(8, 16), R.randint(0, 59), R.randint(0, 59)))
    latest["ts"] = max(lt, cur + dt.timedelta(hours=1))
    latest["seme"] = "ADV" + alnum(10)
    extra = []
    if plan.get("cancelled"):
        old = "SYNREF" + alnum(8)
        oc = pick([c for c in UNMATCHED if c not in codes])
        ca = {"rela": old, "blocks": [blk(oc)], "stat": "PEND", "statq": "SETT", "reasq": "NMAT", "match": "NMAT",
              "ts": c_ts, "seme": "ADV" + alnum(10), "cancel_ref": True}
        cx = {"rela": old, "blocks": [], "stat": "CAND", "statq": "CPRC", "reasq": "CAND", "match": None,
              "ts": x_ts, "seme": "ADV" + alnum(10), "cancel": True}
        extra += [ca, cx]
        noise.append("cancelled_resent_instruction")
    allv = advs + extra
    nmax = 6
    if plan.get("dup"):
        allv.append(dict(latest if R.random() < 0.5 else advs[0], dup=True))
        noise.append("duplicate_advice")
    allv = allv[:nmax]
    if latest not in allv:
        allv[-1] = latest
    # render advices; mix formats
    fmts = plan["fmts"]
    docs = []
    for k, a in enumerate(allv):
        style = fmts[k % len(fmts)]
        recv = (a["ts"] + dt.timedelta(seconds=R.randint(2, 40))).strftime("%Y-%m-%d %H:%M:%S")
        if style == "mt":
            body = mt548(a, f, recv)
            typ, src, ch = "Status advice (MT548-style)", "SWIFT gateway", "mt548"
        elif style == "xml":
            body = sese024(a, f)
            typ, src, ch = "Status advice (sese.024-style XML)", "ISO 20022 feed", "sese024"
        elif style == "portal":
            body = portal(a, f)
            typ, src, ch = "Custodian portal status", "custodian web portal", "portal screenshot"
        else:
            body = (f"From: {email(person(), 'example.net')}\nTo: settlements-ops@example.com\nSubject: FW: status advice {a['rela']}\n\n"
                    f"Forwarding the custodian's advice below.\n\n---------- Forwarded message ----------\n" + mt548(a, f, recv))
            typ, src, ch = "Forwarded status advice", "email", "forwarded email"
            noise.append("forwarded_copy")
        if a.get("dup"):
            typ += " (duplicate copy)"
        docs.append({"type": typ, "date": fdate(a["ts"].date(), ds), "source": src, "body": body, "ch": ch, "ts": a["ts"]})
    if plan.get("ooo"):
        R.shuffle(docs)
        if docs[-1]["ts"] == latest["ts"] and len(docs) > 1:
            docs[-1], docs[0] = docs[0], docs[-1]
        noise.append("out_of_order")
    else:
        docs.sort(key=lambda d: d["ts"])
        if plan.get("cancelled"):
            # the cancelled-reference advice is later than the live latest advice but must be ignored
            pass
    # instruction summary
    cp_safe = f"{R.randint(100000, 999999)}"
    if "SBR-SSI-01" in codes:
        ssi = "none on file for this market (manual instruction)"
    elif "SBR-SSI-02" in codes:
        ssi = f"agent {f['cp_agent']}, account {cp_safe}, last verified {fdate(td - dt.timedelta(days=R.randint(400, 700)), ds)}"
    else:
        ssi = f"agent {f['cp_agent']}, account {cp_safe}, last verified {fdate(td - dt.timedelta(days=R.randint(20, 150)), ds)}"
    cash_corr = "-" if "SBR-SSI-05" in codes else f"{bic(cc)} (nostro {ccy})"
    rows = [["Our reference", our], ["Trade ID", "T" + alnum(9)], ["Book / desk", pick(["EQ-CASH-02", "FI-RATES-01", "MULTI-AM-07", "EQ-PT-04"])],
            ["Trader", person()], ["Trade date", fdate(td, ds)], ["Intended settlement date", fdate(isd, ds)], ["Security", sec],
            ["ISIN", f["isin"]], ["Quantity" if not bond else "Nominal", f"{qty:,}"], ["Price", f"{price}" + (" (clean)" if bond else "")]]
    if bond:
        rows.append(["Clean consideration", f"{ccy} {clean:,.2f}"])
        rows.append(["Accrued interest", f"{ccy} {acc:,.2f} ({acc_days} days, ACT/365)"])
    rows += [["Settlement amount", f"{ccy} {amt:,.2f}"], ["Settlement type", side], ["Counterparty", f"{cpty} ({f['cp_bic']})"],
             ["Counterparty SSI", ssi], ["Place of settlement", f"{pset} ({f['pset_bic']})"], ["Our custodian", f"{f['cust_bic']}"],
             ["Our safekeeping account", f["safe"]], ["Cash correspondent", cash_corr],
             ["Instruction sent", fdate(td, ds) + f" {sent.strftime('%H:%M')}"]]
    if plan.get("cancelled"):
        rows.append(["Note", "Re-sent instruction; earlier instruction cancelled and replaced"])
    if plan["summary"] == "oms":
        sb = "[OMS screen capture, transcribed]\n" + "\n".join(f"{k:<26}{v}" for k, v in rows)
        sdoc = {"type": "Instruction summary (OMS screen)", "source": "order management system", "ch": "oms screenshot"}
    else:
        sb = table(["Field", "Value"], rows)
        sdoc = {"type": "Settlement instruction summary", "source": "settlement system", "ch": "table"}
    sdoc.update({"date": fdate(td, ds), "body": sb})
    docs.insert(0, sdoc)
    # desk chat
    chat_open = plan.get("chat_open")
    if plan.get("chat"):
        a, b = person(), person()
        an, bn = a.split()[0], b.split()[0]
        lines = [f"{an}: {our} still not settled, what's the latest?", f"{bn}: looking. custodian shows {latest['stat']} on it"]
        if early and early not in codes and early in DECOY_FIXED:
            lines.append(f"{bn}: fyi {DECOY_FIXED[early]}")
        fams = {x[:7] for x in codes}
        ro = [c for c in RULED_OUT if c[:7] not in fams]
        if rede == "RECE" or fams & {"SBR-CAH", "SBR-SEC"}:
            ro = [c for c in ro if c != "SBR-SEC-01"]
        if rede == "DELI":
            ro = [c for c in ro if c != "SBR-CSH-01"]
        if ro and R.random() < 0.6:
            lines.append(f"{an}: {RULED_OUT[pick(ro)]}")
        if plan.get("cancelled"):
            lines.append(f"{bn}: note we cancelled the first instruction on trade date and re-sent it, ignore anything still quoting the old reference")
        for t in R.sample(CHAT_NEUTRAL, plan.get("chat_more", 0)):
            lines.append(f"{pick([an, bn])}: {t.format(q='CS-' + alnum(7))}")
        if loc == "EU" and R.random() < 0.5:
            lines.append(f"{bn}: reminder the CSDR cash penalty accrues for each business day it fails past ISD")
        if chat_open:
            lines.append(f"{bn}: {fill(B[chat_open][3], fmt)}")
        lines.append(f"{an}: {pick(['ok, chase the custodian and keep me posted', 'thanks, I will update the PM', 'escalate if not fixed by noon'])}")
        hh = latest["ts"] + dt.timedelta(minutes=R.randint(15, 120))
        body = "\n".join(f"[{(hh + dt.timedelta(minutes=j)).strftime('%H:%M')}] {l}" for j, l in enumerate(lines))
        docs.append({"type": "Desk chat export", "date": fdate(hh.date(), ds), "source": "persistent chat", "body": body, "ch": "desk chat"})
    if plan.get("position"):
        pdoc = position_doc(f, codes, qty, amt, ds, latest["ts"])
        if pdoc:
            docs.insert(1, pdoc)
    from common import assemble
    text = assemble(docs)
    gold = {"code": list(codes)}
    diff = "clean"
    if plan.get("cancelled") or (plan.get("ooo") and plan.get("dup")):
        diff = "adversarial"
    elif len(codes) > 1 or early:
        diff = "ambiguous"
    elif not plan.get("chat") and all(not n for _, n in latest["blocks"]):
        diff = "missing"
    elif noise:
        diff = "noisy"
    novel = any(d["ch"] in ("portal screenshot", "forwarded email", "oms screenshot") for d in docs)
    meta = {"locale": loc, "channels": [d["ch"] for d in docs], "documents": len(docs), "novel_layout": novel,
            "noise": sorted(set(noise)), "superseded": bool(early) or bool(plan.get("cancelled")), "partial_settlement": "SBR-SEC-05" in codes,
            "advices": len(allv), "desk_chat": bool(plan.get("chat")), "not_human_gold": True}
    return {"subtask": "settlement_break", "renderer": "+".join(sorted(set(fmts))), "difficulty": diff, "input": text, "target": gold, "meta": meta}


def plan_settlement(n=25):
    singles = ["SBR-SEC-05", "SBR-CPM-01", "SBR-TDM-01", "SBR-SSI-04", "SBR-CSH-01", "SBR-CPM-02", "SBR-TDM-05", "SBR-CAH-01",
               "SBR-SEC-03", "SBR-SEC-05", "SBR-OPS-04", "SBR-TDM-06", "SBR-SSI-01", "SBR-CPM-04", "SBR-TDM-03", "SBR-SEC-06", "SBR-SEC-05"]
    plans = [{"blocks": [c], "codes": [c]} for c in singles]
    for p, s in PAIRS[:4]:
        plans.append({"blocks": [p, s], "codes": [p, s]})
    chat_add = [("SBR-CPM-02", "SBR-CSH-03"), ("SBR-SEC-04", "SBR-SEC-02"), ("SBR-TDM-04", "SBR-CPM-06"), ("SBR-SEC-05", "SBR-SEC-03")]
    for p, s in chat_add:
        plans.append({"blocks": [p], "codes": [p, s], "chat_open": s, "chat": True})
    R.shuffle(plans)
    fmt_sets = [["mt", "xml"], ["xml", "mt"], ["mt", "xml", "portal"], ["mt", "fwd", "xml"], ["xml"], ["mt"], ["portal", "mt"]]
    nchat = sum(1 for p in plans if p.get("chat"))
    for j, p in enumerate(plans):
        p["cancelled"] = j in (3, 11, 19)
        if not p.get("chat") and nchat < 10 and (j % 3 == 0 or p["cancelled"]):
            p["chat"] = True
            nchat += 1
        prim = p["blocks"][0]
        p["early"] = pick(["SBR-CPM-01", "SBR-SSI-04", "SBR-TDM-06"]) if (B[prim][1] == "MACH" and j % 2 == 0) else None
        if p["early"] in p["codes"]:
            p["early"] = None
        p["dup"] = j % 4 == 1
        p["ooo"] = j % 3 != 2
        p["fmts"] = fmt_sets[j % len(fmt_sets)]
        p["summary"] = "oms" if j % 3 == 1 else "table"
        p["repeat"] = j % 5 in (0, 2, 3)
        base = 2 + bool(p["early"]) + p["repeat"] + 2 * p["cancelled"] + p["dup"]
        p["interim"] = max(0, min(2, 6 - base)) if (j % 5 == 4 or p["cancelled"] or j in (7, 15, 23)) else 0
        p["position"] = j % 4 == 0 or p["cancelled"]
        # the cancelled and re-sent cases are the long tail: full advice sequence and a longer desk chat
        p["chat_more"] = 3 if p["cancelled"] else j % 2
    # cases whose advices carry bare reason codes and no chat: the code list alone must decide
    bare = [p for p in plans if len(p["codes"]) == 1 and not p.get("chat") and not p["cancelled"]
            and B[p["codes"][0]][0] not in ("NARR", "BLOC", "DDAT", "DMON")]
    for p in bare[:3]:
        p["bare"] = True
        p["early"] = None
        p["dup"] = False
    return plans
