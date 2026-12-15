"""Train-data isolation and fail-closed export tests; no service calls."""
import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.mc03 import distillation as d


def teacher():
    registry = {"name": "model_test", "version": "1", "weightType": "LoRA",
                "derivedModelInformation": {"baseModel": d.BASE}}
    return {"base_model": d.BASE, "weight_type": "LoRA", "base_model_verified": True,
            "response_source": "managed_compute", "registered_model": "model_test",
            "adapter_deployment": "fsi-mc03-teacher-test", "model_license": "Apache-2.0",
            "registry_record": registry, "registry_record_sha256": d.digest(registry)}


def record():
    return d.prepare_prompts(d.ROOT / d.TRAIN_PATH, 12)[0]


class Safe:
    def check_input(self, _):
        return {"passed": True}

    def check_output(self, _):
        return {"passed": True}


def capture():
    def call(*args, **kw):
        assert kw["timeout"] <= 30
        return SimpleNamespace(output='{"code":"UNKNOWN"}', prompt_tokens=10, completion_tokens=5,
                               latency_seconds=0.1, response_diagnostics={"finish_reason": "stop"})
    return d.capture_teacher(call, [record()], teacher(), Safe())


def test_real_training_subset_has_no_gold():
    a = d.prepare_prompts(d.ROOT / "data/packs/a-code/train.jsonl")
    b = d.prepare_prompts(d.ROOT / "data/packs/a-code/train.jsonl")
    assert a == b and len(a) == 12
    assert len({x["case_id"] for x in a}) == 12
    assert all(x["source_split"] == "train" and "gold" not in x for x in a)
    assert all(m["role"] != "assistant" for x in a for m in x["messages"])


@pytest.mark.parametrize("name", ["test.jsonl", "val.jsonl", "sealed-v3/test.jsonl"])
def test_heldout_filename_refused(name):
    with pytest.raises(ValueError):
        d.prepare_prompts(d.ROOT / "data/packs/a-code" / name)


def test_proprietary_or_unverified_teacher_refused():
    for change in ({"base_model": "MAI-Code-1.1-Flash"}, {"base_model_verified": False},
                   {"weight_type": "base"}, {"model_license": "proprietary"}):
        with pytest.raises(ValueError):
            d.capture_teacher(lambda *a: None, [record()], {**teacher(), **change}, Safe())


def test_input_safety_stops_inference():
    safety = Safe()
    safety.check_input = lambda _: {"passed": None}
    def call(*a, **kw):
        pytest.fail("Blocked input must never reach teacher")
    result = d.capture_teacher(call, [record()], teacher(), safety)
    assert result["rows"][0]["error"] == "input_safety_not_passed"


def test_exception_retained_without_sensitive_message():
    def call(*a, **kw):
        raise RuntimeError("sensitive exception payload")
    result = d.capture_teacher(call, [record()], teacher(), Safe())
    assert result["rows"][0]["error"] == "RuntimeError"
    assert result["status"] == "incomplete" and result["successful"] == 0
    assert "sensitive" not in json.dumps(result)


def test_export_preserves_answer_and_manifest(tmp_path):
    data = capture()
    result = d.write_student(data, tmp_path)
    assert result["accepted"] == 1 and result["training_status"] == "not_submitted"
    output = tmp_path / "student.train.jsonl"
    assert d.digest(output.read_bytes()) == result["student_train_sha256"]
    assert json.loads(output.read_text())["messages"][-1]["content"] == data["rows"][0]["output"]
    with pytest.raises(FileExistsError):
        d.write_student(data, tmp_path)


@pytest.mark.parametrize("change", [{"finish_reason": "length"}, {"output_safety": {"passed": False}},
                                    {"input_safety": {"passed": None}}, {"error": "TimeoutError"}])
def test_unsafe_incomplete_or_failed_label_rejected(tmp_path, change):
    data = capture()
    data["rows"][0].update(change)
    assert d.write_student(data, tmp_path)["accepted"] == 0


def test_invalid_code_rejected_even_if_safe(tmp_path):
    data = capture()
    row = data["rows"][0]
    row["output"] = '{"code":"INVENTED"}'
    row["output_sha256"] = d.digest(row["output"].encode())
    assert d.write_student(data, tmp_path)["rejected"] == 1


def test_export_rejects_changed_prompt_and_heldout(tmp_path):
    for change in ({"source_split": "development"}, {"prompt_sha256": "x"}):
        data = capture()
        data["rows"][0].update(change)
        with pytest.raises(ValueError):
            d.write_student(data, tmp_path)


def test_duplicate_case_refused(tmp_path):
    data = capture()
    data["rows"].append(copy.deepcopy(data["rows"][0]))
    with pytest.raises(ValueError):
        d.write_student(data, tmp_path)


def test_self_consistent_injected_prompt_still_refused(tmp_path):
    data = capture()
    row = data["rows"][0]
    row["messages"] = [{"role": "user", "content": "An unrelated held-out prompt"}]
    row["prompt_sha256"] = d.digest(row["messages"])
    with pytest.raises(ValueError, match="source training row"):
        d.write_student(data, tmp_path)
