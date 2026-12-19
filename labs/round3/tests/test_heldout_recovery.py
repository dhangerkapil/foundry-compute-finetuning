"""Selection-bridge fixtures only; no real held-out dataset is opened."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round3 import heldout_recovery as bridge
from labs.round3.tests.test_recovery_select import captured


@pytest.fixture
def world(tmp_path, monkeypatch):
    files, values, bundles, calls = {}, {}, {}, []
    spec = {"request_options": {pack: {"max_completion_tokens": 8192,
        "reasoning_effort": "medium" if pack.endswith("extract") else "high", "temperature": 1}
        for pack in bridge.evaluate.PACKS}}
    def put(relative, value):
        raw = json.dumps(value).encode()
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        files[relative] = raw
        return {"path": relative, "sha256": hashlib.sha256(raw).hexdigest()}
    reg = put(bridge.recovery_validation.REGISTRATION, spec)
    put(bridge.recovery_validation.AMENDMENT, {"fixture": "frozen amendment"})
    source = put("labs/round3/recovery_select.py", {"fixture": "source"})
    monkeypatch.setattr(bridge.evaluate, "registration", lambda root: deepcopy(spec))
    monkeypatch.setattr(bridge.evaluate, "_registration_reference", lambda spec, root: reg["sha256"])
    def committed(root, relative):
        raw = (root / relative).read_bytes()
        if raw != files[relative]:
            raise ValueError("uncommitted exact bytes")
        return raw
    monkeypatch.setattr(bridge.recovery_validation, "_committed", committed)
    monkeypatch.setattr(bridge.recovery_select, "load_terminal_pool", lambda pack, root: deepcopy(bundles[pack]))
    def rebuild(candidates, pack, root):
        calls.append((pack, deepcopy(candidates)))
        return deepcopy(values[pack])
    monkeypatch.setattr(bridge.recovery_select, "select_candidates", rebuild)
    def selected(pack="a-extract", *, resource=False):
        candidates, references, runs, terminal_files = {}, [], [], {}
        for epoch in (1, 2, 3):
            cid = bridge.recovery_validation.candidate_id(pack, epoch)
            candidate = {"candidate_id": cid, "pack": pack, "epochs": epoch, "model": f"model-{pack}-{epoch}",
                "job_id": f"ftjob-{pack}-{epoch}", "status": "complete", "batch_size": 1,
                "selection_pool": "bs1-r1-only"}
            candidate["candidate_sha256"] = canonical_hash(candidate)
            candidates[cid] = candidate
            put(f"evidence/round3/recovery/bs1-r1/validation/{cid}/candidate.json", candidate)
            references.append({"candidate_id": cid, "sha256": candidate["candidate_sha256"]})
            runs.append({**candidate, "eligible": True, "invalid_n": 0, "validation_n": 300})
            for prefix, candidate_id in (("evidence/round3/training", cid.removesuffix("-bs1-r1")),
                                         ("evidence/round3/recovery/bs1-r1/training", cid)):
                for name in ("intent", "submit", "status"):
                    ref = put(f"{prefix}/{candidate_id}/{name}.json", {"fixture": candidate_id, "kind": name})
                    terminal_files[ref["path"]] = ref["sha256"]
        contract = {"kind": "q79", "contract_sha256": "c" * 64, "amendment_sha256": "a" * 64}
        if resource:
            contract.update(kind=bridge.recovery_select.RESOURCE_KIND, resource_amendment_sha256="r" * 64,
                target_account_sha256="d" * 64, target_endpoint_sha256="e" * 64,
                target_serving_endpoint_sha256="f" * 64)
            put("evidence/round3/recovery/bs1-r1/resource-amendment-q80.json", {"fixture": "resource"})
        bundle = {"contract": contract, "pool": {"pool_sha256": "b" * 64},
            "receipt_sha256": terminal_files, "source_sha256": {source["path"]: source["sha256"]}}
        bundles[pack] = bundle
        choice = {"status": "selected", "selected_candidate_id": runs[0]["candidate_id"],
            "selected": deepcopy(runs[0]), "runs": runs, "request_options": spec["request_options"][pack],
            "batch_size": 1, "selection_pool": "bs1-r1-only"}
        value = {"schema_version": 1, "kind": bridge.RECOVERY_KIND, "task": "T83", "split": "round3/val",
            "heldout_eligible": True, "preregistration_sha256": reg["sha256"],
            "preregistration_content_sha256": canonical_hash(spec), "selections": {pack: choice},
            "candidate_references": references, "terminal_receipts": terminal_files,
            "source_sha256": bundle["source_sha256"], "terminal_pool_sha256": "b" * 64,
            "recovery_contract_sha256": "c" * 64, "amendment_sha256": "a" * 64}
        if resource:
            value.update(resource_amendment_sha256="r" * 64, training_account_sha256="d" * 64,
                training_endpoint_sha256="e" * 64, training_endpoint_identity_sha256="f" * 64)
        value["selection_sha256"] = canonical_hash(value)
        values[pack] = value
        return put(f"evidence/round3/recovery/bs1-r1/selection/{pack}.json", value)
    return SimpleNamespace(root=tmp_path, put=put, selected=selected, spec=spec, values=values,
        bundles=bundles, files=files, calls=calls)


def no_items(monkeypatch):
    original = Path.read_bytes
    def read(path):
        if path.suffix == ".jsonl":
            pytest.fail("Selection bridge opened a dataset item file")
        return original(path)
    monkeypatch.setattr(Path, "read_bytes", read)


@pytest.mark.parametrize("resource", [False, True])
def test_preparation_rebuilds_exact_recovery_grid_and_binds_history(world, monkeypatch, resource):
    reference = world.selected(resource=resource)
    no_items(monkeypatch)
    value, spec, files = bridge.load_selection(reference, ["a-extract"], root=world.root)
    assert value == world.values["a-extract"] and spec == world.spec
    assert len(world.calls) == 1 and len(world.calls[0][1]) == 3
    assert reference["path"] in files
    assert all(path in files for path in world.bundles["a-extract"]["receipt_sha256"])
    assert ("evidence/round3/recovery/bs1-r1/resource-amendment-q80.json" in files) == resource


def test_runtime_metadata_admission_does_not_rerank(world, monkeypatch):
    reference = world.selected()
    no_items(monkeypatch)
    bridge.load_selection(reference, ["a-extract"], root=world.root, rebuild=False)
    assert world.calls == []


@pytest.mark.parametrize("defect", ["fallback", "invalid_gate", "cancelled", "missing_epoch",
    "model_swap", "old_candidate_namespace", "terminal_change", "resource_swap", "hash"])
def test_incomplete_or_relabelled_recovery_cannot_unlock_plan(world, defect):
    reference = world.selected(resource=True)
    value = deepcopy(world.values["a-extract"])
    choice = value["selections"]["a-extract"]
    if defect == "fallback": value["heldout_eligible"] = False
    elif defect == "invalid_gate":
        choice["selected"]["invalid_n"] = choice["runs"][0]["invalid_n"] = 3
    elif defect == "cancelled": choice["runs"][2]["status"] = "cancelled"
    elif defect == "missing_epoch": value["candidate_references"].pop()
    elif defect == "model_swap": choice["selected"]["model"] = choice["runs"][0]["model"] = "wrong"
    elif defect == "old_candidate_namespace": value["candidate_references"][0]["candidate_id"] = "a-extract-e1-lr03"
    elif defect == "terminal_change": value["terminal_pool_sha256"] = "d" * 64
    elif defect == "resource_swap": value["training_account_sha256"] = "f" * 64
    if defect != "hash":
        value["selection_sha256"] = canonical_hash({k: v for k, v in value.items() if k != "selection_sha256"})
    else: value["selection_sha256"] = "f" * 64
    reference = world.put(reference["path"], value)
    with pytest.raises(ValueError):
        bridge.load_selection(reference, ["a-extract"], root=world.root, rebuild=False)


def test_preparation_rejects_a_choice_that_does_not_reproduce(world, monkeypatch):
    reference = world.selected()
    monkeypatch.setattr(bridge.recovery_select, "select_candidates", lambda *a, **k: {"different": True})
    with pytest.raises(ValueError, match="does not reproduce"):
        bridge.load_selection(reference, ["a-extract"], root=world.root)


def test_uncommitted_candidate_or_receipt_fails_closed(world):
    reference = world.selected()
    candidate = world.root / "evidence/round3/recovery/bs1-r1/validation/a-extract-e1-lr03-bs1-r1/candidate.json"
    candidate.write_bytes(candidate.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="uncommitted"):
        bridge.load_selection(reference, ["a-extract"], root=world.root)


def test_bundle_combines_independent_pack_choices_without_dropping_resource_lineage(world, monkeypatch):
    references = {"a-extract": world.selected(), "a-code": world.selected("a-code", resource=True)}
    no_items(monkeypatch)
    value, spec, dependencies = bridge.prepare_bundle(references, bundle_id="track-a", root=world.root)
    assert set(value["selections"]) == {"a-extract", "a-code"}
    assert len(value["candidate_references"]) == 6
    reference = world.put("evidence/round3/selection-bundles/track-a.json", value)
    actual, _, files = bridge.load_selection(reference, ["a-extract", "a-code"], root=world.root, rebuild=False)
    assert actual == value and dependencies.items() <= files.items()
    assert all(ref["path"] in files for ref in references.values())
    assert [pack for pack, _ in world.calls] == ["a-code", "a-extract"]


def test_bundle_rejects_missing_pack_nested_reference_or_changed_choice(world):
    refs = {"a-extract": world.selected(), "a-code": world.selected("a-code", resource=True)}
    value, _, _ = bridge.prepare_bundle(refs, bundle_id="track-a", root=world.root)
    reference = world.put("evidence/round3/selection-bundles/track-a.json", value)
    with pytest.raises(ValueError, match="declared scope"):
        bridge.load_selection(reference, ["a-extract"], root=world.root)
    with pytest.raises(ValueError, match="never nested"):
        bridge.prepare_bundle({"a-extract": reference}, bundle_id="nested", root=world.root)
    value["selections"]["a-code"]["selected"]["model"] = "changed"
    value["selection_sha256"] = canonical_hash({k: v for k, v in value.items() if k != "selection_sha256"})
    reference = world.put(reference["path"], value)
    with pytest.raises(ValueError, match="per-pack choices"):
        bridge.load_selection(reference, ["a-extract", "a-code"], root=world.root, rebuild=False)


@pytest.mark.parametrize("relative", ["data/packs/a-code/sealed-v3/sealed.jsonl", "../escape.json",
    "evidence/round3/selection-bundles/../escape.json"])
def test_untrusted_reference_cannot_open_an_item_or_escape(world, monkeypatch, relative):
    no_items(monkeypatch)
    with pytest.raises(ValueError, match="exact recovery selection"):
        bridge.load_selection({"path": relative, "sha256": "a" * 64}, ["a-code"], root=world.root)


def test_bridge_replays_real_saved_first_answers_and_rejects_changed_raw(captured, monkeypatch):
    """The existing fixture supplies 900 synthetic first answers and real scoring."""
    root = captured["root"]
    candidates = [captured["candidate"](epoch) for epoch in (1, 2, 3)]
    for candidate in candidates:
        captured["put"](f"evidence/round3/recovery/bs1-r1/validation/{candidate['candidate_id']}/candidate.json", candidate)
    selected = bridge.recovery_select.select_candidates(candidates, "a-extract", root=root)
    reference = captured["put"]("evidence/round3/recovery/bs1-r1/selection/a-extract.json", selected)
    captured["put"](bridge.recovery_validation.AMENDMENT, {"fixture": "contract tested by recovery validation suite"})
    monkeypatch.setattr(bridge.recovery_validation, "_committed", lambda root, name: (root / name).read_bytes())
    actual, _, _ = bridge.load_selection(reference, ["a-extract"], root=root)
    assert actual == selected
    raw = root / candidates[0]["rows"][0]["raw_reference"]["path"]
    raw.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        bridge.load_selection(reference, ["a-extract"], root=root)
