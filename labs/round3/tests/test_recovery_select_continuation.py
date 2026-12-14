"""Selector boundaries for independently rebuilt continuation candidates.

Raw continuation verification has its own end-to-end fixtures. These tests
exercise its selector handoff, real terminal-grid checks, scoring and ranking
without duplicating thousands of on-disk raw-response fixture files.
"""
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace

import pytest

from labs.round3 import recovery_select as select, validation_resume
from labs.round3.tests.test_recovery_select import world
from labs.round3.tests.test_recovery_validation import setup
from labs.round3.tests.test_evaluate import record, response


@pytest.fixture
def selection_world(tmp_path, monkeypatch):
    contract, originals, recoveries = world()
    spec = setup()[0]
    records = [record(index, gold={"f0": index}) for index in range(300)]
    files = {name: ("# frozen " + name).encode() for name in (*select.SOURCES, select.CONTINUATION_SOURCE)}
    calls, rebuilt, values = [], {}, []
    monkeypatch.setattr(select.recovery, "_committed", lambda root, name: files[name])
    monkeypatch.setattr(select.evaluate, "registration", lambda *a, **kw: deepcopy(spec))
    monkeypatch.setattr(select.evaluate, "_registration_reference", lambda *a: contract["original_preregistration_sha256"])
    monkeypatch.setattr(select.evaluate, "load_validation", lambda *a, **kw: deepcopy(records))
    def pool(pack, *, root):
        assert pack == "a-extract" and root == tmp_path
        return {"contract": contract, "pool": select.validate_terminal_pool(originals, recoveries, contract),
            "receipt_sha256": {},
            "source_sha256": {name: hashlib.sha256(files[name]).hexdigest() for name in select.SOURCES}}
    monkeypatch.setattr(select, "load_terminal_pool", pool)
    def candidate(epoch, *, invalid=0, wrong=0, continued=False):
        cid = f"a-extract-e{epoch}-lr03-bs1-r1"
        outcome = recoveries[cid]["terminal"]
        rows = []
        for index, rec in enumerate(records):
            prediction = deepcopy(rec["gold"])
            if index < wrong:
                prediction["f0"] = -1
            ans = response("" if index < invalid else prediction, sample_id="fixture-" + str(index))
            raw = {"path": f"evidence/round3/recovery/bs1-r1/validation/{cid}/sample0/{index}.json",
                "sha256": "d" * 64, "response_sha256": select.canonical_hash(ans)}
            rows.append(select.evaluate.score_response(rec, ans, raw))
        result = {"schema_version": 1, "task": "T83", "candidate_id": cid, "pack": "a-extract",
            "epochs": epoch, "learning_rate_multiplier": .3, "job_id": outcome["id"],
            "model": outcome["fine_tuned_model"], "status": "complete", "failure": None,
            "batch_size": 1, "selection_pool": "bs1-r1-only", "amendment_sha256": contract["amendment_sha256"],
            "recovery_contract_sha256": contract["contract_sha256"], "rows": rows,
            "rows_sha256": select.canonical_hash(rows), "capture_plan_reference": None,
            "failure_reference": None, "summary": select.evaluate.summarize(rows)}
        if continued:
            prefix = f"evidence/round3/recovery/bs1-r1/validation/{cid}/continuations/epoch-{epoch}-resume/"
            result.update(continuation_reference={"path": prefix + "registration.json", "sha256": "a" * 64},
                continuation_segment_reference={"path": prefix + "segment-plan.json", "sha256": "b" * 64})
        result["candidate_sha256"] = select.canonical_hash(result)
        rebuilt[cid] = deepcopy(result)
        return result
    def plain_rebuild(**kwargs):
        result = rebuilt[kwargs["candidate_id"]]
        if "continuation_reference" in result:
            raise AssertionError("Continued proof must not use the old single-plan verifier")
        calls.append(("plain", kwargs["candidate_id"]))
        return deepcopy(result)
    def continued_rebuild(registration, segment, *, root):
        matching = [value for value in rebuilt.values()
            if value.get("continuation_reference") == registration and value.get("continuation_segment_reference") == segment]
        assert len(matching) == 1 and root == tmp_path
        calls.append(("continued", matching[0]["candidate_id"]))
        return deepcopy(matching[0])
    monkeypatch.setattr(select.evaluate, "build_candidate", plain_rebuild)
    monkeypatch.setattr(validation_resume, "build_candidate", continued_rebuild)
    return SimpleNamespace(root=tmp_path, spec=spec, contract=contract, originals=originals,
        recoveries=recoveries, records=records, candidate=candidate, rebuilt=rebuilt, files=files,
        calls=calls, continued_rebuild=continued_rebuild)


def selected(world, values):
    return select.select_candidates(values, "a-extract", root=world.root, resamples=80)


def test_continuation_handoff_retains_invalid_gate_full_grid_and_fewest_epoch_tie(selection_world):
    w = selection_world
    values = [w.candidate(1, continued=True), w.candidate(2, invalid=2), w.candidate(3, invalid=3)]
    result = selected(w, values)
    choice = result["selections"]["a-extract"]
    assert choice["selected_candidate_id"] == values[0]["candidate_id"]
    assert [row["eligible"] for row in choice["runs"]] == [True, True, False]
    assert [row["validation_n"] for row in choice["runs"]] == [300, 300, 300]
    assert w.calls == [("continued", values[0]["candidate_id"]),
        ("plain", values[1]["candidate_id"]), ("plain", values[2]["candidate_id"])]
    assert len(choice["original_outcomes"]) == 3
    assert result["source_sha256"][select.CONTINUATION_SOURCE] == hashlib.sha256(w.files[select.CONTINUATION_SOURCE]).hexdigest()


def test_plain_grid_preserves_existing_verifier_and_source_set(selection_world):
    w = selection_world
    values = [w.candidate(epoch) for epoch in (1, 2, 3)]
    result = selected(w, values)
    assert set(result["source_sha256"]) == set(select.SOURCES)
    assert all(kind == "plain" for kind, _ in w.calls)


@pytest.mark.parametrize("defect", ["half", "none", "wrong_candidate", "different_operation", "traversal", "hash"])
def test_malformed_continuation_never_falls_back_to_plain_verifier(selection_world, defect):
    w = selection_world
    values = [w.candidate(epoch, continued=epoch == 1) for epoch in (1, 2, 3)]
    candidate = values[0]
    if defect == "half": del candidate["continuation_segment_reference"]
    elif defect == "none": candidate["continuation_reference"] = None
    elif defect == "wrong_candidate":
        candidate["continuation_reference"]["path"] = candidate["continuation_reference"]["path"].replace("-e1-", "-e2-")
    elif defect == "different_operation":
        candidate["continuation_segment_reference"]["path"] = candidate["continuation_segment_reference"]["path"].replace("epoch-1", "epoch-2")
    elif defect == "traversal": candidate["continuation_reference"]["path"] += "/../registration.json"
    else: candidate["continuation_reference"]["sha256"] = "not-a-file-hash"
    with pytest.raises(ValueError, match="Continuation|continuation"):
        selected(w, values)
    assert w.calls == []


def test_failed_candidate_cannot_use_continuation_proof(selection_world):
    candidate = selection_world.candidate(1, continued=True)
    candidate["status"] = "failed"
    with pytest.raises(ValueError, match="complete candidate"):
        select._continuation_references(candidate)


def test_changed_scores_require_exact_rebuild_even_with_recomputed_candidate_hash(selection_world):
    w = selection_world
    values = [w.candidate(epoch, continued=epoch == 1) for epoch in (1, 2, 3)]
    values[0]["rows"][0]["record_exact"] = 0
    values[0]["rows_sha256"] = select.canonical_hash(values[0]["rows"])
    values[0]["candidate_sha256"] = select.canonical_hash({k: v for k, v in values[0].items() if k != "candidate_sha256"})
    with pytest.raises(ValueError, match="does not reproduce"):
        selected(w, values)


@pytest.mark.parametrize("defect", ["missing_epoch", "missing_row", "duplicate_row", "cancelled_original"])
def test_continuation_cannot_relax_complete_pool_or_case_requirements(selection_world, defect):
    w = selection_world
    values = [w.candidate(epoch, continued=epoch == 1) for epoch in (1, 2, 3)]
    if defect == "missing_epoch": values.pop()
    elif defect == "missing_row": values[0]["rows"].pop()
    elif defect == "duplicate_row": values[0]["rows"][0] = deepcopy(values[0]["rows"][1])
    else: w.originals["a-extract-e3-lr03"]["terminal"]["status"] = "cancelled"
    with pytest.raises(ValueError):
        selected(w, values)
    assert w.calls == []


def test_uncommitted_or_changed_continuation_verifier_blocks_selection(selection_world, monkeypatch):
    w = selection_world
    values = [w.candidate(epoch, continued=epoch == 1) for epoch in (1, 2, 3)]
    original_committed = select.recovery._committed
    def uncommitted(root, name):
        if name == select.CONTINUATION_SOURCE: raise ValueError("uncommitted continuation verifier")
        return original_committed(root, name)
    monkeypatch.setattr(select.recovery, "_committed", uncommitted)
    with pytest.raises(ValueError, match="uncommitted continuation"):
        selected(w, values)
    assert w.calls == []
    monkeypatch.setattr(select.recovery, "_committed", original_committed)
    def source_change(registration, segment, *, root):
        result = w.continued_rebuild(registration, segment, root=root)
        w.files[select.CONTINUATION_SOURCE] += b"# changed"
        return result
    monkeypatch.setattr(validation_resume, "build_candidate", source_change)
    with pytest.raises(ValueError, match="implementation changed"):
        selected(w, values)


def test_publication_binds_conditional_verifier_and_unchanged_grid(selection_world):
    w = selection_world
    values = [w.candidate(epoch, continued=epoch == 1) for epoch in (1, 2, 3)]
    for candidate in values:
        target = w.root / f"evidence/round3/recovery/bs1-r1/validation/{candidate['candidate_id']}/candidate.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(candidate), encoding="utf-8")
    reference, result = select.publish("a-extract", root=w.root, enable_check=lambda root: None)
    receipt_path = (w.root / reference["path"]).with_name("a-extract-publication.json")
    receipt = json.loads(receipt_path.read_bytes())
    assert receipt["source_sha256"] == result["source_sha256"]
    assert select.CONTINUATION_SOURCE in receipt["source_sha256"]
    assert receipt["heldout_opened"] is False and result["heldout_eligible"]
