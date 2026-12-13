# Reading the evidence: before/after scorecards

Level 100 to 200. Read this before the first lab readout. It explains how to read the evidence pack that every fine-tuning lab produces, and how to turn it into a decision.

![Before/after evidence flow: one frozen test set and prompt feed the base and tuned deployments; the paired 95% interval leads to one of three reports, improvement, regression or no significant difference; all three go into the evidence pack](../images/diagrams/04-before-after-evidence-flow.png)

*Figure: how a before/after evidence pack is produced. The base model runs on the simplest deployment it supports; for gpt-oss-20b that is Managed Compute (section 1). The interval step has three outcomes: improvement, regression, or no significant difference. Source: workshop plan, section 7 (internal build note omitted).*

## 1. The one comparison that matters

Every fine-tuned model in this workshop is compared with **the same base model with no fine-tuning**. Both answer **the same frozen test set** with **the same prompt** (workshop plan, section 7 (internal build note omitted)).

The plan asks for the base model on a simple serverless deployment. Use one when the base model offers it. The workshop default, gpt-oss-20b, does not. Learn lists the untuned model as "Available via managed compute and Foundry Local" ([Foundry Models sold by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)). In our test subscription, an untuned serverless Global Standard deployment was rejected: the SKU "is not supported by the model 'gpt-oss-20b' version: '11'" ([V1 check](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)). So the Lab 0 baseline ran on **Managed Compute**, on one A100 GPU billed by the hour ([Lab 0 evidence](../../evidence/lab00/README.md#comparison-qualification), [deployment receipt](../../evidence/lab00/managed-base-deployment.json)). The tuned gpt-oss-20b serves on serverless Global Standard ([M2, model lanes](02-training-types-and-where-they-run.md#5-model-lanes)).

So the base and the tuned model can run on different serving options. That is the case for gpt-oss-20b, the default base in Labs 0 to 3. It is also the case for a preview open-weight adapter, such as the gpt-oss-120b RFT adapter in Lab 2, which serves only on Managed Compute ([fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). When base and tuned run on different serving options, record that beside the result. Part of any difference, in quality as well as latency and cost, can then come from the serving runtime rather than the training. The harness labels such a pairing "cross-serving" and prints a caveat that it "does not isolate the effect of fine-tuning" ([harness evidence module](../../harness/fsi_ft/evidence.py)).

For gpt-oss-20b there are two more caveats. First, the Managed Compute base is registry asset version 10, while the fine-tuning catalog uses version 11. These are different version systems, so whether the weights are identical is UNVERIFIED, and runtime and quantization may differ ([V1 check](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)). Second, the two are billed differently. Managed Compute is "billed hourly per accelerator" while the deployment runs ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)). A tuned serverless model is billed per token plus a "fine-tuned-model hourly hosting fee" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). Compare the full cost at your volume, not the two price lists.

If no untuned deployment of the base model can be created at all, there is no "before", and no improvement can be claimed. That is the state of Lab 4 on MAI-Code-1.1-Flash as of 11 December 2026 ([M2, MAI facts](02-training-types-and-where-they-run.md#mai-facts-to-teach), [Lab 4 blocker](../../evidence/lab04/blocker.json)).

Why this design:

- **Same base model.** This rules out the most obvious other explanation: a switch to a bigger or newer model. On its own it does not prove that the training caused the change. That also needs matched serving conditions and matched evaluation settings, such as decoding options and token limits. When the serving differs, the scorecard says "cross-serving" and reports an observed difference, not a training effect ([harness evidence module](../../harness/fsi_ft/evidence.py)).
- **Same frozen test set.** "Frozen" means the test items never change and are never used for training. The scorecard prints the test set's SHA-256 hash, so anyone can check that both models saw the same items ([fixture scorecard](../../evidence/fixture/scorecard.md)).
- **Same prompt.** The prompt hash is printed too. A better prompt alone can move scores, so it must stay fixed.

Other models (a larger open model, a frontier model, an MAI model) appear as **comparators**. They give context. They are not the test of whether fine-tuning worked (workshop plan, Lab 0 step 5 (internal build note omitted)).

## 2. What is in the evidence pack

The harness writes one folder per lab and track, `evidence/<lab>/<track>/` (workshop plan, section 7 (internal build note omitted)):

| File | What it tells you | How to use it |
|---|---|---|
| `scorecard.md` and `scorecard.html` | Metrics for base, comparators and tuned; the paired difference with its 95% interval; n; test-set and prompt hashes; deployments and model versions; date | Start here. Read the reality-check table first. |
| `charts/*.png` | Before/after bars, per-class or per-field deltas, confusion matrices, accuracy against label-space size (Lab 2) | Find *where* the change happened. |
| `examples.md` | Five wins side by side, and at least two cases that regressed or did not change | Check that wins are real and that losses are acceptable. |
| `training.png` | Training and validation loss, or reward | Supporting telemetry only. "Training reward is service telemetry, not held-out task-quality evidence" ([reference repo @ 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)). Learn adds that rising reward "doesn't establish better task performance if the model exploits the grader" ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)). |
| `cost_latency.md` | Cost per 1,000 items, p50 and p95 latency, break-even volume | Feed the priced decision. |
| `manifest.json` | Data hashes, job IDs, model versions, hyperparameters, grader settings, cost estimate | Reproduce or audit the run. |

A labelled example built from offline fixtures is in [evidence/fixture](../../evidence/fixture/scorecard.md). Its outputs are authored test data, so it makes **no** claim about any model. We use it below only to practise reading.

## 3. Read the scorecard top to bottom

### Step 1. Check the header

Look for the date, the number of paired items (n), the dataset type and the two hashes. In the fixture, n is 12 and the dataset type is synthetic ([fixture scorecard](../../evidence/fixture/scorecard.md)).

Ask yourself:

- Is n large enough? Workshop test sets have 300 items per pack ([data README](../../data/README.md)). That is enough for a smoke test, not for an MVP decision (see section 6).
- Do the hashes match the test set your team froze?

### Step 2. Read the reality-check table first

Each scorecard puts the synthetic result and the realistic-set result side by side. The fixture shows ([fixture scorecard](../../evidence/fixture/scorecard.md)):

| Set | Base | Tuned | Tuned minus base (95% paired CI) |
|---|---:|---:|---|
| Main set (synthetic) | 0.4167 | 0.9167 | 0.5000 [0.0833, 0.8333]; improvement |
| Realistic set | 0.5000 | 0.5833 | 0.0833 [0.0000, 0.2500]; no significant difference |

How to read it:

- On the synthetic set, the tuned model looks much better.
- On the realistic set, the gain shrinks, and the interval touches zero. The correct wording is "no significant difference".
- The tuned model lost 0.33 accuracy between the synthetic and the realistic set. That drop is a warning that the model learned the generator's patterns, not the task.

The workshop rule: **never headline a synthetic score without the realistic-set result beside it** (workshop plan, section 7 (internal build note omitted)).

### Step 3. Read the metrics table

Each row is one metric. The last two columns are the paired difference with its interval, and the assessment. The assessment is one of "improvement", "regression" or "no significant difference" ([harness statistics](../../harness/fsi_ft/stats.py)).

Look at three kinds of metric:

1. **The primary metric**, chosen before the run. For coding labs it is accuracy or macro-F1. For extraction labs it is field-level F1 (workshop plan, Labs 1 and 2 (internal build note omitted)).
2. **Guard metrics** that must not get worse: invalid-label rate, invented-field rate, JSON validity, lowest per-class recall, and, in Lab 3, recall on escalation flags (workshop plan, Labs 1 to 3 (internal build note omitted)).
3. **Operations metrics** that turn quality into money: auto-accept rate at fixed precision, review minutes, straight-through rate and cost per accepted record (workshop plan, Lab 3 (internal build note omitted)).

In the fixture, lowest per-class recall rose by 0.50, but the interval runs from -0.10 to 1.00. So the scorecard says "no significant difference", even though the point estimate is large ([fixture scorecard](../../evidence/fixture/scorecard.md)). A big number with a wide interval is not evidence.

### Step 4. Look at the charts and examples

- **Per-class or per-field deltas** show whether the gain is broad or comes from a few classes.
- **Confusion matrices** show which labels the models mix up, before and after.
- **Examples** let you check the wins by eye. Read the regressions too. A regression on a high-risk class can outweigh many small wins.

### Step 5. Read cost and latency

Read `cost_latency.md` last. What "worth it" means depends on the trigger you are testing (section 6). Under trigger 1, the quality gain must pay for the training, hosting and review costs at your volume, for example through more straight-through records and fewer review minutes. Under trigger 2, the tuned model must cost less in full at your volume, while its quality stays within the loss you agreed before the run. See [When to fine-tune](01-when-to-fine-tune.md#4-fsi-value-measures) for the value measures, and the [cost management page](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management) for how training and hosting are billed.

## 4. Paired differences and confidence intervals, in plain words

**Paired difference.** For each test item we know whether the base model was right and whether the tuned model was right. The paired difference is the tuned score minus the base score, computed on the same items. Pairing removes noise from item difficulty. Some items are hard for every model; pairing compares like with like ([harness statistics](../../harness/fsi_ft/stats.py)).

**Bootstrap.** We do not know how the result would change with a different sample of test items. The bootstrap estimates that. It draws a new sample of n items from the test set *with replacement*, many times. For each draw it recomputes the tuned minus base difference on the same drawn items. The harness uses 2,000 draws and a fixed seed, so the result is repeatable ([harness statistics](../../harness/fsi_ft/stats.py)).

**95% confidence interval.** Sort the 2,000 differences. The interval runs from the 2.5th to the 97.5th percentile ([harness statistics](../../harness/fsi_ft/stats.py)). In plain words: the interval is the range of improvements that are consistent with what we measured.

**The decision rule** (workshop plan, section 7 (internal build note omitted)):

| The interval is... | Say this |
|---|---|
| entirely above zero (for a "higher is better" metric) | "Improvement of X, 95% CI [low, high]." |
| entirely below zero | "Regression of X, 95% CI [low, high]." |
| includes zero | "No significant difference." This is a valid result. |

For "lower is better" metrics, such as invalid-label rate, the harness flips the direction: an interval entirely below zero is an improvement ([harness statistics](../../harness/fsi_ft/stats.py)). The scorecard prints the raw difference, so read its assessment column. The figure at the top shows the same rule "direction-adjusted", as if the sign were flipped so that above zero always means better.

**McNemar test.** For right-or-wrong outcomes, the harness can also run an exact McNemar test. It counts only the items where the two models disagree. It gives a p-value, but not the size of the effect, so always report the paired difference and interval beside it ([harness statistics](../../harness/fsi_ft/stats.py)).

### Three cautions

1. **Width matters.** A narrow interval means a precise estimate. A wide one means you need more items. With n of 12, the fixture's intervals run from 0.25 wide (realistic set) to 0.75 wide (accuracy) and about 1.1 wide (lowest per-class recall) ([fixture scorecard](../../evidence/fixture/scorecard.md)).
2. **Items may not be independent.** The percentile bootstrap assumes each item is independent. Synthetic items built from shared templates are correlated, so the real uncertainty can be larger than the interval shows ([harness statistics](../../harness/fsi_ft/stats.py), [data README](../../data/README.md)).
3. **Many metrics, one decision.** The scorecard shows several metrics, and the intervals are not adjusted for multiple comparisons. Treat secondary metrics as exploratory. Choose the primary metric before you look ([fixture scorecard](../../evidence/fixture/scorecard.md)).

## 5. Why synthetic scores overstate

The workshop uses synthetic data, with labels generated by code ([data README](../../data/README.md)). That keeps customer data out of the room and makes gold labels exact. It also inflates scores, for four reasons:

1. **Shared templates.** Train and test items come from the same generators. The model can learn the template wording rather than the task ([data README](../../data/README.md), [data review log](../../data/REVIEW.md)).
2. **Clean, consistent labels.** Code never disagrees with itself. Human reviewers do. Real gold sets are noisier, so real scores are lower.
3. **Narrow variety.** Real documents have scans, typos, mixed languages, missing pages and unusual layouts. Generators cover only what their authors thought of.
4. **No distribution shift.** Real traffic drifts over time. A frozen synthetic test set does not.

That is why every pack has 20 hand-written **realistic stand-ins**, marked "not human gold", and every scorecard shows the realistic result beside the synthetic one ([data README](../../data/README.md), workshop plan, section 8 (internal build note omitted)). A real MVP replaces these with a 200-item human-written gold set reviewed by subject-matter experts (workshop plan, section 8 (internal build note omitted)).

## 6. How to decide

First, before any run, write down **which trigger you are testing** ([When to fine-tune, section 3](01-when-to-fine-tune.md#3-the-two-triggers)). Trigger 1 asks "is the tuned model better?". Trigger 2 asks "is the tuned model cheaper, at a quality we have agreed is acceptable?". The two need different evidence. Then use this order. Stop at the first "no".

1. **Is the comparison fair?** Same base model, same frozen test set, same prompt, matching hashes (workshop plan, section 7 (internal build note omitted)). If base and tuned were served differently, the scorecard must say "cross-serving", and you report an observed difference, not a training effect ([section 1](#1-the-one-comparison-that-matters)). Every lab reports this before/after comparison, whichever trigger you test.
2. **What does the primary metric's interval say?** Read it with the metric's direction in mind ([harness statistics](../../harness/fsi_ft/stats.py)):
   - **Entirely on the "better" side of zero:** report an improvement, and go on.
   - **Entirely on the "worse" side of zero:** report a **regression**. The tuned model is worse than its own base. Stop, and look at `examples.md` to find out why.
   - **Includes zero:** report "no significant difference". For trigger 1, stop here and consider the cheaper rungs of the ladder in [When to fine-tune](01-when-to-fine-tune.md). For trigger 2, this alone does not show that quality is acceptable; go to step 3.
3. **For trigger 2 only: is quality within the loss you agreed to accept?** Before the run, agree the largest quality loss you will accept against **the solution in use today**, for example "no more than 0.02 lower accuracy". This is called a **non-inferiority margin**; the idea comes from clinical trials ([FDA, non-inferiority clinical trials](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/non-inferiority-clinical-trials)). Score the tuned model and today's solution on the same frozen test set, and compute the paired interval for tuned minus today's solution. The harness's paired bootstrap works for any two systems scored on the same items ([harness statistics](../../harness/fsi_ft/stats.py)). Accept "quality is acceptable" only when the **whole interval** lies above minus the margin. "No significant difference" is not enough: an interval of [-0.50, 0.00] includes zero, yet allows a loss of half the items.
4. **Does the realistic set agree?** If the realistic gain disappears, or the realistic interval crosses your margin, the synthetic result is not yet evidence.
5. **Do the guard metrics hold?** No rise in invalid labels or invented fields, and no suppressed escalation flag. In Lab 3 a flag may never be suppressed (workshop plan, Lab 3 (internal build note omitted)).
6. **Does it pay?** Compare the full cost per accepted record and review minutes with today's process, at your monthly volume. Include training, hosting, tokens and review ([When to fine-tune](01-when-to-fine-tune.md#4-fsi-value-measures)). For trigger 2, this is the step that justifies the change.
7. **Is the decision scoped as a PoC or MVP step?** Workshop numbers are smoke tests. An MVP decision needs 500 to 1,000 items and a success margin agreed in advance (workshop plan, section 7 (internal build note omitted)).

The decision for each workflow step is one of: keep the prompt, add retrieval, tune the extractor, tune the coder, or stop (workshop plan, Lab 3 (internal build note omitted)). Record it in the capstone decision record (workshop plan, Capstone (internal build note omitted)).

**Optional: see the same comparison in the portal.** Learn advises: "Compare your fine-tuned deployments against base models" ([evaluate](https://learn.microsoft.com/azure/foundry/how-to/evaluate-generative-ai-app)). Where practical, run the base and tuned deployments through a Microsoft Foundry evaluation too. In the portal you can select two or more runs and choose **Compare** for a side-by-side view; that view is not saved, so keep the harness scorecard as the record ([view results](https://learn.microsoft.com/azure/foundry/how-to/evaluate-results)).

## 7. Self-check

1. The tuned model scores 0.91 on the synthetic set and 0.62 on the realistic set. The base model scores 0.58 on the realistic set, and the realistic paired interval is [-0.03, 0.11]. What do you report?
2. Why is the training loss curve not evidence that the model got better at the task?
3. Your primary metric improves with an interval of [0.04, 0.12], but invalid-label rate rises from 0.00 to 0.03. What do you do next?

*Answers: (1) "No significant difference on the realistic set", with the synthetic result shown beside it, never alone. (2) Loss measures fit to the training data, not accuracy on unseen test items. (3) Investigate the invalid labels in `examples.md`; a guard metric got worse, so do not approve the step until the cause is fixed or accepted by the risk owner.*

## Sources

- Workshop plan, sections 6 to 8 (internal build note omitted)
- [Harness statistics module (paired bootstrap, McNemar)](../../harness/fsi_ft/stats.py) · [harness evidence module (cross-serving caveat)](../../harness/fsi_ft/evidence.py)
- [Fixture evidence pack (illustrative, no model claim)](../../evidence/fixture/scorecard.md)
- [M2, model lanes](02-training-types-and-where-they-run.md#5-model-lanes) · [M2, MAI facts](02-training-types-and-where-they-run.md#mai-facts-to-teach)
- Build evidence: [V1 check: untuned gpt-oss-20b route](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026) · [Lab 0 evidence](../../evidence/lab00/README.md#comparison-qualification) · [Lab 0 Managed Compute deployment receipt](../../evidence/lab00/managed-base-deployment.json) · [Lab 4 blocker](../../evidence/lab04/blocker.json)
- Statistics: [FDA guidance, Non-Inferiority Clinical Trials (November 2016)](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/non-inferiority-clinical-trials)
- [Data README and known limits](../../data/README.md) and [data review log](../../data/REVIEW.md)
- [Reference repo note on training curves, pinned at 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- Microsoft Learn: [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview) ([supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)) · [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management) · [Foundry Models sold by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss) · [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview) · [Evaluate generative AI apps](https://learn.microsoft.com/azure/foundry/how-to/evaluate-generative-ai-app) · [View evaluation results](https://learn.microsoft.com/azure/foundry/how-to/evaluate-results)
