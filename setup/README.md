# Module 0: setup and readiness

Allow 60 to 90 minutes. Start at the repository root in PowerShell. You need
Python 3.12 or later (tested on 3.14), Git, Azure CLI and access to your team's
Microsoft Foundry project. The Python requirement is in
[`pyproject.toml`](../harness/pyproject.toml), and the tested environment is recorded in
[`requirements.txt`](requirements.txt). This module uses an existing project.
It does not create a cloud resource.

If this folder contains `CUSTOMER-COPY.json`, first follow the
[customer-copy restore instructions](../README.md#prepare-the-delivered-folder).
Restore has its own encoder requirement and makes the archived source,
requirements and evidence files available before this module.

## 1. Check the project, roles and region

**Do this.** Ask your facilitator for the project endpoint, resource endpoint, region,
subscription, resource group and existing comparison deployment. Open the project
in the Microsoft Foundry portal. Ask the project administrator to confirm these
assignments for your user:

- At the Microsoft Foundry resource scope, either **Foundry Owner** alone, or
  **Foundry User** plus **Foundry Account Owner**. Fine-tuning needs both permission
  types: working with model data (data plane) and managing resources (control plane).
  Deployment uses control-plane permissions. See
  [fine-tuning access requirements](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#notes-and-limitations).
- At the subscription scope, **Cognitive Services Usages Reader** for the readiness
  check's quota lookup. An existing subscription-level role that includes
  `Microsoft.CognitiveServices/locations/usages/read` also works. Roles assigned only
  to a resource group, resource or project do not grant this subscription-level
  access. See [quota and usage access](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information).

Some portal views still use the previous names: **Azure AI User**, **Azure AI Owner**
and **Azure AI Account Owner**, respectively, for Foundry User, Foundry Owner and
Foundry Account Owner. See the [role rename note](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#minimum-role-assignments-to-get-started).

Check that your model, project region and training type form a supported combination,
then review the quota for that choice with the facilitator before submitting a job.
See the [supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models),
[training regions](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-global-training-regions)
and [quota guidance](https://learn.microsoft.com/azure/foundry/openai/quotas-limits).
The workshop default is `gpt-oss-20b`, as agreed in the plan (internal build note omitted).

**You should see.** A project you can open, a supported region and training type,
and the resource-level and subscription-level role assignments.

**What just happened.** You checked which actions your identity may perform. Model
availability depends on the supported model and training type; consult the
[supported-model table](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models).

**If it goes wrong.** Give the facilitator the failed action and error code. Ask the
project administrator to check the role at the correct scope using the
[access-check instructions](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).
If `quota_inventory` fails with HTTP 403, ask for **Cognitive Services Usages Reader**
at the subscription scope, or confirmation of an equivalent existing permission.
A project-level role is insufficient for this check. See
[quota and usage access](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information).
Do not paste access tokens or account details into an issue.

## 2. Create a Python environment

**Do this.** Clone the repository URL supplied by your facilitator, open its folder,
and run:

```powershell
git clone '<repository-url>' fsi-finetuning-workshop
cd fsi-finetuning-workshop
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r setup/requirements.txt
.\.venv\Scripts\python.exe -m pip install -e harness --no-deps
```

The tested interpreter and exact dependency versions are recorded in
[`requirements.txt`](requirements.txt). A virtual environment keeps this project's
packages separate from other Python work ([Python venv documentation](https://docs.python.org/3/library/venv.html)).
The pinned setup includes JupyterLab and its Python kernel for the later notebooks.
You can verify the kernel with `.\.venv\Scripts\python.exe setup/check_notebook.py`.

**You should see.** Python 3.12 or later, successful package installation and a
`.venv` directory.

**What just happened.** You installed `fsi_ft` from the local `harness` folder.
The labs check SHA-256 hashes of frozen files byte for byte. The repository's
`.gitattributes` file keeps those files' line endings fixed, so a normal clone with
Git for Windows defaults passes the checks
([Git `core.autocrlf`](https://git-scm.com/docs/git-config#Documentation/git-config.txt-coreautocrlf)).
The examples use its Python executable directly, so shell activation is optional.

**If it goes wrong.** If a later check reports that a file does not match its frozen
manifest or hash, the clone changed line endings. Tell your facilitator, and use
the saved evidence for that lab. Check that you are in the repository root and that Python is
on PATH. Keep the installation error for your facilitator. Use the pinned versions
before trying a package upgrade.

## 3. Fill in local connection settings

**Do this.** Copy the placeholder file and edit your copy:

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.template .env }
notepad .env
```

If you already have `.env`, edit it without replacing it. Fill every placeholder.
`FRONTIER_DEPLOYMENT` is the existing comparison deployment. `AZURE_CONFIG_DIR` is
optional; use the CLI profile your facilitator specifies. `.env` is git-ignored.
Do not add API keys. This harness always uses Microsoft Entra credentials through
[`DefaultAzureCredential`](https://learn.microsoft.com/python/api/azure-identity/azure.identity.defaultazurecredential).

**You should see.** Your local `.env` has values, while `.env.template` still has
placeholders. `git status --short` does not list `.env`.

**What just happened.** You connected the harness to one project. Process environment
variables override `.env` values. `AZURE_CONFIG_DIR` selects the CLI configuration
directory ([Azure CLI configuration](https://learn.microsoft.com/cli/azure/azure-cli-configuration)).

**If it goes wrong.** Compare the values with the project overview. Remove angle
brackets around values. Keep connection details in `.env`, not in notebooks or commits.

## 4. Sign in and check readiness

**Do this.** Reuse your existing Azure sign-in if it is for this project. Otherwise,
sign in to the tenant your facilitator provided. If a separate CLI profile was
specified, set it in this shell before signing in:

```powershell
# Optional, only when your facilitator provided a separate profile:
$env:AZURE_CONFIG_DIR = '<your-profile-directory>'
az login --tenant '<your-tenant-id>'
.\.venv\Scripts\python.exe setup/check_env.py
```

Replace the placeholders before running `az login`. See the
[Azure CLI sign-in instructions](https://learn.microsoft.com/cli/azure/authenticate-azure-cli-interactively).

**You should see.** A JSON report with `ok: true`, successful authentication, project
and inventory checks, and the configured deployment. It also lists model quota
entries. Read `quota_note`: a successful inventory read does not prove that a
training submission will be admitted. Training admission is deliberately untested
by this command. Review the [quota and limits page](https://learn.microsoft.com/azure/foundry/openai/quotas-limits)
with the facilitator before submitting a job.

**What just happened.** The harness made read-only checks. No training job or
deployment was created. It does not print credentials or tenant/subscription IDs.

**If it goes wrong.** A failed authentication check means the sign-in or credential
chain needs attention. For HTTP 403 on `quota_inventory`, check the subscription-level
**Cognitive Services Usages Reader** assignment from step 1. For other HTTP 403
errors, check the resource-level roles. See the
[Microsoft Foundry access requirements](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).
A missing model or quota entry needs the facilitator's review against the current
[model table](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)
and [quota guidance](https://learn.microsoft.com/azure/foundry/openai/quotas-limits).

## 5. Build the example evidence pack offline

**Do this.** Run this one command from the repository root:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft evidence --config harness/tests/fixtures/evidence/config.json --output evidence/fixture
```

Open `evidence/fixture/scorecard.html` and `examples.md`. These numbers are labelled
**fixture** throughout. They are invented test cases for checking the harness and
are not model results. The required pack is defined in plan section 7 (internal build note omitted).

**You should see.** A scorecard, charts, examples, training plot, cost/latency note
and manifest. The manifest identifies the test data and both model runs.

**What just happened.** A **frozen test set** is a fixed set of evaluation items.
A **paired difference** compares both models on each same item. A 95% bootstrap
**confidence interval** describes uncertainty under resampling of those pairs.
The harness says “no significant difference” when the interval includes zero.
These terms and decision rules are specified in the workshop plan (internal build note omitted).

**If it goes wrong.** Check the input paths and installation. For a real comparison,
different item IDs, prompts, gold answers or base-model versions are rejected.
Do not edit a manifest to bypass that check.

## 6. Check the CLI and tests

**Do this.** Run:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft --help
.\.venv\Scripts\python.exe -m pytest harness/tests -q
```

**You should see.** Command help and passing offline tests. See the
[harness CLI guide](../harness/README.md) before any cloud mutation.

**What just happened.** You checked local data, metric, statistics, evidence and
client contracts. The tests do not submit training jobs or create deployments.

**If it goes wrong.** Save the failing test name and traceback. Run with the pinned
requirements before comparing results with the facilitator.

## 7. Clean up and self-check

**Do this.** Preview the recorded resources:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft cleanup
```

Only use `--execute` after you have finished using the resources listed for your
work. This module creates no cloud resources. Later labs record resources in
[`evidence/RESOURCES.md`](../evidence/RESOURCES.md).

**You should see.** A dry-run action list, or an empty list.

**What just happened.** You checked the cleanup ledger without deleting anything.

**If it goes wrong.** Confirm the ledger belongs to your project. Read the
[cleanup contract](../docs/HARNESS_API.md) before changing its entries.

Self-check: Why keep the same test set and prompt? Why does a quota inventory read
not guarantee a training slot? Why are fixture scores unsuitable for a model claim?

Next, read [M1: when to fine-tune](../docs/concepts/01-when-to-fine-tune.md).

## Sources

- Workshop plan (internal build note omitted)
- [Microsoft Foundry RBAC](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry)
- [Subscription-level quota and usage access](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information)
- [Fine-tuning overview and models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
- [Quotas and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits)
- [DefaultAzureCredential](https://learn.microsoft.com/python/api/azure-identity/azure.identity.defaultazurecredential)
- [Azure CLI configuration](https://learn.microsoft.com/cli/azure/azure-cli-configuration)
- [Azure CLI sign-in](https://learn.microsoft.com/cli/azure/authenticate-azure-cli-interactively)
- [Python venv](https://docs.python.org/3/library/venv.html)
