"""The service mirror must preserve scoring semantics and never repeat a POST."""
import copy
import json

import pytest

from labs.lab03_trackb import foundry_eval as evaluation
from labs.lab03d_claims import appetite


def fixture_rows(lab):
    runner = evaluation.runner
    cases = runner.load_cases(lab, ["test", "realistic"])
    calls = {}
    for case in cases:
        calls[case["id"], "extract"] = {"output": json.dumps(case["fields"])}
        calls[case["id"], "code"] = {"output": json.dumps({"code": case["gold_code"]})}
        if case["subtask"] == "submission":
            calls[case["id"], "appetite"] = {"output": json.dumps(appetite.reference(case["fields"]))}
    # Meaningful errors include invalid JSON, an illegal code, and an advisory
    # that contradicts the gold guideline. They remain in the denominator.
    calls[cases[0]["id"], "extract"]["output"] = "not valid JSON"
    calls[cases[1]["id"], "code"]["output"] = '{"code":"NOT_A_CODE"}'
    if lab == "3d":
        case = next(case for case in cases if case["subtask"] == "submission"
                    and appetite.reference(case["fields"])["recommendation"] != "manual_review")
        calls[case["id"], "appetite"]["output"] = '{"recommendation":"manual_review","reason_codes":["STANDARD_REVIEW"]}'
    return cases, runner.score_rows(cases, calls, lab)


@pytest.mark.parametrize("lab", ["3c", "3d"])
def test_projection_preserves_frozen_ticket_metric_with_invalid_outputs(lab):
    cases, rows = fixture_rows(lab)
    by_id = {case["id"]: case for case in cases}
    assert any(row["ticket_correct"] for row in rows)
    assert any(not row["ticket_correct"] for row in rows)
    for row in rows:
        # Full-ticket JSON equality would incorrectly count this extra
        # descriptive field. The documented predicate ignores it.
        row["ticket"]["display_only_note"] = "not part of the scored decision"
        item = evaluation.projected_item(lab, by_id[row["id"]], row)["item"]
        assert (item["response"] == item["ground_truth"]) is row["ticket_correct"]


def test_false_saved_success_is_rejected_instead_of_echoed_to_service():
    cases, rows = fixture_rows("3d")
    assert rows[0]["ticket_correct"] is False
    rows[0]["ticket_correct"] = True
    with pytest.raises(ValueError, match="Projection differs"):
        evaluation.projected_item("3d", cases[0], rows[0])


def test_changed_source_case_is_rejected_before_projection():
    cases, rows = fixture_rows("3c")
    altered = copy.deepcopy(cases[0])
    altered["input"] += " changed"
    with pytest.raises(ValueError, match="frozen source"):
        evaluation.projected_item("3c", altered, rows[0])


def test_definition_uses_only_deterministic_saved_string_check():
    payload = evaluation.definition_payload("3c", "test", {"series_id": "a" * 64,
        "contract_sha256": "b" * 64, "projector_sha256": "c" * 64})
    assert payload["testing_criteria"] == [{"type": "string_check", "name": "ticket_exact",
        "input": "{{item.response}}", "reference": "{{item.ground_truth}}", "operation": "eq"}]
    assert "model" not in evaluation.canonical(payload)


def test_post_journal_resumes_recorded_response_without_new_request(tmp_path):
    calls = []
    def request(method, path, payload):
        calls.append((method, path, payload))
        return {"id": "eval_test"}
    payload = {"name": "same"}
    first = evaluation.post_once(request, tmp_path, "definition", "/evals", payload)
    second = evaluation.post_once(request, tmp_path, "definition", "/evals", payload)
    assert first == second == {"id": "eval_test"}
    assert len(calls) == 1
    with pytest.raises(ValueError, match="different inputs"):
        evaluation.post_once(request, tmp_path, "definition", "/evals", {"name": "changed"})
    assert len(calls) == 1


def test_ambiguous_post_failure_is_never_retried(tmp_path):
    attempts = []
    def request(*args):
        attempts.append(args)
        raise TimeoutError("response lost after send")
    with pytest.raises(TimeoutError):
        evaluation.post_once(request, tmp_path, "definition", "/evals", {"name": "x"})
    with pytest.raises(RuntimeError, match="uncertain"):
        evaluation.post_once(request, tmp_path, "definition", "/evals", {"name": "x"})
    assert len(attempts) == 1


def test_public_receipt_omits_encoded_scope_and_creator_details():
    value = {"id": "evalrun_test", "eval_id": "eval_test", "status": "completed",
             "report_url": "https://ai.azure.com/nextgen/r/private-encoded-scope/build/evaluations/x",
             "created_by": "private@example.invalid", "data_source": {"content": "source documents"},
             "per_model_usage": []}
    result = evaluation.public_response(value)
    text = evaluation.canonical(result)
    assert "private" not in text.replace("report_url_in_private_journal", "")
    assert "source documents" not in text
    assert result["report_url_in_private_journal"] is True
    assert result["model_usage_present"] is False


@pytest.mark.parametrize("changed", [{"failed": 2}, {"skipped": 1}, {"errored": 1}, {"total": 4}])
def test_service_count_drift_never_passes(changed):
    expected = {"total": 3, "passed": 2, "failed": 1, "errored": 0, "skipped": 0}
    value = {"status": "completed", "result_counts": {**expected, **changed}, "per_model_usage": []}
    with pytest.raises(ValueError, match="counts differ"):
        evaluation.check_counts(value, expected)


def test_unexpected_model_usage_is_rejected():
    expected = {"total": 1, "passed": 1, "failed": 0, "errored": 0, "skipped": 0}
    with pytest.raises(RuntimeError, match="model usage"):
        evaluation.check_counts({"status": "completed", "result_counts": expected,
                                 "per_model_usage": [{"model_name": "unexpected"}]}, expected)


def test_definition_drift_is_rejected_before_submitting_saved_responses():
    expected = evaluation.definition_payload("3d", "test", {"series_id": "a" * 64,
        "contract_sha256": "b" * 64, "projector_sha256": "c" * 64})
    altered = copy.deepcopy(expected)
    altered["testing_criteria"][0]["operation"] = "ne"
    with pytest.raises(ValueError, match="definition differs"):
        evaluation.check_definition(altered, expected)


def test_matching_counts_do_not_hide_different_service_dataset():
    content = [{"item": {"item_id": "one", "response": "x", "ground_truth": "x"}}]
    value = {"id": "evalrun_one", "eval_id": "eval_one", "data_source": {
        "type": "jsonl", "source": {"type": "file_content", "content": content}}}
    sha = evaluation.digest(content)
    evaluation.check_run_source(value, eval_id="eval_one", run_id="evalrun_one", dataset_sha256=sha)
    value["data_source"]["source"]["content"][0]["item"]["response"] = "changed"
    with pytest.raises(ValueError, match="dataset differs"):
        evaluation.check_run_source(value, eval_id="eval_one", run_id="evalrun_one", dataset_sha256=sha)


def test_other_service_run_is_rejected():
    with pytest.raises(ValueError, match="another evaluation run"):
        evaluation.check_run_source({"id": "wrong", "eval_id": "eval_one"},
                                    eval_id="eval_one", run_id="evalrun_one", dataset_sha256="unused")
