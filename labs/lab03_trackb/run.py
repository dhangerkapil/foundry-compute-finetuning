"""Frozen Track B workflows. Live scoring must run in an BuildCoordinator durable job.

score --lab 3c|3d --run NAME --oracle checks rules without calling a model.
Live score accepts extract/code deployments and price routes. Lab 3D also
requires a separate, untuned appetite deployment. compare and examples are offline.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import UTC, datetime
from dataclasses import replace
import hashlib
import html
import importlib
import json
from pathlib import Path
import re
from statistics import fmean

from labs.lab03_common import workflow as wf
from labs.lab03_common.run import MANAGED_COMPUTE, price_routes

ROOT = wf.ROOT
LABS = {
    "3c": {"name": "lab03c", "subtasks": ("complaint",), "rules": "labs.lab03c_complaints.rules",
           "minutes": {"manual": 12.0, "review": 8.0, "stp_check": 2.0}},
    "3d": {"name": "lab03d", "subtasks": ("fnol", "submission"), "rules": "labs.lab03d_claims.rules",
           "minutes": {"manual": 15.0, "review": 10.0, "stp_check": 3.0}},
}
NOTICE_KEYS = ("reg_e_error_notice", "reg_z_billing_error_notice", "reg_x_notice_of_error",
               "vulnerability", "regulator_mentioned")


def dump(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_cases(lab: str, splits: list[str]) -> list[dict]:
    from labs.lab01.evaluate import verify_pack
    verify_pack("b-extract")
    verify_pack("b-code")
    envelopes = {}
    if lab == "3c":
        from .ingress import PATH, generate
        saved = json.loads(PATH.read_text(encoding="utf-8"))
        if saved != generate():
            raise ValueError("Frozen simulated receipt envelope differs from its deterministic ID-only generator")
        envelopes = saved["records"]
    cases = []
    for split in splits:
        if split not in ("val", "test", "realistic"):
            raise ValueError("Only frozen val, test and realistic splits may be scored")
        rows = wf.read_jsonl(wf.PACKS / "b-extract" / f"{split}.jsonl")
        metas = wf.read_jsonl(wf.PACKS / "b-extract" / f"{split}.meta.jsonl")
        if len(rows) != len(metas):
            raise ValueError("Data and metadata row counts differ")
        for row, meta in zip(rows, metas):
            subtask = meta["subtask"]
            if subtask not in LABS[lab]["subtasks"]:
                continue
            coding = ("complaint_uk" if meta["meta"].get("jurisdiction") == "UK" else "complaint_us") \
                if subtask == "complaint" else ("peril" if subtask == "fnol" else "lob")
            cases.append({"id": meta["id"], "split": split, "subtask": subtask, "coding": coding,
                          "difficulty": meta.get("difficulty"), "input": row["messages"][1]["content"],
                          "fields": meta["target"], "gold_code": next(iter(meta["meta"]["linked_codes"].values())),
                          "meta": meta["meta"], "ingress": envelopes.get(meta["id"], {})})
    if not cases or len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Cases must be nonempty and uniquely identified")
    return cases


def case_sha256(case):
    """Bind every value used to route or score a Track B case, including its ingress."""
    value = {k: case.get(k) for k in ("id", "split", "subtask", "coding", "input", "fields", "gold_code", "meta", "ingress")}
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def source_contract(cases: list[dict], lab: str, splits: list[str]) -> dict:
    files = []
    for split in splits:
        files.extend(wf.PACKS / "b-extract" / f"{split}{suffix}.jsonl" for suffix in ("", ".meta"))
    for pack in ("b-extract", "b-code"):
        files.append(wf.PACKS / pack / "manifest.json")
    for subtask in sorted({c["subtask"] for c in cases}):
        files.extend((wf.PROMPTS / f"b-extract.{subtask}.system.txt", wf.SCHEMAS / f"b-extract.{subtask}.schema.json"))
    for coding in sorted({c["coding"] for c in cases}):
        files.extend((wf.PROMPTS / f"b-code.{coding}.system.txt", wf.SCHEMAS / f"b-code.{coding}.schema.json"))
    taxonomies = json.loads((wf.PACKS / "b-code/manifest.json").read_text(encoding="utf-8"))["taxonomies"]
    files.extend(ROOT / value["file"] for value in taxonomies.values())
    rules = importlib.import_module(LABS[lab]["rules"])
    code = [Path(__file__), Path(wf.__file__), Path(rules.__file__), ROOT / "harness/fsi_ft/stats.py"]
    if lab == "3c":
        from . import ingress
        files.append(ingress.PATH)
        code.append(Path(ingress.__file__))
    if lab == "3d":
        from labs.lab03d_claims import appetite
        code.append(Path(appetite.__file__))
        files.append(appetite.GUIDELINE_FILE)
    return {"lab": lab, "splits": splits,
            "hashes": {p.relative_to(ROOT).as_posix(): wf.sha256(p) for p in sorted(set(files))},
            "scoring_code": {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_text(encoding="utf-8").encode()).hexdigest()
                             for p in code},
            "chat_options": wf.OPTIONS, "minutes_assumptions": LABS[lab]["minutes"],
            "assumptions": wf.ASSUMPTIONS,
            "ingress": ("known jurisdiction; frozen fictional mailroom receipt generated from ID, never letter date or gold flags"
                        if lab == "3c" else "known document type and original source text; no simulated mailroom receipt envelope")}


def oracle_chat(cases):
    by_input = {c["input"]: c for c in cases}
    def chat(deployment, messages):
        case = by_input[messages[1]["content"]]
        if deployment == "oracle-extract":
            answer = case["fields"]
        elif deployment == "oracle-appetite":
            from labs.lab03d_claims import appetite
            answer = appetite.reference(case["fields"])
        else:
            answer = {"code": case["gold_code"]}
        return {"output": json.dumps(answer), "latency_seconds": 0.0, "prompt_tokens": 0, "completion_tokens": 0}
    return chat


def score_rows(cases, calls, lab):
    rules = importlib.import_module(LABS[lab]["rules"])
    if lab == "3d":
        from labs.lab03d_claims import appetite
    rows = []
    for case in cases:
        ext, cod = (calls.get((case["id"], step), {}) for step in ("extract", "code"))
        schema = wf.load_schema(f"b-extract.{case['subtask']}")
        fields, errors = strict_output(ext.get("output"), schema)
        code_obj, code_errors = strict_output(cod.get("output"), wf.load_schema(f"b-code.{case['coding']}"))
        code = code_obj["code"] if code_obj else None
        system = rules.system_data(case)
        predicted = rules.build_ticket(fields, code, system)
        gold = rules.build_ticket(case["fields"], case["gold_code"], system)
        hits = {f: fields is not None and fields.get(f) == case["fields"].get(f) for f in schema["properties"]}
        critical = rules.CRITICAL_FIELDS
        if isinstance(critical, dict):
            critical = critical[case["subtask"]]
        # Complaint flags use independently generated labels, never the same rules as their oracle.
        gold_flags = {k for k, value in case["meta"].get("flags", {}).items() if value} if lab == "3c" else set(gold["flags"])
        pred_flags = set(predicted.get("notice_flags", predicted["flags"])) & set(NOTICE_KEYS) if lab == "3c" else set(predicted["flags"])
        app_eval, app_output = None, None
        if case["subtask"] == "submission":
            app_output = calls.get((case["id"], "appetite"), {}).get("output")
            app_eval = appetite.evaluate(app_output, case["fields"])
            predicted = appetite.apply(predicted, app_output)
            gold = appetite.apply(gold, appetite.reference(case["fields"]))
        ticket_ok = (all(hits[f] for f in critical) and code == case["gold_code"]
                     and not (gold_flags - pred_flags) and rules.compare_ticket(predicted, gold))
        if app_eval is not None:
            ticket_ok = ticket_ok and bool(app_eval.get("correct", app_eval.get("exact_match", False)))
        steps = ("extract", "code", "appetite") if case["subtask"] == "submission" else ("extract", "code")
        rows.append({"id": case["id"], "split": case["split"], "subtask": case["subtask"], "coding": case["coding"],
                     "difficulty": case["difficulty"], "case_sha256": case_sha256(case),
                     "extracted": wf.parse_json(ext.get("output")), "extract_valid": fields is not None,
                     "extract_errors": errors[:3], "field_hits": hits, "all_fields": all(hits.values()),
                     "critical_fields": all(hits[f] for f in critical), "code": code, "gold_code": case["gold_code"],
                     "code_valid": not code_errors, "code_correct": code == case["gold_code"],
                     "stp": predicted["stp"], "ticket_correct": bool(ticket_ok),
                     "gold_flags": sorted(gold_flags), "pred_flags": sorted(pred_flags),
                     "flags_missed": sorted(gold_flags - pred_flags), "flags_extra": sorted(pred_flags - gold_flags),
                     "queue": predicted["queue"], "gold_queue": gold["queue"], "reasons": predicted["reasons"],
                     "ticket": predicted, "appetite_output": app_output, "appetite_evaluation": app_eval,
                     "tokens": {s: [calls.get((case["id"], s), {}).get("prompt_tokens"),
                                    calls.get((case["id"], s), {}).get("completion_tokens")] for s in steps},
                     "latency": {s: calls.get((case["id"], s), {}).get("latency_seconds") for s in steps},
                     "call_errors": [calls.get((case["id"], s), {}).get("error") or "missing call"
                                     for s in steps if not calls.get((case["id"], s)) or calls[(case["id"], s)].get("error")]})
    return rows


def rate(values):
    return fmean(values) if values else None


def strict_output(output, schema):
    try:
        obj = json.loads(output) if isinstance(output, str) else None
    except (ValueError, TypeError):
        obj = None
    errors = wf.schema_errors(obj, schema)
    return (obj if not errors else None), errors


def checked_cached_rows(rows, cases, steps, endpoint):
    """Read complete successful call receipts for the exact requested inputs. No network."""
    wanted = {(case["id"], step): wf.request_sha256(
        spec["deployment"], [{"role": "system", "content": spec["prompt"]},
                              {"role": "user", "content": case["input"]}], endpoint)
        for case in cases for step, spec in steps.items()}
    found = {}
    for row in rows:
        key = (row.get("id"), row.get("step"))
        if key not in wanted or row.get("error") is not None:
            continue
        if row.get("request_sha256") != wanted[key]:
            raise ValueError(f"Cached request differs for {key}; use a new run name")
        if row.get("deployment") != steps[key[1]]["deployment"]:
            raise ValueError("Cached deployment differs from the requested model")
        found[key] = row
    if found.keys() != wanted.keys():
        raise ValueError("Complete successful exact-request cache required; no model calls were made")
    return found


def read_cached_calls(path, cases, steps, endpoint):
    return checked_cached_rows(wf.read_jsonl(path) if path.exists() else [], cases, steps, endpoint)


def appetite_digest(calls):
    """Identity of the original appetite receipts, including output, usage and latency."""
    rows = [row for key, row in sorted(calls.items()) if key[1] == "appetite"]
    return hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_appetite_source(name, cases, deployment, endpoint):
    """Import only model receipts that match their scored source evidence and request."""
    from labs.lab03d_claims import appetite
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", name):
        raise ValueError("Appetite source must be a simple run name")
    folder = ROOT / "evidence/lab03d" / name
    manifest_bytes = (folder / "manifest.json").read_bytes()
    manifest_text = manifest_bytes.decode("utf-8")
    manifest = json.loads(manifest_text)
    if manifest.get("oracle") or manifest.get("variant") == "oracle" or manifest.get("lab") != "lab03d":
        raise ValueError("Appetite source must be a real Lab 3D model run, never an oracle")
    if json.loads((folder / "summary.json").read_text(encoding="utf-8"))["manifest"] != manifest:
        raise ValueError("Appetite source manifest and summary differ")
    if wf.sha256(folder / "cases.jsonl") != manifest["cases_sha256"]:
        raise ValueError("Appetite source scored rows changed")
    provenance = manifest.get("model_provenance", {}).get("appetite")
    saved = json.loads((ROOT / "outputs/lab03d" / name / "provenance.json").read_text(encoding="utf-8"))
    if not provenance or provenance != saved.get("appetite") or provenance.get("name") != deployment:
        raise ValueError("Appetite source deployment provenance does not match")
    steps = {"appetite": {"deployment": deployment, "prompt": appetite.SYSTEM_PROMPT}}
    submissions = [c for c in cases if c["subtask"] == "submission"]
    calls = read_cached_calls(ROOT / "outputs/lab03d" / name / "submission-lob/calls.jsonl", submissions, steps, endpoint)
    scored = wf.read_jsonl(folder / "cases.jsonl")
    if len({r["id"] for r in scored}) != len(scored):
        raise ValueError("Appetite source scored rows have duplicate IDs")
    by_id = {r["id"]: r for r in scored}
    for case in submissions:
        row = by_id.get(case["id"], {})
        call = calls[(case["id"], "appetite")]
        if (row.get("case_sha256") != case_sha256(case) or row.get("appetite_output") != call.get("output")
                or row.get("tokens", {}).get("appetite") != [call.get("prompt_tokens"), call.get("completion_tokens")]
                or row.get("latency", {}).get("appetite") != call.get("latency_seconds")):
            raise ValueError("Appetite source receipt differs from the scored case, output or usage")
    return {"run": name, "source_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "source_cases_sha256": manifest["cases_sha256"], "calls_sha256": appetite_digest(calls), "n": len(calls),
            "provenance": provenance, "source_manifest_text": manifest_text, "calls": list(calls.values())}


def import_appetite_calls(path, calls):
    """Preserve original receipts. Never overwrite a different appetite draw in a target run."""
    existing = wf.read_jsonl(path) if path.exists() else []
    seen = set()
    for row in existing:
        key = (row.get("id"), row.get("step"))
        if key in calls:
            if row != calls[key]:
                raise ValueError("Target run already has different appetite receipts; use a new run name")
            seen.add(key)
    missing = [row for key, row in sorted(calls.items()) if key not in seen]
    if missing:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as sink:
            for row in missing:
                sink.write(json.dumps(row, ensure_ascii=False) + "\n")


def appetite_comparison(before, after):
    """Report sampling agreement separately from comparisons with frozen appetite answers."""
    frozen = bool(after["manifest"].get("appetite_source") and before["manifest"].get("appetite_calls_sha256")
                  and before["manifest"]["appetite_calls_sha256"] == after["manifest"].get("appetite_calls_sha256"))
    mode = ("frozen_base_repeat" if after["manifest"].get("variant") == "base" else "frozen_for_tuned_comparison") if frozen else "independent_base_repeat"
    result = {"mode": mode,
              "source_run": (after["manifest"].get("appetite_source") or {}).get("run"), "by_split": {}}
    for split in before["manifest"]["contract"]["splits"]:
        left, right = ({r["id"]: r for r in value["rows"] if r.get("subtask") == "submission" and r["split"] == split}
                       for value in (before, after))
        if left.keys() != right.keys():
            raise ValueError("Appetite agreement requires identical submission IDs")
        valid, exact, recommendation = [], [], []
        for key in left:
            a, b = left[key].get("appetite_evaluation") or {}, right[key].get("appetite_evaluation") or {}
            both = bool(a.get("valid") and b.get("valid"))
            valid.append(both)
            exact.append(both and a.get("prediction") == b.get("prediction"))
            recommendation.append(both and a["prediction"]["recommendation"] == b["prediction"]["recommendation"])
        result["by_split"][split] = {"n": len(left), "both_valid": sum(valid),
            "raw_output_agreement": rate([left[k].get("appetite_output") == right[k].get("appetite_output") for k in left]),
            "valid_advisory_agreement": rate(exact), "recommendation_agreement": rate(recommendation)}
    return result


def deployment_provenance(settings, deployments, routes):
    """Read only deployment lineage, omitting account/tenant identifiers."""
    from fsi_ft.deploy import account_path, arm_request, get_deployment
    result, checked = {}, {}
    for step, name in deployments.items():
        if name not in checked:
            if routes[step]["route"] == "managed-compute":
                value = arm_request(replace(settings, arm_api_version="2026-11-01"), "GET",
                                    account_path(settings) + "/managedComputeDeployments/" + name)
            else:
                value = get_deployment(settings, name)
            p = value.get("properties", {})
            if p.get("provisioningState") != "Succeeded":
                raise ValueError(f"Deployment {name} is not ready")
            model = p.get("model")
            if isinstance(model, dict):
                model = {k: model[k] for k in ("format", "name", "version") if k in model}
            checked[name] = {"name": name, "model": model, "sku": value.get("sku"),
                             "created_at": value.get("systemData", {}).get("createdAt"),
                             "deployment_template": p.get("deploymentTemplate"), "state": p.get("provisioningState")}
        result[step] = checked[name]
    return result


def validate_routes(provenance, routes):
    for step, value in provenance.items():
        model = value["model"]
        model_name = model.get("name", "") if isinstance(model, dict) else str(model)
        route = routes[step]["route"]
        if route == "managed-compute" and "/models/openai--gpt-oss-20b/" not in model_name:
            raise ValueError("Managed Compute rate/model contract requires the untuned 20B baseline")
        if route == "oss120b" and model_name != "gpt-oss-120b":
            raise ValueError("OSS120B route must refer to the untuned gpt-oss-120b model")
        if route == "tuned" and not re.fullmatch(r"gpt-oss-20b-\d+\.ft-[A-Za-z0-9_.-]+", model_name):
            raise ValueError("Tuned route must name a 20B fine-tuned artifact")


def training_lineage(provenance, routes):
    training = {}
    for step, lab in (("extract", "lab01"), ("code", "lab02")):
        path = ROOT / "evidence" / lab / "trackB/training-status.json"
        saved = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        training[step] = {k: saved.get(k) for k in ("id", "model", "fine_tuned_model", "status", "hyperparameters")}
        if routes.get(step, {}).get("route") == "tuned":
            model = provenance[step]["model"]
            name = model.get("name") if isinstance(model, dict) else model
            if saved.get("status") != "succeeded" or saved.get("fine_tuned_model") != name:
                raise ValueError(f"{step} deployment is not the successful W5 Track B artifact")
    return training


def summarize(rows, lab, routes, hosting_usd):
    result = {}
    for split in sorted({r["split"] for r in rows}):
        part = [r for r in rows if r["split"] == split]
        # The shared summary's fixed-field table is replaced with per-field denominators below.
        summary = wf.summarize(part, [], LABS[lab]["minutes"], wf.ASSUMPTIONS["target_precision"])
        latencies = sorted(value for row in part for value in row["latency"].values() if value is not None)
        summary["prompt_tokens"] = sum((values[0] or 0) for row in part for values in row["tokens"].values())
        summary["completion_tokens"] = sum((values[1] or 0) for row in part for values in row["tokens"].values())
        summary["latency_p50_seconds"] = latencies[len(latencies) // 2] if latencies else None
        summary["latency_p95_seconds"] = latencies[min(len(latencies) - 1, int(.95 * len(latencies)))] if latencies else None
        summary["step_latency"] = {}
        for step in sorted({step for row in part for step in row["latency"]}):
            values = sorted(row["latency"][step] for row in part if row["latency"].get(step) is not None)
            summary["step_latency"][step] = {"n": len(values), "p50": values[len(values) // 2] if values else None,
                                             "p95": values[min(len(values) - 1, int(.95 * len(values)))] if values else None}
        fields = sorted({f for r in part for f in r["field_hits"]})
        summary["extract_field_accuracy"] = {f: rate([r["field_hits"][f] for r in part if f in r["field_hits"]]) for f in fields}
        summary["field_denominators"] = {f: sum(f in r["field_hits"] for r in part) for f in fields}
        summary["by_subtask"] = {s: {"n": len(rr), "all_fields_exact": rate([r["all_fields"] for r in rr]),
                                    "code_accuracy": rate([r["code_correct"] for r in rr]),
                                    "ticket_correct": rate([r["ticket_correct"] for r in rr])}
                                  for s in sorted({r["subtask"] for r in part})
                                  if (rr := [r for r in part if r["subtask"] == s])}
        predicted_flags = sum(len(r["pred_flags"]) for r in part)
        summary["flag_precision"] = ((summary["gold_flags"] - summary["flags_missed"]) / predicted_flags) if predicted_flags else None
        summary["flags_extra"] = sum(len(r["flags_extra"]) for r in part)
        summary["per_flag_recall"] = {
            f: {"gold": len(positives), "missed": sum(f in r["flags_missed"] for r in positives),
                "recall": rate([f in r["pred_flags"] for r in positives]),
                "predicted": sum(f in r["pred_flags"] for r in part),
                "extra": sum(f in r["flags_extra"] for r in part)}
            for f in (NOTICE_KEYS if lab == "3c" else sorted({f for r in part for f in r["gold_flags"]}))
            for positives in [[r for r in part if f in r["gold_flags"]]]}
        apps = [r["appetite_evaluation"] for r in part if r["appetite_evaluation"] is not None]
        summary["appetite"] = {"n": len(apps), "correct": rate([a["correct"] for a in apps]),
                               "valid": rate([a["valid"] for a in apps]),
                               "recommendation_accuracy": rate([a["recommendation_correct"] for a in apps]),
                               "per_recommendation_recall": {
                                   label: {"n": len(selected), "recall": rate([a["recommendation_correct"] for a in selected])}
                                   for label in ("request_information", "refer", "manual_review")
                                   for selected in [[a for a in apps if a["gold"]["recommendation"] == label]]},
                               "prompted_only": True}
        summary["grounding"] = {
            "complaint_quotes_grounded": rate(["EVIDENCE_UNGROUNDED" not in r["ticket"]["flags"] and r["extract_valid"]
                                                for r in part if r["subtask"] == "complaint"]),
            "fnol_page_ref_exact": rate([r["field_hits"]["page_ref"] for r in part if r["subtask"] == "fnol"]),
            "submission_page_ref": "No such target in W5 schema. Literal source spans are supplementary, not trained or scored as gold pages."}
        step_cost = {}
        for step, card in routes.items():
            used = [r for r in part if step in r["tokens"]]
            missing = any(any(x is None for x in r["tokens"][step]) for r in used)
            tokens = [sum((r["tokens"][step][i] or 0) for r in used) for i in (0, 1)]
            token_cost = None if missing and (card.get("input_per_million") or card.get("output_per_million")) else \
                (tokens[0] * card.get("input_per_million", 0) + tokens[1] * card.get("output_per_million", 0)) / 1e6
            step_cost[step] = {"n": len(used), "tokens": tokens, "token_usd": token_cost,
                               "usage_complete": not missing, "rate_card": card}
        hourly = any(c.get("hosting_per_hour") for c in routes.values())
        hosting = None if hourly and hosting_usd is None else (hosting_usd or 0) * len(part) / len(rows)
        used_steps = {step for r in part for step in r["tokens"]}
        available = used_steps <= routes.keys() and hosting is not None and all(c["token_usd"] is not None for c in step_cost.values())
        model_cost = sum(c["token_usd"] for c in step_cost.values()) + hosting if available else None
        labour = summary["review_minutes_total"] * wf.ASSUMPTIONS["labour_usd_per_minute"]
        summary["cost"] = {"steps": step_cost, "hosting_usd": hosting, "model_usd": model_cost, "labour_usd": labour,
                           "unpriced_steps": sorted(used_steps - routes.keys()),
                           "per_accepted_case_usd": (model_cost + labour) / summary["accepted_cases"] if available and summary["accepted_cases"] else None,
                           "model_usd_per_1000_cases": model_cost * 1000 / len(part) if available else None,
                           "note": "Review minutes and perfect human correction are planning assumptions. Missing cost is unavailable, never zero."}
        result[split] = summary
    return result


def score(args):
    cfg = LABS[args.lab]
    cases = load_cases(args.lab, args.splits)
    contract = source_contract(cases, args.lab, args.splits)
    routes = price_routes({"extract": args.extract_price, "code": args.code_price}) or {}
    if args.lab == "3d" and args.appetite_price:
        routes["appetite"] = price_routes({"appetite": args.appetite_price})["appetite"]
    cache_only = getattr(args, "cache_only", False)
    source_run = getattr(args, "appetite_source_run", None)
    if args.oracle and (cache_only or source_run):
        raise ValueError("Oracle mode cannot import real appetite calls or use live cache-only mode")
    if source_run and (args.lab != "3d" or source_run == args.run):
        raise ValueError("Appetite import needs a different Lab 3D source run")
    settings, chat, provenance, training = None, None, {}, {}
    if args.oracle:
        args.extract_deployment, args.code_deployment, args.appetite_deployment = "oracle-extract", "oracle-code", "oracle-appetite"
        chat = oracle_chat(cases)
        args.status = "offline oracle, not model evidence"
        args.model_note = "Gold answers supplied by a deterministic oracle. No model was called; these are rule checks, not model evidence."
    else:
        from labs.lab00.run_cloud import enabled
        from fsi_ft.config import Settings
        if not cache_only:
            enabled()
        settings = Settings.load(ROOT / ".env")
    grouped = defaultdict(list)
    for case in cases:
        grouped[(case["subtask"], case["coding"])].append(case)
    cache_root = ROOT / "outputs" / cfg["name"] / args.run
    appetite_source, imported_calls = None, {}
    if not args.oracle:
        source_file = cache_root / "appetite-source.json"
        saved_source = json.loads(source_file.read_text(encoding="utf-8")) if source_file.exists() else None
        appetite_source = (load_appetite_source(source_run, cases, args.appetite_deployment, settings.openai_endpoint)
                           if source_run else saved_source)
        if appetite_source:
            from labs.lab03d_claims import appetite
            if args.lab != "3d" or appetite_source["provenance"].get("name") != args.appetite_deployment:
                raise ValueError("Saved appetite source deployment does not match")
            imported_calls = checked_cached_rows(appetite_source["calls"], [c for c in cases if c["subtask"] == "submission"],
                {"appetite": {"deployment": args.appetite_deployment, "prompt": appetite.SYSTEM_PROMPT}}, settings.openai_endpoint)
            if appetite_digest(imported_calls) != appetite_source["calls_sha256"]:
                raise ValueError("Imported appetite receipts changed")
            if saved_source and (saved_source["calls_sha256"] != appetite_source["calls_sha256"]
                                 or saved_source["provenance"] != appetite_source["provenance"]):
                raise ValueError("This target run already freezes a different appetite source")
        declarations = {"extract": args.extract_deployment, "code": args.code_deployment}
        if args.lab == "3d":
            declarations["appetite"] = args.appetite_deployment
        provenance_file = cache_root / "provenance.json"
        cached_provenance = json.loads(provenance_file.read_text(encoding="utf-8")) if provenance_file.exists() else None
        if cache_only and not cached_provenance:
            raise ValueError("Cache-only scoring requires saved deployment provenance; no Azure calls were made")
        if not cached_provenance and any(p.stat().st_size for p in cache_root.glob("*/calls.jsonl")):
            raise ValueError("Live response cache has no saved deployment provenance; use a new run name")
        # Complete cached runs remain reproducible after their cloud resources are deleted.
        complete = True
        for (subtask, coding), group in grouped.items():
            path = cache_root / f"{subtask}-{coding}" / "calls.jsonl"
            saved = {(r["id"], r["step"]): r for r in wf.read_jsonl(path)} if path.exists() else {}
            saved.update(imported_calls if subtask == "submission" else {})
            expected = [(c["id"], s) for c in group for s in (("extract", "code", "appetite") if subtask == "submission" else ("extract", "code"))]
            complete &= all(k in saved and not saved[k].get("error") for k in expected)
        if cached_provenance and complete:
            provenance = cached_provenance
        else:
            if cache_only:
                raise ValueError("Cache-only scoring requires complete successful call receipts; no Azure calls were made")
            live_declarations = {s: value for s, value in declarations.items() if s != "appetite" or not appetite_source}
            provenance = deployment_provenance(settings, live_declarations, routes)
            if appetite_source:
                provenance["appetite"] = appetite_source["provenance"]
            if cached_provenance and cached_provenance != provenance:
                raise ValueError("Deployment incarnation changed. Use a new run name.")
            dump(provenance_file, provenance)
        if {s: p["name"] for s, p in provenance.items()} != declarations:
            raise ValueError("Saved deployment identity differs. Use a new run name.")
        if appetite_source and provenance.get("appetite") != appetite_source["provenance"]:
            raise ValueError("Target and source appetite provenance differ")
        validate_routes(provenance, routes)
        training = training_lineage(provenance, routes)
        if appetite_source:
            import_appetite_calls(cache_root / "submission-lob/calls.jsonl", imported_calls)
            dump(source_file, appetite_source)
    calls, prompts = {}, {}
    for (subtask, coding), group in sorted(grouped.items()):
        steps = {"extract": {"deployment": args.extract_deployment, "prompt": wf.load_prompt(f"b-extract.{subtask}")},
                 "code": {"deployment": args.code_deployment, "prompt": wf.load_prompt(f"b-code.{coding}")}}
        if subtask == "submission":
            from labs.lab03d_claims import appetite
            steps["appetite"] = {"deployment": args.appetite_deployment, "prompt": appetite.SYSTEM_PROMPT}
        prompts[f"{subtask}:{coding}"] = {s: hashlib.sha256(v["prompt"].encode()).hexdigest() for s, v in steps.items()}
        path = cache_root / f"{subtask}-{coding}" / "calls.jsonl"
        calls.update(read_cached_calls(path, group, steps, settings.openai_endpoint) if cache_only else
                     wf.call_steps(settings, group, steps, cache=path, concurrency=args.concurrency, chat_fn=chat))
    contract["prompts"] = prompts
    # The prompted appetite comparator must stay identical in base/tuned workflow comparisons.
    contract["appetite_deployment"] = args.appetite_deployment if args.lab == "3d" else None
    rows = score_rows(cases, calls, args.lab)
    summary = summarize(rows, args.lab, routes, args.hosting_usd)
    if args.lab == "3d":
        for part in summary.values():
            part["appetite"]["inference_origin"] = "reused_serving_scenario" if appetite_source else "independent_sample"
            if "appetite" in part["cost"]["steps"]:
                part["cost"]["steps"]["appetite"]["usage_note"] = (
                    "Original source tokens and latency reused for a serving-cost scenario; no new paid appetite inference."
                    if appetite_source else "Observed appetite call tokens and latency; cached rescores make no new paid calls.")
    out = ROOT / "evidence" / cfg["name"] / args.run
    out.mkdir(parents=True, exist_ok=True)
    (out / "cases.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    variant = "oracle" if args.oracle else ("base" if all(routes[s]["route"] == "managed-compute" for s in ("extract", "code"))
              else "tuned" if all(routes[s]["route"] == "tuned" for s in ("extract", "code")) else "comparator_or_mixed")
    model_note = args.model_note
    if not model_note:
        if variant == "base":
            model_note = "Untuned base extractor and coder. This run alone does not measure a tuning benefit."
        elif variant == "tuned":
            model_note = "Fine-tuned extractor and coder. An improvement claim requires a paired comparison with the untuned base."
        else:
            descriptions = {"managed-compute": "untuned base 20B", "tuned": "fine-tuned 20B",
                            "oss120b": "untuned 120B comparator"}
            model_note = ("Comparator or mixed workflow: extractor is " + descriptions[routes["extract"]["route"]]
                          + "; coder is " + descriptions[routes["code"]["route"]]
                          + ". An improvement claim requires a paired comparison with the untuned base.")
    manifest = {"contract": contract, "lab": cfg["name"], "run": args.run, "status": args.status, "variant": variant,
                "date": datetime.now(UTC).isoformat(), "oracle": args.oracle,
                "model_provenance": provenance,
                "cache_only_rescore": cache_only,
                "appetite_calls_sha256": appetite_digest(calls) if args.lab == "3d" else None,
                "appetite_source": {k: v for k, v in appetite_source.items() if k not in ("calls", "provenance", "source_manifest_text")}
                                   if appetite_source else None,
                "training": training,
                "deployments": {s: sorted({v["deployment"] for (i, step), v in calls.items() if step == s})
                                for s in ("extract", "code", "appetite")},
                "cases_sha256": wf.sha256(out / "cases.jsonl"), "model_note": model_note,
                "requests_sha256": hashlib.sha256("\n".join(sorted(v["request_sha256"] for v in calls.values())).encode()).hexdigest(),
                "lineage": {"base": "gpt-oss-20b catalog version 10 on Managed Compute",
                            "tuned": "W5 gpt-oss-20b version 11 on managed training; pending unless explicitly scored",
                            "qualification": "Weight identity, runtime and quantization equivalence are UNVERIFIED; serving confounds remain."},
                "price_routes": routes, "hosting_usd": args.hosting_usd,
                "guardrails": "Simulated human queues only. No reply, coverage, liability, payment or credit decision."}
    if appetite_source:
        (out / "appetite-source-manifest.json").write_bytes(appetite_source["source_manifest_text"].encode("utf-8"))
    dump(out / "manifest.json", manifest)
    dump(out / "summary.json", {"manifest": manifest, "summary": summary})
    (out / "scorecard.md").write_text(scorecard(manifest, summary), encoding="utf-8")
    (out / "scorecard.html").write_text("<!doctype html><meta charset='utf-8'><title>Track B scorecard</title>"
                                      "<style>body{font:16px system-ui;max-width:1100px;margin:2em}pre{white-space:pre-wrap}</style><pre>"
                                      + html.escape(scorecard(manifest, summary)) + "</pre>", encoding="utf-8")
    print(json.dumps({"lab": args.lab, "run": args.run,
                      "summary": {s: {k: p[k] for k in ("n", "ticket_correct", "flag_recall", "call_errors", "appetite")}
                                  for s, p in summary.items()}}, indent=2))
    return {"manifest": manifest, "summary": summary, "rows": rows}


def scorecard(manifest, summary):
    def fmt(value):
        return "unavailable" if value is None else f"{value:.4f}" if isinstance(value, float) else str(value)
    lines = [f"# {manifest['lab']} `{manifest['run']}`", "", f"Status: **{manifest['status']}**.", "",
             manifest["model_note"], "", "Synthetic and agent-written realistic stand-ins are shown side by side. Neither is human gold.", "",
             "| Measure | " + " | ".join(summary) + " |", "|---|" + "---|" * len(summary)]
    for key in ("n", "extract_json_valid", "extract_all_fields_exact", "extract_critical_fields_exact", "code_accuracy",
                "code_invalid_rate", "ticket_correct", "gate_precision", "stp_rate_at_target", "flag_recall", "flag_precision",
                "gold_flags", "flags_missed", "flags_extra", "review_minutes_per_case", "latency_p50_seconds", "latency_p95_seconds", "call_errors"):
        lines.append("| " + key + " | " + " | ".join(fmt(p[key]) for p in summary.values()) + " |")
    for key in ("model_usd_per_1000_cases", "per_accepted_case_usd"):
        lines.append("| " + key + " | " + " | ".join(fmt(p["cost"][key]) for p in summary.values()) + " |")
    caveats = (["Complaint clocks use a separate frozen simulated mailroom receipt, not a letter date.",
                "Complaint detector cues are template-derived. Test/realistic diagnostics followed rule development and do not prove independent generalization to new language."]
               if manifest["lab"] == "lab03c" else
               ["Completeness rules prepare human-owned claims and submission tickets. Coverage, liability and payment are outside the lab.",
                "FNOL page references are checked against source pages. The submission schema has no page-reference target; literal spans are supplementary evidence.",
                "Appetite is a prompted advisory check on submissions. It never skips human review."])
    if manifest.get("appetite_source"):
        caveats.append("Appetite answers are frozen from `" + manifest["appetite_source"]["run"]
                       + "`. Their original tokens and latency describe a reused serving scenario, not new paid inference.")
    lines.extend(["", "The precision gate needs at least 30 eligible cases. Below that count it is not judged and every case goes to review.",
                  "Review minutes and perfect reviewer correction are assumptions.", *caveats, "",
                  "## Sources", "", "- [Frozen manifest](manifest.json)", "- [Per-case evidence](cases.jsonl)",
                  "- [Workshop evidence standard](../../../the build plan (not published)#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)",
                  "- [Dated model prices](../../lab00/prices.json)", ""])
    return "\n".join(lines)


def load_pair(lab, before, after):
    pair = []
    for name in (before, after):
        path = ROOT / "evidence" / LABS[lab]["name"] / name
        run = json.loads((path / "summary.json").read_text(encoding="utf-8"))
        if run["manifest"]["cases_sha256"] != wf.sha256(path / "cases.jsonl"):
            raise ValueError("Scored cases changed after the manifest was written")
        run["rows"] = wf.read_jsonl(path / "cases.jsonl")
        expected_cases = load_cases(lab, run["manifest"]["contract"]["splits"])
        expected = {c["id"]: c for c in expected_cases}
        if len({r["id"] for r in run["rows"]}) != len(run["rows"]):
            raise ValueError("Scored rows contain duplicate case IDs")
        if {r["id"] for r in run["rows"]} != expected.keys():
            raise ValueError("Scored rows do not cover the frozen case set")
        for row in run["rows"]:
            if row["case_sha256"] != case_sha256(expected[row["id"]]):
                raise ValueError("Scored case differs from the frozen case")
        for relative, digest in run["manifest"]["contract"]["hashes"].items():
            if wf.sha256(ROOT / relative) != digest:
                raise ValueError("Frozen source differs from the scored manifest")
        for relative, digest in run["manifest"]["contract"]["scoring_code"].items():
            if hashlib.sha256((ROOT / relative).read_text(encoding="utf-8").encode()).hexdigest() != digest:
                raise ValueError("Scoring code changed; rescore both runs from their caches")
        pair.append(run)
    if pair[0]["manifest"]["contract"] != pair[1]["manifest"]["contract"]:
        raise ValueError("Runs are not comparable: frozen data, prompts, scoring, options, assumptions or appetite deployment differ")
    if lab == "3d" and pair[0]["manifest"].get("model_provenance", {}).get("appetite") != pair[1]["manifest"].get("model_provenance", {}).get("appetite"):
        raise ValueError("Prompted appetite model deployment changed between the runs")
    if lab == "3d" and pair[1]["manifest"].get("variant") != "base":
        left, right = (value["manifest"] for value in pair)
        source = right.get("appetite_source") or {}
        if (not source or not left.get("appetite_calls_sha256")
                or left["appetite_calls_sha256"] != right.get("appetite_calls_sha256")
                or source.get("calls_sha256") != right.get("appetite_calls_sha256")):
            raise ValueError("Tuned/mixed comparisons require the exact frozen appetite receipts from the before run; rescore with --appetite-source-run")
    if any(r["manifest"]["oracle"] for r in pair):
        raise ValueError("Oracle runs cannot be used as model before/after evidence")
    return pair


def compare(args):
    before, after = load_pair(args.lab, args.before, args.after)
    if before["manifest"].get("variant") != "base" or after["manifest"].get("variant") not in ("base", "tuned", "comparator_or_mixed"):
        raise ValueError("Comparison needs an actual untuned 20B base before run")
    result = {s: wf.compare_runs(before, after, split=s) for s in args.splits}
    result["comparison_role"] = "base_repeat" if after["manifest"].get("variant") == "base" else "tuned_or_mixed"
    result["interpretation"] = "Paired intervals resample cases, not model answers. Compare against base-repeat variability; serving/version differences confound a tuning-only claim."
    result["runs"] = {"before": before["manifest"], "after": after["manifest"]}
    if args.lab == "3d":
        result["appetite_comparison"] = appetite_comparison(before, after)
    dump(ROOT / "evidence" / LABS[args.lab]["name"] / f"compare-{args.before}-vs-{args.after}.json", result)
    print(json.dumps(result, indent=2))
    return result


def examples(args):
    before, after = load_pair(args.lab, args.before, args.after)
    cases = {c["id"]: c for c in load_cases(args.lab, before["manifest"]["contract"]["splits"])}
    a, b = ({r["id"]: r for r in run["rows"]} for run in (before, after))
    if a.keys() != b.keys():
        raise ValueError("Runs must cover identical case IDs")
    for key in a:
        if a[key]["case_sha256"] != case_sha256(cases[key]) or b[key]["case_sha256"] != case_sha256(cases[key]):
            raise ValueError("Source case differs from scored case")
    wins = [i for i in a if not a[i]["ticket_correct"] and b[i]["ticket_correct"]]
    rest = [i for i in a if not b[i]["ticket_correct"]]
    lines = ["# Paired workflow examples", "", f"Before `{args.before}`, after `{args.after}`.", ""]
    for title, ids, count in (("Wins", wins, 5), ("Regressed or unchanged errors", rest, 2)):
        lines += [f"## {title}", "", f"Available: {len(ids)}. Missing examples are not invented.", ""]
        for i in sorted(ids, key=lambda k: (cases[k]["split"] != "realistic", k))[:count]:
            lines += [f"### {i}", "", "```json", json.dumps({"input": cases[i]["input"], "gold": cases[i]["fields"],
                       "gold_code": cases[i]["gold_code"], "before": a[i], "after": b[i]}, indent=2), "```", ""]
    lines += ["## Sources", "", f"- [{args.before} manifest]({args.before}/manifest.json)", f"- [{args.after} manifest]({args.after}/manifest.json)", ""]
    (ROOT / "evidence" / LABS[args.lab]["name"] / "examples.md").write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("--lab", choices=LABS, required=True)
    s.add_argument("--run", required=True)
    for step in ("extract", "code", "appetite"):
        s.add_argument(f"--{step}-deployment")
        s.add_argument(f"--{step}-price", choices=("managed-compute", "oss120b") if step == "appetite" else ("managed-compute", "oss120b", "tuned"))
    s.add_argument("--hosting-usd", type=float)
    s.add_argument("--status", default="provisional")
    s.add_argument("--model-note", help="Evidence note; defaults to a description of the scored model routes")
    s.add_argument("--splits", nargs="+", default=["test", "realistic"])
    s.add_argument("--concurrency", type=int, default=8)
    s.add_argument("--oracle", action="store_true")
    s.add_argument("--cache-only", action="store_true", help="Rescore complete saved calls and provenance; never call Azure or sign in")
    s.add_argument("--appetite-source-run", help="For Lab 3D, reuse the exact appetite receipts from this named model run")
    for cmd in ("compare", "examples"):
        p = sub.add_parser(cmd)
        p.add_argument("--lab", choices=LABS, required=True)
        p.add_argument("--before", required=True)
        p.add_argument("--after", required=True)
        p.add_argument("--splits", nargs="+", default=["test", "realistic"])
    args = parser.parse_args(argv)
    if args.cmd == "score":
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", args.run):
            parser.error("run must be a simple directory name")
        if args.hosting_usd is not None and args.hosting_usd < 0:
            parser.error("hosting cost cannot be negative")
        if args.concurrency < 1 or args.concurrency > 16:
            parser.error("concurrency must be between 1 and 16")
        if not args.oracle and not (args.extract_deployment and args.code_deployment):
            parser.error("score needs extract and code deployments, or --oracle")
        if not args.oracle and args.lab == "3d" and not args.appetite_deployment:
            parser.error("Lab 3D needs a separate untuned --appetite-deployment")
        if not args.oracle and not (args.extract_price and args.code_price and (args.lab != "3d" or args.appetite_price)):
            parser.error("Live scoring requires a price route for every model step")
    return {"score": score, "compare": compare, "examples": examples}[args.cmd](args)


if __name__ == "__main__":
    main()
