"""Offline tests for the round-3 submission packets (T82). Run from data/generators:
    python -m pytest -q tests/test_round3_submission.py
"""

import json
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jsonschema import Draft202012Validator  # noqa: E402

from fsi_data.common import SCHEMA_DIR, derive_rng  # noqa: E402
from fsi_data.round3 import submission as S  # noqa: E402
from fsi_data.round3.packet import HEADER_RE, split_documents  # noqa: E402

KEYS = sorted(S.GENERATORS)


def items(key, n, seed=11):
    fn = S.GENERATORS[key]
    return [fn(derive_rng(seed, "t82-test", *key, str(i))) for i in range(n)]


class SubmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = {key: items(key, 200) for key in KEYS}

    def test_deterministic_by_seed(self):
        for key in KEYS:
            a = items(key, 20, seed=5)
            b = items(key, 20, seed=5)
            self.assertEqual(json.dumps(a, sort_keys=True, default=str), json.dumps(b, sort_keys=True, default=str))
            c = items(key, 20, seed=6)
            self.assertNotEqual([x["text"] for x in a], [x["text"] for x in c])

    def test_targets_match_schema(self):
        for key in KEYS:
            schema = json.loads((SCHEMA_DIR / "round3" / f"{key[0]}.{key[1]}.schema.json").read_text(encoding="utf-8"))
            v = Draft202012Validator(schema)
            for it in self.items[key]:
                errs = [e.message for e in v.iter_errors(it["target"])]
                self.assertEqual(errs, [], key)

    def test_check_is_clean(self):
        for key in KEYS:
            for it in self.items[key]:
                self.assertEqual(S.check(key[0], key[1], it), [], key)

    def test_packet_shape(self):
        for it in self.items[("b-extract", "submission")]:
            heads = HEADER_RE.findall(it["text"])
            self.assertTrue(3 <= len(heads) <= 5)
            self.assertEqual([int(k) for k, _, _ in heads], list(range(1, len(heads) + 1)))
            t = it["target"]
            self.assertTrue(5 <= len(t["locations"]) <= 40)
            self.assertTrue(0 <= len(t["losses"]) <= 30)
            # Input plus output stays inside the context budget (about 4 chars per token).
            self.assertLess(len(it["text"]) + len(json.dumps(t)), 40_000)

    def test_totals_reconcile_with_rows(self):
        for it in self.items[("b-extract", "submission")]:
            t = it["target"]
            b = sum(float(r["building_value"]) for r in t["locations"])
            c = sum(float(r["contents_value"]) for r in t["locations"])
            e = sum(float(r["business_income_value"]) for r in t["locations"])
            p = sum(float(r["paid"]) for r in t["losses"])
            r_ = sum(float(r["reserved"]) for r in t["losses"])
            tot = t["totals"]
            self.assertEqual(tot["total_insured_value"], f"{b + c + e:.2f}")
            self.assertEqual(tot["total_incurred"], f"{p + r_:.2f}")
            self.assertEqual(tot["location_count"], str(len(t["locations"])))

    def test_thousands_converted(self):
        seen = 0
        for it in self.items[("b-extract", "submission")]:
            if not it["meta"]["thousands"]:
                continue
            seen += 1
            sov = split_documents(it["text"])[1]
            self.assertIn("000s", sov)
            for r in it["target"]["locations"]:
                self.assertEqual(float(r["building_value"]) % 1000, 0)
        self.assertGreater(seen, 10)

    def test_conflicts_are_recorded(self):
        rules = set()
        for it in self.items[("b-extract", "submission")]:
            ops = it["meta"]["noise_ops"]
            cons = it["target"]["consistency"]
            if "correction" in ops:
                self.assertTrue(any(c["rule"] == "latest_correction_wins" for c in cons))
            if "revaluation" in ops:
                self.assertTrue(any(c["rule"] == "latest_valuation_wins" for c in cons))
            rules.update(c["rule"] for c in cons)
        self.assertEqual(rules, {"latest_correction_wins", "latest_valuation_wins"})

    def test_lob_distractors_not_coded(self):
        multi = 0
        for it in self.items[("b-code", "lob")]:
            codes = it["target"]["code"]
            multi += len(codes) > 1
            for c in it["meta"]["kept_elsewhere"]:
                self.assertNotIn(c, codes)
        self.assertTrue(0.30 <= multi / len(self.items[("b-code", "lob")]) <= 0.50)

    def test_peril_codes_from_loss_rows(self):
        for it in self.items[("b-code", "peril")]:
            st_codes = it["target"]["code"]
            self.assertEqual(st_codes, sorted(set(st_codes)))
            self.assertEqual(bool(st_codes), it["meta"]["losses"] > 0)

    def test_no_rules_output_in_extract_target(self):
        for it in self.items[("b-extract", "submission")]:
            keys = json.dumps(it["target"])
            for bad in ("deadline", "regulation", "timely", "threshold"):
                self.assertNotIn(bad, keys)

    def test_realism_rules_from_review(self):
        """Root causes from the round-3 realism review (evidence/round3/realism-review-b.md)."""
        sub = self.items[("b-extract", "submission")]
        for it in sub:
            text = it["text"]
            self.assertNotIn("for renewal", text)
            self.assertNotIn("customer's email", text)
            self.assertNotIn("Employee theft", text)
            # Policy prefixes match the line of each loss run.
            for doc in split_documents(text):
                head = doc.splitlines()[0]
                if "loss run" in head:
                    line = next(c for c, nm in S.LINE_LABEL.items() if head.split(": ", 1)[1].startswith(nm))
                    pol = doc.split("Policy: ", 1)[1].split()[0]
                    self.assertTrue(any(pol.startswith(p) and pol[len(p):].isdigit() for p in S.POLICY_PREFIX[line]),
                                    (head, pol))
            # Construction, year built and storeys fit together.
            for r in it["target"]["locations"]:
                most, first = S._CONSTRUCTION_LIMITS[r["construction"]]
                if r["stories"] != "UNKNOWN":
                    self.assertLessEqual(int(r["stories"]), most, r)
                if r["year_built"] != "UNKNOWN":
                    self.assertGreaterEqual(int(r["year_built"]), first, r)
            # Umbrella sits over a liability line.
            if "LOB-UMB" in it["meta"]["lines"]:
                self.assertIn("LOB-GL", it["meta"]["lines"])
            # Property rate per 100 of TIV stays in a realistic band.
            if it["meta"]["cp_rate"] is not None:
                self.assertTrue(0.10 <= it["meta"]["cp_rate"] <= 0.40)

    def test_occupancies_fit_the_business(self):
        main = {"Restaurants": "Restaurant", "Cold Storage": "Cold Storage", "Hardware": "Retail Store"}
        counts = {k: [0, 0] for k in main}
        for it in self.items[("b-extract", "submission")]:
            for k, occ in main.items():
                if f" {k} " in it["target"]["insured_name"]["value"] + " ":
                    for r in it["target"]["locations"]:
                        counts[k][0] += r["occupancy"] == occ
                        counts[k][1] += 1
        for k, (hit, n) in counts.items():
            if n:
                self.assertGreater(hit / n, 0.5, k)

    def test_cause_table_is_one_to_one(self):
        causes = [c for line in S.CAUSES.values() for cs in line.values() for c in cs]
        self.assertEqual(len(causes), len(set(causes)))
        perils = S._taxonomy("perils")
        for line in S.CAUSES.values():
            for code in line:
                self.assertIn(code, perils)


    def test_one_print_format_per_carrier(self):
        # Review round 13: one carrier report mixed "C", "Closed" and "REOPEN", "$" on
        # some cells only, and claim numbers with and without a hyphen.
        import re
        for key in KEYS:
            for it in self.items[key]:
                for doc in it["text"].split("=== Document")[1:]:
                    if "LOSS RUN REPORT" not in doc or "CLAIM DETAIL" not in doc:
                        continue
                    detail = doc.split("CLAIM DETAIL", 1)[1]
                    words = set(re.findall(r"\b(Closed|CLOSED|Open|OPEN|Reopened|REOPEN)\b", detail))
                    self.assertLessEqual(len({w.isupper() for w in words}), 1, words)
                    claims = re.findall(r"\b[A-Z]{2,3}-?\d{6}\b", detail)
                    self.assertLessEqual(len({"-" in c for c in claims}), 1, claims)


    def test_requested_lines_have_material(self):
        # Review round 13 (b-extract-r3train-0795, -r3val-0025): a GL and WC request came with
        # only a property schedule and wind/flood notes; a cyber request had no cyber material.
        exposure = {"LOB-GL": "General liability:", "LOB-WC": "Workers compensation: estimated annual payroll",
                    "LOB-CA": "Commercial auto:", "LOB-IM": "Inland marine:", "LOB-CY": "Cyber:",
                    "LOB-UMB": "Umbrella: over the"}
        for key in KEYS:
            for it in self.items[key]:
                email = split_documents(it["text"])[0]
                lines = it["meta"]["lines"]
                for c in lines:
                    if c in exposure:
                        self.assertIn(exposure[c], email, c)
                    if c in S.LOSS_RUN_LINES:
                        heads = [d.splitlines()[0] for d in split_documents(it["text"])]
                        has_run = any(f"{S.LINE_LABEL[c]} loss run" in h for h in heads)
                        self.assertTrue(has_run or "will follow" in email, c)
                if "LOB-CP" not in lines:
                    self.assertNotIn("wind deductible", email)
                    self.assertNotIn("FEMA", email)

    def test_loss_descriptions_vary_and_fit(self):
        # Review round 13: 19 GL claims with two descriptions; basement sewer backups at
        # tilt-up warehouses; frozen pipes in summer.
        import collections
        freeze = set(S.CAUSES["LOB-CP"]["PRL-WTH-08"])
        in_season = out_season = 0
        for it in self.items[("b-extract", "submission")]:
            rows = it["target"]["losses"]
            if len(rows) >= 6:
                top = collections.Counter(r["cause"] for r in rows).most_common(1)[0][1]
                self.assertLessEqual(top, max(3, len(rows) // 3), [r["cause"] for r in rows])
            if any(r["cause"] == "Sewer backup in basement" for r in rows):
                self.assertTrue(any(loc["occupancy"] in S._BASEMENT_OCC and loc["construction"] not in S._SLAB
                                    for loc in it["target"]["locations"]))
            for r in rows:
                if r["cause"] in freeze:
                    if int(r["date_of_loss"][5:7]) in (12, 1, 2, 3):
                        in_season += 1
                    else:
                        out_season += 1
        self.assertGreater(in_season, 0)
        self.assertLessEqual(out_season, 0.05 * (in_season + out_season))

    def test_losses_fit_the_premium(self):
        # Review round 13 (b-code-r3train-2302): $1.69M incurred against an $87,900 premium.
        line_of = {c: line for line, codes in S.CAUSES.items() for cs in codes.values() for c in cs}
        for i in range(150):
            st = S._build(derive_rng(13, "premium", str(i)))
            by_line = {}
            for r in st["target"]["losses"]:
                ln = line_of[r["cause"]]
                by_line[ln] = by_line.get(ln, 0.0) + float(r["paid"]) + float(r["reserved"])
            for ln, inc in by_line.items():
                self.assertLessEqual(inc, 1.6 * st["premiums"][ln] * st["years"] + 15000, (ln, inc, st["premiums"][ln]))

    def test_limits_and_names_fit(self):
        # Review round 13 (b-extract-r3val-0025): a $69.6M aggregate on a $54.8M TIV, and a
        # producer who shared the insured's surname.
        import re
        for it in self.items[("b-extract", "submission")]:
            email = split_documents(it["text"])[0]
            tiv = float(it["target"]["totals"]["total_insured_value"])
            m = re.search(r"and \$([\d,]+) in the annual aggregate", email)
            if m:
                self.assertLessEqual(float(m.group(1).replace(",", "")), tiv * 1.05)
            surname = it["target"]["insured_name"]["value"].split()[0]
            body = email.split("Thanks,", 1)[1].strip().lstrip("> ").splitlines()[0]
            self.assertNotEqual(body.split()[-1], surname)
            hi = re.search(r"Hi (\w+),", email)
            self.assertIsNotNone(hi)

    def test_contents_fit_the_occupancy(self):
        # Reviewer H: plants and stores carried a few percent of the building value in contents.
        heavy = {"Retail Store", "Light Manufacturing", "Machine Shop", "Food Processing", "Cold Storage"}
        for it in self.items[("b-extract", "submission")]:
            if " Properties " in it["target"]["insured_name"]["value"] + " ":
                continue
            corr = it["meta"]["correction"]
            for i, r in enumerate(it["target"]["locations"]):
                if r["occupancy"] in heavy and not (corr and corr["index"] == i):
                    self.assertGreaterEqual(float(r["contents_value"]), 0.3 * float(r["building_value"]) - 1000, r)


if __name__ == "__main__":
    random.seed(0)
    unittest.main()


def test_ice_slips_happen_in_winter():
    # Review round 14 (b-code-r3train-1075): "Customer slipped on ice at entrance" in June.
    import datetime as dt
    seen = 0
    for i in range(300):
        rng = derive_rng(7, "ice", str(i))
        terms = [dt.date(2023, 4, 1), dt.date(2024, 4, 1), dt.date(2025, 4, 1), dt.date(2026, 4, 1)]
        for row in S._losses(rng, "LOB-GL", terms, dt.date(2026, 3, 1), 8, set()):
            if row["cause"] == "Customer slipped on ice at entrance":
                seen += 1
                assert row["date"].month in S.CAUSE_MONTHS[row["cause"]], row
    assert seen > 20


def test_flood_quake_sublimit_never_above_loss_limit():
    # Review round 14: the aggregate was always double the occurrence limit. Draw-6 reviewers
    # U and V (b-code-r3train-1110, b-extract-r3train-1355): a flood aggregate above the loss
    # limit. Now the cat sublimit is the same figure or a smaller round one, and it varies.
    import re
    ratios = []
    for key in KEYS:
        for it in items(key, 300, seed=13):
            m = re.search(r"loss limit of \$([\d,]+\.\d\d) per occurrence.*?(?:sublimited to|sublimit of) "
                          r"\$([\d,]+\.\d\d)", it["text"])
            if m:
                occ, sub = (float(x.replace(",", "")) for x in m.groups())
                assert sub < occ, (occ, sub)
                ratios.append(round(sub / occ, 2))
            elif "annual aggregate at the same figure" in it["text"] or "aggregate of the same amount" in it["text"]:
                ratios.append(1.0)
            assert "in the annual aggregate for flood" not in it["text"]
    assert len(ratios) > 20 and len(set(ratios)) > 3, ratios[:20]


def _industry(st):
    name = st["target"]["insured_name"]["value"]
    return next(w for w, _ in S.INDUSTRY if f" {w} " in name)


def test_inland_marine_losses_fit_the_insured():
    # Draw-6 reviewer V (b-extract-r3train-0806): a warehousing and 3PL insured with an
    # excavator, a scissor lift and a generator stolen from a pickup on its inland marine run.
    contractor = {c for cs in S.CAUSES["LOB-IM"].values() for c in cs
                  if set(S.CAUSE_TRADES[c]) <= set(S.IM_CONTRACTOR)}
    assert "Excavator damaged by operator error" in contractor
    seen = 0
    for seed in range(400):
        st = S._build(random.Random(seed))
        ind = _industry(st)
        for r in st["target"]["losses"]:
            c = r["cause"]
            if c in S.CAUSE_TO_PERIL and any(c in cs for cs in S.CAUSES["LOB-IM"].values()):
                seen += 1
                assert ind in S.CAUSE_TRADES[c], (ind, c)
                if ind not in S.IM_CONTRACTOR:
                    assert c not in contractor, (ind, c)
        if ind not in S.IM_CONTRACTOR:
            assert "contractors equipment" not in st["text"].lower(), ind
            assert "Equipment Floater" not in st["text"], ind
    assert seen > 20


def test_payroll_fits_the_values_at_risk():
    # Draw-6 reviewer V: USD 683M of TIV against USD 5.3M of payroll for 16 warehouses.
    import re
    seen = 0
    for seed in range(400):
        st = S._build(random.Random(seed))
        m = re.search(r"estimated annual payroll \$([\d,]+)\.\d\d", st["text"])
        if not m:
            continue
        payroll = float(m.group(1).replace(",", ""))
        tiv = float(st["target"]["totals"]["total_insured_value"])
        lo, hi = S.TIV_PER_PAYROLL[_industry(st)]
        # A broker correction moves one value by up to 60%; rounding moves payroll a little.
        assert lo * 0.6 <= tiv / payroll <= hi * 1.7, (_industry(st), tiv, payroll)
        seen += 1
    assert seen > 20


def test_one_sprinkler_convention_per_schedule():
    # Draw-6 reviewer U (b-code-r3train-1189): seven sprinkler conventions in eight rows.
    # One convention per schedule, or a second one for a block of rows at the end.
    import itertools
    vals = [set(st.values()) for st in S.SPRINKLER_STYLES]
    for seed in range(150):
        locs = S._locations(random.Random(seed), 12, "Logistics")
        for r in locs:
            r["year_built_shown"], r["stories_shown"] = r["year_built"], r["stories"]
            r["building_shown"], r["contents_shown"], r["bi_shown"] = r["building"], r["contents"], r["bi"]
        body = S._sov_doc(random.Random(seed), locs, False, "classic", False, False, False, "X Logistics Inc.")[0]
        cells = [c[6] for c in S._sov_cells(body).values()]
        assert len(cells) == 12
        assert any(set(cells) <= a | b for a, b in itertools.combinations(vals, 2)), cells


def test_large_payroll_runs_list_lost_time_claims():
    # Payroll now follows the values, so a large account's carrier run lists lost-time
    # claims only and says so, rather than dropping the WC run.
    seen = 0
    for seed in range(400):
        st = S._build(random.Random(seed))
        if "lost-time (indemnity) claims only" in st["text"]:
            seen += 1
            assert "Workers compensation: estimated annual payroll" in st["text"]
    assert seen > 3


def _wc_facts(text):
    """(payroll, mod, claim count) for a packet that states WC payroll and has a WC loss run."""
    import re
    m = re.search(r"Workers compensation: estimated annual payroll \$([\d,]+)\.\d\d .*?experience mod (\d\.\d\d)", text)
    if not m or "LOSS RUN REPORT - WORKERS COMPENSATION" not in text:
        return None
    run = text.split("LOSS RUN REPORT - WORKERS COMPENSATION", 1)[1].split("=== Document", 1)[0]
    # Claim numbers are protected from scan noise; the footer is not.
    n = 0 if "No claims reported" in run else len(set(re.findall(r"\bWC-?\d{6}\b", run)))
    return float(m.group(1).replace(",", "")), float(m.group(2)), n


def test_wc_claims_and_mod_fit_payroll():
    # Review round 14 (b-code-r3train-1812): USD 11.7M of warehouse and driver payroll,
    # "No claims reported" for three years, and a debit mod of 1.09.
    facts = []
    for key in (("b-code", "lob"), ("b-extract", "submission")):
        for it in items(key, 400, seed=17):
            f = _wc_facts(it["text"])
            if f:
                facts.append(f)
    assert len(facts) > 15, len(facts)
    for payroll, mod, n in facts:
        if n == 0:
            assert mod <= 1.0, (payroll, mod)
            assert payroll < 3_000_000, (payroll, mod)
        # Claims scale with payroll: at least one claim per USD 2.5M of payroll over the run.
        assert n >= payroll / 2_500_000 or n >= 10, (payroll, mod, n)
    assert any(m > 1.0 for _, m, _ in facts) and any(m < 1.0 for _, m, _ in facts)


def test_fit_mod_credit_without_claims():
    import datetime as dt
    for i in range(50):
        rng = derive_rng(3, "mod", str(i))
        exp = {"mod": 1.15, "wc_freq": 0.6, "lines": ["Workers compensation: ...; experience mod 1.15."]}
        prem = {"LOB-WC": 20000.0}
        S._fit_mod(rng, exp, prem, {"terms": [dt.date(2023, 1, 1)] * 3, "losses": []})
        assert exp["mod"] <= 0.98 and f"experience mod {exp['mod']:.2f}." in exp["lines"][0]


def test_auto_losses_fit_operations():
    # Review round 14 (b-code-r3train-0970): a property lessor with auto losses "at job site"
    # and "in customer lot" and five box trucks.
    import datetime as dt
    terms = [dt.date(2023, 4, 1), dt.date(2024, 4, 1), dt.date(2025, 4, 1)]
    for ind in ("Properties", "Restaurants"):
        for i in range(60):
            rng = derive_rng(9, "auto", ind, str(i))
            for row in S._losses(rng, "LOB-CA", terms, dt.date(2026, 3, 1), 12, set(), None, ind):
                assert "job site" not in row["cause"] and "customer lot" not in row["cause"], (ind, row["cause"])
                assert "Box truck" not in row["cause"] and "from yard" not in row["cause"], (ind, row["cause"])
            ex = S._exposures(rng, ind, 8, 2e7, ["LOB-CA"], [])
            line = next(x for x in ex["lines"] if x.startswith("Commercial auto"))
            assert "box trucks" not in line and ("under 25 miles" in line or "under 50 miles" in line), line


def test_not_at_fault_auto_claims_are_small():
    import datetime as dt
    terms = [dt.date(2023, 4, 1), dt.date(2024, 4, 1), dt.date(2025, 4, 1)]
    seen = 0
    for i in range(80):
        rng = derive_rng(4, "naf", str(i))
        for row in S._losses(rng, "LOB-CA", terms, dt.date(2026, 3, 1), 12, set(), None, "Logistics"):
            if row["cause"] in ("Insured vehicle rear-ended at light", "Insured van rear-ended in traffic",
                                "Claimant rear-ended insured van, subrogation recovered"):
                seen += 1
                assert row["paid"] + row["reserved"] <= 4000, row
    assert seen > 10


def test_stock_broker_lines_are_gone_and_conditional():
    # Review round 14: the same four broker lines in every submission, whatever the facts.
    import datetime as dt
    stock = ["Coastal exposure limited to one location; wind deductible 2% acceptable.",
             "Insured carries its own maintenance staff and a written loss control program.",
             "Values were trended this year; the insured will sign a statement of values.",
             "Loss runs are currently valued; let me know if you need anything else."]
    for it in items(("b-extract", "submission"), 150, seed=21):
        for s in stock:
            assert s not in it["text"], s
    for i in range(40):
        rng = derive_rng(5, "notes", str(i))
        locs = [{"addr": {"state": "OH"}, "address": "1 Main St, Sampleton, OH 00001"}] * 5
        assert not any("named storm" in n or "wind deductible" in n for n in S._property_notes(rng, locs, "Hardware"))
        stale = [{"line": "LOB-GL", "valuation": dt.date(2025, 11, 30)}]
        line = S._closing_line(rng, stale, dt.date(2026, 3, 20), "iso")
        assert "currently valued" not in line and "within the last 90 days" not in line, line


def test_building_values_fit_floor_area():
    # Draw-4 reviewer M: a six-storey office with a USD 376,000 building value.
    for i in range(40):
        rng = derive_rng(6, "bldg", str(i))
        for r in S._locations(rng, 20, "Properties"):
            lo_a, lo_r = S.FLOOR_AREA[r["occupancy"]][0], S.COST_PSF[r["occupancy"]][0]
            floor = lo_a * int(r["stories"]) * lo_r * 0.8 - 1000
            assert r["building"] >= floor, (r["occupancy"], r["stories"], r["building"])


def test_regional_insureds_cluster():
    # Draw-4 reviewer M: six restaurants, one in each of six distant states.
    clusters = [set(c) for c in S.STATE_CLUSTERS]
    for i in range(60):
        rng = derive_rng(8, "states", str(i))
        states = {r["addr"]["state"] for r in S._locations(rng, 8, "Restaurants")}
        assert any(states <= c for c in clusters), states


def test_equipment_rental_fleet_has_inland_marine_line():
    # Draw-4 reviewer M: an equipment rental firm with no inland marine line anywhere.
    seen = 0
    for it in items(("b-code", "lob"), 300, seed=23):
        if "construction equipment rental yards" in it["text"]:
            seen += 1
            assert "LOB-IM" in it["meta"]["lines"] or "LOB-IM" in it["meta"]["kept_elsewhere"]
            if "LOB-IM" not in it["meta"]["lines"]:
                assert "inland marine" in it["text"].lower()
    assert seen > 10


def test_schedule_is_mostly_the_insureds_own_operations():
    # Draw-5 reviewer Q (b-code-r3train-0461): a restaurant group with 7 restaurants of 13, a
    # food plant holding half the values, multi-storey offices and vacant buildings.
    for ind in S.CORE_OCC:
        for i in range(30):
            rng = S.random.Random(f"occ-{ind}-{i}")
            n = rng.randint(5, 40)
            locs = S._locations(rng, n, ind)
            core = [r for r in locs if r["occupancy"] in S.CORE_OCC[ind]]
            support = [r for r in locs if r["occupancy"] not in S.CORE_OCC[ind]]
            assert len(core) >= n - 3 and len(core) > n / 2, (ind, [r["occupancy"] for r in locs])
            assert len({r["occupancy"] for r in support}) == len(support)
            assert all(r["occupancy"] != "Vacant" for r in locs)
            assert all(int(r["stories"]) <= 2 for r in support)
            if core and support:
                assert max(r["bi"] for r in support) <= max(r["bi"] for r in core) or max(r["bi"] for r in core) == 0
            for r in locs:
                assert not (r["construction"] == "Frame" and r["occupancy"] in S._INDUSTRIAL), r
                if r["building"] > 15_000_000:
                    assert r["sprinklered"] != "no", r


def test_covering_email_names_support_sites():
    for it in items(("b-code", "peril"), 150, seed=31):
        if "casual dining restaurants" in it["text"] and "Food Processing" in it["text"]:
            assert "commissary kitchen" in it["text"]


def test_weather_losses_fit_state_and_season():
    # Draw-5 reviewer Q (b-code-r3train-0509): hail on 2 March and mid-April in Minnesota.
    import datetime as dt
    terms = [dt.date(2021, 3, 1), dt.date(2022, 3, 1), dt.date(2023, 3, 1), dt.date(2024, 3, 1), dt.date(2025, 3, 1)]
    for state in ("MN", "TX", "AZ", "GA"):
        locs = [{"addr": {"state": state}, "occupancy": "Warehouse", "construction": "Metal Building",
                 "sprinklered": "yes"}] * 6
        seen = 0
        for i in range(120):
            rng = S.random.Random(f"wx-{state}-{i}")
            for row in S._losses(rng, "LOB-CP", terms, dt.date(2026, 1, 1), 12, set(), None, "Logistics", locs):
                table = S._season_table(row["cause"], row["code"])
                if table is not None:
                    seen += 1
                    assert state in table and row["date"].month in table[state], (state, row["cause"], row["date"])
        assert seen > 20, state
    assert 3 not in S.STATE_SEASON["PRL-WTH-04"]["MN"] and 4 not in S.STATE_SEASON["PRL-WTH-04"]["MN"]
    assert "TX" not in S.STATE_SEASON["PRL-WTH-06"]


def test_loss_wordings_are_varied_and_unambiguous():
    # Draw-5 reviewer Q: "Hailstorm - skylights broken" and "Off-premises power outage, income
    # loss" word for word in packet after packet.
    flat = [c for line in S.CAUSES.values() for cs in line.values() for c in cs]
    assert len(flat) == len(set(flat))
    for code in ("PRL-WTH-04", "PRL-BIT-03", "PRL-FIR-04", "PRL-WTH-06", "PRL-EQB-02"):
        assert len(S.CAUSES["LOB-CP"][code]) >= 3, code
    for c in list(S.CAUSE_TRADES) + list(S.CAUSE_LOCS) + list(S.CAUSE_RANGE):
        assert c in S.CAUSE_TO_PERIL, c


def test_broker_risk_lines_follow_the_schedule():
    # Draw-5 reviewer Q: "No hazardous materials stored above incidental amounts", "Recent
    # acquisitions are included in the schedule" and the flood-and-earthquake loss limit as
    # stock lines in every property submission.
    stock = ["No hazardous materials stored above incidental amounts.",
             "Recent acquisitions are included in the schedule.",
             "Loss control survey from last year is available on request.",
             "Roofs replaced at the two oldest buildings in the last five years."]
    import re
    for it in items(("b-code", "peril"), 150, seed=37):
        for s in stock:
            assert s not in it["text"], s
        if "Hot work permit" in it["text"] or "hot work permit" in it["text"]:
            assert any(w in it["text"] for w in ("metal fabrication", "plastic", "printing", "equipment rental"))
    seen = 0
    for it in items(("b-extract", "submission"), 150, seed=37):
        m = re.search(r"loss limit of \$([\d,]+)\.\d\d per occurrence", it["text"])
        if m:
            seen += 1
            limit = float(m.group(1).replace(",", ""))
            top = max(sum(float(r[k]) for k in ("building_value", "contents_value", "business_income_value")
                          if r[k] != "UNKNOWN") for r in it["target"]["locations"])
            # A broker correction can raise one value by up to 60% after the email was sent.
            assert limit >= top / 1.6 - 1, (limit, top)
            if "earthquake" in it["text"].split("Lines requested")[1].split("Exposures")[0]:
                assert any(f", {s} " in it["text"] for s in ("WA", "IL"))
    assert seen > 5


def test_broker_writes_from_the_agency_domain():
    """Review round 17: brokers wrote from personal-style mailboxes (wren85@)."""
    import re as _re
    from fsi_data.common import derive_rng
    from fsi_data.round3 import submission as s
    for key, fn in s.GENERATORS.items():
        for i in range(40):
            text = fn(derive_rng(151, "agency", key[1], str(i)))["text"]
            for m in _re.finditer(r"^From: [^<\n]+<([^>]+)>\nTo: submissions@example\.com", text, _re.M):
                addr = m.group(1)
                assert addr.endswith(".example.com") and not _re.search(r"\d", addr.split("@")[0]), (key, i, addr)


def test_broker_greets_another_person_on_a_business_day():
    """Review round 19 (b-code reviewer AE): "From: Kit ... Hi Kit", and broker emails on Sundays."""
    import re as _re
    import datetime as _dt2
    from fsi_data.common import derive_rng, is_business_day
    from fsi_data.round3 import submission as s
    for key, fn in s.GENERATORS.items():
        for i in range(120):
            text = fn(derive_rng(194, "greet", key[1], str(i)))["text"]
            for m in _re.finditer(r"^From: (\w+) [^\n]*\nTo: submissions@example\.com\nDate: ([^\n]+)\n"
                                  r"Subject: [^\n]*\n\nHi (\w+),", text, _re.M):
                assert m.group(1) != m.group(3), (key, i, m.group(1))
    # the received date and the correction date are business days whatever the draw
    for i in range(300):
        rng = derive_rng(195, "days", str(i))
        eff = _dt2.date(2026, rng.choice([1, 3, 4, 6, 7, 9, 10, 12]), 1)
        from fsi_data.common import next_business_day
        received = next_business_day(eff - _dt2.timedelta(days=rng.randint(25, 75)))
        assert is_business_day(received) and is_business_day(next_business_day(received + _dt2.timedelta(days=3)))


def test_valuation_mismatch_does_not_follow_the_line_count():
    """Review round 19: an older second-run valuation fired only when a second loss run existed,
    so it marked multi-line lob packets (0.45 against 0.22). It is now drawn once per packet."""
    from fsi_data.common import derive_rng
    from fsi_data.round3 import submission as s
    fn = s.GENERATORS[("b-code", "lob")]
    n = {True: 0, False: 0}
    hit = {True: 0, False: 0}
    for i in range(600):
        it = fn(derive_rng(196, "valuation", str(i)))
        multi = len(it["target"]["code"]) > 1
        n[multi] += 1
        hit[multi] += "valuation_date_mismatch" in it["meta"]["noise_ops"]
    shares = {k: hit[k] / n[k] for k in n}
    assert min(n.values()) > 150, n
    assert abs(shares[True] - shares[False]) < 0.10, shares
    assert all(0.25 < v < 0.45 for v in shares.values()), shares


def test_loss_run_status_follows_claim_age():
    """Draw-12 b-extract-r3val-0109: a repetitive strain claim closed with 122,481.47 paid 14 days
    after the loss, and two open lost-time claims showed 0.00 paid after 3 to 4 months."""
    import datetime as dt
    wc = {c for cs in S.CAUSES["LOB-WC"].values() for c in cs}
    wc -= {c for line, codes in S.CAUSES.items() if line != "LOB-WC" for cs in codes.values() for c in cs}
    trauma = set(S.CAUSES["LOB-WC"]["PRL-WKC-02"])
    fn = S.GENERATORS[("b-extract", "submission")]
    n_wc_open = 0
    for i in range(300):
        it = fn(derive_rng(612, "loss-age", str(i)))
        for row in it["target"]["losses"]:
            age = (dt.date.fromisoformat(row["valuation_date"]) - dt.date.fromisoformat(row["date_of_loss"])).days
            if row["status"] in ("closed", "reopened"):
                assert age >= 60, (i, row)
                if row["cause"] in trauma:
                    assert age >= 365, (i, row)
            if row["status"] == "open" and row["cause"] in wc and age > 30:
                n_wc_open += 1
                assert float(row["paid"]) > 0, (i, row)
    assert n_wc_open > 20, n_wc_open


def test_workers_comp_notes_fit_the_trade():
    """Draw-12 b-extract-r3val-0109: forklift operators in a restaurant group's risk details."""
    fn = S.GENERATORS[("b-extract", "submission")]
    seen = 0
    for i in range(300):
        text = fn(derive_rng(613, "wc-notes", str(i)))["text"]
        if S.WC_FORKLIFT_NOTE in text:
            seen += 1
            assert "restaurant" not in text.lower(), i
    assert seen > 3, seen
