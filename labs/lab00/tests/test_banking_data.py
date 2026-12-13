"""Checks that protect the frozen benchmark and prevent evaluation leakage."""

from collections import Counter
import csv
import importlib.util
import json
from pathlib import Path

import pytest

from fsi_ft.data import DatasetValidationError, hash_file, read_jsonl, validate_split_isolation, write_jsonl

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/lab00"
SPEC = importlib.util.spec_from_file_location("lab00_prepare_data", ROOT / "labs/lab00/prepare_data.py")
PREP = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREP)


def test_frozen_artifact_bytes_and_sources():
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in manifest["artifacts"].items():
        assert hash_file(DATA / name) == expected["sha256"], name
    for name, expected in manifest["source_files"].items():
        assert hash_file(DATA / "source" / name) == expected["sha256"], name
    assert hash_file(DATA / "test.jsonl") == "b773d6e31c06adf89105fb72012af8e9229c7c0adc71124730192100e67a0503"
    assert hash_file(ROOT / "labs/lab00/prepare_data.py") == manifest["generator_sha256"]


def test_split_sizes_labels_and_balanced_training():
    labels = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))
    assert len(labels) == len(set(labels)) == 77
    for split, count, low, high in (("train", 1001, 13, 13), ("validation", 200, 2, 3), ("test", 300, 3, 4)):
        rows = read_jsonl(DATA / f"{split}.jsonl")
        assert len(rows) == count
        counts = Counter(row["gold"] if split == "test" else row["messages"][-1]["content"] for row in rows)
        assert set(counts) == set(labels)
        assert low <= min(counts.values()) <= max(counts.values()) <= high
        expected_distribution = {"train": {13: 77}, "validation": {3: 46, 2: 31}, "test": {4: 69, 3: 8}}
        assert dict(Counter(counts.values())) == expected_distribution[split]


def test_training_prompt_is_the_inference_prompt_and_probe_is_training_only():
    prompt = (DATA / "prompt.txt").read_text(encoding="utf-8")
    for split in ("train", "validation", "v2_probe"):
        for row in read_jsonl(DATA / f"{split}.jsonl"):
            assert set(row) == {"messages"}
            assert row["messages"][0] == {"role": "system", "content": prompt}
            assert [item["role"] for item in row["messages"]] == ["system", "user", "assistant"]
    assert read_jsonl(DATA / "v2_probe.jsonl") == read_jsonl(DATA / "train.jsonl")[:10]


def test_source_membership_and_unmodified_labels():
    source = {}
    for upstream in ("train", "test"):
        with (DATA / "source" / f"{upstream}.csv").open(encoding="utf-8", newline="") as stream:
            for index, row in enumerate(csv.DictReader(stream)):
                source[f"banking77:{upstream}:{index:05d}"] = row
    files = {name: read_jsonl(DATA / f"{name}.jsonl") for name in ("train", "validation", "test")}
    members = read_jsonl(DATA / "split-membership.jsonl")
    assert len({row["source_id"] for row in members}) == 1501
    for member in members:
        split = member["split"]
        row = files[split][member["row"] - 1]
        original = source[member["source_id"]]
        assert PREP.input_text(row) == original["text"]
        assert member["gold"] == original["category"]
        assert member["source_id"].startswith("banking77:test:" if split == "test" else "banking77:train:")


def test_cross_format_leakage_is_checked_by_raw_input(tmp_path):
    paths = {name: DATA / f"{name}.jsonl" for name in ("train", "validation", "test")}
    assert validate_split_isolation(paths, key=PREP.input_text)["overlaps"] == []
    assert validate_split_isolation(paths, key=lambda row: PREP.normalized(PREP.input_text(row)))["overlaps"] == []
    duplicate = {"id": "bad", "input": PREP.input_text(read_jsonl(paths["train"])[0]), "gold": "test"}
    write_jsonl(tmp_path / "leak.jsonl", [duplicate])
    with pytest.raises(DatasetValidationError, match="contamination"):
        validate_split_isolation({"train": paths["train"], "test": tmp_path / "leak.jsonl"}, key=PREP.input_text)


def test_punctuation_case_and_whitespace_variants_have_one_identity():
    assert PREP.normalized("Where’s  my CARD?!") == PREP.normalized("wheres my card")
    assert PREP.normalized("What is my PIN?") == PREP.normalized("what is my pin.")
    assert PREP.normalized("What is my PIN?") != PREP.normalized("What is my card PIN?")


def test_selected_inputs_have_no_contact_patterns_or_credential_findings():
    receipt = json.loads((DATA / "validation.json").read_text(encoding="utf-8"))
    for split in ("train", "validation", "test"):
        for row in read_jsonl(DATA / f"{split}.jsonl"):
            assert not any(pattern.search(PREP.input_text(row)) for pattern in PREP.CONTACT_PATTERNS)
        assert receipt[split]["valid"]
        assert receipt[split]["issues"] == []


def test_source_tampering_fails_before_generation(tmp_path):
    (tmp_path / "categories.json").write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="Source hash mismatch"):
        PREP.verify_sources(tmp_path)
