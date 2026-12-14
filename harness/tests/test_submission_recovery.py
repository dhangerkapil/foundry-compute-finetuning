"""Recovery regressions: only known rejections may repeat a mutation."""

import base64
import json
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest
from openai import APIConnectionError, APIStatusError, APITimeoutError

from fsi_ft import clients, jobs
from fsi_ft.__main__ import main
from fsi_ft.config import Settings
from fsi_ft.data import rft_record, sft_record, write_jsonl


@pytest.fixture
def settings():
    return SimpleNamespace(openai_endpoint="https://example.openai.azure.com", tenant_id="test-tenant")


@pytest.fixture
def sdk():
    result = Mock()
    result.with_options.return_value = result
    result.files.create.return_value = {"id": "file-example", "status": "pending"}
    result.files.retrieve.side_effect = lambda file_id: {"id": file_id, "status": "processed"}
    result.fine_tuning.jobs.create.return_value = {"id": "ftjob-example", "status": "queued"}
    return result


def _status_error(status):
    response = httpx.Response(status, request=httpx.Request("POST", "https://example.test/jobs"))
    return APIStatusError("fixture rejection", response=response,
                          body={"code": "fixture_rejection", "message": "must not persist this body"})


def _operation(kind, settings, sdk, tmp_path):
    journal = tmp_path / "receipt.json"
    if kind == "upload":
        data = tmp_path / "train.jsonl"
        data.write_text('{"messages": []}\n', encoding="utf-8")
        return (lambda: jobs.upload_file(settings, data, client=sdk, journal_path=journal, wait=False),
                sdk.files.create, journal)
    return (lambda: jobs.submit_sft(settings, "file-train", client=sdk, journal_path=journal),
            sdk.fine_tuning.jobs.create, journal)


@pytest.mark.parametrize("kind", ["upload", "job"])
@pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 422, 429])
def test_service_rejection_allows_explicit_retry_and_preserves_audit(kind, status, settings, sdk, tmp_path):
    operation, create, journal = _operation(kind, settings, sdk, tmp_path)
    create.side_effect = _status_error(status)
    with pytest.raises(APIStatusError):
        operation()
    rejected = json.loads(journal.read_text())
    assert rejected["status"] == "rejected"
    assert rejected["rejections"][0]["status_code"] == status
    assert rejected["rejections"][0]["code"] == "fixture_rejection"
    assert "must not persist" not in journal.read_text()
    create.side_effect = None
    receipt = operation()
    assert operation() == receipt
    assert create.call_count == 2
    recorded = json.loads(journal.read_text())
    assert recorded["attempt"] == 2
    assert recorded["rejections"] == rejected["rejections"]
    assert recorded["status"] == "recorded"


@pytest.mark.parametrize("kind", ["upload", "job"])
@pytest.mark.parametrize("failure", ["408", "500", "503", "timeout", "connection", "local-timeout"])
def test_uncertain_outcome_stays_pending_and_never_repeats(kind, failure, settings, sdk, tmp_path):
    operation, create, journal = _operation(kind, settings, sdk, tmp_path)
    request = httpx.Request("POST", "https://example.test/jobs")
    error = (_status_error(int(failure)) if failure.isdigit() else
             APITimeoutError(request=request) if failure == "timeout" else
             APIConnectionError(request=request) if failure == "connection" else TimeoutError("lost response"))
    create.side_effect = error
    with pytest.raises(type(error)):
        operation()
    assert json.loads(journal.read_text())["status"] == "pending"
    with pytest.raises(RuntimeError, match="unknown outcome"):
        operation()
    assert create.call_count == 1


@pytest.mark.parametrize("failure", ["tenant", "credential"])
def test_real_sdk_auth_failure_is_retriable_without_sending(settings, monkeypatch, tmp_path, failure):
    tenant = {"value": "different-tenant" if failure == "tenant" else "test-tenant"}
    auth_failed = {"value": failure == "credential"}

    def token():
        if auth_failed["value"]:
            raise RuntimeError("credential fixture failed")
        claims = base64.urlsafe_b64encode(json.dumps({"tid": tenant["value"]}).encode()).decode().rstrip("=")
        return f"header.{claims}.signature"

    monkeypatch.setattr(clients, "get_bearer_token_provider", lambda *_args: token)
    sent = []

    def transport(request):
        sent.append(request)
        return httpx.Response(200, json={"id": "ftjob-example", "status": "queued"})

    with httpx.Client(transport=httpx.MockTransport(transport)) as http_client:
        original = clients.make_client(settings, credential=object())
        client = original.with_options(http_client=http_client)
        journal = tmp_path / "auth.json"
        try:
            with pytest.raises(clients.RequestNotSentError):
                jobs.submit_sft(settings, "file-train", client=client, journal_path=journal)
            assert sent == []
            assert json.loads(journal.read_text())["status"] == "rejected"
            tenant["value"] = settings.tenant_id
            auth_failed["value"] = False
            assert jobs.submit_sft(settings, "file-train", client=client, journal_path=journal)["id"] == "ftjob-example"
            assert len(sent) == 1
        finally:
            original.close()


def test_local_response_validation_error_is_not_proof_of_rejection(settings, sdk, tmp_path):
    sdk.fine_tuning.jobs.create.return_value = {"status": "queued"}
    journal = tmp_path / "malformed.json"
    with pytest.raises(ValueError, match="response id"):
        jobs.submit_sft(settings, "file-train", client=sdk, journal_path=journal)
    assert json.loads(journal.read_text())["status"] == "pending"
    with pytest.raises(RuntimeError, match="unknown outcome"):
        jobs.submit_sft(settings, "file-train", client=sdk, journal_path=journal)
    assert sdk.fine_tuning.jobs.create.call_count == 1


def test_client_construction_failure_leaves_no_pending_journal(settings, monkeypatch, tmp_path):
    monkeypatch.setattr(jobs, "_client", Mock(side_effect=ValueError("invalid local config")))
    journal = tmp_path / "not-sent.json"
    with pytest.raises(ValueError, match="local config"):
        jobs.submit_sft(settings, "file-train", journal_path=journal)
    assert not journal.exists()


def test_nonfinite_grader_fails_locally_without_a_pending_journal(settings, sdk, tmp_path):
    journal = tmp_path / "invalid-grader.json"
    with pytest.raises(ValueError):
        jobs.submit_rft(settings, "file-train", model="fixture-rft-model",
                        grader={"type": "score_model", "range": [0, float("nan")]},
                        client=sdk, journal_path=journal)
    sdk.fine_tuning.jobs.create.assert_not_called()
    assert not journal.exists()


@pytest.mark.parametrize("claims", [[], ["not-an-object"], {"tid": []}, {"tid": 123}, {"tid": ""}])
def test_malformed_token_claims_are_rejected_before_sending(settings, monkeypatch, tmp_path, claims):
    payload = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
    monkeypatch.setattr(clients, "get_bearer_token_provider", lambda *_args: lambda: f"header.{payload}.signature")
    sent = Mock()
    with httpx.Client(transport=httpx.MockTransport(sent)) as http_client:
        original = clients.make_client(settings, credential=object())
        client = original.with_options(http_client=http_client)
        journal = tmp_path / "malformed-token.json"
        try:
            with pytest.raises(clients.RequestNotSentError):
                jobs.submit_sft(settings, "file-train", client=client, journal_path=journal)
            assert json.loads(journal.read_text())["status"] == "rejected"
            sent.assert_not_called()
        finally:
            original.close()


def _cli_args(tmp_path, technique="sft", *, validation=False):
    train = tmp_path / "train.jsonl"
    write_jsonl(train, [sft_record("Training input", "A")] if technique == "sft" else
                [rft_record("Training input", {"reference_answer": "A"})])
    args = [technique, "submit", "--training-file", str(train), "--execute", "--approve-billable"]
    if validation:
        val = tmp_path / "validation.jsonl"
        write_jsonl(val, [sft_record("Held-out input", "B")])
        args += ["--validation-file", str(val)]
    if technique == "rft":
        grader = tmp_path / "grader.json"
        grader.write_text('{"type": "string_check"}', encoding="utf-8")
        args += ["--model", "fixture-rft-model", "--grader", str(grader)]
    return args


@pytest.mark.parametrize("technique,explicit,expected", [
    ("sft", None, "GlobalStandard"), ("rft", None, "developerTier"),
    ("sft", "datazone", "DataZoneStandard"), ("rft", "global", "GlobalStandard"),
])
def test_cli_preserves_technique_defaults_and_explicit_overrides(
        technique, explicit, expected, settings, sdk, monkeypatch, tmp_path):
    from fsi_ft import cleanup
    monkeypatch.setattr(Settings, "load", lambda _path: settings)
    monkeypatch.setattr(jobs, "_client", lambda *_args: sdk)
    monkeypatch.setattr(cleanup, "record_resource", Mock())
    args = _cli_args(tmp_path, technique) + ["--journal-dir", str(tmp_path / "experiment")]
    if explicit:
        args += ["--training-type", explicit]
    assert main(args) == 0
    assert sdk.fine_tuning.jobs.create.call_args.kwargs["extra_body"] == {"trainingType": expected}


def test_cli_can_resume_or_intentionally_start_new_experiment(settings, sdk, monkeypatch, tmp_path):
    from fsi_ft import cleanup
    monkeypatch.setattr(Settings, "load", lambda _path: settings)
    monkeypatch.setattr(jobs, "_client", lambda *_args: sdk)
    monkeypatch.setattr(cleanup, "record_resource", Mock())
    sdk.files.create.side_effect = [{"id": f"file-{i}", "status": "pending"} for i in range(4)]
    sdk.fine_tuning.jobs.create.side_effect = [{"id": "ftjob-first", "status": "queued"},
                                             {"id": "ftjob-second", "status": "queued"}]
    args = _cli_args(tmp_path, validation=True)
    first = tmp_path / "experiment-1"
    assert main(args + ["--journal-dir", str(first)]) == 0
    assert main(args + ["--journal-dir", str(first)]) == 0
    assert sdk.files.create.call_count == 2
    assert sdk.fine_tuning.jobs.create.call_count == 1
    assert {path.name for path in first.iterdir()} == {"training-upload.json", "validation-upload.json", "job.json"}
    assert main(args + ["--journal-dir", str(tmp_path / "experiment-2")]) == 0
    assert sdk.files.create.call_count == 4
    assert sdk.fine_tuning.jobs.create.call_count == 2


@pytest.mark.parametrize("error", [RuntimeError("reconcile the pending journal"), _status_error(429)])
def test_cli_reports_recovery_errors_without_traceback(error, settings, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(Settings, "load", lambda _path: settings)
    monkeypatch.setattr(jobs, "upload_file", Mock(side_effect=error))
    assert main(_cli_args(tmp_path)) == 2
    stderr = capsys.readouterr().err
    assert stderr.startswith("fsi_ft: ")
    assert "Traceback" not in stderr
    assert "must not persist this body" not in stderr
    if isinstance(error, APIStatusError):
        assert "HTTP 429" in stderr


def test_cli_never_prints_service_response_body(settings, monkeypatch, tmp_path, capsys):
    error = APIStatusError('Denied: tenant=private-test-tenant; account=private-test-account',
                           response=_status_error(403).response, body={"code": "Forbidden"})
    assert "private-test" in str(error)
    monkeypatch.setattr(Settings, "load", lambda _path: settings)
    monkeypatch.setattr(jobs, "upload_file", Mock(side_effect=error))
    assert main(_cli_args(tmp_path)) == 2
    stderr = capsys.readouterr().err
    assert "HTTP 403" in stderr
    assert "private-test" not in stderr
