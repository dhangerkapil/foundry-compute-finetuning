# Troubleshooting appendix

Use this page when something fails in the room. Each entry gives what you see, the likely cause, and the fix. Entries marked **seen in the build** happened in the build environment on 10 or 11 December 2026, and link to the saved receipt. Entries without that mark come from Microsoft Learn and were not reproduced.

First rule for every failure: **do not retry a paid action blindly.** Read the error, keep the receipt, and switch to the pre-trained fallback in the [runbook](RUNBOOK.md#fallbacks-at-a-glance) so the session keeps moving.

## 1. Sign-in and roles

| You see | Cause | Fix |
|---|---|---|
| HTTP 403 from the readiness check's quota lookup (`quota_inventory`) | The user lacks a subscription-level role that can read usages | Ask for **Cognitive Services Usages Reader** at the subscription scope. A project-level role is not enough ([quota and usage access](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information), [Module 0](../../setup/README.md#1-check-the-project-roles-and-region)) |
| The user can open the project but cannot start training or deploy | Fine-tuning needs both data-plane and control-plane permissions | At the Foundry resource scope, assign **Foundry Owner**, or **Foundry User** plus **Foundry Account Owner** ([fine-tuning access requirements](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#notes-and-limitations)). Some portal views still show the old names Azure AI User, Azure AI Owner and Azure AI Account Owner ([role rename note](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#minimum-role-assignments-to-get-started)) |
| HTTP 401 "Unauthorized. Access token is missing, invalid, audience is incorrect (https://ai.azure.com), or have expired." **Seen in the build** | The token was requested for the wrong audience | Request the token with the scope `https://ai.azure.com/.default` ([receipt](../../evidence/lab04/v3-python-project-probe-error.json), [Build checks](../../evidence/CHECKS.md)) |
| HTTP 400 `invalidPayload` "The Authorization header must contain a Bearer token with valid oid and tid claims." **Seen in the build** | The request went to the account endpoint with a token it does not accept | Submit through the project endpoint ([receipt](../../evidence/lab02/preview/oss120b-v1/training-submit-error.json)) |
| "Authentication chain timed out", or a run stops after a few minutes with a sign-in error. **Seen in the build** | The cached Azure CLI sign-in expired or is slow | Run `az login` again in the participant's own terminal, then rerun the cell. Scoring runs resume from their cache, so finished answers are kept ([timings](../../evidence/TIMINGS.md)) |

## 2. Region, model and quota

| You see | Cause | Fix |
|---|---|---|
| The model or training type is not offered in the portal | Not every model supports every training type and region | Check the [supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models) and [Global training regions](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-global-training-regions). The build ran in East US 2 |
| A quota error when creating a deployment or job | The subscription has no free quota for that SKU in that region | Check **Manage**, **Quota** in the portal and request more ([quota how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/quota), [quotas and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits)). Request quota three weeks before the event |
| Managed Compute deploy fails for lack of GPUs. **Seen in the build** as a quota of 0 | US Data Zone Managed Compute quota was 0 for every GPU type; Global had 8 of each | Use the Global offer, or request quota ([request more quota](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#request-more-quota), [V4 receipt](../../evidence/lab05/v4-managed-compute.json)) |
| HTTP 429 `RateLimitReached` "Your requests to ... have exceeded request rate limit." **Seen in the build** | The deployment's tokens-per-minute capacity is too low for the scoring loop | Raise the deployment capacity, or wait and rerun the cell. The runners resume from their cache, so no answer is scored twice ([quotas and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits), [timings](../../evidence/TIMINGS.md)) |

## 3. Deployment errors

| You see | Cause | Fix |
|---|---|---|
| `InvalidResourceProperties` "The specified SKU 'GlobalStandard' of account deployment is not supported by the model 'gpt-oss-20b' version: '11'." **Seen in the build** | Untuned gpt-oss-20b has no serverless SKU in the build subscription | Deploy the untuned model on Managed Compute (Lab 0 step 3). The tuned model deploys on Global Standard ([receipt](../../evidence/lab00/base-arm-error.json), plan D4 (internal build note omitted), [Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)) |
| HTTP 400 `SpecialFeatureOrQuotaIdRequired` "The current subscription does not have feature required by this model 'Format:Microsoft,Name:MAI-Code-1.1-Flash,...' and SKU 'GlobalStandard'." **Seen in the build** | The subscription is not enabled for the MAI model's base deployment | Run Lab 4 from saved evidence. Access is requested through the account team; agents and facilitators do not submit access forms on someone's behalf ([receipt](../../evidence/lab04/base-arm-error.json), [Lab 4 guide](../labs/lab04.md)) |
| A tuned deployment is still creating after 10 minutes | Tuned serverless deployments took about 6 minutes in the build; Managed Compute about 15 | Wait, then use the pre-trained fallback deployment for the session ([timings](../../evidence/TIMINGS.md)) |
| Managed Compute deployment fails or stays unhealthy | Template, quota or capacity | Read the Learn [Managed Compute troubleshooting](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#troubleshooting). Delete the failed deployment so it stops billing ([delete the deployment](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#delete-the-deployment)) |
| HTTP 500 that mentions `Unknown role: assistant<\|channel\|>commentary` or `unexpected tokens remaining in message header`. **Seen in the build**, rarely | The service could not parse the model's generated output for one request | The Lab 1 and Lab 2 evaluator recognises these two messages, keeps the request as an invalid answer in the score and does not retry it. Note the count beside the result ([Build checks](../../evidence/CHECKS.md)) |
| A generic HTTP 500 "Internal server error" | A service fault | The Lab 1 and Lab 2 evaluator does not retry it: its client is built with no automatic retries and it retries only HTTP 429, so the scoring pass stops with the error and the scorecard is not complete. The shared harness and the workflow runners use client libraries that retry 5xx errors a few times before they fail. Either way, rerun the same command later: finished answers are cached and the run resumes. Do not present a partial run as a result |
| Empty answers from a tuned model. **Seen in the build** (Lab 0: 36 empty of 300; Lab 3A: 4 of 218) | A re-query reproduced answers with no final content that stopped normally, often with separate reasoning. Whether training or serving causes them is UNVERIFIED ([Lab 0 diagnosis](../../evidence/lab00/diagnosis/README.md)) | Count them as wrong and route them to review. Never rerun to pick a better answer. Lab 0's audited protocol retries only invalid answers, up to five times, for both models alike, and accepts the first valid label even when wrong; report the first-attempt result beside it ([run comparison](../../evidence/lab00/run-comparison.md)) |

## 4. Training job failures

| You see | Cause | Fix |
|---|---|---|
| The validator in the notebook fails | Schema, duplicate, leakage or secret check | Read the validator message. Fix the data, not the validator. The frozen packs pass it ([Lab 0 guide](../labs/lab00.md#2-inspect-and-freeze-the-data)) |
| Job status stays "Queued" or "Waiting for jobs ahead to complete". **Seen in the build** (about 70 minutes for two jobs) | Shared training capacity | Nothing to fix. This is why models are trained 72 hours ahead. Carry on with the pre-trained model ([Lab 1 and 2 notes](lab01-lab02.md)) |
| A job fails in preprocessing with `invalid_file_format` "System messages are not supported in 'reinforcement' examples." **Seen in the build** (RFT preview) | RFT data must not contain a system message | Rebuild the file with the instruction in the user message, then submit a new job ([RFT data preparation](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning#prepare-your-data), [Lab 2 RFT variant](../labs/lab02-preview.md)) |
| HTTP 400 `invalidPayload` "The fineTuningJob field is required." **Seen in the build** | The training type was sent with the wrong wire value | Use the value the harness writes (`developerTier` for the Developer tier) ([Build checks](../../evidence/CHECKS.md)) |
| HTTP 400 `developer_tier_disabled` "Developer Tier admission is not enabled." **Seen in the build** (preview) | Developer tier is not enabled for that model or subscription | Use the Global tier, and price it before you submit ([training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)) |
| HTTP 400 `unexpectedEntityState` "Checkpoints can only be obtained after job is in terminal state". **Seen in the build** | Checkpoints are available only after the job ends | Wait for the job to finish ([receipt](../../evidence/lab02/preview/oss120b-user-v2/lifecycle-capabilities.json)) |
| Loss curves look good but scores do not improve | Loss is telemetry, not proof of quality | Judge only on the paired interval on the frozen test set ([reading the evidence](../concepts/04-reading-the-evidence.md)) |

To cancel a job, use the job's page in the portal or the Lab 0 guide's command, and record the cancellation ([RFT clean-up](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning#stop-training-and-clean-up)).

## 5. Evaluation service

| You see | Cause | Fix |
|---|---|---|
| A Foundry evaluation run ends with `SystemError` "Evaluation system error: cannot reindex on an axis with duplicate labels". **Seen in the build**, once in 16 runs | A service-side fault | Do not resubmit in the room. Show the local scorecard, which holds the same paired result ([Lab 1 evaluation summary](../../evidence/lab01/foundry-evaluation-summary.json)) |
| The saved evaluation report link does not open | Report links are private to the build project | Use the screenshots in [docs/images/lab00](../images/lab00/README.md) |

## 6. Local machine

| You see | Cause | Fix |
|---|---|---|
| `pip install` fails | Wrong Python version or no network | Use Python 3.12 or later (tested on 3.14) and follow [Module 0](../../setup/README.md#2-create-a-python-environment) |
| "does not match its frozen manifest", "Frozen source differs from the scored manifest", or a hash test fails. **Seen in the fresh-eyes run, now fixed** | An older revision: the clone changed the line endings of a frozen file, so it no longer hashed to the recorded value. Since commit edcfa2a, `.gitattributes` pins the frozen files and the Lab 3A and 3B runner hashes source as text, so both line endings give one hash. The fresh-eyes re-check passed with `core.autocrlf` set to true and to false | Update your clone to the current revision and rerun. If it still fails, use the saved evidence for that lab, note the file name and your Git line-ending setting, and report it |
| A notebook cannot find the `fsi_ft` package | The kernel is not the repository's `.venv` | Select the `.venv` kernel, as Module 0 describes |
| `PermissionError` (WinError 5) during clean-up on Windows. **Seen in the build** | Windows blocked a file replacement while another process held it | Close other notebooks that use the same output folder, then rerun. The lifecycle code was fixed after this ([Build checks](../../evidence/CHECKS.md)) |

## Sources

- Microsoft Learn: [RBAC for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry) · [fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview) · [quota how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/quota) · [quotas and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits) · [deploy on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed) · [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- Build receipts: [Build checks](../../evidence/CHECKS.md) · [timings](../../evidence/TIMINGS.md) · [Lab 0 evidence](../../evidence/lab00/README.md)
- [Module 0: setup and readiness](../../setup/README.md)
