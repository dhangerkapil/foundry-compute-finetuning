---
sidebar_label: "MC-1: Deploy and call"
description: "What Managed Compute is in Microsoft Foundry, how it differs from serverless deployments, and how to deploy, call, monitor and delete an open-weight model on your own GPU."
---

# MC-1: Deploy and call an open model on Managed Compute

**Offline replay** uses the [workshop Python environment](../../setup/README.md) and the recorded deployment, calls and metrics. Keep `RUN_LIVE = False` to run it without GPU quota or charges. The estimates and prerequisites below apply to a live run.

**Time:** 50 minutes (15 to read, about 35 to run the notebook, most of it waiting for the GPU)  
**Estimated cost:** about USD 1.5 to 3 per run (USD 2.32 and 1.56 in the two build runs): one A100 80 GB GPU at USD 3.95 per GPU-hour from create to delete ([spend log](../../evidence/SPEND.md)).  
**Prerequisites:** a Microsoft Foundry resource in East US 2 (or another region with Managed Compute), at least 1 GPU of Global A100 80 GB Managed Compute quota, the [roles](#roles) below (including Reader on the subscription to read GPU quota), `az login`, and the workshop Python environment from [setup](../../setup/README.md).  
**What you build:** nothing permanent. You create one Managed Compute deployment, call it, read its metrics and delete it.  
**Evidence you produce:** a receipt, the calls and the metrics in the git-ignored `outputs/mc01/` folder, like [the build run's](../../evidence/v2/mc/README.md).

## Overview

Most models in this workshop run on **serverless** deployments: Microsoft runs the GPUs, and you pay per token.
**Managed Compute** is the other way to serve a model in Microsoft Foundry: you rent whole GPUs, Foundry runs an open-weight
model on them for you, and you pay per GPU-hour while the deployment exists
([Learn: Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).
The deployment still sits behind your Foundry resource's endpoint, with the same Microsoft Entra ID sign-in and the same
Chat Completions client code.

You will learn:

- when Managed Compute is the right choice and when serverless is;
- what a Managed Compute deployment is made of: a model, a deployment template, a SKU and GPU quota;
- how to create, call, monitor and delete one, and what each step costs;
- the two differences that change your design: GPU-hour billing and **no built-in content filter**.

**Status, checked on Microsoft Learn on 14 December 2026.** Managed Compute deployments carry no preview label in the
overview or the deployment how-to ([Learn: overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview), [Learn: deploy](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)). Three things around them are preview:
the Azure CLI command group ([CLI reference](https://learn.microsoft.com/cli/azure/cognitiveservices/account/managed-compute-deployment)),
the management SDK this lab uses (`azure-mgmt-cognitiveservices` 15.1.0b1, which pins API version `2026-11-15-preview`), and serving
LoRA adapters on Managed Compute ([MC-2](mc-02-lora-multi-lora.md)).

## Learn

### Serverless or Managed Compute

| | Serverless (Global Standard and others) | Managed Compute |
|---|---|---|
| What you pay for | Tokens | GPU-hours, from create to delete, used or idle |
| Who owns the capacity | A shared pool | Your deployment's own GPUs |
| Models | The Foundry catalog's serverless models | Open-weight models from the `azure-huggingface` registry, and LoRA adapters on them ([MC-2](mc-02-lora-multi-lora.md)) |
| Quota | Tokens per minute | GPUs, per GPU type and scope (Global or Data Zone) |
| Content filter | Built in | **None.** Add Azure AI Content Safety yourself |
| Ready in | Seconds | 13 and 19 minutes in two build runs; allow up to 25 |

A third option is to run the model on your own Kubernetes cluster, for example with the AI toolchain operator (KAITO)
add-on for Azure Kubernetes Service ([Learn: AI toolchain operator](https://learn.microsoft.com/azure/aks/ai-toolchain-operator)).
That gives full control of the serving stack, and with it the work that Managed Compute takes off your hands: Managed
Compute hosts models "without requiring you to provision virtual machines, operate a Kubernetes cluster, build container
images, or own a model-serving runtime" ([Learn: overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

| | Managed Compute | Your own AKS cluster with KAITO |
|---|---|---|
| You operate | The deployment (create, scale, delete) | The cluster, node pools, GPU drivers, upgrades and the serving runtime |
| Endpoint and sign-in | Your Foundry resource's endpoint, Microsoft Entra ID | Your own ingress and authentication |
| Billing | GPU-hours of the deployment | The cluster's VMs, whatever runs on them |
| Choose it when | You want an open-weight model behind Foundry without running infrastructure | You need a runtime, model or network layout that Foundry's templates do not offer |

Choose Managed Compute when you need an open-weight model or your own LoRA adapters that no serverless offer hosts, or
steady traffic that keeps a GPU busy. Choose serverless for bursty or low traffic: an idle Managed Compute deployment
still bills every hour.

### What a deployment is made of

```mermaid
flowchart LR
  NB["Notebook<br/>Entra ID token"] -->|"ARM: quota, create,<br/>get, delete"| ARM["Azure Resource Manager<br/>managedComputeDeployments"]
  ARM --> DEP["Managed Compute deployment<br/>gpt-oss-20b on 1 x A100 80 GB<br/>(vLLM)"]
  REG["azure-huggingface registry<br/>model + deployment template"] -.-> DEP
  NB -->|"POST /openai/v1/chat/completions<br/>model = deployment name"| DEP
  NB -->|"check input and output"| CS["Azure AI Content Safety"]
  DEP -->|"per-minute metrics"| MON["Azure Monitor"]
```

A create request names four things ([Learn: deploy models on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)):

- **Model:** a versioned asset in the `azure-huggingface` registry, here
  `azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10`.
- **Deployment template:** the serving recipe, which fixes the engine, GPU type, GPU count and context length. Here
  `openai--gpt-oss-20b--128k-nvidia-a100` (vLLM, one A100 80 GB, 131,072-token context). The build subscription's
  registry listed 1,614 templates on 14 December 2026.
- **SKU and capacity:** `GlobalManagedCompute` or `DataZoneManagedCompute`, and how many instances.
- **Version upgrade option:** `NoAutoUpgrade` pins the model version so it does not change under you.

### Quota and price

Managed Compute quota is counted in GPUs (`AcceleratorCount`), per GPU type and scope. The build subscription had 8
Global GPUs each of A100 80 GB, H100 80 GB, H200 141 GB and MI300 192 GB, and 0 in Data Zone
([quota and price snapshot](../../evidence/v2/mc/mc01/step1_quota_price.json)).
List prices in East US 2 on 14 December 2026 (Azure Retail Prices API, meter names `Mngd <GPU> Gl` and `Dz`):

| GPU | Global, USD per GPU-hour | Data Zone, USD per GPU-hour |
|---|---|---|
| A100 80 GB | 3.95 | 4.345 |
| H100 80 GB | 7.91 | 8.701 |

You pay from the create request until the delete completes, including provisioning time. The notebook's estimate uses
that whole window, so it is an upper bound; your invoice is the authority.

### Roles

Deployment roles come from [Learn: access control summary](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#access-control-summary).
They are assigned on the Foundry account. Quota is different: Step 1 reads the subscription-scoped Usages API
(`/subscriptions/<id>/providers/Microsoft.CognitiveServices/locations/<region>/managedComputeUsages`), and a role on the
account or its resource group does not reach it ([Learn: access quota and usage information](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information)).
The action it needs is `Microsoft.CognitiveServices/locations/managedComputeUsages/read`
([Learn: managed compute control-plane operations](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#managed-compute-control-plane-operations)).
Cognitive Services Usages Reader does not grant it: that role's only action is `Microsoft.CognitiveServices/locations/usages/read`,
the token-quota Usages API, which is a different operation
([Learn: Cognitive Services Usages Reader](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/ai-machine-learning#cognitive-services-usages-reader)).

| To do this | Role | Scope |
|---|---|---|
| Read GPU quota (Step 1) | Reader (recommended), or a role that grants `locations/managedComputeUsages/read`, such as Cognitive Services User, Foundry User or Cognitive Services Contributor. Not Cognitive Services Usages Reader. | Subscription |
| Create, update or delete a deployment (Steps 3 and 6) | Cognitive Services Contributor, Foundry Owner or Foundry Account Owner | Foundry account |
| Read deployments (Steps 3 and 6 poll them) | Cognitive Services User, Foundry User or Foundry Project Manager, or any of the above | Foundry account |
| Call the deployment with Microsoft Entra ID (Step 4) | Foundry User | Foundry account |
| Call the deployment with an API key | No role for the call itself; reading the key needs read access to the account | Foundry account |

The build did not test a least-privilege set of roles; the scopes above are taken from Learn. Learn's role-to-permission
table recommends Cognitive Services User or Foundry User **on the Foundry account** as a read-only viewer "for deployments
and quota". Because the quota path above sits at subscription scope, whether an account-scope assignment is enough for
Step 1 is UNVERIFIED; Reader on the subscription is the route that is certain to work.

### Calling it

The deployment answers on your Foundry resource's OpenAI-compatible route,
`POST https://<your-resource>.services.ai.azure.com/openai/v1/chat/completions`, with `model` set to the
**deployment name**, using a token for `https://cognitiveservices.azure.com/.default`. The response's echoed `model`
field is the served model's own name, not your deployment name, so do not use it to check which deployment answered.
gpt-oss is a reasoning model: `reasoning_effort` and `max_tokens` decide how many tokens it may spend thinking before it answers.

### Safety is yours

Managed Compute deployments have no built-in content filter. The notebook calls
[Azure AI Content Safety](https://learn.microsoft.com/azure/ai-services/content-safety/overview) on every prompt
(text analysis and Prompt Shields) and every answer. In a real application, put that check in the request path, as the workshop
harness does for every lab.

### Choices the build made, and what it rejected

- **gpt-oss-20b on one A100.** REJECTED: gpt-oss-120b on two H100s, because it costs four times as much per hour and MC-2
  already uses it. REJECTED: a smaller model, because gpt-oss-20b is the open-weight model the other labs compare against.
- **Global Managed Compute.** REJECTED: Data Zone, because the build subscription has 0 Data Zone GPU quota. When
  data residency matters, Data Zone keeps processing inside the geography at about 10 percent more per GPU-hour.
- **SDK (`azure-mgmt-cognitiveservices` 15.1.0b1) for create and delete.** REJECTED: running the Azure CLI from the
  notebook, because the receipt needs the exact request and timestamps. The equivalent CLI command is printed in Step 2.
- **A delete-by guard in a second process.** REJECTED: relying on the notebook alone, because a closed laptop would keep the GPU billing.
- **Deleting by receipt, not by name.** REJECTED: deleting whatever has the name, because a name can be reused by someone else.

## Do

Open [the MC-1 notebook](../../labs/mc01/mc01_deploy_and_call.ipynb) in VS Code or Jupyter
with the workshop's `.venv` kernel from the `labs/mc01` folder.

**Replay offline** Leave `RUN_LIVE = False` in the setup cell. Run every step to check
the recorded quota, inspect the two calls and recalculate the cost from the
[create and delete times](../../evidence/v2/mc/mc01/receipt.json).
The replay is free. It creates no deployment and needs no guard.

**Run live** The instructions below describe a live session. Before starting Jupyter,
set `MC_EXECUTE=1` and `MC_APPROVE_BILLABLE=1` in the terminal. Set `RUN_LIVE = True`
in the first code cell. Keep live mode on through Step 6, including if you restart the
kernel to clean up. The saved cell outputs show the workshop's original live run.

### 1. Check quota and price

**Do this:** run the setup cell and the Step 1 cell.

**You should see:** every quota row, including those with a limit of 0, with its limit, GPUs used and GPUs free (for example
`ManagedCompute.Global.A100_80GB  limit 8  used 0  free 8`), then `quota check: True (8 of 8 GPUs free, 1 needed)` and the Managed
Compute price meters.

**What just happened:** you read GPU quota through Azure Resource Manager and list prices from the public Retail Prices API.
The check compares the free GPUs of the plan's GPU type and scope (Global A100 80 GB) with what the plan needs. A limit of 8 does
not help if other deployments already use 8.

**If it goes wrong:** `AuthorizationFailed` on the quota read means your identity has no read access at subscription scope;
ask for Reader on the subscription (see [Roles](#roles)). Cognitive Services Usages Reader is not enough: it covers token quota, not Managed Compute GPU quota. `quota check: False` means too few free GPUs. With both billable switches set the cell stops before
anything is created. Free GPUs by deleting deployments you own, or request more quota
([Learn: request more quota](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#request-more-quota)).

### 2. Plan the deployment

**Do this:** run the Step 2 cell.

**You should see:** the plan (model, template, one A100, 75-minute lifetime, estimate) and the equivalent command:

```bash
az cognitiveservices account managed-compute-deployment create \
  --name <foundry-account> --resource-group <resource-group> \
  --deployment-name <name> \
  --model "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10" \
  --deployment-template "azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-20b--128k-nvidia-a100/labels/latest" \
  --accelerator-type A100_80GB --sku-name GlobalManagedCompute --sku-capacity 1 \
  --version-upgrade-option NoAutoUpgrade
```

The flags were checked against `az ... managed-compute-deployment create -h` (Azure CLI 2.94.1, preview command group). The build
ran the same request through the SDK, not this command.

**What just happened:** nothing billable yet. The plan is saved as a receipt that the later steps update.

**If it goes wrong:** `resumed an active receipt` means an earlier run in this folder still owns a deployment (for example after
a kernel restart). Run Step 6 to delete it, then Step 2 again for a new plan; Step 3 refuses to create while the receipt is resumed.
If the template is missing in your region, list templates in the Foundry portal's model catalog and pick another gpt-oss-20b template.

### 3. Create and wait

**Do this:** run the first Step 3 cell, start the printed guard command in a second terminal, then run the second cell.

**You should see:** `create accepted`, a wait of about 13 to 25 minutes (13 and 19 in two build runs), then the served properties.

**What just happened:** billing started at the create. The deployment was written to `evidence/RESOURCES.md` with its
delete-by time before the request was sent.

**If it goes wrong:** `QuotaExceeded` means Step 1's limit is too low. `Failed` usually means no GPU was free in the
region; run Step 6 and try again later.

### 4. Call it

**Do this:** run the Step 4 cell.

**You should see:** an answer of 3 people to the staffing question, a JSON object classifying the duplicate hotel charge, latency
and token counts, and four Content Safety results.

**What just happened:** the same client code as any Foundry deployment called an open-weight model on your own GPU, and
you added the content check that Managed Compute does not do for you.

**If it goes wrong:** a 404 just after ready usually clears in a minute. `finish_reason: length` means reasoning used
the token budget; raise `max_tokens`.

### 5. Read the metrics

**Do this:** run the Step 5 cell.

**You should see:** `ModelRequests`, `InputTokens`, `OutputTokens`, `TimeToResponse` and `TokensPerSecond` for this
deployment, filtered by the `ModelDeploymentName` dimension, and `status: 200`. Metrics arrive a few minutes late and fill in
over several minutes; the cell stops at the first read that returns data, so the counts can be lower than Step 4's calls. In the
latest build run the first read, about one minute after the calls, showed 1 request and 0 tokens. Read the metrics again in the
portal a few minutes later to see the full counts.

**What just happened:** Managed Compute deployments report to the same Azure Monitor metrics as other Foundry
deployments ([Learn: monitor Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/monitor-models)).

**If it goes wrong:** if nothing arrives in 12 minutes, record it and go to Step 6; do not keep the GPU running for metrics.

### 6. Delete and count the cost

**Do this:** run the Step 6 cell, even if an earlier step failed. After a kernel restart, run the setup cell, Step 1 and Step 2
first (Step 2 reloads the active receipt), or run `.venv\Scripts\python.exe labs/mc01/mc01.py delete --receipt outputs/mc01/receipt.json`
from the repository root.

**You should see:** `deleted`, `still there? False`, and a cost estimate of about USD 1.5 to 3 (USD 1.56 in the saved build run).

**What just happened:** the cell checked that the live deployment is the one this receipt created (same model, GPU
type and creation time), deleted it, waited for a 404, and marked its row in `evidence/RESOURCES.md` as deleted.

**If it goes wrong:** "not created by this receipt" means the name was reused; check the deployment in the Foundry
portal and delete it there only if it is yours. The guard exits by itself once the receipt says deleted.

## Check your understanding

1. A team calls its model 200 times a day in bursts. Managed Compute or serverless, and why?
2. What four things does a Managed Compute create request name?
3. Your Managed Compute deployment returned harmful text. Which part of your design should have caught it?

## Sources

- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview), Microsoft Learn.
- [Deploy models on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed), Microsoft Learn, including the access control summary.
- [Role-based access control for Microsoft Foundry: access quota and usage information](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information), Microsoft Learn.
- [Role-based access control for Microsoft Foundry: managed compute control-plane operations](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#managed-compute-control-plane-operations), Microsoft Learn.
- [Azure built-in roles for AI + machine learning: Cognitive Services Usages Reader](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/ai-machine-learning#cognitive-services-usages-reader), Microsoft Learn.
- [AI toolchain operator (KAITO) add-on for AKS](https://learn.microsoft.com/azure/aks/ai-toolchain-operator), Microsoft Learn.
- [az cognitiveservices account managed-compute-deployment](https://learn.microsoft.com/cli/azure/cognitiveservices/account/managed-compute-deployment), Azure CLI reference (preview).
- [Monitor Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/monitor-models), Microsoft Learn.
- [Azure AI Content Safety overview](https://learn.microsoft.com/azure/ai-services/content-safety/overview), Microsoft Learn.
- [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices), read 14 December 2026 for East US 2.
- Workshop facts verified in the build subscription: [build evidence](../../evidence/v2/mc/README.md).
