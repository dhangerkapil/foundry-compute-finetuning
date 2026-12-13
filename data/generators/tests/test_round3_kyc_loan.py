"""Offline tests for the round-3 KYC and loan packets (T82). Run from data/generators:
    python -m pytest -q tests/test_round3_kyc_loan.py
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fsi_data import UNKNOWN  # noqa: E402
from fsi_data.common import derive_rng  # noqa: E402
from fsi_data.round3 import kyc_loan as m  # noqa: E402
from fsi_data.round3.packet import split_documents  # noqa: E402

SCHEMA = Path(__file__).resolve().parents[2] / "schemas" / "round3" / "b-extract.kyc_loan.schema.json"


def items(n, seed=20261210, tag="test"):
    return [m.generate(derive_rng(seed, tag, str(i))) for i in range(n)]


class GeneratorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = items(200)

    def test_deterministic_by_seed(self):
        a = [json.dumps(x, sort_keys=True) for x in items(20, 7)]
        b = [json.dumps(x, sort_keys=True) for x in items(20, 7)]
        c = [json.dumps(x, sort_keys=True) for x in items(20, 8)]
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_schema_valid(self):
        from jsonschema import Draft202012Validator
        v = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
        for it in self.items:
            self.assertEqual([e.message for e in v.iter_errors(it["target"])], [])

    def test_check_clean(self):
        for it in self.items:
            self.assertEqual(m.check("b-extract", "kyc_loan", it), [])

    def test_composition(self):
        for it in self.items:
            n = len(split_documents(it["text"]))
            self.assertTrue(4 <= n <= 8)
            self.assertTrue(1 <= len(it["target"]["applicants"]) <= 2)
            self.assertLessEqual(len(it["target"]["beneficial_owners"]), 4)
            if it["meta"]["gold_class"] != "entity":
                self.assertEqual(it["target"]["beneficial_owners"], [])
                self.assertEqual(it["target"]["business_name"]["value"], UNKNOWN)
        classes = {it["meta"]["gold_class"] for it in self.items}
        self.assertEqual(classes, {"individual", "joint", "entity"})
        self.assertTrue(any(it["target"]["consistency"] for it in self.items))

    def test_no_rules_output_in_target(self):
        for it in self.items:
            keys = json.dumps(it["target"])
            for word in ("25_percent", "older_than", "mismatch", "deadline"):
                self.assertNotIn(word, keys)
            self.assertIn("rules", it["meta"])

    def test_duplicate_adds_no_income_rows(self):
        dups = [it for it in self.items if "duplicate_attachment" in it["meta"]["noise_ops"]]
        self.assertTrue(dups)
        for it in dups:
            texts = split_documents(it["text"])
            bodies = [t.split("\n", 1)[1].strip() for t in texts]
            dup_ks = {k for k, b in enumerate(bodies, 1) if bodies.index(b) + 1 != k}
            self.assertTrue(dup_ks)
            self.assertFalse(any(r["source_document"] in dup_ks for r in it["target"]["income"]))

    def test_coherence_checks_catch_review_defects(self):
        owner = next(it for it in self.items if it["meta"]["payroll"]["housing"] != "Rent")
        bad = dict(owner, text=owner["text"] + "\nRENT PMT EXAMPLE APARTMENTS")
        self.assertIn("rent payments for a household that does not rent", m.check("b-extract", "kyc_loan", bad))
        with_stub = next(it for it in self.items if any(
            m._dt.date.fromisoformat(it["meta"]["payroll"]["bank_period"][0]) < m._dt.date.fromisoformat(s["pay_date"])
            <= m._dt.date.fromisoformat(it["meta"]["payroll"]["bank_period"][1]) for s in it["meta"]["payroll"]["stubs"]))
        meta = json.loads(json.dumps(with_stub["meta"]))
        for s in meta["payroll"]["stubs"]:
            s["net"] = "1.00"
        self.assertTrue(any("no payroll credit" in p for p in m.check("b-extract", "kyc_loan", dict(with_stub, meta=meta))))

    def test_employer_known_when_stubs_name_it(self):
        for it in self.items:
            for a in it["target"]["applicants"]:
                self.assertNotEqual(a["employer"]["value"], UNKNOWN)

    def test_name_variant_identity_document_wins(self):
        seen = 0
        for it in self.items:
            for c in it["target"]["consistency"]:
                i = int(c["field"][len("applicants[")])
                fn = it["target"]["applicants"][i]["full_name"]
                self.assertEqual(fn["source_document"], c["authoritative_document"])
                self.assertEqual(it["target"]["documents"][fn["source_document"] - 1]["type"], "identity_document")
                seen += 1
        self.assertGreater(seen, 10)


class RulesTests(unittest.TestCase):
    def test_minus_months_clamps_month_end(self):
        self.assertEqual(m.minus_months(m._dt.date(2026, 6, 30), 4).isoformat(), "2026-02-28")
        self.assertEqual(m.minus_months(m._dt.date(2026, 2, 15), 4).isoformat(), "2025-10-15")

    def test_ownership_threshold_boundary(self):
        facts = {"owners": [{"name": "A", "percent": "25"}, {"name": "B", "percent": "24.9"},
                            {"name": "C", "percent": "25.00"}, {"name": "D", "percent": None}]}
        self.assertEqual(m.kyc_rules(facts)["owners_at_or_above_25_percent"], ["A", "C"])

    def test_document_age_exactly_four_months_is_not_older(self):
        facts = {"note_date": "2026-09-15", "documents": [
            {"k": 1, "type": "pay_stub", "date": "2026-05-15"},          # exactly four months: allowed
            {"k": 2, "type": "pay_stub", "date": "2026-05-14"},          # one day older: flagged
            {"k": 3, "type": "identity_document", "date": "2020-01-01"},  # not a credit document
            {"k": 4, "type": "bank_statement", "date": None}]}
        self.assertEqual(m.kyc_rules(facts)["credit_documents_older_than_four_months"], [2])
        self.assertIsNone(m.kyc_rules({"note_date": None, "documents": []})["credit_documents_older_than_four_months"])

    def test_income_mismatch_tolerance(self):
        # Biweekly 3,000.00 annualises to 78,000.00.
        stubs = [{"applicant": 1, "amount": "3000.00", "frequency": "biweekly", "date": "2026-05-01"},
                 {"applicant": 1, "amount": "2500.00", "frequency": "biweekly", "date": "2026-04-17"}]
        ok = m.kyc_rules({"stated_annual": [{"applicant": 1, "amount": "70910.00"}], "stubs": stubs})
        self.assertEqual(ok["income_mismatch_by_applicant"], {"1": False})    # 78,000 is within 10% of 70,910
        bad = m.kyc_rules({"stated_annual": [{"applicant": 1, "amount": "70000.00"}], "stubs": stubs})
        self.assertEqual(bad["income_mismatch_by_applicant"], {"1": True})    # 8,000 > 7,000
        none = m.kyc_rules({"stated_annual": [{"applicant": 2, "amount": "50000.00"}], "stubs": stubs})
        self.assertEqual(none["income_mismatch_by_applicant"], {})

    def test_rules_in_meta_recompute(self):
        for it in items(30, 3):
            self.assertEqual(m.kyc_rules(json.loads(json.dumps(it["meta"]["rules_facts"]))), it["meta"]["rules"])


if __name__ == "__main__":
    unittest.main()


def test_titles_fit_the_employer_and_pay():
    # Review round 13 (b-extract-r3train-0317): a lab technician at a bakery on USD 116,900.
    from fsi_data.common import derive_rng
    from fsi_data.round3 import kyc_loan as K
    for i in range(200):
        rng = derive_rng(61, "employer", str(i))
        app, printed, trade = K._employer_name(rng, "Testwood")
        assert trade in printed and not printed.startswith("Testwood ")
    for trade, rows in K.TRADE_TITLES.items():
        assert all(lo < hi for _, lo, hi in rows), trade


def test_no_surname_collisions_across_parties():
    # Review round 13: name collisions between applicants, lenders and agents. No
    # family tie is ever stated, so no outsider (lender, landlord, HR signer, loan
    # officer, co-owner) and no employer shares a party's surname.
    import re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import kyc_loan as K
    firms = ("Home Loans|Mortgage Company|Mortgage Servicing|Card Services|Bank|Auto Finance|Credit Union|"
             "Student Loan Servicing|Finance|Store Card|Property Management|Apartments|Realty")
    for i in range(400):
        it = K.generate(derive_rng(67, "names", str(i)))
        t, text = it["target"], it["text"]
        apps = [a["full_name"]["value"].split()[-1].lower() for a in t["applicants"]]
        employers = [a["employer"]["value"].split()[0].lower() for a in t["applicants"]
                     if a["employer"]["value"] != UNKNOWN]
        business = t["business_name"]["value"]
        firm_names = set(employers) | ({business.split()[0].lower()} if business != UNKNOWN else set())
        parties = set(apps) | firm_names
        assert len(set(apps)) == len(apps), apps
        assert not set(apps) & firm_names, (apps, firm_names)
        owners = [o["name"].split()[-1].lower() for o in t["beneficial_owners"]]
        assert len(set(owners)) == len(owners) and not set(owners) & firm_names, (owners, firm_names)
        for s in parties:
            for pat in (rf"\b{s} (?:{firms})\b", rf"From: \w+ {s}, loan officer", rf"Sincerely,\n\w+ {s}\n"):
                assert not re.search(pat, text, re.I), (i, s, pat)


def _parse_date(s):
    import datetime as dt
    for f in ("%Y-%m-%d", "%m/%d/%Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y"):
        try:
            return dt.datetime.strptime(s.strip().title() if f.startswith("%d %b") else s.strip(), f).date()
        except ValueError:
            continue
    return None


class Round14Fixes(unittest.TestCase):
    """Review round 14, reviewer M (draw 4): b-extract-r3train-1574 and -1998."""

    def test_identity_documents_are_current(self):
        # 1574: "Expires: 06/20/2017"; 1998: "Expires: 2014-09-25" on 2026 applications.
        import re
        seen = 0
        for it in items(150, tag="r14-ids"):
            app = _parse_date(re.search(r"Application date: ([^\n]+)", it["text"]).group(1))
            for body in split_documents(it["text"]):
                mm = re.search(r"Expires: (\d{2}/\d{2}/\d{4}|\d{1,2} [A-Z]{3} \d{4})", body)
                if mm:
                    exp = _parse_date(mm.group(1))
                    if exp:
                        seen += 1
                        self.assertGreater(exp, app, (it["text"][:200], mm.group(0)))
        self.assertGreater(seen, 60)

    def test_us_cards_print_us_dates(self):
        # 1998: a WA licence with "DOB: 1986-05-04".
        import re
        for it in items(150, tag="r14-ids"):
            for body in split_documents(it["text"]):
                if "DRIVER LICENSE" in body or "IDENTIFICATION CARD" in body:
                    self.assertNotRegex(body, r"(?:DOB|Expires|Issued): \d{4}-\d{2}-\d{2}")

    def test_no_state_tax_where_there_is_none(self):
        # 1998: a Washington employer withholding "State income tax 51.67".
        import re
        seen = 0
        for it in items(300, tag="r14-tax"):
            for body in split_documents(it["text"]):
                head = body.split("\n", 3)[:3]
                st = next((m_.group(1) for ln in head for m_ in [re.search(r", ([A-Z]{2})$", ln)] if m_), None)
                if st in m.NO_STATE_TAX and "Net pay" in body:
                    seen += 1
                    self.assertNotIn("State income tax", body)
        self.assertGreater(seen, 5)

    def test_stub_hours_times_rate_and_ytd_net(self):
        # 1574: "3.06 x 31.59" shown as 96.58; YTD net drifting by 2 to 3 cents.
        import re
        checked = 0
        for it in items(200, tag="r14-stub"):
            for body in split_documents(it["text"]):
                for name in ("Regular", "Overtime"):
                    row = re.search(rf"^{name}\s*\|\s*(\d+\.\d+)\s*\|\s*(\d+\.\d+)\s*\|\s*(\d{{1,3}}(?:,\d{{3}})*\.\d\d)\s*\|",
                                    body, re.M)
                    if row and "[scanned" not in body:
                        try:
                            h, r, amt = float(row.group(1)), float(row.group(2)), float(row.group(3).replace(",", ""))
                        except ValueError:  # scan noise in a figure
                            continue
                        self.assertAlmostEqual(round(h * r + 1e-9, 2), amt, places=2, msg=row.group(0))
                        checked += 1
        self.assertGreater(checked, 100)

    def test_cover_note_after_its_attachments_and_from_its_author(self):
        # 1998: a "Loan officer note" arriving as "Email from broker", dated before the stubs.
        from fsi_data.round3.packet import HEADER_RE
        seen = 0
        for it in items(300, tag="r14-cover"):
            heads = [h.group(3).rsplit(", ", 1) for h in HEADER_RE.finditer(it["text"])]
            for (label_date, source) in heads:
                if label_date.startswith(("Cover note", "Broker cover note", "Loan officer note")):
                    seen += 1
                    if label_date.startswith("Loan officer note"):
                        self.assertNotEqual(source, "Email from broker")
                    if label_date.startswith("Broker cover note"):
                        self.assertEqual(source, "Email from broker")
        self.assertGreater(seen, 30)
        for it in items(150, tag="r14-cover"):
            body = next((b for b in split_documents(it["text"]) if "Attached is the application package" in b), None)
            if body and "uploaded by the customer" in body:
                srcs = [h.group(3) for h in HEADER_RE.finditer(it["text"])
                        if h.group(3).split(",")[0] in m.DOC_TYPE_LABEL["pay_stub"] + m.DOC_TYPE_LABEL["bank_statement"]]
                for s_ in srcs:
                    self.assertTrue(s_.endswith(("Customer upload portal", "Mobile app upload")), s_)

    def test_cover_note_date_on_or_after_every_attachment(self):
        # 1998: the note on 08/09 calls the package attached before the stubs arrive 08/10 to 08/12.
        import re
        from fsi_data.round3.packet import HEADER_RE
        rx = re.compile(r"(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}|[A-Z][a-z]+ \d{1,2}, \d{4})")
        seen = 0
        for it in items(300, tag="r14-cover"):
            bodies = [b.split("\n", 1)[-1].strip() for b in split_documents(it["text"])]
            # a duplicate re-upload may come in after the note, so it is not an attachment
            heads = [(h.group(3), _parse_date(rx.search(h.group(3)).group(1)))
                     for k, h in enumerate(HEADER_RE.finditer(it["text"])) if bodies.index(bodies[k]) == k]
            cover = [d for t, d in heads if t.startswith(("Cover note", "Broker cover note", "Loan officer note"))]
            if cover:
                seen += 1
                self.assertGreaterEqual(cover[0], max(d for t, d in heads
                                                      if not t.startswith(("Cover", "Broker cover", "Loan officer"))))
        self.assertGreater(seen, 30)


def test_applicant_phone_fits_the_state():
    # Review round 15 (b-extract-r3train-2090, -2382): (702), (617) and (808) for Pennsylvania.
    import re as _re
    from fsi_data.common import derive_rng as _rng
    from fsi_data.round3 import kyc_loan as K
    from fsi_data.round3.packet import STATE_AREA_CODES
    seen = 0
    for i in range(150):
        text = K.GENERATORS[("b-extract", "kyc_loan")](_rng(42, "kyc-phone", str(i)))["text"]
        for state, area in _re.findall(r"City / State / ZIP: [^,\n]+, ([A-Z]{2}) \d{5}\n\s*Phone: \((\d{3})\)", text):
            seen += 1
            assert area in STATE_AREA_CODES[state], (state, area)
    assert seen > 20


class Round15Fixes(unittest.TestCase):
    """Review round 15, reviewer R (draw 5): b-extract-r3train-2090, -2382 and -1071."""

    @classmethod
    def setUpClass(cls):
        cls.items = items(300, tag="r15")

    def test_state_withholding_follows_the_state_rule(self):
        # 2090 and 2382: PA stubs at 2.30%, 4.18% and 4.19% where PA is a flat 3.07% of gross.
        import re
        seen = {"PA": 0, "local": 0, "bad": 0}
        for it in self.items:
            for body in split_documents(it["text"]):
                if "Net pay" not in body:
                    continue
                st = next((m_ for ln in body.split("\n", 3)[:3] for m_ in [re.search(r", ([A-Z]{2})$", ln)] if m_), None)
                gross = re.search(r"Gross pay \(current\): \$?([\d,]+\.\d\d)", body)
                tax = re.search(r"^State income tax\s*\|\s*([\d,]+\.\d\d)", body, re.M)
                if not (st and gross):
                    continue
                g = float(gross.group(1).replace(",", ""))
                if st.group(1) == "PA":
                    seen["PA"] += 1
                    # a scanned stub may garble a figure that is not gold, so allow a few
                    if tax is None or tax.group(1) != f"{round(g * 0.0307, 2):,.2f}":
                        seen["bad"] += 1
                if st.group(1) in m.LOCAL_TAX:
                    seen["local"] += 1
                    if not re.search(r"(?:Local earned|City) income tax\s*\|", body):
                        seen["bad"] += 1
        self.assertLess(seen["bad"], 0.1 * (seen["PA"] + seen["local"]))
        self.assertGreater(seen["PA"], 10)
        self.assertGreater(seen["local"], 20)

    def test_flat_state_tax_on_wages_less_deferrals_and_allowance(self):
        a = {"freq": "biweekly", "fed_rate": 0.1, "ret_rate": 0.05, **m._withholding(None, "IL")}
        net, rows = m._net(a, 2_000.00)
        tax = dict(rows)["State income tax"]
        self.assertEqual(tax, f"{round((2_000 - 100.00 - 2_850 / 26) * 0.0495, 2):,.2f}")
        a = {"freq": "monthly", "fed_rate": 0.1, "ret_rate": 0.0, **m._withholding(None, "TX")}
        self.assertNotIn("State income tax", dict(m._net(a, 5_000.00)[1]))

    def test_payroll_and_ach_post_on_bank_days(self):
        # 2090: a loan payment on 12/25/2026 and rent on 01/01/2027.
        import re
        fixed = re.compile(r"RENT PMT|PAYMENT$|AUTOPAY$|PAYROLL|DIRECT DEP|" + "|".join(n for n, _ in m.STREAMING))
        checked = 0
        for it in self.items:
            k = next(d["source_document"] for d in it["target"]["documents"] if d["type"] == "bank_statement")
            for ln in split_documents(it["text"])[k - 1].splitlines():
                cells = [c.strip() for c in ln.split(" | ")]
                if len(cells) == 5 and fixed.search(cells[1]):
                    d = _parse_date(cells[0])
                    if d:
                        checked += 1
                        self.assertTrue(m.bank_day(d), ln)
        self.assertGreater(checked, 1_000)

    def test_purpose_fits_the_borrower(self):
        # 2090: renters asking for "Basement waterproofing and finishing".
        seen = 0
        for it in items(400, tag="r15-purpose"):
            if it["meta"]["payroll"]["housing"] in ("Rent", "Living with family"):
                seen += 1
                self.assertNotEqual(it["target"]["loan_purpose"]["value"], "home_improvement")
        self.assertGreater(seen, 100)

    def test_reference_year_is_the_application_year(self):
        # 2090: "LA-2026-241099" on a 2027 application.
        import re
        for it in self.items:
            ref = re.search(r"Application reference: LA-(\d{4})-", it["text"])
            app = _parse_date(re.search(r"Application date: ([^\n]+)", it["text"]).group(1))
            self.assertEqual(int(ref.group(1)), app.year)

    def test_licence_class_and_term_fit_the_state(self):
        # 2090 and 2382: a PA licence "CLASS: D" valid for eight years.
        import re
        seen = bad = 0
        for it in self.items:
            for body in split_documents(it["text"]):
                head = re.search(r"STATE OF ([A-Z]{2})  DRIVER LICENSE", body)
                dates = re.search(r"Issued: (\d{2}/\d{2}/\d{4})    Expires: (\d{2}/\d{2}/\d{4})", body)
                if not (head and dates):
                    continue
                cls, years = m.DL_RULES[head.group(1)]
                iss, exp = _parse_date(dates.group(1)), _parse_date(dates.group(2))
                if iss and exp:
                    seen += 1
                    bad += 0 if exp.year - iss.year == years and (not cls or f"CLASS: {cls} " in body) else 1
        self.assertGreater(seen, 20)
        self.assertLess(bad, 0.1 * seen)  # OCR noise may garble the class letter

    def test_broker_email_only_on_broker_cases(self):
        # 1071: a direct application whose bank extract came as "Email from broker".
        from fsi_data.round3.packet import HEADER_RE
        for it in self.items:
            heads = [h.group(3) for h in HEADER_RE.finditer(it["text"])]
            if any(h.startswith("Loan officer note") for h in heads):
                self.assertFalse(any(h.endswith("Email from broker") for h in heads), heads)
            self.assertNotIn("mortgage broker", it["text"])

    def test_cover_notes_vary(self):
        # 2090 and 2382: the same "Customer asked for a quick turnaround." on every note.
        from collections import Counter
        notes = [b for it in self.items for b in split_documents(it["text"])
                 if "From: " in b and ("loan officer" in b or "broker" in b)]
        self.assertGreater(len(notes), 60)
        lines = Counter(ln for b in notes for ln in set(b.splitlines()[-2:]) if ln.endswith("."))
        top, n = lines.most_common(1)[0]
        self.assertLess(n / len(notes), 0.25, (top, n, len(notes)))

    def test_statement_merchants_are_named_and_regular(self):
        # review round 16, reviewer V: "GROCERY OUTLET #926", "#627", "CAFE 394" with a new
        # number on almost every line
        import re
        generic = re.compile(r"GROCERY OUTLET|FUEL STOP|HARDWARE STORE|PHARMACY #\d{3}\b|CAFE \d|UTILITY CO |CELL PHONE AUTOPAY")
        seen = 0
        for it in self.items:
            for body in split_documents(it["text"]):
                if "Statement period:" not in body:
                    continue
                seen += 1
                self.assertIsNone(generic.search(body), generic.search(body))
                stores = set(re.findall(r"#\d{4}\b", body))
                self.assertLessEqual(len(stores), 5, stores)
        self.assertGreater(seen, 100)

    def test_employer_letter_follows_the_application(self):
        # review round 16, reviewer V: letters dated two to three weeks before the application
        import datetime as dt
        seen = 0
        for it in self.items:
            docs = it["target"]["documents"]
            app = next(d["date"] for d in docs if d["type"] == "application_summary")
            stubs = [d["date"] for d in docs if d["type"] == "pay_stub" and d["date"] != UNKNOWN]
            for d in docs:
                if d["type"] != "employer_letter" or d["date"] == UNKNOWN or app == UNKNOWN:
                    continue
                seen += 1
                gap = (dt.date.fromisoformat(d["date"]) - dt.date.fromisoformat(app)).days
                # a few days on, moved to the next bank day (round 19: no weekend letters)
                self.assertTrue(1 <= gap <= 10, (app, d["date"]))
                self.assertTrue(all(s <= d["date"] for s in stubs), (stubs, d["date"]))
        self.assertGreater(seen, 20)

    def test_wrapped_values_cite_the_earliest_document_that_states_them(self):
        # review round 17, b-extract-r3train-1470: a cover note first in the packet named the
        # business, but gold cited the application (document 2)
        from fsi_data.round3.packet import appears
        layouts, cited_cover = set(), 0
        for it in self.items + items(200, tag="earliest"):
            t = it["target"]
            bodies = [b.split("\n", 1)[1] for b in split_documents(it["text"])]
            layouts.add(it["meta"]["layout"])
            for field, kind in (("business_name", "name"), ("loan_amount_requested", "amount"), ("note_date", "date")):
                node = t[field]
                if node["value"] == UNKNOWN:
                    continue
                k = node["source_document"]
                for j in range(1, k):
                    states = (node["value"] in " ".join(bodies[j - 1].split()) if kind == "name"
                              else appears(node["value"], bodies[j - 1], kind))
                    self.assertFalse(states, (field, node, j))
                if field == "business_name" and t["documents"][k - 1]["type"] == "cover_note":
                    cited_cover += 1
        self.assertEqual(layouts, set(m.LAYOUTS))
        self.assertGreater(cited_cover, 10)

    def test_owner_titles_fit_the_entity_and_one_control_person(self):
        # review round 17, -1470: a "Corp." with a managing member, a partner and members, and a
        # 7.5% member as control person while the 50% managing member was not
        import re
        seen = 0
        for it in self.items:
            t = it["target"]
            if t["business_name"]["value"] == UNKNOWN:
                continue
            seen += 1
            llc = t["business_name"]["value"].endswith("LLC")
            bad = {"President", "Vice President", "Secretary", "Treasurer", "Shareholder", "Director"} if llc \
                else {"Managing member", "Member", "Manager", "Partner"}
            for body in split_documents(it["text"]):
                if "CERTIFICATION REGARDING BENEFICIAL OWNERS" in body:
                    titles = {c.strip() for ln in body.splitlines() if ln.count("|") >= 3
                              for c in ln.split("|")[1:2]} - {"Title"}
                    self.assertTrue(titles, body)
                    self.assertFalse(titles & bad, (llc, titles))
                    self.assertNotIn("Partner", " ".join(titles))
                if "Position: Owner and" in body:
                    self.assertIn("managing member" if llc else "president", body)
            owners = t["beneficial_owners"]
            if owners:
                self.assertEqual(owners[0]["control_person"], "yes")
                self.assertTrue(all(o["control_person"] != "yes" for o in owners[1:]), owners)
        self.assertGreater(seen, 30)

    def test_note_signing_on_a_bank_day(self):
        # review round 17, -1470: note signing booked for a Sunday
        seen = 0
        for it in self.items + items(200, tag="note"):
            v = it["target"]["note_date"]["value"]
            if v == UNKNOWN:
                continue
            seen += 1
            self.assertTrue(m.bank_day(m._dt.date.fromisoformat(v)), v)
        self.assertGreater(seen, 50)

    def test_monthly_housing_payment_in_every_month_of_the_statement(self):
        # review round 17, -1470: a 12/03 to 01/02 statement with no mortgage payment on the 3rd
        seen = 0
        for it in self.items:
            pr = it["meta"]["payroll"]
            if pr["housing"] not in ("Rent", "Own with mortgage"):
                continue
            start, end = (m._dt.date.fromisoformat(x) for x in pr["bank_period"])
            months = round((end - start).days / 30.4)
            body = next(b for b in split_documents(it["text"]) if "Statement period:" in b)
            key = "RENT PMT" if pr["housing"] == "Rent" else "PAYMENT"
            rows = [ln for ln in body.splitlines() if key in ln and (pr["housing"] == "Rent" or "MORTGAGE" in ln.upper()
                                                                      or "HOME LOANS" in ln.upper())]
            seen += 1
            self.assertGreaterEqual(len(rows), months - 1, (pr, rows))
            self.assertGreaterEqual(len(rows), 1, (pr, rows))
        self.assertGreater(seen, 30)


class Round19Tests(unittest.TestCase):
    """Generator 1.7.2 fixes for the draw-9 KYC findings (reviewer AF)."""

    @classmethod
    def setUpClass(cls):
        cls.items = items(400, tag="r19")

    @staticmethod
    def _app_blocks(it):
        body = next(b for b in split_documents(it["text"]) if "Application reference:" in b)
        blocks, cur = [], None
        for ln in body.splitlines():
            if ln.startswith(("Guarantor ", "Primary applicant", "Co-applicant")):
                cur = {}
                blocks.append(cur)
            elif cur is not None and ln.startswith("  ") and ": " in ln:
                k, v = ln.strip().split(": ", 1)
                cur[k] = v
        return blocks

    def test_joint_account_only_for_one_address(self):
        # 2251 and 0172: guarantors in two states sharing one joint account and one rent
        seen = 0
        for it in self.items:
            blocks = self._app_blocks(it)
            if len(blocks) < 2:
                continue
            bank = next(b for b in split_documents(it["text"]) if "Statement period:" in b)
            holder = next(ln for ln in bank.splitlines() if ln.startswith("Account holder(s):"))
            if blocks[0]["City / State / ZIP"] != blocks[1]["City / State / ZIP"] or \
                    blocks[0]["Home address"] != blocks[1]["Home address"]:
                seen += 1
                self.assertNotIn(" and ", holder, holder)
        self.assertGreater(seen, 10)

    def test_owner_titles_match_the_certification_and_owners_are_salaried(self):
        # 2251 and 1297: "Owner and president" twice against one President and one Treasurer
        seen = 0
        for it in self.items:
            t = it["target"]
            if t["business_name"]["value"] == UNKNOWN or not t["beneficial_owners"]:
                continue
            blocks = self._app_blocks(it)
            bo = next(b for b in split_documents(it["text"]) if "CERTIFICATION REGARDING" in b)
            for a in blocks:
                pos = a["Position"]
                self.assertTrue(pos.startswith("Owner and "), pos)
                title = pos[len("Owner and "):]
                self.assertTrue(any(ln.split(" | ")[1].strip().lower() == title for ln in bo.splitlines()
                                    if ln.count(" | ") == 3), (pos, bo))
            for b in split_documents(it["text"]):
                if "Earnings | Hours" in b:
                    self.assertNotIn("Overtime", b)
                    self.assertNotIn("Pay frequency: WEEKLY", b.upper().replace("BI-WEEKLY", "").replace("BIWEEKLY", ""))
            seen += 1
        self.assertGreater(seen, 20)

    def test_every_guarantor_is_an_owner_with_a_share(self):
        seen = 0
        for it in self.items:
            t = it["target"]
            if t["business_name"]["value"] == UNKNOWN or len(t["applicants"]) < 2:
                continue
            seen += 1
            for i in range(len(t["applicants"])):
                o = t["beneficial_owners"][i]
                self.assertNotEqual(o["ownership_percent"], UNKNOWN, o)
        self.assertGreater(seen, 5)

    def test_employer_letters_on_bank_days(self):
        # 0740: an HR letter dated Saturday 2026-12-05
        seen = 0
        for it in self.items:
            for d in it["target"]["documents"]:
                if d["type"] == "employer_letter" and d["date"] != UNKNOWN:
                    seen += 1
                    self.assertTrue(m.bank_day(m._dt.date.fromisoformat(d["date"])), d)
        self.assertGreater(seen, 20)

    def test_consolidation_wording_and_amount_fit_the_debts(self):
        # 0527: "two credit card balances" with one card, and more asked than all debts
        seen = 0
        for it in self.items:
            app = next(b for b in split_documents(it["text"]) if "Application reference:" in b)
            purpose = next(ln for ln in app.splitlines() if ln.startswith("Purpose:"))
            rows = [ln.split(" | ") for ln in app.splitlines() if ln.count(" | ") == 3 and "Creditor" not in ln
                    and not ln.startswith("-")]
            kinds = [r[1].strip() for r in rows]
            if "Consolidate two credit card balances" in purpose:
                self.assertEqual(kinds.count("Credit card"), 2, rows)
            self.assertNotIn("Relocation for a new job", purpose)
            if it["target"]["loan_purpose"]["value"] == "debt_consolidation":
                seen += 1
                owed = sum(float(r[2].replace(",", "")) for r in rows if r[1].strip() != "Mortgage")
                asked = float(it["target"]["loan_amount_requested"]["value"])
                self.assertLessEqual(asked, owed * 1.02 + 100, (purpose, rows, asked))
        self.assertGreater(seen, 10)

    def test_at_most_one_applicant_named_by_initial(self):
        # 0527: both applicants named by initials only
        import re
        for it in self.items:
            names = [b["Name"] for b in self._app_blocks(it)]
            self.assertLessEqual(sum(bool(re.match(r"^[A-Z]\. ", n)) for n in names), 1, names)


def test_business_loans_buy_business_vehicles_and_big_owners_guarantee():
    """Review round 20 (b-extract-r3train-0576): a $646,000 small business term loan for "New car
    purchase", and a 60% owner who was neither guarantor nor identified."""
    from fsi_data.common import derive_rng
    from fsi_data.round3 import kyc_loan as k
    seen = 0
    for i in range(300):
        it = k.GENERATORS[("b-extract", "kyc_loan")](derive_rng(204, "kyc-biz", str(i)))
        assert k.check("b-extract", "kyc_loan", it) == []
        if "Small business term loan" not in it["text"]:
            continue
        seen += 1
        for t in ("New car purchase", "Purchase of a used vehicle", "Wedding costs", "Funeral expenses"):
            assert f"Purpose: {t}" not in it["text"]
        apps = [a["full_name"]["value"].lower() for a in it["target"]["applicants"]]
        for o in it["target"]["beneficial_owners"]:
            pct = o["ownership_percent"]
            if pct not in ("UNKNOWN", "") and float(pct) >= 25:
                assert any(o["name"].split()[-1].lower() in a for a in apps), (o, apps)
    assert seen > 30
