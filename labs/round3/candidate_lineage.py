"""Exact original/recovery identities for the shared validation lifecycle.

Recovery admissions and their old guard stay immutable. This additive adapter
verifies the committed Q79 contract, any explicit Q80 resource amendment, and
successful batch-one artifact before a separately bounded serving lifecycle.
It reads metadata and the contract's
registered train/validation hashes only; no held-out data or cloud operation.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import subprocess

from fsi_ft import jobs
from fsi_ft.evaluate import canonical_hash
from labs.round2.model_identity import training_model_matches

ROOT = Path(__file__).resolve().parents[2]
PATTERN = re.compile(r"(a-extract|a-code|b-extract|b-code)-e([123])-lr03(-bs1-r1)?")
FROZEN_RECOVERY_SOURCES = ("labs/round3/recover_grid.py", "labs/round3/recovery_guard.py",
                           "labs/round3/recovery_validation.py")
IDENTITY = ("id", "training_file", "validation_file", "created_at", "suffix")
LINEAGE_KEYS = ("model", "job_id", "candidate_id", "original_candidate_id", "batch_size",
                "amendment_sha256", "recovery_contract_sha256", "preregistration_sha256",
                "preregistration_commit", "training_bindings")
RESOURCE_CONTRACT_KIND = "round3-recovery-resource-q80"
RESOURCE_LINEAGE_KEYS = ("resource_amendment_sha256", "training_account_sha256", "training_endpoint_sha256",
                         "training_endpoint_identity_sha256")


def resource_candidate(cid, *, root=ROOT):
    """Select source bindings only; checked_training still establishes authority."""
    if not parse(cid)["recovery"]:
        return False
    path = paths(cid, root=root)["training"] / "submit.json"
    return path.is_file() and json.loads(path.read_bytes()).get("resource_amendment_sha256") is not None


def resource_keys(lineage):
    present = set(RESOURCE_LINEAGE_KEYS) & set(lineage)
    if present and (present != set(RESOURCE_LINEAGE_KEYS)
                    or any(re.fullmatch(r"[a-f0-9]{64}", str(lineage[key])) is None for key in present)):
        raise ValueError("Resource-amended lineage needs every exact resource binding")
    return RESOURCE_LINEAGE_KEYS if present else ()


def parse(cid):
    match = PATTERN.fullmatch(str(cid))
    if match is None:
        raise ValueError("Validation needs an exact original or bs1-r1 candidate ID")
    recovery = match[3] is not None
    value = {"candidate_id": cid, "pack": match[1], "epochs": int(match[2]),
             "recovery": recovery, "original_candidate_id": str(cid).removesuffix("-bs1-r1")}
    if recovery:
        value["batch_size"] = 1
    return value


def paths(cid, *, root=ROOT):
    identity = parse(cid)
    base = Path("round3/recovery/bs1-r1") if identity["recovery"] else Path("round3")
    root = Path(root)
    return {"training": root / "evidence" / base / "training" / cid,
            "training_local": root / "outputs" / base / "training" / cid,
            "validation_public": root / "evidence" / base / "validation" / cid,
            "validation_local": root / "outputs" / base / "validation" / cid,
            "hosting_public": root / "evidence" / base / "hosting" / cid,
            "hosting_local": root / "outputs" / base / "hosting" / cid}


def _commit(root, relative):
    result = subprocess.run(["git", "log", "-1", "--format=%H", "--", relative],
                            cwd=root, capture_output=True, text=True, check=True)
    value = result.stdout.strip()
    if re.fullmatch(r"[a-f0-9]{40}", value) is None:
        raise ValueError("Committed registration has no exact implementation history")
    return value


def historical_training_source(root, relative, digest, commit):
    """Verify an admitted training source in Git, without executing it.

    This is retrospective evaluation proof, never permission to submit training
    with different working sources. Capture/scoring code has its own current
    committed-byte checks. Only the existing training-source allowlist is read.
    """
    from . import resource_recovery
    allowed = set(FROZEN_RECOVERY_SOURCES) | set(resource_recovery.ADMISSION_SOURCES)
    if (not isinstance(relative, str) or relative not in allowed
            or not isinstance(digest, str) or re.fullmatch(r"[a-f0-9]{64}", digest) is None
            or not isinstance(commit, str) or re.fullmatch(r"[a-f0-9]{40}", commit) is None):
        raise ValueError("Historical training source needs an allowlisted path and exact hashes")
    kind = subprocess.run(["git", "cat-file", "-t", commit], cwd=root,
                          capture_output=True, check=False)
    if kind.returncode or kind.stdout.strip() != b"commit":
        raise ValueError("Historical training source does not name a Git commit")
    ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"],
                              cwd=root, capture_output=True, check=False)
    if ancestor.returncode:
        raise ValueError("Historical training source commit is outside this repository history")
    result = subprocess.run(["git", "cat-file", "blob", commit + ":" + relative],
                            cwd=root, capture_output=True, check=False)
    if result.returncode or hashlib.sha256(result.stdout).hexdigest() != digest:
        raise ValueError("Historical training source bytes differ from the admitted hash")
    return result.stdout


def _read_committed(root, path, references=None, key=None):
    from . import recovery_validation
    relative = path.relative_to(root).as_posix()
    raw = recovery_validation._committed(root, relative)
    if references is not None:
        references[key] = {"path": relative, "sha256": hashlib.sha256(raw).hexdigest()}
    return json.loads(raw)


def _original(root, cid):
    """Committed original intent/admission only; original training may run."""
    identity = parse(cid)
    folder = paths(cid, root=root)["training"]
    intent = _read_committed(root, folder / "intent.json")
    admission = _read_committed(root, folder / "submit.json")
    response = admission.get("response", {})
    if (identity["recovery"] or admission != {**intent, "response": response}
            or admission.get("task") != "T83" or admission.get("candidate_id") != cid
            or admission.get("pack") != identity["pack"] or admission.get("model") != "gpt-oss-20b"
            or admission.get("training_type") != "global"
            or admission.get("hyperparameters") != {"n_epochs": identity["epochs"], "learning_rate_multiplier": .3}
            or type(admission.get("hyperparameters", {}).get("n_epochs")) is not int
            or re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(response.get("id", ""))) is None
            or any(response.get(k) != intent.get(k) for k in ("training_file", "validation_file", "suffix"))
            or re.fullmatch(r"[a-f0-9]{64}", str(admission.get("account_sha256", ""))) is None
            or not training_model_matches("gpt-oss-20b", response.get("model"), response.get("model"))):
        raise ValueError("Original admission differs from its committed candidate intent")
    return admission


def _oom_trigger(root, pack, recovery_admitted_epoch):
    if pack == "a-extract":
        return None
    eligible = []
    for epoch in (1, 2, 3):
        cid = f"{pack}-e{epoch}-lr03"
        path = paths(cid, root=root)["training"] / "status.json"
        if not path.exists():
            continue
        reference = {}
        status = _read_committed(root, path, reference, "status")
        message = str((status.get("error") or {}).get("message", ""))
        if status.get("status") != "failed" or "out of memory" not in message.casefold():
            continue
        original = _original(root, cid)
        initial = original["response"]
        if (any(status.get(k) != initial.get(k) for k in IDENTITY)
                or not training_model_matches("gpt-oss-20b", initial.get("model"), status.get("model"))
                or type(status.get("finished_at")) is not int
                or status.get("fine_tuned_model")):
            raise ValueError("Conditional recovery lacks an exact original OOM identity")
        if status["finished_at"] <= recovery_admitted_epoch:
            trigger = {"candidate_id": cid, "job_id": status["id"], "status": "failed",
                       "error_message": message, "status_sha256": reference["status"]["sha256"]}
            eligible.append((status["finished_at"], cid, trigger))
    if not eligible:
        raise ValueError("Conditional recovery needs a committed original terminal OOM before admission")
    return min(eligible, key=lambda row: (row[0], row[1]))[2]


def _summary(admission, status, summary, contract, cid):
    expected = {"task": "T83", "attempt_id": cid,
        "original_candidate_id": admission["original_candidate_id"], "job_id": status["id"],
        "status": status["status"], "model": status["model"],
        "fine_tuned_model": status.get("fine_tuned_model"),
        "requested_hyperparameters": admission["hyperparameters"],
        "observed_hyperparameters": status["hyperparameters"],
        "original_preregistration_sha256": contract["original_preregistration_sha256"],
        "amendment_sha256": contract["amendment_sha256"]}
    if any(summary.get(k) != value for k, value in expected.items()):
        raise ValueError("Recovery summary differs from its exact terminal lineage")


def _journal(root, admission, settings):
    """Live serving also binds the original one-POST journal and mapped account."""
    if settings is None:
        return
    if admission.get("account_sha256") != hashlib.sha256(settings.account_resource_id.encode()).hexdigest():
        raise ValueError("Recovery serving account differs from its training account")
    folder = paths(admission["attempt_id"], root=root)["training_local"]
    value = json.loads((folder / "job.json").read_bytes())
    expected = {"api_version": jobs.API_VERSION,
        "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest(),
        "extra_body": {"trainingType": "GlobalStandard"}, "model": "gpt-oss-20b",
        "suffix": admission["suffix"], "training_file": admission["training_file"],
        "validation_file": admission["validation_file"],
        "method": {"type": "supervised", "supervised": {"hyperparameters": admission["hyperparameters"]}}}
    if (value.get("status") != "recorded" or value.get("response") != admission["response"]
            or value.get("contract") != expected):
        raise ValueError("Recovery serving differs from its recorded training POST journal")


def checked_training(cid, *, root=ROOT, settings=None, require_success=True):
    """Return exact recovery proof without waiting for unrelated epoch jobs.

    The original path remains with host.checked_model and the existing
    evaluation contract. An explicit original ID is rejected here, preventing
    an accidental interpretation of recovery proof as the original recipe.
    Failed recovery outcomes are available only with require_success=False;
    cancellations always block. Offline selection omits settings and verifies
    committed receipts; live serving additionally verifies its local POST
    journal and mapped account. Completed-training source identity comes from
    the admitted Git commits when later training helpers have changed.
    """
    from . import evaluate, recovery_validation as recovery
    identity = parse(cid)
    if not identity["recovery"]:
        raise ValueError("Use the unchanged original training contract for an original candidate")
    root = Path(root).resolve()
    layout = paths(cid, root=root)
    folder, references = layout["training"], {}
    values = {key: _read_committed(root, folder / filename, references, key)
              for key, filename in (("intent", "intent.json"), ("admission", "submit.json"),
                                    ("status", "status.json"), ("summary", "summary.json"))}
    intent, admission, status, summary = (values[k] for k in ("intent", "admission", "status", "summary"))
    response = admission.get("response", {})
    if (admission != {**intent, "response": response} or admission.get("candidate_id") != cid
            or admission.get("attempt_id") != cid or admission.get("training_type") != "global"
            or type(response.get("created_at")) is not int):
        raise ValueError("Recovery admission differs from its committed exact intent")
    trigger = _oom_trigger(root, identity["pack"], response["created_at"])
    resource = admission.get("resource_amendment_sha256") is not None
    if resource:
        from . import resource_recovery
        adapter = resource_recovery
        contract = adapter.load_contract(identity["pack"], root=root, oom_trigger=trigger,
                                         historical_sources=True)
        source_names = adapter.ADMISSION_SOURCES
        experiment = contract["q79_contract"]
    else:
        adapter = recovery
        contract = recovery.load_contract(identity["pack"], root=root, oom_trigger=trigger)
        source_names, experiment = FROZEN_RECOVERY_SOURCES, contract
    original = _original(root, identity["original_candidate_id"])
    adapter.validate_original_schemas(original, contract)
    expected_account = contract["target_account_sha256"] if resource else original.get("account_sha256")
    if (admission.get("account_sha256") != expected_account
            or (resource and original.get("account_sha256") != contract["primary_account_sha256"])
            or admission.get("original_guard_plan_sha256") != experiment["original_guard_plan_sha256"]
            or set(admission.get("source_hashes", {})) != set(source_names)
            or set(admission.get("source_commits", {})) != set(source_names)):
        raise ValueError("Recovery account, original guard or frozen source scope differs")
    for source in source_names:
        # The metadata describes a completed training operation. A later shared
        # training-helper change must not erase that artifact's provenance.
        try:
            raw = recovery._committed(root, source)
            exact_current = (hashlib.sha256(raw).hexdigest() == admission["source_hashes"][source]
                             and _commit(root, source) == admission["source_commits"][source])
        except (ValueError, OSError, subprocess.CalledProcessError):
            exact_current = False
        if not exact_current:
            historical_training_source(root, source, admission["source_hashes"][source],
                                       admission["source_commits"][source])
    if (response.get("hyperparameters") is not None
            and response["hyperparameters"] != admission.get("hyperparameters")):
        raise ValueError("Recovery admitted hyperparameters differ from its request")
    evaluate.require_completed_training(status, candidate_id=cid)
    result = adapter.checked_terminal(admission, status, contract)
    _summary(admission, status, summary, contract, cid)
    if require_success and not result["eligible_for_validation"]:
        raise ValueError("Recovery hosting requires a successful terminal model")
    _journal(root, admission, settings)
    commit = _commit(root, recovery.REGISTRATION)
    if (original.get("preregistration_commit") != commit
            or admission.get("amendment_commit") != _commit(root, recovery.AMENDMENT)):
        raise ValueError("Recovery registration/amendment commit lineage differs")
    if resource:
        resource_path = adapter.amendment_path(identity["pack"], root=root)
        if (admission.get("resource_amendment_sha256") != contract["resource_amendment_sha256"]
                or admission.get("resource_amendment_commit") != _commit(root, resource_path.relative_to(root).as_posix())):
            raise ValueError("Recovery resource amendment commit lineage differs")
        if settings is not None and hashlib.sha256(settings.openai_endpoint.encode()).hexdigest() != contract["target_endpoint_sha256"]:
            raise ValueError("Recovery serving endpoint differs from its authorized training resource")
        if settings is not None and canonical_hash(settings.openai_endpoint) != contract["target_serving_endpoint_sha256"]:
            raise ValueError("Recovery serving endpoint identity differs from its resource amendment")
    lineage = {"model": status.get("fine_tuned_model"), "job_id": status["id"],
        "candidate_id": cid, "original_candidate_id": identity["original_candidate_id"],
        "batch_size": 1, "amendment_sha256": contract["amendment_sha256"],
        "recovery_contract_sha256": contract["contract_sha256"],
        "preregistration_sha256": contract["original_preregistration_sha256"],
        "preregistration_commit": commit,
        "training_bindings": {filename: references[key]["sha256"] for key, filename in
                              (("intent", "intent.json"), ("admission", "submit.json"),
                               ("status", "status.json"), ("summary", "summary.json"))}}
    if resource:
        lineage.update(resource_amendment_sha256=contract["resource_amendment_sha256"],
                       training_account_sha256=contract["target_account_sha256"],
                       training_endpoint_sha256=contract["target_endpoint_sha256"],
                       training_endpoint_identity_sha256=contract["target_serving_endpoint_sha256"])
    return {"identity": identity, "paths": layout, "admission": deepcopy(admission),
            "status": deepcopy(status), "summary": deepcopy(summary), "contract": contract,
            "lineage": lineage, "training_references": references}


def recheck_training(cid, previous, *, root=ROOT, settings):
    """Recheck a fully admitted host's immutable metadata before each request.

    Full committed contract/data verification happens in checked_training
    before hosting. The live host intent binds that proof and its Azure tag
    binds the intent. Here the exact receipt bytes, registration and amendment
    must still match. If a working training helper differs, its admitted Git
    blob must still verify. Dataset files need not be reread on every dispatch:
    the capture also binds the loaded case messages and its implementation.
    """
    identity = parse(cid)
    additional = resource_keys(previous)
    if (not identity["recovery"] or previous.get("candidate_id") != cid
            or previous.get("original_candidate_id") != identity["original_candidate_id"]
            or previous.get("batch_size") != 1 or type(previous.get("batch_size")) is not int
            or any(key not in previous for key in LINEAGE_KEYS)
            or set(previous.get("training_bindings", {})) != {"intent.json", "submit.json", "status.json", "summary.json"}):
        raise ValueError("Recovery hosting lineage is incomplete or names another candidate")
    root = Path(root)
    folder = paths(cid, root=root)["training"]
    for name, expected in previous["training_bindings"].items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Recovery training receipt changed during hosting")
    for relative, expected in (("evidence/round3/preregistration.json", previous["preregistration_sha256"]),
                               ("evidence/round3/recovery/bs1-r1/amendment.json", previous["amendment_sha256"])):
        if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("Recovery registration or amendment changed during hosting")
    admission = json.loads((folder / "submit.json").read_bytes())
    source_names = FROZEN_RECOVERY_SOURCES
    if additional:
        from . import resource_recovery
        source_names = resource_recovery.ADMISSION_SOURCES
        amendment = resource_recovery.amendment_path(identity["pack"], root=root)
        if (hashlib.sha256(amendment.read_bytes()).hexdigest() != previous["resource_amendment_sha256"]
                or admission.get("resource_amendment_sha256") != previous["resource_amendment_sha256"]
                or previous["training_account_sha256"] != hashlib.sha256(settings.account_resource_id.encode()).hexdigest()
                or previous["training_endpoint_sha256"] != hashlib.sha256(settings.openai_endpoint.encode()).hexdigest()
                or previous["training_endpoint_identity_sha256"] != canonical_hash(settings.openai_endpoint)):
            raise ValueError("Recovery resource amendment, account or endpoint changed during hosting")
    elif admission.get("resource_amendment_sha256") is not None:
        raise ValueError("Resource-amended recovery cannot drop its resource lineage")
    if (admission.get("account_sha256") != hashlib.sha256(settings.account_resource_id.encode()).hexdigest()
            or admission.get("response", {}).get("id") != previous["job_id"]
            or admission.get("attempt_id") != cid
            or set(admission.get("source_hashes", {})) != set(source_names)):
        raise ValueError("Recovery hosting admission or mapped account differs")
    for source, expected in admission["source_hashes"].items():
        if not (root / source).is_file() or hashlib.sha256((root / source).read_bytes()).hexdigest() != expected:
            historical_training_source(root, source, expected, admission.get("source_commits", {}).get(source))
    return {key: deepcopy(previous[key]) for key in (*LINEAGE_KEYS, *additional)}
