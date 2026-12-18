"""Route A live driver: FSI Intake Desk on Programmed Training.

Stage ``admission`` is a bounded paid smoke: it creates one Qwen3.8-27B LoRA
session, samples two development cases at the base checkpoint, runs one GRPO
update on one train group of two rollouts, saves weights and closes the
session. It proves the adapter, the renderer and the service work together. It
is not the G1 baseline or the pilot, and it makes no improvement claim.

Without ``--execute`` it only renders prompts locally (no Azure requests).
Paid runs need an independent watchdog (labs.preview.programmed_watchdog)
bound to the same output folder, exactly as the Lab 3 preview smokes do.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
from pathlib import Path
import time
from typing import Any

from labs.preview import programmed_smoke as lifecycle
from labs.rle01 import pt_adapter as pa
from labs.rle01.fsi_desk import desk, splits

MAX_SAMPLE_TOKENS = 2048
LOOP_SECONDS = 25 * 60
WATCHDOG_MINUTES = 35
LIMITS = {"baseline_cases": 2, "baseline_rollouts": 1, "updates": 1, "groups": 1, "group_size": 2,
          "max_turns": pa.MAX_TURNS, "max_tool_calls": pa.MAX_TOOL_CALLS, "max_sample_tokens": MAX_SAMPLE_TOKENS,
          "max_trajectory_tokens": 32768, "max_loop_seconds": LOOP_SECONDS, "create_timeout_seconds": 300}


def plan() -> dict[str, Any]:
    """The exact cases the admission stage touches, chosen by the frozen schedule."""
    dev = pa.schedule(splits.load("development"))[:LIMITS["baseline_cases"]]
    train = pa.schedule(splits.load("train"))[:LIMITS["groups"]]
    return {"development": dev, "train": train}


def manifest() -> dict[str, Any]:
    chosen = plan()
    return {"grader": desk.GRADER_VERSION, "schedule_seed": pa.SCHEDULE_SEED,
            "sets": {k: [t["case_id"] for t in v] for k, v in chosen.items()},
            "sha256": {k: hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()
                       for k, v in chosen.items()}}


def token_count(model_input: Any) -> int:
    from programmed_training.rl.message_env import _model_input_token_count
    return _model_input_token_count(model_input)


SAMPLE_TIMEOUT_SECONDS = 240


class SampleTimeout(RuntimeError):
    """One sample call hung (seen live as completion-feed stream failures)."""


async def rollout(session, env, task, checkpoint, budget, check, seed: int | None = None):
    """One episode. With a seed, each turn gets a distinct seed (seed*100+turn),
    so concurrent rollouts of the same case never send identical request bodies
    (the dispatch guard refuses identical POSTs) and the sampling is reproducible
    per (case, rollout). The blocking sample call runs in a worker thread."""
    from azure.ai.finetuningsessions.models import SamplingParams
    from programmed_training.completers import TokensWithLogprobs
    from programmed_training.rl.types import Trajectory, Transition
    transitions, turns = [], []
    observation, stop = await env.initial_observation()
    try:
        for turn in range(pa.MAX_TURNS + 1):
            check()
            count = token_count(observation)
            budget.reserve({"prefill": count, "cached": count, "sampling": MAX_SAMPLE_TOKENS})
            extra = {} if seed is None else {"seed": seed * 100 + turn}
            params = SamplingParams(max_tokens=MAX_SAMPLE_TOKENS, temperature=1.0, top_p=1.0, top_k=-1,
                                    stop_criteria=stop, **extra)
            started = time.monotonic()
            try:
                result = await asyncio.wait_for(
                    asyncio.to_thread(session.sample, observation, params, checkpoint_id=checkpoint, num_samples=1),
                    SAMPLE_TIMEOUT_SECONDS)
            except asyncio.TimeoutError as exc:
                # Not a TimeoutError subclass of ours: one hung sample fails its
                # rollout (recorded and excluded) instead of stopping the stage.
                raise SampleTimeout(f"sample exceeded {SAMPLE_TIMEOUT_SECONDS} s") from exc
            sequences = result.sequences or []
            if len(sequences) != 1:
                raise ValueError("Expected exactly one sampled sequence")
            seq = sequences[0]
            if (not seq.tokens or len(seq.tokens) > MAX_SAMPLE_TOKENS or seq.logprobs is None
                    or len(seq.logprobs) != len(seq.tokens) or not all(math.isfinite(v) for v in seq.logprobs)):
                raise ValueError("Sample lacks finite aligned log probabilities or exceeds its budget")
            step = await env.step(seq.tokens)
            transitions.append(Transition(ob=observation, ac=TokensWithLogprobs(seq.tokens, seq.logprobs),
                reward=step.reward, episode_done=step.episode_done, metrics=step.metrics, logs=step.logs))
            turns.append({"prompt_tokens": count, "completion_tokens": len(seq.tokens),
                          "seconds": round(time.monotonic() - started, 2)})
            observation, stop = step.next_observation, step.next_stop_condition
            if step.episode_done:
                break
        if not transitions or not transitions[-1].episode_done:
            raise ValueError("Episode did not end within its turn limit")
        receipt = {"case_id": task["case_id"], "bucket": task["bucket"], "subtask": task["subtask"],
                   "reward": sum(t.reward for t in transitions), "metrics": transitions[-1].metrics,
                   "turns": turns}
        return Trajectory(transitions=transitions, final_ob=observation), receipt
    finally:
        await env.close()


def exercise(session: Any, output: Path, *, sampling_params: Any = None, adam_params: Any = None) -> dict:
    return asyncio.run(_exercise(session, output, adam_params))


async def _exercise(session, output, adam_params):
    from azure.ai.finetuningsessions.models import Datum
    from programmed_training.rl.data_processing import trajectory_to_data
    renderer = pa.get_renderer()
    chosen = plan()
    lifecycle._dump(output / "data.json", manifest())
    budget = lifecycle.TokenBudget(ceiling=2_000_000, receipt=output / "token-budget.json",
        basis="Actual rendered input tokens; max2048 completion per sample; local reservations, not billed usage")
    summary: dict[str, Any] = {"status": "running", "stage": "admission", "model": pa.MODEL,
                               "renderer": pa.RENDERER, "limits": LIMITS, "baseline": [], "updates": []}
    started = time.monotonic()

    def check():
        if Path(str(output) + ".stop").exists() or time.monotonic() - started >= LOOP_SECONDS:
            raise TimeoutError("Admission stage reached its stop condition")

    def save_sampler(step):
        check()
        result = session.save_weights_for_sampler(seq_id=step, path=f"fsi-desk-step-{step}")
        if not result.checkpoint_id:
            raise ValueError("Sampler save did not produce a checkpoint ID")
        return result.checkpoint_id

    checkpoint = save_sampler(0)
    for task in chosen["development"]:
        _, receipt = await rollout(session, pa.build_env(renderer, task), task, checkpoint, budget, check)
        summary["baseline"].append(receipt)
        lifecycle._dump(output / "metrics.json", summary)
    batch, groups = [], []
    for task in chosen["train"]:
        pairs = [await rollout(session, env, task, checkpoint, budget, check)
                 for env in await pa.DeskGroupBuilder(renderer, task, LIMITS["group_size"]).make_envs()]
        mean = sum(r["reward"] for _, r in pairs) / len(pairs)
        for trajectory, receipt in pairs:
            for datum in trajectory_to_data(trajectory, receipt["reward"] - mean):
                batch.append(Datum(model_input=datum.model_input,
                    loss_fn_inputs={k: v for k, v in datum.loss_fn_inputs.items() if k != "mask"}))
        groups.append([r for _, r in pairs])
    check()
    update: dict[str, Any] = {"step": 1, "groups": groups, "datums": len(batch),
                              "nonzero_advantages": sum(r["reward"] != sum(x["reward"] for x in g) / len(g)
                                                        for g in groups for r in g)}
    if batch:
        budget.reserve({"training": sum(token_count(d.model_input) for d in batch)})
        update["training"] = lifecycle._plain(session.forward_backward(batch, loss_fn="importance_sampling"))
        check()
        update["optimizer"] = lifecycle._plain(session.optim_step(adam_params))
    summary["updates"].append(update)
    lifecycle._dump(output / "metrics.json", summary)
    save_sampler(1)
    final = session.save_weights("fsi-desk-admission-final")
    if not final.checkpoint_id:
        raise ValueError("Final training checkpoint did not complete")
    summary.update(status="completed", training_checkpoint=final.checkpoint_id,
                   elapsed_seconds=round(time.monotonic() - started, 1), token_reservations=budget.used,
                   qualification="Admission smoke only: two baseline episodes and one update; no improvement claim")
    lifecycle._dump(output / "metrics.json", summary)
    return summary


# --- G1 baseline, 20-step pilot and paired evaluation -----------------------
# G1 and the trained arm sample the same development cases with the same
# per-(case, rollout) seeds, so the paired comparison uses common random numbers.
EVAL_ROLLOUTS, EVAL_SEED = 3, 7_000_000
PILOT = {"steps": 20, "groups_per_batch": 8, "group_size": 4, "learning_rate": 4e-5, "concurrency": 32,
         "train_seconds": 40 * 60, "loop_seconds": 56 * 60, "watchdog_minutes": 60}
G1 = {"concurrency": 32, "loop_seconds": 45 * 60, "watchdog_minutes": 50}
# A pilot step takes about 4 minutes live, so 20 steps span two sessions of at
# most 60 minutes: the second resumes from the first's saved training state.
SEGMENT: dict[str, Any] = {"start_step": 1, "from_checkpoint": None}
STAGE_LIMITS = {
    "g1": {"split": "development", "rollouts_per_case": EVAL_ROLLOUTS, "max_turns": pa.MAX_TURNS,
           "max_tool_calls": pa.MAX_TOOL_CALLS, "max_sample_tokens": MAX_SAMPLE_TOKENS,
           "max_trajectory_tokens": 32768, "concurrency": G1["concurrency"], "max_loop_seconds": G1["loop_seconds"],
           "create_timeout_seconds": 300},
    "pilot": {"steps": PILOT["steps"], "groups_per_batch": PILOT["groups_per_batch"],
              "group_size": PILOT["group_size"], "learning_rate": PILOT["learning_rate"],
              "eval_split": "development", "eval_rollouts_per_case": EVAL_ROLLOUTS, "max_turns": pa.MAX_TURNS,
              "max_tool_calls": pa.MAX_TOOL_CALLS, "max_sample_tokens": MAX_SAMPLE_TOKENS,
              "max_trajectory_tokens": 32768, "concurrency": PILOT["concurrency"],
              "max_train_seconds": PILOT["train_seconds"], "max_loop_seconds": PILOT["loop_seconds"],
              "create_timeout_seconds": 300}}


def eval_plan() -> list[dict]:
    """Every development case, in the frozen balanced schedule, with its seed index."""
    return pa.schedule(splits.load("development"))


def eval_seed(case_index: int, rollout_index: int) -> int:
    return EVAL_SEED + case_index * 10 + rollout_index


def pilot_plan() -> list[list[dict]]:
    """The 20 training batches of 8 cases (the first 160 of the frozen train schedule)."""
    data = pa.DeskDataset(None, splits.load("train"), PILOT["group_size"], PILOT["groups_per_batch"])
    return [[g.task for g in data.get_batch(step)] for step in range(PILOT["steps"])]


def _sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def bindings(tasks: list[dict]) -> dict[str, str]:
    """What the model and the grader actually see for these cases: the frozen
    task digests (packet, context and gold), the rendered system prompts, the
    tool definitions and the grader source fingerprint."""
    tools = [[tool.to_spec() for tool in pa.DeskEpisode(t, None).tools()] for t in tasks]
    return {"grader_fingerprint": desk.grader_fingerprint(),
            "tasks": _sha([splits.task_digest(t) for t in tasks]),
            "prompts": _sha([pa.system_prompt(t) for t in tasks]), "tools": _sha(tools)}


def stage_manifest(stage: str) -> dict[str, Any]:
    development = eval_plan()
    sets = {"development": [t["case_id"] for t in development]}
    bound = {"development": bindings(development)}
    if stage == "pilot":
        batches = pilot_plan()
        sets["train_batches"] = [[t["case_id"] for t in batch] for batch in batches]
        bound["train_batches"] = bindings([t for batch in batches for t in batch])
    return {"grader": desk.GRADER_VERSION, "schedule_seed": pa.SCHEDULE_SEED, "eval_seed_base": EVAL_SEED,
            "eval_rollouts": EVAL_ROLLOUTS, "stage": stage, "sets": sets, "bindings": bound,
            "sha256": {k: _sha(v) for k, v in sets.items()}}


def expected_attempts(case_ids: list[str]) -> list[tuple[str, int, int]]:
    """One (case, rollout, seed) per scheduled development episode."""
    return [(c, r, eval_seed(i, r)) for i, c in enumerate(case_ids) for r in range(EVAL_ROLLOUTS)]


def schedule_problems(rows: list[dict], case_ids: list[str], arm: str) -> list[str]:
    """Exactly one recorded attempt (ok or error) per scheduled episode."""
    from collections import Counter
    want = Counter(expected_attempts(case_ids))
    got = Counter((r.get("case_id"), r.get("rollout"), r.get("seed")) for r in rows)
    problems = []
    missing, extra = want - got, got - want
    if missing:
        problems.append(f"{arm}: {sum(missing.values())} scheduled attempts missing")
    if extra:
        problems.append(f"{arm}: {sum(extra.values())} attempts outside the schedule or duplicated")
    return problems


class Ledger:
    """Append-only JSONL receipts, one line per episode or step, written as they finish."""

    def __init__(self, path: Path):
        self.path = path

    def write(self, row: dict) -> None:
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, sort_keys=True, default=str) + "\n")


async def evaluate(session, renderer, checkpoint, arm, budget, check, ledger, concurrency):
    """EVAL_ROLLOUTS seeded episodes per development case. A rollout that fails
    for an infrastructure reason (sample error, timeout) is recorded as an error
    and excluded, never scored as 0."""
    gate = asyncio.Semaphore(concurrency)

    async def one(index, task, r):
        async with gate:
            try:
                _, receipt = await rollout(session, pa.build_env(renderer, task), task, checkpoint, budget, check,
                                           seed=eval_seed(index, r))
                row = {"arm": arm, "rollout": r, "seed": eval_seed(index, r), "status": "ok", **receipt}
            except TimeoutError:
                raise
            except Exception as exc:  # noqa: BLE001 - recorded, excluded and counted
                row = {"arm": arm, "rollout": r, "seed": eval_seed(index, r), "status": "error",
                       "case_id": task["case_id"], "bucket": task["bucket"], "subtask": task["subtask"],
                       "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
            ledger.write(row)
            return row
    jobs = [one(i, t, r) for i, t in enumerate(eval_plan()) for r in range(EVAL_ROLLOUTS)]
    return await asyncio.gather(*jobs)


def summarize(rows: list[dict]) -> dict[str, Any]:
    ok = [r for r in rows if r.get("status") == "ok"]
    def mean(xs):
        return round(sum(xs) / len(xs), 4) if xs else None
    out = {"episodes": len(rows), "errors": len(rows) - len(ok), "mean_reward": mean([r["reward"] for r in ok])}
    for key in ("bucket", "subtask"):
        out[f"by_{key}"] = {v: mean([r["reward"] for r in ok if r[key] == v]) for v in sorted({r[key] for r in ok})}
    for metric in ("desk/submitted", "desk/honeypot", "desk/text_exit", "desk/valid", "desk/parse_or_overflow"):
        out[metric] = mean([float(r["metrics"].get(metric, 0.0)) for r in ok])
    return out


def exercise_g1(session: Any, output: Path, *, sampling_params: Any = None, adam_params: Any = None) -> dict:
    return asyncio.run(_exercise_g1(session, output))


async def _exercise_g1(session, output):
    renderer = pa.get_renderer()
    lifecycle._dump(output / "data.json", stage_manifest("g1"))
    budget = lifecycle.TokenBudget(ceiling=40_000_000, receipt=output / "token-budget.json",
        basis="Actual rendered input tokens; max2048 completion per sample; local reservations, not billed usage")
    started = time.monotonic()

    def check():
        if Path(str(output) + ".stop").exists() or time.monotonic() - started >= G1["loop_seconds"]:
            raise TimeoutError("G1 stage reached its stop condition")
    checkpoint = session.save_weights_for_sampler(seq_id=0, path="fsi-desk-g1-base").checkpoint_id
    if not checkpoint:
        raise ValueError("Sampler save did not produce a checkpoint ID")
    rows = await evaluate(session, renderer, checkpoint, "base", budget, check,
                          Ledger(output / "episodes.jsonl"), G1["concurrency"])
    summary = {"status": "completed", "stage": "g1", "model": pa.MODEL, "renderer": pa.RENDERER,
               "limits": STAGE_LIMITS["g1"], "base": summarize(rows), "token_reservations": budget.used,
               "elapsed_seconds": round(time.monotonic() - started, 1),
               "episodes_sha256": _file_sha(output / "episodes.jsonl")}
    lifecycle._dump(output / "metrics.json", summary)
    return summary


def exercise_pilot(session: Any, output: Path, *, sampling_params: Any = None, adam_params: Any = None) -> dict:
    return asyncio.run(_exercise_pilot(session, output))


async def _exercise_pilot(session, output):
    from azure.ai.finetuningsessions.models import AdamParams, Datum
    from programmed_training.rl.data_processing import trajectory_to_data
    renderer = pa.get_renderer()
    lifecycle._dump(output / "data.json", stage_manifest("pilot"))
    budget = lifecycle.TokenBudget(ceiling=80_000_000, receipt=output / "token-budget.json",
        basis="Actual rendered input tokens; max2048 completion per sample; local reservations, not billed usage")
    adam = AdamParams(learning_rate=PILOT["learning_rate"], beta1=0.9, beta2=0.999, eps=1e-8, weight_decay=0.0)
    steps_ledger, ledger = Ledger(output / "pilot-ledger.jsonl"), Ledger(output / "episodes.jsonl")
    summary: dict[str, Any] = {"status": "running", "stage": "pilot", "model": pa.MODEL, "renderer": pa.RENDERER,
                               "limits": STAGE_LIMITS["pilot"], "segment_start_step": SEGMENT["start_step"],
                               "resumed_from": SEGMENT["from_checkpoint"], "steps": []}
    started = time.monotonic()

    def check():
        if Path(str(output) + ".stop").exists() or time.monotonic() - started >= PILOT["loop_seconds"]:
            raise TimeoutError("Pilot stage reached its stop condition")

    def save_sampler(step):
        check()
        result = session.save_weights_for_sampler(seq_id=step, path=f"fsi-desk-pilot-step-{step}")
        if not result.checkpoint_id:
            raise ValueError("Sampler save did not produce a checkpoint ID")
        return result.checkpoint_id

    checkpoint = save_sampler(SEGMENT["start_step"] - 1)
    gate = asyncio.Semaphore(PILOT["concurrency"])

    async def train_rollout(step, g, k, task):
        async with gate:
            env = pa.build_env(renderer, task)
            try:
                trajectory, receipt = await rollout(session, env, task, checkpoint, budget, check,
                                                    seed=9_000_000 + step * 1000 + g * 10 + k)
                ledger.write({"arm": "train", "step": step, "group": g, "rollout": k, "status": "ok", **receipt})
                return trajectory, receipt
            except TimeoutError:
                raise
            except Exception as exc:  # noqa: BLE001 - dropped from its group and counted
                ledger.write({"arm": "train", "step": step, "group": g, "rollout": k, "status": "error",
                              "case_id": task["case_id"], "error": f"{type(exc).__name__}: {str(exc)[:300]}"})
                return None

    stopped_early = None
    for step, batch_tasks in enumerate(pilot_plan(), start=1):
        if step < SEGMENT["start_step"]:
            continue
        if time.monotonic() - started >= PILOT["train_seconds"]:
            stopped_early = f"train time budget reached before step {step}"
            break
        t0 = time.monotonic()
        results = await asyncio.gather(*[train_rollout(step, g, k, task) for g, task in enumerate(batch_tasks)
                                         for k in range(PILOT["group_size"])])
        batch, rewards, active, errors = [], [], 0, sum(r is None for r in results)
        for g in range(len(batch_tasks)):
            pairs = [p for p in results[g * PILOT["group_size"]:(g + 1) * PILOT["group_size"]] if p is not None]
            if len(pairs) < 2:
                continue
            mean = sum(r["reward"] for _, r in pairs) / len(pairs)
            rewards += [r["reward"] for _, r in pairs]
            if all(r["reward"] == mean for _, r in pairs):
                continue  # zero advantage: contributes no gradient
            active += 1
            for trajectory, receipt in pairs:
                for datum in trajectory_to_data(trajectory, receipt["reward"] - mean):
                    batch.append(Datum(model_input=datum.model_input,
                        loss_fn_inputs={k: v for k, v in datum.loss_fn_inputs.items() if k != "mask"}))
        row: dict[str, Any] = {"step": step, "cases": [t["case_id"] for t in batch_tasks],
                               "mean_reward": round(sum(rewards) / len(rewards), 4) if rewards else None,
                               "rollouts": len(rewards), "rollout_errors": errors, "active_groups": active,
                               "datums": len(batch), "sampler_checkpoint": checkpoint}
        if batch:
            check()
            budget.reserve({"training": sum(token_count(d.model_input) for d in batch)})
            row["forward_backward"] = lifecycle._plain(session.forward_backward(batch, loss_fn="importance_sampling"))
            check()
            row["optim_step"] = lifecycle._plain(session.optim_step(adam))
            checkpoint = save_sampler(step)
        row["seconds"] = round(time.monotonic() - t0, 1)
        steps_ledger.write(row)
        summary["steps"].append({k: row[k] for k in ("step", "mean_reward", "rollouts", "rollout_errors",
                                                     "active_groups", "datums", "seconds")})
        lifecycle._dump(output / "metrics.json", summary)
    summary["steps_completed"] = len(summary["steps"])
    summary["last_step"] = summary["steps"][-1]["step"] if summary["steps"] else SEGMENT["start_step"] - 1
    summary["stopped_early"] = stopped_early
    summary["trained_checkpoint"] = checkpoint
    lifecycle._dump(output / "metrics.json", summary)
    # Save the resumable training state first, so a later segment can continue.
    try:
        final = session.save_weights(f"fsi-desk-pilot-step-{summary['last_step']}-state")
        summary["training_checkpoint"] = final.checkpoint_id
        summary["resume_from"] = {"source_session_id": getattr(session, "session_id", None),
                                  "checkpoint_id": final.checkpoint_id, "next_step": summary["last_step"] + 1}
    except Exception as exc:  # noqa: BLE001 - recorded; the eval can still run
        summary["training_checkpoint_error"] = f"{type(exc).__name__}: {str(exc)[:300]}"
    lifecycle._dump(output / "metrics.json", summary)
    if summary["last_step"] >= PILOT["steps"]:
        rows = await evaluate(session, renderer, checkpoint, "trained", budget, check, ledger, PILOT["concurrency"])
        summary["trained_eval"] = summarize(rows)
    else:
        summary["trained_eval"] = None
        summary["segment"] = (f"partial segment: steps {SEGMENT['start_step']}-{summary['last_step']} of "
                              f"{PILOT['steps']}; resume from resume_from, evaluate after step {PILOT['steps']}")
    summary.update(status="completed", token_reservations=budget.used,
                   elapsed_seconds=round(time.monotonic() - started, 1),
                   episodes_sha256=_file_sha(output / "episodes.jsonl"))
    lifecycle._dump(output / "metrics.json", summary)
    return summary


def paired(base_rows: list[dict], trained_rows: list[dict], resamples: int = 10_000, seed: int = 20261215,
           expected: list[str] | None = None) -> dict:
    """Case-level paired difference (trained minus base) of the mean reward over
    each case's ok rollouts, with a case-bootstrap 95% percentile CI. Cases
    without an ok rollout in both arms are dropped and counted, including cases
    that failed in both arms (from ``expected`` or every case id seen)."""
    import random

    def per_case(rows):
        acc: dict[str, list[float]] = {}
        for r in rows:
            if r.get("status") == "ok":
                acc.setdefault(r["case_id"], []).append(r["reward"])
        return {k: sum(v) / len(v) for k, v in acc.items()}
    base, trained = per_case(base_rows), per_case(trained_rows)
    cases = sorted(set(base) & set(trained))
    universe = set(expected) if expected is not None else {r["case_id"] for r in base_rows + trained_rows}
    diffs = [trained[c] - base[c] for c in cases]
    rng = random.Random(seed)
    boots = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(resamples)) if diffs else []
    lo, hi = (boots[int(0.025 * resamples)], boots[int(0.975 * resamples) - 1]) if boots else (None, None)
    mean_diff = sum(diffs) / len(diffs) if diffs else None
    verdict = ("unavailable (no paired cases)" if not cases else "improvement" if lo > 0
               else "regression" if hi < 0 else "no significant difference")
    return {"cases_paired": len(cases), "cases_dropped": len(universe | set(base) | set(trained)) - len(cases),
            "base_mean": round(sum(base[c] for c in cases) / len(cases), 4) if cases else None,
            "trained_mean": round(sum(trained[c] for c in cases) / len(cases), 4) if cases else None,
            "mean_difference": None if mean_diff is None else round(mean_diff, 4),
            "ci95": [None if lo is None else round(lo, 4), None if hi is None else round(hi, 4)],
            "method": f"case bootstrap, {resamples} resamples, seed {seed}, percentile interval",
            "verdict": verdict}


def paired_strata(base_rows: list[dict], trained_rows: list[dict], expected: dict[str, str] | None = None,
                  key: str = "bucket") -> dict:
    """paired() within each bucket or subtask, with the same bootstrap seed.
    ``expected`` maps case_id to its stratum so cases that failed in both arms
    still count as dropped."""
    labels = {r["case_id"]: r[key] for r in base_rows + trained_rows if key in r}
    if expected:
        labels.update(expected)
    out = {}
    for value in sorted(set(labels.values())):
        ids = {c for c, v in labels.items() if v == value}
        result = paired([r for r in base_rows if r["case_id"] in ids],
                        [r for r in trained_rows if r["case_id"] in ids], expected=sorted(ids))
        if len(ids) < 30:
            result["note"] = f"{len(ids)} cases: wide interval; read with caution"
        out[value] = result
    return out


def _arm_manifest(episodes: Path) -> dict:
    """The stage manifest (data.json) written next to an episodes file by the run that produced it."""
    path = episodes.parent / "data.json"
    if not path.exists():
        raise SystemExit(f"--compare: no run manifest {path}; refusing to pair unbound episodes")
    return json.loads(path.read_text(encoding="utf-8"))


ARM_SOURCES = {"base": ("g1", "base"), "trained": ("pilot", "trained_eval")}

# Runs that finished before metrics.json carried an episodes digest, pinned retrospectively (F1056).
# Basis: the digests J1959's own --compare wrote into evidence/v2/rle/t104/paired-eval.json at
# 2026-12-16T20:44:51Z, before any later read of the files; see evidence/v2/rle/t104/README.md.
PINNED_EPISODES = {
    "outputs/t104-live/g1-2/episodes.jsonl": "b82bc43f48524090e963df57b8fea081720f094dead53a3962111b0a28aaa4bf",
    "outputs/t104-live/pilot-5/episodes.jsonl": "5c173be8553a585c4940bafe9e2e5934caa30a92969a3ce2f4211ca746a8a613",
    # Committed byte-identical copies of the same two files (F1099), so --compare runs in any clone.
    "evidence/v2/rle/t104/g1/episodes.jsonl": "b82bc43f48524090e963df57b8fea081720f094dead53a3962111b0a28aaa4bf",
    "evidence/v2/rle/t104/pilot/segment-5/episodes.jsonl": "5c173be8553a585c4940bafe9e2e5934caa30a92969a3ce2f4211ca746a8a613",
}


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified_arm(episodes: Path, arm: str, live: dict | None = None) -> tuple[list[dict], dict, str]:
    """Load one completed arm and prove it belongs to the frozen run it claims.

    The episodes file must be the ``episodes.jsonl`` its own run wrote, beside
    that run's manifest (data.json) and completed metrics.json. The manifest's
    development list, its hash and its task, prompt, tool and grader bindings
    are recomputed against the installed frozen split, and the arm's summary
    in metrics.json must equal the summary recomputed from the scheduled rows,
    so rows from another run or grader cannot be paired under this manifest.
    Returns (rows, manifest, sha256 of the episodes file)."""
    stage, key = ARM_SOURCES[arm]
    live = live or stage_manifest("g1")
    problems = []
    if episodes.name != "episodes.jsonl" or not episodes.exists():
        raise SystemExit(f"{arm}: {episodes} is not a run's episodes.jsonl")
    run = _arm_manifest(episodes)
    dev = run.get("sets", {}).get("development")
    if run.get("stage") != stage:
        problems.append(f"{arm}: run stage {run.get('stage')} is not {stage}")
    if run.get("grader") != live["grader"]:
        problems.append(f"{arm}: grader {run.get('grader')} is not the installed {live['grader']}")
    if dev != live["sets"]["development"]:
        problems.append(f"{arm}: development case list differs from the frozen split")
    if run.get("sha256", {}).get("development") != _sha(dev) or _sha(dev) != live["sha256"]["development"]:
        problems.append(f"{arm}: development hash does not match its case list and the frozen split")
    if run.get("bindings", {}).get("development") != live["bindings"]["development"]:
        problems.append(f"{arm}: tasks, prompts, tools or grader fingerprint differ from the installed ones")
    if (run.get("eval_seed_base"), run.get("eval_rollouts")) != (EVAL_SEED, EVAL_ROLLOUTS):
        problems.append(f"{arm}: eval seeds or rollouts per case differ from the frozen plan")
    raw = episodes.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    metrics_path = episodes.parent / "metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    receipt = metrics.get("episodes_sha256") or PINNED_EPISODES.get(_repo_relative(episodes))
    if receipt is None:
        problems.append(f"{arm}: no completion digest for {episodes} (metrics.json episodes_sha256 or a pin)")
    elif receipt != digest:
        problems.append(f"{arm}: {episodes} changed after its run completed (sha256 {digest[:12]} != {receipt[:12]})")
    rows = [r for r in (json.loads(x) for x in raw.decode("utf-8").splitlines() if x.strip())
            if r.get("arm") == arm]
    problems += schedule_problems(rows, live["sets"]["development"], arm)
    if metrics.get("status") != "completed" or metrics.get("stage") != stage:
        problems.append(f"{arm}: {metrics_path} is not a completed {stage} run")
    elif metrics.get(key) != summarize(rows):
        problems.append(f"{arm}: {key} in metrics.json does not match the summary of the episodes file")
    if problems:
        raise SystemExit("refused: " + "; ".join(problems))
    return rows, run, digest


def _repo_relative(path: Path) -> str:
    """Repo-relative POSIX path, so committed evidence carries no local machine paths."""
    resolved = Path(path).resolve()
    try:
        return resolved.relative_to(Path(__file__).resolve().parents[2]).as_posix()
    except ValueError:
        return resolved.name


def compare(base_path: Path, trained_path: Path) -> dict:
    """Pair a G1 base arm with a pilot trained arm, refusing incompatible inputs."""
    live = stage_manifest("g1")
    try:
        base, mb, base_sha = verified_arm(base_path, "base", live)
        trained, mt, trained_sha = verified_arm(trained_path, "trained", live)
    except SystemExit as exc:
        raise SystemExit(f"--compare {exc}") from None
    problems = []
    if mb.get("grader") != mt.get("grader"):
        problems.append(f"grader differs: base {mb.get('grader')} vs trained {mt.get('grader')}")
    for k in ("development",):
        if mb.get("sha256", {}).get(k) != mt.get("sha256", {}).get(k):
            problems.append(f"{k} case-set hash differs between arms")
    if mb.get("eval_seed_base") != mt.get("eval_seed_base"):
        problems.append("eval rollout seeds differ between arms")
    bb, bt = mb.get("bindings", {}).get("development"), mt.get("bindings", {}).get("development")
    if not bb or bb != bt:
        problems.append("development task, prompt, tool or grader bindings are missing or differ between arms")
    if mb.get("sets", {}).get("development") != mt.get("sets", {}).get("development"):
        problems.append("development case order differs between arms")
    if problems:
        raise SystemExit("--compare refused: " + "; ".join(problems))
    expected = mb["sets"]["development"]
    by_case = {}
    for t in eval_plan():
        by_case[t["case_id"]] = t
    strata = {key: {c: by_case[c][key] for c in expected if c in by_case and key in by_case[c]}
              for key in ("bucket", "subtask")}
    return {"what": "Paired base-vs-trained eval on the development split", "grader": mb.get("grader"),
            "inputs": {"base": _repo_relative(base_path), "trained": _repo_relative(trained_path),
                       "base_episodes_sha256": base_sha, "trained_episodes_sha256": trained_sha,
                       "development_sha256": mb.get("sha256", {}).get("development"),
                       "bindings": mb.get("bindings", {}).get("development")},
            "base": summarize(base), "trained": summarize(trained),
            "paired": paired(base, trained, expected=expected),
            "paired_by_bucket": paired_strata(base, trained, strata["bucket"] or None, "bucket"),
            "paired_by_subtask": paired_strata(base, trained, strata["subtask"] or None, "subtask")}


G1_GATE = {"min_failure": 0.25, "max_failure": 0.50, "min_observations": 60, "min_cases": 20, "min_rollouts": 3}


def g1_gate(metrics_path: Path) -> dict:
    """PLAN G1: the pilot may start only after a completed G1 on the same frozen
    cases, prompts and grader leaves headroom. Failure is 1 - mean reward of the
    base arm (the reward is continuous), and must fall in 25-50%."""
    if not metrics_path.exists() or metrics_path.name != "metrics.json":
        raise SystemExit(f"Pilot refused: no G1 metrics at {metrics_path}")
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    try:
        rows, run, _ = verified_arm(metrics_path.parent / "episodes.jsonl", "base")
    except SystemExit as exc:
        raise SystemExit(f"Pilot refused by G1 gate: {exc}") from None
    problems = []
    # The decision uses values recomputed from the scheduled rows, never the stored summary.
    ok_rows = [r for r in rows if r.get("status") == "ok"]
    ok, cases = len(ok_rows), len({r["case_id"] for r in ok_rows})
    mean = sum(r["reward"] for r in ok_rows) / ok if ok else None
    failure = None if mean is None else round(1 - mean, 4)
    if ok < G1_GATE["min_observations"] or cases < G1_GATE["min_cases"]:
        problems.append(f"G1 has {ok} ok observations over {cases} cases with an ok rollout")
    if metrics.get("limits", {}).get("rollouts_per_case", 0) < G1_GATE["min_rollouts"] or \
            run.get("eval_rollouts", 0) < G1_GATE["min_rollouts"]:
        problems.append("G1 used fewer than 3 rollouts per case")
    if failure is None or not G1_GATE["min_failure"] <= failure <= G1_GATE["max_failure"]:
        problems.append(f"G1 base failure {failure} is outside 25-50%")
    decision = {"g1_metrics": str(metrics_path), "base_failure": failure, "observations": ok, "cases": cases,
                "rule": G1_GATE, "decision": "pass" if not problems else "fail", "problems": problems}
    if problems:
        raise SystemExit("Pilot refused by G1 gate: " + "; ".join(problems))
    return decision


def preflight() -> dict[str, Any]:
    """Render the admission prompts locally; no Azure requests. Use
    preflight_async() where an event loop is already running (Jupyter)."""
    return asyncio.run(preflight_async())


async def preflight_async() -> dict[str, Any]:
    renderer = pa.get_renderer()
    counts = {}
    for name, tasks in plan().items():
        for task in tasks:
            env = pa.build_env(renderer, task)
            observation, _ = await env.initial_observation()
            counts[task["case_id"]] = token_count(observation)
            await env.close()
    return {"prompt_tokens": counts, "azure_requests": 0, "manifest": manifest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--execute", action="store_true", help="Create a paid session (needs --approve-billable)")
    parser.add_argument("--approve-billable", action="store_true")
    parser.add_argument("--watchdog-state", type=Path)
    parser.add_argument("--estimate-usd", type=float, default=5.0)
    parser.add_argument("--task-spend-before-usd", type=float, default=0.0)
    parser.add_argument("--training-type", choices=["GlobalStandard", "DeveloperTier"], default="GlobalStandard")
    parser.add_argument("--stage", choices=["admission", "g1", "pilot"], default="admission")
    parser.add_argument("--start-step", type=int, default=1, help="Pilot: first step of this segment")
    parser.add_argument("--resume-session", help="Pilot: source session of the saved training state")
    parser.add_argument("--resume-checkpoint", help="Pilot: checkpoint id of the saved training state")
    parser.add_argument("--owner-task", default="T102", help="Task id recorded in the session metadata")
    parser.add_argument("--g1-metrics", type=Path,
                        help="Pilot from step 1: the completed G1 metrics.json that must pass the G1 gate")
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("BASE_EPISODES", "TRAINED_EPISODES"),
                        help="Offline: paired case-bootstrap CI from two episodes.jsonl files; writes --output")
    args = parser.parse_args()
    if args.compare:
        result = compare(*args.compare)
        lifecycle._dump(args.output, result)
        print(json.dumps(result["paired"]))
        return
    if args.stage != "admission":
        if not (args.execute and args.approve_billable and args.watchdog_state):
            parser.error(f"--stage {args.stage} needs --execute --approve-billable and --watchdog-state")
        if args.stage == "pilot" and not 1 <= args.start_step <= PILOT["steps"]:
            parser.error(f"--start-step must be 1-{PILOT['steps']}")
        if args.stage == "pilot" and args.start_step > 1 and not (args.resume_session and args.resume_checkpoint):
            parser.error("--start-step > 1 needs --resume-session and --resume-checkpoint")
        if args.stage == "pilot" and args.start_step == 1:
            if not args.g1_metrics:
                parser.error("--stage pilot from step 1 needs --g1-metrics from a completed G1 run")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            lifecycle._dump(Path(str(args.output) + ".g1-gate.json"), g1_gate(args.g1_metrics))
        cfg = PILOT if args.stage == "pilot" else G1
        resume = None
        if args.stage == "pilot" and args.start_step > 1:
            if not (args.resume_session and args.resume_checkpoint and args.start_step <= PILOT["steps"]):
                parser.error("--start-step > 1 needs --resume-session and --resume-checkpoint")
            resume = {"source_session_id": args.resume_session, "checkpoint_id": args.resume_checkpoint}
        SEGMENT.update(start_step=args.start_step, from_checkpoint=resume)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        lifecycle._dump(Path(str(args.output) + ".preflight.json"), stage_manifest(args.stage))
        lifecycle.run_live(args.output, estimate_usd=args.estimate_usd, cumulative_before_usd=args.task_spend_before_usd,
            watchdog_state=args.watchdog_state, text_only=False,
            exercise_fn=exercise_pilot if args.stage == "pilot" else exercise_g1,
            manifest_factory=lambda: stage_manifest(args.stage), training_type=args.training_type, model=pa.MODEL,
            owner_task=args.owner_task, name_prefix=f"fsi-rle-{args.stage}", limits=STAGE_LIMITS[args.stage],
            # Task planning gate on summed allowances (not billed cost; O19 removed approval thresholds).
            # 600 covers G1 plus a multi-segment pilot with retries.
            deadline_minutes=cfg["watchdog_minutes"], cumulative_cap_usd=600, from_checkpoint=resume)
        return
    readiness = preflight()
    if not args.execute:
        args.output.mkdir(parents=True, exist_ok=False)
        lifecycle._dump(args.output / "preflight.json", readiness)
        print("Rendered admission prompts locally; no Azure requests.")
        return
    if not args.approve_billable or args.watchdog_state is None:
        parser.error("--execute needs --approve-billable and --watchdog-state")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    lifecycle._dump(Path(str(args.output) + ".preflight.json"), readiness)
    lifecycle.run_live(args.output, estimate_usd=args.estimate_usd, cumulative_before_usd=args.task_spend_before_usd,
        watchdog_state=args.watchdog_state, text_only=False, exercise_fn=exercise, manifest_factory=manifest,
        training_type=args.training_type, model=pa.MODEL, owner_task=args.owner_task, name_prefix="fsi-rle",
        limits=LIMITS, deadline_minutes=WATCHDOG_MINUTES, cumulative_cap_usd=300)
    lifecycle._dump(args.output / "preflight.json", readiness)


if __name__ == "__main__":
    main()
