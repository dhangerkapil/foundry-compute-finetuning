# When to fine-tune, and when not

Level 100. The detailed reading behind [M1, the hill-climbing machine](m1-hill-climbing-machine.md), and the pre-work primer for Module 0. No technical background needed.

**You will be able to:**

1. Explain what fine-tuning is, in one sentence.
2. Place a workflow step on the ladder: prompt, retrieval, Agent Optimizer, fine-tuning.
3. Name the two triggers that justify training.
4. Measure value with three FSI measures: cost per accepted record, review minutes and straight-through rate.
5. Recognise when **not** to fine-tune.

## 1. What fine-tuning is

A **base model** is a model as published, before you train it further. **Fine-tuning** takes that model and trains it a little more on your own examples, so it gets better at one specific task. Learn describes it as "training the model on a smaller, task-specific dataset while adjusting the model's weights slightly" ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)).

You do not train from scratch. Teams typically use "hundreds to thousands of labeled examples instead of retraining on millions of samples" ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)).

In Microsoft Foundry, fine-tuning is one of several ways to adapt a model. Prompt engineering, retrieval (RAG) and fine-tuning "are not mutually exclusive but are complementary methods" ([customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)).

## 2. The ladder: climb only when a measured gap remains

![Decision tree for training and hosting, with the ladder shown as a note](../images/diagrams/01-training-and-hosting-decision-tree.png)

*Figure: the training and hosting decision tree. The note at the top right is the ladder. Module M2 walks through the rest of the tree.*

Start at the bottom rung. Measure. Move up only when the measurement shows a gap, in quality or in cost at your volume, that you cannot close on the current rung (workshop plan, section 4.1 (internal build note omitted)).

| Rung | What you change | Best for | FSI example | Source |
|---|---|---|---|---|
| 1. Prompt engineering | The instructions and a few examples in the prompt | Getting a first working version; stating rules and formats | "Return the dispute fields as JSON. Use UNKNOWN for anything not stated." | [Customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms): prompt engineering "is the starting point" |
| 2. Retrieval (RAG) | What the model can look up at answer time | Private, changing or recent knowledge | Answering "Which fee schedule applies to this account?" from the current policy library | [Customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms): RAG grounds answers in "the organization's knowledge base" |
| 3. Agent Optimizer | An agent's instructions, tool descriptions, skills and model choice, scored against a dataset with evaluators | Agents whose quality depends on many prompt and tool choices | A complaint-triage agent whose instructions and tool descriptions are improved against a test set | [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview): it "automatically improves prompt agents and hosted agents by evaluating their behavior and generating better configurations" |
| 4. Fine-tuning | The model's weights | Consistent formats, closed label sets, tone, long instructions that no longer fit, or a cheaper model for the same quality | A small model that turns a dispute letter into a validated JSON record | [Fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations) |

Two rules apply on every rung:

- **Measure a baseline first.** Learn says: "Start by evaluating the baseline performance of a standard model against their requirements before considering this option" ([customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)). Without a baseline, "it's hard to detect regressions" ([same page](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)). That is why every lab starts with the base model and no fine-tuning (workshop plan, decision D3 (internal build note omitted)).
- **Rungs combine.** A tuned model can still use retrieval. Learn lists "enhancing retrieval-based performance" as a fine-tuning use case ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)).

## 3. The two triggers

Train only when one of these is true, and you can show it with numbers (workshop plan, section 4.1 (internal build note omitted)):

**Trigger 1. The current model does not meet the quality bar.** Prompting and retrieval are done well, and the model still misses the target. Typical signs:

- The output format drifts, so a validator rejects records.
- The model picks labels outside a large closed list.
- The rules and examples you need are "too long or complex to fit into the prompt window" ([customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)).

**Trigger 2. The solution works, but costs too much at scale.** A large model meets the bar, but the token bill or latency is too high at your volume. Learn names two ways fine-tuning can cut cost: "using fewer tokens" and "using a smaller model" ([customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)). Fine-tuned models "require shorter prompts", which also reduces latency ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)).

Fine-tuning also adds costs: "upfront costs for training the model" and "additional hourly costs for hosting the custom model once it's deployed" ([customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)). How each is billed is in the [cost management page](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management). Trigger 2 holds only if the savings beat these costs at your volume.

Trigger 2 also needs a quality test that you agree **before** the run. Decide the largest quality loss you will accept against the model in use today, for example "no more than 0.02 lower accuracy". Accept the cheaper model only when the whole confidence interval for its difference from today's model stays above that limit. A result of "no significant difference" is not enough on its own: a wide interval can include zero and still allow a large loss ([Reading the evidence, section 6](04-reading-the-evidence.md#6-how-to-decide)).

## 4. FSI value measures

Accuracy alone does not tell an operations leader whether to fund an MVP. This workshop prices every result with three measures (workshop plan, section 5, M1 (internal build note omitted), Lab 3 evidence (internal build note omitted)). The formulas below are this workshop's working definitions.

| Measure | Plain definition | Formula | Why it matters |
|---|---|---|---|
| **Cost per accepted record** | What it costs to produce one record that passes validation and review | (model cost + hosting cost + review cost) ÷ number of records accepted | It counts rework. A cheap model that produces many rejects can cost more per accepted record. |
| **Review minutes** | Human time spent checking or fixing model output | records sent to review × average minutes per review | In regulated industries such as financial services, people stay in the loop. Saved review time is usually the largest benefit. |
| **Straight-through rate** | Share of records accepted with no human touch, at a fixed precision | records auto-accepted ÷ all records, with precision held at the agreed level (for example 99%) | It shows how much of the queue the model can clear safely. |

**Fixed precision** means you first agree how often an auto-accepted record may be wrong. Then you count how many records the model can auto-accept while staying within that limit (workshop plan, Lab 1 step 8 and Lab 2 step 3 (internal build note omitted)).

### A worked example with illustrative numbers

These numbers are **made up** to show the arithmetic. They are not prices. Real prices come from your own evidence pack's `cost_latency.md` ([reading the evidence](04-reading-the-evidence.md)).

A card issuer receives 40,000 dispute letters a month. Each must become a structured dispute record.

| | Large prompted model | Small fine-tuned model |
|---|---:|---:|
| Model and hosting cost per month | 6,000 | 2,500 |
| Straight-through rate at 99% precision | 55% | 70% |
| Records sent to review | 18,000 | 12,000 |
| Review minutes (4 minutes each) | 72,000 | 48,000 |
| Review cost at 1.00 per minute | 72,000 | 48,000 |
| **Cost per accepted record** (all 40,000 accepted after review) | (6,000 + 72,000) ÷ 40,000 = **1.95** | (2,500 + 48,000) ÷ 40,000 = **1.26** |

Here the tuned model wins mostly because of review minutes, not tokens. Add the one-off training cost and compare the saving per month, to see how many months it takes to pay back. If the straight-through rates were equal, the decision would rest on model and hosting cost alone.

## 5. When not to fine-tune

Do not fine-tune when:

1. **Prompting already meets the bar at an acceptable cost.** Lab 0 is a negative control. Prompting may already be close, and saying so is a correct result (workshop plan, Lab 0 (internal build note omitted)). If prompting meets the bar but costs too much at your volume, that is trigger 2 ([section 3](#3-the-two-triggers)), not a reason to stop.
2. **The problem is missing or changing knowledge.** Fee schedules, product terms and policies change. Training "doesn't replace retrieval for current information or application-level safety controls" ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)). Retrieval helps "when the public data that the model was trained on might have become outdated" ([customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)).
3. **You lack good examples.** Fine-tuning needs "high-quality, sufficiently large, and representative training data". Poor data leads to "over-fitting, under-fitting, or bias" ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)).
4. **You cannot maintain it.** Fine-tuning "may need to be repeated whenever the data is updated, or when an updated base model is released" ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)). Base models retire on a schedule ([retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)). See [M3](03-governance-and-risk.md#5-lifecycle-and-retraining).
5. **The model would make the decision.** In this workshop no model decides credit, underwriting, pricing, claims, AML or sanctions outcomes (workshop plan, non-goals (internal build note omitted)). Credit scoring and life and health insurance pricing are high-risk uses under the EU AI Act, Annex III points 5(b) and 5(c) ([Regulation (EU) 2024/1689, Official Journal text](https://data.europa.eu/eli/reg/2024/1689/oj)). The labs assist people; they do not decide.
6. **Volume is low.** Training and hourly hosting are fixed costs ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). At low volume they rarely pay back.
7. **Residency rules cannot be met.** The open-weight and MAI models in this workshop train on Global, the US Data Zone or Developer, depending on the model. None of these tiers guarantees that training stays inside the EU or UK ([fine-tuning overview, training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types), [supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). EU and UK teams should confirm their approach before using real data. See [M3](03-governance-and-risk.md#2-data-handling-and-residency).

## 6. Worked FSI examples

Each example names its rung and its trigger. The labs test each claim with a before/after evidence pack.

| Workflow step | Track | Rung that fits | Why | Lab |
|---|---|---|---|---|
| Classify a customer message into one of 77 banking intents | Both | Prompt first; maybe nothing more | Labels are few and well known. Prompting may already be close. This is the negative control. | Lab 0 (internal build note omitted) |
| Turn a dispute letter, settlement message or FNOL into a strict JSON record | A and B | Fine-tune the extractor (trigger 1, often trigger 2) | Format must be exact. UNKNOWN must be used for missing fields. Learn lists "generating outputs in specific formats or schemas" as a good fit ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)). | Lab 1 (internal build note omitted) |
| Code a merchant category (282 IRS MCC labels) or a CFPB product and issue | A and B | Fine-tune the coder (trigger 1 and 2) | Listing every label in every prompt is long and costly. Prompted models drift outside the list as it grows. | Lab 2 (internal build note omitted) |
| Decide whether a dispute is within the Reg E deadline | A | No model: deterministic rules | Deadlines are law, so code computes them ([Reg E, 12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)). | Lab 3A (internal build note omitted) |
| Answer "what does our appetite guideline say about this submission?" | B | Prompt and retrieval | The guideline changes and must stay current. It stays prompted, not tuned. | Lab 3D (internal build note omitted) |
| Write the reply to a complaint in the firm's tone | B | Prompt first; DPO only as a discussion | Tone is a classic fine-tuning case ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)), but the reply stays with people in this workshop. | [M2](02-training-types-and-where-they-run.md#2-training-techniques) |
| Fix bugs in day-count or check-digit code | Both | RFT with a unit-test grader | Correctness is checkable by tests, so a grader can score answers. | Lab 4 (internal build note omitted) |

## Try it

Two short exercises. Neither creates a cloud resource or costs money. Allow 10 minutes.

### 1. Read a real negative-control result

**Do this.** Open the Lab 0 scorecard, [evidence/lab00/run2/scorecard.md](../../evidence/lab00/run2/scorecard.md). Find the row for `accuracy` in the comparison table.

**You should see.** Base accuracy 0.8300, tuned accuracy 0.8367, and a difference of 0.0067 with a 95% interval of [-0.0267, 0.0400]. The verdict reads "no significant difference".

**What just happened.** You read a result where fine-tuning did not clearly help. The interval includes zero, so trigger 1 is not shown. This is the "when not to fine-tune" case from [section 5](#5-when-not-to-fine-tune): prompting is already close.

**If it goes wrong.** If the file does not open, you are on the published site. Open the file in your clone of the workshop repository instead. Read the numbers; do not compute your own.

### 2. Test trigger 2 with the worked example

**Do this.** Use the table in [section 4](#a-worked-example-with-illustrative-numbers). Change the tuned model's straight-through rate from 70% to 55%, so it equals the large model's rate. Recompute records sent to review, review cost and cost per accepted record.

**You should see.** Both models now send 18,000 records to review. The tuned model's cost per accepted record becomes (2,500 + 72,000) ÷ 40,000 = 1.86, against 1.95.

**What just happened.** With equal straight-through rates, the only saving is model and hosting cost. The case for training is now much weaker and depends on volume and the one-off training cost.

**If it goes wrong.** If your numbers differ, check that review minutes use 4 minutes per record and 1.00 per minute. These numbers are illustrative, not prices.

## 7. Self-check

1. A bank's prompted model meets accuracy targets but costs three times the budget at 2 million documents a month. Which trigger applies, and what must the evidence pack show?
2. A team wants to fine-tune so the model "knows" this quarter's fee changes. What rung would you suggest instead, and why?
3. Model A has 80% accuracy and a 40% straight-through rate. Model B has 78% accuracy and a 60% straight-through rate at the same precision. Which measure would you lead with for an operations leader?

*Answers: (1) Trigger 2. Before the run, agree the largest quality loss you accept against today's prompted model. The evidence must show the whole interval for tuned minus today's model above that limit, on the realistic set too, and a lower full cost per accepted record, including training and hosting. The usual before/after comparison with the untuned base is still reported. (2) Retrieval. Knowledge that changes belongs in a source the model looks up, not in its weights. (3) Straight-through rate and the review minutes it saves, priced as cost per accepted record.*

## Sources

- Workshop: plan, sections 1, 4.1, 5 and 6 (internal build note omitted) · [reading the evidence](04-reading-the-evidence.md)
- Microsoft Learn: [Customizing LLMs (classic)](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms) · [Fine-tuning considerations (classic)](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations) · [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview) · [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management) · [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview) · [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- Regulation: [Reg E, 12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/) · [EU AI Act, Regulation (EU) 2024/1689, Official Journal text](https://data.europa.eu/eli/reg/2024/1689/oj) (Annex III) · [unofficial reader, Annex III](https://artificialintelligenceact.eu/annex/3/)
