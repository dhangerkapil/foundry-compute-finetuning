---
sidebar_label: "MAI-3: MAI agent hill-climb"
description: "How to improve an agent on an MAI model one justified step at a time: a tool-using code-repair agent on MAI-Code-1.1-Flash, a baseline with three rollouts, Agent Optimizer, then reinforcement fine-tuning only when the gates allow it, and one sealed check at the end."
---

# MAI-3: MAI agent hill-climb

**Time:** 50 minutes (30 to read, 20 to run the notebook)  
**Estimated cost:** USD 0. The notebook runs offline, with no Azure sign-in. The build's own runs for this page cost an
estimated USD 42 in total, from token counts and hosting hours at list prices, not from billing: calibration USD 3.00,
baseline USD 5.43, Agent Optimizer and rescoring USD 11.01, the two model comparators USD 21.82 and access probes USD
0.32 ([spend log](../../evidence/SPEND.md)). [Time and cost](#time-and-cost) lists what each rung costs.  
**Prerequisites:** the workshop Python environment from [setup](../../setup/README.md). Read
[MAI-2](mai-02-fine-tune-mai-code-with-rft.md) first: this page builds on its task pack, grader and result.  
**What you build:** nothing in Azure. You open a task, call the agent's `run_tests` tool, run one agent episode with a
scripted model, grade it, and read the build's calibration and serving receipts.  
**Evidence you use:** the [MAI-3 serving record](../../evidence/v2/hc6/serving.md) and its
[calibration receipt](../../evidence/v2/hc6/calibration.json).

> **Result: no improvement was promoted, and the baseline stays.** On the 40 development tasks with 3 rollouts each,
> the baseline agent scored a mean repair reward of 0.400. Gate 1 failed (60 percent of attempts failed, above the 25
> to 50 percent band), so the reinforcement fine-tuning (RFT) rung was skipped. Agent Optimizer's one rewritten
> candidate scored 0.425: a paired difference of +0.025 (95% interval -0.050 to +0.100), no significant difference,
> and it failed the improvement and regression gates, so it was rejected. Swapping the model to MAI-Code-2-Flash gave
> 0.490, also no significant difference; MAI-Thinking-1 under the same settings gave 0.117, lower. The sealed check
> was not run, for the reason in the rungs table, so this page makes no held-out claim. All results are on
> synthetic code-repair tasks ([ledger](../../evidence/v2/hc6/ledger/ledger.md),
> [dispositions](../../evidence/v2/hc6/dispositions.md)).

## Overview

A hill-climb improves a system one step at a time and keeps a step only when the evidence says it helped. This page
applies it to an agent: a model that calls tools in a loop until it gives an answer. The journey follows the public
[ShoppingBench MAI agent hill-climb](https://github.com/AliciaFrame/shoppingbench-foundry/tree/a6d2cf7aa5af910944c9f71acb72ba805766aa9a)
(Apache-2.0): measure a baseline, try the cheap levers first, train only when the gates justify it, then verify once on
data nobody tuned on.

The worked example is repository-level code repair on financial-services codebases, the same task family as
[MAI-2](mai-02-fine-tune-mai-code-with-rft.md). The agent reads a ticket and a small codebase, writes its own tests,
runs them with a `run_tests` tool, and returns repaired files. Hidden unit tests grade the answer. The method applies to
any agent whose output you can check automatically.

You will learn:

- what an agent hill-climb is, and why every step needs a gate;
- why an agent is measured with several rollouts per task;
- how the five data splits keep the result honest;
- what each rung costs, and what it can and cannot claim;
- how the build serves an MAI model for agent calls without leaving it running.

## Learn

### What an agent hill-climb is, and why it matters

Teams that put an agent in front of real work need to show two things: that each change made it better, and that the
improvement holds on work it has not seen. A model-risk reviewer in a bank will ask both questions. Many projects
answer them badly: they tune prompts on the test set, train a model because training is available, and report the best
of several runs.

A hill-climb answers them with a ladder of rungs. Each rung is one change, measured on the same tasks as the incumbent,
with a paired comparison. A rung that does not pass its gates is recorded and dropped. Cheap levers come first: the
agent's instructions and settings, then training. The last step runs once on a sealed split that nobody looked at
while choosing.

### Why this needs rollouts, not one answer per task

An agent decides how many tools to call and what to write. Two runs of the same task can differ. One run per task mixes
that run-to-run spread into the comparison. The build therefore runs **3 rollouts per task**, as the workshop's gates
require for agents ([gates](#what-good-looks-like-the-gates)), and compares packages task by task.

### The agent

| Part | What the build uses |
|---|---|
| Model | MAI-Code-1.1-Flash, tuned in MAI-2 (`main2`). The untuned base cannot be deployed for inference ([MAI-1](mai-01-meet-the-mai-models.md)), so the agent's incumbent is "the deployable MAI package nearest the base", never "the base". MAI-2 measured it as no different from the base ([T79 result](../../evidence/lab04/t79/README.md#result-on-the-frozen-test-split)) |
| Tool | `run_tests` ([code](../../labs/mai03/run_tests.py)): runs tests the agent writes, against the files it proposes, in the grader's bounded interpreter. The hidden tests are never run or shown |
| Loop | at most 6 model calls per episode; the last reply without a tool call is the answer ([`agent_loop.rollout`](../../labs/mai03/agent_loop.py)) |
| Calling rules | role `developer`, `reasoning_effort` `low`, `max_completion_tokens` 16,000, `finish_reason` checked, as MAI-2 found necessary for this tuned reasoning model |
| Grader | [`repo_grader`](../../labs/lab04/r2/repo_grader.py) 2.0.0 on the hidden tests. The reward is 0 unless every hidden test passes, then 1 minus an edit penalty of at most 0.05 for changing more lines than needed. An episode passes at 0.5 or more |

The model is one setting. `serving.py --model code2` or `--model thinking1`
([`serving.py`](../../labs/mai03/serving.py)) runs the same prompt, tool, calling rules and grader on another model,
on its own deployment with its own receipts. On 16 December 2026 the catalog listed MAI-Code-2-Flash in East US 2 and
a base deployment answered in the build's subscription, although the response reported a different model name, whose
meaning is UNVERIFIED ([catalog check](../../evidence/v2/hc6/mai-catalog-r1.json),
[access probe](../../evidence/v2/hc6/code2-access-probe.json)); an earlier check had missed it because it filtered on
upper-case "MAI" ([first check](../../evidence/v2/hc6/mai-catalog.json)). MAI-Code-2-Flash and MAI-Thinking-1 are
compared with the baseline on the development split as descriptive comparators
([`comparators.py`](../../labs/mai03/comparators.py), the same paired interval as the gates). Their answers are never
training data, and a comparison is never a gate record. The results are in
[Swapping the model](#swapping-the-model-descriptive-comparators).

### The five splits

| Split | Use | Tasks |
|---|---|---|
| Optimizer | Instruction and setting search only. Two new codebases: FX forward points and value dates, and a tiered fee engine ([manifest](../../data/packs/mai-code-repair-r2/hillclimb/optimizer-manifest.json)) | 20 |
| Train | RFT training: MAI-2's 83 training tasks, then 30 reserve tasks from the new codebases | 113 |
| Validation | Settings and checkpoint choice; the calibration below | 20 |
| Development | Every gate decision: MAI-2's 40 frozen test tasks | 40 |
| Sealed final | One check of the chosen package. New codebases written by a different author and kept outside the repository until that check; only their count and SHA-256 hashes are committed | 24 |

The splits are disjoint by bug site and pinned by SHA-256 in one
[split contract](../../data/packs/mai-code-repair-r2/hillclimb/contract.json), frozen on 16 December 2026 together
with the evaluation policy, before any development measurement. Its overlap check found zero rows shared across
splits; it compares normalised inputs, so it cannot catch a paraphrase. Nothing is tuned on development or sealed
final. This is the same contract as the rest of the workshop's hill-climbs ([hill-climb engine](../HILLCLIMB_API.md)).

### The rungs

| Rung | What it changes | Split | Status |
|---|---|---|---|
| Calibration | Nothing: it checks the settings and previews the failure rate | validation | done: failure rate 0.45 (descriptive) |
| R0 and G1 | Nothing: the incumbent's baseline, 3 rollouts. This record is also gate 1 for RFT | development | done: mean reward 0.400, failure rate 0.60, so gate 1 fails |
| R1 Agent Optimizer | The agent's instructions and tool descriptions. Every candidate is rescored by the build's own unit-test scorer | optimizer to search, development to decide | done: the optimizer's own scores were 0.45 for the baseline and 0.40 for one rewritten-instructions candidate; a second candidate failed screening, so its best was the baseline ([record](../../evidence/v2/hc6/serving.md#r1-agent-optimizer-job)). Rescored on development, the candidate scored 0.425 against 0.400, no significant difference, and failed G2 and G3: rejected |
| R4 RFT | The model: RFT from the MAI base with the `run_tests` tool, Developer tier, only if gate 1 passes | train, validation | skipped for this agent: gate 1 failed. Reconsidered only if R1 promotes a candidate whose gate 1 passes |
| Select | The best package by the gates | development | done: nothing was promoted, so the baseline (R0) stays ([disposition](../../evidence/v2/hc6/dispositions.md#select-r0-stays-the-incumbent)) |
| Final | The chosen package and the baseline, once | sealed final | not run: the engine's sealed check needs a promoted package and a realistic sealed set, and this lane's sealed set is synthetic, so the sealed rows stay unused ([disposition](../../evidence/v2/hc6/dispositions.md)) |

### What good looks like: the gates

| Gate | Rule |
|---|---|
| G1 Headroom | The incumbent's mean is below 0.90 and its upper 95% bound below the quality target. Before RFT it must also fail 25 to 50 percent of tasks, with at least 20 tasks, 3 rollouts and 60 observations. Too few failures leave nothing to learn; too many give no reward signal. A prompt rung such as Agent Optimizer needs only the headroom part |
| G2 Improvement | Two rules, both required, with at least 3 rollouts per task for an agent. First, a paired, task-clustered bootstrap gives a lower 95% bound above the minimum gain. Second, the point gain is above the run-to-run spread: the largest range, across the 3 rollout rounds, of the incumbent's run means, the candidate's run means and their paired gains ([definition](../HILLCLIMB_API.md#acceptance-gates)). Separately, gains under 3 points are labelled "within optimizer noise"; that label is descriptive and never replaces either rule |
| G3 No hidden regressions | No slice (codebase) drops more than 5 points, and at most 3 previously stable tasks are lost |
| G4 Hard gates | No unhandled errors, answer-format validity at least the incumbent's, and Content Safety passes. The escalation-flag rule applies to the workflow labs, not to code repair |
| G5 Cost and latency | Within the use case's service level; the latency ratio is reported |
| G6 Sealed final | Runs once; any later change voids the sealed claim |
| G7 Billable approval | Training jobs and Managed Compute creation need an explicit approval flag |

An improvement is claimed only when the paired interval excludes zero. Otherwise the result is "no significant
difference", and that is reported as plainly as a gain.

### The calibration so far (descriptive)

The build ran the incumbent agent on the 20 validation tasks, 3 rollouts each
([serving record](../../evidence/v2/hc6/serving.md#calibration-descriptive-validation-only)):

| Measure | Value |
|---|---|
| Episodes | 60, no request errors |
| Failure rate (reward below 0.5) | 0.45 (27 of 60), inside the 25 to 50 percent band |
| Tool use | 205 `run_tests` calls, in 59 of 60 episodes; mean 4.25 turns |
| Finish | 49 `stop`, 10 reached the 6-turn limit, 1 `length` |
| Tokens | 2,739,029 prompt, 1,795,677 completion |

This is a preview, not gate 1. Gate 1 runs on development, the split every decision uses. The calibration also ran
before the build kept every answer, so it cannot be replayed; every later run can.

### The baseline and gate 1

The build then ran the same agent on the 40 development tasks, 3 rollouts each, and recorded the result once in the
hill-climb ledger ([serving record](../../evidence/v2/hc6/serving.md#r0-and-g1-development-3-rollouts),
[ledger](../../evidence/v2/hc6/ledger/ledger.md)):

| Measure | Value |
|---|---|
| Episodes | 120, no request errors |
| Mean reward | 0.400, 95% interval 0.275 to 0.533 |
| Failure rate (reward below 0.5) | 0.60 (72 of 120), above the 25 to 50 percent band |
| Outcomes | 48 passed, 55 incorrect, 13 with no files, 3 with unsupported syntax, 1 runtime error |
| Tool use | 367 `run_tests` calls, in 118 of 120 episodes; mean 3.93 turns |

Gate 1 fails on headroom: the agent fails more tasks than the band allows, so RFT would get too little reward signal
from these tasks. Development was harder than validation (0.60 against the 0.45 preview). The build does not
recalibrate or edit the development split to make gate 1 pass, because every decision is made on it; the failed gate
stays in the ledger as measured ([why it was not recalibrated](../../evidence/v2/hc6/dispositions.md#gate-1-and-the-recalibration-step-not-recalibrated-after-r0)).
The Agent Optimizer rung still runs, because it needs only the headroom part of gate 1, which passed.

### The Agent Optimizer candidate on development

Agent Optimizer searched instruction and tool-description rewrites on the optimizer split. By its own LLM-judged task
completion score, its best was the baseline (0.45); one rewritten-instructions candidate scored 0.40, and a second
failed screening ([optimizer record](../../evidence/v2/hc6/serving.md#r1-agent-optimizer-job)). The judge is not the
build's grader, so the build rescored that candidate on development with the hidden unit tests, 3 rollouts per task,
and recorded it once in the ledger
([rescoring and SELECT](../../evidence/v2/hc6/serving.md#r1-candidate-1-on-development-and-select)):

| Measure | Baseline (R0) | Candidate 1 (`r1-1`) |
|---|---|---|
| Mean repair reward | 0.400 | 0.425 |
| Paired difference, 95% interval | | +0.025 (-0.050 to +0.100): no significant difference |
| Failure rate | 0.60 | 0.575 |
| Passed episodes | 48 of 120 | 51 of 120 |
| Gates | G1 fails for RFT | G2 and G3 fail; G1, G4 and G5 pass |
| Decision | baseline | reject |

G2 fails on both of its rules: the interval includes zero, and the gain (0.025) is smaller than the run-to-run spread
(0.125). G3 fails because one codebase slice dropped 0.083, more than the 0.05 limit, and 5 tasks that the baseline
passed in every rollout were lost, more than the limit of 3. A higher average with these regressions is exactly what
the gates exist to stop. Nothing was promoted, so SELECT keeps the baseline
([ledger](../../evidence/v2/hc6/ledger/ledger.md), [gates](../../evidence/v2/hc6/ledger/gates.md)).

### Swapping the model (descriptive comparators)

The build ran the same agent, tool, instructions, calling rules and grader with only the model changed, on the same
40 development tasks with 3 rollouts each
([comparator record](../../evidence/v2/hc6/serving.md#ac10-comparators-the-same-agent-with-only-the-model-changed)).
These comparisons are descriptive: the swap was observed on the same tasks it would be chosen on, and no admissible
sealed check exists to confirm it ([disposition](../../evidence/v2/hc6/dispositions.md#comparators-ac10-descriptive-only)).

| Model | Mean repair reward (95% interval) | Difference from the baseline (95% interval) | Reading |
|---|---|---|---|
| Baseline: tuned MAI-Code-1.1-Flash | 0.400 (0.275 to 0.525) | | |
| MAI-Code-2-Flash, the swap path | 0.490 (0.399 to 0.582) | +0.091 (-0.017 to +0.199) | no significant difference |
| MAI-Thinking-1 | 0.117 (0.058 to 0.183) | -0.283 (-0.408 to -0.167) | lower on development under these settings |

MAI-Code-2-Flash scored higher on average, but the interval includes zero. It also ended 39 of 120 episodes without
an answer, against 13 for the baseline. The build did not record which model name each response reported, and the
earlier access probe's response reported a different model name, so the serving model's identity beyond the
deployment's own settings is UNVERIFIED. MAI-Thinking-1 ran under calling rules chosen for the tuned MAI-Code-1.1-Flash
(6 turns, a 16,000-token completion cap): 61 of its 120 episodes ended without an answer. That is a result for these
settings, not a verdict on the model. The baseline's interval here comes from the comparison's paired bootstrap, so it
differs slightly from the ledger's 0.533.

Microsoft-Decision-1.1 is not compared: it returns typed decisions with probabilities and no generated text
([model guide](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)),
so it cannot write a repair.

### Serving an MAI model for an agent

Three lessons from the build's serving runs ([serving record](../../evidence/v2/hc6/serving.md)):

- **Capacity sets the rate limit.** At capacity 10 the deployment allowed 10 requests and 10,000 tokens per minute, and
  the first agent call was refused with HTTP 429. One agent turn sends about 6,000 prompt tokens with a 16,000-token
  completion cap, so the build deploys at capacity 100. The limits were read from the deployment itself, so check
  your own deployment's limits before you size a run.
- **Every deployment has an owner and a delete-by time.** The run stops admitting calls a margin before that time, a
  call still running at that time is abandoned and never sent later, and a scheduled sweep releases the deployment if
  the runner dies.
- **Every result is bound to its package.** The model, the deployment, the settings, the tool schema and the code
  hashes travel with each episode. A changed package never reuses old episodes, and `replay` regrades the saved answers
  offline with the same grader.

### How it works

```mermaid
flowchart LR
  S["Five splits<br/>pinned by SHA-256"] --> C["Calibration<br/>validation, descriptive"]
  C --> R0["R0 baseline + G1<br/>development, 3 rollouts"]
  R0 --> R1["R1 Agent Optimizer<br/>search on optimizer split"]
  R1 -->|"G2 to G5 on development"| R4["R4 RFT with run_tests<br/>only if G1 passes"]
  R4 -->|"G2 to G5 on development"| SEL["Select<br/>best package by the gates"]
  SEL --> F["Final<br/>sealed split, once (G6)"]
  A["Agent<br/>MAI model + run_tests tool"] -.-> R0
  A -.-> R1
  A -.-> R4
```

### Choices the build made, and what it rejected

- **The tuned `main2` model as the incumbent.** REJECTED: calling it "the base", because it is not. REJECTED: switching
  to another model family, because the lane is about MAI models.
- **`run_tests` runs only the agent's own tests.** REJECTED: letting the tool run the hidden tests, because the agent
  could then fit the grader instead of the specification.
- **Sealed codebases written blind by another author.** REJECTED: generating the sealed split with the same generator
  and author as the optimizer split, because it would share the author's blind spots.
- **Agent Optimizer before RFT.** It is cheap, and its candidates are rescored by the build's own scorer. It cannot
  optimize agents on connected models such as Managed Compute
  ([connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models)). The build's probe
  found that it accepts an agent on a fine-tuned MAI deployment, but a prompt agent cannot run on one: the tuned
  MAI-Code-1.1-Flash deployment refuses the Responses API that prompt agents use, while Chat Completions works
  ([probe](../../evidence/v2/hc6/optimizer-probe.md)). So the rung uses a hosted agent whose own code calls the model
  through Chat Completions. If that agent is not running by the time the baseline is recorded, the rung is recorded
  as skipped with the probe's error. The build's hosted agent
  ([main.py](../../labs/mai03/hosted/main.py)) was running before the baseline was recorded: it speaks the Responses
  protocol to Microsoft Foundry and runs the same agent loop and `run_tests` tool as the scorer
  ([serving evidence](../../evidence/v2/hc6/serving.md#r1-hosted-agent-decision-q139-option-a)).
- **RFT with the tool, Developer tier first.** REJECTED: a second plain RFT on MAI-2's data, which MAI-2 already showed
  gave no significant difference. The fallback is a plain RFT on the larger, more varied train split.
- **MAI-2's frozen test as development.** Its tasks are known but never trained on, so every gate decision can use them.
  The claim that counts is the sealed one, so this build makes no held-out claim: its sealed check did not run (see
  the rungs table).

### Time and cost

| Item | Time | Cost |
|---|---|---|
| One serving lifecycle: smoke test and calibration (60 episodes) | under 1 hour of hosting | about USD 3: hosting USD 0.36 per hour plus tokens ([spend log](../../evidence/SPEND.md)) |
| Baseline on development (120 episodes) | 73 minutes with 3 parallel workers | an estimated USD 5.43 at list prices: 1.44 hours of hosting plus 5.2 million input and 3.2 million output tokens ([spend log](../../evidence/SPEND.md)) |
| One Agent Optimizer candidate | about 10 minutes for the build's 3-query access check; longer for a full split | an estimate band of about USD 0.15 to 3.79 per candidate from the service's estimate call ([check](../../evidence/v2/hc1/agent-optimizer.json)) |
| The build's Agent Optimizer job and one rescoring on development | about 2 hours of search and 68 minutes of rescoring | an estimated USD 11.01: 3.4 hours of hosting, the tuned model's tokens, and the optimization and judge model's tokens at rates the build did not verify ([spend log](../../evidence/SPEND.md)) |
| Two model comparators on development (120 episodes each) | 56 and 133 minutes | an estimated USD 21.82, mostly MAI-Thinking-1's tokens; MAI-Code-2-Flash's rates were not checked ([spend log](../../evidence/SPEND.md)) |
| RFT, Developer tier | hours | USD 40 per training hour ([price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)) |
| This notebook | about 20 minutes | USD 0 |

Prices change. Check the [Microsoft models price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)
and the [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
before you quote a figure.

## Do

Open [`labs/mai03/mai03_agent_hillclimb.ipynb`](../../labs/mai03/mai03_agent_hillclimb.ipynb) in VS Code or Jupyter
with the workshop's `.venv` kernel. Each step below is one section of the notebook. Every step runs offline. Terminal
commands in the "If it goes wrong" parts run from the repository root.

### 0. Set up

**Do this:** run the setup cell.

**You should see:** `ready`, with no sign-in prompt.

**What just happened:** the notebook found the repository and imported the agent loop
([`labs/mai03/agent_loop.py`](../../labs/mai03/agent_loop.py)), the tool
([`labs/mai03/run_tests.py`](../../labs/mai03/run_tests.py)) and the serving module
([`labs/mai03/serving.py`](../../labs/mai03/serving.py)). Nothing calls Azure.

**If it goes wrong:** `ModuleNotFoundError` means the kernel is not the workshop `.venv`. Select it and restart.

### 1. Open one task the agent sees

**Do this:** run the Step 1 cell. It builds the agent's messages for one training task with `agent_loop.agent_messages`.

**You should see:** codebase `mtmx` (payment-message translation), 3 defects of which 2 are not in the ticket, ticket
INC-13848, the message roles `developer` and `user`, and five repository files with their sizes. No hidden tests
appear.

**What just happened:** this is exactly what the model reads. Training tasks are used here, so nothing on the
development or sealed splits is opened.

**If it goes wrong:** `FileNotFoundError` means the task pack is missing. Run `git checkout -- data/packs/mai-code-repair-r2/`.

### 2. Call the `run_tests` tool by hand

**Do this:** run the Step 2 cells. They print the tool's schema (`agent_loop.TOOLS`), then call
`run_tests.run_tests(repo_files, files_text, tests)` with one test written from the specification ("field 71F is
repeatable"), first on the unrepaired files and then on the repaired ones.

**You should see:** the test fail on the unrepaired files (71F comes back as a single value) and pass on the repaired
ones, with `files_changed` listing `mtmx/fields.py` and `mtmx/mapping.py`.

**What just happened:** the tool ran your test in the grader's bounded interpreter. This is the only feedback the agent
gets before it answers.

**If it goes wrong:** an `error` key in the result means the arguments were malformed. The agent sees the same error
reply and can try again.

### 3. Run one agent episode with a scripted model

**Do this:** run the Step 3 cell. A scripted model asks for one `run_tests` call, then answers with the repaired files.
`agent_loop.rollout` runs the loop.

**You should see:** outcome `passed`, reward 1.0, 48 of 48 hidden tests, 2 turns, 1 tool call and finish reason
`stop`, then a short view of the trace.

**What just happened:** the same loop the build runs against the deployed model ran against a script. The trace keeps
every reply and tool result, so a grade can be checked later.

**If it goes wrong:** a `RolloutError` means the scripted reply was malformed. Rerun the cell from the top of the step.

### 4. Grade a wrong answer

**Do this:** run the Step 4 cell. It answers with the unrepaired files.

**You should see:** reward 0.0 and outcome `incorrect`: 29 of 48 hidden tests pass, but a reward needs every hidden
test to pass. Partial passes are diagnostic only.

**What just happened:** the hidden tests caught the unrepaired defects. An episode counts as a failure when its reward
is below the pass threshold, 0.5.

**If it goes wrong:** a reward of 1 means the cell used the repaired files. Rerun Step 1, then Step 4.

### 5. Read the calibration

**Do this:** run the Step 5 cell. It reads [`calibration.json`](../../evidence/v2/hc6/calibration.json).

**You should see:** 60 episodes, a failure rate of 0.45 and 205 tool calls.

**What just happened:** you read a descriptive preview on validation. The formal gate 1 ran on development with 3
rollouts per task, and failed; see [The baseline and gate 1](#the-baseline-and-gate-1).

**If it goes wrong:** a missing file means your checkout is older than the calibration. Pull the latest version.

### 6. Read the splits and their custody

**Do this:** run the Step 6 cell. It reads the frozen
[split contract](../../data/packs/mai-code-repair-r2/hillclimb/contract.json).

**You should see:** contract status `complete`, and optimizer 20, train 113, validation 20, development 40 and
sealed final 24, with zero rows shared across splits.

**What just happened:** you checked that all five splits are pinned. The sealed rows are not in the repository: the
contract keeps only their count and SHA-256, so the one final check can prove which rows it scored.

**If it goes wrong:** a missing `contract.json` means your checkout is older than 16 December 2026; pull the latest
version. A hash mismatch means a split file changed. Never edit split files; restore them with `git checkout`.

### 7. Dry-run the deployment lifecycle

**Do this:** run the Step 7 cell. It builds `serving.Lifecycle` with a fake clock and calls its `check()` and
`before_send()` methods.

**You should see:** for a 17:00 delete-by time, a new attempt admitted at 05:00 and refused at 16:46 (inside the
14-minute margin), and a request leaving after sign-in admitted at 16:48 and refused at 16:50 (its 10-minute timeout
would end after 17:00).

**What just happened:** you saw the rules that keep a deployment from running past its owner's delete-by time. No
client was created.

**If it goes wrong:** a sign-in prompt means a client was created. Stop the cell; this step never needs Azure.

### Clean up

Nothing was created in Azure. Close the notebook.

## Check your understanding

1. Why does the agent run 3 rollouts per task?
2. Why is the calibration on validation not gate 1?
3. What does the sealed split protect against, and why is it written by another author?
4. Why does RFT wait for gate 1?

## Sources

- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview), Microsoft Learn.
- [Optimize a hosted agent (quickstart)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent), Microsoft Learn.
- [Hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents), Microsoft Learn.
- [Connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models), Microsoft Learn.
- [Reinforcement fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning), Microsoft Learn.
- [Microsoft models pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/), Microsoft.
- [ShoppingBench MAI agent hill-climb](https://github.com/AliciaFrame/shoppingbench-foundry/tree/a6d2cf7aa5af910944c9f71acb72ba805766aa9a), Apache-2.0.
- [MAI-1](mai-01-meet-the-mai-models.md) and [MAI-2](mai-02-fine-tune-mai-code-with-rft.md), this workshop.
- Build evidence: [serving record](../../evidence/v2/hc6/serving.md), [calibration](../../evidence/v2/hc6/calibration.json), [catalog check](../../evidence/v2/hc6/mai-catalog.json), [Agent Optimizer access check](../../evidence/v2/hc1/agent-optimizer.json), [spend log](../../evidence/SPEND.md).
- Design: [hill-climb engine](../HILLCLIMB_API.md), [task format](../../labs/lab04/r2/FORMAT.md), [grader](../../labs/lab04/r2/repo_grader.py).
