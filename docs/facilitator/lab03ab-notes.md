# Lab 3A and 3B facilitator notes: Track A workflow labs

Participant guides: [Lab 3A disputes](../labs/lab03a.md) and
[Lab 3B settlement exceptions](../labs/lab03b.md). Code: `labs/lab03_common`
(shared engine and runner), `labs/lab03a_disputes/rules.py` and
`labs/lab03b_settlement/rules.py`. Evidence: [3A](../../evidence/lab03a/README.md)
and [3B](../../evidence/lab03b/README.md).

**Hosted agent hill-climb (V2).** Each guide now ends with the same workflow run as a
Microsoft Foundry hosted agent, improved one measured step at a time. Teams spend the
last 15 minutes of their lab reading its gate report; deploying and measuring a rung is
facilitator-only or optional. Talk tracks, the pre-check and common errors are in the
[runbook](RUNBOOK.md#both-tracks-the-hosted-agent-hill-climb), and each lab's rung
statuses are on the hub's hill-climb board.

## Current build state (11 December 2026)

- **Measured, base and tuned.** Both labs ran end to end in our test subscription on the
  untuned gpt-oss-20b (Managed Compute, run `base`) and on the tuned Track A
  extractor and coder (Global Standard, run `tuned`), plus two mixed runs that
  tune one step at a time. On synthetic test cases the tuned extractor is an
  improvement in both labs (3A all fields +31.4 points; 3B critical fields
  +13.1). In 3B the tuned pipeline also improves tickets (+15.2; +11.1 with
  only the extractor tuned). The tuned coder shows no significant difference
  in either lab. Every interval on the 7 realistic cases includes zero, and in 3B
  the tuned extractor gave a schema-valid answer for only 4 of 7 realistic
  messages. Straight-through stays at 0% (gate precision 88.1% and 85.9%), so
  the assumed review minutes do not change. Measured decisions:
  [3A](../../evidence/lab03a/README.md#priced-decision-for-each-step-measured),
  [3B](../../evidence/lab03b/README.md#priced-decision-for-each-step-measured).
  An earlier run with the untuned gpt-oss-120b as a prompted stand-in is kept
  for reference only. A repeat of the base on a second GPU (`base-mc6c`) is
  reported beside `base` as a repeat check; `base` stays the before.
- **A gain that does not pay yet.** Use this as the teaching point: the tuned
  pipeline cuts the wrong tickets a reviewer must correct (44 to 35 in 3A, 43
  to 28 in 3B; 36 and 32 with only the extractor tuned), but with the gate below 95% every case still goes to a person.
  Under the assumed per-case review minutes, cost per accepted case stays the
  same, and an always-on tuned deployment adds about USD 216 a month. Ask the
  room what they would need to measure (timed reviews, a larger realistic set)
  before paying for it.
- Offline checks pass: unit tests and an oracle run with 100% ticket
  correctness on gold answers.
- Model spend: about USD 0.17 for both stand-in runs, and a busy-time share of
  about USD 0.39 of the shared base GPU for both base runs and USD 0.32 for
  both repeat runs. The two tuned runs used about USD 0.10 in tokens; their
  hosting (USD 0.30 per hour per deployment) is in the T6 deployment
  lifetimes ([spend ledger](../../evidence/SPEND.md)).

## Before the workshop

1. Pre-train the Track A extractor and coder (Labs 1 and 2) at least 72 hours
   ahead, and deploy them (plan section 9 (internal build note omitted)).
2. Deploy the untuned gpt-oss-20b base. In the test subscription it is not
   offered as serverless and runs on Managed Compute, billed by the hour
   ([Build check V1](../../evidence/CHECKS.md),
   [Learn: gpt-oss options](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)).
   Record it in your resource ledger (in the build, `evidence/RESOURCES.md`)
   with a delete-by time, and plan to delete it the same day.
3. Run the four scoring runs per lab and both `compare` commands yourself the
   day before (guide step 7). Each run is about 220 calls and takes 3 to 6
   minutes at concurrency 8. Save the outputs: participants can resume from
   the cache if the service throttles.
4. Hand out the three deployment names: `<base-deployment>`, `<tuned-extract>`
   and `<tuned-code>`.

## Run of show (120 minutes for both labs)

| Minutes | 3A room | 3B room |
|---|---|---|
| 0 to 10 | The pipeline picture: which steps are models, which are rules, which stay with people | Same |
| 10 to 20 | Steps 1 and 2: offline check, one case | Steps 1 and 2 |
| 20 to 40 | Steps 3 to 6: run base, read clocks, codes and queues | Steps 3 to 6: run base, read comparisons and desk queues |
| 40 to 55 | Step 7: tuned and mixed runs, paired comparison | Step 7 |
| 55 to 60 | Step 8: priced decision per step | Step 8 |
| 60 to 120 | Teams swap to the other lab, or go deeper on one | |

## Talk track

- **Where tuning sits.** Only the extract and code steps are models. Clocks,
  comparisons, routing and every money or instruction decision are fixed code
  or people. Tuning a model never changes a deadline.
- **Fixed precision.** The gate must reach 95% precision before any case
  skips review. On the untuned base both gates fell short (80.3% for 3A,
  67.1% for 3B; the stand-in reached 79.7% and 80.5%), so the
  straight-through rate is 0%. A ticket counts as
  correct only when the critical facts, the code and every derived field
  (including 3A evidence requests) are right. Under the assumed review
  minutes (8 against 12 for 3A, 7 against 10 for 3B), preparing the case
  would save 3 to 4 minutes; that is an assumption until real reviews are
  timed.
- **Flags are never suppressed.** An unknown date raises `CLOCK_UNKNOWN`; an
  unknown quantity raises `COMPARISON_INCOMPLETE`. Ask the room why a missing
  value must never count as "no problem".
- **Realistic beside synthetic.** In 3B the stand-in run `provisional-oss120b`
  (untuned gpt-oss-120b) was 100% schema-valid on the synthetic test set but
  71.4% (5 of 7) on the realistic messages, because it glued the party
  qualifier onto a BIC; its synthetic set never showed it. The measured
  untuned gpt-oss-20b run `base` was 97.0% on test and 85.7% (6 of 7) on
  realistic, with the same glued BIC on one realistic case. With 7 realistic
  3B cases, one case moves the rate by about 14 points. This is why the
  realistic split is always reported, with its case count.
- **Same model, second run.** The calls set no temperature or seed, so the
  model samples a new answer each run. Rerunning the untuned base on a new
  GPU changed about a third of the extract answers and moved critical-field
  extraction by 7.8 points down in 3A (the interval excluded zero) and 8.1
  points up in 3B ([3A repeat](../../evidence/lab03a/README.md#repeat-check-base-mc6c-same-base-second-gpu-not-the-before),
  [3B repeat](../../evidence/lab03b/README.md#repeat-check-base-mc6c-same-base-second-gpu-not-the-before)).
  The paired interval resamples cases, not answers. Ask the room why the
  before must be chosen before the tuned scores are seen.
- **"Prompting is enough" is a valid result.** Retrieval of label definitions
  is a cheaper step to try before tuning the coder.
- **Regulation.** Reg E and Reg Z timelines in the lab are teaching
  simplifications of [12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)
  and [12 CFR 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/),
  not legal advice.

## Failure handling

| Symptom | Likely cause | Fallback |
|---|---|---|
| HTTP 429 `RateLimitReached` | Token rate limit on the deployment | Lower `--concurrency` to 2 and rerun the same command; cached answers are not resent |
| `DeploymentNotFound` | Wrong name, or the deployment was deleted | Check the names you handed out; demo the saved evidence instead |
| `Runs must cover the same cases` | Runs used different `--splits` | Rerun with the default splits |
| Cost cells show `n/a` | No price route | Pass `--extract-price` and `--code-price`: `managed-compute` for the untuned base, `tuned` for tuned deployments |
| Cost cells show `unavailable` | Hourly route and no `--hosting-usd` | Pass the measured hosting cost: deployment hours times USD 3.95 per A100 GPU-hour (Managed Compute; the portal estimate from our test subscription, [Portal check in our test subscription](../../evidence/CHECKS.md#portal-checks), UNVERIFIED against the dynamically loaded [pricing page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)) or USD 0.30 per hour (tuned hosting) |
| `different request ... Use a new --run name` | Deployment, prompt or data changed for an existing run | Use a new `--run` name; the cache only serves identical requests |
| `Runs are not comparable` | The two runs used different data, prompts or scoring code | Rescore both runs with the same commit |
| `examples`: `differs from the file it was scored on`, `differs from the case it was scored on` or `no case and answer snapshots` | Data changed after scoring, or the run was scored by an older runner | Rescore the run with the same command; its answers come from the cache, so no model is called |
| Gold-agreement test fails | The data pack changed | Check the frozen hashes in `data/README.md` |

## Expected self-check answers

3A: the rules set the Reg E deadline; 0% straight-through when the gate misses
the target; "no significant difference" when the interval includes zero.
3B: expected instructions come from the firm's records; an UNKNOWN quantity
raises `COMPARISON_INCOMPLETE`; a real but small gain may not pay for hosting.

## Cleanup receipt

Delete the base Managed Compute deployment and any tuned deployment that no
other lab needs, and record the deletion in `evidence/RESOURCES.md`
([Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).
The lab build created no resource: the base runs used the T6 base deployment
`fsi-lab01-base-mc6b`, which T6 deleted at 10:16:58 UTC on 11 December and
records in `evidence/RESOURCES.md`.

## Sources

- Workshop plan (internal build note omitted)
- [12 CFR 1005.11 (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)
- [12 CFR 1026.13 (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
- [Microsoft Learn: models sold directly by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)
- [Microsoft Learn: Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Microsoft Foundry Models pricing, Managed Compute section (prices load dynamically)](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [Portal check in our test subscription: Managed Compute A100 hourly estimate](../../evidence/CHECKS.md#portal-checks)
