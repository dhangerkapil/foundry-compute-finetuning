"""One bounded MC-3 measurement using the existing MC-2 owned lifecycle.

Run as a durable job, with the HC-2 delete-by guard already running separately.
No training is submitted. The teacher data is a preparation demo only.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import UTC, datetime
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT, ROOT / "harness"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from fsi_ft import managed  # noqa: E402
from fsi_ft.content_safety import ContentSafety, summarize as summarize_safety  # noqa: E402
from fsi_ft.gates import require_billable  # noqa: E402
from labs.lab05.hc2_dry_run import enabled  # noqa: E402
from labs.mc02 import mc02  # noqa: E402
from labs.mc03 import distillation, operations  # noqa: E402


class OwnerDeletedDuringMeasurement(RuntimeError):
    status_code = 404


def new_plan(run_id: str | None = None) -> managed.ServingPlan:
    """MC-2's pin/template, one adapter, a fresh MC-3 name, and a 50-minute nominal window plus native cleanup grace."""
    value = mc02.new_plan(run_id, "rft10=model_381d4bf8-10").to_dict()
    old_target = value["target"]
    value["target"] = old_target.replace("fsi-mc02-", "fsi-mc03-")
    value["adapters"][0]["name"] = value["adapters"][0]["name"].replace("fsi-mc02-", "fsi-mc03-")
    value.update(owner_task="T93", lifetime_minutes=50, max_usd=16,
                 reasoning={value["target"]: "low", value["adapters"][0]["name"]: "low"})
    return managed.ServingPlan.from_dict(value)


def validate_plan(plan: managed.ServingPlan) -> None:
    if (plan.owner_task != "T93" or len(plan.adapters) != 1 or plan.base_model != distillation.BASE
            or plan.gpus != 2 or plan.capacity != 1 or plan.accelerator != "H100_80GB"
            or plan.sku != "GlobalManagedCompute" or not plan.target.startswith("fsi-mc03-")
            or plan.adapters[0].model != "model_381d4bf8-10" or plan.adapters[0].version != "1"
            or not plan.adapters[0].name.startswith("fsi-mc03-")
            or plan.lifetime_minutes != 50 or plan.max_usd != 16):
        raise ValueError("MC-3 needs its registered one-target/one-adapter, two-GPU, 50-minute T93 plan")


def neutral_records() -> list[dict]:
    """Original operations prompts, unrelated to any held-out workshop split."""
    prompts = (
        "A support team has 120 tickets. Each person closes 8 per hour for 6 hours. How many people clear them in one day?",
        "A batch contains 240 records. Workers process 30 records per minute. How many minutes does one worker need?",
        "A service handled 200 requests and 10 failed. State the success percentage and the failed count.",
        "A queue receives 45 jobs a minute and completes 50. It starts with 100 jobs. How long until it is empty?",
        "A job starts at 09:10 UTC and finishes at 09:47 UTC. State its duration in minutes.",
        "Three workers finish 18, 21 and 15 items. State the total and the mean number of items per worker.",
        "A file is 960 megabytes and uploads at 16 megabytes per second. State the upload time in seconds.",
        "A task has four stages lasting 2, 5, 3 and 4 minutes. State the total duration and the longest stage number.",
    )
    return [{"case_id": f"mc3-ops-{i:02d}", "messages": [
        {"role": "system", "content": "Answer the operational arithmetic question in one short sentence."},
        {"role": "user", "content": prompt}]} for i, prompt in enumerate(prompts, 1)]


@contextmanager
def safety_client(settings, credential):
    """HC-2 safety checks on a short, no-retry HTTP transport."""
    import httpx
    from azure.identity import get_bearer_token_provider
    token = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")
    with httpx.Client(timeout=10) as http:
        def post(path, body):
            response = http.post(settings.openai_endpoint.rstrip("/") + "/contentsafety/" + path,
                                 params={"api-version": "2024-09-01"}, json=body,
                                 headers={"Authorization": "Bearer " + token()})
            if not response.is_success:
                raise RuntimeError(f"Content Safety HTTP {response.status_code}")
            return response.json()
        yield ContentSafety(post=post)


def _remaining(serving) -> float:
    return (datetime.fromisoformat(serving.receipt["delete_by"]) - datetime.now(UTC)).total_seconds()


def _save(path, value, settings):
    managed.write_json(path, managed.sanitized(value, settings))


def _exact(value, settings):
    """Preserve reserved-domain synthetic text without permitting private data.

    The publish scanner allows example.com/org/net/co.uk and their subdomains
    (scripts/scan_publish.mjs). The lifecycle scrubber intentionally redacts all
    email addresses. Permit exactly that difference here, so source hashes stay
    intact; any other scrubber substitution remains a fail-closed refusal.
    """
    reserved_email = r"[A-Z0-9._%+-]+@(?:[A-Z0-9-]+\.)*example\.(?:com|org|net|co\.uk)\b"
    permitted_scrub = json.loads(re.sub(reserved_email, "<redacted-email>",
                                       json.dumps(value, default=str), flags=re.I))
    if managed.sanitized(value, settings) != permitted_scrub:
        raise ValueError("Capture needs a reviewed confidentiality transformation before it can be saved")
    return value


def active_metrics(serving, settings, credential, out, *, phase="active"):
    """Discover GPU telemetry before deleting its resource scope, with a cleanup reserve."""
    if phase not in {"before-load", "active"}:
        raise ValueError("Unknown telemetry capture phase")
    import httpx
    token = credential.get_token("https://management.azure.com/.default").token
    since, until = serving.receipt["create_requested_at"], managed.stamp()
    with httpx.Client(timeout=10) as http:
        def get(path, params):
            remaining = _remaining(serving) - 120
            if remaining <= 0:
                raise TimeoutError("Cleanup reserve reached")
            return http.get("https://management.azure.com" + path, params=params,
                            headers={"Authorization": "Bearer " + token}, timeout=min(10, remaining))
        for name, label in ((serving.plan.target, "target"), (serving.plan.adapters[0].name, "adapter")):
            value = operations.collect_metrics(settings, credential, name, since, until, get=get,
                                               resource_kind=label)
            _save(out / f"metrics-{label}-{phase}.json", value, settings)


def finish_cleanup(serving, summary: dict) -> None:
    """Read the lifecycle status, not the teardown-detail return value."""
    closed = mc02.teardown(serving, attempts=1)
    status = serving.receipt.get("status", "unknown")
    if closed.get("manual_cleanup_required") or closed.get("teardown_refused"):
        status = "manual_cleanup_required"
    elif closed.get("nothing_owned"):
        status = "nothing_owned"
    summary["cleanup_status"] = status
    if status not in {"deleted", "nothing_owned"}:
        summary["status"] = "incomplete"


def run(plan, out, settings, credential, *, execute=False, approve_billable=False) -> int:
    require_billable(execute=execute, approve_billable=approve_billable)
    validate_plan(plan)
    receipt = out / "lifecycle.json"
    if receipt.exists() or (out / "summary.json").exists():
        raise FileExistsError("Use a fresh output directory and fresh deployment names")
    if not enabled():
        raise RuntimeError("Workshop automation is disabled; no operation started")
    # Registration and base identity are verified before any target is created.
    models = managed.list_project_models(settings, credential)
    resolved = managed.resolve_base_model(models, plan.adapters)
    if resolved != plan.base_model:
        raise ValueError("Registered adapter base does not match the plan's pin")
    registered = next(m for m in models if m.get("name") == plan.adapters[0].model
                      and str(m.get("version")) == plan.adapters[0].version)
    registry_record = {"name": registered["name"], "version": str(registered["version"]),
                       "weightType": registered["weightType"],
                       "derivedModelInformation": {"baseModel":
                           (registered.get("derivedModelInformation") or {}).get("baseModel")
                           or registered.get("baseModel")}}
    out.mkdir(parents=True, exist_ok=True)
    serving = managed.ManagedServing(managed.make_backend(settings, credential, "sdk"), plan, settings,
                                     receipt, registry=ROOT / "evidence/RESOURCES.md",
                                     execute=execute, approve_billable=approve_billable)
    serving.receipt["base_model_check"] = {"resolved": resolved, "matches_plan": True}
    serving.save()
    _save(out / "plan.json", plan.to_dict(), settings)
    summary = {"started_at": managed.stamp(), "status": "incomplete", "owner_task": "T93",
               "claim": "operations measurement and student data preparation; no student training or quality claim"}
    try:
        prompts = distillation.prepare_prompts(ROOT / "data/packs/a-code/train.jsonl", 12)
        _exact(prompts, settings)
        quota_rows = operations.mc01.quota(settings, credential)
        quota_check = operations.mc01.quota_check(quota_rows, accelerator="H100_80GB",
                                                  sku="GlobalManagedCompute", needed=2)
        _save(out / "quota.json", {"checked_at": managed.stamp(), "rows": quota_rows, "check": quota_check}, settings)
        if not quota_check["ok"]:
            raise RuntimeError("Two free Global H100 GPUs are required; no target create was sent")
        serving.create_target()
        serving.wait_target()
        serving.create_adapter(plan.adapters[0])
        pair = operations.verify_live_pair(serving.backend, plan.target, plan.adapters[0].name)
        _save(out / "serving-check.json", pair, settings)
        active_metrics(serving, settings, credential, out, phase="before-load")
        if not enabled() or _remaining(serving) < 12 * 60:
            raise TimeoutError("Insufficient guarded lifetime remains for measurement and cleanup")
        with safety_client(settings, credential) as safety:
            with (out / "load.rows.jsonl").open("x", encoding="utf-8") as journal:
                def progress(row):
                    journal.write(json.dumps(managed.sanitized(row, settings)) + "\n")
                    journal.flush()
                with operations.live_call(settings, credential, timeout=20) as call:
                    load = operations.run_load_test(call, plan.target, plan.adapters[0].name, neutral_records(),
                                                   concurrency=(1, 2, 4), repeats=2, max_tokens=256,
                                                   duration_seconds=180, safety=safety, progress=progress)
            load["content_safety"] = summarize_safety(load["rows"])
            _save(out / "load.json", load, settings)
            summary["load_status"] = load["status"]
            if any((r.get("error") or {}).get("http_status") == 404 for r in load["rows"]):
                raise OwnerDeletedDuringMeasurement("A ready deployment was deleted during load capture")
            serving.check_deadline()
            if not enabled() or _remaining(serving) < 8 * 60:
                raise TimeoutError("Insufficient guarded lifetime remains for teacher capture and cleanup")
            provenance = {"base_model": resolved, "base_model_verified": True, "weight_type": "LoRA",
                          "response_source": "managed_compute", "registered_model": plan.adapters[0].model,
                          "adapter_deployment": plan.adapters[0].name, "model_license": "Apache-2.0",
                          "registry_record": registry_record,
                          "registry_record_sha256": distillation.digest(registry_record)}
            with (out / "teacher.rows.jsonl").open("x", encoding="utf-8") as journal:
                def teacher_progress(row):
                    journal.write(json.dumps(_exact(row, settings), ensure_ascii=False) + "\n")
                    journal.flush()
                with operations.live_call(settings, credential, timeout=30) as call:
                    captures = distillation.capture_teacher(call, prompts, provenance, safety,
                                                           duration_seconds=180, progress=teacher_progress)
            managed.write_json(out / "teacher.json", _exact(captures, settings))
            student = distillation.write_student(captures, out / "student")
            summary.update(teacher_status=captures["status"], teacher_captured=captures["captured"],
                           student_labels=student["accepted"], student_training="not_submitted")
            summary["status"] = ("complete" if load["status"] == captures["status"] == "complete"
                                 and student["accepted"] > 0 else "incomplete")
    except BaseException as exc:
        code = getattr(exc, "status_code", None)
        summary["error"] = {"type": type(exc).__name__, "http_status": code if type(code) is int else None}
        if code == 404 and serving.receipt.get("create_accepted_at"):
            summary.update(status="interrupted_by_owner", interrupted_by_owner=True,
                           interruption_evidence="HTTP 404 after accepted target creation; O60")
        serving.receipt["measurement_error"] = summary["error"]
        serving.save()
    finally:
        # Query live resource definitions even when load/teacher capture fails.
        # A telemetry failure is recorded and never suppresses owned cleanup.
        if serving.receipt.get("create_accepted_at"):
            try:
                active_metrics(serving, settings, credential, out, phase="active")
            except BaseException as exc:
                summary["telemetry_error"] = {"type": type(exc).__name__}
        try:
            # Reuse the existing owned teardown. One attempt: an owner-deleted
            # deployment is already absent; there is no recreation or retry loop.
            finish_cleanup(serving, summary)
        except BaseException as exc:
            summary.update(status="incomplete", cleanup_status="failed", cleanup_error={"type": type(exc).__name__})
        managed.write_serving_md(out / "serving.md", plan, serving.receipt)
        if serving.receipt.get("create_requested_at"):
            summary["hosting_estimate"] = mc02.spend(serving.receipt, plan)
        summary["finished_at"] = managed.stamp()
        _save(out / "summary.json", summary, settings)
    return 0 if summary["status"] == "complete" and summary.get("cleanup_status") == "deleted" else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    args = parser.parse_args(argv)
    if not enabled():
        print(json.dumps({"status": "stopped", "reason": "Workshop automation disabled"}))
        return 1
    require_billable(execute=args.execute, approve_billable=args.approve_billable)
    plan = managed.ServingPlan.load(args.plan)
    validate_plan(plan)
    settings = managed._settings()  # Inherit the mapped CLI folder; never change AZURE_CONFIG_DIR.
    try:
        status = run(plan, args.out.resolve(), settings, managed._credential(settings),
                     execute=args.execute, approve_billable=args.approve_billable)
    except Exception as exc:
        print(json.dumps({"status": "failed_before_measurement", "error_type": type(exc).__name__}))
        return 1
    print(json.dumps({"status": "complete" if status == 0 else "incomplete", "exit_code": status}))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
