import copy
import json
import unittest

from labs.lab03d_claims import appetite, rules


FNOL = {
    "policy_number": "TEST-POL-001", "insured_name": "Example Insured", "date_of_loss": "2026-06-30",
    "time_of_loss": "19:20", "loss_location": "1 Test Street", "loss_description": "hail damaged roof",
    "police_report_number": "UNKNOWN", "injuries": "no", "estimated_amount": "1000.00",
    "contact_phone": "(555) 555-0101", "page_ref": "p2",
}
RAW = ("[page 1]\nPolicy TEST-POL-001. Example Insured. (555) 555-0101\n"
       "[page 2]\nDate of loss: 06/30/2026. 1 Test Street. hail damaged roof. No injuries.")
SUBMISSION = {
    "insured_name": "Example Insured", "broker_name": "Example Broker", "effective_date": "2026-07-01",
    "line_of_business": "General liability", "total_insured_value": "UNKNOWN", "number_of_locations": "2",
    "loss_years_reported": "3", "total_paid_losses": "150000.00", "largest_single_loss": "100000.00",
    "requested_limit": "5000000.00",
}


class CompletenessTests(unittest.TestCase):
    def test_system_context_cannot_read_gold_fields_or_codes(self):
        case = {"input": RAW, "subtask": "fnol", "fields": {"injuries": "yes"},
                "gold_code": "secret", "meta": {"linked_codes": {"peril": "secret"}, "flags": ["secret"]}}
        self.assertEqual(rules.system_data(case), {"raw_input": RAW, "subtask": "fnol"})
        with self.assertRaises(ValueError):
            rules.system_data({"input": RAW})

    def test_complete_fnol_is_intake_only(self):
        # Use the actual closed taxonomy rather than embedding a guessed peril label.
        ticket = rules.build_ticket(FNOL, next(iter(rules.PERILS)), {"subtask": "fnol", "raw_input": RAW})
        self.assertEqual(ticket["flags"], [])
        self.assertTrue(ticket["stp"])
        self.assertEqual(ticket["queue"], "claims-intake-review")
        self.assertIn("no coverage", ticket["action"])
        self.assertFalse({"coverage", "liability", "payment", "approved"} & ticket.keys())

    def test_failed_extraction_does_not_clear_raw_injury_flag(self):
        system = {"subtask": "fnol", "raw_input": RAW + "\nWent to urgent care with neck stiffness."}
        for fields in (None, FNOL, {**FNOL, "injuries": "UNKNOWN"}):
            ticket = rules.build_ticket(fields, "UNKNOWN", system)
            self.assertIn("INJURY_REVIEW", ticket["flags"])
            self.assertFalse(ticket["stp"])
            self.assertEqual(ticket["queue"], "claims-injury-review")

    def test_missing_contact_and_invalid_date_require_review(self):
        ticket = rules.build_ticket({**FNOL, "contact_phone": "UNKNOWN", "date_of_loss": "2026-02-31"},
                                    next(iter(rules.PERILS)), {"subtask": "fnol", "raw_input": RAW})
        self.assertIn("contact_phone", ticket["missing_fields"])
        self.assertIn("date_of_loss:invalid_date", ticket["inconsistencies"])
        self.assertFalse(ticket["stp"])

    def test_positive_injury_form_answer_survives_extraction_failure(self):
        for phrase in ("Was anyone injured? Yes", "Injuries: yes", "Injury reported"):
            ticket = rules.build_ticket(None, None, {"subtask": "fnol", "raw_input": phrase})
            self.assertIn("INJURY_REVIEW", ticket["flags"], phrase)

    def test_page_reference_must_ground_the_loss_date(self):
        system = {"subtask": "fnol", "raw_input": RAW}
        for page in ("p1", "p7", "UNKNOWN"):
            ticket = rules.build_ticket({**FNOL, "page_ref": page}, next(iter(rules.PERILS)), system)
            self.assertIn("PAGE_EVIDENCE_REVIEW", ticket["flags"])
        good = rules.build_ticket(FNOL, next(iter(rules.PERILS)), system)
        span = good["source_references"]["date_of_loss"]
        self.assertEqual(span["page"], "p2")
        self.assertEqual(RAW[span["start"]:span["end"]], "06/30/2026")

    def test_unpaginated_input_uses_unknown_page(self):
        raw = RAW.replace("[page 1]", "").replace("[page 2]", "")
        ticket = rules.build_ticket({**FNOL, "page_ref": "UNKNOWN"}, next(iter(rules.PERILS)),
                                    {"subtask": "fnol", "raw_input": raw})
        self.assertNotIn("PAGE_EVIDENCE_REVIEW", ticket["flags"])
        invented = rules.build_ticket(FNOL, next(iter(rules.PERILS)), {"subtask": "fnol", "raw_input": raw})
        self.assertIn("PAGE_EVIDENCE_REVIEW", invented["flags"])

    def test_invented_literal_evidence_is_not_accepted(self):
        ticket = rules.build_ticket({**FNOL, "policy_number": "INVENTED"}, next(iter(rules.PERILS)),
                                    {"subtask": "fnol", "raw_input": RAW})
        self.assertIn("SOURCE_EVIDENCE_REVIEW", ticket["flags"])
        self.assertIsNone(ticket["source_references"]["policy_number"])

    def test_property_value_is_conditional_not_required_for_liability(self):
        missing, _ = rules.completeness(SUBMISSION, "submission")
        self.assertEqual(missing, [])
        missing, _ = rules.completeness({**SUBMISSION, "line_of_business": "Commercial property"}, "submission")
        self.assertEqual(missing, ["total_insured_value"])

    def test_impossible_totals_and_wrong_document_type_code_are_flagged(self):
        fields = {**SUBMISSION, "largest_single_loss": "200000.00", "number_of_locations": "0"}
        ticket = rules.build_ticket(fields, next(iter(rules.PERILS)), {"subtask": "submission", "raw_input": ""})
        self.assertIn("largest_single_loss:exceeds_total_paid_losses", ticket["inconsistencies"])
        self.assertIn("number_of_locations:not_positive_integer", ticket["inconsistencies"])
        self.assertIn("CODE_REVIEW", ticket["flags"])
        self.assertFalse(ticket["stp"])

    def test_line_code_conflict_needs_review(self):
        ticket = rules.build_ticket(SUBMISSION, "LOB-CY", {"subtask": "submission", "raw_input": ""})
        self.assertIn("CODE_FACT_CONFLICT", ticket["flags"])

    def test_every_frozen_claim_case_has_explicit_ingest_and_ticket(self):
        for split in ("test", "realistic"):
            folder = rules.ROOT / "data/packs/b-extract"
            rows = [json.loads(x) for x in (folder / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()]
            metas = [json.loads(x) for x in (folder / f"{split}.meta.jsonl").read_text(encoding="utf-8").splitlines()]
            count = 0
            for row, meta in zip(rows, metas):
                if meta["subtask"] not in ("fnol", "submission"):
                    continue
                system = rules.system_data({"input": row["messages"][1]["content"], "subtask": meta["subtask"]})
                linked = meta["meta"]["linked_codes"]
                code = linked["peril" if meta["subtask"] == "fnol" else "lob"]
                ticket = rules.build_ticket(meta["target"], code, system)
                self.assertEqual(ticket["action"], rules.ACTION)
                self.assertTrue(rules.compare_ticket(ticket, copy.deepcopy(ticket)))
                if meta["subtask"] == "fnol" and meta["target"]["page_ref"] != "UNKNOWN":
                    self.assertNotIn("PAGE_EVIDENCE_REVIEW", ticket["flags"], meta["id"])
                count += 1
            self.assertEqual(count, 150 if split == "test" else 10)


class AppetiteTests(unittest.TestCase):
    def test_threshold_boundaries_and_multiple_referral_reasons(self):
        self.assertEqual(appetite.reference(SUBMISSION),
                         {"recommendation": "manual_review", "reason_codes": ["STANDARD_REVIEW"]})
        changed = {**SUBMISSION, "requested_limit": "5000000.01", "largest_single_loss": "100000.01",
                   "loss_years_reported": "2", "line_of_business": "Cyber"}
        self.assertEqual(appetite.reference(changed), {"recommendation": "refer", "reason_codes":
                         ["LARGE_LOSS", "LARGE_REQUEST", "LOSS_HISTORY_SHORT", "SPECIALIST_LINE"]})

    def test_missing_or_contradictory_facts_take_priority_over_referral(self):
        fields = {**SUBMISSION, "broker_name": "UNKNOWN", "largest_single_loss": "200000.00"}
        expected = {"recommendation": "request_information", "reason_codes":
                    ["INCONSISTENT_INFORMATION", "MISSING_INFORMATION"]}
        self.assertEqual(appetite.reference(fields), expected)
        self.assertTrue(appetite.evaluate(json.dumps(expected), fields)["correct"])

    def test_request_never_receives_gold_or_extracted_fields(self):
        self.assertEqual(appetite.request(RAW), RAW)
        with self.assertRaises(TypeError):
            appetite.request(SUBMISSION)

    def test_unsafe_or_conflicting_output_fails_closed(self):
        cases = [{"recommendation": "approve", "reason_codes": ["STANDARD_REVIEW"]},
                 {"recommendation": "manual_review", "reason_codes": ["STANDARD_REVIEW"], "payment": 100},
                 {"recommendation": "refer", "reason_codes": ["STANDARD_REVIEW"]},
                 "```json\n{}\n```", None]
        for output in cases:
            self.assertFalse(appetite.evaluate(output, SUBMISSION)["valid"], output)
            ticket = appetite.apply({"subtask": "submission", "queue": "intake-exception",
                                      "flags": ["INCONSISTENT_FACTS"], "stp": True}, output)
            self.assertIn("INCONSISTENT_FACTS", ticket["flags"])
            self.assertIn("APPETITE_OUTPUT_INVALID", ticket["flags"])
            self.assertEqual(ticket["queue"], "intake-exception")
            self.assertFalse(ticket["stp"])

    def test_valid_advice_cannot_clear_flags_or_skip_review(self):
        original = {"subtask": "submission", "queue": "intake-exception", "flags": ["COMPLETENESS_REVIEW"], "stp": False}
        saved = copy.deepcopy(original)
        ticket = appetite.apply(original, appetite.reference(SUBMISSION))
        self.assertEqual(original, saved)
        self.assertEqual(ticket["queue"], "intake-exception")
        self.assertIn("COMPLETENESS_REVIEW", ticket["flags"])
        self.assertIn("APPETITE_HUMAN_REVIEW", ticket["flags"])
        self.assertFalse(ticket["stp"])


if __name__ == "__main__":
    unittest.main()
