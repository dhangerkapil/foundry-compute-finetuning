"""Lossless packaging must preserve the real Lab 0 capture audit and report."""
from datetime import datetime
import gzip
import json
from pathlib import Path
import shutil

import pytest

from fsi_ft.artifacts import read_bytes, resolve_json
from fsi_ft import evidence as shared_evidence
from labs.lab00 import audit_run2, evaluate_run2, reconcile_run2_cost, summarize_run2


ROOT = Path(__file__).resolve().parents[3]
CAPTURES = ("base-responses.json", "tuned-responses.json",
            "pre-sdk-audit/tuned-responses.json")


@pytest.fixture
def saved_lab(tmp_path, monkeypatch):
    """Work only on a copy; the committed capture and report bytes stay untouched."""
    evidence = tmp_path / "evidence/lab00"
    shutil.copytree(ROOT / "evidence/lab00", evidence)
    data = tmp_path / "data/lab00"
    shutil.copytree(ROOT / "data/lab00", data)
    for relative in ("labs/lab00/audit_run2.py", "labs/lab00/evaluate_run2.py",
                     "harness/fsi_ft/artifacts.py"):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    monkeypatch.setattr(audit_run2, "ROOT", tmp_path)
    monkeypatch.setattr(audit_run2, "DATA", data)
    monkeypatch.setattr(audit_run2, "RUN", evidence / "run2")
    monkeypatch.setattr(audit_run2, "__file__", str(tmp_path / "labs/lab00/audit_run2.py"))
    monkeypatch.setattr(evaluate_run2, "EVIDENCE", evidence)
    monkeypatch.setattr(evaluate_run2, "RUN2", evidence / "run2")
    monkeypatch.setattr(summarize_run2, "DATA", data)
    monkeypatch.setattr(summarize_run2, "EVIDENCE", evidence)
    monkeypatch.setattr(reconcile_run2_cost, "ROOT", tmp_path)
    monkeypatch.setattr(reconcile_run2_cost, "EVIDENCE", evidence)
    monkeypatch.setattr(reconcile_run2_cost, "RUN2", evidence / "run2")

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 12, 0, 0, 0, tzinfo=tz)

    for module in (audit_run2, reconcile_run2_cost, shared_evidence):
        monkeypatch.setattr(module, "datetime", FrozenDateTime)
    # Start with plain captures even when the repository already stores gzip.
    for name in CAPTURES:
        logical = evidence / "run2" / name
        stored = resolve_json(logical)
        original = read_bytes(logical)
        logical.write_bytes(original)
        if stored != logical:
            stored.unlink()
    return evidence


def reproduce(evidence):
    """Run the offline builders and retain both metrics and rendered artifacts."""
    audit = audit_run2.audit()
    cost = reconcile_run2_cost.reconcile()
    summarize_run2.compare()
    comparison = json.loads((evidence / "run-comparison.json").read_text(encoding="utf-8"))
    evaluate_run2.report()
    output = evidence / "run2"
    artifacts = {path.relative_to(output).as_posix(): path.read_bytes()
                 for path in [*(output / "charts").glob("*.png"),
                              *(output / name for name in ("manifest.json", "scorecard.md", "scorecard.html",
                                                          "examples.md", "cost_latency.md", "training.png"))]
                 if path.is_file()}
    return {"audit": audit, "cost": cost, "comparison": comparison, "artifacts": artifacts}


def test_saved_run2_rebuild_is_identical_with_only_gzip_captures(saved_lab):
    plain = reproduce(saved_lab)
    for name in CAPTURES:
        path = saved_lab / "run2" / name
        path.with_suffix(path.suffix + ".gz").write_bytes(gzip.compress(path.read_bytes(), mtime=0))
        path.unlink()
    compressed = reproduce(saved_lab)
    assert compressed == plain
    assert all(not (saved_lab / "run2" / name).exists() for name in CAPTURES)
