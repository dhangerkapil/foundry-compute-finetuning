"""Create the final-admission receipt from the entire recorded pilot grid.

No held-out data or caller-supplied scores enter selection. Captured first
samples are rescored against the pinned validation records before selection.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.round2 import evaluate, run
from labs.round2.model_identity import training_model_matches
from labs.lab00.run_cloud import save, stamp


def validation_candidate(spec, pack, epochs, options, *, root=run.ROOT):
    cid = run.candidate_id(pack, epochs)
    key = f"{cid}-{options['reasoning_effort']}-8192"
    public = root / "evidence/round2"
    if (public / "training" / cid / "operational-cancellation.json").exists():
        raise ValueError("Operational training cancellation requires explicit disposition before selection")
    status_path = public / "training" / cid / "status.json"
    status = run.read(status_path)
    admission = run.read(public / "training" / cid / "submit.json")
    expected_hp = {"n_epochs": epochs, "learning_rate_multiplier": spec["learning_rate_multiplier"]}
    if (admission.get("candidate_id") != cid or admission.get("pack") != pack or
            admission.get("hyperparameters") != expected_hp or
            status.get("id") != admission["response"]["id"] or
            status.get("training_file") != admission["training_file"] or
            status.get("validation_file") != admission["validation_file"] or
            not training_model_matches(spec["model"], admission["response"].get("model"), status.get("model")) or
            admission["recipe_sha256"] != hash_file(public / "recipe.json")):
        raise ValueError("Pilot status differs from its exact recipe/admission")
    candidate = {"candidate_id": key, "pack": pack, "epochs": epochs,
                 "learning_rate_multiplier": spec["learning_rate_multiplier"],
                 "request_options": options, "job_id": status["id"],
                 "data_variant": spec["variant"], "rows": []}
    if status["status"] in {"cancelled", "canceled"}:
        raise ValueError("Operational training interruption requires explicit disposition before selection")
    if status["status"] == "failed":
        return {**candidate, "status": "failed"}
    if status["status"] != "succeeded" or not status.get("fine_tuned_model"):
        raise ValueError("Selection waits for every predeclared training job")
    path = public / pack / "validation" / (key + ".json")
    captured = run.read(path)
    contract = captured["contract"]
    records = evaluate.load_records(pack, "val", variant=spec["variant"], root=root)
    if (captured.get("complete") is not True or captured.get("selection_eligible") is not True or
            contract.get("pack") != pack or contract.get("split") != "val" or
            contract.get("key") != key or contract.get("n") != 200 or
            contract.get("variant") != spec["variant"] or contract.get("options") != options or
            contract.get("samples_per_item") != 1 or contract.get("limit") is not None or
            contract.get("source_sha256") != records[0]["source_sha256"] or
            contract.get("records_sha256") != canonical_hash(records) or
            contract.get("identity", {}).get("model", {}).get("name") != status["fine_tuned_model"] or
            contract.get("identity", {}).get("account_sha256") != admission["account_sha256"] or
            captured.get("contract_sha256") != canonical_hash(contract) or
            captured.get("rows_sha256") != canonical_hash(captured["rows"])):
        raise ValueError("Pilot validation is incomplete, changed, or belongs to another request/model")
    by_id = {row["id"]: row for row in captured["rows"]}
    if len(by_id) != 200 or len(captured["rows"]) != 200 or set(by_id) != {r["id"] for r in records}:
        raise ValueError("Pilot validation must cover every frozen validation identity exactly once")
    rows = []
    for record in records:
        row = by_id[record["id"]]
        if any(row.get(k) != v for k, v in record.items()):
            raise ValueError("Captured row differs from the approved validation record")
        if len(row["samples"]) != 1:
            raise ValueError("Pilot selection requires exactly one first-attempt sample per item")
        rows.append(evaluate.score_samples(record, row["samples"], pack.split("-", 1)[1]))
    return {**candidate, "status": "complete", "rows": rows,
            "validation_path": path.relative_to(root).as_posix(),
            "validation_file_sha256": hash_file(path)}


def build(*, root=run.ROOT, resamples=2000):
    public = root / "evidence/round2"
    spec = run.read(public / "recipe.json")
    if spec.get("variant") != "round2" or spec.get("epochs") != [1, 2, 3]:
        raise ValueError("Selection requires the frozen build A three-epoch experiment")
    result = {"schema_version": 1, "task": "T78", "status": "selected",
              "recipe_sha256": hash_file(public / "recipe.json"), "selection_split": "val",
              "tracks": {}, "reports": {}, "validation_inputs": {}}
    for pack in run.PILOTS:
        candidates = [validation_candidate(spec, pack, ep, options, root=root)
                      for ep in spec["epochs"] for options in spec["request_candidates"]]
        records = evaluate.load_records(pack, "val", root=root)
        report = evaluate.select_candidate(candidates, [r["id"] for r in records], resamples=resamples)
        result["reports"][pack] = report
        for candidate in candidates:
            if candidate["status"] == "complete":
                result["validation_inputs"][candidate["validation_path"]] = candidate["validation_file_sha256"]
        if report["status"] != "selected":
            result["status"] = "no_eligible_candidate"
            continue
        selected = next(c for c in candidates if c["candidate_id"] == report["selected_candidate_id"])
        selected_report = next(r for r in report["runs"] if r["candidate_id"] == selected["candidate_id"])
        result["tracks"][pack[0]] = {**selected_report,
            "validation_path": selected["validation_path"],
            "validation_file_sha256": selected["validation_file_sha256"]}
    result["selection_sha256"] = canonical_hash(result)
    return result


def check(receipt, *, root=run.ROOT):
    """Rebuild selection from raw validation evidence, not a hand-written file."""
    if (not isinstance(receipt, dict) or receipt.get("status") != "selected"
            or receipt.get("recipe_sha256") != hash_file(root / "evidence/round2/recipe.json")
            or set(receipt.get("tracks", {})) != {"a", "b"}):
        raise ValueError("Selection is incomplete or belongs to a different frozen recipe")
    if receipt != build(root=root):
        raise ValueError("Selection differs from the reproducible validation-only writer")
    if receipt["status"] != "selected" or set(receipt["tracks"]) != {"a", "b"}:
        raise ValueError("No complete two-track valid selection exists")


def write(*, root=run.ROOT):
    result = build(root=root)
    path = root / "evidence/round2/selection.json"
    if path.exists() and run.read(path) != result:
        raise ValueError("Refusing to overwrite frozen selection")
    save(path, result)
    return result


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    result = write()
    print({"status": result["status"], "selection_sha256": result["selection_sha256"],
           "selected": {k: v["candidate_id"] for k, v in result["tracks"].items()}})


if __name__ == "__main__":
    main()
