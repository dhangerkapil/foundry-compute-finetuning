"""Offline full R1 schedule, using complete R0 evidence; never creates a target.

Only optimizer/development data are read. A fitting schedule remains execution
disabled: a live runner must enforce its deadline, identity checks and cleanup.
No failed pack is silently dropped and no deadline is extended to make it fit.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
import json
import math
from pathlib import Path

from labs.hc4 import r0, prompt_search
from fsi_ft.gates import gate1
from fsi_ft.hillclimb import _measurement
from fsi_ft.ledger import ExperimentLedger


MARGIN = 1.25
MAX_LIFETIME_MINUTES = 240


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def _number(value, name, *, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError(name + " must be finite and " + ("positive" if positive else "nonnegative"))
    return value


def _time(value):
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError("Evidence timestamps require timezones")
    return result


def _duration(start, end):
    return _number((_time(end) - _time(start)).total_seconds(), "observed duration", positive=True)


def _reference(path, root, bindings):
    path = Path(path).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Evidence reference left the repository")
    bindings[path.relative_to(root).as_posix()] = r0.sha(path)


def _verify_capture_controls(calibration, reg, plan, root, bindings):
    """Require the accepted R0 claim, exact request and observed template checks."""
    registered_plan = r0.managed.ServingPlan.from_dict(plan)
    r0.bound_create_request(calibration, reg, registered_plan)
    frozen = r0.bound_template_observation(calibration, reg, required=True)
    claim = _read(calibration / "capture-claim.json")
    if claim.get("registration_sha256") != r0.sha(calibration / "registration.json"):
        raise ValueError("R0 capture claim names a different registration")
    observations = {}
    names = ["capture-claim.json", "target-create-request.json", "template-observation.json", "target-ready-raw.json",
             "template-postflight-comparison.json"]
    for phase in ("preflight", "postflight"):
        observation_name, raw_name, links_name = (f"template-{phase}{suffix}.json" for suffix in ("", "-raw", "-evidence"))
        current = r0.validate_template_observation(_read(calibration / observation_name))
        r0.template_identity.compare(frozen, current, served_template=r0.TEMPLATE)
        raw = _read(calibration / raw_name)
        if raw.get("status") != 200 or not isinstance(raw.get("body"), dict):
            raise ValueError("R0 registry raw response is missing or unsuccessful")
        properties = raw["body"].get("properties", raw["body"])
        if not isinstance(properties, dict) or str(properties.get("version")) != current["resolved_version"]:
            raise ValueError("Raw registry version differs from its safe observation")
        stable = {key: value for key, value in properties.items() if key not in r0.template_identity.AUDIT_FIELDS}
        stable["version"] = current["resolved_version"]
        if r0.canonical_hash(stable) != current["properties_sha256"]:
            raise ValueError("Raw registry properties differ from their safe observation")
        expected_links = {"observation_sha256": r0.sha(calibration / observation_name),
                          "raw_registry_sha256": r0.sha(calibration / raw_name),
                          "properties_sha256": current["properties_sha256"]}
        if _read(calibration / links_name) != expected_links:
            raise ValueError("R0 template evidence links changed")
        observations[phase] = current
        names += [observation_name, raw_name, links_name]
    target = _read(calibration / "target-ready-raw.json")
    if (target.get("properties") or {}).get("model") != plan["base_model"]:
        raise ValueError("Raw R0 target names another model")
    comparison = r0.template_identity.compare(observations["preflight"], observations["postflight"],
        served_template=(target.get("properties") or {}).get("deploymentTemplate"))
    if _read(calibration / "template-postflight-comparison.json") != comparison:
        raise ValueError("R0 template comparison cannot be reproduced")
    if _time(claim["at"]) > _time(observations["preflight"]["checked_at"]):
        raise ValueError("R0 claim must precede its live template checks")
    for name in names:
        _reference(calibration / name, root, bindings)
    return observations


def _assess_pack(calibration, pack, reg, plan, throughput, lifetime, root, bindings):
    spec = reg["packs"][pack]
    contract_path = root / r0.contract_path(pack)
    contract = _read(contract_path)
    digest = r0.canonical_hash({k: v for k, v in contract.items() if k != "contract_sha256"})
    if (spec["contract"] != r0.contract_path(pack) or spec["contract_file_sha256"] != r0.sha(contract_path)
            or spec["contract_sha256"] != digest or contract.get("contract_sha256", digest) != digest):
        raise ValueError("R0 contract changed")
    _reference(contract_path, root, bindings)
    data = {split: r0.load_records(pack, split=split, root=root) for split in ("development", "optimizer")}
    repeats = 3 if pack.endswith("code") else 2
    if (spec["n"] != len(data["development"]) or spec["repeats"] != repeats
            or spec["records_sha256"] != r0.canonical_hash(data["development"])
            or spec["optimizer_records_sha256"] != r0.canonical_hash(data["optimizer"])):
        raise ValueError("Complete R0 data/repeat binding is required")
    for split, records in data.items():
        path = root / contract["splits"][split]["path"]
        _reference(path, root, bindings)
        if pack != "banking77":
            metadata = path.with_suffix(".meta.jsonl")
            relative = metadata.relative_to(root).as_posix()
            if r0.sha(metadata) != contract["source_sha256"].get(relative):
                raise ValueError("Bound native metadata changed")
            _reference(metadata, root, bindings)
        for record in records:
            _reference(root / record["schema_path"], root, bindings)
    if pack == "banking77":
        _reference(root / "data/lab00/prompt.txt", root, bindings)
    directory = calibration / pack
    rows, families, invalid = [], defaultdict(list), 0
    for record in data["development"]:
        for repeat in range(1, repeats + 1):
            key = f"{record['case_id']}-{repeat}"
            path = directory / "captures" / (key + ".json")
            intent_path = path.with_name(key + ".intent.json")
            row, intent = _read(path), _read(intent_path)
            binding = {"case_id": record["case_id"], "repeat_id": str(repeat),
                       "record_sha256": record["binding_sha256"], "model_requested": plan["target"], "settings": r0.SETTINGS}
            if (intent.get("binding") != binding or any(row.get(k) != v for k, v in binding.items())
                    or row.get("row_sha256") != r0.canonical_hash({k: v for k, v in row.items() if k != "row_sha256"})):
                raise ValueError("R0 capture or intent integrity changed")
            _reference(path, root, bindings)
            _reference(intent_path, root, bindings)
            usable = (row.get("error") is None and isinstance(row.get("output"), str) and bool(row["output"].strip())
                      and (row.get("response_diagnostics") or {}).get("finish_reason") == "stop")
            if usable and any(row.get(k) != v for k, v in r0.grade(row["output"], record, pack).items()):
                raise ValueError("R0 capture cannot be independently regraded")
            invalid += not usable
            rows.append(row)
            families[record["subtask"]].append(row)
    summary_path = directory / "r0-summary.json"
    summary = _read(summary_path)
    _reference(summary_path, root, bindings)
    if summary.get("observations") != len(rows) or summary.get("n_cases") != len(data["development"]):
        raise ValueError("R0 summary does not describe complete observations")
    if invalid:
        if not str(summary.get("admission", "")).startswith("blocked:"):
            raise ValueError("Operationally invalid R0 lacks its blocked disposition")
        return {"eligible": False, "reason": "operationally invalid R0", "invalid_observations": invalid}

    ledger = ExperimentLedger(directory)
    events = ledger.read()
    _reference(ledger.path, root, bindings)
    if any(event["event"] != "attempt" or event.get("decision") == "promote" for event in events):
        raise ValueError("Planner requires unchanged R0 headroom, before promotion or final scoring")
    heads = [event for event in events if event.get("kind") == "baseline" and not event["configuration"].get("rft", False)]
    if not heads:
        raise ValueError("Complete R0 needs its recorded SFT G1 disposition")
    head = heads[-1]
    snapshot = _measurement(head, directory)
    _reference(directory / head["measurement_source"]["path"], root, bindings)
    policy_path = directory / "evaluation-policy.json"
    policy = _read(policy_path)
    _reference(policy_path, root, bindings)
    if (policy != head["configuration"]["policy"] or policy["policy_sha256"] != spec["policy_sha256"]
            or policy["policy_sha256"] != r0.canonical_hash({k: v for k, v in policy.items() if k != "policy_sha256"})
            or snapshot["configuration"] != head["configuration"] or snapshot["split_contract"] != contract
            or head["configuration"]["split_contract_sha256"] != digest):
        raise ValueError("G1 policy or measurement contract changed")
    package = {"model": "gpt-oss-120b", "version": "7", "prompt_hash": spec["prompt_hash"],
               "reasoning_setting": "low", "adapter_id": None, "job_id": None,
               "hyperparameters": r0.SETTINGS, "grader_version": reg["source_sha256"]["labs/hc4/r0.py"]}
    arm = snapshot["incumbent"]
    if (head["package"] != package or arm["package"] != package or arm["metric"] != r0.metric(pack)
            or arm["split"] != "development" or arm["split_sha256"] != contract["splits"]["development"]["sha256"]):
        raise ValueError("G1 does not name the frozen R0 package")
    observations = [{k: row[k] for k in ("case_id", "repeat_id", "score")} for row in rows]
    ordered = lambda values: sorted(values, key=lambda row: (row["case_id"], row["repeat_id"]))
    if ordered(observations) != ordered(arm["observations"]):
        raise ValueError("G1 measurements differ from complete raw captures")
    reproduced = gate1(observations, **{key: policy[key] for key in ("quality_target", "pass_threshold", "seed", "n_resamples")})
    if reproduced != head["gates"]["G1"]:
        raise ValueError("Recorded R0 G1 cannot be reproduced")
    report = {"eligible": reproduced["passed"], "reason": reproduced["reason"], "G1": reproduced,
              "headroom_event_id": head["event_id"], "headroom_event_hash": head["event_hash"],
              "development_repeats": repeats, "development_counts": dict(Counter(r["subtask"] for r in data["development"])),
              "optimizer_counts": dict(Counter(r["subtask"] for r in data["optimizer"])), "timing": {}}
    profile = throughput["profiles"][pack]["families"]
    expected_profile = r0.profile_groups(data["development"])
    if set(profile) != set(families) or not set(report["optimizer_counts"]) <= set(families):
        raise ValueError("Every optimizer family needs complete corresponding R0 timing")
    for family, measured in families.items():
        latencies, elapsed = [], []
        for row in measured:
            latency = _number(row.get("latency_seconds"), "R0 latency", positive=True)
            duration = _duration(row["started_at"], row["finished_at"])
            if (_time(row["started_at"]) < _time(lifetime["target_ready_at"])
                    or _time(row["finished_at"]) > _time(lifetime["confirmed_absent_at"])
                    or latency > duration + 1):
                raise ValueError("R0 timing lies outside its observed capture lifetime")
            latencies.append(latency)
            elapsed.append(duration)
        sample = profile[family]
        ids = [record["case_id"] for record in expected_profile[family]]
        samples = [row for row in measured if row["case_id"] in ids and row["repeat_id"] == "1"]
        if (sample["case_ids"] != ids or sample["sample_count"] != len(samples)
                or not math.isclose(sample["observed_model_seconds"], math.fsum(r["latency_seconds"] for r in samples), abs_tol=1e-8)):
            raise ValueError("Profile timing is not bound to actual first-repeat captures")
        overhead = _number(sample["observed_overhead_seconds"], "profile overhead") / len(samples)
        model_mean = math.fsum(latencies) / len(measured)
        row_mean = math.fsum(elapsed) / len(measured)
        report["timing"][family] = {"observations": len(measured), "model_mean_seconds": model_mean,
            "row_elapsed_mean_seconds": row_mean, "profile_overhead_mean_seconds": overhead,
            "planned_seconds_per_call": max(row_mean, model_mean + overhead)}
    return report


def assess_r0(calibration, *, root=r0.ROOT):
    """Independently bind complete R0 evidence, including its confirmed cleanup."""
    root, calibration = Path(root).resolve(), Path(calibration).resolve()
    if not calibration.is_relative_to(root / "outputs"):
        raise ValueError("R0 evidence must be inside repository outputs")
    bindings = {}
    reg = _read(calibration / "registration.json")
    if (reg.get("task") != "T90" or reg.get("stage") != "calibration-R0-development-only"
            or reg.get("request_settings") != r0.SETTINGS or set(reg.get("packs", {})) != set(r0.PACKS)
            or set(reg.get("source_sha256", {})) != set(r0.SOURCES)):
        raise ValueError("Expected the complete prospective HC4 R0 registration")
    for relative, digest in reg["source_sha256"].items():
        if r0.sha(root / relative) != digest:
            raise ValueError("Frozen R0 source changed")
    plan = _read(calibration / "serving-plan.json")
    if (r0.sha(calibration / "serving-plan.json") != reg["plan_sha256"] or plan["base_model"] != r0.BASE
            or plan["template"] != r0.TEMPLATE or plan["adapters"]):
        raise ValueError("R0 serving identity changed")
    controls = _verify_capture_controls(calibration, reg, plan, root, bindings)
    life = _read(calibration / "lifecycle.json")
    absent = life.get("teardown", {}).get("target", {})
    confirmed = absent.get("confirmed_absent_at") or absent.get("already_absent_at")
    if life.get("status") != "deleted" or life.get("target") != plan["target"] or not confirmed:
        raise ValueError("R1 planning requires confirmed R0 target cleanup")
    provisioning = _duration(life["create_requested_at"], life["target_ready_at"])
    cleanup = _duration(life["teardown"]["started_at"], confirmed)
    timing_life = {"target_ready_at": life["target_ready_at"], "confirmed_absent_at": confirmed}
    if (_time(controls["preflight"]["checked_at"]) > _time(life["create_requested_at"])
            or _time(controls["postflight"]["checked_at"]) < _time(life["target_ready_at"])):
        raise ValueError("Template observations do not bracket R0 target provisioning")
    throughput = _read(calibration / "throughput-plan.json")
    if throughput["workers"] != reg["workers"] or type(reg["workers"]) is not int or reg["workers"] < 1:
        raise ValueError("R0 worker timing provenance changed")
    for name in ("registration.json", "serving-plan.json", "lifecycle.json", "throughput-plan.json"):
        _reference(calibration / name, root, bindings)
    packs = {pack: _assess_pack(calibration, pack, reg, plan, throughput, timing_life, root, bindings) for pack in r0.PACKS}
    return {"packs": packs, "r0_workers": reg["workers"], "provisioning_seconds": provisioning,
            "cleanup_seconds": cleanup, "evidence_sha256": bindings}


def build_schedule(assessment, *, proposer_timeout_seconds, selected_packs=None, subset_reason=None,
                   optimizer_repeats=2, workers=4, lifetime_minutes=240,
                   provisioning_reserve_seconds=1380, cleanup_reserve_seconds=1200,
                   proposer_provisioning_seconds=0, execution_order=None):
    """Pure schedule arithmetic; prepare() supplies the independently verified input."""
    if type(lifetime_minutes) is not int or not 1 <= lifetime_minutes <= MAX_LIFETIME_MINUTES:
        raise ValueError("Lifetime must be explicitly fixed between one and 240 minutes")
    if type(workers) is not int or not 1 <= workers <= assessment["r0_workers"]:
        raise ValueError("Cannot assume concurrency beyond measured R0 workers")
    if type(optimizer_repeats) is not int or optimizer_repeats < 1:
        raise ValueError("Optimizer repeats must be a positive integer")
    _number(proposer_timeout_seconds, "proposer timeout", positive=True)
    _number(proposer_provisioning_seconds, "proposer provisioning reserve")
    if (_number(provisioning_reserve_seconds, "provisioning reserve", positive=True) < max(1380, assessment["provisioning_seconds"])
            or _number(cleanup_reserve_seconds, "cleanup reserve", positive=True) < max(1200, assessment["cleanup_seconds"])):
        raise ValueError("Reserves must cover the fixed minimums and measured R0 durations")
    eligible = sorted(pack for pack, spec in assessment["packs"].items() if spec["eligible"])
    selected = eligible if selected_packs is None else list(selected_packs)
    if len(set(selected)) != len(selected) or not set(selected) <= set(eligible):
        raise ValueError("Selected packs must be unique and have verified passing R0 G1")
    omitted = sorted(set(eligible) - set(selected))
    if omitted and (not isinstance(subset_reason, str) or not subset_reason.strip()):
        raise ValueError("A reduced pack set requires an explicit prospective subset reason")
    ordered = sorted(selected) if execution_order is None else list(execution_order)
    if len(ordered) != len(selected) or len(set(ordered)) != len(ordered) or set(ordered) != set(selected):
        raise ValueError("Execution order must name every selected pack exactly once")
    stages = []
    for pack in ordered:
        spec = assessment["packs"][pack]
        def arm(stage, split, repeats):
            families = []
            for family, count in sorted(spec[split + "_counts"].items()):
                calls = count * repeats
                seconds = math.ceil(calls / workers) * spec["timing"][family]["planned_seconds_per_call"]
                families.append({"family": family, "calls": calls, "seconds": seconds})
            stages.append({"pack": pack, "stage": stage, "split": split, "repeats": repeats,
                           "calls": sum(item["calls"] for item in families),
                           "seconds": math.fsum(item["seconds"] for item in families), "families": families})
        arm("optimizer_incumbent", "optimizer", optimizer_repeats)
        stages.append({"pack": pack, "stage": "proposer", "calls": 1, "seconds": proposer_timeout_seconds,
                       "timing_source": "prospective single-call timeout bound; not measured by R0"})
        for candidate in prompt_search.CANDIDATE_IDS:
            arm("optimizer_" + candidate, "optimizer", optimizer_repeats)
        for stage in ("development_incumbent", "development_selected_candidate", "fresh_training_admission_G1"):
            arm(stage, "development", spec["development_repeats"])
    work = math.fsum(stage["seconds"] for stage in stages)
    total = provisioning_reserve_seconds + proposer_provisioning_seconds + cleanup_reserve_seconds + work * MARGIN
    fits = bool(selected) and total <= lifetime_minutes * 60
    return {"status": "fits_offline" if fits else "does_not_fit" if selected else "no_selected_packs" if eligible else "no_eligible_packs",
        "execution_enabled": False, "eligible_packs": eligible, "selected_packs": ordered,
        "omitted_eligible_packs": omitted, "subset_reason": subset_reason,
        "ineligible_packs": {p: v["reason"] for p, v in assessment["packs"].items() if not v["eligible"]},
        "workers": workers, "optimizer_repeats": optimizer_repeats, "candidate_count": 3,
        "lifetime_minutes": lifetime_minutes, "provisioning_reserve_seconds": provisioning_reserve_seconds,
        "proposer_provisioning_seconds": proposer_provisioning_seconds, "cleanup_reserve_seconds": cleanup_reserve_seconds,
        "margin_multiplier": MARGIN, "work_seconds": work, "work_with_margin_seconds": work * MARGIN,
        "total_seconds": total, "slack_seconds": lifetime_minutes * 60 - total, "fits": fits,
        "model_calls": sum(s["calls"] for s in stages if s["stage"] != "proposer"),
        "proposer_calls": len(selected), "stages": stages,
        "policy": "All stages sequential; family waves rounded up; no extra retries, silent drops or lifetime extensions",
        "fresh_G1": "One separate complete current-incumbent development arm; coding's three repeats can evaluate SFT and RFT gates from the same observations",
        "limitations": ["R0 development timing is a proxy for optimizer prompts and new suffixes; the 25% margin is not a completion guarantee",
                        "Timestamp elapsed excludes final file persistence; the retained profile overhead covers observed persistence work",
                        "A live executor, runtime forecast/abort, serving identity checks, G2-G5 and training admission are not implemented here"]}


def prepare(calibration, output, *, root=r0.ROOT, **options):
    root, output = Path(root).resolve(), Path(output).resolve()
    if not output.is_relative_to(root / "outputs"):
        raise ValueError("Schedule evidence belongs under repository outputs")
    assessment = assess_r0(calibration, root=root)
    schedule = build_schedule(assessment, **options)
    sources = set(r0.SOURCES) | {"labs/hc4/r1_schedule.py", "labs/hc4/prompt_search.py", "harness/fsi_ft/stats.py"}
    result = {"schema_version": 1, "task": "T90", "decision": "Q107", "execution_enabled": False,
              "assessment": assessment, "schedule": schedule, "options": options,
              "source_sha256": {path: r0.sha(root / path) for path in sorted(sources)},
              "schedule_sha256": r0.canonical_hash(schedule)}
    result["registration_sha256"] = r0.canonical_hash(result)
    # Recheck every consumed artifact immediately before sealing the schedule.
    for relative, digest in assessment["evidence_sha256"].items():
        if r0.sha(root / relative) != digest:
            raise ValueError("R0 evidence changed while planning")
    r0.freeze(output / "r1-schedule.json", result)
    return result


def verify(path, *, root=r0.ROOT):
    root = Path(root).resolve()
    value = _read(path)
    if (value.get("execution_enabled") is not False
            or value.get("registration_sha256") != r0.canonical_hash({k: v for k, v in value.items() if k != "registration_sha256"})
            or value.get("schedule_sha256") != r0.canonical_hash(value["schedule"])
            or build_schedule(value["assessment"], **value["options"]) != value["schedule"]):
        raise ValueError("Frozen schedule integrity or arithmetic changed")
    for bindings in (value["source_sha256"], value["assessment"]["evidence_sha256"]):
        for relative, digest in bindings.items():
            candidate = (root / relative).resolve()
            if not candidate.is_relative_to(root) or r0.sha(candidate) != digest:
                raise ValueError("Frozen schedule source/data/evidence binding changed")
    return value
