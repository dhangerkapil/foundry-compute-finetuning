"""Exercise pilot admission with real journals and no network or child jobs."""
from copy import deepcopy
from datetime import datetime
import json
import socket
import time
from types import SimpleNamespace

import pytest

from fsi_ft.cleanup import read_registry
from labs.lab02 import pilot_prepare
from labs.lab02 import run_pilot as pilot
from labs.lab02 import run_preview as base


class StrictClient:
    def __init__(self, env):
        self.env = env
        self.uploads = []
        self.creates = []
        self.uncertain_create = False
        self.cancels = 0
        self.job = None
        self.files = SimpleNamespace(create=self.upload, retrieve=self.file_status)
        self.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(create=self.create, retrieve=self.retrieve,
            cancel=self.cancel, list=lambda **kw: {'data': [deepcopy(self.job)] if self.job else [], 'has_more': False},
            list_events=lambda *a, **kw: {'data': [], 'has_more': False},
            checkpoints=SimpleNamespace(list=lambda *a, **kw: {'data': [], 'has_more': False})))

    def retrieve(self, job_id):
        assert self.job is not None and self.job['id'] == job_id
        return deepcopy(self.job)

    def cancel(self, job_id):
        assert self.job['id'] == job_id
        self.cancels += 1
        self.job['status'] = 'cancelled'
        return deepcopy(self.job)

    def with_options(self, **kwargs):
        assert kwargs.get("max_retries") == 0, "Mutation/read retries must be explicit"
        return self

    def upload(self, *, file, purpose):
        assert purpose == "fine-tune"
        assert file[2] == "application/jsonl"
        self.uploads.append(file)
        self.env.order.append("upload")
        return {"id": f"file-input{len(self.uploads)}", "status": "processed"}

    def file_status(self, file_id):
        return {"id": file_id, "status": "processed"}

    def create(self, **payload):
        env = self.env
        assert env.guard_started and env.ready_checks >= 2, "Training POST preceded independent fresh readiness"
        folder = base.folder_for(env.active_key)
        ready = base.load(folder / "watchdog-ready.json")
        intent = base.load(folder / "watchdog-intent.json")
        assert ready["state"] == "watching" and ready["generation"] == intent["generation"]
        assert 0 <= time.time() - ready["heartbeat"] < 30
        journal = base.load(folder / "job.json")
        assert journal["status"] == "pending", "Training intent must be durable before POST"
        assert journal["contract"]["training_file"] == payload["training_file"]
        assert payload["extra_body"] == {"trainingType": "GlobalStandard"}
        assert payload["method"]["reinforcement"]["grader"] == base.grader_config()
        self.creates.append(deepcopy(payload))
        env.order.append("submit")
        self.job = {"id": "ftjob-pilot-fixture", "status": "validating_files", "created_at": time.time(),
                "model": payload["model"], "training_file": payload["training_file"],
                "validation_file": payload["validation_file"], "method": deepcopy(payload["method"])}
        if self.uncertain_create:
            raise TimeoutError("Lost training create response")
        return deepcopy(self.job)


@pytest.fixture
def admission(tmp_path, monkeypatch):
    monkeypatch.setattr(base, "ROOT", tmp_path)
    monkeypatch.setattr(base, "LOCAL", tmp_path / "outputs")
    monkeypatch.setattr(base, "EVIDENCE", tmp_path / "evidence")
    monkeypatch.setattr(base, "REGISTRY", tmp_path / "resources.md")
    monkeypatch.setattr(base, "SPEND", tmp_path / "spend.md")
    monkeypatch.setattr(base, "require_enabled", lambda: None)
    monkeypatch.setattr(base, "agentbus_command", lambda: "coordinator-fixture")
    # Any accidental real HTTP/socket route is a test failure.
    monkeypatch.setattr(socket.socket, "connect", lambda *a, **kw: (_ for _ in ()).throw(AssertionError("No network allowed")))
    settings = SimpleNamespace(project_endpoint="https://project.example.test", openai_endpoint="https://openai.example.test",
        tenant_id="fixture-tenant", subscription_id="fixture-sub", resource_group="fixture-rg",
        account_name="fixture-account", project_name="fixture-project")
    prepared = tmp_path / "prepared"
    prepared.mkdir()
    manifest = {"prepared_splits": {"train": {"rows": 364}, "val": {"rows": 100}}}
    base.save(prepared / "manifest.json", manifest)
    for split in ("train", "val"):
        (prepared / f"{split}.rft.jsonl").write_text('{"messages":[],"reference_code":"FIXTURE"}\n', encoding="utf-8")
    # Selection correctness has its own tests; here the small files exercise real upload hashing/journals.
    monkeypatch.setattr(pilot_prepare, "prepare", lambda path: deepcopy(manifest))
    monkeypatch.setattr(base, "grader_check", lambda *a, **kw: {"passed": True})
    budget = tmp_path / "budget.json"
    base.save(budget, {"owner_task": "T11", "estimate_usd": 280, "hourly_training_usd": 80,
        "cancel_after_minutes": 195, "cancellation_buffer_minutes": 15, "decision": "Q28",
        "training_rows": 364, "validation_rows": 100, "project_total_after_usd": 800,
        "spend_entry": "fresh-pilot-reservation"})
    base.SPEND.write_text("fresh-pilot-reservation\n", encoding="utf-8")
    env = SimpleNamespace(settings=settings, prepared=prepared, budget=budget, active_key="pilot-fixture",
        readiness="fresh", invalidate_after_first=False, guard_started=False, ready_checks=0, order=[], monotonic=1000,
        acknowledge=True, die_after_post=False, wrong_bound=False)
    # Accelerate only this module's readiness timeout, not upload or registry clocks.
    def sleep(seconds):
        env.monotonic += seconds
    monkeypatch.setattr(pilot, "time", SimpleNamespace(time=time.time, monotonic=lambda: env.monotonic, sleep=sleep))
    def durable_start(command, **kwargs):
        assert command[:3] == ["coordinator-fixture", "job", "start"]
        assert command[command.index("--task") + 1] == "T11"
        assert command[command.index("-m") + 1] == "labs.lab02.run_pilot"
        assert command[command.index("-m") + 2] == "watch"
        env.active_key = command[command.index("--key") + 1]
        env.guard_started = True
        env.order.append("guard-start")
        folder = base.folder_for(env.active_key)
        intent = base.load(folder / "watchdog-intent.json")
        if env.readiness != "missing":
            base.save(folder / "watchdog-ready.json", {"generation": "foreign" if env.readiness == "wrong-generation" else intent["generation"],
                "state": "watching", "heartbeat": time.time() - (31 if env.readiness == "stale" else 0),
                "deadline": intent["deadline"]})
        return SimpleNamespace(stdout=json.dumps({"job_id": "J-guard-fixture"}), returncode=0)
    def durable_status(job_id):
        assert job_id == "J-guard-fixture"
        env.ready_checks += 1
        env.order.append("fresh-readiness")
        if env.client.job and env.acknowledge:
            folder = base.folder_for(env.active_key)
            intent = base.load(folder/'watchdog-intent.json')
            receipt = pilot.bound(env.client.job, intent)
            receipt['generation'] = intent['generation']
            if env.wrong_bound:
                receipt['job_id'] = 'ftjob-foreign'
            base.save(base.EVIDENCE/env.active_key/'active-bound.json', receipt)
            ready = base.load(folder/'watchdog-ready.json')
            ready.update(job_id=env.client.job['id'], deadline=receipt['cancel_at'])
            base.save(folder/'watchdog-ready.json', ready)
        if env.invalidate_after_first and env.ready_checks == 1:
            path = base.folder_for(env.active_key) / "watchdog-ready.json"
            value = base.load(path)
            value["heartbeat"] = time.time() - 31
            base.save(path, value)
        return {"status": "running", "process_alive": env.readiness != "dead" and not (
            env.die_after_post and env.client.job), "task": "T11"}
    monkeypatch.setattr(pilot.subprocess, "run", durable_start)
    monkeypatch.setattr(base, "watchdog_status", durable_status)
    env.client = StrictClient(env)
    return env


def launch(env, key=None):
    return pilot.launch(env.settings, env.client, key or env.active_key, env.prepared, env.budget)


@pytest.mark.parametrize("readiness", ["missing", "stale", "wrong-generation", "dead"])
def test_unready_independent_guard_prevents_training_post(admission, readiness):
    admission.readiness = readiness
    with pytest.raises(TimeoutError, match="readiness failed"):
        launch(admission)
    assert len(admission.client.uploads) == 2
    assert admission.client.creates == []
    assert not (base.folder_for(admission.active_key) / "job.json").exists()


def test_training_post_follows_two_fresh_checks_and_persists_owned_job(admission):
    result = launch(admission)
    assert result["job_id"] == "ftjob-pilot-fixture" and result["watchdog_job_id"] == "J-guard-fixture"
    position = admission.order.index('submit')
    assert admission.order[position-2:position] == ["fresh-readiness", "fresh-readiness"]
    assert 'fresh-readiness' in admission.order[position+1:]
    assert len(admission.client.creates) == 1
    state = base.load(base.folder_for(admission.active_key) / "job.json")
    assert state["status"] == "recorded"
    resources = read_registry(base.REGISTRY)
    job = next(row for row in resources if row.name == result["job_id"])
    assert job.owner_task == "T11"
    assert abs(datetime.fromisoformat(job.delete_by).timestamp() - state["response"]["created_at"] - 210 * 60) < 1


def test_readiness_is_rechecked_immediately_before_post(admission):
    admission.invalidate_after_first = True
    with pytest.raises(RuntimeError, match="stale"):
        launch(admission)
    assert admission.ready_checks == 1 and admission.client.creates == []


def test_changed_uploaded_bytes_prevent_guard_start_and_training_post(admission, monkeypatch):
    def grader_then_changed_file(*a, **kw):
        (admission.prepared / "train.rft.jsonl").write_text('{"changed":true}\n', encoding="utf-8")
        return {"passed": True}
    monkeypatch.setattr(base, "grader_check", grader_then_changed_file)
    with pytest.raises(ValueError, match="Uploaded bytes differ"):
        launch(admission)
    assert len(admission.client.uploads) == 1
    assert admission.client.creates == [] and not admission.guard_started


def test_same_key_cannot_replay_a_successful_launch(admission):
    launch(admission)
    with pytest.raises(RuntimeError, match="Fresh pilot key"):
        launch(admission)
    assert len(admission.client.creates) == 1 and len(admission.client.uploads) == 2


@pytest.mark.parametrize('fault', ['die_after_post', 'wrong_bound', 'no_acknowledgment'])
def test_accepted_create_without_matching_live_guard_is_cancelled_by_launcher(admission, fault):
    if fault == 'no_acknowledgment':
        admission.acknowledge = False
    else:
        setattr(admission, fault, True)
    with pytest.raises(TimeoutError, match='lacks a fresh guard'):
        launch(admission)
    assert len(admission.client.creates) == 1
    assert admission.client.cancels == 1
    folder = base.folder_for(admission.active_key)
    assert base.load(folder/'job.json')['status'] == 'recorded'
    assert base.load(base.EVIDENCE/admission.active_key/'cancel.json')['confirmed'] is True


def test_same_reservation_cannot_launch_under_a_new_key(admission):
    launch(admission)
    with pytest.raises(ValueError, match="Reservation already used"):
        launch(admission, "different-key")
    assert len(admission.client.creates) == 1 and len(admission.client.uploads) == 2
    assert not (base.folder_for("different-key") / "context.json").exists()


def test_uncertain_create_is_journaled_and_cannot_be_replayed(admission):
    admission.client.uncertain_create = True
    with pytest.raises(TimeoutError, match="Lost training"):
        launch(admission)
    journal = base.folder_for(admission.active_key) / "job.json"
    assert base.load(journal)["status"] == "pending"
    with pytest.raises(RuntimeError, match="Fresh pilot key"):
        launch(admission)
    assert len(admission.client.creates) == 1 and len(admission.client.uploads) == 2
