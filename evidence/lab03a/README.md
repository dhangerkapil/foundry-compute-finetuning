# Lab 3A evidence: dispute intake (Track A)

Status on 11 December 2026: **MEASURED, BASE AND TUNED.** The pipeline ran end
to end in our test project on the untuned gpt-oss-20b base (run `base`) and
on the tuned Track A extractor and coder from Labs 1 and 2 (run `tuned`), plus
two mixed runs that change one step at a time. The before was fixed as `base`
before any tuned result existed
(evidence standard (internal build note omitted)).
On the synthetic test set the tuned extractor is an improvement on all-fields
exact match. Critical fields, code accuracy and ticket correctness show no
significant difference. On the 7 realistic cases every interval includes zero.
Straight-through stays at 0%, so the review minutes (assumed per case) and the
cost per accepted case do not change. The `base-mc6c` repeat and the
`provisional-oss120b` stand-in are kept below for reference; neither is part
of the before/after.

## Tuned: Track A extractor and coder (measured)

| Item | Value |
|---|---|
| Runs | `tuned`, both steps tuned ([scorecard](tuned/scorecard.md), [summary](tuned/summary.json), [per-case tickets](tuned/cases.jsonl)); `tuned-extract-only` ([scorecard](tuned-extract-only/scorecard.md)) and `tuned-code-only` ([scorecard](tuned-code-only/scorecard.md)) change one step each |
| Models | extract `fsi-lab01-a-extract-6a01` (job `ftjob-4d63dc794f604600bcf5871f126ac20a`) and code `fsi-lab02-a-code-6a01` (job `ftjob-19daead453bb447cb7eb132a94034f49`), both gpt-oss-20b tuned by T6 from catalog version 11 and served on Global Standard. The service does not report the served model version (UNREPORTED) ([extract handoff](../lab01/trackA/workflow-handoff.json), [code handoff](../lab02/trackA/workflow-handoff.json)) |
| Calls | 218 (109 cases, extract and code), 0 call errors, one pass on 11 December 14:54 to 14:57 UTC by job J405. No answer was retried or replaced |
| Same test as `base` | the same frozen cases, prompts, schemas, rules, options and assumptions; `compare` checks every hash before it computes an interval |
| Mixed runs | each mixed run reuses the exact answers of `tuned` for its tuned step and of `base` for its untuned step; the runner accepted every row as an identical request. So the three tuned runs share one set of answers and needed no extra call |
| Hosting cost | USD 0.027: each tuned deployment's busy time (extract 163 s, code 157 s) times USD 0.30 per hour, the same marginal-share method as `base`. This is a floor: a tuned deployment bills hosting for every hour it exists, called or not ([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)), and the lifetimes of these two deployments are in the [spend ledger](../SPEND.md) under T6. The mixed runs add the `base` busy time of their untuned step at USD 3.95 per GPU-hour (USD 0.187 and USD 0.198 in total). The rescore that added hosting ran with a guard that refuses any model call; `cases.jsonl` did not change |

Synthetic results are smoke tests. The realistic column has only 7 cases, so
read it as a warning sign, not a rate.

| Measure (synthetic test n=102 / realistic n=7) | `base` | `tuned` | `tuned-extract-only` | `tuned-code-only` |
|---|---|---|---|---|
| Extract: JSON valid against the schema | 100.0% / 100.0% | 97.1% / 100.0% | 97.1% / 100.0% | 100.0% / 100.0% |
| Extract: all 12 fields exact | 51.0% / 28.6% | 82.4% / 57.1% | 82.4% / 57.1% | 51.0% / 28.6% |
| Extract: critical fields exact | 80.4% / 57.1% | 85.3% / 71.4% | 85.3% / 71.4% | 80.4% / 57.1% |
| Code: accuracy | 76.5% / 85.7% | 78.4% / 100.0% | 76.5% / 85.7% | 78.4% / 100.0% |
| Ticket correct, end to end | 56.9% / 57.1% | 65.7% / 71.4% | 64.7% / 57.1% | 61.8% / 57.1% |
| Gate rate / gate precision (test) | 59.8% / 80.3% | 65.7% / 88.1% | 63.7% / 89.2% | 62.7% / 82.8% |
| Straight-through rate at 95% precision (test) | 0% | 0% | 0% | 0% |
| Escalation-flag recall (test / realistic) | 100% (10) / 100% (4) | 100% / 100% | 100% / 100% | 100% / 100% |
| Wrong tickets a reviewer must correct (test) | 44 | 35 | 36 | 39 |
| Review minutes per case (assumed 12 manual, 8 review, 2 confirm) | 8.0 | 8.0 | 8.0 | 8.0 |
| Model cost per 1,000 test cases, tokens plus busy-time hosting | USD 1.70 | USD 0.64 | USD 2.00 | USD 1.92 |
| Cost per accepted case, model plus assumed review | USD 8.00 | USD 8.00 | USD 8.00 | USD 8.00 |
| Latency p50 / p95 per call (test) | 4.2 s / 22.9 s | 3.7 s / 17.6 s | 2.9 s / 12.1 s | 5.8 s / 23.5 s |

Paired 95% intervals on the same 102 test cases, after minus before, with the
`base-mc6c` repeat (same untuned model, second run) beside them
([tuned](compare-base-vs-tuned.json),
[extract only](compare-base-vs-tuned-extract-only.json),
[code only](compare-base-vs-tuned-code-only.json),
[repeat](compare-base-vs-base-mc6c.json)):

| Measure | `tuned` | `tuned-extract-only` | `tuned-code-only` | Repeat `base-mc6c` |
|---|---|---|---|---|
| Extract: all fields exact | +31.4 (+19.6 to +43.1), **improvement** | +31.4 (+19.6 to +43.1), **improvement** | 0.0 (same answers) | -3.9 (-12.7 to +4.9) |
| Extract: critical fields exact | +4.9 (-3.9 to +13.7), no significant difference | +4.9 (-3.9 to +13.7), no significant difference | 0.0 (same answers) | -7.8 (-14.7 to -1.0) |
| Code: accuracy | +2.0 (-5.9 to +8.8), no significant difference | 0.0 (same answers) | +2.0 (-5.9 to +8.8), no significant difference | 0.0 (-7.8 to +6.9) |
| Ticket correct | +8.8 (-1.0 to +18.6), no significant difference | +7.8 (-1.0 to +16.7), no significant difference | +4.9 (-1.0 to +10.8), no significant difference | -2.0 (-10.8 to +5.9) |

On the 7 realistic cases, `tuned` minus `base` is +28.6 points on all fields,
+14.3 on critical fields, +14.3 on code and +14.3 on tickets. Every interval
starts at 0.0, so each reads as no significant difference.

What the tuned errors show:

- The extractor gain is in the label-style fields: `merchant_response` went
  from 67.6% to 97.1% on test and `claimed_issue` from 83.3% to 93.1%.
- `merchant_name` went the other way, from 99.0% to 90.2%. That loss offsets
  the `claimed_issue` gain on the critical fields, which is why critical-field
  match shows no significant difference.
- 3 tuned extract answers and 1 tuned code answer came back empty, after 52 to
  937 completion tokens (below the 2,048 limit). They fail the schema, go to
  review, and count as wrong. The base had no empty answer here.
- The coder still over-uses refund not credited (`DSP-RC-01`): 13 of its 22
  test errors (15 of 24 for the base).
- Straight-through tickets that are wrong fell from 12 of 61 to 8 of 67, so
  gate precision rose from 80.3% to 88.1%. It is still below the 95% target,
  so every case still goes to a person.
- Test cases with an extra flag (a false alarm, the safe direction) fell from
  12, all `FRAUD_REVIEW`, to 8: 4 `FRAUD_REVIEW`, 4 `CLOCK_UNKNOWN` and 3
  `MANUAL_INTAKE` (a case can carry more than one). No gold flag was missed.
- One run per model. The repeat check shows a rerun of the same base moved
  critical fields by 7.8 points, so the +4.9 here is within that range.

## Untuned base: gpt-oss-20b (measured)

| Item | Value |
|---|---|
| Run | `base` ([scorecard](base/scorecard.md), [summary](base/summary.json), [per-case tickets](base/cases.jsonl)) |
| Model, both steps | untuned gpt-oss-20b, catalog asset version 10, deployment `fsi-lab01-base-mc6b` (Global Managed Compute, one A100 80 GB, created by T6 and deleted by T6 at 10:16:58 UTC on 11 December). Training uses catalog version 11; whether the weights of 10 and 11 are the same is UNVERIFIED ([Build check V1](../CHECKS.md)) |
| Calls | 218 (109 cases, extract and code), 0 errors, made on 11 December 08:29 to 08:38 UTC by jobs J236 (stopped after 2 minutes by a sign-in fault; its finished answers were kept) and J244 |
| Cases and prompts | the same frozen cases and prompts as the stand-in run below; every input hash checked against the frozen pack manifests before scoring (hashes in the summary manifest) |
| Independent check | before commit, agent_a recomputed every request SHA-256 from the frozen inputs and the deployment name: 218 of 218 match, with no duplicate or missing case and step, and `requests_sha256` and `cases_sha256` equalled the [handoff receipt](../lab01/workflow-baseline-handoff.json). `requests_sha256` still does. `cases_sha256` changed once, on 11 December, when a rescore from the cache (no model call) added a case hash and the parsed extraction to each row so examples are bound to what was scored; every other column and the whole summary are unchanged |
| Hosting cost | USD 0.185: this lab's busy time on the shared GPU (169 seconds, the union of call start to call end) times USD 3.95 per GPU-hour. A marginal share, not the deployment lifetime: the same GPU also served the T6 baselines, and its lifetime cost is in the [spend ledger](../SPEND.md) under T6. The 48 seconds when 3A and 3B ran together are counted in both labs. The rate is the portal estimate from our test subscription ([Portal check in our test subscription](../CHECKS.md#portal-checks)), UNVERIFIED against the public [pricing page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/), which loads Managed Compute prices dynamically; Managed Compute bills accelerators times instances times hours times the rate ([Learn: Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)) |
| Mixed runs | each step's request is the system prompt plus the raw case input, so the base answers are reused for the untuned step of `tuned-extract-only` (base code answers) and `tuned-code-only` (base extract answers). Their caches in `outputs/` were seeded from this run; the runner accepted all 109 rows of each as identical requests with no model call |

Synthetic results are smoke tests. The realistic column has only 7 cases, so
read it as a warning sign, not a rate.

| Measure | Synthetic test (n=102) | Realistic (n=7) |
|---|---|---|
| Extract: JSON valid against the schema | 100.0% | 100.0% |
| Extract: all 12 fields exact | 51.0% | 28.6% |
| Extract: critical fields exact | 80.4% | 57.1% |
| Code: accuracy | 76.5% | 85.7% |
| Ticket correct, end to end (critical facts, code, queue, clocks, flags and evidence requests all right) | 56.9% | 57.1% |
| Gate rate / gate precision | 59.8% / 80.3% | 57.1% / 50.0% (4 cases) |
| Straight-through rate at 95% precision | **0%** (gate misses the target) | not judged: under 30 straight-through cases, so all go to review |
| Escalation-flag recall | 100% (10 flags) | 100% (4 flags) |
| Wrong tickets a reviewer must correct | 44 | 3 |
| Review minutes per case, from the assumed 12 manual, 8 review, 2 confirm (not measured) | 8.0 | 8.0 |
| Model cost per 1,000 cases, busy-time hosting (no token charge on Managed Compute) | USD 1.70 | USD 1.70 |
| Cost per accepted case, model plus review at USD 1.00 per minute (assumed; assumes review fixes every reviewed case) | USD 8.00 | USD 8.00 |
| Latency p50 / p95 per call | 4.2 s / 22.9 s | 5.0 s / 10.7 s |
| Call errors | 0 | 0 |

What the base errors show:

- The extractor's weak fields are `merchant_response` (67.6% on test) and
  `claimed_issue` (83.3%). On the realistic set `currency` and `merchant_name`
  drop to 42.9% and 57.1%.
- The coder over-uses refund not credited (`DSP-RC-01`): it is the wrong
  answer in 15 of the 24 test errors, for example cancelled recurring payments
  (7), merchandise not received (4) and damaged goods (2). Paid by other means
  was coded as a duplicate 4 times. No answer was outside the allowed list.
- 31 test cases went to `intake-exception` for a person (2 in the gold
  tickets): 27 because the code conflicts with the claimed issue, 3 with an
  unknown critical fact and 1 with a code that does not fit the card type. The
  cross-checks keep a wrong code from going straight through.
- 12 of the 61 straight-through tickets are wrong (80.3% precision). 7 have the
  right facts and code but miss or add the 'merchant contact attempt and
  outcome' request because `merchant_response` was misread; 5 have a wrong
  critical fact or code.
- 12 test cases raise an extra `FRAUD_REVIEW` flag: a false alarm, the safe
  direction. No gold flag was missed.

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
| Calls | 218 (109 cases, extract and code), 0 errors, made on 11 December 10:59 to 11:01 UTC by job J279 |
| Independent check | before commit, agent_a recomputed every request SHA-256 from the frozen inputs and the deployment name: 218 of 218 match, with no duplicate or missing case and step. `requests_sha256` and `cases_sha256` equal the [mc6c handoff receipt](../lab01/workflow-baseline-handoff-mc6c.json). The data, prompt, schema, rules, option and assumption hashes equal those of `base`, so `compare` accepts the pair |
| Hosting cost | USD 0.142: this lab's busy time on the shared GPU (129 seconds) times USD 3.95 per GPU-hour, the same marginal share as `base`. 3A and 3B ran together for all 129 seconds, so the time is counted in both labs. The deployment's lifetime cost is in the [spend ledger](../SPEND.md) under T6. The cost was added by a rescore from the cache with a guard that refuses any model call; `cases.jsonl` and its hash did not change |

| Measure (synthetic test n=102 / realistic n=7) | `base` | `base-mc6c` |
|---|---|---|
| Extract: all 12 fields exact | 51.0% / 28.6% | 47.1% / 42.9% |
| Extract: critical fields exact | 80.4% / 57.1% | 72.5% / 71.4% |
| Code: accuracy | 76.5% / 85.7% | 76.5% / 85.7% |
| Ticket correct, end to end | 56.9% / 57.1% | 54.9% / 57.1% |
| Gate rate / gate precision (test) | 59.8% / 80.3% | 64.7% / 74.2% |
| Straight-through rate at 95% precision (test) | 0% | 0% |
| Wrong tickets a reviewer must correct (test) | 44 | 46 |
| Model cost per 1,000 cases, busy-time hosting | USD 1.70 | USD 1.30 |
| Cost per accepted case, model plus assumed review | USD 8.00 | USD 8.00 |

Paired 95% intervals, `base-mc6c` minus `base`, on the same 102 test cases
([comparison file](compare-base-vs-base-mc6c.json)):

| Measure | Difference | 95% interval | What the rule says |
|---|---|---|---|
| Extract: all fields exact | -3.9 points | -12.7 to +4.9 | no significant difference |
| Extract: critical fields exact | -7.8 points | -14.7 to -1.0 | the interval excludes zero |
| Code: accuracy | 0.0 points | -7.8 to +6.9 | no significant difference |
| Ticket correct | -2.0 points | -10.8 to +5.9 | no significant difference |

On the 7 realistic cases every interval includes zero.

What the repeat shows:

- Only 66 of 109 extract answers and 91 of 109 code answers are word for
  word the same as in `base`. The calls set no temperature or seed, only a
  token limit, so the model samples a new answer on each run.
- On critical facts, 12 test cases went from right to wrong and 4 from wrong
  to right. `merchant_name` (down 5.9 points) and `claimed_issue` (down 2.9
  points) moved most.
- So a second run of the same untuned model moved critical-field exact match
  by 7.8 points, and the paired interval excludes zero. The interval
  resamples cases, not model answers, so it does not cover this run-to-run
  variation.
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
| Cases | 102 synthetic test and 7 realistic dispute items from the frozen `a-extract` pack (generator 0.4.1, freeze commit 36f2a24) |
| Hashes (SHA-256) | `a-extract/test.jsonl` `27b68adcba38114829a09881c13da976d335e015bae56231c6d3c00566764469`; `realistic.jsonl` `f5af6859a89788ca3e8bc2f7cf8cf882f49d19e709f1099be1ec3e68a3ef2219`; both match the frozen values in [data/README.md](../../data/README.md) |
| Prompts | the Lab 1 and Lab 2 prompts, unchanged (`a-extract.dispute`, `a-code.dispute`; SHA-256 in the summary manifest) |
| Calls | 218 extract and code calls plus one retried after HTTP 429; 0 errors in the final run |
| Rules check | 32 offline tests pass (12 for 3A, 17 for 3B and the shared engine, 3 for workflow sign-in); the oracle run (gold answers through the rules) scores 100% ticket correctness and flag recall |
| Cache binding | every cached answer carries the SHA-256 of its request (endpoint, deployment, prompt, input and options). These calls were made before that binding existed; they were bound on 11 December after checking that every input file matches the frozen pack manifests and that no pack, prompt or `.env` change came after the freeze. A changed request now refuses the cache |

## Results (stand-in model, not a fine-tuning result)

Synthetic results are smoke tests. The realistic column has only 7 cases, so
read it as a warning sign, not a rate.

| Measure | Synthetic test (n=102) | Realistic (n=7) |
|---|---|---|
| Extract: all 12 fields exact | 41.2% | 14.3% |
| Extract: critical fields exact | 79.4% | 57.1% |
| Code: accuracy | 86.3% | 100.0% |
| Ticket correct, end to end (critical facts, code, queue, clocks, flags and evidence requests all right) | 64.7% | 57.1% |
| Gate rate / gate precision | 67.6% / 79.7% | 42.9% / 66.7% (3 cases) |
| Straight-through rate at 95% precision | **0%** (gate misses the target) | not judged: under 30 straight-through cases, so all go to review |
| Escalation-flag recall | 100% (10 flags) | 100% (4 flags) |
| Wrong tickets a reviewer must correct | 36 | 3 |
| Review minutes per case, from the assumed 12 manual, 8 review, 2 confirm (not measured) | 8.0 | 8.0 |
| Model cost per 1,000 cases, tokens only | USD 0.69 | USD 0.71 |
| Cost per accepted case, model plus review at USD 1.00 per minute (assumed; assumes review fixes every reviewed case) | USD 8.00 | USD 8.00 |
| Latency p50 / p95 per call | 1.1 s / 17.5 s | 4.9 s / 10.2 s |

What the errors show:

- The extractor's weak fields are `merchant_response` (54.9% on test) and
  `claimed_issue` (82.4%), then `refund_amount` (95.1%). The other nine fields
  are 98% to 100% on test, but
  `currency` and `merchant_name` drop to 42.9% and 57.1% on the realistic set.
- The coder's main confusion is cancelled recurring payments
  (`DSP-GS-06`) coded as refund not credited (`DSP-RC-01`), 5 of 14 test errors.
- The cross-checks work as intended: 21 test cases where the code conflicts
  with the card type or the claimed issue went to `intake-exception` for a person.
- The gate's 20.3% error rate (14 of 69 straight-through tickets wrong) is far
  above the 5% budget, so at fixed precision every case still goes to a person.
  7 of the 14 have a wrong critical fact (4 of them also a wrong code). The other
  7 miss or add the 'merchant contact attempt and outcome' request because
  `merchant_response` was misread. Before round 1 of review the scorer ignored
  both, and reported 92.8% gate precision.
- 7 test cases raise an extra `FRAUD_REVIEW` flag: a false alarm, the safe
  direction. A fraud claim in the record now flags even when the code is wrong.
- The synthetic test set has no late notices, so `LATE_NOTICE` recall is not
  exercised by model output here; the unit tests cover it. The 10 test flags
  are 9 `FRAUD_REVIEW` and 1 `CLOCK_UNKNOWN`.
- A rules defect found in this run was fixed before the final scoring: network
  disputes had raised a spurious `CLOCK_UNKNOWN` flag. They now carry no Reg E
  or Reg Z clock, and a test covers it.

## Evidence pack files

The files the evidence standard (internal build note omitted)
asks for, built from the saved runs by `python -m labs.lab03_common.report --lab 3a`. It makes no model call
and changes no scored file.

| File | What it holds |
|---|---|
| [scorecard.md](tuned/scorecard.md) per run, and the tables above | Metrics for `base`, the mixed runs and `tuned`, with the paired differences, 95% intervals, n, hashes, deployments and date |
| [charts/before-after-test.png](charts/before-after-test.png), [charts/before-after-realistic.png](charts/before-after-realistic.png) | Before/after bars for each metric, both splits |
| [charts/paired-deltas-test.png](charts/paired-deltas-test.png), [charts/paired-deltas-realistic.png](charts/paired-deltas-realistic.png) | Each tuned run minus `base` with its 95% interval, and the `base-mc6c` repeat beside it |
| [charts/field-deltas-test.png](charts/field-deltas-test.png) | Tuned minus base accuracy for each extracted field. A schema-invalid answer counts as wrong on every field |
| [charts/confusion-base-test.png](charts/confusion-base-test.png), [charts/confusion-tuned-test.png](charts/confusion-tuned-test.png) | Code confusion matrices before and after, test split |
| [examples.md](examples.md) | Five wins and two regressed or unchanged cases, side by side, realistic first |
| Training curves | Not redrawn: this lab reuses the Lab 1 and Lab 2 Track A models. See [extractor training.png](../lab01/trackA/training.png) and [coder training.png](../lab02/trackA/training.png); they are supporting telemetry, not proof of quality |
| [source-hash-migration.json](source-hash-migration.json) | Why the recorded `rules.py` and `workflow.py` hashes changed on 11 December 2026: they now hash the source as text, so CRLF and LF checkouts agree. Old and new values, and the rule that only line endings differed. No answer was rescored |
| [cost_latency.md](cost_latency.md) | Model cost per 1,000 cases, cost per accepted case, p50 and p95 latency for every run, and the break-even volume |
| [manifest.json](manifest.json) | Data, prompt, schema and scoring-code hashes, request and case hashes per run, deployments, job IDs, model versions, cost estimates, the paired differences, and links to the Lab 1 and Lab 2 manifests that hold the training hyperparameters |

## Priced decision for each step (measured)

Inputs: the measured `base`, `tuned` and mixed runs above, the dated rate card in
[evidence/lab00/prices.json](../lab00/prices.json) (tuned gpt-oss-20b USD 0.07
input and USD 0.30 output per million tokens, plus USD 0.30 per hour hosting,
retail estimates checked on 10 December 2026 against the
[pricing page](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)),
the Managed Compute estimate below, and the review-minute assumptions above.
The 300 or more cases agreed in advance for a straight-through decision are
not in this test set (102 synthetic and 7 realistic).

| Step | Measured evidence | Decision | Price | What would change it |
|---|---|---|---|---|
| Extract | Tuned all-fields exact +31.4 points (+19.6 to +43.1), an improvement; critical fields +4.9 (-3.9 to +13.7), no significant difference, inside the 7.8-point repeat movement. Realistic: every interval includes zero. `merchant_response` 67.6% to 97.1%, but `merchant_name` 99.0% to 90.2% and 3 empty answers | **Tune the extractor.** Keep the tuned extractor as the PoC candidate for this step: it fixes the field that drove the wrong evidence requests. Before an MVP, find why `merchant_name` fell (check its training labels) and keep empty answers routed to review | Tokens about USD 0.30 per 1,000 cases. Hosting USD 0.30 per hour, about USD 216 per 30-day month for an always-on deployment | Critical-field interval entirely above zero on a larger realistic set; or `merchant_name` loss confirmed, which would send it back to the prompt |
| Code | Tuned coder +2.0 points (-5.9 to +8.8), no significant difference, on test and realistic; `DSP-RC-01` still 13 of 22 errors; ticket correctness with only the coder tuned +4.9 (-1.0 to +10.8), no significant difference | **Keep the prompt, add retrieval of label definitions** (the definitions of the likely sibling codes in the prompt). Do not host a tuned coder: it would cost about USD 216 a month for no measured gain | Retrieval: a few hundred extra input tokens per case, UNVERIFIED until measured | A coder interval entirely above zero after retrieval is tried, or a larger test set |
| Rules and queue | 100% on gold; flags never suppressed; escalation recall 100% in every run | **Keep as code.** Not a tuning candidate | No model cost | A rules defect found in review |
| End to end | Gate precision 88.1% tuned against 80.3% base, still below 95%, so straight-through stays 0%. Wrong tickets a reviewer must correct fell from 44 to 35 of 102. Cost per accepted case USD 8.00 in both, because review minutes are assumed per case, not per correction | **Do not switch on straight-through yet; stop spending on the coder.** The tuned extractor's measured value today is fewer corrections, not fewer review minutes. Time real reviews before claiming a minute saving | At USD 216 a month per tuned deployment and the assumed USD 1.00 per minute, a deployment pays for itself only by moving about 36 cases a month from review (8 minutes) to confirm (2 minutes). Measured today: 0 | Gate precision at or above 95% on 300 or more cases agreed in advance |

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

The busy-time model cost per 1,000 cases (USD 0.64 tuned, USD 1.70 base) is a
floor. A tuned deployment that stays up bills USD 0.30 every hour
([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)):
about USD 216 per 30-day month for one, USD 432 for both. At 1,000 cases a
month that is USD 0.22 per case for the extractor alone; at 10,000 cases, about
USD 0.02. Either way it is small next to the assumed review labour, which sets
the cost per accepted case. Replace these assumptions with the team's own
volumes and rates.

## Limits of this evidence

- One run per model. The interval resamples cases, not model answers; the
  `base-mc6c` repeat shows a rerun can move critical fields by about 8 points.
- 7 realistic cases are too few to judge a rate. Read them as a warning sign.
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
- [12 CFR 1005.11 (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/) and [12 CFR 1026.13 (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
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
- [12 CFR 1005.11 official interpretation (point-of-sale debit includes mail and telephone orders, never ATM)](https://www.consumerfinance.gov/rules-policy/regulations/1005/interp-11/)
