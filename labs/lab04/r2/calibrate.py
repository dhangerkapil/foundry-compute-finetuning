"""Score one deployment on the T79 calibration split (difficulty signal only).

Only validation.jsonl (the calibration split) is allowed. The frozen test
split is scored by the post-training scorer, never here. Raw completions are
cached and reused, so a re-run never asks for a better answer.

    .venv/Scripts/python.exe labs/lab04/r2/calibrate.py --deployment gpt-6-astra --model gpt-6-astra --key frontier
"""
import argparse
import hashlib
import json
import math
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

DATA = ROOT / "data" / "packs" / "mai-code-repair-r2"
EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
CACHE = ROOT / "outputs" / "lab04-r2" / "responses"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def wilson(k, n, z=1.959964):
    if not n:
        return [0.0, 0.0]
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--deployment", required=True)
    parser.add_argument("--model", required=True, help="model name recorded in the receipt")
    parser.add_argument("--key", required=True, help="receipt name, for example frontier or oss120b")
    parser.add_argument("--max-tokens", type=int, default=16000)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--reasoning-effort")
    parser.add_argument("--limit", type=int, help="first N calibration tasks, for a preliminary probe")
    args = parser.parse_args()
    os.chdir(ROOT)
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    from fsi_ft.clients import make_client, chat
    settings = Settings.load()
    path = DATA / "validation.jsonl"
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    if args.limit:
        records = records[:args.limit]
    options = {"max_completion_tokens": args.max_tokens}
    if args.reasoning_effort:
        options["reasoning_effort"] = args.reasoning_effort
    cache = CACHE / digest({"deployment": args.deployment, "options": options, "endpoint": settings.openai_endpoint})
    cache.mkdir(parents=True, exist_ok=True)
    # One credential and client shared by every worker thread.
    client = make_client(settings, credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=240), timeout=600, max_retries=3)

    def one(record):
        cached = cache / (digest(record["messages"]) + ".json")
        raw = json.loads(cached.read_text(encoding="utf-8")) if cached.exists() else None
        # A request that was never sent produced no answer, so sending it now
        # cannot select a better one.
        if raw is None or str(raw.get("error", "")).startswith("RequestNotSentError"):
            try:
                raw = chat(settings, args.deployment, record["messages"], client=client, **options).to_dict()
            except Exception as exc:  # recorded, never retried for a better answer
                raw = {"output": "", "error": type(exc).__name__ + ": " + str(exc)[:300]}
            cached.write_text(json.dumps(raw), encoding="utf-8")
        score = repo_grader.evaluate(raw.get("output", ""), record)
        return {"id": record["id"], "codebase": record["codebase"], "n_bugs": record["n_bugs"],
                "multi_file": record["multi_file"], "request_error": raw.get("error"),
                "prompt_tokens": raw.get("prompt_tokens"), "completion_tokens": raw.get("completion_tokens"),
                "latency_seconds": raw.get("latency_seconds"), **score}

    try:
        # The first call warms the shared token before worker threads start.
        rows = [one(records[0])]
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            rows += list(pool.map(one, records[1:]))
    finally:
        client.close()
    passed = sum(1 for r in rows if r["pass_at_1"])
    summary = {"items": len(rows), "passed": passed, "pass_at_1": round(passed / len(rows), 4),
               "wilson95": wilson(passed, len(rows)),
               "mean_reward": round(sum(r["reward"] for r in rows) / len(rows), 4),
               "by_n_bugs": {str(k): [sum(1 for r in rows if r["n_bugs"] == k and r["pass_at_1"]),
                                      sum(1 for r in rows if r["n_bugs"] == k)] for k in (1, 2, 3, 4)},
               "by_codebase": {c: [sum(1 for r in rows if r["codebase"] == c and r["pass_at_1"]),
                                   sum(1 for r in rows if r["codebase"] == c)] for c in sorted({r["codebase"] for r in rows})},
               "outcomes": {o: sum(1 for r in rows if r["outcome"] == o) for o in sorted({r["outcome"] for r in rows})},
               "request_errors": sum(1 for r in rows if r["request_error"])}
    receipt = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "purpose": "difficulty signal on the calibration split only",
               "deployment": args.deployment, "model": args.model, "options": options,
               "split": "validation (calibration)", "limit": args.limit, "dataset_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
               "grader_revision": repo_grader.GRADER_REVISION, "summary": summary,
               "usage": {"prompt_tokens": sum(r["prompt_tokens"] or 0 for r in rows),
                         "completion_tokens": sum(r["completion_tokens"] or 0 for r in rows)},
               "rows": rows}
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / ("calibration-" + args.key + ("-probe" if args.limit else "") + ".json")).write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
