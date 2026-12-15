# Serving record: fsi-hc4-r0-90b

Owner task: T90. Written 2026-12-15T01:30:54+00:00 by `harness/fsi_ft/managed.py`.

| Field | Value |
|---|---|
| Target deployment | `fsi-hc4-r0-90b` (call this name for the untuned base) |
| Deployment template | `azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest` |
| Template served | `azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest` |
| Pinned base model | `azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/versions/7` |
| Version upgrade option | `NoAutoUpgrade` |
| Accelerator and SKU | H100_80GB, GlobalManagedCompute, capacity 1 (2 GPUs) |
| Management route | sdk (api-version `2026-11-15-preview`) |
| SDK | `azure-mgmt-cognitiveservices 15.1.0b1`, which pins `2026-11-15-preview`; REST fallback `2026-09-15-preview` |
| Inference route | `POST {account-endpoint}/openai/v1/chat/completions`, `model` = deployment name, Entra token |
| Created, ready, delete-by | 2026-12-14T23:57:12+00:00, 2026-12-15T00:18:36+00:00, 2026-12-15T03:57:12+00:00 |
| Target deleted (confirmed) | 2026-12-15T01:30:54+00:00 |

## Adapters

| Adapter deployment | Source model | Source model ID | Ready | Deleted (confirmed) |
|---|---|---|---|---|
