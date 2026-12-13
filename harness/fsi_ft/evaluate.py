"""Deterministic metrics and bounded evaluation for the workshop.

The local code runner is a restricted Python subprocess for workshop-authored
pure functions. It is not an OS security boundary for hostile code. Run such
code in a disposable VM or container with no credentials and no network.
"""

from __future__ import annotations

import ast
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any, Callable, Mapping, Sequence


def canonical_hash(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _paired(gold: Sequence, predictions: Sequence) -> None:
    if not gold or len(gold) != len(predictions):
        raise ValueError("Gold and predictions must have the same nonzero length")


def _classification_labels(gold: Sequence[str], labels: Sequence[str]) -> list[str]:
    if labels is None:
        raise ValueError("A frozen label set is required")
    labels = list(labels)
    if (not labels or any(not isinstance(label, str) or not label for label in labels) or
        len(set(labels)) != len(labels) or any(g not in labels for g in gold)):
        raise ValueError("Labels must be unique and include every gold label")
    return labels


def classification_metrics(gold: Sequence[str], predictions: Sequence[str],
                           labels: Sequence[str], *, confidences: Sequence[float] | None = None,
                           threshold: float | None = None, target_precision: float = .99) -> dict:
    """Closed-label metrics; invalid predictions still count in every denominator.

    An abstention threshold must be frozen on a separate calibration split.
    Reported test precision is observed, not a guarantee of future precision.
    """
    _paired(gold, predictions)
    labels = _classification_labels(gold, labels)
    if not 0 < target_precision <= 1:
        raise ValueError("target_precision must be in (0, 1]")
    n = len(gold)
    gold_counts, predicted_counts = Counter(gold), Counter(predictions)
    pair_counts = Counter(zip(gold, predictions))
    invalid_counts = Counter(g for g, p in zip(gold, predictions) if p not in labels)
    recall, f1s, per_class, matrix = {}, [], {}, []
    for label in labels:
        tp = pair_counts[label, label]
        fp = predicted_counts[label] - tp
        fn = gold_counts[label] - tp
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall[label] = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
        f1s.append(f1)
        per_class[label] = {"precision": precision, "recall": recall[label], "f1": f1,
                            "support": tp + fn}
        matrix.append([pair_counts[label, pred] for pred in labels] + [invalid_counts[label]])
    accepted = None
    if confidences is not None or threshold is not None:
        if confidences is None or threshold is None or len(confidences) != n:
            raise ValueError("Abstention requires both confidences and a frozen threshold")
        if not math.isfinite(threshold) or not 0 <= threshold <= 1:
            raise ValueError("threshold must be between zero and one")
        if any(not math.isfinite(c) or not 0 <= c <= 1 for c in confidences):
            raise ValueError("Confidence values must be finite and between zero and one")
        selected = [i for i, c in enumerate(confidences) if c >= threshold and predictions[i] in labels]
        precision = sum(gold[i] == predictions[i] for i in selected) / len(selected) if selected else None
        accepted = {"threshold": threshold, "target_precision": target_precision,
                    "precision": precision, "coverage": len(selected) / n,
                    "abstention_rate": 1 - len(selected) / n,
                    "target_met": precision is not None and precision >= target_precision,
                    "note": "Threshold is frozen before test evaluation; test precision is empirical."}
    return {"n": n, "accuracy": sum(g == p for g, p in zip(gold, predictions)) / n,
            "macro_f1": sum(f1s) / len(f1s),
            "invalid_label_rate": sum(invalid_counts.values()) / n,
            "per_class_recall": recall, "per_class": per_class,
            "lowest_per_class_recall": min(recall.values()),
            "confusion_matrix": matrix, "confusion_labels": labels + ["<INVALID>"],
            "abstention": accepted}


def calibrate_threshold(gold: Sequence[str], predictions: Sequence[str], confidences: Sequence[float],
                        *, labels: Sequence[str], target_precision: float = .99) -> float | None:
    """Select maximum empirical coverage on validation, respecting score ties.

    Keep this validation data separate from the frozen test set. None means no
    threshold met the target. Use the same frozen label set as test scoring;
    invalid predictions are never accepted. This is not a statistical precision
    guarantee.
    """
    _paired(gold, predictions)
    labels = _classification_labels(gold, labels)
    if len(confidences) != len(gold) or not 0 < target_precision <= 1:
        raise ValueError("Invalid calibration dimensions or target")
    if any(not math.isfinite(c) or not 0 <= c <= 1 for c in confidences):
        raise ValueError("Confidence values must be finite and between zero and one")
    for threshold in sorted(set(confidences)):
        selected = [i for i, c in enumerate(confidences) if c >= threshold and
                    predictions[i] in labels]
        if selected and sum(gold[i] == predictions[i] for i in selected) / len(selected) >= target_precision:
            return threshold
    return None


def _flatten(obj: Mapping[str, Any], prefix: str = "") -> dict:
    flat = {}
    for key, value in obj.items():
        name = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(value, dict) and value:
            flat.update(_flatten(value, name))
        else:
            flat[name] = value
    return flat


def _json_object(value: Any) -> dict | None:
    if isinstance(value, str):
        try:
            def finite_float(number):
                result = float(number)
                if not math.isfinite(result):
                    raise ValueError("Nonfinite JSON number")
                return result

            def unique_object(pairs):
                result = {}
                for key, item in pairs:
                    if key in result:
                        raise ValueError("Duplicate JSON key")
                    result[key] = item
                return result
            value = json.loads(value, object_pairs_hook=unique_object,
                               parse_float=finite_float,
                               parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
        except (json.JSONDecodeError, ValueError):
            return None
    elif isinstance(value, dict):
        # Already-decoded predictions must satisfy the same JSON contract.
        try:
            json.dumps(value, allow_nan=False)
        except (TypeError, ValueError):
            return None
    return value if isinstance(value, dict) else None


def _known(value: Any) -> bool:
    return value is not None and value != "UNKNOWN"


def parse_json_object(value: Any) -> dict | None:
    """Parse a strict JSON object; reject duplicate keys and nonfinite numbers.

    Public interface for lab-specific schema validation. The shared metric
    implementation uses the same parser, so syntax acceptance stays aligned.
    """
    return _json_object(value)


def _equal(a: Any, b: Any) -> bool:
    # JSON types matter: True is not the number 1.
    return json.dumps(a, sort_keys=True, ensure_ascii=False) == json.dumps(b, sort_keys=True, ensure_ascii=False)


def extraction_metrics(gold: Sequence[Mapping], predictions: Sequence[Any], fields: Sequence[str] | None = None) -> dict:
    """Exact field/value micro metrics. UNKNOWN/null abstain from assertions.

    Wrong values produce both a false positive and false negative. A missing
    field is not an exact match, even when its gold value is UNKNOWN.
    Invented-field rate is unsupported assertions / all non-UNKNOWN assertions.
    """
    _paired(gold, predictions)
    if any(not isinstance(g, dict) for g in gold):
        raise ValueError("Extraction gold must contain JSON objects")
    gold_flat = [_flatten(g) for g in gold]
    fields = list(fields) if fields is not None else sorted({k for g in gold_flat for k in g})
    if not fields or len(set(fields)) != len(fields):
        raise ValueError("Extraction fields must be nonempty and unique")
    if any(set(g) - set(fields) for g in gold_flat):
        raise ValueError("Gold contains fields outside the declared schema")
    parsed = [_json_object(p) for p in predictions]
    pred_flat = [_flatten(p) if p is not None else {} for p in parsed]
    per_field, total_tp, total_fp, total_fn = {}, 0, 0, 0
    for field in fields:
        tp = fp = fn = exact = 0
        for g, p in zip(gold_flat, pred_flat):
            asserted = field in p and _known(p[field])
            expected = field in g and _known(g[field])
            correct = field in g and field in p and _equal(g[field], p[field])
            tp += bool(asserted and expected and correct)
            fp += bool(asserted and not (expected and correct))
            fn += bool(expected and not (asserted and correct))
            exact += bool(correct)
        total_tp += tp
        total_fp += fp
        total_fn += fn
        per_field[field] = {"precision": tp / (tp + fp) if tp + fp else 0.0,
                            "recall": tp / (tp + fn) if tp + fn else 0.0,
                            "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0,
                            "exact_match": exact / len(gold), "support": tp + fn}
    # Unknown schema keys are errors rather than disappearing from micro precision.
    total_fp += sum(sum(k not in fields and _known(v) for k, v in p.items()) for p in pred_flat)
    asserted = sum(sum(_known(v) for v in p.values()) for p in pred_flat)
    invented = sum(sum(_known(v) and (k not in g or not _known(g[k])) for k, v in p.items())
                   for g, p in zip(gold_flat, pred_flat))
    return {"n": len(gold), "field_precision": total_tp / (total_tp + total_fp) if total_tp + total_fp else 0.0,
            "field_recall": total_tp / (total_tp + total_fn) if total_tp + total_fn else 0.0,
            "field_f1": 2 * total_tp / (2 * total_tp + total_fp + total_fn) if 2 * total_tp + total_fp + total_fn else 0.0,
            "json_validity": sum(p is not None for p in parsed) / len(gold),
            "invented_field_rate": invented / asserted if asserted else 0.0,
            "invented_assertions": invented, "asserted_fields": asserted,
            "record_exact_match": sum(p is not None and _equal(g, p) for g, p in zip(gold, parsed)) / len(gold),
            "counts": {"tp": total_tp, "fp": total_fp, "fn": total_fn, "invented": invented,
                       "asserted": asserted, "valid": sum(p is not None for p in parsed),
                       "exact": sum(p is not None and _equal(g, p) for g, p in zip(gold, parsed))},
            "exact_match_per_field": {f: v["exact_match"] for f, v in per_field.items()},
            "per_field": per_field}


_SAFE_EXPORTS = {
    "math": "ceil floor trunc sqrt isqrt pow exp expm1 log log2 log10 log1p sin cos tan asin acos atan atan2 radians degrees hypot dist fabs fmod remainder copysign isfinite isinf isnan isclose comb perm factorial gcd lcm prod fsum pi e tau inf nan",
    "decimal": "Decimal Context ROUND_CEILING ROUND_DOWN ROUND_FLOOR ROUND_HALF_DOWN ROUND_HALF_EVEN ROUND_HALF_UP ROUND_UP getcontext localcontext",
    "datetime": "date datetime time timedelta timezone MINYEAR MAXYEAR",
    "calendar": "isleap leapdays weekday monthrange timegm",
    "re": "compile match fullmatch search sub subn split findall finditer escape IGNORECASE MULTILINE DOTALL ASCII VERBOSE",
    "collections": "Counter defaultdict deque namedtuple OrderedDict",
    "itertools": "accumulate chain combinations combinations_with_replacement compress count cycle dropwhile filterfalse groupby islice pairwise permutations product repeat starmap takewhile tee zip_longest",
    "functools": "reduce partial",
    "statistics": "mean fmean median median_low median_high mode multimode geometric_mean harmonic_mean pstdev pvariance stdev variance quantiles",
}
_SAFE_MODULES = set(_SAFE_EXPORTS)
# A positive attribute list also prevents public reflection routes such as
# generator.gi_frame.f_globals. Modules expose only the exports listed above.
_SAFE_ATTRIBUTES = set(" ".join(_SAFE_EXPORTS.values()).split()) | set(
    "append extend insert pop remove clear copy count index reverse sort get keys values items update setdefault "
    "add discard union intersection difference symmetric_difference issubset issuperset isdisjoint "
    "lower upper casefold strip lstrip rstrip split rsplit splitlines join replace startswith endswith "
    "isdigit isalpha isalnum isspace zfill rjust ljust center partition rpartition encode decode format format_map "
    "quantize normalize to_integral_value to_integral_exact as_tuple is_finite is_nan is_signed is_zero "
    "year month day hour minute second microsecond days seconds total_seconds weekday isoweekday "
    "isoformat fromisoformat strftime strptime date time timetz timestamp fromtimestamp utcfromtimestamp "
    "today now utcnow astimezone tzinfo utcoffset dst toordinal fromordinal combine "
    "group groups groupdict start end span finditer fullmatch search match most_common elements "
    "popleft appendleft extendleft rotate maxlen real imag conjugate numerator denominator bit_length "
    "precision prec rounding traps flags Emax Emin capitals clamp".split())
_BANNED_NAMES = {"eval", "exec", "compile", "open", "input", "getattr", "setattr", "delattr", "vars", "globals", "locals", "breakpoint", "help", "dir", "type", "object", "super", "memoryview"}
_SAFE_BUILTINS = set(
    "abs all any bool dict enumerate filter float frozenset int isinstance issubclass len list map "
    "max min next pow range reversed round set slice sorted str sum tuple zip Exception ValueError "
    "TypeError ArithmeticError ZeroDivisionError AssertionError StopIteration".split())


def _check_binding(name: str | None) -> None:
    if name is None:
        return
    if name.startswith("_") or name in _BANNED_NAMES:
        raise ValueError(f"Disallowed name: {name}")
    if name in _SAFE_BUILTINS:
        raise ValueError(f"Cannot shadow workshop builtin: {name}")


def _check_code(source: str) -> None:
    if not isinstance(source, str) or len(source) > 100_000:
        raise ValueError("Code must be a string of at most 100000 characters")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and (node.id.startswith("_") or node.id in _BANNED_NAMES):
            raise ValueError(f"Disallowed name: {node.id}")
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            _check_binding(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            _check_binding(node.name)
        elif isinstance(node, ast.arg):
            _check_binding(node.arg)
        elif isinstance(node, ast.alias):
            _check_binding(node.asname or node.name.split(".")[0])
        elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            _check_binding(node.name)
        elif isinstance(node, ast.MatchMapping):
            _check_binding(node.rest)
        elif isinstance(node, (ast.TypeVar, ast.ParamSpec, ast.TypeVarTuple)):
            _check_binding(node.name)
        if isinstance(node, ast.Attribute) and node.attr not in _SAFE_ATTRIBUTES:
            raise ValueError(f"Attribute is outside the workshop allowlist: {node.attr}")
        if isinstance(node, ast.Import):
            if any(a.name not in _SAFE_MODULES or (a.asname or a.name).startswith("_") for a in node.names):
                raise ValueError("Import is outside the workshop allowlist")
        if isinstance(node, ast.ImportFrom):
            if (node.level or node.module not in _SAFE_MODULES or
                any(a.name not in _SAFE_EXPORTS[node.module].split() or (a.asname or a.name).startswith("_") for a in node.names)):
                raise ValueError("Import is outside the workshop allowlist")
        if isinstance(node, (ast.ClassDef, ast.Global, ast.Nonlocal)):
            raise ValueError("Classes and global/nonlocal declarations are outside the workshop runner")


def run_code_tests(code: str, tests: str, *, timeout: float = 3.0) -> dict:
    """Run assertion-based tests once in a clean, restricted subprocess.

    No inherited credentials, private attributes, filesystem/network/process
    imports, or unrestricted builtins. Timeout kills the child. POSIX also uses
    CPU/address-space limits; Windows has the timeout but no memory limit.
    This is defense in depth, not a security boundary for arbitrary hostile code.
    """
    if not 0 < timeout <= 120:
        raise ValueError("timeout must be in (0, 120] seconds")
    try:
        _check_code(code)
        _check_code(tests)
        if not any(isinstance(node, ast.Assert) for node in ast.walk(ast.parse(tests))):
            raise ValueError("At least one assertion-based test is required")
    except (ValueError, SyntaxError) as exc:
        return {"passed": False, "status": "rejected", "error": str(exc)[:500]}
    runner = '''import ast, builtins, json, sys, types
try:
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_limit, cpu_limit))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
except ImportError:
    pass
real_import = builtins.__import__
class ReadOnlyModule(types.SimpleNamespace):
    def __setattr__(self, name, value):
        raise AttributeError("Workshop module exports are read-only")
    def __delattr__(self, name):
        raise AttributeError("Workshop module exports are read-only")
proxies = {}
for module_name, export_names in module_exports.items():
    module = real_import(module_name)
    proxies[module_name] = ReadOnlyModule(**{name: getattr(module, name) for name in export_names.split()})
def safe_import(name, globals=None, locals=None, fromlist=(), level=0):
    if name not in allowed_modules or level:
        raise ImportError("Import not allowed")
    return proxies[name]
safe = {name: getattr(builtins, name) for name in builtin_names}
safe["__import__"] = safe_import
scope = {"__builtins__": safe}
assertion_count = 0
def mark_assertion():
    global assertion_count
    assertion_count += 1
class CountAssertions(ast.NodeTransformer):
    def visit_Assert(self, node):
        marker = ast.Expr(ast.Call(ast.Name("__fsi_assert__", ast.Load()), [], []))
        return [ast.copy_location(marker, node), node]
test_tree = ast.fix_missing_locations(CountAssertions().visit(ast.parse(test_source)))
try:
    exec(candidate_source, scope)
    scope["__fsi_assert__"] = mark_assertion
    exec(compile(test_tree, "<workshop tests>", "exec"), scope)
    if assertion_count == 0:
        print(json.dumps({"passed": False, "status": "no_assertions_executed"}))
    else:
        print(json.dumps({"passed": True, "status": "passed", "assertions_executed": assertion_count}))
except BaseException as exc:
    print(json.dumps({"passed": False, "status": "failed", "error": type(exc).__name__ + ": " + str(exc)[:500]}))
'''
    runner = (f"cpu_limit = {max(1, math.ceil(timeout))!r}\nallowed_modules = {sorted(_SAFE_MODULES)!r}\nmodule_exports = {_SAFE_EXPORTS!r}\n"
              f"builtin_names = {sorted(_SAFE_BUILTINS)!r}\n"
              f"candidate_source = {code!r}\ntest_source = {tests!r}\n" + runner)
    with tempfile.TemporaryDirectory(prefix="fsi-code-") as directory:
        script = Path(directory) / "runner.py"
        script.write_text(runner, encoding="utf-8")
        # Windows needs SystemRoot to load the interpreter runtime. No Azure,
        # proxy, home, or other identity environment variables reach the child.
        env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ}
        try:
            completed = subprocess.run([sys.executable, "-I", "-S", str(script)], cwd=directory,
                                       env=env, capture_output=True, text=True, timeout=timeout,
                                       creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        except subprocess.TimeoutExpired:
            return {"passed": False, "status": "timeout"}
    if completed.returncode:
        return {"passed": False, "status": "process_error", "returncode": completed.returncode}
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError:
        return {"passed": False, "status": "invalid_runner_result"}


def code_metrics(results: Sequence[Mapping]) -> dict:
    if not results:
        raise ValueError("At least one code test result is required")
    return {"n": len(results), "pass_at_1": sum(r.get("passed") is True for r in results) / len(results),
            "timeout_rate": sum(r.get("status") == "timeout" for r in results) / len(results)}


def percentile(values: Sequence[float], percent: float) -> float | None:
    if not values:
        return None
    if not 0 <= percent <= 100 or any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("Invalid percentile or latency")
    ordered = sorted(values)
    index = (len(ordered) - 1) * percent / 100
    low, high = math.floor(index), math.ceil(index)
    return ordered[low] + (ordered[high] - ordered[low]) * (index - low)


def estimate_cost(prompt_tokens: int, completion_tokens: int, n: int, price: Mapping | None,
                  *, hosting_hours: float = 0, amortization_items: int | None = None) -> dict:
    """USD estimate from a sourced, dated rate card. Missing rates stay unknown."""
    if (any(type(v) is not int or v < 0 for v in (prompt_tokens, completion_tokens, n)) or n == 0 or
        not isinstance(hosting_hours, (int, float)) or not math.isfinite(hosting_hours) or hosting_hours < 0):
        raise ValueError("Token, item, and hosting values must be nonnegative; n must be positive")
    if amortization_items is not None and (type(amortization_items) is not int or amortization_items <= 0):
        raise ValueError("amortization_items must be positive")
    if not price or any(price.get(k) is None for k in ("input_per_million", "output_per_million", "hosting_per_hour")):
        return {"status": "unavailable", "reason": "No complete rate card supplied", "total_usd": None,
                "per_1000_items_usd": None, "source": price.get("source") if price else None}
    if not price.get("source") or not price.get("as_of"):
        raise ValueError("Rate cards require source and as_of")
    for key in ("input_per_million", "output_per_million", "hosting_per_hour"):
        if not isinstance(price[key], (int, float)) or not math.isfinite(price[key]) or price[key] < 0:
            raise ValueError("Price rates must be finite and nonnegative")
    token_cost = (prompt_tokens * price["input_per_million"] + completion_tokens * price["output_per_million"]) / 1e6
    hosting_cost = hosting_hours * price["hosting_per_hour"]
    volume = amortization_items or n
    return {"status": price.get("status", "estimate"), "token_usd": token_cost,
            "hosting_usd": hosting_cost, "total_usd": token_cost + hosting_cost,
            "per_1000_items_usd": 1000 * (token_cost / n + hosting_cost / volume),
            "hosting_amortization_items": volume, "hosting_hours": hosting_hours,
            "source": price["source"], "as_of": price["as_of"], "rate_card": dict(price)}


def summarize_telemetry(rows: Sequence[Mapping], price: Mapping | None = None, *,
                        hosting_hours: float = 0, amortization_items: int | None = None) -> dict:
    if not rows:
        raise ValueError("Telemetry needs at least one row")
    for row in rows:
        for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
            if row.get(key) is not None and (type(row[key]) is not int or row[key] < 0):
                raise ValueError("Token usage must be nonnegative integers")
        if row.get("latency_seconds") is not None and (not isinstance(row["latency_seconds"], (int, float)) or
                not math.isfinite(row["latency_seconds"]) or row["latency_seconds"] < 0):
            raise ValueError("Latency must be finite and nonnegative")
    token_observations = sum(row.get("prompt_tokens") is not None and row.get("completion_tokens") is not None for row in rows)
    prompt_tokens = sum(row.get("prompt_tokens") or 0 for row in rows)
    completion_tokens = sum(row.get("completion_tokens") or 0 for row in rows)
    latency = [row["latency_seconds"] for row in rows if row.get("latency_seconds") is not None]
    cost = estimate_cost(prompt_tokens, completion_tokens, len(rows), price,
                         hosting_hours=hosting_hours, amortization_items=amortization_items)
    if token_observations < len(rows):
        # Hosting and rate-card provenance do not depend on token observations.
        cost = {**cost, "status": "unavailable", "reason": "Token usage is missing for some rows",
                "token_usd": None, "total_usd": None, "per_1000_items_usd": None}
    return {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
            "total_tokens": sum(row.get("total_tokens") if row.get("total_tokens") is not None else
                                (row.get("prompt_tokens") or 0) + (row.get("completion_tokens") or 0) for row in rows),
            "token_observations": token_observations,
            "latency_p50_seconds": percentile(latency, 50), "latency_p95_seconds": percentile(latency, 95),
            "latency_observations": len(latency),
            "cost": cost}


def metrics_for_rows(rows: Sequence[Mapping], kind: str, *, labels=None, fields=None, abstention=None) -> dict:
    if kind == "classification":
        options = {}
        if abstention is not None:
            options = {"confidences": [r["confidence"] for r in rows], "threshold": abstention["threshold"],
                       "target_precision": abstention["target_precision"]}
        return classification_metrics([r["gold"] for r in rows], [r["prediction"] for r in rows], labels, **options)
    if kind == "extraction":
        return extraction_metrics([r["gold"] for r in rows], [r["prediction"] for r in rows], fields)
    if kind == "code":
        return code_metrics([r["code_result"] for r in rows])
    raise ValueError("kind must be classification, extraction, or code")


def run_evaluation(settings: Any, deployment: str, records: Sequence[Mapping], prompt: str, *,
                   model_id: str, model_version: str, base_model_id: str | None = None,
                   base_model_version: str | None = None,
                   kind: str = "classification", labels: Sequence[str] | None = None,
                   fields: Sequence[str] | None = None, concurrency: int = 4,
                   chat_fn: Callable | None = None, price: Mapping | None = None,
                   hosting_hours: float = 0, amortization_items: int | None = None,
                   timeout: float = 60, max_retries: int = 3, chat_options: Mapping | None = None,
                   code_timeout: float = 3, dataset_type: str = "unspecified",
                   abstention: Mapping | None = None) -> dict:
    """Evaluate each record exactly once, preserving order despite concurrency.

    Record schema: {id, input, gold}; code records also require tests (assertions).
    Gold/tests never enter the chat prompt. Any request failure aborts the run,
    avoiding scores computed on a silently selected successful subset.
    """
    if not records or not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("A nonempty frozen test set and prompt are required")
    if not isinstance(concurrency, int) or not 1 <= concurrency <= 32:
        raise ValueError("concurrency must be between 1 and 32")
    if kind not in {"classification", "extraction", "code"}:
        raise ValueError("Unknown evaluation kind")
    frozen = [dict(r) for r in records]
    if any(not {"id", "input", "gold"} <= set(r) or not isinstance(r["input"], str) for r in frozen):
        raise ValueError("Every record requires id, string input, and gold")
    if len({str(r["id"]) for r in frozen}) != len(frozen):
        raise ValueError("Test record IDs must be unique")
    reserved = {"prediction", "raw_output", "confidence", "latency_seconds", "prompt_tokens", "completion_tokens",
                "total_tokens", "request_id", "code_result"}
    if any(reserved & r.keys() for r in frozen):
        raise ValueError("Input records contain reserved evaluation-result fields")
    if kind == "classification":
        classification_metrics([r["gold"] for r in frozen], [r["gold"] for r in frozen], labels or [])
    if kind == "code" and any(not isinstance(r.get("tests"), str) for r in frozen):
        raise ValueError("Code records require assertion-based tests")
    if abstention is not None:
        abstention = dict(abstention)
        if kind != "classification" or not {"threshold", "target_precision", "calibration_sha256", "calibration_n"} <= abstention.keys():
            raise ValueError("Abstention requires classification and frozen calibration metadata")
        digest = abstention["calibration_sha256"]
        if (not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest) or
            digest == canonical_hash(frozen) or type(abstention["calibration_n"]) is not int or abstention["calibration_n"] <= 0):
            raise ValueError("Calibration must be a separate nonempty split with its SHA-256 recorded")
        classification_metrics([frozen[0]["gold"]], [frozen[0]["gold"]], labels,
                               confidences=[1.0], threshold=abstention["threshold"], target_precision=abstention["target_precision"])
    options = dict(chat_options or {})
    if {"settings", "deployment", "messages", "timeout", "max_retries"} & options.keys():
        raise ValueError("chat_options cannot override evaluation configuration")
    shared_client = None
    if chat_fn is None:
        if "client" in options:
            raise ValueError("The default evaluator owns its shared client")
        from .clients import chat, make_client
        chat_fn = chat
        shared_client = make_client(settings, timeout=timeout, max_retries=max_retries)

    def evaluate_one(record):
        result = chat_fn(settings, deployment,
                         [{"role": "system", "content": prompt}, {"role": "user", "content": record["input"]}],
                         timeout=timeout, max_retries=max_retries,
                         **({"client": shared_client} if shared_client is not None else {}), **options)
        get = result.get if isinstance(result, dict) else lambda key, default=None: getattr(result, key, default)
        output = get("output")
        if not isinstance(output, str):
            raise ValueError("Chat result must include a string output")
        row = {**record, "prediction": output.strip(), "latency_seconds": get("latency_seconds"),
               "prompt_tokens": get("prompt_tokens"), "completion_tokens": get("completion_tokens"),
               "total_tokens": get("total_tokens"), "request_id": get("request_id")}
        if abstention is not None:
            parsed = _json_object(output)
            valid = (parsed is not None and isinstance(parsed.get("label"), str) and
                     type(parsed.get("confidence")) in (int, float) and math.isfinite(parsed["confidence"]) and
                     0 <= parsed["confidence"] <= 1)
            row.update(raw_output=output, prediction=parsed["label"] if valid else None,
                       confidence=float(parsed["confidence"]) if valid else 0.0)
        if kind == "code":
            row["code_result"] = run_code_tests(output, record["tests"], timeout=code_timeout)
        return row

    # Keep at most concurrency futures queued. A failure cancels pending work
    # rather than sending the remainder of a large dataset after the first error.
    pool = None
    pending, next_index = {}, 0
    rows = [None] * len(frozen)
    try:
        pool = ThreadPoolExecutor(max_workers=concurrency)
        while next_index < len(frozen) or pending:
            while next_index < len(frozen) and len(pending) < concurrency:
                pending[pool.submit(evaluate_one, frozen[next_index])] = next_index
                next_index += 1
            completed, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in completed:
                rows[pending.pop(future)] = future.result()
    finally:
        try:
            if pool is not None:
                pool.shutdown(wait=True, cancel_futures=True)
        finally:
            if shared_client is not None:
                shared_client.close()
    return {"schema_version": 1, "created_at": datetime.now(timezone.utc).isoformat(),
            "deployment": deployment, "model_id": model_id, "model_version": model_version,
            "base_model_id": base_model_id or model_id,
            "base_model_version": base_model_version or model_version,
            "kind": kind, "dataset_type": dataset_type,
            "test_set_sha256": canonical_hash(frozen), "prompt_sha256": canonical_hash(prompt),
            "prompt": prompt, "labels": list(labels or []), "fields": list(fields or []),
            "inference_options": options, "abstention": abstention, "rows": rows,
            "metrics": metrics_for_rows(rows, kind, labels=labels, fields=fields, abstention=abstention),
            "telemetry": summarize_telemetry(rows, price, hosting_hours=hosting_hours,
                                             amortization_items=amortization_items)}
