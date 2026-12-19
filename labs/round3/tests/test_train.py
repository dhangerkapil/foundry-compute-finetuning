"""Offline regressions for paid admission boundaries and exact resume identity."""
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from labs.round3 import train


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(train, "ROOT", tmp_path)
    monkeypatch.setattr(train, "PUBLIC", tmp_path / "evidence/round3")
    monkeypatch.setattr(train, "LOCAL", tmp_path / "outputs/round3")
    monkeypatch.setattr(train, "enabled", lambda *args: "enabled")
    monkeypatch.setattr(train, "resource_lock", lambda *args: nullcontext())
    settings = SimpleNamespace(
        openai_endpoint="https://example.openai.azure.com/",
        project_endpoint="https://example.services.ai.azure.com/api/projects/demo-project",
        subscription_id="example-subscription", tenant_id="example-tenant",
        resource_group="demo-resource-group", account_name="demo-account", project_name="demo-project",
        account_resource_id="example-account-identity")
    spec = {"schema_version": 1, "task": "T83", "model": "gpt-oss-20b", "training_type": "global",
            "learning_rate_multiplier": 0.3, "epochs": [1, 2, 3],
            "inputs": {pack: {"generator_version": "1.7.8", "hashes": {}} for pack in train.PACKS}}
    spec["source_bindings"] = {}
    for relative in train.SOURCE_PATHS:
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("offline source", encoding="utf-8")
        spec["source_bindings"][relative] = train.hash_file(path)
    for pack in train.PACKS:
        folder = tmp_path / "data/packs" / pack / "round3"
        folder.mkdir(parents=True)
        for name in train.INPUT_NAMES:
            (folder / name).write_text(name + "\n", encoding="utf-8")
        spec["inputs"][pack]["hashes"] = {name: train.hash_file(folder / name) for name in train.INPUT_NAMES}
    train.save(train.PUBLIC / "preregistration.json", spec)
    for command in (["git", "init", "-q"], ["git", "config", "user.name", "Offline Test"],
                    ["git", "config", "user.email", "test@example.org"],
                    ["git", "config", "core.autocrlf", "false"],
                    ["git", "add", "evidence/round3/preregistration.json"],
                    ["git", "commit", "-qm", "Freeze validation-only experiment"]):
        subprocess.run(command, cwd=tmp_path, check=True, capture_output=True)
    def validate(pack, current):
        return {"hashes": current["inputs"][pack]["hashes"], "schemas": {},
                "estimated_usd_per_epoch": 4.25, "estimate_basis": "Offline estimate"}
    monkeypatch.setattr(train, "validate_inputs", validate)
    sdk = MagicMock()
    sdk.__enter__.return_value = sdk
    sdk.with_options.return_value = sdk
    def upload(**kwargs):
        return {"id": "file-" + kwargs["file"][0].split(".")[0], "status": "pending"}
    sdk.files.create.side_effect = upload
    sdk.files.retrieve.side_effect = lambda identity: {"id": identity, "status": "processed"}
    def create(**kwargs):
        return {"id": "ftjob-" + kwargs["suffix"], "status": "queued", "created_at": 1797000000,
                "model": "gpt-oss-20b-11", "training_file": kwargs["training_file"],
                "validation_file": kwargs["validation_file"], "suffix": kwargs["suffix"]}
    sdk.fine_tuning.jobs.create.side_effect = create
    monkeypatch.setattr(train, "client_for", lambda _: sdk)
    return tmp_path, settings, spec, sdk


def test_uncommitted_preregistration_blocks_every_upload(workspace):
    root, settings, _, sdk = workspace
    path = train.PUBLIC / "preregistration.json"
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="must be committed"):
        train.submit(settings, "a-extract", 1)
    sdk.files.create.assert_not_called()
    sdk.fine_tuning.jobs.create.assert_not_called()


def test_changed_scorer_blocks_upload_before_training(workspace):
    root, settings, _, sdk = workspace
    (root / "labs/round3/score.py").write_text("different metric", encoding="utf-8")
    with pytest.raises(ValueError, match="source changed"):
        train.submit(settings, "a-code", 1)
    sdk.files.create.assert_not_called()
    sdk.fine_tuning.jobs.create.assert_not_called()


def test_epoch_jobs_share_uploads_and_resume_without_repeating_post(workspace):
    root, settings, _, sdk = workspace
    first = train.submit(settings, "a-extract", 1)
    assert train.submit(settings, "a-extract", 1) == first
    second = train.submit(settings, "a-extract", 2)
    assert first["id"] != second["id"]
    assert sdk.files.create.call_count == 2
    assert sdk.fine_tuning.jobs.create.call_count == 2
    assert first["training_file"] == second["training_file"]
    assert first["validation_file"] == second["validation_file"]
    spend = (root / "evidence/SPEND.md").read_text()
    assert spend.count("<!-- T83 training a-extract-e1-lr03 -->") == 1
    resources = train.read_registry(root / "evidence/RESOURCES.md")
    assert len(resources) == 4
    assert {r.owner_task for r in resources} == {"T83"}


def test_uncertain_job_post_is_never_replayed(workspace):
    _, settings, _, sdk = workspace
    sdk.fine_tuning.jobs.create.side_effect = TimeoutError("lost after send")
    with pytest.raises(TimeoutError):
        train.submit(settings, "b-code", 1)
    with pytest.raises(RuntimeError, match="unknown outcome"):
        train.submit(settings, "b-code", 1)
    assert sdk.fine_tuning.jobs.create.call_count == 1
    journal = train.read(train.LOCAL / "training/b-code-e1-lr03/job.json")
    assert journal["status"] == "pending"


def test_changed_account_cannot_resume_recorded_job(workspace):
    _, settings, _, sdk = workspace
    train.submit(settings, "a-code", 1)
    settings.account_resource_id = "different-account"
    with pytest.raises(ValueError, match="account"):
        train.submit(settings, "a-code", 1)
    assert sdk.fine_tuning.jobs.create.call_count == 1


def test_input_drift_during_upload_prevents_training_post(workspace):
    root, settings, _, sdk = workspace
    original = sdk.files.retrieve.side_effect
    def drift(identity):
        path = root / "data/packs/a-extract/round3/train.jsonl"
        path.write_text("changed after initial validation", encoding="utf-8")
        return original(identity)
    sdk.files.retrieve.side_effect = drift
    with pytest.raises(ValueError, match="input changed"):
        train.submit(settings, "a-extract", 1)
    sdk.fine_tuning.jobs.create.assert_not_called()


def test_collection_is_get_only_and_rejects_different_job_identity(workspace):
    _, settings, _, sdk = workspace
    admitted = train.submit(settings, "a-code", 1)
    sdk.files.create.reset_mock()
    sdk.fine_tuning.jobs.create.reset_mock()
    sdk.fine_tuning.jobs.retrieve.return_value = {**admitted, "status": "running"}
    assert train.collect_one(settings, "a-code-e1-lr03", sdk)["status"] == "running"
    sdk.fine_tuning.jobs.retrieve.return_value = {**admitted, "training_file": "file-impostor"}
    with pytest.raises(ValueError, match="Observed job identity"):
        train.collect_one(settings, "a-code-e1-lr03", sdk)
    sdk.files.create.assert_not_called()
    sdk.fine_tuning.jobs.create.assert_not_called()


def test_terminal_collection_preserves_failed_jobs_and_unknown_cost(workspace, monkeypatch):
    root, settings, _, sdk = workspace
    admitted = train.submit(settings, "b-extract", 3)
    sdk.fine_tuning.jobs.retrieve.return_value = {**admitted, "status": "failed", "result_files": []}
    monkeypatch.setattr(train.jobs, "list_events", lambda *args, **kwargs: [])
    monkeypatch.setattr(train.jobs, "list_checkpoints", lambda *args, **kwargs: [])
    train.collect_one(settings, "b-extract-e3-lr03", sdk)
    summary = train.read(train.PUBLIC / "training/b-extract-e3-lr03/summary.json")
    assert summary["status"] == "failed"
    assert summary["cost_estimate_usd"] is None
    resources = train.read_registry(root / "evidence/RESOURCES.md")
    assert next(r for r in resources if r.name == admitted["id"]).status == "terminal"


def test_failure_receipt_never_records_sensitive_exception_text(workspace):
    _, _, _, _ = workspace
    secret = "Bearer impossible-secret-sample; https://sensitive.example/path?sig=secret"
    value = train.failure("collect", RuntimeError(secret), "a-code-e1-lr03")
    assert value["error_type"] == "RuntimeError"
    assert secret not in json.dumps(value)
    assert "sensitive" not in next((train.PUBLIC / "errors").glob("*.json")).read_text()


def test_invalid_window_rejected_without_service_reads(workspace):
    _, settings, _, sdk = workspace
    for seconds in (0, -1, float("nan"), float("inf"), 14401):
        with pytest.raises(ValueError, match="window"):
            train.collect(settings, seconds=seconds)
    sdk.fine_tuning.jobs.retrieve.assert_not_called()


def test_expiry_check_cannot_cancel_before_fixed_deadline(workspace):
    _, settings, _, sdk = workspace
    train.submit(settings, "a-extract", 1)
    result = train.expire(settings)
    assert result["admission_authority"] is False
    assert result["outcomes"][0]["status"] == "not_due"
    sdk.fine_tuning.jobs.cancel.assert_not_called()
    sdk.fine_tuning.jobs.retrieve.assert_not_called()


def test_expiry_cancels_only_the_exact_due_job(workspace, monkeypatch):
    _, settings, _, sdk = workspace
    admitted = train.submit(settings, "a-extract", 1)
    monkeypatch.setattr(train, "_deadline", lambda _: "2000-01-01T00:00:00+00:00")
    sdk.fine_tuning.jobs.retrieve.return_value = {**admitted, "status": "running"}
    sdk.fine_tuning.jobs.cancel.return_value = {"id": admitted["id"], "status": "cancelling"}
    result = train.expire(settings)
    sdk.fine_tuning.jobs.cancel.assert_called_once_with(admitted["id"])
    assert result["outcomes"][0]["status"] == "cancel_requested"
    sdk.fine_tuning.jobs.cancel.reset_mock()
    sdk.fine_tuning.jobs.retrieve.return_value = {**admitted, "training_file": "file-impostor"}
    with pytest.raises(ValueError, match="no cancellation sent"):
        train.expire(settings)
    sdk.fine_tuning.jobs.cancel.assert_not_called()


def test_validates_real_round3_inputs_without_opening_held_out_files(monkeypatch):
    """A meaningful integration check of all four approved train/val packs."""
    real_root = Path(__file__).resolve().parents[3]
    real_hash_file = train.hash_file
    opened = []
    def recording(path):
        relative = Path(path).relative_to(real_root).as_posix()
        assert "/sealed-" not in relative and not relative.endswith("/test.jsonl")
        opened.append(relative)
        return real_hash_file(path)
    monkeypatch.setattr(train, "hash_file", recording)
    spec = {"inputs": {pack: {"generator_version": "1.7.8", "hashes": {
        name: real_hash_file(real_root / "data/packs" / pack / "round3" / name)
        for name in train.INPUT_NAMES}} for pack in train.PACKS}}
    for pack in train.PACKS:
        result = train.validate_inputs(pack, spec)
        assert result["counts"] == {"train": 2400, "val": 300}
        assert result["estimated_usd_per_epoch"] > 0
    assert len(opened) > 20
