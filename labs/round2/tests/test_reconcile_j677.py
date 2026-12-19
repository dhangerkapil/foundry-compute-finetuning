"""No-dispatch reconciliation tests use only temporary invented receipts."""
import json

import pytest

from labs.round2 import reconcile_j677 as r


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value if isinstance(value, bytes) else r.json_bytes(value))


@pytest.fixture
def world(tmp_path, monkeypatch):
    for name in r.SOURCES:
        write(tmp_path / name, b"# invented corrected source fixture\n")
    write(tmp_path / r.SOURCES[0], {"id": "J677", "task": "T78", "status": "failed", "rc": 1,
        "ended": "2026-12-12T00:43:05+00:00",
        "command": "python -m labs.round2.pilot_validation --hours 12 --poll-seconds 20"})
    write(tmp_path / r.SOURCES[1], {"status": "needs_reconciliation"})
    recipe = tmp_path / "evidence/round2/recipe.json"
    write(recipe, {"model": "gpt-oss-20b", "learning_rate_multiplier": .3})
    recipe_sha = r.sha(recipe.read_bytes())
    state = {"schema_version": 1, "task": "T78", "status": "needs_reconciliation",
        "recipe_sha256": recipe_sha, "account_sha256": "fixture-account-hash", "started_epoch": 1797036000.,
        "deadline_epoch": 1797036000. + 12 * 3600, "started_at": "2026-12-12T00:40:00+00:00",
        "updated_at": "2026-12-12T00:43:00+00:00", "reason": "one_or_more_pilots_require_reconciliation_selection_not_written",
        "candidates": {cid: {**item, "status": "needs_reconciliation",
            "reason": "validation_or_receipt_needs_reconciliation", "error": {"type": "ValueError"}}
            for cid, item in r.candidates().items()}}
    local, public, _, _ = r.paths(tmp_path)
    write(local, state)
    write(public, state)
    monkeypatch.setattr(r, "REVIEWED_STATE_SHA256", r.sha(local.read_bytes()))
    for cid, item in r.candidates().items():
        folder = tmp_path / "evidence/round2/training" / cid
        write(folder / "submit.json", {"candidate_id": cid, "pack": item["pack"],
            "recipe_sha256": recipe_sha, "account_sha256": state["account_sha256"],
            "hyperparameters": {"n_epochs": item["epochs"], "learning_rate_multiplier": .3},
            "training_file": "file-train", "validation_file": "file-val",
            "response": {"id": "job-" + cid, "model": "gpt-oss-20b-11"}})
        write(folder / "status.json", {"id": "job-" + cid, "status": "running", "model": "gpt-oss-20b-11",
            "training_file": "file-train", "validation_file": "file-val"})
    return tmp_path


def test_audit_is_read_only_and_records_explicit_original_start_amendment(world):
    before = {p.relative_to(world): p.read_bytes() for p in world.rglob("*") if p.is_file()}
    audit = r.audit(world)
    plan = audit["audit"]
    assert plan["amended_deadline_epoch"] == plan["original_started_epoch"] + 58 * 3600
    assert plan["original_deadline_epoch"] == plan["original_started_epoch"] + 12 * 3600
    assert len(plan["training"]) == 6
    assert {p.relative_to(world): p.read_bytes() for p in world.rglob("*") if p.is_file()} == before


def test_apply_preserves_failure_and_source_bytes_and_is_idempotent(world):
    audit = r.audit(world)
    originals = {name: (world / name).read_bytes() for name in audit["audit"]["source_sha256"]}
    receipt = r.apply(audit["audit_sha256"], world)
    local, public, archive, published = r.paths(world)
    assert receipt["cloud_operations"] == 0 and local.read_bytes() == public.read_bytes()
    state = json.loads(local.read_bytes())
    assert state["status"] == "waiting"
    assert state["deadline_epoch"] == state["started_epoch"] + 58 * 3600
    assert state["original_deadline_epoch"] == state["started_epoch"] + 12 * 3600
    assert all(item["status"] == "waiting_for_training" and "attempt_started_at" not in item
               for item in state["candidates"].values())
    for name, data in originals.items():
        assert (archive / "original" / name).read_bytes() == data
    assert json.loads((published / "amendment-intent.json").read_bytes())["audit_sha256"] == audit["audit_sha256"]
    assert r.apply(audit["audit_sha256"], world) == receipt


def test_wrong_reviewed_audit_hash_refuses_state_mutation(world):
    local, public, archive, _ = r.paths(world)
    before = local.read_bytes()
    with pytest.raises(ValueError, match="exact reviewed audit hash"):
        r.apply("wrong", world)
    assert local.read_bytes() == public.read_bytes() == before
    assert not (archive / "transaction.json").exists()


@pytest.mark.parametrize("field", ["attempt_started_at", "validation_receipt_sha256", "validation_receipt_path"])
def test_attempt_or_validation_receipt_is_rejected_even_if_state_hash_reviewed(world, monkeypatch, field):
    local, public, _, _ = r.paths(world)
    state = json.loads(local.read_bytes())
    state["candidates"]["a-extract-e1-lr03"][field] = "fixture-evidence"
    write(local, state)
    write(public, state)
    monkeypatch.setattr(r, "REVIEWED_STATE_SHA256", r.sha(local.read_bytes()))
    with pytest.raises(ValueError, match="attempt, validation receipt"):
        r.audit(world)


@pytest.mark.parametrize("relative", [
    "evidence/round2/serving/a-extract-e1-lr03/intent.json",
    "outputs/round2/serving/a-extract-e1-lr03/state.json",
    "evidence/round2/serving/a-extract-e1-lr03/validation.json",
    "outputs/round2/a-extract/validation/a-extract-e1-lr03-medium-8192/pending/request.json",
    "evidence/round2/a-extract/validation/a-extract-e1-lr03-medium-8192.json",
    "evidence/round2/training/a-extract-e1-lr03/operational-cancellation.json",
])
def test_intent_state_capture_or_operational_cancellation_blocks_apply(world, relative):
    audit = r.audit(world)
    write(world / relative, {"fixture": True})
    with pytest.raises(ValueError, match="exists|cancellation"):
        r.apply(audit["audit_sha256"], world)
    assert r.sha(r.paths(world)[0].read_bytes()) == r.REVIEWED_STATE_SHA256


def test_candidate_budget_reservation_blocks_reconciliation(world):
    write(world / "outputs/round2/validation-allowance.json",
          {"runs": {"a-extract/a-extract-e1-lr03-medium-8192": {"reserved_or_charged_usd": 1}}})
    with pytest.raises(ValueError, match="reservation exists"):
        r.audit(world)


@pytest.mark.parametrize("target", ["local", "public", "source", "model"])
def test_state_source_and_model_tampering_is_rejected(world, target):
    audit = r.audit(world)
    local, public, _, _ = r.paths(world)
    path = local if target == "local" else public if target == "public" else world / "labs/round2/pilot_validation.py"
    if target == "model":
        path = world / "evidence/round2/training/a-extract-e1-lr03/status.json"
        value = json.loads(path.read_bytes())
        value["model"] = "gpt-oss-120b"
        write(path, value)
    else:
        path.write_bytes(path.read_bytes() + b" \n")
    with pytest.raises(ValueError):
        r.apply(audit["audit_sha256"], world)


@pytest.mark.parametrize("name", ["pilot-validation-queue", "validation-worker-a-extract-e1-lr03", "serving-a-extract-e1-lr03"])
def test_live_queue_or_candidate_lock_blocks_apply(world, name):
    audit = r.audit(world)
    with r._lock(world / "outputs/round2" / (name + ".lock")):
        with pytest.raises(OSError):
            r.apply(audit["audit_sha256"], world)
    assert r.sha(r.paths(world)[0].read_bytes()) == r.REVIEWED_STATE_SHA256


def test_interruption_between_state_replacements_resumes_exact_transaction(world, monkeypatch):
    audit = r.audit(world)
    local, public, _, _ = r.paths(world)
    atomic = r._atomic
    def interrupt(path, data):
        if path == public:
            raise RuntimeError("invented crash before second atomic replace")
        return atomic(path, data)
    monkeypatch.setattr(r, "_atomic", interrupt)
    with pytest.raises(RuntimeError, match="invented crash"):
        r.apply(audit["audit_sha256"], world)
    assert r.sha(local.read_bytes()) != r.REVIEWED_STATE_SHA256
    assert r.sha(public.read_bytes()) == r.REVIEWED_STATE_SHA256
    monkeypatch.setattr(r, "_atomic", atomic)
    receipt = r.apply(audit["audit_sha256"], world)
    assert local.read_bytes() == public.read_bytes() and receipt["status"] == "applied"


def test_completed_apply_never_overwrites_subsequent_queue_progress(world):
    audit = r.audit(world)
    receipt = r.apply(audit["audit_sha256"], world)
    local, public, _, _ = r.paths(world)
    state = json.loads(local.read_bytes())
    state["candidates"]["a-extract-e1-lr03"].update(status="validation_running", attempt_started_at="later-work")
    write(local, state)
    write(public, state)
    before = local.read_bytes()
    assert r.apply(audit["audit_sha256"], world) == receipt
    assert local.read_bytes() == public.read_bytes() == before
