"""RFT admission, watchdog and cleanup safeguards with strict offline fakes."""
from copy import deepcopy
from datetime import UTC, datetime
import hashlib
import json
from types import SimpleNamespace

import pytest

from fsi_ft.cleanup import read_registry, record_resource
from labs.lab02 import run_preview as run


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "LOCAL", tmp_path / "outputs")
    monkeypatch.setattr(run, "EVIDENCE", tmp_path / "evidence")
    monkeypatch.setattr(run, "REGISTRY", tmp_path / "resources.md")
    monkeypatch.setattr(run, "SPEND", tmp_path / "spend.md")
    settings = SimpleNamespace(openai_endpoint="https://account.example.test", project_endpoint="https://project.example.test",
                               subscription_id="subscription-secret", tenant_id="tenant-secret", resource_group="group-secret",
                               account_name="account-secret", project_name="project-secret")
    return settings


def test_public_receipt_redacts_service_supplied_resource_scopes(env, tmp_path):
    uri = "azureai://accounts/unmapped-account/projects/unmapped-project/models/model_fixture/versions/1"
    path = tmp_path / "receipt.json"
    run.save(path, {"source_model_id": uri}, env)
    text = path.read_text(encoding="utf-8")
    assert "unmapped-account" not in text and "unmapped-project" not in text
    assert "/models/model_fixture/versions/1" in text
    # Operational journals retain exact resource identity and are not public.
    local = tmp_path / "journal.json"
    run.save(local, {"source_model_id": uri})
    assert run.load(local)["source_model_id"] == uri


class FakeClient:
    def __init__(self, folder):
        self.folder = folder
        self.created = 0
        self.uploaded = 0
        self.deleted = []
        self.cancelled = []
        self.job = {"id": "ftjob-one", "status": "running", "created_at": run.time.time(), "model": run.MODEL}
        self.ready = False
        self.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(create=self.create, retrieve=self.retrieve, cancel=self.cancel,
                                                                 list=lambda **kw: {"data": []}))
        self.files = SimpleNamespace(create=self.upload, retrieve=lambda file_id: {"id": file_id, "status": "processed"}, delete=self.delete)

    def with_options(self, **kw):
        assert kw.get("max_retries", 0) == 0
        return self

    def upload(self, **kw):
        self.uploaded += 1
        return {"id": f"file-input{self.uploaded}", "status": "processed"}

    def create(self, **kw):
        assert self.ready, "POST occurred before independent watchdog readiness"
        state = run.load(self.folder / "job.json")
        assert state["status"] == "pending"
        assert state["contract"]["method"]["reinforcement"]["grader"] == run.grader_config()
        self.created += 1
        self.job.update({"training_file": kw["training_file"], "validation_file": kw["validation_file"], "method": kw["method"]})
        return self.job.copy()

    def retrieve(self, _):
        return self.job.copy()

    def cancel(self, job_id):
        self.cancelled.append(job_id)
        self.job["status"] = "cancelled"
        return self.job.copy()

    def delete(self, file_id):
        self.deleted.append(file_id)
        return {"id": file_id, "deleted": True}


@pytest.fixture
def submission(env, tmp_path, monkeypatch):
    folder = run.folder_for("test")
    client = FakeClient(folder)
    prepared = tmp_path / "prepared"
    prepared.mkdir()
    for split in ("train", "val"):
        (prepared / f"{split}.rft.jsonl").write_text('{"messages":[],"reference_code":"A"}\n')
    identity = {"route": "openai", "endpoint_sha256": run.digest(env.openai_endpoint), "grader_sha256": run.digest(run.grader_config()),
                "suffix": "fsi-lab02-rft-test", "spend_entry": "reservation-test"}
    monkeypatch.setattr(run, "context", lambda *args: identity)
    monkeypatch.setattr(run, "require_enabled", lambda: None)
    def start(*args):
        client.ready = True
        return {"generation": "generation-test", "deadline": run.time.time() + run.CANCEL_AFTER}
    monkeypatch.setattr(run, "start_watchdog", start)
    monkeypatch.setattr(run, "ensure_ready", lambda *args: {"state": "watching"})
    monkeypatch.setattr(run, "monitor", lambda *args: client.job.copy())
    run.save(run.EVIDENCE / "test/grader-check.json", {**identity, "passed": True})
    return client, prepared, folder, identity


def test_submission_records_resources_and_reuses_same_job(env, submission, tmp_path):
    client, prepared, folder, identity = submission
    result = run.submit(env, client, prepared, tmp_path / "budget.json", "openai", "test")
    assert result["id"] == "ftjob-one" and client.created == 1 and client.uploaded == 2
    assert {item.name for item in read_registry(run.REGISTRY)} == {"file-input1", "file-input2", "ftjob-one"}
    state = run.load(folder / "job.json")
    assert state["status"] == "recorded"
    assert state["contract"]["method"]["reinforcement"]["hyperparameters"] == run.HYPERPARAMETERS
    run.submit(env, client, prepared, tmp_path / "budget.json", "openai", "test")
    assert client.created == 1 and client.uploaded == 2


def test_watchdog_must_be_ready_before_paid_post(env, submission, tmp_path, monkeypatch):
    client, prepared, folder, _ = submission
    monkeypatch.setattr(run, "start_watchdog", lambda *args: (_ for _ in ()).throw(TimeoutError("not ready")))
    with pytest.raises(TimeoutError):
        run.submit(env, client, prepared, tmp_path / "budget", "openai", "test")
    assert client.created == 0 and not (folder / "job.json").exists()


@pytest.mark.parametrize("status", ["pending", "rejected", "not_sent"])
def test_prior_failed_or_ambiguous_post_cannot_be_replayed(env, submission, tmp_path, status):
    client, prepared, folder, _ = submission
    run.save(folder / "job.json", {"status": status})
    with pytest.raises(RuntimeError, match="no automatic resubmission"):
        run.submit(env, client, prepared, tmp_path / "budget", "openai", "test")
    assert client.created == client.uploaded == 0


@pytest.mark.parametrize("field,value", [("passed", False), ("grader_sha256", "different"), ("route", "project"),
                                         ("endpoint_sha256", "other-endpoint")])
def test_wrong_grader_evidence_prevents_any_upload(env, submission, tmp_path, field, value):
    client, prepared, folder, _ = submission
    receipt = run.load(run.EVIDENCE / "test/grader-check.json")
    receipt[field] = value
    run.save(run.EVIDENCE / "test/grader-check.json", receipt)
    with pytest.raises(ValueError, match="passing live check"):
        run.submit(env, client, prepared, tmp_path / "budget", "openai", "test")
    assert client.created == client.uploaded == 0


def test_same_reservation_cannot_fund_two_jobs(env, submission, tmp_path):
    client, prepared, _, identity = submission
    run.save(run.folder_for("other") / "context.json", identity)
    with pytest.raises(ValueError, match="reservation already"):
        run.submit(env, client, prepared, tmp_path / "budget", "openai", "test")
    assert client.created == client.uploaded == 0


@pytest.mark.parametrize("state,alive,heartbeat,generation", [("done", False, 100, "right"), ("running", False, 100, "right"),
                                                             ("running", True, 0, "right"), ("running", True, 100, "old")])
def test_stale_or_stopped_watchdog_cannot_authorize_submission(env, tmp_path, monkeypatch, state, alive, heartbeat, generation):
    monkeypatch.setattr(run.time, "time", lambda: 100)
    folder = tmp_path / "watch"
    run.save(folder / "watchdog-ready.json", {"generation": generation, "state": "watching", "heartbeat": heartbeat, "deadline": 200})
    run.save(folder / "watchdog-start.json", {"generation": "right", "job_id": "J-test"})
    monkeypatch.setattr(run, "watchdog_status", lambda _: {"status": state, "process_alive": alive, "task": "T11"})
    with pytest.raises(RuntimeError):
        run.ensure_ready(folder, "right")


def test_existing_running_watchdog_is_reused(env, tmp_path, monkeypatch):
    folder = tmp_path / "watch"
    run.save(folder / "watchdog-intent.json", {"generation": "right", "deadline": 200})
    run.save(folder / "watchdog-start.json", {"generation": "right", "job_id": "J-test"})
    monkeypatch.setattr(run, "watchdog_status", lambda _: {"status": "running"})
    monkeypatch.setattr(run, "ensure_ready", lambda *args: {"generation": "right"})
    monkeypatch.setattr(run.subprocess, "run", lambda *args, **kwargs: pytest.fail("duplicate watchdog launch"))
    assert run.start_watchdog(folder, "openai", "test") == {"generation": "right"}


def test_deadline_uses_original_creation_and_rejects_missing_timestamp():
    assert run.bound_deadline({"created_at": 100}, 10000) == 3400
    assert run.bound_deadline({"created_at": 100}, 1000) == 1000
    with pytest.raises(ValueError):
        run.bound_deadline({}, 1000)


def test_watchdog_cancels_after_agentbus_disable(env, submission, monkeypatch):
    client, _, folder, identity = submission
    run.save(folder / "context.json", identity)
    run.save(folder / "watchdog-intent.json", {"generation": "first", "route": "openai", "started": run.time.time(), "deadline": run.time.time() + 100})
    run.save(folder / "job.json", {"status": "recorded", "response": client.job})
    monkeypatch.setattr(run, "read_agentbus_status", lambda: {"state": "disabled"})
    monkeypatch.setattr(run.time, "sleep", lambda _: None)
    result = run.watchdog(env, client, folder, "test")
    assert result["status"] == "cancelled" and client.cancelled == ["ftjob-one"]
    assert run.load(folder / "watchdog-ready.json")["state"] == "stopped"


@pytest.mark.parametrize("age", [run.CANCEL_AFTER + 1, run.CANCEL_AFTER + run.CANCEL_BUFFER + 10000])
def test_watchdog_cancels_at_original_creation_deadline(env, submission, monkeypatch, age):
    client, _, folder, identity = submission
    client.job["created_at"] = run.time.time() - age
    run.save(folder / "context.json", identity)
    run.save(folder / "watchdog-intent.json", {"generation": "first", "route": "openai", "started": run.time.time(), "deadline": run.time.time() + 100})
    run.save(folder / "job.json", {"status": "recorded", "response": client.job})
    monkeypatch.setattr(run, "read_agentbus_status", lambda: {"state": "enabled"})
    monkeypatch.setattr(run.time, "sleep", lambda _: None)
    result = run.watchdog(env, client, folder, "test")
    assert result["status"] == "cancelled"


def test_pending_reconciliation_requires_exact_unique_contract(submission):
    client, _, _, _ = submission
    contract = {"model": run.MODEL, "training_file": "file-train", "validation_file": "file-val",
                "method": {"type": "reinforcement", "reinforcement": {"grader": run.grader_config()}}}
    matching = {**deepcopy(contract), "id": "ftjob-match", "created_at": 100}
    wrong = {**matching, "id": "ftjob-wrong", "validation_file": "file-other"}
    client.fine_tuning.jobs.list = lambda **kw: {"data": [matching, wrong]}
    assert run.reconciled_job(client, {"contract": contract}, {"started": 100}) == "ftjob-match"
    client.fine_tuning.jobs.list = lambda **kw: {"data": [matching, {**matching, "id": "ftjob-second"}]}
    with pytest.raises(RuntimeError, match="Multiple jobs"):
        run.reconciled_job(client, {"contract": contract}, {"started": 100})


def test_reconciliation_accepts_service_grader_shape_but_rejects_changed_source(submission):
    client, _, _, _ = submission
    contract = {"model": run.MODEL, "training_file": "file-train", "validation_file": "file-val",
                "method": {"type": "reinforcement", "reinforcement": {"grader": run.grader_config()}}}
    observed = deepcopy(contract)
    observed.update(id="ftjob-match", created_at=100)
    grader = observed["method"]["reinforcement"]["grader"]
    grader.update(name=None, input=None, image_tag="2025-05-08")
    client.fine_tuning.jobs.list = lambda **kw: {"data": [observed]}
    assert run.reconciled_job(client, {"contract": contract}, {"started": 100}) == "ftjob-match"
    grader["source"] = "def grade(sample, item): return 1.0"
    assert run.reconciled_job(client, {"contract": contract}, {"started": 100}) is None


def test_cleanup_refuses_active_or_unknown_job_then_deletes_exact_owned_files(env, submission, tmp_path):
    client, prepared, folder, _ = submission
    run.submit(env, client, prepared, tmp_path / "budget", "openai", "test")
    with pytest.raises(RuntimeError, match="still active"):
        run.cleanup_files(env, client, folder, "test", "openai")
    assert client.deleted == []
    client.job["status"] = "succeeded"
    run.cleanup_files(env, client, folder, "test", "openai")
    assert client.deleted == ["file-input1", "file-input2"]
    assert all(item.status in {"terminal", "deleted"} for item in read_registry(run.REGISTRY))
    run.cleanup_files(env, client, folder, "test", "openai")
    assert client.deleted == ["file-input1", "file-input2"]


def test_budget_requires_real_ledger_reservation_and_total(env, tmp_path):
    path = tmp_path / "budget.json"
    budget = {"owner_task": "T11", "estimate_usd": 80, "hourly_training_usd": 80, "cancel_after_minutes": 55,
              "cancellation_buffer_minutes": 5, "project_total_after_usd": 459.03, "spend_entry": "reserved-unique"}
    run.SPEND.write_text("reserved-unique: USD 80")
    run.save(path, budget)
    assert run.check_budget(path) == budget
    budget["project_total_after_usd"] = 1501
    run.save(path, budget)
    with pytest.raises(ValueError, match="USD 1500"):
        run.check_budget(path)
    budget["project_total_after_usd"] = 459
    budget["spend_entry"] = "not-recorded"
    run.save(path, budget)
    with pytest.raises(ValueError, match="existing evidence/SPEND"):
        run.check_budget(path)


def test_grader_probe_checks_known_rewards_and_binds_route(env, submission):
    client, _, _, _ = submission
    client.fine_tuning.alpha = SimpleNamespace(graders=SimpleNamespace(validate=lambda **kw: {"grader": kw["grader"]},
        run=lambda **kw: {"reward": 1 if kw["model_sample"] == '{"code":"UNKNOWN"}' else 0}))
    result = run.grader_check(env, client, "test", "project")
    assert result["passed"] is True and len(result["checks"]) == 4
    assert result["route"] == "project" and result["endpoint_sha256"] == run.digest(env.project_endpoint)
    client.fine_tuning.alpha.graders.run = lambda **kw: {"reward": 1}
    assert run.grader_check(env, client, "test")["passed"] is False


def test_wrong_recovery_origin_does_not_touch_service(env, submission):
    client, _, folder, identity = submission
    run.save(folder / "context.json", {**identity, "endpoint_sha256": "wrong"})
    with pytest.raises(ValueError, match="recorded origin"):
        run.cleanup_files(env, client, folder, "test", "openai")
    assert client.deleted == []
