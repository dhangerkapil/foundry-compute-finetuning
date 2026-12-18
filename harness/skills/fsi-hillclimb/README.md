# Install and run the fsi-hillclimb skill

`fsi-hillclimb` is an agent skill: a `SKILL.md` with references and one script,
[`scripts/climb.py`](scripts/climb.py). A coding agent that reads
`.github/skills` (for example GitHub Copilot) loads it when you ask to plan or
run a hill climb. The skill ships in the workshop under
`harness/skills/fsi-hillclimb/` because the customer export does not copy
dot-folders such as `.github/skills`. Installing it is one copy.

## Learn

### What it is and why it matters in financial services

A hill climb improves one use case in small, measured steps. Each step (a
"rung") proposes a candidate: a better prompt, a fine-tuned adapter, or a
cheaper model. The candidate is kept only if it beats the current model on the
same frozen test data, with a paired 95% confidence interval and safety checks.

In financial services, a model-risk team will ask three questions about any
tuned model: what was it compared against, on what data, and who approved the
spend. The skill makes the answers automatic. Every step is written to an
append-only ledger, every billable step needs a named approver, and the final
test set is opened once.

### How it works

```mermaid
flowchart LR
  P0[P0 freeze contract and policy] --> R0[R0 baseline: G1 headroom]
  R0 --> R1[R1 prompt or configuration]
  R1 -->|G1 for the new incumbent| R2[R2 SFT adapter]
  R2 --> R3[R3 RFT adapter]
  R3 --> R4[R4 RFT with tools: pending]
  R4 --> R5[R5 cost-down: pending]
  R5 --> F[Sealed final: G6, once]
  subgraph Every candidate rung
    G[G2 gain, G3 slices, G4 safety, G5 SLA on development] --> D{promote or reject}
  end
  R1 -.-> G
  R2 -.-> G
  R3 -.-> G
  T[climb.py train: G7 and receipt, then harness submit] --> R2
  T --> R3
```

The skill does not replace the workshop harness. It walks you through the
harness engine (`fsi_ft.hillclimb`) one rung at a time and asks for your
approval at each step. The only billable action it can start is training, and
only through `climb.py train`, which calls `fsi_ft.hillclimb.run_training` so
the G1 and G7 receipt is written before the first upload.

### Design choices

- **One engine.** Decisions come from the harness gates, so the skill and the
  labs cannot disagree. REJECTED: reusing the upstream `optimize/run.py`
  optimizer, because current azd rejects its configuration and it would be a
  second, unreviewed decision path.
- **Same serving for base and tuned model.** The untuned base and each adapter
  run on one Managed Compute target. REJECTED: scoring the base serverless and
  the adapter on Managed Compute, because the serving runtime would differ.
- **Honest status.** Rungs the repository cannot run live yet are printed as
  PENDING or BLOCKED. REJECTED: printing every rung as runnable, because a
  participant would pay for a step whose result cannot be scored.
- **Offline rehearsal with simulated scores.** The skill checks the inputs
  you have, freezes a practice policy and exercises the ledger and gates for
  free. A live rehearsal would require billable hosting. The public copy
  includes four UC2-B splits and a hash reference for the sealed final.
  You cannot evaluate G6 from a hash.

### What is pending

| Part | Status |
|---|---|
| Managed Compute target, adapters, same-serving scorer | PENDING HC-2, UNVERIFIED |
| Hosted MAI agent, its scorer, Agent Optimizer route | PENDING HC-6, UNVERIFIED |
| R4 RFT with tools | PENDING HC-6, UNVERIFIED (HC-1 probes accepted, cancelled before training) |
| R5 cost-down decision | PENDING, UNVERIFIED (no non-inferiority rule in the engine) |
| UC2-B live climb | BLOCKED until the scorer declares an outcome mapping between the legacy development schema and the round-3 schema |

### What good looks like

- The dry run exits 0, R2 reports `stopped at G7 (expected)`, and every chart
  and page it writes carries the SIMULATED label.
- In a live climb, a rung is promoted only when the lower bound of the paired
  95% interval on development is above zero and G3 to G5 pass. Report "no
  significant difference" otherwise.

### Time and cost

- Dry run: about 30 seconds on the authoring machine (measured: the two
  clean-clone runs recorded in `evidence/v2/hc8/README.md` took 28 and 26
  seconds, contract hashing included). No cost.
- Training and hosting costs depend on the model and run length: see
  [fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
  and the [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview).
  An Agent Optimizer job estimate in HC-1 was about USD 0.15 to 3.79 per
  candidate (`evidence/v2/hc1/agent-optimizer.json`).

## Do

### Step 1: install the skill into your repository

Runs `command_install` in [`scripts/climb.py`](scripts/climb.py).

**Do this.** From the workshop folder root, with the workshop virtual
environment active:

```powershell
python harness\skills\fsi-hillclimb\scripts\climb.py install --target .
```

This works in a Git clone and in a delivered workshop folder without Git
history (the script recognises the `harness\fsi_ft` folder). To install into
another repository, pass its path to `--target`. Or copy the folder by hand to
`<repo>\.github\skills\fsi-hillclimb\`.

**You should see.** `Installed fsi-hillclimb to ...\.github\skills\fsi-hillclimb`.

**What just happened.** The whole skill folder, including `LICENSE` and
`NOTICE.md`, was copied where agents discover skills.

**If it goes wrong.**
- "exists; pass --force": an older copy is installed. Rerun with `--force`.
- "is neither a git repository nor a workshop folder": the `--target` path is
  wrong. Check it, or pass `--force` if the folder is right but has neither.
- "Refusing to install over the copy that is running": you ran the installed
  copy. Run the command from `harness\skills\fsi-hillclimb` instead.

### Step 2: see the plan

Runs `command_plan` in [`scripts/climb.py`](scripts/climb.py).

**Do this.**

```powershell
python harness\skills\fsi-hillclimb\scripts\climb.py plan --use-case uc2-b
```

**You should see.** A `LIVE CLIMB BLOCKED` line for the UC2-B schema mismatch,
then P0, R0 to R5 and FINAL, each with its cost class, gates, status and
command.

**What just happened.** Nothing was run. Agree with your approver which rungs
you will attempt, the spending cap, and which pending items must ship first.

**If it goes wrong.** "Unknown use case" lists the bundled use cases.

### Step 3: rehearse the climb offline

Runs `command_dry_run` in [`scripts/climb.py`](scripts/climb.py), which calls
[`rehearsal_contract`](../../fsi_ft/workshop_splits.py), `freeze_evaluation_policy`, `evaluate_baseline`,
`evaluate_attempt` and (through `guarded_training`) `run_training` from the
harness.

**Do this.**

```powershell
python harness\skills\fsi-hillclimb\scripts\climb.py dry-run --use-case uc2-b --output outputs\hillclimb\uc2-b-dry-run
```

Answer `y` at each step. Add `--yes` only to approve every offline step at once.
`--output` must be a new folder inside the repository.

**You should see** S0, S1 and S2 pass. In the public workshop, S1 in
`dry-run-summary.json` lists four verified inputs and flags the sealed rows
as unavailable. R0 and R1 appear in the ledger. R2 reports
`stopped at G7 (expected)`. The remaining steps show their status.

**What just happened** The skill saved `checked-contract.json` and froze a
practice policy. In the public copy the inventory is `incomplete` because
the sealed final stays private. A source checkout with all five inputs
verifies the complete contract. The ledger records a SIMULATED baseline and
one prompt attempt. Training stopped before upload. No cloud call was made.

**If it goes wrong.** The summary records any failure as `failed` with the step
and error, and the script exits 1.
- "must be inside the repository": choose a folder under the repository root.
- "is not empty": choose a new output folder.
- A contract hash mismatch: the data in your checkout differs from the
  contract. Fix the checkout; do not edit the contract.
- "needs a human approval": no terminal was attached. Run it interactively or
  add `--yes`.

### Step 4: climb for real, where the status allows it

Runs the harness commands that `plan` prints, and `command_train` in
[`scripts/climb.py`](scripts/climb.py) for training.

**Do this.** Ask the agent to follow `SKILL.md`. First freeze your own policy
(P0) with your agreed SLA. Then run only rungs whose status is not PENDING or
BLOCKED. For training, record G1 headroom for the current incumbent, then:

```powershell
python harness\skills\fsi-hillclimb\scripts\climb.py train --ledger <ledger-dir> --attempt-id r2-sft --rung sft --execute --approve-billable -- --training-file <train.jsonl> --validation-file <validation.jsonl> --model <base-model> --journal-dir <dir>
```

**You should see.** A JSON object with `training_receipt_id` and `job_id`.

**What just happened.** `run_training` checked G7 and a passing G1, wrote the
receipt to the ledger, then `bind_training_inputs` checked that
`--training-file` and `--validation-file` are byte-identical (SHA-256) to the
contract's frozen `train` and `validation` splits recorded in that receipt.
Only then did it submit the job through the harness and bind its ID to the
receipt. For RFT, the frozen train split must already be in RFT format: the
skill does not convert files, so freeze an RFT-format contract instead. Put both values in the attempt config so
`python -m fsi_ft hillclimb` accepts the tuned candidate.

**If it goes wrong.**
- "Billable execution requires --execute --approve-billable": add both flags
  after the approver says yes.
- "... is not the ledger's frozen train split" (or validation): you passed a
  different file, such as the development or sealed file. Pass the exact paths
  from the split contract. Nothing was uploaded; the ledger records
  `training_failed`, so use a new `--attempt-id` for the retry.
- "... abbreviates a training file option" or "must be given exactly once":
  write `--training-file` and `--validation-file` in full, once each. The check
  reads the files with the same parser the harness uses, so a shortened or
  repeated option cannot swap in another file. Use a new `--attempt-id`.
- "A recorded passing G1 for this incumbent and training rung is required":
  record a baseline for the current incumbent first (for RFT, with `"rft": true`).
- "fsi_ft sft submit failed": read the error, check the journal folder, and
  reconcile before another attempt; the ledger keeps a `training_failed` record.
- Today the model lane cannot yet deploy or score the adapter (pending HC-2);
  stop after submission and record that in the ledger note.

## Sources

- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- Workshop plan (`the build plan (not published)`, sections V2.5 and V2.6), harness API (`docs/HILLCLIMB_API.md`) and HC-1 evidence (`evidence/v2/hc1/`).
