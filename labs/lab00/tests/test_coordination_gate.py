"""Coordination belongs to a source repository, never to an installed machine tool."""
import importlib
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from labs.lab00 import run_cloud, managed_base
from labs.lab04 import run_cloud as mai, probe_access
from labs.lab02 import run_preview
from labs.lab01 import pipeline, finalize

IMPORTED_RUNNERS = [importlib.import_module(name) for name in (
    "labs.lab00.continue_baseline", "labs.lab00.evaluate_run2", "labs.lab00.render_run2",
    "labs.lab00.diagnose_outputs", "labs.lab01.batch", "labs.lab01.evaluate", "labs.lab01.finalize")]


@pytest.fixture
def repository(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    for module in (run_cloud, managed_base, mai, probe_access, pipeline, finalize):
        monkeypatch.setattr(module, "ROOT", root)
    monkeypatch.setattr(run_cloud.shutil, "which", lambda name: None)
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: pytest.fail("Unexpected external operation"))
    return root


@pytest.mark.parametrize("installed", [False, True])
def test_customer_copy_ignores_machine_agentbus_without_project_state(repository, monkeypatch, installed):
    monkeypatch.setattr(run_cloud.shutil, "which", lambda name: "coordinator" if installed else None)
    assert run_cloud.enabled() == "not_applicable"
    assert managed_base.enabled() is True
    assert mai.read_agentbus_status() == {"state": "not_applicable"}
    assert probe_access.ensure_enabled() == "not_applicable"
    assert probe_access.post_notice({}) == "not_applicable"
    run_preview.require_enabled()
    for module in IMPORTED_RUNNERS:
        assert module.enabled() == "not_applicable"


def test_coordinated_source_refuses_missing_cli(repository):
    (repository / ".agents/coord").mkdir(parents=True)
    with pytest.raises(RuntimeError, match="stop-switch check is unavailable"):
        run_cloud.enabled()
    with pytest.raises(RuntimeError, match="is required for this repository"):
        managed_base.enabled()
    with pytest.raises(RuntimeError, match="BuildCoordinator CLI is required"):
        probe_access.ensure_enabled()
    assert mai.read_agentbus_status()["state"] == "unknown"
    with pytest.raises(RuntimeError, match="disabled or unavailable"):
        run_preview.require_enabled()


@pytest.mark.parametrize("code, output, expected", [
    (0, "enabled", "enabled"), (1, "not enabled", "disabled"), (2, "error", "unknown")])
def test_coordinated_source_checks_its_own_stop_switch(repository, monkeypatch, code, output, expected):
    (repository / ".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(run_cloud.shutil, "which", lambda name: "coordinator")
    calls = []

    def run(argv, **kwargs):
        calls.append(argv)
        assert kwargs["timeout"] <= 30
        return SimpleNamespace(returncode=code, stdout=output)

    monkeypatch.setattr(subprocess, "run", run)
    if code:
        with pytest.raises(SystemExit):
            run_cloud.enabled()
        with pytest.raises((SystemExit, RuntimeError)):
            probe_access.ensure_enabled()
    else:
        assert run_cloud.enabled() == "enabled"
        probe_access.ensure_enabled()
    assert managed_base.enabled() is (code == 0)
    assert mai.read_agentbus_status()["state"] == expected
    assert calls and all(argv == ["coordinator", "is-enabled", str(repository)] for argv in calls)


@pytest.mark.parametrize("error", [OSError("missing"), subprocess.TimeoutExpired("coordinator", 30)])
def test_coordinated_source_fails_closed_when_cli_check_cannot_finish(repository, monkeypatch, error):
    (repository / ".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(run_cloud.shutil, "which", lambda name: "coordinator")

    def fail(*args, **kwargs):
        raise error

    monkeypatch.setattr(subprocess, "run", fail)
    for check in (run_cloud.enabled, managed_base.enabled, probe_access.ensure_enabled):
        with pytest.raises(type(error)):
            check()
    assert mai.read_agentbus_status() == {"state": "unknown", "error_type": type(error).__name__}


def test_customer_notices_and_lease_release_are_explicit_noops(repository, monkeypatch):
    state = {"notices": {}}
    journal = repository / "outputs/journal.json"
    assert pipeline.publish_notice(state, journal, state["notices"], "T1", "fixture") == "not_applicable"
    assert state["notices"] == {"T1": "not_applicable"}
    assert pipeline.release_compute_lease(state, journal, {"name": "fixture"}) == "not_applicable"
    assert state["lease_release"]["status"] == "not_applicable"
    evidence = repository / "evidence/lab01/trackA"
    monkeypatch.setattr(finalize, "paths", lambda pack: (repository / "data", evidence, repository / "outputs", "fixture"))
    deployment = {"name": "fixture", "deployment": {"systemData": {"createdAt": "fixture-time"}}}
    training = {"id": "job-fixture", "fine_tuned_model": "model-fixture"}
    assert finalize.publish_handoff("a-extract", deployment, training) == "not_applicable"
    assert (evidence / "workflow-handoff.json").is_file()


def test_inaccessible_coordination_state_never_bypasses_source_stop_switch(repository, monkeypatch):
    original_stat = Path.stat

    def unreadable(path, *args, **kwargs):
        if path == repository / ".agents/coord":
            raise PermissionError("Coordination state is unreadable")
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", unreadable)
    for check in (run_cloud.enabled, managed_base.enabled, probe_access.ensure_enabled,
                  mai.read_agentbus_status, run_preview.require_enabled):
        with pytest.raises(PermissionError, match="unreadable"):
            check()


def test_customer_managed_compute_body_route_needs_no_coordination_or_cloud(repository, monkeypatch, capsys):
    for name in ("NAME", "OWNER_TASK", "PUBLIC_RECEIPT", "MAX_ACCELERATORS"):
        monkeypatch.setattr(managed_base, name, getattr(managed_base, name))
    monkeypatch.setattr(managed_base.sys, "argv", ["managed_base", "body"])
    managed_base.main()
    assert '"deploymentTemplate"' in capsys.readouterr().out
