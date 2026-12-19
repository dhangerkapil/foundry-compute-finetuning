from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from fsi_ft import jobs


@pytest.fixture
def settings():
    return SimpleNamespace(openai_endpoint="https://example.openai.azure.com/")


@pytest.fixture
def client():
    sdk = Mock()
    sdk.with_options.return_value = sdk
    sdk.fine_tuning.jobs.create.return_value = {"id": "ftjob-example", "status": "queued"}
    sdk.files.create.return_value = {"id": "file-example", "status": "pending"}
    return sdk


def test_sft_v1_shape_and_resume_do_not_submit_twice(settings, client, tmp_path):
    journal = tmp_path / "job.json"
    params = dict(model="gpt-oss-20b", validation_file="file-val", training_type="global",
                  hyperparameters={"n_epochs": 2, "batch_size": "auto"}, suffix="fsi-lab0",
                  client=client, journal_path=journal)
    first = jobs.submit_sft(settings, "file-train", **params)
    second = jobs.submit_sft(settings, "file-train", **params)
    assert first == second
    client.fine_tuning.jobs.create.assert_called_once_with(
        model="gpt-oss-20b", training_file="file-train", validation_file="file-val",
        method={"type": "supervised", "supervised": {"hyperparameters": {"n_epochs": 2, "batch_size": "auto"}}},
        extra_body={"trainingType": "GlobalStandard"}, suffix="fsi-lab0")
    assert any(call.kwargs.get("max_retries") == 0 for call in client.with_options.call_args_list)
    assert "example.openai.azure.com" not in journal.read_text()


def test_ambiguous_post_blocks_retries(settings, client, tmp_path):
    client.fine_tuning.jobs.create.side_effect = TimeoutError("response lost")
    path = tmp_path / "pending.json"
    with pytest.raises(TimeoutError):
        jobs.submit_sft(settings, "file-train", client=client, journal_path=path)
    with pytest.raises(RuntimeError, match="unknown outcome"):
        jobs.submit_sft(settings, "file-train", client=client, journal_path=path)
    assert client.fine_tuning.jobs.create.call_count == 1


def test_journal_binds_recipe(settings, client, tmp_path):
    path = tmp_path / "job.json"
    jobs.submit_sft(settings, "file-one", client=client, journal_path=path)
    with pytest.raises(ValueError, match="different operation"):
        jobs.submit_sft(settings, "file-two", client=client, journal_path=path)


def test_rft_nested_grader_and_training_type(settings, client, tmp_path):
    grader = {"type": "string_check", "name": "check", "input": "{{sample.output_text}}",
              "reference": "{{item.reference_answer}}", "operation": "eq"}
    jobs.submit_rft(settings, "file-train", model="MAI-Code-1.1-Flash", grader=grader,
                    training_type="developer", hyperparameters={"compute_multiplier": 1.5},
                    client=client, journal_path=tmp_path / "rft.json")
    payload = client.fine_tuning.jobs.create.call_args.kwargs
    assert payload["extra_body"] == {"trainingType": "developerTier"}
    assert payload["method"] == {"type": "reinforcement", "reinforcement": {
        "grader": grader, "hyperparameters": {"compute_multiplier": 1.5}}}


@pytest.mark.parametrize("params", [
    {"training_type": "wrong"}, {"hyperparameters": {"n_epochs": 0}},
    {"hyperparameters": {"n_epochs": 1.5}}, {"hyperparameters": {"n_epochs": True}},
    {"hyperparameters": {"learning_rate_multiplier": float("nan")}},
    {"validation_file": "file-train"}, {"suffix": "../unsafe"},
])
def test_bad_recipes_never_post(settings, client, tmp_path, params):
    with pytest.raises(ValueError):
        jobs.submit_sft(settings, "file-train", client=client, journal_path=tmp_path / "bad.json", **params)
    client.fine_tuning.jobs.create.assert_not_called()


def test_upload_waits_and_can_resume(settings, client, tmp_path, monkeypatch):
    path = tmp_path / "train.jsonl"
    path.write_text('{"messages": []}\n')
    client.files.retrieve.side_effect = [{"id": "file-example", "status": "pending"},
                                       {"id": "file-example", "status": "processed"}]
    monkeypatch.setattr(jobs.time, "sleep", lambda _: None)
    result = jobs.upload_file(settings, path, client=client, journal_path=tmp_path / "upload.json")
    assert result["status"] == "processed"
    assert client.files.create.call_count == 1


def test_upload_receipt_is_available_before_processing_failure(settings, client, tmp_path):
    path = tmp_path / "train.jsonl"
    path.write_text('{"messages": []}\n')
    client.files.retrieve.return_value = {"id": "file-example", "status": "error"}
    receipt = Mock()
    with pytest.raises(RuntimeError, match="processing ended"):
        jobs.upload_file(settings, path, client=client, journal_path=tmp_path / "upload.json", on_created=receipt)
    receipt.assert_called_once_with({"id": "file-example", "status": "pending"})


def test_monitor_timeout_retains_job(settings, client, monkeypatch):
    client.fine_tuning.jobs.retrieve.return_value = {"id": "ftjob-example", "status": "running"}
    clock = iter([0, 0, 1, 3])
    monkeypatch.setattr(jobs.time, "monotonic", lambda: next(clock))
    monkeypatch.setattr(jobs.time, "sleep", lambda _: None)
    with pytest.raises(TimeoutError, match="resume or cancel"):
        jobs.monitor_job(settings, "ftjob-example", client=client, timeout=2, poll_interval=1)
    client.fine_tuning.jobs.cancel.assert_not_called()


def test_events_checkpoints_and_results(settings, client, tmp_path):
    client.fine_tuning.jobs.list_events.return_value = [{"id": "evt-one", "message": "running"}]
    client.fine_tuning.jobs.checkpoints.list.return_value = [{"id": "checkpoint-one"}]
    client.fine_tuning.jobs.retrieve.return_value = {"id": "ftjob-example", "result_files": ["file-results"]}
    client.files.content.return_value = b"step,train_loss\n1,0.5\n"
    assert jobs.list_events(settings, "ftjob-example", client=client)[0]["id"] == "evt-one"
    assert jobs.list_checkpoints(settings, "ftjob-example", client=client)[0]["id"] == "checkpoint-one"
    assert jobs.download_results(settings, "ftjob-example", tmp_path, client=client)[0].read_bytes().startswith(b"step")
    client.fine_tuning.jobs.retrieve.return_value = {"result_files": ["../escape"]}
    with pytest.raises(ValueError, match="Unsafe"):
        jobs.download_results(settings, "ftjob-example", tmp_path, client=client)
