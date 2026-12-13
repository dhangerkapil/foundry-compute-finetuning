"""Offline tests for the Lab 3B rules and the shared engine. Run: python -m unittest discover -s labs/lab03b_settlement/tests -t ."""
import unittest

from labs.lab03_common import run, workflow as wf
from labs.lab03b_settlement import rules

FIELDS = {"sender_reference": "S1", "isin": "ZZ0000000001", "quantity": "100", "counterparty_bic": "AAAAZZB2001",
          "place_of_settlement": "PSETZZX2XXX", "status": "failed", "settlement_date": "2026-06-30"}
SYSTEM = {"expected_pset": "PSETZZX2XXX", "expected_counterparty_bic": "AAAAZZB2001", "expected_quantity": "100",
          "market": "US"}


class RuleTests(unittest.TestCase):
    def test_clean_case_routes_to_owning_desk(self):
        t = rules.build_ticket(FIELDS, "SBR-OPS-03", SYSTEM)
        self.assertTrue(t["stp"])
        self.assertEqual(t["queue"], "desk:Settlements")
        self.assertIn("no instruction or trade change", t["action"])

    def test_pset_difference_must_be_explained_by_break_reason(self):
        fields = {**FIELDS, "place_of_settlement": "OTHRZZX2XXX"}
        ok = rules.build_ticket(fields, "SBR-SSI-03", SYSTEM)
        bad = rules.build_ticket(fields, "SBR-OPS-03", SYSTEM)
        self.assertEqual(ok["differences"], ["PSET_MISMATCH"])
        self.assertTrue(ok["stp"])
        self.assertFalse(bad["stp"])
        self.assertEqual(bad["queue"], "intake-exception")

    def test_unknown_field_is_never_a_match(self):
        t = rules.build_ticket({**FIELDS, "quantity": "UNKNOWN"}, "SBR-OPS-03", SYSTEM)
        self.assertIn("COMPARISON_INCOMPLETE", t["flags"])
        self.assertFalse(t["stp"])

    def test_failed_extraction_keeps_every_flag_it_can(self):
        t = rules.build_ticket(None, "SBR-CAH-03", SYSTEM)
        self.assertEqual(t["flags"], ["COMPARISON_INCOMPLETE", "LEGAL_OR_REGULATORY_HOLD", "MANUAL_INTAKE"])
        self.assertEqual(t["queue"], "intake-exception")

    def test_legal_hold_always_escalates(self):
        t = rules.build_ticket(FIELDS, "SBR-CAH-03", SYSTEM)
        self.assertIn("LEGAL_OR_REGULATORY_HOLD", t["flags"])
        self.assertFalse(t["stp"])

    def test_hold_text_escalates_even_with_a_wrong_code(self):
        t = rules.build_ticket({**FIELDS, "reason_text": "Legal hold placed on the holding"}, "SBR-OPS-03", SYSTEM)
        self.assertIn("LEGAL_OR_REGULATORY_HOLD", t["flags"])
        self.assertFalse(t["stp"])

    def test_hold_words_match_no_other_gold_reason(self):
        for split in ("train", "val", "test", "realistic"):
            for case in wf.load_cases("settlement", split):
                if rules.HOLD_WORDS.search(case["fields"].get("reason_text", "")):
                    self.assertEqual(case["gold_code"], "SBR-CAH-03", case["id"])

    def test_gold_cases_have_no_unexplained_differences(self):
        for split in ("test", "realistic"):
            for case in wf.load_cases("settlement", split):
                t = rules.build_ticket(case["fields"], case["gold_code"], rules.system_data(case))
                self.assertFalse([r for r in t["reasons"] if "does not explain" in r], case["id"])


class EngineTests(unittest.TestCase):
    def test_parse_json_accepts_wrapped_object_only(self):
        self.assertEqual(wf.parse_json('noise {"code": "X"} tail'), {"code": "X"})
        self.assertIsNone(wf.parse_json("[1, 2]"))
        self.assertIsNone(wf.parse_json(None))

    def test_oracle_run_scores_perfectly_for_both_labs(self):
        for lab, subtask in (("3a", "dispute"), ("3b", "settlement")):
            cfg = run.lab_config(lab)
            cases = wf.load_cases(subtask, "realistic")
            steps = {"extract": {"deployment": "oracle-extract", "prompt": "x"},
                     "code": {"deployment": "oracle-code", "prompt": "y"}}
            import tempfile, pathlib
            with tempfile.TemporaryDirectory() as tmp:
                calls = wf.call_steps(None, cases, steps, cache=pathlib.Path(tmp) / "c.jsonl",
                                      chat_fn=run.oracle_chat(cases))
            result = wf.score_cases(cases, calls, cfg["rules_module"], extract_schema=cfg["extract_schema"],
                                    code_labels=cfg["code_labels"], minutes=cfg["minutes"])
            summary = result["summary"]["realistic"]
            self.assertEqual(summary["ticket_correct"], 1.0, lab)
            self.assertEqual(summary["flag_recall"] if summary["gold_flags"] else 1.0, 1.0, lab)

    def _oracle_result(self, lab, subtask, cases, mutate=None):
        import pathlib
        import tempfile
        cfg = run.lab_config(lab)
        steps = {"extract": {"deployment": "oracle-extract", "prompt": "x"},
                 "code": {"deployment": "oracle-code", "prompt": "y"}}
        with tempfile.TemporaryDirectory() as tmp:
            calls = wf.call_steps(None, cases, steps, cache=pathlib.Path(tmp) / "c.jsonl",
                                  chat_fn=run.oracle_chat(cases))
        if mutate:
            mutate(calls)
        return wf.score_cases(cases, calls, cfg["rules_module"], extract_schema=cfg["extract_schema"],
                              code_labels=cfg["code_labels"], minutes=cfg["minutes"])

    def test_wrong_critical_fact_is_not_a_correct_ticket(self):
        import json
        cases = wf.load_cases("dispute", "realistic")[:1]

        def wrong_amount(calls):
            row = calls[(cases[0]["id"], "extract")]
            row["output"] = json.dumps({**json.loads(row["output"]), "amount": "999999.00"})
        result = self._oracle_result("3a", "dispute", cases, wrong_amount)
        self.assertFalse(result["rows"][0]["critical_fields"])
        self.assertFalse(result["rows"][0]["ticket_correct"])

    def test_cache_refuses_a_changed_request(self):
        import pathlib
        import tempfile
        cases = wf.load_cases("settlement", "realistic")[:2]
        steps = {"extract": {"deployment": "oracle-extract", "prompt": "x"},
                 "code": {"deployment": "oracle-code", "prompt": "y"}}
        with tempfile.TemporaryDirectory() as tmp:
            cache = pathlib.Path(tmp) / "c.jsonl"
            wf.call_steps(None, cases, steps, cache=cache, chat_fn=run.oracle_chat(cases))
            again = wf.call_steps(None, cases, steps, cache=cache, chat_fn=lambda *a: self.fail("called again"))
            self.assertEqual(len(again), 4)
            changed = {**steps, "code": {"deployment": "new-tuned-coder", "prompt": "y"}}
            with self.assertRaises(ValueError):
                wf.call_steps(None, cases, changed, cache=cache, chat_fn=run.oracle_chat(cases))

    def test_examples_come_only_from_observed_pairs(self):
        import pathlib
        import tempfile
        for lab, name in (("3a", "lab03a"), ("3b", "lab03b")):
            base = wf.read_jsonl(wf.ROOT / "evidence" / name / "base" / "cases.jsonl")
            with tempfile.TemporaryDirectory() as tmp:
                out = pathlib.Path(tmp) / "examples.md"
                same = run.main(["examples", "--lab", lab, "--before", "oracle", "--after", "oracle", "--out", str(out)])
                self.assertEqual(list(same.values()), [0, 0], lab)  # no win and no wrong ticket to show
                self.assertEqual(out.read_text(encoding="utf-8").count("cannot be made up"), 2, lab)
                wins = run.main(["examples", "--lab", lab, "--before", "base", "--after", "oracle", "--out", str(out)])
                self.assertEqual(list(wins.values()), [sum(not r["ticket_correct"] for r in base), 0], lab)
                self.assertEqual(out.read_text(encoding="utf-8").count("### `"), 5, lab)

    def test_examples_refuse_cases_or_files_that_differ_from_the_scored_run(self):
        import pathlib
        import tempfile
        from unittest import mock
        real = wf.load_cases

        def changed(key, value):
            def load(subtask, split, *args, **kwargs):
                cases = real(subtask, split, *args, **kwargs)
                cases[0] = {**cases[0], key: value(cases[0][key])}
                return cases
            return load
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "examples.md"
            argv = ["examples", "--lab", "3b", "--before", "base", "--after", "oracle", "--out", str(out)]
            for key, value in (("input", lambda text: text + " changed"),
                               ("fields", lambda f: {**f, "sender_reference": "CHANGED"})):
                with mock.patch.object(wf, "load_cases", changed(key, value)), self.assertRaises(SystemExit):
                    run.main(argv)
            self.assertFalse(out.exists())
        before, _ = run.load_pair("3b", "base", "oracle")
        drifted = {**before["manifest"], "hashes": {**before["manifest"]["hashes"], "a-extract/test.jsonl": "0" * 64}}
        with self.assertRaises(SystemExit):
            run.check_sources(drifted)
        unbound = {**before, "rows": [{k: v for k, v in r.items() if k != "extracted"} for r in before["rows"]]}
        with self.assertRaises(SystemExit):
            run.bound_cases(run.LABS["3b"], unbound)

    def test_examples_show_the_scored_answers_and_never_read_a_cache(self):
        import html
        import pathlib
        import tempfile
        from unittest import mock
        real = wf.read_jsonl

        def no_cache(path):
            relative = pathlib.Path(path).resolve().relative_to(wf.ROOT.resolve())
            self.assertNotIn("outputs", relative.parts)
            return real(path)
        rows = {r["id"]: r for r in run.load_pair("3b", "base", "oracle")[0]["rows"]}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(wf, "read_jsonl", no_cache):
            out = pathlib.Path(tmp) / "examples.md"
            run.main(["examples", "--lab", "3b", "--before", "base", "--after", "oracle", "--out", str(out)])
            text = out.read_text(encoding="utf-8")
        first = rows[text.split("### `")[1].split("`")[0]]
        missed = [f for f, hit in first["field_hits"].items() if not hit]
        shown = "; ".join(f"{f}={first['extracted'].get(f)}" if first["extracted"] else f for f in missed)
        self.assertIn(html.escape(shown).replace("|", "\\|"), text)

    def test_handling_names_flags_and_a_failed_gate(self):
        part = {"gate_meets_target": False, "gate_judged": True, "target_precision": 0.95, "min_gate_cases": 30}
        self.assertEqual(run.handling({"stp": False, "reasons": [], "pred_flags": ["CLOCK_UNKNOWN"]}, part),
                         "review: flags CLOCK_UNKNOWN")
        clean = {"stp": True, "reasons": [], "pred_flags": []}
        self.assertIn("gate missed 95% precision", run.handling(clean, part))
        self.assertIn("under 30 straight-through cases", run.handling(clean, {**part, "gate_judged": False}))
        self.assertEqual(run.handling(clean, {**part, "gate_meets_target": True}), "straight through")

    def test_compare_refuses_runs_with_different_contracts(self):
        a = {k: {"x": "1"} for k in wf.CONTRACT_KEYS}
        wf.check_comparable(a, dict(a))
        with self.assertRaises(ValueError):
            wf.check_comparable(a, {**a, "prompts": {"x": "2"}})
        with self.assertRaises(ValueError):
            wf.check_comparable({**a, "hashes": None}, {**a, "hashes": None})

    def test_hourly_route_without_hosting_cost_is_unavailable(self):
        cases = wf.load_cases("settlement", "realistic")
        result = self._oracle_result("3b", "settlement", cases)
        routes = run.price_routes({"extract": "managed-compute", "code": "tuned"})
        wf.add_costs(result["summary"], result["rows"], routes, None)
        self.assertIsNone(result["summary"]["realistic"]["cost"]["per_accepted_case_usd"])
        wf.add_costs(result["summary"], result["rows"], routes, 2.0)
        self.assertAlmostEqual(result["summary"]["realistic"]["cost"]["hosting_usd"], 2.0)
        with self.assertRaises(SystemExit):
            run.price_routes({"extract": "base", "code": "base"})

    def test_failed_gate_sends_everything_to_review(self):
        rows = [{"stp": True, "ticket_correct": i % 2 == 0, "latency": {"extract": 1.0, "code": 1.0},
                 "tokens": {"extract": (1, 1), "code": (1, 1)}, "extract_valid": True, "all_fields": True,
                 "critical_fields": True, "field_hits": {}, "code_correct": True, "code_valid": True, "code": "X",
                 "queue": "q", "gold_queue": "q", "gold_flags": [], "flags_missed": [], "call_errors": []}
                for i in range(10)]
        s = wf.summarize(rows, [], {"manual": 10, "review": 7, "stp_check": 2}, 0.95, min_gate_cases=5)
        self.assertFalse(s["gate_meets_target"])
        self.assertEqual(s["stp_rate_at_target"], 0.0)
        self.assertEqual(s["review_minutes_total"], 70)

    def test_too_few_gate_cases_are_not_judged(self):
        rows = [{"stp": True, "ticket_correct": True, "latency": {"extract": None, "code": None},
                 "tokens": {"extract": (1, 1), "code": (1, 1)}, "extract_valid": True, "all_fields": True,
                 "critical_fields": True, "field_hits": {}, "code_correct": True, "code_valid": True, "code": "X",
                 "queue": "q", "gold_queue": "q", "gold_flags": [], "flags_missed": [], "call_errors": []}
                for _ in range(3)]
        s = wf.summarize(rows, [], {"manual": 10, "review": 7, "stp_check": 2}, 0.95)
        self.assertFalse(s["gate_judged"])
        self.assertIsNone(s["stp_rate_at_target"])
        self.assertEqual(s["review_minutes_total"], 21)


if __name__ == "__main__":
    unittest.main()
