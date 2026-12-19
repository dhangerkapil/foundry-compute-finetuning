# MAI lane: hosted agent

The MAI lane climbs a hosted agent that uses an MAI model. The model is a
setting of the agent; the agent version is the package.

> **Status: PENDING HC-6, UNVERIFIED.** This project has no hosted agent yet,
> no scorer that turns hosted-agent runs into `{case_id, repeat_id, score}`
> observations, and no completed Agent Optimizer job (PLAN V2.6 records it as
> NOT TESTED). The live MAI lane stops after the offline dry run until HC-6
> ships the agent and scorer. Only `climb.py train` (R3 submission) runs today.

## Cost and approval

- Hosting the agent is billable while it runs.
- An Agent Optimizer job is billable. In HC-1 the estimate call returned about
  USD 0.15 low, 1.14 typical and 3.79 ceiling for one candidate
  (`evidence/v2/hc1/agent-optimizer.json`), plus the hosting.
- The harness has no `--execute --approve-billable` flag for either. The
  approval route is: state the estimate, get an explicit yes from a named
  approver, record the approver, the cap and the estimate in the ledger note,
  then start the job yourself. This skill never starts them.

## Rungs in this lane

- **R0:** score the hosted agent as deployed on `development`, 3 rollouts per
  case (agents need 3 repeats for G2).
- **R1:** run Agent Optimizer on the hosted agent
  ([Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)).
  Its own judge score is not a decision: score each nominated configuration
  independently on `development` and record it with
  `python -m fsi_ft hillclimb`. Give the optimizer only the `optimizer` split.
- **R2:** not used; this lane goes from configuration to RFT.
- **R3:** record RFT headroom first, then
  `climb.py train --rung rft --execute --approve-billable -- ... --grader <grader.json>`
  with a deterministic unit-test (`python`) or `string_check` grader
  ([reinforcement fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
  Prove the grader separates good and bad answers on validation examples before
  training.
- **R4 RFT with tools:** tool use does not need an endpoint grader. In HC-1, an
  MAI-Code-1.1-Flash RFT job with tools and a `string_check` grader was accepted
  on the project route and cancelled before training (`evidence/v2/hc1/agentic-rft.json`). The
  **endpoint grader** is a separate thing: it is gated ("not supported in this
  region or subscription") with no self-service flag, so do not plan on it. Use
  a `python` or `string_check` grader. No tool-using job has trained and the
  harness has no tools option yet, so this rung is **PENDING HC-6, UNVERIFIED**.
- **R5:** a cheaper model or tier for the agent. **PENDING, UNVERIFIED:** the
  engine has no non-inferiority rule (see the model lane), so report it only as
  a descriptive comparison.

## Sources

- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Reinforcement fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- Workshop plan V2.6 (`the build plan (not published)`) and HC-1 evidence (`evidence/v2/hc1/`).

