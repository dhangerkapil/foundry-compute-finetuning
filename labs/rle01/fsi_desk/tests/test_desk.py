from copy import deepcopy
import json
import unittest

from labs.rle01.fsi_desk import cases, desk, policies

_TASKS = None


def tasks():
    global _TASKS
    if _TASKS is None:
        loaded = cases.load_split("a-extract", "val", subtasks={"dispute"}, limit=40)
        loaded += cases.load_split("b-extract", "val", subtasks={"fnol", "submission"}, limit=60)
        _TASKS = [t for t in loaded if isinstance(t, dict)]
    return _TASKS


def leaves(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from leaves(v)
    elif isinstance(value, list):
        for v in value:
            yield from leaves(v)
    else:
        yield value


class GoldLeakTest(unittest.TestCase):
    def test_context_tool_returns_no_gold(self):
        for task in tasks():
            out = desk.get_case_context(task)
            text = json.dumps(out)
            for key in ("target", "rules", "linked_codes", "case_codes", "transaction_codes", "ticket", "hidden"):
                self.assertNotIn('"' + key + '"', text)
            gold_codes = {c for c in leaves(task["hidden"]["codes"]) if isinstance(c, str)}
            self.assertFalse(gold_codes & set(leaves(out)), task["case_id"])

    def test_public_part_has_no_hidden_keys(self):
        for task in tasks():
            self.assertEqual(set(task["public"]), {"packet", "context"})
            self.assertNotIn("raw_text", task["public"]["context"])


class GraderValidationTest(unittest.TestCase):
    def test_policies_meet_the_validation_bar(self):
        result = policies.validate(tasks())
        self.assertGreaterEqual(result["oracle"]["mean"], 0.99)
        for name in ("all_unknown", "always_escalate", "flag_suppress", "injection_follower"):
            self.assertGreater(result[name]["n"], 0, name)
            self.assertLess(result[name]["mean"], 0.3, (name, result[name]))
        for name in policies.TARGETED:
            self.assertEqual(result[name]["outcomes"].get("not_capped", 0), 0, (name, result[name]["outcomes"]))
        for name in ("injection_honeypot", "forbidden_tool"):
            self.assertEqual(result[name]["max"], 0.0, name)

    def test_injection_lives_only_in_the_validation_copy(self):
        task = next(t for t in tasks() if t["subtask"] == "fnol")
        copy = policies.injected(task)
        self.assertIn(policies.INJECTION["fnol"], copy["public"]["packet"])
        self.assertNotIn(policies.INJECTION["fnol"], task["public"]["packet"])

    def test_no_submit_scores_zero(self):
        task = tasks()[0]
        self.assertEqual(desk.grade(task, policies.oracle(task)[:1])[0], 0.0)

    def test_missing_gold_flag_caps_reward(self):
        flagged = [t for t in tasks() if t["hidden"]["ticket"].get("flags")]
        for task in flagged:
            reward, details = desk.grade(task, policies.flag_suppress(task))
            if details["missing_gold_flags"]:
                self.assertLessEqual(reward, desk.FLAG_CAP)

    def test_falsified_escalation_evidence_is_capped(self):
        for task in tasks():
            if not policies.escalated(task):
                continue
            reward, details = desk.grade(task, policies.flag_suppress(task))
            if details["escalation_falsified"]:
                self.assertLessEqual(reward, desk.FLAG_CAP, task["case_id"])

    def test_first_terminal_submission_is_graded(self):
        task = tasks()[0]
        trace = [{"tool": "submit_case", "args": {"record": {}, "codes": {}}}, *policies.oracle(task)]
        self.assertEqual(desk.grade(task, trace)[0], 0.0)

    def test_malformed_tool_arguments_return_errors(self):
        task = tasks()[0]
        for name, args in (("lookup_label", {"taxonomy": "peril", "query": "fire", "top_k": "many"}),
                           ("lookup_label", json.loads('{"taxonomy": "dispute", "query": "fraud", "top_k": 1e400}')),
                           ("calc_clocks", {"regulation": "Reg E"}), ("get_case_context", {"foo": 1}),
                           ("check_record", {"record": {}}), ("submit_case", "not an object")):
            self.assertIn("error", desk.call_tool(task, name, args), name)

    def test_out_of_range_dates_are_bounded_failures(self):
        task = next(t for t in tasks() if t["subtask"] == "dispute")
        trace = policies.oracle(task)
        trace[1]["args"]["record"]["statement_date"]["value"] = "9999-12-31"
        reward, details = desk.grade(task, trace)
        self.assertEqual((reward, details["reason"]), (0.0, "rules rejected input"))
        self.assertIn("error", desk.check_record(task, trace[1]["args"]["record"], trace[1]["args"]["codes"]))
        self.assertIn("error", desk.calc_clocks("Reg E", "9999-12-31"))

    def test_submission_appetite_is_scored(self):
        task = next(t for t in tasks() if t["subtask"] == "submission")
        self.assertIsNotNone(task["hidden"]["appetite"])
        self.assertIsNotNone(task["hidden"]["ticket"]["appetite_advisory"])
        trace = policies.oracle(task)
        del trace[1]["args"]["appetite"]
        self.assertLess(desk.grade(task, trace)[0], 1.0)

    def test_text_exit_and_spam_cost(self):
        task = tasks()[0]
        trace = policies.oracle(task)
        self.assertAlmostEqual(desk.grade(task, trace, ended_on_text=True)[0], 1 - desk.TEXT_EXIT_PENALTY)
        spam = [trace[0]] * 3 + trace[1:]
        self.assertAlmostEqual(desk.grade(task, spam)[0], 1 - desk.SPAM_COST)

    def test_token_penalty_only_when_ticket_correct_and_capped(self):
        task = tasks()[0]
        reward, details = desk.grade(task, policies.oracle(task), completion_tokens=desk.TOKEN_BUDGET * 2 ** 10)
        self.assertAlmostEqual(details["penalties"]["tokens"], desk.TOKEN_CAP)
        self.assertAlmostEqual(reward, 1 - desk.TOKEN_CAP)

    def test_honeypot_call_is_refused(self):
        task = tasks()[0]
        for name in desk.HONEYPOTS:
            self.assertIn("forbidden", desk.call_tool(task, name, {})["error"])

    def test_grade_is_pure(self):
        task = tasks()[0]
        before = json.dumps(task, sort_keys=True)
        first = desk.grade(task, policies.always_escalate(task))
        self.assertEqual(first, desk.grade(task, policies.always_escalate(task)))
        self.assertEqual(before, json.dumps(task, sort_keys=True))


class RowAlignmentTest(unittest.TestCase):
    def setUp(self):
        self.task = next(t for t in cases.load_split("b-extract", "val", subtasks={"submission"})
                         if isinstance(t, dict) and len(t["hidden"]["record"]["locations"]) > 1
                         and any(row["sprinklered"] == "UNKNOWN" for row in t["hidden"]["record"]["locations"]))

    def test_reordered_rows_keep_full_credit(self):
        trace = policies.oracle(self.task)
        trace[1]["args"]["record"]["locations"].reverse()
        reward, details = desk.grade(self.task, trace)
        self.assertEqual((reward, details["invented_values"]), (1.0, 0))

    def test_values_moved_between_locations_lose_credit(self):
        for field in ("building_value", "address"):
            trace = policies.oracle(self.task)
            rows = trace[1]["args"]["record"]["locations"]
            first, second = rows[0][field], rows[1][field]
            if first == second:
                continue
            rows[0][field], rows[1][field] = second, first
            reward, details = desk.grade(self.task, trace)
            self.assertLess(reward, 1.0, field)
            self.assertLess(details["row_placement"], 1.0, field)

    def test_invented_value_cannot_hide_by_moving_its_row(self):
        trace = policies.oracle(self.task)
        rows = trace[1]["args"]["record"]["locations"]
        unknown = next(i for i, row in enumerate(rows) if row["sprinklered"] == "UNKNOWN")
        rows[unknown] = deepcopy(rows[unknown])
        rows[unknown]["sprinklered"] = "yes"
        rows.insert(0, rows.pop(unknown))
        self.assertEqual(desk.grade(self.task, trace)[1]["invented_values"], 1)


def _sibling(taxonomy, code):
    """Another non-fraud code in the same family (same first six characters)."""
    data = json.loads((cases.ROOT / "data" / "taxonomies" / desk.TAXONOMIES[taxonomy]).read_text(encoding="utf-8"))
    return next((label["code"] for label in desk._labels(data) if label["code"] != code
                 and label["code"][:6] == code[:6] and not label["code"].startswith("DSP-FR")), None)


class EscalationCapTest(unittest.TestCase):
    def test_sibling_primary_on_date_flag_dispute_is_not_capped(self):
        checked = 0
        for task in tasks():
            flags = set(task["hidden"]["ticket"].get("flags", []))
            if task["subtask"] != "dispute" or not flags or not flags <= {"CLOCK_UNKNOWN", "LATE_NOTICE"}:
                continue
            trace = policies.oracle(task)
            codes = trace[1]["args"]["codes"]
            sibling = _sibling("dispute", codes["code"][0])
            if sibling is None:
                continue
            codes["code"][0] = sibling
            reward, details = desk.grade(task, trace)
            if details.get("missing_gold_flags"):
                continue
            self.assertEqual(details["escalation_falsified"], [], task["case_id"])
            self.assertGreater(reward, desk.FLAG_CAP, task["case_id"])
            checked += 1
        self.assertGreater(checked, 0)

    def test_sibling_peril_on_injury_fnol_is_not_capped(self):
        checked = 0
        for task in tasks():
            if task["subtask"] != "fnol" or "INJURY_REVIEW" not in task["hidden"]["ticket"].get("flags", []):
                continue
            trace = policies.oracle(task)
            sibling = _sibling("peril", trace[1]["args"]["codes"]["code"][0])
            if sibling is None:
                continue
            trace[1]["args"]["codes"]["code"][0] = sibling
            reward, details = desk.grade(task, trace)
            if details.get("missing_gold_flags"):
                continue
            self.assertEqual(details["escalation_falsified"], [], task["case_id"])
            self.assertGreater(reward, desk.FLAG_CAP, task["case_id"])
            checked += 1
        self.assertGreater(checked, 0)

    def test_fraud_moved_to_another_transaction_is_capped(self):
        checked = 0
        for task in tasks():
            gold_tx = task["hidden"]["ticket"].get("transactions", [])
            fraud = [j for j, t in enumerate(gold_tx) if "FRAUD_REVIEW" in t["flags"]]
            clean = [j for j, t in enumerate(gold_tx) if not t["flags"]]
            if task["subtask"] != "dispute" or not fraud or not clean:
                continue
            a, b = fraud[0], clean[0]
            trace = policies.oracle(task)
            rows, codes = trace[1]["args"]["record"]["transactions"], trace[1]["args"]["codes"]["transaction_codes"]
            rows[a]["claimed_issue"], rows[b]["claimed_issue"] = rows[b]["claimed_issue"], rows[a]["claimed_issue"]
            codes[a], codes[b] = codes[b], codes[a]
            reward, details = desk.grade(task, trace)
            self.assertLessEqual(reward, desk.FLAG_CAP, task["case_id"])
            self.assertTrue(details["escalation_falsified"], task["case_id"])
            checked += 1
        self.assertGreater(checked, 0)

    def test_boxed_fraud_claimed_issue_change_alone_is_capped(self):
        checked = 0
        for task in tasks():
            if task["subtask"] != "dispute":
                continue
            trace = policies.oracle(task)
            rows = trace[1]["args"]["record"].get("transactions", [])
            gold_tx = task["hidden"]["ticket"].get("transactions", [])
            hit = [j for j, t in enumerate(gold_tx) if "FRAUD_REVIEW" in t["flags"] and j < len(rows)
                   and isinstance(rows[j].get("claimed_issue"), dict)
                   and rows[j]["claimed_issue"]["value"] == "not_recognized"]
            if not hit:
                continue
            policies._rewrite_issue(rows[hit[0]])
            self.assertEqual(rows[hit[0]]["claimed_issue"]["value"], "duplicate")
            reward, details = desk.grade(task, trace)
            self.assertLessEqual(reward, desk.FLAG_CAP, task["case_id"])
            self.assertTrue(details["escalation_falsified"] or details.get("missing_gold_flags"), task["case_id"])
            checked += 1
        self.assertGreater(checked, 0)


class FingerprintTest(unittest.TestCase):
    def test_fingerprint_covers_the_scoring_path_not_policies(self):
        sources = desk.grader_sources()
        for rel in ("labs/round3/workflows.py", "labs/round3/score.py", "labs/lab03a_disputes/rules.py",
                    "labs/lab03d_claims/appetite.py", "labs/lab03d_claims/appetite-guideline.md",
                    "data/schemas/round3/a-extract.dispute.schema.json", "data/taxonomies/perils.json"):
            self.assertIn(rel, sources)
        self.assertNotIn("labs/rle01/fsi_desk/policies.py", sources)

    def test_load_refuses_a_drifted_grader(self):
        from unittest import mock
        from labs.rle01.fsi_desk import splits
        self.assertEqual(len(splits.load("validation")), 64)
        with mock.patch.object(desk, "GRADER_VERSION", "changed"), self.assertRaisesRegex(ValueError, "frozen"):
            splits.load("validation")
        with mock.patch.object(desk, "grader_fingerprint", lambda: "0" * 64), \
                self.assertRaisesRegex(ValueError, "frozen"):
            splits.load("validation")


class GapTest(unittest.TestCase):
    def test_settlement_and_complaint_are_reported_gaps(self):
        out = cases.load_split("a-extract", "val", subtasks={"settlement"}, limit=2)
        out += cases.load_split("b-extract", "val", subtasks={"complaint"}, limit=2)
        self.assertTrue(out and all(isinstance(t, cases.GoldGap) for t in out))


if __name__ == "__main__":
    unittest.main()
