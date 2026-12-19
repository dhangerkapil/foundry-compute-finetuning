"""Historical real receipts remain independently verifiable after packaging."""
import json
from pathlib import Path
import shutil
from copy import deepcopy
from types import SimpleNamespace

import pytest

from fsi_ft.artifacts import content_sha256, resolve_historical
from labs.lab01 import generic_error_sensitivity as sensitivity
from labs.lab02 import preview_index
from labs.lab01 import evaluate as ev
from scripts import compress_evidence as migration


ROOT = Path(__file__).resolve().parents[2]


def copy_tree(root, relative):
    shutil.copytree(ROOT / relative, root / relative)


def test_real_disclosure_and_macro_audit_verify_current_and_archived_inputs(tmp_path, monkeypatch):
    for relative in ("evidence/lab02/trackB", "evidence/packaging"):
        copy_tree(tmp_path, relative)
    monkeypatch.setattr(sensitivity, "ROOT", tmp_path)
    evidence = tmp_path / "evidence/lab02/trackB"
    files = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}
    assert sensitivity.check_disclosure(evidence) == {"status": "passed", "cloud_calls": 0, "writes": 0}
    macro = json.loads((evidence / "macro-f1-bootstrap-audit.json").read_text(encoding="utf-8"))
    for relative, expected in macro["sources_sha256"].items():
        resolved = sensitivity.bound_source(evidence, relative, expected)
        assert content_sha256(resolved) == expected
    assert files == {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}


def test_real_preview_refresh_preserves_original_baseline_audit(tmp_path):
    for relative in ("evidence/lab02/preview", "evidence/lab02/trackA/runs", "evidence/packaging"):
        copy_tree(tmp_path, relative)
    folder = tmp_path / "evidence/lab02/preview"
    audit_path = folder / "baseline-reuse.json"
    original_audit = audit_path.read_bytes()
    audit = json.loads(original_audit)
    for value in audit["models"].values():
        path = resolve_historical(tmp_path / value["source"], value["sha256"], tmp_path)
        assert content_sha256(path) == value["sha256"]
    result = preview_index.refresh(tmp_path)
    assert result["saved_baselines"] == audit["models"]
    assert audit_path.read_bytes() == original_audit
    assert result["comparison"]["quality_conclusion"] == "not_assessed"


@pytest.fixture
def source_refresh(tmp_path, monkeypatch):
    """Tiny real scorer runs; only filesystem/data loading is isolated."""
    root, baseline = tmp_path / "current", tmp_path / "before"
    for relative in ("labs/lab01/evaluate.py", "harness/fsi_ft/evaluate.py", "harness/fsi_ft/stats.py"):
        for target in (root / relative, baseline / relative):
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, target)
    evidence = root / "evidence/lab02/trackA"
    packaging = root / "evidence/packaging"
    monkeypatch.setattr(migration, "ROOT", root)
    monkeypatch.setattr(migration, "PACKAGING", packaging)
    monkeypatch.setattr(migration, "enabled", lambda: None)
    monkeypatch.setattr(ev, "PACKS", ("a-code",))
    monkeypatch.setattr(ev, "locations", lambda pack: (root / "data/packs/a-code", evidence))
    old_source, new_source = "a" * 64, "b" * 64
    monkeypatch.setattr(ev, "SCORING_CODE_SHA256", old_source)
    frozen = {"test.jsonl": "frozen-fixture"}
    records = [{"id": split, "split": split, "subtask": "coding", "difficulty": "clean",
                "messages": [{"role": "system", "content": "Use A, B or UNKNOWN"},
                             {"role": "user", "content": "input"}],
                "input": "input", "gold": {"code": "A"},
                "schema": {"type": "object", "properties": {"code": {
                    "type": "string", "enum": ["A", "B", "UNKNOWN"]}},
                    "required": ["code"], "additionalProperties": False}}
               for split in ("val", "test", "realistic")]
    monkeypatch.setattr(ev, "verify_pack", lambda pack: {"sha256": frozen})
    monkeypatch.setattr(ev, "load_records", lambda *args, **kwargs: deepcopy(records))
    monkeypatch.setattr(ev, "parent_map", lambda pack: {"A": "A", "B": "B", "UNKNOWN": "UNKNOWN"})
    contract = {"pack": "a-code", "frozen_hashes": frozen, "options": {},
                "model_id": "gpt-oss-20b", "model_version": "10",
                "base_model_id": "gpt-oss-20b", "base_model_version": "10",
                "deployment": "fixture", "endpoint_sha256": "endpoint",
                "incarnation_sha256": "creation", "serving": "managed"}
    rows = []
    for record in records:
        request = {key: contract[key] for key in ("endpoint_sha256", "deployment", "model_id",
                                                  "model_version", "incarnation_sha256", "options")}
        request.update(messages=record["messages"], route="openai/v1")
        rows.append({**record, "output": '{"code":"A"}', "request_sha256": ev.canonical_hash(request)})
    from fsi_ft.artifacts import compress_json
    entries = []
    for key in ("base", "tuned", "oss120b", "frontier"):
        path = evidence / "runs" / (key + ".json")
        migration.write(path, {"kind": "code", "contract": contract, "rows": rows,
                              "scoring_code_sha256": old_source})
        ev.rescore_run(SimpleNamespace(pack="a-code", key=key))
        stored = compress_json(path, threshold=0)
        original = packaging / "originals" / stored.relative_to(root)
        original.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(stored, original)
        entries.append({"logical_path": path.relative_to(root).as_posix(),
                        "stored_path": stored.relative_to(root).as_posix(),
                        "stored_sha256": migration.sha(stored.read_bytes()),
                        "original_path": original.relative_to(root).as_posix()})
    migration.write(evidence / "manifest.json", {"runs": {
        key: {"scoring_code_sha256": old_source} for key in ("base", "tuned", "oss120b", "frontier")}})
    migration.write(packaging / "compression.json", {"files": entries, "scoring_source_after": old_source})
    # Small fixture payloads exercise the same compressed replacement path.
    monkeypatch.setattr(migration, "compress_json", lambda path, **kwargs:
                        compress_json(path, threshold=0, **kwargs))
    monkeypatch.setattr(ev, "SCORING_CODE_SHA256", new_source)
    return root, baseline, old_source, new_source


def evidence_bytes(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in (root / "evidence").rglob("*") if p.is_file()}


def test_source_refresh_dry_rescores_then_publishes_only_source_identity(source_refresh):
    root, baseline, old_source, new_source = source_refresh
    before = evidence_bytes(root)
    result = migration.refresh_source(baseline)
    assert result["scoring_source_after"] == new_source
    assert result["storage_source_refreshes"][-1]["dry_rescored_runs"] == 4
    for item in result["files"]:
        current = migration.read_json(root / item["stored_path"])
        original = migration.read_json(root / item["original_path"])
        assert current["scoring_code_sha256"] == new_source
        current["scoring_code_sha256"] = old_source
        assert current == original
        assert (root / item["original_path"]).read_bytes() == before[item["original_path"]]
        assert not (root / item["logical_path"]).exists()


def test_shared_scorer_regression_refuses_entire_refresh_before_any_publish(source_refresh, monkeypatch):
    root, baseline, _, _ = source_refresh
    before = evidence_bytes(root)
    shared = ev.classification_metrics
    calls = 0

    def changed_shared_scorer(*args, **kwargs):
        nonlocal calls
        calls += 1
        result = shared(*args, **kwargs)
        if calls > 3:  # The first complete run passed; a later run must still abort the whole batch.
            result["accuracy"] = .5
        return result

    monkeypatch.setattr(ev, "classification_metrics", changed_shared_scorer)
    with pytest.raises(ValueError, match="Source refresh changed values.*metrics"):
        migration.refresh_source(baseline)
    assert calls > 3
    assert evidence_bytes(root) == before


def test_changed_statistics_source_cannot_relabel_old_intervals(source_refresh):
    root, baseline, _, _ = source_refresh
    before = evidence_bytes(root)
    path = root / "harness/fsi_ft/stats.py"
    path.write_text(path.read_text(encoding="utf-8") + "\ndef changed_interval(): return (0.0, 1.0)\n",
                    encoding="utf-8")
    with pytest.raises(ValueError, match="Shared scoring or statistics source changed"):
        migration.refresh_source(baseline)
    assert evidence_bytes(root) == before


def test_invalid_late_manifest_refuses_refresh_before_any_publish(source_refresh):
    root, baseline, _, _ = source_refresh
    migration.write(root / "evidence/lab02/trackA/manifest.json", {
        "runs": {"base": {"scoring_code_sha256": "unexpected"}}})
    before = evidence_bytes(root)
    with pytest.raises(ValueError, match="Current manifest source changed"):
        migration.refresh_source(baseline)
    assert evidence_bytes(root) == before
