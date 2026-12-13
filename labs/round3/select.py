"""Publish the registered validation-only choice after each full epoch grid.

No cloud requests or held-out readers are used. Successful training needs a
complete first-answer candidate receipt; terminal training failures stay in
the grid. A failed capture can never masquerade as failed training.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from fsi_ft.data import hash_file
from labs.lab00.run_cloud import enabled
from labs.round3 import evaluate, train

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ("labs/round3/select.py", "labs/round3/evaluate.py",
           "labs/round3/score.py", "harness/fsi_ft/stats.py")


def candidate_for(pack, epoch, *, root=ROOT):
    cid = train.candidate_id(pack, epoch)
    folder = root / "evidence/round3/training" / cid
    status_path = folder / "status.json"
    if not status_path.is_file():
        raise ValueError("Registered training candidate has no terminal receipt: " + cid)
    status = train.read(status_path)
    evaluate.require_completed_training(status, candidate_id=cid)
    target = root / "evidence/round3/validation" / cid / "candidate.json"
    if status.get("status") == "succeeded":
        if not target.is_file():
            raise ValueError("Successful training has incomplete validation: " + cid)
        result = train.read(target)
        if result.get("status") != "complete":
            raise ValueError("Successful training cannot use a failed-candidate receipt")
        return result
    if status.get("status") != "failed":
        raise ValueError("Training is not terminal: " + cid)
    reference = {"path": status_path.relative_to(root).as_posix(),
                 "sha256": hash_file(status_path)}
    result = evaluate.build_candidate(pack=pack, epochs=epoch,
        job_id=status.get("id"), model=status.get("fine_tuned_model"),
        records=[], responses=[], raw_references=[], root=root, status="failed",
        failure={"type": "TerminalTrainingFailure", "status": status["status"]},
        failure_reference=reference)
    evaluate.write_candidate(target, result)
    return result


def publish(packs=None, *, root=ROOT, enable_check=enabled):
    enable_check(root)
    packs = list(evaluate.PACKS if packs is None else packs)
    if not packs or len(set(packs)) != len(packs) or any(p not in evaluate.PACKS for p in packs):
        raise ValueError("Choose unique registered packs")
    # Check before any result reads; changing source requires a new reviewed
    # implementation commit, never a silent ranking change after results.
    commits = {name: train.committed_bytes(root / name) for name in SOURCES}
    hashes = {name: hash_file(root / name) for name in SOURCES}
    candidates = [candidate_for(pack, epoch, root=root) for pack in sorted(packs) for epoch in (1, 2, 3)]
    selection = evaluate.select_candidates(candidates, root=root)
    if any(hash_file(root / name) != sha for name, sha in hashes.items()):
        raise ValueError("Selection implementation changed during scoring")
    suffix = "all" if set(packs) == set(evaluate.PACKS) else "--".join(sorted(packs))
    path = root / "evidence/round3/selection" / (suffix + ".json")
    evaluate.write_candidate(path, selection)
    reference = {"path": path.relative_to(root).as_posix(), "sha256": hash_file(path)}
    receipt = {"task": "T83", "selection_reference": reference,
        "source_hashes": hashes, "implementation_commits": commits,
        "packs": sorted(packs), "heldout_opened": False,
        "note": "Validation-only selection. fallback_required needs a costed committed LR0.1 amendment."}
    evaluate.write_candidate(path.with_name(path.stem + "-publication.json"), receipt)
    return reference, selection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", action="append", choices=evaluate.PACKS)
    args = parser.parse_args()
    try:
        reference, result = publish(args.pack)
        print(json.dumps({"selection_reference": reference,
            "packs": {p: {"status": v["status"], "candidate": v["selected_candidate_id"]}
                      for p, v in result["selections"].items()}}))
    except Exception as error:
        print(json.dumps({"task": "T83", "action": "validation-selection",
                          "error_type": type(error).__name__}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
