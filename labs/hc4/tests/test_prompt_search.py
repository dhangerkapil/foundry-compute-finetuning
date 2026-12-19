"""Offline R1 split, first-proposal and scoring-boundary tests."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.hc4 import prompt_search as search, r0


@pytest.fixture
def experiment(tmp_path):
    data = tmp_path / "data/lab00"
    folder = data / "hillclimb"
    folder.mkdir(parents=True)
    rows = [{"input": "Change my PIN", "gold": "change_pin"},
            {"input": "I lost my card", "gold": "lost_or_stolen_card"}]
    (folder / "optimizer.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    (data / "prompt.txt").write_text("Return the correct label only.")
    (data / "labels.json").write_text(json.dumps([row["gold"] for row in rows]))
    # Deliberately nonexistent other splits prove the helper has no dependency
    # on their contents or a whole-contract verifier that reads sealed sources.
    contract = {"splits": {"optimizer": {"path": "data/lab00/hillclimb/optimizer.jsonl",
                 "rows": 2, "sha256": r0.sha(folder / "optimizer.jsonl")},
                 "development": {"path": "DO-NOT-OPEN/development.jsonl"},
                 "sealed_final": {"path": "DO-NOT-OPEN/sealed.jsonl"}}}
    (folder / "contract-status.json").write_text(json.dumps(contract))
    output = tmp_path / "outputs/r1"
    kwargs = {"model": "target", "version": "7", "repeat_ids": ["1", "2"],
              "proposer": {"model": "gpt-5.4", "version": "fixture-version",
                           "deployment": "proposer", "settings": {"max_completion_tokens": 4096}}}
    search.register(output, "banking77", root=tmp_path, **kwargs)
    return tmp_path, output, kwargs


def captures(records, *, correct=True, repeat_ids=("1", "2")):
    rows = []
    for record in records:
        for repeat in repeat_ids:
            answer = record["gold"] if correct else "incorrect_label"
            row = {"case_id": record["case_id"], "repeat_id": repeat,
                   "record_sha256": record["binding_sha256"], "model_requested": "target",
                   "settings": deepcopy(r0.SETTINGS), "output": answer, "error": None,
                   "response_diagnostics": {"finish_reason": "stop"},
                   "started_at": (datetime.now(UTC) + timedelta(seconds=1)).isoformat(),
                   **r0.grade(answer, record, "banking77")}
            row["row_sha256"] = canonical_hash(row)
            rows.append(row)
    return rows


def rehash(row):
    row["row_sha256"] = canonical_hash({k: v for k, v in row.items() if k != "row_sha256"})


def proposal(output):
    request = json.loads((output / "proposer-request.json").read_text())
    return {"model_requested": "proposer", "request_sha256": r0.sha(output / "proposer-request.json"),
        "settings": request["proposer"]["settings"], "output": json.dumps({"candidates": [
        {"id": "p03", "suffix": "Check the intent before choosing a label."},
        {"id": "p01", "suffix": "Check the label vocabulary."},
        {"id": "p02", "suffix": "Return exactly one vocabulary label."}]}),
        "response_diagnostics": {"finish_reason": "stop"}}


def prepare(experiment):
    root, output, _ = experiment
    records = r0.load_records("banking77", split="optimizer", root=root)
    request = search.prepare_proposer_request(output, captures(records, correct=False), root=root)
    frozen = search.freeze_candidates(output, proposal(output), root=root)
    return records, request, frozen


def test_proposer_gets_only_failures_not_successes_or_other_split(experiment):
    root, output, _ = experiment
    records = r0.load_records("banking77", split="optimizer", root=root)
    rows = captures(records)
    rows[0].update(output="wrong", **r0.grade("wrong", records[0], "banking77"))
    rehash(rows[0])
    request = search.prepare_proposer_request(output, rows, root=root)
    examples = json.loads(request["messages"][1]["content"])["optimizer_failures"]
    assert len(examples) == request["included_cases"] == request["failure_cases"] == 1
    assert examples[0]["messages"] == records[0]["messages"]
    assert records[1]["messages"][1]["content"] not in request["messages"][1]["content"]
    assert request["split"] == "optimizer"


def test_freeze_all_three_before_complete_scoring_and_lexical_tie(experiment):
    root, output, _ = experiment
    original, _, frozen = prepare(experiment)
    arms = {}
    for candidate in search.CANDIDATE_IDS:
        records = search.candidate_records(output, candidate, root=root)
        for native, changed in zip(original, records, strict=True):
            for key in set(native) - {"messages", "binding_sha256"}:
                assert native[key] == changed[key]
            assert changed["messages"][1] == native["messages"][1]
            assert changed["messages"][0]["content"].startswith(native["messages"][0]["content"] + "\n\n")
            assert changed["binding_sha256"] != native["binding_sha256"]
        arms[candidate] = captures(records)
    selected = search.select(output, arms, root=root)
    assert selected["winner"]["id"] == "p01"
    assert [row["candidate_id"] for row in selected["ranking"]] == list(search.CANDIDATE_IDS)
    assert selected["promotion_authorized"] is False
    assert selected["decision"] == "optimizer_selection_only"
    assert search.freeze_candidates(output, proposal(output), root=root) == frozen
    assert search.select(output, arms, root=root) == selected


@pytest.mark.parametrize("defect", ["missing", "duplicate", "foreign", "tamper", "grade", "settings", "model", "error", "truncated", "empty", "non_stop"])
def test_refuses_invalid_optimizer_baseline_observations(experiment, defect):
    root, output, _ = experiment
    records = r0.load_records("banking77", split="optimizer", root=root)
    rows = captures(records, correct=False)
    if defect == "missing":
        rows.pop()
    elif defect == "duplicate":
        rows.append(deepcopy(rows[0]))
    else:
        row = rows[0]
        if defect == "foreign":
            row["case_id"] = "development-case"
        elif defect == "tamper":
            row["output"] = "tampered without updating evidence hash"
        elif defect == "grade":
            row["score"] = 1
        elif defect == "settings":
            row["settings"]["max_tokens"] = 4000
        elif defect == "model":
            row["model_requested"] = "different-target"
        elif defect == "error":
            row["error"] = "interrupted_after_intent"
        elif defect == "truncated":
            row["response_diagnostics"]["finish_reason"] = "length"
        elif defect == "empty":
            row["output"] = " "
        elif defect == "non_stop":
            row["response_diagnostics"]["finish_reason"] = "content_filter"
        if defect != "tamper":
            rehash(row)
    with pytest.raises(ValueError):
        search.prepare_proposer_request(output, rows, root=root)
    assert not (output / "proposer-request.json").exists()


def test_no_failures_does_not_invent_proposals(experiment):
    root, output, _ = experiment
    records = r0.load_records("banking77", split="optimizer", root=root)
    with pytest.raises(ValueError, match="No optimizer failures"):
        search.prepare_proposer_request(output, captures(records), root=root)


@pytest.mark.parametrize("field,value", [("model", "gpt-6-astra"), ("model", "gpt-50"), ("version", "")])
def test_requires_explicit_gpt5_proposer(experiment, field, value):
    root, output, kwargs = experiment
    kwargs["proposer"][field] = value
    with pytest.raises(ValueError, match="GPT-5-family"):
        search.register(output.parent / "other", "banking77", root=root, **kwargs)


def test_rejects_changed_sources_before_proposal(experiment):
    root, output, _ = experiment
    (root / "data/lab00/prompt.txt").write_text("Changed task")
    with pytest.raises(ValueError, match="Frozen search"):
        search.prepare_proposer_request(output, [], root=root)


@pytest.mark.parametrize("output_text", ["not JSON", '{"candidates": [], "candidates": []}',
    '{"candidates": [{"id":"p01","suffix":"a"}]}',
    json.dumps({"candidates": [{"id": key, "suffix": "identical"} for key in search.CANDIDATE_IDS]})])
def test_retains_bad_first_proposal_and_refuses_replacement(experiment, output_text):
    root, output, _ = experiment
    records = r0.load_records("banking77", split="optimizer", root=root)
    search.prepare_proposer_request(output, captures(records, correct=False), root=root)
    response = proposal(output)
    response["output"] = output_text
    with pytest.raises(ValueError):
        search.freeze_candidates(output, response, root=root)
    assert json.loads((output / "proposer-response.json").read_text()) == response
    with pytest.raises(ValueError, match="Frozen file changed"):
        search.freeze_candidates(output, proposal(output), root=root)
    assert not (output / "candidates.json").exists()


@pytest.mark.parametrize("defect", ["missing_arm", "pre_freeze"])
def test_candidate_selection_records_incomplete_search_for_missing_arm_or_pre_freeze_calls(experiment, defect):
    root, output, _ = experiment
    prepare(experiment)
    arms = {candidate: captures(search.candidate_records(output, candidate, root=root))
            for candidate in search.CANDIDATE_IDS}
    if defect == "missing_arm":
        arms.pop("p03")
    else:
        arms["p03"][0]["started_at"] = "2020-01-01T00:00:00+00:00"
        rehash(arms["p03"][0])
    selection = search.select(output, arms, root=root)
    assert selection["decision"] == "search_incomplete"
    assert selection["winner"] is None and selection["ranking"] == []
    assert selection["promotion_authorized"] is False
    assert [row["candidate_id"] for row in selection["candidate_outcomes"]] == list(search.CANDIDATE_IDS)
    failed = selection["candidate_outcomes"][2]
    if defect == "missing_arm":
        assert failed["status"] == "incomplete"
        assert len(failed["missing_observations"]) == 4
    else:
        assert failed["status"] == "invalid"
        assert "three-proposal freeze" in failed["diagnostics"][0]["reason"]
    assert json.loads((output / "optimizer-selection.json").read_text()) == selection


@pytest.mark.parametrize("defect", ["missing_row", "duplicate", "tamper", "grade", "foreign"])
def test_all_candidate_outcomes_and_raw_evidence_survive_one_bad_arm(experiment, defect):
    root, output, _ = experiment
    prepare(experiment)
    arms = {candidate: captures(search.candidate_records(output, candidate, root=root), correct=candidate != "p03")
            for candidate in search.CANDIDATE_IDS}
    if defect == "missing_row":
        arms["p02"].pop()
    elif defect == "duplicate":
        arms["p02"].append(deepcopy(arms["p02"][0]))
    else:
        row = arms["p02"][0]
        if defect == "tamper":
            row["output"] = "changed without a matching evidence digest"
        elif defect == "grade":
            row["score"] = 0
        else:
            row["case_id"] = "unregistered-case"
        if defect != "tamper":
            rehash(row)
    selection = search.select(output, arms, root=root)
    assert selection["decision"] == "search_incomplete"
    assert selection["winner"] is None and selection["ranking"] == []
    assert selection["promotion_authorized"] is False
    outcomes = {row["candidate_id"]:row for row in selection["candidate_outcomes"]}
    assert outcomes["p01"]["status"] == outcomes["p03"]["status"] == "complete"
    assert outcomes["p01"]["mean"] == 1 and outcomes["p03"]["mean"] == 0
    assert outcomes["p02"]["status"] == ("incomplete" if defect == "missing_row" else "invalid")
    assert outcomes["p02"]["mean"] is None
    assert outcomes["p02"]["known_scores"]
    for candidate,row in outcomes.items():
        receipt = row["capture_receipt"]
        path = output / receipt["path"]
        assert r0.sha(path) == receipt["sha256"]
        assert canonical_hash(arms[candidate]) == receipt["rows_sha256"]
        assert json.loads(path.read_text())["rows"] == arms[candidate]
    assert search.select(output, arms, root=root) == selection


def test_incomplete_search_cannot_be_overwritten_with_replacement_calls(experiment):
    root, output, _ = experiment
    prepare(experiment)
    complete = {candidate: captures(search.candidate_records(output, candidate, root=root))
                for candidate in search.CANDIDATE_IDS}
    incomplete = deepcopy(complete)
    incomplete["p02"].pop()
    selection = search.select(output, incomplete, root=root)
    preserved = (output / "optimizer-selection.json").read_bytes()
    with pytest.raises(ValueError, match="Frozen file changed"):
        search.select(output, complete, root=root)
    assert (output / "optimizer-selection.json").read_bytes() == preserved
    assert selection["successor_requirements"] == {
        "preserve_frozen_candidates":True, "preserve_all_capture_receipts":True,
        "explicit_amendment_required":True, "automatic_reproposal":False}


def test_inspects_later_candidates_after_an_operational_failure_in_first_candidate(experiment):
    root, output, _ = experiment
    prepare(experiment)
    arms = {candidate: captures(search.candidate_records(output, candidate, root=root))
            for candidate in search.CANDIDATE_IDS}
    for candidate in ("p01", "p02"):
        arms[candidate][0]["error"] = "interrupted_after_intent"
        rehash(arms[candidate][0])
    arms.pop("p03")
    selection = search.select(output, arms, root=root)
    assert [row["status"] for row in selection["candidate_outcomes"]] == ["complete","complete","incomplete"]
    assert [row["operational_failure_observations"] for row in selection["candidate_outcomes"]] == [1,1,0]
    assert all(row["capture_receipt"]["sha256"] for row in selection["candidate_outcomes"])
    assert selection["winner"] is None


@pytest.mark.parametrize("defect,kind", [
    ("transport", "request_error"), ("truncation", "truncation"),
    ("empty", "empty_answer"), ("null_output", "empty_answer"),
    ("missing_finish", "non_stop_finish"), ("null_finish", "non_stop_finish"),
    ("content_filter", "non_stop_finish"), ("tool_calls", "non_stop_finish"),
])
def test_q107_fully_attempted_arm_ranks_with_failure_zero_and_preserves_raw_score(experiment, defect, kind):
    root, output, _ = experiment
    prepare(experiment)
    arms = {candidate: captures(search.candidate_records(output, candidate, root=root))
            for candidate in search.CANDIDATE_IDS}
    row = arms["p01"][0]
    if defect == "transport":
        row["error"] = "TimeoutError"
    elif defect == "truncation":
        row["response_diagnostics"]["finish_reason"] = "length"
    elif defect == "empty":
        row["output"] = " "
    elif defect == "null_output":
        row["output"] = None
    elif defect == "missing_finish":
        row["response_diagnostics"] = {}
    else:
        row["response_diagnostics"]["finish_reason"] = None if defect == "null_finish" else defect
    # A normally correct-looking output keeps its recorded score; ranking alone
    # applies the prospectively frozen zero, even for truncated correct text.
    assert row["score"] == 1
    rehash(row)
    original = deepcopy(arms)
    selected = search.select(output, arms, root=root)
    assert selected["decision"] == "optimizer_selection_only"
    assert selected["winner"]["id"] == "p02"
    assert selected["promotion_authorized"] is False
    assert len(selected["ranking"]) == 3
    outcome = selected["candidate_outcomes"][0]
    assert outcome["status"] == "complete" and outcome["mean"] == .75
    assert outcome["verified_observations"] == outcome["expected_observations"] == 4
    assert outcome["operational_failure_observations"] == 1
    assert outcome["operational_failure_counts"][kind] == 1
    assert outcome["operational_failures"][0]["recorded_score_unverified"] == 1
    assert outcome["operational_failures"][0]["effective_score"] == 0
    assert arms == original
    raw = json.loads((output / outcome["capture_receipt"]["path"]).read_text())["rows"]
    assert raw == original["p01"] and raw[0]["score"] == 1


def test_q107_failure_is_one_zero_even_with_multiple_failure_kinds(experiment):
    root, output, _ = experiment
    prepare(experiment)
    arms = {candidate: captures(search.candidate_records(output, candidate, root=root))
            for candidate in search.CANDIDATE_IDS}
    arms["p01"][0].update(error="TimeoutError", output=None, response_diagnostics=None)
    rehash(arms["p01"][0])
    selected = search.select(output, arms, root=root)
    outcome = selected["candidate_outcomes"][0]
    assert outcome["mean"] == .75 and outcome["operational_failure_observations"] == 1
    assert outcome["operational_failure_counts"] == {
        "request_error":1, "empty_answer":1, "truncation":0, "non_stop_finish":1}


def test_q107_arm_with_failures_can_win_without_retry_or_valid_subset_selection(experiment):
    root, output, _ = experiment
    prepare(experiment)
    arms = {}
    for candidate in search.CANDIDATE_IDS:
        records = search.candidate_records(output, candidate, root=root)
        arms[candidate] = captures(records, correct=candidate == "p01")
    arms["p01"][0]["error"] = "TimeoutError"
    rehash(arms["p01"][0])
    selected = search.select(output, arms, root=root)
    assert selected["winner"]["id"] == "p01"
    assert selected["ranking"][0]["mean"] == .75
    assert selected["ranking"][0]["operational_failure_observations"] == 1
    assert [row["observations"] for row in selected["ranking"]] == [4,4,4]
    assert selected["optimizer_error_rule"]["retry_policy"] == {
        "sdk_retries":0, "extra_retries":0, "redispatch_unknown_outcomes":False}


def test_q107_error_cannot_mask_untrusted_capture_identity(experiment):
    root, output, _ = experiment
    prepare(experiment)
    arms = {candidate: captures(search.candidate_records(output, candidate, root=root))
            for candidate in search.CANDIDATE_IDS}
    arms["p01"][0].update(error="TimeoutError", model_requested="foreign-model")
    rehash(arms["p01"][0])
    selected = search.select(output, arms, root=root)
    assert selected["decision"] == "search_incomplete" and selected["winner"] is None
    assert selected["candidate_outcomes"][0]["status"] == "invalid"
    assert selected["candidate_outcomes"][0]["operational_failure_observations"] == 0


def test_q107_error_rule_is_frozen_before_any_candidate_capture(experiment):
    root, output, _ = experiment
    path = output / "search-registration.json"
    registration = json.loads(path.read_text())
    assert registration["optimizer_error_rule"] == search.OPTIMIZER_ERROR_RULE
    registration["optimizer_error_rule"]["operational_failure_score"] = 1.0
    path.write_text(json.dumps(registration))
    with pytest.raises(ValueError, match="Frozen search"):
        search.verify(output, root=root)


def test_modified_frozen_suffix_cannot_retain_original_proposal_receipt(experiment):
    root, output, _ = experiment
    _, _, frozen = prepare(experiment)
    frozen["candidates"][0]["suffix"] = "An unregistered fourth attempt"
    (output / "candidates.json").write_text(json.dumps(frozen))
    with pytest.raises(ValueError, match="Frozen candidate batch"):
        search.candidate_records(output, "p01", root=root)


def test_truncated_proposer_receipt_is_retained_and_cannot_be_replaced(experiment):
    root, output, _ = experiment
    records = r0.load_records("banking77", split="optimizer", root=root)
    search.prepare_proposer_request(output, captures(records, correct=False), root=root)
    response = proposal(output)
    response["response_diagnostics"]["finish_reason"] = "length"
    with pytest.raises(ValueError, match="Proposer response must be complete"):
        search.freeze_candidates(output, response, root=root)
    assert json.loads((output / "proposer-response.json").read_text()) == response
    with pytest.raises(ValueError, match="Frozen file changed"):
        search.freeze_candidates(output, proposal(output), root=root)


def test_candidate_freeze_time_is_bound_to_batch_hash(experiment):
    root, output, _ = experiment
    _, _, frozen = prepare(experiment)
    frozen["frozen_at"] = "2020-01-01T00:00:00+00:00"
    (output / "candidates.json").write_text(json.dumps(frozen))
    with pytest.raises(ValueError, match="Frozen candidate batch"):
        search.candidate_records(output, "p01", root=root)


@pytest.mark.parametrize("changed", ["messages", "settings", "split", "baseline"])
def test_reconstructs_failure_request_before_accepting_proposer_response(experiment, changed):
    root, output, _ = experiment
    records = r0.load_records("banking77", split="optimizer", root=root)
    search.prepare_proposer_request(output, captures(records, correct=False), root=root)
    path = output / "proposer-request.json"
    request = json.loads(path.read_text())
    if changed == "messages":
        request["messages"][1]["content"] = "Unrelated development or sealed content"
    elif changed == "settings":
        request["proposer"]["settings"]["temperature"] = 0.9
    elif changed == "split":
        request["split"] = "development"
    else:
        request["baseline_rows_sha256"] = "0" * 64
    path.write_text(json.dumps(request))
    with pytest.raises(ValueError, match="verified optimizer failures"):
        search.freeze_candidates(output, proposal(output), root=root)
    assert not (output / "candidates.json").exists()


@pytest.mark.parametrize("field", ["request_sha256", "settings", "model_requested"])
def test_proposer_receipt_must_bind_actual_request_and_settings(experiment, field):
    root, output, _ = experiment
    records = r0.load_records("banking77", split="optimizer", root=root)
    search.prepare_proposer_request(output, captures(records, correct=False), root=root)
    response = proposal(output)
    response[field] = "different"
    with pytest.raises(ValueError, match="bind the registered request"):
        search.freeze_candidates(output, response, root=root)
    assert json.loads((output / "proposer-response.json").read_text()) == response
    assert not (output / "candidates.json").exists()


def test_optimizer_contract_cannot_redirect_to_sealed_file(experiment):
    root, output, _ = experiment
    path = root / "data/lab00/hillclimb/contract-status.json"
    contract = json.loads(path.read_text())
    contract["splits"]["optimizer"]["path"] = "DO-NOT-OPEN/sealed.jsonl"
    path.write_text(json.dumps(contract))
    with pytest.raises(ValueError, match="approved split"):
        search.verify(output, root=root)


def test_metadata_hash_is_checked_before_the_shared_record_loader(tmp_path, monkeypatch):
    folder = tmp_path / "data/packs/a-code/hillclimb"
    folder.mkdir(parents=True)
    metadata = folder / "optimizer.meta.jsonl"
    metadata.write_text(json.dumps({"subtask": "../../unexpected"}) + "\n")
    contract_path = tmp_path / r0.contract_path("a-code")
    contract_path.parent.mkdir()
    contract_path.write_text(json.dumps({"splits": {"optimizer": {
        "path": "data/packs/a-code/hillclimb/optimizer.jsonl"}}, "source_sha256": {
        "data/packs/a-code/hillclimb/optimizer.meta.jsonl": "unchanged-original-digest"}}))
    def never_load(*args, **kwargs):
        raise AssertionError("Unverified metadata reached the shared loader")
    monkeypatch.setattr(r0, "load_records", never_load)
    with pytest.raises(ValueError, match="native source differs"):
        search._optimizer("a-code", tmp_path)


@pytest.mark.parametrize("pack", ["a-extract", "b-extract", "a-code", "b-code", "banking77"])
def test_live_repository_optimizer_native_bindings_without_other_split_reads(pack, monkeypatch):
    original = Path.open
    def guarded(path, *args, **kwargs):
        name = str(path).replace("\\", "/")
        forbidden = ("/sealed-v2/", "/sealed-v3/", "/train.", "/val.", "/development.", "/test.")
        assert not any(part in name for part in forbidden), name
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", guarded)
    records, dataset = search._optimizer(pack, r0.ROOT)
    assert records and dataset["rows"] == len(records)
    assert dataset["split"] == "optimizer"
