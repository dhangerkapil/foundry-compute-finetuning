"""Journalled sequential workflow validation, with gold isolated from inference.

Prepare, review and commit ``plan.json`` before capture. The default loader
accepts only independently reviewed round3/val sidecars. This module cannot
load a held-out split, create a host, choose a model, or renew a deadline.

The caller supplies three live adapters: ``ready(step, model)`` must verify
the exact owned host and return its frozen identity; ``before_request`` must
pace and account for the request inside that host's remaining window; and
``call(step, request)`` makes one request with SDK retries disabled. The
``serverless_call`` factory reuses the existing first-answer transport.
``public_check`` must apply the project's confidentiality check before any
public write. These dependencies are explicit so a fixture cannot quietly
substitute for a working cloud lifecycle. Run live captures as durable jobs.

Only original packet messages and the captured, explicitly untrusted
extractor proposal reach the coder. Extraction schema, grounding and raw
escalation checks run before coding. Rules requiring the code run afterward.
Independent gold enters score_case only after both sequential samples exist.
No appetite response is invented; submission workflows retain abstention
when their separately captured appetite step is absent.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import time

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, stamp
from labs.round2 import infer
from . import evaluate, workflow_gold, workflows

ROOT = Path(__file__).resolve().parents[2]
KIND = "round3-sequential-workflow-validation-v1"
PREREGISTRATION = "evidence/round3/preregistration.json"
SOURCES = ("labs/round3/workflow_capture.py", "labs/round3/workflow_gold.py",
    "labs/round3/workflows.py", "labs/round3/evaluate.py", "labs/round3/score.py",
    "labs/round2/infer.py", "labs/lab03a_disputes/rules.py",
    "labs/lab03b_settlement/rules.py", "labs/lab03c_complaints/rules.py",
    "labs/lab03d_claims/rules.py", "labs/lab03d_claims/appetite.py",
    "harness/fsi_ft/data.py", "harness/fsi_ft/evaluate.py", "harness/fsi_ft/stats.py",
    "setup/requirements.txt")
STEPS = ("extract", "code")


def locations(operation_id, *, root=ROOT):
    if not isinstance(operation_id, str) or re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", operation_id) is None:
        raise ValueError("A safe unique workflow operation ID is required")
    root = Path(root)
    return (root / "outputs/round3/workflows" / operation_id,
            root / "evidence/round3/workflows" / operation_id)


def _read(path):
    return json.loads(Path(path).read_bytes())


def _model(value):
    if (not isinstance(value, dict) or set(value) != {"identity", "options", "lifecycle", "delete_by"}
            or not isinstance(value["lifecycle"], dict) or not value["lifecycle"]
            or not isinstance(value["identity"], dict)
            or not isinstance(value["identity"].get("deployment"), str) or not value["identity"]["deployment"]):
        raise ValueError("Both workflow steps need a frozen identity, lifecycle, deadline and options")
    workflows.artifact_options_binding(value["identity"], value["options"])
    deadline = datetime.fromisoformat(value["delete_by"].replace("Z", "+00:00"))
    if deadline.tzinfo is None:
        raise ValueError("Workflow host deadline requires an explicit timezone")
    return deadline.timestamp()


def _registration(root):
    raw = workflow_gold._bytes(Path(root), PREREGISTRATION, committed=True)
    spec = evaluate.registration(json.loads(raw), root=Path(root))
    return spec, {"path": PREREGISTRATION, "sha256": hashlib.sha256(raw).hexdigest()}


def _registered_options(lab, models, spec):
    for step, pack in zip(STEPS, workflows.WORKFLOW_PACKS[lab], strict=True):
        if models[step]["options"] != spec["request_options"][pack]:
            raise ValueError("Workflow " + step + " options differ from the committed preregistration")


def _corpus(loaded, lab, prompts, models):
    """Summarize the reviewed loader result without passing gold to requests."""
    if (loaded.get("lab") != lab or loaded.get("split") != evaluate.SPLIT
            or loaded.get("pack") != workflows.WORKFLOW_PACKS[lab][0]
            or not loaded.get("rows")):
        raise ValueError("A complete reviewed validation workflow is required")
    cases = []
    for row in loaded["rows"]:
        record, context = row["record"], row["context"]
        evaluate.check_record(record, validation=True)
        cid = record["id"]
        if (record["pack"] != loaded["pack"] or record["subtask"] not in workflows.WORKFLOWS[lab]
                or record["source_sha256"] != loaded["source_sha256"]
                or context.get("raw_text") != record["messages"][1]["content"]
                or set(context) - (workflows.CONTEXT[lab] | {"raw_text"})
                or record["request_options"] != models["extract"]["options"]):
            raise ValueError("Workflow validation input, ingress context or extraction options differ")
        # Recheck the exact packet/schema/gold join, never reconstruct gold.
        oracle = workflow_gold.oracle_run(record, row["sidecar"], context, row["code_schema"])
        if row.get("oracle") != oracle:
            raise ValueError("Workflow loader oracle binding differs")
        contract = workflows.workflow_contract(lab=lab, subtask=record["subtask"],
            extract_schema=record["schema"], code_schema=row["code_schema"],
            code_system_prompt=prompts[cid], code_options=models["code"]["options"])
        cases.append({"case_id": cid, "record_binding_sha256": record["binding_sha256"],
            "context_sha256": canonical_hash(context), "sidecar_sha256": canonical_hash(row["sidecar"]),
            "workflow_contract": contract})
    ids = [item["case_id"] for item in cases]
    if len(set(ids)) != len(ids) or set(prompts) != set(ids):
        raise ValueError("Workflow prompts must cover the exact unique validation case set")
    return {"pack": loaded["pack"], "source_sha256": loaded["source_sha256"],
        "hash_receipt_sha256": loaded["hash_receipt_sha256"],
        "sidecar_raw_sha256": loaded["sidecar_raw_sha256"],
        "val_jsonl_sha256": loaded["val_jsonl_sha256"], "cases": cases}


def prepare_plan(operation_id, lab, role, *, contexts, code_prompts, models, root=ROOT,
                 loader=workflow_gold.load_validation):
    """Return a prospective validation-only plan; caller writes and commits it."""
    locations(operation_id, root=root)
    if lab not in workflows.WORKFLOWS or not isinstance(role, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", role):
        raise ValueError("Choose a known workflow and explicit model role")
    if set(models) != set(STEPS):
        raise ValueError("Workflow needs exactly one extractor and coder")
    for model in models.values():
        _model(model)
    spec, registration_ref = _registration(root)
    _registered_options(lab, models, spec)
    loaded = loader(lab, contexts=contexts, preregistration=spec, root=root, split=evaluate.SPLIT)
    corpus = _corpus(loaded, lab, code_prompts, models)
    hashes = {}
    for name in SOURCES:
        raw = (Path(root) / name).read_bytes()
        workflow_gold._committed(Path(root), name, raw)
        hashes[name] = workflows.input_hash(raw.decode("utf-8"))
    plan = {"schema_version": 1, "task": "T83", "kind": KIND, "id": operation_id,
        "lab": lab, "role": role, "split": evaluate.SPLIT, "sample_indices": [0, 1],
        "contexts": deepcopy(contexts), "code_prompts": deepcopy(code_prompts),
        "models": deepcopy(models), "corpus": corpus, "source_hashes": hashes,
        "preregistration_reference": registration_ref,
        "sequence": ["extract", "deterministic_prechecks", "code", "final_rules"],
        "note": "Validation calibration only; no held-out gain or live appetite claim"}
    return {**plan, "plan_sha256": canonical_hash(plan)}


def _admitted(reference, root):
    if not isinstance(reference, dict) or set(reference) != {"path", "sha256"}:
        raise ValueError("Workflow capture needs an exact committed plan reference")
    name = reference["path"]
    if (not isinstance(name, str) or "\\" in name or ".." in name.split("/")
            or not name.startswith("evidence/round3/workflows/") or not name.endswith("/plan.json")):
        raise ValueError("Workflow plan must be in its own evidence directory")
    path = Path(root) / name
    if path.resolve() != Path(root).resolve() / name or hash_file(path) != reference["sha256"]:
        raise ValueError("Workflow plan path or bytes changed")
    workflow_gold._committed(Path(root), name, path.read_bytes())
    plan = _read(path)
    _, public = locations(plan["id"], root=root)
    if path != public / "plan.json" or type(plan.get("schema_version")) is not int or any(plan.get(k) != v for k, v in {
            "schema_version": 1, "task": "T83", "kind": KIND,
            "split": evaluate.SPLIT, "sample_indices": [0, 1]}.items()):
        raise ValueError("Plan is not the two-sample validation workflow contract")
    if plan.get("plan_sha256") != canonical_hash({k: v for k, v in plan.items() if k != "plan_sha256"}):
        raise ValueError("Workflow plan binding changed")
    if set(plan.get("source_hashes", {})) != set(SOURCES) or set(plan.get("models", {})) != set(STEPS):
        raise ValueError("Workflow plan omits implementation or model bindings")
    for model in plan["models"].values():
        _model(model)
    spec, registration_ref = _registration(root)
    if plan.get("preregistration_reference") != registration_ref:
        raise ValueError("Committed workflow preregistration changed after plan preparation")
    _registered_options(plan["lab"], plan["models"], spec)
    return plan, spec


def _unchanged(plan, reference, root):
    if (hash_file(Path(root) / reference["path"]) != reference["sha256"]
            or hash_file(Path(root) / PREREGISTRATION) != plan["preregistration_reference"]["sha256"]
            or any(hash_file(Path(root) / name) != sha for name, sha in plan["source_hashes"].items())):
        raise ValueError("Committed workflow implementation, preregistration or plan changed during capture")


def precheck(extraction, schema, context, lab, subtask):
    """Extraction-only rules; no coding prediction or target can enter here."""
    parsed, errors = workflows.parse(extraction, schema)
    docs = workflows.documents(context["raw_text"])
    grounding = ([] if docs else ["PACKET_DOCUMENT_HEADERS_REQUIRED"])
    if parsed is not None and not errors:
        grounding += workflows.source_errors(parsed, docs)
    flags = []
    if lab == "3B" and workflows.settlement.HOLD_WORDS.search(context["raw_text"]):
        flags.append("LEGAL_OR_REGULATORY_HOLD")
    if lab == "3C":
        flags += sorted(workflows.complaint.detect_notices(context["raw_text"], context.get("jurisdiction", "UNKNOWN")))
        flags += context.get("prior_flags", [])
    if lab == "3D" and subtask == "fnol" and workflows.claims.INJURY_CUES.search(context["raw_text"]):
        flags.append("INJURY_REVIEW")
    value = {"schema_valid": not errors, "schema_errors": errors, "grounding_errors": grounding,
        "all_values_known": not errors and workflows.known(parsed), "flags": sorted(set(flags)),
        "context_sha256": canonical_hash(context), "scope": "pre-code checks only; not release authority"}
    return {**value, "precheck_sha256": canonical_hash(value)}


def serverless_call(clients):
    """Create the single-dispatch adapter from already bounded SDK clients."""
    if set(clients) != set(STEPS) or any(getattr(client, "max_retries", None) != 0 for client in clients.values()):
        raise ValueError("Both bounded SDK clients must disable automatic retries")
    return lambda step, request: infer._capture(clients[step], request)


def _first_answer(local, public, contract, step, *, call, before, public_check, root):
    sid = canonical_hash(contract)
    suffix = Path("sample" + str(contract["sample_index"])) / step / (sid + ".json")
    path, target = local / suffix, public / suffix
    intent = path.with_suffix(".intent.json")
    if not path.exists():
        if intent.exists():
            raise infer.PendingInferenceError("Unresolved workflow first dispatch cannot be repeated")
        before(step, contract)
        infer.write_once(intent, {"contract": contract, "at": stamp(), "status": "dispatch_may_have_been_sent"})
        body = contract["request"]
        response = deepcopy(call(step, {"deployment": contract["identity"]["deployment"],
            "messages": deepcopy(body["messages"]), "options": deepcopy(body["options"])}))
        response.update(sample_id=sid, sample_index=contract["sample_index"])
        infer.write_once(path, {"contract": contract, "response": response, "response_sha256": canonical_hash(response)})
    envelope = _read(path)
    response = envelope.get("response", {})
    if (envelope.get("contract") != contract or envelope.get("response_sha256") != canonical_hash(response)
            or response.get("sample_id") != sid or response.get("sample_index") != contract["sample_index"]
            or response.get("attempts") != 1 or response.get("sdk_max_retries") != 0
            or not isinstance(response.get("output"), str)
            or response.get("error") is not None and response["output"] != ""):
        raise ValueError("Saved workflow first answer differs from its exact no-retry contract")
    if not intent.is_file() or _read(intent).get("contract") != contract:
        raise ValueError("Workflow answer lacks its exact dispatch intent")
    public_check(envelope)
    evaluate.write_candidate(target, envelope)
    raw = target.read_text(encoding="utf-8")
    return response, {"raw_json": raw, "reference": {"path": target.relative_to(root).as_posix(), "sha256": hash_file(target)}}


def capture_validation(reference, *, ready, before_request, call, public_check, root=ROOT,
                       loader=workflow_gold.load_validation, enable_check=enabled):
    """Capture complete linked validation cases and freeze the .99 agreement gate.

    Adapters receive no record, sidecar, oracle, gold, or expected ticket.
    A failed request is an immutable first answer. A thrown transport exception
    leaves an unresolved dispatch that blocks the entire cell on resume.
    """
    root = Path(root)
    enable_check(root)
    plan, spec = _admitted(reference, root)
    _unchanged(plan, reference, root)
    local, public = locations(plan["id"], root=root)
    with infer.file_lock(local / "capture.lock"):
        for intent in local.rglob("*.intent.json"):
            if not intent.with_name(intent.name.removesuffix(".intent.json") + ".json").is_file():
                raise infer.PendingInferenceError("Unresolved intent blocks this entire workflow cell")
        loaded = loader(plan["lab"], contexts=plan["contexts"], preregistration=spec, root=root, split=evaluate.SPLIT)
        if _corpus(loaded, plan["lab"], plan["code_prompts"], plan["models"]) != plan["corpus"]:
            raise ValueError("Reviewed workflow inputs or gold changed after registration")
        public_check(plan)
        expected_journals, scored, case_refs = set(), [], []

        def before(step, contract):
            model = deepcopy(plan["models"][step])
            body = contract["request"]
            before_request(step, {"messages": deepcopy(body["messages"]), "options": deepcopy(body["options"])}, deepcopy(model))
            enable_check(root)
            _unchanged(plan, reference, root)
            if _model(model) - time.time() <= 150:
                raise ValueError("Insufficient immutable host window for a workflow request")
            if ready(step, deepcopy(model)) != plan["models"][step]["identity"]:
                raise ValueError("Workflow live deployment incarnation changed")

        for joined, registered in zip(loaded["rows"], plan["corpus"]["cases"], strict=True):
            record, context = joined["record"], joined["context"]
            cid, contract = record["id"], registered["workflow_contract"]
            case_dir = "case-" + workflows.input_hash(cid)
            case_local, case_public = local / case_dir, public / case_dir
            proof = {"workflow_contract": contract, "code_system_prompt": plan["code_prompts"][cid],
                "raw_text": context["raw_text"], "steps": {step: [] for step in STEPS}}
            predictions, checks = [], []
            common = {"plan_sha256": plan["plan_sha256"], "case_id": cid,
                "source_sha256": record["source_sha256"], "input_sha256": workflows.input_hash(context["raw_text"]),
                "split": evaluate.SPLIT, "role": plan["role"], "lab": plan["lab"], "subtask": record["subtask"],
                "workflow_contract_sha256": canonical_hash(contract)}
            for sample in (0, 1):
                outputs = {}
                for step, pack, schema in (("extract", record["pack"], record["schema"]),
                        ("code", workflows.WORKFLOW_PACKS[plan["lab"]][1], joined["code_schema"])):
                    if step == "extract":
                        body = {"messages": deepcopy(record["messages"]), "options": deepcopy(plan["models"][step]["options"])}
                    else:
                        checks.append(precheck(outputs["extract"]["output"], record["schema"], context, plan["lab"], record["subtask"]))
                        body = workflows.build_code_request(case_id=cid, source_sha256=record["source_sha256"],
                            raw_text=context["raw_text"], extraction_capture={**{key: common[key] for key in
                            ("case_id", "source_sha256", "input_sha256")}, "sample_index": sample,
                            "response": outputs["extract"], "response_sha256": canonical_hash(outputs["extract"])},
                            contract=contract, extract_schema=record["schema"], code_schema=schema,
                            code_system_prompt=proof["code_system_prompt"])
                    request = {**common, "sample_index": sample, "pack": pack, "schema_sha256": canonical_hash(schema),
                        "identity": deepcopy(plan["models"][step]["identity"]), "request": body}
                    if step == "code":
                        request["precheck_sha256"] = checks[-1]["precheck_sha256"]
                    response, journal = _first_answer(case_local, case_public, request, step,
                        call=call, before=before, public_check=public_check, root=root)
                    outputs[step] = response
                    proof["steps"][step].append(journal)
                    expected_journals.add(journal["reference"]["path"])
                predictions.append(workflows.adapt(lab=plan["lab"], subtask=record["subtask"],
                    extraction=outputs["extract"]["output"], coding=outputs["code"]["output"], context=context,
                    extract_schema=record["schema"], code_schema=joined["code_schema"]))
            # This is the first use of independent gold in prediction scoring.
            row = workflows.score_case(case_id=cid, source_sha256=record["source_sha256"], split=evaluate.SPLIT,
                role=plan["role"], prediction=predictions[0], repeat=predictions[1], extract_schema=record["schema"],
                code_schema=joined["code_schema"], sidecar=joined["sidecar"], capture_proof=proof)
            value = {"case_id": cid, "plan_sha256": plan["plan_sha256"], "row": row,
                "prechecks": checks, "predictions": predictions,
                "journal_references": {step: [v["reference"] for v in proof["steps"][step]] for step in STEPS}}
            public_check(value)
            evaluate.write_candidate(case_public / "result.json", value)
            case_refs.append({"path": (case_public / "result.json").relative_to(root).as_posix(),
                              "sha256": hash_file(case_public / "result.json")})
            scored.append(row)
        actual = {p.relative_to(root).as_posix() for p in public.glob("case-*/sample*/*/*.json")}
        if actual != expected_journals:
            raise ValueError("Unreported workflow answer exists in the capture cell")
        local_answers = {p.relative_to(local).as_posix() for p in local.glob("case-*/sample*/*/*.json")
                         if not p.name.endswith(".intent.json")}
        if local_answers != {str(Path(name).relative_to(public.relative_to(root))).replace("\\", "/") for name in expected_journals}:
            raise ValueError("Unreported local workflow answer exists in the capture cell")
        gate = workflows.freeze_gate(scored, expected_ids=[row["case_id"] for row in plan["corpus"]["cases"]], role=plan["role"])
        result = {"schema_version": 1, "task": "T83", "kind": KIND, "split": evaluate.SPLIT,
            "plan_reference": deepcopy(reference), "complete": True, "rows": scored,
            "case_references": case_refs, "gate": gate,
            "summary": workflows.summarize(scored, gate=gate, role=plan["role"]),
            "note": "Validation calibration only; not held-out evidence or a population precision guarantee"}
        result["result_sha256"] = canonical_hash(result)
        public_check(result)
        evaluate.write_candidate(public / "result.json", result)
        return result
