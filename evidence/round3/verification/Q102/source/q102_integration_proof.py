"""Full-module Q102 prepare -> committed stub intent -> bind -> segment proof.

Run after q102-source registrations and specifications are committed. The
driver makes a new detached proof-only worktree. Its worker imports the whole
module tree, commits two synthetic host intents and two generated segment plans
in that proof-only checkout, and calls the real checked binding functions.
The operational q102-source never receives an intent or segment from this test.
No test patches registration, committed-byte, source-origin or lineage checks.
Network and non-Git child processes are denied in the worker. Only deployment
identity is stubbed. The source-aware selector stays inactive.
"""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

MAIN = Path(__file__).resolve().parents[2]
SOURCE = MAIN / "outputs/T83/q102-source"
sys.path.insert(0, str(MAIN / "outputs/T83"))
from q102_prepare import CASES, enabled, offline, warm_local_platform, write_new

OBSERVED_EPOCHS = {"a-extract-e2-cont3": 1797344629.6184423,
                   "b-extract-e1-cont3": 1797344638.4645457}
SOURCE_FILES = ("labs/round3/validation_chain.py", "labs/round3/validation_chain_capture.py",
                "labs/round3/measurement_host.py")


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True, timeout=180).stdout.decode().strip()


def fixture_commit(root, files, message):
    if not root.resolve().is_relative_to((MAIN / "outputs/T83").resolve()) or not root.name.startswith("q102-proof-"):
        raise ValueError("Synthetic evidence commits are restricted to a new proof-only checkout")
    git(root, "add", "--", *files)
    git(root, "commit", "--only", "-m", message, "--", *files)
    return git(root, "rev-parse", "HEAD")


def expect_rejected(call, message):
    try:
        call()
    except ValueError:
        return
    raise AssertionError(message)


def worker(root, output, source_commit):
    root = root.resolve()
    if not root.is_relative_to((MAIN / "outputs/T83").resolve()) or not root.name.startswith("q102-proof-"):
        raise ValueError("Wrong proof checkout")
    sys.path[:0] = [str(root / "harness"), str(root)]
    warm_local_platform()
    with offline() as blocked:
        from fsi_ft.config import Settings
        from fsi_ft.evaluate import canonical_hash
        from fsi_ft import deploy
        from labs.round3 import evaluate, measurement_host as mh, validation_chain as chain, validation_chain_capture as capture, validation_resume as vr
        assert git(root, "rev-parse", "HEAD") == source_commit
        assert all(Path(module.__file__).resolve().is_relative_to(root) for module in (evaluate, mh, chain, capture, vr))
        config_path = MAIN / "outputs/T83/q102_cont3_config.json"
        config = json.loads(config_path.read_bytes())
        assert config["decision"] == "Q102" and config["automatic_retry"] is False
        assert config["root"] == "outputs/T83/q102-source" and config["group_id"] == "q102-cont3-20261214"
        assert isinstance(config["candidates"], list) and len(config["candidates"]) == 2
        assert {(row["candidate_id"], row["operation_id"], row["env_file"]) for row in config["candidates"]} == {
            (cid, operation, env_file) for cid, operation, env_file, _, _ in CASES}
        committed_launch_files = {name: hashlib.sha256((MAIN / name).read_bytes()).hexdigest() for name in (
            "outputs/T83/q102_cont3_config.json", "outputs/T83/q102_continue_once.py",
            "outputs/T83/q102_continue_group.py")}
        vr.committed_dependencies(MAIN, committed_launch_files)
        proof_source_files = {name: hashlib.sha256((MAIN / name).read_bytes()).hexdigest() for name in (
            "outputs/T83/q102_integration_proof.py", "outputs/T83/q102_prepare.py")}
        vr.committed_dependencies(MAIN, proof_source_files)
        launch_commit = git(MAIN, "rev-parse", "HEAD")
        rows = {row["operation_id"]: row for row in config["candidates"]}
        assert set(rows) == set(OBSERVED_EPOCHS)
        receipt = {"schema_version": 1, "task": "T83", "decision": "Q102",
            "kind": "full-module-offline-cont3-binding-integration-proof", "status": "running",
            "source_commit": source_commit,
            "main_launch_commit": launch_commit, "committed_launch_files": committed_launch_files,
            "proof_source_files": proof_source_files,
            "source_hashes": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in SOURCE_FILES},
            "config_reference": {"path": config_path.relative_to(MAIN).as_posix(), "sha256": hashlib.sha256(config_path.read_bytes()).hexdigest()},
            "started_at": datetime.now(UTC).isoformat(), "operations": [], "checks": [],
            "network_calls": 0, "model_requests": 0, "hosts_created": 0,
            "stubbed_boundary": "identity_reader: deployment metadata is constructed in memory; no request client exists",
            "runtime_setup": "Python platform.platform() cached under a socket fence before the Git-only process guard; permits only the platform library's local Windows version lookup, records no machine data",
            "registrations_or_byte_proofs_mocked": False,
            "old_roots_changed": False, "operational_intents_or_segments_created": False,
            "selection_allowed": False, "live_success_claimed": False}
        prepared = []
        intent_files = []
        for cid, operation, env_file, remaining, capacity in CASES:
            print(json.dumps({"phase": "prepare", "operation_id": operation}), flush=True)
            settings = Settings.load(MAIN / env_file)
            reg_path = chain.paths(cid, operation, root=root)[1] / "registration.json"
            reg_ref = vr.reference(reg_path, root)
            assert reg_ref["sha256"] == rows[operation]["registration_sha256"]
            value = chain.prepare(settings, cid, operation, root=root)
            assert value == vr.checked(reg_ref, root, committed=True)
            proof = chain.verify_registration(reg_ref, root=root, settings=settings)
            assert proof["registration"] == value
            assert value["remaining_requests"] == remaining
            assert len(value["slots"]) == 600
            assert value["request_options"] == {"reasoning_effort": "medium", "max_completion_tokens": 8192, "temperature": 1}
            assert value["maximum_lifetime_seconds"] == 64800 and value["startup_grace_seconds"] == 900
            assert value["latest_delete_by"] == "2026-12-20T19:30:00+00:00"
            spec_path = mh.paths(operation, root=root)[1] / "spec.json"
            spec_ref = vr.reference(spec_path, root)
            assert spec_ref["sha256"] == rows[operation]["spec_sha256"]
            spec = mh.load_spec(settings, spec_ref, root=root)
            assert spec["sku"]["capacity"] == capacity
            assert spec["lifetime_seconds"] == 64800 and mh.startup_grace(spec) == 900
            assert spec["workload"]["requests"] == remaining
            assert spec["latest_delete_by_epoch"] == value["latest_delete_by_epoch"]
            deadline = OBSERVED_EPOCHS[operation]
            requested = deadline - spec["lifetime_seconds"]
            mh.validation_deadline(spec, now=requested, delete_by=deadline)
            intent = {**spec, "spec_reference": spec_ref, "requested_epoch": requested,
                "guard_intent_sha256": "0" * 64, "delete_by_epoch": deadline,
                "delete_by": mh.date(deadline), "offline_fixture_only": True}
            assert datetime.fromisoformat(intent["delete_by"]).timestamp() != deadline
            state = {"created_at": mh.date(requested + 30)}
            stub_deployment = {"name": intent["name"],
                "id": deploy.account_path(settings) + "/deployments/" + intent["name"],
                "properties": {"model": deepcopy(intent["model"]), "provisioningState": "Succeeded",
                               "rateLimits": deepcopy(spec["workload"]["rate_limits"])},
                "sku": deepcopy(intent["sku"]), "systemData": {"createdAt": state["created_at"]},
                "tags": {"workshop": "fsi-ft", "owner-task": "T83", mh.TAG: canonical_hash(intent)}}
            mh.quota(intent, stub_deployment)
            identity = mh.live_identity(settings, intent, state, stub_deployment)
            vr.public_safe(intent, settings)
            intent_path = mh.paths(operation, root=root)[1] / "intent.json"
            evaluate.write_candidate(intent_path, intent)
            intent_files.append(intent_path.relative_to(root).as_posix())
            prepared.append((settings, value, proof, reg_ref, spec_ref, intent, identity))
            receipt["checks"].append({"operation_id": operation, "name": "full_prepare_and_committed_registration_spec_reconstruction", "passed": True})
        receipt["stub_intents_commit"] = fixture_commit(root, intent_files, "Offline Q102 proof only: commit two synthetic host intents")
        segment_files = []
        bound = []
        for settings, value, proof, reg_ref, spec_ref, intent, identity in prepared:
            operation = value["operation_id"]
            print(json.dumps({"phase": "bind_host", "operation_id": operation}), flush=True)
            identity_calls = []

            def stub_identity(given_settings, given_operation, *, root):
                assert given_settings == settings and given_operation == operation
                identity_calls.append(given_operation)
                return deepcopy(identity)

            segment_ref = capture.bind_host(settings, reg_ref, root=root, identity_reader=stub_identity)
            assert identity_calls == [operation]
            segment = json.loads((root / segment_ref["path"]).read_bytes())
            expected_slots = [{key: slot[key] for key in capture.SLOT_KEYS} for slot in proof["missing_slots"]]
            assert segment["slots"] == expected_slots and len(segment["slots"]) == value["remaining_requests"]
            assert segment["delete_by"] == intent["delete_by"] and segment["delete_by_epoch"] == intent["delete_by_epoch"]
            assert segment["options"] == value["request_options"]
            if value["pack"] == "b-extract":
                assert not any(slot["sample_index"] == 0 and slot["ordinal"] == 85 for slot in segment["slots"])
                assert proof["closure"]["permitted_successor_operation_id"] == "b-extract-e1-cont2"
                assert proof["closure"]["scoring_disposition"]["invalid"] == 1
                closure_row = capture.score_closure(proof["records"][85], proof["closure"], chain.CLOSURE_REFERENCE)
                assert closure_row["invalid"] == 1 and closure_row["response"] is None
                assert closure_row["service_usage"] is None and closure_row["service_latency_seconds"] is None
            segment_files.append(segment_ref["path"])
            bound.append((settings, value, reg_ref, spec_ref, intent, identity, segment_ref, segment))
            receipt["checks"].append({"operation_id": operation, "name": "full_bind_host_produces_exact_missing_only_segment", "passed": True})
        receipt["segment_plans_commit"] = fixture_commit(root, segment_files, "Offline Q102 proof only: commit two generated segment plans")
        for settings, value, reg_ref, spec_ref, intent, identity, segment_ref, segment in bound:
            operation = value["operation_id"]
            print(json.dumps({"phase": "verify_segment", "operation_id": operation}), flush=True)
            assert capture._segment(value, segment_ref, root) == segment
            for microseconds in (-1, 1):
                wrong = deepcopy(intent)
                wrong["delete_by"] = (datetime.fromisoformat(intent["delete_by"]) + timedelta(microseconds=microseconds)).isoformat()
                expect_rejected(lambda: capture._host_binding(value, reg_ref, identity, wrong, root), "Changed deadline text accepted")
            for epoch in (float("nan"), float("inf"), True, None, value["latest_delete_by_epoch"] + 1):
                wrong = deepcopy(intent)
                wrong["delete_by_epoch"] = epoch
                if type(epoch) in (int, float) and math.isfinite(epoch):
                    wrong["delete_by"] = mh.date(epoch)
                expect_rejected(lambda: capture._host_binding(value, reg_ref, identity, wrong, root), "Invalid deadline epoch accepted")
            artifact_dir = output / operation
            intent_ref = segment["host_intent_reference"]
            for name, ref in (("stub-intent.json", intent_ref), ("segment-plan.json", segment_ref)):
                artifact_dir.mkdir(parents=True, exist_ok=True)
                with (artifact_dir / name).open("xb") as file:
                    file.write((root / ref["path"]).read_bytes())
            receipt["operations"].append({"candidate_id": value["candidate_id"], "operation_id": operation,
                "registration_reference": reg_ref, "spec_reference": spec_ref,
                "stub_host_intent_reference": intent_ref, "generated_segment_reference": segment_ref,
                "remaining_requests": value["remaining_requests"], "remaining_by_sample": value["remaining_by_sample"],
                "retained_response_pairs": value["retained_response_pairs"],
                "closed_unknown_dispatches": value["closed_unknown_dispatches"],
                "capacity": value["capacity"], "startup_grace_seconds": value["startup_grace_seconds"],
                "maximum_lifetime_seconds": value["maximum_lifetime_seconds"], "absolute_horizon": value["latest_delete_by"],
                "observed_precision_regression_reproduced": True,
                "exact_owner_formatted_deadline_accepted": True,
                "committed_segment_verified": True, "bad_deadlines_rejected": 7,
                "sample_zero_ordinal85_excluded": True if value["pack"] == "b-extract" else None})
            receipt["checks"].append({"operation_id": operation, "name": "committed_segment_and_full_module_deadline_rejection_checks", "passed": True})
            vr.public_safe(receipt, settings)
        for row in config["candidates"]:
            for name in ("intent.json", "guard-intent.json", "state.json"):
                assert not (SOURCE / "evidence/round3/measurement-hosts" / row["operation_id"] / name).exists()
            assert not (SOURCE / "evidence/round3/recovery/bs1-r1/validation" / row["candidate_id"] / "continuations" / row["operation_id"] / "segment-plan.json").exists()
        assert not blocked
        receipt.update(status="passed", blocked_network_attempts=0, finished_at=datetime.now(UTC).isoformat())
        write_new(output / "proof.json", receipt)
        print(json.dumps({"status": "passed", "proof": (output / "proof.json").relative_to(MAIN).as_posix(),
                          "operations": [{k: v for k, v in row.items() if k in {"operation_id", "remaining_requests", "committed_segment_verified"}} for row in receipt["operations"]]}), flush=True)


def main():
    enabled()
    if len(sys.argv) == 5 and sys.argv[1] == "--worker":
        return worker(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4])
    if len(sys.argv) != 1:
        raise ValueError("No arguments needed for the driver")
    source_commit = git(SOURCE, "rev-parse", "HEAD")
    git(SOURCE, "diff", "--exit-code", "HEAD", "--", *SOURCE_FILES,
        "evidence/round3/verification/Q102-decision.json")
    token = uuid.uuid4().hex
    root = MAIN / "outputs/T83" / ("q102-proof-" + token)
    output = MAIN / "outputs/T83" / ("q102_integration_" + token)
    output.mkdir()
    print(json.dumps({"phase": "proof_checkout", "output": output.relative_to(MAIN).as_posix(), "source_commit": source_commit}), flush=True)
    subprocess.run(["git", "-c", "core.autocrlf=false", "worktree", "add", "--detach", str(root), source_commit], cwd=MAIN, check=True, timeout=300)
    for cid, _, _, _, _ in CASES:
        relative = Path("outputs/round3/recovery/bs1-r1/training") / cid / "job.json"
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as handle:
            handle.write((SOURCE / relative).read_bytes())
    command = [sys.executable, "-u", str(Path(__file__).resolve()), "--worker", str(root), str(output), source_commit]
    timed_out = False
    with (output / "test.log").open("x", encoding="utf-8") as log:
        try:
            result = subprocess.run(command, cwd=MAIN, stdout=log, stderr=subprocess.STDOUT, timeout=3600)
            exit_code = result.returncode
        except subprocess.TimeoutExpired:
            timed_out = True
            exit_code = 124
    summary = {"task": "T83", "kind": "q102-full-module-proof-driver", "source_commit": source_commit,
               "proof_checkout": root.relative_to(MAIN).as_posix(), "output": output.relative_to(MAIN).as_posix(),
               "exit_code": exit_code, "timed_out": timed_out, "worker_timeout_seconds": 3600,
               "test_log_sha256": hashlib.sha256((output / "test.log").read_bytes()).hexdigest(),
               "operational_source_or_evidence_changed": False, "cloud_calls": 0}
    write_new(output / "driver.json", summary)
    print(json.dumps(summary, indent=2), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
