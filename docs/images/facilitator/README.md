# Facilitator runbook portal screenshots

Captured from the mapped automation browser over CDP on 11 December 2026 UTC,
at 1440 by 1000 pixels. The browser profile was reserved for one capture session at a time and
released afterwards. These are observed Microsoft Foundry portal pages, not
mockups. Project, subscription, resource, tenant and user labels were replaced
in the page before capture. Only navigation links, tabs and a row selection were
used. Controls were left unchanged, and nothing was created, deployed, cancelled
or deleted. Each image was inspected at full size before inclusion.

| Image | Observed path and scope |
|---|---|
| [Fine-tuning jobs list](01-finetuning-jobs-list.png) | Build, Training. The project's nine training jobs. Five supervised `gpt-oss-20b-11` jobs show Completed: the four `-6a01` jobs (Lab 1 and Lab 2, Tracks A and B) and the Lab 0 `-b77a` job. The portal shortens each name in the middle, for example `gpt-oss-20b-11.ft-4d...-6a01`. The other rows are cancelled or failed preview and probe jobs on `gpt-oss-120b`, `MAI-Code-1.1-Flash` and `gpt-4.1-mini`. |
| [Job training metrics](02-finetuning-job-metrics.png) | Build, Training, `gpt-oss-20b-11.ft-4d...-6a01`, Monitor tab. Job `ftjob-4d63dc794f604600bcf5871f126ac20a`, the Track A extractor `fsi-lab01-a-extract-6a01`. Train loss and eval loss charts for steps 0 to 29, with the Smoothing slider at its lowest setting. |
| [Tuned deployment details](03-tuned-deployment-detail.png) | Build, Models, Deployments, `fsi-lab01-a-extract-6a01` (opens on Playground), Details tab. Deployment type GlobalStandard, provisioning state Succeeded, 100,000 tokens and 100 requests per minute. The endpoint is shown. The Key field reads "API Key authentication is disabled", so no key is visible. |

The **Final train loss** and **Final eval loss** tiles both read 0. The portal
appears to round them to zero. The job's [result file](../../../evidence/lab01/trackA/training-results/file-94a2b7eea97e4d10b4f9cb706eeedf78.csv)
records a final train loss of 0.0002 and a final eval loss of 0.0021. Eval loss
was measured only at step 0 (0.2417) and step 29. The chart draws a flat line
between those two points, so it is not a per-step eval curve.

The deployments list also has a side pane with a Python code sample. In this
session the sample kept the name of the first row, `fsi-lab02-b-code-6a01`,
after `fsi-lab01-a-extract-6a01` was selected. The Details tab was captured
instead, because it shows the selected deployment's own endpoint.
