"""O20's bounded two-pack measurement, with a frozen plan and first answers.

This does not select models or create resources. A lead-approved scope receipt,
validation selection, dataset manifests, code and live incarnation identities
are frozen before the first held-out loader. Run capture through BuildCoordinator.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import datetime, UTC
import hashlib
import json
from pathlib import Path
import re
import time

from fsi_ft.evaluate import canonical_hash, summarize_telemetry
from labs.lab00.run_cloud import enabled, stamp
from labs.lab01 import evaluate as previous
from . import evaluate, infer, scoped_select

ROOT = Path(__file__).resolve().parents[2]
SPLITS = ("sealed-v2", "test", "realistic")
ROLES = ("base", "round2")


def path_in(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Path leaves the repository")
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def immutable(path, value):
    if path.exists():
        if read(path) != value:
            raise ValueError("Immutable evidence already exists with different content")
    else:
        infer.write_once(path, value)


def dataset_files(pack, splits, root=ROOT):
    """Read only manifests and hash indexes; do not inspect held-out items."""
    folder = root / "data/packs" / pack
    original_path = folder / "manifest.json"
    original = read(original_path)
    files = {original_path.relative_to(root).as_posix(): digest(original_path)}
    for relative, sha in original["sha256"].items():
        if relative.startswith("../../schemas/") or relative.startswith("../../prompts/"):
            files[(folder / relative).resolve().relative_to(root.resolve()).as_posix()] = sha
    for entry in original.get("taxonomies", {}).values():
        files[entry["file"]] = entry["sha256"]
    for split in splits:
        if split == "sealed-v2":
            index = root / "data/packs/SEALED-V2.sha256"
            files[index.relative_to(root).as_posix()] = digest(index)
            entries = dict(line.split(maxsplit=1)[::-1] for line in index.read_text(encoding="utf-8").splitlines() if line.strip())
            for name in ("src.jsonl", "sealed.jsonl", "sealed.meta.jsonl"):
                relative = f"data/packs/{pack}/sealed-v2/{name}"
                files[relative] = entries[relative]
        elif split in {"test", "realistic"}:
            for suffix in ("jsonl", "meta.jsonl"):
                filename = f"{split}.{suffix}"
                files[f"data/packs/{pack}/{filename}"] = original["sha256"][filename]
        else:
            raise ValueError("Only the three frozen held-out splits are supported")
    return files


def source_files(root=ROOT):
    from fsi_ft import stats, clients, evaluate as shared_evaluate
    from labs.lab00 import managed_base
    from . import scoped_host
    paths = [Path(__file__), Path(infer.__file__), Path(evaluate.__file__),
             Path(previous.__file__), Path(stats.__file__), Path(scoped_select.__file__),
             Path(managed_base.__file__), Path(scoped_host.__file__),
             Path(clients.__file__), Path(shared_evaluate.__file__)]
    return {p.resolve().relative_to(ROOT.resolve()).as_posix(): digest(p) for p in paths}


def prepare_plan(draft, root=ROOT):
    """Add hashes without opening any held-out items; the owner supplies facts."""
    plan = json.loads(json.dumps(draft))
    files = {}
    for pack in plan["packs"]:
        files.update(dataset_files(pack, plan["splits"], root))
    plan["files"] = files
    plan["sources"] = source_files(root)
    plan["schema_version"] = 1
    plan["sample_policy"] = "one first final answer per item; no retry, reasoning fallback or test-set selection"
    plan["samples_per_item"] = 1
    return plan


def validate_plan(plan, root=ROOT, *, check_files=True, rebuild_selection=True):
    if plan.get("schema_version") != 1 or plan.get("task") != "T78" or plan.get("samples_per_item") != 1:
        raise ValueError("Expected the T78 one-sample scoped plan")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,80}", plan.get("id", "")):
        raise ValueError("Plan ID must be a safe immutable operation name")
    approval = plan.get("approval", {})
    authority_id = approval.get("override_id", approval.get("question_id"))
    if (approval.get("approved_by") != "copilot" or approval.get("status") != "approved"
            or authority_id not in {"O20", "Q64"} or not approval.get("scope")
            or (approval.get("override_id") and approval.get("question_id")
                and approval["override_id"] != approval["question_id"])):
        raise ValueError("The lead must approve this scope amendment before held-out loading")
    authority = plan.get("approval_ref", {})
    if not authority.get("path") or digest(path_in(root, authority["path"])) != authority.get("sha256"):
        raise ValueError("The exact O20 instruction or answered Q64 receipt is required")
    answer = read(path_in(root, authority["path"]))
    if authority_id == "O20":
        if (answer.get("id") != "O20" or answer.get("task_id") != "T78"
                or answer.get("approved_by") != "copilot"
                or not isinstance(answer.get("text"), str) or not answer["text"].strip()
                or approval.get("scope") != answer["text"]
                or approval.get("answer_sha256") != canonical_hash(answer["text"])):
            raise ValueError("Scope or authority differs from the exact O20 instruction")
        if (plan.get("splits") != ["sealed-v2"] or approval.get("allow_failed_gate_measurement")
                or any(spec.get("qualification") != "passes_validation_gate" for spec in plan.get("packs", {}).values())):
            raise ValueError("O20 directly authorizes passed-gate sealed-v2 measurement only")
    else:
        if (answer.get("id") != "Q64" or answer.get("task") != "T78"
                or answer.get("status") != "answered" or answer.get("answered_by") != "copilot"
                or answer.get("decision") not in {"allow_failed_gate_measurement", "approve_o20_scoped_measurement"}
                or not isinstance(answer.get("answer"), str) or not answer["answer"].strip()
                or approval.get("scope") != answer["answer"]
                or approval.get("answer_sha256") != canonical_hash(answer["answer"])):
            raise ValueError("Scope or authority differs from the answered Q64 receipt")
        if approval.get("allow_failed_gate_measurement") and answer["decision"] != "allow_failed_gate_measurement":
            raise ValueError("Q64 did not authorize failed-gate measurement")
    if not plan.get("packs") or set(plan["packs"]) - {"a-extract", "b-code"}:
        raise ValueError("O20 measures the two pilot packs only")
    if not plan.get("splits") or set(plan["splits"]) - set(SPLITS) or len(set(plan["splits"])) != len(plan["splits"]):
        raise ValueError("Invalid held-out splits")
    selection = plan["selection_ref"]
    if digest(path_in(root, selection["path"])) != selection["sha256"]:
        raise ValueError("Validation selection receipt changed")
    selected = read(path_in(root, selection["path"]))
    if rebuild_selection:
        scoped_select.check(selected, root=root)
    if (set(selected.get("tracks", {})) != {pack[0] for pack in plan["packs"]}
            or set(selected.get("packs", [])) != set(plan["packs"])
            or len(selected.get("packs", [])) != len(plan["packs"])):
        raise ValueError("Validation selection must declare exactly the plan's packs and tracks")
    if plan.get("sources") != source_files(root):
        raise ValueError("Capture or scoring source changed after freeze")
    expected = {}
    for pack, spec in plan["packs"].items():
        expected.update(dataset_files(pack, plan["splits"], root))
        options = spec["options"]
        if (set(options) != {"reasoning_effort", "max_completion_tokens", "temperature"}
                or options["reasoning_effort"] not in {"medium", "high"}
                or options["max_completion_tokens"] != 8192 or options["temperature"] != 1):
            raise ValueError("Requests must preserve the selected pilot settings")
        if set(spec["models"]) != set(ROLES):
            raise ValueError("Both untuned base and selected round-2 model are required")
        for role, model in spec["models"].items():
            if model["serving"] != ("managed" if role == "base" else "serverless"):
                raise ValueError("Unexpected serving route")
            if not model.get("deployment") or not model.get("identity") or not model.get("model"):
                raise ValueError("Every model needs an exact deployment and incarnation")
            deadline = datetime.fromisoformat(model["delete_by"])
            if deadline.tzinfo is None:
                raise ValueError("Deletion deadline must include its timezone")
            if role == "base" and not model.get("lifecycle_receipt"):
                raise ValueError("Managed Compute needs its durable lifecycle receipt")
        if spec.get("qualification") not in {"passes_validation_gate", "failed_gate_exploratory"}:
            raise ValueError("Report the observed validation qualification")
        if spec["qualification"] == "failed_gate_exploratory" and not approval.get("allow_failed_gate_measurement"):
            raise ValueError("A failed-gate model needs explicit exploratory measurement approval")
        chosen = selected["tracks"][pack[0]]
        qualification = "passes_validation_gate" if chosen["gate_status"] == "passed" else "failed_gate_exploratory"
        if (chosen["pack"] != pack or chosen["model"] != spec["models"]["round2"]["model"]
                or chosen["request_options"] != spec["options"] or qualification != spec["qualification"]
                or chosen["gate_status"] not in {"passed", "failed"}
                or chosen["exploratory"] != (qualification == "failed_gate_exploratory")):
            raise ValueError("Model, request options or qualification differs from validation selection")
    if plan.get("files") != expected:
        raise ValueError("Plan omits or changes a frozen dataset dependency")
    if check_files:
        for relative, expected_sha in expected.items():
            if digest(path_in(root, relative)) != expected_sha:
                raise ValueError("Frozen data changed: " + relative)
    return canonical_hash(plan)


def freeze(plan, root=ROOT):
    sha = validate_plan(plan, root)
    local = root / "outputs/round2/scoped" / plan["id"]
    immutable(local / "plan.json", plan)
    immutable(root / "evidence/round2/scoped" / plan["id"] / "plan.json", plan)
    return sha


def live_identity(settings, model):
    if model["serving"] == "serverless":
        identity = infer.deployment_identity(settings, model["deployment"], expected_model=model["model"])
        if model.get("lifecycle_receipt"):
            receipt = read(path_in(ROOT, model["lifecycle_receipt"]))
            if (receipt.get("status") != "ready" or receipt.get("name") != model["deployment"]
                    or receipt.get("model") != model["model"] or receipt.get("created_at") != identity["created_at"]
                    or receipt.get("account_sha256") != identity["account_sha256"]
                    or receipt.get("delete_by") != model["delete_by"]):
                raise ValueError("Serverless lifecycle ownership or original deadline changed")
        return identity
    from labs.lab00 import managed_base as mb
    from .scoped_host import ScopedManagedArm
    mb.NAME = model["deployment"]
    receipt = previous.read_managed_receipt(path_in(ROOT, model["lifecycle_receipt"]))
    lifecycle_identity = previous.receipt_identity(receipt, model["deployment"])
    created = receipt.get("deployment", {}).get("systemData", {}).get("createdAt")
    if not isinstance(created, str) or not created:
        raise ValueError("Managed receipt omitted the service creation identity")
    identity = {**lifecycle_identity, "service_created_at": created}
    if identity["account_sha256"] != mb.account_fingerprint(settings):
        raise ValueError("Managed receipt is for another configured account")
    previous.check_live_receipt(path_in(ROOT, model["lifecycle_receipt"]), lifecycle_identity)
    arm = ScopedManagedArm(settings)
    try:
        value = arm.get()
        if value is None or value.get("properties", {}).get("provisioningState") != "Succeeded":
            raise ValueError("Managed deployment is not ready")
        mb.verify_owned(value, receipt["request"])
        if (value.get("name") != model["deployment"]
                or value.get("systemData", {}).get("createdAt") != created):
            raise ValueError("Managed live deployment creation differs from the original receipt")
    finally:
        arm.client.close()
    if model["model"] != mb.MODEL or receipt["delete_by"] != model["delete_by"]:
        raise ValueError("Managed model asset or original deadline changed")
    return identity


def deadline_check(model, *, now=None):
    now = time.time() if now is None else now
    if datetime.fromisoformat(model["delete_by"]).timestamp() - now <= 150:
        raise ValueError("Too close to the original deletion deadline for a new request")


def public_safe(value, settings):
    """Refuse private environment strings without modifying scored model text.

    The dataset's invented email addresses are legitimate task content. Generic
    email replacement would change the answer and contaminate extraction scores.
    Responses are preserved exactly in ignored storage; private output is never
    silently rewritten into a different answer for the public archive.
    """
    from urllib.parse import urlparse
    text = json.dumps(value, ensure_ascii=False)
    values = {getattr(settings, key, "") for key in (
        "project_endpoint", "openai_endpoint", "subscription_id", "tenant_id",
        "resource_group", "account_name", "project_name")}
    values.update(urlparse(getattr(settings, key, "")).hostname for key in ("project_endpoint", "openai_endpoint"))
    if any(value and value in text for value in values):
        raise ValueError("Private environment content remains only in ignored raw responses; public archive refused")


def response_once(record, *, plan_sha, pack, role, split, spec, directory, call, before_call):
    """Persist intent before dispatch. A missing response never permits replay."""
    model = spec["models"][role]
    contract = {"plan_sha256": plan_sha, "pack": pack, "role": role, "split": split,
                "record_id": record["id"], "source_sha256": record["source_sha256"],
                "messages": record["messages"], "options": spec["options"],
                "deployment": model["deployment"], "identity_sha256": canonical_hash(model["identity"])}
    sha = canonical_hash(contract)
    response_path = directory / "responses" / f"{sha}.json"
    intent_path = directory / "intents" / f"{sha}.json"
    if response_path.exists():
        envelope = read(response_path)
        if (envelope.get("contract") != contract
                or envelope.get("response_sha256") != canonical_hash(envelope["response"])):
            raise ValueError("Saved response differs from its immutable request")
        return envelope
    if intent_path.exists():
        raise infer.PendingInferenceError("An unresolved first dispatch cannot be retried: " + sha)
    before_call()
    infer.write_once(intent_path, {"contract": contract, "at": stamp(), "status": "dispatch_may_have_been_sent"})
    response = call(contract)
    response["sample_id"] = sha
    envelope = {"contract": contract, "request_sha256": sha, "response": response,
                "response_sha256": canonical_hash(response)}
    infer.write_once(response_path, envelope)
    return envelope


def capture(plan, pack, role, split, *, root=ROOT, concurrency=4, settings=None,
            client=None, identity_reader=None, loader=None, enabled_check=enabled):
    enabled_check()
    plan_sha = validate_plan(plan, root)
    if pack not in plan["packs"] or role not in ROLES or split not in plan["splits"]:
        raise ValueError("Capture cell is outside the immutable plan")
    local = root / "outputs/round2/scoped" / plan["id"]
    if not (local / "plan.json").is_file() or read(local / "plan.json") != plan:
        raise ValueError("Freeze the plan before any held-out file is loaded")
    spec, model = plan["packs"][pack], plan["packs"][pack]["models"][role]
    directory = local / pack / role / split
    public = root / "evidence/round2/scoped" / plan["id"] / pack / role / split
    if (public / "result.json").exists():
        prior = read(public / "result.json")
        if prior["plan_sha256"] != plan_sha or prior["rows_sha256"] != canonical_hash(prior["rows"]):
            raise ValueError("Published result failed its content binding")
        return prior
    if not 1 <= concurrency <= 8:
        raise ValueError("Concurrency must be between one and eight")
    from fsi_ft.config import Settings
    settings = settings or Settings.load(root / ".env")
    identity_reader = identity_reader or live_identity
    def check():
        enabled_check()
        deadline_check(model)
        if identity_reader(settings, model) != model["identity"]:
            raise ValueError("Live deployment incarnation differs from frozen selection")
        deadline_check(model)
    check()
    # All static freeze and live admission checks above precede this loader.
    records = (loader or evaluate.load_records)(pack, split, root=root)
    if len(records) != evaluate.SIZES[split]:
        raise ValueError("Complete split required")
    with infer.file_lock(directory / "capture.lock"), ExitStack() as stack:
        # Check all intents before dispatching any new item, including a
        # crashed later item in a previous concurrent invocation.
        for intent in (directory / "intents").glob("*.json"):
            if not (directory / "responses" / intent.name).is_file():
                raise infer.PendingInferenceError("Unresolved dispatch blocks the entire capture cell")
        if client is None:
            from .scoped_host import ScopedCliCredential
            from fsi_ft.clients import make_client, TOKEN_SCOPE
            credential = previous.SerialTokenCredential(
                ScopedCliCredential(settings), settings.tenant_id, TOKEN_SCOPE)
            credential.get_token(TOKEN_SCOPE, tenant_id=settings.tenant_id)
            client = stack.enter_context(make_client(settings, timeout=120, max_retries=0, credential=credential))
        pacer = (infer.QuotaPacer(model["identity"]["rate_limits"], local / "pacing" / (canonical_hash(model["identity"]) + ".json"))
                 if model["serving"] == "serverless" and identity_reader is live_identity else None)
        def one(record):
            def before():
                if pacer:
                    pacer.acquire({"messages": record["messages"], "options": spec["options"]})
                check()
            envelope = response_once(record, plan_sha=plan_sha, pack=pack, role=role,
                split=split, spec=spec, directory=directory, before_call=before,
                call=lambda contract: infer._capture(client, contract, settings=None))
            print(json.dumps({"event": "captured", "pack": pack, "role": role, "split": split, "id": record["id"]}), flush=True)
            return envelope
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            raw = list(pool.map(one, records))
        kind = pack.split("-", 1)[1]
        rows = [evaluate.score_samples(record, [item["response"]], kind) for record, item in zip(records, raw, strict=True)]
        summary = evaluate.summarize(rows, kind)
        summary["telemetry"] = summarize_telemetry([x["response"] for x in raw], None)
        result = {"schema_version": 1, "task": "T78", "plan_sha256": plan_sha,
                  "pack": pack, "role": role, "split": split, "complete": True,
                  "qualification": spec["qualification"], "summary": summary,
                  "rows": rows, "rows_sha256": canonical_hash(rows),
                  "raw_sha256": canonical_hash(raw), "options": spec["options"],
                  "identity": model["identity"], "completed_at": stamp()}
        public_safe([raw, result], settings)
        immutable(public / "raw.json", raw)
        immutable(public / "result.json", result)
        return result


def report(plan, root=ROOT):
    """Recompute paired statistics from complete saved answers, not datasets."""
    plan_sha = validate_plan(plan, root, check_files=False, rebuild_selection=False)
    public = root / "evidence/round2/scoped" / plan["id"]
    cells = []
    for pack, spec in plan["packs"].items():
        kind = pack.split("-", 1)[1]
        metric = "field_f1" if kind == "extract" else "accuracy"
        for split in plan["splits"]:
            results = {}
            for role in ROLES:
                path = public / pack / role / split / "result.json"
                if path.exists():
                    value = read(path)
                    raw = read(path.with_name("raw.json"))
                    if (value["plan_sha256"] != plan_sha or value["raw_sha256"] != canonical_hash(raw)
                            or value["rows_sha256"] != canonical_hash(value["rows"])):
                        raise ValueError("Saved capture content changed")
                    if len(value["rows"]) != evaluate.SIZES[split]:
                        raise ValueError("A partial capture cannot enter a paired report")
                    rescored = [evaluate.score_samples(row, [item["response"]], kind)
                                for row, item in zip(value["rows"], raw, strict=True)]
                    if canonical_hash(rescored) != value["rows_sha256"]:
                        raise ValueError("Saved scores differ from first-response recomputation")
                    results[role] = value
            cell = {"pack": pack, "split": split, "metric": metric,
                    "qualification": spec["qualification"], "status": "unmeasured",
                    "available_roles": list(results)}
            if set(results) == set(ROLES):
                comparison = evaluate.compare_rows(results["base"]["rows"], results["round2"]["rows"], kind, resamples=2000)
                cell.update(status="measured", comparison=comparison,
                            base=evaluate.summarize(results["base"]["rows"], kind),
                            round2=evaluate.summarize(results["round2"]["rows"], kind))
            cells.append(cell)
    return {"task": "T78", "plan_sha256": plan_sha, "cells": cells,
            "caveat": "Untuned gpt-oss-20b uses Managed Compute and tuned models use serverless. Weight identity, runtime and quantization equivalence are UNVERIFIED; the paired difference does not isolate fine-tuning.",
            "agreement_gate": "Not measured in O20's one-sample scoped comparison; no auto-accept claim."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("--draft", type=Path, required=True)
    prep.add_argument("--output", type=Path, required=True)
    for command in ("freeze", "capture", "report"):
        p = sub.add_parser(command)
        p.add_argument("--plan", type=Path, required=True)
        if command == "capture":
            p.add_argument("--pack", choices=("a-extract", "b-code"), required=True)
            p.add_argument("--role", choices=ROLES, required=True)
            p.add_argument("--split", choices=SPLITS, required=True)
            p.add_argument("--concurrency", type=int, default=4)
        elif command == "report":
            p.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        immutable(args.output, prepare_plan(read(args.draft)))
        print(json.dumps({"prepared": str(args.output)}))
        return
    plan = read(args.plan)
    if args.command == "freeze":
        print(json.dumps({"plan_sha256": freeze(plan)}))
    elif args.command == "capture":
        result = capture(plan, args.pack, args.role, args.split, concurrency=args.concurrency)
        print(json.dumps({"complete": result["complete"], "summary": result["summary"]}))
    else:
        immutable(args.output, report(plan))
        print(json.dumps({"report": str(args.output)}))


if __name__ == "__main__":
    main()
