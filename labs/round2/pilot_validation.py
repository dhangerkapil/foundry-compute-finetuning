"""Durable, sequential validation of the six declared T78 pilots.

Start the independent serving watcher before this queue. Only training receipts
and validation evidence are inspected. A recorded or uncertain validation attempt
is never replayed, and selection never launches final training.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import math
import time

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save
from labs.lab01.live import account_hash
from . import run, select, serving
from .model_identity import training_model_matches

FINISHED = {"selected", "no_eligible_candidate", "needs_reconciliation", "deadline_reached"}
CANDIDATE_TERMINAL = {"complete", "training_failed", "needs_reconciliation"}
START_MARGIN = serving.LIFETIME_SECONDS + 300


def _stamp(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat()


def _declared():
    return {run.candidate_id(pack, ep): {"candidate_id": run.candidate_id(pack, ep),
            "pack": pack, "epochs": ep, "status": "waiting_for_training"}
            for pack in run.PILOTS for ep in (1, 2, 3)}


def _persist(state, settings, now):
    state["updated_at"] = _stamp(now)
    save(run.LOCAL / "pilot-validation/state.json", state)
    save(run.PUBLIC / "pilot-validation/status.json", state, settings)


def _load(settings, hours, now):
    spec = run.recipe()
    if spec.get("epochs") != [1, 2, 3] or spec.get("pilot_packs") != list(run.PILOTS):
        raise ValueError("Queue requires the complete declared six-pilot grid")
    recipe_sha = hash_file(run.PUBLIC / "recipe.json")
    path = run.LOCAL / "pilot-validation/state.json"
    if not path.exists():
        return spec, {"schema_version": 1, "task": "T78", "status": "waiting",
            "recipe_sha256": recipe_sha, "account_sha256": account_hash(settings),
            "started_epoch": now, "deadline_epoch": now + hours * 3600,
            "started_at": _stamp(now), "candidates": _declared()}
    state = run.read(path)
    if (state.get("task") != "T78" or state.get("schema_version") != 1
            or state.get("recipe_sha256") != recipe_sha
            or state.get("account_sha256") != account_hash(settings)
            or set(state.get("candidates", {})) != set(_declared())):
        raise ValueError("Queue receipt belongs to another account, recipe or pilot grid")
    start, end = state.get("started_epoch"), state.get("deadline_epoch")
    if (type(start) not in (int, float) or type(end) not in (int, float)
            or not math.isfinite(start) or not math.isfinite(end) or not 0 < end - start <= 72 * 3600):
        raise ValueError("Queue must retain its finite, original deadline")
    for cid, expected in _declared().items():
        if any(state["candidates"][cid].get(key) != expected[key] for key in ("candidate_id", "pack", "epochs")):
            raise ValueError("Queue candidate identity changed")
    return spec, state


def _training(settings, spec, state, item):
    folder = run.PUBLIC / "training" / item["candidate_id"]
    if (folder / "operational-cancellation.json").exists():
        raise ValueError("Operational training cancellation requires explicit disposition before validation")
    if not (folder / "submit.json").exists():
        return None, "submission_receipt_missing"
    admission = run.read(folder / "submit.json")
    expected_hp = {"n_epochs": item["epochs"], "learning_rate_multiplier": spec["learning_rate_multiplier"]}
    if (admission.get("candidate_id") != item["candidate_id"] or admission.get("pack") != item["pack"]
            or admission.get("recipe_sha256") != state["recipe_sha256"]
            or admission.get("account_sha256") != account_hash(settings)
            or admission.get("hyperparameters") != expected_hp
            or not admission.get("response", {}).get("id")
            or not admission.get("training_file") or not admission.get("validation_file")):
        raise ValueError("Pilot training admission differs from the declared candidate")
    if not (folder / "status.json").exists():
        return None, "training_status_missing"
    status = run.read(folder / "status.json")
    if (status.get("id") != admission["response"]["id"]
            or status.get("training_file") != admission["training_file"]
            or status.get("validation_file") != admission["validation_file"]
            or not training_model_matches(spec["model"], admission["response"].get("model"), status.get("model"))):
        raise ValueError("Pilot training status differs from its exact admission")
    if status.get("status") in {"cancelled", "canceled"}:
        raise ValueError("Operational training interruption requires explicit disposition before validation")
    binding = canonical_hash({key: status.get(key) for key in
                             ("id", "status", "model", "fine_tuned_model", "training_file", "validation_file")})
    if item.get("terminal_training_sha256") and item["terminal_training_sha256"] != binding:
        raise ValueError("Previously terminal pilot training identity changed")
    if status.get("status") in run.jobs.TERMINAL_STATES:
        item["terminal_training_sha256"] = binding
        item["job_id"] = status["id"]
    return status, "training_not_terminal"


def _worker_available(cid):
    try:
        with run.lock("validation-worker-" + cid):
            return True
    except OSError:
        return False


def _complete(settings, item):
    """Verify an existing completion without invoking serving or recreating it."""
    cid = item["candidate_id"]
    _, public = serving.paths(cid)
    path = public / "validation.json"
    if not path.exists():
        return False
    receipt = run.read(path)
    if receipt.get("status") != "complete":
        return False
    if (receipt.get("source") != serving.artifact(settings, item["pack"], item["epochs"])
            or receipt.get("cleanup_status") not in serving.TERMINAL):
        raise ValueError("Completed pilot validation artifact or cleanup is unproven")
    for effort in ("medium", "high"):
        entry = receipt.get("configurations", {}).get(effort, {})
        capture = run.PUBLIC / item["pack"] / "validation" / f"{cid}-{effort}-8192.json"
        if (entry.get("path") != capture.relative_to(run.ROOT).as_posix()
                or entry.get("sha256") != hash_file(capture)):
            raise ValueError("Completed pilot validation evidence changed")
    digest = hash_file(path)
    if item.get("validation_receipt_sha256") and item["validation_receipt_sha256"] != digest:
        raise ValueError("Previously completed pilot validation receipt changed")
    item.update(status="complete", reason="validated_and_cleaned_up",
                validation_receipt_sha256=digest,
                validation_receipt_path=path.relative_to(run.ROOT).as_posix())
    return True


def _fail(item, reason, exc=None):
    item.update(status="needs_reconciliation", reason=reason)
    if exc is not None:
        item["error"] = {"type": type(exc).__name__}


def _scan(settings, spec, state, clock):
    for cid, item in state["candidates"].items():
        enabled()
        if clock() >= state["deadline_epoch"]:
            break
        if item["status"] == "needs_reconciliation":
            continue
        try:
            status, waiting = _training(settings, spec, state, item)
            if status is None or status.get("status") not in run.jobs.TERMINAL_STATES:
                item.update(status="waiting_for_training", reason=waiting)
                continue
            if status["status"] == "failed":
                item.update(status="training_failed", training_status=status["status"], reason="training_terminal_without_model")
                continue
            if not _worker_available(cid):
                item.update(status="worker_busy", reason="live_validation_worker_lock")
                continue
            if _complete(settings, item):
                continue
            local, public = serving.paths(cid)
            if (item.get("attempt_started_at") or item.get("validation_receipt_sha256") or (local / "state.json").exists()
                    or (public / "intent.json").exists() or (public / "validation.json").exists()):
                _fail(item, "prior_validation_incomplete_or_uncertain_no_replay")
                continue
            if state["deadline_epoch"] - clock() < START_MARGIN:
                item.update(status="waiting_for_guard", reason="insufficient_queue_lifetime_for_validation")
                continue
            try:
                serving.check_guard(settings, state["recipe_sha256"])
            except (ValueError, FileNotFoundError) as exc:
                item.update(status="waiting_for_guard", reason="serving_guard_missing" if isinstance(exc, FileNotFoundError)
                            else "serving_guard_unready_or_mismatched")
                continue
            # Persist before invoking any serving operation. An interrupted call
            # can only be reconciled from a complete receipt, never re-invoked.
            item.update(status="validation_running", reason="validating_sequentially", attempt_started_at=_stamp(clock()))
            _persist(state, settings, clock())
            result = serving.validate_candidate(settings, item["pack"], item["epochs"])
            if result.get("status") != "complete" or not _complete(settings, item):
                _fail(item, "validation_did_not_complete")
        except Exception as exc:
            _fail(item, "validation_or_receipt_needs_reconciliation", exc)
        finally:
            _persist(state, settings, clock())


def _finish(state):
    candidates = list(state["candidates"].values())
    if not all(item["status"] in CANDIDATE_TERMINAL for item in candidates):
        return False
    if any(item["status"] == "needs_reconciliation" for item in candidates):
        state.update(status="needs_reconciliation", reason="one_or_more_pilots_require_reconciliation_selection_not_written")
        return True
    try:
        result = select.write(root=run.ROOT)
        state.update(status=result["status"], reason="all_declared_pilots_terminal_selection_written",
                     selection_sha256=result["selection_sha256"],
                     selection_file_sha256=hash_file(run.PUBLIC / "selection.json"))
    except Exception as exc:
        state.update(status="needs_reconciliation", reason="selection_failed",
                     selection_error={"type": type(exc).__name__})
    return True


def run_queue(settings, *, hours=12, poll_seconds=20, once=False, clock=None, sleeper=None):
    if type(hours) not in (int, float) or not math.isfinite(hours) or not 0 < hours <= 72:
        raise ValueError("Queue duration must be finite, positive and at most 72 hours")
    if type(poll_seconds) not in (int, float) or not math.isfinite(poll_seconds) or not 1 <= poll_seconds <= 60:
        raise ValueError("Queue polling must be between 1 and 60 seconds")
    clock, sleeper = clock or time.time, sleeper or time.sleep
    enabled()
    manager = run.lock("pilot-validation-queue")
    try:
        manager.__enter__()
    except OSError:
        return {"status": "busy", "reason": "another_live_pilot_validation_queue"}
    try:
        spec, state = _load(settings, hours, clock())
        if state["status"] in FINISHED:
            return state
        _persist(state, settings, clock())
        while clock() < state["deadline_epoch"]:
            enabled()
            if hash_file(run.PUBLIC / "recipe.json") != state["recipe_sha256"]:
                raise ValueError("Frozen recipe changed while queue was running")
            _scan(settings, spec, state, clock)
            if _finish(state):
                _persist(state, settings, clock())
                return state
            state.update(status="waiting", reason="waiting_for_training_guard_or_worker")
            if state["deadline_epoch"] - clock() < START_MARGIN:
                state.update(status="deadline_reached", reason="no_new_validation_can_fit_before_original_deadline")
                _persist(state, settings, clock())
                return state
            _persist(state, settings, clock())
            if once:
                return state
            sleeper(min(poll_seconds, max(0, state["deadline_epoch"] - clock())))
        state.update(status="deadline_reached", reason="original_queue_deadline_reached")
        _persist(state, settings, clock())
        return state
    finally:
        manager.__exit__(None, None, None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours", type=float, default=12)
    parser.add_argument("--poll-seconds", type=float, default=20)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    from fsi_ft.config import Settings
    import json
    result = run_queue(Settings.load(), hours=args.hours, poll_seconds=args.poll_seconds, once=args.once)
    print(json.dumps({"status": result["status"], "reason": result["reason"]}), flush=True)
    return 0 if result["status"] in {"selected", "no_eligible_candidate"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
