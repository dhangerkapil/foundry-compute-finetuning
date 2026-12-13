"""Coherence and gold-grounding scan for the a-extract sealed-v3.3 dispute items (task T81).

v3.3 keeps every v3.2 check and adds: recurring, subscription and online indicators must give
not_point_of_sale (F457), the receipt or cancellation proof share must be at least 40% (F459), a
point-of-sale receipt names the town on the statement line, a cancellation confirmation only covers a
cancelled-plan claim, and a receipt never contradicts the cardholder's own account of it. It also
checks that proof of a payment made another way shows that method, that return wording appears only on
receipts for goods, and that a receipt for a repeated charge is dated on the original charge.

Two v3.2 checks are widened on purpose, because v3.3 counts the description words RECURRING, SUBSCR,
MEMBERSHIP and ONLINE as stating not_point_of_sale: the grounding cues accept those words and "Monthly
plan", and type_from_descriptor accepts a description that contains one of them (a domain alone still
fails). scan_v32.py is kept unchanged for the record; for v3.3 it is superseded by this scan.

Run from the repository root:

    .venv/Scripts/python.exe data/packs/a-extract/sealed-v3/scan_v33.py [src.jsonl]

It reads src.jsonl only and prints failure counts per check class. Exit code 1 on any failure.
"""
from __future__ import annotations

import datetime as dt
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import author as A  # noqa: E402  (fragment tables and date helpers only; main() is not run)

KIND = {m[0]: m[3] for m in A.MERCHANTS}
STEM = {m[1]: m[0] for m in A.MERCHANTS}
HDR = re.compile(r"^=== Document (\d+) of (\d+): (.+?), (.+), ([^,]+) ===$", re.M)
CONTACT_TYPES = set(A.CHANNEL_DOC.values())
NR = ["do not recognise", "never shopped there", "did not make", "That is not me", "did not authorise"]
POS_CUES = ["in-store purchase", "at the counter", "chip and PIN", "tapped my card", "CONTACTLESS", "CHIP AND PIN",
            "at the reception desk", "at the till", "in the shop itself"]
NP_CUES = ["online order", "through their website", "card-on-file", "CARD NOT PRESENT", "booked online", "booked it online",
           "ordered it online", "over the phone"]
GOODS_ONLY = ["parcel", "returns label", "post office", "warehouse", "tracking", "packaging", "delivery note",
              "items you kept", "courier confirmed delivery", "return of your items", "return was received",
              "goods never turned up", "arrived damaged"]
PURCHASE_CLAIMS = ["never arrived", "never delivered", "arrived damaged", "I returned", "sent the goods back",
                   "cancelled my booking", "not what was agreed", "I paid at", "I tapped", "I placed it", "I bought"]
# v3.3: words that state a recurring, subscription or online charge
DESC_WORDS = ["RECURRING", "SUBSCR", "MEMBERSHIP", "ONLINE"]
DESC_RE = re.compile(r"\b(?:RECURRING|SUBSCR|MEMBERSHIP|ONLINE)\b")
RECUR_RE = re.compile(r"\b(?:recurring|subscription|subscr|membership|renewal|monthly plan|card-on-file)\b", re.I)
MON = {m.lower(): i + 1 for i, m in enumerate(A.MON)}
MONTH = {m.lower(): i + 1 for i, m in enumerate(A.MONTH)}


def parse_dates(s: str, uk: bool) -> list[dt.date]:
    out = []
    pats = [
        (r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda g: (int(g[0]), int(g[1]), int(g[2]))),
        (r"\b(\d{2})/(\d{2})/(\d{4})\b", lambda g: (int(g[2]), int(g[1]), int(g[0])) if uk else (int(g[2]), int(g[0]), int(g[1]))),
        (r"\b([A-Z][a-z]+) (\d{1,2}), (\d{4})\b", lambda g: (int(g[2]), MONTH.get(g[0].lower(), 0), int(g[1]))),
        (r"\b(\d{1,2}) ([A-Z][a-z]+) (\d{4})\b", lambda g: (int(g[2]), MONTH.get(g[1].lower(), MON.get(g[1].lower(), 0)), int(g[0]))),
        (r"\b(\d{2})-([A-Z][a-z]{2})-(\d{4})\b", lambda g: (int(g[2]), MON.get(g[1].lower(), 0), int(g[0]))),
    ]
    for p, f in pats:
        for m in re.finditer(p, s):
            y, mo, d = f(m.groups())
            try:
                out.append((m.start(), dt.date(y, mo, d)))
            except ValueError:
                pass
    return [d for _, d in sorted(out)]


def split_docs(text: str):
    hs = list(HDR.finditer(text))
    docs = {}
    for i, h in enumerate(hs):
        end = hs[i + 1].start() if i + 1 < len(hs) else len(text)
        docs[int(h.group(1))] = {"type": h.group(3), "date": h.group(4), "source": h.group(5), "text": text[h.end():end]}
    return docs


def merchant_of(desc: str) -> str | None:
    for stem, name in STEM.items():
        if stem in desc or stem[:12].replace(" ", "") in desc.replace(" ", "") or desc.replace("SP *", "").strip() in stem:
            return name
    return None


def wrapped_values(x, path=""):
    if isinstance(x, dict):
        if set(x) == {"value", "source_document"}:
            yield path, x
            return
        for k, v in x.items():
            if k != "consistency":
                yield from wrapped_values(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from wrapped_values(v, f"{path}[{i}]")


def grounded(field: str, val: str, doc: dict, uk: bool) -> bool:
    t = doc["text"]
    norm = re.sub(r"\s+", " ", t)
    leaf = field.split(".")[-1]
    if leaf == "transaction_type":
        cues = POS_CUES if val == "point_of_sale" else NP_CUES + ["membership", "subscription", "renewal"] + DESC_WORDS + ["Monthly plan", "monthly plan"]
        code = r"\|\s*POS\s*\|" if val == "point_of_sale" else r"\|\s*CNP\s*\|"
        return any(c in t for c in cues) or bool(re.search(code, t))
    if leaf == "card_rail":
        return val in t.lower()
    if leaf == "notice_channel":
        return doc["type"] == A.CHANNEL_DOC[val] or (val == "phone" and re.search(r"phoned|rang you", t) is not None)
    if leaf == "merchant_response":
        words = {"accepted": ["refund"], "declined": ["refused", "will not refund", "would not give", "declin", "cannot refund", "no refund"],
                 "no_response": ["never replied", "not answered", "heard nothing"]}[val]
        return any(w in t for w in words)
    if leaf == "claimed_issue":
        return True  # checked by the author against the cardholder's own sentence; enum, not a string to find
    if leaf == "currency":
        return val in t
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
        return any(f in t for f in A.date_forms(dt.date.fromisoformat(val)))
    if re.fullmatch(r"\d+\.\d{2}", val):
        return any(f in t for f in (val, f"{float(val):,.2f}"))
    if val in t or val in norm or val.upper() in norm.upper():
        return True
    return any(ch == " " and val[:i] in t and val[i + 1:] in t for i, ch in enumerate(val))


def main():
    fails = Counter()
    notes = []
    n_items = 0
    proof_cases: list[str] = []
    for line in open(sys.argv[1] if len(sys.argv) > 1 else HERE / "src.jsonl", encoding="utf-8"):
        it = json.loads(line)
        if it["subtask"] != "dispute":
            continue
        n_items += 1
        iid, text, tg = it["id"], it["input"], it["target"]
        uk = it["meta"]["locale"] == "UK"
        docs = split_docs(text)
        txns = tg["transactions"]
        names = [merchant_of(t["merchant_as_on_statement"]["value"]) for t in txns]
        kinds = {KIND[n] for n in names if n}
        if None in names:
            fails["unmapped_merchant"] += 1
            notes.append((iid, "unmapped"))

        def fail(cls, msg):
            fails[cls] += 1
            notes.append((iid, cls, msg))

        # 1. fraud claim never combined with a channel or purchase story for the same merchant
        for k, d in docs.items():
            if d["type"] not in CONTACT_TYPES:
                continue
            for ln in d["text"].splitlines():
                if any(p in ln for p in NR):
                    if any(c in ln for c in POS_CUES + NP_CUES):
                        fail("fraud_claim_with_channel", f"doc {k}")
                    for n in set(names):
                        if n and n in ln:
                            for ln2 in text.splitlines():
                                if n in ln2 and not any(p in ln2 for p in NR) and any(c in ln2 for c in PURCHASE_CLAIMS) \
                                        and d["type"] in CONTACT_TYPES:
                                    fail("fraud_claim_vs_purchase_story", n)
        # 2. goods-only wording needs a goods merchant
        if "goods" not in kinds:
            for w in GOODS_ONLY:
                if w in text:
                    fail("goods_wording_without_goods", w)
        for k, d in docs.items():
            src = d["source"].strip()
            if d["type"] == "Merchant reply" and KIND.get(src) not in (None, "goods"):
                for w in GOODS_ONLY:
                    if w in d["text"]:
                        fail("merchant_reply_kind", w)
        # 3. receipt and order lines fit the merchant
        for k, d in docs.items():
            src = d["source"].strip()
            if d["type"] in ("Receipt", "Merchant reply") and src in KIND:
                allowed = A.items_for(next(m for m in A.MERCHANTS if m[0] == src))
                for m in re.finditer(r"^\s{0,2}([A-Za-z][A-Za-z0-9 \-]{1,15}?)\s+[£$]?\s*[\d,]+\.\d{2}\s*$", d["text"], re.M):
                    nm = m.group(1).strip()
                    if nm.upper().startswith(("TOTAL", "TOTAL CHARGED")):
                        continue
                    if not any(difflib.SequenceMatcher(None, nm.lower(), a.lower()).ratio() > 0.75 for a in allowed):
                        fail("receipt_item_kind", f"{src}: {nm}")
        # 3b. a receipt never covers a charge the cardholder says they never made
        nr_names = {names[i] for i, t in enumerate(txns) if t["claimed_issue"]["value"] == "not_recognized"}
        ok_names = {names[i] for i, t in enumerate(txns) if t["claimed_issue"]["value"] != "not_recognized"}
        for k, d in docs.items():
            if d["type"] == "Receipt" and d["source"].strip() in nr_names - ok_names:
                fail("receipt_for_fraud_claim", d["source"])
        # 4. dates
        tdates = [dt.date.fromisoformat(t["transaction_date"]["value"]) for t in txns]
        sd = tg["statement_date"]["value"]
        sdate = dt.date.fromisoformat(sd) if sd != "UNKNOWN" else None
        contact_dates = []
        for k, d in docs.items():
            hd = parse_dates(d["date"], uk)
            if not hd:
                fail("unparsed_header_date", d["date"])
                continue
            if d["type"] in CONTACT_TYPES:
                contact_dates.append(hd[0])
                if hd[0] <= max(tdates):
                    fail("contact_before_transaction", f"doc {k}")
                if sdate and hd[0] <= sdate:
                    fail("contact_before_statement", f"doc {k}")
        first_contact = min(contact_dates) if contact_dates else None
        for t, td in zip(txns, tdates):
            pv = t["posting_date"]["value"]
            if pv != "UNKNOWN":
                pd = dt.date.fromisoformat(pv)
                if pd < td or (sdate and pd > sdate):
                    fail("posting_outside_window", pv)
            if sdate and td > sdate:
                fail("transaction_after_statement", str(td))
        # every two-date statement row: post >= txn and <= statement date (or period end)
        for k, d in docs.items():
            if d["type"].startswith(("Statement extract", "App screenshot")):
                pend = parse_dates(re.search(r"(Period:.*|Showing.*)", d["text"]).group(0), uk)[-1] \
                    if re.search(r"(Period:.*|Showing.*)", d["text"]) else sdate
                for ln in d["text"].splitlines():
                    if " | " not in ln:
                        continue
                    ds = parse_dates(ln.replace("|", " "), uk) or []
                    if not ds:
                        iso = re.findall(r"\d{2} [A-Z][a-z]{2} \d{4}", ln)
                        ds = [dt.datetime.strptime(x, "%d %b %Y").date() for x in iso]
                    if len(ds) >= 2 and (ds[1] < ds[0] or (pend and ds[1] > pend)):
                        fail("statement_row_dates", ln.strip()[:40])
        # merchant thread: quoted Sent < reply; replacement reply later than the one it replaces
        mdates = []
        for k, d in docs.items():
            if d["type"] == "Merchant reply":
                rd = parse_dates(d["date"], uk)[0]
                mdates.append((k, rd, "replaces" in d["text"] or "Further to our previous" in d["text"]))
                sm = re.search(r"^Sent: (.+)$", d["text"], re.M)
                if sm:
                    sent = parse_dates(sm.group(1), uk)[0]
                    if not (sent < rd):
                        fail("merchant_reply_before_complaint", f"doc {k}")
                    if sent <= min(tdates):
                        fail("complaint_before_purchase", f"doc {k}")
                sub = re.search(r"^Subject: Re: your \w+ on (.+)$", d["text"], re.M)
                if sub and parse_dates(sub.group(1), uk)[0] >= rd:
                    fail("merchant_reply_before_purchase", f"doc {k}")
        if len(mdates) == 2:
            newer = [x for x in mdates if x[2]]
            older = [x for x in mdates if not x[2]]
            if newer and older and newer[0][1] <= older[0][1]:
                fail("replacement_reply_not_later", str(mdates))
        for k, d in docs.items():
            if d["type"].startswith("Acknowledgement") and first_contact:
                if parse_dates(d["date"], uk)[0] < first_contact:
                    fail("ack_before_contact", f"doc {k}")
            if d["type"] == "Chat transcript":
                ts = [h * 60 + m for h, m in ((int(a), int(b)) for a, b in re.findall(r"^\[(\d{2}):(\d{2})\]", d["text"], re.M))]
                if any(b <= a for a, b in zip(ts, ts[1:])):
                    fail("chat_timestamps_not_increasing", f"doc {k}")
        nd = tg["notice_date"]["value"]
        if nd != "UNKNOWN":
            ndd = dt.date.fromisoformat(nd)
            if ndd <= max(tdates) or (first_contact and ndd > first_contact):
                fail("notice_date_window", nd)
        od, fdp = tg["account_opening_date"]["value"], tg["first_deposit_date"]["value"]
        if od != "UNKNOWN" and dt.date.fromisoformat(od) >= min(tdates):
            fail("account_opened_after_transaction", od)
        if od != "UNKNOWN" and fdp != "UNKNOWN" and fdp < od:
            fail("deposit_before_opening", fdp)
        # 5. gold grounding: every non-UNKNOWN value is in its cited document
        for path, w in wrapped_values(tg):
            if w["value"] == "UNKNOWN":
                if w["source_document"] is not None:
                    fail("unknown_with_source", path)
                continue
            k = w["source_document"]
            if k not in docs:
                fail("grounding_bad_source", path)
                continue
            if not grounded(path, w["value"], docs[k], uk):
                fail("grounding_value_not_in_cited_doc", f"{path}={w['value']} doc {k}")
        # 6. transaction_type never rests on a merchant domain alone
        for i, t in enumerate(txns):
            tt = t["transaction_type"]
            # v3.3: a descriptor word that states the channel (RECURRING, SUBSCR, MEMBERSHIP, ONLINE) counts;
            # a merchant domain alone still does not
            if tt["value"] != "UNKNOWN" and docs[tt["source_document"]]["type"].startswith("Statement") \
                    and not re.search(r"\|\s*(POS|CNP)\s*\|", docs[tt["source_document"]]["text"]) \
                    and not DESC_RE.search(t["merchant_as_on_statement"]["value"]):
                fail("type_from_descriptor", f"transactions[{i}]")
        # 7 (v3.3, F457). any document that calls a disputed charge recurring, a subscription, a membership,
        # a monthly plan or (on the statement line) online must give not_point_of_sale, cited no later than it
        for i, t in enumerate(txns):
            n = names[i]
            desc = t["merchant_as_on_statement"]["value"]
            amt = t["amount"]["value"]
            stating = []
            for k, d in docs.items():
                typ, body = d["type"], d["text"]
                nums = lambda x: {v.replace(",", "") for v in re.findall(r"[\d,]+\.\d{2}", x)}
                if typ.startswith(("Statement extract", "App screenshot", "Pending")):
                    if DESC_RE.search(desc) and all(w in body for w in desc.split()):
                        stating.append(k)
                elif typ in CONTACT_TYPES:
                    if any(n and n in ln and amt in nums(ln) and RECUR_RE.search(ln) for ln in body.splitlines()):
                        stating.append(k)
                elif d["source"].strip() == n and typ in ("Receipt", "Cancellation confirmation", "Merchant reply"):
                    if RECUR_RE.search(body) and (typ == "Cancellation confirmation" or amt in nums(body)):
                        stating.append(k)
            if stating:
                tt = t["transaction_type"]
                if tt["value"] != "not_point_of_sale":
                    fail("recurring_indicator_not_np", f"transactions[{i}] {tt['value']} docs {sorted(stating)}")
                elif tt["source_document"] > min(stating):
                    fail("recurring_indicator_not_lowest_source", f"transactions[{i}] cites {tt['source_document']}, stated in {min(stating)}")
        # 8 (v3.3). a point-of-sale receipt names the town printed on the statement line
        for k, d in docs.items():
            if d["type"] == "Receipt" and ("CONTACTLESS" in d["text"] or "CHIP AND PIN" in d["text"]):
                src = d["source"].strip()
                descs = [t["merchant_as_on_statement"]["value"] for t, n in zip(txns, names) if n == src]
                lines = [ln.strip() for ln in d["text"].splitlines() if ln.strip() and not ln.startswith("[")]
                town = lines[1] if len(lines) > 1 else ""
                if not any(town.upper() in x for x in descs):
                    fail("receipt_town_mismatch", f"doc {k}: {town}")
        # 9 (v3.3). a cancellation confirmation only for a cancelled-plan claim at that merchant
        for k, d in docs.items():
            if d["type"] == "Cancellation confirmation":
                src = d["source"].strip()
                if not any(n == src and t["claimed_issue"]["value"] == "cancelled_recurring" for t, n in zip(txns, names)):
                    fail("cancellation_without_cancelled_claim", f"doc {k}")
        # 10 (v3.3). an attached receipt never contradicts the cardholder's account of it
        if any(d["type"] == "Receipt" for d in docs.values()) and "price on my receipt" in text:
            fail("receipt_contradicts_claim", "price on my receipt")
        for ln in text.splitlines():
            if "gift voucher" in ln and "paid in cash" in ln:
                fail("payment_method_contradiction", ln[:60])
        # 12 (v3.3). proof of a payment made another way shows that method, never a card payment
        METHODS = {"bank transfer": "BANK TRANSFER", "gift voucher": "GIFT VOUCHER", "in cash": "CASH"}
        for k, d in docs.items():
            if d["type"] != "Receipt":
                continue
            src = d["source"].strip()
            rds = parse_dates(d["date"], uk)
            for t, n in zip(txns, names):
                if n != src or t["claimed_issue"]["value"] != "paid_by_other_means":
                    continue
                if rds and rds[0] != dt.date.fromisoformat(t["transaction_date"]["value"]):
                    continue
                said = [w for w in METHODS if any(w in s and src in s for s in re.split(r"(?<=[.!?])\s", text))]
                if "AUTH CODE" in d["text"] or "Card " in d["text"] or (said and not any(METHODS[w] in d["text"] for w in said)):
                    fail("proof_payment_method_mismatch", f"doc {k}: {src}")
        # 13 (v3.3). return wording only on a receipt for goods
        for k, d in docs.items():
            src = d["source"].strip()
            if d["type"] == "Receipt" and re.search(r"[Rr]eturns", d["text"]) and KIND.get(src) != "goods":
                fail("return_wording_not_goods", f"doc {k}: {src} ({KIND.get(src)})")
        # 14 (v3.3). a receipt for a repeated charge is dated on the original charge, and a receipt
        # never shows the charged total when the cardholder says the bill came to less
        for k, d in docs.items():
            if d["type"] != "Receipt":
                continue
            src = d["source"].strip()
            rds = parse_dates(d["date"], uk)
            for t, n in zip(txns, names):
                if n != src or not rds:
                    continue
                iss = t["claimed_issue"]["value"]
                if iss == "duplicate" and rds[0] == dt.date.fromisoformat(t["transaction_date"]["value"]):
                    desc = t["merchant_as_on_statement"]["value"]
                    amt = t["amount"]["value"]
                    earlier = [dd for ln in docs[t["amount"]["source_document"]]["text"].splitlines()
                               if desc[:12] in ln and amt in ln.replace(",", "") for dd in parse_dates(ln, uk)
                               if dd < rds[0]]
                    if earlier:
                        fail("duplicate_receipt_on_repeat_charge", f"doc {k}: {src}")
                if iss == "wrong_amount" and re.search(r"came to less than", text) and src in text.split("came to less than")[0][-200:]:
                    fail("receipt_contradicts_claim", f"doc {k}: bill came to less")
        if any(d["type"] in ("Receipt", "Cancellation confirmation") for d in docs.values()):
            proof_cases.append(iid)
    # 11 (v3.3, F459). receipt or cancellation proof in at least 40% of dispute cases (spec: 40%)
    if n_items and len(proof_cases) * 10 < n_items * 4:
        fails["receipt_or_cancellation_share_below_40"] += 1
        notes.append(("pack", "receipt_or_cancellation_share_below_40", f"{len(proof_cases)}/{n_items}"))
    total = sum(fails.values())
    print(json.dumps({"dispute_items_scanned": n_items, "receipt_or_cancellation_cases": len(proof_cases), "failures_total": total, "by_class": dict(fails),
                      "examples": [list(map(str, x)) for x in notes[:20]]}, indent=1))
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
