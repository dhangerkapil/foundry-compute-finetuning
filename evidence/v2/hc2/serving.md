# Serving record: fsi-hc2-lora-88a

Owner task: T88. Written 2026-12-14T15:41:59+00:00 by `harness/fsi_ft/managed.py`.

| Field | Value |
|---|---|
| Target deployment | `fsi-hc2-lora-88a` (call this name for the untuned base) |
| Deployment template | `azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest` |
| Template served | `azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest` |
| Pinned base model | `azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/versions/7` |
| Version upgrade option | `NoAutoUpgrade` |
| Accelerator and SKU | H100_80GB, GlobalManagedCompute, capacity 1 (2 GPUs) |
| Management route | sdk (api-version `2026-11-15-preview`) |
| SDK | `azure-mgmt-cognitiveservices 15.1.0b1`, which pins `2026-11-15-preview`; REST fallback `2026-09-15-preview` |
| Inference route | `POST {account-endpoint}/openai/v1/chat/completions`, `model` = deployment name, Entra token |
| Created, ready, delete-by | 2026-12-14T15:10:10+00:00, 2026-12-14T15:33:06+00:00, 2026-12-14T16:50:10+00:00 |
| Target deleted (confirmed) | 2026-12-14T15:41:59+00:00 |

## Adapters

| Adapter deployment | Source model | Source model ID | Ready | Deleted (confirmed) |
|---|---|---|---|---|
| `fsi-hc2-rft10-88a` | `model_381d4bf8-10` v1 | `azureai://accounts/<account>/projects/<project>/models/model_381d4bf8-10/versions/1` | 2026-12-14T15:34:39+00:00 | 2026-12-14T15:39:21+00:00 |
| `fsi-hc2-rft5-88a` | `model_381d4bf8-5` v1 | `azureai://accounts/<account>/projects/<project>/models/model_381d4bf8-5/versions/1` | 2026-12-14T15:36:13+00:00 | 2026-12-14T15:40:23+00:00 |
