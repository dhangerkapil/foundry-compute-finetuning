"""Run the T9 base and repeat in a durable job after its owned GPU is ready.

No deployment is created here. The independent bounded lifecycle job owns
cleanup. A failure stops this runner and preserves all prior response caches.
"""
from datetime import UTC, datetime
import json
from pathlib import Path
import time

from labs.lab03_trackb import run

ROOT = Path(__file__).resolve().parents[2]


def main():
    from labs.lab00.run_cloud import enabled
    enabled()
    receipt_path = ROOT / "outputs/lab03c/managed-base.json"
    stop = time.monotonic() + 1800
    while True:
        enabled()
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if receipt.get("status") in ("deleted", "deletion_requested", "cleanup_unconfirmed"):
            raise RuntimeError("Baseline lifecycle is ending; no inference starts")
        if receipt.get("deployment", {}).get("properties", {}).get("provisioningState") == "Succeeded":
            break
        if time.monotonic() >= stop:
            raise TimeoutError("Baseline did not become ready in 30 minutes")
        time.sleep(15)
    phases = []
    timing_path = ROOT / "evidence/lab03c/live-phases.json"
    for name in ("base", "base-repeat"):
        for lab in ("3c", "3d"):
            enabled()
            args = ["score", "--lab", lab, "--run", name,
                    "--extract-deployment", "fsi-lab03-base-mc9a", "--code-deployment", "fsi-lab03-base-mc9a",
                    "--extract-price", "managed-compute", "--code-price", "managed-compute",
                    "--status", "provisional", "--concurrency", "8",
                    "--model-note", "Actual untuned 20B catalog version 10; W5 training version 11 pending. Serving and weight equivalence UNVERIFIED. Base repeat diagnoses sampling variability."]
            if lab == "3d":
                args += ["--appetite-deployment", "fsi-lab00-oss120b-b77a", "--appetite-price", "oss120b"]
            started = datetime.now(UTC).isoformat()
            clock = time.perf_counter()
            result = run.main(args)
            phase = {"lab": lab, "run": name, "started_at": started, "completed_at": datetime.now(UTC).isoformat(),
                     "wall_seconds": time.perf_counter() - clock,
                     "errors": sum(s["call_errors"] for s in result["summary"].values()),
                     "cases_sha256": result["manifest"]["cases_sha256"], "args": args}
            phases.append(phase)
            run.dump(timing_path, {"phases": phases, "note": "Wall times include orchestration and idle API waits; total lifecycle cost allocated later, not double counted."})
            if phase["errors"]:
                raise RuntimeError(f"{lab}/{name} has call errors; inspect cache before resuming")
    print("Both base and repeat runs completed", flush=True)


if __name__ == "__main__":
    main()
