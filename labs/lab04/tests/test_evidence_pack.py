"""Adversarial evidence-contract tests; all model results below are fixtures."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from labs.lab04.evidence_pack import build_pack, compare, estimate_cost, validate_receipt


def test_committed_pack_matches_current_frozen_data_prompt_and_grader():
    """Inspect the deliverable itself so temp-directory builds cannot hide drift."""
    from labs.lab04 import grader, run_cloud
    root = Path(__file__).resolve().parents[3]
    frozen = root / "data/packs/mai-code-repair/test.jsonl"
    rows = [json.loads(line) for line in frozen.read_text(encoding="utf-8").splitlines()]
    manifest = json.loads((root / "evidence/lab04/manifest.json").read_text(encoding="utf-8"))
    contract = manifest["expected_evaluation_contract"]
    assert contract == {
        "status": "expected configuration, not execution evidence",
        "base_model": run_cloud.MODEL,
        "base_version": run_cloud.VERSION,
        "dataset_sha256": hashlib.sha256(frozen.read_bytes()).hexdigest(),
        "prompt_sha256": hashlib.sha256(json.dumps([r["messages"] for r in rows],
            sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
        "grader_sha256": hashlib.sha256(Path(grader.__file__).read_bytes()).hexdigest(),
        "options": run_cloud.OPTIONS,
        "sample_count": len(rows),
    }, "Committed Lab 4 evidence is stale. Regenerate it with the current frozen data and grader."
    assert manifest["input_sha256"]["test.jsonl"] == contract["dataset_sha256"]
    for filename in ("scorecard.md", "scorecard.html"):
        assert contract["dataset_sha256"] in (root / "evidence/lab04" / filename).read_text(encoding="utf-8")


def _published_redactions(root):
    """A published copy lists each file whose private names it removed, with the file's SHA-256 before and after."""
    record = root / "PUBLISHED-COPY.json"
    if not record.is_file():
        return {}
    data = json.loads(record.read_text(encoding="utf-8"))
    return {item["path"]: (item["before_sha256"], item["published_sha256"]) for item in data.get("redacted", [])}


def _matches_recorded(root, path, expected, redactions):
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    # Only the documented redaction is accepted: the recorded hash is the file's hash before it, and these bytes are its result.
    return actual == expected or redactions.get(path.relative_to(root).as_posix()) == (expected, actual)


def test_committed_pack_receipts_and_artifacts_match_recorded_hashes():
    root = Path(__file__).resolve().parents[3]
    evidence = root / "evidence/lab04"
    manifest = json.loads((evidence / "manifest.json").read_text(encoding="utf-8"))
    redactions = _published_redactions(root)
    for reference, expected in manifest["input_sha256"].items():
        path = root / "data/packs/mai-code-repair/test.jsonl" if reference == "test.jsonl" else next(
            (parent / reference for parent in (evidence, root) if (parent / reference).is_file()), None)
        assert path is not None, reference
        assert _matches_recorded(root, path, expected, redactions), reference
    for reference, expected in manifest["artifacts_sha256"].items():
        assert _matches_recorded(root, evidence / reference, expected, redactions), reference


def test_committed_accounting_binds_preserved_terminal_status():
    root = Path(__file__).resolve().parents[3]
    evidence = root / "evidence/lab04/t75-retry1"
    status_hash = hashlib.sha256((evidence / "training-status.json").read_bytes()).hexdigest()
    assert status_hash == "982c01ac47f4f0b044f2c46f624dba5f785432595ff05df77f91e4f0239bc6bb"
    assert hashlib.sha256((evidence / "accounting.json").read_bytes()).hexdigest() == (
        "e78a4b95b249bb4c924ee7173d465c43d45c1c61fecd09a6a21f38c5a6a85a81")
    summary = json.loads((evidence / "accounting-summary.json").read_text(encoding="utf-8"))
    current = [row for row in summary["status_snapshots"] if row["file"] == "training-status.json"]
    assert len(current) == 1
    assert current[0]["sha256"] == status_hash
    serving = json.loads((evidence / "serving-accounting.json").read_text(encoding="utf-8"))
    assert serving["sources_sha256"]["evidence/lab04/t75-retry1/training-status.json"] == status_hash


def test_current_packaged_grader_has_matching_successful_remote_runtime_receipt():
    from labs.lab04.grader import python_grader
    root = Path(__file__).resolve().parents[3]
    data = root / "data/packs/mai-code-repair"
    revision = json.loads((data / "manifest.json").read_text(encoding="utf-8"))["version"]
    packaged = json.loads((data / "python_grader.json").read_text(encoding="utf-8"))
    assert packaged == python_grader(), "Packaged Python grader differs from current source."
    receipt_path = root / "evidence/lab04" / f"python-runtime-revision-{revision.replace('.', '-')}-grader-check.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))["response"]
    assert receipt["grader"] == packaged, "Remote validation covered an earlier grader source."
    checks = {check["operation"]: check for check in receipt["checks"]}
    assert len(checks) == len(receipt["checks"]) == 3
    assert set(checks) == {"validate", "run-reference", "run-buggy"}
    validated = checks["validate"]["response"]["grader"]
    # The service can add metadata such as image_tag; the submitted definition
    # and, in particular, every byte of source must be preserved.
    assert {key: validated[key] for key in packaged} == packaged
    for operation, reward in (("run-reference", 1.0), ("run-buggy", 0.0)):
        response = checks[operation]["response"]
        assert response["reward"] == reward
        errors = response["metadata"]["errors"]
        assert errors["python_grader_runtime_error"] is False
        assert not any(errors.values()), f"Remote {operation} had grader errors: {errors}"


def fixture(tmp_path):
    data = [{"id": f"test-{i:02}", "topic": f"topic-{i % 2}",
             "cohort": "synthetic" if i < 10 else "realistic",
             "buggy_code": "def repair(x): return x - 1", "reference_code": "def repair(x): return x + 1",
             "messages": [{"role": "user", "content": f"Repair fixture {i}"}]}
            for i in range(20)]
    path = tmp_path / "test.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in data), encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    base = {"fixture": True, "model": "MAI-Code-1.1-Flash", "version": "fixture-version",
            "deployment": "fixture-base", "at": "2026-12-10T00:00:00Z", "dataset_sha256": digest,
            "prompt_sha256": hashlib.sha256(json.dumps([r["messages"] for r in data], sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
            "grader_sha256": "b" * 64, "options": {"max_completion_tokens": 2048},
            "rows": [], "usage": {"prompt_tokens": 200, "completion_tokens": 100}}
    for i, row in enumerate(data):
        passed = i % 2
        base["rows"].append({"id": row["id"], "topic": row["topic"], "cohort": row["cohort"],
                             "output": row["reference_code"] if passed else row["buggy_code"],
                             "passed": 3 if passed else 0, "total": 3, "pass_at_1": bool(passed),
                             "reward": float(passed), "error": None,
                             "latency_seconds": i / 10, "prompt_tokens": 10, "completion_tokens": 5})
    tuned = deepcopy(base)
    tuned.update(model="fixture-fine-tuned", deployment="fixture-tuned", base_model=base["model"], base_version=base["version"])
    for row in tuned["rows"]:
        row.update(passed=3, pass_at_1=True, reward=1.0, output="def repair(x): return x + 1")
    for role, receipt in (("base", base), ("tuned", tuned)):
        (tmp_path / f"{role}.json").write_text(json.dumps(receipt), encoding="utf-8")
    return data, path, base, tuned


def test_paired_pack_covers_both_cohorts_and_real_hashes(tmp_path):
    _, path, _, _ = fixture(tmp_path)
    result = build_pack(tmp_path, path, n_resamples=300)
    assert result["status"] == "paired_evaluation"
    assert result["fixture"] is True
    assert result["cohorts"] == {"synthetic": 10, "realistic": 10}
    assert result["paired_comparisons"]["all"]["paired_interval"]["ci_low"] > 0
    assert result["examples"]["wins_shown"] == 5
    assert result["examples"]["other_cases_shown"] == 2
    assert not (tmp_path / "training.png").exists()
    assert result["training_telemetry"] is None
    assert "FIXTURE ONLY" in (tmp_path / "scorecard.html").read_text(encoding="utf-8")
    for filename, digest in result["artifacts_sha256"].items():
        assert hashlib.sha256((tmp_path / filename).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("field", ["prompt_sha256", "grader_sha256", "options", "base_model", "base_version"])
def test_incomparable_evaluations_rejected(tmp_path, field):
    _, path, _, tuned = fixture(tmp_path)
    tuned[field] = {"temperature": 1} if field == "options" else "c" * 64
    (tmp_path / "tuned.json").write_text(json.dumps(tuned), encoding="utf-8")
    with pytest.raises(ValueError, match="differ|same base|frozen messages"):
        build_pack(tmp_path, path, n_resamples=100)


@pytest.mark.parametrize("mutation", ["missing", "duplicate", "extra", "cohort", "usage", "pass", "nonfinite", "partial"])
def test_incomplete_or_invalid_rows_rejected(tmp_path, mutation):
    data, _, base, _ = fixture(tmp_path)
    if mutation == "missing":
        base["rows"].pop()
    elif mutation == "duplicate":
        base["rows"][-1] = deepcopy(base["rows"][0])
    elif mutation == "extra":
        base["rows"][-1]["id"] = "not-in-test"
    elif mutation == "cohort":
        base["rows"][0]["cohort"] = "realistic"
    elif mutation == "usage":
        base["usage"]["prompt_tokens"] = 1
    elif mutation == "pass":
        base["rows"][0]["pass_at_1"] = True
    elif mutation == "nonfinite":
        base["rows"][0]["latency_seconds"] = float("nan")
    else:
        base["complete"] = False
    with pytest.raises(ValueError):
        validate_receipt(base, data, base["dataset_sha256"])


def test_identical_scores_report_no_significant_difference(tmp_path):
    _, _, base, tuned = fixture(tmp_path)
    tuned["rows"] = deepcopy(base["rows"])
    result = compare(base, tuned, n_resamples=100)
    assert all(v["paired_interval"]["conclusion"] == "no significant difference" for v in result.values())
    assert all(v["mcnemar"]["p_value"] == 1 for v in result.values())


def test_missing_tuned_removes_stale_charts_and_never_invents_zero(tmp_path):
    _, path, _, _ = fixture(tmp_path)
    build_pack(tmp_path, path, n_resamples=100)
    (tmp_path / "tuned.json").unlink()
    result = build_pack(tmp_path, path, n_resamples=100)
    assert result["status"] == "incomplete"
    assert result["paired_comparisons"] is None
    assert not (tmp_path / "charts/topic_delta.png").exists()
    assert not (tmp_path / "charts/paired_transitions.png").exists()
    text = (tmp_path / "scorecard.md").read_text(encoding="utf-8")
    assert "No before/after improvement is claimed" in text
    assert "Unavailable" in text


def test_blocker_requires_actual_receipt(tmp_path):
    _, path, _, _ = fixture(tmp_path)
    (tmp_path / "tuned.json").unlink()
    blocker = {"reason": "Fixture rejection", "evidence": ["rejection.json"]}
    (tmp_path / "blocker.json").write_text(json.dumps(blocker), encoding="utf-8")
    with pytest.raises(ValueError, match="existing local"):
        build_pack(tmp_path, path)
    (tmp_path / "rejection.json").write_text('{"error":"fixture only"}', encoding="utf-8")
    result = build_pack(tmp_path, path)
    assert result["status"] == "blocked"
    assert result["blocker"] == blocker


def test_blocked_manifest_has_expected_contract_and_hashes_every_linked_receipt(tmp_path):
    data, path, _, _ = fixture(tmp_path)
    (tmp_path / "base.json").unlink()
    (tmp_path / "tuned.json").unlink()
    from labs.lab04 import grader, run_cloud
    (tmp_path / "nested").mkdir()
    references = ["rejection.json", "nested/admission.json"]
    for name in references:
        (tmp_path / name).write_text(json.dumps({"fixture_receipt": name}), encoding="utf-8")
    (tmp_path / "blocker.json").write_text(json.dumps({"reason": "Fixture serving rejection", "evidence": references}), encoding="utf-8")
    result = build_pack(tmp_path, path, n_resamples=100)
    contract = result["expected_evaluation_contract"]
    assert contract["status"] == "expected configuration, not execution evidence"
    assert contract["dataset_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert contract["prompt_sha256"] == hashlib.sha256(json.dumps([r["messages"] for r in data], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    assert contract["grader_sha256"] == hashlib.sha256(Path(grader.__file__).read_bytes()).hexdigest()
    assert contract["options"] == run_cloud.OPTIONS
    assert contract["sample_count"] == 20
    for name in references:
        assert result["input_sha256"][name] == hashlib.sha256((tmp_path / name).read_bytes()).hexdigest()
    assert result["status"] == "blocked"
    assert result["evaluations"] == {} and result["costs"] == {}
    assert result["paired_comparisons"] is None
    assert "Expected configuration is not execution evidence" in (tmp_path / "scorecard.md").read_text(encoding="utf-8")


def test_missing_rates_stay_unknown_and_cost_math_is_exact(tmp_path):
    _, path, _, _ = fixture(tmp_path)
    result = build_pack(tmp_path, path, n_resamples=100)
    assert result["costs"]["base"]["token_usd"] is None
    assert result["costs"]["base"]["per_1000_usd"] is None
    costs = estimate_cost(job_hours=3, job_hour_price=40, input_tokens=1_000_000,
                          output_tokens=1_000_000, input_per_million=.2, output_per_million=1.2,
                          hosting_hours=2, hosting_per_hour=.36)
    assert costs["total_usd"] == pytest.approx(122.12)
    costs = estimate_cost(job_hours=3, job_hour_price=None, input_tokens=1_000_000,
                          output_tokens=1_000_000, input_per_million=.2, output_per_million=1.2,
                          hosting_hours=2, hosting_per_hour=.36)
    assert costs["total_usd"] is None
    assert costs["known_subtotal_usd"] == pytest.approx(2.12)


def test_full_rate_card_keeps_training_date_and_unknown_base_rate(tmp_path):
    _, path, _, _ = fixture(tmp_path)
    card = {"currency": "USD", "prices": {"base": None},
            "training": {"developer_per_job_hour": 40, "as_of": "2026-12-10", "status": "planning; refresh UNVERIFIED"},
            "limitations": ["Not an invoice"]}
    (tmp_path / "prices.json").write_text(json.dumps(card), encoding="utf-8")
    result = build_pack(tmp_path, path, n_resamples=100)
    assert result["rate_card"] == card
    assert result["costs"]["base"]["per_1000_usd"] is None
    cost_text = (tmp_path / "cost_latency.md").read_text(encoding="utf-8")
    assert "2026-12-10" in cost_text and "planning; refresh UNVERIFIED" in cost_text


def test_training_curve_requires_real_telemetry_and_html_escapes_model_text(tmp_path):
    _, path, base, _ = fixture(tmp_path)
    base["model"] = '<script>alert("x")</script>'
    (tmp_path / "base.json").write_text(json.dumps(base), encoding="utf-8")
    (tmp_path / "tuned.json").unlink()
    (tmp_path / "fixture-service-result.csv").write_text("step,reward\n1,0.1\n2,0.3\n", encoding="utf-8")
    (tmp_path / "training-metrics.json").write_text(json.dumps({"job_id": "fixture-job", "source_receipt": "fixture-service-result.csv",
        "metric": "reward", "points": [{"step": 1, "value": .1}, {"step": 2, "value": .3}]}), encoding="utf-8")
    result = build_pack(tmp_path, path)
    assert result["training_telemetry"]["points"] == 2
    assert (tmp_path / "training.png").exists()
    assert '<script>alert' not in (tmp_path / "scorecard.html").read_text(encoding="utf-8")


def test_real_validation_path_regrades_saved_outputs_and_catches_forged_score(tmp_path):
    # Dummy data exercising the non-fixture validation path. Never published.
    data, path, base, tuned = fixture(tmp_path)
    from labs.lab04 import grader
    for item in data:
        item.update(function_name="repair", hidden_tests=[{"args": [0], "expected": 1}])
    path.write_text("".join(json.dumps(r) + "\n" for r in data), encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    for role, receipt in (("base", base), ("tuned", tuned)):
        receipt.update(fixture=False, dataset_sha256=digest,
                       grader_sha256=hashlib.sha256(Path(grader.__file__).read_bytes()).hexdigest())
        for row, item in zip(receipt["rows"], data, strict=True):
            row.update(grader.evaluate(row["output"], item))
        (tmp_path / f"{role}.json").write_text(json.dumps(receipt), encoding="utf-8")
    build_pack(tmp_path, path, n_resamples=100)
    # Keep counts, reward and usage internally consistent while falsifying
    # correctness. Only re-evaluation of the preserved candidate detects it.
    base["rows"][0].update(passed=1, pass_at_1=True, reward=1.0, error=None)
    (tmp_path / "base.json").write_text(json.dumps(base), encoding="utf-8")
    with pytest.raises(ValueError, match="regraded output"):
        build_pack(tmp_path, path, n_resamples=100)
