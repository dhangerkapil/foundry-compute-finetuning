"""Integration demonstration: mechanics only, no quality claim.

Q157/F908 lead decision exempts this demonstration from O1 rule 5 / PLAN
section 7's full quality pack. Two-item validation is not a quality result.

Reuses the MIT cookbook's SummaryEnv, LLMJudgeGroupBuilder, exact rubric parser,
factuality cap and trajectory conversion at contract.PIN. The judge transport
is a fixed sampler checkpoint in the same session, rather than Azure OpenAI.
No proprietary model output is used for training. No Fireworks host is created.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
from pathlib import Path
import time

from labs.lab06 import contract
from labs.preview import programmed_smoke as lifecycle

POLICY_TOKENS = 1536
JUDGE_TOKENS = 3072
LIMITS = {"updates": 2, "train": 4, "validation": 2, "group_size": 2,
          "validation_points": 3, "sample_calls_max": 28, "max_loop_seconds": 1200,
          "policy_tokens": POLICY_TOKENS, "judge_tokens": JUDGE_TOKENS,
          "create_timeout_seconds": 300}


def recipe_objects():
    from programmed_training import tokenizer_utils, renderers
    from programmed_training.recipes.llm_judge_rl.data import BillSumExample
    renderer = renderers.get_renderer(contract.RENDERER, tokenizer_utils.get_tokenizer(contract.MODEL))
    sets = {k: [BillSumExample(example_id=r["id"], source_split=k, source_index=i,
                               title=r["title"], text=r["text"], reference_summary=r["reference_summary"])
                for i, r in enumerate(rows)] for k, rows in contract.examples().items()}
    return renderer, sets


def preflight() -> dict:
    """Render actual recipe prompts and validate its parser without Azure."""
    import importlib.metadata
    from programmed_training.recipes.llm_judge_rl.env import build_policy_messages
    from programmed_training.recipes.llm_judge_rl.grader import parse_judge_response, compute_weighted_reward
    from labs.preview.programmed_native import token_count
    renderer, sets = recipe_objects()
    versions = {p: importlib.metadata.version(p) for p in ("programmed-training", "azure-ai-finetuningsessions")}
    if versions != {"programmed-training": "0.2.1", "azure-ai-finetuningsessions": "1.0.0b3"}:
        raise ValueError("Use the pinned cookbook 0.2.1 and sessions SDK 1.0.0b3")
    counts = {k: [token_count(renderer.build_generation_prompt(build_policy_messages(e, word_limit=175)))
                  for e in rows] for k, rows in sets.items()}
    value = {"dimensions": [{"name": k, "score": 1 if k == "factual_consistency" else 4,
                             "reason": "Scripted test, not a model judgment"} for k in contract.WEIGHTS]}
    reward, _, capped = compute_weighted_reward(parse_judge_response(json.dumps(value)))
    if reward != .5 or not capped or max(n for ns in counts.values() for n in ns) > 8192:
        raise ValueError("Recipe fixture or prompt budget failed")
    return {"azure_requests": 0, "versions": versions, "policy_prompt_tokens": counts,
            "rubric_fixture_reward": reward, "manifest": contract.manifest(), "limits": LIMITS}


async def run_loop(session, output, adam_params):
    from dataclasses import asdict
    from azure.ai.finetuningsessions.models import Datum, SamplingParams
    from programmed_training import renderers
    from programmed_training.completers import TokensWithLogprobs
    from programmed_training.recipes.llm_judge_rl.env import LLMJudgeGroupBuilder
    from programmed_training.recipes.llm_judge_rl.grader import (
        JudgeResult, build_judge_messages, judge_response_format,
        parse_judge_response, compute_weighted_reward)
    from programmed_training.rl.types import Trajectory, Transition
    from programmed_training.rl.data_processing import trajectory_to_data
    from labs.preview.programmed_native import token_count

    renderer, sets = recipe_objects()
    started = time.monotonic()
    budget = lifecycle.TokenBudget(ceiling=1_000_000, receipt=output / "token-budget.json",
        basis="Rendered prompt tokens and maximum completion reservations; not billed usage")
    summary = {"status": "running", "qualification": "Integration demonstration: mechanics only, no quality claim",
               "scope_decision": "Q157/F908: full quality evidence pack out of scope",
               "validation_qualification": "2 validation items; selection telemetry; not a quality result",
               "manifest": contract.manifest(), "limits": LIMITS, "validation": [], "updates": [],
               "judge": {"model": contract.MODEL, "mode": "fixed_base_sampler", "calls": []},
               "sample_calls": 0}
    lifecycle._dump(output / "data.json", contract.examples())

    def check():
        if Path(str(output) + ".stop").exists() or time.monotonic() - started >= LIMITS["max_loop_seconds"]:
            raise TimeoutError("Smoke loop reached its bound")

    def persist():
        lifecycle._dump(output / "summary.json", summary)

    sampler_steps = {}

    def save_sampler(step):
        check()
        value = session.save_weights_for_sampler(seq_id=step, path=f"lab06-step-{step}")
        if not value.checkpoint_id:
            raise ValueError("Sampler checkpoint missing")
        sampler_steps[value.checkpoint_id] = step
        return value.checkpoint_id

    sample_lock = asyncio.Lock()

    async def _sample(observation, stop, checkpoint, limit, temperature):
        check()
        if summary["sample_calls"] >= LIMITS["sample_calls_max"]:
            raise ValueError("Sample call ceiling reached")
        count = token_count(observation)
        if count > 8192:
            raise ValueError("Prompt too long; never truncate source")
        budget.reserve({"prefill": count, "cached": count, "sampling": limit})
        summary["sample_calls"] += 1
        persist()
        result = await asyncio.to_thread(session.sample, observation,
            SamplingParams(max_tokens=limit, temperature=temperature, top_p=1., top_k=-1, stop_criteria=stop),
            checkpoint_id=checkpoint, seq_id=sampler_steps[checkpoint], num_samples=1)
        seqs = result.sequences or []
        if len(seqs) != 1:
            raise ValueError("Expected one sampled sequence")
        seq = seqs[0]
        if (not seq.tokens or len(seq.tokens) > limit or seq.logprobs is None
                or len(seq.tokens) != len(seq.logprobs) or not all(math.isfinite(v) for v in seq.logprobs)):
            raise ValueError("Invalid token/log-probability sequence")
        return seq, count

    async def sample(observation, stop, checkpoint, limit, temperature):
        # The recipe grades groups concurrently. Keep the shared SDK session and
        # dispatch guard sequential while preserving the recipe's reward vector.
        async with sample_lock:
            return await _sample(observation, stop, checkpoint, limit, temperature)

    base = save_sampler(0)
    summary["judge"]["checkpoint"] = base

    class FixedBaseJudge:
        """Recipe judge protocol, fixed base weights, exact upstream schema/parser."""
        async def grade(self, example, candidate):
            messages = build_judge_messages(example, candidate)
            # References are generated fixtures, never presented as human gold.
            messages[-1]["content"] += ("\nThe reference in this workshop is generated by code, not human gold. "
                "Return only JSON matching this schema: " + json.dumps(judge_response_format()["json_schema"]["schema"]))
            observation = renderer.build_generation_prompt(messages)
            begin = time.monotonic()
            seq, count = await sample(observation, renderer.get_stop_sequences(), base, JUDGE_TOKENS, 0.)
            message, parsed = renderer.parse_response(seq.tokens)
            text = renderers.get_text_content(message).strip()
            audit = {"id": example.example_id, "checkpoint": base, "output": text,
                     "prompt_tokens": count, "completion_tokens": len(seq.tokens)}
            summary["judge"]["calls"].append(audit)
            persist()
            if not parsed:
                raise ValueError("Judge parse failed; no fabricated zero reward")
            judgment = parse_judge_response(text)
            reward, dimensions, capped = compute_weighted_reward(judgment)
            audit["judgment"] = asdict(judgment)
            persist()
            return JudgeResult(reward, dimensions, capped, 0, 0, (time.monotonic()-begin)*1000, count)

    judge = FixedBaseJudge()

    async def group(example, checkpoint, size):
        builder = LLMJudgeGroupBuilder(renderer=renderer, example=example, judge=judge,
            num_envs=size, word_limit=175, policy_max_tokens=POLICY_TOKENS, dataset_metrics={})
        envs = await builder.make_envs()
        trajectories, candidates = [], []
        try:
            for env in envs:
                observation, stop = await env.initial_observation()
                seq, _ = await sample(observation, stop, checkpoint, POLICY_TOKENS, .7)
                result = await env.step(seq.tokens)
                trajectories.append(Trajectory(transitions=[Transition(ob=observation,
                    ac=TokensWithLogprobs(seq.tokens, seq.logprobs), reward=result.reward,
                    episode_done=result.episode_done, metrics=result.metrics, logs=result.logs)],
                    final_ob=result.next_observation))
                candidates.append(env.candidate)
            grades = await builder.compute_group_rewards(trajectories, envs)
            return trajectories, [{"id": example.example_id, "candidate": candidate, "reward": reward,
                                    "metrics": metrics} for candidate, (reward, metrics) in zip(candidates, grades, strict=True)]
        finally:
            for env in envs:
                await env.close()

    async def evaluate(step, checkpoint):
        rows = []
        for example in sets["validation"]:
            _, receipts = await group(example, checkpoint, 1)
            rows.extend(receipts)
        summary["validation"].append({"step": step, "checkpoint": checkpoint, "rows": rows})
        persist()

    try:
        await evaluate(0, base)
        checkpoint = base
        for step in range(1, 3):
            batch, groups = [], []
            for example in sets["train"][(step-1)*2:step*2]:
                trajectories, rows = await group(example, checkpoint, 2)
                mean = sum(r["reward"] for r in rows) / len(rows)
                for trajectory, row in zip(trajectories, rows, strict=True):
                    row["advantage"] = row["reward"] - mean
                    for datum in trajectory_to_data(trajectory, row["advantage"]):
                        batch.append(Datum(model_input=datum.model_input,
                            loss_fn_inputs={k: v for k, v in datum.loss_fn_inputs.items() if k != "mask"}))
                groups.append(rows)
            check()
            budget.reserve({"training": sum(token_count(d.model_input) for d in batch)})
            fb = lifecycle._plain(session.forward_backward(batch, loss_fn="importance_sampling"))
            check()
            opt = lifecycle._plain(session.optim_step(adam_params))
            summary["updates"].append({"step": step, "groups": groups, "forward_backward": fb,
                "optimizer": opt, "nonzero_advantages": sum(r["advantage"] != 0 for g in groups for r in g)})
            checkpoint = save_sampler(step)
            await evaluate(step, checkpoint)
        check()
        saved = session.save_weights("lab06-final-training-state")
        if not saved.checkpoint_id:
            raise ValueError("Training checkpoint missing")
        summary["training_checkpoint"] = saved.checkpoint_id
        summary["selected"] = contract.select_checkpoint(summary["validation"],
                                                         contract.manifest()["sets"]["validation"])
        summary["status"] = "completed"
    except BaseException as exc:
        summary.update(status="failed", error_type=type(exc).__name__)
        raise
    finally:
        summary["elapsed_seconds"] = time.monotonic() - started
        summary["token_reservations"] = budget.used
        persist()


def exercise(session, output, *, sampling_params=None, adam_params=None):
    return asyncio.run(run_loop(session, output, adam_params))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    parser.add_argument("--watchdog-state", type=Path)
    args = parser.parse_args()
    if args.execute and not (args.approve_billable and args.watchdog_state):
        parser.error("Paid mode requires --execute --approve-billable --watchdog-state")
    from labs.lab00.run_cloud import enabled
    enabled()
    readiness = preflight()
    if not args.execute:
        args.output.mkdir(parents=True, exist_ok=False)
        lifecycle._dump(args.output / "preflight.json", readiness)
        print("Recipe prompts and rubric checked; zero Azure requests.")
        return
    lifecycle._dump(Path(str(args.output) + ".preflight.json"), readiness)
    lifecycle.run_live(args.output, estimate_usd=5., cumulative_before_usd=0.,
        watchdog_state=args.watchdog_state, text_only=False, exercise_fn=exercise,
        manifest_factory=contract.manifest, training_type="GlobalStandard", model=contract.MODEL,
        owner_task="T96", name_prefix="fsi-lab06-judge", limits=LIMITS, deadline_minutes=30)


if __name__ == "__main__":
    main()
