"""The evidence-pack report reads only saved runs and writes every file the evidence standard lists."""
import copy

import pytest

from labs.lab03_common import report


@pytest.mark.parametrize("lab", ["3a", "3b"])
def test_report_builds_pack_from_saved_runs(lab, tmp_path):
    runs = report.load_runs(lab)
    comp = report.compares(lab, runs)
    assert set(runs) == {report.BEFORE, *report.TUNED, report.REPEAT}
    files = report.charts(lab, runs, comp, tmp_path)
    assert len(files) == 7 and all((tmp_path / f).stat().st_size > 0 for f in files)
    manifest = report.manifest(lab, runs, comp, files)
    assert manifest["before"] == "base" and manifest["tuned_models"]["extract"]["job_id"].startswith("ftjob-")
    assert set(manifest["paired_differences"]) == {*report.TUNED, report.REPEAT}
    text = report.cost_latency(lab, runs)
    assert "Break-even volume" in text and "`tuned`" in text


def test_stale_compare_file_is_refused(monkeypatch):
    runs = report.load_runs("3a")
    real = report.saved_compare

    def stale(lab, name):
        saved = real(lab, name)
        if name == "tuned":
            saved["test"]["ticket_correct"].update(difference=0.99, ci_low=0.98, ci_high=1.0)
        return saved
    monkeypatch.setattr(report, "saved_compare", stale)
    with pytest.raises(SystemExit, match="stale"):
        report.compares("3a", runs)


@pytest.mark.parametrize("run,step", [("tuned", "extract"), ("tuned-extract-only", "extract"),
                                      ("tuned", "code"), ("tuned-code-only", "code")])
def test_lineage_must_match_the_scored_deployment(run, step):
    runs = copy.deepcopy(report.load_runs("3a"))
    runs[run]["manifest"][f"{step}_deployment"] = f"replacement-{step}"
    with pytest.raises(SystemExit, match="Supply the handoff"):
        report.check_lineage(runs)
