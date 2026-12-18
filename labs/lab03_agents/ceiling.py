"""Gold-input straight-through ceiling: how many cases a fully correct rung releases.

Run from the repository root:
    python -m labs.lab03_agents.ceiling --out evidence/v2/hc5/gold-stp-ceiling.json

Reads only the HC-3 optimizer and HC-4 development splits (never sealed sets).
Gold extraction and gold codes go through ``labs.round3.workflows.adapt()``,
so the count is the number of cases a rung with fully correct specialists
releases: it still meets the same rules, flags and abstentions. It bounds
correct releases, not all releases. A wrong extraction can remove an
abstention (for example a missing fact filled in), and a 0.95 release policy
allows some wrong tickets through.

Ingress facts come from ``labs.lab03_agents.ingress``, the same facts the
agents get, so 3A and 3D FNOL counts are exact. 3A has no billing-cycle end
(the generator does not model billing cycles), so Reg Z resolution clocks
stay UNKNOWN and those cases go to a person. 3D submissions are never
straight-through by design (the appetite advisory always asks for a person).
3B is counted by ``joint_ceiling`` on its joint rows (gold.cases, with the
regenerated booking and SSI ingress). 3C (fallback B, Q176) is counted by
the same function on its HC-3 and HC-4 rows, on the code-independent gold
ticket (``gold.FALLBACK_B``).
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from labs.lab03_agents.ingress import ingress
from labs.round3 import workflows

ROOT = Path(__file__).resolve().parents[2]
SPLITS = {"optimizer": "hillclimb/optimizer", "development": "hc4/development"}
CASES = (("b-extract", "3D", "fnol", "b-extract.fnol", "b-code.peril"),
         ("a-extract", "3A", "dispute", "a-extract.dispute", "a-code.dispute"))


def _schema(name):
    return json.loads((ROOT / "data/schemas/round3" / (name + ".schema.json")).read_text(encoding="utf-8"))


def _rows(pack, rel):
    base = ROOT / "data/packs" / pack / rel
    rows = [json.loads(line) for line in base.with_suffix(".jsonl").read_text(encoding="utf-8").splitlines()]
    meta = [json.loads(line) for line in Path(str(base) + ".meta.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(rows) != len(meta):
        raise ValueError(f"{pack}/{rel}: rows and metadata differ in length")
    return zip(rows, meta)


def _inputs(lab, subtask, row, meta):
    raw = next(m["content"] for m in row["messages"] if m["role"] == "user")
    gold = json.loads(next(m["content"] for m in row["messages"] if m["role"] == "assistant"))
    if gold != meta["target"]:
        raise ValueError(meta["id"] + ": assistant target differs from metadata target")
    facts = meta["meta"]
    context = {"raw_text": raw, **ingress(lab, subtask, meta)}
    if subtask == "fnol":
        return gold, {"code": [facts["linked_codes"]["peril"]]}, context
    codes = facts["transaction_codes"]
    return gold, {"code": sorted(set(codes)), "transaction_codes": codes}, context


def ceiling():
    result = {}
    for pack, lab, subtask, extract, code in CASES:
        schemas = {"extract_schema": _schema(extract), "code_schema": _schema(code)}
        for split, rel in SPLITS.items():
            n = released = 0
            blocks = Counter()
            for row, meta in _rows(pack, rel):
                if meta["subtask"] != subtask:
                    continue
                gold, coding, context = _inputs(lab, subtask, row, meta)
                out = workflows.adapt(lab=lab, subtask=subtask, extraction=gold, coding=coding,
                                      context=context, **schemas)
                n += 1
                released += out["ticket"]["stp"]
                if not out["ticket"]["stp"]:
                    blocks.update({"flag:" + f for f in out["ticket"]["flags"]})
                    blocks.update({"abstain:" + a.split(":")[-1] for a in set(out["abstentions"])})
            result[f"{lab} {subtask} {split}"] = {
                "cases": n, "gold_straight_through": released, "rate": round(released / n, 3) if n else None,
                "cases_blocked_by": dict(sorted(blocks.items(), key=lambda kv: (-kv[1], kv[0])))}
    return {"what": "Gold-input (correct straight-through) ceiling: cases whose gold extraction and gold codes "
                    "give a straight-through ticket through labs.round3.workflows.adapt(). It bounds correct "
                    "releases only: a wrong extraction can remove an abstention, and a 0.95 policy allows "
                    "some wrong releases",
            "exact": ["3D fnol", "3A dispute"],
            "ingress": {"3A dispute": "locale and per-transaction notice dates from the generator's rules "
                                      "metadata; no billing-cycle end (not modelled), so Reg Z resolution "
                                      "clocks stay UNKNOWN", "3D fnol": "none"},
            "by_design": {"3D submission": "never straight-through; the appetite advisory sends every "
                                           "submission to a person"},
            "not_counted": {"3B settlement": "joint rows not emitted yet", "3C complaint": "joint rows not emitted yet"},
            "splits": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(ceiling(), indent=1) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()


def joint_ceiling(lab: str = "3B") -> dict:
    """The same ceiling for the joint rows (3B) or the fallback-B rows (3C), from ``gold.cases``.

    adapt() runs on gold with regenerated ingress. 3C has no business gold ticket, so its scored,
    code-independent ticket is counted.

    Judgeability is decided here, before any model sees the rows: a four-fold calibration pool holds about
    four fifths of the development ceiling, and the release policy needs at least ``score.MIN_CASES``
    distinct eligible cases in it.
    """
    from labs.lab03_agents import gold, score
    splits = {}
    for split in ("optimizer", "development"):
        cases = gold.cases(lab, split)
        blocks = Counter()
        tickets = [case["ticket_gold"] or case["ticket_scored"] for case in cases]
        for case, ticket in zip(cases, tickets):
            if not ticket["stp"]:
                blocks.update({"flag:" + f for f in ticket["flags"]})
                blocks.update({"abstain:" + a.split(":")[-1] for a in set(case["gold_abstentions"])})
        released = sum(bool(ticket["stp"]) for ticket in tickets)
        splits[split] = {"cases": len(cases), "gold_straight_through": released,
                         "rate": round(released / len(cases), 3) if cases else None,
                         "cases_blocked_by": dict(sorted(blocks.items(), key=lambda kv: (-kv[1], kv[0])))}
        if lab == "3B":
            splits[split]["gold_differences"] = sum(bool(t["differences"]) for t in tickets)
    pool = splits["development"]["gold_straight_through"] * (score.FOLDS - 1) / score.FOLDS
    what = ("Gold-input straight-through ceiling on the joint rows, decided before any model sees them" if lab == "3B"
            else "Gold-input straight-through ceiling on the HC-3 optimizer and HC-4 development rows, on the "
            "code-independent gold ticket (fallback B, Q176), decided before any model sees them")
    return {"lab": lab, "what": what, "splits": splits, "four_fold_pool_ceiling": round(pool, 1), "floor_cases": score.MIN_CASES,
            "release_policy_judgeable": pool >= score.MIN_CASES}
