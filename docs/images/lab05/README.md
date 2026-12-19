# Lab 5 portal screenshots

Captured from the mapped automation browser over CDP on 11 December 2026 UTC,
at 1440 by 1000 pixels. The browser profile was reserved for one capture session at a time and
released afterwards. These are observed portal pages, not mockups. Project,
subscription, resource and tenant labels were replaced in the page before capture.
Controls and model selections were left unchanged. Each image was inspected at
full size before inclusion.

| Image | Observed path and scope |
|---|---|
| [Serverless deployments](01-deployments-serverless.png) | Build, Models, Deployments, Serverless. The untuned `gpt-oss-120b` deployment `fsi-lab00-oss120b-b77a` is selected; type Global Standard; the right pane shows the Entra ID code sample. |
| [Managed Compute deployments](02-deployments-managed-compute.png) | Build, Models, Deployments, Managed-compute. One untuned `gpt-oss-20b` deployment owned by another lab (T6), Global Managed Compute, A100_80GB. Viewed only. |
| [gpt-oss-120b deployment form](03-managed-compute-120b-wizard.png) | Catalog, `openai--gpt-oss-120b` version 8, Deploy. Template `128k-nvidia-2xa100`, A100_80GB, one instance, portal estimate USD 7.90 per hour. The form was cancelled; nothing was deployed. |
| [Managed Compute quota](04-quota-managed-compute.png) | Manage, Quota, Managed compute, offer type Global. 8 GPUs of each type; one A100 in use. Matches the [V4 receipt](../../../evidence/lab05/v4-managed-compute.json). |
| [Registered LoRA adapters](05-lora-adapters-registered.png) | Build, Models, Models (Preview). Five `openai--gpt-oss-120b` LoRA adapters that the service registered from training checkpoints ("Created by: Finetuning job"). Portal times are local (UTC-5). |
| [Adapter deploy flow](06-adapter-deploy-flow.png) | `model_381d4bf8-10` selected, Deploy. The drawer states that a LoRA-enabled target deployment is required and offers **Create lora-enabled target deployment**. |
| [LoRA target form](07-lora-target-form.png) | The target creation window from the adapter flow. LoRa Adapter Enabled, template `openai--gpt-oss-120b--lora-64k-nvidia-2xh100` (vLLM + LoRA on 2 x H100 at 64K context, up to 8 adapters, rank up to 64), model version 7, H100_80GB, one instance. Captured before the cost acknowledgement; the target was then created as `fsi-lab05-lora-41a1` and later deleted. |

The catalog deployment form listed four templates for `gpt-oss-120b`: `128k-amd-mi300x`,
`128k-nvidia-2xa100`, `128k-nvidia-2xh100` and `128k-nvidia-h200`. None was
labelled LoRA-enabled, and the page contained no "LoRA" text. The **Adapter
deployments** tab was empty.

The LoRA-enabled template appeared only in the adapter flow's target creation
window (images 06 and 07), not in the catalog form (image 03).
