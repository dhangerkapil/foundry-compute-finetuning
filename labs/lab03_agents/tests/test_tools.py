"""Offline tool tests on the non-sealed HC-3 optimizer split, with fake specialists.

The fake specialist answers with the row's gold extraction and its linked
codes, so the tool path must give the same ticket as adapt() run directly on
gold. No network call is made.
"""
from decimal import Decimal
import json
from pathlib import Path

import pytest

from labs.lab03_agents import tools
from labs.lab03d_claims import appetite
from labs.round3 import workflows

ROOT = Path(__file__).resolve().parents[3]
OPTIONS = {"max_completion_tokens": 4096}


def rows(pack, subtask, limit=None):
    base = ROOT / "data/packs" / pack / "hillclimb/optimizer"
    data = base.with_suffix(".jsonl").read_text(encoding="utf-8").splitlines()
    meta = Path(str(base) + ".meta.jsonl").read_text(encoding="utf-8").splitlines()
    out = [(json.loads(r), json.loads(m)) for r, m in zip(data, meta) if json.loads(m)["subtask"] == subtask]
    return out[:limit] if limit else out


def gold_codes(subtask, meta):
    linked = meta["meta"]["linked_codes"]
    if subtask == "fnol":
        return {"code": [linked["peril"]]}
    if subtask == "submission":
        return {"code": linked["lob"]}
    codes = meta["meta"]["transaction_codes"]
    return {"code": sorted(set(codes)), "transaction_codes": codes}


class Specialist:
    """Answers the extraction prompt with gold and the coding prompt with the linked codes."""

    def __init__(self, fam, extraction, coding):
        self.fam, self.extraction, self.coding, self.calls = fam, extraction, coding, []

    def __call__(self, messages, options):
        self.calls.append((messages, options))
        if messages[0]["content"] == self.fam["extract_prompt"]:
            return json.dumps(self.extraction)
        assert messages[0]["content"] == self.fam["code_prompt"]
        return json.dumps(self.coding)


def run(fam, raw, extraction, coding, context):
    call = Specialist(fam, extraction, coding)
    extracted = tools.extract_fields(call, fam, raw, options=OPTIONS)
    coded = tools.assign_code(call, fam, raw, extracted, options=OPTIONS)
    return tools.apply_rules(fam, extracted, coded, context), call


def context_for(subtask, raw, meta):
    if subtask == "dispute":
        codes = meta["meta"]["transaction_codes"]
        return {"raw_text": raw, "locale": meta["meta"]["locale"],
                "transaction_notice_dates": [meta["meta"]["notice"]["date"]] * len(codes)}
    if subtask == "submission":
        return {"raw_text": raw, "loss_years_reported": 5}
    return {"raw_text": raw}


@pytest.mark.parametrize("pack,lab,subtask", [("a-extract", "3A", "dispute"), ("b-extract", "3D", "fnol")])
def test_tool_path_with_gold_answers_equals_adapt_on_gold(pack, lab, subtask):
    fam = tools.family(lab, subtask)
    for record, meta in rows(pack, subtask, limit=8):
        raw = record["messages"][1]["content"]
        context = context_for(subtask, raw, meta)
        result, call = run(fam, raw, meta["target"], gold_codes(subtask, meta), context)
        direct = workflows.adapt(lab=lab, subtask=subtask, extraction=meta["target"], coding=gold_codes(subtask, meta),
                                 context=context, extract_schema=fam["extract_schema"], code_schema=fam["code_schema"])
        assert result["ticket"] == direct["ticket"]
        assert result["abstentions"] == direct["abstentions"]
        assert len(call.calls) == 2


def test_coder_input_is_the_round3_sequential_request():
    fam = tools.family("3D", "fnol")
    record, meta = rows("b-extract", "fnol", limit=1)[0]
    raw = record["messages"][1]["content"]
    _, call = run(fam, raw, meta["target"], gold_codes("fnol", meta), {"raw_text": raw})
    (extract_messages, _), (code_messages, code_options) = call.calls
    assert extract_messages == [{"role": "system", "content": fam["extract_prompt"]}, {"role": "user", "content": raw}]
    proposal = {"schema_valid": True, "extracted": meta["target"]}
    assert code_messages[1]["content"] == workflows.CODE_INPUT.format(
        packet=raw, proposal=json.dumps(proposal, sort_keys=True, ensure_ascii=False))
    assert code_options == OPTIONS


def test_submission_advisory_is_the_guideline_on_gold_facts_and_never_releases():
    fam = tools.family("3D", "submission")
    checked = 0
    for record, meta in rows("b-extract", "submission", limit=8):
        raw = record["messages"][1]["content"]
        target = meta["target"]
        result, _ = run(fam, raw, target, gold_codes("submission", meta), {"raw_text": raw, "loss_years_reported": 5})
        # Independently from the gold record: its own totals, its own largest paid loss.
        flat = workflows.unbox(target)
        totals = flat["totals"]
        gold_facts = {**flat, "number_of_locations": totals["location_count"], "loss_years_reported": "5",
                      "total_insured_value": totals["total_insured_value"], "total_paid_losses": totals["total_paid"],
                      "largest_single_loss": f"{max(Decimal(r['paid']) for r in flat['losses']):.2f}"}
        if result["ticket"]["computed_totals"] == totals:
            assert result["ticket"]["appetite_advisory"] == appetite.reference(gold_facts)
            checked += 1
        assert "APPETITE_HUMAN_REVIEW" in result["ticket"]["flags"]
        assert result["ticket"]["stp"] is False
        assert "APPETITE_RESPONSE_REQUIRED" not in result["abstentions"]
    assert checked >= 6


def test_invalid_extraction_is_visible_and_never_eligible():
    fam = tools.family("3D", "fnol")
    record, meta = rows("b-extract", "fnol", limit=1)[0]
    raw = record["messages"][1]["content"]
    broken = {key: value for key, value in meta["target"].items() if key != "policy_number"}
    result, _ = run(fam, raw, broken, gold_codes("fnol", meta), {"raw_text": raw})
    assert "SCHEMA_INVALID" in result["abstentions"]
    assert tools.decide(result)["eligible"] is False


def test_orchestrator_can_send_to_review_but_never_release():
    fam = tools.family("3D", "fnol")
    released = [r for r in (run(fam, rec["messages"][1]["content"], m["target"], gold_codes("fnol", m),
                                {"raw_text": rec["messages"][1]["content"]})[0]
                            for rec, m in rows("b-extract", "fnol")) if r["rules_allow_release"]]
    assert released, "the optimizer split has straight-through FNOL cases"
    assert tools.decide(released[0])["eligible"] is True
    assert tools.decide(released[0], ["date_of_loss"])["eligible"] is False


def test_focus_note_is_appended_after_the_packet_and_the_prompt_is_unchanged():
    fam = tools.family("3A", "dispute")
    seen = []
    tools.extract_fields(lambda messages, options: seen.append(messages) or "{}", fam, "PACKET",
                         options=OPTIONS, focus="the later amendment supersedes the first instruction")
    assert seen[0][0] == {"role": "system", "content": fam["extract_prompt"]}
    assert seen[0][1]["content"].startswith("PACKET\n\nOrchestrator focus note")


def test_complaints_need_an_explicit_jurisdiction():
    with pytest.raises(ValueError):
        tools.family("3C", "complaint")
    assert tools.family("3C", "complaint", "UK")["code_name"] == "b-code.complaint_uk"
