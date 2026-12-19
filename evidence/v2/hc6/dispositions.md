# MAI-3 dispositions: selection, gate 1, the sealed check and the comparators

Recorded 16 December 2026. The sealed-check and comparator dispositions come
from the lead's decision Q175 (option A); SELECT follows from the ledger. All
of them apply to the MAI agent lane only.

## SELECT: R0 stays the incumbent

Recorded 16 December 2026 at about 10:30 UTC, after the development rescoring
of the Agent Optimizer's one rewritten candidate (job J1875, 120 episodes,
3 rollouts on each of the 40 development tasks, no request errors).

| Package | Mean repair reward | Paired difference from R0 (95% interval) | Gates | Decision |
|---|---|---|---|---|
| R0, the incumbent (`r0-incumbent`) | 0.400 | | G1 fail (RFT headroom) | baseline |
| R1 candidate 1, rewritten instructions only (`r1-1`) | 0.425 | +0.025 (-0.050 to +0.100), no significant difference | G2 fail, G3 fail; G1, G4, G5 pass | reject |

- `r1-1` fails G2 twice over: the paired lower bound (-0.050) is not above
  the minimum gain of 0, and its point gain (+0.025) is below the run-to-run
  spread (0.125). It also fails G3: the `recon` slice drops 0.083 (limit
  0.05) and 5 previously stable tasks are lost (limit 3)
  ([ledger](ledger/ledger.md), [gates](ledger/gates.md)).
- Its G1 shows "pass" because a prompt rung's G1 checks headroom only; the
  25 to 50 percent failure band applies to RFT
  ([gate rules](../../../docs/HILLCLIMB_API.md#acceptance-gates)).
- No attempt was promoted, so **SELECT keeps R0**: the T79 `main2` tuned
  MAI-Code-1.1-Flash with the original instructions and tool. No RFT rung
  ran (gate 1 failed for R0, and no promoted candidate exists to refresh it).
- The comparators below are not candidates for SELECT.

## Gate 1 and the recalibration step: not recalibrated after R0

The task asked to recalibrate the code-repair task set so that the base fails
25 to 50 percent of cases. The build did that calibration before any
development measurement: on the validation split the incumbent failed 0.45
of 60 episodes, inside the band ([calibration](calibration.json)). The formal
gate 1 then ran once on development, as the frozen policy requires, and
measured 0.60 (72 of 120), above the band. The build did not recalibrate
after that, for these reasons:

- Development is T79's frozen 40-task test set (decision D5, option A), bound
  by SHA-256 in the split contract and the evaluation policy, both frozen on
  16 December before R0. Every gate decision is made on it. Removing or
  replacing tasks after seeing which ones the incumbent failed would choose
  the gate's data by its score, which O8 and O11 rule 3 forbid.
- Recalibrating train or validation would not change gate 1, which is
  measured on development.
- A fresh development split would need new codebases, a new contract and
  policy, and a new R0, R1 and gate 1 (several hours of measurement), with a
  second sealed set because the first is bound to this contract. That is a
  new hill-climb, not a fix to this one, and it was not done.
- The rate is consistent with MAI-2's single-attempt results on the same
  tasks (the untuned base passed 17 of 40 and the tuned model 16 of 40), so
  it reflects the tasks' realistic complexity (O11), not a scoring defect.

Consequence: gate 1 stays failed as measured, so the RFT rung (R4) is skipped
for this lane, with this reason in the ledger, the plan (AC5, AC8) and MAI-3.

## G6 and FINAL (AC9): not evaluated

**G6 not evaluated: no promoted package, and the MAI sealed set is synthetic
(seeded defects in workshop codebases), which the engine's G6 does not
accept.**

- The engine's sealed run, `run_sealed_final`
  ([hillclimb.py](../../../harness/fsi_ft/hillclimb.py), lines 186 to 188 and
  202 to 203), refuses unless a development attempt was promoted, and refuses
  unless the split contract declares the sealed set `realistic`. The frozen
  MAI contract declares it `synthetic`
  ([contract](../../../data/packs/mai-code-repair-r2/hillclimb/contract.json),
  `provenance.sealed_final_dataset_type`). The contract field and those
  engine lines are the evidence. The engine's documentation
  ([HILLCLIMB_API.md](../../../docs/HILLCLIMB_API.md#data-and-measurement-contract)) said only that
  the archived MAI packs had no optimizer or sealed set; it now also records
  that this lane added both and that its sealed set is synthetic.
- The RFT rung is skipped because gate 1 failed
  ([ledger](ledger/ledger.md)), and the Agent Optimizer's best candidate was
  the baseline ([serving record](serving.md#r1-agent-optimizer-job)). The
  development rescoring of its one candidate did not promote it (see SELECT
  below), so SELECT keeps R0.
- If that candidate is promoted, the G6 disposition is the same, because the
  sealed set is still synthetic. Its result is then reported as a
  development-set result on synthetic data, with its paired interval beside
  it, never as a held-out or sealed claim.
- The 24 sealed rows stay unused. No `final_test_started` event is written,
  so they remain available, unspent, to a later decision.

Rejected:

- **One descriptive sealed scoring outside the engine.** It would spend the
  sealed rows without the ledger's once-only protection, it would read as G6
  on any page whatever its label, and it adds no realistic-set evidence.
- **Changing the engine to accept a synthetic sealed set.** That changes G6
  for every lane of the workshop, so it is outside this lane.

## Comparators (AC10): descriptive only

MAI-Code-2-Flash (the swap path) and MAI-Thinking-1 run the incumbent's agent,
tool, calling rules and grader with only the model changed, on the
development split ([serving record](serving.md#ac10-comparators-the-same-agent-with-only-the-model-changed),
[`comparators.py`](../../../labs/mai03/comparators.py)). They stay
comparators even if a paired interval excludes zero, and neither is recorded
with `evaluate_attempt` or offered to SELECT:

- the swap would be observed and chosen on the same development rows;
- no admissible G6 exists to confirm it on held-out data;
- the lane's climb is the optimizer, then RFT, with the model as a setting.

Each comparison is reported as "swap path, descriptive: same agent, model
changed, development set, synthetic data", with its paired 95% interval and
the R0 result beside it. A difference whose interval excludes zero is stated
plainly as a development-set difference. Comparator answers are never
training data.

Results (16 December, development, 120 episodes each, R0 at 0.400):
MAI-Code-2-Flash 0.490, difference +0.091 (-0.017 to +0.199), no significant
difference; MAI-Thinking-1 0.117, difference -0.283 (-0.408 to -0.167), lower
under the incumbent's calling rules
([serving record](serving.md#ac10-comparators-the-same-agent-with-only-the-model-changed)).

Microsoft-Decision-1.1 is not run: it returns typed decisions with
probabilities and no generated text
([model guide](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)),
so it cannot write a repair. The plan's one optional use of it, a
descriptive "will this patch pass?" yes/no check on R0's patches, was not
done: it was time-boxed out, and no result depends on it.
