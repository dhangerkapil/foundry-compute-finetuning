"""The `run_tests` tool for the MAI-3 agent (T92, decision D2).

The agent proposes changed files and its own tests, written from SPEC.md. This
tool applies the files to the task's repository and runs those tests in the
Lab 4 grader's bounded interpreter (labs/lab04/r2/repo_grader.py: an allowlist
AST interpreter, never exec or eval). It also reports Python-subset problems,
a known failure class for this task.

It never reads the task's hidden tests: only `repo_files` from the row. The
hidden suite stays the grader's, so the score stays comparable with T79.

    result = run_tests(row["repo_files"], files_text, tests)

`files_text` uses the answer format ('### FILE: path' and one fenced Python
block per file). `tests` is a list of {"call", "args", "kwargs", "expected"}
objects, with an optional "id", in the tests.json format of FORMAT.md.
"""
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R2 = ROOT / "labs" / "lab04" / "r2"
if str(R2) not in sys.path:
    sys.path.insert(0, str(R2))

import repo_grader as g  # noqa: E402

MAX_TESTS = 60
MAX_VALUE_CHARS = 300
SYNTAX_ERRORS = (g.UnsupportedSyntax, SyntaxError, RecursionError)
TEST_ERRORS = g.RUNTIME_ERRORS + (g.UnsupportedSyntax, g.BudgetExceeded, g.LoopBreak, g.LoopContinue, RecursionError)

DESCRIPTION = ("Apply your changed files to the repository and run tests you wrote from SPEC.md, in the same "
               "restricted Python interpreter that grades your answer. Returns each test's outcome and actual value, "
               "and any Python-subset error. The hidden tests are not run.")

SCHEMA = {
    "type": "object",
    "properties": {
        "files": {"type": "string", "description": "Changed files: '### FILE: path' then one fenced python block each"},
        "tests": {"type": "array", "maxItems": MAX_TESTS, "items": {
            "type": "object",
            "properties": {"id": {"type": "string"}, "call": {"type": "string", "description": "module.function, for example payval.iban.validate_iban"},
                           "args": {"type": "array"}, "kwargs": {"type": "object"}, "expected": {}},
            "required": ["call", "expected"]}},
    },
    "required": ["files", "tests"],
}


def _plain(value):
    """JSON-safe form of an interpreter value, cut to a readable length."""
    def convert(v):
        if isinstance(v, (Decimal, date)):
            return str(v)
        if isinstance(v, (list, tuple)):
            return [convert(x) for x in v]
        if isinstance(v, dict):
            return {str(k): convert(x) for k, x in v.items()}
        if v is None or isinstance(v, (bool, int, float, str)):
            return v
        return repr(type(v).__name__)
    text = json.dumps(convert(value), ensure_ascii=False)
    return text if len(text) <= MAX_VALUE_CHARS else text[:MAX_VALUE_CHARS] + "..."


def _check_test(test):
    if not isinstance(test, dict) or not isinstance(test.get("call"), str) or "." not in test["call"]:
        return "each test needs a 'call' such as package.module.function"
    if "expected" not in test:
        return "each test needs an 'expected' value"
    if not isinstance(test.get("args", []), list) or not isinstance(test.get("kwargs") or {}, dict):
        return "'args' must be a list and 'kwargs' an object"
    return None


def run_tests(repo_files, files_text, tests):
    """Run the agent's own tests against the repository with its changes applied."""
    result = {"syntax": "ok", "files_changed": [], "passed": 0, "total": 0, "results": []}
    try:
        changes = g.parse_files(files_text or "", [p for p in repo_files if p.endswith(".py")])
    except g.UnsupportedSyntax as exc:
        result["syntax"] = "answer_format: " + str(exc)[:200]
        return result
    merged = dict(repo_files)
    merged.update(changes)
    result["files_changed"] = sorted(p for p in changes if changes[p].strip() != repo_files[p].strip())
    try:
        repository = g.Repository(merged)
    except SYNTAX_ERRORS as exc:
        result["syntax"] = "unsupported_syntax: " + (str(exc)[:200] or type(exc).__name__)
        return result
    if not isinstance(tests, list) or not tests:
        result["syntax"] = "ok"
        result["note"] = "no tests given"
        return result
    for index, test in enumerate(tests[:MAX_TESTS]):
        test_id = str(test.get("id", index)) if isinstance(test, dict) else str(index)
        problem = _check_test(test)
        if problem:
            result["results"].append({"id": test_id, "outcome": "bad_test", "error": problem})
            continue
        # comparison and formatting stay inside the boundary: an oversized value is this test's error, not the call's
        try:
            actual = g.Interpreter(repository).run(test["call"], test.get("args", []), test.get("kwargs"))
            passed = g.equivalent(actual, test["expected"])
            entry = {"id": test_id, "outcome": "pass" if passed else "fail"}
            if not passed:
                entry["actual"] = _plain(actual)
        except TEST_ERRORS as exc:
            outcome = "unsupported_syntax" if isinstance(exc, g.UnsupportedSyntax) else "error"
            result["results"].append({"id": test_id, "outcome": outcome,
                                      "error": type(exc).__name__ + (": " + str(exc)[:160] if str(exc) else "")})
            continue
        result["results"].append(entry)
    if len(tests) > MAX_TESTS:
        result["note"] = "only the first %d tests were run" % MAX_TESTS
    result["total"] = len(result["results"])
    result["passed"] = sum(r["outcome"] == "pass" for r in result["results"])
    return result
