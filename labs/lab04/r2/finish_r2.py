"""After the main T79 RFT run: deploy the tuned model, score the frozen test
split, build the scorecard and delete the deployment.

    finish_r2.py deploy --run main1
    finish_r2.py score  --run main1
    finish_r2.py delete --run main1

deploy reads the job's fine_tuned_model, registers the deployment in
evidence/RESOURCES.md (owner T79, delete-by) and creates it on Global
Standard, as T75 served its tuned model. score runs score_r2 for the tuned
deployment and the frontier reference, then builds the scorecard; with
--deadline a request starts only if its estimated worst case ends before it
(an estimate, not a bound), and an unfinished score exits 5. delete
removes the tuned deployment and records the receipt. Receipts go to
evidence/lab04/t79/<run>/.
"""
import argparse
import json
import os
import sys
from argparse import Namespace
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
import score_r2  # noqa: E402

EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
FRONTIER = ("gpt-6-astra", "gpt-6-astra 2026-09-03")
PARTIAL = 5  # score stopped at its deadline with tasks still to ask


def stamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def save(path, value):
    # Atomic: a process stopped mid-write leaves the old receipt or none, never a torn one.
    part = path.with_name(path.name + ".part")
    part.write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")
    os.replace(part, path)


def deployment_name(run):
    return "fsi-lab04-tuned-79" + run.replace("main", "m")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["deploy", "score", "delete"])
    parser.add_argument("--run", default="main1")
    parser.add_argument("--capacity", type=int, default=10)
    parser.add_argument("--owner-hours", type=float, default=8)
    parser.add_argument("--deadline", type=score_r2.epoch,
                        help="score only: absolute UTC time (ISO 8601); a request starts only if its estimated worst "
                             "case ends before it; exit 5 if unfinished")
    args = parser.parse_args()
    os.chdir(ROOT)
    from fsi_ft.config import Settings
    from fsi_ft import cleanup, deploy
    settings = Settings.load()
    folder, name = EVIDENCE / args.run, deployment_name(args.run)
    if args.action == "deploy":
        from fsi_ft import jobs
        from fsi_ft.cleanup import record_resource
        import run_r2
        job_id = json.loads((folder / "training-submit.json").read_text(encoding="utf-8"))["response"]["id"]
        with run_r2.clients(settings) as client:
            job = jobs.get_job(settings, job_id, client=client)
        model = job.get("fine_tuned_model")
        if job.get("status") != "succeeded" or not model:
            raise SystemExit("Job " + job_id + " has no deployable model (status " + str(job.get("status")) + ")")
        delete_by = (datetime.now(UTC) + timedelta(hours=args.owner_hours)).isoformat(timespec="seconds")
        # Written before the PUT, so chain_r2.py tick can delete the deployment
        # even if this process ends before deployment-create.json exists.
        save(folder / "deployment-intent.json", {"at": stamp(), "name": name, "model": model, "delete_by": delete_by})
        result = deploy.create_deployment(
            settings, name, model=model, model_format="Microsoft", sku="GlobalStandard", capacity=args.capacity,
            on_created=lambda value: record_resource(name, "deployment", owner_task="T79", delete_by=delete_by))
        value = {"at": stamp(), "name": name, "model": model, "sku": "GlobalStandard", "capacity": args.capacity,
                 "delete_by": delete_by, "state": result.get("properties", {}).get("provisioningState")}
        save(folder / "deployment-create.json", value)
    elif args.action == "score":
        created = json.loads((folder / "deployment-create.json").read_text(encoding="utf-8"))
        common = {"max_tokens": 16000, "workers": 1, "reasoning_effort": None, "deadline": args.deadline}
        tuned = score_r2.score(Namespace(deployment=name, model=created["model"], key="tuned-" + args.run, **common))
        frontier = score_r2.score(Namespace(deployment=FRONTIER[0], model=FRONTIER[1], key="frontier", **common))
        if tuned.get("complete") is False or frontier.get("complete") is False:
            # Partial: the cached answers stay; a later finish asks only for the rest.
            print(json.dumps({"tuned": tuned, "frontier": frontier}, indent=2))
            sys.exit(PARTIAL)
        report = score_r2.report(Namespace(run=args.run, tuned="tuned-" + args.run, frontier="frontier"))
        value = {"tuned": tuned, "frontier": frontier, "service": {k: report["service"][k] for k in
                 ("step0_mean_reward", "final_mean_reward", "step0_pass", "final_pass")}}
    else:
        result = deploy.delete_deployment(settings, name)
        value = {"at": stamp(), "name": name, **result}
        if result["status"] in ("deleted", "already_absent"):
            item = next((r for r in cleanup.read_registry() if r.name == name and r.status not in cleanup.DONE), None)
            if item:
                cleanup._mark(Path("evidence/RESOURCES.md"), item, result["status"])
        save(folder / "deployment-delete.json", value)
    print(json.dumps(value, indent=2, default=str)[:4000])


if __name__ == "__main__":
    main()
