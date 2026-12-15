"""Offline checks of the MAI-3 contract inputs. The sealed split is a stand-in written here; the real one is never opened."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import contract as c  # noqa: E402


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_the_sidecar_covers_every_development_case_without_changing_it():
    development = rows(c.PACK / "test.jsonl")
    meta = rows(c.META)
    assert [m["id"] for m in meta] == [r["id"] for r in development]
    assert all(m["subtask"] == r["codebase"] for m, r in zip(meta, development))
    assert len({m["subtask"] for m in meta}) >= 2
    manifest = json.loads((c.PACK / "manifest.json").read_text(encoding="utf-8"))
    import hashlib
    assert hashlib.sha256((c.PACK / "test.jsonl").read_bytes()).hexdigest() == manifest["files"]["test.jsonl"]


def test_train_is_t79_train_then_the_reserve():
    assert c.TRAIN.read_bytes() == (c.PACK / "train.jsonl").read_bytes() + (c.HILL / "train_reserve.jsonl").read_bytes()
    assert c.write_inputs()["wrote"] == []  # idempotent: never rewritten


@pytest.fixture
def stand_in():
    path = c.ROOT / "outputs" / "t92-contract-test" / "sealed-stand-in.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps({"id": "s%d" % i, "messages": [{"role": "user", "content": "stand-in %d" % i}]})
                            + "\n" for i in range(3)), encoding="utf-8", newline="\n")
    return path


def test_the_four_known_splits_are_disjoint_and_the_contract_builds(stand_in):
    contract = c.build(stand_in)
    rows_by_split = {k: v["rows"] for k, v in contract["splits"].items()}
    assert rows_by_split == {"optimizer": 20, "train": 113, "validation": 20, "development": 40, "sealed_final": 3}
    assert contract["isolation"]["cross_split_overlaps"] == 0
    assert "data/packs/mai-code-repair-r2/test.meta.jsonl" in contract["source_sha256"]


def test_a_sealed_row_that_repeats_a_development_input_is_refused(stand_in):
    leaked = rows(c.PACK / "test.jsonl")[0]
    stand_in.write_text(json.dumps({"id": "x", "messages": leaked["messages"]}) + "\n", encoding="utf-8", newline="\n")
    with pytest.raises(ValueError, match="Input overlap"):
        c.build(stand_in)


def test_the_policy_freezes_with_the_contract_and_slices_by_codebase(stand_in):
    """P0: the policy binds the contract and takes its slices from the development sidecar (one per codebase)."""
    import shutil
    import uuid
    from fsi_ft import splits
    contract = c.build(stand_in)
    out = stand_in.parent / ("policy-" + uuid.uuid4().hex[:8])  # inside the repository, as the engine requires
    try:
        policy = splits.freeze_evaluation_policy(contract, root=c.ROOT, output=out, policy=c.POLICY)
        assert splits.verify_evaluation_policy(out / "evaluation-policy.json", contract, root=c.ROOT) == policy
    finally:
        shutil.rmtree(out, ignore_errors=True)
    codebases = {m["subtask"] for m in rows(c.META)}
    assert sorted(policy["slice_cases"]) == sorted(codebases) and policy["slice_source"]["kind"] != "explicit_fixture"
    assert policy["agent"] is True and policy["pass_threshold"] == 0.5 and policy["fixture"] is False
    assert policy["contract_sha256"] == contract["contract_sha256"]
