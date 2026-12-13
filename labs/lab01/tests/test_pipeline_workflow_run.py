"""Named workflow repeats remain bound to one journal and do not replace base evidence."""
from copy import deepcopy

import pytest

from labs.lab01 import pipeline
from labs.lab01.tests.test_pipeline import lines, pipeline_fixture, put, workflow_fixture

REAL_WAIT_FOR_GATE = pipeline.wait_for_gate


def repeat_evidence(workflow_fixture):
    cfg, identity, deadline, cache, rows, evidence = workflow_fixture
    repeat = evidence.with_name("base-mc6c")
    source = pipeline.read(evidence / "summary.json")
    source["manifest"]["run"] = "base-mc6c"
    put(repeat / "summary.json", source)
    (repeat / "cases.jsonl").write_bytes((evidence / "cases.jsonl").read_bytes())
    repeat_cache = cache.parent.with_name("base-mc6c") / "calls.jsonl"
    lines(repeat_cache, rows)
    return cfg, identity, deadline, repeat_cache, repeat


def test_selected_repeat_uses_its_own_evidence_and_cache(workflow_fixture):
    cfg, identity, deadline, _, repeat = repeat_evidence(workflow_fixture)
    result = pipeline.checked_workflow(cfg, "3a", identity, deadline, "base-mc6c")
    assert result["successful_unique_calls"] == 218
    assert result["summary"] == "evidence/lab03a/base-mc6c/summary.json"
    # The original recorded baseline remains available through the unchanged default API.
    original = pipeline.checked_workflow(cfg, "3a", identity, deadline)
    assert original["summary"] == "evidence/lab03a/base/summary.json"
    assert pipeline.read(repeat.with_name("base") / "summary.json")["manifest"]["run"] == "base"


@pytest.mark.parametrize("change", ["manifest_run", "cache_deployment", "missing_selected_run"])
def test_repeat_refuses_wrong_run_or_changed_cache_without_falling_back(workflow_fixture, change):
    cfg, identity, deadline, cache, evidence = repeat_evidence(workflow_fixture)
    if change == "manifest_run":
        source = pipeline.read(evidence / "summary.json")
        source["manifest"]["run"] = "base"
        put(evidence / "summary.json", source)
    elif change == "cache_deployment":
        rows = deepcopy(workflow_fixture[4])
        rows[0]["deployment"] = "different-creation"
        lines(cache, rows)
    selected = "missing-repeat" if change == "missing_selected_run" else "base-mc6c"
    with pytest.raises((ValueError, FileNotFoundError)):
        pipeline.checked_workflow(cfg, "3a", identity, deadline, selected)
    assert pipeline.checked_workflow(cfg, "3a", identity, deadline)["successful_unique_calls"] == 218


@pytest.mark.parametrize("name", ["", ".", "..", "../base", "a/b", "a\\b", "a:b", "base ", "a" * 65,
                                  "nul", "con", "com1", "lpt9"])
def test_workflow_run_refuses_paths_and_windows_devices(name):
    with pytest.raises(ValueError, match="safe lowercase run name"):
        pipeline.workflow_run_name(name)


def test_nondefault_run_is_bound_propagated_and_cannot_change_on_resume(pipeline_fixture, monkeypatch):
    args, _, identity, order = pipeline_fixture
    args.workflow_run = "base-mc6c"
    selected = []

    def gate(*unused, **kwargs):
        selected.append(kwargs["workflow_run"])
        return {"identity": identity, "workflow_run": kwargs["workflow_run"]}

    monkeypatch.setattr(pipeline, "wait_for_gate", gate)
    pipeline.run_pipeline(args)
    assert selected == ["base-mc6c"]
    assert pipeline.read(args.journal)["binding"]["workflow_run"] == "base-mc6c"
    pipeline.run_pipeline(args)
    assert selected == ["base-mc6c"]  # The saved gate is reused without a new evaluation.
    for changed in ("base", "another-repeat"):
        args.workflow_run = changed
        order.clear()
        with pytest.raises(ValueError, match="Pipeline journal belongs to another"):
            pipeline.run_pipeline(args)
        assert order == []


def test_explicit_default_reuses_legacy_journal_without_new_binding_key(pipeline_fixture):
    args, _, _, order = pipeline_fixture
    pipeline.run_pipeline(args)  # Old caller has no workflow_run attribute.
    assert "workflow_run" not in pipeline.read(args.journal)["binding"]
    args.workflow_run = "base"
    order.clear()
    pipeline.run_pipeline(args)
    assert order == ["notice", "release", "finalize"]
    assert "workflow_run" not in pipeline.read(args.journal)["binding"]


def test_gate_propagates_repeat_name_to_both_workflow_checks(pipeline_fixture, monkeypatch):
    args, receipt, identity, _ = pipeline_fixture
    put(pipeline.ROOT / "evidence/lab01/baseline-complete.json", {
        "baseline_incarnation_sha256": pipeline.canonical_hash(identity), "admissions": "not_requested",
        "packs": list(pipeline.live.PACKS), "coding_sweeps": ["a-code", "b-code"]})
    monkeypatch.setattr(pipeline, "checked_pattern_baselines", lambda *args: {})
    calls = []

    def checked(settings, lab, actual_identity, deadline, workflow_run="base"):
        calls.append((lab, workflow_run))
        assert actual_identity == identity and deadline == pipeline.when(receipt["delete_by"])
        return {"run": workflow_run}

    monkeypatch.setattr(pipeline, "checked_workflow", checked)
    gate = REAL_WAIT_FOR_GATE(None, args.baseline_receipt, identity, workflow_run="base-mc6c",
                             sleep=lambda _: pytest.fail("complete gate should not wait"))
    assert calls == [("3a", "base-mc6c"), ("3b", "base-mc6c")]
    assert gate["workflow_run"] == "base-mc6c"


def test_direct_pipeline_rejects_unsafe_run_before_any_operation(pipeline_fixture, monkeypatch):
    args, _, _, _ = pipeline_fixture
    args.workflow_run = "../base"
    monkeypatch.setattr(pipeline, "enabled", lambda: pytest.fail("performed an operation before validation"))
    with pytest.raises(ValueError, match="safe lowercase run name"):
        pipeline.run_pipeline(args)
