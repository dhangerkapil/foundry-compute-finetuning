"""Offline scoring for round-3 packets (generator 1.0, docs/ROUND3-SPEC.md).

Pure functions: no cloud calls and no item loading. A caller passes one parsed
prediction and its gold target. Lists are compared as multisets, because the
facts a list carries (transactions, status lines, issues, rows, conflicts) do
not depend on the order the model writes them in; each item still has to match
in full to count as a matching row.

Metrics per item:
- record_exact: the whole target matches (lists as multisets);
- field_f1 / field_precision / field_recall: over (path, leaf) pairs, list
  indices removed, so a nested value counts once wherever it sits;
- value_f1: the same, ignoring source_document leaves (extraction without grounding);
- rows_f1[<key>]: per top-level list, whole items matched as a multiset
  (transactions, status timeline, issues, locations, losses, owners, consistency);
- code packs: code_set_f1, code_exact (same set) and primary_accuracy (first code).
"""
from __future__ import annotations

import json
from collections import Counter


def canon(value):
    """Canonical form: dict keys sorted, lists sorted by their canonical JSON."""
    if isinstance(value, dict):
        return {k: canon(value[k]) for k in sorted(value)}
    if isinstance(value, list):
        items = [canon(v) for v in value]
        return sorted(items, key=lambda v: json.dumps(v, sort_keys=True, ensure_ascii=False))
    if isinstance(value, str):
        return value.strip()
    return value


def leaves(value, path="$"):
    if isinstance(value, dict):
        for k in sorted(value):
            yield from leaves(value[k], f"{path}.{k}")
    elif isinstance(value, list):
        for v in value:
            yield from leaves(v, f"{path}[]")
    else:
        yield path, json.dumps(canon(value), ensure_ascii=False)


def _f1(pred: Counter, gold: Counter) -> tuple[float, float, float]:
    hit = sum((pred & gold).values())
    p = hit / sum(pred.values()) if pred else (1.0 if not gold else 0.0)
    r = hit / sum(gold.values()) if gold else (1.0 if not pred else 0.0)
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def score_item(pred, gold: dict) -> dict:
    """Scores for one item. `pred` is the parsed model output, or None when the
    output was empty or not a JSON object (every metric is then 0)."""
    out: dict = {}
    if not isinstance(pred, dict):
        pred = {}
        out["parsed"] = False
    else:
        out["parsed"] = True
    out["record_exact"] = float(canon(pred) == canon(gold))
    pl, gl = Counter(leaves(pred)), Counter(leaves(gold))
    out["field_precision"], out["field_recall"], out["field_f1"] = _f1(pl, gl)
    strip = lambda c: Counter({k: n for k, n in c.items() if not k[0].endswith(".source_document")})
    out["value_f1"] = _f1(strip(pl), strip(gl))[2]
    rows = {}
    for key, gv in gold.items():
        if isinstance(gv, list) and key != "code":
            pv = pred.get(key)
            if not out["parsed"] or not isinstance(pv, list):
                # Invalid output, or the list is missing or not a list: no
                # credit, even when the gold list is empty. Only an explicitly
                # written empty list earns the empty-list match.
                rows[key] = 0.0
                continue
            enc = lambda xs: Counter(json.dumps(canon(x), sort_keys=True, ensure_ascii=False) for x in xs)
            rows[key] = _f1(enc(pv), enc(gv))[2]
    if rows:
        out["rows_f1"] = rows
    if "code" in gold:
        gc = gold["code"] if isinstance(gold["code"], list) else [gold["code"]]
        pc = pred.get("code", [])
        pc = pc if isinstance(pc, list) else [pc]
        out["code_set_f1"] = _f1(Counter(set(map(str, pc))), Counter(set(map(str, gc))))[2]
        out["code_exact"] = float(set(map(str, pc)) == set(map(str, gc)))
        out["primary_accuracy"] = float(bool(pc) and bool(gc) and str(pc[0]) == str(gc[0]))
        out["multi_label"] = len(gc) > 1
    return out


def aggregate(scores: list[dict]) -> dict:
    """Means of every numeric metric, and per-list row F1 means."""
    if not scores:
        return {"n": 0}
    out = {"n": len(scores), "parsed_share": sum(s["parsed"] for s in scores) / len(scores)}
    for key in ("record_exact", "field_f1", "field_precision", "field_recall", "value_f1",
                "code_set_f1", "code_exact", "primary_accuracy"):
        vals = [s[key] for s in scores if key in s]
        if vals:
            out[key] = round(sum(vals) / len(vals), 4)
    rows: dict[str, list[float]] = {}
    for s in scores:
        for k, v in s.get("rows_f1", {}).items():
            rows.setdefault(k, []).append(v)
    if rows:
        out["rows_f1"] = {k: round(sum(v) / len(v), 4) for k, v in sorted(rows.items())}
    return out
