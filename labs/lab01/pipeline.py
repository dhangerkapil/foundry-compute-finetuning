"""Durable baseline gate, owned GPU cleanup, SFT admission and finalization.

The owner launches the two workflow baseline jobs separately. This process never
creates a managed deployment and never extends its fixed deletion deadline.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save, stamp
from labs.lab01 import live
from labs.lab01.evaluate import receipt_identity

ROOT = live.ROOT
CLOSED = {"deleted", "already_absent"}
OBSERVER_MAX_AGE_SECONDS = 180


def utcnow():
    return datetime.now(UTC)


def read(path):
    # The lifecycle atomically replaces its receipt while this process polls it.
    # Share its bounded Windows PermissionError retry at every pipeline read.
    from labs.lab00.managed_base import read_receipt
    return read_receipt(Path(path))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def when(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("A lifecycle timestamp has no timezone")
    return result


def workflow_run_name(value):
    """Accept one portable run-folder name, never a path or Windows device name."""
    if (not isinstance(value, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", value) or
            value in {"con", "prn", "aux", "nul", *{f"com{i}" for i in range(1, 10)},
                      *{f"lpt{i}" for i in range(1, 10)}}):
        raise ValueError("Workflow run must be a safe lowercase run name (1-64 letters, digits, hyphens or underscores)")
    return value


def checked_pattern_baselines(settings, identity):
    """Validate actual complete rows, not only a batch-complete marker."""
    incarnation = canonical_hash(identity)
    result = {}
    for pack in live.PACKS:
        run = live.checked_baseline(settings, pack)
        if (run["contract"].get("deployment") != identity["name"] or
                run["contract"].get("incarnation_sha256") != incarnation):
            raise ValueError("Pattern baseline belongs to another managed deployment creation")
        if pack.endswith("code") and not any(r["split"].startswith("sweep/") for r in run["rows"]):
            raise ValueError("Coding baseline has no completed label-space sweep")
        result[pack] = {"rows": len(run["rows"]), "data_sha256": run["data_sha256"],
                        "contract_sha256": canonical_hash(run["contract"])}
    return result


def checked_workflow(settings, lab, identity, deadline, workflow_run="base"):
    """Bind successful cache calls to current frozen requests and scored cases."""
    from labs.lab03_common import run as runner, workflow as wf
    workflow_run = workflow_run_name(workflow_run)
    cfg = runner.lab_config(lab)
    splits = ["test", "realistic"]
    files = runner.frozen_files(cfg, splits)
    folder = ROOT / "evidence" / cfg["name"] / workflow_run
    source = read(folder / "summary.json")
    manifest, summary = source["manifest"], source["summary"]
    cases = [c for split in splits for c in wf.load_cases(cfg["subtask"], split)]
    expected_count = {"3a": 218, "3b": 212}[lab]
    expected = {}
    for case in cases:
        for step in ("extract", "code"):
            messages = [{"role": "system", "content": cfg[step + "_prompt"]},
                        {"role": "user", "content": case["input"]}]
            expected[(case["id"], step)] = wf.request_sha256(identity["name"], messages, settings.openai_endpoint)
    if len(expected) != expected_count:
        raise ValueError("Workflow frozen case count differs from the declared admission contract")
    successful = {}
    cache = ROOT / "outputs" / cfg["name"] / workflow_run / "calls.jsonl"
    for row in wf.read_jsonl(cache):
        key = (row["id"], row["step"])
        if row.get("error") is not None:
            continue  # Failed attempts remain in the append-only cache.
        if (key not in expected or key in successful or row.get("deployment") != identity["name"] or
                row.get("request_sha256") != expected[key] or not isinstance(row.get("output"), str)):
            raise ValueError("Workflow success cache contains a duplicate or mismatched request")
        at = datetime.fromtimestamp(row["ts"], UTC)
        if not when(identity["accepted_at"]) <= at < deadline:
            raise ValueError("Workflow call was made outside this deployment creation's lifetime")
        successful[key] = row
    if set(successful) != set(expected):
        raise ValueError("Workflow success cache is incomplete")
    requests_hash = hashlib.sha256("\n".join(sorted(expected.values())).encode()).hexdigest()
    expected_manifest = {
        "lab": cfg["name"], "run": workflow_run, "status": "measured", "splits": splits,
        "extract_deployment": identity["name"], "code_deployment": identity["name"],
        "hashes": {k: v for k, v in files.items() if not k.startswith(("prompts/", "schemas/"))},
        "prompts": {k: v for k, v in files.items() if k.startswith(("prompts/", "schemas/"))},
        "scoring_code": runner.scoring_code(cfg), "chat_options": wf.OPTIONS,
        "requests_sha256": requests_hash, "cases_sha256": digest(folder / "cases.jsonl"),
    }
    if any(manifest.get(key) != value for key, value in expected_manifest.items()):
        raise ValueError("Workflow manifest differs from current frozen cases, prompts, scoring or deployment")
    scored = wf.read_jsonl(folder / "cases.jsonl")
    if (len(scored) != len(cases) or {r["id"] for r in scored} != {r["id"] for r in cases} or
            any(r.get("call_errors") != [] for r in scored) or set(summary) != set(splits) or
            any(summary[s].get("call_errors") != 0 or
                summary[s].get("n") != sum(c["split"] == s for c in cases) for s in splits)):
        raise ValueError("Workflow scored evidence is incomplete or has call errors")
    times = [row["ts"] for row in successful.values()]
    return {"successful_unique_calls": len(successful), "call_errors": 0,
            "requests_sha256": requests_hash, "cases_sha256": manifest["cases_sha256"],
            "first_call_started_at": datetime.fromtimestamp(min(times), UTC).isoformat(),
            "last_call_started_at": datetime.fromtimestamp(max(times), UTC).isoformat(),
            "timestamp_basis": "Cache ts records request start, not response completion; exact completion timestamps were not captured",
            "summary": (folder / "summary.json").relative_to(ROOT).as_posix()}


def wait_for_gate(settings, receipt_path, identity, *, workflow_run="base", sleep=time.sleep, on_observation=None):
    """Wait for separate writers; an incomplete/invalid gate never admits SFT."""
    workflow_run = workflow_run_name(workflow_run)
    incarnation = canonical_hash(identity)
    while True:
        enabled()
        receipt = read(receipt_path)
        deadline = when(receipt["delete_by"])
        if on_observation:
            on_observation(receipt)
            if utcnow() >= deadline:
                on_observation(receipt)  # Route a boundary crossing through owned expiry cleanup.
        if (receipt_identity(receipt, identity["name"]) != identity or
                receipt.get("status") in CLOSED or utcnow() >= deadline):
            raise RuntimeError("Baseline lifetime ended or changed before the admission gate completed")
        try:
            complete = read(ROOT / "evidence/lab01/baseline-complete.json")
            if (complete.get("baseline_incarnation_sha256") != incarnation or
                    complete.get("admissions") != "not_requested" or
                    complete.get("packs") != list(live.PACKS) or
                    set(complete.get("coding_sweeps", [])) != {"a-code", "b-code"}):
                raise ValueError("Matching evaluation-only baseline batch is not complete")
            patterns = checked_pattern_baselines(settings, identity)
            workflows = {lab: checked_workflow(settings, lab, identity, deadline, workflow_run) for lab in ("3a", "3b")}
            # Re-read after validation so expiry/cleanup cannot be hidden by slow I/O.
            current = read(receipt_path)
            if on_observation:
                on_observation(current)
                if utcnow() >= deadline:
                    on_observation(current)
            if (current.get("status") != "ready" or utcnow() >= deadline or
                    receipt_identity(current, identity["name"]) != identity):
                raise RuntimeError("Baseline closed while the gate was being validated")
            gate = {"at": stamp(), "identity": identity, "delete_by": receipt["delete_by"],
                    "patterns": patterns, "workflows": workflows}
            if workflow_run != "base":
                gate["workflow_run"] = workflow_run
            return gate
        except (FileNotFoundError, ValueError, KeyError) as error:
            print(json.dumps({"at": stamp(), "waiting_for_gate": str(error)}), flush=True)
            sleep(20)


def publish_notice(state, journal, notices, task, message):
    """Retry definite rejections; preserve uncertain outcomes for reconciliation."""
    from labs.lab00.run_cloud import coordination_present
    if not coordination_present(ROOT):
        notices[task] = "not_applicable"
        save(journal, state)
        return "not_applicable"
    if notices.get(task) == "recorded":
        return
    if notices.get(task) in {"pending", "unknown"}:
        raise RuntimeError("Gate notice has an unknown send outcome; reconcile bus history before resuming")
    cli = Path(os.environ["LOCALAPPDATA"]) / "BuildCoordinator/bin/coordinator.cmd"
    notices[task] = "pending"
    save(journal, state)
    command = [str(cli), "tool", "post_notice", "--as", "agent_b", "--arg", "task_id=" + task,
               "--arg", "text=" + message]
    try:
        subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as error:
        stderr = getattr(error, "stderr", None) or ""
        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", errors="replace")
        # BuildCoordinator validates these before appending. Other failures may follow
        # a successful append, so a nonzero exit alone does not prove absence.
        rejected = (isinstance(error, subprocess.CalledProcessError) and error.returncode == 2 and
                    re.search(r"^Not done: (?:unknown task\b|text (?:is too long|must not exceed)\b)",
                              stderr.strip(), re.I) is not None)
        notices[task] = "failed" if rejected or isinstance(error, FileNotFoundError) else "unknown"
        state.setdefault("notice_errors", []).append({"at": stamp(), "task": task,
            "status": notices[task], "error_type": type(error).__name__, "stderr": stderr[-4000:]})
        save(journal, state)
        raise RuntimeError("Notice " + notices[task] + "; inspect the journal and reconcile unknown outcomes") from error
    notices[task] = "recorded"
    save(journal, state)


def reconcile_notices(state, journal, decisions):
    """Record an operator's bus-history check without editing the private journal."""
    for decision in decisions:
        match = re.fullmatch(r"(T[1-9][0-9]*)=(recorded|absent)", decision)
        if not match:
            raise ValueError("Use --reconcile-notice TASK=recorded|absent")
        task, outcome = match.groups()
        if task not in {state["binding"]["owner_task"], state["binding"]["workflow_task"]}:
            raise ValueError("Only this pipeline's gate notice recipients can be reconciled")
        notices = state.setdefault("notices", {})
        previous = notices.get(task)
        if previous not in {"pending", "unknown", "failed"}:
            raise ValueError("Only a failed or uncertain gate notice can be reconciled")
        state.setdefault("notice_reconciliations", []).append({"at": stamp(), "task": task,
            "previous": previous, "outcome": outcome, "basis": "operator checked BuildCoordinator history"})
        notices[task] = "recorded" if outcome == "recorded" else "failed"
        save(journal, state)


def publish_gate(state, journal, owner_task, workflow_task):
    """Two independently journalled notices; uncertain sends are never replayed."""
    notices = state.setdefault("notices", {})
    for task in dict.fromkeys((owner_task, workflow_task)):
        message = ("Baseline cleanup gate passed: " + json.dumps(state["gate"], sort_keys=True) +
                ". All four pattern baselines and both zero-error workflow baselines are saved. "
                "Owned managed deployment cleanup is next; SFT is still unsubmitted.")
        publish_notice(state, journal, notices, task, message)


def save_evidence(state, settings):
    """Keep the sanitized gate and each later receipt in the tracked evidence tree."""
    fields = ("binding", "gate", "notices", "notice_reconciliations", "lifecycle_notices",
              "cleanup", "admitted", "phase", "failure", "events")
    evidence = {key: state[key] for key in fields if key in state}
    save(ROOT / "evidence/lab01/sft-admission-gate.json",
         {"schema_version": 1, **evidence}, settings)


def event(state, name):
    events = state.setdefault("events", [])
    if not any(item["event"] == name for item in events):
        events.append({"event": name, "at": stamp()})


def lifecycle_notice(args, state, kind, message):
    """Diagnostic notices must never prevent the deadline cleanup attempt."""
    notices = state.setdefault("lifecycle_notices", {}).setdefault(kind, {})
    for task in dict.fromkeys((args.owner_task, args.workflow_task)):
        try:
            publish_notice(state, args.journal, notices, task, message)
        except RuntimeError:
            print(json.dumps({"at": stamp(), "lifecycle_notice": kind, "task": task,
                              "status": notices.get(task)}), flush=True)


def expire_baseline(args, state, settings, identity):
    """Enforce the original deadline even when the separate observer was lost."""
    if utcnow() < when(state["binding"]["delete_by"]):
        raise RuntimeError("Expiry cleanup cannot run before the original deadline")
    state.setdefault("failure", {"at": stamp(), "reason": "baseline_deadline_expired"})
    state["phase"] = "failed_no_admission"
    save(args.journal, state)
    try:
        if "cleanup" not in state:
            state["cleanup"] = cleanup_baseline(args, identity)
            event(state, "cleanup_confirmed")
            save(args.journal, state)
        current = read(args.baseline_receipt)
        if receipt_identity(current, identity["name"]) != identity or current.get("status") not in CLOSED:
            raise RuntimeError("Expiry cleanup has no matching closed receipt")
        record_cleanup_spend(args, identity, state["cleanup"])
        release_compute_lease(state, args.journal, identity)
        state["failure"].pop("cleanup_error_type", None)
    except Exception as error:
        state["failure"]["cleanup_error_type"] = type(error).__name__
        save(args.journal, state)
    kind = "expired_cleanup_unconfirmed" if "cleanup_error_type" in state["failure"] else "expired_cleanup_confirmed"
    lifecycle_notice(args, state, kind, "Baseline lifetime ended for " + identity["name"] +
        "; no SFT admitted. Owned cleanup receipt: " + json.dumps(state.get("cleanup", {"status": "unconfirmed"})) +
        ". Inspect the pipeline journal and reconcile RESOURCES.md and SPEND.md; no recreation is authorized.")
    save(args.journal, state)
    save_evidence(state, settings)
    raise RuntimeError("Baseline lifetime ended; owned cleanup attempted and SFT admission refused")


def observe_baseline(args, state, settings, identity, receipt):
    if (receipt_identity(receipt, identity["name"]) != identity or
            receipt["delete_by"] != state["binding"]["delete_by"]):
        raise RuntimeError("Baseline creation or fixed deadline changed; no cleanup or admission authorized")
    if utcnow() >= when(state["binding"]["delete_by"]):
        expire_baseline(args, state, settings, identity)
    try:
        age = (utcnow() - when(receipt["updated_at"])).total_seconds()
    except (KeyError, TypeError, ValueError):
        age = float("inf")
    if receipt.get("status") not in CLOSED and not 0 <= age <= OBSERVER_MAX_AGE_SECONDS:
        lifecycle_notice(args, state, "stale_observer", "Managed baseline observer looks stale for " + identity["name"] +
            "; updated_at=" + str(receipt.get("updated_at")) + ". Restart the existing observer while baselines finish. "
            "The fixed delete_by remains " + state["binding"]["delete_by"] + "; this warning does not delete early.")
    # Diagnostic CLI calls can consume the remaining lifetime.
    if utcnow() >= when(state["binding"]["delete_by"]):
        expire_baseline(args, state, settings, identity)


def record_cleanup_spend(args, identity, cleanup):
    """Append one reconciliation of the existing hosting allowance, never a new one."""
    from labs.lab00.managed_base import receipt_io, receipt_lock
    marker = "<!-- pipeline-cleanup:" + canonical_hash(identity) + " -->"
    path = ROOT / "evidence/SPEND.md"
    with receipt_lock(path):
        previous = receipt_io(lambda: path.read_text(encoding="utf-8")) if path.exists() else ""
        if marker in previous:
            return
        closed = read(args.baseline_receipt)
        rate = closed.get("estimated_hourly_usd")
        ended = cleanup.get("deleted_at") or cleanup.get("confirmed_at")
        estimate = "UNVERIFIED: a rate or deletion timestamp is missing; retain the existing allowance."
        if type(rate) in (int, float) and rate >= 0 and ended:
            elapsed = max(0, (when(ended) - when(identity["created_at"])).total_seconds())
            estimate = (f"Estimated hosting through confirmed absence: USD {rate * elapsed / 3600:.6f} "
                        f"({elapsed / 3600:.6f} hours at USD {rate:.6f}/hour). "
                        "This is a time-based estimate, not an invoice total.")
        receipt_link = args.public_receipt.relative_to(ROOT / "evidence").as_posix()
        entry = ("\n\n" + marker + "\n" + f"Pipeline cleanup for `{identity['name']}`: " +
                 f"{cleanup['status']} at {ended or 'UNVERIFIED'}. " + estimate +
                 " This reconciles its existing allowance and adds no new operation allowance. " +
                 f"[Lifecycle receipt]({receipt_link}); " +
                 "[admission or failure receipt](lab01/sft-admission-gate.json).\n")
        # Append in one write, preserving unrelated ledger entries.
        with path.open("a", encoding="utf-8") as stream:
            stream.write(entry)


def cleanup_baseline(args, identity):
    enabled()
    before = read(args.baseline_receipt)
    if receipt_identity(before, identity["name"]) != identity:
        raise RuntimeError("Managed cleanup receipt changed before deletion; no cleanup authorized")
    ceiling = before["max_accelerators"]
    subprocess.run([sys.executable, "-m", "labs.lab00.managed_base", "delete", "--name", identity["name"],
                    "--owner-task", args.owner_task, "--receipt", str(args.baseline_receipt),
                    "--public-receipt", str(args.public_receipt), "--max-accelerators", str(ceiling)],
                   cwd=ROOT, check=True)
    closed = read(args.baseline_receipt)
    if receipt_identity(closed, identity["name"]) != identity or closed.get("status") not in CLOSED:
        raise RuntimeError("Managed cleanup is not confirmed for the original creation; no SFT admitted")
    return {"status": closed["status"], "deleted_at": closed.get("deleted_at"), "confirmed_at": stamp()}


def release_compute_lease(state, journal, identity):
    """Best-effort release after deletion; a failed/unknown release never recreates compute."""
    from labs.lab00.run_cloud import coordination_present
    if not coordination_present(ROOT):
        state["lease_release"] = {"resource": "compute:" + identity["name"],
                                  "at": stamp(), "status": "not_applicable"}
        save(journal, state)
        return "not_applicable"
    if "lease_release" in state:
        return  # Keep a failed or unknown attempt visible for the owner to reconcile.
    resource = "compute:" + identity["name"]
    receipt = {"resource": resource, "at": stamp(), "status": "pending"}
    state["lease_release"] = receipt
    save(journal, state)
    cli = Path(os.environ["LOCALAPPDATA"]) / "BuildCoordinator/bin/coordinator.cmd"
    try:
        result = subprocess.run([str(cli), "tool", "release", "--as", "agent_b", "--arg", "resource=" + resource],
                                cwd=ROOT, check=True, capture_output=True, text=True, timeout=60)
        receipt.update(status="release_command_succeeded", output=result.stdout)
    except (OSError, subprocess.SubprocessError) as error:
        receipt.update(status="release_command_failed_or_unknown", error_type=type(error).__name__)
    save(journal, state)


def guard_until_expiry(args, state, settings, identity, error, *, sleep=time.sleep):
    """Keep enforcing expiry after a failed pre-admission operation, without replay."""
    state["phase"] = "waiting_for_deadline_after_failure"
    save(args.journal, state)
    lifecycle_notice(args, state, "pipeline_interrupted", "Pipeline paused after " + type(error).__name__ +
        " for " + identity["name"] + ". No SFT admitted. This job will enforce the original deadline " +
        state["binding"]["delete_by"] + ". For earlier recovery, stop this job through BuildCoordinator, "
        "reconcile uncertain notices against bus history, and resume the same journal; do not start a second pipeline.")
    while True:
        enabled()
        if utcnow() >= when(state["binding"]["delete_by"]):
            expire_baseline(args, state, settings, identity)
        current = read(args.baseline_receipt)
        if receipt_identity(current, identity["name"]) != identity:
            raise RuntimeError("Baseline creation changed while guarding expiry; no deletion authorized") from error
        if current.get("status") in CLOSED:
            # The separate observer already enforced cleanup. Retain the original
            # failure for a reconciled resume rather than silently admitting SFT.
            raise error
        observe_baseline(args, state, settings, identity, current)
        sleep(min(20, max(0, (when(state["binding"]["delete_by"]) - utcnow()).total_seconds())))


def prepare_admission(args, state, settings, identity):
    """Save the gate, notify its owners, then confirm owned cleanup."""
    if "gate" not in state:
        if not args.baseline_already_started:
            remaining = max(1, (when(state["binding"]["delete_by"]) - utcnow()).total_seconds())
            subprocess.run([sys.executable, "-m", "labs.lab01.batch", "baseline", "--no-submit",
                            "--baseline-receipt", str(args.baseline_receipt)],
                           cwd=ROOT, check=True, timeout=remaining)
        state["gate"] = wait_for_gate(settings, args.baseline_receipt, identity,
            workflow_run=state["binding"].get("workflow_run", "base"),
            on_observation=lambda current: observe_baseline(args, state, settings, identity, current))
        event(state, "gate_validated")
        save(args.journal, state)
    # Write evidence before any notification, deletion or training side effect.
    state["phase"] = "gate_validated"
    save_evidence(state, settings)
    publish_gate(state, args.journal, args.owner_task, args.workflow_task)
    event(state, "gate_notices_recorded")
    save(args.journal, state)
    save_evidence(state, settings)
    if "cleanup" not in state:
        state["cleanup"] = cleanup_baseline(args, identity)
        event(state, "cleanup_confirmed")
    state["phase"] = "cleanup_confirmed"
    save(args.journal, state)
    save_evidence(state, settings)


def run_pipeline(args):
    from fsi_ft.config import Settings
    from labs.lab01 import finalize
    workflow_run = workflow_run_name(getattr(args, "workflow_run", "base"))
    enabled()
    settings = Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    receipt = read(args.baseline_receipt)
    identity = receipt_identity(receipt, receipt["name"])
    if identity["account_sha256"] != live.account_hash(settings):
        raise ValueError("Pipeline receipt belongs to another account")
    binding = {"identity": identity, "delete_by": receipt["delete_by"],
               "owner_task": args.owner_task, "workflow_task": args.workflow_task,
               "baseline_receipt": args.baseline_receipt.relative_to(ROOT).as_posix(),
               "public_receipt": args.public_receipt.relative_to(ROOT).as_posix()}
    if workflow_run != "base":
        binding["workflow_run"] = workflow_run  # Preserve journals created before run selection existed.
    state = read(args.journal) if args.journal.exists() else {"binding": binding}
    if state.get("binding") != binding:
        raise ValueError("Pipeline journal belongs to another resource or owner")
    save(args.journal, state)
    reconcile_notices(state, args.journal, getattr(args, "reconcile_notice", []))
    if "failure" in state or ("cleanup" not in state and utcnow() >= when(binding["delete_by"])):
        expire_baseline(args, state, settings, identity)
    try:
        prepare_admission(args, state, settings, identity)
    except Exception as error:
        if "failure" in state:
            raise  # The expiry path already attempted and journalled cleanup.
        guard_until_expiry(args, state, settings, identity, error)
    current = read(args.baseline_receipt)
    if receipt_identity(current, identity["name"]) != identity or current.get("status") not in CLOSED:
        raise RuntimeError("Closed baseline creation is required before SFT admission")
    record_cleanup_spend(args, identity, state["cleanup"])
    release_compute_lease(state, args.journal, identity)
    admitted = state.setdefault("admitted", {})
    for pack in live.PACKS:
        enabled()
        result = live.checked_submit(settings, pack) if (live.paths(pack)[1] / "training-submit.json").exists() else live.submit(settings, pack)
        admitted[pack] = result["response"]["id"]
        state["phase"] = "admitting_training"
        event(state, "training_admitted:" + pack)
        save(args.journal, state)
        save_evidence(state, settings)
    state["phase"] = "training_admitted"
    save(args.journal, state)
    save_evidence(state, settings)
    finalize.main()
    state["phase"] = "rendered_review_required"
    save(args.journal, state)
    save_evidence(state, settings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-receipt", required=True, type=Path)
    parser.add_argument("--public-receipt", required=True, type=Path)
    parser.add_argument("--journal", required=True, type=Path)
    parser.add_argument("--owner-task", required=True)
    parser.add_argument("--workflow-task", required=True)
    parser.add_argument("--workflow-run", default="base", type=workflow_run_name,
                        help="Frozen workflow evidence/cache run to validate; nondefault runs bind the journal")
    parser.add_argument("--baseline-already-started", action="store_true")
    parser.add_argument("--reconcile-notice", action="append", default=[], metavar="TASK=recorded|absent",
                        help="After checking bus history, record whether an uncertain gate notice was appended")
    args = parser.parse_args()
    for name, folder in (("baseline_receipt", "outputs"), ("journal", "outputs"), ("public_receipt", "evidence")):
        value = getattr(args, name).resolve()
        try:
            value.relative_to(ROOT / folder)
        except ValueError:
            parser.error(name + " must be inside " + folder)
        setattr(args, name, value)
    if args.baseline_receipt == args.journal:
        parser.error("The pipeline journal must be separate from the managed deployment receipt")
    if any(not re.fullmatch(r"T[1-9][0-9]*", value) for value in (args.owner_task, args.workflow_task)):
        parser.error("Task owners must be valid task IDs")
    os.chdir(ROOT)
    run_pipeline(args)


if __name__ == "__main__":
    main()
