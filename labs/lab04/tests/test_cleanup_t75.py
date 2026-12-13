"""Offline tests of irreversible cleanup admission, archive integrity and retries."""
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace

import httpx
from openai import NotFoundError
import pytest

from labs.lab04 import cleanup_t75 as cleanup
from labs.lab04 import run_cloud


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def missing():
    return NotFoundError("missing", response=httpx.Response(404,
        request=httpx.Request("GET", "https://fixture.invalid/files")), body={})


class Files:
    def __init__(self, lab):
        self.lab = lab
        self.contents = {"file-train": b"training bytes", "file-validation": b"validation bytes",
                         "file-result": b"step,reward\n1,0.5\n"}
        self.calls = []
        self.mode = "success"
        self.inventory_mode = "success"

    def retrieve(self, identifier):
        self.calls.append(("get", identifier))
        if identifier not in self.contents:
            raise missing()
        return {"id": identifier, "bytes": len(self.contents[identifier]), "created_at": 100,
                "purpose": "fine-tune-results" if identifier == "file-result" else "fine-tune"}

    def content(self, identifier):
        self.calls.append(("content", identifier))
        return SimpleNamespace(read=lambda: self.contents[identifier])

    def list(self, **kwargs):
        self.calls.append(("list", None))
        if self.inventory_mode == "error":
            raise RuntimeError("inventory unavailable")
        return {"data": [{"id": identifier} for identifier in self.contents],
                "has_more": self.inventory_mode == "incomplete"}

    def delete(self, identifier):
        # The intent must be durable before each cloud mutation.
        journal = cleanup.run.read(self.lab.local / "artifact-cleanup.json")
        row = next(r for r in journal["files"] if r["id"] == identifier)
        assert row["status"] == "delete_pending"
        assert row["attempts"][-1]["status"] == "intent"
        assert (self.lab.public / "artifact-archive.json").exists()
        self.calls.append(("delete", identifier))
        if self.mode == "timeout_before":
            raise TimeoutError("Authorization: SECRET must never be saved")
        if self.mode != "still_visible":
            self.contents.pop(identifier)
        if self.mode == "timeout_after":
            raise TimeoutError("Authorization: SECRET must never be saved")
        return {"id": identifier, "deleted": True}


@pytest.fixture
def lab(tmp_path, monkeypatch):
    run = cleanup.run
    root = tmp_path / "repo"
    local, public, data = root / "outputs", root / "evidence/t75", root / "data"
    for directory in (local, public, data):
        directory.mkdir(parents=True)
    for name, value in (("ROOT", root), ("LOCAL", local), ("PUBLIC", public), ("DATA", data), ("RUN_KEY", "t75")):
        monkeypatch.setattr(run, name, value)
    monkeypatch.setattr(run_cloud, "LOCAL", root / "locks")
    monkeypatch.setattr(run, "context", lambda settings: "context")
    monkeypatch.setattr(run, "receipt", lambda name, value, settings: write(public / name, value))
    monkeypatch.setattr(cleanup, "enabled", lambda: None)
    (data / "test.jsonl").write_text('{"id":"case1"}\n{"id":"case2"}\n', encoding="utf-8")
    spec = {"prepared_sha256": {"train.jsonl": hashlib.sha256(b"training bytes").hexdigest(),
                               "validation.jsonl": hashlib.sha256(b"validation bytes").hexdigest()},
            "counts": {"test": 2}, "data_sha256": {"test.jsonl": cleanup.sha(data / "test.jsonl")}}
    write(local / "spec.json", spec)
    for role, name, identifier, content in (("training", "train", "file-train", b"training bytes"),
                                            ("validation", "validation", "file-validation", b"validation bytes")):
        (local / (name + ".jsonl")).write_bytes(content)
        write(local / (role + ".json"), {"status": "recorded", "response": {"id": identifier},
            "contract": {"sha256": hashlib.sha256(content).hexdigest()}})
    (public / "result-file-result.csv").write_bytes(b"step,reward\n1,0.5\n")
    job = {"id": "ftjob-owned", "status": "succeeded", "created_at": 100, "finished_at": 200,
           "training_file": "file-train", "validation_file": "file-validation", "result_files": ["file-result"],
           "fine_tuned_model": "MAI-Test.ft-final"}
    outcome = {"job_id": job["id"], "status": "scored", "final_model": job["fine_tuned_model"]}
    write(public / "serving-outcome.json", outcome)
    write(public / "accounting.json", {"job_id": job["id"], "status": job["status"]})
    for key in ("tuned", "frontier"):
        write(public / (key + ".json"), {"complete": True, "sample_count": 2,
            "rows": [{"id": name, "status": "returned"} for name in ("case1", "case2")],
            "spec_sha256": cleanup.sha(local / "spec.json"), "dataset_sha256": spec["data_sha256"]["test.jsonl"],
            "model": job["fine_tuned_model"] if key == "tuned" else "reference"})
    write(local / "deployments.json", {"context_sha256": "context", "rows": [
        {"name": "fsi-lab04-tuned-t75a-globalstandard", "model": job["fine_tuned_model"], "status": "deleted"}]})
    monkeypatch.setattr(run, "exact_job", lambda settings, client: deepcopy(job))
    monkeypatch.setattr(run, "arm", lambda *args, **kwargs: {"status_code": 200, "response": {"value": []}})
    monkeypatch.setattr(cleanup.jobs, "list_events", lambda *args, **kwargs: [{"id": "evt-terminal"}])
    monkeypatch.setattr(cleanup.jobs, "list_checkpoints", lambda *args, **kwargs: [{"id": "checkpoint-retained"}])
    value = SimpleNamespace(root=root, local=local, public=public, data=data, spec=spec, job=job,
                            settings=SimpleNamespace(), registry=[])
    value.files = Files(value)
    value.client = SimpleNamespace(files=value.files)
    def options(**kwargs):
        assert kwargs == {"max_retries": 0}
        return value.client
    value.client.with_options = options
    monkeypatch.setattr(cleanup, "mark_registry", lambda identifier, status: value.registry.append((identifier, status)))
    return value


def invoke(lab, *, execute=True):
    return cleanup.cleanup(lab.settings, None, client=lab.client, execute=execute)


def delete_calls(lab):
    return [value for method, value in lab.files.calls if method == "delete"]


def test_dry_run_archives_exact_bytes_without_cloud_mutations(lab):
    result = invoke(lab, execute=False)
    assert result["status"] == "planned"
    assert not delete_calls(lab)
    manifest = cleanup.run.read(lab.public / "artifact-archive.json")
    assert {r["id"] for r in manifest["plans"]} == {"file-train", "file-validation", "file-result"}
    for name, expected in manifest["archive_sha256"].items():
        assert cleanup.sha(lab.public / "artifact-archive" / name) == expected
    assert any(r["kind"] == "model" and "retained" in r["reason"] for r in result["retained"])


@pytest.mark.parametrize("status", ["running", "queued", "validating_files"])
def test_nonterminal_training_never_reads_or_deletes_files(lab, status):
    lab.job["status"] = status
    with pytest.raises(ValueError, match="terminal"):
        invoke(lab)
    assert lab.files.calls == []


@pytest.mark.parametrize("change", ["partial", "wrong_job", "wrong_model", "incomplete_score", "wrong_test_hash"])
def test_unfinished_or_mismatched_scoring_blocks_cleanup(lab, change):
    path = lab.public / "serving-outcome.json"
    outcome = cleanup.run.read(path)
    if change == "partial": outcome["status"] = "partial"
    elif change == "wrong_job": outcome["job_id"] = "ftjob-other"
    elif change == "wrong_model": outcome["final_model"] = "model-other"
    else:
        path = lab.public / "tuned.json"
        outcome = cleanup.run.read(path)
        outcome["complete" if change == "incomplete_score" else "dataset_sha256"] = False
    write(path, outcome)
    with pytest.raises(ValueError):
        invoke(lab)
    assert not delete_calls(lab)


@pytest.mark.parametrize("change", ["wrong_context", "active", "visible", "inventory_incomplete"])
def test_owned_deployments_must_be_terminal_and_absent(lab, monkeypatch, change):
    path = lab.local / "deployments.json"
    state = cleanup.run.read(path)
    if change == "wrong_context": state["context_sha256"] = "other"
    elif change == "active": state["rows"][0]["status"] = "ready"
    else:
        response = {"value": [{"name": state["rows"][0]["name"]}]} if change == "visible" else {"value": [], "nextLink": "more"}
        monkeypatch.setattr(cleanup.run, "arm", lambda *a, **k: {"status_code": 200, "response": response})
    write(path, state)
    with pytest.raises(ValueError):
        invoke(lab)
    assert not delete_calls(lab)


@pytest.mark.parametrize("change", ["remote_bytes", "local_result", "upload_id", "accounting_job", "telemetry_error"])
def test_incomplete_or_changed_archives_block_all_deletion(lab, monkeypatch, change):
    if change == "remote_bytes": lab.files.contents["file-result"] = b"different bytes"
    elif change == "local_result": (lab.public / "result-file-result.csv").unlink()
    elif change == "upload_id":
        path = lab.local / "training.json"
        value = cleanup.run.read(path)
        value["response"]["id"] = "file-other"
        write(path, value)
    elif change == "accounting_job":
        write(lab.public / "accounting.json", {"job_id": "ftjob-other", "status": "succeeded"})
    else:
        def fail(*args, **kwargs): raise RuntimeError("telemetry unavailable")
        monkeypatch.setattr(cleanup.jobs, "list_checkpoints", fail)
    with pytest.raises((ValueError, FileNotFoundError, RuntimeError)):
        invoke(lab)
    assert not delete_calls(lab)


def test_cleanup_deletes_exact_owned_files_and_second_run_is_idempotent(lab):
    lab.files.contents["file-unrelated"] = b"must be retained"
    first = invoke(lab)
    assert first["status"] == "complete"
    assert delete_calls(lab) == ["file-train", "file-validation", "file-result"]
    assert lab.files.contents == {"file-unrelated": b"must be retained"}
    assert invoke(lab)["status"] == "complete"
    assert len(delete_calls(lab)) == 3
    assert len(lab.registry) == 6
    assert (lab.public / "result-file-result.csv").exists()
    assert (lab.local / "train.jsonl").exists()


def test_lost_delete_response_reconciles_absence_without_replaying(lab):
    lab.files.mode = "timeout_after"
    assert invoke(lab)["status"] == "complete"
    assert len(delete_calls(lab)) == 3
    state = cleanup.run.read(lab.local / "artifact-cleanup.json")
    assert all(row["attempts"][0]["error"]["type"] == "TimeoutError" for row in state["files"])
    assert "SECRET" not in (lab.local / "artifact-cleanup.json").read_text(encoding="utf-8")
    assert invoke(lab)["status"] == "complete"
    assert len(delete_calls(lab)) == 3


@pytest.mark.parametrize("mode", ["timeout_before", "still_visible"])
def test_unknown_or_visible_delete_is_journaled_and_reconciled_before_retry(lab, mode):
    lab.files.mode = mode
    with pytest.raises(RuntimeError, match="unconfirmed"):
        invoke(lab)
    assert delete_calls(lab) == ["file-train"]
    state = cleanup.run.read(lab.local / "artifact-cleanup.json")
    assert state["files"][0]["status"] == "delete_unconfirmed"
    lab.files.mode = "success"
    cut = len(lab.files.calls)
    assert invoke(lab)["status"] == "complete"
    retry_calls = lab.files.calls[cut:]
    assert retry_calls.index(("get", "file-train")) < retry_calls.index(("delete", "file-train"))
    assert delete_calls(lab) == ["file-train", "file-train", "file-validation", "file-result"]


@pytest.mark.parametrize("mode", ["error", "incomplete"])
def test_scope_404_or_incomplete_inventory_is_never_confirmed_deletion(lab, mode):
    lab.files.inventory_mode = mode
    with pytest.raises((ValueError, RuntimeError)):
        invoke(lab)
    assert delete_calls(lab) == ["file-train"]
    state = cleanup.run.read(lab.local / "artifact-cleanup.json")
    assert state["files"][0]["status"] == "delete_unconfirmed"
    assert lab.registry == []
    lab.files.inventory_mode = "success"
    assert invoke(lab)["status"] == "complete"
    assert delete_calls(lab) == ["file-train", "file-validation", "file-result"]


@pytest.mark.parametrize("malformed", ["empty_has_more", "null_data", "later_empty_has_more"])
def test_sdk_pages_cannot_hide_incomplete_file_inventory(lab, monkeypatch, malformed):
    from openai.pagination import SyncCursorPage
    from openai.types import FileObject
    broken = SyncCursorPage[FileObject].model_construct(
        data=None if malformed == "null_data" else [], has_more=malformed != "null_data")
    page = broken
    if malformed == "later_empty_has_more":
        page = SyncCursorPage[FileObject].model_construct(
            data=[FileObject.model_construct(id="file-unrelated")], has_more=True)
        monkeypatch.setattr(type(page), "get_next_page", lambda self: broken)
    monkeypatch.setattr(lab.files, "list", lambda **kwargs: page)
    with pytest.raises(ValueError, match="inventory is incomplete"):
        invoke(lab)
    assert delete_calls(lab) == ["file-train"]
    assert lab.registry == []
    state = cleanup.run.read(lab.local / "artifact-cleanup.json")
    assert state["files"][0]["status"] == "delete_unconfirmed"


def test_changed_snapshot_after_dry_run_blocks_mutation(lab):
    invoke(lab, execute=False)
    (lab.public / "artifact-archive/training-events.json").write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="snapshot changed"):
        invoke(lab)
    assert not delete_calls(lab)


def test_changed_manifest_after_dry_run_blocks_mutation(lab):
    invoke(lab, execute=False)
    (lab.public / "artifact-archive.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="manifest changed"):
        invoke(lab)
    assert not delete_calls(lab)


def test_no_final_model_can_clean_terminal_failure_without_serving_deployment(lab):
    lab.job.update(status="failed", fine_tuned_model=None)
    write(lab.public / "accounting.json", {"job_id": lab.job["id"], "status": "failed"})
    write(lab.public / "serving-outcome.json", {"job_id": lab.job["id"], "status": "no_final_model"})
    (lab.local / "deployments.json").unlink()
    assert invoke(lab)["status"] == "complete"
