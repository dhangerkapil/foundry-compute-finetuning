"""Independent regression coverage from the T1 evaluator/evidence review."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from fsi_ft.evaluate import _check_code, classification_metrics, extraction_metrics, run_code_tests, run_evaluation
from fsi_ft.evidence import _intervals, build_evidence
from fsi_ft.stats import paired_bootstrap_metric

FIXTURES = Path(__file__).parent / "fixtures" / "evidence"


def _config():
    config = json.loads((FIXTURES / "config.json").read_text(encoding="utf-8"))
    for key in ("base", "tuned"):
        config[key] = json.loads((FIXTURES / config[key]).read_text(encoding="utf-8"))
    for key in ("base", "tuned"):
        config["realistic"][key] = json.loads((FIXTURES / config["realistic"][key]).read_text(encoding="utf-8"))
    config["comparators"] = []
    config["bootstrap_resamples"] = 100
    return config


@pytest.mark.parametrize("source", [
    "import calendar\ncalendar.sys.modules['os']",
    "import statistics\nstatistics.sys.modules['os']",
    "import re\nre.enum.sys.modules['os']",
    "from calendar import sys",
    "from re import enum",
    "g = (x for x in [1])\ng.gi_frame.f_globals",
])
def test_restricted_runner_rejects_transitive_module_and_frame_access(source):
    # Validation only: no operating-system command or side effect is executed.
    with pytest.raises(ValueError):
        _check_code(source)


def test_restricted_runner_still_supports_finance_date_helpers():
    candidate = "import calendar\nfrom datetime import date\ndef days_in_month(year, month):\n    return calendar.monthrange(year, month)[1]"
    tests = "assert days_in_month(2024, 2) == 29\nassert days_in_month(2025, 2) == 28"
    result = run_code_tests(candidate, tests, timeout=15)
    assert result["passed"], result


@pytest.mark.parametrize("field,value", [
    ("inference_options", {"temperature": 0.99}),
    ("labels", ["card", "transfer", "balance", "extra-label"]),
    ("fields", ["unexpected-field"]),
])
def test_realistic_drop_requires_same_scoring_and_inference_contract(tmp_path, field, value):
    config = _config()
    for role in ("base", "tuned"):
        config["realistic"][role][field] = deepcopy(value)
    with pytest.raises(ValueError):
        build_evidence(config, tmp_path)


def test_synthetic_results_cannot_be_relabelled_as_the_realistic_set(tmp_path):
    config = _config()
    config["realistic"] = {"base": deepcopy(config["base"]), "tuned": deepcopy(config["tuned"])}
    with pytest.raises(ValueError, match="realistic|Realistic"):
        build_evidence(config, tmp_path)


def test_lower_is_better_bootstrap_metadata_matches_conclusion(tmp_path):
    config = _config()
    config["realistic"] = None
    manifest = build_evidence(config, tmp_path)
    interval = manifest["paired_intervals"]["invalid_label_rate"]
    assert interval["higher_is_better"] is False
    assert interval["direction"] == "lower is better"


def test_wrong_known_field_value_counts_as_precision_and_recall_error():
    result = extraction_metrics([{"amount": 20, "currency": "USD"}], [{"amount": 10, "currency": "USD"}])
    assert result["field_precision"] == result["field_recall"] == result["field_f1"] == .5
    assert result["exact_match_per_field"] == {"amount": 0, "currency": 1}


def test_invalid_json_does_not_gain_unknown_exact_matches():
    result = extraction_metrics([{"amount": "UNKNOWN"}], ["not-json"])
    assert result["json_validity"] == 0
    assert result["exact_match_per_field"]["amount"] == 0
    assert result["record_exact_match"] == 0


def test_abstention_survives_runner_and_evidence_with_separate_model_thresholds(tmp_path):
    records = [{"id": "one", "input": "First input", "gold": "A"},
               {"id": "two", "input": "Second input", "gold": "B"}]
    labels = ["A", "B"]
    calibration = {"target_precision": .99, "calibration_sha256": "a" * 64, "calibration_n": 20}

    def fake_chat(_settings, deployment, messages, **_kwargs):
        second = messages[-1]["content"] == "Second input"
        confidence = .85 if deployment == "tuned" else .70 if second else .95
        return {"output": json.dumps({"label": "B" if second else "A", "confidence": confidence}),
                "prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15, "latency_seconds": .1}

    runs = {}
    for role, threshold in (("base", .9), ("tuned", .8)):
        runs[role] = run_evaluation(None, role, records, "Return label and confidence.", labels=labels,
                                   model_id="fixture-base" if role == "base" else "fixture-ft",
                                   model_version="1", base_model_id="fixture-base", base_model_version="1",
                                   abstention={**calibration, "threshold": threshold}, chat_fn=fake_chat)
    manifest = build_evidence({**runs, "fixture": True, "bootstrap_resamples": 100}, tmp_path)
    assert manifest["metrics"]["base"]["abstention"]["coverage"] == .5
    assert manifest["metrics"]["tuned"]["abstention"]["coverage"] == 1
    assert manifest["abstention"]["base"]["threshold"] == .9
    assert manifest["abstention"]["tuned"]["threshold"] == .8
    assert "Observed precision" in (tmp_path / "scorecard.md").read_text(encoding="utf-8")


def test_optimized_macro_f1_bootstrap_matches_full_metric_with_absent_classes():
    labels = ["A", "B", "absent-in-sample"]
    gold, before, after = ["A", "A", "B"], ["A", "invalid", "A"], ["A", "A", "B"]
    base = {"kind": "classification", "labels": labels,
            "rows": [{"gold": g, "prediction": p} for g, p in zip(gold, before)]}
    tuned = {**base, "rows": [{"gold": g, "prediction": p} for g, p in zip(gold, after)]}
    interval = _intervals(base, tuned, resamples=100, seed=7)["macro_f1"]
    expected = paired_bootstrap_metric(gold, before, after,
                                      lambda g, p: classification_metrics(g, p, labels)["macro_f1"],
                                      n_resamples=100, seed=7)
    for key in ("difference", "ci_low", "ci_high"):
        assert interval[key] == pytest.approx(expected[key])


def test_extraction_bootstrap_aggregates_counts_not_mean_per_row_f1():
    gold = [{"x": 1, "missing": "UNKNOWN"}, {"x": 2, "missing": "known"}, {"x": 3, "missing": None}]
    before = [{"x": 1}, {"x": 0, "missing": "wrong", "extra": 1}, "not JSON"]
    after = [{"x": 1, "missing": "UNKNOWN"}, {"x": 2, "missing": "known"}, {"x": 0}]
    fields = ["x", "missing"]
    base = {"kind": "extraction", "fields": fields,
            "rows": [{"gold": g, "prediction": p} for g, p in zip(gold, before)]}
    tuned = {**base, "rows": [{"gold": g, "prediction": p} for g, p in zip(gold, after)]}
    interval = _intervals(base, tuned, resamples=100, seed=7)["field_f1"]
    expected = paired_bootstrap_metric(gold, before, after,
                                      lambda g, p: extraction_metrics(g, p, fields)["field_f1"],
                                      n_resamples=100, seed=7)
    for key in ("difference", "ci_low", "ci_high"):
        assert interval[key] == pytest.approx(expected[key])
