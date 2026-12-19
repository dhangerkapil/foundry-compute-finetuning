# Model lane: gpt-oss on Managed Compute

The model lane tunes an open-weight model and serves every candidate on the
**same** Managed Compute target, so the base and each adapter are compared on
identical hardware and serving software.

> **Status: PENDING HC-2, UNVERIFIED.** This repository cannot yet create a
> Managed Compute target, deploy an adapter onto it, or score through it.
> `fsi_ft.deploy.deploy_managed_compute` and `delete_managed_compute` raise
> `NotImplementedError`, and the same-serving scorer is not written. The live
> model lane stops after the offline dry run until HC-2 ships guarded lifecycle
> commands and the scorer. Training submission (`climb.py train`) works today,
> but its adapter cannot yet be deployed or scored on this lane.

## Serving

- One LoRA-enabled target deployment hosts the base model. Calling it by its own
  deployment name gives the untuned base (R0).
- Each tuned adapter is deployed onto that target and called by its adapter
  deployment name. A target holds at most 8 adapters
  ([adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)).
- Inference uses `POST {account endpoint}/openai/v1/chat/completions` with
  `model` set to the target or adapter deployment name
  ([deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)).
- Managed Compute is billed hourly per accelerator while the deployment runs
  ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).
  Creating or keeping a target is billable. There is no harness command or flag
  for it yet (pending HC-2), so record the approver, cap and delete-by time in
  the ledger note, and delete the target when the climb pauses.
- Managed Compute has no built-in Content Safety filter
  ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)),
  so G4 needs an explicit Content Safety check from the scorer.

## Same-serving scorer contract

The scorer (pending HC-2) must emit, per development case and repeat,
`{case_id, repeat_id, score}` where `case_id` is `fsi_ft.splits.input_identity(row)`,
plus usage and latency for G5 and the Content Safety result for G4. Do not
substitute serverless scores for Managed Compute candidates: that changes the
serving runtime and breaks the same-serving comparison.

If the contract records a `schema_limitation` (UC2-B does: development uses the
legacy single-string `code`, the other splits a list of codes), the scorer must
also declare its outcome mapping, for example set equality where a legacy string
equals a one-item list. Version it as the package `grader_version`, record it in
the ledger note, and freeze it before R0. Without it, G2 and G3 would measure
format drift, not improvement, so the climb stops.

## Rungs in this lane

- **R0:** score the target by its own name. Frontier and MAI comparators may be
  shown beside it as labelled package comparisons, not as the incumbent.
- **R1:** prompt search on `optimizer` only, then
  `python -m fsi_ft hillclimb --config attempt-r1.json --root . --output <ledger>`.
  Agent Optimizer cannot optimize agents on connected models, which includes
  Managed Compute ([connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models)),
  so R1 here is the harness prompt search.
- **R2 SFT:** record G1 headroom for the current incumbent
  (`python -m fsi_ft hillclimb --stage baseline ...`), then:

  ```powershell
  python <SKILL_ROOT>\scripts\climb.py train --ledger <ledger> --attempt-id r2-sft --rung sft --execute --approve-billable -- --training-file <train.jsonl> --validation-file <validation.jsonl> --model <base> --journal-dir <dir>
  ```

  It prints `training_receipt_id` and `job_id`. Put both in `attempt-r2.json`
  (`"rung": "sft"`, the candidate package's `job_id` and `adapter_id`), deploy and
  score the adapter on the same target (pending HC-2), then run
  `python -m fsi_ft hillclimb --config attempt-r2.json ...`.
- **R3 RFT:** record RFT headroom first (`"rft": true` in the baseline config, 3
  repeats, 25 to 50% base failure), then `climb.py train --rung rft ... -- ...
  --grader <grader.json>` with a deterministic `python` or `string_check` grader.
- **R4 RFT with tools:** in HC-1, a gpt-oss-120b RFT job with tools and a
  `string_check` grader was **accepted on the project route**
  (`{project-endpoint}/openai/v1`) and cancelled before training; the account
  route refused the token. What is not offered for gpt-oss-120b is the
  **endpoint grader type** (HTTP 400 listing `text_similarity`, `string_check`,
  `score_model`, `python`, `multi`). So tool use is available; endpoint graders
  are not. No tool-using job has trained, and `fsi_ft rft submit` has no tools
  option yet, so this rung is **PENDING HC-6, UNVERIFIED**. Evidence:
  `evidence/v2/hc1/agentic-rft-gpt-oss-120b.json` and
  `evidence/v2/hc1/agentic-rft-gpt-oss-120b-project.json`.
- **R5 cost-down:** **PENDING, UNVERIFIED.** The harness accepts only prompt,
  sft and rft rungs. G2 needs a strictly positive gain and rejects an equally
  good candidate. G5 checks absolute SLA limits and never compares against the
  incumbent's cost. No reviewed non-inferiority rule exists, so a cheaper model
  (for example gpt-oss-20b serverless) is reported only as a descriptive
  comparison, never as a promotion.

## Sources

- [Adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)
- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- Workshop plan V2.6 (`the build plan (not published)`) and HC-1 evidence (`evidence/v2/hc1/`).
