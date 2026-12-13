"""v3.1 scans (aggregates only) and checks.json composition. Run from the repo root with .venv."""
import json
import re
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
src = [json.loads(x) for x in (HERE / "src.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
HDR = re.compile(r"^=== Document (\d+) of \d+: .*===$", re.M)


def docs(text):
    parts = HDR.split(text)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}


def norm(x):
    return re.sub(r"[^0-9a-z]", "", x.lower())


SERVICE = ["call back", "on hold", "nobody", "no one", "never answered", "minutes just to", "promised", "still waiting", "dismissive",
           "different answer", "closed the conversation", "read the notes", "generic letter"]
AUTO_WORDS = ["car", "vehicle", "garage", "windscreen", "windshield", "bumper", "plate", "mileage", "bodyshop", "hire car"]
PROP_WORDS = ["dehumidifier", "ceiling", "plaster", "loft", "basement", "tiles", "flooring", "patio", "drying", "roof"]
bad = Counter()
for s in src:
    t, d = s["target"], docs(s["input"])
    # F455 class: every non-UNKNOWN wrapped value (numbers/strings) appears in its cited document.
    for k, v in t.items():
        if isinstance(v, dict) and "value" in v and v["value"] != "UNKNOWN" and v["source_document"]:
            val, body = v["value"], d[v["source_document"]]
            if k in ("injuries", "loan_purpose", "desired_outcome", "date_of_loss", "effective_date", "note_date", "time_of_loss"):
                continue
            if k in ("estimated_amount", "requested_limit", "loan_amount_requested"):
                ok = norm(val.split(".")[0]) in norm(body) or norm(f"{float(val):,.0f}") in norm(body)
            else:
                ok = norm(val) in norm(body)
            if not ok:
                bad[f"F455_{s['subtask']}_{k}"] += 1
    if s["subtask"] == "complaint":
        for it in t["issues"]:
            if it["evidence_quote"] not in d[it["source_document"]]:
                bad["complaint_quote_missing"] += 1
        codes = {i["issue"] for i in t["issues"]}
        cust = " ".join(b for b in d.values()).lower().replace("offered call back", "").replace("nobody else has access", "")
        quotes = " ".join(i["evidence_quote"].lower() for i in t["issues"])
        for ph in SERVICE:
            if ph in cust and ph not in quotes and "poor_service" not in codes:
                # only phrases outside the gold issue sentences count
                bad[f"F456_service_phrase:{ph}"] += 1
    if s["subtask"] == "fnol":
        lob = "auto" if any(w in t["loss_description"]["value"] for w in ["rear-ended", "deer", "side-swiped", "windscreen", "windshield", "stolen", "bollard", "cyclist", "hail"]) else "property"
        text = s["input"].lower()
        other = PROP_WORDS if lob == "auto" else AUTO_WORDS
        for w in other:
            if re.search(r"\b" + re.escape(w) + r"\b", text) and w not in t["loss_description"]["value"] and not (w == "roof" and "hood and roof" in text or w == "roof" and "bonnet and roof" in text):
                bad[f"F458_fnol_{lob}_has:{w}"] += 1
print(json.dumps({"items": len(src), "scan_failures": dict(bad)}, indent=1))

# composition for checks.json
measure = ROOT / ".venv-measure" / "Scripts" / "python.exe"
code = "import sys,json,tiktoken;e=tiktoken.get_encoding('o200k_harmony');print(json.dumps([len(e.encode(t)) for t in json.load(sys.stdin)]))"
toks = json.loads(subprocess.run([str(measure), "-c", code], input=json.dumps([s["input"] for s in src]), capture_output=True,
                                 text=True, encoding="utf-8", check=True).stdout)


def leaves(x):
    if isinstance(x, dict):
        return sum((leaves(v) for v in x.values()), [])
    if isinstance(x, list):
        return sum((leaves(v) for v in x), [])
    return [x]


per = {}
for s, tk in zip(src, toks):
    p = per.setdefault(s["subtask"], {"tok": [], "docs": [], "unk": [0, 0], "novel": 0, "sup": 0, "diff": Counter(), "loc": Counter(),
                                      "ren": Counter(), "noise": Counter(), "lists": {}})
    p["tok"].append(tk)
    p["docs"].append(s["meta"]["documents"])
    lv = [v for v in leaves(s["target"]) if isinstance(v, str)]
    p["unk"][0] += sum(v == "UNKNOWN" for v in lv)
    p["unk"][1] += len(lv)
    p["novel"] += s["meta"]["novel_layout"]
    p["sup"] += s["meta"]["superseded"]
    p["diff"][s["difficulty"]] += 1
    p["loc"][s["meta"]["locale"]] += 1
    p["ren"][s["renderer"]] += 1
    p["noise"].update(s["meta"]["noise"])
    for k, v in s["target"].items():
        if isinstance(v, list):
            p["lists"].setdefault(k, []).append(len(v))
out = {"items": len(src), "version": "3.1", "validation": {"checked_by": "scripts/check_sealed_v3.py"},
       "token_method": "tiktoken 0.12.0 o200k_harmony (exact), user text only",
       "overall_novel_layout_share": round(sum(s["meta"]["novel_layout"] for s in src) / len(src), 2), "per_subtask": {}}
for sub, p in per.items():
    v = sorted(p["tok"])
    n = len(v)
    out["per_subtask"][sub] = {
        "n": n, "tokens_median": statistics.median(v), "tokens_p90": v[int(0.9 * (n - 1))], "tokens_max": v[-1],
        "documents_mean": round(statistics.mean(p["docs"]), 2), "documents_min": min(p["docs"]), "documents_max": max(p["docs"]),
        "unknown_share_of_leaves": round(p["unk"][0] / p["unk"][1], 3), "novel_layout_share": round(p["novel"] / n, 2),
        "superseded_share": round(p["sup"] / n, 2), "difficulty": dict(p["diff"]), "locale": dict(p["loc"]), "renderer": dict(p["ren"]),
        "noise": dict(p["noise"]),
        "list_lengths_min_mean_max": {k: [min(x), round(statistics.mean(x), 2), max(x)] for k, x in p["lists"].items()}}
chk = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_sealed_v3.py"), "b-extract"], capture_output=True, text=True, cwd=ROOT)
r = json.loads(chk.stdout.strip().splitlines()[-1])
out["validation"].update({k: v for k, v in r["failures"].items()})
out["all_items_at_most_12000_tokens"] = r["failures"]["over_12000_tokens"] == 0
(HERE / "checks.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: {kk: out["per_subtask"][k][kk] for kk in ("tokens_median", "tokens_p90", "unknown_share_of_leaves", "difficulty", "documents_mean")} for k in out["per_subtask"]}))
