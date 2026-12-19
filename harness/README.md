# fsi_ft harness

Install and authenticate using [Module 0](../setup/README.md). Run commands from the
repository root. These examples use the active virtual environment's `python`;
on Windows you can replace it with `.\.venv\Scripts\python.exe`.

The package uses Microsoft Entra authentication and the OpenAI-compatible v1 API.
It never reads an API key ([verified client contract](../docs/HARNESS_API.md#authentication-and-versions)).
Current deployment and training API shapes, sources and limits are recorded in
[`HARNESS_API.md`](../docs/HARNESS_API.md). Paid mutation paths were tested with
mocks and are **UNVERIFIED: not yet run live**. The later labs will test them.

## Readiness and offline checks

```powershell
python -m fsi_ft check-env
python -m pytest harness/tests -q
python -m fsi_ft evidence --config harness/tests/fixtures/evidence/config.json --output evidence/fixture
```

The last command needs no `.env` or cloud connection. Its output is labelled
fixture evidence. It is not a result from a model. The evidence contract comes
from plan section 7 (internal build note omitted).

## CLI reference

Before a paid command, record its USD estimate in [`SPEND.md`](../evidence/SPEND.md).
Follow the project spend limits (internal build note omitted).
Creation commands record identifiers in [`RESOURCES.md`](../evidence/RESOURCES.md)
before they wait for processing. Set `--owner-task` to your lab ID, such as `LAB0`.

| Command | Purpose |
|---|---|
| `check-env [--model gpt-oss-20b] [--output report.json]` | Read-only authentication, project, deployments, catalog and quota inventory |
| `deploy-base --name NAME --model-version VERSION [--model MODEL] [--sku SKU] [--owner-task TASK]` | Create and wait for a base or tuned deployment |
| `sft submit --training-file train.jsonl --validation-file val.jsonl --execute --approve-billable [--model MODEL] [--training-type global] [--hyperparameters params.json] [--suffix NAME] [--owner-task TASK] [--journal-dir DIRECTORY]` | Validate, check split leakage, upload and submit SFT |
| `rft submit --training-file train.jsonl --model MODEL --grader grader.json --execute --approve-billable [--validation-file val.jsonl] [--training-type developer] [--journal-dir DIRECTORY]` | Submit RFT using a model-compatible grader |
| `sft status JOB_ID [--wait --timeout 3600]` | Read status or wait with a timeout; also available under `rft` |
| `sft events JOB_ID` / `sft checkpoints JOB_ID` | Read training telemetry and checkpoints |
| `sft results JOB_ID --output outputs/results` | Download result files |
| `sft cancel JOB_ID` | Request cancellation; check the returned status |
| `eval ...` | Evaluate a frozen test set; full example below |
| `evidence --config CONFIG --output DIRECTORY` | Build all before/after artifacts offline |
| `hillclimb --config CONFIG --output DIRECTORY [--root .]` | Verify frozen development measurements, evaluate gates and append an experiment ledger offline |
| `hillclimb-policy --contract CONTRACT --config POLICY --output DIRECTORY [--root .]` | Freeze metadata slices, metric, thresholds, SLA and escalation applicability before measuring candidates |
| `hillclimb --stage baseline --config CONFIG --output DIRECTORY [--root .]` | Record baseline or current-incumbent headroom before training, without a candidate |
| `cleanup [--name NAME] [--execute]` | Preview recorded cleanup actions; explicit execute enables deletion |

`--env-file PATH` is a global option and goes before the subcommand. Names created
by this workshop follow `fsi-<lab>-<purpose>-<short-id>`. Deployment SKUs and training
types are distinct parameters. Supported combinations vary by model; verify them
against the [documented contracts and sources](../docs/HARNESS_API.md).

Training submission requires both billable flags before authentication or upload.
The facilitator supplies approval for a workshop delivery. See the
[hill-climb API guide](../docs/HILLCLIMB_API.md) for the five splits, gate definitions,
ledger, sealed-final lock and historical chart commands.

Example deployment command, after replacing the catalog version:

```powershell
python -m fsi_ft deploy-base --name fsi-lab0-base-demo --model gpt-oss-20b --model-version '<catalog-version>' --sku GlobalStandard --owner-task LAB0
```

## Data contracts

SFT training records use `messages` ending in the desired assistant response.
RFT records end at the prompt and carry the grader's reference fields at the top
level ([SFT and RFT sources](../docs/HARNESS_API.md)). Helpers:

```python
from fsi_ft.data import sft_record, rft_record, write_jsonl, validate_jsonl, validate_split_isolation

write_jsonl("outputs/train.jsonl", [sft_record("A fictional transfer is delayed.", "TRANSFER_DELAY")])
validate_jsonl("outputs/train.jsonl").require_valid()
# For RFT, specify the keys your grader actually reads:
# validate_jsonl("outputs/rft.jsonl", kind="rft", required_keys=["reference_answer"]).require_valid()
# validate_split_isolation({"train": "train.jsonl", "validation": "val.jsonl", "test": "test.jsonl"})
```

The one-record example illustrates the local schema, not a service training-size
requirement. Validation checks syntax, schemas, duplicate inputs, exact split
leakage and likely secrets. It does not detect every secret or semantic paraphrase.
Use a source/group ID with `validate_split_isolation(..., key="source_id")` when
several records derive from one source. See [NOTICE](../NOTICE) for MIT attribution.

Evaluation uses a separate, simple JSONL contract:

```json
{"id":"test-001","input":"A fictional transfer is delayed.","gold":"TRANSFER_DELAY"}
```

`gold` is a label for classification, an object for extraction, and an expected
reference for code. Code records also carry a `tests` string of Python assertions.
Gold answers and tests are never included in the chat request. Use a UTF-8 prompt
file and a JSON label list. Freeze both before comparing models:

```powershell
python -m fsi_ft eval --deployment fsi-lab0-base-demo --data outputs/test.jsonl --dataset-type benchmark --prompt outputs/prompt.txt --labels outputs/labels.json --model-id gpt-oss-20b --model-version '<base-version>' --base-model-id gpt-oss-20b --base-model-version '<base-version>' --concurrency 4 --output outputs/base.json
```

Repeat with the tuned deployment, its actual model ID/version, and the same
base-model lineage. Choose `--kind extraction --fields outputs/fields.json` for
extraction or `--kind code` for code. Requests have bounded concurrency, timeout
and retries. A request failure aborts the run instead of silently scoring a subset.
Declare the actual data provenance with `--dataset-type benchmark`, `synthetic`
or `realistic`; do not label authored synthetic examples as a public benchmark.

Costs stay **unavailable** until you provide dated rates. Use
`--prices harness/prices.json --price-key KEY` with an entry whose `source`, `as_of`,
`input_per_million`, `output_per_million` and `hosting_per_hour` are verified.
The included fixture rates are illustrative. The live model rates are deliberately
null. See [the prices file](prices.json) and [cost-management guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management).

## Metrics and evidence

Classification includes accuracy, macro-F1, invalid-label rate and per-class recall.
Extraction counts exact field/value matches, invalid JSON, missing values and
invented fields. `UNKNOWN` and null abstain from field assertions. A wrong asserted
value counts as both a false positive and a false negative.

Use `calibrate_threshold(..., labels=frozen_labels)` only on a separate validation
set. Supply the full allowed label list, including labels absent from that split.
Freeze that threshold
before measuring accepted share and precision on test data. An empirical precision
target is not a guarantee about future cases. Never choose the threshold using the
same frozen test results you report.

The CLI accepts `--abstention calibration.json` with the threshold, target precision,
calibration hash and item count. That mode expects JSON responses containing `label`
and `confidence`. See [evaluation contracts](EVALUATION.md) for the exact schema.

The local code runner supports workshop-authored pure Python functions in a
restricted subprocess with a timeout and a cleared environment. It is not an OS
security boundary for hostile code. POSIX also has CPU and memory limits; Windows
has a timeout without a memory limit. Use a disposable isolated VM or container
for untrusted code. Only assertion-based tests are supported; pytest tests must
be adapted or run in that separate environment.

Copy the fixture [`config.json`](tests/fixtures/evidence/config.json), replacing its
base/tuned run paths and metadata. Config paths are relative to the config file.
Supply comparators, training telemetry, job IDs, hyperparameters, grader, training
cost and data hashes. Synthetic live evaluations also require a paired realistic
set. Both runs must have matching input hashes, prompt, inference options, task
schema and base-model lineage. Missing curves and unavailable prices stay labelled
as unavailable. No results are inferred.

The generated scorecards report paired 95% bootstrap intervals and exact McNemar
for paired classification correctness. An interval crossing zero yields “no
significant difference”; a significant decrease is a regression for metrics where
higher is better. Intervals for multiple metrics are exploratory. Correlated
records need group-aware evaluation beyond the item bootstrap in this harness.

## Recovery and cleanup

Uploads and jobs save local receipts in ignored `outputs/submissions`. Repeating
the same command reuses the saved file and job IDs. It returns the submission
receipt; use `sft status JOB_ID` or `rft status JOB_ID` to read the current job state.
A confirmed rejection, such as an access or quota error, can be retried after you
fix its cause. An authentication failure before the request is sent can also be
retried. A timeout, connection loss, HTTP 408 or server error has an uncertain
outcome and is never automatically repeated. Reconcile pending receipts using the
[recovery instructions](../docs/HARNESS_API.md#monitoring-receipts-and-recovery).

To keep an experiment's upload and job receipts together, use `--journal-dir`:

```powershell
python -m fsi_ft sft submit --training-file outputs/train.jsonl --validation-file outputs/validation.jsonl --owner-task LAB0 --journal-dir outputs/submissions/lab0-run-01 --execute --approve-billable
```

Repeat that exact command to resume. After checking the previous job's state and
recording the new spend estimate, choose a different directory such as
`outputs/submissions/lab0-run-02` for an intentional new experiment, including a
new job after a failed training run. This creates fresh uploads and a fresh job.
Never switch directories to bypass an unresolved pending request. RFT supports
the same option. Without the option, the request contents select the receipt path.
Keep receipts until all related resources have been cleaned up.

You can close the terminal during training. Save the job ID and check it again
with `status`; `status --wait --timeout 3600` bounds each monitoring session.

```powershell
python -m fsi_ft cleanup --name fsi-lab0-base-demo
python -m fsi_ft cleanup --name fsi-lab0-base-demo --execute
```

Cleanup only acts on recorded resources. Deployment deletion also checks the live
workshop tag. It does not delete the shared existing comparison deployment.
Cleanup handles jobs first, deployments second, and files last. Files wait until
all recorded jobs are terminal, including jobs excluded by a `--name` filter.
If cancellation is still pending, run cleanup again after checking job status.
`cleanup` does not cover Managed Compute: the old `deploy_managed_compute`
extension points still raise `NotImplementedError`. Use the Managed Compute
serving modules below instead.

## Managed Compute serving (V2 HC-2)

One LoRA-enabled target serves the untuned base and up to eight adapters
([LoRA on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute),
[adapter limits](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)).
Call the target's name for the base and an adapter deployment's name for a tuned
model. Three modules cover the lifecycle, the scoring and the safety check:

| Module | What it does |
|---|---|
| [`managed.py`](fsi_ft/managed.py) | `ServingPlan` fixes the target, template, pinned base model, adapters, owner task, lifetime and budget before any request. `ManagedServing` creates the target with `NoAutoUpgrade`, creates and lists adapters, waits, and tears down adapters first and then the target, confirming each is gone. It writes one sanitized receipt and records both in `evidence/RESOURCES.md`. Routes: SDK `azure-mgmt-cognitiveservices` 15.1.0b1, or ARM REST as the fallback. `write_serving_md` writes `serving.md` |
| [`same_serving.py`](fsi_ft/same_serving.py) | Calls the base and each tuned arm over Chat Completions, one call at a time, with per-arm settings such as `reasoning_effort`. Each row records the score, usage, latency and any error. The echoed `model` field is never checked, because the service returns the base model or an `rp-<hash>` name (PLAN V2.6 (internal build note omitted)) |
| [`content_safety.py`](fsi_ft/content_safety.py) | Managed Compute has no built-in content filter ([overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)), so the scorer calls Azure AI Content Safety on every user input (harm categories and Prompt Shields) and every output, with an Entra token on the Foundry account endpoint ([text quickstart](https://learn.microsoft.com/azure/ai-services/content-safety/quickstart-text)). A failed check is recorded as an error, never as a pass |

The guards follow the earlier managed helpers:

- The plan's estimate (GPUs x USD per GPU-hour x lifetime) must fit its budget.
- The owner is a workshop task ID.
- A target that exists without this plan's receipt is never reused or deleted. Teardown deletes only a target whose model, template and creation time match the receipt, and only adapters attached to that target. An adapter is reused only if this receipt created it and it serves the planned source model.
- Delete-by is fixed when the create is sent and is never extended on resume.
- A `finally` teardown runs on any ordinary failure, and an optional `guard` process deletes everything 10 minutes after delete-by.
- Creating anything billable needs `--execute --approve-billable` (gate G7).

```powershell
python -m fsi_ft.managed plan --plan evidence/v2/hc2/plan.json --receipt outputs/hc2/lifecycle.json
python labs/lab05/hc2_dry_run.py --execute --approve-billable
python -m fsi_ft.managed status --plan evidence/v2/hc2/plan.json --receipt evidence/v2/hc2/lifecycle.json
python -m fsi_ft.managed teardown --plan evidence/v2/hc2/plan.json --receipt evidence/v2/hc2/lifecycle.json
```

`plan` and `status` are read-only, and `teardown` only deletes, so none of them
needs approval. [`labs/lab05/hc2_dry_run.py`](../labs/lab05/hc2_dry_run.py) is the
end-to-end run: create, smoke test, score, Content Safety, teardown, `serving.md`.
Its evidence is in [`evidence/v2/hc2/`](../evidence/v2/hc2/).

## Hill-climb companion skill

[`skills/fsi-hillclimb`](skills/fsi-hillclimb/SKILL.md) is an agent skill that
walks a hill climb (R0 to R5 and a sealed final) on this harness, one approved
step at a time. Its only billable action is `climb.py train`, which wraps the
harness submit in `run_training` and needs `--execute --approve-billable`. The
Managed Compute and hosted-agent lanes are marked pending until HC-2 and HC-6
ship. Install it where your coding agent discovers skills, then rehearse offline
with simulated scores:

```powershell
python harness/skills/fsi-hillclimb/scripts/climb.py install --target .
python harness/skills/fsi-hillclimb/scripts/climb.py dry-run --use-case uc2-b --output outputs/hillclimb/uc2-b-dry-run
```

See the skill's [install guide](skills/fsi-hillclimb/README.md) and
[hill-climb API](../docs/HILLCLIMB_API.md).

## Sources

- Workshop plan and evidence standard (internal build note omitted)
- [Verified API shapes and primary sources](../docs/HARNESS_API.md)
- [Pinned reference and MIT attribution](../NOTICE)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- [Adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Content Safety text quickstart](https://learn.microsoft.com/azure/ai-services/content-safety/quickstart-text)
- [Content Safety harm categories](https://learn.microsoft.com/azure/ai-services/content-safety/concepts/harm-categories)
- [Prompt Shields](https://learn.microsoft.com/azure/ai-services/content-safety/concepts/jailbreak-detection)
