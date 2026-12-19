"""Lab 3B joint rows for the FSI Intake Desk train and validation splits (T104, route (a)).

T91 drew 40 optimizer and 120 development settlement rows with the joint
generator mode (``fsi_data.round3.joint.settlement_joint_row``, O61). The desk
also trains on 3B, so this module draws train and validation rows with the
same generator, the same Q147 rule and the same isolation check, under its own
namespace ``t104-joint|<split>|settlement|<index>|<attempt>`` and seed
20261216. Nothing here reads model output, and the rows are frozen before any
model sees them.

    python -m labs.rle01.fsi_desk.joint3b build    # writes rows and contract; refuses to rewrite them
    python -m labs.rle01.fsi_desk.joint3b verify   # rebuilds in memory and compares bytes

Isolation: every packet must differ from every other row here, from T91's
joint-3b rows and from every non-sealed, non-realistic a-extract and a-code
file (``labs.lab03_agents.joint_rows.ISOLATION_FILES``). Sealed and realistic
files are not opened (O8, O14).
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from labs.lab03_agents import joint_rows, scenario
from labs.lab03_agents.joint_rows import _sha, build, input_identity, joint

from fsi_data.common import derive_rng  # noqa: E402 - path set by joint_rows

ROOT = joint_rows.ROOT
SEED = 20261216
TAG = "t104-joint"
COUNTS = {"train": 64, "validation": 16}
OUT = ROOT / "data" / "packs" / "a-extract" / "joint-3b-t104"
NAMESPACE = TAG + "|<split>|settlement|<index>|<attempt>"
T91_FILES = [f"data/packs/a-extract/joint-3b/{s}.jsonl" for s in ("optimizer", "development")]


def _existing():
    seen, counts = joint_rows.existing_identities()
    for rel in T91_FILES:
        lines = [line for line in (ROOT / rel).read_text(encoding="utf-8").splitlines() if line.strip()]
        seen.update(input_identity(json.loads(line)) for line in lines)
        counts[rel] = len(lines)
    return seen, counts


def draw(existing):
    system = build.system_prompt("a-extract", "settlement")
    seen, out, attempts = set(), {}, Counter()
    for split, count in COUNTS.items():
        rows = []
        for index in range(count):
            item = joint.settlement_joint_row(SEED, TAG, split, "settlement", str(index))
            key = input_identity(build.chat_record(system, item["text"], item["target"]))
            if key in seen or key in existing:
                raise ValueError(f"{split} {index}: packet repeats another row")
            seen.add(key)
            attempts[item["meta"]["joint_attempt"]] += 1
            rows.append({"id": f"joint3b-t104-{split}-{index:04d}", "pack": "a-extract",
                         "split": f"joint-t104-{split}", "subtask": "settlement", "renderer": item["renderer"],
                         "target": item["target"], "code_target": item["code_target"], "meta": item["meta"],
                         "_text": item["text"]})
        out[split] = rows
    skipped = sum(attempt * n for attempt, n in attempts.items())
    return out, {"kept_rows": sum(attempts.values()), "skipped_draws": skipped,
                 "rows_by_attempt": {str(k): v for k, v in sorted(attempts.items())}}


def make():
    existing, isolation_counts = _existing()
    rows, stats = draw(existing)
    problems = joint_rows.validate([r for split in rows.values() for r in split])
    if problems:
        raise ValueError("Joint rows failed validation: " + "; ".join(problems[:10]))
    files = joint_rows.render(rows)
    codes = {split: dict(sorted(Counter(r["code_target"]["code"][0] for r in rs).items())) for split, rs in rows.items()}
    value = {"task": "T104", "route": "(a) joint generator mode built by T91 (O61), reused unchanged",
             "seed": SEED, "namespace": NAMESPACE, "counts": COUNTS,
             "generator": "fsi_data.round3.joint.settlement_joint_row", "generator_version": build.GENERATOR_VERSION,
             "exclusion_rule": joint.JOINT_RULE, "draws": stats, "primary_codes": codes,
             "isolation": {"overlaps": 0, "checked_files": isolation_counts, "not_opened": joint_rows.NOT_OPENED},
             "files": {name: {"sha256": _sha(data), "bytes": len(data)} for name, data in sorted(files.items())}}
    value["contract_sha256"] = _sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    return files, value


def states(split, *, limit=None):
    """Case id -> booking and SSI state for these rows, regenerated with a byte check
    (the same reading as ``scenario.settlement_joint_states`` for T91's rows)."""
    scenario._generators()
    code = joint._BUILD.__code__
    out = {}
    for index, (row, meta) in enumerate(scenario._committed("a-extract", f"joint-3b-t104/{split}")):
        if limit is not None and index >= limit:
            break
        rng = derive_rng(SEED, TAG, split, "settlement", str(index), str(meta["meta"]["joint_attempt"]))
        item, state = scenario._draw(joint.settlement_joint, rng, code, ("sc", "live"))
        if (item["text"], item["target"], item["code_target"]) != (
                row["messages"][1]["content"], meta["target"], meta["code_target"]):
            raise ValueError(f"{meta['id']}: the recorded attempt does not reproduce the committed row")
        sc = state["sc"]
        out[meta["id"]] = {"pset": sc["pset"], "cpty_bic": sc["cpty_bic"], "qty": sc["qty"], "market": sc["market"]}
    return out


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
        for name, data in files.items():
            if (OUT / name).read_bytes() != data:
                raise SystemExit(f"{name} differs from a fresh build")
    print(json.dumps({k: value[k] for k in ("draws", "counts")}, indent=1))


if __name__ == "__main__":
    main()
