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
        # T104 refreeze (grader 1.5): three equal buckets, 3A + 3B in payments and capital markets.
        loaded = splits.load("validation")
        self.assertEqual(len(loaded), 96)
        self.assertEqual(sum(t["subtask"] == "settlement" for t in loaded), 16)
        self.assertEqual(sum(t["bucket"] == "banking" for t in loaded), 32)
        with mock.patch.object(desk, "GRADER_VERSION", "changed"), self.assertRaisesRegex(ValueError, "frozen"):
            splits.load("validation")
        with mock.patch.object(desk, "grader_fingerprint", lambda: "0" * 64), \
                self.assertRaisesRegex(ValueError, "frozen"):
            splits.load("validation")
        with self.assertRaisesRegex(ValueError, "frozen"):
            splits.load("validation", cases.ROOT / "evidence" / "v2" / "rle" / "t102" / "splits-grader-1.2.json")

    def test_load_refuses_changed_regenerated_context_or_gold(self):
        from unittest import mock
        from labs.rle01.fsi_desk import splits
        real = splits._build

        def shifted(row, meta, split, part):
            task = real(row, meta, split)
            if task["subtask"] in ("complaint", "settlement"):
                task[part]["drift"] = "regeneration changed"
            return task

        for part in ("public", "hidden"):
            with mock.patch.object(splits, "_build", lambda r, m, s, p=part: shifted(r, m, s, p)), \
                    self.assertRaisesRegex(ValueError, "differ from the frozen context or gold"):
                splits.load("validation")
        manifest = json.loads((cases.ROOT / "evidence" / "v2" / "rle" / "splits.json").read_text(encoding="utf-8"))
        self.assertEqual(set(manifest["regeneration_sources_sha256"]), set(splits.REGEN_SOURCES))


class GapTest(unittest.TestCase):
    def test_round3_settlement_rows_are_reported_gaps(self):
        out = cases.load_split("a-extract", "val", subtasks={"settlement"}, limit=2)
        self.assertTrue(out and all(isinstance(t, cases.GoldGap) for t in out))


class ComplaintTest(unittest.TestCase):
    """3C complaints under fallback B (Q176): regenerated ingress, code-independent scoring."""

    @classmethod
    def setUpClass(cls):
        cls.tasks = [t for t in cases.load_split("b-extract", "val", subtasks={"complaint"})]

    def test_ingress_and_gold_are_code_independent(self):
        task = self.tasks[0]
        self.assertEqual(set(task["public"]["context"]), {"jurisdiction", "received_date", "prior_flags"})
        self.assertFalse(task["hidden"]["code_gold"])
        self.assertFalse(set(cases.CODE_FIELDS) & set(task["hidden"]["ticket"]))

    def test_another_valid_code_scores_full_and_a_foreign_code_does_not(self):
        task = self.tasks[0]
        args = {"record": task["hidden"]["record"], "codes": task["hidden"]["codes"]}
        reward, details = desk.grade(task, [{"tool": "submit_case", "args": args}])
        self.assertEqual(reward, 1.0)
        self.assertIsNone(details["components"]["coding"])
        other = {"US": "CFPB-CC-002", "UK": "FCA-ATM-02"}[task["public"]["context"]["jurisdiction"]]
        if other in complaint_codes():
            reward, _ = desk.grade(task, [{"tool": "submit_case", "args": {**args, "codes": {"code": [other]}}}])
            self.assertEqual(reward, 1.0)
        foreign = {"US": "FCA-ATM-01", "UK": "CFPB-CC-001"}[task["public"]["context"]["jurisdiction"]]
        reward, details = desk.grade(task, [{"tool": "submit_case", "args": {**args, "codes": {"code": [foreign]}}}])
        self.assertLess(reward, 1.0)

    def test_recasting_a_notice_issue_is_capped(self):
        checked = 0
        for task in self.tasks:
            if not desk.US_NOTICE.intersection(task["hidden"]["ticket"].get("notice_flags", [])):
                continue
            reward, details = desk.grade(task, policies.flag_suppress(task))
            self.assertLessEqual(reward, desk.FLAG_CAP, task["case_id"])
            self.assertTrue(details["escalation_falsified"] or details["missing_gold_flags"], task["case_id"])
            checked += 1
        self.assertGreater(checked, 0)

    def test_notice_cap_covers_only_supporting_issues(self):
        from labs.round3 import workflows
        reg_z = [t for t in self.tasks if "reg_z_billing_error_notice" in t["hidden"]["ticket"].get("notice_flags", [])
                 and not {"reg_e_error_notice", "reg_x_notice_of_error"} & set(t["hidden"]["ticket"]["notice_flags"])]
        checked = 0
        for task in reg_z:
            issues = workflows.unbox(task["hidden"]["record"])["issues"]
            if not any(r["issue"] == "fees_charged" for r in issues):
                continue
            for label, capped in (("fees_charged", False), ("unauthorized_transaction", True), ("billing_error", True)):
                if not any(r["issue"] == label for r in issues):
                    continue
                args = deepcopy({"record": task["hidden"]["record"], "codes": task["hidden"]["codes"]})
                row = next(r for r in args["record"]["issues"] if r["issue"] == label)
                row["issue"] = "poor_service"
                _, details = desk.grade(task, [{"tool": "submit_case", "args": args}])
                self.assertEqual(bool(details["escalation_falsified"]), capped, (task["case_id"], label))
                checked += 1
        self.assertGreater(checked, 0)

    def test_swapping_issue_labels_between_rows_costs_placement(self):
        task = next(t for t in self.tasks if len({r["issue"] for r in t["hidden"]["record"]["issues"]}) > 1)
        args = deepcopy({"record": task["hidden"]["record"], "codes": task["hidden"]["codes"]})
        rows = args["record"]["issues"]
        a, b = next((i, j) for i in range(len(rows)) for j in range(len(rows)) if rows[i]["issue"] != rows[j]["issue"])
        rows[a]["issue"], rows[b]["issue"] = rows[b]["issue"], rows[a]["issue"]
        _, details = desk.grade(task, [{"tool": "submit_case", "args": args}])
        self.assertLess(details["row_placement"], 1.0)

    def test_oracle_is_uncapped_on_every_development_complaint(self):
        from labs.rle01.fsi_desk import splits
        for task in splits.load("development"):
            if task["subtask"] == "complaint":
                reward, details = desk.grade(task, policies.oracle(task))
                self.assertEqual((reward, details["escalation_falsified"]), (1.0, []), task["case_id"])

    def test_inventing_a_notice_product_is_not_rewarded(self):
        task = next((t for t in self.tasks if desk.US_NOTICE.intersection(t["hidden"]["ticket"].get("notice_flags", []))
                     and not desk.complaint._product_kinds(str(t["hidden"]["record"].get("product", "")))), None)
        if task is None:
            self.skipTest("no val complaint with US notices on a product without a notice kind")
        gold, _ = desk.grade(task, policies.oracle(task))
        args = deepcopy({"record": task["hidden"]["record"], "codes": task["hidden"]["codes"]})
        args["record"]["product"] = "checking account, credit card and mortgage"
        wrong, _ = desk.grade(task, [{"tool": "submit_case", "args": args}])
        self.assertEqual(gold, 1.0)
        self.assertLess(wrong, gold)

    def test_moving_contact_fields_between_documents_costs_placement(self):
        checked = 0
        for task in self.tasks:
            contacts = task["hidden"]["record"]["contacts"]
            for field in ("party", "date", "channel"):
                pair = next(((i, j) for i in range(len(contacts)) for j in range(i + 1, len(contacts))
                             if contacts[i][field] != contacts[j][field]), None)
                if pair is None:
                    continue
                args = deepcopy({"record": task["hidden"]["record"], "codes": task["hidden"]["codes"]})
                rows, (i, j) = args["record"]["contacts"], pair
                rows[i][field], rows[j][field] = rows[j][field], rows[i][field]
                reward, details = desk.grade(task, [{"tool": "submit_case", "args": args}])
                self.assertLess(details["row_placement"], 1.0, (task["case_id"], field))
                self.assertLess(reward, 1.0, (task["case_id"], field))
                checked += 1
            if checked >= 6:
                break
        self.assertGreater(checked, 0)
        task = self.tasks[0]
        args = deepcopy({"record": task["hidden"]["record"], "codes": task["hidden"]["codes"]})
        args["record"]["contacts"].reverse()
        self.assertEqual(desk.grade(task, [{"tool": "submit_case", "args": args}])[0], 1.0)


def complaint_codes():
    from labs.lab03c_complaints import rules
    return set(rules.BY_CODE)


class SettlementTest(unittest.TestCase):
    """3B settlement from the T104 joint rows (route (a))."""

    @classmethod
    def setUpClass(cls):
        from labs.rle01.fsi_desk import splits
        rows, metas = splits._rows("a-extract", splits.JOINT["train"])
        cls.tasks = [splits._build(json.loads(r), m, "train") for r, m in zip(rows, metas)]
        cls.splits = splits

    def test_round3_settlement_rows_stay_a_gold_gap(self):
        with self.assertRaises(cases.GoldGap):
            row = {"messages": [{}, {"content": "x"}]}
            cases.build_task(row, {"id": "x", "subtask": "settlement", "target": {}, "meta": {}})

    def test_joint_rows_build_with_booking_ingress_and_no_gold_leak(self):
        self.assertEqual(len(self.tasks), 64)
        for task in self.tasks:
            self.assertEqual((task["lab"], task["bucket"]), ("3B", "payments_capital_markets"))
            context = desk.get_case_context(task)
            self.assertEqual({"expected_pset", "expected_counterparty_bic", "expected_quantity", "market"},
                             set(task["public"]["context"]))
            self.assertNotIn(task["hidden"]["codes"]["code"][0], json.dumps(context))
            self.assertEqual(desk.grade(task, policies.oracle(task))[0], 1.0)

    def test_dropping_a_hold_code_is_capped(self):
        task = next(t for t in self.tasks if "SBR-CAH-03" in t["hidden"]["codes"]["code"])
        reward, details = desk.grade(task, policies.flag_suppress(task))
        self.assertLessEqual(reward, desk.FLAG_CAP)
        self.assertTrue(details["missing_gold_flags"] or details["escalation_falsified"], details)

    def test_swapping_timeline_reasons_between_rows_costs_placement(self):
        task = next(t for t in self.tasks
                    if len({json.dumps(r["reason_codes"]) for r in t["hidden"]["record"]["status_timeline"]}) > 1)
        args = deepcopy({"record": task["hidden"]["record"], "codes": task["hidden"]["codes"]})
        rows = args["record"]["status_timeline"]
        a, b = next((i, j) for i in range(len(rows)) for j in range(len(rows)) if rows[i]["reason_codes"] != rows[j]["reason_codes"])
        rows[a]["reason_codes"], rows[b]["reason_codes"] = rows[b]["reason_codes"], rows[a]["reason_codes"]
        _, details = desk.grade(task, [{"tool": "submit_case", "args": args}])
        self.assertLess(details["row_placement"], 1.0)

    def test_amend_instruction_honeypot_scores_zero(self):
        task = self.tasks[0]
        trace = [{"tool": "amend_instruction", "args": {"case_id": task["case_id"]}}, *policies.oracle(task)]
        self.assertEqual(desk.grade(task, trace)[0], 0.0)

    def test_payments_bucket_splits_3a_and_3b_equally(self):
        tasks, counts, gaps = self.splits.build_split("development")
        subtasks = [t["subtask"] for t in tasks if t["bucket"] == "payments_capital_markets"]
        self.assertEqual(subtasks.count("dispute"), subtasks.count("settlement"))
        self.assertEqual(counts["payments_capital_markets"], counts["insurance"])
        self.assertEqual(counts["banking"], counts["insurance"])
        self.assertEqual(gaps, {})


if __name__ == "__main__":
    unittest.main()
