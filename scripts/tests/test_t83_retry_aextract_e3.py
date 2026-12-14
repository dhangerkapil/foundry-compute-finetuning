"""Offline Q93 retry admission and one-attempt checks; no live SDK imports."""
from contextlib import contextmanager
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from types import ModuleType, SimpleNamespace

import pytest


PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "scripts"))
spec = importlib.util.spec_from_file_location("t83_retry_test_subject", PROJECT / "scripts/t83_retry_aextract_e3.py")
retry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(retry)


@pytest.fixture
def fake(tmp_path, monkeypatch):
    root = tmp_path / "outputs/T83/pinned-source"
    root.mkdir(parents=True)
    public = root / retry.RELATIVE / "attempts" / retry.OPERATION
    local = root / "outputs/T83" / retry.OPERATION
    hp, hl = root / "evidence/host", root / "outputs/host"
    cp, cl = root / "evidence/capture", root / "outputs/capture"
    for directory in (hp, hl, cp, cl):
        directory.mkdir(parents=True)
    stop = hl / "stop.json"
    stop.write_bytes(b'{"reason":"original-failure"}\n')
    validator_path = root / "labs/round3/validate_one.py"
    validator_path.parent.mkdir(parents=True)
    validator_path.write_bytes(b"MAX_RUNTIME = 250 * 60\n")
    for field in ("MAIN", "ROOT", "PUBLIC", "LOCAL"):
        monkeypatch.setattr(retry, field, {"MAIN": tmp_path, "ROOT": root, "PUBLIC": public, "LOCAL": local}[field])
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(retry, "gates", lambda: {"bound.py": "f" * 64})
    calls = []

    @contextmanager
    def lock(path):
        calls.append(("lock", path))
        yield

    host = SimpleNamespace(paths=lambda cid: (hl, hp), owner_alive=lambda cid: False,
                           name_for=lambda cid: "fsi-r3-a-extract-e3-bs1-83v1",
                           __file__=str(root / "labs/round3/host.py"))
    capture = SimpleNamespace(paths=lambda cid, root: (cl, cp))
    validator = SimpleNamespace(lock=lock)
    settings = object()
    config = ModuleType("fsi_ft.config")
    config.Settings = SimpleNamespace(load=lambda p: settings)
    deploy = SimpleNamespace(_arm_error_code=lambda stderr: "DeploymentNotFound")
    fsi = ModuleType("fsi_ft")
    fsi.deploy = deploy
    train = SimpleNamespace(account_hash=lambda s: "a" * 64)
    vr = SimpleNamespace()

    def checked(reference, checked_root, *, committed):
        assert committed and checked_root == root
        calls.append(("checked", reference))
        return json.loads((root / reference["path"]).read_bytes())

    def committed_dependencies(checked_root, bindings):
        assert checked_root == root
        calls.append(("committed_dependencies", bindings))

    vr.checked = checked
    vr.committed_dependencies = committed_dependencies
    round3 = ModuleType("labs.round3")
    for name, value in {"capture": capture, "host": host, "train": train,
                        "validate_one": validator, "validation_resume": vr}.items():
        setattr(round3, name, value)
    monkeypatch.setitem(sys.modules, "fsi_ft", fsi)
    monkeypatch.setitem(sys.modules, "fsi_ft.config", config)
    monkeypatch.setitem(sys.modules, "labs.round3", round3)
    monkeypatch.setattr(sys, "argv", ["retry", "run"])
    return SimpleNamespace(root=root, public=public, local=local, hp=hp, hl=hl,
                           cp=cp, cl=cl, stop=stop, host=host, capture=capture,
                           validator=validator, vr=vr, calls=calls,
                           validator_path=validator_path)


def prepared(fake):
    fake.public.mkdir(parents=True)
    archive = fake.public / "old-stop.json"
    archive.write_bytes(fake.stop.read_bytes())
    for name in (retry.FAILURE, retry.FAILURE.replace(".json", "-absence-check.json")):
        path = fake.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"{}\n")
    plan = {"task": "T83", "operation_id": retry.OPERATION, "candidate_id": retry.CID,
            "attempt": 2, "decision": "Q93", "automatic_retry": False,
            "archived_stop": retry.ref(archive),
            "original_failure": retry.ref(fake.root / retry.FAILURE),
            "original_absence": retry.ref(fake.root / retry.FAILURE.replace(".json", "-absence-check.json")),
            "source_hashes": {"bound.py": "f" * 64}, "account_sha256": "a" * 64,
            "validator_sha256": hashlib.sha256(fake.validator_path.read_bytes()).hexdigest(),
            "max_runtime_seconds": 250 * 60, "host_lifetime_seconds": 4 * 3600}
    (fake.public / "retry-plan.json").write_text(json.dumps(plan))
    return plan


@pytest.mark.parametrize("blocker", ["live_owner", "host_intent", "host_state", "local_plan",
                                    "public_plan", "sample0_intent", "sample1_answer"])
def test_no_work_refuses_any_previous_work(fake, blocker):
    if blocker == "live_owner":
        fake.host.owner_alive = lambda cid: True
    else:
        path = {"host_intent": fake.hp / "intent.json", "host_state": fake.hl / "state.json",
                "local_plan": fake.cl / "plan.json", "public_plan": fake.cp / "plan.json",
                "sample0_intent": fake.cl / "sample0/intents/one.json",
                "sample1_answer": fake.cp / "sample1/responses/one.json"}[blocker]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}")
    original = fake.stop.read_bytes()
    with pytest.raises(ValueError):
        retry.no_work(fake.host, fake.capture, fake.validator)
    assert fake.stop.read_bytes() == original


def test_no_work_requires_exclusive_lifecycle_lock(fake):
    @contextmanager
    def held(path):
        raise PermissionError("fixture lock held")
        yield

    fake.validator.lock = held
    with pytest.raises(PermissionError):
        retry.no_work(fake.host, fake.capture, fake.validator)
    assert fake.stop.exists()


@pytest.mark.parametrize("returncode", [0, 1])
def test_run_checks_committed_archive_before_one_bounded_child_and_restores_stop(fake, monkeypatch, returncode):
    plan = prepared(fake)
    archive_raw = (fake.root / plan["archived_stop"]["path"]).read_bytes()

    def child(command, **kwargs):
        stages = [row[0] for row in fake.calls]
        assert stages.index("checked") < stages.index("committed_dependencies")
        assert not fake.stop.exists()
        assert (fake.local / "invocation.json").is_file()
        assert command[-8:] == ["-m", "labs.round3.validate_one", "--candidate", retry.CID,
                                "--env-file", ".env", "--concurrency", "4"]
        assert kwargs["timeout"] == 255 * 60
        assert kwargs["cwd"] == fake.root
        assert kwargs["env"]["T83_DIAGNOSTIC_DIRECTORY"] == str(fake.local)
        assert "t83_observer" in kwargs["env"]["PYTHONPATH"]
        fake.calls.append(("child", command))
        return SimpleNamespace(returncode=returncode)

    monkeypatch.setattr(retry.subprocess, "run", child)
    assert retry.main() == returncode
    assert len([call for call in fake.calls if call[0] == "child"]) == 1
    assert json.loads(fake.stop.read_bytes())["reason"] == "Q93_attempt2_finished"
    assert (fake.root / plan["archived_stop"]["path"]).read_bytes() == archive_raw
    assert json.loads((fake.local / "exit.json").read_bytes())["automatic_retry"] is False


def test_run_launch_exception_restores_stop_without_repeating(fake, monkeypatch):
    prepared(fake)
    attempts = []

    def child(command, **kwargs):
        attempts.append(command)
        raise subprocess.TimeoutExpired("fixture-child", 255 * 60)

    monkeypatch.setattr(retry.subprocess, "run", child)
    with pytest.raises(subprocess.TimeoutExpired):
        retry.main()
    assert len(attempts) == 1 and fake.stop.exists()
    assert json.loads((fake.local / "exit.json").read_bytes())["returncode"] == 1


@pytest.mark.parametrize("failure", ["uncommitted_plan", "uncommitted_archive", "changed_stop", "already_invoked"])
def test_run_refuses_before_stop_removal_when_prerequisite_fails(fake, monkeypatch, failure):
    plan = prepared(fake)
    if failure == "uncommitted_plan":
        def refuse(*args, **kwargs):
            raise ValueError("fixture plan not committed")
        fake.vr.checked = refuse
    elif failure == "uncommitted_archive":
        def refuse(*args, **kwargs):
            raise ValueError("fixture archive not committed")
        fake.vr.committed_dependencies = refuse
    elif failure == "changed_stop":
        fake.stop.write_bytes(b'{"reason":"changed-after-prepare"}\n')
    else:
        fake.local.mkdir(parents=True)
    original = fake.stop.read_bytes()
    monkeypatch.setattr(retry.subprocess, "run", lambda *a, **k: pytest.fail("Child must not start"))
    with pytest.raises((ValueError, FileExistsError)):
        retry.main()
    assert fake.stop.read_bytes() == original
    assert (fake.root / plan["archived_stop"]["path"]).is_file()


def test_prepare_uses_only_get_and_names_exact_absent_resource(fake, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["retry", "prepare"])
    failure_path = fake.root / retry.FAILURE
    failure_path.parent.mkdir(parents=True)
    failure_path.write_text(json.dumps({"status": "failed", "samples": [{"status": "not_started"}] * 2}))
    failure_path.with_name(failure_path.stem + "-absence-check.json").write_text("{}")
    real_ref = retry.ref

    def reference(path):
        value = real_ref(path)
        if path == failure_path:
            value["sha256"] = "876698fa40a406fdaf428544ae63237281d1c44d9800b4d7f053f06f55f089bc"
        return value

    monkeypatch.setattr(retry, "ref", reference)
    calls = []

    def cli(command, **kwargs):
        assert command[command.index("--method") + 1] == "GET"
        calls.append(command)
        return SimpleNamespace(returncode=1, stderr="fixture missing")

    def absent(settings, name, runner):
        runner(["az", "rest", "--method", "GET", "--url",
                "https://management.invalid/deployments/" + name])
        return None

    fake.host.get = absent
    monkeypatch.setattr(retry.subprocess, "run", cli)
    original = fake.stop.read_bytes()
    assert retry.main() == 0
    plan = json.loads((fake.public / "retry-plan.json").read_bytes())
    assert len(calls) == 1
    assert plan["calls"][0]["method"] == "GET"
    assert plan["calls"][0]["resource_name"] == fake.host.name_for(retry.CID)
    assert plan["calls"][0]["resource_scope"] == "exact_deployment"
    assert plan["automatic_retry"] is False and plan["attempt"] == 2
    assert plan["max_runtime_seconds"] == 250 * 60 and plan["host_lifetime_seconds"] == 4 * 3600
    assert fake.stop.read_bytes() == (fake.public / "old-stop.json").read_bytes() == original
    assert not fake.local.exists()
