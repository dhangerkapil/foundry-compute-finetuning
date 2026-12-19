"""Lab 3B joint rows: settlement packets with their extraction target and break codes from one draw (T91 step 8a).

Run once from the repository root, before any model sees the rows:
    python -m labs.lab03_agents.joint_rows build     # writes the rows and the contract; refuses to rewrite them
    python -m labs.lab03_agents.joint_rows verify    # rebuilds in memory and compares bytes and hashes

Rows come from ``fsi_data.round3.joint.settlement_joint_row`` (the bound
settlement generator's code path, with its extraction-gold section kept), so
each row has a packet, an extraction target in the round-3 a-extract
settlement schema and a primary and secondary break codes in the a-code
settlement_break schema. Counts are fixed by the plan (F888): 40 optimizer and
120 development rows. Seed 20261215, namespace
``t91-joint|<split>|settlement|<index>|<attempt>``. Rejected-instruction
primary codes are skipped at draw time under the Q147 rule, and the contract
records how many draws that rule skipped.

Isolation: each row's input (the packet, through ``fsi_ft.splits.input_identity``)
must differ from every other joint row and from every row of the a-extract and
a-code train, validation, test, round-2, HC-3 optimizer and HC-4 development
files. The realistic and sealed files are not opened here (O8, O14); their
overlap count is a separate scores-only check run by their reviewer.

Files: ``data/packs/a-extract/joint-3b/{optimizer,development}.jsonl`` (chat
records, extraction target as the answer), ``*.meta.jsonl`` (id, target,
code_target, meta) and ``contract.json``.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT / "harness", ROOT / "data" / "generators"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from fsi_data.round3 import build, joint, settlement  # noqa: E402
from fsi_ft.splits import input_identity  # noqa: E402

SEED = 20261215
COUNTS = {"optimizer": 40, "development": 120}
OUT = ROOT / "data" / "packs" / "a-extract" / "joint-3b"
NAMESPACE = "t91-joint|<split>|settlement|<index>|<attempt>"
# Every non-sealed, non-realistic file of the two packs whose packets the joint rows could repeat.
ISOLATION_FILES = [f"data/packs/{pack}/{rel}" for pack in ("a-extract", "a-code") for rel in (
    "train.jsonl", "val.jsonl", "test.jsonl", "round2/train.jsonl", "round2/val.jsonl", "round2-c/train.jsonl",
    "round2-c/val.jsonl", "round3/train.jsonl", "round3/val.jsonl", "hillclimb/optimizer.jsonl",
    "hc4/development.jsonl")]
NOT_OPENED = "realistic.jsonl, sealed-v2 and sealed-v3 of both packs (O8, O14): overlap counted by their reviewer"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _jsonl(rows) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode("utf-8")


def existing_identities(root: Path = ROOT) -> tuple[set[str], dict[str, int]]:
    seen, counts = set(), {}
    for rel in ISOLATION_FILES:
        path = root / rel
        if not path.exists():
            continue
        lines = [line for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        seen.update(input_identity(json.loads(line)) for line in lines)
        counts[rel] = len(lines)
    return seen, counts


def draw(existing: set[str]) -> tuple[dict[str, list[dict]], dict]:
    """Every joint row, in split order, with the draw statistics the contract records."""
    system = build.system_prompt("a-extract", "settlement")
    seen, out, attempts = set(), {}, Counter()
    for split, count in COUNTS.items():
        rows = []
        for index in range(count):
            item = joint.settlement_joint_row(SEED, "t91-joint", split, "settlement", str(index))
            key = input_identity(build.chat_record(system, item["text"], item["target"]))
            if key in seen or key in existing:
                raise ValueError(f"{split} {index}: packet repeats another row")
            seen.add(key)
            attempts[item["meta"]["joint_attempt"]] += 1
            rows.append({"id": f"joint3b-{split}-{index:04d}", "pack": "a-extract", "split": f"joint-{split}",
                         "subtask": "settlement", "renderer": item["renderer"], "target": item["target"],
                         "code_target": item["code_target"], "meta": item["meta"], "_text": item["text"]})
        out[split] = rows
    skipped = sum(attempt * n for attempt, n in attempts.items())
    return out, {"kept_rows": sum(attempts.values()), "skipped_draws": skipped,
                 "skipped_share": round(skipped / (skipped + sum(attempts.values())), 4),
                 "rows_by_attempt": {str(k): v for k, v in sorted(attempts.items())}}


def validate(rows: list[dict]) -> list[str]:
    from jsonschema import Draft202012Validator
    gens, checks = build.registry(only={"a-extract"}, modules=["settlement"])
    problems = build.validate_rows("a-extract", rows, checks)
    coder = Draft202012Validator(build.schema_of("a-code", "settlement_break"))
    for r in rows:
        problems += [f"{r['id']}: code schema: {e.message[:160]}" for e in coder.iter_errors(r["code_target"])]
        if r["code_target"]["code"][0] in joint.REJECTED_PRIMARY:
            problems.append(f"{r['id']}: rejected-instruction primary code kept")
    return problems


def render(rows_by_split: dict[str, list[dict]]) -> dict[str, bytes]:
    system = build.system_prompt("a-extract", "settlement")
    files = {}
    for split, rows in rows_by_split.items():
        files[f"{split}.jsonl"] = _jsonl(build.chat_record(system, r["_text"], r["target"]) for r in rows)
        files[f"{split}.meta.jsonl"] = _jsonl({k: v for k, v in r.items() if k != "_text"} for r in rows)
    return files


def contract(rows_by_split, stats, files, isolation_counts) -> dict:
    codes = {split: dict(sorted(Counter(r["code_target"]["code"][0] for r in rows).items()))
             for split, rows in rows_by_split.items()}
    sources = ["data/generators/fsi_data/round3/joint.py", "data/generators/fsi_data/round3/settlement.py",
               "data/generators/fsi_data/round3/build.py", "data/prompts/round3/a-extract.settlement.system.txt",
               "data/schemas/round3/a-extract.settlement.schema.json",
               "data/schemas/round3/a-code.settlement_break.schema.json", "labs/lab03_agents/joint_rows.py"]
    value = {
        "task": "T91", "decision": "D2 (Q141), rejected instructions Q147 option A", "seed": SEED,
        "namespace": NAMESPACE, "counts": COUNTS, "generator": "fsi_data.round3.joint.settlement_joint_row",
        "generator_version": build.GENERATOR_VERSION, "distribution": "code-task packet distribution "
        "(settlement._build with code_task=True), not the a-extract pack's",
        "excluded_primary_codes": sorted(joint.REJECTED_PRIMARY), "exclusion_rule": joint.JOINT_RULE,
        "exclusion_reason": "a rejected instruction puts status 'rejected' in the timeline, which the round-3 "
        "a-extract settlement schema cannot express; schema v2 REJECTED because it would change the extraction "
        "contract that T90's adapters and the hash-bound HC-3 and HC-4 contracts use",
        "exclusion_first_check": "23 of 400 draws (5.8%) in the first check (Q147)",
        "draws": stats, "primary_codes": codes,
        "primary_code_count": {split: len(c) for split, c in codes.items()},
        "isolation": {"overlaps": 0, "checked_files": isolation_counts, "not_opened": NOT_OPENED,
                      "identity": "fsi_ft.splits.input_identity (user turns, normalised)"},
        "files": {name: {"sha256": _sha(data), "bytes": len(data)} for name, data in sorted(files.items())},
        "source_sha256": {rel: _sha((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")) for rel in sources},
        "source_hash_policy": "SHA-256 with CRLF normalised to LF", "labels": "Synthetic labels from the "
        "generator's scenario state; ticket gold is rules-derived (D5 = B), not human gold"}
    value["contract_sha256"] = _sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    return value


def make() -> tuple[dict[str, bytes], dict]:
    existing, isolation_counts = existing_identities()
    rows, stats = draw(existing)
    problems = validate([r for split in rows.values() for r in split])
    if problems:
        raise ValueError("Joint rows failed validation: " + "; ".join(problems[:10]))
    files = render(rows)
    return files, contract(rows, stats, files, isolation_counts)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["build", "verify"])
    args = parser.parse_args(argv)
    files, value = make()
    if args.command == "build":
        OUT.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            path = OUT / name
            if path.exists() and path.read_bytes() != data:
                raise SystemExit(f"Refusing to rewrite frozen rows: {path}")
            path.write_bytes(data)
        (OUT / "contract.json").write_bytes((json.dumps(value, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    else:
        written = json.loads((OUT / "contract.json").read_text(encoding="utf-8"))
        for name, data in files.items():
            if (OUT / name).read_bytes() != data or written["files"][name]["sha256"] != _sha(data):
                raise SystemExit(f"{name} differs from a fresh build")
    print(json.dumps({k: value[k] for k in ("draws", "primary_code_count", "files")}, indent=1))


if __name__ == "__main__":
    main()
