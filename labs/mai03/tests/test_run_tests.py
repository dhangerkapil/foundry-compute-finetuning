"""Offline checks of the MAI-3 run_tests tool. Uses T79 train rows only; nothing reaches Azure."""
import json
import socket
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_tests as rt  # noqa: E402

TRAIN = rt.ROOT / "data" / "packs" / "mai-code-repair-r2" / "train.jsonl"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("run_tests opened a socket")
    monkeypatch.setattr(socket.socket, "connect", refuse)


class HiddenGuard(dict):
    """A row whose hidden tests must never be read by the tool."""
    def __getitem__(self, key):
        if key == "hidden_tests":
            raise AssertionError("run_tests read the hidden tests")
        return super().__getitem__(key)


@pytest.fixture(scope="module")
def row():
    rows = [json.loads(line) for line in TRAIN.read_text(encoding="utf-8").splitlines()]
    # a single-defect train task, so one failing hidden test is a clean stand-in for an agent-written test
    return next(r for r in rows if int(r["n_bugs"]) == 1)


def files(patch):
    return "\n\n".join("### FILE: %s\n```python\n%s\n```" % (p, s.rstrip("\n")) for p, s in patch.items())


def agent_tests(row, failing_only=True):
    """Tests in the agent's format, taken from the hidden suite only to build fixtures for this check."""
    import repo_grader as g
    outcomes = g.run_suite(row["repo_files"], row["hidden_tests"])
    picked = [t for t, o in zip(row["hidden_tests"], outcomes) if (o != "pass") == failing_only]
    return [{k: t[k] for k in ("call", "args", "kwargs", "expected") if k in t} | {"id": "agent-%d" % i}
            for i, t in enumerate(picked[:3])]


def test_the_reference_repair_passes_tests_the_buggy_code_fails(row):
    tests = agent_tests(row)
    assert tests, "a single-defect task fails at least one test before the fix"
    before = rt.run_tests(row["repo_files"], files({}), tests)
    after = rt.run_tests(row["repo_files"], files(row["reference_patch"]), tests)
    assert before["syntax"] == after["syntax"] == "ok"
    assert before["passed"] < before["total"] and any("actual" in r for r in before["results"])
    assert after["passed"] == after["total"] == len(tests)
    assert after["files_changed"] == sorted(row["files_touched"])


def test_the_tool_never_reads_the_hidden_tests(row):
    tests = agent_tests(row)
    guarded = HiddenGuard(row)
    result = rt.run_tests(guarded["repo_files"], files(row["reference_patch"]), tests)
    assert result["passed"] == len(tests)


def test_code_outside_the_python_subset_is_reported_not_raised(row):
    path = row["files_touched"][0]
    bad = {path: row["repo_files"][path] + "\n\nclass Helper:\n    pass\n"}
    result = rt.run_tests(row["repo_files"], files(bad), agent_tests(row))
    assert result["syntax"].startswith("unsupported_syntax") and result["results"] == []


def test_a_broken_answer_format_is_reported(row):
    result = rt.run_tests(row["repo_files"], "### FILE: not/in/repo.py\n```python\nx = 1\n```", [])
    assert result["syntax"].startswith("answer_format")


def test_bad_tests_and_runtime_errors_become_results(row):
    module = row["files_touched"][0][:-3].replace("/", ".")
    tests = [{"id": "no-call", "expected": 1}, {"id": "missing", "call": module + ".no_such_function", "expected": 1},
             {"id": "bad-args", "call": module + ".x", "args": "oops", "expected": 1}]
    result = rt.run_tests(row["repo_files"], files({}), tests)
    outcomes = {r["id"]: r["outcome"] for r in result["results"]}
    assert outcomes == {"no-call": "bad_test", "missing": "unsupported_syntax", "bad-args": "bad_test"}
    assert result["passed"] == 0 and result["total"] == 3


def test_an_endless_loop_hits_the_step_budget(row):
    path = row["files_touched"][0]
    loop = {path: row["repo_files"][path] + "\n\ndef spin():\n    n = 0\n    while True:\n        n += 1\n    return n\n"}
    test = [{"id": "spin", "call": path[:-3].replace("/", ".") + ".spin", "expected": 0}]
    result = rt.run_tests(row["repo_files"], files(loop), test)
    assert result["results"][0]["outcome"] == "error" and "Budget" in result["results"][0]["error"]


def test_an_oversized_number_is_one_tests_error_not_the_calls(row):
    # F776: the frozen grader's float comparison overflows on 10**350; only that test may fail
    repo = {"m.py": "def f():\n    return 1\n\ndef big():\n    return 10 ** 350\n"}
    tests = [{"id": "big-expected", "call": "m.f", "expected": 10 ** 350},
             {"id": "big-actual", "call": "m.big", "expected": 1},
             {"id": "after", "call": "m.f", "expected": 1}]
    result = rt.run_tests(repo, "", tests)
    by_id = {r["id"]: r for r in result["results"]}
    assert by_id["big-expected"]["outcome"] == by_id["big-actual"]["outcome"] == "error"
    assert by_id["big-expected"]["error"].startswith("OverflowError")
    assert by_id["after"]["outcome"] == "pass"
    assert result["total"] == 3 and result["passed"] == 1


def test_at_most_max_tests_run(row):
    tests = agent_tests(row, failing_only=False)[:1] * (rt.MAX_TESTS + 5)
    result = rt.run_tests(row["repo_files"], files({}), tests)
    assert result["total"] == rt.MAX_TESTS and "only the first" in result["note"]


def test_the_schema_matches_the_arguments():
    assert set(rt.SCHEMA["required"]) == {"files", "tests"}
    assert rt.SCHEMA["properties"]["tests"]["maxItems"] == rt.MAX_TESTS
