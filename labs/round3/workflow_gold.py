"""Validation-only loader and join oracle for independently reviewed workflow gold.

This reads no coder dataset, model output, training set or held-out set. Only
``load_validation`` reads files. Its fixed hash receipt must be committed:
``evidence/round3/workflow-gold/{pack}.validation.json``. Receipt version 1:
  kind: workflow-validation-gold-hashes; split: round3/val; pack;
  sidecar: {path, sha256}; schemas: {schema-relative-path: raw-sha256};
  reviews: [{path, sha256}]. Reviews live below
  evidence/round3/workflow-gold/validation-reviews/ and must also be committed.

A review is version 1, kind ``independent-workflow-gold-review``, split,
pack, author, reviewer, verdict ``approve``, and ``case_payloads`` mapping
every sidecar case ID to ``canonical_hash(review_payload(row))``. It binds
the complete item set. Excluding only provenance.review_receipt_sha256
avoids a circular hash; the committed hash receipt binds final sidecar bytes.
This verifies the review artifact, not whether its author actually performed
independent review. That remains a project review responsibility.

Established bindings are preserved: source_sha256 is canonical_hash of the
registered val.jsonl, val.meta.jsonl and manifest.json hash mapping;
input_sha256 hashes the UTF-8 user packet; context_sha256 is canonical_hash
of explicit ingress context including raw_text. binding_sha256 binds the
evaluate record's system/user messages, gold, schema and request options.
The load receipt also exposes the registered val.jsonl byte hash explicitly.

This oracle compares supplied independent ticket gold with the deterministic
rules on supplied, schema-valid gold. It never creates ticket gold. Submission
oracle runs omit appetite output and retain its missing-response abstention;
no live appetite provenance or workflow acceptance is claimed here.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess

from jsonschema import Draft202012Validator

from . import evaluate, workflows

ROOT = Path(__file__).resolve().parents[2]
SPLIT = evaluate.SPLIT
REVIEW_DIRECTORY = "evidence/round3/workflow-gold/validation-reviews/"
CODE_NAMES = {"dispute": "a-code.dispute", "settlement": "a-code.settlement_break",
              "fnol": "b-code.peril", "submission": "b-code.lob"}


def review_payload(sidecar):
    """Canonical review payload, including schema version and every gold field."""
    value = deepcopy(sidecar)
    if not isinstance(value, dict) or not isinstance(value.get("provenance"), dict):
        raise ValueError("Sidecar requires provenance")
    value["provenance"].pop("review_receipt_sha256", None)
    return value


def _pack(lab):
    if lab not in workflows.WORKFLOWS:
        raise ValueError("Unknown workflow lab")
    return workflows.WORKFLOW_PACKS[lab][0]


def _reviewed(sidecars, reviews, pack):
    """Check supplied raw review receipts against the complete sidecar item set."""
    payloads = {row["case_id"]: workflows.canonical_hash(review_payload(row)) for row in sidecars}
    for row in sidecars:
        provenance = row.get("provenance", {})
        author, reviewer = provenance.get("author"), provenance.get("reviewer")
        if (not isinstance(author, str) or not author.strip() or not isinstance(reviewer, str)
                or not reviewer.strip() or author.strip().casefold() == reviewer.strip().casefold()):
            raise ValueError("Independent review requires separate named author and reviewer")
        sha = provenance.get("review_receipt_sha256")
        raw = reviews.get(sha)
        if not isinstance(raw, bytes) or hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError("Missing or changed independently reviewed receipt")
        receipt = json.loads(raw)
        expected = {"schema_version": 1, "kind": "independent-workflow-gold-review",
                    "split": SPLIT, "pack": pack, "verdict": "approve",
                    "author": provenance.get("author"), "reviewer": provenance.get("reviewer"),
                    "case_payloads": payloads}
        if type(receipt.get("schema_version")) is not int or any(receipt.get(key) != value for key, value in expected.items()):
            raise ValueError("Review receipt does not bind the full sidecar item set and authors")


def oracle_run(record, sidecar, context, code_schema):
    """Check a joined validation case; return diagnostics, never new gold."""
    evaluate.check_record(record, validation=True)
    lab, subtask = sidecar.get("lab"), sidecar.get("subtask")
    if record["pack"] != _pack(lab) or subtask != record["subtask"] or subtask not in workflows.WORKFLOWS[lab]:
        raise ValueError("Gold must join the original extraction case, never a coder row")
    if not isinstance(context, dict) or context.get("raw_text") != record["messages"][1]["content"]:
        raise ValueError("Ingress context must contain this exact validation packet")
    Draft202012Validator.check_schema(code_schema)
    binding = {"lab": lab, "subtask": subtask,
               "input_sha256": workflows.input_hash(context["raw_text"]),
               "context_sha256": workflows.canonical_hash(context)}
    workflows.checked_sidecar(sidecar, binding, record["id"], record["source_sha256"],
                              record["schema"], code_schema)
    if sidecar["extract_gold"] != record["gold"]:
        raise ValueError("Workflow extraction gold differs from the registered target")
    result = workflows.adapt(lab=lab, subtask=subtask, extraction=sidecar["extract_gold"],
        coding=sidecar["code_gold"], context=context, extract_schema=record["schema"], code_schema=code_schema)
    if result["ticket"] != sidecar["ticket_gold"]:
        raise ValueError("Independent ticket gold disagrees with deterministic rules: " + record["id"])
    return {"case_id": record["id"], **binding, "source_sha256": record["source_sha256"],
            "binding_sha256": record["binding_sha256"], "sidecar_sha256": workflows.canonical_hash(sidecar),
            "ticket_sha256": workflows.canonical_hash(result["ticket"]),
            "oracle_matches": True, "abstentions": result["abstentions"],
            "scope": "gold consistency only; no model or acceptance evidence"}


def join_validation(records, sidecars, *, lab, contexts, code_schemas, review_receipts):
    """Pure exact-ID join; records come from evaluate.load_validation in live use.

    Sidecars can cover several workflows in one extraction pack. Every row
    must identify an actual extraction case. The requested lab must have
    complete coverage, exact ingress contexts and reviewed payloads.
    """
    pack = _pack(lab)
    if not records or not sidecars:
        raise ValueError("Nonempty validation records and independent sidecars are required")
    index = {}
    for record in records:
        evaluate.check_record(record, validation=True)
        if record["pack"] != pack or record["id"] in index:
            raise ValueError("Expected unique cases from the original extraction pack")
        index[record["id"]] = record
    if len({row["source_sha256"] for row in records}) != 1:
        raise ValueError("Validation records must share one registered source")
    joined = {}
    for row in sidecars:
        if not isinstance(row, dict) or not isinstance(row.get("case_id"), str):
            raise ValueError("Sidecar requires an extraction case ID")
        case_id = row["case_id"]
        record = index.get(case_id)
        if (record is None or case_id in joined or type(row.get("schema_version")) is not int or row.get("schema_version") != 1
                or row.get("lab") not in workflows.WORKFLOWS
                or _pack(row["lab"]) != pack or row.get("subtask") != record["subtask"]
                or row["subtask"] not in workflows.WORKFLOWS[row["lab"]]
                or row.get("source_sha256") != record["source_sha256"]
                or row.get("input_sha256") != workflows.input_hash(record["messages"][1]["content"])):
            raise ValueError("Sidecar is not a unique exact extraction-case join")
        joined[case_id] = row
    _reviewed(sidecars, review_receipts, pack)
    expected = {r["id"] for r in records if r["subtask"] in workflows.WORKFLOWS[lab]}
    actual = {cid for cid, row in joined.items() if row["lab"] == lab}
    if not expected or actual != expected or set(contexts) != expected or set(code_schemas) != expected:
        raise ValueError("Every validation case for the workflow needs exact gold, context and schema coverage")
    results = []
    for record in records:
        cid = record["id"]
        if cid not in expected:
            continue
        report = oracle_run(record, joined[cid], contexts[cid], code_schemas[cid])
        results.append({"record": deepcopy(record), "context": deepcopy(contexts[cid]),
                        "sidecar": deepcopy(joined[cid]), "code_schema": deepcopy(code_schemas[cid]),
                        "oracle": report})
    return results


def _committed(root, relative, raw):
    result = subprocess.run(["git", "show", "HEAD:" + relative], cwd=root, capture_output=True, check=False)
    if result.returncode or result.stdout != raw:
        raise ValueError("Workflow gold evidence must be committed with its exact bytes: " + relative)


def _bytes(root, relative, sha=None, *, committed=False):
    if not isinstance(relative, str) or "\\" in relative or ".." in relative.split("/"):
        raise ValueError("Invalid workflow gold evidence path")
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()) or path != root.resolve() / relative:
        raise ValueError("Workflow gold evidence path escapes repository or uses a redirected path")
    raw = path.read_bytes()
    if sha is not None and hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError("Workflow gold evidence hash changed: " + relative)
    if committed:
        _committed(root, relative, raw)
    return raw


def load_validation(lab, *, contexts, preregistration=None, root=ROOT, split=SPLIT):
    """Read only fixed validation paths, with committed independent hash/review receipts.

    No free-form sidecar hash, held-out path or alternative split is accepted.
    Missing reviewed artifacts stop this loader before any inference exists.
    """
    if split != SPLIT:
        raise ValueError("Workflow gold loader accepts round3/val only")
    root, pack = Path(root), _pack(lab)
    receipt_path = f"evidence/round3/workflow-gold/{pack}.validation.json"
    receipt_raw = _bytes(root, receipt_path, committed=True)
    receipt = json.loads(receipt_raw)
    if type(receipt.get("schema_version")) is not int or any(receipt.get(k) != v for k, v in {"schema_version": 1,
            "kind": "workflow-validation-gold-hashes", "split": SPLIT, "pack": pack}.items()):
        raise ValueError("Hash receipt is not this extraction pack's validation contract")
    sidecar_path = f"data/packs/{pack}/round3/workflow.val.meta.jsonl"
    reference = receipt.get("sidecar", {})
    if reference.get("path") != sidecar_path or not workflows.SHA.fullmatch(str(reference.get("sha256", ""))):
        raise ValueError("Hash receipt must name the fixed validation sidecar")
    sidecar_raw = _bytes(root, sidecar_path, reference["sha256"], committed=True)
    sidecars = [json.loads(line) for line in sidecar_raw.decode("utf-8").splitlines() if line.strip()]
    reviews = {}
    for ref in receipt.get("reviews", []):
        if (not isinstance(ref, dict) or not isinstance(ref.get("path"), str)
                or not ref["path"].startswith(REVIEW_DIRECTORY)
                or not workflows.SHA.fullmatch(str(ref.get("sha256", "")))):
            raise ValueError("Review reference must name a frozen validation review artifact")
        reviews[ref["sha256"]] = _bytes(root, ref["path"], ref["sha256"], committed=True)
    spec = evaluate.registration(preregistration, root=root)
    records = evaluate.load_validation(pack, spec, root=root)
    code_schemas, schema_cache = {}, {}
    for record in records:
        if record["subtask"] not in workflows.WORKFLOWS[lab]:
            continue
        cid, subtask = record["id"], record["subtask"]
        context = contexts.get(cid, {})
        if subtask == "complaint":
            jurisdiction = context.get("jurisdiction")
            if jurisdiction not in {"US", "UK"}:
                raise ValueError("Complaint coding requires explicit US or UK ingress jurisdiction")
            name = "b-code.complaint_" + jurisdiction.lower()
        else:
            name = CODE_NAMES[subtask]
        for relative in (f"data/schemas/round3/{pack}.{subtask}.schema.json", f"data/schemas/round3/{name}.schema.json"):
            sha = receipt.get("schemas", {}).get(relative)
            if not workflows.SHA.fullmatch(str(sha)):
                raise ValueError("Hash receipt must freeze every workflow schema")
            if relative not in schema_cache:
                schema_cache[relative] = _bytes(root, relative, sha, committed=True)
            raw = schema_cache[relative]
            if relative.endswith(f"/{pack}.{subtask}.schema.json"):
                if record["schema_sha256"] != sha or json.loads(raw) != record["schema"]:
                    raise ValueError("Extraction schema differs from the registered validation record")
            else:
                code_schemas[cid] = json.loads(raw)
    rows = join_validation(records, sidecars, lab=lab, contexts=contexts,
                           code_schemas=code_schemas, review_receipts=reviews)
    return {"schema_version": 1, "lab": lab, "pack": pack, "split": SPLIT,
            "hash_receipt_sha256": hashlib.sha256(receipt_raw).hexdigest(),
            "sidecar_raw_sha256": reference["sha256"],
            "val_jsonl_sha256": spec["inputs"][pack]["hashes"]["val.jsonl"],
            "source_sha256": records[0]["source_sha256"], "rows": rows,
            "note": "Validation gold consistency only; no live capture or gate"}
