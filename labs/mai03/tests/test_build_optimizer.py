"""Offline checks of the T92 optimizer split: reproducible, disjoint from T79 and gradeable. Nothing reaches Azure."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_optimizer as bo  # noqa: E402
import repo_grader  # noqa: E402

PACK = bo.ROOT / "data" / "packs" / "mai-code-repair-r2"


@pytest.fixture(scope="module")
def manifest():
    return json.loads((bo.OUT / "optimizer-manifest.json").read_text(encoding="utf-8"))


def rows(name):
    return [json.loads(line) for line in (bo.OUT / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def test_the_committed_files_match_their_manifest_and_codebases(manifest):
    for name, digest in manifest["files"].items():
        assert hashlib.sha256((bo.OUT / name).read_bytes()).hexdigest() == digest
    for name, digest in manifest["codebase_files"].items():
        assert hashlib.sha256((bo.CODEBASES / name).read_bytes()).hexdigest() == digest


def test_a_rebuild_gives_the_same_split_summary(manifest):
    assert json.loads(json.dumps(bo.build(check_only=True))) == manifest["splits"]


def test_at_least_20_optimizer_cases_and_no_shared_sites():
    opt, reserve = rows("optimizer.jsonl"), rows("train_reserve.jsonl")
    assert len(opt) >= 20 and all(2 <= r["n_bugs"] <= 4 for r in opt)
    assert not ({(r["codebase"], b) for r in opt for b in r["bug_ids"]}
                & {(r["codebase"], b) for r in reserve for b in r["bug_ids"]})


def test_no_t79_codebase_or_input_is_reused():
    opt = rows("optimizer.jsonl") + rows("train_reserve.jsonl")
    t79 = [json.loads(line) for split in ("train", "validation", "test")
           for line in (PACK / (split + ".jsonl")).read_text(encoding="utf-8").splitlines() if line.strip()]
    assert not {r["codebase"] for r in opt} & {r["codebase"] for r in t79}
    assert not {r["messages"][1]["content"] for r in opt} & {r["messages"][1]["content"] for r in t79}


def test_rows_use_the_t79_prompt_and_tickets_carry_no_spec_pointers():
    for row in rows("optimizer.jsonl"):
        assert row["messages"][0]["content"] == bo.bp.SYSTEM
        ticket = row["messages"][1]["content"].split("Repository files:")[0]
        assert "SPEC" not in ticket and row["generator_version"] == bo.bp.GENERATOR_VERSION


def test_the_reference_repair_passes_and_the_buggy_code_fails():
    for row in rows("optimizer.jsonl")[:6]:
        fixed = dict(row["repo_files"], **row["reference_patch"])
        assert all(o == "pass" for o in repo_grader.run_suite(fixed, row["hidden_tests"]))
        assert row["failing_tests_before_fix"] > 0
