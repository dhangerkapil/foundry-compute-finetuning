"""Round-3 complaint generator: determinism, schema validity and gold checks."""
import json
import re
import random

import pytest
from jsonschema import Draft202012Validator

from fsi_data.common import PROMPT_DIR, SCHEMA_DIR
from fsi_data.round3 import complaint as c
from fsi_data.round3.packet import split_documents

CASES = [("b-extract", "complaint", c.gen_extract), ("b-code", "complaint_us", c.gen_us),
         ("b-code", "complaint_uk", c.gen_uk)]


def _schema(pack, sub):
    return json.loads((SCHEMA_DIR / "round3" / f"{pack}.{sub}.schema.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("pack,sub,fn", CASES)
def test_deterministic_by_seed(pack, sub, fn):
    a = [fn(random.Random(i)) for i in range(20)]
    b = [fn(random.Random(i)) for i in range(20)]
    assert a == b
    assert a[0]["text"] != a[1]["text"]


@pytest.mark.parametrize("pack,sub,fn", CASES)
def test_schema_and_checks_clean(pack, sub, fn):
    v = Draft202012Validator(_schema(pack, sub))
    for i in range(200):
        item = fn(random.Random(5000 + i))
        errs = [e.message for e in v.iter_errors(item["target"])]
        assert not errs, (i, errs)
        assert c.check(pack, sub, item) == [], (i, c.check(pack, sub, item))
        assert 2 <= len(split_documents(item["text"])) <= 5
        for key in ("noise_ops", "layout", "gold_class", "workflow"):
            assert key in item["meta"]


def test_code_files_match_module():
    for sub in ("complaint_us", "complaint_uk"):
        assert _schema("b-code", sub) == c.code_schema(sub)
        prompt = (PROMPT_DIR / "round3" / f"b-code.{sub}.system.txt").read_text(encoding="utf-8")
        assert prompt == c._code_prompt(sub)


def test_multi_issue_share_in_spec_range():
    items = [c.gen_extract(random.Random(9000 + i)) for i in range(400)]
    multi = sum(len(it["target"]["issues"]) > 1 for it in items) / len(items)
    mean = sum(len(it["target"]["issues"]) for it in items) / len(items)
    assert 0.60 <= multi <= 0.75
    assert 2.0 <= mean <= 3.0


def test_corrections_and_changed_requests_recorded():
    items = [c.gen_extract(random.Random(12000 + i)) for i in range(300)]
    rules = {e["rule"] for it in items for e in it["target"]["consistency"]}
    assert rules == {"customer_correction_wins", "latest_customer_statement_wins"}
    for it in items:
        for e in it["target"]["consistency"]:
            assert e["authoritative_document"] == max(e["documents"])


def test_uk_primary_cause_first_when_stated():
    seen = 0
    for i in range(300):
        it = c.gen_uk(random.Random(15000 + i))
        order, p = it["meta"]["codes_first_raised"], it["meta"]["primary_index"]
        assert it["target"]["code"] == [order[p]] + [x for k, x in enumerate(order) if k != p]
        if it["meta"]["primary_stated"]:
            seen += 1
            assert "main reason" in it["text"]
        else:
            assert p == 0
    assert seen > 50


def test_internal_case_notes_are_not_contacts():
    for i in range(200):
        it = c.gen_extract(random.Random(20000 + i))
        docs = split_documents(it["text"])
        notes = {k + 1 for k, d in enumerate(docs) if d.startswith("=== Document") and "Case note (internal)" in d.splitlines()[0]}
        assert not notes & {x["source_document"] for x in it["target"]["contacts"]}


def test_first_issue_has_no_connector_and_names_differ():
    # Review round 13 (b-code-r3train-0419, -1506): the first or only issue opened with
    # "On top of that" or "Also"; a handler shared the customer's surname.
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as C
    for i in range(300):
        rng = derive_rng(53, "issues", str(i))
        issues, _, _ = C._code_issues(rng, rng.choice(["US", "UK"]), rng.randint(1, 4))
        assert not issues[0]["sentence"].startswith(("On top of that", "Also,")), issues[0]["sentence"]
    for key, fn in C.GENERATORS.items():
        for i in range(60):
            it = fn(derive_rng(53, "t", key[1], str(i)))
            assert "I found out on" not in it["text"]


def test_us_files_use_us_conventions():
    # Review round 13: "Yours faithfully" from an NC address, "working days" and
    # "contact centre" at a US bank.
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as C
    seen = 0
    for key, fn in C.GENERATORS.items():
        for i in range(80):
            it = fn(derive_rng(67, "t", key[1], str(i)))
            if it["meta"].get("locale") != "US":
                continue
            seen += 1
            for phrase in ("Yours faithfully", "working days", "Contact centre", "usual timescale"):
                assert phrase not in it["text"], (key, phrase)
            # Day-month-name dates ("21 Feb 2026") are a UK form.
            assert not re.search(r"\b\d{1,2} (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) 20\d\d", it["text"]), key
    assert seen >= 20


# Review round 13 (b-code-r3train-1506, -1886, -0211, b-extract-r3train-1471, b-code-r3train-0419):
# remedies that do not fit the issue, a changed request that never says what changed, a card
# company running student loans, repeated handler notes, "Dear Mrs" to a man, "keep this letter"
# in an email and a reply that asks for a reference it never gives.
_MONEY_WORDS = re.compile(r"charg|\bfees?\b|interest|billed|debited|withdrew|took my payment|took the fee|refund|"
                          r"payment of|transaction|purchase|higher than|went out", re.I)
_REFUND_TEXTS = [t for r in ("refund", "reverse_charge", "waive_fees") for t in c._REMEDY_TEXT[r]]
_MALE = {"Arlo", "Bram", "Cyrus", "Elio", "Gus", "Hugo", "Ivo", "Luca", "Milo", "Otto", "Vik", "Yusuf"}
_FEMALE = {"Bea", "Cleo", "Esme", "Farah", "Hana", "Ines", "Lena", "Mara", "Nia", "Pia", "Rhea", "Tova", "Uma",
           "Xia", "Zora"}


def _items(n=150, seed=71):
    from fsi_data.common import derive_rng
    for key, fn in c.GENERATORS.items():
        for i in range(n):
            yield key, fn(derive_rng(seed, "t", key[1], str(i)))


def _first_contact(it):
    return split_documents(it["text"])[0]


def test_refund_asked_only_when_money_taken():
    for (pack, sub), it in _items():
        if pack == "b-code":
            words = " ".join(it["meta"]["issue_sentences"] + it["meta"]["issue_details"])
            first = _first_contact(it)
            if any(t in first for t in _REFUND_TEXTS):
                assert _MONEY_WORDS.search(words), (sub, words)
        else:
            t = it["target"]
            final = t["desired_outcome"]
            if final["value"] == "UNKNOWN":
                continue
            raised = [x["issue"] for x in t["issues"] if x["source_document"] <= final["source_document"]]
            fits = {r for iss in raised for r in c._REMEDY_FOR[iss]} | {"apology_compensation"}
            assert final["value"] in fits, (final, raised)


def test_changed_request_names_the_new_request():
    seen = 0
    for _, it in _items():
        for d in split_documents(it["text"]):
            if "Letter (scanned)" in d.splitlines()[0]:
                continue  # OCR noise may touch the wording
            for m in re.finditer(r"(changed what I am asking for|changing my request)[^\n]*", d):
                seen += 1
                assert "I now want" in m.group(0), m.group(0)
    assert seen >= 10


def test_firm_fits_the_products():
    seen = 0
    for (pack, sub), it in _items():
        if pack != "b-code":
            continue
        parents = {c._BY_CODE[x]["parent"] for x in it["target"]["code"]}
        # The firm, not a creditor listed in a debt relief program record (review round 20).
        if "Card Services" in it["text"].split("DEBT RELIEF PROGRAM RECORD")[0]:
            assert parents <= {"Credit card", "Prepaid card"}, parents
        if sub == "complaint_uk" and all("Insurance" in p for p in parents):
            seen += 1
            assert "Building Society" not in it["text"] and "Bank" not in it["text"], parents
    assert seen >= 10


def test_note_lines_not_repeated_within_a_file():
    fixed = ("Identity verified.", "Internal note, not customer facing.")
    for _, it in _items():
        lines = []
        for d in split_documents(it["text"]):
            head = d.splitlines()[0]
            if "Call note" in head or "Case note (internal)" in head:
                for ln in d.splitlines()[1:]:
                    ln = ln.strip().removeprefix("- ")
                    if ln and ln not in fixed and not ln.startswith(("CALL NOTE", "Customer states", "Case note added",
                                                                     "Complaint", "Account ending", "Customer says")):
                        lines.append(ln)
        assert len(lines) == len(set(lines)), [x for x in lines if lines.count(x) > 1]


def test_salutation_title_fits_the_first_name():
    for (pack, _), it in _items():
        if pack != "b-extract":
            continue
        first, last = it["target"]["complainant_name"]["value"].split(" ", 1)
        for title in re.findall(r"(?:Dear|caller:) (Mr|Ms|Mrs|Mx|Dr)\.? " + re.escape(last), it["text"]):
            assert (title == "Mr" and first in _MALE) or (title == "Ms" and first in _FEMALE), (title, first)


def test_holding_reply_wording_fits_channel_and_gives_reference():
    for (pack, _), it in _items():
        for d in split_documents(it["text"]):
            head = d.splitlines()[0]
            if "Email (outbound)" in head:
                assert "keep this letter" not in d and "enclosed a leaflet" not in d
            if pack == "b-extract" and ("Email (outbound)" in head or "Holding reply" in head):
                assert it["target"]["firm_reference"]["value"] in d


def test_follow_up_cites_the_date_of_the_complaint():
    # Reviewer H: "my complaint of <date>" cited the date of a later firm reply.
    import datetime as dt
    from fsi_data.common import fmt_date
    seen = 0
    for (pack, _), it in _items():
        if pack != "b-extract" or it["target"]["contacts"][0]["date"] == "UNKNOWN":
            continue
        d0 = dt.date.fromisoformat(it["target"]["contacts"][0]["date"])
        ok = {fmt_date(d0, st) for st in ("us", "uk", "long", "short")}
        for d in split_documents(it["text"])[1:]:
            if "Letter (scanned)" in d.splitlines()[0]:
                continue
            for m in re.finditer(r"about my complaint of ([^.\n]+)\.", d):
                seen += 1
                assert m.group(1) in ok, (m.group(1), d0)
    assert seen >= 10


_NOTE_WORDS = {
    "Asked the payments team for the transfer trace.": r"transfer|payment|sent|arriv|receiv|money|funds|remittance",
    "Requested statements for the last three months.": r"charg|statement|transaction|\bfees?\b|payment|purchase|"
                                                       r"interest|debit|balance|overdraft",
    "Requested the loan payment history from servicing.": r"loan|payment|repay|balance|interest|late|debit",
}


def test_product_note_lines_fit_the_issues():
    # Reviewer H: "Asked the payments team for the transfer trace" with no transfer in the file.
    for (pack, _), it in _items():
        if pack == "b-code":
            words = " ".join(it["meta"]["issue_sentences"] + it["meta"]["issue_details"])
        else:
            words = " ".join(x["evidence_quote"] for x in it["target"]["issues"])
        for line, pat in _NOTE_WORDS.items():
            if line in it["text"]:
                assert re.search(pat, words, re.I), (line, words)


def test_money_effects_follow_issues_that_took_money():
    # Reviewer H: "I had to cancel a planned trip" after a standing-order set-up problem.
    money_effects = set(c._EFFECTS) - set(c._EFFECTS_SERVICE)
    money_issues = {"unauthorized_transaction", "billing_error", "fees_charged", "account_closure"}
    seen = 0
    for (pack, _), it in _items(n=250):
        if pack != "b-extract":
            continue
        for k, d in enumerate(map(c._unquoted, split_documents(it["text"])), start=1):
            quotes = sorted((d.find(x["evidence_quote"]), n, x) for n, x in enumerate(it["target"]["issues"])
                            if x["source_document"] == k and x["evidence_quote"] in d)
            for m in re.finditer(r"Because of this I had to ([^.]+)\.", d):
                owner = [x for pos, _, x in quotes if pos < m.start()]
                if not owner or m.group(1) not in money_effects:
                    continue
                seen += 1
                iss = owner[-1]
                assert iss["issue"] in money_issues or (iss["issue"] == "servicing_delay" and iss["amount"] != "UNKNOWN"), \
                    (m.group(1), iss["evidence_quote"])
    # Review round 15 narrowed money effects (none on a card charge, none over small sums), so they are rarer.
    assert seen >= 3


def test_linking_lines_vary_across_files():
    # Review round 14 (reviewer L): "When I raised this, your staff said..." and "Because of
    # this I had to..." appeared in four of five complaint files.
    from fsi_data.common import derive_rng as _rng
    from fsi_data.round3 import complaint as C
    frames = {"When I raised this, your staff said": 0, "Because of this I had to": 0}
    n = 0
    for key in C.GENERATORS:
        for i in range(150):
            text = C.GENERATORS[key](_rng(41, *key, str(i)))["text"]
            n += 1
            for f in frames:
                frames[f] += f in text
    assert all(v < 0.25 * n for v in frames.values()), (frames, n)


def test_issue_combinations_never_contradict():
    # Review round 14 (reviewer L, b-code-r3train-0796): "I didn't apply for this card" beside
    # a promised limit, a mailer and an uncredited sign-up bonus.
    for fn in (c.gen_us, c.gen_uk):
        for i in range(400):
            it = fn(random.Random(31000 + i))
            per_product = {}
            for code, sent, det in zip(it["meta"]["codes_first_raised"], it["meta"]["issue_sentences"],
                                       it["meta"]["issue_details"]):
                per_product.setdefault(code.rsplit("-", 1)[0], []).append(sent + " " + det)
            for texts in per_product.values():
                for k, t in enumerate(texts):
                    assert not c._clashes(t, texts[:k]), (i, t, texts[:k])


def test_explain_decision_only_when_a_decision_exists():
    seen = 0
    for fn in (c.gen_us, c.gen_uk):
        for i in range(400):
            it = fn(random.Random(32000 + i))
            if "explain your decision to me in writing" not in it["text"] and \
                    "explanation of your decision" not in it["text"]:
                continue
            seen += 1
            words = " ".join(s + " " + d for s, d in zip(it["meta"]["issue_sentences"],
                                                         it["meta"]["issue_details"]))
            assert c._DECISION.search(words), (i, words)
    assert seen >= 5


def test_tenure_fits_the_firm_and_the_product():
    # Review round 14 (reviewer L, b-code-r3train-2067): "a loyal customer for 21 years" of a
    # debt relief firm that had just taken its enrolment fee.
    short = ("CFPB-DCM-", "CFPB-DC-", "CFPB-CR-", "CFPB-PL-")
    tenure = re.compile(r"loyal customer for \d+ years|several years|many years")
    seen = checked = 0
    for fn in (c.gen_us, c.gen_extract):
        for i in range(500):
            it = fn(random.Random(33000 + i))
            seen += bool(re.search(r"loyal customer for \d+ years", it["text"]))
            codes = it["target"].get("code", [])
            if codes and all(x.startswith(short) for x in codes):
                checked += 1
                assert not tenure.search(it["text"]), (i, codes, tenure.search(it["text"]).group(0))
    assert seen >= 5 and checked >= 20, (seen, checked)


def test_one_customer_phone_with_a_matching_area_code():
    # Review round 14 (reviewer L, b-code-r3val-0004): two numbers for one customer, neither
    # with an area code of the customer's state.
    from fsi_data.round3.packet import STATE_AREA_CODES
    seen = 0
    for fn in (c.gen_extract, c.gen_us):
        for i in range(400):
            it = fn(random.Random(34000 + i))
            if it["meta"]["locale"] != "US":
                continue
            own = set(re.findall(r"^(?:> ?)*(\(\d{3}\) 555-01\d\d)$", it["text"], re.M))
            if not own:
                continue
            seen += 1
            assert len(own) == 1, (i, own)
            area = next(iter(own))[1:4]
            states = {st for st, codes in STATE_AREA_CODES.items() if area in codes}
            addr = re.findall(r", ([A-Z]{2}) 000\d\d", it["text"])
            assert states, (i, own)
            if addr:
                assert set(addr) <= states, (i, own, addr)
    assert seen >= 20


def test_noticed_line_fits_the_issue():
    # Review round 14 (reviewer M): a credit file default "noticed when I checked my statement";
    # reviewer L: a scam victim who "first noticed the problem" in online banking.
    seen = 0
    for i in range(500):
        it = c.gen_extract(random.Random(35000 + i))
        first = it["target"]["issues"][0]["issue"]
        m = re.search(r"(first noticed the problem|saw that something was wrong) on [^\n]*?(when [^.]+)\.", it["text"])
        if first == "poor_service":
            assert not m, (i, m.group(0))
        if first == "credit_reporting_error" and m:
            seen += 1
            assert "statement" not in m.group(2) and "online banking" not in m.group(2), (i, m.group(0))
    for i in range(500):
        it = c.gen_us(random.Random(36000 + i))
        if any(w in it["meta"]["issue_sentences"][0].lower() for w in ("scam", "tricked")):
            assert "first noticed the problem" not in it["text"] and "saw that something was wrong" not in it["text"]
    assert seen >= 5


def test_changed_request_is_grammatical_and_fits():
    # Review round 14 (reviewer M): "I now want ..., not my credit file corrected".
    seen = 0
    for i in range(600):
        it = c.gen_extract(random.Random(37000 + i))
        for m in re.finditer(r"(?:rather than|Instead of) (asking [^,]+), I now want ([^.]+)\.", it["text"]):
            seen += 1
            assert not m.group(2).startswith("not "), m.group(0)
        assert ", not my " not in it["text"] and "not the calls" not in it["text"]
        rule = [e for e in it["target"]["consistency"] if e["rule"] == "latest_customer_statement_wins"]
        if rule:
            new = it["target"]["desired_outcome"]["value"]
            issues = {x["issue"] for x in it["target"]["issues"]}
            fits = {r for iss in issues for r in c._REMEDY_FOR[iss]} | {"apology_compensation"}
            assert new in fits, (i, new, issues)
    assert seen >= 20




def test_activity_extract_changes_no_gold(monkeypatch):
    # The activity extract lengthens the packet (token median below the 900 target in round 14)
    # without touching the target: same gold with and without it, and at most 5 documents.
    added = longer = 0
    for fn in (c.gen_extract, c.gen_us, c.gen_uk):
        for i in range(200):
            monkeypatch.setattr(c, "_ACTIVITY", False)
            a = fn(random.Random(38000 + i))
            monkeypatch.setattr(c, "_ACTIVITY", True)
            b = fn(random.Random(38000 + i))
            assert a["target"] == b["target"], i
            assert len(split_documents(b["text"])) <= 5
            if "Activity extract (internal)" in b["text"]:
                added += 1
                extra = len(b["text"]) - len(a["text"])
                # Prints run to the last message that raises a problem (review round 20), so up to
                # about three months of activity.
                assert 900 <= extra <= 4800, extra
                longer += extra
                tail = split_documents(b["text"])[-1]
                for x in b["target"].get("issues", []):
                    if x["amount"] != "UNKNOWN":
                        # Only the disputed row itself may carry an issue amount (review round 15).
                        for line in tail.splitlines():
                            if f"{float(x['amount']):,.2f}" in line:
                                # Case-blind: loan prints write "Interest charged" (seen after the round-17 draw shift).
                                assert any(w in line.lower() for w in ("card purchase", "card payment",
                                                                       "subscription renewal", "interest charged",
                                                                       " fee")), line
    assert added >= 300 and longer / added >= 1100, (added, longer / max(added, 1))


def test_activity_extract_holds_the_disputed_item_and_fits_the_product():
    # Review round 15 (b-extract-r3train-1834, -0153, -1943, -1676, -r3val-0243; b-code-r3train-0727):
    # every print stopped just before the event under review, and a saver showed card spend.
    shown = savers = packaged = 0
    for i in range(400):
        it = c.gen_extract(random.Random(39000 + i))
        docs = split_documents(it["text"])
        if "Activity extract (internal)" not in it["text"]:
            continue
        tail = docs[-1]
        for x in it["target"]["issues"]:
            if x["amount"] != "UNKNOWN" and x["issue"] in ("unauthorized_transaction", "billing_error", "fees_charged") \
                    and "Loan" not in tail and "PREMIUM" not in tail and "Payments platform" not in tail:
                quote = x["evidence_quote"]
                if any(k in quote for k in ("authorised the", "used my card", "payment of", "twice", "subscription",
                                            "interest of", "late fee", "overdraft fee", "foreign transaction fee",
                                            "returned payment fee")):
                    assert f"{float(x['amount']):,.2f}" in tail, (i, quote)
                    shown += 1
        body = "\n".join(docs[:-1])
        if "Saver account" in body or "Savings account" in body:
            savers += 1
            gold = [f"{float(x['amount']):,.2f}" for x in it["target"]["issues"] if x["amount"] != "UNKNOWN"]
            assert "Salary" not in tail, i
            # The only card lines on a savings print are the disputed ones.
            for line in tail.splitlines():
                if "Card purchase" in line or "Card payment" in line:
                    assert any(g in line for g in gold), (i, line)
        if "packaged bank account" in body:
            packaged += 1
            assert "Monthly account fee" in tail, i
    assert shown >= 20 and savers >= 5 and packaged >= 3, (shown, savers, packaged)


def test_chats_read_like_chats():
    # Review round 15 (b-code-r3train-1836, -1131): "I am writing about ..." typed into a live chat,
    # letter phrases, and "I understand. Please go on." three or four times word for word.
    chats = 0
    for (_, _), it in _items(n=200):
        for d in split_documents(it["text"]):
            if not d.startswith("Chat started") and "Chat started" not in d[:200]:
                continue
            chats += 1
            assert "I am writing" not in d and "Please reply in writing" not in d
            assert "before replying" not in d and "standard letter" not in d
            agent_lines = [ln.split("): ", 1)[1] for ln in d.splitlines()
                           if "): " in ln and not ln.split("): ", 1)[0].startswith("Customer")]
            assert len(agent_lines) == len(set(agent_lines)), agent_lines
    assert chats >= 30, chats


def test_letter_only_and_chase_lines_fit_the_message():
    for (_, _), it in _items(n=200):
        docs = split_documents(it["text"])
        first = c._unquoted(docs[0])
        assert "chase this" not in first and "rather than a standard letter" not in first
        for d in docs:
            if "Please reply in writing." in c._unquoted(d):
                assert "Letter (scanned)" in d[:120] or "Dear Sir" in d or "To whom" in d or "Complaints Department" in d


def test_said_lines_never_stack_on_one_call():
    # Review round 15 (0153, 1943): one call reported three ways.
    for (_, _), it in _items(n=200):
        for d in split_documents(it["text"])[:1]:
            hits = [s for s in c._SAID if s in d or s.replace("working days", "business days") in d]
            assert len(hits) <= 2, hits


def test_remedy_fits_a_claim_or_closure_the_customer_describes():
    # Review round 15 (1131: can't make a claim -> "claim reconsidered"; 0727: closed by the customer -> reopen).
    assert "reconsider_claim" not in c._remedies_fitting({"clause": "I can't make a claim through the app"})
    assert "fix_servicing" in c._remedies_fitting({"clause": "I can't make a claim through the app"})
    assert "reconsider_claim" in c._remedies_fitting({"clause": "they denied my claim"})
    assert "reopen_account" not in c._remedies_fitting(
        {"clause": "the bank reported me for an account I closed in good standing"})
    assert "reopen_account" in c._remedies_fitting({"clause": "they closed my account without warning"})


def test_effects_follow_the_issue():
    assert not c._effect_fits("borrow money from a friend", {"issue": "unauthorized_transaction", "amount": 900.0,
                                                             "sentence": "x"}, "card")
    assert not c._effect_fits("cancel a planned trip", {"issue": "billing_error", "amount": 171.5,
                                                        "sentence": "I was charged for a subscription"}, "account")
    assert not c._effect_fits("ask a relative to help me with the paperwork",
                              {"issue": "credit_reporting_error", "amount": None,
                               "sentence": "You reported my account as in default"}, "loan")
    assert c._effect_fits("borrow money from a friend", {"issue": "unauthorized_transaction", "amount": 900.0,
                                                         "sentence": "x"}, "account")


def test_loan_prints_charge_falling_interest_and_card_prints_sign_by_amount_owed():
    # Review round 15 (1943): the same interest every month on a falling balance.
    loans = cards = 0
    for i in range(400):
        it = c.gen_extract(random.Random(41000 + i))
        if "Activity extract (internal)" not in it["text"]:
            continue
        tail = split_documents(it["text"])[-1]
        if "LOAN PAYMENT HISTORY" in tail:
            loans += 1
            interest = [float(ln.split()[-2].replace(",", "")) for ln in tail.splitlines() if "Interest charged" in ln]
            assert len(interest) >= 6 and interest[-1] < interest[0], interest
        if "CARD ACCOUNT ACTIVITY" in tail:
            cards += 1
            for ln in tail.splitlines():
                if "Payment received" in ln:
                    assert float(ln.split()[-2].replace(",", "")) < 0, ln
                if "Card purchase" in ln:
                    assert float(ln.split()[-2].replace(",", "")) > 0, ln
    assert loans >= 5 and cards >= 20, (loans, cards)


def test_code_charge_complaints_show_the_charge():
    # Review round 15 (b-code-r3train-0727): an identity service charge complained of, absent from the print.
    shown = 0
    for (pack, _), it in _items(n=300):
        if pack != "b-code" or "Activity extract (internal)" not in it["text"]:
            continue
        sentences = " ".join(it["meta"]["issue_sentences"] + it["meta"]["issue_details"])
        if re.search(r"identity (theft )?(protection|service)", sentences, re.I) and \
                re.search(r"charg|\bfees?\b", sentences, re.I):
            tail = split_documents(it["text"])[-1]
            if "ACCOUNT ACTIVITY" in tail:
                assert "Identity protection service fee" in tail
                shown += 1
    rng = random.Random(5)
    row = c._code_charge_row(rng, {"sentence": "The bank charges me for an identity service I didn't want.",
                                   "clause": "the bank charges me for an identity service I didn't want"},
                             "account", "US", c._BASE)
    assert row and row[1] == "Identity protection service fee" and row[2] < 0


def test_debt_relief_complaints_never_name_credit_repair():
    # Review round 15 (b-code-r3train-1836): a debt settlement complaint called the product a "credit repair service".
    seen = 0
    for i in range(400):
        it = c.gen_us(random.Random(9000 + i))
        if any(code.startswith("CFPB-DCM") for code in it["target"]["code"]):
            seen += 1
            assert "credit repair" not in it["text"].lower()
    assert seen >= 2, seen


def test_prints_fit_mortgages_and_prepaid_cards():
    # Review round 16: a "home loan" printed as a $6,000 instalment loan with no escrow (0389, 1419);
    # "never missed a repayment" beside a foreclosure (1419); a prepaid card printed as a credit card (1987).
    mortgages = 0
    for (pack, sub), it in _items(n=300, seed=83):
        text = it["text"]
        if "prepaid" in text.lower() and sub == "complaint_us" and "Activity extract (internal)" in text:
            # Review round 20: a prepaid print shows loads and the available balance, never an amount owed.
            block = text.split("PREPAID CARD ACTIVITY", 1)[1]
            assert "available balance" in block and "Payment received" not in block
            bals = [float(m.replace(",", "")) for m in re.findall(r"\s(-?[\d,]+\.\d{2})\s*$", block, re.M)]
            assert bals and min(bals) >= 0
        if _re_foreclose.search(text):
            assert "never missed a repayment" not in text
        if "(incl. escrow)" in text:
            mortgages += 1
            block = text.split("LOAN PAYMENT HISTORY", 1)[1]
            bals = [float(m.replace(",", "")) for m in re.findall(r"\s([\d,]+\.\d{2})\s*$", block, re.M)]
            assert bals and min(bals) > 50000, bals[:3]
        if sub == "complaint_us" and "LOAN PAYMENT HISTORY" in text:
            assert "direct debit" not in text.split("LOAN PAYMENT HISTORY", 1)[1]
    assert mortgages >= 3, mortgages


_re_foreclose = re.compile(r"foreclos", re.I)


# Review round 16 (b-code-r3train-0389, -1419, -1987, -2031, -0847): UK wording in US files, a main
# reason that repeated the first issue as a broken slot fill, stock customer sentences shared by
# many files, and one name in two roles.
_UK_WORDS = re.compile(r"\b(rang|rung|sorted|adviser|advisers|helpline|direct debit|current account|cheques?|"
                       r"postcode|fortnight|whilst|apologis\w*|organis\w*|recognis\w*|realis\w*|colour\w*|"
                       r"favour\w*|centre|enquiry|enquiries|neighbour|repayments?|programme|licence|"
                       r"behaviour|travelling|cancelled)\b", re.I)


def test_us_files_have_no_uk_wording():
    from fsi_data.common import derive_rng
    seen = 0
    for key, fn in c.GENERATORS.items():
        for i in range(120):
            it = fn(derive_rng(83, "t", key[1], str(i)))
            if it["meta"]["locale"] != "US":
                continue
            seen += 1
            m = _UK_WORDS.search(it["text"])
            assert not m, (key, i, it["text"][max(0, m.start() - 60):m.end() + 30])
    assert seen >= 100


def test_main_reason_marks_the_issue_without_repeating_it():
    from fsi_data.common import derive_rng
    seen = 0
    for key, fn in c.GENERATORS.items():
        if key[1] == "complaint":
            continue
        for i in range(150):
            it = fn(derive_rng(89, "t", key[1], str(i)))
            assert "The main reason for my complaint is that" not in it["text"]
            if not it["meta"]["primary_stated"]:
                continue
            p = it["meta"]["primary_index"] if key[1] == "complaint_uk" else None
            for line in it["text"].splitlines():
                for marker in c._MAIN_REASON:
                    if marker in line:
                        seen += 1
                        # The marker follows the issue it names, in the same message.
                        if p is not None:
                            before = it["text"][:it["text"].index(marker)]
                            prev = [s for s in it["meta"]["issue_sentences"] + it["meta"]["issue_details"]
                                    if s and s in before]
                            assert prev, (key, i)
    assert seen > 50


def _customer_sentences(it):
    docs = split_documents(it["text"])
    out = set()
    for d, kd in zip(docs, it["meta"]["doc_kinds"]):
        if kd not in c._CUSTOMER_KINDS:
            continue
        for s in re.split(r"(?<=[.!?])\s+|\n", d):
            s = s.strip()
            if len(s.split()) >= 8 and not s.startswith(">"):
                out.add(s)
    return out


def test_stock_customer_sentences_vary_across_files():
    from collections import Counter
    from fsi_data.common import derive_rng
    remedies = {t for ts in c._REMEDY_TEXT.values() for t in ts} | {t for ts in c._REMEDY_TEXT_CODE.values() for t in ts}
    counts, n = Counter(), 0
    for key, fn in c.GENERATORS.items():
        for i in range(100):
            it = fn(derive_rng(97, "t", key[1], str(i)))
            n += 1
            counts.update(s for s in _customer_sentences(it) if not any(r in s for r in remedies))
    worst = counts.most_common(3)
    assert worst[0][1] <= 0.10 * n, worst


def test_one_name_per_role_in_a_file():
    from fsi_data.common import derive_rng
    for key, fn in c.GENERATORS.items():
        for i in range(120):
            it = fn(derive_rng(101, "t", key[1], str(i)))
            text = it["text"]
            m = re.search(r"by ([A-Z][a-z]+) ([A-Z][a-z]+) \(complaints handler\)", text)
            chat = re.search(r"^([A-Z][a-z]+) \([^)]*\): ", text, re.M)
            sign = it["target"].get("complainant_name", {}).get("value") if key[1] == "complaint" else None
            if m and sign:
                first, last = sign.split()[0], sign.split()[-1]
                assert m.group(1) != first and m.group(2) != last, (key, i, sign, m.group(0))
            if chat and m:
                assert chat.group(1) != m.group(1), (key, i)


def test_issue_states_cohere_within_a_product():
    """Review round 17: a declined application beside a closed account and a broken app; income
    share wording on a federal loan; a settlement offer beside a refused claim."""
    from fsi_data.common import derive_rng
    for mode, fn in (("us", c.gen_us), ("uk", c.gen_uk)):
        for i in range(250):
            issues, product, _ = c._code_issues(derive_rng(131, "coh", mode, str(i)), mode.upper(), 4)
            by_parent = {}
            for iss in issues:
                by_parent.setdefault(iss["parent"], []).append(iss["clause"])
            for clauses in by_parent.values():
                for n, a in enumerate(clauses):
                    assert not c._clashes(a, clauses[:n] + clauses[n + 1:]), (mode, i, clauses)
            codes = {iss["code"] for iss in issues}
            if "CFPB-SL-008" in codes:
                assert product == "income share agreement", (i, product)
            if product == "federal student loan":
                assert not codes & c._SL_PRIVATE, (i, codes)


def test_contradictory_pairs_never_in_one_file():
    from fsi_data.common import derive_rng
    pairs = [(r"application was declined", r"closed my account|kept my balance|send money|log in"),
             (r"closed my account|account is terminated", r"send money|top up|balance won't load"),
             (r"income share", r"federal|servicer|forgiv|deferment"),
             (r"federal student loan", r"ran my credit|checked my credit|cosigner"),
             (r"refused my claim|rejected my \w+ claim", r"offer won't|paid for part")]
    for fn in (c.gen_us, c.gen_uk):
        for i in range(200):
            text = fn(derive_rng(137, "pair", str(i)))["text"]
            for a, b in pairs:
                assert not (re.search(a, text, re.I) and re.search(b, text, re.I)), (i, a, b)


def test_stock_service_lines_vary():
    from fsi_data.common import derive_rng
    stock = ["sorted within five working days", "resolved within five business days", "most of a day on the phone",
             "upset during the call"]
    n, hits = 0, {s: 0 for s in stock}
    for fn in (c.gen_us, c.gen_uk, c.gen_extract):
        for i in range(100):
            text = fn(derive_rng(139, "stock", str(i)))["text"]
            n += 1
            for s in stock:
                hits[s] += s in text
    assert all(v <= 0.06 * n for v in hits.values()), hits


def test_firm_documents_on_business_days():
    # review round 19 (b-code reviewer AE): holding replies, outbound calls, case notes and prints
    # on weekends or bank holidays; an outbound note saying the customer had to call again
    import datetime as dt
    from fsi_data.common import derive_rng, is_business_day
    for fn in (c.gen_us, c.gen_uk, c.gen_extract):
        for i in range(150):
            item = fn(derive_rng(191, "firm_days", str(i)))
            loc = item["meta"]["locale"]
            for ct in item["target"].get("contacts", []):
                if ct["party"] == "firm" and ct["date"] != "UNKNOWN":
                    assert is_business_day(dt.date.fromisoformat(ct["date"]), loc), (i, ct)
            for doc in split_documents(item["text"]):
                assert not ("CALL NOTE | outbound" in doc and "having to call again" in doc), i
            m = re.search(r"Printed: (\d\d)/(\d\d)/(\d{4}) by", item["text"])
            if m:
                a, b, y = (int(x) for x in m.groups())
                printed = dt.date(y, a, b) if loc == "US" else dt.date(y, b, a)
                assert is_business_day(printed, loc), (i, printed)


def test_released_payment_only_with_a_held_payment():
    # review round 19 (b-code-r3train-1162): a balance transfer promo is not a held payment
    assert "release_payment" not in c._remedies_fitting(
        {"clause": "they didn't honor the balance transfer promo", "detail": None})
    assert "release_payment" in c._remedies_fitting({"clause": "my transfer is still pending", "detail": None})


def test_store_card_story_and_print():
    # review round 19: a store card shopped at pharmacies and fuel, with a balance transfer promo
    from fsi_data.common import derive_rng
    seen = 0
    for i in range(1500):
        item = c.gen_us(derive_rng(192, "store", str(i)))
        text = item["text"]
        if "store credit card" not in text or "CARD ACCOUNT ACTIVITY" not in text:
            continue
        seen += 1
        print_ = text[text.index("CARD ACCOUNT ACTIVITY"):]
        assert not re.search(r"Pharmacy|Fuel|Grocer|Fresh Market|Bakery|Diner|Pet ", print_), i
    assert seen > 0
    out, product, _ = c._fit_product([{"parent": "Credit card", "clause": "the sign-up bonus was never credited",
                                       "detail": None}], "store credit card", "Credit card")
    assert product == "credit card"


def test_vehicle_lease_and_loan_stories_do_not_mix():
    # review round 19 (b-code-r3train-0269): an auto lease with a loan account, a paid-off auto loan,
    # a dealer rate change and a denied preapproval
    assert c._fit_product([{"parent": "Vehicle loan or lease", "clause": "they charged huge fees when I returned the lease",
                            "detail": "the dealer changed my interest rate after I signed"}],
                          "auto lease", "Vehicle loan or lease") is None
    _, product, _ = c._fit_product([{"parent": "Vehicle loan or lease", "clause": "I was denied even though I was preapproved",
                                     "detail": None}], "auto lease", "Vehicle loan or lease")
    assert product == "auto loan"
    from fsi_data.common import derive_rng
    for i in range(1500):
        text = c.gen_us(derive_rng(193, "lease", str(i)))["text"]
        if "auto lease" in text:
            assert "loan account" not in text and "paid off auto loan" not in text and "preapprov" not in text, i


def test_us_collection_files_carry_the_collector_summary():
    """Review round 19: US debt collection files were the shortest, with no account record. The
    collector's summary names no call or credit report, never follows a garnishment, and lists
    no letter when the customer disputes a letter or notice."""
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    fn = c.GENERATORS[("b-code", "complaint_us")]
    seen = 0
    for i in range(500):
        it = fn(derive_rng(197, "collector", str(i)))
        kinds = it["meta"]["doc_kinds"]
        if "collection_summary" not in kinds:
            continue
        seen += 1
        assert len(kinds) <= 5 and it["meta"]["gold_class"] == "CFPB-DC"
        before, summary = it["text"].split("Collection account summary (internal)", 1)
        assert not c._NO_SUMMARY.search(before)
        assert not _re.search(r"\bcall(ed|s)?\b|credit report|bureau", summary.split("\n\nCalls and messages")[0], _re.I)
        if c._NO_LETTERS.search(before):
            assert "mailed" not in summary
        if _re.search(r"years ago", before):
            paid = _re.search(r"Last payment to client: (\d\d)/(\d\d)/(\d{4})", summary)
            printed = _re.search(r"Printed: \d\d/\d\d/(\d{4})", summary)
            assert int(printed.group(1)) - int(paid.group(3)) >= 2, summary[:400]
        owed = _re.search(r"Amount owed on itemization date +([\d,]+\.\d\d)", summary).group(1)
        assert _re.search(r"Current amount of the debt +" + _re.escape(owed), summary)
    assert seen > 15


def test_one_cue_per_code_and_one_impact_line():
    """Review round 20 (draw 10): a second cue of the same code told a different story; impact lines
    were stacked; a customer who lost their job took time off work; prints ended before the problem."""
    import datetime as _dt
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    impact = _re.compile(r"^(Because of this|As a result|It meant) I had to|^I ended up having to")
    for key in (("b-code", "complaint_us"), ("b-code", "complaint_uk"), ("b-extract", "complaint")):
        fn = c.GENERATORS[key]
        for i in range(150):
            it = fn(derive_rng(203, key[1], str(i)))
            assert not any(it["meta"].get("issue_details") or [])
            lines = {ln.strip() for ln in it["text"].split("\n") if not ln.lstrip().startswith(">")}
            said = [s for ln in lines for s in _re.split(r"(?<=\.) ", ln) if impact.search(s)]
            assert len(said) <= 1, said
            if c._JOBLESS.search(it["text"]):
                assert not any(c._AT_WORK.search(s) for s in said), said
            assert not c.check(*key, it)
    # Recurring rows run to the end of a long print, and the print starts before the event.
    rng = derive_rng(203, "print")
    home = {"city": "Sampleton", "state": "OH"}
    ev = _dt.date(2026, 3, 2)
    doc = c._activity_extract(rng, "US", "account", home, ev, _dt.date(2026, 5, 20), set(), "checking account", [],
                              _dt.date(2026, 5, 12))
    body = doc.body
    period = _re.search(r"Period: (\d\d)/(\d\d)/(\d{4}) to (\d\d)/(\d\d)/(\d{4})", body)
    start = _dt.date(int(period.group(3)), int(period.group(1)), int(period.group(2)))
    end = _dt.date(int(period.group(6)), int(period.group(4)), int(period.group(5)))
    assert start <= ev - _dt.timedelta(days=10) and end >= _dt.date(2026, 5, 12)
    assert body.count("Salary - Westbrook Logistics payroll") >= (end - start).days // 28


def test_debt_relief_files_carry_the_program_record():
    """Review round 20: US debt relief files had no account record. The program record shows no
    settled debt, and fees, extra drafts and a cancellation only when the customer raises them."""
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    fn = c.GENERATORS[("b-code", "complaint_us")]
    seen = 0
    for i in range(400):
        it = fn(derive_rng(229, "dcm", str(i)))
        if "program_record" not in it["meta"]["doc_kinds"]:
            continue
        seen += 1
        assert it["meta"]["gold_class"] == "CFPB-DCM" and len(it["meta"]["doc_kinds"]) <= 5
        before, rec = it["text"].split("DEBT RELIEF PROGRAM RECORD", 1)
        assert "Settled " not in rec.replace("Not settled", "")
        if "Program fee" in rec:
            assert _re.search(r"charged me before|fees were much higher", before, _re.I)
        if "enrollment fee" in rec:
            assert _re.search(r"enrollment fee", before, _re.I)
        if "Cancelled by client" in rec:
            assert _re.search(r"after I canceled", before, _re.I)
        bal = 0.0
        for m in _re.finditer(r"^\d\d/\d\d/\d{4} +.+? +(-?[\d,]+\.\d\d) +(-?[\d,]+\.\d\d)$", rec, _re.M):
            bal = round(bal + float(m.group(1).replace(",", "")), 2)
            assert bal == float(m.group(2).replace(",", ""))
        assert not c.check("b-code", "complaint_us", it)
    assert seen > 15


def test_overdraft_prints_and_savings_products():
    """Review round 21 (draw 11): overdraft complaints beside accounts in credit and a flat UK unarranged
    fee; a card payment posted twice on a savings account; "pending for hours" beside an older call."""
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    od = 0
    for key in (("b-code", "complaint_uk"), ("b-code", "complaint_us")):
        fn = c.GENERATORS[key]
        for i in range(300):
            it = fn(derive_rng(257, key[1], str(i)))
            text = it["text"]
            assert "Unarranged overdraft fee" not in text
            assert "pending for hours" not in " ".join(it["meta"]["issue_sentences"]).lower()
            words = " ".join(it["meta"]["issue_sentences"])
            if _re.search(r"savings account", text.split("=== Document 2")[0]) and key[1] == "complaint_us":
                assert not c._NOT_SAVINGS.search(words), words
            if any(x.startswith("FCA-OD") for x in it["target"]["code"]) and "ACCOUNT ACTIVITY" in text:
                od += 1
                block = text.split("ACCOUNT ACTIVITY", 1)[1]
                bals = [float(m.replace(",", "")) for m in _re.findall(r"\s(-?[\d,]+\.\d{2})\s*$", block, _re.M)]
                assert bals and min(bals) < 0
                assert block.count("Overdraft interest") <= 1
            assert not c.check(*key, it)
    assert od >= 5


def test_fixed_fees_monthly_bills_and_program_balance():
    """Review round 22 (draw 12): a packaged fee of 22.07 then 16.41; debits drifting with no weekend;
    a debt relief account overdrawn to pay a fee; a UK vulnerability note in a US case file."""
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    for key in (("b-code", "complaint_uk"), ("b-code", "complaint_us"), ("b-extract", "complaint")):
        for i in range(200):
            it = c.GENERATORS[key](derive_rng(277, key[1], str(i)))
            text = it["text"]
            assert len(set(_re.findall(r"Monthly account fee\s+(-[\d.]+)", text))) <= 1
            if key[1] == "complaint_us":
                assert "Vulnerability check" not in text
            if "DEBT RELIEF PROGRAM RECORD" in text:
                rec = text.split("DEBT RELIEF PROGRAM RECORD", 1)[1]
                assert not _re.search(r"\s-[\d,]+\.\d\d\s*$", rec, _re.M)
            for name in ("DD Northline Mobile", "SO Rent - Oakridge Lettings", "ACH Bluewater Utilities"):
                days = [int(m.group(1)) for m in _re.finditer(r"^(\d\d)/\d\d/\d{4}\s+" + _re.escape(name), text, _re.M)]
                days += [int(m.group(1)) for m in _re.finditer(r"^\d\d/(\d\d)/\d{4}\s+" + _re.escape(name), text, _re.M)
                         if key[1] == "complaint_us"]
                # one day of the month, moved at most 3 days by a weekend or holiday
                if len(days) > 1 and key[1] != "complaint_us":
                    assert max(days) - min(days) <= 3 or min(days) <= 3, (name, days)
            assert not c.check(*key, it)


def test_closed_account_print_stops_at_the_closure():
    """Review round 22 (b-extract 0127): card purchases printed after the bank closed the account."""
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    seen = 0
    for i in range(400):
        it = c.GENERATORS[("b-extract", "complaint")](derive_rng(283, "closed", str(i)))
        quotes = [x["evidence_quote"] for x in it["target"]["issues"] if x["issue"] == "account_closure"]
        text = it["text"]
        m = _re.search(r"closed on (\d\d)/(\d\d)/(\d{4})", quotes[0]) if quotes else None
        if not m or "ACCOUNT ACTIVITY" not in text:
            continue
        seen += 1
        us = _re.search(r"Currency: USD", text) is not None
        closed = (int(m.group(3)), int(m.group(1)), int(m.group(2))) if us else (int(m.group(3)), int(m.group(2)), int(m.group(1)))
        for d in _re.findall(r"^(\d\d/\d\d/\d{4}) ", text.split("ACCOUNT ACTIVITY", 1)[1], _re.M):
            a, b, y = (int(x) for x in d.split("/"))
            assert ((y, a, b) if us else (y, b, a)) <= closed, (d, quotes[0])
    assert seen >= 3


def test_prints_show_the_item_and_letters_are_logged_first():
    """Review round 22 (draw 12): card protection at 59.09 a month (2192); a "system error" said of a
    mis-sale (2192); no wire or FX debit for an exchange-rate complaint (1780); a company's debits not
    on the print (0275); a chaser dated before the post room logged the letter (0849, 0275)."""
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    wires = debits = cpi = 0
    for key in (("b-code", "complaint_uk"), ("b-code", "complaint_us")):
        for i in range(300):
            it = c.GENERATORS[key](derive_rng(293, key[1], str(i)))
            text = it["text"]
            if "card protection" in text.lower() and "PREMIUM COLLECTION HISTORY" in text:
                cpi += 1
                for v in _re.findall(r"Monthly premium collected - direct debit\s+([\d.]+)", text):
                    assert 2.5 <= float(v) <= 4.9, v
                if "FCA-CPI-01" in it["target"]["code"] and len(it["target"]["code"]) == 1:
                    assert "system error" not in text
            if _re.search(r"exchange rate|wire", text, _re.I) and "ACCOUNT ACTIVITY" in text \
                    and any(x.startswith("CFPB-MT") for x in it["target"]["code"]):
                wires += 1
                assert _re.search(r"International (wire|payment) to .+\(", text), i
            if _re.search(r"keeps debiting|automatic withdrawal", text) and "ACCOUNT ACTIVITY" in text:
                debits += 1
                assert _re.search(r"^\S+\s+ACH .+ (membership|payment)\s", text, _re.M)
            assert not c.check(*key, it)
    assert cpi >= 1 and wires >= 3 and debits >= 3, (cpi, wires, debits)


def test_report_stories_do_not_name_the_salary_account():
    """Review round 22 (b-code 0849): two report stories on an open checking account the salary goes into."""
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    seen = 0
    for i in range(500):
        it = c.GENERATORS[("b-code", "complaint_us")](derive_rng(307, "other", str(i)))  # about 1 in 250 files
        codes = it["target"]["code"]
        if codes and all(x in ("CFPB-CSA-006", "CFPB-CSA-008") for x in codes):
            seen += 1
            assert "salary" not in it["text"].lower() or "Salary - " in it["text"]
        assert not c.check("b-code", "complaint_us", it)
    assert seen >= 2, seen


def test_extraction_files_carry_no_uncoded_service_failure():
    """Review round 22 (b-extract 0127, debatable gold): a broken callback and "call after call" with no
    poor_service issue in the gold."""
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import complaint as c
    for i in range(300):
        it = c.GENERATORS[("b-extract", "complaint")](derive_rng(311, "service", str(i)))
        if not any(x["issue"] == "poor_service" for x in it["target"]["issues"]):
            assert not _re.search(r"call after call|nobody rang me as promised|would call me back the same day",
                                  it["text"], _re.I), i
        assert not c.check("b-extract", "complaint", it)


# F528: committed b-code-r3val-0269 (generator 1.7.6), trimmed to its first two documents: the
# product line was left out, so nothing in the packet names credit reporting, yet the gold is CFPB-CR-001.
_BCODE_0269 = """=== Document 1 of 2: Email, January 20, 2026, Complaints mailbox ===
From: Arlo Trialby <arlo.trialby@example.com>
To: complaints@exampleford.example.com
Date: January 20, 2026
Subject: Complaint about my account

My old address is still on my file. When I raised this, your staff said I would need to put my complaint in writing. Because of this I had to leave work early twice to deal with this.

I am asking for an apology and a payment for the time this has cost me.

Thanks,
Arlo Trialby
(612) 555-0166

=== Document 2 of 2: Email, January 29, 2026, Complaints mailbox ===
From: Arlo Trialby <arlo.trialby@example.com>
To: complaints@exampleford.example.com
Date: 01/29/2026
Subject: Complaint - still waiting

I have had no proper answer since January 20, 2026, so I am writing again.

Best,
Arlo Trialby
"""
_BCODE_0269_META = {"workflow": "3C", "locale": "US", "noise_ops": ["tone"], "layout": "email",
                    "doc_kinds": ["email", "follow_up"], "issue_count": 1, "gold_class": "CFPB-CR",
                    "issue_sentences": ["My old address is still on my file."], "issue_details": [""],
                    "primary_stated": False, "primary_index": 0, "codes_first_raised": ["CFPB-CR-001"]}


def test_code_files_always_state_the_product_family():
    """F528 (b-code val 0269): a coding file never leaves out the product, so its code's product family
    is stated in the packet; check() rejects the committed 1.7.6 packet that left it out."""
    from fsi_data.common import derive_rng
    item = {"text": _BCODE_0269, "target": {"code": ["CFPB-CR-001"]}, "meta": _BCODE_0269_META}
    assert any("product family of CFPB-CR-001 not stated" in p for p in c.check("b-code", "complaint_us", item))
    fixed = dict(item, text=_BCODE_0269.replace("My old address", "I am writing about my credit report.\n\nMy old address"))
    assert c.check("b-code", "complaint_us", fixed) == []
    for sub in ("complaint_us", "complaint_uk"):
        for i in range(400):
            it = c.GENERATORS[("b-code", sub)](derive_rng(331, "family", sub, str(i)))
            assert c.check("b-code", sub, it) == [], (sub, i, c.check("b-code", sub, it))


def test_subject_naming_the_product_is_extracted():
    """F527 (b-extract val 0269, train 0151, 1818, 2100): the body leaves the product out, but the first
    email's subject says "Problem with my <product>", so the product is that value from document 1."""
    from fsi_data.common import derive_rng
    from fsi_data.round3.packet import split_documents as _split
    named, unknown, subject_item = 0, 0, None
    for i in range(3000):
        it = c.GENERATORS[("b-extract", "complaint")](derive_rng(337, "subject", str(i)))
        first = _split(it["text"])[0]
        prod = it["target"]["product"]
        if "Subject: Problem with my " in first:
            named += 1
            subject_item = subject_item or it
            assert prod["source_document"] == 1 and f"Subject: Problem with my {prod['value']}" in first, i
        if prod["value"] == "UNKNOWN":
            unknown += 1
            assert "Problem with my " not in it["text"], i
        assert c.check("b-extract", "complaint", it) == [], (i, c.check("b-extract", "complaint", it))
    assert named > 50 and unknown > 20, (named, unknown)
    # check() rejects an UNKNOWN product beside a subject that names it (the committed 1.7.6 defect).
    bad = dict(subject_item, target=dict(subject_item["target"], product={"value": "UNKNOWN", "source_document": None}))
    assert "product: UNKNOWN but a document states it" in c.check("b-extract", "complaint", bad)
