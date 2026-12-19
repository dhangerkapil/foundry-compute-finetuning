"""The evidence-pack charts render from a gate report and never invent a comparison."""
import json

import pytest

from labs.lab03_agents import charts

EVIDENCE = charts.EVIDENCE


def _report(lab):
    return json.loads((EVIDENCE / lab / "gates.json").read_text(encoding="utf-8"))


def test_both_charts_render_for_a_measured_r1_and_for_a_baseline_only_lab(tmp_path):
    for lab in ("3A", "3D"):
        report = _report(lab)
        charts.hillclimb(report, tmp_path / f"{lab}-hillclimb.png")
        charts.pareto(report, tmp_path / f"{lab}-pareto.png")
        for name in ("hillclimb", "pareto"):
            assert (tmp_path / f"{lab}-{name}.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_paired_differences_only_when_r1_was_measured():
    assert [name for name, _ in charts._differences(_report("3A"))] == [
        "Correct straight-through", "Ticket accuracy", "Escaped errors"]
    assert charts._differences(_report("3D")) == []


def test_accuracy_is_case_weighted_and_labelled_by_its_gold():
    report = _report("3D")
    rung = report["rungs"]["R0"]
    fams = rung["ticket_accuracy"]
    expected = sum(fams[f]["scored_gold"] * rung["by_family"][f]["cases"] for f in fams) / sum(
        rung["by_family"][f]["cases"] for f in fams)
    assert charts._accuracy(rung) == expected
    assert charts._accuracy_label(report) == "Ticket accuracy (scored gold)"
    fallback = {"rungs": {"R0": {"ticket_accuracy": {"complaint": {"scored_gold_basis": "fallback B: x"}}}}}
    assert charts._accuracy_label(fallback) == "Ticket accuracy (code-independent fields)"


def test_ceiling_covers_the_plotted_population():
    # F1028: 3D plots FNOL and submissions together, so submissions (never straight-through) join the denominator.
    assert charts._ceiling(_report("3D")) == (36, 150)
    assert charts._ceiling(_report("3A")) == (21, 135)
    assert charts._ceiling(_report("3C")) == (26, 75)


def test_release_note_reports_released_cases_and_their_cost():
    # F1050: released counts every case with a released ticket, correct or not; accepted is released and correct.
    r0, r1 = charts._release_note(_report("3C")).splitlines()
    assert r0.startswith("R0: released 26 of 75 cases at target precision 0.95; 25 accepted (released and correct), "
                         "USD 0.105 each")
    assert r1.startswith("R1: released 11 of 75 cases at target precision 0.95; 9 accepted (released and correct), USD")
    assert "released no case" in charts._release_note(_report("3D"))


def test_released_and_accepted_cases_are_counted_separately():
    folder = EVIDENCE / "3C"
    report = _report("3C")
    for name, released, accepted in (("R0", 26, 25), ("R1", 11, 9)):
        rung = {k: v for k, v in report["rungs"][name].items() if k != "released_cases"}
        assert charts.released_cases(name, rung, folder) == released  # counted from the receipt
        assert charts.released_cases(name, {**rung, "released_cases": released}, folder) == released
        assert report["rungs"][name]["accepted_cases"] == accepted
    rung = {"cases": 4, "accepted_cases": 0, "cost_per_accepted_case_usd": None, "released_cases": 2}
    assert charts._release_note({"lab": "3C", "rungs": {"R0": rung}}) == (
        "R0: released 2 of 4 cases at target precision 0.95; none accepted (released and correct), so cost per "
        "accepted case is undefined.")


def test_render_writes_into_the_run_folder_only(tmp_path, monkeypatch):
    # F1047: a participant's run folder gets the charts; the published evidence is never written.
    (tmp_path / "3C").mkdir()
    for name in ("gates.json", "R0-development.json", "R1-development.json"):
        (tmp_path / "3C" / name).write_bytes((EVIDENCE / "3C" / name).read_bytes())
    published = {p.name: p.stat().st_mtime_ns for p in (EVIDENCE / "3C").glob("*.png")}
    drawn = []
    monkeypatch.setattr(charts, "hillclimb", lambda report, path: (drawn.append(path), path.write_bytes(b"h")))
    monkeypatch.setattr(charts, "pareto", lambda report, path, folder: (drawn.append(path), path.write_bytes(b"p")))
    hashes = charts.render("3C", tmp_path)
    assert drawn == [tmp_path / "3C" / "hillclimb.png", tmp_path / "3C" / "pareto.png"]
    assert set(hashes) == {"hillclimb.png", "pareto.png"}
    assert {p.name: p.stat().st_mtime_ns for p in (EVIDENCE / "3C").glob("*.png")} == published


def test_an_explicit_run_dir_at_or_below_the_published_evidence_is_refused(monkeypatch):
    """F1047: charts never draw into the published folder through --run-dir; render() is stubbed to prove it."""
    monkeypatch.setattr(charts, "render", lambda *a: pytest.fail("render() ran"))
    for folder in (EVIDENCE, EVIDENCE / "3C"):
        with pytest.raises(SystemExit, match="published evidence"):
            charts.main(["--lab", "3C", "--run-dir", str(folder)])
