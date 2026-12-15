# HC-2 live dry run: one Managed Compute target, base and two adapters

**14 December 2026, East US 2 build project.** This run tested the HC-2 harness end to end on live Managed Compute. It made one gpt-oss-120b LoRA target and two adapters. It scored the base and both adapters on the same target, ran Content Safety on every input and output, and then deleted the adapters first and the target last.

**This is a serving and plumbing test, not a quality result.** The two adapters are partial RFT checkpoints from T11's cancelled Lab 2 pilot (10 steps and 5 steps). See the [pilot record](../../lab02/preview/oss120b-pilot-v3/README.md). Neither adapter is a finished model, so these scores support no fine-tuning claim.

## What ran

| Step | Code | Result |
|---|---|---|
| Plan | [`plan.json`](plan.json), `ServingPlan` in [`managed.py`](../../../harness/fsi_ft/managed.py) | 2 x H100_80GB, `GlobalManagedCompute`, capacity 1. Lifetime 100 minutes; estimate USD 26.37 against a USD 30 budget. Owner T88 |
| Base pin check | `resolve_base_model`, `list_project_models` | Both adapters were trained on `openai--gpt-oss-120b` version 7, which matches the plan |
| Approval (G7) | [`hc2_dry_run.py`](../../../labs/lab05/hc2_dry_run.py) | Started with `--execute --approve-billable` as durable job J1339 |
| Create target | `ManagedServing.create_target`, `wait_target` | Create sent 15:10:10Z; `Succeeded` at 15:33:06Z (about 23 minutes). Served `NoAutoUpgrade`, 2 accelerators per instance |
| Create adapters | `ManagedServing.create_adapter` | `fsi-hc2-rft10-88a` ready at 15:34:39Z (about 1.5 minutes); `fsi-hc2-rft5-88a` ready at 15:36:13Z. Both were listed on the target |
| Smoke test | `managed.smoke` | All three names answered: base 3.9 s, adapters 2.4 s and 1.3 s |
| Score | `score_arms` and `summarize` in [`same_serving.py`](../../../harness/fsi_ft/same_serving.py) | 150 calls in 101 s (50 items x 3 arms, one call at a time). 0 errors, 150 of 150 outputs parsed, all `finish_reason: stop` |
| Content Safety | [`content_safety.py`](../../../harness/fsi_ft/content_safety.py) | 300 checks (150 inputs, 150 outputs): 0 flagged, 0 errors |
| Teardown | `ManagedServing.teardown` | Adapters confirmed absent at 15:39:21Z and 15:40:23Z, then the target at 15:41:59Z. Nothing was left on the target |
| Guard | `python -m fsi_ft.managed guard` (job J1340) | Exited at 15:42:01Z: "run already tore down" |

The target was live for about 32 minutes (15:10:10Z to 15:41:59Z). That gives an estimate of USD 8.39 (0.53 hours x 2 GPUs x USD 7.91 per GPU-hour) ([prices](../hc1/prices.json)). This is an estimate, not an invoice; see [SPEND.md](../../SPEND.md).

## Scores (development subset, no quality claim)

**Data.** A seeded subset of 50 items (seed 20261214) from the a-code development split, with its own prompt. The case IDs and the file hash are in [`scores.json`](scores.json).

Under the V2 five-split contract, the development split is the original frozen `data/packs/a-code/test.jsonl`, the set every gate decision uses ([PLAN V2.5](../../../docs/PLAN.md#v25-gates-and-data-contract); `prepare_pattern_contract` in [`splits.py`](../../../harness/fsi_ft/splits.py)). `val.jsonl` is the validation split, kept for checkpoint choice. The sealed final set was not opened. Nothing was selected or tuned on these scores. Each output must be one JSON object, and its `code` must match the gold code exactly.

**Settings.** Every arm used `reasoning_effort: low` and `max_tokens: 4000`. They were sent one after another: all base calls first, then each adapter in plan order.

| Arm | Called as | Accuracy | Paired difference vs base (95% CI) | Latency p50 / p95 (s) | Prompt / completion tokens |
|---|---|---|---|---|---|
| Base (untuned) | `fsi-hc2-lora-88a` (target) | 0.78 | | 0.37 / 0.60 | 110,205 / 2,454 |
| 10-step RFT checkpoint | `fsi-hc2-rft10-88a` (adapter) | 0.82 | +0.04 (-0.06 to +0.16): no significant difference | 0.55 / 0.84 | 110,205 / 2,778 |
| 5-step RFT checkpoint | `fsi-hc2-rft5-88a` (adapter) | 0.78 | 0.00 (-0.12 to +0.12): no significant difference | 0.48 / 0.87 | 110,205 / 2,536 |

The intervals come from a paired percentile bootstrap over the same 50 cases (2,000 resamples, seed 42). The scorer now uses the case-clustered bootstrap with 10,000 resamples by default, which keeps every repeat. With one repeat per case, `same_serving.summarize(rows, base_label="base", n_resamples=2000)` on [`rows.jsonl`](rows.jsonl) reproduces these intervals exactly. The test `test_committed_dry_run_scores_reproduce_from_rows` checks this. With 50 items and one repeat, this run cannot detect small differences. HC-4 scores finished adapters on the full development split, with the repeats that G2 requires.

**Read with care:**

- **Reasoning tokens.** The service reported `reasoning_tokens: 0` on every call, at about 52 completion tokens per call. Whether Managed Compute counts gpt-oss reasoning in `completion_tokens_details` is UNVERIFIED. Don't read the 0 as "no reasoning".
- **Latency.** These outputs are very short. The latencies here are not the tokens-per-second figures in PLAN V2.6, which used 600-token answers.
- **Echoed model.** The scorer never reads the echoed `model` field, which names the base model or an `rp-<hash>` name, never the deployment (PLAN V2.6).

## Files

| File | What it holds |
|---|---|
| [`plan.json`](plan.json) | The fixed plan: names, template, pinned base, adapters, owner, lifetime, budget and reasoning settings |
| [`lifecycle.json`](lifecycle.json) | The sanitized receipt: request body, route and API version, timestamps, the base pin check, smoke results, every event, and teardown confirmations |
| [`serving.md`](serving.md) | The V2.5 serving record: target, template, pinned base version, adapter IDs and API versions |
| [`scores.json`](scores.json) | Dataset hash and case IDs, arm settings, per-arm summary, paired intervals and the Content Safety summary |
| [`rows.jsonl`](rows.jsonl) | One row per call: case, arm, score, parsed code, usage, latency, finish reason, error, and the input and output safety results |
| [`route-checks.json`](route-checks.json) | Read-only route checks: ARM list calls on three API versions, and Content Safety on the account endpoint with Entra |

## Platform observations from this run

- **Template label.** The target reports the template as `labels/latest`, not a resolved version. HC-1 saw registry versions 4 and 5 for this template ([templates](../hc1/templates.json)). So `serving.md` records the label as served.
- **REST fallback.** ARM list calls for `managedComputeDeployments` and `adapterDeployments` returned HTTP 200 on `2026-09-15-preview`, `2026-11-15-preview` and `2026-11-01` ([route checks](route-checks.json)). The run itself used the SDK route (`2026-11-15-preview`). A create through the REST fallback is UNVERIFIED live; only its offline tests ran.
- **Content Safety.** `text:analyze` and `text:shieldPrompt` (api-version `2024-09-01`) answer on the Foundry account endpoint with an Entra token for `https://cognitiveservices.azure.com/.default`. No separate Content Safety resource is needed ([route checks](route-checks.json), [quickstart](https://learn.microsoft.com/azure/ai-services/content-safety/quickstart-text)).
- **Timings.** Provisioning took about 23 minutes, and each adapter took about 1.5 minutes. Both match HC-1. Deleting both adapters and the target took about 4 minutes.

## How to repeat it

This folder is a completed run's evidence, and the runner refuses to write into it again. To repeat the run:

1. Copy `plan.json` to a new folder, for example `outputs/hc2-run2/plan.json`.
2. Give the target and both adapters new names in the copy.
3. Check the plan, then start the run:

```powershell
python -m fsi_ft.managed plan --plan outputs/hc2-run2/plan.json --receipt outputs/hc2-run2/lifecycle.json
python labs/lab05/hc2_dry_run.py --plan outputs/hc2-run2/plan.json --out outputs/hc2-run2 --execute --approve-billable
```

Run the second command as a durable job, and keep it alive until teardown.

The receipt guards against these mistakes:

- It never sends a create twice for the same name, even when that deployment is now absent. The first attempt stays the evidence. To recreate a deployment, give it a new name in the plan.
- It never reuses or deletes a target or adapter it did not create. It checks the account, the request, the target's model, template and creation time, and each adapter's source model, target and creation time.
- A create counts as this receipt's only when the create call returned success. A refused create, or one that failed with no answer, owns nothing.
- It adds each deployment to [`evidence/RESOURCES.md`](../../RESOURCES.md) before it sends the create, with the status `create_requested`. It then sets the status to `active` (created), `create_rejected` (a definite refusal, so nothing exists and the row is closed) or `create_outcome_unknown`. A process killed mid-call leaves `create_requested`, and the cleanup sweep lists that row for manual cleanup too.
- It changes only the row it wrote. The receipt saves that row's created time, owner task and delete-by (`registry_row`) before the row is written, and every later status change matches all three. If the registry already has an open row for the same name that this receipt did not write, for example an unresolved create from an earlier receipt or from another account that shares the registry, it refuses the create before sending it and leaves that row alone. That row can stand for a live deployment, so only a person closes it.
- If the process stops after writing the row but before saving `create_requested_at`, no create was sent. Teardown then sets that row to `not_sent`, which closes it, and reports "No create was sent". Running the create again reuses the row.
- A refused create has nothing to clean. Teardown and the guard report `nothing_owned` and exit 0, so the manual-cleanup signal is kept for real cases.
- The creation time (`systemData.createdAt`) is recorded the first time a GET finds the deployment. It must fall inside this receipt's create call, from `create_requested_at` to `create_accepted_at`, with 30 seconds' allowance either side. ARM stamps it while it handles the request: this run's target was requested at 15:10:10Z, created at 15:10:10.397Z, and the call returned at 15:10:20Z ([`lifecycle.json`](lifecycle.json)). So a same-name deployment that someone else creates later is refused, however long after. The adapter window is tested offline only, because this run's receipt predates adapter creation times.

**A create with no answer.** A create can end without a clear refusal: a timeout, a dropped connection, HTTP 408, 429 or 5xx, Ctrl-C, or a process stopped while the call was out. The service may still have made the deployment, and a GPU target bills from creation. The harness does not adopt or delete it. Instead it:

- sets its [`evidence/RESOURCES.md`](../../RESOURCES.md) row (written before the create, with the run's delete-by) to `create_outcome_unknown`, so the cleanup sweep lists it for manual cleanup. A killed process cannot do this, so its row stays `create_requested`, which the sweep lists the same way;
- sets `create_outcome_unknown` in the receipt;
- has teardown and the guard check every create that was sent but got neither a success nor a refusal, including one a killed process left with only `create_requested_at`. They write it under `possible_orphans` in the receipt, with what they saw (present or absent), the time and the manual step. The receipt status becomes `manual_cleanup_required`, and `serving.md` gets a "Manual cleanup" section.

The runner does not retry a teardown that refused on ownership, because a retry gives the same answer. It exits 1 at once. It still retries other teardown errors up to five times.

An adapter the receipt does not own keeps the target alive, because deleting the target would take that adapter's serving away too. So one unanswered adapter create can keep a billing GPU target running until a person acts. Act on it at once.

**If a run dies, or ends with `manual_cleanup_required`:**

1. Run `python -m fsi_ft.managed teardown` with the same plan and receipt. It deletes the owned adapters first, then the target. It prints, and writes to the receipt, every deployment it would not delete (`possible_orphans` and `teardown_refused`), and exits 1 if there are any.
2. For each name it lists, run `python -m fsi_ft.managed status` with the same plan and receipt. It prints each deployment's state, model, target and `createdAt` beside the receipt's create window. A deployment can be this run's only if it serves the plan's model (for an adapter: the plan's source model, on this target) and its `createdAt` falls inside that window: from `create_requested_at` to `create_accepted_at`, or to `create_failed_at` when the outcome is unknown, with 30 seconds either side. If the receipt has neither (the process stopped mid-call), the call ended when the process stopped: take that time from its console or job log. A later `createdAt` means someone else made it.
3. If it is this run's, delete it by hand in the Foundry portal: adapters before their target. If it is someone else's, or you cannot tell, leave it and tell the lead.
4. Run `python -m fsi_ft.managed teardown` again. Once no unowned adapter is left on the target, it deletes the owned target.
5. In `evidence/RESOURCES.md`, set the row's status (`create_requested` or `create_outcome_unknown`) to `deleted`, or to `already_absent` if the deployment never appeared. Log the deletion in `evidence/SPEND.md` as usual.

The receipt above predates these rules: it has no `create_accepted_at` field. It is complete (`status` is `deleted`), so nothing reads it again.

## Sources

- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- [Adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Deploy models on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Content Safety text quickstart](https://learn.microsoft.com/azure/ai-services/content-safety/quickstart-text)
- [Content Safety harm categories](https://learn.microsoft.com/azure/ai-services/content-safety/concepts/harm-categories)
- [Prompt Shields](https://learn.microsoft.com/azure/ai-services/content-safety/concepts/jailbreak-detection)
- [Workshop plan, V2.5 and V2.6](../../../docs/PLAN.md)
