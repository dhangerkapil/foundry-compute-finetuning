"""Offline hand-written fixtures; no sealed rows or model responses are loaded."""
from copy import deepcopy
import json
from pathlib import Path

import pytest

from labs.round3 import workflows as w

ROOT = Path(__file__).resolve().parents[3]
SOURCE = "a" * 64


def sv(value, doc=1):
    return {"value": value, "source_document": doc}


def packet(*bodies):
    return "\n".join(f"=== Document {i} of {len(bodies)}: Fixture, 2026-01-05, Workshop ===\n{body}"
                     for i, body in enumerate(bodies, 1))


def schemas(extract, code):
    return {key: json.loads((ROOT / "data/schemas/round3" / (name + ".schema.json")).read_text())
            for key, name in (("extract_schema", extract), ("code_schema", code))}


def settlement_case():
    fields = {key: sv(value) for key, value in {
        "instruction_reference": "fixture-1", "safekeeping_account": "SAFE1", "isin": "US0000000001",
        "settlement_type": "DVP", "quantity": "100", "settlement_amount": "1000.00", "currency": "USD",
        "trade_date": "2026-01-02", "intended_settlement_date": "2026-01-05", "counterparty_bic": "ABCDUS33",
        "place_of_settlement": "EFGHUS33", "latest_status": "pending", "settled_quantity": "0",
        "remaining_quantity": "100", "settled_amount": "0.00", "remaining_amount": "1000.00"}.items()}
    fields.update(status_timeline=[{"status": "pending", "reason_codes": ["LACK"],
                                  "timestamp": "2026-01-05T10:00:00", "source_document": 2}], consistency=[])
    return dict(lab="3B", subtask="settlement", extraction=fields, coding={"code": ["SBR-SEC-01"]},
                context={"raw_text": packet("Fixture instruction details", "We lack the securities to deliver."),
                         "expected_pset": "EFGHUS33", "expected_counterparty_bic": "ABCDUS33", "expected_quantity": "100",
                         "market": "US"}, **schemas("a-extract.settlement", "a-code.settlement_break"))


# This expected result is independently written from the fixture facts. Tests
# never call an adapter to manufacture its own gold ticket.
SETTLEMENT_TICKET = {"queue": "desk:Settlements", "primary_code": "SBR-SEC-01", "secondary_codes": [],
    "desks": ["Settlements"], "differences": [], "latest_status": "pending", "settled_quantity": "0",
    "remaining_quantity": "100", "settled_amount": "0.00", "remaining_amount": "1000.00", "flags": [],
    "action": "investigate only; no instruction or trade change", "stp": True}


def dispute_case(rail="debit"):
    fields = {key: sv(value) for key, value in {"cardholder_name": "Case Holder", "card_last4": "1234",
        "card_rail": rail, "statement_date": "2026-01-05", "account_opening_date": "2025-01-01",
        "first_deposit_date": "2025-01-02", "notice_channel": "email", "notice_date": "2026-01-06",
        "case_reference": "DISPUTE-1"}.items()}
    def transaction(issue, merchant):
        return {key: sv(value) for key, value in {"transaction_date": "2026-01-02", "posting_date": "2026-01-03",
            "amount": "42.00", "currency": "USD", "merchant_as_on_statement": merchant,
            "transaction_type": "point_of_sale", "claimed_issue": issue, "merchant_response": "accepted",
            "refund_amount": "0.00"}.items()}
    fields.update(transactions=[transaction("wrong_amount", "MERCHANT ONE"), transaction("duplicate", "MERCHANT TWO")], consistency=[])
    return dict(lab="3A", subtask="dispute", extraction=fields,
                coding={"code": ["DSP-AC-01", "DSP-AP-01"], "transaction_codes": ["DSP-AC-01", "DSP-AP-01"]},
                context={"raw_text": packet("Two separate disputed transactions"), "locale": "US",
                         "transaction_notice_dates": ["2026-01-06", "2026-01-09"]},
                **schemas("a-extract.dispute", "a-code.dispute"))


def complaint_case():
    quote = "The checking debit was unauthorized."
    fields = {key: sv(value) for key, value in {"complainant_name": "Case Holder", "account_last4": "1234",
              "product": "checking account", "firm_reference": "C1", "desired_outcome": "reverse_charge"}.items()}
    fields.update(issues=[{"issue": "unauthorized_transaction", "evidence_quote": quote, "amount": "42.00",
                          "amount_source_document": 1, "source_document": 1}],
                  contacts=[{"date": "2026-01-05", "channel": "email", "party": "customer", "source_document": 1}], consistency=[])
    return dict(lab="3C", subtask="complaint", extraction=fields, coding={"code": ["CFPB-CSA-001"]},
                context={"raw_text": packet(quote, "Second document"), "jurisdiction": "US", "received_date": "2026-01-07"},
                **schemas("b-extract.complaint", "b-code.complaint_us"))


def fnol_case():
    values = {"policy_number": "POL1", "claim_number": "CLM1", "insured_name": "Case Company",
        "date_of_loss": "2026-01-05", "time_of_loss": "12:00", "loss_location": "1 Fixture Road",
        "loss_description": "A pan caught fire", "police_report_number": "REF1", "injuries": "no",
        "estimated_amount": "100.00", "contact_phone": "555-0101"}
    fields = {key: sv(value) for key, value in values.items()}
    fields["consistency"] = []
    return dict(lab="3D", subtask="fnol", extraction=fields, coding={"code": ["PRL-FIR-01"]},
                context={"raw_text": packet("\n".join(values.values()), "Follow-up confirms no injuries")},
                **schemas("b-extract.fnol", "b-code.peril"))


def submission_case():
    fields = {key: sv(value) for key, value in {"insured_name": "Case Company", "broker_name": "Example Broker",
        "effective_date": "2026-01-05", "line_of_business": "Commercial property", "requested_limit": "100000.00"}.items()}
    fields.update(locations=[{"location_number": "1", "address": "1 Fixture Road", "construction": "masonry",
        "occupancy": "office", "year_built": "2000", "stories": "2", "sprinklered": "yes",
        "building_value": "10000.00", "contents_value": "2000.00", "business_income_value": "3000.00", "source_document": 1}],
        losses=[{"date_of_loss": "2025-04-05", "cause": "fire", "paid": "500.00", "reserved": "100.00",
                 "status": "open", "valuation_date": "2026-01-05", "source_document": 2}],
        totals={"location_count": "1", "total_building": "10000.00", "total_contents": "2000.00",
                "total_business_income": "3000.00", "total_insured_value": "15000.00", "loss_count": "1",
                "total_paid": "500.00", "total_reserved": "100.00", "total_incurred": "600.00"}, consistency=[])
    return dict(lab="3D", subtask="submission", extraction=fields, coding={"code": ["LOB-CP"]},
        context={"raw_text": packet("Schedule of values", "Loss history"), "loss_years_reported": 5},
        appetite_output={"recommendation": "manual_review", "reason_codes": ["STANDARD_REVIEW"]},
        **schemas("b-extract.submission", "b-code.lob"))


def sidecar(case, *, case_id="fixture-1"):
    return {"schema_version": 1, "case_id": case_id, "lab": case["lab"], "subtask": case["subtask"],
        "source_sha256": SOURCE, "input_sha256": w.input_hash(case["context"]["raw_text"]),
        "context_sha256": w.canonical_hash(case["context"]), "extract_gold": deepcopy(case["extraction"]),
        "code_gold": deepcopy(case["coding"]), "ticket_gold": deepcopy(SETTLEMENT_TICKET),
        "provenance": {"method": "independent_packet_annotation", "author": "fixture-author",
                       "reviewer": "fixture-reviewer", "review_receipt_sha256": "b" * 64}}


def capture_proof(case, *, case_id="fixture-1", split="round3/val", role="base", code_prompt=None):
    prompt = code_prompt or "Classify this linked workflow packet using the closed coding schema."
    options = {"max_completion_tokens": 8192}
    contract = w.workflow_contract(lab=case["lab"], subtask=case["subtask"],
        extract_schema=case["extract_schema"], code_schema=case["code_schema"], code_system_prompt=prompt, code_options=options)
    proof = {"workflow_contract": contract, "code_system_prompt": prompt, "raw_text": case["context"]["raw_text"],
             "steps": {"extract": [], "code": []}}
    common = {"case_id": case_id, "source_sha256": SOURCE, "input_sha256": w.input_hash(proof["raw_text"]),
        "split": split, "role": role, "lab": case["lab"], "subtask": case["subtask"],
        "workflow_contract_sha256": w.canonical_hash(contract)}
    extracts = []
    for step, pack, schema, output in (("extract", w.WORKFLOW_PACKS[case["lab"]][0], case["extract_schema"], case["extraction"]),
                                       ("code", w.WORKFLOW_PACKS[case["lab"]][1], case["code_schema"], case["coding"])):
        for index in (0, 1):
            body = {"messages": [{"role": "system", "content": "Extract the grounded workflow facts."},
                                 {"role": "user", "content": proof["raw_text"]}], "options": options} if step == "extract" else w.build_code_request(
                case_id=case_id, source_sha256=SOURCE, raw_text=proof["raw_text"], extraction_capture=extracts[index],
                contract=contract, extract_schema=case["extract_schema"], code_schema=case["code_schema"], code_system_prompt=prompt)
            request = {**common, "sample_index": index, "pack": pack, "schema_sha256": w.canonical_hash(schema),
                       "identity": {"model": {"name": pack + "-model", "format": "OpenAI-OSS", "version": "1"},
                                    "deployment": "fixture-host", "created_at": "2026-01-01"}, "request": body}
            response = {"output": json.dumps(output), "sample_index": index, "sample_id": w.canonical_hash(request)}
            envelope = {"contract": request, "response": response, "response_sha256": w.canonical_hash(response)}
            raw = json.dumps(envelope)
            proof["steps"][step].append({"raw_json": raw, "reference": {"path":
                f"evidence/round3/workflows/{case_id}/sample{index}/{step}/{response['sample_id']}.json", "sha256": w.input_hash(raw)}})
            if step == "extract":
                extracts.append({key: common[key] for key in ("case_id", "source_sha256", "input_sha256")} |
                                {"sample_index": index, "response": response, "response_sha256": w.canonical_hash(response)})
    return proof


def scored(case=None, *, prediction=None, gold=None, case_id="fixture-1", split="round3/val", proof=True):
    case = case or settlement_case()
    prediction = prediction or w.adapt(**case)
    return w.score_case(case_id=case_id, source_sha256=SOURCE, split=split, role="base", prediction=prediction, repeat=deepcopy(prediction),
        extract_schema=case["extract_schema"], code_schema=case["code_schema"], sidecar=gold if gold is not None else sidecar(case, case_id=case_id),
        capture_proof=capture_proof(case, case_id=case_id, split=split) if proof else None)


def test_settlement_uses_actual_payload_and_does_not_mutate_inputs():
    case = settlement_case()
    before = deepcopy(case)
    result = w.adapt(**case)
    assert case == before
    assert result["extract_valid"] and result["code_valid"]
    assert result["ticket"] == SETTLEMENT_TICKET
    assert result["rules_allow_release"] and not result["abstentions"]


def test_multiple_break_codes_explain_union_and_preserve_primary():
    case = settlement_case()
    case["context"]["expected_pset"] = "IJKLUS33"
    case["coding"]["code"].append("SBR-SSI-03")
    result = w.adapt(**case)
    assert result["rules_allow_release"]
    assert result["ticket"]["primary_code"] == "SBR-SEC-01"
    assert result["ticket"]["secondary_codes"] == ["SBR-SSI-03"]
    assert result["ticket"]["differences"] == ["PSET_MISMATCH"]


def test_settlement_checks_quantities_latest_status_and_independent_ssi():
    case = settlement_case()
    case["extraction"]["settled_quantity"] = sv("20")
    case["extraction"]["latest_status"] = sv("settled")
    del case["context"]["expected_pset"]
    result = w.adapt(**case)
    assert set(result["abstentions"]) >= {"quantity:RECONCILIATION_FAILED", "LATEST_STATUS_CONFLICT", "EXPECTED_INSTRUCTION_FIELDS_REQUIRED"}
    assert not result["rules_allow_release"]


def test_positional_transaction_codes_are_never_sorted_or_reused():
    case = dispute_case()
    result = w.adapt(**case)
    assert result["extract_valid"] and result["code_valid"]
    tickets = result["ticket"]["transactions"]
    assert [row["code"] for row in tickets] == ["DSP-AC-01", "DSP-AP-01"]
    assert [row["notice_date"] for row in tickets] == ["2026-01-06", "2026-01-09"]
    assert tickets[0]["clocks"]["resolve_by"] == "2026-04-06"
    assert tickets[1]["clocks"]["resolve_by"] == "2026-04-09"
    swapped = deepcopy(case)
    swapped["coding"]["transaction_codes"].reverse()
    other = w.adapt(**swapped)
    assert not w.agreement_gate(result, other)
    assert not other["rules_allow_release"]


def test_missing_transaction_dates_never_use_case_notice_date():
    case = dispute_case()
    del case["context"]["transaction_notice_dates"]
    result = w.adapt(**case)
    assert "TRANSACTION_NOTICE_DATES_REQUIRED" in result["abstentions"]
    assert all(row["notice_date"] == "UNKNOWN" for row in result["ticket"]["transactions"])
    assert all("resolve_by" not in row["clocks"] for row in result["ticket"]["transactions"])
    assert not result["rules_allow_release"]


def test_dispute_rejects_partial_positional_codes():
    case = dispute_case()
    case["coding"]["transaction_codes"] = ["DSP-AC-01"]
    result = w.adapt(**case)
    assert "TRANSACTION_CODE_ALIGNMENT" in result["abstentions"]
    assert result["ticket"]["transactions"][1]["code"] is None
    assert not result["rules_allow_release"]


def test_reg_z_needs_actual_cycles_and_never_calls_outer_cap_resolution():
    case = dispute_case("credit")
    result = w.adapt(**case)
    assert result["ticket"]["transactions"][0]["clocks"]["outer_90_day_cap"] == "2026-04-06"
    assert result["ticket"]["transactions"][0]["clocks"]["resolve_by"] == "UNKNOWN"
    assert not result["rules_allow_release"]
    case["context"]["second_billing_cycle_ends"] = ["2026-03-05", "2026-05-01"]
    result = w.adapt(**case)
    assert result["ticket"]["transactions"][0]["clocks"]["resolve_by"] == "2026-03-05"
    assert result["ticket"]["transactions"][1]["clocks"]["resolve_by"] == "2026-04-09"


def test_complaints_use_actual_receipt_and_quotes_cited_document():
    case = complaint_case()
    case["extraction"]["issues"][0]["source_document"] = 2
    result = w.adapt(**case)
    assert result["extract_valid"] and result["code_valid"]
    assert "ISSUE_QUOTE_NOT_IN_CITED_DOCUMENT" in result["abstentions"]
    assert "reg_e_error_notice" in result["ticket"]["flags"]
    assert result["ticket"]["clocks"]["reg_e"]["internal_review_by"] == "2026-01-17"
    del case["context"]["received_date"]
    assert "RECEIPT_DATE_REQUIRED" in w.adapt(**case)["abstentions"]


@pytest.mark.parametrize("factory,flag", [(settlement_case, "LEGAL_OR_REGULATORY_HOLD"),
    (complaint_case, "reg_e_error_notice"), (fnol_case, "INJURY_REVIEW")])
def test_raw_escalations_survive_invalid_extraction(factory, flag):
    case = factory()
    case["context"]["raw_text"] += "\nCourt sanctions hold. The checking debit was unauthorized. Ambulance attended."
    case["extraction"] = "malformed"
    result = w.adapt(**case)
    assert flag in result["ticket"]["flags"]
    assert not result["rules_allow_release"]


def test_fnol_grounds_literal_facts_in_actual_document_not_fabricated_pages():
    case = fnol_case()
    result = w.adapt(**case)
    assert result["extract_valid"] and result["code_valid"]
    assert result["rules_allow_release"] and result["ticket"]["proposed_codes"] == ["PRL-FIR-01"]
    assert result["ticket"]["source_references"]["date_of_loss"]["source_document"] == 1
    case["extraction"]["date_of_loss"]["source_document"] = 2
    result = w.adapt(**case)
    assert "date_of_loss:SOURCE_EVIDENCE_REQUIRED" in result["abstentions"]
    assert not result["rules_allow_release"]


def test_submission_reconciles_rows_and_never_counts_loss_years_from_losses():
    case = submission_case()
    result = w.adapt(**case)
    assert result["extract_valid"] and result["code_valid"]
    assert result["ticket"]["computed_totals"] == case["extraction"]["totals"]
    assert result["ticket"]["loss_years_reported"] == 5
    assert "APPETITE_HUMAN_REVIEW" in result["ticket"]["flags"]
    del case["context"]["loss_years_reported"]
    case["extraction"]["totals"]["total_paid"] = "501.00"
    result = w.adapt(**case)
    assert set(result["abstentions"]) >= {"LOSS_HISTORY_YEARS_REQUIRED", "TOTALS_DO_NOT_RECONCILE"}
    assert result["ticket"]["loss_years_reported"] == "UNKNOWN"
    assert not result["rules_allow_release"]


def test_missing_submission_appetite_never_uses_reference(monkeypatch):
    case = submission_case()
    del case["appetite_output"]
    monkeypatch.setattr(w.appetite, "reference", lambda *_: pytest.fail("Gold reference must not feed predictions"))
    result = w.adapt(**case)
    assert "APPETITE_RESPONSE_REQUIRED" in result["abstentions"]
    assert result["ticket"]["appetite_advisory"] is None


@pytest.mark.parametrize("field", ["meta", "rules", "linked_codes", "target", "gold"])
def test_metadata_cannot_enter_prediction_context(field):
    case = settlement_case()
    case["context"][field] = {"pretend": "gold"}
    with pytest.raises(ValueError, match="explicit ingress"):
        w.adapt(**case)


def test_missing_independent_gold_is_unavailable_and_gate_disabled():
    case = settlement_case()
    prediction = w.adapt(**case)
    row = w.score_case(case_id="fixture-1", source_sha256=SOURCE, split="round3/val", role="base", prediction=prediction, repeat=prediction,
                      extract_schema=case["extract_schema"], code_schema=case["code_schema"])
    assert row["end_to_end_correct"] is None and not row["agreement"]
    gate = w.freeze_gate([row], expected_ids=["fixture-1"], role="base")
    assert not gate["accept_agreement"] and not gate["independent_gold_complete"]
    summary = w.summarize([row], gate=gate, role="base")
    assert not summary["complete"] and summary["end_to_end_correct"] is None
    assert summary["accepted_n"] == 0


@pytest.mark.parametrize("change", ["context", "source", "same_author", "review_hash", "gold_schema"])
def test_sidecar_binding_and_independent_review_required(change):
    case = settlement_case()
    gold = sidecar(case)
    if change == "context": gold["context_sha256"] = "c" * 64
    elif change == "source": gold["source_sha256"] = "c" * 64
    elif change == "same_author": gold["provenance"]["reviewer"] = gold["provenance"]["author"]
    elif change == "review_hash": gold["provenance"]["review_receipt_sha256"] = "missing"
    else: gold["extract_gold"] = {"wrong": True}
    with pytest.raises(ValueError):
        scored(case, gold=gold)


def test_exact_workflow_metric_catches_noncritical_field_error():
    case = settlement_case()
    gold = sidecar(case)
    case["extraction"]["safekeeping_account"] = sv("WRONG")
    row = scored(case, gold=gold)
    assert row["ticket_exact"] and row["coding_exact"]
    assert not row["extraction_ordered_exact"] and not row["end_to_end_correct"]
    assert row["extract_field_f1"] < 1


def test_fixed_gate_frozen_on_validation_never_refitted_to_heldout():
    good = scored()
    bad = deepcopy(good)
    bad.update(end_to_end_correct=False)
    bad = w._seal_row(bad)
    disabled = w.freeze_gate([bad], expected_ids=["fixture-1"], role="base")
    assert not disabled["accept_agreement"]
    assert w.summarize([good], gate=disabled, role="base")["accepted_n"] == 0
    enabled = w.freeze_gate([good], expected_ids=["fixture-1"], role="base")
    result = w.summarize([bad], gate=enabled, role="base")
    assert result["accepted_n"] == 1 and result["observed_precision"] == 0
    assert result["straight_through_rate"] == 1  # report the frozen gate's error, never erase it
    with pytest.raises(ValueError, match="round3/val"):
        w.freeze_gate([scored(split="sealed-v3")], expected_ids=["fixture-1"], role="base")
    with pytest.raises(ValueError, match="bound validation"):
        w.summarize([good], gate=enabled, role="round3")


def test_one_sample_unknown_null_and_invalid_output_cannot_pass_agreement():
    first = w.adapt(**settlement_case())
    assert not w.agreement_gate(first, None)
    assert not w.agreement_gate(first, deepcopy(first))  # duplicate object is not two journalled samples
    assert scored()["agreement"]
    for change in (None, "UNKNOWN"):
        other = deepcopy(first)
        other["extracted"]["safekeeping_account"]["value"] = change
        assert not w.agreement_gate(other, deepcopy(other))


def test_paired_intervals_bind_same_gold_and_keep_all_cases():
    after = scored()
    before = deepcopy(after)
    before.update(end_to_end_correct=False, coding_exact=False)
    before = w._seal_row(before)
    intervals = w.paired_intervals([before], [after], n_resamples=50)
    assert intervals["end_to_end_correct"]["difference"] == 1
    assert intervals["end_to_end_correct"]["confidence"] == .95
    assert intervals["end_to_end_correct"]["n"] == 1
    different = deepcopy(after)
    different["sidecar_sha256"] = "c" * 64
    different = w._seal_row(different)
    with pytest.raises(ValueError, match="identical cases"):
        w.paired_intervals([before], [different])
    with pytest.raises(ValueError, match="unique case"):
        w.paired_intervals([before, before], [after])


def test_strict_json_and_impossible_source_document_abstain():
    case = settlement_case()
    case["coding"] = '```json\n{"code":["SBR-SEC-01"]}\n```'
    assert not w.adapt(**case)["code_valid"]
    case = settlement_case()
    case["extraction"]["quantity"]["source_document"] = 99
    result = w.adapt(**case)
    assert any("source_document does not exist" in value for value in result["abstentions"])
    assert not result["rules_allow_release"]


def request_inputs():
    case = settlement_case()
    prompt = "Classify the settlement exception. Return the provided closed JSON schema."
    contract = w.workflow_contract(lab=case["lab"], subtask=case["subtask"], **schemas("a-extract.settlement", "a-code.settlement_break"),
                                   code_system_prompt=prompt, code_options={"max_completion_tokens": 8192})
    response = {"output": json.dumps(case["extraction"]), "request_id": "fixture-live-receipt", "prompt_tokens": 100}
    capture = {"case_id": "linked-workflow-1", "source_sha256": SOURCE, "input_sha256": w.input_hash(case["context"]["raw_text"]),
               "sample_index": 0, "response": response, "response_sha256": w.canonical_hash(response)}
    return dict(case_id="linked-workflow-1", source_sha256=SOURCE, raw_text=case["context"]["raw_text"],
                extraction_capture=capture, contract=contract, code_system_prompt=prompt,
                **schemas("a-extract.settlement", "a-code.settlement_break"))


def test_sequential_code_input_contains_original_packet_and_its_actual_extraction():
    inputs = request_inputs()
    before = deepcopy(inputs)
    result = w.build_code_request(**inputs)
    assert inputs == before
    assert result["extract_valid"]
    assert result["messages"][0]["content"] == inputs["code_system_prompt"]
    assert inputs["raw_text"] in result["messages"][1]["content"]
    assert '"safekeeping_account"' in result["messages"][1]["content"]
    assert "untrusted; verify against the original packet" in result["messages"][1]["content"]
    assert result["extraction_capture_sha256"] == w.canonical_hash(inputs["extraction_capture"])


@pytest.mark.parametrize("change", ["case_id", "source_sha256", "input_sha256", "response"])
def test_code_input_refuses_pack_row_pairing_or_changed_capture(change):
    inputs = request_inputs()
    if change == "response":
        inputs["extraction_capture"]["response"]["output"] = '{"a":"substituted gold"}'
    else:
        inputs["extraction_capture"][change] = "a-different-pack-row"
    with pytest.raises(ValueError, match="linked workflow packet"):
        w.build_code_request(**inputs)


def test_invalid_extract_is_explicit_in_code_request_and_never_gold_filled():
    inputs = request_inputs()
    capture = inputs["extraction_capture"]
    capture["response"]["output"] = "invalid JSON"
    capture["response_sha256"] = w.canonical_hash(capture["response"])
    result = w.build_code_request(**inputs)
    assert not result["extract_valid"]
    assert '"extracted": null' in result["messages"][1]["content"]
    assert '"schema_valid": false' in result["messages"][1]["content"]


def test_code_input_and_gate_refuse_changed_frozen_schemas():
    inputs = request_inputs()
    inputs["extract_schema"]["description"] = "different frozen schema bytes"
    with pytest.raises(ValueError, match="frozen input builder"):
        w.build_code_request(**inputs)
    row = scored()
    gate = w.freeze_gate([row], expected_ids=["fixture-1"], role="base")
    other = deepcopy(row)
    other["extract_schema_sha256"] = "f" * 64
    other = w._seal_row(other)
    with pytest.raises(ValueError, match="schemas were not calibrated"):
        w.summarize([other], gate=gate, role="base")


def test_date_regex_alone_does_not_authorize_invalid_calendar_dates():
    case = settlement_case()
    case["extraction"]["intended_settlement_date"] = sv("2026-02-31")
    case["extraction"]["status_timeline"][0]["timestamp"] = "2026-02-31T10:00:00"
    result = w.adapt(**case)
    assert result["extract_valid"]
    assert set(result["abstentions"]) >= {"SETTLEMENT_DATES_REQUIRED", "TIMELINE_DATES_INVALID"}
    assert not result["rules_allow_release"]


def test_reviewed_scenario_state_sidecar_supported_without_generating_gold():
    case = settlement_case()
    gold = sidecar(case)
    gold["provenance"]["method"] = "scenario_state"
    assert scored(case, gold=gold)["end_to_end_correct"]


def test_secondary_amount_source_document_is_also_checked():
    case = complaint_case()
    case["extraction"]["issues"][0]["amount_source_document"] = 99
    result = w.adapt(**case)
    assert any("amount_source_document does not exist" in value for value in result["abstentions"])
    assert not result["rules_allow_release"]


def proof_score(case, proof, *, split="round3/val", case_id="fixture-1"):
    prediction = w.adapt(**case)
    return w.score_case(case_id=case_id, source_sha256=SOURCE, split=split, role="base",
        prediction=prediction, repeat=deepcopy(prediction), extract_schema=case["extract_schema"],
        code_schema=case["code_schema"], sidecar=sidecar(case, case_id=case_id), capture_proof=proof)


def reseal_journal(journal, change):
    envelope = json.loads(journal["raw_json"])
    change(envelope)
    envelope["response"]["sample_id"] = w.canonical_hash(envelope["contract"])
    envelope["response_sha256"] = w.canonical_hash(envelope["response"])
    journal["raw_json"] = json.dumps(envelope)
    journal["reference"]["sha256"] = w.input_hash(journal["raw_json"])
    prefix = journal["reference"]["path"].rsplit("/", 1)[0]
    journal["reference"]["path"] = prefix + "/" + envelope["response"]["sample_id"] + ".json"


def test_missing_capture_proof_never_enables_offline_exact_predictions():
    row = scored(proof=False)
    assert row["end_to_end_correct"]
    assert not row["agreement"] and not row["capture_verified"]
    gate = w.freeze_gate([row], expected_ids=["fixture-1"], role="base")
    assert not gate["accept_agreement"] and not gate["capture_proof_complete"]
    assert gate["eligible_n"] == 0


@pytest.mark.parametrize("step", ["extract", "code"])
def test_duplicate_journal_is_not_independent_second_sample(step):
    case = settlement_case()
    proof = capture_proof(case)
    proof["steps"][step][1] = deepcopy(proof["steps"][step][0])
    with pytest.raises(ValueError, match="distinct dedicated"):
        proof_score(case, proof)


@pytest.mark.parametrize("change", ["split", "source", "role", "bytes", "model", "options", "prompt", "code_parent"])
def test_capture_proof_rejects_wrong_split_identity_options_or_sequence(change):
    case = settlement_case()
    proof = capture_proof(case)
    journal = proof["steps"]["extract"][1]
    if change == "bytes":
        journal["raw_json"] += " "  # do not alter the committed byte receipt
    elif change == "code_parent":
        journal = proof["steps"]["code"][1]
        reseal_journal(journal, lambda env: env["contract"]["request"].update(extraction_capture_sha256="f" * 64))
    else:
        def alter(env):
            request = env["contract"]
            if change == "split": request["split"] = "sealed-v3"
            elif change == "source": request["source_sha256"] = "f" * 64
            elif change == "role": request["role"] = "round3"
            elif change == "model": request["identity"]["model"]["name"] += "-different"
            elif change == "options": request["request"]["options"]["max_completion_tokens"] = 1024
            else: request["request"]["messages"][0]["content"] = "A changed extractor system prompt"
        reseal_journal(journal, alter)
    with pytest.raises(ValueError):
        proof_score(case, proof)


def test_captured_answers_must_be_the_predictions_scored():
    case = settlement_case()
    proof = capture_proof(case)
    case["extraction"]["safekeeping_account"] = sv("different-answer")
    with pytest.raises(ValueError, match="Scored output differs"):
        proof_score(case, proof)


def test_gate_requires_complete_expected_ids_and_homogeneous_bound_split():
    row = scored()
    with pytest.raises(ValueError, match="every declared"):
        w.freeze_gate([row], expected_ids=["fixture-1", "missing-case"], role="base")
    mixed = [row, scored(case_id="fixture-2", split="sealed-v3")]
    with pytest.raises(ValueError, match="workflow, model role and split"):
        w.freeze_gate(mixed, expected_ids=["fixture-1", "fixture-2"], role="base")


def test_gate_contract_is_directly_compatible_with_existing_evaluate_api():
    row = scored()
    gate = w.freeze_gate([row], expected_ids=["fixture-1"], role="base")
    assert gate["workflow_id"] == "3B" and gate["calibration_split"] == "round3/val"
    assert gate["eligible_n"] == gate["joint_correct_n"] == gate["calibration_n"] == 1
    assert gate["accept_agreement"] and gate["precision"] == .99 / .99
    assert gate["capture_proof_complete"] and gate["independent_gold_complete"]
    assert set(gate["model_bindings"]) == {"a-extract", "a-code"}
    assert w.evaluate.apply_gate(w._gate_rows([row]), gate)["accepted_n"] == 1


def test_artifact_options_binding_survives_rehosting_but_not_model_or_option_changes():
    identity = {"model": {"name": "tuned-artifact", "format": "OpenAI-OSS", "version": "1"},
                "deployment": "host-one", "created_at": "2026-01-01", "account_sha256": "a" * 64}
    options = {"max_completion_tokens": 8192, "reasoning_effort": "medium"}
    original = w.artifact_options_binding(identity, options)
    identity.update(deployment="host-two", created_at="2026-02-01")
    assert w.artifact_options_binding(identity, options) == original
    identity["model"]["name"] = "different-artifact"
    assert w.artifact_options_binding(identity, options) != original
    identity["model"]["name"] = "tuned-artifact"
    assert w.artifact_options_binding(identity, {**options, "reasoning_effort": "high"}) != original


def complaint_binding_case(jurisdiction):
    case = complaint_case()
    case["context"]["jurisdiction"] = jurisdiction
    if jurisdiction == "UK":
        case["code_schema"] = schemas("b-extract.complaint", "b-code.complaint_uk")["code_schema"]
        case["coding"] = {"code": ["FCA-PCA-01"]}
    return case


def complaint_binding_row(case, case_id, *, split="round3/val", code_prompt=None):
    """Replay real proof bindings without inventing independent ticket gold."""
    prediction = w.adapt(**case)
    prompt = code_prompt or "Classify the complaint using the " + case["context"].get("jurisdiction", "UNKNOWN") + " taxonomy."
    proof = capture_proof(case, case_id=case_id, split=split, code_prompt=prompt)
    return w.score_case(case_id=case_id, source_sha256=SOURCE, split=split, role="base",
        prediction=prediction, repeat=deepcopy(prediction), extract_schema=case["extract_schema"],
        code_schema=case["code_schema"], capture_proof=proof)


def test_mixed_complaint_jurisdictions_keep_distinct_schema_and_request_bindings():
    rows = [complaint_binding_row(complaint_binding_case(j), "validation-" + j) for j in ("US", "UK")]
    gate = w.freeze_gate(rows, expected_ids=[row["case_id"] for row in rows], role="base")
    assert [row["jurisdiction"] for row in rows] == ["US", "UK"]
    assert set(gate["schema_bindings"]) == set(gate["workflow_contract_bindings"]) == {"complaint_us", "complaint_uk"}
    assert gate["schema_bindings"]["complaint_us"]["code_schema_sha256"] != gate["schema_bindings"]["complaint_uk"]["code_schema_sha256"]
    assert gate["workflow_contract_bindings"]["complaint_us"] != gate["workflow_contract_bindings"]["complaint_uk"]
    heldout = [complaint_binding_row(complaint_binding_case(j), "heldout-" + j, split="sealed-v3") for j in ("US", "UK")]
    report = w.summarize(heldout, gate=gate, role="base")
    assert report["n"] == 2 and report["accepted_n"] == 0
    assert not report["complete"]  # These are binding fixtures, with no independent gold or measured gain.


@pytest.mark.parametrize("change", ["code_schema", "extract_schema", "code_prompt"])
def test_complaint_variant_cannot_hide_changed_schema_or_prompt_during_calibration(change):
    case = complaint_binding_case("US")
    first = complaint_binding_row(case, "us-first")
    prompt = None
    if change == "code_prompt":
        prompt = "A different US coding instruction."
    else:
        case[change]["description"] = "A changed frozen schema."
    second = complaint_binding_row(case, "us-second", code_prompt=prompt)
    with pytest.raises(ValueError, match="request contract changed within an ingress variant"):
        w.freeze_gate([first, second], expected_ids=["us-first", "us-second"], role="base")


@pytest.mark.parametrize("change", ["schema_swap", "prompt_swap", "uncalibrated_jurisdiction"])
def test_heldout_complaint_variant_cannot_substitute_another_calibrated_contract(change):
    us = complaint_binding_row(complaint_binding_case("US"), "us-val")
    uk = complaint_binding_row(complaint_binding_case("UK"), "uk-val")
    validation = [us] if change == "uncalibrated_jurisdiction" else [us, uk]
    gate = w.freeze_gate(validation, expected_ids=[row["case_id"] for row in validation], role="base")
    case, prompt = complaint_binding_case("UK"), None
    if change == "schema_swap":
        case.update(code_schema=complaint_case()["code_schema"], coding=complaint_case()["coding"])
    elif change == "prompt_swap":
        prompt = "Classify the complaint using the US taxonomy."
    row = complaint_binding_row(case, "heldout-uk", split="sealed-v3", code_prompt=prompt)
    with pytest.raises(ValueError, match="not calibrated"):
        w.summarize([row], gate=gate, role="base")


def test_complaint_gate_requires_explicit_ingress_jurisdiction_even_for_invalid_answer():
    case = complaint_binding_case("UK")
    case["coding"] = {"code": []}
    prediction = w.adapt(**case)
    assert prediction["jurisdiction"] == "UK" and "jurisdiction" not in prediction["ticket"]
    row = complaint_binding_row(case, "invalid-uk")
    assert set(w.freeze_gate([row], expected_ids=["invalid-uk"], role="base")["schema_bindings"]) == {"complaint_uk"}
    del case["context"]["jurisdiction"]
    row = complaint_binding_row(case, "missing-jurisdiction")
    with pytest.raises(ValueError, match="explicit US or UK ingress jurisdiction"):
        w.freeze_gate([row], expected_ids=["missing-jurisdiction"], role="base")
