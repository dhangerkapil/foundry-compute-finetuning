"""Gold tickets for the Lab 3 agents: the Lab 3 rules applied to generator gold (decision D5 = B).

For each HC-3 optimizer or HC-4 development case, the gold ticket is what
``labs.round3.workflows.adapt()`` builds from the generator's gold extraction,
its linked gold codes and the case's ingress facts (``ingress.py``). For 3D
submissions the same path adds the appetite advisory from
``appetite.reference()`` on those gold facts. This is the v1.0 Lab 3 method.

Circularity caveat, carried in every record's provenance: the gold ticket and
the predicted ticket come from the same rules code. A defect in the rules is
counted as correct in every arm, so ticket accuracy measures what the models
change (extraction, codes, orchestration), not whether the rules are right.
Reviewed scenario-state sidecars (option A) can replace this later.

A predicted ticket is correct when it equals the gold ticket exactly.

3C complaints take fallback B (lead decision Q176, 16 December 2026). The
complaint rows carry no linked gold code, so there is no business gold
ticket (``ticket_gold`` is None and ``code_gold`` is None). The rules still
run on the gold extraction with one fixed valid code of the case's
jurisdiction (``FALLBACK_B_CODE``), because ``build_ticket`` uses the code
only for the category and for the code-validity check. The scored gold is
that ticket without its code-dependent fields (``CODE_FIELDS``), and a
prediction is compared without them too. So 3C scores the queue, flags,
clocks, notice flags and acknowledgement draft end to end; a coder answer
that is not a valid code of the case's jurisdiction still fails (it adds
CODE_REVIEW). Code accuracy and the category are not measured.
"""
from __future__ import annotations

import json
from pathlib import Path

from labs.lab03_agents import scenario, tools
from labs.lab03_agents.ingress import ingress

ROOT = Path(__file__).resolve().parents[2]
PACKS = {"3A": "a-extract", "3B": "a-extract", "3C": "b-extract", "3D": "b-extract"}
# Tool-scope gold (lead decision Q162, 15 December 2026). The round-3 b-code peril coder codes the perils of
# claims in a submission's loss runs and answers [] when there are none, and the round-3 pairing sends FNOL
# packets to it, so no round-3 coder covers the FNOL loss's own peril. The business gold (the generator's
# linked peril, ``code_gold``) is kept unchanged. Every rung's FNOL ticket is scored against the ticket that
# the rules build from the gold extraction and the coder's tool-defined answer, and the unadjusted accuracy
# against the business gold is reported beside it.
TOOL_SCOPE = {("3D", "fnol"): {"code": []}}
TOOL_SCOPE_RULE = "tool-scope gold: no round-3 coder covers FNOL peril (Q162)"
# Fallback B for 3C (Q176): one valid code per jurisdiction stands in for the missing linked gold code; the
# fields it sets are removed from both the gold and the predicted ticket before comparison.
FALLBACK_B = {("3C", "complaint")}
FALLBACK_B_CODE = {"US": "CFPB-CC-001", "UK": "FCA-ATM-01"}
CODE_FIELDS = ("category", "categories")
FALLBACK_B_RULE = ("fallback B: code-independent ticket fields only; code-dependent fields not measured, "
                   "no linked gold (Q176)")
CAVEAT = ("Rules-derived gold: the gold ticket and the prediction use the same rules code, so a rules defect is "
          "counted as correct in every arm; ticket accuracy measures model-driven differences only")


def linked_codes(subtask: str, meta: dict) -> dict:
    """The generator's linked gold codes in the coder schema's shape."""
    facts = meta["meta"]
    if subtask == "fnol":
        return {"code": [facts["linked_codes"]["peril"]]}
    if subtask == "submission":
        return {"code": list(facts["linked_codes"]["lob"])}
    if subtask == "settlement":
        return {"code": list(meta["code_target"]["code"])}
    if subtask == "dispute":
        codes = facts["transaction_codes"]
        return {"code": sorted(set(codes)), "transaction_codes": list(codes)}
    raise NotImplementedError(f"No linked gold codes for {subtask} yet")


def code_independent(ticket: dict) -> dict:
    """The ticket without the fields only the code sets (fallback B)."""
    return {k: v for k, v in ticket.items() if k not in CODE_FIELDS}


def cases(lab: str, split: str, *, limit: int | None = None) -> list[dict]:
    """Every case of the lab on the split, with its packet, ingress and rules-derived gold."""
    pack = PACKS[lab]
    rel = scenario.JOINT_SPLITS[split] if lab == "3B" else scenario.SPLITS[split][1]
    states = {}
    if lab == "3D":
        states = scenario.regenerate(pack, "submission", split, limit=limit)
    if lab == "3B":
        states = scenario.settlement_joint_states(split, limit=limit)
    if lab == "3C":
        states = scenario.regenerate(pack, "complaint", split, limit=limit)
    out, seen = [], {}
    for record, meta in scenario._committed(pack, rel):
        subtask = meta["subtask"]
        if subtask not in tools.FAMILIES[lab]:
            continue
        seen[subtask] = seen.get(subtask, 0) + 1
        if limit is not None and seen[subtask] > limit:
            continue
        raw = record["messages"][1]["content"]
        context = {"raw_text": raw, **ingress(lab, subtask, meta, states.get(meta["id"], {}).get("state"))}
        fallback = (lab, subtask) in FALLBACK_B
        coding = {"code": [FALLBACK_B_CODE[context["jurisdiction"]]]} if fallback else linked_codes(subtask, meta)
        fam = tools.family(lab, subtask, context.get("jurisdiction"))
        result = tools.apply_rules(fam, {"raw": json.dumps(meta["target"])}, {"raw": json.dumps(coding)}, context)
        if not (result["extract_valid"] and result["code_valid"]):
            raise ValueError(meta["id"] + ": generator gold is not valid under the frozen schemas")
        scored, rule = result["ticket"], None
        if (lab, subtask) in TOOL_SCOPE:
            scoped = tools.apply_rules(fam, {"raw": json.dumps(meta["target"])},
                                       {"raw": json.dumps(TOOL_SCOPE[lab, subtask])}, context)
            scored, rule = scoped["ticket"], TOOL_SCOPE_RULE
        if fallback:
            scored, rule = code_independent(result["ticket"]), FALLBACK_B_RULE
        out.append({"case_id": meta["id"], "lab": lab, "subtask": subtask, "family": subtask, "context": context,
                    "extract_gold": meta["target"], "code_gold": None if fallback else coding,
                    "ticket_gold": None if fallback else result["ticket"],
                    "ticket_scored": scored, "scoring_rule": rule,
                    "gold_abstentions": result["abstentions"],
                    "provenance": {"method": "rules_on_generator_gold", "decision": "D5 = B (Q142)",
                                   "caveat": CAVEAT}})
    return out


def score_row(case: dict, decision: dict, repeat_id) -> dict:
    """One ticket for score.py: eligibility from the agent, correctness against the scored gold ticket.

    ``correct`` uses ``ticket_scored`` (the business gold, or the tool-scope gold where TOOL_SCOPE applies);
    ``correct_business`` always compares with the business gold, so both numbers can be reported side by side.
    ``differing_fields`` and ``differing_fields_business`` name the ticket fields that differ from each gold.
    Under fallback B (3C) there is no business gold: the prediction is compared without its code-dependent
    fields, and ``correct_business`` and ``differing_fields_business`` are None (not measured).
    ``schema_valid`` is false when the specialists' final answers failed the frozen schemas (adapt() then
    abstains with SCHEMA_INVALID and builds a fallback ticket), so a schema regression stays visible (F995).
    """
    if decision["case_id"] != case["case_id"]:
        raise ValueError("Decision and gold belong to different cases")
    ticket, scored, business = decision["ticket"], case["ticket_scored"], case["ticket_gold"]
    if business is None:
        ticket = code_independent(ticket)

    def differing(gold_ticket):
        return sorted(k for k in set(ticket) | set(gold_ticket) if ticket.get(k) != gold_ticket.get(k))
    return {"case_id": case["case_id"], "repeat_id": str(repeat_id), "family": case["family"],
            "eligible": bool(decision["eligible"]), "correct": ticket == scored,
            "correct_business": None if business is None else ticket == business,
            "schema_valid": "SCHEMA_INVALID" not in decision.get("abstentions", []),
            "differing_fields": differing(scored),
            "differing_fields_business": None if business is None else differing(business),
            "gold_flags": list((business or scored).get("flags", [])),
            "predicted_flags": list(ticket.get("flags", []))}
