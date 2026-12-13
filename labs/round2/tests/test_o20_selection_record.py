"""Q66 annotations preserve the validation selector and authority verbatim."""
from copy import deepcopy
import json

import pytest

from labs.round2 import o20_selection_record as m


@pytest.fixture
def world(tmp_path, monkeypatch):
    authority = tmp_path / "q66.json"
    answer = {"id": "Q66", "task": "T78", "status": "answered", "answered_by": "copilot",
              "answer": "Confirmed. It does not change the frozen pre-registered field F1 scorer. Strict sensitivity is never used for selection."}
    authority.write_text(json.dumps(answer), encoding="utf-8")
    core = {"status": "selected_for_measurement", "packs": list(m.run.PILOTS),
            "tracks": {"a": {"candidate_id": "fixture-a"}, "b": {"candidate_id": "fixture-b"}},
            "reports": {"fixture": "unchanged raw validation summary"}}
    core["selection_sha256"] = m.canonical_hash(core)
    calls = []
    def build(**kwargs):
        calls.append(("build", kwargs))
        return deepcopy(core)
    def check(value, *, root):
        calls.append(("check", deepcopy(value)))
        if value != core:
            raise ValueError("core selection changed")
        return value
    monkeypatch.setattr(m.scoped_select, "build", build)
    monkeypatch.setattr(m.scoped_select, "check", check)
    kwargs = {"root": tmp_path, "metric_clarification": "q66.json",
              "metric_clarification_sha256": m.hash_file(authority)}
    return tmp_path, core, calls, kwargs


def test_annotation_preserves_core_hash_ranking_and_scorer(world):
    root, core, calls, kwargs = world
    record = m.build(**kwargs)
    assert record["tracks"] == core["tracks"] and record["reports"] == core["reports"]
    assert record["core_selection_sha256"] == core["selection_sha256"]
    assert record["selection_sha256"] != core["selection_sha256"]
    assert record["metric_clarification"]["changes_selection"] is False
    assert "never used for selection" in record["metric_clarification"]["strict_sensitivity"]
    assert calls == [("build", {"root": root})]
    assert m.check(record, root=root) == record
    assert calls[-1] == ("check", core)


def test_changed_choice_cannot_hide_behind_a_new_annotation_hash(world):
    root, core, calls, kwargs = world
    record = m.build(**kwargs)
    record["tracks"]["a"]["candidate_id"] = "different-candidate"
    record.pop("selection_sha256")
    record["selection_sha256"] = m.canonical_hash(record)
    with pytest.raises(ValueError, match="core selection changed"):
        m.check(record, root=root)


def test_q66_receipt_is_bound_by_exact_file_hash(world):
    root, core, calls, kwargs = world
    record = m.build(**kwargs)
    (root / "q66.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="SHA-256 binding"):
        m.check(record, root=root)


@pytest.mark.parametrize("field,value", [("status", "open"), ("answered_by", "agent_b"), ("id", "Q64")])
def test_unanswered_or_different_authority_is_rejected(world, field, value):
    root, core, calls, kwargs = world
    path = root / "q66.json"
    answer = json.loads(path.read_text(encoding="utf-8"))
    answer[field] = value
    path.write_text(json.dumps(answer), encoding="utf-8")
    kwargs["metric_clarification_sha256"] = m.hash_file(path)
    with pytest.raises(ValueError, match="answered Q66 authority"):
        m.build(**kwargs)
    assert not calls


def test_wrapper_writes_once_and_never_changes_selector_sources(world):
    root, core, calls, kwargs = world
    record = m.write(**kwargs)
    assert m.write(**kwargs) == record
    path = root / "evidence/round2/o20-selection.json"
    assert json.loads(path.read_text(encoding="utf-8")) == record
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="overwrite immutable"):
        m.write(**kwargs)


def test_wrapper_does_not_accept_different_ranking_parameters(world):
    root, core, calls, kwargs = world
    with pytest.raises(ValueError, match="preserves the default"):
        m.build(**kwargs, resamples=20)
    assert not calls
