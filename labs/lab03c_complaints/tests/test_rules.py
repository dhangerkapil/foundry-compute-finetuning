"""Check fail-safe routing and clocks without calling a model."""
import copy
import datetime as dt
import json

import pytest

from labs.lab03c_complaints import rules


def complaint(text="I did not authorize this payment from my checking account.", jurisdiction="US"):
    return {"input": text, "meta": {"jurisdiction": jurisdiction}}


def fields(product="checking account", evidence="I did not authorize this payment from my checking account."):
    return {"customer_name": "Synthetic Person", "account_last4": "0000", "product": product,
            "date_of_complaint": "2026-06-22", "amount_disputed": "12.00", "desired_outcome": "refund",
            "issues": [{"issue": "unauthorized_transaction", "evidence": evidence}]}


@pytest.mark.parametrize("code", [None, "UNKNOWN", "CFPB-CSA-004", "FCA-PCA-01", "not-a-code"])
@pytest.mark.parametrize("extracted", [None, {}, fields(product="credit card"), fields()])
def test_source_notice_survives_any_coder_or_extractor(code, extracted):
    system = rules.system_data(complaint())
    result = rules.build_ticket(extracted, code, system)
    assert "reg_e_error_notice" in result["notice_flags"]
    assert result["stp"] is False


def test_prior_flags_are_preserved_and_inputs_not_mutated():
    case = complaint("A general service complaint.")
    case["ingress"] = {"flags": ["reg_x_notice_of_error", "MANUAL_PRIORITY", "reg_x_notice_of_error"]}
    before = copy.deepcopy(case)
    system = rules.system_data(case)
    result = rules.build_ticket(None, "UNKNOWN", system)
    assert set(case["ingress"]["flags"]) <= set(result["flags"])
    assert "reg_x_notice_of_error" in result["notice_flags"]
    assert case == before


def test_ingress_does_not_read_gold_labels_or_targets():
    case = complaint("A general service complaint.")
    baseline = rules.system_data(case)
    case.update(fields=fields(), gold_code="CFPB-CSA-001")
    case["meta"].update(flags={k: True for k in rules.NOTICE_FLAGS}, linked_codes={"cfpb_code": "CFPB-CSA-001"})
    assert rules.system_data(case) == baseline
    assert not rules.detect_notices(baseline["raw_text"], baseline["jurisdiction"])


def test_unknown_product_escalates_all_candidate_us_regimes():
    text = "My account was charged fees that I do not owe."
    result = rules.build_ticket(None, None, rules.system_data(complaint(text)))
    assert rules.US_NOTICE_FLAGS <= set(result["notice_flags"])
    assert result["queue"] == "regulatory-notice-review"


def test_unknown_jurisdiction_cannot_silently_select_a_regime():
    system = rules.system_data(complaint(jurisdiction="GB"))
    result = rules.build_ticket(None, None, system)
    assert system["jurisdiction"] == "UNKNOWN"
    assert {"JURISDICTION_UNKNOWN", "fca_complaint_review", "reg_e_error_notice"} <= set(result["flags"])


def test_letter_date_is_not_a_receipt_date():
    result = rules.build_ticket(fields(), "CFPB-CSA-001", rules.system_data(complaint()))
    assert "CLOCK_UNKNOWN" in result["flags"]
    assert result["clocks"]["reg_e"]["internal_review_by"] == "UNKNOWN"


@pytest.mark.parametrize("received_date", [None, "not-a-date", "2026-02-30", 20261211, {"date": "2026-12-11"}])
def test_malformed_receipt_never_starts_notice_clocks_or_enters_draft(received_date):
    case = complaint()
    case["ingress"] = {"received_date": received_date, "flags": sorted(rules.US_NOTICE_FLAGS)}
    result = rules.build_ticket(fields(), "CFPB-CSA-001", rules.system_data(case))
    assert "CLOCK_UNKNOWN" in result["flags"]
    for regime, deadlines in {"reg_e": ("internal_review_by", "conditional_45_day_limit"),
                              "reg_z": ("acknowledge_by", "outer_90_day_cap"),
                              "reg_x": ("acknowledge_by", "respond_by")}.items():
        assert all(result["clocks"][regime][key] == "UNKNOWN" for key in deadlines)
    draft = result["acknowledgement_draft"]
    assert draft["scheduled_dates_for_reviewer"] == {}
    assert "recorded receipt date" not in draft["body"]
    assert fields()["date_of_complaint"] not in draft["body"]
    assert draft["requires_human_approval"] is True and draft["sent"] is False


def test_unverified_issue_quote_needs_review():
    result = rules.build_ticket(fields(evidence="invented quote"), "CFPB-CSA-001", rules.system_data(complaint()))
    assert "EVIDENCE_UNGROUNDED" in result["flags"]
    assert "reg_e_error_notice" in result["notice_flags"]


def test_reg_e_internal_reminder_does_not_claim_statutory_deadline():
    clocks, extra = rules.response_clocks({"reg_e_error_notice"}, {"received_date": "2026-07-02"})
    assert clocks["reg_e"]["initial_investigation_due"] == "UNKNOWN"
    assert clocks["reg_e"]["internal_review_by"] == "2026-07-12"
    assert clocks["reg_e"]["conditional_45_day_limit"] == "2026-08-16"
    assert {"CLOCK_UNKNOWN", "BUSINESS_CALENDAR_REQUIRED"} <= extra


def test_reg_z_outer_cap_is_not_presented_as_resolution_due():
    clocks, extra = rules.response_clocks({"reg_z_billing_error_notice"}, {"received_date": "2026-06-01"})
    assert clocks["reg_z"]["acknowledge_by"] == "2026-07-01"
    assert clocks["reg_z"]["outer_90_day_cap"] == "2026-08-30"
    assert clocks["reg_z"]["resolve_by"] == "UNKNOWN"
    assert "BILLING_CYCLES_REQUIRED" in extra


def test_reg_x_excludes_observed_holiday_and_weekend():
    clocks, _ = rules.response_clocks({"reg_x_notice_of_error"}, {"received_date": "2026-07-02"})
    assert clocks["reg_x"]["acknowledge_by"] == "2026-07-10"
    assert rules.add_reg_x_days(dt.date(2027, 12, 30), 1) == dt.date(2028, 1, 3)


def test_reg_x_payoff_gets_earlier_checkpoint_and_foreclosure_stays_unknown():
    clocks, _ = rules.response_clocks({"reg_x_notice_of_error"},
                                      {"received_date": "2026-07-02", "raw_text": "My payoff amount was wrong."})
    assert clocks["reg_x"]["respond_by"] == "2026-07-14"
    clocks, extra = rules.response_clocks({"reg_x_notice_of_error"},
                                          {"received_date": "2026-07-02", "raw_text": "Foreclosure sale is pending."})
    assert clocks["reg_x"]["respond_by"] == "UNKNOWN"
    assert "FORECLOSURE_URGENT_REVIEW" in extra


def test_uk_category_is_a_proposal_and_us_code_cannot_change_uk_queue():
    case = complaint("My current account fees are unfair.", "UK")
    system = rules.system_data(case)
    result = rules.build_ticket(None, "FCA-PCA-03", system)
    assert result["category"]["product"] == "Personal Current Account"
    assert result["category"]["issue"] == "Price, Sums, Fees and Charges"
    assert result["clocks"]["uk"]["respond_by"] == "UNKNOWN"
    wrong = rules.build_ticket(None, "CFPB-CSA-001", system)
    assert wrong["queue"] == result["queue"] == "uk-complaint-review"
    assert wrong["category"] is None
    assert "fca_complaint_review" in wrong["notice_flags"]


def test_acknowledgement_is_deterministic_unsent_and_includes_clock_notes():
    case = complaint("My mortgage payment was not applied. I contacted the CFPB and I lost my job.")
    case["ingress"] = {"received_date": "2026-07-02"}
    system = rules.system_data(case)
    ticket = rules.build_ticket(None, None, system)
    draft = ticket["acknowledgement_draft"]
    assert draft == rules.build_ticket(None, None, system)["acknowledgement_draft"]
    assert "mortgage servicing issue" in draft["body"]
    assert "support needs" in draft["body"]
    assert "external complaint body" in draft["body"]
    assert "2026-07-02" in draft["body"]
    assert draft["scheduled_dates_for_reviewer"]["reg_x.acknowledge_by"] == "2026-07-10"
    assert draft["requires_human_approval"] is True and draft["sent"] is False
    assert not any(promise in draft["body"].lower() for promise in ("will refund", "will credit", "we accept liability"))


def test_unknown_receipt_draft_does_not_claim_document_date_as_receipt():
    ticket = rules.build_ticket(fields(), "CFPB-CSA-001", rules.system_data(complaint()))
    draft = ticket["acknowledgement_draft"]
    assert draft["scheduled_dates_for_reviewer"] == {}
    assert "2026-06-22" not in draft["body"]
    assert "confirm the applicable response timetable" in draft["body"]


@pytest.mark.parametrize("split,expected_cases,expected_gold", [("test", 90, 86), ("realistic", 6, 7)])
def test_frozen_metadata_recall_independent_of_both_models(split, expected_cases, expected_gold):
    # This regression prevents a change silently losing an already-covered
    # scenario. It does not imply general language or regulatory coverage.
    pack = rules.ROOT / "data/packs/b-extract"
    rows = [json.loads(line) for line in (pack / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()]
    metas = [json.loads(line) for line in (pack / f"{split}.meta.jsonl").read_text(encoding="utf-8").splitlines()]
    seen, total, missed = 0, 0, []
    for row, meta in zip(rows, metas, strict=True):
        if meta["subtask"] != "complaint":
            continue
        case = {"input": row["messages"][1]["content"], "meta": meta["meta"]}
        result = rules.build_ticket(None, None, rules.system_data(case))
        expected = {key for key, value in meta["meta"]["flags"].items() if value}
        missing = expected - set(result["notice_flags"])
        if missing:
            missed.append((meta["id"], sorted(missing)))
        seen += 1
        total += len(expected)
    assert (seen, total) == (expected_cases, expected_gold)
    assert missed == []
