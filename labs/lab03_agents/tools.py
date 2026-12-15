"""Function tools for the Lab 3 workflow agents: extract fields, assign codes, apply rules.

The hosted agent for each lab (3A disputes, 3B settlement exceptions, 3C
complaints, 3D claims and submissions) exposes three tools to its
orchestrator. They reuse the round-3 workflow code unchanged:

- ``extract_fields`` sends the packet to the extractor specialist with the
  frozen round-3 extraction prompt, then validates the reply against the
  frozen schema.
- ``assign_code`` builds the coder's input with
  ``labs.round3.workflows.build_code_request``, so the coder sees the
  original packet and the extractor's proposal exactly as in the round-3
  workflow evaluation.
- ``apply_rules`` turns both answers and the ingress context into a proposed
  ticket with ``labs.round3.workflows.adapt``. Deadlines, clocks, queues and
  flags stay in that code.

The specialist call is injected: ``call(messages, options)`` returns the reply
text, or ``{content, usage, deployment}`` when the caller meters tokens. Tests
pass a fake; the hosted agent passes a Chat Completions client authenticated
with its managed identity. A tool never writes to a system of record, and no
tool moves money, changes a trade, or decides a claim or credit outcome. The
ticket is a proposal for a person.

Submission appetite (3D). The workshop brief keeps the fictional appetite
guideline (``labs/lab03d_claims/appetite-guideline.md``) in code, so
``apply_rules`` runs ``appetite.reference`` on the facts derived from the
extraction, not on gold. ``appetite.apply`` then adds an advisory only: it
sets APPETITE_HUMAN_REVIEW, never clears a flag and never makes a submission
straight-through. This differs from the round-3 workflow evaluation, which
measures a separately captured model advisory.
"""
from __future__ import annotations

from decimal import Decimal
import json
from pathlib import Path
from typing import Callable

from labs.lab03d_claims import appetite, rules as claims
from labs.round3 import workflows

ROOT = Path(__file__).resolve().parents[2]
UNKNOWN = workflows.UNKNOWN
# lab -> subtask -> (extraction schema and prompt name, code schema and prompt name).
# 3C picks its coder by the ingress jurisdiction.
FAMILIES = {
    "3A": {"dispute": ("a-extract.dispute", "a-code.dispute")},
    "3B": {"settlement": ("a-extract.settlement", "a-code.settlement_break")},
    "3C": {"complaint": ("b-extract.complaint", {"US": "b-code.complaint_us", "UK": "b-code.complaint_uk"})},
    "3D": {"fnol": ("b-extract.fnol", "b-code.peril"), "submission": ("b-extract.submission", "b-code.lob")},
}
FOCUS_NOTE = "\n\nOrchestrator focus note (the packet above is the only source of facts): {note}"
Call = Callable[[list, dict], str | dict]


def _read(kind: str, name: str):
    if kind == "schema":
        return json.loads((ROOT / "data/schemas/round3" / (name + ".schema.json")).read_text(encoding="utf-8"))
    return read_prompt(name)


def read_prompt(name: str) -> str:
    """A frozen round-3 system prompt by schema name."""
    return (ROOT / "data/prompts/round3" / (name + ".system.txt")).read_text(encoding="utf-8")


def family(lab: str, subtask: str, jurisdiction: str | None = None) -> dict:
    """The frozen schemas and system prompts for one workflow family."""
    if lab not in FAMILIES or subtask not in FAMILIES[lab]:
        raise ValueError(f"Unsupported workflow family: {lab} {subtask}")
    extract, code = FAMILIES[lab][subtask]
    if isinstance(code, dict):
        if jurisdiction not in code:
            raise ValueError("Lab 3C needs an explicit US or UK ingress jurisdiction to choose its coder")
        code = code[jurisdiction]
    return {"lab": lab, "subtask": subtask, "extract_name": extract, "code_name": code,
            "extract_schema": _read("schema", extract), "code_schema": _read("schema", code),
            "extract_prompt": _read("prompt", extract), "code_prompt": _read("prompt", code)}


def _answer(reply, schema: dict) -> dict:
    """A specialist reply is its text, or {content, usage, deployment} so cost evidence keeps its tokens."""
    if isinstance(reply, dict):
        text, meta = reply["content"], {"deployment": reply.get("deployment"), "usage": reply.get("usage") or {}}
    else:
        text, meta = reply, None
    parsed, errors = workflows.parse(text, schema)
    return {"valid": not errors, "output": parsed if not errors else None, "errors": errors, "raw": text, "call": meta}


def extract_fields(call: Call, fam: dict, raw_text: str, *, options: dict, focus: str | None = None) -> dict:
    """Ask the extractor for the family's record. An optional focus note may point at a passage, never supply a value."""
    content = raw_text + (FOCUS_NOTE.format(note=focus) if focus else "")
    messages = [{"role": "system", "content": fam["extract_prompt"]}, {"role": "user", "content": content}]
    return _answer(call(messages, dict(options)), fam["extract_schema"])


def assign_code(call: Call, fam: dict, raw_text: str, extraction: dict, *, options: dict) -> dict:
    """Ask the coder for the family's codes, given the packet and the extractor's proposal."""
    source = workflows.input_hash(raw_text)
    contract = workflows.workflow_contract(lab=fam["lab"], subtask=fam["subtask"], extract_schema=fam["extract_schema"],
                                           code_schema=fam["code_schema"], code_system_prompt=fam["code_prompt"],
                                           code_options=options)
    response = {"output": extraction["raw"]}
    capture = {"case_id": source, "source_sha256": source, "input_sha256": source, "sample_index": 0,
               "response": response, "response_sha256": workflows.canonical_hash(response)}
    request = workflows.build_code_request(case_id=source, source_sha256=source, raw_text=raw_text,
                                           extraction_capture=capture, contract=contract,
                                           extract_schema=fam["extract_schema"], code_schema=fam["code_schema"],
                                           code_system_prompt=fam["code_prompt"])
    return _answer(call(request["messages"], dict(request["options"])), fam["code_schema"])


def guideline_facts(extracted: dict, ticket: dict) -> dict:
    """Submission facts for the appetite guideline, from the extraction and adapt()'s computed totals."""
    flat = workflows.unbox(extracted)
    computed = ticket["computed_totals"]
    paid = [claims.decimal(row["paid"]) for row in flat["losses"]]
    largest = f"{max(paid, default=Decimal(0)):.2f}" if all(v is not None for v in paid) else UNKNOWN
    return {**flat, "number_of_locations": computed["location_count"],
            "loss_years_reported": str(ticket["loss_years_reported"]),
            "total_insured_value": computed["total_insured_value"],
            "total_paid_losses": computed["total_paid"], "largest_single_loss": largest}


def apply_rules(fam: dict, extraction: dict, coding: dict, context: dict) -> dict:
    """Build the proposed ticket in code from the two answers and the ingress context."""
    kwargs = dict(lab=fam["lab"], subtask=fam["subtask"], extraction=extraction["raw"], coding=coding["raw"],
                  context=context, extract_schema=fam["extract_schema"], code_schema=fam["code_schema"])
    result = workflows.adapt(**kwargs)
    if fam["subtask"] != "submission" or not (result["extract_valid"] and result["code_valid"]):
        return result
    # Two passes: the first gives adapt()'s computed totals, the second adds the advisory.
    advisory = appetite.reference(guideline_facts(result["extracted"], result["ticket"]))
    return workflows.adapt(**kwargs, appetite_output=json.dumps(advisory))


def decide(result: dict, needs_review: list[str] | None = None) -> dict:
    """The orchestrator may send a case to review; it can never make one straight-through."""
    review = sorted(set(needs_review or []))
    ticket = result["ticket"]
    return {"ticket": ticket, "abstentions": result["abstentions"], "orchestrator_review": review,
            "rules_allow_release": result["rules_allow_release"],
            "eligible": bool(result["rules_allow_release"] and not review and not ticket.get("flags")),
            "prediction_sha256": result["prediction_sha256"]}
