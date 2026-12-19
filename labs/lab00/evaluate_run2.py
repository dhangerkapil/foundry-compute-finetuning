"""T72 paired rerun using an explicit, frozen request policy and full capture.

Both models use one policy. Only the returned final content is scored. Service
reasoning is diagnostic evidence, never a substitute for a missing answer.
Run paid scoring through BuildCoordinator; run ``report`` offline after base deletion.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, UTC
import hashlib
import json
import os
from pathlib import Path
import time

from azure.identity import AzureCliCredential
from fsi_ft.artifacts import read_json
from fsi_ft.clients import make_client
from fsi_ft.config import Settings
from fsi_ft.data import read_jsonl
from fsi_ft.evaluate import canonical_hash, run_evaluation
from . import managed_base
from .evaluate_managed import ready_receipt, identity, cost_snapshot, timestamp
from .run_cloud import ROOT, DATA, EVIDENCE, LOCAL, enabled, save, stamp, verify_frozen_data
from labs.lab01.evaluate import generated_output_error, rate_limit_delay

RUN2 = EVIDENCE / "run2"
BASE_NAME = "fsi-lab00-base-mc72"
BASE_RECEIPT = LOCAL / "run2/managed-base.json"
TRANSPORT_POLICY = {
    "sdk_max_retries": 0, "model_output_parser_500_consumes_attempt": True,
    "max_429_retries_per_model_attempt": 8, "max_retry_after_seconds": 60,
    "request_pacing_seconds": 0.1, "concurrency": 2,
    "uncertain_transport_outcome": "save and fail closed; no automatic replay",
}


def output_for_attempt(envelope, policy):
    if envelope.get("state") == "model_output_error":
        return ""
    if "raw_response" not in envelope:
        raise RuntimeError("Saved transport outcome is incomplete or failed; reconcile before another request")
    return final_output(envelope["raw_response"], policy)


def error_receipt(error):
    response = getattr(error, "response", None)
    headers = getattr(response, "headers", {})
    return {"type": type(error).__name__, "status_code": getattr(error, "status_code", None),
            "body": getattr(error, "body", None),
            "response_text": getattr(response, "text", None),
            "request_id": getattr(error, "request_id", None) or headers.get("x-request-id") or headers.get("apim-request-id"),
            "retry_headers": {k: headers[k] for k in ("retry-after", "retry-after-ms", "x-ms-retry-after-ms") if k in headers}}


def final_output(raw, policy):
    choices = raw.get("choices")
    if not isinstance(choices, list) or len(choices) != 1:
        raise ValueError("Expected one completion choice; raw response retained")
    content = choices[0].get("message", {}).get("content")
    if content is None:
        content = ""
    if not isinstance(content, str):
        raise ValueError("Final content is not text; raw response retained")
    if policy["output_format"] == "label":
        return content
    # A strict JSON transport may wrap the same frozen label. Invalid JSON stays
    # invalid, including duplicate keys, other types, or unexpected fields.
    try:
        def unique(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("Duplicate JSON key")
                result[key] = value
            return result
        obj = json.loads(content, object_pairs_hook=unique)
        if (isinstance(obj, dict) and set(obj) == {"label"} and
                isinstance(obj["label"], str) and obj["label"] in policy["labels"]):
            return obj["label"]
    except (ValueError, TypeError):
        pass
    return ""  # invalid counts as a failure; the unmodified content is retained


class CapturedChat:
    def __init__(self, settings, client, policy, model, cache, receipt=None):
        if getattr(client, "max_retries", 0) != 0:
            raise ValueError("CapturedChat requires SDK max_retries=0")
        self.settings, self.client = settings, client
        self.policy, self.model = deepcopy(policy), deepcopy(model)
        self.cache, self.receipt = Path(cache), receipt
        self.responses = {}
        self.cache.mkdir(parents=True, exist_ok=True)

    def contract(self, messages):
        return {"deployment": self.model["deployment"], "model_id": self.model["model_id"],
                "model_version": self.model["model_version"], "messages": messages,
                "options": self.policy["options"], "policy_sha256": canonical_hash(self.policy),
                "transport_policy": deepcopy(TRANSPORT_POLICY),
                "endpoint_sha256": hashlib.sha256(self.settings.openai_endpoint.encode()).hexdigest(),
                "tenant_sha256": hashlib.sha256(self.settings.tenant_id.encode()).hexdigest(),
                "incarnation": identity(self.receipt) if self.receipt else None}

    def __call__(self, settings, deployment, messages, **kwargs):
        options = {k: v for k, v in kwargs.items() if k not in {"timeout", "max_retries"}}
        if deployment != self.model["deployment"] or options != self.policy["options"]:
            raise ValueError("Request differs from frozen run 2 policy")
        contract = self.contract(messages)
        key = canonical_hash(contract)
        maximum = self.policy.get("max_attempts", 1)
        if type(maximum) is not int or not 1 <= maximum <= 5:
            raise ValueError("Output-validation attempts must be bounded at 1 to 5")
        attempts = []
        for attempt in range(1, maximum + 1):
            envelope = self.capture(contract, key, attempt, messages, options, deployment)
            attempts.append(envelope)
            output = output_for_attempt(envelope, self.policy)
            # The frozen label list validates the interface, never correctness.
            # There is no gold label here, and valid wrong answers are not retried.
            if output.strip() in self.policy["labels"]:
                break
        self.responses[key] = attempts
        usages = [e.get("raw_response", {}).get("usage") or {} for e in attempts]
        totals = {}
        for field in ("prompt_tokens", "completion_tokens", "total_tokens"):
            counts = [usage.get(field) for usage in usages]
            totals[field] = sum(counts) if all(type(v) is int and v >= 0 for v in counts) else None
        return {"output": output, "latency_seconds": sum(e["latency_seconds"] for e in attempts),
                "request_id": attempts[-1]["request_id"], **totals}

    def capture(self, contract, key, attempt, messages, options, deployment):
        # Separate numbered attempts survive interruption. A resumed run replays
        # the same sequence and never replaces an inconvenient valid response.
        if attempt > 1:
            key += f"-attempt{attempt}"
        path = self.cache / (key + ".json")
        envelope = None
        if path.exists():
            envelope = json.loads(path.read_text(encoding="utf-8"))
            if envelope["contract"] != contract:
                raise ValueError("Cache contract differs")
            if envelope.get("state") in {"complete", "model_output_error"}:
                return envelope
            if envelope.get("state") != "rate_limited":
                raise RuntimeError("Saved transport outcome is incomplete or failed; reconcile before another request")
        rejected = envelope.get("transport_rejections", []) if envelope else []
        while True:
            if rejected and not rejected[-1].get("backoff_completed"):
                event = rejected[-1]
                wait_start = time.perf_counter()
                time.sleep(event["backoff_seconds"])
                event["wait_seconds"] = time.perf_counter() - wait_start
                event["backoff_completed"] = True
                envelope.update(transport_rejections=rejected)
                save(path, envelope)
            if self.receipt:
                current = ready_receipt(BASE_RECEIPT, self.settings)
                if identity(current) != identity(self.receipt):
                    raise ValueError("Base deployment incarnation changed")
                if (timestamp(current["delete_by"]) - datetime.now(UTC)).total_seconds() < 180:
                    raise ValueError("Base too near deletion deadline")
            # A crash or timeout after sending is an uncertain outcome, never
            # permission to repeat the same unrecorded generation on resume.
            envelope = {"contract": contract, "attempt": attempt, "captured_at": stamp(),
                        "state": "request_pending", "transport_rejections": rejected}
            save(path, envelope)
            start = time.perf_counter()
            try:
                time.sleep(TRANSPORT_POLICY["request_pacing_seconds"])
                response = self.client.chat.completions.create(model=deployment, messages=messages, **options)
            except Exception as error:
                duration = time.perf_counter() - start
                observed = error_receipt(error)
                if observed["status_code"] == 429:
                    delay = rate_limit_delay(error, len(rejected))
                    event = {"error": observed, "captured_at": stamp(), "request_seconds": duration,
                             "backoff_seconds": delay, "wait_seconds": 0, "backoff_completed": False}
                    rejected.append(event)
                    within_bound = (len(rejected) <= TRANSPORT_POLICY["max_429_retries_per_model_attempt"] and
                                    delay <= TRANSPORT_POLICY["max_retry_after_seconds"])
                    envelope.update(state="rate_limited" if within_bound else "failed_transport",
                                    error=observed, transport_rejections=rejected)
                    save(path, envelope)
                    if not within_bound:
                        raise RuntimeError("HTTP 429 retry bound exceeded; rejection retained") from error
                    continue
                diagnostic = generated_output_error(error)
                envelope.update(state="model_output_error" if diagnostic else "failed_transport",
                                error=observed, request_id=observed["request_id"],
                                response_seconds=duration,
                                latency_seconds=duration + sum(e["request_seconds"] + e["wait_seconds"] for e in rejected))
                if diagnostic:
                    envelope["model_output_error"] = {k: v for k, v in diagnostic.items() if k != "retry_policy"}
                save(path, envelope)
                if not diagnostic:
                    raise
                return envelope
            duration = time.perf_counter() - start
            envelope.update(state="complete", response_seconds=duration,
                            latency_seconds=duration + sum(e["request_seconds"] + e["wait_seconds"] for e in rejected),
                            request_id=getattr(response, "_request_id", None),
                            raw_response=response.model_dump(mode="json"))
            save(path, envelope)
            print(json.dumps({"response_saved": key, "deployment": deployment}), flush=True)
            return envelope

    def annotate(self, result):
        captures = []
        for row in result["rows"]:
            messages = [{"role": "system", "content": result["prompt"]}, {"role": "user", "content": row["input"]}]
            attempts = self.responses[canonical_hash(self.contract(messages))]
            envelope = attempts[-1]
            row["raw_output"] = (envelope["raw_response"]["choices"][0]["message"].get("content")
                                 if "raw_response" in envelope else None)
            captures.append({"record_id": row["id"], "attempts": attempts})
        return captures


def transport_summary(captures):
    attempts = [attempt for item in captures for attempt in item["attempts"]]
    completed = [attempt for attempt in attempts if "raw_response" in attempt]
    usage = {field: sum((a["raw_response"].get("usage") or {}).get(field) or 0 for a in completed)
             for field in ("prompt_tokens", "completion_tokens", "total_tokens")}
    rejected = sum(len(a.get("transport_rejections", [])) for a in attempts)
    return {"total_model_attempts": len(attempts), "completed_responses": len(completed),
            "parser_error_attempts": sum(a.get("state") == "model_output_error" for a in attempts),
            "rejected_429_requests": rejected, "total_http_requests": len(attempts) + rejected,
            "returned_usage_totals": usage,
            "unknown_usage_model_attempts": sum(not all(type((a.get("raw_response", {}).get("usage") or {}).get(k)) is int
                 for k in ("prompt_tokens", "completion_tokens", "total_tokens")) for a in attempts),
            "latency_basis": "All journalled request durations, pacing and completed 429 backoffs; excludes job downtime and any interrupted backoff duration."}


def report():
    from fsi_ft.evidence import build_evidence
    from fsi_ft.stats import paired_bootstrap
    base = read_json(RUN2 / "base.json")
    tuned = read_json(RUN2 / "tuned.json")
    policy = json.loads((RUN2 / "policy.json").read_text(encoding="utf-8"))
    policy_hash = canonical_hash(policy)
    for run in (base, tuned):
        if (run.get("policy_sha256") != policy_hash or run["inference_options"] != policy["options"] or
                run.get("transport_policy") != TRANSPORT_POLICY or
                run.get("transport_policy_sha256") != canonical_hash(TRANSPORT_POLICY) or
                run["test_set_sha256"] != policy["test_set_sha256"] or
                run["prompt_sha256"] != policy["prompt_sha256"] or len(run["rows"]) != 300 or
                run["output_validation_policy"]["max_attempts"] != policy["max_attempts"]):
            raise ValueError("Both runs must match the same frozen run 2 policy")
    receipt = json.loads((RUN2 / "managed-base-deployment.json").read_text(encoding="utf-8"))
    if receipt["status"] not in {"deleted", "already_absent"}:
        raise ValueError("Confirm GPU deletion before final report")
    cost = cost_snapshot(receipt, timestamp(receipt["deleted_at"]))
    cost.update(status="final lifetime estimate", final_lifetime_usd=cost["estimated_usd_through_snapshot"],
                deleted_at=receipt["deleted_at"], deletion_status=receipt["status"],
                deletion_receipt="managed-base-deployment.json")
    base["telemetry"]["dedicated_gpu_cost"] = cost
    save(RUN2 / "base.json", base)
    config = json.loads((EVIDENCE / "config.json").read_text(encoding="utf-8"))
    config["comparators"] = []
    config["training_accounting_source"] = "../training-summary.json"
    config["tuned_lineage_source"] = "../tuned-lineage.json"
    config["grader"] = {"output_validation_policy": policy,
                        "policy_sha256": policy_hash,
                        "transport_policy": TRANSPORT_POLICY,
                        "transport_policy_sha256": canonical_hash(TRANSPORT_POLICY),
                        "all_attempts_in_usage_and_latency": True}
    save(RUN2 / "config.json", config)
    manifest = build_evidence(RUN2 / "config.json", RUN2)
    # Show the first returned attempt beside the complete retry policy, so a
    # reader of either rendered format can see exactly what the policy changed.
    first = {}
    for role, run in (("base", base), ("tuned", tuned)):
        captures = read_json(RUN2 / (role + "-responses.json"))
        if len(captures) != len(run["rows"]) or [c["record_id"] for c in captures] != [r["id"] for r in run["rows"]]:
            raise ValueError("First-attempt disclosure requires the ordered full capture set")
        predictions = [output_for_attempt(c["attempts"][0], policy).strip() for c in captures]
        first[role] = {"correct": [int(p == row["gold"]) for p, row in zip(predictions, run["rows"], strict=True)],
                       "invalid": sum(p not in policy["labels"] for p in predictions)}
    first_ci = paired_bootstrap(first["base"]["correct"], first["tuned"]["correct"],
                                n_resamples=config.get("bootstrap_resamples", 2000), seed=config.get("seed", 42))
    final_ci = manifest["paired_intervals"]["accuracy"]

    def accuracy_cell(correct, invalid):
        return f"{correct}/300 ({correct / 3:.2f}%); {invalid} invalid"

    def interval_cell(ci):
        return f"{100 * ci['difference']:+.2f} pp [{100 * ci['ci_low']:+.2f}, {100 * ci['ci_high']:+.2f}]"

    comparison_rows = [
        ["Fresh first attempt", accuracy_cell(sum(first["base"]["correct"]), first["base"]["invalid"]),
         accuracy_cell(sum(first["tuned"]["correct"]), first["tuned"]["invalid"]), interval_cell(first_ci)],
        [f"Run 2, up to {policy['max_attempts']} attempts",
         accuracy_cell(sum(r["prediction"] == r["gold"] for r in base["rows"]),
                       sum(r["prediction"] not in policy["labels"] for r in base["rows"])),
         accuracy_cell(sum(r["prediction"] == r["gold"] for r in tuned["rows"]),
                       sum(r["prediction"] not in policy["labels"] for r in tuned["rows"])), interval_cell(final_ci)],
    ]
    columns = ["Evaluation policy", "Base accuracy; invalid outputs", "Tuned accuracy; invalid outputs",
               "Tuned minus base, paired 95% CI"]
    comparison_md = ("## First attempt and bounded retries\n\n| " + " | ".join(columns) + " |\n|---|---|---|---|\n" +
                     "\n".join("| " + " | ".join(row) + " |" for row in comparison_rows))
    comparison_html = ("<h2>First attempt and bounded retries</h2><table><thead><tr>" +
                       "".join(f"<th>{c}</th>" for c in columns) + "</tr></thead><tbody>" +
                       "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in comparison_rows) +
                       "</tbody></table>")
    comparison_limit = ("Both rows use the same 300 frozen pairs. The first-attempt row comes from the fresh audited "
                        "captures, not the historical run 1. The intervals describe an observed cross-serving difference; "
                        "weight identity remains unverified. This set was inspected during diagnosis, so it is not a new independent holdout.")
    preliminary = read_json(RUN2 / "pre-sdk-audit/tuned.json")
    preliminary_captures = read_json(RUN2 / "pre-sdk-audit/tuned-responses.json")
    preliminary_note = (f"The preliminary tuned capture recorded {sum(r['prediction'] == r['gold'] for r in preliminary['rows'])}"
                        f"/{len(preliminary['rows'])} correct, "
                        f"{sum(r['prediction'] not in policy['labels'] for r in preliminary['rows'])} invalid output, and "
                        f"{sum(len(c['attempts']) for c in preliminary_captures)} captured completion responses. "
                        "It was replaced for transport auditability before base scoring, not because of its accuracy. "
                        "Hidden SDK attempts in that preliminary capture and run 1 were not fully logged.")
    history_md = ("[Original run 1](../run1/README.md) and "
                  "[preliminary tuned disclosure](pre-sdk-audit/README.md) remain available. " + preliminary_note)
    history_html = ('<a href="../run1/README.md">Original run 1</a> and '
                    '<a href="pre-sdk-audit/README.md">preliminary tuned disclosure</a> remain available. ' + preliminary_note)
    # Keep the changed evaluation policy visible in both rendered entry points.
    note = (f"Run 2 uses the same frozen prompt and request options with at most {policy['max_attempts']} "
            "attempts per item. Only an invalid final label triggers a retry; the first valid label is accepted "
            "even if wrong. SDK retries are disabled. Recognized model-output parser errors consume an attempt. "
            "Every response and rejection is journalled. Missing usage stays unknown; all returned usage is retained. "
            f"Base model attempts: {base['transport_summary']['total_model_attempts']}; "
            f"tuned model attempts: {tuned['transport_summary']['total_model_attempts']}. "
            "This mitigates output reliability; it does not repair the underlying final-channel omission. "
            "Reported latency includes journalled HTTP 429 request durations and completed backoff waits; "
            "it excludes job downtime and any interrupted backoff duration.")
    path = RUN2 / "scorecard.md"
    introduction = (note + " [Frozen policy](policy.json).\n\n" + comparison_md + "\n\n" +
                    comparison_limit + "\n\n" + history_md)
    path.write_text(path.read_text(encoding="utf-8").replace("# Before/after scorecard", "# Run 2 before/after scorecard\n\n" + introduction, 1), encoding="utf-8")
    path = RUN2 / "scorecard.html"
    text = path.read_text(encoding="utf-8")
    text = text.replace("<h1>Before/after scorecard</h1>", "<h1>Run 2 before/after scorecard</h1>", 1)
    text = text.replace("</h1>", "</h1><p>" + note + ' <a href="policy.json">Frozen policy</a>.</p>' +
                        comparison_html + "<p>" + comparison_limit + "</p><p>" + history_html + "</p>", 1)
    path.write_text(text, encoding="utf-8")
    manifest_path = RUN2 / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for name in ("scorecard.md", "scorecard.html"):
        manifest["artifacts_sha256"][name] = hashlib.sha256((RUN2 / name).read_bytes()).hexdigest()
    manifest["output_validation_policy"] = {"base": base["output_validation_policy"], "tuned": tuned["output_validation_policy"]}
    manifest["transport_policy"] = TRANSPORT_POLICY
    manifest["transport_policy_sha256"] = canonical_hash(TRANSPORT_POLICY)
    manifest["transport_summary"] = {"base": base["transport_summary"], "tuned": tuned["transport_summary"]}
    save(manifest_path, manifest)
    print(json.dumps({"status": "report_complete"}), flush=True)


def verify_tuned():
    """Record the currently retained deployment's identity without changing it."""
    import httpx
    enabled()
    settings = Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    original = read_json(EVIDENCE / "tuned.json")
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)
    token = credential.get_token("https://management.azure.com/.default").token
    url = f"https://management.azure.com{settings.account_resource_id}/deployments/{original['deployment']}"
    response = httpx.get(url, params={"api-version": settings.arm_api_version},
                         headers={"Authorization": "Bearer " + token}, timeout=60)
    response.raise_for_status()
    value = response.json()
    model = value["properties"]["model"]
    matches = model["name"] == original["model_id"] and value["properties"]["provisioningState"] == "Succeeded"
    save(RUN2 / "tuned-deployment-check.json", {"observed_at": stamp(),
         "deployment": original["deployment"], "model": model, "matches_original_artifact": matches,
         "provisioning_state": value["properties"]["provisioningState"], "sku": value.get("sku"),
         "operation": "read-only ARM GET; deployment unchanged"}, settings)
    if not matches:
        raise ValueError("Retained tuned deployment differs from the recorded artifact")
    print(json.dumps({"tuned_artifact_matches": True}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["base", "tuned", "report", "verify-tuned"])
    parser.add_argument("--wait-ready-seconds", type=int, default=0,
                        help="Bounded wait for the base lifecycle job, at most 1800 seconds")
    args = parser.parse_args()
    if not 0 <= args.wait_ready_seconds <= 1800:
        parser.error("--wait-ready-seconds must be between 0 and 1800")
    if args.action == "report":
        report()
        return
    if args.action == "verify-tuned":
        verify_tuned()
        return
    enabled()
    frozen = verify_frozen_data()
    policy = json.loads((RUN2 / "policy.json").read_text(encoding="utf-8"))
    labels = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))
    prompt = (DATA / "prompt.txt").read_text(encoding="utf-8")
    records = read_jsonl(DATA / "test.jsonl")
    if policy["labels"] != labels or policy["prompt_sha256"] != canonical_hash(prompt) or policy["test_set_sha256"] != canonical_hash(records):
        raise ValueError("Run 2 policy differs from frozen inputs")
    if policy["output_format"] not in {"label", "json_label"}:
        raise ValueError("Unsupported run 2 output format")
    settings = Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    original = read_json(EVIDENCE / (args.action + ".json"))
    model = {key: original[key] for key in ("deployment", "model_id", "model_version", "base_model_id", "base_model_version")}
    receipt, price, hours, items = None, None, 0, None
    if args.action == "base":
        model["deployment"] = BASE_NAME
        managed_base.NAME, managed_base.MAX_ACCELERATORS = BASE_NAME, 1
        deadline = time.monotonic() + args.wait_ready_seconds
        while args.wait_ready_seconds:
            enabled()
            state = json.loads(BASE_RECEIPT.read_text(encoding="utf-8"))
            if state["status"] == "ready":
                break
            if state["status"] not in {"planned", "creating", "provisioning"} or time.monotonic() >= deadline:
                raise ValueError("Base did not become ready within the bounded wait")
            print(json.dumps({"waiting_for_base": state["status"]}), flush=True)
            time.sleep(15)
        receipt = ready_receipt(BASE_RECEIPT, settings)
    else:
        cost = original["telemetry"]["cost"]
        price, hours, items = cost["rate_card"], cost["hosting_hours"], cost["hosting_amortization_items"]
    with make_client(settings, timeout=120, max_retries=0,
                     credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)) as client:
        call = CapturedChat(settings, client, policy, model, LOCAL / "run2/responses-audited" / args.action, receipt)
        result = run_evaluation(settings, model["deployment"], records, prompt,
                                **{k: v for k, v in model.items() if k != "deployment"}, labels=labels,
                                dataset_type="benchmark", concurrency=2, timeout=120, max_retries=0,
                                chat_fn=call, chat_options=policy["options"], price=price,
                                hosting_hours=hours, amortization_items=items)
        captures = call.annotate(result)
    result["policy_sha256"] = canonical_hash(policy)
    result["transport_policy"] = deepcopy(TRANSPORT_POLICY)
    result["transport_policy_sha256"] = canonical_hash(TRANSPORT_POLICY)
    result["transport_summary"] = transport_summary(captures)
    result["output_validation_policy"] = {"max_attempts": policy["max_attempts"],
        "acceptance": "first final-content exact label from the frozen list, regardless of correctness",
        "total_model_calls": sum(len(item["attempts"]) for item in captures),
        "retried_items": sum(len(item["attempts"]) > 1 for item in captures),
        "all_attempts_in_token_and_latency_totals": True}
    result["frozen_file_sha256"] = {name: frozen["artifacts"][name]["sha256"] for name in ("test.jsonl", "prompt.txt", "labels.json")}
    if receipt:
        result["serving"] = {**original["serving"], "deployment_incarnation": identity(receipt),
                             "deployment_template": receipt["deployment"]["properties"]["deploymentTemplate"],
                             "receipt": "evidence/lab00/run2/managed-base-deployment.json"}
        result["telemetry"]["dedicated_gpu_cost"] = cost_snapshot(receipt, datetime.now(UTC))
    save(RUN2 / (args.action + "-responses.json"), captures, settings)
    from fsi_ft.artifacts import compress_json
    compress_json(RUN2 / (args.action + "-responses.json"), replace_existing=True)
    save(RUN2 / (args.action + ".json"), result, settings)
    print(json.dumps({"status": "complete", "run": args.action, "items": len(records),
                      "invalid_label_rate": result["metrics"]["invalid_label_rate"]}), flush=True)


if __name__ == "__main__":
    main()
