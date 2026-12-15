"""T106 serving eval and serve helpers. No network, no tokenizer, no Azure calls."""
import asyncio
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from labs.rle01 import mc2_eval, mc2_serve
from labs.rle01 import run_route_a as ra


class SplitPromptTest(unittest.TestCase):
    def test_round_trip_drops_history_think_block(self):
        prompt = ("<|im_start|>system\ntools and rules<|im_end|>\n"
                  "<|im_start|>user\npacket<|im_end|>\n"
                  "<|im_start|>assistant\n<think>\n\n</think>\n\n<tool_call>\n<function=f>\n</function>\n</tool_call><|im_end|>\n"
                  "<|im_start|>user\n<tool_response>\nok\n</tool_response><|im_end|>\n" + mc2_eval.GEN_SUFFIX)
        self.assertEqual(mc2_eval.split_prompt(prompt), [
            {"role": "system", "content": "tools and rules"},
            {"role": "user", "content": "packet"},
            {"role": "assistant", "content": "<tool_call>\n<function=f>\n</function>\n</tool_call>"},
            {"role": "user", "content": "<tool_response>\nok\n</tool_response>"}])

    def test_refuses_a_thinking_generation_prompt(self):
        with self.assertRaises(ValueError):
            mc2_eval.split_prompt("<|im_start|>user\nx<|im_end|>\n<|im_start|>assistant\n")


STOP = 9  # stands in for <|im_end|>


class FakeTokenizer:
    def decode(self, ids):
        return " ".join(str(i) for i in ids)

    def encode(self, text, add_special_tokens=False):
        return [int(t) for t in text.split()]


class FakeEnv:
    """Two turns: the first action is recorded, the second ends the episode with reward 1."""

    def __init__(self):
        self.actions = []

    async def initial_observation(self):
        return SimpleNamespace(chunks=[SimpleNamespace(tokens=[1, 2, 3])]), [STOP]

    async def step(self, action):
        self.actions.append(list(action))
        done = len(self.actions) == 2
        return SimpleNamespace(reward=1.0 if done else 0.0, metrics={"desk/valid": 1.0}, episode_done=done,
                               next_observation=SimpleNamespace(chunks=[SimpleNamespace(tokens=[1, 2, 3, 4])]),
                               next_stop_condition=[STOP])

    async def close(self):
        pass


class FakeServing:
    def __init__(self, replies):
        self.replies, self.calls = list(replies), []

    def complete(self, model, prompt, seed):
        self.calls.append((model, prompt, seed))
        return self.replies.pop(0)


def chat_reply(token_ids, finish, prompt_ids):
    return {"choices": [{"text": None, "token_ids": token_ids, "finish_reason": finish}],
            "usage": {"prompt_tokens": len(prompt_ids), "completion_tokens": len(token_ids)},
            "prompt_token_ids": prompt_ids}


class RolloutTest(unittest.TestCase):
    def run_rollout(self, replies):
        env, sv = FakeEnv(), FakeServing(replies)
        renderer = SimpleNamespace(tokenizer=FakeTokenizer())
        task = {"case_id": "c1", "bucket": "b", "subtask": "s"}
        with mock.patch.object(mc2_eval.pa, "build_env", return_value=env):
            with mc2_eval.ThreadPoolExecutor(max_workers=1) as pool:
                out = asyncio.run(mc2_eval.rollout(sv, pool, renderer, task, "dep-a", 70))
        return out, env, sv

    def test_chat_token_ids_are_the_action_verbatim(self):
        # Stop finish: token_ids already end in the stop token and are passed unchanged (no second stop appended).
        # Length finish: no stop token, passed unchanged.
        out, env, sv = self.run_rollout([chat_reply([5, 6, STOP], "stop", [1, 2, 3]),
                                         chat_reply([7, 8], "length", [1, 2, 3, 4])])
        self.assertEqual(env.actions, [[5, 6, STOP], [7, 8]])
        self.assertEqual([c[2] for c in sv.calls], [7000, 7001])  # seed * 100 + turn
        self.assertEqual(out["reward"], 1.0)
        self.assertEqual([t["finish"] for t in out["turns"]], ["stop", "length"])

    def test_prompt_ids_exact_compares_server_prompt_with_observation(self):
        out, _, _ = self.run_rollout([chat_reply([5, STOP], "stop", [1, 2, 3]),
                                      chat_reply([6, STOP], "stop", [1, 2, 3, 99])])
        self.assertEqual([t["prompt_ids_exact"] for t in out["turns"]], [True, False])

    def test_text_route_appends_stop_only_on_stop_finish(self):
        out, env, _ = self.run_rollout([
            {"choices": [{"text": "5 6", "finish_reason": "stop"}], "usage": {}},
            {"choices": [{"text": "7", "finish_reason": "length"}], "usage": {}}])
        self.assertEqual(env.actions, [[5, 6, STOP], [7]])
        self.assertIsNone(out["turns"][0]["prompt_ids_exact"])


class LoadPriorTest(unittest.TestCase):
    def test_keeps_only_this_runs_ok_rows_once(self):
        plan = [{"case_id": "c0"}, {"case_id": "c1"}]
        arms, rollouts = {"base": "tgt-new", "step20": "ad-new"}, {"base": 3, "step20": 3}
        rows = [
            {"arm": "base", "case_id": "c0", "rollout": 0, "seed": ra.eval_seed(0, 0), "model": "tgt-new",
             "status": "ok", "reward": 1.0},
            {"arm": "base", "case_id": "c0", "rollout": 0, "seed": ra.eval_seed(0, 0), "model": "tgt-new",
             "status": "ok", "reward": 0.0},  # duplicate key: the first row wins
            {"arm": "base", "case_id": "c1", "rollout": 0, "seed": ra.eval_seed(1, 0), "model": "tgt-new",
             "status": "error"},
            {"arm": "step20", "case_id": "c0", "rollout": 0, "seed": ra.eval_seed(0, 0), "model": "ad-OLD",
             "status": "ok", "reward": 1.0},  # an earlier run's deployment
            {"arm": "step20", "case_id": "c1", "rollout": 1, "seed": 123, "model": "ad-new",
             "status": "ok", "reward": 1.0},  # wrong seed for that case and rollout
            {"arm": "rlesmoke", "case_id": "c0", "rollout": 0, "seed": ra.eval_seed(0, 0), "model": "x",
             "status": "ok", "reward": 1.0},  # arm not in this run
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "episodes.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            with mock.patch.object(mc2_eval.ra, "eval_plan", return_value=plan):
                prior = mc2_eval.load_prior(path, arms, rollouts)
        self.assertEqual(list(prior), [("base", "c0", 0)])
        self.assertEqual(prior[("base", "c0", 0)]["reward"], 1.0)


class ResumeContractTest(unittest.TestCase):
    def test_contract_tracks_policy_tool_and_environment_settings(self):
        base = mc2_eval.eval_contract()

        def short_env(renderer, task, max_trajectory_tokens=8192):
            pass
        for patch in (mock.patch.object(mc2_eval.pa, "SYSTEM", mc2_eval.pa.SYSTEM + " changed"),
                      mock.patch.object(mc2_eval.pa, "MAX_TURNS", 2),
                      mock.patch.object(mc2_eval.pa, "MAX_TOOL_CALLS", 1),
                      mock.patch.object(mc2_eval.pa, "build_env", short_env)):
            with patch:
                self.assertNotEqual(mc2_eval.eval_contract(), base)
        self.assertEqual(mc2_eval.eval_contract(), base)

    def test_contract_tracks_the_extraction_instruction_read_from_training_data(self):
        base = mc2_eval.eval_contract()
        task = mc2_eval.ra.eval_plan()[0]
        real = mc2_eval.pa.source_instruction.__wrapped__(task["subtask"])
        read_text = Path.read_text

        def mutated(self, *a, **k):
            text = read_text(self, *a, **k)
            if self.name != "train.jsonl":
                return text
            rows = []
            for line in text.splitlines():
                row = json.loads(line) if line.strip() else None
                if row and row["messages"][0]["content"] == real:
                    row["messages"][0]["content"] = real + " changed"
                rows.append(json.dumps(row) if row else line)
            return "\n".join(rows)
        try:
            with mock.patch.object(Path, "read_text", mutated):
                mc2_eval.pa.source_instruction.cache_clear()
                self.assertIn(real + " changed", mc2_eval.pa.system_prompt(task))
                self.assertNotEqual(mc2_eval.eval_contract(), base)
        finally:
            mc2_eval.pa.source_instruction.cache_clear()
        self.assertEqual(mc2_eval.eval_contract(), base)

    def test_check_resume_refuses_other_manifests_and_unbound_episodes(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "episodes.jsonl").write_text('{"arm": "base"}\n', encoding="utf-8")
            self.assertIn("no data.json", mc2_eval.check_resume(out, {"m": 1}))
            self.assertFalse((out / "data.json").exists())
            (out / "episodes.jsonl").unlink()
            self.assertIsNone(mc2_eval.check_resume(out, {"m": 1}))  # fresh run: manifest written
            self.assertIsNone(mc2_eval.check_resume(out, {"m": 1}))  # same manifest: resume allowed
            self.assertIn("differs", mc2_eval.check_resume(out, {"m": 2}))


class ServeHelpersTest(unittest.TestCase):
    def test_run_dir_refuses_a_folder_with_receipts(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run-abcde"
            self.assertEqual(mc2_serve.run_dir("abcde", out), out)
            (out / "lifecycle.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(SystemExit):
                mc2_serve.run_dir("abcde", out)

    def test_eval_done_must_name_this_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.assertFalse(mc2_serve.eval_done(out, "new"))
            (out / "eval-done.json").write_text(json.dumps({"at": "x"}), encoding="utf-8")
            self.assertFalse(mc2_serve.eval_done(out, "new"))
            (out / "eval-done.json").write_text(json.dumps({"at": "x", "run_id": "new"}), encoding="utf-8")
            self.assertTrue(mc2_serve.eval_done(out, "new"))

    def clock(self):
        state = {"t": datetime(2026, 12, 15, 19, 0, tzinfo=timezone.utc)}
        return state, (lambda: state["t"]), (lambda s: state.update(t=state["t"] + timedelta(seconds=s)))

    def test_wait_ready_needs_every_model_in_one_round(self):
        state, now, sleep = self.clock()
        answers = iter([False, True, True, True])  # round 1: target fails; round 2: both answer
        result = mc2_serve.wait_ready(lambda m: {"model": m, "ok": next(answers)}, ["tgt", "ad"],
                                      state["t"] + timedelta(hours=2), now=now, sleep=sleep)
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["polls"]), 2)

    def test_wait_ready_gives_up_at_the_budget(self):
        state, now, sleep = self.clock()
        result = mc2_serve.wait_ready(lambda m: {"model": m, "ok": False}, ["tgt"],
                                      state["t"] + timedelta(hours=2), poll_seconds=60, timeout_minutes=5,
                                      now=now, sleep=sleep)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["polls"]), 6)


if __name__ == "__main__":
    unittest.main()
