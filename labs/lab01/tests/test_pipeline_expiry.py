"""Deadline enforcement and observer warnings with every external operation mocked."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from types import SimpleNamespace
import subprocess

import pytest

from labs.lab01 import pipeline


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def expiry_fixture(tmp_path, monkeypatch):
    # These lifecycle tests exercise build notices and lease release explicitly.
    # Customer mode without coordination has separate no-op coverage.
    (tmp_path / ".agents/coord").mkdir(parents=True)
    now = datetime(2026, 12, 11, 10, 0, tzinfo=UTC)
    clock = [now]
    cfg = SimpleNamespace(
        account_resource_id="fixture-account-id", openai_endpoint="https://fixture.test/",
        project_endpoint="https://fixture.test/api/projects/test", azure_config_dir=None,
        subscription_id="unit-test-subscription", tenant_id="unit-test-tenant",
        resource_group="unit-test-group", account_name="unit-test-account", project_name="unit-test-project")
    args = SimpleNamespace(
        baseline_receipt=tmp_path / "outputs/base.json", public_receipt=tmp_path / "evidence/base.json",
        journal=tmp_path / "outputs/pipeline.json", owner_task="T900", workflow_task="T901",
        baseline_already_started=True, reconcile_notice=[])
    receipt = {
        "name": "fsi-lab01-base-fixture", "account_sha256": pipeline.live.account_hash(cfg),
        "created_at": (now - timedelta(minutes=30)).isoformat(),
        "create_requested_at": (now - timedelta(minutes=31)).isoformat(),
        "accepted_at": (now - timedelta(minutes=30)).isoformat(),
        "request": {"sku": {"capacity": 1}}, "status": "ready", "max_accelerators": 1,
        "delete_by": (now + timedelta(minutes=10)).isoformat(), "updated_at": now.isoformat()}
    put(args.baseline_receipt, receipt)
    put(args.public_receipt, receipt)
    identity = pipeline.receipt_identity(receipt, receipt["name"])
    state = {"binding": {
        "identity": identity, "delete_by": receipt["delete_by"], "owner_task": args.owner_task,
        "workflow_task": args.workflow_task, "baseline_receipt": "outputs/base.json",
        "public_receipt": "evidence/base.json"}}
    controls = SimpleNamespace(delete_failures=0, fail_owner_notice=False, cross_deadline_on_notice=False)
    calls = []

    def external(command, **kwargs):
        if command[1:4] == ["-m", "labs.lab00.managed_base", "delete"]:
            calls.append({"operation": "delete", "command": command})
            if controls.delete_failures:
                controls.delete_failures -= 1
                raise subprocess.CalledProcessError(1, command, stderr="mock ARM cleanup unavailable")
            closed = {**pipeline.read(args.baseline_receipt), "status": "deleted",
                      "deleted_at": clock[0].isoformat(), "updated_at": clock[0].isoformat()}
            put(args.baseline_receipt, closed)
            put(args.public_receipt, closed)
        elif command[1:3] == ["tool", "post_notice"]:
            task = next(value.removeprefix("task_id=") for value in command if value.startswith("task_id="))
            message = next(value.removeprefix("text=") for value in command if value.startswith("text="))
            calls.append({"operation": "notice", "task": task, "message": message})
            if controls.cross_deadline_on_notice:
                clock[0] = pipeline.when(receipt["delete_by"]) + timedelta(seconds=1)
            if controls.fail_owner_notice and task == args.owner_task:
                raise subprocess.TimeoutExpired(command, 60)
        elif command[1:3] == ["tool", "release"]:
            calls.append({"operation": "release"})
        else:
            pytest.fail("Unexpected external operation: " + repr(command))
        return SimpleNamespace(stdout='{"ok":true}')

    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    monkeypatch.setattr(pipeline, "enabled", lambda: True)
    monkeypatch.setattr(pipeline, "utcnow", lambda: clock[0])
    monkeypatch.setattr(pipeline, "stamp", lambda: clock[0].isoformat())
    monkeypatch.setattr("fsi_ft.config.Settings.load", lambda _: cfg)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(pipeline.subprocess, "run", external)
    monkeypatch.setattr(pipeline.live, "submit", lambda *a, **kw: pytest.fail("expired baseline admitted SFT"))
    monkeypatch.setattr(pipeline.live, "checked_submit", lambda *a, **kw: pytest.fail("expired run reached admissions"))
    monkeypatch.setattr("labs.lab01.finalize.main", lambda: pytest.fail("expired run reached finalizer"))
    return SimpleNamespace(args=args, cfg=cfg, receipt=receipt, identity=identity, state=state,
                           now=now, clock=clock, controls=controls, calls=calls, root=tmp_path)


@pytest.mark.parametrize("fail_owner_notice", [False, True])
def test_expired_ready_receipt_cleans_once_across_resume_and_attempts_both_notices(expiry_fixture, fail_owner_notice):
    fx = expiry_fixture
    fx.clock[0] = pipeline.when(fx.receipt["delete_by"])
    fx.controls.fail_owner_notice = fail_owner_notice
    for _ in range(2):
        with pytest.raises(RuntimeError, match="lifetime ended"):
            pipeline.run_pipeline(fx.args)
    assert [item["operation"] for item in fx.calls].count("delete") == 1
    assert [item["operation"] for item in fx.calls].count("release") == 1
    notices = [item for item in fx.calls if item["operation"] == "notice"]
    assert [item["task"] for item in notices] == [fx.args.owner_task, fx.args.workflow_task]
    assert all('"status": "deleted"' in item["message"] for item in notices)
    saved = pipeline.read(fx.args.journal)
    assert saved["cleanup"]["status"] == "deleted"
    assert saved["phase"] == "failed_no_admission"
    assert saved.get("admitted", {}) == {}
    evidence = pipeline.read(fx.root / "evidence/lab01/sft-admission-gate.json")
    assert evidence["failure"]["reason"] == "baseline_deadline_expired"
    assert evidence["cleanup"]["status"] == "deleted"


def test_stale_observer_warns_each_task_once_across_polls_without_early_cleanup(expiry_fixture):
    fx = expiry_fixture
    at_bound = {**fx.receipt, "updated_at": (fx.now - timedelta(seconds=180)).isoformat()}
    pipeline.observe_baseline(fx.args, fx.state, fx.cfg, fx.identity, at_bound)
    assert fx.calls == []
    stale = {**fx.receipt, "updated_at": (fx.now - timedelta(seconds=181)).isoformat()}
    for _ in range(3):
        pipeline.observe_baseline(fx.args, fx.state, fx.cfg, fx.identity, stale)
        fx.state = pipeline.read(fx.args.journal)
    assert [(item["operation"], item.get("task")) for item in fx.calls] == [
        ("notice", fx.args.owner_task), ("notice", fx.args.workflow_task)]
    assert all("observer looks stale" in item["message"] for item in fx.calls)
    assert "failure" not in fx.state and "cleanup" not in fx.state
    assert pipeline.read(fx.args.baseline_receipt)["status"] == "ready"


@pytest.mark.parametrize("changed", ["creation", "deadline"])
@pytest.mark.parametrize("entry", ["observe", "pipeline"])
def test_changed_creation_or_deadline_never_deletes(expiry_fixture, changed, entry):
    fx = expiry_fixture
    original = deepcopy(fx.receipt)
    fx.clock[0] = pipeline.when(original["delete_by"]) + timedelta(seconds=1)
    altered = {**original}
    if changed == "creation":
        altered["created_at"] = (fx.now - timedelta(minutes=20)).isoformat()
    else:
        altered["delete_by"] = (fx.now + timedelta(minutes=5)).isoformat()
    put(fx.args.baseline_receipt, altered)
    if entry == "observe":
        with pytest.raises(RuntimeError, match="changed; no cleanup or admission"):
            pipeline.observe_baseline(fx.args, fx.state, fx.cfg, fx.identity, altered)
    else:
        put(fx.args.journal, fx.state)
        with pytest.raises(ValueError, match="journal belongs to another"):
            pipeline.run_pipeline(fx.args)
    assert fx.calls == []
    assert pipeline.read(fx.args.baseline_receipt) == altered


def test_cleanup_failure_notifies_unconfirmed_then_retry_finishes_same_resource(expiry_fixture):
    fx = expiry_fixture
    fx.clock[0] = pipeline.when(fx.receipt["delete_by"]) + timedelta(seconds=1)
    fx.controls.delete_failures = 1
    with pytest.raises(RuntimeError, match="lifetime ended"):
        pipeline.run_pipeline(fx.args)
    saved = pipeline.read(fx.args.journal)
    assert "cleanup" not in saved and saved.get("admitted", {}) == {}
    assert saved["failure"]["cleanup_error_type"] == "CalledProcessError"
    notices = [item for item in fx.calls if item["operation"] == "notice"]
    assert len(notices) == 2 and all('"status": "unconfirmed"' in item["message"] for item in notices)
    for _ in range(2):
        with pytest.raises(RuntimeError, match="lifetime ended"):
            pipeline.run_pipeline(fx.args)
    deletes = [item for item in fx.calls if item["operation"] == "delete"]
    assert len(deletes) == 2 and deletes[0]["command"] == deletes[1]["command"]
    notices = [item for item in fx.calls if item["operation"] == "notice"]
    assert len(notices) == 4
    assert all('"status": "deleted"' in item["message"] for item in notices[2:])
    saved = pipeline.read(fx.args.journal)
    assert saved["cleanup"]["status"] == "deleted" and saved.get("admitted", {}) == {}
    assert "cleanup_error_type" not in saved["failure"]
    assert pipeline.receipt_identity(pipeline.read(fx.args.baseline_receipt), fx.identity["name"]) == fx.identity


def test_slow_stale_notice_crossing_deadline_still_cleans_before_exit(expiry_fixture):
    fx = expiry_fixture
    fx.receipt["updated_at"] = (fx.now - timedelta(seconds=181)).isoformat()
    put(fx.args.baseline_receipt, fx.receipt)
    fx.controls.cross_deadline_on_notice = True
    with pytest.raises(RuntimeError, match="lifetime ended"):
        pipeline.run_pipeline(fx.args)
    assert [item["operation"] for item in fx.calls].count("delete") == 1
    assert pipeline.read(fx.args.journal)["cleanup"]["status"] == "deleted"
    assert pipeline.read(fx.args.journal).get("admitted", {}) == {}


def test_direct_expiry_handler_refuses_cleanup_before_fixed_deadline(expiry_fixture):
    fx = expiry_fixture
    with pytest.raises(RuntimeError, match="cannot run before the original deadline"):
        pipeline.expire_baseline(fx.args, fx.state, fx.cfg, fx.identity)
    assert fx.calls == []
    assert "failure" not in fx.state and "cleanup" not in fx.state
