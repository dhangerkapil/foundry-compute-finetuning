import importlib.util
import json
import shutil
import subprocess
import uuid
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SKILL = REPO / "harness" / "skills" / "fsi-hillclimb"
G7_REFUSAL = "Billable execution requires --execute --approve-billable"


def load_climb():
    spec = importlib.util.spec_from_file_location("fsi_hillclimb_climb", SKILL / "scripts" / "climb.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def repo_output():
    path = REPO / "outputs" / "pytest-fsi-hillclimb" / uuid.uuid4().hex
    yield path
    shutil.rmtree(path, ignore_errors=True)


@pytest.mark.parametrize("flag", ["--execute", "--approve-billable"])
def test_dry_run_rejects_billable_flags(tmp_path, flag):
    with pytest.raises(SystemExit) as stop:
        load_climb().main(["dry-run", "--output", str(tmp_path / "out"), "--yes", flag])
    assert stop.value.code == 2
    assert not (tmp_path / "out").exists()


def test_plan_marks_cost_and_pending_status(capsys):
    assert load_climb().main(["plan", "--use-case", "uc2-b"]) == 0
    text = capsys.readouterr().out
    for rung in ("P0", "R0", "R1", "R2", "R3", "R4", "R5", "FINAL"):
        assert f"\n{rung} " in text
    assert text.count("[BILLABLE: G7") == 2 and text.count("[BILLABLE, no harness flag yet") == 2
    assert "LIVE CLIMB BLOCKED" in text and "hillclimb-policy" in text and "climb.py train" in text


def test_dry_run_refuses_output_outside_repository(tmp_path):
    with pytest.raises(SystemExit, match="inside the repository"):
        load_climb().main(["dry-run", "--root", str(REPO), "--output", str(tmp_path / "out"), "--yes"])
    assert not (tmp_path / "out").exists()


def test_dry_run_without_approval_stops_before_any_step(repo_output, monkeypatch):
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)
    assert load_climb().main(["dry-run", "--root", str(REPO), "--output", str(repo_output)]) == 1
    summary = json.loads((repo_output / "dry-run-summary.json").read_text(encoding="utf-8"))
    assert summary["steps"] == [] and "needs a human approval" in summary["stopped"]


def test_workshop_inventory_never_replaces_the_sealed_final(tmp_path):
    from fsi_ft import splits, workshop_splits as workshop

    for name in (workshop.CONTRACT, workshop.MANIFEST, workshop.SEALED + "README.md"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / name, tmp_path / name)
    contract = json.loads((tmp_path / workshop.CONTRACT).read_bytes())
    public = workshop._public_inventory(tmp_path, contract)
    assert "sealed_final" not in public["splits"] and "isolation" not in public
    assert public["provenance"]["sealed_final_reference_sha256"] == contract["splits"]["sealed_final"]["sha256"]
    with pytest.raises(ValueError, match="incomplete"):
        splits.verify_contract(public, root=tmp_path)
    with pytest.raises(ValueError, match="missing"):
        workshop.rehearsal_contract(tmp_path)  # No publication record.
    with pytest.raises(ValueError, match="contract changed"):
        workshop._public_inventory(tmp_path, {**contract, "splits": {}})
    (tmp_path / workshop.MANIFEST).write_bytes(b"")
    with pytest.raises(ValueError, match="hash list"):
        workshop._public_inventory(tmp_path, contract)


def test_full_dry_run_then_guarded_training(repo_output, monkeypatch):
    climb = load_climb()
    assert climb.main(["dry-run", "--root", str(REPO), "--output", str(repo_output), "--yes"]) == 0
    summary = json.loads((repo_output / "dry-run-summary.json").read_text(encoding="utf-8"))
    status = {s["step"]: s["status"] for s in summary["steps"]}
    assert [status[s] for s in ("S0", "S1", "S2", "R0", "R1")] == ["passed"] * 3 + ["recorded"] * 2
    assert status["R2"] == "stopped at G7 (expected)"
    assert next(s for s in summary["steps"] if s["step"] == "R2")["refusal"] == G7_REFUSAL
    ledger = repo_output / "ledger"
    assert (ledger / "gates.md").read_text(encoding="utf-8").startswith("> **SIMULATED")

    hillclimb, splits, _ = climb.load_harness(REPO)
    contract_path = repo_output / "checked-contract.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    step = next(s for s in summary["steps"] if s["step"] == "S1")
    if (REPO / "PUBLISHED-COPY.json").exists():
        assert step["contract_status"] == "incomplete" and "rows unavailable" in step["sealed_final"]
        assert contract["missing_splits"] == ["sealed_final"]
        assert set(contract["splits"]) == {"train", "validation", "development", "optimizer"}
        with pytest.raises(ValueError, match="incomplete"):
            splits.verify_contract(contract, root=REPO)
    else:
        assert step["contract_status"] == "complete"
        assert contract == json.loads((REPO / "data/packs/b-code/hillclimb/contract.json").read_bytes())
    promoted = {"model": "SIMULATED-dry-run-base", "version": "none", "prompt_hash": "1" * 64,
                "reasoning_setting": "low", "adapter_id": None, "job_id": None,
                "hyperparameters": {}, "grader_version": "exact-code-v1"}
    hillclimb.evaluate_baseline({"attempt_id": "SIMULATED-r2-headroom", "split_contract": str(contract_path),
                                 "evaluation_policy": str(repo_output / "policy" / "evaluation-policy.json"),
                                 "incumbent": climb.simulated_arm(splits, contract, REPO, promoted, "accuracy", 0.62)},
                                ledger, root=REPO)
    calls = []

    def fake_submit(cmd, **kwargs):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout='{"id": "ftjob-test", "status": "pending"}\n', stderr="")

    paths = {name: entry["path"] for name, entry in contract["splits"].items()}
    excluded = paths.get("sealed_final", "data/packs/b-code/sealed-v3/README.md")
    for attempt, train, validation, extra in (
            ("bad-dev", paths["development"], paths["train"], []),
            ("bad-sealed", paths["train"], excluded, []),
            ("bad-missing", paths["train"], None, []),
            ("bad-abbrev-train", paths["train"], paths["validation"], ["--training-fi", paths["development"]]),
            ("bad-abbrev-val", paths["train"], paths["validation"], [f"--validation-fi={excluded}"]),
            ("bad-dup", paths["train"], paths["validation"], ["--training-file", paths["development"]])):
        args = ["--", "--training-file", train] + (["--validation-file", validation] if validation else []) + extra
        with pytest.raises(ValueError, match="frozen|exactly once|abbreviates"):
            climb.guarded_training(hillclimb, REPO, ledger, attempt_id=attempt, rung="sft", execute=True,
                                   approve_billable=True, harness_args=args, runner=fake_submit)
    assert calls == []

    good = ["--training-file", paths["train"], f"--validation-file={paths['validation']}"]
    receipt = climb.guarded_training(hillclimb, REPO, ledger, attempt_id="r2-sft", rung="sft", execute=True,
                                     approve_billable=True, harness_args=["--", *good], runner=fake_submit)
    assert receipt["decision"] == "training_submitted" and receipt["training_job_id"] == "ftjob-test"
    assert calls[0][3:] == ["sft", "submit", *good, "--execute", "--approve-billable"]


def test_install_copies_skill_and_refuses_overwrite(tmp_path):
    (tmp_path / ".git").mkdir()
    climb = load_climb()
    assert climb.main(["install", "--target", str(tmp_path)]) == 0
    installed = tmp_path / ".github" / "skills" / "fsi-hillclimb"
    assert {"SKILL.md", "LICENSE", "NOTICE.md"} <= {p.name for p in installed.iterdir()}
    with pytest.raises(SystemExit, match="exists"):
        climb.main(["install", "--target", str(tmp_path)])


def test_install_accepts_delivered_folder_without_git(tmp_path):
    (tmp_path / "harness" / "fsi_ft").mkdir(parents=True)
    (tmp_path / "harness" / "fsi_ft" / "hillclimb.py").write_text("", encoding="utf-8")
    assert load_climb().main(["install", "--target", str(tmp_path)]) == 0


def test_install_force_from_installed_copy_refuses_and_keeps_it(tmp_path):
    (tmp_path / ".git").mkdir()
    load_climb().main(["install", "--target", str(tmp_path)])
    installed = tmp_path / ".github" / "skills" / "fsi-hillclimb"
    spec = importlib.util.spec_from_file_location("installed_climb", installed / "scripts" / "climb.py")
    copy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(copy)
    with pytest.raises(SystemExit, match="Refusing to install over"):
        copy.main(["install", "--target", str(tmp_path), "--force"])
    assert (installed / "SKILL.md").is_file()


