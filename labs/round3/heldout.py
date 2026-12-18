"""Committed-plan admission and evaluation-only held-out dataset loading.

Preparation reads manifest/index hashes, never held-out item bytes. A loader
first verifies the committed plan, validation selection, declared phase,
models, gates and source bytes. Only then may it read the one requested set.
Training and selection modules must never import this module.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess

from fsi_ft.evaluate import canonical_hash, parse_json_object
from labs.round3 import evaluate

ROOT = Path(__file__).resolve().parents[2]
SPLITS = {"sealed-v3": 100, "frozen-round1-test": 300}
ROLES = ("base-managed", "round1", "round2", "round3", "oss120b", "frontier")
SOURCES = (*evaluate.CAPTURE_SOURCES, "labs/round3/heldout.py", "labs/round3/heldout_recovery.py", "labs/round3/heldout_capture.py", "harness/fsi_ft/stats.py",
           "harness/fsi_ft/evaluate.py", "labs/round3/measurement_host.py",
           "labs/round3/managed_transport.py", "labs/round3/managed_owner.py")
WORKFLOW_PACKS = {"3A": ("a-extract", "a-code"), "3B": ("a-extract", "a-code"),
                  "3C": ("b-extract", "b-code"), "3D": ("b-extract", "b-code")}
STATISTICS = {"confidence": 0.95, "resamples": 2000, "seed": 42,
              "unit": "case", "multiple_comparisons": "nominal descriptive intervals"}
# Sealed-v3.3 (T81, frozen 12 Dec) predates the Q71 MCC 5561 prompt-line fix
# (T82 f59badc5, 13 Dec) that round-3 training and validation used. Only this
# exact line may differ; the model is sent the frozen corrected prompt. Gold
# labels are unchanged.
SEALED_PROMPT_ERRATA = {("a-code", "sealed-v3", "mcc"): (
    ("\n5561: Motorcycle Shops, Dealers\n", "\n5561: Camper, Recreational and Utility Trailer Dealers\n"),)}
SAMPLE_POLICY = "First final answer; no retries or reasoning substitution; first sample supplies primary metrics"
T107_SCOPE = "evidence/round3/t107/Q167-decision.json"
T107_NOT_RUN = "not run (T107 time-box/scope, lead decision Q167)"


def _path(root, relative):
    if not isinstance(relative, str) or "\\" in relative or Path(relative).is_absolute():
        raise ValueError("Use a repository-relative POSIX reference")
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Reference escapes the repository")
    return path


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _read_metadata(root, relative):
    """Only fixed metadata callers may use this function before admission."""
    raw = _path(root, relative).read_bytes()
    return json.loads(raw), _digest(raw)


def _reference(root, reference, *, prefix="evidence/round3/"):
    if (not isinstance(reference, dict) or not isinstance(reference.get("path"), str)
            or not reference["path"].startswith(prefix) or not reference["path"].endswith(".json")
            or any(part in {"..", "sealed-v3", "test", "frozen-round1-test"} for part in Path(reference["path"]).parts)):
        raise ValueError("Receipt reference is outside its allowed metadata folder")
    value, sha = _read_metadata(root, reference["path"])
    if sha != reference.get("sha256"):
        raise ValueError("Receipt bytes changed: " + reference["path"])
    return value


def _selection(reference, packs, *, root, rebuild):
    selected = _reference(root, reference)
    if selected.get("kind") in {"round3-recovery-selection", "round3-heldout-selection-bundle"}:
        from . import heldout_recovery
        return heldout_recovery.load_selection(reference, packs, root=root, rebuild=rebuild)
    spec = evaluate.registration(root=root)
    prereg_sha = evaluate._registration_reference(spec, root)
    if (selected.get("selection_sha256") != canonical_hash({k: v for k, v in selected.items() if k != "selection_sha256"})
            or selected.get("task") != "T83" or selected.get("split") != evaluate.SPLIT
            or selected.get("preregistration_sha256") != prereg_sha
            or selected.get("preregistration_content_sha256") != canonical_hash(spec)
            or not set(packs) <= set(selected.get("selections", {}))):
        raise ValueError("Selection is changed or belongs to another registration")
    candidates, candidate_files = [], {}
    refs = selected.get("candidate_references", [])
    if len({r.get("candidate_id") for r in refs}) != len(refs):
        raise ValueError("Duplicate validation candidate reference")
    for ref in refs:
        cid = ref.get("candidate_id", "")
        if not re.fullmatch(r"[ab]-(?:extract|code)-e[123]-lr03", cid):
            raise ValueError("Candidate is outside the registered validation grid")
        relative = f"evidence/round3/validation/{cid}/candidate.json"
        candidate, sha = _read_metadata(root, relative)
        if (candidate.get("candidate_sha256") != ref.get("sha256")
                or candidate.get("candidate_sha256") != canonical_hash({k: v for k, v in candidate.items() if k != "candidate_sha256"})):
            raise ValueError("Validation candidate content changed")
        candidates.append(candidate)
        candidate_files[relative] = sha
    for pack in packs:
        choice = selected["selections"][pack]
        runs = choice.get("runs", [])
        chosen = choice.get("selected") or {}
        if (choice.get("status") != "selected" or len(runs) != 3
                or {r.get("epochs") for r in runs} != {1, 2, 3}
                or any(r.get("status") not in {"complete", "failed"} for r in runs)
                or chosen.get("candidate_id") != choice.get("selected_candidate_id")
                or chosen.get("eligible") is not True or chosen.get("validation_n") != 300
                or type(chosen.get("invalid_n")) is not int or not 0 <= chosen["invalid_n"] <= 2
                or choice.get("request_options") != spec["request_options"][pack]):
            raise ValueError("Held-out admission requires complete qualified validation selection")
        match = [c for c in candidates if c["candidate_id"] == chosen["candidate_id"]]
        if len(match) != 1 or match[0].get("model") != chosen.get("model") or match[0].get("job_id") != chosen.get("job_id"):
            raise ValueError("Selected model/job differs from its validation candidate")
    if rebuild:
        rebuilt = evaluate.select_candidates(candidates, spec, root=root)
        if rebuilt != selected:
            raise ValueError("Selection does not reproduce from validation-only receipts")
    return selected, spec, candidate_files


def _index(root):
    relative = "data/packs/SEALED-V3.sha256"
    raw = _path(root, relative).read_bytes()
    result = {}
    for line in raw.decode("utf-8").splitlines():
        if not line.strip():
            continue
        sha, path = line.split(maxsplit=1)
        if not re.fullmatch(r"[a-f0-9]{64}", sha) or path in result:
            raise ValueError("Malformed or duplicate sealed index entry")
        if not re.fullmatch(r"data/packs/[ab]-(?:extract|code)/sealed-v3/(?:src|sealed|sealed.meta)\.jsonl", path):
            raise ValueError("Sealed index contains an unexpected path")
        result[path] = sha
    return result, {relative: _digest(raw)}


def dataset_contract(pack, split, preregistration, *, root=ROOT):
    """Build a dependency map from metadata, without reading held-out JSONL."""
    if pack not in evaluate.PACKS or split not in SPLITS:
        raise ValueError("Unknown held-out pack or split")
    folder = f"data/packs/{pack}"
    original, manifest_sha = _read_metadata(root, folder + "/manifest.json")
    if original.get("pack") != pack:
        raise ValueError("Original manifest belongs to another pack")
    files = {folder + "/manifest.json": manifest_sha}
    contracts = {}
    subtasks = preregistration["inputs"][pack]["subtask_counts"]["val"]
    for sub in subtasks:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", sub):
            raise ValueError("Unsafe subtask")
        contracts[sub] = {}
        for area, suffix in (("schemas", "schema.json"), ("prompts", "system.txt")):
            relative = f"data/{area}/" + ("round3/" if split == "sealed-v3" else "") + f"{pack}.{sub}.{suffix}"
            if split == "sealed-v3":
                # Shared schema/prompt definitions contain no held-out item.
                sha = _digest(_path(root, relative).read_bytes())
            else:
                sha = original["sha256"][f"../../{area}/{pack}.{sub}.{suffix}"]
            files[relative] = sha
            contracts[sub]["schema" if area == "schemas" else "prompt"] = relative
    for taxonomy in original.get("taxonomies", {}).values():
        relative = taxonomy["file"]
        if not re.fullmatch(r"data/taxonomies/[A-Za-z0-9_.-]+\.json", relative):
            raise ValueError("Taxonomy reference is outside public taxonomy definitions")
        files[relative] = taxonomy["sha256"]
    if split == "sealed-v3":
        entries, index = _index(root)
        files.update(index)
        dataset = {name: f"{folder}/sealed-v3/{name}" for name in ("src.jsonl", "sealed.jsonl", "sealed.meta.jsonl")}
        for relative in dataset.values():
            files[relative] = entries[relative]
        chat, meta, expected_split = dataset["sealed.jsonl"], dataset["sealed.meta.jsonl"], "sealed-v3"
    else:
        if original.get("counts", {}).get("test", {}).get("total") != SPLITS[split]:
            raise ValueError("Original frozen-test count changed")
        chat, meta, expected_split = f"{folder}/test.jsonl", f"{folder}/test.meta.jsonl", "test"
        for filename in ("test.jsonl", "test.meta.jsonl"):
            files[f"{folder}/{filename}"] = original["sha256"][filename]
    if any(not isinstance(sha, str) or not re.fullmatch(r"[a-f0-9]{64}", sha) for sha in files.values()):
        raise ValueError("Every dependency needs a SHA-256")
    return {"pack": pack, "split": split, "n": SPLITS[split], "files": files,
            "chat_path": chat, "metadata_path": meta, "metadata_split": expected_split,
            "contracts": contracts, "source_sha256": canonical_hash(files),
            "schema_generation": "round3" if split == "sealed-v3" else "round1"}


def _scope(reference, *, root):
    """Bind the lead's narrower T107 reporting scope, without opening items."""
    if reference is None:
        return None
    if not isinstance(reference, dict) or reference.get("path") != T107_SCOPE:
        raise ValueError("T107 scope needs the exact Q167 decision receipt")
    value = _reference(root, reference)
    _committed(root, reference)
    if (value.get("task") != "T107" or value.get("question_id") != "Q167"
            or value.get("answered_by") != "copilot"
            or value.get("required_roles") != ["base-managed", "round3-selected"]
            or set(value.get("required_splits", [])) != set(SPLITS)
            or value.get("unrun_role_label") != T107_NOT_RUN):
        raise ValueError("T107 scope differs from the Q167 lead decision")
    return value


def _models(models, pack, choice, preregistration, *, root, scope=None):
    if set(models) != set(ROLES):
        raise ValueError("Every model role must be declared, including unavailable round 2")
    for role, value in models.items():
        if value.get("status") == "not_run":
            if (scope is None or role not in {"round1", "round2", "oss120b", "frontier"}
                    or (role == "round2" and pack in {"a-code", "b-extract"})
                    or value != {"status": "not_run", "reason": T107_NOT_RUN,
                                 "decision": "Q167", "paired": False}):
                raise ValueError("Only Q167 secondary roles may be explicitly not run")
            continue
        if value.get("status") == "unavailable":
            if role != "round2" or pack not in {"a-code", "b-extract"} or not value.get("reason"):
                raise ValueError("Only the explicitly untrained round-2 cells may be unavailable")
            continue
        if role == "round2" and pack in {"a-code", "b-extract"}:
            raise ValueError("An untrained round-2 cell cannot use a surrogate")
        if role == "round1" and value.get("status") == "historical":
            _reference(root, value.get("reference"), prefix="evidence/")
            if not value.get("model") or value.get("paired") is not False:
                raise ValueError("Historical round 1 must identify its model and be explicitly unpaired")
            continue
        identity = value.get("identity", {})
        model = identity.get("model", {}).get("name") if isinstance(identity, dict) else None
        if (value.get("status") != "ready" or not model or not identity.get("deployment")
                or not identity.get("created_at") or not identity.get("account_sha256")
                or not identity.get("endpoint_sha256") or not value.get("delete_by")):
            raise ValueError("Every intended live model needs a ready deployment incarnation and deadline")
        if datetime.fromisoformat(value["delete_by"]).tzinfo is None:
            raise ValueError("Model deletion deadlines require a timezone")
        if value.get("serving") != ("managed" if role == "base-managed" else "serverless"):
            raise ValueError("Unexpected model serving route")
        if role == "round3" and model != choice["selected"]["model"]:
            raise ValueError("Round-3 host differs from the validation-selected model")
        if role == "base-managed" and "gpt-oss-20b" not in model:
            raise ValueError("Untuned baseline must be gpt-oss-20b")
        if role == "oss120b" and "gpt-oss-120b" not in model:
            raise ValueError("Open comparator must be gpt-oss-120b")
        if role == "round2":
            relative = f"evidence/round2/o20-{pack}-selection.json"
            expected = preregistration["source_bindings"][relative]
            selection = _reference(root, {"path": relative, "sha256": expected}, prefix="evidence/round2/")
            if model != selection["tracks"][pack[0]]["model"]:
                raise ValueError("Round-2 host differs from the frozen T78 artifact")


def _phase(plan, *, root):
    phase = plan.get("phase")
    if phase == "pattern":
        if (plan.get("workflow_claim") is not False or plan.get("samples_per_item") != 1
                or plan.get("gates") or plan.get("joint_gold_approval") or plan.get("joint_gold_files")
                or plan.get("workflows")):
            raise ValueError("Pattern-only capture cannot claim workflow or agreement results")
        return
    if phase != "workflow" or plan.get("workflow_claim") is not True or plan.get("samples_per_item") != 2:
        raise ValueError("Declare pattern-only or approved workflow measurement explicitly")
    approval = _reference(root, plan.get("joint_gold_approval"))
    workflows = plan.get("workflows", [])
    if (not workflows or len(set(workflows)) != len(workflows) or not set(workflows) <= set(WORKFLOW_PACKS)
            or approval.get("status") != "approved" or approval.get("approved_by") != "copilot"
            or approval.get("scope") != "round3_workflow_joint_gold"
            or not set(workflows) <= set(approval.get("workflows", [])) or not approval.get("files")):
        raise ValueError("Workflow measurement requires approved independent joint gold")
    if set(plan.get("gates", {})) != set(workflows):
        raise ValueError("Every intended workflow needs frozen role gates")
    if plan.get("joint_gold_files") != approval["files"]:
        raise ValueError("Workflow gold dependencies differ from their approval")
    for relative, sha in approval["files"].items():
        if (not isinstance(relative, str) or not relative.startswith("data/")
                or ".." in Path(relative).parts or "\\" in relative
                or not re.fullmatch(r"[a-f0-9]{64}", str(sha))):
            raise ValueError("Every approved joint-gold file needs a safe path and SHA-256")
    for workflow in workflows:
        needed = WORKFLOW_PACKS[workflow]
        if not set(needed) <= set(plan["packs"]):
            raise ValueError("Workflow needs both its extraction and coding pack")
        active = {role for role in ROLES if all(plan["packs"][pack]["models"][role]["status"] == "ready" for pack in needed)}
        if set(plan["gates"][workflow]) != active:
            raise ValueError("Every live workflow role needs its own validation gate")
        for role, reference in plan["gates"][workflow].items():
            gate = _reference(root, reference)
            n, correct = gate.get("eligible_n"), gate.get("joint_correct_n")
            if (gate.get("gate_sha256") != canonical_hash({k: v for k, v in gate.items() if k != "gate_sha256"})
                    or gate.get("calibration_split") != evaluate.SPLIT or gate.get("workflow_id") != workflow
                    or gate.get("role") != role or gate.get("target_precision") != 0.99
                    or type(n) is not int or type(correct) is not int or not 0 <= correct <= n <= gate.get("calibration_n", -1)
                    or gate.get("precision") != (correct / n if n else None)
                    or gate.get("accept_agreement") != (n > 0 and correct / n >= 0.99)):
                raise ValueError("Workflow gate is changed, incomplete or not validation-calibrated")
            schemas = gate.get("schema_bindings", {})
            contracts = gate.get("workflow_contract_bindings", {})
            if (gate.get("capture_proof_complete") is not True or gate.get("independent_gold_complete") is not True
                    or not re.fullmatch(r"[a-f0-9]{64}", str(gate.get("scored_rows_sha256", "")))
                    or not isinstance(schemas, dict) or not schemas or not isinstance(contracts, dict)
                    or set(contracts) != set(schemas)
                    or any(not re.fullmatch(r"[a-z][a-z0-9_]*", str(sub)) for sub in schemas)
                    or any(not isinstance(binding, dict)
                           or set(binding) != {"extract_schema_sha256", "code_schema_sha256"}
                           or any(not re.fullmatch(r"[a-f0-9]{64}", str(sha)) for sha in binding.values())
                           for binding in schemas.values())
                    or any(not re.fullmatch(r"[a-f0-9]{64}", str(sha)) for sha in contracts.values())):
                raise ValueError("Workflow gate needs complete independent gold, distinct capture proof and schema/contract bindings")
            # Gates follow the exact artifact and inference settings. A fresh
            # bounded host may serve that artifact; this phase separately pins
            # its full deployment incarnation in the committed model identity.
            model_bindings = {pack: canonical_hash({
                "model": plan["packs"][pack]["models"][role]["identity"]["model"],
                "request_options": plan["packs"][pack]["options"]}) for pack in needed}
            if gate.get("model_bindings") != model_bindings:
                raise ValueError("Workflow gate was not calibrated for these exact model artifacts and request options")


def prepare_plan(selection_reference, models_by_pack, *, plan_id, phase="pattern", splits=None,
                 workflows=None, gates=None, joint_gold_approval=None, scope_decision=None, root=ROOT):
    """Prepare a reviewable plan without opening any sealed/frozen item file."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,80}", plan_id):
        raise ValueError("Use a safe immutable plan ID")
    packs = sorted(models_by_pack)
    if not packs or not set(packs) <= set(evaluate.PACKS):
        raise ValueError("Declare known pattern packs")
    splits = list(splits or SPLITS)
    if not splits or len(set(splits)) != len(splits) or not set(splits) <= set(SPLITS):
        raise ValueError("Only sealed-v3 and original frozen round-1 test are supported")
    scope = _scope(scope_decision, root=root)
    if scope is not None and (phase != "pattern" or set(splits) != set(SPLITS)):
        raise ValueError("T107 requires pattern measurement on both registered splits")
    selected, spec, candidate_files = _selection(selection_reference, packs, root=root, rebuild=True)
    plan = {"schema_version": 1, "task": "T83", "id": plan_id, "phase": phase,
            "workflow_claim": phase == "workflow", "samples_per_item": 2 if phase == "workflow" else 1,
            "splits": splits, "selection_reference": deepcopy(selection_reference),
            "preregistration_sha256": evaluate._registration_reference(spec, root),
            "validation_candidate_files": candidate_files,
            "source_hashes": {relative: _digest(_path(root, relative).read_bytes()) for relative in SOURCES},
            "packs": {}, "workflows": list(workflows or []), "gates": deepcopy(gates or {}),
            "joint_gold_approval": deepcopy(joint_gold_approval),
            "joint_gold_files": {}, "sample_policy": SAMPLE_POLICY, "statistics": deepcopy(STATISTICS)}
    if scope is not None:
        plan.update(execution_owner="T107", scope_decision=deepcopy(scope_decision))
    if phase == "workflow":
        plan["joint_gold_files"] = deepcopy(_reference(root, joint_gold_approval).get("files", {}))
    for pack in packs:
        choice = selected["selections"][pack]
        _models(models_by_pack[pack], pack, choice, spec, root=root, scope=scope)
        plan["packs"][pack] = {"selected_candidate_id": choice["selected_candidate_id"],
            "options": deepcopy(choice["request_options"]), "models": deepcopy(models_by_pack[pack]),
            "controls": deepcopy(spec["baseline_design_evidence"][pack]["subtasks"]),
            "datasets": {split: dataset_contract(pack, split, spec, root=root) for split in splits}}
    _phase(plan, root=root)
    plan["plan_sha256"] = canonical_hash(plan)
    return plan


def publish_plan(plan, *, root=ROOT):
    """Write once for review/commit. Publication alone never unlocks data."""
    _validate(plan, root=root)
    relative = f"evidence/round3/heldout/{plan['id']}/plan.json"
    evaluate.write_candidate(_path(root, relative), plan)
    return {"path": relative, "sha256": _digest(_path(root, relative).read_bytes())}


def _committed(root, reference):
    relative = reference["path"]
    result = subprocess.run(["git", "show", "HEAD:" + relative], cwd=root, capture_output=True, check=False)
    raw = _path(root, relative).read_bytes()
    if result.returncode or result.stdout != raw or _digest(raw) != reference["sha256"]:
        raise ValueError("Evaluation plan must be committed with its exact published bytes")
    commit = subprocess.run(["git", "log", "-1", "--format=%H", "--", relative], cwd=root,
                            capture_output=True, text=True, check=True).stdout.strip()
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("Evaluation plan has no commit provenance")
    return commit


def _validate(plan, *, root):
    if (plan.get("schema_version") != 1 or plan.get("task") != "T83"
            or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,80}", str(plan.get("id", "")))
            or plan.get("statistics") != STATISTICS or plan.get("sample_policy") != SAMPLE_POLICY
            or plan.get("plan_sha256") != canonical_hash({k: v for k, v in plan.items() if k != "plan_sha256"})):
        raise ValueError("Evaluation plan changed")
    if ("execution_owner" in plan) != ("scope_decision" in plan):
        raise ValueError("Execution owner and scope decision must be bound together")
    scope = _scope(plan.get("scope_decision"), root=root)
    if (scope is not None and (plan.get("execution_owner") != "T107"
            or plan.get("phase") != "pattern" or set(plan.get("splits", [])) != set(SPLITS))
            or "execution_owner" in plan and scope is None):
        raise ValueError("T107 requires its explicit pattern scope and both registered splits")
    packs = plan.get("packs", {})
    splits = plan.get("splits", [])
    if (not packs or not set(packs) <= set(evaluate.PACKS) or not splits
            or len(set(splits)) != len(splits) or not set(splits) <= set(SPLITS)):
        raise ValueError("Evaluation scope changed")
    selected, spec, candidates = _selection(plan["selection_reference"], packs, root=root, rebuild=False)
    if (plan.get("preregistration_sha256") != evaluate._registration_reference(spec, root)
            or plan.get("validation_candidate_files") != candidates):
        raise ValueError("Frozen validation selection dependencies changed")
    expected_sources = {relative: _digest(_path(root, relative).read_bytes()) for relative in SOURCES}
    if plan.get("source_hashes") != expected_sources:
        raise ValueError("Frozen evaluation/capture/scoring source changed")
    for pack, contract in packs.items():
        choice = selected["selections"][pack]
        if (contract.get("options") != choice["request_options"]
                or contract.get("selected_candidate_id") != choice["selected_candidate_id"]
                or contract.get("controls") != spec["baseline_design_evidence"][pack]["subtasks"]
                or set(contract.get("datasets", {})) != set(splits)):
            raise ValueError("Selected settings, controls or datasets changed")
        _models(contract["models"], pack, choice, spec, root=root, scope=scope)
        for split in splits:
            if contract["datasets"][split] != dataset_contract(pack, split, spec, root=root):
                raise ValueError("Frozen dataset/schema/prompt dependency map changed")
    _phase(plan, root=root)


def validate_plan_reference(reference, *, root=ROOT):
    plan = _reference(root, reference, prefix="evidence/round3/heldout/")
    if reference["path"] != f"evidence/round3/heldout/{plan.get('id')}/plan.json":
        raise ValueError("Evaluation plan reference and operation ID differ")
    # This gate precedes validation data reads, metadata reads and every
    # possible held-out byte read.
    commit = _committed(root, reference)
    _validate(plan, root=root)
    return plan, commit


def freeze(reference, *, root=ROOT):
    plan, commit = validate_plan_reference(reference, root=root)
    receipt = {"task": "T83", "plan_reference": reference, "plan_sha256": plan["plan_sha256"],
               "plan_commit": commit, "phase": plan["phase"]}
    evaluate.write_candidate(root / f"outputs/round3/heldout/{plan['id']}/freeze.json", receipt)
    return receipt


def load_records(reference, pack, split, *, role=None, root=ROOT):
    """Evaluation-only loader; verify all admission gates before first JSONL."""
    if pack not in evaluate.PACKS or split not in SPLITS:
        raise ValueError("Unknown held-out pack or split")
    plan, commit = validate_plan_reference(reference, root=root)
    expected_freeze = {"task": "T83", "plan_reference": reference, "plan_sha256": plan["plan_sha256"],
                       "plan_commit": commit, "phase": plan["phase"]}
    path = root / f"outputs/round3/heldout/{plan['id']}/freeze.json"
    if not path.is_file() or json.loads(path.read_bytes()) != expected_freeze:
        raise ValueError("Freeze the committed plan before opening held-out data")
    if pack not in plan["packs"] or split not in plan["splits"]:
        raise ValueError("Requested capture is outside the frozen plan")
    cell = plan["packs"][pack]
    if role is not None and (role not in ROLES or cell["models"][role]["status"] != "ready"):
        raise ValueError("Unavailable or historical role has no live capture cell")
    contract = cell["datasets"][split]
    raw = {}
    # No item byte is opened until every static, selection and commit gate
    # above has passed. Only this split's complete dependency closure is read.
    for relative, expected_sha in {**plan["joint_gold_files"], **contract["files"]}.items():
        content = _path(root, relative).read_bytes()
        if _digest(content) != expected_sha:
            raise ValueError("Frozen dataset bytes changed: " + relative)
        raw[relative] = content
    chats, metadata = (evaluate._lines(raw[contract[key]]) for key in ("chat_path", "metadata_path"))
    if len(chats) != SPLITS[split] or len(metadata) != SPLITS[split]:
        raise ValueError("Complete held-out split and matching metadata are required")
    records, seen = [], set()
    for chat, meta in zip(chats, metadata, strict=True):
        iid, sub = meta.get("id"), meta.get("subtask")
        # Sealed-v3 metadata (T81) omits pack/split; its hash-bound path already
        # binds both, so only a present-but-different value is rejected.
        if (not isinstance(iid, str) or not iid or iid in seen or meta.get("pack", pack) != pack
                or meta.get("split", contract["metadata_split"]) != contract["metadata_split"]
                or sub not in contract["contracts"]):
            raise ValueError("Held-out identity, subtask or metadata split differs")
        seen.add(iid)
        messages = chat.get("messages", [])
        if ([m.get("role") for m in messages] != ["system", "user", "assistant"]
                or any(not isinstance(m.get("content"), str) or not m["content"].strip() for m in messages)):
            raise ValueError("Held-out case needs nonempty frozen system/user/assistant messages")
        definitions = contract["contracts"][sub]
        schema = json.loads(raw[definitions["schema"]])
        prompt = raw[definitions["prompt"]].decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
        sent = messages[0]["content"].replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
        for old, new in SEALED_PROMPT_ERRATA.get((pack, split, sub), ()):
            if sent.count(old) == 1:
                sent = sent.replace(old, new)
        if sent != prompt:
            raise ValueError("Held-out system prompt differs from its frozen generation")
        messages = [{**messages[0], "content": prompt}, *messages[1:]]
        gold = parse_json_object(messages[2]["content"])
        if gold is None or canonical_hash(gold) != canonical_hash(meta.get("target")):
            raise ValueError("Held-out assistant gold and metadata disagree")
        record = {"id": iid, "pack": pack, "split": split, "subtask": sub,
            "messages": deepcopy(messages[:2]), "gold": gold, "schema": schema,
            "source_sha256": contract["source_sha256"],
            "schema_sha256": contract["files"][definitions["schema"]],
            "request_options": deepcopy(cell["options"])}
        record["binding_sha256"] = evaluate.binding(record)
        evaluate.check_record(record)
        records.append(record)
    return records


def compare_saved(reference, base, tuned, *, root=ROOT):
    """Compare complete saved rows without loading any held-out dataset item."""
    plan, _ = validate_plan_reference(reference, root=root)
    if base.get("role") != "base-managed" or base.get("pack") != tuned.get("pack") or base.get("split") != tuned.get("split"):
        raise ValueError("Saved comparison needs a matching base pack and split")
    pack, split = base.get("pack"), base.get("split")
    if pack not in plan["packs"] or split not in plan["splits"]:
        raise ValueError("Saved comparison is outside the plan")
    cell = plan["packs"][pack]
    for result in (base, tuned):
        role = result.get("role")
        if (role not in ROLES or cell["models"][role]["status"] != "ready"
                or result.get("plan_sha256") != plan["plan_sha256"]
                or result.get("identity_sha256") != canonical_hash(cell["models"][role]["identity"])
                or result.get("rows_sha256") != canonical_hash(result.get("rows"))
                or len(result.get("rows", [])) != SPLITS[split]
                or any(r.get("source_sha256") != cell["datasets"][split]["source_sha256"]
                       or r.get("request_options") != cell["options"] for r in result["rows"])):
            raise ValueError("Saved result is incomplete or differs from its frozen identity/data/settings")
    paired = evaluate.compare_rows(base["rows"], tuned["rows"])
    return {"plan_sha256": plan["plan_sha256"], "phase": plan["phase"],
            "workflow_claim": False, "base_role": base["role"], "tuned_role": tuned["role"],
            "controls": deepcopy(cell["controls"]), "paired": paired,
            "note": "Pattern metrics only; this report makes no workflow straight-through claim"}
