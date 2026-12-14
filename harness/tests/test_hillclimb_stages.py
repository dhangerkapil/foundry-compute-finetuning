"""Independent offline checks of baseline, training and development ordering."""

from copy import deepcopy
import hashlib
import json
from unittest.mock import Mock

import pytest

from fsi_ft.hillclimb import evaluate_attempt, evaluate_baseline, run_training
from fsi_ft.ledger import ExperimentLedger
from fsi_ft.splits import SPLIT_NAMES, build_contract, freeze_evaluation_policy, input_identity


@pytest.fixture
def stage(tmp_path):
    def create(*, rft=False, base_score=.4, partial=False):
        paths = {}
        for split in SPLIT_NAMES:
            paths[split] = tmp_path / (split + ".jsonl")
            paths[split].write_text("".join(json.dumps({"input": f"{split} stage case {i}"}) + "\n"
                                           for i in range(20)), encoding="utf-8")
        contract = build_contract(paths, {split: 710 + i for i, split in enumerate(SPLIT_NAMES)},
                                  root=tmp_path, provenance={"development_dataset_type": "synthetic",
                                                            "sealed_final_dataset_type": "realistic"})
        if partial:
            contract["status"] = "incomplete"
            contract["missing_splits"] = ["sealed_final"]
            contract["splits"].pop("sealed_final")
            contract.pop("contract_sha256")
        case_ids = [input_identity({"input": f"development stage case {i}"}) for i in range(20)]
        policy = {"fixture": True, "metric": "exact_score", "quality_target": 1,
                  "minimum_gain": 0, "pass_threshold": 1, "agent": False,
                  "seed": 817, "n_resamples": 1000,
                  "slice_cases": {"short_packets": case_ids[:10], "long_packets": case_ids[10:]},
                  "escalation_flags": {"applicable": False, "reason": "This code fixture has no escalation flags"},
                  "sla": {"max_cost_per_accepted_usd": .2, "max_latency_p95_seconds": 3}}
        output = tmp_path / "climb"
        frozen = freeze_evaluation_policy(contract, root=tmp_path, output=output, policy=policy)
        package = {"model": "offline-stage-model", "version": "1", "prompt_hash": "a" * 64,
                   "reasoning_setting": "low", "adapter_id": None, "job_id": None,
                   "hyperparameters": {}, "grader_version": "exact-v1"}
        observations = [{"case_id": case_id, "repeat_id": repeat,
                         "score": (0 if index < 8 else 1) if rft else base_score}
                        for index, case_id in enumerate(case_ids) for repeat in range(3)]
        incumbent = {"package": package, "metric": "exact_score", "split": "development",
                     "split_sha256": contract["splits"]["development"]["sha256"],
                     "observations": observations}
        config = {"attempt_id": "baseline-r0", "split_contract": contract,
                  "evaluation_policy": "climb/evaluation-policy.json", "incumbent": incumbent, "rft": rft}
        return {"root": tmp_path, "output": output, "config": config, "policy": policy, "frozen": frozen}
    return create


def _candidate(stage, *, score=.65, rung="prompt", receipt=None, job_id=None):
    config = deepcopy(stage["config"])
    config["attempt_id"] = "candidate-r1"
    config["rung"] = rung
    config["candidate"] = deepcopy(config["incumbent"])
    config["candidate"]["package"].update(prompt_hash="b" * 64, job_id=job_id,
                                            adapter_id=None if rung == "prompt" else "offline-adapter")
    for observation in config["candidate"]["observations"]:
        observation["score"] = score
    if receipt is not None:
        config["training_receipt_id"] = receipt["event_id"]
    config["fsi"] = {"incumbent_schema_validity": 1, "candidate_schema_validity": 1,
                     "unhandled_errors": 0, "content_safety_passed": True}
    config["sla"] = {"cost_per_accepted_usd": .1, "latency_p95_seconds": 2,
                     "incumbent_latency_p95_seconds": 1}
    return config


def test_baseline_needs_no_candidate_and_accepts_missing_sealed_split(stage):
    state = stage(partial=True)
    assert "candidate" not in state["config"]
    row = evaluate_baseline(state["config"], state["output"], root=state["root"])
    assert row["kind"] == row["decision"] == "baseline"
    assert row["gates"]["G1"]["passed"] is True
    assert row["split_hashes"]["sealed_final"] is None
    assert row["dataset_type"] == "synthetic"
    assert row["configuration"]["policy"] == state["frozen"]
    reference = row["measurement_source"]
    snapshot = (state["output"] / reference["path"]).read_bytes()
    assert hashlib.sha256(snapshot).hexdigest() == reference["sha256"]
    assert "candidate" not in json.loads(snapshot)
    assert ExperimentLedger(state["output"]).read() == [row]


@pytest.mark.parametrize("headroom", ["missing", "failed"])
def test_training_refuses_missing_or_failing_headroom_before_callback(stage, headroom):
    state = stage(base_score=.95)
    if headroom == "failed":
        baseline = evaluate_baseline(state["config"], state["output"], root=state["root"])
        assert baseline["gates"]["G1"]["passed"] is False
    operation = Mock(return_value={"job_id": "offline-job"})
    before = ExperimentLedger(state["output"]).read()
    with pytest.raises(ValueError, match="baseline|passing G1"):
        run_training(state["output"], operation, attempt_id="train1", rung="sft",
                     execute=True, approve_billable=True, root=state["root"])
    operation.assert_not_called()
    assert ExperimentLedger(state["output"]).read() == before


@pytest.mark.parametrize(("execute", "approve_billable"), [(False, False), (True, False), (False, True)])
def test_training_requires_both_billable_flags_before_callback(stage, execute, approve_billable):
    state = stage()
    baseline = evaluate_baseline(state["config"], state["output"], root=state["root"])
    operation = Mock(return_value={"job_id": "offline-job"})
    with pytest.raises(ValueError, match="--execute --approve-billable"):
        run_training(state["output"], operation, attempt_id="train1", rung="sft",
                     execute=execute, approve_billable=approve_billable, root=state["root"])
    operation.assert_not_called()
    assert ExperimentLedger(state["output"]).read() == [baseline]


@pytest.mark.parametrize("rung", ["sft", "rft"])
def test_persisted_headroom_and_start_precede_callback_and_receipt_allows_attempt(stage, rung):
    state = stage(rft=rung == "rft")
    baseline = evaluate_baseline(state["config"], state["output"], root=state["root"])
    calls = []

    def operation():
        events = ExperimentLedger(state["output"]).read()
        assert len(events) == 2
        start = events[-1]
        assert start["decision"] == "training_started"
        assert start["headroom_event_id"] == baseline["event_id"]
        assert start["gates"]["G1"]["passed"] is True
        assert start["gates"]["G7"]["passed"] is True
        assert baseline["sequence"] < start["sequence"]
        calls.append(start["event_id"])
        return {"job_id": "offline-job"}

    receipt = run_training(state["output"], operation, attempt_id="train1", rung=rung,
                           execute=True, approve_billable=True, root=state["root"])
    assert calls == [receipt["training_start_event_id"]]
    assert receipt["training_job_id"] == "offline-job"
    config = _candidate(state, score=1 if rung == "rft" else .65, rung=rung,
                        receipt=receipt, job_id="offline-job")
    answer = evaluate_attempt(config, state["output"], root=state["root"])["attempt"]
    assert answer["decision"] == "promote"
    assert answer["configuration"]["training_receipt_id"] == receipt["event_id"]
    assert answer["gates"]["G1"] == baseline["gates"]["G1"]
    assert receipt["sequence"] < answer["sequence"]


@pytest.mark.parametrize("defect", ["missing", "wrong_event", "wrong_job"])
def test_training_candidate_requires_matching_guarded_job_receipt(stage, defect):
    state = stage()
    evaluate_baseline(state["config"], state["output"], root=state["root"])
    receipt = run_training(state["output"], lambda: {"job_id": "offline-job"},
                           attempt_id="train1", rung="sft", execute=True,
                           approve_billable=True, root=state["root"])
    config = _candidate(state, rung="sft", receipt=receipt, job_id="offline-job")
    if defect == "missing":
        config.pop("training_receipt_id")
    elif defect == "wrong_event":
        config["training_receipt_id"] = receipt["training_start_event_id"]
    else:
        config["candidate"]["package"]["job_id"] = "different-offline-job"
    before = ExperimentLedger(state["output"]).read()
    with pytest.raises(ValueError, match="prior guarded training receipt"):
        evaluate_attempt(config, state["output"], root=state["root"])
    assert ExperimentLedger(state["output"]).read() == before


def test_prompt_search_can_improve_after_training_headroom_fails(stage):
    state = stage(base_score=.95)
    baseline = evaluate_baseline(state["config"], state["output"], root=state["root"])
    assert baseline["gates"]["G1"]["passed"] is False
    answer = evaluate_attempt(_candidate(state, score=1), state["output"], root=state["root"])["attempt"]
    assert answer["gates"]["G1"]["passed"] is False
    assert answer["decision"] == "promote"
    assert answer["configuration"]["rung"] == "prompt"
    assert answer["configuration"]["training_receipt_id"] is None
    assert all(event.get("kind") != "training" for event in ExperimentLedger(state["output"]).read())


def test_replacing_policy_after_baseline_cannot_redefine_acceptance(stage):
    state = stage()
    baseline = evaluate_baseline(state["config"], state["output"], root=state["root"])
    changed = deepcopy(state["policy"])
    changed["minimum_gain"] = .01
    freeze_evaluation_policy(state["config"]["split_contract"], root=state["root"],
                             output=state["root"] / "other-policy", policy=changed)
    config = _candidate(state)
    config["evaluation_policy"] = "other-policy/evaluation-policy.json"
    with pytest.raises(ValueError, match="evaluation policy changed"):
        evaluate_attempt(config, state["output"], root=state["root"])
    assert ExperimentLedger(state["output"]).read() == [baseline]


def test_failed_training_callback_is_recorded_and_same_operation_cannot_repeat(stage):
    state = stage()
    evaluate_baseline(state["config"], state["output"], root=state["root"])
    operation = Mock(side_effect=RuntimeError("private-service-detail"))
    with pytest.raises(RuntimeError, match="private-service-detail"):
        run_training(state["output"], operation, attempt_id="train1", rung="sft",
                     execute=True, approve_billable=True, root=state["root"])
    events = ExperimentLedger(state["output"]).read()
    assert [event["decision"] for event in events] == ["baseline", "training_started", "training_failed"]
    assert events[-1]["error_type"] == "RuntimeError"
    assert "private-service-detail" not in (state["output"] / "ledger.jsonl").read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="already exists"):
        run_training(state["output"], operation, attempt_id="train1", rung="sft",
                     execute=True, approve_billable=True, root=state["root"])
    assert operation.call_count == 1
