"""Offline tests for the data generators. Run from data/generators:
    python -m unittest discover -s tests
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fsi_data import UNKNOWN, common  # noqa: E402
from fsi_data.build import PACK_MODULES, allocate, sweep_order  # noqa: E402
from fsi_data.validate import identity_issues  # noqa: E402


class CommonTests(unittest.TestCase):
    def test_derive_rng_is_stable(self):
        a = [common.derive_rng(1, "x", "y").random() for _ in range(3)]
        b = [common.derive_rng(1, "x", "y").random() for _ in range(3)]
        self.assertEqual(a, b)
        self.assertNotEqual(common.derive_rng(1, "x").random(), common.derive_rng(2, "x").random())

    def test_allocate_sums_and_is_stable(self):
        out = allocate(300, common.DIFFICULTY_MIX)
        self.assertEqual(sum(out.values()), 300)
        self.assertEqual(out, {"adversarial": 30, "ambiguous": 45, "clean": 120, "missing": 30, "noisy": 75})
        self.assertEqual(sum(allocate(101, {"a": 1 / 3, "b": 1 / 3, "c": 1 / 3}).values()), 101)

    def test_synthetic_isin_check_digit(self):
        isin = common.synthetic_isin(random.Random(3))
        self.assertTrue(isin.startswith("ZZ") and len(isin) == 12)
        self.assertEqual(isin[-1], common._luhn_isin_check(isin[:-1]))
        # Known real-format example: US0378331005 has check digit 5.
        self.assertEqual(common._luhn_isin_check("US037833100"), "5")

    def test_identities_pass_the_validator(self):
        rng = random.Random(5)
        p = common.person(rng)
        text = " ".join([p["full"], common.phone_us(rng), common.email(rng, p), common.masked_card(rng),
                         common.card_token(rng), common.synthetic_bic(rng)])
        self.assertEqual(identity_issues(text), [])

    def test_validator_catches_real_looking_identities(self):
        self.assertTrue(identity_issues("card 4111 1111 1111 1111"))
        self.assertTrue(identity_issues("ssn 123-45-6789"))
        self.assertTrue(identity_issues("mail a@gmail.com"))
        self.assertTrue(identity_issues("call (212) 555-1234"))

    def test_check_schema(self):
        from jsonschema import Draft202012Validator
        schema = {"type": "object", "properties": {"a": common.str_or_unknown(r"\d{4}-\d{2}-\d{2}"),
                                                    "b": {"type": "string", "enum": ["x", UNKNOWN]}},
                  "required": ["a", "b"], "additionalProperties": False}
        standard = Draft202012Validator(schema)
        for good in ({"a": "2026-01-02", "b": "x"}, {"a": UNKNOWN, "b": UNKNOWN}):
            self.assertEqual(common.check_schema(good, schema), [])
            self.assertTrue(standard.is_valid(good))
        for bad in ({"a": "02/01/2026", "b": "x"}, {"a": "x2026-01-02", "b": "x"},
                    {"a": "2026-01-02", "b": "x", "c": 1}, {"a": "2026-01-02"}):
            self.assertTrue(common.check_schema(bad, schema), bad)
            self.assertFalse(standard.is_valid(bad), bad)

    def test_lowercase_noise_keeps_protected_case(self):
        self.assertEqual(common.lower_except("Reason: Funding Shortfall REF ABC123", ["Funding Shortfall", "ABC123"]),
                         "reason: Funding Shortfall ref ABC123")

    def test_business_days(self):
        import datetime as dt
        self.assertFalse(common.is_business_day(dt.date(2026, 7, 4)))          # Saturday
        self.assertFalse(common.is_business_day(dt.date(2026, 7, 3), "US"))    # Independence Day observed
        self.assertTrue(common.is_business_day(dt.date(2026, 7, 3), "UK"))
        self.assertFalse(common.is_business_day(dt.date(2026, 8, 31), "BOTH"))  # UK summer bank holiday
        self.assertEqual(common.business_days_after(dt.date(2026, 12, 24), 1, "US"), dt.date(2026, 12, 28))

    def test_ocr_noise_keeps_protected_values(self):
        rng = random.Random(7)
        text = "Amount 1,234.50 on 2026-03-04 at Sample Lane " * 5
        noisy = common.ocr_noise(rng, text, rate=0.3, protect=["1,234.50", "2026-03-04"])
        self.assertIn("1,234.50", noisy)
        self.assertIn("2026-03-04", noisy)

    def test_sweep_order_is_nested_and_spans_parents(self):
        labels = [{"code": f"C{i:03d}", "parent": f"P{i % 5}"} for i in range(60)]
        order = sweep_order(1, "p", "s", labels)
        self.assertEqual(sorted(order), sorted(x["code"] for x in labels))
        self.assertEqual(len({int(c[1:]) % 5 for c in order[:10]}), 5)
        self.assertEqual(order, sweep_order(1, "p", "s", labels))


class PackTests(unittest.TestCase):
    def test_each_pack_is_deterministic_and_schema_valid(self):
        import importlib
        from fsi_data.build import system_prompts
        for pack, modname in sorted(PACK_MODULES.items()):
            mod = importlib.import_module(modname)
            taxonomies = {}
            if mod.KIND == "code":
                taxonomies = {s: common.load_taxonomy(s) for s in sorted(set(mod.TAXONOMY.values()))}
            _, schemas = system_prompts(mod, taxonomies)
            self.assertAlmostEqual(sum(mod.SUBTASKS.values()), 1.0, places=6)
            for subtask in sorted(mod.SUBTASKS):
                for difficulty in common.DIFFICULTIES:
                    a = mod.generate_one(random.Random(11), subtask, difficulty)
                    b = mod.generate_one(random.Random(11), subtask, difficulty)
                    self.assertEqual(a, b, f"{pack}/{subtask}/{difficulty} not deterministic")
                    self.assertEqual(common.check_schema(a["target"], schemas[subtask]), [],
                                     f"{pack}/{subtask}/{difficulty}")

    def test_train_coverage_reaches_every_label(self):
        import importlib
        from fsi_data.build import coverage_need, covering_item
        mod = importlib.import_module(PACK_MODULES["a-code"])
        tax = {"dispute_categories": common.load_taxonomy("dispute_categories")}
        need = coverage_need(mod, tax, "dispute", ["clean"] * 80)
        self.assertEqual(set(need.values()), {2})
        rng, seen, got = random.Random(3), {}, set()
        while need:
            item, key = covering_item(mod, rng, "a-code", "dispute", "clean", need, seen)
            seen[key] = "train"
            got.add(item["target"]["code"])
        self.assertEqual(got, {lab["code"] for lab in tax["dispute_categories"]["labels"]})


    def test_statement_clock_only_for_error_procedures(self):
        from fsi_data.packs import a_extract
        dl = a_extract._statement_deadline
        self.assertEqual(dl("Reg Z", "12 CFR 1026.13(a)(3)", "2026-08-08"), "2026-10-07")
        self.assertEqual(dl("Reg E", "12 CFR 1005.11(a)(1)(i)", "2026-08-08"), "2026-10-07")
        # a 1026.12(c) claim or defense (accepted goods, poor quality) is not a billing error
        self.assertEqual(dl("Reg Z", "12 CFR 1026.12(c)", "2026-08-08"), a_extract.NOT_APPLICABLE)
        self.assertEqual(dl("Card network rules", "", "2026-08-08"), UNKNOWN)

    def test_property_loss_limit_never_exceeds_values(self):
        from fsi_data.packs import b_extract
        for tiv in (50000.0, 60000.0, 80000.0, 90000.0, 100000.0, 190000.0, 1250000.0):
            for seed in range(200):
                occ, line = b_extract._limit_request(random.Random(seed), "LOB-CP", True, tiv, 0, False)
                self.assertLessEqual(occ, tiv, (tiv, seed, line))
        # Seed 1881 gave a 60,000 schedule a 100,000 limit before the fix (finding F102).
        item = b_extract._submission(random.Random(1881), "clean")
        self.assertEqual(b_extract.check_item("submission", item["input"], item["target"], item["meta"]), [])


if __name__ == "__main__":
    unittest.main()
