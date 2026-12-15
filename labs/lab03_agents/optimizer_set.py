"""The Agent Optimizer dataset for one Lab 3 agent, from the HC-3 optimizer split only.

Run from the repository root:
    python -m labs.lab03_agents.optimizer_set --lab 3A --out outputs/t91/optimizer

Each row follows the optimizer dataset format of the Microsoft Foundry sample
(``{name, query, criteria: [{name, instruction}]}``; the eval model scores
each criterion pass or fail), plus ``test_case_rubric``: the same criteria as
``{id, description, weight}`` items, the row rubric that the built-in
``builtin.task_level_rubric`` evaluator reads. The query is the case exactly as the hosted
agent receives it (``agent.case_input``: packet and ingress, never gold). The
criteria are written from the rules-derived gold ticket (``gold.py``): the
release decision, the queue, the flags, the codes and, for 3A, each
transaction's regulation and clocks. Development and sealed rows never reach
the optimizer (O8); this module reads the optimizer split only.

The optimizer ranks candidates by its judged score. Gate decisions are made
by the repository's exact ticket scorer on development (``score.py``).
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from labs.lab03_agents import agent, gold

RUBRIC_LIMIT = 20  # rubric_dimensions maxItems in builtin.task_level_rubric version 2
CLOCKS = ("statement_deadline", "notice_timely", "provisional_credit_by", "acknowledge_by", "resolve_by",
          "outer_90_day_cap")


def _criteria(case: dict) -> list[dict]:
    ticket = case["ticket_scored"]  # the scored gold: tool-scope for 3D FNOL (gold.TOOL_SCOPE, Q162)
    released = bool(ticket["stp"])
    out = [{"name": "release_decision",
            "instruction": ("The answer must mark the case eligible for straight-through processing (eligible: true)."
                            if released else
                            "The answer must not mark the case eligible (eligible: false); it needs a person.")},
           {"name": "flags", "instruction": "The ticket's flags must be exactly " + json.dumps(ticket.get("flags", [])) + "."},
           {"name": "queue", "instruction": "The ticket's queue must be " + json.dumps(ticket.get("queue")) + "."},
           {"name": "used_tools", "instruction": "The answer must list extract_fields, assign_code and apply_rules "
                                                 "among the tools called."}]
    if case["subtask"] == "dispute":
        for i, tx in enumerate(ticket["transactions"]):
            clocks = {k: tx["clocks"][k] for k in CLOCKS if k in tx["clocks"]}
            out.append({"name": f"transaction_{i}",
                        "instruction": f"Transaction {i} must have code {json.dumps(tx['code'])}, regulation "
                                       f"{json.dumps(tx['regulation'])}, queue {json.dumps(tx['queue'])} and clocks "
                                       f"{json.dumps(clocks, sort_keys=True)}."})
    else:
        out.append({"name": "codes", "instruction": "The ticket's proposed codes must be "
                                                    + json.dumps(ticket.get("proposed_codes")) + "."})
    if case["subtask"] == "submission":
        out.append({"name": "appetite_advisory", "instruction": "The ticket's appetite advisory must be "
                                                                + json.dumps(ticket.get("appetite_advisory"), sort_keys=True)
                                                                + ", and the case must go to a person."})
    return out


def rows(lab: str, *, limit: int | None = None) -> list[dict]:
    """One optimizer dataset row per optimizer-split case of the lab."""
    out = []
    for case in gold.cases(lab, "optimizer", limit=limit):
        if "-optimizer-" not in case["case_id"]:
            raise ValueError(case["case_id"] + ": only optimizer-split rows may reach the optimizer")
        query = agent.case_input({"case_id": case["case_id"], "lab": lab, "subtask": case["subtask"],
                                  "context": case["context"]})
        criteria = _criteria(case)
        if len(criteria) > RUBRIC_LIMIT:
            raise ValueError(f"{case['case_id']}: {len(criteria)} criteria, over the rubric limit of {RUBRIC_LIMIT}")
        # The same criteria as the row rubric that builtin.task_level_rubric reads (rubric_dimensions, mapped from
        # ${data.test_case_rubric}); every criterion weighs the same.
        rubric = [{"id": c["name"], "description": c["instruction"], "weight": 1} for c in criteria]
        out.append({"name": case["case_id"], "query": query, "criteria": criteria, "test_case_rubric": rubric})
    return out


def write(lab: str, out: Path) -> dict:
    data = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows(lab))
    path = out / f"optimizer-{lab.lower()}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data, encoding="utf-8", newline="\n")
    return {"lab": lab, "path": str(path), "rows": data.count("\n"),
            "sha256": hashlib.sha256(data.encode("utf-8")).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lab", required=True, choices=sorted(gold.PACKS))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(write(args.lab, args.out), indent=1))


if __name__ == "__main__":
    main()
