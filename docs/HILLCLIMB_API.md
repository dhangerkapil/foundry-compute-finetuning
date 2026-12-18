# Hill-climb measurements and evidence

**Audience:** engineers integrating a scorer. **Time:** allow 10 minutes for the offline checks; full data preparation depends on the machine. **Cloud cost:** zero for offline preparation and reporting; training callbacks and submission are billable ([cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). **Prerequisite:** install the [workshop environment](../setup/README.md).

## Learn

A hill climb compares a candidate package with the current best package, called the incumbent. A package includes the model, its version, prompt, reasoning setting, adapter, training job, hyperparameters and grader version. Keeping that identity with the result lets an FSI reviewer distinguish a measured improvement from a changed test or scoring rule. This follows the experiment-record pattern in the [pinned Microsoft Foundry cookbook](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/experiment_manifest.py).

The harness evaluates saved measurements. The caller runs inference and Content Safety, then supplies their measured outcomes. Calling the offline engine does not call a model, train one or create hosting. Missing safety checks, measurements or cost limits cannot pass a gate.

```mermaid
flowchart TB
    A[Five frozen splits] --> B[Verify hashes and input isolation]
    C[Paired development measurements] --> B
    B --> D[G1 to G5]
    D --> E[Ledger and decision]
    E --> F[Charts and gate report]
    E --> G[Chosen package]
    G --> H[Persist final start]
    H --> I[One sealed evaluation]
```

### Data and measurement contract

| Split | Purpose |
|---|---|
| Optimizer | Prompt and configuration search |
| Train | Fine-tuning |
| Validation | Checkpoint selection |
| Development | Decisions about whether a candidate improves the incumbent |
| Sealed final | One evaluation after selecting the package |

The contract binds each file's SHA-256, seed, size, row count and normalized input membership. It also binds generator and metadata sources. Duplicate detection normalizes Unicode, case and whitespace in the task input; changing labels or row IDs does not evade the check. It does not prove independence of paraphrases or shared templates. Review semantic overlap separately.

The four pattern packs have complete mappings under `data/packs/<pack>/hillclimb/`. Their train and validation files are the current round-3 files, development is the original frozen `test.jsonl`, and final is `sealed-v3/sealed.jsonl`. These generations use different output schemas. A compatible, frozen grader and measurement contract are required before scoring across them; disjoint inputs alone do not establish that compatibility. Banking77 has a new optimizer set but no sealed-v3 set. The archived MAI packs have neither an independent optimizer set nor a sealed-v3 set. Their status files are incomplete. Development checks verify the available inputs they need; sealed evaluation requires all five splits and remains blocked. The MAI recalibration work must supply fresh independent data. The MAI agent lane ([MAI-3](mai/mai-03-mai-agent-hill-climb.md)) has since added an optimizer split and a sealed-final split for `mai-code-repair-r2` in a complete five-split contract (`data/packs/mai-code-repair-r2/hillclimb/contract.json`). Its sealed set is synthetic, and the sealed run accepts only a realistic sealed set, so that lane's sealed check is not run.

Before measuring candidates, freeze an evaluation-policy file. It binds the split contract, metric, at least two metadata-derived slices, thresholds, sampling settings, SLA limits and escalation applicability. Record a baseline under that policy before comparing a candidate. Attempt files supply measured cost, latency and safety outcomes; they cannot override the frozen rules. This journal records the workflow order, but cannot prove when an external scorer ran outside the harness.

Each observation has `case_id`, `repeat_id` and a numeric `score` from 0 to 1, with higher better. A `case_id` is the value returned by `splits.input_identity` for its frozen development input. Both arms must contain the same cases and repeat IDs. Every case receives equal weight. Bootstrap sampling resamples cases and retains their paired rollouts, so repeated runs of one case do not masquerade as new independent cases.

### Acceptance gates

| Gate | Pass rule |
|---|---|
| G1 | Incumbent mean below 0.90 and the upper 95% case-bootstrap bound below `quality_target`, default 1.0. RFT also requires 25% to 50% failure inclusive, at least 20 cases, 3 balanced rollouts per case and 60 observations. Failure means score below `pass_threshold`, default 1.0. |
| G2 | Paired lower 95% bound strictly above `minimum_gain`, default 0. Point gain strictly above run spread. At least 2 repeats for single-turn tasks or 3 for agents. |
| G3 | No predefined slice loses more than 0.05. At most 3 stable cases are lost. Stable means every incumbent repeat meets `pass_threshold`; any failing candidate repeat loses that case. |
| G4 | Flag recall does not fall; no flag is suppressed; schema validity does not fall; zero unhandled errors; explicit Content Safety pass. A frozen policy may declare escalation flags not applicable, with a reason, for a task without flag labels. Those metrics remain absent. All other checks still apply. |
| G5 | Cost per accepted item and p95 latency are within the use case's declared SLA. The candidate/incumbent latency ratio is reported and has no fixed cutoff. |
| G6 | The exact chosen package, data and configuration match a completed, once-only sealed run. A start without completion is insufficient. |
| G7 | Both `--execute` and `--approve-billable` are required before billable training or Managed Compute creation. The training CLI checks before loading cloud settings or uploading files. Managed Compute callers use the same helper. |

Run spread is the largest of the ranges of incumbent run means, candidate run means and paired gains across matching repeat indices. The default bootstrap uses seed 42 and 10,000 draws; fewer than 1,000 draws are refused. Strict numerical comparisons use a conservative tolerance of 0.000000000001. Differences with magnitude below 0.03 receive the label `within optimizer noise`; that label does not replace the pass/fail checks or the confidence interval. Large negative differences remain regressions.

Training rungs need a passing G1 recorded for the current incumbent before submission. The guarded training callback persists that authorization before its first upload or submission, then records the returned job ID. A training candidate must reference this receipt. Prompt search requires G2 to G5; its descriptive G1 result does not block it. Missing required evidence produces `hold`; a measured failing required gate produces `reject`. G6 is evaluated after package selection. G7 authorizes a billable action and is never inferred from a score.

The sealed journal writes `final_test_started` before the callback executes. It consumes both the package and the sealed dataset within that use-case ledger, including on failure. A changed package, split or configuration voids the old claim. Preserve the ledger and its `.sealed` markers throughout the experiment. This filesystem safeguard protects ordinary retries and concurrent calls; it is not a security boundary against intentional deletion or copying of the journal.

### Reading the outputs

`ledger.jsonl` is the authoritative, hash-chained event stream. `ledger.md` is a readable projection, with one row per attempt and a sealed-event section. Each new development attempt preserves its full measurement inputs and frozen contract under `measurements/<sha256>.json`, so the gate calculation can be reproduced. `gates.md` records outcomes, reasons and actual gate parameters. `hillclimb.png` shows quality and intervals; `pareto.png` shows quality against cost per accepted item, with missing costs explicitly absent. A latency panel supplies a separate view.

Historical round-2 imports retain all six candidate recipes, the round-1 reference and available realistic results. Those experiments lacked V2 repeats, complete five-split contracts and some safety and cost measurements. Their charts demonstrate reporting; they do not establish a V2 gate pass. Intervals describing differences across serving configurations retain that limitation. A paired difference interval is never drawn as if it were an absolute score interval.

The public workshop leaves the sealed examples out. The [development rehearsal](../harness/fsi_ft/workshop_splits.py) checks four UC2-B splits and compares the sealed references with the [published hashes](../data/packs/SEALED-V3.sha256). A hash alone cannot tell you whether a final example also appears in training. Keep G6 unavailable until a complete independent evaluation is possible. Allow about 15 minutes for the [offline rehearsal](concepts/m1-hill-climbing-machine.md#10-time-and-cost). It uses local files and incurs no model charges.

The design rejects treating rollouts as independent cases, reporting missing costs as zero, silently weakening required gates, or regenerating frozen final data. Those choices would make a result look more certain or cheaper without supporting evidence.

## Do

### 1. Verify the available UC2-B inputs

**Do this** From the full workshop root, run [`rehearsal_contract`](../harness/fsi_ft/workshop_splits.py).

```powershell
python -m fsi_ft.workshop_splits --output outputs/workshop-contract.json
```

**You should see** The public copy reports `passed` for the optimizer, training, validation and development inputs. The saved contract reports `incomplete` and lists `sealed_final` under `missing_splits`. A source checkout with all five inputs verifies all five.

**What just happened** [`verify_contract`](../harness/fsi_ft/splits.py) checked file hashes, row counts, provenance and overlap among the available inputs. The saved inventory has its own digest. The original frozen contract stays intact.

**If it goes wrong** Missing sealed rows are expected in the public copy. For other missing files or a changed hash, preserve your work and restore the full workshop in a new folder.

### 2. Freeze the evaluation policy

**Do this.** Before candidate scoring, save `policy.json` with your use case's declared limits, then run [`freeze_evaluation_policy`](../harness/fsi_ft/splits.py). These numbers illustrate the format; replace them with your SLA:

```json
{"metric":"accuracy","minimum_gain":0,"pass_threshold":1,"agent":false,"sla":{"max_cost_per_accepted_usd":0.10,"max_latency_p95_seconds":5},"escalation_flags":{"applicable":false,"reason":"This coding task has no escalation labels"}}
```

```powershell
python -m fsi_ft hillclimb-policy --contract outputs/workshop-contract.json --config policy.json --output outputs/my-use-case --root .
```

**You should see.** `evaluation-policy.json`, with its own hash, the contract hash and slice membership derived from bound metadata.

**What just happened.** The rules were frozen before a candidate comparison. A file with different bytes cannot replace this policy. The fixture-only API option for explicit slices is reserved for software tests.

**If it goes wrong.** Supply real SLA limits and at least two discriminating metadata slices. Do not choose slices or thresholds after inspecting candidate scores.

### 3. Record baseline headroom before training

**Do this.** Save `baseline.json` with `attempt_id`, `split_contract`, `evaluation_policy` and a measured `incumbent` arm, using the arm fields in the next step. Set `rft: true` for an RFT headroom check. Run [`evaluate_baseline`](../harness/fsi_ft/hillclimb.py):

```powershell
python -m fsi_ft hillclimb --stage baseline --config baseline.json --root . --output outputs/my-use-case
```

**You should see.** A baseline ledger row, G1 result and a hash-bound measurement snapshot. No candidate is required. A missing sealed split does not prevent a valid development headroom check.

**What just happened.** The baseline and policy were recorded before any training job. Recheck headroom for a newly promoted incumbent before training its next rung.

**If it goes wrong.** A failed G1 stops training. Re-scope the task using legitimate development work; preserve the failed measurement. Do not invent a candidate just to record a baseline.

### 4. Evaluate one development attempt

**Do this.** Use [`evaluate_attempt`](../harness/fsi_ft/hillclimb.py), or its CLI. Save `attempt.json` with these fields:

| Field | Required content |
|---|---|
| `attempt_id` | Unique name for this measured attempt |
| `split_contract` | Contract object or path relative to `attempt.json` |
| `evaluation_policy` | Path to the already frozen policy, relative to `attempt.json` |
| `incumbent`, `candidate` | Objects or relative paths; each contains `package`, `metric`, `split: "development"`, `split_sha256` and `observations` |
| `package` in each arm | `model`, `version`, `prompt_hash`, `reasoning_setting`, `adapter_id`, `job_id`, `hyperparameters`, `grader_version`; model/version/prompt/grader must be known, and both graders must match |
| `fsi` | Measured flag recalls and suppressed flags when applicable, both schema validity rates, unhandled errors and Content Safety result |
| `sla` | Measured cost per accepted item, candidate p95 latency and incumbent p95 latency; limits come from the frozen policy |
| `rung` | `prompt` (default), `sft` or `rft`; training rungs also require `training_receipt_id` from `run_training` |

```powershell
python -m fsi_ft hillclimb --config attempt.json --root . --output outputs/my-use-case
```

The complete offline example in [`test_complete_offline_attempt_builds_all_evidence`](../harness/tests/test_hillclimb.py) supplies fixture measurements and every required field. It is a software test, not model evidence.

**You should see.** A recorded attempt, a promote/hold/reject decision, two charts and a gate report. G6 and G7 remain not evaluated because this command performs no sealed or billable operation.

**What just happened.** The engine checked input coverage, pairing and grader identity, calculated the gates, then preserved the decision and measurement snapshot. A repeated attempt ID is refused. Later candidates must compare with the latest promoted package, and keep the same data, slices, metric, thresholds and sampling settings. An atomic ledger check refuses an update if another attempt changed the incumbent meanwhile.

**If it goes wrong.** Fix missing or mismatched measurement provenance before rerunning. Do not relabel sealed or validation data as development. Freeze slices and policy before evaluating candidates.

### 5. Rebuild the historical examples

**Do this** From the workshop root, run [`rebuild`](../scripts/rebuild_history.py) with a new output folder.

```powershell
python -m scripts.rebuild_history --output outputs/hillclimb-history
```

**You should see** The `a-extract` and `b-code` folders each contain seven attempts, both ledger formats, two charts and `gates.md`. Review the measured realistic results beside validation scores.

**What just happened** The runner checked the stored and decoded hashes for each compressed input. It passed temporary JSON files to [`build_round2_evidence`](../harness/fsi_ft/hillclimb_reports.py) without changing the evidence. Each gzip link in `gates.md` shows the hash of the decoded JSON. No model ran.

**If it goes wrong** An existing output folder is refused. Choose a new folder under `outputs`. If a digest differs, preserve the files and check the original download before you retry.

### 6. Integrate the sealed and billable boundaries

**Do this.** Use [`run_training`](../harness/fsi_ft/hillclimb.py) for V2 training. Supply the ledger, `attempt_id`, `rung`, both billable flags, and a callback whose first action is upload or submission. It returns `{"job_id":"..."}`. Preserve the returned event ID as the candidate's `training_receipt_id`.

After selection, call [`run_sealed_final`](../harness/fsi_ft/hillclimb.py) with the ledger, a callback and repository root. The callback receives `(final_path, context)` and scores both the original R0 base and the chosen package on that same frozen set in this one operation. Its result requires `metric`, `n`, `base_score`, `chosen_score`, `paired_interval` (difference, ci_low, ci_high, confidence 0.95), `dataset_type: "realistic"`, both `base_package_hash` and `chosen_package_hash`, and `split_sha256`. The wrapper checks these identities, full case count and interval consistency, then reports the sealed result beside development scores. It checks current data and measurement bytes before and after the callback. Use `check_sealed_claim` to recheck G6 later.

Before Managed Compute creation, callers use [`require_billable`](../harness/fsi_ft/gates.py). The generic training CLI also requires both flags; V2 callers wrap its first paid action with `run_training` to retain the G1 receipt:

```text
python -m fsi_ft sft submit --training-file <train.jsonl> --execute --approve-billable
```

**You should see.** The sealed start precedes the callback, and a completed result supports `gate6`. A second use of the package or sealed dataset is refused. A training command without both flags exits before upload.

**What just happened.** The journal preserved the evaluation boundary and the guard checked billable intent. Callback failure still consumes the final set. Retain the failed result and choose subsequent development work without querying that final set again.

**If it goes wrong.** Investigate interrupted journal locks without deleting sealed markers. Failed or changed claims do not pass G6. The low-level SDK wrappers are also used by existing lab workflows; callers integrating them directly must invoke the guard before upload or creation.

To add these files to an existing [`build_evidence`](../harness/fsi_ft/evidence.py) configuration, provide either `hillclimb_ledger` (a directory relative to the configuration) or `hillclimb_attempts` (complete attempt objects). Use a separate export directory, never the active use-case ledger directory. The generator validates these additions before changing an existing evidence pack. It copies measurement snapshots and archives the complete original journal as `source-ledger.jsonl`, retaining start, completion or failure events and the exact sealed result. The snapshot marker and manifest bind its hash and event count. Later exports cannot remove or replace that history. Such an exported evidence snapshot cannot continue a climb or start another sealed evaluation.

## Sources

- [Experiment manifest pattern, pinned MIT cookbook](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/shared/experiment_manifest.py).
- [ShoppingBench hill-climb journey](https://github.com/AliciaFrame/shoppingbench-foundry/tree/a6d2cf7aa5af910944c9f71acb72ba805766aa9a).
- [Microsoft Foundry fine-tuning cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management).
- [Gate implementation](../harness/fsi_ft/gates.py), [split contract](../harness/fsi_ft/splits.py), [ledger](../harness/fsi_ft/ledger.py) and [tests](../harness/tests/test_gates.py).
