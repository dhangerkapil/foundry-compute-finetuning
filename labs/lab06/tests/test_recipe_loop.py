"""Offline orchestration checks using the pinned cookbook's real recipe code.

Run with the prepared cookbook runtime:
    .venv/programmed-x64/Scripts/python.exe -m unittest labs.lab06.tests.test_recipe_loop

Sampling, rendering, optimization, time, and receipt writes are fixtures. The
SummaryEnv, group builder, judge parser, reward calculation, and trajectory
conversion are real. These tests create no files or Azure requests and make no
claim about model output quality. Other Python environments skip the tests when
the two pinned distributions are unavailable.
"""
from __future__ import annotations

import asyncio
import importlib
import importlib.metadata
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from labs.lab06 import contract, demo


EXPECTED_VERSIONS = {
    "programmed-training": "0.2.1",
    "azure-ai-finetuningsessions": "1.0.0b3",
}
try:
    _versions = {name: importlib.metadata.version(name) for name in EXPECTED_VERSIONS}
    _runtime_problem = (
        None if _versions == EXPECTED_VERSIONS
        else f"Expected {EXPECTED_VERSIONS}; found {_versions}"
    )
except importlib.metadata.PackageNotFoundError as exc:
    _runtime_problem = str(exc)


class _Clock:
    now = 0.0

    def monotonic(self):
        return self.now


class _Renderer:
    """Represent policy and judge prompts with distinct fixture token IDs."""

    def __init__(self, models):
        self.models = models

    def build_generation_prompt(self, messages):
        is_judge = "impartial evaluator" in messages[0]["content"]
        return self.models.ModelInput(chunks=[
            self.models.ModelInputChunk(tokens=[20 if is_judge else 10])
        ])

    def get_stop_sequences(self):
        return [999]

    def parse_response(self, tokens):
        if tokens[0] == 10:
            return {"role": "assistant", "content": "A valid short fictional summary."}, True
        scores = dict.fromkeys(contract.WEIGHTS, 3)
        scores["coverage"] = tokens[1]
        text = json.dumps({"dimensions": [
            {"name": name, "score": score, "reason": "Offline response fixture"}
            for name, score in scores.items()
        ]})
        return {"role": "assistant", "content": text}, True


class _Session:
    def __init__(self, clock, *, expire_on_sample=None):
        self.clock = clock
        self.expire_on_sample = expire_on_sample
        self.checkpoints = {}
        self.calls = []
        self.judge_count = 0
        self.batches = []
        self.optimizer_calls = 0
        self.training_saves = []

    def save_weights_for_sampler(self, *, seq_id, path):
        self.checkpoints[path] = seq_id
        return SimpleNamespace(checkpoint_id=path)

    def sample(self, observation, sampling_params, *, checkpoint_id, num_samples, seq_id=None):
        kind = observation.chunks[0].tokens[0]
        self.calls.append({
            "kind": kind, "checkpoint": checkpoint_id, "seq_id": seq_id,
            "num_samples": num_samples,
        })
        if kind == 20:
            self.judge_count += 1
            tokens = [20, 2 + self.judge_count % 2]
        else:
            tokens = [10]
        if len(self.calls) == self.expire_on_sample:
            # This request started within the bound but finishes after it.
            self.clock.now = demo.LIMITS["max_loop_seconds"] + 1
        return SimpleNamespace(sequences=[
            SimpleNamespace(tokens=tokens, logprobs=[-0.1] * len(tokens))
        ])

    def forward_backward(self, batch, *, loss_fn):
        self.batches.append((batch, loss_fn))
        return {"offline_fixture": True}

    def optim_step(self, adam_params):
        self.optimizer_calls += 1
        return {"offline_fixture": True}

    def save_weights(self, path):
        self.training_saves.append(path)
        return SimpleNamespace(checkpoint_id=path)


@unittest.skipIf(
    _runtime_problem is not None,
    f"Requires the pinned .venv/programmed-x64 cookbook runtime: {_runtime_problem}",
)
class RecipeLoopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Do not replace missing cookbook dependencies with stand-in modules.
        # A broken installation of the pinned runtime should fail visibly.
        cls.models = importlib.import_module("azure.ai.finetuningsessions.models")
        cls.data = importlib.import_module("programmed_training.recipes.llm_judge_rl.data")
        importlib.import_module("programmed_training.recipes.llm_judge_rl.env")
        importlib.import_module("programmed_training.recipes.llm_judge_rl.grader")
        importlib.import_module("programmed_training.rl.data_processing")

    def setUp(self):
        self.clock = _Clock()
        self.receipts = {}
        self.output = Path("__lab06_in_memory_recipe_fixture__")
        sets = {
            split: [
                self.data.BillSumExample(
                    example_id=row["id"], source_split=split, source_index=index,
                    title=row["title"], text=row["text"],
                    reference_summary=row["reference_summary"],
                )
                for index, row in enumerate(rows)
            ]
            for split, rows in contract.examples().items()
        }
        self.enterContext(patch.object(
            demo, "recipe_objects", return_value=(_Renderer(self.models), sets)
        ))
        self.enterContext(patch.object(demo.lifecycle, "_dump", side_effect=self._record))
        # Replace only demo's clock, leaving asyncio's real clock untouched.
        self.enterContext(patch.object(demo, "time", self.clock))

    def _record(self, path, value):
        # Exercise JSON serialization and preserve snapshots without disk writes.
        self.receipts[path.name] = json.loads(json.dumps(value))

    def test_complete_loop_binds_sequences_and_keeps_judge_fixed(self):
        session = _Session(self.clock)
        asyncio.run(demo.run_loop(session, self.output, None))

        summary = self.receipts["summary.json"]
        self.assertEqual(summary["status"], "completed")
        self.assertEqual(len(session.calls), 28)
        self.assertEqual(summary["sample_calls"], 28)
        self.assertTrue(all(call["num_samples"] == 1 for call in session.calls))
        self.assertTrue(all(
            call["seq_id"] == session.checkpoints[call["checkpoint"]]
            for call in session.calls
        ))
        policy = [call for call in session.calls if call["kind"] == 10]
        judges = [call for call in session.calls if call["kind"] == 20]
        self.assertEqual(len(policy), 14)
        self.assertEqual(len(judges), 14)
        self.assertEqual({call["seq_id"] for call in policy}, {0, 1, 2})
        self.assertEqual(
            {(call["checkpoint"], call["seq_id"]) for call in judges},
            {("lab06-step-0", 0)},
        )
        self.assertEqual([len(batch) for batch, _ in session.batches], [4, 4])
        self.assertEqual([loss for _, loss in session.batches], ["importance_sampling"] * 2)
        self.assertTrue(all(
            "mask" not in datum.loss_fn_inputs
            for batch, _ in session.batches for datum in batch
        ))
        self.assertEqual(session.optimizer_calls, 2)
        self.assertEqual(len(summary["updates"]), 2)
        self.assertEqual([u["nonzero_advantages"] for u in summary["updates"]], [4, 4])
        for update in summary["updates"]:
            for group in update["groups"]:
                self.assertAlmostEqual(sum(row["advantage"] for row in group), 0.0)
        expected_ids = set(contract.manifest()["sets"]["validation"])
        self.assertEqual([point["step"] for point in summary["validation"]], [0, 1, 2])
        for point in summary["validation"]:
            self.assertEqual(len(point["rows"]), 2)
            self.assertEqual({row["id"] for row in point["rows"]}, expected_ids)
        self.assertEqual(session.training_saves, ["lab06-final-training-state"])

    def test_last_sample_finishing_after_bound_prevents_final_save(self):
        session = _Session(self.clock, expire_on_sample=28)
        with self.assertRaisesRegex(TimeoutError, "reached its bound"):
            asyncio.run(demo.run_loop(session, self.output, None))

        self.assertEqual(len(session.calls), 28)
        self.assertEqual(session.optimizer_calls, 2)
        self.assertEqual(session.training_saves, [])
        summary = self.receipts["summary.json"]
        self.assertEqual(summary["status"], "failed")
        self.assertEqual(summary["error_type"], "TimeoutError")
        self.assertGreater(summary["elapsed_seconds"], demo.LIMITS["max_loop_seconds"])


if __name__ == "__main__":
    unittest.main()
