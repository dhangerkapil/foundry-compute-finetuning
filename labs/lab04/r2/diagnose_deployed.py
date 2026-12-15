"""Why a deployed scoring run returned no files: a read-only receipt (T79).

Reads the cached answers score_r2.py saved for one deployment and the job's
collect.json, and records per task the finish reason, reasoning tokens and
answer length, beside the reasoning setting the RFT job sampled with. It
sends no request and changes no score.

    diagnose_deployed.py --run main2
"""
import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
from calibrate import CACHE, digest  # noqa: E402
from score_r2 import frozen_test  # noqa: E402

EVIDENCE = ROOT / "evidence" / "lab04" / "t79"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    from fsi_ft.config import Settings
    scored = json.loads((EVIDENCE / ("test-tuned-" + args.run + ".json")).read_text(encoding="utf-8"))
    collect = json.loads((EVIDENCE / args.run / "collect.json").read_text(encoding="utf-8"))
    endpoint = Settings.load().openai_endpoint
    cache = CACHE / digest({"deployment": scored["deployment"], "options": scored["options"], "endpoint": endpoint})
    cap = scored["options"]["max_completion_tokens"]
    records, _ = frozen_test()
    outcome = {r["id"]: r["outcome"] for r in scored["rows"]}
    rows = []
    for record in records:
        raw = json.loads((cache / (digest(record["messages"]) + ".json")).read_text(encoding="utf-8"))
        diag = raw.get("response_diagnostics") or {}
        details = (diag.get("usage_details") or {}).get("completion_tokens_details") or {}
        rows.append({"id": record["id"], "outcome": outcome[record["id"]], "finish_reason": diag.get("finish_reason"),
                     "completion_tokens": raw.get("completion_tokens"), "reasoning_tokens": details.get("reasoning_tokens"),
                     "answer_chars": len(raw.get("output") or "")})
    method = collect["job"]["method"]["reinforcement"]["hyperparameters"]
    final = max(collect["checkpoints"], key=lambda c: c["step_number"])
    metrics = final["metrics"]
    value = {
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "run": args.run,
        "purpose": "diagnose the deployed tuned scoring run; read-only, no request sent, no score changed",
        "deployment": scored["deployment"], "model": scored["model"], "scoring_options": scored["options"],
        "scoring_reasoning_effort": scored["options"].get("reasoning_effort", "not sent (deployment default)"),
        "job_reasoning_effort": method.get("reasoning_effort"),
        "job_final_step": final["step_number"],
        "job_final_step_valid_reasoning_tokens_mean": metrics.get("usages/samples/valid_reasoning_tokens_mean"),
        "summary": {
            "items": len(rows),
            "finish_reason": {k: sum(1 for r in rows if r["finish_reason"] == k)
                              for k in sorted({str(r["finish_reason"]) for r in rows})},
            "empty_answer": sum(1 for r in rows if r["answer_chars"] == 0),
            "all_tokens_reasoning_at_cap": sum(1 for r in rows if r["reasoning_tokens"] == cap),
            "token_cap": cap,
        },
        "rows": rows,
    }
    out = EVIDENCE / args.run / "deployed-diagnosis.json"
    out.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: value[k] for k in ("scoring_reasoning_effort", "job_reasoning_effort",
                                            "job_final_step_valid_reasoning_tokens_mean", "summary")}, indent=2))


if __name__ == "__main__":
    main()
