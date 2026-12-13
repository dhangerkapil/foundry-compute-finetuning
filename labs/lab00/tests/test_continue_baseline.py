"""Offline recovery checks. No Azure token, SDK client or network is allowed."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import shutil
import socket
import subprocess
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.lab00 import continue_baseline as flow
from labs.lab00 import managed_base


NOW = datetime(2026, 12, 11, 0, 0, tzinfo=UTC)
REPO = Path(__file__).resolve().parents[3]


@pytest.fixture(autouse=True)
def forbid_network(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Recovery tests must not access the network")
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)


@pytest.fixture
def project(tmp_path):
    cfg = SimpleNamespace(account_resource_id="/subscriptions/test-sub/resourceGroups/test-rg/providers/Microsoft.CognitiveServices/accounts/test-account",
                          openai_endpoint="https://example.services.ai.azure.com", tenant_id="test-tenant",
                          subscription_id="test-sub", resource_group="test-rg", account_name="test-account",
                          project_name="test-project", project_endpoint="https://example.services.ai.azure.com/api/projects/test-project")
    data = tmp_path / "data/lab00"
    data.mkdir(parents=True)
    for name in (*flow.FROZEN_FILES, "manifest.json"):
        shutil.copyfile(REPO / "data/lab00" / name, data / name)
    local = tmp_path / "outputs/lab00"
    local.mkdir(parents=True)
    lifecycle = local / "managed-base.json"
    receipt = managed_base.prepare_receipt(lifecycle, cfg, now=NOW - timedelta(minutes=10))
    deployment = managed_base.deployment_body()
    deployment["name"] = managed_base.NAME
    deployment["properties"].update(provisioningState="Succeeded", acceleratorsPerInstance=1, totalAccelerators=1)
    receipt.update(status="ready", create_requested_at=(NOW - timedelta(minutes=9)).isoformat(),
                   accepted_at=(NOW - timedelta(minutes=8)).isoformat(), updated_at=NOW.isoformat(),
                   deployment=deployment, accelerators_per_instance=1)
    write(lifecycle, receipt)
    return SimpleNamespace(root=tmp_path, cfg=cfg, receipt=receipt, lifecycle=lifecycle)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def baseline(project):
    manifest, rows, prompt, labels = flow.frozen_inputs(project.root)
    value = {"schema_version": 1, "deployment": managed_base.NAME, "model_id": "gpt-oss-20b", "model_version": "10",
             "base_model_id": "gpt-oss-20b", "base_model_version": "10", "kind": "classification",
             "dataset_type": "benchmark", "test_set_sha256": canonical_hash(rows), "prompt_sha256": canonical_hash(prompt),
             "prompt": prompt, "labels": labels, "inference_options": flow.OPTIONS,
             "rows": [{**row, "prediction": row["gold"], "raw_output": row["gold"]} for row in rows],
             "frozen_file_sha256": {name: manifest["artifacts"][name]["sha256"] for name in
                                    ("test.jsonl", "prompt.txt", "labels.json")},
             "serving": {"type": "GlobalManagedCompute", "model_asset_uri": managed_base.MODEL, "model_asset_version": "10",
                         "deployment_incarnation": {key: project.receipt[key] for key in
                             ("name", "account_sha256", "created_at", "create_requested_at", "accepted_at", "request")}}}
    write(project.root / "evidence/lab00/base.json", value)
    return value


class Runner:
    def __init__(self, project, *, submit_code=0, full_code=0, delete_code=0, confirm_delete=True):
        self.project, self.calls = project, []
        self.submit_code, self.full_code = submit_code, full_code
        self.delete_code, self.confirm_delete = delete_code, confirm_delete

    def __call__(self, argv, *, cwd, check, timeout):
        assert cwd == self.project.root and check is False and timeout > 0
        operation = [Path(argv[1]).name, *argv[2:]]
        self.calls.append(operation)
        code = 0
        if operation == ["evaluate_managed.py", "--limit", "2"]:
            pass
        elif operation == ["evaluate_managed.py"]:
            baseline(self.project)
            code = self.full_code
        elif operation == ["run_cloud.py", "submit", "--model", "gpt-oss-20b", "--key", "sft"]:
            code = self.submit_code
            if not code:
                response = {"id": "ftjob-offline-fixture", "status": "queued"}
                write(self.project.root / "outputs/lab00/submissions/sft-default/job.json",
                      {"status": "recorded", "contract": {}, "response": response})
                write(self.project.root / "evidence/lab00/sft-submit.json", {"response": response})
        elif operation == ["managed_base.py", "delete"]:
            code = self.delete_code
            if not code and self.confirm_delete:
                saved = flow.read(self.project.lifecycle)
                saved.update(status="deleted")
                write(self.project.lifecycle, saved)
        else:
            pytest.fail(f"Unexpected child operation: {operation}")
        return subprocess.CompletedProcess(argv, code)


def run(project, runner, **kwargs):
    return flow.orchestrate(project.cfg, root=project.root, gate=lambda: None, runner=runner,
                            clock=lambda: NOW, **kwargs)


@pytest.mark.parametrize("state", ["deleted", "already_absent", "cleanup_unconfirmed"])
def test_saved_baseline_skips_gpu_readiness_even_after_expiry(project, state):
    baseline(project)
    receipt = deepcopy(project.receipt)
    receipt.update(status=state, delete_by=(NOW - timedelta(seconds=1)).isoformat(),
                   updated_at=(NOW - timedelta(hours=1)).isoformat())
    write(project.lifecycle, receipt)
    runner = Runner(project)
    result = run(project, runner)
    assert result["status"] == "complete"
    assert [call[0] for call in runner.calls] == ["run_cloud.py", "managed_base.py"]
    assert "wait_existing_gpu" not in [phase["name"] for phase in result["phases"]]


def test_submission_failure_always_attempts_cleanup(project):
    baseline(project)
    runner = Runner(project, submit_code=9)
    result = run(project, runner)
    assert result["status"] == "incomplete"
    assert result["submission"] == "failed" and result["cleanup"] == "confirmed"
    assert runner.calls[-1] == ["managed_base.py", "delete"]
    assert next(p for p in result["phases"] if p["name"] == "submit_sft")["returncode"] == 9


@pytest.mark.parametrize("journal_state", ["pending", "unknown", "locked"])
def test_uncertain_post_is_never_repeated_but_gpu_is_deleted(project, journal_state):
    baseline(project)
    path = project.root / "outputs/lab00/submissions/sft-default/job.json"
    write(path, {"status": journal_state})
    if journal_state == "locked":
        path.with_suffix(".json.lock").touch()
    before = path.read_bytes()
    runner = Runner(project)
    result = run(project, runner)
    assert result["submission"] == "uncertain" and result["cleanup"] == "confirmed"
    assert runner.calls == [["managed_base.py", "delete"]]
    assert path.read_bytes() == before


@pytest.mark.parametrize("field,value", [("model_version", "11"), ("inference_options", {"max_completion_tokens": 1}),
                                         ("prompt", "modified"), ("labels", ["modified"])])
def test_invalid_saved_baseline_blocks_paid_operations(project, field, value):
    saved = baseline(project)
    saved[field] = value
    write(project.root / "evidence/lab00/base.json", saved)
    runner = Runner(project)
    result = run(project, runner)
    assert result["baseline"] == "unverified" and result["submission"] == "not_started"
    assert not runner.calls


def test_partial_or_tampered_rows_fail_validation(project):
    saved = baseline(project)
    saved["rows"] = saved["rows"][:2]
    write(project.root / "evidence/lab00/base.json", saved)
    with pytest.raises(ValueError):
        flow.verify_baseline(project.root, project.cfg)
    saved = baseline(project)
    saved["rows"][0]["gold"] = "tampered"
    write(project.root / "evidence/lab00/base.json", saved)
    with pytest.raises(ValueError):
        flow.verify_baseline(project.root, project.cfg)


def test_changed_frozen_training_data_blocks_submission(project):
    baseline(project)
    with (project.root / "data/lab00/train.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("\n")
    runner = Runner(project)
    result = run(project, runner)
    assert result["status"] == "incomplete" and not runner.calls


def test_provisioning_to_ready_runs_smoke_full_submit_delete(project):
    receipt = deepcopy(project.receipt)
    receipt["status"] = "provisioning"
    receipt["deployment"]["properties"]["provisioningState"] = "Creating"
    write(project.lifecycle, receipt)
    waits = []

    def advance(seconds):
        waits.append(seconds)
        write(project.lifecycle, project.receipt)

    runner = Runner(project)
    result = run(project, runner, sleep=advance)
    assert waits == [15] and result["status"] == "complete"
    assert runner.calls == [["evaluate_managed.py", "--limit", "2"], ["evaluate_managed.py"],
                            ["run_cloud.py", "submit", "--model", "gpt-oss-20b", "--key", "sft"],
                            ["managed_base.py", "delete"]]


@pytest.mark.parametrize("change", ["stale", "expired", "terminal", "foreign"])
def test_invalid_lifecycle_stops_before_inference(project, change):
    receipt = deepcopy(project.receipt)
    if change == "stale":
        receipt["updated_at"] = (NOW - timedelta(minutes=4)).isoformat()
    elif change == "expired":
        receipt["delete_by"] = NOW.isoformat()
    elif change == "terminal":
        receipt["deployment"]["properties"]["provisioningState"] = "Failed"
    else:
        receipt["account_sha256"] = "other-environment"
    write(project.lifecycle, receipt)
    runner = Runner(project)
    result = run(project, runner)
    assert result["status"] == "incomplete" and not runner.calls


def test_original_deadline_cannot_change_while_waiting(project):
    receipt = deepcopy(project.receipt)
    receipt["status"] = "provisioning"
    write(project.lifecycle, receipt)

    def extend(_):
        receipt["delete_by"] = (NOW + timedelta(minutes=30)).isoformat()
        write(project.lifecycle, receipt)

    with pytest.raises(ValueError, match="deadline changed"):
        flow.wait_ready(project.lifecycle, project.cfg, gate=lambda: None, clock=lambda: NOW, sleep=extend)


def test_baseline_saved_before_child_failure_is_recovered_for_cleanup(project):
    runner = Runner(project, full_code=7)
    result = run(project, runner)
    assert result["baseline"] == "validated" and result["cleanup"] == "confirmed"
    assert result["submission"] == "not_started" and result["status"] == "incomplete"
    assert [call[0] for call in runner.calls] == ["evaluate_managed.py", "evaluate_managed.py", "managed_base.py"]


@pytest.mark.parametrize("delete_code,confirmed", [(1, True), (0, False)])
def test_cleanup_failure_remains_unconfirmed_and_resumable(project, delete_code, confirmed):
    baseline(project)
    first = run(project, Runner(project, delete_code=delete_code, confirm_delete=confirmed))
    assert first["cleanup"] == "unconfirmed" and first["status"] == "incomplete"
    second_runner = Runner(project)
    second = run(project, second_runner)
    assert second["cleanup"] == "confirmed" and second["status"] == "complete"
    assert all(call[0] != "evaluate_managed.py" for call in second_runner.calls)
    assert len(flow.read(project.root / "evidence/lab00/baseline-continuation.json")["attempts"]) == 2


def test_enablement_gate_prevents_every_operation(project):
    baseline(project)
    runner = Runner(project)

    def disabled():
        raise SystemExit("disabled")

    with pytest.raises(SystemExit):
        flow.orchestrate(project.cfg, root=project.root, gate=disabled, runner=runner)
    assert not runner.calls
    assert not (project.root / "evidence/lab00/baseline-continuation.json").exists()


def test_partial_journal_is_uncertain_and_left_intact(project):
    baseline(project)
    path = project.root / "outputs/lab00/submissions/sft-default/job.json"
    path.parent.mkdir(parents=True)
    path.write_text('{"status": "pending",')
    runner = Runner(project)
    result = run(project, runner)
    assert result["submission"] == "uncertain" and result["cleanup"] == "confirmed"
    assert runner.calls == [["managed_base.py", "delete"]]
    assert path.read_text() == '{"status": "pending",'


def test_unknown_post_after_child_failure_never_retries(project):
    baseline(project)
    ordinary = Runner(project)

    def runner(argv, **kwargs):
        if Path(argv[1]).name == "run_cloud.py":
            write(project.root / "outputs/lab00/submissions/sft-default/job.json", {"status": "pending"})
            return subprocess.CompletedProcess(argv, 1)
        return ordinary(argv, **kwargs)

    first = run(project, runner)
    assert first["submission"] == "uncertain" and first["cleanup"] == "confirmed"
    retry = Runner(project)
    second = run(project, retry)
    assert second["submission"] == "uncertain" and retry.calls == [["managed_base.py", "delete"]]


def test_workflow_lock_excludes_second_runner_and_releases_normally(project):
    path = project.root / "outputs/lab00/continuation-test.lock"
    with flow.workflow_lock(path):
        with pytest.raises(OSError):
            with flow.workflow_lock(path):
                pytest.fail("Concurrent workflow entered the same lock")
    with flow.workflow_lock(path):
        pass


def test_receipt_does_not_copy_exception_details(project):
    baseline(project)

    def fail(argv, **kwargs):
        raise RuntimeError("private account test-account and person@example.com raw response")

    result = run(project, fail)
    assert result["status"] == "incomplete"
    text = (project.root / "evidence/lab00/baseline-continuation.json").read_text()
    assert "person@example.com" not in text and "raw response" not in text and "test-account" not in text
