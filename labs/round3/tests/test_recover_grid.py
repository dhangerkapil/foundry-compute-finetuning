"""Offline recovery integration with real one-POST journals and fake SDK."""
from contextlib import nullcontext
from copy import deepcopy
from types import SimpleNamespace

import pytest

from labs.round3 import recover_grid as r, recovery_validation


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "ROOT", tmp_path)
    monkeypatch.setattr(r, "PUBLIC", tmp_path / "evidence/round3/recovery/bs1-r1")
    monkeypatch.setattr(r, "LOCAL", tmp_path / "outputs/round3/recovery/bs1-r1")
    monkeypatch.setattr(r, "AMENDMENT", r.PUBLIC / "amendment.json")
    monkeypatch.setattr(r.train, "PUBLIC", tmp_path / "evidence/round3")
    r.train.save(r.AMENDMENT, {"fixture": True})
    for name in r.SOURCES:
        path = tmp_path / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text("source " + name)
    folder = tmp_path / "data/packs/a-extract/round3"
    folder.mkdir(parents=True)
    for name in r.train.INPUT_NAMES: (folder / name).write_text("fixture " + name)
    checked = {"hashes": {name: r.hash_file(folder / name) for name in r.train.INPUT_NAMES},
               "schemas": {"fixture": "s" * 64}, "estimated_usd_per_epoch": 2.0, "estimate_basis": "fixture"}
    binding = {"amendment_sha256": r.hash_file(r.AMENDMENT), "amendment_commit": "c" * 40,
        "original_preregistration_sha256": "p" * 64, "original_guard_plan_sha256": "g" * 64,
        "source_hashes": {name: r.hash_file(tmp_path / name) for name in r.SOURCES},
        "source_commits": {name: "c" * 40 for name in r.SOURCES}}
    monkeypatch.setattr(r, "registration", lambda settings: ({"fixture": True}, deepcopy(binding)))
    monkeypatch.setattr(r.train, "validate_inputs", lambda pack, spec: deepcopy(checked))
    monkeypatch.setattr(r.train, "checked_admission", lambda settings, cid: {"candidate_id": cid, "pack": "a-extract",
        "preregistration_sha256": binding["original_preregistration_sha256"], "schema_hashes": deepcopy(checked["schemas"]),
        "input_hashes": deepcopy(checked["hashes"])})
    monkeypatch.setattr(r.train, "enabled", lambda root: None)
    monkeypatch.setattr(r.train, "account_hash", lambda settings: "a" * 64)
    monkeypatch.setattr(r.train, "resource_lock", lambda *args: nullcontext())
    monkeypatch.setattr(recovery_validation, "build_contract", lambda *args, **kwargs: {})
    validations, events, resources = [], [], []
    monkeypatch.setattr(r, "mark_terminal", lambda admission: events.append(("TERMINAL", admission["attempt_id"])))
    def validate(intent, contract):
        assert intent["hyperparameters"]["batch_size"] == 1
        assert intent["original_candidate_id"] + "-bs1-r1" == intent["attempt_id"]
        validations.append(intent["attempt_id"])
    monkeypatch.setattr(recovery_validation, "validate_admission", validate)
    monkeypatch.setattr(r.train, "register", lambda *args: resources.append(args))
    lifecycle = {"created_epoch": 10000., "delete_by_epoch": 96400., "delete_by": "1970-01-02T02:46:40+00:00", "scope_hash": "z" * 64}
    def ready(settings, cid):
        events.append(("guard", cid)); return deepcopy(lifecycle)
    monkeypatch.setattr(r, "guard_ready", ready)
    controls = {"lose_post": False}
    jobs, uploads = {}, []
    def create(**kwargs):
        cid = validations[-1]
        assert (r.PUBLIC / "training" / cid / "intent.json").exists()
        assert r.train.read(r.LOCAL / "training" / cid / "job.json")["status"] == "pending"
        assert "T83 recovery bs1-r1 " + cid in (tmp_path / "evidence/SPEND.md").read_text()
        events.append(("POST", cid))
        value = {"id": "ftjob-" + cid, "created_at": 10001, "model": "gpt-oss-20b-11", "status": "pending",
            "training_file": kwargs["training_file"], "validation_file": kwargs["validation_file"],
            "suffix": kwargs["suffix"], "hyperparameters": kwargs["method"]["supervised"]["hyperparameters"]}
        jobs[value["id"]] = value
        if controls["lose_post"]: raise TimeoutError("private lost response")
        return deepcopy(value)
    def upload(**kwargs):
        name = kwargs["file"][0]
        uploads.append(name); events.append(("UPLOAD", name))
        return {"id": "file-fresh-" + name.replace(".", "-"), "status": "processed"}
    class Client:
        def __init__(self):
            self.files = SimpleNamespace(create=upload, retrieve=lambda fid: {"id": fid, "status": "processed"})
            self.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(create=create,
                retrieve=lambda jid: deepcopy(jobs[jid]), list_events=lambda jid: {"data": [{"message": "Training tokens billed: 0"}]},
                checkpoints=SimpleNamespace(list=lambda jid: {"data": []})))
        def with_options(self, **kwargs):
            assert kwargs.get("max_retries", 0) == 0
            return self
        def __enter__(self): return self
        def __exit__(self, *args): return False
    monkeypatch.setattr(r.train, "client_for", lambda settings: Client())
    # Receipts contain no private fixture identifiers; avoid requiring full Settings for save redaction.
    original_write_once = r.train.write_once
    monkeypatch.setattr(r.train, "write_once", lambda path, value, settings=None: original_write_once(path, value))
    original_save = r.train.save
    monkeypatch.setattr(r.train, "save", lambda path, value, settings=None: original_save(path, value))
    return SimpleNamespace(settings=SimpleNamespace(openai_endpoint="https://fixture.example/openai/v1"),
        root=tmp_path, events=events, resources=resources, lifecycle=lifecycle, controls=controls,
        jobs=jobs, uploads=uploads, binding=binding, validations=validations, checked=checked)


def test_full_grid_fresh_uploads_one_post_each_and_exact_journals(world):
    for epoch in (1, 2, 3):
        value = r.submit(world.settings, "a-extract", epoch)
        cid = r.candidate_id("a-extract", epoch)
        assert r.checked_admission(world.settings, cid)["response"] == value
    assert world.uploads == ["train.jsonl", "val.jsonl"]
    assert len([e for e in world.events if e[0] == "POST"]) == 3
    assert world.events[0][0] == "guard"
    r.submit(world.settings, "a-extract", 1)
    assert len([e for e in world.events if e[0] == "POST"]) == 3
    assert not (world.root / "evidence/round3/training").exists()
    assert all(row[2] == world.lifecycle["delete_by"] for row in world.resources)


def test_guard_absence_blocks_even_first_upload(world, monkeypatch):
    def absent(*args): raise ValueError("no live recovery guard")
    monkeypatch.setattr(r, "guard_ready", absent)
    with pytest.raises(ValueError): r.submit(world.settings, "a-extract", 1)
    assert world.uploads == [] and not world.jobs


def test_unknown_post_remains_pending_and_never_replays(world):
    world.controls["lose_post"] = True
    with pytest.raises(TimeoutError): r.submit(world.settings, "a-extract", 1)
    with pytest.raises(RuntimeError, match="unknown outcome"):
        r.submit(world.settings, "a-extract", 1)
    assert len([e for e in world.events if e[0] == "POST"]) == 1


def test_changed_data_after_validation_blocks_upload(world):
    (world.root / "data/packs/a-extract/round3/train.jsonl").write_text("changed")
    with pytest.raises(ValueError, match="input changed"):
        r.submit(world.settings, "a-extract", 1)
    assert world.uploads == []


def test_changed_sources_refuse_new_operation(world):
    (world.root / r.SOURCES[0]).write_text("changed")
    with pytest.raises(ValueError, match="sources changed"):
        r.submit(world.settings, "a-extract", 1)
    assert world.uploads == []


def test_original_schema_mismatch_blocks_before_any_upload(world, monkeypatch):
    monkeypatch.setattr(r.train, "checked_admission", lambda *args: {"candidate_id": "a-extract-e1-lr03", "pack": "a-extract",
        "preregistration_sha256": world.binding["original_preregistration_sha256"], "input_hashes": world.checked["hashes"],
        "schema_hashes": {"fixture": "different"}})
    with pytest.raises(ValueError, match="original admission"):
        r.submit(world.settings, "a-extract", 1)
    assert world.uploads == []


def test_other_pack_requires_an_original_oom_but_one_epoch_authorizes_full_grid(world, monkeypatch):
    with pytest.raises(ValueError, match="terminal OOM"):
        r.eligible(world.settings, "b-code", 2)
    original = {"id": "ftjob-old", "model": "gpt-oss-20b-11", "training_file": "file-old-train",
                "validation_file": "file-old-val", "created_at": 9000, "suffix": "original"}
    monkeypatch.setattr(r.train, "checked_admission", lambda settings, cid: {"response": original})
    r.train.save(r.train.PUBLIC / "training/b-code-e1-lr03/status.json",
        {**original, "status": "failed", "error": {"message": "Out Of Memory!"}})
    assert r.eligible(world.settings, "b-code", 3)["job_id"] == "ftjob-old"


def test_changed_admission_or_journal_is_rejected(world):
    r.submit(world.settings, "a-extract", 1)
    cid = r.candidate_id("a-extract", 1)
    path = r.LOCAL / "training" / cid / "job.json"
    journal = r.train.read(path); journal["contract"]["training_file"] = "file-foreign"
    r.train.save(path, journal)
    with pytest.raises(ValueError, match="one-POST journal"):
        r.checked_admission(world.settings, cid)


def test_terminal_collection_is_get_only_and_never_republishes_summary(world):
    for epoch in (1, 2, 3):
        value = r.submit(world.settings, "a-extract", epoch)
        world.jobs[value["id"]]["status"] = "failed"
    before = len([e for e in world.events if e[0] == "POST"])
    result = r.collect(world.settings, "a-extract", seconds=1)
    assert len(result) == 3 and set(result.values()) == {"failed"}
    path = r.PUBLIC / "training" / r.candidate_id("a-extract", 1) / "summary.json"
    original = path.read_bytes()
    r.collect(world.settings, "a-extract", seconds=1)
    assert path.read_bytes() == original
    assert len([e for e in world.events if e[0] == "POST"]) == before


@pytest.mark.parametrize("receipt", ["summary.json", "status.json"])
def test_cached_terminal_receipts_cannot_switch_job_lineage(world, receipt):
    for epoch in (1, 2, 3):
        value = r.submit(world.settings, "a-extract", epoch)
        world.jobs[value["id"]]["status"] = "failed"
    r.collect(world.settings, "a-extract", seconds=1)
    path = r.PUBLIC / "training" / r.candidate_id("a-extract", 1) / receipt
    value = r.train.read(path)
    value["job_id" if receipt == "summary.json" else "id"] = "ftjob-foreign"
    r.train.save(path, value)
    before = len([e for e in world.events if e[0] == "TERMINAL"])
    with pytest.raises(ValueError, match="Cached recovery summary or terminal lineage"):
        r.collect(world.settings, "a-extract", seconds=1)
    assert len([e for e in world.events if e[0] == "TERMINAL"]) == before
