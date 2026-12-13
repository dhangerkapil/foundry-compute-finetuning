"""Generator 1.0: build, validate and hash the round-3 train and validation splits.

    python -m fsi_data.round3.build --pack a-extract            # build one pack
    python -m fsi_data.round3.build --all                       # build every pack
    python -m fsi_data.round3.build --all --check               # build in memory and validate, write nothing
    python -m fsi_data.round3.build --all --verify-written      # validate the files on disk against their manifest
    python -m fsi_data.round3.build --all --determinism         # rebuild in memory, compare hashes

Run from data/generators with the repo .venv. Files go to
data/packs/<pack>/round3/{train,val}.jsonl, *.meta.jsonl and manifest.json.
Rounds 1 and 2 and the sealed sets are never read or written here.

Use-case modules (one per use case in the round-3 build specification (not published)) export
`GENERATORS: dict[(pack, subtask), fn(rng) -> item]` and
`check(pack, subtask, item) -> list[str]`. An item is
{"text", "target", "renderer", "meta"}; meta carries "noise_ops" (list),
"layout" (str), "gold_class" (str, for the balance check), "workflow" and,
where a rules stage applies, "rules" (outputs computed by code, never trained).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import sys
from collections import Counter, defaultdict
from statistics import NormalDist
from pathlib import Path

from .. import DEFAULT_SEED
from ..common import PACK_DIR, PROMPT_DIR, SCHEMA_DIR, derive_rng, normalise_text, sha256_file, write_json, write_jsonl
from .packet import HEADER_RE, split_documents

GENERATOR_VERSION = "1.7.8"  # review round 2 gold fixes, no new rng draws: a complaint subject that names the product grounds it (F527); code files always carry the product line (F528); each disputed transaction's rules clock starts at the contact that first names it (F529); an ATM receipt's date is a transaction_date claim (F530); a cardholder-forwarded email counts as a notice contact (F552); 1.7.7 built by J1023 (a-code only); 1.7.7 = 5561 relabelled camper, recreational and utility trailer dealers with trailer cues (lead answer Q71; changes a-code MCC output only, so a-extract, b-code and b-extract stay as built by 1.7.6); 1.7.6 built by J1010-J1012 (passed draw 13); 1.7.6 = draw-12 fixes: closed-account prints stop at the closure, fixed packaged fees, bills keep their day, non-negative debt program account, no UK note in US files, card protection and other premiums at market level, no 'system error' line for a mis-sale, prints show the wire with its fee and currency and the company debits complained of, nothing chases a letter before the post room logs it, stolen cards reported and blocked in the first contact and never stacked with family use, WC loss-run status and paid tied to claim age, FNOL estimates price the damage named with the state tax rate; 1.7.5 built by J1002-J1004 (failed draw 12); 1.7.5 = draw-11 fixes: overdraft complaints get an overdrawn print with UK overdraft interest (no flat unarranged fee), one row per charge type, savings accounts carry no card, overdraft or credit report story and no salary line, no "pending for hours" cue, US biweekly payroll; a-code and a-extract output unchanged from 1.7.4; 1.7.4 built by J989, J990, J998 (failed draw 11); 1.7.4 = draw-10 fixes (US prepaid print and debt relief program record added after J989/J990 built the a-packs and b-extract, whose output they do not change): cashier point_of_sale, one claim per merchant, pre-matching settlement breaks, small-ticket MOTO, loss wording cap, business loan purposes, FNOL slot lines, collector dates, one cue per complaint code, one impact line, prints cover the problem; 1.7.3 built by J984 (failed draw 10); 1.7.2 built by J973 (never reviewed); 1.7.1 built by J946, J953 and an in-session b-code build (failed draw 9); 1.7.0 built by J915, J916 (a-packs, draw 8); 1.6.0 built by J909-J912 (failed draw 7); 1.5.0 built by J894, J895, J898, J899, reproducible at ca1ba2e (draw 6); 1.4.0 built by J874-J879 (failed draw 5), 1.3.0 built by J862-J866 (failed draw 4), 1.2.0 built by J818-J821 (failed draw 3), 1.1.0 = 488a5f6, 1.0.0 built 5d37607
MODULES = ("dispute", "settlement", "merchant", "complaint", "fnol", "kyc_loan", "submission")

# Subtask shares per pack. Train size sits in the spec's 2,000 to 3,000 range;
# validation is 300 per pack.
PACKS = {
    "a-extract": {"dispute": 0.45, "settlement": 0.40, "descriptor": 0.15},
    "a-code": {"dispute": 0.35, "settlement_break": 0.35, "mcc": 0.30},
    "b-extract": {"complaint": 0.25, "fnol": 0.25, "kyc_loan": 0.25, "submission": 0.25},
    "b-code": {"complaint_us": 0.25, "complaint_uk": 0.25, "peril": 0.25, "lob": 0.25},
}
SIZES = {"train": 2400, "val": 300}
SPLIT_TAG = {"train": "r3train", "val": "r3val"}
MAX_ATTEMPTS = 50
MAX_CHARS = 36_000           # about 9,000 tokens; the spec allows 12,000 per case with prompt and output
RULES_KEYS = ("regulation", "deadline", "timely", "resolve_by", "owner_25", "too_old", "document_age",
              "income_mismatch", "clock")


def allocate(total: int, shares: dict[str, float]) -> dict[str, int]:
    keys = sorted(shares)
    counts = {k: int(total * shares[k]) for k in keys}
    rest = total - sum(counts.values())
    for k in sorted(keys, key=lambda k: -(total * shares[k] - counts[k]))[:rest]:
        counts[k] += 1
    return counts


def registry(only: set[str] | None = None, modules: list[str] | None = None) -> tuple[dict, dict]:
    gens, checks = {}, {}
    for name in modules or MODULES:
        try:
            mod = importlib.import_module(f"fsi_data.round3.{name}")
        except ModuleNotFoundError as exc:
            if exc.name == f"fsi_data.round3.{name}":
                continue
            raise
        for key, fn in mod.GENERATORS.items():
            if only and key[0] not in only:
                continue
            gens[key] = fn
            checks[key] = mod.check
    return gens, checks


def system_prompt(pack: str, subtask: str) -> str:
    return (PROMPT_DIR / "round3" / f"{pack}.{subtask}.system.txt").read_text(encoding="utf-8").strip()


def schema_of(pack: str, subtask: str) -> dict:
    return json.loads((SCHEMA_DIR / "round3" / f"{pack}.{subtask}.schema.json").read_text(encoding="utf-8"))


def chat_record(system: str, user: str, target: dict) -> dict:
    return {"messages": [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
        {"role": "assistant", "content": json.dumps(target, ensure_ascii=False)},
    ]}


def text_key(text: str) -> str:
    return hashlib.sha256(normalise_text(text).encode("utf-8")).hexdigest()


def build_pack(pack: str, seed: int, gens: dict) -> dict[str, list[dict]]:
    """Return {"train": [meta rows], "val": [meta rows]}; each row holds its text."""
    seen: set[str] = set()
    out: dict[str, list[dict]] = {}
    for split in ("val", "train"):
        counts = allocate(SIZES[split], PACKS[pack])
        rows = []
        for subtask in sorted(counts):
            fn = gens.get((pack, subtask))
            if fn is None:
                continue
            for i in range(counts[subtask]):
                for attempt in range(MAX_ATTEMPTS):
                    rng = derive_rng(seed, "r3", pack, subtask, split, str(i), str(attempt))
                    item = fn(rng)
                    key = text_key(item["text"])
                    if key not in seen:
                        seen.add(key)
                        break
                else:
                    raise RuntimeError(f"{pack}/{subtask}/{split}#{i}: no unique packet in {MAX_ATTEMPTS} draws")
                rows.append({"pack": pack, "split": f"r3-{split}", "subtask": subtask,
                             "renderer": item["renderer"], "target": item["target"], "meta": item["meta"],
                             "_text": item["text"]})
        order = derive_rng(seed, "r3", pack, split, "order")
        order.shuffle(rows)
        for n, r in enumerate(rows):
            r["id"] = f"{pack}-{SPLIT_TAG[split]}-{n:04d}"
        out[split] = rows
    return out


def rules_keys_in(target, path="$") -> list[str]:
    bad = []
    if isinstance(target, dict):
        for k, v in target.items():
            if any(r in k.lower() for r in RULES_KEYS):
                bad.append(f"{path}.{k}")
            bad.extend(rules_keys_in(v, f"{path}.{k}"))
    elif isinstance(target, list):
        for i, v in enumerate(target):
            bad.extend(rules_keys_in(v, f"{path}[{i}]"))
    return bad


def grounding_problems(target, text: str, path="$") -> list[str]:
    """Generic checks on every {"value", "source_document"} leaf."""
    n = len(split_documents(text))
    out = []
    if isinstance(target, dict):
        if set(target) == {"value", "source_document"}:
            v, d = target["value"], target["source_document"]
            if v == "UNKNOWN" and d is not None:
                out.append(f"{path}: UNKNOWN with source_document {d}")
            if v != "UNKNOWN" and (d is None or not 1 <= d <= n):
                out.append(f"{path}: source_document {d} outside 1..{n}")
            return out
        for k, v in target.items():
            out.extend(grounding_problems(v, text, f"{path}.{k}"))
    elif isinstance(target, list):
        for i, v in enumerate(target):
            out.extend(grounding_problems(v, text, f"{path}[{i}]"))
    return out


def validate_rows(pack: str, rows: list[dict], checks: dict) -> list[str]:
    from jsonschema import Draft202012Validator
    problems = []
    validators = {}
    for r in rows:
        key = (pack, r["subtask"])
        if key not in validators:
            validators[key] = Draft202012Validator(schema_of(*key))
        text = r["_text"]
        where = f"{r['id']} ({r['subtask']})"
        for e in validators[key].iter_errors(r["target"]):
            problems.append(f"{where}: schema: {e.json_path}: {e.message[:160]}")
        heads = HEADER_RE.findall(text)
        if heads and any(int(k) != i + 1 or int(n) != len(heads) for i, (k, n, _) in enumerate(heads)):
            problems.append(f"{where}: document headers not numbered 1..n")
        if len(text) > MAX_CHARS:
            problems.append(f"{where}: packet {len(text)} chars exceeds {MAX_CHARS}")
        if pack.endswith("extract"):
            problems.extend(f"{where}: rules output in target: {p}" for p in rules_keys_in(r["target"]))
        problems.extend(f"{where}: {p}" for p in grounding_problems(r["target"], text))
        problems.extend(f"{where}: {p}" for p in checks[key](pack, r["subtask"], {
            "text": text, "target": r["target"], "renderer": r["renderer"], "meta": r["meta"]}))
    return problems


def balance(rows: list[dict]) -> list[str]:
    """Noise ops and layouts must not predict the gold class (round-2 rule).

    Each subtask and split runs one test per feature and class (m tests). A fixed 3-sigma bound
    over about 80 tests flags about one chance imbalance per build, so the bound is
    Bonferroni-corrected: z = inv_cdf(1 - 0.005 / m), about 3.8 sigma for 80 tests, with the 0.15
    floor kept, for every pack and split alike (lead answer Q67). This was changed after the fact,
    when the generator 1.7.0 b-extract build flagged quoted_thread at 0.53 in poor_service (n=70)
    against 0.36 overall: a gap of 0.171 against the old 3-sigma tolerance of 0.172. Quoting depends
    only on the document plan, drawn before the class, and an independent 2,400-item sample of the
    same generator gave 0.33 against 0.32. A planted leak still fails (tests/test_round3_build.py).
    """
    problems = []
    by_sub = defaultdict(list)
    for r in rows:
        by_sub[r["subtask"]].append(r)
    for sub, items in sorted(by_sub.items()):
        n = len(items)
        classes = Counter(r["meta"].get("gold_class", "?") for r in items)
        feats = Counter()
        for r in items:
            feats.update({f"noise:{op}" for op in r["meta"].get("noise_ops", [])})
            feats[f"layout:{r['meta'].get('layout', '?')}"] += 1
        tests = sum(1 for t in feats.values() if t / n >= 0.05) * sum(1 for c in classes.values() if c >= 60)
        z = max(3.0, NormalDist().inv_cdf(1 - 0.005 / max(tests, 1)))
        for feat, total in sorted(feats.items()):
            p = total / n
            if p < 0.05:
                continue
            for cls, cn in sorted(classes.items()):
                if cn < 60:
                    continue
                hit = sum(1 for r in items if r["meta"].get("gold_class", "?") == cls and (
                    feat[6:] in r["meta"].get("noise_ops", []) if feat.startswith("noise:")
                    else feat[7:] == r["meta"].get("layout", "?")))
                q = hit / cn
                tol = max(0.15, z * math.sqrt(p * (1 - p) / cn))
                if abs(q - p) > tol:
                    problems.append(f"{sub}: {feat} share {q:.2f} in class {cls} (n={cn}) vs {p:.2f} overall")
    return problems


def write_split(pack: str, split: str, rows: list[dict], out_dir: Path) -> dict:
    chats, metas = [], []
    for r in rows:
        chats.append(chat_record(system_prompt(pack, r["subtask"]), r["_text"], r["target"]))
        metas.append({k: r[k] for k in ("id", "pack", "split", "subtask", "renderer", "target", "meta")})
    write_jsonl(out_dir / f"{split}.jsonl", chats)
    write_jsonl(out_dir / f"{split}.meta.jsonl", metas)
    return {f"{split}.jsonl": sha256_file(out_dir / f"{split}.jsonl"),
            f"{split}.meta.jsonl": sha256_file(out_dir / f"{split}.meta.jsonl")}


def digest_rows(rows: list[dict]) -> str:
    h = hashlib.sha256()
    for r in rows:
        h.update(json.dumps({"id": r["id"], "text": r["_text"], "target": r["target"], "meta": r["meta"]},
                            sort_keys=True, ensure_ascii=False).encode("utf-8"))
    return h.hexdigest()


def composition(rows: list[dict]) -> dict:
    out = {}
    for sub, n in sorted(Counter(r["subtask"] for r in rows).items()):
        items = [r for r in rows if r["subtask"] == sub]
        docs = [len(HEADER_RE.findall(r["_text"])) or 1 for r in items]
        out[sub] = {"n": n, "documents_mean": round(sum(docs) / n, 2), "documents_max": max(docs),
                    "chars_median": sorted(len(r["_text"]) for r in items)[n // 2],
                    "layouts": dict(sorted(Counter(r["meta"].get("layout", "?") for r in items).items())),
                    "noise_ops": dict(sorted(Counter(op for r in items for op in r["meta"].get("noise_ops", [])).items()))}
    return out


def read_written(pack: str, out_dir: Path) -> tuple[dict, dict[str, list[dict]], list[str]]:
    """The persisted splits as build rows, plus problems found while reading them:
    file hashes and sizes against the manifest, and chat records that disagree
    with their meta rows or with the current system prompt."""
    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    problems, built = [], {}
    for name, want in manifest["sha256"].items():
        if sha256_file(out_dir / name) != want:
            problems.append(f"{name}: SHA-256 differs from the manifest")
    for split, size in manifest["sizes"].items():
        read = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
        chats, metas = read(out_dir / f"{split}.jsonl"), read(out_dir / f"{split}.meta.jsonl")
        if not len(chats) == len(metas) == size:
            problems.append(f"{split}: {len(chats)} chats and {len(metas)} meta rows, manifest says {size}")
        rows = []
        for chat, meta in zip(chats, metas):
            system, user, assistant = (m["content"] for m in chat["messages"])
            if json.loads(assistant) != meta["target"]:
                problems.append(f"{split}: {meta['id']}: assistant target differs from meta target")
            if system != system_prompt(pack, meta["subtask"]):
                problems.append(f"{split}: {meta['id']}: system prompt differs from the current prompt file")
            rows.append({**meta, "_text": user})
        if digest_rows(rows) != manifest["digests"][split]:
            problems.append(f"{split}: row digest differs from the manifest")
        built[split] = rows
    return manifest, built, problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pack", action="append", choices=sorted(PACKS))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--module", action="append", choices=MODULES, help="load only these use-case modules")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--check", action="store_true", help="build in memory and validate, without writing")
    ap.add_argument("--verify-written", action="store_true",
                    help="validate the split files on disk (hashes, sizes, digests, schemas, checks); no build")
    ap.add_argument("--determinism", action="store_true", help="build twice in memory and compare digests")
    args = ap.parse_args(argv)
    packs = sorted(PACKS) if args.all else (args.pack or [])
    if not packs:
        ap.error("give --pack or --all")
    gens, checks = registry(set(packs), args.module)
    failed = False
    for pack in packs:
        missing = [s for s in PACKS[pack] if (pack, s) not in gens]
        if len(missing) == len(PACKS[pack]):
            continue
        if args.verify_written:
            manifest, written, problems = read_written(pack, PACK_DIR / pack / "round3")
            for split, rows in written.items():
                problems += validate_rows(pack, rows, checks)
                problems += [f"{split}: {p}" for p in balance(rows)]
            for p in problems[:40]:
                print(f"  {pack}: {p}")
            print(f"{pack}: written generator {manifest['generator_version']},"
                  f" {sum(len(v) for v in written.values())} items, {len(problems)} problems")
            failed |= bool(problems)
            continue
        built = build_pack(pack, args.seed, gens)
        if args.determinism:
            again = build_pack(pack, args.seed, gens)
            for split in built:
                a, b = digest_rows(built[split]), digest_rows(again[split])
                print(f"{pack} {split}: {'deterministic' if a == b else 'NOT deterministic'} {a[:16]}")
                failed |= a != b
            continue
        problems = []
        for split, rows in built.items():
            problems += validate_rows(pack, rows, checks)
            problems += [f"{split}: {p}" for p in balance(rows)]
        for p in problems[:40]:
            print(f"  {pack}: {p}")
        print(f"{pack}: {sum(len(v) for v in built.values())} items, {len(problems)} problems,"
              f" missing subtasks: {missing or 'none'}")
        failed |= bool(problems) or bool(missing)
        if args.check:
            continue
        out_dir = PACK_DIR / pack / "round3"
        out_dir.mkdir(parents=True, exist_ok=True)
        hashes = {}
        for split, rows in built.items():
            hashes.update(write_split(pack, split, rows, out_dir))
        write_json(out_dir / "manifest.json", {
            "pack": pack, "round": 3, "generator_version": GENERATOR_VERSION, "seed": args.seed,
            "sizes": {s: len(v) for s, v in built.items()},
            "subtask_counts": {s: dict(sorted(Counter(r["subtask"] for r in v).items())) for s, v in built.items()},
            "digests": {s: digest_rows(v) for s, v in built.items()},
            "sha256": hashes, "missing_subtasks": missing, "validation_problems": len(problems),
            "composition": {s: composition(v) for s, v in built.items()},
            "paraphrase": "none: generator 1.0 packets are not paraphrased",
        })
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
