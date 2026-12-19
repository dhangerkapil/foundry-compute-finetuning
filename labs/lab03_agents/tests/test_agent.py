"""Offline tests of the orchestrator loop with a scripted orchestrator and gold specialists."""
import json
from pathlib import Path

from labs.lab03_agents import agent, tools

ROOT = Path(__file__).resolve().parents[3]
OPTIONS = {"max_completion_tokens": 4096}


def fnol_cases():
    base = ROOT / "data/packs/b-extract/hillclimb/optimizer"
    data = base.with_suffix(".jsonl").read_text(encoding="utf-8").splitlines()
    meta = Path(str(base) + ".meta.jsonl").read_text(encoding="utf-8").splitlines()
    for line, mline in zip(data, meta):
        record, m = json.loads(line), json.loads(mline)
        if m["subtask"] == "fnol":
            raw = record["messages"][1]["content"]
            yield ({"case_id": m["id"], "lab": "3D", "subtask": "fnol", "context": {"raw_text": raw}},
                   m["target"], {"code": [m["meta"]["linked_codes"]["peril"]]})


def specialist(fam, extraction, coding):
    def call(messages, options):
        return json.dumps(extraction if messages[0]["content"] == fam["extract_prompt"] else coding)
    return call


def scripted(*turns):
    """An orchestrator that plays fixed turns and records what it was sent."""
    seen = []

    def respond(instructions, items, tool_list):
        seen.append({"instructions": instructions, "items": list(items), "tools": tool_list})
        calls = turns[len(seen) - 1] if len(seen) <= len(turns) else []
        output = [{"type": "function_call", "name": name, "arguments": json.dumps(args) if isinstance(args, dict) else args,
                   "call_id": f"c{len(seen)}-{i}"} for i, (name, args) in enumerate(calls)]
        return {"output": output or [{"type": "message", "content": [{"type": "output_text", "text": "done"}]}],
                "usage": {"input_tokens": 10, "output_tokens": 5}}
    return respond, seen


def run(case, extraction, coding, respond, **kwargs):
    fam = tools.family("3D", "fnol")
    return agent.run_case(case, instructions="baseline", tool_definitions=agent.baseline_tools_json(), respond=respond,
                          call=specialist(fam, extraction, coding), extract_options=OPTIONS, code_options=OPTIONS, **kwargs)


FULL = ([("extract_fields", {})], [("assign_code", {})], [("apply_rules", {})])


def test_full_tool_path_gives_the_ticket_built_in_code_from_gold_answers():
    fam = tools.family("3D", "fnol")
    for case, extraction, coding in list(fnol_cases())[:6]:
        respond, seen = scripted(*FULL)
        out = run(case, extraction, coding, respond)
        direct = tools.decide(tools.apply_rules(fam, {"raw": json.dumps(extraction)}, {"raw": json.dumps(coding)},
                                                case["context"]))
        assert out["ticket"] == direct["ticket"] and out["eligible"] == direct["eligible"]
        assert out["stopped"] == "answered" and out["turns"] == 4
        assert [t["tool"] for t in out["tool_calls"]] == ["extract_fields", "assign_code", "apply_rules"]
        # Every output item goes back, then one function_call_output per call, matched by call_id.
        last = seen[-1]["items"]
        outputs = [i for i in last if i.get("type") == "function_call_output"]
        assert [o["call_id"] for o in outputs] == ["c1-0", "c2-0", "c3-0"]
        assert json.loads(last[0]["content"])["packet"] == case["context"]["raw_text"]


def test_an_orchestrator_that_skips_the_tools_sends_the_case_to_manual_intake():
    case, extraction, coding = next(fnol_cases())
    out = run(case, extraction, coding, scripted()[0])
    assert "MANUAL_INTAKE" in out["ticket"]["flags"] and out["eligible"] is False
    assert "SPECIALIST_ANSWERS_MISSING" in out["abstentions"]


def test_send_to_review_can_block_but_never_release():
    cases = [c for c in fnol_cases() if run(c[0], c[1], c[2], scripted(*FULL)[0])["eligible"]]
    assert cases, "the optimizer split has straight-through FNOL cases"
    case, extraction, coding = cases[0]
    respond, _ = scripted(*FULL, [("send_to_review", {"fields": ["date_of_loss"], "reason": "two dates"})])
    out = run(case, extraction, coding, respond)
    assert out["eligible"] is False and out["orchestrator_review"] == ["date_of_loss"]
    assert out["rules_allow_release"] is True


def test_tools_out_of_order_or_malformed_are_refused_and_recorded():
    case, extraction, coding = next(fnol_cases())
    respond, seen = scripted([("assign_code", {})], [("apply_rules", {})], [("no_such_tool", {})],
                             [("extract_fields", "not json")])
    out = run(case, extraction, coding, respond)
    assert [t["ok"] for t in out["tool_calls"]] == [False, False, False, False]
    assert out["eligible"] is False
    errors = [json.loads(i["output"]) for i in seen[-1]["items"] if i.get("type") == "function_call_output"]
    assert errors[0] == {"error": "call extract_fields first"}


def test_a_new_extraction_clears_the_old_code():
    case, extraction, coding = next(fnol_cases())
    respond, _ = scripted([("extract_fields", {})], [("assign_code", {})], [("extract_fields", {"focus_note": "page 2"})])
    out = run(case, extraction, coding, respond)
    assert out["coding"] is None and "MANUAL_INTAKE" in out["ticket"]["flags"]


def test_turn_limit_stops_the_loop():
    case, extraction, coding = next(fnol_cases())
    respond, _ = scripted(*([("extract_fields", {})],) * 5)
    out = run(case, extraction, coding, respond, max_turns=3)
    assert out["stopped"] == "max_turns" and out["turns"] == 3


def test_optimized_descriptions_apply_but_names_and_parameters_stay_fixed():
    optimized = agent.baseline_tools_json()
    optimized[0]["function"]["description"] = "Optimized wording"
    optimized[0]["function"]["parameters"] = {"type": "object", "properties": {"value": {"type": "string"}}}
    optimized.append({"type": "function", "function": {"name": "write_value", "description": "x", "parameters": {}}})
    listed = agent.response_tools(optimized)
    assert [t["name"] for t in listed] == list(agent.TOOL_SPECS)
    assert listed[0]["description"] == "Optimized wording"
    assert listed[0]["parameters"] == agent.TOOL_SPECS["extract_fields"][1]


def test_case_input_carries_ingress_but_no_gold():
    case, _, _ = next(fnol_cases())
    sent = json.loads(agent.case_input({**case, "target": "gold", "meta": {"linked_codes": "gold"}}))
    assert set(sent) == {"case_id", "lab", "subtask", "ingress", "packet"}
    assert sent["ingress"] == {} and sent["packet"] == case["context"]["raw_text"]


def injured_case():
    for case, extraction, coding in fnol_cases():
        if case["case_id"] == "b-extract-optimizer-0026":
            return case, extraction, coding


def test_missing_specialist_answers_keep_packet_escalations():
    """F903: an orchestrator cannot drop an injury flag by stopping early."""
    case, extraction, coding = injured_case()
    assert "INJURY_REVIEW" in run(case, extraction, coding, scripted(*FULL)[0])["ticket"]["flags"]
    for turns in ((), ([("extract_fields", {})],), ([("extract_fields", {})], [("assign_code", {})],
                                                     [("extract_fields", {"focus_note": "again"})])):
        out = run(case, extraction, coding, scripted(*turns)[0])
        assert {"INJURY_REVIEW", "MANUAL_INTAKE"} <= set(out["ticket"]["flags"]) and out["eligible"] is False


def test_wrongly_typed_arguments_are_tool_errors_not_crashes():
    """F904: arguments are checked against the fixed parameters before any tool runs."""
    case, extraction, coding = next(fnol_cases())
    respond, seen = scripted([("send_to_review", {"fields": None, "reason": "x"})],
                             [("send_to_review", {"fields": 42, "reason": "x"})],
                             [("extract_fields", {"focus_note": 5})], [("send_to_review", {"fields": ["a"]})])
    out = run(case, extraction, coding, respond)
    assert [t["ok"] for t in out["tool_calls"]] == [False] * 4 and out["orchestrator_review"] == []
    errors = [json.loads(i["output"]) for i in seen[-1]["items"] if i.get("type") == "function_call_output"]
    assert all(e["error"] == "arguments do not match the tool's parameters" for e in errors)


def test_specialist_usage_is_kept_per_call():
    """F905: metered specialist replies keep their deployment and tokens for the cost basis."""
    from labs.lab03_agents.hosted import caseio
    case, extraction, coding = next(fnol_cases())
    fam = tools.family("3D", "fnol")

    def metered(messages, options):
        extract = messages[0]["content"] == fam["extract_prompt"]
        return {"content": json.dumps(extraction if extract else coding), "deployment": "x" if extract else "c",
                "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120}}
    out = agent.run_case(case, instructions="", tool_definitions=None, respond=scripted(*FULL)[0], call=metered,
                         extract_options=OPTIONS, code_options=OPTIONS)
    assert [c["tool"] for c in out["specialist_calls"]] == ["extract_fields", "assign_code"]
    assert caseio.specialist_usage(out) == {"x": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120,
                                                  "calls": 1},
                                            "c": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120,
                                                  "calls": 1}}
    assert json.loads(caseio.render(out))["specialist_usage"]["x"]["total_tokens"] == 120
