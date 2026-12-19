from copy import deepcopy
import hashlib
import json

import pytest

from fsi_ft.hillclimb import check_sealed_claim, evaluate_attempt, evaluate_baseline, run_sealed_final
from fsi_ft.ledger import ExperimentLedger, package_hash
from fsi_ft.splits import SPLIT_NAMES, build_contract, input_identity, freeze_evaluation_policy


@pytest.fixture
def attempt(tmp_path):
    paths = {}
    for split in SPLIT_NAMES:
        paths[split] = tmp_path / f"{split}.jsonl"
        paths[split].write_text("".join(json.dumps({"input": f"{split} case {i}"}) + "\n" for i in range(8)), encoding="utf-8")
    contract = build_contract(paths, {name: i for i, name in enumerate(SPLIT_NAMES)}, root=tmp_path,
                              provenance={"development_dataset_type": "synthetic", "sealed_final_dataset_type": "realistic"})
    ids = [input_identity({"input": f"development case {i}"}) for i in range(8)]
    package = {"model": "fixture", "version": "1", "prompt_hash": "a" * 64, "reasoning_setting": "low",
               "adapter_id": None, "job_id": None, "hyperparameters": {}, "grader_version": "v1"}
    def arm(value):
        return {"package": deepcopy(package), "metric": "accuracy", "split": "development",
                "split_sha256": contract["splits"]["development"]["sha256"],
                "observations": [{"case_id": c, "repeat_id": r, "score": value} for c in ids for r in range(2)]}
    config = {"attempt_id": "fixture-one", "split_contract": contract, "incumbent": arm(.25), "candidate": arm(.5),
              "fsi": {"incumbent_flag_recall": 1, "candidate_flag_recall": 1, "suppressed_flags": 0,
                      "incumbent_schema_validity": 1, "candidate_schema_validity": 1, "unhandled_errors": 0,
                      "content_safety_passed": True},
              "sla": {"cost_per_accepted_usd": .1,
                      "latency_p95_seconds": 2, "incumbent_latency_p95_seconds": 1}}
    config["candidate"]["package"]["prompt_hash"] = "b" * 64
    freeze_evaluation_policy(contract, root=tmp_path, output=tmp_path / "policy", policy={
        "metric": "accuracy", "minimum_gain": 0, "pass_threshold": 1, "agent": False,
        "fixture": True, "slice_cases": {"first": ids[:4], "second": ids[4:]}, "n_resamples": 1000,
        "sla": {"max_cost_per_accepted_usd": .1, "max_latency_p95_seconds": 2},
        "escalation_flags": {"applicable": True, "reason": "Fixture tests flags"}})
    config["evaluation_policy"] = str(tmp_path / "policy/evaluation-policy.json")
    evaluate_baseline({**config, "attempt_id": "baseline"}, tmp_path / "evidence", root=tmp_path)
    return tmp_path, config


def sealed_result(context):
    return {"metric": context["metric"], "n": context["n"], "base_score": .25, "chosen_score": .7,
            "paired_interval": {"difference": .45, "ci_low": .3, "ci_high": .6, "confidence": .95},
            "dataset_type": "realistic", "base_package_hash": package_hash(context["base_package"]),
            "chosen_package_hash": package_hash(context["chosen_package"]), "split_sha256": context["split_sha256"]}


def test_complete_offline_attempt_builds_all_evidence(attempt):
    root, config = attempt
    output = root / "evidence"
    answer = evaluate_attempt(config, output, root=root)
    assert answer["attempt"]["decision"] == "promote"
    assert answer["attempt"]["gates"]["G6"]["passed"] is None
    assert answer["attempt"]["gates"]["G7"]["passed"] is None
    assert len(ExperimentLedger(output).attempts()) == 2
    assert answer["attempt"]["dataset_type"] == "synthetic"
    assert all((output / name).is_file() for name in ("ledger.jsonl", "ledger.md", "hillclimb.png", "pareto.png", "gates.md"))
    assert not (output / ".sealed").exists()
    source = answer["attempt"]["measurement_source"]
    snapshot = (output / source["path"]).read_bytes()
    assert hashlib.sha256(snapshot).hexdigest() == source["sha256"]
    assert json.loads(snapshot)["candidate"] == config["candidate"]


def test_missing_hard_gate_evidence_records_hold_not_pass(attempt):
    root, config = attempt
    config.pop("fsi")
    config.pop("sla")
    answer = evaluate_attempt(config, root / "evidence", root=root)
    assert answer["attempt"]["decision"] == "hold"
    assert answer["attempt"]["gates"]["G4"]["status"] == "not_evaluated"


@pytest.mark.parametrize("field", ["model", "version", "prompt_hash", "grader_version"])
def test_unknown_package_identity_cannot_promote(attempt, field):
    root, config = attempt
    for arm in ("incumbent", "candidate"):
        config[arm]["package"][field] = None
    with pytest.raises(ValueError, match="explicit"):
        evaluate_attempt(config, root / "evidence", root=root)
    assert len(ExperimentLedger(root / "evidence").attempts()) == 1


def test_later_candidates_must_compare_with_current_incumbent(attempt):
    root, config = attempt
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    later = deepcopy(config)
    later["attempt_id"] = "fixture-two"
    later["candidate"]["package"]["prompt_hash"] = "c" * 64
    for row in later["candidate"]["observations"]:
        row["score"] = .4
    with pytest.raises(ValueError, match="latest promoted"):
        evaluate_attempt(later, output, root=root)
    later["incumbent"] = deepcopy(config["candidate"])
    for row in later["candidate"]["observations"]:
        row["score"] = .7
    later["sla"]["cost_per_accepted_usd"] = .08
    assert evaluate_attempt(later, output, root=root)["attempt"]["decision"] == "promote"


@pytest.mark.parametrize("change", ["gain", "slice", "sla", "metric"])
def test_policy_cannot_drift_between_attempts(attempt, change):
    root, config = attempt
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    config["attempt_id"] = "fixture-two"
    config["incumbent"] = deepcopy(config["candidate"])
    if change == "gain":
        config["minimum_gain"] = .01
    elif change == "slice":
        config["slice_cases"] = {"new": [row["case_id"] for row in config["incumbent"]["observations"]]}
    elif change == "sla":
        config["sla"]["max_cost_per_accepted_usd"] = 999
    else:
        config["incumbent"]["metric"] = config["candidate"]["metric"] = "new metric"
    with pytest.raises(ValueError, match="policy|primary metric"):
        evaluate_attempt(config, output, root=root)


def test_missing_contract_is_explicitly_blocked(attempt):
    root, config = attempt
    config["split_contract"] = "absent.json"
    with pytest.raises(ValueError, match="BLOCKED: incomplete"):
        evaluate_attempt(config, root / "evidence", root=root)


def test_old_measurements_cannot_change_silently(attempt):
    root, config = attempt
    output = root / "evidence"
    row = evaluate_attempt(config, output, root=root)["attempt"]
    (output / row["measurement_source"]["path"]).write_text("{}", encoding="utf-8")
    config["attempt_id"] = "next"
    with pytest.raises(ValueError, match="snapshot is missing or changed"):
        evaluate_attempt(config, output, root=root)


def test_checked_sealed_run_persists_start_before_callback_and_detects_later_mutation(attempt):
    root, config = attempt
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    def score(path, context):
        assert path.name == "sealed_final.jsonl"
        assert ExperimentLedger(output).read()[-1]["event"] == "final_test_started"
        assert context["base_package"] == config["incumbent"]["package"]
        return sealed_result(context)
    final = run_sealed_final(output, score, root=root)
    assert final["gate"]["passed"]
    with pytest.raises(ValueError, match="already"):
        run_sealed_final(output, score, root=root)
    (root / "sealed_final.jsonl").write_text('{"input":"changed"}\n', encoding="utf-8")
    assert check_sealed_claim(output, final["completion"]["started_event_id"], root=root)["passed"] is False


def test_checked_sealed_run_mutation_during_callback_consumes_without_claim(attempt):
    root, config = attempt
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    def mutate(path, context):
        path.write_text('{"input":"changed"}\n', encoding="utf-8")
        return sealed_result(context)
    with pytest.raises(ValueError, match="changed"):
        run_sealed_final(output, mutate, root=root)
    events = ExperimentLedger(output).read()
    assert events[-1]["event"] == "final_test_failed"
    assert not any(row["event"] == "final_test_completed" for row in events)


def test_sealed_final_needs_development_promotion(attempt):
    root, config = attempt
    config.pop("fsi")
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    with pytest.raises(ValueError, match="promoted"):
        run_sealed_final(output, lambda _: {}, root=root)


def test_invalid_callback_does_not_consume_final_set(attempt):
    root, config = attempt
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    with pytest.raises(ValueError, match="callable"):
        run_sealed_final(output, None, root=root)
    assert not (output / ".sealed").exists()


def test_concurrent_promotion_prevents_stale_selected_package_from_scoring(attempt, monkeypatch):
    from unittest.mock import Mock
    root, config = attempt
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    original = ExperimentLedger.run_final
    def concurrent(ledger, *args, **kwargs):
        row = ledger.attempts()[-1]
        reserved = {"event", "event_id", "sequence", "previous_hash", "event_hash",
                    "schema_version", "recorded_at_utc", "package_hash"}
        new = {key: value for key, value in row.items() if key not in reserved}
        new["attempt_id"] = "simultaneous-promotion"
        new["package"]["adapter_id"] = "new-winner"
        ledger.append(new)
        return original(ledger, *args, **kwargs)
    monkeypatch.setattr(ExperimentLedger, "run_final", concurrent)
    operation = Mock(return_value={"score": 1})
    with pytest.raises(ValueError, match="advanced since selection"):
        run_sealed_final(output, operation, root=root)
    operation.assert_not_called()
    assert not (output / ".sealed").exists()


def test_export_retains_measurements_and_cannot_start_sealed_run(attempt):
    from test_evidence import config_objects
    from fsi_ft.evidence import build_evidence
    from fsi_ft.ledger import SealedFinalError
    root, config = attempt
    source = root / "source"
    evaluate_baseline({**config, "attempt_id": "baseline"}, source, root=root)
    row = evaluate_attempt(config, source, root=root)["attempt"]
    evidence_config = config_objects()
    evidence_config["hillclimb_ledger"] = str(source)
    output = root / "export"
    manifest = build_evidence(evidence_config, output)
    relative = row["measurement_source"]["path"]
    assert (output / relative).read_bytes() == (source / relative).read_bytes()
    assert relative in manifest["artifacts_sha256"]
    with pytest.raises(SealedFinalError, match="snapshot"):
        ExperimentLedger(output).start_final(row["package"], row["split_hashes"])
    original = (source / "ledger.jsonl").read_bytes()
    with pytest.raises(ValueError, match="separate directory"):
        build_evidence(evidence_config, source)
    assert (source / "ledger.jsonl").read_bytes() == original
    assert not (source / "ledger-snapshot.json").exists()


@pytest.mark.parametrize("change", ["sealed", "hash", "case", "grader", "metric", "repeat"])
def test_changed_or_wrong_measurement_contract_cannot_record_attempt(attempt, change):
    root, config = attempt
    candidate = config["candidate"]
    if change == "sealed":
        candidate["split"] = "sealed_final"
    elif change == "hash":
        candidate["split_sha256"] = "f" * 64
    elif change == "case":
        candidate["observations"][0]["case_id"] = "invented"
    elif change == "grader":
        candidate["package"]["grader_version"] = "v2"
    elif change == "metric":
        candidate["metric"] = "other"
    else:
        candidate["observations"].pop()
    with pytest.raises(ValueError):
        evaluate_attempt(config, root / "evidence", root=root)
    assert len(ExperimentLedger(root / "evidence").attempts()) == 1


def test_evidence_pack_opt_in_roundtrip_and_idempotent_rebuild(tmp_path):
    from test_evidence import config_objects
    from fsi_ft.evidence import build_evidence
    config = config_objects()
    row = {"attempt_id": "historical", "package": {"model": "fixture", "version": "1", "prompt_hash": "a" * 64,
           "reasoning_setting": None, "adapter_id": None, "job_id": None, "hyperparameters": {}, "grader_version": None},
           "split_hashes": {name: None for name in SPLIT_NAMES}, "metrics": {"primary": {"name": "accuracy", "value": .6,
           "n": 12, "split": "development", "status": "measured", "interval": None}},
           "cost": {"per_accepted_item_usd": None}, "latency": {"p95_seconds": None}, "gates": {},
           "decision": "historical_only", "reason": "No V2 gates were measured"}
    config["hillclimb_attempts"] = [row]
    manifest = build_evidence(config, tmp_path)
    assert manifest["hillclimb"]["sealed_authority"] is False
    original = (tmp_path / "ledger.jsonl").read_bytes()
    build_evidence(config, tmp_path)
    assert (tmp_path / "ledger.jsonl").read_bytes() == original
    for name in manifest["hillclimb"]["artifacts"]:
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == manifest["artifacts_sha256"][name]
    row["reason"] = "Changed historical conclusion"
    before = {path.name: path.read_bytes() for path in tmp_path.iterdir() if path.is_file()}
    with pytest.raises(ValueError, match="attempt changed"):
        build_evidence(config, tmp_path)
    assert before == {path.name: path.read_bytes() for path in tmp_path.iterdir() if path.is_file()}


@pytest.mark.parametrize("change", ["n", "metric", "base_identity", "interval", "dataset_type"])
def test_invalid_sealed_comparison_consumes_without_publishing_a_claim(attempt, change):
    root, config = attempt
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    def score(path, context):
        result = sealed_result(context)
        if change == "n":
            result["n"] -= 1
        elif change == "metric":
            result["metric"] = "different"
        elif change == "base_identity":
            result["base_package_hash"] = "f" * 64
        elif change == "interval":
            result["paired_interval"]["difference"] = .9
        else:
            result["dataset_type"] = "synthetic"
        return result
    with pytest.raises(ValueError):
        run_sealed_final(output, score, root=root)
    events = ExperimentLedger(output).read()
    assert events[-1]["event"] == "final_test_failed"
    assert not any(row["event"] == "final_test_completed" for row in events)


def test_checked_sealed_result_preserves_unicode_and_prints_realistic_score(attempt):
    root, config = attempt
    output = root / "evidence"
    evaluate_attempt(config, output, root=root)
    def score(path, context):
        return {**sealed_result(context), "note": "first\u2028second\u2029third\u0085last"}
    final = run_sealed_final(output, score, root=root)
    assert final["gate"]["passed"]
    assert final["completion"]["result"]["note"] == "first\u2028second\u2029third\u0085last"
    report = (output / "gates.md").read_text(encoding="utf-8")
    assert "Sealed final" in report and "Synthetic development" in report


@pytest.mark.parametrize("key,value", [("adapter_id", "unapproved"), ("job_id", "new-job"), ("hyperparameters", {"epochs": 2})])
def test_prompt_label_cannot_bypass_pretraining_headroom(attempt, key, value):
    root, config = attempt
    config["candidate"]["package"][key] = value
    with pytest.raises(ValueError, match="guarded training rung"):
        evaluate_attempt(config, root / "evidence", root=root)
    assert len(ExperimentLedger(root / "evidence").attempts()) == 1
