"""Offline finite-lifecycle integration, using explicit fake service boundaries.

The fixture's registration verifier substitutes the costly original R1/data
boundary. Tests exercise real runtime, journal, queue and identity code. No
service acceptance, live leases or detached worker survival is asserted.
"""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.hc4 import r0, training_journal as journal, training_runtime as runtime, training_transport as transport
from labs.hc4.tests.test_training_payload import prepared_input


def seal(value, key):
    value.pop(key, None)
    value[key] = r0.canonical_hash(value)
    return value


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True), encoding="utf-8")


@pytest.fixture
def work(tmp_path):
    state = SimpleNamespace(root=tmp_path, now=datetime(2030, 1, 1, tzinfo=UTC), tick=0.0,
                            calls=[], enabled=True, lease=True, guard=True, verifies=0)
    state.folder = tmp_path / "outputs/attempt"
    state.folder.mkdir(parents=True)
    sources = {}
    for module in (runtime, journal, transport):
        relative = "labs/hc4/" + Path(module.__file__).name
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(Path(module.__file__).read_bytes())
        sources[relative] = r0.sha(path)
    state.resources = {}
    for alias in ("primary", "secondary"):
        configured = SimpleNamespace(account_resource_id="/fixture/" + alias, account_name=alias,
            project_name="test", tenant_id="fixture", project_endpoint="https://" + alias + ".services.ai.azure.com/api/projects/test")
        state.resources[alias] = transport.bind_resource(alias, configured)
    manifest = {"schema_version": 1, "pack": "banking77", "rung": "sft", "adapter_slot": 1,
                "resource_alias": "secondary", "hyperparameters": runtime.RECIPES["sft"], "files": {}}
    state.raw = {}
    for split in ("train", "validation"):
        path = tmp_path / "outputs/payload" / (split + ".sft.jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        state.raw[split] = (json.dumps({"messages": [{"role": "user", "content": split}]}) + "\n").encode()
        path.write_bytes(state.raw[split])
        row_map = path.parent / (split + ".map.jsonl")
        row_map.write_text('{"row":1}\n')
        manifest["files"][split] = {"path": path.relative_to(tmp_path).as_posix(), "sha256": r0.sha(path), "rows": 1,
            "row_map": {"path": row_map.relative_to(tmp_path).as_posix(), "sha256": r0.sha(row_map), "rows": 1}}
    seal(manifest, "manifest_sha256")
    manifest_path = tmp_path / "outputs/payload/payload-manifest.json"
    write(manifest_path, manifest)
    state.manifest = manifest
    state.reg = {"schema_version": 1, "task": "T90", "stage": "training-runtime", "execution_enabled": False,
        "attempt_id": "trial-one", "adapter_slot": 1, "pack": "banking77", "rung": "sft", "resource_alias": "secondary",
        "resources": state.resources, "payload": {"path": manifest_path.relative_to(tmp_path).as_posix(),
            "file_sha256": r0.sha(manifest_path), "manifest_sha256": manifest["manifest_sha256"]},
        "source_sha256": sources, "policy": runtime.POLICY,
        "request_template": {"model": "gpt-oss-120b", "suffix": "fsi-hc4-fixture", "extra_body": {"trainingType": "GlobalStandard"},
            "method": {"type": "supervised", "supervised": {"hyperparameters": runtime.RECIPES["sft"]}}}}
    seal(state.reg, "registration_sha256")
    write(state.folder / "registration.json", state.reg)
    def verifier(path, *, root):
        assert root == tmp_path and Path(path) == state.folder / "registration.json"
        state.verifies += 1
        return deepcopy(state.reg)
    state.verifier = verifier
    def instance():
        return runtime.TrainingRuntime(state.folder, root=tmp_path, verify_registration=verifier,
            now=lambda: state.now, monotonic=lambda: state.tick, enabled=lambda: state.enabled)
    state.instance = instance
    state.runner = instance()
    state.route = state.runner.actual_transport()
    def lease(resource, registration):
        return {"held": state.lease, "resource": resource, "registration_sha256": registration["registration_sha256"],
                "attempt_id": registration["attempt_id"], "observed_at": state.now.isoformat(),
                "valid_until": (state.now + timedelta(minutes=1)).isoformat()}
    state.lease_check = lease
    state.guard_check = lambda receipt: state.guard
    state.checks = {"actual_transport": state.route, "check_lease": lease, "check_guard": state.guard_check}
    def queues(jobs=None):
        q = {alias: {"resource": resource, "complete": True, "started_at": state.now.isoformat(),
            "finished_at": state.now.isoformat(), "page_counts": [len((jobs or {}).get(alias, []))], "jobs": (jobs or {}).get(alias, [])}
            for alias, resource in state.resources.items()}
        return seal({"schema_version": 1, "task": "T90", "started_at": state.now.isoformat(), "finished_at": state.now.isoformat(),
            "queues": q, "source_sha256": r0.sha(transport.__file__)}, "snapshot_sha256")
    state.queues = queues
    def advance(seconds):
        state.now += timedelta(seconds=seconds)
        state.tick += seconds
    state.advance = advance
    def authorize():
        state.runner.arm()
        state.runner.guard_ready(process_identity={"pid": 123, "started_at": state.now.isoformat()})
        return state.runner.authorize(queues(), check_lease=lease, check_guard=state.guard_check,
                                      execute=True, approve_billable=True)
    state.authorize = authorize
    def upload(split):
        def mutate(request, raw, before_send):
            before_send()
            assert raw == state.raw[split]
            state.calls.append(("upload", split))
            return {"id": "file-" + split, "filename": request["filename"], "purpose": "fine-tune", "bytes": len(raw),
                    "created_at": state.now.timestamp()}
        ack = state.runner.upload(split, mutate, **state.checks)
        response = ack["response"]
        observation = {"method": "GET", "transport": state.route, "response": response,
            "response_sha256": journal.digest(response), "object_id": response["id"], "observed_at": state.now.isoformat(),
            "download": {"method": "GET", "transport": state.route, "object_id": response["id"],
                "observed_at": state.now.isoformat(), "content": state.raw[split]}}
        state.runner.verify_upload(split, observation)
        return ack
    state.upload = upload
    def create(*, estimate=None, normalize=False, mutation_error=None):
        def mutate(request, before_send):
            before_send()
            state.calls.append(("create",))
            raw = deepcopy(request)
            raw["trainingType"] = raw.pop("extra_body")["trainingType"]
            raw.update(id="ftjob-owned", created_at=state.now.timestamp(), status="queued", estimated_finish=estimate,
                       finished_at=None, seed=None)
            if normalize:
                raw["method"]["supervised"]["hyperparameters"]["n_epochs"] = None
            state.job = raw
            if mutation_error:
                raise mutation_error
            return raw
        return state.runner.create(mutate, queues=queues(), **state.checks)
    state.create = create
    def read_job(job_id):
        assert job_id == "ftjob-owned"
        state.calls.append(("get", job_id))
        return {"transport": state.route, "response": deepcopy(state.job)}
    state.read_job = read_job
    def cancel(request, before_send):
        before_send()
        assert request == {"job_id": "ftjob-owned"}
        state.calls.append(("cancel",))
        state.job["status"] = "cancelling"
        return deepcopy(state.job)
    state.cancel = cancel
    def submitted(**kwargs):
        authorize()
        upload("train")
        upload("validation")
        return create(**kwargs)
    state.submitted = submitted
    return state


def test_fixed_lifetime_is_armed_once_and_survives_restart(work):
    arm = work.runner.arm()
    assert work.verifies == 1
    assert runtime.POLICY == {"lifetime_seconds": 82500, "cancel_reserve_seconds": 1800, "admission_seconds": 1200}
    assert transport.timestamp(arm["ends_at"]) - transport.timestamp(arm["armed_at"]) == timedelta(minutes=1375)
    before = (work.folder / "armed.json").read_bytes()
    work.advance(600)
    resumed = work.instance()
    assert resumed._arm() == arm
    with pytest.raises(ValueError, match="already armed"):
        resumed.arm()
    assert (work.folder / "armed.json").read_bytes() == before


@pytest.mark.parametrize("field,value", [("adapter_slot", 2), ("resource_alias", "primary"), ("execution_enabled", True),
                                         ("policy", {**runtime.POLICY, "lifetime_seconds": 172801})])
def test_prospective_contract_changes_refuse_before_arming(work, field, value):
    work.reg[field] = value
    seal(work.reg, "registration_sha256")
    write(work.folder / "registration.json", work.reg)
    with pytest.raises(ValueError):
        work.instance()
    assert not (work.folder / "armed.json").exists()


def test_independent_verifier_failure_writes_no_armed_authority(work):
    work.runner.verify_registration = lambda *a, **kw: (_ for _ in ()).throw(ValueError("missing original evidence"))
    with pytest.raises(ValueError, match="original evidence"):
        work.runner.arm()
    assert not (work.folder / "armed.json").exists()


@pytest.mark.parametrize("execute,approve", [(False, False), (True, False), (False, True)])
def test_g7_is_required_before_admission(work, execute, approve):
    work.runner.arm()
    with pytest.raises(Exception):
        work.runner.authorize(work.queues(), check_guard=work.guard_check, check_lease=work.lease_check,
                              execute=execute, approve_billable=approve)
    assert not (work.folder / "admission.json").exists()


@pytest.mark.parametrize("defect", ["lease", "guard", "enabled", "expired", "source", "payload", "route"])
def test_lost_admission_control_refuses_before_upload_callback(work, defect):
    work.authorize()
    checks = dict(work.checks)
    if defect in {"lease", "guard", "enabled"}:
        setattr(work, defect, False)
    elif defect == "expired":
        work.advance(1200)
    elif defect == "source":
        (work.root / "labs/hc4/training_runtime.py").write_text("changed")
    elif defect == "payload":
        (work.root / work.manifest["files"]["train"]["path"]).write_text("changed")
    else:
        checks["actual_transport"] = {**work.route, "route": "account"}
    with pytest.raises((ValueError, TimeoutError)):
        work.runner.upload("train", lambda *a: pytest.fail("Mutation reached after lost control"), **checks)
    assert not (work.folder / "journal/upload_train/intent.json").exists()


def test_pre_send_deadline_recheck_stops_late_token_without_replay(work):
    work.authorize()
    def late(request, raw, before_send):
        work.advance(1200)
        before_send()
        pytest.fail("Sent after late credential")
    with pytest.raises(ValueError, match="expired"):
        work.runner.upload("train", late, **work.checks)
    assert (work.folder / "journal/upload_train/intent.json").exists()
    assert journal._read(work.folder / "journal/upload_train/error.json")["status"] == "unknown"
    assert work.calls == []


def test_clock_rollback_cannot_extend_same_process_admission(work):
    work.authorize()
    work.tick += 1201
    work.now += timedelta(seconds=1)
    with pytest.raises(ValueError, match="expired"):
        work.runner.upload("train", lambda *a: pytest.fail("Clock rollback extended admission"), **work.checks)


def test_guard_no_create_retirement_prevents_late_dispatch(work):
    work.authorize()
    work.advance(1200)
    result = work.runner.guard_tick()
    assert result["reason"] == "no_job_admitted"
    assert result["no_adapter"] is True
    with pytest.raises(ValueError):
        work.runner.upload("train", lambda *a: pytest.fail("Retired guard admitted upload"), **work.checks)


def test_upload_download_proofs_are_required_and_exact(work):
    work.authorize()
    work.upload("train")
    with pytest.raises(FileNotFoundError):
        work.create()
    assert not any(c[0] == "create" for c in work.calls)
    work.upload("validation")
    proof = work.folder / "upload_train-verified.json"
    value = journal._read(proof)
    value["proof"]["observations"][0]["download"]["content_sha256"] = "a" * 64
    seal(value["proof"], "receipt_sha256")
    seal(value, "receipt_sha256")
    write(proof, value)
    with pytest.raises(ValueError):
        work.create()
    assert not any(c[0] == "create" for c in work.calls)


def test_success_path_uses_first_uploads_and_preserves_independent_guard_ownership(work):
    work.submitted(estimate=(work.now + timedelta(hours=4)).timestamp())
    assert [c[0] for c in work.calls] == ["upload", "upload", "create"]
    assert work.runner.owned_job_contract()["job_id"] == "ftjob-owned"
    for repeat in (lambda: work.upload("train"), lambda: work.create()):
        with pytest.raises((FileExistsError, journal.AlreadyAttempted)):
            repeat()
    assert [c[0] for c in work.calls].count("create") == 1
    work.advance(3600)
    work.job.update(status="succeeded", finished_at=work.now.timestamp(), fine_tuned_model="adapter-fixture")
    result = work.instance().guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert result["reason"] == "succeeded" and result["requires_validation"] is True and result["adapter_selected"] is False
    assert result["no_adapter"] is False


def test_first_estimate_immediately_cancels_without_waiting_for_horizon(work):
    beyond = (work.now + timedelta(hours=49)).timestamp()
    work.submitted(estimate=beyond)
    result = work.instance().guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert result == {"state": "cancellation_requested", "reason": "horizon_exceeded", "job_id": "ftjob-owned", "no_adapter": True}
    first = (work.folder / "first-estimate.json").read_bytes()
    work.job["estimated_finish"] = (work.now + timedelta(hours=2)).timestamp()
    assert work.runner.guard_tick(read_job=work.read_job, cancel_job=work.cancel)["state"] == "awaiting_terminal"
    assert (work.folder / "first-estimate.json").read_bytes() == first
    assert work.calls.count(("cancel",)) == 1
    work.job.update(status="cancelled", finished_at=work.now.timestamp())
    assert work.runner.guard_tick(read_job=work.read_job)["no_adapter"] is True


def test_first_estimate_can_arrive_after_creation_but_is_never_replaced(work):
    work.submitted()
    assert not (work.folder / "first-estimate.json").exists()
    work.job["estimated_finish"] = (work.now + timedelta(hours=3)).timestamp()
    work.runner.guard_tick(read_job=work.read_job)
    first = journal._read(work.folder / "first-estimate.json")
    assert first["origin"]["kind"] == "observation"
    work.job["estimated_finish"] = (work.now + timedelta(hours=55)).timestamp()
    result = work.runner.guard_tick(read_job=work.read_job)
    assert result["state"] == "monitoring"
    assert result["first_estimated_finish"] == first["estimated_finish"]


def test_rehashed_first_estimate_must_still_match_original_service_receipt(work):
    work.submitted(estimate=(work.now + timedelta(hours=49)).timestamp())
    path = work.folder / "first-estimate.json"
    first = journal._read(path)
    first["estimated_finish"] = (work.now + timedelta(hours=1)).timestamp()
    seal(first, "receipt_sha256")
    write(path, first)
    with pytest.raises(ValueError, match="original raw"):
        work.runner.guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert ("cancel",) not in work.calls


def test_service_normalization_preserves_cleanup_but_never_recipe_acceptance(work):
    work.submitted(normalize=True)
    assert (work.folder / "accepted-identity.json").exists()
    with pytest.raises(ValueError, match="hyperparameter"):
        work.runner.owned_job_contract()
    work.enabled = False
    result = work.runner.guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert result["reason"] == "recipe_mismatch"
    assert work.calls.count(("cancel",)) == 1


def test_guard_cancels_at_fixed_trigger_and_never_extends_after_restart(work):
    work.submitted()
    work.advance(runtime.POLICY["lifetime_seconds"] - runtime.POLICY["cancel_reserve_seconds"])
    resumed = work.instance()
    assert resumed.guard_tick(read_job=work.read_job, cancel_job=work.cancel)["reason"] == "lifetime_cancel"
    work.advance(1800)
    result = resumed.guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert result["reason"] == "cleanup_unconfirmed_deadline"
    assert result["no_adapter"] is True
    assert work.calls.count(("cancel",)) == 1


def test_uncertain_cancellation_is_never_replayed(work):
    work.submitted(estimate=(work.now + timedelta(hours=49)).timestamp())
    def lost(request, before_send):
        before_send()
        work.calls.append(("cancel",))
        raise TimeoutError("uncertain send")
    with pytest.raises(TimeoutError):
        work.runner.guard_tick(read_job=work.read_job, cancel_job=lost)
    result = work.instance().guard_tick(read_job=work.read_job, cancel_job=lambda *a: pytest.fail("Cancel retried"))
    assert result["state"] == "awaiting_terminal" and work.calls.count(("cancel",)) == 1


def test_unknown_create_is_get_reconciled_by_guard_without_create_replay(work):
    with pytest.raises(TimeoutError):
        work.submitted(estimate=(work.now + timedelta(hours=49)).timestamp(), mutation_error=TimeoutError("lost response"))
    def discover(request):
        raw = deepcopy(work.job)
        return {"enumeration_complete": True, "observations": [{"method": "GET", "transport": work.route,
            "object_id": raw["id"], "response": raw, "response_sha256": journal.digest(raw), "observed_at": work.now.isoformat()}]}
    result = work.instance().guard_tick(read_job=work.read_job, cancel_job=work.cancel, discover_job=discover)
    assert result["reason"] == "horizon_exceeded"
    assert work.calls.count(("create",)) == 1 and work.calls.count(("cancel",)) == 1


@pytest.mark.parametrize("complete,count", [(False, 1), (True, 0), (True, 2)])
def test_incomplete_or_ambiguous_unknown_create_never_becomes_cleanup_authority(work, complete, count):
    with pytest.raises(TimeoutError):
        work.submitted(mutation_error=TimeoutError("lost response"))
    def discover(request):
        observations = []
        for index in range(count):
            raw = {**work.job, "id": "ftjob-match" + str(index)}
            observations.append({"method": "GET", "transport": work.route, "object_id": raw["id"],
                "response": raw, "response_sha256": journal.digest(raw), "observed_at": work.now.isoformat()})
        return {"enumeration_complete": complete, "observations": observations}
    result = work.runner.guard_tick(discover_job=discover, cancel_job=lambda *a: pytest.fail("Unknown ownership cancelled"))
    assert result["state"].startswith("unresolved_")
    assert not (work.folder / "journal/create_job/resolution.json").exists()


def test_corrupt_acknowledgment_is_preserved_and_never_auto_repaired(work):
    work.submitted()
    path = work.folder / "journal/create_job/accepted.json"
    path.write_text('{"status":')
    before = path.read_bytes()
    with pytest.raises(ValueError):
        work.instance().guard_tick(discover_job=lambda *a: pytest.fail("Corrupt ack auto-recovered"), read_job=work.read_job)
    assert path.read_bytes() == before


@pytest.mark.parametrize("field,value", [("id", "ftjob-foreign"), ("created_at", 1), ("suffix", "fsi-foreign")])
def test_guard_get_cannot_cancel_a_foreign_incarnation(work, field, value):
    work.submitted()
    # This stop estimate is first seen in the GET, so ownership must pass
    # before it can authorize cancellation. An accepted stop needs no GET.
    work.job["estimated_finish"] = (work.now + timedelta(hours=49)).timestamp()
    work.job[field] = value
    with pytest.raises(ValueError):
        work.runner.guard_tick(read_job=work.read_job, cancel_job=lambda *a: pytest.fail("Foreign cancellation"))
    assert not (work.folder / "journal/cancel_job/intent.json").exists()


def test_asserted_peer_contract_cannot_authorize_overlap(work):
    work.runner.arm()
    work.runner.guard_ready(process_identity={"pid": 123, "started_at": work.now.isoformat()})
    asserted = {"task": "T90", "adapter_slot": 5, "job_id": "ftjob-asserted"}
    with pytest.raises(ValueError, match="accepted journal"):
        work.runner.authorize(work.queues(), check_guard=work.guard_check, check_lease=work.lease_check,
            execute=True, approve_billable=True, owned_jobs={"primary": asserted})
    assert not (work.folder / "admission.json").exists()


def test_peer_contract_reproduces_accepted_journal_and_refuses_foreign_path(work):
    work.submitted()
    owned = work.runner.owned_job_contract()
    assert work.runner._peer_contract(owned) == owned
    altered = deepcopy(owned)
    altered["runtime_evidence"]["acceptance_sha256"] = "b" * 64
    with pytest.raises(ValueError, match="evidence changed"):
        work.runner._peer_contract(altered)
    altered = deepcopy(owned)
    altered["runtime_evidence"]["directory"] = "../outside"
    with pytest.raises(ValueError, match="left the source"):
        work.runner._peer_contract(altered)


def test_slot_seven_cannot_treat_an_active_slot_five_contract_as_terminal(work):
    work.submitted()
    owned = work.runner.owned_job_contract()
    with pytest.raises(ValueError, match="terminal receipt"):
        work.runner._peer_contract(owned, require_terminal=True)


def test_create_requires_a_second_fresh_complete_queue_after_uploads(work):
    work.authorize()
    old = work.queues()
    work.upload("train")
    work.upload("validation")
    work.advance(61)
    with pytest.raises(ValueError, match="stale"):
        work.runner.create(lambda *a: pytest.fail("Stale queue admitted create"), queues=old, **work.checks)
    assert not (work.folder / "journal/create_job/intent.json").exists()


def test_pre_send_queue_age_is_checked_after_credential_delay(work):
    work.authorize()
    work.upload("train")
    work.upload("validation")
    def delayed(request, before_send):
        work.advance(61)
        before_send()
        pytest.fail("Queue expired while obtaining token")
    with pytest.raises(ValueError, match="stale"):
        work.runner.create(delayed, queues=work.queues(), **work.checks)
    assert (work.folder / "journal/create_job/intent.json").exists()
    assert not (work.folder / "journal/create_job/accepted.json").exists()


@pytest.mark.parametrize("phase", ["authorize", "create"])
def test_queue_callback_runs_after_slow_peer_verification_and_persists_exact_snapshot(work, monkeypatch, phase):
    if phase == "create":
        work.authorize()
        work.upload("train")
        work.upload("validation")
    else:
        work.runner.arm()
        work.runner.guard_ready(process_identity={"pid": 123, "started_at": work.now.isoformat()})
    order, captured = [], []
    peers = work.runner._peers
    def slow_peers(*args):
        order.append("peer verification")
        work.advance(90)
        return peers(*args)
    monkeypatch.setattr(work.runner, "_peers", slow_peers)
    def queue_capture():
        order.append("queue capture")
        captured.append(work.queues())
        return captured[0]
    if phase == "authorize":
        result = work.runner.authorize(queue_capture, check_guard=work.guard_check, check_lease=work.lease_check,
            execute=True, approve_billable=True)
        assert result["queues"] == captured[0]
        assert result["queue_decision"]["snapshot_sha256"] == captured[0]["snapshot_sha256"]
    else:
        def mutate(request, before_send):
            before_send()
            order.append("create dispatch")
            raw = deepcopy(request)
            raw["trainingType"] = raw.pop("extra_body")["trainingType"]
            raw.update(id="ftjob-owned", created_at=work.now.timestamp(), status="queued",
                       estimated_finish=None, finished_at=None, seed=None)
            return raw
        work.runner.create(mutate, queues=queue_capture, **work.checks)
        request = journal._read(work.folder / "create-request.json")
        assert request["queues"] == captured[0]
    assert order == ["peer verification", "queue capture"] + (["create dispatch"] if phase == "create" else [])


@pytest.mark.parametrize("phase", ["authorize", "create"])
@pytest.mark.parametrize("defect", ["timeout", "not-object", "expired", "lease", "guard", "disabled"])
def test_queue_callback_failure_or_lost_admission_never_records_create_intent(work, phase, defect):
    if phase == "create":
        work.authorize()
        work.upload("train")
        work.upload("validation")
    else:
        work.runner.arm()
        work.runner.guard_ready(process_identity={"pid": 123, "started_at": work.now.isoformat()})
    def queue_capture():
        if defect == "timeout":
            raise TimeoutError("Bounded queue read failed")
        if defect == "not-object":
            return []
        if defect == "expired":
            work.advance(1201)
        elif defect == "lease":
            work.lease = False
        elif defect == "guard":
            work.guard = False
        elif defect == "disabled":
            work.enabled = False
        return work.queues()
    with pytest.raises((ValueError, TimeoutError)):
        if phase == "authorize":
            work.runner.authorize(queue_capture, check_guard=work.guard_check, check_lease=work.lease_check,
                execute=True, approve_billable=True)
        else:
            work.runner.create(lambda *a: pytest.fail("Invalid queue/admission dispatched create"),
                queues=queue_capture, **work.checks)
    assert not (work.folder / "journal/create_job/intent.json").exists()
    if phase == "authorize":
        assert not (work.folder / "admission.json").exists()
    else:
        assert not (work.folder / "create-request.json").exists()


def test_queue_callback_is_not_reinvoked_when_token_delay_expires_its_snapshot(work):
    work.authorize()
    work.upload("train")
    work.upload("validation")
    captured = []
    def queue_capture():
        captured.append(work.queues())
        return captured[-1]
    def delayed(request, before_send):
        work.advance(61)
        before_send()
        pytest.fail("Queue expired while obtaining token")
    with pytest.raises(ValueError, match="stale"):
        work.runner.create(delayed, queues=queue_capture, **work.checks)
    assert len(captured) == 1
    assert journal._read(work.folder / "create-request.json")["queues"] == captured[0]
    assert (work.folder / "journal/create_job/intent.json").exists()
    assert not (work.folder / "journal/create_job/accepted.json").exists()


@pytest.mark.parametrize("delay", [61, 1200])
def test_slow_cached_lease_receipt_cannot_authorize_post_after_its_expiry(work, delay):
    work.authorize()
    at_send = []
    def delayed_lease(resource, registration):
        receipt = work.lease_check(resource, registration)
        if at_send:
            work.advance(delay)
        return receipt
    def mutation(request, raw, before_send):
        at_send.append(True)
        before_send()
        pytest.fail("An expired cached lease admitted a POST")
    checks = {**work.checks, "check_lease": delayed_lease}
    with pytest.raises(ValueError, match="lease|admission expired"):
        work.runner.upload("train", mutation, **checks)
    assert at_send == [True]
    assert (work.folder / "journal/upload_train/intent.json").exists()
    assert not (work.folder / "journal/upload_train/accepted.json").exists()


def test_slow_guard_with_new_lease_still_cannot_extend_admission_at_send(work):
    work.authorize()
    at_send = []
    def delayed_guard(receipt):
        if at_send:
            work.advance(1200)
        return True
    def mutation(request, raw, before_send):
        at_send.append(True)
        before_send()
        pytest.fail("Slow live guard check extended admission")
    checks = {**work.checks, "check_guard": delayed_guard}
    with pytest.raises(ValueError, match="admission expired during live checks"):
        work.runner.upload("train", mutation, **checks)
    assert at_send == [True]
    assert not (work.folder / "journal/upload_train/accepted.json").exists()


def test_slow_admission_checks_do_not_make_a_stale_queue_appear_current(work):
    work.runner.arm()
    work.runner.guard_ready(process_identity={"pid": 123, "started_at": work.now.isoformat()})
    calls = []
    def lease(resource, registration):
        calls.append(True)
        if len(calls) == 2:
            work.advance(61)
        return work.lease_check(resource, registration)
    with pytest.raises(ValueError, match="stale"):
        work.runner.authorize(work.queues, check_guard=work.guard_check, check_lease=lease,
            execute=True, approve_billable=True)
    assert not (work.folder / "admission.json").exists()


def test_lost_upload_ack_cannot_be_replayed_or_used_without_download(work):
    work.authorize()
    def lost(request, raw, before_send):
        before_send()
        raise TimeoutError("upload response lost")
    with pytest.raises(TimeoutError):
        work.runner.upload("train", lost, **work.checks)
    with pytest.raises((FileExistsError, journal.AlreadyAttempted)):
        work.upload("train")
    with pytest.raises(FileNotFoundError):
        work.create()
    assert not any(c[0] == "create" for c in work.calls)


def test_guard_does_not_claim_cleanup_when_unknown_create_reaches_fixed_end(work):
    with pytest.raises(TimeoutError):
        work.submitted(mutation_error=TimeoutError("lost response"))
    work.advance(runtime.POLICY["lifetime_seconds"])
    result = work.instance().guard_tick(cancel_job=lambda *a: pytest.fail("Blind cancel after unknown create"))
    assert result["reason"] == "cleanup_unconfirmed_unknown_create" and result["no_adapter"] is True


def test_success_after_cancel_trigger_is_not_adapter_authority(work):
    work.submitted()
    work.advance(runtime.POLICY["lifetime_seconds"] - runtime.POLICY["cancel_reserve_seconds"])
    cancelled = work.runner.guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert cancelled["state"] == "cancellation_requested"
    work.advance(0.25 * 3600)
    work.job.update(status="succeeded", finished_at=work.now.timestamp(), fine_tuned_model="late-adapter")
    result = work.runner.guard_tick(read_job=work.read_job)
    assert result["no_adapter"] is True and result["requires_validation"] is False
    assert work.calls.count(("cancel",)) == 1


def test_guard_rejects_account_route_even_for_same_job_id(work):
    work.submitted()
    work.job["estimated_finish"] = (work.now + timedelta(hours=49)).timestamp()
    def wrong_route(job_id):
        return {"transport": {**work.route, "route": "account"}, "response": work.job}
    with pytest.raises(ValueError, match="project route"):
        work.runner.guard_tick(read_job=wrong_route, cancel_job=lambda *a: pytest.fail("Wrong-route cleanup"))
    assert not (work.folder / "journal/cancel_job/intent.json").exists()


def test_receipts_keep_resource_identities_as_hashes(work):
    work.submitted()
    text = "\n".join(path.read_text() for path in work.folder.rglob("*.json"))
    assert "/fixture/secondary" not in text and ".services.ai.azure.com" not in text


@pytest.mark.parametrize("trigger", ["estimate", "fixed_time"])
def test_get_failure_does_not_disable_due_exact_job_cancellation(work, trigger):
    work.submitted(estimate=(work.now + timedelta(hours=49)).timestamp() if trigger == "estimate" else None)
    if trigger == "fixed_time":
        work.advance(runtime.POLICY["lifetime_seconds"] - runtime.POLICY["cancel_reserve_seconds"])
    def unavailable(job_id):
        assert job_id == "ftjob-owned"
        raise TimeoutError("sensitive service message must not be logged")
    result = work.runner.guard_tick(read_job=unavailable, cancel_job=work.cancel)
    assert result["state"] == "cancellation_requested" and work.calls.count(("cancel",)) == 1
    assert not list((work.folder / "read-errors").glob("*.json"))
    result = work.instance().guard_tick(read_job=unavailable, cancel_job=lambda *a: pytest.fail("Cancel replay"))
    assert result["state"] == "awaiting_terminal"
    errors = list((work.folder / "read-errors").glob("*.json"))
    assert len(errors) == 1
    assert all("sensitive service message" not in path.read_text() for path in errors)


def test_read_error_at_hard_end_remains_unconfirmed_and_replays_exact_error_evidence(work):
    work.submitted()
    work.advance(runtime.POLICY["lifetime_seconds"])
    def unavailable(job_id):
        raise TimeoutError("unavailable")
    result = work.runner.guard_tick(read_job=unavailable)
    assert result["reason"] == "cleanup_unconfirmed_read_error" and result["service_status"] is None
    assert work.instance().guard_tick() == result
    origin = work.folder / result["origin"]["path"]
    origin.unlink()
    with pytest.raises(FileNotFoundError):
        work.instance().guard_tick()


def test_terminal_success_replays_its_raw_evidence_before_guard_stops(work):
    work.submitted()
    work.advance(3600)
    work.job.update(status="succeeded", finished_at=work.now.timestamp())
    result = work.runner.guard_tick(read_job=work.read_job)
    assert work.instance().guard_tick() == result
    path = work.folder / "terminal.json"
    terminal = journal._read(path)
    terminal["service_status"] = "cancelled"
    seal(terminal, "receipt_sha256")
    write(path, terminal)
    with pytest.raises(ValueError, match="raw service evidence"):
        work.instance().guard_tick()
    with pytest.raises(ValueError, match="raw service evidence"):
        work.runner.owned_job_contract()


def test_rehashed_false_terminal_cannot_stop_guard_for_an_active_job(work):
    work.submitted()
    work.runner.guard_tick(read_job=work.read_job)
    observation_path = next((work.folder / "observations").glob("*.json"))
    observation = journal._read(observation_path)
    # Construct the candidate marker through the real writer, then lie only in
    # the conclusion. The retained raw GET is still queued.
    terminal = work.runner._terminal("succeeded", raw=work.job, no_adapter=False,
        origin={"path": observation_path.relative_to(work.folder).as_posix(), "receipt_sha256": observation["receipt_sha256"]}, at=work.now)
    assert terminal["service_status"] == "queued"
    with pytest.raises(ValueError, match="Active job"):
        work.instance().guard_tick()


def test_no_job_terminal_cannot_hide_a_later_create_intent(work):
    work.authorize()
    work.advance(1200)
    result = work.runner.guard_tick()
    assert work.instance().guard_tick() == result
    path = work.folder / "journal/create_job/intent.json"
    path.parent.mkdir(parents=True)
    path.write_text("unexpected")
    with pytest.raises(ValueError, match="no-intent"):
        work.instance().guard_tick()


def test_upload_buffer_substitution_after_hash_check_is_refused_before_intent(work, monkeypatch):
    work.authorize()
    target = work.root / work.manifest["files"]["train"]["path"]
    original = Path.read_bytes
    reads = []
    def substituted(path):
        if path == target:
            reads.append(1)
            # _before_mutation's bindings, then upload's bindings, then the
            # actual byte buffer. Return original bytes to both hash checks.
            if len(reads) == 3:
                return b'{"messages": [{"role":"user","content":"replaced"}]}\n'
        return original(path)
    monkeypatch.setattr(Path, "read_bytes", substituted)
    with pytest.raises(ValueError, match="Actual upload buffer"):
        work.runner.upload("train", lambda *a: pytest.fail("Unregistered buffer dispatched"), **work.checks)
    assert len(reads) == 3
    assert not (work.folder / "journal/upload_train/intent.json").exists()


def test_first_forecast_survives_crash_between_raw_get_and_estimate_receipt(work, monkeypatch):
    work.submitted()
    work.job["estimated_finish"] = (work.now + timedelta(hours=49)).timestamp()
    original = work.runner._first_estimate
    def interrupted(raw, *, observed_at, origin):
        if origin["kind"] == "observation":
            raise RuntimeError("process exited after persisting raw GET")
        return original(raw, observed_at=observed_at, origin=origin)
    monkeypatch.setattr(work.runner, "_first_estimate", interrupted)
    with pytest.raises(RuntimeError, match="persisting raw"):
        work.runner.guard_tick(read_job=work.read_job)
    assert len(list((work.folder / "observations").glob("*.json"))) == 1
    assert not (work.folder / "first-estimate.json").exists()
    work.job["estimated_finish"] = (work.now + timedelta(hours=1)).timestamp()
    result = work.instance().guard_tick(read_job=work.read_job, cancel_job=work.cancel)
    assert result["reason"] == "horizon_exceeded"
    assert journal._read(work.folder / "first-estimate.json")["estimated_finish"] == (work.now + timedelta(hours=49)).timestamp()


def test_missing_guard_observation_cannot_select_a_later_forecast(work):
    work.submitted()
    work.runner.guard_tick(read_job=work.read_job)
    first_path = next((work.folder / "observations").glob("*.json"))
    work.runner.guard_tick(read_job=work.read_job)
    first_path.unlink()
    with pytest.raises(ValueError, match="gap"):
        work.instance().guard_tick(read_job=work.read_job, cancel_job=lambda *a: pytest.fail("Broken history admitted mutation"))


def test_real_registration_payload_and_runtime_arm_integrate(tmp_path, monkeypatch, prepared_input):
    """Only original R1 evidence and local Settings are substituted here."""
    from labs.hc4 import training_registration as registration, training_payload as payload
    from labs.hc4.tests.test_training_transport import settings
    original_root = Path(registration.__file__).resolve().parents[2]
    for relative in registration.SOURCES:
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((original_root / relative).read_bytes())
    price = tmp_path / registration.PRICE_PATH
    price.parent.mkdir(parents=True, exist_ok=True)
    price.write_bytes((original_root / registration.PRICE_PATH).read_bytes())
    def configured(path):
        alias = {".env": "primary", ".env.round3-secondary": "secondary"}[Path(path).name]
        return settings(alias)
    monkeypatch.setattr(transport.Settings, "load", configured)
    monkeypatch.setattr(transport, "make_transport", lambda *a, **k: pytest.fail("Offline integration built a cloud client"))
    resources = {alias: transport.bind_resource(alias, settings(alias)) for alias in ("primary", "secondary")}
    admission, _, _, verified_calls = prepared_input(pack="b-code", rung="sft")
    payload_folder = tmp_path / "outputs/actual-payload"
    manifest = payload.prepare(admission, payload_folder,
        resource_hashes={alias: value["account_sha256"] for alias, value in resources.items()}, root=tmp_path)
    assert payload.verify(payload_folder / "payload-manifest.json", root=tmp_path) == manifest
    operation = tmp_path / "outputs/actual-registration"
    reg = registration.prepare(payload_folder / "payload-manifest.json", operation,
        attempt_id="runtime-integration-90a", suffix="fsi-hc4-runtime-integration", root=tmp_path)
    assert registration.verify(operation / "registration.json", root=tmp_path) == reg
    runner = runtime.TrainingRuntime(operation, root=tmp_path, verify_registration=registration.verify, enabled=lambda: True)
    armed = runner.arm()
    ready = runner.guard_ready(process_identity={"pid": 456, "started_at": datetime.now(UTC).isoformat()})
    assert ready["armed_sha256"] == armed["receipt_sha256"]
    assert reg["adapter_slot"] == 5 and runner.actual_transport()["resource_sha256"] == resources["primary"]["account_sha256"]
    assert len(verified_calls) >= 6
    assert not (operation / "journal").exists()
