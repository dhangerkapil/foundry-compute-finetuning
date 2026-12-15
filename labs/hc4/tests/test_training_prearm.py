"""Small offline preflight fixtures; never authenticate or dispatch a service call."""
from datetime import UTC, datetime, timedelta
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
import threading
import json
import os
import subprocess
import sys
import time

import pytest

from labs.hc4 import training_prearm as prearm
from labs.hc4 import training_journal as journal


class Clock:
    def __init__(self):
        self.value = datetime(2026, 12, 15, tzinfo=UTC)
        self.tick = 0.0

    def now(self):
        return self.value

    def monotonic(self):
        return self.tick

    def advance(self, seconds):
        self.value += timedelta(seconds=seconds)
        self.tick += seconds


class Runtime:
    def __init__(self, root, clock, slot=1):
        self.root, self.clock = root, clock
        self.directory = root / "outputs" / "runtime"
        self.directory.mkdir(parents=True)
        self.registration_path = self.directory / "registration.json"
        self.registration_path.write_text("{}", encoding="utf-8")
        self.reg_file_sha256 = prearm.r0.sha(self.registration_path)
        self.reg = {"adapter_slot": slot, "registration_sha256": "a" * 64,
                    "source_sha256": {prearm.SOURCE: prearm.r0.sha(prearm.__file__)}, "resource_alias": "secondary" if slot == 1 else "primary"}
        self.identity = {"registration_sha256": "a" * 64, "attempt_id": "fixture"}
        self.journal = self.directory / "journal"
        self.verify_registration = object()
        self.verify_calls = 0
        self.enabled = lambda: True

    def _write(self, name, value):
        return journal._write(self.directory / name, {**self.identity, **value})

    def _read(self, name):
        value = journal._read(self.directory / name)
        assert all(value[key] == item for key, item in self.identity.items())
        return value

    def _verify(self):
        self.verify_calls += 1

    def _arm(self):
        return self._read("armed.json")

    def _time(self, arm):
        return self.clock.now()

    def actual_transport(self):
        return {"resource_sha256": "c" * 64, "actual_base_url_sha256": "d" * 64,
                "route": "project", "scope": "https://ai.azure.com/.default", "api_version": "v1"}

    def arm(self, *, before_arm=None):
        self._verify()
        with journal._lock(self.directory / "control"):
            if before_arm:
                before_arm()
            assert not (self.directory / "armed.json").exists()
            stamp = self.clock.now()
            return self._write("armed.json", {"armed_at": stamp.isoformat(),
                "admit_until": (stamp + timedelta(seconds=1200)).isoformat(),
                "ends_at": (stamp + timedelta(minutes=1375)).isoformat()})


@pytest.fixture
def runtime(tmp_path, monkeypatch):
    # Pure protocol fixtures inject containment. Separate Windows process
    # tests below exercise the real kernel job and parent-death behavior.
    monkeypatch.setattr(prearm, "SubmitContainment", lambda child: nullcontext(
        {"kind": prearm.SUBMIT_CONTAINMENT, "root_pid": child.pid}))
    value = Runtime(tmp_path, Clock())
    prearm.prepare(value, preflight_seconds=10)
    prearm.open_window(value, clock=value.clock.now)
    return value


def identities(runtime, own=100):
    def identity(pid=None):
        return {"pid": own if pid is None else pid, "started_at": runtime.clock.now().isoformat()}
    # OS creation timestamps must remain fixed even while the clock advances.
    started = runtime.clock.now().isoformat()
    return lambda pid=None: {"pid": own if pid is None else pid, "started_at": started}


def launch_ready(runtime, role, pid, *, ready=True):
    identity = identities(runtime, pid)
    runtime._write("prearm-" + role + "-launch.json", {
        "child_process": identity(pid), "supervisor_process": identity(pid + 1000),
        "window_sha256": prearm.window(runtime)["receipt_sha256"],
        "submit_containment": {"kind": prearm.SUBMIT_CONTAINMENT, "root_pid": pid} if role == "submit" else None})
    timings = [{"registration_sha256": runtime.reg["registration_sha256"], "seconds": 0.01}]
    if ready:
        return prearm.ready(runtime, role, timings, identity=identity, clock=runtime.clock.now)
    return timings


def test_plan_and_window_are_fresh_once(runtime):
    with pytest.raises(FileExistsError):
        prearm.prepare(runtime)
    with pytest.raises(FileExistsError):
        prearm.open_window(runtime, clock=runtime.clock.now)
    assert not (runtime.directory / "armed.json").exists()
    assert prearm.window(runtime)["deadline"] == (runtime.clock.now() + timedelta(seconds=10)).isoformat()


def test_direct_cli_arm_refuses_before_runtime_or_arming_gate(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "argv", ["training_prearm", "arm", "--registration",
        str(tmp_path / "registration.json"), "--execute", "--approve-billable"])
    monkeypatch.setattr(prearm.driver, "load_runtime", lambda *a, **k: pytest.fail("Direct CLI must refuse before loading"))
    monkeypatch.setattr(prearm, "arm_ready", lambda *a, **k: pytest.fail("Direct CLI bypassed the budget gate"))
    with pytest.raises(ValueError, match="Direct prearm CLI arming is disabled"):
        prearm.main()


@pytest.mark.parametrize("seconds", [0, -1, True, 3601, 1.5])
def test_preflight_timeout_must_be_finite_integer(tmp_path, seconds):
    with pytest.raises(ValueError):
        prearm.prepare(Runtime(tmp_path, Clock()), preflight_seconds=seconds)


def test_expired_window_cannot_be_rebased(runtime):
    runtime.clock.advance(11)
    with pytest.raises(ValueError, match="expired"):
        prearm.prearm_open(runtime, clock=runtime.clock.now)
    with pytest.raises(FileExistsError):
        prearm.open_window(runtime, clock=runtime.clock.now)


def test_sealed_or_outside_peer_refused(runtime):
    for path in ("../outside/registration.json", "outputs/sealed-v3/registration.json"):
        with pytest.raises(ValueError):
            prearm.relative(runtime.root, path)


def test_arm_requires_two_distinct_live_workers(runtime):
    launch_ready(runtime, "guard", 100)
    launch_ready(runtime, "submit", 101)
    arm = prearm.arm_ready(runtime, identity=identities(runtime), clock=runtime.clock.now)
    assert runtime.verify_calls == 1
    assert prearm.transport.timestamp(arm["admit_until"]) - prearm.transport.timestamp(arm["armed_at"]) == timedelta(seconds=1200)
    assert prearm.transport.timestamp(arm["ends_at"]) - prearm.transport.timestamp(arm["armed_at"]) == timedelta(minutes=1375)


def test_one_worker_cannot_impersonate_both_roles(runtime):
    launch_ready(runtime, "guard", 100)
    launch_ready(runtime, "submit", 100)
    with pytest.raises(ValueError, match="independent"):
        prearm.arm_ready(runtime, identity=identities(runtime), clock=runtime.clock.now)
    assert not (runtime.directory / "armed.json").exists()


@pytest.mark.parametrize("bad_pid", [100, 101, 1100, 1101])
def test_dead_or_reused_worker_or_watchdog_refuses_arm(runtime, bad_pid):
    launch_ready(runtime, "guard", 100)
    launch_ready(runtime, "submit", 101)
    normal = identities(runtime)
    def replaced(pid=None):
        value = normal(pid)
        if pid == bad_pid:
            value["started_at"] = (runtime.clock.now() + timedelta(seconds=1)).isoformat()
        return value
    with pytest.raises(ValueError, match="died or was replaced"):
        prearm.arm_ready(runtime, identity=replaced, clock=runtime.clock.now)


def test_partial_ready_file_cannot_authorize(runtime):
    launch_ready(runtime, "guard", 100)
    (runtime.directory / "prearm-submit-ready.json").write_text('{"role":', encoding="utf-8")
    with pytest.raises(ValueError):
        prearm.arm_ready(runtime, identity=identities(runtime), clock=runtime.clock.now)
    assert not (runtime.directory / "armed.json").exists()


def test_retirement_and_arm_share_atomic_control(runtime):
    launch_ready(runtime, "guard", 100)
    launch_ready(runtime, "submit", 101)
    entered, release = threading.Event(), threading.Event()
    def slow_verify():
        entered.set()
        assert release.wait(2)
    runtime._verify = slow_verify
    outcomes = []
    def arm():
        try:
            prearm.arm_ready(runtime, identity=identities(runtime), clock=runtime.clock.now)
        except ValueError as error:
            outcomes.append(str(error))
    thread = threading.Thread(target=arm)
    thread.start()
    assert entered.wait(2)
    assert prearm.retire_unarmed(runtime, clock=runtime.clock.now)
    release.set()
    thread.join(2)
    assert not thread.is_alive()
    assert outcomes and "retired" in outcomes[0]
    assert not (runtime.directory / "armed.json").exists()


@pytest.mark.parametrize("marker", ["armed.json", "journal", "driver-submit-claim.json", "guard-ready.json"])
def test_possible_arm_or_admission_preserves_guard(runtime, marker):
    (runtime.directory / marker).touch()
    assert not prearm.retire_unarmed(runtime, clock=runtime.clock.now)
    assert not (runtime.directory / "prearm-retired.json").exists()


def test_retirement_once_retains_original_reason(runtime):
    assert prearm.retire_unarmed(runtime, clock=runtime.clock.now, reason="first")
    assert prearm.retire_unarmed(runtime, clock=runtime.clock.now, reason="second")
    assert runtime._read("prearm-retired.json")["reason"] == "first"


@pytest.mark.parametrize("role", ["guard", "submit"])
def test_worker_keeps_same_runtime_and_reconstructs_peers_after_arm(runtime, monkeypatch, role):
    timings = launch_ready(runtime, role, 100, ready=False)
    calls = []
    def proofs(value):
        assert value is runtime
        calls.append("proof")
        return {"secondary": {"generation": len(calls)}}, {"generation": len(calls)}, timings
    def release(_):
        if not (runtime.directory / "armed.json").exists():
            armed = runtime.arm()
            runtime._write("driver-guard-launch.json", {"placeholder": "fixture-only"})
            if role == "submit":
                identity = identities(runtime)
                runtime._write("prearm-submit-budget-ready.json", {"armed_sha256": armed["receipt_sha256"],
                    "child_process": identity(100), "supervisor_process": identity(1100),
                    "submit_containment": {"kind": prearm.SUBMIT_CONTAINMENT, "root_pid": 100},
                    "operation_budgets": prearm.TOTAL_OPERATION_BUDGETS})
    def guard(value):
        assert value is runtime
        calls.append("guard")
        return {"state": "guard_fixture"}
    def submit(value, **kwargs):
        assert value is runtime
        assert kwargs["owned_jobs"]["secondary"]["generation"] == 2
        assert kwargs["slot5_terminal"]["generation"] == 2
        calls.append("submit")
        return {"state": "submit_fixture"}
    monkeypatch.setattr(prearm.driver, "guard", guard)
    monkeypatch.setattr(prearm.driver, "submit", submit)
    monkeypatch.setattr(prearm.driver, "submit_worker", lambda *a, **k: pytest.fail("fresh interpreter discarded the proof"))
    prearm.worker(runtime, role, execute=True, approve_billable=True, clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, sleep=release, warm_proofs=proofs, identity=identities(runtime))
    assert calls == ["proof", "proof", role]


def test_proof_failure_produces_no_ready_or_arm(runtime):
    launch_ready(runtime, "submit", 100, ready=False)
    def poisoned(_):
        raise ValueError("immutable dependency changed")
    with pytest.raises(ValueError, match="dependency"):
        prearm.worker(runtime, "submit", execute=True, approve_billable=True,
            warm_proofs=poisoned, identity=identities(runtime), clock=runtime.clock.now)
    assert not (runtime.directory / "prearm-submit-ready.json").exists()
    assert not (runtime.directory / "armed.json").exists()


def test_cold_proof_cannot_overrun_fixed_preflight(runtime):
    launch_ready(runtime, "submit", 100, ready=False)
    def too_slow(_):
        runtime.clock.advance(11)
        return {}, None, []
    with pytest.raises(ValueError, match="Cold proofs"):
        prearm.worker(runtime, "submit", execute=True, approve_billable=True, warm_proofs=too_slow,
            identity=identities(runtime), clock=runtime.clock.now, monotonic=runtime.clock.monotonic)


class Child:
    pid = 200
    returncode = None
    def poll(self):
        return self.returncode


def test_watchdog_retires_and_stops_only_owned_unarmed_child(runtime, monkeypatch):
    child, stopped = Child(), []
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    def terminate(value):
        assert value is child
        stopped.append(value.pid)
        value.returncode = 124
    result = prearm.supervise(runtime, "submit", execute=True, approve_billable=True,
        popen=lambda *a, **k: child, sleep=runtime.clock.advance, clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, identity=identities(runtime), terminate=terminate)
    assert stopped == [200]
    assert result["reason"] == "preflight_retired"
    assert not (runtime.directory / "armed.json").exists()


@pytest.mark.parametrize("role", ["guard", "submit"])
@pytest.mark.parametrize("recover", [True, False])
def test_unarmed_enabled_timeout_recovers_or_retires(tmp_path, monkeypatch, role, recover):
    runtime = Runtime(tmp_path, Clock())
    prearm.prepare(runtime, preflight_seconds=120)
    opened = prearm.open_window(runtime, clock=runtime.clock.now)
    child, stopped, calls = Child(), [], []
    monkeypatch.setattr(prearm, "SubmitContainment", lambda value: nullcontext(
        {"kind": prearm.SUBMIT_CONTAINMENT, "root_pid": value.pid}))
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))

    def enabled():
        calls.append(runtime.clock.monotonic())
        if len(calls) == 1:  # The initial prearm_open check remains strict.
            return True
        if recover and len(calls) == 3:
            child.returncode = 0
            return True
        raise subprocess.TimeoutExpired(["agentbus", "is-enabled"], 60)

    def terminate(value):
        assert value is child
        stopped.append(value.pid)
        value.returncode = 124

    runtime.enabled = enabled
    result = prearm.supervise(runtime, role, execute=True, approve_billable=True,
        popen=lambda *a, **k: child, sleep=runtime.clock.advance, clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, identity=identities(runtime), terminate=terminate)
    expected_timeouts = 1 if recover else 3
    assert calls == ([0, 15, 30] if recover else [0, 15, 30, 45])
    records = sorted(runtime.directory.glob("prearm-" + role + "-enabled-timeout-*.json"))
    assert len(records) == expected_timeouts
    for number, path in enumerate(records, 1):
        record = runtime._read(path.name)
        assert record["enabled_state"] == "unknown"
        assert record["consecutive_timeouts"] == number
        assert record["timeout_seconds"] == 60
        assert record["retry_after_seconds"] == 15
    assert stopped == ([] if recover else [child.pid])
    assert result["exit_code"] == (0 if recover else 124)
    assert result["reason"] == ("child_exited" if recover else "preflight_retired")
    assert runtime._read("prearm-retired.json")["reason"] == (
        "prearm_child_exited" if recover else "preflight_expired")
    assert prearm.window(runtime) == opened
    assert not (runtime.directory / "armed.json").exists()
    assert not runtime.journal.exists()


def test_watchdog_retries_busy_lock_and_preserves_armed_guard(runtime, monkeypatch):
    child, attempts = Child(), []
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    def retire(value, **kwargs):
        attempts.append(1)
        if len(attempts) == 1:
            raise journal.JournalBusy("fixture")
        value.arm()
        child.returncode = 0
        return False
    monkeypatch.setattr(prearm, "retire_unarmed", retire)
    result = prearm.supervise(runtime, "guard", execute=True, approve_billable=True,
        popen=lambda *a, **k: child, sleep=runtime.clock.advance, clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, identity=identities(runtime),
        terminate=lambda _: pytest.fail("armed guard was stopped"))
    assert len(attempts) == 2
    assert result["exit_code"] == 0
    assert runtime._read("prearm-guard-busy-control.json")["unconditional_process_exit_bound_established"] is False


def test_submit_timeout_does_not_terminate_independent_guard(runtime, monkeypatch):
    child, terminated = Child(), []
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    def sleep(_):
        if not (runtime.directory / "armed.json").exists():
            runtime.arm()
        runtime.clock.advance(300)
    def terminate(value):
        terminated.append(value.pid)
        child.returncode = 124
    result = prearm.supervise(runtime, "submit", execute=True, approve_billable=True,
        popen=lambda *a, **k: child, sleep=sleep, clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, identity=identities(runtime), terminate=terminate)
    assert terminated == [200]
    assert result["reason"] == "fixed_postarm_bound"
    assert result["separate_guard_preserved"] is True


def test_fast_child_waits_for_closed_launch_receipt(runtime):
    slept = []
    def publish(seconds):
        slept.append(seconds)
        launch_ready(runtime, "guard", 100, ready=False)
        runtime.clock.advance(seconds)
    value = prearm.wait_launch(runtime, "guard", clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, sleep=publish)
    assert slept == [0.25]
    assert value["child_process"]["pid"] == 100


def test_arm_reader_does_not_observe_incomplete_json(runtime):
    opened, release = threading.Event(), threading.Event()
    at = runtime.clock.now()
    value = {**runtime.identity, "armed_at": at.isoformat(),
        "admit_until": (at + timedelta(seconds=1200)).isoformat(),
        "ends_at": (at + timedelta(minutes=1375)).isoformat()}
    value["receipt_sha256"] = journal.digest(value)
    raw = json.dumps(value)
    def writer():
        with journal._lock(runtime.directory / "control"):
            with (runtime.directory / "armed.json").open("x", encoding="utf-8") as stream:
                stream.write(raw[:10])
                stream.flush()
                opened.set()
                assert release.wait(2)
                stream.write(raw[10:])
    thread = threading.Thread(target=writer)
    thread.start()
    assert opened.wait(2)
    try:
        with pytest.raises(journal.JournalBusy):
            prearm.read_arm(runtime)
    finally:
        release.set()
        thread.join(2)
    assert not thread.is_alive()
    assert prearm.read_arm(runtime) == value


def test_failed_publication_keeps_watchdog_ownership(runtime, monkeypatch):
    child, stopped = Child(), []
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    original = runtime._write
    def fail_launch(name, value):
        if name == "prearm-submit-launch.json":
            raise OSError("fixture publication failure")
        return original(name, value)
    runtime._write = fail_launch
    def terminate(value):
        stopped.append(value.pid)
        value.returncode = 124
    result = prearm.supervise(runtime, "submit", execute=True, approve_billable=True,
        popen=lambda *a, **k: child, sleep=runtime.clock.advance, clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, identity=identities(runtime), terminate=terminate)
    assert stopped == [200]
    assert result["reason"] == "preflight_retired"


def test_actual_owned_interpreter_pid_matches_child_handle(tmp_path):
    command = [sys.executable, "-u", "-B", "-c", "import os; print(os.getpid(), flush=True)"]
    command, environment, mode = prearm.r1_worker.owned_python_command(command)
    child = subprocess.Popen(command, cwd=tmp_path, env=environment, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        stdout, stderr = child.communicate(timeout=10)
    except BaseException:
        prearm.r1_worker.terminate_owned(child)
        raise
    assert child.returncode == 0 and not stderr
    assert int(stdout) == child.pid
    assert mode in {"direct", "cpython_base_with_venv_launcher_environment"}


@pytest.mark.skipif(os.name != "nt", reason="Windows kernel containment integration")
def test_windows_containment_close_stops_only_owned_submit_child(tmp_path):
    child_ready, guard_ready = tmp_path / "submit-started", tmp_path / "guard-started"
    command, environment, _ = prearm.r1_worker.owned_python_command(
        [sys.executable, "-u", "-B", "-c",
         "import pathlib, sys, time; pathlib.Path(sys.argv[1]).write_text('started'); time.sleep(30)"])
    started = time.monotonic()
    child = subprocess.Popen([*command, str(child_ready)], cwd=tmp_path, env=environment, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    guard = subprocess.Popen([*command, str(guard_ready)], cwd=tmp_path, env=environment, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        with prearm.SubmitContainment(child) as receipt:
            assert receipt == {"kind": prearm.SUBMIT_CONTAINMENT, "root_pid": child.pid}
            until = time.monotonic() + 10
            while not (child_ready.exists() and guard_ready.exists()):
                assert time.monotonic() < until, "Owned fixture processes did not start"
                time.sleep(0.01)
            assert child.poll() is None and guard.poll() is None
            assert time.monotonic() - started < 20
        # Windows job termination can use exit code zero. Prove OS process
        # completion promptly, before the synthetic 30-second sleep can end.
        child.wait(timeout=5)
        assert child.poll() is not None and time.monotonic() - started < 30
        assert guard.poll() is None
    finally:
        prearm.r1_worker.terminate_owned(child)
        prearm.r1_worker.terminate_owned(guard)


@pytest.mark.skipif(os.name != "nt", reason="Windows kernel parent-death integration")
def test_supervisor_death_kills_owned_child_stalled_in_local_post_and_preserves_guard(tmp_path):
    """Real owned processes and a loopback-only stalled POST; no service/auth."""
    import ctypes
    from ctypes import wintypes
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    received, release = threading.Event(), threading.Event()
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", "0")))
            received.set()
            release.wait(20)
        def log_message(self, *args):
            pass
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    began, go = tmp_path / "owned-child.json", tmp_path / "contained-go"
    child_code = """import http.client, pathlib, sys, time
gate = pathlib.Path(sys.argv[1])
while not gate.exists(): time.sleep(0.01)
connection = http.client.HTTPConnection('127.0.0.1', int(sys.argv[2]), timeout=30)
connection.request('POST', '/synthetic-stall', body=b'fixture-only')
connection.getresponse()
"""
    parent_code = """import json, pathlib, subprocess, sys, time
from labs.hc4 import training_prearm as p
command, env, _ = p.r1_worker.owned_python_command([sys.executable, '-u', '-B', '-c', sys.argv[1], sys.argv[2], sys.argv[3]])
child = subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
with p.SubmitContainment(child):
    pathlib.Path(sys.argv[4]).write_text(json.dumps(p.driver.process_identity(child.pid)), encoding='utf-8')
    pathlib.Path(sys.argv[2]).write_text('contained', encoding='utf-8')
    time.sleep(90)
"""
    command, environment, _ = prearm.r1_worker.owned_python_command([sys.executable, "-u", "-B", "-c",
        parent_code, child_code, str(go), str(server.server_port), str(began)])
    environment = dict(os.environ) if environment is None else dict(environment)
    root = Path(prearm.__file__).resolve().parents[2]
    environment["PYTHONPATH"] = os.pathsep.join([str(root), str(root / "harness")])
    supervisor = subprocess.Popen(command, cwd=root, env=environment, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    guard_command, guard_environment, _ = prearm.r1_worker.owned_python_command(
        [sys.executable, "-u", "-B", "-c", "import time; time.sleep(90)"])
    guard = subprocess.Popen(guard_command, cwd=tmp_path, env=guard_environment,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = None
    try:
        if not received.wait(30):
            startup = {"supervisor_exit": supervisor.poll(), "receipt_exists": began.exists(),
                       "gate_exists": go.exists()}
            if startup["supervisor_exit"] is not None:
                _, stderr = supervisor.communicate(timeout=5)
                startup["supervisor_stderr"] = stderr.decode("utf-8", errors="replace")[-2000:]
            pytest.fail("Owned child did not reach loopback POST within startup allowance: " + json.dumps(startup))
        owned = json.loads(began.read_text(encoding="utf-8"))
        assert prearm.driver.process_identity(owned["pid"]) == owned
        handle = kernel.OpenProcess(0x100000 | 0x1000 | 0x0001, False, owned["pid"])
        assert handle
        assert kernel.WaitForSingleObject(handle, 0) == 258
        assert supervisor.poll() is None and guard.poll() is None
        supervisor.terminate()
        supervisor.wait(timeout=5)
        assert kernel.WaitForSingleObject(handle, 5000) == 0, "Job did not stop its child after supervisor death"
        assert guard.poll() is None
    finally:
        release.set()
        prearm.r1_worker.terminate_owned(supervisor)
        prearm.r1_worker.terminate_owned(guard)
        if handle:
            if kernel.WaitForSingleObject(handle, 0) == 258:
                kernel.TerminateProcess(handle, 124)
                kernel.WaitForSingleObject(handle, 5000)
            kernel.CloseHandle(handle)
        server.shutdown()
        server.server_close()
        server_thread.join(2)


def test_containment_failure_stops_only_owned_submitter_before_launch_publication(runtime, monkeypatch):
    child, stopped = Child(), []
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    def failed(_):
        raise OSError("fixture containment assignment refused")
    monkeypatch.setattr(prearm, "SubmitContainment", failed)
    def terminate(owned):
        assert owned is child
        stopped.append(owned.pid)
        owned.returncode = 124
    with pytest.raises(OSError, match="assignment refused"):
        prearm.supervise(runtime, "submit", execute=True, approve_billable=True,
            popen=lambda *a, **k: child, clock=runtime.clock.now,
            monotonic=runtime.clock.monotonic, identity=identities(runtime), terminate=terminate)
    assert stopped == [200]
    assert not (runtime.directory / "prearm-submit-launch.json").exists()
    assert not (runtime.directory / "prearm-submit-budget-ready.json").exists()


def peer_registration(runtime, slot, name):
    path = runtime.root / "outputs" / name / "registration.json"
    path.parent.mkdir(parents=True)
    value = {"adapter_slot": slot, "source_sha256": runtime.reg["source_sha256"],
             "resource_alias": "secondary" if slot == 1 else "primary"}
    value["registration_sha256"] = prearm.r0.canonical_hash(value)
    path.write_text(json.dumps(value), encoding="utf-8")
    return path, value


def test_each_worker_proves_all_peers_through_its_own_verifier(tmp_path):
    runtime = Runtime(tmp_path, Clock(), slot=7)
    first, first_reg = peer_registration(runtime, 1, "peer1")
    fifth, fifth_reg = peer_registration(runtime, 5, "peer5")
    prearm.prepare(runtime, owned_paths=[first], slot5_path=fifth)
    calls = []
    def load(path, *, root, verify_registration):
        assert root is runtime.root and verify_registration is runtime.verify_registration
        calls.append(path)
        registration = first_reg if path == first.relative_to(root).as_posix() else fifth_reg
        contract = {"runtime_evidence": {"terminal_file_sha256": "c" * 64}}
        return SimpleNamespace(reg=registration, owned_job_contract=lambda: contract)
    owned, terminal, timings = prearm.warm(runtime, loader=load)
    assert runtime.verify_calls == 1 and len(calls) == 2
    assert set(owned) == {"secondary"}
    assert terminal["runtime_evidence"]["terminal_file_sha256"] == "c" * 64
    assert len(timings) == 3


def test_slot7_terminal_proof_is_required_not_assumed(tmp_path):
    runtime = Runtime(tmp_path, Clock(), slot=7)
    path, registration = peer_registration(runtime, 5, "peer5")
    prearm.prepare(runtime, slot5_path=path)
    def load(path, **kwargs):
        return SimpleNamespace(reg=registration, owned_job_contract=lambda: {"runtime_evidence": {}})
    with pytest.raises(ValueError, match="terminal slot-5"):
        prearm.warm(runtime, loader=load)


def test_peer_registration_mutation_after_plan_refuses(tmp_path):
    runtime = Runtime(tmp_path, Clock(), slot=7)
    path, registration = peer_registration(runtime, 5, "peer5")
    prearm.prepare(runtime, slot5_path=path)
    path.write_text('{}', encoding="utf-8")
    with pytest.raises(ValueError, match="bytes changed"):
        prearm.plan(runtime)


def test_different_peer_source_bundle_needs_new_design(tmp_path):
    runtime = Runtime(tmp_path, Clock(), slot=7)
    path, registration = peer_registration(runtime, 5, "peer5")
    registration["source_sha256"] = {prearm.SOURCE: "f" * 64}
    registration["registration_sha256"] = prearm.r0.canonical_hash(
        {k: v for k, v in registration.items() if k != "registration_sha256"})
    path.write_text(json.dumps(registration), encoding="utf-8")
    with pytest.raises(ValueError, match="same frozen source"):
        prearm.prepare(runtime, slot5_path=path)


@pytest.mark.parametrize("returned_environment", [None, {"FIXTURE_SENTINEL": "preserved"}])
def test_child_receives_frozen_import_paths_without_changing_parent(runtime, monkeypatch, returned_environment):
    child = Child()
    child.returncode = 0
    supplied = None if returned_environment is None else dict(returned_environment)
    monkeypatch.setenv("PYTHONPATH", "unrelated-parent-value")
    monkeypatch.setenv("FIXTURE_SENTINEL", "preserved")
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, supplied, "fixture"))
    observed = []
    def popen(*args, **kwargs):
        observed.append(kwargs["env"])
        return child
    prearm.supervise(runtime, "submit", execute=True, approve_billable=True,
        popen=popen, clock=runtime.clock.now, monotonic=runtime.clock.monotonic,
        identity=identities(runtime), terminate=lambda _: pytest.fail("completed child was stopped"))
    assert observed[0]["PYTHONPATH"] == os.pathsep.join([str(runtime.root), str(runtime.root / "harness")])
    assert observed[0]["PYTHONDONTWRITEBYTECODE"] == "1"
    assert observed[0]["FIXTURE_SENTINEL"] == "preserved"
    assert os.environ["PYTHONPATH"] == "unrelated-parent-value"
    assert supplied == returned_environment


def mutation_intent(runtime, kind="upload_train", *, pid=200, at=None):
    if not (runtime.journal / "attempt.json").exists():
        journal._write(runtime.journal / "attempt.json", {"task": "T90", **runtime.identity})
    request = {"filename": "fixture.jsonl", "purpose": "fine-tune", "content_sha256": "e" * 64, "bytes": 1}
    binding = journal.bind(attempt_id=runtime.identity["attempt_id"], operation_id=kind, kind=kind,
        registration_sha256=runtime.reg["registration_sha256"], actual_transport=runtime.actual_transport(), request=request)
    intent = journal._write(runtime.journal / kind / "intent.json", {"binding": binding,
        "pid": pid, "at": (at or runtime.clock.now()).isoformat(), "cancelled_job_acceptance_sha256": None})
    return intent


def acknowledge(runtime, intent, name="accepted.json", *, at=None):
    base = {"at": (at or runtime.clock.now()).isoformat(), "intent_sha256": intent["receipt_sha256"],
            "binding_sha256": intent["binding"]["binding_sha256"]}
    if name == "accepted.json":
        response = {"id": "file-fixture"}
        base.update(status="accepted", object_id=response["id"], response=response, response_sha256=journal.digest(response))
    else:
        base.update(status="unknown", phase="dispatch", error_type="TimeoutError", status_code=None)
    return journal._write(runtime.journal / intent["binding"]["kind"] / name, base)


@pytest.mark.parametrize("kind", ["upload_train", "upload_validation", "create_job"])
def test_total_mutation_cap_starts_at_original_intent(runtime, kind):
    arm = runtime.arm()
    original = runtime.clock.now()
    mutation_intent(runtime, kind, at=original)
    runtime.clock.advance(80)
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    assert watch.poll() is None
    runtime.clock.advance(10)
    result = watch.poll()
    assert result["reason"] == "mutation_budget_exceeded"
    assert result["deadline"] == (original + timedelta(seconds=90)).isoformat()


def test_clock_rollback_cannot_rebase_mutation_cap(runtime):
    arm = runtime.arm()
    mutation_intent(runtime)
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    runtime.clock.tick += 91
    runtime.clock.value -= timedelta(hours=1)
    assert watch.poll()["reason"] == "mutation_budget_exceeded"


@pytest.mark.parametrize("content", ['{"binding":', '{}'])
def test_untrusted_intent_stops_only_the_owned_submitter(runtime, content):
    arm = runtime.arm()
    folder = runtime.journal / "upload_train"
    folder.mkdir(parents=True)
    (folder / "intent.json").write_text(content, encoding="utf-8")
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    assert watch.poll()["reason"] == "untrusted_mutation_intent"
    assert (folder / "intent.json").read_text(encoding="utf-8") == content


@pytest.mark.parametrize("content", ['{"status":', '{}'])
def test_untrusted_acknowledgment_does_not_stop_original_clock(runtime, content):
    arm = runtime.arm()
    mutation_intent(runtime)
    (runtime.journal / "upload_train" / "accepted.json").write_text(content, encoding="utf-8")
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    assert watch.poll() is None
    runtime.clock.advance(90)
    assert watch.poll()["reason"] == "mutation_budget_exceeded"


@pytest.mark.parametrize("name", ["accepted.json", "error.json"])
def test_original_completed_callback_within_cap_remains_preserved(runtime, name):
    arm = runtime.arm()
    intent = mutation_intent(runtime)
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    runtime.clock.advance(89)
    acknowledge(runtime, intent, name)
    assert watch.poll() is None
    runtime.clock.advance(20)
    assert watch.poll() is None


@pytest.mark.parametrize("name", ["accepted.json", "error.json"])
def test_first_observed_late_callback_cannot_claim_a_timely_wall_timestamp(runtime, name):
    arm = runtime.arm()
    intent = mutation_intent(runtime)
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    assert watch.poll() is None
    runtime.clock.advance(89)
    acknowledge(runtime, intent, name)
    runtime.clock.advance(2)
    assert watch.poll()["acknowledgment_observed_after_deadline"] is True


@pytest.mark.parametrize("name", ["accepted.json", "error.json"])
def test_clock_rollback_cannot_hide_a_late_completed_callback(runtime, name):
    arm = runtime.arm()
    intent = mutation_intent(runtime)
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    assert watch.poll() is None
    runtime.clock.advance(91)
    runtime.clock.value -= timedelta(seconds=20)
    acknowledge(runtime, intent, name)
    assert watch.poll()["acknowledgment_observed_after_deadline"] is True


def test_late_acknowledgment_cannot_hide_budget_overrun(runtime):
    arm = runtime.arm()
    intent = mutation_intent(runtime)
    runtime.clock.advance(91)
    acknowledge(runtime, intent)
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    assert watch.poll()["acknowledged_after_deadline"] is True


def test_acknowledgment_read_that_crosses_deadline_cannot_use_stale_clock(runtime, monkeypatch):
    arm = runtime.arm()
    intent = mutation_intent(runtime)
    watch = prearm.MutationBudgetWatch(runtime, identities(runtime)(200), arm,
        clock=runtime.clock.now, monotonic=runtime.clock.monotonic)
    runtime.clock.advance(89)
    acknowledge(runtime, intent)
    original = journal.accepted
    def slow_read(*args, **kwargs):
        value = original(*args, **kwargs)
        runtime.clock.tick += 2
        return value
    monkeypatch.setattr(journal, "accepted", slow_read)
    assert watch.poll()["acknowledgment_observed_after_deadline"] is True


@pytest.mark.parametrize("acknowledged", [True, False])
def test_completed_child_cannot_skip_final_mutation_budget_audit(runtime, monkeypatch, acknowledged):
    child, state = Child(), {}
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    def progress(seconds):
        if not (runtime.directory / "armed.json").exists():
            runtime.arm()
        elif (runtime.directory / "prearm-submit-budget-ready.json").exists() and not state:
            state["intent"] = mutation_intent(runtime)
        elif state:
            runtime.clock.advance(91)
            if acknowledged:
                acknowledge(runtime, state["intent"])
            child.returncode = 0
        runtime.clock.advance(seconds)
    result = prearm.supervise(runtime, "submit", execute=True, approve_billable=True,
        popen=lambda *a, **k: child, sleep=progress, clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, identity=identities(runtime),
        terminate=lambda _: pytest.fail("completed child must not be terminated"))
    assert result["reason"] == "mutation_budget_exceeded"
    assert result["exit_code"] == 124 and result["child_exit_code"] == 0
    assert result["separate_guard_preserved"] and result["retry_authorized"] is False


def test_foreign_intent_pid_is_not_a_process_to_kill(runtime, monkeypatch):
    child, killed, done = Child(), [], []
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    def progress(seconds):
        if not (runtime.directory / "armed.json").exists():
            runtime.arm()
        elif not done:
            mutation_intent(runtime, pid=99999)
            done.append(True)
        runtime.clock.advance(seconds)
    def terminate(owned):
        assert owned is child
        killed.append(owned.pid)
        owned.returncode = 124
    result = prearm.supervise(runtime, "submit", execute=True, approve_billable=True,
        popen=lambda *a, **k: child, sleep=progress, clock=runtime.clock.now,
        monotonic=runtime.clock.monotonic, identity=identities(runtime), terminate=terminate)
    assert killed == [200]
    assert result["reason"] == "untrusted_mutation_intent"
    assert result["separate_guard_preserved"] and result["original_journal_preserved"]
    assert result["retry_authorized"] is False


def test_supervisor_watches_post_without_acquiring_mutation_control_lock(runtime, monkeypatch):
    child, held, killed = Child(), [], []
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    def progress(seconds):
        if not (runtime.directory / "armed.json").exists():
            runtime.arm()
        elif (runtime.directory / "prearm-submit-budget-ready.json").exists() and not held:
            mutation_intent(runtime)
            lock = journal._lock(runtime.directory / "control")
            lock.__enter__()
            held.append(lock)
        runtime.clock.advance(10)
    def terminate(owned):
        killed.append(owned.pid)
        owned.returncode = 124
        if held:
            held.pop().__exit__(None, None, None)
    try:
        result = prearm.supervise(runtime, "submit", execute=True, approve_billable=True,
            popen=lambda *a, **k: child, sleep=progress, clock=runtime.clock.now,
            monotonic=runtime.clock.monotonic, identity=identities(runtime), terminate=terminate)
    finally:
        if held:
            held.pop().__exit__(None, None, None)
    assert killed == [200]
    assert result["reason"] == "mutation_budget_exceeded"


@pytest.mark.parametrize("operation,expected", [("queues", 180), ("file", 180), ("job", 180), ("discover", 180), ("cancel", 180)])
def test_original_service_group_caps_remain_unchanged(runtime, operation, expected):
    assert prearm.admission_service_seconds(runtime, operation) == expected


def test_legacy_service_default_and_cleanup_do_not_require_prearm_plan(tmp_path):
    runtime = Runtime(tmp_path, Clock())
    assert prearm.admission_service_seconds(runtime, "queues") == 180
    (runtime.directory / "prearm-plan.json").write_text('{}', encoding="utf-8")
    assert prearm.admission_service_seconds(runtime, "cancel") == 180
    with pytest.raises(ValueError):
        prearm.admission_service_seconds(runtime, "queues")


@pytest.mark.parametrize("operation,expected", [("queues", 180), ("file", 180), ("job", 180)])
def test_actual_serviceio_child_uses_and_records_adopted_total_bound(runtime, monkeypatch, operation, expected):
    observed = []
    monkeypatch.setattr(prearm.r1_worker, "owned_python_command", lambda command: (command, {}, "fixture"))
    def invoke(command, **kwargs):
        observed.append(kwargs["timeout"])
        return SimpleNamespace(returncode=0, stdout=b'{}', stderr=b'')
    prearm.driver.ServiceIO(runtime, invoke=invoke).call(operation)
    assert observed == [expected]
    records = list((runtime.directory / "driver-service").glob('*/request.json'))
    assert len(records) == 1
    assert journal._read(records[0])["timeout_seconds"] == expected
