"""V2 HC-1 agentic RFT access probe for gpt-oss-120b and MAI-Code-1.1-Flash.

For each model it submits three tiny RFT jobs and records what the service says:

    agentic        tools (server_url) plus an endpoint grader: the V2 fact under test.
    tools_only     tools plus a string_check grader, to show whether tools alone are gated.
    endpoint_only  an endpoint grader with no tools, to show whether the grader alone is gated.

A rejected POST creates nothing. An accepted job is watched for up to WATCH_SECONDS so an
asynchronous validation failure is visible, then cancelled before training can start.
The tool and grader URLs are placeholders on example.com: this probes access, not training.
The 10 + 10 rows are synthetic FSI tool-calling items generated below by code.
Uploaded files are deleted at the end. Evidence: evidence/v2/hc1/agentic-rft.json.

Sources checked 2026-12-14:
https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning
https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/04-agentic-rft/01-agentic-rft-tools
"""
from __future__ import annotations

from datetime import UTC, datetime
import json
from pathlib import Path
import sys
import time
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc1_spike import ROOT, credential, save, settings  # noqa: E402

DATA = ROOT / "outputs/hc1-agentic"
SUFFIX = "hc1-agentic-87"
WATCH_SECONDS = 240
TOOL_URL = "https://example.com/fsi-hc1-tool"
GRADER_URL = "https://example.com/fsi-hc1-grader"
MODELS = {
    "gpt-oss-120b": {"model": "gpt-oss-120b", "route": "openai", "trainingType": "GlobalStandard"},
    "MAI-Code-1.1-Flash": {"model": "MAI-Code-1.1-Flash-2026-09-15", "route": "project",
                           "trainingType": "developerTier"},
}
TOOL_SCHEMA = {"type": "function", "function": {
    "name": "lookup_bic", "description": "Look up a bank's SWIFT BIC by its legal name.",
    "parameters": {"type": "object", "properties": {"bank_name": {"type": "string"}},
                   "required": ["bank_name"]}}}
ENDPOINT_GRADER = {"type": "endpoint", "name": "fsi_endpoint_grader", "url": GRADER_URL}
VARIANTS = ("agentic", "tools_only", "endpoint_only")
STRING_GRADER = {"type": "string_check", "name": "exact", "operation": "eq",
                 "input": "{{sample.output_text}}", "reference": "{{item.reference_answer}}"}
BANKS = ("Northbridge Savings Bank", "Harbour Mutual", "Crescent Trust Company", "Fenwick Commercial Bank",
         "Lakeshore Credit Union", "Granite Federal Bank", "Meridian Cooperative Bank", "Ashford Private Bank",
         "Riverside Merchant Bank", "Kestrel National Bank", "Oakmont Savings", "Pemberton Trust",
         "Wexford Bancorp", "Silverline Bank", "Thornbury Credit Union", "Alder Commercial",
         "Brightwater Bank", "Coldridge Trust", "Dunmore Federal", "Elmstead Bank")


def stamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def rows() -> tuple[list[dict], list[dict]]:
    items = []
    for i, bank in enumerate(BANKS):
        bic = f"{''.join(w[0] for w in bank.split())[:4].upper():X<4}US{i:02d}"[:8]
        items.append({"messages": [
            {"role": "developer", "content": "You are a payments operations assistant. Call lookup_bic "
                                             "before answering. Reply with ONLY the BIC."},
            {"role": "user", "content": f"What is the SWIFT BIC for {bank}? Use the tool first."}],
            "tools": [TOOL_SCHEMA], "reference_answer": bic})
    return items[:10], items[10:]


def method(variant: str) -> dict:
    reinforcement: dict[str, Any] = {"grader": STRING_GRADER if variant == "tools_only" else ENDPOINT_GRADER,
                                     "hyperparameters": {"n_epochs": 1}}
    if variant != "endpoint_only":
        reinforcement["tools"] = [{"name": "lookup_bic", "server_url": TOOL_URL}]
        reinforcement["max_episode_steps"] = 3
    return {"type": "reinforcement", "reinforcement": reinforcement}


COGNITIVE_SCOPE = "https://cognitiveservices.azure.com/.default"
FOUNDRY_SCOPE = "https://ai.azure.com/.default"


def clients(s, account_scope: str = COGNITIVE_SCOPE) -> dict:
    from openai import OpenAI
    cred = credential(s)
    tokens = {scope: cred.get_token(scope).token for scope in (COGNITIVE_SCOPE, FOUNDRY_SCOPE)}
    account = s.openai_endpoint.rstrip("/")
    account += "" if account.endswith("/openai/v1") else "/openai/v1"
    return {"openai": OpenAI(base_url=account + "/", timeout=90, max_retries=0, api_key=tokens[account_scope]),
            "project": OpenAI(base_url=s.project_endpoint.rstrip("/") + "/openai/v1/", timeout=90, max_retries=0,
                              api_key=tokens[FOUNDRY_SCOPE])}


def error(exc: Exception) -> dict:
    body = getattr(exc, "body", None)
    return {"type": type(exc).__name__, "status_code": getattr(exc, "status_code", None),
            "code": getattr(exc, "code", None), "message": str(getattr(exc, "message", exc))[:800],
            "body": body if isinstance(body, (dict, list)) else (str(body)[:800] if body else None)}


def dump(value: Any) -> dict:
    return value.model_dump(mode="json") if hasattr(value, "model_dump") else dict(value)


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--models", nargs="*", choices=sorted(MODELS), default=sorted(MODELS))
    parser.add_argument("--route", choices=("openai", "project"), help="override each model's route")
    parser.add_argument("--variants", nargs="*", choices=VARIANTS, default=list(VARIANTS))
    parser.add_argument("--account-scope", choices=("cognitive", "foundry"), default="cognitive",
                        help="Entra scope of the token the account route sends (the project route always "
                             "sends the ai.azure.com scope)")
    args = parser.parse_args()
    account_scope = FOUNDRY_SCOPE if args.account_scope == "foundry" else COGNITIVE_SCOPE
    models = {k: {**v, "route": args.route or v["route"]} for k, v in MODELS.items() if k in args.models}
    # One evidence file per selection, so a rerun never overwrites an earlier receipt.
    receipt = ("agentic-rft.json" if len(models) == len(MODELS) and not args.route
               else f"agentic-rft-{'-'.join(models)}{'-' + args.route if args.route else ''}"
                    f"{'-foundry-token' if args.account_scope == 'foundry' else ''}.json")
    routes = sorted({m["route"] for m in models.values()})
    s = settings()
    DATA.mkdir(parents=True, exist_ok=True)
    train, val = rows()
    for name, part in (("train", train), ("val", val)):
        (DATA / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in part), encoding="utf-8")
    out: dict[str, Any] = {"started_at": stamp(), "tool_url": TOOL_URL, "grader_url": GRADER_URL,
                           "rows": {"train": len(train), "validation": len(val)}, "suffix": SUFFIX,
                           "watch_seconds": WATCH_SECONDS, "methods": {v: method(v) for v in args.variants},
                           "account_route_token_scope": account_scope,
                           "grader_validate": {}, "uploads": {}, "submissions": [], "cleanup": {}}
    c = clients(s, account_scope)
    for route in routes:
        try:
            out["grader_validate"][route] = {"status": "ok", "response": dump(
                c[route].fine_tuning.alpha.graders.validate(grader=ENDPOINT_GRADER))}
        except Exception as exc:
            out["grader_validate"][route] = {"status": "error", "error": error(exc)}
        save(receipt, out, s)
    files: dict[str, dict[str, str]] = {}
    for route in routes:
        files[route] = {}
        for name in ("train", "val"):
            try:
                f = c[route].files.create(file=(f"{SUFFIX}-{name}.jsonl", (DATA / f"{name}.jsonl").read_bytes(),
                                                "application/jsonl"), purpose="fine-tune")
                files[route][name] = f.id
                for _ in range(60):
                    f = c[route].files.retrieve(f.id)
                    if f.status in ("processed", "error", "failed"):
                        break
                    time.sleep(5)
                out["uploads"][f"{route}/{name}"] = {"id": f.id, "status": f.status}
            except Exception as exc:
                out["uploads"][f"{route}/{name}"] = {"error": error(exc)}
        save(receipt, out, s)
    live: list[dict] = []
    for label, m in models.items():
        route = files[m["route"]]
        for variant in args.variants:
            record: dict[str, Any] = {"model_label": label, "model": m["model"], "route": m["route"],
                                      "trainingType": m["trainingType"], "variant": variant, "submitted_at": stamp()}
            if "train" not in route or "val" not in route:
                record["skipped"] = "upload failed"
            else:
                try:
                    job = c[m["route"]].fine_tuning.jobs.create(
                        model=m["model"], training_file=route["train"], validation_file=route["val"],
                        method=method(variant), suffix=f"{SUFFIX}-{variant}"[:40],
                        extra_body={"trainingType": m["trainingType"]})
                    record.update(accepted=True, job_id=job.id, status=job.status)
                    live.append(record)
                except Exception as exc:
                    record.update(accepted=False, error=error(exc))
            out["submissions"].append(record)
            save(receipt, out, s)
    deadline = time.monotonic() + WATCH_SECONDS
    while live and time.monotonic() < deadline:
        for record in live:
            if record.get("terminal"):
                continue
            try:
                job = c[record["route"]].fine_tuning.jobs.retrieve(record["job_id"])
            except Exception as exc:
                record["poll_error"] = error(exc)
                continue
            record["status"] = job.status
            if job.status in ("failed", "cancelled", "succeeded"):
                record.update(terminal=True, error_from_job=dump(job.error) if job.error else None)
        save(receipt, out, s)
        if all(r.get("terminal") for r in live):
            break
        time.sleep(15)
    for record in live:
        cl = c[record["route"]]
        try:
            record["events"] = [{"created_at": e.created_at, "level": e.level, "message": e.message[:500]}
                                for e in cl.fine_tuning.jobs.list_events(record["job_id"], limit=30)]
        except Exception as exc:
            record["events_error"] = error(exc)
        if not record.get("terminal"):
            try:
                cl.fine_tuning.jobs.cancel(record["job_id"])
                record["cancel_requested_at"] = stamp()
            except Exception as exc:
                record["cancel_error"] = error(exc)
    save(receipt, out, s)
    # Confirm the final state of every accepted job, and catch any job with this suffix
    # that a POST created without returning (for example a timed-out response). A failed
    # retrieval is recorded and retried, and the orphan scan and file deletion always run.
    try:
        for _ in range(20):
            pending = []
            for record in live:
                try:
                    job = c[record["route"]].fine_tuning.jobs.retrieve(record["job_id"])
                except Exception as exc:
                    record["final_poll_error"] = error(exc)
                    pending.append(record["job_id"])
                    continue
                record["final_status"] = job.status
                if job.status not in ("failed", "cancelled", "succeeded"):
                    pending.append(record["job_id"])
            if not pending:
                break
            time.sleep(15)
    finally:
        known = {r["job_id"] for r in live}
        orphans: list[dict] = []
        for route in routes:
            try:
                for job in c[route].fine_tuning.jobs.list(limit=50):
                    suffix = getattr(job, "user_provided_suffix", None) or getattr(job, "suffix", None) or ""
                    if suffix.startswith(SUFFIX) and job.id not in known:
                        orphan = {"route": route, "id": job.id, "status": job.status}
                        out["cleanup"].setdefault("unrecorded_jobs", []).append(orphan)
                        if job.status not in ("failed", "cancelled", "succeeded"):
                            orphans.append(orphan)
                            try:
                                c[route].fine_tuning.jobs.cancel(job.id)
                            except Exception as exc:
                                orphan["cancel_error"] = error(exc)
            except Exception as exc:
                out["cleanup"][f"list_{route}"] = error(exc)
        # A cancelled orphan counts as stopped only once the service reports a final state.
        for _ in range(20):
            for orphan in orphans:
                if orphan.get("final_status") in ("failed", "cancelled", "succeeded"):
                    continue
                try:
                    orphan["final_status"] = c[orphan["route"]].fine_tuning.jobs.retrieve(orphan["id"]).status
                except Exception as exc:
                    orphan["final_poll_error"] = error(exc)
            if all(o.get("final_status") in ("failed", "cancelled", "succeeded") for o in orphans):
                break
            time.sleep(15)
        for route, ids in files.items():
            for name, file_id in ids.items():
                try:
                    c[route].files.delete(file_id)
                    out["cleanup"][f"{route}/{name}"] = "deleted"
                except Exception as exc:
                    out["cleanup"][f"{route}/{name}"] = error(exc)
        incomplete = [k for k, v in out["cleanup"].items() if isinstance(v, dict)]
        out.update(finished_at=stamp(), accepted_jobs=len(live),
                   still_running=[r["job_id"] for r in live if r.get("final_status") not in
                                  ("failed", "cancelled", "succeeded")]
                   + [o["id"] for o in orphans if o.get("final_status") not in ("failed", "cancelled", "succeeded")],
                   cleanup_incomplete=incomplete)
        save(receipt, out, s)
    print(json.dumps({k: out[k] for k in ("accepted_jobs", "still_running", "cleanup_incomplete")}),
          json.dumps([{k: r.get(k) for k in ("model_label", "variant", "accepted", "status", "final_status")}
                      for r in out["submissions"]]))
    # A job still running or a file left behind needs a retry: say so in the exit code.
    if out["still_running"] or out["cleanup_incomplete"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
