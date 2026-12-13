"""Record a running T79 RFT job's pace and projected job-hours (read-only).

Each poll writes outputs/lab04-r2/<run>/progress.json (git-ignored); the tracked
<run>/progress.json changes only when a step completes. It records minutes
per step since "Training started", the service's estimated_finish, and a
projection of total hours. It never cancels and never looks at rewards for
any decision; the cost guard is run_r2.py watch --cap-minutes.

    progress_r2.py --run main1 --steps-expected 11 --cap-hours 26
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
    parser.add_argument("--cap-hours", type=float, required=True)
    parser.add_argument("--poll-seconds", type=float, default=600)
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
    while True:
        try:
            with run_r2.clients(settings) as client:
                job = jobs.get_job(settings, job_id, client=client)
                events = jobs.list_events(settings, job_id, client=client)
        except Exception as exc:  # a transient read error must not end the monitor
            print("read error:", type(exc).__name__, str(exc)[:200])
            time.sleep(args.poll_seconds)
            continue
        started = min((e["created_at"] for e in events if e.get("message") == "Training started."), default=None)
        steps = sorted({(e.get("data") or {}).get("step"): e["created_at"] for e in events
                        if (e.get("data") or {}).get("step") is not None}.items())
        value = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "job": job_id, "status": job.get("status"),
                 "estimated_finish": job.get("estimated_finish"), "training_started": started,
                 "steps_seen": [s for s, _ in steps], "steps_expected": args.steps_expected,
                 "note": "Pace only. No reward is read for any decision; the final step is the evaluated model."}
        done = [(s, t) for s, t in steps if s >= 1]
        if started and done:
            last_step, last_at = done[-1]
            per_step = (last_at - started) / 60 / (last_step + 1)
            projected = per_step * (args.steps_expected + 1) / 60
            value.update({"minutes_per_step": round(per_step, 1), "projected_training_hours": round(projected, 2),
                          "cap_hours": args.cap_hours, "projection_over_cap": projected > args.cap_hours})
        if job.get("estimated_finish") and job.get("created_at"):
            value["service_estimate_hours"] = round((job["estimated_finish"] - job["created_at"]) / 3600, 2)
        text = json.dumps(value, indent=2) + "\n"
        (LOCAL / args.run / "progress.json").write_text(text, encoding="utf-8")
        # Tracked evidence changes only when a step completes or the status
        # changes, so a long run does not keep rewriting it (O15).
        if written != (value["status"], tuple(value["steps_seen"])):
            (folder / "progress.json").write_text(text, encoding="utf-8")
            written = (value["status"], tuple(value["steps_seen"]))
        print(json.dumps(value))
        if job.get("status") in jobs.TERMINAL_STATES:
            return
        time.sleep(args.poll_seconds)


if __name__ == "__main__":
    main()
