"""Refresh an incomplete RFT evidence index from saved local receipts only.

This does not score models, contact Azure, render missing charts, or turn file
presence into accepted evidence. Replace this index with the reviewed full pack
after serving and evaluation; the command refuses to overwrite that manifest.
"""
from __future__ import annotations

from fsi_ft.artifacts import read_json, content_sha256, resolve_historical

import argparse
from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIND = "incomplete_rft_evidence_index"
JOB_STATES = {"pending", "validating_files", "queued", "running", "succeeded", "failed", "cancelled",
              "pausing", "paused", "cancelling"}
TERMINAL_STATES = {"succeeded", "failed", "cancelled"}


def finite(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def read(path: Path):
    return read_json(path)


def sha(path: Path) -> str:
    return content_sha256(path)


def preparation_sha(manifest: dict) -> str:
    # The public receipt may normalize whitespace. Reconstruct the exact
    # serialization used by preview_rft._json_bytes, then bind the request to
    # it independently of the public evidence file's own byte hash.
    data = (json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def select_status(folder: Path, key: str, request: dict) -> tuple[dict, Path, dict]:
    """Use an extension only after its immutable handoff binds the budget.

    Invalid or partially written receipts are listed and ignored. The original
    status remains the fallback; a budget document alone cannot extend a run.
    The latest valid handoff identifies the active generation. Within it, the
    latest observation wins; an older monitor cannot reclaim ownership merely
    by leaving a later-dated observation. A verified terminal response takes
    precedence over any stale nonterminal observation from that generation.
    """
    original_path = folder / key / "training-status.json"
    original = read(original_path)
    selection = {"mode": "original", "ignored_extensions": []}
    candidates = []
    for directory in sorted((folder / key / "extensions").glob("*")):
        if not directory.is_dir():
            continue
        try:
            budget_path, handoff_path = directory / "extension-budget.json", directory / "handoff.json"
            budget, handoff = read(budget_path), read(handoff_path)
            generation = directory.name
            if (budget.get("generation") != generation or handoff.get("generation") != generation
                    or handoff.get("receipt_sha256") != sha(budget_path)
                    or handoff.get("old_generation") != budget.get("old_generation")
                    or budget.get("key") != key or budget.get("job_id") != original["id"]
                    or budget.get("route") != request.get("route")
                    or budget.get("endpoint_sha256") != request.get("endpoint_sha256")
                    or budget.get("created_at") != original.get("created_at")):
                raise ValueError("handoff/budget generation, hash or job identity mismatch")
            at = handoff["at"]
            if not finite(at):
                raise ValueError("invalid handoff timestamp")
            cancel_at, absolute = budget["cancel_at"], budget["absolute_deadline"]
            estimate = budget["estimate_usd"]
            additional, prior, buffer = (budget["additional_reservation_usd"], budget["prior_estimate_usd"],
                                         budget["cancellation_buffer_seconds"])
            if (not all(finite(v) for v in (cancel_at, absolute, estimate, additional, prior, buffer))
                    or not budget["created_at"] < cancel_at < absolute or estimate <= 0
                    or additional < 0 or prior != request["estimate_usd"]
                    or estimate != prior + additional or buffer != absolute - cancel_at):
                raise ValueError("invalid extension time or cost bound")
            statuses = []
            for path in [*directory.glob("status-*.json"), directory / "result.json"]:
                if not path.is_file():
                    continue
                try:
                    saved = read(path)
                    response, observed_at = saved["response"], saved["at"]
                    status = response.get("status")
                    if (not finite(observed_at) or not isinstance(status, str) or status not in JOB_STATES
                            or response.get("id") != budget["job_id"]
                            or any(response.get(k) != original.get(k) for k in ("created_at", "model", "training_file", "validation_file"))
                            or saved.get("generation", generation) != generation
                            or (path.name == "result.json" and
                                (saved.get("handoff_completed") is not True or saved.get("generation") != generation
                                 or status not in TERMINAL_STATES))):
                        continue
                    statuses.append((observed_at, 1 if path.name == "result.json" else 0, path, response))
                except (OSError, ValueError, KeyError, TypeError, AttributeError):
                    continue
            cancel_path = directory / "cancel.json"
            if cancel_path.is_file():
                try:
                    cancellation = read(cancel_path)
                    if (cancellation.get("confirmed") is True
                            and cancellation.get("generation", generation) == generation
                            and isinstance(cancellation.get("attempts"), list)):
                        for attempt in cancellation["attempts"]:
                            if not isinstance(attempt, dict):
                                continue
                            response, observed_at = attempt.get("response"), attempt.get("at")
                            if (attempt.get("operation") != "retrieve" or not finite(observed_at)
                                    or not isinstance(response, dict)
                                    or response.get("status") not in TERMINAL_STATES
                                    or response.get("id") != budget["job_id"]
                                    or any(response.get(k) != original.get(k)
                                           for k in ("created_at", "model", "training_file", "validation_file"))):
                                continue
                            statuses.append((observed_at, 2, cancel_path, response))
                except (OSError, ValueError, KeyError, TypeError, AttributeError):
                    pass
            if not statuses:
                raise ValueError("no valid timestamped status or result for this extension")
            latest = max(statuses, key=lambda s: (s[3]["status"] in TERMINAL_STATES, s[0], s[1]))
            candidates.append((at, latest, budget, budget_path, handoff_path))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            reason = "missing or unreadable extension receipt" if isinstance(exc, OSError) else str(exc)
            selection["ignored_extensions"].append({"generation": directory.name, "reason": reason})
    if not candidates:
        # A pilot has no extension handoff. Recover an independently observed
        # terminal response even when the last periodically saved status is old.
        terminal = []
        bound_path = folder / key / "active-bound.json"
        generation = read(bound_path).get("generation") if bound_path.exists() else None
        result_path = folder / key / "result.json"
        cancel_path = folder / key / "cancel.json"
        for path in (result_path, cancel_path):
            if not path.exists():
                continue
            try:
                receipt = read(path)
                if generation and receipt.get("generation", None if path == result_path else generation) != generation:
                    continue
                observations = ([receipt] if path == result_path else
                    [item for item in receipt.get("attempts", [])
                     if receipt.get("confirmed") is True and item.get("operation") == "retrieve"])
                for observation in observations:
                    response, at = observation.get("response"), observation.get("at")
                    if (not finite(at) or not isinstance(response, dict)
                            or response.get("status") not in TERMINAL_STATES
                            or any(response.get(k) != original.get(k)
                                   for k in ("id", "created_at", "model", "training_file", "validation_file"))):
                        continue
                    terminal.append((at, path == cancel_path, path, response))
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                continue
        if terminal:
            at, _, path, response = max(terminal, key=lambda item: (item[0], item[1]))
            selection.update(mode="verified_terminal_receipt", observed_at=at)
            return response, path, selection
        return original, original_path, selection
    _, latest, budget, budget_path, handoff_path = max(candidates, key=lambda item: item[0])
    selection.update(mode="verified_extension", generation=budget["generation"],
                     observed_at=latest[0], budget=budget,
                     budget_path=budget_path, handoff_path=handoff_path)
    return latest[3], latest[2], selection


def verify_preparation(folder: Path, key: str, request: dict, job: dict, original: dict) -> tuple[dict, Path, Path, dict]:
    """Bind each supported preparation to the frozen full-data baseline audit."""
    full_path = folder / "prepared-single-user-manifest.json"
    full = read(full_path)
    pilot = request.get("decision") == "Q28"
    path = folder / key / "prepared-manifest.json" if pilot else full_path
    prepared = read(path)
    grader_path = folder / key / "preparation/grader.json" if pilot else folder / "prepared-single-user-grader.json"
    extras = {}
    if (request["prepared_manifest_sha256"] != preparation_sha(prepared)
            or original["source_sha256"] != prepared["source_sha256"]
            or original["evaluation"] != prepared["evaluation"]):
        raise ValueError("Saved audit and preparation identities disagree")
    if (request["training_sha256"] != prepared["output_sha256"]["train.rft.jsonl"]
            or request["validation_sha256"] != prepared["output_sha256"]["val.rft.jsonl"]
            or request["grader"] != read(grader_path)):
        raise ValueError("Job, grader and prepared input identities disagree")
    transformed = prepared
    identity = request
    if pilot:
        if (prepared.get("experiment") != "all_label_feasibility_pilot"
                or prepared.get("original_preparation_manifest_sha256") != preparation_sha(full)
                or prepared.get("original_prepared_splits") != full["prepared_splits"]
                or prepared.get("original_output_sha256") != full["output_sha256"]
                or prepared["prepared_splits"]["val"] != full["prepared_splits"]["val"]
                or prepared["output_sha256"]["val.rft.jsonl"] != full["output_sha256"]["val.rft.jsonl"]
                or prepared["training_message_transform"] != full["training_message_transform"]):
            raise ValueError("Pilot no longer preserves its full-data preparation or validation")
        for name in ("selected-train-ids.json", "label-counts.json", "grader.json"):
            artifact_path = folder / key / "preparation" / name
            if sha(artifact_path) != prepared["output_sha256"][name]:
                raise ValueError("Pilot selection or grader artifact hash mismatch")
        if read(folder / key / "preparation/manifest.json") != prepared:
            raise ValueError("Pilot public preparation copies disagree")
        transformed = full
        # The first pilot request predates public upload IDs. Its separate
        # verified journal export binds input bytes to service file identities.
        bindings_path = folder / key / "submission-bindings.json"
        bindings = read(bindings_path)
        admission_path = folder / key / "training-submit.json"
        admission = read(admission_path)["response"]
        for name in ("model", "route", "endpoint_sha256", "prepared_manifest_sha256", "grader_sha256"):
            if bindings.get(name) != request.get(name):
                raise ValueError("Pilot submission binding differs from request")
        if (bindings.get("job_id") != admission.get("id")
                or bindings.get("created_at") != admission.get("created_at")
                or admission.get("suffix") != request.get("suffix")):
            raise ValueError("Pilot admission identity differs from verified journal")
        for label in ("training", "validation"):
            if (bindings[label]["sha256"] != request[f"{label}_sha256"]
                    or bindings[label]["id"] != admission.get(f"{label}_file")):
                raise ValueError("Pilot uploaded input identity differs from verified journal")
        identity = admission
        extras.update(submission_bindings=bindings_path, admission=admission_path)
        bound_path = folder / key / "active-bound.json"
        bound = read(bound_path)
        if (bound.get("job_id") != admission["id"] or bound.get("created_at") != admission["created_at"]
                or bound.get("budget_sha256") != request.get("budget_sha256")
                or bound.get("estimate_usd") != request["estimate_usd"]
                or bound.get("cancel_at") != admission["created_at"] + request["cancel_after_minutes"] * 60
                or bound.get("absolute_deadline") != bound["cancel_at"] + request["cancellation_buffer_minutes"] * 60):
            raise ValueError("Pilot time or cost bound differs from its accepted job")
        extras["active_bound"] = bound_path
        for response in (admission, job):
            reinforcement = ((response.get("method") or {}).get("reinforcement") or {})
            grader = reinforcement.get("grader") or {}
            if any(grader.get(k) != request["grader"].get(k) for k in ("type", "source")):
                raise ValueError("Pilot service grader differs from requested grader")
    if (any(job.get(k) != identity.get(k) for k in ("model", "training_file", "validation_file"))
            or pilot and any(job.get(k) != identity.get(k) for k in ("id", "created_at"))):
        raise ValueError("Job, grader and prepared input identities disagree")
    for split in ("train", "val"):
        if (transformed["prepared_splits"][split]["source_prompt_messages_sha256"]
                != original["prepared_splits"][split]["prompt_messages_sha256"]):
            raise ValueError("Training transformation source prompt hash mismatch")
    return prepared, path, grader_path, extras


def refresh(root: Path = ROOT, key: str = "oss120b-user-v2") -> dict:
    if not key or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in key):
        raise ValueError("Run key must contain lowercase letters, digits and hyphens")
    folder = root / "evidence/lab02/preview"
    out = folder / "trackA"
    destination = out / "manifest.json"
    if destination.exists() and read(destination).get("kind") != KIND:
        raise ValueError("Refusing to overwrite a comparison-pack manifest")
    request = read(folder / key / "training-request.json")
    job, status_path, selection = select_status(folder, key, request)
    audit = read(folder / "baseline-reuse.json")
    original = read(folder / "prepared-manifest.json")
    if (audit.get("status") != "passed"
            or audit["prepared_manifest_sha256"] != sha(folder / "prepared-manifest.json")):
        raise ValueError("Saved audit and preparation identities disagree")
    prepared, prepared_path, grader_path, extra_receipts = verify_preparation(folder, key, request, job, original)
    for name in ("terminal-artifacts", "guard-loss-rescue"):
        receipt_path = folder / key / f"{name}.json"
        if receipt_path.is_file():
            extra_receipts[name.replace("-", "_")] = receipt_path
    for saved in audit["models"].values():
        try:
            source = Path(saved["source"])
            logical = (root / source).resolve()
            if source.is_absolute() or not logical.is_relative_to((root / "evidence").resolve()):
                raise ValueError("Saved prediction source must stay within repository evidence")
            resolve_historical(logical, saved["sha256"], root)
        except (ValueError, OSError) as exc:
            raise ValueError("Saved baseline/comparator prediction hash mismatch") from exc

    def ref(relative: str) -> dict:
        path = root / relative
        return {"path": relative, "sha256": sha(path)}

    def artifact(name: str, needs: str) -> dict:
        paths = sorted(out.glob(name))
        return {"status": "present_not_validated" if paths else "unavailable",
                "files": [ref(p.relative_to(root).as_posix()) for p in paths if p.is_file()],
                "needed_for_acceptance": needs}

    artifacts = {
        "scorecard.md": artifact("scorecard.md", "RFT, same-model base and labelled SFT metrics; paired 95% CI, n and identities."),
        "scorecard.html": artifact("scorecard.html", "Rendered scorecard inspected at delivery size."),
        "charts/*.png": artifact("charts/*.png", "Before/after metrics, per-class deltas, confusion matrices and Lab 2 label-space sweep."),
        "examples.md": artifact("examples.md", "Five measured wins and at least two regressions or unchanged cases."),
        "training.png": artifact("training.png", "Actual job reward telemetry, labelled as supporting evidence only."),
        "cost_latency.md": artifact("cost_latency.md", "Measured tokens/latency, cost per 1,000 including hosting, p50/p95 and break-even."),
        "manifest.json": {"status": "partial", "needed_for_acceptance":
                          "This index records known inputs and receipts; tuned serving/evaluation identity and measured costs remain outstanding."},
    }
    model_id = job.get("fine_tuned_model")
    terminal = job.get("status") in TERMINAL_STATES
    phase = ("trained_model_reported_evaluation_required" if model_id else
             "attempt_terminal_without_trained_model" if terminal else "awaiting_training_outcome")
    metadata = job.get("metadata") or {}
    reported = ((job.get("method") or {}).get("reinforcement") or {}).get("hyperparameters")
    status_relative = status_path.relative_to(folder).as_posix()
    extension = selection.get("budget")
    allowance = extension["estimate_usd"] if extension else request["estimate_usd"]
    cost = {"training_allowance_usd": allowance,
            "training_reservation_usd": None if terminal else allowance,
            "allowance_status": "historical_terminal_attempt" if terminal else "active_attempt_allowance",
            "original_training_reservation_usd": request["estimate_usd"], "actual_billed_usd": None,
            "qualification": "An allowance is not measured spending or an invoice. After termination, consult SPEND.md for the retained planning estimate and released balance.",
            "spend_reconciliation": "evidence/SPEND.md",
            "original_requested_cancel_after_minutes": request["cancel_after_minutes"],
            "cancellation_buffer_minutes": extension["cancellation_buffer_seconds"] / 60 if extension else request["cancellation_buffer_minutes"]}
    if extension:
        cost.update(additional_reservation_usd=extension["additional_reservation_usd"],
                    cancel_at_utc=datetime.fromtimestamp(extension["cancel_at"], UTC).isoformat(),
                    absolute_deadline_utc=datetime.fromtimestamp(extension["absolute_deadline"], UTC).isoformat())
    elif "active_bound" in extra_receipts:
        active_bound = read(extra_receipts["active_bound"])
        cost.update(cancel_at_utc=datetime.fromtimestamp(active_bound["cancel_at"], UTC).isoformat(),
                    absolute_deadline_utc=datetime.fromtimestamp(active_bound["absolute_deadline"], UTC).isoformat())
    estimated, created = job.get("estimated_finish"), job.get("created_at")
    window_minutes = ((extension["cancel_at"] - created) / 60 if extension and finite(created)
                      else request["cancel_after_minutes"])
    duration = {"status": "terminal_receipt_available" if terminal else "unresolved",
        "qualification": "A service finish estimate is not measured step throughput or a completion guarantee. Queue time counts against the creation-based client window."}
    if finite(estimated) and finite(created) and estimated > created:
        duration.update(service_estimated_finish_utc=datetime.fromtimestamp(estimated, UTC).isoformat(),
                        service_estimated_elapsed_minutes=(estimated - created) / 60,
                        cancellation_window_minutes=window_minutes,
                        service_estimate_to_window_ratio=(estimated - created) / (60 * window_minutes),
                        service_estimate_exceeds_window=estimated - created > 60 * window_minutes)
    manifest = {
        "schema_version": 1, "kind": KIND, "status": "incomplete", "phase": phase,
        "status_scope": "RFT comparison evidence; separate from the optional preview delivery disposition.",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "freshness": "Snapshot of saved local receipts; this command makes no cloud calls.",
        "run_key": key, "job": {"id": job["id"], "status": job["status"],
            "base_model": metadata.get("base_model", job.get("model")),
            "base_version": metadata.get("model_version"), "fine_tuned_model": model_id,
            "result_files": job.get("result_files"), "trained_tokens": job.get("trained_tokens"),
            "created_at": job.get("created_at"), "finished_at": job.get("finished_at"),
            "estimated_finish": job.get("estimated_finish")},
        "receipts": {"request": ref(f"evidence/lab02/preview/{key}/training-request.json"),
            "status": ref(status_path.relative_to(root).as_posix()),
            "baseline_audit": ref("evidence/lab02/preview/baseline-reuse.json"),
            "preparation": ref(prepared_path.relative_to(root).as_posix()),
            "grader": ref(grader_path.relative_to(root).as_posix()),
            **{name: ref(path.relative_to(root).as_posix()) for name, path in extra_receipts.items()}},
        "data": {"source_sha256": prepared["source_sha256"], "evaluation": prepared["evaluation"],
            "request_preparation_sha256": preparation_sha(prepared),
            "preparation_binding": "Reconstructed preview_rft JSON serialization; public evidence byte hash is recorded separately.",
            "training_message_transform": prepared["training_message_transform"],
            "experiment": prepared.get("experiment", "full_data_rft"),
            "subset_selection": prepared.get("subset_selection")},
        "hyperparameters": {"requested": request["hyperparameters"], "service_reported": reported},
        "grader": request["grader"],
        "cost": cost,
        "status_selection": {k: v for k, v in selection.items() if k not in {"budget", "budget_path", "handoff_path"}},
        "saved_baselines": audit["models"],
        "comparison": {"status": "unavailable", "rft_predictions": None,
            "paired_difference": None, "paired_ci95": None, "quality_conclusion": "not_assessed",
            "reason": "No reviewed RFT serving and held-out comparison evidence has been supplied to this index."},
        "required_artifacts": artifacts, "repair_routes_exhausted": False,
        "duration_feasibility": duration,
        "next_required_action": "If a usable adapter is produced, deploy it under the T11 owned serving window, score the frozen 300 test and 20 realistic rows with their original prompts, and replace this index with the reviewed PLAN section 7 pack.",
    }
    disposition_path = folder / key / "delivery-disposition.json"
    if disposition_path.exists():
        disposition = read(disposition_path)
        if (disposition.get("schema_version") != 1 or disposition.get("decision") != "Q29"
                or disposition.get("decided_by") != "copilot"
                or disposition.get("job_id") != job["id"]
                or disposition.get("delivery_disposition") != "bounded_preview_limitation"
                or disposition.get("no_new_training") is not True
                or disposition.get("full_comparison_produced") is not False
                or disposition.get("technical_recovery_routes_exhausted") is not False
                or not terminal or model_id
                or not isinstance(disposition.get("future_preconditions"), list)
                or not disposition["future_preconditions"]
                or not all(isinstance(v, str) and v.strip() for v in disposition["future_preconditions"])):
            raise ValueError("Delivery disposition does not match this terminal attempt and bounded scope")
        manifest["receipts"]["delivery_disposition"] = ref(disposition_path.relative_to(root).as_posix())
        manifest["delivery_disposition"] = {name: disposition[name] for name in (
            "decision", "decided_by", "delivery_disposition", "no_new_training", "full_comparison_produced",
            "technical_recovery_routes_exhausted", "future_preconditions")}
        manifest["next_required_action"] = (
            "No new training is planned for this delivery. A future experiment requires a telemetry-informed batch-size design, "
            "a separate budget, independent proof that the guard survives its owner session, and a verified 120b LoRA lifecycle. "
            "Only then can a usable adapter be served and scored on the frozen 300 test plus 20 realistic rows with the full PLAN section 7 pack. "
            "Technical recovery routes are not declared exhausted.")
    telemetry_summary = folder / key / "training-telemetry.json"
    telemetry_chart = folder / key / "training-telemetry.png"
    if telemetry_summary.exists() and telemetry_chart.exists() and "terminal_artifacts" in extra_receipts:
        saved_telemetry = read(telemetry_summary)
        if (saved_telemetry.get("job_id") != job["id"]
                or saved_telemetry.get("source_sha256") != sha(extra_receipts["terminal_artifacts"])):
            raise ValueError("Supporting telemetry no longer matches the archived job results")
        manifest["supporting_telemetry"] = {
            "summary": ref(telemetry_summary.relative_to(root).as_posix()),
            "chart": ref(telemetry_chart.relative_to(root).as_posix()),
            "qualification": "Training reward telemetry only; no adapter or frozen-test quality comparison."}
    lines = ["# Lab 2 Track A RFT evidence index", "",
        f"Snapshot generated {manifest['generated_at_utc']} from saved local receipts. No cloud calls were made.", "",
        f"**RFT comparison incomplete.** The [latest saved job receipt](../{status_relative}) reports `{job['status']}` "
        f"for `{job['id']}`. Phase: `{phase}`. "
        f"The receipt reports base `{manifest['job']['base_model']}` version `{manifest['job']['base_version']}`.", "",
        "**No RFT quality conclusion is available.** Missing predictions or intervals are unavailable, not zero. "
        "The phrase 'no significant difference' applies only after a paired comparison exists; it does not describe this missing result.", "",
        f"The [current request](../{key}/training-request.json) identifies this attempt. "
        f"Its preparation uses a [recorded training-only message conversion](../{prepared_path.relative_to(folder).as_posix()}). "
        "Frozen inference prompts remain unchanged. Pending work is not an exhausted blocker.", "",
        ("This attempt is terminal without a reported trained model. Serving and paired evaluation remain unavailable for this attempt. "
         "The index does not mark all recovery routes exhausted." if terminal and not model_id else
         "The saved receipt reports a trained model; serving compatibility and the full frozen evaluation still require evidence." if terminal else
         "The service finish estimate does not guarantee completion inside the bounded window. Duration feasibility and the possibility of no usable adapter remain explicit risks. Any changed allowance or watchdog deadline needs its own receipt."), "",
        "If cancellation or failure produces no usable adapter, the RFT predictions, paired interval and quality artifacts stay unavailable. "
        "A listed checkpoint alone does not prove an adapter can be served. If a usable adapter is produced, the full frozen evaluation remains required.", "",
        "## Saved baselines, not RFT results", "",
        "The [reuse audit](../baseline-reuse.json) binds the original prompts, splits and saved response hashes. "
        "This index also verifies that the repaired preparation retains those source/evaluation identities. "
        "Realistic rows are agent-written stand-ins, not human gold.", "",
        "| Model role | Validation | Synthetic test | Realistic |", "|---|---:|---:|---:|"]
    for key_name, saved in audit["models"].items():
        metrics = [f"{saved['metrics'][s]['exact_code_correct']:g}/{saved['metrics'][s]['rows']}" for s in ("val", "test", "realistic")]
        lines.append(f"| {saved['role']} ({saved['model']}) | " + " | ".join(metrics) + " |")
    lines += ["", "The smaller SFT model is a cross-model comparator. It cannot isolate the effect of RFT versus SFT. "
              "No runtime or quantization equivalence has been established for future adapter serving.", "",
              "## PLAN section 7 artifact status", "", "| Required artifact | Status | Acceptance still needed |", "|---|---|---|"]
    for name, item in artifacts.items():
        lines.append(f"| `{name}` | {item['status']} | {item['needed_for_acceptance']} |")
    lines += ["", "File presence alone is not validation. No empty charts, invented rewards or placeholder quality scores are created.", "",
        "## Future experiment" if "delivery_disposition" in manifest else "## Remaining work",
        "", manifest["next_required_action"], "",
        "The [manifest](manifest.json) separates requested and service-reported hyperparameters. "
        "A null service value is unreported, not proof that the requested value was applied. " +
        (f"The historical authorized allowance was USD {allowance:g}; it is not a currently active reservation. " if terminal else
         f"The currently indexed allowance is USD {allowance:g}. ") +
        "Actual billing is unavailable; the spend log holds any later planning-estimate reconciliation. "
        "Keep [spend](../../../SPEND.md), [resources](../../../RESOURCES.md), serving and cleanup receipts aligned.", "",
        "Refresh this incomplete index from the repository root after the owner saves a new job receipt:", "",
        "```powershell", f".\\.venv\\Scripts\\python.exe -m labs.lab02.preview_index --key {key}", "```", "",
        "The command refuses to overwrite a final comparison manifest.", "", "## Sources", "",
        "- [Required evidence standard](../../../../the build plan (not published)#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)",
        "- [Serving and acceptance guide](../../../../docs/labs/lab02-preview.md)",
        "- [Baseline reuse audit](../baseline-reuse.json)",
        "- [Original preparation](../prepared-manifest.json)",
        f"- [Current preparation](../{prepared_path.relative_to(folder).as_posix()})",
        f"- [Requested job configuration](../{key}/training-request.json)",
        f"- [Latest saved job status](../{status_relative})"]
    if prepared.get("experiment") == "all_label_feasibility_pilot":
        selection_details = prepared["subset_selection"]
        lines[4:4] = [
            f"This is the {selection_details['selected_training_rows']}-row all-label feasibility pilot, "
            f"selected from {selection_details['source_training_rows']} original training rows. "
            "The complete 100-row validation and frozen 300 test plus 20 realistic rows remain unchanged. "
            "It was not sized from measured throughput, and label coverage sampling changes the taxonomy mix and UNKNOWN frequency "
            f"([preparation](../{key}/preparation/manifest.json), [verified submission bindings](../{key}/submission-bindings.json)).", ""]
    if duration.get("service_estimate_exceeds_window"):
        outcome = ("The job was cancelled without a reported trained model; this is the observed outcome for this attempt."
                   if terminal and not model_id else
                   "An adapterless cancellation is the likely outcome under the current window unless actual progress proves otherwise.")
        lines[4:4] = [
            f"The [saved service estimate](../{status_relative}) was `{duration['service_estimated_finish_utc']}`, "
            f"{duration['service_estimated_elapsed_minutes']:g} minutes after creation, or "
            f"{duration['service_estimate_to_window_ratio']:.2f} times the {window_minutes:g}-minute cancellation window. "
            "Queue time counts against that window. This is a service estimate, not measured step throughput. " + outcome, ""]
    if "supporting_telemetry" in manifest:
        lines[4:4] = [
            f"[Archived reward telemetry](../{key}/training-telemetry.png) shows the reported training observations and "
            "the available validation observations. Missing validation values are omitted. "
            f"The [source archive](../{key}/terminal-artifacts.json) and [plot data](../{key}/training-telemetry.json) "
            "are supporting evidence only; they do not supply an adapter, frozen-test predictions or a paired comparison.", ""]
    if "delivery_disposition" in manifest:
        lines[4:4] = [
            f"**Delivery disposition: documented bounded-preview limitation.** The [lead's Q29 decision](../{key}/delivery-disposition.json) "
            "selects this outcome for the optional preview lane and directs no new training now. "
            "This is a delivery scope decision. It does not claim that the RFT comparison was produced, "
            "that the model improved, or that future technical recovery routes are exhausted.", ""]
        lines.append(f"- [Recorded delivery disposition](../{key}/delivery-disposition.json)")
    if extension:
        budget_relative = selection["budget_path"].relative_to(folder).as_posix()
        handoff_relative = selection["handoff_path"].relative_to(folder).as_posix()
        manifest["receipts"]["extension_budget"] = ref(selection["budget_path"].relative_to(root).as_posix())
        manifest["receipts"]["extension_handoff"] = ref(selection["handoff_path"].relative_to(root).as_posix())
        lines[4:4] = [
            f"The [verified handoff](../{handoff_relative}) transfers monitoring to generation `{extension['generation']}`. "
            f"Its [recorded allowance](../{budget_relative}) was USD {allowance:g}, "
            f"including USD {extension['additional_reservation_usd']:g} added to the original USD {request['estimate_usd']:g}. "
            f"The handoff authorized cancellation at `{cost['cancel_at_utc']}` and an absolute confirmation deadline of `{cost['absolute_deadline_utc']}`. "
            "The original `training-status.json` is historical after handoff. The original 55-minute window is not the active extension deadline.", ""]
    out.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key", default="oss120b-user-v2")
    args = parser.parse_args()
    manifest = refresh(key=args.key)
    print(json.dumps({"status": manifest["status"], "phase": manifest["phase"], "job": manifest["job"]}, indent=2))


if __name__ == "__main__":
    main()
