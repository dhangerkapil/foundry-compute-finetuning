"""Round-3 FNOL packets: determinism, schema validity and gold checks."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jsonschema import Draft202012Validator  # noqa: E402

from fsi_data.common import derive_rng  # noqa: E402
from fsi_data.round3 import fnol  # noqa: E402
from fsi_data.round3.build import grounding_problems, schema_of  # noqa: E402
from fsi_data.round3.packet import HEADER_RE  # noqa: E402

N = 200


def _items(seed: int = 20261210, n: int = N) -> list[dict]:
    return [fnol.generate(derive_rng(seed, "test", str(i))) for i in range(n)]


def test_deterministic_by_seed():
    a = [json.dumps(x, sort_keys=True) for x in _items(n=40)]
    b = [json.dumps(x, sort_keys=True) for x in _items(n=40)]
    c = [json.dumps(x, sort_keys=True) for x in _items(seed=1, n=40)]
    assert a == b
    assert a != c


def test_schema_and_checks_clean():
    validator = Draft202012Validator(schema_of("b-extract", "fnol"))
    for i, item in enumerate(_items()):
        errs = [e.message for e in validator.iter_errors(item["target"])]
        errs += fnol.check("b-extract", "fnol", item)
        errs += grounding_problems(item["target"], item["text"])
        assert not errs, (i, errs)


def test_packet_shape():
    items = _items()
    for item in items:
        heads = HEADER_RE.findall(item["text"])
        assert 2 <= len(heads) <= 4
        assert [int(k) for k, _, _ in heads] == list(range(1, len(heads) + 1))
        meta = item["meta"]
        assert meta["layout"] in fnol.LAYOUTS and meta["workflow"] == "3D"
        assert isinstance(meta["noise_ops"], list) and meta["gold_class"].startswith("PRL-")
    rules = {c["rule"] for item in items for c in item["target"]["consistency"]}
    assert rules == {"insured_correction_wins", "latest_estimate_wins", "source_of_record_wins"}


def test_check_catches_corrupted_gold():
    item = next(x for x in _items(n=50) if x["target"]["contact_phone"]["value"] != "UNKNOWN")
    bad = json.loads(json.dumps(item))
    bad["target"]["contact_phone"]["value"] = "(999) 555-0100"
    assert any("contact_phone" in e for e in fnol.check("b-extract", "fnol", bad))
    bad = json.loads(json.dumps(item))
    bad["target"]["loss_description"]["source_document"] = 2
    assert fnol.check("b-extract", "fnol", bad)


def test_unknown_only_when_absent():
    for item in _items():
        t = item["target"]
        if t["police_report_number"]["value"] == "UNKNOWN":
            assert not fnol.POLICE_RX.search(item["text"])
        if t["claim_number"]["value"] == "UNKNOWN":
            found = set(fnol.CLAIM_RX.findall(item["text"])) - {item["meta"]["distractors"].get("prior_claim")}
            assert not found


def test_vendor_and_timing_fit_the_peril():
    for i in range(300):
        item = fnol.generate(derive_rng(20261212, "fit", str(i)))
        code = item["meta"]["linked_codes"]["peril"]
        if code in fnol._GRADUAL_CODES:
            assert item["target"]["time_of_loss"]["value"] == "UNKNOWN"
            assert "heard it happen" not in item["text"]
        if code == "PRL-FLD-04" and "Contractor estimate" in item["text"]:
            assert "Roofing" not in item["text"] and "Fence panel" not in item["text"]


def test_scope_fits_the_loss_description():
    # Review round 13 (b-extract-r3train-1151): wind forcing the door open and rain on the
    # carpet came with ceiling photos, a ceiling estimate and "turned off the water".
    seen = 0
    for i in range(1500):
        item = fnol.generate(derive_rng(20261212, "scope", str(i)))
        code = item["meta"]["linked_codes"]["peril"]
        desc = item["target"]["loss_description"]["value"].lower()
        text = item["text"]
        if code not in fnol._PLUMBING:
            assert "turned off the water" not in text
        if code == "PRL-WTH-09" and "door" in desc:
            seen += 1
            if "Photo index" in text:
                photos = text.split("Photo index", 1)[1].split("=== Document", 1)[0]
                assert "| Ceiling" not in photos
            assert "Ceiling drywall replace" not in text and "Insulation replace" not in text
        # painted ceiling area covers the replaced ceiling area
        rows = dict((n.strip(), int(q)) for n, q in re.findall(r"^([A-Za-z ,()-]+?) \(SF\)\s*\|\s*(\d+)\s*\|", text, re.M))
        if "Ceiling drywall replace" in rows and "Paint ceiling" in rows:
            assert rows["Paint ceiling"] >= rows["Ceiling drywall replace"]
    assert seen > 0


# Review round 14, reviewer M (draw 4): b-extract-r3train-1394 and -2248.
def test_rear_losses_get_rear_repairs():
    # 1394: "reversing into a bollard" with a front bumper, a hood and a frame pull.
    from fsi_data.round3.fnol import _trade
    for phrase in ("reversing into a bollard", "clipping the gate post while backing out", "getting rear-ended in traffic"):
        for code in ("PRL-VEH-01", "PRL-VEH-03"):
            names = [x[0] for x in _trade(code, True, "LOB-PA", phrase)[1]]
            assert not any(n.startswith(("Front", "Hood", "Headlamp", "Frame")) for n in names), (phrase, names)


def test_smoke_without_fire_is_cleaning():
    # 2248: "a smoke smell in all the clothes" with board-up, drywall and a hotel stay.
    from fsi_data.round3.fnol import _trade
    names = [x[0] for x in _trade("PRL-FIR-06", False, "LOB-HO", "a smoke smell in all the clothes")[1]]
    assert not any(("board-up" in n.lower()) or n.startswith("Drywall") for n in names), names
    for it in _items(n=400):
        if it["meta"]["linked_codes"]["peril"] == "PRL-FIR-06":
            assert "since the fire" not in it["text"] and "fire department was called" not in it["text"]


def test_adjuster_photos_follow_the_report_and_police_wording_fits():
    # 2248: adjuster photos taken before the claim was reported.
    # 1394: a late report says the officer documented the scene; leads pending on a known driver.
    seen = 0
    for it in _items(n=400):
        docs = HEADER_RE.split(it["text"])
        text = it["text"]
        if "Uploaded by: field adjuster" in text:
            seen += 1
            assert "I have uploaded the photos" not in text
        for body in text.split("=== Document")[1:]:
            if "INCIDENT REPORT SUMMARY" in body and "Inactive pending leads" in body:
                assert it["meta"]["linked_codes"]["peril"] not in ("PRL-VEH-01", "PRL-VEH-02", "PRL-VEH-03", "PRL-VEH-05")
            if "No officer attended" in body:
                assert "documented the scene" not in body
    assert seen > 10


def test_adjuster_photo_dates_after_first_notice():
    # 2248: adjuster photos stamped 2026-04-12 19:52, before the voicemail on 04-13 opened the claim.
    import datetime as dt
    rx = re.compile(r"(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}|[A-Z][a-z]+ \d{1,2}, \d{4})")

    def parse(s):
        for f in ("%Y-%m-%d", "%m/%d/%Y", "%B %d, %Y"):
            try:
                return dt.datetime.strptime(s, f).date()
            except ValueError:
                pass

    seen = 0
    for i in range(300):
        it = fnol.generate(derive_rng(20261214, "adj", str(i)))
        if "Uploaded by: field adjuster" not in it["text"]:
            continue
        reported = parse(rx.search(next(HEADER_RE.finditer(it["text"])).group(3)).group(1))
        photo_body = next(b for b in it["text"].split("=== Document")[1:] if "Uploaded by: field adjuster" in b)
        taken = [parse(m_) for m_ in rx.findall(photo_body.split("Times are when", 1)[1])]
        seen += 1
        assert taken and all(t > reported for t in taken), (reported, taken)
    assert seen > 20


def test_follow_up_lines_vary_across_items():
    # review round 16, reviewer V: the same stock follow-up lines in several FNOL items
    import collections
    counts, with_followup, second_quote_ok = collections.Counter(), 0, True
    stock = ["Following up on the loss I reported.", "Thanks for your help on the phone.",
             "I wanted to add a few details to my claim.", "Please let me know if you need anything else.",
             "When can I expect the adjuster to call?", "Do I need to get a second quote?",
             "renters policy covers contents only"]
    for i in range(300):
        text = fnol.generate(derive_rng(20261215, "followup", str(i)))["text"]
        if "Email from insured" not in text:
            continue
        with_followup += 1
        for s in stock:
            counts[s] += s in text
        if "second quote" in text and not re.search(r"estimate|to fix", text, re.I):
            second_quote_ok = False
    assert with_followup > 80
    # no single stock line in more than a quarter of the follow-up emails
    assert max(counts.values()) <= with_followup // 4, counts
    assert second_quote_ok


def test_phone_thanks_only_after_a_call():
    for i in range(300):
        text = fnol.generate(derive_rng(20261215, "phone", str(i)))["text"]
        if "Thanks for your help on the phone." in text or "Thank you for taking my call" in text:
            assert "Claim intake call note" in text.splitlines()[0], text.splitlines()[0]


def test_renters_claim_contents_and_quakes_carry_the_endorsement():
    # review round 17, b-extract-r3train-0969: a tenant claiming earthquake-broken windows on a
    # homeowners form, with "Roof" and "Back yard" photos for a windows-only loss
    renters = quakes = 0
    for i in range(600):
        it = fnol.generate(derive_rng(20261217, "renter", str(i)))
        text, meta = it["text"], it["meta"]
        lob = meta["linked_codes"]["lob"]
        first = text.split("=== Document 2")[0]
        if lob == "LOB-RN":
            renters += 1
            phrase = it["target"]["loss_description"]["value"]
            assert not fnol._BUILDING_RX.search(phrase) or re.search(r"belongings|my things", phrase), phrase
        # the endorsement line sits with the risk lines, which only some layouts print
        if "Earthquake endorsement" in text:
            assert re.search(r"earthquake|quake|tremor", first, re.I), first
            quakes += 1
        for ln in text.splitlines():
            if "| Roof" in ln and "window" in first.lower() and "roof" not in first.lower():
                raise AssertionError(ln)
    assert renters > 20
    assert quakes > 0


def test_estimate_lines_fit_the_damaged_item_and_roof_type():
    # review round 19, reviewer AF: an awning loss priced as roof shingles and a fence; a
    # snow-sagged flat roof priced with shingles and no structural line
    def lines(code, phrase):
        return [x[0] for x in fnol._trade(code, False, "LOB-HO", phrase)[1]]
    awning = lines("PRL-WTH-01", "storm winds ripping the awning off")
    assert "Awning frame repair" in awning and not any(re.search(r"shingle|fence", x, re.I) for x in awning)
    sag = lines("PRL-WTH-06", "too much snow on the flat roof and it sagged")
    assert "Structural engineer inspection" in sag and "Modified bitumen membrane replace" in sag
    assert not any("hingle" in x for x in sag)
    leak = lines("PRL-WTR-03", "an old flat roof letting water in when it rains")
    assert not any("hingle" in x for x in leak)
    fence = lines("PRL-WTH-01", "wind that blew the fence flat")
    assert all(re.search(r"fence|gate|debris", x, re.I) for x in fence)
    # in generated packets: the key line is always on the estimate, and the layers under a
    # roof cover the same squares as the roof
    from fsi_data.round3.packet import split_documents
    seen = 0
    for i in range(900):
        it = fnol.generate(derive_rng(20261219, "roof", str(i)))
        phrase = it["target"]["loss_description"]["value"].lower()
        est = next((d for d in split_documents(it["text"])
                    if re.match(r"=== Document \d+ of \d+: (Repair|Contractor) estimate", d)), None)
        if est is None:
            continue
        if "awning" in phrase or "flat roof" in phrase:
            seen += 1
            assert "hingle" not in est, est
        if "flat roof" in phrase and re.search(r"sag|snow", phrase):
            assert "Structural engineer inspection" in est, est
        sq = dict(re.findall(r"^(Shingle repair|Shingle replace|Tear off and replace shingles|Metal roof panel replace|"
                             r"Synthetic underlayment) \(SQ\)\s*\|\s*(\d+)", est, re.M))
        if "Synthetic underlayment" in sq and len(sq) > 1:
            assert len(set(sq.values())) == 1, sq
    assert seen > 0


def test_neighbor_and_contents_lines_fit_the_peril():
    """Review round 20 (b-extract-r3val-0271): "A neighbor called us about it while we were out" and
    "we do not know yet how much of the contents is damaged" for paint knocked over one sofa."""
    from fsi_data.common import derive_rng
    from fsi_data.round3 import fnol as f
    fn = f.GENERATORS[("b-extract", "fnol")]
    seen = 0
    for i in range(600):
        it = fn(derive_rng(205, "fnol-lines", str(i)))
        if it["meta"]["linked_codes"].get("peril") != "PRL-OTH-04":
            continue
        seen += 1
        assert "neighbor called" not in it["text"].lower()
        assert "how much of the contents" not in it["text"]
    assert seen > 3


def test_collapse_estimate_prices_the_failed_member_and_state_tax():
    # Review round 22 (b-extract-r3val-0059): a termite beam collapse priced with no beam or
    # shoring line, and a 6.25 percent sales tax that is not the risk state's rate.
    member = {"beam": "Beam replace, LVL", "joist": "Floor joist replace",
              "balcony": "Balcony ledger board and flashing replace", "ceiling": "Ceiling joist repair, sistered"}
    for word, line in member.items():
        _, pool = fnol._trade("PRL-OTH-03", False, "LOB-HO", f"cue with {word}")
        assert line in [x[0] for x in pool], word
    seen_collapse = seen_tax = 0
    for item in _items(seed=7, n=900):
        if "estimate" not in item["meta"]["documents"]:
            continue
        text = item["text"]
        est = text[text.index("Contractor estimate" if "Contractor estimate" in text else "Repair estimate"):]
        est = est[:est.index("TOTAL ESTIMATE")]
        if item["meta"]["linked_codes"]["peril"] == "PRL-OTH-03":
            story = item["target"]["loss_description"]["value"].lower()
            word = next(w for w in member if w in story)
            assert member[word] in est, (word, est)
            seen_collapse += 1
        tax = re.search(r"Sales tax\s*\|[\s|]*([\d,]+\.\d\d)", est)
        if tax:
            sub = float(re.search(r"Subtotal\s*\|[\s|]*([\d,]+\.\d\d)", est).group(1).replace(",", ""))
            state = re.search(r", ([A-Z]{2})(?: \d{5})?$", item["target"]["loss_location"]["value"]).group(1)
            assert float(tax.group(1).replace(",", "")) == round(sub * fnol._SALES_TAX[state], 2), (state, est)
            seen_tax += 1
    assert seen_collapse >= 3 and seen_tax >= 50
