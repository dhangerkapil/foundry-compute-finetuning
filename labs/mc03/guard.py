"""MC-3 guard using the reviewed MC-2 waiter and native cleanup grace.

Future plans stop nominal work after 50 minutes. The native guard allows
10 minutes for owner cleanup, then starts its own owned teardown. Polling
and Azure deletion may add time; this is not a hard billing-time cap.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
from fsi_ft import managed  # noqa: E402
from labs.mc02 import mc02  # noqa: E402
from labs.lab05.hc2_dry_run import enabled  # noqa: E402
from labs.mc03.run_measurement import validate_plan  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if not enabled():
        return 1
    plan = managed.ServingPlan.load(args.plan)
    validate_plan(plan)
    args.out.mkdir(parents=True, exist_ok=True)
    local_plan = args.out / "plan.json"
    if local_plan.exists():
        if managed.ServingPlan.load(local_plan).to_dict() != plan.to_dict():
            raise ValueError("Guard and owner must use the identical plan")
    else:
        managed.write_json(local_plan, plan.to_dict())
    managed.write_json(args.out / "guard-ready.json", {
        "at": managed.stamp(), "pid": os.getpid(), "nominal_lifetime_minutes": 50,
        "cleanup_grace_minutes": 10,
        "deadline_policy": "native MC-2 guard: nominal deadline plus cleanup grace; polling/deletion may add time"})
    # MC-2 waits for lifecycle.json without a startup self-exit. An owner that
    # authenticates slowly cannot outlive its supposedly ready guard.
    result = mc02.guard(args.out.resolve())
    print(json.dumps({"guard": "native_guard_ended", "exit_code": result}))
    return result


if __name__ == "__main__":
    raise SystemExit(main())
