"""One bounded A3 validation attempt under O20, preserving earlier failures."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import traceback

from fsi_ft.config import Settings
from fsi_ft import deploy
from labs.lab00.run_cloud import enabled, save, stamp, safe
from . import serving, run


def main():
    enabled()
    settings = Settings.load(run.ROOT / ".env")
    target = run.PUBLIC / "o20-a3-attempt.json"
    with run.lock("o20-a3-once"):
        if target.exists():
            raise ValueError("O20's one A3 attempt is already recorded; do not repeat it")
        old = run.PUBLIC / "serving/a-extract-e3-lr03/validation.json"
        archive = run.PUBLIC / "reconciliation/o20-a3/prior-validation.json"
        archive.parent.mkdir(parents=True, exist_ok=True)
        with archive.open("xb") as handle:
            handle.write(old.read_bytes())
        record = {"task": "T78", "operation": "o20-a3-once", "candidate_id": "a-extract-e3-lr03",
                  "status": "started", "started_at": stamp(), "job_id": os.environ.get("AGENTBUS_JOB_ID"),
                  "prior_validation": {"path": archive.relative_to(run.ROOT).as_posix(),
                    "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()},
                  "sources": {p: hashlib.sha256((run.ROOT / p).read_bytes()).hexdigest() for p in
                    ("labs/round2/o20_a3.py", "labs/round2/serving.py", "labs/round2/run.py",
                     "labs/round2/infer.py", "labs/round2/evaluate.py", "evidence/round2/recipe.json")}}
        save(target, record)
        try:
            local, public = serving.paths(record["candidate_id"])
            if (public / "intent.json").exists() or (local / "state.json").exists():
                raise ValueError("A3 already has a serving intent; reconcile instead of replaying")
            source = serving.artifact(settings, "a-extract", 3)
            try:
                deploy.get_deployment(settings, source["name"], timeout=45)
            except deploy.ArmError as exc:
                if not exc.not_found:
                    raise
                record["fresh_absence"] = {"observed_at": stamp(), "name": source["name"], "status": "absent"}
            else:
                raise ValueError("A3 resource exists without an owned intent")
            save(target, record)
            result = serving.validate_candidate(settings, "a-extract", 3)
            if result.get("status") != "complete" or result.get("cleanup_status") not in serving.TERMINAL:
                raise serving.NeedsReconciliation("Validation returned unresolved capture or cleanup state: "
                                                   + str(result.get("status")) + "/" + str(result.get("cleanup_status")))
            record.update(status="complete", validation_status=result["status"])
        except Exception as exc:
            record.update(status="not_evaluated", reason=safe(str(exc), settings),
                          error_type=type(exc).__name__, traceback=safe(traceback.format_exc(), settings))
        finally:
            record["finished_at"] = stamp()
            if old.exists():
                record["validation_receipt"] = {"path": old.relative_to(run.ROOT).as_posix(),
                    "sha256": hashlib.sha256(old.read_bytes()).hexdigest()}
            save(target, record, settings)
        print(json.dumps({"status": record["status"], "error_type": record.get("error_type"),
                          "receipt": target.relative_to(run.ROOT).as_posix()}), flush=True)
        if record["status"] != "complete":
            raise SystemExit(2)


if __name__ == "__main__":
    main()
