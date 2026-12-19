"""Q66 strict sensitivity uses original archives without changing selection."""
from copy import deepcopy
import json

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2 import evaluate, scoped_sensitivity as sensitivity


def save(root, name, value):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def archive_world(root):
    plan = {"task": "T78", "id": "sensitivity-fixture", "schema_version": 1,
            "samples_per_item": 1, "splits": ["realistic"], "sources": sensitivity.scoring_sources(),
            "packs": {"a-extract": {"options": {"reasoning_effort": "medium", "max_completion_tokens": 8192},
                "models": {role: {"deployment": "fixture-" + role, "identity": {"role": role}}
                           for role in sensitivity.ROLES}}}}
    plan_path = save(root, "evidence/round2/scoped/sensitivity-fixture/plan.json", plan)
    save(root, "evidence/round2/o20-metric-clarification.json", {
        "id": "Q66", "task": "T78", "status": "answered", "answered_by": "copilot",
        "answer": "Confirmed. It does not change the frozen pre-registered field F1 scorer. Secondary is never used for selection."})
    spec = plan["packs"]["a-extract"]
    for role in sensitivity.ROLES:
        raw, rows = [], []
        for index in range(20):
            record = {"id": f"fixture-{index}", "pack": "a-extract", "split": "realistic",
                      "source_sha256": "a" * 64, "subtask": "fixture", "difficulty": "fixture",
                      "messages": [{"role": "system", "content": "Return JSON."}, {"role": "user", "content": str(index)}],
                      "gold": {"amount": 1, "currency": "USD"},
                      "schema": {"type": "object", "additionalProperties": False,
                                 "required": ["amount", "currency"], "properties": {
                                     "amount": {"type": "number"}, "currency": {"type": "string"}}}}
            contract = {"plan_sha256": canonical_hash(plan), "pack": "a-extract", "role": role,
                        "split": "realistic", "record_id": record["id"], "source_sha256": record["source_sha256"],
                        "messages": record["messages"], "options": spec["options"],
                        "deployment": spec["models"][role]["deployment"],
                        "identity_sha256": canonical_hash(spec["models"][role]["identity"])}
            output = ({"amount": 1, "currency": "GBP"} if role == "base" else
                      {"amount": 1, "currency": "USD", "unexpected": "asserted"})
            response = {"sample_id": canonical_hash(contract), "output": json.dumps(output), "error": None}
            if role == "round2" and index == 18:
                response["output"] = ""
            if role == "round2" and index == 19:
                response["error"] = "fixture request failure"
            raw.append({"contract": contract, "request_sha256": canonical_hash(contract),
                        "response": response, "response_sha256": canonical_hash(response)})
            rows.append(evaluate.score_samples(record, [response], "extract"))
        result = {"schema_version": 1, "task": "T78", "complete": True, "plan_sha256": canonical_hash(plan),
                  "pack": "a-extract", "role": role, "split": "realistic", "options": spec["options"],
                  "identity": spec["models"][role]["identity"], "rows": rows,
                  "rows_sha256": canonical_hash(rows), "raw_sha256": canonical_hash(raw)}
        folder = f"evidence/round2/scoped/{plan['id']}/a-extract/{role}/realistic/"
        save(root, folder + "raw.json", raw)
        save(root, folder + "result.json", result)
    return plan, plan_path.relative_to(root).as_posix()


def test_invalid_field_credit_removed_with_fp_fn_and_empty_errors_retained(tmp_path, monkeypatch):
    _, plan_path = archive_world(tmp_path)
    def refuse_loader(*args, **kwargs):
        raise AssertionError("Sensitivity must never load a source dataset")
    monkeypatch.setattr(evaluate, "load_records", refuse_loader)
    before = {path: path.read_bytes() for path in tmp_path.rglob("*.json")}
    receipt = sensitivity.build(plan_path, root=tmp_path)
    cell = receipt["cells"][0]
    assert receipt["reporting_only"] is True and receipt["selection_use"] is False
    assert cell["primary"]["round2"]["field_f1"] > cell["primary"]["base"]["field_f1"]
    assert cell["base"]["strict_field_f1"] == .5
    assert cell["round2"]["strict_field_f1"] == 0
    assert cell["round2"]["counts"] == {"tp": 0, "fp": 54, "fn": 40}
    assert {key: cell["round2"][key] for key in ("invalid_n", "empty_n", "request_error_n")} == {
        "invalid_n": 20, "empty_n": 1, "request_error_n": 1}
    assert cell["disagrees_with_primary"] == {"sign": True, "significance": False}
    ci = cell["comparison"]["strict_field_f1"]
    assert (ci["n_resamples"], ci["confidence"], ci["seed"]) == (2000, .95, 42)
    assert sensitivity.check(receipt, root=tmp_path) == receipt
    assert before == {path: path.read_bytes() for path in before}


def test_strict_count_gold_support_preserves_unknown_and_null_convention():
    schema = {"type": "object", "additionalProperties": False, "properties": {
        "known": {"type": "string"}, "unknown": {"type": "string"}, "absent": {"type": "null"}}}
    record = {"gold": {"known": "yes", "unknown": "UNKNOWN", "absent": None}, "schema": schema}
    row = evaluate.score_samples(record, [{"sample_id": "fixture", "output":
        '{"known":"yes","unknown":"UNKNOWN","absent":null,"extra":"wrong"}'}], "extract")
    assert row["counts"]["tp"] == 1 and row["invalid"]
    assert sensitivity.strict_counts(row) == {"tp": 0, "fp": 2, "fn": 1}


@pytest.mark.parametrize("field,replacement", [("gold", {"amount": 2, "currency": "USD"}),
                                                ("source_sha256", "b" * 64),
                                                ("messages", [{"role": "user", "content": "different prompt"}])])
def test_rehashed_but_unpaired_source_gold_or_prompt_is_rejected(tmp_path, field, replacement):
    _, plan_path = archive_world(tmp_path)
    folder = tmp_path / "evidence/round2/scoped/sensitivity-fixture/a-extract/round2/realistic"
    result, raw = sensitivity.read(folder / "result.json"), sensitivity.read(folder / "raw.json")
    # Keep this capture internally consistent, including every original hash.
    # The cross-role identity check must still reject a different paired item.
    for index, row in enumerate(result["rows"]):
        row[field] = deepcopy(replacement)
        if field in {"source_sha256", "messages"}:
            raw[index]["contract"][field] = deepcopy(replacement)
            request_sha = canonical_hash(raw[index]["contract"])
            raw[index]["request_sha256"] = request_sha
            raw[index]["response"]["sample_id"] = request_sha
            raw[index]["response_sha256"] = canonical_hash(raw[index]["response"])
        result["rows"][index] = evaluate.score_samples(row, [raw[index]["response"]], "extract")
    result["rows_sha256"], result["raw_sha256"] = canonical_hash(result["rows"]), canonical_hash(raw)
    save(folder, "raw.json", raw)
    save(folder, "result.json", result)
    with pytest.raises(ValueError, match="Paired item, prompt, gold or source differs"):
        sensitivity.build(plan_path, root=tmp_path)


@pytest.mark.parametrize("mutation", ["raw_hash", "response_hash", "role", "partial", "scores"])
def test_original_archive_hashes_and_scores_reject_tampering(tmp_path, mutation):
    _, plan_path = archive_world(tmp_path)
    folder = tmp_path / "evidence/round2/scoped/sensitivity-fixture/a-extract/round2/realistic"
    result, raw = sensitivity.read(folder / "result.json"), sensitivity.read(folder / "raw.json")
    if mutation in {"raw_hash", "response_hash"}:
        raw[0]["response"]["output"] = "changed"
        if mutation == "response_hash":
            result["raw_sha256"] = canonical_hash(raw)
    elif mutation == "role":
        result["role"] = "base"
    elif mutation == "partial":
        result["rows"].pop()
        result["rows_sha256"] = canonical_hash(result["rows"])
    else:
        result["rows"][0]["counts"]["tp"] = 999
        result["rows_sha256"] = canonical_hash(result["rows"])
    save(folder, "raw.json", raw)
    save(folder, "result.json", result)
    with pytest.raises(ValueError):
        sensitivity.build(plan_path, root=tmp_path)


def test_immutable_receipt_checks_inputs_and_measured_availability(tmp_path):
    _, plan_path = archive_world(tmp_path)
    output = "evidence/round2/strict.json"
    receipt = sensitivity.write(plan_path, output, root=tmp_path)
    assert sensitivity.write(plan_path, output, root=tmp_path) == receipt
    folder = tmp_path / "evidence/round2/scoped/sensitivity-fixture/a-extract/round2/realistic"
    (folder / "result.json").unlink()
    with pytest.raises(ValueError, match="differs from saved captures"):
        sensitivity.check(receipt, root=tmp_path)
    missing = sensitivity.build(plan_path, root=tmp_path)
    assert missing["cells"][0]["status"] == "unmeasured"
    assert missing["cells"][0]["available_roles"] == ["base"]
    with pytest.raises(ValueError, match="immutable sensitivity"):
        sensitivity.write(plan_path, output, root=tmp_path)


def test_significance_disagreement_is_explicit():
    assert sensitivity.disagreement({"difference": .1, "ci_low": .01, "ci_high": .2},
                                    {"difference": .05, "ci_low": -.01, "ci_high": .1}) == {
                                        "sign": False, "significance": True}
