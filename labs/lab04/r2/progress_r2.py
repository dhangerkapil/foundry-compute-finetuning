"""Record a running T79 RFT job's pace and projected job-hours (read-only).

Each poll writes outputs/lab04-r2/<run>/progress.json (git-ignored); the tracked
<run>/progress.json changes only when a step completes. It records minutes
per step since the current attempt's "Training started" (a retried job logs
"Training started (retry N)."), the service's estimated_finish, and a
projection of the current attempt's finish against the guard (hours after
submission). Earlier attempts' step times are kept as history. It never
cancels and never looks at rewards for any decision; the cost guard is
run_r2.py watch --deadline.

    progress_r2.py --run main1 --steps-expected 21 --cap-hours 52
    progress_r2.py --run main1 --steps-expected 21 --cap-hours 52 --once
"""
import argparse
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))

EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
LOCAL = ROOT / "outputs" / "lab04-r2"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="main1")
    parser.add_argument("--steps-expected", type=int, required=True,
                        help="planned training steps (assumption, recorded in the receipt)")
    parser.add_argument("--cap-hours", type=float, required=True, help="guard horizon in hours after submission")
    parser.add_argument("--exit-after-steps", type=int,
                        help="exit once the current attempt has reported this many training steps")
    parser.add_argument("--poll-seconds", type=float, default=600)
    parser.add_argument("--once", action="store_true", help="one poll, then exit (chain_r2.py tick runs it)")
    args = parser.parse_args()
    os.chdir(ROOT)
    from fsi_ft import jobs
    from fsi_ft.config import Settings
    import run_r2
    settings = Settings.load()
    folder = EVIDENCE / args.run
    while not (folder / "training-submit.json").exists():  # started beside the submit step
        time.sleep(60)
    job_id = json.loads((folder / "training-submit.json").read_text(encoding="utf-8"))["response"]["id"]
    (LOCAL / args.run).mkdir(parents=True, exist_ok=True)
    written = None
    if args.once and (folder / "progress.json").exists():
        old = json.loads((folder / "progress.json").read_text(encoding="utf-8"))
        written = (old.get("status"), old.get("attempt"), tuple(old.get("steps_at") or ()))
    while True:
        try:
            with run_r2.clients(settings) as client:
                job = jobs.get_job(settings, job_id, client=client)
                events = jobs.list_events(settings, job_id, client=client)
        except Exception as exc:  # a transient read error must not end the monitor
            print("read error:", type(exc).__name__, str(exc)[:200])
            if args.once:  # the caller decides nothing from a failed read
                sys.exit(2)
            time.sleep(args.poll_seconds)
            continue
        starts = run_r2.attempt_starts(events)
        attempt = len(starts)
        started = starts[-1] if starts else None
        by_attempt = {}
        for e in events:
            step = (e.get("data") or {}).get("step")
            if step is not None:
                by_attempt.setdefault(run_r2.attempt_of(e["created_at"], starts), {})[step] = e["created_at"]
        steps = sorted(by_attempt.get(attempt, {}).items())
        value = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "job": job_id, "status": job.get("status"),
                 "estimated_finish": job.get("estimated_finish"), "error": job.get("error"),  # O31 rule 5 (F624)
                 "attempt": attempt, "attempt_starts": starts,
                 "training_started": started, "steps_seen": [s for s, _ in steps], "steps_at": [t for _, t in steps],
                 "steps_expected": args.steps_expected,
                 "cap_hours": args.cap_hours,
                 "earlier_attempts": {str(k): sorted(v) for k, v in sorted(by_attempt.items()) if k != attempt},
                 "note": "Pace only. No reward is read for any decision; the final step is the evaluated model."}
        done = [(s, t) for s, t in steps if s >= 1]
        if started and done:
            last_step, last_at = done[-1]
            per_step = (last_at - started) / 60 / (last_step + 1)
            projected = per_step * (args.steps_expected + 1) / 60
            finish = started + projected * 3600
            value.update({"minutes_per_step": round(per_step, 1), "projected_training_hours": round(projected, 2),
                          "projected_finish": datetime.fromtimestamp(finish, UTC).isoformat(timespec="seconds"),
                          "projection_over_cap": finish > job["created_at"] + args.cap_hours * 3600})
        if job.get("estimated_finish") and job.get("created_at"):
            value["service_estimate_hours"] = round((job["estimated_finish"] - job["created_at"]) / 3600, 2)
        text = json.dumps(value, indent=2) + "\n"
        (LOCAL / args.run / "progress.json").write_text(text, encoding="utf-8")
        # Tracked evidence changes only when a step completes or the status
        # changes, so a long run does not keep rewriting it (O15).
        if written != (value["status"], attempt, tuple(t for _, t in steps)):
            (folder / "progress.json").write_text(text, encoding="utf-8")
            written = (value["status"], attempt, tuple(t for _, t in steps))
        print(json.dumps(value))
        if args.once or job.get("status") in jobs.TERMINAL_STATES:
            return
        if args.exit_after_steps and len(done) >= args.exit_after_steps:
            return
        time.sleep(args.poll_seconds)


if __name__ == "__main__":
    main()
