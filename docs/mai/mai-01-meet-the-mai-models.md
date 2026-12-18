---
sidebar_label: "MAI-1: Meet the MAI models"
description: "What each MAI model in Microsoft Foundry does, what it costs, which one you can fine-tune, and how to call each one live in a short notebook."
---

# MAI-1: Meet the MAI models

**Offline replay** uses the [workshop Python environment](../../setup/README.md) and the recorded catalog and calls. Keep `RUN_LIVE = False` to run it without an Azure account or charges. The estimates and prerequisites below apply to a live run.

**Time:** 30 minutes (15 to read, 15 to run the notebook)  
**Estimated cost:** about USD 0.01 per run. The build runs cost about USD 0.003 to 0.010, mostly MAI-Thinking-1 reasoning tokens ([spend log](../../evidence/SPEND.md)).  
**Prerequisites:** a Microsoft Foundry resource in East US 2 (or another region that lists the models), `az login`, and the workshop Python environment from [setup](../../setup/README.md).  
**What you build:** nothing permanent. You deploy three serverless models, call each once, record two refusals and delete everything.  
**Evidence you produce:** a catalog, quota and run record in the git-ignored `outputs/mai01/` folder, like [the build run's](../../evidence/v2/mai/README.md). Your run never overwrites the committed build evidence.

## Overview

MAI is the family of models that Microsoft AI builds. Microsoft Foundry lists them among the Foundry Models sold directly
by Azure ([Learn](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)). They sit next to the
Azure OpenAI and open-weight models you use in the other labs, and they are reached in slightly different ways.
This page explains the family first (Learn), then walks you through a notebook that calls each model live (Do).

You will learn:

- which MAI models your region offers today, at what lifecycle stage, and what each one is for;
- which MAI model you can **fine-tune** (one: MAI-Code-1.1-Flash, with reinforcement fine-tuning only) and why you
  cannot simply deploy its base model;
- how each model is called: a chat route, a typed decision route and a realtime audio route;
- what each costs, and which doors are closed in East US 2.

## Learn

### The family in East US 2, 14 December 2026

The build team read the catalog and the Retail Prices API on 14 December 2026
([catalog.json](../../evidence/v2/mai/catalog.json), [retail-prices.json](../../evidence/v2/mai/retail-prices.json)).
Your region and subscription may differ: Step 1 of the notebook prints your own list.

| Model | What it does | Lifecycle (catalog) | How you deploy it | List price (East US 2, Global) | Inference retires |
|---|---|---|---|---|---|
| **MAI-Thinking-1** (2026-06-01) | Reasoning chat model | Preview | Global Standard only; no provisioned throughput ([Learn](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking)). **Access gate:** default quota is 0; request access at [aka.ms/mai-thinking-1-access](https://aka.ms/mai-thinking-1-access) | USD 2.00 input, 0.20 cached input, 8.00 output per million tokens | 2 Mar 2027 |
| **Microsoft-Decision-1.1** (1) | Typed decisions (yes/no, choice, score) with a probability per answer, no generated text ([Learn](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)) | Generally available | Global Standard or Data Zone Standard | USD 0.042 per million tokens Global (0.046 Data Zone) | no date set (catalog shows 2099) |
| Microsoft-Decision-1 (1) | The previous Decision version | Deprecating | Global Standard or Data Zone Standard | USD 0.042 per million tokens | 4 Feb 2027 |
| **MAI-Transcribe-2-Streaming** (2026-08-06) | Realtime speech to text over a WebSocket ([Learn](https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe-2-streaming-realtime)) | Preview | Global Standard | USD 0.54 per audio hour (retail meters `MAI-Transcribe-2 AzSp Audio` and `ADM Audio`; announced as an introductory rate in the [Foundry blog](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-october-2026/)) | 31 Mar 2027 |
| **MAI-Code-1.1-Flash** (2026-09-15) | Code model; the one MAI model you can fine-tune here | Preview | **Fine-tuning SKUs only** (Global Standard and Developer). The base model cannot be deployed for inference | RFT USD 80 per hour Global, 40 per hour Developer; tuned hosting USD 0.36 per hour; tuned tokens USD 0.20 in, 1.20 out per million | inference 9 Feb 2027, fine-tuning 9 Dec 2027 |

Two related models are **not** in this catalog:

- **MAI-Transcribe-2** (batch, file in, text out) does not need a Foundry deployment. It runs through the Azure Speech
  fast transcription API with `enhancedMode`, in a fixed list of Speech regions that does not include East US 2
  ([Learn](https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe)). The notebook tries it anyway
  so you can see the refusal.
- **MAI-Code-2-Flash** was announced with limited access ([Microsoft AI](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/)).
  Its price meters already exist in the Retail Prices API (including RFT at USD 80 per hour Global and tuned hosting at
  USD 1.60 per hour), but it is not in the catalog of either build subscription, so you cannot deploy or tune it yet.

GitHub Copilot is retiring MAI-Code-1.1-Flash on 18 December 2026
([GitHub changelog](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)).
That change is in GitHub Copilot's model picker. The Foundry catalog dates in the table above are separate and later.

### What you can tune, and why the base model is closed

Fine-tuning in this workshop covers several model lanes ([Training types](../concepts/02-training-types-and-where-they-run.md)).
In the MAI family only **MAI-Code-1.1-Flash** is tunable, and only with **reinforcement fine-tuning (RFT)**: you give
it tasks and a grader, and training rewards answers the grader accepts. Its quota rows are named `...-finetune`, and an
ordinary deployment of the base model is refused with `SpecialFeatureOrQuotaIdRequired`. You serve the model you tune,
on serverless Global Standard, as [Lab 4](../labs/lab04.md) does. That is also why Lab 4 has no deployed base score to
compare against.

### Access gates

Four gates decide what a subscription can run. Step 1 of the notebook shows where yours stands.

- **MAI-Thinking-1:** the default quota tier is Low, at 0 tokens and 0 requests per minute; the Medium and High tiers give
  100,000 and 250,000 tokens per minute ([Learn](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking#api-quotas-and-limits)). A subscription whose quota row is 0 (or
  missing) requests access through the form at [aka.ms/mai-thinking-1-access](https://aka.ms/mai-thinking-1-access). The build subscription already had a limit of 500, so the
  build made no request.
- **MAI-Code-1.1-Flash:** fine-tuning SKUs only; the base deployment is refused (next section).
- **MAI-Code-2-Flash:** limited access, and not in the catalog of either build subscription.
- **MAI-Transcribe-2 (file route):** runs only in its listed Speech regions, which exclude East US 2.

MAI-Thinking-1, Microsoft-Decision-1.1 and the Transcribe models are use-as-is: you shape them with prompts, questions
and options, not with training.

### How each model is called

```mermaid
flowchart LR
  NB["Notebook<br/>Entra ID token"] -->|"ARM: catalog, quota,<br/>deploy, delete"| ARM["Azure Resource Manager"]
  NB -->|"POST /mai/v1/chat/completions"| TH["MAI-Thinking-1<br/>deployment"]
  NB -->|"POST /providers/microsoft/v1/systemone"| DE["Microsoft-Decision-1.1<br/>deployment"]
  NB -->|"WebSocket /mai/v1/realtime<br/>?intent=transcription"| TR["MAI-Transcribe-2-Streaming<br/>deployment"]
  NB -.->|"Speech fast transcription<br/>enhancedMode (refused in East US 2)"| SP["MAI-Transcribe-2<br/>no deployment"]
  NB -.->|"deploy base model<br/>(refused)"| MC["MAI-Code-1.1-Flash<br/>fine-tuning only"]
```

Every call uses a Microsoft Entra ID token, with a different audience for each kind of call. Model calls (chat,
Decision and transcription) use a token for `https://cognitiveservices.azure.com/.default`. Catalog, quota,
deployment and delete calls go to Azure Resource Manager and use a token for `https://management.azure.com/.default`
([Learn: Resource Manager authentication](https://learn.microsoft.com/rest/api/azure/#create-the-request)). The notebook stores no
keys. The resource root is `https://<your-resource>.services.ai.azure.com`, and in each request `model` is your
deployment name. Note the routes: MAI chat is `/mai/v1`, not `/openai/v1`.

### Choices the build made, and what it rejected

- **Serverless Global Standard for every deployment.** REJECTED: provisioned throughput, because MAI-Thinking-1 does
  not support it and a 15-minute exercise would pay for idle capacity. REJECTED: Data Zone Standard for
  Microsoft-Decision-1.1, because Global is cheaper and the exercise sends no sensitive data.
- **Deploy, call once, delete in the same run.** REJECTED: sharing long-lived deployments between learners, because
  quota is per subscription (MAI-Transcribe-2-Streaming has a limit of 10) and stale deployments are easy to forget.
- **Record refusals as results.** REJECTED: hiding the MAI-Code base and MAI-Transcribe-2 cells, because knowing which
  doors are closed is part of choosing a model.
- **A synthetic audio clip.** REJECTED: a recorded voice, because the clip is committed to the repository and must carry
  no personal data.

### Time and cost

The build run took under a minute of service time and about 3 minutes end to end; the reasoning call is the slowest
(23 to 44 seconds across the build runs). Each run cost about USD 0.003 to 0.010: a few hundred to about a thousand MAI-Thinking-1 output tokens, one Decision call and 10.6
seconds of streaming audio ([spend log](../../evidence/SPEND.md)). A base-model Global Standard deployment bills per
token, so an idle one costs nothing ([Learn: deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)). A fine-tuned deployment is different: it bills
hosting by the hour, as the MAI-Code-1.1-Flash row shows.

## Do

Open [the MAI-1 notebook](../../labs/mai01/mai01_meet_the_mai_models.ipynb) in VS Code or
Jupyter with the workshop's `.venv` kernel from the `labs/mai01` folder.

**Replay offline** Leave `RUN_LIVE = False` in the setup cell and run the notebook in order.
Each step reads the [saved run](../../evidence/v2/mai/mai01-run-12141613-853ce9.json).
Check the refused request as well as the successes. At the end, match all four attempts to the
cleanup record. The replay costs nothing and shows the original region and quota.

**Run live** The instructions below describe a live session. After setup and sign-in, change
`RUN_LIVE` to `True` in the first code cell. This can incur charges. Keep the same setting
through cleanup. The outputs already saved in the notebook came from the workshop's original run.

### 1. List the catalog, lifecycle and quota

**Do this:** run the setup cell and the Step 1 cell.

**You should see:** five model versions with their lifecycle and retirement dates, then quota rows, then one line about
MAI-Thinking-1 access. In the build run, MAI-Thinking-1 had a limit of 500 (`no request needed`) and
MAI-Transcribe-2-Streaming a limit of 10. A subscription can also keep a quota row for a model the region's catalog no
longer lists: the build subscription shows `AIServices.GlobalStandard.MAI-DS-R1`, but MAI-DS-R1 is not in the catalog
list ([catalog evidence](../../evidence/v2/mai/catalog.json)), so it cannot be deployed here. Why the row remains is
UNVERIFIED.

**What just happened:** the notebook read your region's model catalog and your subscription's quota through Azure
Resource Manager and saved both to `outputs/mai01/`.

**If it goes wrong:** `AuthorizationFailed` means your sign-in lacks Reader on the subscription. An empty list means
your resource's region has no MAI models. The notebook reads the region from the Foundry resource itself, so
changing `AZURE_LOCATION` alone does not help: point `FOUNDRY_ACCOUNT_NAME` and `AZURE_RESOURCE_GROUP` at a Foundry
resource in East US 2. If the MAI-Thinking-1 line says the quota is 0,
submit the access form at [aka.ms/mai-thinking-1-access](https://aka.ms/mai-thinking-1-access), wait for the grant and rerun Step 1 before Step 2.

### 2. Ask MAI-Thinking-1 one question

**Do this:** run the two Step 2 cells.

**You should see:** `status: Succeeded`, then an answer of 5 working days with token usage. Most output tokens are
reasoning tokens (876 of 901 in the build run; 357 of 378, 1,061 of 1,072 and 199 of 223 in earlier runs, so the count varies from run to run).

**What just happened:** you created a serverless deployment and called the MAI chat route. You pay for reasoning
tokens as output tokens, so a short answer can still cost hundreds or over a thousand output tokens.

**If it goes wrong:** `InsufficientQuota`, or a refusal that mentions quota, means MAI-Thinking-1 has no quota in your
subscription. Request access at [aka.ms/mai-thinking-1-access](https://aka.ms/mai-thinking-1-access), then rerun Steps 1 and 2 once it is granted. A `404` right
after deployment means it is still provisioning: wait 30 seconds and rerun both cells. Rerunning the deploy cell is
safe: for a deployment this notebook created, it waits for it again (`"rerun": true`) instead of creating a second one.

### 3. Try the base MAI-Code-1.1-Flash

**Do this:** run the Step 3 cell.

**You should see:** `status: refused`, HTTP 400, `SpecialFeatureOrQuotaIdRequired`.

**What just happened:** the base model is offered for fine-tuning only. To use MAI-Code-1.1-Flash, tune it with RFT
and deploy the tuned model, as in [Lab 4](../labs/lab04.md).

**If it goes wrong:** if your deployment succeeds, your subscription has wider access than the build subscription.
Step 6 deletes it.

### 4. Route a customer message with Microsoft-Decision-1.1

**Do this:** run the two Step 4 cells. The example is from financial services: route a card customer's message to
disputes, fraud, fees or access. The same pattern routes any support queue.

**You should see:** `choice: disputes` with a probability for each option (0.975 for disputes and 0.024 for fraud in
the build run).

**What just happened:** the model scored each option you described instead of writing text. Your application can act
automatically above a threshold you validate on labelled examples, and send low-confidence cases to a person
([Learn](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)).

**If it goes wrong:** a refused deploy prints the service's error code; check the Microsoft-Decision-1.1 quota row from
Step 1. A `404` on the call means the route or deployment name is wrong: the path is
`/providers/microsoft/v1/systemone`, not `/openai/v1`, and `model` is your deployment name. Extra latency is expected
outside the model's preferred regions: East US 2 is not one, so requests are routed to a preferred region
([Learn](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision#choose-a-region)). The build run's call took 1.4 seconds.

### 5. Transcribe a clip, streaming and file

**Do this:** run the three Step 5 cells.

**You should see:** a transcript of the 10.6-second clip from MAI-Transcribe-2-Streaming, then HTTP 400 "Enhanced mode
with model is currently not supported yet." from the MAI-Transcribe-2 file route.

**What just happened:** streaming needs a Foundry deployment and a WebSocket session (`session.update`, audio chunks,
`commit`, then the `completed` event). The file route needs no deployment but only runs in the Speech regions listed
on Learn.

**If it goes wrong:** a WebSocket `401` means the token scope is wrong. A `session.update` error usually means the
audio is not 16 kHz, mono, 16-bit PCM.

### 6. Clean up

**Do this:** run the Step 6 cell, even if an earlier cell failed. Each deployment name is tried on its own. The cell
also cleans deployments from an earlier `RUN_ID` after a setup-cell rerun. Each kernel keeps an ownership receipt for
every deployment it creates in its own git-ignored file, `outputs/mai01/receipts/<RUN_ID>.json`, so a second notebook
open on the same folder never deletes this one's deployments.

**You should see:** `status: deleted` for the three models that deployed, `status: never_created` for the refused
MAI-Code-1.1-Flash base, and an empty `fsi_mai01_left` list. That list shows every `fsi-mai01-` deployment still in the
resource, labelled `this run`, `earlier run <id>, kernel closed`, `earlier run <id>, kernel still open`, `made by
this notebook, no receipt here` or `not created by this notebook`.

**What just happened:** each deployment the notebook creates carries a random creation token in its tags. Clean-up
deletes a deployment only when the live resource, at the same full resource ID, still carries that token and the same
model, then checks that it returns 404. A deployment it did not create is left alone, even one with the same name
(`not_owned`, or `identity_mismatch` when the name exists but the token or model differs). The run record is saved
to `outputs/mai01/`.

**If it goes wrong:** if a delete times out, rerun the cell; deletes are safe to repeat. After a kernel restart, the
setup cell lists the earlier run in `EARLIER` and Step 6 labels its deployments `earlier run <id>, kernel closed`: run
`m.recover_receipts("<id>")`, then rerun Step 6. Recovery is refused while that kernel is still open, because only the
kernel that made a deployment may delete it. A deployment labelled `made by this notebook, no receipt here` lost its
receipt file: if its name ends with one of your run IDs (the `run_id` in each `outputs/mai01/mai01-run-*.json`),
delete it in the Foundry portal.

## Check your understanding

1. Which MAI model can you fine-tune, with which method, and why can't you deploy its base model?
2. Microsoft-Decision-1.1 returned 0.975 for one option. What would you do before letting it act on its own?
3. Which Transcribe model needs a deployment, and which needs a supported Speech region instead?

## Sources

- [Deploy and use MAI-Thinking-1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking), Microsoft Learn.
- [Deploy and use Microsoft-Decision-1.1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision), Microsoft Learn.
- [Foundry Models sold directly by Azure](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure), Microsoft Learn.
- [Deployment types for Microsoft Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types), Microsoft Learn.
- [Azure REST API reference: create the request](https://learn.microsoft.com/rest/api/azure/#create-the-request), Microsoft Learn (Azure Resource Manager calls go to `https://management.azure.com/`).
- [MAI-Thinking-1 access request form](https://aka.ms/mai-thinking-1-access), Microsoft Forms (the short link resolves to forms.cloud.microsoft; checked 14 December 2026).
- [MAI-Transcribe-2 in Azure Speech](https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe), Microsoft Learn.
- [MAI-Transcribe-2-Streaming realtime transcription](https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe-2-streaming-realtime), Microsoft Learn.
- [What's new in Microsoft Foundry, October 2026](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-october-2026/), Microsoft Foundry blog.
- [Introducing MAI-Code-2 and MAI-Code-2-Flash](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/), Microsoft AI.
- [Upcoming deprecation of MAI-Code-1.1-Flash](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/), GitHub changelog.
- [Azure Retail Prices API](https://prices.azure.com/api/retail/prices), read 14 December 2026 for East US 2 ([snapshot](../../evidence/v2/mai/retail-prices.json)).
- Build evidence: [catalog, quota and run records](../../evidence/v2/mai/README.md).
