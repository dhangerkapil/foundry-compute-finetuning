"""Author script for the a-code sealed-v3 set (100 packets, written blind to the round-3 generator).

Run from the repo root:  .venv\\Scripts\\python.exe data\\packs\\a-code\\sealed-v3\\author.py
It composes hand-written fragments with a fixed seed (common.R), computes gold from the same facts,
validates every target against data/schemas/round3/a-code.<subtask>.schema.json, and writes
src.jsonl, sealed.jsonl, sealed.meta.jsonl and checks.json next to this file. Exact token counts
come from .venv-measure (tiktoken o200k_harmony).
"""
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import jsonschema  # noqa: E402

from common import ROOT, R  # noqa: E402
from dispute_part import plan_disputes, build_dispute  # noqa: E402
from settlement_part import plan_settlement, build_settlement  # noqa: E402
from mcc_part import plan_mcc, build_mcc  # noqa: E402

PACK = "a-code"
SUBS = ["dispute", "settlement_break", "mcc"]
SCHEMAS = {s: json.loads((ROOT / "data" / "schemas" / "round3" / f"{PACK}.{s}.schema.json").read_text(encoding="utf-8")) for s in SUBS}
PROMPTS = {s: (ROOT / "data" / "prompts" / "round3" / f"{PACK}.{s}.system.txt").read_text(encoding="utf-8") for s in SUBS}
DIFFS = ["clean", "noisy", "ambiguous", "missing", "adversarial"]
HDR = re.compile(r"^=== Document (\d+) of (\d+): [^,\n]+, [^,\n]+(?:, [^,\n]+)*, [^\n]+ ===$", re.M)
HDR_ANY = re.compile(r"^=== Document (\d+) of (\d+):", re.M)


def taxonomy_codes():
    out = {}
    for s in SUBS:
        props = SCHEMAS[s]["properties"]
        out[s] = set(props["code"]["items"]["enum"])
    return out


def check_all(items):
    tax = taxonomy_codes()
    res = {"schema_failures": 0, "taxonomy_failures": 0, "header_failures": 0, "duplicate_inputs": 0,
           "pan_like_digit_runs": 0, "bad_phones": 0, "bad_email_domains": 0, "over_12000_tokens": 0}
    details = []
    seen = set()
    for it in items:
        v = jsonschema.Draft202012Validator(SCHEMAS[it["subtask"]])
        errs = list(v.iter_errors(it["target"]))
        if errs:
            res["schema_failures"] += 1
            details.append((it["id"], "schema", errs[0].message[:200]))
        codes = list(it["target"]["code"]) + list(it["target"].get("transaction_codes", []))
        if any(c not in tax[it["subtask"]] for c in codes):
            res["taxonomy_failures"] += 1
            details.append((it["id"], "taxonomy", codes))
        if it["subtask"] == "dispute" and set(it["target"]["code"]) != set(it["target"]["transaction_codes"]):
            res["taxonomy_failures"] += 1
            details.append((it["id"], "code_set", codes))
        hs = HDR_ANY.findall(it["input"])
        n = len(hs)
        if not hs or any(int(b) != n for _, b in hs) or [int(a) for a, _ in hs] != list(range(1, n + 1)) or len(HDR.findall(it["input"])) != n:
            res["header_failures"] += 1
            details.append((it["id"], "header", n))
        if n != it["meta"]["documents"]:
            res["header_failures"] += 1
            details.append((it["id"], "doc_count", n))
        if it["input"] in seen:
            res["duplicate_inputs"] += 1
        seen.add(it["input"])
        if re.search(r"(?<!\d)\d{13,19}(?!\d)", it["input"]):
            res["pan_like_digit_runs"] += 1
            details.append((it["id"], "pan", re.search(r"\d{13,19}", it["input"]).group()))
        for m in re.finditer(r"(?<!\d)555[- ]?(\d{4})", it["input"]):
            if not m.group(1).startswith("01"):
                res["bad_phones"] += 1
        for m in re.finditer(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})", it["input"]):
            if not re.search(r"(^|\.)example\.(com|org|net)$", m.group(1)):
                res["bad_email_domains"] += 1
                details.append((it["id"], "email", m.group(1)))
    return res, details


def tokens(items):
    tok_in = HERE / "_tok_in.json"
    tok_in.write_text(json.dumps([it["input"] for it in items]), encoding="utf-8")
    code = ("import json,sys,tiktoken;e=tiktoken.get_encoding('o200k_harmony');"
            "t=json.load(open(sys.argv[1],encoding='utf-8'));print(json.dumps([len(e.encode(x)) for x in t]))")
    try:
        out = subprocess.run([str(ROOT / ".venv-measure" / "Scripts" / "python.exe"), "-c", code, str(tok_in)],
                             capture_output=True, text=True, check=True)
    finally:
        tok_in.unlink()
    return json.loads(out.stdout)


def main():
    items = []
    for i, p in enumerate(plan_disputes()):
        items.append(build_dispute(i, p))
    # v3.3 changed only dispute wording. Restore the v3.2 post-dispute RNG state so the settlement items stay identical.
    st = json.loads((HERE / "settlement_rng_state.json").read_text(encoding="utf-8"))
    R.setstate((st["version"], tuple(st["internal"]), st["gauss"]))
    for i, p in enumerate(plan_settlement()):
        items.append(build_settlement(i, p))
    # v3.1 changed only the dispute and settlement parts. Restore the v3.0 RNG state so the MCC items stay identical.
    st = json.loads((HERE / "mcc_rng_state.json").read_text(encoding="utf-8"))
    R.setstate((st["version"], tuple(st["internal"]), st["gauss"]))
    for i, s in enumerate(plan_mcc()):
        items.append(build_mcc(i, s))
    for i, it in enumerate(items):
        it["id"] = f"{PACK}-sealed3-{i:04d}"
    res, details = check_all(items)
    toks = tokens(items)
    res["over_12000_tokens"] = sum(t > 12000 for t in toks)
    stats = {}
    for sub in SUBS:
        sel = [(it, t) for it, t in zip(items, toks) if it["subtask"] == sub]
        ts = sorted(t for _, t in sel)
        p90 = ts[max(0, min(len(ts) - 1, round(0.9 * (len(ts) - 1))))]
        st = {"n": len(sel), "tokens_median": statistics.median(ts), "tokens_p90": p90, "tokens_max": max(ts),
              "documents_mean": round(statistics.mean(it["meta"]["documents"] for it, _ in sel), 2),
              "documents_min": min(it["meta"]["documents"] for it, _ in sel),
              "documents_max": max(it["meta"]["documents"] for it, _ in sel),
              "labels_per_case_mean": round(statistics.mean(len(it["target"]["code"]) for it, _ in sel), 2),
              "multi_label_share": round(sum(len(it["target"]["code"]) > 1 for it, _ in sel) / len(sel), 2),
              "novel_layout_share": round(sum(it["meta"]["novel_layout"] for it, _ in sel) / len(sel), 2),
              "superseded_share": round(sum(it["meta"]["superseded"] for it, _ in sel) / len(sel), 2),
              "difficulty": {d: sum(1 for it, _ in sel if it["difficulty"] == d) for d in DIFFS},
              "locale": {l: sum(1 for it, _ in sel if it["meta"]["locale"] == l) for l in ("US", "UK", "EU")},
              "renderer": {}, "distinct_codes": len({c for it, _ in sel for c in it["target"]["code"]})}
        for it, _ in sel:
            st["renderer"][it["renderer"]] = st["renderer"].get(it["renderer"], 0) + 1
        if sub == "dispute":
            tl = [len(it["target"]["transaction_codes"]) for it, _ in sel]
            st["transactions_per_case_mean"] = round(statistics.mean(tl), 2)
            st["transactions_per_case_range"] = [min(tl), max(tl)]
            st["merchant_reply_share"] = round(sum("merchant email" in it["meta"]["channels"] for it, _ in sel) / len(sel), 2)
            st["receipt_or_proof_share"] = round(sum(any(c in ("scan", "attachment") for c in it["meta"]["channels"]) for it, _ in sel) / len(sel), 2)
            st["amount_correction_share"] = round(sum("amount_correction" in it["meta"]["noise"] for it, _ in sel) / len(sel), 2)
        if sub == "settlement_break":
            st["advices_per_case_mean"] = round(statistics.mean(it["meta"]["advices"] for it, _ in sel), 2)
            st["advices_per_case_range"] = [min(it["meta"]["advices"] for it, _ in sel), max(it["meta"]["advices"] for it, _ in sel)]
            st["partial_settlement_share"] = round(sum(it["meta"]["partial_settlement"] for it, _ in sel) / len(sel), 2)
            st["desk_chat_share"] = round(sum(it["meta"]["desk_chat"] for it, _ in sel) / len(sel), 2)
            for k in ("duplicate_advice", "out_of_order", "cancelled_resent_instruction", "forwarded_copy"):
                st[k + "_share"] = round(sum(k in it["meta"]["noise"] for it, _ in sel) / len(sel), 2)
        if sub == "mcc":
            st["mixed_business_share"] = round(sum(it["meta"]["mixed_business"] for it, _ in sel) / len(sel), 2)
            st["unknown_share"] = round(sum(it["target"]["code"] == ["UNKNOWN"] for it, _ in sel) / len(sel), 2)
        stats[sub] = st
    checks = {"items": len(items), "validation": res, "details": [list(map(str, d)) for d in details][:50],
              "token_method": "tiktoken 0.12.0 o200k_harmony (exact), user text only",
              "overall_novel_layout_share": round(sum(it["meta"]["novel_layout"] for it in items) / len(items), 2),
              "per_subtask": stats, "all_items_at_most_12000_tokens": max(toks) <= 12000}
    with open(HERE / "src.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps({"id": it["id"], "subtask": it["subtask"], "renderer": it["renderer"],
                                "difficulty": it["difficulty"], "input": it["input"], "target": it["target"],
                                "meta": it["meta"]}, ensure_ascii=False) + "\n")
    with open(HERE / "sealed.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps({"messages": [{"role": "system", "content": PROMPTS[it["subtask"]]},
                                             {"role": "user", "content": it["input"]},
                                             {"role": "assistant", "content": json.dumps(it["target"], ensure_ascii=False)}]},
                               ensure_ascii=False) + "\n")
    with open(HERE / "sealed.meta.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps({"id": it["id"], "subtask": it["subtask"], "difficulty": it["difficulty"],
                                "renderer": it["renderer"], "target": it["target"], "meta": it["meta"]},
                               ensure_ascii=False) + "\n")
    (HERE / "checks.json").write_text(json.dumps(checks, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(checks, indent=1, ensure_ascii=False)[:5000])


if __name__ == "__main__":
    main()
