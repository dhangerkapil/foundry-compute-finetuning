"""Mirror frozen pattern answers in deterministic Microsoft Foundry evaluations.

Preparation is local. --execute creates only evaluation definitions and runs,
using the same journalled String Checker wire format verified by Lab 3.
No inference, model grader, deployment, file upload or training is requested.
"""
from __future__ import annotations

from fsi_ft.artifacts import read_json, resolve_json, json_exists, content_sha256, compress_json

import argparse
from datetime import UTC, datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time

from fsi_ft.evaluate import canonical_hash
from labs.lab01 import evaluate, live
from labs.lab03_trackb.foundry_eval import (
    SOURCE, CRITERION_SOURCE, TERMINAL, canonical, digest, post_once,
    public_response, check_counts, check_definition, check_run_source,
)

ROOT = live.ROOT
SPLITS = ("test", "realistic")
INVALID = "<INVALID_OR_UNRETURNED_JSON>"
SOURCE_PATHS = ("labs/lab01/foundry_eval.py", "labs/lab03_trackb/foundry_eval.py",
                "labs/lab01/evaluate.py", "harness/fsi_ft/evaluate.py", "harness/fsi_ft/stats.py")


def file_hash(path: Path) -> str:
    return content_sha256(path)


def projected_item(row: dict, kind: str) -> dict:
    """Recompute correctness from the actual answer, never echo a saved verdict."""
    scored = evaluate.score_row(row, kind)
    if type(row.get("correct")) is not bool or row["correct"] != scored["correct"]:
        raise ValueError("Saved correctness differs from the actual answer")
    response = canonical(scored["parsed"]) if scored["schema_valid"] else INVALID
    reference = canonical(row["gold"])
    if (response == reference) != scored["correct"]:
        raise ValueError("Canonical schema-valid projection differs from the local exact metric")
    return {"item": {"item_id": row["id"], "response": response, "ground_truth": reference}}


def response_index(pack: str, key: str, run: dict, *, reconstructions: dict | None = None) -> dict:
    """Bind every saved row, including parser failures, to its raw envelope."""
    directory = ROOT / "outputs/pattern-evaluation" / pack / key
    contract_path = directory / "contract.json"
    if read_json(contract_path) != run["contract"]:
        raise ValueError("Raw cache belongs to another run contract")
    files = {contract_path.relative_to(ROOT).as_posix(): file_hash(contract_path)}
    for row in run["rows"]:
        path = directory / "responses" / (row["request_sha256"] + ".json")
        envelope = read_json(path)
        if (canonical_hash(envelope.get("contract")) != row["request_sha256"] or
                not isinstance(envelope.get("response"), dict) or
                not isinstance(envelope["response"].get("output"), str) or
                any(row.get(k) != v for k, v in envelope["response"].items()) or
                row.get("error") != envelope["response"].get("error") or
                envelope.get("captured_at") != row.get("captured_at")):
            raise ValueError("Saved answer differs from its raw response envelope")
        if "reconstruction" in envelope:
            basis = envelope["reconstruction"]
            if not isinstance(basis, dict) or not row.get("error") or row["output"]:
                raise ValueError("Reconstructed envelope must disclose an unreturned failed answer")
            if "error_reconstruction" in envelope["response"] and envelope["response"]["error_reconstruction"] != basis:
                raise ValueError("Reconstruction basis differs within the raw response envelope")
            if reconstructions is not None:
                reconstructions[row["id"]] = {"item_id": row["id"],
                    "request_sha256": row["request_sha256"], "basis_sha256": digest(basis)}
        files[path.relative_to(ROOT).as_posix()] = file_hash(path)
    return files


def prepare(pack: str) -> dict:
    """Require a complete current paired pack and exact local metric parity."""
    data, folder, _, _ = live.paths(pack)
    manifest_path = folder / "manifest.json"
    manifest = read_json(manifest_path)
    if manifest.get("pack") != pack or manifest.get("fixture") is not False:
        raise ValueError("A real paired pack manifest is required")
    runs, reconstructions = {}, {}
    files = {manifest_path.relative_to(ROOT).as_posix(): file_hash(manifest_path)}
    frozen_manifest = evaluate.verify_pack(pack)
    for relative, expected in frozen_manifest["sha256"].items():
        path = (data / relative).resolve()
        files[path.relative_to(ROOT).as_posix()] = expected
    for taxonomy in frozen_manifest["taxonomies"].values():
        files[taxonomy["file"]] = taxonomy["sha256"]
    for key in ("base", "tuned"):
        path = folder / "runs" / (key + ".json")
        run = read_json(path)
        evaluate.validate_frozen_run(run, pack)
        if run.get("fixture") or run.get("key") != key:
            raise ValueError("Only real base and tuned runs may be mirrored")
        if run.get("scoring_code_sha256") != evaluate.SCORING_CODE_SHA256:
            raise ValueError("Saved scoring source is stale; rescore and render locally first")
        recorded = manifest["runs"].get(key)
        expected = {field: run[field] for field in ("contract", "data_sha256", "scoring_code_sha256")}
        if recorded != expected:
            raise ValueError("Paired pack manifest differs from its scored run")
        files[path.relative_to(ROOT).as_posix()] = file_hash(path)
        reconstructions[key] = {}
        cache_files = response_index(pack, key, run, reconstructions=reconstructions[key])
        files.update(cache_files)
        runs[key] = run
    evaluate.check_pair(runs["base"], runs["tuned"])
    evaluate.check_training_lineage(manifest["training"], runs["tuned"])
    if runs["base"]["contract"]["model_id"] != "gpt-oss-20b":
        raise ValueError("The comparison must begin with the actual untuned base")
    if runs["base"]["kind"] == "code" and not any(r["split"].startswith("sweep/") for r in runs["base"]["rows"]):
        raise ValueError("Final coding evidence needs the frozen sweep")
    metric = "record_exact_match" if runs["base"]["kind"] == "extract" else "accuracy"
    source_hashes = {path: hashlib.sha256((ROOT / path).read_text(encoding="utf-8").encode()).hexdigest()
                     for path in SOURCE_PATHS}
    current_scorer = canonical_hash({"pattern_evaluator": source_hashes["labs/lab01/evaluate.py"],
        "shared_metrics": source_hashes["harness/fsi_ft/evaluate.py"],
        "shared_statistics": source_hashes["harness/fsi_ft/stats.py"]})
    if current_scorer != evaluate.SCORING_CODE_SHA256:
        raise ValueError("Scorer source changed after import; restart with current sources")
    contract = {"pack": pack, "metric": metric, "scoring_code_sha256": evaluate.SCORING_CODE_SHA256,
                "source_hashes": source_hashes, "source_files_sha256": digest(files)}
    result = {"pack": pack, "metric": metric, "series_id": digest(contract),
              "contract_sha256": digest(contract), "source_hashes": source_hashes,
              "source_files": files, "splits": list(SPLITS), "runs": {},
              "pairing_caveat": manifest["pairing_caveat"]}
    for key, run in runs.items():
        parts = {}
        for split in SPLITS:
            rows = [row for row in run["rows"] if row["split"] == split]
            if len(rows) != (300 if split == "test" else 20):
                raise ValueError("The complete frozen split is required")
            content = [projected_item(row, run["kind"]) for row in rows]
            passed = sum(x["item"]["response"] == x["item"]["ground_truth"] for x in content)
            if not math.isclose(passed / len(rows), run["metrics"][split][metric], abs_tol=1e-12):
                raise ValueError("Projected counts differ from the local summary")
            reconstructed = [reconstructions[key][row["id"]] for row in rows if row["id"] in reconstructions[key]]
            parts[split] = {"content": content, "dataset_sha256": digest(content),
                            "expected_counts": {"total": len(rows), "passed": passed,
                                                "failed": len(rows) - passed, "errored": 0, "skipped": 0},
                            "local_metric_parity": True,
                            "model_request_failures": sum(row.get("error") is not None for row in rows),
                            "reconstructed_response_count": len(reconstructed),
                            "reconstruction_basis_sha256": digest(reconstructed) if reconstructed else None,
                            "reconstruction_bases": reconstructed}
        result["runs"][key] = {"splits": parts, "source": {
            "path": (folder / "runs" / (key + ".json")).relative_to(ROOT).as_posix(),
            "contract": run["contract"], "data_sha256": run["data_sha256"],
            "requests_sha256": digest([row["request_sha256"] for row in run["rows"]])}}
    verify_prepared(result)
    return result


def verify_prepared(prepared: dict) -> None:
    """Stop if any source or raw cache byte changes during publication."""
    for relative, expected in prepared["source_files"].items():
        path = (ROOT / relative).resolve()
        if not path.is_relative_to(ROOT.resolve()) or file_hash(path) != expected:
            raise ValueError("Prepared source or raw response changed")
    for relative, expected in prepared["source_hashes"].items():
        path = (ROOT / relative).resolve()
        if not path.is_relative_to(ROOT.resolve()) or hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest() != expected:
            raise ValueError("Prepared projector source changed")


def definition_payload(pack: str, split: str, prepared: dict) -> dict:
    lab = "lab01" if pack.endswith("extract") else "lab02"
    return {"name": f"fsi-{lab}-{pack}-{split}-{prepared['series_id'][:8]}",
        "data_source_config": {"type": "custom", "item_schema": {"type": "object",
            "properties": {key: {"type": "string"} for key in ("item_id", "response", "ground_truth")},
            "required": ["item_id", "response", "ground_truth"]}},
        "testing_criteria": [{"type": "string_check", "name": prepared["metric"],
            "input": "{{item.response}}", "reference": "{{item.ground_truth}}", "operation": "eq"}],
        "metadata": {"pack": pack, "owner_task": "T6", "split": split,
            "contract_sha256": prepared["contract_sha256"], "workshop": "fsi-ft"}}


def execute(prepared: dict, *, delete_by: str, timeout_seconds=600, poll_seconds=10) -> dict:
    from azure.identity import AzureCliCredential
    from fsi_ft.cleanup import record_resource
    from fsi_ft.config import Settings
    from labs.lab00.run_cloud import enabled, save, stamp
    from labs.lab00.managed_base import receipt_lock
    import httpx

    expiry = datetime.fromisoformat(delete_by.replace("Z", "+00:00"))
    if expiry.tzinfo is None or expiry <= datetime.now(UTC):
        raise ValueError("A future timezone-aware deletion deadline is required")
    if not 1 <= poll_seconds <= 30 or not 30 <= timeout_seconds <= 1800:
        raise ValueError("Polling must be 1-30 seconds and timeout 30-1800 seconds")
    enabled()
    verify_prepared(prepared)
    settings = Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    endpoint = settings.project_endpoint.rstrip("/") + "/openai/v1"
    scope_hash = hashlib.sha256(endpoint.encode()).hexdigest()
    pack, series_id = prepared["pack"], prepared["series_id"]
    lab = "lab01" if pack.endswith("extract") else "lab02"
    local = ROOT / "outputs/pattern-evaluation" / pack / "foundry-evaluation" / series_id / scope_hash
    receipt_path = live.paths(pack)[1] / "foundry-evaluation.json"
    receipt = read_json(receipt_path) if receipt_path.exists() else {
        "kind": "saved-pattern-evaluation", "pack": pack, "series_id": series_id,
        "project_scope_sha256": scope_hash, "contract_sha256": prepared["contract_sha256"],
        "source_files": prepared["source_files"], "source_hashes": prepared["source_hashes"],
        "metric": prepared["metric"], "pairing_caveat": prepared["pairing_caveat"],
        "scope": "Canonical schema-valid saved answers; deterministic exact match only. F1, sweeps and paired confidence intervals remain in the local evidence pack. No model call or model grader.",
        "source": SOURCE, "criterion_source": CRITERION_SOURCE,
        "definitions": {}, "runs": {}, "started": stamp(), "delete_by": delete_by}
    if any(receipt.get(k) != v for k, v in {"kind": "saved-pattern-evaluation", "pack": pack,
            "series_id": series_id, "project_scope_sha256": scope_hash, "delete_by": delete_by}.items()):
        raise ValueError("Existing service receipt has another source, scope or expiry; reconcile before creating more runs")
    def record():
        receipt["observed_at"] = stamp()
        save(receipt_path, receipt, settings)
    def register(name, kind):
        registry = ROOT / "evidence/RESOURCES.md"
        with receipt_lock(registry):
            record_resource(name, kind, owner_task="T6", delete_by=delete_by, registry=registry)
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
                    raise TimeoutError("Finite polling deadline reached; resume existing journals")
                if method == "POST":
                    verify_prepared(prepared)
                response = client.request(method, endpoint + path, json=payload, timeout=min(60, remaining))
                if not response.is_success:
                    save(local / "last-http-error.json", {"at": stamp(), "method": method,
                        "path": path, "status": response.status_code, "body": response.text})
                    raise RuntimeError(f"Evaluation API returned HTTP {response.status_code}; see private journal")
                return response.json()
            request("GET", "/evals?limit=1")
            for split in SPLITS:
                expected = definition_payload(pack, split, prepared)
                definition = post_once(request, local, "definition-" + split, "/evals", expected)
                eval_id = definition.get("id", "")
                if not re.fullmatch(r"eval_[A-Za-z0-9_-]+", eval_id):
                    raise ValueError("No valid evaluation ID; reconcile journal")
                register(eval_id, "evaluation")
                receipt["definitions"][split] = public_response(definition)
                record()
                actual = request("GET", "/evals/" + eval_id)
                if actual.get("id") != eval_id:
                    raise ValueError("Service returned another evaluation definition")
                check_definition(actual, expected)
                for key, run in prepared["runs"].items():
                    part = run["splits"][split]
                    name = split + "-" + key
                    payload = {"name": f"fsi-{lab}-{pack}-{key}-{split}-{series_id[:8]}",
                        "data_source": {"type": "jsonl", "source": {"type": "file_content", "content": part["content"]}},
                        "metadata": {"pack": pack, "role": key, "split": split,
                                     "dataset_sha256": part["dataset_sha256"], "workshop": "fsi-ft"}}
                    value = post_once(request, local, name, f"/evals/{eval_id}/runs", payload)
                    run_id = value.get("id", "")
                    if not re.fullmatch(r"evalrun_[A-Za-z0-9_-]+", run_id):
                        raise ValueError("No valid evaluation run ID; reconcile journal")
                    register(run_id, "evaluation_run")
                    receipt["runs"][name] = {"source": run["source"], "role": key, "split": split,
                        **{k: v for k, v in part.items() if k != "content"},
                        "service": public_response(value), "verified": False}
                    record()
            while True:
                active = False
                for name, item in receipt["runs"].items():
                    eval_id = receipt["definitions"][item["split"]]["id"]
                    run_id = item["service"]["id"]
                    value = request("GET", f"/evals/{eval_id}/runs/{run_id}")
                    save(local / ("latest-" + name + ".json"), value)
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
                    raise TimeoutError("Evaluation remains active; resume unchanged journals")
                time.sleep(min(poll_seconds, remaining))
        verify_prepared(prepared)
        receipt.update(status="completed", finished=stamp())
        receipt.pop("error", None)
        record()
        return receipt
    except Exception as error:
        receipt.update(status="incomplete", error={"type": type(error).__name__,
            "note": "Inspect private journals; no uncertain POST is repeated."})
        record()
        raise


def main(argv=None):
    from labs.lab00.run_cloud import enabled, save
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", required=True, choices=live.PACKS)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--delete-by")
    parser.add_argument("--timeout-seconds", type=int, default=600)
    parser.add_argument("--poll-seconds", type=int, default=10)
    args = parser.parse_args(argv)
    if args.execute and not args.delete_by:
        parser.error("--execute requires --delete-by; the caller must record its allowance separately")
    prepared = prepare(args.pack)
    save(ROOT / "outputs/pattern-evaluation" / args.pack / "foundry-evaluation/prepared.json", prepared)
    if args.execute:
        execute(prepared, delete_by=args.delete_by, timeout_seconds=args.timeout_seconds, poll_seconds=args.poll_seconds)
    print(json.dumps({"pack": args.pack, "series_id": prepared["series_id"], "metric": prepared["metric"],
        "state": "completed" if args.execute else "prepared locally; no service calls", "local_metric_parity": True}))


if __name__ == "__main__":
    main()
