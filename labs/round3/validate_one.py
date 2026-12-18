"""Host and capture both registered validation samples in one durable T83 job.

Run only after this candidate's successful status and summary already exist::

    python -m labs.round3.validate_one --candidate a-extract-e1-lr03

The existing host owns its lock in a thread. Each unchanged capture runs in a
spawned process, so a blocked capture executor can be stopped without skipping
the host's finally cleanup. No training wait, cell retry, or host-name reuse is
allowed. Sample zero alone remains the epoch-selection input.

The 250-minute budget includes readiness, both samples and bounded cleanup.
If cleanup cannot finish in that budget, the receipt says cleanup_unconfirmed;
it never claims deletion or starts a competing delete owner. A stopped capture
may leave unresolved first-dispatch intents, which must never be replayed.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import math
import multiprocessing
import os
from pathlib import Path
import threading
import time
import uuid

from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save
from labs.round2.scoped_eval import public_safe
from . import capture, evaluate, host, train

ROOT = Path(__file__).resolve().parents[2]
MAX_RUNTIME = 250 * 60
# Reserve owner shutdown and cleanup inside MAX_RUNTIME, including a live
# lookup already in flight. This is an allowance, not proof of absence.
CLEANUP_WAIT = 15 * 60
PROCESS_STOP_WAIT = 10
FINALIZATION_MARGIN = 30
SOURCES = (*capture.SOURCES, "labs/round3/train.py", "labs/round3/validate_one.py")
CAPACITY_100_LIMITS = [
    {"key": "request", "renewalPeriod": 60, "count": 100},
    {"key": "token", "renewalPeriod": 60, "count": 100000},
]


def sources_for(cid, *, root=ROOT):
    return (*capture.sources_for(cid, root=root), "labs/round3/train.py", "labs/round3/validate_one.py")


@contextmanager
def lock(path):
    """Fail immediately if another job is orchestrating this same candidate."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        if not handle.read(1):
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def failure(phase, error):
    # Publish source locations only, never messages, locals or formatted traces.
    frames, trace = [], error.__traceback__
    root = ROOT.resolve()
    while trace is not None:
        code = trace.tb_frame.f_code
        try:
            path = Path(code.co_filename).resolve()
            if path.is_relative_to(root) and path.is_file():
                frames.append({"file": path.relative_to(root).as_posix(),
                               "function": code.co_name, "line": trace.tb_lineno})
        except (OSError, ValueError):
            pass
        trace = trace.tb_next
    return {"phase": phase, "error_type": type(error).__name__,
            **({"frames": frames} if frames else {})}


def reference(path, root):
    return {"path": path.relative_to(root).as_posix(), "sha256": hash_file(path)}


def unchanged(root, source_hashes):
    if any(hash_file(root / name) != sha for name, sha in source_hashes.items()):
        raise ValueError("Committed validation implementation changed")


def preflight(settings, cid, root, available_seconds, *, capacity=100):
    """Offline admission and planning only. No deployment can precede this."""
    enabled(root)
    host.hosting_options(capacity=capacity)
    pack, _ = host.candidate(cid)
    source_paths = sources_for(cid, root=root)
    source_hashes = {name: hash_file(root / name) for name in source_paths}
    source_commits = {name: train.committed_bytes(root / name) for name in source_paths}
    lineage = host.checked_model(settings, cid)
    spec, registration = train.preregistration()
    if lineage["preregistration_sha256"] != registration["preregistration_sha256"]:
        raise ValueError("Successful training and registration differ")
    local_host, public_host = host.paths(cid)
    if (public_host / "intent.json").exists() or any(local_host.glob("*.json")) or host.owner_alive(cid):
        raise ValueError("A prior host lifecycle requires reconciliation, never automatic reuse")
    records = evaluate.load_validation(pack, spec, root=root)
    if capture.is_recovery(cid):
        from . import candidate_lineage
        checked = candidate_lineage.checked_training(cid, root=root, settings=settings)
        admission = checked["admission"]
        if checked["lineage"] != lineage:
            raise ValueError("Recovery validation and hosting training lineage differ")
    else:
        admission = train.checked_admission(settings, cid)
    if len(records) != 300:
        raise ValueError("Both validation samples require all 300 cases")
    for record in records:
        schema = f"data/schemas/round3/{pack}.{record['subtask']}.schema.json"
        if record["schema_sha256"] != admission.get("schema_hashes", {}).get(schema):
            raise ValueError("Validation schema differs from training admission")
    local, _ = capture.paths(cid, root=root)
    for index in (0, 1):
        capture.assert_resolved(local / f"sample{index}")
    assumed_limits = [{**row, "count": row["count"] * capacity // 100} for row in CAPACITY_100_LIMITS]
    forecast = host.pacing_preflight(records, assumed_limits,
        options=spec["request_options"][pack], samples=2,
        available_seconds=min(host.LIFETIME - host.READINESS_TIMEOUT - host.CLEANUP_MARGIN,
                              available_seconds - host.READINESS_TIMEOUT))
    if not forecast["fits_remaining_window"]:
        raise ValueError(f"Capacity-{capacity} forecast cannot fit both samples before cleanup")
    unchanged(root, source_hashes)
    return {"lineage": lineage, **registration, "source_hashes": source_hashes,
            "implementation_commits": source_commits,
            "validation_records_sha256": canonical_hash([r["binding_sha256"] for r in records]),
            f"capacity_{capacity}_forecast": {**forecast,
                "quota_assumption": assumed_limits,
                "quota_basis": "Conservative planning assumption from prior capacity-100 observations; "
                               "capture's live ARM quota preflight remains authoritative"}}


class Owner:
    def __init__(self, settings, cid, *, owner_task="T83", sku="GlobalStandard", capacity=100):
        self.options = host.hosting_options(owner_task, sku, capacity)
        self.done = threading.Event()
        self.error = None
        self.thread = threading.Thread(target=self._run, args=(settings, cid),
                                       name="t83-validation-host", daemon=True)

    def _run(self, settings, cid):
        try:
            if self.options == host.hosting_options():
                host.run(settings, cid)
            else:
                host.run(settings, cid, owner_task=self.options["execution_owner"],
                         sku=self.options["sku"]["name"], capacity=self.options["sku"]["capacity"])
        except BaseException as error:
            self.error = failure("host", error)
        finally:
            self.done.set()

    def start(self):
        self.thread.start()


def wait_ready(cid, owner, deadline):
    local, _ = host.paths(cid)
    until = min(deadline, time.monotonic() + host.READINESS_TIMEOUT + 90)
    while True:
        if owner.done.is_set():
            raise RuntimeError("Host ended before validation readiness")
        if time.monotonic() >= until:
            raise TimeoutError("Validation host readiness budget exhausted")
        path = local / "state.json"
        if path.exists() and host.read(path).get("status") == "ready" and host.owner_alive(cid):
            return
        owner.done.wait(min(1., max(0., until - time.monotonic())))


def capture_child(connection, settings, cid, index, concurrency, root, source_hashes):
    """Small pipe status only. Raw answers remain in capture's own journals."""
    try:
        unchanged(root, source_hashes)
        capture.capture(cid, sample_index=index, concurrency=concurrency, root=root, settings=settings)
        value = {"status": "returned"}
    except BaseException as error:
        value = {"status": "failed", **failure(f"sample{index}", error)}
    try:
        connection.send(value)
    except (BrokenPipeError, EOFError, OSError):
        # Parent timeout may close the pipe. Do not print an exception chain.
        pass
    finally:
        connection.close()


def run_capture(settings, cid, index, concurrency, root, source_hashes, owner, deadline):
    """Bound an unchanged capture, including its executor shutdown and pacing."""
    ctx = multiprocessing.get_context("spawn")
    receive, send = ctx.Pipe(duplex=False)
    process = ctx.Process(target=capture_child,
        args=(send, settings, cid, index, concurrency, root, source_hashes), daemon=True)
    started = False
    try:
        process.start()
        started = True
        send.close()
        while process.is_alive():
            if owner.done.is_set():
                raise RuntimeError("Hosting ended during validation capture")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Validation capture deadline reached")
            process.join(min(1., remaining))
        if process.exitcode != 0 or not receive.poll():
            raise RuntimeError("Capture exited without a successful worker receipt")
        value = receive.recv()
        if value.get("status") != "returned":
            return value
        return None
    finally:
        send.close()
        receive.close()
        if started and process.is_alive():
            process.terminate()
            process.join(PROCESS_STOP_WAIT / 2)
            if process.is_alive():
                process.kill()
                process.join(PROCESS_STOP_WAIT / 2)
        if started and not process.is_alive():
            process.close()


def sample_receipt(cid, index, binding, root):
    """A zero exit is insufficient: require the full published sample and plan."""
    if type(index) is not int or index not in (0, 1):
        raise ValueError("Only registered sample zero or one can be verified")
    unchanged(root, binding["source_hashes"])
    pack, epochs = host.candidate(cid)
    spec, registration = train.preregistration()
    records = evaluate.load_validation(pack, spec, root=root)
    if (len(records) != 300 or len({r["id"] for r in records}) != 300
            or registration["preregistration_sha256"] != binding["preregistration_sha256"]
            or canonical_hash([r["binding_sha256"] for r in records]) != binding["validation_records_sha256"]):
        raise ValueError("Validation cases or registration changed since lifecycle admission")
    _, public = capture.paths(cid, root=root)
    path = public / f"sample{index}-receipt.json"
    value = host.read(path)
    plan = host.read(public / "plan.json")
    lineage = binding["lineage"]
    if (value.get("task") != "T83" or value.get("candidate_id") != cid
            or type(value.get("sample_index")) is not int or value.get("sample_index") != index
            or value.get("complete") is not True
            or value.get("n") != 300 or len(value.get("raw_references", [])) != 300
            or value.get("plan_sha256") != canonical_hash(plan)
            or plan.get("candidate_id") != cid or plan.get("model") != lineage["model"]
            or plan.get("pack") != pack or plan.get("split") != evaluate.SPLIT
            or plan.get("options") != spec["request_options"][pack]
            or plan.get("identity", {}).get("model", {}).get("name") != lineage["model"]
            or plan.get("job_id") != lineage["job_id"]
            or plan.get("preregistration_sha256") != binding["preregistration_sha256"]
            or plan.get("records_sha256") != binding["validation_records_sha256"]
            or plan.get("source_hashes") != {name: binding["source_hashes"][name] for name in capture.sources_for(cid, root=root)}):
        raise ValueError("Capture has no complete bound 300-case sample receipt")
    if capture.is_recovery(cid):
        from . import candidate_lineage
        training = candidate_lineage.paths(cid, root=root)["training"]
        expected = {key: lineage[key] for key in capture.RECOVERY_PLAN_KEYS}
        additional = candidate_lineage.resource_keys(lineage)
        expected.update({key: lineage[key] for key in additional})
        expected.update({"training_admission_sha256": lineage["training_bindings"]["submit.json"],
                         "training_status_sha256": lineage["training_bindings"]["status.json"],
                         "training_summary_sha256": lineage["training_bindings"]["summary.json"]})
        if (any(plan.get(key) != value for key, value in expected.items())
                or hash_file(root / "evidence/round3/recovery/bs1-r1/amendment.json") != lineage["amendment_sha256"]
                or any(hash_file(training / name) != sha for name, sha in lineage["training_bindings"].items())):
            raise ValueError("Recovery capture batch, amendment or training receipts changed")
        if additional:
            from . import resource_recovery
            if hash_file(resource_recovery.amendment_path(pack, root=root)) != lineage["resource_amendment_sha256"]:
                raise ValueError("Recovery resource authorization changed during capture")
    expected_parent = (public / f"sample{index}/responses").resolve()
    seen, responses = set(), []
    for record, ref in zip(records, value["raw_references"], strict=True):
        evaluate.check_record(record, validation=True)
        if record["pack"] != pack or record["request_options"] != spec["request_options"][pack]:
            raise ValueError("Published sample cases differ from the registered pack/settings")
        raw = (root / ref["path"]).resolve()
        if raw.parent != expected_parent or raw in seen:
            raise ValueError("Published validation responses are missing, changed or duplicated")
        envelope = json.loads(evaluate._checked(root, ref["path"], ref["sha256"]))
        contract = {"plan_sha256": canonical_hash(plan), "record_id": record["id"],
            "source_sha256": record["source_sha256"], "binding_sha256": record["binding_sha256"],
            "sample_index": index, "messages": record["messages"], "options": record["request_options"],
            "deployment": plan["identity"]["deployment"], "identity_sha256": canonical_hash(plan["identity"])}
        key = canonical_hash(contract)
        response = envelope.get("response", {})
        if (envelope.get("contract") != contract or raw.name != key + ".json"
                or envelope.get("response_sha256") != canonical_hash(response)
                or ref.get("response_sha256") != canonical_hash(response)
                or type(response.get("sample_index")) is not int or response.get("sample_index") != index
                or response.get("sample_id") != key or response.get("attempts") != 1
                or response.get("sdk_max_retries") != 0):
            raise ValueError("Published answer differs from its exact first-sample case/model contract")
        # Empty output and request failures are valid preserved observations,
        # not reasons to retry. The scorer checks their first-answer shape.
        evaluate.score_response(record, response, ref)
        seen.add(raw)
        responses.append(response)
    if {p.resolve() for p in expected_parent.glob("*.json")} != seen:
        raise ValueError("Unreported validation response exists in the sample archive")
    result = {"sample_index": index, "status": "complete", "n": 300, "receipt": reference(path, root)}
    if index == 0:
        candidate = host.read(public / "candidate.json")
        rebuilt = evaluate.build_candidate(pack=pack, epochs=epochs, job_id=lineage["job_id"],
            model=lineage["model"], records=records, responses=responses,
            raw_references=value["raw_references"], preregistration=spec, root=root,
            **({"candidate_id": cid} if capture.is_recovery(cid) else {}),
            capture_plan_reference=reference(public / "plan.json", root))
        if candidate != rebuilt:
            raise ValueError("Sample zero candidate does not reproduce from its exact first answers")
        result["selection_candidate"] = reference(public / "candidate.json", root)
    return result


def finish_host(settings, cid, owner, root, deadline):
    local, public = host.paths(cid)
    result = {"status": "not_started", "confirmed_absent": False}
    if owner is None:
        return result
    # Even host/capture failures request stop. Only host.run performs deletion.
    try:
        save(local / "stop.json", {"task": "T83", "at": host.date(time.time()), "reason": "validation_job_finished"})
    finally:
        if owner.thread.ident is not None:
            owner.thread.join(max(0., min(CLEANUP_WAIT, deadline - time.monotonic())))
    result.update(status="cleanup_unconfirmed", owner_joined=not owner.thread.is_alive())
    if (public / "intent.json").exists():
        result["intent"] = reference(public / "intent.json", root)
    if (public / "state.json").exists():
        state = host.read(public / "state.json")
        result["receipt"] = reference(public / "state.json", root)
        if (result["owner_joined"] and state.get("candidate_id") == cid
                and state.get("status") in host.CLOSED and state.get("absent_at")):
            result.update(status=state["status"], confirmed_absent=True, absent_at=state["absent_at"])
    return result


def run(settings, cid, *, concurrency=4, root=ROOT, max_seconds=MAX_RUNTIME,
        owner_task="T83", sku="GlobalStandard", capacity=100):
    host.candidate(cid)
    options = host.hosting_options(owner_task, sku, capacity)
    if (type(max_seconds) not in (int, float) or not math.isfinite(max_seconds)
            or not 0 < max_seconds <= MAX_RUNTIME):
        raise ValueError("Runtime must be positive and no more than 250 minutes")
    if type(concurrency) is not int or not 1 <= concurrency <= 4:
        raise ValueError("Concurrency must be one to four")
    started, clock_started = time.time(), time.monotonic()
    deadline = clock_started + max_seconds
    work_deadline = deadline - CLEANUP_WAIT - PROCESS_STOP_WAIT - FINALIZATION_MARGIN
    attempt = uuid.uuid4().hex
    local, public = capture.paths(cid, root=root)
    receipt_path = public / "lifecycle" / (attempt + ".json")
    receipt = {"schema_version": 1, "task": "T83", "candidate_id": cid, "attempt_id": attempt,
        "started_at": host.date(started), "max_runtime_seconds": max_seconds,
        "samples": [{"sample_index": i, "status": "not_started"} for i in (0, 1)],
        "failures": [], "cleanup": {"status": "not_started", "confirmed_absent": False}}
    if options != host.hosting_options():
        receipt.update(options)
    owner, phase = None, "preflight"
    with lock(local / "lifecycle.lock"):
        try:
            binding = preflight(settings, cid, root, work_deadline - time.monotonic(), capacity=capacity)
            receipt["binding"] = binding
            if time.monotonic() >= work_deadline:
                raise TimeoutError("Preflight exhausted the validation work budget")
            phase = "host_start"
            unchanged(root, binding["source_hashes"])
            owner = Owner(settings, cid, owner_task=owner_task, sku=sku, capacity=capacity)
            owner.start()
            phase = "readiness"
            wait_ready(cid, owner, work_deadline)
            for index in (0, 1):
                phase = f"sample{index}"
                receipt["samples"][index]["status"] = "started"
                error = run_capture(settings, cid, index, concurrency, root,
                                    binding["source_hashes"], owner, work_deadline)
                if error:
                    receipt["failures"].append({"phase": phase, "error_type": error["error_type"],
                        **({"frames": error["frames"]} if "frames" in error else {})})
                    receipt["samples"][index]["status"] = "failed"
                    break
                receipt["samples"][index] = sample_receipt(cid, index, binding, root)
        except BaseException as error:
            receipt["failures"].append(failure(phase, error))
            for sample in receipt["samples"]:
                if sample["status"] == "started":
                    sample["status"] = "failed"
        finally:
            try:
                receipt["cleanup"] = finish_host(settings, cid, owner, root, deadline - FINALIZATION_MARGIN)
            except BaseException as error:
                receipt["cleanup"] = {"status": "cleanup_unconfirmed", "confirmed_absent": False}
                receipt["failures"].append(failure("cleanup", error))
            if owner is not None and owner.error:
                receipt["failures"].append(owner.error)
            receipt["status"] = ("complete" if not receipt["failures"]
                and all(s["status"] == "complete" for s in receipt["samples"])
                and receipt["cleanup"]["confirmed_absent"] else "failed")
            receipt.update(finished_at=host.date(time.time()),
                           elapsed_seconds=max(0., time.monotonic() - clock_started))
            public_safe(receipt, settings)
            evaluate.write_candidate(receipt_path, receipt)
    return {**receipt, "receipt": reference(receipt_path, root)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--env-file", default=".env")
    parser.add_argument("--owner-task", choices=("T83", "T107"), default="T83")
    parser.add_argument("--sku", choices=("GlobalStandard", "DeveloperTier"), default="GlobalStandard")
    parser.add_argument("--capacity", type=int, default=100)
    args = parser.parse_args()
    try:
        value = run(Settings.load(capture.env_file_path(args.env_file, root=ROOT)), args.candidate,
                    concurrency=args.concurrency, owner_task=args.owner_task, sku=args.sku, capacity=args.capacity)
        print(json.dumps({k: value[k] for k in ("candidate_id", "status", "receipt", "failures", "cleanup")}), flush=True)
        raise SystemExit(0 if value["status"] == "complete" else 1)
    except Exception as error:
        print(json.dumps({"status": "failed", **failure("entry", error)}), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
