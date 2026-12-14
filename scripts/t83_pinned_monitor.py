"""Run the existing T83 liveness checks from Q85's isolated source checkout.

No training admission, deadline change or coordination-file edit is performed
here. The original collectors and monitors keep their recorded contracts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PINNED = ROOT / "outputs/T83/pinned-source"
SCRIPTS = {
    "primary": "scripts/t83-window-liveness.ps1",
    "secondary": "scripts/t83-resource-liveness.ps1",
}
PLANS = (
    "evidence/round3/training-window-v2/plan.json",
    "evidence/round3/recovery/bs1-r1/resource-amendment-q80.json",
)


def run(action):
    bus = Path(os.environ["LOCALAPPDATA"]) / "BuildCoordinator/bin/coordinator.cmd"
    enabled = subprocess.run([str(bus), "is-enabled", str(ROOT)], cwd=ROOT,
                             capture_output=True, timeout=60)
    if enabled.returncode == 1:
        return 0
    if enabled.returncode:
        raise RuntimeError("Project stop-switch state is unconfirmed")
    source = PINNED.resolve(strict=True)
    if not source.is_relative_to((ROOT / "outputs/T83").resolve()):
        raise ValueError("Pinned source escapes the task directory")
    if (source / ".agents").resolve(strict=True) != (ROOT / ".agents").resolve(strict=True):
        raise ValueError("Pinned source must use the same project coordination directory")
    if (source / ".venv").resolve(strict=True) != (ROOT / ".venv").resolve(strict=True):
        raise ValueError("Pinned source must use the repository interpreter")
    if not os.environ.get("AZURE_CONFIG_DIR"):
        raise ValueError("The inherited mapped Azure CLI profile is missing")
    for relative in PLANS:
        raw = (source / relative).read_bytes()
        if raw != (ROOT / relative).read_bytes():
            raise ValueError("Pinned collector plan differs from the original fixed window")
        for filename, expected in json.loads(raw)["source_hashes"].items():
            if hashlib.sha256((source / filename).read_bytes()).hexdigest() != expected:
                raise ValueError("Pinned collector source differs from its admitted hash")
    # Only module lookup changes. The mapped Azure CLI profile is inherited.
    environment = dict(os.environ)
    environment["PYTHONPATH"] = os.pathsep.join((str(source / "harness"), str(source)))
    result = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", str(source / SCRIPTS[action])], cwd=source, env=environment, timeout=240)
    return result.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=tuple(SCRIPTS))
    args = parser.parse_args()
    try:
        raise SystemExit(run(args.action))
    except Exception as error:
        print(json.dumps({"task": "T83", "action": args.action,
                          "status": "unconfirmed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None
