"""Build the T92 optimizer split (and its reserve train cases) from labs/mai03/codebases.

Decision D3 (Q112): the optimizer split needs bug sites outside every T79
split, so it comes from new codebases that T79 never used. Rows use T79's
generator 1.3.0 rules unchanged (labs/lab04/r2/build_pack.py: the same system
prompt, ticket wording, unreported defects and row schema), so the agent and
repo_grader 2.0.0 read them exactly like the development split.

Each codebase's bug sites are split by SHA-256 order: half seed the optimizer
tasks, the other half seed reserve train tasks that only the D4 fallback (a
plain RFT on a larger, more varied training set) may use. No site is in both.

    .venv/Scripts/python.exe labs/mai03/build_optimizer.py [--check]
"""
import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R2 = ROOT / "labs" / "lab04" / "r2"
if str(R2) not in sys.path:
    sys.path.insert(0, str(R2))

import build_pack as bp  # noqa: E402
import repo_grader  # noqa: E402

BUILDER_VERSION = "1.0.0"
CODEBASES = HERE / "codebases"
OUT = ROOT / "data" / "packs" / "mai-code-repair-r2" / "hillclimb"
# Tasks per codebase by number of seeded defects (1, 2, 3, 4). The optimizer
# mix follows T79's test mix (2 to 4 defects, no singles) with one more task of
# each size, so two codebases give at least 20 cases. Fixed before any score.
MIX = {"optimizer": (0, 3, 4, 3), "train_reserve": (None, 4, 3, 0)}


def order(key):
    return hashlib.sha256(("t92-mai3:" + key).encode("utf-8")).hexdigest()


def assign_sites(name, bugs):
    ranked = sorted(bugs, key=lambda b: order(name + ":" + b["id"]))
    half = (len(ranked) + 1) // 2
    return {"optimizer": ranked[:half], "train_reserve": ranked[half:]}


def choose(name, split, sites):
    """build_pack.choose with this module's mix and hash key."""
    singles, pairs, triples, quads = MIX[split]
    by_order = sorted(sites, key=lambda b: order(name + ":" + split + ":single:" + b["id"]))
    chosen = [(b,) for b in (by_order if singles is None else by_order[:singles])]
    for size, count in ((2, pairs), (3, triples), (4, quads)):
        combos = sorted(itertools.combinations(sites, size),
                        key=lambda c: order(name + ":" + split + ":" + "+".join(b["id"] for b in c)))
        picked, covered = [], set()
        for combo in combos:
            if len(picked) < count and not {b["id"] for b in combo} <= covered:
                picked.append(combo)
                covered |= {b["id"] for b in combo}
        for combo in combos:
            if len(picked) < count and combo not in picked:
                picked.append(combo)
        chosen += picked
    return chosen


def build(check_only=False):
    rows = {split: [] for split in MIX}
    site_audit = {}
    folders = sorted(p for p in CODEBASES.iterdir() if (p / "bugs.json").exists())
    for folder in folders:
        report = repo_grader.check_codebase(folder)
        if not report["ok"]:
            raise SystemExit(folder.name + " fails its codebase check: " + "; ".join(report["problems"][:5]))
        files, tests, bugs = bp.load_codebase(folder)
        py_reference = {p: s for p, s in files.items() if p.endswith(".py")}
        sites = assign_sites(folder.name, bugs)
        site_audit[folder.name] = {split: [b["id"] for b in group] for split, group in sites.items()}
        for split, group in sites.items():
            for combo in choose(folder.name, split, group):
                buggy = bp.apply_edits(files, combo)
                py_buggy = {p: s for p, s in buggy.items() if p.endswith(".py")}
                failing = sum(1 for o in repo_grader.run_suite(py_buggy, tests) if o != "pass")
                if not failing:
                    raise SystemExit(folder.name + ": composed task passes every test")
                touched = sorted({e["file"] for b in combo for e in b["edits"]})
                changed = sum(repo_grader.changed_lines(py_buggy[p], py_reference[p]) for p in touched)
                task_id = "mai3-" + folder.name + "-" + split[:3] + "-" + "+".join(sorted(b["id"] for b in combo))
                hidden = bp.latent(folder.name, combo)
                rows[split].append({
                    "id": task_id, "codebase": folder.name, "split": split, "n_bugs": len(combo),
                    "bug_ids": [b["id"] for b in combo], "bug_classes": [b["bug_class"] for b in combo],
                    "unreported_bug_ids": [b["id"] for b in hidden],
                    "files_touched": touched, "multi_file": len(touched) > 1,
                    "failing_tests_before_fix": failing, "reference_changed_lines": changed,
                    "messages": [{"role": "system", "content": bp.SYSTEM},
                                 {"role": "user", "content": bp.user_message(bp.ticket(folder.name, combo), buggy)}],
                    "repo_files": py_buggy, "hidden_tests": tests,
                    "reference_patch": {p: py_reference[p] for p in touched},
                    "provenance": "original workshop codebase and seeded defects (T92 optimizer side); not human gold; no third-party code",
                    "generator_version": bp.GENERATOR_VERSION,
                })
    for split in rows:
        rows[split].sort(key=lambda r: order(r["id"]))
    opt_sites = {(r["codebase"], b) for r in rows["optimizer"] for b in r["bug_ids"]}
    reserve_sites = {(r["codebase"], b) for r in rows["train_reserve"] for b in r["bug_ids"]}
    assert not opt_sites & reserve_sites
    summary = {split: {"tasks": len(r), "by_bugs": {k: sum(1 for x in r if x["n_bugs"] == k) for k in (1, 2, 3, 4)},
                       "multi_file": sum(1 for x in r if x["multi_file"]),
                       "by_codebase": {c: sum(1 for x in r if x["codebase"] == c) for c in sorted(site_audit)}}
               for split, r in rows.items()}
    if check_only:
        print(json.dumps(summary, indent=2))
        return summary
    OUT.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for split, items in rows.items():
        text = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in items)
        (OUT / (split + ".jsonl")).write_text(text, encoding="utf-8", newline="\n")
        hashes[split + ".jsonl"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    codebase_hashes = {p.relative_to(CODEBASES).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in sorted(CODEBASES.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}
    manifest = {"builder_version": BUILDER_VERSION, "generator_version": bp.GENERATOR_VERSION,
                "grader_revision": repo_grader.GRADER_REVISION,
                "grader_sha256": hashlib.sha256((R2 / "repo_grader.py").read_bytes()).hexdigest(),
                "system_prompt_sha256": hashlib.sha256(bp.SYSTEM.encode("utf-8")).hexdigest(),
                "mix": {k: list(v) for k, v in MIX.items()}, "splits": summary, "site_assignment": site_audit,
                "files": hashes, "codebase_files": codebase_hashes,
                "note": ("optimizer.jsonl is the Agent Optimizer's search split; train_reserve.jsonl is used only by "
                         "the D4 fallback RFT. Neither shares a bug site or codebase with T79's train, validation "
                         "(calibration) or test (development) splits, or with the sealed split.")}
    (OUT / "optimizer-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="build in memory and print the summary only")
    build(check_only=parser.parse_args().check)
