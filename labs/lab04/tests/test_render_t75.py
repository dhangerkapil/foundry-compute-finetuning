"""Offline render routing and honest reuse of an existing visual inspection."""
import json

import pytest

from labs.lab04 import render_t75 as render


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.mark.parametrize("run_key", render.RUN_KEYS)
def test_capture_inputs_routes_to_selected_run_without_browser(tmp_path, monkeypatch, run_key):
    monkeypatch.setattr(render, "EVIDENCE", tmp_path)
    report = tmp_path / "scorecard.html"
    report.write_text("current report", encoding="utf-8")
    put(tmp_path / "manifest.json", {"run_key": run_key, "training_job": "ftjob-selected", "training_status": "failed",
        "artifacts_sha256": {"scorecard.html": render.sha(report)}})
    put(tmp_path / run_key / "report-status.json", {"id": "ftjob-selected", "status": "failed"})
    put(tmp_path / run_key / "serving-outcome.json", {"job_id": "ftjob-selected", "status": "no_final_model"})
    original = tmp_path / "t75/report-preview.png"
    original.parent.mkdir(exist_ok=True)
    original.write_bytes(b"original capture")
    folder, selected, inputs, job, serving = render.capture_inputs(run_key)
    assert folder == tmp_path / run_key
    assert selected == report
    assert tmp_path / run_key / "report-status.json" in inputs
    assert original.read_bytes() == b"original capture"
    assert job["id"] == serving["job_id"]


def test_current_report_for_other_run_is_rejected_before_capture(tmp_path, monkeypatch):
    monkeypatch.setattr(render, "EVIDENCE", tmp_path)
    report = tmp_path / "scorecard.html"
    report.write_text("retry report", encoding="utf-8")
    put(tmp_path / "manifest.json", {"run_key": "t75-retry1", "training_job": "ftjob-retry", "training_status": "running",
        "artifacts_sha256": {"scorecard.html": render.sha(report)}})
    put(tmp_path / "t75/report-status.json", {"id": "ftjob-original", "status": "failed"})
    put(tmp_path / "t75/serving-outcome.json", {"job_id": "ftjob-original", "status": "no_final_model"})
    with pytest.raises(ValueError, match="not aligned"):
        render.capture_inputs("t75")


@pytest.fixture
def inspection(tmp_path):
    (tmp_path / "report-preview.png").write_bytes(b"whole screenshot")
    (tmp_path / "report-preview-01.png").write_bytes(b"crop screenshot")
    captured = {"captured_at": "2026-12-11T19:51:05+00:00", "viewport": [1440, 1000],
        "input_sha256": {"scorecard.html": "original-report-hash"}, "screenshot": "report-preview.png",
        "screenshot_sha256": render.sha(tmp_path / "report-preview.png"),
        "inspection_crops": ["report-preview-01.png"], "visual_inspection": "pending"}
    reviewed = {"at": "2026-12-11T19:52:31+00:00", "reviewer": "agent_b", "status": "passed",
        "viewport": [1440, 1000], "report_sha256": "original-report-hash",
        "artifacts": {"report-preview-01.png": render.sha(tmp_path / "report-preview-01.png")}}
    put(tmp_path / "render-check.json", captured)
    put(tmp_path / "visual-inspection.json", reviewed)
    return tmp_path, captured, reviewed


def test_existing_inspection_reference_preserves_capture_time_and_pixels(inspection):
    folder, captured, reviewed = inspection
    before = {path.name: render.sha(path) for path in folder.glob("*.png")}
    result = render.link_existing_inspection(folder)
    assert result["captured_at"] == captured["captured_at"]
    assert result["visual_inspection_receipt"]["inspected_at"] == reviewed["at"]
    assert result["visual_inspection_receipt"]["sha256"] == render.sha(folder / "visual-inspection.json")
    assert "no new capture" in result["visual_inspection_receipt"]["note"]
    assert {path.name: render.sha(path) for path in folder.glob("*.png")} == before


@pytest.mark.parametrize("change", ["report", "crop", "screenshot"])
def test_unmatched_existing_inspection_is_never_claimed_passed(inspection, change):
    folder, captured, reviewed = inspection
    if change == "report":
        reviewed["report_sha256"] = "different-report"
        put(folder / "visual-inspection.json", reviewed)
    else:
        target = "report-preview-01.png" if change == "crop" else "report-preview.png"
        (folder / target).write_bytes(b"different capture")
    before = (folder / "render-check.json").read_bytes()
    with pytest.raises(ValueError, match="does not match"):
        render.link_existing_inspection(folder)
    assert (folder / "render-check.json").read_bytes() == before
