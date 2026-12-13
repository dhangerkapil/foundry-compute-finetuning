"""Score the frozen T79 test split and build the before/after scorecard.

    score_r2.py score  --deployment <name> --model "<label>" --key tuned-main1
    score_r2.py report --run main1 --tuned tuned-main1 --frontier frontier

score: only after freezing. It refuses unless manifest.json is frozen and
test.jsonl still has its frozen hash. Raw completions are cached, and a
re-run never asks again for a better answer.

report: pairs the service's Step 0 (before any training update) and final-step
validation results per test task, read from <run>/per-task.json, with McNemar
and a paired bootstrap interval. Deployed pass@1 with Wilson intervals, for
the tuned model and the frontier reference, sits beside it. Run from the
repository root with the repository .venv.
"""
import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
import repo_grader  # noqa: E402
from calibrate import CACHE, digest, wilson  # noqa: E402

DATA = ROOT / "data" / "packs" / "mai-code-repair-r2"
EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
PASS_THRESHOLD = 0.5  # the reward is 0 or 0.95 to 1.0 (run_r2.grader)


def stamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def frozen_test():
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    if not manifest.get("frozen"):
        raise SystemExit("The test split is not frozen; score the calibration split with calibrate.py instead")
    data = (DATA / "test.jsonl").read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest["files"]["test.jsonl"]:
        raise SystemExit("test.jsonl differs from its frozen hash")
    return [json.loads(line) for line in data.decode("utf-8").splitlines()], manifest


def breakdown(rows, passed):
    def tally(key):
        return {str(k): [sum(1 for r in rows if r[key] == k and passed[r["id"]]), sum(1 for r in rows if r[key] == k)]
                for k in sorted({r[key] for r in rows})}
    return {"by_codebase": tally("codebase"), "by_n_bugs": tally("n_bugs")}


def score(args):
    records, manifest = frozen_test()
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    from fsi_ft.clients import make_client, chat
    settings = Settings.load()
    options = {"max_completion_tokens": args.max_tokens}
    if args.reasoning_effort:
        options["reasoning_effort"] = args.reasoning_effort
    cache = CACHE / digest({"deployment": args.deployment, "options": options, "endpoint": settings.openai_endpoint})
    cache.mkdir(parents=True, exist_ok=True)
    client = make_client(settings, credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=240), timeout=600, max_retries=3)

    def one(record):
        cached = cache / (digest(record["messages"]) + ".json")
        raw = json.loads(cached.read_text(encoding="utf-8")) if cached.exists() else None
        if raw is None or str(raw.get("error", "")).startswith("RequestNotSentError"):
            try:
                raw = chat(settings, args.deployment, record["messages"], client=client, **options).to_dict()
            except Exception as exc:  # recorded, never retried for a better answer
                raw = {"output": "", "error": type(exc).__name__ + ": " + str(exc)[:300]}
            cached.write_text(json.dumps(raw), encoding="utf-8")
        result = repo_grader.evaluate(raw.get("output", ""), record)
        return {"id": record["id"], "codebase": record["codebase"], "n_bugs": record["n_bugs"],
                "request_error": raw.get("error"), "prompt_tokens": raw.get("prompt_tokens"),
                "completion_tokens": raw.get("completion_tokens"), **result}

    try:
        rows = [one(records[0])]
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            rows += list(pool.map(one, records[1:]))
    finally:
        client.close()
    passed = sum(1 for r in rows if r["pass_at_1"])
    receipt = {"at": stamp(), "purpose": "pass@1 on the frozen test split", "deployment": args.deployment, "model": args.model,
               "options": options, "split": "test (frozen)", "dataset_sha256": manifest["files"]["test.jsonl"],
               "generator_version": manifest["generator_version"], "grader_revision": repo_grader.GRADER_REVISION,
               "summary": {"items": len(rows), "passed": passed, "pass_at_1": round(passed / len(rows), 4),
                           "wilson95": wilson(passed, len(rows)),
                           "mean_reward": round(sum(r["reward"] for r in rows) / len(rows), 4),
                           **breakdown(rows, {r["id"]: r["pass_at_1"] for r in rows}),
                           "outcomes": {o: sum(1 for r in rows if r["outcome"] == o) for o in sorted({r["outcome"] for r in rows})},
                           "request_errors": sum(1 for r in rows if r["request_error"])},
               "usage": {"prompt_tokens": sum(r["prompt_tokens"] or 0 for r in rows),
                         "completion_tokens": sum(r["completion_tokens"] or 0 for r in rows)},
               "rows": rows}
    (EVIDENCE / ("test-" + args.key + ".json")).write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt["summary"]


def service_steps(run):
    """Per-task pass at Step 0 and at the final step, from the job's linked eval."""
    steps = json.loads((EVIDENCE / run / "per-task.json").read_text(encoding="utf-8"))["steps"]
    numbered = {int(name.split()[-1]): value for name, value in steps.items() if name.startswith("Step ")}
    first, last = numbered[0], numbered[max(numbered)]

    def passes(step):
        return {i["task_id"]: (i.get("score") or 0) >= PASS_THRESHOLD for i in step["items"]}
    return passes(first), passes(last), max(numbered)


def report(args):
    from fsi_ft.stats import mcnemar, paired_bootstrap
    records, manifest = frozen_test()
    ids = [r["id"] for r in records]
    base, final, last_step = service_steps(args.run)
    missing = [i for i in ids if i not in base or i not in final]
    if missing:
        raise SystemExit(str(len(missing)) + " test tasks lack a service result, for example " + missing[0])
    rewards = json.loads((EVIDENCE / args.run / "collect.json").read_text(encoding="utf-8"))["reward_events"]
    by_step = {r["step"]: r["full_valid_mean_reward"] for r in rewards if r.get("full_valid_mean_reward") is not None}
    b, t = [int(base[i]) for i in ids], [int(final[i]) for i in ids]
    value = {"at": stamp(), "run": args.run, "generator_version": manifest["generator_version"],
             "test_sha256": manifest["files"]["test.jsonl"], "items": len(ids),
             "service": {"label": "Service validation on the frozen test tasks (RFT validation file); Step 0 precedes any training update",
                         "step0_mean_reward": by_step.get(0), "final_step": last_step, "final_mean_reward": by_step.get(last_step),
                         "reward_by_step": by_step,
                         "step0_pass": [sum(b), len(ids)], "step0_wilson95": wilson(sum(b), len(ids)),
                         "final_pass": [sum(t), len(ids)], "final_wilson95": wilson(sum(t), len(ids)),
                         "paired_bootstrap": paired_bootstrap(b, t), "mcnemar": mcnemar(b, t),
                         "step0": breakdown(records, base), "final": breakdown(records, final)},
             "deployed": {}}
    for role, key in (("tuned", args.tuned), ("frontier", args.frontier)):
        path = EVIDENCE / ("test-" + key + ".json")
        if path.exists():
            receipt = json.loads(path.read_text(encoding="utf-8"))
            value["deployed"][role] = {"deployment": receipt["deployment"], "model": receipt["model"], **receipt["summary"]}
    if "tuned" in value["deployed"]:
        receipt = json.loads((EVIDENCE / ("test-" + args.tuned + ".json")).read_text(encoding="utf-8"))
        tuned = {r["id"]: r["pass_at_1"] for r in receipt["rows"]}
        d = [int(tuned[i]) for i in ids]
        value["deployed"]["tuned_against_service_step0"] = {
            "label": "Cross-harness: deployed tuned answers against the service's Step 0 base answers, same tasks and grader",
            "paired_bootstrap": paired_bootstrap(b, d), "mcnemar": mcnemar(b, d)}
    (EVIDENCE / args.run / "scorecard.json").write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["score", "report"])
    parser.add_argument("--deployment")
    parser.add_argument("--model", help="model name recorded in the receipt")
    parser.add_argument("--key", help="receipt name, for example tuned-main1 or frontier")
    parser.add_argument("--max-tokens", type=int, default=16000)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--reasoning-effort")
    parser.add_argument("--run", default="main1")
    parser.add_argument("--tuned", default="tuned-main1")
    parser.add_argument("--frontier", default="frontier")
    args = parser.parse_args()
    os.chdir(ROOT)
    if args.action == "score":
        if not (args.deployment and args.model and args.key):
            parser.error("score needs --deployment, --model and --key")
        value = score(args)
    else:
        value = report(args)
    print(json.dumps(value, indent=2, default=str)[:4000])


if __name__ == "__main__":
    main()
