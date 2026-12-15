# Managed Compute build evidence (T100)

Build runs of [MC-1](../../../docs/managed-compute/mc-01-deploy-and-call.md) and
[MC-2](../../../docs/managed-compute/mc-02-lora-multi-lora.md) in the workshop's build subscription (East US 2).
The files here are from the **round-2 runs on 2026-12-15 (UTC)**, made after the first review round fixed the notebooks
(quota used and free, kernel-restart recovery, Step 6 robustness, schema-validity G4). Each notebook ran end to end,
unattended, as a durable job (`jupyter nbconvert --execute --inplace`), so the saved outputs in
[`labs/mc01/mc01_deploy_and_call.ipynb`](../../../labs/mc01/mc01_deploy_and_call.ipynb) and
[`labs/mc02/mc02_lora_multi_lora.ipynb`](../../../labs/mc02/mc02_lora_multi_lora.ipynb) are from these runs.
A delete-by guard ran in a second process for each run; both exited cleanly because the notebooks deleted first.
Subscription, tenant and account identifiers are replaced by placeholders or hashes. The round-1 runs of 2026-12-14
are in git history at commit 3516da4 and summarized at the end.

## MC-1: deploy and call gpt-oss-20b

| What | Measured |
|---|---|
| Quota at Step 1 | Global A100 80 GB limit 8, used 0, free 8; Global H100 80 GB limit 8, used 4, free 4 (other deployments, including this round's MC-2 target); Data Zone 0. Quota check passed (8 free, 1 needed) |
| First attempt | `fsi-mc01-gptoss20b-dbab66`: create refused with HTTP 409 `RequestConflict` (another operation was running on the Foundry account). Nothing was created; confirmed absent. [Receipt](mc01-conflict-receipt.json). `mc01.create` now retries this error, which is safe because a refused create creates nothing |
| Deployment | `fsi-mc01-gptoss20b-eff0b1`: `openai--gpt-oss-20b` v10, template `openai--gpt-oss-20b--128k-nvidia-a100`, 1 x A100 80 GB, GlobalManagedCompute |
| Create request to ready | 00:04:06Z to 00:23:00Z, about **18.9 minutes** (wait loop 1,122 s after the accepted create) |
| Calls | 2 chat calls via `/openai/v1/chat/completions`: neutral 6.1 s, 101 output tokens, answer 3 people; card-dispute 3.1 s, 75 output tokens, `{"category":"duplicate_charge","amount":212.4,"needs_escalation":false}`; both `finish_reason=stop` |
| Content safety | No built-in filter on Managed Compute; the notebook's Azure AI Content Safety checks passed for both inputs and outputs |
| Azure Monitor metrics | HTTP 200 on the 2nd attempt, filtered by `ModelDeploymentName`; five metrics listed. The first read with data was **partial**: ModelRequests 1, InputTokens 0, OutputTokens 0, TimeToResponse and TokensPerSecond present. Platform metrics lag; the page and notebook now say so |
| Confirmed delete | 00:27:49Z |
| Cost estimate | 0.395 GPU-hours x USD 3.95 = **USD 1.56** (create request to confirmed delete, an upper bound on billed time) |

Files: [quota and dated GPU prices](mc01/step1_quota_price.json), [receipt](mc01/receipt.json),
[calls](mc01/step4_calls.json), [metrics](mc01/step5_metrics.json).

## MC-2: one LoRA target, two adapters, gated comparison

| What | Measured |
|---|---|
| Target | `fsi-mc02-lora-b116f`: template `openai--gpt-oss-120b--lora-64k-nvidia-2xh100`, base pinned to `openai--gpt-oss-120b` v7, `NoAutoUpgrade`, 2 x H100 80 GB |
| Adapter setting | `MC02_ADAPTERS` unset, so the build default: `rft10=model_381d4bf8-10`, `rft5=model_381d4bf8-5`; base check matched |
| Create request to ready | 00:01:19Z to 00:22:08Z, about **21 minutes** |
| Adapters | `fsi-mc02-rft10-b116f` ready 00:23:41Z; `fsi-mc02-rft5-b116f` ready 00:25:13Z |
| Scoring | 50 `a-code` test cases (seed 20261214) x 2 repeats x 3 arms = 300 calls in 184 s, `reasoning_effort=low`, 0 errors; 600 Content Safety checks, 0 failed |
| Accuracy | base 0.71 [0.60, 0.82]; rft10 0.83 [0.73, 0.92]; rft5 0.79 [0.68, 0.89] |
| Schema-valid (G4) | base 100/100; rft10 100/100; rft5 99/100. The invalid answer (`a-code-test-0250`, repeat 2) was wrapped in raw chat-template tokens: `<|start|>assistant<|channel|>final {"code": "5551"}<|return|>` |
| Paired vs base | rft10 +0.12, 95% CI [+0.04, +0.20]; rft5 +0.08, CI [+0.02, +0.15]; both pass G2 |
| Latency p95 | base 0.73 s, rft10 0.90 s, rft5 0.89 s (illustrative SLA 5 s) |
| Gate decisions | rft10 `promote` (G1 to G5 pass); rft5 `reject` (G4: schema validity 0.99 below the base's 1.00) |
| Confirmed delete | adapters 00:29:58Z and 00:31:16Z, target 00:34:38Z |
| Cost estimate | 0.555 hours x 2 GPUs x USD 7.91 = **USD 8.78**; adapters add no separate meter |

**Label: serving lesson, no quality claim.** The two adapters are partial RFT checkpoints from a stopped pilot,
scored on a 50-case subset. A development-gate `promote` is not a release decision: the sealed final evaluation (G6)
was not run.

Files: [plan](mc02/plan.json), [lifecycle receipt](mc02/lifecycle.json), [scores and gates](mc02/scores.json),
[per-call rows with raw answers and schema checks](mc02/rows.jsonl), [serving record](mc02/serving.md).

## Round 1 (2026-12-14), superseded

The first runs (commit 3516da4) used the same plans. MC-1 `fsi-mc01-gptoss20b-045d02`: ready in 13.3 minutes,
USD 2.32; its notebook's Step 5 showed HTTP 400 on every poll (a `+00:00` timespan, fixed). MC-2 `fsi-mc02-lora-a3288`:
ready in 27 minutes; base 0.71, rft10 0.82 (+0.11, CI [+0.01, +0.21], `promote`), rft5 0.78 (+0.07, CI [0.00, +0.14],
`reject` on G2); G4 then measured parsing, not schema validity; USD 11.06. The two rounds agree on the ranking; the
intervals moved by a few points, which is why one 50-case run is not a release decision.

## Totals

T100 build runs: round 1 about USD 13.38, round 2 about USD 10.34, **about USD 23.72** in all (estimates, not an
invoice). All T100 deployments are `deleted` in [RESOURCES.md](../../RESOURCES.md); spend lines are in [SPEND.md](../../SPEND.md).
