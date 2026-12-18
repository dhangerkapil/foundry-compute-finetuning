# M1. The hill-climbing machine

Level 200. Session M1 on Day 1 (45 minutes). No coding needed for the Learn part; the Do part runs offline on your laptop.

**You will be able to:**

1. Describe the improvement loop: evaluate, optimize, fine-tune, then select and verify.
2. Explain why the **package**, not the model, is the unit you compare.
3. Name the four rungs of a climb and the gate that guards each step.
4. Say what each of the five data splits is for, and why the final one is opened once.
5. Read a ledger row and a gate report, and say when a climb should stop.

## Learn

### 1. What a hill climb is, and why it matters

A **hill climb** improves one use case in small, measured steps. Each step proposes one change, such as a better prompt or a fine-tuned adapter. The change is kept only when it beats the current best on the same frozen data, with a paired confidence interval and safety checks. Everything else stays as it was.

This is how you turn "the tuned model looks better" into evidence a reviewer can check. Microsoft Foundry already gives you the parts: evaluations that score a model or agent against a dataset ([evaluate generative AI apps](https://learn.microsoft.com/azure/foundry/how-to/evaluate-generative-ai-app)), Agent Optimizer, which "automatically improves prompt agents and hosted agents by evaluating their behavior and generating better configurations" ([Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)), and fine-tuning with supervised, preference and reinforcement methods ([fine-tuning overview, training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)). The hill-climbing machine puts them in a fixed order with rules for when to move up.

The workshop's approach follows the public [ShoppingBench MAI agent hill-climb](https://github.com/AliciaFrame/shoppingbench-foundry/tree/a6d2cf7aa5af910944c9f71acb72ba805766aa9a) (Apache-2.0): baseline, optimize, justify any training with a measured gap, then select and verify once. Its companion skill in this repository, [`fsi-hillclimb`](../../harness/skills/fsi-hillclimb/README.md), carries that attribution in its NOTICE.

**Why it matters in regulated work.** Anyone who signs off a model asks three questions: what was it compared against, on what data, and who approved the spend. In US banking, model risk guidance has long called for "effective challenge" and ongoing validation of models ([SR 11-7](https://www.federalreserve.gov/boarddocs/srletters/2011/sr1107.htm), now superseded by [SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm)). That guidance is specific to financial services, and the revised version puts generative and agentic AI outside its scope ([revised guidance](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm)). So it does not require these checks for a language model; many firms still use its vocabulary voluntarily, as [M3, governance and risk](03-governance-and-risk.md#what-changed-in-2026) explains. The general principle holds in any industry: a change to a model needs a baseline, a fair comparison and a record. The machine produces all three as a side effect of doing the work.

### 2. How it works

![The hill-climbing machine: five splits feed a ladder of rungs from the untuned base to an RFT adapter; every attempt passes gates and is written to a ledger; the sealed final runs once](../images/diagrams/05-hill-climbing-machine.png)

*Figure: the hill-climbing machine. One serving path, one lever at a time, every attempt gated and logged.*

**The loop.** Each turn of the loop does four things:

1. **Evaluate** the current best (the **incumbent**) on the development split.
2. **Propose** one candidate that changes one lever.
3. **Gate** the candidate against the incumbent on the same cases, with paired intervals.
4. **Record** the attempt, pass or fail, in the ledger. A passing candidate becomes the new incumbent.

**The package is the unit of comparison.** A package is the model and its version, the prompt, the reasoning setting, the fine-tuning method and adapter, the hyperparameters and the grader version. If any of these change between two runs, you are comparing packages, not models. The harness records the full package with every result, following the experiment-record pattern in the [Microsoft Foundry fine-tuning repository](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/experiment_manifest.py) ([harness API](../HILLCLIMB_API.md)).

**One serving path.** A fair comparison serves the base and the tuned model the same way. On Managed Compute you deploy one LoRA-enabled **target** of the base model, then add **adapter deployments** on it. Calling the target's name gives the untuned base; calling an adapter's name gives that tuned model ([Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)). One target holds up to eight adapters, and adapters must be Foundry fine-tuning outputs ([adapter overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)). [MC-2](../managed-compute/mc-02-lora-multi-lora.md) runs exactly this comparison.

### 3. The rungs

| Rung | What changes | Typical tool | Gate to enter |
|---|---|---|---|
| R0 Baseline | Nothing: the untuned base model, called by the target's name | The harness's same-serving scorer | None. It measures headroom (G1) |
| R1 Prompt and configuration search | Instructions, examples, reasoning setting, tool descriptions | The harness's prompt search; [Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview) for prompt and hosted agents | None for the search; G2 to G5 to promote |
| R2 SFT adapter | The model's weights, from labelled examples | A supervised fine-tuning job ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)) | G1 headroom, then G7 billable approval |
| R3 RFT adapter | The model's weights, from a grader's reward | A reinforcement fine-tuning job with a code grader ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)) | G1 with a 25 to 50% failure rate, then G7 |

Agent Optimizer cannot optimize agents whose model is a connected model, which includes Managed Compute deployments ([connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models)). That is why R1 on the Managed Compute lane is the harness's own prompt search, and why the workflow and MAI agents use a model the optimizer supports.

The same ladder runs in three lanes:

| Lane | Where | Labs |
|---|---|---|
| Model lane | Open-weight base on a Managed Compute LoRA target | Labs 0 to 2, [MC-2](../managed-compute/mc-02-lora-multi-lora.md) |
| Workflow agents | Hosted agents that call tuned models as tools | [Lab 3A](../labs/lab03a.md) to [3D](../labs/lab03d.md) |
| MAI agent lane | A hosted agent on an MAI code model | MAI-3 (in preparation on the MAI models tab) |

### 4. Five splits, each with one job

| Split | Used for | Never used for |
|---|---|---|
| Optimizer | Prompt and configuration search | Training or gate decisions |
| Train | Fine-tuning | Any score |
| Validation | Choosing the epoch or checkpoint | Gate decisions |
| Development | Every gate decision | Training or search |
| Sealed final | One evaluation of the chosen package | Anything before the package is chosen |

Each split is seeded, hashed and disjoint from the others. The harness checks the hashes and refuses overlapping inputs before it scores anything ([split contract](../../harness/fsi_ft/splits.py)). The sealed final is opened once: the ledger writes `final_test_started` before the run, and any later change to the package voids the sealed claim. Reusing a test set to pick between many candidates quietly turns it into training data for your decisions; the separate optimizer and development splits prevent that.

### 5. The gates

| Gate | Question | Rule in the workshop |
|---|---|---|
| G1 Headroom | Is there a gap worth training for? | Base mean below 0.90 and its upper bound below the target. For RFT, 25 to 50% of cases fail, over at least 20 cases, 3 rollouts and 60 observations |
| G2 Improvement | Is the gain real? | Three checks, all required: enough repeats (2, or 3 for agents); the paired, case-clustered bootstrap's lower 95% bound above the minimum gain (0 in the workshop); and the gain larger than the run-to-run spread. Gains under 3 points also get the label "within optimizer noise", which is a description, not a fourth check |
| G3 No hidden regressions | Did any group of cases get worse? | No slice drops more than 5 points; at most 3 previously stable cases are lost |
| G4 Hard gates | Did it break a rule that must never break? | Escalation-flag recall never falls; schema validity at least the incumbent's; no unhandled errors; Content Safety passes |
| G5 Cost and latency | Is it affordable and fast enough? | Within the use case's SLA. The latency ratio is reported, not used as a fixed cut-off |
| G6 Sealed final | Does the chosen package hold up on unseen data? | Runs once, after selection |
| G7 Billable approval | Did a person approve the spend? | Training jobs and Managed Compute creation need `--execute --approve-billable`; in a delivery, the facilitator approves |

The exact rules, with their defaults, are in the [harness API](../HILLCLIMB_API.md#acceptance-gates) and [`gates.py`](../../harness/fsi_ft/gates.py). A missing measurement never passes a gate: it gives `hold`, and a measured failure gives `reject`. G4 matters most in regulated work. A model that is 4 points more accurate but suppresses one escalation flag, for example a complaint that should go to a vulnerable-customer team, is rejected.

Managed Compute has no built-in content filter, so the harness calls Azure AI Content Safety itself for G4 ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

### 6. The ledger and the charts

Every attempt, including the ones that fail, writes one row to `ledger.jsonl`: the package, the split hashes, the metrics with intervals, the cost, the latency, each gate's outcome and the decision with its reason. `ledger.md` is the readable copy. Two charts come from the ledger: `hillclimb.png` (quality per attempt, with intervals) and `pareto.png` (quality against cost per accepted item). `gates.md` lists every gate's result and parameters.

Cost comes from GPU-hours and token counts the run measured, never from a billing API. A missing cost is shown as missing, never as zero.

**Example ledgers.** The workshop's round-2 experiments are rebuilt as ledgers for [Track A extraction](../../evidence/v2/hc3/a-extract/ledger.md) and [Track B coding](../../evidence/v2/hc3/b-code/ledger.md). They show the reporting. They do not show a V2 gate pass, because those older runs had no repeats and no complete five-split contract.

### 7. When to train, and when to stop

Train only when a measured gap remains after the cheaper rungs, in quality or in cost at your volume. [When to fine-tune](01-when-to-fine-tune.md) covers the triggers and the cases where fine-tuning is the wrong tool.

Stop climbing when:

- G1 shows no headroom: the base is already good enough on development;
- a candidate fails a gate: the incumbent stays. For G2 that means too few repeats, a lower bound at or below the minimum gain, or a gain no larger than the spread between runs. A small gain labelled "within optimizer noise" that passes all three checks is still promoted; treat the label as a prompt to ask whether the gain is worth the change;
- the next rung costs more than the value it could add. Value is measured in the business's own units, such as cost per accepted record, review minutes saved and straight-through rate ([M1 reading: value measures](01-when-to-fine-tune.md)).

A climb that stops at R0 or R1 is a good result when the evidence says so. It saves the training spend.

### 8. What this workshop's own climbs show

Read these before quoting any gain. The hill-climb board on the workshop home page shows every rung's status with its evidence.

- **Same-serving before and after works.** [MC-2](../managed-compute/mc-02-lora-multi-lora.md) scores a gpt-oss-120b base and two adapters on one target. One adapter passed the development gates and one failed G4 on a single malformed answer. The sealed final was not run, so neither is a release decision.
- **R1 prompt search found nothing to promote** for banking intents and Track B coding: both best challengers were rejected on development with no significant difference, and the original prompts stayed ([slot outcomes](../../evidence/v2/hc4/slot-outcomes.md)).
- **The model-lane training rungs were time-boxed.** The build planned seven gpt-oss-120b adapters (R2 and R3 for Labs 0 to 2). All seven were recorded as not completed, with no adapter trained and no gain claimed. Two extraction slots stopped at G1 because the base left no headroom ([slot outcomes](../../evidence/v2/hc4/slot-outcomes.md)).

These are honest outcomes of the method, not failures to hide. A model-risk reviewer trusts a ledger more when it shows the attempts that did not work.

### 9. Design choices and rejected alternatives

- **One lever per step.** REJECTED: changing the prompt and the model together. A gain could come from either, and you would not know which to keep.
- **Paired, case-clustered intervals.** REJECTED: treating repeated rollouts of one case as independent cases. That narrows the interval without new evidence.
- **Same serving for base and tuned.** REJECTED: comparing a serverless tuned model with a base on different hardware as the headline. The serving difference can hide or fake a gain. Where the workshop has to do that (the gpt-oss-20b lane), each page says so.
- **A fixed minimum gain of 0 in the workshop.** In an MVP, set it per use case from the business case.

### 10. Time and cost

Reading this page takes about 20 minutes. The Do steps below run offline in about 15 minutes and cost nothing. A live climb's cost is mostly GPU time for the target (a 2×H100 target was USD 15.82 an hour at list price in East US 2 in December 2026, [MC-3](../managed-compute/mc-03-operations-economics.md)) and the training jobs; [M2](m2-customization-stack.md) has the sizing worksheet.

## Do

All steps run from the repository root in the workshop Python environment ([setup](../../setup/README.md)). None of them calls Azure.

### Step 1. Verify the available splits

**Do this** Run [`rehearsal_contract`](../../harness/fsi_ft/workshop_splits.py) from the full workshop folder.

```powershell
python -m fsi_ft.workshop_splits --output outputs/workshop-contract.json
```

**You should see** The public copy reports `passed` for four inputs and lists `sealed_final` under `missing_splits`. The saved contract is marked `incomplete`. A source checkout with all five inputs reports five counts.

**What just happened** The [verifier](../../harness/fsi_ft/splits.py) checked the hashes and looked for repeated inputs across the available splits. The public copy includes a [hash list](../../data/packs/SEALED-V3.sha256) for the sealed final. Without those rows you can practise on development data, but you cannot check overlap with the final set or pass G6.

**If it goes wrong** For `ModuleNotFoundError`, repeat [setup](../../setup/README.md). For a hash mismatch, preserve the evidence and restore a fresh copy with all supplement volumes. Never regenerate a frozen split.

### Step 2. Rebuild the example ledgers and charts

**Do this** Run [`rebuild`](../../scripts/rebuild_history.py) with a new output folder.

```powershell
python -m scripts.rebuild_history --output outputs/hillclimb-history
```

**You should see** The folders `outputs/hillclimb-history/a-extract` and `b-code` each contain seven attempts in `ledger.jsonl` and `ledger.md`, two charts (`hillclimb.png` and `pareto.png`) and `gates.md`.

**What just happened** The runner verified the saved round-2 measurements and passed them to the [report builder](../../harness/fsi_ft/hillclimb_reports.py). For compressed inputs it checked the gzip file and the decoded JSON. It made no model calls.

**If it goes wrong** If the folder exists, choose a new name under `outputs`. If a file is missing, check that you restored the full workshop. Compare your work with the [saved Track B ledger](../../evidence/v2/hc3/b-code/ledger.md).

### Step 3. Read one ledger row and its gate report

**Do this:** open `outputs/hillclimb-history/b-code/ledger.md` and `gates.md`. Pick one attempt.

**You should see:** in `ledger.md`, one row per attempt (the round-1 reference and six round-2 recipes) with the package as JSON: grader version, hyperparameters, inference options and job ID. In `gates.md`, every gate is `not evaluated` and every decision is `historical_only`, with a note that the untuned model ran on Managed Compute and the tuned models ran serverless.

**What just happened:** you read the record a reviewer would read. These older runs had no repeats and no five-split contract, so the engine refuses to pass or fail them: it shows the measurements and says why they cannot decide anything. A live climb fills the same columns with `pass`, `fail`, `hold` or `reject`.

**If it goes wrong:** if a gate shows `pass` in this historical report, stop and report it; a missing check must never read as a pass.

### Step 4. Trace a stopped rung to its evidence

**Do this:** open the [slot outcomes](../../evidence/v2/hc4/slot-outcomes.md), then run:

```powershell
python -m json.tool evidence/v2/hc4/slots/slot-2/disposition.json
```

**You should see:** `"decision": "Stopped: base score is at least 90%; no adapter"`, `"adapter_created": false`, G1 with `"status": "fail"` and a confidence interval of about 0.898 to 0.918, and the later gates `not_evaluated`.

**What just happened:** you saw the machine refuse to spend on training because the base was already good enough on development. That is G1 doing its job.

**If it goes wrong:** if the file is missing, your clone is older than the evidence; pull the latest `main`.

### Step 5 (optional). Plan a climb with the companion skill

**Do this:** follow the [`fsi-hillclimb` skill README](../../harness/skills/fsi-hillclimb/README.md) to install the skill for a coding agent, then ask it to plan a climb for one use case.

**You should see:** a plan that starts at R0, names the splits and gates, and stops for your approval before any billable step.

**What just happened:** the skill walked the same harness engine one rung at a time. It can start only training, and only after G1 and G7.

**If it goes wrong:** if the agent does not load the skill, check that it was copied to the folder your agent reads (the README names it).

## Check your understanding

1. Your tuned model scores 4 points higher than the base, but the base ran serverless and the tuned model on a Managed Compute adapter. What is wrong with quoting the 4 points, and how does one serving path fix it?
2. A candidate's paired lower bound is +0.01 and its gain is larger than the run spread, but the gain is 2 points and labelled "within optimizer noise". Does G2 pass? What would you still ask before keeping it?
3. The base model scores 0.91 on development. Which gate stops the climb before any training, and why is that a good result?

<details>
<summary>Answers</summary>

1. The serving difference can hide or fake a gain, so you are comparing packages, not models. Calling the untuned target and each adapter on the same LoRA target removes that difference ([section 2](#2-how-it-works)).
2. Yes, if it also has enough repeats: the label is descriptive and does not veto promotion. Ask whether a 2-point gain is worth the change in cost and risk ([section 5](#5-the-gates)).
3. G1 headroom: the base is already at or above 0.90, so there is no gap worth paying to train for. Stopping saves the training spend ([section 7](#7-when-to-train-and-when-to-stop)).

</details>

## Sources

- [Evaluate generative AI apps](https://learn.microsoft.com/azure/foundry/how-to/evaluate-generative-ai-app), Microsoft Learn.
- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview), Microsoft Learn.
- [Connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models), Microsoft Learn.
- [Fine-tuning overview, training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types), Microsoft Learn.
- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute), Microsoft Learn.
- [Adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview), Microsoft Learn.
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview), Microsoft Learn.
- [Experiment manifest](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/experiment_manifest.py), microsoft-foundry/fine-tuning at commit 295bda3 (MIT).
- [ShoppingBench MAI agent hill-climb](https://github.com/AliciaFrame/shoppingbench-foundry/tree/a6d2cf7aa5af910944c9f71acb72ba805766aa9a), commit a6d2cf7 (Apache-2.0).
- [SR 11-7, Guidance on Model Risk Management](https://www.federalreserve.gov/boarddocs/srletters/2011/sr1107.htm), [SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm) and the [revised supervisory guidance on model risk management](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm), Board of Governors of the Federal Reserve System.
- Workshop evidence: [hill-climb harness API](../HILLCLIMB_API.md), [round-2 ledgers](../../evidence/v2/hc3/b-code/ledger.md), [model-lane slot outcomes](../../evidence/v2/hc4/slot-outcomes.md), [MC-2 scores](../../evidence/v2/mc/mc02/scores.json).
