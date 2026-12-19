"""Offline R1 full-call accounting and R0 trust-boundary regressions."""
from contextlib import contextmanager
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import shutil

import pytest

from fsi_ft.gates import gate1
from fsi_ft.hillclimb import _save_measurement
from fsi_ft.ledger import ExperimentLedger
from labs.hc4 import r0, r1_schedule as planner


def assessment():
    return {"r0_workers": 4, "provisioning_seconds": 1200, "cleanup_seconds": 90,
            "packs": {pack: {"eligible": True, "reason": "verified G1", "development_repeats": repeats,
                      "optimizer_counts": {"packet": 100}, "development_counts": {"packet": 300},
                      "timing": {"packet": {"planned_seconds_per_call": 10}}}
                      for pack, repeats in (("a-code", 3), ("a-extract", 2))}}


def test_accounts_for_every_call_including_both_dev_arms_and_fresh_g1():
    result = planner.build_schedule(assessment(), proposer_timeout_seconds=120,
                                   selected_packs=["a-code"], subset_reason="Measured full schedule does not fit")
    assert result["model_calls"] == 4 * 100 * 2 + 3 * 300 * 3
    assert result["proposer_calls"] == 1
    assert [stage["stage"] for stage in result["stages"]] == [
        "optimizer_incumbent", "proposer", "optimizer_p01", "optimizer_p02", "optimizer_p03",
        "development_incumbent", "development_selected_candidate", "fresh_training_admission_G1"]
    assert result["work_seconds"] == 8870
    assert result["total_seconds"] == 1380 + 1200 + 8870 * 1.25
    assert result["fits"] is True and result["execution_enabled"] is False
    assert result["omitted_eligible_packs"] == ["a-extract"]


def test_overflow_keeps_all_eligible_packs_and_never_extends_lifetime():
    result = planner.build_schedule(assessment(), proposer_timeout_seconds=120)
    assert result["status"] == "does_not_fit"
    assert result["selected_packs"] == ["a-code", "a-extract"]
    assert result["lifetime_minutes"] == 240 and result["slack_seconds"] < 0
    assert result["omitted_eligible_packs"] == []
    assert result["model_calls"] == 6100 and result["proposer_calls"] == 2


def test_explicit_execution_order_preserves_every_stage_and_call_budget():
    original = planner.build_schedule(assessment(), proposer_timeout_seconds=120)
    ordered = planner.build_schedule(assessment(), proposer_timeout_seconds=120,
                                     execution_order=["a-extract", "a-code"])
    assert ordered["selected_packs"] == ["a-extract", "a-code"]
    assert [row["pack"] for row in ordered["stages"]] == ["a-extract"] * 8 + ["a-code"] * 8
    assert sorted(ordered["stages"], key=lambda row: (row["pack"], row["stage"])) == sorted(
        original["stages"], key=lambda row: (row["pack"], row["stage"]))
    for key in ("model_calls", "proposer_calls", "work_seconds", "total_seconds", "lifetime_minutes"):
        assert ordered[key] == original[key]
    assert planner.build_schedule(assessment(), proposer_timeout_seconds=120,
                                  execution_order=None) == original


@pytest.mark.parametrize("order", [[], ["a-extract"], ["a-code", "a-code"], ["a-extract", "unknown"]])
def test_execution_order_cannot_omit_repeat_or_add_a_pack(order):
    with pytest.raises(ValueError, match="every selected pack exactly once"):
        planner.build_schedule(assessment(), proposer_timeout_seconds=120, execution_order=order)


def test_margin_boundary_is_inclusive_without_reducing_reserves():
    source = assessment()
    source["packs"].pop("a-extract")
    # Solve a positive call duration that makes the fixed 240-minute lifetime exact.
    source["packs"]["a-code"]["timing"]["packet"]["planned_seconds_per_call"] = ((14400 - 2580) / 1.25 - 120) / 875
    result = planner.build_schedule(source, proposer_timeout_seconds=120)
    assert result["total_seconds"] == pytest.approx(14400)
    assert result["fits"] is True
    source["packs"]["a-code"]["timing"]["packet"]["planned_seconds_per_call"] += .001
    assert planner.build_schedule(source, proposer_timeout_seconds=120)["fits"] is False


@pytest.mark.parametrize("options", [{"lifetime_minutes": 241}, {"workers": 5}, {"optimizer_repeats": 0},
    {"provisioning_reserve_seconds": 1379}, {"cleanup_reserve_seconds": 1199},
    {"proposer_timeout_seconds": float("nan")}, {"proposer_timeout_seconds": 0},
    {"selected_packs": ["a-code"]}, {"selected_packs": ["a-code", "a-code"]},
    {"selected_packs": ["unknown"]}])
def test_invalid_or_unjustified_schedule_is_refused(options):
    with pytest.raises(ValueError):
        planner.build_schedule(assessment(), **{"proposer_timeout_seconds": 120, **options})


def test_failed_headroom_is_ineligible_even_when_explicitly_requested():
    source = assessment()
    source["packs"]["a-code"].update(eligible=False, reason="No measured headroom")
    with pytest.raises(ValueError, match="verified passing"):
        planner.build_schedule(source, proposer_timeout_seconds=120, selected_packs=["a-code"])
    result = planner.build_schedule(source, proposer_timeout_seconds=120)
    assert result["selected_packs"] == ["a-extract"]
    assert result["ineligible_packs"] == {"a-code": "No measured headroom"}


def test_explicit_empty_subset_does_not_mislabel_verified_eligible_packs():
    result = planner.build_schedule(assessment(), proposer_timeout_seconds=120,
                                   selected_packs=[], subset_reason="Prospectively defer all eligible packs")
    assert result["status"] == "no_selected_packs"
    assert result["eligible_packs"] == ["a-code", "a-extract"]
    assert result["selected_packs"] == [] and result["fits"] is False
    assert result["model_calls"] == result["proposer_calls"] == 0
    assert result["execution_enabled"] is False


def test_observed_longer_provisioning_and_cleanup_cannot_be_underreserved():
    source = assessment()
    source.update(provisioning_seconds=1800, cleanup_seconds=1500)
    with pytest.raises(ValueError, match="measured R0 durations"):
        planner.build_schedule(source, proposer_timeout_seconds=120)
    result = planner.build_schedule(source, proposer_timeout_seconds=120,
        provisioning_reserve_seconds=1800, cleanup_reserve_seconds=1500, proposer_provisioning_seconds=60)
    assert result["total_seconds"] == result["work_with_margin_seconds"] + 3360


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


@contextmanager
def changed(path, mutate):
    original = path.read_bytes()
    value = json.loads(original)
    mutate(value)
    write(path, value)
    try:
        yield
    finally:
        path.write_bytes(original)


@pytest.fixture(scope="module")
def evidence(tmp_path_factory):
    root = tmp_path_factory.mktemp("r1-schedule-repo")
    sources = set(r0.SOURCES) | {"labs/hc4/r1_schedule.py", "labs/hc4/prompt_search.py", "harness/fsi_ft/stats.py"}
    files = sources | {"data/lab00/hillclimb/contract-status.json", "data/lab00/hillclimb/optimizer.jsonl",
                       "data/lab00/test.jsonl", "data/lab00/prompt.txt", "data/lab00/labels.json"}
    for relative in files:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(r0.ROOT / relative, path)
    pack, folder = "banking77", root / "outputs/calibration"
    records = r0.load_records(pack, root=root)
    optimizer = r0.load_records(pack, split="optimizer", root=root)
    contract = json.loads((root / r0.contract_path(pack)).read_text(encoding="utf-8"))
    digest = r0.canonical_hash(contract)
    prompt = r0.canonical_hash(sorted({m["content"] for record in records for m in record["messages"] if m["role"] == "system"}))
    policy = {"quality_target": 1, "pass_threshold": 1, "seed": 42, "n_resamples": 1000}
    policy["policy_sha256"] = r0.canonical_hash(policy)
    package = {"model": "gpt-oss-120b", "version": "7", "prompt_hash": prompt, "reasoning_setting": "low",
               "adapter_id": None, "job_id": None, "hyperparameters": r0.SETTINGS,
               "grader_version": r0.sha(root / "labs/hc4/r0.py")}
    serving_plan = r0.managed.ServingPlan.from_dict({"target": "fsi-hc4-schedule-fixture", "base_model": r0.BASE,
        "template": r0.TEMPLATE, "adapters": [], "owner_task": "T90", "lifetime_minutes": 240,
        "max_usd": 64, "usd_per_gpu_hour": 7.91, "reasoning": {"fsi-hc4-schedule-fixture": "low"}})
    plan = serving_plan.to_dict()
    write(folder / "serving-plan.json", plan)
    write(folder / "target-create-request.json", serving_plan.target_body())
    template_body = {"version": "5", "lora": {"enabled": True},
                     "acceleratorMaps": [{"acceleratorType": "H100_80GB", "numberOfAcceleratorsPerModelInstance": 2}],
                     "environmentVariables": {"AZ_VLLM_ENABLE_LORA": "true"}}
    def template_observation(at):
        def get(url):
            if "/discovery?" in url:
                return 200, {"primaryRegion": "eastus2", "subscriptionId": "00000000-0000-0000-0000-000000000000",
                             "resourceGroup": "fixture"}
            return 200, template_body
        value = r0.template_identity.resolve_label(get, location="eastus2", template_uri=r0.TEMPLATE, expected_version="5")
        value["checked_at"] = at
        value["receipt_sha256"] = r0.canonical_hash({k: v for k, v in value.items() if k != "receipt_sha256"})
        return value
    frozen = template_observation("2029-12-31T00:00:00+00:00")
    write(folder / "template-observation.json", frozen)
    spec = {"contract": r0.contract_path(pack), "contract_sha256": digest,
            "contract_file_sha256": r0.sha(root / r0.contract_path(pack)), "n": len(records), "repeats": 2,
            "records_sha256": r0.canonical_hash(records), "optimizer_records_sha256": r0.canonical_hash(optimizer),
            "policy_sha256": policy["policy_sha256"], "prompt_hash": prompt}
    reg = {"task": "T90", "stage": "calibration-R0-development-only", "request_settings": r0.SETTINGS,
           "workers": 4, "source_sha256": {path: r0.sha(root / path) for path in r0.SOURCES},
           "plan_sha256": r0.sha(folder / "serving-plan.json"), "packs": {pack: spec},
           "create_request": {"file": "target-create-request.json", "file_sha256": r0.sha(folder / "target-create-request.json"),
                              "body_sha256": r0.canonical_hash(serving_plan.target_body())},
           "template_identity": {"template_uri": r0.TEMPLATE, "expected_version": "5", "observation_file": "template-observation.json",
               "observation_sha256": r0.sha(folder / "template-observation.json"), "properties_sha256": frozen["properties_sha256"],
               "server_enforced_pin": False, "limitation": r0.template_identity.LIMITATION}}
    write(folder / "registration.json", reg)
    write(folder / "capture-claim.json", {"at": "2029-12-31T23:59:58+00:00", "registration_sha256": r0.sha(folder / "registration.json")})
    before = template_observation("2029-12-31T23:59:59+00:00")
    after = template_observation("2030-01-01T00:23:01+00:00")
    for phase, value in (("preflight", before), ("postflight", after)):
        write(folder / f"template-{phase}.json", value)
        write(folder / f"template-{phase}-raw.json", {"status": 200, "body": template_body, "checked_at": value["checked_at"]})
        write(folder / f"template-{phase}-evidence.json", {"observation_sha256": r0.sha(folder / f"template-{phase}.json"),
            "raw_registry_sha256": r0.sha(folder / f"template-{phase}-raw.json"), "properties_sha256": value["properties_sha256"]})
    write(folder / "target-ready-raw.json", {"properties": {"model": r0.BASE, "deploymentTemplate": r0.TEMPLATE}})
    write(folder / "template-postflight-comparison.json", r0.template_identity.compare(before, after, served_template=r0.TEMPLATE))
    zero = datetime(2030, 1, 1, tzinfo=UTC)
    life = {"target": plan["target"], "status": "deleted", "create_requested_at": zero.isoformat(),
            "target_ready_at": (zero + timedelta(minutes=23)).isoformat(),
            "teardown": {"started_at": (zero + timedelta(minutes=54)).isoformat(),
                         "target": {"confirmed_absent_at": (zero + timedelta(minutes=55)).isoformat()}}}
    write(folder / "lifecycle.json", life)
    observations, first = [], None
    for index, record in enumerate(records):
        for repeat in (1, 2):
            binding = {"case_id": record["case_id"], "repeat_id": str(repeat), "record_sha256": record["binding_sha256"],
                       "model_requested": plan["target"], "settings": r0.SETTINGS}
            output = record["gold"] if index % 3 else "wrong_label"
            start = zero + timedelta(minutes=23, seconds=(index * 2 + repeat - 1) // 4 * 12)
            row = {**binding, **r0.grade(output, record, pack), "output": output, "error": None,
                   "response_diagnostics": {"finish_reason": "stop"}, "latency_seconds": 10,
                   "started_at": start.isoformat(), "finished_at": (start + timedelta(seconds=12)).isoformat()}
            row["row_sha256"] = r0.canonical_hash(row)
            path = folder / pack / "captures" / f"{record['case_id']}-{repeat}.json"
            write(path, row)
            write(path.with_name(path.stem + ".intent.json"), {"binding": binding})
            first = first or path
            observations.append({k: row[k] for k in ("case_id", "repeat_id", "score")})
    groups = r0.profile_groups(records)
    write(folder / "throughput-plan.json", {"workers": 4, "profiles": {pack: {"families": {
        family: {"case_ids": [row["case_id"] for row in cases], "sample_count": len(cases),
                 "observed_model_seconds": len(cases) * 10, "observed_overhead_seconds": len(cases) * 2}
        for family, cases in groups.items()}}}})
    write(folder / pack / "r0-summary.json", {"observations": 600, "n_cases": 300})
    write(folder / pack / "evaluation-policy.json", policy)
    config = {"policy": policy, "split_contract_sha256": digest, "incumbent_package": package, "rft": False}
    snapshot = {"split_contract": contract, "configuration": config, "incumbent": {"package": package,
                "metric": "accuracy", "split": "development", "split_sha256": contract["splits"]["development"]["sha256"],
                "observations": observations}}
    g1 = gate1(observations, **{k: policy[k] for k in ("quality_target", "pass_threshold", "seed", "n_resamples")})
    ExperimentLedger(folder / pack).append({"attempt_id": "R0", "kind": "baseline", "package": package,
        "configuration": config, "split_hashes": {k: contract["splits"].get(k, {}).get("sha256") for k in (
            "train", "optimizer", "validation", "development", "sealed_final")}, "metrics": {}, "cost": {}, "latency": {},
        "gates": {"G1": g1}, "decision": "baseline", "reason": "Offline test",
        "measurement_source": _save_measurement(snapshot, folder / pack)})
    return root, folder, first


@pytest.fixture(autouse=True)
def only_fixture_pack(monkeypatch):
    monkeypatch.setattr(r0, "PACKS", ("banking77",))


def test_complete_r0_assessment_and_frozen_schedule_without_other_split_reads(evidence, monkeypatch, tmp_path):
    root, folder, _ = evidence
    original = Path.open
    def guarded(path, *args, **kwargs):
        text = path.as_posix()
        assert not any(word in text for word in ("/sealed-v2/", "/sealed-v3/", "/train.jsonl", "/validation.jsonl"))
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", guarded)
    result = planner.prepare(folder, root / "outputs/schedule", root=root, proposer_timeout_seconds=120)
    assert result["assessment"]["packs"]["banking77"]["G1"]["passed"] is True
    assert all(value["planned_seconds_per_call"] == 12 for value in result["assessment"]["packs"]["banking77"]["timing"].values())
    assert result["schedule"]["model_calls"] == 4 * 154 * 2 + 3 * 300 * 2
    assert planner.verify(root / "outputs/schedule/r1-schedule.json", root=root) == result


@pytest.mark.parametrize("defect", ["score", "row_hash", "latency", "time", "identity"])
def test_untrustworthy_complete_capture_cannot_plan(evidence, defect):
    root, folder, first = evidence
    def mutate(row):
        if defect == "score": row["score"] = 1 - row["score"]
        elif defect == "row_hash": row["row_sha256"] = "0" * 64
        elif defect == "latency": row["latency_seconds"] = -1
        elif defect == "time": row["finished_at"] = row["started_at"]
        else: row["repeat_id"] = "foreign"
        if defect != "row_hash": row["row_sha256"] = r0.canonical_hash({k: v for k, v in row.items() if k != "row_sha256"})
    with changed(first, mutate), pytest.raises(ValueError):
        planner.assess_r0(folder, root=root)


def test_incomplete_capture_never_silently_drops_its_pack(evidence):
    root, folder, first = evidence
    raw = first.read_bytes()
    first.unlink()
    try:
        with pytest.raises(FileNotFoundError):
            planner.assess_r0(folder, root=root)
    finally:
        first.write_bytes(raw)


def test_r0_cleanup_is_required_before_any_schedule(evidence):
    root, folder, _ = evidence
    with changed(folder / "lifecycle.json", lambda value: value.update(status="ready")), pytest.raises(ValueError, match="cleanup"):
        planner.assess_r0(folder, root=root)


def test_profile_overhead_requires_the_actual_first_repeat_cases(evidence):
    root, folder, _ = evidence
    def mutate(value):
        family = next(iter(value["profiles"]["banking77"]["families"].values()))
        family["observed_model_seconds"] += 1
    with changed(folder / "throughput-plan.json", mutate), pytest.raises(ValueError, match="first-repeat"):
        planner.assess_r0(folder, root=root)


def test_frozen_schedule_detects_later_evidence_changes(evidence):
    root, folder, first = evidence
    path = root / "outputs/another-schedule"
    planner.prepare(folder, path, root=root, proposer_timeout_seconds=120)
    with changed(first, lambda row: row.update(output="changed")), pytest.raises(ValueError, match="binding changed"):
        planner.verify(path / "r1-schedule.json", root=root)


@pytest.mark.parametrize("artifact", ["claim", "request", "preflight", "postflight", "comparison", "raw_registry", "raw_target"])
def test_r0_capture_and_template_controls_cannot_be_omitted_or_changed(evidence, artifact):
    root, folder, _ = evidence
    names = {"claim": "capture-claim.json", "request": "target-create-request.json", "preflight": "template-preflight.json",
             "postflight": "template-postflight.json", "comparison": "template-postflight-comparison.json",
             "raw_registry": "template-postflight-raw.json", "raw_target": "target-ready-raw.json"}
    def mutate(value):
        if artifact == "claim": value["registration_sha256"] = "0" * 64
        elif artifact == "request": value["properties"]["model"] = "different-model"
        elif artifact in {"preflight", "postflight"}: value["properties_sha256"] = "0" * 64
        elif artifact == "comparison": value["target_applied_version"] = "5"
        elif artifact == "raw_registry": value["body"]["environmentVariables"]["AZ_VLLM_ENABLE_LORA"] = "false"
        else: value["properties"]["model"] = "different-model"
    with changed(folder / names[artifact], mutate), pytest.raises(ValueError):
        planner.assess_r0(folder, root=root)
