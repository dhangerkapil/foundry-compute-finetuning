"""Independent exact-owned final-serving cleanup; no create/inference path.

Run watch in a durable job for at most 23 hours. Separately register cycle as
an always-running five-minute BuildCoordinator monitor with a fixed explicit horizon.
Both actual receipts are required before final creation or new inference.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import time
from urllib.parse import urlsplit

from fsi_ft import deploy
from labs.lab00.run_cloud import enabled, save
from labs.lab01.live import account_hash
from . import final_serving as final, run

SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()


def _date(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat()


def _active(settings, recipe_sha, account_sha, until, *, minimum=0):
    enabled()
    final.require(final.number(until, minimum=.01) and until - time.time() > minimum,
                  "Final guard fixed horizon is expired or too short")
    final.require(recipe_sha == final.hash_file(run.PUBLIC / "recipe.json")
                  and account_sha == account_hash(settings), "Final guard recipe/account changed")
    return final.sources()


def cycle(settings, recipe_sha, account_sha, until_epoch, *, cycle_seconds=240, runner=None, publish=True):
    final.require(final.number(cycle_seconds, minimum=60) and cycle_seconds <= 240,
                  "Final safety cycle must be between 60 and 240 seconds")
    started, stop = time.time(), time.monotonic() + cycle_seconds
    result = {"task": "T78", "kind": "final-serving", "status": "checking", "recipe_sha256": recipe_sha,
              "account_sha256": account_sha, "until_epoch": until_epoch, "started_at": _date(started),
              "sources_sha256": _active(settings, recipe_sha, account_sha, until_epoch),
              "admission_authority": False, "packs": {}, "errors": []}
    delegate = runner or subprocess.run
    def exact_runner(intent):
        path = deploy.account_path(settings) + "/deployments/" + intent["name"]
        def execute(command, **kwargs):
            _active(settings, recipe_sha, account_sha, until_epoch)
            left = min(stop - time.monotonic(), until_epoch - time.time())
            final.require(left > 0, "Final safety cycle budget expired")
            method = command[command.index("--method") + 1]
            url = urlsplit(command[command.index("--url") + 1])
            final.require(method in {"GET", "DELETE"} and url.scheme == "https"
                          and url.netloc == "management.azure.com" and url.path == path,
                          "Final safety cycle permits only its exact-owned GET/DELETE")
            kwargs["timeout"] = min(kwargs.get("timeout", 30), 30, left)
            return delegate(command, **kwargs)
        return execute
    try:
        with run.lock("final-serving-safety-cycle"):
            for path in sorted((run.PUBLIC / "final-serving").glob("*/intent.json")):
                pack = path.parent.name
                try:
                    final.require(time.monotonic() < stop, "Final safety cycle budget expired")
                    _active(settings, recipe_sha, account_sha, until_epoch)
                    intent, _ = final.load(settings, pack)
                    final.require(intent["recipe_sha256"] == recipe_sha and intent["delete_by_epoch"] + 300 <= until_epoch,
                                  "Final intent is outside the guard's exact recipe/horizon")
                    state = final.cleanup(settings, pack, runner=exact_runner(intent))
                    result["packs"][pack] = {"status": state["status"], "delete_by_epoch": intent["delete_by_epoch"]}
                except Exception as error:
                    result["errors"].append({"pack": pack, "type": type(error).__name__})
            result["status"] = "attention" if result["errors"] else "checked"
    except OSError:
        result["status"] = "busy"
    result["finished_at"] = _date(time.time())
    if publish:
        save(run.LOCAL / "final-serving/scheduled-safety.json", result)
    return result


def watch(settings, recipe_sha, account_sha, until_epoch, *, poll_seconds=20, runner=None, max_cycles=None):
    start = time.time()
    final.require(final.number(poll_seconds, minimum=1) and poll_seconds <= 60
                  and final.number(until_epoch, minimum=start + 300) and until_epoch <= start + 23 * 3600,
                  "Final continuous watcher needs an explicit horizon within 23 hours")
    _active(settings, recipe_sha, account_sha, until_epoch)
    path = run.LOCAL / "final-serving/guard.json"
    def receipt(status, ready, errors):
        value = {"task": "T78", "kind": "final-serving", "status": status, "ready_for_admission": ready,
                 "at": _date(time.time()), "started_at_epoch": start, "deadline_epoch": until_epoch,
                 "recipe_sha256": recipe_sha, "account_sha256": account_sha,
                 "sources_sha256": final.sources(), "errors": errors}
        save(path, value)
        return value
    with run.lock("final-serving-watcher"):
        count = 0
        try:
            while time.time() < until_epoch:
                receipt("running", False, [])
                checked = cycle(settings, recipe_sha, account_sha, until_epoch,
                                cycle_seconds=min(240, max(60, until_epoch - time.time())), runner=runner, publish=False)
                value = receipt("running", checked["status"] == "checked", checked["errors"])
                count += 1
                if max_cycles is not None and count >= max_cycles:
                    return value
                time.sleep(min(poll_seconds, max(0, until_epoch - time.time())))
        finally:
            receipt("stopped", False, [])
    return run.read(path)


def check_coverage(settings, recipe_sha, seconds):
    final.require(final.number(seconds, minimum=.001) and seconds <= final.MAX_LIFETIME_SECONDS,
                  "Final coverage requires a bounded positive remaining lifetime")
    now = datetime.now(UTC)
    now_epoch = now.timestamp()
    expected = final.sources()
    account = account_hash(settings)
    guard = run.read(run.LOCAL / "final-serving/guard.json")
    final.require(guard.get("task") == "T78" and guard.get("kind") == "final-serving"
                  and guard.get("status") == "running" and guard.get("ready_for_admission") is True
                  and guard.get("recipe_sha256") == recipe_sha and guard.get("account_sha256") == account
                  and guard.get("sources_sha256") == expected and guard.get("errors") == []
                  and run._recent_time(guard.get("at"), now, 90)
                  and final.number(guard.get("started_at_epoch"), minimum=.001)
                  and final.number(guard.get("deadline_epoch"), minimum=.001)
                  and guard["started_at_epoch"] <= now_epoch
                  and min(guard["deadline_epoch"], guard["started_at_epoch"] + 23 * 3600) >= now_epoch + seconds + 300,
                  "Final continuous cleanup guard is stale, changed or too short")
    coord = run.ROOT / ".agents/coord"
    final.require((coord / "enabled").is_file(), "Final serving requires this enabled repository")
    registration = run.read(coord / "config.json").get("monitors", {}).get(final.MONITOR, {})
    watch_state = run.read(coord / "state.json").get("watch", {})
    observed = watch_state.get("monitors", {}).get(final.MONITOR, {})
    checked = run.read(run.LOCAL / "final-serving/scheduled-safety.json")
    until = checked.get("until_epoch")
    final.require(registration.get("enabled") is True and registration.get("precheck") == "always"
                  and type(registration.get("every_minutes")) in (int, float) and registration["every_minutes"] == 5
                  and isinstance(registration.get("id"), str) and bool(registration["id"])
                  and run._recent_time(watch_state.get("last_tick"), now, 90)
                  and final.number(until, minimum=now_epoch + seconds + 300),
                  "Final recurring cleanup monitor is absent, stale, disabled or too short")
    try:
        command = shlex.split(registration.get("command", ""), posix=False)
    except ValueError:
        command = []
    wanted = [r".venv\Scripts\python.exe", "-m", "labs.round2.final_serving_guard", "cycle",
              "--recipe-sha256", recipe_sha, "--account-sha256", account, "--until-epoch",
              str(int(until)) if float(until).is_integer() else str(until), "--cycle-seconds", "240"]
    final.require(command == wanted, "Final recurring guard command differs from its exact contract")
    final.require(checked.get("task") == "T78" and checked.get("kind") == "final-serving"
                  and checked.get("status") == "checked" and checked.get("recipe_sha256") == recipe_sha
                  and checked.get("account_sha256") == account and checked.get("sources_sha256") == expected
                  and checked.get("errors") == [] and checked.get("admission_authority") is False
                  and run._recent_time(checked.get("started_at"), now, 600)
                  and run._recent_time(checked.get("finished_at"), now, 600)
                  and run._recent_time(observed.get("last_run"), now, 600)
                  and type(observed.get("last_result", {}).get("rc")) is int and observed["last_result"]["rc"] == 0,
                  "Final recurring guard has no fresh successful exact cycle")
    finished = datetime.fromisoformat(checked["finished_at"].replace("Z", "+00:00"))
    started = datetime.fromisoformat(checked["started_at"].replace("Z", "+00:00"))
    recorded = datetime.fromisoformat(observed["last_run"].replace("Z", "+00:00"))
    final.require(0 <= (finished - started).total_seconds() <= 270 and 0 <= (recorded - finished).total_seconds() <= 60,
                  "Final safety receipt is not the recorded scheduler cycle")
    output = json.loads(observed["last_result"].get("output", "null"))
    final.require(output == {"status": "checked", "until_epoch": until, "errors": 0},
                  "Final scheduler output differs from checked cycle")
    return {"monitor": final.MONITOR, "until_epoch": until, "sources_sha256": expected}


def main():
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("watch", "cycle"))
    parser.add_argument("--recipe-sha256", required=True)
    parser.add_argument("--account-sha256", required=True)
    parser.add_argument("--until-epoch", type=float, required=True)
    parser.add_argument("--cycle-seconds", type=float, default=240)
    args = parser.parse_args()
    from fsi_ft.config import Settings
    settings = Settings.load(run.ROOT / ".env")
    if args.action == "watch":
        result = watch(settings, args.recipe_sha256, args.account_sha256, args.until_epoch)
    else:
        result = cycle(settings, args.recipe_sha256, args.account_sha256, args.until_epoch, cycle_seconds=args.cycle_seconds)
    print(json.dumps({"status": result["status"], "until_epoch": args.until_epoch, "errors": len(result["errors"])}), flush=True)
    return 0 if result["status"] in {"checked", "stopped"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
