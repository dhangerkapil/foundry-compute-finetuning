"""T107 reuses first-dispatch capture and preserves disjoint historical outcomes."""
from copy import deepcopy
import hashlib
import json
import subprocess

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round3 import validation_resume as v
from labs.round3.tests.test_evaluate import record
from labs.round3.tests.test_validation_resume import world


def origin(label, rows):
    plan = {"identity": {"deployment": "fsi-" + label}}
    return label, {"plan_reference": {"path": label + "/plan.json", "sha256": "a" * 64}}, plan, rows


def item(name, response):
    return {"intent_reference": {"path": name + "/intent.json", "sha256": "b" * 64},
            "raw_reference": {"path": name + "/response.json", "sha256": "c" * 64} if response is not None else None,
            "response": response}


def test_multi_origin_union_preserves_error_closure_and_sample_order():
    records = [record(i) for i in range(300)]
    error = item("error", {"error": {"type": "APITimeoutError"}, "output": None})
    unknown = item("unknown", None)
    origins = [origin("original", {(0, 0): item("first", {"output": "first"})}),
               origin("cont1", {(0, 2): error, (0, 85): unknown}),
               origin("cont3", {(1, 5): item("later", {"output": "later"})})]
    slots = v._t107_join(records, origins, {"intent_reference": unknown["intent_reference"]})
    assert len(slots) == 600
    assert sum(s["source"] == "new" for s in slots) == 596
    assert slots[2]["source"] == "prior"
    assert slots[2]["response_sha256"] == canonical_hash(error["response"])
    assert slots[85]["source"] == "closure" and "raw_reference" not in slots[85]
    assert slots[305]["origin"] == "cont3"
    assert slots[0]["identity_sha256"] != slots[2]["identity_sha256"]


@pytest.mark.parametrize("problem", ["overlap", "unknown", "out_of_grid"])
def test_invalid_retained_union_cannot_become_a_new_request(problem):
    records = [record(i) for i in range(300)]
    first = origin("original", {(0, 0): item("first", {"output": "first"})})
    key = (0, 0) if problem == "overlap" else (2, 0) if problem == "out_of_grid" else (0, 1)
    second = origin("cont1", {key: item("second", None if problem == "unknown" else {"output": "second"})})
    with pytest.raises((ValueError, v.infer.PendingInferenceError)):
        v._t107_join(records, [first, second])


def journal_origin(world):
    refs = []
    for index in (0, 1):
        for kind in ("intents", "responses"):
            refs.extend(v.reference(p, world.root) for p in sorted(
                (world.layout["validation_public"] / f"sample{index}" / kind).glob("*.json")))
    return {"plan_reference": v.reference(world.layout["validation_public"] / "plan.json", world.root),
            "journal_sha256": canonical_hash(refs), "response_n": 3, "unresolved_n": 0}


def test_predecessor_journal_keeps_exact_original_contract(world):
    frozen = journal_origin(world)
    files = {}
    rows = v._t107_journal(frozen, world.records, world.old_plan, world.root, files)
    assert set(rows) == {(0, 0), (0, 2), (0, 4)} and len(files) == 6
    changed = deepcopy(world.old_plan)
    changed["identity"]["deployment"] = "fsi-replacement"
    with pytest.raises(ValueError):
        v._t107_journal(frozen, world.records, changed, world.root, {})


def test_changed_predecessor_inventory_or_local_archive_fails(world):
    frozen = journal_origin(world)
    changed = {**frozen, "journal_sha256": "0" * 64}
    with pytest.raises(ValueError, match="inventory"):
        v._t107_journal(changed, world.records, world.old_plan, world.root, {})
    path = next((world.layout["validation_local"] / "sample0/responses").glob("*.json"))
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Unarchived"):
        v._t107_journal(frozen, world.records, world.old_plan, world.root, {})


def closure_fixture(monkeypatch):
    row = record(85, pack="b-extract")
    slot = {"sample_index": 0, "ordinal": 85, "record_id": row["id"], "binding_sha256": row["binding_sha256"]}
    monkeypatch.setattr(v, "T107_CLOSURE_SLOT", slot)
    closure = {"kind": "round3-validation-dispatch-closure", "task": "T83",
        "candidate_id": "b-extract-e1-lr03-bs1-r1", "operation_id": "b-extract-e1-cont1",
        "decision_id": "Q99", "permitted_successor_operation_id": "b-extract-e1-cont2", "slot": slot,
        "permanent": True, "request_replay_permitted": False, "excluded_from_missing_set": True,
        "counts_as_filled_grid_position": True, "response_envelope_created": False,
        "disposition": "dispatched, outcome and usage unknown", "service_response": None,
        "service_response_reference": None, "service_usage": None, "service_latency_seconds": None,
        "service_finish_reason": None, "scoring_disposition": {"kind": "decision-authorized-error",
            "invalid": 1, "request_error": 1, "empty": 0, "answer_credit": 0}}
    closure["closure_sha256"] = canonical_hash(closure)
    return row, closure


def test_closure_scoring_never_manufactures_an_answer(monkeypatch):
    row, closure = closure_fixture(monkeypatch)
    scored = v._t107_score_closure(row, closure, v.T107_CLOSURE)
    assert (scored["invalid"], scored["request_error"], scored["empty"]) == (1, 1, 0)
    assert scored["response"] is None and scored["raw_reference"] is None
    assert scored["record_exact"] == scored["field_f1"] == 0
    summary = v._t107_summarize([scored], closure, v.T107_CLOSURE)["overall"]
    assert summary["dispatch_closure_n"] == 1 and summary["service_response_n"] == 0
    assert summary["measured_telemetry"]["total_tokens"]["unknown_n"] == 1
    closure["service_response"] = {"output": "invented"}
    closure["closure_sha256"] = canonical_hash({k: val for k, val in closure.items() if k != "closure_sha256"})
    with pytest.raises(ValueError, match="permanent Q99"):
        v._t107_score_closure(row, closure, v.T107_CLOSURE)


def test_t107_uses_existing_missing_only_capture_and_never_retries(world, monkeypatch):
    value, registration_ref = world.prepare()
    identity, intent, segment_ref = world.fresh_host(value, registration_ref)
    plan = v.checked(segment_ref, world.root)
    plan["slots"] = plan["slots"][:1]
    value.update(kind=v.T107_KIND, execution_owner="T107", predecessor_registrations=[], remaining_requests=1)
    monkeypatch.setattr(v, "T107_OPERATIONS", {world.cid: world.op})
    monkeypatch.setattr(v, "load", lambda *a, **kw: value)
    monkeypatch.setattr(v, "_segment", lambda *a, **kw: plan)
    kwargs = {"root": world.root, "concurrency": 1, "client": object(), "enable_check": lambda root: None,
              "identity_reader": lambda *a, **kw: identity}
    receipt = v._capture(world.settings, registration_ref, segment_ref, **kwargs)
    assert receipt["n"] == 1 and len(world.calls) == 1
    assert world.calls[0]["record_id"] == world.records[1]["id"]
    assert receipt["kind"] == v.T107_KIND + "-capture"
    with pytest.raises(ValueError, match="use verify"):
        v._capture(world.settings, registration_ref, segment_ref, **kwargs)
    assert len(world.calls) == 1
    assert b"<!-- T107 validation continuation" in (world.root / "evidence/SPEND.md").read_bytes()


def test_historical_source_is_an_exact_nonexecuted_git_blob(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-c", "core.autocrlf=false", *args], cwd=tmp_path).decode().strip()
    git("init", "--quiet")
    path = tmp_path / "labs/round3/old.py"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"raise RuntimeError('must not execute')\n")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    git("add", "labs/round3/old.py")
    git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "--quiet", "-m", "source")
    commit = git("rev-parse", "HEAD")
    v._t107_sources(tmp_path, {commit + ":labs/round3/old.py": digest})
    with pytest.raises(ValueError, match="bytes differ"):
        v._t107_sources(tmp_path, {commit + ":labs/round3/old.py": "0" * 64})
    with pytest.raises(ValueError, match="fixed commit"):
        v._t107_sources(tmp_path, {"HEAD:labs/round3/old.py": digest})
