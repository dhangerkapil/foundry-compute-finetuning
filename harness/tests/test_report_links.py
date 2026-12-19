import json

import pytest

from fsi_ft.report_links import PLAN_SECTION, notebook_markdown


@pytest.mark.parametrize("directory", ["evidence/lab01/trackA", "outputs/lab02/review-b-code"])
def test_public_notebook_labels_the_excluded_note_only(tmp_path, directory):
    scorecard = tmp_path / directory / "scorecard.md"
    scorecard.parent.mkdir(parents=True)
    local = scorecard.parent / "chart 1.png"
    local.touch()
    plan = tmp_path / "docs" / "PLAN.md"
    link = f"[Workshop evidence contract](../../../{plan.relative_to(tmp_path).as_posix()}#{PLAN_SECTION})"
    raw = (link + "\n![chart](chart%201.png?size=1#image)\n[Keep](#here)\n"
           "[External](https://learn.microsoft.com/)\n").encode()
    scorecard.write_bytes(raw)
    folder = tmp_path / "labs/lab01"
    folder.mkdir(parents=True)
    with pytest.raises(ValueError, match="missing"):
        notebook_markdown(scorecard, folder, root=tmp_path)
    marker = tmp_path / "PUBLISHED-COPY.json"
    marker.write_text(json.dumps({"kind": "published_copy_neutral_relabel"}), encoding="utf-8")
    view = notebook_markdown(scorecard, folder, root=tmp_path)
    assert "Workshop evidence contract (build note omitted)" in view and "PLAN.md" not in view
    assert f"![chart](../../{directory}/chart%201.png?size=1#image)" in view
    assert "[Keep](#here)" in view and "[External](https://learn.microsoft.com/)" in view
    assert scorecard.read_bytes() == raw
    for change in (link.replace("#7-", "#6-"), "[Other](missing.md)", "[Escape](../../../../)"):
        scorecard.write_text(change, encoding="utf-8")
        with pytest.raises(ValueError, match="missing or outside"):
            notebook_markdown(scorecard, folder, root=tmp_path)
    marker.unlink()
    (tmp_path / "docs").mkdir()
    plan.touch()
    scorecard.write_bytes(raw)
    assert link.replace("../../../", "../../") in notebook_markdown(scorecard, folder, root=tmp_path)
