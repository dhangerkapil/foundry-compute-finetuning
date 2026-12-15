"""Read-only R1 training-headroom verification. No upload, submission or cloud API.

The receipt is an offline prerequisite, never permission to execute training.
Run against the exact source snapshot used by R1, including its source pins.
Only optimizer and development examples are read. Sealed data stay unopened.
"""
from __future__ import annotations

import argparse
from datetime import timedelta
import json
from pathlib import Path
import sys

from labs.hc4 import r0, r1, prompt_search, references
from fsi_ft import gates, hillclimb, splits
from fsi_ft.ledger import ExperimentLedger

ROOT = r0.ROOT
SLOTS = {("banking77", "sft"): 1, ("a-extract", "sft"): 2,
         ("b-extract", "sft"): 3, ("a-code", "sft"): 4,
         ("b-code", "sft"): 5, ("a-code", "rft"): 6, ("b-code", "rft"): 7}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _unique(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, "Duplicate JSON key")
        result[key] = value
    return result


class Evidence:
    """Hash every consumed artifact, confine references, then recheck at return."""
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.bindings = {}

    def path(self, path):
        path = (self.root / path).resolve()
        _require(path.is_relative_to(self.root), "Evidence path left the source snapshot")
        return path

    def bind(self, path, expected=None):
        path = self.path(path)
        digest = r0.sha(path)
        relative = path.relative_to(self.root).as_posix()
        _require(expected is None or digest == expected, "Evidence hash changed: " + relative)
        _require(relative not in self.bindings or self.bindings[relative] == digest,
                 "Evidence changed during validation")
        self.bindings[relative] = digest
        return digest

    def read(self, path):
        self.bind(path)
        return json.loads(self.path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=_unique)

    def recheck(self):
        for relative, digest in list(self.bindings.items()):
            self.bind(relative, digest)


def _runtime_sources(reg):
    # Hashing a pinned copy is insufficient if a different grader is executing.
    # Only the offline helpers used here need runtime checks; cleanup is never run.
    for module_name in ("labs.hc4.r0", "labs.hc4.r1", "labs.hc4.prompt_search",
                        "labs.hc4.r1_schedule", "labs.hc4.references", "labs.round3.score",
                        "fsi_ft.gates", "fsi_ft.stats", "fsi_ft.hillclimb", "fsi_ft.splits",
                        "fsi_ft.ledger", "fsi_ft.evaluate", "fsi_ft.content_safety", "fsi_ft.managed",
                        "labs.hc4.template_identity", "labs.hc4.r1_startup"):
        module = sys.modules[module_name]
        relative = ("harness/" if module_name.startswith("fsi_ft.") else "") + module_name.replace(".", "/") + ".py"
        _require(r0.sha(module.__file__) == reg.get("source_sha256", {}).get(relative),
                 "Loaded offline helper differs from registered source: " + relative)


def _registered(out, evidence):
    # Check executing helpers before r1.verify invokes managed/template helpers.
    reg = evidence.read(out / "registration.json")
    _runtime_sources(reg)
    reg, scheduled, plan = r1.verify(out, root=evidence.root)
    for relative, digest in reg["source_sha256"].items():
        evidence.bind(relative, digest)
    for relative, digest in scheduled["assessment"]["evidence_sha256"].items():
        evidence.bind(relative, digest)
    for name in ("registration.json", "r1-schedule.json", "serving-plan.json",
                 "target-create-request.json", "template-observation.json"):
        evidence.bind(out / name)
    return reg, scheduled, plan


def _absence(receipt):
    values = [r1.timestamp(receipt[k]) for k in ("confirmed_absent_at", "already_absent_at") if receipt.get(k)]
    _require(values and len(set(values)) == 1, "Absence receipt is missing or contradictory")
    return values[0]


def _capture_controls(out, reg, plan, life, evidence):
    frozen = r0.bound_template_observation(out, reg, required=True)
    evidence.bind(out / "template-observation.json")
    observations = {}
    for phase in ("preflight", "postflight"):
        path = out / ("template-" + phase + ".json")
        current = r0.validate_template_observation(evidence.read(path))
        r0.template_identity.compare(frozen, current, served_template=r0.TEMPLATE)
        raw_path = out / ("template-" + phase + "-raw.json")
        raw = evidence.read(raw_path)
        _require(raw.get("status") == 200 and isinstance(raw.get("body"), dict), "Live registry response is missing or unsuccessful")
        properties = raw["body"].get("properties", raw["body"])
        _require(isinstance(properties, dict) and str(properties.get("version")) == current["resolved_version"],
                 "Live registry version differs from its observation")
        stable = {k:v for k,v in properties.items() if k not in r0.template_identity.AUDIT_FIELDS}
        stable["version"] = current["resolved_version"]
        _require(r0.canonical_hash(stable) == current["properties_sha256"], "Live template properties differ from observation")
        links = evidence.read(out / ("template-" + phase + "-evidence.json"))
        _require(links == {"observation_sha256":evidence.bind(path), "raw_registry_sha256":evidence.bind(raw_path),
                          "properties_sha256":current["properties_sha256"]}, "Live template evidence links changed")
        observations[phase] = current
    ready = evidence.read(out / "target-ready-raw.json")
    props = ready.get("properties") or {}
    _require(props.get("model") == plan.base_model and props.get("versionUpgradeOption") == "NoAutoUpgrade"
             and props.get("provisioningState") == "Succeeded"
             and ready.get("name",plan.target) == plan.target
             and r1.managed.created_at(ready) == life["target_created_at"]
             and all(props.get(k) == value for k,value in life["target_state"].items()),
             "Raw target readiness or incarnation differs from owned serving receipt")
    comparison = r0.template_identity.compare(observations["preflight"], observations["postflight"],
                                               served_template=props.get("deploymentTemplate"))
    _require(evidence.read(out / "template-postflight-comparison.json") == comparison,
             "Live template comparison cannot be reproduced")
    claim = evidence.read(out / "capture-claim.json")
    _require(r1.timestamp(claim["at"]) <= r1.timestamp(observations["preflight"]["checked_at"])
             <= r1.timestamp(life["create_requested_at"]) <= r1.timestamp(life["target_ready_at"])
             <= r1.timestamp(observations["postflight"]["checked_at"]), "Live template control chronology changed")


def _cleanup(out, reg, plan, evidence):
    cleanup = evidence.read(out / "cleanup.json")
    _require(cleanup.get("complete") is True and cleanup.get("errors") == [],
             "R1 cleanup is incomplete")
    attempts = sorted(out.glob("cleanup-attempt-*.json"))
    _require(bool(attempts), "Cleanup requires its immutable attempt receipt")
    for path in attempts:
        evidence.bind(path)
    _require(evidence.read(attempts[-1]) == cleanup, "Latest cleanup attempt differs from summary")
    life = evidence.read(out / "lifecycle.json")
    _require(life.get("status") == "deleted" and life.get("target") == plan.target
             and life.get("owner_task") == "T90" and life.get("request") == plan.target_body()
             and life.get("adapters") == {}
             and not any(life.get(key) for key in ("possible_orphan", "possible_orphans", "create_rejected", "create_outcome_unknown", "teardown_refused")),
             "Target deletion or registered serving identity is unconfirmed")
    state = life.get("target_state", {})
    _require(state.get("model") == r0.BASE and state.get("deploymentTemplate") == r0.TEMPLATE
             and state.get("provisioningState") == "Succeeded" and state.get("versionUpgradeOption") == "NoAutoUpgrade",
             "Target was not the pinned ready base")
    created = r1.timestamp(life["create_requested_at"])
    accepted = r1.timestamp(life["create_accepted_at"])
    ready = r1.timestamp(life["target_ready_at"])
    deadline = r1.timestamp(life["delete_by"])
    absent = _absence(life["teardown"]["target"])
    target_created = r1.timestamp(life["target_created_at"])
    _require(created <= accepted <= ready <= absent and deadline - created == timedelta(minutes=plan.lifetime_minutes)
             and created - r1.managed.CLOCK_SKEW <= target_created <= accepted + r1.managed.CLOCK_SKEW
             and 0 < plan.lifetime_minutes <= 240 and life["teardown"].get("adapters") == {},
             "Target lifetime, chronology or adapter cleanup changed")
    proposer = evidence.read(out / "proposer-lifecycle.json")
    # The Q107 R1 uses an owned proposer. A reusable proposer needs a separately
    # reviewed non-ownership admission policy; never call its presence deletion.
    _require(reg["proposer"]["mode"] == "owned" and proposer.get("mode") == "owned"
             and proposer.get("deployment") == reg["proposer"]["deployment"]
             and proposer.get("request") == reg["proposer_create_request"]
             and proposer.get("status") == "deleted" and not proposer.get("possible_orphan")
             and proposer.get("account_sha256") == life.get("account_sha256")
             and bool(proposer.get("created_at")), "Owned proposer absence or incarnation is unconfirmed")
    proposer_absent = _absence(proposer)
    _require(ready <= r1.timestamp(proposer["requested_at"]) <= r1.timestamp(proposer["accepted_at"]) <= proposer_absent
             and r1.timestamp(proposer["requested_at"]) - r1.managed.CLOCK_SKEW <= r1.timestamp(proposer["created_at"])
             <= r1.timestamp(proposer["accepted_at"]) + r1.managed.CLOCK_SKEW
             and r1.timestamp(proposer["delete_by"]) == deadline
             and max(absent, proposer_absent) <= r1.timestamp(cleanup["at"]),
             "Proposer cleanup chronology changed")
    claim = evidence.read(out / "capture-claim.json")
    guard = evidence.read(out / "guard-claim.json")
    _require(claim.get("registration_sha256") == reg["registration_sha256"]
             and guard.get("registration_sha256") == reg["registration_sha256"]
             and type(claim.get("pid")) is int and type(guard.get("pid")) is int and claim["pid"] != guard["pid"]
             and r1.timestamp(guard["at"]) <= r1.timestamp(claim["at"]) <= created,
             "Independent guard or fresh capture claim changed")
    _capture_controls(out, reg, plan, life, evidence)
    return {"ready": ready, "absent": absent, "proposer_absent": proposer_absent,
            "admission_deadline": deadline, "proposer": proposer}


def _ledger(directory, evidence):
    _require(not (directory / "ledger-snapshot.json").exists(), "Exported ledger cannot admit training")
    evidence.bind(directory / "ledger.jsonl")
    events = ExperimentLedger(directory).read()
    _require(events and all(e.get("event") == "attempt" for e in events),
             "Sealed, training or unexpected ledger events cannot admit training")
    return events


def _captures(directory, records, repeats, model, pack, evidence, *, after, before, strict):
    folder = directory / "captures"
    expected = {f"{record['case_id']}-{repeat}": (record, str(repeat))
                for repeat in range(1, repeats + 1) for record in records}
    filenames = {key + suffix for key in expected for suffix in (".json", ".intent.json")}
    _require({p.name for p in folder.iterdir()} == filenames, "Capture coverage has missing or foreign files")
    rows = []
    for key, (record, repeat) in expected.items():
        row = evidence.read(folder / (key + ".json"))
        intent = evidence.read(folder / (key + ".intent.json"))
        binding = {"case_id": record["case_id"], "repeat_id": repeat,
                   "record_sha256": record["binding_sha256"], "model_requested": model, "settings": r0.SETTINGS}
        _require(intent.get("binding") == binding and all(row.get(k) == v for k, v in binding.items())
                 and row.get("row_sha256") == r0.canonical_hash({k:v for k,v in row.items() if k != "row_sha256"}),
                 "Capture intent, package or row hash changed")
        _require(after <= r1.timestamp(intent["at"]) <= r1.timestamp(row["started_at"])
                 <= r1.timestamp(row["finished_at"]) <= before, "Capture is stale or outside its admission window")
        failures = prompt_search._operational_failures(row)
        _require(not strict or not failures, "Operational failure cannot establish training headroom")
        if row.get("error") is None:
            _require(isinstance(row.get("output"), str), "Capture output must be text")
            _require(all(row.get(k) == v for k,v in r0.grade(row["output"], record, pack).items()),
                     "Independent capture regrade differs")
        else:
            _require(row.get("score") == 0 and row.get("schema_valid") is False,
                     "Request failure has a nonzero score")
        rows.append(row)
    r1.complete_rows(rows, records, repeats, model)
    summary = evidence.read(directory / "capture-summary.json")
    _require(summary == {"rows":len(rows), "operational_failures":r1.operational_failures(rows),
                         "rows_sha256":r0.canonical_hash(rows)}, "Capture summary differs from complete raw rows")
    return rows


def _observations(rows):
    return [{k:row[k] for k in ("case_id", "repeat_id", "score")} for row in rows]


def _policy(directory, contract, evidence):
    # verify_contract walks every available split, including sealed examples.
    # Rebuild only the policy's development-derived inputs here. The original
    # contract and its isolation evidence remain hash-bound by R1 registration.
    digest = r0.canonical_hash({k:v for k,v in contract.items() if k != "contract_sha256"})
    _require(contract.get("contract_sha256", digest) == digest, "Contract hash changed")
    checked = {"contract_sha256":digest, "split_hashes":{k:v["sha256"] for k,v in contract["splits"].items()}}
    policy = evidence.read(directory / "evaluation-policy.json")
    supplied = {key:policy.get(key) for key in ("metric", "quality_target", "seed", "n_resamples",
                "minimum_gain", "pass_threshold", "agent", "sla", "escalation_flags", "fixture")}
    if policy.get("slice_source",{}).get("kind") == "explicit_fixture":
        supplied["slice_cases"] = policy.get("slice_cases")
    _require(splits._evaluation_policy(contract, checked, supplied, evidence.root) == policy,
             "Frozen development policy cannot be reproduced")
    return policy, checked


def _search(directory, reg, schedule, lifecycle, evidence):
    pack, search_dir = directory.name, directory / "search"
    search, records = prompt_search.verify(search_dir, root=evidence.root)
    evidence.bind(search_dir / "search-registration.json")
    for relative, digest in search["dataset"]["native_source_sha256"].items():
        evidence.bind(relative, digest)
    evidence.bind(search["dataset"]["path"], search["dataset"]["sha256"])
    baseline = _captures(directory / "optimizer_incumbent", records, schedule["optimizer_repeats"],
                         reg["target"], pack, evidence, after=lifecycle["ready"],
                         before=lifecycle["admission_deadline"], strict=True)
    stored = evidence.read(search_dir / "optimizer-baseline.json")
    ordered = prompt_search._observations(baseline, records, search)
    search_sha = evidence.bind(search_dir / "search-registration.json")
    _require(stored == {"registration_sha256":search_sha, "rows":ordered}, "Optimizer baseline receipt changed")
    request = evidence.read(search_dir / "proposer-request.json")
    _require(request == prompt_search._request(search, records, ordered, search_sha), "Proposer request is not optimizer-only")
    response = evidence.read(search_dir / "proposer-response.json")
    intent = evidence.read(search_dir / "proposer.intent.json")
    _require(intent.get("request_sha256") == evidence.bind(search_dir / "proposer-request.json")
             and intent.get("proposer") == search["proposer"]
             and response.get("request_sha256") == intent["request_sha256"]
             and response.get("model_requested") == search["proposer"]["deployment"]
             and response.get("settings") == search["proposer"]["settings"]
             and not prompt_search._operational_failures(response), "Proposer identity, response or request changed")
    before = evidence.read(search_dir / "proposer-before.json")
    after = evidence.read(search_dir / "proposer-after.json")
    for observation in (before, after):
        _require(observation.get("observation_sha256") == r0.canonical_hash({k:v for k,v in observation.items() if k != "observation_sha256"})
                 and observation.get("deployment") == search["proposer"]["deployment"]
                 and observation.get("model_name") == search["proposer"]["model"]
                 and observation.get("model_version") == search["proposer"]["version"]
                 and observation.get("model_format") == "OpenAI"
                 and observation.get("sku") == reg["proposer"]["sku"]
                 and observation.get("account_sha256") == lifecycle["proposer"]["account_sha256"]
                 and observation.get("created_at") == lifecycle["proposer"]["created_at"]
                 and observation.get("provisioning_state") == "Succeeded", "Proposer observation changed")
    _require(intent.get("deployment_identity_sha256") == before["observation_sha256"]
             and r1.timestamp(lifecycle["proposer"]["accepted_at"]) <= r1.timestamp(before["checked_at"])
             <= r1.timestamp(intent["at"]) <= r1.timestamp(response["started_at"])
             <= r1.timestamp(response["finished_at"]) <= r1.timestamp(after["checked_at"])
             <= lifecycle["proposer_absent"]
             and {k:v for k,v in before.items() if k not in {"checked_at","observation_sha256"}}
                 == {k:v for k,v in after.items() if k not in {"checked_at","observation_sha256"}},
             "Proposer incarnation changed during inference")
    frozen = evidence.read(search_dir / "candidates.json")
    parsed = json.loads(response["output"], object_pairs_hook=_unique)
    candidates = parsed.get("candidates", [])
    _require(set(parsed) == {"candidates"} and len(candidates) == 3
             and all(set(c) == {"id","suffix"} and isinstance(c["suffix"],str)
                     and bool(c["suffix"].strip()) and len(c["suffix"]) <= 4096 for c in candidates)
             and sorted(c["id"] for c in candidates) == list(prompt_search.CANDIDATE_IDS)
             and len({c["suffix"].strip() for c in candidates}) == 3, "Frozen proposer batch is invalid")
    expected = {"registration_sha256":search_sha, "request_sha256":intent["request_sha256"],
                "response_sha256":evidence.bind(search_dir / "proposer-response.json"),
                "frozen_at":frozen["frozen_at"], "candidates":sorted(candidates,key=lambda c:c["id"])}
    expected["batch_sha256"] = r0.canonical_hash(expected)
    _require(frozen == expected and max(r1.timestamp(row["finished_at"]) for row in baseline)
             <= r1.timestamp(intent["at"]) <= r1.timestamp(response["started_at"])
             <= r1.timestamp(response["finished_at"]) <= r1.timestamp(frozen["frozen_at"])
             <= lifecycle["proposer_absent"], "Frozen proposal binding or chronology changed")
    selection = evidence.read(search_dir / "optimizer-selection.json")
    outcomes, packages = [], {}
    for candidate in frozen["candidates"]:
        name = candidate["id"]
        inputs = r1.with_suffix(records, candidate["suffix"])
        rows = _captures(directory / ("optimizer_" + name), inputs, schedule["optimizer_repeats"],
                         reg["target"], pack, evidence, after=r1.timestamp(frozen["frozen_at"]),
                         before=lifecycle["admission_deadline"], strict=False)
        relative = f"optimizer-captures/{name}.json"
        receipt = evidence.read(search_dir / relative)
        _require(receipt == {"candidate_id":name, "registration_sha256":search_sha,
                            "candidates_sha256":evidence.bind(search_dir / "candidates.json"), "rows":rows},
                 "Optimizer aggregate differs from raw captures")
        outcome = prompt_search._candidate_outcome(rows, inputs, search, after=frozen["frozen_at"])
        _require(outcome["status"] == "complete", "All optimizer arms must be complete")
        outcomes.append({"candidate_id":name, "capture_receipt":{"path":relative,
            "sha256":evidence.bind(search_dir / relative), "rows_sha256":r0.canonical_hash(rows)}, **outcome})
        packages[name] = r1.package(pack, inputs, reg)
    ranked = sorted(outcomes, key=lambda x:(-x["mean"],x["candidate_id"]))
    winner = next(c for c in candidates if c["id"] == ranked[0]["candidate_id"])
    ranking = [{"candidate_id":x["candidate_id"], "observations":x["observations"], "mean":x["mean"],
                "schema_validity":x["schema_validity"], "operational_failure_observations":x["operational_failure_observations"],
                "operational_failure_counts":x["operational_failure_counts"], "rows_sha256":x["capture_receipt"]["rows_sha256"]}
               for x in ranked]
    _require(selection.get("winner") == winner and selection.get("candidate_outcomes") == outcomes
             and selection.get("ranking") == ranking and selection.get("split") == "optimizer"
             and selection.get("decision") == "optimizer_selection_only" and selection.get("promotion_authorized") is False
             and selection.get("registration_sha256") == search_sha
             and selection.get("candidates_sha256") == evidence.bind(search_dir / "candidates.json")
             and selection.get("optimizer_error_rule") == reg["optimizer_error_rule"], "Optimizer selection cannot be reproduced")
    events = _ledger(search_dir, evidence)
    _require([e.get("attempt_id") for e in events] == ["calibration-optimizer-" + x for x in prompt_search.CANDIDATE_IDS],
             "Unexpected optimizer ledger history")
    for event, outcome in zip(events, outcomes, strict=True):
        name = outcome["candidate_id"]
        _require(event.get("kind") == "optimizer" and event.get("package") == packages[name]
                 and event.get("candidate_outcome") == outcome
                 and event.get("configuration") == {"optimizer_error_rule":reg["optimizer_error_rule"],
                     "selection_sha256":evidence.bind(search_dir / "optimizer-selection.json")}
                 and event.get("decision") == ("optimizer_selected" if name == winner["id"] else "optimizer_not_selected"),
                 "Optimizer ledger differs from independently reproduced search")
    return winner, r1.timestamp(events[-1]["recorded_at_utc"])


def _measurement(event, directory, expected_arm, contract, policy, evidence, *, candidate=None):
    snapshot = hillclimb._measurement(event, directory)
    evidence.bind(directory / event["measurement_source"]["path"], event["measurement_source"]["sha256"])
    configuration = event["configuration"]
    _require(snapshot.get("incumbent") == expected_arm and snapshot.get("split_contract") == contract
             and snapshot.get("configuration") == configuration and configuration.get("policy") == policy
             and configuration.get("split_contract_sha256") == r0.canonical_hash({k:v for k,v in contract.items() if k != "contract_sha256"})
             and configuration.get("incumbent_package") == expected_arm["package"], "Ledger measurement package or inputs changed")
    if candidate is not None:
        _require(snapshot.get("candidate") == candidate and configuration.get("candidate_package") == candidate["package"]
                 and configuration.get("rung") == "prompt", "Development candidate differs from optimizer winner")
    return snapshot


def validate_r1_headroom(calibration, pack, rung, *, root=ROOT):
    """Return a deterministic, hash-bound offline prerequisite for future training."""
    _require((pack, rung) in SLOTS, "Unsupported training pack or rung")
    evidence = Evidence(root)
    out = evidence.path(calibration)
    _require(out.is_relative_to(evidence.root / "outputs"), "Admission requires original local capture evidence")
    reg, scheduled, plan = _registered(out, evidence)
    reg = {**reg, "target":plan.target}
    schedule = scheduled["schedule"]
    _require(pack in schedule["selected_packs"], "Pack has no valid R1 admission path")
    summary = evidence.read(out / "summary.json")
    _require(summary.get("status") == "complete" and summary.get("final_comparison") is False
             and summary.get("training_submissions") == 0 and summary.get("registration_sha256") == reg["registration_sha256"]
             and set(summary.get("packs", {})) == set(schedule["selected_packs"]), "Complete R1 calibration summary required")
    for selected in schedule["selected_packs"]:
        disposition = evidence.read(out / selected / "disposition.json")
        _require(disposition == summary["packs"][selected] and disposition.get("status") == "complete"
                 and disposition.get("training_authorized") is False, "R1 pack is incomplete")
    lifecycle = _cleanup(out, reg, plan, evidence)
    lifecycle["admission_deadline"] -= timedelta(seconds=schedule["cleanup_reserve_seconds"])
    lifecycle["admission_deadline"] = min(lifecycle["admission_deadline"], lifecycle["absent"])
    directory = out / pack
    events = _ledger(directory, evidence)
    ids = ["calibration-R1-incumbent", "calibration-R1-prompt", "calibration-R1-fresh-sft"]
    if pack.endswith("code"):
        ids.append("calibration-R1-fresh-rft")
    _require([e.get("attempt_id") for e in events] == ids, "Fresh R1 history is missing, stale or has subsequent work")
    contract = evidence.read(r0.contract_path(pack))
    records, dataset = references._development(pack, evidence.root)
    for relative, digest in dataset["native_source_sha256"].items():
        evidence.bind(relative, digest)
    evidence.bind(dataset["path"], dataset["sha256"])
    policy, checked = _policy(directory, contract, evidence)
    evidence.bind(directory / "evaluation-policy.json", reg["policies"][pack])
    winner, search_finished = _search(directory, reg, schedule, lifecycle, evidence)
    challenger = r1.with_suffix(records, winner["suffix"])
    repeats = scheduled["assessment"]["packs"][pack]["development_repeats"]
    left = _captures(directory / "development_incumbent", records, repeats, plan.target, pack, evidence,
                     after=search_finished, before=lifecycle["admission_deadline"], strict=True)
    right = _captures(directory / "development_selected_candidate", challenger, repeats, plan.target, pack, evidence,
                      after=max(r1.timestamp(row["finished_at"]) for row in left), before=lifecycle["admission_deadline"], strict=False)
    base_arm, candidate_arm = (r1.arm(pack, inputs, rows, reg, contract) for inputs, rows in ((records,left),(challenger,right)))
    base, development = events[:2]
    _measurement(base, directory, base_arm, contract, policy, evidence)
    dev_snapshot = _measurement(development, directory, base_arm, contract, policy, evidence, candidate=candidate_arm)
    sampling = {key:policy[key] for key in ("seed","n_resamples")}
    head_args = {key:policy[key] for key in ("quality_target","pass_threshold", "seed","n_resamples")}
    measurements = r1.comparison_measurements(left, right, plan)
    expected_sla = {**measurements["sla"], **policy["sla"]}
    _require(dev_snapshot.get("fsi") == measurements["fsi"] and dev_snapshot.get("sla") == expected_sla,
             "Development operational or SLA evidence changed")
    reproduced = {"G1":gates.gate1(_observations(left), **head_args),
        "G2":gates.gate2(_observations(left), _observations(right), agent=policy["agent"], minimum_gain=policy["minimum_gain"], **sampling),
        "G3":gates.gate3(_observations(left), _observations(right), slice_cases=policy["slice_cases"], pass_threshold=policy["pass_threshold"]),
        "G4":gates.gate4(**measurements["fsi"], escalation_flags=policy["escalation_flags"]),
        "G5":gates.gate5(**expected_sla)}
    decision = gates.decision(reproduced, training=False)
    _require(base.get("package") == base_arm["package"] and base.get("kind") == "baseline"
             and base["configuration"].get("rft", False) is False
             and base.get("decision") == "baseline" and base.get("gates",{}).get("G1") == reproduced["G1"]
             and development.get("kind") == "development" and development.get("package") == candidate_arm["package"]
             and all(development.get("gates",{}).get(k) == v for k,v in reproduced.items())
             and all(development.get(k) == v for k,v in decision.items())
             and r1.timestamp(development["recorded_at_utc"]) >= max(r1.timestamp(row["finished_at"]) for row in right),
             "Development promotion cannot be reproduced")
    suffix = winner["suffix"] if decision["decision"] == "promote" else ""
    current = challenger if suffix else records
    fresh = _captures(directory / "fresh_training_admission_G1", current, repeats, plan.target, pack, evidence,
                      after=r1.timestamp(development["recorded_at_utc"]), before=lifecycle["admission_deadline"], strict=True)
    current_arm = r1.arm(pack, current, fresh, reg, contract)
    heads = []
    for event in events[2:]:
        rft = event["attempt_id"].endswith("-rft")
        _measurement(event, directory, current_arm, contract, policy, evidence)
        gate = gates.gate1(_observations(fresh), rft=rft, **head_args)
        _require(event.get("kind") == "baseline" and event.get("decision") == "baseline"
                 and event.get("package") == current_arm["package"] and event["configuration"].get("rft",False) == rft
                 and event.get("gates") == {"G1":gate}
                 and r1.timestamp(event["recorded_at_utc"]) >= max(r1.timestamp(row["finished_at"]) for row in fresh),
                 "Fresh G1 cannot be independently reproduced")
        heads.append({"rft":rft, "event_id":event["event_id"], "G1":gate})
    disposition = summary["packs"][pack]
    _require(disposition.get("optimizer_winner") == winner["id"] and disposition.get("development_decision") == decision["decision"]
             and disposition.get("fresh_G1") == heads and disposition.get("fresh_G1_operational_failures") == 0,
             "Pack summary differs from raw R1 evidence")
    selected = next(h for h in heads if h["rft"] == (rung == "rft"))
    _require(selected["G1"]["passed"] is True, "Fresh G1 fails for the requested training rung")
    evidence.recheck()
    receipt = {"schema_version":1, "task":"T90", "status":"offline_admissible", "execution_enabled":False,
        "calibration":out.relative_to(evidence.root).as_posix(), "pack":pack, "rung":rung, "adapter_slot":SLOTS[pack,rung],
        "registration_sha256":reg["registration_sha256"], "base_model_pin":r0.BASE, "incumbent_package":current_arm["package"],
        "prompt_suffix":suffix, "optimizer_winner":winner["id"], "development_decision":decision["decision"],
        "headroom_event_id":selected["event_id"], "G1":selected["G1"], "fresh_G1_all_rungs":heads,
        "contract_sha256":checked["contract_sha256"], "evidence_sha256":dict(sorted(evidence.bindings.items())),
        "validator_sha256":r0.sha(Path(__file__)),
        "missing_live_requirements":["training data and recipe freeze", "both resource queues and identity", "RFT service grader parity when applicable",
            "spend and resource records", "independent finite job guard", "G7 before journalled uploads and submission"]}
    receipt["receipt_sha256"] = r0.canonical_hash(receipt)
    return receipt


def verify_receipt(receipt, *, root=ROOT):
    _require(receipt.get("receipt_sha256") == r0.canonical_hash({k:v for k,v in receipt.items() if k != "receipt_sha256"}),
             "Admission receipt hash changed")
    _require(validate_r1_headroom(receipt["calibration"], receipt["pack"], receipt["rung"], root=root) == receipt,
             "Admission receipt no longer reproduces")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--calibration", type=Path, required=True)
    parser.add_argument("--pack", choices=r0.PACKS, required=True)
    parser.add_argument("--rung", choices=("sft","rft"), required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    receipt = validate_r1_headroom(args.calibration, args.pack, args.rung, root=args.root)
    if args.out:
        destination = Evidence(args.root).path(args.out)
        _require(destination.is_relative_to(Path(args.root).resolve() / "outputs"), "Offline receipts belong under outputs")
        r0.freeze(destination, receipt)
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
