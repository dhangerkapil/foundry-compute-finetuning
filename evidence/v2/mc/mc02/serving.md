# Serving record: fsi-mc02-lora-b116f

Owner task: T100. Written 2026-12-15T00:34:38+00:00 by `harness/fsi_ft/managed.py`.

| Field | Value |
|---|---|
| Target deployment | `fsi-mc02-lora-b116f` (call this name for the untuned base) |
| Deployment template | `azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest` |
| Template served | `azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest` |
| Pinned base model | `azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/versions/7` |
| Version upgrade option | `NoAutoUpgrade` |
| Accelerator and SKU | H100_80GB, GlobalManagedCompute, capacity 1 (2 GPUs) |
| Management route | sdk (api-version `2026-11-15-preview`) |
| SDK | `azure-mgmt-cognitiveservices 15.1.0b1`, which pins `2026-11-15-preview`; REST fallback `2026-09-15-preview` |
| Inference route | `POST {account-endpoint}/openai/v1/chat/completions`, `model` = deployment name, Entra token |
| Created, ready, delete-by | 2026-12-15T00:01:19+00:00, 2026-12-15T00:22:08+00:00, 2026-12-15T01:21:19+00:00 |
| Target deleted (confirmed) | 2026-12-15T00:34:38+00:00 |

## Adapters

| Adapter deployment | Source model | Source model ID | Ready | Deleted (confirmed) |
|---|---|---|---|---|
| `fsi-mc02-rft10-b116f` | `model_381d4bf8-10` v1 | `azureai://accounts/<account>/projects/<project>/models/model_381d4bf8-10/versions/1` | 2026-12-15T00:23:41+00:00 | 2026-12-15T00:29:58+00:00 |
| `fsi-mc02-rft5-b116f` | `model_381d4bf8-5` v1 | `azureai://accounts/<account>/projects/<project>/models/model_381d4bf8-5/versions/1` | 2026-12-15T00:25:13+00:00 | 2026-12-15T00:31:16+00:00 |
