# Capstone worked example: card dispute intake (Track A)

This is the [decision-record template](decision-record.md) filled in from the workshop's real evidence. Every measured number links to the evidence file it came from. The workflow comparison behind sections 1 to 7 was produced in the build environment on 10 and 11 December 2026. The climb table in section 7 adds two later records: the round-2 training runs of 12 December and the gpt-oss-120b calibration of 15 December 2026 (UTC). Numbers marked **assumed** are inputs a real team replaces with its own.

Read it as a model answer for the capstone, not as advice for any real bank. The data is synthetic, and workshop numbers are smoke tests (plan, section 7 (internal build note omitted)).

## 1. The problem

| Field | Answer |
|---|---|
| Team and track | Worked example, Track A (payments and capital markets) |
| Workflow | Card dispute intake: a customer disputes a card transaction; an analyst reads the bundle, records the facts, picks a dispute category, applies the Reg E or Reg Z clock and requests evidence ([Lab 3A guide](../labs/lab03a.md)) |
| Business owner | Head of card disputes (role only) |
| Monthly volume | **Assumed** 10,000 cases a month |
| Today's review minutes per case | **Assumed** 12 for manual intake, 8 to review a drafted ticket, 2 to confirm one ([3A evidence](../../evidence/lab03a/README.md)) |
| Labour rate | **Assumed** USD 1.00 per minute |
| Today's straight-through rate | 0%: every case goes to a person |
| What a wrong answer costs | A missed Reg E or Reg Z deadline ([Reg E](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/), [Reg Z](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)), a wrong evidence request, rework |
| Decisions the model must never make | Provisional credit, the final outcome of the dispute, any money movement |

## 2. The steps in the workflow

| Step | Done today by | Candidate for a model? | Why or why not |
|---|---|---|---|
| Ingest | System | No | Deterministic parsing |
| Extract 12 facts into a JSON record | Analyst | **Yes** | Free text to a fixed schema; the Lab 1 extractor pattern |
| Rules: Reg E and Reg Z clocks, evidence checklist | Analyst with a checklist | No | Rules stay in code. They scored 100% on gold in every run, and a flag is never suppressed ([3A evidence](../../evidence/lab03a/README.md#priced-decision-for-each-step-measured)) |
| Code the dispute category | Analyst | **Yes** | Closed label list; the Lab 2 coder pattern |
| Route to review | Analyst | No | People decide every outcome |

## 3. The baseline ladder

Each step was first measured on its own lab test set, then inside the workflow.

**Extract step** ([Lab 1 Track A scorecard](../../evidence/lab01/trackA/scorecard.md)). Metric: record exact match, all fields right.

| Rung | Model | Test (n=300) | Realistic (n=20) |
|---|---|---|---|
| 1. Prompt only, no fine-tuning | gpt-oss-20b | 50.7% | 45.0% |
| 1b. Larger open model, prompted | gpt-oss-120b | 51.0% | 40.0% |
| 1c. Frontier model, prompted (comparator only, never training data) | gpt-6-astra | 90.0% | 75.0% |
| 2. Retrieval | not measured | | |
| 3. Agent Optimizer | not applicable: this step is not an agent | | |
| 4. Fine-tuned | gpt-oss-20b, Track A extractor | 78.3% | 65.0% |

**Code step** ([Lab 2 Track A scorecard](../../evidence/lab02/trackA/scorecard.md)). Metric: top-1 accuracy.

| Rung | Model | Test (n=300) | Realistic (n=20) |
|---|---|---|---|
| 1. Prompt only, no fine-tuning | gpt-oss-20b | 72.0% | 95.0% |
| 1b. Larger open model, prompted | gpt-oss-120b | 85.3% | 100.0% |
| 1c. Frontier model, prompted (comparator only) | gpt-6-astra | 96.3% | 100.0% |
| 2. Retrieval | not measured | | |
| 4. Fine-tuned | gpt-oss-20b, Track A coder | 92.0% | 100.0% |

The realistic sets are small and agent-written, not human gold. Read them as warning signs, not rates.

## 4. Tuned results with confidence intervals

"Paired difference" is tuned minus base, in points, on the same items. This compares the model you can run without fine-tuning with the model you run after fine-tuning. The evidence files record the serving and version difference behind that sentence ([Lab 1 scorecard](../../evidence/lab01/trackA/scorecard.md), [Build checks](../../evidence/CHECKS.md)).

| Step | Metric | Base | Tuned | Paired difference (95% CI) | n | Verdict | Realistic: difference (95% CI) |
|---|---|---|---|---|---|---|---|
| Extract, own test ([Lab 1](../../evidence/lab01/trackA/scorecard.md)) | Record exact match | 50.7% | 78.3% | +27.7 (+20.7 to +34.7) | 300 | Improvement | +20.0 (0.0 to +40.0), no significant difference |
| Code, own test ([Lab 2](../../evidence/lab02/trackA/scorecard.md)) | Accuracy | 72.0% | 92.0% | +20.0 (+14.7 to +25.3) | 300 | Improvement | +5.0 (0.0 to +15.0), no significant difference |
| Extract, in the workflow ([3A](../../evidence/lab03a/README.md)) | All 12 fields exact | 51.0% | 82.4% | +31.4 (+19.6 to +43.1) | 102 | Improvement | +28.6, interval starts at 0.0: no significant difference (n=7) |
| Extract, in the workflow | Critical fields exact | 80.4% | 85.3% | +4.9 (-3.9 to +13.7) | 102 | No significant difference | +14.3, no significant difference (n=7) |
| Code, in the workflow | Accuracy | 76.5% | 78.4% | +2.0 (-5.9 to +8.8) | 102 | No significant difference | +14.3, no significant difference (n=7) |
| End to end | Ticket correct | 56.9% | 65.7% | +8.8 (-1.0 to +18.6) | 102 | No significant difference | +14.3, no significant difference (n=7) |

Sources for the workflow rows: [compare-base-vs-tuned.json](../../evidence/lab03a/compare-base-vs-tuned.json) and the [3A evidence README](../../evidence/lab03a/README.md).

Three lessons from this table:

1. **A step-level gain does not always survive the workflow.** The coder gained 20 points on its own test set, but only 2 points, with no significant difference, on the dispute cases.
2. **Check run-to-run movement.** A second run of the same base model moved critical fields by -7.8 points (-14.7 to -1.0) ([repeat comparison](../../evidence/lab03a/compare-base-vs-base-mc6c.json)). A gain of about 8 points or less is within that range.
3. **Look for losses as well as gains.** `merchant_response` rose from 67.6% to 97.1%, but `merchant_name` fell from 99.0% to 90.2%, and 3 tuned answers came back empty ([3A evidence](../../evidence/lab03a/README.md)).

## 5. Cost per accepted record

| Item | Base | Tuned | Source |
|---|---|---|---|
| Model cost per 1,000 cases, busy time only | USD 1.70 (Managed Compute GPU time, no token charge) | USD 0.64 (tokens plus busy-time hosting) | [3A evidence](../../evidence/lab03a/README.md) |
| Hosting while deployed | USD 3.95 per A100 GPU-hour (portal estimate from our test subscription, UNVERIFIED against the public price page) | USD 0.30 per hour per tuned deployment, about USD 216 per 30-day month | [3A pricing notes](../../evidence/lab03a/README.md#priced-decision-for-each-step-measured), [deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models) |
| Training, one epoch on the Global tier | none | Extractor USD 3.97, coder USD 7.65 (service billing telemetry; invoice not yet reconciled) | [spend ledger](../../evidence/SPEND.md) |
| Straight-through at 95% precision | 0% | 0% (gate precision 80.3% to 88.1%) | [3A evidence](../../evidence/lab03a/README.md) |
| Wrong tickets a reviewer must correct (of 102) | 44 | 35 | [3A evidence](../../evidence/lab03a/README.md) |
| Review minutes per case (**assumed**) | 8.0 | 8.0 | |
| **Cost per accepted case**, accepted after review (model busy-time cost plus assumed review; assumes review fixes every reviewed case, so all 102 cases count as accepted) | **USD 8.00** | **USD 8.00** | [3A evidence](../../evidence/lab03a/README.md) |
| Break-even | | A tuned deployment pays for itself only if it moves about 36 cases a month from review (8 minutes) to confirm (2 minutes). Measured today: 0 | [3A priced decision](../../evidence/lab03a/README.md#priced-decision-for-each-step-measured) |
| Latency p50 / p95 per call | 4.2 s / 22.9 s | 3.7 s / 17.6 s | [3A evidence](../../evidence/lab03a/README.md) |

No case is accepted automatically: straight-through is 0% in both runs. The model cost here is a busy-time floor, not a full monthly hosting allocation; a tuned deployment that stays up adds about USD 216 a month. The model cost is small next to the review labour, which sets the cost per accepted case. Until straight-through is switched on, the tuned extractor's value is fewer corrections, not fewer minutes.

## 6. Risks and owners

| Risk | Example | Owner (role) | Mitigation |
|---|---|---|---|
| Model-risk evidence | SR 11-7 was replaced on 17 April 2026 by [SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm), whose guidance puts generative AI out of scope ([M3](../concepts/03-governance-and-risk.md#1-model-risk-evidence-mapped-to-sr-11-7)) | Model-risk lead | Confirm the firm's own standard for generative AI; use the evidence pack as the outcomes-analysis record |
| Data handling and residency | Global training copies data and weights to where training runs ([training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)) | Data protection officer | Synthetic data in the PoC; agree the MVP training tier and region before real data |
| Terms and licences | gpt-oss is Apache-2.0; labels were generated by code, with no proprietary model output used as training data ([M3](../concepts/03-governance-and-risk.md#3-terms-and-model-licences)) | Legal | Keep code-generated labels until Legal confirms any other source |
| Safety evaluation | Not part of this workshop evidence | Responsible AI lead | Run the [fine-tuning safety evaluation](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation) before the MVP |
| Lifecycle | The service does not report the served version of the tuned model (UNREPORTED) | Platform owner | Record versions at each retrain; follow the [retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) |
| Regulatory clocks | A wrong date or a missed flag | Disputes operations lead | Clocks and flags stay in code; escalation-flag recall was 100% in every run |
| Empty answers | 3 of 102 tuned extract answers were empty | PoC engineer | Route empty or invalid answers to review; count them as wrong |

## 7. Decision for each step

| Step | Decision | The evidence that decides it | What would change it |
|---|---|---|---|
| Extract | **Tune the extractor** (PoC candidate) | All-fields exact +31.4 (+19.6 to +43.1); fixes the field that drove wrong evidence requests | Critical fields still no significant difference; find why `merchant_name` fell before the MVP |
| Code | **Keep the prompt, add retrieval of label definitions** | +2.0 (-5.9 to +8.8) in the workflow; hosting a tuned coder costs about USD 216 a month for no measured gain | A coder interval entirely above zero after retrieval is tried |
| Rules and queue | **Keep as code** | 100% on gold; flags never suppressed | A rules defect found in review |
| End to end | **Do not switch on straight-through yet** | Gate precision 88.1%, below the 95% target | Gate precision at or above 95% on 300 or more cases agreed in advance |

Source: [3A priced decision](../../evidence/lab03a/README.md#priced-decision-for-each-step-measured).

### The climb behind each decision

The decisions above rest on the earlier paired comparison, in which the untuned model ran on Managed Compute and the tuned model serverless. The build's same-serving climb on gpt-oss-120b recorded the following for the same Track A extract and code steps. No adapter was trained, so it adds no gain and changes none of the decisions above; it shows what the ledger section of a record looks like.

| Step | Rung | Decision | The gate that decided it | Cost of the rung | Priced reason |
|---|---|---|---|---|---|
| Extract | Round-2 SFT recipes on gpt-oss-20b (cross-serving) | Historical only | Gates not evaluated: the runs had no repeats and no five-split contract ([a-extract ledger](../../evidence/v2/hc3/a-extract/ledger.md)) | About USD 55.78 to train the three pilot recipes, a token-based estimate; validation hosting is extra ([spend ledger](../../evidence/SPEND.md)) | Measurements to learn from, not a gate decision; an MVP spend needs a gated climb |
| Extract | R0, untuned gpt-oss-120b on one LoRA target | Stop: no headroom | G1: structured field F1 0.908 on 300 synthetic development cases, at or above 0.90 ([slot 2 gates](../../evidence/v2/hc4/slots/slot-2/gates.md)) | About USD 40 for one calibration that scored five packs on the same target: USD 24.71 hosting (93.7 minutes on 2 H100 GPUs) and USD 15 Content Safety, both estimates ([calibration](../../evidence/v2/hc4/CALIBRATION.md), [spend ledger](../../evidence/SPEND.md)) | No training spend: there is no measured gap on this data to buy back. The realistic set was not run |
| Code | R0, untuned gpt-oss-120b on one LoRA target | Hold: admission invalid | G1 not admitted: one empty final answer in 900 observations broke the frozen admission rule ([slot 4 gates](../../evidence/v2/hc4/slots/slot-4/gates.md)) | Shared with the Extract R0 row: the same calibration | Rerun R0 before pricing any coder training |
| Code | R2 SFT and R3 RFT adapters | Not completed (time-boxed) | No training job was created ([slot outcomes](../../evidence/v2/hc4/slot-outcomes.md)) | USD 0: no job created | No gain claimed |

## 8. The 12-week MVP plan

| Weeks | Work | Exit check |
|---|---|---|
| 1 to 2 | Pull 1,000 historical disputes; subject-matter experts label the 12 facts and the category | Label agreement measured on a 100-case double-labelled sample |
| 3 to 4 | Re-run the base extractor and the prompted coder with label-definition retrieval on 500 frozen cases | Baseline signed off by the business owner |
| 5 to 7 | Retrain the extractor on real labels; fix the `merchant_name` labels; score on the same 500 cases | Paired CI computed |
| 8 to 9 | Safety evaluation, model-risk pack, residency and Legal sign-off | Sign-offs recorded |
| 10 to 12 | Shadow run beside the analysts, with people deciding every case; time real reviews | Thresholds below |

| Success threshold (proposed, to agree before week 1) | Value |
|---|---|
| Critical-fields paired difference, lower 95% bound | above 0 |
| Empty or schema-invalid answers | at most 1% |
| Escalation-flag recall | 100% |
| Gate precision for straight-through | at least 95% on 300 or more cases |
| Measured review minutes per case | lower than the base by an amount the business owner sets |

## Sources

- [Lab 3A evidence and priced decision](../../evidence/lab03a/README.md)
- [Lab 1 Track A scorecard](../../evidence/lab01/trackA/scorecard.md) and [Lab 2 Track A scorecard](../../evidence/lab02/trackA/scorecard.md)
- [Spend ledger](../../evidence/SPEND.md) and [Build checks](../../evidence/CHECKS.md)
- Workshop plan, Lab 3 and section 7 (internal build note omitted)
- [12 CFR 1005.11 (Reg E)](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/) and [12 CFR 1026.13 (Reg Z)](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
- [SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm)
- Microsoft Learn: [fine-tuning overview, training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types) · [deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models) · [fine-tuning safety evaluation](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation) · [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
