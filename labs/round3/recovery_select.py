"""Validation-only bs1-r1 selection with separate identities and raw proof.

All six original/recovery outcomes remain in the evidence. Only the complete
recovery epoch grid is ranked, using 300 first answers for every successful
candidate. Cancellations block the pack. Publication requires committed code
and terminal lineage, verifies every raw capture and uses the unchanged paired
co-primary tie rule. No cloud request or held-out reader is available here.
"""
from __future__ import annotations

from copy import deepcopy
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from statistics import fmean

from fsi_ft.evaluate import canonical_hash
from labs.round2.model_identity import training_model_matches
from . import evaluate, recovery_validation as recovery

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ("labs/round3/recovery_select.py", "labs/round3/evaluate.py",
           "labs/round3/recovery_validation.py", "labs/round2/model_identity.py",
           "labs/round3/candidate_lineage.py", "labs/round3/score.py", "harness/fsi_ft/stats.py")
IDENTITY_FIELDS = ("id", "training_file", "validation_file", "created_at", "suffix")
RESOURCE_KIND = "round3-recovery-resource-q80"
CONTINUATION_SOURCE = "labs/round3/validation_resume.py"
CONTINUATION_KEYS = ("continuation_reference", "continuation_segment_reference")
REPLAY_HOME = "outputs/T83/replay-successor-dev-112501"
REPLAY_PLAN = "outputs/T83/replay-catalog3-053744/prepared-entries.json"
REPLAY_PLAN_SHA256 = "e5c24d23c73f0a1ac3c81953e09baba954600a28ea43b93fe9267eab9785acf4"
LEGACY_HISTORICAL_IDS = {"a-code-e1-lr03-bs1-r1", "a-code-e2-lr03-bs1-r1", "a-extract-e1-lr03-bs1-r1"}
Q102_CID = "a-extract-e2-lr03-bs1-r1"
HISTORICAL_IDS = LEGACY_HISTORICAL_IDS | {Q102_CID}
Q102_CATALOG = "outputs/T107/q102-blob-catalog.json"
Q102_CATALOG_SHA256 = "5c2f2749ad4bbc80eafa941a916cea02f37103a8a1b2b510c550a33b7e3f4043"
Q102_FIRST_SCORE = "outputs/T107/a-extract-e2-first-score-receipt.json"
Q102_BASE = "evidence/round3/recovery/bs1-r1/validation/" + Q102_CID + "/continuations/a-extract-e2-cont3/"
Q102_REGISTRATION = {"path": Q102_BASE + "registration.json",
    "sha256": "fd9ccd3585bf281ddb1acba0cddf37f8862698ef597366dceb186142b302a487"}
Q102_SEGMENT = {"path": Q102_BASE + "segment-plan.json",
    "sha256": "87dd865d9d5ef61fbec30cde1876e2d48c959b997a38b722259a01aadfdf26ad"}
REPLAY_FILES = tuple(REPLAY_HOME + "/" + name for name in
    ("replay_bridge.py", "replay_boundary.py", "trusted_snapshots.json", "boundary_catalog.json")) + (REPLAY_PLAN,)


def _continuation_references(candidate):
    """A continuation is an explicit pair, never a fallback for absent proof."""
    present = {key for key in CONTINUATION_KEYS if key in candidate}
    if not present:
        return None
    if present != set(CONTINUATION_KEYS) or candidate.get("status") != "complete":
        raise ValueError("Only a complete candidate may supply both continuation references")
    registration, segment = (candidate[key] for key in CONTINUATION_KEYS)
    for reference in (registration, segment):
        if (not isinstance(reference, dict) or set(reference) != {"path", "sha256"}
                or not isinstance(reference["path"], str)
                or re.fullmatch(r"[a-f0-9]{64}", str(reference["sha256"])) is None):
            raise ValueError("Continuation references need exact paths and file hashes")
    prefix = "evidence/round3/recovery/bs1-r1/validation/" + str(candidate.get("candidate_id")) + "/continuations/"
    match = re.fullmatch(re.escape(prefix) + r"([a-z0-9][a-z0-9-]{2,38})/registration\.json", registration["path"])
    if not match or segment["path"] != prefix + match[1] + "/segment-plan.json":
        raise ValueError("Continuation references must belong to this candidate and the same operation")
    return registration, segment


def _continuation_sources(candidates, root):
    continued = [_continuation_references(candidate) for candidate in candidates]
    if not any(reference is not None for reference in continued):
        return {}
    raw = recovery._committed(root, CONTINUATION_SOURCE)
    return {CONTINUATION_SOURCE: hashlib.sha256(raw).hexdigest()}


def candidate_artifacts(candidates, references, *, root=ROOT):
    """Bind explicit parent or continuation paths to committed candidate bytes."""
    expected = {candidate["candidate_id"] for candidate in candidates}
    if not isinstance(references, dict) or set(references) != expected:
        raise ValueError("Explicit candidate artifacts must cover exactly the complete grid")
    result = {}
    for candidate in candidates:
        cid, reference = candidate["candidate_id"], references[candidate["candidate_id"]]
        continuation = _continuation_references(candidate)
        path = (str(Path(continuation[0]["path"]).parent / "candidate.json").replace("\\", "/")
                if continuation else f"evidence/round3/recovery/bs1-r1/validation/{cid}/candidate.json")
        if (not isinstance(reference, dict) or set(reference) != {"path", "sha256"}
                or reference.get("path") != path
                or re.fullmatch(r"[a-f0-9]{64}", str(reference.get("sha256"))) is None):
            raise ValueError("Candidate artifact must name its exact parent or continuation")
        raw = recovery._committed(Path(root), path)
        if (hashlib.sha256(raw).hexdigest() != reference["sha256"] or json.loads(raw) != candidate
                or candidate.get("candidate_sha256") != canonical_hash(
                    {key: value for key, value in candidate.items() if key != "candidate_sha256"})):
            raise ValueError("Explicit candidate artifact bytes or content changed")
        result[cid] = deepcopy(reference)
    return result


def _replay_bridge(root):
    """Import only the existing committed Q133 bridge, never a receipt module."""
    root = Path(root)
    sources = {name: hashlib.sha256(recovery._committed(root, name)).hexdigest() for name in REPLAY_FILES}
    path = root / REPLAY_FILES[0]
    raw = recovery._committed(root, REPLAY_FILES[0])
    name = "round3_committed_q133_replay"
    module = sys.modules.get(name)
    if module is None:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        exec(compile(raw, str(path), "exec", dont_inherit=True), module.__dict__)
        module.__source_sha256__ = hashlib.sha256(raw).hexdigest()
    if (Path(module.__file__).resolve() != path.resolve()
            or module.__source_sha256__ != sources[REPLAY_FILES[0]]
            or module.MAIN.resolve() != root.resolve()):
        raise ValueError("Cached replay module differs from its committed source")
    return module, sources


def _q102_entry(candidate, artifact, catalog, root):
    """Require the new, committed first score before admitting a Q102 replay."""
    raw = recovery._committed(root, Q102_CATALOG)
    first_raw = recovery._committed(root, Q102_FIRST_SCORE)
    if hashlib.sha256(raw).hexdigest() != Q102_CATALOG_SHA256:
        raise ValueError("Q102 first-score source catalog changed")
    snapshot = catalog.get("q102")
    expected_catalog = {"schema_version": 1, "snapshots": {"q102": {
        "source_commit": snapshot.source_commit, "sources": snapshot.sources}}} if snapshot is not None else None
    if json.loads(raw) != expected_catalog:
        raise ValueError("Q102 first-score and replay source catalogs disagree")
    first = json.loads(first_raw)
    expected = {"task": "T107", "kind": "round3-first-score-from-complete-saved-capture",
        "candidate_id": Q102_CID, "candidate_path": Q102_BASE + "candidate.json",
        "candidate_sha256": candidate["candidate_sha256"], "candidate_file_sha256": artifact["sha256"],
        "registration_reference": Q102_REGISTRATION, "segment_reference": Q102_SEGMENT,
        "source_catalog_reference": {"path": Q102_CATALOG, "sha256": Q102_CATALOG_SHA256},
        "snapshot_id": "q102", "source_commit": snapshot.source_commit, "source_hashes": snapshot.sources,
        "n": 600, "service_response_n": 600, "dispatch_closure_n": 0, "first_scoring": True,
        "byte_identical_to_prior_candidate": None, "inputs_rechecked_after_reconstruction": True,
        "project_bytecode_cache_used": False, "cloud_calls": 0, "heldout_opened": False,
        "ranking_performed": False, "selection_allowed": False}
    if (candidate["candidate_id"] != Q102_CID or artifact["path"] != expected["candidate_path"]
            or any(first.get(key) != value for key, value in expected.items())):
        raise ValueError("Q102 needs its exact complete first-score receipt")
    return {"candidate_id": Q102_CID, "snapshot_id": "q102", "mode": "q102_chain",
        "candidate_reference": deepcopy(artifact), "registration_reference": deepcopy(Q102_REGISTRATION),
        "segment_reference": deepcopy(Q102_SEGMENT)}, {
        Q102_CATALOG: hashlib.sha256(raw).hexdigest(), Q102_FIRST_SCORE: hashlib.sha256(first_raw).hexdigest()}


def _historical_manifest_paths(entry, snapshot, root, bridge):
    """Exact saved sample namespaces, including the second 300-case sample."""
    boundary = bridge.boundary_module()
    cid = entry["candidate_id"]
    parent = f"evidence/round3/recovery/bs1-r1/validation/{cid}"
    bases = [parent]
    if entry["mode"] == "q102_chain":
        bases.append(parent + "/continuations/a-extract-e2-cont1")
    if entry["mode"] in {"continuation", "q102_chain"}:
        bases.append(Path(entry["candidate_reference"]["path"]).parent.as_posix())
    public, private = set(), set()
    kinds = ("responses", "intents") if entry["mode"] in {"continuation", "q102_chain"} else ("responses",)
    for index in (0, 1):
        for kind in kinds:
            count = 0
            for base in bases:
                relative = f"{base}/sample{index}/{kind}"
                directory = boundary.plain_path(snapshot.root / relative)
                names = {path.name for path in directory.iterdir()} if directory.exists() else set()
                if any(re.fullmatch(r"[a-f0-9]{64}\.json", name) is None for name in names):
                    raise ValueError("Historical sample has an unexpected file")
                count += len(names)
                public.update(relative + "/" + name for name in names)
                if entry["mode"] in {"continuation", "q102_chain"}:
                    local = relative.replace("evidence/", "outputs/", 1)
                    local_directory = boundary.plain_path(snapshot.root / local)
                    if entry["mode"] == "q102_chain" and base != bases[-1]:
                        if local_directory.exists():
                            raise ValueError("Q102 archived origins must retain absent private sample folders")
                        continue
                    local_names = {path.name for path in local_directory.iterdir()} if local_directory.exists() else set()
                    if local_names != names:
                        raise ValueError("Historical public/private sample membership changed")
                    private.update(local + "/" + name for name in names)
            if count != 300:
                raise ValueError("Historical manifest requires all 300 cases in both samples")
    if entry["mode"] == "single_plan":
        catalog = json.loads(recovery._committed(Path(root), REPLAY_HOME + "/boundary_catalog.json"))
        boundary.BoundaryInputs(snapshot.root, main=Path(root), catalog=catalog, use_private=True)
        private = {"private-journal/" + name for name in catalog["private_journal"]["files"]}
    elif entry["mode"] == "continuation":
        for operation in boundary.LOCK_OPERATIONS:
            for filename in ("guard-intent.json", "guard-state.json"):
                relative = f"outputs/round3/measurement-hosts/{operation}/{filename}"
                path = boundary.plain_path(snapshot.root / relative)
                if path.is_file():
                    private.add(relative)
    return public, private


def _historical_public_content(entry, snapshot, proof, name, *, root, bridge):
    """Keep Q102's later public archive bound to its committed MAIN bytes."""
    main_archive = (entry.get("mode") == "q102_chain"
        and entry.get("candidate_id") == Q102_CID and snapshot.identifier == "q102"
        and re.fullmatch(re.escape(Q102_BASE)
            + r"sample[01]/(?:intents|responses)/[a-f0-9]{64}\.json", name) is not None)
    if main_archive:
        return recovery._committed(root, name), True
    return bridge.git_read(snapshot.root, "show", proof["snapshot_head"] + ":" + name), False


def replay_context(candidates, references, *, root=ROOT, receipts=None, execute=False):
    """Fresh replay for selection; exact byte/dependency checks for admission.

    Stored receipt dictionaries can bind admission metadata only. They never
    bypass fresh process-local reconstruction when the selector ranks a grid.
    """
    root = Path(root)
    artifacts = candidate_artifacts(candidates, references, root=root)
    historic = {candidate["candidate_id"] for candidate in candidates} & HISTORICAL_IDS
    context = {"fresh": {}, "source_sha256": {}, "files": {}, "metadata": {
        "candidate_artifacts": artifacts, "historical_replays": {},
        "historical_source_sha256": {}, "historical_input_sha256": {},
        "execution_owner": "T107", "validation_serving_deviation": {
            "historical_tier": "GlobalStandard", "t107_preferred_tier": "DeveloperTier",
            "actual_sku_evidence": "Each original and continuation capture plan binds its actual identity.sku.",
            "note": "T107 uses DeveloperTier where offered. Mixing retained GlobalStandard samples with new captures is a serving deviation; the frozen scores and ranking rules are unchanged."}}}
    if not historic:
        if receipts not in (None, {}):
            raise ValueError("Unexpected historical replay receipts")
        return context
    bridge, sources = _replay_bridge(root)
    raw = recovery._committed(root, REPLAY_PLAN)
    if hashlib.sha256(raw).hexdigest() != REPLAY_PLAN_SHA256:
        raise ValueError("Historical replay entries differ from their frozen plan")
    entries = json.loads(raw).get("entries", [])
    if len(entries) != 3 or {entry.get("candidate_id") for entry in entries} != LEGACY_HISTORICAL_IDS:
        raise ValueError("Historical replay plan must retain its exact three entries")
    entries = {entry["candidate_id"]: entry for entry in entries}
    catalog = bridge.load_catalog()
    if Q102_CID in historic:
        candidate = next(value for value in candidates if value["candidate_id"] == Q102_CID)
        entry, extra_sources = _q102_entry(candidate, artifacts[Q102_CID], catalog, root)
        entries[Q102_CID] = entry
        sources = {**sources, **extra_sources}
    if not execute and (not isinstance(receipts, dict) or set(receipts) != historic):
        raise ValueError("Historical replay receipt set differs from the explicit candidates")
    context["source_sha256"] = sources
    for candidate in candidates:
        cid = candidate["candidate_id"]
        if cid not in historic:
            continue
        entry = entries[cid]
        bridge.validate_entry(entry)
        if artifacts[cid] != entry["candidate_reference"]:
            raise ValueError("Historical candidate cannot replace its frozen replay reference")
        snapshot = catalog[entry["snapshot_id"]]
        if execute:
            # J1860 needed 1,317 seconds for an unchanged 600-record replay.
            # This bounds offline verification only, never hosting or requests.
            fresh = bridge.replay(entry, timeout=2400)
            if (not isinstance(fresh, bridge.FreshReplay) or fresh._seal is not bridge._FRESH_REPLAY
                    or fresh._candidate_digest != bridge.canonical(fresh.candidate)
                    or fresh._receipt_digest != bridge.canonical(fresh.receipt)
                    or fresh.candidate != candidate):
                raise ValueError("Selection requires unchanged fresh process-local replay proof")
            proof = fresh.receipt
            context["fresh"][cid] = fresh.candidate
        else:
            proof = receipts[cid]
        expected = {"candidate_id": cid, "candidate_reference": artifacts[cid],
            "candidate_sha256": candidate["candidate_sha256"], "snapshot_id": snapshot.identifier,
            "source_commit": snapshot.source_commit, "source_hashes": snapshot.sources,
            "mode": entry["mode"], "byte_identical": True, "n": 600,
            "inputs_rechecked_after_reconstruction": True, "project_bytecode_cache_used": False,
            "boundary_source_sha256": bridge.BOUNDARY_SOURCE_SHA256,
            "boundary_catalog_sha256": bridge.BOUNDARY_CATALOG_SHA256,
            "cloud_calls": 0, "selection_allowed": False, "published": False}
        if entry["mode"] == "q102_chain":
            expected["candidate_artifact_origin"] = "main-first-score"
        if (not isinstance(proof, dict) or any(proof.get(key) != value for key, value in expected.items())
                or re.fullmatch(r"[a-f0-9]{40}", str(proof.get("snapshot_head"))) is None
                or proof.get("dispatch_closure_n") != 0 or proof.get("service_response_n") != 600):
            raise ValueError("Historical replay receipt differs from its exact candidate/source identity")
        bridge.verify_snapshot(snapshot)
        prefix = snapshot.identifier + "/"
        for name, sha in snapshot.sources.items():
            key = prefix + name
            if (key in context["metadata"]["historical_source_sha256"]
                    and context["metadata"]["historical_source_sha256"][key] != sha):
                raise ValueError("Historical source namespaces disagree")
            context["metadata"]["historical_source_sha256"][prefix + name] = sha
            context["files"][(Path(bridge.ROOTS[snapshot.identifier]) / name).as_posix()] = sha
        inputs, journals = proof.get("input_hashes"), proof.get("ignored_journal_hashes")
        if not isinstance(inputs, dict) or not inputs or not isinstance(journals, dict) or not journals:
            raise ValueError("Historical replay must retain public and private input manifests")
        public_samples, private_files = _historical_manifest_paths(entry, snapshot, root, bridge)
        sample_inputs = {name for name in inputs if re.search(r"/sample[01]/(?:responses|intents)/", name)}
        if sample_inputs != public_samples or set(journals) != private_files:
            raise ValueError("Historical sample or private journal manifest membership changed")
        required_keys = (("registration_reference", "segment_reference") if entry["mode"] == "q102_chain"
                         else ("candidate_reference", "registration_reference", "segment_reference"))
        required = [entry[key] for key in required_keys if key in entry]
        required.extend(row["raw_reference"] for row in candidate["rows"] if row.get("raw_reference"))
        if any(inputs.get(reference["path"]) != reference["sha256"] for reference in required):
            raise ValueError("Historical replay manifest omits a candidate or raw first answer")
        boundary = bridge.boundary_module()
        for private, manifest in ((False, inputs), (True, journals)):
            for name, expected_hash in manifest.items():
                bridge.safe_relative(name)
                if re.fullmatch(r"[a-f0-9]{64}", str(expected_hash)) is None:
                    raise ValueError("Historical input manifest has an invalid hash")
                if private and name.startswith("private-journal/"):
                    base = boundary.private_journal_path(entry, snapshot.root, root)
                    path = base / name.removeprefix("private-journal/")
                else:
                    if not name.startswith(("outputs/",) if private else ("evidence/", "data/")):
                        raise ValueError("Historical input manifest contains an unexpected namespace")
                    path = snapshot.root / name
                if private and re.fullmatch(
                        r"outputs/round3/recovery/bs1-r1/validation/[ab]-(?:extract|code)-e[123]-lr03-bs1-r1/"
                        r"(?:continuations/[a-z0-9][a-z0-9-]{2,38}/)?sample[01]/(?:responses|intents)/[a-f0-9]{64}\.json", name):
                    counterpart = name.replace("outputs/", "evidence/", 1)
                    if inputs.get(counterpart) != expected_hash:
                        raise ValueError("Historical private journal differs from its exact public archive")
                path = boundary.plain_path(path)
                if not path.is_relative_to(root.resolve()):
                    raise ValueError("Historical input escaped this repository")
                if (path.name.lower().startswith(".env")
                        or any(part.lower() in {".azure", ".azure-build"} for part in path.parts)):
                    raise ValueError("Historical input cannot read credentials")
                content = path.read_bytes()
                if hashlib.sha256(content).hexdigest() != expected_hash:
                    raise ValueError("Historical replay dependency bytes changed")
                if not private:
                    archived, main_archive = _historical_public_content(
                        entry, snapshot, proof, name, root=root, bridge=bridge)
                    if archived != content:
                        raise ValueError("Historical replay input differs from its recorded commit")
                    if main_archive:
                        if name in context["files"] and context["files"][name] != expected_hash:
                            raise ValueError("Historical MAIN archive dependencies disagree")
                        context["files"][name] = expected_hash
                key = prefix + name
                if (key in context["metadata"]["historical_input_sha256"]
                        and context["metadata"]["historical_input_sha256"][key] != expected_hash):
                    raise ValueError("Historical input namespaces disagree")
                context["metadata"]["historical_input_sha256"][key] = expected_hash
                relative = path.relative_to(root.resolve()).as_posix()
                if relative in context["files"] and context["files"][relative] != expected_hash:
                    raise ValueError("Historical snapshots disagree about a shared dependency")
                context["files"][relative] = expected_hash
        context["metadata"]["historical_replays"][cid] = deepcopy(proof)
    if any(hashlib.sha256(recovery._committed(root, name)).hexdigest() != sha for name, sha in sources.items()):
        raise ValueError("Replay implementation changed during verification")
    for relative, expected_hash in context["files"].items():
        if hashlib.sha256(bridge.boundary_module().plain_path(root / relative).read_bytes()).hexdigest() != expected_hash:
            raise ValueError("Historical dependency changed before verification completed")
    return context


def _adapter(contract):
    if contract.get("kind") == RESOURCE_KIND:
        from . import resource_recovery
        resource_recovery.validate_contract(contract)
        return resource_recovery
    recovery._contract(contract)
    return recovery


def _original(admission, terminal, contract, epoch):
    cid = f"{contract['pack']}-e{epoch}-lr03"
    _adapter(contract).validate_original_schemas(admission, contract)
    expected = {"candidate_id": cid, "model": "gpt-oss-20b", "training_type": "global",
                "hyperparameters": {"n_epochs": epoch, "learning_rate_multiplier": .3}}
    initial = admission.get("response", {})
    if (any(admission.get(k) != v for k, v in expected.items())
            or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(initial.get("id", "")))
            or any(not re.fullmatch(r"file-[A-Za-z0-9_-]+", str(admission.get(k, "")))
                   for k in ("training_file", "validation_file"))
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", str(admission.get("suffix", "")))
            or any(initial.get(k) != admission.get(k) for k in ("training_file", "validation_file", "suffix"))
            or any(terminal.get(k) != initial.get(k) for k in IDENTITY_FIELDS)
            or not training_model_matches("gpt-oss-20b", initial.get("model"), terminal.get("model"))):
        raise ValueError("Original terminal history differs from its exact admission: " + cid)
    state = evaluate.require_completed_training(terminal, candidate_id=cid)
    observed = terminal.get("hyperparameters", {})
    if (type(observed.get("n_epochs")) is not int or observed.get("n_epochs") != epoch
            or observed.get("learning_rate_multiplier") != .3):
        raise ValueError("Original terminal epoch/LR differs from its registered request")
    nested = terminal.get("method", {}).get("supervised", {}).get("hyperparameters")
    if nested is not None and nested != observed:
        raise ValueError("Original service hyperparameter representations disagree")
    model = terminal.get("fine_tuned_model")
    expected_model = (r"gpt-oss-20b-\d+\.ft-" + re.escape(initial["id"].removeprefix("ftjob-"))
                      + "-" + re.escape(admission["suffix"]))
    if state == "succeeded" and (not isinstance(model, str) or re.fullmatch(expected_model, model) is None):
        raise ValueError("Original success requires its exact job and suffix model")
    if state == "failed" and model:
        raise ValueError("Failed original cannot supply a model")
    return {"candidate_id": cid, "job_id": initial["id"], "status": state,
            "fine_tuned_model": model, "observed_hyperparameters": deepcopy(observed),
            "terminal_content_sha256": canonical_hash(terminal), "role": "supplementary"}


def validate_terminal_pool(originals, recoveries, contract):
    """Pure metadata validation, never ranking or proof of capture completeness.

    Each mapping is keyed by exact candidate ID with admission and terminal
    objects. The loader below establishes their committed-byte provenance.
    Future ranking must additionally verify 300 raw sample-zero answers per
    successful recovery candidate against its dedicated capture contract.
    """
    adapter = _adapter(contract)
    pack = contract["pack"]
    original_ids = {f"{pack}-e{epoch}-lr03" for epoch in (1, 2, 3)}
    if set(originals) != original_ids or set(recoveries) != set(contract["candidate_ids"]):
        raise ValueError("All three originals and all three recovery outcomes are required")
    original_rows, recovery_rows, original_accounts, recovery_accounts, job_ids = [], [], set(), set(), set()
    for epoch in (1, 2, 3):
        cid = f"{pack}-e{epoch}-lr03"
        for recovery_attempt, key, entries in ((False, cid, originals), (True, cid + "-bs1-r1", recoveries)):
            admission, terminal = entries[key]["admission"], entries[key]["terminal"]
            account = admission.get("account_sha256")
            if not re.fullmatch(r"[a-f0-9]{64}", str(account)):
                raise ValueError("Every terminal history requires an account binding")
            (recovery_accounts if recovery_attempt else original_accounts).add(account)
            if recovery_attempt:
                evaluate.require_completed_training(terminal, candidate_id=key)
                row = adapter.checked_terminal(admission, terminal, contract)
                if row["attempt_id"] != key:
                    raise ValueError("Recovery mapping key differs from its admission")
                row = {**row, "batch_size": 1, "role": "recovery_validation_pool"}
                recovery_rows.append(row)
            else:
                row = _original(admission, terminal, contract, epoch)
                original_rows.append(row)
            if row["job_id"] in job_ids:
                raise ValueError("Two epoch histories name the same service job")
            job_ids.add(row["job_id"])
    if len(original_accounts) != 1 or len(recovery_accounts) != 1:
        raise ValueError("Each original and recovery epoch grid must have exactly one account")
    if contract.get("kind") == RESOURCE_KIND:
        if (original_accounts != {contract["primary_account_sha256"]}
                or recovery_accounts != {contract["target_account_sha256"]}):
            raise ValueError("Original and recovery accounts differ from the committed resource amendment")
    elif original_accounts != recovery_accounts:
        raise ValueError("Original and recovery histories belong to different accounts without a resource amendment")
    trigger = contract.get("oom_trigger")
    if pack != "a-extract":
        key = (trigger or {}).get("candidate_id")
        terminal = originals.get(key, {}).get("terminal", {})
        if (terminal.get("id") != (trigger or {}).get("job_id") or terminal.get("status") != "failed"
                or "out of memory" not in str((terminal.get("error") or {}).get("message", "")).casefold()
                or str((terminal.get("error") or {}).get("message", "")) != trigger.get("error_message")):
            raise ValueError("Conditional recovery trigger differs from the original terminal history")
    value = {"schema_version": 1, "kind": "round3-recovery-terminal-pool", "task": "T83",
             "pack": pack, "contract_sha256": contract["contract_sha256"],
             "selection_pool": "bs1-r1-only", "originals": original_rows, "recoveries": recovery_rows,
             "terminal_grid_complete": True, "capture_proof_complete": False,
             "selection_status": "not_implemented", "heldout_eligible": False,
             "note": "Terminal metadata only. No captured answers, ranking, selected model or gain claimed."}
    if contract.get("kind") == RESOURCE_KIND:
        value.update(resource_amendment_sha256=contract["resource_amendment_sha256"],
                     training_account_sha256=contract["target_account_sha256"])
    return {**value, "pool_sha256": canonical_hash(value)}


def _load_entry(root, folder, references):
    values = {}
    for name in ("intent.json", "submit.json", "status.json"):
        path = folder + "/" + name
        raw = recovery._committed(root, path)
        references[path] = hashlib.sha256(raw).hexdigest()
        values[name] = json.loads(raw)
    admission = values["submit.json"]
    if admission != {**values["intent.json"], "response": admission.get("response")}:
        raise ValueError("Committed terminal history differs from its exact operation intent")
    return {"admission": admission, "terminal": values["status.json"]}


def load_terminal_pool(pack, *, root=ROOT):
    """Read only committed metadata and the frozen Q79 contract's input hashes.

    Missing receipts and source changes stop before any pool is returned.
    This function does not call recover_grid or any admission/hosting code.
    """
    root = Path(root)
    if pack not in evaluate.PACKS:
        raise ValueError("Unknown recovery pack")
    sources = {name: hashlib.sha256(recovery._committed(root, name)).hexdigest() for name in SOURCES}
    references, originals, recoveries = {}, {}, {}
    for epoch in (1, 2, 3):
        cid = f"{pack}-e{epoch}-lr03"
        originals[cid] = _load_entry(root, "evidence/round3/training/" + cid, references)
        recovery_id = cid + "-bs1-r1"
        recoveries[recovery_id] = _load_entry(root, "evidence/round3/recovery/bs1-r1/training/" + recovery_id, references)
    trigger = None
    if pack != "a-extract":
        admitted = [entry["admission"].get("response", {}).get("created_at") for entry in recoveries.values()]
        if any(type(epoch) is not int for epoch in admitted):
            raise ValueError("Conditional recovery must retain exact service admission times")
        from . import candidate_lineage
        trigger = candidate_lineage._oom_trigger(root, pack, min(admitted))
    resource_amendments = {entry["admission"].get("resource_amendment_sha256") for entry in recoveries.values()}
    if len(resource_amendments) != 1:
        raise ValueError("One recovery grid cannot mix resource amendments")
    if resource_amendments != {None}:
        source = "labs/round3/resource_recovery.py"
        sources[source] = hashlib.sha256(recovery._committed(root, source)).hexdigest()
        from . import resource_recovery
        contract = resource_recovery.load_contract(pack, root=root, oom_trigger=trigger,
                                                   historical_sources=True)
        if resource_amendments != {contract["resource_amendment_sha256"]}:
            raise ValueError("Recovery admissions differ from the committed resource amendment")
    else:
        contract = recovery.load_contract(pack, root=root, oom_trigger=trigger)
    pool = validate_terminal_pool(originals, recoveries, contract)
    if any(hashlib.sha256(recovery._committed(root, name)).hexdigest() != sha for name, sha in sources.items()):
        raise ValueError("Terminal-pool implementation changed during validation")
    return {"pool": pool, "receipt_sha256": references, "source_sha256": sources,
            "contract": contract, "ranking_performed": False, "published": False}


def candidate_for(pack, epoch, *, root=ROOT, terminal_bundle=None, reference=None):
    """Load a captured success, or record a genuine training failure only."""
    root = Path(root)
    bundle = load_terminal_pool(pack, root=root) if terminal_bundle is None else terminal_bundle
    cid = recovery.candidate_id(pack, epoch)
    matches = [row for row in bundle["pool"]["recoveries"] if row["attempt_id"] == cid]
    if len(matches) != 1 or bundle["contract"]["pack"] != pack:
        raise ValueError("Recovery candidate is outside the checked terminal pool")
    outcome = matches[0]
    evaluate.require_completed_training(outcome, candidate_id=cid)
    folder = root / "evidence/round3/recovery/bs1-r1/validation" / cid
    target = folder / "candidate.json"
    if reference is not None:
        pattern = (re.escape(folder.relative_to(root).as_posix())
                   + r"/(?:continuations/[a-z0-9][a-z0-9-]{2,38}/)?candidate\.json")
        if (not isinstance(reference, dict) or set(reference) != {"path", "sha256"}
                or re.fullmatch(pattern, str(reference.get("path"))) is None
                or re.fullmatch(r"[a-f0-9]{64}", str(reference.get("sha256"))) is None):
            raise ValueError("Use an exact candidate artifact reference")
        target = root / reference["path"]
    if outcome["status"] == "succeeded":
        if not target.is_file():
            raise ValueError("Successful recovery has incomplete validation: " + cid)
        value = json.loads(target.read_bytes())
        if value.get("status") != "complete" or value.get("candidate_id") != cid:
            raise ValueError("Successful recovery cannot use a failed or relabelled candidate")
        if reference is not None:
            candidate_artifacts([value], {cid: reference}, root=root)
        return value
    if reference is not None:
        raise ValueError("Explicit artifacts cannot replace a failed training outcome")
    relative = f"evidence/round3/recovery/bs1-r1/training/{cid}/status.json"
    reference = {"path": relative, "sha256": bundle["receipt_sha256"][relative]}
    value = evaluate.build_candidate(pack=pack, epochs=epoch, candidate_id=cid,
        job_id=outcome["job_id"], model=None, records=[], responses=[], raw_references=[],
        root=root, status="failed", failure={"type": "TerminalTrainingFailure", "status": "failed"},
        failure_reference=reference)
    evaluate.write_candidate(target, value)
    return value


def select_candidates(candidates, pack, *, root=ROOT, records=None, resamples=2000, seed=42,
                      candidate_references=None):
    """Rebuild every candidate from its saved first answers before ranking."""
    root = Path(root)
    bundle = load_terminal_pool(pack, root=root)
    contract, pool = bundle["contract"], bundle["pool"]
    adapter = _adapter(contract)
    spec = evaluate.registration(root=root)
    prereg_sha = evaluate._registration_reference(spec, root)
    if (contract["original_preregistration_sha256"] != prereg_sha
            or contract["preregistration_content_sha256"] != canonical_hash(spec)
            or pool["contract_sha256"] != contract["contract_sha256"]):
        raise ValueError("Recovery terminal pool and registration differ")
    if (len(candidates) != 3 or len({c.get("candidate_id") for c in candidates}) != 3
            or {c.get("candidate_id") for c in candidates} != set(contract["candidate_ids"])):
        raise ValueError("Only the complete recovery-only epoch grid may be selected")
    context = (replay_context(candidates, candidate_references, root=root, execute=True)
               if candidate_references is not None else None)
    historic = set(context["fresh"]) if context else set()
    continuation_sources = _continuation_sources([c for c in candidates if c["candidate_id"] not in historic], root)
    records = evaluate.load_validation(pack, spec, root=root) if records is None else records
    if len(records) != 300 or len({r["id"] for r in records}) != 300:
        raise ValueError("Recovery selection needs all 300 registered validation cases")
    for record in records:
        evaluate.check_record(record, validation=True)
        if record["pack"] != pack or record["request_options"] != spec["request_options"][pack]:
            raise ValueError("Recovery selection cases differ from the registered pack/options")
    expected = {row["id"]: row for row in records}
    outcomes = {row["attempt_id"]: row for row in pool["recoveries"]}
    reports, verified, pool_candidates = [], [], []
    primary, second = ("record_exact", "field_f1") if pack.endswith("extract") else ("code_exact", "code_set_f1")
    for candidate in sorted(candidates, key=lambda c: c["epochs"]):
        cid, rows = candidate["candidate_id"], candidate.get("rows", [])
        outcome = outcomes[cid]
        evaluate.require_completed_training(outcome, candidate_id=cid)
        if (candidate.get("pack") != pack or cid != recovery.candidate_id(pack, candidate.get("epochs"))
                or candidate.get("job_id") != outcome["job_id"]
                or candidate.get("model") != outcome.get("fine_tuned_model")
                or candidate.get("batch_size") != 1 or candidate.get("selection_pool") != "bs1-r1-only"
                or candidate.get("amendment_sha256") != contract["amendment_sha256"]
                or candidate.get("recovery_contract_sha256") != contract["contract_sha256"]
                or candidate.get("status") != ("complete" if outcome["status"] == "succeeded" else "failed")):
            raise ValueError("Recovery validation differs from its exact terminal model/recipe")
        if contract.get("kind") == RESOURCE_KIND and (
                candidate.get("resource_amendment_sha256") != contract["resource_amendment_sha256"]
                or candidate.get("training_account_sha256") != contract["target_account_sha256"]
                or candidate.get("training_endpoint_sha256") != contract["target_endpoint_sha256"]
                or candidate.get("training_endpoint_identity_sha256") != contract["target_serving_endpoint_sha256"]):
            raise ValueError("Recovery validation differs from its authorized training resource")
        if candidate["status"] == "complete":
            if (len(rows) != 300 or len({r["id"] for r in rows}) != 300
                    or {r["id"] for r in rows} != set(expected)
                    or any(r.get("binding_sha256") != expected[r["id"]]["binding_sha256"] for r in rows)):
                raise ValueError("Recovery candidate lacks the complete registered first-answer set")
            ordered_records = [expected[r["id"]] for r in rows]
        else:
            if rows:
                raise ValueError("Failed recovery training cannot claim validation answers")
            ordered_records = []
        continuation = _continuation_references(candidate)
        if cid in historic:
            rebuilt = context["fresh"][cid]
        elif continuation is not None:
            from . import validation_resume
            rebuilt = validation_resume.build_candidate(*continuation, root=root)
        else:
            rebuilt = evaluate.build_candidate(pack=pack, epochs=candidate["epochs"], candidate_id=cid,
                job_id=candidate["job_id"], model=candidate["model"], records=ordered_records,
                responses=[r["response"] for r in rows], raw_references=[r["raw_reference"] for r in rows],
                preregistration=spec, root=root, status=candidate["status"], failure=candidate.get("failure"),
                capture_plan_reference=candidate.get("capture_plan_reference"), failure_reference=candidate.get("failure_reference"))
        if rebuilt != candidate:
            raise ValueError("Recovery candidate does not reproduce from bound raw first answers")
        verified.append(rebuilt)
        invalid = sum(r["invalid"] for r in rows)
        report = {key: candidate[key] for key in ("candidate_id", "epochs", "learning_rate_multiplier", "job_id", "model", "status", "failure")}
        report.update(batch_size=1, amendment_sha256=contract["amendment_sha256"], validation_n=len(rows),
            invalid_n=invalid, empty_n=sum(r["empty"] for r in rows), request_error_n=sum(r["request_error"] for r in rows),
            eligible=candidate["status"] == "complete" and invalid <= 2,
            primary=fmean(r[primary] for r in rows) if rows else None,
            second=fmean(r[second] for r in rows) if rows else None, candidate_sha256=candidate["candidate_sha256"])
        reports.append(report)
        if contract.get("kind") == RESOURCE_KIND:
            report.update(resource_amendment_sha256=contract["resource_amendment_sha256"],
                          training_account_sha256=contract["target_account_sha256"])
        pool_candidates.append({"attempt_id": cid, "contract_sha256": contract["contract_sha256"],
            "split": "round3/val", "sample_index": 0, "status": candidate["status"],
            "validation_n": len(rows), "invalid_n": invalid})
    adapter.validate_selection_pool(pool_candidates, contract)
    choice = evaluate.rank_verified_candidates(verified, reports, primary=primary, second=second,
        request_options=spec["request_options"][pack], resamples=resamples, seed=seed)
    choice.update(batch_size=1, selection_pool="bs1-r1-only", original_outcomes=pool["originals"])
    if any(hashlib.sha256(recovery._committed(root, name)).hexdigest() != sha
            for name, sha in continuation_sources.items()):
        raise ValueError("Continuation verification implementation changed during selection")
    output = {"schema_version": 1, "kind": "round3-recovery-selection", "task": "T83", "split": "round3/val",
        "preregistration_sha256": prereg_sha, "preregistration_content_sha256": canonical_hash(spec),
        "amendment_sha256": contract["amendment_sha256"], "recovery_contract_sha256": contract["contract_sha256"],
        "terminal_pool_sha256": pool["pool_sha256"], "terminal_receipts": bundle["receipt_sha256"],
        "source_sha256": {**bundle["source_sha256"], **continuation_sources,
                          **(context["source_sha256"] if context else {})},
        "data_references": {pack: evaluate._data_reference(records)},
        "selections": {pack: choice}, "candidate_references": [{"candidate_id": c["candidate_id"], "sha256": c["candidate_sha256"]} for c in verified],
        "heldout_eligible": choice["status"] == "selected",
        "heldout_requirement": "Commit this selection, calibrate applicable validation gates, then commit the separate evaluation freeze."}
    if contract.get("kind") == RESOURCE_KIND:
        output.update(resource_amendment_sha256=contract["resource_amendment_sha256"],
                      training_account_sha256=contract["target_account_sha256"],
                      training_endpoint_sha256=contract["target_endpoint_sha256"],
                      training_endpoint_identity_sha256=contract["target_serving_endpoint_sha256"])
    if context is not None:
        output.update(context["metadata"])
        # These exact references are rechecked after reconstruction/ranking.
        candidate_artifacts(candidates, candidate_references, root=root)
        if any(hashlib.sha256(recovery._committed(root, name)).hexdigest() != sha
                for name, sha in context["source_sha256"].items()):
            raise ValueError("Replay implementation changed during selection")
        if any(hashlib.sha256((root / name).read_bytes()).hexdigest() != sha
                for name, sha in context["files"].items()):
            raise ValueError("Historical dependency changed during selection")
    return {**output, "selection_sha256": canonical_hash(output)}


def publish(pack, *, root=ROOT, enable_check=None, candidate_references=None):
    """Publish immutable recovery selection after all metadata/raw checks pass."""
    from . import train
    root = Path(root)
    (train.enabled if enable_check is None else enable_check)(root)
    source_hashes = {name: hashlib.sha256(recovery._committed(root, name)).hexdigest() for name in SOURCES}
    bundle = load_terminal_pool(pack, root=root)
    source_hashes.update(bundle["source_sha256"])
    if candidate_references is not None and (not isinstance(candidate_references, dict)
            or set(candidate_references) != {recovery.candidate_id(pack, epoch) for epoch in (1, 2, 3)}):
        raise ValueError("Explicit candidate artifacts must cover exactly the complete grid")
    candidates = [candidate_for(pack, epoch, root=root, terminal_bundle=bundle,
        reference=(candidate_references[recovery.candidate_id(pack, epoch)] if candidate_references is not None else None))
        for epoch in (1, 2, 3)]
    kwargs = {"candidate_references": candidate_references} if candidate_references is not None else {}
    selection = select_candidates(candidates, pack, root=root, **kwargs)
    historic = set(selection.get("historical_replays", {}))
    source_hashes.update(_continuation_sources([c for c in candidates if c["candidate_id"] not in historic], root))
    if historic:
        source_hashes.update(_replay_bridge(root)[1])
    if Q102_CID in historic:
        source_hashes.update({name: hashlib.sha256(recovery._committed(root, name)).hexdigest()
                             for name in (Q102_CATALOG, Q102_FIRST_SCORE)})
    if selection["source_sha256"] != source_hashes:
        raise ValueError("Published selection and its implementation snapshot differ")
    if any(hashlib.sha256(recovery._committed(root, name)).hexdigest() != sha for name, sha in source_hashes.items()):
        raise ValueError("Recovery selection implementation changed during publication")
    if load_terminal_pool(pack, root=root)["pool"] != bundle["pool"]:
        raise ValueError("Recovery terminal pool changed during publication")
    target = root / "evidence/round3/recovery/bs1-r1/selection" / (pack + ".json")
    evaluate.write_candidate(target, selection)
    reference = {"path": target.relative_to(root).as_posix(), "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
    receipt = {"task": "T83", "selection_reference": reference, "source_sha256": source_hashes,
        "heldout_opened": False, "selection_pool": "bs1-r1-only", "batch_size": 1}
    evaluate.write_candidate(target.with_name(pack + "-publication.json"), receipt)
    return reference, selection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", choices=evaluate.PACKS, required=True)
    parser.add_argument("--candidate-reference", action="append", type=json.loads,
        help='Exact JSON {"candidate_id":...,"path":...,"sha256":...}; repeat for all three epochs')
    args = parser.parse_args()
    try:
        references = None
        if args.candidate_reference is not None:
            if (len(args.candidate_reference) != 3
                    or any(not isinstance(item, dict) or set(item) != {"candidate_id", "path", "sha256"}
                           for item in args.candidate_reference)
                    or len({item["candidate_id"] for item in args.candidate_reference}) != 3):
                raise ValueError("Provide three distinct exact candidate references")
            references = {item["candidate_id"]: {key: item[key] for key in ("path", "sha256")}
                          for item in args.candidate_reference}
        reference, value = publish(args.pack, candidate_references=references)
        choice = value["selections"][args.pack]
        print(json.dumps({"task": "T83", "selection_reference": reference, "status": choice["status"],
                          "candidate_id": choice["selected_candidate_id"], "batch_size": 1}))
    except Exception as error:
        print(json.dumps({"task": "T83", "action": "recovery-selection", "error_type": type(error).__name__}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
