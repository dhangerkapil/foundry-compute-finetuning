"""Local receipt tests; all credentials and HTTP calls are mocked."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

from labs.lab06 import cleanup


def _module(name, **attributes):
    module = ModuleType(name)
    module.__dict__.update(attributes)
    return module


def _response(status, body=None):
    return SimpleNamespace(
        status_code=status, json=Mock(return_value=body), raise_for_status=Mock()
    )


class CleanupTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(prefix="lab06-cleanup-test-"))
        self.run = Path(folder)
        self.receipt = self.run / "deletion.json"
        self.settings = SimpleNamespace(
            project_endpoint="https://unit-test.invalid/api/projects/fixture",
            tenant_id="fixture-tenant",
        )
        self.intent = {
            "session_id": "session_unit_test",
            "model": "openai/gpt-oss-120b",
            "finished_at": "2030-01-01T00:00:00+00:00",
            "endpoint_sha256": hashlib.sha256(self.settings.project_endpoint.encode()).hexdigest(),
            "user_metadata": {"owner_task": "T96", "run_nonce": "unit-test"},
        }
        (self.run / "lifecycle.json").write_text(json.dumps(self.intent), encoding="utf-8")
        self.terminal = {
            "status": "succeeded", "base_model": self.intent["model"],
            "user_metadata": self.intent["user_metadata"],
        }
        self.checkpoints = {"checkpoints": [{"checkpoint_id": "sampler-unit-test"}]}
        self.http = MagicMock()
        self.http.__enter__.return_value = self.http
        self.credential = Mock()
        self.credential.get_token.return_value = SimpleNamespace(token="unit-test-token")

        def save(path, value, settings=None):
            path.write_text(json.dumps(value), encoding="utf-8")

        identity = _module("azure.identity", AzureCliCredential=Mock(return_value=self.credential))
        config = _module("fsi_ft.config", Settings=SimpleNamespace(load=Mock(return_value=self.settings)))
        self.enterContext(patch.dict(sys.modules, {
            "httpx": _module("httpx", Client=Mock(return_value=self.http)),
            "azure": _module("azure", __path__=[], identity=identity),
            "azure.identity": identity,
            "fsi_ft": _module("fsi_ft", __path__=[], config=config),
            "fsi_ft.config": config,
            "labs.lab00.run_cloud": _module(
                "labs.lab00.run_cloud", enabled=Mock(), save=save,
                stamp=lambda: "2030-01-01T00:00:01+00:00",
            ),
        }))
        # cleanup.main still uses the real watchdog owned_id validation.
        self.enterContext(patch.object(cleanup.time, "sleep"))

    def invoke(self):
        with patch.object(sys, "argv", ["cleanup", "--run", str(self.run), "--execute"]):
            cleanup.main()

    def read_receipt(self):
        return json.loads(self.receipt.read_text(encoding="utf-8"))

    def first_cleanup(self):
        self.http.get.side_effect = [
            _response(200, self.terminal), _response(200, self.checkpoints),
            _response(404), _response(404),
        ]

        def delete_after_archive(*args, **kwargs):
            archive = self.read_receipt()
            self.assertEqual(archive["status"], "archived_ready_for_delete")
            self.assertEqual(archive["terminal_before"], self.terminal)
            self.assertEqual(archive["checkpoints_before"], self.checkpoints)
            self.assertFalse(archive["session_absence_confirmed"])
            return _response(204)

        self.http.delete.side_effect = delete_after_archive
        self.invoke()
        return self.read_receipt()

    def test_first_cleanup_archives_before_delete_and_checks_both_scopes(self):
        result = self.first_cleanup()
        self.assertEqual(result["status"], "deleted_and_absence_confirmed")
        self.assertEqual(result["history"], [])
        self.assertTrue(result["session_absence_confirmed"])
        self.assertTrue(result["checkpoint_scope_absent"])
        self.assertEqual(result["delete_http"], 204)
        self.assertEqual(result["after_get_http"], 404)
        self.assertEqual(result["after_checkpoints_http"], 404)
        self.http.delete.assert_called_once()
        self.assertEqual(self.http.get.call_count, 4)
        self.credential.close.assert_called_once()

    def test_absent_rerun_preserves_archive_and_flat_history(self):
        original = self.first_cleanup()
        self.http.delete.reset_mock()
        self.http.get.reset_mock()
        self.http.get.side_effect = [_response(404), _response(404)]
        self.invoke()
        second = self.read_receipt()
        self.assertEqual(second["status"], "already_absent_no_delete")
        self.assertTrue(second["session_absence_confirmed"])
        self.assertTrue(second["checkpoint_scope_absent"])
        self.assertEqual(second["history"], [
            {key: value for key, value in original.items() if key != "history"}
        ])
        self.assertEqual(second["history"][0]["checkpoints_before"], self.checkpoints)
        self.http.delete.assert_not_called()
        self.assertEqual(self.http.get.call_count, 2)
        self.assertTrue(self.http.get.call_args_list[1].args[0].endswith("/checkpoints"))

        self.http.get.side_effect = [_response(404), _response(404)]
        self.invoke()
        third = self.read_receipt()
        self.assertEqual(len(third["history"]), 2)
        self.assertEqual(third["history"][0], second["history"][0])
        self.assertEqual(third["history"][1], {
            key: value for key, value in second.items() if key != "history"
        })

    def test_session_404_does_not_confirm_cleanup_when_checkpoint_scope_is_not_404(self):
        original = self.first_cleanup()
        for checkpoint_status in (200, 403):
            with self.subTest(checkpoint_status=checkpoint_status):
                self.http.delete.reset_mock()
                self.http.get.side_effect = [_response(404), _response(checkpoint_status)]
                with self.assertRaisesRegex(RuntimeError, "checkpoint scope returned HTTP"):
                    self.invoke()
                result = self.read_receipt()
                self.assertEqual(result["status"], "session_absent_checkpoint_scope_unverified")
                self.assertFalse(result["session_absence_confirmed"])
                self.assertFalse(result["checkpoint_scope_absent"])
                self.assertEqual(result["after_checkpoints_http"], checkpoint_status)
                self.assertEqual(result["history"][0], {
                    key: value for key, value in original.items() if key != "history"
                })
                self.http.delete.assert_not_called()


if __name__ == "__main__":
    unittest.main()
