"""Five-split freezing, input isolation, provenance and mutation checks."""
import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.splits import (SPLIT_NAMES, build_contract, input_identity,
                           freeze_evaluation_policy, prepare_pattern_contract,
                           verify_contract, verify_evaluation_policy, write_contract)


def row(text, gold="answer", system="prompt"):
    return {"messages": [{"role": "system", "content": system},
                         {"role": "user", "content": text},
                         {"role": "assistant", "content": gold}]}


@pytest.fixture
def frozen(tmp_path):
    paths = {}
    for split in SPLIT_NAMES:
        path = tmp_path / (split + ".jsonl")
        path.write_text(json.dumps(row(split + " case")) + "\n", encoding="utf-8")
        paths[split] = path
    seeds = {split: index for index, split in enumerate(SPLIT_NAMES)}
    return paths, seeds


def test_roundtrip_and_deterministic_hashes(tmp_path, frozen):
    paths, seeds = frozen
    first = build_contract(paths, seeds, root=tmp_path)
    assert first == build_contract(paths, seeds, root=tmp_path)
    target = tmp_path / "contract.json"
    write_contract(target, first)
    before = target.read_bytes()
    write_contract(target, first)
    assert target.read_bytes() == before
    result = verify_contract(target, root=tmp_path)
    assert result["status"] == "passed"
    assert result["counts"] == dict.fromkeys(SPLIT_NAMES, 1)
    assert all(len(value) == 64 for value in result["split_hashes"].values())
    assert all(not Path(entry["path"]).is_absolute() for entry in first["splits"].values())


def test_identity_ignores_labels_ids_and_system_and_maps_eval_shape():
    first = row("ＴＥＳＴ\n Input", "a", "old prompt")
    second = {"id": "another", "input": "test input", "gold": "b"}
    assert input_identity(first) == input_identity(second)
    assert input_identity(row("test input", "b", "new prompt")) == input_identity(first)


def test_user_turn_order_is_preserved():
    def turns(values):
        return {"messages": [{"role": "user", "content": value} for value in values]}
    assert input_identity(turns(["a", "b"])) != input_identity(turns(["b", "a"]))


@pytest.mark.parametrize("value", [{}, {"messages": []}, {"input": ""}, {"messages": ["x"]}, {"input": None}])
def test_unknown_or_empty_input_fails(value):
    with pytest.raises(ValueError):
        input_identity(value)


@pytest.mark.parametrize("mutation", ["cross", "within"])
def test_duplicate_inputs_fail_even_with_changed_gold(tmp_path, frozen, mutation):
    paths, seeds = frozen
    duplicate = row("optimizer CASE", "changed gold", "changed prompt")
    target = "train" if mutation == "cross" else "optimizer"
    with paths[target].open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(duplicate) + "\n")
    with pytest.raises(ValueError, match="Input overlap"):
        build_contract(paths, seeds, root=tmp_path)


@pytest.mark.parametrize("mutation", ["missing", "extra", "missing_seed", "bad_seed", "empty"])
def test_complete_contract_required(tmp_path, frozen, mutation):
    paths, seeds = frozen
    if mutation == "missing":
        paths.pop("sealed_final")
    elif mutation == "extra":
        paths["test"] = paths["development"]
    elif mutation == "missing_seed":
        seeds.pop("sealed_final")
    elif mutation == "bad_seed":
        seeds["optimizer"] = True
    else:
        paths["sealed_final"].write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        build_contract(paths, seeds, root=tmp_path)


@pytest.mark.parametrize("change", ["label", "seed", "provenance", "source"])
def test_any_changed_bytes_or_configuration_void_freeze(tmp_path, frozen, change):
    paths, seeds = frozen
    source = tmp_path / "generator.py"
    source.write_text("# seed 42\n", encoding="utf-8")
    contract = build_contract(paths, seeds, root=tmp_path, sources=[source])
    if change == "label":
        paths["train"].write_text(json.dumps(row("train case", "changed gold")), encoding="utf-8")
    elif change == "seed":
        contract["splits"]["train"]["seed"] = 123
    elif change == "provenance":
        contract["provenance"]["claim"] = "changed"
    else:
        source.write_text("# seed 43\n", encoding="utf-8")
    with pytest.raises(ValueError, match="hash mismatch|changed since"):
        verify_contract(contract, root=tmp_path)


def test_incomplete_inventory_is_not_a_contract(tmp_path):
    with pytest.raises(ValueError, match="BLOCKED: incomplete five-split contract"):
        verify_contract({"status": "incomplete", "schema_version": 1}, root=tmp_path)


def test_missing_contract_and_split_report_blocked(tmp_path, frozen):
    with pytest.raises(ValueError, match="BLOCKED: five-split contract file is missing"):
        verify_contract(tmp_path / "missing.json", root=tmp_path)
    paths, seeds = frozen
    contract = build_contract(paths, seeds, root=tmp_path)
    paths["sealed_final"].unlink()
    with pytest.raises(ValueError, match="BLOCKED: a frozen split or provenance file is missing"):
        verify_contract(contract, root=tmp_path)


def test_frozen_contract_cannot_be_overwritten(tmp_path, frozen):
    paths, seeds = frozen
    contract = build_contract(paths, seeds, root=tmp_path)
    path = tmp_path / "contract.json"
    write_contract(path, contract)
    modified = copy.deepcopy(contract)
    modified["status"] = "incomplete"
    with pytest.raises(ValueError, match="Refusing to rewrite"):
        write_contract(path, modified)


def test_source_and_split_paths_cannot_escape_root(tmp_path, frozen):
    paths, seeds = frozen
    paths["optimizer"] = tmp_path / ".." / "outside.jsonl"
    with pytest.raises(ValueError, match="inside"):
        build_contract(paths, seeds, root=tmp_path)


def test_python_provenance_is_portable_across_git_line_endings(tmp_path, frozen):
    paths, seeds = frozen
    source = tmp_path / "generator.py"
    source.write_bytes(b"# fixed seed\nSEED = 42\n")
    contract = build_contract(paths, seeds, root=tmp_path, sources=[source])
    source.write_bytes(b"# fixed seed\r\nSEED = 42\r\n")
    assert verify_contract(contract, root=tmp_path)["status"] == "passed"
    assert "CRLF to LF" in contract["source_hash_policy"]


def test_metadata_sidecar_hashes_remain_byte_exact(tmp_path, frozen):
    paths, seeds = frozen
    source = tmp_path / "train.meta.jsonl"
    source.write_bytes(b'{"id":"one"}\n')
    contract = build_contract(paths, seeds, root=tmp_path, sources=[source])
    source.write_bytes(b'{"id":"one"}\r\n')
    with pytest.raises(ValueError, match="changed since"):
        verify_contract(contract, root=tmp_path)


def test_relocation_preserves_contract(tmp_path, frozen):
    paths, seeds = frozen
    contract = build_contract(paths, seeds, root=tmp_path)
    relocated = tmp_path / "relocated"
    relocated.mkdir()
    for path in paths.values():
        (relocated / path.name).write_bytes(path.read_bytes())
    assert verify_contract(contract, root=relocated)["status"] == "passed"


@pytest.fixture
def generator_fixture(tmp_path, monkeypatch):
    """A tiny generator exposes retries and independent split namespaces."""
    folder = tmp_path / "data/packs/a-code"
    for relative, text in (("round3/train", "train"), ("round3/val", "validation"),
                           ("test", "development"), ("sealed-v3/sealed", "sealed")):
        target = folder / (relative + ".jsonl")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(row(text)) + "\n", encoding="utf-8")
        target.with_name(target.stem + ".meta.jsonl").write_text("{}\n", encoding="utf-8")
    for path in (folder / "manifest.json", folder / "round3/manifest.json"):
        path.write_text(json.dumps({"seed": 11, "generator_version": "test"}), encoding="utf-8")

    def generate(state):
        # The first candidate intentionally collides with training. The
        # second candidate is new and depends on the optimizer seed.
        text = "train" if state["attempt"] == 0 else f"new input {state['seed']}"
        return {"text": text, "target": {"a": 1}, "renderer": "test", "meta": {}}

    builder = SimpleNamespace(
        registry=lambda **kwargs: ({("a-code", "task"): generate}, {}),
        allocate=lambda total, shares: {"task": total}, PACKS={"a-code": {"task": 1}},
        MAX_ATTEMPTS=3, system_prompt=lambda *args: "prompt", GENERATOR_VERSION="test",
        chat_record=lambda system, text, target: row(text, json.dumps(target), system),
        validate_rows=lambda *args: [],
    )

    def derive(seed, *parts):
        assert parts[:2] == ("hc3", "optimizer")
        return {"seed": seed, "attempt": int(parts[-1])}

    monkeypatch.setattr("fsi_ft.splits._load_generators", lambda root: (builder, derive))
    return folder, builder


def test_optimizer_generation_retries_disjointly_and_replays(tmp_path, generator_fixture):
    folder, _ = generator_fixture
    first = prepare_pattern_contract("a-code", root=tmp_path, optimizer_count=1, seed=17)
    optimizer = folder / "hillclimb/optimizer.jsonl"
    initial = optimizer.read_bytes()
    assert b"new input 17" in initial
    second = prepare_pattern_contract("a-code", root=tmp_path, optimizer_count=1, seed=17)
    assert first == second
    assert optimizer.read_bytes() == initial
    with pytest.raises(ValueError, match="Refusing to rewrite"):
        prepare_pattern_contract("a-code", root=tmp_path, optimizer_count=1, seed=18)
    assert optimizer.read_bytes() == initial


def test_invalid_generated_labels_prevent_any_freeze(tmp_path, generator_fixture):
    folder, builder = generator_fixture
    builder.validate_rows = lambda *args: ["invalid schema"]
    with pytest.raises(ValueError, match="generator validation failed"):
        prepare_pattern_contract("a-code", root=tmp_path, optimizer_count=1)
    assert not (folder / "hillclimb/optimizer.jsonl").exists()


@pytest.fixture
def policy_fixture(tmp_path, frozen):
    paths, seeds = frozen
    development = [{"id": f"case-{index}", "input": f"development case {index}",
                    "gold": "label-one" if index % 2 else "label-two"} for index in range(6)]
    paths["development"].write_text("".join(json.dumps(row) + "\n" for row in development), encoding="utf-8")
    metadata = tmp_path / "development.meta.jsonl"
    metadata.write_text("".join(json.dumps({"id": row["id"], "subtask": "odd" if index % 2 else "even"})
                                + "\n" for index, row in enumerate(development)), encoding="utf-8")
    contract = build_contract(paths, seeds, root=tmp_path, sources=[metadata],
                              provenance={"development_dataset_type": "synthetic"})
    policy = {"metric": "accuracy", "minimum_gain": 0, "pass_threshold": 1, "agent": False,
              "sla": {"max_cost_per_accepted_usd": .1, "max_latency_p95_seconds": 2},
              "escalation_flags": {"applicable": False, "reason": "This fixture has no escalation flags"}}
    return contract, policy, development


def _partial(contract):
    partial = copy.deepcopy(contract)
    partial.pop("contract_sha256")
    partial["status"] = "incomplete"
    partial["missing_splits"] = ["sealed_final"]
    partial["splits"].pop("sealed_final")
    return partial


def test_partial_contract_verifies_available_splits_but_cannot_unlock_final(tmp_path, policy_fixture):
    contract, policy, _ = policy_fixture
    partial = _partial(contract)
    verified = verify_contract(partial, root=tmp_path, required_splits=("development",))
    assert verified["status"] == "passed"
    assert verified["contract_status"] == "incomplete"
    assert set(verified["split_hashes"]) == set(SPLIT_NAMES)
    assert verified["split_hashes"]["sealed_final"] is None
    assert verified["missing_splits"] == ["sealed_final"]
    with pytest.raises(ValueError, match="BLOCKED: incomplete"):
        verify_contract(partial, root=tmp_path)
    frozen = freeze_evaluation_policy(partial, root=tmp_path, output=tmp_path / "run", policy=policy)
    assert verify_evaluation_policy(frozen, partial, root=tmp_path) == frozen


@pytest.mark.parametrize("change", ["train_bytes", "metadata", "missing_split", "seed", "undeclared_missing"])
def test_partial_contract_still_checks_every_available_file(tmp_path, policy_fixture, change):
    contract, _, _ = policy_fixture
    partial = _partial(contract)
    if change == "train_bytes":
        (tmp_path / partial["splits"]["train"]["path"]).write_text(json.dumps(row("changed train")) + "\n", encoding="utf-8")
    elif change == "metadata":
        (tmp_path / "development.meta.jsonl").write_text("{}\n", encoding="utf-8")
    elif change == "missing_split":
        partial["splits"].pop("development")
    elif change == "seed":
        partial["splits"]["train"]["seed"] = True
    else:
        partial["missing_splits"] = []
    with pytest.raises(ValueError):
        verify_contract(partial, root=tmp_path, required_splits=("development",))


def test_policy_derives_slices_from_bound_metadata_and_freezes_all_fields(tmp_path, policy_fixture):
    contract, policy, rows = policy_fixture
    output = tmp_path / "run"
    frozen = freeze_evaluation_policy(contract, root=tmp_path, output=output, policy=policy)
    assert frozen["slice_source"]["kind"] == "metadata"
    assert frozen["slice_source"]["sha256"] == contract["source_sha256"]["development.meta.jsonl"]
    assert frozen["slice_cases"] == {
        name: sorted(input_identity(row) for index, row in enumerate(rows) if bool(index % 2) == odd)
        for name, odd in (("even", False), ("odd", True))}
    assert frozen["seed"] == 42 and frozen["n_resamples"] == 10000 and frozen["quality_target"] == 1
    assert frozen["development_sha256"] == contract["splits"]["development"]["sha256"]
    assert frozen["contract_sha256"] == contract["contract_sha256"]
    assert frozen["escalation_flags"] == policy["escalation_flags"]
    assert verify_evaluation_policy(output / "evaluation-policy.json", contract, root=tmp_path) == frozen
    before = (output / "evaluation-policy.json").read_bytes()
    assert freeze_evaluation_policy(contract, root=tmp_path, output=output, policy=policy) == frozen
    assert (output / "evaluation-policy.json").read_bytes() == before
    policy["minimum_gain"] = .01
    with pytest.raises(ValueError, match="Refusing to rewrite"):
        freeze_evaluation_policy(contract, root=tmp_path, output=output, policy=policy)
    assert (output / "evaluation-policy.json").read_bytes() == before


def test_policy_does_not_trust_unbound_metadata_and_can_derive_real_labels(tmp_path, policy_fixture):
    contract, policy, _ = policy_fixture
    paths = {name: entry["path"] for name, entry in contract["splits"].items()}
    seeds = {name: entry["seed"] for name, entry in contract["splits"].items()}
    unbound = build_contract(paths, seeds, root=tmp_path)
    frozen = freeze_evaluation_policy(unbound, root=tmp_path, output=tmp_path / "run", policy=policy)
    assert frozen["slice_source"]["kind"] == "development"
    assert frozen["slice_source"]["field"] == "gold"
    assert set(frozen["slice_cases"]) == {"label-one", "label-two"}


def test_policy_uses_discriminating_track_if_subtask_has_one_value(tmp_path, policy_fixture):
    contract, policy, rows = policy_fixture
    metadata = tmp_path / "development.meta.jsonl"
    metadata.write_text("".join(json.dumps({"id": row["id"], "subtask": "common",
        "track": "one" if index % 2 else "two"}) + "\n" for index, row in enumerate(rows)), encoding="utf-8")
    contract = build_contract({name: entry["path"] for name, entry in contract["splits"].items()},
        {name: entry["seed"] for name, entry in contract["splits"].items()}, root=tmp_path, sources=[metadata])
    frozen = freeze_evaluation_policy(contract, root=tmp_path, output=tmp_path / "run", policy=policy)
    assert frozen["slice_source"]["field"] == "track"
    assert set(frozen["slice_cases"]) == {"one", "two"}


def test_policy_cannot_first_be_frozen_after_attempts_exist(tmp_path, policy_fixture):
    contract, policy, _ = policy_fixture
    output = tmp_path / "run"
    output.mkdir()
    (output / "ledger.jsonl").write_text('{"event":"attempt"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="before recording"):
        freeze_evaluation_policy(contract, root=tmp_path, output=output, policy=policy)
    assert not (output / "evaluation-policy.json").exists()


@pytest.mark.parametrize("field", ["minimum_gain", "pass_threshold", "agent", "sla", "escalation_flags",
                                   "metric", "quality_target", "seed", "n_resamples", "slice_cases",
                                   "policy_sha256", "contract_sha256"])
def test_changed_policy_field_cannot_verify(tmp_path, policy_fixture, field):
    contract, policy, _ = policy_fixture
    frozen = freeze_evaluation_policy(contract, root=tmp_path, output=tmp_path / "run", policy=policy)
    replacements = {"minimum_gain": .01, "pass_threshold": .9, "agent": True,
                    "sla": {"max_cost_per_accepted_usd": 999, "max_latency_p95_seconds": 999},
                    "escalation_flags": {"applicable": True, "reason": "changed"}, "metric": "another",
                    "quality_target": .9, "seed": 1, "n_resamples": 2000,
                    "slice_cases": {}, "policy_sha256": "f" * 64, "contract_sha256": "f" * 64}
    frozen[field] = replacements[field]
    with pytest.raises(ValueError):
        verify_evaluation_policy(frozen, contract, root=tmp_path)


@pytest.mark.parametrize("mutation", ["ordinary", "single", "unknown", "uncovered", "duplicate"])
def test_explicit_fixture_slices_must_be_declared_and_complete(tmp_path, policy_fixture, mutation):
    contract, policy, rows = policy_fixture
    ids = [input_identity(row) for row in rows]
    policy["fixture"] = mutation != "ordinary"
    policy["slice_cases"] = {"one": ids[:3], "two": ids[3:]}
    if mutation == "single":
        policy["slice_cases"] = {"all": ids}
    elif mutation == "unknown":
        policy["slice_cases"]["two"].append("invented")
    elif mutation == "uncovered":
        policy["slice_cases"]["two"].pop()
    elif mutation == "duplicate":
        policy["slice_cases"]["one"].append(ids[0])
    with pytest.raises(ValueError):
        freeze_evaluation_policy(contract, root=tmp_path, output=tmp_path / "run", policy=policy)


def test_explicit_fixture_slices_can_be_frozen_and_reverified(tmp_path, policy_fixture):
    contract, policy, rows = policy_fixture
    ids = [input_identity(row) for row in rows]
    policy.update(fixture=True, slice_cases={"one": ids[:3], "two": ids[3:]})
    frozen = freeze_evaluation_policy(contract, root=tmp_path, output=tmp_path / "run", policy=policy)
    assert frozen["slice_source"] == {"kind": "explicit_fixture"}
    assert verify_evaluation_policy(frozen, contract, root=tmp_path) == frozen


@pytest.mark.parametrize("field,value", [("minimum_gain", float("nan")), ("pass_threshold", 2),
    ("quality_target", -1), ("seed", True), ("n_resamples", 1), ("agent", 1), ("metric", ""),
    ("sla", {"max_cost_per_accepted_usd": -1, "max_latency_p95_seconds": 2}),
    ("escalation_flags", {"applicable": False, "reason": ""})])
def test_policy_rejects_invalid_or_ambiguous_configuration(tmp_path, policy_fixture, field, value):
    contract, policy, _ = policy_fixture
    policy[field] = value
    with pytest.raises(ValueError):
        freeze_evaluation_policy(contract, root=tmp_path, output=tmp_path / "run", policy=policy)


def test_bound_metadata_flags_cannot_be_waived_as_not_applicable(tmp_path, policy_fixture):
    contract, policy, rows = policy_fixture
    metadata = tmp_path / "development.meta.jsonl"
    metadata.write_text("".join(json.dumps({"id": row["id"], "subtask": "one" if index % 2 else "two",
        "target": {"flags": []}}) + "\n" for index, row in enumerate(rows)), encoding="utf-8")
    contract = build_contract({name: entry["path"] for name, entry in contract["splits"].items()},
        {name: entry["seed"] for name, entry in contract["splits"].items()}, root=tmp_path, sources=[metadata])
    output = tmp_path / "run"
    with pytest.raises(ValueError, match="declares escalation flags"):
        freeze_evaluation_policy(contract, root=tmp_path, output=output, policy=policy)
    assert not (output / "evaluation-policy.json").exists()
    policy["escalation_flags"] = {"applicable": True, "reason": "The frozen metadata declares flag outputs"}
    frozen = freeze_evaluation_policy(contract, root=tmp_path, output=output, policy=policy)
    assert verify_evaluation_policy(frozen, contract, root=tmp_path) == frozen
