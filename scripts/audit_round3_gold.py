"""Targeted gold audit of the generator 1.7.8 changes (task T82, lead decision O25).

Compares each round-3 split at a base commit (the 1.7.6 / 1.7.7 build) with the
working tree, counts packets whose input, target or meta changed, and checks
each changed target against its packet text independently of the generator's
own check():
- a-extract: notice_date is the earliest dated customer-to-bank contact (contact
  documents, cardholder forwarding emails and an earlier call the customer
  reports), and notice_channel and source_document name that contact;
- b-extract: a product that was UNKNOWN is now stated in its source document;
- every pack: no target field changed beyond the expected ones, and no code changed.
Round-3 train and validation splits only; sealed sets are never read.

    python scripts/audit_round3_gold.py 3a003f0^
"""
from __future__ import annotations

from datetime import date, datetime
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PACKS = ("a-code", "a-extract", "b-code", "b-extract")
HEAD = re.compile(r"^=== Document (\d+) of \d+: (.*?), (.*), (.*?) ===$", re.M)
CONTACTS = {"Call note": "phone", "Chat transcript": "chat", "Email": "email", "Letter": "letter",
            "Web dispute form": "web_form", "Secure app message": "mobile_app", "Branch visit note": "branch"}
EXPECTED = {"a-extract": {"notice_date", "notice_channel"}, "b-extract": {"product"}, "a-code": set(), "b-code": set()}


def day(s: str, uk: bool = False) -> date | None:
    """A header or text date; numeric dates are day first in UK packets, month first in US ones."""
    for f in ("%Y-%m-%d", "%B %d, %Y", "%d %b %Y", "%b %d, %Y", "%d/%m/%Y" if uk else "%m/%d/%Y"):
        try:
            return datetime.strptime(s.strip(), f).date()
        except ValueError:
            pass
    return None


def rows(text: str) -> list[dict]:
    return [json.loads(x) for x in text.splitlines() if x.strip()]


def notice_problems(text: str, target: dict, uk: bool) -> list[str]:
    cands = []
    for k, kind, when, source in HEAD.findall(text):
        d = day(when, uk)
        if d is None:
            continue
        if kind in CONTACTS and source.startswith("Cardholder"):
            cands.append((d, int(k), CONTACTS[kind]))
        elif source.startswith("Cardholder email (forwarding"):
            cands.append((d, int(k), "email"))
    for m in re.finditer(r"I already phoned you about this on (.+?) but", text):
        if day(m.group(1), uk):
            cands.append((day(m.group(1), uk), None, "phone"))
    if not cands:
        return ["no dated customer contact found"]
    first = min(c[0] for c in cands)
    got = (target["notice_date"]["value"], target["notice_channel"]["value"])
    ok = [c for c in cands if c[0] == first and (first.isoformat(), c[2]) == got]
    return [] if ok else [f"notice {got} but the earliest contact is {first} ({[c[2] for c in cands if c[0] == first]})"]


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
    report, failed = {"base": base, "packs": {}}, False
    for pack in PACKS:
        for split in ("train", "val"):
            rel = f"data/packs/{pack}/round3/{split}"
            old = {m["id"]: (c, m) for c, m in zip(
                rows(subprocess.run(["git", "show", f"{base}:{rel}.jsonl"], cwd=ROOT, capture_output=True,
                                    text=True, encoding="utf-8", check=True).stdout),
                rows(subprocess.run(["git", "show", f"{base}:{rel}.meta.jsonl"], cwd=ROOT, capture_output=True,
                                    text=True, encoding="utf-8", check=True).stdout))}
            new = list(zip(rows((ROOT / f"{rel}.jsonl").read_text(encoding="utf-8")),
                           rows((ROOT / f"{rel}.meta.jsonl").read_text(encoding="utf-8"))))
            out = {"input": [], "target": [], "meta_only": [], "problems": []}
            for chat, meta in new:
                oc, om = old[meta["id"]]
                text = chat["messages"][1]["content"]
                if text != oc["messages"][1]["content"]:
                    out["input"].append(meta["id"])
                if meta["target"] != om["target"]:
                    out["target"].append(meta["id"])
                    keys = {k for k in meta["target"] if meta["target"][k] != om["target"].get(k)}
                    if not keys <= EXPECTED[pack]:
                        out["problems"].append(f"{meta['id']}: unexpected target change {sorted(keys)}")
                    if pack == "a-extract":
                        out["problems"] += [f"{meta['id']}: {p}" for p in notice_problems(text, meta["target"], meta["meta"].get("locale") == "UK")]
                    if pack == "b-extract":
                        prod = meta["target"]["product"]
                        k = prod["source_document"]
                        docs = re.split(r"(?m)^=== Document \d+ of \d+: .* ===$", text)
                        if prod["value"] == "UNKNOWN" or not k or prod["value"] not in docs[k]:
                            out["problems"].append(f"{meta['id']}: product {prod} not stated in its document")
                elif meta != om:
                    out["meta_only"].append(meta["id"])
            out["counts"] = {k: len(v) for k, v in out.items() if k != "problems"}
            failed |= bool(out["problems"])
            report["packs"][f"{pack} {split}"] = out
            print(f"{pack} {split}: {out['counts']}, problems {len(out['problems'])}", flush=True)
            for p in out["problems"][:10]:
                print("   ", p)
    path = ROOT / "evidence/round3/gold-audit-1.7.8.json"
    path.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
