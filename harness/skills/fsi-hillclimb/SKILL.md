---
name: fsi-hillclimb
description: >-
  Guides a measured, approval-gated hill climb of one FSI use case on this
  workshop's harness: freeze the five-split contract and evaluation policy,
  record an R0 baseline, then climb R1 configuration, R2 SFT adapter, R3 RFT
  adapter, R4 agentic RFT, R5 cost-down and a single sealed final, with gates
  G1 to G7 and an append-only ledger. Covers the model lane (gpt-oss on Managed
  Compute with LoRA adapters) and the MAI hosted-agent lane, and says plainly
  which rungs are still pending. Use for planning a climb, running the offline
  dry run, submitting guarded training, or deciding the next rung.
license: Apache-2.0
---

# fsi-hillclimb

Climb one use case one rung at a time: **contract and policy, R0 baseline, R1
configuration, R2 SFT, R3 RFT, R4 agentic RFT, R5 cost-down, sealed final**.
Every rung is a candidate package scored against the incumbent on the same
development split by the harness gates. A rung that fails its gates is recorded
and the incumbent stays. Stopping after R0 or R1 is a valid outcome: tuning is
not the definition of success.

This skill is adapted from `mai-agent-hillclimb` (Apache-2.0). See
[NOTICE.md](NOTICE.md) for attribution and what changed.

`SKILL_ROOT` below is the folder that holds this file. Commands run from the
root of the workshop repository (the folder that contains `harness/` and
`data/packs/`).

## What runs today and what is pending

Say this to the user before planning a live climb. `plan` prints the same status
per rung.

| Part | Status |
|---|---|
| Contract, policy, ledger, gates G1 to G7, offline dry run | Works (dry run uses SIMULATED scores) |
| Guarded SFT or RFT submission (`climb.py train`) | Works; it wraps `run_training`, so G1 and G7 are recorded first |
| Managed Compute target, adapter deployment, same-serving scorer | **PENDING HC-2, UNVERIFIED.** `deploy_managed_compute` raises `NotImplementedError`. The live model lane stops after the dry run |
| Hosted MAI agent, its scorer, Agent Optimizer route | **PENDING HC-6, UNVERIFIED.** The project has no hosted agent. The live MAI lane stops after the dry run |
| R4 RFT with tools | **PENDING HC-6, UNVERIFIED.** `fsi_ft rft submit` has no tools option; HC-1 probes were accepted and cancelled before training |
| R5 cost-down decision | **PENDING, UNVERIFIED.** The engine has no non-inferiority rule; report cost-down only as a descriptive comparison |
| UC2-B live climb | **BLOCKED** until the scorer declares an outcome mapping between the legacy development schema and the round-3 schema (see the use-case file) |

## Rules that apply at every step

- **A human approves every step.** Before each step, state what it does, what it
  reads and writes, whether it can cost money and roughly how much, and which
  gate decides it. Wait for an explicit yes. `climb.py dry-run` asks at each
  step; `--yes` is only for the offline dry run, where nothing is billable.
- **Billable steps need both flags and a named approver.** Training goes only
  through `climb.py train ... --execute --approve-billable -- <harness submit
  arguments>`. It calls `fsi_ft.hillclimb.run_training`, which refuses without
  both flags (G7), checks a passing G1 for the current incumbent, writes the
  receipt, refuses unless `--training-file` and `--validation-file` hash to the
  receipt's frozen `train` and `validation` splits, then runs
  `python -m fsi_ft <sft|rft> submit` and records the job ID.
  Put the printed `training_receipt_id` and `job_id` in the attempt config.
  Steps with no harness flag yet (an Agent Optimizer job, hosting an agent,
  creating Managed Compute) are still billable: record the approver, the cap and
  the estimate in the ledger note before starting them, and never run them from
  this skill.
- **Use the harness engine, not a second optimizer.** Decisions come from
  `python -m fsi_ft hillclimb` (or `fsi_ft.hillclimb` in Python). Do not use any
  `optimize/run.py` script, and do not hand-edit ledger records.
- **Freeze before you measure.** Verify the five-split contract and freeze the
  evaluation policy with `python -m fsi_ft hillclimb-policy` (rung P0 in `plan`)
  before the first score. Replace the use case's placeholder SLA limits first.
  A changed contract or policy starts a new ledger.
- **Record headroom for the current incumbent before training.** After R1
  promotes a configuration, record a new `--stage baseline` for it before R2 or
  R3; RFT headroom needs `"rft": true` and 3 repeats.
- **Keep the splits apart.** Prompt search reads only `optimizer`. Training reads
  `train` and `validation`. Gates read `development`. `sealed_final` is opened once.
- **Check schema compatibility.** If the contract's `provenance.schema_limitation`
  says development uses a different schema from the other splits, the scorer must
  declare and version its outcome mapping before R0. Otherwise stop.
- **Keep failures.** Every scheduled case and repeat is scored. Failed attempts
  stay in the ledger. Missing usage or cost is unknown, never zero.
- **Never present SIMULATED output as evidence.** The dry run stamps its charts
  and pages; keep the stamp when you copy them.
- **Credentials.** Use Microsoft Entra ID sign-in. Never write keys or tokens into
  use-case files, ledgers or reports.

## Entry

1. Pick the use case. Bundled: `uc2-b` (UC2 Track B, code classification).
   Read [use-cases/uc2-b.json](use-cases/uc2-b.json), including its
   `schema_limitation`, as the pattern for a new one.
2. Show the plan and agree the rungs you will attempt:

   ```powershell
   python <SKILL_ROOT>\scripts\climb.py plan --use-case uc2-b
   ```

3. Rehearse offline. [Step 3](README.md#step-3-rehearse-the-climb-offline)
   checks the available inputs and freezes the bundled practice policy.
   In the public copy, `checked-contract.json` is explicitly `incomplete`.
   Four UC2-B splits are verified. The sealed final has a hash reference
   only. Never claim a G6 result from the rehearsal. A source checkout
   with all five splits checks the full contract. The scores are
   **SIMULATED** and training stops before upload. No cloud call is made.
   `--output` must be a new folder inside the repository.

   ```powershell
   python <SKILL_ROOT>\scripts\climb.py dry-run --use-case uc2-b --output outputs\hillclimb\uc2-b-dry-run
   ```

4. Climb for real only for the rungs whose status is not PENDING or BLOCKED,
   with the commands from `plan` and the references below. Resume from the
   ledger, not from memory.

## Rung routing

| Rung | Read | Cost | Exit evidence |
|---|---|---|---|
| P0 contract and policy | [Ladder and gates](references/ladder-and-gates.md) | Offline | Contract verified, `evaluation-policy.json` frozen with your SLA |
| R0 baseline | [Ladder and gates](references/ladder-and-gates.md), then your lane | Inference; creating the hosting is billable | Baseline ledger record with G1 headroom |
| R1 configuration | [Model lane](references/model-lane.md) or [MAI lane](references/mai-lane.md) | Model lane: inference. MAI lane: Agent Optimizer is billable | Attempt record, decision promote or reject |
| R2 SFT adapter | [Model lane](references/model-lane.md) | Billable (G7) | Headroom record, training receipt, adapter scored on the same target, attempt record |
| R3 RFT adapter | Your lane | Billable (G7) | RFT headroom (25 to 50% base failure), receipt, attempt record |
| R4 agentic RFT | Your lane | Billable (G7) | Pending HC-6; record the rung as skipped with the reason |
| R5 cost-down | Your lane | Billable | Pending; descriptive comparison only |
| Sealed final | [Ladder and gates](references/ladder-and-gates.md) | Inference on hosting that must still exist | `final_test_started` then one final record (G6) |

Install the skill into another repository with
[README.md](README.md) (`climb.py install --target <repo>`).

## Sources

- Workshop plan, V2.5 gates and V2.6 platform facts: `the build plan (not published)` in the workshop repository.
- Harness API and gate definitions: `docs/HILLCLIMB_API.md` in the workshop repository.
- HC-1 probe evidence: `evidence/v2/hc1/` in the workshop repository.
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Reinforcement fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
