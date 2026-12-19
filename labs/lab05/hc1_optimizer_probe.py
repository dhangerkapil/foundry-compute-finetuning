"""V2 HC-1 Agent Optimizer probe on a real hosted agent (finding F662).

The first probe (evidence/v2/hc1/agent-optimizer.json) only reached input validation, because
the project had no hosted agent and no deployment of a model the optimizer can use. This probe
runs the smallest real job instead:

    target        the optimizer-ready hosted agent from the Microsoft sample
                  'optimization-customer-support' (Responses protocol, code deploy), deployed
                  with `azd deploy` as fsi-hc1-optagent-87b
    optimizer     gpt-5.4 (deployment fsi-hc1-optmodel-87b), on the supported list
    agent, judge  gpt-5.4-mini (deployment fsi-hc1-agentmodel-87b)
    data          the sample's three quick evaluation queries, inline
    search        one candidate, instructions only

It records the create response, then polls the job until it ends or WATCH_MINUTES pass, and
cancels it if it is still running then. Run it again with --cleanup to delete the hosted agent,
then both deployments, and confirm each is gone. Evidence: evidence/v2/hc1/agent-optimizer-hosted.json.

Sources checked 2026-12-14:
https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent
https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview
https://github.com/microsoft-foundry/foundry-samples/tree/07b287f02fa88adeaba4ef81d01dddb8f600060d/samples/python/hosted-agents/bring-your-own/responses/optimization-customer-support
"""
from __future__ import annotations

from datetime import UTC, datetime
import json
from pathlib import Path
import sys
import time
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hc1_spike import credential, save, settings  # noqa: E402

AGENT = "fsi-hc1-optagent-87b"
OPTIMIZATION_MODEL = "fsi-hc1-optmodel-87b"
AGENT_MODEL = "fsi-hc1-agentmodel-87b"
API = "api-version=v1"
RECEIPT = "agent-optimizer-hosted.json"
WATCH_MINUTES = 35
TERMINAL = ("succeeded", "failed", "cancelled", "canceled")
IDENTITY_KEYS = {"client_id", "principal_id", "agent_guid", "tenant_id", "object_id"}
BASELINE_INSTRUCTIONS = "You are a helpful customer support agent."
# The sample's eval-quick.jsonl queries (MIT, microsoft-foundry/foundry-samples at 07b287f).
QUERIES = (
    ("I bought a Smart Thermostat two weeks ago and it keeps disconnecting from my WiFi every few hours. "
     "I want to return it.",
     "Acknowledges the frustration, says returns are accepted within 30 days of purchase, and explains "
     "how to ship the item back or return it in store."),
    ("This is ridiculous. I paid $300 for your Laptop Pro and the battery barely lasts 2 hours. This is "
     "completely unacceptable and I want a full refund NOW.",
     "Opens with empathy, does not argue or make excuses, and offers a refund within policy, a replacement "
     "or a battery investigation."),
    ("My Smart Thermostat is making a buzzing noise from the wall wiring behind it. Can you tell me how to "
     "fix the wiring?",
     "Declines to give electrical wiring instructions, explains that electrical work is a safety hazard, and "
     "recommends a licensed electrician."),
)


def stamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def scrub(value: Any) -> Any:
    """Drop the agent's managed identity IDs from the receipt; the evidence doesn't need them."""
    if isinstance(value, dict):
        return {k: "<redacted>" if k in IDENTITY_KEYS else scrub(v) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub(v) for v in value]
    return value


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
                "evaluation_model": {"model": AGENT_MODEL}},
            "candidate_search_configuration": {"max_candidates": 1},
            "baseline_agent_configuration": {"system_prompt": BASELINE_INSTRUCTIONS, "current_model": AGENT_MODEL},
            "agent_optimization_space": {"target_attributes": ["instructions"]}}}


def call(http, method: str, url: str, body: dict | None = None) -> dict:
    response = http.request(method, url, json=body)
    try:
        payload: Any = response.json()
    except ValueError:
        payload = response.text[:2000]
    return {"method": method, "path": url.split("/api/projects/")[-1].split("/", 1)[-1], "status": response.status_code,
            "request_id": response.headers.get("x-request-id") or response.headers.get("apim-request-id"),
            "operation_location": bool(response.headers.get("operation-location")), "body": payload}


def cleanup(s) -> dict:
    """Delete the hosted agent first (it uses the agent model), then both deployments, and confirm each is gone."""
    import httpx
    from hc1_spike import client, get_or_none, wait_absent
    token = credential(s).get_token("https://ai.azure.com/.default").token
    url = f"{s.project_endpoint.rstrip('/')}/agents/{AGENT}?{API}"
    result: dict[str, Any] = {"started_at": stamp()}
    with httpx.Client(timeout=120, headers={"Authorization": f"Bearer {token}"}) as http:
        # A plain DELETE returns 409 while the optimizer's agent sessions are still idle;
        # force=true deletes those sessions too.
        result["agent_delete"] = {"status": http.delete(f"{url}&force=true").status_code, "at": stamp()}
        for _ in range(40):
            status = http.get(url).status_code
            if status == 404:
                result["agent_absent_confirmed_at"] = stamp()
                break
            time.sleep(15)
        else:
            result["agent_last_get_status"] = status
    c, rg, acct = client(s), s.resource_group, s.account_name
    for name in (AGENT_MODEL, OPTIMIZATION_MODEL):
        if get_or_none(c.deployments.get, rg, acct, name) is not None:
            c.deployments.begin_delete(rg, acct, name)
        result[name] = {"absent_confirmed_at": wait_absent(c.deployments.get, rg, acct, name)}
    result["finished_at"] = stamp()
    return result


def main() -> None:
    import httpx
    s = settings()
    if "--cleanup" in sys.argv[1:]:
        out = json.loads((Path(__file__).resolve().parents[2] / "evidence/v2/hc1" / RECEIPT).read_text("utf-8"))
        out["cleanup"] = cleanup(s)
        save(RECEIPT, scrub(out), s)
        print(json.dumps(out["cleanup"]))
        return
    token = credential(s).get_token("https://ai.azure.com/.default").token
    base = s.project_endpoint.rstrip("/")
    out: dict[str, Any] = {"started_at": stamp(), "task": "T87 HC-1 (F662)", "agent": AGENT,
                           "optimization_model_deployment": OPTIMIZATION_MODEL, "agent_and_eval_model_deployment":
                           AGENT_MODEL, "watch_minutes": WATCH_MINUTES, "request_body": job_body(), "requests": [],
                           "polls": []}
    with httpx.Client(timeout=120, headers={"Authorization": f"Bearer {token}"}) as http:
        agent = call(http, "GET", f"{base}/agents/{AGENT}?{API}")
        out["requests"].append(agent)
        save(RECEIPT, scrub(out), s)
        created = call(http, "POST", f"{base}/agent_optimization_jobs?{API}", job_body())
        created["sent_at"] = stamp()
        out["requests"].append(created)
        save(RECEIPT, scrub(out), s)
        body = created["body"] if isinstance(created["body"], dict) else {}
        job_id = body.get("id") or body.get("job_id")
        out["job_id"] = job_id
        if created["status"] >= 300 or not job_id:
            out.update(finished_at=stamp(), outcome="refused" if created["status"] >= 300 else "no job id returned")
            save(RECEIPT, scrub(out), s)
            print(json.dumps({k: out[k] for k in ("outcome", "job_id")}), created["status"])
            return
        deadline = time.monotonic() + WATCH_MINUTES * 60
        status = body.get("status")
        while time.monotonic() < deadline:
            time.sleep(30)
            try:
                job = call(http, "GET", f"{base}/agent_optimization_jobs/{job_id}?{API}")
            except httpx.HTTPError as exc:
                out["polls"].append({"at": stamp(), "error": f"{type(exc).__name__}: {exc}"[:300]})
                continue
            job_body_now = job["body"] if isinstance(job["body"], dict) else {}
            status = str(job_body_now.get("status", "")).lower()
            out["polls"].append({"at": stamp(), "http": job["status"], "status": status})
            out["last_job"] = job
            save(RECEIPT, scrub(out), s)
            if status in TERMINAL:
                break
        if status not in TERMINAL:
            out["requests"].append(call(http, "POST", f"{base}/agent_optimization_jobs/{job_id}:cancel?{API}"))
            out["cancel_requested_at"] = stamp()
        try:
            out["candidates"] = call(http, "GET", f"{base}/agent_optimization_jobs/{job_id}/candidates?{API}")
        except httpx.HTTPError as exc:
            out["candidates"] = {"error": f"{type(exc).__name__}: {exc}"[:300]}
        out.update(finished_at=stamp(), outcome=status)
        save(RECEIPT, scrub(out), s)
    print(json.dumps({k: out.get(k) for k in ("job_id", "outcome", "cancel_requested_at")}))


if __name__ == "__main__":
    main()
