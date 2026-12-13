"""Invented training CSV fixtures only; no workshop datasets or cloud calls."""
import csv
import json
from unittest.mock import Mock

import pytest

from labs.round2 import training_report as report


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def world(tmp_path):
    for epoch, candidate in enumerate(report.CANDIDATES, start=1):
        folder = tmp_path / "evidence/round2/training" / candidate
        put(folder / "status.json", {"status": "succeeded", "id": f"ftjob-fixture{epoch}",
            "model": "gpt-oss-20b-11", "fine_tuned_model": f"gpt-oss-20b-11.ft-fixture{epoch}",
            "training_file": "file-train", "validation_file": "file-val",
            "hyperparameters": {"n_epochs": epoch, "learning_rate_multiplier": .3, "batch_size": 32},
            "result_files": [f"file-fixture{epoch}"]})
        put(folder / "submit.json", {"candidate_id": candidate, "pack": "a-extract",
            "response": {"id": f"ftjob-fixture{epoch}", "model": "gpt-oss-20b-11"},
            "training_file": "file-train", "validation_file": "file-val",
            "hyperparameters": {"n_epochs": epoch, "learning_rate_multiplier": .3}})
        path = folder / "results" / f"file-fixture{epoch}.csv"
        path.parent.mkdir()
        # Column names match the inspected real service result files. The
        # abbreviated fixture values here are invented, not workshop metrics.
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["step", "checkpoint_save_step", "epoch", "grad_norm",
                "learning_rate", "train_loss", "total_flos", "avg_train_loss", "train_runtime",
                "train_samples_per_second", "train_steps_per_second", "eval_loss", "eval_runtime",
                "eval_samples_per_second", "eval_steps_per_second"])
            writer.writeheader()
            writer.writerows([
                {"step": 0, "epoch": 0, "eval_loss": .25},
                {"step": 1, "epoch": .1, "train_loss": .2, "learning_rate": "3E-05"},
                {"step": epoch * 75, "checkpoint_save_step": epoch * 75, "epoch": epoch,
                 "train_loss": 0 if epoch == 3 else .001, "eval_loss": .002,
                 "avg_train_loss": .01, "train_runtime": epoch * 100}])
    return tmp_path


def csv_path(root, epoch):
    return root / "evidence/round2/training" / report.CANDIDATES[epoch - 1] / "results" / f"file-fixture{epoch}.csv"


def test_all_completed_pilots_bind_status_and_csv_and_preserve_zero(world):
    before = {path: path.read_bytes() for path in world.rglob("*") if path.is_file()}
    result = report.build(root=world)
    assert [run["candidate"] for run in result["runs"]] == list(report.CANDIDATES)
    assert [run["summary"]["last_step"] for run in result["runs"]] == [75, 150, 225]
    assert all(run["summary"]["train_observations"] == 2 for run in result["runs"])
    assert all(run["summary"]["validation_observations"] == 2 for run in result["runs"])
    assert result["runs"][-1]["summary"]["last_train_loss"] == 0
    assert result["runs"][0]["points"][1]["learning_rate"] == .00003
    assert len(result["source_files_sha256"]) == 9
    assert report.build(root=world) == result
    assert before == {path: path.read_bytes() for path in world.rglob("*") if path.is_file()}
    assert report.LABEL in report.markdown(result)


@pytest.mark.parametrize("missing", ["column", "values"])
def test_missing_validation_measurements_remain_unavailable(world, missing):
    path = csv_path(world, 2)
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    fields = list(rows[0])
    if missing == "column":
        fields.remove("eval_loss")
        for row in rows:
            del row["eval_loss"]
    else:
        for row in rows:
            row["eval_loss"] = ""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)
    value = report.build(root=world)["runs"][1]["summary"]
    assert value["validation_observations"] == 0
    assert value["last_validation_loss"] is None and value["last_validation_step"] is None
    assert value["validation_status"].startswith("unavailable")
    assert value["last_train_loss"] == .001


def test_failed_or_uncollected_job_is_never_reported_as_completed(world):
    path = world / "evidence/round2/training" / report.CANDIDATES[0] / "status.json"
    status = json.loads(path.read_text())
    status["status"] = "running"
    put(path, status)
    with pytest.raises(ValueError, match="must be completed"):
        report.build(root=world)
    status["status"] = "succeeded"
    status["result_files"] = ["file-missing"]
    put(path, status)
    with pytest.raises(FileNotFoundError):
        report.build(root=world)


@pytest.mark.parametrize("text", [
    "step,train_loss\n1,NaN\n",
    "step,train_loss\n2,.1\n1,.2\n",
    "step,train_loss\n1,.1\n1,.2\n",
    "step,train_loss\n1,.1,extra\n",
    "step,train_loss,train_loss\n1,.1,.1\n",
])
def test_invalid_or_conflicting_training_rows_fail_closed(world, text):
    csv_path(world, 1).write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        report.build(root=world)


def test_input_change_changes_digest_without_timestamp_noise(world):
    first = report.build(root=world)
    path = csv_path(world, 1)
    content = path.read_text()
    path.write_text(content.replace("0.001", "0.003"), encoding="utf-8")
    second = report.build(root=world)
    assert first["input_sha256"] != second["input_sha256"]
    assert first["report_sha256"] != second["report_sha256"]
    assert "created_at" not in first


def test_render_has_source_manifest_and_replays_exact_bytes_without_overwrite(world):
    receipt = report.render(root=world)
    folder = world / receipt["output"]
    artifacts = {path.relative_to(folder).as_posix(): path.read_bytes()
                 for path in folder.rglob("*") if path.is_file()}
    assert artifacts["charts/training-loss.png"].startswith(b"\x89PNG")
    assert report.LABEL.encode() in artifacts["training.html"]
    assert b"alt=\"Recorded training loss and validation loss for all three A pilots\"" in artifacts["training.html"]
    manifest = json.loads(artifacts["manifest.json"])
    assert len(manifest["source_files_sha256"]) == 9
    assert all(report.digest(artifacts[name]) == expected for name, expected in manifest["artifacts_sha256"].items())
    assert report.render(root=world) == receipt
    assert artifacts == {path.relative_to(folder).as_posix(): path.read_bytes()
                         for path in folder.rglob("*") if path.is_file()}
    (folder / "training.md").write_text("changed published file", encoding="utf-8")
    with pytest.raises(ValueError, match="Refusing to overwrite"):
        report.render(root=world)
    assert (folder / "training.md").read_text() == "changed published file"


@pytest.mark.parametrize("action", ["build", "render"])
def test_cli_refuses_disabled_repository_before_reading_or_rendering(monkeypatch, action):
    enabled = Mock(side_effect=RuntimeError("BuildCoordinator disabled"))
    build = Mock(side_effect=AssertionError("Disabled CLI cannot read training evidence"))
    render = Mock(side_effect=AssertionError("Disabled CLI cannot render training evidence"))
    monkeypatch.setattr(report, "enabled", enabled)
    monkeypatch.setattr(report, "build", build)
    monkeypatch.setattr(report, "render", render)
    with pytest.raises(RuntimeError, match="BuildCoordinator disabled"):
        report.main([action])
    enabled.assert_called_once_with()
    build.assert_not_called()
    render.assert_not_called()


def test_cli_enabled_check_precedes_work_and_helpers_remain_offline(world, monkeypatch, capsys):
    events = []
    monkeypatch.setattr(report, "enabled", lambda: events.append("enabled"))
    assert report.build(root=world)["runs"]
    assert events == []
    def build(*, pack):
        events.append("build:" + pack)
        return {"fixture": True}
    monkeypatch.setattr(report, "build", build)
    report.main(["build"])
    assert events == ["enabled", "build:a-extract"]
    assert json.loads(capsys.readouterr().out) == {"fixture": True}


def b_world(root):
    """Add distinct B admissions/results without reading any workshop data."""
    for epoch in (1, 2, 3):
        source = root / "evidence/round2/training" / f"a-extract-e{epoch}-lr03"
        target = root / "evidence/round2/training" / f"b-code-e{epoch}-lr03"
        status = json.loads((source / "status.json").read_text())
        status.update(id=f"ftjob-bfixture{epoch}", fine_tuned_model=f"gpt-oss-20b-11.ft-bfixture{epoch}",
                      training_file="file-btrain", validation_file="file-bval", result_files=[f"file-bfixture{epoch}"])
        put(target / "status.json", status)
        admission = json.loads((source / "submit.json").read_text())
        admission.update(candidate_id=f"b-code-e{epoch}-lr03", pack="b-code", training_file="file-btrain", validation_file="file-bval",
                         response={"id": status["id"], "model": status["model"]})
        put(target / "submit.json", admission)
        destination = target / "results" / f"file-bfixture{epoch}.csv"
        destination.parent.mkdir()
        destination.write_text("step,epoch,train_loss,eval_loss\n0,0,,.4\n1,1,.3,.2\n", encoding="utf-8")


def test_b_report_is_separate_and_does_not_read_or_modify_a(world):
    b_world(world)
    a = report.render(root=world)
    before = {p: p.read_bytes() for p in (world / a["output"]).rglob("*") if p.is_file()}
    # Poison A input: B must never read it or select from it.
    (world / "evidence/round2/training/a-extract-e1-lr03/status.json").write_text("not JSON", encoding="utf-8")
    result = report.build(root=world, pack="b-code")
    assert result["pack"] == "b-code" and result["track"] == "B"
    assert [run["candidate"] for run in result["runs"]] == [f"b-code-e{i}-lr03" for i in (1, 2, 3)]
    assert all("/b-code-" in name for name in result["source_files_sha256"])
    assert all(run["summary"]["last_train_loss"] == .3 for run in result["runs"])
    receipt = report.render(root=world, pack="b-code")
    assert "/b-pilots-" in receipt["output"] and receipt["output"] != a["output"]
    page = (world / receipt["output"] / "training.html").read_text(encoding="utf-8")
    assert "B-pilot training telemetry (b-code)" in page and "all three B pilots" in page
    assert before == {p: p.read_bytes() for p in before}
    # Cross-pack job/artifact substitution must fail even with valid CSVs.
    file = world / "evidence/round2/training/b-code-e1-lr03/status.json"
    status = json.loads(file.read_text())
    status["id"] = "ftjob-fixture1"
    put(file, status)
    with pytest.raises(ValueError, match="lineage"):
        report.build(root=world, pack="b-code")


@pytest.mark.parametrize("pack", ["a-code", "b-extract", "../a-extract"])
def test_unsupported_pack_is_rejected_before_reading_evidence(tmp_path, pack):
    with pytest.raises(ValueError, match="pack must"):
        report.build(root=tmp_path, pack=pack)
    with pytest.raises(ValueError, match="pack must"):
        report.render(root=tmp_path, pack=pack)


def test_cli_passes_explicit_b_pack(monkeypatch, capsys):
    monkeypatch.setattr(report, "enabled", Mock())
    render = Mock(return_value={"fixture": "b-code"})
    monkeypatch.setattr(report, "render", render)
    report.main(["render", "--pack", "b-code"])
    render.assert_called_once_with(pack="b-code")
    assert json.loads(capsys.readouterr().out) == {"fixture": "b-code"}
