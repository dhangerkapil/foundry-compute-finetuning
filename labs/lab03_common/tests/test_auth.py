"""Offline verification of credential preparation before workflow concurrency."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from labs.lab03_common import workflow as wf
from fsi_ft.clients import TOKEN_SCOPE


class WorkflowAuthTests(unittest.TestCase):
    def setUp(self):
        self.settings = SimpleNamespace(openai_endpoint="https://example.test",
                                        tenant_id="test-tenant", azure_config_dir="test-cli-profile")
        self.cases = [{"id": str(i), "input": f"case {i}"} for i in range(8)]
        self.steps = {"extract": {"deployment": "base", "prompt": "extract fields"}}

    def test_cli_token_is_warmed_once_before_workers_and_hashes_stay_identical(self):
        main_thread = threading.get_ident()
        underlying = Mock()
        events = []

        def token(*scopes, **kwargs):
            self.assertEqual(threading.get_ident(), main_thread)
            self.assertEqual(scopes, (TOKEN_SCOPE,))
            self.assertEqual(kwargs, {"tenant_id": "test-tenant"})
            events.append("warm")
            return SimpleNamespace(token="offline-only", expires_on=time.time() + 3600)

        underlying.get_token.side_effect = token

        def cli(**kwargs):
            self.assertEqual(os.environ["AZURE_CONFIG_DIR"], "test-cli-profile")
            self.assertEqual(kwargs, {"tenant_id": "test-tenant", "process_timeout": 120})
            events.append("cli")
            return underlying

        client = SimpleNamespace(close=Mock())

        def make_client(settings, **kwargs):
            self.assertEqual(events, ["cli", "warm"])
            self.assertIs(settings, self.settings)
            self.assertEqual((kwargs["timeout"], kwargs["max_retries"]), (120, 5))
            client.credential = kwargs["credential"]
            return client

        def chat(settings, deployment, messages, **kwargs):
            self.assertNotEqual(threading.get_ident(), main_thread)
            self.assertEqual(kwargs["max_completion_tokens"], 2048)
            self.assertIs(kwargs["client"], client)
            client.credential.get_token(TOKEN_SCOPE, tenant_id="test-tenant")
            return {"output": "{}", "latency_seconds": 0, "prompt_tokens": 1, "completion_tokens": 1}

        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {}, clear=False), \
                patch("azure.identity.AzureCliCredential", side_effect=cli), \
                patch("fsi_ft.clients.make_client", side_effect=make_client), \
                patch("fsi_ft.clients.chat", side_effect=chat):
            cache = Path(temp) / "calls.jsonl"
            rows = wf.call_steps(self.settings, self.cases, self.steps, cache=cache, concurrency=4)
            self.assertEqual(len(rows), 8)
            self.assertTrue(all(row["error"] is None for row in rows.values()))
            for case in self.cases:
                contract = {"endpoint": "https://example.test", "deployment": "base",
                            "messages": [{"role": "system", "content": "extract fields"},
                                         {"role": "user", "content": case["input"]}],
                            "options": {"max_completion_tokens": 2048}}
                expected = hashlib.sha256(json.dumps(contract, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
                self.assertEqual(rows[(case["id"], "extract")]["request_sha256"], expected)
        underlying.get_token.assert_called_once()
        client.close.assert_called_once()

    def test_auth_failure_precedes_threads_and_cache_writes(self):
        credential = Mock()
        credential.get_token.side_effect = RuntimeError("offline credential failure")
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {}, clear=False), \
                patch("azure.identity.AzureCliCredential", return_value=credential), \
                patch("fsi_ft.clients.make_client") as make_client, \
                patch.object(wf, "ThreadPoolExecutor") as pool:
            cache = Path(temp) / "calls.jsonl"
            with self.assertRaisesRegex(RuntimeError, "offline credential failure"):
                wf.call_steps(self.settings, self.cases, self.steps, cache=cache)
            self.assertFalse(cache.exists())
            make_client.assert_not_called()
            pool.assert_not_called()

    def test_complete_cache_resumes_without_authentication(self):
        with tempfile.TemporaryDirectory() as temp:
            cache = Path(temp) / "calls.jsonl"
            expected = wf.call_steps(self.settings, self.cases, self.steps, cache=cache,
                                     chat_fn=lambda *_: {"output": "{}"})
            before = cache.read_bytes()
            with patch("azure.identity.AzureCliCredential") as cli:
                actual = wf.call_steps(self.settings, self.cases, self.steps, cache=cache)
            cli.assert_not_called()
            self.assertEqual(actual, expected)
            self.assertEqual(cache.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
