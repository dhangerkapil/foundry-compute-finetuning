# Lab 3B evidence: settlement-exception intake (Track A)

Status on 11 December 2026: **MEASURED, BASE AND TUNED.** The pipeline ran end
to end in our test project on the untuned gpt-oss-20b base (run `base`) and
on the tuned Track A extractor and coder from Labs 1 and 2 (run `tuned`), plus
two mixed runs that change one step at a time. The before was fixed as `base`
before any tuned result existed
(evidence standard (internal build note omitted)).
On the synthetic test set the tuned extractor is an improvement on all-fields
and critical-field exact match, and the tuned pipeline is an improvement on
ticket correctness. Code accuracy shows no significant difference. On the 7
realistic messages every interval includes zero, and the tuned extractor
returned a schema-valid answer for only 4 of 7 (6 of 7 for the base): a
warning sign. Straight-through stays at 0%, so the review minutes (assumed per case) and
cost per accepted case do not change. The `base-mc6c` repeat and the
`provisional-oss120b` stand-in are kept below for reference; neither is part
of the before/after.

## Tuned: Track A extractor and coder (measured)

| Item | Value |
|---|---|
| Runs | `tuned`, both steps tuned ([scorecard](tuned/scorecard.md), [summary](tuned/summary.json), [per-case tickets](tuned/cases.jsonl)); `tuned-extract-only` ([scorecard](tuned-extract-only/scorecard.md)) and `tuned-code-only` ([scorecard](tuned-code-only/scorecard.md)) change one step each |
| Models | extract `fsi-lab01-a-extract-6a01` (job `ftjob-4d63dc794f604600bcf5871f126ac20a`) and code `fsi-lab02-a-code-6a01` (job `ftjob-19daead453bb447cb7eb132a94034f49`), both gpt-oss-20b tuned by T6 from catalog version 11 and served on Global Standard. The service does not report the served model version (UNREPORTED) ([extract handoff](../lab01/trackA/workflow-handoff.json), [code handoff](../lab02/trackA/workflow-handoff.json)) |
| Calls | 212 (106 cases, extract and code), 0 call errors, one pass on 11 December 14:54 to 14:57 UTC by job J406. No answer was retried or replaced |
| Same test as `base` | the same frozen cases, prompts, schemas, rules, options and assumptions; `compare` checks every hash before it computes an interval |
| Mixed runs | each mixed run reuses the exact answers of `tuned` for its tuned step and of `base` for its untuned step; the runner accepted every row as an identical request. So the three tuned runs share one set of answers and needed no extra call |
| Hosting cost | USD 0.030: each tuned deployment's busy time (extract 182 s, code 177 s) times USD 0.30 per hour, the same marginal-share method as `base`. This is a floor: a tuned deployment bills hosting for every hour it exists, called or not ([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)), and the lifetimes of these two deployments are in the [spend ledger](../SPEND.md) under T6. The mixed runs add the `base` busy time of their untuned step at USD 3.95 per GPU-hour (USD 0.205 and USD 0.223 in total). The rescore that added hosting ran with a guard that refuses any model call; `cases.jsonl` did not change |

Synthetic results are smoke tests. The realistic column has only 7 messages,
so read it as a warning sign, not a rate.

| Measure (synthetic test n=99 / realistic n=7) | `base` | `tuned` | `tuned-extract-only` | `tuned-code-only` |
|---|---|---|---|---|
| Extract: JSON valid against the schema | 97.0% / 85.7% | 88.9% / 57.1% | 88.9% / 57.1% | 97.0% / 85.7% |
| Extract: all 13 fields exact | 67.7% / 42.9% | 82.8% / 57.1% | 82.8% / 57.1% | 67.7% / 42.9% |
| Extract: critical fields exact | 69.7% / 42.9% | 82.8% / 57.1% | 82.8% / 57.1% | 69.7% / 42.9% |
| Code: accuracy | 81.8% / 71.4% | 87.9% / 71.4% | 81.8% / 71.4% | 87.9% / 71.4% |
| Ticket correct, end to end | 56.6% / 28.6% | 71.7% / 28.6% | 67.7% / 28.6% | 60.6% / 28.6% |
| Gate rate / gate precision (test) | 76.8% / 67.1% | 78.8% / 85.9% | 77.8% / 81.8% | 77.8% / 71.4% |
| Straight-through rate at 95% precision (test) | 0% | 0% | 0% | 0% |
| Escalation-flag recall (test; realistic has no gold flags) | 100% (5) | 100% | 100% | 100% |
| Wrong tickets a reviewer must correct (test) | 43 | 28 | 32 | 39 |
| Review minutes per case (assumed 10 manual, 7 review, 2 confirm) | 7.0 | 7.0 | 7.0 | 7.0 |
| Model cost per 1,000 test cases, tokens plus busy-time hosting | USD 1.96 | USD 0.79 | USD 2.31 | USD 2.24 |
| Cost per accepted case, model plus assumed review | USD 7.00 | USD 7.00 | USD 7.00 | USD 7.00 |
| Latency p50 / p95 per call (test) | 5.5 s / 18.2 s | 5.1 s / 17.7 s | 3.5 s / 12.7 s | 8.6 s / 20.5 s |

Paired 95% intervals on the same 99 test messages, after minus before, with
the `base-mc6c` repeat (same untuned model, second run) beside them
([tuned](compare-base-vs-tuned.json),
[extract only](compare-base-vs-tuned-extract-only.json),
[code only](compare-base-vs-tuned-code-only.json),
[repeat](compare-base-vs-base-mc6c.json)):

| Measure | `tuned` | `tuned-extract-only` | `tuned-code-only` | Repeat `base-mc6c` |
|---|---|---|---|---|
| Extract: all fields exact | +15.2 (+4.0 to +26.3), **improvement** | +15.2 (+4.0 to +26.3), **improvement** | 0.0 (same answers) | +7.1 (0.0 to +15.2) |
| Extract: critical fields exact | +13.1 (+2.0 to +24.2), **improvement** | +13.1 (+2.0 to +24.2), **improvement** | 0.0 (same answers) | +8.1 (0.0 to +15.2) |
| Code: accuracy | +6.1 (-1.0 to +13.1), no significant difference | 0.0 (same answers) | +6.1 (-1.0 to +13.1), no significant difference | -2.0 (-9.1 to +5.1) |
| Ticket correct | +15.2 (+4.0 to +27.3), **improvement** | +11.1 (+2.0 to +21.2), **improvement** | +4.0 (-2.0 to +10.1), no significant difference | +5.1 (-4.0 to +14.1) |

On the 7 realistic messages, `tuned` minus `base` is +14.3 points on all
fields and on critical fields (-28.6 to +57.1), 0.0 on code and 0.0 on tickets
(-42.9 to +42.9). Every interval includes zero: no significant difference.

What the tuned errors show:

- When the tuned extractor returns a valid answer, it reads the fields almost
  perfectly: 82 of its 88 valid test answers have all 13 fields right. The two
  reference fields the base confused rose from 75.8% (`sender_reference`) and
  74.7% (`related_reference`) to 83.8% each.
- The loss is in answers that fail the schema: 11 of 99 on test (3 for the
  base). 6 are empty (2 of them used the whole 2,048-token limit), 1 is cut
  off at that limit, 1 is broken JSON (a missing quote), 2 misspell the key
  `place_of_settlement` as `place_of settlement`, and 1 has a BIC that breaks
  the pattern. On the realistic set 3 of 7 fail: one empty at the limit, one
  misspelt key and one BIC read with a space in it. Every failed answer goes
  to review and counts as wrong; none was retried.
- The coder's errors fell from 18 to 12 on test, with 2 `UNKNOWN` answers
  (5 for the base) and 2 empty answers.
- Straight-through tickets that are wrong fell from 25 of 76 to 11 of 78, so
  gate precision rose from 67.1% to 85.9%. It is still below the 95% target,
  so every break still goes to a person.
- Escalation-flag recall stayed at 100%. Test cases with an extra flag (the
  safe direction) rose from 8 (8 `COMPARISON_INCOMPLETE`, 3 `MANUAL_INTAKE`) to
  13 (12 `COMPARISON_INCOMPLETE`, 11 `MANUAL_INTAKE`, 1
  `LEGAL_OR_REGULATORY_HOLD`). 11 of the 13 are answers that failed the schema.
- The critical-field gain (+13.1) is larger than what the repeat of the same
  base moved (+8.1), but the two intervals overlap. One run per model.

## Untuned base: gpt-oss-20b (measured)

| Item | Value |
|---|---|
| Run | `base` ([scorecard](base/scorecard.md), [summary](base/summary.json), [per-case tickets](base/cases.jsonl)) |
| Model, both steps | untuned gpt-oss-20b, catalog asset version 10, deployment `fsi-lab01-base-mc6b` (Global Managed Compute, one A100 80 GB, created by T6 and deleted by T6 at 10:16:58 UTC on 11 December). Training uses catalog version 11; whether the weights of 10 and 11 are the same is UNVERIFIED ([Build check V1](../CHECKS.md)) |
| Calls | 212 (106 cases, extract and code), 0 errors, made on 11 December 08:37 to 08:40 UTC by job J246 (8 earlier attempts in J237 failed sign-in before sending and were retried; they stay in the cache history) |
| Cases and prompts | the same frozen cases and prompts as the stand-in run below; every input hash checked against the frozen pack manifests before scoring (hashes in the summary manifest) |
| Independent check | before commit, agent_a recomputed every request SHA-256 from the frozen inputs and the deployment name: 212 of 212 match, with no duplicate or missing case and step, and `requests_sha256` and `cases_sha256` equalled the [handoff receipt](../lab01/workflow-baseline-handoff.json). `requests_sha256` still does. `cases_sha256` changed once, on 11 December, when a rescore from the cache (no model call) added a case hash and the parsed extraction to each row so examples are bound to what was scored; every other column and the whole summary are unchanged |
| Hosting cost | USD 0.208: this lab's busy time on the shared GPU (190 seconds, the union of call start to call end) times USD 3.95 per GPU-hour. A marginal share, not the deployment lifetime: the same GPU also served the T6 baselines, and its lifetime cost is in the [spend ledger](../SPEND.md) under T6. The 48 seconds when 3A and 3B ran together are counted in both labs. The rate is the portal estimate from our test subscription ([Portal check in our test subscription](../CHECKS.md#portal-checks)), UNVERIFIED against the public [pricing page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/), which loads Managed Compute prices dynamically; Managed Compute bills accelerators times instances times hours times the rate ([Learn: Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)) |
| Mixed runs | each step's request is the system prompt plus the raw case input, so the base answers are reused for the untuned step of `tuned-extract-only` (base code answers) and `tuned-code-only` (base extract answers). Their caches in `outputs/` were seeded from this run; the runner accepted all 106 rows of each as identical requests with no model call |

Synthetic results are smoke tests. The realistic column has only 7 cases, so
read it as a warning sign, not a rate.

| Measure | Synthetic test (n=99) | Realistic (n=7) |
|---|---|---|
| Extract: JSON valid against the schema | 97.0% | 85.7% |
| Extract: all 13 fields exact | 67.7% | 42.9% |
| Extract: critical fields exact | 69.7% | 42.9% |
| Code: accuracy | 81.8% | 71.4% |
| Ticket correct, end to end (critical facts, code, desk, queue, differences and flags all right) | 56.6% | 28.6% |
| Gate rate / gate precision | 76.8% / 67.1% | 57.1% / 50.0% (4 cases) |
| Straight-through rate at 95% precision | **0%** (gate misses the target) | not judged: under 30 straight-through cases, so all go to review |
| Escalation-flag recall | 100% (5 legal or regulatory holds) | no gold flags |
| Wrong tickets a reviewer must correct | 43 | 5 |
| Review minutes per case, from the assumed 10 manual, 7 review, 2 confirm (not measured) | 7.0 | 7.0 |
| Model cost per 1,000 cases, busy-time hosting (no token charge on Managed Compute) | USD 1.96 | USD 1.96 |
| Cost per accepted case, model plus review at USD 1.00 per minute (assumed; assumes review fixes every reviewed case) | USD 7.00 | USD 7.00 |
| Latency p50 / p95 per call | 5.5 s / 18.2 s | 5.5 s / 16.4 s |
| Call errors | 0 | 0 |

What the base errors show:

- **The two references are the main extraction error.** In 21 of 99 test
  extractions `sender_reference` is wrong: 19 hold the related (instruction)
  reference instead, and 2 are UNKNOWN. 18 of the 25 wrong straight-through
  tickets have both references wrong. This is a label-style confusion that
  tuning on code-made labels usually targets.
- 3 test and 1 realistic extractions failed the schema and went to manual
  intake. The coder answered UNKNOWN 5 times on test and once on realistic;
  1 test answer was outside the allowed list.
- The coder's errors are spread over close siblings, for example registration
  pending coded as a corporate action blocking period (3 cases) and
  counterparty lacks securities coded as instruction not received (2 cases).
- 25 of the 76 straight-through tickets are wrong (67.1% precision), far above
  the 5% budget, so every case still goes to a person at fixed precision.
- The field comparison caught 5 counterparty differences that the proposed
  break reason did not explain; all went to a person. Extra
  `COMPARISON_INCOMPLETE` (8) and `MANUAL_INTAKE` (3) flags are the safe
  direction. No legal or regulatory hold was missed.

The model cost per 1,000 cases above is a floor: it assumes the GPU is busy
all the time. A team that deploys the base for one scoring run pays its whole
lifetime, about half an hour with provisioning (USD 1.97 in Lab 0,
[receipt](../lab00/managed-base-cost.json)). Either way the model cost is small
next to the assumed review labour, which sets the cost per accepted case.

## Repeat check: `base-mc6c` (same base, second GPU, not the before)

| Item | Value |
|---|---|
| Run | `base-mc6c` ([scorecard](base-mc6c/scorecard.md), [summary](base-mc6c/summary.json), [per-case tickets](base-mc6c/cases.jsonl)) |
| Why it exists | T6 replaced its GPU and repeated the base workflow on the new one. The before stays `base`: it was fixed before any tuned result existed. This run is reported beside it as a repeat check, never in its place |
| Model, both steps | the same untuned gpt-oss-20b, catalog asset version 10, deployment `fsi-lab01-base-mc6c` (Global Managed Compute, one A100 80 GB, created by T6 at 10:23 UTC and deleted by T6 at 11:08 UTC on 11 December; [lifecycle receipt](../lab01/managed-base-v3-deployment.json)) |
| Calls | 212 (106 cases, extract and code), 0 errors, made on 11 December 10:59 to 11:02 UTC by job J280 |
| Independent check | before commit, agent_a recomputed every request SHA-256 from the frozen inputs and the deployment name: 212 of 212 match, with no duplicate or missing case and step. `requests_sha256` and `cases_sha256` equal the [mc6c handoff receipt](../lab01/workflow-baseline-handoff-mc6c.json). The data, prompt, schema, rules, option and assumption hashes equal those of `base`, so `compare` accepts the pair |
| Hosting cost | USD 0.179: this lab's busy time on the shared GPU (163 seconds) times USD 3.95 per GPU-hour, the same marginal share as `base`. 3A and 3B ran together for 129 seconds, counted in both labs. The deployment's lifetime cost is in the [spend ledger](../SPEND.md) under T6. The cost was added by a rescore from the cache with a guard that refuses any model call; `cases.jsonl` and its hash did not change |

| Measure (synthetic test n=99 / realistic n=7) | `base` | `base-mc6c` |
|---|---|---|
| Extract: JSON valid against the schema | 97.0% / 85.7% | 99.0% / 85.7% |
| Extract: all 13 fields exact | 67.7% / 42.9% | 74.7% / 57.1% |
| Extract: critical fields exact | 69.7% / 42.9% | 77.8% / 71.4% |
| Code: accuracy | 81.8% / 71.4% | 79.8% / 71.4% |
| Ticket correct, end to end | 56.6% / 28.6% | 61.6% / 42.9% |
| Gate rate / gate precision (test) | 76.8% / 67.1% | 83.8% / 67.5% |
| Straight-through rate at 95% precision (test) | 0% | 0% |
| Wrong tickets a reviewer must correct (test) | 43 | 38 |
| Model cost per 1,000 cases, busy-time hosting | USD 1.96 | USD 1.69 |
| Cost per accepted case, model plus assumed review | USD 7.00 | USD 7.00 |

Paired 95% intervals, `base-mc6c` minus `base`, on the same 99 test cases
([comparison file](compare-base-vs-base-mc6c.json)):

| Measure | Difference | 95% interval | What the rule says |
|---|---|---|---|
| Extract: all fields exact | +7.1 points | 0.0 to +15.2 | no significant difference |
| Extract: critical fields exact | +8.1 points | 0.0 to +15.2 | no significant difference |
| Code: accuracy | -2.0 points | -9.1 to +5.1 | no significant difference |
| Ticket correct | +5.1 points | -4.0 to +14.1 | no significant difference |

On the 7 realistic cases every interval includes zero.

What the repeat shows:

- Only 75 of 106 extract answers and 85 of 106 code answers are word for
  word the same as in `base`. The calls set no temperature or seed, only a
  token limit, so the model samples a new answer on each run.
- On critical facts, 12 test cases went from wrong to right and 4 from right
  to wrong. Schema failures fell from 3 to 1 on test, and both references
  improved by 7.1 points. Both extraction intervals end exactly at zero: no
  significant difference, but only just.
- In 3A the same repeat moved critical-field exact match the other way, by
  7.8 points, and there the interval excludes zero. The interval resamples
  cases, not model answers, so it does not cover this run-to-run variation.
- For the tuned result, the before stays `base` and the rule stays the same:
  claim an improvement only when the interval excludes zero. The priced
  decision will also show this repeat difference beside each tuned step, so a
  gain of about 8 points or less is read as within what a rerun of the same
  model produced here.

## Provisional stand-in run: gpt-oss-120b (not part of the before/after)

| Item | Value |
|---|---|
| Run | `provisional-oss120b` ([scorecard](provisional-oss120b/scorecard.md), [summary](provisional-oss120b/summary.json), [per-case tickets](provisional-oss120b/cases.jsonl)) |
| Model, both steps | untuned gpt-oss-120b, deployment `fsi-lab00-oss120b-b77a` (Global Standard, created by T3, reused) |
| Cases | 99 synthetic test and 7 realistic settlement items from the frozen `a-extract` pack (generator 0.4.1, freeze commit 36f2a24) |
| Hashes (SHA-256) | `a-extract/test.jsonl` `27b68adcba38114829a09881c13da976d335e015bae56231c6d3c00566764469`; `realistic.jsonl` `f5af6859a89788ca3e8bc2f7cf8cf882f49d19e709f1099be1ec3e68a3ef2219`; both match the frozen values in [data/README.md](../../data/README.md) |
| Prompts | the Lab 1 and Lab 2 prompts, unchanged (`a-extract.settlement`, `a-code.settlement_break`; SHA-256 in the summary manifest) |
| Calls | 212 extract and code calls, 0 errors |
| Rules check | 32 offline tests pass (12 for 3A, 17 for 3B and the shared engine, 3 for workflow sign-in); the oracle run (gold answers through the rules) scores 100% ticket correctness |
| Cache binding | every cached answer carries the SHA-256 of its request (endpoint, deployment, prompt, input and options). These calls were made before that binding existed; they were bound on 11 December after checking that every input file matches the frozen pack manifests and that no pack, prompt or `.env` change came after the freeze. A changed request now refuses the cache |
| Guardrail | every ticket is "investigate only; no instruction or trade change" |

## Results (stand-in model, not a fine-tuning result)

Synthetic results are smoke tests. The realistic column has only 7 cases.

| Measure | Synthetic test (n=99) | Realistic (n=7) |
|---|---|---|
| Extract: JSON valid against the schema | 100.0% | 71.4% |
| Extract: all 13 fields exact | 83.8% | 42.9% |
| Extract: critical fields exact | 86.9% | 42.9% |
| Code: accuracy | 80.8% | 85.7% |
| Ticket correct, end to end (critical facts, code, desk, queue, differences and flags all right) | 71.7% | 28.6% |
| Gate rate / gate precision | 82.8% / 80.5% | 57.1% / 50.0% (4 cases) |
| Straight-through rate at 95% precision | **0%** (gate misses the target) | not judged: under 30 straight-through cases, so all go to review |
| Escalation-flag recall | 100% (5 legal or regulatory holds) | no gold flags |
| Wrong tickets a reviewer must correct | 28 | 5 |
| Review minutes per case, from the assumed 10 manual, 7 review, 2 confirm (not measured) | 7.0 | 7.0 |
| Model cost per 1,000 cases, tokens only | USD 0.93 | USD 0.85 |
| Cost per accepted case, model plus review at USD 1.00 per minute (assumed; assumes review fixes every reviewed case) | USD 7.00 | USD 7.00 |
| Latency p50 / p95 per call | 1.6 s / 15.4 s | 2.2 s / 13.8 s |

What the errors show:

- **The realistic drop is large.** On the 7 hand-written messages, 2 extractions
  failed the schema because the model glued the party qualifier onto the BIC
  (for example `DEAG` plus the BIC). The schema check caught both and sent them
  to manual intake. The synthetic test set did not show this failure.
- The coder's errors are spread over close siblings, for example registration
  pending coded as a corporate action blocking period (2 cases) and
  counterparty lacks securities coded as instruction not received (2 cases).
  5 answers were UNKNOWN; none was outside the allowed list.
- The field comparison caught 3 counterparty differences that the proposed
  break reason did not explain; all went to a person.
- One security suspension was coded as a legal or regulatory hold. That raised
  an extra escalation flag (a false alarm), which is the safe direction.
- 16 of 82 straight-through tickets were wrong (80.5% precision), far above
  the 5% error budget, so at fixed precision every break still goes to a person.
  8 have a wrong code only, 7 a wrong sender reference only and 1 both.
  Before round 1 of review the scorer ignored wrong critical facts and
  reported 89.0% gate precision.
- A legal or regulatory hold is now also read from the extracted reason text,
  so a wrong but valid code can no longer clear it.

## Evidence pack files

The files the evidence standard (internal build note omitted)
asks for, built from the saved runs by `python -m labs.lab03_common.report --lab 3b`. It makes no model call
and changes no scored file.

| File | What it holds |
|---|---|
| [scorecard.md](tuned/scorecard.md) per run, and the tables above | Metrics for `base`, the mixed runs and `tuned`, with the paired differences, 95% intervals, n, hashes, deployments and date |
| [charts/before-after-test.png](charts/before-after-test.png), [charts/before-after-realistic.png](charts/before-after-realistic.png) | Before/after bars for each metric, both splits |
| [charts/paired-deltas-test.png](charts/paired-deltas-test.png), [charts/paired-deltas-realistic.png](charts/paired-deltas-realistic.png) | Each tuned run minus `base` with its 95% interval, and the `base-mc6c` repeat beside it |
| [charts/field-deltas-test.png](charts/field-deltas-test.png) | Tuned minus base accuracy for each extracted field. A schema-invalid answer counts as wrong on every field |
| [charts/confusion-base-test.png](charts/confusion-base-test.png), [charts/confusion-tuned-test.png](charts/confusion-tuned-test.png) | Code confusion matrices before and after, test split |
| [examples.md](examples.md) | Five wins and two regressed or unchanged messages, side by side, realistic first |
| Training curves | Not redrawn: this lab reuses the Lab 1 and Lab 2 Track A models. See [extractor training.png](../lab01/trackA/training.png) and [coder training.png](../lab02/trackA/training.png); they are supporting telemetry, not proof of quality |
| [source-hash-migration.json](source-hash-migration.json) | Why the recorded `rules.py` and `workflow.py` hashes changed on 11 December 2026: they now hash the source as text, so CRLF and LF checkouts agree. Old and new values, and the rule that only line endings differed. No answer was rescored |
| [cost_latency.md](cost_latency.md) | Model cost per 1,000 messages, cost per accepted case, p50 and p95 latency for every run, and the break-even volume |
| [manifest.json](manifest.json) | Data, prompt, schema and scoring-code hashes, request and case hashes per run, deployments, job IDs, model versions, cost estimates, the paired differences, and links to the Lab 1 and Lab 2 manifests that hold the training hyperparameters |

## Priced decision for each step (measured)

Inputs: the measured `base`, `tuned` and mixed runs above, the dated rate card in
[evidence/lab00/prices.json](../lab00/prices.json) (tuned gpt-oss-20b USD 0.07
input and USD 0.30 output per million tokens, plus USD 0.30 per hour hosting,
retail estimates checked on 10 December 2026 against the
[pricing page](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)),
the Managed Compute estimate below, and the review-minute assumptions above.
The 300 or more breaks agreed in advance for a straight-through decision are
not in this test set (99 synthetic and 7 realistic).

| Step | Measured evidence | Decision | Price | What would change it |
|---|---|---|---|---|
| Extract | Tuned critical fields +13.1 points (+2.0 to +24.2) and all fields +15.2 (+4.0 to +26.3), both improvements; ticket correctness with only the extractor tuned +11.1 (+2.0 to +21.2), an improvement. Realistic: every interval includes zero, and schema-valid answers fell from 6 of 7 to 4 of 7. On test 11 of 99 answers fail the schema (3 for the base) | **Tune the extractor.** Keep the tuned extractor as the PoC candidate: it fixes the reference confusion. Before an MVP, fix output validity: check the training data for the misspelt key, test a higher token limit for the answers cut off at 2,048 tokens (a contract change, so rescore `base` with it too), and keep every invalid answer routed to review | Tokens about USD 0.38 per 1,000 breaks. Hosting USD 0.30 per hour, about USD 216 per 30-day month for an always-on deployment | Schema-valid answers on realistic messages at least as high as the base, on a larger realistic set |
| Code | Tuned coder +6.1 points (-1.0 to +13.1), no significant difference; ticket correctness with only the coder tuned +4.0 (-2.0 to +10.1), no significant difference; realistic 0.0 | **Keep the prompt, add retrieval** (the definitions of the top candidate codes in the prompt) first. The tuned coder is the next candidate: its interval is mostly above zero, so a larger test set may settle it. Do not host it yet | Retrieval: a few hundred extra input tokens per break, UNVERIFIED until measured. A tuned coder adds about USD 216 a month | A coder interval entirely above zero on a larger test set, or retrieval failing to close the gap |
| Rules and queue | 100% on gold; flags never suppressed; no instruction changes; escalation recall 100% in every run | **Keep as code.** Not a tuning candidate | No model cost | A rules defect found in review |
| End to end | Ticket correctness +15.2 (+4.0 to +27.3), an improvement on test; realistic 0.0. Gate precision 85.9% tuned against 67.1% base, still below 95%, so straight-through stays 0%. Wrong tickets a reviewer must correct fell from 43 to 28 of 99. Cost per accepted case USD 7.00 in both, because review minutes are assumed per break, not per correction | **Do not switch on straight-through yet.** The tuned pipeline's measured value today is fewer corrections, not fewer review minutes. Time real reviews before claiming a minute saving | At USD 216 a month per tuned deployment and the assumed USD 1.00 per minute, a deployment pays for itself only by moving about 43 breaks a month from review (7 minutes) to confirm (2 minutes). Measured today: 0 | Gate precision at or above 95% on 300 or more breaks agreed in advance |

How the model cost was priced. Each step is priced on its own serving route
(`--extract-price`, `--code-price`). The tuned steps are priced from their
measured tokens at the tuned rate card, plus busy-time hosting. The untuned
gpt-oss-20b base runs on Managed Compute, which bills dedicated GPU hours, not
tokens: USD 3.95 per A100 GPU-hour, one GPU observed in Lab 0
([Portal check in our test subscription](../CHECKS.md#portal-checks),
[Lab 0 receipt](../lab00/managed-base-cost.json)). That rate is the estimate the portal in our test subscription showed; it is UNVERIFIED against the public
[pricing page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/),
which has a Managed Compute section but loads its prices dynamically. Managed
Compute bills accelerators times instances times hours times the hourly rate
([Learn: Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).
The planning-only `base` token row in the rate card is not used.

The busy-time model cost per 1,000 breaks (USD 0.79 tuned, USD 1.96 base) is a
floor. A tuned deployment that stays up bills USD 0.30 every hour
([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)):
about USD 216 per 30-day month for one, USD 432 for both. At 1,000 breaks a
month that is USD 0.22 per break for the extractor alone; at 10,000 breaks,
about USD 0.02. Either way it is small next to the assumed review labour,
which sets the cost per accepted case. Replace these assumptions with the
desk's own volumes and rates.

## Limits of this evidence

- One run per model. The interval resamples cases, not model answers; the
  `base-mc6c` repeat shows a rerun of the same base moved critical fields by
  about 8 points here.
- 7 realistic messages are too few to judge a rate. Read them as a warning
  sign; here they warn about output validity.
- The base ran on catalog version 10 (Managed Compute) and the tuned models
  were trained from version 11. Whether their weights are the same is
  UNVERIFIED ([Build check V1](../CHECKS.md)).
- Review minutes and the labour rate are assumptions, not measurements.
- No Foundry evaluation of the workflow tickets in this build. The evidence
  standard asks for one where practical. The step-level Foundry comparisons
  for the same tuned models are in Lab 1 and Lab 2
  ([extract](../lab01/trackA/foundry-evaluation.json),
  [code](../lab02/trackA/foundry-evaluation.json)). Track B publishes its
  saved ticket scores with a deterministic String Checker
  (`labs/lab03_trackb/foundry_eval.py`); doing the same for 3A and 3B is
  open follow-up work, not done here.
- [examples.md](examples.md) shows paired cases picked by rule (five wins and
  two regressed or unchanged, realistic first).

## Sources

- Workshop plan, Lab 3 and section 7 (internal build note omitted)
- [Settlement break reasons (original list)](../../data/taxonomies/settlement_break_reasons.json)
- [Microsoft Learn: deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Microsoft Learn: fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)
- [Dated rate card](../lab00/prices.json) and [spend ledger](../SPEND.md)
- [Microsoft Foundry Models pricing, Managed Compute section (prices load dynamically)](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [Portal check in our test subscription: Managed Compute A100 hourly estimate](../CHECKS.md#portal-checks)
- [Microsoft Learn: Managed Compute (billing formula)](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Base scoring handoff receipt](../lab01/workflow-baseline-handoff.json)
- [Repeat scoring handoff receipt (mc6c)](../lab01/workflow-baseline-handoff-mc6c.json) and
  [mc6c lifecycle receipt](../lab01/managed-base-v3-deployment.json)
