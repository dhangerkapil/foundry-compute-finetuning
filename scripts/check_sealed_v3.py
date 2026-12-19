"""Integrity checks for the sealed-v3 sets (task T81). Aggregates only.

    .venv/Scripts/python.exe scripts/check_sealed_v3.py [pack ...]

For each pack it checks, over data/packs/<pack>/sealed-v3/sealed.meta.jsonl and src.jsonl:
- every gold target validates against data/schemas/round3/<pack>.<subtask>.schema.json;
- document headers are `=== Document k of n: ... ===`, numbered 1..n, and match meta.documents;
- every source_document in the gold is null or within 1..n;
- no duplicate inputs, no PAN-like digit runs (13 to 19 digits, not counting "+"-prefixed
  international phones), phones use 555-01xx,
  and email addresses use example.* domains;
- exact o200k_harmony token counts (via .venv-measure) of the complete case (system prompt,
  packet and gold answer together) stay at or below 12,000.

--tokenizer-python PATH uses another interpreter with tiktoken (for example the main tree's
.venv-measure when checking a clean clone).
If .venv-measure is missing the check fails. Pass --unchecked-tokens to skip the token
budget on purpose; the output then says so and the token check is not reported as passed.

It prints counts and token statistics only, never item text, ids or gold values,
so it is safe to run as evaluation code. Exit code 1 on any failure.
"""

from __future__ import annotations

import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
PACKS = ["a-extract", "a-code", "b-extract", "b-code"]
HEADER = re.compile(r"^=== Document (\d+) of (\d+): .+ ===$", re.M)
PAN = re.compile(r"(?<![\d])(?:\d[ -]?){12,18}\d(?![\d])")
PHONE = re.compile(r"(?<![\d-])(\d{3})-(\d{4})(?![\d-])")
EMAIL = re.compile(r"[\w.+'-]+@([\w-]+(?:\.[\w-]+)+)")
MEASURE_PY = ROOT / ".venv-measure" / "Scripts" / "python.exe"
TOKENIZE = (
    "import sys, json, tiktoken\n"
    "enc = tiktoken.get_encoding('o200k_harmony')\n"
    "print(json.dumps([len(enc.encode(t)) for t in json.load(sys.stdin)]))\n"
)


def source_docs(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "source_document":
                if isinstance(v, list):
                    yield from v
                else:
                    yield v
            else:
                yield from source_docs(v)
    elif isinstance(node, list):
        for v in node:
            yield from source_docs(v)


def tokens(texts: list[str]) -> list[int] | None:
    if not MEASURE_PY.exists():
        return None
    out = subprocess.run([str(MEASURE_PY), "-c", TOKENIZE], input=json.dumps(texts), capture_output=True,
                         text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


def check(pack: str, unchecked_tokens: bool = False) -> dict:
    d = ROOT / "data" / "packs" / pack / "sealed-v3"
    src = [json.loads(x) for x in (d / "src.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    meta = [json.loads(x) for x in (d / "sealed.meta.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    chat = [json.loads(x) for x in (d / "sealed.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    fail = {k: 0 for k in ("schema", "header", "source_document_out_of_range", "duplicate_inputs", "pan_like_digit_runs",
                           "bad_phones", "bad_email_domains", "id_mismatch", "chat_mismatch", "over_12000_tokens")}
    schemas = {}
    seen = set()
    for s, m, c in zip(src, meta, chat):
        if s["id"] != m["id"]:
            fail["id_mismatch"] += 1
        text = s["input"]
        if c["messages"][1]["content"] != text or json.loads(c["messages"][2]["content"]) != m["target"]:
            fail["chat_mismatch"] += 1
        sub = m["subtask"]
        if sub not in schemas:
            schemas[sub] = json.loads((ROOT / "data" / "schemas" / "round3" / f"{pack}.{sub}.schema.json").read_text(encoding="utf-8"))
        try:
            jsonschema.validate(m["target"], schemas[sub])
        except jsonschema.ValidationError:
            fail["schema"] += 1
        heads = HEADER.findall(text)
        n = len(heads)
        if n == 0 and m["meta"].get("documents", 1) == 1:
            n = 1
        elif [int(k) for k, _ in heads] != list(range(1, n + 1)) or any(int(t) != n for _, t in heads) \
                or m["meta"].get("documents") != n:
            fail["header"] += 1
        if any(v is not None and not (isinstance(v, int) and 1 <= v <= n) for v in source_docs(m["target"])):
            fail["source_document_out_of_range"] += 1
        if text in seen:
            fail["duplicate_inputs"] += 1
        seen.add(text)
        # A leading "+" marks an international phone number (checked by PHONE), not a card number.
        if any(sum(ch.isdigit() for ch in x.group()) >= 13 and text[max(0, x.start() - 1)] != "+"
               for x in PAN.finditer(text)):
            fail["pan_like_digit_runs"] += 1
        if any(not (a == "555" and b.startswith("01")) for a, b in PHONE.findall(text)):
            fail["bad_phones"] += 1
        if any(not (dom.lower().startswith("example.") or ".example." in dom.lower()) for dom in EMAIL.findall(text)):
            fail["bad_email_domains"] += 1
    toks = None if unchecked_tokens else tokens([s["input"] for s in src])
    full = None if unchecked_tokens else tokens(["\n".join(m["content"] for m in c["messages"]) for c in chat])
    per_sub: dict[str, list[int]] = {}
    if not unchecked_tokens and (toks is None or full is None):
        fail["tiktoken_unavailable"] = 1
    if toks and full:
        for m, t in zip(meta, toks):
            per_sub.setdefault(m["subtask"], []).append(t)
        fail["over_12000_tokens"] = sum(t > 12000 for t in full)

    def stats(v):
        v = sorted(v)
        return {"n": len(v), "median": statistics.median(v), "p90": v[int(0.9 * (len(v) - 1))], "max": v[-1]}

    return {"pack": pack, "items": len(src), "lines": [len(src), len(chat), len(meta)], "failures": fail,
            "tokens": {k: stats(v) for k, v in per_sub.items()} if per_sub else "NOT CHECKED",
            "full_case_max_tokens": max(full) if full else None}


def main() -> int:
    global MEASURE_PY
    args = sys.argv[1:]
    if "--tokenizer-python" in args:
        i = args.index("--tokenizer-python")
        if i + 1 >= len(args):
            print("ERROR: --tokenizer-python needs a path", file=sys.stderr)
            return 2
        MEASURE_PY = Path(args[i + 1])
        del args[i:i + 2]
    unchecked = "--unchecked-tokens" in args
    packs = [a for a in args if a != "--unchecked-tokens"] or PACKS
    if unchecked:
        print("WARNING: --unchecked-tokens: the 12,000-token budget was NOT checked.", file=sys.stderr)
    elif not MEASURE_PY.exists():
        print(f"ERROR: {MEASURE_PY} not found. Create it with tiktoken installed "
              "(python -m venv .venv-measure; .venv-measure\\Scripts\\pip install tiktoken), "
              "or pass --unchecked-tokens.", file=sys.stderr)
    bad = False
    for p in packs:
        r = check(p, unchecked)
        print(json.dumps(r))
        bad |= any(r["failures"].values()) or r["items"] != 100 or len(set(r["lines"])) != 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
