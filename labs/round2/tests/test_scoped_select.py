"""O20 selection keeps strict validity and exploratory authority separate."""
from copy import deepcopy

import pytest

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.round2 import run, scoped_select
from labs.round2.tests.test_select import grid, world


def _invalidate(grid, pack, epochs, count):
    for effort in ("medium", "high"):
        path = grid.captures[(pack, epochs, effort)]
        captured = run.read(path)
        for row in captured["rows"][:count]:
            row["samples"][0]["output"] = ""
        captured["rows_sha256"] = canonical_hash(captured["rows"])
        run.save(path, captured)


def _remove_a3(grid, efforts=("medium", "high")):
    for effort in efforts:
        grid.captures[("a-extract", 3, effort)].unlink()


def _disposition(grid):
    failure = grid.root / "evidence/round2/o20-a3-failure.json"
    run.save(failure, {"status": "failed", "error": "Bounded fixture capture failed"})
    path = grid.root / "evidence/round2/o20-a3-disposition.json"
    run.save(path, {"task": "T78", "candidate_id": scoped_select.A3, "status": "not_evaluated",
                    "reason": "Bounded fixture capture failed", "job_id": "J900",
                    "evidence": {failure.relative_to(grid.root).as_posix(): hash_file(failure)}})
    return {"a3_not_evaluated": path.relative_to(grid.root).as_posix(),
            "a3_disposition_sha256": hash_file(path)}


def _approval(grid):
    path = grid.root / "evidence/round2/o20-q64.json"
    run.save(path, {"id": "Q64", "task": "T78", "status": "answered", "answered_by": "copilot",
                    "answer": "Fixture explicit authority for failed-gate measurement only.",
                    "decision": "allow_failed_gate_measurement"})
    return {"failed_a_approval": path.relative_to(grid.root).as_posix(),
            "failed_a_approval_sha256": hash_file(path)}


def test_complete_scoped_selection_keeps_canonical_selection_absent(grid):
    result = scoped_select.write(root=grid.root, resamples=20)
    assert result["status"] == "selected_for_measurement"
    assert len(result["validation_inputs"]) == 12
    assert {x["gate_status"] for x in result["tracks"].values()} == {"passed"}
    assert not (grid.root / "evidence/round2/selection.json").exists()
    assert scoped_select.write(root=grid.root, resamples=20) == result
    assert all(split == "val" for _, split, _ in grid.loads)


def test_pending_a3_preview_does_not_publish_or_select(grid):
    _remove_a3(grid)
    with pytest.raises(ValueError, match="explicit not_evaluated"):
        scoped_select.build(root=grid.root, resamples=20)
    result = scoped_select.build(root=grid.root, resamples=20, preview=True)
    assert result["status"] == "candidate_report_only" and result["tracks"] == {}
    assert len(result["validation_inputs"]) == 10
    assert [r["status"] for r in result["reports"]["a-extract"]["runs"]][-2:] == ["pending", "pending"]
    assert not any(r["chosen_for_measurement"] for report in result["reports"].values() for r in report["runs"])
    with pytest.raises(ValueError, match="must not publish"):
        scoped_select.write(root=grid.root, resamples=20, preview=True)
    assert not (grid.root / "evidence/round2/o20-selection.json").exists()


def test_strict_default_retains_failed_a_gate_and_selects_b(grid):
    _remove_a3(grid)
    for epoch in (1, 2):
        _invalidate(grid, "a-extract", epoch, 3)
    result = scoped_select.build(root=grid.root, resamples=20, **_disposition(grid))
    assert result["status"] == "no_eligible_candidate" and set(result["tracks"]) == {"b"}
    rows = result["reports"]["a-extract"]["runs"]
    assert all(not row["eligible"] for row in rows)
    assert [row["invalid_n"] for row in rows[:4]] == [3] * 4
    assert all(row["status"] == "not_evaluated" for row in rows[4:])


def test_explicit_approval_ranks_failed_a_without_rewriting_quality(grid):
    _remove_a3(grid)
    for epoch in (1, 2):
        _invalidate(grid, "a-extract", epoch, 3)
    pins = {str(path): hash_file(path) for path in grid.captures.values() if path.exists()}
    result = scoped_select.build(root=grid.root, resamples=20, **_disposition(grid), **_approval(grid))
    chosen = result["tracks"]["a"]
    assert chosen["epochs"] == 1 and chosen["request_options"]["reasoning_effort"] == "medium"
    assert chosen["gate_status"] == "failed" and chosen["eligible"] is False and chosen["exploratory"] is True
    assert chosen["invalid_n"] == chosen["empty_n"] == 3
    assert result["reports"]["a-extract"]["status"] == "no_eligible_candidate"
    assert all(hash_file(path) == digest for path, digest in pins.items())


@pytest.mark.parametrize("field,value", [("id", "Q63"), ("answered_by", "agent_b"),
                                         ("status", "open"), ("decision", "denied")])
def test_unanswered_or_wrong_authority_is_rejected(grid, field, value):
    args = _approval(grid)
    path = grid.root / args["failed_a_approval"]
    content = run.read(path)
    content[field] = value
    run.save(path, content)
    args["failed_a_approval_sha256"] = hash_file(path)
    with pytest.raises(ValueError, match="explicit answered Q64"):
        scoped_select.build(root=grid.root, resamples=20, **args)


def test_partial_a3_is_reported_but_not_ranked(grid):
    _remove_a3(grid, efforts=("high",))
    result = scoped_select.build(root=grid.root, resamples=20, **_disposition(grid))
    medium, high = result["reports"]["a-extract"]["runs"][-2:]
    assert medium["status"] == high["status"] == "not_evaluated"
    assert medium["available_completed_configuration"]["validation_n"] == 200
    assert medium["available_completed_configuration"]["primary_value"] == 1
    assert "available_completed_configuration" not in high
    assert not medium["chosen_for_measurement"] and not high["chosen_for_measurement"]
    assert len(result["validation_inputs"]) == 11


def test_changed_disposition_evidence_or_completed_a3_cannot_be_ignored(grid):
    args = _disposition(grid)
    with pytest.raises(ValueError, match="complete captures"):
        scoped_select.build(root=grid.root, resamples=20, **args)
    _remove_a3(grid)
    run.save(grid.root / "evidence/round2/o20-a3-failure.json", {"status": "changed"})
    with pytest.raises(ValueError, match="SHA-256"):
        scoped_select.build(root=grid.root, resamples=20, **args)


def test_immutable_scoped_selection_cannot_be_overwritten(grid):
    result = scoped_select.write(root=grid.root, resamples=20)
    changed = deepcopy(result)
    changed["status"] = "tampered"
    run.save(grid.root / "evidence/round2/o20-selection.json", changed)
    with pytest.raises(ValueError, match="overwrite immutable"):
        scoped_select.write(root=grid.root, resamples=20)


def test_b_only_selection_never_reads_a_and_rebuilds_exact_scope(grid, monkeypatch):
    _remove_a3(grid)
    original_candidate = scoped_select.select.validation_candidate
    original_loader = scoped_select.evaluate.load_records
    observed = []

    def candidate(spec, pack, epochs, options, *, root):
        assert pack == "b-code"
        observed.append((pack, epochs, options["reasoning_effort"]))
        return original_candidate(spec, pack, epochs, options, root=root)

    def loader(pack, split, *args, **kwargs):
        assert pack == "b-code" and split == "val"
        return original_loader(pack, split, *args, **kwargs)

    monkeypatch.setattr(scoped_select.select, "validation_candidate", candidate)
    monkeypatch.setattr(scoped_select.evaluate, "load_records", loader)
    result = scoped_select.write(root=grid.root, packs=["b-code"])
    assert result["packs"] == ["b-code"] and set(result["tracks"]) == {"b"}
    assert set(result["reports"]) == {"b-code"} and len(result["validation_inputs"]) == 6
    assert result["a3_disposition"] is None and result["approval"] is None
    assert (grid.root / "evidence/round2/o20-b-code-selection.json").is_file()
    assert not (grid.root / "evidence/round2/o20-selection.json").exists()
    assert scoped_select.check(result, root=grid.root) == result
    assert set(observed) == {("b-code", epoch, effort) for epoch in (1, 2, 3) for effort in ("medium", "high")}
    changed = deepcopy(result)
    changed["packs"] = ["a-extract", "b-code"]
    changed["selection_sha256"] = canonical_hash({k: v for k, v in changed.items() if k != "selection_sha256"})
    with pytest.raises(ValueError, match="exactly its declared packs"):
        scoped_select.check(changed, root=grid.root)


def test_a_only_selection_keeps_its_bounded_disposition_and_approval_rules(grid):
    _remove_a3(grid)
    for epoch in (1, 2):
        _invalidate(grid, "a-extract", epoch, 3)
    result = scoped_select.write(root=grid.root, packs=["a-extract"], resamples=20,
                                 **_disposition(grid), **_approval(grid))
    assert result["packs"] == ["a-extract"] and set(result["tracks"]) == {"a"}
    assert set(result["reports"]) == {"a-extract"} and len(result["validation_inputs"]) == 4
    assert result["tracks"]["a"]["gate_status"] == "failed"
    assert result["tracks"]["a"]["epochs"] == 1
    assert (grid.root / "evidence/round2/o20-a-extract-selection.json").is_file()


@pytest.mark.parametrize("packs", [[], ["a-code"], ["b-code", "b-code"], "b-code", [None]])
def test_invalid_pack_scopes_are_rejected_before_data_reads(grid, packs):
    with pytest.raises(ValueError, match="distinct O20 pilot packs"):
        scoped_select.build(root=grid.root, packs=packs)


def test_b_only_receipt_cannot_claim_failed_a_authority(grid):
    with pytest.raises(ValueError, match="only when selecting a-extract"):
        scoped_select.build(root=grid.root, packs=["b-code"], **_approval(grid))
