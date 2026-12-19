"""The MAI-3 agent loop and scorer (T92): code repair with a `run_tests` tool, scored on hidden tests.

One rollout gives the model a frozen task (ticket, SPEC.md and source files)
and the `run_tests` tool. The model may call the tool a few times, then
returns its changed files. Only that final answer is graded, by the Lab 4
grader on the task's hidden tests (labs/lab04/r2/repo_grader.py, revision
2.0.0), exactly as in T79. Rollouts become {case_id, repeat_id, score}
observations, the input of the hill-climb gates (harness/fsi_ft/gates.py).

The model call is injected, so the loop runs offline in tests. A live caller
sends Chat Completions with `tools`; it must keep the T79 calling rules: the
system prompt under role `developer`, an explicit reasoning effort and a
finish_reason check (evidence/lab04/t79/README.md, serving parity).

    call = lambda messages, tools: {...}   # returns content, tool_calls, finish_reason, usage
    obs = observations(rows, call, repeats=3)
    gates.gate1(obs, rft=True, pass_threshold=PASS_THRESHOLD)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (HERE, ROOT / "labs" / "lab04" / "r2"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import repo_grader  # noqa: E402
import run_tests as rt  # noqa: E402

MAX_TURNS = 6
PASS_THRESHOLD = 0.5  # the T79 RFT pass threshold; any full pass scores at least 0.95
TOOL_NOTE = ("You can call the run_tests tool with your changed files and tests you write from SPEC.md. It runs them "
             "in the same restricted Python interpreter that grades your answer. The hidden tests are not available. "
             "When you are done, reply with only the changed files in the required format.")
TOOLS = [{"type": "function", "function": {"name": "run_tests", "description": rt.DESCRIPTION, "parameters": rt.SCHEMA}}]


def agent_messages(row):
    """The frozen task messages with the system prompt under role developer and the tool note appended to it."""
    out = []
    for m in row["messages"]:
        if m["role"] in ("system", "developer"):
            out.append({"role": "developer", "content": m["content"].rstrip() + "\n\n" + TOOL_NOTE})
        else:
            out.append(dict(m))
    return out


def _tool_result(row, call):
    """The tool's reply to one call. A malformed call is the model's error, so it gets an error reply and the
    episode goes on (F811); it never becomes a request failure that leaves the quality denominator."""
    try:
        args = json.loads(call.get("arguments") or "{}")
    except json.JSONDecodeError as exc:
        return {"error": "arguments are not valid JSON: " + str(exc)[:120]}
    if call.get("name") != "run_tests":
        return {"error": "unknown tool: " + str(call.get("name"))}
    if not isinstance(args, dict):
        return {"error": "arguments must be an object with 'files' and 'tests'"}
    files, tests = args.get("files", ""), args.get("tests", [])
    if not isinstance(files, str):
        return {"error": "'files' must be a string: '### FILE: path' then one fenced python block per file"}
    if not isinstance(tests, list) or not all(isinstance(t, dict) for t in tests):
        return {"error": "'tests' must be a list of objects with 'call' and 'expected'"}
    try:
        return rt.run_tests(row["repo_files"], files, tests)
    except Exception as exc:  # the tool's own failure on these arguments, reported to the model like a tool server
        return {"error": "the tool could not run these arguments: " + type(exc).__name__ + ": " + str(exc)[:200]}


class RolloutError(RuntimeError):
    """An episode that ended without a grade (F801, F811, F812). It keeps what the episode already spent and
    said: the completed turns, tool calls, token usage, the trace and the final answer. stage is "model" when a
    model call failed (that call's own usage is unknown, so it is counted separately) and "grader" when grading
    the final answer failed (a harness defect, never a model outcome)."""

    def __init__(self, cause, *, turns, tool_calls, usage, finish_reason, trace=None, final=None, stage="model"):
        super().__init__(type(cause).__name__ + ": " + str(cause)[:300])
        self.cause, self.stage = cause, stage
        self.partial = {"turns": turns, "tool_calls": tool_calls, "usage": usage, "finish_reason": finish_reason,
                        "trace": trace or [], "final": final}


def rollout(row, call_model, *, max_turns=MAX_TURNS):
    """One episode on one task. Returns the graded final answer with the episode's trace and counts.

    The record keeps the exact graded answer (final) and every turn's reply and tool result (trace), so a grade
    can be replayed from the record alone (F812). The task messages themselves are the row, bound by its hash."""
    messages = agent_messages(row)
    tool_calls, usage, finish, final, trace = 0, {"prompt_tokens": 0, "completion_tokens": 0}, None, "", []

    def failed(exc, turns, stage):
        return RolloutError(exc, turns=turns, tool_calls=tool_calls, usage=dict(usage), finish_reason=finish,
                            trace=trace, final=final if stage == "grader" else None, stage=stage)
    for turn in range(1, max_turns + 1):
        try:
            response = call_model(messages, TOOLS)
        except Exception as exc:
            raise failed(exc, turn - 1, "model") from exc
        reply = {key: int((response.get("usage") or {}).get(key) or 0) for key in usage}
        for key in usage:
            usage[key] += reply[key]
        finish = response.get("finish_reason")
        calls = response.get("tool_calls") or []
        step = {"turn": turn, "content": response.get("content"), "finish_reason": finish, "usage": reply,
                "tool_calls": [{"id": c.get("id"), "name": c.get("name"), "arguments": c.get("arguments")}
                               for c in calls]}
        trace.append(step)
        if not calls:
            final = response.get("content") or ""
            break
        messages.append({"role": "assistant", "content": response.get("content") or None,
                         "tool_calls": [{"id": c["id"], "type": "function",
                                         "function": {"name": c.get("name"), "arguments": c.get("arguments") or "{}"}}
                                        for c in calls]})
        step["tool_results"] = []
        for c in calls:
            tool_calls += 1
            content = json.dumps(_tool_result(row, c))
            step["tool_results"].append(content)
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": content})
    else:
        turn, finish = max_turns, "max_turns"
    try:
        graded = repo_grader.evaluate(final, row)
    except Exception as exc:
        raise failed(exc, turn, "grader") from exc
    return {"case_id": row["id"], "score": graded["reward"], "outcome": graded["outcome"], "passed": graded["passed"],
            "total": graded["total"], "turns": turn, "tool_calls": tool_calls, "finish_reason": finish,
            "empty_answer": not final.strip(), "usage": usage, "final": final, "trace": trace}


def chat_caller(client, deployment, *, effort="low", max_completion_tokens=16000):
    """A call_model for rollout() over Chat Completions with tools (an OpenAI-compatible client).

    Keeps the T79 calling rules: explicit reasoning effort and a token cap; the developer role comes from
    agent_messages(). Tool calling on a fine-tuned MAI-Code-1.1-Flash deployment is UNVERIFIED until the
    T92 smoke test records it.
    """
    def call(messages, tools):
        response = client.chat.completions.create(model=deployment, messages=messages, tools=tools,
                                                  reasoning_effort=effort, max_completion_tokens=max_completion_tokens)
        choice = response.choices[0]
        message = choice.message
        usage = getattr(response, "usage", None)
        return {"content": message.content or "", "finish_reason": choice.finish_reason,
                "tool_calls": [{"id": c.id, "name": c.function.name, "arguments": c.function.arguments}
                               for c in (message.tool_calls or [])],
                "usage": {"prompt_tokens": getattr(usage, "prompt_tokens", 0) or 0,
                          "completion_tokens": getattr(usage, "completion_tokens", 0) or 0}}
    return call


def observations(rows, call_model, *, repeats=3, max_turns=MAX_TURNS):
    """repeats rollouts per task, as {case_id, repeat_id, score, ...} rows for the gate engine."""
    out = []
    for row in rows:
        for repeat in range(repeats):
            out.append({"repeat_id": repeat, **rollout(row, call_model, max_turns=max_turns)})
    return out
