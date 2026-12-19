"""Eighteen exact helper checks of the adjacent non-launching excerpt.

The three retained classes, all their methods, and the denied fixture are
exact source copies. Two original ScopeTests are omitted: they require the
internal old/new full launchers and are recorded separately in the original
20-test receipt. The setup imports the published helper file and the same
validation sanitizer from this repository. No orchestration is tested here.
"""
import ctypes
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[3]
V2 = Path(__file__).with_name("J1342-supervisor-v2-helpers.py")
spec = importlib.util.spec_from_file_location("continuation_group_v2", V2)
wrapper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wrapper)
sys.path[:0] = [str(ROOT / "harness"), str(ROOT)]
from labs.round3 import validation_resume as vr


def denied(source=None, target=None, winerror=32):
    value = PermissionError(13, "Access denied", str(source or "state.tmp"))
    value.winerror = winerror
    if target is not None:
        value.filename2 = str(target)
    return value


class StatePublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.destination = self.directory / "state.json"
        self.destination.write_bytes(b'{"old": true}\n')
        self.status = {"status": "running", "automatic_retry": False}
        self.elapsed = 0.0
        self.calls = []

    def sleep(self, delay):
        self.elapsed += delay

    def options(self, **kwargs):
        return dict(sleep=self.sleep, monotonic=lambda: self.elapsed,
                    wall_clock=lambda: 100 + self.elapsed, **kwargs)

    def test_success_is_complete_atomic_json(self):
        count = wrapper.atomic_state_write(self.directory, self.status, **self.options())
        self.assertEqual(count, 1)
        self.assertEqual(json.loads(self.destination.read_bytes()), self.status)
        self.assertFalse(list(self.directory.glob("*.tmp")))

    def test_access_sharing_and_lock_errors_retry_same_bytes_once(self):
        for winerror in (5, 32, 33):
            self.calls.clear()
            def replace(source, target):
                self.calls.append((source, target, source.read_bytes()))
                if len(self.calls) == 1:
                    raise denied(source, target, winerror)
                os.replace(source, target)
            with patch.object(wrapper.subprocess, "Popen", side_effect=AssertionError("No child")), \
                 patch.object(wrapper.subprocess, "run", side_effect=AssertionError("No command")):
                count = wrapper.atomic_state_write(self.directory, self.status,
                                                   replace=replace, **self.options())
            self.assertEqual(count, 2)
            self.assertEqual(self.calls[0], self.calls[1])
            self.assertEqual(json.loads(self.destination.read_bytes()), self.status)

    def test_exhaustion_keeps_original_snapshot_and_exact_temp(self):
        original = self.destination.read_bytes()
        error = denied()
        def replace(source, target):
            self.calls.append((source, target))
            raise error
        with self.assertRaises(PermissionError) as caught:
            wrapper.atomic_state_write(self.directory, self.status, replace=replace,
                                       **self.options())
        self.assertIs(caught.exception, error)
        self.assertEqual(len(self.calls), wrapper.STATE_REPLACE_ATTEMPTS)
        self.assertLessEqual(self.elapsed, wrapper.STATE_REPLACE_SECONDS)
        self.assertEqual(self.destination.read_bytes(), original)
        leftovers = list(self.directory.glob("*.tmp"))
        self.assertEqual(len(leftovers), 1)
        self.assertEqual(json.loads(leftovers[0].read_bytes()), self.status)

    def test_unclassified_permission_and_other_errors_are_not_retried(self):
        for error in (PermissionError(13, "no winerror"), denied(winerror=123),
                      OSError(28, "disk full"), ValueError("bad destination")):
            with patch.object(wrapper.os, "replace", side_effect=error) as replace:
                with self.assertRaises(type(error)) as caught:
                    wrapper.atomic_state_write(self.directory, self.status, **self.options())
            self.assertIs(caught.exception, error)
            self.assertEqual(replace.call_count, 1)
        self.assertEqual(self.elapsed, 0)

    def test_expired_horizon_allows_no_retry_or_sleep(self):
        with patch.object(wrapper.os, "replace", side_effect=denied()) as replace:
            with self.assertRaises(PermissionError):
                wrapper.atomic_state_write(self.directory, self.status, deadline_epoch=99,
                                           **self.options())
        self.assertEqual(replace.call_count, 1)
        self.assertEqual(self.elapsed, 0)

    def test_retry_wait_cannot_extend_existing_horizon(self):
        with patch.object(wrapper.os, "replace", side_effect=denied()) as replace:
            with self.assertRaises(PermissionError):
                wrapper.atomic_state_write(self.directory, self.status, deadline_epoch=100.07,
                                           **self.options())
        self.assertLessEqual(self.elapsed, 0.07000001)
        self.assertLessEqual(replace.call_count, 4)

    def test_frozen_clock_is_still_bounded_by_attempt_count(self):
        with patch.object(wrapper.os, "replace", side_effect=denied()) as replace:
            with self.assertRaises(PermissionError):
                wrapper.atomic_state_write(self.directory, self.status, sleep=lambda _: None,
                                           monotonic=lambda: 0, wall_clock=lambda: 100)
        self.assertEqual(replace.call_count, wrapper.STATE_REPLACE_ATTEMPTS)

    def test_temp_creation_failure_is_not_retried(self):
        with patch.object(Path, "open", side_effect=denied()) as open_file, \
             patch.object(wrapper.os, "replace") as replace:
            with self.assertRaises(PermissionError):
                wrapper.atomic_state_write(self.directory, self.status, **self.options())
        self.assertEqual(open_file.call_count, 1)
        replace.assert_not_called()

    def test_active_state_failure_propagates_original_for_fencing(self):
        error = denied()
        with patch.object(wrapper, "atomic_state_write", side_effect=error):
            with self.assertRaises(PermissionError) as caught:
                wrapper.persist_state(self.directory, self.status, deadline_epoch=100,
                                      diagnostic=lambda _: {"safe": True})
        self.assertIs(caught.exception, error)

    def test_cleanup_state_failure_cannot_skip_join_and_logs_only_once(self):
        output = io.StringIO()
        joined = []
        with patch.object(wrapper, "atomic_state_write", side_effect=denied()), \
             patch.object(wrapper.sys, "stderr", output):
            for _ in range(2):
                result = wrapper.persist_state(self.directory, self.status, deadline_epoch=100,
                                               diagnostic=lambda _: {"safe": True}, cleanup=True)
                joined.append("join_step_reached")
                self.assertIs(result, False)
        self.assertEqual(joined, ["join_step_reached", "join_step_reached"])
        self.assertEqual(self.status["status"], "failed")
        self.assertEqual(self.status["cleanup_state_write_failures"], 2)
        self.assertEqual(len(output.getvalue().splitlines()), 1)

    @unittest.skipUnless(os.name == "nt", "Windows sharing semantics only")
    def test_real_windows_open_destination_allows_retry_after_handle_closes(self):
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32,
                                      ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32,
                                      ctypes.c_void_p]
        kernel.CreateFileW.restype = ctypes.c_void_p
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        kernel.CloseHandle.restype = ctypes.c_int
        # Allow read but deliberately deny delete while this handle is open.
        handle = kernel.CreateFileW(str(self.destination), 0x80000000, 1, None, 3, 0x80, None)
        self.assertNotEqual(handle, ctypes.c_void_p(-1).value, ctypes.get_last_error())
        self.assertIsNotNone(handle)
        closed = False
        def unlock(_):
            nonlocal closed
            self.assertFalse(closed)
            self.assertNotEqual(kernel.CloseHandle(handle), 0)
            closed = True
        try:
            count = wrapper.atomic_state_write(self.directory, self.status, sleep=unlock)
            self.assertTrue(closed, "Test must encounter a real locked-destination retry")
            self.assertEqual(count, 2)
            self.assertEqual(json.loads(self.destination.read_bytes()), self.status)
        finally:
            if not closed:
                kernel.CloseHandle(handle)


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.settings = [SimpleNamespace(
            openai_endpoint="https" + "://" + name + ".invalid",
            project_endpoint="https" + "://" + name + ".invalid/project",
            subscription_id="", tenant_id="", resource_group="", account_name="",
            project_name="", api_key=name + "-synthetic-private-value", client_secret="",
            password="", access_token="") for name in ("first", "second")]

    def test_permission_errno_both_paths_and_original_traceback_survive(self):
        try:
            raise denied(self.root / "state.tmp", self.root / "state.json", 32)
        except PermissionError as error:
            value = wrapper.failure_diagnostic(error, self.settings, root=self.root, vr=vr)
        self.assertEqual(value["qualified_error_type"], "builtins.PermissionError")
        self.assertEqual((value["errno"], value["winerror"]), (13, 32))
        self.assertEqual(value["touched_paths"], {"filename": "[WORKSPACE]/state.tmp",
                                                "filename2": "[WORKSPACE]/state.json"})
        self.assertIn("test_permission_errno_both_paths", value["traceback"])
        self.assertIn("PermissionError", value["traceback"])
        self.assertNotIn(str(self.root), json.dumps(value))
        self.assertFalse(value["traceback_locals_captured"])

    def test_both_account_secrets_and_request_url_components_are_removed(self):
        try:
            try:
                raise ValueError(self.settings[0].api_key)
            except ValueError as cause:
                error = RuntimeError(self.settings[1].api_key)
                error.request = SimpleNamespace(url=self.settings[1].project_endpoint.replace(
                    "://", "://user:" + self.settings[1].api_key + "@")
                    + "/route?sig=private-query#private-fragment",
                    headers={"Authorization": "private-header"})
                raise error from cause
        except RuntimeError as error:
            value = wrapper.failure_diagnostic(error, self.settings, root=self.root, vr=vr)
        payload = json.dumps(value)
        for private in [s.api_key for s in self.settings] + ["user:", "private-query",
                "private-fragment", "private-header", "first.invalid", "second.invalid"]:
            self.assertNotIn(private, payload)
        self.assertEqual(value["touched_url"]["endpoint"], "project_endpoint")
        self.assertEqual(value["touched_url"]["settings_index"], 1)
        self.assertEqual(value["touched_url"]["path"], "/project/route")
        self.assertIn("ValueError", value["traceback"])
        self.assertIn("RuntimeError", value["traceback"])

    def test_failed_sanitization_returns_only_safe_failure_types(self):
        with patch.object(wrapper, "failure_diagnostic", side_effect=ValueError("unsafe detail")):
            value = wrapper.safe_diagnostic(PermissionError("private detail"), self.settings,
                                            root=self.root, vr=vr)
        self.assertEqual(value, {"error_type": "PermissionError", "sanitization_failed": True,
                                 "diagnostic_error_type": "ValueError", "raw_diagnostic_written": False})


class GuardJoinTests(unittest.TestCase):
    def test_unreadable_missing_or_malformed_launched_guard_does_not_skip_join(self):
        for error in (denied(), FileNotFoundError(2, "missing"),
                      json.JSONDecodeError("bad JSON", "x", 0)):
            status, first, second, progress = {"status": "running"}, {}, {}, []
            def read(path):
                progress.append(str(path))
                if str(path) == "first":
                    raise error
                return {"final_until_epoch": 1400}
            until = 900
            for path, view in [(Path("first"), first), (Path("second"), second)]:
                until = wrapper.cleanup_guard_deadline(path, until, 2000,
                    guard_started=True, read=read, status=status, view=view,
                    diagnostic=lambda value: {"error_type": type(value).__name__})
            progress.append("join_step_reached")
            self.assertEqual(until, 2000)
            self.assertEqual(status["status"], "failed")
            self.assertEqual(first["cleanup_guard_intent_error"]["error_type"], type(error).__name__)
            self.assertEqual(second, {})
            self.assertEqual(progress, ["first", "second", "join_step_reached"])

    def test_no_launched_guard_needs_no_file_read(self):
        with patch.object(wrapper, "failure_diagnostic", side_effect=AssertionError("No diagnostic")), \
             patch.object(Path, "read_text", side_effect=AssertionError("No read")) as read:
            until = wrapper.cleanup_guard_deadline(Path("unused"), 900, 2000,
                guard_started=False, read=read, status={}, view={}, diagnostic=lambda _: {})
        self.assertEqual(until, 900)
        read.assert_not_called()

    def test_readable_guard_keeps_existing_horizon_clamped_to_outer_bound(self):
        for guard_until, expected in [(500, 900), (1400, 1520), (1950, 2000)]:
            status, view = {"status": "running"}, {}
            until = wrapper.cleanup_guard_deadline(Path("guard"), 900, 2000,
                guard_started=True, read=lambda _: {"final_until_epoch": guard_until},
                status=status, view=view, diagnostic=lambda _: {})
            self.assertEqual(until, expected)
            self.assertEqual(status, {"status": "running"})
            self.assertEqual(view, {})

    def test_malformed_numeric_horizon_uses_existing_outer_bound(self):
        for value in (float("nan"), float("inf"), True, False, 0, -100, "1500"):
            status, view = {"status": "running"}, {}
            until = wrapper.cleanup_guard_deadline(Path("guard"), 900, 2000,
                guard_started=True, read=lambda _: {"final_until_epoch": value},
                status=status, view=view,
                diagnostic=lambda error: {"error_type": type(error).__name__})
            self.assertEqual(until, 2000)
            self.assertEqual(status["status"], "failed")
            self.assertEqual(view["cleanup_guard_intent_error"]["error_type"], "ValueError")


if __name__ == "__main__":
    unittest.main(verbosity=2)
