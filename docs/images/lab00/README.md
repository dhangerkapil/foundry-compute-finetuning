# Lab 0 portal screenshots

Captured from the mapped automation browser on 10 and 11 December 2026 UTC. The browser
profile was reserved for one capture session at a time. These are observed portal pages, not mockups.
Private project and subscription labels were replaced in the page before capture.
The controls and model selections were left unchanged. Each image was inspected
at its full 1440 by 1000 resolution before inclusion.

| Image | Observed path and scope |
|---|---|
| [Training basics](01-training-basic.png) | Project → Training → Start training. Supervised, gpt-oss-20b, Global. This proves form availability, not job admission or a successful training run. |
| [Training datasets](02-training-datasets.png) | Basic details → Next → Datasets. Separate training and optional validation selectors and upload controls. No file uploaded in this form. |
| [Managed Compute template](03-managed-baseline-template.png) | Observed model deployment panel for public registry asset version 10. Global Managed Compute with the vLLM template for one NVIDIA A100 80 GB and 128K context. The template ID retains `labels/latest`. The panel was inspected only; no second deployment was submitted through the UI. |
| [Completed baseline evaluation](04-base-evaluation-completed.png) | Historical saved report link → fsi-lab00-base-b77a, under evaluation fsi-lab00-exact-b77a. Completed, exact_match 83%, 249/300. Deterministic grading of saved baseline predictions; no new model inference. |
| [Completed tuned evaluation](05-tuned-evaluation-completed.png) | Historical saved report link → fsi-lab00-tuned-b77a, under evaluation fsi-lab00-exact-b77a. Completed, exact_match displayed as rounded 71%, 214/300 (71.33%). Empty outputs are visible as failed rows. |

Navigation from project home through the **Evaluations** list was not exercised
and remains **UNVERIFIED**. Use these retained captures and the
[saved API results](../../../evidence/lab00/foundry-evaluation.json) for the build walkthrough.
The private report links are historical references. Both remote evaluation runs
were confirmed absent at 22:47:17 UTC on 12 December 2026, and their definition
at 22:47:18 UTC ([cleanup receipt](../../../evidence/lab00/retention-cleanup.json)).
The tuned serving deployment was separately confirmed absent at 22:21:43 UTC
on 12 December. Its removal does not change these captured results.

The portal's Interactive Training sign-up banner is visible but was not followed.
Read [the live checks](../../../evidence/CHECKS.md) for the rejected untuned 20B
serverless route. Do not infer model deployment support from this training form.

The Managed Compute image preserves the public model and template identifiers.
Both the portal and the [ARM receipt](../../../evidence/lab00/managed-base-deployment.json)
retain the template's `labels/latest` reference. Its concrete template version is
**UNVERIFIED**. The one-accelerator allocation and dated cost estimate are recorded
in [the live research](../../../evidence/lab00/research.md).

The two completed-evaluation captures were inspected at 1440 by 1000 on
11 December UTC. The portal displays local Eastern time. The screenshots
preserve metric values and status while redacting private project/subscription
labels. The wide result table continues beyond the viewport; the complete
300-row counts and responses are in the [API receipt](../../../evidence/lab00/foundry-evaluation.json).
These pages establish cloud grading completion, not a controlled estimate of
fine-tuning's effect. The [scorecard](../../../evidence/lab00/scorecard.md) retains
the serving and weight-equivalence caveats and local paired confidence interval.

## Sources

- [Observed live checks](../../../evidence/CHECKS.md)
- [Lab 0 retention cleanup](../../../evidence/lab00/retention-cleanup.json)
- [Fine-tuning guide](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Managed Compute deployment guide](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Saved-response cloud evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)
