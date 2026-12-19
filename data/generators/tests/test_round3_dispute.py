"""Generator 1.0, card dispute packets (round 3)."""
import json
import re

import pytest
from jsonschema import Draft202012Validator

from fsi_data.common import derive_rng
from fsi_data.round3 import dispute
from fsi_data.round3.build import grounding_problems, rules_keys_in, schema_of

KEYS = [("a-extract", "dispute"), ("a-code", "dispute")]


def items(key, n, seed=11):
    return [dispute.GENERATORS[key](derive_rng(seed, *key, str(i))) for i in range(n)]


@pytest.mark.parametrize("key", KEYS)
def test_deterministic_by_seed(key):
    a = [json.dumps(x, sort_keys=True) for x in items(key, 20)]
    b = [json.dumps(x, sort_keys=True) for x in items(key, 20)]
    assert a == b
    c = [json.dumps(x, sort_keys=True) for x in items(key, 20, seed=12)]
    assert a != c


@pytest.mark.parametrize("key", KEYS)
def test_schema_and_checks_clean(key):
    validator = Draft202012Validator(schema_of(*key))
    for it in items(key, 200):
        assert not list(validator.iter_errors(it["target"]))
        assert dispute.check(key[0], key[1], it) == []
        assert grounding_problems(it["target"], it["text"]) == []
        assert 3 <= it["meta"]["documents"] <= 6


def test_no_rules_output_in_extract_target():
    for it in items(("a-extract", "dispute"), 100):
        assert rules_keys_in(it["target"]) == []
        assert "rules" in it["meta"]


def test_multi_label_share_in_range():
    got = items(("a-code", "dispute"), 300)
    share = sum(len(it["target"]["code"]) > 1 for it in got) / len(got)
    assert 0.22 <= share <= 0.38


def test_primary_code_is_largest_amount():
    for it in items(("a-code", "dispute"), 100):
        ext = it["meta"]["extract_target"]
        amounts = [float(t["amount"]["value"]) for t in ext["transactions"]]
        top = max(range(len(amounts)), key=lambda p: (amounts[p], -p))
        assert it["target"]["code"][0] == it["target"]["transaction_codes"][top]


FRAUD = {"DSP-FR-01", "DSP-FR-02", "DSP-FR-03", "DSP-FR-05"}
FIRST_PERSON_CHANNEL = ("I ordered it online", "I placed the order by phone", "I paid at the till",
                        "I paid at the register",
                        "I paid in person with chip", "I paid at the counter", "they were all online orders",
                        "I paid for all of them in person")


def extract_items(n=300):
    return items(("a-extract", "dispute"), n)


def test_no_first_person_channel_in_fraud_or_delivered_goods_stories():
    """Review cause 1: channel sentences pasted into fraud claims or beside delivered goods."""
    for it in extract_items():
        codes = set(it["meta"]["transaction_codes"])
        if codes <= FRAUD:
            assert not any(p in it["text"] for p in FIRST_PERSON_CHANNEL), it["text"][:300]
        if codes <= {"DSP-GS-01", "DSP-GS-03", "DSP-GS-04", "DSP-GS-05"}:
            assert not any(p in it["text"] for p in ("I paid at the till", "chip and PIN", "I paid at the counter"))


def test_no_sentence_repeated_within_a_document():
    """Review cause 2: the same story repeated per merchant or per sentence."""
    import re
    from fsi_data.round3.packet import split_documents
    for it in extract_items():
        for doc in split_documents(it["text"]):
            sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", doc) if len(x.strip()) > 40]
            assert len(sents) == len(set(sents)), [x for x in sents if sents.count(x) > 1][:2]


def test_timelines_are_coherent():
    """Review cause 3: chat times before the session start, blocks after their screen, accounts
    opened or funded after their own statement transactions."""
    import re
    import datetime as dt
    from fsi_data.round3.packet import split_documents
    for it in extract_items():
        for doc in split_documents(it["text"]):
            m = re.search(r"Chat session started .* (\d\d):00", doc)
            if m:
                times = re.findall(r"^\[(\d\d):(\d\d)\]", doc, re.M)
                assert all(int(h) * 60 + int(mi) >= int(m.group(1)) * 60 for h, mi in times)
        t = it["target"]
        dates = [x["transaction_date"]["value"] for x in t["transactions"]] + \
                [x["posting_date"]["value"] for x in t["transactions"]]
        dates = [d for d in dates if d != "UNKNOWN"]
        for f in ("account_opening_date", "first_deposit_date"):
            if t[f]["value"] != "UNKNOWN":
                assert all(t[f]["value"] <= d for d in dates), (f, t[f]["value"], dates)
        if t["first_deposit_date"]["value"] != "UNKNOWN":
            assert t["card_rail"]["value"] == "debit"
    for it in extract_items(150):
        for doc in split_documents(it["text"]):
            if ": Card status screen," in doc.splitlines()[0]:
                assert "Blocked on" in doc


def test_merchant_replies_only_for_charges_the_cardholder_made():
    """Review cause 4: merchant replies about charges the cardholder says they never made."""
    from fsi_data.round3.packet import split_documents
    for it in extract_items():
        docs = split_documents(it["text"])
        codes = it["meta"]["transaction_codes"]
        for p, tx in enumerate(it["target"]["transactions"]):
            k = tx["merchant_response"]["source_document"]
            if k and ": Merchant reply," in docs[k - 1].splitlines()[0]:
                assert codes[p] not in dispute.NO_MERCHANT_CONTACT


def test_cardholder_reported_refund_is_gold_and_no_reply_claims_are_unambiguous():
    """Review cause 5: a refund the cardholder reports is never UNKNOWN; "never replied" is
    only said before any reply from that merchant arrived."""
    from fsi_data.round3.packet import split_documents
    for it in extract_items():
        codes = it["meta"]["transaction_codes"]
        for p, tx in enumerate(it["target"]["transactions"]):
            if codes[p] == "DSP-RC-01":
                assert tx["merchant_response"]["value"] == "accepted"
        for p, tx in enumerate(it["target"]["transactions"]):
            if codes[p] in dispute.NO_MERCHANT_CONTACT:
                assert tx["merchant_response"]["value"] == "UNKNOWN"


def test_reg_e_new_account_and_pos_clocks():
    # Notice Friday 2026-03-06. 10 business days -> 2026-03-20; 20 -> 2026-04-03.
    facts = {"card_rail": "debit", "locale": "US", "statement_date": "2026-02-27", "notice_date": "2026-03-06",
             "first_deposit_date": "2026-02-10",
             "transactions": [{"code": "DSP-FR-01", "transaction_date": "2026-02-20", "transaction_type": "not_point_of_sale"}]}
    row = dispute.dispute_rules(facts)["transactions"][0]
    assert row["regulation"] == "Reg E"
    assert row["statement_deadline"] == "2026-04-28"
    assert row["notice_timely"] == "yes"
    assert row["new_account"] == "yes"
    assert row["provisional_credit_by"] == "2026-04-03"
    assert row["resolve_by"] == "2026-06-04"          # 90 days: within 30 days after first deposit
    facts["first_deposit_date"] = "2025-01-10"
    row = dispute.dispute_rules(facts)["transactions"][0]
    assert row["new_account"] == "no" and row["provisional_credit_by"] == "2026-03-20"
    assert row["resolve_by"] == "2026-04-20"          # 45 days
    facts["transactions"][0]["transaction_type"] = "point_of_sale"
    assert dispute.dispute_rules(facts)["transactions"][0]["resolve_by"] == "2026-06-04"   # POS debit: 90 days


def test_reg_e_holiday_and_late_notice():
    # Notice 2026-05-20 (Wed); 10 business days skip Memorial Day 2026-05-25 -> 2026-06-04.
    facts = {"card_rail": "debit", "locale": "US", "statement_date": "2026-03-01", "notice_date": "2026-05-20",
             "first_deposit_date": "UNKNOWN",
             "transactions": [{"code": "DSP-AP-01", "transaction_date": "UNKNOWN", "transaction_type": "UNKNOWN"}]}
    row = dispute.dispute_rules(facts)["transactions"][0]
    assert row["provisional_credit_by"] == "2026-06-04"
    assert row["notice_timely"] == "no"               # deadline 2026-04-30
    assert row["new_account"] == "UNKNOWN" and row["pos_debit"] == "UNKNOWN"
    assert row["resolve_by"] == "2026-07-04"          # unknown inputs keep the 45-day default


def test_reg_z_and_network_rules():
    facts = {"card_rail": "credit", "locale": "US", "statement_date": "2026-06-10", "notice_date": "2026-07-01",
             "first_deposit_date": "UNKNOWN",
             "transactions": [{"code": "DSP-GS-01", "transaction_date": "2026-05-30", "transaction_type": "not_point_of_sale"},
                              {"code": "DSP-GS-08", "transaction_date": "2026-05-30", "transaction_type": "point_of_sale"}]}
    a, b = dispute.dispute_rules(facts)["transactions"]
    assert (a["regulation"], a["acknowledge_by"], a["resolve_by"]) == ("Reg Z", "2026-07-31", "2026-09-29")
    assert b["statement_deadline"] == "NOT_APPLICABLE"     # 1026.12(c) quality claim
    facts["locale"] = "UK"
    assert dispute.dispute_rules(facts)["transactions"][0]["regulation"] == "Card network rules"


def test_latest_role_decides_only_a_real_conflict():
    # Review round 12 (a-extract-r3train-0873): a case reference repeated unchanged in a
    # later bank letter keeps the lowest k; a changed one takes the replacing letter.
    same = dispute.Claims()
    same.add("case_reference", 1, "CS-1", "bank")
    same.add("case_reference", 4, "CS-1", "latest_bank")
    cons = []
    assert same.resolve("case_reference", ["latest_bank"], "rule", cons) == {"value": "CS-1", "source_document": 1}
    assert cons == []
    changed = dispute.Claims()
    changed.add("case_reference", 1, "CS-1", "bank")
    changed.add("case_reference", 4, "CS-2", "latest_bank")
    cons = []
    assert changed.resolve("case_reference", ["latest_bank"], "rule", cons) == {"value": "CS-2", "source_document": 4}
    assert cons[0]["documents"] == [1, 4] and cons[0]["authoritative_document"] == 4


def test_filler_and_defects_fit_the_claim():
    # Review round 12: "changed my online banking password" on an overcharge, a pair
    # of headphones "with a cracked screen", "Nobody turned up" for a hotel.
    assert "I have also changed my online banking password just in case." not in dispute.filler_pool({"DSP-AC-01"})
    assert "I have also changed my online banking password just in case." in dispute.filler_pool({"DSP-FR-01"})
    assert not any("statement" in x for x in dispute.filler_pool({"DSP-GS-02"}))
    assert all("screen" not in d for d in dispute.DAMAGE["pair of headphones"])
    for goods in dispute.GOODS.values():
        assert all(g in dispute.DAMAGE for g in goods)
    for it in extract_items():
        if "DSP-GS-02" in {t.get("code") for t in it["meta"].get("codes", [])} or "Bayside Suites" in it["text"]:
            assert "Nobody turned up" not in it["text"]


def test_merchant_reply_fits_its_decision():
    for it in extract_items():
        for doc in it["text"].split("=== Document")[1:]:
            if "Merchant reply" not in doc.split("\n", 1)[0]:
                continue
            if "We have agreed to refund" in doc:
                assert "terms you accepted at checkout" not in doc


def test_in_store_merchant_reply_grounds_the_type():
    # Review round 13 (a-extract-r3train-1312): "the payment was completed in store" in a
    # merchant reply states point_of_sale, so gold must not leave the type UNKNOWN.
    seen = 0
    for it in extract_items():
        for d in it["text"].split("=== Document")[1:]:
            if "Merchant reply" in d.split("\n", 1)[0] and " in store" in d:
                seen += 1
                types = [r["transaction_type"]["value"] for r in it["target"]["transactions"]]
                assert "point_of_sale" in types, types
    assert seen >= 3


def test_three_or_more_charges_with_one_reason_are_fraud():
    # Review round 13 (a-code-r3train-0609, a-extract-r3val-0088): four no-shows or four
    # duplicate pairs at unrelated merchants in one month is not a routine case.
    seen = 0
    for i in range(3000):
        codes = dispute._pick_codes(derive_rng(5, "codes", str(i)), 4, "credit")
        if len(set(codes)) == 1:
            seen += 1
            assert codes[0] in dispute.FRAUD_CODES, codes
    assert seen > 100


def test_price_fits_the_item():
    # Review round 13 (a-extract-r3train-1193): a $223.78 laptop and $1,665.57 headphones.
    seen = 0
    for i in range(400):
        for tx in dispute._case(derive_rng(6, "case", str(i)))["txs"]:
            if tx["good"]:
                seen += 1
                lo, hi = dispute.GOOD_PRICE[tx["good"]]
                assert lo <= tx["value"] <= hi, (tx["good"], tx["value"])
    assert seen > 100


def test_one_order_reference_per_payment():
    # Review round 13 (a-extract-r3train-1193): two replies about one payment quoted
    # different order references.
    import re
    seen = 0
    for it in extract_items():
        refs: dict = {}
        for d in it["text"].split("=== Document")[1:]:
            if "Merchant reply" not in d.split("\n", 1)[0]:
                continue
            pay = re.search(r"about your payment of (.+?) on (.+?)\.", d)
            ref = re.search(r"(?:Order reference|Receipt number): (\S+)", d)
            if pay and ref:
                refs.setdefault(pay.groups(), set()).add(ref.group(1))
        for key, vals in refs.items():
            seen += 1
            assert len(vals) == 1, (key, vals)
    assert seen > 20


def test_replaced_document_is_not_a_source():
    # Review round 13 (a-extract-r3train-1193): document 5 replaces document 4 and
    # repeats its decision, so document 4 is no longer the source.
    claims = dispute.Claims()
    claims.add("transactions[0].merchant_response", 4, "declined", "latest_merchant")
    claims.add("transactions[0].merchant_response", 5, "declined", "latest_merchant")
    claims.superseded = {4}
    consistency: list = []
    got = claims.resolve("transactions[0].merchant_response", ["latest_merchant"], "r", consistency)
    assert got["source_document"] == 5 and consistency == []


def test_statement_fee_and_proof_fit_the_case():
    # Review round 13: a foreign transaction fee with no foreign charge; an "Order
    # confirmation" with "Entry mode: Contactless" for a repair booking; "I waited all
    # day and nobody came" at a staffed car-rental desk.
    for it in extract_items():
        assert "FOREIGN TRANSACTION FEE" not in it["text"]
        for d in it["text"].split("=== Document")[1:]:
            head = d.split("\n", 1)[0]
            if "Order confirmation" in head or "Booking confirmation" in head:
                assert "Entry mode: Contactless" not in d
        if "Meridian Car Rental" in it["text"] or "Skyreach Air" in it["text"] or "Bayside Suites" in it["text"]:
            assert "I waited all day and nobody came." not in it["text"]


def test_stock_lines_not_repeated_across_contacts():
    # Review round 13 (a-code-r3train-1576, -1461): two contacts repeat the same stock lines.
    pool = set(dispute.FILLER_CUSTOMER) | set(dispute.FILLER_FRAUD) | set(dispute.FILLER_MERCHANT) \
        | set(dispute.FILLER_STATEMENT)
    for it in extract_items():
        for line in pool:
            assert it["text"].count(line) <= 1, line


def test_pending_screen_proof_and_subscription_lines_fit():
    # Review round 14 (a-code-r3train-1690, -0785): a pending amount that differs from
    # the posted amount of a shoe purchase or a fixed subscription, "I only noticed
    # when I went through my statement" beside a same-day app screenshot, a "[fax copy]"
    # of an emailed order confirmation, and "I was still charged: Cedarline Streaming."
    import re
    pend_seen = 0
    for it in extract_items(400):
        text = it["text"]
        assert re.search(r"still charged: [A-Z][A-Za-z ]+\.", text) is None
        docs = text.split("=== Document")[1:]
        if any("Pending transactions screen" in d.split("\n", 1)[0] for d in docs):
            pend_seen += 1
            assert "went through my statement" not in text and "going through my statement" not in text
        for d in docs:
            head = d.split("\n", 1)[0]
            if "Order confirmation" in head or "Booking confirmation" in head:
                assert "[fax copy]" not in d and "[scanned copy]" not in d
    assert pend_seen > 10


def test_same_merchant_not_listed_twice_in_one_breath():
    # Review round 14 (a-extract-r3train-0446): "Roadmark Fuel, Roadmark Fuel on February 5, 2026".
    import re
    for it in extract_items(400):
        assert re.search(r"\b([A-Z][a-z]+ [A-Z][a-z]+), \1\b", it["text"]) is None


def test_chats_do_not_run_on_one_script():
    # Review round 14: chat transcripts across items followed one script (same opening,
    # verification, prompt and closing lines in the same order).
    import re
    from collections import Counter
    firsts, skeletons, n = Counter(), Counter(), 0
    for it in extract_items(300):
        for d in it["text"].split("=== Document")[1:]:
            if "Chat transcript" not in d.split("\n", 1)[0]:
                continue
            body = [re.sub(r"^[\[(]?\d{2}:\d{2}[\])]? [^:]+: ", "", ln) for ln in d.split("\n")[2:] if ln.strip()]
            n += 1
            firsts[body[0]] += 1
            skeletons[tuple(body[:4])] += 1
    assert n > 30
    assert firsts.most_common(1)[0][1] / n < 0.25
    assert skeletons.most_common(1)[0][1] / n < 0.10


def test_recurring_filler_merchants_bill_one_fixed_price():
    # Review round 14: filler streaming, gym and phone merchants billed at random amounts.
    import re
    names = [nm.upper() for nm in dispute.MERCHANTS["subscription"][0] + list(dispute.RECURRING_BILLS)]
    seen = 0
    for it in extract_items(200):
        docs = [d for d in it["text"].split("=== Document")[1:]
                if "Statement extract" in d or "transaction history" in d]
        for d in docs:
            for nm in names:
                amts = {m.group(1) for ln in d.split("\n") if nm[:14] in ln
                        for m in [re.search(r"([\d,]+\.\d{2})\s*\|?\s*$", ln.rstrip(" |"))] if m}
                if amts:
                    seen += 1
                    assert len(amts) == 1, (nm, amts)
    assert seen > 100


def test_cardholder_phone_fits_the_state():
    # Review round 15 (a-code-r3train-0855, -0941, -2249): (808) for Illinois, (512) for Ohio.
    import re as _re
    from fsi_data.common import derive_rng as _rng
    from fsi_data.round3 import dispute as D
    from fsi_data.round3.packet import STATE_AREA_CODES
    seen = 0
    for i in range(300):
        it = D.GENERATORS[("a-extract", "dispute")](_rng(41, "dispute-phone", str(i)))
        m = _re.search(r"Contact phone: \((\d{3})\) 555-01", it["text"])
        if not m:
            continue
        states = set(_re.findall(r"\b([A-Z]{2}) 000\d\d\b", it["text"]))
        if len(states) != 1:
            continue
        seen += 1
        assert m.group(1) in STATE_AREA_CODES[states.pop()], it["id"] if "id" in it else i
    assert seen > 5


def _parse_day(s, locale):
    import datetime as dt
    s = s.strip()
    fmts = ["%Y-%m-%d", "%B %d, %Y", "%d %b %Y", "%b %d, %Y", "%d/%m/%Y" if locale == "UK" else "%m/%d/%Y"]
    for f in fmts:
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def _docs(it):
    import re
    out = []
    for d in it["text"].split("=== Document")[1:]:
        head, _, body = d.partition("\n")
        m = re.match(r" \d+ of \d+: (.*?), (.*), (.*?) ===", head)
        out.append((m.group(1), m.group(2), m.group(3), body) if m else (head, "", "", body))
    return out


def test_fees_and_interest_follow_statement_conventions():
    # Review round 15 (a-code-r3train-2198, -0941, -2249): interest posted mid-cycle in
    # token amounts, and a 3.70 late fee on a GBP card.
    import re
    seen_interest = 0
    for it in extract_items():
        text = it["text"]
        assert "UNARRANGED OVERDRAFT FEE" not in text
        for m in re.finditer(r"LATE PAYMENT FEE\s*\|\s*([\d,.]+)", text):
            fee = float(m.group(1).replace(",", ""))
            assert fee == 12.00 if "All amounts in GBP." in text else fee in (30.00, 32.00, 41.00), m.group(0)
        close = re.search(r"(?:Statement date|Closing date): (\S+)", text)
        for m in re.finditer(r"^(.*)PURCHASE INTEREST CHARGE\s*\|\s*([\d,.]+)", text, re.M):
            assert float(m.group(2).replace(",", "")) >= 5.0, m.group(0)
            if close:
                assert close.group(1) in m.group(1), (close.group(1), m.group(0))
                seen_interest += 1
    assert seen_interest > 3


def test_card_not_present_descriptor_is_online():
    # Review round 15 (a-code-r3train-2249): a "website" fraud on a plain local
    # descriptor in the cardholder's own town.
    import random
    for i in range(300):
        d = dispute._descriptor(random.Random(i), "Circuitry Outlet", "Sampleton", "OH", True, "electronics")
        assert "SAMPLETON" not in d and (".example" in d.lower() or "555-01" in d), d


def test_uk_statement_uses_uk_merchants_and_bills():
    # Review round 15 (a-code-r3train-2198): a GBP statement with "PRAIRIE GAS AND GO"
    # and the US bill prices.
    uk = 0
    for it in extract_items():
        if "All amounts in GBP." in it["text"]:
            uk += 1
            assert "PRAIRIE GAS" not in it["text"] and "KEYSTONE AUTO" not in it["text"]
    assert uk > 10


def test_forwarded_reply_is_the_cardholders_email_on_the_forward_date():
    # Review round 15 (a-code-r3train-2198, a-extract 0959, 0016): a reply headed 15 Nov
    # holding a forward of 16 Nov under "Please see the customer's email below".
    seen = 0
    for it in extract_items():
        for kind, date, source, body in _docs(it):
            if "Forwarded message" not in body:
                continue
            seen += 1
            assert "Cardholder email" in source, (kind, source)
            assert "customer's email below" not in body
            assert f"Date: {date}" in body.split("---------- Forwarded message")[0]
    assert seen > 10


def test_agreed_refund_comes_after_the_cardholder_raised_it():
    # Review round 15 (a-code-r3train-2198): a refund agreed on 15 Nov, then disputed as
    # unagreed on 21 Nov.
    checked = 0
    for it in extract_items():
        if "DSP-RC-01" in it["meta"]["case_codes"]:
            continue
        loc = it["meta"]["locale"]
        docs = _docs(it)
        contacts = [_parse_day(d, loc) for k, d, s, b in docs
                    if k in dispute.CONTACT_TYPES.values()]
        contacts = [c for c in contacts if c]
        for kind, date, source, body in docs:
            if kind == "Merchant reply" and "agreed to refund" in body and contacts:
                when = _parse_day(date, loc)
                if when:
                    checked += 1
                    assert when > min(contacts), (date, contacts)
    assert checked > 10


def test_stolen_card_story_fits_the_statement():
    # Review round 15 (a-extract-r3val-0271, -r3train-2160): "thief" charges dated before
    # the theft, and the cardholder still tapping the same card weeks later.
    import random
    seen = 0
    for i in range(400):
        case = dispute._case(random.Random(i))
        if not case["theft"]:
            continue
        seen += 1
        for t in case["txs"]:
            if t["code"] == "DSP-FR-02":
                assert t["tdate"] >= case["theft"]
            else:
                assert t["tdate"] < case["theft"]
        case.update(last4="1234", masked="XXXX-1234", acct_ref="1", printed=case["statement"])
        dispute._statement(random.Random(i), case, "trans_post", False, True, True)
    assert seen > 5
    for it in extract_items():
        assert "the day before it was stolen" not in it["text"]


def test_at_most_three_reasons_and_no_repeated_or_unattached_lines():
    # Review round 15: five dispute types in one message (2160); the same stock sentence
    # in the branch note and the web form (0941); "I kept the receipt" with no receipt.
    import random
    for i in range(500):
        codes = dispute._pick_codes(random.Random(i), 5, random.Random(i).choice(["debit", "credit"]))
        assert len(set(codes)) <= 3, codes
    for it in extract_items():
        for line in dispute.FR01_STILL_HAVE:
            assert it["text"].count(line) <= 1, line
        if "I kept the receipt, which shows the correct total." in it["text"]:
            assert any(k == "Receipt" for k, d, s, b in _docs(it))
        assert "My budget is tight this month" not in it["text"]


def test_merchant_reply_quotes_the_cardholders_order_number():
    # Review round 16 (a-extract-r3train-1461): the cardholder's ORD-581382 against the merchant's ORD-690780.
    import re as _re
    from fsi_data.common import derive_rng as _rng
    from fsi_data.round3 import dispute as _D
    both = 0
    for key, fn in sorted(_D.GENERATORS.items()):
        for i in range(600):
            it = fn(_rng(61, "ord", key[0], str(i)))
            if len(it["meta"]["transaction_codes"]) != 1:
                continue   # with several merchants, each quotes its own order
            said = set(_re.findall(r"The order number was (ORD-\d{6})", it["text"]))
            quoted = set(_re.findall(r"Order reference: (ORD-\d{6})", it["text"]))
            if said and quoted:
                both += 1
                assert said == quoted, (said, quoted)
    assert both >= 5, both


TYPE_EVIDENCE = {
    "not_point_of_sale": r"online|website|internet|by phone|subscription|free trial|paid plan|ATM|withdraw cash",
    "point_of_sale": r"in person|in store|in-store|in the store|in shops|in stores|till|register|chip|contactless"
                     r"|tapp|counter|card reader|sales in store|cashier",
}


def test_transaction_type_is_stated_in_its_source_document():
    # Review round 16 (a-extract-r3train-1991): not_point_of_sale inferred from "the number was
    # taken in a data breach". The prompt asks for UNKNOWN unless the packet says which, so every
    # typed value must have its channel written in the document it cites.
    import re
    from fsi_data.round3.packet import split_documents
    for key in KEYS:
        for i in range(400):
            it = dispute.GENERATORS[key](derive_rng(71, *key, str(i)))
            target = it["meta"]["extract_target"] if key[0] == "a-code" else it["target"]
            docs = split_documents(it["text"])
            for t in target["transactions"]:
                v = t["transaction_type"]
                if v["value"] == "UNKNOWN":
                    continue
                doc = docs[v["source_document"] - 1]
                assert re.search(TYPE_EVIDENCE[v["value"]], doc, re.I), (v, doc[:400])
    for line in dispute.FR01_STILL_HAVE:
        assert re.search(TYPE_EVIDENCE["not_point_of_sale"], line, re.I), line


def test_no_branch_visit_on_a_sunday_or_bank_holiday():
    # Review round 16 (a-extract-r3train-1991): a branch visit note dated on a Sunday.
    from fsi_data.common import is_business_day
    seen = 0
    for i in range(600):
        it = dispute.GENERATORS[("a-extract", "dispute")](derive_rng(72, "branch", str(i)))
        loc = it["meta"]["locale"]
        for kind, date, src, body in _docs(it):
            if kind != "Branch visit note":
                continue
            day = _parse_day(date, loc)
            assert day is not None, date
            seen += 1
            assert day.weekday() != 6, (date, it["text"][:200])
            assert day.weekday() == 5 or is_business_day(day, "UK" if loc == "UK" else "US"), date
    assert seen >= 20, seen


def test_us_packets_use_us_english():
    # Review round 16: "Centre", "Harbourside" and "Contact centre" in US issuer packets.
    import re
    brit = re.compile(r"\b(colour|favour|centre|apologis\w*|organis\w*|recognis\w*|cheque|enquir\w*|whilst"
                      r"|fortnight|postcode|current account|harbour\w*|fibre\w*|licence|travell\w*|realis\w*"
                      r"|\w*authoris\w*|trainers|parcels?|the till|rang)\b", re.I)
    us = uk = 0
    for key in KEYS:
        for i in range(300):
            it = dispute.GENERATORS[key](derive_rng(73, *key, str(i)))
            if it["meta"]["locale"] == "UK":
                uk += 1
                continue
            us += 1
            assert not brit.search(it["text"]), brit.search(it["text"]).group(0)
    assert us > 300 and uk > 30


def test_stock_reply_and_chaser_lines_do_not_dominate():
    # Review round 16 (reviewers S and T): the same merchant reply, refund timing, branch
    # opener and chaser lines in packet after packet.
    stock = ["Please allow 5 to 10 business days for it to appear.",
             "visited the branch and asked to dispute card transactions.",
             "I am following up on my earlier contact.",
             "I would appreciate it if someone could look into this quickly."]
    got = extract_items()
    for line in stock:
        share = sum(line in it["text"] for it in got) / len(got)
        assert share < 0.10, (line, share)


def _draw7_items(n=250, seed=91):
    return [(key, dispute.GENERATORS[key](derive_rng(seed, *key, str(i)))) for key in KEYS for i in range(n)]


def test_stolen_card_never_beside_card_still_held():
    # Review round 17: "my card never left my possession" beside "my wallet was stolen".
    seen = 0
    for _, it in _draw7_items():
        codes = set(it["meta"]["transaction_codes"])
        seen += bool(codes)
        assert not ("DSP-FR-02" in codes and codes & dispute.STILL_HAVE_CARD), codes
    assert seen == 2 * 250


def test_counterfeit_claims_only_for_branded_clothing_and_shoes():
    # Review round 17: "stitching and labels are obviously fake" for a garden center.
    hits = 0
    for _, it in _draw7_items():
        if "DSP-GS-04" in it["meta"]["transaction_codes"]:
            hits += 1
            assert any(s in it["text"] for s in dispute.COUNTERFEIT_SELLERS)
    assert hits > 0
    assert "I compared it with a genuine one in a shop." in dispute.SINGLE_ONLY


def test_duplicate_pairs_are_described_one_purchase_each():
    # Review round 17: "charged twice by X (two charges: 160.36 and 37.04)" for two separate pairs.
    for _, it in _draw7_items():
        assert not re.search(r"charged twice by [^.]*\(\w+ charges", it["text"])


def test_us_cardholders_write_us_dates_and_salutations():
    # Review round 17: "30 Jul 2026", "driving license", "Dear Sir or Madam ... Yours faithfully"
    # and "my mobile" in US files.
    day_first = re.compile(r"\b\d{1,2} (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4}\b")
    uk_ways = re.compile(r"driving licen|Sir or Madam|Yours faithfully|\bmy mobile\b")
    us = 0
    for _, it in _draw7_items():
        if it["meta"]["locale"] == "UK":
            continue
        us += 1
        assert not day_first.search(it["text"]), day_first.search(it["text"]).group(0)
        assert not uk_ways.search(it["text"]), uk_ways.search(it["text"]).group(0)
    assert us > 300
    assert dispute.fmt_date(dispute._dt.date(2026, 7, 30), "us_short") == "Jul 30, 2026"


def test_one_sentence_per_function_in_a_contact():
    # Review round 17: "I am writing again about the charges I reported. I am contacting you
    # again about my dispute" and "stop the card ... Please block the card number".
    for _, it in _draw7_items():
        t = it["text"]
        assert not re.search(r"again about the charges? I reported\. (I am|I have|Following|Just|I need)", t)
        for group in dispute.SAME_FUNCTION:
            assert sum(line in t for line in group) <= 1


def test_a_date_after_several_merchants_belongs_to_the_last_only():
    # Review round 17: "Brightloom 39.76 and Fernhill 337.21 on 09/01/2026" when only Fernhill
    # was dated; dated charges are listed first.
    items = [{"tx": {"brand": "A"}, "amt": "$1.00", "date": None},
             {"tx": {"brand": "B"}, "amt": "$2.00", "date": "09/01/2026"}]
    assert dispute._refs(items) == "B for $2.00 on 09/01/2026 and A for $1.00"


def _copies(it):
    docs = dispute.split_documents(it["text"])
    return {k for k, body in enumerate(docs, start=1) if "(second copy)" in body.splitlines()[0]}


def test_second_copy_is_never_a_source_or_a_conflict():
    # Lead answer Q63 (review round 17, a-extract-r3train-0439): a second copy of an
    # attachment adds nothing, so it is never listed in consistency and never a source.
    seen = conflicts = 0
    for i in range(800):
        it = dispute.GENERATORS[("a-extract", "dispute")](derive_rng(93, "copy", str(i)))
        copies = _copies(it)
        if not copies:
            continue
        seen += 1
        t = it["target"]
        for c in t["consistency"]:
            assert not copies & set(c["documents"]), (c, copies)
            assert c["authoritative_document"] not in copies
        conflicts += bool(t["consistency"])
        values = [v for k, v in t.items() if isinstance(v, dict)]
        values += [v for tx in t["transactions"] for v in tx.values()]
        assert all(v["source_document"] not in copies for v in values)
    assert seen >= 40 and conflicts >= 10, (seen, conflicts)


def test_bank_letters_are_dated_on_bank_business_days():
    # Review round 18 (a-code-r3train-1913): a bank acknowledgement on a Sunday, a day
    # after a letter posted on Saturday.
    from fsi_data.common import is_business_day
    seen = 0
    for i in range(600):
        it = dispute.GENERATORS[("a-extract", "dispute")](derive_rng(94, "bankday", str(i)))
        loc = it["meta"]["locale"]
        for kind, date, src, body in _docs(it):
            if kind not in ("Bank acknowledgement letter", "Bank letter") or src != "First Example Bank":
                continue
            day = _parse_day(date, loc)
            assert day is not None, date
            seen += 1
            assert is_business_day(day, "UK" if loc == "UK" else "US"), (kind, date)
    assert seen >= 60, seen


def test_entry_mode_only_on_card_present_receipts():
    # Review round 18: online order confirmations carrying a POS "Entry mode" line.
    seen = 0
    for _, it in _draw7_items():
        for kind, date, src, body in _docs(it):
            if kind.startswith(("Order confirmation", "Booking confirmation")):
                seen += 1
                assert "Entry mode" not in body, body
    assert seen >= 20, seen


def test_multi_merchant_non_delivery_reads_as_separate_orders():
    # Review round 18 (a-code-r3train-1156): "The same happened with Pixelgrove Store: the
    # games console never came" for a second console, and a part refund beside "label created".
    for _, it in _draw7_items():
        t = it["text"]
        assert "The same happened with" not in t
        assert not re.search(r"(an? [\w ]+) from [^.]*\. I also ordered \1 ", t)
        one = it["meta"]["transaction_codes"].count("DSP-GS-01") == 1
        if one and ("part of the order as delivered" in t or "Some of the order was signed for" in t):
            assert dispute.LABEL_CREATED not in t


def test_payment_sentence_fits_the_purchase():
    # Review round 18 (a-code-r3train-1913): "I paid at the counter with my card" for a moving
    # booking; "I ordered it online" for a duplicate restaurant bill (reviewer AA).
    booked = 0
    for i in range(400):
        case = dispute._case(derive_rng(96, "booked", str(i)))
        for ti, tx in enumerate(case["txs"]):
            if tx["cat"] in ("services", "travel") and tx["kind"] in ("pos", "cnp") \
                    and tx["code"] in dispute.FIRST_PERSON_TYPE:
                booked += 1
                item = {"tx": tx, "ti": ti, "amt": "$1.00", "date": None, "type": True}
                s, _ = dispute.group_story(derive_rng(96, "story", str(i)), tx["code"], [item], set(), set(), {})
                said = " ".join(s)
                assert "till" not in said and "counter" not in said and "ordered" not in said, said
    assert booked > 10
    restaurants = 0
    for i in range(400):
        case = dispute._case(derive_rng(95, "rest", str(i)))
        for tx in case["txs"]:
            if tx["cat"] == "restaurant" and tx["code"] not in dispute.CODE_TYPE:
                restaurants += 1
                assert tx["kind"] == "pos", tx
    assert restaurants > 10


def test_duplicate_and_follow_up_lines_vary_and_agree_in_number():
    # Reviewer AA (round 18): stock duplicate-charge sentences, and "the charge is still on my
    # account" when two or three charges are disputed.
    got = [it for _, it in _draw7_items()]
    for line in ["I only made one purchase, so the second charge is the wrong one.",
                 "I think the payment went through twice."]:
        share = sum(line in it["text"] for it in got) / len(got)
        assert share < 0.05, (line, share)
    for it in got:
        if "the charge is still on my account" in it["text"]:
            assert len(it["meta"]["transaction_codes"]) == 1


def test_family_use_never_denies_household_use_and_subscriptions_are_never_in_store():
    # Reviewer AC (round 19, a-code-r3train-0405): "my teenage son used my card" beside "nobody
    # else uses this card", and a digital magazine replying about "the sale in store".
    assert not any("household" in x for x in dispute.filler_pool({"DSP-FR-05"}))
    assert any("household" in x for x in dispute.filler_pool({"DSP-FR-01"}))
    subs = dispute.MERCHANTS["subscription"][0]
    seen = 0
    for _, it in _draw7_items():
        text = it["text"]
        if "DSP-FR-05" in it["meta"]["transaction_codes"]:
            seen += 1
            assert "nobody else uses this card" not in text
        # each merchant reply from a subscription seller (other sellers in the packet may be card present)
        for doc in re.split(r"(?m)^(?==== Document )", text):
            head = doc.split("\n", 1)[0]
            if "Merchant reply" in head and any(b in head for b in subs):
                assert "in store" not in doc, head
    assert seen > 0


def test_cashier_attempt_is_point_of_sale_and_one_story_per_merchant():
    """Review round 20: a failed card attempt at the till left transaction_type UNKNOWN (2217), and one
    rental firm carried both a fraud claim and a no-show booking (0175)."""
    seen = 0
    for it in items(("a-extract", "dispute"), 400, seed=201):
        txs = it["target"]["transactions"]
        cash = [tx for tx in txs if tx["claimed_issue"]["value"] == "paid_by_other_means"]
        if "The cashier said the card payment had failed" in it["text"] and len(cash) == 1:
            seen += 1
            assert cash[0]["transaction_type"]["value"] == "point_of_sale", it["text"][:200]
        issues_by_desc = {}
        for tx in txs:
            issues_by_desc.setdefault(tx["merchant_as_on_statement"]["value"], set()).add(tx["claimed_issue"]["value"])
        assert all(len(v) == 1 for v in issues_by_desc.values()), issues_by_desc
    assert seen > 3


def test_a_stolen_card_is_reported_and_blocked_in_the_notice_and_never_stacked():
    # Review round 22, a-extract-r3train-0535: a son's use ("I have taken the card back"), a
    # cash payment and a stolen wallet on one card; the theft and the block came only in a
    # later branch visit ("cancel the card if that has not happened already").
    blocks = ("Please block the card straight away.", "Please block the card and send me a new one.",
              "I need the card blocked as soon as possible.")
    stolen = 0
    for i in range(300):
        it = dispute.GENERATORS[("a-extract", "dispute")](derive_rng(11, "a-extract", "dispute", str(i)))
        codes = set(it["meta"]["transaction_codes"])
        if "DSP-FR-02" not in codes:
            continue
        stolen += 1
        assert not codes & {"DSP-FR-05", "DSP-FR-01", "DSP-FR-03"}, codes
        assert len(codes) <= 2, codes
        assert "taken the card back" not in it["text"]
        assert "cancel the card if that has not happened already" not in it["text"]
        docs = dispute.split_documents(it["text"])
        notice = docs[it["target"]["notice_date"]["source_document"] - 1]
        assert "stolen" in notice and any(b in notice for b in blocks), notice[:400]
    assert stolen >= 15


def _val_item(i):
    # a-extract round-3 validation packets, built exactly as build.py draws them (attempt 0)
    from fsi_data import DEFAULT_SEED
    return dispute.gen_extract(derive_rng(DEFAULT_SEED, "r3", "a-extract", "dispute", "val", str(i), "0"))


@pytest.mark.parametrize("i,date,doc", [(102, "2026-07-12", 5), (81, "2026-07-19", 4), (58, "2026-12-12", 5)])
def test_earlier_cardholder_forward_is_the_notice(i, date, doc):
    # F552 (a-extract-r3val-0025, 0176, 0225): the cardholder's own email forwarding a
    # merchant reply to the bank came before the first contact document, so it is the notice.
    it = _val_item(i)
    t = it["target"]
    assert t["notice_date"] == {"value": date, "source_document": doc}
    assert t["notice_channel"] == {"value": "email", "source_document": doc}
    assert it["meta"]["notice"] == {"date": date, "channel": "email"}
    assert dispute.check("a-extract", "dispute", it) == []
    # the 1.7.7 gold (the later contact document) is caught
    t["notice_date"] = {"value": "2026-12-31", "source_document": 1}
    assert any("is after customer contact document" in p for p in dispute.check("a-extract", "dispute", it))


def test_later_added_transaction_clocks_start_at_its_own_contact():
    # F529 (a-extract-r3val-0000): the March 1 chat raises only the Kettlebell charge; the
    # March 14 web form adds the Lantern Street Diner charge, so its clocks start on March 14.
    import datetime as dt
    it = _val_item(96)
    assert it["target"]["notice_date"]["value"] == "2026-03-01"
    row = it["meta"]["rules"]["transactions"][0]
    assert row["code"] == "DSP-AP-02" and row["notice_date"] == "2026-03-14"
    assert row["provisional_credit_by"] == "2026-03-27" and row["resolve_by"] == "2026-06-12"
    assert dispute.check("a-extract", "dispute", it) == []
    # the 1.7.7 clocks, started at the case notice, are caught
    del row["notice_date"]
    row["provisional_credit_by"] = dispute.add_business_days(dt.date(2026, 3, 1), 10).isoformat()
    row["resolve_by"] = (dt.date(2026, 3, 1) + dt.timedelta(days=90)).isoformat()
    assert row["provisional_credit_by"] == "2026-03-13"
    assert any("before the first contact naming it" in p for p in dispute.check("a-extract", "dispute", it))


def test_rules_take_each_transactions_own_notice():
    facts = {"card_rail": "credit", "locale": "US", "statement_date": "2026-03-05", "first_deposit_date": "UNKNOWN",
             "notice_date": "2026-03-10",
             "transactions": [{"code": "DSP-GS-01", "transaction_date": "2026-02-20", "transaction_type": "not_point_of_sale",
                               "notice_date": "2026-03-10"},
                              {"code": "DSP-GS-01", "transaction_date": "2026-02-22", "transaction_type": "not_point_of_sale",
                               "notice_date": "2026-05-20"}]}
    a, b = dispute.dispute_rules(facts)["transactions"]
    assert "notice_date" not in a and a["acknowledge_by"] == "2026-04-09" and a["notice_timely"] == "yes"
    assert b["notice_date"] == "2026-05-20" and b["acknowledge_by"] == "2026-06-19" and b["notice_timely"] == "no"


def test_atm_receipt_date_is_gold():
    # F530: an ATM receipt prints the withdrawal date; when no other document states it,
    # the receipt is its source, never UNKNOWN.
    import random
    it = dispute.gen_extract(random.Random(1771))
    tx = it["target"]["transactions"][1]
    assert tx["transaction_date"] == {"value": "2026-03-03", "source_document": 6}
    assert dispute.check("a-extract", "dispute", it) == []
    tx["transaction_date"] = {"value": "UNKNOWN", "source_document": None}
    assert any("proof document 6 prints" in p for p in dispute.check("a-extract", "dispute", it))


def test_no_customer_contact_before_the_notice_and_clocks_follow_their_notice():
    for it in extract_items():
        notice = it["target"]["notice_date"]["value"]
        for kind, date, source, body in _docs(it):
            if kind in dispute.CONTACT_TYPES.values() or source.startswith("Cardholder email"):
                assert _parse_day(date, it["meta"]["locale"]).isoformat() >= notice, (date, notice)
        for row in it["meta"]["rules"]["transactions"]:
            assert row.get("notice_date", notice) >= notice
