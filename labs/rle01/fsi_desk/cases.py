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

Coverage (milestone 1): 3A disputes and 3D FNOL/submissions carry joint code
gold in the round-3 extraction packs. 3B settlement and 3C complaint rows have
no linked codes there, so they are reported as gaps, never guessed.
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


def _context(subtask, meta, target, raw_text):
    """Ingress facts a desk system would hold. Never gold labels or tickets."""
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
    raise GoldGap(f"{subtask}: round-3 extraction rows carry no linked code gold")


def _codes(subtask, meta):
    linked = meta.get("linked_codes") or {}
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


def build_task(row, meta):
    """One task record from a pack row (messages) and its meta line."""
    subtask = meta["subtask"]
    lab = LAB_OF.get(subtask)
    if lab is None:
        raise GoldGap(f"{subtask}: not an intake-desk workflow")
    raw_text = row["messages"][1]["content"]
    target = deepcopy(meta["target"])
    context = _context(subtask, meta.get("meta", {}), target, raw_text)
    codes = _codes(subtask, meta.get("meta", {}))
    adapt = dict(lab=lab, subtask=subtask, extraction=target, coding=codes, context=context,
                 extract_schema=extract_schema(subtask), code_schema=code_schema(subtask))
    gold = workflows.adapt(**adapt)
    if not gold["extract_valid"] or not gold["code_valid"]:
        raise GoldGap(f"{meta['id']}: gold does not validate against the frozen schemas")
    gold_appetite = None
    if subtask == "submission":
        # Gold advisory from the deterministic reference guideline on gold facts.
        gold_appetite = appetite.reference(appetite_fields(target, gold["ticket"]))
        gold = workflows.adapt(**adapt, appetite_output=gold_appetite)
    return {"case_id": meta["id"], "lab": lab, "subtask": subtask, "bucket": BUCKETS[lab],
            "layout": meta.get("meta", {}).get("layout"),
            "public": {"packet": raw_text, "context": {k: v for k, v in context.items() if k != "raw_text"}},
            "hidden": {"record": target, "codes": codes, "appetite": gold_appetite, "ticket": gold["ticket"],
                       "abstentions": gold["abstentions"]}}


def load_split(pack, split, *, subtasks=None, limit=None):
    """Task records (or GoldGap errors) for a round-3 split ('train' or 'val')."""
    base = ROOT / "data" / "packs" / pack / "round3"
    rows = (base / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()
    metas = (base / f"{split}.meta.jsonl").read_text(encoding="utf-8").splitlines()
    if len(rows) != len(metas):
        raise ValueError("Pack rows and meta lines differ in count")
    out = []
    for raw_row, raw_meta in zip(rows, metas):
        if not raw_row.strip():
            continue
        meta = json.loads(raw_meta)
        if subtasks and meta["subtask"] not in subtasks:
            continue
        try:
            out.append(build_task(json.loads(raw_row), meta))
        except GoldGap as gap:
            out.append(gap)
        if limit and len(out) >= limit:
            break
    return out
