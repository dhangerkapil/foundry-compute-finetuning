"""Report checks cover missing money and evidence integrity, not chart styling."""
import copy
import json

import pytest

from labs.lab03_trackb import report


@pytest.fixture
def oracle_run(tmp_path, monkeypatch):
    """Score current frozen cases with supplied gold responses, without saved runs."""
    runner = report.runner
    cases = runner.load_cases("3c", ["test", "realistic"])
    calls = {}
    for case in cases:
        for step, value in (("extract", case["fields"]), ("code", {"code": case["gold_code"]})):
            calls[case["id"], step] = {"output": json.dumps(value), "prompt_tokens": 0,
                                      "completion_tokens": 0, "latency_seconds": 0.0}
    rows = runner.score_rows(cases, calls, "3c")
    summary = runner.summarize(rows, "3c", {}, None)
    root = tmp_path / "fixture-repo"
    target = root / "evidence/lab03c/oracle"
    target.mkdir(parents=True)
    (target / "cases.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    manifest = {"lab": "lab03c", "run": "oracle", "status": "offline oracle fixture", "oracle": True,
                "contract": runner.source_contract(cases, "3c", ["test", "realistic"]),
                "cases_sha256": runner.wf.sha256(target / "cases.jsonl"),
                "deployments": {"extract": ["oracle-extract"], "code": ["oracle-code"], "appetite": []},
                "model_note": "Supplied gold responses; no model was called."}
    (target / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (target / "summary.json").write_text(json.dumps({"manifest": manifest, "summary": summary}), encoding="utf-8")
    monkeypatch.setattr(report, "ROOT", root)
    return report.read_run("3c", "oracle")


def priced_run(hosting=12.0):
    return {"manifest": {"oracle": False},
            "rows": [{"split": "test", "tokens": {"extract": [10, 1], "code": [20, 2]}}] * 2
                    + [{"split": "test", "tokens": {"extract": [10, 1], "code": [20, 2], "appetite": [30, 3]}}],
            "summary": {"test": {"n": 3, "cost": {"hosting_usd": hosting, "steps": {
                "extract": {"n": 3, "token_usd": 0.0, "rate_card": {"hosting_per_hour": 3.95}},
                "code": {"n": 3, "token_usd": 0.3, "rate_card": {"hosting_per_hour": .3}},
                "appetite": {"n": 1, "token_usd": .2, "rate_card": {"hosting_per_hour": 0}},
            }}}}}


def test_step_allocation_preserves_total_and_does_not_charge_token_route_hosting():
    costs = report.step_costs(priced_run(), "test")
    assert sum(row["hosting_usd"] for row in costs.values()) == 12.0
    assert costs["appetite"]["hosting_usd"] == 0
    assert costs["appetite"]["per_1000_cases_usd"] == pytest.approx(.2 * 1000 / 3)
    assert sum(row["per_1000_cases_usd"] for row in costs.values()) == pytest.approx(12.5 * 1000 / 3)


def test_missing_hosting_does_not_become_zero():
    costs = report.step_costs(priced_run(None), "test")
    assert costs["extract"]["hosting_usd"] is None
    assert costs["extract"]["per_1000_cases_usd"] is None
    assert costs["code"]["token_usd"] == .3
    assert costs["appetite"]["per_1000_cases_usd"] is not None


def test_missing_token_usage_does_not_become_zero():
    run = priced_run()
    run["summary"]["test"]["cost"]["steps"]["appetite"]["token_usd"] = None
    assert report.step_costs(run, "test")["appetite"]["per_1000_cases_usd"] is None


def test_oracle_has_no_meaningful_inference_price():
    run = priced_run()
    run["manifest"]["oracle"] = True
    assert all(cost["per_1000_cases_usd"] is None for cost in report.step_costs(run, "test").values())


@pytest.mark.parametrize("name", ["../base", "a/b", "a\\b", "..", "", "/tmp"])
def test_invalid_run_path_rejected(name):
    with pytest.raises(ValueError):
        report.safe_name(name)


def test_changed_case_file_rejected_before_report_writes(tmp_path, monkeypatch, oracle_run):
    source = oracle_run
    root = tmp_path / "repo"
    target = root / "evidence/lab03c/oracle"
    target.mkdir(parents=True)
    manifest = source["manifest"]
    (target / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (target / "summary.json").write_text(json.dumps({"manifest": manifest, "summary": source["summary"]}), encoding="utf-8")
    (target / "cases.jsonl").write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(report, "ROOT", root)
    with pytest.raises(ValueError, match="cases changed"):
        report.read_run("3c", "oracle")


def test_source_case_drift_rejected(oracle_run):
    run = oracle_run
    run["rows"][0]["case_sha256"] = "modified"
    with pytest.raises(ValueError, match="Source case differs"):
        report.checked_cases("3c", [run])


def test_duplicate_case_rejected(tmp_path, monkeypatch, oracle_run):
    run = oracle_run
    root = tmp_path / "repo"
    target = root / "evidence/lab03c/oracle"
    target.mkdir(parents=True)
    (target / "cases.jsonl").write_text((json.dumps(run["rows"][0]) + "\n") * 2, encoding="utf-8")
    manifest = copy.deepcopy(run["manifest"])
    manifest["cases_sha256"] = report.runner.wf.sha256(target / "cases.jsonl")
    (target / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (target / "summary.json").write_text(json.dumps({"manifest": manifest, "summary": run["summary"]}), encoding="utf-8")
    monkeypatch.setattr(report, "ROOT", root)
    with pytest.raises(ValueError, match="unique"):
        report.read_run("3c", "oracle")


def test_baseline_report_does_not_invent_after_or_wins(tmp_path, oracle_run):
    run = oracle_run
    cases = report.checked_cases("3c", [run])
    text = report.examples_markdown([run], cases, tmp_path, "3c")
    assert "No after-run exists" in text
    assert "## Wins" not in text
    assert '"after":' not in text
    assert "Realistic diagnostic cases" in text and "Synthetic diagnostic cases" in text
    card = report.scorecard([run], None, "3c", tmp_path)
    assert "not model scores" in card
    assert "Paired changes" not in card


def test_report_generation_oracle_marks_all_artifacts(tmp_path, oracle_run):
    result = report.generate("3c", "oracle", out_dir=tmp_path)
    assert result["paired"] is False
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["oracle"] is True
    assert manifest["paired"] is None
    assert manifest["delta_charts"]["available"] is False
    assert not (tmp_path / "training.png").exists()
    for name, digest in manifest["files"].items():
        assert report.runner.wf.sha256(tmp_path / name) == digest
    assert "No tuned after-run" in (tmp_path / "README.md").read_text(encoding="utf-8")


def test_repeat_interval_is_presented_beside_selected_gain(tmp_path, oracle_run):
    before = copy.deepcopy(oracle_run)
    after = copy.deepcopy(oracle_run)
    before["manifest"].update(run="base", oracle=False)
    after["manifest"].update(run="base-repeat", oracle=False)
    interval = {"difference": .02, "ci_low": -.01, "ci_high": .04, "conclusion": "no significant difference"}
    paired = {"test": {"ticket_correct": interval}}
    repeat = {"comparisons": paired, "paths": [before["path"], after["path"]]}
    card = report.scorecard([before, after], paired, "3c", tmp_path, repeat)
    assert "repeatability comparison, not a fine-tuning gain" in card
    assert "Repeat paired 95% CI" in card
    assert "Selected paired 95% CI" in card
    assert "no significant difference" in card
    assert "does not establish a causal fine-tuning gain" in card


def test_detector_report_discloses_holdout_exposure(tmp_path, oracle_run):
    card = report.scorecard([oracle_run], None, "3c", tmp_path)
    assert "Notice flags against separate metadata labels" in card
    assert "Initial rule development saw holdout text" in card
    assert "not independent evidence of generalisation" in card
    assert "Independent notice-flag recall" not in card


def test_appetite_class_recall_shows_denominators_and_empty_classes(tmp_path, oracle_run):
    run = copy.deepcopy(oracle_run)
    run["summary"]["test"]["appetite"]["per_recommendation_recall"] = {
        "refer": {"n": 4, "recall": .5}, "request_information": {"n": 2, "recall": 1.0}}
    run["summary"]["realistic"]["appetite"]["per_recommendation_recall"] = {
        "manual_review": {"n": 0, "recall": 1.0}}
    card = report.scorecard([run], None, "3d", tmp_path)
    assert "| refer | 50.0% (n=4) | unavailable (n=0) |" in card
    assert "| request_information | 100.0% (n=2) | unavailable (n=0) |" in card
    assert "| manual_review | unavailable (n=0) | unavailable (n=0) |" in card


def test_claims_review_flags_show_misses_and_absent_support_per_split(tmp_path, oracle_run):
    run = copy.deepcopy(oracle_run)
    run["summary"]["test"]["per_flag_recall"] = {
        "COMPLETENESS_REVIEW": {"gold": 5, "missed": 2},
        "INJURY_REVIEW": {"gold": 8, "missed": 0},
    }
    run["summary"]["realistic"]["per_flag_recall"] = {
        "COMPLETENESS_REVIEW": {"gold": 2, "missed": 1},
        "CODE_FACT_CONFLICT": {"gold": 1, "missed": 0},
        "INJURY_STATUS_UNKNOWN": {"gold": 0, "missed": 0},
    }
    for row in run["rows"]:
        row["flags_extra"] = []
    run["rows"][0]["flags_extra"] = ["CODE_REVIEW"]
    card = report.scorecard([run], None, "3d", tmp_path)
    assert "| Review flag recall |" in card
    assert "| Review flag precision |" in card
    assert "| Escalation flag" not in card
    assert "| COMPLETENESS_REVIEW | 3/5 | 0 | 1/2 | 0 |" in card
    assert "| INJURY_REVIEW | 8/8 | 0 | no positive cases | 0 |" in card
    assert "| CODE_FACT_CONFLICT | no positive cases | 0 | 1/1 | 0 |" in card
    assert "| INJURY_STATUS_UNKNOWN | no positive cases | 0 | no positive cases | 0 |" in card
    assert "| CODE_REVIEW | no positive cases | 1 | no positive cases | 0 |" in card
    assert "invented value can hide a missing fact" in card
    assert "any review flag is missed" in report.decision_markdown([run], None, tmp_path, "3d")


def test_complaint_report_retains_notice_flags_and_escalation_labels(tmp_path, oracle_run):
    card = report.scorecard([oracle_run], None, "3c", tmp_path)
    assert "| Escalation flag recall |" in card
    assert "| Escalation flag precision |" in card
    assert "Notice flags against separate metadata labels" in card
    assert "Review flags: completeness" not in card


def test_priced_decision_includes_repeat_intervals_or_pending(tmp_path, oracle_run):
    interval = {"difference": -.02, "ci_low": -.04, "ci_high": .01}
    repeat = {"comparisons": {"test": {"extract_all_fields_exact": interval, "code_correct": interval}},
              "paths": [oracle_run["path"], oracle_run["path"]]}
    text = report.decision_markdown([oracle_run], None, tmp_path, "3c", repeat)
    assert "| test | extract | unavailable | -0.0200 | [-0.0400, +0.0100] |" in text
    assert "| test | code | unavailable | -0.0200 | [-0.0400, +0.0100] |" in text
    assert "neither interval alone establishes a causal fine-tuning gain" in text
    pending = report.decision_markdown([oracle_run], None, tmp_path, "3c")
    assert "**Pending:** no validated base/base-repeat receipt" in pending


@pytest.fixture
def delta_pair():
    """Small analytical fixture with one gain, one regression and absent classes."""
    before = {"manifest": {"oracle": False, "run": "fixture-before", "cases_sha256": "fixture-before-hash"},
              "rows": [
                  {"id": "a", "split": "test", "case_sha256": "case-a", "gold_code": "A", "code": "B", "field_hits": {"amount": False}},
                  {"id": "b", "split": "test", "case_sha256": "case-b", "gold_code": "A", "code": "A", "field_hits": {"amount": True}},
                  {"id": "c", "split": "realistic", "case_sha256": "case-c", "gold_code": "B", "code": "B", "field_hits": {"amount": True, "page_ref": True}},
              ]}
    after = copy.deepcopy(before)
    after["manifest"].update(run="fixture-after", cases_sha256="fixture-after-hash")
    after["rows"][0].update(code="A", field_hits={"amount": True})
    after["rows"][2].update(code="A", field_hits={"amount": False, "page_ref": True})
    return [before, after]


def test_paired_deltas_keep_direction_denominators_and_unavailable_values(delta_pair):
    result = report.paired_delta_metrics(delta_pair)
    assert result["fields"]["amount"]["test"] == {"n": 2, "before": .5, "after": 1.0, "delta": .5}
    assert result["fields"]["amount"]["realistic"]["delta"] == -1.0
    assert result["fields"]["page_ref"]["test"] == {"n": 0, "before": None, "after": None, "delta": None}
    assert result["classes"]["A"]["test"]["delta"] == .5
    assert result["classes"]["A"]["realistic"]["delta"] is None
    assert result["classes"]["B"]["realistic"]["delta"] == -1.0
    assert result["before_cases_sha256"] == "fixture-before-hash"
    assert result["after_cases_sha256"] == "fixture-after-hash"


def test_paired_delta_charts_are_real_images_and_have_auditable_values(tmp_path, delta_pair):
    from PIL import Image
    result = report.delta_charts(delta_pair, tmp_path)
    saved = json.loads((tmp_path / "deltas.json").read_text(encoding="utf-8"))
    assert saved == result
    assert saved["before_run"] == "fixture-before" and saved["after_run"] == "fixture-after"
    for name in ("field-deltas.png", "class-deltas.png"):
        with Image.open(tmp_path / name) as image:
            image.verify()
        with Image.open(tmp_path / name) as image:
            assert image.width >= 1000 and image.height >= 500


def test_baseline_clears_owned_stale_deltas_instead_of_showing_false_zero(tmp_path, delta_pair):
    for name in ("field-deltas.png", "class-deltas.png", "deltas.json", "keep.txt"):
        (tmp_path / name).write_text("fixture", encoding="utf-8")
    assert report.delta_charts(delta_pair[:1], tmp_path) is None
    assert not (tmp_path / "field-deltas.png").exists()
    assert not (tmp_path / "class-deltas.png").exists()
    assert not (tmp_path / "deltas.json").exists()
    assert (tmp_path / "keep.txt").read_text(encoding="utf-8") == "fixture"


@pytest.mark.parametrize("change", ["gold", "fields", "case", "oracle"])
def test_delta_charts_reject_unpaired_evidence(delta_pair, change):
    if change == "gold":
        delta_pair[1]["rows"][0]["gold_code"] = "changed"
    elif change == "fields":
        delta_pair[1]["rows"][0]["field_hits"] = {}
    elif change == "case":
        delta_pair[1]["rows"][0]["case_sha256"] = "changed"
    else:
        delta_pair[1]["manifest"]["oracle"] = True
    with pytest.raises(ValueError):
        report.paired_delta_metrics(delta_pair)


def test_appetite_agreement_preserves_all_case_denominator_and_invalid_warning():
    comparison = {"mode": "independent_base_repeat", "source_run": None, "by_split": {
        "test": {"n": 2, "both_valid": 1, "raw_output_agreement": 1.0,
                 "valid_advisory_agreement": .5, "recommendation_agreement": .5},
        "realistic": {"n": 0, "both_valid": 0, "raw_output_agreement": 1.0,
                      "valid_advisory_agreement": 1.0, "recommendation_agreement": 1.0}}}
    text = "\n".join(report.appetite_agreement_lines(comparison, title="Fixture"))
    assert "| test | 2 | 1 | 100.0% | 50.0% | 50.0% |" in text
    assert "| realistic | 0 | 0 | unavailable | unavailable | unavailable |" in text
    assert "Invalid outputs count as disagreements" in text
    assert "independently sampled appetite responses" in text
    comparison["mode"] = "frozen_for_tuned_comparison"
    text = "\n".join(report.appetite_agreement_lines(comparison, title="Fixture"))
    assert "confirms controlled row reuse" in text
    assert "not independently sampled stability" in text


def test_imported_appetite_costs_are_not_described_as_new_paid_calls(tmp_path, oracle_run):
    run = copy.deepcopy(oracle_run)
    run["manifest"].update(oracle=False, run="mixed", appetite_source={"run": "base"})
    text = report.costs_markdown([run], tmp_path, "3d")
    assert "Appetite samples are imported from `base`" in text
    assert "not new paid appetite calls or new latency measurements" in text
    assert "Incremental paid appetite calls for the import are zero" in text


def test_frozen_base_repeat_is_not_labelled_independent_appetite_stability(tmp_path, oracle_run):
    run = copy.deepcopy(oracle_run)
    comparison = {"mode": "frozen_base_repeat", "source_run": "base", "by_split": {}}
    repeat = {"appetite_comparison": comparison, "comparisons": {},
              "paths": [tmp_path / "base", tmp_path / "base-repeat"]}
    text = report.scorecard([run], None, "3d", tmp_path, repeat)
    assert "Frozen appetite control in the base repeat" in text
    assert "does not measure appetite sampling variation" in text
    assert "Independent appetite repeatability" not in text


def test_same_deployment_examples_are_sampling_diagnostics(tmp_path, oracle_run):
    before, after = copy.deepcopy(oracle_run), copy.deepcopy(oracle_run)
    after["manifest"]["run"] = "base-repeat"
    cases = report.checked_cases("3c", [before, after])
    text = report.examples_markdown([before, after], cases, tmp_path, "3c")
    assert "sampling diagnostics, not tuned wins or losses" in text
    assert "Repeat disagreements: before incorrect, after correct" in text
    assert "## Wins" not in text
    text = report.decision_markdown([before, after], {}, tmp_path, "3c")
    assert "current pair measures sampling variation" in text


def test_initial_baseline_cost_report_links_shared_lifetime_receipt(tmp_path, oracle_run):
    receipt = report.ROOT / "evidence/lab03c/cost-allocation.json"
    receipt.write_text("{}", encoding="utf-8")
    run = copy.deepcopy(oracle_run)
    run["manifest"]["run"] = "base"
    text = report.costs_markdown([run], tmp_path, "3d")
    assert "shared lifetime allocation receipt" in text
    assert "including provisioning, idle and deletion time" in text
    assert "four sequential live phases" in text
