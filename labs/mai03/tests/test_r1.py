"""Offline checks of the R1 candidate record (r1.py). Fixture splits only; nothing reaches Azure."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import baseline as b  # noqa: E402
import r1  # noqa: E402
import serving as s  # noqa: E402
from fsi_ft.ledger import ExperimentLedger  # noqa: E402
from fsi_ft.splits import SPLIT_NAMES, build_contract, freeze_evaluation_policy, input_identity  # noqa: E402

TRAIN = s.ROOT / "data" / "packs" / "mai-code-repair-r2" / "train.jsonl"
CANDIDATE = "You repair defects in a financial-services repository. Run tests before you answer."


@pytest.fixture
def climb(tmp_path):
    """A fixture contract whose development split is 20 real task rows (from train), with a frozen policy."""
    rows = [json.loads(line) for line in TRAIN.read_text(encoding="utf-8").splitlines()[:20]]
    paths = {}
    for split in SPLIT_NAMES:
        paths[split] = tmp_path / f"{split}.jsonl"
        lines = [json.dumps(r) for r in rows] if split == "development" else \
            [json.dumps({"input": f"{split} case {i}"}) for i in range(8)]
        paths[split].write_text("\n".join(lines) + "\n", encoding="utf-8")
    contract = build_contract(paths, {name: 0 for name in SPLIT_NAMES}, root=tmp_path,
                              provenance={"development_dataset_type": "synthetic", "sealed_final_dataset_type": "synthetic"})
    (tmp_path / "contract.json").write_text(json.dumps(contract), encoding="utf-8")
    ids = [input_identity(r) for r in rows]
    freeze_evaluation_policy(contract, root=tmp_path, output=tmp_path / "policy", policy={
        "metric": "reward", "minimum_gain": 0, "pass_threshold": .5, "agent": True, "fixture": True,
        "slice_cases": {"first": ids[:10], "second": ids[10:]}, "n_resamples": 1000,
        "sla": {"max_cost_per_accepted_usd": 1, "max_latency_p95_seconds": 600},
        "escalation_flags": {"applicable": False, "reason": "Code repair has no escalation labels"}})
    (tmp_path / "candidate.md").write_text(CANDIDATE, encoding="utf-8")
    yield tmp_path, rows
    s.use_instructions(None)


def summary(rows, failing, *, instructions=None, **change):
    """3 rollouts per case; the first `failing` cases fail every rollout. With instructions, the rows and the
    package are the candidate's."""
    s.use_instructions(instructions)
    try:
        package = s.digest(s.package())
        scored = [{**r, "messages": [{**r["messages"][0], "content": instructions}] + r["messages"][1:]}
                  if instructions else r for r in rows]
        detail = [{"case_id": r["id"], "row_sha256": s.digest(r), "repeat_id": k, "score": 0.0 if i < failing else 1.0,
                   "outcome": "incorrect" if i < failing else "passed", "finish_reason": "stop", "seconds": 60.0}
                  for k in range(3) for i, r in enumerate(scored)]
    finally:
        s.use_instructions(None)
    return {"split": "development", "package_sha256": package, "episodes_detail": detail,
            "full_passes": sum(d["outcome"] == "passed" for d in detail), "request_errors": 0, "harness_errors": 0,
            "prompt_tokens": 3_000_000, "completion_tokens": 2_000_000, "p95_episode_seconds": 120.0, **change}


def write(tmp_path, name, value):
    (tmp_path / name).write_text(json.dumps(value), encoding="utf-8")
    return tmp_path / name


def record(tmp_path, rows, candidate, attempt_id="r1-a"):
    incumbent = write(tmp_path, "r0.json", summary(rows, failing=8))
    b.record(incumbent, tmp_path / "contract.json", tmp_path / "policy" / "evaluation-policy.json",
             tmp_path / "ledger", root=tmp_path)
    return r1.record(incumbent, write(tmp_path, "cand.json", candidate), tmp_path / "candidate.md", attempt_id,
                     tmp_path / "contract.json", tmp_path / "policy" / "evaluation-policy.json", tmp_path / "ledger",
                     root=tmp_path)


def test_a_candidate_is_paired_with_r0_on_the_same_cases_and_gated(climb):
    tmp_path, rows = climb
    row = record(tmp_path, rows, summary(rows, failing=4, instructions=CANDIDATE))
    assert row["attempt_id"] == "r1-a" and s.CANDIDATE is None
    packages = row["configuration"]["incumbent_package"], row["configuration"]["candidate_package"]
    assert packages[0]["prompt_hash"] == s.digest(s.package()) != packages[1]["prompt_hash"]
    assert row["package"] == packages[1] and row["configuration"]["rung"] == "prompt"
    assert row["gates"]["G4"]["passed"] is True  # same format validity, no errors, no content filter
    assert row["gates"]["G2"]["details"]["interval"]["n_cases"] == 20
    assert len(ExperimentLedger(tmp_path / "ledger").read()) == 2


@pytest.mark.parametrize("change, message", [
    ({"instructions": "Other instructions."}, "other instructions"),
    ({"instructions": None}, "other instructions"),
])
def test_a_summary_scored_with_other_instructions_is_refused(climb, change, message):
    tmp_path, rows = climb
    with pytest.raises(ValueError, match=message):
        record(tmp_path, rows, summary(rows, failing=4, **change))


def test_episodes_scored_on_rows_without_the_candidate_prompt_are_refused(climb):
    tmp_path, rows = climb
    value = summary(rows, failing=4, instructions=CANDIDATE)
    value["episodes_detail"][0]["row_sha256"] = s.digest(rows[0])
    with pytest.raises(ValueError, match="not scored on the contract's development rows"):
        record(tmp_path, rows, value)


def test_measurements_read_format_errors_content_filter_and_cost(climb):
    _, rows = climb
    incumbent = summary(rows, failing=8)
    candidate = summary(rows, failing=4, instructions=CANDIDATE)
    candidate["episodes_detail"][0]["outcome"] = "no_files"
    found = r1.measurements(incumbent, candidate)
    assert found["fsi"]["incumbent_schema_validity"] == 1
    assert found["fsi"]["candidate_schema_validity"] == pytest.approx(59 / 60)
    hosting = 0.36 * 60 * 60 / 3 / 3600
    assert found["sla"]["cost_per_accepted_usd"] == pytest.approx(round((0.6 + 2.4 + hosting) / 48, 4))
    assert found["sla"]["latency_p95_seconds"] == 120.0
    candidate["episodes_detail"][1]["finish_reason"] = "content_filter"
    assert r1.measurements(incumbent, candidate)["fsi"]["content_safety_passed"] is False
    candidate["episodes_detail"][1].update(finish_reason="stop", error="BadRequestError: ResponsibleAIPolicyViolation")
    assert r1.measurements(incumbent, candidate)["fsi"]["content_safety_passed"] is False


def test_a_candidate_with_rewritten_tool_descriptions_is_recorded_with_its_tools(climb):
    tmp_path, rows = climb
    tools = json.loads(json.dumps(s.INCUMBENT_TOOLS))
    tools[0]["function"]["description"] = "Run your own tests on your changed files before you answer."
    s.use_tools(tools)
    try:
        candidate = summary(rows, failing=4, instructions=CANDIDATE)
    finally:
        s.use_tools(None)
    with pytest.raises(ValueError, match="other instructions"):  # recorded without its tools: another package
        record(tmp_path, rows, candidate)
    path = write(tmp_path, "tools.json", tools)
    row = r1.record(tmp_path / "r0.json", write(tmp_path, "cand.json", candidate), tmp_path / "candidate.md", "r1-t",
                    tmp_path / "contract.json", tmp_path / "policy" / "evaluation-policy.json", tmp_path / "ledger",
                    root=tmp_path, tools_path=path)
    assert row["attempt_id"] == "r1-t" and s.al.TOOLS is s.INCUMBENT_TOOLS
    assert row["package"]["prompt_hash"] == candidate["package_sha256"]
