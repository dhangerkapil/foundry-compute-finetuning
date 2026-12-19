# Facilitator runbook

This runbook lets any facilitator deliver the workshop. For each session it gives the timing, the pre-checks, where to click, what to run, what to say, what to point at, the fallback, common errors and the clean-up. The detailed notes for each lab stay in the per-lab files, and this page links to them:

- [Lab 0 notes](lab00-notes.md)
- [Lab 1 and Lab 2 notes](lab01-lab02.md)
- [Lab 3A and 3B notes](lab03ab-notes.md)
- [Lab 3C and 3D notes](lab03cd-notes.md)
- [Lab 4 notes](lab04-notes.md)
- [Preview lanes notes](T11-PREVIEW.md)
- [Troubleshooting appendix](TROUBLESHOOTING.md)

The agenda is in [docs/AGENDA.md](../AGENDA.md). Commands are for PowerShell at the repository root, using the repository's `.venv` from [Module 0](../../setup/README.md).

> **Evidence status, 12 December 2026.** The round-1 results for every lab are final: Lab 0 ([run comparison](../../evidence/lab00/run-comparison.md)), Labs 3C and 3D ([3C](../../evidence/lab03c/scorecard.md), [3D](../../evidence/lab03d/scorecard.md)) and Lab 4 ([scorecard](../../evidence/lab04/scorecard.md)). A second training round for Labs 1, 2 and 4 is under way. Its results go only in the [Round 2 results](#round-2-results) section, beside round 1, never in place of it. Present only results contained in the saved evidence.

## Three rules for the room

1. **Nobody waits for training.** Models are trained 72 hours ahead. Participants submit their own small job to learn the steps, then score the pre-trained model (plan, section 2 (internal build note omitted)).
2. **Claim an improvement only when the 95% interval of the paired difference excludes zero.** Otherwise say "no significant difference". Always put the realistic-set result beside the synthetic one ([reading the evidence](../concepts/04-reading-the-evidence.md)).
3. **Say the serving difference once, plainly.** Untuned gpt-oss-20b cannot be deployed serverless in the build subscription, so it runs on Managed Compute ([Build check V1](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)). Say: "This compares the model you can run without fine-tuning with the model you run after fine-tuning." Then move on.

## Before the event

### T-3 weeks: access, roles and quota

| Check | How | Source |
|---|---|---|
| Each team has a Foundry project in a fine-tuning region | Confirm the region supports gpt-oss-20b SFT on the Global tier | [Supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models), [Global training regions](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-global-training-regions) |
| Each participant has the roles | **Foundry Owner**, or **Foundry User** plus **Foundry Account Owner**, at the Foundry resource scope; **Cognitive Services Usages Reader** at the subscription scope for the quota check | [Fine-tuning access requirements](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#notes-and-limitations), [quota access](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information), [Module 0](../../setup/README.md#1-check-the-project-roles-and-region) |
| Quota for serverless tuned hosting and one Managed Compute A100 | Portal: **Manage**, **Quota**. Request more if needed | [Quota how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/quota), [Managed Compute quota](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#request-more-quota) |
| MAI access for Lab 4 | Ask the account team. Facilitators do not submit access forms on anyone's behalf | [Lab 4 notes](lab04-notes.md) |
| Preview access for Day 3 | Only if Day 3 is booked | [Preview notes](T11-PREVIEW.md) |
| The model catalog still matches the plan | Re-check the lanes table before every delivery | [M2, model lanes](../concepts/02-training-types-and-where-they-run.md#5-model-lanes) |

### T-72 hours: pre-train and pre-deploy

In the build, the four one-epoch SFT jobs for Labs 1 and 2 trained for 36 to 64 minutes each. The two Track B jobs also waited about 70 minutes in the queue, so the longest took 2 hours 13 minutes from submission to success ([Track B extractor events](../../evidence/lab01/trackB/training-events.json), [Track B coder events](../../evidence/lab02/trackB/training-events.json), [timings](../../evidence/TIMINGS.md)).

Use the **portable route** below in any delivery project. It needs only Module 0, the portal and the `fsi_ft` harness. The build team's SFT runners (`labs.lab01.live submit`, `monitor` and `deploy`) expect a baseline recorded for the same endpoint. Use the portable SFT route in a customer project. The Managed Compute helper `labs/lab00/managed_base.py` also supports the dedicated-terminal recipe in the [Lab 0 notes](lab00-notes.md). Keep that terminal open and retain the owner, budget, timeout and cleanup checks described there. A customer copy does not need the build team's scheduler for this helper.

1. Submit the five SFT jobs: Lab 0, and the extractor and coder for each track. For each pack, validate offline, write the one-epoch setting, then submit:

   ```powershell
   .\.venv\Scripts\python.exe -m labs.lab01.live validate --pack a-extract
   New-Item -ItemType Directory -Force outputs/submissions/prep-a-extract | Out-Null
   Set-Content outputs/submissions/prep-a-extract/hyperparameters.json '{"n_epochs": 1}'
   .\.venv\Scripts\python.exe -m fsi_ft sft submit --training-file data/packs/a-extract/train.jsonl --validation-file data/packs/a-extract/val.jsonl --model gpt-oss-20b --training-type global --suffix fsi-lab01-a-extract-prep --owner-task PREP-A-EXTRACT --journal-dir outputs/submissions/prep-a-extract --hyperparameters outputs/submissions/prep-a-extract/hyperparameters.json --execute --approve-billable
   .\.venv\Scripts\python.exe -m fsi_ft sft status '<job-id>'
   ```

   Repeat for `b-extract`, `a-code` and `b-code`, with a separate journal folder for each. For Lab 0, use the submit command in the [Lab 0 guide](../labs/lab00.md#5-submit-one-supervised-training-job) with a `-prep` suffix. Each journal folder is the receipt for that delivery; keep it out of the build's `evidence/` folder.
2. When a job shows `succeeded`, deploy it in the portal: **Build**, **Training**, select the job, **Deploy** ([job page](../images/facilitator/02-finetuning-job-metrics.png)). Choose Global Standard. Tuned deployments took about 6 minutes in the build ([timings](../../evidence/TIMINGS.md)). A tuned deployment bills hosting every hour it exists, called or not ([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).
3. Log every paid action and every resource, with an owner and a delete-by time ([spend ledger](../../evidence/SPEND.md), [resource ledger](../../evidence/RESOURCES.md)).
4. Record the five tuned deployment names. These are the **fallback deployments** for the whole event.

### The untuned base on Managed Compute: when it exists

The live before/after needs the untuned gpt-oss-20b on Managed Compute, which bills every hour it exists ([Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)). Keep it only for the sessions that score live, then delete it. Creating it took about 15 minutes in the build ([timings](../../evidence/TIMINGS.md)).

| Window | Sessions that use it | Create | Delete |
|---|---|---|---|
| Day 1 | Lab 0, Lab 1 and Lab 2 live scoring | 10:45, during M2 | 17:15, after the results wall |
| Day 2 | Lab 3 live runs | 08:30 | 11:15, after Lab 3 |

At the portal estimate from our test subscription of USD 3.95 per A100 GPU-hour (UNVERIFIED against the public price page), the two windows cost about USD 40 ([3A pricing notes](../../evidence/lab03a/README.md#priced-decision-for-each-step-measured)). To create it: **Catalog**, `gpt-oss-20b`, **Deploy**, Managed Compute, the one-A100 template ([Lab 0 template screenshot](../images/lab00/03-managed-baseline-template.png), [deploy on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)). To delete it: **Build**, **Models**, **Deployments**, select it, **Delete** ([delete the deployment](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#delete-the-deployment)). Log both times in the resource ledger. If the base is not ready, every lab runs from its saved baseline.

### T-1 day: verify everything

| Check | Command or place | Pass when |
|---|---|---|
| Fresh clone | Clone the repository again with Git's default settings, create the virtual environment from `setup/requirements.txt` and run every offline step and notebook | Every offline step and notebook passes |
| Readiness | `.\.venv\Scripts\python.exe setup/check_env.py` | `ok: true` ([Module 0](../../setup/README.md)) |
| Offline tests | `.\.venv\Scripts\python.exe -m pytest harness/tests -q` | All pass |
| Lab 5 tests | `.\.venv\Scripts\python.exe -m pytest labs/lab05/tests -q` | All pass ([Lab 5](../labs/lab05.md)) |
| Workflow rules | `.\.venv\Scripts\python.exe -m unittest labs.lab03a_disputes.tests.test_rules labs.lab03b_settlement.tests.test_rules` and `.\.venv\Scripts\python.exe -m pytest labs/lab03c_complaints/tests labs/lab03d_claims/tests -q` | All pass |
| Links | `.\.venv\Scripts\python.exe setup\check_links.py --output outputs\link-check` | No failures. Open any warning (a site that refuses automated checks) in a browser. One archived evidence copy keeps its original bytes, so the checker resolves its links from the folder it came from; `links.md` names it |
| Each tuned deployment answers | One request per deployment, as in the [Lab 0 notes](lab00-notes.md) | A valid label or JSON comes back |
| Untuned base for Labs 0 to 3 | Confirm you can create it, then follow the [base windows](#the-untuned-base-on-managed-compute-when-it-exists) | The quota is there and the template is offered |
| Prices | Recheck the rates in [evidence/lab00/prices.json](../../evidence/lab00/prices.json) against the [pricing page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) | Dated and current |
| Evidence packs open | Open each `scorecard.html` in `evidence/` | They render |

### Room setup

- One project per team, with the team's name in every resource: `fsi-<lab>-<purpose>-<team>`, tagged `workshop=fsi-ft`.
- A results wall (a whiteboard or a shared slide) with one row per team and the columns base, tuned, paired difference, 95% interval, realistic-set result.
- Two rooms, or two corners, for Day 2 morning: Track A and Track B.
- Print or share the [glossary](../concepts/glossary.md) and the [troubleshooting appendix](TROUBLESHOOTING.md).
- The four diagrams in `docs/images/diagrams/`: [decision tree](../images/diagrams/01-training-and-hosting-decision-tree.png), [model lanes](../images/diagrams/02-model-lanes.png), [lab architecture](../images/diagrams/03-workshop-lab-architecture.png), [evidence flow](../images/diagrams/04-before-after-evidence-flow.png).

### Each notebook's default mode

Every notebook starts with no cloud calls. Labs 3C and 3D, MAI-2 and MAI-3 run offline checks and read saved evidence only. The other notebooks offer a cloud switch, named below.

| Lab | Notebook | Switch (safe default) |
|---|---|---|
| 0 | `labs/lab00/lab00_evaluate_first.ipynb` | `RUN_LIVE = False` |
| 1 | `labs/lab01/lab01_extraction.ipynb` | `RUN_LIVE = False` |
| 2 | `labs/lab02/lab02_coding.ipynb` | `RUN_LIVE = False` |
| 3A | `labs/lab03a_disputes/lab03a_dispute_intake.ipynb` | `LIVE = False` |
| 3B | `labs/lab03b_settlement/lab03b_settlement_intake.ipynb` | `LIVE = False` |
| 3C | `labs/lab03c_complaints/lab03c.ipynb` | Offline oracle and saved paired evidence |
| 3D | `labs/lab03d_claims/lab03d.ipynb` | Offline oracle and saved paired evidence |
| 4 | `labs/lab04/lab04_mai_code_repair.ipynb` | `CLOUD_ACTION = None` |
| MAI-2 | `labs/mai02/mai02_rft_mai_code.ipynb` | Offline only; no cloud switch |
| MAI-3 | `labs/mai03/mai03_agent_hillclimb.ipynb` | Offline only; no cloud switch |
| 5 | `labs/lab05/lab05_serving_choices.ipynb` | `RUN_CLOUD = False` |

### Fallbacks at a glance

| Session | Live route | Fallback when it fails |
|---|---|---|
| Lab 0 | Managed Compute base, the participant's own job, the pre-trained tuned deployment | The pre-trained tuned deployment, or `RUN_LIVE = False` to rebuild from saved results; portal screenshots [04](../images/lab00/04-base-evaluation-completed.png) and [05](../images/lab00/05-tuned-evaluation-completed.png) |
| Labs 1 and 2 | Base on Managed Compute, pre-trained tuned extractor and coder | Saved evidence in `evidence/lab01/` and `evidence/lab02/`; a job still queued is fine |
| Lab 2 RFT variant | Facilitator demo | Say the line in [the Lab 2 RFT fallback](#lab-2-rft-variant-demo-5-minutes-inside-lab-2) |
| Labs 3A and 3B | Base and tuned runs | Saved runs in `evidence/lab03a/` and `evidence/lab03b/`; reruns resume from `outputs/lab03a/<run>/calls.jsonl` |
| Labs 3C and 3D | Saved base, tuned and two single-step variants | Default path works offline; packaged receipts rebuild the mixed variants without sign-in |
| Lab 4 | MAI-2 and MAI-3 notebooks, offline | The rendered notebooks on the site and the saved [MAI-2 scorecard](../../evidence/lab04/t79/main2/scorecard.json); never show a score that does not exist |
| Lab 5 | One call to a serverless deployment | `RUN_CLOUD = False` and the saved receipts; portal screenshots in [docs/images/lab05](../images/lab05/README.md) |

## Day 1

### Day 1, 09:00 Welcome

**Timing:** 20 minutes.

**What to say:** "By the end of tomorrow, each team leaves with a priced decision for one of its own workflows. 'Prompting is enough' is a valid answer. We prove every claim with a before/after comparison on the same test set."

**What to point at:** the [lab architecture diagram](../images/diagrams/03-workshop-lab-architecture.png) and the agenda. Ask each team to choose an example track, **Track A** (payments and capital markets) or **Track B** (banking and insurance), and the Observer, Builder or Engineer path ([agenda](../AGENDA.md#who-should-come)).

**Pre-check:** every participant finished Module 0. Ask for a show of hands for `ok: true` from `setup/check_env.py`. Pair anyone without it with a neighbour; fix roles at the break using the [troubleshooting appendix](TROUBLESHOOTING.md#1-sign-in-and-roles).

### Day 1, 09:20 M1 The hill-climbing machine

**Timing:** 45 minutes. **Guide:** [M1](../concepts/m1-hill-climbing-machine.md), with [When to fine-tune](../concepts/01-when-to-fine-tune.md) as the background reading.

**What to say:**

- "We improve one use case one lever at a time, on one serving path, and we keep a change only when it beats the current best on the same data with a paired interval." Point at the [hill-climbing machine diagram](../images/diagrams/05-hill-climbing-machine.png).
- The package is the unit of comparison: model and version, prompt, reasoning setting, fine-tuning method and grader. Change one, and you compare packages, not models ([M1, how it works](../concepts/m1-hill-climbing-machine.md#2-how-it-works)).
- The rungs: R0 baseline, R1 prompt and configuration search, R2 SFT adapter, R3 RFT adapter. Training needs G1 headroom first and a person's approval (G7).
- The five splits and why the sealed final is opened once.
- G4 in one sentence: "A model that is more accurate but suppresses one escalation flag is rejected." In financial services this is the model-risk point. For a banking audience you may name SR 11-7 and its 2026 replacement SR 26-2, but say that the replacement puts generative and agentic AI out of scope, so firms use its vocabulary voluntarily; the guidance does not mandate these checks ([M1, section 1](../concepts/m1-hill-climbing-machine.md#1-what-a-hill-climb-is-and-why-it-matters); [M3, what changed in 2026](../concepts/03-governance-and-risk.md#what-changed-in-2026)).
- When to stop: no headroom, or a failed gate. G2 fails when there are too few repeats, the paired lower bound is not above the minimum gain, or the gain is not larger than the spread between runs. The "within optimizer noise" label on gains under 3 points is a description, not a veto ([M1, the gates](../concepts/m1-hill-climbing-machine.md#5-the-gates)). "A climb that stops at R0 is a good result when the evidence says so."
- Be honest about the build: open the hub's **Hill-climb board** and say which rungs passed, which found no gain and which were time-boxed. Do not present a time-boxed rung as a result.

**What to click:** the workshop home page, scroll to **Hill-climb board**; open the MC-2 card's **evidence** link to show a paired gain with its interval, and say its limits in one clause: "a development-gate gain on 50 cases from a partial (step 10) checkpoint; the sealed final was not run, so it is not a release decision"; then open the Extraction, Track A card to show a climb that stopped at G1.

#### Optional offline demo (5 minutes)

**Learn**

Use [M1, step 2](../concepts/m1-hill-climbing-machine.md#step-2-rebuild-the-example-ledgers-and-charts) to show how a reviewer can trace a historical score to its inputs. The earlier experiments had no repeats or complete five-split contract. Their [ledger](../../evidence/v2/hc3/b-code/ledger.md) keeps the measurements, but they cannot establish a gate pass. This demo makes no model calls and costs nothing.

**Do**

1. Rebuild both ledgers with [`rebuild`](../../scripts/rebuild_history.py).

   **Do this** Run the following command from the full workshop root. Open `outputs/hillclimb-history/b-code/gates.md`.

   ```powershell
   python -m scripts.rebuild_history --output outputs/hillclimb-history
   ```

   **You should see** Each example has one reference and six candidates. Point to `not evaluated` in the gate table.

   **What just happened** The report builder verified the saved inputs and drew the charts offline. Each gzip link identifies the original JSON by its hash.

   **If it goes wrong** Choose a new folder under `outputs` if the path exists. If a file is missing, restore the complete workshop before the session. Use the [saved report](../../evidence/v2/hc3/b-code/gates.md) for the demo.

**Close with** the [M1 self-check](../concepts/m1-hill-climbing-machine.md#check-your-understanding), three questions with answers.

### Day 1, 10:05 M2 The customization stack

**Timing:** 60 minutes. **Guide:** [M2](../concepts/m2-customization-stack.md), with [Training types and where they run](../concepts/02-training-types-and-where-they-run.md) as the detailed reading.

**What to say:**

- Two decisions, kept apart: how the model is trained, and where it runs. Point at the [customization stack diagram](../images/diagrams/06-customization-stack.png).
- The four layers: prompt and configuration, retrieval and tools, Managed Training, custom training loops. Agent Optimizer cannot optimize an agent whose model is a Managed Compute deployment ([M2, the four layers](../concepts/m2-customization-stack.md#2-the-four-layers)).
- Training tiers and where data goes ([training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)). Ask the room which tier their data rules allow.
- Managed Compute: templates, GPU quota per accelerator and scope, one target with up to eight LoRA adapters, the exact base-version match, no built-in content filter, and the roughly 10% Data Zone premium ([M2, Managed Compute in detail](../concepts/m2-customization-stack.md#5-managed-compute-in-detail)).
- The MAI family in one paragraph, and why the MAI model is a setting in this workshop.
- The break-even worksheet: fixed GPU-hours against per-token serving, and why hosted hours (create, run, delete) are often the bigger lever.
- Facts change: show the [platform status table](../platform-status.md) and its dates.

**What to click:** the decision tree diagram in M2 section 7, then the worksheet table in section 8.

**Live demo (optional, 5 minutes, offline):** `python -m labs.mc03.economics --output outputs/m2/economics.json`, then change the volume as in [M2, Do step 2](../concepts/m2-customization-stack.md#step-2-change-the-workload-and-see-where-managed-compute-pays-off). Say that the crossing compares different models and is arithmetic only until throughput is measured.

**Pre-check before the session:** re-check the [platform status table](../platform-status.md) and the [model lanes](../concepts/02-training-types-and-where-they-run.md#5-model-lanes) against the live catalog the week before. Preview models and dates change.

### Day 1, 11:20 Lab 0 Evaluate first

**Timing:** 70 minutes in the agenda slot (75 in the plan). **Guide:** [Lab 0](../labs/lab00.md). **Notes:** [Lab 0 notes](lab00-notes.md), including the minute-by-minute script.

**Pre-checks:** the Managed Compute base is ready, or its saved results are in place; the pre-trained tuned deployment answers one request; `scorecard.html` opens; you have picked one win and one unchanged or regressed case from `examples.md` ([Lab 0 notes](lab00-notes.md)).

**Where to click:**

- Training form: project home, **Training**, **Start training**, **Train a model**. Then **Basic details** (customization method, model, training type), **Datasets**, **Optional settings**, **Submit** ([screenshot 01](../images/lab00/01-training-basic.png), [screenshot 02](../images/lab00/02-training-datasets.png)).
- Jobs list: **Build**, then **Training** in the left menu (under Improve). On 11 December 2026 the list showed a **Train** button at the top right ([screenshot](../images/facilitator/01-finetuning-jobs-list.png)).
- Job status and loss curves: select the job, then the **Monitor** tab ([screenshot](../images/facilitator/02-finetuning-job-metrics.png)). The **Final train loss** and **Final eval loss** tiles can round small values to 0; the [saved training-results CSV](../../evidence/lab00/training-results/file-a9587aedbb274e438e3f177cd95446a1.csv) holds the exact values ([screenshot notes](../images/facilitator/README.md)).
- Tuned deployment: **Build**, **Models**, **Deployments**, select the deployment, then the **Details** tab for its type and endpoint ([screenshot](../images/facilitator/03-tuned-deployment-detail.png)).
- Evaluation results: open the retained [baseline screenshot](../images/lab00/04-base-evaluation-completed.png), [tuned screenshot](../images/lab00/05-tuned-evaluation-completed.png), and [saved API results](../../evidence/lab00/foundry-evaluation.json). Private report links are historical build references. Both remote evaluation runs were confirmed absent at 22:47:17 UTC on 12 December 2026, and their definition at 22:47:18 UTC ([cleanup receipt](../../evidence/lab00/retention-cleanup.json)).

**What participants run:**

```powershell
# Submit their own job (paid: the Lab 0 job cost about USD 4.54 in the build)
.\.venv\Scripts\python.exe -m fsi_ft sft submit --training-file data/lab00/train.jsonl --validation-file data/lab00/validation.jsonl --model gpt-oss-20b --training-type global --suffix fsi-lab00-intents-team01 --owner-task LAB00-TEAM01 --journal-dir outputs/submissions/lab00-team01 --execute --approve-billable

# Read status, events and checkpoints (read only)
.\.venv\Scripts\python.exe -m fsi_ft sft status '<your-job-id>'
```

Replace `team01` with the team's name. Everything else runs in the notebook.

**What to say:** "This lab is the whole loop once. A tuned model is judged only against the same model with no fine-tuning, on the same 300 frozen items, with the same prompt. A regression or 'no significant difference' is a correct result, and we report it."

**What to point at:** the invalid-output count first, then the three rows of the [run comparison](../../evidence/lab00/run-comparison.md), then the loss curve. Validation loss fell while accuracy did not improve, which is why loss is telemetry and not proof ([Lab 0 notes](lab00-notes.md)).

**Numbers:** present the three rows together ([run comparison](../../evidence/lab00/run-comparison.md)):

| Evaluation | Base / 300 | Tuned / 300 | Invalid base / tuned | Tuned minus base (paired 95% interval) |
|---|---:|---:|---:|---|
| Run 1, one answer per item | 249 | 214 | 0 / 44 | -11.67 points (-16.67 to -6.33) |
| Run 2, first attempt | 248 | 204 | 1 / 52 | -14.67 points (-19.67 to -9.33) |
| Run 2, first valid answer within five attempts | 249 | 251 | 0 / 0 | +0.67 points (-2.67 to +4.00), no significant difference |

**Then say:** "The first run looked like a regression, but the loss came from invalid answers, mostly empty ones. When we retried only invalid answers, with the same request for both models and accepting the first valid label even when wrong, the difference disappeared. The retry is a delivery workaround, not a fix: the tuned model still left 52 of 300 first answers invalid." The retry policy and its limits are in the [Lab 0 guide](../labs/lab00.md) and the [diagnosis](../../evidence/lab00/diagnosis/README.md). Whether training or serving causes the missing answers is UNVERIFIED; say so.

**Fallback:** the Lab 0 fallback deployment you pre-trained at T-72 hours, or `RUN_LIVE = False`, which rebuilds the pack from saved results into `outputs/lab00/review-pack/`. The build's own tuned deployment, `fsi-lab00-tuned-b77a`, was confirmed absent at 22:21:43 UTC on 12 December 2026. Any new live deployment needs its own owner and delete-by entry ([cleanup receipt](../../evidence/lab00/retention-cleanup.json), [resource ledger](../../evidence/RESOURCES.md)).

**Common errors:** `InvalidResourceProperties` for a serverless untuned gpt-oss-20b: use Managed Compute, do not retry. An unknown submission outcome: reconcile it, do not resend the paid request. Hash or lineage mismatch: stop and use the saved pack ([troubleshooting](TROUBLESHOOTING.md#3-deployment-errors)).

**Clean-up:**

```powershell
.\.venv\Scripts\python.exe -m fsi_ft cleanup --name '<your-tuned-deployment>'            # preview
.\.venv\Scripts\python.exe -m fsi_ft cleanup --name '<your-tuned-deployment>' --execute  # delete
```

Participants in review mode created nothing and skip this. **Keep the Managed Compute base**: Labs 1 and 2 use it this afternoon. Delete it at the end of Day 1 ([base windows](#the-untuned-base-on-managed-compute-when-it-exists)).

### Day 1, 13:15 Lab 1 Document-to-data extraction

**Timing:** 105 minutes. **Guide:** [Lab 1](../labs/lab01.md). **Notes:** [Lab 1 and Lab 2 notes](lab01-lab02.md).

**Pre-checks:** team IDs assigned; each team's budget agreed (the guide uses USD 42.50 per team per lab); `RERUN_COMPARATORS = False`; the four tuned deployments answer.

**What participants run:** set `TRACK`, `TEAM`, `RUN_LIVE = False` and `EVAL_CONCURRENCY = 1` in the first cell, then:

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.live validate --pack a-extract
.\.venv\Scripts\python.exe -m fsi_ft sft submit --training-file data/packs/a-extract/train.jsonl --validation-file data/packs/a-extract/val.jsonl --model gpt-oss-20b --training-type global --suffix fsi-lab01-a-extract-team01 --owner-task LAB01-TEAM01 --journal-dir outputs/submissions/lab01-a-extract-team01 --hyperparameters outputs/submissions/lab01-a-extract-team01/hyperparameters.json --execute --approve-billable
```

The notebook's submit cell writes `hyperparameters.json` first. Run that cell before the command, or create the file with `{"n_epochs": 1}` ([Lab 1 guide](../labs/lab01.md#4-submit-your-own-sft-job)). Track B uses `b-extract`. The notebook builds the participant's evidence pack under `outputs/`.

**Facilitator only, in the build repository:** `labs.lab01.evaluate render` rebuilds the committed pack in `evidence/lab01/` and overwrites it. Participants do not run it.

**What to say:** "On these frozen synthetic items, the paired difference is X with interval Y. On the 20 realistic items it is Z. The realistic items are agent-written stand-ins, not human gold."

**What to point at:** the scorecard's paired table, then one record that is schema-valid but wrong. In the build, Track A record exact match rose 27.7 points (+20.7 to +34.7) on test, while the realistic set showed no significant difference ([Track A scorecard](../../evidence/lab01/trackA/scorecard.md)). Track B rose 46.0 points on test and 0.0 on the realistic set ([Track B scorecard](../../evidence/lab01/trackB/scorecard.md)). That gap is the lesson: synthetic scores overstate.

**Fallback:** if the Managed Compute base is gone, teach from saved evidence. If a participant's job is still queued, carry on with the pre-trained model.

**Common errors:** "Notebook cannot import `fsi_ft`": select the `.venv` kernel. "HTTP 429 retries exhausted": keep concurrency at 1 and resume the same run key ([Lab 1 and 2 notes](lab01-lab02.md)).

**Clean-up:** `fsi_ft cleanup --name '<your-unused-deployment>'`, then `--execute`; `fsi_ft sft cancel <job-id>` for jobs nobody needs. **Keep** the four pre-trained tuned deployments: Lab 3 uses them.

### Day 1, 15:15 Lab 2 Large-taxonomy coding

**Timing:** 90 minutes, including 5 minutes on the RFT variant at minutes 75 to 80 ([Lab 1 and Lab 2 notes](lab01-lab02.md)). **Guide:** [Lab 2](../labs/lab02.md). **Notes:** [Lab 1 and Lab 2 notes](lab01-lab02.md).

**What participants run:**

```powershell
.\.venv\Scripts\python.exe -m jupyterlab labs/lab02/lab02_coding.ipynb
.\.venv\Scripts\python.exe -m labs.lab01.live validate --pack a-code
```

The notebook builds the participant's pack under `outputs/`. As in Lab 1, the `render` command is for the facilitator in the build repository only, because it overwrites `evidence/lab02/`.

**What to say:** "Prompting gets harder as the label list grows. We trained once on the full list and compare at 10, 50 and the full set." Only Track A merchant categories have a 150-label point.

**What to point at:** the label-space sweep chart, then `lowest_supported_class_recall`, then the 99% precision gate. A gate that accepts zero cases is an honest result.

**Numbers:** Track A accuracy rose 20.0 points (+14.7 to +25.3) on test, with no significant difference on the realistic set ([Track A scorecard](../../evidence/lab02/trackA/scorecard.md)). Track B rose 13.7 points on test, and fell 15.0 points on the realistic set, an interval that touches zero ([Track B scorecard](../../evidence/lab02/trackB/scorecard.md)).

**Fallback and errors:** as Lab 1. "Gate accepts zero cases": report zero coverage and keep the 99% target.

### Lab 2 RFT variant demo (5 minutes, inside Lab 2)

**Guide:** [Lab 2 RFT variant](../labs/lab02-preview.md), a 30-minute saved exercise for the Engineer path after the workshop day. **Notes:** [preview notes](T11-PREVIEW.md). In the room, state the lane's status and demonstrate it only when verified evidence is ready.

**What to run (offline):**

```powershell
.\.venv\Scripts\python.exe -m labs.lab02.preview_rft --output-dir outputs/lab02/preview/notebook/trackA-user-v2 --message-format single-user
```

**What to say:** explain the exact-code grader (reward 1 for the right code, 0 otherwise) and how RFT differs from SFT ([RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).

**Fallback (current status: no RFT comparison exists):** say exactly, "The RFT demonstration is not available in this delivery. We can explain its grader and serving contract, but we do not have a verified RFT comparison to show." Do not show a reward curve or adapter result until one exists ([Lab 1 and 2 notes](lab01-lab02.md)).

### Day 1, 16:45 Results wall

**Timing:** 30 minutes. Each team posts base, tuned, paired difference, 95% interval and the realistic-set result for Lab 1 and Lab 2. Read two rows aloud. Praise the team that reports "no significant difference" honestly.

## Day 2

### Day 2, 09:00 Recap

**Timing:** 15 minutes. Read the results wall. Ask: "Which result would you take to your risk committee, and which would you not?"

### Day 2, 09:15 Lab 3 workflow labs

**Timing:** 120 minutes. Each team runs one lab (60 minutes, the last 15 on [the hosted agent hill-climb](#both-tracks-the-hosted-agent-hill-climb)) and reads the other lab's evidence pack. The deterministic rules stay in code in every lab. Money movement, trade changes and claim or credit outcomes are never automated (plan, Lab 3 (internal build note omitted)).

**Pre-checks:** for Track B, open the saved paired reports and run the offline notebook checks; its baseline deployment is deleted. For an explicitly planned live Track A session, verify its base lease, delete-by and tuned deployments ([Lab 3A and 3B notes](lab03ab-notes.md), [Lab 3C and 3D notes](lab03cd-notes.md)).

#### Track A: 3A disputes and 3B settlement exceptions

**Guides:** [3A](../labs/lab03a.md), [3B](../labs/lab03b.md).

**Offline check first:**

```powershell
.\.venv\Scripts\python.exe -m unittest labs.lab03a_disputes.tests.test_rules labs.lab03b_settlement.tests.test_rules
.\.venv\Scripts\python.exe -m labs.lab03_common.run score --lab 3a --run oracle --oracle --status "offline rules check"
```

**What to say (3A):** "A gain that does not pay yet. The tuned extractor gets all 12 fields right much more often, and reviewers correct fewer tickets: 44 down to 35 of 102. But the gate is still below 95% precision, so every case still goes to a person, and a tuned deployment adds about USD 216 a month" ([3A evidence](../../evidence/lab03a/README.md)).

**What to say (3B):** "Here the tuned pipeline is an improvement on tickets, +15.2 points (+4.0 to +27.3). But the tuned extractor was schema-valid on only 4 of 7 realistic messages. Fix output validity before anyone hosts it" ([3B evidence](../../evidence/lab03b/README.md)).

**What to point at:** the scorecard row "Wrong tickets a reviewer must correct", then the repeat-run row: a second run of the same base moved critical fields by up to 8 points, so small gains are within run-to-run movement.

**Fallback:** on `DeploymentNotFound`, demo the saved runs. Reruns resume from `outputs/lab03a/<run>/calls.jsonl`.

**Common errors:** `RateLimitReached`: lower `--concurrency` to 2. Cost shows `n/a`: pass `--extract-price` and `--code-price`. Cost shows `unavailable`: pass `--hosting-usd`. `Runs must cover the same cases`: rerun with the default splits. Full list in the [Lab 3A and 3B notes](lab03ab-notes.md).

#### Track B: 3C complaints and 3D claims and submissions

**Guides:** [3C](../labs/lab03c.md), [3D](../labs/lab03d.md).

**Offline check first:**

```powershell
.\.venv\Scripts\python.exe -m pytest labs/lab03c_complaints/tests -q
.\.venv\Scripts\python.exe -m labs.lab03_trackb.run score --lab 3c --run oracle --oracle
```

Use `lab03d_claims` and `--lab 3d` for 3D.

**What to say (3C):** "The code raises a possible notice. A person determines applicability. Changing the predicted issue code cannot remove an existing notice flag."

**What to say (3D):** "A complete intake packet is ready for someone to review. It does not mean the claim is covered, anyone is liable or a payment is approved." The appetite step stays prompted and reviewed; it is never tuned.

**Numbers:** 3C exact-ticket agreement rises from 0/90 to 55/90 on synthetic cases, while both runs score 0/6 on realistic cases. 3D rises from 73/150 to 129/150 on synthetic cases, while both score 5/10 on realistic cases. Both realistic paired results show no significant difference ([3C intervals](../../evidence/lab03c/scorecard.md), [3D intervals](../../evidence/lab03d/scorecard.md)). The 3C exact metric requires reference quote boundaries ([interpretation](../../evidence/lab03c/INTERPRETATION.md)). Notice recall stays 100%; 3D still misses one synthetic review flag. The fixed precision gate authorizes no automatic acceptance; review minutes remain assumptions.

**Fallback:** the saved paired evidence and packaged response receipts. The base deployment for these runs is deleted; do not recreate it in the room.

**Common errors:** see the [Lab 3C and 3D notes](lab03cd-notes.md). An appetite answer that says accept, deny, cover or pay is invalid and goes to review.

**Clean-up:** the Track B offline path creates no cloud resource. Any separately planned live session deletes its Managed Compute base the same day and records it in [RESOURCES.md](../../evidence/RESOURCES.md) and [SPEND.md](../../evidence/SPEND.md). Keep shared tuned deployments until their owning tasks authorize cleanup.

#### Both tracks: the hosted agent hill-climb

**Timing:** the last 15 minutes of each team's 60 minutes. Each guide ends with the same workflow run as a Microsoft Foundry hosted agent: an orchestrator model calls the extractor and coder as function tools, and the rules and the review queue stay in code ([hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents); [3A, the hosted agent version](../labs/lab03a.md#the-hosted-agent-version-a-measured-hill-climb)). Participants follow a read-only path. For 3A, they run [step 11](../labs/lab03a.md#11-run-the-hosted-agents-code-offline) (the offline tests), then open the saved results directly: the [gate report](../../evidence/v2/hc5/3A/gates.md), the [hill-climb chart](../../evidence/v2/hc5/3A/hillclimb.png) and the [optimizer route receipt](../../evidence/v2/hc5/R1-optimizer-route.json). For the other labs, they read [3B step 11](../labs/lab03b.md#11-read-the-hosted-agents-gate-report), [3C step 10](../labs/lab03c.md#10-read-the-hosted-agents-gate-report) and [3D step 11](../labs/lab03d.md#11-read-the-hosted-agents-gate-report). The commands in 3A steps 12, 13 and 14 (package and deploy the agent, measure a rung, run Agent Optimizer and deploy its candidate), and the "Measure a rung yourself" step in 3B, 3C and 3D, are the optional live path, for the facilitator only: they create a hosted agent and model deployments, and one development pass for 3A took about 30 minutes and USD 6 to 7 in tokens in the build ([3A time and cost](../labs/lab03a.md#the-hosted-agent-version-a-measured-hill-climb)).

**Pre-check:** from the repository root, `.\.venv\Scripts\python.exe -m pytest labs/lab03_agents/tests -q` passes (128 tests in about two minutes on 16 Dec). It drives the real agent loop with fake specialists, so it calls no model.

**What to click:** the workshop home page, scroll to **Hill-climb board**, and open the card for the team's lab (Card disputes, Settlement exceptions, Complaints and notices, or Claims and submissions). Open its **evidence** link to show the gate report, then the lab's hill-climb chart: [3A](../../evidence/v2/hc5/3A/hillclimb.png), [3B](../../evidence/v2/hc5/3B/hillclimb.png), [3C](../../evidence/v2/hc5/3C/hillclimb.png) or [3D](../../evidence/v2/hc5/3D/hillclimb.png).

**What to say (all four):** "Agent Optimizer proposes changes to the instructions, the tool descriptions or the model, scored on a small optimizer split. The decision is made on development cases it never saw, with paired intervals and the same gates as the model lane. A tuned-adapter rung was planned and not run: no adapter was trained within its time-box, so no tuned-adapter gain is claimed" ([Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview); [3A ledger](../../evidence/v2/hc5/3A/ledger.md)).

**What to say (3A):** "The optimizer's best candidate rewrote the tool descriptions. On development, correct straight-through stayed at 10.6%, +0.0 points (-1.2 to +1.5), and on two cases it raised a clock flag less often. Two gates failed, so the baseline stays" ([3A gates](../../evidence/v2/hc5/3A/gates.md)).

**What to say (3B):** "Here the rules, not the models, set the limit: with perfect specialists only 2 of 120 cases could go straight through, and the baseline agent's rate, 1.7%, equals that ceiling. So read ticket accuracy, 76.7%, and escaped errors, 0.0%" ([3B gates](../../evidence/v2/hc5/3B/gates.md)). Say the scope limit in one clause: two of the 43 primary break codes are left out, because a rejected instruction never reaches matching. Then the optimizer rung: "Its best candidate swapped the orchestrator for the larger gpt-5.4. On development, correct straight-through stayed at the ceiling, ticket accuracy moved -1.7 points with a 95% interval of -5.0 to +1.7, so no significant difference, and schema validity fell from 98.9% to 98.3%. Two gates failed, so the baseline stays, and the bigger model cost USD 0.096 a case against 0.035. When the rules set the ceiling, a bigger model only adds cost" ([3B gates, R1 section](../../evidence/v2/hc5/3B/gates.md)).

**What to say (3C):** "The first agent here that releases cases. Each fold's release policy was set to reach 95% precision on the other four folds, and it met that target in every fold. On the tickets it actually released, 63 of 64 were correct: 98.4%, with a 95% interval of 94.7% to 100%. One fold, 13 of 14, came in at 92.9%, which is why we report the measured number and not the target. Correct straight-through is 28.0% against a 34.7% ceiling, and each accepted case costs about USD 0.105. Issue codes are not scored, because these complaint rows carry no linked code gold, so this result leaves out the hardest part" ([3C gates](../../evidence/v2/hc5/3C/gates.md); [released tickets per fold](../../evidence/v2/hc5/3C/R0-development.json)). Then the optimizer rung: "Its best candidate rewrote the instructions. Correct straight-through rose 4.0 points, with a 95% interval of +0.9 to +7.6, so the improvement gate passed. But on 3 cases it raised the clock and notice flags less often, so the flag gate failed and the baseline stays. A real gain on one metric does not outweigh a dropped escalation" ([3C gates, R1 section](../../evidence/v2/hc5/3C/gates.md)).

**What to say (3D):** "Claims reach 35.6% correct straight-through against a 48.0% ceiling, and every submission goes to a person by design. Escaped errors are 5.6%, so nothing is released. None of the optimizer's three candidates beat the baseline, so there was nothing new to measure" ([3D gates](../../evidence/v2/hc5/3D/gates.md)). If asked about the claim tickets: they are scored against the tickets the tools can produce, because no coder proposes peril codes; against the full business ticket, 10.2% match.

**Fallback:** the participant path above is already read-only: the offline tests and the saved reports. Do not create hosted agents or deployments in the room; the build's are recorded in the [serving receipts](../../evidence/v2/hc5/serving/). For a planned live demo, deploy the day before with 3A step 12, and delete the agent, its role assignment and its deployments the same day, recording each deletion in [RESOURCES.md](../../evidence/RESOURCES.md).

**Common errors:** an HTTP 500 on the first call usually means the agent's Foundry User role is missing or has not propagated, or the package is missing a schema or prompt (in the build, a package missing one coder's files failed this way). `azd ai agent optimize deploy` is refused for a code-deployed agent: use `azd ai agent optimize apply`, then `azd deploy` ([route receipt](../../evidence/v2/hc5/R1-optimizer-route.json)). A rung run that stops part-way resumes with the same command; a changed agent version stops the resume by design.

### Day 2, 11:30 Lab 4 MAI hill-climb

**Timing:** 60 minutes: MAI-2 hands-on for 45 minutes, then a 15-minute MAI-3 demo. **Guides:** [MAI-2](../mai/mai-02-fine-tune-mai-code-with-rft.md) and [MAI-3](../mai/mai-03-mai-agent-hill-climb.md). **Background:** the [Lab 4 guide](../labs/lab04.md), which records the first MAI fine-tuning run. **Notes:** [Lab 4 notes](lab04-notes.md).

**Pre-checks:** re-run readiness. From the repository root, `.\.venv\Scripts\python.exe -m pytest labs/mai02/tests -q` passes (11 tests, about 15 seconds in the build) and `.\.venv\Scripts\python.exe -m pytest labs/mai03/tests/test_agent_loop.py labs/mai03/tests/test_run_tests.py -q` passes (20 tests, a few seconds). Read the [T79 evidence pack](../../evidence/lab04/t79/README.md) and the [MAI-3 dispositions](../../evidence/v2/hc6/dispositions.md) first.

**Where to click:** in VS Code, open `labs/mai02/mai02_rft_mai_code.ipynb`, select **Select Kernel**, then **Python Environments**, then the workshop `.venv`. Run the cells in order with **Shift+Enter**; each notebook section is one numbered Do step in MAI-2. For the MAI-3 demo, open the site's hub, the **MAI models** tab, then **MAI-3: MAI agent hill-climb**. Show the result box at the top, then the rungs table, then the [ledger chart](../../evidence/v2/hc6/ledger/hillclimb.png) and the [gate report](../../evidence/v2/hc6/ledger/gates.md).

**What to say (MAI-2):** "Reinforcement fine-tuning learns from a grader, not from example answers. MAI-Code-1.1-Flash cannot be deployed untuned, so the base score is the training job's own Step 0 evaluation, on the same 40 frozen tasks with the same grader, paired per task."

**Numbers (MAI-2):** the base at Step 0 passed 17 of 40 frozen test tasks (42.5%); the tuned model at the final step passed 16 of 40 (40.0%). The paired difference is -2.5 points (95% interval -12.5 to +5.0): no significant difference ([scorecard](../../evidence/lab04/t79/main2/scorecard.json)). The build's training run cost USD 900 ([spend log](../../evidence/SPEND.md)). Serving lesson: with role `system` and no reasoning effort, 39 of 40 answers spent every token on reasoning and returned nothing; role `developer` with effort `low` let every answer finish ([MAI-2, serving the tuned model](../mai/mai-02-fine-tune-mai-code-with-rft.md#serving-the-tuned-model-the-lesson)).

**Then say:** "No significant difference is a result, and we report it. The first task set was too easy: the tuned model and a different frontier reference both passed 20 of 20, and there was no base score. The second set was built to leave headroom, and RFT still did not move it. Keep the base and look for a better lever."

**What to say (MAI-3):** "We climb the whole agent: model, instructions, tool and reasoning setting. A rung is promoted only when it beats the incumbent on development with a paired interval and passes the gates."

**Numbers (MAI-3):** the baseline agent scored a mean repair reward of 0.400 on 40 development tasks with 3 rollouts. Gate 1 failed (60 percent of attempts failed, above the 25 to 50 percent band), so the RFT rung was skipped. Agent Optimizer's one candidate scored 0.425: +0.025 (-0.050 to +0.100), no significant difference, rejected at G2 and G3. Swapping the model to MAI-Code-2-Flash gave 0.490 (+0.091, interval -0.017 to +0.199), no significant difference; MAI-Thinking-1 gave 0.117, lower. Nothing was promoted, so the baseline stays, and the sealed final check was not run. All of these are synthetic development-set results ([dispositions](../../evidence/v2/hc6/dispositions.md)).

**Then say:** "The model swaps are comparators, not candidates. We saw them on the same development rows, so choosing one would need a held-out check this lane does not have."

**What to point at:** what you can tune and what you can only call, in [MAI-1](../mai/mai-01-meet-the-mai-models.md); MAI-2's serving table.

**Fallback:** every MAI-2 and MAI-3 step runs offline from committed evidence, with no Azure sign-in. If a kernel fails, show the rendered notebooks on the site (**Notebooks (read-only)**, then MAI-2 or MAI-3). Never show a score the evidence does not contain.

**Clean-up:** none for the session: it creates no Azure resource. The build's MAI deployments, hosted agent and role assignment are recorded as deleted in the [resource ledger](../../evidence/RESOURCES.md).

### Day 2, 13:15 Lab 5 Serving choices

**Timing:** 60 minutes. **Guide:** [Lab 5](../labs/lab05.md). There is no separate notes file; this section is the facilitator view.

**Pre-check:** `.\.venv\Scripts\python.exe -m pytest labs/lab05/tests -q` passes.

**Where to click:** [Microsoft Foundry portal](https://ai.azure.com), your project, **Build**, **Models**, **Deployments**, then the **Serverless** and **Managed-compute** tabs ([screenshots](../images/lab05/README.md)). Quota: **Manage**, **Quota**, **Managed compute**.

**What participants run:**

```powershell
# One call to the deployment with no fine-tuning (a fraction of a cent)
.\.venv\Scripts\python.exe labs/lab05/call_base.py --deployment '<your-base-deployment>' --calls 1

# Break-even calculator (offline)
.\.venv\Scripts\python.exe labs/lab05/serving_costs.py --items 100000 --input-tokens 1500 --output-tokens 150

# Managed Compute quota check (read only, free)
.\.venv\Scripts\python.exe labs/lab05/check_v4.py --out outputs/lab05/v4.json
```

**What to say:** "Serverless bills per token, plus an hourly hosting fee for a tuned model. Managed Compute bills GPU-hours whether you call it or not. The break-even depends on your volume" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management), [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

**What to point at:** the break-even output at the team's own volumes. The LoRA adapter route on Managed Compute ran once in the build, as a demonstration only: a 10-step partial checkpoint from a cancelled RFT job, served on a LoRA-enabled target and then deleted. Show the captures in [Lab 5 step 6](../labs/lab05.md#6-check-v4-managed-compute-quota-and-the-gpt-oss-120b-route) and say plainly that it makes no quality claim. The LoRA template appears only in the adapter flow, not in the catalog form.

**Fallback:** `RUN_CLOUD = False` and the saved receipts.

**Common errors:** `401` or `403`: the identity lacks the Foundry User role. `404`: the deployment name is wrong or deleted. `--rate is required`: add `--rate`.

**Clean-up:** delete adapter deployments before their target; rerun `check_v4.py` to confirm nothing is left.

### Day 2, 14:15 M3 Governance and risk clinic

**Timing:** 45 minutes. **Guide:** [M3](../concepts/03-governance-and-risk.md), which has its own minute-by-minute plan ([running the clinic](../concepts/03-governance-and-risk.md#7-running-the-clinic-45-minutes)).

**What to say:**

- SR 11-7 was replaced on 17 April 2026 by SR 26-2, which puts generative AI out of its scope ([SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm)). Many firms still use its validation vocabulary; confirm your firm's own standard.
- Global training copies data and weights to where training runs ([training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)).
- The use of model outputs as training data is a question for Legal.
- Run a safety evaluation of every tuned model ([safety evaluation](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation)).

**What to point at:** the [evidence flow diagram](../images/diagrams/04-before-after-evidence-flow.png): the evidence pack is the outcomes-analysis record.

### Day 2, 15:15 Capstone

**Timing:** 75 minutes. **Template:** [decision record](../capstone/decision-record.md). **Model answer:** [worked example](../capstone/worked-example.md).

**What to say:** "Fill in one record for one workflow. Every number links to an evidence file. Choose for each step: keep the prompt, add retrieval, tune the extractor, tune the coder, or stop." Then: "Under section 7, fill in the climb behind each decision: one row per attempt from your ledger, the gate that decided it, and the priced reason to stop or go on. A rung you did not run says so."

**What to click:** the worked example's [climb behind each decision](../capstone/worked-example.md#the-climb-behind-each-decision): an extraction climb that stopped at G1 because the base had no headroom, and coding rungs that were not completed. Point out that no gain is claimed for either, and that the decisions above it still rest on the earlier paired comparison.

**What to watch for:** a claimed improvement whose interval includes zero; a synthetic score with no realistic result beside it; success thresholds set after seeing the results; a ledger that lists only the attempts that worked.

### Day 2, 16:30 Readouts and next steps

**Timing:** 30 minutes. Each team gives three sentences: the decision for each step, the evidence that decides it, and the first MVP threshold.

## Optional Day 3: preview lanes

**Guide:** [Day 3](../labs/day03-preview.md). **Notes:** [preview notes](T11-PREVIEW.md). Run it only when preview access is approved for the delivery project. Do not submit preview access forms without the account owner's approval.

**Offline checks:**

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip check
& $py -m labs.preview.programmed_smoke --output outputs/day03-offline-001
```

**What to say:** the Programmed Training smoke in the build made 2 updates and 32 sampling calls, and the held-out scores did not change, so there is no improvement claim ([Day 3 guide](../labs/day03-preview.md)).

**Fallback:** the saved smoke receipts. The build sessions and checkpoints are deleted, so a live repeat needs a new session.

## Round 2 results

> **Round 2 results (updated 16 December 2026).** Round 2 is published for two packs only: Track A extraction and Track B coding, in the [scoped round-2 scorecard](../../evidence/round2/scorecard.md) (on the site: Results, Round 2). The other two packs were outside that scoped measurement. The untuned model ran on Managed Compute and the tuned model serverless, so say "the model you can run without fine-tuning compared with the model you run after fine-tuning". Round 3 closed time-boxed on 17 December 2026: A-code selected epoch 2 on validation data, A-extract and B-code are `fallback_required`, and B-extract's grid is incomplete. The A-code held-out comparison captured the untuned model (100 of 100 sealed-v3 items) but no tuned answers, so round 3 claims no gain, no-gain result or regression ([final round-3 report](../../evidence/round3/RESULTS-R3.md)).

| Lab | Round 1 result (stays as published) | Round 2 result |
|---|---|---|
| Lab 1 | [Lab 1 session](#day-1-1315-lab-1-document-to-data-extraction) | Track A extraction: [scoped round-2 scorecard](../../evidence/round2/scorecard.md). Track B: not measured in round 2 |
| Lab 2 | [Lab 2 session](#day-1-1515-lab-2-large-taxonomy-coding) | Track B coding: [scoped round-2 scorecard](../../evidence/round2/scorecard.md). Track A: not measured in round 2 |
| Lab 4 | [Lab 4 guide](../labs/lab04.md): the first run, tuned 20 of 20, no base score | [MAI-2](../mai/mai-02-fine-tune-mai-code-with-rft.md): no significant difference on 40 frozen tasks; taught in the [Lab 4 session](#day-2-1130-lab-4-mai-hill-climb) |

For the V2 same-serving climb on gpt-oss-120b, use the hub's **Hill-climb board**: it shows each rung's status with its evidence, including the rungs that were time-boxed.

Keep the same rules for every round: put the round-1 result beside the later result, report runs that did not improve, claim an improvement only when the paired 95% interval excludes zero, and put the realistic-set result beside every synthetic score.

## After the event: clean-up

1. List every resource the event created in [RESOURCES.md](../../evidence/RESOURCES.md). It is the record of what exists, who owns it and when it must go.
2. Delete each team's tuned deployments with `fsi_ft cleanup --name <name> --execute`. Tuned deployments bill hosting every hour ([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).
3. Delete every Managed Compute deployment and confirm it is absent ([delete the deployment](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#delete-the-deployment)).
4. Cancel any job still running with `fsi_ft sft cancel <job-id>`.
5. Record each deletion, with the time, in RESOURCES.md and SPEND.md.

## Sources

- Workshop plan (internal build note omitted) and [agenda](../AGENDA.md)
- Per-lab facilitator notes: [Lab 0](lab00-notes.md) · [Labs 1 and 2](lab01-lab02.md) · [Labs 3A and 3B](lab03ab-notes.md) · [Labs 3C and 3D](lab03cd-notes.md) · [Lab 4](lab04-notes.md) · [preview lanes](T11-PREVIEW.md)
- Build evidence: [Build checks](../../evidence/CHECKS.md) · [timings](../../evidence/TIMINGS.md) · [spend](../../evidence/SPEND.md) · [resources](../../evidence/RESOURCES.md)
- [Lab 0 retention cleanup](../../evidence/lab00/retention-cleanup.json)
- Microsoft Learn: [fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview) · [RBAC for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry) · [quota how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/quota) · [deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models) · [deploy on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed) · [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview) · [cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management) · [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning) · [fine-tuning safety evaluation](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation)
- [SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm)
- [Microsoft Foundry Models pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
