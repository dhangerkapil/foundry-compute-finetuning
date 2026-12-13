"""Independent regression checks for the Track B scorer's claims integration."""
import copy
from contextlib import ExitStack, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from labs.lab03d_claims import appetite
from labs.lab03_trackb import run


class ClaimsIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = next(c for c in run.load_cases("3d", ["test"]) if c["subtask"] == "submission")

    def calls(self, appetite_output=None):
        case = self.case
        answers = {"extract": json.dumps(case["fields"]), "code": json.dumps({"code": case["gold_code"]}),
                   "appetite": json.dumps(appetite.reference(case["fields"])) if appetite_output is None else appetite_output}
        return {(case["id"], step): {"output": output, "prompt_tokens": tokens,
                                    "completion_tokens": tokens * 2, "latency_seconds": latency}
                for step, output, tokens, latency in
                (("extract", answers["extract"], 10, 1.0), ("code", answers["code"], 30, 2.0),
                 ("appetite", answers["appetite"], 50, 100.0))}

    def test_appetite_strict_output_is_not_salvaged_by_workflow(self):
        reply = "Coverage approved.\n```json\n" + json.dumps(appetite.reference(self.case["fields"])) + "\n```"
        row = run.score_rows([self.case], self.calls(reply), "3d")[0]
        self.assertFalse(row["appetite_evaluation"]["valid"])
        self.assertFalse(row["ticket_correct"])
        self.assertIn("APPETITE_OUTPUT_INVALID", row["ticket"]["flags"])

    def test_total_usage_and_latency_include_prompted_appetite(self):
        rows = run.score_rows([self.case], self.calls(), "3d")
        summary = run.summarize(rows, "3d", {}, None)["test"]
        self.assertEqual(summary["prompt_tokens"], 90)
        self.assertEqual(summary["completion_tokens"], 180)
        self.assertGreaterEqual(summary["latency_p95_seconds"], 100)

    def test_guideline_file_is_explicitly_bound_to_evidence(self):
        contract = run.source_contract([self.case], "3d", ["test"])
        bound = dict(contract.get("hashes", {}), **contract.get("scoring_code", {}))
        self.assertIn("labs/lab03d_claims/appetite-guideline.md", bound)

    def test_missing_appetite_call_keeps_case_and_error_in_denominator(self):
        calls = self.calls()
        del calls[(self.case["id"], "appetite")]
        rows = run.score_rows([self.case], calls, "3d")
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["ticket_correct"])
        self.assertFalse(rows[0]["appetite_evaluation"]["valid"])
        self.assertIn("missing call", rows[0]["call_errors"])
        self.assertFalse(rows[0]["stp"])

    def test_missing_appetite_price_makes_total_cost_unavailable(self):
        rows = run.score_rows([self.case], self.calls(), "3d")
        card = {"input_per_million": 1.0, "output_per_million": 2.0}
        cost = run.summarize(rows, "3d", {"extract": card, "code": card}, None)["test"]["cost"]
        self.assertIsNone(cost["model_usd"])
        self.assertIsNone(cost["per_accepted_case_usd"])

    def test_absent_appetite_classes_have_zero_count_and_unavailable_recall(self):
        rows = run.score_rows([self.case], self.calls(), "3d")
        result = run.summarize(rows, "3d", {}, None)["test"]["appetite"]["per_recommendation_recall"]
        actual = appetite.reference(self.case["fields"])["recommendation"]
        self.assertEqual(set(result), {"refer", "request_information", "manual_review"})
        for label in result:
            self.assertEqual(result[label]["n"], int(label == actual))
            self.assertEqual(result[label]["recall"], 1.0 if label == actual else None)


class PairedEvidenceTests(unittest.TestCase):
    """Fixtures describe no real cloud run and are confined to a temporary folder."""
    @classmethod
    def setUpClass(cls):
        cls.cases = run.load_cases("3d", ["test"])
        cls.contract = run.source_contract(cls.cases, "3d", ["test"])
        cls.contract["appetite_deployment"] = "fixture-appetite"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        # Copy only this repo's public frozen sources named by the evidence contract.
        # File validation stays real while test evidence remains isolated from the repo.
        for relative in {**self.contract["hashes"], **self.contract["scoring_code"]}:
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((run.ROOT / relative).read_bytes())
        self.rows = [{"id": case["id"], "split": case["split"], "case_sha256": run.case_sha256(case)}
                     for case in self.cases]
        base_model = "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10"
        self.manifests = {}
        for variant in ("base", "tuned"):
            provenance = {step: {"name": "fixture-" + variant + "-" + step,
                                 "model": base_model if variant == "base" else
                                 {"name": "gpt-oss-20b-11.ft-11111111111111111111111111111111-fsi-lab01-b-" + step},
                                 "created_at": "2026-12-11T00:00:00Z"} for step in ("extract", "code")}
            provenance["appetite"] = {"name": "fixture-appetite", "model": {"name": "gpt-oss-120b", "version": "1"},
                                       "created_at": "2026-12-11T00:00:00Z"}
            self.manifests[variant] = {"contract": copy.deepcopy(self.contract), "oracle": False, "variant": variant,
                                      "model_note": "Offline test fixture, not model evidence.",
                                      "appetite_calls_sha256": "f" * 64,
                                      "appetite_source": {"run": "base", "calls_sha256": "f" * 64} if variant == "tuned" else None,
                                      "model_provenance": provenance,
                                      "price_routes": {step: {"route": "oss120b" if step == "appetite" else
                                                               "managed-compute" if variant == "base" else "tuned"}
                                                       for step in provenance}}
            self.write(variant)
        self.patch_root = patch.object(run, "ROOT", self.root)
        self.patch_root.start()
        self.addCleanup(self.patch_root.stop)

    def write(self, variant, rows=None):
        folder = self.root / "evidence/lab03d" / variant
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "cases.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in (self.rows if rows is None else rows)), encoding="utf-8")
        manifest = self.manifests[variant]
        manifest["cases_sha256"] = run.wf.sha256(path)
        (folder / "summary.json").write_text(json.dumps({"manifest": manifest, "summary": {}}), encoding="utf-8")

    def test_complete_unique_frozen_pair_loads(self):
        pair = run.load_pair("3d", "base", "tuned")
        self.assertEqual([len(value["rows"]) for value in pair], [150, 150])

    def test_duplicate_row_cannot_be_deduplicated_by_paired_stats(self):
        self.write("tuned", self.rows + [self.rows[0]])
        with self.assertRaises(ValueError):
            run.load_pair("3d", "base", "tuned")

    def test_matching_partial_runs_are_not_the_full_frozen_split(self):
        for variant in ("base", "tuned"):
            self.write(variant, self.rows[:-1])
        with self.assertRaises(ValueError):
            run.load_pair("3d", "base", "tuned")

    def test_changed_case_snapshot_rejects_pair(self):
        changed = copy.deepcopy(self.rows)
        changed[0]["case_sha256"] = "0" * 64
        self.write("tuned", changed)
        with self.assertRaises(ValueError):
            run.load_pair("3d", "base", "tuned")

    def test_repointed_appetite_alias_is_not_a_fixed_comparator(self):
        self.manifests["tuned"]["model_provenance"]["appetite"]["model"]["version"] = "2"
        self.write("tuned")
        with self.assertRaises(ValueError):
            run.load_pair("3d", "base", "tuned")

    def test_oracle_cannot_be_compared_as_model_evidence(self):
        self.manifests["tuned"]["oracle"] = True
        self.write("tuned")
        with self.assertRaises(ValueError):
            run.load_pair("3d", "base", "tuned")

    def test_tuned_comparison_rejects_independently_sampled_appetite(self):
        self.manifests["tuned"]["appetite_source"] = None
        self.write("tuned")
        with self.assertRaisesRegex(ValueError, "frozen appetite"):
            run.load_pair("3d", "base", "tuned")

    def test_tuned_comparison_rejects_different_appetite_receipts(self):
        self.manifests["tuned"]["appetite_calls_sha256"] = "e" * 64
        self.manifests["tuned"]["appetite_source"]["calls_sha256"] = "e" * 64
        self.write("tuned")
        with self.assertRaisesRegex(ValueError, "frozen appetite"):
            run.load_pair("3d", "base", "tuned")


class DeploymentLineageTests(unittest.TestCase):
    def test_untuned_names_are_not_fine_tuned_artifacts(self):
        for name in ("gpt-oss-20b", "gpt-oss-20b-11", "gpt-oss-20b-12",
                     "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10",
                     "gpt-oss-120b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                run.validate_routes({"extract": {"model": {"name": name}}}, {"extract": {"route": "tuned"}})

    def test_live_format_of_fine_tuned_artifact_is_supported(self):
        # Format observed in the committed Lab 0 receipt; this ID is a test fixture.
        name = "gpt-oss-20b-11.ft-11111111111111111111111111111111-fsi-lab01-b-extract"
        run.validate_routes({"extract": {"model": {"name": name}}}, {"extract": {"route": "tuned"}})


class CacheProvenanceTests(unittest.TestCase):
    """No network is available to these orchestration tests."""
    def setUp(self):
        self.case = next(c for c in run.load_cases("3d", ["test"]) if c["subtask"] == "submission")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cache_root = self.root / "outputs/lab03d/cached"
        self.cache = self.cache_root / "submission-lob/calls.jsonl"
        self.cache.parent.mkdir(parents=True)
        self.args = SimpleNamespace(lab="3d", splits=["test"], run="cached", oracle=False,
                                    extract_deployment="fixture-base", code_deployment="fixture-base",
                                    appetite_deployment="fixture-appetite", extract_price="managed-compute",
                                    code_price="managed-compute", appetite_price="oss120b", hosting_usd=0.01,
                                    concurrency=1, status="test fixture", model_note="No real model calls")
        self.provenance = {step: {"name": "fixture-base",
                                 "model": "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10",
                                 "created_at": "2026-12-11T00:00:00Z"} for step in ("extract", "code")}
        self.provenance["appetite"] = {"name": "fixture-appetite", "model": {"name": "gpt-oss-120b", "version": "1"},
                                       "created_at": "2026-12-11T00:00:00Z"}
        self.calls = {}
        for step, output in (("extract", self.case["fields"]), ("code", {"code": self.case["gold_code"]}),
                             ("appetite", appetite.reference(self.case["fields"]))):
            prompt = (appetite.SYSTEM_PROMPT if step == "appetite" else
                      run.wf.load_prompt("b-extract.submission" if step == "extract" else "b-code.lob"))
            messages = [{"role": "system", "content": prompt}, {"role": "user", "content": self.case["input"]}]
            self.calls[(self.case["id"], step)] = {"id": self.case["id"], "step": step, "error": None,
                                                 "output": json.dumps(output), "latency_seconds": 1.0,
                                                 "prompt_tokens": 10, "completion_tokens": 10,
                                                 "deployment": self.provenance[step]["name"], "request_sha256":
                                                 run.wf.request_sha256(self.provenance[step]["name"], messages, "fixture")}
        self.cache.write_text("".join(json.dumps(value) + "\n" for value in self.calls.values()), encoding="utf-8")

    def invoke(self, *, live_provenance=None, argv=None):
        with ExitStack() as stack, redirect_stdout(io.StringIO()):
            stack.enter_context(patch.object(run, "ROOT", self.root))
            stack.enter_context(patch.object(run, "load_cases", return_value=[self.case]))
            stack.enter_context(patch.object(run, "source_contract", return_value={"splits": ["test"]}))
            stack.enter_context(patch("labs.lab00.run_cloud.enabled", return_value=None))
            stack.enter_context(patch("fsi_ft.config.Settings.load", return_value=SimpleNamespace(openai_endpoint="fixture")))
            arm = stack.enter_context(patch.object(run, "deployment_provenance", return_value=live_provenance,
                                                   side_effect=None if live_provenance else AssertionError("ARM must not be called")))
            stack.enter_context(patch.object(run, "training_lineage", return_value={}))
            stack.enter_context(patch("azure.identity.AzureCliCredential", side_effect=AssertionError("No sign-in allowed")))
            client = stack.enter_context(patch("fsi_ft.clients.make_client", side_effect=AssertionError("No client allowed")))
            result = run.score(self.args) if argv is None else run.main(argv)
            return result, arm.call_count, client.call_count

    def test_orphan_live_cache_cannot_be_relabelled_with_current_identity(self):
        with self.assertRaises(ValueError):
            self.invoke(live_provenance=self.provenance)

    def test_complete_saved_run_can_be_rescored_after_deletion_without_arm(self):
        run.dump(self.cache_root / "provenance.json", self.provenance)
        result, arm_calls, clients = self.invoke()
        self.assertEqual(arm_calls, 0)
        self.assertEqual(clients, 0)
        self.assertEqual(result["manifest"]["model_provenance"], self.provenance)

    def test_incomplete_run_refuses_changed_deployment_incarnation(self):
        run.dump(self.cache_root / "provenance.json", self.provenance)
        self.cache.write_text(json.dumps(next(iter(self.calls.values()))) + "\n", encoding="utf-8")
        changed = copy.deepcopy(self.provenance)
        changed["extract"]["created_at"] = "2026-12-12T00:00:00Z"
        with self.assertRaises(ValueError):
            self.invoke(live_provenance=changed)

    def test_explicit_cache_only_preserves_receipts_and_never_reads_arm(self):
        self.args.cache_only = True
        run.dump(self.cache_root / "provenance.json", self.provenance)
        original = self.cache.read_bytes()
        result, arm, clients = self.invoke()
        self.assertEqual((arm, clients), (0, 0))
        self.assertEqual(self.cache.read_bytes(), original)
        self.assertTrue(result["manifest"]["cache_only_rescore"])

    def test_explicit_cache_only_fails_incomplete_cache_without_arm(self):
        self.args.cache_only = True
        run.dump(self.cache_root / "provenance.json", self.provenance)
        self.cache.write_text(json.dumps(next(iter(self.calls.values()))) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "complete successful"):
            self.invoke()

    def test_cached_cli_model_notes_describe_each_scored_variant(self):
        models = {"managed-compute": self.provenance["extract"]["model"],
                  "tuned": {"name": "gpt-oss-20b-11.ft-fixture"},
                  "oss120b": {"name": "gpt-oss-120b", "version": "1"}}
        scenarios = (
            ("managed-compute", "managed-compute", "base", "Untuned base extractor and coder"),
            ("tuned", "tuned", "tuned", "Fine-tuned extractor and coder"),
            ("tuned", "managed-compute", "comparator_or_mixed", "extractor is fine-tuned 20B; coder is untuned base 20B"),
            ("managed-compute", "tuned", "comparator_or_mixed", "extractor is untuned base 20B; coder is fine-tuned 20B"),
            ("oss120b", "oss120b", "comparator_or_mixed", "extractor is untuned 120B comparator; coder is untuned 120B comparator"),
        )
        cache_before = self.cache.read_bytes()
        for extract, code, variant, description in scenarios:
            with self.subTest(extract=extract, code=code):
                for step, route in (("extract", extract), ("code", code)):
                    self.provenance[step]["model"] = models[route]
                run.dump(self.cache_root / "provenance.json", self.provenance)
                result, arm, clients = self.invoke(argv=[
                    "score", "--lab", "3d", "--run", "cached", "--splits", "test", "--cache-only",
                    "--extract-deployment", "fixture-base", "--code-deployment", "fixture-base",
                    "--appetite-deployment", "fixture-appetite", "--extract-price", extract,
                    "--code-price", code, "--appetite-price", "oss120b", "--status", "measured",
                ])
                manifest = result["manifest"]
                self.assertEqual((arm, clients), (0, 0))
                self.assertEqual(manifest["variant"], variant)
                self.assertIn(description, manifest["model_note"])
                self.assertNotIn("Base-only", manifest["model_note"])
                self.assertNotIn("provisional", manifest["model_note"])
                folder = self.root / "evidence/lab03d/cached"
                self.assertEqual(json.loads((folder / "manifest.json").read_text())["model_note"], manifest["model_note"])
                self.assertEqual(json.loads((folder / "summary.json").read_text())["manifest"]["model_note"], manifest["model_note"])
                self.assertIn(manifest["model_note"], (folder / "scorecard.md").read_text())
                self.assertEqual(self.cache.read_bytes(), cache_before)

    def test_explicit_model_note_is_preserved_for_tuned_run(self):
        for step in ("extract", "code"):
            setattr(self.args, step + "_price", "tuned")
            self.provenance[step]["model"] = {"name": "gpt-oss-20b-11.ft-fixture"}
        self.args.model_note = "Fixture tuned comparison with an explicit serving qualification."
        run.dump(self.cache_root / "provenance.json", self.provenance)
        result, arm, clients = self.invoke()
        self.assertEqual((arm, clients), (0, 0))
        self.assertEqual(result["manifest"]["variant"], "tuned")
        self.assertEqual(result["manifest"]["model_note"], self.args.model_note)

    def test_oracle_has_no_base_model_note(self):
        self.args.oracle = True
        self.args.run = "oracle-fixture"
        self.args.model_note = "Base-only provisional evidence"
        result, arm, clients = self.invoke()
        self.assertEqual((arm, clients), (0, 0))
        self.assertNotIn("Base-only", result["manifest"]["model_note"])
        self.assertIn("deterministic oracle", result["manifest"]["model_note"])


if __name__ == "__main__":
    unittest.main()
