import json
from pathlib import Path

import pytest

from fsi_ft.data import (
    DatasetValidationError, canonical_record_hash, hash_file, prompt_hash,
    read_jsonl, rft_record, sft_record, validate_jsonl, validate_split_isolation,
    write_jsonl,
)

FIXTURES = Path(__file__).parent / "fixtures" / "data"


def test_jsonl_roundtrip_hash_and_utf8(tmp_path):
    rows = [sft_record("Where is my café refund?", "REFUND", system="Select a label.")]
    path = tmp_path / "data.jsonl"
    result = write_jsonl(path, rows)
    assert read_jsonl(path) == rows
    assert result == hash_file(path)
    assert len(result) == 64
    assert b"\r\n" not in path.read_bytes()
    assert validate_jsonl(path).require_valid().rows == 1


def test_hash_is_independent_of_object_key_order():
    assert canonical_record_hash({"a": 1, "b": 2}) == canonical_record_hash({"b": 2, "a": 1})
    assert canonical_record_hash({"a": 1}) != canonical_record_hash({"a": "1"})


@pytest.mark.parametrize("contents", ['{"a":NaN}\n', '{"a":1,"a":2}\n', '[]\n', '\n', ''])
def test_reader_rejects_non_json_objects_and_empty_records(tmp_path, contents):
    path = tmp_path / "invalid.jsonl"
    path.write_text(contents, encoding="utf-8")
    with pytest.raises(DatasetValidationError):
        read_jsonl(path)
    assert not validate_jsonl(path).valid


def test_failed_serialization_does_not_overwrite_previous_file(tmp_path):
    path = tmp_path / "keep.jsonl"
    path.write_text("existing", encoding="utf-8")
    with pytest.raises(ValueError):
        write_jsonl(path, [{"value": float("nan")}])
    assert path.read_text() == "existing"


def test_sft_and_rft_have_distinct_target_contracts():
    sft = validate_jsonl(FIXTURES / "sft.jsonl")
    assert sft.valid
    assert sft.roles == {"assistant": 2, "system": 2, "user": 2}
    assert validate_jsonl(FIXTURES / "rft.jsonl", kind="rft", required_keys=["reference_answer"]).valid
    assert not validate_jsonl(FIXTURES / "rft.jsonl").valid
    assert not validate_jsonl(FIXTURES / "sft.jsonl", kind="rft").valid


def test_record_builders_reject_empty_text_and_reference_collision():
    with pytest.raises(DatasetValidationError):
        sft_record("", "label")
    with pytest.raises(DatasetValidationError):
        rft_record("question", {"messages": []})
    assert rft_record("question", {"reference_answer": "yes"})["messages"][-1]["role"] == "user"


def test_duplicates_detect_inputs_even_if_targets_and_system_differ(tmp_path):
    first = sft_record("A repeated input", "LABEL_A", system="First instructions")
    second = sft_record("A repeated input", "LABEL_B", system="Different instructions")
    assert prompt_hash(first) == prompt_hash(second)
    path = tmp_path / "duplicates.jsonl"
    write_jsonl(path, [first, second])
    report = validate_jsonl(path)
    assert not report.valid
    assert report.duplicate_prompts == 1
    assert report.duplicate_rows == 0
    assert validate_jsonl(path, allow_duplicate_prompts=True).valid


def test_split_leakage_is_not_hidden_by_changed_gold(tmp_path):
    train, test = tmp_path / "train.jsonl", tmp_path / "test.jsonl"
    write_jsonl(train, [sft_record("Same document", "A")])
    write_jsonl(test, [sft_record("Same document", "B")])
    with pytest.raises(DatasetValidationError, match="contamination"):
        validate_split_isolation({"train": train, "test": test})
    write_jsonl(test, [sft_record("Independent document", "A")])
    result = validate_split_isolation({"train": train, "test": test})
    assert result["overlaps"] == []
    assert result["record_counts"] == {"train": 1, "test": 1}
    assert result["sha256"]["test"] == hash_file(test)


def test_split_identity_can_group_related_documents(tmp_path):
    first, second = tmp_path / "first.jsonl", tmp_path / "second.jsonl"
    write_jsonl(first, [{"input": "one rendering", "source": "doc1"}])
    write_jsonl(second, [{"input": "a paraphrase", "source": "doc1"}])
    assert validate_split_isolation({"train": first, "test": second})["overlaps"] == []
    with pytest.raises(DatasetValidationError, match="contamination"):
        validate_split_isolation({"train": first, "test": second}, key="source")


@pytest.mark.parametrize("payload", [
    "api_key = " + "x" * 32,
    "Bearer " + "a" * 24,
    "sk-" + "a" * 24,
    "-----BEGIN " + "PRIVATE KEY-----",
    '{"client_secret":"' + "x" * 24 + '"}',
])
def test_secret_detection_never_echoes_the_secret(tmp_path, payload):
    path = tmp_path / "secret.jsonl"
    write_jsonl(path, [sft_record(payload, "OK")])
    report = validate_jsonl(path)
    assert not report.valid
    assert any(issue.code == "record.secret" for issue in report.issues)
    assert payload not in json.dumps(report.to_dict())


def test_nested_secret_key_is_detected(tmp_path):
    path = tmp_path / "reference.jsonl"
    record = rft_record("question", {"reference": {"api_key": "not-a-real-key"}})
    write_jsonl(path, [record])
    assert not validate_jsonl(path, kind="rft").valid


def test_task_json_schema_and_missing_reference_keys(tmp_path):
    path = tmp_path / "rft.jsonl"
    write_jsonl(path, [rft_record("Pick a number", {"reference_answer": 3})])
    schema = {"type": "object", "properties": {"reference_answer": {"type": "string"}}}
    report = validate_jsonl(path, kind="rft", schema=schema)
    assert any(issue.code == "record.schema" for issue in report.issues)
    assert not validate_jsonl(path, kind="rft", required_keys=["tests"]).valid


def test_tool_sequence_requires_matching_unique_calls(tmp_path):
    messages = [
        {"role": "user", "content": "Inspect the record"},
        {"role": "assistant", "tool_calls": [{"id": "call1", "type": "function", "function": {"name": "lookup", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "call1", "content": "Matched"},
        {"role": "assistant", "content": "Done"},
    ]
    path = tmp_path / "tools.jsonl"
    write_jsonl(path, [{"messages": messages}])
    assert validate_jsonl(path).valid
    messages[2]["tool_call_id"] = "unknown"
    write_jsonl(path, [{"messages": messages}])
    assert not validate_jsonl(path).valid


def test_malformed_message_types_are_reported_instead_of_crashing(tmp_path):
    path = tmp_path / "malformed.jsonl"
    write_jsonl(path, [{"messages": [{"role": [], "content": {}}, "invalid", {"role": "assistant", "content": "ok"}]}])
    report = validate_jsonl(path)
    assert not report.valid
    assert {"message.role", "message.invalid", "messages.user"}.issubset({issue.code for issue in report.issues})
