"""Focused finalizer restart tests. All deployment, model and bus calls are mocked."""
from copy import deepcopy
import json
import subprocess
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.lab01 import finalize


@pytest.fixture
def ready(tmp_path, monkeypatch):
    (tmp_path / ".agents/coord").mkdir(parents=True)
    cfg = SimpleNamespace(account_resource_id="fixture-account-resource", openai_endpoint="https://fixture.test/")
    evidence = tmp_path / "evidence/lab01/trackA"
    evidence.mkdir(parents=True)
    name = "fsi-lab01-a-extract-fixture"
    job = {"id": "ftjob-fixture", "status": "succeeded", "fine_tuned_model": "ft:gpt-oss-20b:fixture"}
    arm = {"systemData": {"createdAt": "2026-12-11T00:00:00Z"},
           "properties": {"provisioningState": "Succeeded", "model": {"name": job["fine_tuned_model"]}}}
    deployment = {"name": name, "job_id": job["id"], "account_sha256": finalize.account_hash(cfg), "deployment": arm}
    smoke = {"name": name, "job_id": job["id"], "fine_tuned_model": job["fine_tuned_model"], "smoke": {"output": "READY"}}
    (evidence / "deployment.json").write_text(json.dumps(deployment))
    (evidence / "deployment-readiness.json").write_text(json.dumps(smoke))
    monkeypatch.setattr(finalize, "ROOT", tmp_path)
    monkeypatch.setattr(finalize, "paths", lambda _: (tmp_path / "data", evidence, tmp_path / "outputs", name))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("fsi_ft.deploy.get_deployment", lambda *a, **kw: deepcopy(arm))
    monkeypatch.setattr("labs.lab01.evaluate.validate_frozen_run", lambda *a: None)
    monkeypatch.setattr(finalize, "deploy", lambda *a: pytest.fail("repeated a deployment smoke"))
    notices = []
    monkeypatch.setattr(finalize.subprocess, "run", lambda args, **kw: notices.append(args))
    return cfg, evidence, job, deployment, notices


def test_interrupted_inference_reuses_readiness_and_sent_notice(ready, monkeypatch):
    cfg, evidence, job, deployment, notices = ready
    calls = []
    def evaluate(*args):
        calls.append(args)
        if len(calls) == 1:
            raise TimeoutError("interrupted model evaluation")
    monkeypatch.setattr(finalize, "evaluate", evaluate)
    with pytest.raises(TimeoutError):
        finalize.finish_tuned_run(cfg, "a-extract", job)
    finalize.finish_tuned_run(cfg, "a-extract", job)
    assert len(calls) == 2 and len(notices) == 1
    assert notices[0][1:4] == ["tool", "post_notice", "--as"]
    marker = json.loads((evidence / "workflow-handoff-notice.json").read_text())
    assert marker["status"] == "recorded"


def test_unknown_notice_send_is_not_retried(ready, monkeypatch):
    cfg, evidence, job, deployment, notices = ready
    def unknown(args, **kwargs):
        notices.append(args)
        raise subprocess.TimeoutExpired(args, 60)
    monkeypatch.setattr(finalize.subprocess, "run", unknown)
    monkeypatch.setattr(finalize, "evaluate", lambda *a: pytest.fail("evaluated before confirmed handoff"))
    with pytest.raises(subprocess.TimeoutExpired):
        finalize.finish_tuned_run(cfg, "a-extract", job)
    with pytest.raises(RuntimeError, match="unknown send outcome"):
        finalize.finish_tuned_run(cfg, "a-extract", job)
    assert len(notices) == 1
    assert json.loads((evidence / "workflow-handoff-notice.json").read_text())["status"] == "pending"


@pytest.mark.parametrize("wrong", ["model_id", "incarnation_sha256", "endpoint_sha256", "deployment"])
def test_existing_tuned_evidence_must_match_job_and_deployment(ready, monkeypatch, wrong):
    cfg, evidence, job, deployment, notices = ready
    incarnation = deployment["account_sha256"] + ":" + deployment["deployment"]["systemData"]["createdAt"]
    contract = {"model_id": job["fine_tuned_model"], "deployment": deployment["name"],
                "incarnation_sha256": canonical_hash(incarnation), "endpoint_sha256": canonical_hash(cfg.openai_endpoint)}
    contract[wrong] = "different"
    (evidence / "runs").mkdir()
    (evidence / "runs/tuned.json").write_text(json.dumps({"contract": contract}))
    monkeypatch.setattr(finalize, "evaluate", lambda *a: pytest.fail("evaluated a mismatched existing run"))
    with pytest.raises(ValueError, match="Saved tuned evidence belongs"):
        finalize.finish_tuned_run(cfg, "a-extract", job)
    assert notices == []


def test_changed_live_creation_is_refused_before_cache_reuse(ready, monkeypatch):
    cfg, evidence, job, deployment, notices = ready
    changed = deepcopy(deployment["deployment"])
    changed["systemData"]["createdAt"] = "2026-12-12T00:00:00Z"
    monkeypatch.setattr("fsi_ft.deploy.get_deployment", lambda *a, **kw: changed)
    monkeypatch.setattr(finalize, "evaluate", lambda *a: pytest.fail("reused a replaced incarnation"))
    with pytest.raises(ValueError, match="Tuned deployment changed"):
        finalize.finish_tuned_run(cfg, "a-extract", job)
    assert notices == []
