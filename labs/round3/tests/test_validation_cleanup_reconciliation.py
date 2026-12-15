"""Q94 may reconcile two later cleanups without changing old observations."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
from types import SimpleNamespace

import pytest

from labs.round3 import validation_resume as v


@pytest.fixture(params=tuple(v.Q94_CLEANUPS))
def cleanup_world(tmp_path, request):
    cid = request.param
    operation, attempt, job = v.Q94_CLEANUPS[cid]
    layout = v.candidate_lineage.paths(cid, root=tmp_path)
    public, hosting = layout["validation_public"], layout["hosting_public"]
    paths = {
        "original_lifecycle": public / f"lifecycle/{attempt}.json",
        "initial_state": public / "lifecycle/J1200-initial-host-state.json",
        "cleanup_receipt": public / f"lifecycle/{job}-cleanup.json",
        "interruption_receipt": public / "lifecycle/J1200-reconciliation.json",
        "host_intent": hosting / "intent.json", "final_state": hosting / "state.json",
        "capture_plan": public / "plan.json",
    }
    repo = Path(__file__).resolve().parents[3]
    # These seven small metadata fixtures are the actual Q94 provenance chain.
    # No messages, labels, held-out rows, service clients or cloud calls are used.
    for path in paths.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repo / path.relative_to(tmp_path), path)
    def read(key):
        return json.loads(paths[key].read_bytes())
    def put(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
        return v.reference(path, tmp_path)
    def replace(key, value):
        ref = put(paths[key], value)
        if key == "final_state":
            receipt = read("cleanup_receipt")
            receipt["final_state_reference"] = ref
            put(paths["cleanup_receipt"], receipt)
        return ref
    def build(**kwargs):
        return v.build_cleanup_reconciliation(cid, operation, root=tmp_path,
            created_at=kwargs.get("created_at", "2026-12-14T12:30:00+00:00"))
    def publish(value=None):
        return put(public / "lifecycle/Q94-cleanup-reconciliation.json", build() if value is None else value)
    return SimpleNamespace(root=tmp_path, cid=cid, op=operation, paths=paths, layout=layout,
        read=read, put=put, replace=replace, build=build, publish=publish)


def test_exact_later_cleanup_is_additive_and_keeps_both_observations(cleanup_world):
    w = cleanup_world
    before = {path: path.read_bytes() for path in w.paths.values()}
    value = w.build()
    assert value["kind"] == "later-validation-cleanup-reconciliation"
    assert value["original_cleanup"]["confirmed_absent"] is False
    assert value["effective_cleanup"]["confirmed_absent"] is True
    ref = w.publish(value)
    cleanup, files = v.reconciled_cleanup(w.cid, w.op, ref,
        v.reference(w.paths["original_lifecycle"], w.root), root=w.root)
    assert cleanup == value["effective_cleanup"]
    assert len(files) == 8
    assert all(path.read_bytes() == raw for path, raw in before.items())


def test_reconciliation_cannot_authorize_a_different_operation(cleanup_world):
    w = cleanup_world
    with pytest.raises(ValueError, match="two named"):
        v.build_cleanup_reconciliation(w.cid, w.op + "-again", root=w.root)
    with pytest.raises(ValueError, match="two named"):
        v.build_cleanup_reconciliation("a-code-e1-lr03-bs1-r1", w.op, root=w.root)


def test_changed_snapshot_bytes_cannot_replace_original_failed_receipt(cleanup_world):
    w = cleanup_world
    path = w.paths["initial_state"]
    path.write_bytes(path.read_bytes() + b" ")
    receipt = w.read("cleanup_receipt")
    receipt["initial_host_state_snapshot_reference"] = v.reference(path, w.root)
    w.replace("cleanup_receipt", receipt)
    with pytest.raises(ValueError, match="original lifecycle"):
        w.build()


@pytest.mark.parametrize("key,value", [("model", "different-model"), ("name", "different-deployment"),
    ("created_at", "2026-12-14T04:06:00Z"), ("intent_sha256", "0" * 64), ("status", "cleanup_unconfirmed")])
def test_final_absence_must_belong_to_the_exact_old_incarnation(cleanup_world, key, value):
    w = cleanup_world
    state = w.read("final_state")
    state[key] = value
    w.replace("final_state", state)
    with pytest.raises(ValueError, match="exact host identity"):
        w.build()


@pytest.mark.parametrize("key,value", [("confirmed_absent", False), ("cleanup_job_exit_code", 1),
    ("candidate_id", "different-candidate"), ("job_id", "J9999"), ("answers_replayed", 1)])
def test_later_receipt_needs_the_named_successful_cleanup(cleanup_world, key, value):
    w = cleanup_world
    receipt = w.read("cleanup_receipt")
    receipt[key] = value
    w.replace("cleanup_receipt", receipt)
    with pytest.raises(ValueError, match="cleanup receipt"):
        w.build()


def test_original_owner_must_have_joined(cleanup_world):
    w = cleanup_world
    old = w.read("original_lifecycle")
    old["cleanup"]["owner_joined"] = False
    w.replace("original_lifecycle", old)
    with pytest.raises(ValueError, match="original lifecycle"):
        w.build()


def test_absence_must_be_later_than_the_preserved_failure(cleanup_world):
    w = cleanup_world
    state = w.read("final_state")
    state["absent_at"] = "2026-12-14T04:00:00+00:00"
    w.replace("final_state", state)
    receipt = w.read("cleanup_receipt")
    receipt["absent_at"] = state["absent_at"]
    w.replace("cleanup_receipt", receipt)
    with pytest.raises(ValueError, match="chronology"):
        w.build()


@pytest.mark.parametrize("created_at", ["2026-12-14T04:00:00+00:00", "2026-12-14T12:30:00", "unknown"])
def test_reconciliation_is_explicitly_later_and_timezone_aware(cleanup_world, created_at):
    with pytest.raises(ValueError, match="chronology|dated timestamp"):
        cleanup_world.build(created_at=created_at)


def test_a_rehashed_reconciliation_cannot_assert_new_cleanup_facts(cleanup_world):
    w = cleanup_world
    value = w.build()
    value["effective_cleanup"]["absent_at"] = "2026-12-14T06:00:00+00:00"
    value["reconciliation_sha256"] = v.canonical_hash({k: val for k, val in value.items()
        if k != "reconciliation_sha256"})
    ref = w.publish(value)
    with pytest.raises(ValueError, match="does not reproduce"):
        v.reconciled_cleanup(w.cid, w.op, ref, v.reference(w.paths["original_lifecycle"], w.root), root=w.root)


def test_registrar_requires_explicit_proof_and_load_rechecks_it(cleanup_world, monkeypatch):
    w = cleanup_world
    parsed = v.candidate_lineage.parse(w.cid)
    lineage = w.read("original_lifecycle")["binding"]["lineage"]
    plan = w.read("capture_plan")
    records = [{"id": "fixture", "binding_sha256": "b" * 64, "messages": [{"role": "user", "content": "fixture"}]}]
    config = {"request_options": {parsed["pack"]: plan["options"]}}
    monkeypatch.setattr(v.candidate_lineage, "checked_training", lambda *a, **k:
        {"identity": parsed, "lineage": deepcopy(lineage)})
    monkeypatch.setattr(v, "records_for", lambda *a, **k: (config, records))
    monkeypatch.setattr(v.evaluate, "_capture_plan", lambda *a, **k: (deepcopy(plan), {}))
    monkeypatch.setattr(v, "prior_snapshot", lambda *a, **k:
        ([{"sample_index": 0, "ordinal": 0, "record_id": "fixture", "binding_sha256": "b" * 64, "source": "new"}], {}))
    monkeypatch.setattr(v, "training_window", lambda *a:
        ({"plan_sha256": "a" * 64, "delete_by_epoch": v.LATEST_DELETE_BY_EPOCH, "delete_by": v.LATEST_DELETE_BY},
         {"path": v.TRAINING_WINDOW, "sha256": "a" * 64}))
    monkeypatch.setattr(v.recovery_validation, "_committed", lambda root, name:
        (root / name).read_bytes() if (root / name).is_file() else b"# source fixture\n")
    monkeypatch.setattr(v, "committed_dependencies", lambda *a, **k: {})
    old_ref = v.reference(w.paths["original_lifecycle"], w.root)
    with pytest.raises(ValueError, match="absence"):
        v.prepare(None, w.cid, w.op, old_ref, root=w.root)
    proof_ref = w.publish()
    registration = v.prepare(None, w.cid, w.op, old_ref, root=w.root, cleanup_reconciliation_reference=proof_ref)
    assert registration["old_lifecycle_reference"] == old_ref
    assert registration["cleanup_reconciliation_reference"] == proof_ref
    assert proof_ref["path"] in registration["artifact_files"]
    path = v.paths(w.cid, w.op, root=w.root)[1] / "registration.json"
    registration_ref = w.put(path, registration)
    assert v.load(registration_ref, root=w.root) == registration
    state = w.read("final_state")
    state["model"] = "another-model"
    w.replace("final_state", state)
    with pytest.raises(ValueError, match="exact host identity"):
        v.load(registration_ref, root=w.root)
