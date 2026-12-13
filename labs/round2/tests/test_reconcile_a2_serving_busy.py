"""Narrow A2 recovery tests with invented byte-bound offline evidence."""
import json
import pytest
from labs.round2 import reconcile_a2_serving_busy as r


def put(root, name, value):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(r.helper.json_bytes(value))


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(r.time, "time", lambda: 2000.)
    put(tmp_path, "evidence/round2/recipe.json", {"model": "gpt-oss-20b"})
    recipe = r.helper.sha((tmp_path / "evidence/round2/recipe.json").read_bytes())
    admission = {"candidate_id": r.CID, "pack": "a-extract", "recipe_sha256": recipe, "account_sha256": "account",
        "hyperparameters": {"n_epochs": 2, "learning_rate_multiplier": .3}, "training_file": "file-train", "validation_file": "file-val",
        "response": {"id": r.JOB, "model": "gpt-oss-20b-11"}}
    status = {"id": r.JOB, "status": "succeeded", "fine_tuned_model": "fixture-tuned", "model": "gpt-oss-20b-11",
              "training_file": "file-train", "validation_file": "file-val"}
    put(tmp_path, r.PUBLIC + "source-submit.json", admission)
    put(tmp_path, r.PUBLIC + "source-status.json", status)
    source = {"candidate_id": r.CID, "pack": "a-extract", "epochs": 2, "name": r.NAME, "model": "fixture-tuned",
        "job_id": r.JOB, "account_sha256": "account", "recipe_sha256": recipe,
        "submit_sha256": r.helper.sha((tmp_path / (r.PUBLIC + "source-submit.json")).read_bytes()),
        "status_sha256": r.helper.sha((tmp_path / (r.PUBLIC + "source-status.json")).read_bytes())}
    intent = {**source, "requested_epoch": 1000., "delete_by_epoch": 8200., "delete_by": "fixture-expiry"}
    state = {"status": "creating", "put_dispatched": True, "observed_owned": True,
             "intent_sha256": r.canonical_hash(intent), "created_at": "fixture-created"}
    put(tmp_path, r.PUBLIC + "intent.json", intent)
    put(tmp_path, r.PUBLIC + "state.json", state)
    put(tmp_path, r.PRIVATE + "state.json", state)
    put(tmp_path, r.PUBLIC + "independent-verification.json", {"identity_verified": True, "provisioning_state": "Succeeded",
        "account_sha256": "account", "name": r.NAME, "model": {"format": "OpenAI-OSS", "name": "fixture-tuned"},
        "created_at": "fixture-created", "delete_by": "fixture-expiry", "tags": {"fsi-ft-intent": r.canonical_hash(intent), "workshop": "fsi-ft"},
        "sku": {"capacity": 100, "name": "GlobalStandard"}})
    put(tmp_path, r.PUBLIC + "validation.json", {"source": source, "status": "needs_reconciliation", "configurations": {},
        "error": {"type": "ServingBusy"}, "cleanup_error": {"type": "ServingBusy"}})
    queue = {"status": "waiting", "recipe_sha256": recipe, "account_sha256": "account", "deadline_epoch": 99000.,
        "candidates": {r.CID: {"status": "needs_reconciliation", "error": {"type": "ServingBusy"},
            "job_id": r.JOB, "attempt_started_at": "original-attempt"}, "other": {"status": "waiting_for_training"}}}
    for name in r.QUEUE:
        put(tmp_path, name, queue)
    return tmp_path


def test_apply_preserves_incarnation_ttl_attempt_and_other_candidates(world):
    audit = r.audit(world)
    originals = {name: (world / name).read_bytes() for name in r.FILES}
    result = r.apply(audit["audit_sha256"], world)
    assert result["cloud_operations"] == 0
    for name in set(r.FILES) - {*r.QUEUE, r.PUBLIC + "validation.json"}:
        assert (world / name).read_bytes() == originals[name]
    queue = json.loads((world / r.QUEUE[0]).read_bytes())
    assert queue["candidates"][r.CID]["attempt_started_at"] == "original-attempt"
    assert queue["candidates"]["other"] == {"status": "waiting_for_training"} and queue["deadline_epoch"] == 99000
    assert json.loads((world / (r.PUBLIC + "validation.json")).read_bytes())["status"] == "running"
    assert r.apply(audit["audit_sha256"], world) == result


@pytest.mark.parametrize("kind", ["capture", "reservation", "identity", "configurations", "error", "ttl"])
def test_any_inference_or_changed_failure_identity_or_ttl_is_rejected(world, kind):
    audit = r.audit(world)
    if kind == "capture":
        put(world, "outputs/round2/a-extract/validation/" + r.CID + "-medium-8192/contract.json", {})
    elif kind == "reservation":
        put(world, "outputs/round2/validation-allowance.json", {"runs": {r.CID: {}}})
    else:
        name = r.PUBLIC + ("independent-verification.json" if kind == "identity" else "intent.json" if kind == "ttl" else "validation.json")
        value = json.loads((world / name).read_bytes())
        value[{"identity": "created_at", "ttl": "delete_by_epoch", "configurations": "configurations", "error": "error"}[kind]] = {
            "identity": "different", "ttl": 9000., "configurations": {"medium": {}}, "error": {"type": "OtherError"}}[kind]
        put(world, name, value)
    with pytest.raises(ValueError):
        r.apply(audit["audit_sha256"], world)


def test_partial_apply_resumes_without_new_incarnation(world, monkeypatch):
    audit = r.audit(world)
    atomic = r.helper._atomic
    def crash(path, data):
        if path == world / r.QUEUE[1]:
            raise RuntimeError("fixture crash")
        atomic(path, data)
    monkeypatch.setattr(r.helper, "_atomic", crash)
    with pytest.raises(RuntimeError):
        r.apply(audit["audit_sha256"], world)
    monkeypatch.setattr(r.helper, "_atomic", atomic)
    assert r.apply(audit["audit_sha256"], world)["status"] == "applied"
