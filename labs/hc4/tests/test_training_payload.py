"""Small fixture checks for deterministic HC4 payload transformations.

The expensive R1 verifier is replaced only at that boundary. Native training
input validation, prompt transformation and grader-reference creation are real.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from labs.hc4 import r0, r1, rft_grader, training, training_admission, training_payload as payload


def write(path, value, *, lines=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = ("".join(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n" for row in value)
           if lines else json.dumps(value, sort_keys=True, ensure_ascii=False) + "\n")
    path.write_bytes(raw.encode("utf-8"))


@pytest.fixture
def prepared_input(tmp_path, monkeypatch):
    def build(pack="b-code", rung="sft", suffix="Use every native code.\nKeep café text."):
        source = {}
        contract = {"splits": {"sealed_final": {"path": "data/sealed-must-not-open/items.jsonl"}},
                    "source_sha256": source}
        if pack == "banking77":
            contract.update(pack=pack, licence="CC-BY-4.0")
            write(tmp_path / "data/lab00/labels.json", ["alpha", "beta"])
        else:
            contract["provenance"] = {"pack": pack, "train_validation_generator_version": "1.7.8"}
            schema_path = f"data/schemas/round3/{pack}.fixture.schema.json"
            schema = {"type": "object", "additionalProperties": False,
                      "required": ["code", "transaction_codes"],
                      "properties": {"code": {"type": "array", "minItems": 1, "maxItems": 3,
                          "uniqueItems": True, "items": {"type": "string", "enum": ["A", "B", "UNKNOWN"]}},
                          "transaction_codes": {"type": "array", "minItems": 1, "maxItems": 3,
                          "items": {"type": "string", "enum": ["A", "B", "UNKNOWN"]}}}}
            write(tmp_path / schema_path, schema)
            source[schema_path] = r0.sha(tmp_path / schema_path)
        originals = {}
        for split, n in (("train", 2), ("validation", 1)):
            name = split if pack == "banking77" or split == "train" else "val"
            relative = (f"data/lab00/{name}.jsonl" if pack == "banking77" else
                        f"data/packs/{pack}/round3/{name}.jsonl")
            rows, metadata = [], []
            for index in range(n):
                gold = "alpha" if pack == "banking77" else {"code": ["B", "A"], "transaction_codes": ["B", "A", "B"]}
                assistant = gold if isinstance(gold, str) else json.dumps(gold, ensure_ascii=False)
                rows.append({"messages": [{"role": "system", "content": "Native system " + str(index)},
                    {"role": "user", "content": f"{split} input {index}: café\nMore text."},
                    {"role": "assistant", "content": assistant}]})
                metadata.append({"pack": pack, "subtask": "fixture", "target": gold})
            write(tmp_path / relative, rows, lines=True)
            contract["splits"][split] = {"path": relative, "sha256": r0.sha(tmp_path / relative), "rows": n}
            if pack != "banking77":
                meta_path = relative.replace(".jsonl", ".meta.jsonl")
                write(tmp_path / meta_path, metadata, lines=True)
                source[meta_path] = r0.sha(tmp_path / meta_path)
            originals[split] = rows
        contract["contract_sha256"] = r0.canonical_hash(contract)
        write(tmp_path / r0.contract_path(pack), contract)
        slot = training.SLOTS[pack, rung]
        original_evidence = tmp_path / "outputs/original-r1/proof.json"
        write(original_evidence, {"fixture": "Original R1 evidence bound by verified admission"})
        receipt = {"status": "offline_admissible", "execution_enabled": False, "pack": pack, "rung": rung,
                   "adapter_slot": slot, "prompt_suffix": suffix, "base_model_pin": r0.BASE,
                   "G1": {"passed": True}, "contract_sha256": contract["contract_sha256"],
                   "headroom_event_id": "fixture-fresh-G1",
                   "evidence_sha256": {original_evidence.relative_to(tmp_path).as_posix(): r0.sha(original_evidence)}}
        receipt["receipt_sha256"] = r0.canonical_hash(receipt)
        admission = tmp_path / "outputs/admission/receipt.json"
        write(admission, receipt)
        calls = []
        def verified(value, *, root):
            assert value == receipt and Path(root) == tmp_path
            calls.append(deepcopy(value))
            return value
        monkeypatch.setattr(training_admission, "verify_receipt", verified)
        return admission, receipt, originals, calls
    return build


def read_rows(root, manifest, split, *, mapping=False):
    entry = manifest["files"][split]
    if mapping:
        entry = entry["row_map"]
    path = root / entry["path"]
    assert r0.sha(path) == entry["sha256"]
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def make(root, admission, **kwargs):
    return payload.prepare(admission, root / "outputs/prepared", resource_hashes={"primary": "a"*64, "secondary": "b"*64},
                           root=root, **kwargs)


@pytest.mark.parametrize("pack,slot,resource", [("banking77", 1, "secondary"), ("b-code", 5, "primary")])
@pytest.mark.parametrize("suffix", ["", " Use the native output schema.\nKeep café. "])
def test_sft_has_explicit_mapping_and_exact_r1_suffix_parity(tmp_path, prepared_input, pack, slot, resource, suffix):
    admission, receipt, original, calls = prepared_input(pack=pack, suffix=suffix)
    result = make(tmp_path, admission)
    assert calls == [receipt]
    assert result["adapter_slot"] == slot and result["resource_alias"] == resource
    assert result["hyperparameters"] == {"batch_size": 1, "learning_rate_multiplier": 0.3, "n_epochs": 1}
    assert result["execution_enabled"] is False
    assert result["admission"]["file_sha256"] == r0.sha(admission)
    assert "evidence_sha256" not in json.dumps(result)
    for split in ("train", "validation"):
        rows, mapping = read_rows(tmp_path, result, split), read_rows(tmp_path, result, split, mapping=True)
        for before, after, binding in zip(original[split], rows, mapping, strict=True):
            effective = r1.with_suffix([{"messages": before["messages"][:-1]}], suffix)[0]
            assert after["messages"][:-1] == effective["messages"]
            assert after["messages"][-1] == before["messages"][-1]
            assert binding["native_row_sha256"] == r0.canonical_hash(before)
            assert binding["prepared_row_sha256"] == r0.canonical_hash(after)
            assert binding["case_id"] == training.input_identity(before)


def test_rft_single_user_preserves_text_gold_and_original_reference(tmp_path, prepared_input):
    admission, receipt, original, _ = prepared_input(rung="rft")
    recipe = {"batch_size": 1, "n_epochs": 1, "learning_rate_multiplier": 0.3,
              "compute_multiplier": 1, "eval_interval": 5, "eval_samples": 2}
    result = make(tmp_path, admission, rft_hyperparameters=recipe)
    assert result["adapter_slot"] == 7 and result["resource_alias"] == "primary"
    assert result["hyperparameters"] == recipe
    data = training.load_inputs("b-code", root=tmp_path)
    for split in ("train", "validation"):
        rows, mapping = read_rows(tmp_path, result, split), read_rows(tmp_path, result, split, mapping=True)
        for native, after, bound in zip(data["records"][split], rows, mapping, strict=True):
            effective = r1.with_suffix([native], receipt["prompt_suffix"])[0]
            assert after["messages"] == [{"role": "user", "content": effective["messages"][0]["content"] + "\n\n" + native["messages"][1]["content"]}]
            reference = rft_grader.reference_for_record(native)
            assert after["reference_coding"] == reference
            assert reference["record_sha256"] == native["binding_sha256"]
            assert bound["effective_native_record_sha256"] == effective["binding_sha256"]
            assert bound["reference_coding_sha256"] == r0.canonical_hash(reference)
            assert rft_grader.grade({"output_text": json.dumps(native["gold"])}, after) == 1


@pytest.mark.parametrize("recipe", [None, {}, {"batch_size": 1}, {"n_epochs": 1},
    {"batch_size": True, "n_epochs": 1}, {"batch_size": 1.5, "n_epochs": 1},
    {"batch_size": 1, "n_epochs": 0}, {"batch_size": 1, "n_epochs": 1, "compute_multiplier": float("inf")},
    {"batch_size": 1, "n_epochs": 1, "learning_rate_multiplier": float("nan")},
    {"batch_size": "auto", "n_epochs": 1}, {"batch_size": 1, "n_epochs": 1, "unknown": 3}])
def test_rft_never_adopts_an_implicit_or_nonfinite_recipe(tmp_path, prepared_input, recipe):
    admission, *_ = prepared_input(rung="rft")
    with pytest.raises(ValueError, match="caller-supplied"):
        make(tmp_path, admission, rft_hyperparameters=recipe)
    assert not (tmp_path / "outputs/prepared").exists()


def test_sft_refuses_rft_settings(tmp_path, prepared_input):
    admission, *_ = prepared_input()
    with pytest.raises(ValueError, match="cannot change"):
        make(tmp_path, admission, rft_hyperparameters={"batch_size": 1, "n_epochs": 1})


@pytest.mark.parametrize("pack,rung", [("a-extract", "sft"), ("b-extract", "sft"), ("a-code", "sft"), ("a-code", "rft")])
def test_stopped_and_incomplete_slots_are_not_payload_eligible(tmp_path, prepared_input, pack, rung):
    admission, *_ = prepared_input(pack=pack, rung=rung)
    with pytest.raises(ValueError, match="Only eligible slots"):
        make(tmp_path, admission)
    assert not (tmp_path / "outputs/prepared").exists()


def test_failed_fresh_verifier_prevents_any_input_read_or_output(tmp_path, prepared_input, monkeypatch):
    admission, *_ = prepared_input()
    def denied(*args, **kwargs):
        raise ValueError("Cleanup or fresh G1 failed")
    monkeypatch.setattr(training_admission, "verify_receipt", denied)
    monkeypatch.setattr(training, "load_inputs", lambda *a, **k: pytest.fail("Read data after denied admission"))
    with pytest.raises(ValueError, match="Cleanup or fresh G1"):
        make(tmp_path, admission)
    assert not (tmp_path / "outputs/prepared").exists()


def test_preparation_never_opens_sealed_contents(tmp_path, prepared_input, monkeypatch):
    admission, *_ = prepared_input()
    native_open = Path.open
    def checked(path, *args, **kwargs):
        assert not any(part.startswith("sealed") for part in path.parts), "Opened sealed content"
        return native_open(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", checked)
    assert make(tmp_path, admission)["execution_enabled"] is False


@pytest.mark.parametrize("resources", [{"primary": "a"*64}, {"primary": "a"*64, "secondary": "a"*64},
    {"primary": "invalid", "secondary": "b"*64}])
def test_resource_identity_must_bind_two_distinct_known_resources(tmp_path, prepared_input, resources):
    admission, *_ = prepared_input()
    with pytest.raises(ValueError, match="two distinct"):
        payload.prepare(admission, tmp_path / "outputs/prepared", resource_hashes=resources, root=tmp_path)


def test_native_hash_change_and_output_reuse_fail_closed(tmp_path, prepared_input):
    admission, _, original, _ = prepared_input()
    result = make(tmp_path, admission)
    before = (tmp_path / result["files"]["train"]["path"]).read_bytes()
    with pytest.raises(ValueError, match="new output"):
        make(tmp_path, admission)
    assert (tmp_path / result["files"]["train"]["path"]).read_bytes() == before
    rows = deepcopy(original["train"])
    rows[0]["messages"][-1]["content"] = '{"code":["UNKNOWN"],"transaction_codes":["UNKNOWN"]}'
    write(tmp_path / "data/packs/b-code/round3/train.jsonl", rows, lines=True)
    with pytest.raises(ValueError, match="bytes changed"):
        payload.prepare(admission, tmp_path / "outputs/another", resource_hashes={"primary": "a"*64, "secondary": "b"*64}, root=tmp_path)
    assert not (tmp_path / "outputs/another").exists()


def test_payload_and_mapping_are_deterministic_across_new_destinations(tmp_path, prepared_input):
    admission, *_ = prepared_input()
    first = make(tmp_path, admission)
    second = payload.prepare(admission, tmp_path / "outputs/second", resource_hashes={"primary": "a"*64, "secondary": "b"*64}, root=tmp_path)
    for split in ("train", "validation"):
        assert first["files"][split]["sha256"] == second["files"][split]["sha256"]
        assert first["files"][split]["row_map"]["sha256"] == second["files"][split]["row_map"]["sha256"]


def test_output_and_admission_paths_cannot_escape_outputs(tmp_path, prepared_input):
    admission, *_ = prepared_input()
    with pytest.raises(ValueError, match="under this repository"):
        payload.prepare(admission, tmp_path / "data/wrong", resource_hashes={}, root=tmp_path)
    with pytest.raises(ValueError, match="left the source"):
        payload.prepare(admission, tmp_path.parent / "outside", resource_hashes={}, root=tmp_path)


def save_manifest(root, value):
    value["manifest_sha256"] = r0.canonical_hash(
        {key: item for key, item in value.items() if key != "manifest_sha256"})
    path = root / "outputs/prepared/payload-manifest.json"
    write(path, value)
    return path


@pytest.mark.parametrize("pack,rung", [("banking77", "sft"), ("b-code", "sft"), ("b-code", "rft")])
def test_verify_reconstructs_all_slots_without_modifying_files_or_reading_sealed_data(
        tmp_path, prepared_input, monkeypatch, pack, rung):
    admission, receipt, _, calls = prepared_input(pack=pack, rung=rung)
    recipe = {"batch_size": 1, "n_epochs": 1, "compute_multiplier": 1, "eval_samples": 1}
    result = make(tmp_path, admission, **({"rft_hyperparameters": recipe} if rung == "rft" else {}))
    files = [path for path in tmp_path.rglob("*") if path.is_file()]
    before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in files}
    native_open = Path.open
    def checked(path, *args, **kwargs):
        assert not any(part.startswith("sealed") for part in path.parts), "Opened sealed content"
        return native_open(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", checked)
    assert payload.verify("outputs/prepared/payload-manifest.json", root=tmp_path) == result
    assert calls == [receipt, receipt]
    assert before == {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in files}
    assert {path for path in tmp_path.rglob("*") if path.is_file()} == set(files)


@pytest.mark.parametrize("change", [
    lambda value: value.update(model="another-model"),
    lambda value: value.update(pack="banking77"),
    lambda value: value.update(adapter_slot=7),
    lambda value: value.update(prompt_suffix="Use a different prompt."),
    lambda value: value.update(contract_sha256="c" * 64),
    lambda value: value.update(base_model_pin="another-base"),
    lambda value: value.update(resource_alias="secondary"),
    lambda value: value.update(resource_sha256="b" * 64),
    lambda value: value.update(resource_env_file=".env.somewhere-else"),
    lambda value: value.update(hyperparameters={"batch_size": 8, "n_epochs": 1, "learning_rate_multiplier": 0.3}),
    lambda value: value.update(execution_enabled=True),
    lambda value: value["files"]["train"].update(rows=1),
    lambda value: value["files"]["train"]["row_map"].update(rows=1),
    lambda value: value["admission"].update(headroom_event_id="another-headroom"),
    lambda value: value["data_bindings"].update({"data/sealed-must-not-open/items.jsonl": "c" * 64}),
])
def test_verify_rejects_rehashed_manifest_assertions(tmp_path, prepared_input, change):
    admission, *_ = prepared_input()
    result = make(tmp_path, admission)
    change(result)
    path = save_manifest(tmp_path, result)
    with pytest.raises(ValueError, match="does not reproduce"):
        payload.verify(path, root=tmp_path)


@pytest.mark.parametrize("mapping", [False, True])
def test_verify_rejects_tampered_payload_or_map_even_after_every_local_hash_is_recomputed(
        tmp_path, prepared_input, mapping):
    admission, *_ = prepared_input()
    result = make(tmp_path, admission)
    entry = result["files"]["train"]["row_map"] if mapping else result["files"]["train"]
    artifact = tmp_path / entry["path"]
    rows = [json.loads(line) for line in artifact.read_text(encoding="utf-8").splitlines()]
    if mapping:
        rows[0]["gold_sha256"] = "c" * 64
    else:
        rows[0]["messages"][-1]["content"] = '{"code":["UNKNOWN"],"transaction_codes":["UNKNOWN"]}'
    write(artifact, rows, lines=True)
    entry["sha256"] = hashlib.sha256(artifact.read_bytes()).hexdigest()
    manifest_path = save_manifest(tmp_path, result)
    with pytest.raises(ValueError, match="does not reproduce"):
        payload.verify(manifest_path, root=tmp_path)
    assert [json.loads(line) for line in artifact.read_text(encoding="utf-8").splitlines()] == rows


def test_verify_rejects_payload_bytes_changed_without_a_manifest_edit(tmp_path, prepared_input):
    admission, *_ = prepared_input()
    result = make(tmp_path, admission)
    path = tmp_path / result["files"]["validation"]["path"]
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Evidence hash changed"):
        payload.verify("outputs/prepared/payload-manifest.json", root=tmp_path)


def test_verify_rejects_changed_native_bytes_and_preserves_the_prepared_payload(tmp_path, prepared_input):
    admission, _, original, _ = prepared_input()
    result = make(tmp_path, admission)
    artifact = tmp_path / result["files"]["train"]["path"]
    before = artifact.read_bytes()
    rows = deepcopy(original["train"])
    rows[0]["messages"][1]["content"] += " changed"
    write(tmp_path / "data/packs/b-code/round3/train.jsonl", rows, lines=True)
    with pytest.raises(ValueError, match="bytes changed"):
        payload.verify("outputs/prepared/payload-manifest.json", root=tmp_path)
    assert artifact.read_bytes() == before


def test_verify_requires_same_admission_file_bytes_even_if_json_content_is_unchanged(tmp_path, prepared_input):
    admission, *_ = prepared_input()
    make(tmp_path, admission)
    admission.write_bytes(admission.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="does not reproduce"):
        payload.verify("outputs/prepared/payload-manifest.json", root=tmp_path)


def test_verify_reruns_fresh_admission_before_native_input_reads(tmp_path, prepared_input, monkeypatch):
    admission, *_ = prepared_input()
    make(tmp_path, admission)
    def denied(*args, **kwargs):
        raise ValueError("The original R1 evidence no longer reproduces")
    monkeypatch.setattr(training_admission, "verify_receipt", denied)
    monkeypatch.setattr(training, "load_inputs", lambda *a, **k: pytest.fail("Read data after denied admission"))
    with pytest.raises(ValueError, match="original R1"):
        payload.verify("outputs/prepared/payload-manifest.json", root=tmp_path)


def test_verify_rejects_rehashed_source_identity(tmp_path, prepared_input):
    admission, *_ = prepared_input()
    result = make(tmp_path, admission)
    result["source_sha256"]["labs/hc4/training_payload.py"] = "c" * 64
    manifest_path = save_manifest(tmp_path, result)
    with pytest.raises(ValueError, match="source changed"):
        payload.verify(manifest_path, root=tmp_path)


def test_verify_rechecks_source_after_payload_reads(tmp_path, prepared_input, monkeypatch):
    admission, *_ = prepared_input()
    result = make(tmp_path, admission)
    calls = []
    def sources():
        calls.append(True)
        value = deepcopy(result["source_sha256"])
        if len(calls) == 4:
            value["labs/hc4/training_payload.py"] = "c" * 64
        return value
    monkeypatch.setattr(payload, "_sources", sources)
    with pytest.raises(ValueError, match="source changed during verification"):
        payload.verify("outputs/prepared/payload-manifest.json", root=tmp_path)


def test_verify_rechecks_native_inputs_after_payload_reads(tmp_path, prepared_input, monkeypatch):
    admission, *_ = prepared_input()
    result = make(tmp_path, admission)
    artifact = tmp_path / result["files"]["train"]["path"]
    native = tmp_path / "data/packs/b-code/round3/train.jsonl"
    original_read = Path.read_bytes
    changed = []
    def read_bytes(path):
        value = original_read(path)
        if path == artifact and not changed:
            native.write_bytes(original_read(native) + b"\n")
            changed.append(True)
        return value
    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    with pytest.raises(ValueError, match="Evidence hash changed"):
        payload.verify("outputs/prepared/payload-manifest.json", root=tmp_path)


@pytest.mark.parametrize("field", ["payload", "map", "admission"])
def test_verify_never_follows_rehashed_untrusted_paths(tmp_path, prepared_input, monkeypatch, field):
    admission, *_ = prepared_input()
    result = make(tmp_path, admission)
    outside = tmp_path.parent / "not-in-this-repository.json"
    if field == "payload":
        result["files"]["train"]["path"] = str(outside)
    elif field == "map":
        result["files"]["train"]["row_map"]["path"] = str(outside)
    else:
        result["admission"]["path"] = str(outside)
    manifest_path = save_manifest(tmp_path, result)
    original_open = Path.open
    def checked(path, *args, **kwargs):
        assert path != outside, "Opened an untrusted out-of-repository path"
        return original_open(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", checked)
    with pytest.raises(ValueError, match="does not reproduce|left the source"):
        payload.verify(manifest_path, root=tmp_path)


def test_verify_manifest_must_itself_be_beneath_outputs(tmp_path, prepared_input):
    admission, *_ = prepared_input()
    result = make(tmp_path, admission)
    wrong = tmp_path / "data/payload-manifest.json"
    write(wrong, result)
    with pytest.raises(ValueError, match="beneath this repository"):
        payload.verify(wrong, root=tmp_path)
    with pytest.raises(ValueError, match="left the source"):
        payload.verify(tmp_path.parent / "payload-manifest.json", root=tmp_path)


def test_verify_refuses_duplicate_manifest_keys(tmp_path, prepared_input):
    admission, *_ = prepared_input()
    make(tmp_path, admission)
    manifest_path = tmp_path / "outputs/prepared/payload-manifest.json"
    raw = manifest_path.read_text(encoding="utf-8")
    manifest_path.write_text('{"task":"T90",' + raw.lstrip()[1:], encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate JSON key"):
        payload.verify(manifest_path, root=tmp_path)


@pytest.mark.parametrize("action", ["prepare", "verify"])
def test_original_r1_evidence_cannot_change_during_native_reconstruction(
        tmp_path, prepared_input, monkeypatch, action):
    admission, receipt, *_ = prepared_input()
    if action == "verify":
        make(tmp_path, admission)
    proof = tmp_path / next(iter(receipt["evidence_sha256"]))
    original_load = training.load_inputs
    def load_inputs(*args, **kwargs):
        result = original_load(*args, **kwargs)
        proof.write_bytes(proof.read_bytes() + b"\n")
        return result
    monkeypatch.setattr(training, "load_inputs", load_inputs)
    with pytest.raises(ValueError, match="Evidence hash changed"):
        if action == "prepare":
            make(tmp_path, admission)
        else:
            payload.verify("outputs/prepared/payload-manifest.json", root=tmp_path)
    if action == "prepare":
        assert not (tmp_path / "outputs/prepared").exists()
