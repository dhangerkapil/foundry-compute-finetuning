"""Offline reward integrity and frozen split conversion checks."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from fsi_ft.data import DatasetValidationError, hash_file, read_jsonl, validate_jsonl
from labs.lab02 import preview_rft as rft


@pytest.fixture
def grader():
    # Exercise the actual serialized service payload, rather than a test-only
    # implementation of the grading rule.
    contract = json.loads(json.dumps(rft.grader_config()))
    namespace = {}
    exec(contract["source"], namespace)
    return namespace["grade"]


@pytest.mark.parametrize("output,expected,score", [
    ('{"code":"DSP-AC-01"}', "DSP-AC-01", 1.0),
    ('  { "code": "DSP-AC-01" }\n', "DSP-AC-01", 1.0),
    ('{"code":"UNKNOWN"}', "UNKNOWN", 1.0),
    ('{"code":"UNKNOWN"}', "DSP-AC-01", 0.0),
    ('{"code":"DSP-AC-01 "}', "DSP-AC-01", 0.0),
    ('{"code":"dsp-ac-01"}', "DSP-AC-01", 0.0),
    ('{"code":"WRONG","code":"DSP-AC-01"}', "DSP-AC-01", 0.0),
    ('{"code":"DSP-AC-01","reason":"correct"}', "DSP-AC-01", 0.0),
    ('```json\n{"code":"DSP-AC-01"}\n```', "DSP-AC-01", 0.0),
    ('{"code":"DSP-AC-01"}\n{"code":"WRONG"}', "DSP-AC-01", 0.0),
    ('{"code":NaN}', "NaN", 0.0),
    ('{"code":Infinity}', "Infinity", 0.0),
    ('{"code":1}', "1", 0.0),
    ('["DSP-AC-01"]', "DSP-AC-01", 0.0),
    ('null', "DSP-AC-01", 0.0),
    ('{"code":"DSP-AC-01"}' + " " * 4096, "DSP-AC-01", 0.0),
    ('[' * 1500 + ']' * 1500, "DSP-AC-01", 0.0),
    ('{"code":""}', "", 0.0),
])
def test_exact_reward_rejects_ambiguous_or_invalid_answers(grader, output, expected, score):
    assert grader({"output_text": output}, {"reference_code": expected}) == score


@pytest.mark.parametrize("sample,item", [(None, {}), ({}, {}), ({"output_text": 2}, {"reference_code": "A"}),
                                           ({"output_json": {"code": "A"}}, {"reference_code": "A"})])
def test_missing_raw_answer_cannot_earn_reward(grader, sample, item):
    assert grader(sample, item) == 0.0


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value) + "\n", encoding="utf-8")


@pytest.fixture
def pack(tmp_path):
    data = tmp_path / "data"
    pack = data / "packs/a-code"
    source = {"pack": "a-code", "kind": "code", "counts": {}, "sha256": {}}
    for subtask in rft.SUBTASKS:
        prompt = data / f"prompts/a-code.{subtask}.system.txt"
        prompt.parent.mkdir(parents=True, exist_ok=True)
        prompt.write_text(f"Classify {subtask}. Return JSON code.\n", encoding="utf-8")
        schema = data / f"schemas/a-code.{subtask}.schema.json"
        write_json(schema, {"properties": {"code": {"enum": ["A", "B", "UNKNOWN"]}}})
        for path in (prompt, schema):
            source["sha256"]["../../" + path.relative_to(data).as_posix()] = hash_file(path)
    for split in rft.SPLITS:
        messages = [{"role": "system", "content": "Classify dispute. Return JSON code."},
                    {"role": "user", "content": f"Unique {split} input."},
                    {"role": "assistant", "content": '{"code":"A"}'}]
        write_json(pack / f"{split}.jsonl", {"messages": messages})
        write_json(pack / f"{split}.meta.jsonl", {"id": f"a-code-{split}-0000", "pack": "a-code", "split": split,
                                                "subtask": "dispute", "target": {"code": "A"}})
        source["counts"][split] = {"total": 1}
        for suffix in ("", ".meta"):
            name = f"{split}{suffix}.jsonl"
            source["sha256"][name] = hash_file(pack / name)
    write_json(pack / "manifest.json", source)
    return pack


def repin(pack, *names):
    manifest = json.loads((pack / "manifest.json").read_text())
    for name in names:
        manifest["sha256"][name] = hash_file(pack / name)
    write_json(pack / "manifest.json", manifest)


def test_preparation_preserves_prompts_and_frozen_evaluation(pack, tmp_path):
    before = {path: hash_file(path) for path in pack.parent.parent.rglob("*") if path.is_file()}
    output = tmp_path / "output"
    manifest = rft.prepare(output, pack_dir=pack)
    assert manifest["status"] == "offline_prepared_not_submitted"
    assert manifest["split_isolation"]["overlaps"] == []
    for split in ("train", "val"):
        row = read_jsonl(output / f"{split}.rft.jsonl")[0]
        source = read_jsonl(pack / f"{split}.jsonl")[0]
        assert row == {"messages": source["messages"][:-1], "reference_code": "A"}
        assert validate_jsonl(output / f"{split}.rft.jsonl", kind="rft", required_keys=["reference_code"]).valid
    assert not (output / "test.rft.jsonl").exists()
    assert not (output / "realistic.rft.jsonl").exists()
    assert all(hash_file(path) == digest for path, digest in before.items())
    assert manifest["output_sha256"] == {name: hash_file(output / name) for name in ("train.rft.jsonl", "val.rft.jsonl", "grader.json")}
    assert rft.prepare(output, pack_dir=pack) == manifest


def test_changed_source_hash_fails_before_writing(pack, tmp_path):
    with (pack / "test.jsonl").open("a", encoding="utf-8") as stream:
        stream.write("\n")
    with pytest.raises(ValueError, match="Frozen source hash mismatch: test.jsonl"):
        rft.prepare(tmp_path / "output", pack_dir=pack)
    assert not (tmp_path / "output").exists()


@pytest.mark.parametrize("change", ["target", "prompt", "id", "extra_message"])
def test_invalid_metadata_or_prompt_fails_even_with_updated_hashes(pack, tmp_path, change):
    row = read_jsonl(pack / "train.jsonl")[0]
    meta = read_jsonl(pack / "train.meta.jsonl")[0]
    if change == "target":
        meta["target"] = {"code": "B"}
    elif change == "prompt":
        row["messages"][0]["content"] = "New prompt."
    elif change == "id":
        meta["id"] = "a-code-test-0000"
    else:
        row["messages"].insert(1, {"role": "assistant", "content": "Hidden target"})
    write_json(pack / "train.jsonl", row)
    write_json(pack / "train.meta.jsonl", meta)
    repin(pack, "train.jsonl", "train.meta.jsonl")
    with pytest.raises(ValueError):
        rft.prepare(tmp_path / "output", pack_dir=pack)
    assert not (tmp_path / "output").exists()


def test_training_evaluation_overlap_is_rejected(pack, tmp_path):
    row = deepcopy(read_jsonl(pack / "train.jsonl")[0])
    write_json(pack / "test.jsonl", row)
    repin(pack, "test.jsonl")
    with pytest.raises(DatasetValidationError, match="split contamination"):
        rft.prepare(tmp_path / "output", pack_dir=pack)


def test_refuses_source_directory_and_existing_different_artifacts(pack, tmp_path):
    with pytest.raises(ValueError, match="separate"):
        rft.prepare(pack, pack_dir=pack)
    output = tmp_path / "output"
    output.mkdir()
    (output / "grader.json").write_text("old experiment", encoding="utf-8")
    with pytest.raises(ValueError, match="different existing artifact: grader.json"):
        rft.prepare(output, pack_dir=pack)
    assert (output / "grader.json").read_text() == "old experiment"
    assert not (output / "train.rft.jsonl").exists()


def test_actual_track_a_pack_is_reproducible_and_keeps_holdouts(tmp_path):
    manifest = rft.prepare(tmp_path / "actual")
    assert {split: value["rows"] for split, value in manifest["prepared_splits"].items()} == {"train": 1000, "val": 100}
    assert {split: value["rows"] for split, value in manifest["evaluation"].items()} == {"test": 300, "realistic": 20}
    assert manifest["grader"]["source_sha256"] == hashlib.sha256(rft.GRADER_SOURCE.encode()).hexdigest()


def test_single_user_conversion_preserves_text_labels_and_frozen_inference(pack, tmp_path):
    original_dir, converted_dir = tmp_path / "original", tmp_path / "converted"
    original = rft.prepare(original_dir, pack_dir=pack)
    original_hashes = {path: hash_file(path) for path in original_dir.iterdir()}
    converted = rft.prepare(converted_dir, pack_dir=pack, message_format="single-user")
    assert converted["training_message_transform"]["applies_to"] == ["train", "val"]
    assert converted["evaluation"] == original["evaluation"]
    assert converted["source_sha256"] == original["source_sha256"]
    for split in ("train", "val"):
        source = read_jsonl(pack / f"{split}.jsonl")[0]
        row = read_jsonl(converted_dir / f"{split}.rft.jsonl")[0]
        assert row == {"messages": [{"role": "user", "content":
                       source["messages"][0]["content"] + "\n\n" + source["messages"][1]["content"]}],
                       "reference_code": "A"}
        assert converted["prepared_splits"][split]["source_prompt_messages_sha256"] == original["prepared_splits"][split]["prompt_messages_sha256"]
        assert converted["prepared_splits"][split]["source_ids_sha256"] == original["prepared_splits"][split]["source_ids_sha256"]
    assert rft.prepare(converted_dir, pack_dir=pack, message_format="single-user") == converted
    assert all(hash_file(path) == digest for path, digest in original_hashes.items())
    with pytest.raises(ValueError, match="different existing artifact"):
        rft.prepare(original_dir, pack_dir=pack, message_format="single-user")


def test_unknown_message_format_rejected_before_any_write(pack, tmp_path):
    output = tmp_path / "invalid"
    with pytest.raises(ValueError, match="message_format"):
        rft.prepare(output, pack_dir=pack, message_format="developer")
    assert not output.exists()


def test_runner_reconstructs_recorded_format_and_rejects_manifest_tampering(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from labs.lab02 import run_preview as run

    output = tmp_path / "prepared"
    manifest = rft.prepare(output, message_format="single-user")
    budget = tmp_path / "budget.json"
    write_json(budget, {"spend_entry": "test-reservation"})
    monkeypatch.setattr(run, "check_budget", lambda _: {"spend_entry": "test-reservation"})
    settings = SimpleNamespace(project_endpoint="https://project.example.test", openai_endpoint="https://account.example.test")
    identity = run.context(settings, output, budget, "project", "test")
    assert identity["prepared_manifest_sha256"] == hash_file(output / "manifest.json")
    assert identity["training_sha256"] == manifest["output_sha256"]["train.rft.jsonl"]
    manifest["training_message_transform"]["separator"] = "changed"
    write_json(output / "manifest.json", manifest)
    with pytest.raises(ValueError, match="different existing artifact: manifest.json"):
        run.context(settings, output, budget, "project", "test")
