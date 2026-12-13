"""Validate the built packs: format, schema (our checker and a standard
JSON Schema 2020-12 validator), sizes, duplicates, leakage, synthetic-identity
rules, linked codes, train label coverage, per-item plausibility checks from
each pack module (check_item) and determinism.

Usage (from data/generators):
    python -m fsi_data.validate                  # check data/packs, write data/packs/VALIDATION.md
    python -m fsi_data.validate --determinism    # also rebuild into a temp folder and compare hashes
Exit code 0 only when every check passes.
"""

from __future__ import annotations

import argparse
import importlib
import json
import re
import tempfile
from pathlib import Path

from jsonschema import Draft202012Validator

from . import DEFAULT_SEED, UNKNOWN, common
from .build import PACK_MODULES, build_pack

SIZES = {"val": (100, 100), "test": (300, 300), "realistic": (20, 20), "train": (600, 1000)}
ROLES = ["system", "user", "assistant"]

CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")
SSN_RE = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
PHONE_RE = re.compile(r"(?<!\d)\(?\d{3}\)?[ .-]\d{3}-\d{4}(?!\d)")
ALLOWED_EMAIL = re.compile(r"(^|\.)example\.(com|org|net)$|\.example$|\.test$")

# meta.linked_codes key -> taxonomy file stem
LINK_TAXONOMY = {"dispute_category": "dispute_categories", "mcc": "irs_mcc",
                 "settlement_break_reason": "settlement_break_reasons", "break_reason": "settlement_break_reasons",
                 "cfpb_code": "cfpb_product_issue", "fca_code": "fca_ps25_19_slice",
                 "peril": "perils", "lob": "lines_of_business"}
MAX_LISTED = 8


def luhn_ok(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def identity_issues(text: str) -> list[str]:
    issues = []
    for m in CARD_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and luhn_ok(digits) and len(set(digits)) > 1:
            issues.append(f"possible card number {m.group(0)!r}")
    for m in SSN_RE.finditer(text):
        issues.append(f"SSN-like {m.group(0)!r}")
    for m in EMAIL_RE.finditer(text):
        if not ALLOWED_EMAIL.search(m.group(1).lower()):
            issues.append(f"non-reserved email domain {m.group(1)!r}")
    for m in PHONE_RE.finditer(text):
        if "555-01" not in m.group(0):
            issues.append(f"phone outside 555-01xx {m.group(0)!r}")
    return issues


def validate_pack(pack_dir: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    notes: list[str] = []
    stats: dict = {}
    pack = pack_dir.name
    mod = importlib.import_module(PACK_MODULES[pack])
    check_item = getattr(mod, "check_item", None)
    taxonomy_codes = {stem: {lab["code"] for lab in common.load_taxonomy(stem)["labels"]}
                      for stem in sorted(set(LINK_TAXONOMY.values()))}
    problems: dict[str, list[str]] = {"plausibility": [], "linked codes": [], "standard schema": []}
    validators: dict[str, Draft202012Validator] = {}
    train_codes: dict[str, dict[str, int]] = {}

    def item_checks(item_id: str, sub: str, text: str, target: dict, meta: dict) -> None:
        if check_item:
            problems["plausibility"] += [f"{item_id}: {e}" for e in check_item(sub, text, target, meta)]
        for k, v in sorted((meta.get("linked_codes") or {}).items()):
            stem = LINK_TAXONOMY.get(k)
            if stem is None:
                problems["linked codes"].append(f"{item_id}: unknown linked code key {k}")
            elif isinstance(v, str) and v != UNKNOWN and v not in taxonomy_codes[stem]:
                problems["linked codes"].append(f"{item_id}: {k} {v} is not in {stem}")

    schemas: dict[str, dict] = {}
    keys: dict[str, dict[str, str]] = {}
    loose: dict[str, set[str]] = {}
    for split in ("train", "val", "test", "realistic"):
        chat = common.read_jsonl(pack_dir / f"{split}.jsonl")
        meta = common.read_jsonl(pack_dir / f"{split}.meta.jsonl")
        lo, hi = SIZES[split]
        if not lo <= len(chat) <= hi:
            errors.append(f"{split}: {len(chat)} rows, expected {lo} to {hi}")
        if len(chat) != len(meta):
            errors.append(f"{split}: {len(chat)} chat rows but {len(meta)} meta rows")
        keys[split] = {}
        loose[split] = set()
        id_issues = 0
        for row, m in zip(chat, meta):
            msgs = row.get("messages", [])
            if list(row) != ["messages"] or [x.get("role") for x in msgs] != ROLES:
                errors.append(f"{m['id']}: record must be messages[system, user, assistant]")
                continue
            if not all(isinstance(x.get("content"), str) and x["content"].strip() for x in msgs):
                errors.append(f"{m['id']}: empty message content")
            try:
                target = json.loads(msgs[2]["content"])
            except json.JSONDecodeError:
                errors.append(f"{m['id']}: assistant content is not JSON")
                continue
            if target != m["target"]:
                errors.append(f"{m['id']}: assistant content differs from meta target")
            sub = m["subtask"]
            if sub not in schemas:
                with open(common.SCHEMA_DIR / f"{pack}.{sub}.schema.json", encoding="utf-8") as fh:
                    schemas[sub] = json.load(fh)
                prompt_file = common.PROMPT_DIR / f"{pack}.{sub}.system.txt"
                prompt_text = prompt_file.read_text(encoding="utf-8").rstrip("\n")
                schemas[sub]["_prompt"] = prompt_text
            if msgs[0]["content"] != schemas[sub]["_prompt"]:
                errors.append(f"{m['id']}: system prompt differs from data/prompts/{pack}.{sub}.system.txt")
            for e in common.check_schema(target, {k: v for k, v in schemas[sub].items() if k != "_prompt"}):
                errors.append(f"{m['id']}: schema {e}")
            if sub not in validators:
                plain = {k: v for k, v in schemas[sub].items() if k != "_prompt"}
                Draft202012Validator.check_schema(plain)
                validators[sub] = Draft202012Validator(plain)
            problems["standard schema"] += [f"{m['id']}: {e.message}" for e in validators[sub].iter_errors(target)]
            item_checks(m["id"], sub, msgs[1]["content"], target, {**m.get("meta", {}), "renderer": m.get("renderer", "")})
            if split == "train" and "code" in target:
                counts = train_codes.setdefault(sub, {})
                counts[target["code"]] = counts.get(target["code"], 0) + 1
            if split == "realistic" and not m.get("meta", {}).get("not_human_gold"):
                errors.append(f"{m['id']}: realistic item not marked not_human_gold")
            k = common.normalise_text(msgs[1]["content"])
            if k in keys[split]:
                errors.append(f"{m['id']}: duplicate input within {split} (same as {keys[split][k]})")
            keys[split][k] = m["id"]
            loose[split].add(re.sub(r"[\d\W_]+", " ", k).strip())
            found = identity_issues(msgs[1]["content"])
            if found:
                id_issues += 1
                if len(found) and id_issues <= 5:
                    errors.append(f"{m['id']}: identity rule: {'; '.join(found[:3])}")
        if id_issues > 5:
            errors.append(f"{split}: {id_issues} items break identity rules (first 5 listed)")
        stats[split] = len(chat)
    sub_root = pack_dir / "label_subsets"
    for spec_path in sorted(sub_root.glob("*/*.json")) if sub_root.exists() else []:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        prompt = (common.ROOT.parent / spec["system_prompt_file"]).read_text(encoding="utf-8").rstrip("\n")
        rows = common.read_jsonl(spec_path.with_suffix(".jsonl"))
        meta_path = spec_path.with_name(spec_path.stem + ".meta.jsonl")
        sweep_meta = common.read_jsonl(meta_path) if meta_path.exists() else []
        name = f"sweep {spec['subtask']}/{spec_path.stem}"
        if len(rows) != spec["sweep_items"]:
            errors.append(f"{name}: {len(rows)} rows, spec says {spec['sweep_items']}")
        keys[name] = {}
        allowed = set(spec["codes"]) | {UNKNOWN}
        for i, row in enumerate(rows):
            msgs = row["messages"]
            if [x["role"] for x in msgs] != ROLES or msgs[0]["content"] != prompt:
                errors.append(f"{name}[{i}]: wrong roles or system prompt")
            gold = json.loads(msgs[2]["content"]).get("code")
            if gold not in allowed:
                errors.append(f"{name}[{i}]: gold code outside the subset")
            if gold != UNKNOWN and not train_codes.get(spec["subtask"], {}).get(gold):
                errors.append(f"{name}[{i}]: gold code {gold} has no train example")
            if i < len(sweep_meta):
                item_checks(f"{name}[{i}]", spec["subtask"], msgs[1]["content"], json.loads(msgs[2]["content"]),
                            {**sweep_meta[i].get("meta", {}), "renderer": sweep_meta[i].get("renderer", "")})
            k = common.normalise_text(msgs[1]["content"])
            if k in keys[name]:
                errors.append(f"{name}[{i}]: duplicate input")
            keys[name][k] = str(i)
        stats[name] = len(rows)
    for a in sorted(keys):
        for b in sorted(keys):
            if a < b:
                shared = set(keys[a]) & set(keys[b])
                if shared:
                    errors.append(f"leakage: {len(shared)} identical inputs in {a} and {b}")
    if mod.KIND == "code":
        coverage = {}
        for sub in sorted(mod.SUBTASKS):
            codes = sorted(lab["code"] for lab in common.load_taxonomy(mod.TAXONOMY[sub])["labels"])
            counts = train_codes.get(sub, {})
            unseen = [c for c in codes if not counts.get(c)]
            if unseen:
                errors.append(f"train coverage {sub}: {len(unseen)} of {len(codes)} labels have no train example "
                              f"({', '.join(unseen[:5])})")
            coverage[sub] = (len(codes) - len(unseen), len(codes), min(counts.get(c, 0) for c in codes))
        for m in common.read_jsonl(pack_dir / "test.meta.jsonl"):
            gold = m["target"].get("code")
            if gold != UNKNOWN and not train_codes.get(m["subtask"], {}).get(gold):
                errors.append(f"{m['id']}: frozen test gold {gold} has no train example")
        notes.append("train label coverage: " + "; ".join(
            f"{sub} {seen}/{total} labels, at least {low} train examples each"
            for sub, (seen, total, low) in coverage.items()))
    for kind, found in problems.items():
        if found:
            errors.append(f"{kind}: {len(found)} problems")
            errors += [f"  {e}" for e in found[:MAX_LISTED]]
    near = len(loose["train"] & loose["test"])
    stats["near_duplicates_train_test"] = near
    notes.append(f"{near} test items match a train item once digits and punctuation are removed "
                 f"(template siblings with different values; reported, not an error)")
    return errors, notes, stats


def check_determinism(seed: int) -> list[str]:
    errors = []
    with tempfile.TemporaryDirectory() as tmp:
        for pack in sorted(PACK_MODULES):
            fresh = build_pack(pack, seed, Path(tmp) / "packs", write_shared=False)
            with open(common.PACK_DIR / pack / "manifest.json", encoding="utf-8") as fh:
                committed = json.load(fh)
            if fresh["sha256"] != committed["sha256"]:
                diff = sorted(k for k in set(fresh["sha256"]) | set(committed["sha256"])
                              if fresh["sha256"].get(k) != committed["sha256"].get(k))
                errors.append(f"{pack}: rebuild with seed {seed} differs in {diff[:6]}")
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--determinism", action="store_true")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = ap.parse_args(argv)
    lines = ["# Validation report", "", "Generated by `python -m fsi_data.validate`"
             + (" --determinism" if args.determinism else "") + ".", ""]
    all_errors = []
    for pack in sorted(PACK_MODULES):
        pack_dir = common.PACK_DIR / pack
        errors, notes, stats = validate_pack(pack_dir)
        all_errors += errors
        lines += [f"## {pack}", "",
                  f"- Rows: train {stats['train']}, val {stats['val']}, test {stats['test']}, realistic {stats['realistic']}",
                  *([f"- Sweep sets: " + ", ".join(f"{k[6:]} {v}" for k, v in stats.items() if k.startswith("sweep "))]
                    if any(k.startswith("sweep ") for k in stats) else []),
                  "- Checks: record format, JSON output, schema (built-in checker and jsonschema "
                  "Draft 2020-12), system prompt matches data/prompts, "
                  "sizes, duplicates within each split, identical inputs across splits (leakage), "
                  "synthetic identity rules (no Luhn-valid card numbers, no SSN patterns, reserved email "
                  "domains, 555-01xx phones), realistic items marked not human gold, linked codes exist "
                  "in their taxonomy, per-item plausibility (check_item: verbatim gold, amount ranges, "
                  "channel wording, locale, business-day dates), and for code packs: every label has a "
                  "train example and no sweep or frozen test gold is unseen in train",
                  f"- Result: {'PASS' if not errors else 'FAIL (' + str(len(errors)) + ' errors)'}"]
        lines += [f"- Note: {n}" for n in notes]
        lines += [f"  - {e}" for e in errors[:20]]
        lines.append("")
    if args.determinism:
        det = check_determinism(args.seed)
        all_errors += det
        lines += ["## Determinism", "",
                  f"- Rebuilt every pack with seed {args.seed} in a temporary folder and compared every SHA-256 in manifest.json.",
                  f"- Result: {'PASS (identical hashes)' if not det else 'FAIL'}"]
        lines += [f"  - {e}" for e in det]
        lines.append("")
    common.write_text(common.PACK_DIR / "VALIDATION.md", "\n".join(lines))
    print("\n".join(lines))
    return 0 if not all_errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
