"""Fixture-only held-out admission tests; never open repository held-out items."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round3 import evaluate as ev
from labs.round3 import heldout as ho


@pytest.fixture
def world(tmp_path, monkeypatch):
    pack = "a-code"
    def write(relative, value, *, lines=False, text=False):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = value if text else ("\n".join(json.dumps(v) for v in value) if lines else json.dumps(value))
        path.write_text(raw, encoding="utf-8")
        return {"path": relative, "sha256": ev.digest(path)}
    spec = {"task": "T83", "epochs": [1, 2, 3], "learning_rate_multiplier": 0.3,
            "selection": {"n_per_pack": 300}, "inputs": {p: {} for p in ev.PACKS},
            "request_options": {p: {"reasoning_effort": "medium" if p.endswith("extract") else "high",
                "max_completion_tokens": 8192, "temperature": 1} for p in ev.PACKS},
            "baseline_design_evidence": {pack: {"subtasks": {"mcc": {"code_exact": {
                "value": 1.0, "designation": "control: no gain expected"}}}}}}
    spec["inputs"][pack] = {"subtask_counts": {"val": {"mcc": 300}}}
    reg = write("evidence/round3/preregistration.json", spec)
    candidates, refs, runs = [], [], []
    for epoch in (1, 2, 3):
        cid = f"{pack}-e{epoch}-lr03"
        candidate = {"candidate_id": cid, "model": f"r3-model-{epoch}", "job_id": f"ftjob-{epoch}"}
        candidate["candidate_sha256"] = canonical_hash(candidate)
        candidates.append(candidate)
        write(f"evidence/round3/validation/{cid}/candidate.json", candidate)
        refs.append({"candidate_id": cid, "sha256": candidate["candidate_sha256"]})
        runs.append({"candidate_id": cid, "epochs": epoch, "status": "complete", "eligible": True,
                     "invalid_n": 0, "validation_n": 300, "model": candidate["model"], "job_id": candidate["job_id"]})
    selection = {"task": "T83", "split": ev.SPLIT,
        "preregistration_sha256": reg["sha256"], "preregistration_content_sha256": canonical_hash(spec),
        "candidate_references": refs, "selections": {pack: {"status": "selected",
            "selected_candidate_id": runs[0]["candidate_id"], "selected": runs[0], "runs": runs,
            "request_options": spec["request_options"][pack]}}}
    selection["selection_sha256"] = canonical_hash(selection)
    sel_ref = write("evidence/round3/selection.json", selection)
    # Selection's detailed scoring/lineage has its own exhaustive tests. This
    # module tests the admission boundary with a deterministic verifier stub.
    monkeypatch.setattr(ev, "select_candidates", lambda candidates, spec, root: selection)
    for source in ho.SOURCES:
        write(source, "# frozen fixture " + source, text=True)
    old_schema = {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"], "additionalProperties": False}
    new_schema = {"type": "object", "properties": {"code": {"type": "array", "items": {"type": "string"}}},
                  "required": ["code"], "additionalProperties": False}
    old_schema_ref = write(f"data/schemas/{pack}.mcc.schema.json", old_schema)
    old_prompt_ref = write(f"data/prompts/{pack}.mcc.system.txt", "old scalar prompt\n", text=True)
    write(f"data/schemas/round3/{pack}.mcc.schema.json", new_schema)
    write(f"data/prompts/round3/{pack}.mcc.system.txt", "new packet prompt\n", text=True)
    def datasets(*, sealed_n=100, test_n=300, sealed_meta=None, sealed_prompt="new packet prompt"):
        def rows(n, split, prompt, gold):
            metas = [{"id": f"fixture-{split}-{i}", "pack": pack, "split": split, "subtask": "mcc", "target": gold} for i in range(n)]
            chats = [{"messages": [{"role": "system", "content": prompt},
                      {"role": "user", "content": f"Invented fixture {i}"},
                      {"role": "assistant", "content": json.dumps(gold)}]} for i in range(n)]
            return chats, metas
        old_chats, old_meta = rows(test_n, "test", "old scalar prompt", {"code": "A"})
        new_chats, new_meta = rows(sealed_n, "sealed-v3", sealed_prompt, {"code": ["A"]})
        if sealed_meta:
            new_meta = [sealed_meta(dict(m)) for m in new_meta]
        old_files = {}
        for name, value in (("test.jsonl", old_chats), ("test.meta.jsonl", old_meta)):
            old_files[name] = write(f"data/packs/{pack}/{name}", value, lines=True)["sha256"]
        old_files[f"../../schemas/{pack}.mcc.schema.json"] = old_schema_ref["sha256"]
        old_files[f"../../prompts/{pack}.mcc.system.txt"] = old_prompt_ref["sha256"]
        write(f"data/packs/{pack}/manifest.json", {"pack": pack, "counts": {"test": {"total": 300}}, "sha256": old_files})
        index = []
        for name, value in (("src.jsonl", [{"synthetic": True}]), ("sealed.jsonl", new_chats), ("sealed.meta.jsonl", new_meta)):
            ref = write(f"data/packs/{pack}/sealed-v3/{name}", value, lines=True)
            index.append(f"{ref['sha256']}  {ref['path']}")
        write("data/packs/SEALED-V3.sha256", "\n".join(index), text=True)
    datasets()
    history = write("evidence/round1-report.json", {"model": "historical-model", "measured": True})
    def ready(name, role):
        return {"status": "ready", "serving": "managed" if role == "base-managed" else "serverless",
                "delete_by": "2099-01-01T00:00:00+00:00", "identity": {"deployment": "fsi-" + role,
                "created_at": "2026-12-13T00:00:00Z", "model": {"name": name},
                "account_sha256": "a" * 64, "endpoint_sha256": "b" * 64}}
    models = {"base-managed": ready("gpt-oss-20b", "base-managed"),
              "round1": {"status": "historical", "reference": history, "model": "historical-model", "paired": False},
              "round2": {"status": "unavailable", "reason": "not trained in T78"},
              "round3": ready("r3-model-1", "round3"), "oss120b": ready("gpt-oss-120b", "oss120b"),
              "frontier": ready("frontier-model", "frontier")}
    original_committed = ho._committed
    monkeypatch.setattr(ho, "_committed", lambda root, reference: "c" * 40)
    def plan():
        return ho.prepare_plan(sel_ref, {pack: models}, plan_id="fixture-heldout", root=tmp_path)
    def freeze():
        value = plan()
        ref = ho.publish_plan(value, root=tmp_path)
        ho.freeze(ref, root=tmp_path)
        return value, ref
    return SimpleNamespace(root=tmp_path, pack=pack, spec=spec, selection=selection, selection_ref=sel_ref,
        models=models, write=write, datasets=datasets, plan=plan, freeze=freeze, original_committed=original_committed)


def forbid_item_reads(monkeypatch):
    original = Path.read_bytes
    def read(path):
        if path.name.endswith(".jsonl"):
            pytest.fail("Held-out item opened before admission: " + str(path))
        return original(path)
    monkeypatch.setattr(Path, "read_bytes", read)


def test_prepare_publish_and_freeze_read_metadata_only(world, monkeypatch):
    forbid_item_reads(monkeypatch)
    plan, ref = world.freeze()
    assert plan["phase"] == "pattern" and plan["workflow_claim"] is False
    assert plan["packs"][world.pack]["controls"] == world.spec["baseline_design_evidence"][world.pack]["subtasks"]
    assert ref["path"].endswith("fixture-heldout/plan.json")


def t107_scope(world):
    return world.write(ho.T107_SCOPE, {"task": "T107", "question_id": "Q167",
        "answered_by": "copilot", "required_roles": ["base-managed", "round3-selected"],
        "required_splits": list(ho.SPLITS), "unrun_role_label": ho.T107_NOT_RUN})


def t107_models(world):
    models = deepcopy(world.models)
    for role in ("round1", "frontier", "oss120b"):
        models[role] = {"status": "not_run", "reason": ho.T107_NOT_RUN,
                        "decision": "Q167", "paired": False}
    return models


def test_t107_not_run_roles_require_bound_decision_and_cannot_capture(world, monkeypatch):
    from labs.round3 import heldout_capture
    forbid_item_reads(monkeypatch)
    decision = t107_scope(world)
    plan = ho.prepare_plan(world.selection_ref, {world.pack: t107_models(world)},
        plan_id="t107-fixture", scope_decision=decision, root=world.root)
    ref = ho.publish_plan(plan, root=world.root)
    ho.freeze(ref, root=world.root)
    assert plan["execution_owner"] == "T107" and set(plan["splits"]) == set(ho.SPLITS)
    assert heldout_capture.admitted(ref, world.pack, "sealed-v3", "round3", root=world.root) == plan
    with pytest.raises(ValueError, match="no live capture cell"):
        heldout_capture.admitted(ref, world.pack, "sealed-v3", "frontier", root=world.root)
    report = heldout_capture.report(ref, root=world.root)
    for split in ho.SPLITS:
        cell = report["packs"][world.pack]["splits"][split]
        assert cell["roles"]["frontier"] == t107_models(world)["frontier"]
        assert cell["paired_against_base"] == {}


def test_not_run_roles_cannot_silently_change_legacy_scope(world):
    with pytest.raises(ValueError, match="Only Q167 secondary roles"):
        ho.prepare_plan(world.selection_ref, {world.pack: t107_models(world)},
            plan_id="no-scope-fixture", root=world.root)


@pytest.mark.parametrize("change", ["base", "tuned", "reason", "one_split", "workflow"])
def test_t107_scope_keeps_required_pair_and_both_splits(world, change):
    models = t107_models(world)
    kwargs = {}
    if change in {"base", "tuned"}:
        models["base-managed" if change == "base" else "round3"] = deepcopy(models["frontier"])
    elif change == "reason":
        models["frontier"]["reason"] = "convenience"
    elif change == "one_split":
        kwargs["splits"] = ["sealed-v3"]
    else:
        kwargs["phase"] = "workflow"
    with pytest.raises(ValueError, match="Only Q167 secondary roles|both registered splits"):
        ho.prepare_plan(world.selection_ref, {world.pack: models}, plan_id="t107-fixture",
            scope_decision=t107_scope(world), root=world.root, **kwargs)


def test_t107_changed_scope_fails_before_items(world, monkeypatch):
    decision = t107_scope(world)
    plan = ho.prepare_plan(world.selection_ref, {world.pack: t107_models(world)},
        plan_id="t107-fixture", scope_decision=decision, root=world.root)
    ref = ho.publish_plan(plan, root=world.root)
    ho.freeze(ref, root=world.root)
    world.write(ho.T107_SCOPE, {"changed": True})
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="Receipt bytes changed"):
        ho.load_records(ref, world.pack, "sealed-v3", root=world.root)


def test_uncommitted_plan_rejected_before_any_item_open(world, monkeypatch):
    plan = world.plan()
    ref = ho.publish_plan(plan, root=world.root)
    monkeypatch.setattr(ho, "_committed", world.original_committed)
    monkeypatch.setattr(ho.subprocess, "run", lambda *a, **kw: SimpleNamespace(returncode=1, stdout=b""))
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="must be committed"):
        ho.load_records(ref, world.pack, "sealed-v3", root=world.root)


def test_committed_plan_still_needs_freeze_before_item_open(world, monkeypatch):
    ref = ho.publish_plan(world.plan(), root=world.root)
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="Freeze the committed plan"):
        ho.load_records(ref, world.pack, "sealed-v3", root=world.root)


@pytest.mark.parametrize("change", ["selection", "registration", "source"])
def test_changed_dependencies_rejected_before_any_item_open(world, monkeypatch, change):
    _, ref = world.freeze()
    if change == "selection":
        path = world.root / world.selection_ref["path"]
        path.write_text("{}", encoding="utf-8")
    elif change == "registration":
        world.write("evidence/round3/preregistration.json", {**world.spec, "changed": True})
    else:
        world.write("labs/round3/score.py", "# changed", text=True)
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="Receipt bytes changed|Selection is changed|source changed"):
        ho.load_records(ref, world.pack, "sealed-v3", root=world.root)


def test_incomplete_or_failed_selection_does_not_prepare_plan(world, monkeypatch):
    world.selection["selections"][world.pack]["status"] = "fallback_required"
    world.selection["selection_sha256"] = canonical_hash({k: v for k, v in world.selection.items() if k != "selection_sha256"})
    world.selection_ref.update(world.write(world.selection_ref["path"], world.selection))
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="complete qualified validation"):
        world.plan()


def test_loader_uses_old_and_new_schema_and_identical_pair_prompts(world):
    plan, ref = world.freeze()
    sealed = ho.load_records(ref, world.pack, "sealed-v3", role="base-managed", root=world.root)
    sealed_tuned = ho.load_records(ref, world.pack, "sealed-v3", role="round3", root=world.root)
    old = ho.load_records(ref, world.pack, "frozen-round1-test", root=world.root)
    assert len(sealed) == 100 and len(old) == 300
    assert sealed[0]["schema"]["properties"]["code"]["type"] == "array"
    assert old[0]["schema"]["properties"]["code"]["type"] == "string"
    assert sealed[0]["gold"] == {"code": ["A"]} and old[0]["gold"] == {"code": "A"}
    assert sealed == sealed_tuned
    assert sealed[0]["messages"][0]["content"] == "new packet prompt"
    assert old[0]["messages"][0]["content"] == "old scalar prompt"
    # The at-ceiling control stays in all100 rows, with its original label.
    assert all(r["subtask"] == "mcc" for r in sealed)
    assert plan["packs"][world.pack]["controls"]["mcc"]["code_exact"]["designation"] == "control: no gain expected"


@pytest.mark.parametrize("extra", ["", " changed"])
def test_sealed_prompt_erratum_only_q71_line_and_sends_frozen_prompt(world, extra):
    frozen = "Codes:\n5561: Camper, Recreational and Utility Trailer Dealers\n5571: Motorcycle Shops and Dealers"
    world.write(f"data/prompts/round3/{world.pack}.mcc.system.txt", frozen + "\n", text=True)
    world.datasets(sealed_prompt=frozen.replace("Camper, Recreational and Utility Trailer Dealers",
                                                "Motorcycle Shops, Dealers") + extra + "\n")
    _, ref = world.freeze()
    if extra:
        with pytest.raises(ValueError, match="system prompt differs"):
            ho.load_records(ref, world.pack, "sealed-v3", root=world.root)
        return
    records = ho.load_records(ref, world.pack, "sealed-v3", root=world.root)
    assert {r["messages"][0]["content"] for r in records} == {frozen}


@pytest.mark.parametrize("wrong_pack", [False, True])
def test_sealed_metadata_without_pack_split_loads_but_wrong_values_fail(world, wrong_pack):
    # Real sealed-v3 metadata omits pack/split; the hash-bound path binds them.
    def strip(meta):
        del meta["pack"], meta["split"]
        return {**meta, "pack": "b-code"} if wrong_pack else meta
    world.datasets(sealed_meta=strip)
    _, ref = world.freeze()
    if not wrong_pack:
        assert len(ho.load_records(ref, world.pack, "sealed-v3", root=world.root)) == 100
        return
    with pytest.raises(ValueError, match="metadata split differs"):
        ho.load_records(ref, world.pack, "sealed-v3", root=world.root)


def test_hash_and_count_mismatches_fail(world):
    _, ref = world.freeze()
    path = world.root / f"data/packs/{world.pack}/sealed-v3/sealed.jsonl"
    with path.open("a", encoding="utf-8") as handle:
        handle.write("\n")
    with pytest.raises(ValueError, match="dataset bytes changed"):
        ho.load_records(ref, world.pack, "sealed-v3", root=world.root)


@pytest.mark.parametrize("split,sealed_n,test_n", [("sealed-v3", 99, 300), ("frozen-round1-test", 100, 299)])
def test_complete_fixed_sizes_required_even_if_new_hashes_are_consistent(world, split, sealed_n, test_n):
    world.datasets(sealed_n=sealed_n, test_n=test_n)
    _, ref = world.freeze()
    with pytest.raises(ValueError, match="Complete held-out split"):
        ho.load_records(ref, world.pack, split, root=world.root)


def test_unavailable_and_historical_roles_cannot_capture(world, monkeypatch):
    _, ref = world.freeze()
    forbid_item_reads(monkeypatch)
    for role in ("round1", "round2"):
        with pytest.raises(ValueError, match="no live capture cell"):
            ho.load_records(ref, world.pack, "sealed-v3", role=role, root=world.root)


def test_untrained_round2_cannot_be_relabelled_round1(world, monkeypatch):
    world.models["round2"] = deepcopy(world.models["round3"])
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="untrained round-2"):
        world.plan()


def test_workflow_phase_needs_approved_joint_gold_and_gates(world, monkeypatch):
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="Receipt reference"):
        ho.prepare_plan(world.selection_ref, {world.pack: world.models}, plan_id="workflow-fixture",
                        phase="workflow", workflows=["3A"], root=world.root)
    plan = world.plan()
    plan["workflow_claim"] = True
    plan["plan_sha256"] = canonical_hash({k: v for k, v in plan.items() if k != "plan_sha256"})
    with pytest.raises(ValueError, match="Pattern-only"):
        ho.publish_plan(plan, root=world.root)


def test_pure_saved_comparison_never_reads_dataset_and_preserves_controls(world, monkeypatch):
    plan, ref = world.freeze()
    records = ho.load_records(ref, world.pack, "sealed-v3", root=world.root)
    def saved(role, correct):
        rows = [ev.score_response(r, {"output": json.dumps(r["gold"] if correct else {"code": ["B"]}), "error": None}) for r in records]
        return {"plan_sha256": plan["plan_sha256"], "pack": world.pack, "split": "sealed-v3", "role": role,
            "identity_sha256": canonical_hash(plan["packs"][world.pack]["models"][role]["identity"]),
            "rows": rows, "rows_sha256": canonical_hash(rows)}
    before, after = saved("base-managed", False), saved("round3", True)
    forbid_item_reads(monkeypatch)
    result = ho.compare_saved(ref, before, after, root=world.root)
    assert result["paired"]["overall"]["code_exact"]["difference"] == 1
    assert result["controls"] == plan["packs"][world.pack]["controls"]
    assert result["workflow_claim"] is False
    after["identity_sha256"] = "f" * 64
    with pytest.raises(ValueError, match="frozen identity"):
        ho.compare_saved(ref, before, after, root=world.root)


def workflow_phase_fixture(world, *, disabled=False):
    """Metadata-only phase unit fixture, independent of pattern-selection tests."""
    plan = world.plan()
    plan["packs"]["a-extract"] = deepcopy(plan["packs"]["a-code"])
    approval = {"status": "approved", "approved_by": "copilot", "scope": "round3_workflow_joint_gold",
                "workflows": ["3A"], "files": {"data/workflows/3a-joint.jsonl": "e" * 64}}
    approval_ref = world.write("evidence/round3/workflow-gold-approval.json", approval)
    plan.update(phase="workflow", workflow_claim=True, samples_per_item=2, workflows=["3A"],
                joint_gold_approval=approval_ref, joint_gold_files=approval["files"], gates={"3A": {}})
    for role in ("base-managed", "round3", "oss120b", "frontier"):
        gate = {"workflow_id": "3A", "role": role, "calibration_split": ev.SPLIT,
                "target_precision": .99, "calibration_n": 100, "eligible_n": 0 if disabled else 100,
                "joint_correct_n": 0 if disabled else 100, "precision": None if disabled else 1.,
                "accept_agreement": not disabled, "capture_proof_complete": True,
                "independent_gold_complete": True, "scored_rows_sha256": "a" * 64,
                "schema_bindings": {"dispute": {"extract_schema_sha256": "b" * 64, "code_schema_sha256": "c" * 64}},
                "workflow_contract_bindings": {"dispute": "d" * 64},
                "model_bindings": {pack: canonical_hash({"model": plan["packs"][pack]["models"][role]["identity"]["model"],
                    "request_options": plan["packs"][pack]["options"]}) for pack in ("a-extract", "a-code")}}
        gate["gate_sha256"] = canonical_hash(gate)
        plan["gates"]["3A"][role] = world.write(f"evidence/round3/gates/3a-{role}.json", gate)
    return plan


@pytest.mark.parametrize("disabled", [False, True])
def test_workflow_gate_can_follow_same_artifact_on_new_host(world, monkeypatch, disabled):
    plan = workflow_phase_fixture(world, disabled=disabled)
    forbid_item_reads(monkeypatch)
    ho._phase(plan, root=world.root)
    for pack in ("a-extract", "a-code"):
        for model in plan["packs"][pack]["models"].values():
            if model["status"] == "ready":
                model["identity"].update(deployment="fsi-fresh-host", created_at="2026-12-14T00:00:00Z")
    ho._phase(plan, root=world.root)


@pytest.mark.parametrize("changed", ["model", "request_options"])
def test_workflow_gate_does_not_follow_changed_artifact_or_settings(world, monkeypatch, changed):
    plan = workflow_phase_fixture(world)
    if changed == "model":
        plan["packs"]["a-code"]["models"]["round3"]["identity"]["model"]["version"] = "different"
    else:
        plan["packs"]["a-code"]["options"]["temperature"] = 0
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="artifacts and request options"):
        ho._phase(plan, root=world.root)


@pytest.mark.parametrize("missing", ["capture_proof_complete", "independent_gold_complete", "scored_rows_sha256",
                                     "schema_bindings", "workflow_contract_bindings"])
def test_workflow_gate_requires_complete_provenance(world, monkeypatch, missing):
    plan = workflow_phase_fixture(world)
    reference = plan["gates"]["3A"]["round3"]
    gate = json.loads((world.root / reference["path"]).read_bytes())
    gate.pop(missing)
    gate["gate_sha256"] = canonical_hash({k: v for k, v in gate.items() if k != "gate_sha256"})
    plan["gates"]["3A"]["round3"] = world.write(reference["path"], gate)
    forbid_item_reads(monkeypatch)
    with pytest.raises(ValueError, match="complete independent gold"):
        ho._phase(plan, root=world.root)
