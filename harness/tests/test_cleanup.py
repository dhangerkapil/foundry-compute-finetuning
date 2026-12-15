from types import SimpleNamespace
from unittest.mock import Mock

import httpx
from openai import NotFoundError, PermissionDeniedError
import pytest

from fsi_ft import cleanup


def make_registry(tmp_path, name="fsi-lab0-base-test", kind="deployment"):
    path = tmp_path / "RESOURCES.md"
    cleanup.record_resource(name, kind, owner_task="T1", registry=path)
    return path


def test_default_cleanup_never_contacts_cloud(tmp_path):
    path = make_registry(tmp_path)
    runner = Mock(side_effect=AssertionError("network not allowed"))
    result = cleanup.cleanup(None, path, runner=runner)
    assert result[0]["dry_run"] is True
    assert result[0]["action"] == "delete"
    runner.assert_not_called()
    assert cleanup.read_registry(path)[0].status == "active"


def test_unrecorded_names_cannot_be_deleted(tmp_path):
    path = make_registry(tmp_path)
    with pytest.raises(ValueError, match="not recorded"):
        cleanup.cleanup(None, path, execute=True, names=["fsi-other-base-test"])


def test_unsafe_or_incomplete_resources_are_manual(tmp_path):
    path = make_registry(tmp_path, name="frontier-deployment")
    result = cleanup.cleanup(None, path, execute=True)
    assert result[0]["action"] == "manual_cleanup"


def test_confirmed_file_deletion_updates_registry(tmp_path):
    path = make_registry(tmp_path, name="file-example", kind="file")
    client = Mock()
    client.with_options.return_value = client
    client.files.delete.return_value = {"id": "file-example", "deleted": True}
    result = cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert result[0]["status"] == "deleted"
    assert cleanup.read_registry(path)[0].status == "deleted"
    assert cleanup.cleanup(None, path) == []


def test_cancel_request_is_not_reported_as_cancelled(tmp_path):
    path = make_registry(tmp_path, name="ftjob-example", kind="job")
    client = Mock()
    client.with_options.return_value = client
    client.fine_tuning.jobs.retrieve.return_value = {"status": "running"}
    client.fine_tuning.jobs.cancel.return_value = {"status": "cancelling"}
    result = cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert result[0]["status"] == "cancellation_requested"
    assert cleanup.read_registry(path)[0].status == "cancellation_requested"


def test_completed_job_is_terminal_not_deleted(tmp_path):
    path = make_registry(tmp_path, name="ftjob-example", kind="job")
    client = Mock()
    client.fine_tuning.jobs.retrieve.return_value = {"status": "succeeded"}
    result = cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert result[0]["status"] == "terminal"
    client.fine_tuning.jobs.cancel.assert_not_called()


def test_duplicate_receipt_is_not_appended(tmp_path):
    path = make_registry(tmp_path)
    cleanup.record_resource("fsi-lab0-base-test", "deployment", owner_task="T1", registry=path)
    assert len(cleanup.read_registry(path)) == 1


def test_malformed_table_fails_before_any_action(tmp_path):
    path = make_registry(tmp_path)
    path.write_text(path.read_text() + "| broken | row |\n")
    with pytest.raises(ValueError, match="Malformed"):
        cleanup.cleanup(None, path, execute=True)


def test_cleanup_processes_jobs_then_deployments_then_files(tmp_path, monkeypatch):
    path = make_registry(tmp_path, name="file-example", kind="file")
    cleanup.record_resource("fsi-lab0-base-test", "deployment", owner_task="T1", registry=path)
    cleanup.record_resource("ftjob-example", "job", owner_task="T1", registry=path)
    calls = []
    client = Mock()
    client.with_options.return_value = client
    client.fine_tuning.jobs.retrieve.return_value = {"status": "running"}
    def cancel(_name):
        calls.append("job")
        return {"status": "cancelled"}
    def delete_deployment(*_args, **_kwargs):
        calls.append("deployment")
        return {"status": "deleted"}
    def delete_file(_name):
        calls.append("file")
        return {"deleted": True}
    client.fine_tuning.jobs.cancel.side_effect = cancel
    client.files.delete.side_effect = delete_file
    monkeypatch.setattr("fsi_ft.deploy.delete_deployment", delete_deployment)
    result = cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert calls == ["job", "deployment", "file"]
    assert [row["type"] for row in result] == calls
    assert [row.status for row in cleanup.read_registry(path)] == ["deleted", "deleted", "cancelled"]


def test_files_wait_for_pending_cancellation_and_delete_on_later_run(tmp_path):
    path = make_registry(tmp_path, name="file-example", kind="file")
    cleanup.record_resource("ftjob-example", "job", owner_task="T1", registry=path)
    client = Mock()
    client.with_options.return_value = client
    client.fine_tuning.jobs.retrieve.return_value = {"status": "running"}
    client.fine_tuning.jobs.cancel.return_value = {"status": "cancelling"}
    first = cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert first[0]["status"] == "cancellation_requested"
    assert first[1]["action"] == "defer"
    assert first[1]["waiting_for_jobs"] == ["ftjob-example"]
    assert cleanup.read_registry(path)[0].status == "active"
    client.files.delete.assert_not_called()
    client.fine_tuning.jobs.retrieve.return_value = {"status": "cancelled"}
    client.files.delete.return_value = {"deleted": True}
    second = cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert [row["status"] for row in second] == ["cancelled", "deleted"]
    client.files.delete.assert_called_once_with("file-example")


def test_selecting_only_a_file_does_not_bypass_running_job_protection(tmp_path):
    path = make_registry(tmp_path, name="file-example", kind="file")
    cleanup.record_resource("ftjob-example", "job", owner_task="T1", registry=path)
    client = Mock()
    result = cleanup.cleanup(SimpleNamespace(), path, execute=True, names=["file-example"], client=client)
    assert result[0]["action"] == "defer"
    assert result[0]["waiting_for_jobs"] == ["ftjob-example"]
    assert all(row.status == "active" for row in cleanup.read_registry(path))
    assert not client.mock_calls


def _not_found():
    return NotFoundError("Missing resource", response=httpx.Response(404,
                        request=httpx.Request("GET", "https://example.test/resource")), body={"code": "NotFound"})


@pytest.mark.parametrize("operation", ["retrieve", "cancel"])
def test_missing_job_is_idempotent_and_allows_file_cleanup(tmp_path, operation):
    path = make_registry(tmp_path, name="file-example", kind="file")
    cleanup.record_resource("ftjob-example", "job", owner_task="T1", registry=path)
    client = Mock()
    client.with_options.return_value = client
    client.fine_tuning.jobs.retrieve.return_value = {"status": "running"}
    getattr(client.fine_tuning.jobs, operation).side_effect = _not_found()
    client.files.delete.return_value = {"deleted": True}
    result = cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert [row["status"] for row in result] == ["already_absent", "deleted"]
    assert cleanup.cleanup(None, path) == []


def test_missing_file_is_idempotent(tmp_path):
    path = make_registry(tmp_path, name="file-example", kind="file")
    client = Mock()
    client.with_options.return_value = client
    client.files.delete.side_effect = _not_found()
    result = cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert result[0]["status"] == "already_absent"
    assert cleanup.read_registry(path)[0].status == "already_absent"
    assert cleanup.cleanup(None, path) == []


@pytest.mark.parametrize("kind,name,operation", [
    ("job", "ftjob-example", "retrieve"), ("file", "file-example", "delete")])
def test_permission_failure_never_marks_resource_absent(tmp_path, kind, name, operation):
    path = make_registry(tmp_path, name=name, kind=kind)
    client = Mock()
    client.with_options.return_value = client
    endpoint = client.fine_tuning.jobs if kind == "job" else client.files
    getattr(endpoint, operation).side_effect = PermissionDeniedError("Denied", response=httpx.Response(403,
        request=httpx.Request("GET", "https://example.test/resource")), body={"code": "Forbidden"})
    with pytest.raises(PermissionDeniedError):
        cleanup.cleanup(SimpleNamespace(), path, execute=True, client=client)
    assert cleanup.read_registry(path)[0].status == "active"


def test_parent_not_found_does_not_remove_deployment_from_registry(tmp_path):
    from fsi_ft.deploy import ArmError
    path = make_registry(tmp_path)
    settings = SimpleNamespace(subscription_id="subscription", resource_group="group", account_name="account",
                               azure_config_dir="test-profile", arm_api_version="2025-06-01")
    runner = Mock(return_value=SimpleNamespace(returncode=1, stdout="",
        stderr='ERROR: Not Found({"error":{"code":"ParentResourceNotFound","message":"Account missing"}})'))
    with pytest.raises(ArmError):
        cleanup.cleanup(settings, path, execute=True, runner=runner)
    assert cleanup.read_registry(path)[0].status == "active"


@pytest.mark.parametrize("inventory", ['{}', '{"value": [{"name": "FSI-LAB0-BASE-TEST"}]}'])
def test_generic_child_error_leaves_registry_active_without_complete_absence_proof(tmp_path, inventory):
    from fsi_ft.deploy import ArmError
    path = make_registry(tmp_path)
    settings = SimpleNamespace(subscription_id="subscription", resource_group="group", account_name="account",
                               azure_config_dir="test-profile", arm_api_version="2025-06-01")
    runner = Mock(side_effect=[
        SimpleNamespace(returncode=1, stdout="", stderr='ERROR: Not Found({"error":{"code":"NotFound"}})'),
        SimpleNamespace(returncode=0, stdout=inventory, stderr="")])
    with pytest.raises(ArmError) as caught:
        cleanup.cleanup(settings, path, execute=True, runner=runner)
    assert not caught.value.not_found
    assert cleanup.read_registry(path)[0].status == "active"


def test_confirmed_generic_absence_updates_registry(tmp_path):
    path = make_registry(tmp_path)
    settings = SimpleNamespace(subscription_id="subscription", resource_group="group", account_name="account",
                               azure_config_dir="test-profile", arm_api_version="2025-06-01")
    runner = Mock(side_effect=[
        SimpleNamespace(returncode=1, stdout="", stderr='ERROR: Not Found({"error":{"code":"NotFound"}})'),
        SimpleNamespace(returncode=0, stdout='{"value": []}', stderr="")])
    result = cleanup.cleanup(settings, path, execute=True, runner=runner)
    assert result[0]["status"] == "already_absent"
    assert cleanup.read_registry(path)[0].status == "already_absent"


@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_registration_after_foreign_table_starts_a_canonical_table(tmp_path, newline):
    path = make_registry(tmp_path)
    original = path.read_text().replace("\n", newline)
    foreign = (newline + "## Other records" + newline + newline
               + "| Operation | Result |" + newline + "|---|---|" + newline
               + "| Historical check | Complete |" + newline)
    path.write_bytes((original + foreign).encode())
    cleanup.record_resource("fsi-lab0-next-test", "deployment", owner_task="T93", registry=path)
    text = path.read_bytes().decode()
    assert text.startswith(original + foreign)
    assert text.count(cleanup.HEADER) == 2
    rows = cleanup.read_registry(path)
    assert [row.name for row in rows] == ["fsi-lab0-base-test", "fsi-lab0-next-test"]
    assert rows[-1].owner_task == "T93"
    assert rows[-1].status == "active"


def test_duplicate_registration_after_foreign_table_does_not_append(tmp_path):
    path = make_registry(tmp_path)
    path.write_text(path.read_text() + "\n| Check | Outcome |\n|---|---|\n| A | Done |\n")
    cleanup.record_resource("fsi-lab0-next-test", "deployment", owner_task="T93", registry=path)
    before = path.read_bytes()
    cleanup.record_resource("fsi-lab0-next-test", "deployment", owner_task="T93", registry=path)
    assert path.read_bytes() == before
    assert len(cleanup.read_registry(path)) == 2


def test_status_update_after_foreign_table_marks_the_new_canonical_row(tmp_path):
    path = make_registry(tmp_path)
    foreign = "\n| Check | Outcome |\n|---|---|\n| A | Done |\n"
    path.write_text(path.read_text() + foreign)
    cleanup.record_resource("fsi-lab0-next-test", "deployment", owner_task="T93", registry=path)
    item = next(row for row in cleanup.read_registry(path) if row.name == "fsi-lab0-next-test")
    cleanup._mark(path, item, "deleted")
    rows = cleanup.read_registry(path)
    assert [(row.name, row.status) for row in rows] == [
        ("fsi-lab0-base-test", "active"), ("fsi-lab0-next-test", "deleted")]
    assert foreign in path.read_text()
