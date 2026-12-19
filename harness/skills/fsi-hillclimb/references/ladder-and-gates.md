# Ladder, splits, gates and ledger

The engine behind every decision is the workshop harness. Its full API and
gate definitions are in [docs/HILLCLIMB_API.md](../../../../docs/HILLCLIMB_API.md)
(in an installed copy, read that file in the workshop repository). This page is
the short version you need while climbing.

## The five splits

| Split | Who reads it | Never used for |
|---|---|---|
| `optimizer` | Prompt or configuration search (R1) | Gate decisions |
| `train` | SFT and RFT training (R2, R3, R4) | Scoring |
| `validation` | Training validation loss or reward | Gate decisions |
| `development` | Every gate decision, every rung | Training or search |
| `sealed_final` | One run after selection (G6) | Anything before selection |

The split contract (for UC2 Track B, `data/packs/b-code/hillclimb/contract.json`)
pins every file by SHA-256 and records disjointness by normalized input. The
dry run verifies it with `verify_contract`.

## The ladder

| Rung | Candidate | Comparison |
|---|---|---|
| P0 | Contract and policy | `python -m fsi_ft hillclimb-policy --contract <contract> --config policy-config.json --output <climb-dir>\policy --root .` after replacing the placeholder SLA |
| R0 | The untuned base, called by the target deployment's own name | Baseline only; G1 records headroom |
| R1 | A configuration change (prompt, reasoning setting, tools) | Against R0 on development |
| R2 | A LoRA SFT adapter on the same target | Against the incumbent on development |
| R3 | A LoRA RFT adapter | Same, after G1 RFT headroom |
| R4 | RFT with tools and a `python` or `string_check` grader | Same. Pending HC-6: the harness has no tools option yet |
| R5 | A cheaper model or serving choice | Pending: the engine has no non-inferiority rule, so this is a descriptive comparison only |
| FINAL | The chosen package and R0, once | Sealed final, G6 |

## Gates

| Gate | Decides |
|---|---|
| G1 | Headroom. Training rungs need a passing G1 for the current incumbent first. RFT also needs a 25% to 50% base failure rate, at least 20 cases, 3 rollouts per case and 60 observations. |
| G2 | Paired gain: the lower 95% bound is above `minimum_gain` and the gain is above run spread. |
| G3 | No predefined slice loses more than 0.05, and at most 3 stable cases are lost. |
| G4 | FSI safety: flag recall and schema validity do not fall, zero unhandled errors, explicit Content Safety pass. |
| G5 | Cost per accepted item and p95 latency inside the use case SLA. It checks absolute limits only and does not compare with the incumbent's cost. |
| G6 | The chosen package matches one completed sealed run. |
| G7 | Billable work needs both `--execute` and `--approve-billable`. `climb.py train` enforces it through `run_training`; hosting and Agent Optimizer have no flag yet, so record the approver in the ledger note. |

Missing evidence gives `hold`; a measured failing gate gives `reject`; passing
gates give `promote`, and the candidate becomes the incumbent.

## Ledger

Each ledger directory is append-only. `evaluate_baseline` writes the R0 record;
each `evaluate_attempt` writes one attempt with its gate results and charts;
`run_training` (called by `climb.py train`) writes the G1 authorization receipt before any upload or
submission; `run_sealed_final` writes `final_test_started` before scoring and
the final record after. Use a new ledger directory when the contract or policy
changes. Never edit or delete records to tidy a climb.

## Step pattern

For every step:

- **Do this:** the exact command, with the ledger and policy paths.
- **You should see:** the ledger record and decision the harness prints.
- **What just happened:** which gate decided and why.
- **If it goes wrong:** keep the failed record, fix the cause, and run a new attempt.

## Sealed final

After selection, call `run_sealed_final(ledger, scorer, root=".")` once. The
scorer receives the sealed path and scores both R0 and the chosen package on it
in the same operation. Never reopen the sealed split to tune or reselect.

## Sources

- Harness API and gate definitions: `docs/HILLCLIMB_API.md` in the workshop repository.
- Workshop plan sections V2.5 (gates, five-split contract, ledger) and V2.6: `the build plan (not published)`.
- Gate implementations: `harness/fsi_ft/gates.py`; engine: `harness/fsi_ft/hillclimb.py`.
