"""No-cloud takeover tests use real journals and strict service/BuildCoordinator fakes."""
from copy import deepcopy
import hashlib
from types import SimpleNamespace

import pytest

from labs.lab02 import extend_preview as extension
from labs.lab02 import run_preview as original


class Clock:
    def __init__(self, value=1100):
        self.value = value
        self.jump = None
    def __call__(self):
        return self.value
    def sleep(self, amount):
        self.value += amount
        if self.jump is not None:
            self.value, self.jump = self.jump, None


@pytest.fixture
def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(original, "ROOT", tmp_path)
    monkeypatch.setattr(original, "LOCAL", tmp_path / "outputs")
    monkeypatch.setattr(original, "EVIDENCE", tmp_path / "evidence")
    monkeypatch.setattr(original, "SPEND", tmp_path / "spend.md")
    terminal = []
    monkeypatch.setattr(original, "mark_terminal", terminal.append)
    settings = SimpleNamespace(project_endpoint="https://project.example.test", openai_endpoint="https://openai.example.test",
        subscription_id="test-sub", tenant_id="test-tenant", resource_group="test-rg", account_name="test-account", project_name="test-project")
    folder = original.folder_for("fixture")
    folder.mkdir(parents=True)
    budget = tmp_path / "original-budget.json"
    original.save(budget, {"owner_task": "T11", "estimate_usd": 80, "spend_entry": "original-spend"})
    original.SPEND.write_text("original-spend\nextension-spend\n", encoding="utf-8")
    raw_hash = hashlib.sha256(settings.openai_endpoint.encode()).hexdigest()
    grader = {"name": "fixture", "type": "python", "source": "def grade(sample, item): return 0.0"}
    hyper = {"n_epochs": 1, "batch_size": 4, "eval_samples": 1, "compute_multiplier": 1}
    context = {"model": original.MODEL, "route": "openai", "endpoint_sha256": original.digest(settings.openai_endpoint),
        "grader_sha256": original.digest(grader), "hyperparameters": hyper, "suffix": "fsi-lab02-rft-fixture",
        "training_sha256": "train-hash", "validation_sha256": "val-hash", "budget_sha256": extension.hash_file(budget),
        "spend_entry": "original-spend"}
    contract = {"model": original.MODEL, "endpoint_sha256": raw_hash, "suffix": context["suffix"],
        "training_file": "file-train", "validation_file": "file-val",
        "method": {"type": "reinforcement", "reinforcement": {"grader": grader, "hyperparameters": hyper}}}
    job = {"id": "ftjob-fixture", "model": original.MODEL, "created_at": 1000, "training_file": "file-train",
           "validation_file": "file-val", "method": contract["method"], "status": "running"}
    original.save(folder / "context.json", context)
    original.save(folder / "job.json", {"status": "recorded", "contract": contract, "response": job})
    for label, field, digest in [("training", "training_file", "train-hash"), ("validation", "validation_file", "val-hash")]:
        original.save(folder / f"{label}.json", {"status": "recorded", "contract": {"sha256": digest, "endpoint_sha256": raw_hash},
                                               "response": {"id": contract[field]}})
    original.save(folder / "watchdog-intent.json", {"generation": "original-generation", "route": "openai", "deadline": 4000})
    original.save(folder / "watchdog-start.json", {"generation": "original-generation", "job_id": "J2"})
    statuses = {identifier: {"job_id": identifier, "task": "T11", "status": "running", "process_alive": True,
        "command": f"python -m labs.lab02.run_preview {action} --key fixture --route openai"}
        for identifier, action in [("J1", "monitor"), ("J2", "watchdog")]}
    lookup = lambda identifier: deepcopy(statuses[identifier])
    path = extension.prepare_receipt(settings, folder, "openai", budget, ["J1", "J2"], "extension-spend", 500,
                                     now=1100, lookup=lookup)
    return SimpleNamespace(settings=settings, folder=folder, path=path, job=job, statuses=statuses,
                           lookup=lookup, terminal=terminal, clock=Clock())


class Client:
    def __init__(self, env, complete_after=None, uncertain_cancel=False):
        self.env = env
        self.job = deepcopy(env.job)
        self.complete_after = complete_after
        self.uncertain_cancel = uncertain_cancel
        self.retrieves = self.cancels = 0
        self.checkpoint_calls = 0
        self.options = []
        self.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(retrieve=self.retrieve, cancel=self.cancel,
            list_events=self.events, checkpoints=SimpleNamespace(list=self.checkpoints)))
    def with_options(self, **kwargs):
        assert kwargs["max_retries"] == 0
        if "timeout" in kwargs:
            assert 0 < kwargs["timeout"] <= 10
        self.options.append(kwargs)
        return self
    def retrieve(self, job_id):
        assert job_id == self.job["id"]
        self.retrieves += 1
        if self.complete_after and self.retrieves >= self.complete_after:
            self.job["status"] = "succeeded"
        return deepcopy(self.job)
    def cancel(self, job_id):
        assert job_id == self.job["id"]
        self.cancels += 1
        if self.uncertain_cancel:
            raise TimeoutError("unknown cancel outcome")
        self.job["status"] = "cancelled"
        return deepcopy(self.job)
    def events(self, job_id, limit):
        return {"data": [{"id": "event-observed"}], "has_more": True}
    def checkpoints(self, job_id, limit):
        assert self.job["status"] in original.TERMINAL, "Active job does not support checkpoint listing"
        self.checkpoint_calls += 1
        return {"data": [{"id": "checkpoint-observed"}], "has_more": False}


def test_exact_receipt_binds_created_time_and_preserves_originals(setup):
    receipt, state = extension.validate_receipt(setup.settings, setup.folder, setup.path, now=1100)
    assert receipt["cancel_at"] == 1000 + 195 * 60
    assert receipt["absolute_deadline"] == 1000 + 210 * 60
    assert receipt["estimate_usd"] == 280 and receipt["additional_reservation_usd"] == 200
    assert receipt["cancellation_buffer_seconds"] == 900
    assert receipt["pause_assessment"]["status"] == "UNVERIFIED"
    assert receipt["old_deadline"] == original.load(setup.folder / "watchdog-intent.json")["deadline"] == 4000
    assert state["response"]["id"] == "ftjob-fixture"


@pytest.mark.parametrize("field,value", [("job_id", "ftjob-other"), ("endpoint_sha256", "other"),
    ("old_deadline", 5000), ("cancel_at", 14000), ("absolute_deadline", 20000),
    ("estimate_usd", 300), ("project_total_after_usd", 1501), ("project_total_after_usd", float("nan")),
    ("spend_entry", "missing"), ("issued_at", 1), ("stop_policy", "pause")])
def test_tampered_or_unapproved_extension_refused_before_service(setup, field, value):
    receipt = original.load(setup.path)
    receipt[field] = value
    original.save(setup.path, receipt)
    with pytest.raises(ValueError):
        extension.validate_receipt(setup.settings, setup.folder, setup.path, now=1100)


def test_changed_original_context_refused(setup):
    context = original.load(setup.folder / "context.json")
    context["suffix"] = "changed"
    original.save(setup.folder / "context.json", context)
    with pytest.raises(ValueError):
        extension.validate_receipt(setup.settings, setup.folder, setup.path, now=1100)


def handoff_lookup(env):
    def lookup(identifier):
        # Parent stops old processes only after this actual readiness artifact.
        ready = env.path.parent / "ready.json"
        status = deepcopy(env.statuses[identifier])
        if ready.exists() and original.load(ready).get("state") == "awaiting_handoff":
            status.update(status="stopped", process_alive=False)
        return status
    return lookup


def test_readiness_precedes_handoff_and_terminal_evidence_is_actual(setup):
    client = Client(setup, complete_after=2)
    result = extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
                             sleep=setup.clock.sleep, lookup=handoff_lookup(setup), disabled=lambda: False)
    assert result["status"] == "succeeded" and client.cancels == 0
    assert client.checkpoint_calls == 1
    evidence = original.EVIDENCE / "fixture/extensions" / setup.path.parent.name
    handoff = original.load(evidence / "handoff.json")
    initial = original.load(evidence / "status-initial.json")
    assert initial["at"] <= handoff["at"] and initial["response"]["id"] == "ftjob-fixture"
    assert all(not row["process_alive"] for row in handoff["old_jobs"])
    final = original.load(evidence / "result.json")
    assert final["handoff_completed"] is True and final["adapter_verified"] is False
    assert original.load(evidence / "events-00002.json")["response"]["has_more"] is True
    assert original.load(evidence / "checkpoints-00002.json")["response"]["data"][0]["id"] == "checkpoint-observed"


def test_old_watchers_staying_alive_preserves_original_cancel_deadline(setup):
    client = Client(setup)
    setup.clock.jump = 4000
    result = extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
                             sleep=setup.clock.sleep, lookup=setup.lookup, disabled=lambda: False)
    assert result["status"] == "cancelled" and client.cancels == 1
    assert setup.clock() < original.load(setup.path)["cancel_at"]
    evidence = original.EVIDENCE / "fixture/extensions" / setup.path.parent.name
    assert not (evidence / "handoff.json").exists()


def test_handoff_allows_only_created_time_extension_and_cancels_at_trigger(setup):
    client = Client(setup)
    setup.clock.jump = original.load(setup.path)["cancel_at"]
    result = extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
                             sleep=setup.clock.sleep, lookup=handoff_lookup(setup), disabled=lambda: False)
    assert result["status"] == "cancelled" and client.cancels == 1
    assert setup.clock() <= original.load(setup.path)["absolute_deadline"]


def test_foreign_remote_job_is_never_cancelled(setup):
    client = Client(setup)
    client.job["created_at"] += 1
    with pytest.raises(ValueError, match="created_at"):
        extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
                        sleep=setup.clock.sleep, lookup=setup.lookup, disabled=lambda: False)
    assert client.cancels == 0
    assert original.load(setup.path.parent / "ready.json")["state"] == "stopped"


def test_uncertain_cancel_is_not_replayed_and_stops_at_absolute_deadline(setup):
    receipt, state = extension.validate_receipt(setup.settings, setup.folder, setup.path, now=1100)
    setup.clock.value = receipt["cancel_at"]
    client = Client(setup, uncertain_cancel=True)
    with pytest.raises(RuntimeError, match="unconfirmed"):
        extension.cancel_bounded(setup.settings, client, state, receipt, setup.path.parent, "test cap",
                                 clock=setup.clock, sleep=setup.clock.sleep)
    assert client.cancels == 1 and setup.clock() == receipt["absolute_deadline"]
    saved = original.load(setup.path.parent / "cancel.json")
    assert saved["confirmed"] is False and saved["cancel_requested"] is True
    cancels = [row for row in saved["attempts"] if row.get("operation") == "cancel"]
    assert len(cancels) == 1 and cancels[0]["outcome"] == "uncertain"


def test_legacy_identity_mismatch_cannot_activate_extension(setup):
    receipt = original.load(setup.path)
    setup.statuses["J1"]["command"] += " --key foreign"
    with pytest.raises(ValueError):
        extension.legacy_status(receipt["previous_jobs"][0], "fixture", "openai", lookup=setup.lookup)


def test_throughput_requires_service_total_steps_and_timed_progress():
    unknown = [{"created_at": 100, "data": {"step": 1}}, {"created_at": 200, "data": {"step": 2}}]
    assert extension.throughput_forecast(unknown, 200, 1000)["status"] == "not_measurable"
    real = [{"id": "one", "created_at": 100, "data": {"step": 1, "total_steps": 100}},
            {"id": "two", "created_at": 200, "data": {"step": 2, "total_steps": 100}}]
    result = extension.throughput_forecast(real, 250, 1000)
    assert result["seconds_per_step"] == 100 and result["forecast_complete_at"] == 10050
    assert result["exceeds_training_window"] is True
    real[1]["data"]["total_steps"] = 200
    assert extension.throughput_forecast(real, 250, 1000)["status"] == "not_measurable"


def test_measured_slow_steps_fail_fast_and_only_record_subset_fallback(setup):
    client = Client(setup)
    client.fine_tuning.jobs.list_events = lambda *a, **kw: {"data": [
        {"id": "step-one", "created_at": 1000, "data": {"step": 1, "total_steps": 1000}},
        {"id": "step-two", "created_at": 1100, "data": {"step": 2, "total_steps": 1000}}], "has_more": False}
    result = extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
                             sleep=setup.clock.sleep, lookup=handoff_lookup(setup), disabled=lambda: False)
    assert result["status"] == "cancelled" and client.cancels == 1
    assert setup.clock() < original.load(setup.path)["old_deadline"]
    evidence = original.EVIDENCE / "fixture/extensions" / setup.path.parent.name
    assert original.load(evidence / "subset-fallback.json")["status"] == "not_submitted"
    assert original.load(evidence / "throughput-00001.json")["status"] == "measured_step_forecast"
    assert client.checkpoint_calls == 1


def test_unreported_compute_multiplier_preserves_exact_remaining_identity(setup):
    client = Client(setup, complete_after=2)
    client.job["method"]["reinforcement"]["hyperparameters"]["compute_multiplier"] = None
    result = extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
                             sleep=setup.clock.sleep, lookup=handoff_lookup(setup), disabled=lambda: False)
    assert result["status"] == "succeeded" and client.cancels == 0
    evidence = original.EVIDENCE / "fixture/extensions" / setup.path.parent.name
    verification = original.load(evidence / "status-initial.json")["verification"]
    assert verification["compute_multiplier"] == "UNREPORTED"
    assert verification["unreported_hyperparameters"] == ["compute_multiplier"]


def test_pre_handoff_lookup_failure_leaves_original_owners_in_charge(setup):
    client = Client(setup)
    def unavailable(identifier):
        raise RuntimeError("BuildCoordinator read unavailable")
    with pytest.raises(RuntimeError, match="unavailable"):
        extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
                        sleep=setup.clock.sleep, lookup=unavailable, disabled=lambda: False)
    assert client.cancels == 0
    assert all(row["process_alive"] for row in setup.statuses.values())


def test_proven_absent_original_owners_trigger_owned_job_stop(setup):
    client = Client(setup)
    for row in setup.statuses.values():
        row.update(status="stopped", process_alive=False)
    with pytest.raises(RuntimeError, match="stopped before"):
        extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
                        sleep=setup.clock.sleep, lookup=setup.lookup, disabled=lambda: False)
    assert client.cancels == 1


def test_one_transient_status_read_does_not_cancel_training(setup):
    client = Client(setup, complete_after=3)
    retrieve = client.retrieve
    def one_timeout(job_id):
        if client.retrieves == 1:
            client.retrieves += 1
            raise TimeoutError("temporary read timeout")
        return retrieve(job_id)
    client.fine_tuning.jobs.retrieve = one_timeout
    result = extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
        sleep=setup.clock.sleep, lookup=handoff_lookup(setup), disabled=lambda: False)
    assert result["status"] == "succeeded" and client.cancels == 0
    evidence = original.EVIDENCE / "fixture/extensions" / setup.path.parent.name
    error = original.load(evidence / "status-00001-error.json")
    assert error["retryable"] and error["consecutive_read_failures"] == 1


def test_repeated_read_timeouts_cancel_once_and_save_terminal_result(setup):
    client = Client(setup)
    retrieve = client.retrieve
    def repeated_timeout(job_id):
        if 1 <= client.retrieves <= 3:
            client.retrieves += 1
            raise TimeoutError("temporary read timeout")
        return retrieve(job_id)
    client.fine_tuning.jobs.retrieve = repeated_timeout
    with pytest.raises(TimeoutError):
        extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
            sleep=setup.clock.sleep, lookup=handoff_lookup(setup), disabled=lambda: False)
    assert client.cancels == 1
    evidence = original.EVIDENCE / "fixture/extensions" / setup.path.parent.name
    assert original.load(evidence / "result.json")["response"]["status"] == "cancelled"
    assert original.load(evidence / "result.json")["watcher_failed"] is True
    assert client.checkpoint_calls == 1


def test_transient_retry_cannot_extend_original_clock(setup):
    client = Client(setup)
    retrieve = client.retrieve
    def one_timeout(job_id):
        if client.retrieves == 1:
            client.retrieves += 1
            setup.clock.jump = original.load(setup.path)["cancel_at"]
            raise TimeoutError("temporary read timeout")
        return retrieve(job_id)
    client.fine_tuning.jobs.retrieve = one_timeout
    result = extension.watch(setup.settings, client, setup.folder, setup.path, clock=setup.clock,
        sleep=setup.clock.sleep, lookup=handoff_lookup(setup), disabled=lambda: False)
    assert result["status"] == "cancelled" and client.cancels == 1
    assert setup.clock() <= original.load(setup.path)["absolute_deadline"]


def test_competing_cancellation_callers_share_one_durable_post_intent(setup):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier, local
    receipt, state = extension.validate_receipt(setup.settings, setup.folder, setup.path, now=1100)
    client = Client(setup)
    barrier, observed = Barrier(2), local()
    retrieve = client.retrieve
    def retrieve_together(job_id):
        response = retrieve(job_id)
        if not getattr(observed, 'started', False):
            observed.started = True
            barrier.wait(timeout=5)
        return response
    client.fine_tuning.jobs.retrieve = retrieve_together
    def cancel(_):
        return extension.cancel_bounded(setup.settings, client, state, receipt, setup.path.parent,
            'competing launcher and watcher', clock=setup.clock, sleep=setup.clock.sleep)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(cancel, range(2)))
    assert client.cancels == 1 and all(result['status'] == 'cancelled' for result in results)
    assert original.load(setup.path.parent/'cancel-intent.json')['job_id'] == setup.job['id']


def test_interrupted_cancel_intent_is_never_reposted_on_restart(setup):
    receipt, state = extension.validate_receipt(setup.settings, setup.folder, setup.path, now=1100)
    # Simulates a hard kill after the durable claim but before the caller knew
    # whether the request reached the service. Recovery is read-only.
    assert extension.claim_cancel(setup.path.parent, setup.job['id'], 'original request', setup.clock())
    client = Client(setup, complete_after=2)
    result = extension.cancel_bounded(setup.settings, client, state, receipt, setup.path.parent,
        'restart', clock=setup.clock, sleep=setup.clock.sleep)
    assert result['status'] == 'succeeded' and client.cancels == 0
    assert original.load(setup.path.parent/'cancel.json')['cancel_requested'] is True


def test_expired_absolute_deadline_still_permits_bounded_cleanup_only(setup):
    receipt, state = extension.validate_receipt(setup.settings, setup.folder, setup.path, now=1100)
    setup.clock.value = receipt['absolute_deadline'] + 600
    began = setup.clock()
    client = Client(setup)
    result = extension.cancel_bounded(setup.settings, client, state, receipt, setup.path.parent,
        'lost guard rescue', clock=setup.clock, sleep=setup.clock.sleep)
    assert result['status'] == 'cancelled' and client.cancels == 1
    rescue = original.load(setup.path.parent/'cancel-rescue.json')
    assert rescue['original_absolute_deadline'] == receipt['absolute_deadline']
    assert rescue['cleanup_deadline'] == began + 900
    assert setup.clock() < rescue['cleanup_deadline']
