"""Historical comparisons must reject mismatched prompts or selective coverage."""
from copy import deepcopy
import gzip
import json

import pytest

from labs.mc03 import historical_comparison as hc


def sources():
    serverless = json.loads(gzip.decompress((hc.ROOT / hc.SERVERLESS).read_bytes()))
    mc = [json.loads(line) for line in (hc.ROOT / hc.MC / "rows.jsonl").read_text().splitlines()]
    descriptor = json.loads((hc.ROOT / hc.MC / "scores.json").read_text())["dataset"]
    return hc.load_records(hc.ROOT / hc.DATA), serverless, mc, descriptor, hc.sha((hc.ROOT / hc.DATA).read_bytes())


def test_actual_receipts_match_without_selecting_a_winner():
    report, rows = hc.compare()
    assert report["matched_cases"] == 50
    assert all(r["exact_prompt_and_gold_match"] for r in report["prompt_checks"])
    assert len(report["packages"]) == 4
    assert sorted(p["observations"] for p in report["packages"]) == [50, 100, 100, 100]
    assert len(rows) == 350
    assert report["round3_status"] == "pending"
    assert not any(report["claims"].values())
    mc = report["packages"][1:]
    assert sum(p["estimated_serving_usd"] for p in mc) == pytest.approx(mc[0]["cost_policy"]["full_target_estimate_usd"])


def test_one_changed_prompt_byte_is_rejected():
    args = list(sources())
    case = args[3]["case_ids"][0]
    row = next(r for r in args[1]["rows"] if r["id"] == case)
    row["messages"][-1]["content"] += " "
    with pytest.raises(ValueError, match="prompt bytes"):
        hc.validate_matches(*args)


def test_full_source_hash_must_match():
    args = list(sources())
    args[-1] = "0" * 64
    with pytest.raises(ValueError, match="dataset hashes"):
        hc.validate_matches(*args)


@pytest.mark.parametrize("change", ["missing_repeat", "duplicate", "missing_arm"])
def test_incomplete_or_selective_mc_coverage_is_rejected(change):
    args = list(sources())
    if change == "missing_repeat":
        args[2] = args[2][1:]
    elif change == "duplicate":
        args[2].append(deepcopy(args[2][0]))
    else:
        args[2] = [r for r in args[2] if "rft5" not in r["arm"]]
    with pytest.raises(ValueError):
        hc.validate_matches(*args)


def test_error_with_correct_text_is_not_accepted_and_zero_acceptance_has_no_cost():
    gold = {"x": {"gold": '{"code":"OK"}'}}
    saved = [{"id": "x", "output": '{"code":"OK"}', "error": "timeout", "prompt_tokens": 10,
              "completion_tokens": 2, "latency_seconds": 1.0}]
    rows = hc.rescore(saved, gold, "test", True)
    result = hc.package_summary(rows, "test", 1.0, {}, {})
    assert result["accepted_observations"] == 0
    assert result["cost_per_accepted_observation_usd"] is None
    assert result["p95_latency_seconds"] is None


def test_missing_usage_is_not_zero():
    row = {"case_id": "x", "repeat_id": "1", "score": 1.0, "error": None,
           "latency_seconds": 1.0, "prompt_tokens": None, "completion_tokens": 2}
    with pytest.raises(ValueError, match="Missing measured token"):
        hc.package_summary([row], "test", 1.0, {}, {})
