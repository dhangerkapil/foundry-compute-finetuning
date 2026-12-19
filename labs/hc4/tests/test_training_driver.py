"""Offline integration of the prospective owner and durable guard boundaries.

The costly R1 verifier and cloud/AgentBus I/O are explicit fixtures. Tests do
not claim real service acceptance, detached-session survival or a live lease.
"""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

from labs.hc4 import training_driver as driver, training_journal as journal
from labs.hc4 import training_runtime as runtime, training_transport as transport
from labs.hc4.tests.test_training_runtime import work


def ready(work, monkeypatch):
    identity = {"pid": 54321, "started_at": work.now.isoformat()}
    monkeypatch.setattr(driver, "process_identity", lambda pid=None: identity)
    work.runner.arm()
    return work.runner.guard_ready(process_identity=identity)


@pytest.fixture
def submitting(work, monkeypatch):
    ready(work, monkeypatch)
    state = SimpleNamespace(work=work, started=False, calls=[], files={})
    class Continuation:
        def run(self, path, operation, **kwargs):
            assert path == work.folder / "registration.json"
            assert kwargs == {"root": work.root, "execute": True, "approve_billable": True}
            state.calls.append("ledger start")
            state.started = True
            return operation()
        def assert_started(self, path, *, root):
            assert state.started and root == work.root and path == work.runner.registration_path
            state.calls.append("ledger check")
    class Mutation:
        actual_transport = work.route
        def upload(self, request, raw, before_send):
            before_send()
            assert state.started
            state.calls.append("upload " + request["filename"])
            identifier = "file-" + request["filename"]
            response = {"id": identifier, "filename": request["filename"], "purpose": "fine-tune",
                        "bytes": len(raw), "created_at": work.now.timestamp()}
            state.files[identifier] = response, raw
            return response
        def create(self, request, before_send):
            before_send()
            assert state.started
            state.calls.append("create")
            response = deepcopy(request)
            response["trainingType"] = response.pop("extra_body")["trainingType"]
            response.update(id="ftjob-owned", created_at=work.now.timestamp(), status="queued",
                            estimated_finish=None, finished_at=None, seed=None)
            work.job = response
            return response
        def close(self):
            state.calls.append("close")
    class IO:
        def queues(self):
            state.calls.append("queues")
            return work.queues()
        def file(self, identifier):
            response, raw = state.files[identifier]
            state.calls.append("file GET")
            return {"method": "GET", "transport": work.route, "response": response,
                "response_sha256": journal.digest(response), "object_id": identifier,
                "observed_at": work.now.isoformat(), "download": {"method": "GET", "transport": work.route,
                    "object_id": identifier, "observed_at": work.now.isoformat(), "content": raw}}
    state.mutation, state.io, state.continuation = Mutation(), IO(), Continuation()
    state.kwargs = {"execute": True, "approve_billable": True, "io": state.io,
        "lease": SimpleNamespace(check=work.lease_check), "mutation_factory": lambda *a, **k: state.mutation,
        "continuation": state.continuation, "guard_check": work.guard_check}
    return state


def test_submit_binds_hc3_start_before_both_uploads_and_single_create(submitting):
    state, work = submitting, submitting.work
    result = driver.submit(work.runner, **state.kwargs)
    assert result == {"job_id": "ftjob-owned"}
    start = state.calls.index("ledger start")
    assert all(state.calls.index(call) > start for call in state.calls if call.startswith("upload ") or call == "create")
    assert state.calls.count("create") == 1
    assert state.calls.count("file GET") == 2
    assert state.calls.count("queues") == 2
    assert state.calls[-1] == "close"
    assert journal._read(work.folder / "journal/create_job/accepted.json")["object_id"] == "ftjob-owned"
    assert not (work.folder / "terminal.json").exists()


def test_second_submit_claim_cannot_replay_mutations(submitting):
    driver.submit(submitting.work.runner, **submitting.kwargs)
    calls = list(submitting.calls)
    with pytest.raises(FileExistsError):
        driver.submit(submitting.work.instance(), **submitting.kwargs)
    assert submitting.calls == calls


@pytest.mark.parametrize("flag", ["execute", "approve_billable"])
def test_billable_flag_refusal_precedes_driver_claim(submitting, flag):
    kwargs = {**submitting.kwargs, flag: False}
    with pytest.raises(Exception):
        driver.submit(submitting.work.runner, **kwargs)
    assert not (submitting.work.folder / "driver-submit-claim.json").exists()
    assert not submitting.calls


def test_failed_continuation_start_sends_nothing(submitting):
    def fail(*args, **kwargs):
        raise ValueError("Original ledger changed")
    submitting.continuation.run = fail
    with pytest.raises(ValueError, match="Original ledger changed"):
        driver.submit(submitting.work.runner, **submitting.kwargs)
    assert not submitting.files and "create" not in submitting.calls
    assert not (submitting.work.folder / "journal").exists()


def test_live_defaults_share_one_process_verifier(submitting, monkeypatch):
    from labs.hc4 import training_continuation, training_mutations
    state, work = submitting, submitting.work
    original_run = state.continuation.run
    observed = []
    def continuation_run(path, operation, *, verify_registration, **kwargs):
        observed.append(verify_registration)
        return original_run(path, operation, **kwargs)
    def make_mutations(path, *, verify_registration, **kwargs):
        observed.append(verify_registration)
        return state.mutation
    monkeypatch.setattr(training_continuation, "run", continuation_run)
    monkeypatch.setattr(training_continuation, "assert_started", state.continuation.assert_started)
    monkeypatch.setattr(training_mutations, "make_mutations", make_mutations)
    kwargs = {k: v for k, v in state.kwargs.items() if k not in {"continuation", "mutation_factory"}}
    assert driver.submit(work.runner, **kwargs) == {"job_id": "ftjob-owned"}
    assert observed == [work.runner.verify_registration, work.runner.verify_registration]


def test_parallel_guard_wait_keeps_original_deadline(work):
    work.runner.arm()
    arm_before = (work.folder / "armed.json").read_bytes()
    sleeps = []
    def advance(seconds):
        sleeps.append(seconds)
        work.advance(seconds)
        work.runner.guard_ready(process_identity={"pid": 4321, "started_at": work.now.isoformat()})
    ready = driver.wait_for_guard(work.runner, sleep=advance, now=lambda: work.now,
        check=lambda *_args, **_kwargs: True)
    assert ready["process"]["pid"] == 4321 and sleeps == [1]
    assert (work.folder / "armed.json").read_bytes() == arm_before
    assert not work.calls and not work.runner.journal.exists()


def test_parallel_guard_wait_expiry_sends_nothing(work):
    work.runner.arm()
    def expire(_seconds):
        work.advance(1200)
    with pytest.raises(ValueError, match="admission expired"):
        driver.wait_for_guard(work.runner, sleep=expire, now=lambda: work.now,
            check=lambda *_args, **_kwargs: False)
    assert not work.calls and not work.runner.journal.exists()


def test_parallel_guard_wait_disable_sends_nothing(work):
    work.runner.arm()
    work.enabled = False
    with pytest.raises(ValueError, match="disabled"):
        driver.wait_for_guard(work.runner, sleep=lambda _: pytest.fail("must not wait"))
    assert not work.calls and not work.runner.journal.exists()


def test_cli_peer_loads_share_the_submitting_process_verifier(monkeypatch, tmp_path):
    full_calls, checked = [], set()
    def verifier(path, *, root):
        if str(path) not in checked:
            full_calls.append(str(path))
            checked.add(str(path))
        return {"fixture": str(path)}
    def load(path, *, root=tmp_path, verify=True, verify_registration=None):
        if str(path) != "main":
            assert verify_registration is verifier
        current = verify_registration or verifier
        current(path, root=root)
        def owned():
            # Mirrors the authoritative peer contract's second verification.
            current(path, root=root)
            return {"registration_path": str(path)}
        return SimpleNamespace(root=root, reg={"resource_alias": "primary"},
            verify_registration=current, owned_job_contract=owned)
    monkeypatch.setattr(driver, "load_runtime", load)
    monkeypatch.setattr(driver, "submit", lambda runtime, **kwargs: {"status": "fixture"})
    monkeypatch.setattr(sys, "argv", ["training_driver", "submit", "--registration", "main",
        "--owned-runtime", "peer", "--slot5-runtime", "peer"])
    driver.main()
    assert full_calls == ["main", "peer"]


def test_lost_continuation_binding_fails_at_mutation_boundary(submitting):
    checks = 0
    original = submitting.continuation.assert_started
    def changed(*args, **kwargs):
        nonlocal checks
        checks += 1
        if checks >= 2:
            raise ValueError("Continuation start removed")
        return original(*args, **kwargs)
    submitting.continuation.assert_started = changed
    with pytest.raises(ValueError, match="start removed"):
        driver.submit(submitting.work.runner, **submitting.kwargs)
    assert not submitting.files and "create" not in submitting.calls


@pytest.mark.parametrize("boundary", ["guard", "lease"])
def test_continuation_drift_during_last_blocking_check_prevents_wire_send(submitting, boundary):
    state, calls = submitting, 0
    original = state.kwargs["guard_check"] if boundary == "guard" else state.kwargs["lease"].check
    def drift(*args):
        nonlocal calls
        result = original(*args)
        if state.started:
            calls += 1
            if calls == 2:
                state.started = False
        return result
    if boundary == "guard":
        state.kwargs["guard_check"] = drift
    else:
        state.kwargs["lease"].check = drift
    with pytest.raises(AssertionError):
        driver.submit(state.work.runner, **state.kwargs)
    assert (state.work.folder / "journal/upload_train/intent.json").exists()
    assert not (state.work.folder / "journal/upload_train/accepted.json").exists()
    assert not state.files and "create" not in state.calls


def test_final_local_check_cannot_rebase_expired_admission(work):
    work.authorize()
    def slow_final():
        work.advance(1201)
    with pytest.raises(ValueError, match="expired"):
        work.runner.upload("train", lambda *a: pytest.fail("Sent after expiry"),
                           final_local_check=slow_final, **work.checks)
    assert not (work.folder / "journal/upload_train/intent.json").exists()


def test_upload_failure_is_retained_without_validation_or_create(submitting):
    def timeout(*args):
        raise TimeoutError("Upload outcome unknown")
    submitting.mutation.upload = timeout
    with pytest.raises(TimeoutError):
        driver.submit(submitting.work.runner, **submitting.kwargs)
    folder = submitting.work.folder
    assert (folder / "journal/upload_train/intent.json").exists()
    assert (folder / "journal/upload_train/error.json").exists()
    assert not (folder / "journal/upload_validation").exists()
    assert "create" not in submitting.calls


def test_read_file_hash_mismatch_prevents_job_creation(submitting):
    original = submitting.io.file
    def changed(identifier):
        result = original(identifier)
        result["download"]["content"] += b"changed"
        return result
    submitting.io.file = changed
    with pytest.raises(ValueError):
        driver.submit(submitting.work.runner, **submitting.kwargs)
    assert not (submitting.work.folder / "journal/create_job").exists()


def test_os_identity_is_stable_for_current_process():
    first = driver.process_identity()
    assert first == driver.process_identity(os.getpid())
    assert first["pid"] == os.getpid()
    assert transport.timestamp(first["started_at"]) <= datetime.now(UTC)


def test_os_identity_refuses_an_exited_process_even_with_retained_handle():
    command, environment, _ = driver.r1_worker.owned_python_command([sys.executable, "-c", "pass"])
    child = subprocess.Popen(command, env=environment, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    child.wait(timeout=10)
    with pytest.raises((OSError, ProcessLookupError)):
        driver.process_identity(child.pid)


def test_os_lineage_binds_current_process_to_its_observed_parent():
    parent = driver.parent_pid(os.getpid())
    rows = driver.process_lineage(os.getpid(), parent)
    assert rows[0]["pid"] == os.getpid() and rows[0]["parent_pid"] == parent
    assert rows[-1]["pid"] == parent and len(rows) == 2


@pytest.mark.parametrize("defect", ["pid_reused", "stale", "foreign", "lease_lost", "missing"])
def test_guard_validation_requires_original_live_process_and_fresh_heartbeat(work, monkeypatch, defect):
    identity = {"pid": 54321, "started_at": work.now.isoformat()}
    ready_receipt = {"process": identity, "receipt_sha256": "a" * 64}
    body = {**work.runner.identity, "at": work.now.isoformat(), "process": identity,
            "guard_ready_sha256": "a" * 64, "status": "watching"}
    observed_identity = deepcopy(identity)
    if defect == "pid_reused":
        observed_identity["started_at"] = (work.now + timedelta(seconds=1)).isoformat()
    elif defect == "stale":
        body["at"] = (work.now - timedelta(seconds=61)).isoformat()
    elif defect == "foreign":
        body["registration_sha256"] = "b" * 64
    elif defect == "lease_lost":
        body["status"] = "lease_unavailable"
    if defect != "missing":
        driver._atomic(work.folder / "driver-guard-heartbeat.json", body)
    assert driver.check_guard(work.runner, ready_receipt, now=lambda: work.now,
                              identity=lambda pid: observed_identity) is False


def test_independent_guard_validation_accepts_bound_fresh_receipt(work):
    identity = {"pid": 54321, "started_at": work.now.isoformat()}
    ready_receipt = {"process": identity, "receipt_sha256": "a" * 64}
    driver._atomic(work.folder / "driver-guard-heartbeat.json", {**work.runner.identity,
        "at": work.now.isoformat(), "process": identity, "guard_ready_sha256": "a" * 64, "status": "watching"})
    assert driver.check_guard(work.runner, ready_receipt, now=lambda: work.now, identity=lambda pid: identity)


def test_bounded_service_timeout_retains_diagnosis_and_never_retries(work):
    calls = []
    def hung(command, **kwargs):
        calls.append(command)
        assert kwargs["timeout"] == 180 and kwargs["check"] is False
        raise subprocess.TimeoutExpired(command, 180)
    with pytest.raises(subprocess.TimeoutExpired):
        driver.ServiceIO(work.runner, invoke=hung).queues()
    assert len(calls) == 1
    errors = list((work.folder / "driver-service").glob("*/error.json"))
    assert len(errors) == 1 and journal._read(errors[0])["error_type"] == "TimeoutExpired"


def raw_response(value):
    return SimpleNamespace(http_response=SimpleNamespace(json=lambda **kwargs: deepcopy(value)))


def test_service_child_downloads_only_an_acknowledged_file_and_keeps_raw_bytes(work, monkeypatch):
    work.submitted()
    work.runner.reg["coordination_root"] = str(work.root)
    value = journal._read(work.folder / "journal/upload_train/accepted.json")["response"]
    calls = []
    def metadata(identifier):
        calls.append(("metadata", identifier))
        return raw_response(value)
    def content(identifier):
        calls.append(("content", identifier))
        return SimpleNamespace(read=lambda: work.raw["train"])
    client = SimpleNamespace(close=lambda: None, files=SimpleNamespace(
        with_raw_response=SimpleNamespace(retrieve=metadata), content=content))
    def make(alias, **kwargs):
        assert alias == "secondary" and not kwargs["cleanup"] and not kwargs["cleanup_reads"]
        return SimpleNamespace(client=client, resource=work.resources[alias])
    monkeypatch.setattr(transport, "make_transport", make)
    result = driver.service_operation(work.runner, "file", "file-train")
    assert result["response"] == value and result["transport"] == work.route
    assert driver.base64.b64decode(result["download"]["content_base64"]) == work.raw["train"]
    assert calls == [("metadata", "file-train"), ("content", "file-train")]
    with pytest.raises(ValueError, match="not acknowledged"):
        driver.service_operation(work.runner, "file", "file-unrelated")
    assert len(calls) == 2


def test_cancel_child_has_its_own_single_send_claim_before_parent_acknowledgment(work, monkeypatch):
    work.submitted(estimate=(work.now + timedelta(hours=50)).timestamp())
    work.runner.reg["coordination_root"] = str(work.root)
    hooks, sends = [], []
    def cancel(identifier):
        for hook in hooks:
            hook(SimpleNamespace())
        sends.append(identifier)
        work.job["status"] = "cancelling"
        return raw_response(work.job)
    client = SimpleNamespace(close=lambda: None, _client=SimpleNamespace(event_hooks={"request": hooks}),
        fine_tuning=SimpleNamespace(jobs=SimpleNamespace(with_raw_response=SimpleNamespace(cancel=cancel))))
    def make(alias, **kwargs):
        assert alias == "secondary" and kwargs["cleanup"] is True
        assert kwargs["cleanup_job_id"] == "ftjob-owned" and kwargs["cleanup_reads"] is False
        return SimpleNamespace(client=client, resource=work.resources[alias])
    monkeypatch.setattr(transport, "make_transport", make)
    def callback(request, before_send):
        before_send()
        first = driver.service_operation(work.runner, "cancel", request["job_id"])
        with pytest.raises(FileExistsError):
            driver.service_operation(work.runner, "cancel", request["job_id"])
        return first
    result = work.runner.guard_tick(read_job=work.read_job, cancel_job=callback)
    assert result["reason"] == "horizon_exceeded" and sends == ["ftjob-owned"]
    assert journal._read(work.folder / "driver-cancel-dispatch.json")["job_id"] == "ftjob-owned"
    with pytest.raises(ValueError, match="another job"):
        driver.service_operation(work.runner, "cancel", "ftjob-unrelated")
    assert sends == ["ftjob-owned"]


@pytest.fixture
def composite(work, monkeypatch):
    work.runner.arm()
    child = {"pid": 999, "started_at": work.now.isoformat()}
    parent = {"pid": 888, "started_at": (work.now - timedelta(seconds=2)).isoformat()}
    ready = work.runner.guard_ready(process_identity=child)
    work.runner.reg["coordination_root"] = str(work.root)
    monkeypatch.setenv("LOCALAPPDATA", str(work.root))
    launch = work.runner._write("driver-guard-launch.json", {"guard_job_id": "J999",
        "job_started_at": work.now.isoformat(), "job_timeout_minutes": 2880,
        "job_command": "fixed-guard-command", "job_cwd": str(work.root),
        "runner_process": parent, "guard_deadline": work.runner._arm()["ends_at"]})
    lineage = [{**child, "parent_pid": 888}, {**parent, "parent_pid": 777}]
    process = work.runner._write("driver-guard-process.json", {"launch_sha256": launch["receipt_sha256"],
        "guard_ready_sha256": ready["receipt_sha256"], "lineage": lineage})
    driver._atomic(work.folder / "driver-guard-heartbeat.json", {**work.runner.identity,
        "at": work.now.isoformat(), "process": child, "guard_ready_sha256": ready["receipt_sha256"],
        "guard_process_sha256": process["receipt_sha256"], "status": "watching"})
    name = "hc4-training-" + work.resources["secondary"]["account_sha256"]
    until = (work.now + timedelta(minutes=480)).astimezone().strftime("%Y-%m-%d %H:%M")
    purpose = "T90 reg=" + work.runner.reg["registration_sha256"] + " guard=J999"
    state = SimpleNamespace(work=work, calls=[], lineage=lineage, parent=parent, child=child,
        status={"resources": [name + ": held by codex until " + until + " for " + purpose]},
        job={"job_id": "J999", "task": "T90", "status": "running", "process_alive": True,
            "started": work.now.isoformat(), "timeout_minutes": 2880,
            "command": "fixed-guard-command", "cwd": str(work.root)})
    def invoke(command, **kwargs):
        assert kwargs["timeout"] == 30 and kwargs["cwd"] == str(work.root)
        state.calls.append(command[2])
        assert command[2] in {"bus_status", "job_status"}
        value = state.status if command[2] == "bus_status" else state.job
        return SimpleNamespace(returncode=0, stdout=json.dumps(value))
    state.lease = driver.AgentBusLease(work.runner, invoke=invoke, now=lambda: work.now,
        identity=lambda pid: state.parent if pid == 888 else state.child,
        lineage=lambda *args: state.lineage)
    return state


def test_q123_composite_is_read_only_and_interprets_local_lease_expiry(composite):
    state, work = composite, composite.work
    result = state.lease.check(work.resources["secondary"], work.runner.reg)
    assert transport.timestamp(result["valid_until"]) == work.now + timedelta(minutes=480)
    assert state.calls == ["bus_status", "job_status"]
    assert "no exact lease-session claim" in result["basis"]
    assert "pid" not in state.job  # The observed AgentBus API omits this field.
    assert not hasattr(state.lease, "renew") and not hasattr(state.lease, "release")


@pytest.mark.parametrize("failure", ["wrong_agent", "wrong_registration", "wrong_job", "expired", "truncated",
    "duplicate", "job_lost", "process_dead", "command_changed", "pid_reused", "wrong_ancestry", "stale_heartbeat"])
def test_q123_composite_refuses_missing_or_changed_authority(composite, failure):
    state, work = composite, composite.work
    if failure == "wrong_agent":
        state.status["resources"][0] = state.status["resources"][0].replace("held by codex", "held by claude")
    elif failure == "wrong_registration":
        state.status["resources"][0] = state.status["resources"][0].replace(work.runner.reg["registration_sha256"], "f" * 64)
    elif failure == "wrong_job":
        state.status["resources"][0] = state.status["resources"][0].replace("guard=J999", "guard=J998")
    elif failure == "expired":
        state.status["resources"][0] = state.status["resources"][0].replace(
            (work.now + timedelta(minutes=480)).astimezone().strftime("%Y-%m-%d %H:%M"),
            work.now.astimezone().strftime("%Y-%m-%d %H:%M"))
    elif failure == "truncated":
        state.status["resources"][0] = state.status["resources"][0][:-4] + "…"
    elif failure == "duplicate":
        state.status["resources"] *= 2
    elif failure == "job_lost":
        state.job["status"] = "lost"
    elif failure == "process_dead":
        state.job["process_alive"] = False
    elif failure == "command_changed":
        state.job["command"] += "changed"
    elif failure == "pid_reused":
        state.parent = {**state.parent, "started_at": work.now.isoformat()}
    elif failure == "wrong_ancestry":
        state.lineage = [{**state.lineage[0], "parent_pid": 887}, state.lineage[1]]
    elif failure == "stale_heartbeat":
        work.advance(61)
    with pytest.raises(ValueError):
        state.lease.check(work.resources["secondary"], work.runner.reg)


def guard_binding(work, monkeypatch):
    child = {"pid": 999, "started_at": work.now.isoformat()}
    parent = {"pid": 888, "started_at": work.now.isoformat()}
    monkeypatch.setattr(driver, "process_identity", lambda pid=None: child)
    monkeypatch.setattr(driver, "guard_launch", lambda runtime: {"runner_process": parent, "receipt_sha256": "f" * 64})
    monkeypatch.setattr(driver, "process_lineage", lambda *args: [{**child, "parent_pid": 888}, {**parent, "parent_pid": 777}])


def test_disable_cancels_only_owned_job_once_and_survives_reenable(work):
    work.submitted()
    work.enabled = False
    result = work.runner.guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert result["reason"] == "coordinator_disabled"
    receipt = (work.folder / "coordinator-disabled.json").read_bytes()
    work.enabled = True
    result = work.instance().guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert result["state"] == "awaiting_terminal"
    assert work.calls.count(("cancel",)) == 1
    assert (work.folder / "coordinator-disabled.json").read_bytes() == receipt
    work.job.update(status="cancelled", finished_at=work.now.timestamp())
    terminal = work.instance().guard_tick(read_job=work.read_job)
    assert terminal["reason"] == "coordinator_disabled" and terminal["no_adapter"]
    assert work.instance().guard_tick() == terminal


@pytest.mark.parametrize("trigger", ["estimate", "fixed_time", "disabled", "recipe"])
def test_known_stop_cancels_without_waiting_for_any_get(work, trigger):
    work.submitted(estimate=(work.now + timedelta(hours=50)).timestamp() if trigger == "estimate" else None,
                   normalize=trigger == "recipe")
    if trigger == "fixed_time":
        work.advance(runtime.POLICY["lifetime_seconds"] - runtime.POLICY["cancel_reserve_seconds"])
    if trigger == "disabled":
        work.enabled = False
    result = work.runner.guard_tick(read_job=lambda *a: pytest.fail("Known cancellation waited for GET"),
                                    cancel_job=work.cancel)
    assert result["state"] == "cancellation_requested" and work.calls.count(("cancel",)) == 1


def test_observed_disable_permanently_closes_existing_upload_admission(work):
    work.authorize()
    work.enabled = False
    work.runner.guard_tick()
    work.enabled = True
    with pytest.raises(ValueError, match="retired"):
        work.upload("train")
    assert not work.calls


def test_guard_performs_no_lease_operation_before_known_job_cancellation(work, monkeypatch):
    work.submitted(estimate=(work.now + timedelta(hours=50)).timestamp())
    # The driver starts in its own process after the runtime fixture's old
    # guard-ready marker; remove only that fixture marker before this test.
    (work.folder / "guard-ready.json").unlink()
    guard_binding(work, monkeypatch)
    monkeypatch.setattr(driver, "AgentBusLease", lambda *a, **k: pytest.fail("Guard touched the owner lease"))
    io = SimpleNamespace(read_job=work.read_job, cancel=work.cancel, discover=lambda req: pytest.fail("Known job discovery"))
    result = driver.guard(work.runner, io=io, now=lambda: work.now, max_ticks=1)
    assert result["reason"] == "horizon_exceeded" and work.calls.count(("cancel",)) == 1
    heartbeat = journal._read(work.folder / "driver-guard-heartbeat.json")
    assert heartbeat["status"] == "watching"
    assert not list((work.folder / "driver-errors").glob("*.json"))


def test_heartbeat_replacement_retries_only_a_bounded_local_sharing_failure(tmp_path, monkeypatch):
    original, calls, sleeps = driver.os.replace, [], []
    def sharing(source, target):
        calls.append((source, target))
        if len(calls) < 5:
            raise PermissionError("Temporary sharing violation")
        return original(source, target)
    monkeypatch.setattr(driver.os, "replace", sharing)
    path = tmp_path / "heartbeat.json"
    driver._atomic(path, {"status": "watching"}, sleep=sleeps.append)
    assert len(calls) == 5 and sleeps == pytest.approx([0.05, 0.1, 0.15, 0.2])
    assert journal._read(path)["status"] == "watching"
    assert not list(tmp_path.glob("*.tmp"))


def test_diagnostic_keeps_os_codes_without_exception_text_or_filename(work):
    error = PermissionError(13, "private error text", "private-file")
    error.winerror = 32
    driver._diagnostic(work.runner, "guard_heartbeat", error, now=lambda: work.now)
    path = next((work.folder / "driver-errors").glob("*.json"))
    value = journal._read(path)
    assert value["errno"] == 13 and value["winerror"] == 32
    assert value["error_type"] == "PermissionError" and value["operation"] == "guard_heartbeat"
    assert "private error text" not in path.read_text() and "private-file" not in path.read_text()


@pytest.mark.parametrize("log_failure", [False, True])
def test_heartbeat_and_diagnostic_write_failures_do_not_strand_known_job(work, monkeypatch, log_failure):
    work.submitted(estimate=(work.now + timedelta(hours=50)).timestamp())
    (work.folder / "guard-ready.json").unlink()
    guard_binding(work, monkeypatch)
    def heartbeat_failure(*args, **kwargs):
        raise PermissionError("Heartbeat sharing error")
    monkeypatch.setattr(driver, "_atomic", heartbeat_failure)
    if log_failure:
        original = work.runner._write
        def write(name, value):
            if name.startswith("driver-errors/"):
                raise PermissionError("Diagnostic unavailable")
            return original(name, value)
        monkeypatch.setattr(work.runner, "_write", write)
    io = SimpleNamespace(read_job=work.read_job, cancel=work.cancel, discover=lambda req: pytest.fail("Known job discovery"))
    result = driver.guard(work.runner, io=io, now=lambda: work.now, max_ticks=1)
    assert result["state"] == "cancellation_requested" and work.calls.count(("cancel",)) == 1
    assert not (work.folder / "driver-guard-heartbeat.json").exists()


def test_guard_leaves_lease_release_to_owner_after_verified_terminal_cleanup(work, monkeypatch):
    work.submitted()
    (work.folder / "guard-ready.json").unlink()
    work.job.update(status="succeeded", finished_at=work.now.timestamp())
    guard_binding(work, monkeypatch)
    monkeypatch.setattr(driver, "AgentBusLease", lambda *a, **k: pytest.fail("Guard released the owner lease"))
    io = SimpleNamespace(read_job=work.read_job, cancel=work.cancel, discover=lambda req: pytest.fail("Known job discovery"))
    result = driver.guard(work.runner, io=io, now=lambda: work.now)
    assert result["reason"] == "succeeded" and result["adapter_selected"] is False
    receipt = journal._read(work.folder / "driver-guard-result.json")
    assert receipt["cleanup_confirmed"] is True and receipt["lease_released"] is False
    assert receipt["owner_lease_release_required"] is True


def test_submit_worker_terminates_only_its_owned_child_after_fixed_admission(work, monkeypatch):
    work.runner.arm()
    waited, terminated = [], []
    class Child:
        pid = 12345
        def wait(self, timeout=None):
            waited.append(timeout)
            raise subprocess.TimeoutExpired("fixture", timeout)
    monkeypatch.setattr(driver.r1_worker, "terminate_owned", lambda child: terminated.append(child.pid))
    result = driver.submit_worker(work.runner, execute=True, approve_billable=True,
        popen=lambda *a, **k: Child(), monotonic=lambda: work.tick, now=lambda: work.now)
    assert waited == [1200 + driver.CALL_SECONDS]
    assert terminated == [12345]
    assert result["exit_code"] == 124 and result["independent_guard_preserved"]
    assert work.runner._arm()["ends_at"] == (work.now + timedelta(minutes=1375)).isoformat()


def test_expired_worker_does_not_launch_or_write_claim(work):
    work.runner.arm()
    work.advance(1201)
    with pytest.raises(ValueError, match="expired"):
        driver.submit_worker(work.runner, execute=True, approve_billable=True,
            popen=lambda *a, **k: pytest.fail("Launched after admission"), now=lambda: work.now)
    assert not (work.folder / "driver-worker-claim.json").exists()
