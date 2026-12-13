"""Measure input and output complexity of the workshop data packs (task T80).

Reads the round-1 train, val and test splits, the 20-item realistic stand-ins,
the round-2 train and validation splits, the sealed-v2 sets, and the round-3
train, validation and sealed-v3 sets when present, and writes aggregate
statistics only. No item text, id or gold value is ever written, so sealed items
are never exposed. It also collects the headline primary-metric scores from the
committed evidence scorecards.

Usage (repository root). Exact token counts need `tiktoken`, which has no
wheel for the repository's Python 3.14 on Windows ARM64, so use a separate
Python 3.12 x64 environment pinned in setup/requirements-measure.txt:
    py -V:3.12-64 -m venv .venv-measure
    .venv-measure/Scripts/python.exe -m pip install -r setup/requirements-measure.txt
    .venv-measure/Scripts/python.exe scripts/measure_complexity.py

Writes evidence/complexity/stats.json and evidence/complexity/stats.md.

Token counts: when `tiktoken` is importable, the o200k_harmony encoding (the
gpt-oss tokenizer) is used, else o200k_base. Without tiktoken the script falls
back to a rough approximation and says so in the output; approximate counts
are not comparable with the committed exact counts (errors above 20% on some
subtasks). The method used is recorded in stats.json.

Documents per case is measured from the text: the number of `=== <title> ===`
section headers (the multi-document bundle format, and the round-3 packet
format), or 1 when an item has none. Tables per case counts table rule lines
(`---+---`) and table rows counts the lines under them.
"""

from __future__ import annotations

import ast
import json
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ["a-extract", "a-code", "b-extract", "b-code"]
OUT_DIR = ROOT / "evidence" / "complexity"

try:  # pragma: no cover - depends on the local environment
    import tiktoken

    try:
        _ENC = tiktoken.get_encoding("o200k_harmony")
        TOKEN_METHOD = "tiktoken o200k_harmony"
    except Exception:
        _ENC = tiktoken.get_encoding("o200k_base")
        TOKEN_METHOD = "tiktoken o200k_base"

    def count_tokens(text: str) -> int:
        return len(_ENC.encode(text))

except ImportError:
    _PIECE = re.compile(r"[A-Za-z]+|\d+|[^\sA-Za-z\d]+|\s+")

    def count_tokens(text: str) -> int:
        n = 0
        for piece in _PIECE.findall(text):
            if piece.isspace():
                n += piece.count("\n") > 1
                continue
            if piece.isdigit():
                n += -(-len(piece) // 3)
            elif piece.isalpha():
                n += -(-len(piece) // 6)
            else:
                n += -(-len(piece) // 2)
        return n

    TOKEN_METHOD = "approximation (tiktoken not installed)"


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def leaves(value, depth=1):
    """Yield (leaf_value, depth) for every scalar inside a gold target."""
    if isinstance(value, dict):
        for v in value.values():
            yield from leaves(v, depth + 1)
    elif isinstance(value, list):
        for v in value:
            yield from leaves(v, depth + 1)
    else:
        yield value, depth


PROVENANCE_KEYS = {"source_document", "consistency"}


def value_leaves(value, depth=1):
    """Like leaves(), but only business values: skips `source_document` and the `consistency` block.

    This is the denominator for `unknown_value_share`: a wrapped field
    {"value": "UNKNOWN", "source_document": null} counts as one UNKNOWN value out of one.
    """
    if isinstance(value, dict):
        for k, v in value.items():
            if k not in PROVENANCE_KEYS:
                yield from value_leaves(v, depth + 1)
    elif isinstance(value, list):
        for v in value:
            yield from value_leaves(v, depth + 1)
    else:
        yield value, depth


def pct(values, q):
    if not values:
        return None
    values = sorted(values)
    k = max(0, min(len(values) - 1, round(q * (len(values) - 1))))
    return values[k]


def label_space(pack: str, subtask: str) -> int | None:
    full = ROOT / "data" / "packs" / pack / "label_subsets" / subtask / "full.json"
    if full.exists():
        return len(json.loads(full.read_text(encoding="utf-8"))["codes"])
    return None


SECTION = re.compile(r"^=== .+ ===$", re.M)
TABLE_RULE = re.compile(r"^-+(?:-\+-+)+$")


def documents(text: str) -> int:
    return len(SECTION.findall(text)) or 1


def tables(text: str) -> tuple[int, int]:
    """(tables, data rows) in fixed-width tables rendered with a `-+-` rule line."""
    n_tables = n_rows = 0
    in_table = False
    for line in text.splitlines():
        if TABLE_RULE.match(line.strip()):
            n_tables += 1
            in_table = True
        elif in_table and " | " in line:
            n_rows += 1
        else:
            in_table = False
    return n_tables, n_rows


def codes_of(target) -> list | None:
    if isinstance(target, dict) and "code" in target:
        c = target["code"]
        return list(c) if isinstance(c, list) else [c]
    return None


def user_text(chat: dict) -> str:
    return next(m["content"] for m in chat["messages"] if m["role"] == "user")


def summarise(chat_rows: list[dict], meta_rows: list[dict], pack: str) -> dict:
    by_sub: dict[str, dict] = {}
    for chat, meta in zip(chat_rows, meta_rows):
        sub = meta.get("subtask", "all")
        target = meta.get("target")
        if target is None:
            target = json.loads(chat["messages"][-1]["content"])
        b = by_sub.setdefault(sub, {"tokens": [], "fields": [], "depth": [], "unknown_leaf": 0,
                                    "leaf": 0, "any_unknown": 0, "arrays": [], "labels": set(),
                                    "renderers": set(), "n": 0, "docs": [], "tables": [],
                                    "rows": [], "labels_per_case": [], "target_rows": [],
                                    "unknown_value": 0, "value": 0, "consistency_rows": []})
        b["n"] += 1
        text = user_text(chat)
        b["tokens"].append(count_tokens(text))
        b["docs"].append(documents(text))
        nt, nr = tables(text)
        b["tables"].append(nt)
        b["rows"].append(nr)
        b["renderers"].add(meta.get("renderer"))
        lv = list(leaves(target))
        b["fields"].append(len(lv))
        b["depth"].append(max(d for _, d in lv) if lv else 0)
        unk = sum(1 for v, _ in lv if v == "UNKNOWN")
        b["unknown_leaf"] += unk
        b["leaf"] += len(lv)
        b["any_unknown"] += unk > 0
        vl = list(value_leaves(target))
        b["unknown_value"] += sum(1 for v, _ in vl if v == "UNKNOWN")
        b["value"] += len(vl)
        rows_in_target = 0
        if isinstance(target, dict) and isinstance(target.get("consistency"), list):
            b["consistency_rows"].append(len(target["consistency"]))
        for k, v in target.items() if isinstance(target, dict) else []:
            if k in PROVENANCE_KEYS:
                continue
            if isinstance(v, list):
                b["arrays"].append(len(v))
                rows_in_target += sum(isinstance(x, (dict, list)) for x in v)
        b["target_rows"].append(rows_in_target)
        codes = codes_of(target)
        if codes is not None:
            b["labels"].update(codes)
            b["labels_per_case"].append(len(codes))
    out = {}
    for sub, b in sorted(by_sub.items()):
        arrays = b["arrays"]
        out[sub] = {
            "n": b["n"],
            "tokens_median": statistics.median(b["tokens"]),
            "tokens_p90": pct(b["tokens"], 0.9),
            "tokens_max": max(b["tokens"]),
            "documents_per_case_mean": round(statistics.mean(b["docs"]), 2),
            "documents_per_case_max": max(b["docs"]),
            "multi_document_share": round(sum(d > 1 for d in b["docs"]) / b["n"], 4),
            "tables_per_case_mean": round(statistics.mean(b["tables"]), 2),
            "table_rows_median": statistics.median(b["rows"]),
            "table_rows_max": max(b["rows"]),
            "renderers": len(b["renderers"]),
            "leaf_fields_mean": round(statistics.mean(b["fields"]), 2),
            "leaf_fields_max": max(b["fields"]),
            "max_nesting_depth": max(b["depth"]),
            # Structural: every scalar leaf, including source_document and consistency metadata.
            "unknown_leaf_share": round(b["unknown_leaf"] / b["leaf"], 4) if b["leaf"] else None,
            # Comparable to the spec's "UNKNOWN share of fields": business values only.
            "unknown_value_share": round(b["unknown_value"] / b["value"], 4) if b["value"] else None,
            "value_fields_mean": round(b["value"] / b["n"], 2),
            "records_with_unknown_share": round(b["any_unknown"] / b["n"], 4),
            "array_items_mean": round(statistics.mean(arrays), 2) if arrays else None,
            "target_rows_median": statistics.median(b["target_rows"]) if b["target_rows"] else None,
            "target_rows_max": max(b["target_rows"]) if b["target_rows"] else None,
            "consistency_rows_mean": (round(statistics.mean(b["consistency_rows"]), 2)
                                      if b["consistency_rows"] else None),
            "multi_item_array_share": round(sum(a > 1 for a in arrays) / len(arrays), 4) if arrays else None,
            "distinct_gold_labels": len(b["labels"]) or None,
            "label_space": label_space(pack, sub) if pack.endswith("code") else None,
            "labels_per_case_mean": round(statistics.mean(b["labels_per_case"]), 2) if b["labels_per_case"] else None,
            "multi_label_share": (round(sum(k > 1 for k in b["labels_per_case"]) / len(b["labels_per_case"]), 4)
                                  if b["labels_per_case"] else None),
        }
    return out


def measure_packs() -> dict:
    result = {}
    for pack in PACKS:
        base = ROOT / "data" / "packs" / pack
        splits = {
            "train": (base / "train.jsonl", base / "train.meta.jsonl"),
            "val": (base / "val.jsonl", base / "val.meta.jsonl"),
            "test": (base / "test.jsonl", base / "test.meta.jsonl"),
            "realistic": (base / "realistic.jsonl", base / "realistic.meta.jsonl"),
            "round2_train": (base / "round2" / "train.jsonl", base / "round2" / "train.meta.jsonl"),
            "round2_val": (base / "round2" / "val.jsonl", base / "round2" / "val.meta.jsonl"),
            "sealed_v2": (base / "sealed-v2" / "sealed.jsonl", base / "sealed-v2" / "sealed.meta.jsonl"),
            "round3_train": (base / "round3" / "train.jsonl", base / "round3" / "train.meta.jsonl"),
            "round3_val": (base / "round3" / "val.jsonl", base / "round3" / "val.meta.jsonl"),
            "sealed_v3": (base / "sealed-v3" / "sealed.jsonl", base / "sealed-v3" / "sealed.meta.jsonl"),
        }
        result[pack] = {}
        for split, (chat, meta) in splits.items():
            if chat.exists() and meta.exists():
                result[pack][split] = summarise(read_jsonl(chat), read_jsonl(meta), pack)
    return result


def measure_lab00() -> dict:
    out = {}
    labels = json.loads((ROOT / "data" / "lab00" / "labels.json").read_text(encoding="utf-8"))
    for split in ["train", "validation", "test"]:
        rows = read_jsonl(ROOT / "data" / "lab00" / f"{split}.jsonl")
        texts = [r["input"] if "input" in r else user_text(r) for r in rows]
        toks = [count_tokens(t) for t in texts]
        golds = [r["gold"] if "gold" in r else r["messages"][-1]["content"] for r in rows]
        multi = [isinstance(g, list) and len(g) > 1 for g in golds]
        out[split] = {"n": len(rows), "tokens_median": statistics.median(toks), "tokens_p90": pct(toks, 0.9),
                      "tokens_max": max(toks), "documents_per_case_max": max(documents(t) for t in texts),
                      "label_space": len(labels), "multi_label_share": round(sum(multi) / len(rows), 4)}
    return out


def measure_lab04() -> dict:
    out = {}
    base = ROOT / "data" / "packs" / "mai-code-repair"
    for split in ["train", "validation", "test"]:
        rows = read_jsonl(base / f"{split}.jsonl")
        for cohort in sorted({r.get("cohort", "all") for r in rows}):
            sel = [r for r in rows if r.get("cohort", "all") == cohort]
            loc = [len([ln for ln in r["buggy_code"].splitlines() if ln.strip()]) for r in sel]
            toks = [count_tokens(user_text(r)) for r in sel]
            tests = [len(r["hidden_tests"]) for r in sel]
            funcs = [sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                         for n in ast.walk(ast.parse(r["buggy_code"]))) for r in sel]
            files = [1 if isinstance(r["buggy_code"], str) else len(r["buggy_code"]) for r in sel]
            edits = [1 if isinstance(r["seeded_edit"], dict) else len(r["seeded_edit"]) for r in sel]
            out[f"{split}/{cohort}"] = {
                "n": len(sel), "lines_median": statistics.median(loc), "lines_max": max(loc),
                "prompt_tokens_median": statistics.median(toks), "prompt_tokens_max": max(toks),
                "hidden_tests_median": statistics.median(tests), "functions_per_task_max": max(funcs),
                "functions_per_task_median": statistics.median(funcs),
                "files_per_task_max": max(files), "seeded_edits_per_task_max": max(edits),
            }
    return out


ROW = re.compile(r"^\|\s*(base|tuned|oss120b|frontier)\s*\|\s*(test|realistic)\s*\|\s*(\d+)\s*\|")


def lab12_scores(path: Path, metric_cols: list[str]) -> dict:
    header = None
    scores: dict = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("| Model | Split | n |") and header is None:
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            continue
        m = ROW.match(line)
        if header and m and m.group(2) not in scores.get(m.group(1), {}):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            row = dict(zip(header, cells))
            if all(c in row for c in metric_cols):
                scores.setdefault(m.group(1), {})[m.group(2)] = {c: float(row[c]) for c in metric_cols}
    return scores


def lab3_scores(lab: str) -> dict:
    out = {}
    for run in ["base", "tuned", "provisional-oss120b"]:
        path = ROOT / "evidence" / lab / run / "scorecard.md"
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        hdr = re.search(r"\| Measure \| ([^|]+?) \| ([^|]+?) \|", text)
        m = re.search(r"\| (Ticket correct \(end to end\)|ticket_correct) \| ([\d.]+)(%?) \| ([\d.]+)%? \|", text)
        if m and hdr:
            scale = 100 if m.group(3) else 1
            cols = [hdr.group(1).strip().lower(), hdr.group(2).strip().lower()]
            out[run] = {cols[0]: round(float(m.group(2)) / scale, 4), cols[1]: round(float(m.group(4)) / scale, 4),
                        "metric": "ticket correct (end to end, exact reference agreement)"}
    return out


def collect_scores() -> dict:
    ev = ROOT / "evidence"
    scores = {
        "lab01_trackA": lab12_scores(ev / "lab01" / "trackA" / "scorecard.md", ["field_f1", "record_exact_match"]),
        "lab01_trackB": lab12_scores(ev / "lab01" / "trackB" / "scorecard.md", ["field_f1", "record_exact_match"]),
        "lab02_trackA": lab12_scores(ev / "lab02" / "trackA" / "scorecard.md", ["accuracy", "macro_f1"]),
        "lab02_trackB": lab12_scores(ev / "lab02" / "trackB" / "scorecard.md", ["accuracy", "macro_f1"]),
    }
    for lab in ["lab03a", "lab03b", "lab03c", "lab03d"]:
        scores[lab] = lab3_scores(lab)
    lab00 = (ev / "lab00" / "scorecard.md").read_text(encoding="utf-8")
    hdr = re.search(r"^\| Metric \| (.+?) \| Tuned minus", lab00, re.M)
    m = re.search(r"^\| accuracy \| (.+?) \| -?[\d.]+ \[", lab00, re.M)
    if hdr and m:
        roles = [c.strip() for c in hdr.group(1).split("|")]
        vals = dict(zip(roles, (float(v) for v in m.group(1).split("|"))))
        models = dict(re.findall(r"^\| (\w+) \| [^|]+ \| ([^|]+?) \| [^|]+ \|$", lab00, re.M))
        scores["lab00"] = {role: {"test": {"accuracy": v}, "model": models.get(role)} for role, v in vals.items()}
    lab04 = (ev / "lab04" / "scorecard.md").read_text(encoding="utf-8")
    first = re.search(r"First validation reward \| ([\d.]+)", lab04)
    tuned = re.search(r"Final tuned model \(after\) \| (\d+) \| (\d+)/(\d+)", lab04)
    front = re.search(r"Frontier reference \(different model\) \| (\d+) \| (\d+)/(\d+)", lab04)
    scores["lab04"] = {
        "base": {"test": {"pass_at_1": None},
                 "note": "no deployed untuned score; service step-0 validation reward "
                         + (first.group(1) if first else "n/a") + " (mean reward, not pass@1)"},
        "tuned": {"test": {"pass_at_1": int(tuned.group(2)) / int(tuned.group(3))}} if tuned else {},
        "frontier": {"test": {"pass_at_1": int(front.group(2)) / int(front.group(3))}} if front else {},
    }
    return scores


def fmt(v):
    if v is None:
        return "n/a"
    if isinstance(v, float):
        return f"{v:.1f}" if v > 1 else f"{v:.3f}"
    return str(v)


def to_markdown(stats: dict) -> str:
    lines = ["# Complexity statistics (generated)", "",
             f"Generated by `scripts/measure_complexity.py`. Token method: {stats['token_method']}.",
             "Aggregates only. No item text, id or gold value is reported, so sealed-v2 and sealed-v3 items stay sealed.",
             "Target rows counts the objects inside top-level lists of the gold target (transactions, status lines, issues, location and loss rows). The `consistency` list is counted separately (Consistency rows mean).",
             "UNKNOWN leaf share counts every scalar leaf, including `source_document` and `consistency` metadata. UNKNOWN value share counts business values only (it skips `source_document` and the `consistency` block) and is the figure to compare with the spec's UNKNOWN share of fields.",
             "Documents per case counts `=== <title> ===` section headers in the input (1 when there are none).",
             "Tables and table rows count fixed-width tables (a `-+-` rule line) and the data rows under them.", "",
             "## Packs", "",
             "| Pack | Split | Subtask | n | Tokens median | p90 | max | Docs mean | Docs max | Multi-doc share | Tables mean | Table rows median | max | Renderers | Leaf fields mean | max | Depth | UNKNOWN leaf share | UNKNOWN value share | Records with UNKNOWN | Array items mean | Target rows median | max | Consistency rows mean | Multi-item arrays | Distinct labels | Label space | Labels per case | Multi-label share |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for pack, splits in stats["packs"].items():
        for split, subs in splits.items():
            for sub, s in subs.items():
                lines.append("| " + " | ".join(fmt(x) for x in [
                    pack, split, sub, s["n"], s["tokens_median"], s["tokens_p90"], s["tokens_max"],
                    s["documents_per_case_mean"], s["documents_per_case_max"], s["multi_document_share"],
                    s["tables_per_case_mean"], s["table_rows_median"], s["table_rows_max"], s["renderers"], s["leaf_fields_mean"], s["leaf_fields_max"],
                    s["max_nesting_depth"], s["unknown_leaf_share"], s["unknown_value_share"], s["records_with_unknown_share"],
                    s["array_items_mean"], s["target_rows_median"], s["target_rows_max"], s["consistency_rows_mean"], s["multi_item_array_share"], s["distinct_gold_labels"],
                    s["label_space"], s["labels_per_case_mean"], s["multi_label_share"]]) + " |")
    lines += ["", "## Lab 0 (Banking77 intents)", "", "| Split | n | Tokens median | p90 | max | Docs max | Labels | Multi-label share |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for split, s in stats["lab00"].items():
        lines.append(f"| {split} | {s['n']} | {fmt(s['tokens_median'])} | {s['tokens_p90']} | {s['tokens_max']} | {s['documents_per_case_max']} | {s['label_space']} | {s['multi_label_share']} |")
    lines += ["", "## Lab 4 (code repair)", "",
              "| Split/cohort | n | Non-blank lines median | max | Prompt tokens median | max | Hidden tests median | Functions median | max | Files max | Seeded edits max |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, s in stats["lab04"].items():
        lines.append(f"| {key} | {s['n']} | {fmt(s['lines_median'])} | {s['lines_max']} | {fmt(s['prompt_tokens_median'])} | {s['prompt_tokens_max']} | {fmt(s['hidden_tests_median'])} | {fmt(s['functions_per_task_median'])} | {s['functions_per_task_max']} | {s['files_per_task_max']} | {s['seeded_edits_per_task_max']} |")
    lines += ["", "## Primary-metric scores (from committed scorecards)", "", "```json",
              json.dumps(stats["scores"], indent=1), "```", ""]
    return "\n".join(lines)


def main() -> None:
    stats = {"token_method": TOKEN_METHOD, "packs": measure_packs(), "lab00": measure_lab00(),
             "lab04": measure_lab04(), "scores": collect_scores()}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "stats.json").write_text(json.dumps(stats, indent=1, sort_keys=True), encoding="utf-8")
    (OUT_DIR / "stats.md").write_text(to_markdown(stats), encoding="utf-8")
    print(f"wrote {OUT_DIR / 'stats.json'} and stats.md ({TOKEN_METHOD})")


if __name__ == "__main__":
    main()
