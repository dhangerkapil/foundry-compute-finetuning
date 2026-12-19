"""Lab 3C gold under fallback B (Q176): regenerated ingress and code-independent scoring."""
import json

from labs.lab03_agents import gold, scenario, tools


def test_ingress_is_the_regenerated_first_document_date_and_channel():
    states = scenario.regenerate("b-extract", "complaint", "optimizer")
    cases = gold.cases("3C", "optimizer")
    assert len(cases) == len(states) == 25
    for case in cases:
        state = states[case["case_id"]]["state"]
        assert case["context"]["jurisdiction"] == state["locale"] in ("US", "UK")
        assert case["context"]["received_date"] == state["dates"][0].isoformat()
        assert case["context"]["prior_flags"] == []
        # Consistency only (gold is never an ingress source): the first document is a customer contact
        # that the gold extraction lists.
        customer = {r["date"] for r in case["extract_gold"]["contacts"] if r["party"] == "customer"}
        assert case["context"]["received_date"] in customer


def test_no_business_gold_and_the_scored_gold_has_no_code_fields():
    for case in gold.cases("3C", "optimizer", limit=10):
        assert case["ticket_gold"] is None and case["code_gold"] is None
        assert case["scoring_rule"] == gold.FALLBACK_B_RULE
        assert not set(gold.CODE_FIELDS) & set(case["ticket_scored"])
        assert "CODE_REVIEW" not in case["ticket_scored"]["flags"]


def _decision(case, code):
    fam = tools.family("3C", "complaint", case["context"]["jurisdiction"])
    out = tools.apply_rules(fam, {"raw": json.dumps(case["extract_gold"])}, {"raw": json.dumps({"code": code})},
                            case["context"])
    return {"case_id": case["case_id"], "ticket": out["ticket"], "eligible": out["rules_allow_release"],
            "abstentions": out["abstentions"]}


def test_any_valid_code_scores_correct_and_business_metrics_are_not_measured():
    case = gold.cases("3C", "optimizer", limit=1)[0]
    other = "CFPB-CR-001" if case["context"]["jurisdiction"] == "US" else "FCA-BC-01"
    for code in ([gold.FALLBACK_B_CODE[case["context"]["jurisdiction"]]], [other]):
        row = gold.score_row(case, _decision(case, code), 0)
        assert row["correct"] and row["differing_fields"] == []
        assert row["correct_business"] is None and row["differing_fields_business"] is None
        assert row["gold_flags"] == case["ticket_scored"]["flags"]


def test_a_code_from_the_other_jurisdiction_still_fails():
    case = next(c for c in gold.cases("3C", "optimizer") if c["context"]["jurisdiction"] == "US")
    fam = tools.family("3C", "complaint", "US")
    # The UK code is outside the US coder schema's enum, so the answer is schema-invalid and the case goes to a person.
    out = tools.apply_rules(fam, {"raw": json.dumps(case["extract_gold"])}, {"raw": json.dumps({"code": ["FCA-ATM-01"]})},
                            case["context"])
    row = gold.score_row(case, {"case_id": case["case_id"], "ticket": out["ticket"],
                                "eligible": out["rules_allow_release"], "abstentions": out["abstentions"]}, 0)
    assert not row["correct"] and not row["schema_valid"]
