"""Serving-parity diagnosis on the CALIBRATION split only (T79, Q104).

The deployed main2 model returned no answer on the test tasks: it spent all
16,000 completion tokens on reasoning. This asks the same final-step model,
on its own short-lived deployment, the first N calibration tasks in file
order (a fixed choice, not a selection) once per cell of a 2x2 grid: message
role 'system' (as the scoring harness sends) or 'developer' (as the RFT upload
sent), and reasoning effort 'medium' (the job's own setting) or 'low'. It
records finish reason, reasoning tokens, answer length and the grader's
outcome per call, and applies the decision rule pre-registered in
evidence/lab04/t79/main2/parity/calibration-preregistration.md. No test task
is read. The deployment is deleted in the same run, only if this run owns it
(finish_r2.release, F759), and chain_r2.py tick releases it independently
once this runner has stopped or the delete-by has passed (F760).

A call starts only if its estimated worst case (score_r2.WORST_REQUEST_SECONDS)
ends RESERVE_SECONDS before the earlier of the delete-by and the end of the
durable job's window (--window-minutes, its timeout_minutes); the rest are not
asked, so the diagnosis is incomplete and decides nothing.

    calibration_parity.py --run main2 --tasks 5 --owner-hours 2 --window-minutes 120
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
import repo_grader  # noqa: E402
from finish_r2 import (CREATE_SECONDS, EVIDENCE, admission_end, create_owned, deployment_name,  # noqa: E402
                       lifecycle_paths, release, save, stamp)
from score_r2 import MAX_RETRIES, REQUEST_TIMEOUT, WORST_REQUEST_SECONDS  # noqa: E402

PACK = ROOT / "data" / "packs" / "mai-code-repair-r2"
ROLES = ("system", "developer")
EFFORTS = ("medium", "low")
COMPARISON = ("system", "medium")  # the setting J1485 scored the test tasks with
TIE_ORDER = (("developer", "medium"), ("developer", "low"), ("system", "low"))
MAX_TOKENS = 16000


def answered(row):
    return row["finish_reason"] == "stop" and row["answer_chars"] > 0


def decide(rows):
    """The pre-registered rule: a cell wins if at least 4 of 5 calls finish with
    content and the comparison cell manages at most 1 of 5; most answered wins,
    ties in TIE_ORDER; no winner means stop (option D)."""
    count = {cell: sum(1 for r in rows if (r["role"], r["effort"]) == cell and answered(r))
             for cell in (COMPARISON,) + TIE_ORDER}
    eligible = [cell for cell in TIE_ORDER if count[cell] >= 4] if count[COMPARISON] <= 1 else []
    best = max(eligible, key=lambda cell: (count[cell], -TIE_ORDER.index(cell)), default=None)
    return {"answered": {"/".join(cell): n for cell, n in count.items()},
            "winner": None if best is None else {"role": best[0], "reasoning_effort": best[1]},
            "next": "one labelled parity rescoring of the 40 test tasks with the winner" if best
                    else "stop: report the deployed gap as an open serving-parity issue (option D)"}


def calibration(n):
    data = (PACK / "validation.jsonl").read_bytes()
    manifest = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))
    if hashlib.sha256(data).hexdigest() != manifest["files"]["validation.jsonl"]:
        raise SystemExit("validation.jsonl differs from its frozen hash")
    return [json.loads(line) for line in data.decode("utf-8").splitlines()][:n]


def with_role(messages, role):
    return [dict(m, role=role) if m["role"] in ROLES else m for m in messages]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--tasks", type=int, default=5)
    parser.add_argument("--capacity", type=int, default=10)
    parser.add_argument("--owner-hours", type=float, default=2)
    parser.add_argument("--window-minutes", type=float, required=True, help="the durable job's timeout_minutes")
    args = parser.parse_args()
    started = time.time()
    os.chdir(ROOT)
    from fsi_ft.clients import chat, make_client
    from fsi_ft.config import Settings
    from azure.identity import AzureCliCredential
    settings = Settings.load()
    folder, name = EVIDENCE / args.run / "parity", deployment_name(args.run) + "c"
    folder.mkdir(exist_ok=True)
    paths = lifecycle_paths(args.run, "calibration")
    job = json.loads((EVIDENCE / args.run / "collect.json").read_text(encoding="utf-8"))["job"]
    if job["method"]["reinforcement"]["hyperparameters"]["reasoning_effort"] != EFFORTS[0]:
        raise SystemExit("the job's own effort is not " + EFFORTS[0] + "; the pre-registered grid does not apply")
    model = job["fine_tuned_model"]
    delete_by = datetime.now(UTC) + timedelta(hours=args.owner_hours)
    deadline = admission_end(delete_by, args.window_minutes, started)
    if time.time() + CREATE_SECONDS + WORST_REQUEST_SECONDS > deadline:
        raise SystemExit("too little window for one call after creation: nothing created (raise --owner-hours "
                         "or the job's --window-minutes)")
    records = calibration(args.tasks)
    rows, receipt = [], {"at": stamp(), "run": args.run, "split": "calibration (validation.jsonl), first "
                         + str(len(records)) + " rows in file order", "deployment": name, "model": model,
                         "max_completion_tokens": MAX_TOKENS, "roles": list(ROLES), "efforts": list(EFFORTS),
                         "comparison": "/".join(COMPARISON),
                         "admission_end": datetime.fromtimestamp(deadline, UTC).isoformat(timespec="seconds")}
    try:
        create_owned(settings, paths, name, model, args.capacity, delete_by.isoformat(timespec="seconds"))
        receipt["created"] = stamp()
        client = make_client(settings, credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=240),
                             timeout=REQUEST_TIMEOUT, max_retries=MAX_RETRIES)
        try:
            for record in records:
                for role, effort in [(role, effort) for role in ROLES for effort in EFFORTS]:
                    if time.time() + WORST_REQUEST_SECONDS > deadline:
                        receipt["not_asked"] = receipt.get("not_asked", 0) + 1  # never asked: no decision
                        continue
                    try:
                        raw = chat(settings, name, with_role(record["messages"], role), client=client,
                                   max_completion_tokens=MAX_TOKENS, reasoning_effort=effort).to_dict()
                    except Exception as exc:  # recorded, never retried for a better answer
                        raw = {"output": "", "error": type(exc).__name__ + ": " + str(exc)[:300]}
                    diag = raw.get("response_diagnostics") or {}
                    details = (diag.get("usage_details") or {}).get("completion_tokens_details") or {}
                    result = repo_grader.evaluate(raw.get("output", ""), record)
                    rows.append({"id": record["id"], "role": role, "effort": effort,
                                 "finish_reason": diag.get("finish_reason"),
                                 "completion_tokens": raw.get("completion_tokens"),
                                 "reasoning_tokens": details.get("reasoning_tokens"),
                                 "prompt_tokens": raw.get("prompt_tokens"),
                                 "answer_chars": len(raw.get("output") or ""), "error": raw.get("error"),
                                 "outcome": result["outcome"], "pass_at_1": result["pass_at_1"]})
                    save(folder / "calibration-diagnosis.json", dict(receipt, rows=rows, complete=False))
        finally:
            client.close()
    finally:
        receipt["deleted"] = release(settings, paths)
    cells = [(role, effort) for role in ROLES for effort in EFFORTS]
    receipt["summary"] = {"/".join(cell): {
        "calls": sum(1 for r in rows if (r["role"], r["effort"]) == cell),
        "answered": sum(1 for r in rows if (r["role"], r["effort"]) == cell and answered(r)),
        "finish_length": sum(1 for r in rows if (r["role"], r["effort"]) == cell and r["finish_reason"] == "length"),
        "passed": sum(1 for r in rows if (r["role"], r["effort"]) == cell and r["pass_at_1"])} for cell in cells}
    complete = len(rows) == len(records) * len(cells)
    receipt["decision"] = decide(rows) if complete else {"winner": None, "next": "incomplete: no decision"}
    save(folder / "calibration-diagnosis.json", dict(receipt, rows=rows, complete=complete))
    print(json.dumps({"summary": receipt["summary"], "decision": receipt["decision"]}, indent=2))


if __name__ == "__main__":
    main()
