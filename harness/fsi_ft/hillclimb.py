"""Evaluate and record one frozen development attempt, without cloud calls."""

from __future__ import annotations

from collections.abc import Mapping
import hashlib
import json
import os
from pathlib import Path

from .gates import decision, gate1, gate2, gate3, gate4, gate5, gate7, require_billable, result, _number
from .ledger import ExperimentLedger, package_hash
from .splits import input_identity, verify_contract, verify_evaluation_policy


def _load(value, directory: Path):
    if isinstance(value, (str, Path)):
        return json.loads((directory / value).read_text(encoding="utf-8"))
    if not isinstance(value, Mapping):
        raise ValueError("Expected a JSON object or a path to one")
    return dict(value)


def _measurement(attempt: Mapping, directory: Path) -> dict:
    reference = attempt.get("measurement_source")
    if reference is None:
        raise ValueError("Existing development attempt lacks reproducible measurement evidence")
    digest, relative = reference.get("sha256", ""), reference.get("path")
    if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest) or relative != f"measurements/{digest}.json":
        raise ValueError("Invalid existing measurement snapshot reference")
    saved = directory / relative
    if not saved.resolve().is_relative_to(directory.resolve()) or not saved.is_file() or hashlib.sha256(saved.read_bytes()).hexdigest() != digest:
        raise ValueError("Existing measurement snapshot is missing or changed")
    return json.loads(saved.read_text(encoding="utf-8"))


def _save_measurement(snapshot: Mapping, output: Path) -> dict:
    content = (json.dumps(snapshot, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    digest = hashlib.sha256(content).hexdigest()
    relative = f"measurements/{digest}.json"
    saved = output / relative
    saved.parent.mkdir(parents=True, exist_ok=True)
    try:
        with saved.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        if saved.read_bytes() != content:
            raise ValueError("Saved measurement snapshot changed") from None
    return {"path": relative, "sha256": digest}


def _frozen_policy(config: Mapping, contract: Mapping, directory: Path, root: Path) -> dict:
    reference = config.get("evaluation_policy")
    if not isinstance(reference, (str, Path)):
        raise ValueError("An existing frozen evaluation_policy file is required before measurements")
    forbidden = {"slice_cases", "minimum_gain", "pass_threshold", "agent", "quality_target", "seed", "n_resamples"}
    if forbidden & config.keys() or {"max_cost_per_accepted_usd", "max_latency_p95_seconds"} & config.get("sla", {}).keys():
        raise ValueError("Evaluation policy overrides are forbidden; use the frozen policy file")
    return verify_evaluation_policy(directory / reference, contract, root=root)


def _current_incumbent(attempts: list[dict]) -> dict:
    promoted = [row for row in attempts if row["decision"] == "promote"]
    baselines = [row for row in attempts if row.get("kind") == "baseline"]
    if promoted:
        return promoted[-1]["package"]
    if baselines:
        return baselines[0]["package"]
    raise ValueError("Record a baseline with frozen policy before a candidate comparison")


def evaluate_baseline(config, output: str | Path, *, root: str | Path = ".") -> dict:
    """Record R0 or current-incumbent headroom BEFORE a training operation."""
    root = Path(root).resolve()
    if isinstance(config, (str, Path)):
        path = Path(config).resolve()
        directory, config = path.parent, _load(path, path.parent)
    else:
        directory, config = root, dict(config)
    contract = _load(config["split_contract"], directory)
    checked = verify_contract(contract, root=root, required_splits=("development",))
    policy = _frozen_policy(config, contract, directory, root)
    arm = _load(config["incumbent"], directory)
    package_hash(arm["package"])
    for key in ("model", "version", "prompt_hash", "grader_version"):
        if not arm["package"].get(key):
            raise ValueError("A baseline requires explicit package identity")
    if arm.get("metric") != policy["metric"] or arm.get("split") != "development" or arm.get("split_sha256") != checked["split_hashes"]["development"]:
        raise ValueError("Baseline must measure the frozen development metric and split")
    entry = contract["splits"]["development"]
    expected = {input_identity(json.loads(line)) for line in (root / entry["path"]).read_text(encoding="utf-8-sig").split("\n") if line.strip()}
    if {row.get("case_id") for row in arm["observations"]} != expected:
        raise ValueError("Baseline observations must cover every development case")
    if type(config.get("rft", False)) is not bool:
        raise ValueError("rft must be a boolean")
    g1 = gate1(arm["observations"], rft=config.get("rft", False), quality_target=policy["quality_target"],
               pass_threshold=policy["pass_threshold"], seed=policy["seed"], n_resamples=policy["n_resamples"])
    ledger = ExperimentLedger(output)
    if (Path(output) / "ledger-snapshot.json").exists():
        raise ValueError("Evidence snapshot cannot continue a climb")
    events = ledger.read()
    if any(row["event"].startswith("final_test_") for row in events):
        raise ValueError("This climb is sealed")
    prior = [row for row in events if row["event"] == "attempt"]
    for row in prior:
        _measurement(row, Path(output))
    if prior and (prior[0]["configuration"]["policy"] != policy or
                  package_hash(_current_incumbent(prior)) != package_hash(arm["package"])):
        raise ValueError("Baseline must retain frozen policy and the current incumbent")
    binding = {"split_contract_sha256": checked["contract_sha256"], "policy": policy,
               "incumbent_package": arm["package"], "rft": config.get("rft", False)}
    snapshot = {"incumbent": arm, "split_contract": contract, "configuration": binding}
    row = {"attempt_id": config["attempt_id"], "kind": "baseline", "package": arm["package"],
           "split_hashes": checked["split_hashes"], "configuration": binding,
           "dataset_type": contract.get("provenance", {}).get("development_dataset_type", "unverified"),
           "metrics": {"primary": {"name": policy["metric"], "value": g1["details"].get("mean"),
                       "n": len(expected), "split": "development", "status": "measured",
                       "score_interval": {"ci_low": g1["details"].get("ci_low"), "ci_high": g1["details"].get("ci_high"), "confidence": .95}}},
           "cost": {}, "latency": {}, "gates": {"G1": g1}, "decision": "baseline",
           "reason": "Pre-training headroom measurement; no candidate or billable action",
           "measurement_source": _save_measurement(snapshot, Path(output))}
    return ledger.append(row, expected_previous_hash=events[-1]["event_hash"] if events else None)


def run_training(output: str | Path, operation, *, attempt_id: str, rung: str,
                 execute: bool = False, approve_billable: bool = False, root: str | Path = ".") -> dict:
    """Persist passing incumbent headroom and G7 before the training callback.

    The callback is the first upload/submission action and returns {'job_id': ...}.
    Reusing attempt_id is refused, including after an interrupted callback.
    """
    require_billable(execute=execute, approve_billable=approve_billable)
    if rung not in {"sft", "rft"} or not callable(operation):
        raise ValueError("Training needs an sft/rft rung and callable operation")
    ledger = ExperimentLedger(output)
    events = ledger.read()
    attempts = [row for row in events if row["event"] == "attempt"]
    incumbent = _current_incumbent(attempts)
    heads = [row for row in attempts if row.get("kind") == "baseline" and
             package_hash(row["package"]) == package_hash(incumbent) and
             row["configuration"].get("rft", False) == (rung == "rft")]
    if not heads or heads[-1]["gates"]["G1"].get("passed") is not True:
        raise ValueError("A recorded passing G1 for this incumbent and training rung is required")
    if any(row["event"] == "final_test_started" for row in events) or (Path(output) / "ledger-snapshot.json").exists():
        raise ValueError("Sealed or exported evidence cannot authorize training")
    head = heads[-1]
    snapshot = _measurement(head, Path(output))
    verify_contract(snapshot["split_contract"], root=root, required_splits=("development", "train", "validation"))
    payload = {key: head[key] for key in ("package", "split_hashes", "configuration", "measurement_source")}
    payload.update(kind="training", metrics={}, cost={}, latency={},
                   gates={"G1": head["gates"]["G1"], "G7": gate7(execute=execute, approve_billable=approve_billable)},
                   headroom_event_id=head["event_id"], training_rung=rung)
    started = ledger.append({**payload, "attempt_id": attempt_id + "-start", "decision": "training_started",
                             "reason": "Passing G1 and G7 persisted before the first training action"},
                            expected_previous_hash=events[-1]["event_hash"])
    try:
        answer = operation()
        if not isinstance(answer, dict) or not isinstance(answer.get("job_id"), str) or not answer["job_id"].strip():
            raise ValueError("Training callback must return an explicit job_id")
        return ledger.append({**payload, "attempt_id": attempt_id, "decision": "training_submitted",
                              "reason": "Training submission recorded after the guarded callback",
                              "training_start_event_id": started["event_id"], "training_job_id": answer["job_id"]})
    except BaseException as exc:
        ledger.append({**payload, "attempt_id": attempt_id + "-failed", "decision": "training_failed",
                       "reason": "Training callback failed; reconcile before another operation",
                       "training_start_event_id": started["event_id"], "error_type": type(exc).__name__})
        raise


def run_sealed_final(output: str | Path, operation, *, root: str | Path = ".") -> dict:
    """Consume the chosen package, then score once with file checks around it.

    The callback receives the verified sealed-final path and a context naming
    both the R0 base and chosen package. It scores both in this one operation.
    Data or provenance mutation during execution
    fails the run and still consumes its package and final dataset.
    """
    if not callable(operation):
        raise ValueError("Sealed scoring callback must be callable")
    directory, root = Path(output), Path(root).resolve()
    ledger = ExperimentLedger(directory)
    events = ledger.read()
    attempts = [row for row in events if row["event"] == "attempt"]
    promoted = [row for row in attempts if row["decision"] == "promote"]
    if not promoted:
        raise ValueError("A promoted development package is required before sealed final")
    chosen = promoted[-1]
    snapshot = _measurement(chosen, directory)
    contract = snapshot["split_contract"]
    verify_contract(contract, root=root)
    final_path = root / contract["splits"]["sealed_final"]["path"]
    baselines = [row for row in attempts if row.get("kind") == "baseline"]
    if not baselines:
        raise ValueError("Sealed comparison requires the original R0 baseline package")
    context = {"base_package": baselines[0]["package"], "chosen_package": chosen["package"],
               "metric": chosen["configuration"]["policy"]["metric"],
               "n": contract["splits"]["sealed_final"]["rows"],
               "split_sha256": contract["splits"]["sealed_final"]["sha256"],
               "dataset_type": contract.get("provenance", {}).get("sealed_final_dataset_type")}
    if context["dataset_type"] != "realistic":
        raise ValueError("Sealed contract must explicitly declare realistic provenance")

    def measured_once():
        _measurement(chosen, directory)
        verify_contract(contract, root=root)
        answer = operation(final_path, context)
        if not isinstance(answer, dict) or answer.get("metric") != context["metric"] or type(answer.get("n")) is not int or answer["n"] != context["n"] or answer.get("dataset_type") != "realistic":
            raise ValueError("Sealed result requires the frozen metric, full case count and realistic provenance")
        before = _number(answer.get("base_score"), "base_score", maximum=1)
        after = _number(answer.get("chosen_score"), "chosen_score", maximum=1)
        interval = answer.get("paired_interval")
        if not isinstance(interval, dict) or interval.get("confidence") != .95:
            raise ValueError("Sealed result requires a paired 95 percent interval")
        for name in ("difference", "ci_low", "ci_high"):
            _number(interval.get(name), name, minimum=-1, maximum=1)
        if abs(interval["difference"] - (after - before)) > 1e-12 or not interval["ci_low"] <= interval["difference"] <= interval["ci_high"]:
            raise ValueError("Sealed paired interval must agree with the recorded scores")
        for name, expected in (("base_package_hash", package_hash(context["base_package"])),
                               ("chosen_package_hash", package_hash(context["chosen_package"])),
                               ("split_sha256", context["split_sha256"])):
            if answer.get(name) != expected:
                raise ValueError("Sealed result must bind both packages and the frozen split")
        _measurement(chosen, directory)
        verify_contract(contract, root=root)
        return answer

    completion = ledger.run_final(chosen["package"], chosen["split_hashes"], measured_once,
                                  configuration=chosen["configuration"],
                                  expected_previous_hash=events[-1]["event_hash"] if events else None)
    gate = check_sealed_claim(output, completion["started_event_id"], root=root)
    from .hillclimb_reports import render_hillclimb
    render_hillclimb(ledger.attempts(), output, events=ledger.read())
    return {"completion": completion, "gate": gate}


def check_sealed_claim(output: str | Path, started, *, root: str | Path = ".") -> dict:
    """Check G6 against current bytes, rather than trusting stale caller hashes."""
    directory = Path(output)
    ledger = ExperimentLedger(directory)
    try:
        promoted = [row for row in ledger.attempts() if row["decision"] == "promote"]
        if not promoted:
            return result("G6", False, "No promoted development package exists")
        chosen = promoted[-1]
        snapshot = _measurement(chosen, directory)
        checked = verify_contract(snapshot["split_contract"], root=root)
        if checked["contract_sha256"] != chosen["configuration"]["split_contract_sha256"]:
            return result("G6", False, "Frozen contract changed; sealed claim is void")
        return ledger.gate6(chosen["package"], checked["split_hashes"], started,
                            configuration=chosen["configuration"])
    except (ValueError, FileNotFoundError) as exc:
        return result("G6", False, "Sealed claim is void: " + str(exc))


def evaluate_attempt(config, output: str | Path, *, root: str | Path = ".") -> dict:
    """Verify split identity, run G1-G5 and append one attempt plus reports.

    Each arm declares its package, ``split='development'``, split_sha256,
    metric and observations. Observation case IDs are ``input_identity(row)``
    from the frozen development file. Both arms cover that entire file on
    every repeat. Safety and SLA measurements must be supplied explicitly.
    G6 remains unevaluated until ExperimentLedger.run_final completes; G7 is
    an action guard, not an approval reconstructed from historical scores.
    """
    root = Path(root).resolve()
    if isinstance(config, (str, Path)):
        path = Path(config).resolve()
        directory = path.parent
        config = _load(path, directory)
    else:
        directory = root
        config = dict(config)
    for name in ("attempt_id", "split_contract", "incumbent", "candidate"):
        if name not in config:
            raise ValueError(f"Attempt configuration requires {name}")
    for name in ("agent", "rft"):
        if name in config and type(config[name]) is not bool:
            raise ValueError(f"{name} must be a boolean")
    try:
        contract = _load(config["split_contract"], directory)
    except FileNotFoundError as exc:
        raise ValueError("BLOCKED: incomplete five-split contract; contract file is missing") from exc
    checked = verify_contract(contract, root=root, required_splits=("development",))
    policy = _frozen_policy(config, contract, directory, root)
    baseline = _load(config["incumbent"], directory)
    candidate = _load(config["candidate"], directory)
    for arm in (baseline, candidate):
        package_hash(arm["package"])
        for name in ("model", "version", "prompt_hash", "grader_version"):
            if not isinstance(arm["package"].get(name), str) or not arm["package"][name].strip():
                raise ValueError(f"A development package requires an explicit {name}")
    if baseline["package"].get("grader_version") is None or baseline["package"]["grader_version"] != candidate["package"].get("grader_version"):
        raise ValueError("Paired attempts need the same explicit grader version")
    if not baseline.get("metric") or baseline["metric"] != candidate.get("metric") or baseline["metric"] != policy["metric"]:
        raise ValueError("Paired attempts need the same explicit primary metric")
    entry = contract["splits"]["development"]
    dataset = root / entry["path"]
    data_rows = [json.loads(line) for line in dataset.read_text(encoding="utf-8-sig").split("\n") if line.strip()]
    expected = {input_identity(row) for row in data_rows}
    for arm in (baseline, candidate):
        if arm.get("split") != "development" or arm.get("split_sha256") != entry["sha256"]:
            raise ValueError("Gate decisions require the bound development split, never validation or sealed final")
        if {row.get("case_id") for row in arm["observations"]} != expected:
            raise ValueError("Observations must cover every frozen development input identity")
    left, right = baseline["observations"], candidate["observations"]
    sampling = {"seed": policy["seed"], "n_resamples": policy["n_resamples"]}
    sla = {**config.get("sla", {}), **policy["sla"]}
    rung = config.get("rung", "prompt")
    if rung not in {"prompt", "sft", "rft"}:
        raise ValueError("rung must be prompt, sft or rft")
    if rung == "prompt" and any(baseline["package"].get(key) != candidate["package"].get(key)
                                for key in ("adapter_id", "job_id", "hyperparameters")):
        raise ValueError("Prompt search cannot introduce a trained adapter, job or hyperparameters; use a guarded training rung")
    ledger = ExperimentLedger(output)
    if (Path(output) / "ledger-snapshot.json").exists():
        raise ValueError("Read-only evidence snapshot cannot continue an authoritative climb")
    prior_events = ledger.read()
    prior = [event for event in prior_events if event["event"] == "attempt"]
    for previous in prior:
        _measurement(previous, Path(output))
    if any(event["event"] == "final_test_started" for event in prior_events):
        raise ValueError("This climb is sealed; further development requires a new independently frozen experiment")
    if not prior:
        raise ValueError("Record a baseline with frozen policy before a candidate comparison")
    if prior:
        first = prior[0].get("configuration", {})
        if first.get("split_contract_sha256") != checked["contract_sha256"] or first.get("policy") != policy:
            raise ValueError("Frozen data or evaluation policy changed within this climb; preserve its ledger")
        incumbent = _current_incumbent(prior)
        if package_hash(incumbent) != package_hash(baseline["package"]):
            raise ValueError("Incumbent must be the latest promoted package in this climb")
    headroom = gate1(left, rft=rung == "rft", quality_target=policy["quality_target"],
                     pass_threshold=policy["pass_threshold"], **sampling)
    if rung != "prompt":
        receipts = [row for row in prior if row.get("event_id") == config.get("training_receipt_id") and
                    row["decision"] == "training_submitted" and row.get("training_rung") == rung and
                    row.get("training_job_id") == candidate["package"].get("job_id") and
                    package_hash(row["package"]) == package_hash(baseline["package"])]
        if not receipts:
            raise ValueError("Training rung requires its prior guarded training receipt")
        receipt = receipts[0]
        heads = [row for row in prior if row["event_id"] == receipt["headroom_event_id"]]
        starts = [row for row in prior if row["event_id"] == receipt["training_start_event_id"]]
        if not heads or not starts or not heads[0]["sequence"] < starts[0]["sequence"] < receipt["sequence"] or heads[0]["gates"]["G1"].get("passed") is not True:
            raise ValueError("Passing headroom must be recorded before training starts")
        headroom = heads[0]["gates"]["G1"]
    if "escalation_flags" in config.get("fsi", {}):
        raise ValueError("Escalation applicability comes only from frozen policy")
    gates = {
        "G1": headroom,
        "G2": gate2(left, right, agent=policy["agent"], minimum_gain=policy["minimum_gain"], **sampling),
        "G3": gate3(left, right, slice_cases=policy["slice_cases"], pass_threshold=policy["pass_threshold"]),
        "G4": gate4(**config.get("fsi", {}), escalation_flags=policy["escalation_flags"]),
        "G5": gate5(**sla),
        "G6": result("G6", None, "Sealed final has not been run for this development attempt"),
        "G7": result("G7", None, "Offline evaluation authorizes no billable action"),
    }
    outcome = decision(gates, training=rung != "prompt")
    interval = gates["G2"]["details"]["interval"]
    metric = baseline["metric"]
    # Bind all frozen policy settings alongside the package; a later final run
    # passes this same configuration to the ledger's sealed-claim API.
    binding = {"split_contract_sha256": checked["contract_sha256"], "policy": policy,
               "rung": rung, "training_receipt_id": config.get("training_receipt_id"),
               "incumbent_package": baseline["package"], "candidate_package": candidate["package"]}
    attempt = {
        "attempt_id": config["attempt_id"], "package": candidate["package"],
        "kind": "development", "dataset_type": contract.get("provenance", {}).get("development_dataset_type", "unverified"),
        "split_hashes": checked["split_hashes"], "configuration": binding,
        "metrics": {"primary": {"name": metric, "value": interval["candidate"]["mean"],
                    "n": interval["n_cases"], "split": "development", "status": "measured",
                    "score_interval": {"ci_low": interval["candidate"]["ci_low"], "ci_high": interval["candidate"]["ci_high"], "confidence": .95},
                    "interval": interval},
                    "splits": {"development": {"name": metric, "value": interval["candidate"]["mean"],
                    "base": interval["incumbent"]["mean"], "n": interval["n_cases"], "status": "measured",
                    "interval": interval, "score_interval": {"ci_low": interval["candidate"]["ci_low"],
                    "ci_high": interval["candidate"]["ci_high"], "confidence": .95}}}, "paired_interval": interval},
        "cost": {"per_accepted_item_usd": sla.get("cost_per_accepted_usd"), "source": config.get("cost_source")},
        "latency": {"p95_seconds": sla.get("latency_p95_seconds"), "ratio": gates["G5"]["details"].get("latency_ratio")},
        "gates": gates, **outcome,
        "measurement_sha256": {name: hashlib.sha256(json.dumps(arm, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
                               for name, arm in (("incumbent", baseline), ("candidate", candidate))},
    }
    # Recheck immediately before recording; no changed input can retain a claim.
    verify_contract(contract, root=root, required_splits=("development",))
    snapshot = {"incumbent": baseline, "candidate": candidate, "split_contract": contract,
                "configuration": binding, "fsi": config.get("fsi", {}), "sla": sla,
                "attempt_id": config["attempt_id"]}
    content = (json.dumps(snapshot, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    digest = hashlib.sha256(content).hexdigest()
    relative = f"measurements/{digest}.json"
    saved = Path(output) / relative
    saved.parent.mkdir(parents=True, exist_ok=True)
    try:
        with saved.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        if saved.read_bytes() != content:
            raise ValueError("Saved measurement snapshot changed; preserve the original evidence") from None
    attempt["measurement_source"] = {"path": relative, "sha256": digest}
    recorded = ledger.append(attempt, expected_previous_hash=prior_events[-1]["event_hash"] if prior_events else None)
    from .hillclimb_reports import render_hillclimb
    artifacts = render_hillclimb(ledger.attempts(), output, events=ledger.read())
    return {"attempt": recorded, "artifacts": artifacts}
