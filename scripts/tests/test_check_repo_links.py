import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
CHECK = REPO / "scripts" / "check-repo-links.mjs"
RECEIPTS = [
    "evidence/v2/hc4/r1-90f/b-code/gates.md",
    "evidence/v2/hc4/r1-90f/banking77/gates.md",
]


def run(root: Path) -> int:
    return subprocess.run(["node", str(CHECK), str(root)], capture_output=True, text=True).returncode


def stage(root: Path, rel: str, data: bytes) -> None:
    target = root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    for sibling in ("hillclimb.png", "pareto.png"):
        (target.parent / sibling).write_bytes(b"")
    (root / "harness" / "fsi_ft").mkdir(parents=True, exist_ok=True)
    (root / "harness" / "fsi_ft" / "hillclimb_reports.py").write_text("")


@pytest.mark.parametrize("rel", RECEIPTS)
def test_exact_receipt_passes(tmp_path, rel):
    stage(tmp_path, rel, (REPO / rel).read_bytes())
    assert run(tmp_path) == 0


@pytest.mark.parametrize("rel", RECEIPTS)
def test_modified_receipt_fails(tmp_path, rel):
    stage(tmp_path, rel, (REPO / rel).read_bytes() + b"\n")
    assert run(tmp_path) == 1


def test_same_bytes_at_another_path_fail(tmp_path):
    stage(tmp_path, "evidence/v2/hc4/r1-90f/other/gates.md", (REPO / RECEIPTS[0]).read_bytes())
    assert run(tmp_path) == 1


def test_other_broken_link_in_new_doc_fails(tmp_path):
    stage(tmp_path, "evidence/v2/hc4/r1-90f/b-code/notes.md", b"[x](../../../../harness/fsi_ft/hillclimb_reports.py)\n")
    assert run(tmp_path) == 1
