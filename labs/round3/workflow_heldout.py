"""Evaluation-only sealed workflow capture under the existing held-out freeze.

No preparation function opens sealed items. First prepare, review and commit a
workflow-phase ``heldout`` plan and its validation gates, then freeze it. Prepare
and commit this module's run plan before ``capture``. The separate run plan pins
this driver and the sequential/rules implementation without modifying the older
held-out plan format. Hosts, gold and validation gates are never created here.

Gold receipt: evidence/round3/workflow-gold/{pack}.sealed-v3.json, version 1,
kind workflow-sealed-gold-hashes, split sealed-v3, pack, sidecar {path, sha256},
reviews [{path, sha256}]. The fixed sidecar path is
data/packs/{pack}/sealed-v3/workflow.meta.jsonl and is in joint_gold_files.
Each independently reviewed sidecar carries the usual gold/binding/provenance
fields plus ``ingress`` (only the workflow's ingress keys, without raw_text).
Review receipts below evidence/round3/workflow-gold/sealed-reviews/ bind the
complete sidecar payload map, excluding only review_receipt_sha256 as in the
validation loader. No packet, registered metadata or gold is rewritten.

Only load_cases opens held-out items, after both committed plans, the existing
freeze, source hashes and independent review metadata have been checked. Its
joined gold is never passed to prediction transports. Submission appetite is
not implemented here and explicitly keeps that workflow incomplete.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import time

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from fsi_ft.stats import paired_bootstrap
from labs.lab00.run_cloud import enabled
from labs.round2 import infer
from . import evaluate, heldout, workflow_capture as sequential, workflow_gold, workflows

ROOT = Path(__file__).resolve().parents[2]
SPLIT = "sealed-v3"
KIND = "round3-sealed-workflow-capture-v1"
SOURCES = tuple(dict.fromkeys((*sequential.SOURCES, *heldout.SOURCES,
                              "labs/round3/workflow_heldout.py")))
REVIEW_DIRECTORY = "evidence/round3/workflow-gold/sealed-reviews/"


def _seal(value, key):
    return {**value, key: canonical_hash({k: v for k, v in value.items() if k != key})}


def _metadata(reference, *, prefix, root):
    if (not isinstance(reference, dict) or set(reference) != {"path", "sha256"}
            or not isinstance(reference["path"], str) or not reference["path"].startswith(prefix)
            or not reference["path"].endswith(".json")
            or not workflows.SHA.fullmatch(str(reference["sha256"]))):
        raise ValueError("A fixed committed metadata receipt is required")
    raw = workflow_gold._bytes(root, reference["path"], reference["sha256"], committed=True)
    return json.loads(raw)


def _frozen(evaluation_reference, *, root):
    plan, commit = heldout.validate_plan_reference(evaluation_reference, root=root)
    if plan["phase"] != "workflow" or plan["samples_per_item"] != 2 or SPLIT not in plan["splits"]:
        raise ValueError("Sealed workflows require an admitted two-sample workflow phase")
    expected = {"task": "T83", "plan_reference": evaluation_reference,
                "plan_sha256": plan["plan_sha256"], "plan_commit": commit, "phase": "workflow"}
    path = root / f"outputs/round3/heldout/{plan['id']}/freeze.json"
    if not path.is_file() or json.loads(path.read_bytes()) != expected:
        raise ValueError("Freeze the committed evaluation plan before preparing sealed workflow capture")
    return plan


def _gold_metadata(reference, pack, evaluation, *, root):
    receipt = _metadata(reference, prefix="evidence/round3/workflow-gold/", root=root)
    if (reference["path"] != f"evidence/round3/workflow-gold/{pack}.sealed-v3.json"
            or type(receipt.get("schema_version")) is not int
            or any(receipt.get(k) != v for k, v in {"schema_version": 1,
                "kind": "workflow-sealed-gold-hashes", "split": SPLIT, "pack": pack}.items())):
        raise ValueError("Gold receipt is not this pack's sealed workflow contract")
    sidecar = receipt.get("sidecar", {})
    relative = f"data/packs/{pack}/sealed-v3/workflow.meta.jsonl"
    if (sidecar.get("path") != relative or not workflows.SHA.fullmatch(str(sidecar.get("sha256")))
            or evaluation.get("joint_gold_files", {}).get(relative) != sidecar["sha256"]):
        raise ValueError("Workflow sidecar is not bound to the approved held-out freeze")
    refs = receipt.get("reviews")
    if not isinstance(refs, list) or not refs or len({r.get("path") for r in refs}) != len(refs):
        raise ValueError("Independent sealed review receipts are required")
    reviews = {}
    for ref in refs:
        review = _metadata(ref, prefix=REVIEW_DIRECTORY, root=root)
        if (review.get("kind") != "independent-workflow-gold-review"
                or type(review.get("schema_version")) is not int or review["schema_version"] != 1
                or review.get("split") != SPLIT or review.get("pack") != pack
                or review.get("verdict") != "approve"):
            raise ValueError("Sealed workflow review is not an independent approval")
        reviews[ref["sha256"]] = review
    return receipt, reviews


def _sources(root):
    result = {}
    for relative in SOURCES:
        raw = workflow_gold._bytes(root, relative, committed=True)
        result[relative] = hashlib.sha256(raw).hexdigest()
    return result


def _models(models, evaluation, lab, role):
    if set(models) != set(sequential.STEPS):
        raise ValueError("Both sequential steps need live lifecycle adapters")
    for step, pack in zip(sequential.STEPS, workflows.WORKFLOW_PACKS[lab], strict=True):
        sequential._model(models[step])
        cell = evaluation["packs"][pack]
        expected = cell["models"].get(role, {})
        if (expected.get("status") != "ready" or models[step]["identity"] != expected.get("identity")
                or models[step]["delete_by"] != expected.get("delete_by")
                or models[step]["options"] != cell["options"]):
            raise ValueError("Workflow lifecycle differs from the exact frozen live model")


def prepare_plan(operation_id, evaluation_reference, lab, role, *, gold_reference, models, root=ROOT):
    """Prepare metadata only; caller writes, reviews and commits this run plan."""
    root = Path(root)
    sequential.locations(operation_id, root=root)
    evaluation = _frozen(evaluation_reference, root=root)
    if lab not in evaluation["workflows"] or role not in evaluation["gates"].get(lab, {}):
        raise ValueError("Workflow/role is unavailable in the frozen evaluation")
    _models(models, evaluation, lab, role)
    _gold_metadata(gold_reference, workflows.WORKFLOW_PACKS[lab][0], evaluation, root=root)
    gate_reference = evaluation["gates"][lab][role]
    _metadata(gate_reference, prefix="evidence/round3/", root=root)
    return _seal({"schema_version": 1, "task": "T83", "kind": KIND, "id": operation_id,
        "lab": lab, "role": role, "split": SPLIT, "sample_indices": [0, 1],
        "evaluation_reference": deepcopy(evaluation_reference), "gold_reference": deepcopy(gold_reference),
        "gate_reference": deepcopy(gate_reference), "models": deepcopy(models),
        "source_hashes": _sources(root), "statistics": deepcopy(heldout.STATISTICS),
        "note": "Frozen validation gate; no recalibration or appetite response substitution"}, "plan_sha256")


def _admit(reference, *, root):
    plan = _metadata(reference, prefix="evidence/round3/workflows/", root=root)
    if (type(plan.get("schema_version")) is not int or any(plan.get(k) != v for k, v in {
            "schema_version": 1, "task": "T83", "kind": KIND, "split": SPLIT,
            "sample_indices": [0, 1], "statistics": heldout.STATISTICS}.items())
            or reference["path"] != f"evidence/round3/workflows/{plan.get('id')}/plan.json"
            or plan != _seal(plan, "plan_sha256")):
        raise ValueError("Sealed workflow plan changed or belongs to another phase")
    sequential.locations(plan["id"], root=root)
    if plan["source_hashes"] != _sources(root):
        raise ValueError("Committed sealed workflow source changed")
    evaluation = _frozen(plan["evaluation_reference"], root=root)
    lab, role = plan["lab"], plan["role"]
    if (lab not in evaluation["workflows"]
            or plan["gate_reference"] != evaluation["gates"].get(lab, {}).get(role)):
        raise ValueError("Run gate is not the frozen workflow role gate")
    _models(plan["models"], evaluation, lab, role)
    receipt, reviews = _gold_metadata(plan["gold_reference"], workflows.WORKFLOW_PACKS[lab][0], evaluation, root=root)
    gate = _metadata(plan["gate_reference"], prefix="evidence/round3/", root=root)
    return plan, evaluation, receipt, reviews, gate


def _reviewed(sidecars, reviews, pack):
    payloads = {row["case_id"]: canonical_hash(workflow_gold.review_payload(row)) for row in sidecars}
    for row in sidecars:
        provenance = row.get("provenance", {})
        author, reviewer = provenance.get("author"), provenance.get("reviewer")
        if (not isinstance(author, str) or not author.strip() or not isinstance(reviewer, str)
                or not reviewer.strip() or author.strip().casefold() == reviewer.strip().casefold()):
            raise ValueError("Sealed gold requires independent named author and reviewer")
        review = reviews.get(provenance.get("review_receipt_sha256"), {})
        expected = {"schema_version": 1, "kind": "independent-workflow-gold-review", "split": SPLIT,
            "pack": pack, "author": provenance.get("author"), "reviewer": provenance.get("reviewer"),
            "verdict": "approve", "case_payloads": payloads}
        if any(review.get(k) != v for k, v in expected.items()):
            raise ValueError("Independent review does not bind the full sealed sidecar item set")


def load_cases(reference, *, root=ROOT):
    """Evaluation-only exact join; all admission checks precede held-out reads."""
    root = Path(root)
    plan, evaluation, receipt, reviews, gate = _admit(reference, root=root)
    lab, role = plan["lab"], plan["role"]
    extract_pack, code_pack = workflows.WORKFLOW_PACKS[lab]
    ref = receipt["sidecar"]
    raw = workflow_gold._bytes(root, ref["path"], ref["sha256"], committed=True)
    sidecars = evaluate._lines(raw)
    if (not sidecars or any(not isinstance(row, dict) or not isinstance(row.get("case_id"), str) for row in sidecars)
            or len({row["case_id"] for row in sidecars}) != len(sidecars)):
        raise ValueError("Nonempty independently reviewed sealed sidecars are required")
    _reviewed(sidecars, reviews, extract_pack)
    # The existing evaluation loader is the sole reader of sealed packet files.
    records = heldout.load_records(plan["evaluation_reference"], extract_pack, SPLIT, role=role, root=root)
    index = {r["id"]: r for r in records}
    wanted = {r["id"] for r in records if r["subtask"] in workflows.WORKFLOWS[lab]}
    joined = {}
    for row in sidecars:
        cid = row.get("case_id")
        record = index.get(cid)
        if (record is None or cid in joined or row.get("lab") not in workflows.WORKFLOWS
                or workflows.WORKFLOW_PACKS[row["lab"]][0] != extract_pack
                or row.get("subtask") != record["subtask"]
                or row["subtask"] not in workflows.WORKFLOWS[row["lab"]]):
            raise ValueError("Sidecar is not a unique original extraction-case join")
        joined[cid] = row
    if not wanted or {cid for cid, row in joined.items() if row["lab"] == lab} != wanted:
        raise ValueError("Every sealed workflow case requires independent gold")
    loaded = []
    for record in records:
        if record["id"] not in wanted:
            continue
        row = joined[record["id"]]
        ingress = row.get("ingress")
        if not isinstance(ingress, dict) or set(ingress) - workflows.CONTEXT[lab]:
            raise ValueError("Reviewed sidecar needs explicit ingress facts without prediction or gold fields")
        context = {**deepcopy(ingress), "raw_text": record["messages"][1]["content"]}
        sub = record["subtask"]
        if sub == "complaint":
            if context.get("jurisdiction") not in {"US", "UK"}:
                raise ValueError("Complaint ingress requires explicit US/UK jurisdiction")
            code_sub = "complaint_" + context["jurisdiction"].lower()
        else:
            code_sub = {"dispute": "dispute", "settlement": "settlement_break",
                        "fnol": "peril", "submission": "lob"}[sub]
        dataset = evaluation["packs"][code_pack]["datasets"][SPLIT]
        definitions = dataset["contracts"][code_sub]
        schema = json.loads(workflow_gold._bytes(root, definitions["schema"], dataset["files"][definitions["schema"]], committed=True))
        prompt = workflow_gold._bytes(root, definitions["prompt"], dataset["files"][definitions["prompt"]], committed=True).decode("utf-8")
        prompt = prompt.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
        binding = {"lab": lab, "subtask": sub, "input_sha256": workflows.input_hash(context["raw_text"]),
                   "context_sha256": canonical_hash(context)}
        workflows.checked_sidecar(row, binding, record["id"], record["source_sha256"], record["schema"], schema)
        if row["extract_gold"] != record["gold"]:
            raise ValueError("Workflow extraction gold differs from the frozen sealed target")
        # Compare supplied independent gold, never manufacture or repair it.
        oracle = workflows.adapt(lab=lab, subtask=sub, extraction=row["extract_gold"], coding=row["code_gold"],
            context=context, extract_schema=record["schema"], code_schema=schema)
        if oracle["ticket"] != row["ticket_gold"]:
            raise ValueError("Independent ticket disagrees with the workflow rules: " + record["id"])
        contract = workflows.workflow_contract(lab=lab, subtask=sub, extract_schema=record["schema"],
            code_schema=schema, code_system_prompt=prompt, code_options=plan["models"]["code"]["options"])
        key = code_sub if sub == "complaint" else sub
        schema_binding = {"extract_schema_sha256": canonical_hash(record["schema"]), "code_schema_sha256": canonical_hash(schema)}
        extract_contract = canonical_hash({"system_prompt": record["messages"][0]["content"],
            "options": plan["models"]["extract"]["options"], "schema_sha256": canonical_hash(record["schema"])})
        contract_hash = canonical_hash({"code_contract": contract, "extract_contract_sha256": extract_contract})
        if (gate["schema_bindings"].get(key) != schema_binding
                or gate["workflow_contract_bindings"].get(key) != contract_hash):
            raise ValueError("Sealed schema/prompt contract was not calibrated by the validation gate")
        loaded.append({"record": record, "context": context, "sidecar": row, "code_schema": schema,
                       "code_prompt": prompt, "workflow_contract": contract})
    return {"plan": plan, "gate": gate, "rows": loaded, "expected_ids": sorted(wanted),
            "review_references": deepcopy(receipt["reviews"])}


def _unchanged(reference, loaded, root):
    """Recheck admitted bytes before dispatch without rerunning git per source."""
    plan = loaded["plan"]
    refs = [reference, plan["evaluation_reference"], plan["gold_reference"], plan["gate_reference"],
            *loaded.get("review_references", [])]
    if (any(hash_file(heldout._path(root, ref["path"])) != ref["sha256"] for ref in refs)
            or any(hash_file(heldout._path(root, name)) != sha for name, sha in plan["source_hashes"].items())):
        raise ValueError("Admitted workflow source, plan, gold or gate metadata changed during capture")


def _incomplete(reason, **values):
    return {"schema_version": 1, "task": "T83", "kind": KIND, "split": SPLIT,
            "complete": False, "status": "not_complete", "reason": reason, **values}


def capture(reference, *, ready=None, before_request=None, call=None, public_check=None,
            root=ROOT, enable_check=enabled):
    """Capture both first sequential samples; apply, never refit, the frozen gate."""
    if not all(callable(v) for v in (ready, before_request, call, public_check)):
        return _incomplete("Live lifecycle, pacing, transport and confidentiality adapters are required", plan_reference=deepcopy(reference))
    scanner = public_check
    public_check = lambda value: scanner(deepcopy(value))
    root = Path(root)
    enable_check(root)
    try:
        loaded = load_cases(reference, root=root)
    except FileNotFoundError:
        return _incomplete("A required committed plan, gold, review, gate or dataset artifact is absent", plan_reference=deepcopy(reference))
    plan, gate = loaded["plan"], loaded["gate"]
    local, public = sequential.locations(plan["id"], root=root)
    with infer.file_lock(local / "capture.lock"):
        for intent in local.rglob("*.intent.json"):
            if not intent.with_name(intent.name.removesuffix(".intent.json") + ".json").is_file():
                raise infer.PendingInferenceError("Unresolved dispatch blocks this sealed workflow cell")
        expected_journals, rows, refs = set(), [], []

        def before(step, contract):
            model = deepcopy(plan["models"][step])
            body = contract["request"]
            before_request(step, {"messages": deepcopy(body["messages"]), "options": deepcopy(body["options"])}, deepcopy(model))
            enable_check(root)
            _unchanged(reference, loaded, root)
            if sequential._model(model) - time.time() <= 150:
                raise ValueError("Insufficient immutable host window for a sealed workflow request")
            if ready(step, deepcopy(model)) != plan["models"][step]["identity"]:
                raise ValueError("Sealed workflow deployment incarnation changed")

        public_check(plan)
        for item in loaded["rows"]:
            record, context = item["record"], item["context"]
            cid, contract = record["id"], item["workflow_contract"]
            folder = "case-" + workflows.input_hash(cid)
            proof = {"workflow_contract": contract, "code_system_prompt": item["code_prompt"],
                     "raw_text": context["raw_text"], "steps": {step: [] for step in sequential.STEPS}}
            common = {"plan_sha256": plan["plan_sha256"], "case_id": cid,
                "source_sha256": record["source_sha256"], "input_sha256": workflows.input_hash(context["raw_text"]),
                "split": SPLIT, "role": plan["role"], "lab": plan["lab"], "subtask": record["subtask"],
                "workflow_contract_sha256": canonical_hash(contract)}
            predictions, checks = [], []
            for sample in (0, 1):
                outputs = {}
                for step, pack, schema in (("extract", record["pack"], record["schema"]),
                        ("code", workflows.WORKFLOW_PACKS[plan["lab"]][1], item["code_schema"])):
                    if step == "extract":
                        body = {"messages": deepcopy(record["messages"]), "options": deepcopy(plan["models"][step]["options"])}
                    else:
                        checks.append(sequential.precheck(outputs["extract"]["output"], record["schema"], context, plan["lab"], record["subtask"]))
                        body = workflows.build_code_request(case_id=cid, source_sha256=record["source_sha256"],
                            raw_text=context["raw_text"], extraction_capture={**{k: common[k] for k in
                            ("case_id", "source_sha256", "input_sha256")}, "sample_index": sample,
                            "response": outputs["extract"], "response_sha256": canonical_hash(outputs["extract"])},
                            contract=contract, extract_schema=record["schema"], code_schema=schema,
                            code_system_prompt=item["code_prompt"])
                    request = {**common, "sample_index": sample, "pack": pack, "schema_sha256": canonical_hash(schema),
                               "identity": deepcopy(plan["models"][step]["identity"]), "request": body}
                    if step == "code":
                        request["precheck_sha256"] = checks[-1]["precheck_sha256"]
                    response, journal = sequential._first_answer(local / folder, public / folder, request, step,
                        call=call, before=before, public_check=public_check, root=root)
                    outputs[step] = response
                    proof["steps"][step].append(journal)
                    expected_journals.add(journal["reference"]["path"])
                predictions.append(workflows.adapt(lab=plan["lab"], subtask=record["subtask"],
                    extraction=outputs["extract"]["output"], coding=outputs["code"]["output"], context=context,
                    extract_schema=record["schema"], code_schema=item["code_schema"]))
            row = workflows.score_case(case_id=cid, source_sha256=record["source_sha256"], split=SPLIT,
                role=plan["role"], prediction=predictions[0], repeat=predictions[1], extract_schema=record["schema"],
                code_schema=item["code_schema"], sidecar=item["sidecar"], capture_proof=proof)
            value = {"case_id": cid, "plan_sha256": plan["plan_sha256"], "row": row,
                "prechecks": checks, "predictions": predictions,
                "journal_references": {step: [j["reference"] for j in proof["steps"][step]] for step in sequential.STEPS}}
            public_check(value)
            target = public / folder / "result.json"
            evaluate.write_candidate(target, value)
            refs.append({"path": target.relative_to(root).as_posix(), "sha256": hash_file(target)})
            rows.append(row)
        actual = {p.relative_to(root).as_posix() for p in public.glob("case-*/sample*/*/*.json")}
        local_actual = {p.relative_to(local).as_posix() for p in local.glob("case-*/sample*/*/*.json") if not p.name.endswith(".intent.json")}
        wanted_local = {Path(p).relative_to(public.relative_to(root)).as_posix() for p in expected_journals}
        if actual != expected_journals or local_actual != wanted_local:
            raise ValueError("Unreported first answer exists in the sealed workflow cell")
        complete = all(row["gold_available"] and row["capture_verified"] for row in rows)
        appetite_missing = any(row["subtask"] == "submission" for row in rows)
        result = {"schema_version": 1, "task": "T83", "kind": KIND, "split": SPLIT,
            "lab": plan["lab"], "role": plan["role"], "plan_reference": deepcopy(reference),
            "gate_reference": deepcopy(plan["gate_reference"]), "gate_sha256": gate["gate_sha256"],
            "expected_ids": loaded["expected_ids"], "rows": rows, "case_references": refs,
            "complete": complete and not appetite_missing, "capture_complete": complete,
            "summary": workflows.summarize(rows, gate=gate, role=plan["role"]),
            "remaining": ["Two genuine appetite responses and independent appetite target"] if appetite_missing else [],
            "review_minutes": None, "cost_per_accepted_correct_case": None,
            "note": "Fixed validation gate; review time and cost require separate measured receipts"}
        result = _seal(result, "result_sha256")
        public_check(result)
        evaluate.write_candidate(public / "result.json", result)
        return result


def report(results, *, gates, expected_roles=heldout.ROLES, base_role="base-managed"):
    """Pure arithmetic over checked results; use report_saved for file-backed evidence."""
    if (len(expected_roles) != len(set(expected_roles)) or base_role not in expected_roles
            or set(results) - set(expected_roles)):
        raise ValueError("Declare every expected role once, including the baseline")
    cells, paired = {}, {}
    for role in expected_roles:
        result = results.get(role)
        if result is None:
            cells[role] = _incomplete("No sealed workflow result supplied", role=role)
            continue
        if result.get("complete") is False and result.get("status") == "not_complete":
            cells[role] = {**deepcopy(result), "role": role}
            continue
        if (result.get("role") != role or result.get("split") != SPLIT or result.get("kind") != KIND
                or result != _seal(result, "result_sha256")):
            raise ValueError("Workflow result binding changed")
        rows = result["rows"]
        if sorted(row["case_id"] for row in rows) != result["expected_ids"]:
            raise ValueError("Result does not retain the complete declared case set")
        gate = gates[role]
        if result["gate_sha256"] != gate["gate_sha256"]:
            raise ValueError("Report gate differs from the frozen capture gate")
        summary = workflows.summarize(rows, gate=gate, role=role)
        if summary != result["summary"]:
            raise ValueError("Saved workflow summary does not reproduce")
        cells[role] = {"complete": result["complete"], "summary": summary, "remaining": result["remaining"],
                       "result_sha256": result["result_sha256"]}
    base = results.get(base_role)
    if base is not None and base.get("status") != "not_complete":
        for role in expected_roles:
            after = results.get(role)
            if role == base_role or after is None or after.get("status") == "not_complete":
                continue
            intervals = workflows.paired_intervals(base["rows"], after["rows"], n_resamples=2000, seed=42)
            ordered = [sorted(x["rows"], key=lambda row: row["case_id"]) for x in (base, after)]
            accepted = [[float(gates[r]["accept_agreement"] and row["agreement"] and row["rules_allow_release"] and not row["escalation"])
                         for row in rows] for r, rows in zip((base_role, role), ordered, strict=True)]
            intervals["straight_through_rate"] = paired_bootstrap(*accepted, confidence=.95, n_resamples=2000, seed=42)
            paired[role] = intervals
    return {"schema_version": 1, "task": "T83", "kind": "round3-sealed-workflow-report-v1",
            "split": SPLIT, "complete": False, "scope_complete": all(cell["complete"] for cell in cells.values()),
            "roles": cells, "paired_against": base_role, "paired_95_intervals": paired,
            "statistics": deepcopy(heldout.STATISTICS),
            "source_verification": "diagnostic supplied rows; use report_saved for file-backed evidence",
            "note": "Fixed-precision coverage and observed precision are reported together; no population guarantee"}


def load_result(reference, *, root=ROOT):
    """Rebuild a saved cell from reviewed cases and immutable public answer journals."""
    root = Path(root)
    if (not isinstance(reference, dict) or set(reference) != {"path", "sha256"}
            or not isinstance(reference["path"], str) or not reference["path"].startswith("evidence/round3/workflows/")
            or not reference["path"].endswith("/result.json")):
        raise ValueError("A saved sealed workflow result reference is required")
    result = json.loads(workflow_gold._bytes(root, reference["path"], reference["sha256"]))
    if result != _seal(result, "result_sha256"):
        raise ValueError("Saved workflow result changed")
    loaded = load_cases(result["plan_reference"], root=root)
    plan, gate = loaded["plan"], loaded["gate"]
    _, public = sequential.locations(plan["id"], root=root)
    if (reference["path"] != (public / "result.json").relative_to(root).as_posix()
            or result.get("expected_ids") != loaded["expected_ids"]
            or result.get("gate_reference") != plan["gate_reference"]
            or result.get("gate_sha256") != gate["gate_sha256"]):
        raise ValueError("Saved result differs from its complete frozen corpus or gate")
    case_refs = result.get("case_references", [])
    if len(case_refs) != len(loaded["rows"]) or len({ref["path"] for ref in case_refs}) != len(case_refs):
        raise ValueError("Every declared workflow case needs one saved result")
    rows, expected_journals = [], set()
    for item, ref in zip(loaded["rows"], case_refs, strict=True):
        record, context = item["record"], item["context"]
        expected = public / ("case-" + workflows.input_hash(record["id"])) / "result.json"
        if ref.get("path") != expected.relative_to(root).as_posix():
            raise ValueError("Saved case reference differs from the original extraction ID")
        case = json.loads(workflow_gold._bytes(root, ref["path"], ref["sha256"]))
        proof = {"workflow_contract": item["workflow_contract"], "code_system_prompt": item["code_prompt"],
                 "raw_text": context["raw_text"], "steps": {step: [] for step in sequential.STEPS}}
        outputs = {step: [] for step in sequential.STEPS}
        for step in sequential.STEPS:
            journals = case.get("journal_references", {}).get(step, [])
            if len(journals) != 2:
                raise ValueError("Saved workflow needs both first-answer samples")
            for sample, journal in enumerate(journals):
                raw = workflow_gold._bytes(root, journal["path"], journal["sha256"])
                envelope = json.loads(raw)
                contract, response = envelope.get("contract", {}), envelope.get("response", {})
                if (contract.get("plan_sha256") != plan["plan_sha256"]
                        or contract.get("identity") != plan["models"][step]["identity"]
                        or response.get("attempts") != 1 or response.get("sdk_max_retries") != 0
                        or not isinstance(response.get("output"), str)
                        or response.get("error") is not None and response["output"] != ""):
                    raise ValueError("Saved answer does not bind the original single-dispatch model")
                proof["steps"][step].append({"raw_json": raw.decode("utf-8"), "reference": journal})
                expected_journals.add(journal["path"])
                outputs[step].append(response["output"])
        predictions = [workflows.adapt(lab=plan["lab"], subtask=record["subtask"],
            extraction=outputs["extract"][sample], coding=outputs["code"][sample], context=context,
            extract_schema=record["schema"], code_schema=item["code_schema"]) for sample in (0, 1)]
        row = workflows.score_case(case_id=record["id"], source_sha256=record["source_sha256"], split=SPLIT,
            role=plan["role"], prediction=predictions[0], repeat=predictions[1], extract_schema=record["schema"],
            code_schema=item["code_schema"], sidecar=item["sidecar"], capture_proof=proof)
        checks = [sequential.precheck(outputs["extract"][sample], record["schema"], context, plan["lab"], record["subtask"])
                  for sample in (0, 1)]
        if (case.get("case_id") != record["id"] or case.get("plan_sha256") != plan["plan_sha256"]
                or case.get("predictions") != predictions or case.get("row") != row):
            raise ValueError("Saved workflow outcome does not reproduce from first answers")
        if case.get("prechecks") != checks:
            raise ValueError("Saved extraction prechecks do not reproduce")
        rows.append(row)
    if {p.relative_to(root).as_posix() for p in public.glob("case-*/sample*/*/*.json")} != expected_journals:
        raise ValueError("Unreported first answer exists beside the saved result")
    if (any(result.get(k) != v for k, v in {"lab": plan["lab"], "role": plan["role"], "split": SPLIT, "kind": KIND}.items())
            or rows != result.get("rows") or result.get("summary") != workflows.summarize(rows, gate=gate, role=plan["role"])
            or result.get("complete") != (all(row["gold_available"] and row["capture_verified"] for row in rows)
                                           and not any(row["subtask"] == "submission" for row in rows))):
        raise ValueError("Saved result or completeness does not reproduce")
    return result, gate


def report_saved(references, *, root=ROOT, expected_roles=heldout.ROLES, base_role="base-managed"):
    """Load every declared result with its exact proof before paired reporting."""
    if set(references) - set(expected_roles):
        raise ValueError("Unexpected results must not be silently omitted")
    results, gates = {}, {}
    for role, reference in references.items():
        results[role], gates[role] = load_result(reference, root=root)
    roles = tuple(dict.fromkeys((*heldout.ROLES, *expected_roles)))
    value = report(results, gates=gates, expected_roles=roles, base_role=base_role)
    return {**value, "complete": value["scope_complete"], "result_references": deepcopy(references),
            "source_verification": "replayed saved first answers"}
