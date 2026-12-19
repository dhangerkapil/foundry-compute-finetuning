"""Offline checks of the AC10 comparator report: like-for-like pairing and the descriptive verdict."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import comparators as cmp  # noqa: E402

PACKAGE = {"model": "m1", "deployment": "d1", "settings": {"reasoning_effort": "low"}, "tools": [{"name": "run_tests"}],
           "sources": {"labs/mai03/agent_loop.py": "aa"}}


def summary(model, scores, **extra):
    episodes = [{"case_id": f"c{case}", "row_sha256": f"h{case}", "repeat_id": r, "score": s,
                 "outcome": "passed" if s >= .95 else "incorrect"}
                for case, rollouts in enumerate(scores) for r, s in enumerate(rollouts)]
    package = {**copy.deepcopy(PACKAGE), "model": model, "deployment": "dep-" + model}
    return {"split": "development", "model": model, "package": package, "package_sha256": model * 4,
            "episodes_detail": episodes, "failure_rate": .5, "prompt_tokens": 1000, "completion_tokens": 500, **extra}


R0 = summary("m1", [[0, 0, 0], [1, 1, 1], [0, 0, 1], [0, 1, 0], [0, 0, 0], [1, 0, 0]])


def test_a_clearly_better_model_is_higher_and_an_equal_one_is_no_significant_difference():
    better = cmp.compare(R0, summary("m2", [[1, 1, 1]] * 6), n_resamples=2000)
    assert better["verdict"] == "higher than R0" and better["paired_interval"]["ci_low"] > 0
    same = cmp.compare(R0, summary("m2", [[0, 0, 0], [1, 1, 1], [0, 0, 1], [0, 1, 0], [0, 0, 0], [1, 0, 0]]),
                       n_resamples=2000)
    assert same["verdict"] == "no significant difference" and same["paired_interval"]["difference"] == 0
    assert "never a gate record" in same["kind"] and "| m2 |" in cmp.row(same)


@pytest.mark.parametrize("part", ["settings", "tools", "sources"])
def test_a_comparator_that_changes_more_than_the_model_is_refused(part):
    other = summary("m2", [[1, 1, 1]] * 6)
    other["package"][part] = {"changed": True}
    with pytest.raises(ValueError, match="more than the model"):
        cmp.compare(R0, other)


def test_r0s_own_model_another_split_other_rows_or_an_ungraded_episode_are_refused():
    with pytest.raises(ValueError, match="R0's own model"):
        cmp.compare(R0, summary("m1", [[1, 1, 1]] * 6))
    with pytest.raises(ValueError, match="development"):
        cmp.compare(R0, {**summary("m2", [[1, 1, 1]] * 6), "split": "validation"})
    with pytest.raises(ValueError, match="same case/repeat pairs"):
        cmp.compare(R0, summary("m2", [[1, 1, 1]] * 5))
    ungraded = summary("m2", [[1, 1, 1]] * 6)
    ungraded["episodes_detail"][0]["outcome"] = "request_error"
    with pytest.raises(ValueError, match="no grade"):
        cmp.compare(R0, ungraded)
