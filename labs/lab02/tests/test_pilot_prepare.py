"""Pilot selection must preserve coverage, evidence binding and frozen holdouts."""
import json
from pathlib import Path

import pytest

from fsi_ft.data import hash_file, read_jsonl
from labs.lab02 import pilot_prepare as pilot, preview_rft
from labs.lab02.tests.test_preview_rft import pack, repin, write_json


@pytest.fixture
def covered_pack(pack):
    rows, meta = [], []
    for subtask in preview_rft.SUBTASKS:
        for code in ("A", "B", "UNKNOWN"):
            for i in range(2):
                rows.append({"messages": [
                    {"role": "system", "content": f"Classify {subtask}. Return JSON code."},
                    {"role": "user", "content": f"Unique train {subtask}/{code}/{i}."},
                    {"role": "assistant", "content": json.dumps({"code": code})}]})
                meta.append({"id": f"train-{subtask}-{code}-{i}", "pack": "a-code", "split": "train",
                             "subtask": subtask, "target": {"code": code}})
    for name, values in [("train.jsonl", rows), ("train.meta.jsonl", meta)]:
        (pack / name).write_text("\n".join(json.dumps(v) for v in values) + "\n", encoding="utf-8")
    manifest = json.loads((pack / "manifest.json").read_text())
    manifest["counts"]["train"]["total"] = len(rows)
    write_json(pack / "manifest.json", manifest)
    repin(pack, "train.jsonl", "train.meta.jsonl")
    return pack


def test_pilot_covers_each_label_without_changing_validation_or_holdouts(covered_pack, tmp_path):
    before = {p: hash_file(p) for p in covered_pack.parent.parent.rglob("*") if p.is_file()}
    out, full_out = tmp_path / "pilot", tmp_path / "full"
    full = preview_rft.prepare(full_out, pack_dir=covered_pack, message_format="single-user")
    m = pilot.prepare(out, pack_dir=covered_pack)
    assert m["prepared_splits"]["train"]["rows"] == 9
    assert m["evaluation"] == full["evaluation"] and m["source_sha256"] == full["source_sha256"]
    assert (out / "val.rft.jsonl").read_bytes() == (full_out / "val.rft.jsonl").read_bytes()
    assert (out / "grader.json").read_bytes() == (full_out / "grader.json").read_bytes()
    assert all(v["selected_rows"] == 1 for v in json.loads((out / "label-counts.json").read_text()))
    ids = json.loads((out / "selected-train-ids.json").read_text())["selected_ids"]
    assert len(set(ids)) == 9 and m["subset_selection"]["selected_ids_sha256"] == pilot.ids_sha(ids)
    assert all([msg["role"] for msg in row["messages"]] == ["user"] for row in read_jsonl(out / "train.rft.jsonl"))
    assert all(hash_file(path) == digest for path, digest in before.items())
    assert pilot.prepare(out, pack_dir=covered_pack) == m
    assert not (out / "test.rft.jsonl").exists() and not (out / "realistic.rft.jsonl").exists()


def test_missing_schema_label_refuses_pilot_before_writing(pack, tmp_path):
    out = tmp_path / "pilot"
    with pytest.raises(ValueError, match="cover every schema label"):
        pilot.prepare(out, pack_dir=pack)
    assert not out.exists()


def test_changed_artifact_and_source_overlap_are_refused(covered_pack, tmp_path):
    with pytest.raises(ValueError, match="separate"):
        pilot.prepare(covered_pack, pack_dir=covered_pack)
    out = tmp_path / "pilot"
    pilot.prepare(out, pack_dir=covered_pack)
    (out / "train.rft.jsonl").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="different existing artifact: train.rft.jsonl"):
        pilot.prepare(out, pack_dir=covered_pack)
    assert (out / "train.rft.jsonl").read_text() == "changed"


def test_actual_pilot_matches_reviewed_selection_and_frozen_counts(tmp_path):
    m = pilot.prepare(tmp_path / "pilot")
    assert {s: v["rows"] for s, v in m["prepared_splits"].items()} == {"train": 364, "val": 100}
    assert {s: v["rows"] for s, v in m["evaluation"].items()} == {"test": 300, "realistic": 20}
    assert m["subset_selection"]["selected_ids_sha256"] == pilot.EXPECTED_IDS_SHA256
    assert m["subset_selection"]["selected_taxonomy_rows"] == {"dispute": 37, "mcc": 283, "settlement_break": 44}
    assert m["subset_selection"]["selected_unknown_rows"] == 3
    assert m["subset_selection"]["runtime_estimate"] is None
