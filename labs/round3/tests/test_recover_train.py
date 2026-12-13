"""Offline-only pilot proposal: no upload/admission/guard execution exists yet."""
from copy import deepcopy
from types import SimpleNamespace

import pytest

from labs.round3 import recover_train as r


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "ROOT", tmp_path)
    monkeypatch.setattr(r.train, "PUBLIC", tmp_path / "evidence/round3")
    monkeypatch.setattr(r.guard, "LOCAL", tmp_path / "outputs/round3/training-guard")
    amendment = tmp_path / "evidence/round3/recovery/bs1-r1/pilot-amendment.json"
    monkeypatch.setattr(r, "AMENDMENT", amendment)
    monkeypatch.setattr(r, "PUBLIC", amendment.parent)
    monkeypatch.setattr(r, "LOCAL", tmp_path / "outputs/round3/recovery/bs1-r1")
    monkeypatch.setattr(r.train, "enabled", lambda root: None)
    for name in r.SOURCES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("committed source fixture " + name)
    commits = []
    monkeypatch.setattr(r.train, "committed_bytes", lambda path: commits.append(path) or "c" * 40)
    registration = {"preregistration_sha256": "r" * 64, "preregistration_commit": "c" * 40}
    monkeypatch.setattr(r.train, "preregistration", lambda: ({"fixture": True}, deepcopy(registration)))
    original = {"id": "ftjob-original", "model": "gpt-oss-20b-11", "training_file": "file-original-train",
                "validation_file": "file-original-val", "created_at": 9000, "suffix": "fsi-r3-a-extract-e1-lr03-83a1"}
    inputs = {"hashes": {"train.jsonl": "t" * 64, "val.jsonl": "v" * 64},
              "schemas": {"fixture.schema.json": "s" * 64}, "estimated_usd_per_epoch": 12.3,
              "estimate_basis": "Fixture planning estimate"}
    admission = {"candidate_id": r.CID, "pack": r.PACK, "response": original,
        "hyperparameters": {"n_epochs": 1, "learning_rate_multiplier": .3},
        "preregistration_sha256": registration["preregistration_sha256"],
        "input_hashes": inputs["hashes"], "schema_hashes": inputs["schemas"]}
    monkeypatch.setattr(r.train, "checked_admission", lambda settings, cid: deepcopy(admission))
    seen = []
    def validate(pack, spec):
        assert pack == "a-extract"
        seen.append(pack)
        return deepcopy(inputs)
    monkeypatch.setattr(r.train, "validate_inputs", validate)
    plan = {"plan_sha256": "g" * 64, "scope": {r.CID: {"job_id": original["id"]}}}
    r.train.save(r.guard.LOCAL / "plan.json", plan)
    monkeypatch.setattr(r.guard, "freeze", lambda settings: deepcopy(plan))
    monkeypatch.setattr(r.guard, "check_scope", lambda settings, plan: None)
    folder = r.train.PUBLIC / "training" / r.CID
    status = {**original, "status": "failed", "fine_tuned_model": None,
        "hyperparameters": {"batch_size": 32, "learning_rate_multiplier": .3, "n_epochs": 1},
        "error": {"code": "400", "message": "Out Of Memory! Please decrease batch size."}}
    summary = {"task": "T83", "candidate_id": r.CID, "status": "failed", "job_id": original["id"],
        "fine_tuned_model": None, "model": original["model"], "requested_hyperparameters": admission["hyperparameters"],
        "preregistration_sha256": registration["preregistration_sha256"]}
    for name, value in (("intent.json", {"original": True}), ("submit.json", admission),
                        ("status.json", status), ("summary.json", summary)):
        r.train.save(folder / name, value)
    decision = {"task": "T83", "action": "recover_batch1_pilot", "decision": {"by": "copilot", "question_id": "Q79"},
        "original_candidate_id": r.CID, "attempt_id": r.ATTEMPT, "hyperparameters": deepcopy(r.HYPERPARAMETERS),
        "original_guard_plan_sha256": plan["plan_sha256"],
        "original_preregistration_sha256": registration["preregistration_sha256"],
        "oom_status_sha256": r.hash_file(folder / "status.json"), "oom_summary_sha256": r.hash_file(folder / "summary.json")}
    r.train.save(amendment, decision)
    def forbidden(*args, **kwargs): pytest.fail("Offline proposal attempted a live operation")
    for name in ("upload_file", "submit_sft", "get_job", "cancel_job", "list_events"):
        monkeypatch.setattr(r.train.jobs, name, forbidden)
    monkeypatch.setattr(r.train, "client_for", forbidden)
    return SimpleNamespace(settings=object(), root=tmp_path, folder=folder, admission=admission, inputs=inputs,
        status=status, summary=summary, decision=decision, plan=plan, commits=commits, seen=seen)


def contract(world):
    return r.contract(world.settings)


def test_offline_contract_binds_original_oom_and_separate_fresh_paths(world):
    original_bytes = {p.name: p.read_bytes() for p in world.folder.glob("*.json")}
    value = contract(world)
    assert value["status"] == "offline_contract_only"
    assert value["execution_enabled"] is False and value["admission_authority"] is False
    assert value["hyperparameters"] == {"batch_size": 1, "learning_rate_multiplier": .3, "n_epochs": 1}
    assert value["attempt_id"] != value["original_candidate_id"]
    assert value["suffix"] != world.admission["response"]["suffix"]
    assert world.seen == ["a-extract"]
    assert set(world.commits) == {world.root / name for name in r.SOURCES} | {r.AMENDMENT}
    assert value["contract_sha256"] == r.canonical_hash({k: v for k, v in value.items() if k != "contract_sha256"})
    assert "recovery/bs1-r1" in value["future_paths"]["job_journal"]
    assert set(value["future_paths"]["fresh_upload_journals"]) == {"train", "val"}
    assert len(value["remaining_before_execution"]) == 6
    assert {p.name: p.read_bytes() for p in world.folder.glob("*.json")} == original_bytes
    assert not r.LOCAL.exists()
    assert not any(hasattr(r, name) for name in ("submit", "upload", "collect", "run", "cancel"))


@pytest.mark.parametrize("defect", ["lead", "question", "action", "attempt", "original", "batch", "boolean_batch", "epochs", "guard", "registration", "oom_status", "oom_summary"])
def test_amendment_must_authorize_only_exact_pilot(world, defect):
    value = deepcopy(world.decision)
    if defect == "lead": value["decision"]["by"] = "codex"
    elif defect == "question": value["decision"]["question_id"] = "Q0"
    elif defect == "action": value["action"] = "cancel_original_grid"
    elif defect == "attempt": value["attempt_id"] = "a-code-e1-lr03-bs1-r1"
    elif defect == "original": value["original_candidate_id"] = "a-extract-e2-lr03"
    elif defect == "batch": value["hyperparameters"]["batch_size"] = 4
    elif defect == "boolean_batch": value["hyperparameters"]["batch_size"] = True
    elif defect == "epochs": value["hyperparameters"]["n_epochs"] = 2
    else:
        key = {"guard": "original_guard_plan_sha256", "registration": "original_preregistration_sha256",
               "oom_status": "oom_status_sha256", "oom_summary": "oom_summary_sha256"}[defect]
        value[key] = "wrong"
    r.train.save(r.AMENDMENT, value)
    with pytest.raises(ValueError, match="pilot amendment"):
        contract(world)
    assert not world.seen


@pytest.mark.parametrize("defect", ["not_oom", "different_job", "wrong_batch", "succeeded", "wrong_summary"])
def test_exact_failed_original_oom_proof_required_even_if_amendment_hash_matches(world, defect):
    status, summary = deepcopy(world.status), deepcopy(world.summary)
    if defect == "not_oom": status["error"]["message"] = "Unrelated service error"
    elif defect == "different_job": status["id"] = "ftjob-foreign"
    elif defect == "wrong_batch": status["hyperparameters"]["batch_size"] = 16
    elif defect == "succeeded": status["status"] = "succeeded"
    else: summary["job_id"] = "ftjob-foreign"
    r.train.save(world.folder / "status.json", status)
    r.train.save(world.folder / "summary.json", summary)
    value = deepcopy(world.decision)
    value["oom_status_sha256"] = r.hash_file(world.folder / "status.json")
    value["oom_summary_sha256"] = r.hash_file(world.folder / "summary.json")
    r.train.save(r.AMENDMENT, value)
    with pytest.raises(ValueError, match="failed batch-32 OOM"):
        contract(world)


def test_uncommitted_source_or_amendment_blocks_contract(world, monkeypatch):
    def fail(path): raise ValueError("uncommitted")
    monkeypatch.setattr(r.train, "committed_bytes", fail)
    with pytest.raises(ValueError): contract(world)


def test_original_guard_must_exist(world):
    (r.guard.LOCAL / "plan.json").unlink()
    with pytest.raises(ValueError, match="guard plan"):
        contract(world)


def test_training_and_schema_bytes_cannot_change(world):
    world.admission["input_hashes"] = {"train.jsonl": "different"}
    with pytest.raises(ValueError, match="cannot change"):
        contract(world)


def test_source_or_proof_mutation_during_checks_fails_closed(world, monkeypatch):
    def changed(pack, spec):
        (world.root / r.SOURCES[0]).write_text("changed")
        return deepcopy(world.inputs)
    monkeypatch.setattr(r.train, "validate_inputs", changed)
    with pytest.raises(ValueError, match="changed during checks"):
        contract(world)
