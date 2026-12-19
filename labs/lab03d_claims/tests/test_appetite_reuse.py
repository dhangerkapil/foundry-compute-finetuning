"""Independent exact-receipt import and appetite variability checks. No Azure calls."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from labs.lab03d_claims import appetite
from labs.lab03_trackb import run


class AppetiteImportTests(unittest.TestCase):
    def setUp(self):
        self.case = next(c for c in run.load_cases("3d", ["test"]) if c["subtask"] == "submission")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "outputs/lab03d/base"
        self.evidence = self.root / "evidence/lab03d/base"
        self.cache = self.source / "submission-lob/calls.jsonl"
        self.cache.parent.mkdir(parents=True)
        self.evidence.mkdir(parents=True)
        self.deployment = "fixture-appetite"
        messages = [{"role": "system", "content": appetite.SYSTEM_PROMPT}, {"role": "user", "content": self.case["input"]}]
        self.call = {"id": self.case["id"], "step": "appetite", "deployment": self.deployment,
                     "request_sha256": run.wf.request_sha256(self.deployment, messages, "fixture"),
                     "output": json.dumps(appetite.reference(self.case["fields"])), "error": None,
                     "prompt_tokens": 50, "completion_tokens": 20, "latency_seconds": 1.25,
                     "request_id": "fixture-request", "ts": 1.0}
        self.provenance = {"name": self.deployment, "model": {"name": "gpt-oss-120b", "version": "1"},
                           "created_at": "2026-12-11T00:00:00Z"}
        self.row = {"id": self.case["id"], "case_sha256": run.case_sha256(self.case),
                    "appetite_output": self.call["output"], "tokens": {"appetite": [50, 20]},
                    "latency": {"appetite": 1.25}}
        self.manifest = {"run": "base", "lab": "lab03d", "oracle": False, "variant": "base",
                         "model_provenance": {"appetite": self.provenance}}
        self.write_source()
        self.root_patch = patch.object(run, "ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)

    def write_source(self):
        self.cache.write_text(json.dumps(self.call) + "\n", encoding="utf-8")
        (self.evidence / "cases.jsonl").write_text(json.dumps(self.row) + "\n", encoding="utf-8")
        self.manifest["cases_sha256"] = run.wf.sha256(self.evidence / "cases.jsonl")
        run.dump(self.evidence / "manifest.json", self.manifest)
        run.dump(self.evidence / "summary.json", {"manifest": self.manifest})
        run.dump(self.source / "provenance.json", {"appetite": self.provenance})

    def load(self):
        return run.load_appetite_source("base", [self.case], self.deployment, "fixture")

    def test_import_preserves_exact_call_and_provenance(self):
        receipt = self.load()
        self.assertEqual(receipt["calls"], [self.call])
        self.assertEqual(receipt["provenance"], self.provenance)
        self.assertEqual(receipt["source_manifest_sha256"], hashlib.sha256(receipt["source_manifest_text"].encode()).hexdigest())
        self.assertEqual(receipt["source_manifest_sha256"], run.wf.sha256(self.evidence / "manifest.json"))
        target = self.root / "outputs/lab03d/tuned/submission-lob/calls.jsonl"
        calls = {(self.case["id"], "appetite"): self.call}
        run.import_appetite_calls(target, calls)
        before = target.read_bytes()
        run.import_appetite_calls(target, calls)
        self.assertEqual(target.read_bytes(), before)
        self.assertEqual(run.wf.read_jsonl(target), [self.call])

    def test_oracle_source_is_rejected(self):
        self.manifest["oracle"] = True
        self.write_source()
        with self.assertRaisesRegex(ValueError, "oracle"):
            self.load()

    def test_request_drift_is_rejected_before_import(self):
        self.call["request_sha256"] = "0" * 64
        self.write_source()
        with self.assertRaisesRegex(ValueError, "request differs"):
            self.load()

    def test_source_provenance_drift_is_rejected(self):
        changed = copy.deepcopy(self.provenance)
        changed["model"]["version"] = "2"
        run.dump(self.source / "provenance.json", {"appetite": changed})
        with self.assertRaisesRegex(ValueError, "provenance"):
            self.load()

    def test_source_scored_output_must_match_raw_receipt(self):
        self.row["appetite_output"] = "different output"
        self.write_source()
        with self.assertRaisesRegex(ValueError, "receipt differs"):
            self.load()

    def test_target_existing_draw_is_never_silently_replaced(self):
        target = self.root / "outputs/lab03d/tuned/submission-lob/calls.jsonl"
        target.parent.mkdir(parents=True)
        changed = {**self.call, "ts": 2.0}
        target.write_text(json.dumps(changed) + "\n", encoding="utf-8")
        before = target.read_bytes()
        with self.assertRaisesRegex(ValueError, "different appetite receipts"):
            run.import_appetite_calls(target, {(self.case["id"], "appetite"): self.call})
        self.assertEqual(target.read_bytes(), before)


class AppetiteAgreementTests(unittest.TestCase):
    def test_repeat_reports_sampling_agreement_and_invalid_denominators(self):
        valid = {"valid": True, "prediction": {"recommendation": "refer", "reason_codes": ["LARGE_LOSS"]}}
        invalid = {"valid": False, "prediction": None}
        before = {"manifest": {"contract": {"splits": ["test"]}, "variant": "base"}, "rows": [
            {"id": "one", "split": "test", "subtask": "submission", "appetite_output": "a", "appetite_evaluation": valid},
            {"id": "two", "split": "test", "subtask": "submission", "appetite_output": "bad", "appetite_evaluation": invalid}]}
        after = copy.deepcopy(before)
        after["rows"][0]["appetite_output"] = "same parsed advice, different whitespace"
        result = run.appetite_comparison(before, after)
        self.assertEqual(result["mode"], "independent_base_repeat")
        self.assertEqual(result["by_split"]["test"], {"n": 2, "both_valid": 1, "raw_output_agreement": 0.5,
                         "valid_advisory_agreement": 0.5, "recommendation_agreement": 0.5})

    def test_per_lab_scorecards_do_not_cross_caveats(self):
        basic = {"run": "fixture", "status": "offline fixture", "model_note": "No model call."}
        complaints = run.scorecard({**basic, "lab": "lab03c"}, {})
        claims = run.scorecard({**basic, "lab": "lab03d"}, {})
        self.assertIn("mailroom", complaints)
        self.assertNotIn("Appetite", complaints)
        self.assertNotIn("mailroom", claims)
        self.assertNotIn("Complaint detector", claims)
        self.assertIn("page-reference", claims)
        self.assertIn("Appetite", claims)


if __name__ == "__main__":
    unittest.main()
