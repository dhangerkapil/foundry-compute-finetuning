"""Fresh-run-only HC4 prompt calibration on one bounded Managed Compute target.

Prepare from an independently verified R0 schedule, commit the registration,
start ``guard`` in a separate durable job, then ``capture``. No sealed split or
training operation is exposed. Calibration promotions are not final evidence.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import is_dataclass, replace
from datetime import UTC, datetime, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time
from types import SimpleNamespace

from labs.hc4 import r0, prompt_search, r1_schedule, r1_startup, references
from fsi_ft import hillclimb, managed, splits
from fsi_ft.content_safety import summarize as safety_summary
from fsi_ft.gates import require_billable
from fsi_ft.ledger import ExperimentLedger

ROOT = r0.ROOT
SOURCES = tuple(sorted(set(r0.SOURCES) | {
    "labs/hc4/r1.py", "labs/hc4/r1_startup.py", "labs/hc4/r1_worker.py", "labs/hc4/prompt_search.py", "labs/hc4/r1_schedule.py",
    "labs/hc4/references.py", "harness/fsi_ft/deploy.py", "harness/fsi_ft/stats.py",
    "setup/requirements.txt"}))
PROPOSER_SETTINGS = {"reasoning_effort": "low", "max_completion_tokens": 4096}
GUARD_FRESH_SECONDS = 90


def read(path):
    return prompt_search._read(path)


def folder(path, root=ROOT):
    return prompt_search._folder(path, root)


def timestamp(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("A timezone-aware timestamp is required")
    return result


def proposer_settings(settings, name):
    if is_dataclass(settings):
        # Settings.account_resource_id is a computed property, absent from
        # vars(settings). Preserve the type and its identity properties.
        return replace(settings, frontier_deployment=name)
    return SimpleNamespace(**{**vars(settings), "frontier_deployment": name})


def validate_proposer(spec):
    if (not isinstance(spec, dict) or spec.get("mode") not in {"existing", "owned"}
            or spec.get("model") != "gpt-5.4" or spec.get("settings") != PROPOSER_SETTINGS
            or not isinstance(spec.get("version"), str) or not spec["version"].strip()
            or not isinstance(spec.get("deployment"), str)
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", spec["deployment"])
            or spec.get("sku", {}).get("name") != "GlobalStandard"
            or type(spec.get("sku", {}).get("capacity")) is not int or spec["sku"]["capacity"] <= 0):
        raise ValueError("An explicit GPT-5.4 GlobalStandard proposer identity is required")
    if spec["mode"] == "owned" and not managed.NAME_RE.fullmatch(spec["deployment"]):
        raise ValueError("Owned proposer needs a unique workshop deployment name")
    if spec["mode"] == "existing":
        observation = spec.get("observation") or {}
        if (observation.get("deployment") != spec["deployment"]
                or observation.get("model_name") != spec["model"]
                or observation.get("model_version") != spec["version"]
                or observation.get("model_format") != "OpenAI"
                or observation.get("sku") != spec["sku"]
                or observation.get("provisioning_state") != "Succeeded"
                or observation.get("observation_sha256") != r0.canonical_hash({k: v for k, v in observation.items() if k != "observation_sha256"})):
            raise ValueError("Existing proposer needs its matching observed resource identity")
        timestamp(observation["checked_at"])
    return spec


def proposer_body(spec):
    return {"sku": spec["sku"], "tags": {"workshop": "fsi-ft", "owner-task": "T90"},
            "properties": {"model": {"format": "OpenAI", "name": spec["model"], "version": spec["version"]},
                           "versionUpgradeOption": "NoAutoUpgrade"}}


def calibration_template_match(scheduled, observation, root):
    paths = [p for p in scheduled["assessment"]["evidence_sha256"] if p.endswith("/template-observation.json")]
    if len(paths) != 1:
        raise ValueError("Schedule must bind exactly one R0 template observation")
    previous = read(Path(root) / paths[0])
    return r0.template_identity.compare(previous, observation, served_template=r0.TEMPLATE)


def prepare(out, schedule_path, *, target, proposer, template_observation, root=ROOT, coordination_root=None,
            startup_policy=None):
    """Offline registration. Every source and input is frozen before either create."""
    root, out = Path(root).resolve(), folder(out, root)
    coordination = Path(coordination_root or root).resolve()
    if not root.is_relative_to(coordination):
        raise ValueError("Coordination must use this root or its containing project")
    schedule_path = Path(schedule_path).resolve()
    scheduled = r1_schedule.verify(schedule_path, root=root)
    schedule = scheduled["schedule"]
    if (schedule.get("status") != "fits_offline" or schedule.get("fits") is not True
            or not schedule["selected_packs"]):
        raise ValueError("A fitting, nonempty measured R1 schedule is required")
    validate_proposer(proposer)
    if proposer["mode"] == "owned" and schedule["proposer_provisioning_seconds"] < 600:
        raise ValueError("An owned proposer requires at least 600 seconds of provisioning reserve")
    if not 0 < schedule["proposer_calls"] == len(schedule["selected_packs"]):
        raise ValueError("Schedule must include one proposer call for each pack")
    plan = managed.ServingPlan.from_dict({"target": target, "base_model": r0.BASE, "template": r0.TEMPLATE,
        "adapters": [], "owner_task": "T90", "lifetime_minutes": schedule["lifetime_minutes"],
        "max_usd": 64, "usd_per_gpu_hour": 7.91, "reasoning": {target: "low"}})
    if target in {"fsi-hc4-r0-90a", "fsi-hc4-r0-90b"} or target == proposer["deployment"]:
        raise ValueError("R1 requires a new target name distinct from the proposer")
    observation = read(template_observation) if isinstance(template_observation, (str, Path)) else deepcopy(template_observation)
    r0.validate_template_observation(observation)
    comparison = calibration_template_match(scheduled, observation, root)
    r0.freeze(out / "r1-schedule.json", scheduled)
    r0.freeze(out / "serving-plan.json", plan.to_dict())
    r0.freeze(out / "target-create-request.json", plan.target_body())
    r0.freeze(out / "template-observation.json", observation)
    policies = {}
    search_specs = {}
    for pack in schedule["selected_packs"]:
        paths = [p for p in scheduled["assessment"]["evidence_sha256"] if p.endswith("/" + pack + "/evaluation-policy.json")]
        if len(paths) != 1:
            raise ValueError("Schedule must bind one R0 policy per selected pack")
        policy = read(root / paths[0])
        if policy["escalation_flags"]["applicable"]:
            raise ValueError("R1 currently requires a frozen no-escalation-flags contract")
        r0.freeze(out / pack / "evaluation-policy.json", policy)
        policies[pack] = r0.sha(out / pack / "evaluation-policy.json")
        request_proposer = {k: deepcopy(proposer[k]) for k in ("model", "version", "deployment", "settings")}
        prompt_search.register(out / pack / "search", pack, model=target, version="7", proposer=request_proposer,
            repeat_ids=[str(i) for i in range(1, schedule["optimizer_repeats"] + 1)], root=root)
        search_specs[pack] = r0.sha(out / pack / "search/search-registration.json")
    reg = {"schema_version": 1, "task": "T90", "stage": "R1-calibration", "execution_enabled": True,
        "coordination_root": str(coordination),
        "schedule_sha256": r0.sha(out / "r1-schedule.json"), "plan_sha256": r0.sha(out / "serving-plan.json"),
        "proposer": deepcopy(proposer), "proposer_create_request": proposer_body(proposer),
        "calibration_template_comparison": comparison,
        "policies": policies, "search_registrations": search_specs,
        "create_request": {"file": "target-create-request.json", "file_sha256": r0.sha(out / "target-create-request.json"),
                           "body_sha256": r0.canonical_hash(plan.target_body())},
        "template_identity": {"template_uri": r0.TEMPLATE, "expected_version": r0.EXPECTED_TEMPLATE_VERSION,
            "observation_file": "template-observation.json", "observation_sha256": r0.sha(out / "template-observation.json"),
            "properties_sha256": observation["properties_sha256"], "server_enforced_pin": False,
            "limitation": r0.template_identity.LIMITATION},
        "settings": r0.SETTINGS, "sdk_retries": 0, "timeout_seconds": 120,
        "optimizer_error_rule": prompt_search.OPTIMIZER_ERROR_RULE,
        "development_errors": "Retain raw score; block promotion via G4 and strict headroom; no retry",
        "fresh_G1": "Complete current-incumbent development, strict operational validity; SFT and RFT separately",
        "cost_policy": "Conservative per-accepted estimate: entire registered GPU envelope plus 0.05 USD safety per observation, divided by correct candidate observations; this is not billed cost",
        "source_sha256": {p: r0.sha(root / p) for p in SOURCES}}
    if startup_policy is not None:
        reg["startup_policy"] = deepcopy(r1_startup.validate_policy(startup_policy))
    reg["registration_sha256"] = r0.canonical_hash(reg)
    r0.freeze(out / "registration.json", reg)
    return reg


def verify(out, *, root=ROOT):
    root, out = Path(root).resolve(), folder(out, root)
    reg = read(out / "registration.json")
    if (reg.get("registration_sha256") != r0.canonical_hash({k: v for k, v in reg.items() if k != "registration_sha256"})
            or reg.get("task") != "T90" or reg.get("stage") != "R1-calibration" or reg.get("execution_enabled") is not True
            or reg.get("settings") != r0.SETTINGS or reg.get("timeout_seconds") != 120 or reg.get("sdk_retries") != 0
            or reg.get("optimizer_error_rule") != prompt_search.OPTIMIZER_ERROR_RULE
            or reg.get("source_sha256") != {p: r0.sha(root / p) for p in SOURCES}
            or reg.get("schedule_sha256") != r0.sha(out / "r1-schedule.json")
            or reg.get("plan_sha256") != r0.sha(out / "serving-plan.json")):
        raise ValueError("R1 registration, settings or frozen sources changed")
    scheduled = r1_schedule.verify(out / "r1-schedule.json", root=root)
    schedule = scheduled["schedule"]
    plan = managed.ServingPlan.load(out / "serving-plan.json")
    if (not schedule["fits"] or schedule["status"] != "fits_offline" or plan.base_model != r0.BASE
            or plan.template != r0.TEMPLATE or plan.adapters or plan.owner_task != "T90"
            or plan.lifetime_minutes != schedule["lifetime_minutes"]
            or set(reg["policies"]) != set(schedule["selected_packs"])
            or set(reg["search_registrations"]) != set(schedule["selected_packs"])):
        raise ValueError("R1 schedule, serving identity or pack selection changed")
    validate_proposer(reg["proposer"])
    if "startup_policy" in reg:
        r1_startup.validate_policy(reg["startup_policy"])
    if not root.is_relative_to(Path(reg["coordination_root"]).resolve()):
        raise ValueError("Registered coordination root no longer contains this source snapshot")
    if reg["proposer_create_request"] != proposer_body(reg["proposer"]):
        raise ValueError("Proposer create request changed")
    if reg["proposer"]["mode"] == "owned" and schedule["proposer_provisioning_seconds"] < 600:
        raise ValueError("Owned proposer provisioning time was not registered")
    observation = r0.bound_template_observation(out, reg, required=True)
    if calibration_template_match(scheduled, observation, root) != reg["calibration_template_comparison"]:
        raise ValueError("R1 observed template no longer matches R0 calibration")
    r0.bound_create_request(out, reg, plan)
    for pack in schedule["selected_packs"]:
        if (r0.sha(out / pack / "evaluation-policy.json") != reg["policies"][pack]
                or r0.sha(out / pack / "search/search-registration.json") != reg["search_registrations"][pack]):
            raise ValueError("Pack policy or optimizer registration changed")
        search, _ = prompt_search.verify(out / pack / "search", root=root)
        expected = {k: reg["proposer"][k] for k in ("model", "version", "deployment", "settings")}
        if search["model_requested"] != plan.target or search["proposer"] != expected:
            raise ValueError("Search names another target or proposer")
    return reg, scheduled, plan


def runtime_verify(out, role, *, root=ROOT, sleep=time.sleep):
    """Retain the complete independent verifier and bound its cloud admission."""
    path = Path(out) / "registration.json"
    initial = read(path) if path.exists() else {}
    startup = None
    if "startup_policy" in initial:
        startup = r1_startup.Startup(out, initial, role, sleep=sleep)
    try:
        result = verify(out, root=root)
        if startup:
            startup.verified(result[0])
        return (*result, startup)
    except BaseException as exc:
        if startup:
            startup.failed(exc)
        raise


def fresh_claim(out, reg):
    """Exclusively claim before cloud clients; no replay or capture resume route."""
    out = Path(out)
    if (out / "lifecycle.json").exists() or any(out.rglob("*.intent.json")):
        raise ValueError("R1 has prior operation evidence; reconcile it before a new registered successor")
    with (out / "capture-claim.json").open("x", encoding="utf-8") as stream:
        json.dump({"at": r0.stamp(), "pid": os.getpid(), "registration_sha256": reg["registration_sha256"]}, stream)
        stream.flush()
        os.fsync(stream.fileno())


def require_guard(out, reg, *, now=None):
    if (Path(out) / "guard-result.json").exists():
        raise ValueError("Independent guard has already stopped")
    guard = read(Path(out) / "guard-heartbeat.json")
    age = ((now or datetime.now(UTC)) - timestamp(guard["at"])).total_seconds()
    if (guard.get("registration_sha256") != reg["registration_sha256"]
            or guard.get("pid") == os.getpid() or type(guard.get("pid")) is not int
            or not 0 <= age <= GUARD_FRESH_SECONDS or guard.get("status") != "watching"):
        raise ValueError("A separate fresh guard heartbeat is required")


def with_suffix(records, suffix):
    changed = deepcopy(records)
    if suffix:
        for row in changed:
            if [m["role"] for m in row["messages"]] != ["system", "user"]:
                raise ValueError("Expected native system and user messages")
            row["messages"][0]["content"] += "\n\n" + suffix
            row["binding_sha256"] = r0.canonical_hash({k: v for k, v in row.items() if k != "binding_sha256"})
    return changed


def complete_rows(rows, records, repeats, model):
    expected = {(r["case_id"], str(i)): r for r in records for i in range(1, repeats + 1)}
    seen = set()
    for row in rows:
        key = (row.get("case_id"), row.get("repeat_id"))
        if key not in expected or key in seen:
            raise ValueError("Foreign or duplicate capture ordinal")
        record = expected[key]
        if (row.get("record_sha256") != record["binding_sha256"] or row.get("model_requested") != model
                or row.get("settings") != r0.SETTINGS
                or row.get("row_sha256") != r0.canonical_hash({k: v for k, v in row.items() if k != "row_sha256"})):
            raise ValueError("Capture prompt, model, settings or hash changed")
        seen.add(key)
    if seen != set(expected):
        raise ValueError("Incomplete capture ordinals")


def operational_failures(rows):
    return sum(bool(prompt_search._operational_failures(row)) for row in rows)


def package(pack, records, reg):
    return {"model": "gpt-oss-120b", "version": "7",
        "prompt_hash": r0.canonical_hash(sorted({m["content"] for r in records for m in r["messages"] if m["role"] == "system"})),
        "reasoning_setting": "low", "adapter_id": None, "job_id": None,
        "hyperparameters": r0.SETTINGS, "grader_version": reg["source_sha256"]["labs/hc4/r0.py"]}


def arm(pack, records, rows, reg, contract):
    return {"package": package(pack, records, reg), "metric": r0.metric(pack), "split": "development",
        "split_sha256": contract["splits"]["development"]["sha256"],
        "observations": [{k: row[k] for k in ("case_id", "repeat_id", "score")} for row in rows]}


def p95(rows):
    values = [row.get("latency_seconds") for row in rows]
    if not values or any(type(v) not in (float, int) or not math.isfinite(v) or v < 0 for v in values):
        return None
    return sorted(values)[math.ceil(len(values) * .95) - 1]


def comparison_measurements(left, right, plan):
    failures = operational_failures(left) + operational_failures(right)
    accepted = sum(row["score"] == 1 and row["schema_valid"] and not prompt_search._operational_failures(row) for row in right)
    cost = (plan.estimate_usd() + .05 * len(right)) / accepted if accepted else None
    return {"fsi": {"incumbent_schema_validity": sum(r["schema_valid"] for r in left) / len(left),
                    "candidate_schema_validity": sum(r["schema_valid"] for r in right) / len(right),
                    "unhandled_errors": failures,
                    "content_safety_passed": safety_summary(left + right)["content_safety_passed"]},
            "sla": {"cost_per_accepted_usd": cost, "latency_p95_seconds": p95(right),
                    "incumbent_latency_p95_seconds": p95(left)}}


def record_search_outcomes(search_dir, pack, selection, reg, *, root=ROOT):
    """Separate optimizer ledger, so optimizer rows never become development evidence."""
    contract = read(Path(root) / r0.contract_path(pack))
    hashes = {key: contract.get("splits", {}).get(key, {}).get("sha256")
              for key in ("optimizer", "train", "validation", "development", "sealed_final")}
    ledger = ExperimentLedger(search_dir)
    for result in selection["candidate_outcomes"]:
        name = result["candidate_id"]
        records = prompt_search.candidate_records(search_dir, name, root=root)
        ledger.append({"attempt_id": "calibration-optimizer-" + name, "kind": "optimizer",
            "package": package(pack, records, reg), "split_hashes": hashes,
            "configuration": {"optimizer_error_rule": reg["optimizer_error_rule"],
                              "selection_sha256": r0.sha(Path(search_dir) / "optimizer-selection.json")},
            "metrics": {"primary": {"name": r0.metric(pack), "value": result["mean"],
                                   "n": len(records), "split": "optimizer", "status": result["status"]}},
            "cost": {}, "latency": {}, "gates": {}, "candidate_outcome": result,
            "decision": "optimizer_selected" if (selection.get("winner") or {}).get("id") == name else "optimizer_not_selected",
            "reason": "Calibration optimizer result only; never a development promotion or training authorization"})


def record_search_failure(search_dir, pack, reg, error_type, *, root=ROOT):
    """Retain an unsuccessful first proposer or incomplete arm as a ledger outcome."""
    records = r0.load_records(pack, split="optimizer", root=root)
    contract = read(Path(root) / r0.contract_path(pack))
    hashes = {key: contract.get("splits", {}).get(key, {}).get("sha256")
              for key in ("optimizer", "train", "validation", "development", "sealed_final")}
    receipts = {path.name: r0.sha(path) for path in Path(search_dir).glob("*.json")}
    ExperimentLedger(search_dir).append({"attempt_id": "calibration-search-failed", "kind": "optimizer",
        "package": package(pack, records, reg), "split_hashes": hashes,
        "configuration": {"optimizer_error_rule": reg["optimizer_error_rule"], "receipts_sha256": receipts},
        "metrics": {}, "cost": {}, "latency": {}, "gates": {}, "decision": "search_failed",
        "reason": "Calibration search stopped; retain first responses and unknown dispatches, never retry automatically",
        "error_type": error_type})


class Proposer:
    """One existing or uniquely created deployment; accepted incarnation required for delete."""
    def __init__(self, settings, spec, path, registry, *, clock=lambda: datetime.now(UTC), sleep=time.sleep):
        self.settings, self.spec, self.path, self.registry = settings, spec, Path(path), Path(registry)
        self.clock, self.sleep = clock, sleep
        self.receipt = read(path) if self.path.exists() else {"mode": spec["mode"], "deployment": spec["deployment"],
            "account_sha256": hashlib.sha256(settings.account_resource_id.encode()).hexdigest(), "status": "planned"}
        if (self.receipt["deployment"] != spec["deployment"] or self.receipt["mode"] != spec["mode"]
                or self.receipt["account_sha256"] != hashlib.sha256(settings.account_resource_id.encode()).hexdigest()):
            raise ValueError("Proposer receipt belongs to another operation")

    def save(self):
        managed.write_json(self.path, self.receipt)

    def get(self):
        from fsi_ft import deploy
        try:
            return deploy.get_deployment(self.settings, self.spec["deployment"], timeout=60)
        except deploy.ArmError as exc:
            if exc.not_found:
                return None
            raise

    def identity(self, live):
        return references.identity_from_resource(live, proposer_settings(self.settings, self.spec["deployment"]))

    def matches(self, live):
        props = (live or {}).get("properties") or {}
        model = props.get("model") or {}
        return (all(model.get(k) == v for k, v in proposer_body(self.spec)["properties"]["model"].items())
                and all((live.get("sku") or {}).get(k) == v for k, v in self.spec["sku"].items()))

    def owned(self, live):
        if not self.receipt.get("accepted_at") or not self.matches(live):
            return False
        when = managed.created_at(live)
        if not when:
            return False
        observed = self.receipt.get("created_at")
        if observed:
            return when == observed
        return (timestamp(self.receipt["requested_at"]) - managed.CLOCK_SKEW <= timestamp(when)
                <= timestamp(self.receipt["accepted_at"]) + managed.CLOCK_SKEW)

    def mark(self, status):
        from fsi_ft.cleanup import read_registry, _mark
        matches = [r for r in read_registry(self.registry) if r.name == self.spec["deployment"] and r.type == "deployment"
                   and r.owner_task == "T90" and r.created == self.receipt.get("requested_at")
                   and r.delete_by == self.receipt.get("delete_by")]
        if len(matches) != 1:
            raise ValueError("Proposer resource row is missing or ambiguous")
        _mark(self.registry, matches[0], status)

    def start(self, deadline, provisioning_seconds, *, admission_deadline=None):
        from fsi_ft import deploy
        from fsi_ft.cleanup import read_registry, record_resource, DONE
        if self.spec["mode"] == "existing":
            live = self.get()
            actual = self.identity(live or {})
            expected = self.spec["observation"]
            if references._identity(actual, proposer_settings(self.settings, self.spec["deployment"])) != references._identity(expected, proposer_settings(self.settings, self.spec["deployment"])):
                raise ValueError("Existing proposer identity changed")
            self.receipt.update(status="existing_verified", observation=actual)
            self.save()
            return actual
        if self.receipt.get("requested_at") or self.get() is not None:
            raise ValueError("Owned proposer is fresh-name-only; no adoption or second PUT")
        if any(r.name == self.spec["deployment"] and r.type == "deployment" and r.status not in DONE for r in read_registry(self.registry)):
            raise ValueError("Proposer name has another active registry operation")
        admission = min(deadline, admission_deadline or deadline)
        if self.clock() >= admission:
            raise TimeoutError("Proposer create admission deadline expired")
        self.receipt.update(status="create_requested", requested_at=self.clock().isoformat(), delete_by=deadline.isoformat(),
                            request=proposer_body(self.spec))
        self.save()
        record_resource(self.spec["deployment"], "deployment", owner_task="T90", registry=self.registry,
            created=self.receipt["requested_at"], delete_by=self.receipt["delete_by"], status="create_requested")
        try:
            deploy.arm_request(self.settings, "PUT", deploy.account_path(self.settings) + "/deployments/" + self.spec["deployment"],
                               body=self.receipt["request"], timeout=min(60, (admission - self.clock()).total_seconds()))
        except BaseException as exc:
            self.receipt.update(status="create_rejected" if managed.definite_rejection(exc) else "create_outcome_unknown",
                                error_type=type(exc).__name__)
            self.save()
            self.mark(self.receipt["status"])
            raise
        self.receipt.update(accepted_at=self.clock().isoformat(), status="accepted")
        self.save()
        self.mark("active")
        ready_by = min(admission, self.clock() + timedelta(seconds=provisioning_seconds))
        while self.clock() < ready_by:
            live = self.get()
            if live is not None:
                if not self.owned(live):
                    raise managed.OwnershipError("Proposer incarnation differs from its accepted create")
                self.receipt["created_at"] = managed.created_at(live)
                self.save()
                if managed.state_of(live) == "Succeeded":
                    observation = self.identity(live)
                    self.receipt.update(status="ready", observation=observation)
                    self.save()
                    return observation
                if managed.state_of(live) in managed.FAILED:
                    raise RuntimeError("Proposer provisioning failed")
            self.sleep(10)
        raise TimeoutError("Proposer provisioning reserve exhausted")

    def observe(self):
        live = self.get()
        actual = self.identity(live or {})
        expected = self.receipt.get("observation") or self.spec.get("observation")
        settings = proposer_settings(self.settings, self.spec["deployment"])
        if references._identity(actual, settings) != references._identity(expected, settings):
            raise ValueError("Proposer identity changed before or after inference")
        return actual

    def cleanup(self):
        from fsi_ft import deploy
        if self.spec["mode"] == "existing":
            return {"status": "existing_not_owned", "deployment": self.spec["deployment"]}
        if not self.receipt.get("requested_at"):
            return {"status": "no_create"}
        live = self.get()
        if not self.receipt.get("accepted_at"):
            if self.receipt.get("status") == "create_rejected":
                return {"status": "create_rejected", "deployment": self.spec["deployment"]}
            self.receipt.update(status="manual_cleanup_required", possible_orphan={
                "observed_at": self.clock().isoformat(), "observed": "absent" if live is None else "present",
                "reason": "Create outcome unknown; a current absence is not evidence that a pending PUT cannot finish"})
            self.save()
            raise managed.OwnershipError("Proposer create outcome unknown; explicit reconciliation required")
        if live is None:
            self.receipt.update(status="deleted", confirmed_absent_at=self.clock().isoformat())
            self.save()
            self.mark("already_absent")
            return self.receipt
        if not self.owned(live) or (live.get("tags") or {}).get("workshop") != "fsi-ft":
            self.receipt.update(status="manual_cleanup_required", observed_at=self.clock().isoformat())
            self.save()
            raise managed.OwnershipError("Proposer cleanup refused: no accepted matching incarnation")
        self.receipt["created_at"] = managed.created_at(live)
        self.receipt["delete_requested_at"] = self.clock().isoformat()
        self.save()
        deploy.arm_request(self.settings, "DELETE", deploy.account_path(self.settings) + "/deployments/" + self.spec["deployment"], timeout=60)
        until = self.clock() + timedelta(minutes=10)
        while self.clock() < until:
            if self.get() is None:
                self.receipt.update(status="deleted", confirmed_absent_at=self.clock().isoformat())
                self.save()
                self.mark("deleted")
                return self.receipt
            self.sleep(10)
        raise TimeoutError("Proposer deletion has not been confirmed")


def propose(search_dir, proposer, call, *, root=ROOT):
    request = read(search_dir / "proposer-request.json")
    before = proposer.observe()
    r0.freeze(search_dir / "proposer-before.json", before)
    intent = {"at": r0.stamp(), "request_sha256": r0.sha(search_dir / "proposer-request.json"),
              "deployment_identity_sha256": before["observation_sha256"], "proposer": request["proposer"]}
    # Explicit exclusive file, unlike idempotent offline freeze().
    with (search_dir / "proposer.intent.json").open("x", encoding="utf-8") as stream:
        json.dump(intent, stream)
        stream.flush()
        os.fsync(stream.fileno())
    response = {"model_requested": request["proposer"]["deployment"], "settings": request["proposer"]["settings"],
                "request_sha256": intent["request_sha256"], "started_at": r0.stamp()}
    try:
        response.update(call(response["model_requested"], request["messages"], **response["settings"]).to_dict(), error=None)
    except Exception as exc:
        response.update(output=None, error=type(exc).__name__)
    response["finished_at"] = r0.stamp()
    r0.freeze(search_dir / "proposer-response.json", response)
    after = proposer.observe()
    r0.freeze(search_dir / "proposer-after.json", after)
    return prompt_search.freeze_candidates(search_dir, response, root=root)


@contextmanager
def cleanup_lock(out, *, sleep=time.sleep):
    """OS lock is released after a process exit; a stale sentinel cannot strand resources."""
    path = Path(out) / "cleanup.lock"
    stream = path.open("a+b")
    try:
        if path.stat().st_size == 0:
            stream.write(b"0")
            stream.flush()
        while True:
            stream.seek(0)
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                sleep(.2)
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
    finally:
        stream.close()


def cleanup(out, reg, plan, settings, credential, *, root=ROOT):
    """Both owners serialize here and reload current receipt incarnations before deletes."""
    with cleanup_lock(out):
        previous = read(out / "cleanup.json") if (out / "cleanup.json").exists() else None
        if previous and previous.get("complete"):
            return previous
        registry = Path(reg["coordination_root"]) / "evidence/RESOURCES.md"
        errors = []
        try:
            proposer = Proposer(settings, reg["proposer"], out / "proposer-lifecycle.json", registry)
            proposer.cleanup()
        except Exception as exc:
            errors.append({"resource": "proposer", "error_type": type(exc).__name__})
        try:
            serving = managed.ManagedServing(managed.make_backend(settings, credential, "sdk"), plan, settings,
                out / "lifecycle.json", registry=registry)
            serving.teardown()
            managed.write_serving_md(out / "serving.md", plan, serving.receipt)
        except Exception as exc:
            errors.append({"resource": "target", "error_type": type(exc).__name__})
        result = {"complete": not errors, "at": r0.stamp(), "errors": errors}
        # Each attempt remains immutable; summary is only a current view.
        index = len(list(out.glob("cleanup-attempt-*.json"))) + 1
        r0.freeze(out / f"cleanup-attempt-{index:03d}.json", result)
        managed.write_json(out / "cleanup.json", result)
        return result


def guard(out, *, root=ROOT, sleep=time.sleep):
    """Independent cleanup during the reserved window, or immediately when disabled."""
    root, out = Path(root).resolve(), folder(out, root)
    reg, scheduled, plan, startup = runtime_verify(out, "guard", root=root, sleep=sleep)
    from fsi_ft.config import Settings
    settings = Settings.load(root / ".env")
    credential = managed._credential(settings)
    if startup:
        try:
            startup.wait_ready(lambda: r0.enabled(Path(reg["coordination_root"])))
        except BaseException as exc:
            startup.failed(exc)
            raise
    if not startup:
        with (out / "guard-claim.json").open("x", encoding="utf-8") as stream:
            json.dump({"at": r0.stamp(), "pid": os.getpid(), "registration_sha256": reg["registration_sha256"]}, stream)
    start = datetime.now(UTC)
    while True:
        now = datetime.now(UTC)
        if startup:
            startup.heartbeat()
        else:
            managed.write_json(out / "guard-heartbeat.json", {"at": now.isoformat(), "pid": os.getpid(),
                "registration_sha256": reg["registration_sha256"], "status": "watching"})
        if (out / "cleanup.json").exists() and read(out / "cleanup.json").get("complete") is True:
            result = {"status": "complete", "reason": "Capture confirmed target and owned proposer cleanup", "at": r0.stamp()}
            r0.freeze(out / "guard-result.json", result)
            return result
        life = read(out / "lifecycle.json") if (out / "lifecycle.json").exists() else {}
        enabled = r0.enabled(Path(reg["coordination_root"]))
        if not life.get("delete_by"):
            if startup:
                result = startup.retire_without_create(enabled)
                if result is not None:
                    return result
            elif now > start + timedelta(minutes=15) or not enabled:
                result = {"status": "no_target_create", "at": r0.stamp()}
                r0.freeze(out / "guard-result.json", result)
                return result
        elif not enabled or now >= timestamp(life["delete_by"]) - timedelta(seconds=scheduled["schedule"]["cleanup_reserve_seconds"]):
            outcome = cleanup(out, reg, plan, settings, credential, root=root)
            result = {"status": "deleted" if outcome["complete"] else "cleanup_requires_reconciliation",
                      "at": r0.stamp(), "cleanup": outcome, "trigger": "disabled" if not enabled else "cleanup_reserve"}
            r0.freeze(out / "guard-result.json", result)
            return result
        sleep(15)


def capture(out, *, execute=False, approve_billable=False, root=ROOT):
    require_billable(execute=execute, approve_billable=approve_billable)
    root, out = Path(root).resolve(), folder(out, root)
    reg, scheduled, plan, startup = runtime_verify(out, "capture", root=root)
    if not r0.enabled(Path(reg["coordination_root"])):
        raise RuntimeError("AgentBus disabled")
    if startup:
        try:
            startup.wait_ready(lambda: r0.enabled(Path(reg["coordination_root"])))
        except BaseException as exc:
            startup.failed(exc)
            raise
    require_guard(out, reg)
    fresh_claim(out, reg)
    from azure.identity import get_bearer_token_provider
    from fsi_ft.clients import chat, make_client
    from fsi_ft.config import Settings
    from fsi_ft.content_safety import ContentSafety
    settings = Settings.load(root / ".env")
    credential = managed._credential(settings)
    serving = managed.ManagedServing(managed.make_backend(settings, credential, "sdk"), plan, settings,
        out / "lifecycle.json", registry=Path(reg["coordination_root"]) / "evidence/RESOURCES.md", execute=execute, approve_billable=approve_billable)
    proposer = Proposer(settings, reg["proposer"], out / "proposer-lifecycle.json", Path(reg["coordination_root"]) / "evidence/RESOURCES.md")
    schedule = scheduled["schedule"]
    completed_stages, summaries = {}, {}
    score_deadline = None

    def remaining():
        if score_deadline is None:
            raise RuntimeError("No fixed scoring deadline")
        seconds = (score_deadline - datetime.now(UTC)).total_seconds()
        if seconds <= 0:
            raise TimeoutError("R1 scoring admission deadline expired")
        return seconds

    class DeadlineCredential:
        def get_token(self, *args, **kwargs):
            remaining()
            token = credential.get_token(*args, **kwargs)
            remaining()
            return token
    client = make_client(settings, timeout=reg["timeout_seconds"], max_retries=0, credential=DeadlineCredential())

    token_provider = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")
    def safe_token():
        remaining()
        token = token_provider()
        remaining()
        return token
    safety = ContentSafety(settings.openai_endpoint, safe_token)

    def call(model, messages, **kwargs):
        bound = scheduled["options"]["proposer_timeout_seconds"] if model == reg["proposer"]["deployment"] else reg["timeout_seconds"]
        timeout = min(bound, remaining())
        return chat(settings, model, messages, client=client.with_options(timeout=timeout, max_retries=0), **kwargs)

    def forecast(stage_key=None, elapsed=None):
        if stage_key is not None:
            completed_stages[stage_key] = elapsed
        known = {stage["pack"] + "/" + stage["stage"]: stage for stage in schedule["stages"]}
        ratios = [value / known[key]["seconds"] for key, value in completed_stages.items() if known[key]["seconds"] > 0]
        multiplier = max([1.0, *ratios])
        pending = math.fsum(stage["seconds"] for key, stage in known.items() if key not in completed_stages)
        needed = pending * multiplier * r1_schedule.MARGIN
        seconds = remaining()
        snapshot = {"at": r0.stamp(), "completed_stages": completed_stages, "remaining_seconds": seconds,
                    "forecast_seconds": needed, "observed_slowdown": multiplier, "fits": needed <= seconds}
        r0.freeze(out / "runtime-forecasts" / (f"{len(completed_stages):03d}.json"), snapshot)
        if needed > seconds:
            raise TimeoutError("Measured R1 schedule no longer fits; fixed lifetime is never extended")

    def capture_arm(pack, stage_name, records, repeats):
        if not r0.enabled(Path(reg["coordination_root"])):
            raise RuntimeError("AgentBus disabled")
        require_guard(out, reg)
        rows, started = [], time.perf_counter()
        def one(record, repeat):
            remaining()
            path = out / pack / stage_name / "captures"
            key = f"{record['case_id']}-{repeat}"
            if (path / (key + ".intent.json")).exists() or (path / (key + ".json")).exists():
                raise ValueError("A capture ordinal was already attempted; never replay")
            return r0.capture_one(record, pack, repeat, path, call, safety, model=plan.target)
        for repeat in range(1, repeats + 1):
            with ThreadPoolExecutor(max_workers=schedule["workers"]) as pool:
                rows.extend(pool.map(lambda record: one(record, repeat), records))
        complete_rows(rows, records, repeats, plan.target)
        r0.freeze(out / pack / stage_name / "capture-summary.json", {"rows": len(rows),
            "operational_failures": operational_failures(rows), "rows_sha256": r0.canonical_hash(rows)})
        forecast(pack + "/" + stage_name, time.perf_counter() - started)
        return rows

    try:
        frozen = r0.bound_template_observation(out, reg, required=True)
        before = r0.capture_template_observation(out, "preflight", r0.observe_template, settings, credential, frozen)
        require_guard(out, reg)
        if startup:
            with startup.create_admission(lambda: require_guard(out, reg),
                    lambda: r0.enabled(Path(reg["coordination_root"]))):
                serving.create_target()
        else:
            serving.create_target()
        target = serving.wait_target()
        r0.freeze(out / "target-ready-raw.json", target)
        after = r0.capture_template_observation(out, "postflight", r0.observe_template, settings, credential, frozen)
        r0.freeze(out / "template-postflight-comparison.json", r0.template_identity.compare(before, after,
            served_template=(target.get("properties") or {}).get("deploymentTemplate")))
        score_deadline = timestamp(serving.receipt["delete_by"]) - timedelta(seconds=schedule["cleanup_reserve_seconds"])
        require_guard(out, reg)
        if not r0.enabled(Path(reg["coordination_root"])):
            raise RuntimeError("AgentBus disabled before proposer admission")
        proposer.start(timestamp(serving.receipt["delete_by"]), schedule["proposer_provisioning_seconds"], admission_deadline=score_deadline)
        forecast()
        for pack in schedule["selected_packs"]:
            search_dir = out / pack / "search"
            try:
                records = r0.load_records(pack, split="optimizer", root=root)
                baseline = capture_arm(pack, "optimizer_incumbent", records, schedule["optimizer_repeats"])
                prompt_search.prepare_proposer_request(search_dir, baseline, root=root)
                proposal_start = time.perf_counter()
                propose(search_dir, proposer, call, root=root)
                forecast(pack + "/proposer", time.perf_counter() - proposal_start)
                candidates = {}
                for name in prompt_search.CANDIDATE_IDS:
                    candidate = prompt_search.candidate_records(search_dir, name, root=root)
                    candidates[name] = capture_arm(pack, "optimizer_" + name, candidate, schedule["optimizer_repeats"])
                selected = prompt_search.select(search_dir, candidates, root=root)
                record_search_outcomes(search_dir, pack, selected, reg, root=root)
                if selected["winner"] is None:
                    raise ValueError("Optimizer search incomplete")
                records = r0.load_records(pack, split="development", root=root)
                challenger = with_suffix(records, selected["winner"]["suffix"])
                repeats = scheduled["assessment"]["packs"][pack]["development_repeats"]
                left = capture_arm(pack, "development_incumbent", records, repeats)
                right = capture_arm(pack, "development_selected_candidate", challenger, repeats)
                if operational_failures(left):
                    raise ValueError("Development incumbent operationally invalid; no promotion or training G1")
                contract = read(root / r0.contract_path(pack))
                common = {"split_contract": contract, "evaluation_policy": str(out / pack / "evaluation-policy.json")}
                baseline_arm = arm(pack, records, left, reg, contract)
                candidate_arm = arm(pack, challenger, right, reg, contract)
                hillclimb.evaluate_baseline({**common, "attempt_id": "calibration-R1-incumbent", "incumbent": baseline_arm}, out / pack, root=root)
                outcome = hillclimb.evaluate_attempt({**common, "attempt_id": "calibration-R1-prompt", "rung": "prompt",
                    "incumbent": baseline_arm, "candidate": candidate_arm, **comparison_measurements(left, right, plan),
                    "cost_source": reg["cost_policy"]}, out / pack, root=root)["attempt"]
                incumbent = challenger if outcome["decision"] == "promote" else records
                fresh = capture_arm(pack, "fresh_training_admission_G1", incumbent, repeats)
                headroom = []
                if not operational_failures(fresh):
                    for rft in ([False, True] if pack.endswith("code") else [False]):
                        event = hillclimb.evaluate_baseline({**common, "attempt_id": "calibration-R1-fresh-" + ("rft" if rft else "sft"),
                            "incumbent": arm(pack, incumbent, fresh, reg, contract), "rft": rft}, out / pack, root=root)
                        headroom.append({"rft": rft, "event_id": event["event_id"], "G1": event["gates"]["G1"]})
                ledger = ExperimentLedger(out / pack)
                r0.render_hillclimb(ledger.attempts(), out / pack, events=ledger.read())
                summaries[pack] = {"status": "complete", "optimizer_winner": selected["winner"]["id"],
                    "development_decision": outcome["decision"], "fresh_G1": headroom,
                    "fresh_G1_operational_failures": operational_failures(fresh), "training_authorized": False,
                    "scope": "Calibration only; final-target comparison and guarded training still required"}
            except (ValueError, TimeoutError, RuntimeError) as exc:
                summaries[pack] = {"status": "stopped", "error_type": type(exc).__name__,
                    "reason": str(exc) if type(exc) in (ValueError, TimeoutError) else "Operational failure; inspect retained receipts",
                    "training_authorized": False}
                record_search_failure(search_dir, pack, reg, type(exc).__name__, root=root)
                r0.freeze(out / pack / "disposition.json", summaries[pack])
                # A stage failure changes the schedule; retain it, never silently
                # skip its reserved work or manufacture a fitting continuation.
                raise
            r0.freeze(out / pack / "disposition.json", summaries[pack])
        verify(out, root=root)
        r0.freeze(out / "summary.json", {"status": "complete", "packs": summaries, "final_comparison": False,
            "training_submissions": 0, "registration_sha256": reg["registration_sha256"]})
    finally:
        try:
            client.close()
        finally:
            if not cleanup(out, reg, plan, settings, credential, root=root)["complete"]:
                raise RuntimeError("R1 cleanup requires reconciliation; see receipts")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["prepare", "verify", "guard", "capture"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--schedule", type=Path)
    parser.add_argument("--target")
    parser.add_argument("--proposer", type=Path)
    parser.add_argument("--template-observation", type=Path)
    parser.add_argument("--coordination-root", type=Path)
    parser.add_argument("--startup-handshake", action="store_true", help="Register bounded independent preflight before the no-create window")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    args = parser.parse_args()
    if args.action == "prepare":
        value = prepare(args.out, args.schedule, target=args.target, proposer=read(args.proposer), template_observation=args.template_observation,
                        coordination_root=args.coordination_root,
                        startup_policy=r1_startup.POLICY if args.startup_handshake else None)
        print(json.dumps({"status": "registered", "registration_sha256": value["registration_sha256"]}))
    elif args.action == "verify":
        reg, scheduled, _ = verify(args.out)
        print(json.dumps({"status": "verified", "registration_sha256": reg["registration_sha256"], "packs": scheduled["schedule"]["selected_packs"]}))
    elif args.action == "guard":
        print(json.dumps(guard(args.out)))
    else:
        capture(args.out, execute=args.execute, approve_billable=args.approve_billable)


if __name__ == "__main__":
    main()
