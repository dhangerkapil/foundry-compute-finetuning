"""A short-lived serverless deployment for a calibration-only difficulty signal.

MAI-Thinking-1 is a comparator only (O1 rule 6): its answers are scored on
the calibration split and never become training data. The deployment is
registered in evidence/RESOURCES.md before use and deleted with a receipt.

    signal_deployment.py create --name fsi-lab04-maithink-79c
    signal_deployment.py smoke  --name fsi-lab04-maithink-79c
    signal_deployment.py delete --name fsi-lab04-maithink-79c
"""
import argparse
import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "harness"))
EVIDENCE = ROOT / "evidence" / "lab04" / "t79" / "signals"


def stamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def save(name, value):
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / name).write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["create", "smoke", "delete"])
    parser.add_argument("--name", required=True)
    parser.add_argument("--model", default="MAI-Thinking-1")
    parser.add_argument("--version", default="2026-06-01")
    parser.add_argument("--format", default="Microsoft")
    parser.add_argument("--capacity", type=int, default=50)
    parser.add_argument("--owner-hours", type=float, default=6)
    parser.add_argument("--max-tokens", type=int, default=16000)
    args = parser.parse_args()
    os.chdir(ROOT)
    from fsi_ft.config import Settings
    from fsi_ft import deploy
    settings = Settings.load()
    if args.action == "create":
        from fsi_ft.cleanup import record_resource
        delete_by = (datetime.now(UTC) + timedelta(hours=args.owner_hours)).isoformat(timespec="seconds")
        result = deploy.create_deployment(
            settings, args.name, model=args.model, model_version=args.version, model_format=args.format,
            sku="GlobalStandard", capacity=args.capacity,
            on_created=lambda value: record_resource(args.name, "deployment", owner_task="T79", delete_by=delete_by))
        value = {"at": stamp(), "name": args.name, "model": args.model, "version": args.version,
                 "sku": "GlobalStandard", "capacity": args.capacity, "delete_by": delete_by,
                 "state": result.get("properties", {}).get("provisioningState")}
        save(args.name + "-create.json", value)
    elif args.action == "smoke":
        # One trivial request checks that the options are accepted before any
        # calibration answer is cached; it is not a calibration item.
        from fsi_ft.clients import chat
        result = chat(settings, args.name, [{"role": "user", "content": "Reply with the word ready."}],
                      timeout=120, max_completion_tokens=args.max_tokens)
        value = {"at": stamp(), "name": args.name, "options": {"max_completion_tokens": args.max_tokens},
                 "output": result.output[:200], "prompt_tokens": result.prompt_tokens,
                 "completion_tokens": result.completion_tokens}
        save(args.name + "-smoke.json", value)
    else:
        from fsi_ft import cleanup
        result = deploy.delete_deployment(settings, args.name)
        value = {"at": stamp(), "name": args.name, **result}
        if result["status"] in ("deleted", "already_absent"):
            item = next((r for r in cleanup.read_registry() if r.name == args.name and r.status not in cleanup.DONE), None)
            if item:
                cleanup._mark(Path("evidence/RESOURCES.md"), item, result["status"])
        save(args.name + "-delete.json", value)
    print(json.dumps(value, indent=2, default=str))


if __name__ == "__main__":
    main()
