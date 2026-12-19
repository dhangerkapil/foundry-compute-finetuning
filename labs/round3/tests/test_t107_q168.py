"""Q168 preserves 175 first answers and permits one bounded missing-only host."""
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round3 import measurement_host as h
from labs.round3 import validation_resume as v
from labs.round3.tests.test_evaluate import record, spec as validation_spec
from labs.round3.tests.test_measurement_host import world, run


CID, OP = "a-code-e3-lr03-bs1-r1", "a-code-e3-t107"


@pytest.fixture
def archive(tmp_path, monkeypatch):
    config = validation_spec()
    records = [record(i, pack="a-code") for i in range(300)]
    def put(relative, value):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((json.dumps(value, indent=2) + "\n").encode())
        return v.reference(path, tmp_path)
    registration = put(v.recovery_validation.REGISTRATION, config)
    training_ref = put(f"evidence/round3/recovery/bs1-r1/training/{CID}/status.json", {"fixture": True})
    lineage = {"candidate_id": CID, "model": "gpt-oss-20b-11.ft-fixture", "job_id": "ftjob-fixture",
        "preregistration_sha256": registration["sha256"]}
    sources = {}
    for name in (v.SOURCE, "labs/round3/measurement_host.py", "labs/round3/capture.py"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"# fixture\n")
        sources[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    source = "labs/round3/capture.py"
    plan = {"candidate_id": CID, "model": lineage["model"], "job_id": lineage["job_id"],
        "options": config["request_options"]["a-code"],
        "records_sha256": canonical_hash([r["binding_sha256"] for r in records]),
        "preregistration_sha256": registration["sha256"],
        "identity": {"deployment": "fsi-j1834-fixture", "created_at": "2026-12-16T02:00:00Z"},
        "source_hashes": {source: sources[source]}, "implementation_commits": {source: "a" * 40}}
    public = f"evidence/round3/recovery/bs1-r1/validation/{CID}"
    plan_ref = put(public + "/plan.json", plan)
    host_base = f"evidence/round3/recovery/bs1-r1/hosting/{CID}"
    intent = {"candidate_id": CID, "name": plan["identity"]["deployment"], "model": lineage["model"]}
    intent_ref = put(host_base + "/intent.json", intent)
    state_ref = put(host_base + "/state.json", {**intent, "status": "deleted",
        "absent_at": "2026-12-16T03:05:00Z", "created_at": plan["identity"]["created_at"],
        "intent_sha256": canonical_hash(intent)})
    lifecycle = {"candidate_id": CID, "execution_owner": "T107", "status": "failed",
        "failures": [{"phase": "sample0", "error_type": "ValueError"}],
        "cleanup": {"confirmed_absent": True, "owner_joined": True, "intent": intent_ref, "receipt": state_ref},
        "binding": {"lineage": lineage, "source_hashes": plan["source_hashes"],
            "implementation_commits": plan["implementation_commits"]}}
    lifecycle_ref = put(public + "/lifecycle/j1834.json", lifecycle)
    # Retain the real attempt's gap: positions 171..175 have no intent.
    retained = [*range(171), *range(176, 180)]
    for ordinal in retained:
        contract = v.contract(records[ordinal], 0, plan)
        key = canonical_hash(contract)
        response = {"sample_id": key, "sample_index": 0, "attempts": 1,
            "sdk_max_retries": 0, "output": str(ordinal)}
        for kind, value in (
            ("intents", {"contract": contract, "status": "dispatch_may_have_been_sent"}),
            ("responses", {"contract": contract, "response": response,
                "response_sha256": canonical_hash(response)})):
            reference = put(f"{public}/sample0/{kind}/{key}.json", value)
            local = tmp_path / "outputs" / reference["path"].removeprefix("evidence/")
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes((tmp_path / reference["path"]).read_bytes())
    journal = [v.reference(path, tmp_path) for kind in ("intents", "responses")
        for path in sorted((tmp_path / public / "sample0" / kind).glob("*.json"))]
    origin = {"origin": "original", "plan_reference": plan_ref, "host_intent_reference": intent_ref,
        "host_state_reference": state_ref, "journal_sha256": canonical_hash(journal),
        "response_n": 175, "unresolved_n": 0}
    receipt = {"schema_version": 1, "task": "T107", "kind": "exact-partial-validation-journal-archive",
        "candidate_id": CID, "source_job": "J1834", "plan_reference": plan_ref,
        "host_intent_reference": intent_ref, "host_state_reference": state_ref,
        "lifecycle_reference": lifecycle_ref, "journal_sha256": origin["journal_sha256"],
        "saved_responses_by_sample": [175, 0], "matching_intents_by_sample": [175, 0],
        "unresolved_intents": 0, "archive_file_count": 350, "registered_positions": 600,
        "remaining_by_sample": [125, 300], "remaining_positions": 425, "private_public_bytes_equal": True}
    archive_ref = put("evidence/round3/t107/q168-fixture-archive.json", receipt)
    authority = put("evidence/round3/t107/Q168-decision.json",
        {"task": "T107", "question_id": "Q168", "answered_by": "copilot"})
    entry = {"operation_id": OP, "remaining_by_sample": [125, 300], "predecessor_registrations": [],
        "origins": [origin], "zero_dispatch_operations": [], "closure_reference": None,
        "closeout_references": [lifecycle_ref], "archive_reference": archive_ref,
        "historical_source_blobs": {"a" * 40 + ":" + source: sources[source]}}
    inventory = {"schema_version": 1, "task": "T107", "authority_reference": authority,
        "capture_delete_by": v.T107_CAPTURE_DELETE_BY, "selection_deadline": "2026-12-16T18:00:00+00:00",
        "latest_admission_by": v.T107_Q168_ADMIT_BY, "maximum_lifetime_seconds": 15000,
        "candidates": {CID: entry}}
    def pin():
        reference = put(v.T107_Q168_INVENTORY, inventory)
        monkeypatch.setattr(v, "T107_Q168_INVENTORY_SHA256", reference["sha256"])
    pin()
    window_ref = put(v.TRAINING_WINDOW, {"fixture": "existing fixed window"})
    monkeypatch.setattr(v, "training_window", lambda root:
        ({"delete_by_epoch": v.LATEST_DELETE_BY_EPOCH, "plan_sha256": "b" * 64}, window_ref))
    monkeypatch.setattr(v.candidate_lineage, "checked_training", lambda *a, **kw:
        {"identity": v.candidate_lineage.parse(CID), "lineage": deepcopy(lineage),
            "training_references": {"status": training_ref}})
    monkeypatch.setattr(v, "records_for", lambda *a: (deepcopy(config), deepcopy(records)))
    monkeypatch.setattr(v.original, "sources_for", lambda *a, **kw: [source])
    monkeypatch.setattr(v.recovery_validation, "_committed", lambda root, name: (root / name).read_bytes())
    monkeypatch.setattr(v, "_t107_sources", lambda *a: None)
    def committed_dependencies(root, files):
        if any(hashlib.sha256((root / name).read_bytes()).hexdigest() != digest
               for name, digest in files.items()):
            raise ValueError("Fixture dependency bytes changed")
        return dict(files)
    monkeypatch.setattr(v, "committed_dependencies", committed_dependencies)
    return SimpleNamespace(root=tmp_path, entry=entry, inventory=inventory, pin=pin, put=put,
        receipt=receipt, retained=retained, public=public, archive_ref=archive_ref)


def test_q168_reconstructs_600_slots_and_preserves_175_exact_answers(archive):
    before = {path: path.read_bytes() for path in (archive.root / archive.public).rglob("*.json")}
    value = v.prepare_t107(None, CID, OP, root=archive.root)
    assert len(value["slots"]) == 600 and value["remaining_requests"] == 425
    assert value["remaining_by_sample"] == [125, 300]
    assert [s["ordinal"] for s in value["slots"] if s["source"] == "prior"] == archive.retained
    assert all(s["source"] == "new" for s in value["slots"][300:])
    assert value["slots"][171]["source"] == "new" and value["slots"][176]["source"] == "prior"
    assert value["archive_reference"] == archive.archive_ref
    assert value["automatic_retry"] is False and value["maximum_lifetime_seconds"] == 15000
    assert value["latest_admission_by"] == "2026-12-16T13:00:00+00:00"
    assert value["predecessor_inventory_reference"]["path"] != v.T107_INVENTORY
    assert before == {path: path.read_bytes() for path in before}


@pytest.mark.parametrize("defect", ["response_count", "unresolved", "archive_count", "remaining",
    "source", "authority", "second_origin", "deadline", "missing_response", "changed_bytes"])
def test_q168_cannot_relax_archive_authority_sources_counts_or_deadline(archive, defect):
    if defect in {"response_count", "unresolved", "archive_count", "remaining"}:
        key, value = {"response_count": ("saved_responses_by_sample", [174, 0]),
            "unresolved": ("unresolved_intents", 1), "archive_count": ("archive_file_count", 349),
            "remaining": ("remaining_positions", 424)}[defect]
        archive.receipt[key] = value
        archive.entry["archive_reference"] = archive.put(archive.archive_ref["path"], archive.receipt)
    elif defect == "source":
        archive.entry["historical_source_blobs"] = {}
    elif defect == "authority":
        archive.inventory["authority_reference"] = archive.put("evidence/round3/t107/wrong-decision.json",
            {"task": "T107", "question_id": "Q167", "answered_by": "copilot"})
    elif defect == "second_origin":
        archive.entry["origins"].append(deepcopy(archive.entry["origins"][0]))
    elif defect == "deadline":
        archive.inventory["latest_admission_by"] = "2026-12-16T13:01:00+00:00"
    else:
        path = next((archive.root / archive.public / "sample0/responses").glob("*.json"))
        if defect == "missing_response":
            path.unlink()
        else:
            path.write_bytes(path.read_bytes() + b" ")
    archive.pin()
    with pytest.raises((ValueError, v.infer.PendingInferenceError)):
        v.prepare_t107(None, CID, OP, root=archive.root)


def test_q168_operation_cannot_gain_a_second_continuation(archive):
    value = v.prepare_t107(None, CID, OP, root=archive.root)
    with pytest.raises(ValueError, match="operation"):
        v.prepare_t107(None, CID, OP + "-again", root=archive.root)
    archive.put(archive.public + "/continuations/a-code-e3-t107-again/registration.json", {})
    with pytest.raises(ValueError, match="unregistered continuation"):
        v._t107_unique(value, archive.root)


def q168_spec(**changed):
    value = {"operation_id": OP, "candidate_id": CID, "pack": "a-code", "role": "validation",
        "execution_owner": "T107", "sku": {"name": "DeveloperTier", "capacity": 1000},
        "lifetime_seconds": 15000, "maximum_lifetime_seconds": 15000,
        "latest_admission_by": h.Q168_ADMIT_BY,
        "latest_admission_by_epoch": datetime.fromisoformat(h.Q168_ADMIT_BY).timestamp(),
        "latest_delete_by_epoch": datetime.fromisoformat(v.T107_CAPTURE_DELETE_BY).timestamp()}
    return {**value, **changed}


def test_q168_admission_includes_cleanup_and_preserves_50_minute_scoring_reserve():
    value = q168_spec()
    admission = value["latest_admission_by_epoch"]
    h.validation_deadline(value, now=admission, delete_by=admission + 15000)
    assert admission + 15000 + 3000 == datetime.fromisoformat("2026-12-16T18:00:00+00:00").timestamp()
    with pytest.raises(ValueError, match="13:00"):
        h.validation_deadline(value, now=admission + .001)
    with pytest.raises(ValueError, match="250-minute"):
        h.validation_deadline(q168_spec(lifetime_seconds=15001), now=admission - 3600)
    with pytest.raises(ValueError, match="fixed Q80"):
        h.validation_deadline(value, delete_by=admission + 15001)


@pytest.mark.parametrize("changed", [
    {"candidate_id": "a-code-e2-lr03-bs1-r1"}, {"pack": "b-code"}, {"role": "round3"},
    {"execution_owner": "T83"}, {"sku": {"name": "GlobalStandard", "capacity": 1000}},
    {"maximum_lifetime_seconds": 15001}, {"latest_admission_by_epoch": 0}])
def test_q168_deadline_does_not_authorize_another_host(changed):
    with pytest.raises(ValueError, match="Q168"):
        h.validation_deadline(q168_spec(**changed))


def test_other_t107_operations_keep_their_existing_lifetime_rules():
    h.validation_deadline({"operation_id": "b-extract-e2-t107", "role": "validation",
        "lifetime_seconds": 18 * 3600, "latest_delete_by_epoch": 200000.}, now=100000.)


def test_q168_prepare_and_runtime_recheck_hard_deadline_without_put(world):
    world.selected.update({key: value for key, value in q168_spec().items()
        if key in {"candidate_id", "latest_delete_by_epoch", "latest_admission_by",
            "latest_admission_by_epoch", "maximum_lifetime_seconds", "execution_owner"}})
    world.selected["startup_grace_seconds"] = 900
    for source in h.VALIDATION_SOURCES:
        world.put(source, b"# fixture\n", raw=True)
    reference = {"path": f"evidence/round3/recovery/bs1-r1/validation/{CID}/continuations/{OP}/registration.json",
        "sha256": "c" * 64}
    world.selected["validation_reference"] = reference
    kwargs = {"operation_id": OP, "workload": world.workload, "validation_reference": reference,
        "lifetime": 15000, "owner_task": "T107", "sku": "DeveloperTier", "capacity": 1000,
        "startup_grace_seconds": 900, "root": world.root}
    value = h.prepare(world.settings, "a-code", "validation", **kwargs)
    published = h.publish(value, root=world.root)
    assert h.load_spec(world.settings, published, root=world.root) == value
    with pytest.raises(ValueError, match="250-minute"):
        h.prepare(world.settings, "a-code", "validation", **{**kwargs, "lifetime": 15001})
    world.ticks[0] = value["latest_admission_by_epoch"] + 1
    with pytest.raises(ValueError, match="13:00"):
        h.guard(world.settings, published, root=world.root, sleep=world.sleep)
    with pytest.raises(ValueError, match="13:00"):
        run(world, reference=published)
    assert not any(method == "PUT" for method, _ in world.calls)
