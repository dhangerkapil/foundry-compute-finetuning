"""Offline checks of the MAI-3 agent loop with a scripted model. Uses T79 train rows only."""
import json
import socket
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent_loop as al  # noqa: E402

sys.path.insert(0, str(al.ROOT / "harness"))
from fsi_ft import gates  # noqa: E402

TRAIN = al.ROOT / "data" / "packs" / "mai-code-repair-r2" / "train.jsonl"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("the agent loop opened a socket")
    monkeypatch.setattr(socket.socket, "connect", refuse)


@pytest.fixture(scope="module")
def rows():
    return [json.loads(line) for line in TRAIN.read_text(encoding="utf-8").splitlines()]


def files(patch):
    return "\n\n".join("### FILE: %s\n```python\n%s\n```" % (p, s.rstrip("\n")) for p, s in patch.items())


def scripted(*responses):
    """A fake model that returns the given responses in order and records what it was sent."""
    seen = []

    def call(messages, tools):
        seen.append({"messages": [dict(m) for m in messages], "tools": tools})
        return responses[len(seen) - 1](messages) if callable(responses[len(seen) - 1]) else responses[len(seen) - 1]
    call.seen = seen
    return call


def test_messages_use_the_developer_role_and_keep_the_task(rows):
    msgs = al.agent_messages(rows[0])
    assert [m["role"] for m in msgs] == ["developer", "user"]
    assert msgs[0]["content"].endswith(al.TOOL_NOTE)
    assert msgs[1] == rows[0]["messages"][1]
    assert rows[0]["messages"][0]["role"] == "system"


def test_a_tool_call_then_the_reference_answer_scores_on_hidden_tests(rows):
    row = rows[0]
    module = row["files_touched"][0][:-3].replace("/", ".")
    call = scripted(
        {"content": None, "finish_reason": "tool_calls", "usage": {"prompt_tokens": 10, "completion_tokens": 5},
         "tool_calls": [{"id": "c1", "name": "run_tests",
                         "arguments": json.dumps({"files": files(row["reference_patch"]),
                                                  "tests": [{"call": module + ".no_such", "expected": 1}]})}]},
        {"content": files(row["reference_patch"]), "finish_reason": "stop", "usage": {"prompt_tokens": 20, "completion_tokens": 7}})
    result = al.rollout(row, call)
    assert result["outcome"] == "passed" and result["score"] >= 0.95
    assert result["tool_calls"] == 1 and result["turns"] == 2 and result["finish_reason"] == "stop"
    assert result["usage"] == {"prompt_tokens": 30, "completion_tokens": 12}
    tool_msg = call.seen[1]["messages"][-1]
    assert tool_msg["role"] == "tool" and tool_msg["tool_call_id"] == "c1"
    assert json.loads(tool_msg["content"])["results"][0]["outcome"] == "unsupported_syntax"
    assert "hidden_tests" not in tool_msg["content"]


def test_running_out_of_tokens_is_an_empty_answer_not_a_crash(rows):
    call = scripted({"content": "", "finish_reason": "length", "usage": {}})
    result = al.rollout(rows[0], call)
    assert result["empty_answer"] and result["finish_reason"] == "length"
    assert result["score"] == 0.0 and result["outcome"] == "no_files"


def test_endless_tool_calls_stop_at_max_turns(rows):
    loop = {"content": None, "finish_reason": "tool_calls",
            "tool_calls": [{"id": "x", "name": "run_tests", "arguments": "not json"}]}
    call = scripted(*([loop] * 3))
    result = al.rollout(rows[0], call, max_turns=3)
    assert result["finish_reason"] == "max_turns" and result["turns"] == 3 and result["score"] == 0.0
    assert "not valid JSON" in call.seen[-1]["messages"][-1]["content"]


@pytest.mark.parametrize("args, reply", [({"files": 123, "tests": []}, "'files' must be a string"),
                                         ({"files": "", "tests": "all"}, "'tests' must be a list"),
                                         ({"files": "", "tests": [1]}, "'tests' must be a list"),
                                         ({"files": "", "tests": [{"call": 5, "expected": 1}]}, None)])
def test_malformed_tool_arguments_get_an_error_reply_and_the_episode_goes_on(rows, args, reply):
    """F811: a model's malformed call is a tool error the model sees, never a crash outside the model call."""
    call = scripted({"content": None, "finish_reason": "tool_calls", "usage": {"prompt_tokens": 1000, "completion_tokens": 500},
                     "tool_calls": [{"id": "c1", "name": "run_tests", "arguments": json.dumps(args)}]},
                    {"content": "no files", "finish_reason": "stop", "usage": {"prompt_tokens": 5, "completion_tokens": 1}})
    result = al.rollout(rows[0], call)
    assert result["turns"] == 2 and result["usage"] == {"prompt_tokens": 1005, "completion_tokens": 501}
    tool_reply = json.loads(call.seen[1]["messages"][-1]["content"])
    if reply:
        assert reply in tool_reply["error"]
    assert result["trace"][0]["tool_results"] == [call.seen[1]["messages"][-1]["content"]]


def test_the_record_keeps_the_exact_graded_answer_and_trace(rows):
    row = rows[0]
    call = scripted({"content": "thinking", "finish_reason": "tool_calls", "usage": {"prompt_tokens": 3, "completion_tokens": 2},
                     "tool_calls": [{"id": "c1", "name": "run_tests", "arguments": json.dumps({"files": "", "tests": []})}]},
                    {"content": files(row["reference_patch"]), "finish_reason": "stop", "usage": {}})
    result = al.rollout(row, call)
    assert result["final"] == files(row["reference_patch"]) and result["outcome"] == "passed"
    assert [t["turn"] for t in result["trace"]] == [1, 2] and result["trace"][0]["usage"] == {"prompt_tokens": 3, "completion_tokens": 2}
    assert result["trace"][0]["tool_calls"][0]["arguments"] == json.dumps({"files": "", "tests": []})
    assert result["trace"][1]["content"] == result["final"] and "tool_results" not in result["trace"][1]


def test_observations_feed_gate1_with_three_rollouts(rows):
    picked = rows[:20]
    answers = {r["id"]: files(r["reference_patch"]) if i % 5 < 3 else "no files" for i, r in enumerate(picked)}

    def model(messages, tools):
        task = next(r for r in picked if r["messages"][1]["content"] == messages[1]["content"])
        return {"content": answers[task["id"]], "finish_reason": "stop"}
    obs = al.observations(picked, model, repeats=3)
    assert len(obs) == 60 and {o["repeat_id"] for o in obs} == {0, 1, 2}
    g1 = gates.gate1(obs, rft=True, pass_threshold=al.PASS_THRESHOLD, n_resamples=1000)
    assert g1["details"]["failure_rate"] == pytest.approx(0.4)
    assert g1["details"]["checks"]["at_least_3_rollouts"] and g1["details"]["checks"]["at_least_20_cases"]
    assert g1["passed"] is True


def test_chat_caller_sends_effort_cap_and_tools_and_normalises_the_reply(rows):
    from types import SimpleNamespace as NS
    sent = {}

    class Completions:
        def create(self, **kwargs):
            sent.update(kwargs)
            call = NS(id="c9", function=NS(name="run_tests", arguments="{}"))
            return NS(choices=[NS(finish_reason="tool_calls", message=NS(content=None, tool_calls=[call]))],
                      usage=NS(prompt_tokens=11, completion_tokens=3))

    client = NS(chat=NS(completions=Completions()))
    call = al.chat_caller(client, "my-mai-deployment")
    reply = call(al.agent_messages(rows[0]), al.TOOLS)
    assert sent["model"] == "my-mai-deployment" and sent["reasoning_effort"] == "low"
    assert sent["max_completion_tokens"] == 16000 and sent["tools"] == al.TOOLS
    assert sent["messages"][0]["role"] == "developer"
    assert reply == {"content": "", "finish_reason": "tool_calls", "usage": {"prompt_tokens": 11, "completion_tokens": 3},
                     "tool_calls": [{"id": "c9", "name": "run_tests", "arguments": "{}"}]}
