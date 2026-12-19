"""Seven exact helper checks of the adjacent non-launching diagnostic excerpt.

All seven retained test methods, setUp and options are unchanged. The
original eighth full-wrapper dispatch test is excluded because this
artifact contains no operational main entry point. Its original eight-test
run remains separately recorded, with exact original source/output hashes.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "harness"), str(ROOT)]
spec = importlib.util.spec_from_file_location("q96_wrapper", Path(__file__).with_name("Q96-diagnostics.py"))
wrapper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wrapper)
from labs.round3 import validation_resume as vr


class DiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.public = self.root / "evidence/round3/q96"
        self.attempt = "a" * 32
        self.secret = "synthetic" * 4
        endpoint = "https" + "://" + "diagnostic-example.invalid"
        self.settings = SimpleNamespace(openai_endpoint=endpoint, project_endpoint=endpoint + "/project",
            subscription_id="", tenant_id="", resource_group="", account_name="", project_name="",
            api_key=self.secret, client_secret="", password="", access_token="")

    def options(self, action="capture"):
        return dict(root=self.root, public=self.public, attempt=self.attempt, action=action, vr=vr)

    def test_exact_candidate_and_operation_only(self):
        wrapper.require_q96(wrapper.CANDIDATE, wrapper.OPERATION)
        for candidate, operation in [("a-code-e2-lr03-bs1-r1", wrapper.OPERATION),
                                     (wrapper.CANDIDATE, "b-extract-e2-cont2")]:
            with self.assertRaises(ValueError):
                wrapper.require_q96(candidate, operation)

    def test_permission_error_retains_errno_path_and_traceback(self):
        try:
            raise PermissionError(13, "Access denied", str(self.root / "outputs/receipt.json"))
        except PermissionError as error:
            error.winerror = 5
            value = wrapper.failure_diagnostic(error, self.settings, root=self.root, vr=vr)
        self.assertEqual(value["qualified_error_type"], "builtins.PermissionError")
        self.assertEqual((value["errno"], value["winerror"]), (13, 5))
        self.assertEqual(value["touched_paths"]["filename"], "[WORKSPACE]/outputs/receipt.json")
        self.assertIn("PermissionError", value["traceback"])
        self.assertNotIn(str(self.root), json.dumps(value))
        self.assertFalse(value["traceback_locals_captured"])

    def test_chained_error_removes_credentials_and_url_query(self):
        try:
            try:
                raise ValueError("api" + "_key=" + self.secret)
            except ValueError as cause:
                error = RuntimeError("request failed: " + self.settings.openai_endpoint)
                error.request = SimpleNamespace(
                    url=self.settings.openai_endpoint.replace("://", "://user:" + self.secret + "@")
                        + "/openai/v1/chat/completions?sig=" + self.secret + "#private-fragment",
                    headers={"Authorization": "Bearer " + self.secret})
                raise error from cause
        except RuntimeError as error:
            value = wrapper.failure_diagnostic(error, self.settings, root=self.root, vr=vr)
        payload = json.dumps(value)
        for private in (self.secret, "user:", "sig=", "private-fragment", "diagnostic-example.invalid", "Authorization"):
            self.assertNotIn(private, payload)
        self.assertIn("ValueError", value["traceback"])
        self.assertIn("RuntimeError", value["traceback"])
        self.assertEqual(value["touched_url"]["path"], "/openai/v1/chat/completions")
        self.assertTrue(value["touched_url"]["userinfo_query_fragment_removed"])

    def test_shared_hostname_uses_longest_matching_endpoint_path(self):
        for path, expected in [("/openai/v1/chat/completions", "openai_endpoint"),
                               ("/project/openai/v1/chat/completions", "project_endpoint"),
                               ("/project-other", "openai_endpoint")]:
            error = RuntimeError("request failed")
            error.request = SimpleNamespace(url=self.settings.openai_endpoint + path)
            value = wrapper.failure_diagnostic(error, self.settings, root=self.root, vr=vr)
            self.assertEqual(value["touched_url"]["endpoint"], expected)

    def test_exclusive_receipt_and_exact_reference(self):
        result = wrapper.record_failure(PermissionError(13, "Access denied"), self.settings, **self.options())
        self.assertTrue(result["recorded"])
        target = self.root / result["reference"]["path"]
        before = target.read_bytes()
        self.assertEqual(result["reference"]["sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(wrapper.diagnostic_reference(self.settings, **self.options()), result)
        second = wrapper.record_failure(RuntimeError("different"), self.settings, **self.options())
        self.assertFalse(second["recorded"])
        self.assertEqual(second["diagnostic_error_type"], "FileExistsError")
        self.assertEqual(target.read_bytes(), before)

    def test_write_failure_is_nonthrowing_and_keeps_raw_in_memory(self):
        with patch.object(Path, "open", side_effect=PermissionError(13, "Cannot write")):
            result = wrapper.record_failure(PermissionError(13, "original"), self.settings, **self.options())
        self.assertEqual(result, {"recorded": False, "diagnostic_error_type": "PermissionError"})
        self.assertFalse(any(self.public.rglob("*.json")))

    def test_wrong_receipt_identity_is_not_linked(self):
        result = wrapper.record_failure(RuntimeError("capture failed"), self.settings, **self.options())
        target = self.root / result["reference"]["path"]
        value = json.loads(target.read_bytes())
        value["operation_id"] = "b-extract-e2-cont2"
        target.write_text(json.dumps(value))
        result = wrapper.diagnostic_reference(self.settings, **self.options())
        self.assertFalse(result["recorded"])
        self.assertEqual(result["diagnostic_error_type"], "ValueError")



if __name__ == "__main__":
    unittest.main(verbosity=2)
