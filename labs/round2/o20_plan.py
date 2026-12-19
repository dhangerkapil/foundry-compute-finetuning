"""Bind the actual ready O20 hosts before any held-out capture."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from fsi_ft.config import Settings
from fsi_ft.evaluate import canonical_hash
from labs.lab00 import managed_base
from labs.lab00.run_cloud import enabled
from . import run, scoped_eval as ev, scoped_select


def main():
    enabled()
    root = run.ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", type=Path, default=root / "evidence/round2/o20-selection.json")
    parser.add_argument("--authority", type=Path, default=root / "evidence/round2/o20-approval.json")
    parser.add_argument("--id", default="t78-o20-20261213")
    parser.add_argument("--packs", nargs="+", choices=("a-extract", "b-code"), default=["a-extract", "b-code"])
    parser.add_argument("--splits", nargs="+", choices=ev.SPLITS, default=["sealed-v2", "realistic", "test"])
    args = parser.parse_args()
    selection_path, approval_path = args.selection.resolve(), args.authority.resolve()
    if not all(p.is_relative_to(root.resolve()) for p in (selection_path, approval_path)):
        raise ValueError("Plan inputs must belong to this repository")
    selection = scoped_select.check(ev.read(selection_path))
    approval = ev.read(approval_path)
    settings = Settings.load(root / ".env")
    base_path = root / "outputs/round2/scoped-hosting/base/managed.json"
    base = ev.read(base_path)
    base_model = {"deployment": base["name"], "serving": "managed", "model": managed_base.MODEL,
                  "lifecycle_receipt": base_path.relative_to(root).as_posix(), "delete_by": base["delete_by"]}
    base_model["identity"] = ev.live_identity(settings, base_model)
    is_override = approval["id"] == "O20"
    authority_text = approval["text"] if is_override else approval["answer"]
    draft = {"task": "T78", "id": args.id,
             "approval_ref": {"path": approval_path.relative_to(root).as_posix(), "sha256": ev.digest(approval_path)},
             "approval": {"approved_by": approval["approved_by"] if is_override else approval["answered_by"],
                          "status": "approved", "question_id": approval["id"],
                          "scope": authority_text, "answer_sha256": canonical_hash(authority_text),
                          "allow_failed_gate_measurement": approval.get("decision") == "allow_failed_gate_measurement"},
             "selection_ref": {"path": selection_path.relative_to(root).as_posix(), "sha256": ev.digest(selection_path)},
             "splits": args.splits, "packs": {}}
    for pack in args.packs:
        chosen = selection["tracks"][pack[0]]
        path = root / "outputs/round2/scoped-hosting" / pack / "state.json"
        state = ev.read(path)
        tuned = {"deployment": state["name"], "serving": "serverless", "model": chosen["model"],
                 "lifecycle_receipt": path.relative_to(root).as_posix(), "delete_by": state["delete_by"]}
        tuned["identity"] = ev.live_identity(settings, tuned)
        draft["packs"][pack] = {"options": chosen["request_options"],
                               "qualification": "failed_gate_exploratory" if chosen["exploratory"] else "passes_validation_gate",
                               "models": {"base": base_model, "round2": tuned}}
    plan = ev.prepare_plan(draft)
    digest = ev.freeze(plan)
    print(json.dumps({"status": "frozen", "plan_sha256": digest,
                      "path": "evidence/round2/scoped/" + plan["id"] + "/plan.json"}), flush=True)


if __name__ == "__main__":
    main()
