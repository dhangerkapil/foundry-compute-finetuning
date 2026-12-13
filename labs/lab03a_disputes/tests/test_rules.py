"""Offline tests for the Lab 3A rules. Run: python -m unittest discover -s labs/lab03a_disputes/tests -t ."""
import datetime as dt
import unittest

from labs.lab03_common import workflow as wf
from labs.lab03a_disputes import rules


class ClockTests(unittest.TestCase):
    def test_business_days_skip_weekends_and_holidays(self):
        # Friday 2026-11-20 + 10 business days skips two weekends and Thanksgiving (2026-11-26).
        self.assertEqual(rules.add_business_days(dt.date(2026, 11, 20), 10), dt.date(2026, 12, 7))

    def test_reg_e_pos_debit_gets_90_days_and_atm_45(self):
        pos = rules.clocks("Reg E", "12 CFR 1005.11(a)(1)(ii)", "DSP-AC-01", "2026-04-23", "2026-04-26", pos=True)
        atm = rules.clocks("Reg E", "12 CFR 1005.11(a)(1)(v)", "DSP-AC-02", "2026-04-23", "2026-04-26", pos=True)
        self.assertEqual(pos["statement_deadline"], "2026-06-25")
        self.assertEqual(pos["notice_timely"], "yes")
        self.assertEqual(pos["resolve_by"], "2026-07-22")
        self.assertEqual(atm["resolve_by"], "2026-06-07")
        self.assertEqual(pos["investigate_or_provisional_credit_by"], "2026-05-07")

    def test_reg_e_listed_code_without_a_merchant_purchase_gets_45_days(self):
        # 1005.11(c)(3)(ii) excludes ATM transactions; the record decides, not the code alone.
        unsaid = rules.clocks("Reg E", "12 CFR 1005.11(a)(1)(i)", "DSP-FR-03", "2026-04-23", "2026-04-26")
        self.assertEqual(unsaid["resolve_by"], "2026-06-07")
        system = {"statement_date": "2026-04-26", "locale": "US"}
        record = {"transaction_date": "2026-04-10", "amount": "400.00", "notice_date": "2026-04-23",
                  "card_rail": "debit", "claimed_issue": "not_recognized"}
        for merchant, resolve_by in (("Northfield Savings Bank ATM", "2026-06-07"), ("atm withdrawal 0412", "2026-06-07"),
                                     ("UNKNOWN", "2026-06-07"), ("Mockridge Auto Repair", "2026-07-22")):
            for code in ("DSP-FR-02", "DSP-FR-03", "DSP-FR-05"):
                t = rules.build_ticket({**record, "merchant_name": merchant}, code, system)
                self.assertEqual(t["regulation"], "Reg E", (merchant, code))
                self.assertEqual(t["clocks"]["resolve_by"], resolve_by, (merchant, code))
        wrong_amount = {**record, "claimed_issue": "atm_cash_not_dispensed", "merchant_name": "Corner Store"}
        self.assertEqual(rules.build_ticket(wrong_amount, "DSP-AC-01", system)["clocks"]["resolve_by"], "2026-06-07")

    def test_reg_e_non_pos_and_unlisted_codes_get_45_days(self):
        # 1005.11(c)(3)(ii): 90 days only for point-of-sale debit card transactions. The safe default is 45.
        for code in ("DSP-ST-01", "DSP-ST-03", "DSP-RC-01", "DSP-FR-04", "DSP-NEW-99", None):
            c = rules.clocks("Reg E", "12 CFR 1005.11(a)(1)(iii)", code, "2026-09-15", "2026-09-01")
            self.assertEqual(c["resolve_by"], "2026-10-30", code)

    def test_reg_z_acknowledge_and_resolve(self):
        c = rules.clocks("Reg Z", "12 CFR 1026.13(a)(2)", "DSP-AC-01", "2026-05-01", "2026-04-15")
        self.assertEqual(c["acknowledge_by"], "2026-05-31")
        self.assertEqual(c["resolve_by"], "2026-07-30")

    def test_late_notice_is_flagged_not_denied(self):
        t = rules.build_ticket({"transaction_date": "2026-01-02", "amount": "10.00", "notice_date": "2026-05-01",
                                "card_rail": "debit", "claimed_issue": "wrong_amount", "merchant_name": "X"},
                               "DSP-AC-01", {"statement_date": "2026-01-31", "locale": "US"})
        self.assertIn("LATE_NOTICE", t["flags"])
        self.assertFalse(t["stp"])
        self.assertEqual(t["queue"], "reg-e-error-resolution")

    def test_unknown_notice_date_raises_flag(self):
        t = rules.build_ticket({"transaction_date": "2026-01-02", "amount": "10.00", "notice_date": "UNKNOWN",
                                "card_rail": "credit", "claimed_issue": "wrong_amount", "merchant_name": "X"},
                               "DSP-AC-01", {"statement_date": "2026-01-31", "locale": "US"})
        self.assertIn("CLOCK_UNKNOWN", t["flags"])
        self.assertEqual(t["queue"], "intake-exception")

    def test_network_dispute_has_no_regulation_clock_and_no_flag(self):
        t = rules.build_ticket({"transaction_date": "2026-01-02", "amount": "10.00", "notice_date": "2026-01-20",
                                "card_rail": "debit", "claimed_issue": "not_received", "merchant_name": "X",
                                "merchant_response": "declined"},
                               "DSP-GS-01", {"statement_date": "2026-01-31", "locale": "US"})
        self.assertEqual(t["queue"], "network-dispute")
        self.assertEqual(t["clocks"], {"statement_deadline": "NOT_APPLICABLE"})
        self.assertEqual(t["flags"], [])

    def test_fraud_claim_flags_even_with_a_wrong_code(self):
        t = rules.build_ticket({"transaction_date": "2026-01-02", "amount": "10.00", "notice_date": "2026-01-20",
                                "card_rail": "debit", "claimed_issue": "not_recognized", "merchant_name": "X"},
                               "DSP-AC-01", {"statement_date": "2026-01-31", "locale": "US"})
        self.assertIn("FRAUD_REVIEW", t["flags"])
        self.assertFalse(t["stp"])

    def test_missing_evidence_request_makes_the_ticket_wrong(self):
        system = {"statement_date": "2026-01-31", "locale": "US"}
        base = {"transaction_date": "2026-01-02", "amount": "10.00", "notice_date": "2026-01-20",
                "card_rail": "credit", "claimed_issue": "not_received", "merchant_name": "X"}
        gold = rules.build_ticket({**base, "merchant_response": "UNKNOWN"}, "DSP-GS-01", system)
        pred = rules.build_ticket({**base, "merchant_response": "declined"}, "DSP-GS-01", system)
        self.assertIn("merchant contact attempt and outcome", gold["evidence_requests"])
        self.assertFalse(rules.compare_ticket(pred, gold))

    def test_invalid_extraction_goes_to_manual_intake(self):
        t = rules.build_ticket(None, "DSP-FR-01", {"statement_date": "2026-01-31", "locale": "US"})
        self.assertEqual(t["flags"], ["CLOCK_UNKNOWN", "FRAUD_REVIEW", "MANUAL_INTAKE"])
        self.assertFalse(t["stp"])


class GoldAgreementTests(unittest.TestCase):
    """The rules must reproduce the regulation and deadline metadata the generator wrote for every case."""

    def test_rules_match_generator_metadata(self):
        for split in ("train", "val", "test", "realistic"):
            for case in wf.load_cases("dispute", split):
                f, m = case["fields"], case["meta"]
                reg, ref = rules.regulation_for(case["gold_code"], f["card_rail"], m.get("locale", "US"))
                self.assertEqual((reg, ref), (m["regulation"], m["reg_ref"]), case["id"])
                self.assertEqual(rules.statement_deadline(reg, ref, m["statement_date"]), m["statement_deadline"], case["id"])
                ticket = rules.build_ticket(f, case["gold_code"], rules.system_data(case))
                self.assertFalse([r for r in ticket["reasons"] if "conflicts" in r or "does not apply" in r], case["id"])


if __name__ == "__main__":
    unittest.main()
