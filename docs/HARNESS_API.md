# Harness API contracts

Updated on 11 December 2026. This note records the request shapes used by `fsi_ft.jobs` and `fsi_ft.deploy`. Offline contract tests verify the emitted requests. T1 supplied the harness without creating resources. Lab 0 subsequently verified Global SFT, a tuned deployment and the Managed Compute baseline in our test subscription ([V1 completion receipts](../evidence/CHECKS.md#v1-completion-and-tuned-metadata-11-december-2026)). Other model and tier combinations need their own evidence.

## Authentication and versions

The data-plane client uses `OpenAI(base_url=AZURE_OPENAI_ENDPOINT + "/openai/v1/", api_key=token_provider)`. The token provider uses Microsoft Entra credentials with scope `https://cognitiveservices.azure.com/.default`. This is the documented v1 client path; the callable supplies a bearer token, not a resource key. The harness never reads a resource key. [Microsoft Learn: v1 client and Entra authentication](https://learn.microsoft.com/azure/foundry/openai/api-version-lifecycle#code-changes)

`jobs.API_VERSION` is `v1`. Job journals record that version with the request. The current SFT and RFT how-tos use `/openai/v1/files` and `/openai/v1/fine_tuning/jobs`, without a dated `api-version` query. [SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning) · [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)

ARM is a separate API. Its version is selected by `Settings.arm_api_version` or `ARM_API_VERSION`, defaulting to `2025-06-01`. The checked `2025-06-01` deployment schema documents `tags`, `sku.name`, `sku.capacity` and `properties.model.format/name/version`, matching the emitted PUT body. [Versioned ARM deployment schema](https://learn.microsoft.com/azure/templates/microsoft.cognitiveservices/2025-06-01/accounts/deployments)

The REST operation reference currently resolves to `2024-10-01`, including when a `2025-06-01` view is requested. It documents the operation and `provisioningState`, but is not evidence of a `2025-06-01` live PUT. Module 0 recorded successful read-only checks with `2025-06-01`. Later Lab 0 receipts record successful base-comparator and tuned deployments. Check any configured API-version change against its versioned schema and target environment. [REST deployment operation reference](https://learn.microsoft.com/rest/api/cognitiveservices/accountmanagement/deployments/create-or-update?view=rest-cognitiveservices-accountmanagement-2024-10-01) · [Read-only check receipt](../evidence/t1-readiness.json) · [Base comparator creation](../evidence/lab00/oss120b-deploy.json) · [Tuned creation](../evidence/lab00/tuned-deploy.json)

## Files and supervised fine-tuning

Files are uploaded with `purpose="fine-tune"`. The harness saves the file ID before polling for `status="processed"`. The service uses separate training and validation file IDs. [SFT file preparation and submission](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)

```python
from fsi_ft.config import Settings
from fsi_ft.cleanup import record_resource
from fsi_ft.jobs import upload_file, submit_sft

settings = Settings.load()
training = upload_file(settings, "data/train.jsonl")
record_resource(training["id"], "file", owner_task="LAB0")
validation = upload_file(settings, "data/validation.jsonl")
record_resource(validation["id"], "file", owner_task="LAB0")
job = submit_sft(
    settings, training["id"], model="gpt-oss-20b",
    validation_file=validation["id"], training_type="global",
    hyperparameters={"n_epochs": 2, "batch_size": "auto",
                     "learning_rate_multiplier": "auto"},
    suffix="fsi-lab0-intents",
)
record_resource(job["id"], "job", owner_task="LAB0")
```

This example assumes the dataset validator has passed and the lab has recorded its spend estimate. An epoch is one pass through training data. Accepted hyperparameters depend on the selected model. [SFT hyperparameters](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)

The SFT SDK request is:

```json
{
  "model": "gpt-oss-20b",
  "training_file": "<training-file-id>",
  "validation_file": "<validation-file-id>",
  "method": {
    "type": "supervised",
    "supervised": {
      "hyperparameters": {"n_epochs": 2, "batch_size": "auto"}
    }
  },
  "extra_body": {"trainingType": "GlobalStandard"},
  "suffix": "fsi-lab0-intents"
}
```

`extra_body` is an SDK argument. Its `trainingType` member is merged into the top-level HTTP JSON body. The current Learn example names `GlobalStandard` for Global training. The pinned reference also uses that value for its introductory SFT recipes. [SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning) · [Pinned SFT submission helper](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/sft_submission.py)

The wrapper accepts `global`, `datazone`, `developer` (or `developertier`) and `standard`, mapping them to `GlobalStandard`, `DataZoneStandard`, `developerTier` and `Standard`. T5 verified `developerTier` with an accepted and immediately cancelled MAI Python-grader RFT job. The earlier `Developer` spelling returned HTTP 400 `invalidPayload`, with `The fineTuningJob field is required`; it must not be treated as a grader incompatibility ([live admission and cancellation](../evidence/lab04/v3-developer-tier-wire.json), [request](../evidence/lab04/v3-developer-tier-wire-request.json)). Availability still differs by model and region. Data Zone request values remain **UNVERIFIED** in this harness. [Training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types) · [Pinned MAI recipe](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair/README.md)

The job API accepts a model identifier. A requested or expected version is not proof of which base version trained the model. Retain the returned artifact ID and independently verify the model version before using it in an evidence pack. [Pinned version-evidence helper](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/sft_submission.py)

## Reinforcement fine-tuning

`submit_rft(settings, training_file, model=..., grader=..., validation_file=..., training_type=...)` emits `method.type="reinforcement"` and `method.reinforcement.grader`. Optional `hyperparameters` and `response_format` are nested beside the grader. A grader is a rule or model that scores an answer. Validate its compatibility with the selected model before submitting. [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)

T5 verified admission for one MAI Python-grader RFT job in our test subscription, then cancelled it immediately. The receipt records `pending` at creation and terminal `cancelled`; it establishes admission only. Acceptance of the `string_check` grader below and any completed RFT run remain **UNVERIFIED** ([admission and cancellation receipt](../evidence/lab04/v3-developer-tier-wire.json)).

```json
{
  "method": {
    "type": "reinforcement",
    "reinforcement": {
      "grader": {
        "type": "string_check",
        "name": "exact-label",
        "input": "{{sample.output_text}}",
        "reference": "{{item.reference_answer}}",
        "operation": "eq"
      }
    }
  }
}
```

This is the deterministic string-grader structure illustrated by Learn. It is an API-shape example, not a claim that every model accepts this grader. [RFT grader example](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)

## Monitoring, receipts and recovery

The wrappers `get_job`, `list_events`, `list_checkpoints`, `download_results` and `cancel_job` correspond to the SDK job retrieve, events, checkpoints, files content and cancellation operations. Result files are downloaded by their returned IDs; paths supplied by a server cannot escape the output directory. [SFT monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning) · [RFT monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning) · [v1 fine-tuning reference](https://learn.microsoft.com/rest/api/microsoft-foundry/azureopenai/fine-tuning)

`monitor_job(..., timeout=3600, poll_interval=15)` returns the full job in any terminal state. The caller must inspect `status`; a failed job is not a successful result. A timeout retains the job ID and does not cancel it. Run long monitoring commands in a background process that outlives your session.

Every upload and job submission writes an ignored `outputs/submissions/*.json` journal before its POST. It disables SDK mutation retries. A successful response is saved before the function returns. Repeating the same recorded call reuses its submission receipt, not the current job status. Use `get_job` or the CLI `status` command for the current status. This design follows the pinned submission helper's one-shot mutation pattern. [Pinned submission journal](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/sft_submission.py)

The journal uses three states:

- `recorded`: an ID was saved. Reuse it without submitting again.
- `rejected`: an HTTP 4xx rejection (except the ambiguous timeout status 408), or the harness's Entra callback failed before sending the request. Correct the cause and repeat the command. The journal retains the attempt count, exception type, status code and sanitized service error code; it does not retain error bodies or tokens. Local client construction and parameter validation happen before journaling.
- `pending`: the outcome is unknown, including transport errors, HTTP 408, server errors, a stopped process or a response that could not be validated. Inspect Microsoft Foundry and reconcile the operation before retrying. Retain the journal. If creation occurred, recover the ID; if absence is confirmed, record that reconciliation before starting a new experiment. An arbitrary local exception after a request is not treated as proof that nothing was created.

An intentional new experiment with the same recipe uses a distinct `journal_path` after confirming the previous job's state. Both CLI submit commands expose `--journal-dir DIRECTORY`, which stores `training-upload.json`, optional `validation-upload.json` and `job.json`. Reuse the directory to resume; choose a new directory for a new experiment, including a retry after training itself failed. A new directory creates fresh uploads as well as a new job. It must never bypass an unresolved pending request. Without this option, journals are selected by request fingerprint. Journals store only a hash of the endpoint, never tenant, subscription, account or project names. Cloud mutation receipts must also be recorded in `evidence/RESOURCES.md`, and paid operations in `evidence/SPEND.md`.

For reliable integration, pass an `on_created` callback to `upload_file`, `submit_sft`, `submit_rft` and `create_deployment`. It receives the response dictionary before processing or provisioning waits. Upload and job responses are saved to their journals first. Have the callback call `record_resource`. A resumed receipt invokes it again; duplicate active registry rows are not appended. If the callback fails, the upload or job journal, or the requested deployment name, remains available for reconciliation.

## Base and tuned deployments

`create_deployment` calls `az rest` with a PUT to the configured account's `deployments/<name>` child. Its body contains `sku.name`, `sku.capacity`, `properties.model.format`, `properties.model.name`, an optional `properties.model.version`, and `tags={"workshop":"fsi-ft"}`. The same ARM shape can select a base-model identifier or the returned fine-tuned model identifier. [Checked 2025-06-01 ARM deployment schema](https://learn.microsoft.com/azure/templates/microsoft.cognitiveservices/2025-06-01/accounts/deployments) · [Deploy a fine-tuned model](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)

```python
from fsi_ft.deploy import create_deployment

deployment = create_deployment(
    settings, "fsi-lab0-base-demo", model="gpt-oss-120b",
    model_version="1", model_format="OpenAI-OSS",
    sku="GlobalStandard", capacity=100,
)
record_resource(deployment["name"], "deployment", owner_task="LAB0")
```

This serverless base example uses the `gpt-oss-120b` version, format, SKU and capacity verified in our test subscription ([creation receipt](../evidence/lab00/oss120b-deploy.json)). Check the target account's current catalog before running it. For a tuned model, pass the exact artifact ID returned by the successful training job; Lab 0's tuned OSS20B deployment used `OpenAI-OSS`, `GlobalStandard`, capacity 100 and no `model_version` value ([tuned receipt](../evidence/lab00/tuned-deploy.json)). The wrapper's default format is `OpenAI`, so the OSS example supplies `OpenAI-OSS` explicitly. [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types) · [Fine-tuned deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)

The wrapper accepts `DataZoneStandard` and `Developer`, but its `Developer` deployment value is **UNVERIFIED in our test subscription**. The account catalog names that SKU `DeveloperTier`, which `create_deployment` currently rejects before sending a request ([catalog receipt](../evidence/lab05/v4-managed-compute.json), [wrapper implementation](../harness/fsi_ft/deploy.py)). A separate ARM probe sent `DeveloperTier` and received a model-specific rejection for untuned MAI-Code-1.1-Flash; it did not establish a working Developer deployment ([probe receipt](../evidence/lab04/base-developer-arm-error.json)). Training's `developerTier` value is a separate API field, described above.

For the required untuned `gpt-oss-20b` baseline, run the bounded [Managed Compute lifecycle](../labs/lab00/managed_base.py) to host the deployment, then the separate [Lab 0 evaluator](../labs/lab00/evaluate_managed.py) to score it. The [facilitator commands](facilitator/lab00-notes.md#managed-compute-lifecycle) start these as two durable jobs. Our test subscription rejected the untuned model's `GlobalStandard` request, so the workshop uses one A100 for that baseline ([V1 route check](../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026), plan decision D4 (internal build note omitted)). The OSS120B comparator above serves a separate evaluation role.

The CLI process gets the configured `AZURE_CONFIG_DIR` and an explicit subscription argument. It never changes the shared CLI default account. The wrapper refuses to replace an existing deployment with a different model, version, SKU, capacity or workshop tag. Polling accepts only `provisioningState="Succeeded"` as ready. A delete waits for absence before reporting `deleted`.

The shared `deploy_managed_compute` and `delete_managed_compute` extension points still raise `NotImplementedError` ([harness implementation](../harness/fsi_ft/deploy.py)). The model-specific [Lab 0 lifecycle](../labs/lab00/managed_base.py) supplies the checked OSS20B template, accelerator limit, ownership receipt and fixed cleanup deadline. It hosted the deployment while [evaluate_managed.py](../labs/lab00/evaluate_managed.py) scored the 300 rows, then confirmed deletion in our test subscription ([V1 completion](../evidence/CHECKS.md#v1-completion-and-tuned-metadata-11-december-2026), [lifecycle receipt](../evidence/lab00/managed-base-deployment.json)).

To reuse the lifecycle helper outside Lab 0, supply that lab's `--name`, `--owner-task`, `--receipt` and `--public-receipt`. Keep those values consistent for `run`, `status` and `delete`, and use the lab's matching evaluator. The Lab 0 evaluator uses its own frozen data and deployment identity ([lifecycle options](../labs/lab00/managed_base.py), [Lab 0 evaluator](../labs/lab00/evaluate_managed.py), [facilitator commands](facilitator/lab00-notes.md#managed-compute-lifecycle)). Other model templates and adapter configurations require their own checked recipe. [Managed Compute deployment guide](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)

## Chat response diagnostics

New chat results include optional `response_diagnostics` alongside the scored
`output`. It retains the selected choice's finish reason and index, exposed
reasoning or refusal text, and allowlisted numeric token-usage details. These
fields help investigate empty answers without treating reasoning text as the
final answer. Fields absent from the service stay absent. The adapter does not
save the complete response, authorization headers, endpoints or arbitrary extra
fields ([adapter](../harness/fsi_ft/clients.py),
[offline contract tests](../harness/tests/test_config_clients.py)).

Lab 0's chat cache at `outputs/lab00/responses/<key>/*.json` serializes this result.
Cache keys and frozen evaluation rows are unchanged. Old entries remain readable and are reused without new inference;
they do not gain missing diagnostics retroactively. Lab 0's original J158 cache
therefore cannot explain its 36 empty answers. Its cause remains **UNVERIFIED**.
All 44 invalid answers remain in the full 300-item score
([cache implementation](../labs/lab00/run_cloud.py),
[original failure breakdown](../evidence/lab00/output-failures.json)).

Diagnostic text may contain model-generated content from the task. It remains
in the ignored local response cache. Inspect and redact it before publishing a
receipt. Do not use diagnostics to discard, replace or selectively rerun failed
answers from a frozen evaluation ([evaluation contract](../harness/EVALUATION.md)).

## Resource cleanup

The registry format is:

```text
| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-lab0-base-demo | deployment | <ISO timestamp> | LAB0 | <ISO timestamp> | active |
```

`record_resource` appends this receipt with a default delete-by time 24 hours later. Prefer the lab's explicit deadline. `cleanup(settings)` only lists proposed actions. `cleanup(settings, execute=True)` acts on exact recorded identifiers. An optional `names` list narrows the selection.

Deployment deletion requires an `fsi-<lab>-<purpose>-<short-id>` name and the live workshop tag. An exact deployment-specific `DeploymentNotFound` ARM code confirms absence. A generic `NotFound` or `ResourceNotFound` from a child GET requires a successful deployment inventory of the same configured account, including every page, with the requested name absent. A generic status number or missing parent resource alone never proves deletion. Failed or malformed inventory, or a name still present, leaves cleanup unconfirmed. Parent-resource, resource-group and subscription errors raise immediately. This distinction follows the read-only observation in our test subscription recorded in [verification receipts](../evidence/CHECKS.md).

Jobs use their `ftjob-` IDs and uploaded files use their `file-` IDs. Unknown types, incomplete receipts and non-workshop deployment names are reported for manual cleanup. Cleanup processes jobs, then deployments, then files. Missing files or jobs reported by the SDK are marked `already_absent`. A cancellation request remains pending until the service confirms cancellation. Files are deferred while any registry job remains active, even if a name filter excluded it, because the registry does not record file dependencies. A completed job is marked `terminal`; its model artifact is not described as deleted. Managed Compute and model-artifact deletion remain the owning lab's responsibility.

## Sources

- Workshop deployment decision D4 (internal build note omitted)
- [V1 base-route check](../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026) and [V1 completion](../evidence/CHECKS.md#v1-completion-and-tuned-metadata-11-december-2026)
- [Lab 0 serverless base comparator](../evidence/lab00/oss120b-deploy.json) and [tuned deployment](../evidence/lab00/tuned-deploy.json)
- [Lab 0 Managed Compute lifecycle](../labs/lab00/managed_base.py) and [receipt](../evidence/lab00/managed-base-deployment.json)
- [Lab 0 Managed Compute evaluator](../labs/lab00/evaluate_managed.py) and [facilitator commands](facilitator/lab00-notes.md#managed-compute-lifecycle)
- [Deployment SKU catalog from our test subscription](../evidence/lab05/v4-managed-compute.json) and [DeveloperTier deployment probe](../evidence/lab04/base-developer-arm-error.json)
- [MAI Python-grader RFT admission and cancellation](../evidence/lab04/v3-developer-tier-wire.json)
- [Chat response diagnostics implementation](../harness/fsi_ft/clients.py) and [offline tests](../harness/tests/test_config_clients.py)
- [Lab 0 original output-failure evidence](../evidence/lab00/output-failures.json)
- [Microsoft Learn: API version lifecycle and Entra client](https://learn.microsoft.com/azure/foundry/openai/api-version-lifecycle#code-changes)
- [Microsoft Learn: SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Microsoft Learn: RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Microsoft Learn: v1 fine-tuning API](https://learn.microsoft.com/rest/api/microsoft-foundry/azureopenai/fine-tuning)
- [Microsoft Learn: training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)
- [ARM deployment API](https://learn.microsoft.com/rest/api/cognitiveservices/accountmanagement/deployments/create-or-update?view=rest-cognitiveservices-accountmanagement-2024-10-01)
- [Checked ARM deployment schema, 2025-06-01](https://learn.microsoft.com/azure/templates/microsoft.cognitiveservices/2025-06-01/accounts/deployments)
- [Microsoft Learn: deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
- [Microsoft Learn: deploy a tuned model](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Microsoft Learn: Managed Compute deployment](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Pinned reference: SFT submission](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/sft_submission.py)
- [Pinned reference: MAI RFT recipe](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair/README.md)
