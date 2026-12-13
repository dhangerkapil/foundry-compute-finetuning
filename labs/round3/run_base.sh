#!/usr/bin/env bash
# T82: wait for the bounded Managed Compute base (lifecycle job), then score the
# untuned gpt-oss-20b on the round-3 validation split only. Run as an BuildCoordinator job.
set -uo pipefail
cd "$(dirname "$0")/../.."
coordinator.cmd is-enabled . >/dev/null 2>&1 || { echo "BuildCoordinator disabled for this repo"; exit 0; }
# Each bounded deployment has its own name and receipt (a closed receipt is never reused).
NAME=${R3BASE_NAME:-fsi-lab01-r3base-82a}
RECEIPT=${R3BASE_RECEIPT:-outputs/round3/managed-base.json}
for i in $(seq 1 90); do
  if .venv/Scripts/python.exe -c "import json,sys; r=json.load(open('$RECEIPT')); sys.exit(0 if r.get('status')=='ready' else 1)" 2>/dev/null; then
    echo "deployment ready after $i polls"; break
  fi
  sleep 30
done
.venv/Scripts/python.exe -m labs.round3.base_val --name "$NAME" --receipt "$RECEIPT" --concurrency 12
