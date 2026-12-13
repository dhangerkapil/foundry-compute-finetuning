"""Authorized single MAI run, with independent exact-job cancellation checks.

Live commands run through BuildCoordinator. T5 receipts and frozen source data are retained.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import time
import threading
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from labs.lab00.run_cloud import enabled, save, safe, stamp
from labs.lab04.run_cloud import DATA, frozen, sha, digest, live_client, resource_lock
from labs.lab04.model_config import load_model_config, validate_catalog

PUBLIC = ROOT / "evidence/lab04/t75"
LOCAL = ROOT / "outputs/lab04/t75"
RUN_KEY = "t75"
ORIGINAL_PUBLIC = PUBLIC
ORIGINAL_LOCAL = LOCAL
RETRY_RUN_KEY = "t75-retry1"
RETRY_ALLOWED_CHANGES = ["method.reinforcement.grader.pass_threshold", "training_file", "validation_file", "suffix"]
CANCEL_SECONDS = 170 * 60
ABSOLUTE_SECONDS = 180 * 60
HYPERPARAMETERS = {"batch_size": 4, "n_epochs": 1, "learning_rate_multiplier": 1.0,
                   "compute_multiplier": 1.0, "eval_interval": 1, "eval_samples": 1}
LOADED_RUNNER_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


class CachedCredential:
    """Reuse unexpired CLI access tokens in this process only; never persist them."""

    def __init__(self, credential):
        self.credential = credential
        self.tokens = {}
        self.lock = threading.Lock()

    def get_token(self, *scopes, **kwargs):
        key = (scopes, json.dumps(kwargs, sort_keys=True))
        with self.lock:
            token = self.tokens.get(key)
            if token is None or token.expires_on - time.time() < 120:
                token = self.credential.get_token(*scopes, **kwargs)
                self.tokens[key] = token
            return token


def configure_run(key):
    global PUBLIC, LOCAL, RUN_KEY
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,24}", key):
        raise ValueError("Run key must be a short lowercase directory/name component")
    RUN_KEY = key
    PUBLIC = ROOT / "evidence/lab04" / key
    LOCAL = ROOT / "outputs/lab04" / key


def suffix(spec):
    return "fsi-lab04-rft-t75a" if RUN_KEY == "t75" else f"fsi-lab04-{spec['technique']}-{RUN_KEY}"


def training_records(records, technique):
    """Change training wire roles as in the pinned MAI example, preserving content."""
    values = json.loads(json.dumps(records))
    for row in values:
        for message in row["messages"]:
            if message["role"] == "system":
                message["role"] = "developer"
    if technique == "sft":
        return [{"messages": row["messages"] + [
            {"role": "assistant", "content": row["reference_code"]}]} for row in values]
    return values


def configured_grader():
    """Add service pass/fail metadata without changing revision 1.2.0 rewards.

    The existing grader returns 0 for failure and 0.95 to 1.0 for a complete
    repair. A threshold of 0.5 separates those ranges, including either strict
    or inclusive threshold semantics. It is derived from the reward formula,
    never selected from frozen test results.
    """
    from labs.lab04.grader import python_grader
    return {**python_grader(), "pass_threshold": 0.5}


def retry_authorization(settings, spec):
    """Admit only Q34's one metadata correction, preserving the failed run."""
    if RUN_KEY != RETRY_RUN_KEY:
        raise ValueError("Q34 applies only to t75-retry1")
    authorization = read(PUBLIC / "retry-authorization.json")
    original_spec = read(ORIGINAL_LOCAL / "spec.json")
    original_job = read(ORIGINAL_LOCAL / "job.json")
    original_status = read(ORIGINAL_PUBLIC / "training-status.json")
    source_id = original_job.get("response", {}).get("id")
    required = {"question_id": "Q34", "authorized": True, "owner_task": "T75",
        "run_key": RETRY_RUN_KEY, "source_job_id": source_id,
        "source_spec_sha256": sha(ORIGINAL_LOCAL / "spec.json"),
        "pass_threshold": 0.5, "training_allowance_usd": 120,
        "allowed_changes": RETRY_ALLOWED_CHANGES}
    if (not source_id or original_job.get("status") != "recorded"
            or authorization.get("authorized") is not True
            or any(authorization.get(key) != value for key, value in required.items())
            or original_status.get("id") != source_id or original_status.get("status") != "failed"
            or original_status.get("fine_tuned_model") is not None):
        raise ValueError("Q34 authorization is missing, mismatched or not tied to the failed original job")
    grader = configured_grader()
    unconfigured = {key: value for key, value in grader.items() if key != "pass_threshold"}
    original_contract = original_job["contract"]
    original_grader = original_contract["method"]["reinforcement"]["grader"]
    original_intent = read(ORIGINAL_LOCAL / "intent.json")
    retry_intent = read(LOCAL / "intent.json")
    if (grader.get("pass_threshold") != 0.5 or "pass_threshold" in original_grader
            or original_grader != unconfigured or digest(original_grader) != original_spec["grader_sha256"]
            or original_spec["context_sha256"] != context(settings)
            or spec != {**original_spec, "grader_sha256": digest(grader)}):
        raise ValueError("Q34 permits only pass_threshold metadata, not a changed model, data, source, recipe or bound")
    if (retry_intent.get("generation") == original_intent.get("generation")
            or not retry_intent.get("generation")
            or retry_intent["started"] <= original_intent["started"]
            or retry_intent["spec_sha256"] != sha(LOCAL / "spec.json")
            or original_intent["spec_sha256"] != sha(ORIGINAL_LOCAL / "spec.json")):
        raise ValueError("Q34 requires a fresh generation bound to the corrected specification")
    return {"authorization": authorization, "source_job_id": source_id,
            "source_contract": original_contract, "source_spec": original_spec}


def record_retry_payload_diff(settings, spec, training_file, validation_file, grader, hyperparameters):
    """Compare the exact outgoing contract before the one paid job-create call."""
    from fsi_ft import jobs
    authority = retry_authorization(settings, spec)
    original = authority["source_contract"]
    incoming = {"api_version": jobs.API_VERSION,
        "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest(),
        "extra_body": {"trainingType": "developerTier"}, "model": spec["training_model"],
        "suffix": suffix(spec), "training_file": training_file, "validation_file": validation_file,
        "method": {"type": "reinforcement", "reinforcement": {
            "grader": grader, "hyperparameters": hyperparameters}}}
    original_ids = {original["training_file"], original["validation_file"]}
    if (not training_file or not validation_file or training_file == validation_file
            or {training_file, validation_file} & original_ids
            or incoming["suffix"] == original["suffix"]):
        raise ValueError("Q34 requires distinct fresh uploads and a fresh run suffix")
    expected = json.loads(json.dumps(original))
    expected["method"]["reinforcement"]["grader"]["pass_threshold"] = 0.5
    expected.update(training_file=training_file, validation_file=validation_file, suffix=suffix(spec))
    if incoming != expected:
        raise ValueError("Outgoing retry contract changes more than Q34 authorized")
    changes = {"method.reinforcement.grader.pass_threshold": {"before": None, "after": 0.5},
        **{key: {"before": original[key], "after": incoming[key]}
           for key in ("training_file", "validation_file", "suffix")}}
    receipt("retry-payload-diff.json", {"at": stamp(), "question_id": "Q34", "run_key": RUN_KEY,
        "source_job_id": authority["source_job_id"], "authorized_changes_only": True, "changes": changes,
        "authorization_sha256": sha(PUBLIC / "retry-authorization.json"),
        "source_spec_sha256": sha(ORIGINAL_LOCAL / "spec.json"), "retry_spec_sha256": sha(LOCAL / "spec.json"),
        "source_contract_sha256": digest(original), "retry_contract_sha256": digest(incoming),
        "outgoing_contract": incoming,
        "note": "Only threshold metadata plus fresh upload IDs and suffix differ. Source rewards, corpus, hyperparameters and bounds are unchanged."}, settings)
    return incoming


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def receipt(name, value, settings):
    # Service asset identifiers can contain scopes outside the configured account.
    value = safe(value, settings)
    text = json.dumps(value, ensure_ascii=False, default=str)
    for pattern in (r"(?i)(/subscriptions/)[^/\s\"?]+", r"(?i)(/resourceGroups/)[^/\s\"?]+",
                    r"(?i)(/accounts/)[^/\s\"?]+", r"(?i)(/projects/)[^/\s\"?]+"):
        text = re.sub(pattern, r"\1[REDACTED]", text)
    save(PUBLIC / name, json.loads(text))


def register(kind, settings, delete_by=None):
    from fsi_ft.cleanup import record_resource
    def callback(value):
        deadline = delete_by
        if deadline is None:
            deadline = (datetime.fromtimestamp(value["created_at"] + ABSOLUTE_SECONDS, UTC).isoformat()
                        if kind == "job" and value.get("created_at") else
                        (datetime.now(UTC) + timedelta(hours=4)).isoformat())
        with resource_lock():
            record_resource(value["id"], kind, owner_task="T75", delete_by=deadline)
    return callback


def context(settings):
    return hashlib.sha256(json.dumps({"account": settings.account_resource_id,
        "project": settings.project_endpoint, "tenant": settings.tenant_id}, sort_keys=True).encode()).hexdigest()


def prepare(settings):
    config = load_model_config()
    if config.training_tier != "Developer":
        raise ValueError("T75 is authorized for Developer training; use a separately reviewed run for another tier")
    manifest = frozen()
    if manifest["version"] != "1.2.0" or manifest["counts"] != {"train": 40, "validation": 10, "test": 20}:
        raise ValueError("T75 requires the exact revision 1.2.0 40/10/20 corpus")
    prepared = {}
    for split in ("train", "validation"):
        rows = [json.loads(line) for line in (DATA / (split + ".jsonl")).read_text(encoding="utf-8").splitlines()]
        prepared[split + ".jsonl"] = ("\n".join(json.dumps(row, ensure_ascii=False)
            for row in training_records(rows, config.technique)) + "\n").encode("utf-8")
    spec = {"task": "T75", "model": config.to_dict(), "training_model": config.training_model,
            "technique": config.technique, "context_sha256": context(settings),
            "data_sha256": manifest["sha256"], "counts": manifest["counts"],
            "prepared_sha256": {name: hashlib.sha256(content).hexdigest() for name, content in prepared.items()},
            "training_transform": "system role becomes developer in training and validation only; content and grader metadata unchanged",
            "transform_source": "https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair/data/preserved/code-repair-rft-training.jsonl",
            "grader_sha256": digest(configured_grader()), "grader_source_sha256": sha(ROOT / "labs/lab04/grader.py"),
            "hyperparameters": HYPERPARAMETERS if config.technique == "rft" else
                {k: HYPERPARAMETERS[k] for k in ("batch_size", "n_epochs", "learning_rate_multiplier")},
            "cancel_after_seconds": CANCEL_SECONDS, "absolute_cap_seconds": ABSOLUTE_SECONDS,
            "training_allowance_usd": 120, "developer_usd_per_job_hour": 40,
            "baseline": "No deployed base score. Compare first/final service validation telemetry only."}
    destination = LOCAL / "spec.json"
    if destination.exists() and read(destination) != spec:
        raise ValueError("Existing T75 run has a different immutable contract; do not overwrite it")
    save(destination, spec)
    if not (LOCAL / "intent.json").exists():
        save(LOCAL / "intent.json", {"generation": uuid.uuid4().hex, "started": time.time(),
            "admit_before": time.time() + 45 * 60, "spec_sha256": sha(destination)})
    intent = read(LOCAL / "intent.json")
    if intent["spec_sha256"] != sha(destination):
        raise ValueError("Run generation does not match immutable specification")
    receipt("intent.json", intent, settings)
    for split in ("train", "validation"):
        target = LOCAL / (split + ".jsonl")
        content = prepared[split + ".jsonl"]
        if target.exists() and target.read_bytes() != content:
            raise ValueError("Prepared training input changed")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    receipt("preparation.json", {"at": stamp(), **spec,
        "prepared_sha256": {name: sha(LOCAL / name) for name in ("train.jsonl", "validation.jsonl")}}, settings)
    return spec


def arm(settings, credential, method, path, body=None):
    import httpx
    token = credential.get_token("https://management.azure.com/.default").token
    url = "https://management.azure.com" + settings.account_resource_id + path
    response = httpx.request(method, url, params={"api-version": settings.arm_api_version},
        json=body, headers={"Authorization": "Bearer " + token}, timeout=45)
    try:
        data = response.json()
    except ValueError:
        data = {"text": response.text}
    return {"at": stamp(), "method": method, "path": path,
            "status_code": response.status_code, "request": body, "response": data}


def preflight(settings, credential):
    config = load_model_config()
    response = arm(settings, credential, "GET", "/models")
    if response["status_code"] != 200 or response["response"].get("nextLink"):
        receipt("catalog-error.json", response, settings)
        raise RuntimeError("Catalog unavailable or paginated; inspect before submission")
    rows = response["response"].get("value", [])
    selected = [row for row in rows if "MAI-Code" in row.get("model", row).get("name", "")]
    response["response"]["value"] = selected
    receipt("catalog.json", response, settings)
    assessment = validate_catalog(config, selected)
    receipt("catalog-assessment.json", assessment, settings)
    return assessment


def validate_remote(job, contract):
    expected = {"model": contract["model"], "training_file": contract["training_file"],
                "validation_file": contract["validation_file"], "suffix": contract["suffix"]}
    if any(job.get(k) != v for k, v in expected.items()):
        raise ValueError("Remote job identity differs from immutable submission contract")
    method = job.get("method") or {}
    if method.get("type") != contract["method"]["type"]:
        raise ValueError("Remote method differs")
    if method["type"] == "reinforcement":
        grader = (method.get("reinforcement") or {}).get("grader")
        requested = contract["method"]["reinforcement"]["grader"]
        # The service adds nullable fields and normalizes name to null.
        # Executable source and runtime determine grader identity.
        if (not isinstance(grader, dict) or grader.get("type") != requested.get("type") or
                grader.get("source") != requested.get("source") or
                "image_tag" in requested and grader.get("image_tag") != requested["image_tag"]):
            raise ValueError("Remote grader differs")
    if job.get("trainingType", "").lower() != contract["extra_body"]["trainingType"].lower():
        raise ValueError("Remote training tier differs")
    created = job.get("created_at")
    if type(created) not in (int, float) or not math.isfinite(created) or created <= 0:
        raise ValueError("Remote job has no creation timestamp")


def validate_contract(settings, spec, journal):
    """Bind local journal to this generation and original uploaded input receipts."""
    if spec["context_sha256"] != context(settings):
        raise ValueError("Run belongs to another environment")
    intent = read(LOCAL / "intent.json")
    if intent["spec_sha256"] != sha(LOCAL / "spec.json"):
        raise ValueError("Run generation changed")
    submitted = datetime.fromisoformat(journal["created_at"]).timestamp()
    if not intent["started"] - 5 <= submitted <= intent["admit_before"]:
        raise ValueError("Submission is outside this generation's admission window")
    contract = journal["contract"]
    expected = {"model": spec["training_model"], "suffix": suffix(spec),
                "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest(),
                "extra_body": {"trainingType": "developerTier"}}
    for key, filename in (("training_file", "training.json"), ("validation_file", "validation.json")):
        upload = read(LOCAL / filename)
        split = "train.jsonl" if key == "training_file" else "validation.jsonl"
        if (sha(LOCAL / split) != spec["prepared_sha256"][split] or
                upload.get("status") != "recorded" or upload["contract"].get("sha256") != spec["prepared_sha256"][split] or
                upload["contract"].get("endpoint_sha256") != expected["endpoint_sha256"]):
            raise ValueError("Input upload is not bound to this run")
        expected[key] = upload["response"]["id"]
    if any(contract.get(k) != value for k, value in expected.items()):
        raise ValueError("Submission journal is not bound to the run specification")
    method = contract["method"]
    method_name = "reinforcement" if spec["technique"] == "rft" else "supervised"
    if method.get("type") != method_name:
        raise ValueError("Journal technique changed")
    part = method[method_name]
    if spec["technique"] == "rft" and digest(part.get("grader")) != spec["grader_sha256"]:
        raise ValueError("Journal grader changed")
    expected_hp = {**spec["hyperparameters"]}
    interval = part.get("hyperparameters", {}).get("eval_interval", 1)
    if interval != 1:
        rejection = read(PUBLIC / "eval-interval-rejection.json")
        if rejection.get("minimum") != interval:
            raise ValueError("Unapproved evaluation interval")
        expected_hp["eval_interval"] = interval
    if part.get("hyperparameters") != expected_hp:
        raise ValueError("Journal hyperparameters changed")
    return intent


def verify_readiness():
    for source in ("watch", "scheduled"):
        proof = read(LOCAL / ("guard-" + source + ".json"))
        maximum_age = 75 if source == "watch" else 360
        if (proof.get("spec_sha256") != sha(LOCAL / "spec.json") or
                not 0 <= time.time() - proof["heartbeat"] < maximum_age):
            raise ValueError("Independent guard readiness is stale: " + source)


def exact_job(settings, client):
    from fsi_ft import jobs
    spec = read(LOCAL / "spec.json")
    if spec["context_sha256"] != context(settings):
        raise ValueError("Run belongs to another environment")
    path = LOCAL / "job.json"
    if not path.exists():
        return None
    journal = read(path)
    if journal["status"] in {"rejected", "not_sent"}:
        return None
    intent = validate_contract(settings, spec, journal)
    if journal["status"] == "recorded":
        job = jobs.get_job(settings, journal["response"]["id"], client=client)
        if job.get("id") != journal["response"]["id"] or job.get("created_at") != journal["response"]["created_at"]:
            raise ValueError("Recorded remote identity changed")
        validate_remote(job, journal["contract"])
        if not intent["started"] - 60 <= job["created_at"] <= intent["admit_before"] + 60:
            raise ValueError("Remote creation is outside the owned generation")
        return job
    # A lost POST response must never cause a second paid submission.
    since = datetime.fromisoformat(journal["created_at"]).timestamp()
    matches = []
    for job in jobs._all_pages(client.fine_tuning.jobs.list(limit=100)):
        created = job.get("created_at")
        if type(created) not in (int, float) or not math.isfinite(created) or created < since - 60:
            continue
        try:
            validate_remote(job, journal["contract"])
        except ValueError:
            continue
        if job["created_at"] <= intent["admit_before"] + 60:
            matches.append(job)
    if len(matches) != 1:
        raise RuntimeError(f"Unknown POST outcome: {len(matches)} exact matching jobs; no replay")
    save(path, {**journal, "status": "recorded", "response": matches[0], "reconciled_at": stamp()})
    receipt("submission-reconciled.json", matches[0], settings)
    return matches[0]


def terminal_evidence_published(settings, spec_sha256, job):
    """Preserve a normal completion or the exact archived J648 recovery."""
    from fsi_ft import jobs
    if job["status"] not in jobs.TERMINAL_STATES:
        return False
    identity = {"run_key": RUN_KEY, "context_sha256": context(settings),
                "spec_sha256": spec_sha256}
    completion_path = LOCAL / "completion.json"
    completion = read(completion_path) if completion_path.exists() else {}
    if (completion.get("status") == "complete" and completion.get("identity") == identity
            and completion.get("job_id") == job["id"]
            and completion.get("created_at") == job["created_at"]):
        return True

    recovery_path = LOCAL / "recovery-completion.json"
    recovery = read(recovery_path) if recovery_path.exists() else {}
    preserved_name = "completion-attempt-J648.json"
    preserved_sha256 = "86785e27639e10cd55977dc7a281e806591638e8d99dcd7325347a0aa7ccd50b"
    preserved_path = PUBLIC / preserved_name
    if (recovery.get("status") != "complete" or recovery.get("identity") != identity
            or recovery.get("job_id") != job["id"]
            or recovery.get("preserved_completion") != preserved_name
            or recovery.get("preserved_completion_sha256") != preserved_sha256
            or not preserved_path.is_file() or sha(preserved_path) != preserved_sha256):
        return False
    # The pinned bytes bind this exception to t75-retry1's exact context,
    # specification, job and creation time, not any self-declared recovery.
    preserved = read(preserved_path)
    return (preserved.get("identity") == identity and preserved.get("job_id") == job["id"]
            and preserved.get("created_at") == job["created_at"])


def guard_once(settings, credential, *, cancel=False, source="scheduled"):
    from fsi_ft import jobs
    state = {"at": stamp(), "heartbeat": time.time(), "source": source,
             "spec_sha256": sha(LOCAL / "spec.json"), "status": "ready_no_job",
             "process_id": os.getpid(), "runner_source_sha256": LOADED_RUNNER_SOURCE_SHA256,
             "on_disk_runner_source_sha256": sha(Path(__file__))}
    if (LOCAL / "deployments.json").exists():
        from labs.lab04.finish_t75 import guard_deployments
        state["deployment_cleanup"] = guard_deployments(settings, credential)
    with live_client(settings, credential, "project", timeout=25, max_retries=0) as client:
        job = exact_job(settings, client)
        if job:
            state.update(job_id=job["id"], status=job["status"], created_at=job["created_at"],
                         cancel_at=job["created_at"] + CANCEL_SECONDS,
                         absolute_cap=job["created_at"] + ABSOLUTE_SECONDS)
            if job["status"] not in jobs.TERMINAL_STATES and (cancel or time.time() >= state["cancel_at"]):
                # Remote ownership was validated immediately before the mutation.
                result = jobs.cancel_job(settings, job["id"], client=client)
                receipt("cancel-" + str(time.time_ns()) + ".json", {"reason": "explicit cleanup" if cancel else
                    "170-minute conservative wall-clock guard; 10-minute confirmation margin",
                    "before": job, "response": result}, settings)
                job = result
                state["status"] = result["status"]
            if terminal_evidence_published(settings, state["spec_sha256"], job):
                state["terminal_evidence_preserved"] = True
            else:
                receipt("training-status.json", job, settings)
                if job["status"] in jobs.TERMINAL_STATES:
                    collect(settings, client, job)
    save(LOCAL / ("guard-" + source + ".json"), state)
    receipt("guard-" + source + ".json", state, settings)
    return state


def collect(settings, client, job):
    from fsi_ft import jobs
    receipt("training-status.json", job, settings)
    for name, operation in (("events", jobs.list_events), ("checkpoints", jobs.list_checkpoints)):
        try:
            value = operation(settings, job["id"], client=client)
            receipt("training-" + name + ".json", value, settings)
        except Exception as exc:
            receipt("training-" + name + "-error.json", {"at": stamp(), "type": type(exc).__name__,
                "status_code": getattr(exc, "status_code", None), "body": getattr(exc, "body", None)}, settings)
    for file_id in job.get("result_files") or []:
        target = PUBLIC / ("result-" + file_id + ".csv")
        if target.exists():
            continue
        data = client.files.content(file_id).read()
        target.write_bytes(data)
    created, finished = job.get("created_at"), job.get("finished_at")
    elapsed = finished - created if isinstance(created, (int, float)) and isinstance(finished, (int, float)) else None
    billing_fields = {k: v for k, v in job.items() if any(term in k.lower() for term in ("bill", "duration", "hour"))}
    receipt("accounting.json", {"at": stamp(), "job_id": job["id"], "status": job["status"],
        "training_rows": 40, "validation_rows": 10, "trained_tokens": job.get("trained_tokens"),
        "service_billing_fields": billing_fields, "billed_duration_seconds": None,
        "billed_job_hours": None, "billing_status": "UNVERIFIED; inspect returned fields and invoice",
        "creation_to_finish_seconds": elapsed, "wall_clock_hours": elapsed / 3600 if elapsed is not None else None,
        "wall_clock_upper_bound_usd": elapsed / 3600 * 40 if elapsed is not None else None,
        "usd_per_job_hour": 40, "rate_source": "pricing.json",
        "caveat": "Wall time includes queue and preprocessing. It is not billed training time."}, settings)


def submit(settings, credential, eval_interval):
    from fsi_ft import jobs
    with resource_lock("t75-submit.lock"):
        spec = prepare(settings)
        if RUN_KEY == RETRY_RUN_KEY:
            retry_authorization(settings, spec)
        elif RUN_KEY != "t75":
            baseline = read(PUBLIC / "base.json")
            rows = [json.loads(line) for line in (DATA / "test.jsonl").read_text(encoding="utf-8").splitlines()]
            expected = {"model": spec["model"]["model_id"], "version": spec["model"]["version"],
                        "dataset_sha256": spec["data_sha256"]["test.jsonl"],
                        "prompt_sha256": digest([row["messages"] for row in rows]),
                        "grader_sha256": spec["grader_source_sha256"], "options": {"max_completion_tokens": 4096}}
            if (not baseline.get("complete") or any(baseline.get(k) != v for k, v in expected.items()) or
                    [row["id"] for row in baseline.get("rows", [])] != [row["id"] for row in rows]):
                raise ValueError("A successor run requires its complete matching deployed base evaluation")
        preflight(settings, credential)
        # The monitor registration is installed independently by the operator.
        monitor = read(PUBLIC / "guard-monitor-registration.json")
        if not monitor.get("always") or monitor.get("interval_seconds") != 300 or not monitor.get("enabled"):
            raise ValueError("Independent five-minute guard monitor is not registered")
        verify_readiness()
        if eval_interval != 1:
            rejection = read(PUBLIC / "eval-interval-rejection.json")
            if rejection.get("minimum") != eval_interval:
                raise ValueError("A higher interval needs the preserved explicit service minimum")
        with live_client(settings, credential, "project", timeout=40, max_retries=0) as client:
            training = jobs.upload_file(settings, LOCAL / "train.jsonl", client=client,
                journal_path=LOCAL / "training.json", on_created=register("file", settings))
            validation = jobs.upload_file(settings, LOCAL / "validation.jsonl", client=client,
                journal_path=LOCAL / "validation.json", on_created=register("file", settings))
            hp = {**spec["hyperparameters"]}
            if spec["technique"] == "rft":
                hp["eval_interval"] = eval_interval
            request = {"at": stamp(), **spec, "hyperparameters": hp,
                       "training_file": training["id"], "validation_file": validation["id"]}
            receipt("training-request.json", request, settings)
            kwargs = dict(model=spec["training_model"], validation_file=validation["id"],
                training_type="developertier", hyperparameters=hp, suffix=suffix(spec),
                client=client, journal_path=LOCAL / "job.json", on_created=register("job", settings))
            verify_readiness()
            if time.time() > read(LOCAL / "intent.json")["admit_before"]:
                raise ValueError("Admission window expired; do not start paid work")
            grader = configured_grader() if spec["technique"] == "rft" else None
            if RUN_KEY == RETRY_RUN_KEY:
                record_retry_payload_diff(settings, spec, training["id"], validation["id"], grader, hp)
            result = (jobs.submit_rft(settings, training["id"], grader=grader, **kwargs)
                      if spec["technique"] == "rft" else jobs.submit_sft(settings, training["id"], **kwargs))
            receipt("training-submit.json", {"at": stamp(), "response": result,
                    "request_sha256": sha(PUBLIC / "training-request.json")}, settings)
            return {"id": result["id"], "status": result["status"], "created_at": result["created_at"]}


def main():
    os.chdir(ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "preflight", "submit", "guard-once", "watch", "cancel", "collect", "events"])
    parser.add_argument("--eval-interval", type=int, default=1)
    parser.add_argument("--run-key", default="t75", help="New immutable run folder after changing model config")
    args = parser.parse_args()
    configure_run(args.run_key)
    enabled()
    from fsi_ft.config import Settings
    from azure.identity import AzureCliCredential
    settings = Settings.load()
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = CachedCredential(AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=45))
    PUBLIC.mkdir(parents=True, exist_ok=True)
    try:
        if args.action == "prepare":
            value = prepare(settings)
        elif args.action == "preflight":
            value = preflight(settings, credential)
        elif args.action == "submit":
            value = submit(settings, credential, args.eval_interval)
        elif args.action == "events":
            from fsi_ft import jobs
            with live_client(settings, credential, "project", timeout=30, max_retries=0) as client:
                job = exact_job(settings, client)
                if not job:
                    raise ValueError("No recorded job")
                events = jobs.list_events(settings, job["id"], client=client)
                receipt("training-events-live.json", events, settings)
                receipt("training-status.json", job, settings)
                value = {"job_id": job["id"], "status": job["status"], "events": len(events)}
        elif args.action in {"guard-once", "cancel", "collect"}:
            value = guard_once(settings, credential, cancel=args.action == "cancel")
        else:
            from fsi_ft.jobs import TERMINAL_STATES
            while True:
                try:
                    value = guard_once(settings, credential, source="watch")
                    if value["status"] in TERMINAL_STATES:
                        break
                except Exception as exc:
                    receipt("watch-error.json", {"at": stamp(), "type": type(exc).__name__, "message": str(exc)}, settings)
                time.sleep(20)
        print(json.dumps({"ok": True, "action": args.action, "result": safe(value, settings)}), flush=True)
        return 0
    except Exception as exc:
        receipt(args.action + "-error-" + str(time.time_ns()) + ".json", {"at": stamp(),
            "type": type(exc).__name__, "status_code": getattr(exc, "status_code", None),
            "body": getattr(exc, "body", None), "message": str(exc)}, settings)
        print(json.dumps({"ok": False, "action": args.action, "error_type": type(exc).__name__}), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
