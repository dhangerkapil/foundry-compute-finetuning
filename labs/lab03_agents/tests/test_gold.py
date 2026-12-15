"""Rules-derived gold, and an end-to-end offline run: a perfect agent reaches the gold-input ceiling."""
import json
from pathlib import Path

from labs.lab03_agents import agent, gold, score, tools

ROOT = Path(__file__).resolve().parents[3]
OPTIONS = {"max_completion_tokens": 4096}
FULL = ([("extract_fields", {})], [("assign_code", {})], [("apply_rules", {})])


def perfect_run(case):
    """A scripted orchestrator with specialists that answer with the case's gold."""
    fam = tools.family(case["lab"], case["subtask"])
    turns = iter(FULL)

    def respond(instructions, items, tool_list):
        calls = next(turns, [])
        return {"output": [{"type": "function_call", "name": n, "arguments": json.dumps(a), "call_id": n}
                           for n, a in calls] or [{"type": "message"}], "usage": {}}

    # A perfect coder answers what its frozen task defines: for 3D FNOL that is the tool-scope answer (Q162).
    coded = gold.TOOL_SCOPE.get((case["lab"], case["subtask"]), case["code_gold"])

    def call(messages, options):
        return json.dumps(case["extract_gold"] if messages[0]["content"] == fam["extract_prompt"] else coded)
    return agent.run_case({"case_id": case["case_id"], "lab": case["lab"], "subtask": case["subtask"],
                           "context": case["context"]}, instructions="", tool_definitions=None, respond=respond,
                          call=call, extract_options=OPTIONS, code_options=OPTIONS)


def test_submission_gold_carries_regenerated_years_and_a_review_only_advisory():
    found = [c for c in gold.cases("3D", "optimizer", limit=3) if c["subtask"] == "submission"]
    assert len(found) == 3
    for case in found:
        assert type(case["context"]["loss_years_reported"]) is int
        assert "APPETITE_HUMAN_REVIEW" in case["ticket_gold"]["flags"] and case["ticket_gold"]["stp"] is False
        assert case["provenance"]["method"] == "rules_on_generator_gold"
        assert "same rules code" in case["provenance"]["caveat"]


def test_a_perfect_agent_is_always_correct_and_reaches_the_gold_input_ceiling():
    committed = json.loads((ROOT / "evidence/v2/hc5/gold-stp-ceiling.json").read_text(encoding="utf-8"))["splits"]
    for lab, subtask in (("3A", "dispute"), ("3D", "fnol")):
        cases = [c for c in gold.cases(lab, "optimizer") if c["subtask"] == subtask]
        rows = [gold.score_row(c, perfect_run(c), 0) for c in cases]
        assert all(r["correct"] for r in rows)
        summary = score.summarize(rows, [r["eligible"] for r in rows])
        assert summary["escaped_error_rate"] == 0
        expected = committed[f"{lab} {subtask} optimizer"]
        assert sum(r["eligible"] for r in rows) == expected["gold_straight_through"]


def test_a_wrong_ticket_is_scored_wrong():
    case = gold.cases("3D", "optimizer", limit=1)[0]
    decision = perfect_run(case)
    wrong = {**decision, "ticket": {**decision["ticket"], "queue": "somewhere-else"}}
    assert gold.score_row(case, decision, 0)["correct"] is True
    assert gold.score_row(case, wrong, 1)["correct"] is False


def test_fnol_is_scored_against_tool_scope_gold_and_keeps_its_business_gold():
    case = next(c for c in gold.cases("3D", "optimizer", limit=2) if c["subtask"] == "fnol")
    assert case["code_gold"]["code"] and case["ticket_gold"]["proposed_codes"] == case["code_gold"]["code"]
    assert case["ticket_scored"]["proposed_codes"] == [] and case["scoring_rule"] == gold.TOOL_SCOPE_RULE
    assert {k: v for k, v in case["ticket_scored"].items() if k != "proposed_codes"} == \
        {k: v for k, v in case["ticket_gold"].items() if k != "proposed_codes"}
    row = gold.score_row(case, {"case_id": case["case_id"], "eligible": True, "ticket": case["ticket_scored"]}, 0)
    assert row["correct"] and not row["correct_business"] and row["differing_fields"] == []
    row = gold.score_row(case, {"case_id": case["case_id"], "eligible": True, "ticket": case["ticket_gold"]}, 0)
    assert not row["correct"] and row["correct_business"] and row["differing_fields"] == ["proposed_codes"]
    dispute = gold.cases("3A", "optimizer", limit=1)[0]
    assert dispute["ticket_scored"] == dispute["ticket_gold"] and dispute["scoring_rule"] is None


def test_both_golds_report_their_own_differing_fields():
    case = next(c for c in gold.cases("3D", "optimizer", limit=2) if c["subtask"] == "fnol")
    row = gold.score_row(case, {"case_id": case["case_id"], "eligible": True, "ticket": case["ticket_scored"]}, 0)
    assert row["differing_fields"] == [] and row["differing_fields_business"] == ["proposed_codes"]
    row = gold.score_row(case, {"case_id": case["case_id"], "eligible": True, "ticket": case["ticket_gold"]}, 0)
    assert row["differing_fields"] == ["proposed_codes"] and row["differing_fields_business"] == []
