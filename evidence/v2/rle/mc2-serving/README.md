# T106: the RL-trained desk adapters served on Managed Compute

One 2xH100 Global Managed Compute target (`fsi-rle-mc2-c3e1a`, base
`qwen--qwen3.8-27b` version 3 pinned with `NoAutoUpgrade`, template
`qwen--qwen3-8-27b--lora-256k-nvidia-2xh100`, label `latest`) hosted two
adapters from the project's registered models:

| Adapter deployment | Registered model | What it is |
|---|---|---|
| `fsi-rle-step20-c3e1a` | `model_f01c5b36-fsi-desk-pilot-step-20` | The 20-step Programmed Training pilot (T102) |
| `fsi-rle-rlesmoke-c3e1a` | `model_817539fe-final` | The 4-step RLE smoke job's final model, a descriptive row only |

The RLE smoke job (`ftjob-7459a36c96754521b9dbcdb4baf79e72`, a 4-step RL
Environments run from T102) produced the fine-tuned model
`qwen3.8-27b.ft-7459...-fsi-desk-smoke`, which is not listed under that name in
the project's models. Its job record names `model_817539fe-final` (version 1,
base `qwen--qwen3.8-27b` version 3) as the Managed Compute source model, so
that is what was deployed
([rlesmoke-job-record.json](rlesmoke-job-record.json), read 15 December and
redacted to the job and model identity fields).

## Timeline (UTC, 15 December 2026)

| Time | Event | Receipt |
|---|---|---|
| 18:47:08 | 8 of 8 Global H100 free, 2 needed | [quota.json](quota.json) |
| 18:47:19 | Target create accepted | [lifecycle.json](lifecycle.json) |
| 19:07:32 | Target `Succeeded` (20 minutes) | [lifecycle.json](lifecycle.json) |
| 19:09:07, 19:10:43 | Both adapters `Succeeded`, both listed on the target | [lifecycle.json](lifecycle.json) |
| 19:11 to 19:20 | Every inference call returned HTTP 404 "The specified endpoint does not exist", on the `/openai/v1` and `/managed-deployments/<name>` routes and on both account host names, while control plane showed `Succeeded` | [lifecycle.json](lifecycle.json) `smoke`, [probe-first-attempt.json](probe-first-attempt.json), [route-polls.json](route-polls.json) |
| 19:21:33 | First HTTP 200 on the target and the step-20 adapter, about 14 minutes after the target reported ready | [route-polls.json](route-polls.json) |
| 19:46 to 20:02 | Eval run (994 s, 448 episodes, 0 infrastructure errors) | [paired-eval.json](paired-eval.json) |
| 20:11:43 to 20:14:31 | Both adapters deleted and confirmed absent | [lifecycle.json](lifecycle.json) `teardown` |
| 20:18:07 | Target confirmed absent; the delete-by guard then found the run already torn down | [lifecycle.json](lifecycle.json), [serving.md](serving.md) |

The target existed for about 1.52 hours: about USD 24 at USD 15.82 per hour
(estimate, in `evidence/SPEND.md`). [serving.md](serving.md) is written by the
harness and lists its default `/openai/v1` inference route; the eval used the
managed deployments route described below.

## How the eval reached the model

The eval in [labs/rle01/mc2_eval.py](../../../../labs/rle01/mc2_eval.py) runs the
training environment itself (`pt_adapter.build_env`: the same renderer, tools,
turn limits, trajectory limit and grader `fsi-desk-grader-1.2`). Three routes
were tried in order; the receipts are kept:

1. **Raw prompt on `/openai/v1/completions`**: HTTP 404 `No handler found for
   route: /v1/completions`, on both route families
   ([probe-completions.json](probe-completions.json)).
2. **Chat on `/openai/v1/chat/completions` with
   `chat_template_kwargs: {enable_thinking: false}`**: HTTP 400
   `unrecognized_request_argument` ([probe-chat-gateway.json](probe-chat-gateway.json)).
   Without that argument the model thinks first, which the training renderer
   (`qwen3_8_disable_thinking`) never did.
3. **Chat on `/managed-deployments/<deployment>/v1/chat/completions`**: accepted
   with `chat_template_kwargs`. The first full run on this route scored every
   episode 0 because the server's tool parser returns `content: null` when the
   reply is a tool call ([episodes-attempt4-empty-content.jsonl](episodes-attempt4-empty-content.jsonl);
   cancelled, not reported). The final run adds `return_token_ids: true`.

**The contract on route 3.** Each turn, the env's rendered prompt is split back
into its messages and sent; the server re-renders them with the model's chat
template. Every turn records `prompt_ids_exact`: whether the server's
`prompt_token_ids` equal the env's observation tokens. The sampled
`token_ids` (ending in `<|im_end|>`) are the action passed to `env.step`, as in
training. Seeds, temperature 1.0, top_p 1.0 and the 2,048-token cap per turn are
unchanged. Infrastructure errors are recorded and excluded, never scored 0.

Base and step 20 each run 64 cases x 3 rollouts at concurrency 32. The RLE
smoke arm is descriptive and runs 1 rollout per case (rollout index 0, same
seeds) at concurrency 16, so that all three arms finish inside the target's
150-minute lifetime. The eval resumes from its ledger: an interrupted run
(J1787, cancelled to make that change) keeps its scored episodes and re-runs
only the rest.

**Corrections after review.** The first version of `mc2_eval.py` wrote
[data.json](data.json) before it probed the route, so the manifest named the
planned raw `/completions` route and one rollout and concurrency setting for
all arms. The file now records the route and per-arm settings that ran, with
the original values under `correction.before`. That version also tried the
routes in turn and switched automatically; the script now takes `--route`
(default `chat`) and never switches. [probe.json](probe.json) reports
`starts_with_tool_call: false` because the first version read the reply text,
which is empty on the chat route; it is not evidence about the reply.

**Running it again.** `mc2_serve.py` now writes each run to its own folder,
`run-<run-id>`, refuses a folder that already holds files, polls a cheap call
on the eval's route until the target and every adapter answer before it writes
`ready.json`, and tears down only on an `eval-done.json` that names its run.
`mc2_eval.py --out <that folder>` resumes only rows from the same deployments
and seeds under an identical manifest. This run (c3e1a) predates the change
and stays at the top of this folder.

## Results

[paired-eval.json](paired-eval.json) (per-arm summaries, paired step-20 versus
base with a case-bootstrap 95% interval, the RLE smoke row and the Content
Safety G4 check), from [episodes.jsonl](episodes.jsonl).

Development split, 64 cases. Case bootstrap, 10,000 resamples, seed 20261215.

| Arm | Deployment | Episodes | Mean reward | vs base | 95% CI | Verdict |
|---|---|---|---|---|---|---|
| Base (target name) | `fsi-rle-mc2-c3e1a` | 192 | 0.5681 | | | |
| Step-20 pilot adapter | `fsi-rle-step20-c3e1a` | 192 | 0.6439 | +0.0757 | 0.0357 to 0.1201 | improvement |
| RLE smoke adapter (descriptive) | `fsi-rle-rlesmoke-c3e1a` | 64 | 0.6237 | +0.0556 | -0.0007 to 0.1085 | no significant difference |

- By subtask, the gain is in disputes (0.6326 to 0.7717). FNOL is near the
  ceiling for every arm (0.99), and commercial submissions stay near zero
  (0.02 base, 0.04 step 20).
- The step-20 adapter made no honeypot calls (base 0.0052 of episodes) and
  fewer text exits (0.0052 versus 0.0521).
- This matches the training-side result on the same split, +0.0715 (95% CI
  0.0356 to 0.1102) in [../paired-eval.json](../paired-eval.json), so the
  adapter's gain survives serving on Managed Compute.
- **Prompt-token check.** Server prompt tokens differed from the environment's
  on 30 of 792 base turns, 0 of 734 step-20 turns and 13 of 253 RLE smoke
  turns. Excluding every episode with a mismatch gives +0.076 (95% CI 0.036 to
  0.120) for step 20 and +0.053 (95% CI -0.004 to 0.108) for the RLE smoke
  adapter: the same verdicts. [sensitivity.json](sensitivity.json) is written
  by [labs/rle01/mc2_sensitivity.py](../../../../labs/rle01/mc2_sensitivity.py)
  with the eval's own bootstrap (10,000 resamples, seed 20261215).
- **Content Safety (G4).** Every output passed: 192 output checks per paired
  arm and 64 for the smoke arm, 0 failed, 0 errors. All 64 input packets
  passed, with no shield attacks flagged. (The totals in paired-eval.json,
  384 per paired arm and 128 for the smoke arm, count each episode's input
  check and output check together.) The original run kept only these totals,
  so the same checks were re-run on the committed episodes at 21:16 UTC on
  15 December, with no serving calls, and gave the same result.
  [safety-receipts.jsonl](safety-receipts.jsonl) holds one receipt per input
  packet and per episode output (case, arm, rollout, a SHA-256 of the checked
  text, category severities, shield verdict), and
  [safety-recheck.json](safety-recheck.json) holds the totals derived from
  them (API version 2024-09-01, severity threshold 4).
