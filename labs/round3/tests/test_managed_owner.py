"""Bounded owner wrapper fixtures; no Azure calls or real training resources."""
from contextlib import nullcontext
from copy import deepcopy
import hashlib
import json

import pytest

from labs.round3 import managed_owner as owner
from labs.round3.tests.test_managed_transport import world  # noqa: F401

REAL_GUARD_READY = owner.guard_ready
REAL_RUN_BOUNDED = owner.managed.run_bounded


def workload(name="fsi-lab03-base-fixture"):
    return {"schema_version": 1, "task": "T83", "kind": "round3-managed-workload", "name": name,
        "request_count": 400, "concurrency": 1, "estimated_seconds_per_request": 10,
        "lifetime_seconds": 7200, "provisioning_seconds": 900, "cleanup_seconds": 300,
        "forecast_basis": "Fixture timing only; not measured live",
        "template": owner.managed.TEMPLATE_PREFIX + "versions/1"}


def test_workload_forecast_includes_lifecycle_and_response_headroom():
    result = owner.forecast(workload())
    assert result["required_seconds"] == 6000
    assert result["available_seconds"] == 7200 and result["fits"]


def test_real_owner_lock_contends_at_os_lock_and_releases_for_the_next_owner(tmp_path, monkeypatch):
    path = tmp_path / "owner.lock"
    attempts = []
    real_locking = owner.locking

    def observed(handle, release=False):
        attempts.append(release)
        return real_locking(handle, release=release)

    monkeypatch.setattr(owner, "locking", observed)
    assert not owner.transport.owner_alive(path)
    with owner.owner_lock(path):
        assert owner.transport.owner_alive(path)
        with pytest.raises(OSError):
            with owner.owner_lock(path):
                pytest.fail("A second owner acquired an already held OS lock")
        # On Windows a sentinel read would fail before the second OS-lock
        # attempt. Exercise the real competing-owner admission boundary.
        assert attempts == [False, False]
        assert owner.transport.owner_alive(path)
    assert not owner.transport.owner_alive(path)
    with owner.owner_lock(path):
        assert owner.transport.owner_alive(path)
    assert attempts == [False, False, True, False, True]


@pytest.mark.parametrize("change", [{"request_count": 800}, {"lifetime_seconds": 14400},
    {"estimated_seconds_per_request": float("nan")}, {"cleanup_seconds": 0},
    {"provisioning_seconds": 0}, {"concurrency": 0}, {"name": "borrowed-host"},
    {"forecast_basis": ""}, {"concurrency": 4}])
def test_invalid_or_overlong_workload_cannot_create_host(change):
    with pytest.raises(ValueError): owner.forecast({**workload(), **change})


def test_workload_requires_its_committed_hash(tmp_path, monkeypatch):
    value = workload()
    raw = json.dumps(value).encode()
    reference = {"path": "evidence/round3/managed/fixture/workload.json",
                 "sha256": hashlib.sha256(raw).hexdigest()}
    monkeypatch.setattr(owner, "_committed", lambda root, path: raw)
    assert owner.load_workload(reference, root=tmp_path) == value
    with pytest.raises(ValueError):
        owner.load_workload({**reference, "sha256": "0" * 64}, root=tmp_path)


@pytest.fixture
def runner(world, monkeypatch):
    w = world
    for field in ("resource_group", "account_name", "project_name", "project_endpoint"):
        setattr(w.settings, field, "fixture-" + field)
    (w.root / w.reference["path"]).unlink()
    value = workload(w.name)
    reference = w.write(f"evidence/round3/managed/{w.name}/workload.json", value)
    w.receipt["maximum_estimated_usd"] = 7.90
    w.write(w.local, w.receipt)
    for name in owner.SOURCES:
        path = w.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture source " + name)
    (w.root / "evidence/SPEND.md").write_bytes(b"# Fixture\r\n")
    monkeypatch.setattr(owner, "ROOT", w.root)
    monkeypatch.setattr(owner, "enabled", lambda root: None)
    monkeypatch.setattr(owner, "_committed", lambda root, name: (root / name).read_bytes())
    monkeypatch.setattr(owner, "resource_lock", lambda *a, **kw: nullcontext())
    monkeypatch.setattr(owner, "owner_lock", lambda path: nullcontext())
    monkeypatch.setattr(owner, "guard_ready", lambda *a, **k: None)
    monkeypatch.setattr(owner.managed, "prepare_receipt", lambda *a, **k: deepcopy(w.receipt))
    validate = owner.transport.validate_receipt
    monkeypatch.setattr(owner.transport, "validate_receipt", lambda *a, **k: validate(*a, **k, now=w.now))
    calls = []
    class Arm:
        def __init__(self, settings): calls.append(("construct", settings))
        def close(self): calls.append(("close",))
    def bounded(arm, path, registry, *, lifetime_seconds, template, sleep):
        assert owner.managed.NAME == w.name and owner.managed.OWNER_TASK == "T83"
        assert lifetime_seconds == 7200 and template == value["template"]
        try:
            calls.append(("run",))
            sleep(0)
        finally:
            final = {**json.loads(path.read_bytes()), "status": "deleted"}
            w.write(path.relative_to(w.root).as_posix(), final)
        return final
    monkeypatch.setattr(owner.managed, "run_bounded", bounded)
    w.reference, w.arm, w.calls = reference, Arm, calls
    return w


def test_owner_publishes_ready_and_terminal_with_same_deadline_and_restores_globals(runner):
    w = runner
    before = owner.managed.NAME, owner.managed.OWNER_TASK, owner.managed.MAX_ACCELERATORS, owner.managed.PUBLIC_RECEIPT
    result = owner.run(w.settings, w.reference, root=w.root, sleep=lambda seconds: None, arm_factory=w.arm)
    assert result["status"] == "deleted"
    assert (owner.managed.NAME, owner.managed.OWNER_TASK, owner.managed.MAX_ACCELERATORS, owner.managed.PUBLIC_RECEIPT) == before
    folder = w.root / "evidence/round3/managed" / w.name
    intent, ready, terminal = [json.loads((folder / name).read_bytes()) for name in ("intent.json", "ready.json", "terminal.json")]
    assert ready["delete_by"] == intent["delete_by"] == terminal["delete_by"] == w.receipt["delete_by"]
    assert w.calls[-1] == ("close",)
    assert (w.root / "evidence/SPEND.md").read_bytes().count(b"<!-- T83 managed-host") == 1


def test_owner_stop_propagates_to_existing_cleanup_and_restores_globals(runner, monkeypatch):
    w = runner
    before = owner.managed.NAME
    original = owner.managed.run_bounded
    def stopped(*args, **kwargs):
        w.write(w.local.replace("managed.json", "stop.json"), {})
        return original(*args, **kwargs)
    monkeypatch.setattr(owner.managed, "run_bounded", stopped)
    with pytest.raises(owner.StopRequested):
        owner.run(w.settings, w.reference, root=w.root, sleep=lambda seconds: None, arm_factory=w.arm)
    assert owner.managed.NAME == before and w.calls[-1] == ("close",)
    terminal = json.loads((w.root / "evidence/round3/managed" / w.name / "terminal.json").read_bytes())
    assert terminal["status"] == "deleted"


def test_changed_frozen_owner_source_stops_before_ready_snapshot(runner, monkeypatch):
    w = runner
    original = owner.managed.run_bounded
    def changed(*args, **kwargs):
        (w.root / owner.SOURCES[0]).write_text("changed fixture source")
        return original(*args, **kwargs)
    monkeypatch.setattr(owner.managed, "run_bounded", changed)
    with pytest.raises(owner.StopRequested):
        owner.run(w.settings, w.reference, root=w.root, sleep=lambda seconds: None, arm_factory=w.arm)
    assert not (w.root / "evidence/round3/managed" / w.name / "ready.json").exists()


def test_guarded_arm_checks_guard_at_put_boundary_only(monkeypatch, tmp_path):
    calls = []
    class Arm:
        def request(self, method, **kwargs): calls.append(method); return {"ok": True}
    adapter = owner.GuardedArm(Arm(), {"name": "fsi-lab03-fixture"}, tmp_path)
    def absent(*a, **k): raise ValueError("guard absent")
    monkeypatch.setattr(owner, "guard_ready", absent)
    with pytest.raises(ValueError, match="guard absent"): adapter.request("PUT", body={})
    assert calls == []
    assert adapter.request("GET") == {"ok": True}
    assert adapter.request("DELETE") == {"ok": True}
    assert calls == ["GET", "DELETE"]


def test_guard_ready_requires_lock_exact_intent_and_fresh_heartbeat(runner, monkeypatch):
    w = runner
    # Use the real gate, which the owner-wrapper fixture otherwise isolates.
    intent = owner.prepare(w.settings, w.reference, root=w.root)
    local = w.root / "outputs/round3/managed" / w.name
    value = {"task": "T83", "status": "guarding", "delete_by": intent["delete_by"],
        "intent_sha256": owner.hash_file(w.root / "evidence/round3/managed" / w.name / "intent.json"),
        "heartbeat_epoch": w.now.timestamp()}
    w.write((local / "guard-state.json").relative_to(w.root).as_posix(), value)
    monkeypatch.setattr(owner.transport, "owner_alive", lambda path: True)
    REAL_GUARD_READY(intent, root=w.root, now=w.now.timestamp())
    with pytest.raises(ValueError): REAL_GUARD_READY(intent, root=w.root, now=w.now.timestamp() + 91)
    monkeypatch.setattr(owner.transport, "owner_alive", lambda path: False)
    with pytest.raises(ValueError): REAL_GUARD_READY(intent, root=w.root, now=w.now.timestamp())


def test_independent_guard_cleans_after_owner_loss_without_any_put(runner, monkeypatch):
    w = runner
    intent = owner.prepare(w.settings, w.reference, root=w.root)
    monkeypatch.setattr(owner.time, "time", lambda: w.now.timestamp())
    monkeypatch.setattr(owner.transport, "owner_alive", lambda path: False)
    cleaned = []
    def delete(arm, path, registry, **kwargs):
        value = json.loads(path.read_bytes())
        cleaned.append((value["name"], value["delete_by"]))
        value["status"] = "deleted"; owner.managed.write_receipt(path, value)
        return value
    monkeypatch.setattr(owner.managed, "delete_owned", delete)
    result = owner.guard(w.settings, w.reference, root=w.root, arm_factory=w.arm)
    assert result["status"] == "terminal"
    assert cleaned == [(w.name, intent["delete_by"])]
    assert (w.root / "outputs/round3/managed" / w.name / "stop.json").is_file()


@pytest.mark.parametrize("cause", ["expiry", "source_change"])
def test_guard_cleans_even_when_owner_lock_is_still_held(runner, monkeypatch, cause):
    w = runner
    intent = owner.prepare(w.settings, w.reference, root=w.root)
    deadline = owner.transport.instant(intent["delete_by"]).timestamp()
    now = deadline - 300 if cause == "expiry" else w.now.timestamp()
    monkeypatch.setattr(owner.time, "time", lambda: now)
    monkeypatch.setattr(owner.transport, "owner_alive", lambda path: True)
    if cause == "source_change": (w.root / owner.SOURCES[0]).write_text("changed pinned source")
    calls = []
    def delete(arm, path, registry, **kwargs):
        calls.append("DELETE_EXACT_OWNED")
        value = json.loads(path.read_bytes()); value["status"] = "deleted"
        owner.managed.write_receipt(path, value)
        return value
    monkeypatch.setattr(owner.managed, "delete_owned", delete)
    assert owner.guard(w.settings, w.reference, root=w.root, arm_factory=w.arm)["status"] == "terminal"
    assert calls == ["DELETE_EXACT_OWNED"]


def test_pending_capture_forecast_uses_actual_serial_dispatch_and_remaining_time(runner, monkeypatch):
    w = runner
    owner.prepare(w.settings, w.reference, root=w.root)
    current = json.loads((w.root / w.local).read_bytes())
    reference = w.write(f"evidence/round3/managed/{w.name}/ready.json", current)
    model = deepcopy(w.model)
    model["lifecycle"]["receipt_reference"] = reference
    model["identity"] = owner.transport.deployment_identity(w.settings, current)
    result = owner.capture_preflight(model, 400, root=w.root, now=w.now)
    assert result["required_seconds"] == 4800 and result["fits_remaining_window"]
    with pytest.raises(ValueError, match="serial dispatcher"):
        owner.capture_preflight(model, 400, root=w.root, now=w.now, dispatcher_concurrency=4)
    from datetime import timedelta
    with pytest.raises(ValueError, match="original hosting window"):
        owner.capture_preflight(model, 400, root=w.root, now=w.now + timedelta(minutes=10))


def test_owner_timeout_cannot_publish_absence_for_unobserved_put(runner, monkeypatch):
    w = runner
    w.receipt["status"] = "planned"
    for key in ("deployment", "create_requested_at", "accepted_at"):
        w.receipt.pop(key, None)
    w.write(w.local, w.receipt)
    monkeypatch.setattr(owner.managed, "run_bounded", REAL_RUN_BOUNDED)
    monkeypatch.setattr(owner.managed, "utcnow", lambda: w.now)
    marked, calls = [], []
    monkeypatch.setattr(owner.managed, "mark_deleted", lambda *args: marked.append(args))
    class Arm:
        def __init__(self, settings): self.settings = settings
        def get(self): calls.append("GET"); return None
        def request(self, method, **kwargs):
            calls.append(method)
            assert method == "PUT"
            raise TimeoutError("Service response lost after dispatch")
        def close(self): pass
    with pytest.raises(owner.CreationUnobserved):
        owner.run(w.settings, w.reference, root=w.root, sleep=lambda seconds: None, arm_factory=Arm)
    current = owner.managed.read_receipt(w.root / w.local)
    assert current["status"] == "cleanup_unconfirmed" and current["create_requested_at"]
    assert current["lifecycle_error_type"] == "TimeoutError"
    assert calls == ["GET", "PUT", "GET"] and not marked
    assert not (w.root / "evidence/round3/managed" / w.name / "terminal.json").exists()


def test_guard_reconciles_legacy_absence_then_deletes_late_exact_incarnation(runner, monkeypatch):
    w = runner
    intent = owner.prepare(w.settings, w.reference, root=w.root)
    live = deepcopy(w.receipt["deployment"])
    current = owner.managed.read_receipt(w.root / w.local)
    current.pop("deployment")
    current.update(status="already_absent", deleted_at=w.now.isoformat())
    w.write(w.local, current)
    clock, calls, marked = [w.now.timestamp()], [], []
    monkeypatch.setattr(owner.time, "time", lambda: clock[0])
    monkeypatch.setattr(owner.transport, "owner_alive", lambda path: False)
    monkeypatch.setattr(owner.managed, "mark_deleted", lambda *args: marked.append(args))
    observations = iter((None, live, None))
    class Arm:
        def __init__(self, settings): self.settings = settings
        def get(self): calls.append("GET"); return next(observations)
        def request(self, method, **kwargs): calls.append(method); assert method == "DELETE"; return {}
        def close(self): pass
    def pause(seconds):
        assert not (w.root / "evidence/round3/managed" / w.name / "terminal.json").exists()
        assert owner.managed.read_receipt(w.root / w.local)["status"] == "cleanup_unconfirmed"
        clock[0] += seconds
    result = owner.guard(w.settings, w.reference, root=w.root, sleep=pause, arm_factory=Arm)
    final = owner.managed.read_receipt(w.root / w.local)
    assert result["status"] == "terminal" and final["status"] == "deleted"
    assert final["delete_by"] == intent["delete_by"]
    assert final["t83_unconfirmed_absence"]["status"] == "already_absent"
    assert final["deployment"]["systemData"]["createdAt"] == live["systemData"]["createdAt"]
    assert calls == ["GET", "GET", "DELETE", "GET"]
    assert [call[1] for call in marked] == ["deleted"]


def test_unobserved_put_remains_unconfirmed_at_original_guard_horizon(runner, monkeypatch):
    w = runner
    intent = owner.prepare(w.settings, w.reference, root=w.root)
    current = owner.managed.read_receipt(w.root / w.local)
    current.pop("deployment")
    current["status"] = "cleanup_unconfirmed"
    w.write(w.local, current)
    end = owner.transport.instant(intent["delete_by"]).timestamp() + 600
    clock, calls = [end - 1], []
    monkeypatch.setattr(owner.time, "time", lambda: clock[0])
    monkeypatch.setattr(owner.transport, "owner_alive", lambda path: False)
    class Arm:
        def __init__(self, settings): self.settings = settings
        def get(self): calls.append("GET"); return None
        def request(self, method, **kwargs): pytest.fail("Unobserved create permits GET only")
        def close(self): pass
    def pause(seconds): clock[0] += seconds
    result = owner.guard(w.settings, w.reference, root=w.root, sleep=pause, arm_factory=Arm)
    assert result["status"] == "cleanup_unconfirmed" and result["error_type"] == "GuardWindowEnded"
    assert calls == ["GET"] and clock[0] == end
    assert owner.managed.read_receipt(w.root / w.local)["delete_by"] == intent["delete_by"]
    assert not (w.root / "evidence/round3/managed" / w.name / "terminal.json").exists()


@pytest.mark.parametrize("change", ["account", "model", "created_before_put"])
def test_late_creation_reconciliation_refuses_unowned_incarnation(runner, monkeypatch, change):
    w = runner
    owner.prepare(w.settings, w.reference, root=w.root)
    current = owner.managed.read_receipt(w.root / w.local)
    live = current.pop("deployment")
    current["status"] = "cleanup_unconfirmed"
    w.write(w.local, current)
    monkeypatch.setattr(owner.time, "time", lambda: w.now.timestamp())
    if change == "account": live["id"] = "another-account/managedComputeDeployments/" + w.name
    elif change == "model": live["properties"]["model"] = "another-model"
    else: live["systemData"]["createdAt"] = "2026-12-12T00:00:00+00:00"
    class Arm:
        settings = w.settings
        def get(self): return live
    with pytest.raises(ValueError): owner.ReconciledArm(Arm(), w.root / w.local).get()
    assert owner.unobserved_creation(owner.managed.read_receipt(w.root / w.local))
