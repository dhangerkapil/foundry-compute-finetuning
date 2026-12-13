"""Build the T79 repository code-repair pack from labs/lab04/r2/codebases.

Deterministic: bug sites are assigned to splits by SHA-256 order, so a bug
site and every task that seeds it belong to exactly one split. Codebases are
shared across splits; test tasks seed bug sites that no train or calibration
task contains. Run from the repository root:

    .venv/Scripts/python.exe labs/lab04/r2/build_pack.py [--check]
"""
import argparse
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import repo_grader  # noqa: E402

GENERATOR_VERSION = "1.3.0"
CODEBASES = HERE / "codebases"
OUT = ROOT / "data" / "packs" / "mai-code-repair-r2"
# Tasks per codebase and split, by number of seeded bugs (1, 2, 3, 4); None
# means every site once. Fixed before any model score; calibration may revise
# it only with a new generator version, rebuilding every split, before the
# test split is scored.
# 1.0.0: train (None, 6, 3), validation (1, 2, 1), test (3, 3, 2), 3 calibration
#   sites per codebase. Probe RFT 1 gave the MAI base a Step 0 reward of 0.874
#   (14 of 16) on calibration, above the 0.3 to 0.6 target.
# 1.1.0: release regressions with two to four defects, 4 calibration sites per
#   codebase, and tickets without SPEC section pointers (see ops_text). Probe
#   RFT 2 gave the MAI base a Step 0 reward of 0.749 (15 of 20) on calibration.
# 1.2.0: in every release with two or more defects, one defect (chosen by hash
#   order) is not reported by operations; the ticket says the regression run
#   also fails elsewhere (see latent). Mix and site assignment are unchanged.
#   Probe RFT 3 gave 0.749 (15 of 20) again; every miss was in mtmx or recon.
# 1.3.0: operations report one defect per multi-defect release and the
#   regression run catches the rest (see latent), and tickets drop the
#   ", because <rule>" reasoning clause (see ops_text). Mix and site
#   assignment are unchanged.
MIX = {"train": (None, 6, 4, 0), "validation": (0, 1, 2, 1), "test": (0, 2, 3, 3)}
VALIDATION_SITES = 4

SYSTEM = """You are a software engineer on a financial-services engineering team and you maintain the repository below. An incident ticket lists the symptoms operations reported after a release. A release can also contain defects nobody has reported yet; the ticket says when the regression run fails elsewhere. Find and fix every defect that makes the repository break its specification, SPEC.md. Hidden tests are written from SPEC.md, so follow it exactly, including its conventions, rounding rules and edge cases. A ticket may describe more than one defect, and a defect may span more than one file. Make the smallest correct change: do not refactor, rename, reformat or add features.

Output format: for each file you change, write a line "### FILE: <path>" followed by the complete corrected file in one ```python fenced block. Return only the files you changed. Never return SPEC.md. Explanations are optional and ignored.

The code runs in a restricted Python subset. Allowed: imports of the repository's own modules (absolute, "from pkg.module import name"), datetime (date, timedelta), decimal (Decimal and ROUND_* constants) and math (floor, ceil, isclose); module-level constants and functions; assignment, if/elif/else, for, while, break, continue, return, pass; comprehensions; f-strings with constant format specs; the builtins abs, min, max, sum, len, int, float, str, bool, round, ord, chr, divmod, sorted, reversed, enumerate, zip, all, any, range, list, tuple, set, dict and isinstance; common str, list, dict and set methods; date and Decimal methods. Not allowed: classes, lambda, try/except/raise, with, global, yield, decorators, *args/**kwargs, type annotations, % or .format() string formatting, print, other imports, and key= arguments to sorted, min or max."""


def sha_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def order(key):
    return hashlib.sha256(("t79-r2:" + key).encode("utf-8")).hexdigest()


def load_codebase(folder):
    repo = folder / "repo"
    files = {p.relative_to(repo).as_posix(): p.read_text(encoding="utf-8")
             for p in sorted(repo.rglob("*")) if p.is_file() and p.suffix in (".py", ".md")}
    tests = json.loads((folder / "tests.json").read_text(encoding="utf-8"))
    bugs = json.loads((folder / "bugs.json").read_text(encoding="utf-8"))
    return files, tests, bugs


def assign_sites(name, bugs):
    ranked = sorted(bugs, key=lambda b: order(name + ":" + b["id"]))
    n = len(ranked)
    n_test, n_val = round(n / 3), VALIDATION_SITES
    return {"test": ranked[:n_test], "validation": ranked[n_test:n_test + n_val],
            "train": ranked[n_test + n_val:]}


def choose(name, split, sites):
    singles, pairs, triples, quads = MIX[split]
    chosen = []
    by_order = sorted(sites, key=lambda b: order(name + ":" + split + ":single:" + b["id"]))
    chosen += [(b,) for b in (by_order if singles is None else by_order[:singles])]
    for size, count in ((2, pairs), (3, triples), (4, quads)):
        combos = sorted(itertools.combinations(sites, size),
                        key=lambda c: order(name + ":" + split + ":" + "+".join(b["id"] for b in c)))
        picked, covered = [], set()
        # Cover sites not yet seen in this size first, then fill by hash order.
        for combo in combos:
            if len(picked) < count and not {b["id"] for b in combo} <= covered:
                picked.append(combo)
                covered |= {b["id"] for b in combo}
        for combo in combos:
            if len(picked) < count and combo not in picked:
                picked.append(combo)
        chosen += picked
    return chosen


def apply_edits(files, bugs):
    out = dict(files)
    for bug in bugs:
        for edit in bug["edits"]:
            if out[edit["file"]].count(edit["find"]) != 1:
                raise ValueError(bug["id"] + ": find text not unique after composition")
            out[edit["file"]] = out[edit["file"]].replace(edit["find"], edit["replace"])
    return out


def ops_text(text):
    """An operations ticket as operations staff write it: the symptom, an
    example and the expected result, but no SPEC section numbers. Generator
    1.0.0 passed the authors' SPEC pointers through, which told the model
    where to look; real tickets come from people who do not know the
    specification's numbering. Generator 1.3.0 also drops the ", because
    <rule>" clause: operations report the figure they expected, not the
    convention behind it."""
    text = re.sub(r" and SPEC [0-9][0-9.]* say ", " says ", text)
    text = re.sub(r"where SPEC [0-9][0-9.]* gives ", "where the paying agent's schedule has ", text)
    text = re.sub(r", SPEC [0-9][0-9.]* says ([^.;]+)", r", the expected figure is \1", text)
    text = re.sub(r"\s*\((?:see )?SPEC [0-9][^)]*\)", "", text)
    text = re.sub(r",? (?:per|under|as|see) SPEC [0-9][0-9.]*", "", text)
    text = re.sub(r", because [^.;]+", "", text)
    text = re.sub(r"(should [^.;]*?) because [^.;]+", r"\1", text)
    kept = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        clauses = [c for c in sentence.split("; ") if not re.search(r"\bSPEC\b", c)]
        if clauses:
            joined = "; ".join(clauses).rstrip(" ,;:")
            kept.append(joined if joined[-1] in ".!?" else joined + ".")
    if not kept or "SPEC" in " ".join(kept):
        raise ValueError("ticket text needs a manual SPEC pointer rule: " + text[:80])
    return " ".join(kept)


def latent(name, combo):
    """The defects in a multi-defect release that operations have not reported.

    A release that breaks several things rarely has every break reported at
    once: operations notice the symptom that reaches them first, and the
    nightly regression run catches the rest. Generator 1.2.0 left one defect
    out of the ticket; 1.3.0 reports one defect and leaves out all the
    others. The reported defect is chosen by hash order, never by any
    model's result."""
    if len(combo) < 2:
        return []
    key = name + ":reported:" + "+".join(x["id"] for x in combo) + ":"
    reported = min(combo, key=lambda b: order(key + b["id"]))
    return [b for b in combo if b is not reported]


def ticket(name, combo):
    number = int(order(name + ":ticket:" + "+".join(b["id"] for b in combo))[:6], 16) % 90000 + 10000
    lines = ["Incident INC-" + str(number) + " (" + name + ")", ""]
    hidden = latent(name, combo)
    reported = [b for b in combo if b not in hidden]
    if len(reported) == 1:
        lines.append(("Operations raised this symptom after the last release: " if hidden else "")
                     + ops_text(reported[0]["ticket"]))
    else:
        lines.append("Operations raised these symptoms after the last release:")
        for i, bug in enumerate(reported, 1):
            lines.append(str(i) + ". " + ops_text(bug["ticket"]))
    if hidden:
        lines += ["", "The nightly regression run on this release also fails outside "
                      + ("this symptom. " if len(reported) == 1 else "these symptoms. ")
                      + "Nobody has triaged those failures yet."]
    return "\n".join(lines)


def user_message(text, files):
    parts = [text, "", "Repository files:", ""]
    for path in sorted(files, key=lambda p: (p != "SPEC.md", p)):
        fence = "```markdown" if path.endswith(".md") else "```python"
        parts += ["### FILE: " + path, fence, files[path].rstrip("\n"), "```", ""]
    return "\n".join(parts)


def build(check_only=False):
    rows = {"train": [], "validation": [], "test": []}
    site_audit = {}
    for folder in sorted(p for p in CODEBASES.iterdir() if (p / "bugs.json").exists()):
        report = repo_grader.check_codebase(folder)
        if not report["ok"]:
            raise SystemExit(folder.name + " fails its codebase check: " + "; ".join(report["problems"][:5]))
        files, tests, bugs = load_codebase(folder)
        py_reference = {p: s for p, s in files.items() if p.endswith(".py")}
        sites = assign_sites(folder.name, bugs)
        site_audit[folder.name] = {split: [b["id"] for b in group] for split, group in sites.items()}
        for split, group in sites.items():
            for combo in choose(folder.name, split, group):
                buggy = apply_edits(files, combo)
                py_buggy = {p: s for p, s in buggy.items() if p.endswith(".py")}
                outcomes = repo_grader.run_suite(py_buggy, tests)
                failing = sum(1 for o in outcomes if o != "pass")
                if not failing:
                    raise SystemExit(folder.name + ": composed task passes every test")
                touched = sorted({e["file"] for b in combo for e in b["edits"]})
                changed = sum(repo_grader.changed_lines(py_buggy[p], py_reference[p]) for p in touched)
                task_id = "r2-" + folder.name + "-" + split[:3] + "-" + "+".join(sorted(b["id"] for b in combo))
                text = ticket(folder.name, combo)
                hidden = latent(folder.name, combo)
                rows[split].append({
                    "id": task_id, "codebase": folder.name, "split": split, "n_bugs": len(combo),
                    "bug_ids": [b["id"] for b in combo], "bug_classes": [b["bug_class"] for b in combo],
                    "unreported_bug_ids": [b["id"] for b in hidden],
                    "files_touched": touched, "multi_file": len(touched) > 1,
                    "failing_tests_before_fix": failing, "reference_changed_lines": changed,
                    "messages": [{"role": "system", "content": SYSTEM},
                                 {"role": "user", "content": user_message(text, buggy)}],
                    "repo_files": py_buggy, "hidden_tests": tests,
                    "reference_patch": {p: py_reference[p] for p in touched},
                    "provenance": "original workshop codebase and seeded defects; not human gold; no third-party code",
                    "generator_version": GENERATOR_VERSION,
                })
    for split in rows:
        rows[split].sort(key=lambda r: order(r["id"]))
    train_sites = {(r["codebase"], b) for r in rows["train"] for b in r["bug_ids"]}
    val_sites = {(r["codebase"], b) for r in rows["validation"] for b in r["bug_ids"]}
    test_sites = {(r["codebase"], b) for r in rows["test"] for b in r["bug_ids"]}
    assert not (train_sites & test_sites) and not (val_sites & test_sites) and not (train_sites & val_sites)
    summary = {split: {"tasks": len(r), "by_bugs": {k: sum(1 for x in r if x["n_bugs"] == k) for k in (1, 2, 3, 4)},
                       "multi_file": sum(1 for x in r if x["multi_file"]),
                       "by_codebase": {c: sum(1 for x in r if x["codebase"] == c) for c in sorted(site_audit)}}
               for split, r in rows.items()}
    if check_only:
        print(json.dumps(summary, indent=2))
        return summary
    if (OUT / "manifest.json").exists() and json.loads((OUT / "manifest.json").read_text(encoding="utf-8")).get("frozen"):
        raise SystemExit("The pack is frozen; a rebuild would rewrite the frozen test split. Use --check.")
    OUT.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for split, items in rows.items():
        text = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in items)
        (OUT / (split + ".jsonl")).write_text(text, encoding="utf-8", newline="\n")
        hashes[split + ".jsonl"] = sha_text(text)
    codebase_hashes = {p.relative_to(CODEBASES).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in sorted(CODEBASES.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}
    manifest = {"generator_version": GENERATOR_VERSION, "grader_revision": repo_grader.GRADER_REVISION,
                "grader_sha256": hashlib.sha256((HERE / "repo_grader.py").read_bytes()).hexdigest(),
                "mix": {k: list(v) for k, v in MIX.items()}, "system_prompt_sha256": sha_text(SYSTEM),
                "splits": summary, "site_assignment": site_audit, "files": hashes,
                "codebase_files": codebase_hashes,
                "note": "validation.jsonl is the calibration split; test.jsonl is frozen once hashed and becomes the RFT validation file."}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=2))
    return summary


def freeze(evidence):
    """Freeze the splits after calibration: verify every split still has its
    built hash, then record the freeze in manifest.json. From then on the
    test split is never edited, rebuilt or used for any choice."""
    from datetime import UTC, datetime
    path = OUT / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("frozen"):
        raise SystemExit("Already frozen at " + manifest["frozen"]["at"])
    if manifest["generator_version"] != GENERATOR_VERSION:
        raise SystemExit("manifest.json was built by another generator version; rebuild first")
    for name, digest in manifest["files"].items():
        if hashlib.sha256((OUT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(name + " differs from its built hash")
    manifest["frozen"] = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "generator_version": GENERATOR_VERSION,
                          "files": dict(manifest["files"]), "calibration_evidence": evidence,
                          "rule": "No edit, rebuild or selection on test.jsonl after this point (O8)."}
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(manifest["frozen"], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="validate and summarise without writing")
    parser.add_argument("--freeze", metavar="EVIDENCE", help="freeze the built splits, citing the calibration evidence")
    args = parser.parse_args()
    if args.freeze:
        freeze(args.freeze)
    else:
        build(args.check)
