# NOTICE: fsi-hillclimb

This skill is a modified adaptation of the `mai-agent-hillclimb` skill from
[AliciaFrame/shoppingbench-foundry](https://github.com/AliciaFrame/shoppingbench-foundry),
commit `a6d2cf7aa5af910944c9f71acb72ba805766aa9a`, path `.github/skills/mai-agent-hillclimb`. That work is
licensed under the Apache License 2.0. A copy of the licence is in
[LICENSE](LICENSE) in this folder.

The upstream repository carries this NOTICE, reproduced as the licence requires:

> This repository includes an adaptation of ShoppingBench:
> https://github.com/yjwjy/ShoppingBench
>
> ShoppingBench is licensed under the Apache License 2.0. The original benchmark
> task data, task concepts, and adapted evaluation logic remain subject to that
> license. This repository adds Microsoft Foundry hosted-agent, Azure runtime,
> Agent Optimizer, and reinforcement fine-tuning workflows.

This skill contains no ShoppingBench data, tasks or evaluation logic.

## What changed

- **Kept, reworded:** the skill layout (front matter, entry, phase routing,
  gates that apply throughout) and these principles from the upstream gates:
  approval before billable work, one quality definition across all stages,
  keep every episode and failure, disjoint data roles, calibrated rewards,
  pre-set selection rules, `final_test_started` before the sealed final,
  credentials by reference, and resume from recorded state.
- **Replaced:** the upstream journey (set up, baseline, Agent Optimizer, RFT,
  select and verify) with this workshop's ladder R0 to R5 plus a single sealed
  final, its five-split contract (optimizer, train, validation, development,
  sealed_final), gates G1 to G7 and its append-only ledger.
- **Added:** a model lane (gpt-oss on Managed Compute, LoRA adapters scored on the
  same target deployment), the bundled UC2 Track B use case, an offline dry run
  that calls this repository's `fsi_ft` harness, and an `install` command.
- **Added:** a hard rule that billable steps run only through harness commands
  with `--execute --approve-billable`, and a human approval at every step.
- **Removed:** the upstream scripts (`cloud.py`, `journey.py`, `hosted_ops.py`,
  `cost_report.py`, `optimizer_results.py`, `evaluator_adapter.py`), the hosted
  starter, Bicep assets, examples and the ShoppingBench reference. None of their
  code is included.

`scripts/climb.py`, `use-cases/` and `references/` are new work for this workshop.

