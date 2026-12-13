"""Build the Lab 1 to 3 data packs.

Usage (from data/generators):
    python -m fsi_data.build                 # all packs, default seed
    python -m fsi_data.build --pack a-code   # one pack
    python -m fsi_data.build --out <dir>     # build somewhere else (used by the determinism check)

The test split is generated first, then validation, then train. Any item
whose normalised input was already produced (in any split) is discarded and
regenerated, so splits cannot share an input. In the code packs the train
split first draws items until every taxonomy label has at least one train
example (two when there is room), then fills the rest at random. The same
seed always gives the same files and the same SHA-256 hashes.
"""

from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path

from . import DEFAULT_SEED, GENERATOR_VERSION, UNKNOWN, common, prompts
from .readme import write_readme

PACK_MODULES = {
    "a-extract": "fsi_data.packs.a_extract",
    "a-code": "fsi_data.packs.a_code",
    "b-extract": "fsi_data.packs.b_extract",
    "b-code": "fsi_data.packs.b_code",
}
SPLIT_ORDER = ("test", "val", "train")
FIXED_SIZES = {"val": 100, "test": 300}
REALISTIC_SIZE = 20
MAX_ATTEMPTS = 60


def allocate(total: int, shares: dict[str, float]) -> dict[str, int]:
    """Largest-remainder allocation, stable for equal remainders."""
    keys = sorted(shares)
    raw = {k: total * shares[k] for k in keys}
    out = {k: int(raw[k]) for k in keys}
    rest = total - sum(out.values())
    for k in sorted(keys, key=lambda k: (-(raw[k] - out[k]), k))[:rest]:
        out[k] += 1
    return out


def sweep_order(seed: int, pack: str, subtask: str, labels: list[dict]) -> list[str]:
    """Round-robin over parents so every subset spans the taxonomy."""
    rng = common.derive_rng(seed, pack, subtask, "sweep")
    by_parent: dict[str, list[str]] = {}
    for lab in labels:
        by_parent.setdefault(lab.get("parent", ""), []).append(lab["code"])
    groups = []
    for parent in sorted(by_parent):
        codes = sorted(by_parent[parent])
        rng.shuffle(codes)
        groups.append(codes)
    rng.shuffle(groups)
    order: list[str] = []
    while any(groups):
        for g in groups:
            if g:
                order.append(g.pop(0))
    return order


SWEEP_SET_SIZE = 100
MAX_SWEEP_DRAWS = 200_000


def sweep_set(mod, seed: int, pack: str, subtask: str, name: str, codes: set[str],
              seen: dict[str, str]) -> list[dict]:
    """Fresh items whose gold is inside the subset (or UNKNOWN), same difficulty mix.

    Items are drawn from the normal generator and kept only when the gold code
    is in the subset, so each sweep point has the same number of items. Inputs
    never repeat any split or another sweep set.
    """
    rng = common.derive_rng(seed, pack, subtask, "sweep-set", name)
    diffs = [d for d, k in allocate(SWEEP_SET_SIZE, common.DIFFICULTY_MIX).items() for _ in range(k)]
    rng.shuffle(diffs)
    items, draws = [], 0
    for difficulty in diffs:
        while True:
            draws += 1
            if draws > MAX_SWEEP_DRAWS:
                raise RuntimeError(f"{pack}/{subtask}/{name}: sweep set needs too many draws")
            item = mod.generate_one(rng, subtask, difficulty)
            code = item["target"]["code"]
            key = common.normalise_text(item["input"])
            if (code in codes or code == UNKNOWN) and key not in seen:
                break
        seen[key] = f"sweep-{name}"
        items.append({"subtask": subtask, "difficulty": difficulty, **item})
    return items


MAX_COVERAGE_DRAWS = 50_000


def coverage_need(mod, taxonomies: dict[str, dict], subtask: str, diffs: list[str]) -> dict[str, int]:
    """Train examples each label still needs before random fill (code packs only).

    Every label gets two train examples when the non-missing slots allow it,
    otherwise one. Without this, uniform sampling leaves labels with no train
    example, and the Lab 2 sweep would score gold the model never saw.
    """
    if mod.KIND != "code":
        return {}
    codes = [lab["code"] for lab in taxonomies[mod.TAXONOMY[subtask]]["labels"]]
    slots = sum(1 for d in diffs if d != "missing")
    per = 2 if slots >= 2 * len(codes) else 1
    if slots < len(codes):
        raise RuntimeError(f"{mod.PACK}/{subtask}: {slots} train slots cannot cover {len(codes)} labels")
    return {c: per for c in codes}


def covering_item(mod, rng, pack: str, subtask: str, difficulty: str, need: dict[str, int],
                  seen: dict[str, str]) -> tuple[dict, str]:
    """Draw items until one has a gold code that still needs train examples."""
    for _ in range(MAX_COVERAGE_DRAWS):
        item = mod.generate_one(rng, subtask, difficulty)
        code = item["target"]["code"]
        key = common.normalise_text(item["input"])
        if code in need and key not in seen:
            need[code] -= 1
            if not need[code]:
                del need[code]
            return item, key
    raise RuntimeError(f"{pack}/{subtask}: no {difficulty} item for labels {sorted(need)[:5]}")


def system_prompts(mod, taxonomies: dict[str, dict]) -> tuple[dict[str, str], dict[str, dict]]:
    prompts_by_subtask, schemas = {}, {}
    for subtask in sorted(mod.SUBTASKS):
        if mod.KIND == "extract":
            schemas[subtask] = mod.schema(subtask)
            prompts_by_subtask[subtask] = prompts.extract_prompt(mod.TASK_TEXT[subtask], schemas[subtask])
        else:
            stem = mod.TAXONOMY[subtask]
            labels = taxonomies[stem]["labels"]
            schemas[subtask] = prompts.code_schema([lab["code"] for lab in labels])
            prompts_by_subtask[subtask] = prompts.code_prompt(mod.TASK_TEXT[subtask], stem, labels)
    return prompts_by_subtask, schemas


def train_coverage(mod, taxonomies: dict[str, dict], train: list[dict]) -> dict:
    """Per code subtask: taxonomy size, labels seen in train, lowest count."""
    if mod.KIND != "code":
        return {}
    out = {}
    for subtask in sorted(mod.SUBTASKS):
        codes = [lab["code"] for lab in taxonomies[mod.TAXONOMY[subtask]]["labels"]]
        counts = {c: 0 for c in codes}
        for item in train:
            if item["subtask"] == subtask and item["target"]["code"] in counts:
                counts[item["target"]["code"]] += 1
        out[subtask] = {"labels": len(codes), "labels_in_train": sum(1 for v in counts.values() if v),
                        "min_train_examples": min(counts.values())}
    return out


def chat_record(system: str, user: str, target: dict) -> dict:
    return {"messages": [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
        {"role": "assistant", "content": json.dumps(target, ensure_ascii=False)},
    ]}


def build_pack(pack: str, seed: int, out_root: Path, write_shared: bool = True) -> dict:
    mod = importlib.import_module(PACK_MODULES[pack])
    taxonomies = {}
    if mod.KIND == "code":
        for stem in sorted(set(mod.TAXONOMY.values())):
            taxonomies[stem] = common.load_taxonomy(stem)
    sys_prompts, schemas = system_prompts(mod, taxonomies)

    shared_root = out_root.parent if write_shared else out_root / "_shared"
    prompt_dir = shared_root / "prompts"
    schema_dir = shared_root / "schemas"
    for subtask in sorted(mod.SUBTASKS):
        common.write_text(prompt_dir / f"{pack}.{subtask}.system.txt", sys_prompts[subtask])
        common.write_json(schema_dir / f"{pack}.{subtask}.schema.json", schemas[subtask])

    sizes = {"train": mod.TRAIN_SIZE, **FIXED_SIZES}
    seen: dict[str, str] = {}
    splits: dict[str, list[dict]] = {}
    for split in SPLIT_ORDER:
        per_subtask = allocate(sizes[split], mod.SUBTASKS)
        items: list[dict] = []
        for subtask in sorted(per_subtask):
            n = per_subtask[subtask]
            rng = common.derive_rng(seed, pack, subtask, split)
            diffs = [d for d, k in allocate(n, common.DIFFICULTY_MIX).items() for _ in range(k)]
            rng.shuffle(diffs)
            need = coverage_need(mod, taxonomies, subtask, diffs) if split == "train" else {}
            for difficulty in diffs:
                if need and difficulty != "missing":
                    item, key = covering_item(mod, rng, pack, subtask, difficulty, need, seen)
                    seen[key] = split
                    items.append({"subtask": subtask, "difficulty": difficulty, **item})
                    continue
                for _ in range(MAX_ATTEMPTS):
                    item = mod.generate_one(rng, subtask, difficulty)
                    key = common.normalise_text(item["input"])
                    if key not in seen:
                        break
                else:
                    raise RuntimeError(f"{pack}/{subtask}/{split}: could not make a unique {difficulty} item")
                seen[key] = split
                items.append({"subtask": subtask, "difficulty": difficulty, **item})
        common.derive_rng(seed, pack, split, "order").shuffle(items)
        splits[split] = items

    real = []
    for item in mod.realistic():
        key = common.normalise_text(item["input"])
        if key in seen:
            raise RuntimeError(f"{pack}: realistic item duplicates a synthetic item")
        seen[key] = "realistic"
        meta = {**item.get("meta", {}), "not_human_gold": True, "author": "agent-written stand-in"}
        real.append({**item, "difficulty": "realistic", "meta": meta})
    if len(real) != REALISTIC_SIZE:
        raise RuntimeError(f"{pack}: expected {REALISTIC_SIZE} realistic items, got {len(real)}")
    splits["realistic"] = real

    pack_dir = out_root / pack
    files: dict[str, str] = {}
    counts: dict[str, dict] = {}
    for split in ("train", "val", "test", "realistic"):
        chat, meta_rows = [], []
        for i, item in enumerate(splits[split]):
            item_id = f"{pack}-{split}-{i:04d}"
            chat.append(chat_record(sys_prompts[item["subtask"]], item["input"], item["target"]))
            meta_rows.append({"id": item_id, "pack": pack, "split": split, "subtask": item["subtask"],
                              "difficulty": item["difficulty"], "renderer": item.get("renderer", ""),
                              "target": item["target"], "meta": item.get("meta", {})})
        common.write_jsonl(pack_dir / f"{split}.jsonl", chat)
        common.write_jsonl(pack_dir / f"{split}.meta.jsonl", meta_rows)
        by_sub: dict[str, int] = {}
        by_diff: dict[str, int] = {}
        for item in splits[split]:
            by_sub[item["subtask"]] = by_sub.get(item["subtask"], 0) + 1
            by_diff[item["difficulty"]] = by_diff.get(item["difficulty"], 0) + 1
        counts[split] = {"total": len(splits[split]), "by_subtask": dict(sorted(by_sub.items())),
                         "by_difficulty": dict(sorted(by_diff.items()))}

    sweep = {}
    if mod.KIND == "code":
        test_meta = common.read_jsonl(pack_dir / "test.meta.jsonl")
        for subtask in sorted(mod.SWEEP):
            stem = mod.TAXONOMY[subtask]
            labels = taxonomies[stem]["labels"]
            order = sweep_order(seed, pack, subtask, labels)
            by_code = {lab["code"]: lab for lab in labels}
            for size in mod.SWEEP[subtask]:
                k = len(order) if size == "full" else int(size)
                if k > len(order):
                    continue
                codes = sorted(order[:k])
                name = "full" if size == "full" else f"{k:03d}"
                prompt = prompts.code_prompt(mod.TASK_TEXT[subtask], stem, [by_code[c] for c in codes])
                prompt_rel = f"prompts/{pack}.{subtask}.subset-{name}.system.txt"
                common.write_text(shared_root / prompt_rel, prompt)
                test_ids = [m["id"] for m in test_meta if m["subtask"] == subtask
                            and (m["target"]["code"] in codes or m["target"]["code"] == UNKNOWN)]
                sweep_items = sweep_set(mod, seed, pack, subtask, name, set(codes), seen)
                sub_dir = pack_dir / "label_subsets" / subtask
                common.write_jsonl(sub_dir / f"{name}.jsonl",
                                   [chat_record(prompt, it["input"], it["target"]) for it in sweep_items])
                common.write_jsonl(sub_dir / f"{name}.meta.jsonl", [
                    {"id": f"{pack}-sweep-{subtask}-{name}-{i:04d}", "pack": pack, "split": f"sweep-{name}",
                     "subtask": subtask, "difficulty": it["difficulty"], "renderer": it.get("renderer", ""),
                     "target": it["target"], "meta": it.get("meta", {})} for i, it in enumerate(sweep_items)])
                common.write_json(sub_dir / f"{name}.json", {
                    "pack": pack, "subtask": subtask, "taxonomy": stem, "size": k, "codes": codes,
                    "system_prompt_file": f"data/{prompt_rel}",
                    "sweep_set": f"{name}.jsonl", "sweep_items": len(sweep_items),
                    "frozen_test_ids": test_ids,
                })
                sweep[f"{subtask}/{name}"] = {"size": k, "sweep_items": len(sweep_items),
                                              "frozen_test_items": len(test_ids)}

    for path in sorted(pack_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json" and path.name != "README.md":
            files[path.relative_to(pack_dir).as_posix()] = common.sha256_file(path)
    for subtask in sorted(mod.SUBTASKS):
        for rel in (f"prompts/{pack}.{subtask}.system.txt", f"schemas/{pack}.{subtask}.schema.json"):
            files["../../" + rel] = common.sha256_file(shared_root / rel)
    manifest = {
        "pack": pack, "kind": mod.KIND, "generator_version": GENERATOR_VERSION, "seed": seed,
        "format": "chat JSONL, one {\"messages\": [system, user, assistant]} per line; metadata in <split>.meta.jsonl, same line order",
        "subtasks": dict(sorted(mod.SUBTASKS.items())), "workflow": dict(sorted(mod.WORKFLOW.items())),
        "difficulty_mix": common.DIFFICULTY_MIX, "counts": counts, "label_sweep": sweep,
        "train_label_coverage": train_coverage(mod, taxonomies, splits["train"]),
        "taxonomies": {stem: {"file": f"data/taxonomies/{stem}.json", "labels": len(t["labels"]),
                              "sha256": common.sha256_file(common.TAXONOMY_DIR / f"{stem}.json")}
                       for stem, t in sorted(taxonomies.items())},
        "sha256": files,
    }
    common.write_json(pack_dir / "manifest.json", manifest)
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pack", choices=sorted(PACK_MODULES), action="append")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--out", type=Path, default=common.PACK_DIR)
    args = ap.parse_args(argv)
    out = args.out.resolve()
    write_shared = out == common.PACK_DIR.resolve()
    for pack in args.pack or sorted(PACK_MODULES):
        m = build_pack(pack, args.seed, out, write_shared=write_shared)
        write_readme(out / pack, m)
        c = m["counts"]
        print(f"{pack}: train {c['train']['total']}, val {c['val']['total']}, test {c['test']['total']}, "
              f"realistic {c['realistic']['total']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
