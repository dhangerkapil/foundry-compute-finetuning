"""Q99's two exact, offline, missing-only continuation registrations.

Old service envelopes remain byte immutable. The one authorized unknown B
dispatch is a typed closure, never a service response. This module neither
scores outcomes nor creates hosts nor sends inference requests.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from fsi_ft.evaluate import canonical_hash
from labs.round2.scoped_eval import public_safe
from . import candidate_lineage, capture, evaluate, resource_recovery, validation_resume as vr

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "labs/round3/validation_chain.py"
KIND = "round3-validation-chain-q99"
HISTORICAL_COMMIT = "3912c990d18276441c750b2e9cbc0a288a53ee4b"
DECISION = {"path": "evidence/round3/verification/Q99-decision.json",
            "sha256": "780b4d0691af043e05725b2d9167695ad79dd40e82aab18d786e89041521fefd"}
REPLACEMENT_DECISION = {'path': 'evidence/round3/verification/Q102-decision.json', 'sha256': '7a612d19e3db570b855130993539788d86beb4e0d1c8756edd65fb4d7072228e'}
ZERO_DISPATCH_CLOSEOUT = {
    "path": "evidence/round3/verification/J1438-no-dispatch-closeout.json",
    "sha256": "fc55f5825195d8c3af820d4b19d661e7a21daa3205a2b1bc106828fd0b591682"}
ALLOWED = {
    "a-extract-e2-lr03-bs1-r1": {
        "operation_id": "a-extract-e2-cont3", "parent_operation_id": "a-extract-e2-cont1",
        "parent_sha256": "b875f59d7d6d72bcfd2e280b87dacec9d6e2ab4466ef5b94b647414a6e2589c1",
        "segment_sha256": "1debd4393b746a6207029babce353465b7457a8bbeb835db144cd1375df8a409",
        "reconciliation_sha256": "1332088af3d3546dcc052759b97a84eef3a21f61ebea9fc8f198411a50a21839",
        "prior_n": 16, "cont1_n": 61, "closure_n": 0, "remaining": [223, 300], "capacity": 400,
    },
    "b-extract-e1-lr03-bs1-r1": {
        "operation_id": "b-extract-e1-cont3", "parent_operation_id": "b-extract-e1-cont1",
        "parent_sha256": "4c9bfa15bf7f4880e49a36862f2aa8c8a01f9aadbb378277d16b90aa25b3ab7b",
        "segment_sha256": "d8852088c7d0fc2d6c3bdd84e4861f5a0f6083c82f54ce9c2c3702ed230e9960",
        "reconciliation_sha256": "8da9682da176a61980549ce059bc22bdcd1580aee6767706a1d45892739f3b8f",
        "prior_n": 51, "cont1_n": 35, "closure_n": 1, "remaining": [213, 300], "capacity": 200,
    },
}
B_CID = "b-extract-e1-lr03-bs1-r1"
B_BASE = ("evidence/round3/recovery/bs1-r1/validation/" + B_CID
          + "/continuations/b-extract-e1-cont1")
CLOSURE_REFERENCE = {"path": B_BASE + "/lifecycle/Q99-unknown-dispatch-closure.json",
                     "sha256": "ec0636a86564192d67320aa9785ec61c0597abb6a8b20931598c6b554788a95b"}
UNKNOWN_INTENT = {"path": B_BASE + "/sample0/intents/"
    "fa9c25e6e36ae67ae6bba1abb269add75889b26e36d0d84253ecbaf4107e3548.json",
    "sha256": "8e96caf7430cae913a0369f799cf09d5ba4ffcbcc2bd13b1ef809afa79751d1a"}
UNKNOWN_SLOT = {"sample_index": 0, "ordinal": 85, "record_id": "b-extract-r3val-0085",
               "binding_sha256": "9ea9059c7c172ad47bc20074203c295e6c16b94994ef8955fc2cf98526bc6fb5"}
CURRENT_SOURCES = tuple(dict.fromkeys((SOURCE, "labs/round3/validation_chain_capture.py",
    "labs/round3/measurement_host.py", *vr.SOURCES,
    *candidate_lineage.FROZEN_RECOVERY_SOURCES, *resource_recovery.ADMISSION_SOURCES,
    "harness/fsi_ft/data.py", "harness/fsi_ft/evaluate.py", "harness/fsi_ft/config.py",
    "labs/lab00/run_cloud.py", "labs/lab01/evaluate.py", "labs/lab04/run_cloud.py",
    "labs/round2/scoped_eval.py")))
LOADED_SOURCES = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                  for name in CURRENT_SOURCES if (ROOT / name).is_file()}
checked = vr.checked
reference = vr.reference


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _scope(cid, operation_id=None):
    rule = ALLOWED.get(cid)
    _require(rule is not None and operation_id in (None, rule["operation_id"]),
             "Q102 permits only its two named cont3 replacements")
    return rule


def paths(cid, operation_id, *, root=ROOT):
    _scope(cid, operation_id)
    return vr.paths(cid, operation_id, root=Path(root))


def _safe_name(name):
    _require(isinstance(name, str) and not Path(name).is_absolute()
             and ".." not in Path(name).parts and not any(c in name for c in "\\\r\n\0")
             and (name.startswith(("evidence/round3/", "labs/", "harness/"))
                  or re.fullmatch(r"data/packs/[ab]-(?:extract|code)/round3/(?:train|val)(?:\.meta)?\.jsonl", name)
                  or re.fullmatch(r"data/packs/[ab]-(?:extract|code)/round3/manifest\.json", name)
                  or re.fullmatch(r"data/schemas/round3/[ab]-(?:extract|code)\.[a-z_]+\.schema\.json", name)),
             "Unsafe or held-out dependency path")
    return name


class _Reader:
    def __init__(self, root):
        self.root, self.files = Path(root).resolve(), {}

    def raw(self, name, expected=None):
        _safe_name(name)
        path = (self.root / name).resolve()
        _require(path.is_relative_to(self.root), "Dependency escapes the checkout")
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        _require(expected is None or digest == expected, "Dependency bytes changed: " + name)
        _require(name not in self.files or self.files[name] == digest, "Dependency changed during reconstruction")
        self.files[name] = digest
        return raw

    def reference(self, name):
        raw = self.raw(name)
        return {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}

    def value(self, ref):
        _require(isinstance(ref, dict) and set(ref) == {"path", "sha256"}
                 and re.fullmatch(r"[a-f0-9]{64}", str(ref["sha256"])), "Exact byte reference required")
        return json.loads(self.raw(ref["path"], ref["sha256"]))

    def finish(self):
        # One Git batch proves the entire dependency set belongs to the same
        # committed HEAD; read again to fence an in-flight working-copy edit.
        vr.committed_dependencies(self.root, self.files)
        for name, digest in self.files.items():
            _require(hashlib.sha256((self.root / name).read_bytes()).hexdigest() == digest,
                     "Dependency changed after reconstruction")


def _historical_sources(root, maps):
    """Prove old source blobs without requiring current paths to have old bytes."""
    union = {}
    for values in maps.values():
        _require(isinstance(values, dict) and values, "Missing historical source map")
        for name, digest in values.items():
            _safe_name(name)
            _require(name.endswith(".py") and re.fullmatch(r"[a-f0-9]{64}", str(digest)),
                     "Historical source is not an exact Python source")
            _require(name not in union or union[name] == digest, "Conflicting Q94 source versions")
            union[name] = digest
    names = sorted(union)
    output = subprocess.run(["git", "cat-file", "--batch"], cwd=root,
        input="".join(HISTORICAL_COMMIT + ":" + name + "\n" for name in names).encode(),
        capture_output=True, check=True, timeout=120).stdout
    offset = 0
    for name in names:
        end_header = output.find(b"\n", offset)
        header = output[offset:end_header].split() if end_header >= 0 else []
        _require(len(header) == 3 and header[1] == b"blob" and header[2].isdigit(),
                 "Historical committed source is missing")
        start = end_header + 1
        end = start + int(header[2])
        _require(output[end:end + 1] == b"\n" and hashlib.sha256(output[start:end]).hexdigest() == union[name],
                 "Historical source hash differs")
        offset = end + 1
    _require(offset == len(output), "Unexpected historical source output")
    return {name: {"commit": HISTORICAL_COMMIT, "source_hashes": dict(values)} for name, values in maps.items()}


def _module_origins():
    """Reject mixed-checkout cached modules before they can verify any proof."""
    for name, module in tuple(sys.modules.items()):
        if not (name.startswith("labs.") or name.startswith("fsi_ft.")):
            continue
        filename = getattr(module, "__file__", None)
        if filename is None:
            continue  # Namespace packages have no executed source file.
        base = ROOT / "harness" if name.startswith("fsi_ft.") else ROOT
        relative = Path(*name.split("."))
        allowed = {(base / relative.with_suffix(".py")).resolve(),
                   (base / relative / "__init__.py").resolve()}
        _require(Path(filename).resolve() in allowed, "Imported module is from another checkout: " + name)


def _current_sources(reader):
    _module_origins()
    result = {}
    for name in CURRENT_SOURCES:
        result[name] = hashlib.sha256(reader.raw(name)).hexdigest()
        if reader.root == ROOT.resolve():
            _require(LOADED_SOURCES.get(name) == result[name], "Reload changed chain implementation")
    return result


def _registered_inputs(reader, pack, spec, contract):
    """Export every registered train/validation and schema byte dependency."""
    inp = spec["inputs"][pack]
    hashes = inp["hashes"]
    _require(set(hashes) == vr.recovery_validation.INPUTS
             and contract["input_hashes"] == hashes, "Registered input dependency set differs")
    for name, digest in hashes.items():
        reader.raw(f"data/packs/{pack}/round3/{name}", digest)
    subtasks = inp["subtask_counts"]["val"]
    _require(all(re.fullmatch(r"[a-z_]+", subtask) for subtask in subtasks), "Unsafe schema subtask")
    schemas = {f"data/schemas/round3/{pack}.{subtask}.schema.json" for subtask in subtasks}
    _require(set(contract["schema_hashes"]) == schemas, "Registered schema dependency set differs")
    for name, digest in contract["schema_hashes"].items():
        reader.raw(name, digest)


def _training_dependencies(reader, cid, spec, proof):
    """Close nested training readers into the public, committed dependency map."""
    training, contract = proof["lineage"], proof["contract"]
    pack = proof["identity"]["pack"]
    raw = reader.raw(vr.recovery_validation.REGISTRATION, training["preregistration_sha256"])
    _require(json.loads(raw) == spec, "Training and validation preregistrations differ")
    reader.raw(vr.recovery_validation.AMENDMENT, training["amendment_sha256"])
    _registered_inputs(reader, pack, spec, contract)
    originals = {training["original_candidate_id"], f"{pack}-e1-lr03"}
    if pack != "a-extract":
        for epoch in (1, 2, 3):
            original_id = f"{pack}-e{epoch}-lr03"
            path = f"evidence/round3/training/{original_id}/status.json"
            if (reader.root / path).is_file():
                reader.raw(path)
                originals.add(original_id)
    for original_id in sorted(originals):
        for filename in ("intent.json", "submit.json"):
            reader.raw(f"evidence/round3/training/{original_id}/{filename}")
    for name, digest in proof["admission"]["source_hashes"].items():
        reader.raw(name, digest)
    if "resource_amendment_sha256" in training:
        path = resource_recovery.amendment_path(root=reader.root).relative_to(reader.root).as_posix()
        amendment = json.loads(reader.raw(path, training["resource_amendment_sha256"]))
        for name, digest in amendment["source_hashes"].items():
            reader.raw(name, digest)
        for epoch in (1, 2, 3):
            path = f"evidence/round3/recovery/bs1-r1/training/{pack}-e{epoch}-lr03-bs1-r1/submit.json"
            if (reader.root / path).is_file():
                reader.raw(path)


def _pinned_journal_references(reconciliation, records, original, cont1):
    """A valid envelope is retained only if its bytes match pinned J1342 proof."""
    def references(rows, unresolved=False):
        result = []
        for (index, ordinal), item in rows.items():
            if (item["response"] is None) != unresolved:
                continue
            value = {"sample_index": index, "record_id": records[ordinal]["id"],
                     "intent": item["intent_reference"], "response": item["raw_reference"]}
            if unresolved:
                value.update(service_outcome="unknown", service_usage=None, replay_authorized=False)
            result.append(value)
        return result
    for key, expected in (("retained_prior_references", references(original)),
                          ("new_pair_references", references(cont1)),
                          ("unresolved_references", references(cont1, True))):
        actual = reconciliation.get(key)
        _require(isinstance(actual, list)
                 and len({canonical_hash(item) for item in actual}) == len(actual)
                 and sorted(map(canonical_hash, actual)) == sorted(map(canonical_hash, expected)),
                 "Preserved journal differs from pinned J1342 references: " + key)


def _journal(reader, public, local, records, plan, *, expected_slots=None):
    """Read both archives, permitting unresolved intents for later exact closure."""
    rows = {}
    for index in (0, 1):
        expected = {canonical_hash(vr.contract(record, index, plan)) + ".json": (ordinal, record)
                    for ordinal, record in enumerate(records)
                    if expected_slots is None or (index, ordinal) in expected_slots}
        found = {}
        for kind in ("intents", "responses"):
            folder = reader.root / public / f"sample{index}" / kind
            children = list(folder.iterdir()) if folder.exists() else []
            _require(all(p.is_file() and p.suffix == ".json" for p in children), "Unexpected public journal entry")
            found[kind] = {p.name: p for p in children}
            local_folder = reader.root / local / f"sample{index}" / kind
            for path in local_folder.iterdir() if local_folder.exists() else []:
                _require(path.is_file() and path.name in found[kind]
                         and path.read_bytes() == found[kind][path.name].read_bytes(),
                         "Unarchived or changed local journal entry")
        _require(found["responses"].keys() <= found["intents"].keys() <= expected.keys(),
                 "Orphan response or unreported dispatch")
        for filename in sorted(found["intents"]):
            ordinal, record = expected[filename]
            intent_ref = reader.reference(f"{public}/sample{index}/intents/{filename}")
            intent = reader.value(intent_ref)
            _require(intent.get("contract") == vr.contract(record, index, plan)
                     and intent.get("status") == "dispatch_may_have_been_sent", "Intent contract differs")
            response_ref = response = None
            if filename in found["responses"]:
                response_ref = reader.reference(f"{public}/sample{index}/responses/{filename}")
                response = vr.envelope_check(reader.value(response_ref), record, index, plan, filename=filename)
            rows[index, ordinal] = {"intent_reference": intent_ref, "raw_reference": response_ref,
                                    "response": response}
    return rows


def _validate_closure(closure, *, cid, parent_ref, segment_ref, reconciliation_ref, records):
    """Semantic checks in addition to the pinned receipt's exact byte hash."""
    _require(cid == B_CID and closure.get("kind") == "round3-validation-dispatch-closure"
             and closure.get("task") == "T83" and closure.get("schema_version") == 1
             and closure.get("candidate_id") == cid and closure.get("operation_id") == "b-extract-e1-cont1"
             and closure.get("permitted_successor_operation_id") == "b-extract-e1-cont2"
             and closure.get("decision") == DECISION and closure.get("decision_id") == "Q99"
             and closure.get("slot") == UNKNOWN_SLOT and closure.get("intent_reference") == UNKNOWN_INTENT
             and closure.get("registration_reference") == parent_ref
             and closure.get("segment_reference") == segment_ref
             and closure.get("interruption_reference") == reconciliation_ref,
             "Q99 closure is not the one authorized dispatch")
    _require(closure.get("closure_sha256") == canonical_hash({k: v for k, v in closure.items() if k != "closure_sha256"}),
             "Closure canonical identity changed")
    _require(all(closure.get(k) is True for k in ("permanent", "excluded_from_missing_set", "counts_as_filled_grid_position"))
             and closure.get("request_replay_permitted") is False
             and all(closure.get(k) is None for k in ("service_response", "service_response_reference",
                     "service_usage", "service_latency_seconds", "service_finish_reason"))
             and closure.get("response_envelope_created") is False,
             "Unknown closure must never contain a fabricated service response")
    disposition = closure.get("scoring_disposition", {})
    _require(all(disposition.get(k) == v for k, v in {"kind": "decision-authorized-error",
             "invalid": 1, "request_error": 1, "empty": 0, "answer_credit": 0}.items()),
             "Closure scoring disposition changed")
    record = records[85]
    _require(record["id"] == UNKNOWN_SLOT["record_id"]
             and record["binding_sha256"] == UNKNOWN_SLOT["binding_sha256"], "Closure case binding changed")
    return closure


def _join_slots(cid, records, original, cont1, *, original_ref, segment_ref, plans, closure=None):
    """Pure union; all absent positions are new, all uncertain positions need closure."""
    rule = _scope(cid)
    _require(len(records) == 300 and len({r["id"] for r in records}) == 300, "Need 300 unique validation records")
    _require(not (original.keys() & cont1.keys()), "Original and continuation ordinal overlap")
    expected_keys = {(i, n) for i in (0, 1) for n in range(300)}
    _require(original.keys() | cont1.keys() <= expected_keys, "Out-of-grid ordinal")
    _require(len(original) == rule["prior_n"] and all(v["response"] is not None for v in original.values()),
             "Original saved-answer count differs")
    _require(sum(v["response"] is not None for v in cont1.values()) == rule["cont1_n"],
             "First-continuation answer count differs")
    uncertain = {key for key, value in cont1.items() if value["response"] is None}
    _require(uncertain == ({(0, 85)} if rule["closure_n"] else set())
             and (closure is not None) == bool(rule["closure_n"]), "Unclosed or extra uncertain dispatch")
    if uncertain:
        _require(cont1[0, 85]["intent_reference"] == UNKNOWN_INTENT, "Wrong uncertain dispatch")
    slots, outcomes = [], []
    for index in (0, 1):
        for ordinal, record in enumerate(records):
            slot = {"sample_index": index, "ordinal": ordinal, "record_id": record["id"],
                    "binding_sha256": record["binding_sha256"]}
            key = index, ordinal
            origin = "original" if key in original else "cont1" if key in cont1 else None
            if origin is None:
                slots.append({**slot, "source": "new"})
                continue
            item = original[key] if origin == "original" else cont1[key]
            plan_ref = original_ref if origin == "original" else segment_ref
            identity = canonical_hash(plans[origin]["identity"])
            unknown = key in uncertain
            slot.update(source="closure" if unknown else "prior", origin=origin,
                        intent_reference=item["intent_reference"], plan_reference=plan_ref,
                        identity_sha256=identity)
            if unknown:
                slot["closure_reference"] = deepcopy(CLOSURE_REFERENCE)
            else:
                slot.update(raw_reference=item["raw_reference"], response_sha256=canonical_hash(item["response"]))
            slots.append(slot)
            outcomes.append({"slot": deepcopy(slot), "record": record,
                "evidence_kind": "dispatch_closure" if unknown else "service_response",
                "response": item["response"], "raw_reference": item["raw_reference"],
                "intent_reference": item["intent_reference"], "plan_reference": plan_ref,
                "identity_sha256": identity, "closure": closure if unknown else None,
                "closure_reference": deepcopy(CLOSURE_REFERENCE) if unknown else None})
    remaining = [sum(s["source"] == "new" and s["sample_index"] == i for s in slots) for i in (0, 1)]
    _require(remaining == rule["remaining"], "Q99 never-dispatched set has unexpected counts")
    return slots, outcomes



def _replacement_authority(reader, cid, operation_id, slots, parent):
    """Prove the exact zero-dispatch predecessor without rewriting its record."""
    authority = reader.value(REPLACEMENT_DECISION)
    _require(authority.get("question_id") == "Q102" and authority.get("answered_by") == "copilot"
             and isinstance(authority.get("answer"), str) and authority["answer"],
             "Q102 replacement authority missing")
    closeout = reader.value(ZERO_DISPATCH_CLOSEOUT)
    _require(closeout.get("task") == "T83" and closeout.get("job_id") == "J1438"
             and closeout.get("status") == "failed_before_capture"
             and closeout.get("capture_invoked") is False
             and all(closeout.get(key) == 0 for key in ("total_inference_requests_dispatched",
                     "total_new_service_responses", "total_new_unknown_dispatches", "total_segment_plans")),
             "Q102 requires the committed zero-dispatch closeout")
    old_operation = operation_id.removesuffix("3") + "2"
    entries = [entry for entry in closeout["candidates"] if entry.get("candidate_id") == cid]
    _require(len(entries) == 1, "Missing exact replacement predecessor")
    entry = entries[0]
    _require(entry.get("operation_id") == old_operation and entry.get("status") == "failed_before_capture"
             and entry.get("capture_invoked") is False and entry.get("guard_closed") is True
             and all(entry.get(key) == 0 for key in ("segment_plans", "inference_requests_dispatched",
                     "new_service_responses", "new_unknown_dispatches")), "Predecessor dispatched or is not closed")
    old = reader.value(entry["registration"])
    _require(old.get("candidate_id") == cid and old.get("operation_id") == old_operation
             and old.get("registration_sha256") == canonical_hash({k: v for k, v in old.items() if k != "registration_sha256"})
             and old.get("slots") == slots
             and all(old.get(key) == parent.get(key) for key in ("pack", "job_id", "model", "request_options", "records_sha256"))
             and old.get("remaining_requests") == sum(_scope(cid)["remaining"])
             and old.get("remaining_by_sample") == _scope(cid)["remaining"]
             and old.get("closure_reference") == (CLOSURE_REFERENCE if cid == B_CID else None),
             "Replacement changes the immutable predecessor union")
    host_spec = reader.value(entry["spec"])
    intent = reader.value(entry["original_host_intent"])
    guard_intent = reader.value(entry["original_guard_intent"])
    state = reader.value(entry["terminal_host"])
    guard = reader.value(entry["terminal_guard"])
    _require(host_spec.get("operation_id") == old_operation
             and host_spec.get("validation_reference") == entry["registration"]
             and intent.get("operation_id") == old_operation and intent.get("spec_reference") == entry["spec"]
             and state.get("status") == "deleted" and state.get("absent_at") == entry["confirmed_absent_at"]
             and bool(state.get("absent_at")) and state.get("intent_sha256") == canonical_hash(intent)
             and all(state.get(key) == item for key, item in intent.items())
             and guard.get("status") == "closed" and guard.get("owner_status") == "deleted"
             and guard.get("guard_intent_sha256") == canonical_hash(guard_intent),
             "Replacement predecessor cleanup changed")
    base = Path(entry["registration"]["path"]).parent
    local = Path("outputs/round3/recovery/bs1-r1/validation") / cid / "continuations" / old_operation
    for relative in (base, local):
        directory = reader.root / relative
        _require(not any((directory / name).exists() for name in ("segment-plan.json", "capture-attempt.json")),
                 "Zero-dispatch predecessor has a segment or capture attempt")
        for index in (0, 1):
            for kind in ("intents", "responses"):
                journal = directory / f"sample{index}" / kind
                _require(not journal.exists() or not any(journal.iterdir()), "Zero-dispatch predecessor has a journal")
    return deepcopy(entry["registration"])


def _components(settings, cid, operation_id, root):
    _module_origins()
    root, rule = Path(root).resolve(), _scope(cid, operation_id)
    reader = _Reader(root)
    decision = reader.value(DECISION)
    _require(decision.get("id") == "Q99" and decision.get("task") == "T83"
             and decision.get("status") == "answered" and decision.get("answered_by") == "copilot",
             "Q99 authority missing")
    layout = candidate_lineage.paths(cid, root=root)
    base = layout["validation_public"].relative_to(root).as_posix()
    parent_base = base + "/continuations/" + rule["parent_operation_id"]
    parent_ref = {"path": parent_base + "/registration.json", "sha256": rule["parent_sha256"]}
    segment_ref = {"path": parent_base + "/segment-plan.json", "sha256": rule["segment_sha256"]}
    reconciliation_ref = {"path": parent_base + "/lifecycle/J1342-reconciliation.json",
                          "sha256": rule["reconciliation_sha256"]}
    parent, segment, reconciliation = (reader.value(ref) for ref in (parent_ref, segment_ref, reconciliation_ref))
    _require(parent.get("task") == "T83" and parent.get("kind") == vr.KIND
             and parent.get("candidate_id") == cid and parent.get("operation_id") == rule["parent_operation_id"]
             and parent.get("registration_sha256") == canonical_hash({k: v for k, v in parent.items() if k != "registration_sha256"}),
             "Parent registration identity differs")
    old_ref = parent["old_plan_reference"]
    old_plan = reader.value(old_ref)
    _require(old_ref["path"] == base + "/plan.json", "Wrong original plan")
    # _segment does not call unique_continuation, so it remains valid after a
    # committed cont2 registration exists. It checks the old bounded identity.
    _require(vr._segment(parent, segment_ref, root) == segment, "Parent segment changed")
    spec, records = vr.records_for(cid, root)
    lineage = candidate_lineage.checked_training(cid, root=root, settings=settings)
    training = lineage["lineage"]
    _training_dependencies(reader, cid, spec, lineage)
    _require(parent["lineage"] == training and parent["training_reference"] == lineage["training_references"],
             "Successful training lineage differs")
    _require(parent["records_sha256"] == canonical_hash([r["binding_sha256"] for r in records])
             and parent["request_options"] == spec["request_options"][parent["pack"]], "Validation contract changed")
    expected_plan = {"task": "T83", "candidate_id": cid, "pack": parent["pack"], "split": evaluate.SPLIT,
        "job_id": training["job_id"], "model": training["model"],
        "preregistration_sha256": training["preregistration_sha256"],
        "options": parent["request_options"], "records_sha256": parent["records_sha256"]}
    _require(all(old_plan.get(k) == v for k, v in expected_plan.items()), "Original plan differs from training or validation")
    for key in ("batch_size", "amendment_sha256", "recovery_contract_sha256", "preregistration_commit",
                *candidate_lineage.resource_keys(training)):
        _require(old_plan.get(key) == training[key], "Original recovery plan differs")
    for key, ref in lineage["training_references"].items():
        reader.value(ref)
        if key in ("admission", "status", "summary"):
            _require(old_plan.get("training_" + key + "_sha256") == ref["sha256"], "Original training reference differs")
    existing = {p.parent.name for p in (layout["validation_public"] / "continuations").glob("*/registration.json")}
    _require(existing <= {rule["parent_operation_id"], operation_id, operation_id.removesuffix("3") + "2"}, "Another continuation is registered")
    inherited_source_artifacts = {}
    for name, digest in parent["artifact_files"].items():
        if name.endswith(".py"):
            inherited_source_artifacts[name] = digest
        else:
            reader.raw(name, digest)
    parent_host = "evidence/round3/measurement-hosts/" + rule["parent_operation_id"]
    host_refs = reconciliation["host_receipts"]
    host_values = {k: reader.value(ref) for k, ref in host_refs.items()}
    _require(set(host_refs) == {"spec", "intent", "state", "guard-intent", "guard-state"}
             and all(ref["path"] == parent_host + "/" + name + ".json" for name, ref in host_refs.items()),
             "Parent host receipts differ")
    state, intent, guard = (host_values[k] for k in ("state", "intent", "guard-state"))
    cleanup = reconciliation["cleanup"]
    _require(state.get("status") == "deleted" and state.get("absent_at")
             and state.get("intent_sha256") == canonical_hash(intent)
             and all(state.get(k) == v for k, v in intent.items())
             and state.get("created_at") == segment["identity"].get("created_at")
             and cleanup.get("intent") == host_refs["intent"] and cleanup.get("receipt") == host_refs["state"]
             and cleanup.get("guard_receipt") == host_refs["guard-state"]
             and cleanup.get("absent_at") == state["absent_at"]
             and all(cleanup.get(k) is True for k in ("confirmed_absent", "owner_lock_released",
                     "admission_lock_released", "guard_lock_released", "guard_closed"))
             and guard.get("status") == "closed" and guard.get("owner_status") == "deleted"
             and guard.get("guard_intent_sha256") == canonical_hash(host_values["guard-intent"]),
             "Exact old host cleanup is not complete")
    _require(reconciliation.get("job_id") == "J1342" and reconciliation.get("candidate_id") == cid
             and reconciliation.get("operation_id") == rule["parent_operation_id"]
             and reconciliation.get("registration") == parent_ref and reconciliation.get("segment") == segment_ref
             and reconciliation.get("original_plan") == old_ref and reconciliation.get("status") == "incomplete",
             "Wrong J1342 reconciliation")
    launcher = reader.value(reconciliation["launcher"])
    _require(launcher.get("status") == "failed" and launcher.get("cleanup") == cleanup
             and launcher.get("registration_reference") == parent_ref
             and launcher.get("segment_reference") == segment_ref, "Parent launcher proof differs")
    history_maps = {"original_capture": old_plan["source_hashes"], "cont1_capture": parent["source_hashes"],
                    "cont1_host": host_values["spec"]["source_hashes"]}
    if inherited_source_artifacts:
        history_maps["inherited_dependencies"] = inherited_source_artifacts
    historical_sources = _historical_sources(root, history_maps)
    expected_parent_slots = {(s["sample_index"], s["ordinal"]) for s in segment["slots"]}
    _require(len(parent["slots"]) == 600 and len(expected_parent_slots) == parent["remaining_requests"],
             "Parent grid is not complete and disjoint")
    original_rows = _journal(reader, base, layout["validation_local"].relative_to(root).as_posix(), records, old_plan)
    cont1_rows = _journal(reader, parent_base,
        layout["validation_local"].relative_to(root).as_posix() + "/continuations/" + rule["parent_operation_id"],
        records, segment, expected_slots=expected_parent_slots)
    _pinned_journal_references(reconciliation, records, original_rows, cont1_rows)
    _require({(s["sample_index"], s["ordinal"]) for s in parent["slots"] if s["source"] == "prior"}
             == set(original_rows), "Original raw membership differs from parent registration")
    closure = None
    if rule["closure_n"]:
        closure = reader.value(CLOSURE_REFERENCE)
        _validate_closure(closure, cid=cid, parent_ref=parent_ref, segment_ref=segment_ref,
                          reconciliation_ref=reconciliation_ref, records=records)
        for name, digest in closure["artifact_files"].items():
            reader.raw(name, digest)
        _require(closure["cleanup"] == cleanup, "Closure cleanup differs")
    slots, outcomes = _join_slots(cid, records, original_rows, cont1_rows, original_ref=old_ref,
        segment_ref=segment_ref, plans={"original": old_plan, "cont1": segment}, closure=closure)
    predecessor = _replacement_authority(reader, cid, operation_id, slots, parent)
    window, window_ref = vr.training_window(root)
    reader.value(window_ref)
    sources = _current_sources(reader)
    reader.finish()
    artifacts = {name: digest for name, digest in reader.files.items() if name not in sources}
    value = {"schema_version": 1, "kind": KIND, "task": "T83", "decision_reference": deepcopy(REPLACEMENT_DECISION),
        "historical_decision_reference": deepcopy(DECISION),
        "zero_dispatch_closeout_reference": deepcopy(ZERO_DISPATCH_CLOSEOUT),
        "replaced_registration_reference": predecessor,
        "candidate_id": cid, "operation_id": operation_id, "pack": parent["pack"], "epochs": parent["epochs"],
        "job_id": training["job_id"], "model": training["model"], "lineage": training,
        "training_reference": lineage["training_references"], "request_options": parent["request_options"],
        "preregistration_sha256": training["preregistration_sha256"], "records_sha256": parent["records_sha256"],
        "old_plan_reference": old_ref, "parent_registration_reference": parent_ref,
        "parent_segment_reference": segment_ref, "parent_reconciliation_reference": reconciliation_ref,
        "closure_reference": deepcopy(CLOSURE_REFERENCE) if closure else None,
        "artifact_files": artifacts, "source_hashes": sources, "historical_sources": historical_sources,
        "slots": slots, "remaining_requests": sum(rule["remaining"]),
        "remaining_by_sample": list(rule["remaining"]), "retained_response_pairs": rule["prior_n"] + rule["cont1_n"],
        "closed_unknown_dispatches": rule["closure_n"],
        "minimum_message_bytes_ceiling": vr.workload_ceiling(records, slots),
        "capacity": rule["capacity"], "startup_grace_seconds": 900, "maximum_lifetime_seconds": 64800,
        "training_window_reference": window_ref, "training_window_plan_sha256": window["plan_sha256"],
        "latest_delete_by": window["delete_by"], "latest_delete_by_epoch": window["delete_by_epoch"],
        "fixed_sample_indices": [0, 1], "selection_sample_index": 0, "automatic_retry": False,
        "next_continuation_permitted": False,
        "deadline_policy": "Fresh Q102 cont3 replacement only within the unchanged Q80 absolute horizon; no cont4 or prior deadline renewal"}
    value["registration_sha256"] = canonical_hash(value)
    if settings is not None:
        public_safe(value, settings)
    return {"registration": value, "preregistration": spec, "records": records,
            "retained_outcomes": outcomes, "missing_slots": [s for s in slots if s["source"] == "new"],
            "plans": {"original": old_plan, "cont1": segment}, "closure": closure}


def prepare(settings, cid, operation_id, *, root=ROOT):
    """Read-only complete raw reconstruction before publishing a registration."""
    return _components(settings, cid, operation_id, root)["registration"]


def verify_registration(reference, *, root=ROOT, settings=None):
    """Rebuild registration and return unscored retained outcomes plus missing slots."""
    _module_origins()
    value = vr.checked(reference, root, committed=True)
    rule = _scope(value.get("candidate_id"), value.get("operation_id"))
    _, public = paths(value["candidate_id"], rule["operation_id"], root=root)
    _require(reference["path"] == (public / "registration.json").relative_to(Path(root)).as_posix()
             and value.get("kind") == KIND and value.get("schema_version") == 1 and value.get("task") == "T83"
             and value.get("registration_sha256") == canonical_hash({k: v for k, v in value.items() if k != "registration_sha256"}),
             "Chain registration identity differs")
    proof = _components(settings, value["candidate_id"], value["operation_id"], root)
    _require(proof["registration"] == value, "Chain registration does not reconstruct from exact raw evidence")
    return proof


def load(reference, *, root=ROOT, settings=None, rebuild=True):
    # Until a separately proven cheap path exists, rebuild=False deliberately
    # performs the same raw/dependency checks. It is never a stored-score bypass.
    return verify_registration(reference, root=root, settings=settings)["registration"]


def checked_closure(reference, *, root=ROOT, settings=None):
    """Return only the pinned closure after rebuilding its entire retained union."""
    _require(reference == CLOSURE_REFERENCE, "Only the exact Q99 closure is allowed")
    return _components(settings, B_CID, ALLOWED[B_CID]["operation_id"], root)["closure"]


def validation_artifact(settings, pack, reference, *, root=ROOT):
    value = load(reference, root=root, settings=settings)
    _require(value["pack"] == pack, "Chain host belongs to another pack")
    files = {**value["artifact_files"], **value["source_hashes"], reference["path"]: reference["sha256"]}
    return {"model": {"format": "OpenAI-OSS", "name": value["model"]}, "candidate_id": value["candidate_id"],
            "request_options": value["request_options"], "artifact_files": files,
            "latest_delete_by_epoch": value["latest_delete_by_epoch"], "capacity": value["capacity"],
            "remaining_requests": value["remaining_requests"]}
