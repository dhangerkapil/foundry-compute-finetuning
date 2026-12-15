"""Carry the T79 main run across the job runner's 24 h limit (F605, F611).

BuildCoordinator ends every job after 24 h, but main1's cost guard runs to an
absolute deadline 52 h after submission (O31). Two pieces close the gap:

    chain_r2.py finish --run main1 --after J1152
        One finish job: waits for the watch job, then deploys the tuned model,
        scores the frozen test split with a deadline inside this job's own
        24 h window and the deployment's delete-by, and deletes the
        deployment. Exit 4: the watcher handed off; 5: the score stopped at
        its deadline (cached answers kept); 6: too little window left to start;
        7: the job it waited for failed; 8: collect.json is missing or unreadable.

    chain_r2.py collect --run main1
        Collect the job's events, per-task results and the local regrade,
        stopping at the first failure with its exit code (F619). Every new
        watcher runs it after the job ends.

    chain_r2.py tick --run main1 --deadline 2026-12-15T08:51:05Z
        A 10-minute BuildCoordinator monitor, outside the job runner. It releases a
        deployment (the tuned one, or a parity or calibration diagnostic) that
        outlives its runner or its delete-by, deleting only what the run owns
        (finish_r2.release, F759, F760), starts
        the next watcher (same --deadline) and finish job when a watcher
        hands off, and starts a new finish job after exit 5 or 6. It records
        the pace (progress_r2.py --once) and, with --stall-at, the O32 check:
        a retry with no step event by then is stalled, so it writes
        <run>/o32-check.json once, tells the lead and sends T79 back to its
        owner to cancel and resubmit. A finish job starts only once the job
        it waits for has ended: a finish job left waiting for hours was
        stopped from outside twice (J1241, J1274; rc 1, empty log), so the
        tick does the waiting. One stopped while that job still runs had only
        waited, so it goes back to pending and is not a re-run. A finish job
        that ends without a result is re-run (after a fresh collect when
        collect.json is missing or the collection failed) at most twice, then
        the lead and owner are told.
        Every bus message is retried on later ticks until BuildCoordinator
        acknowledges it (F621). Its state lives in the git-ignored
        outputs/lab04-r2/<run>/chain.json (O15), written atomically; an
        unreadable state is rebuilt from the job registry (F620).

    chain_r2.py sweep --run main2
        Only the tick's release step, for a monitor that guards a diagnostic
        runner (finish_r2.py parity, calibration_parity.py) when no tick runs.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from argparse import Namespace
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
LOCAL = ROOT / "outputs" / "lab04-r2"
JOBS = ROOT / ".agents" / "coord" / "jobs"
COORDINATOR_CLI = Path(os.environ.get("LOCALAPPDATA", "")) / "BuildCoordinator" / "bin" / "coordinator.cmd"
PY = r".\.venv\Scripts\python.exe"
RUNNING = ("starting", "running", "queued", "pending")
WINDOW_MINUTES = 1440  # the job runner's limit
HANDOFF_MINUTES = 1320
RESERVE_SECONDS = 30 * 60  # deletion and receipts after the score deadline
MIN_FINISH_SECONDS = 3 * 3600
PACE_TIMEOUT_SECONDS = 300  # one progress_r2.py --once read, including sign-in
MAX_RECOVERIES = 2  # finish jobs re-run per run before the owner is called back
TERMINAL = ("succeeded", "failed", "cancelled")
REGRADE = ("--split", "test", "--steps", "first,last", "--pack-commit", "2731c3f")
sys.path.insert(0, str(HERE))
import finish_r2  # noqa: E402  (receipts and lifecycles only; it imports no Azure client at load)


def stamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def job(job_id):
    path = JOBS / job_id / "job.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def python(*args, timeout=None):
    print(stamp(), "run", " ".join(args), flush=True)
    try:
        return subprocess.run([sys.executable, *args], cwd=ROOT, timeout=timeout).returncode
    except subprocess.TimeoutExpired:
        return 124


def receipt(path):
    """A lifecycle receipt, or None when it is absent or unreadable (a torn write)."""
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else None
    except (OSError, ValueError):
        return None


def save(path, value):
    """Atomic: an interrupted write leaves the old file or none, never a torn one (F620)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    os.replace(part, path)


def registry(kind, run):
    """This run's T79 jobs of one kind, oldest first, read from the job registry:
    watch, finish or collect, or the runner of a diagnostic deployment (parity,
    parity-calibrated or calibration, with --run anywhere in its arguments)."""
    pattern = {"watch": r"run_r2\.py watch --run ", "finish": r"chain_r2\.py finish --run ",
               "collect": r"chain_r2\.py collect --run ",
               "parity": r"finish_r2\.py parity(?=\s)(.*\s)?--run[\s=]",
               "parity-calibrated": r"finish_r2\.py parity-calibrated(?=\s)(.*\s)?--run[\s=]",
               "calibration": r"calibration_parity\.py(?=\s)(.*\s)?--run[\s=]"}[kind] + re.escape(run) + r"(\s|;|$)"
    found = [v for v in (receipt(p) for p in JOBS.glob("J*/job.json"))
             if v and v.get("task") == "T79" and re.search(pattern, v.get("command") or "")
             and (kind != "collect" or "run_r2.py watch" not in v["command"])]  # a watcher collects too
    return sorted(found, key=lambda v: v.get("created") or "")


def collect(args):
    for script, *rest in (("run_r2.py", "collect"), ("run_r2.py", "per-task"), ("regrade_steps.py",)):
        extra = REGRADE if script == "regrade_steps.py" else ()
        rc = python(str(HERE / script), *rest, "--run", args.run, *extra)
        if rc != 0:
            print(stamp(), script, *rest, "failed with rc", rc, flush=True)
            return rc
    return 0


def finish(args):
    started = time.time()
    if args.after:
        while job(args.after).get("status") in RUNNING:
            time.sleep(120)
        ended = job(args.after)
        print(stamp(), args.after, "ended:", ended.get("status"), "rc", ended.get("rc"), flush=True)
        if ended.get("rc") == 3:
            return 4
        if ended.get("rc") != 0:  # the tick decides whether the guard goes on
            return 7
    collected = receipt(EVIDENCE / args.run / "collect.json")
    if collected is None:  # not the same as "did not succeed": the tick re-collects (F619)
        print(stamp(), "collect.json is missing or unreadable", flush=True)
        return 8
    if (collected.get("job") or {}).get("status") != "succeeded":
        # No model to deploy: the descriptive Step 0 against last-step record
        # only (pre-registration rules 1 and 3; score_r2 report makes no claim).
        print(stamp(), "job did not succeed; descriptive report only", flush=True)
        return python(str(HERE / "score_r2.py"), "report", "--run", args.run)
    window_end = started + WINDOW_MINUTES * 60 - 120
    if window_end - time.time() < MIN_FINISH_SECONDS:
        print(stamp(), "too little of this job's window left to deploy and score", flush=True)
        return 6
    rc = 1
    try:
        if python(str(HERE / "finish_r2.py"), "deploy", "--run", args.run, "--owner-hours", str(args.owner_hours)) == 0:
            created = json.loads((EVIDENCE / args.run / "deployment-create.json").read_text(encoding="utf-8"))
            delete_by = datetime.fromisoformat(created["delete_by"]).timestamp()
            deadline = min(window_end, delete_by) - RESERVE_SECONDS
            rc = python(str(HERE / "finish_r2.py"), "score", "--run", args.run,
                        "--deadline", datetime.fromtimestamp(deadline, UTC).isoformat(timespec="seconds"))
    finally:
        python(str(HERE / "finish_r2.py"), "delete", "--run", args.run)
    if rc == 0:
        rc = python(str(HERE / "replay_bundle.py"), "--runs", args.run)
    return rc


def agentbus_argv():
    """The CLI's Python entry, read from coordinator.cmd, or None.

    Never coordinator.cmd itself: cmd.exe splits the JSON argument at & and quotes,
    so a job command such as '& .\\.venv\\...' was cut and run by cmd (14 Dec).
    """
    try:
        paths = re.findall(r'"([^"]+)"', COORDINATOR_CLI.read_text(encoding="utf-8"))
    except OSError:
        return None
    return [paths[0], "-X", "utf8", paths[1]] if len(paths) >= 2 else None


def bus(tool, arguments):
    """Call an BuildCoordinator tool as the T79 owner (agent_a), as the agent's own sessions do."""
    argv = agentbus_argv()
    if argv is None:  # fail closed: not acknowledged, retried next tick
        return Namespace(returncode=None, stdout="", stderr="BuildCoordinator CLI entry not found in " + str(COORDINATOR_CLI))
    return subprocess.run(argv + ["tool", tool, "--as", "agent_a", "--json", json.dumps(arguments)],
                          cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


def acknowledged(out):
    """True only when BuildCoordinator answered the call with a JSON result and no error (F621)."""
    try:
        value = json.loads(out.stdout)
    except (AttributeError, TypeError, ValueError):
        return False
    return (out.returncode == 0 and isinstance(value, dict) and not value.get("error")
            and value.get("ok", True) is not False)


def queue(state, key, text, call_owner):
    """A T79 notice for the lead and, with call_owner, T79 sent back to its owner; sent by deliver."""
    if key not in state["outbox"]:
        calls = [{"tool": "post_notice", "arguments": {"task_id": "T79", "text": text}, "done": None}]
        if call_owner:
            calls.append({"tool": "update_task", "done": None,
                          "arguments": {"task_id": "T79", "status": "changes_requested", "note": text}})
        state["outbox"][key] = calls


def deliver(state, note):
    """Send every queued call BuildCoordinator has not acknowledged; later ticks retry the rest."""
    for key, calls in state["outbox"].items():
        for call in calls:
            if not call["done"]:
                try:
                    out = bus(call["tool"], call["arguments"])
                except OSError as exc:  # for example the CLI missing for a moment
                    out = Namespace(returncode=None, stdout="", stderr=str(exc))
                if acknowledged(out):
                    call["done"] = stamp()
                else:
                    note(key + ": " + call["tool"] + " not acknowledged (rc " + str(getattr(out, "returncode", None))
                         + "); retried next tick")


def start_job(name, command):
    out = bus("start_job", {"task_id": "T79", "name": name, "command": command, "cwd": str(ROOT),
                            "timeout_minutes": WINDOW_MINUTES})
    found = re.search(r'"job_id":\s*"(J\d+)"', out.stdout)
    if out.returncode != 0 or not found:
        raise RuntimeError((out.stdout + out.stderr).strip()[:300])
    return found.group(1)


def watch_command(run, deadline):
    return (f"& {PY} labs\\lab04\\r2\\run_r2.py watch --run {run} --deadline {deadline} "
            f"--handoff-minutes {HANDOFF_MINUTES} --poll-seconds 120; if ($LASTEXITCODE -eq 3) {{ exit 3 }}; "
            f"Start-Sleep -Seconds 900; {collect_command(run)}; exit $LASTEXITCODE")


def collect_command(run):
    return f"& {PY} labs\\lab04\\r2\\chain_r2.py collect --run {run}"


def finish_command(run, after=None):
    return f"& {PY} labs\\lab04\\r2\\chain_r2.py finish --run {run}" + (f" --after {after}" if after else "")


def recovered(args, state_path):
    """The tick's state, or one rebuilt from the job registry when chain.json is unreadable (F620)."""
    state = receipt(state_path)
    if state and all(isinstance(state.get(k), str) for k in ("watch", "finish")):
        state.setdefault("log", [])
        state.setdefault("outbox", {})
        state.setdefault("recoveries", [])
        return state
    state = {"watch": args.watch, "finish": args.finish, "log": [], "outbox": {}, "recoveries": []}
    if not state_path.exists():
        return state  # first tick
    watches, finishes = registry("watch", args.run), registry("finish", args.run)
    if watches:
        state["watch"] = watches[-1]["id"]
    if finishes:
        state["finish"] = finishes[-1]["id"]
        # A finish job older than the newest watcher was replaced at a hand-off.
        if (watches and finishes[-1].get("created", "") < watches[-1].get("created", "")
                and finishes[-1].get("status") not in RUNNING):
            state["finish"] = "pending"
    collects = registry("collect", args.run)
    if collects:
        state["collect"] = collects[-1]["id"]
    state["log"] = [stamp() + " chain.json was unreadable; rebuilt from the job registry (watch " + state["watch"]
                    + ", finish " + state["finish"] + "); unacknowledged messages are sent again"]
    return state


def sweep(run, finish_job=None, note=print):
    """1. Cleanup that survives a runner ending mid-score, or between the
    deployment PUT and its receipt: every lifecycle's intent is written before
    the PUT (the tuned deployment and the parity, calibrated-parity and
    calibration diagnostics, F760). A torn or unreadable later receipt never
    hides a readable intent, and an unreadable deletion receipt counts as no
    deletion. Whether a runner still runs is read from the job registry, so
    lost state never hides one and never stops this cleanup (F620). The
    release itself is finish_r2.py delete, which deletes only what the run
    owns (F759)."""
    for lifecycle, kind in (("tuned", "finish"), ("parity", "parity"), ("parity-calibrated", "parity-calibrated"),
                            ("calibration", "calibration")):
        latest = finish_r2.pending(finish_r2.lifecycle_paths(run, lifecycle, root=EVIDENCE))
        if latest is None:
            continue
        running = (any(j.get("status") in RUNNING for j in registry(kind, run))
                   or (kind == "finish" and bool(finish_job) and job(finish_job).get("status") in RUNNING))
        overdue = datetime.now(UTC) >= datetime.fromisoformat(latest["delete_by"])
        if not running or overdue:
            rc = python(str(HERE / "finish_r2.py"), "delete", "--run", run, "--lifecycle", lifecycle)
            note("released " + latest["name"] + " (" + lifecycle + "; runner running: " + str(running)
                 + ", past delete-by: " + str(overdue) + ", rc " + str(rc) + ")")


def tick(args):
    state_path = LOCAL / args.run / "chain.json"
    state = recovered(args, state_path)
    folder = EVIDENCE / args.run

    def note(text):
        state["log"] = (state["log"] + [stamp() + " " + text])[-40:]
        print(text, flush=True)

    sweep(args.run, state["finish"], note)
    # 2. Successors.
    watcher, finisher = job(state["watch"]), job(state["finish"])
    last_status = (receipt(folder / "watch.json") or {}).get("status")
    # A hand-off (exit 3), or a watcher that ran at least an hour and then
    # ended some other way (for example the runner's 24 h limit) while the
    # training job was last seen still running: the guard must go on.
    lost = (watcher.get("rc") != 0 and (watcher.get("seconds") or 0) >= 3600 and last_status not in TERMINAL)
    new_watch = new_collect = None
    try:
        if watcher and watcher.get("status") not in RUNNING and (watcher.get("rc") == 3 or lost):
            new_watch = start_job("T79 " + args.run + " watch (successor of " + state["watch"] + ", deadline "
                                  + args.deadline + ")", watch_command(args.run, args.deadline))
            note("watcher " + state["watch"] + " ended (rc " + str(watcher.get("rc")) + "); started " + new_watch)
            state["watch"] = new_watch
            if finisher.get("status") in RUNNING:
                bus("cancel_job", {"job_id": state["finish"], "reason": "its watcher handed off; a new finish job follows"})
            state["finish"] = "pending"
        # 2b. A finish job that ended without a result (F619), once the
        # training job has ended: re-collect first when collect.json is
        # missing or the collection failed, then a new finish job. A finish
        # job stopped from outside while its watcher or collect job still
        # runs (J1241, J1274) had only waited: it goes back to pending, not
        # counted as a re-run, and step 2c starts the next one after that
        # job. At most MAX_RECOVERIES re-runs; after that, and for a watcher
        # that stopped while the job still ran, the lead and the owner are told.
        rc = finisher.get("rc")
        watching = watcher.get("status") in RUNNING
        waiting_on = next((j for j in (state.get("collect"), state["watch"]) if j and job(j).get("status") in RUNNING),
                          None)
        if (state["finish"] != "pending" and finisher and finisher.get("status") not in RUNNING
                and rc not in (0, 4, 5, 6) and state["finish"] not in state["recoveries"]):
            ended = "finish job " + state["finish"] + " ended " + str(finisher.get("status")) + " rc " + str(rc)
            if waiting_on:
                state.setdefault("replaced", []).append(state["finish"])
                queue(state, "waited " + state["finish"], "T79 " + args.run + " chain: " + ended + " while "
                      + waiting_on + " still runs; it had only waited, so the next finish job starts once "
                      + waiting_on + " ends (not a re-run)", False)
                note(ended + " while " + waiting_on + " runs; finish pending, not a re-run")
                state["finish"] = "pending"
            elif last_status not in TERMINAL and not watching:
                if not lost and watcher.get("rc") != 3:
                    state["recoveries"].append(state["finish"])
                    queue(state, "stopped " + state["finish"], "T79 " + args.run + " chain stopped: " + ended
                          + " and watcher " + state["watch"] + " ended rc " + str(watcher.get("rc"))
                          + " while the training job was last seen " + str(last_status)
                          + "; nothing restarts it, the owner must start a watcher", True)
                    note(ended + "; watcher stopped early, owner called back")
            elif len(state["recoveries"]) >= MAX_RECOVERIES:
                state["recoveries"].append(state["finish"])
                queue(state, "gave up " + state["finish"], "T79 " + args.run + " chain stopped after "
                      + str(MAX_RECOVERIES) + " re-runs: " + ended + "; see .agents/coord/jobs/" + state["finish"]
                      + "/output.log", True)
                note(ended + "; re-run limit reached, owner called back")
            else:
                if receipt(folder / "collect.json") is None or rc in (7, 8):
                    new_collect = start_job("T79 " + args.run + " collect (chain_r2, after " + state["finish"] + ")",
                                            collect_command(args.run))
                    state["collect"] = new_collect
                    note(ended + "; started collect job " + new_collect)
                state["recoveries"].append(state["finish"])
                state["finish"] = "pending"
                queue(state, "re-run " + state["recoveries"][-1], "T79 " + args.run + " chain: " + ended
                      + "; re-running it (" + str(len(state["recoveries"])) + " of " + str(MAX_RECOVERIES) + ")", False)
        # 2c. The next finish job, once the job it follows has ended. A job
        # started this tick may not show as running yet; wait for it anyway.
        # It still gets --after, so it reads that job's exit code (4, 7).
        if state["finish"] == "pending" or (finisher.get("status") not in RUNNING and finisher.get("rc") in (5, 6)):
            state["finish"] = "pending"
            busy = new_watch or new_collect or next((j for j in (state.get("collect"), state["watch"])
                                                     if j and job(j).get("status") in RUNNING), None)
            if busy:
                if state.get("finish_waits_for") != busy:
                    note("the next finish job starts once " + busy + " ends")
                    state["finish_waits_for"] = busy
            else:
                after = state.get("collect") or state["watch"]
                new_finish = start_job("T79 " + args.run + " finish (chain_r2)", finish_command(args.run, after))
                note("started finish job " + new_finish + " after " + after)
                state["finish"] = new_finish
                state.pop("finish_waits_for", None)
    except RuntimeError as exc:  # for example the repo's job cap; the next tick retries
        note("could not start a job yet: " + str(exc))
    # 3. Pace (O31.4; replaces the J1154 poller, Q83) and the O32 stall check.
    check = folder / "o32-check.json"
    observed = None
    if job(state["watch"]).get("status") in RUNNING:
        observed = python(str(HERE / "progress_r2.py"), "--run", args.run, "--steps-expected", str(args.steps_expected),
                          "--cap-hours", str(args.cap_hours), "--once", timeout=PACE_TIMEOUT_SECONDS)
        if observed != 0:
            note("pace read failed (rc " + str(observed) + "); no O32 decision on this tick")
    value = receipt(LOCAL / args.run / "progress.json")
    decision = receipt(check)  # a torn decision counts as none and is made again
    # A job that ended is final, whichever read saw it: the last pace read or the watcher's (F624).
    ended = next((s for s in ((value or {}).get("status"), last_status) if s in TERMINAL), None)
    error = ((value or {}).get("error") or (receipt(folder / "watch.json") or {}).get("error")
             or ((receipt(folder / "collect.json") or {}).get("job") or {}).get("error"))
    if args.stall_at and not decision and (ended or (observed == 0 and value)):
        cutoff = datetime.fromisoformat(args.stall_at.replace("Z", "+00:00")).timestamp()
        # Only step events stamped before the cutoff count; later ones go to the forecast.
        retry_at = ((value or {}).get("steps_at") or []) if (value or {}).get("attempt", 0) >= 2 else []
        before = [t for t in retry_at if t < cutoff]
        # Any status short of an end counts: a retry re-queued for capacity
        # ("queued", "pending") is as stalled as one that runs without steps.
        stalled = (not ended and not before and datetime.fromisoformat(value["at"]).timestamp() >= cutoff)
        if ended or before or stalled:
            keep = {k: (value or {}).get(k) for k in ("at", "job", "status", "attempt", "attempt_starts", "steps_seen",
                                                       "steps_at", "minutes_per_step", "projected_training_hours",
                                                       "projected_finish", "projection_over_cap")}
            if ended == "succeeded":
                outcome = "main1 succeeded before the O32 decision; keep main1 (O32 rule 3), the finish job scores it"
            elif ended:
                outcome = ("main1 ended " + ended + " before the O32 decision (service error: " + json.dumps(error)
                           + "); O31 rule 5 applies: tell the lead with this error before resubmitting anything")
            elif stalled:
                outcome = ("stalled: no step event from the retry by " + args.stall_at + " (status "
                           + str(value.get("status")) + "); O32 rule 1 applies (cancel main1, resubmit the "
                           "identical recipe as main2)")
            else:
                outcome = "the retry logged steps before " + args.stall_at + "; keep main1 (O32 rule 3)"
            decision = {"at": stamp(), "rule": "O32", "outcome": outcome, "stalled": stalled, "ended": ended,
                        "error": error, "pace": keep, "note": "Pace only; no reward read."}
            save(check, decision)
            note(outcome)
    if decision:
        # Recorded once; delivery is retried until BuildCoordinator acknowledges it (F621).
        # Stalled or failed sends T79 back to its owner (cancel and resubmit, or report to the lead first).
        queue(state, "o32 " + decision["at"], "T79 O32 check (chain_r2 tick): " + decision["outcome"] + ". Pace: "
              + json.dumps(decision.get("pace")),
              decision.get("stalled", decision["outcome"].startswith("stalled")) or decision.get("ended") == "failed")
    # Service errors already sent to the lead, so one that arrives later is sent on its own (F634).
    sent = state.setdefault("errors_reported", [])

    def reported(value):
        if value and json.dumps(value, sort_keys=True) not in sent:
            sent.append(json.dumps(value, sort_keys=True))

    if decision and decision.get("ended"):
        reported(decision.get("error"))
    if ended == "cancelled" and decision and decision.get("stalled"):
        # The cancel the O32 stall decision directs (F633): not an O31 rule 5 event.
        queue(state, "ended cancelled", "T79 " + args.run + " training job ended cancelled, as the O32 stall "
              "decision directs; main2 may proceed (O32 rule 1)", False)
    elif ended in ("failed", "cancelled") and not (decision and decision.get("ended") == ended):
        # Any run, any time (O31 rule 5): the lead hears how it ended, with the service's error.
        if "ended " + ended not in state["outbox"]:
            reported(error)
        queue(state, "ended " + ended, "T79 " + args.run + " training job ended " + ended + " (service error: "
              + json.dumps(error) + "); O31 rule 5: tell the lead with this error before resubmitting anything",
              ended == "failed")
    if ended in ("failed", "cancelled") and error and json.dumps(error, sort_keys=True) not in sent:
        reported(error)
        directed = ended == "cancelled" and decision and decision.get("stalled")
        queue(state, "error " + str(len(sent)), "T79 " + args.run + " training job ended " + ended
              + "; the service error, known now: " + json.dumps(error)
              + (" (for the record: the O32 stall decision directed this cancel)" if directed else " (O31 rule 5)"),
              False)
    if (decision and not decision.get("stalled") and not decision.get("ended") and value
            and value.get("projected_finish") and not (decision.get("pace") or {}).get("projected_finish")):
        # Kept on Step 0 alone: the forecast follows once a training step gives one (F635, O31.4).
        queue(state, "forecast", "T79 " + args.run + " forecast (O31.4): " + json.dumps(
            {k: value.get(k) for k in ("at", "steps_seen", "minutes_per_step", "projected_training_hours",
                                       "projected_finish", "projection_over_cap")}) + ". Pace only; no reward read.",
              False)
    deliver(state, note)
    save(state_path, state)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["finish", "tick", "collect", "sweep"])
    parser.add_argument("--run", default="main1")
    parser.add_argument("--after", help="finish: the watch job to wait for")
    parser.add_argument("--owner-hours", type=float, default=8)
    parser.add_argument("--deadline", help="tick: the cost guard's absolute end, passed to every new watcher")
    parser.add_argument("--watch", default="J1152", help="tick: the current watch job (first tick only)")
    parser.add_argument("--finish", default="J1153", help="tick: the current finish job (first tick only)")
    parser.add_argument("--stall-at", help="tick: O32 stall time (ISO 8601 UTC); no retry step by then means stalled")
    parser.add_argument("--steps-expected", type=int, default=21, help="tick: planned steps, for the pace record")
    parser.add_argument("--cap-hours", type=float, default=52, help="tick: guard horizon after submission")
    args = parser.parse_args()
    os.chdir(ROOT)
    if args.action == "tick" and not args.deadline:
        parser.error("tick needs --deadline")
    sys.exit({"finish": finish, "tick": tick, "collect": collect,
              "sweep": lambda a: sweep(a.run) or 0}[args.action](args))


if __name__ == "__main__":
    main()
