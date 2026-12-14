"""Validation continuations use exact unselected artifacts and ordinary owners."""
from copy import deepcopy
from dataclasses import replace
import hashlib

import pytest

from labs.round3 import measurement_host as h
from labs.round3.tests.test_measurement_host import world, run, stop_on_ready


CID = "a-extract-e1-lr03-bs1-r1"
OP = "a-extract-e1-resume-01"


@pytest.fixture
def continuation(world, monkeypatch):
    from labs.round3 import validation_resume
    options = deepcopy(world.selected["request_options"])
    world.put(h.recovery_validation.REGISTRATION, {
        "task": "T83", "inputs": {pack: {} for pack in h.evaluate.PACKS},
        "request_options": {pack: options for pack in h.evaluate.PACKS}})
    monkeypatch.setattr(h.evaluate, "registration", lambda value: value)
    reference = world.put(
        f"evidence/round3/recovery/bs1-r1/validation/{CID}/continuations/{OP}/registration.json",
        {"task": "T83", "kind": "round3-validation-continuation", "candidate_id": CID})
    training_refs = {key: world.put(
        f"evidence/round3/recovery/bs1-r1/training/{CID}/{filename}", {"fixture": key})
        for key, filename in (("intent", "intent.json"), ("admission", "submit.json"),
                              ("status", "status.json"), ("summary", "summary.json"))}
    for source in h.VALIDATION_SOURCES:
        world.put(source, ("# fixture " + source).encode(), raw=True)
    candidate = {"candidate_id": CID, "model": deepcopy(world.selected["model"]),
        "request_options": options,
        "latest_delete_by_epoch": 1797795000.,
        "artifact_files": {reference["path"]: reference["sha256"],
            **{ref["path"]: ref["sha256"] for ref in training_refs.values()}}}
    lineage = {"status": {"id": "ftjob-fixture", "status": "succeeded",
        "fine_tuned_model": candidate["model"]["name"]},
        "lineage": {"candidate_id": CID, "job_id": "ftjob-fixture", "model": candidate["model"]["name"]},
        "training_references": training_refs}
    calls, batch_calls = [], []
    def metadata(settings, pack, actual_reference, *, root):
        calls.append((settings, pack, actual_reference, root))
        assert actual_reference == reference
        return deepcopy(candidate)
    def checked(candidate_id, *, root, settings):
        if settings != world.settings:
            raise ValueError("Fixture rejects a foreign training account")
        assert candidate_id == CID and root == world.root
        return deepcopy(lineage)
    def no_selection(*a, **kw):
        raise AssertionError("Validation hosting must not require epoch selection")
    def committed_dependencies(root, references):
        batch_calls.append(deepcopy(references))
        for relative, expected in references.items():
            if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
                raise ValueError("Validation continuation dependency changed")
        return dict(references)
    monkeypatch.setattr(validation_resume, "validation_artifact", metadata)
    monkeypatch.setattr(validation_resume, "committed_dependencies", committed_dependencies)
    monkeypatch.setattr(h.candidate_lineage, "checked_training", checked)
    monkeypatch.setattr(h.heldout, "_selection", no_selection)
    monkeypatch.setattr(h, "artifact", world.original_artifact)
    world.continuation_reference = reference
    world.continuation_candidate = candidate
    world.continuation_lineage = lineage
    world.continuation_calls = calls
    world.continuation_batch_calls = batch_calls
    return world


def artifact(world, **kwargs):
    return h.artifact(world.settings, "a-extract", "validation", None,
        validation_reference=world.continuation_reference, root=world.root, **kwargs)


def prepare(world, **kwargs):
    return h.prepare(world.settings, "a-extract", "validation", operation_id=OP,
        workload=world.workload, validation_reference=world.continuation_reference,
        root=world.root, **kwargs)


def test_unselected_successful_candidate_has_separate_committed_reference(continuation):
    result = artifact(continuation)
    assert result["selection_reference"] is None
    assert result["validation_reference"] == continuation.continuation_reference
    assert result["candidate_id"] == CID
    assert result["latest_delete_by_epoch"] == 1797795000.
    assert result["model"] == continuation.continuation_candidate["model"]
    assert set(continuation.continuation_candidate["artifact_files"]) <= set(result["artifact_files"])
    assert len(continuation.continuation_calls) == 1
    assert continuation.continuation_batch_calls == [continuation.continuation_candidate["artifact_files"]]
    assert continuation.calls == []


@pytest.mark.parametrize("selection,reference", [(None, None), ({"path": "selection.json"}, {})])
def test_missing_continuation_or_selection_cannot_authorize_host(continuation, selection, reference):
    with pytest.raises(ValueError, match="continuation registration"):
        h.artifact(continuation.settings, "a-extract", "validation", selection,
            validation_reference=reference, root=continuation.root)
    assert continuation.continuation_calls == [] and continuation.calls == []


@pytest.mark.parametrize("role", ["round1", "round2", "round3", "oss120b", "frontier"])
def test_continuation_does_not_bypass_selected_or_comparator_routes(continuation, role):
    with pytest.raises(ValueError, match="Only a validation host"):
        h.artifact(continuation.settings, "a-extract", role, None,
            validation_reference=continuation.continuation_reference, root=continuation.root)


@pytest.mark.parametrize("defect", ["candidate", "options", "model", "format", "status",
                                  "lineage_candidate", "lineage_job", "lineage_model",
                                  "registration_dependency", "training_dependency", "changed_dependency"])
def test_continuation_cannot_change_model_recipe_or_committed_training(continuation, defect):
    candidate, lineage = continuation.continuation_candidate, continuation.continuation_lineage
    if defect == "candidate": candidate["candidate_id"] = "b-extract-e1-lr03-bs1-r1"
    elif defect == "options": candidate["request_options"]["temperature"] = 0
    elif defect == "model": candidate["model"]["name"] += "-different"
    elif defect == "format": candidate["model"]["format"] = "OpenAI"
    elif defect == "status": lineage["status"]["status"] = "failed"
    elif defect == "lineage_candidate": lineage["lineage"]["candidate_id"] = "b-extract-e1-lr03-bs1-r1"
    elif defect == "lineage_job": lineage["lineage"]["job_id"] = "ftjob-different"
    elif defect == "lineage_model": lineage["lineage"]["model"] += "-different"
    elif defect == "registration_dependency":
        candidate["artifact_files"].pop(continuation.continuation_reference["path"])
    elif defect == "training_dependency":
        candidate["artifact_files"].pop(lineage["training_references"]["intent"]["path"])
    else:
        (continuation.root / lineage["training_references"]["intent"]["path"]).write_bytes(b"{}")
    with pytest.raises(ValueError):
        artifact(continuation)
    assert continuation.calls == []


def test_continuation_rechecks_exact_mapped_training_account(continuation):
    foreign = replace(continuation.settings, account_name="foreign-fixture")
    with pytest.raises(ValueError, match="foreign training account"):
        h.artifact(foreign, "a-extract", "validation", None,
            validation_reference=continuation.continuation_reference, root=continuation.root)
    assert continuation.calls == []


def test_one_continuation_registration_cannot_authorize_another_host_operation(continuation):
    with pytest.raises(ValueError, match="unique operation ID"):
        h.prepare(continuation.settings, "a-extract", "validation", operation_id="another-host",
            workload=continuation.workload, validation_reference=continuation.continuation_reference,
            root=continuation.root)
    assert continuation.calls == []


def test_validation_spec_rebuild_rechecks_registration_and_helper_source(continuation):
    spec = prepare(continuation)
    reference = h.publish(spec, root=continuation.root)
    assert h.load_spec(continuation.settings, reference, root=continuation.root) == spec
    assert set(h.VALIDATION_SOURCES) <= set(spec["source_hashes"])
    registration = continuation.root / continuation.continuation_reference["path"]
    registration.write_bytes(b"{}")
    with pytest.raises(ValueError, match="dependency changed"):
        h.load_spec(continuation.settings, reference, root=continuation.root)
    assert continuation.calls == []


def test_validation_uses_same_guard_cleanup_and_never_reuses_closed_name(continuation):
    reference = h.publish(prepare(continuation), root=continuation.root)
    result = run(continuation, stop_on_ready(continuation, operation=OP), reference=reference)
    assert result["status"] == "deleted" and result["role"] == "validation"
    assert result["candidate_id"] == CID and result["delete_by_epoch"] == 24400.
    assert not continuation.resources
    with pytest.raises(ValueError, match="cannot be reused"):
        run(continuation, reference=reference)
    assert [method for method, _ in continuation.calls].count("PUT") == 1
    assert [method for method, _ in continuation.calls].count("DELETE") == 1


def test_validation_source_change_fences_dispatch_and_keeps_exact_cleanup(continuation):
    reference = h.publish(prepare(continuation), root=continuation.root)
    def check():
        (continuation.root / h.VALIDATION_SOURCES[0]).write_bytes(b"# changed")
        with pytest.raises(ValueError, match="source changed"):
            h.identity(continuation.settings, OP, root=continuation.root)
    result = run(continuation, stop_on_ready(continuation, check, operation=OP), reference=reference)
    assert result["status"] == "deleted" and not continuation.resources


def test_freshness_covers_bounded_lookup_and_poll_without_extending_deadline(continuation):
    reference = h.publish(prepare(continuation), root=continuation.root)
    observations = []
    def check():
        intent, state = h.checked_state(continuation.settings, OP, root=continuation.root)
        deadline = intent["delete_by_epoch"]
        heartbeat = state["heartbeat_epoch"]
        continuation.ticks[0] += h.host.LOOKUP_TIMEOUT + h.POLL_SECONDS
        assert continuation.ticks[0] - heartbeat == h.HEARTBEAT_MAX_AGE - h.HEARTBEAT_MARGIN
        assert h.identity(continuation.settings, OP, root=continuation.root)["model"] == intent["model"]
        continuation.ticks[0] += h.HEARTBEAT_MARGIN + 1
        with pytest.raises(ValueError, match="stale"):
            h.identity(continuation.settings, OP, root=continuation.root)
        assert h.checked_state(continuation.settings, OP, root=continuation.root)[0]["delete_by_epoch"] == deadline
        observations.append(deadline)
    result = run(continuation, stop_on_ready(continuation, check, operation=OP), reference=reference)
    assert result["status"] == "deleted" and observations == [24400.]
    assert result["delete_by_epoch"] == observations[0]


@pytest.mark.parametrize("limit", [None, True, 0, float("nan"), float("inf")])
def test_validation_requires_finite_positive_q80_boundary(continuation, limit):
    continuation.continuation_candidate["latest_delete_by_epoch"] = limit
    with pytest.raises(ValueError, match="Q80 deletion boundary"):
        artifact(continuation)


def test_expired_q80_admission_starts_neither_guard_nor_host(continuation):
    continuation.continuation_candidate["latest_delete_by_epoch"] = 24399.
    reference = h.publish(prepare(continuation), root=continuation.root)
    with pytest.raises(ValueError, match="fixed Q80"):
        h.guard(continuation.settings, reference, root=continuation.root, sleep=continuation.sleep)
    with pytest.raises(ValueError, match="fixed Q80"):
        run(continuation, reference=reference)
    public = h.paths(OP, root=continuation.root)[1]
    assert not (public / "guard-intent.json").exists()
    assert not (public / "intent.json").exists()
    assert continuation.calls == []


@pytest.mark.parametrize("lookup_number", [1, 2])
def test_crossing_q80_boundary_during_lookup_prevents_put(continuation, monkeypatch, lookup_number):
    continuation.continuation_candidate["latest_delete_by_epoch"] = 24400.
    reference = h.publish(prepare(continuation), root=continuation.root)
    original_get, calls = h.get, []
    def delayed(settings, name, runner=None):
        value = original_get(settings, name, runner)
        calls.append(name)
        if len(calls) == lookup_number:
            continuation.ticks[0] += 1
        return value
    monkeypatch.setattr(h, "get", delayed)
    with pytest.raises(ValueError, match="fixed Q80"):
        run(continuation, reference=reference)
    assert not any(method == "PUT" for method, _ in continuation.calls)
    public = h.paths(OP, root=continuation.root)[1]
    if lookup_number == 1:
        assert not (public / "intent.json").exists()
    else:
        state = h.read(public / "state.json")
        assert state["status"] == "never_created" and state["put_dispatched"] is False
        assert state["delete_by_epoch"] == state["latest_delete_by_epoch"] == 24400.


def test_exact_q80_boundary_retains_original_deadline_and_cleanup(continuation):
    continuation.continuation_candidate["latest_delete_by_epoch"] = 24400.
    reference = h.publish(prepare(continuation), root=continuation.root)
    result = run(continuation, stop_on_ready(continuation, operation=OP), reference=reference)
    assert result["status"] == "deleted"
    assert result["delete_by_epoch"] == result["latest_delete_by_epoch"] == 24400.
    assert not continuation.resources


def test_q80_boundary_does_not_change_other_role_admission():
    for role in ("round1", "round2", "round3", "oss120b", "frontier"):
        h.validation_deadline({"role": role}, now=1797795900., delete_by=1798000000.)


def test_q87_validation_default_remains_four_hours(continuation):
    assert prepare(continuation)["lifetime_seconds"] == 4 * 3600


def test_q87_explicit_eighteen_hours_rebuilds_and_cleans_exact_host(continuation):
    spec = prepare(continuation, lifetime=18 * 3600)
    reference = h.publish(spec, root=continuation.root)
    assert h.load_spec(continuation.settings, reference, root=continuation.root) == spec
    result = run(continuation, stop_on_ready(continuation, operation=OP), reference=reference)
    assert result["status"] == "deleted"
    assert result["delete_by_epoch"] == result["requested_epoch"] + 18 * 3600 == 74800.
    assert h.checked_state(continuation.settings, OP, root=continuation.root)[0]["lifetime_seconds"] == 18 * 3600
    assert not continuation.resources
    assert [method for method, _ in continuation.calls].count("PUT") == 1
    assert [method for method, _ in continuation.calls].count("DELETE") == 1


@pytest.mark.parametrize("role", ["round1", "round2", "round3", "oss120b", "frontier"])
def test_q87_other_roles_still_reject_more_than_four_hours(world, role):
    with pytest.raises(ValueError, match="bounded specification"):
        h.prepare(world.settings, "a-extract", role, operation_id="q87-other-role",
            workload=world.workload, lifetime=4 * 3600 + 1, root=world.root)
    assert world.calls == []


@pytest.mark.parametrize("lifetime", [18 * 3600 + 1, True, 18 * 3600.])
def test_q87_validation_lifetime_rejects_excess_or_noninteger(continuation, lifetime):
    with pytest.raises(ValueError, match="bounded specification"):
        prepare(continuation, lifetime=lifetime)
    assert continuation.calls == []


def test_q87_guard_horizon_uses_explicit_spec_without_renewal(continuation):
    reference = h.publish(prepare(continuation, lifetime=18 * 3600), root=continuation.root)
    result = h.guard(continuation.settings, reference, root=continuation.root,
        sleep=lambda seconds: continuation.sleep(300))
    assert result["status"] == "no_owner_started" and not continuation.calls
    path = h.paths(OP, root=continuation.root)[1] / "guard-intent.json"
    raw = path.read_bytes()
    plan = h.read(path)
    assert plan["final_until_epoch"] == plan["created_epoch"] + h.START_GRACE + 18 * 3600 + 2 * h.CLEANUP_MARGIN
    assert h.guard(continuation.settings, reference, root=continuation.root,
        sleep=continuation.sleep)["status"] == "no_owner_started"
    assert path.read_bytes() == raw


def test_q87_eighteen_hours_cannot_cross_original_q80_deadline(continuation):
    continuation.continuation_candidate["latest_delete_by_epoch"] = 74800. - 1
    reference = h.publish(prepare(continuation, lifetime=18 * 3600), root=continuation.root)
    with pytest.raises(ValueError, match="fixed Q80"):
        h.guard(continuation.settings, reference, root=continuation.root, sleep=continuation.sleep)
    with pytest.raises(ValueError, match="fixed Q80"):
        run(continuation, reference=reference)
    assert continuation.calls == []


def test_q87_eighteen_hours_at_exact_q80_boundary_still_cleans(continuation):
    continuation.continuation_candidate["latest_delete_by_epoch"] = 74800.
    reference = h.publish(prepare(continuation, lifetime=18 * 3600), root=continuation.root)
    result = run(continuation, stop_on_ready(continuation, operation=OP), reference=reference)
    assert result["status"] == "deleted"
    assert result["delete_by_epoch"] == result["latest_delete_by_epoch"] == 74800.
    assert not continuation.resources


Q93_OP = "a-extract-e1-resume2"


@pytest.fixture
def q93_continuation(continuation):
    # Keep the real artifact/lineage checks while giving the fixture its
    # new, separate continuation registration. Earlier bytes stay in place.
    reference = continuation.continuation_reference
    original_path = reference["path"]
    fresh = continuation.put(original_path.replace(OP, Q93_OP),
        {"task": "T83", "kind": "round3-validation-continuation", "candidate_id": CID})
    reference.clear()
    reference.update(fresh)
    files = continuation.continuation_candidate["artifact_files"]
    files.pop(original_path)
    files[fresh["path"]] = fresh["sha256"]
    return continuation


def q93_prepare(world, **kwargs):
    return h.prepare(world.settings, "a-extract", "validation", operation_id=Q93_OP,
        workload=world.workload, validation_reference=world.continuation_reference,
        startup_grace_seconds=900, lifetime=18 * 3600, root=world.root, **kwargs)


def test_q93_legacy_and_explicit_default_specs_keep_their_original_shape(continuation):
    default = prepare(continuation)
    assert h.startup_grace(default) == 300
    assert "startup_grace_seconds" not in default
    assert prepare(continuation, startup_grace_seconds=300) == default


@pytest.mark.parametrize("operation", ["a-code-e1-resume2", Q93_OP])
def test_q93_only_two_new_operations_accept_the_explicit_grace(operation):
    assert h.startup_grace({"role": "validation", "operation_id": operation,
        "startup_grace_seconds": 900}) == 900


@pytest.mark.parametrize("seconds", [True, 900., 0, 301, 901, 1800])
def test_q93_rejects_unapproved_or_noninteger_grace(q93_continuation, seconds):
    with pytest.raises(ValueError, match="Startup grace"):
        h.prepare(q93_continuation.settings, "a-extract", "validation", operation_id=Q93_OP,
            workload=q93_continuation.workload,
            validation_reference=q93_continuation.continuation_reference,
            startup_grace_seconds=seconds, root=q93_continuation.root)
    assert q93_continuation.calls == []


@pytest.mark.parametrize("role", ["round1", "round2", "round3", "oss120b", "frontier"])
def test_q93_other_roles_cannot_expand_startup_grace(world, role):
    with pytest.raises(ValueError, match="Startup grace"):
        h.prepare(world.settings, "a-extract", role, operation_id=Q93_OP,
            workload=world.workload, startup_grace_seconds=900, root=world.root)
    assert world.calls == []


def test_q93_old_operation_cannot_accept_new_grace(continuation):
    with pytest.raises(ValueError, match="Startup grace"):
        prepare(continuation, startup_grace_seconds=900)
    assert continuation.calls == []


def test_q93_spec_rebuild_binds_grace_without_extending_admitted_host(q93_continuation):
    spec = q93_prepare(q93_continuation)
    reference = h.publish(spec, root=q93_continuation.root)
    assert h.load_spec(q93_continuation.settings, reference, root=q93_continuation.root) == spec
    assert spec["startup_grace_seconds"] == 900
    # Simulate admission after the old 300-second allowance would have ended.
    q93_continuation.ticks[0] += 600
    result = run(q93_continuation, stop_on_ready(q93_continuation, operation=Q93_OP), reference=reference)
    assert result["status"] == "deleted"
    assert result["requested_epoch"] == 10600.
    assert result["delete_by_epoch"] == result["requested_epoch"] + 18 * 3600
    assert not q93_continuation.resources
    with pytest.raises(ValueError, match="cannot be reused"):
        run(q93_continuation, reference=reference)
    assert [method for method, _ in q93_continuation.calls].count("PUT") == 1


def test_q93_guard_has_900_seconds_once_and_rejects_renewal(q93_continuation, monkeypatch):
    spec = q93_prepare(q93_continuation)
    reference = h.publish(spec, root=q93_continuation.root)
    result = h.guard(q93_continuation.settings, reference, root=q93_continuation.root,
        sleep=lambda seconds: q93_continuation.sleep(300))
    assert result["status"] == "no_owner_started" and not q93_continuation.calls
    local, public = h.paths(Q93_OP, root=q93_continuation.root)
    raw = (public / "guard-intent.json").read_bytes()
    plan = h.read(public / "guard-intent.json")
    assert plan["launch_until_epoch"] == 10900.
    assert plan["final_until_epoch"] == 10900. + 18 * 3600 + 2 * h.CLEANUP_MARGIN
    q93_continuation.ticks[0] = 10600.
    monkeypatch.setattr(h, "process_alive", lambda *a, **kw: True)
    h.save(local / "guard-state.json", {"status": "guarding", "heartbeat_epoch": 10600.,
        "guard_intent_sha256": h.canonical_hash(plan)})
    assert q93_continuation.original_guard_ready(spec, reference,
        root=q93_continuation.root, admission=True) == plan
    q93_continuation.ticks[0] = 10900.
    h.save(local / "guard-state.json", {"status": "guarding", "heartbeat_epoch": 10900.,
        "guard_intent_sha256": h.canonical_hash(plan)})
    with pytest.raises(ValueError, match="fixed admission window"):
        q93_continuation.original_guard_ready(spec, reference, root=q93_continuation.root, admission=True)
    assert h.guard(q93_continuation.settings, reference, root=q93_continuation.root,
        sleep=q93_continuation.sleep)["status"] == "no_owner_started"
    assert (public / "guard-intent.json").read_bytes() == raw


def test_q93_extra_startup_time_cannot_cross_q80_boundary(q93_continuation):
    q93_continuation.continuation_candidate["latest_delete_by_epoch"] = 74800.
    reference = h.publish(q93_prepare(q93_continuation), root=q93_continuation.root)
    q93_continuation.ticks[0] += 1
    with pytest.raises(ValueError, match="fixed Q80"):
        h.guard(q93_continuation.settings, reference, root=q93_continuation.root,
            sleep=q93_continuation.sleep)
    with pytest.raises(ValueError, match="fixed Q80"):
        run(q93_continuation, reference=reference)
    assert q93_continuation.calls == []
