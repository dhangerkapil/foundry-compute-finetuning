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
import time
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
REQUEST_TIMEOUT, MAX_RETRIES = 600, 3
# An admission estimate, not a bound: every attempt timing out, plus the
# SDK's wait before each retry (a Retry-After header can make it wait 120 s
# per retry, F617). REQUEST_TIMEOUT is httpx's per-operation timeout, so a
# response that trickles in can run past it, and nothing cancels a request
# once sent. Deployment cleanup does not wait for scoring: the chain tick
# deletes the deployment at its delete-by whatever the score is doing.
WORST_REQUEST_SECONDS = REQUEST_TIMEOUT * (MAX_RETRIES + 1) + 120 * MAX_RETRIES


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
    role = getattr(args, "role", None)
    if role:  # the system message's role only (T79 Q104); the frozen rows are unchanged
        records = [dict(r, messages=[dict(m, role=role) if m["role"] in ("system", "developer") else m
                                     for m in r["messages"]]) for r in records]
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    from fsi_ft.clients import make_client, chat
    settings = Settings.load()
    options = {"max_completion_tokens": args.max_tokens}
    if args.reasoning_effort:
        options["reasoning_effort"] = args.reasoning_effort
    cache = CACHE / digest({"deployment": args.deployment, "options": options, "endpoint": settings.openai_endpoint})
    cache.mkdir(parents=True, exist_ok=True)
    client = make_client(settings, credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=240),
                         timeout=REQUEST_TIMEOUT, max_retries=MAX_RETRIES)
    deadline = getattr(args, "deadline", None)

    def one(record):
        cached = cache / (digest(record["messages"]) + ".json")
        raw = json.loads(cached.read_text(encoding="utf-8")) if cached.exists() else None
        if raw is None or str(raw.get("error", "")).startswith("RequestNotSentError"):
            # A request starts only if its worst case (every retry timing out)
            # still ends before the deadline; the rest wait for a later run,
            # which reuses every cached answer.
            if deadline is not None and time.time() + WORST_REQUEST_SECONDS > deadline:
                return {"id": record["id"], "not_scored": True}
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
    waiting = [r["id"] for r in rows if r.get("not_scored")]
    path = EVIDENCE / ("test-" + args.key + ".json")
    if waiting:
        rows = [r for r in rows if not r.get("not_scored")]
        partial = {"at": stamp(), "complete": False, "deployment": args.deployment, "model": args.model,
                   "deadline": datetime.fromtimestamp(deadline, UTC).isoformat(timespec="seconds"),
                   "scored": len(rows), "not_scored": waiting,
                   "note": "stopped before the deadline; a later run reuses the cached answers and asks only for these"}
        path.write_text(json.dumps(partial, indent=2) + "\n", encoding="utf-8")
        return {"complete": False, "scored": len(rows), "not_scored": len(waiting)}
    passed = sum(1 for r in rows if r["pass_at_1"])
    receipt = {"at": stamp(), "purpose": "pass@1 on the frozen test split", "deployment": args.deployment, "model": args.model,
               "options": options, **({"message_role": role} if role else {}), "split": "test (frozen)", "dataset_sha256": manifest["files"]["test.jsonl"],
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
    path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt["summary"]


def check_run(name, step, ids):
    """Problems that stop an eval run from standing for its step on the frozen tasks."""
    problems = []
    if step.get("status") != "completed":
        problems.append(name + " eval run status is " + str(step.get("status")))
    if ((step.get("result_counts") or {}).get("errored") or 0) > 0:
        problems.append(name + " has errored rows")
    seen = [i["task_id"] for i in step["items"]]
    if sorted(seen) != sorted(ids):
        problems.append(name + " does not cover each frozen test task exactly once")
    if any(not isinstance(i.get("score"), (int, float)) or i.get("status") not in ("pass", "fail") for i in step["items"]):
        problems.append(name + " has rows without a graded score")
    return problems


def service_steps(run, collected, ids):
    """Per-task pass at Step 0 and at the final step, from the job's linked eval.

    Fails closed unless per-task.json is bound to the collected job: the same
    job, eval, attempt history, status and model; the final step comes from
    the job's last training attempt and is the last step that attempt
    reported; Step 0 and the final step are completed runs with one graded
    row per frozen test task. A job with no model whose last attempt reached
    no trained step falls back to the latest attempt with its own Step 0 and
    a trained step, recorded in binding["fallback"] (descriptive only).
    """
    per_task = json.loads((EVIDENCE / run / "per-task.json").read_text(encoding="utf-8"))
    if "attempt" not in per_task:
        raise SystemExit("per-task.json has no attempt binding; rerun run_r2.py per-task")
    if per_task["ambiguous_steps"]:
        raise SystemExit("repeated eval runs in the last attempt: " + ", ".join(per_task["ambiguous_steps"]))
    submitted = json.loads((EVIDENCE / run / "training-submit.json").read_text(encoding="utf-8"))["response"]["id"]
    job, starts = collected["job"], collected.get("attempt_starts") or []
    problems = [field + " differs between per-task.json and collect.json"
                for field, mine, theirs in (("job", per_task["job"], job.get("id")),
                                            ("eval", per_task["eval"], job.get("eval")),
                                            ("attempt_starts", per_task["attempt_starts"], starts),
                                            ("job_status", per_task["job_status"], job.get("status")),
                                            ("fine_tuned_model", per_task["fine_tuned_model"], job.get("fine_tuned_model")))
                if mine != theirs]
    if job.get("id") != submitted:
        problems.append("collect.json names job " + str(job.get("id")) + ", not the submitted " + submitted)
    if per_task["attempt"] != len(starts):
        problems.append("per-task.json is bound to attempt " + str(per_task["attempt"]) + " but the job has "
                        + str(len(starts)) + " training attempts")
    numbered = {int(name.split()[-1]): value for name, value in per_task["steps"].items() if name.startswith("Step ")}
    attempt, step0_attempt, fallback = per_task["attempt"], per_task["step0_attempt"], None
    if ((0 not in numbered or max(numbered) == 0)
            and not (job.get("status") == "succeeded" and job.get("fine_tuned_model"))):
        # No model, and the last attempt reached no trained step (main1: a
        # retry with no steps). Descriptive only: the latest attempt with its
        # own Step 0 and a trained step, labelled; never a before/after claim.
        attempt, numbered = complete_attempt(per_task.get("runs") or [])
        if attempt is not None:
            step0_attempt = attempt
            fallback = ("The job ended " + str(job.get("status")) + " with no model and its last attempt ("
                        + str(per_task["attempt"]) + ") reached no trained step, so these are attempt "
                        + str(attempt) + "'s own Step 0 and last step (Step " + str(max(numbered)) + ").")
    if 0 not in numbered or max(numbered) == 0:
        raise SystemExit("the service results lack Step 0 or a trained step: " + "; ".join(problems))
    last_step = max(numbered)
    first, last = numbered[0], numbered[last_step]
    reported = [r["step"] for r in collected["reward_events"]
                if r.get("attempt") == attempt and r.get("full_valid_mean_reward") is not None]
    if last["attempt"] != attempt:
        problems.append("the final eval run is from attempt " + str(last["attempt"]))
    if not reported or max(reported) != last_step:
        problems.append("the final eval step " + str(last_step) + " is not the last validation step the attempt reported ("
                        + str(max(reported) if reported else None) + ")")
    problems += check_run("Step 0", first, ids) + check_run("Step " + str(last_step), last, ids)
    if problems:
        raise SystemExit("service results not bound to the job's outcome: " + "; ".join(problems))

    def passes(step):
        return {i["task_id"]: i["score"] >= PASS_THRESHOLD for i in step["items"]}
    binding = {"job": per_task["job"], "eval": per_task["eval"], "attempt": attempt,
               "step0_attempt": step0_attempt, "step0_run": first["run_id"], "final_run": last["run_id"]}
    if fallback:
        binding["fallback"] = fallback
    return passes(first), passes(last), last_step, binding


def complete_attempt(runs):
    """The latest attempt whose eval runs hold Step 0 and a trained step: (attempt, {step: run}), or (None, {})."""
    by_attempt = {}
    for run in runs:
        if str(run.get("name", "")).startswith("Step ") and isinstance(run.get("attempt"), int):
            by_attempt.setdefault(run["attempt"], []).append(run)
    for attempt in sorted(by_attempt, reverse=True):
        names = [run["name"] for run in by_attempt[attempt]]
        if len(names) != len(set(names)):
            raise SystemExit("repeated eval runs in attempt " + str(attempt) + ": "
                             + ", ".join(sorted({n for n in names if names.count(n) > 1})))
        numbered = {int(run["name"].split()[-1]): run for run in by_attempt[attempt]}
        if 0 in numbered and max(numbered) > 0:
            return attempt, numbered
    return None, {}


def report(args):
    from fsi_ft.stats import mcnemar, paired_bootstrap
    records, manifest = frozen_test()
    ids = [r["id"] for r in records]
    collected = json.loads((EVIDENCE / args.run / "collect.json").read_text(encoding="utf-8"))
    base, final, last_step, binding = service_steps(args.run, collected, ids)
    job = collected["job"]
    # Pre-registration rules 1 and 3: only a job that finished with a model
    # gives a before/after result; anything else is descriptive only.
    primary = job.get("status") == "succeeded" and bool(job.get("fine_tuned_model"))
    rewards = collected["reward_events"]
    by_step = {r["step"]: r["full_valid_mean_reward"] for r in rewards
               if r.get("full_valid_mean_reward") is not None and r.get("attempt", 1) == binding["attempt"]}
    step0_reward = next((r["full_valid_mean_reward"] for r in rewards if r["step"] == 0
                         and r.get("attempt", 1) == binding["step0_attempt"]), None)
    b, t = [int(base[i]) for i in ids], [int(final[i]) for i in ids]
    service = {"label": "Service validation on the frozen test tasks (RFT validation file); Step 0 precedes any training update",
               "primary": primary, "job_status": job.get("status"), "fine_tuned_model": job.get("fine_tuned_model"),
               "binding": binding,
               "step0_mean_reward": step0_reward, "final_step": last_step, "final_mean_reward": by_step.get(last_step),
               "reward_by_step": by_step,
               "step0_pass": [sum(b), len(ids)], "step0_wilson95": wilson(sum(b), len(ids)),
               "final_pass": [sum(t), len(ids)], "final_wilson95": wilson(sum(t), len(ids)),
               "step0": breakdown(records, base), "final": breakdown(records, final)}
    if primary:
        service.update({"paired_bootstrap": paired_bootstrap(b, t), "mcnemar": mcnemar(b, t)})
    else:
        service["note"] = " ".join(["Descriptive only: the job did not finish with a tuned model, so no before/after "
                                    "claim is made.", binding.get("fallback", "")]).strip()
    value = {"at": stamp(), "run": args.run, "generator_version": manifest["generator_version"],
             "test_sha256": manifest["files"]["test.jsonl"], "items": len(ids), "service": service,
             "deployed": {}}
    for role, key in (("tuned", args.tuned), ("frontier", args.frontier)):
        path = EVIDENCE / ("test-" + key + ".json")
        if path.exists():
            receipt = json.loads(path.read_text(encoding="utf-8"))
            if not receipt.get("complete", True):
                raise SystemExit(path.name + " is a partial score (stopped at its deadline); finish it before the report")
            if role == "tuned" and receipt["model"] != job.get("fine_tuned_model"):
                raise SystemExit(path.name + " scored " + str(receipt["model"]) + ", not the job's model "
                                 + str(job.get("fine_tuned_model")))
            value["deployed"][role] = {"deployment": receipt["deployment"], "model": receipt["model"], **receipt["summary"]}
    if "tuned" in value["deployed"] and primary:
        receipt = json.loads((EVIDENCE / ("test-" + args.tuned + ".json")).read_text(encoding="utf-8"))
        tuned = {r["id"]: r["pass_at_1"] for r in receipt["rows"]}
        d = [int(tuned[i]) for i in ids]
        value["deployed"]["tuned_against_service_step0"] = {
            "label": "Cross-harness: deployed tuned answers against the service's Step 0 base answers, same tasks and grader",
            "paired_bootstrap": paired_bootstrap(b, d), "mcnemar": mcnemar(b, d)}
    (EVIDENCE / args.run / "scorecard.json").write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    return value


def epoch(text):
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise argparse.ArgumentTypeError("the deadline needs a UTC offset, for example 2026-12-15T08:51:05Z")
    return value.timestamp()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["score", "report"])
    parser.add_argument("--deployment")
    parser.add_argument("--model", help="model name recorded in the receipt")
    parser.add_argument("--key", help="receipt name, for example tuned-main1 or frontier")
    parser.add_argument("--max-tokens", type=int, default=16000)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--reasoning-effort")
    parser.add_argument("--deadline", type=epoch, help="score only: absolute UTC time (ISO 8601); a request starts only if its estimated worst case "
                             "ends before it")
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
