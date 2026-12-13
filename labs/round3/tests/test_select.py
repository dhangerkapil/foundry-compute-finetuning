"""Selection publication must not turn incomplete inference into a failure."""
import json

import pytest

from labs.round3 import select


def status(root, value):
    p = root / "evidence/round3/training/a-extract-e1-lr03/status.json"
    p.parent.mkdir(parents=True)
    p.write_text(json.dumps(value))
    return p


@pytest.mark.parametrize("value", [None, {"status": "running"}, {"status": "succeeded"}])
def test_pending_or_missing_capture_stops_selection(tmp_path, value):
    if value is not None:
        status(tmp_path, value)
    with pytest.raises(ValueError):
        select.candidate_for("a-extract", 1, root=tmp_path)
    assert not (tmp_path / "evidence/round3/validation").exists()


def test_failed_capture_cannot_replace_successful_training(tmp_path):
    status(tmp_path, {"status": "succeeded"})
    p = tmp_path / "evidence/round3/validation/a-extract-e1-lr03/candidate.json"
    p.parent.mkdir(parents=True)
    p.write_text('{"status":"failed"}')
    with pytest.raises(ValueError, match="failed-candidate"):
        select.candidate_for("a-extract", 1, root=tmp_path)


def test_uncommitted_implementation_stops_before_candidate_reads(tmp_path, monkeypatch):
    def uncommitted(_):
        raise ValueError("uncommitted")
    monkeypatch.setattr(select.train, "committed_bytes", uncommitted)
    monkeypatch.setattr(select, "candidate_for", lambda *a, **k: pytest.fail("opened results"))
    with pytest.raises(ValueError, match="uncommitted"):
        select.publish(["a-extract"], root=tmp_path, enable_check=lambda _: None)


def test_failed_training_requires_real_bound_evidence(tmp_path):
    status(tmp_path, {"status": "failed", "id": "ftjob-fixture"})
    # A caller's failure string alone is not a valid lineage. Missing real
    # registration/admission stops the existing rigorous candidate builder.
    with pytest.raises((ValueError, FileNotFoundError)):
        select.candidate_for("a-extract", 1, root=tmp_path)
    assert not (tmp_path / "evidence/round3/validation").exists()


@pytest.mark.parametrize("state", ["cancelled", "canceled"])
@pytest.mark.parametrize("model", [None, "unexpected-model"])
def test_cancellation_blocks_selection_without_writing_failed_candidate(tmp_path, state, model):
    status(tmp_path, {"status": state, "id": "ftjob-fixture", "fine_tuned_model": model})
    with pytest.raises(ValueError, match="operational cancellation.*selection blocked"):
        select.candidate_for("a-extract", 1, root=tmp_path)
    assert not (tmp_path / "evidence/round3/validation").exists()
