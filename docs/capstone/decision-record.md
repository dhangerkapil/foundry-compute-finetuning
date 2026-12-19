# Capstone: priced decision record

Fill in one record per team, for one workflow. Allow 75 minutes. Use your team's evidence packs from the labs, not memory. A filled-in record built from the workshop's real evidence is in the [worked example](worked-example.md).

**How to use this template.**

- Copy this file to `decision-record-<team>.md` and fill in every field. Write "not measured" rather than guess.
- Quote each number with a link to the evidence file it came from.
- Claim an improvement only when the 95% confidence interval of the paired difference excludes zero. Otherwise write "no significant difference". That is a valid result ([reading the evidence](../concepts/04-reading-the-evidence.md#4-paired-differences-and-confidence-intervals-in-plain-words)).
- Always put the realistic-set result beside a synthetic-set result. Synthetic scores overstate quality ([reading the evidence](../concepts/04-reading-the-evidence.md#5-why-synthetic-scores-overstate)).
- Workshop numbers are smoke tests. An MVP decision needs 500 to 1,000 items and a margin agreed in advance (plan, section 7 (internal build note omitted)).

## 1. The problem

| Field | Your answer |
|---|---|
| Team and track | |
| Workflow (for example dispute intake) | |
| Business owner | |
| Monthly volume (cases or documents) | |
| Today's process and cost per case | |
| Today's review minutes per case | |
| Today's straight-through rate | |
| What a wrong answer costs (customer harm, regulatory, rework) | |
| Decisions the model must never make | |

## 2. The steps in the workflow

List every step. Mark which ones a model might do. Keep money movement, trade or instruction changes, and claim or credit outcomes with people (plan, Lab 3 guardrails (internal build note omitted)).

| Step | Done today by | Candidate for a model? | Why or why not |
|---|---|---|---|
| Ingest | | | |
| Extract | | | |
| Rules | | Rules stay in code | |
| Code or classify | | | |
| Route to review | | People decide | |

## 3. The baseline ladder

Climb only when a measured gap remains ([M1, the ladder](../concepts/01-when-to-fine-tune.md#2-the-ladder-climb-only-when-a-measured-gap-remains)). Record what you measured at each rung, on the same frozen test set.

| Rung | Model and deployment | Metric | Test set (n) | Realistic set (n) | Evidence link |
|---|---|---|---|---|---|
| 1. Prompt only, base model with no fine-tuning | | | | | |
| 1b. Larger prompted model (comparator only) | | | | | |
| 2. Retrieval or better instructions | | | | | |
| 3. Agent Optimizer (agents only) | | | | | |
| 4. Fine-tuned model | | | | | |

## 4. Tuned results with confidence intervals

One row per tuned step. "Paired difference" is tuned minus base on the same items.

| Step | Metric | Base | Tuned | Paired difference | 95% CI | n | Verdict | Realistic set: base, tuned | Evidence link |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | improvement / no significant difference / worse | | |

Write one sentence on the serving difference, if any. For example: "This compares the model you can run without fine-tuning with the model you run after fine-tuning."

## 5. Cost per accepted record

Use two definitions and keep them apart. **Accepted automatically** means the record went straight through, passed the checks and needed no correction. **Accepted after review** means a person checked it and fixed it if needed. Cost per accepted record usually counts both, and assumes review fixes every reviewed case; say so beside the number. Use your own volumes.

| Item | Base | Tuned | Source |
|---|---|---|---|
| Tokens cost per 1,000 items | | | `cost_latency.md` |
| Hosting per month (tuned hosting fee or GPU-hours) | | | [Lab 5 break-even](../labs/lab05.md) |
| Training cost (one-off, and per retrain) | | | `manifest.json` |
| Accepted automatically (straight-through at your precision bar) | | | |
| Review minutes per case, and their cost | | | |
| **Cost per accepted record** | | | |
| Break-even monthly volume | | | |
| p50 and p95 latency | | | `cost_latency.md` |

## 6. Risks and owners

Use the governance clinic's checklist ([M3](../concepts/03-governance-and-risk.md)).

| Risk | Example | Owner | Mitigation | Due |
|---|---|---|---|---|
| Model risk evidence (conceptual soundness, outcomes, monitoring) | | | | |
| Data handling and residency (training tier, region) | | | | |
| Terms and licences (model licence, use of model outputs as training data) | | | | |
| Safety evaluation of the tuned model | | | | |
| Lifecycle (base model retirement, retraining plan) | | | | |
| Regulatory hooks (for example Reg E, Reg Z, FCA rules) | | | | |
| Escalation flags never suppressed | | | | |

## 7. Decision for each step

Choose one per step: **keep the prompt**, **add retrieval**, **tune the extractor**, **tune the coder**, or **stop**. "Prompting is enough" is a valid result.

| Step | Decision | The evidence that decides it | What would change the decision |
|---|---|---|---|
| | | | |

### The climb behind each decision

For each step you tuned or considered tuning, copy the attempts from your climb's ledger (`ledger.md` and `gates.md`; see [M1, the ledger and the charts](../concepts/m1-hill-climbing-machine.md#6-the-ledger-and-the-charts)). One row per attempt, including the ones that failed. A rung you did not run gets "not run" and the reason. The last column says, in money or effort, why you stopped or why the next rung is worth paying for ([M1, when to train and when to stop](../concepts/m1-hill-climbing-machine.md#7-when-to-train-and-when-to-stop)).

| Step | Rung (R0 to R3) | Decision (promote, reject, hold, stop) | The gate that decided it, with its numbers and evidence link | Cost of the rung | Priced reason to stop or go on |
|---|---|---|---|---|---|
| | | | | | |

## 8. The 12-week MVP plan

Agree the success thresholds before you start. Do not move them after you see results.

| Weeks | Work | Exit check |
|---|---|---|
| 1 to 2 | Data access, labelling guide, 500 to 1,000 real items labelled by subject-matter experts | Label agreement measured |
| 3 to 4 | Baseline ladder on the real frozen test set | Baseline numbers signed off |
| 5 to 7 | Train, deploy on a route the chosen model supports, and score. For the workshop default, tuned gpt-oss-20b, that is Global Standard ([Lab 5](../labs/lab05.md)); check the [deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#deployment-options) for other models before you choose Developer or Managed Compute | Paired CI computed |
| 8 to 9 | Safety evaluation, model-risk review pack, residency and terms sign-off | Sign-offs recorded |
| 10 to 12 | Shadow run beside the current process, with people deciding | Thresholds below met or not |

| Success threshold (agreed in advance) | Value | Measured on |
|---|---|---|
| Minimum paired improvement, lower CI bound | | |
| Maximum invalid-output rate | | |
| Escalation-flag recall | 100% (a flag is never suppressed) | |
| Maximum cost per accepted record | | |
| Maximum p95 latency | | |

## 9. Sign-off

| Role | Name | Date |
|---|---|---|
| Business owner | | |
| Model-risk reviewer | | |
| Data protection | | |

## Sources

- Workshop plan, sections 6 and 7 (internal build note omitted)
- [M1 The hill-climbing machine](../concepts/m1-hill-climbing-machine.md) and [When to fine-tune](../concepts/01-when-to-fine-tune.md)
- [M3 Governance and risk](../concepts/03-governance-and-risk.md)
- [Reading the evidence](../concepts/04-reading-the-evidence.md)
- [Lab 5 Serving choices and the break-even calculator](../labs/lab05.md)
