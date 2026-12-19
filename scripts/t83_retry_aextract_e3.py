"""Q93 one-use, archived-stop-marker retry of unchanged validate_one.

Prepare performs one GET-only absence check. Commit its archive and retry plan
in both checkouts before running. The run removes only the hash-matched old
stop marker, once. The original validator owns its 250-minute/4-hour limits.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from t83_diagnostics import safe_failure

MAIN = Path(__file__).resolve().parents[1]
ROOT = MAIN / "outputs/T83/pinned-source"
CID = "a-extract-e3-lr03-bs1-r1"
OPERATION = "a-extract-e3-attempt2"
RELATIVE = "evidence/round3/recovery/bs1-r1/validation/" + CID
PUBLIC = ROOT / RELATIVE / "attempts" / OPERATION
LOCAL = ROOT / "outputs/T83" / OPERATION
FAILURE = RELATIVE + "/lifecycle/0805530af4494471ad3d65e25d6a961b.json"


def now():
    return datetime.now(UTC).isoformat()


def ref(path):
    return {"path": path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def write_once(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def write_json(path, value):
    write_once(path, (json.dumps(value, indent=2) + "\n").encode())


def gates():
    sys.path[:0] = [str(ROOT / "harness"), str(ROOT)]
    from labs.lab00.run_cloud import enabled
    enabled(MAIN)
    if not os.environ.get("AZURE_CONFIG_DIR"):
        raise ValueError("Inherited mapped CLI profile is missing")
    if not ROOT.resolve().is_relative_to((MAIN / "outputs/T83").resolve()):
        raise ValueError("Pinned source escapes the project")
    bindings = {}
    for name in ("evidence/round3/training-window-v2/plan.json",
                 "evidence/round3/recovery/bs1-r1/resource-amendment-q80.json"):
        raw = (ROOT / name).read_bytes()
        if raw != (MAIN / name).read_bytes():
            raise ValueError("Training window differs from the original")
        for path, sha in json.loads(raw)["source_hashes"].items():
            if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != sha:
                raise ValueError("An admitted source changed")
            bindings[path] = sha
    return bindings


def no_work(host, capture, validator):
    local, public = host.paths(CID)
    if host.owner_alive(CID) or (public / "intent.json").exists():
        raise ValueError("A live owner or host intent forbids retry")
    if set(path.name for path in local.glob("*.json")) != {"stop.json"}:
        raise ValueError("Unexpected previous host state forbids retry")
    captures, public_capture = capture.paths(CID, root=ROOT)
    with validator.lock(captures / "lifecycle.lock"):
        for base in (captures, public_capture):
            if (base / "plan.json").exists():
                raise ValueError("A prior capture plan forbids retry")
            for index in (0, 1):
                if list((base / f"sample{index}").rglob("*.json")):
                    raise ValueError("An existing request or answer forbids retry")
    return local / "stop.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "run"))
    args = parser.parse_args()
    bindings = gates()
    sys.path[:0] = [str(ROOT / "harness"), str(ROOT)]
    os.chdir(ROOT)
    from fsi_ft.config import Settings
    from fsi_ft import deploy
    from labs.round3 import capture, host, train, validate_one, validation_resume as vr
    settings = Settings.load(ROOT / ".env")
    if Path(host.__file__).resolve() != (ROOT / "labs/round3/host.py").resolve():
        raise ValueError("Imported a different host implementation")
    stop = no_work(host, capture, validate_one)
    stop_raw = stop.read_bytes()
    if args.action == "prepare":
        original = json.loads((ROOT / FAILURE).read_bytes())
        if (original["status"] != "failed" or any(s["status"] != "not_started" for s in original["samples"])
                or ref(ROOT / FAILURE)["sha256"] != "876698fa40a406fdaf428544ae63237281d1c44d9800b4d7f053f06f55f089bc"):
            raise ValueError("Original failure does not authorize an untouched retry")
        calls = []

        def read_only(command, **kwargs):
            if command[command.index("--method") + 1] != "GET":
                raise ValueError("Absence check refuses mutations")
            url = command[command.index("--url") + 1]
            scope = "exact_deployment" if "/deployments/" in url else "parent_deployment_inventory"
            result = subprocess.run(command, **kwargs)
            calls.append({"method": "GET", "resource_scope": scope,
                          "resource_name": host.name_for(CID),
                          "account_sha256": train.account_hash(settings),
                          "resource_url_sha256": hashlib.sha256(url.encode()).hexdigest(),
                          "returncode": result.returncode,
                          "error_code": deploy._arm_error_code(result.stderr or "") if result.returncode else None})
            return result

        started = now()
        if host.get(settings, host.name_for(CID), read_only) is not None:
            raise ValueError("Existing deployment forbids retry")
        write_once(PUBLIC / "old-stop.json", stop_raw)
        plan = {"task": "T83", "operation_id": OPERATION, "attempt": 2, "candidate_id": CID,
                "decision": "Q93", "started_at": started, "checked_at": now(),
                "original_failure": ref(ROOT / FAILURE),
                "original_absence": ref(ROOT / FAILURE.replace(".json", "-absence-check.json")),
                "archived_stop": ref(PUBLIC / "old-stop.json"), "calls": calls,
                "account_sha256": train.account_hash(settings), "resource_name": host.name_for(CID),
                "confirmed_absent": True, "no_live_owner": True,
                "no_host_intent_request_or_answer": True, "source_hashes": bindings,
                "validator_sha256": hashlib.sha256((ROOT / "labs/round3/validate_one.py").read_bytes()).hexdigest(),
                "automatic_retry": False, "max_runtime_seconds": 250 * 60, "host_lifetime_seconds": 4 * 3600,
                "original_failure_cause": "UNVERIFIED", "cloud_mutations": 0}
        write_json(PUBLIC / "retry-plan.json", plan)
        print(json.dumps({"status": "prepared", "plan": ref(PUBLIC / "retry-plan.json")}), flush=True)
        return 0

    plan = vr.checked(ref(PUBLIC / "retry-plan.json"), ROOT, committed=True)
    vr.committed_dependencies(ROOT, {plan["archived_stop"]["path"]: plan["archived_stop"]["sha256"],
                                    **bindings, **{plan[k]["path"]: plan[k]["sha256"]
                                                  for k in ("original_failure", "original_absence")}})
    if (plan["operation_id"] != OPERATION or plan["source_hashes"] != bindings
            or plan["account_sha256"] != train.account_hash(settings)
            or plan["validator_sha256"] != hashlib.sha256((ROOT / "labs/round3/validate_one.py").read_bytes()).hexdigest()
            or stop_raw != (ROOT / plan["archived_stop"]["path"]).read_bytes()):
        raise ValueError("Committed one-use retry prerequisites changed")
    LOCAL.mkdir(parents=True, exist_ok=False)
    write_json(LOCAL / "invocation.json", {"task": "T83", "operation_id": OPERATION,
        "started_at": now(), "plan": ref(PUBLIC / "retry-plan.json"), "automatic_retry": False})
    # Q93 authorizes only this exact marker's removal after its committed archive.
    stop.unlink()
    environment = dict(os.environ)
    environment.update(PYTHONPATH=os.pathsep.join((str(ROOT / "harness"), str(ROOT),
                       str(MAIN / "scripts"), str(MAIN / "scripts/t83_observer"))),
                       T83_DIAGNOSTIC_ROOT=str(MAIN), T83_DIAGNOSTIC_DIRECTORY=str(LOCAL))
    code = 1
    try:
        command = [sys.executable, "-X", "utf8", "-u", "-m", "labs.round3.validate_one",
                   "--candidate", CID, "--env-file", ".env", "--concurrency", "4"]
        code = subprocess.run(command, cwd=ROOT, env=environment, timeout=255 * 60).returncode
    finally:
        if not stop.exists():
            # A launch failure must still prevent an unapproved third attempt.
            write_json(stop, {"task": "T83", "reason": "Q93_attempt2_finished", "at": now()})
        write_json(LOCAL / "exit.json", {"task": "T83", "operation_id": OPERATION,
                   "finished_at": now(), "returncode": code, "automatic_retry": False})
    return code


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(json.dumps({"task": "T83", "operation_id": OPERATION, "status": "failed",
                          **safe_failure(error, MAIN)}), flush=True)
        raise SystemExit(1) from None
