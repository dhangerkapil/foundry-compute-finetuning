"""Round-3 descriptor (a-extract) and MCC onboarding packet (a-code) generators."""
import json

import pytest
from jsonschema import Draft202012Validator

from fsi_data.common import derive_rng
from fsi_data.round3 import merchant as M
from fsi_data.round3.build import schema_of
from fsi_data.round3.packet import HEADER_RE

KEYS = [("a-extract", "descriptor"), ("a-code", "mcc")]


def _items(key, n, seed=11):
    return [M.GENERATORS[key](derive_rng(seed, *key, str(i))) for i in range(n)]


@pytest.mark.parametrize("key", KEYS)
def test_deterministic_by_seed(key):
    a = [json.dumps(it, sort_keys=True) for it in _items(key, 30)]
    b = [json.dumps(it, sort_keys=True) for it in _items(key, 30)]
    c = [json.dumps(it, sort_keys=True) for it in _items(key, 30, seed=12)]
    assert a == b
    assert a != c


@pytest.mark.parametrize("key", KEYS)
def test_schema_and_checks_clean(key):
    v = Draft202012Validator(schema_of(*key))
    for it in _items(key, 200):
        assert not list(v.iter_errors(it["target"])), it["target"]
        assert M.check(*key, it) == [], (M.check(*key, it), it["text"])
        for k in ("noise_ops", "layout", "gold_class", "workflow"):
            assert k in it["meta"]


def test_descriptor_is_one_line_with_variants():
    items = _items(("a-extract", "descriptor"), 300)
    assert all(not HEADER_RE.search(it["text"]) for it in items)
    ops = {op for it in items for op in it["meta"]["noise_ops"]}
    assert {"truncated", "fx_line", "mixed_order"} <= ops
    assert any(it["meta"]["prefix_kind"] == "marketplace" for it in items)
    assert any(it["meta"]["phone_in_city"] for it in items)
    assert any(it["target"]["country"] not in ("US", "GB", "UNKNOWN") for it in items)


def test_mcc_packets():
    items = _items(("a-code", "mcc"), 300)
    docs = [len(HEADER_RE.findall(it["text"])) for it in items]
    assert min(docs) == 2 and max(docs) == 3
    mixed = sum(it["meta"]["mixed_business"] for it in items) / len(items)
    assert 0.08 <= mixed <= 0.18
    assert len({it["target"]["code"][0] for it in items}) >= 120
    for it in items:
        if it["meta"]["mixed_business"]:
            assert it["meta"]["primary_share"] > 50


def test_ocr_never_touches_gold():
    for it in _items(("a-extract", "descriptor"), 300):
        if "ocr" in it["meta"]["noise_ops"]:
            assert it["target"]["merchant_name"].upper() in it["meta"]["line"].upper()


def test_realism_review_fixes():
    """Root causes from the round-3 realism review (items 0220, 2283, 1777, 0333)."""
    mcc = _items(("a-code", "mcc"), 400)
    assert not {it["target"]["code"][0] for it in mcc} & M._NOT_ONBOARDING
    for it in mcc:
        if it["meta"]["descriptor_name_field"] is not None:
            assert len(it["meta"]["descriptor_name_field"]) <= 25
        if it["meta"]["card_present"] <= 10:
            assert not any(w in it["text"].lower() for w in M._STORE_WORDS)
    desc = _items(("a-extract", "descriptor"), 400)
    bare = [it for it in desc if all(it["target"][f] == "UNKNOWN" for f in ("city", "phone", "url", "country"))]
    assert len(bare) / len(desc) < 0.05


def test_reviews_and_ownership_are_per_merchant():
    """Review round 12 (a-code-r3train-0606, -1332): shared reviews and an LLC filed as a corporation."""
    from collections import Counter
    mcc = _items(("a-code", "mcc"), 300, seed=43)
    lines = Counter()
    checked = 0
    for it in mcc:
        text = it["text"]
        found = {k: next((ln for ln in text.splitlines() if k in ln), None)
                 for k in ("Legal name", "Ownership type", "Doing business as (DBA)")}
        if "ocr" not in it["meta"]["noise_ops"] and all(found.values()):
            checked += 1
            assert ("LLC" in found["Legal name"]) == ("LLC" in found["Ownership type"]), found
            assert not M._CORP_TAIL.search(found["Doing business as (DBA)"].rstrip()), found
        if "Customer reviews" in text:
            block = text.split("Customer reviews (from our site):", 1)[1].split("\n\n", 1)[0]
            lines.update(ln for ln in block.splitlines() if ln.strip())
    assert checked >= 100
    assert lines and max(lines.values()) <= 2


def test_sample_rows_fit_their_source():
    # Review round 13 (a-code-r3train-0180): "test authorizations" dated before the
    # application, a marketplace prefix on chip and swipe sales, and a US store whose
    # prices "include sales tax".
    import re
    from fsi_data.common import derive_rng as _rng
    seen = 0
    for i in range(400):
        it = M.GENERATORS[("a-code", "mcc")](_rng(31, "mcc", str(i)))
        text = it["text"]
        assert "Test and sample authorizations" not in text and "Prices include sales tax" not in text
        for line in text.splitlines():
            if "MKTPL*" in line and re.search(r"\b(CHIP|MAG|CTLS)\b", line):
                raise AssertionError(line)
        seen += "Sample transaction descriptors" in text
    assert seen > 100


def test_website_lines_fit_goods_or_services():
    # Review round 14 (a-code-r3train-2128, -r3val-0171): a PR firm with a "catalogue"
    # that ships orders by 2 p.m., and a bus line that delivers locally.
    from fsi_data.common import derive_rng as _rng
    seen = 0
    for i in range(400):
        it = M.GENERATORS[("a-code", "mcc")](_rng(32, "mcc", str(i)))
        lab = next(x for x in M._mcc_labels() if x["code"] == it["target"]["code"][0]) \
            if it["target"]["code"][0] != "UNKNOWN" else None
        if lab is None or M._sells_goods(lab) or it["meta"].get("noise_ops") and "misleading_name" in it["meta"]["noise_ops"]:
            continue
        text = it["text"]
        if "Website excerpt" in text:
            seen += 1
        for bad in ("Catalogue excerpt", "ship the same working day", "Do you deliver?", "signature on delivery",
                    "proof of purchase"):
            assert bad not in text, (it["target"], bad)
    assert seen > 30


def test_application_phone_fits_the_state():
    # Review round 14: area codes that do not match the state on the application.
    import re as _re
    from fsi_data.common import derive_rng as _rng
    from fsi_data.round3.packet import STATE_AREA_CODES
    seen = 0
    for i in range(200):
        text = M.GENERATORS[("a-code", "mcc")](_rng(33, "mcc", str(i)))["text"]
        # Scan noise can touch the labels or the values, so match on the values and
        # skip the few packets where noise hides one of them.
        state = _re.search(r"\d+ [^\n]*, ([A-Z]{2})\n", text)
        area = _re.search(r"\((\d{3})\) 555-01", text)
        if not (state and area) or state.group(1) not in STATE_AREA_CODES:
            continue
        seen += 1
        assert area.group(1) in STATE_AREA_CODES[state.group(1)], (state.group(1), area.group(1))
    assert seen > 150


def test_sample_sales_fit_the_average_ticket():
    # Review round 15 (a-code-r3train-2007): a $162.49 average ticket beside $5 prices
    # and sample sales averaging $36.86.
    import math as _math
    import re as _re
    from fsi_data.common import derive_rng as _rng
    ok = total = 0
    for i in range(300):
        it = M.GENERATORS[("a-code", "mcc")](_rng(44, "mcc-ticket", str(i)))
        ticket = float(it["meta"].get("average_ticket") or 0)
        amts = [float(a.replace(",", "")) for a in
                _re.findall(r"^\d{4}-\d{2}-\d{2}\s*\|[^\n]*\|\s*([\d,]+\.\d{2})\s*\|", it["text"], _re.M)]
        if not ticket or len(amts) < 3:
            continue
        total += 1
        gmean = _math.exp(sum(_math.log(a) for a in amts) / len(amts))
        ok += 0.4 <= gmean / ticket <= 2.5
    assert total > 50
    assert ok / total >= 0.9, (ok, total)


def test_service_businesses_get_service_pages():
    # Review round 15 (a-code-r3train-2007, -2016): a laundrette with a catalogue, a day spa
    # with a delivery FAQ, "Second order with them for ..." and "Popular: <application words>".
    from fsi_data.common import derive_rng as _rng
    assert not M._sells_goods({"code": "7211"}) and not M._sells_goods({"code": "7298"})
    assert M._sells_goods({"code": "5732"}) and not M._sells_goods({"code": "5697"})
    seen = 0
    for i in range(500):
        it = M.GENERATORS[("a-code", "mcc")](_rng(45, "mcc-service", str(i)))
        text = it["text"]
        assert "- Popular: " not in text
        if M._sells_goods({"code": it["target"]["code"][0]}):
            continue
        seen += "Website excerpt" in text
        for bad in ("Catalogue excerpt", "Selected lines (current catalogue)", "Second order with them",
                    "Do you deliver?", "Our products and services:"):
            assert bad not in text, (it["target"], bad)
    assert seen > 50


def test_website_lines_never_repeat():
    # Review round 15 (a-code-r3train-2016) and round 14 (-1004): free parking printed twice.
    from fsi_data.common import derive_rng as _rng
    from fsi_data.round3.packet import split_documents
    for i in range(500):
        it = M.GENERATORS[("a-code", "mcc")](_rng(46, "mcc-repeat", str(i)))
        site = next((d for d in split_documents(it["text"]) if "excerpt" in d.split("\n", 1)[0]), "")
        lines = [ln.strip() for ln in site.splitlines()[1:] if ln.strip() and not ln.strip().endswith(":")]
        assert len(lines) == len(set(lines)), site
        assert sum("parking" in ln.lower() for ln in lines) <= 1, site
        assert sum(M._topic(ln) == "payment methods" for ln in lines) <= 1, site


def test_samples_stay_near_the_average_ticket():
    # Review round 15 (a-code-r3train-2016): two of five sample sales at four times the average.
    import re as _re
    from fsi_data.common import derive_rng as _rng
    total = 0
    for i in range(300):
        it = M.GENERATORS[("a-code", "mcc")](_rng(47, "mcc-samples", str(i)))
        if it["meta"]["mixed_business"]:
            continue
        ticket = float(it["meta"]["average_ticket"])
        amts = [float(a.replace(",", "")) for a in
                _re.findall(r"^\d{4}-\d{2}-\d{2}\s*\|[^\n]*\|\s*([\d,]+\.\d{2})\s*\|", it["text"], _re.M)]
        total += bool(amts)
        assert all(a <= ticket * 2.5 + 0.01 for a in amts), (ticket, amts)
    assert total > 100


def test_annual_volume_fits_the_ticket():
    # Review round 15 (a-code-r3train-2007): $158,000 a year at $162.49 is under three sales a
    # day for a laundrette; round 14 (-1004): 3,650 resprays a year at $513.
    import random as _random
    rng = _random.Random(5)
    for ticket, lo, hi in ((8.0, 40, 250), (35.0, 15, 120), (160.0, 2, 18), (513.0, 0.6, 6), (2500.0, 0.15, 2)):
        for _ in range(200):
            per_day = M._annual_sales(rng, ticket) / 280
            assert lo * 250 / 280 * 0.95 <= per_day <= hi * 310 / 280 * 1.01, (ticket, per_day)


def test_descriptions_and_price_floors_fit_the_business():
    # Review round 16: "Vehicle rental, plus car rental" (1550), "Washing machines and fridges and
    # curtains and blinds." and white goods "from $30" on a $414.47 average ticket (0792).
    import re as _re
    from fsi_data.common import derive_rng as _rng
    floors = 0
    for i in range(400):
        it = M.GENERATORS[("a-code", "mcc")](_rng(53, "mcc-desc", str(i)))
        m = _re.search(r"Description of business: ([^\n]*)", it["text"])
        desc = m.group(1) if m else ""   # scan noise can garble the label
        assert ", plus " not in desc, desc
        assert desc.count(" and ") <= 1 or "; also " in desc, desc
        assert "Services and prices:\n- " not in it["text"] or "$" in it["text"].split("Services and prices:", 1)[1].split("\n\n", 1)[0]
        if it["meta"]["mixed_business"]:
            continue
        ticket = float(it["meta"]["average_ticket"])
        for p in _re.findall(r"\(from \$([\d,]+)\)|: \$([\d,]+) and up", it["text"]):
            price = float((p[0] or p[1]).replace(",", ""))
            floors += 1
            assert price >= min(ticket * 0.2, 20), (ticket, price)
    assert floors > 50, floors


def test_big_ticket_dealers_carry_no_retail_boilerplate():
    # Review round 17 (a-code-r3val-0123): a manufactured home dealer "from $640", with gift
    # vouchers, 30-day returns and sales tax at checkout.
    hits = 0
    for i in range(3000):
        it = M._mcc(derive_rng(53, "big", str(i)))
        if it["target"]["code"][0] not in M.BIG_TICKET:
            continue
        hits += 1
        # A mixed merchant's secondary line keeps its own item forms; check everything else.
        big_forms = ("Deposits accepted", "delivery and set-up", "Prices on request", "card deposits from")
        text = "\n".join(ln for ln in it["text"].splitlines()
                         if not ln.startswith("- ") or any(k in ln for k in big_forms) or "30 days" in ln)
        for w in M._RETAIL_ONLY:
            assert w not in text, (w, it["target"])
        assert "(from $" not in text and "and up" not in text
    assert hits >= 5, hits


def test_chargebacks_stay_under_half_a_percent_and_us_words():
    import re
    for it in _items(("a-code", "mcc"), 400, seed=59):
        t = it["text"]
        site = t.split("Website excerpt", 1)[1] if "Website excerpt" in t else ""
        assert "- Valeting" not in site and "- Car valeting" not in site
        for m in re.finditer(r"\|\s*\w{3} \d{4}\s*\|\s*(\d+)\s*\|[^|]*\|\s*(\d+)\s*\|", t):
            sales, cb = int(m.group(1)), int(m.group(2))
            assert cb <= sales * 0.005, (sales, cb)


def test_descriptor_fields_fit_clearing_widths_and_amounts_fit_the_trade():
    # Review round 18 (a-extract-r3train-0594): 786.77 at an in-store movie rental, and
    # name and city fields longer than the 25- and 13-character clearing fields.
    for it in _items(("a-extract", "descriptor"), 800, seed=71):
        g, meta = it["target"], it["meta"]
        line = meta["line"].upper()
        if g["descriptor_type"] != "atm":
            end = line.find(g["merchant_name"].upper()) + len(g["merchant_name"])
            assert end <= 25, meta["line"]   # prefix and name share the name field
        else:
            assert len(g["merchant_name"]) <= 25, g["merchant_name"]
        if g["city"] != "UNKNOWN":
            assert len(g["city"]) <= 13, g["city"]
        lo, hi = M._ticket_range(meta["linked_codes"]["mcc"])
        if g["descriptor_type"] != "atm":
            assert lo <= float(meta["amount"]) <= hi, (meta["linked_codes"], meta["amount"])
    assert M._ticket_range("7841")[1] <= 60 and M._ticket_range("5814")[1] <= 100
    assert M._fit_name("Ashgrove Research Services", 3) == "Ashgrove Research Svcs"


def test_retail_boilerplate_only_on_retail_sellers():
    # Review round 18: gift vouchers, 30-day returns and checkout tax on an airfield's website.
    seen = 0
    for it in _items(("a-code", "mcc"), 800, seed=73):
        meta = it["meta"]
        codes = [it["target"]["code"][0]] + ([meta["secondary_code"]] if meta["secondary_code"] else [])
        retail = any(c.startswith("5") and c not in M._SERVICE_5XXX and c not in M.BIG_TICKET for c in codes)
        if retail:
            continue
        seen += 1
        gift_ok = any(M.AX._in(c, M._GIFT_OK) for c in codes) and codes[0] not in M.BIG_TICKET
        for w in ("within 30 days", "added at checkout", "Orders over $500", "ship the same working day"):
            assert w not in it["text"], (codes, w)
        if not gift_ok:
            assert "gift voucher" not in it["text"] and "Gift cards" not in it["text"], codes
    assert seen >= 200
    assert not M._boiler_fits("Sales tax is added at checkout where it applies.", [{"code": "4582"}])


def test_dispatched_services_have_no_visit_lines_and_low_card_present():
    # Reviewer AC (round 19, a-code-r3train-0511): an ambulance service with office hours,
    # "walk-ins welcome", "Ask us for a quote" and 90% card present.
    seen = 0
    for i in range(3000):
        it = M.GENERATORS[("a-code", "mcc")](derive_rng(29, "a-code", "mcc", "amb", str(i)))
        if it["target"]["code"][0] not in M._DISPATCHED:
            continue
        seen += 1
        assert it["meta"]["card_present"] <= 20
        for w in M._VISIT_WORDS:
            assert w not in it["text"], w
    assert seen >= 3
    assert not M._boiler_fits("Appointments recommended; walk-ins welcome when we can fit you in.", [{"code": "4119"}])


def test_small_ticket_trades_are_not_remote_and_moto_on_weekdays():
    """Review round 20 (a-code-r3train-0417): a newsagent at 0% card present with MOTO samples on a Saturday."""
    import datetime as _dt
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import merchant as m
    fn = m.GENERATORS[("a-code", "mcc")]
    for i in range(400):
        it = fn(derive_rng(203, "ticket", str(i)))
        code = it["target"]["code"][0]
        if m._TICKET.get(code, (0, 1e9))[1] <= 60 and not m.AX._in(code, m.AX._REMOTE_ONLY):
            assert it["meta"]["card_present"] >= 30, (code, it["meta"]["card_present"])
        for d in _re.findall(r"^(\d{4}-\d{2}-\d{2}) .* MOTO\s*$", it["text"], _re.M):
            assert _dt.date.fromisoformat(d).weekday() < 5, d


def test_5561_is_trailer_dealers_and_5571_the_only_motorcycle_code():
    """Review round 23 (a-code 0999, lead answer Q71): 5561 was labelled and cued like 5571."""
    from fsi_data.common import PROMPT_DIR, derive_rng
    from fsi_data.round3 import merchant as m
    prompt = (PROMPT_DIR / "round3" / "a-code.mcc.system.txt").read_text(encoding="utf-8")
    assert "5561: Camper, Recreational and Utility Trailer Dealers" in prompt
    assert "5561: Motorcycle" not in prompt
    lab = next(x for x in m._mcc_labels() if x["code"] == "5561")
    assert not any("motor" in c.lower() for c in lab["cues"])
    seen = 0
    for i in range(1500):
        it = m.GENERATORS[("a-code", "mcc")](derive_rng(331, "mcc", str(i)))
        if it["target"]["code"] == ["5561"]:
            seen += 1
            assert "trailer" in it["text"].lower()
        assert not m.check("a-code", "mcc", it)
    assert seen >= 1, seen
