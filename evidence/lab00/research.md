# Lab 0 live API and rate research

Checked 10 December 2026. These are read-only catalog and public-source checks. They do not prove deployment or training admission. No cloud resource was created by this research.

## Catalog observations

The mapped test-subscription account's ARM `/models` endpoint returned the following with API version `2025-06-01`. Account, project, tenant and subscription identifiers are omitted. ARM model metadata describes available model versions and SKUs; a subsequent deployment request still needs to be tested. [ARM account model inventory reference](https://learn.microsoft.com/rest/api/cognitiveservices/accountmanagement/accounts/list-models)

| Model | Format | Version | GlobalStandard capacity | Capabilities observed |
|---|---|---|---|---|
| gpt-oss-20b | OpenAI-OSS | 11, default | Default 50, maximum 1,000; minimum omitted | `chatCompletion`, `globalFineTune`, `datazoneFineTune` true |
| gpt-oss-120b | OpenAI-OSS | 1 default; 2, 3, 4 also listed | Default 500, maximum 1,000,000; minimum omitted | `chatCompletion`, `globalFineTune` true |
| MAI-Thinking-1 | Microsoft | 2026-06-01, default | Default 10, maximum 1,000,000; minimum omitted | `chatCompletion` true; Preview |
| Microsoft-Decision-1.1 | Microsoft | 1, default | Default 500, maximum 1,000,000; minimum omitted | `decision` true, `chatCompletion` false |
| gpt-4.1-mini | OpenAI | 2025-04-14, default | Base default 10; fine-tuned default 10 | `globalFineTune`, `datazoneFineTune`, `devTierFineTune` true; Legacy |

A second read of the subscription's East US 2 regional model inventory returned two matching gpt-oss-20b entries, both with the same `OpenAI-OSS` format, version `11`, and fine-tuning SKU metadata. No alternate base-serving version appeared. The existing frontier deployment's ARM metadata returned model `gpt-6-astra`, version `2026-09-03`, format `OpenAI`, SKU `GlobalStandard`, capacity `1000`, state `Succeeded`. These reads used the mapped Azure CLI cache with a tenant-bound token; no default subscription was changed. [ARM deployment schema](https://learn.microsoft.com/azure/templates/microsoft.cognitiveservices/2025-06-01/accounts/deployments)

The gpt-oss-20b GlobalStandard SKU's `usageName` is `AIServices.GlobalStandard.GPT-OSS-20B-Finetune`. Its listed costs contain a Hosting meter. Catalog presence does not prove that the untuned model supports this SKU. [Fine-tuned serving cost categories](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)

**Base serving conflict:** the current model catalog documentation explicitly describes the untuned gpt-oss-20b as "Available via managed compute and Foundry Local". It describes gpt-oss-120b as available for deployment and provides the serverless GlobalStandard deployment example only for 120b. The separate fine-tuning table gives serverless support to the tuned 20b model. Therefore the plan's untuned 20b serverless requirement is not supported by this primary source. A 120b comparator cannot replace the required same-model 20b baseline. Follow the lead's recorded disposition and the actual live PUT receipts. [OpenAI gpt-oss base-model capabilities](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)

## Training contract

The harness uses the OpenAI-compatible `/openai/v1/fine_tuning/jobs` API with `method.type="supervised"` and top-level `trainingType="GlobalStandard"`. Supplying no hyperparameters requests service defaults. Retain the returned job's resolved values; an omitted request is not evidence of the resolved epoch count, batch size or learning-rate multiplier. [SFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning) · [Harness contract](../../docs/HARNESS_API.md)

The catalog version is separate from the SFT request's model identifier. Record the returned model artifact's actual base lineage before comparing it with the deployed version-11 base. [Pinned submission helper](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/sft_submission.py)

For V2, the current overview lists `gpt-4.1-mini (2025-04-14)` for SFT and Global training, and its **Foundry project region** table marks East US 2 as supported for Managed Training. The later gpt-4.1-mini/East US 2 cross is in the **Standard deployment** table, not the training-region table. A create-and-cancel probe requires no model deployment. The live account catalog also exposes `globalFineTune=true`; admission for this subscription still requires the actual probe. [Supported models and training regions](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)

## MAI-Thinking-1 comparator

The documented resource endpoint is `/mai/v1/chat/completions`, with an OpenAI SDK client whose `base_url` is the resource root plus `/mai/v1`. It accepts Microsoft Entra tokens with scope `https://cognitiveservices.azure.com/.default`. Use the deployment name as `model`. [MAI-Thinking API guide](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking)

Use `max_completion_tokens`, which includes reasoning tokens. The documentation explicitly lists `max_tokens` as an unsupported-parameter cause of HTTP 400. Its published default quota tier is zero TPM and zero RPM; catalog presence alone does not establish usable quota. [MAI-Thinking request limits and troubleshooting](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking)

The existing harness's client fixes its base URL at `/openai/v1`. A comparator-specific client is therefore required unless live behavior proves that alternative route works. Keep the same frozen label prompt and inputs, and record any different inference options in the comparator metadata. [Harness implementation](../../harness/fsi_ft/clients.py)

## Microsoft-Decision-1.1 comparator

This API fits closed-label classification. It accepts a `choice` question with a criteria map and returns a selected choice plus probabilities. It does not generate a written answer or rationale. [Decision API guide](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)

The documented route is `POST /providers/microsoft/v1/systemone` on the Foundry resource endpoint. Its `model` is the deployment name. The documented deployment uses format `Microsoft`, model `Microsoft-Decision-1.1`, version `1`, SKU `GlobalStandard`. [Deployment and request examples](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)

The following structure adapts the label task without sending the gold label. The strings here are schematic, not a live request:

```json
{
  "model": "<deployment-name>",
  "state": "<frozen test input>",
  "questions": {
    "intent": {
      "type": "choice",
      "instructions": "<frozen classification prompt>",
      "criteria": {"<each allowed label>": "<label with underscores replaced by spaces>"}
    }
  }
}
```

The published SDK example reads `response.choices["team"].choice`. For the structure above, use the `intent` key. **UNVERIFIED:** raw response token-usage fields and acceptance of all 77 criteria have not been tested. Do not record missing token usage as zero. Treat this as a comparator with a different API contract, not the paired base-versus-tuned result. [Decision classification example](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)

## Dated planning rates

The pricing page's visible static HTML shows `$-`, but its public `data-amount` attributes contain USD values. These are public retail planning rates, not an invoice or a claim about account discounts. The Retail Prices API independently returned the East US 2 meters below. [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) · [Retail rate query](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27Azure%20OpenAI%20OSS%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)

| Model and category | USD rate | Exact retail meter | Effective start |
|---|---:|---|---|
| gpt-oss-20b training | 3.60 per million tokens | OSS-20b FT Tokens, 0.0036 per 1K | 2025-11-01 |
| gpt-oss-20b tuned input | 0.07 per million tokens | GPT-OSS-20b-IN-FT Tokens, 0.00007 per 1K | 2025-11-01 |
| gpt-oss-20b tuned output | 0.30 per million tokens | GPT-OSS-20b-Out-FT Tokens, 0.0003 per 1K | 2025-11-01 |
| gpt-oss-20b tuned hosting | 0.30 per hour | OSS-20b FT Deployment Hosting Unit | 2025-11-01 |
| gpt-oss-120b Global input | 0.15 per million tokens | gpt-oss-120B Inp glbl Tokens, 0.00015 per 1K | 2026-03-01 |
| gpt-oss-120b Global output | 0.60 per million tokens | gpt-oss-120B Outp glbl Tokens, 0.0006 per 1K | 2026-03-01 |

MAI-Thinking-1 Global has rates of 2.00 USD per million input tokens, 0.20 cached input and 8.00 output. Its retail meters are `MAI-Thinking-1 Inp glbl 1M Tokens`, `MAI-Thinking-1 Cd Inp glbl 1M Tokens` and `MAI-Thinking-1 Opt glbl 1M Tokens`, effective 2026-08-01. Microsoft-Decision-1.1 Global's `Decision 1.1 Gl 1M Tokens` meter is 0.042 USD per million tokens, effective 2026-11-01. These are East US 2 retail observations. Decision is a token-metered decision API, so do not charge an invented output-token count. [Microsoft model pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/) · [MAI retail query](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27) · [Decision retail query](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27Microsoft%20Decision%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)

The deployed frontier is GPT-6 Astra, not GPT-6.2 Astra. Its short-context Global **standard synchronous** pricing row gives 10.00 USD per million input tokens, 1.00 cached input and 50.00 output. Batch rates are lower and are not used for this evaluation. `prices.json` conservatively treats all reported input tokens as uncached; explicit cache writes and long-context pricing need separate accounting if enabled. [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)

The pricing HTML labels the 20b row with rates 3.60/0.07/0.30/0.30 as **Regional**, although the live account catalog exposes GlobalStandard and DataZoneStandard. The retail API also has distinct `regnl` and `DZ` 20b meters at 4.00 training, 0.077 input, 0.33 output and 0.33 hosting. Preserve this labeling inconsistency and use the 3.60 rate as a planning estimate pending billing confirmation. [Pricing page](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) · [East US 2 retail meters](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27Azure%20OpenAI%20OSS%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)

For the V2 creation-and-cancellation probe, the pricing page's GPT-4.1-mini Global row gives 5.00 USD per million training tokens. No deployment is needed for that probe, so its listed hosting rate is not part of the planned operation. [Fine-tuning pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)

SFT cost is training-file tokens times resolved epochs times the rate. Queue time and elapsed training duration are separate telemetry and do not determine this token-based charge. Record the actual job's `trained_tokens` when available. [Cost calculation](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)

## Same-model base alternative: Managed Compute

This is a researched alternative for the lead to disposition against the plan's serverless requirement. It has not been deployed or scored. The current public Foundry model card exposes `azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10` and these allowed 128K templates: `openai--gpt-oss-20b--128k-nvidia-a100`, `openai--gpt-oss-20b--128k-nvidia-h100`, `openai--gpt-oss-20b--128k-nvidia-h200`, and `openai--gpt-oss-20b--128k-amd-mi300x`. The full template URI format is `azureml://registries/azure-huggingface/deploymenttemplates/<name>/labels/latest`. [Live public model card](https://ai.azure.com/catalog/models/openai--gpt-oss-20b)

**Version caveat:** Foundry catalog asset version `10` and Managed Training ARM model version `11` are different version systems. Their underlying weight equivalence has not been verified. Do not relabel one as the other to satisfy the evidence harness. A future deployment must preserve the resolved model and template versions, serving runtime and quantization, then establish lineage for the tuned model. [Model catalog](https://ai.azure.com/catalog/models/openai--gpt-oss-20b) · [Managed Compute concepts](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)

Read-only build checks on 10 December returned the following. Managed Compute quota counts GPUs and is separate from token quota and VM-family quota. [Quota definitions](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)

| Accelerator | Global used / limit | Global available capacity | US Data Zone used / limit | USD per GPU-hour, Global |
|---|---:|---:|---:|---:|
| A100_80GB | 0 / 8 | 326 | 0 / 0 | 3.95 |
| H100_80GB | 0 / 8 | 58 | 0 / 0 | 7.91 |
| H200_141GB | 0 / 8 | 418 | 0 / 0 | 9.10 |
| MI300_192GB | 0 / 8 | 3,630 | 0 / 0 | 7.91 |

Quota was returned by `GET .../locations/eastus2/managedComputeUsages?api-version=2026-11-01` with HTTP 200 and no next page (durable job J49). Capacity was returned by `GET .../managedComputeCapacities?api-version=2026-11-01&offer=GlobalManagedCompute&location=eastus2`, also HTTP 200 and no next page (J52). Capacity is a time-specific observation, not a reservation. The `offer` query value must be `GlobalManagedCompute`; `Global` returned HTTP 400 with an empty body. The older harness API version `2025-06-01` returned a version-support error for these endpoints. [Managed Compute control-plane operations](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#managed-compute-control-plane-operations) · [Current SDK request definitions](https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/cognitiveservices/azure-mgmt-cognitiveservices/azure/mgmt/cognitiveservices/operations/_operations.py)

Rates above are the pricing page's public USD Global column, verified against retail `Managed Compute` H100 meters. The Data Zone column is 10% higher for these four families. [Managed Compute pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) · [Retail H100 rate query](https://prices.azure.com/api/retail/prices?$filter=contains(meterName,%20%27H100%27)%20and%20armRegionName%20eq%20%27eastus2%27)

The lowest priced compatible family in the observed model card is A100_80GB. Use one **model instance**, not an invented VM SKU. The documented request structure is below, adapted to the observed 20b model and its allowed A100 template. It remains **UNVERIFIED by PUT**. The model instance's exact GPU count must be read from the template or the created deployment; it is not established by the model card. [Deployment recipe](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)

```json
{
  "sku": {"name": "GlobalManagedCompute", "capacity": 1},
  "properties": {
    "model": "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10",
    "deploymentTemplate": "azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-20b--128k-nvidia-a100/labels/latest",
    "acceleratorType": "A100_80GB",
    "versionUpgradeOption": "NoAutoUpgrade"
  }
}
```

The account child resource is `managedComputeDeployments/<name>`, not `deployments/<name>`. The deployment guide uses the `managed_compute_deployments` SDK operation group. The current SDK schema permits `NoAutoUpgrade`; after resolving the `latest` label, pin the returned template version in the evidence. Inference uses the same resource `/openai/v1` endpoint and deployment-name `model` parameter. [Deployment guide](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed) · [SDK model properties](https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/cognitiveservices/azure-mgmt-cognitiveservices/azure/mgmt/cognitiveservices/models/_models.py)

The SDK's `ManagedComputeDeployment` is a `ProxyResource` with `properties`, `sku` and `etag`; it has no `tags` member. The Lab 0 runner therefore records the workshop owner in the resource registry and binds cleanup to its own creation receipt, the fixed workshop name, the configured account's hash and the exact model/template settings. It refuses to adopt or delete a pre-existing name collision without that receipt. This is the reason the request has no workshop tag. [Managed Compute resource schema](https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/cognitiveservices/azure-mgmt-cognitiveservices/azure/mgmt/cognitiveservices/models/_models.py)

`labs/lab00/managed_base.py run` is intended for a durable BuildCoordinator job. It writes the receipt before polling, keeps the resource alive after readiness, and deletes it at its original two-hour deadline. Restarting the same recipe does not extend that deadline. `status` reads state; `delete` provides early cleanup after the baseline. A hard-killed lifecycle job cannot guarantee deletion, so the resource registry and exact cleanup command remain the recovery route. [Local bounded runner](../../labs/lab00/managed_base.py)

For a bounded two-hour baseline run, a one-GPU instance would cost 7.90 USD. Until the instance GPU count is known, a conservative upper estimate using the entire observed eight-GPU Global quota is `8 × 2 × 3.95 = 63.20 USD`, below the repository's 150 USD single-operation approval threshold. This estimate assumes fixed capacity, a verified two-hour deletion deadline and no other deployment sharing that budget. Training and tuned hosting remain separate costs. The actual instance count and runtime must replace the estimate in the spend log. [GPU-hour billing formula](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)

## Sources

- [ARM account model inventory](https://learn.microsoft.com/rest/api/cognitiveservices/accountmanagement/accounts/list-models)
- [Base-model capabilities](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [Training model and region support](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)
- [SFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)
- [East US 2 OSS retail rates](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27Azure%20OpenAI%20OSS%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- [MAI-Thinking-1 API](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking)
- [Microsoft-Decision-1.1 API](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- [Microsoft model pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)
- [MAI retail rates](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- [Decision retail rates](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27Microsoft%20Decision%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- [Pinned SFT submission helper](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/sft_submission.py)
- [Public 20b model and templates](https://ai.azure.com/catalog/models/openai--gpt-oss-20b)
- [Managed Compute concepts and quota](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Managed Compute deployment recipe](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Managed Compute permissions](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#managed-compute-control-plane-operations)
- [Managed Compute pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [SDK request definitions](https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/cognitiveservices/azure-mgmt-cognitiveservices/azure/mgmt/cognitiveservices/operations/_operations.py)
- [SDK deployment properties](https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/cognitiveservices/azure-mgmt-cognitiveservices/azure/mgmt/cognitiveservices/models/_models.py)
