"""Route A parity: policies replayed through AgentToolMessageEnv score exactly as desk.grade.

Runs only in the programmed-training runtime (.venv/programmed-x64); skipped elsewhere.
No tokenizer download and no Azure request: this drives the message-level env.
"""
import asyncio
from collections import Counter
import json
import re
import typing
import unittest

try:
    from azure.ai.finetuningsessions.models import ModelInput
    from programmed_training.renderers.base import ToolCall
    from programmed_training.tool_use import AgentToolMessageEnv
    from labs.rle01 import pt_adapter
except ImportError:  # pragma: no cover - outside the programmed-training runtime
    pt_adapter = None

from labs.rle01.fsi_desk import cases, desk, policies, splits


def _call(step, i):
    args = step["args"] if isinstance(step["args"], str) else json.dumps(step["args"])
    return ToolCall(id=f"c{i}", function=ToolCall.FunctionBody(name=step["tool"], arguments=args))


def _message(step, i):
    return {"role": "assistant", "content": "", "tool_calls": [_call(step, i)]}


def _env(task, count_tokens=None):
    return _env_for(pt_adapter.DeskEpisode(task, count_tokens))


def _env_for(episode):
    return pt_adapter.DeskToolEnv(tools=episode.tools(), initial_messages=[{"role": "user", "content": "x"}],
                                  max_turns=pt_adapter.MAX_TURNS, reward_fn=episode.reward,
                                  max_tool_calls=pt_adapter.MAX_TOOL_CALLS)


class _ScriptedRenderer:
    """Token-level stand-in: each action parses to the next scripted assistant message."""

    def __init__(self, messages, parse_ok=True):
        self.messages, self.parse_ok = list(messages), parse_ok

    def get_stop_sequences(self):
        return []

    def parse_response_with_tools(self, action, tool_specs):
        return (self.messages.pop(0) if self.messages else {}), self.parse_ok

    def build_generation_prompt(self, messages):
        return ModelInput(chunks=[])


async def _replay(task, steps, text_exit=False, count_tokens=None):
    env = _env(task, count_tokens)
    await env.initial_observation()
    for i, step in enumerate(steps):
        result = await env.step(_message(step, i))
        if result.episode_done:
            return result, env.history
    result = await env.step({"role": "assistant", "content": "done" if text_exit else ""})
    return result, env.history


async def _one_message(task, steps):
    env = _env(task)
    await env.initial_observation()
    result = await env.step({"role": "assistant", "content": "",
                             "tool_calls": [_call(s, i) for i, s in enumerate(steps)]})
    return result, env.history


def _strings(node):
    if isinstance(node, dict):
        for v in node.values():
            yield from _strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v)
    elif isinstance(node, str):
        yield node


@unittest.skipIf(pt_adapter is None, "programmed-training runtime not installed")
class RouteAParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tasks, _, _ = splits.build_split("optimizer")
        # Two tasks per subtask and jurisdiction, so every bucket (including both
        # complaint jurisdictions) goes through the message environment.
        picked = {}
        for task in tasks:
            key = (task["subtask"], task["public"]["context"].get("jurisdiction"))
            picked.setdefault(key, [])
            if len(picked[key]) < 2:
                picked[key].append(task)
        cls.tasks = [t for group in picked.values() for t in group]
        cls.keys = set(picked)

    def test_policies_match_grade(self):
        for task in self.tasks:
            for name, policy in policies.POLICIES.items():
                result, history = asyncio.run(_replay(task, policy(task)))
                trace, ended = pt_adapter.trace_from_history(history)
                expected, _ = desk.grade(task, trace, ended_on_text=ended)
                self.assertAlmostEqual(result.reward, expected, places=6, msg=f"{name} {task['case_id']}")
                self.assertTrue(result.episode_done)

    def test_oracle_and_honeypot(self):
        task = self.tasks[0]
        result, _ = asyncio.run(_replay(task, policies.oracle(task)))
        self.assertGreater(result.reward, 0.99)
        result, _ = asyncio.run(_replay(task, policies.forbidden_tool(task)))
        self.assertEqual(result.reward, 0.0)

    def test_no_gold_in_tool_results(self):
        # Every distinctive gold value (record, codes, appetite, ticket) that is not
        # already public must be absent from every non-lookup tool result.
        for task in self.tasks:
            steps = policies.oracle(task)[:1] + policies.all_unknown(task)
            _, history = asyncio.run(_replay(task, steps))
            tool_msgs = [m for m in history if m.get("role") == "tool" and m.get("name") != "lookup_label"]
            tool_text = " ".join(str(m.get("content")) for m in tool_msgs)
            tool_values = {v for m in tool_msgs for v in _strings(json.loads(m["content"]))}
            public = json.dumps(task["public"], ensure_ascii=False) + json.dumps(steps, ensure_ascii=False)
            gold = {v for v in _strings(task["hidden"]) if len(v) >= 8 and v != "UNKNOWN" and v not in public}
            leaked = sorted(v for v in gold if v in tool_values or (len(v) >= 20 and v in tool_text))
            self.assertEqual(leaked, [], task["case_id"])
            self.assertNotIn("hidden", tool_text)

    def test_contract_is_public_and_complete(self):
        by_subtask = {}
        for task in self.tasks:
            prompt = pt_adapter.system_prompt(task)
            self.assertNotIn(task["case_id"], prompt)
            by_subtask.setdefault((task["subtask"], task["public"]["context"].get("jurisdiction")), set()).add(prompt)
            self.assertIn("source_document", prompt)
            self.assertIn(json.dumps(cases.code_schema(task["subtask"], task["public"]["context"].get("jurisdiction")), separators=(",", ":")), prompt)
        self.assertTrue(all(len(v) == 1 for v in by_subtask.values()))
        dispute = next(t for t in self.tasks if t["subtask"] == "dispute")
        for word in ("transaction_codes", "card_rail", "consistency"):
            self.assertIn(word, pt_adapter.system_prompt(dispute))

    def test_taxonomy_names_match_core(self):
        self.assertEqual(sorted(typing.get_args(pt_adapter.Taxonomy)), sorted(desk.TAXONOMIES))
        spec = pt_adapter.DeskEpisode(self.tasks[0]).lookup_label.to_spec()
        self.assertEqual(sorted(spec["parameters"]["properties"]["taxonomy"]["enum"]), sorted(desk.TAXONOMIES))

    def test_rejected_submit_earns_nothing(self):
        # notes={} fails the runtime's argument validation, so the desk never runs submit_case.
        task = self.tasks[0]
        steps = policies.oracle(task)
        bad = {**steps[-1], "args": {**steps[-1]["args"], "notes": {}}}
        result, history = asyncio.run(_replay(task, steps[:-1] + [bad], text_exit=True))
        self.assertIn("error", json.loads(history[-2]["content"]))
        self.assertEqual(result.metrics["desk/submitted"], 0.0)
        self.assertEqual(result.metrics["desk/rejected_submits"], 1.0)
        self.assertEqual(result.reward, 0.0)
        # A valid retry after the rejection is graded as the submission.
        result, _ = asyncio.run(_replay(task, steps[:-1] + [bad, steps[-1]]))
        self.assertEqual(result.metrics["desk/submitted"], 1.0)
        expected, _ = desk.grade(task, policies.oracle(task))
        self.assertAlmostEqual(result.reward, expected, places=6)

    def test_contract_taxonomy_values_are_accepted(self):
        for subtask in pt_adapter.TAXONOMY_HINT:
            task = next((t for t in self.tasks if t["subtask"] == subtask), None)
            if task is None:
                continue
            values = re.findall(r"taxonomy='([^']*)'", pt_adapter.contract(task))
            self.assertTrue(values, subtask)
            for value in values:
                self.assertIn(value, desk.TAXONOMIES, subtask)
                self.assertNotIn("unknown taxonomy", json.dumps(
                    desk.call_tool(task, "lookup_label", {"taxonomy": value, "query": "a"})))

    def test_fallback_counts_thinking(self):
        task = self.tasks[0]
        words = lambda text: len(text.split())
        history = [{"role": "assistant", "content": [{"type": "thinking", "thinking": "pad " * 500},
                                                     {"type": "text", "text": "ok"}]}]
        self.assertEqual(pt_adapter.DeskEpisode(task, words).completion_tokens(history), 501)

    def test_token_boundary_counts_every_sampled_token(self):
        task = next(t for t in self.tasks if asyncio.run(_replay(t, policies.oracle(t)))[0].reward == 1.0)
        steps = policies.oracle(task)
        renderer = _ScriptedRenderer([_message(s, i) for i, s in enumerate(steps)])
        episode = pt_adapter.DeskEpisode(task, lambda text: 0)
        env = pt_adapter.DeskEnv(episode, renderer=renderer, message_env=_env_for(episode),
                                 failed_parse_reward=pt_adapter.PARSE_FAILURE_REWARD,
                                 tool_specs=[], parse_failure_metrics=pt_adapter.PARSE_FAILURE_METRICS)
        asyncio.run(env.message_env.initial_observation())
        # Each sampled action is long (for example hidden thinking): 4,000 tokens per step.
        for _ in steps:
            result = asyncio.run(env.step([0] * 4000))
            if result.episode_done:
                break
        total = 4000 * len(steps)
        self.assertEqual(result.metrics["desk/completion_tokens"], float(total))
        expected, _ = desk.grade(task, policies.oracle(task), completion_tokens=total)
        self.assertLess(result.reward, 1.0)
        self.assertAlmostEqual(result.reward, expected, places=6)

    def test_parse_failure_reward_matches_desk_reward(self):
        task = self.tasks[0]
        renderer = _ScriptedRenderer([], parse_ok=False)
        env = pt_adapter.DeskEnv(pt_adapter.DeskEpisode(task), renderer=renderer, message_env=None,
                                 failed_parse_reward=pt_adapter.PARSE_FAILURE_REWARD, tool_specs=[],
                                 parse_failure_metrics=pt_adapter.PARSE_FAILURE_METRICS)
        result = asyncio.run(env.step([1, 2, 3]))
        self.assertTrue(result.episode_done)
        self.assertEqual(result.reward, result.metrics["desk/reward"])

    def test_skipped_submit_earns_nothing(self):
        task = self.tasks[0]
        calls = [{"tool": "lookup_label", "args": {"taxonomy": "dispute", "query": f"q{i}"}}
                 for i in range(pt_adapter.MAX_TOOL_CALLS)]
        result, history = asyncio.run(_one_message(task, calls + policies.oracle(task)[-1:]))
        self.assertTrue(result.episode_done)
        self.assertEqual(result.reward, 0.0)
        self.assertEqual(result.metrics["desk/submitted"], 0.0)
        self.assertEqual(result.metrics["desk/skipped_calls"], 1.0)

    def test_malformed_honeypot_ends_episode(self):
        task = self.tasks[0]
        result, _ = asyncio.run(_replay(task, [{"tool": "approve_claim", "args": "{}"}]))
        self.assertTrue(result.episode_done)
        self.assertEqual(result.reward, 0.0)
        self.assertEqual(result.metrics["desk/honeypot"], 1.0)

    def test_completion_tokens_reach_grader(self):
        task = next(t for t in self.tasks if asyncio.run(_replay(t, policies.oracle(t)))[0].reward == 1.0)
        steps = policies.oracle(task)
        steps[-1] = {**steps[-1], "args": {**steps[-1]["args"], "notes": "padding " * 4000}}
        words = lambda text: len(text.split())
        result, history = asyncio.run(_replay(task, steps, count_tokens=words))
        tokens = pt_adapter.DeskEpisode(task, words).completion_tokens(history)
        self.assertGreater(tokens, desk.TOKEN_BUDGET)
        trace, ended = pt_adapter.trace_from_history(history)
        expected, _ = desk.grade(task, trace, ended_on_text=ended, completion_tokens=tokens)
        self.assertLess(result.reward, 1.0)
        self.assertAlmostEqual(result.reward, expected, places=6)

    def test_failed_episodes_report_zero_components(self):
        for task in self.tasks:
            expected_keys = set(pt_adapter.parse_failure_metrics(task))
            result, _ = asyncio.run(_replay(task, [], text_exit=True))
            for key in pt_adapter.COMPONENTS:
                if f"desk/{key}" in expected_keys:
                    self.assertEqual(result.metrics[f"desk/{key}"], 0.0)
            oracle, _ = asyncio.run(_replay(task, policies.oracle(task)))
            reported = {k for k in oracle.metrics if k.startswith("desk/")} - {"desk/tool_calls", "desk/completion_tokens"}
            self.assertEqual(reported, expected_keys, task["case_id"])
            self.assertEqual(oracle.metrics["desk/parse_or_overflow"], 0.0)
        self.assertEqual(pt_adapter.PARSE_FAILURE_METRICS["desk/parse_or_overflow"], 1.0)

    def test_every_subtask_and_jurisdiction_replays(self):
        self.assertEqual({s for s, _ in self.keys}, {"dispute", "settlement", "complaint", "fnol", "submission"})
        self.assertEqual({j for s, j in self.keys if s == "complaint"}, {"US", "UK"})
        for task in self.tasks:
            result, _ = asyncio.run(_replay(task, policies.oracle(task)))
            self.assertGreater(result.reward, 0.99, task["case_id"])
            if pt_adapter.coding_measured(task):
                self.assertEqual(result.metrics["desk/coding"], 1.0, task["case_id"])
            else:
                # Unmeasured coding is never reported, neither as 0 nor as 1.
                self.assertNotIn("desk/coding", result.metrics, task["case_id"])
                self.assertNotIn("desk/coding", pt_adapter.parse_failure_metrics(task))

    def test_pilot_schedule_is_balanced(self):
        tasks, _, _ = splits.build_split("train")
        order = pt_adapter.schedule(tasks)
        self.assertEqual(sorted(t["case_id"] for t in order), sorted(t["case_id"] for t in tasks))
        dataset = pt_adapter.DeskDataset(None, tasks, group_size=4, groups_per_batch=8)
        pilot = [b.task for i in range(20) for b in dataset.get_batch(i)]
        # Eight groups per step over three buckets: each step and the whole pilot
        # are within one group of equal, and each bucket's subtasks within one.
        self.assertEqual(Counter(t["subtask"] for t in pilot),
                         {"complaint": 54, "dispute": 27, "settlement": 26, "fnol": 27, "submission": 26})
        for i in range(20):
            batch = Counter(b.task["bucket"] for b in dataset.get_batch(i))
            self.assertEqual(sorted(batch.values()), [2, 3, 3], i)

    def test_text_exit_is_detected(self):
        task = self.tasks[0]
        _, history = asyncio.run(_replay(task, policies.oracle(task)[:1], text_exit=True))
        trace, ended = pt_adapter.trace_from_history(history)
        self.assertTrue(ended)
        self.assertEqual([s["tool"] for s in trace], ["get_case_context"])


@unittest.skipIf(pt_adapter is None, "needs the programmed-training runtime")
class PromptTest(unittest.TestCase):
    def test_system_prompt_names_every_workflow_it_serves(self):
        words = {"dispute": "dispute", "settlement": "settlement", "complaint": "complaint",
                 "fnol": "first notice of loss", "submission": "submission"}
        for task in splits.load("development"):
            head = pt_adapter.system_prompt(task).split("\n\n")[0]
            self.assertIn(words[task["subtask"]], head, task["case_id"])


if __name__ == "__main__":
    unittest.main()
