"""Offline reproduction of T72 diagnostics, retry audit and paired comparison."""
import argparse
from collections import Counter
import json
import math
from statistics import median

from fsi_ft.artifacts import content_sha256, read_json
from fsi_ft.evaluate import canonical_hash
from fsi_ft.evidence import _validate_run
from fsi_ft.stats import paired_bootstrap
from .evaluate_run2 import final_output, output_for_attempt, transport_summary, TRANSPORT_POLICY
from .run_cloud import DATA, EVIDENCE, save


def read(path):
    return read_json(path)


def response_mechanisms(captures, labels):
    """Cross-tab final validity with separate reasoning for first/all attempts."""
    result = {}
    for scope, attempts in (("first_attempt", [c["attempts"][0] for c in captures]),
                            ("all_completed_attempts", [a for c in captures for a in c["attempts"]])):
        cells, finishes, token_groups = Counter(), Counter(), {}
        output_errors = 0
        no_channels = []
        for attempt in attempts:
            if attempt.get("state") == "model_output_error":
                output_errors += 1
                continue
            raw = attempt["raw_response"]
            choice = raw["choices"][0]
            msg = choice["message"]
            content = (msg.get("content") or "").strip()
            state = "empty" if not content else "valid" if content in labels else "invalid_text_or_label"
            reasoning = bool(msg.get("reasoning") or msg.get("reasoning_content"))
            cells[f"reasoning={reasoning};final={state}"] += 1
            finishes[str(choice.get("finish_reason"))] += 1
            tokens = (raw.get("usage") or {}).get("completion_tokens")
            if type(tokens) is int:
                token_groups.setdefault(state, []).append(tokens)
            if not content and not reasoning:
                no_channels.append({"response_id": raw.get("id"), "finish_reason": choice.get("finish_reason"),
                                    "completion_tokens": tokens, "refusal": msg.get("refusal")})
        result[scope] = {"model_attempts": len(attempts), "completed_responses": len(attempts) - output_errors,
            "service_output_parser_errors": output_errors, "reasoning_final_cross_tab": dict(cells),
            "finish_reasons": dict(finishes),
            "median_completion_tokens_by_final_state": {k: median(v) for k, v in token_groups.items()},
            "no_content_no_reasoning": {"count": len(no_channels), "cause": "UNVERIFIED separate loss path", "responses": no_channels}}
    return result


def diagnostics():
    labels = read(DATA / "labels.json")
    original = read(EVIDENCE / "tuned.json")
    invalid = {r["id"] for r in original["rows"] if r["prediction"] not in labels}
    modes = {}
    for mode in ("original", "low", "schema"):
        path = EVIDENCE / "diagnosis" / (mode + "-settings-responses.json")
        data = read(path)
        responses = data["responses"]
        assert len(responses) == 44 and {r["record_id"] for r in responses} == invalid
        policy = {"output_format": "json_label" if mode == "schema" else "label", "labels": labels}
        empty, details = [], []
        for item in responses:
            raw = item["raw_response"]
            choice = raw["choices"][0]
            message = choice["message"]
            if not message.get("content"):
                empty.append(item["record_id"])
                details.append({"id": item["record_id"], "finish_reason": choice["finish_reason"],
                    "completion_tokens": raw["usage"]["completion_tokens"],
                    "has_reasoning": bool(message.get("reasoning") or message.get("reasoning_content")),
                    "refusal": message.get("refusal")})
        modes[mode] = {"items": len(responses), "options": data["options"],
            "empty_final": len(empty), "empty_final_details": details,
            "invalid_final": sum(final_output(r["raw_response"], policy).strip() not in labels for r in responses),
            "finish_reasons": dict(Counter(r["raw_response"]["choices"][0]["finish_reason"] for r in responses)),
            "prompt_tokens": sum(r["raw_response"]["usage"]["prompt_tokens"] for r in responses),
            "completion_tokens": sum(r["raw_response"]["usage"]["completion_tokens"] for r in responses),
            "source_sha256": content_sha256(path)}
    summary = {"original_invalid_ids": sorted(invalid), "diagnostics": modes,
        "unsupported_none": read(EVIDENCE / "diagnosis/none-settings-error.json"),
        "observed_cause": "Intermittent missing final content despite normal stop; reasoning often present in its own field. Other responses include explanatory text or unsupported labels.",
        "historical_limit": "Run 1 omitted finish/reasoning diagnostics. Re-query demonstrates the mechanism, not the exact cause of every historical failure. Underlying training-versus-service cause remains unverified. The original/low/schema diagnostic capture client used max_retries=2, and SDK transport retries were not individually logged. Hidden resampling cannot be ruled out; these diagnostic counts describe captured returned responses, not all model attempts.",
        "selection": "Format validity only; diagnostic accuracy was not used to choose the run 2 policy."}
    save(EVIDENCE / "diagnosis/summary.json", summary)
    return summary


def compare():
    directory = EVIDENCE / "run2"
    policy = read(directory / "policy.json")
    digest = canonical_hash(policy)
    labels = policy["labels"]
    run2 = {}
    sources = {}
    for role in ("base", "tuned"):
        path = directory / (role + ".json")
        run = read(path)
        _validate_run(run)
        captures = read(directory / (role + "-responses.json"))
        assert len(run["rows"]) == len(captures) == 300
        assert run["policy_sha256"] == digest
        assert run["transport_policy"] == TRANSPORT_POLICY
        assert run["transport_policy_sha256"] == canonical_hash(TRANSPORT_POLICY)
        assert run["inference_options"] == policy["options"]
        assert run["prompt_sha256"] == policy["prompt_sha256"]
        assert run["test_set_sha256"] == policy["test_set_sha256"]
        counts, first_invalid, first_correctness = [], 0, []
        for row, capture in zip(run["rows"], captures, strict=True):
            assert row["id"] == capture["record_id"]
            attempts = capture["attempts"]
            assert 1 <= len(attempts) <= policy["max_attempts"]
            expected_messages = [{"role": "system", "content": run["prompt"]}, {"role": "user", "content": row["input"]}]
            for number, attempt in enumerate(attempts, start=1):
                assert attempt["attempt"] == number
                assert attempt["contract"]["messages"] == expected_messages
                assert attempt["contract"]["policy_sha256"] == digest
                assert attempt["contract"]["options"] == policy["options"]
                assert attempt["contract"]["transport_policy"] == TRANSPORT_POLICY
                for field in ("deployment", "model_id", "model_version"):
                    assert attempt["contract"][field] == run[field]
                assert attempt["contract"]["incarnation"] == run.get("serving", {}).get("deployment_incarnation")
            predictions = [output_for_attempt(a, policy).strip() for a in attempts]
            assert all(p not in labels for p in predictions[:-1])
            assert predictions[-1] in labels or len(attempts) == policy["max_attempts"]
            assert row["prediction"] == predictions[-1]
            last_raw = attempts[-1].get("raw_response")
            assert row["raw_output"] == (last_raw["choices"][0]["message"].get("content") if last_raw else None)
            for field in ("prompt_tokens", "completion_tokens", "total_tokens"):
                values = [(a.get("raw_response", {}).get("usage") or {}).get(field) for a in attempts]
                expected = sum(values) if all(type(v) is int for v in values) else None
                assert row[field] == expected
            assert math.isclose(row["latency_seconds"], sum(a["latency_seconds"] for a in attempts))
            counts.append(len(attempts))
            first_invalid += predictions[0] not in labels
            first_correctness.append(int(predictions[0] == row["gold"]))
        run2[role] = {"run": run, "attempts_histogram": dict(Counter(counts)),
                      "calls": sum(counts), "initial_invalid": first_invalid,
                      "first_correct": sum(first_correctness), "first_correctness": first_correctness,
                      "residual_invalid": sum(r["prediction"] not in labels for r in run["rows"])}
        run2[role]["response_mechanisms"] = response_mechanisms(captures, labels)
        assert run["transport_summary"] == transport_summary(captures)
        run2[role]["transport_summary"] = transport_summary(captures)
        assert run["output_validation_policy"]["total_model_calls"] == sum(counts)
        assert run["output_validation_policy"]["retried_items"] == sum(n > 1 for n in counts)
        assert run["output_validation_policy"]["max_attempts"] == policy["max_attempts"]
        assert run["output_validation_policy"]["all_attempts_in_token_and_latency_totals"] is True
        for source in (path, directory / (role + "-responses.json")):
            sources[source.relative_to(EVIDENCE).as_posix()] = content_sha256(source)
    archived = read(EVIDENCE / "run1/source-hashes.json")
    assert all(content_sha256(EVIDENCE / name) == value for name, value in archived.items())
    comparison = {}
    for name, base, tuned in (("run1", read(EVIDENCE / "base.json"), read(EVIDENCE / "tuned.json")),
                              ("run2", run2["base"]["run"], run2["tuned"]["run"])):
        _validate_run(base)
        _validate_run(tuned)
        assert [r["id"] for r in base["rows"]] == [r["id"] for r in tuned["rows"]]
        assert base["test_set_sha256"] == tuned["test_set_sha256"] == policy["test_set_sha256"]
        correct = [[int(r["gold"] == r["prediction"]) for r in run["rows"]] for run in (base, tuned)]
        ci = paired_bootstrap(*correct, n_resamples=2000, seed=42)
        comparison[name] = {"n": 300, "base_correct": sum(correct[0]), "tuned_correct": sum(correct[1]),
            "base_invalid": sum(r["prediction"] not in labels for r in base["rows"]),
            "tuned_invalid": sum(r["prediction"] not in labels for r in tuned["rows"]),
            "paired_accuracy": ci}
        manifest = read((EVIDENCE if name == "run1" else directory) / "manifest.json")
        for field in ("difference", "ci_low", "ci_high"):
            assert math.isclose(ci[field], manifest["paired_intervals"]["accuracy"][field])
    comparison["first_attempt"] = {"n": 300,
        "base_correct": run2["base"]["first_correct"], "tuned_correct": run2["tuned"]["first_correct"],
        "base_invalid": run2["base"]["initial_invalid"], "tuned_invalid": run2["tuned"]["initial_invalid"],
        "paired_accuracy": paired_bootstrap(run2["base"]["first_correctness"], run2["tuned"]["first_correctness"], n_resamples=2000, seed=42),
        "note": "Fresh one-shot replication from the first response on every item, including invalid answers. It separates stochastic run variation from the output-validation retry effect."}
    preliminary_path = directory / "pre-sdk-audit/tuned.json"
    preliminary = read(preliminary_path)
    _validate_run(preliminary)
    assert preliminary["test_set_sha256"] == policy["test_set_sha256"]
    assert preliminary["prompt_sha256"] == policy["prompt_sha256"]
    preliminary_sha256 = content_sha256(preliminary_path)
    preliminary_source = preliminary_path.relative_to(EVIDENCE).as_posix()
    sources[preliminary_source] = preliminary_sha256
    comparison["superseded_preliminary_tuned"] = {
        "n": len(preliminary["rows"]),
        "correct": sum(r["prediction"] == r["gold"] for r in preliminary["rows"]),
        "invalid": sum(r["prediction"] not in labels for r in preliminary["rows"]),
        "completed_model_calls": preliminary["output_validation_policy"]["total_model_calls"],
        "source": preliminary_source,
        "source_sha256": preliminary_sha256,
        "reason_replaced": "Superseded to make transport attempts auditable, before any base scoring. Replacement was not selected for accuracy.",
        "call_count_limit": "Counts captured completed responses only. SDK transport retries were not individually logged, so hidden resampling cannot be ruled out."}
    comparison["retry_audit"] = {role: {k: v for k, v in data.items() if k not in {"run", "first_correctness"}} for role, data in run2.items()}
    comparison["policy_sha256"] = digest
    comparison["transport_policy_sha256"] = canonical_hash(TRANSPORT_POLICY)
    comparison["source_sha256"] = sources
    comparison["run1_files_unchanged"] = len(archived)
    comparison["scope"] = "Observed cross-serving comparison. Weight identity is UNVERIFIED; runtime and quantization may differ. Run 2 measures a changed output-validation policy, not a newly trained model."
    save(EVIDENCE / "run-comparison.json", comparison)
    print(json.dumps({k: comparison[k] for k in ("run1", "first_attempt", "run2", "retry_audit")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnosis-only", action="store_true")
    args = parser.parse_args()
    diagnostics()
    if not args.diagnosis_only:
        compare()
