"""Allocate the closed T9 baseline lifetime and rescore its complete caches.

Run as an BuildCoordinator durable job after confirmed deletion. No cloud operation is
allowed: the scoring commands use --cache-only and retain every call byte.
"""
from contextlib import redirect_stdout
from datetime import UTC, datetime
import io
import json
import math
from pathlib import Path

from . import run

ROOT = Path(__file__).resolve().parents[2]


def main():
    from labs.lab00.run_cloud import enabled
    enabled()
    lifecycle_path = ROOT / "evidence/lab03c/managed-base-deployment.json"
    phases_path = ROOT / "evidence/lab03c/live-phases.json"
    lifecycle = json.loads(lifecycle_path.read_text(encoding="utf-8"))
    phases = json.loads(phases_path.read_text(encoding="utf-8"))["phases"]
    if lifecycle.get("status") not in {"deleted", "already_absent"}:
        raise ValueError("Hosting reconciliation requires confirmed deletion")
    if lifecycle.get("name") != "fsi-lab03-base-mc9a":
        raise ValueError("Wrong lifecycle for the T9 baseline window")
    expected = {(lab, name) for lab in ("3c", "3d") for name in ("base", "base-repeat")}
    if len(phases) != 4 or {(p["lab"], p["run"]) for p in phases} != expected:
        raise ValueError("All four unique completed live phases are required")
    if any(p["errors"] or not math.isfinite(p["wall_seconds"]) or p["wall_seconds"] <= 0 for p in phases):
        raise ValueError("Cannot reconcile incomplete or failed phases")
    created = datetime.fromisoformat(lifecycle["created_at"])
    deleted = datetime.fromisoformat(lifecycle["deleted_at"])
    seconds = (deleted - created).total_seconds()
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Invalid lifecycle timestamps")
    rate = lifecycle["estimated_hourly_usd"]
    if not math.isfinite(rate) or rate <= 0 or lifecycle["accelerators_per_instance"] != 1:
        raise ValueError("Expected a finite positive rate for the one-A100 lifetime")
    previous_end = created
    for phase in phases:
        start = datetime.fromisoformat(phase["started_at"])
        end = datetime.fromisoformat(phase["completed_at"])
        if not previous_end <= start < end <= deleted:
            raise ValueError("Live phases must be sequential and inside the owned lifecycle")
        previous_end = end
    hosting = seconds / 3600 * rate
    total_wall = sum(p["wall_seconds"] for p in phases)
    allocations, calls_before, token_usd = [], {}, 0.0
    for phase in phases:
        folder = ROOT / "outputs" / f"lab0{phase['lab']}" / phase["run"]
        for path in folder.glob("*/calls.jsonl"):
            calls_before[path] = run.wf.sha256(path)
    for phase in phases:
        enabled()
        allocation = hosting * phase["wall_seconds"] / total_wall
        args = phase["args"] + ["--hosting-usd", str(allocation), "--cache-only"]
        with redirect_stdout(io.StringIO()):
            result = run.main(args)
        manifest = result["manifest"]
        if (manifest["lab"] != f"lab0{phase['lab']}" or manifest["run"] != phase["run"]
                or manifest["oracle"] or manifest["variant"] != "base" or manifest.get("appetite_source")):
            raise ValueError("Phase arguments do not identify an original independently sampled base run")
        for step in ("extract", "code"):
            provenance = manifest["model_provenance"][step]
            if (provenance["name"] != lifecycle["name"]
                    or provenance["created_at"] != lifecycle["deployment"]["systemData"]["createdAt"]):
                raise ValueError("Phase cache does not belong to the owned deployment incarnation")
        if any(part["call_errors"] for part in result["summary"].values()):
            raise ValueError("Cached scoring reported call errors")
        app_tokens = [0, 0]
        app_cost = 0.0
        for part in result["summary"].values():
            usage = part["cost"]["steps"].get("appetite")
            if usage:
                if not usage["usage_complete"] or usage["token_usd"] is None:
                    raise ValueError("Appetite token usage is incomplete")
                app_tokens = [a + b for a, b in zip(app_tokens, usage["tokens"])]
                app_cost += usage["token_usd"]
        token_usd += app_cost
        allocations.append({"lab": phase["lab"], "run": phase["run"],
                            "live_wall_seconds": phase["wall_seconds"],
                            "hosting_usd": allocation, "appetite_tokens": app_tokens,
                            "appetite_token_usd": app_cost,
                            "original_cases_sha256": phase["cases_sha256"],
                            "rescored_cases_sha256": result["manifest"]["cases_sha256"],
                            "args": args})
    if any(run.wf.sha256(path) != digest for path, digest in calls_before.items()):
        raise ValueError("A saved call cache changed during offline reconciliation")
    if abs(sum(p["hosting_usd"] for p in allocations) - hosting) > 1e-10:
        raise ValueError("Allocated hosting does not reconcile")
    receipt = {"at": datetime.now(UTC).isoformat(), "deployment": lifecycle["name"],
               "created_at": lifecycle["created_at"], "deleted_at": lifecycle["deleted_at"],
               "lifetime_seconds": seconds, "estimated_hourly_usd": rate,
               "estimated_hosting_usd": hosting, "measured_token_estimate_usd": token_usd,
               "total_estimated_usd": hosting + token_usd,
               "status": "time and token based estimate, not an invoice",
               "allocation_method": "Proportional to each sequential phase's measured wall seconds. Includes all provisioning, idle and deletion time; not measured per-step GPU occupancy. Appetite latency is within the 3D phase wall time.",
               "pricing_source": "evidence/lab00/prices.json; evidence/CHECKS.md#portal-checks",
               "lifecycle_receipt": lifecycle_path.relative_to(ROOT).as_posix(),
               "phases_receipt": phases_path.relative_to(ROOT).as_posix(),
               "allocations": allocations,
               "call_cache_sha256": {p.relative_to(ROOT).as_posix(): h for p, h in calls_before.items()},
               "additional_cloud_calls": 0, "cache_bytes_unchanged": True}
    run.dump(ROOT / "evidence/lab03c/cost-allocation.json", receipt)
    print(json.dumps({k: receipt[k] for k in ("lifetime_seconds", "estimated_hosting_usd", "measured_token_estimate_usd", "total_estimated_usd", "additional_cloud_calls")}), flush=True)


if __name__ == "__main__":
    main()
