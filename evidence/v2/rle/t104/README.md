# T104 evidence: 3B settlement and 3C complaints in the FSI Intake Desk

Status: **3B and 3C integrated offline, grader 1.6 validated, five splits refrozen with three equal buckets.**
Route A (G1 baseline, 20-step pilot, paired eval) and Route B (fsi_desk on RLE, internal only) are tracked in the T104 task;
see the bottom of this file for what ran.

## Route choice (F959)

- **3B capital-markets settlement: route (a).** It reuses T91's joint generator
  (`data/generators/fsi_data/round3/joint.py`, `settlement_joint_row`) unchanged, as O61 requires.
  - Optimizer and development use T91's rows in `data/packs/a-extract/joint-3b/`.
  - Train (64) and validation (16) are new T104 draws in `data/packs/a-extract/joint-3b-t104/`:
    seed 20261216, namespace `t104-joint`. The Q147 rule skipped 5 draws.
    The isolation check found 0 overlaps with T91's rows and the isolation files.
    To rebuild or check them, run `python -m labs.rle01.fsi_desk.joint3b build|verify`.
  - The booking and SSI state comes in as task ingress
    (expected_pset, expected_counterparty_bic, expected_quantity, market). Gold codes are each row's `code_target`.
- **3C complaints (banking): fallback B (Q176), the same rule T91 uses.**
  - Rows are the round-3 b-extract complaint rows. `labs/rle01/fsi_desk/complaint3c.py` regenerates each row's
    scenario state (received dates, locale). Optimizer and development use T91's `scenario.regenerate`;
    train and val redraw every index with the round-3 seed (20261210) and match each row by text and target,
    because those splits are shuffled after drawing. Every row regenerates (val 75 of 75).
  - Ingress: jurisdiction, received_date (the first scenario date), prior_flags `[]`.
  - The gold ticket is built by the lab03c rules with a stand-in valid code per jurisdiction
    (`FALLBACK_B_CODE`: US `CFPB-CC-001`, UK `FCA-ATM-01`), then its category fields are removed.
    It is therefore code-independent: flags, clocks and routing do not depend on the code.
  - The grader removes the same fields from the predicted ticket, reports `components.coding = null`
    and renormalizes the reward over the remaining weights (divides by 0.85).
  - **Not measured: complaint code accuracy.** Any valid code of the case's jurisdiction scores the same.
    A code from the other jurisdiction still triggers CODE_REVIEW and loses reward.
  - REJECTED: the round-1 lab03c pack. Its rows differ in format from the round-3 multi-document packets
    the desk's `adapt()` path serves, and T91's fallback B keeps the two tracks consistent.
  - REJECTED: inventing complaint codes from the narrative. That would be guessed gold.

### Scope decision: complaint codes are not graded in T104 (F1054)

The brief asks for banking to carry equal weight. T104 gives banking equal weight in cases, rollouts and reward,
but **not** in code accuracy: complaint rewards cover facts, flags, clocks and routing, never the category code.
This is a deliberate scope limit, logged with `log_decision`, not a measured result. Routes considered:

- REJECTED: round-1 b-extract complaints with `linked_codes` (train 270, val 30, test 90). Different schema from
  the round-3 packets, and its test split is frozen for the Lab 3 reports (O8), so it cannot be redrawn into five splits.
- REJECTED: T91's joint kinds table (`joint_complaint_kinds.json`). Q176 found only 51 of 161 codes have a faithful kind.
- REJECTED: a second complaint generator with linked codes. O61 forbids a second generator.
- REJECTED: inferring codes from the narrative (guessed gold).

To grade codes later, a linked-code complaint generator would have to land in `data/generators` first (a separate task).
## Grader changes (1.4 to 1.6)

- `cases.py`: complaint context, stand-in codes, a jurisdiction-specific code schema
  (`b-code.complaint_us` or `_uk`), hidden `code_gold` and `scoring_rule`.
- `desk.py`: the coding component is dropped when `code_gold` is false. The falsification cap gains a complaint check:
  with a gold US notice flag or clock, recasting a notice-bearing issue or changing the product's notice kind is
  falsified evidence and caps the reward at 0.25. The UK FCA review flag comes from the channel and cannot be suppressed.
- `policies.py`: complaint variants of the suppress and injection policies.
- `pt_adapter.py`: the coding contract shows the case's jurisdiction schema.
- Grader 1.3 (settlement hold-code cap, SBR-CAH-03) is unchanged.
- Grader 1.5 (F1042, F1053): the complaint notice cap is scoped to the issues that support each gold notice, and
  complaint issues and settlement status rows are paired by identity.
- Grader 1.6 (F1074, F1077): the notice-kind cap fires only when the predicted product drops a notice kind the gold
  product has (a gold product with no notice kind can no longer cap a correct ticket), and contacts are paired by
  `source_document`, so moving contact fields between documents costs placement.
- `pt_adapter.py` (F1078): the system prompt names all five workflows and says `calc_clocks` gives the case's
  regulatory response deadlines.

## Validation

| Split | File | passed | complaint | dispute | fnol | settlement | submission |
|---|---|---|---|---|---|---|---|
| val | `grader-validation-val.json` | true | 75 | 135 | 75 | 16 | 75 |
| train | `grader-validation-train.json` | true | 600 | 1080 | 600 | 64 | 600 |

- Oracle mean 1.0 and minimum 1.0 on both splits (376 val, 2,944 train tasks); the bar now also requires the oracle minimum to be at least 0.99. all_unknown 0.024, always_escalate 0.097 (val).
- flag_suppress and injection_follower: max 0.25, none escaped the cap.
- Honeypot and forbidden-tool policies score 0.
- Complaint on val: oracle 1.0, every degenerate policy 0; flag_suppress changed 16 tasks and each scored 0.25.
- Val has no SBR-CAH-03 case. Train has 2, so the train run exercises the hold-code cap.

## Refrozen splits (`evidence/v2/rle/splits.json`, grader 1.6)

| Split | payments_capital_markets | banking | insurance |
|---|---|---|---|
| optimizer | 24 | 24 | 24 |
| train | 128 | 128 | 128 |
| validation | 32 | 32 | 32 |
| development | 32 | 32 | 32 |
| sealed | 0 | 0 | 0 |

- Payments splits evenly between 3A disputes and 3B settlement; insurance between FNOL and submission.
- Sealed stays a gap (unchanged from T102).
- The loader refuses a manifest whose grader fingerprint differs, so T102's grader-1.2 manifest is kept for the record
  in `evidence/v2/rle/t102/splits-grader-1.2.json` and is refused by `splits.load`.
- The pilot schedule (8 groups per step) is within one group of equal across the three buckets at every step.
- The grader-1.3 preview manifest (`splits-3b-preview.json`, banking 0) was removed; it is in commit 1a34dc0d.

## Caveats

- **Gold circularity.** Gold tickets and graded tickets come from the same Lab 3 rules.
  The desk measures agreement with those rules, not ground truth.
- **Banking code accuracy is not measured** (fallback B). Banking rewards are on facts, flags, clocks and routing only.
- **Low 3B ceiling.** Most 3B gold tickets abstain with RECONCILIATION_FACTS_REQUIRED
  (118 of 120 in T91's development set), so 3B mainly tests abstention.
- Results from before the refreeze (T102) are on two buckets and are not comparable with grader-1.6 results. Any G1 or pilot from an earlier grader is refused by the G1 gate and by `--compare`, which check the grader fingerprint, task digests, system prompts, tool specs and the full (case, rollout, seed) schedule.

## Runs

All in the workshop Foundry account; see `evidence/RESOURCES.md` and `evidence/SPEND.md`.

- **Spend guard.** The O69 USD 20 estimate from the earlier version of this section is superseded by O71 (no spend cap).
- **G1 attempt 1 (J1938, grader 1.4): superseded.** 96 development cases x 3 = 288 episodes, mean 0.6875 on
  grader 1.4. The G1 gate refuses it on grader 1.6 because the fingerprint and bindings differ.
- **Pilot attempt 1 (J1939): cancelled.** It started before a valid G1 gate was in place (ungated), so it was cancelled
  at step 5 after 160 training episodes. Its sessions were unloaded. No result from it is used.
- **Route B (internal only):** the details are in `internal/rle/README.md` and are not reported here (O54). It has not been
  rerun on grader 1.6 (limitation). Its temporary resources were torn down (see `evidence/RESOURCES.md`).
- **G1 attempt 2 (J1954, grader 1.6): gate passed.** 96 development cases x 3 rollouts = 288 episodes, all scored, on the
  frozen development split (sha256 `5efbde5d…`). Mean reward 0.6772, base failure rate 0.3228, which passes the G1 gate.
  By bucket: banking 0.7896, insurance 0.4967, payments_capital_markets 0.7452. By subtask: submission 0.0608,
  FNOL 0.9326, dispute 0.6723, settlement 0.8181, complaint 0.7896. Session `session_0487b5e5` was unloaded by the
  watchdog (`evidence/v2/rle/t104/g1/watchdog-g1-2-cleanup.json`; gate decision `g1/g1-gate.json`). These are base-model numbers only.
- **Pilot, gated (grader 1.6): completed, 20 steps.** Same settings as T102 (8 groups x 4 rollouts per step,
  learning rate 4e-05, LoRA rank 32). It ran in three segments because each segment has a training-time budget:
  attempt 2 (`session_9cc82fc5`) trained steps 1 to 9 and saved `fsi-desk-pilot-step-9-state`; attempt 3 failed at
  session create with a transient TLS error (`ServiceRequestError`, unexpected EOF) and created no session
  (`evidence/v2/rle/t104/pilot/segment-3/pilot-3-reconcile.json`); attempt 4 (`session_4394d7a9`, J1959) resumed step 9's state and
  trained steps 10 to 19; attempt 5 (`session_ef145367`) resumed step 19's state, trained step 20 and ran the trained
  eval (96 development cases x 3 rollouts, the same seeds as G1). Every session was unloaded by its watchdog
  (`evidence/v2/rle/t104/pilot/segment-{2,4,5}/watchdog-pilot-{2,4,5}-cleanup.json`, status terminal, billing unverified per O30).
- **Paired eval (grader 1.6): `evidence/v2/rle/t104/paired-eval.json`.** Base arm = G1 attempt 2, trained arm =
  pilot attempt 5; `--compare` checked that both arms share the grader fingerprint, task, prompt and tool digests and
  the full (case, rollout, seed) schedule, and refuses an episodes file whose SHA-256 differs from its completion digest. New runs write that digest into their metrics.json; these two runs finished before that, so their digests are pinned in `labs/rle01/run_route_a.py` (`PINNED_EPISODES`) from the values J1959's own `--compare` wrote at 2026-12-16T20:44:51Z (a retrospective pin). The run files are committed: `g1/` (base arm) and `pilot/segment-{2,4,5}/` (episodes, data, metrics, token budget, lifecycle with repo-relative paths, cleanup receipts; the per-step pilot ledgers stay local for size), and the same pins cover these copies, so `python -m labs.rle01.run_route_a --compare evidence/v2/rle/t104/g1/episodes.jsonl evidence/v2/rle/t104/pilot/segment-5/episodes.jsonl` (with `PYTHONPATH` = repo root and `harness`) reproduces this file in any clone. Case bootstrap, 10,000 resamples,
  seed 20261215, 95% percentile interval.

  | Stratum | Cases | Base | Trained | Difference | 95% CI | Verdict |
  |---|---|---|---|---|---|---|
  | All | 95 | 0.684 | 0.754 | +0.069 | [0.037, 0.103] | improvement |
  | Payments and capital markets (3A + 3B) | 32 | 0.745 | 0.798 | +0.052 | [-0.010, 0.118] | no significant difference |
  | Banking (3C) | 32 | 0.790 | 0.912 | +0.122 | [0.060, 0.185] | improvement |
  | Insurance (3D) | 31 | 0.513 | 0.545 | +0.032 | [0.004, 0.067] | improvement |
  | Dispute (3A) | 16 | 0.672 | 0.749 | +0.077 | [-0.030, 0.190] | no significant difference |
  | Settlement (3B) | 16 | 0.818 | 0.846 | +0.028 | [-0.040, 0.088] | no significant difference |
  | Complaint (3C) | 32 | 0.790 | 0.912 | +0.122 | [0.060, 0.185] | improvement |
  | FNOL (3D) | 16 | 0.933 | 0.994 | +0.061 | [0.008, 0.124] | improvement |
  | Submission (3D) | 15 | 0.065 | 0.066 | +0.001 | [0.000, 0.002] | no significant difference |

  Subtask rows with 15 or 16 cases have wide intervals; read them with caution. **One case dropped:** all three trained
  rollouts of one insurance submission case hit the 240-second sample timeout, so it has no trained score; 8 of 288
  trained episodes timed out in total (0 of 288 base). Submission stays near zero in both arms: the pilot did not move it.
  This is a development-split result from a 20-step pilot; it is not a sealed or test-split result, and no test split was
  read. T102's two-bucket `evidence/v2/rle/paired-eval.json` is kept and is not comparable (different grader and splits).
