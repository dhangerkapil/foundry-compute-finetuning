# Lab 5: serving choices

Allow 60 minutes. Both workshop tracks use this lab. Training a model is only half
the decision. You also choose **how to serve it**, and that choice sets most of the
running cost. In this lab you call a deployment with no fine-tuning, see what a
Developer deployment is for, compare per-token and per-GPU-hour billing with a
break-even calculator, and check your Managed Compute quota.

This lab is the hands-on companion to
[MC-3, operations and economics](../managed-compute/mc-03-operations-economics.md),
which explains the dated GPU meters, the break-even arithmetic and the
quality-against-cost chart in Learn-then-Do form. The sizing worksheet is in
[M2, the customization stack](../concepts/m2-customization-stack.md#8-sizing-and-break-even-worksheet).

Microsoft Foundry serves fine-tuned models in two ways
([deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#deployment-options)):

- **Serverless.** Foundry runs the model for you. You pay per input and output
  token. A tuned model on Standard, Data Zone Standard or Global Standard also pays
  an hourly hosting fee while it is deployed
  ([deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#deployment-options),
  [cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
- **Managed Compute.** Dedicated GPUs run an open-weight base model, plus optional
  LoRA adapters (preview). You pay per GPU per hour, whether or not you send traffic
  ([Managed Compute billing](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#billing-quota-and-deployment-scopes)).

**Recorded results, 11 December 2026 (East US 2 build project):**

- The untuned `gpt-oss-120b` serverless deployment answered three test messages.
  The three calls used 355 input and 328 output tokens, an estimated USD 0.00025
  ([call receipt](../../evidence/lab05/base-call.json)).
- Check V4 found Global Managed Compute quota of 8 GPUs for each of A100, H100,
  H200 and MI300X. One A100 was in use by another lab. US Data Zone quota was 0
  for every GPU type ([V4 receipt](../../evidence/lab05/v4-managed-compute.json)).
- The `gpt-oss-120b` LoRA adapter route **ran once, as a demonstration only**. A
  10-step partial checkpoint from a cancelled reinforcement fine-tuning job was
  served as an adapter on a LoRA-enabled target, called once, and deleted with
  its target ([lifecycle receipt](../../evidence/lab05/lora-demo/lifecycle.json)).
  Step 6 explains the route.

| Part | Files |
|---|---|
| Notebook | [lab05_serving_choices.ipynb](../../labs/lab05/lab05_serving_choices.ipynb) |
| Calculator | [serving_costs.py](../../labs/lab05/serving_costs.py) |
| Code call | [call_base.py](../../labs/lab05/call_base.py) |
| Quota check | [check_v4.py](../../labs/lab05/check_v4.py) |
| Adapter check | [check_adapter_source.py](../../labs/lab05/check_adapter_source.py) |
| Portal captures | [docs/images/lab05](../images/lab05/README.md) |

## Learn

### Why this matters in financial services

Serving runs every day after training ends, so it usually sets the running
cost. Some firms also need data to stay in a region. The serving choice
therefore affects both the budget and the data-residency case.

### How the two serving routes work

```mermaid
flowchart LR
  M[Base or tuned model] --> Q{Serving route}
  Q -->|per token| S[Serverless<br/>Global Standard or Developer]
  Q -->|per GPU-hour| MC[Managed Compute<br/>dedicated GPUs]
  S --> SC[Cost = items x token cost<br/>plus hosting hours for a tuned model]
  MC --> MCC[Cost = GPUs x instances<br/>x hours running x rate]
  MC --> L[Optional LoRA target<br/>adapters share its GPUs]
  SC --> BE[Break-even volume<br/>serving_costs.py]
  MCC --> BE
```

The formulas are `serverless_cost()`, `developer_cost()`,
`managed_compute_cost()` and `break_even_items()` in
[labs/lab05/serving_costs.py](../../labs/lab05/serving_costs.py).

### Design choices and trade-offs

- **Serverless at workshop volumes.** Rejected: one dedicated A100, because it
  costs USD 2,883.50 for a 730-hour month, and serverless stays cheaper below
  about 17.8 million items a month at the default inputs.
- **Developer deployment for a one-off evaluation where supported.** Rejected:
  a Global Standard tuned deployment for that day, because its USD 7.20 hosting
  fee is most of the cost. Developer is also rejected for an MVP, because it is
  deleted after 24 hours and has no SLA.
- **Read-only quota and adapter checks before any deployment.** Rejected:
  deploying to find out, because Managed Compute bills from the moment it is
  deployed.
- **The LoRA route was shown with a partial checkpoint only.** Rejected: scoring
  it, because a 10-step checkpoint from a cancelled job supports no quality
  claim.

### What good looks like and how it is measured

Good means you can name the cheapest route for your volume from measured token
counts, state the break-even and its assumptions, confirm quota before
deploying, and finish with no deployment you created still running.

### Time and cost

Allow 60 minutes. The notebook reads saved receipts by default and costs
nothing. The recorded three-call test cost an estimated USD 0.00025. The
maintainer's LoRA demonstration cost about USD 7.32 of GPU time; you do not
rerun it ([spend ledger](../../evidence/SPEND.md)). Sources are listed at the
end of the page.

## Do

Each step names the notebook step, file and function it runs. Use the
[Lab 5 notebook](../../labs/lab05/lab05_serving_choices.ipynb) throughout.

### 1. Open the notebook from a clean environment

**Do this.** From the repository root, create the environment and install the
pinned packages, as in [Module 0](../../setup/README.md):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r setup/requirements.txt
.\.venv\Scripts\python.exe -m pip install -e harness --no-deps
.\.venv\Scripts\python.exe -m pytest labs/lab05/tests -q
```

Then open [labs/lab05/lab05_serving_choices.ipynb](../../labs/lab05/lab05_serving_choices.ipynb) with the `.venv` kernel and run
all cells. The notebook starts with `RUN_CLOUD = False`. It reads saved receipts
and makes no cloud call.

**You should see.** A last test line such as `53 passed`, with no `failed` or
`error` count. The number grows as tests are added. Each notebook cell prints a result.
The first cell prints the dated rates the calculator uses.

**What just happened.** You confirmed that the calculator and the quota-check
helpers work offline, before you touch Azure. These exact commands were run in a
new, empty environment on Python 3.14.8 on 11 December 2026: all tests passed and
all six code cells ran without error or cloud call
([clean environment receipt](../../evidence/lab05/clean-venv-validation.json)).

**If it goes wrong.** If `import serving_costs` fails, open the notebook from the
repository folder so its first cell can find `labs/lab05`. If a package is
missing, rerun the two `pip install` lines.

### 2. Find the deployment with no fine-tuning in the portal

A base model with no fine-tuning is your **before** picture. Lab 0 kept an untuned
`gpt-oss-120b` serverless deployment as its comparator. The untuned `gpt-oss-20b`
base cannot use serverless in this project: Microsoft Foundry rejected that request,
so Lab 0 served it on Managed Compute instead
([V1 check](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026),
[model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).

**Do this.** In the [Microsoft Foundry portal](https://ai.azure.com), select your
project. Select **Build**, then **Models**, then the **Deployments** tab. Stay on
**Serverless**. Select `fsi-lab00-oss120b-b77a`, or any untuned serverless
deployment in your project. Then select the **Managed-compute** tab.

**You should see.** On **Serverless**, the deployment, model `gpt-oss-120b`,
version 1, deployment type **Global Standard**, and a **Call this model** code
sample on the right.

![Build, Models, Deployments, Serverless tab. The untuned gpt-oss-120b deployment is selected; its type is Global Standard.](../images/lab05/01-deployments-serverless.png)

On **Managed-compute**, any GPU deployment, with its type, for example **Global
Managed Compute**, and its GPU type, for example `A100_80GB`.

![Build, Models, Deployments, Managed-compute tab. One gpt-oss-20b deployment on Global Managed Compute with A100_80GB.](../images/lab05/02-deployments-managed-compute.png)

**What just happened.** You saw both ways to serve a model with no fine-tuning.
Serverless bills per token. Managed Compute bills per GPU-hour from the moment it is
deployed ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#where-managed-compute-fits-in-foundry)).

**If it goes wrong.** If the serverless deployment is gone, the facilitator
deleted it after the build (its current delete-by time is in
[RESOURCES.md](../../evidence/RESOURCES.md)). Deploy `gpt-oss-120b` as **Global
Standard** from **Catalog**, or use the saved receipt in step 3.

### 3. Call it from code

**Do this.** Run `main()` in [labs/lab05/call_base.py](../../labs/lab05/call_base.py):

```powershell
.\.venv\Scripts\python.exe labs/lab05/call_base.py --deployment fsi-lab00-oss120b-b77a
```

Or set `RUN_CLOUD = True` in the notebook and run **Step 1. Call a deployment with no fine-tuning** again.

**You should see.** Three lines, one per message, each with an intent label and a
latency. Then a summary with token counts and an estimated cost. The recorded run
returned `card_payment_wrong_amount`, `card_arrival` and `top_up_by_bank_transfer`.
Its first call took 26 seconds and the others under half a second
([call receipt](../../evidence/lab05/base-call.json)).

**What just happened.** The script used the OpenAI client on the Foundry
`/openai/v1` endpoint with Microsoft Entra ID. The deployment name goes in the
`model` field. The same code calls a serverless deployment, a Managed Compute
deployment or a LoRA adapter deployment. Only the name changes
([endpoint routes](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#endpoint-routes),
[adapter inference](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#how-inference-selects-an-adapter)).
The billing does not stay the same. A Managed Compute or adapter deployment bills
GPU-hours for as long as it is deployed, not tokens
([Managed Compute billing](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#billing-quota-and-deployment-scopes),
[adapter billing](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#billing-quota-and-limits)).
So for any deployment other than the default, the script asks how it is billed:
add `--rate none` for Managed Compute or adapter deployments (the receipt then
gives no per-call price; use step 5 for GPU-hours), or `--rate base-oss120b-global`
or `--rate tuned-oss20b-global` for a serverless deployment of that model.
The script rewrites its receipt after every call, so a failure part way still
records the calls that were billed.
`gpt-oss` is a reasoning model, so the output tokens include reasoning. That is
why 3 short labels used 328 output tokens. The cost estimate uses dated retail
rates, not your invoice.

**If it goes wrong.** A `401` or `403` means your identity lacks the **Foundry
User** role on the account
([access control](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#access-control)).
A `404` means the deployment name is wrong or the deployment was deleted.
"--rate is required" means you named another deployment: add `--rate` as above.
One slow first call is normal; repeated slow calls are worth a note.

### 4. Developer deployment: cheap evaluation for 24 hours

A **Developer** deployment serves a fine-tuned model per token with **no hourly
hosting fee**. It is for evaluation only, lasts 24 hours and has no availability SLA
([deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#deployment-options)).

Use it when you want to score a new tuned model on your frozen test set before you
pay to host it. Do not use it for an MVP that people rely on, because it is deleted
after a day and has no SLA.

Check model support first. In the
[supported models table](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models),
the `gpt-4.1` family and `o4-mini` support Developer deployment. Tuned
`gpt-oss-20b`, `Qwen3-32B`, `Llama-3.3-70B-Instruct` and `MAI-Code-1.1-Flash` are
marked **Global Standard only**, and `gpt-4o` and `gpt-4o-mini` are marked as not
supporting Developer. So the workshop's tuned `gpt-oss-20b` models use Global
Standard. The project's model catalog lists a `DeveloperTier` SKU for
`gpt-oss-20b` version 11, which differs from the table. That route was not tested
and is **UNVERIFIED** ([V4 receipt](../../evidence/lab05/v4-managed-compute.json)).

**Do this.** Run notebook **Step 2. Developer deployment: what one evaluation
day costs**. It calls `developer_cost()` and `serverless_cost()` in
[labs/lab05/serving_costs.py](../../labs/lab05/serving_costs.py) and prices one evaluation run of 500 items, each
with 1,500 input and 150 output tokens, kept for one day.

**You should see.**

| Option | Tokens | Hosting for 24 h | Total |
|---|---:|---:|---:|
| Developer deployment | USD 0.075 | USD 0.00 | USD 0.075 |
| Global Standard tuned deployment | USD 0.075 | USD 7.20 | USD 7.275 |

These use the tuned `gpt-oss-20b` token rates and USD 0.30 hourly hosting fee
recorded on 10 December 2026 as an illustration
([rate card](../../evidence/lab00/prices.json),
[pricing](https://azure.microsoft.com/pricing/details/azure-openai/)).
Use your own model's rates.

**What just happened.** For a short evaluation, the hosting fee is most of the
cost. A Developer deployment removes it where the model supports it: tokens are
billed at the Global Standard rates, with no hourly hosting fee, and the deployment
is removed after 24 hours whatever its usage. Where Developer is not supported,
delete the tuned deployment as soon as scoring ends, because the hosting fee is
charged by the hour
([serverless pricing](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management#serverless)).

**If it goes wrong.** If **Developer** is missing from the deployment type list,
your model does not support it. Use Global Standard and a fixed delete-by time.

### 5. Compare the cost models and find the break-even

The two billing formulas:

- **Serverless:** items x (input tokens x input rate + output tokens x output rate),
  plus hours deployed x hosting fee for a tuned model
  ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
- **Managed Compute:** GPUs per instance x instances x hours running x hourly rate
  ([Managed Compute billing](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#billing-quota-and-deployment-scopes)).

The **break-even** is the monthly volume where the two cost the same. Below it,
serverless is cheaper. Above it, dedicated GPUs are cheaper, if one instance can
keep up with the traffic.

**Do this.** In notebook **Step 3. Cost models and break-even**, set `items_per_month`, `input_tokens` and
`output_tokens` to your team's numbers. The cell calls `compare()`,
`volume_table()` and `break_even_items()` in
[labs/lab05/serving_costs.py](../../labs/lab05/serving_costs.py). Take token counts from your own evidence
pack, not from a guess. Or run:

```powershell
.\.venv\Scripts\python.exe labs/lab05/serving_costs.py --items 100000 --input-tokens 1500 --output-tokens 150
```

**You should see.** For the default inputs, a month of 730 hours:

| Items per month | Tuned gpt-oss-20b, Global Standard | One A100, Global Managed Compute | Cheaper |
|---:|---:|---:|---|
| 10,000 | USD 220.50 | USD 2,883.50 | Serverless |
| 100,000 | USD 234.00 | USD 2,883.50 | Serverless |
| 1,000,000 | USD 369.00 | USD 2,883.50 | Serverless |
| 10,000,000 | USD 1,719.00 | USD 2,883.50 | Serverless |
| 20,000,000 | USD 3,219.00 | USD 2,883.50 | Managed Compute |

The break-even is about 17.8 million items a month. If the same one-A100
instance runs only 8 hours on 22 working days (176 hours), it costs USD 695.20.
The break-even then depends on how long the tuned serverless deployment stays
deployed, because its hosting fee is charged by the hour:

- Deployed for the same 176 hours (deleted each evening, redeployed each morning):
  about 4.3 million items.
- Deployed all month (730 hours, USD 219 of hosting): about 3.2 million items.

The calculator's `serverless_hours` input (`--serverless-hours` on the command
line) sets this. A larger model that needs two GPUs per instance, such as the
`gpt-oss-120b` 2 x A100 template in step 6, doubles the GPU cost (USD 1,390.40 for
176 hours). Compare it only with that model's own serving price, not with
`gpt-oss-20b`'s.

The rates are dated retail estimates for East US 2 from 10 December 2026: tuned
`gpt-oss-20b` at USD 0.07 and 0.30 per million input and output tokens, plus
USD 0.30 an hour hosting; A100 at USD 3.95 per GPU-hour, H100 and MI300X at
USD 7.91, H200 at USD 9.10. The Data Zone Managed Compute column was 10% higher
([rate card](../../evidence/lab00/prices.json),
[rate research](../../evidence/lab00/research.md),
[Foundry Models pricing](https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/)).
The portal's deployment form showed the same A100 rate on 11 December 2026
([wizard capture](../images/lab05/03-managed-compute-120b-wizard.png)).

**What just happened.** At workshop volumes, per-token serving is far cheaper,
because a GPU costs the same idle or busy. Dedicated GPUs pay off only at very high,
steady volume, or when you need a model or adapter that only Managed Compute serves.
For example, tuned `gpt-oss-120b` adapters are served on Managed Compute only
([supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).
The calculator does not know how many items one GPU instance can handle per hour.
Measure that on your own traffic, then use `required_instances()` to size the
deployment. The calculator also ignores serverless rate limits, which you check as
quota.

**If it goes wrong.** If your volume is near the break-even, the answer depends on
throughput and hours, not price. Run a short measured load test before you choose.
Never treat a missing rate as zero: the calculator rejects negative and non-numeric
prices, volumes and token counts. It also rejects zero GPUs, zero instances and
zero running hours, because they cannot serve any traffic.

### 6. Check V4: Managed Compute quota and the gpt-oss-120b route

**Do this.** Run notebook **Step 4. Check V4: Managed Compute quota (read-only)**,
or run `main()` in [labs/lab05/check_v4.py](../../labs/lab05/check_v4.py)
directly. It only reads, and costs nothing:

```powershell
.\.venv\Scripts\python.exe labs/lab05/check_v4.py --out outputs/lab05/v4.json
```

Then in the portal select **Manage**, **Quota**, and the **Managed compute** tab.

If you have a fine-tuned `gpt-oss-120b`, also check whether it can be served as an
adapter. This check, `main()` in
[labs/lab05/check_adapter_source.py](../../labs/lab05/check_adapter_source.py),
also only reads, and costs nothing:

```powershell
.\.venv\Scripts\python.exe labs/lab05/check_adapter_source.py --out outputs/lab05/adapter-source.json
```

**You should see.** The recorded quota check on 11 December 2026:

| GPU type | Global quota used / limit | US Data Zone used / limit |
|---|---:|---:|
| A100_80GB | 1 / 8 | 0 / 0 |
| H100_80GB | 0 / 8 | 0 / 0 |
| H200_141GB | 0 / 8 | 0 / 0 |
| MI300_192GB | 0 / 8 | 0 / 0 |

![Manage, Quota, Managed compute tab. Offer type Global, 8 GPUs of each type, one A100 in use.](../images/lab05/04-quota-managed-compute.png)

Quota is counted in **GPUs**, not VM cores, and is separate from VM quota and
token quota
([quota](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#quota)).
Region capacity was also available for every GPU type in both scopes when checked.
Capacity is a snapshot, not a reservation
([V4 receipt](../../evidence/lab05/v4-managed-compute.json)).

The adapter check ends with a `verdict`. The recorded run showed five registered
LoRA checkpoints, no completed fine-tuned model, and one LoRA-enabled template, so
`adapter_deployment_possible` was `true`
([adapter check receipt](../../evidence/lab05/t41-adapter-source.json)).

**What just happened.** You confirmed that this project can deploy Global Managed
Compute, but not Data Zone Managed Compute, until quota is granted.

- **Data Zone serving.** Managed Compute has two scopes. `GlobalManagedCompute`
  gives the broadest capacity. `DataZoneManagedCompute` keeps traffic within a US
  or EU data zone. The zone comes from your Foundry account's region; there is no
  separate selector
  ([deployment scope](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#deployment-scope)).
  Serverless Data Zone Standard for tuned models supports the US data zone only
  ([deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#deployment-options)).
- **Requesting quota.** In the portal, select **Manage**, **Quota**, **Managed
  compute**, then **Request quota**. Choose the GPU family, the scope (Global, or Data
  Zone US or EU) and the GPU count. Approved changes can take up to 15 minutes to
  appear ([request more quota](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#request-more-quota)).
  Count GPUs as model instances x GPUs per instance.
- **The gpt-oss-120b route.** The deployment form for `openai--gpt-oss-120b`
  (registry version 8) offered four templates: `128k-amd-mi300x`,
  `128k-nvidia-2xa100`, `128k-nvidia-2xh100` and `128k-nvidia-h200`. The cheapest,
  2 x A100, was estimated at USD 7.90 an hour. The form was inspected and cancelled;
  nothing was deployed.

![Deploy openai--gpt-oss-120b form. Template 128k-nvidia-2xa100, two A100 GPUs, estimated USD 7.90 per hour. Not submitted.](../images/lab05/03-managed-compute-120b-wizard.png)

To serve a tuned adapter, the base deployment must use a **LoRA-enabled** template.
None of the four templates above is LoRA-enabled: the model registry lists each one
with `lora.enabled: false`. The adapter flow offers a separate LoRA variant,
`openai--gpt-oss-120b--lora-64k-nvidia-2xh100`. It runs vLLM with LoRA on 2 x H100
at a 64K context window, and supports up to 8 adapters of rank up to 64
([adapter check receipt](../../evidence/lab05/t41-adapter-source.json)). It did not
appear in the catalog form above. Learn describes creating
the LoRA-enabled target deployment inside the adapter deployment flow, which starts
from a registered adapter
([deploy LoRA adapters](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute#deploy-adapters-in-the-portal)).
The steps, from Learn:

1. Open **Build**, **Models**, select the registered LoRA adapter from your
   fine-tuning job, and select **Deploy**.
2. In **Target deployment**, select an existing LoRA-enabled base deployment, or
   create one. The creation window has LoRA support on by default. Pick a
   LoRA-enabled template and a matching GPU type.
3. Name the adapter deployment and select **Deploy**.
4. Call it with `model` set to the **adapter** deployment name. Calling the target
   deployment's name tests only the base model.
5. To add more adapters, repeat with the same target. One target supports up to
   eight adapter deployments. This is multi-LoRA serving (preview).

![Build, Models, Models tab. Five LoRA adapters on openai--gpt-oss-120b, created by a fine-tuning job.](../images/lab05/05-lora-adapters-registered.png)

![Deploy drawer for an adapter. A LoRA-enabled target deployment is required; the drawer offers Create lora-enabled target deployment.](../images/lab05/06-adapter-deploy-flow.png)

![Target creation window. LoRa Adapter Enabled, template openai--gpt-oss-120b--lora-64k-nvidia-2xh100, H100_80GB, one instance.](../images/lab05/07-lora-target-form.png)

Adapter deployments have no separate price; the target deployment's GPUs are
billed
([adapter billing](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#billing-quota-and-limits)).
The adapter must match the base model and version used for training
([compatibility](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#compatibility-and-capacity-requirements)).

**Recorded result, 11 December 2026: served once, then deleted.** The build had no
completed `gpt-oss-120b` fine-tuned model: the optional Lab 2 reinforcement
fine-tuning run was cancelled before it finished. The service had still registered
LoRA checkpoints from it. One of them, a **10-step partial checkpoint, was served only
to show adapter serving**, with no quality claim and no score. The target
`fsi-lab05-lora-41a1` was created in the adapter flow on the LoRA template above,
with a fixed delete-by one hour after creation. It took about 21 minutes to
provision. The adapter deployment was then attached to it. The base and the adapter each answered one call with the same prompt, on the same endpoint, with only the `model` name changed. Both were then
deleted, adapter first. The target ran 0.46 hours on two H100 GPUs, so 0.93
GPU-hours. That is about USD 7.32 at the dated rate of USD 7.91 per H100 GPU-hour
([Foundry Models pricing](https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/),
checked 10 December 2026), a time-based estimate, not an invoice
([lifecycle receipt](../../evidence/lab05/lora-demo/lifecycle.json),
[recorded check](../../evidence/CHECKS.md#t41-lab-5-gpt-oss-120b-lora-adapter-route-11-december-2026-utc)).
The checkpoints record the exact base they need, `openai--gpt-oss-120b` version 7. The
LoRA template serves version 7, while the catalog form above showed version 8. Learn
says to compare the exact base model and version used for fine-tuning with the
deployed base
([troubleshoot](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute#troubleshoot)).
Multi-LoRA serving, a second adapter on the same target, was not tested and remains
**UNVERIFIED** in this build.

**If it goes wrong.** "Quota exceeded" means the GPU family has no free quota in
that scope: request it, or pick another family. "Insufficient capacity" means the
region has no free GPUs of that family right now: try another family or template
([troubleshooting](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#troubleshooting)).
If no compatible template appears in the adapter flow, the model and region have
no LoRA-enabled template. [check_adapter_source.py](../../labs/lab05/check_adapter_source.py) shows the same case as
`"lora_enabled_templates": []`. If a fine-tuning job ended without a completed
model, do not assume its checkpoints are usable: the check lists what is registered,
not whether it will serve. If [check_v4.py](../../labs/lab05/check_v4.py) prints an `errors` entry for `quota` and
the verdict shows `"quota_exists": null`, the quota read failed, often for lack of
a role. That means unknown, not zero: check **Manage**, **Quota** in the portal
instead.

### 7. Clean up and self-check

**Do this.** Run notebook **Step 5. Clean up**. Run [check_v4.py](../../labs/lab05/check_v4.py) again, or open the **Managed-compute** tab. In the
notebook, set `RUN_CLOUD = True` and rerun step 4: with `RUN_CLOUD = False` it shows
the build's saved receipt, which cannot prove your own cleanup. Delete
any deployment you created in this lab. Delete adapter deployments before their
target deployment
([adapter lifecycle](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#adapter-lifecycle-and-dependencies)).

**You should see.** No deployment that you created. The notebook and the check
scripts you ran create nothing. [lora_demo.py](../../labs/lab05/lora_demo.py) is different: it is a maintainer
helper for the step 6 build demonstration that creates an adapter deployment and
deletes deployments. You do not run it in this lab.

**What just happened.** Deleting a Managed Compute deployment releases its GPUs
and stops billing
([delete the deployment](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#delete-the-deployment)).
The build's paid operations in this lab were the three-call test and the step 6
LoRA demonstration, about USD 7.32 of GPU time. Both are logged in the
[spend ledger](../../evidence/SPEND.md).

**If it goes wrong.** If a deployment will not delete, keep its name and the exact
error, and tell the facilitator. An idle GPU deployment keeps billing.

**Self-check.**

1. Your tuned model will score a 500-item test set once. Which deployment type
   costs least, and what do you check first?
2. Your team sends 2 million requests a month at 1,500 input and 150 output tokens.
   Which option is cheaper, and what would change the answer?
3. Your MVP's data must stay in the EU. Which Managed Compute scope do you request,
   and what does this project's V4 result say you need first?

## Sources

- [Fine-tuning overview: deployment options and supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#deployment-options)
- [Deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute overview: billing, quota and scopes](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Deploy open-source models with Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Adapter deployments for Managed Compute (preview)](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)
- [Deploy fine-tuned LoRA adapters to Managed Compute (preview)](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- [Model availability for untuned models](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [Azure OpenAI pricing](https://azure.microsoft.com/pricing/details/azure-openai/)
- [Foundry Models pricing, Managed Compute](https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/)
- [Multi-LoRA on Managed Compute announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/from-fine-tuning-to-shared-serving-multi-lora-deployment-on-foundry-managed-comp/4565959)
- Build evidence: [V4 receipt](../../evidence/lab05/v4-managed-compute.json), [adapter check receipt](../../evidence/lab05/t41-adapter-source.json), [call receipt](../../evidence/lab05/base-call.json), [rate card](../../evidence/lab00/prices.json), [rate research](../../evidence/lab00/research.md), [checks](../../evidence/CHECKS.md)
