"""Validation-only selection for the O20 two-pilot measurement.

The original recipe and canonical selection remain unchanged. A failed
quality gate stays failed even when the lead separately permits measurement.
This module never loads a held-out set or makes a cloud call.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path
import re

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from fsi_ft.stats import paired_bootstrap
from labs.round2 import evaluate, infer, run, select
from labs.round2.model_identity import training_model_matches

A3 = "a-extract-e3-lr03"


def selected_packs(packs):
    if (not isinstance(packs, (tuple, list)) or not packs or any(not isinstance(pack, str) for pack in packs)
            or len(set(packs)) != len(packs)
            or set(packs) - set(run.PILOTS)):
        raise ValueError("Select one or both distinct O20 pilot packs")
    return [pack for pack in run.PILOTS if pack in packs]


def _bound(root, relative, digest):
    path = (root / str(relative)).resolve()
    if (not path.is_relative_to(root.resolve()) or not path.is_file()
            or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or hash_file(path) != digest):
        raise ValueError("Receipt path or SHA-256 binding is invalid")
    return run.read(path), {"path": path.relative_to(root).as_posix(), "sha256": digest}


def _approval(root, path, digest):
    if path is None and digest is None:
        return None
    value, binding = _bound(root, path, digest)
    if (value.get("id") != "Q64" or value.get("task") != "T78"
            or value.get("status") != "answered" or value.get("answered_by") != "copilot"
            or value.get("decision") != "allow_failed_gate_measurement"
            or not isinstance(value.get("answer"), str) or not value["answer"].strip()):
        raise ValueError("Exploratory measurement requires the explicit answered Q64 receipt")
    return {**binding, "question_id": "Q64", "decision": value["decision"],
            "answered_by": "copilot"}


def _a3_disposition(root, path, digest):
    if path is None and digest is None:
        return None
    value, binding = _bound(root, path, digest)
    if (value.get("task") != "T78" or value.get("candidate_id") != A3
            or value.get("status") != "not_evaluated"
            or not isinstance(value.get("reason"), str) or not value["reason"].strip()
            or not isinstance(value.get("job_id"), str) or not re.fullmatch(r"J[1-9][0-9]*", value["job_id"])
            or not isinstance(value.get("evidence"), dict) or not value["evidence"]):
        raise ValueError("A3 needs an explicit bounded-attempt not_evaluated disposition")
    evidence = [_bound(root, name, sha)[1] for name, sha in sorted(value["evidence"].items())]
    return {**binding, "status": "not_evaluated", "reason": value["reason"],
            "job_id": value["job_id"], "evidence": evidence}


def _artifact(root, pack, epochs, spec):
    cid = run.candidate_id(pack, epochs)
    folder = root / "evidence/round2/training" / cid
    status, admission = run.read(folder / "status.json"), run.read(folder / "submit.json")
    if status.get("status") != "succeeded" or not status.get("fine_tuned_model"):
        raise ValueError("O20 candidates must bind the original successful training artifact")
    if (status.get("id") != admission.get("response", {}).get("id")
            or admission.get("candidate_id") != cid or admission.get("pack") != pack
            or admission.get("recipe_sha256") != hash_file(root / "evidence/round2/recipe.json")
            or admission.get("hyperparameters") != {"n_epochs": epochs, "learning_rate_multiplier": spec["learning_rate_multiplier"]}
            or status.get("training_file") != admission.get("training_file")
            or status.get("validation_file") != admission.get("validation_file")
            or not training_model_matches(spec["model"], admission.get("response", {}).get("model"), status.get("model"))):
        raise ValueError("Training status/admission identity differs from the frozen recipe")
    return {"training_status": "succeeded", "model": status["fine_tuned_model"],
            "training_job_id": status["id"], "training_status_sha256": hash_file(folder / "status.json"),
            "training_admission_sha256": hash_file(folder / "submit.json")}


def _details(candidate, root):
    if candidate["status"] != "complete":
        return {}
    summary = evaluate.summarize(candidate["rows"], candidate["pack"].split("-", 1)[1])
    capture = run.read(root / candidate["validation_path"])
    metric = "field_f1" if candidate["pack"].endswith("extract") else "accuracy"
    return {"empty_n": summary["empty_n"], "request_error_n": summary["request_error_n"],
            "invalid_n": summary["invalid_n"], "invalid_rate": summary["invalid_rate"],
            "primary_metric": metric, "primary_value": summary[metric],
            "exact_match": sum(row["correct"] for row in candidate["rows"]) / len(candidate["rows"]),
            "validation_n": summary["n"], "validation_path": candidate["validation_path"],
            "validation_file_sha256": candidate["validation_file_sha256"],
            "contract_sha256": capture["contract_sha256"], "rows_sha256": capture["rows_sha256"],
            "source_sha256": capture["contract"]["source_sha256"],
            "identity": capture["contract"]["identity"]}


def _exploratory_rank(candidates, strict_report, *, resamples):
    """Reuse the registered ranking, changing only admission to its ranking pool.

    Raw rows, correctness, invalid flags and strict eligibility are unchanged.
    No exploratory winner is described as passing the quality gate.
    """
    reports = deepcopy([r for r in strict_report["runs"] if r["status"] == "complete"])
    if not reports:
        raise ValueError("No complete A validation candidate exists for measurement")
    by_id = {candidate["candidate_id"]: candidate for candidate in candidates}
    effort = lambda row: {"medium": 0, "high": 1}.get(row["request_options"]["reasoning_effort"], 2)
    best = sorted(reports, key=lambda row: (-row["primary_value"], -row["exact_match"], row["epochs"],
                                          row["learning_rate_multiplier"], effort(row), row["candidate_id"]))[0]
    best_rows = by_id[best["candidate_id"]]["rows"]

    def micro(rows):
        tp, fp, fn = (sum(row["counts"][key] for row in rows) for key in ("tp", "fp", "fn"))
        return 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0

    compatible = []
    for report in reports:
        before, after = evaluate._paired_rows(by_id[report["candidate_id"]]["rows"], best_rows)
        interval = paired_bootstrap(before, after, metric=micro, n_resamples=resamples)
        report.update(paired_primary_delta_to_best=interval,
                      within_best_validation_ci=interval["ci_low"] <= 0 <= interval["ci_high"],
                      ranking_scope="exploratory measurement only; failed quality gate remains failed")
        if report["within_best_validation_ci"]:
            compatible.append(report)
    chosen = sorted(compatible, key=lambda row: (row["epochs"], -row["primary_value"], -row["exact_match"],
                                                row["learning_rate_multiplier"], effort(row), row["candidate_id"]))[0]
    return {"selected_candidate_id": chosen["candidate_id"], "point_best_candidate_id": best["candidate_id"],
            "within_best_validation_ci": [r["candidate_id"] for r in compatible], "runs": reports}


def build(*, root=run.ROOT, a3_not_evaluated=None, a3_disposition_sha256=None,
          failed_a_approval=None, failed_a_approval_sha256=None, resamples=2000, preview=False,
          packs=run.PILOTS):
    root = Path(root).resolve()
    packs = selected_packs(packs)
    public = root / "evidence/round2"
    spec = run.read(public / "recipe.json")
    if spec.get("variant") != "round2" or spec.get("epochs") != [1, 2, 3]:
        raise ValueError("O20 selection requires the unchanged build A three-epoch recipe")
    approval, disposition = None, None
    if "a-extract" in packs:
        approval = _approval(root, failed_a_approval, failed_a_approval_sha256)
        disposition = _a3_disposition(root, a3_not_evaluated, a3_disposition_sha256)
        a3_paths = [public / "a-extract/validation" / f"{A3}-{opt['reasoning_effort']}-8192.json"
                    for opt in spec["request_candidates"]]
        if all(path.exists() for path in a3_paths) and disposition is not None:
            raise ValueError("A3 has complete captures and cannot be marked not_evaluated")
        if not all(path.exists() for path in a3_paths) and disposition is None:
            if not preview:
                raise ValueError("A3 captures are incomplete; an explicit not_evaluated disposition is required")
            disposition = {"status": "pending", "reason": "Bounded A3 attempt or its disposition is outstanding"}
    elif any(value is not None for value in (a3_not_evaluated, a3_disposition_sha256,
                                            failed_a_approval, failed_a_approval_sha256)):
        raise ValueError("A3 disposition and failed-A authority apply only when selecting a-extract")
    result = {"schema_version": 1, "task": "T78", "scope": "O20 independent pilot-pack measurement", "packs": packs,
              "status": "selected_for_measurement", "selection_split": "val", "recipe_sha256": hash_file(public / "recipe.json"),
              "quality_gate": "observed first-attempt invalid rate strictly below 1% (0 or 1 of 200)",
              "approval": approval, "a3_disposition": disposition, "reports": {}, "tracks": {},
              "validation_inputs": {}, "resamples": resamples,
              "implementation_sha256": {name: hash_file(path) for name, path in (
                  ("scoped_select", Path(__file__)), ("select", Path(select.__file__)),
                  ("evaluate", Path(evaluate.__file__)))},
              "canonical_selection_changed": False,
              "scope_note": "Validation ranking is exploratory; no held-out gain or quality-gate success is implied."}
    for pack in packs:
        candidates, details = [], {}
        for epochs in spec["epochs"]:
            for options in spec["request_candidates"]:
                cid = run.candidate_id(pack, epochs)
                key = f"{cid}-{options['reasoning_effort']}-8192"
                artifact = _artifact(root, pack, epochs, spec)
                path = public / pack / "validation" / (key + ".json")
                if cid == A3 and disposition is not None:
                    candidate = {"candidate_id": key, "pack": pack, "epochs": epochs,
                                 "learning_rate_multiplier": spec["learning_rate_multiplier"],
                                 "request_options": options, "job_id": artifact["training_job_id"],
                                 "data_variant": spec["variant"], "status": "failed", "rows": []}
                    extra = {"reported_status": disposition["status"], "disposition": disposition}
                    if path.exists():
                        partial = select.validation_candidate(spec, pack, epochs, options, root=root)
                        extra["available_completed_configuration"] = _details(partial, root)
                        result["validation_inputs"][partial["validation_path"]] = partial["validation_file_sha256"]
                else:
                    candidate = select.validation_candidate(spec, pack, epochs, options, root=root)
                    extra = _details(candidate, root)
                    result["validation_inputs"][candidate["validation_path"]] = candidate["validation_file_sha256"]
                candidates.append(candidate)
                details[key] = {**artifact, **extra}
        records = evaluate.load_records(pack, "val", root=root)
        report = evaluate.select_candidate(candidates, [r["id"] for r in records], resamples=resamples)
        exploratory = None
        chosen_id = report["selected_candidate_id"]
        if chosen_id is None and pack == "a-extract" and approval is not None:
            exploratory = _exploratory_rank(candidates, report, resamples=resamples)
            chosen_id = exploratory["selected_candidate_id"]
        for row in report["runs"]:
            row.update(details[row["candidate_id"]])
            pending_status = row.pop("reported_status", None)
            if pending_status is not None:
                row.update(status=pending_status, reason=disposition["reason"])
            row["chosen_for_measurement"] = not preview and row["candidate_id"] == chosen_id
        report["exploratory_ranking"] = exploratory
        report["selected_for_measurement"] = chosen_id if not preview else None
        result["reports"][pack] = report
        if preview:
            continue
        if chosen_id is None:
            result["status"] = "no_eligible_candidate"
            continue
        chosen = deepcopy(next(row for row in report["runs"] if row["candidate_id"] == chosen_id))
        chosen.update(status="selected_for_measurement",
                      gate_status="passed" if chosen["eligible"] else "failed",
                      exploratory=not chosen["eligible"])
        if exploratory is not None:
            chosen["approval"] = approval
        result["tracks"][pack[0]] = chosen
    if preview:
        result["status"] = "candidate_report_only"
    result["selection_sha256"] = canonical_hash(result)
    return result


def check(receipt, *, root=run.ROOT):
    """Rebuild from the recorded authority and raw validation, before measurement."""
    if not isinstance(receipt, dict):
        raise ValueError("O20 selection must be a receipt object")
    packs = selected_packs(receipt.get("packs"))
    if (receipt.get("status") != "selected_for_measurement" or receipt.get("packs") != packs
            or set(receipt.get("tracks", {})) != {pack[0] for pack in packs}
            or set(receipt.get("reports", {})) != set(packs) or receipt.get("resamples") != 2000):
        raise ValueError("O20 measurement requires complete, reproducible selection for exactly its declared packs")
    options = {"root": root, "packs": packs}
    for field, argument, digest_argument in (
            ("approval", "failed_a_approval", "failed_a_approval_sha256"),
            ("a3_disposition", "a3_not_evaluated", "a3_disposition_sha256")):
        binding = receipt.get(field)
        if binding is not None:
            options.update({argument: binding["path"], digest_argument: binding["sha256"]})
    if receipt != build(**options):
        raise ValueError("O20 selection differs from raw validation and its bound authority")
    return receipt


def write(**kwargs):
    if kwargs.get("preview"):
        raise ValueError("Candidate preview must not publish a final selection")
    result = build(**kwargs)
    root = Path(kwargs.get("root", run.ROOT)).resolve()
    name = "o20-selection.json" if len(result["packs"]) == 2 else f"o20-{result['packs'][0]}-selection.json"
    path = root / "evidence/round2" / name
    if path.exists():
        if run.read(path) != result:
            raise ValueError("Refusing to overwrite immutable O20 selection")
    else:
        infer.write_once(path, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a3-not-evaluated")
    parser.add_argument("--a3-disposition-sha256")
    parser.add_argument("--failed-a-approval")
    parser.add_argument("--failed-a-approval-sha256")
    parser.add_argument("--packs", nargs="+", choices=run.PILOTS, default=list(run.PILOTS),
                        help="Select either completed pilot independently, or both (default)")
    parser.add_argument("--preview", action="store_true", help="Print candidate evidence without publishing selection")
    args = vars(parser.parse_args())
    if args["preview"]:
        print(json.dumps(build(**args)))
        return
    args.pop("preview")
    result = write(**args)
    print(json.dumps({"status": result["status"], "selection_sha256": result["selection_sha256"],
                      "selected": {k: v["candidate_id"] for k, v in result["tracks"].items()}}))


if __name__ == "__main__":
    main()
