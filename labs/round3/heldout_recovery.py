"""Metadata admission for recovery selections and multi-pack selection bundles.

This adapter never opens a held-out item or calls a cloud API. Preparation
rebuilds each recovery choice with the existing validation-only selector.
Later admission binds the committed candidates, terminal histories and
implementation bytes without re-running ranking. It creates no serving host.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

from fsi_ft.evaluate import canonical_hash
from . import evaluate, recovery_select, recovery_validation

ROOT = Path(__file__).resolve().parents[2]
RECOVERY_KIND = "round3-recovery-selection"
BUNDLE_KIND = "round3-heldout-selection-bundle"
SOURCE = "labs/round3/heldout_recovery.py"
SHA = re.compile(r"[a-f0-9]{64}")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _read(root, relative, files):
    """Call only with an exact metadata or implementation path we constructed."""
    raw = recovery_validation._committed(root, relative)
    digest = _sha(raw)
    if relative in files and files[relative] != digest:
        raise ValueError("Selection dependency changed during admission")
    files[relative] = digest
    return raw


def _receipt(reference, root, files):
    path = reference.get("path", "") if isinstance(reference, dict) else ""
    allowed = (r"evidence/round3/recovery/bs1-r1/selection/[ab]-(?:extract|code)\.json",
               r"evidence/round3/selection-bundles/[a-z0-9][a-z0-9-]{2,80}\.json")
    if (not any(re.fullmatch(pattern, path) for pattern in allowed)
            or not SHA.fullmatch(str(reference.get("sha256", "")))):
        raise ValueError("Use an exact recovery selection or selection-bundle reference")
    raw = _read(root, path, files)
    if _sha(raw) != reference["sha256"]:
        raise ValueError("Selection receipt bytes changed")
    return json.loads(raw)


def _qualified(choice, candidates, spec, pack):
    expected = {recovery_validation.candidate_id(pack, epoch) for epoch in (1, 2, 3)}
    runs, chosen = choice.get("runs", []), choice.get("selected") or {}
    if (choice.get("status") != "selected" or choice.get("selection_pool") != "bs1-r1-only"
            or choice.get("batch_size") != 1 or len(runs) != 3
            or {row.get("candidate_id") for row in runs} != expected
            or {row.get("epochs") for row in runs} != {1, 2, 3}
            or any(row.get("status") not in {"complete", "failed"} for row in runs)
            or chosen.get("candidate_id") != choice.get("selected_candidate_id")
            or chosen not in runs or chosen.get("eligible") is not True
            or chosen.get("status") != "complete" or chosen.get("validation_n") != 300
            or type(chosen.get("invalid_n")) is not int or not 0 <= chosen["invalid_n"] <= 2
            or choice.get("request_options") != spec["request_options"][pack]):
        raise ValueError("Recovery held-out admission requires a complete qualified validation choice")
    for run in runs:
        candidate = candidates[run["candidate_id"]]
        if (any(run.get(key) != candidate.get(key) for key in
                ("candidate_id", "epochs", "model", "job_id", "status", "candidate_sha256"))
                or run.get("batch_size") != 1 or candidate.get("batch_size") != 1
                or candidate.get("selection_pool") != "bs1-r1-only"):
            raise ValueError("Recovery choice differs from its exact candidate receipts")


def _recovery(value, reference, packs, *, root, rebuild, files):
    selections = value.get("selections", {})
    if (len(selections) != 1 or set(packs) != set(selections)
            or not set(selections) <= set(evaluate.PACKS)):
        raise ValueError("A recovery selection covers exactly its one declared pack")
    pack = next(iter(selections))
    if reference["path"] != f"evidence/round3/recovery/bs1-r1/selection/{pack}.json":
        raise ValueError("Recovery selection path and pack differ")
    spec = evaluate.registration(root=root)
    preregistration_sha = evaluate._registration_reference(spec, root)
    if (value.get("schema_version") != 1 or value.get("kind") != RECOVERY_KIND
            or value.get("task") != "T83" or value.get("split") != evaluate.SPLIT
            or value.get("heldout_eligible") is not True
            or value.get("preregistration_sha256") != preregistration_sha
            or value.get("preregistration_content_sha256") != canonical_hash(spec)
            or value.get("selection_sha256") != canonical_hash(
                {key: item for key, item in value.items() if key != "selection_sha256"})):
        raise ValueError("Recovery selection is changed, incomplete or from another registration")
    bundle = recovery_select.load_terminal_pool(pack, root=root)
    contract, pool = bundle["contract"], bundle["pool"]
    if (value.get("terminal_receipts") != bundle["receipt_sha256"]
            or value.get("terminal_pool_sha256") != pool["pool_sha256"]
            or value.get("recovery_contract_sha256") != contract["contract_sha256"]
            or value.get("amendment_sha256") != contract["amendment_sha256"]):
        raise ValueError("Recovery selection terminal history or frozen recipe changed")
    resource = contract.get("kind") == recovery_select.RESOURCE_KIND
    resource_fields = {"resource_amendment_sha256": "resource_amendment_sha256",
        "training_account_sha256": "target_account_sha256",
        "training_endpoint_sha256": "target_endpoint_sha256",
        "training_endpoint_identity_sha256": "target_serving_endpoint_sha256"}
    if any((value.get(key) != contract.get(source) if resource else key in value)
           for key, source in resource_fields.items()):
        raise ValueError("Recovery selection resource lineage differs from its contract")
    # load_terminal_pool already constructs and validates these exact metadata
    # and source paths; never use arbitrary paths supplied only by a receipt.
    for relative, expected in bundle["receipt_sha256"].items():
        if _sha(_read(root, relative, files)) != expected:
            raise ValueError("Recovery selection dependency bytes changed")
    for relative in (recovery_validation.REGISTRATION, recovery_validation.AMENDMENT):
        _read(root, relative, files)
    if resource:
        _read(root, "evidence/round3/recovery/bs1-r1/resource-amendment-q80.json", files)
    refs = value.get("candidate_references", [])
    expected_ids = {recovery_validation.candidate_id(pack, epoch) for epoch in (1, 2, 3)}
    if len(refs) != 3 or {ref.get("candidate_id") for ref in refs} != expected_ids:
        raise ValueError("Recovery selection needs all three distinct candidate references")
    replay_keys = {"candidate_artifacts", "historical_replays", "historical_source_sha256", "historical_input_sha256",
                   "execution_owner", "validation_serving_deviation"}
    present = replay_keys & set(value)
    if present and present != replay_keys:
        raise ValueError("Source-aware selection is missing exact replay dependencies")
    artifacts = value.get("candidate_artifacts") if present else None
    if present and (not isinstance(artifacts, dict) or set(artifacts) != expected_ids):
        raise ValueError("Explicit candidate artifacts must cover exactly the complete grid")
    candidates = {}
    for ref in refs:
        cid = ref["candidate_id"]
        relative = f"evidence/round3/recovery/bs1-r1/validation/{cid}/candidate.json"
        if artifacts is not None:
            artifact = artifacts[cid]
            pattern = (re.escape(f"evidence/round3/recovery/bs1-r1/validation/{cid}/")
                       + r"(?:continuations/[a-z0-9][a-z0-9-]{2,38}/)?candidate\.json")
            if (not isinstance(artifact, dict) or set(artifact) != {"path", "sha256"}
                    or re.fullmatch(pattern, str(artifact.get("path"))) is None
                    or SHA.fullmatch(str(artifact.get("sha256"))) is None):
                raise ValueError("Explicit candidate path or file hash is invalid")
            relative = artifact["path"]
        raw = _read(root, relative, files)
        if artifacts is not None and _sha(raw) != artifacts[cid]["sha256"]:
            raise ValueError("Explicit candidate artifact bytes changed")
        candidate = json.loads(raw)
        if (candidate.get("candidate_id") != cid or candidate.get("pack") != pack
                or candidate.get("candidate_sha256") != ref.get("sha256")
                or candidate.get("candidate_sha256") != canonical_hash(
                    {key: item for key, item in candidate.items() if key != "candidate_sha256"})):
            raise ValueError("Recovery validation candidate content changed")
        candidates[cid] = candidate
    context = (recovery_select.replay_context(list(candidates.values()), artifacts, root=root,
        receipts=value["historical_replays"], execute=False) if artifacts is not None else None)
    historic = set(value.get("historical_replays", {}))
    continuation_sources = recovery_select._continuation_sources(
        [candidate for cid, candidate in candidates.items() if cid not in historic], root)
    sources = {**bundle["source_sha256"], **continuation_sources,
               **(context["source_sha256"] if context else {})}
    if value.get("source_sha256") != sources:
        raise ValueError("Recovery selection source dependency map differs from its exact union")
    if context is not None:
        if any(value.get(key) != expected for key, expected in context["metadata"].items()):
            raise ValueError("Source-aware selection replay dependency map differs from its exact union")
        for relative, digest in context["files"].items():
            if relative in files and files[relative] != digest:
                raise ValueError("Historical and current selection dependencies disagree")
            files[relative] = digest
    for relative, expected in sources.items():
        if _sha(_read(root, relative, files)) != expected:
            raise ValueError("Recovery selection dependency bytes changed")
    _qualified(selections[pack], candidates, spec, pack)
    kwargs = {"candidate_references": artifacts} if artifacts is not None else {}
    if rebuild and recovery_select.select_candidates(list(candidates.values()), pack, root=root, **kwargs) != value:
        raise ValueError("Recovery selection does not reproduce from validation-only first answers")
    return value, spec, files


def load_selection(reference, packs, *, root=ROOT, rebuild=True):
    """Return the same selection/spec/dependency tuple as heldout._selection.

    No original candidate is renamed. Each recovery choice remains bound to
    its own original and recovered terminal grid, including resource lineage.
    """
    root = Path(root)
    packs = list(packs)
    if not packs or len(set(packs)) != len(packs) or not set(packs) <= set(evaluate.PACKS):
        raise ValueError("Declare distinct registered packs for held-out admission")
    files = {}
    value = _receipt(reference, root, files)
    if value.get("kind") == RECOVERY_KIND:
        return _recovery(value, reference, packs, root=root, rebuild=rebuild, files=files)
    if (value.get("kind") != BUNDLE_KIND or value.get("schema_version") != 1
            or value.get("task") != "T83" or value.get("split") != evaluate.SPLIT
            or value.get("selection_sha256") != canonical_hash(
                {key: item for key, item in value.items() if key != "selection_sha256"})
            or set(value.get("source_selections", {})) != set(packs)
            or reference["path"] != f"evidence/round3/selection-bundles/{value.get('id')}.json"):
        raise ValueError("Selection bundle has changed or differs from its declared scope")
    rebuilt, spec, dependencies = prepare_bundle(value["source_selections"], bundle_id=value["id"],
        root=root, rebuild=rebuild)
    if value != rebuilt:
        raise ValueError("Selection bundle differs from its committed per-pack choices")
    for relative, digest in dependencies.items():
        if relative in files and files[relative] != digest:
            raise ValueError("Bundle dependency changed during admission")
        files[relative] = digest
    return value, spec, files


def prepare_bundle(references, *, bundle_id, root=ROOT, rebuild=True):
    """Combine committed per-pack recovery choices, without opening held-out data.

    Returns a receipt and its checked registration/dependencies. The caller
    writes the receipt with evaluate.write_candidate under selection-bundles
    and commits it before using it as a held-out selection reference.
    """
    if (not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,80}", str(bundle_id))
            or not isinstance(references, dict) or not references
            or not set(references) <= set(evaluate.PACKS)):
        raise ValueError("Use a safe bundle ID and registered per-pack selections")
    selections, candidates, dependencies, registration = {}, [], {}, None
    for pack, reference in sorted(references.items()):
        if reference.get("path") != f"evidence/round3/recovery/bs1-r1/selection/{pack}.json":
            raise ValueError("Bundles accept exact per-pack recovery choices, never nested bundles or surrogates")
        choice, spec, files = load_selection(reference, [pack], root=root, rebuild=rebuild)
        if registration is not None and registration != spec:
            raise ValueError("A selection bundle cannot mix registrations")
        registration = spec
        for relative, digest in files.items():
            if relative in dependencies and dependencies[relative] != digest:
                raise ValueError("Selections disagree about shared dependency bytes")
            dependencies[relative] = digest
        selections[pack] = deepcopy(choice["selections"][pack])
        candidates.extend(deepcopy(choice["candidate_references"]))
    value = {"schema_version": 1, "kind": BUNDLE_KIND, "task": "T83", "id": bundle_id,
        "split": evaluate.SPLIT, "source_selections": deepcopy(references),
        "preregistration_sha256": evaluate._registration_reference(registration, Path(root)),
        "preregistration_content_sha256": canonical_hash(registration),
        "selections": selections, "candidate_references": candidates,
        "selection_pool": "per-pack-bs1-r1-only", "heldout_eligible": True,
        "note": "Committed validation choices combined without reranking or opening held-out items."}
    value["selection_sha256"] = canonical_hash(value)
    return value, registration, dependencies
