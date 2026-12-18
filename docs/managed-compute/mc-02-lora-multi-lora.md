---
sidebar_label: "MC-2: LoRA and multi-LoRA"
description: "How LoRA adapters are served on Managed Compute in Microsoft Foundry: one GPU deployment of a base model, several fine-tuned adapters on it, each called by name, compared on the same serving and gated."
---

# MC-2: LoRA adapters and multi-LoRA serving

**Offline replay** uses the [workshop Python environment](../../setup/README.md) and the recorded scores and deployment history. Keep `RUN_LIVE = False` to run it without adapters, GPU quota or charges. The estimates and prerequisites below apply to a live run.

**Time:** 60 minutes (15 to read, 35 to 50 to run the notebook, most of it waiting for the GPUs)  
**Estimated cost:** about USD 9 to 13 per run (USD 11.06 and 8.78 in the two build runs): two H100 80 GB GPUs at USD 7.91 per GPU-hour each, from create to delete. The adapters add no separate meter ([spend log](../../evidence/SPEND.md)).  
**Prerequisites:** [MC-1](mc-01-deploy-and-call.md); at least 2 GPUs of Global H100 80 GB Managed Compute quota; one to eight LoRA adapters registered in your Foundry project and trained on `gpt-oss-120b` version 7 (see [Which adapters to use](#which-adapters-to-use)); the workshop Python environment from [setup](../../setup/README.md).  
**What you build:** nothing permanent. One LoRA target, two adapter deployments on it, a same-serving score and gate decisions; then everything is deleted.  
**Evidence you produce:** a lifecycle receipt, `scores.json` and `serving.md` in the git-ignored `outputs/mc02/` folder, like [the build run's](../../evidence/v2/mc/README.md).

> **Preview.** Serving LoRA adapters on Managed Compute is a **preview** feature, as are the adapter deployment overview and the
> `adapter-deployment` Azure CLI commands ([Learn: serve fine-tuned LoRA adapters (preview)](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#serve-fine-tuned-lora-adapters-preview),
> [Learn: adapter deployment overview (preview)](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)).
> Preview features come without a service-level agreement and can change. Managed Compute deployments themselves carry no preview
> label ([MC-1](mc-01-deploy-and-call.md)).

## Overview

Fine-tuning an open-weight model with LoRA does not produce a new copy of the model. It produces an **adapter**: a
small set of weight changes that only works on top of the exact base model it was trained on. Managed Compute serves
adapters the same way: you deploy the base model once on a **LoRA-capable template**, then deploy one or more adapters
**onto** that deployment ([Learn: adapter deployments](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview),
[Learn: deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)).
Each adapter gets its own deployment name. One set of GPUs then answers as several models.

You will learn:

- what a LoRA target and an adapter deployment are, and how they relate;
- why the adapter's base model must match the target exactly, and how to check it before you pay for GPUs;
- how to call the base and each adapter, and compare them fairly on the same serving;
- how the workshop's promotion gates read that comparison;
- the safe order to tear down, and what the whole thing costs.

## Learn

### One target, many adapters

```mermaid
flowchart LR
  NB["Notebook<br/>Entra ID token"] -->|"ARM: create target,<br/>then adapters"| ARM["Azure Resource Manager"]
  ARM --> T["LoRA target<br/>gpt-oss-120b on 2 x H100 80 GB<br/>template ...lora-64k-nvidia-2xh100"]
  W1["Adapter weights<br/>model_381d4bf8-10"] -.-> A1["Adapter deployment<br/>fsi-mc02-rft10-id"]
  W2["Adapter weights<br/>model_381d4bf8-5"] -.-> A2["Adapter deployment<br/>fsi-mc02-rft5-id"]
  A1 -->|"loads on"| T
  A2 -->|"loads on"| T
  NB -->|"model = target name<br/>(base)"| T
  NB -->|"model = adapter name"| A1
  NB -->|"model = adapter name"| A2
```

- The **target** is an ordinary Managed Compute deployment (as in [MC-1](mc-01-deploy-and-call.md)) made with a LoRA
  template, here `openai--gpt-oss-120b--lora-64k-nvidia-2xh100`: vLLM with LoRA enabled, two H100 80 GB GPUs, 64K context.
  Calling the target by its own name serves the plain base model.
- An **adapter deployment** is a separate resource that names the adapter's weights (a model in your project) and the
  target to load on. Clients pick it by its deployment name, on the same `/openai/v1/chat/completions` route.
- Adapters share the target's GPUs and memory. A second adapter costs nothing extra per hour, but all of them share one
  deployment's throughput. The workshop harness allows up to 8 per target.

### The base must match, exactly

An adapter changes specific weights of one base model version. On a different base it loads badly or not at all. The
notebook reads each adapter's registered base model from your project before creating anything, and stops if it is not the
target's pinned base, `azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/versions/7`. That check
costs nothing; finding the mismatch after 25 minutes of provisioning costs about USD 7.

### Which adapters to use

An adapter for this lab must be a LoRA model registered in your Foundry project and trained on
`gpt-oss-120b` version 7. Fine-tuning `gpt-oss-120b` (a preview Managed Training model) registers one
([Learn: fine-tuning supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). Three routes:

- **Your own fine-tuning job** on `gpt-oss-120b`, SFT or RFT. The workshop's [Lab 2 optional preview](../labs/lab02-preview.md)
  walks through an RFT design on this base. Be warned: the service estimated about 15 hours for that run, with a USD 280
  planning allowance, so it is not something to start the morning of a workshop.
- **A facilitator's adapters.** In a led workshop, the facilitator's project can hold registered adapters; run the notebook in that project.
- **The build's adapters**, which exist only in the workshop's own project: `model_381d4bf8-10` and `model_381d4bf8-5`.

[Lab 2](../labs/lab02.md) itself trains `gpt-oss-20b`, so its adapters do **not** fit this lab's target.

Tell the notebook which adapters to use with the `MC02_ADAPTERS` environment variable, set before you start Jupyter, as
`label=registered-model-name` pairs separated by commas (1 to 8, labels distinct). For example, in PowerShell:

```powershell
$env:MC02_ADAPTERS = "sft=my_sft_model,rft=my_rft_model"
```

Each label becomes part of an adapter deployment name, `fsi-mc02-<label>-<id>`, so a label may use only lowercase letters,
digits and hyphens, must start and end with a letter or digit, and can be at most 20 characters; Step 1 rejects any other label
before anything is created. Without the variable, the notebook uses the build's two adapters.

### Comparing adapters fairly: same serving

When you compare a fine-tuned model with its base, any difference in serving (GPU type, engine, settings, load) can
hide or fake a gain. Multi-LoRA serving removes most of it: the base and both adapters run on **the same target**, the same
GPUs, the same prompts and the same settings. The notebook scores all three on 50 development cases from the a-code
task (a seeded sample of its test split), **twice**, and checks every prompt and answer with Azure AI Content Safety,
because Managed Compute has no built-in content filter.

It then runs the workshop's promotion gates for each adapter against the base
([how to read paired evidence](../concepts/04-reading-the-evidence.md); gate code in `harness/fsi_ft/gates.py`):

| Gate | Question | How MC-2 reads it |
|---|---|---|
| G1 | Does the base leave room to improve? | Base accuracy below 90 percent, with its bootstrap interval |
| G2 | Is the gain real? | Paired case bootstrap across both repeats; the interval must clear 0 |
| G3 | Does any slice get worse? | Per subtask (dispute, MCC and so on) on the same cases |
| G4 | Hard rules | Schema validity not lower than the base, no errors, Content Safety passed; escalation flags not applicable to a-code. An answer is schema-valid only when the whole answer is one JSON object that validates against the subtask's schema in `data/schemas/` (an allowed code, no other keys); the scorer's lenient parse does not count |
| G5 | Is it affordable and fast enough? | Cost per accepted answer, and p95 latency against an illustrative 5-second SLA |

**What the build run found, and how to read it.** The build used two partial reinforcement fine-tuning checkpoints
(steps 5 and 10) of a `gpt-oss-120b` pilot that was stopped early. On 50 development cases, two repeats each
([scores](../../evidence/v2/mc/mc02/scores.json)):

| Arm | Accuracy [95% interval] | Paired gain over base [95% interval] | Schema-valid | Decision |
|---|---|---|---|---|
| Base (target name) | 0.71 [0.60, 0.82] | | 100 of 100 | |
| Step 10 adapter | 0.83 [0.73, 0.92] | +0.12 [+0.04, +0.20] | 100 of 100 | `promote` |
| Step 5 adapter | 0.79 [0.68, 0.89] | +0.08 [+0.02, +0.15] | 99 of 100 | `reject` (G4) |

The step 5 adapter cleared G2 but failed G4: once, it wrapped its answer in raw chat-template tokens
(`<|start|>assistant<|channel|>final {"code": ...}<|return|>`), which no schema accepts. One bad answer in 100 is enough,
because G4 does not allow schema validity below the base. The scorer could not parse that answer either, so it scored 0.
The schema check is still the stricter test in general: it also rejects answers the scorer can parse that carry extra
keys, a code that is not allowed, or text around the JSON.

A development-gate `promote` is **not** a release decision. The step 10 adapter is a partial checkpoint, the sample is 50
cases, its lower bound is only a few points above zero (an earlier build run of the same adapters gave +0.11 with a lower
bound of +0.01), and the sealed final evaluation (G6) was not run. Read these numbers as a demonstration of the method,
not a verdict on either adapter. Your own adapters will give different numbers.

### Choices the build made, and what it rejected

- **gpt-oss-120b on two H100s.** REJECTED: gpt-oss-20b, because the workshop's registered LoRA adapters were trained on
  gpt-oss-120b, and an adapter only runs on its own base.
- **Two adapters.** REJECTED: one, because one adapter does not show multi-LoRA serving. REJECTED: eight, because more
  adapters add cost per scoring pass but teach nothing new.
- **50 cases, two repeats.** REJECTED: one repeat, because G2 refuses fewer than two. REJECTED: the full 300-case split,
  because it adds GPU time and these checkpoints make no quality claim.
- **Adapters deleted before the target.** REJECTED: deleting the target first, because the harness refuses to remove a
  target that still carries adapters it did not create (they may be someone else's serving).
- **A delete-by guard in a second process**, as in MC-1. The guard waits 10 minutes past the delete-by time so it never races the notebook.

### Time and cost

Target provisioning took 21 and 27 minutes in two build runs, each adapter about 1.5 to 2.5 minutes, and scoring
300 calls (3 arms, 50 cases, 2 repeats) about 3 minutes. At USD 15.82 an hour for the two GPUs, a full run costs about USD 9 to 13 (USD 11.06 and 8.78 in the two build runs). See the [build evidence](../../evidence/v2/mc/README.md) for the measured times and cost.

## Do

Open [the MC-2 notebook](../../labs/mc02/mc02_lora_multi_lora.ipynb) in VS Code or Jupyter
with the workshop's `.venv` kernel from the `labs/mc02` folder.

**Replay offline** Leave `RUN_LIVE = False` in the setup cell and run every step.
Check the saved deployment names, recompute the [scores and gates](../../evidence/v2/mc/mc02/scores.json)
from [300 recorded calls](../../evidence/v2/mc/mc02/rows.jsonl), then verify that both
adapters were removed before the target. The replay is free. You need no GPU or registered adapters.

**Run live** The instructions below describe a live session. Before starting Jupyter,
set `MC_EXECUTE=1` and `MC_APPROVE_BILLABLE=1` in the terminal and configure your adapters.
Set `RUN_LIVE = True` in the first code cell. Keep live mode on through Step 6,
including if you restart the kernel to clean up. The saved cell outputs show the original live run.

### 1. Plan and check the base

**Do this:** run the setup cell and the Step 1 cell, then start the printed guard command in a second terminal.

**You should see:** the plan (one target, two adapters, an estimate under the USD 25 cap) and `base check: matches plan`.

**What just happened:** you fixed every name and setting before spending anything, and confirmed the adapters fit the target's base.

**If it goes wrong:** `no model named ...` means an `MC02_ADAPTERS` name is not registered in this project, or the variable is
unset and you are not in the build's project; see [Which adapters to use](#which-adapters-to-use). A base mismatch prints the
adapters' real base; change `BASE_MODEL` in `labs/mc02/mc02.py`, or use adapters trained on this base. A malformed
`MC02_ADAPTERS` value stops the cell with a message before anything is created.

### 2. Create the target

**Do this:** run the Step 2 cell.

**You should see:** `target ready` after about 20 to 30 minutes (21 and 27 in two build runs), with `acceleratorsPerInstance: 2` and the resolved template version.

**What just happened:** a LoRA-capable Managed Compute deployment started; both GPUs bill from the create.

**If it goes wrong:** `QuotaExceeded` means fewer than 2 Global H100 GPUs of quota. After 45 minutes without ready, run Step 6.

### 3. Deploy the adapters

**Do this:** run the Step 3 cell.

**You should see:** each adapter ready in a minute or two, then both names in `on target`.

**What just happened:** two adapter deployments now load on the one target, each under its own name.

**If it goes wrong:** an adapter that fails usually has a different base or is not registered in this project.

### 4. Call each one by name

**Do this:** run the Step 4 cell.

**You should see:** three rows (the target name, then each adapter name), each `ok=True` with its latency.

**What just happened:** one GPU deployment answered as three models. The request's `model` value is the record of which
answered; the response's echoed `model` field is not the deployment name.

**If it goes wrong:** a 404 for a new adapter name usually clears within a minute.

### 5. Score on the same serving and run the gates

**Do this:** run the two Step 5 cells.

**You should see:** accuracy, parse rate, schema-valid rate, errors and p95 latency for each arm, then G1 to G5 and a decision for each adapter.

**What just happened:** a fair comparison: same target, cases, prompts, settings and two repeats. The decision is
`promote` only when every gate passes, `reject` when one fails and `hold` when one cannot be measured.

**If it goes wrong:** errors in rows make G4 fail. Re-running this step while the target is up is safe but bills GPU time.

### 6. Tear down

**Do this:** run the Step 6 cell, even if an earlier step failed. After a kernel restart, run the setup cell and then Step 6:
it rebuilds the lifecycle from `plan.json` and `lifecycle.json` in the output folder, and says so if nothing was created.

**You should see:** each adapter confirmed absent, then the target, `status: deleted`, and the cost.

**What just happened:** each delete was checked against the receipt first (same name, weights, target and creation
time), adapters before the target. The rows in `evidence/RESOURCES.md` are marked deleted.

**If it goes wrong:** `manual_cleanup_required` names what to check in the Foundry portal. The guard exits by itself once the receipt says deleted.

## Check your understanding

1. Your adapter was trained on gpt-oss-120b version 6, and the target serves version 7. What happens, and where does the notebook catch it?
2. Why is comparing an adapter with the base on the same target fairer than comparing two separate deployments?
3. Ten teams each have their own adapter on the same base. How many Managed Compute targets do you need, and what is the trade-off?

## Sources

- [Adapter deployments overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview), Microsoft Learn.
- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute), Microsoft Learn.
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview), Microsoft Learn, including the LoRA adapter serving (preview) section.
- [Fine-tuning overview: supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models), Microsoft Learn.
- [az cognitiveservices account adapter-deployment](https://learn.microsoft.com/cli/azure/cognitiveservices/account/adapter-deployment), Azure CLI reference (preview).
- [Azure AI Content Safety overview](https://learn.microsoft.com/azure/ai-services/content-safety/overview), Microsoft Learn.
- [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices), read 14 December 2026 for East US 2.
- Workshop facts verified in the build subscription: the [HC-2 dry run](../../evidence/v2/hc2/README.md) and the [build evidence](../../evidence/v2/mc/README.md).
