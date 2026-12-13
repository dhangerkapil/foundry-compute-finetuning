"""Scoring-code hashes must not depend on the line endings a checkout gives the source files."""
import hashlib
import json

import pytest

from labs.lab03_common import run
from labs.lab03_common import workflow as wf


def test_crlf_and_lf_copies_hash_the_same(tmp_path):
    lf, crlf = tmp_path / "lf.py", tmp_path / "crlf.py"
    lf.write_bytes(b"A = 1\nB = 2\n")
    crlf.write_bytes(b"A = 1\r\nB = 2\r\n")
    assert run.source_sha256(lf) == run.source_sha256(crlf) == hashlib.sha256(b"A = 1\nB = 2\n").hexdigest()


@pytest.mark.parametrize("lab", ["3a", "3b"])
def test_saved_runs_match_this_checkouts_scoring_code(lab):
    """Fails on a checkout whose source differs from what scored the saved runs, whatever its line endings."""
    expected = run.scoring_code(run.lab_config(lab))
    summaries = sorted((wf.ROOT / "evidence" / run.LABS[lab]["name"]).glob("*/summary.json"))
    assert len(summaries) >= 7
    for path in summaries:
        assert json.loads(path.read_text(encoding="utf-8"))["manifest"]["scoring_code"] == expected, path.parent.name
