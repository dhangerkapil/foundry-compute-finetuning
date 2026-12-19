"""Independent, stdlib-only check of Run 2 captures against the frozen data.

This makes no network calls and imports neither the scoring runner nor its
summary helpers. Run after final report generation to bind final source bytes.
"""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

from fsi_ft.artifacts import content_sha256, read_json


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/lab00"
RUN = ROOT / "evidence/lab00/run2"
TOKEN_FIELDS = ("prompt_tokens", "completion_tokens", "total_tokens")
RESULT_FIELDS = {"prediction", "raw_output", "confidence", "latency_seconds", "prompt_tokens",
                 "completion_tokens", "total_tokens", "request_id", "code_result"}


def read(path):
    return read_json(path)


def canonical_hash(value):
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False,
                         separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def require(condition, description):
    if not condition:
        raise ValueError(description)


def nonnegative_number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def audit():
    policy = read(RUN / "policy.json")
    frozen = [json.loads(line) for line in (DATA / "test.jsonl").read_text(encoding="utf-8").splitlines()]
    prompt = (DATA / "prompt.txt").read_text(encoding="utf-8")
    labels = read(DATA / "labels.json")
    policy_hash = canonical_hash(policy)
    require(len(frozen) == 300 and len({r["id"] for r in frozen}) == 300, "Frozen 300-item ID set")
    require(policy["labels"] == labels and policy["output_format"] == "label", "Frozen label contract")
    require(policy["prompt_sha256"] == canonical_hash(prompt), "Policy prompt hash")
    require(policy["test_set_sha256"] == canonical_hash(frozen), "Policy test hash")
    require(policy["options"] == {"max_completion_tokens": 2048} and policy["max_attempts"] == 5,
            "Unchanged body and five-attempt policy")
    sources = [Path(__file__), ROOT / "labs/lab00/evaluate_run2.py",
               ROOT / "harness/fsi_ft/artifacts.py", RUN / "policy.json",
               DATA / "prompt.txt", DATA / "test.jsonl", DATA / "labels.json"]
    findings, policies = {}, []
    for role in ("base", "tuned"):
        path, capture_path = RUN / (role + ".json"), RUN / (role + "-responses.json")
        sources.extend((path, capture_path))
        run, captures = read(path), read(capture_path)
        require(len(run["rows"]) == len(captures) == 300, role + " paired count")
        require([r["id"] for r in run["rows"]] == [r["id"] for r in frozen] ==
                [c["record_id"] for c in captures], role + " ordered frozen IDs")
        require(run["policy_sha256"] == policy_hash, role + " policy hash")
        require(run["test_set_sha256"] == canonical_hash(frozen) and
                run["prompt_sha256"] == canonical_hash(prompt), role + " canonical hashes")
        require(run["labels"] == labels and run["prompt"] == prompt and
                run["inference_options"] == policy["options"], role + " prompt, labels and body")
        transport = run["transport_policy"]
        policies.append(transport)
        require(run["transport_policy_sha256"] == canonical_hash(transport), role + " transport hash")
        require(transport["sdk_max_retries"] == 0 and transport["concurrency"] == 2 and
                transport["max_429_retries_per_model_attempt"] == 8 and
                transport["max_retry_after_seconds"] == 60, role + " audited transport bounds")
        states, histogram, finishes, tokens = Counter(), Counter(), Counter(), Counter()
        rejected_count = unknown_rows = unknown_attempts = completed = invalid = correct = 0
        initially_invalid = initially_correct = valid_wrong_after_retry = 0
        for expected, row, capture in zip(frozen, run["rows"], captures, strict=True):
            require({k: v for k, v in row.items() if k not in RESULT_FIELDS} == expected,
                    role + " exact frozen record")
            attempts = capture["attempts"]
            histogram[len(attempts)] += 1
            require(1 <= len(attempts) <= policy["max_attempts"], role + " bounded attempts")
            outputs, usages, latency = [], [], 0.0
            for index, attempt in enumerate(attempts, 1):
                require(attempt["attempt"] == index, role + " sequential attempts")
                contract = attempt["contract"]
                states[attempt["state"]] += 1
                require(contract["options"] == policy["options"] and
                        contract["policy_sha256"] == policy_hash and
                        contract["transport_policy"] == transport, role + " attempt policies")
                require(all(contract[k] == run[k] for k in ("deployment", "model_id", "model_version")),
                        role + " model identity")
                require(contract["messages"] == [{"role": "system", "content": prompt},
                        {"role": "user", "content": row["input"]}], role + " exact request messages")
                require(contract["incarnation"] == (run.get("serving") or {}).get("deployment_incarnation"),
                        role + " deployment incarnation")
                rejected = attempt["transport_rejections"]
                rejected_count += len(rejected)
                require(len(rejected) <= transport["max_429_retries_per_model_attempt"], role + " 429 bound")
                for rejection in rejected:
                    require(rejection["error"]["status_code"] == 429 and
                            rejection["backoff_completed"] is True, role + " rejection receipt")
                    require(0 <= rejection["backoff_seconds"] <= transport["max_retry_after_seconds"],
                            role + " backoff bound")
                    require(nonnegative_number(rejection["request_seconds"]) and
                            nonnegative_number(rejection["wait_seconds"]), role + " rejection durations")
                require(nonnegative_number(attempt["response_seconds"]) and
                        nonnegative_number(attempt["latency_seconds"]), role + " response durations")
                require(math.isclose(attempt["latency_seconds"], attempt["response_seconds"] +
                        sum(r["request_seconds"] + r["wait_seconds"] for r in rejected)),
                        role + " rejection-inclusive latency")
                latency += attempt["latency_seconds"]
                if attempt["state"] == "complete":
                    completed += 1
                    raw = attempt["raw_response"]
                    require(len(raw["choices"]) == 1, role + " one choice")
                    content = raw["choices"][0]["message"].get("content")
                    require(content is None or isinstance(content, str), role + " text final content")
                    outputs.append((content or "").strip())
                    usage = raw.get("usage") or {}
                    usages.append(usage)
                    finishes[raw["choices"][0]["finish_reason"]] += 1
                    for field in TOKEN_FIELDS:
                        value = usage.get(field)
                        require(value is None or type(value) is int and value >= 0, role + " usage type")
                        if type(value) is int:
                            tokens[field] += value
                else:
                    require(attempt["state"] == "model_output_error" and "raw_response" not in attempt,
                            role + " actual error envelope, no fabricated choices")
                    require(attempt["error"]["status_code"] == 500, role + " parser error status")
                    body = attempt["error"]["body"]
                    body = body.get("error", body)
                    detail = json.loads(body["message"])["error"]
                    require(detail["type"] == "InternalServerError" and detail["code"] == 500,
                            role + " parser error type")
                    message = detail["message"]
                    require(message == "Unknown role: assistant<|channel|>commentary" or
                            message.startswith('unexpected tokens remaining in message header: Some("<|constrain|>')
                            and message.endswith('\")'), role + " recognized parser error only")
                    outputs.append("")
                    usages.append({})
                unknown_attempts += any(type(usages[-1].get(k)) is not int for k in TOKEN_FIELDS)
            require(all(p not in labels for p in outputs[:-1]), role + " first-valid stopping")
            require(outputs[-1] in labels or len(attempts) == policy["max_attempts"], role + " exhaustion")
            require(row["prediction"] == outputs[-1], role + " selected final prediction")
            final = attempts[-1]
            raw_output = (final["raw_response"]["choices"][0]["message"].get("content")
                          if "raw_response" in final else None)
            require(row["raw_output"] == raw_output, role + " unmodified final content")
            require(math.isclose(row["latency_seconds"], latency), role + " aggregate latency")
            for field in TOKEN_FIELDS:
                counts = [u.get(field) for u in usages]
                total = sum(counts) if all(type(v) is int and v >= 0 for v in counts) else None
                require(row[field] == total, role + " aggregate usage including unknowns")
            unknown_rows += any(any(type(u.get(k)) is not int for k in TOKEN_FIELDS) for u in usages)
            initially_invalid += outputs[0] not in labels
            initially_correct += outputs[0] == row["gold"]
            invalid += row["prediction"] not in labels
            correct += row["prediction"] == row["gold"]
            valid_wrong_after_retry += (len(attempts) > 1 and row["prediction"] in labels and
                                        row["prediction"] != row["gold"])
        model_attempts = sum(k * v for k, v in histogram.items())
        require(run["metrics"]["accuracy"] == correct / 300 and
                run["metrics"]["invalid_label_rate"] == invalid / 300, role + " scored accuracy and validity")
        summary = run["transport_summary"]
        require(summary["total_model_attempts"] == model_attempts and
                summary["completed_responses"] == completed and
                summary["parser_error_attempts"] == states["model_output_error"] and
                summary["rejected_429_requests"] == rejected_count and
                summary["total_http_requests"] == model_attempts + rejected_count and
                summary["unknown_usage_model_attempts"] == unknown_attempts and
                summary["returned_usage_totals"] == {k: tokens[k] for k in TOKEN_FIELDS},
                role + " published transport summary")
        output_policy = run["output_validation_policy"]
        require(output_policy["total_model_calls"] == model_attempts and
                output_policy["retried_items"] == 300 - histogram[1], role + " published retry counts")
        findings[role] = {"items": 300, "correct": correct, "invalid": invalid,
            "first_attempt_correct": initially_correct, "first_attempt_invalid": initially_invalid,
            "attempt_histogram": dict(sorted(histogram.items())), "model_attempts": model_attempts,
            "completed_responses": completed, "transport_states": dict(states),
            "rejected_429_requests": rejected_count, "unknown_usage_rows": unknown_rows,
            "unknown_usage_model_attempts": unknown_attempts, "returned_usage_totals": dict(tokens),
            "finish_reasons": dict(finishes), "valid_wrong_labels_accepted_after_retry": valid_wrong_after_retry}
    require(policies[0] == policies[1], "Equal base/tuned transport policy")
    return {"status": "passed", "audited_at": datetime.now(timezone.utc).isoformat(),
            "method": "Independent stdlib-only reconstruction; no scoring-runner or summary-helper imports",
            "policy_sha256": policy_hash, "prompt_sha256": canonical_hash(prompt),
            "test_set_sha256": canonical_hash(frozen), "transport_policy_sha256": canonical_hash(policies[0]),
            "results": findings, "material_findings": [],
            "scope": "Final audited capture-to-score pairing, first-valid stopping, exact requests, usage and latency. Does not establish weight identity or independent holdout performance after diagnosis.",
            # Keep logical paths and original-byte hashes valid after lossless gzip storage.
            "source_sha256": {p.relative_to(ROOT).as_posix(): content_sha256(p)
                              for p in sources}}


if __name__ == "__main__":
    result = audit()
    output = RUN / "independent-audit.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": result["status"], "results": result["results"]}, indent=2))
