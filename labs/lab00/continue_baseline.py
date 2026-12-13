"""Resume the saved Lab 0 baseline, submit SFT once, then release its GPU.

Run only as an BuildCoordinator durable job after any separate baseline evaluation ends.
This runner never creates a deployment or extends the original deletion deadline.
It does not monitor training or deploy a tuned model. Existing submission journals
remain authoritative, including unknown outcomes that require reconciliation.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

from fsi_ft.config import Settings
from fsi_ft.data import read_jsonl
from fsi_ft.evaluate import canonical_hash
from fsi_ft.evidence import _validate_run

if __package__:
    from . import managed_base, evaluate_managed
    from .run_cloud import OPTIONS, ROOT, enabled, save
else:
    import managed_base
    import evaluate_managed
    from run_cloud import OPTIONS, ROOT, enabled, save

FROZEN_FILES = ("train.jsonl", "validation.jsonl", "test.jsonl", "v2_probe.jsonl",
                "prompt.txt", "labels.json", "split-membership.jsonl", "validation.json")
CLOSED = {"deleted", "already_absent"}


class UncertainSubmission(RuntimeError):
    """A saved POST intent must be reconciled without another POST."""


def read(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Expected a saved JSON object")
    return value


def frozen_inputs(root: Path) -> tuple[dict, list, str, list]:
    data = root / "data/lab00"
    manifest = read(data / "manifest.json")
    for name in FROZEN_FILES:
        expected = manifest.get("artifacts", {}).get(name, {}).get("sha256")
        if not expected or hashlib.sha256((data / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Frozen input bytes differ from the reviewed manifest")
    records = read_jsonl(data / "test.jsonl")
    prompt = (data / "prompt.txt").read_text(encoding="utf-8")
    labels = json.loads((data / "labels.json").read_text(encoding="utf-8"))
    if len(records) != 300 or not isinstance(labels, list) or len(labels) != 77 or len(set(labels)) != 77:
        raise ValueError("The frozen benchmark must contain 300 items and 77 labels")
    return manifest, records, prompt, labels


def verify_baseline(root: Path, settings: Any) -> dict | None:
    """Validate saved evidence without requiring a still-live GPU receipt."""
    path = root / "evidence/lab00/base.json"
    if not path.exists():
        return None
    manifest, records, prompt, labels = frozen_inputs(root)
    value = read(path)
    _validate_run(value)
    expected = {"deployment": managed_base.NAME, "model_id": "gpt-oss-20b", "model_version": "10",
                "base_model_id": "gpt-oss-20b", "base_model_version": "10", "kind": "classification",
                "dataset_type": "benchmark", "test_set_sha256": canonical_hash(records),
                "prompt_sha256": canonical_hash(prompt), "prompt": prompt, "labels": labels,
                "inference_options": OPTIONS,
                "frozen_file_sha256": {name: manifest["artifacts"][name]["sha256"]
                                       for name in ("test.jsonl", "prompt.txt", "labels.json")}}
    if any(value.get(key) != item for key, item in expected.items()) or len(value["rows"]) != 300:
        raise ValueError("Saved baseline differs from the complete frozen evaluation contract")
    serving = value.get("serving", {})
    incarnation = serving.get("deployment_incarnation", {})
    request = incarnation.get("request", {})
    template = request.get("properties", {}).get("deploymentTemplate", "")
    if (serving.get("type") != "GlobalManagedCompute" or
            serving.get("model_asset_uri") != managed_base.MODEL or
            serving.get("model_asset_version") != "10" or
            incarnation.get("name") != managed_base.NAME or
            incarnation.get("account_sha256") != managed_base.account_fingerprint(settings) or
            request != managed_base.deployment_body(template)):
        raise ValueError("Saved baseline has different managed model or environment provenance")
    times = [evaluate_managed.timestamp(incarnation[key]) for key in
             ("created_at", "create_requested_at", "accepted_at")]
    if times != sorted(times):
        raise ValueError("Saved baseline creation provenance is inconsistent")
    return value


def wait_ready(path: Path, settings: Any, *, gate=enabled, clock=None, sleep=time.sleep) -> dict:
    """Poll only the lifecycle receipt, stopping on stale, terminal or expired state."""
    clock = clock or (lambda: datetime.now(UTC))
    original = None
    while True:
        gate()
        value, now = read(path), clock()
        if (value.get("name") != managed_base.NAME or
                value.get("account_sha256") != managed_base.account_fingerprint(settings) or
                value.get("model_asset_version") != "10" or
                value.get("api_version") != managed_base.API_VERSION):
            raise ValueError("Lifecycle receipt belongs to another environment or model")
        request = value.get("request", {})
        if request != managed_base.deployment_body(request.get("properties", {}).get("deploymentTemplate", "")):
            raise ValueError("Lifecycle request differs from the reviewed deployment")
        identity = {key: value.get(key) for key in ("created_at", "delete_by", "request", "create_requested_at")}
        if original is not None and identity != original:
            raise ValueError("Lifecycle incarnation or original deletion deadline changed")
        original = identity
        created, updated, deadline = [evaluate_managed.timestamp(value[key]) for key in
                                      ("created_at", "updated_at", "delete_by")]
        if not created <= updated <= now:
            raise ValueError("Lifecycle update timestamps are inconsistent")
        if not 0 < (deadline - created).total_seconds() <= managed_base.MAX_LIFETIME_SECONDS or now >= deadline:
            raise ValueError("Original deletion deadline is expired or outside its bound")
        if (now - updated).total_seconds() > evaluate_managed.RECEIPT_MAX_AGE_SECONDS:
            raise ValueError("Lifecycle receipt is stale")
        state = value.get("deployment", {}).get("properties", {}).get("provisioningState")
        if (value.get("status") not in {"accepted", "provisioning", "ready"} or
                state in {"Failed", "Canceled", "Cancelled", "Deleted"}):
            raise ValueError("Lifecycle is terminal or has no accepted creation")
        if value["status"] == "ready":
            return evaluate_managed.ready_receipt(path, settings, now=now)
        sleep(min(15, (deadline - now).total_seconds()))


def check_journals(root: Path) -> None:
    folder = root / "outputs/lab00/submissions/sft-default"
    for name in ("training", "validation", "job"):
        path = folder / (name + ".json")
        if path.with_suffix(".json.lock").exists():
            raise UncertainSubmission("Submission journal ownership needs reconciliation")
        if path.exists():
            try:
                value = read(path)
            except (ValueError, OSError):
                raise UncertainSubmission("Submission journal cannot be read; reconcile it before resuming") from None
            if value.get("status") not in {"recorded", "rejected", "not_sent"}:
                raise UncertainSubmission("Previous POST outcome requires reconciliation")
            if value["status"] == "recorded" and (not isinstance(value.get("response"), dict) or
                                                    not value["response"].get("id")):
                raise UncertainSubmission("Recorded POST has no response identifier")


@contextmanager
def workflow_lock(path: Path):
    """OS-held lock releases on a crash; the persistent file is not a POST journal."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        if not path.stat().st_size:
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


def orchestrate(settings: Any, *, root: Path = ROOT, gate=enabled, runner=subprocess.run,
                clock=None, sleep=time.sleep) -> dict:
    gate()  # Do not even start a workflow receipt when this project is disabled.
    clock = clock or (lambda: datetime.now(UTC))
    local = root / "outputs/lab00"
    lifecycle = local / "managed-base.json"
    output = root / "evidence/lab00/baseline-continuation.json"
    with workflow_lock(local / "baseline-continuation.lock"):
        previous = read(output) if output.exists() else {}
        result = {"schema_version": 1, "started_at": clock().isoformat(), "status": "running",
                  "baseline": "unverified", "submission": "not_started", "cleanup": "not_started", "phases": []}
        document = {"attempts": [*previous.get("attempts", []), result]}

        def persist():
            save(output, document, settings)

        def phase(name, action):
            record = {"name": name, "started_at": clock().isoformat(), "status": "running"}
            result["phases"].append(record)
            persist()
            try:
                value = action()
                record["status"] = "succeeded"
                return value
            except (Exception, SystemExit) as error:
                record.update(status="failed", error_type=type(error).__name__)
                if isinstance(error, subprocess.CalledProcessError):
                    record["returncode"] = error.returncode
                raise
            finally:
                record["finished_at"] = clock().isoformat()
                persist()

        def command(script, *arguments, timeout):
            gate()
            argv = [sys.executable, str(root / "labs/lab00" / script), *arguments]
            completed = runner(argv, cwd=root, check=False, timeout=timeout)
            if completed.returncode:
                raise subprocess.CalledProcessError(completed.returncode, [script, *arguments])

        def cleanup():
            command("managed_base.py", "delete", timeout=720)
            value = read(lifecycle)
            if (value.get("status") not in CLOSED or value.get("name") != managed_base.NAME or
                    value.get("account_sha256") != managed_base.account_fingerprint(settings)):
                raise ValueError("Owned GPU deletion remains unconfirmed")
            result["cleanup"] = "confirmed"

        valid = False
        try:
            saved = phase("validate_existing_baseline", lambda: verify_baseline(root, settings))
            valid = saved is not None
            if not valid:
                phase("validate_frozen_inputs", lambda: frozen_inputs(root))
                ready = phase("wait_existing_gpu", lambda: wait_ready(lifecycle, settings, gate=gate,
                                                                        clock=clock, sleep=sleep))
                deadline = evaluate_managed.timestamp(ready["delete_by"])
                phase("smoke_evaluation", lambda: command("evaluate_managed.py", "--limit", "2",
                                                           timeout=max(1, (deadline - clock()).total_seconds())))
                phase("full_evaluation", lambda: command("evaluate_managed.py",
                                                          timeout=max(1, (deadline - clock()).total_seconds())))
                saved = phase("validate_full_baseline", lambda: verify_baseline(root, settings))
                if saved is None:
                    raise ValueError("Full evaluation did not save its baseline")
                valid = True
            result["baseline"] = "validated"
            result["baseline_file_sha256"] = hashlib.sha256((root / "evidence/lab00/base.json").read_bytes()).hexdigest()
            phase("check_submission_journals", lambda: check_journals(root))
            result["submission"] = "started"
            phase("submit_sft", lambda: command("run_cloud.py", "submit", "--model", "gpt-oss-20b", "--key", "sft", timeout=1800))

            def confirm_submission():
                journal = read(local / "submissions/sft-default/job.json")
                receipt = read(root / "evidence/lab00/sft-submit.json")
                job_id = journal.get("response", {}).get("id")
                if journal.get("status") != "recorded" or not job_id or receipt.get("response", {}).get("id") != job_id:
                    raise UncertainSubmission("Submission lacks matching saved response and journal")
                return job_id

            result["job_id"] = phase("confirm_submission", confirm_submission)
            result["submission"] = "recorded"
        except (Exception, SystemExit) as error:
            result["error_type"] = type(error).__name__
            if isinstance(error, UncertainSubmission):
                result["submission"] = "uncertain"
            elif result["submission"] == "started":
                # Re-check whether the failed child left an uncertain POST intent.
                try:
                    check_journals(root)
                    result["submission"] = "failed"
                except (Exception, SystemExit):
                    result["submission"] = "uncertain"
        finally:
            # A child can save base.json and then fail while writing its summary.
            # Recover that result for cleanup, but never pretend submission ran.
            if not valid:
                try:
                    valid = phase("recover_saved_baseline", lambda: verify_baseline(root, settings)) is not None
                    if valid:
                        result["baseline"] = "validated"
                except (Exception, SystemExit):
                    pass
            if valid:
                result["cleanup"] = "unconfirmed"
                try:
                    phase("delete_owned_gpu", cleanup)
                except (Exception, SystemExit) as error:
                    result["cleanup_error_type"] = type(error).__name__
            result["status"] = ("complete" if result["submission"] == "recorded" and result["cleanup"] == "confirmed"
                                else "incomplete")
            result["finished_at"] = clock().isoformat()
            persist()
        return result


def main() -> int:
    enabled()
    settings = Settings.load(ROOT / ".env")
    result = orchestrate(settings)
    print(json.dumps({"status": result["status"], "baseline": result["baseline"],
                      "submission": result["submission"], "cleanup": result["cleanup"],
                      "receipt": "evidence/lab00/baseline-continuation.json"}), flush=True)
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    sys.exit(main())
