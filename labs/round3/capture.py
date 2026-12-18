"""First-answer validation capture for one bounded T83 serverless candidate.

Run through an AgentBus durable job after ``labs.round3.host run`` is ready.
This command cannot load sealed or frozen test cases. Every sample has one
immutable dispatch intent. An unresolved intent blocks replay of the cell.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import json
from pathlib import Path
import re
import time

from fsi_ft.clients import make_client, TOKEN_SCOPE
from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, stamp
from labs.lab01.evaluate import SerialTokenCredential
from labs.lab04.run_cloud import resource_lock
from labs.round2 import infer
from labs.round2.scoped_eval import public_safe
from labs.round2.scoped_host import ScopedCliCredential
from labs.round3 import evaluate, train

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ("labs/round3/capture.py", "labs/round3/evaluate.py", "labs/round3/score.py",
           "labs/round3/host.py", "labs/round2/infer.py", "harness/fsi_ft/clients.py",
           "labs/round3/candidate_lineage.py")
RECOVERY_SOURCES = (*SOURCES, "labs/round3/recovery_validation.py")
RESOURCE_SOURCES = (*RECOVERY_SOURCES, "labs/round3/resource_recovery.py")
RECOVERY_PLAN_KEYS = ("original_candidate_id", "batch_size", "amendment_sha256", "recovery_contract_sha256")


def is_recovery(cid):
    """Reject ambiguous IDs before selecting a training or validation path."""
    if not isinstance(cid, str) or not re.fullmatch(r"(?:a-extract|a-code|b-extract|b-code)-e[123]-lr03(?:-bs1-r1)?", cid):
        raise ValueError("Unknown round-3 validation candidate")
    return cid.endswith("-bs1-r1")


def sources_for(cid, *, root=ROOT):
    if not is_recovery(cid):
        return SOURCES
    from . import candidate_lineage
    return RESOURCE_SOURCES if candidate_lineage.resource_candidate(cid, root=root) else RECOVERY_SOURCES


def env_file_path(name, *, root=ROOT):
    """Only this task's two explicit local environment files are supported."""
    root = Path(root).resolve()
    path = (root / name).resolve()
    if path not in {root / ".env", root / ".env.round3-secondary"}:
        raise ValueError("Choose this repository's primary or round-3 secondary environment file")
    return path


def paths(cid, *, root=ROOT):
    """The spawned capture resolves its own exact candidate namespace."""
    if is_recovery(cid):
        from . import candidate_lineage
        bound = candidate_lineage.paths(cid, root=root)
        return bound["validation_local"], bound["validation_public"]
    return root / "outputs/round3/validation" / cid, root / "evidence/round3/validation" / cid


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sample_once(record, sample_index, plan, directory, *, call, before_call):
    if type(sample_index) is not int or sample_index not in (0, 1):
        raise ValueError("Only registered sample zero or one is allowed")
    contract = {"plan_sha256": canonical_hash(plan), "record_id": record["id"],
        "source_sha256": record["source_sha256"], "binding_sha256": record["binding_sha256"],
        "sample_index": sample_index, "messages": record["messages"],
        "options": record["request_options"], "deployment": plan["identity"]["deployment"],
        "identity_sha256": canonical_hash(plan["identity"])}
    key = canonical_hash(contract)
    raw_path = directory / "responses" / (key + ".json")
    intent_path = directory / "intents" / (key + ".json")
    if raw_path.exists():
        value = read(raw_path)
        if value.get("contract") != contract or value.get("response_sha256") != canonical_hash(value["response"]):
            raise ValueError("Saved first answer differs from its contract")
        return value, raw_path
    if intent_path.exists():
        raise infer.PendingInferenceError("Unresolved first dispatch cannot be repeated")
    before_call()
    infer.write_once(intent_path, {"contract": contract, "at": stamp(), "status": "dispatch_may_have_been_sent"})
    response = call(contract)
    response.update(sample_id=key, sample_index=sample_index)
    value = {"contract": contract, "response": response, "response_sha256": canonical_hash(response)}
    infer.write_once(raw_path, value)
    return value, raw_path


def assert_resolved(directory):
    for intent in (directory / "intents").glob("*.json"):
        if not (directory / "responses" / intent.name).is_file():
            raise infer.PendingInferenceError("Unresolved intent blocks this entire validation cell")


def record_spend(cid, sample_index, plan, records, *, root=ROOT):
    """One estimate per inference cell; no reservation or allowance ledger."""
    owner_task = plan["identity"].get("execution_owner", "T83")
    if owner_task not in {"T83", "T107"}:
        raise ValueError("Unknown validation execution owner")
    marker = f"<!-- {owner_task} validation {cid} sample{sample_index} -->"
    # Planning estimate, deliberately distinct from provider token telemetry.
    rate = read(root / "evidence/lab00/prices.json")["prices"]["tuned"]
    input_estimate = sum(len(json.dumps(r["messages"], ensure_ascii=False).encode()) / 2 for r in records)
    output_estimate = len(records) * plan["options"]["max_completion_tokens"]
    estimate = (input_estimate * rate["input_per_million"] + output_estimate * rate["output_per_million"]) / 1e6
    with resource_lock("spend.lock"):
        path = root / "evidence/SPEND.md"
        raw = path.read_bytes()
        if marker.encode() not in raw:
            text = (f"\n{marker}\n- {stamp()}: {owner_task} `{cid}` validation sample {sample_index}, "
                    f"{len(records)} first requests, USD {estimate:.6f} planning estimate. "
                    "Input bytes/2; maximum output budget; hosting accounted separately. "
                    "[Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.\n")
            path.write_bytes(raw + text.encode())
    return rate, estimate


def capture(cid, *, sample_index=0, concurrency=4, root=ROOT, settings=None,
            identity_reader=None, client=None, loader=None, enable_check=enabled):
    if type(concurrency) is not int or not 1 <= concurrency <= 4:
        raise ValueError("Concurrency must be one to four")
    if type(sample_index) is not int or sample_index not in (0, 1):
        raise ValueError("Only the predeclared two samples are allowed")
    enable_check(root)
    settings = settings or Settings.load(root / ".env")
    from labs.round3 import host
    identity_reader = identity_reader or host.identity
    spec, registration_binding = train.preregistration()
    recovery = is_recovery(cid)
    if recovery:
        from . import candidate_lineage
        checked = candidate_lineage.checked_training(cid, root=root, settings=settings)
        admission, status, lineage = checked["admission"], checked["status"], checked["lineage"]
        training = candidate_lineage.paths(cid, root=root)["training"]
        if lineage["preregistration_sha256"] != registration_binding["preregistration_sha256"]:
            raise ValueError("Recovery candidate differs from the original registration")
        recovery_binding = {key: lineage[key] for key in RECOVERY_PLAN_KEYS}
        recovery_binding.update({key: lineage[key] for key in candidate_lineage.resource_keys(lineage)})
        recovery_binding["training_summary_sha256"] = hash_file(training / "summary.json")
    else:
        admission = train.checked_admission(settings, cid)
        training = root / "evidence/round3/training" / cid
        status = read(training / "status.json")
        recovery_binding = {}
    pack, epochs = admission["pack"], admission["hyperparameters"]["n_epochs"]
    if status.get("id") != admission["response"]["id"] or status.get("status") != "succeeded":
        raise ValueError("Validation requires an admitted successful training job")
    if not status.get("fine_tuned_model"):
        raise ValueError("Successful job did not identify its model")
    records = (loader or evaluate.load_validation)(pack, spec, root=root)
    if len(records) != 300:
        raise ValueError("Complete 300-case validation split required")
    for record in records:
        schema_path = f"data/schemas/round3/{pack}.{record['subtask']}.schema.json"
        if record["schema_sha256"] != admission.get("schema_hashes", {}).get(schema_path):
            raise ValueError("Validation schema differs from the admitted training schema")
    identity = identity_reader(settings, cid)
    if identity["model"]["name"] != status["fine_tuned_model"]:
        raise ValueError("Validation host is not this candidate model")
    source_paths = sources_for(cid, root=root)
    source_hashes = {name: hash_file(root / name) for name in source_paths}
    # A hash alone cannot prove the rule preceded tuned answers. Require
    # these exact bytes in HEAD before the first possible inference request.
    source_commits = {name: train.committed_bytes(root / name) for name in source_paths}
    plan = {"task": "T83", "candidate_id": cid, "pack": pack, "split": evaluate.SPLIT,
        **registration_binding, **recovery_binding, "job_id": status["id"], "model": status["fine_tuned_model"],
        "training_admission_sha256": hash_file(training / "submit.json"),
        "training_status_sha256": hash_file(training / "status.json"),
        "identity": identity, "options": spec["request_options"][pack],
        "source_hashes": source_hashes,
        "implementation_commits": source_commits,
        "records_sha256": canonical_hash([r["binding_sha256"] for r in records])}
    local, public = paths(cid, root=root)
    directory = local / ("sample" + str(sample_index))
    with infer.file_lock(local / "capture.lock"), ExitStack() as stack:
        evaluate.write_candidate(local / "plan.json", plan)
        public_safe(plan, settings)
        evaluate.write_candidate(public / "plan.json", plan)
        assert_resolved(directory)
        host_local, _ = host.paths(cid)
        host_state = read(host_local / "state.json")
        remaining = host_state["delete_by_epoch"] - host.CLEANUP_MARGIN - time.time()
        forecast = host.pacing_preflight(records, identity["rate_limits"],
            options=plan["options"], samples=2 if sample_index == 0 else 1,
            available_seconds=remaining)
        if not forecast["fits_remaining_window"]:
            raise ValueError("Registered validation samples cannot fit the remaining immutable host window")
        # A new check has a new timestamped ignored receipt; it never renews
        # the identity or the deployment's deletion deadline.
        train.save(local / ("preflight-sample" + str(sample_index) + ".json"), forecast)
        rate, estimate = record_spend(cid, sample_index, plan, records, root=root)
        if client is None:
            credential = SerialTokenCredential(ScopedCliCredential(settings), settings.tenant_id, TOKEN_SCOPE)
            credential.get_token(TOKEN_SCOPE, tenant_id=settings.tenant_id)
            client = stack.enter_context(make_client(settings, timeout=120, max_retries=0, credential=credential))
        pacer = infer.QuotaPacer(identity["rate_limits"], local / "pacing.json")

        def check():
            enable_check(root)
            if any(hash_file(root / name) != sha for name, sha in source_hashes.items()):
                raise ValueError("Pinned capture implementation changed")
            if hash_file(root / "evidence/round3/preregistration.json") != registration_binding["preregistration_sha256"]:
                raise ValueError("Registration changed during capture")
            if recovery:
                amendment = root / "evidence/round3/recovery/bs1-r1/amendment.json"
                if (hash_file(amendment) != lineage["amendment_sha256"]
                        or any(hash_file(training / name) != sha for name, sha in lineage["training_bindings"].items())):
                    raise ValueError("Recovery training or amendment lineage changed during capture")
                if candidate_lineage.resource_keys(lineage):
                    from . import resource_recovery
                    if hash_file(resource_recovery.amendment_path(pack, root=root)) != lineage["resource_amendment_sha256"]:
                        raise ValueError("Recovery resource amendment changed during capture")
            if identity_reader(settings, cid) != identity:
                raise ValueError("Deployment incarnation changed during capture")

        def one(record):
            def before():
                pacer.acquire({"messages": record["messages"], "options": plan["options"]})
                check()
            value, path = sample_once(record, sample_index, plan, directory,
                before_call=before, call=lambda contract: infer._capture(client, contract))
            print(json.dumps({"candidate_id": cid, "sample": sample_index,
                              "record_id": record["id"], "captured": True}), flush=True)
            return value, path

        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            captures = list(pool.map(one, records))
        raw, response_paths = zip(*captures, strict=True)
        responses = [v["response"] for v in raw]
        public_safe(raw, settings)
        refs = []
        # Publish immutable exact envelopes, preserving invented task emails.
        for value, path in captures:
            target = public / ("sample" + str(sample_index)) / "responses" / path.name
            evaluate.write_candidate(target, value)
            refs.append({"path": target.relative_to(root).as_posix(), "sha256": hash_file(target),
                         "response_sha256": value["response_sha256"]})
        complete_usage = all(type(v.get(k)) is int for v in responses for k in ("prompt_tokens", "completion_tokens"))
        actual = sum((v["prompt_tokens"] * rate["input_per_million"] +
                      v["completion_tokens"] * rate["output_per_million"]) / 1e6 for v in responses) if complete_usage else None
        receipt = {"task": "T83", "candidate_id": cid, "sample_index": sample_index,
            "plan_sha256": canonical_hash(plan), "complete": True, "n": len(responses),
            "raw_references": refs, "cost_estimate_usd": actual, "planning_estimate_usd": estimate,
            "cost_basis": "Saved service tokens and dated rates, not an invoice; null when any usage is missing"}
        evaluate.write_candidate(public / ("sample" + str(sample_index) + "-receipt.json"), receipt)
        if sample_index == 0:
            candidate = evaluate.build_candidate(pack=pack, epochs=epochs, job_id=status["id"],
                model=status["fine_tuned_model"], records=records, responses=responses,
                raw_references=refs, preregistration=spec, root=root,
                **({"candidate_id": cid} if recovery else {}),
                capture_plan_reference={"path": (public / "plan.json").relative_to(root).as_posix(),
                                        "sha256": hash_file(public / "plan.json")})
            evaluate.write_candidate(public / "candidate.json", candidate)
        return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--sample-index", type=int, choices=(0, 1), default=0)
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--env-file", default=".env")
    args = parser.parse_args()
    try:
        settings = Settings.load(env_file_path(args.env_file, root=ROOT))
        value = capture(args.candidate, sample_index=args.sample_index, concurrency=args.concurrency, settings=settings)
        print(json.dumps({k: v for k, v in value.items() if k != "raw_references"}), flush=True)
    except Exception as error:
        print(json.dumps(train.failure("validation-capture", error, args.candidate)), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
