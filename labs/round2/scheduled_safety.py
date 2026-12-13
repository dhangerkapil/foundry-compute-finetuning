"""One bounded safety cycle for a repository-owned recurring T78 monitor.

This is a fallback checker, never an admission guard. It can only retrieve or
cancel exactly admitted training jobs and inspect/delete exactly owned serving
incarnations through the existing lifecycle helpers. Every invocation imports
the current source afresh and stops dispatch at its explicit fixed horizon.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path
import subprocess
import time
from types import SimpleNamespace
from urllib.parse import urlsplit

from fsi_ft import deploy
from labs.lab00.run_cloud import enabled, save
from labs.lab01.live import account_hash
from . import guard, serving, training_deadline

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()


class CycleEnded(RuntimeError):
    pass


def _sources():
    values = {"scheduled_safety": (Path(__file__), SOURCE_SHA256),
              "guard": (Path(guard.__file__), guard.SOURCE_SHA256),
              "serving": (Path(serving.__file__), serving.SOURCE_SHA256),
              "training_deadline": (Path(training_deadline.__file__), training_deadline.SOURCE_SHA256)}
    for path, expected in values.values():
        if hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest() != expected:
            raise ValueError("Safety source changed after this process imported it")
    return {name: expected for name, (_, expected) in values.items()}


class Window:
    def __init__(self, settings, root, recipe_sha, account_sha, until, seconds, clock, monotonic):
        self.settings, self.root = settings, root
        self.recipe_sha, self.account_sha = recipe_sha, account_sha
        self.until, self.clock, self.monotonic = until, clock, monotonic
        self.stop = monotonic() + seconds

    def check(self, reserve=0):
        enabled()
        remaining = min(self.until - self.clock(), self.stop - self.monotonic())
        if remaining <= reserve:
            raise CycleEnded("Explicit safety horizon or bounded cycle reached")
        if account_hash(self.settings) != self.account_sha or guard.recipe_hash(self.root) != self.recipe_sha:
            raise ValueError("Safety recipe/account binding changed")
        _sources()
        return remaining


class RestrictedClient:
    """No upload, creation, inference, listing or automatic SDK retry surface."""
    def __init__(self, client, identities, window):
        self.client, self.identities, self.window = client, identities, window
        self.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(retrieve=self.retrieve, cancel=self.cancel))

    def with_options(self, **options):
        if options.get("max_retries", 0) != 0:
            raise ValueError("Safety calls cannot enable retries")
        return self

    def _call(self, method, job_id):
        if job_id not in self.identities:
            raise ValueError("Safety call named an unadmitted job")
        remaining = self.window.check()
        sdk = self.client.with_options(max_retries=0, timeout=min(30, remaining))
        result = getattr(sdk.fine_tuning.jobs, method)(job_id)
        if method == "retrieve":
            # Stop before check_job can write a cancellation intent if a slow
            # GET consumed the window needed for the following bounded call.
            self.window.check(reserve=31)
        return result

    def retrieve(self, job_id):
        return self._call("retrieve", job_id)

    def cancel(self, job_id):
        return self._call("cancel", job_id)


def cleanup_runner(settings, intent, window, runner=None):
    delegate = runner or subprocess.run
    expected_path = deploy.account_path(settings) + "/deployments/" + intent["name"]
    def execute(command, **kwargs):
        remaining = window.check()
        method = command[command.index("--method") + 1]
        target = urlsplit(command[command.index("--url") + 1])
        if (method not in {"GET", "DELETE"} or target.scheme != "https"
                or target.netloc != "management.azure.com" or target.path != expected_path):
            raise ValueError("Safety runner permits only exact-owned deployment GET/DELETE")
        kwargs["timeout"] = min(kwargs.get("timeout", 30), 30, remaining)
        return delegate(command, **kwargs)
    return execute


def cycle(settings, recipe_sha, account_sha, until_epoch, *, root=ROOT, max_seconds=240,
          client=None, runner=None, clock=None, monotonic=None):
    enabled()
    if type(until_epoch) not in (int, float) or not math.isfinite(until_epoch) or until_epoch <= 0:
        raise ValueError("An explicit finite safety horizon is required")
    if type(max_seconds) not in (int, float) or not math.isfinite(max_seconds) or not 65 <= max_seconds <= 270:
        raise ValueError("Safety cycle must be between 65 and 270 seconds")
    root, clock, monotonic = Path(root), clock or time.time, monotonic or time.monotonic
    if root.resolve() != serving.run.ROOT.resolve():
        raise ValueError("Serving cleanup must use this same repository root")
    destination = root / "outputs/round2/scheduled-safety.json"
    result = {"task": "T78", "status": "checking", "recipe_sha256": recipe_sha,
              "account_sha256": account_sha, "until_epoch": until_epoch,
              "started_at": datetime.fromtimestamp(clock(), UTC).isoformat(),
              "admission_authority": False, "training": {}, "serving": {}, "alerts": [], "errors": []}
    def finish(status):
        result.update(status=status, finished_at=datetime.fromtimestamp(clock(), UTC).isoformat())
        save(destination, result, settings)
        return result
    if clock() >= until_epoch:
        return finish("expired")
    window = Window(settings, root, recipe_sha, account_sha, until_epoch, max_seconds, clock, monotonic)
    with ExitStack() as stack:
        manager = serving.run.lock("scheduled-safety")
        try:
            manager.__enter__()
        except OSError:
            return {**result, "status": "busy"}
        stack.callback(manager.__exit__, None, None, None)
        try:
            window.check()
            result["sources_sha256"] = _sources()
            spec = guard.read(root / "evidence/round2/recipe.json")
            if spec.get("task") != "T78" or spec.get("model") != "gpt-oss-20b":
                raise ValueError("Safety monitor requires the frozen T78 experiment")
            found, alerts = guard.discover(settings, recipe_sha, root=root)
            result["alerts"].extend(alerts)
            result["known_job_ids"] = sorted(found)
            result["uncovered_training_deadlines"] = [job_id for job_id, identity in found.items()
                if identity["cancel_at_epoch"] > until_epoch]
            if result["uncovered_training_deadlines"]:
                result["alerts"].append({"type": "TrainingDeadlineBeyondFixedMonitorHorizon"})
            if found:
                window.check(reserve=65)
                owned = client is None
                client = client or guard.client_for(settings)
                if owned:
                    stack.callback(client.close)
                restricted = RestrictedClient(client, found, window)
                for job_id, identity in sorted(found.items()):
                    # Leave time for one bounded GET and, when due, cancellation.
                    window.check(reserve=65)
                    try:
                        result["training"][job_id] = guard.check_job(settings, identity, restricted, now=clock(), root=root)
                    except CycleEnded:
                        raise
                    except Exception as error:
                        result["errors"].append({"stage": "training", "job_id": job_id, **guard.error_info(error)})
            by_candidate = {identity["candidate_id"]: identity for identity in found.values()}
            for path in sorted((root / "evidence/round2/serving").glob("*/intent.json")):
                window.check()
                cid = path.parent.name
                try:
                    if not path.resolve().is_relative_to(root.resolve()) or cid not in by_candidate:
                        raise ValueError("Serving intent has no exact admitted job in this repository")
                    intent, _ = serving.load_intent(cid, settings)
                    if (intent.get("recipe_sha256") != recipe_sha or intent.get("account_sha256") != account_sha
                            or intent.get("job_id") != by_candidate[cid]["id"]
                            or intent.get("delete_by_epoch") != intent.get("requested_epoch", 0) + serving.LIFETIME_SECONDS):
                        raise ValueError("Serving intent differs from its admitted job or fixed lifetime")
                    if intent["delete_by_epoch"] > until_epoch:
                        result["alerts"].append({"type": "ServingDeadlineBeyondFixedMonitorHorizon", "candidate_id": cid})
                    value = serving.cleanup(settings, cid, runner=cleanup_runner(settings, intent, window, runner))
                    result["serving"][cid] = {"status": value["status"], "delete_by_epoch": intent["delete_by_epoch"]}
                except serving.ServingBusy:
                    result["serving"][cid] = {"status": "busy"}
                except CycleEnded:
                    raise
                except Exception as error:
                    result["errors"].append({"stage": "serving", "candidate_id": cid, **guard.error_info(error)})
            return finish("attention" if result["errors"] or result["alerts"] else "checked")
        except CycleEnded:
            return finish("expired" if clock() >= until_epoch else "partial")
        except Exception as error:
            result["errors"].append({"stage": "cycle", **guard.error_info(error)})
            return finish("attention")


def main():
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe-sha256", required=True)
    parser.add_argument("--account-sha256", required=True)
    parser.add_argument("--until-epoch", type=float, required=True)
    parser.add_argument("--cycle-seconds", type=float, default=240)
    args = parser.parse_args()
    from fsi_ft.config import Settings
    result = cycle(Settings.load(ROOT / ".env"), args.recipe_sha256, args.account_sha256,
                   args.until_epoch, max_seconds=args.cycle_seconds)
    print(json.dumps({"status": result["status"], "until_epoch": result["until_epoch"],
                      "errors": len(result["errors"]), "alerts": len(result["alerts"])}), flush=True)
    return 0 if result["status"] in {"checked", "expired", "busy"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
