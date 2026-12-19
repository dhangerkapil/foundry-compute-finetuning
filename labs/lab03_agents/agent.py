"""The evidence-bound orchestrator loop for the Lab 3 workflow agents.

One case is one Responses conversation. The orchestrator model sees the case
packet and its ingress facts, and has four function tools:

- ``extract_fields`` (optional focus note) asks the extractor specialist;
- ``assign_code`` asks the coder specialist, given the latest extraction;
- ``apply_rules`` builds the proposed ticket in code;
- ``send_to_review`` names fields a person must check.

The orchestrator never writes a field value. The final ticket is always built
in code by ``tools.apply_rules`` from the latest specialist answers, whatever
the model says last. If the model never obtained an extraction and a code,
the case goes to manual intake. ``send_to_review`` can only take a case out
of straight-through processing, never put one in.

Both model calls are injected, so the loop runs offline in tests:

    respond(instructions, input_items, tools) -> {"output": [...], "usage": {...}}
    call(messages, options) -> str            # the specialist, Chat Completions

``respond`` returns Responses output items as plain dicts (``type`` is
``function_call`` with ``name``, ``arguments`` and ``call_id``, or
``message``, ``reasoning`` and so on). Every item is passed back unchanged
on the next turn, followed by one ``function_call_output`` per call.

Tool descriptions come from the agent configuration's ``tools.json``, which
Agent Optimizer may rewrite. Names and parameters are fixed here, because the
optimizer never changes tool types, defaults or required fields.
"""
from __future__ import annotations

import json
from typing import Callable

from jsonschema import Draft202012Validator

from labs.lab03_agents import tools

MAX_TURNS = 8
# Names and parameter schemas are fixed. Descriptions are the baseline and
# can be replaced by an optimized tools.json.
TOOL_SPECS = {
    "extract_fields": ("Ask the extractor specialist to read the case packet and return the structured record. "
                       "Call it first. Optionally pass a short focus note that points at a passage to read "
                       "again; the note can never supply a value.",
                       {"type": "object", "properties": {"focus_note": {"type": "string"}},
                        "required": [], "additionalProperties": False}),
    "assign_code": ("Ask the coder specialist for the case codes, given the packet and the latest extraction. "
                    "Call it after extract_fields.",
                    {"type": "object", "properties": {}, "required": [], "additionalProperties": False}),
    "apply_rules": ("Build the proposed ticket in code from the latest extraction and codes: queue, deadlines, "
                    "clocks, flags and the reasons a person must review it.",
                    {"type": "object", "properties": {}, "required": [], "additionalProperties": False}),
    "send_to_review": ("Name the fields a person must check, with a short reason. This always sends the case "
                       "to a person; it cannot release a case.",
                       {"type": "object", "properties": {"fields": {"type": "array", "items": {"type": "string"}},
                                                         "reason": {"type": "string"}},
                        "required": ["fields", "reason"], "additionalProperties": False}),
}


# Arguments are checked against the fixed parameters before any tool runs: the tools are not
# strict, so a model can send a wrong type, which is answered as a tool error, never a crash.
VALIDATORS = {name: Draft202012Validator(parameters) for name, (_, parameters) in TOOL_SPECS.items()}


def baseline_tools_json() -> list[dict]:
    """The baseline tools.json, in the OpenAI function-calling list format the optimizer reads."""
    return [{"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}
            for name, (description, parameters) in TOOL_SPECS.items()]


def response_tools(definitions: list[dict] | None) -> list[dict]:
    """Responses function tools: fixed names and parameters, descriptions from the configuration."""
    described = {item["function"]["name"]: item["function"].get("description")
                 for item in definitions or [] if isinstance(item, dict) and isinstance(item.get("function"), dict)}
    return [{"type": "function", "name": name, "description": described.get(name) or description,
             "parameters": parameters, "strict": False}
            for name, (description, parameters) in TOOL_SPECS.items()]


def case_input(case: dict) -> str:
    """The user message for one case: the packet and its ingress facts, never gold."""
    ingress = {key: value for key, value in case["context"].items() if key != "raw_text"}
    return json.dumps({"case_id": case["case_id"], "lab": case["lab"], "subtask": case["subtask"],
                       "ingress": ingress, "packet": case["context"]["raw_text"]}, ensure_ascii=False)


def _summary(name, value):
    """What the orchestrator sees from a tool: enough to decide, never a way to edit a value."""
    if name in ("extract_fields", "assign_code"):
        return {"valid": value["valid"], "errors": value["errors"][:10], "answer": value["output"]}
    if name == "apply_rules":
        return {"ticket": value["ticket"], "abstentions": value["abstentions"],
                "rules_allow_release": value["rules_allow_release"]}
    return value


def run_case(case: dict, *, instructions: str, tool_definitions: list[dict] | None, respond: Callable,
             call: tools.Call, extract_options: dict, code_options: dict, max_turns: int = MAX_TURNS) -> dict:
    """Run one case to a decision built in code from tool outputs."""
    jurisdiction = case["context"].get("jurisdiction")
    fam = tools.family(case["lab"], case["subtask"], jurisdiction)
    raw = case["context"]["raw_text"]
    state = {"extraction": None, "coding": None, "review": [], "reasons": []}
    trace, usage, items, specialist_calls = [], [], [{"role": "user", "content": case_input(case)}], []
    turns_used, stopped = 0, "max_turns"
    for turns_used in range(1, max_turns + 1):
        response = respond(instructions, items, response_tools(tool_definitions))
        usage.append(response.get("usage") or {})
        output = response.get("output") or []
        calls = [item for item in output if item.get("type") == "function_call"]
        items = items + list(output)
        if not calls:
            stopped = "answered"
            break
        for item in calls:
            name = item.get("name")
            try:
                args = json.loads(item.get("arguments") or "{}")
            except ValueError:
                args = None
            problems = (sorted(e.message for e in VALIDATORS[name].iter_errors(args))
                        if name in TOOL_SPECS and isinstance(args, dict) else [])
            if not isinstance(args, dict) or name not in TOOL_SPECS:
                result = {"error": "unknown tool or arguments that are not a JSON object"}
            elif problems:
                result = {"error": "arguments do not match the tool's parameters", "details": problems[:5]}
            elif name == "extract_fields":
                state["extraction"], state["coding"] = tools.extract_fields(
                    call, fam, raw, options=extract_options, focus=args.get("focus_note")), None
                specialist_calls.append({"tool": name, **(state["extraction"]["call"] or {})})
                result = _summary(name, state["extraction"])
            elif name == "assign_code":
                if state["extraction"] is None:
                    result = {"error": "call extract_fields first"}
                else:
                    state["coding"] = tools.assign_code(call, fam, raw, state["extraction"], options=code_options)
                    specialist_calls.append({"tool": name, **(state["coding"]["call"] or {})})
                    result = _summary(name, state["coding"])
            elif name == "apply_rules":
                if state["coding"] is None:
                    result = {"error": "call extract_fields and assign_code first"}
                else:
                    result = _summary(name, tools.apply_rules(fam, state["extraction"], state["coding"], case["context"]))
            else:
                state["review"] += args["fields"] or ["case"]
                state["reasons"].append(args["reason"])
                result = {"sent_to_review": sorted(set(state["review"]))}
            trace.append({"tool": name, "arguments": args, "ok": "error" not in result})
            items.append({"type": "function_call_output", "call_id": item.get("call_id"),
                          "output": json.dumps(result, ensure_ascii=False)})
    if state["coding"] is None:
        # Missing answers still go through the rules, as invalid answers, so every escalation the rules
        # read from the packet or the ingress facts (an injury cue, a regulatory notice, a hold) is kept.
        final = tools.apply_rules(fam, state["extraction"] or {"raw": "{}"}, {"raw": "{}"}, case["context"])
        decision = tools.decide(final, state["review"])
        decision["abstentions"] = sorted(set(decision["abstentions"]) | {"SPECIALIST_ANSWERS_MISSING"})
    else:
        final = tools.apply_rules(fam, state["extraction"], state["coding"], case["context"])
        decision = tools.decide(final, state["review"])
    return {"case_id": case["case_id"], "lab": case["lab"], "subtask": case["subtask"], **decision,
            "review_reasons": state["reasons"], "tool_calls": trace, "turns": turns_used, "stopped": stopped,
            "orchestrator_usage": usage, "specialist_calls": specialist_calls,
            "extraction": state["extraction"]["output"] if state["extraction"] else None,
            "coding": state["coding"]["output"] if state["coding"] else None}
