"""Request and response text for the hosted Lab 3 agents.

The agent receives one case as JSON text, in the shape ``agent.case_input``
writes: ``case_id``, ``lab``, ``subtask``, ``ingress`` (system-of-record facts
such as notice dates) and ``packet`` (the original documents). It answers
with the proposed ticket as JSON text. Nothing here calls a model.
"""
from __future__ import annotations

import json

from labs.lab03_agents import tools
from labs.round3 import workflows


def parse_case(text: str, lab: str) -> dict:
    """One case for this agent's lab. Gold fields are never accepted as input."""
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        raise ValueError("The request must be one case as JSON text") from None
    if not isinstance(value, dict) or set(value) != {"case_id", "lab", "subtask", "ingress", "packet"}:
        raise ValueError("The case needs exactly case_id, lab, subtask, ingress and packet")
    if value["lab"] != lab or value["subtask"] not in tools.FAMILIES[lab]:
        raise ValueError(f"This agent handles lab {lab} only")
    ingress = value["ingress"]
    if not isinstance(ingress, dict) or set(ingress) - workflows.CONTEXT[lab]:
        raise ValueError("Ingress holds only the lab's system-of-record facts")
    if not isinstance(value["packet"], str) or not value["packet"].strip():
        raise ValueError("The packet must be the original document text")
    return {"case_id": str(value["case_id"]), "lab": lab, "subtask": value["subtask"],
            "context": {"raw_text": value["packet"], **ingress}}


def render(result: dict) -> str:
    """The answer a person (or the optimizer's judge) reads: the ticket and why it is or is not released."""
    return json.dumps({"case_id": result["case_id"], "ticket": result["ticket"], "eligible": result["eligible"],
                       "abstentions": result["abstentions"], "orchestrator_review": result["orchestrator_review"],
                       "review_reasons": result["review_reasons"],
                       "tools_called": [call["tool"] for call in result["tool_calls"]],
                       "specialist_calls": result["specialist_calls"],
                       "specialist_usage": specialist_usage(result)},
                      ensure_ascii=False, sort_keys=True)


def total_usage(result: dict) -> dict:
    """Orchestrator tokens across turns (the hosted response's usage field)."""
    keys = ("input_tokens", "output_tokens", "total_tokens")
    return {key: sum(int((u or {}).get(key) or 0) for u in result["orchestrator_usage"]) for key in keys}


def specialist_usage(result: dict) -> dict:
    """Specialist tokens per deployment for this case, for the per-arm cost basis."""
    keys = ("prompt_tokens", "completion_tokens", "total_tokens")
    out = {}
    for call in result["specialist_calls"]:
        totals = out.setdefault(call.get("deployment") or "unknown", {key: 0 for key in keys} | {"calls": 0})
        totals["calls"] += 1
        for key in keys:
            totals[key] += int((call.get("usage") or {}).get(key) or 0)
    return out
