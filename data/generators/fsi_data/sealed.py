"""Build and validate the sealed-v2 realistic sets (task T76).

The items are hand-written by an agent in data/packs/<pack>/sealed-v2/src.jsonl, one object per
line: {"subtask", "renderer", "difficulty", "input", "target", "meta"}. This script never
generates text. It wraps each item in the pack's chat format, runs the same per-item checks as
fsi_data.validate (record format, both schema checkers, system prompt, check_item plausibility,
linked codes, synthetic-identity rules, duplicates), checks that no input is identical to any
train, val, test or realistic input of the pack, and that every code gold has a train example.

Usage (from data/generators):
    python -m fsi_data.sealed --pack a-code          # build + validate one pack
    python -m fsi_data.sealed                        # all four packs, then write the manifest
    python -m fsi_data.sealed --check-only           # validate the committed files, rebuild nothing
Exit code 0 only when every check passes.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from . import UNKNOWN, common
from .build import PACK_MODULES
from .validate import LINK_TAXONOMY, ROLES, identity_issues

SET = "sealed-v2"
SIZE = 100
SRC_KEYS = {"subtask", "renderer", "difficulty", "input", "target", "meta"}

# Reviewer-confirmed gold corrections that the generator's check_item heuristics reject.
# Each waiver names the item, the exact check_item message it suppresses, and the finding.
CHECK_ITEM_WAIVERS = {
    "b-extract-sealed2-0007": {
        "linked fca_code 'UNKNOWN' is not in fca_ps25_19_slice":
            "F369: product (e-money or current account) is not stated, so the linked FCA code abstains",
        "amount stated next to the issue evidence but amount_disputed is UNKNOWN":
            "F366: the amount is the closed account's balance, which the prompt excludes",
    },
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _prompt(pack: str, sub: str) -> str:
    return (common.PROMPT_DIR / f"{pack}.{sub}.system.txt").read_text(encoding="utf-8").rstrip("\n")


def build(pack: str) -> None:
    d = common.PACK_DIR / pack / SET
    src = common.read_jsonl(d / "src.jsonl")
    chat, meta = [], []
    for i, it in enumerate(src):
        item_id = f"{pack}-sealed2-{i:04d}"
        m = dict(it.get("meta") or {})
        m.setdefault("author", "copilot (agent-written, not human gold)")
        m["not_human_gold"] = True
        m["sealed"] = SET
        chat.append({"messages": [
            {"role": "system", "content": _prompt(pack, it["subtask"])},
            {"role": "user", "content": it["input"]},
            {"role": "assistant", "content": json.dumps(it["target"], ensure_ascii=False)},
        ]})
        meta.append({"id": item_id, "pack": pack, "split": SET, "subtask": it["subtask"],
                     "difficulty": it["difficulty"], "renderer": it["renderer"],
                     "target": it["target"], "meta": m})
    common.write_jsonl(d / "sealed.jsonl", chat)
    common.write_jsonl(d / "sealed.meta.jsonl", meta)


def validate(pack: str) -> tuple[list[str], dict]:
    d = common.PACK_DIR / pack / SET
    mod = importlib.import_module(PACK_MODULES[pack])
    check_item = getattr(mod, "check_item", None)
    errors: list[str] = []
    src = common.read_jsonl(d / "src.jsonl")
    chat = common.read_jsonl(d / "sealed.jsonl")
    meta = common.read_jsonl(d / "sealed.meta.jsonl")
    if len(chat) != SIZE or len(meta) != SIZE or len(src) != SIZE:
        errors.append(f"expected {SIZE} rows, got src {len(src)}, chat {len(chat)}, meta {len(meta)}")
    for i, it in enumerate(src):
        if set(it) != SRC_KEYS:
            errors.append(f"src[{i}]: keys {sorted(it)} != {sorted(SRC_KEYS)}")
        if it.get("subtask") not in mod.SUBTASKS:
            errors.append(f"src[{i}]: unknown subtask {it.get('subtask')}")
    tax = {stem: {lab["code"] for lab in common.load_taxonomy(stem)["labels"]}
           for stem in sorted(set(LINK_TAXONOMY.values()))}
    train_codes: dict[str, set[str]] = {}
    other_inputs: dict[str, str] = {}
    for split in ("train", "val", "test", "realistic"):
        rows = common.read_jsonl(common.PACK_DIR / pack / f"{split}.jsonl")
        metas = common.read_jsonl(common.PACK_DIR / pack / f"{split}.meta.jsonl")
        for row, m in zip(rows, metas):
            other_inputs.setdefault(common.normalise_text(row["messages"][1]["content"]), m["id"])
            if split == "train" and "code" in m["target"]:
                train_codes.setdefault(m["subtask"], set()).add(m["target"]["code"])
    schemas: dict[str, dict] = {}
    validators: dict[str, Draft202012Validator] = {}
    seen: dict[str, str] = {}
    counts = {"subtask": {}, "difficulty": {}, "renderer": {}, "locale": {}, "unknown_gold": 0}
    for row, m in zip(chat, meta):
        iid = m["id"]
        msgs = row.get("messages", [])
        if list(row) != ["messages"] or [x.get("role") for x in msgs] != ROLES:
            errors.append(f"{iid}: record must be messages[system, user, assistant]")
            continue
        if not all(isinstance(x.get("content"), str) and x["content"].strip() for x in msgs):
            errors.append(f"{iid}: empty message content")
        try:
            target = json.loads(msgs[2]["content"])
        except json.JSONDecodeError:
            errors.append(f"{iid}: assistant content is not JSON")
            continue
        if target != m["target"]:
            errors.append(f"{iid}: assistant content differs from meta target")
        sub = m["subtask"]
        if sub not in schemas:
            schemas[sub] = json.loads((common.SCHEMA_DIR / f"{pack}.{sub}.schema.json").read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schemas[sub])
            validators[sub] = Draft202012Validator(schemas[sub])
        if msgs[0]["content"] != _prompt(pack, sub):
            errors.append(f"{iid}: system prompt differs from data/prompts/{pack}.{sub}.system.txt")
        errors += [f"{iid}: schema {e}" for e in common.check_schema(target, schemas[sub])]
        errors += [f"{iid}: jsonschema {e.message}" for e in validators[sub].iter_errors(target)]
        if mod.KIND == "code":
            gold = target.get("code")
            tax_codes = {lab["code"] for lab in common.load_taxonomy(mod.TAXONOMY[sub])["labels"]}
            if gold != UNKNOWN and gold not in tax_codes:
                errors.append(f"{iid}: gold {gold} not in taxonomy {mod.TAXONOMY[sub]}")
            elif gold != UNKNOWN and gold not in train_codes.get(sub, set()):
                errors.append(f"{iid}: gold {gold} has no train example")
        text = msgs[1]["content"]
        if check_item:
            waived = CHECK_ITEM_WAIVERS.get(iid, {})
            errors += [f"{iid}: check_item {e}" for e in
                       check_item(sub, text, target, {**m.get("meta", {}), "renderer": m.get("renderer", "")})
                       if e not in waived]
        for k, v in sorted((m.get("meta", {}).get("linked_codes") or {}).items()):
            stem = LINK_TAXONOMY.get(k)
            if stem is None:
                errors.append(f"{iid}: unknown linked code key {k}")
            elif isinstance(v, str) and v != UNKNOWN and v not in tax[stem]:
                errors.append(f"{iid}: linked {k} {v} is not in {stem}")
        if not m.get("meta", {}).get("not_human_gold"):
            errors.append(f"{iid}: not marked not_human_gold")
        errors += [f"{iid}: identity rule: {x}" for x in identity_issues(text)]
        k = common.normalise_text(text)
        if k in seen:
            errors.append(f"{iid}: duplicate input (same as {seen[k]})")
        seen[k] = iid
        if k in other_inputs:
            errors.append(f"{iid}: identical to existing item {other_inputs[k]}")
        for key, val in (("subtask", sub), ("difficulty", m["difficulty"]), ("renderer", m["renderer"]),
                         ("locale", m.get("meta", {}).get("locale") or m.get("meta", {}).get("jurisdiction")
                          or m.get("meta", {}).get("market") or "n/a")):
            counts[key][val] = counts[key].get(val, 0) + 1
        if UNKNOWN in json.dumps(target):
            counts["unknown_gold"] += 1
    return errors, counts


def write_manifest(packs: list[str]) -> Path:
    lines = []
    for pack in packs:
        d = common.PACK_DIR / pack / SET
        for name in ("src.jsonl", "sealed.jsonl", "sealed.meta.jsonl"):
            p = d / name
            if p.exists():
                lines.append(f"{_sha(p)}  data/packs/{pack}/{SET}/{name}")
    out = common.PACK_DIR / "SEALED-V2.sha256"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pack", choices=sorted(PACK_MODULES), action="append")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--manifest", action="store_true", help="write data/packs/SEALED-V2.sha256")
    args = ap.parse_args(argv)
    packs = args.pack or sorted(PACK_MODULES)
    failed = False
    for pack in packs:
        if not args.check_only:
            build(pack)
        errors, counts = validate(pack)
        print(f"## {pack}: {'PASS' if not errors else f'FAIL ({len(errors)} errors)'}")
        print("   " + json.dumps(counts, sort_keys=True))
        for e in errors[:60]:
            print("   - " + e)
        failed |= bool(errors)
    if args.manifest and not failed:
        print(f"manifest: {write_manifest(packs)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
