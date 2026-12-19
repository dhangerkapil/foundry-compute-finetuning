"""Prospective same-process HC4 preflight; no service operation before arming.

Each independent guard/submit worker constructs its own InProcessVerifier and
keeps that interpreter alive. Ready receipts are barriers, never transferable
verification results. The original runtime owns all post-arm admission checks.
This draft requires the reviewed TrainingRuntime.arm(before_arm=...) hook.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
from datetime import UTC, datetime, timedelta
from pathlib import Path
import os
import subprocess
import sys
import time

from labs.hc4 import r0, r1_worker, training_driver as driver
from labs.hc4 import training_journal as journal, training_transport as transport
from fsi_ft.gates import require_billable

SOURCE = "labs/hc4/training_prearm.py"
ROLES = {"guard", "submit"}
MAX_PREFLIGHT_SECONDS = 3600
TOTAL_OPERATION_BUDGETS = {"upload_train": 90, "upload_validation": 90, "create_job": 90,
                           "service_queues": 180, "service_file": 180}
SUBMIT_CONTAINMENT = "windows_job_kill_on_supervisor_exit"


def require(value, message):
    if not value:
        raise ValueError(message)


def now():
    return datetime.now(UTC)


def relative(root, value):
    root = Path(root).resolve()
    target = (root / value).resolve()
    require(target.is_relative_to(root / "outputs") and target != root / "outputs",
            "Preflight input must remain under this source snapshot outputs")
    require(not any(part.lower().startswith(("sealed", ".env", ".azure"))
                    for part in target.relative_to(root).parts), "Excluded preflight input")
    return target.relative_to(root).as_posix()


def prepare(runtime, *, owned_paths=(), slot5_path=None, preflight_seconds=3600):
    """Write one immutable local plan; no window, arm, authentication or service."""
    require(type(preflight_seconds) is int and 1 <= preflight_seconds <= MAX_PREFLIGHT_SECONDS,
            "Preflight must have a finite registered bound of at most one hour")
    require(SOURCE in runtime.reg["source_sha256"], "Registration must bind preflight source")
    require(not (runtime.directory / "armed.json").exists() and not runtime.journal.exists(),
            "Preflight cannot be added to an armed or used runtime")
    owned = [relative(runtime.root, path) for path in owned_paths]
    terminal = relative(runtime.root, slot5_path) if slot5_path is not None else None
    require(len(set(owned)) == len(owned), "Duplicate preflight peer")
    require((runtime.reg["adapter_slot"] == 7) == (terminal is not None),
            "Only slot 7 requires a terminal slot-5 peer")
    # Registration identities can be bound cheaply here. Worker proofs remain
    # independent and full. No data, .env file or cached proof is copied.
    peers = {}
    for path in [*owned, *([terminal] if terminal else [])]:
        value = driver.training_runtime._read_json(runtime.root / path)
        require(path.endswith("/registration.json") and value.get("registration_sha256") ==
                r0.canonical_hash({k: v for k, v in value.items() if k != "registration_sha256"}),
                "Peer registration identity is incomplete")
        require(value["source_sha256"] == runtime.reg["source_sha256"],
                "Peers must use the same frozen source bundle")
        peers[path] = {"file_sha256": r0.sha(runtime.root / path),
                       "registration_sha256": value["registration_sha256"]}
    return runtime._write("prearm-plan.json", {"schema_version": 1,
        "protocol": "same-process-prearm-v2", "registration_file_sha256": runtime.reg_file_sha256,
        "preflight_seconds": preflight_seconds, "owned_paths": owned, "slot5_path": terminal,
        "peer_bindings": peers, "source_bundle_sha256": journal.digest(runtime.reg["source_sha256"]),
        "operation_budgets": TOTAL_OPERATION_BUDGETS,
        "cloud_operations": 0, "execution_enabled": False})


def plan(runtime):
    value = runtime._read("prearm-plan.json")
    require(value.get("protocol") == "same-process-prearm-v2" and value.get("schema_version") == 1
            and value.get("registration_file_sha256") == runtime.reg_file_sha256
            and value.get("source_bundle_sha256") == journal.digest(runtime.reg["source_sha256"])
            and SOURCE in runtime.reg["source_sha256"]
            and type(value.get("preflight_seconds")) is int
            and 1 <= value["preflight_seconds"] <= MAX_PREFLIGHT_SECONDS,
            "Invalid immutable preflight plan")
    require(runtime.reg["source_sha256"][SOURCE] == r0.sha(__file__), "Executing preflight source differs")
    require(value.get("operation_budgets") == TOTAL_OPERATION_BUDGETS
            and all(type(seconds) is int for seconds in value["operation_budgets"].values()),
            "Prospective total operation budgets changed")
    paths = [*value["owned_paths"], *([value["slot5_path"]] if value["slot5_path"] else [])]
    require(set(paths) == set(value["peer_bindings"]) and len(set(value["owned_paths"])) == len(value["owned_paths"]),
            "Preflight peer scope changed")
    require((runtime.reg["adapter_slot"] == 7) == (value["slot5_path"] is not None),
            "Terminal predecessor requirement changed")
    for path, binding in value["peer_bindings"].items():
        require(relative(runtime.root, path) == path and r0.sha(runtime.root / path) == binding["file_sha256"],
                "Preflight peer registration bytes changed")
    return value


def open_window(runtime, *, clock=now):
    value = plan(runtime)
    with journal._lock(runtime.directory / "control"):
        require(not (runtime.directory / "armed.json").exists() and not runtime.journal.exists()
                and not (runtime.directory / "prearm-retired.json").exists(), "Runtime is not unused")
        began = transport.timestamp(clock())
        return runtime._write("prearm-window.json", {"plan_sha256": value["receipt_sha256"],
            "started_at": began.isoformat(),
            "deadline": (began + timedelta(seconds=value["preflight_seconds"])).isoformat()})


def window(runtime):
    value, proposed = runtime._read("prearm-window.json"), plan(runtime)
    require(value.get("plan_sha256") == proposed["receipt_sha256"] and
            transport.timestamp(value["deadline"]) == transport.timestamp(value["started_at"]) +
            timedelta(seconds=proposed["preflight_seconds"]), "Original preflight window changed")
    return value


def prearm_open(runtime, *, clock=now):
    value = window(runtime)
    require(runtime.enabled() is True, "Coordinator disabled during preflight")
    require(transport.timestamp(value["started_at"]) <= clock() < transport.timestamp(value["deadline"]),
            "Original preflight window expired or clock moved backwards")
    require(not (runtime.directory / "prearm-retired.json").exists(), "Preflight was retired")
    return value


def warm(runtime, *, loader=driver.load_runtime, timer=time.monotonic):
    """Reconstruct every required proof with THIS interpreter's verifier."""
    proposed, timings = plan(runtime), []
    started = timer()
    runtime._verify()
    timings.append({"registration_sha256": runtime.reg["registration_sha256"], "seconds": timer() - started})
    peers, owned, terminal = {}, {}, None
    for path, binding in proposed["peer_bindings"].items():
        started = timer()
        peer = loader(path, root=runtime.root, verify_registration=runtime.verify_registration)
        require(peer.reg["registration_sha256"] == binding["registration_sha256"], "Peer proof changed")
        contract = peer.owned_job_contract()
        peers[path] = (peer, contract)
        timings.append({"registration_sha256": peer.reg["registration_sha256"], "seconds": timer() - started})
    for path in proposed["owned_paths"]:
        peer, contract = peers[path]
        alias = peer.reg["resource_alias"]
        require(alias not in owned and alias != runtime.reg["resource_alias"], "Duplicate or same-resource active peer")
        owned[alias] = contract
    if proposed["slot5_path"]:
        peer, terminal = peers[proposed["slot5_path"]]
        require(peer.reg["adapter_slot"] == 5 and "terminal_file_sha256" in terminal["runtime_evidence"],
                "Slot 7 needs the independently reconstructed terminal slot-5 journal")
    return owned, terminal, timings


def ready(runtime, role, timings, *, identity=driver.process_identity, clock=now):
    require(role in ROLES, "Unknown preflight role")
    opened = prearm_open(runtime, clock=clock)
    own = identity()
    launch = runtime._read("prearm-" + role + "-launch.json")
    require(launch["child_process"] == own, "Warmed worker is not its watchdog's original child")
    require(identity(launch["supervisor_process"]["pid"]) == launch["supervisor_process"], "Watchdog exited or changed")
    with journal._lock(runtime.directory / "control"):
        prearm_open(runtime, clock=clock)
        return runtime._write("prearm-" + role + "-ready.json", {"role": role, "at": clock().isoformat(),
            "process": own, "window_sha256": opened["receipt_sha256"], "launch_sha256": launch["receipt_sha256"],
            "proof_scope": [row["registration_sha256"] for row in timings], "timings": timings,
            "proof_is_process_local": True, "cloud_operations": 0})


def check_ready(runtime, role, *, identity=driver.process_identity, clock=now):
    opened = prearm_open(runtime, clock=clock)
    value = runtime._read("prearm-" + role + "-ready.json")
    launch = runtime._read("prearm-" + role + "-launch.json")
    expected = [runtime.reg["registration_sha256"], *[row["registration_sha256"] for row in plan(runtime)["peer_bindings"].values()]]
    require(value.get("role") == role and value.get("window_sha256") == opened["receipt_sha256"]
            and value.get("launch_sha256") == launch["receipt_sha256"] and value.get("proof_scope") == expected
            and value.get("process") == launch["child_process"] and value.get("proof_is_process_local") is True,
            "Foreign or incomplete preflight readiness")
    require(launch.get("window_sha256") == opened["receipt_sha256"], "Launch belongs to another preflight")
    if role == "submit":
        require(launch.get("submit_containment") == {"kind": SUBMIT_CONTAINMENT,
                "root_pid": value["process"]["pid"]}, "Submit child lacks parent-death containment")
    for process in (value["process"], launch["supervisor_process"]):
        require(identity(process["pid"]) == process, "Original preflight process died or was replaced")
    require(transport.timestamp(opened["started_at"]) <= transport.timestamp(value["at"]) <= clock(),
            "Readiness is outside the fixed preflight")
    return value


def arm_ready(runtime, *, identity=driver.process_identity, clock=now):
    """Full proof runs outside control; the small final callback shares retirement's lock."""
    def before_arm():
        first = check_ready(runtime, "guard", identity=identity, clock=clock)
        second = check_ready(runtime, "submit", identity=identity, clock=clock)
        require(first["process"]["pid"] != second["process"]["pid"], "Workers must be independent")
        prearm_open(runtime, clock=clock)
    return runtime.arm(before_arm=before_arm)


def admission_service_seconds(runtime, operation):
    """Bind the original queue/file group cap; shortening it needs a separate decision."""
    if operation not in {"queues", "file"} or not (runtime.directory / "prearm-plan.json").exists():
        return driver.CALL_SECONDS
    return plan(runtime)["operation_budgets"]["service_" + operation]


class SubmitContainment:
    """Windows closes this private, uninherited job handle if the supervisor dies.

    Only the owned submit subtree is assigned. The independent guard is never
    in this job. Establish containment before publishing any launch/readiness
    receipt; an unsupported platform or assignment failure fails closed.
    """
    def __init__(self, child):
        require(os.name == "nt", "Submit parent-death containment requires Windows")
        import ctypes
        from ctypes import wintypes

        class BasicLimits(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]

        class ExtendedLimits(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", BasicLimits), ("IoInfo", ctypes.c_uint64 * 6),
                ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        kernel.CreateJobObjectW.restype = wintypes.HANDLE
        kernel.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        kernel.SetInformationJobObject.restype = wintypes.BOOL
        kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        kernel.AssignProcessToJobObject.restype = wintypes.BOOL
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel.CloseHandle.restype = wintypes.BOOL
        self.kernel, self.handle = kernel, kernel.CreateJobObjectW(None, None)
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            limits = ExtendedLimits()
            limits.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if not kernel.SetInformationJobObject(self.handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)):
                raise ctypes.WinError(ctypes.get_last_error())
            require(child.poll() is None, "Submit child exited before containment")
            if not kernel.AssignProcessToJobObject(self.handle, wintypes.HANDLE(int(child._handle))):
                raise ctypes.WinError(ctypes.get_last_error())
        except BaseException:
            kernel.CloseHandle(self.handle)
            self.handle = None
            raise
        self.receipt = {"kind": SUBMIT_CONTAINMENT, "root_pid": child.pid}

    def __enter__(self):
        return self.receipt

    def __exit__(self, *error):
        if self.handle is not None:
            self.kernel.CloseHandle(self.handle)
            self.handle = None


class MutationBudgetWatch:
    """Read original intents without taking the lock held across their POST.

    This never dispatches, reconciles or rewrites evidence. Its only caller is
    the independent submit supervisor, which may terminate its own Popen child.
    A corrupt/partial intent stops that child conservatively because no trusted
    start timestamp exists. A partial acknowledgment does not stop the clock.
    """
    def __init__(self, runtime, process, arm, *, clock=now, monotonic=time.monotonic):
        self.runtime, self.process, self.arm = runtime, process, arm
        self.clock, self.monotonic = clock, monotonic
        self.anchor_time, self.anchor_tick = clock(), monotonic()
        self.budgets = plan(runtime)["operation_budgets"]
        self.intents = {}
        self.completed = {}

    def logical_now(self):
        return max(self.clock(), self.anchor_time + timedelta(seconds=max(0, self.monotonic() - self.anchor_tick)))

    def poll(self):
        for kind in ("upload_train", "upload_validation", "create_job"):
            current = self.logical_now()
            folder = self.runtime.journal / kind
            if not (folder / "intent.json").exists():
                if kind in self.intents:
                    return {"reason": "mutation_intent_disappeared", "operation": kind}
                continue
            try:
                intent = journal._stored_intent(self.runtime.journal, kind)
                bound = intent["binding"]
                require(type(intent.get("pid")) is int and intent["pid"] == self.process["pid"]
                        and bound["attempt_id"] == self.runtime.identity["attempt_id"]
                        and bound["registration_sha256"] == self.runtime.reg["registration_sha256"]
                        and bound["operation_id"] == kind and bound["transport"] == self.runtime.actual_transport(),
                        "Mutation budget intent is foreign")
                began = transport.timestamp(intent["at"])
                require(transport.timestamp(self.arm["armed_at"]) <= began < transport.timestamp(self.arm["admit_until"])
                        and began <= current, "Mutation intent is outside its original admission")
                require(kind not in self.intents or self.intents[kind] == intent["receipt_sha256"],
                        "Original mutation intent changed")
                self.intents[kind] = intent["receipt_sha256"]
            except Exception as error:
                return {"reason": "untrusted_mutation_intent", "operation": kind, "error_type": type(error).__name__}
            deadline = min(began + timedelta(seconds=self.budgets[kind]), transport.timestamp(self.arm["admit_until"]))
            finished = False
            # A GET resolution is not completion of this child's HTTP call.
            for name in ("accepted.json", "error.json"):
                if not (folder / name).exists():
                    continue
                try:
                    receipt = journal._read(folder / name)
                    require(receipt.get("intent_sha256") == intent["receipt_sha256"]
                            and receipt.get("binding_sha256") == bound["binding_sha256"], "Foreign callback acknowledgment")
                    ended = transport.timestamp(receipt["at"])
                    require(began <= ended <= current, "Callback acknowledgment chronology changed")
                    if name == "accepted.json":
                        verified = journal.accepted(self.runtime.journal, bound)
                        require(verified == receipt and receipt.get("status") == "accepted", "Untrusted mutation acknowledgment")
                    else:
                        require(receipt.get("status") in {"unknown", "rejected"} and receipt.get("phase") in
                                {"dispatch", "persist_response"} and isinstance(receipt.get("error_type"), str),
                                "Untrusted mutation failure receipt")
                    current = self.logical_now()
                    if ended > deadline:
                        return {"reason": "mutation_budget_exceeded", "operation": kind,
                                "deadline": deadline.isoformat(), "acknowledged_after_deadline": True}
                    # A wall timestamp alone cannot prove timeliness after a
                    # clock rollback or a descheduled supervisor. The closed
                    # acknowledgment must first be observed before the same
                    # monotonic-backed deadline. Later reads preserve that
                    # exact proof; they cannot certify a new late receipt.
                    key = (kind, name)
                    if self.completed.get(key) != receipt["receipt_sha256"]:
                        if current > deadline:
                            return {"reason": "mutation_budget_exceeded", "operation": kind,
                                    "deadline": deadline.isoformat(),
                                    "acknowledgment_observed_after_deadline": True}
                        self.completed[key] = receipt["receipt_sha256"]
                    finished = True
                except Exception:
                    # Partial/corrupt acknowledgment cannot reset the original
                    # verified intent's deadline or authorize another dispatch.
                    pass
            if not finished and self.logical_now() >= deadline:
                return {"reason": "mutation_budget_exceeded", "operation": kind,
                        "deadline": deadline.isoformat(), "acknowledgment_verified": False}
        return None


def retire_unarmed(runtime, *, clock=now, reason="preflight_expired"):
    """Return false once arming/admission may have happened; never infer absence from a partial receipt."""
    with journal._lock(runtime.directory / "control"):
        if any((runtime.directory / name).exists() for name in
               ("armed.json", "journal", "driver-submit-claim.json", "guard-ready.json")):
            return False
        if not (runtime.directory / "prearm-retired.json").exists():
            runtime._write("prearm-retired.json", {"at": clock().isoformat(), "reason": reason,
                "window_sha256": window(runtime)["receipt_sha256"], "cloud_admission_possible": False})
        return True


def read_arm(runtime):
    """Read only after the arm writer releases its control lock and closes the file."""
    with journal._lock(runtime.directory / "control"):
        return runtime._arm() if (runtime.directory / "armed.json").exists() else None


def wait_launch(runtime, role, *, clock=now, monotonic=time.monotonic, sleep=time.sleep):
    """Fast proof fixtures can finish before the supervisor publishes its launch."""
    opened = prearm_open(runtime, clock=clock)
    until = monotonic() + (transport.timestamp(opened["deadline"]) - clock()).total_seconds()
    while True:
        prearm_open(runtime, clock=clock)
        require(monotonic() < until, "Supervisor launch publication exceeded preflight")
        try:
            with journal._lock(runtime.directory / "control"):
                if (runtime.directory / ("prearm-" + role + "-launch.json")).exists():
                    value = runtime._read("prearm-" + role + "-launch.json")
                    require(value.get("window_sha256") == opened["receipt_sha256"], "Foreign supervisor launch")
                    return value
        except journal.JournalBusy:
            pass
        sleep(0.25)


def worker(runtime, role, *, execute=False, approve_billable=False, sleep=time.sleep,
           clock=now, monotonic=time.monotonic, warm_proofs=warm, identity=driver.process_identity):
    """Retain this runtime/verifier through arm. Never start another submit interpreter."""
    require(role in ROLES, "Unknown preflight role")
    require_billable(execute=execute, approve_billable=approve_billable)
    opened = prearm_open(runtime, clock=clock)
    began, limit = monotonic(), (transport.timestamp(opened["deadline"]) - clock()).total_seconds()
    runtime._write("prearm-" + role + "-claim.json", {"at": clock().isoformat(), "process": identity()})
    _, _, timings = warm_proofs(runtime)
    require(monotonic() - began < limit, "Cold proofs exceeded original preflight")
    wait_launch(runtime, role, clock=clock, monotonic=monotonic, sleep=sleep)
    ready(runtime, role, timings, identity=identity, clock=clock)
    while True:
        try:
            arm = read_arm(runtime)
        except journal.JournalBusy:
            sleep(0.25)
            continue
        if arm is not None:
            break
        prearm_open(runtime, clock=clock)
        require(monotonic() - began < limit, "Preflight monotonic deadline expired")
        sleep(0.25)
    require(transport.timestamp(opened["started_at"]) <= transport.timestamp(arm["armed_at"]) <
            transport.timestamp(opened["deadline"]), "Arm was outside its preflight")
    require(not (runtime.directory / "prearm-retired.json").exists(), "Arm raced retired preflight")
    started = monotonic()
    # Mutable peer contracts are derived again, through the same verifier.
    owned, terminal, timings = warm_proofs(runtime)
    runtime._write("prearm-" + role + "-postarm.json", {"at": clock().isoformat(),
        "process": identity(), "armed_sha256": arm["receipt_sha256"], "timings": timings,
        "seconds": monotonic() - started, "same_interpreter": True, "cloud_operations": 0})
    while not (runtime.directory / "driver-guard-launch.json").exists():
        require(runtime.enabled() is True and runtime._time(arm) < transport.timestamp(arm["admit_until"]),
                "Original admission expired before guard launch binding")
        sleep(0.25)
    if role == "submit":
        while True:
            require(runtime._time(arm) < transport.timestamp(arm["admit_until"]),
                    "Original admission expired before the mutation watchdog was ready")
            try:
                with journal._lock(runtime.directory / "control"):
                    marker = runtime.directory / "prearm-submit-budget-ready.json"
                    if marker.exists():
                        watched = runtime._read(marker.name)
                        launch = runtime._read("prearm-submit-launch.json")
                        require(watched.get("armed_sha256") == arm["receipt_sha256"]
                                and watched.get("child_process") == identity()
                                and watched.get("supervisor_process") == launch["supervisor_process"]
                                and watched.get("submit_containment") == launch.get("submit_containment") ==
                                    {"kind": SUBMIT_CONTAINMENT, "root_pid": identity()["pid"]}
                                and watched.get("operation_budgets") == TOTAL_OPERATION_BUDGETS,
                                "Mutation watchdog belongs to another worker or arm")
                        require(identity(watched["supervisor_process"]["pid"]) == watched["supervisor_process"],
                                "Mutation watchdog is no longer alive")
                        break
            except journal.JournalBusy:
                pass
            sleep(0.25)
    # These calls preserve all original queue, lease, guard, journal, G7 and
    # 1200-second checks. Service child processes perform no cached proof.
    if role == "guard":
        return driver.guard(runtime)
    return driver.submit(runtime, execute=execute, approve_billable=approve_billable,
                         owned_jobs=owned, slot5_terminal=terminal)


def supervise(runtime, role, *, execute=False, approve_billable=False, popen=subprocess.Popen,
              sleep=time.sleep, clock=now, monotonic=time.monotonic,
              identity=driver.process_identity, terminate=r1_worker.terminate_owned):
    """Bound own child; arm/retirement share control, submit expiry preserves separate guard.

    A continuously busy control lock is an explicit liveness limitation: retry
    it and record the condition, never kill an uncertain armed guard. The arm
    callback must contain only bounded local metadata checks, never a cold proof.
    """
    require(role in ROLES, "Unknown preflight role")
    require_billable(execute=execute, approve_billable=approve_billable)
    opened = prearm_open(runtime, clock=clock)
    started, preflight_remaining = monotonic(), (transport.timestamp(opened["deadline"]) - clock()).total_seconds()
    latest_end = transport.timestamp(opened["deadline"]) + timedelta(
        seconds=(driver.training_runtime.POLICY["admission_seconds"] if role == "submit"
                 else driver.training_runtime.POLICY["lifetime_seconds"]) + driver.CALL_SECONDS)
    absolute_monotonic_end = monotonic() + (latest_end - clock()).total_seconds()
    runtime._write("prearm-" + role + "-supervisor-claim.json", {"at": clock().isoformat(), "process": identity()})
    command = [sys.executable, "-u", "-B", "-m", "labs.hc4.training_prearm", "worker",
               "--registration", str(runtime.registration_path), "--role", role, "--execute", "--approve-billable"]
    command, environment, mode = r1_worker.owned_python_command(command)
    environment = dict(os.environ) if environment is None else dict(environment)
    # Parent sys.path changes are not inherited. Pin both local packages in
    # the actual proof interpreter and all descendants without changing the
    # project's inherited Azure profile or tenant/subscription environment.
    environment["PYTHONPATH"] = os.pathsep.join([str(runtime.root), str(runtime.root / "harness")])
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    with ExitStack() as resources, (runtime.directory / ("prearm-" + role + ".stdout.log")).open("xb") as stdout, \
            (runtime.directory / ("prearm-" + role + ".stderr.log")).open("xb") as stderr:
        child = popen(command, cwd=runtime.root, env=environment, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr)
        containment = None
        if role == "submit":
            try:
                containment = resources.enter_context(SubmitContainment(child))
            except BaseException:
                terminate(child)
                raise
        try:
            with journal._lock(runtime.directory / "control"):
                runtime._write("prearm-" + role + "-launch.json", {"at": clock().isoformat(),
                    "child_process": identity(child.pid), "supervisor_process": identity(),
                    "window_sha256": opened["receipt_sha256"], "python_launch_mode": mode,
                    "command_sha256": journal.digest(command), "submit_containment": containment})
        except Exception as error:
            # A failed launch publication prevents readiness. Keep owning and
            # bounding the child instead of throwing away its Popen handle.
            driver._diagnostic(runtime, "prearm_launch_publication", error, now=clock)
        postarm_deadline, busy_reported, uncertain_reported = None, False, False
        observed_arm, mutation_watch = None, None
        next_enabled_poll, enabled_disabled = started + 15, False
        enabled_timeouts, enabled_timeout_records = 0, 0
        while child.poll() is None:
            if postarm_deadline is not None and monotonic() >= postarm_deadline:
                terminate(child)
                return runtime._write("prearm-" + role + "-watchdog-result.json", {"at": clock().isoformat(),
                    "exit_code": 124, "reason": "fixed_postarm_bound", "child_pid": child.pid,
                    "separate_guard_preserved": role == "submit", "cleanup_confirmed": False})
            # Even a corrupt/partial receipt or stuck lock cannot rebase the
            # latest possible end: this protocol cannot arm after preflight.
            if monotonic() >= absolute_monotonic_end or clock() >= latest_end:
                terminate(child)
                return runtime._write("prearm-" + role + "-watchdog-result.json", {"at": clock().isoformat(),
                    "exit_code": 124, "reason": "latest_possible_fixed_end", "child_pid": child.pid,
                    "separate_guard_preserved": role == "submit", "cleanup_confirmed": False})
            try:
                # Once read closed under control, the immutable arm is cached.
                # Upload/create holds control across POST; waiting on that lock
                # would prevent this independent per-operation watchdog.
                arm = observed_arm if observed_arm is not None else read_arm(runtime)
                if arm is not None and observed_arm is None:
                    observed_arm = arm
                    if role == "submit":
                        mutation_watch = MutationBudgetWatch(runtime, identity(child.pid), arm,
                                                            clock=clock, monotonic=monotonic)
                if role == "submit" and mutation_watch is not None:
                    if not (runtime.directory / "prearm-submit-budget-ready.json").exists():
                        with journal._lock(runtime.directory / "control"):
                            runtime._write("prearm-submit-budget-ready.json", {"at": clock().isoformat(),
                                "armed_sha256": arm["receipt_sha256"], "child_process": identity(child.pid),
                                "supervisor_process": identity(), "operation_budgets": TOTAL_OPERATION_BUDGETS,
                                "submit_containment": containment})
            except journal.JournalBusy:
                if monotonic() - started >= preflight_remaining and not busy_reported:
                    driver._diagnostic(runtime, "preflight_timeout_control_busy", journal.JournalBusy(), now=clock)
                    busy_reported = True
                sleep(0.25)
                continue
            except Exception as error:
                # An interrupted arm writer leaves possible admission, never
                # an unarmed fact. Retain the guard and its original handle.
                if not uncertain_reported:
                    driver._diagnostic(runtime, "prearm_uncertain_arm", error, now=clock)
                    uncertain_reported = True
                sleep(0.25)
                continue
            if (arm is None and monotonic() - started < preflight_remaining
                    and clock() < transport.timestamp(opened["deadline"])
                    and enabled_timeouts < 3 and monotonic() >= next_enabled_poll):
                try:
                    enabled_disabled = not runtime.enabled()
                except subprocess.TimeoutExpired as error:
                    enabled_timeouts += 1
                    enabled_timeout_records += 1
                    runtime._write("prearm-" + role + "-enabled-timeout-" + str(enabled_timeout_records) + ".json", {
                        "at": clock().isoformat(), "enabled_state": "unknown",
                        "consecutive_timeouts": enabled_timeouts, "timeout_seconds": error.timeout,
                        "retry_after_seconds": 15})
                else:
                    enabled_timeouts = 0
                next_enabled_poll = monotonic() + 15
            if arm is not None:
                if mutation_watch is not None:
                    result = mutation_watch.poll()
                    if result is not None:
                        terminate(child)
                        return runtime._write("prearm-submit-watchdog-result.json", {"at": clock().isoformat(),
                            **result, "exit_code": 124, "child_pid": child.pid,
                            "separate_guard_preserved": True, "cleanup_confirmed": False,
                            "original_journal_preserved": True, "retry_authorized": False})
                end = min(transport.timestamp(arm["admit_until"] if role == "submit" else arm["ends_at"]),
                          latest_end - timedelta(seconds=driver.CALL_SECONDS))
                if postarm_deadline is None:
                    postarm_deadline = monotonic() + max(0, (end - clock()).total_seconds()) + driver.CALL_SECONDS
                if monotonic() >= postarm_deadline or clock() >= end + timedelta(seconds=driver.CALL_SECONDS):
                    terminate(child)
                    return runtime._write("prearm-" + role + "-watchdog-result.json", {"at": clock().isoformat(),
                        "exit_code": 124, "reason": "fixed_postarm_bound", "child_pid": child.pid,
                        "separate_guard_preserved": role == "submit", "cleanup_confirmed": False})
            elif (monotonic() - started >= preflight_remaining or clock() >= transport.timestamp(opened["deadline"])
                  or enabled_disabled or enabled_timeouts >= 3):
                try:
                    retired = retire_unarmed(runtime, clock=clock)
                except journal.JournalBusy:
                    if not busy_reported:
                        runtime._write("prearm-" + role + "-busy-control.json", {"at": clock().isoformat(),
                            "condition": "preflight_timeout_control_busy", "guard_preserved": True,
                            "unconditional_process_exit_bound_established": False})
                        busy_reported = True
                    sleep(0.25)
                    continue
                if retired:
                    terminate(child)
                    return runtime._write("prearm-" + role + "-watchdog-result.json", {"at": clock().isoformat(),
                        "exit_code": 124, "reason": "preflight_retired", "child_pid": child.pid,
                        "no_arm_admitted": True, "cleanup_confirmed": False})
            sleep(0.25)
        code = child.returncode
        # The child may finish between polls. Its exit code cannot suppress a
        # final late acknowledgment or unresolved original intent.
        if mutation_watch is not None:
            result = mutation_watch.poll()
            if result is not None:
                return runtime._write("prearm-submit-watchdog-result.json", {"at": clock().isoformat(),
                    **result, "exit_code": 124, "child_exit_code": code, "child_pid": child.pid,
                    "separate_guard_preserved": True, "cleanup_confirmed": False,
                    "original_journal_preserved": True, "retry_authorized": False})
        try:
            if read_arm(runtime) is None:
                retire_unarmed(runtime, clock=clock, reason="prearm_child_exited")
        except Exception as error:
            driver._diagnostic(runtime, "prearm_child_exit_retirement", error, now=clock)
        return runtime._write("prearm-" + role + "-watchdog-result.json", {"at": clock().isoformat(),
            "exit_code": code, "reason": "child_exited", "child_pid": child.pid,
            "separate_guard_preserved": role == "submit", "cleanup_confirmed": False})


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["prepare", "open", "arm", "worker", "supervise"])
    parser.add_argument("--registration", type=Path, required=True)
    parser.add_argument("--role", choices=sorted(ROLES))
    parser.add_argument("--owned-runtime", type=Path, action="append", default=[])
    parser.add_argument("--slot5-runtime", type=Path)
    parser.add_argument("--preflight-seconds", type=int, default=3600)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    args = parser.parse_args()
    require(args.action != "arm", "Direct prearm CLI arming is disabled; a reviewed launcher admission-budget gate is required")
    runtime = driver.load_runtime(args.registration, verify=False)
    if args.action == "prepare":
        result = prepare(runtime, owned_paths=args.owned_runtime, slot5_path=args.slot5_runtime,
                         preflight_seconds=args.preflight_seconds)
    else:
        require_billable(execute=args.execute, approve_billable=args.approve_billable)
        if args.action == "open":
            result = open_window(runtime)
        else:
            result = (worker if args.action == "worker" else supervise)(runtime, args.role,
                execute=args.execute, approve_billable=args.approve_billable)
    print(driver.json.dumps(result, sort_keys=True, allow_nan=False))
    if args.action == "supervise":
        raise SystemExit(result["exit_code"])


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(driver.json.dumps(driver._error_fields(error)), file=sys.stderr)
        raise SystemExit(1)
