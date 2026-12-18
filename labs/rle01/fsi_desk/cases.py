"""Case builder for the FSI Intake Desk environment (synthetic data only).

A task record joins one round-3 extraction packet with its code-generated
gold: the extraction target, the generator's linked codes, and a gold ticket
built by the same deterministic Lab 3 rules (labs/round3/workflows.adapt) the
environment uses at submit time. The rules therefore produce both the gold
ticket and the graded ticket ("gold circularity"); say so in any evidence.

Gold lives only under task["hidden"]. Tools and prompts read task["public"].

Lab 3D submissions also carry a gold appetite advisory: the deterministic
reference guideline (labs/lab03d_claims/appetite.reference) applied to the gold
facts. The model must answer it through submit_case(appetite=...).

Coverage: 3A disputes and 3D FNOL/submissions carry joint code gold in the
round-3 extraction packs. 3B settlement comes from the joint rows (T91's
data/packs/a-extract/joint-3b and T104's joint-3b-t104), whose ingress is the
regenerated booking and SSI record. 3B rows in the round-3 extraction packs have
no linked codes, so they raise GoldGap, never guessed.

3C complaints take fallback B, the same rule as T91 (lead decision Q176): the
complaint rows carry no linked gold code. Ingress (jurisdiction, received date,
prior flags) comes from the regenerated scenario state
(labs/rle01/fsi_desk/complaint3c.py). The rules run on the gold extraction
with one fixed valid code of the case's jurisdiction, and the hidden gold
ticket drops the code-dependent fields (category, categories). The grader
then scores 3C without its coding component and compares tickets without
those fields, so code accuracy is not measured for banking.
"""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path

from labs.lab03d_claims import appetite, rules as claim_rules
from labs.round3 import workflows

ROOT = Path(__file__).resolve().parents[3]
BUCKETS = {"3A": "payments_capital_markets", "3B": "payments_capital_markets",
           "3C": "banking", "3D": "insurance"}
LAB_OF = {"dispute": "3A", "settlement": "3B", "complaint": "3C", "fnol": "3D", "submission": "3D"}
PACK_OF = {"3A": "a-extract", "3B": "a-extract", "3C": "b-extract", "3D": "b-extract"}
CODE_SCHEMA = {"dispute": "a-code.dispute", "settlement": "a-code.settlement_break",
               "fnol": "b-code.peril", "submission": "b-code.lob"}
# A system-of-record fact the submission workflow needs at ingress. The
# round-3 generator does not emit it, so the desk supplies one fixed value.
SUBMISSION_LOSS_YEARS = 5
# Fallback B for 3C (same values and rule as labs/lab03_agents/gold.py).
FALLBACK_B_CODE = {"US": "CFPB-CC-001", "UK": "FCA-ATM-01"}
CODE_FIELDS = ("category", "categories")
FALLBACK_B_RULE = ("fallback B: code-independent ticket fields only; code-dependent fields not measured, "
                   "no linked gold (Q176)")


def code_independent(ticket):
    """The ticket without the fields only the code sets (fallback B)."""
    return {k: v for k, v in ticket.items() if k not in CODE_FIELDS}


class GoldGap(ValueError):
    """The source row has no code-generated gold for a required part."""


def schema(name):
    return json.loads((ROOT / "data" / "schemas" / "round3" / f"{name}.schema.json").read_text(encoding="utf-8"))


def extract_schema(subtask):
    return schema(f"{PACK_OF[LAB_OF[subtask]]}.{subtask}")


def code_schema(subtask, jurisdiction=None):
    if subtask == "complaint":
        return schema("b-code.complaint_" + str(jurisdiction).lower())
    return schema(CODE_SCHEMA[subtask])


def _context(subtask, meta, target, raw_text, state=None):
    """Ingress facts a desk system would hold. Never gold labels or tickets."""
    if subtask == "settlement":
        # The firm's booking and SSI record, regenerated from the joint row's
        # scenario with a byte check (labs/lab03_agents/ingress.py).
        if not state:
            raise GoldGap("settlement: ingress needs the regenerated booking and SSI record (joint rows only)")
        return {"raw_text": raw_text, "expected_pset": state["pset"], "expected_counterparty_bic": state["cpty_bic"],
                "expected_quantity": str(state["qty"]), "market": state["market"]}
    if subtask == "dispute":
        transactions = target["transactions"]
        rules = (meta.get("rules") or {}).get("transactions") or []
        fallback = (meta.get("notice") or {}).get("date", workflows.UNKNOWN)
        notices = ([r.get("notice_date", fallback) for r in rules] if len(rules) == len(transactions)
                   else [fallback] * len(transactions))
        return {"raw_text": raw_text, "locale": meta.get("locale", workflows.UNKNOWN),
                "transaction_notice_dates": notices}
    if subtask == "submission":
        return {"raw_text": raw_text, "loss_years_reported": SUBMISSION_LOSS_YEARS}
    if subtask == "fnol":
        return {"raw_text": raw_text}
    if subtask == "complaint":
        # The firm's complaint log: channel jurisdiction and first-contact date,
        # regenerated with a byte check (labs/lab03_agents/ingress.py, 3C).
        if not state or set(state) != {"dates", "locale"} or not state["dates"]:
            raise GoldGap("complaint: ingress needs the regenerated document dates and locale")
        if state["locale"] != meta.get("locale") or state["locale"] not in ("US", "UK"):
            raise ValueError("complaint: regenerated locale differs from the row metadata")
        return {"raw_text": raw_text, "jurisdiction": state["locale"],
                "received_date": state["dates"][0].isoformat(), "prior_flags": []}
    raise GoldGap(f"{subtask}: round-3 extraction rows carry no linked code gold")


def _codes(subtask, meta, line=None, context=None):
    linked = meta.get("linked_codes") or {}
    if subtask == "complaint":
        # Stand-in only (fallback B): the fields it sets are never scored.
        return {"code": [FALLBACK_B_CODE[context["jurisdiction"]]]}
    if subtask == "settlement":
        if not (line or {}).get("code_target"):
            raise GoldGap("settlement: no linked code gold (joint rows only)")
        return {"code": list(line["code_target"]["code"])}
    if subtask == "dispute":
        return {"code": list(meta["case_codes"]), "transaction_codes": list(meta["transaction_codes"])}
    if subtask == "fnol":
        peril = linked.get("peril")
        return {"code": [peril] if isinstance(peril, str) else list(peril)}
    if subtask == "submission":
        return {"code": list(linked["lob"])}
    raise GoldGap(f"{subtask}: no linked code gold")


def appetite_fields(record, ticket):
    """The submission fields the Lab 3D appetite guideline reads, mapped exactly
    as labs/round3/workflows._claims maps them for the completeness check."""
    flat = workflows.unbox(record)
    computed = ticket["computed_totals"]
    paid = [claim_rules.decimal(row["paid"]) for row in flat["losses"]]
    largest = (f"{max(paid, default=0):.2f}" if all(v is not None for v in paid) else workflows.UNKNOWN)
    return {**flat, "number_of_locations": computed["location_count"],
            "loss_years_reported": str(ticket["loss_years_reported"]),
            "total_insured_value": computed["total_insured_value"],
            "total_paid_losses": computed["total_paid"], "largest_single_loss": largest}


def build_task(row, meta, state=None):
    """One task record from a pack row (messages) and its meta line.
    state: regenerated scenario state (3B joint rows: booking and SSI record)."""
    subtask = meta["subtask"]
    lab = LAB_OF.get(subtask)
    if lab is None:
        raise GoldGap(f"{subtask}: not an intake-desk workflow")
    raw_text = row["messages"][1]["content"]
    target = deepcopy(meta["target"])
    context = _context(subtask, meta.get("meta", {}), target, raw_text, state)
    codes = _codes(subtask, meta.get("meta", {}), meta, context)
    adapt = dict(lab=lab, subtask=subtask, extraction=target, coding=codes, context=context,
                 extract_schema=extract_schema(subtask),
                 code_schema=code_schema(subtask, context.get("jurisdiction")))
    gold = workflows.adapt(**adapt)
    if not gold["extract_valid"] or not gold["code_valid"]:
        raise GoldGap(f"{meta['id']}: gold does not validate against the frozen schemas")
    gold_appetite = None
    if subtask == "submission":
        # Gold advisory from the deterministic reference guideline on gold facts.
        gold_appetite = appetite.reference(appetite_fields(target, gold["ticket"]))
        gold = workflows.adapt(**adapt, appetite_output=gold_appetite)
    fallback = subtask == "complaint"
    return {"case_id": meta["id"], "lab": lab, "subtask": subtask, "bucket": BUCKETS[lab],
            "layout": meta.get("meta", {}).get("layout"),
            "public": {"packet": raw_text, "context": {k: v for k, v in context.items() if k != "raw_text"}},
            "hidden": {"record": target, "codes": codes, "appetite": gold_appetite,
                       "ticket": code_independent(gold["ticket"]) if fallback else gold["ticket"],
                       "abstentions": gold["abstentions"], "code_gold": not fallback,
                       "scoring_rule": FALLBACK_B_RULE if fallback else None}}


def load_split(pack, split, *, subtasks=None, limit=None):
    """Task records (or GoldGap errors) for a round-3 split ('train' or 'val')."""
    base = ROOT / "data" / "packs" / pack / "round3"
    rows = (base / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()
    metas = (base / f"{split}.meta.jsonl").read_text(encoding="utf-8").splitlines()
    if len(rows) != len(metas):
        raise ValueError("Pack rows and meta lines differ in count")
    out = []
    complaint_states = None
    for raw_row, raw_meta in zip(rows, metas):
        if not raw_row.strip():
            continue
        meta = json.loads(raw_meta)
        if subtasks and meta["subtask"] not in subtasks:
            continue
        state = None
        if meta["subtask"] == "complaint":
            if complaint_states is None:
                from . import complaint3c
                complaint_states = complaint3c.states(split)
            state = complaint_states.get(meta["id"])
        try:
            out.append(build_task(json.loads(raw_row), meta, state))
        except GoldGap as gap:
            out.append(gap)
        if limit and len(out) >= limit:
            break
    return out
