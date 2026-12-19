"""Offline checks for the T79 repository grader (revision 2.0.0)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import repo_grader as g  # noqa: E402

FILES = {
    "lib/money.py": 'from decimal import Decimal, ROUND_HALF_UP\nMINOR = {"JPY": 0, "USD": 2, "BHD": 3}\n\ndef quantize(amount, ccy):\n    step = Decimal(1).scaleb(-MINOR[ccy])\n    return str(Decimal(amount).quantize(step, rounding=ROUND_HALF_UP))\n',
    "lib/fees.py": 'from lib.money import quantize\nimport lib.money as m\n\ndef fee(amount, ccy, bps):\n    raw = str(float(amount) * bps / 10000)\n    return {"fee": quantize(raw, ccy), "label": f"{ccy}:{bps:>4}", "n": len(m.MINOR)}\n',
}
TESTS = [
    {"id": "t1", "call": "lib.fees.fee", "args": ["1000", "USD", 25], "expected": {"fee": "2.50", "label": "USD:  25", "n": 3}},
    {"id": "t2", "call": "lib.fees.fee", "args": ["1000", "JPY", 25], "expected": {"fee": "3", "label": "JPY:  25", "n": 3}},
]
BUGGY = dict(FILES, **{"lib/money.py": FILES["lib/money.py"].replace('"JPY": 0', '"JPY": 2')})


def answer(source, path="lib/money.py"):
    return "Fixed.\n### FILE: " + path + "\n```python\n" + source + "```\n"


def item():
    return {"repo_files": BUGGY, "hidden_tests": TESTS, "reference_changed_lines": 1}


def test_reference_passes_and_bug_fails():
    assert g.run_suite(FILES, TESTS) == ["pass", "pass"]
    assert g.run_suite(BUGGY, TESTS) == ["pass", "fail"]


def test_correct_repair_earns_full_reward():
    result = g.evaluate(answer(FILES["lib/money.py"]), item())
    assert result["pass_at_1"] and result["reward"] == 1.0 and result["files_changed"] == 1


def test_unchanged_or_missing_files_earn_zero():
    assert g.evaluate(answer(BUGGY["lib/money.py"]), item())["reward"] == 0.0
    assert g.evaluate("no files here", item())["outcome"] == "no_files"


def test_unknown_path_and_forbidden_syntax_rejected():
    assert g.evaluate(answer("x = 1\n", "lib/other.py"), item())["outcome"] == "unsupported_syntax"
    for bad in ("class A:\n    pass\n", "def f():\n    try:\n        return 1\n    except Exception:\n        return 2\n",
                "def f():\n    return (lambda: 1)()\n", "def f():\n    return ().__class__\n"):
        result = g.evaluate(answer(FILES["lib/money.py"] + bad), item())
        assert result["reward"] == 0.0 and result["outcome"] in {"unsupported_syntax", "incorrect"}, bad
    # Dynamic execution is never available, even on the tested path.
    called = FILES["lib/money.py"].replace("    step =", "    eval('1')\n    step =")
    assert g.evaluate(answer(called), item())["outcome"] == "unsupported_syntax"


def test_large_rewrite_is_penalised():
    noisy = FILES["lib/money.py"] + "".join("\ndef helper%d():\n    return %d\n" % (i, i) for i in range(20))
    result = g.evaluate(answer(noisy), item())
    assert result["pass_at_1"] and 0.95 <= result["reward"] < 1.0


def test_budget_exhaustion_is_execution_limit():
    loop = FILES["lib/money.py"].replace("    step =", "    n = 0\n    while True:\n        n += 1\n    step =")
    assert g.evaluate(answer(loop), item())["outcome"] == "execution_limit"


def test_grader_source_has_no_dynamic_execution():
    source = g.python_grader()["source"]
    for word in ("getattr(", "exec(", "eval(", "compile(", "open(", "__import__"):
        assert word not in source
