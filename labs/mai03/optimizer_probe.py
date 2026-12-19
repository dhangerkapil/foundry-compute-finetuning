"""T92 D1 probe: does Agent Optimizer accept an agent whose model is a fine-tuned MAI deployment?

The lead's decision D1 asks for one cheap probe before R1. This is that probe, built the same way as the
approved HC-1 access check (labs/lab05/hc1_optimizer_probe.py), with two changes: the agent's model, and the
baseline's `current_model`, is the T92 incumbent deployment `fsi-mai03-agent-92a` (T79 main2 tuned
MAI-Code-1.1-Flash, labs/mai03/serving.py), not gpt-5.4-mini; and the target is a prompt agent, because
`azd deploy` could not sign in on the build machine on 15 Dec (see `agent`).

    target        prompt agent fsi-mai03-optagent-92a, created through the project's agents API
    agent model   fsi-mai03-agent-92a (serving.py deploy)
    optimizer     gpt-5.4, deployment fsi-mai03-optmodel-92a, also the eval (judge) model
    data          the sample's three quick evaluation queries, inline (as HC-1)
    search        one candidate, instructions only

It is an access check, not a quality result: the queries are the sample's, not MAI-3 tasks. R1 itself runs
on the optimizer split with every candidate rescored by the unit-test scorer.

    python -B labs/mai03/optimizer_probe.py models --hours 1.5   # the optimization model deployment
    python -B labs/mai03/optimizer_probe.py agent                # the prompt agent on the incumbent
    python -B labs/mai03/optimizer_probe.py run                  # the job: create, poll, cancel at WATCH_MINUTES
    python -B labs/mai03/optimizer_probe.py diagnose             # if it failed: its evaluation runs, direct calls
    python -B labs/mai03/optimizer_probe.py cleanup              # the agent, then the optimization model

The incumbent deployment is released with `serving.py release`. Evidence: evidence/v2/hc6/optimizer-probe.json.

Sources checked 2026-12-15:
https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent
https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview
https://github.com/microsoft-foundry/foundry-samples/tree/07b287f02fa88adeaba4ef81d01dddb8f600060d/samples/python/hosted-agents/bring-your-own/responses/optimization-customer-support
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import sys
import time
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT / "labs" / "lab05"))
from hc1_optimizer_probe import QUERIES, TERMINAL, call, scrub  # noqa: E402
import serving  # noqa: E402

OWNER = "T92"
AGENT = "fsi-mai03-optagent-92a"
OPTIMIZATION_MODEL = "fsi-mai03-optmodel-92a"
OPTIMIZATION_SPEC = {"model": "gpt-5.4", "model_version": "2026-03-05", "model_format": "OpenAI",
                     "sku": "GlobalStandard", "capacity": 100}
AGENT_MODEL = serving.NAME
API = "api-version=v1"
RECEIPT = ROOT / "evidence" / "v2" / "hc6" / "optimizer-probe.json"
WATCH_MINUTES = 30
BASELINE_INSTRUCTIONS = "You are a helpful customer support agent."


def stamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def load() -> dict:
    return json.loads(RECEIPT.read_text("utf-8")) if RECEIPT.exists() else {}


def save(value: dict) -> None:
    RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT.write_bytes((json.dumps(scrub(value), indent=1, ensure_ascii=False) + "\n").encode("utf-8"))


def job_body() -> dict:
    return {
        "target_configuration": {"type": "foundry_agent", "name": AGENT},
        "optimization_model_configuration": {"model": OPTIMIZATION_MODEL},
        "optimization_configuration": {
            "type": "agent_optimization",
            "evaluation_configuration": {
                "training_set": {"type": "target_completion", "source": {
                    "type": "inline", "test_cases": [{"query": q, "ground_truth": g} for q, g in QUERIES]}},
                "evaluators": [{"name": "builtin.task_completion"}],
                "evaluation_model": {"model": OPTIMIZATION_MODEL}},
            "candidate_search_configuration": {"max_candidates": 1},
            "baseline_agent_configuration": {"system_prompt": BASELINE_INSTRUCTIONS, "current_model": AGENT_MODEL},
            "agent_optimization_space": {"target_attributes": ["instructions"]}}}


def token(conf) -> str:
    from azure.identity import AzureCliCredential
    return AzureCliCredential(tenant_id=conf.tenant_id, process_timeout=120).get_token(
        "https://ai.azure.com/.default").token


def models(conf, hours: float) -> dict:
    """Create the optimization model deployment, with its registry row written as soon as the PUT is accepted."""
    from fsi_ft import deploy as d
    from fsi_ft.cleanup import record_resource
    delete_by = (datetime.now(UTC) + timedelta(hours=hours)).isoformat(timespec="seconds")
    out = load()
    out.setdefault("task", "T92 D1 (Agent Optimizer on a fine-tuned MAI deployment)")
    out["optimization_model"] = {"name": OPTIMIZATION_MODEL, **OPTIMIZATION_SPEC, "delete_by": delete_by,
                                 "intent_at": stamp()}
    save(out)
    spec = dict(OPTIMIZATION_SPEC)
    result = d.create_deployment(conf, OPTIMIZATION_MODEL, model=spec.pop("model"), on_created=lambda value:
                                 record_resource(OPTIMIZATION_MODEL, "deployment", owner_task=OWNER,
                                                 delete_by=delete_by), **spec)
    out["optimization_model"].update(created_at=(result.get("systemData") or {}).get("createdAt"),
                                     state=result.get("properties", {}).get("provisioningState"))
    save(out)
    return out["optimization_model"]


def agent(conf) -> dict:
    """Create the target as a prompt agent on the incumbent deployment, through the project's agents API.

    The hosted-agent route needs `azd deploy`, and on 15 Dec azd could not sign in on this machine (its Azure
    CLI credential exited 1 while `az account get-access-token` worked). The optimizer supports prompt agents
    too (optimizer overview, 'Supported agent types'), so the probe asks the same question of a prompt agent."""
    import httpx
    base = conf.project_endpoint.rstrip("/")
    body = {"name": AGENT, "definition": {"kind": "prompt", "model": AGENT_MODEL,
                                          "instructions": BASELINE_INSTRUCTIONS}}
    out = load()
    with httpx.Client(timeout=120, headers={"Authorization": f"Bearer {token(conf)}"}) as http:
        created = call(http, "POST", f"{base}/agents?{API}", body)
    out["agent_create"] = {"at": stamp(), "request_body": body, **created}
    save(out)
    return out["agent_create"]


def run(conf) -> dict:
    import httpx
    base = conf.project_endpoint.rstrip("/")
    out = load()
    out.update(started_at=stamp(), agent=AGENT, agent_model_deployment=AGENT_MODEL,
               agent_model=serving.MODEL, optimization_and_eval_model_deployment=OPTIMIZATION_MODEL,
               watch_minutes=WATCH_MINUTES, request_body=job_body(), requests=[], polls=[])
    with httpx.Client(timeout=120, headers={"Authorization": f"Bearer {token(conf)}"}) as http:
        out["requests"].append(call(http, "GET", f"{base}/agents/{AGENT}?{API}"))
        save(out)
        created = call(http, "POST", f"{base}/agent_optimization_jobs?{API}", job_body())
        created["sent_at"] = stamp()
        out["requests"].append(created)
        save(out)
        body = created["body"] if isinstance(created["body"], dict) else {}
        job_id = out["job_id"] = body.get("id") or body.get("job_id")
        if created["status"] >= 300 or not job_id:
            out.update(finished_at=stamp(), outcome="refused" if created["status"] >= 300 else "no job id returned")
            save(out)
            return out
        deadline = time.monotonic() + WATCH_MINUTES * 60
        status = str(body.get("status", "")).lower()
        while time.monotonic() < deadline and status not in TERMINAL:
            time.sleep(30)
            try:
                job = call(http, "GET", f"{base}/agent_optimization_jobs/{job_id}?{API}")
            except httpx.HTTPError as exc:
                out["polls"].append({"at": stamp(), "error": f"{type(exc).__name__}: {exc}"[:300]})
                continue
            now = job["body"] if isinstance(job["body"], dict) else {}
            status = str(now.get("status", "")).lower()
            out["polls"].append({"at": stamp(), "http": job["status"], "status": status})
            out["last_job"] = job
            save(out)
        if status not in TERMINAL:
            out["requests"].append(call(http, "POST", f"{base}/agent_optimization_jobs/{job_id}:cancel?{API}"))
            out["cancel_requested_at"] = stamp()
        try:
            out["candidates"] = call(http, "GET", f"{base}/agent_optimization_jobs/{job_id}/candidates?{API}")
        except httpx.HTTPError as exc:
            out["candidates"] = {"error": f"{type(exc).__name__}: {exc}"[:300]}
        out.update(finished_at=stamp(), outcome=status)
        save(out)
    return out


def diagnose(conf) -> dict:
    """Why a candidate evaluation failed: the job's evaluation runs and their first output items, then the
    agent and its model called directly with the first query (one short call each)."""
    import httpx
    base = conf.project_endpoint.rstrip("/")
    out = load()
    job = (out.get("last_job") or {}).get("body") or {}
    refs = [ref for a in (job.get("activity_progress") or {}).get("activities", []) for ref in a.get("references", [])
            if ref.get("type") == "evaluation"]
    result: dict[str, Any] = {"at": stamp(), "evaluation_runs": [], "direct": []}
    query = QUERIES[0][0]
    with httpx.Client(timeout=180, headers={"Authorization": f"Bearer {token(conf)}"}) as http:
        for ref in refs:
            run_url = f"{base}/openai/v1/evals/{ref['evaluation_id']}/runs/{ref['run_id']}"
            result["evaluation_runs"].append({"ref": ref, "run": call(http, "GET", run_url),
                                              "items": call(http, "GET", run_url + "/output_items?limit=3")})
        result["direct"].append({"what": "the prompt agent through its Responses endpoint", **call(
            http, "POST", f"{base}/agents/{AGENT}/endpoint/protocols/openai/responses?{API}", {"input": query})})
        result["direct"].append({"what": "the agent's model deployment through the Responses API", **call(
            http, "POST", f"{base}/openai/v1/responses", {"model": AGENT_MODEL, "input": query,
                                                          "max_output_tokens": 2000})})
        result["direct"].append({"what": "the agent's model deployment through Chat Completions", **call(
            http, "POST", f"{base}/openai/v1/chat/completions", {
                "model": AGENT_MODEL, "messages": [{"role": "user", "content": query}],
                "max_completion_tokens": 2000})})
    out["diagnosis"] = result
    save(out)
    return {"status": [d["status"] for d in result["direct"]],
            "body": [str(d["body"])[:400] for d in result["direct"]]}


def cleanup(conf) -> dict:
    """Delete the hosted agent (force=true also ends its idle sessions), then the optimization model, and
    confirm each is gone. The incumbent deployment is released with serving.py release."""
    import httpx
    from fsi_ft import cleanup as c, deploy as d
    url = f"{conf.project_endpoint.rstrip('/')}/agents/{AGENT}?{API}"
    result: dict[str, Any] = {"started_at": stamp()}
    with httpx.Client(timeout=120, headers={"Authorization": f"Bearer {token(conf)}"}) as http:
        result["agent_delete"] = {"status": http.delete(f"{url}&force=true").status_code, "at": stamp()}
        for _ in range(40):
            status = http.get(url).status_code
            if status == 404:
                result["agent_absent_confirmed_at"] = stamp()
                break
            time.sleep(15)
        else:
            result["agent_last_get_status"] = status
    deleted = d.delete_deployment(conf, OPTIMIZATION_MODEL,
                                  owned=lambda live: live.get("tags", {}).get("workshop") == "fsi-ft")
    result[OPTIMIZATION_MODEL] = {**deleted, "at": stamp()}
    item = next((r for r in c.read_registry() if r.name == OPTIMIZATION_MODEL and r.owner_task == OWNER
                 and r.status not in c.DONE), None)
    if item:
        c._mark(ROOT / "evidence" / "RESOURCES.md", item, deleted["status"])
    result["finished_at"] = stamp()
    out = load()
    out["cleanup"] = result
    save(out)
    return result


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("action", choices=["models", "agent", "run", "diagnose", "cleanup"])
    parser.add_argument("--hours", type=float, default=1.5)
    args = parser.parse_args(argv)
    conf = serving.settings()
    actions = {"models": lambda: models(conf, args.hours), "agent": lambda: agent(conf), "run": lambda: run(conf),
               "diagnose": lambda: diagnose(conf), "cleanup": lambda: cleanup(conf)}
    value = actions[args.action]()
    print(json.dumps({k: value.get(k) for k in ("name", "state", "status", "body", "job_id", "outcome",
                                                 "agent_delete", OPTIMIZATION_MODEL) if k in value})[:3000])


if __name__ == "__main__":
    main()
