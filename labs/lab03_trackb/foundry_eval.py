"""Publish saved Track B ticket scores with a deterministic Foundry String Checker.

Default: prepare and validate local datasets, without authentication or network.
Root runs --execute through an BuildCoordinator durable job after recording its allowance.
No inference, model grader, deployment, upload or training is requested.

Sources:
https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets
https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders
The project-verified wire format is in evidence/lab00/foundry-evaluation.json.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import re
import time

from labs.lab03_trackb import report, run as runner

ROOT = runner.ROOT
SOURCE = "https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets"
CRITERION_SOURCE = "https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders"
TICKET_KEYS = {
    "3c": ("queue", "jurisdiction", "category", "clocks", "notice_flags", "flags", "acknowledgement_draft"),
    "3d": ("subtask", "queue", "flags", "missing_fields", "inconsistencies", "source_references", "proposed_code", "action"),
}
TERMINAL = {"completed", "failed", "canceled", "cancelled"}


def canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def projected_item(lab: str, case: dict, row: dict) -> dict:
    """Project exactly the local ticket predicate, including invalid outputs."""
    if row["id"] != case["id"] or row["case_sha256"] != runner.case_sha256(case):
        raise ValueError("Saved row does not match its frozen source case")
    rules = importlib.import_module(runner.LABS[lab]["rules"])
    critical = rules.CRITICAL_FIELDS
    if isinstance(critical, dict):
        critical = critical[case["subtask"]]
    gold_ticket = rules.build_ticket(case["fields"], case["gold_code"], rules.system_data(case))
    app_prediction = app_gold = None
    if case["subtask"] == "submission":
        from labs.lab03d_claims import appetite
        app_prediction, _ = appetite.parse(row.get("appetite_output"))
        app_gold = appetite.reference(case["fields"])
        gold_ticket = appetite.apply(gold_ticket, app_gold)
    predicted = {
        "critical": {key: row["extracted"].get(key) for key in critical} if row["extract_valid"] else None,
        "code": row["code"],
        "ticket": {key: row["ticket"].get(key) for key in TICKET_KEYS[lab]},
        "missed_reference_flags": row["flags_missed"],
        "appetite": app_prediction,
    }
    gold = {
        "critical": {key: case["fields"].get(key) for key in critical},
        "code": case["gold_code"],
        "ticket": {key: gold_ticket.get(key) for key in TICKET_KEYS[lab]},
        "missed_reference_flags": [],
        "appetite": app_gold,
    }
    response, reference = canonical(predicted), canonical(gold)
    if type(row.get("ticket_correct")) is not bool or (response == reference) != row["ticket_correct"]:
        raise ValueError(f"Projection differs from local ticket_correct for {row['id']}")
    return {"item": {"item_id": row["id"], "response": response, "ground_truth": reference}}


def prepare(lab: str, names: list[str]) -> dict:
    """Verify scored contracts and all rows before any external operation."""
    if not names or len(set(names)) != len(names):
        raise ValueError("Supply distinct saved run names, starting with the untuned base")
    for name in names:
        report.safe_name(name)
    runs = [report.read_run(lab, name) for name in names]
    if runs[0]["manifest"].get("variant") != "base":
        raise ValueError("First saved run must be an actual untuned base")
    # load_pair checks current source hashes, oracle exclusion, provenance and
    # the fixed appetite receipt requirement on tuned/mixed comparisons.
    for name in names[1:] or names:
        runner.load_pair(lab, names[0], name)
    cases = report.checked_cases(lab, runs)
    contract = runs[0]["manifest"]["contract"]
    projector_hash = hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()
    series_id = digest({"contract": contract, "projector_sha256": projector_hash})
    result = {"lab": lab, "series_id": series_id, "contract_sha256": digest(contract),
              "projector_sha256": projector_hash, "splits": contract["splits"], "runs": {}}
    for name, run in zip(names, runs):
        manifest = run["manifest"]
        cache = ROOT / "outputs" / runner.LABS[lab]["name"] / name
        cache_hashes = {path.relative_to(ROOT).as_posix(): runner.wf.sha256(path)
                        for path in sorted(cache.rglob("calls.jsonl"))}
        if not cache_hashes:
            raise ValueError(f"Saved live call cache is unavailable for {name}")
        source = {"run": name, "variant": manifest["variant"], "model_note": manifest.get("model_note"),
                  "requests_sha256": manifest.get("requests_sha256"),
                  "appetite_calls_sha256": manifest.get("appetite_calls_sha256"),
                  "source_files": {path.relative_to(ROOT).as_posix(): runner.wf.sha256(path)
                                   for path in (run["path"] / "manifest.json", run["path"] / "cases.jsonl", run["path"] / "summary.json")},
                  "call_cache_sha256": cache_hashes}
        parts = {}
        for split in result["splits"]:
            rows = sorted((row for row in run["rows"] if row["split"] == split), key=lambda row: row["id"])
            content = [projected_item(lab, cases[row["id"]], row) for row in rows]
            passed = sum(item["item"]["response"] == item["item"]["ground_truth"] for item in content)
            if not rows or not math.isclose(passed / len(rows), run["summary"][split]["ticket_correct"], abs_tol=1e-12):
                raise ValueError("Projection count differs from the local summary")
            parts[split] = {"content": content, "dataset_sha256": digest(content),
                            "expected_counts": {"total": len(rows), "passed": passed, "failed": len(rows) - passed,
                                                "errored": 0, "skipped": 0}, "local_metric_parity": True}
        result["runs"][name] = {"source": source, "splits": parts,
                                "role": "baseline" if name == names[0] else
                                "sampling diagnostic, not a tuning gain" if manifest["variant"] == "base" else
                                "tuned or mixed comparison, subject to serving and version qualifications"}
    return result


def definition_payload(lab: str, split: str, prepared: dict) -> dict:
    return {
        "name": f"fsi-lab0{lab}-ticket-{split}-{prepared['series_id'][:8]}",
        "data_source_config": {"type": "custom", "item_schema": {"type": "object",
            "properties": {key: {"type": "string"} for key in ("item_id", "response", "ground_truth")},
            "required": ["item_id", "response", "ground_truth"]}},
        "testing_criteria": [{"type": "string_check", "name": "ticket_exact", "input": "{{item.response}}",
                              "reference": "{{item.ground_truth}}", "operation": "eq"}],
        "metadata": {"lab": lab, "owner_task": "T9", "split": split,
                     "contract_sha256": prepared["contract_sha256"], "projector_sha256": prepared["projector_sha256"]},
    }


def post_once(request, directory: Path, key: str, path: str, payload: dict) -> dict:
    """Reserve before POST. Never repeat an operation with an uncertain result."""
    from labs.lab00.run_cloud import save, stamp
    directory.mkdir(parents=True, exist_ok=True)
    journal = directory / f"{key}.json"
    if journal.exists():
        state = json.loads(journal.read_text(encoding="utf-8"))
        if state.get("path") != path or state.get("payload") != payload:
            raise ValueError("Existing operation journal belongs to different inputs")
        if state.get("status") == "recorded":
            return state["response"]
        raise RuntimeError("Earlier POST outcome is uncertain; reconcile its journal before continuing")
    state = {"created": stamp(), "path": path, "payload": payload, "status": "pending"}
    # Exclusive creation also prevents two processes posting the same operation.
    with journal.open("x", encoding="utf-8", newline="\n") as sink:
        json.dump(state, sink, indent=2, ensure_ascii=False)
        sink.flush()
        os.fsync(sink.fileno())
    response = request("POST", path, payload)
    save(journal, {**state, "status": "recorded", "response": response})
    return response


def public_response(value: dict) -> dict:
    """Allowlist service facts; encoded project URLs and creator details stay local."""
    result = {key: value[key] for key in ("id", "eval_id", "status", "created_at", "modified_at", "result_counts") if key in value}
    if value.get("report_url"):
        result["report_url_in_private_journal"] = True
    result["model_usage_present"] = bool(value.get("per_model_usage"))
    return result


def check_counts(value: dict, expected: dict) -> None:
    if value.get("status") != "completed":
        raise RuntimeError("Foundry evaluation did not complete successfully")
    if value.get("per_model_usage"):
        raise RuntimeError("Unexpected model usage in deterministic saved-response evaluation")
    actual = value.get("result_counts", {})
    if any(actual.get(key) != count for key, count in expected.items()):
        raise ValueError("Foundry evaluation counts differ from the local ticket metric")


def check_definition(value: dict, expected: dict) -> None:
    criteria = value.get("testing_criteria", [])
    wanted = expected["testing_criteria"][0]
    if len(criteria) != 1 or any(criteria[0].get(key) != item for key, item in wanted.items()):
        raise ValueError("Service evaluation definition differs from the deterministic String Checker")


def check_run_source(value: dict, *, eval_id: str, run_id: str, dataset_sha256: str) -> None:
    if value.get("id") != run_id or value.get("eval_id") != eval_id:
        raise ValueError("Service returned another evaluation run")
    source = value.get("data_source", {})
    nested = source.get("source", {})
    if source.get("type") != "jsonl" or nested.get("type") != "file_content" or digest(nested.get("content")) != dataset_sha256:
        raise ValueError("Service run dataset differs from the submitted saved responses")


def execute(prepared: dict, *, delete_by: str, timeout_seconds: int = 600, poll_seconds: int = 10) -> dict:
    """Only this function authenticates or calls the service; caller reserves spend."""
    from azure.identity import AzureCliCredential
    from fsi_ft.cleanup import record_resource
    from fsi_ft.config import Settings
    from labs.lab00.run_cloud import enabled, save, stamp
    import httpx

    expiry = datetime.fromisoformat(delete_by.replace("Z", "+00:00"))
    if expiry.tzinfo is None or expiry <= datetime.now(UTC):
        raise ValueError("A future timezone-aware deletion deadline is required")
    if not 1 <= poll_seconds <= 30 or not 30 <= timeout_seconds <= 1800:
        raise ValueError("Polling must be 1-30 seconds and timeout 30-1800 seconds")
    enabled()
    settings = Settings.load()
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    endpoint = settings.project_endpoint.rstrip("/") + "/openai/v1"
    scope_hash = hashlib.sha256(endpoint.encode()).hexdigest()
    lab = prepared["lab"]
    local = ROOT / "outputs" / runner.LABS[lab]["name"] / "foundry-evaluation" / prepared["series_id"] / scope_hash
    local.mkdir(parents=True, exist_ok=True)
    receipt_path = ROOT / "evidence" / runner.LABS[lab]["name"] / "foundry-evaluation.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8")) if receipt_path.exists() else {"kind": "saved-ticket-evaluation", "lab": lab, "series": {}}
    if receipt.get("kind") != "saved-ticket-evaluation" or receipt.get("lab") != lab:
        raise ValueError("Existing public receipt belongs to a different operation")
    series = receipt["series"].setdefault(prepared["series_id"], {
        "contract_sha256": prepared["contract_sha256"], "projector_sha256": prepared["projector_sha256"],
        "project_scope_sha256": scope_hash, "definitions": {}, "runs": {}, "started": stamp(),
        "scope": "Saved canonical ticket projections; String Checker exact match; no model inference or model grader. Paired CIs remain local.",
        "source": SOURCE, "criterion_source": CRITERION_SOURCE})
    if series["project_scope_sha256"] != scope_hash:
        raise ValueError("Existing evaluation belongs to another project scope")
    series["delete_by"] = delete_by
    receipt["active_series"] = prepared["series_id"]
    def record():
        series["observed_at"] = stamp()
        save(receipt_path, receipt, settings)
    record()
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=60)
    try:
        token = credential.get_token("https://ai.azure.com/.default").token
        deadline = time.monotonic() + timeout_seconds
        with httpx.Client(headers={"Authorization": "Bearer " + token}, timeout=60) as client:
            def request(method, path, payload=None):
                enabled()
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Finite polling deadline reached; resume from recorded operations")
                response = client.request(method, endpoint + path, json=payload, timeout=min(60, remaining))
                if not response.is_success:
                    save(local / "last-http-error.json", {"at": stamp(), "method": method, "path": path,
                                                          "status": response.status_code, "body": response.text})
                    raise RuntimeError(f"Evaluation API returned HTTP {response.status_code}; see private receipt")
                return response.json()
            request("GET", "/evals?limit=1")
            for split in prepared["splits"]:
                expected_definition = definition_payload(lab, split, prepared)
                definition = post_once(request, local, f"definition-{split}", "/evals", expected_definition)
                eval_id = definition.get("id", "")
                if not re.fullmatch(r"eval_[A-Za-z0-9_-]+", eval_id):
                    raise ValueError("Service returned no valid evaluation ID; reconcile private journal")
                record_resource(eval_id, "evaluation", owner_task="T9", delete_by=delete_by)
                series["definitions"][split] = public_response(definition)
                record()
                definition = request("GET", f"/evals/{eval_id}")
                if definition.get("id") != eval_id:
                    raise ValueError("Service returned another evaluation definition")
                check_definition(definition, expected_definition)
                for name, run in prepared["runs"].items():
                    part = run["splits"][split]
                    key = f"{split}-{name}"
                    payload = {"name": f"fsi-lab0{lab}-{name[:32]}-{split}-{prepared['series_id'][:8]}",
                               "data_source": {"type": "jsonl", "source": {"type": "file_content", "content": part["content"]}},
                               "metadata": {"lab": lab, "run": name, "split": split, "role": run["role"],
                                            "dataset_sha256": part["dataset_sha256"]}}
                    value = post_once(request, local, key, f"/evals/{eval_id}/runs", payload)
                    run_id = value.get("id", "")
                    if not re.fullmatch(r"evalrun_[A-Za-z0-9_-]+", run_id):
                        raise ValueError("Service returned no valid run ID; reconcile private journal")
                    record_resource(run_id, "evaluation_run", owner_task="T9", delete_by=delete_by)
                    series["runs"][key] = {"source": run["source"], "role": run["role"], "split": split,
                                           "dataset_sha256": part["dataset_sha256"], "expected_counts": part["expected_counts"],
                                           "local_metric_parity": True, "service": public_response(value), "verified": False}
                    record()
            selected = [f"{split}-{name}" for split in prepared["splits"] for name in prepared["runs"]]
            while True:
                active = False
                for key in selected:
                    item = series["runs"][key]
                    split = item["split"]
                    eval_id = series["definitions"][split]["id"]
                    run_id = item["service"]["id"]
                    value = request("GET", f"/evals/{eval_id}/runs/{run_id}")
                    save(local / f"latest-{key}.json", value)
                    check_run_source(value, eval_id=eval_id, run_id=run_id, dataset_sha256=item["dataset_sha256"])
                    item["service"] = public_response(value)
                    if value.get("status") in TERMINAL:
                        check_counts(value, item["expected_counts"])
                        item["verified"] = True
                    else:
                        active = True
                    record()
                if not active:
                    break
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Evaluation is still active; rerun with the same inputs to resume GET polling")
                time.sleep(min(poll_seconds, remaining))
        series["status"] = "completed"
        series["finished"] = stamp()
        series.pop("error", None)
        record()
        return receipt
    except Exception as error:
        series["status"] = "incomplete"
        series["error"] = {"type": type(error).__name__, "note": "Inspect the ignored local operation journals. No uncertain POST is retried."}
        record()
        raise


def main(argv=None):
    from labs.lab00.run_cloud import enabled, save
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab", choices=runner.LABS, required=True)
    parser.add_argument("--runs", nargs="+", default=["base", "base-repeat"])
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--delete-by")
    parser.add_argument("--timeout-seconds", type=int, default=600)
    parser.add_argument("--poll-seconds", type=int, default=10)
    args = parser.parse_args(argv)
    if args.execute and not args.delete_by:
        parser.error("--execute requires --delete-by; record an operation allowance first")
    prepared = prepare(args.lab, args.runs)
    target = ROOT / "outputs" / runner.LABS[args.lab]["name"] / "foundry-evaluation" / "prepared.json"
    save(target, prepared)
    if args.execute:
        execute(prepared, delete_by=args.delete_by, timeout_seconds=args.timeout_seconds, poll_seconds=args.poll_seconds)
    print(json.dumps({"lab": args.lab, "series_id": prepared["series_id"], "runs": args.runs,
                      "state": "completed" if args.execute else "prepared locally; no service calls",
                      "metric_parity": "all saved rows passed"}, indent=2))


if __name__ == "__main__":
    main()
