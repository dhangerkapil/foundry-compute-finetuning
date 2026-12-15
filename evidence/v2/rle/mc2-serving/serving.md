# Serving record: fsi-rle-mc2-c3e1a

Owner task: T106. Written 2026-12-15T20:18:07+00:00 by `harness/fsi_ft/managed.py`.

| Field | Value |
|---|---|
| Target deployment | `fsi-rle-mc2-c3e1a` (call this name for the untuned base) |
| Deployment template | `azureml://registries/azure-huggingface/deploymenttemplates/qwen--qwen3-8-27b--lora-256k-nvidia-2xh100/labels/latest` |
| Template served | `azureml://registries/azure-huggingface/deploymenttemplates/qwen--qwen3-8-27b--lora-256k-nvidia-2xh100/labels/latest` |
| Pinned base model | `azureml://registries/azure-huggingface/models/qwen--qwen3.8-27b/versions/3` |
| Version upgrade option | `NoAutoUpgrade` |
| Accelerator and SKU | H100_80GB, GlobalManagedCompute, capacity 1 (2 GPUs) |
| Management route | sdk (api-version `2026-11-15-preview`) |
| SDK | `azure-mgmt-cognitiveservices 15.1.0b1`, which pins `2026-11-15-preview`; REST fallback `2026-09-15-preview` |
| Inference route | `POST {account-endpoint}/openai/v1/chat/completions`, `model` = deployment name, Entra token |
| Created, ready, delete-by | 2026-12-15T18:47:11+00:00, 2026-12-15T19:07:32+00:00, 2026-12-15T21:17:11+00:00 |
| Target deleted (confirmed) | 2026-12-15T20:18:07+00:00 |

## Adapters

| Adapter deployment | Source model | Source model ID | Ready | Deleted (confirmed) |
|---|---|---|---|---|
| `fsi-rle-step20-c3e1a` | `model_f01c5b36-fsi-desk-pilot-step-20` v1 | `azureai://accounts/<account>/projects/<project>/models/model_f01c5b36-fsi-desk-pilot-step-20/versions/1` | 2026-12-15T19:09:07+00:00 | 2026-12-15T20:14:31+00:00 |
| `fsi-rle-rlesmoke-c3e1a` | `model_817539fe-final` v1 | `azureai://accounts/<account>/projects/<project>/models/model_817539fe-final/versions/1` | 2026-12-15T19:10:43+00:00 | 2026-12-15T20:13:20+00:00 |
