"""Prospective HC4 training owner and independent finite cleanup guard.

Run ``arm``, then ``guard``, then ``submit-worker`` in separately registered
AgentBus jobs from the frozen source root. Each job must use the repository's
O43 hidden Start-Process launcher with its own PID and EXIT log. The guard is
never a child of the submitter. Submit mutations are fresh-only; recovery is
GET-only, except one journalled cancellation of a proven owned job.

No live operation has been validated by this module's offline tests. A complete
source-bound registration, continuation ledger, and Q123 owner lease plus
independent running-guard observation are prerequisites for live use.
"""
from __future__ import annotations

import argparse
import base64
from contextlib import ExitStack
from copy import deepcopy
import ctypes
from datetime import UTC, datetime, timedelta
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

from labs.hc4 import r0, r1_worker, training_journal as journal
from labs.hc4 import training_registration, training_runtime, training_transport
from fsi_ft.gates import require_billable

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "labs/hc4/training_driver.py"
CALL_SECONDS = 180
HEARTBEAT_SECONDS = 20


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _now():
    return datetime.now(UTC)


def _json(raw):
    return json.loads(raw, object_pairs_hook=journal._unique)


def _error_fields(error):
    return {"error_type": type(error).__name__, **{name: value if type(value) is int else None
        for name in ("errno", "winerror", "status_code") for value in (getattr(error, name, None),)}}


def _atomic(path, value, *, sleep=time.sleep):
    """Only ignored live heartbeats change; original evidence is immutable."""
    path = Path(path)
    value = {**value, "receipt_sha256": journal.digest(value)}
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    with temporary.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, sort_keys=True, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    try:
        for attempt in range(5):
            try:
                os.replace(temporary, path)
                break
            except PermissionError:
                if attempt == 4:
                    raise
                sleep(0.05 * (attempt + 1))
    finally:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
    return value


def _diagnostic(runtime, operation, error, *, now=_now):
    """A failure to record an auxiliary error cannot strand cleanup."""
    record = {"at": now().isoformat(), "operation": operation, **_error_fields(error)}
    try:
        runtime._write("driver-errors/" + uuid.uuid4().hex + ".json", record)
    except Exception as write_error:
        try:
            print(json.dumps({**record, "diagnostic_write_error": type(write_error).__name__}),
                  file=sys.stderr, flush=True)
        except OSError:
            pass


def _guard_result(runtime, value, *, now=_now):
    try:
        return runtime._write("driver-guard-result.json", value)
    except Exception as error:
        _diagnostic(runtime, "guard_result", error, now=now)
        # This is a returned diagnosis, not a fabricated persisted receipt.
        return {**value, "driver_result_persisted": False}


def process_identity(pid=None):
    """Read OS creation time as well as PID, so PID reuse cannot pass."""
    pid = os.getpid() if pid is None else pid
    _require(type(pid) is int and pid > 0, "Invalid process identifier")
    if os.name == "nt":
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
        kernel.GetProcessTimes.restype = wintypes.BOOL
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            raise ProcessLookupError("Guard process is unavailable")
        values = [wintypes.FILETIME() for _ in range(4)]
        try:
            if not kernel.GetProcessTimes(handle, *(ctypes.byref(value) for value in values)):
                raise ProcessLookupError("Guard creation time is unavailable")
            if values[1].dwHighDateTime or values[1].dwLowDateTime:
                raise ProcessLookupError("Guard process has exited")
        finally:
            kernel.CloseHandle(handle)
        # FILETIME contains 100 ns ticks since 1601; retain microsecond precision.
        ticks = (values[0].dwHighDateTime << 32) | values[0].dwLowDateTime
        started = datetime(1601, 1, 1, tzinfo=UTC) + timedelta(microseconds=ticks // 10)
    elif sys.platform.startswith("linux"):
        raw = Path("/proc") / str(pid) / "stat"
        fields = raw.read_text().rsplit(")", 1)[1].split()
        if fields[0] == "Z":
            raise ProcessLookupError("Guard process has exited")
        boot = next(int(row.split()[1]) for row in Path("/proc/stat").read_text().splitlines()
                    if row.startswith("btime "))
        started = datetime.fromtimestamp(boot + int(fields[19]) / os.sysconf("SC_CLK_TCK"), UTC)
    else:
        raise RuntimeError("A verified process-creation-time implementation is required on this OS")
    return {"pid": pid, "started_at": started.isoformat()}


def parent_pid(pid):
    if os.name == "nt":
        from ctypes import wintypes
        class Basic(ctypes.Structure):
            _fields_ = [("exit_status", ctypes.c_long), ("peb", ctypes.c_void_p),
                ("affinity", ctypes.c_size_t), ("priority", ctypes.c_long),
                ("pid", ctypes.c_size_t), ("parent", ctypes.c_size_t)]
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        query = ctypes.WinDLL("ntdll").NtQueryInformationProcess
        query.argtypes = [wintypes.HANDLE, wintypes.ULONG, ctypes.c_void_p, wintypes.ULONG, ctypes.c_void_p]
        query.restype = ctypes.c_long
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            raise ProcessLookupError("Process parent is unavailable")
        value = Basic()
        try:
            if query(handle, 0, ctypes.byref(value), ctypes.sizeof(value), None) < 0 or value.pid != pid:
                raise ProcessLookupError("Process parent query failed")
            return int(value.parent)
        finally:
            kernel.CloseHandle(handle)
    if sys.platform.startswith("linux"):
        return int((Path("/proc") / str(pid) / "stat").read_text().rsplit(")", 1)[1].split()[1])
    raise RuntimeError("A verified parent-process query is required on this OS")


def process_lineage(child_pid, runner_pid):
    rows, seen = [], set()
    for _ in range(16):
        _require(child_pid not in seen and child_pid > 0, "Guard process ancestry loops or ended early")
        seen.add(child_pid)
        identity = process_identity(child_pid)
        parent = parent_pid(child_pid)
        _require(process_identity(child_pid) == identity, "Process changed during ancestry query")
        rows.append({**identity, "parent_pid": parent})
        if child_pid == runner_pid:
            return rows
        child_pid = parent
    raise ValueError("Guard is not a bounded descendant of the registered AgentBus runner")


def guard_launch(runtime):
    launch = runtime._read("driver-guard-launch.json")
    _require(re.fullmatch(r"J[1-9][0-9]*", str(launch.get("guard_job_id", ""))) is not None,
             "A registered guard job ID is required")
    process = launch.get("runner_process", {})
    _require(set(process) == {"pid", "started_at"} and type(process["pid"]) is int and process["pid"] > 0,
             "The original start_job runner identity is required")
    began = training_transport.timestamp(launch["job_started_at"])
    timeout = launch.get("job_timeout_minutes")
    _require(type(timeout) is int and timeout > 0, "A finite registered guard job timeout is required")
    _require(isinstance(launch.get("job_command"), str) and bool(launch["job_command"])
             and Path(launch.get("job_cwd", "")).resolve() == Path(runtime.reg["coordination_root"]).resolve(),
             "Guard job command and coordination directory must be bound")
    deadline = min(training_transport.timestamp(runtime._arm()["ends_at"]), began + timedelta(minutes=timeout))
    _require(training_transport.timestamp(launch["guard_deadline"]) == deadline,
             "Guard job deadline differs from its original timeout and training end")
    return launch


def owner_lease_expiry(status, *, resource_name, registration_sha256, guard_job_id, now):
    """Parse Q123's documented owner lease observation, not session ownership."""
    _require(isinstance(status, dict) and isinstance(status.get("resources"), list), "Missing resource status")
    rows = [row for row in status["resources"] if isinstance(row, str) and row.startswith(resource_name + ":")]
    _require(len(rows) == 1, "Owner lease observation is missing or ambiguous")
    purpose = "T90 reg=" + registration_sha256 + " guard=" + guard_job_id
    match = re.fullmatch(re.escape(resource_name) + r": held by codex until (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) for "
                         + re.escape(purpose) + r"(?:; queue: .+)?", rows[0])
    _require(match is not None, "Owner lease holder, purpose or registration differs")
    until = datetime.strptime(match.group(1), "%Y-%m-%d %H:%M").astimezone(UTC)
    _require(now < until <= now + timedelta(minutes=480), "Owner lease is expired or exceeds Q123's 480-minute ceiling")
    return until


def load_runtime(registration_path, *, root=ROOT, verify=True, verify_registration=None):
    from labs.hc4.training_verification import InProcessVerifier
    root = Path(root).resolve()
    path = (root / registration_path).resolve()
    _require(path.name == "registration.json" and path.is_relative_to(root / "outputs"),
             "Use an original registration under this source snapshot outputs")
    runtime = training_runtime.TrainingRuntime(path.parent, root=root,
        verify_registration=verify_registration or InProcessVerifier(),
        enabled=lambda: r0.enabled(root=Path(runtime.reg["coordination_root"])))
    _require(runtime.reg["source_sha256"].get(SOURCE) == r0.sha(__file__)
             and r0.sha(root / SOURCE) == r0.sha(__file__), "Driver source is not registered")
    _require(runtime.reg.get("continuation") is not None, "A registered HC3 continuation is required")
    if verify:
        runtime._verify()
    else:
        runtime._bindings()
    _require(root.is_relative_to(Path(runtime.reg["coordination_root"]).resolve()),
             "Coordination root does not contain this source snapshot")
    return runtime


class AgentBusLease:
    """Q123 composite: owner lease observation plus exact independent guard.

    Neither submitter nor guard acquires, renews or releases a lease. Only the
    owner session does so. The API names the owner agent, not a holder session;
    this class makes no exact-session lease-ownership claim.
    """
    def __init__(self, runtime, *, invoke=subprocess.run, now=_now,
                 identity=process_identity, lineage=process_lineage):
        self.runtime, self.invoke, self.now = runtime, invoke, now
        self.identity, self.lineage = identity, lineage
        self.coordination = Path(runtime.reg["coordination_root"])
        self.command = Path(os.environ["LOCALAPPDATA"]) / "AgentBus/bin/agentbus.cmd"
        resource = runtime.reg["resources"][runtime.reg["resource_alias"]]
        self.name = "hc4-training-" + resource["account_sha256"]

    def _call(self, name, **arguments):
        _require(name in {"bus_status", "job_status"}, "Composite lease verification is read-only")
        command = [str(self.command), "tool", name, "--as", "codex"]
        for key, value in arguments.items():
            command.extend(["--arg", key + "=" + json.dumps(value)])
        reply = self.invoke(command, cwd=str(self.coordination), stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=30, check=False, text=True)
        _require(reply.returncode == 0, "AgentBus read-only observation failed")
        raw = _json(reply.stdout)
        if isinstance(raw, dict) and "content" in raw:
            raw = _json("\n".join(item["text"] for item in raw["content"] if item.get("type") == "text"))
        _require(isinstance(raw, dict), "AgentBus returned no observation object")
        return raw

    def check(self, resource, registration):
        _require(registration == self.runtime.reg
                 and resource == registration["resources"][registration["resource_alias"]], "Foreign lease request")
        launch = guard_launch(self.runtime)
        observed = self.now()
        status = self._call("bus_status", compact=True)
        job = self._call("job_status", job_id=launch["guard_job_id"], tail_lines=0)
        _require(job.get("job_id") == launch["guard_job_id"] and job.get("task") == "T90"
                 and job.get("status") == "running" and job.get("process_alive") is True
                 and job.get("started") == launch["job_started_at"]
                 and job.get("timeout_minutes") == launch["job_timeout_minutes"]
                 and job.get("command") == launch["job_command"]
                 and job.get("cwd") == launch["job_cwd"], "Registered guard job is not running unchanged")
        _require(self.identity(launch["runner_process"]["pid"]) == launch["runner_process"], "Original AgentBus runner process changed")
        ready = self.runtime._read("guard-ready.json")
        bound = self.runtime._read("driver-guard-process.json")
        lineage = self.lineage(ready["process"]["pid"], launch["runner_process"]["pid"])
        _require(bound.get("launch_sha256") == launch["receipt_sha256"]
                 and bound.get("guard_ready_sha256") == ready["receipt_sha256"]
                 and bound.get("lineage") == lineage
                 and {key: lineage[0][key] for key in ("pid", "started_at")} == ready["process"],
                 "Guard process is not bound to the original job launch")
        _require(check_guard(self.runtime, ready, now=self.now, identity=self.identity), "Independent guard is not fresh and alive")
        finished = self.now()
        _require(0 <= (finished - observed).total_seconds() <= 60, "Composite lease observation became stale")
        until = owner_lease_expiry(status, resource_name=self.name,
            registration_sha256=registration["registration_sha256"], guard_job_id=launch["guard_job_id"], now=finished)
        until = min(until, training_transport.timestamp(launch["guard_deadline"]))
        _require(finished < until, "Registered guard job lifetime expired")
        return {**self.runtime.identity, "held": True, "resource": deepcopy(resource),
            "observed_at": observed.isoformat(), "valid_until": until.isoformat(), "agentbus_resource": self.name,
            "basis": "Q123 owner-agent lease observation and independent running guard; no exact lease-session claim",
            "guard_job_id": launch["guard_job_id"], "launch_sha256": launch["receipt_sha256"],
            "guard_process_sha256": bound["receipt_sha256"], "job_status_sha256": journal.digest(job)}


def check_guard(runtime, ready, *, now=_now, identity=process_identity):
    _require(ready["process"]["pid"] != os.getpid(), "Submitter cannot act as its guard")
    try:
        _require(identity(ready["process"]["pid"]) == ready["process"], "Guard process was replaced")
        heartbeat = journal._read(runtime.directory / "driver-guard-heartbeat.json")
        _require(all(heartbeat.get(key) == value for key, value in runtime.identity.items())
                 and heartbeat.get("guard_ready_sha256") == ready["receipt_sha256"]
                 and heartbeat.get("process") == ready["process"]
                 and heartbeat.get("status") == "watching"
                 and 0 <= (now() - training_transport.timestamp(heartbeat["at"])).total_seconds() <= 60,
                 "Independent guard heartbeat is stale or foreign")
        if (runtime.directory / "driver-guard-process.json").exists():
            bound = runtime._read("driver-guard-process.json")
            _require(heartbeat.get("guard_process_sha256") == bound["receipt_sha256"],
                     "Heartbeat belongs to another guard launch")
    except (OSError, ValueError, KeyError):
        return False
    return True


class ServiceIO:
    """Bound total wall time for each GET/cancel operation in an owned child."""
    def __init__(self, runtime, *, invoke=subprocess.run):
        self.runtime, self.invoke = runtime, invoke

    def call(self, operation, object_id=None):
        from labs.hc4.training_prearm import admission_service_seconds
        allowed = {"queues", "file", "job", "discover", "cancel"}
        _require(operation in allowed, "Unknown bounded service operation")
        total_seconds = admission_service_seconds(self.runtime, operation)
        command = [sys.executable, "-u", "-B", "-m", "labs.hc4.training_driver", "service",
                   "--registration", str(self.runtime.registration_path), "--operation", operation]
        if object_id is not None:
            journal._id(object_id)
            command.extend(["--object-id", object_id])
        command, environment, _ = r1_worker.owned_python_command(command)
        folder = self.runtime.directory / "driver-service" / uuid.uuid4().hex
        folder.mkdir(parents=True)
        self.runtime._write(folder.relative_to(self.runtime.directory).as_posix() + "/request.json",
            {"operation": operation, "object_id": object_id, "at": _now().isoformat(),
             "command_sha256": journal.digest(command), "timeout_seconds": total_seconds})
        try:
            result = self.invoke(command, cwd=str(self.runtime.root), env=environment,
                stdin=subprocess.DEVNULL, capture_output=True, timeout=total_seconds, check=False)
        except Exception as error:
            self.runtime._write(folder.relative_to(self.runtime.directory).as_posix() + "/error.json",
                {"operation": operation, "at": _now().isoformat(), **_error_fields(error)})
            raise
        # The fixed child prints raw response JSON or a sanitized error only.
        (folder / "stdout.json").write_bytes(result.stdout)
        (folder / "stderr.json").write_bytes(result.stderr)
        _require(result.returncode == 0, "Bounded service child failed; inspect retained operation error")
        return _json(result.stdout)

    def queues(self):
        return self.call("queues")

    def file(self, object_id):
        result = self.call("file", object_id)
        encoded = result["download"].pop("content_base64")
        result["download"]["content"] = base64.b64decode(encoded, validate=True)
        return result

    def read_job(self, object_id):
        return self.call("job", object_id)

    def discover(self, request):
        _require(request == self.runtime._read("create-request.json")["request"], "Unknown create request changed")
        return self.call("discover")

    def cancel(self, request, before_send):
        _require(set(request) == {"job_id"}, "Cancellation requires one exact job")
        before_send()
        return self.call("cancel", request["job_id"])


def _raw(response):
    value = response.http_response.json(object_pairs_hook=journal._unique)
    _require(isinstance(value, dict), "Service returned no JSON object")
    return value


def service_operation(runtime, operation, object_id=None):
    """Child-only reads, or a single already-journalled exact cancellation."""
    alias, reg = runtime.reg["resource_alias"], runtime.reg
    arm = runtime._arm()
    coordinate = Path(reg["coordination_root"])
    with ExitStack() as closing:
        def client(name, *, cleanup_job=None, cleanup_reads=False):
            mode = cleanup_job is not None
            deadline = arm["ends_at"] if cleanup_reads else arm["admit_until"]
            item = training_transport.make_transport(name, coordination_root=coordinate,
                admission_deadline=deadline, cleanup=mode, cleanup_job_id=cleanup_job,
                cleanup_reads=cleanup_reads)
            _require(item.resource == reg["resources"][name], "Read resource differs from registration")
            closing.callback(item.client.close)
            return item
        if operation == "queues":
            _require(object_id is None, "Queue capture cannot name an object")
            return training_transport.capture_queues({key: client(key) for key in ("primary", "secondary")})
        if operation == "file":
            journal._id(object_id)
            # An arbitrary existing file cannot be used as upload evidence.
            ids = []
            for split in ("train", "validation"):
                if (runtime.directory / ("upload_" + split + "-request.json")).exists():
                    request = runtime._read("upload_" + split + "-request.json")
                    try:
                        ids.append(journal.accepted(runtime.journal, request["binding"])["object_id"])
                    except journal.AlreadyAttempted:
                        pass
            _require(object_id in ids, "File is not acknowledged by this attempt")
            item = client(alias)
            response = _raw(item.client.files.with_raw_response.retrieve(object_id))
            observed = _now().isoformat()
            payload = item.client.files.content(object_id).read()
            _require(type(payload) is bytes, "File download returned no bytes")
            return {"method": "GET", "transport": runtime.actual_transport(), "response": response,
                "response_sha256": journal.digest(response), "object_id": object_id, "observed_at": observed,
                "download": {"method": "GET", "transport": runtime.actual_transport(), "object_id": object_id,
                    "observed_at": _now().isoformat(), "content_base64": base64.b64encode(payload).decode("ascii")}}
        if operation in {"job", "cancel"}:
            _, _, accepted = runtime._job()
            _require(object_id == accepted["object_id"], "Service request names another job")
            item = client(alias, cleanup_job=object_id) if operation == "cancel" else client(alias, cleanup_reads=True)
            if operation == "job":
                response = _raw(item.client.fine_tuning.jobs.with_raw_response.retrieve(object_id))
                return {"transport": runtime.actual_transport(), "response": response}
            request = {"job_id": object_id}
            binding = runtime._binding("cancel_job", request)
            _require(journal.read_binding(runtime.journal, "cancel_job") == binding,
                     "Cancellation requires the exact guard-written intent")
            intent_folder = runtime.journal / "cancel_job"
            _require(not any((intent_folder / name).exists() for name in ("accepted.json", "error.json", "resolution.json")),
                     "Cancellation has already returned or failed")
            def final_boundary(_request):
                _, _, current = runtime._job()
                _require(current["object_id"] == object_id
                         and runtime._time(arm) < training_transport.timestamp(arm["ends_at"]),
                         "Known-job cancellation exceeded its fixed cleanup window")
                runtime._write("driver-cancel-dispatch.json", {"at": _now().isoformat(),
                    "job_id": object_id, "binding_sha256": binding["binding_sha256"], "pid": os.getpid()})
            item.client._client.event_hooks["request"].append(final_boundary)
            return _raw(item.client.fine_tuning.jobs.with_raw_response.cancel(object_id))
        _require(operation == "discover" and object_id is None, "Unknown service operation")
        recorded = runtime._read("create-request.json")
        binding = runtime._binding("create_job", recorded["request"])
        _require(journal.read_binding(runtime.journal, "create_job") == binding, "No original unknown-create intent")
        item = client(alias, cleanup_reads=True)
        page = item.client.fine_tuning.jobs.list(limit=100)
        observations, seen = [], set()
        for index in range(100):
            item.check()
            raw = training_transport._page(page)
            for row in raw["data"]:
                value = training_transport._dict(row)
                identifier = journal._id(value.get("id"))
                _require(identifier not in seen, "Duplicate job in discovery")
                seen.add(identifier)
                if value.get("suffix") != recorded["request"]["suffix"]:
                    continue
                response = _raw(item.client.fine_tuning.jobs.with_raw_response.retrieve(identifier))
                # The journal independently matches full raw recipe and timing.
                observations.append({"method": "GET", "transport": runtime.actual_transport(),
                    "response": response, "response_sha256": journal.digest(response),
                    "object_id": identifier, "observed_at": _now().isoformat()})
            if not raw["has_more"]:
                return {"observations": observations, "enumeration_complete": True}
            _require(index < 99 and callable(getattr(page, "get_next_page", None)), "Discovery pagination is incomplete")
            page = page.get_next_page()
        raise ValueError("Discovery did not prove a complete queue")


def submit(runtime, *, execute=False, approve_billable=False, io=None, lease=None,
           mutation_factory=None, continuation=None, guard_check=None,
           owned_jobs=None, slot5_terminal=None):
    """Exactly one upload/upload/create sequence, inside the HC3 ledger start."""
    require_billable(execute=execute, approve_billable=approve_billable)
    from labs.hc4 import training_continuation, training_mutations
    io, lease = io or ServiceIO(runtime), lease or AgentBusLease(runtime)
    continuation = continuation or training_continuation
    guard_check = guard_check or (lambda ready: check_guard(runtime, ready))
    if mutation_factory is None:
        def mutation_factory(path, **kwargs):
            return training_mutations.make_mutations(path,
                verify_registration=runtime.verify_registration, **kwargs)
    runtime._verify()
    _require(runtime.enabled() is True, "Coordinator disabled before driver claim")
    if isinstance(lease, AgentBusLease):
        # Guard and submitter independently reconstruct their proof in parallel.
        # A missing guard never authorizes a queue read, claim or mutation.
        wait_for_guard(runtime)
        runtime._verify()
        # Verify the supported composite before consuming a new claim.
        # Offline integrations supply an explicit fake lease observation.
        lease.check(runtime.reg["resources"][runtime.reg["resource_alias"]], runtime.reg)
    runtime._write("driver-submit-claim.json", {"at": _now().isoformat(), "process": process_identity()})
    runtime.authorize(io.queues, check_lease=lease.check, check_guard=guard_check,
        execute=execute, approve_billable=approve_billable, owned_jobs=owned_jobs, slot5_terminal=slot5_terminal)
    def started_guard(ready):
        continuation.assert_started(runtime.registration_path, root=runtime.root)
        return guard_check(ready)
    def operation():
        continuation.assert_started(runtime.registration_path, root=runtime.root)
        mutation = mutation_factory(runtime.registration_path, root=runtime.root,
            execute=execute, approve_billable=approve_billable)
        try:
            checks = {"actual_transport": mutation.actual_transport, "check_lease": lease.check,
                      "check_guard": started_guard,
                      "final_local_check": lambda: continuation.assert_started(runtime.registration_path, root=runtime.root)}
            for split in ("train", "validation"):
                result = runtime.upload(split, mutation.upload, **checks)
                runtime.verify_upload(split, io.file(result["object_id"]))
            result = runtime.create(mutation.create, queues=io.queues, owned_jobs=owned_jobs,
                                    slot5_terminal=slot5_terminal, **checks)
            # The independent guard reacts immediately, including to the first
            # estimated_finish. The submitter never claims adapter selection.
            return {"job_id": result["object_id"]}
        finally:
            mutation.close()
    options = {"verify_registration": runtime.verify_registration} if continuation is training_continuation else {}
    return continuation.run(runtime.registration_path, operation, execute=execute,
                            approve_billable=approve_billable, root=runtime.root, **options)


def wait_for_guard(runtime, *, now=_now, sleep=time.sleep, check=check_guard):
    """Wait only inside the original admission window; never rebase it."""
    arm = runtime._arm()
    while True:
        _require(runtime.enabled() is True, "Coordinator disabled while waiting for guard")
        _require(runtime._time(arm) < training_transport.timestamp(arm["admit_until"]),
                 "Independent guard was not ready before admission expired")
        try:
            ready = runtime._read("guard-ready.json")
        except FileNotFoundError:
            ready = None
        if ready is not None and check(runtime, ready, now=now):
            return ready
        sleep(1)


def guard(runtime, *, io=None, sleep=time.sleep, now=_now, max_ticks=None):
    """Fresh guard only. Never retry a cancelled/unknown create mutation."""
    io = io or ServiceIO(runtime)
    runtime._verify()
    _require(runtime.enabled() is True, "Coordinator disabled before guard startup")
    identity = process_identity()
    runtime._write("driver-guard-claim.json", {"at": now().isoformat(), "process": identity})
    ready = runtime.guard_ready(process_identity=identity)
    launch = guard_launch(runtime)
    lineage = process_lineage(identity["pid"], launch["runner_process"]["pid"])
    _require({key: lineage[-1][key] for key in ("pid", "started_at")} == launch["runner_process"],
             "Guard is not descended from the original AgentBus job runner")
    process_receipt = runtime._write("driver-guard-process.json", {"at": now().isoformat(),
        "launch_sha256": launch["receipt_sha256"], "guard_ready_sha256": ready["receipt_sha256"], "lineage": lineage})
    arm = runtime._arm()
    ticks = 0
    while True:
        # Policy cancellation comes before heartbeat I/O. Once the first
        # estimate is known, none of those auxiliary operations
        # may postpone the exact owned-job cancellation.
        try:
            result = runtime.guard_tick(read_job=io.read_job, cancel_job=io.cancel, discover_job=io.discover)
        except Exception as error:
            _diagnostic(runtime, "guard_tick", error, now=now)
            result = {"state": "callback_incomplete", "no_adapter": True}
        try:
            _atomic(runtime.directory / "driver-guard-heartbeat.json", {**runtime.identity,
                "at": now().isoformat(), "process": identity, "guard_ready_sha256": ready["receipt_sha256"],
                "status": "watching", "guard_process_sha256": process_receipt["receipt_sha256"]})
        except Exception as error:
            # A stale heartbeat stops further upload/create admission. Keep
            # the independent exact-job cleanup path running.
            _diagnostic(runtime, "guard_heartbeat", error, now=now)
        terminal = None
        try:
            if (runtime.directory / "terminal.json").exists():
                terminal = runtime._verify_terminal()
        except Exception as error:
            _diagnostic(runtime, "terminal_verification", error, now=now)
        if terminal is not None:
            confirmed = terminal.get("service_status") in training_transport.TERMINAL or terminal["reason"] == "no_job_admitted"
            _guard_result(runtime, {"at": now().isoformat(), "terminal": terminal,
                "cleanup_confirmed": confirmed, "adapter_selected": False, "lease_released": False,
                "owner_lease_release_required": True}, now=now)
            return terminal
        if runtime._time(arm) >= training_transport.timestamp(arm["ends_at"]):
            return _guard_result(runtime, {"at": now().isoformat(),
                "reason": "guard_failure_at_fixed_deadline", "cleanup_confirmed": False,
                "adapter_selected": False, "no_adapter": True, "lease_released": False}, now=now)
        ticks += 1
        if max_ticks is not None and ticks >= max_ticks:
            return result
        # max_ticks exists only for offline tests. The CLI always runs until
        # the immutable runtime produces a verified terminal disposition.
        sleep(HEARTBEAT_SECONDS)


def submit_worker(runtime, *, execute=False, approve_billable=False, popen=subprocess.Popen,
                  monotonic=time.monotonic, now=_now, owned_runtime_paths=(), slot5_runtime_path=None):
    """Bound the submitter's total lifetime; preserve the separate guard."""
    require_billable(execute=execute, approve_billable=approve_billable)
    arm = runtime._arm()
    remaining = (training_transport.timestamp(arm["admit_until"]) - now()).total_seconds()
    _require(remaining > 0, "Submission admission already expired")
    runtime._write("driver-worker-claim.json", {"at": now().isoformat(), "process": process_identity()})
    command = [sys.executable, "-u", "-B", "-m", "labs.hc4.training_driver", "submit",
        "--registration", str(runtime.registration_path), "--execute", "--approve-billable"]
    for path in owned_runtime_paths:
        command.extend(["--owned-runtime", str(path)])
    if slot5_runtime_path is not None:
        command.extend(["--slot5-runtime", str(slot5_runtime_path)])
    command, environment, mode = r1_worker.owned_python_command(command)
    deadline = monotonic() + remaining + CALL_SECONDS
    with (runtime.directory / "driver-submit.stdout.log").open("xb") as stdout, \
            (runtime.directory / "driver-submit.stderr.log").open("xb") as stderr:
        child = popen(command, cwd=str(runtime.root), env=environment, stdin=subprocess.DEVNULL,
                      stdout=stdout, stderr=stderr)
        runtime._write("driver-worker-launch.json", {"at": now().isoformat(), "child_pid": child.pid,
            "python_launch_mode": mode, "admit_until": arm["admit_until"], "post_admission_seconds": CALL_SECONDS})
        killed = False
        try:
            code = child.wait(timeout=max(0.01, deadline - monotonic()))
        except subprocess.TimeoutExpired:
            r1_worker.terminate_owned(child)
            killed, code = True, 124
    return runtime._write("driver-worker-result.json", {"at": now().isoformat(), "child_pid": child.pid,
        "exit_code": code, "terminated_after_admission": killed, "independent_guard_preserved": True})


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("role", choices=["arm", "guard", "submit-worker", "submit", "service"])
    parser.add_argument("--registration", type=Path, required=True)
    parser.add_argument("--operation", choices=["queues", "file", "job", "discover", "cancel"])
    parser.add_argument("--object-id")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    parser.add_argument("--owned-runtime", type=Path, action="append", default=[])
    parser.add_argument("--slot5-runtime", type=Path)
    args = parser.parse_args()
    # The worker owns a bounded child, not a service client. The actual submit
    # child performs its independent full proof before any external operation.
    runtime = load_runtime(args.registration, verify=args.role not in {"service", "submit-worker"})
    if args.role == "service":
        result = service_operation(runtime, args.operation, args.object_id)
    elif args.role == "arm":
        result = runtime.arm()
    elif args.role == "guard":
        result = guard(runtime)
    elif args.role == "submit-worker":
        result = submit_worker(runtime, execute=args.execute, approve_billable=args.approve_billable,
            owned_runtime_paths=args.owned_runtime, slot5_runtime_path=args.slot5_runtime)
    else:
        owned = {}
        for path in args.owned_runtime:
            peer = load_runtime(path, root=runtime.root,
                                verify_registration=runtime.verify_registration)
            alias = peer.reg["resource_alias"]
            _require(alias not in owned, "Duplicate owned runtime resource")
            owned[alias] = peer.owned_job_contract()
        terminal = (load_runtime(args.slot5_runtime, root=runtime.root,
                    verify_registration=runtime.verify_registration).owned_job_contract()
                    if args.slot5_runtime is not None else None)
        result = submit(runtime, execute=args.execute, approve_billable=args.approve_billable,
                        owned_jobs=owned, slot5_terminal=terminal)
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    if args.role == "submit-worker":
        raise SystemExit(result["exit_code"])


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # Never print SDK exceptions, configuration, headers or credentials.
        print(json.dumps(_error_fields(error)), file=sys.stderr)
        raise SystemExit(1)
