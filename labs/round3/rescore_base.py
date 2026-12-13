"""Rescore the untuned-base round-3 validation run from its cached completions.

No cloud calls. labs.round3.base_val cached every raw completion of the bounded
deployment before parsing (outputs/round3/responses/base-managed). This module
applies the current scorer (labs/round3/score.py) to the current validation
split and records the split build each result file scored: generator version,
the manifest's val.jsonl SHA-256 and the git commit of the split. An item whose
input changed after the run has no cached completion; it is listed under
"unmatched" and left out of the aggregates, never guessed.

    python -m labs.round3.rescore_base --name fsi-lab01-r3base-82b
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess

from fsi_ft.evaluate import parse_json_object
from labs.lab00.run_cloud import save, stamp
from labs.round3.base_val import EVIDENCE, LOCAL, PACKS, load_val, schema
from labs.round3.score import aggregate, score_item

ROOT = Path(__file__).resolve().parents[2]


def cached(name: str) -> dict[str, dict]:
    """Raw completion envelopes of one deployment, keyed by their messages."""
    index: dict[str, dict] = {}
    for path in sorted((LOCAL / "responses/base-managed").glob("*.json")):
        envelope = json.loads(path.read_text(encoding="utf-8"))
        contract = envelope.get("contract", {})
        if contract.get("deployment") == name:
            index[json.dumps(contract["messages"], sort_keys=True)] = envelope
    return index


def output_of(envelope: dict) -> tuple[str, str | None, int | None]:
    raw = envelope["raw_response"]
    choices = raw.get("choices")
    if not isinstance(choices, list) or not choices:
        return "", "ValueError: completion omitted choices", None
    content = choices[0].get("message", {}).get("content")
    tokens = (raw.get("usage") or {}).get("completion_tokens")
    if content is None:
        return "", None, tokens
    if not isinstance(content, str):
        return "", "ValueError: completion content is not text", tokens
    return content, None, tokens


def build_of(pack: str) -> dict:
    folder = ROOT / "data/packs" / pack / "round3"
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    val = folder / "val.jsonl"
    rel = val.relative_to(ROOT).as_posix()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=ROOT,
                           capture_output=True, text=True, check=True).stdout.strip()
    commit = subprocess.run(["git", "log", "-1", "--format=%H", "--", rel], cwd=ROOT,
                            capture_output=True, text=True, check=True).stdout.strip()
    sha = manifest["sha256"]
    sha = sha if isinstance(sha, dict) else json.loads(sha.replace("'", '"'))
    return {"generator_version": manifest["generator_version"],
            "val_jsonl_sha256": hashlib.sha256(val.read_bytes()).hexdigest(),
            "manifest_val_jsonl_sha256": sha["val.jsonl"],
            "val_commit": None if dirty else commit,
            "val_uncommitted": bool(dirty)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--name", required=True, help="the bounded deployment whose cached completions are rescored")
    ap.add_argument("--pack", action="append", choices=PACKS)
    args = ap.parse_args()
    index = cached(args.name)
    for pack in args.pack or PACKS:
        path = EVIDENCE / f"{pack}-val.json"
        old = json.loads(path.read_text(encoding="utf-8"))
        if old.get("serving", "").split()[-1] != args.name:
            raise SystemExit(f"{path} was not produced by {args.name}")
        scored, unmatched = [], []
        for chat, meta in load_val(pack):
            envelope = index.get(json.dumps(chat["messages"][:2], sort_keys=True))
            if envelope is None:
                unmatched.append(meta["id"])
                continue
            output, error, tokens = output_of(envelope)
            pred = parse_json_object(output) if output else None
            valid = bool(pred) and not list(schema(pack, meta["subtask"]).iter_errors(pred))
            s = score_item(pred if isinstance(pred, dict) else None, meta["target"])
            scored.append({"id": meta["id"], "subtask": meta["subtask"], "schema_valid": valid, "error": error,
                           "completion_tokens": tokens, **s})
        by_sub = defaultdict(list)
        for s in scored:
            by_sub[s["subtask"]].append(s)
        value = {k: old[k] for k in ("task", "pack", "split", "model", "serving", "options", "started", "finished")}
        value.update({
            "build": build_of(pack),
            "rescored": {"at": stamp(), "by": "labs.round3.rescore_base (cached completions, no cloud calls)",
                         "scorer": "labs/round3/score.py: invalid output or a missing or non-list field scores "
                                   "0 row F1, even against an empty gold list (F531)",
                         "unmatched": unmatched},
            "items": len(scored),
            "errors": sum(1 for s in scored if s["error"]),
            "schema_valid_share": round(sum(s["schema_valid"] for s in scored) / len(scored), 4),
            "overall": aggregate(scored),
            "overall_excluding_errors": aggregate([s for s in scored if not s["error"]]),
            "by_subtask": {k: aggregate(v) for k, v in sorted(by_sub.items())},
            "per_item": scored,
            "note": old["note"]})
        save(path, value)
        print(json.dumps({"pack": pack, "items": len(scored), "unmatched": len(unmatched),
                          "overall": value["overall"]}), flush=True)


if __name__ == "__main__":
    main()
