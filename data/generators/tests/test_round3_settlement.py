"""Generator 1.0 settlement packets: determinism, schema validity and gold checks."""
import json
import re

from jsonschema import Draft202012Validator

from fsi_data.common import SCHEMA_DIR, derive_rng
from fsi_data.round3 import settlement as S
from fsi_data.round3.build import grounding_problems
from fsi_data.round3.packet import split_documents


def _items(key, n=200, seed=11):
    fn = S.GENERATORS[key]
    return [fn(derive_rng(seed, "t", key[1], str(i))) for i in range(n)]


def _schema(pack, sub):
    return Draft202012Validator(json.loads((SCHEMA_DIR / "round3" / f"{pack}.{sub}.schema.json").read_text(encoding="utf-8")))


def test_deterministic_by_seed():
    for key, fn in S.GENERATORS.items():
        a = fn(derive_rng(3, "d", key[1]))
        b = fn(derive_rng(3, "d", key[1]))
        assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)


def test_schema_and_checks_clean():
    for key in S.GENERATORS:
        v = _schema(*key)
        for it in _items(key):
            assert not list(v.iter_errors(it["target"])), key
            assert S.check(key[0], key[1], it) == [], S.check(key[0], key[1], it)
            assert grounding_problems(it["target"], it["text"]) == []


def test_extract_structure():
    items = _items(("a-extract", "settlement"), 300)
    partial = sum(any(e["status"] == "partially_settled" for e in it["target"]["status_timeline"]) for it in items)
    assert 0.15 <= partial / 300 <= 0.35
    for it in items:
        docs = split_documents(it["text"])
        assert 3 <= len(docs) <= 12
        tl = it["target"]["status_timeline"]
        assert [e["timestamp"] for e in tl] == sorted(e["timestamp"] for e in tl)
        # rules outputs never appear in the extractor target
        assert not any(k in json.dumps(it["target"]) for k in ("deadline", "regulation", "timely"))
        # a duplicate advice never enters the timeline
        dup = it["meta"].get("duplicate_document")
        assert dup is None or all(e["source_document"] != dup for e in tl)


def test_resend_conflicts_name_the_live_summary():
    for it in _items(("a-extract", "settlement"), 300):
        tgt = it["target"]
        for c in tgt["consistency"]:
            assert c["authoritative_document"] == tgt["instruction_reference"]["source_document"]
            assert len(c["documents"]) >= 2


def test_code_multi_label_share():
    items = _items(("a-code", "settlement_break"), 300)
    multi = sum(len(it["target"]["code"]) > 1 for it in items) / 300
    assert 0.2 <= multi <= 0.4
    assert len({c for it in items for c in it["target"]["code"]}) >= 40


def test_reasons_fit_the_instruction_side():
    for key in S.GENERATORS:
        for it in _items(key, 200, seed=29):
            st = it["meta"]["stype"]
            text = it["text"]
            if st in ("DFP", "RFP"):
                assert "//MONY" not in text and "//CMON" not in text and "<Cd>MONY<" not in text
                assert "FUNDS" not in text
            if st in ("RVP", "RFP"):
                assert "//LACK" not in text and "<Cd>LACK<" not in text
            if st != "DVP":
                assert "//CMON" not in text and "<Cd>CMON<" not in text
            if key[1] == "settlement_break":
                assert all(S.code_fits(c, {"stype": st, "bond": it["meta"].get("bond", True)}) or c == "SBR-TDM-05"
                           for c in it["target"]["code"])


def test_redelivered_advice_is_received_later():
    for it in _items(("a-extract", "settlement"), 300, seed=31):
        dup = it["meta"].get("duplicate_document")
        if dup:
            docs = split_documents(it["text"])
            assert docs[dup - 1] != docs[it["meta"]["duplicate_of_document"] - 1]
            assert "re-delivered" in docs[dup - 1].split("\n", 1)[0]


def test_pre_match_breaks_never_follow_acceptance_or_match():
    # Review round 12 (a-code-r3train-1071, -2041): "security not on agent static" or
    # "no SSI held" after AckdAccptd or MACH contradicts the lifecycle.
    seen = 0
    for it in _items(("a-code", "settlement_break"), 600, seed=37):
        if not set(it["target"]["code"]) & S.PRE_MATCH:
            continue
        seen += 1
        for marker in ("//PACK", "//MACH", "<Cd>AckdAccptd<", "<Cd>Mtchd<", "AckdAccptd", "Mtchd"):
            assert marker not in it["text"], (it["target"]["code"], marker)
    assert seen >= 10


def test_cancellations_are_ours():
    for key in S.GENERATORS:
        for it in _items(key, 200, seed=41):
            assert "CANS" not in it["text"]


def _advice_states(text):
    """(instruction ref, status, sorted reason codes) per status advice, in document order."""
    import re
    out = []
    for doc in split_documents(text):
        body = doc
        ref = re.search(r":20C::RELA//(\S+)|<AcctOwnrTxId>([^<]+)<", body)
        if not ref:
            continue
        st = re.search(r":25D::\w+//(\w+)", body) or re.search(r"<(?:MtchgSts|SttlmSts|PrcgSts)>\s*<(\w+)", body)
        codes = re.findall(r":24B::\w+//(\w+)", body) + re.findall(r"<Rsn><Cd><Cd>(\w+)<", body)
        out.append((ref.group(1) or ref.group(2), st.group(1) if st else None, sorted(codes)))
    return out


def test_repeated_status_keeps_its_reason():
    # Review round 12: an unmatched advice whose reason changes on the next advice,
    # with no amendment in between, contradicts the lifecycle.
    pairs = 0
    for key in S.GENERATORS:
        for it in _items(key, 300, seed=43):
            states = _advice_states(it["text"])
            for a, b in zip(states, states[1:]):
                if a[0] == b[0] and a[1] == b[1] and a[1] in ("NMAT", "Umtchd") and a[2] and b[2]:
                    pairs += 1
                    assert a[2] == b[2], (key, a, b)
    assert pairs >= 10


def test_chat_calls_fixed_only_what_an_advice_reported():
    # Review round 13 (a-code-r3train-1469): "the earlier issue (we sent the
    # instruction after the deadline) is fixed now" when no advice gave a late
    # reason. Only a reason an advice reported can be fixed, and never a late one.
    import re
    seen = 0
    for it in _items(("a-code", "settlement_break"), 600, seed=47):
        for m in re.finditer(r"the earlier issue \((.+?)\) is fixed now", it["text"]):
            seen += 1
            said = [r for r, w in S.REASON_CHAT.items()
                    if re.fullmatch(re.escape(w).replace(re.escape("{broker}"), ".+"), m.group(1))]
            assert said, m.group(1)
            assert not set(said) & {"LATE", "FUTU", "CYCL", "PART"}, m.group(1)
            assert any(f"//{r}\n" in it["text"] or f"<Cd>{r}</Cd>" in it["text"] for r in said), m.group(1)
    assert seen >= 5


def test_holiday_break_stands_alone():
    # Review round 13: a trading suspension and a local holiday in one advice, with
    # the holiday under PEND//FUTU. Awaiting settlement date is never stacked.
    seen = 0
    for key in S.GENERATORS:
        for it in _items(key, 600, seed=53):
            if key[1] == "settlement_break" and "SBR-CPM-05" in it["target"]["code"]:
                seen += 1
                assert it["target"]["code"] == ["SBR-CPM-05"]
                assert "PENF" not in it["text"] and "<Flng>" not in it["text"]
            for _, _, codes in _advice_states(it["text"]):
                if "FUTU" in codes:
                    assert codes == ["FUTU"], (key, codes)
    assert seen >= 5


def test_one_reference_format_per_source():
    # Review round 13: reference prefixes that change within one source.
    import re
    for key in S.GENERATORS:
        for it in _items(key, 300, seed=59):
            text = it["text"]
            assert len(set(re.findall(r"\b(SI|STL|INS|BO)\d{8}\b", text))) == 1, key
            semes = re.findall(r"SEME//([A-Z]+)\d{10}\b|<AcctSvcrTxId>([A-Z]+)\d{10}<", text)
            assert len({a or b for a, b in semes}) == 1, key


def _message_times(text):
    import datetime as dt
    import re
    stamps = re.findall(r"(?:Gateway receipt time: |Received via SWIFT gateway |RCVD |re-delivery received )"
                        r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", text)
    stamps += [s.replace("T", " ") for s in re.findall(r"<CreDt>(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})Z<", text)]
    return [dt.datetime.fromisoformat(s) for s in stamps]


def test_messages_fit_the_market_session():
    # Review round 13 (reviewers F and G): a USD T+1 trade unmatched at 05:45Z on
    # trade date, a European cancellation at 06:59 UTC on trade date.
    import datetime as dt
    for key in S.GENERATORS:
        for it in _items(key, 300, seed=61):
            trade = dt.date.fromisoformat(it["meta"]["trade_date"])
            opened = dt.datetime.combine(trade, dt.time(S.MARKETS[it["meta"]["market"]]["open"]))
            times = _message_times(it["text"])
            assert times
            assert all(t >= opened for t in times), (key, it["meta"]["market"], opened, min(times))


def test_one_print_style_per_source():
    # Review round 13: "DELIVER FREE - DFP" and "Deliver free of payment (DFP)" in one
    # system export; one custodian keeps one MT548 receipt banner.
    import re
    two_summaries = 0
    for key in S.GENERATORS:
        for it in _items(key, 300, seed=67):
            text = it["text"]
            labels = re.findall(r"(?im)^settlement type[\s.:|]*(.+)$", text)
            two_summaries += len(labels) > 1
            assert len(set(labels)) <= 1, labels
            banners = re.findall(r"(?m)^(Gateway receipt time:|Received via SWIFT gateway|RCVD) ", text)
            assert len(set(banners)) <= 1, banners
    assert two_summaries >= 10


def test_custodian_narrative_is_what_a_custodian_can_see():
    # Review round 14 (a-code-r3val-0236): a custodian advice said "TRADE AMENDED BY FRONT
    # OFFICE, INSTRUCTION NOT UPDATED", which only our own desk could know.
    from fsi_data.round3 import settlement as S
    assert all("FRONT OFFICE" not in (sig[2] or "") for sig in S.SIGNALS.values())


def test_chat_people_distinct_and_not_named_after_the_firm():
    # Review round 14 (reviewer K): desk staff named after the firm; two people called Kit.
    import re
    from fsi_data.common import derive_rng as _rng
    from fsi_data.round3 import settlement as S
    seen = 0
    for key in S.GENERATORS:
        for i in range(200):
            it = S.GENERATORS[key](_rng(43, *key, str(i)))
            speakers = set(re.findall(r"^\[\d\d:\d\d\] ([A-Z][\w'-]+) ([A-Z][\w'-]+):", it["text"], re.M))
            if not speakers:
                continue
            seen += 1
            firsts = [f for f, _ in speakers]
            assert len(firsts) == len(set(firsts)), speakers
            firm_line = re.search(r"Fund / client\s*\|\s*(.+)", it["text"])
            for _, last in speakers:
                assert not firm_line or last not in firm_line.group(1), (last, firm_line.group(1))
    assert seen > 30


def test_desk_chats_do_not_repeat_one_script():
    # Review round 14: desk chat lines repeated across items (same opener, status line
    # and sign-off; the first two speakers always alternated and a third closed).
    import re
    from collections import Counter
    from fsi_data.common import derive_rng
    from fsi_data.round3 import settlement
    openers, closers, turns, n = Counter(), Counter(), Counter(), 0
    pats = [re.compile(re.escape(t).replace(r"\{ref\}", ".+").replace(r"\{broker\}", ".+").replace(r"\{desc\}", ".+"))
            for t in settlement.CHAT_OPENERS]
    for i in range(300):
        it = settlement.GENERATORS[("a-extract", "settlement")](derive_rng(11, "a-extract", "settlement", str(i)))
        for d in it["text"].split("=== Document")[1:]:
            if "Desk chat" not in d.split("\n", 1)[0]:
                continue
            rows = [re.match(r"\[\d{2}:\d{2}\] ([^:]+): (.*)", ln) for ln in d.split("\n")[1:]]
            rows = [m for m in rows if m]
            n += 1
            first = rows[0].group(2)
            openers[next((k for k, p in enumerate(pats) if p.fullmatch(first)), first)] += 1
            closers[rows[-1].group(2)] += 1
            who = [m.group(1) for m in rows]
            turns[tuple(who.index(w) for w in who)] += 1
    assert n > 60
    assert len(openers) >= 7 and openers.most_common(1)[0][1] / n < 0.25
    assert len(closers) >= 6 and closers.most_common(1)[0][1] / n < 0.25
    assert turns.most_common(1)[0][1] / n < 0.3


def test_instruction_summary_carries_booking_details():
    # Token median below target: the export carries the booking rows a real settlement
    # system shows, the same on an original and its replacement, and never in gold.
    from fsi_data.common import derive_rng
    from fsi_data.round3 import settlement
    with_rows = 0
    for i in range(100):
        it = settlement.GENERATORS[("a-extract", "settlement")](derive_rng(11, "a-extract", "settlement", str(i)))
        ids = {ln.split()[-1] for ln in it["text"].split("\n") if "trade id" in ln.lower()}
        if ids:
            with_rows += 1
            assert len(ids) == 1
            assert not any(x in str(it["target"]) for x in ids)
    assert with_rows > 70


def test_books_fit_the_security_and_no_fails_report_before_isd():
    # Review round 15: common stock in "FI-GOVT-02" (a-code-r3val-0110, a-extract-r3train-0391),
    # a "fails report" a day before ISD, and a matched, not-yet-due trade treated as a break.
    import datetime as _dt
    import random as _random
    from fsi_data.common import derive_rng as _rng
    from fsi_data.round3 import settlement as S
    for i in range(150):
        text = S.GENERATORS[("a-code", "settlement_break")](_rng(43, "book", str(i)))["text"]
        assert "FI-GOVT" not in text and "FI-RATES" not in text
    sc = {"broker": "Example Securities", "desc": "EXAMPLETON HOLDINGS COM", "bond": False, "market": "US", "ccy": "USD"}
    live = {"ref": "SI123", "isd": _dt.date(2026, 5, 28), "qty": 1000, "cents": 100000}
    adv = [{"inst": "live", "received": _dt.datetime(2026, 5, 26, 21, 54), "status": "matched", "reasons": []}]
    for seed in range(300):
        lines, _ = S._chat_lines(_random.Random(seed), sc, live, adv, [], False, _dt.datetime(2026, 5, 27, 9, 0))
        chat = " ".join(lines)
        assert "fails" not in chat, chat
        assert "break" not in chat and "exceptions" not in chat, chat


def test_no_counterparty_instruction_never_pairs_with_another_reason():
    # Review round 16 (a-code-r3train-2217): SAFE beside CMIS on one unmatched advice; round 15
    # (-0377): a DK beside SAFE. Neither leaves a counterparty instruction to compare fields with.
    pairs = 0
    for it in _items(("a-code", "settlement_break"), n=600, seed=29):
        codes = it["target"]["code"]
        pairs += len(codes) > 1
        if len(codes) > 1:
            assert not S.NO_CPTY_INSTRUCTION & set(codes), codes
        assert "NOT that" not in it["text"]
    assert pairs > 50, pairs


def test_calendar_break_shows_an_off_cycle_isd(monkeypatch):
    # Review round 17 (a-code-r3train-2226): a wrong calendar in static was blamed for an
    # ISD that was exactly on the market cycle.
    seen = []
    orig = S._instruction

    def spy(sc, rng):
        seen.append(dict(sc))
        return orig(sc, rng)

    monkeypatch.setattr(S, "_instruction", spy)
    hits = 0
    fn = S.GENERATORS[("a-code", "settlement_break")]
    for i in range(600):
        it = fn(derive_rng(31, "t", "settlement_break", str(i)))
        sc = seen[-1]
        codes = it["target"]["code"]
        if "SBR-STA-04" in codes:
            hits += 1
            assert codes[0] == "SBR-STA-04"
            assert sc["isd"] != S.bdays_after(sc["trade"], S.MARKETS[sc["market"]]["cycle"], sc["market"])
    assert hits > 5, hits


def test_cmis_alone_and_no_futu_after_isd():
    # Review round 17 (a-extract-r3train-1308): CMIS beside DEPT and DSEC on one advice;
    # a pending FUTU created on the ISD itself.
    for key in S.GENERATORS:
        for it in _items(key, n=400, seed=37):
            for doc in split_documents(it["text"]):
                body = doc["body"] if isinstance(doc, dict) else str(doc)
                reasons = set(re.findall(r"24B::\w{4}//(\w{4})", body)) | set(re.findall(r"<Cd>(\w{4})</Cd>", body))
                if "CMIS" in reasons:
                    assert not reasons & S.FIELD_MISMATCH, (reasons, body[:300])
            if key[1] == "settlement":
                assert "//FUTU" not in it["text"] and ">FUTU<" not in it["text"]


def test_custodian_forward_and_chat_timing():
    # Review round 17: a custodian forward opened "Please see the customer's email below";
    # "open since yesterday" on the trade date; "just waiting for ISD" on the ISD.
    lines = {}
    for key in S.GENERATORS:
        for it in _items(key, n=400, seed=41):
            t = it["text"]
            assert "customer's email below" not in t
            assert "just waiting for ISD" not in t
            for ln in t.splitlines():
                if ln.strip().endswith("no - go with what's in the settlement system"):
                    lines["go"] = lines.get("go", 0) + 1
    assert lines.get("go", 0) < 40, lines


def test_custodian_reference_stable_per_instruction():
    # Review round 18: the AcctSvcrTxId changed on every sese.024 of one instruction.
    seen = 0
    for key in S.GENERATORS:
        for it in _items(key, 300, seed=61):
            pairs = re.findall(r"<AcctOwnrTxId>([^<]+)</AcctOwnrTxId><AcctSvcrTxId>([^<]+)</AcctSvcrTxId>", it["text"])
            by_ref = {}
            for own, svcr in pairs:
                by_ref.setdefault(own, set()).add(svcr)
            for own, svcrs in by_ref.items():
                assert len(svcrs) == 1, (key, own, svcrs)
            # Two different messages (own identifiers) for one instruction share the reference;
            # a re-delivered copy repeats its message identifier.
            msgs = re.findall(r"<BizMsgIdr>([^<]+)</BizMsgIdr>.*?<AcctOwnrTxId>([^<]+)</AcctOwnrTxId>", it["text"], re.S)
            per_ref = {}
            for mid, own in msgs:
                per_ref.setdefault(own, set()).add(mid)
            if any(len(m) > 1 for m in per_ref.values()):
                seen += 1
    assert seen >= 20


def test_pre_match_breaks_carry_no_post_match_reason():
    """Review round 20 (a-code-r3train-0378): a counterparty "not set up at agent" fail after an earlier
    PEND//CMON, which needs a matched instruction. A pre-matching break is reported from the first advice."""
    post = r"(?:LACK|MONY|CLAC|CMON|BLOC|LATE|CYCL)"
    seen = 0
    fn = S.GENERATORS[("a-code", "settlement_break")]
    for i in range(500):
        it = fn(derive_rng(202, "prematch", str(i)))
        if not set(it["target"]["code"]) & S.PRE_MATCH:
            continue
        seen += 1
        assert set(it["target"]["code"]) <= S.PRE_MATCH, it["target"]
        assert not re.search(r"//" + post + r"\b|<Cd>" + post + r"</Cd>", it["text"]), it["target"]
    assert seen > 10
