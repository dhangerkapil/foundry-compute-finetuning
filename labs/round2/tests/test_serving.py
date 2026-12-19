"""Temporary serving tests use a fake ARM service and local receipt fixtures."""
from contextlib import contextmanager, nullcontext
from copy import deepcopy
from datetime import UTC, datetime
import json
import subprocess
import threading
from types import SimpleNamespace
from urllib.parse import urlsplit

import pytest

from fsi_ft import deploy
from labs.round2 import serving as s


class Arm:
    def __init__(self, world):
        self.world, self.resources, self.calls = world, {}, []
        self.put_behavior = "ok"
        self.last_body = None

    def resource(self, name, body):
        return {"id": deploy.account_path(self.world.settings) + "/deployments/" + name,
                "name": name, **deepcopy(body),
                "systemData": {"createdAt": datetime.fromtimestamp(self.world.clock[0], UTC).isoformat()},
                "properties": {**body["properties"], "provisioningState": "Succeeded"}}

    def __call__(self, command, **kwargs):
        method = command[command.index("--method") + 1]
        name = urlsplit(command[command.index("--url") + 1]).path.rsplit("/", 1)[-1]
        self.calls.append((method, name))
        if method == "GET":
            if name in self.resources:
                return subprocess.CompletedProcess(command, 0, json.dumps(self.resources[name]), "")
            return subprocess.CompletedProcess(command, 1, "", '{"error":{"code":"DeploymentNotFound"}}')
        if method == "PUT":
            from pathlib import Path
            body = s.read(Path(command[command.index("--body") + 1][1:]))
            self.last_body = deepcopy(body)
            # These receipts must predate the outbound create, not follow it.
            cid = "a-extract-e1-lr03"
            local, public = s.paths(cid)
            assert (public / "intent.json").exists()
            assert s.read(local / "state.json")["put_dispatched"] is True
            assert name in (s.run.ROOT / "evidence/RESOURCES.md").read_text()
            if self.put_behavior != "timeout_absent":
                self.resources[name] = self.resource(name, body)
            if self.put_behavior.startswith("timeout"):
                raise TimeoutError("synthetic uncertain PUT")
            return subprocess.CompletedProcess(command, 0, json.dumps(self.resources[name]), "")
        if method == "DELETE":
            self.resources.pop(name, None)
            return subprocess.CompletedProcess(command, 0, "{}", "")
        raise AssertionError(method)


@pytest.fixture
def world(tmp_path, monkeypatch):
    # A time.time() float can round forward when serialized to microseconds,
    # making the frozen guard appear newer than the clock. Use exact seconds,
    # matching the watcher's actual stamp(timespec="seconds") representation.
    clock = [datetime(2026, 12, 11, 18, tzinfo=UTC).timestamp()]
    monkeypatch.setattr(s.time, "time", lambda: clock[0])
    monkeypatch.setattr(s, "enabled", lambda: None)
    monkeypatch.setattr(s, "resource_lock", lambda: nullcontext())
    monkeypatch.setattr(s.run, "ROOT", tmp_path)
    monkeypatch.setattr(s.run, "PUBLIC", tmp_path / "evidence/round2")
    monkeypatch.setattr(s.run, "LOCAL", tmp_path / "outputs/round2")
    spec = {"task": "T78", "model": "gpt-oss-20b", "learning_rate_multiplier": .3}
    monkeypatch.setattr(s.run, "recipe", lambda: deepcopy(spec))
    s.save(s.run.PUBLIC / "recipe.json", spec)
    recipe_sha = s.hash_file(s.run.PUBLIC / "recipe.json")
    settings = SimpleNamespace(account_resource_id="fixture-account-resource",
        subscription_id="fixture-subscription", resource_group="fixture-rg", account_name="fixture-account",
        arm_api_version="2025-06-01", azure_config_dir="", tenant_id="fixture-tenant",
        project_endpoint="https://fixture-project.invalid", openai_endpoint="https://fixture-openai.invalid",
        project_name="fixture-project")
    cid = "a-extract-e1-lr03"
    submission = {"candidate_id": cid, "pack": "a-extract", "account_sha256": s.account_hash(settings),
        "recipe_sha256": recipe_sha, "hyperparameters": {"n_epochs": 1, "learning_rate_multiplier": .3},
        "training_file": "file-train", "validation_file": "file-val", "response": {"id": "ftjob-one", "model": "gpt-oss-20b-11"}}
    status = {"id": "ftjob-one", "status": "succeeded", "model": "gpt-oss-20b-11",
        "fine_tuned_model": "gpt-oss-20b.fixture-tuned", "training_file": "file-train", "validation_file": "file-val"}
    s.save(s.run.PUBLIC / "training" / cid / "submit.json", submission)
    s.save(s.run.PUBLIC / "training" / cid / "status.json", status)
    s.save(s.run.PUBLIC / "allowance.json", {"task": "T78", "recipe_sha256": recipe_sha, "hosting_usd": 35})
    s.save(s.run.LOCAL / "serving/guard.json", {"at": datetime.fromtimestamp(clock[0], UTC).isoformat(),
        "status": "running", "ready_for_admission": True, "recipe_sha256": recipe_sha,
        "account_sha256": s.account_hash(settings), "source_sha256": s.SOURCE_SHA256,
        "deadline_epoch": clock[0] + 4 * 3600})
    world = SimpleNamespace(settings=settings, clock=clock, cid=cid, recipe_sha=recipe_sha)
    world.arm = Arm(world)
    return world


def create(world):
    return s.create_or_reconcile(world.settings, "a-extract", 1, runner=world.arm)


def test_create_journals_and_registers_before_put_then_reuses_exact_incarnation(world):
    intent = create(world)
    again = create(world)
    assert again == intent
    assert sum(method == "PUT" for method, _ in world.arm.calls) == 1
    assert intent["delete_by_epoch"] == intent["requested_epoch"] + 7200
    remote = world.arm.resources[intent["name"]]
    assert remote["tags"]["workshop"] == "fsi-ft"
    assert remote["tags"][s.INTENT_TAG] == s.canonical_hash(intent)


@pytest.mark.parametrize("change", ["status", "model", "job", "account", "recipe", "returned_model", "admission_alias", "unapproved_version"])
def test_refuses_unproven_training_artifact_before_cloud_mutation(world, change):
    folder = s.run.PUBLIC / "training" / world.cid
    status, submit = s.read(folder / "status.json"), s.read(folder / "submit.json")
    if change == "status":
        status["status"] = "running"
    elif change == "model":
        status["fine_tuned_model"] = ""
    elif change == "job":
        status["id"] = "another-job"
    elif change == "account":
        submit["account_sha256"] = "another-account"
    elif change == "returned_model":
        status["model"] = "gpt-oss-120b"
    elif change == "admission_alias":
        submit["response"]["model"] = "gpt-oss-20b"
    elif change == "unapproved_version":
        submit["response"]["model"] = status["model"] = "gpt-oss-20b-12"
    else:
        submit["recipe_sha256"] = "another-recipe"
    s.save(folder / "status.json", status)
    s.save(folder / "submit.json", submit)
    with pytest.raises(ValueError):
        create(world)
    assert not world.arm.calls


def test_stale_guard_refuses_creation(world, monkeypatch):
    world.clock[0] += 91
    elapsed = [0.0]
    monkeypatch.setattr(s.time, "monotonic", lambda: elapsed[0])
    monkeypatch.setattr(s.time, "sleep", lambda seconds: elapsed.__setitem__(0, elapsed[0] + seconds))
    with pytest.raises(ValueError, match="watcher is stale"):
        create(world)
    assert elapsed[0] == 120
    assert not world.arm.calls
    local, public = s.paths(world.cid)
    assert not (s.run.PUBLIC / "serving/reservations.json").exists()
    assert not (public / "intent.json").exists()
    assert not (local / "state.json").exists()


def test_preintent_admission_waits_for_guard_cycle_before_reserve_or_put(world, monkeypatch):
    path = s.run.LOCAL / "serving/guard.json"
    guard = s.read(path)
    original_guard_deadline = guard["deadline_epoch"]
    guard["ready_for_admission"] = False
    s.save(path, guard)
    original_start, elapsed = world.clock[0], [0.0]
    monkeypatch.setattr(s.time, "monotonic", lambda: elapsed[0])
    def next_cycle(seconds):
        local, public = s.paths(world.cid)
        assert not world.arm.calls
        assert not (s.run.PUBLIC / "serving/reservations.json").exists()
        assert not (public / "intent.json").exists() and not (local / "state.json").exists()
        elapsed[0] += seconds
        world.clock[0] += seconds
        guard.update(ready_for_admission=True, at=datetime.fromtimestamp(world.clock[0], UTC).isoformat())
        s.save(path, guard)
    monkeypatch.setattr(s.time, "sleep", next_cycle)
    intent = create(world)
    assert elapsed[0] == 5
    assert intent["requested_epoch"] == original_start + 5
    assert intent["delete_by_epoch"] == intent["requested_epoch"] + s.LIFETIME_SECONDS
    assert s.read(path)["deadline_epoch"] == original_guard_deadline
    assert sum(method == "PUT" for method, _ in world.arm.calls) == 1


@pytest.mark.parametrize("age,remaining,accepted", [
    (0, 7500, True), (90, 7500, True),
    (-.001, 7500, False), (90.001, 7500, False), (0, 7499.999, False),
])
def test_guard_strict_clock_and_deadline_boundaries(world, age, remaining, accepted):
    path = s.run.LOCAL / "serving/guard.json"
    guard = s.read(path)
    guard["at"] = datetime.fromtimestamp(world.clock[0] - age, UTC).isoformat()
    guard["deadline_epoch"] = world.clock[0] + remaining
    s.save(path, guard)
    if accepted:
        s.check_guard(world.settings, world.recipe_sha)
    else:
        with pytest.raises(ValueError, match="watcher is stale"):
            s.check_guard(world.settings, world.recipe_sha)


def test_guard_wait_cannot_dispatch_put_after_intent_expiry(world, monkeypatch):
    def wait_past_expiry(*args):
        world.clock[0] += s.LIFETIME_SECONDS
    monkeypatch.setattr(s, "await_guard", wait_past_expiry)
    with pytest.raises(s.NeedsReconciliation, match="after expiry"):
        create(world)
    assert not any(method == "PUT" for method, _ in world.arm.calls)
    local, _ = s.paths(world.cid)
    assert s.read(local / "state.json")["put_dispatched"] is False


def test_insufficient_hosting_allowance_refuses_creation(world):
    path = s.run.PUBLIC / "allowance.json"
    value = s.read(path)
    value["hosting_usd"] = .1
    s.save(path, value)
    with pytest.raises(ValueError, match="allowance exhausted"):
        create(world)
    assert not world.arm.calls


def test_existing_same_name_is_not_adopted(world):
    name = "fsi-r2-a-extract-e1-78a1"
    world.arm.resources[name] = {"name": name}
    with pytest.raises(ValueError, match="already exists"):
        create(world)
    assert not any(method in {"PUT", "DELETE"} for method, _ in world.arm.calls)


def test_unknown_put_recovers_only_by_get_without_second_put(world):
    world.arm.put_behavior = "timeout_created"
    with pytest.raises(TimeoutError):
        create(world)
    world.arm.put_behavior = "ok"
    intent = create(world)
    assert intent["name"] in world.arm.resources
    assert sum(method == "PUT" for method, _ in world.arm.calls) == 1


def test_unknown_absent_put_never_reposts_and_late_owned_resource_is_deleted(world):
    world.arm.put_behavior = "timeout_absent"
    with pytest.raises(TimeoutError):
        create(world)
    with pytest.raises(s.NeedsReconciliation, match="GET-only"):
        create(world)
    pending = s.cleanup(world.settings, world.cid, force=True, runner=world.arm)
    assert pending["status"] == "put_unknown_absent"
    assert sum(method == "PUT" for method, _ in world.arm.calls) == 1
    world.clock[0] += 7201
    name = "fsi-r2-a-extract-e1-78a1"
    world.arm.resources[name] = world.arm.resource(name, world.arm.last_body)
    done = s.cleanup(world.settings, world.cid, runner=world.arm)
    assert done["status"] == "deleted" and not world.arm.resources


@pytest.mark.parametrize("change", ["tag", "model", "created_at", "intent_tag"])
def test_cleanup_refuses_foreign_or_recreated_incarnation(world, change):
    intent = create(world)
    value = world.arm.resources[intent["name"]]
    if change == "tag":
        value["tags"]["workshop"] = "other"
    elif change == "model":
        value["properties"]["model"]["name"] = "another-model"
    elif change == "intent_tag":
        value["tags"][s.INTENT_TAG] = "another-intent"
    else:
        value["systemData"]["createdAt"] = datetime.fromtimestamp(world.clock[0] + 1, UTC).isoformat()
    with pytest.raises(ValueError):
        s.cleanup(world.settings, world.cid, force=True, runner=world.arm)
    assert not any(method == "DELETE" for method, _ in world.arm.calls)


def test_expiry_enforces_cleanup_and_accounts_once(world):
    intent = create(world)
    before = s.cleanup(world.settings, world.cid, runner=world.arm)
    assert before["status"] == "ready" and world.arm.resources
    world.clock[0] += 7201
    after = s.cleanup(world.settings, world.cid, runner=world.arm)
    assert after["status"] == "deleted" and not world.arm.resources
    assert after["estimated_hosting_usd"] == pytest.approx(7201 / 3600 * .30)
    s.cleanup(world.settings, world.cid, force=True, runner=world.arm)
    assert (s.run.ROOT / "evidence/SPEND.md").read_text().count("<!-- T78 temporary serving") == 1
    with pytest.raises(s.NeedsReconciliation, match="never recreate"):
        create(world)


def install_validation_stub(world, monkeypatch, *, fail=False):
    calls = []
    def validate(args, **kwargs):
        calls.append(args)
        if fail:
            raise s.infer.PendingInferenceError("synthetic unresolved request")
        result = {"complete": True, "contract_sha256": args.key + "-contract",
                  "rows_sha256": args.key + "-rows", "summary": {"first_attempt_n": 200}}
        path = s.run.PUBLIC / args.pack / "validation" / (args.key + ".json")
        s.save(path, result)
        return result
    monkeypatch.setattr(s.infer, "run_validation", validate)
    return calls


def test_worker_runs_fixed_settings_then_cleans_up_and_resume_does_not_recreate(world, monkeypatch):
    calls = install_validation_stub(world, monkeypatch)
    result = s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm)
    assert result["status"] == "complete" and result["cleanup_status"] == "deleted"
    assert [a.reasoning_effort for a in calls] == ["medium", "high"]
    assert all(a.samples == 1 and a.max_cost_usd == 1 and a.max_completion_tokens == 8192 for a in calls)
    assert not world.arm.resources
    assert s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm) == result
    assert len(calls) == 2 and sum(method == "PUT" for method, _ in world.arm.calls) == 1


def test_pending_validation_stops_without_next_configuration_and_still_cleans_up(world, monkeypatch):
    calls = install_validation_stub(world, monkeypatch, fail=True)
    with pytest.raises(s.infer.PendingInferenceError):
        s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm)
    assert len(calls) == 1 and not world.arm.resources
    _, public = s.paths(world.cid)
    result = s.read(public / "validation.json")
    assert result["status"] == "needs_reconciliation" and result["cleanup_status"] == "deleted"


@pytest.mark.parametrize("remaining", [180, s.VALIDATION_CONFIGURATION_SECONDS - .001])
def test_validation_refuses_late_configuration_without_paid_capture_and_cleans_up(world, monkeypatch, remaining):
    intent = create(world)
    world.clock[0] = intent["delete_by_epoch"] - remaining
    # Provisioning has its own 180-second boundary. This test isolates the
    # paid-configuration admission after the original intent is reconciled.
    monkeypatch.setattr(s, "create_or_reconcile", lambda *args, **kwargs: intent)
    calls = install_validation_stub(world, monkeypatch)
    with pytest.raises(s.NeedsReconciliation, match="needs 40 minutes"):
        s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm)
    assert not calls and not world.arm.resources
    _, public = s.paths(world.cid)
    receipt = s.read(public / "validation.json")
    assert receipt["status"] == "needs_reconciliation" and receipt["cleanup_status"] == "deleted"
    assert receipt["configurations"] == {}
    assert s.read(public / "intent.json") == intent
    assert sum(method == "DELETE" for method, _ in world.arm.calls) == 1


def test_validation_accepts_exact_full_configuration_window(world, monkeypatch):
    intent = create(world)
    world.clock[0] = intent["delete_by_epoch"] - s.VALIDATION_CONFIGURATION_SECONDS
    calls = install_validation_stub(world, monkeypatch)
    result = s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm)
    assert result["status"] == "complete" and len(calls) == 2
    assert s.read(s.paths(world.cid)[1] / "intent.json") == intent


def test_validation_rechecks_full_window_before_second_configuration(world, monkeypatch):
    intent = create(world)
    calls = install_validation_stub(world, monkeypatch)
    validate = s.infer.run_validation
    def finish_near_expiry(args, **kwargs):
        result = validate(args, **kwargs)
        world.clock[0] = intent["delete_by_epoch"] - s.VALIDATION_CONFIGURATION_SECONDS + .001
        return result
    monkeypatch.setattr(s.infer, "run_validation", finish_near_expiry)
    with pytest.raises(s.NeedsReconciliation, match="needs 40 minutes"):
        s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm)
    assert [args.reasoning_effort for args in calls] == ["medium"]
    receipt = s.read(s.paths(world.cid)[1] / "validation.json")
    assert set(receipt["configurations"]) == {"medium"}
    assert receipt["cleanup_status"] == "deleted" and not world.arm.resources
    assert s.read(s.paths(world.cid)[1] / "intent.json") == intent


def test_completed_validation_receipt_hash_is_checked_on_resume(world, monkeypatch):
    install_validation_stub(world, monkeypatch)
    result = s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm)
    path = s.run.ROOT / result["configurations"]["medium"]["path"]
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="evidence changed"):
        s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm)


@pytest.mark.parametrize("hours", [60, 72])
def test_longer_watcher_window_keeps_each_deployment_lifetime_unchanged(world, hours):
    result = s.watch(world.settings, hours=hours, once=True)
    assert result["deadline_epoch"] == world.clock[0] + hours * 3600
    assert s.LIFETIME_SECONDS == 7200
    assert not world.arm.calls


def test_unchanged_watch_cycles_leave_all_evidence_bytes_and_mtimes_unchanged(world, monkeypatch):
    create(world)
    cleanup = s.cleanup
    monkeypatch.setattr(s, "cleanup", lambda settings, cid: cleanup(settings, cid, runner=world.arm))
    def evidence():
        return {p.relative_to(s.run.ROOT): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in (s.run.ROOT / "evidence").rglob("*") if p.is_file()}
    before = evidence()
    for _ in range(2):
        world.clock[0] += 20
        assert s.watch(world.settings, once=True)["ready_for_admission"] is True
        assert evidence() == before
    # A once-only watcher cannot claim cleanup while this fixture is active.
    assert s.read(s.run.LOCAL / "serving/guard.json")["status"] == "needs_reconciliation"


def test_repeated_unknown_absence_keeps_first_observation_without_public_churn(world):
    world.arm.put_behavior = "timeout_absent"
    with pytest.raises(TimeoutError):
        create(world)
    s.cleanup(world.settings, world.cid, force=True, runner=world.arm)
    path = s.paths(world.cid)[1] / "state.json"
    before = path.read_bytes(), path.stat().st_mtime_ns
    world.clock[0] += 20
    s.cleanup(world.settings, world.cid, force=True, runner=world.arm)
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before


@pytest.mark.parametrize("hours", [72.001, float("inf"), float("nan"), True])
def test_watcher_rejects_invalid_or_longer_than_72_hour_window(world, hours):
    with pytest.raises(ValueError, match="between 2.25 and 72 hours"):
        s.watch(world.settings, hours=hours, once=True)
    assert not world.arm.calls


def busy_lock_attempts(world, monkeypatch, busy):
    original = s.mutation_lock
    calls = []
    @contextmanager
    def contended(cid):
        calls.append(cid)
        if len(calls) in busy:
            raise s.ServingBusy("synthetic watcher holds candidate lock")
        with original(cid):
            yield
    monkeypatch.setattr(s, "mutation_lock", contended)
    monkeypatch.setattr(s.time, "sleep", lambda seconds: world.clock.__setitem__(0, world.clock[0] + seconds))
    return calls


def test_provisioning_waits_for_watcher_lock_without_repeating_put_or_extending_expiry(world, monkeypatch):
    calls = busy_lock_attempts(world, monkeypatch, {2, 3})
    started = world.clock[0]
    intent = create(world)
    assert len(calls) == 4 and world.clock[0] == started + 2
    assert intent["delete_by_epoch"] == started + s.LIFETIME_SECONDS
    assert sum(method == "PUT" for method, _ in world.arm.calls) == 1


@pytest.mark.parametrize("resume", [False, True])
def test_initial_lock_contention_waits_once_without_recreating_existing_intent(world, monkeypatch, resume):
    original = create(world) if resume else None
    calls = busy_lock_attempts(world, monkeypatch, {1, 2})
    started = world.clock[0]
    intent = create(world)
    assert len(calls) == 4 and world.clock[0] == started + 2
    assert sum(method == "PUT" for method, _ in world.arm.calls) == 1
    if resume:
        assert intent == original
    else:
        assert intent["delete_by_epoch"] == started + 2 + s.LIFETIME_SECONDS


def test_initial_reconciliation_wait_ends_before_original_expiry_margin(world, monkeypatch):
    intent = create(world)
    world.clock[0] = intent["delete_by_epoch"] - 181
    before = list(world.arm.calls)
    calls = busy_lock_attempts(world, monkeypatch, set(range(1, 100)))
    with pytest.raises(TimeoutError, match="bounded deadline"):
        create(world)
    assert len(calls) == 1 and world.clock[0] == intent["delete_by_epoch"] - 180
    assert world.arm.calls == before


def test_final_cleanup_waits_for_watcher_lock_and_deletes_once(world, monkeypatch):
    calls = busy_lock_attempts(world, monkeypatch, {3, 4})
    install_validation_stub(world, monkeypatch)
    started = world.clock[0]
    result = s.validate_candidate(world.settings, "a-extract", 1, runner=world.arm)
    assert len(calls) == 5 and world.clock[0] == started + 2
    assert result["status"] == "complete" and result["cleanup_status"] == "deleted"
    assert sum(method == "PUT" for method, _ in world.arm.calls) == 1
    assert sum(method == "DELETE" for method, _ in world.arm.calls) == 1
    assert s.read(s.paths(world.cid)[1] / "intent.json")["delete_by_epoch"] == started + s.LIFETIME_SECONDS


def test_lock_wait_stops_at_deadline_without_entering_body(world, monkeypatch):
    calls = busy_lock_attempts(world, monkeypatch, set(range(1, 100)))
    started = world.clock[0]
    with pytest.raises(TimeoutError, match="bounded deadline"):
        with s.wait_mutation_lock(world.cid, deadline=started + 2):
            pytest.fail("Busy lock was entered")
    assert len(calls) == 2 and world.clock[0] == started + 2
    assert not world.arm.calls


def test_lock_wait_does_not_retry_body_errors_even_when_named_serving_busy(world, monkeypatch):
    calls = busy_lock_attempts(world, monkeypatch, set())
    started = world.clock[0]
    with pytest.raises(s.ServingBusy, match="operation failed"):
        with s.wait_mutation_lock(world.cid, deadline=started + 60):
            raise s.ServingBusy("operation failed after acquisition")
    assert len(calls) == 1 and world.clock[0] == started


def test_cleanup_lock_wait_stops_at_original_expiry(world, monkeypatch):
    intent = create(world)
    world.clock[0] = intent["delete_by_epoch"] - 2
    calls = busy_lock_attempts(world, monkeypatch, set(range(1, 100)))
    with pytest.raises(TimeoutError, match="bounded deadline"):
        s.cleanup(world.settings, world.cid, force=True, runner=world.arm, wait_for_lock=True)
    assert len(calls) == 2 and world.clock[0] == intent["delete_by_epoch"]
    assert not any(method == "DELETE" for method, _ in world.arm.calls)


def test_final_cleanup_does_not_retry_uncertain_delete(world, monkeypatch):
    install_validation_stub(world, monkeypatch)
    deletes = []
    def uncertain_delete(command, **kwargs):
        method = command[command.index("--method") + 1]
        if method == "DELETE":
            deletes.append(command)
            raise TimeoutError("synthetic uncertain DELETE")
        return world.arm(command, **kwargs)
    result = s.validate_candidate(world.settings, "a-extract", 1, runner=uncertain_delete)
    assert len(deletes) == 1
    assert result["status"] == "needs_reconciliation"
    assert result["cleanup_error"]["type"] == "TimeoutError"


@pytest.mark.parametrize("operation", ["create", "cleanup"])
def test_real_os_lock_contention_waits_then_performs_exactly_one_mutation(world, monkeypatch, operation):
    original = create(world) if operation == "cleanup" else None
    world.arm.calls.clear()
    acquired, release = threading.Event(), threading.Event()
    holder_errors, waits = [], []

    def hold_real_lock():
        try:
            with s.run.lock("serving-" + world.cid):
                acquired.set()
                if not release.wait(5):
                    raise TimeoutError("Test did not release the real candidate lock")
        except BaseException as exc:
            holder_errors.append(exc)

    holder = threading.Thread(target=hold_real_lock, daemon=True)
    holder.start()
    try:
        assert acquired.wait(2), holder_errors

        def release_after_failed_acquisition(seconds):
            # This hook is reached only when the actual OS lock raises and
            # mutation_lock converts that failure to ServingBusy. No lock
            # function is mocked, and no mutation body has been entered.
            waits.append(seconds)
            assert not world.arm.calls
            release.set()
            holder.join(2)
            assert not holder.is_alive() and not holder_errors
            world.clock[0] += seconds

        monkeypatch.setattr(s.time, "sleep", release_after_failed_acquisition)
        if operation == "create":
            intent = create(world)
            assert intent["name"] in world.arm.resources
        else:
            result = s.cleanup(world.settings, world.cid, force=True, runner=world.arm, wait_for_lock=True)
            assert result["status"] == "deleted" and not world.arm.resources
            assert s.read(s.paths(world.cid)[1] / "intent.json") == original
        assert waits == [1.0]
        mutations = [method for method, _ in world.arm.calls if method in {"PUT", "DELETE"}]
        assert mutations == ["PUT" if operation == "create" else "DELETE"]
    finally:
        release.set()
        holder.join(2)
    assert not holder.is_alive() and not holder_errors
