# MAI repository code-repair pack, round 2 (T79)

This pack holds repository-level code-repair tasks for Lab 4 round 2. Each
task is a small multi-module Python codebase of the kind FSI engineering
teams maintain, with two to four seeded defects (train also has each of its
defects once on its own), an operations-style incident ticket that reports
one defect of each release (the regression run holds the rest), and a hidden
test suite written from the codebase's `SPEC.md`. It replaces nothing: the round-1 pack in
[`../mai-code-repair/`](../mai-code-repair/README.md) and its T75 results stay
as the teaching point that fine-tuning cannot help when the base model already
solves the task ([T75 evidence](../../../evidence/lab04/README.md)).

All codebases, specifications, tests and defects are original workshop
material. No third-party code is used. Labels are produced by running the
reference code, not by any model. This is **not human gold**, and the finance
rules are teaching contracts, not complete standards or financial advice.

> **Status: generator 1.3.0 build, frozen on 13 December 2026 at 04:45 UTC
> (commit 2731c3f; `frozen` block in [manifest.json](manifest.json)).**
> Generator 1.0.0 (commit
> 2c72653) was too easy: probe RFT 1 gave the MAI base a Step 0 reward of 0.874
> (14 of 16 calibration tasks). Generator 1.1.0 (commit 1a0d055) removed SPEC
> section pointers from tickets and bundled two to four defects per task;
> probe RFT 2 gave 0.749 (15 of 20). Generator 1.2.0 leaves one defect of each
> multi-defect release out of the ticket, as operations would not have seen
> it yet, and the ticket says the nightly regression run fails elsewhere
> ([FORMAT.md](../../../labs/lab04/r2/FORMAT.md#generator-versions-and-calibration)).
> Probe RFT 3 gave 0.749 again (15 of 20). Generator 1.3.0 reports one
> defect of each multi-defect release and leaves the rest to the regression
> run, and drops the reasoning clause from 3 of 78 ticket texts. Probe RFT 4
> gave 0.549 (11 of 20), inside the 0.3 to 0.6 target, so the splits were
> frozen. No model scored the test split before the freeze. From the freeze
> on, no split is edited, rebuilt or used for any choice (O8); the test split
> is the main RFT run's validation file and the deployed scoring set.

## Build

```
.venv/Scripts/python.exe labs/lab04/r2/build_pack.py
```

The build is deterministic. It first runs the codebase check in
[`repo_grader.py`](../../../labs/lab04/r2/repo_grader.py) for every codebase:
the reference passes every hidden test, every seeded defect fails at least one,
and every recorded near-miss fix still fails at least one. [manifest.json](manifest.json)
records the generator version, the grader revision and SHA-256 hashes of every
split and codebase file.

## Splits

Bug sites, not tasks, are assigned to splits by SHA-256 order, so no defect
appears in two splits. Codebases are shared across splits. The question this
measures is the one an engineering team asks: after training on earlier
incidents in our code, does the model fix new incidents in the same code?

| File | Role | Tasks |
|---|---|---:|
| `train.jsonl` | RFT training file | see [manifest.json](manifest.json) |
| `validation.jsonl` | Calibration split: difficulty checks and setting choice only | 20 |
| `test.jsonl` | Frozen test split; uploaded as the RFT validation file after freezing | 40 |

## Coverage of the brief

The five codebases seed 78 defects. 20 of them span two files, and 58 come
with a near-miss fix that the hidden tests must reject. Tasks combine
defects: train has 33 one-defect, 30 two-defect and 20 three-defect tasks;
calibration has 5 two-defect, 10 three-defect and 5 four-defect tasks; test
has 10 two-defect, 15 three-defect and 15 four-defect tasks. 52 of 83 train
tasks, 19 of 20 calibration tasks and all 40 test tasks need changes in more
than one file.

The table maps each convention in the T79 brief and each incident class in
the lead's instruction (O12) to its seeded defects (ids from each codebase's
`bugs.json`) and the number of tasks that seed them in each split, counted
from the frozen 1.3.0 files. Because each defect belongs to one split, some
areas appear in only one split: leap years are tested only on unseen
defects, and negative rates are trained only. The 17 defects not listed
cover other incident classes in the same codebases (for example BIC branch
normalisation, SEPA reachability, half-even rounding and reference
normalisation).

| Brief item | Seeded defects | Tasks (train / calibration / test) |
|---|---|---|
| Actual/Actual ICMA with irregular coupon periods | `accrual-icma-stub-actual-period`, `accrual-isda-year-split` | 5 / 0 / 6 |
| 30E/360 against 30/360 US end-of-month rules | `accrual-30360-us-d2-rule`, `accrual-30e360-isda-termination`, `accrual-feb-eom-leap`, `accrual-eom-roll-lost` | 10 / 2 / 5 |
| Modified following across month ends and several holiday calendars | `accrual-joint-calendar-modfol`, `accrual-gbp-calendar`, `payval-cal-month-end-roll`, `payval-joint-calendar`, `payval-cal-target2-easter-monday`, `payval-cal-fedwire-observed`, `secsettle-joint-calendar`, `secsettle-target-easter-2026`, `secsettle-weekend-roll` | 13 / 3 / 29 |
| T+1 against T+2 by asset class | `secsettle-corp-bond-cycle`, `secsettle-t1-cutover`, `secsettle-cad-onboarding`, `secsettle-fx-cross-usd`, `secsettle-fx-usd-intermediate` | 8 / 5 / 4 |
| FX cross rates with rounding at each leg | `recon-fx-usd-leg-rounding`, `recon-fx-nzd-priority`, `recon-fx-jpy-quote-decimals`, `mtmx-rate-36` | 0 / 6 / 11 |
| ISO 4217 minor units, including zero-decimal currencies | `payval-ccy-clp-minor`, `payval-ccy-minor-scale`, `payval-ccy-fraction-digits`, `mtmx-jpy-minor`, `mtmx-charges-ccy`, `recon-krw-zero-decimal`, `accrual-rounding-jpy-half` | 9 / 3 / 17 |
| IBAN country lengths and check digits | `payval-iban-length-sa`, `payval-iban-letter-value`, `payval-iban-reserved-check-digits`, `mtmx-iban-detect` | 10 / 0 / 8 |
| ISIN, CUSIP and SEDOL check digits | `secsettle-isin-luhn-direction`, `secsettle-cusip-letter-value`, `secsettle-sedol-weights`, `secsettle-sedol-vowel-position` | 14 / 4 / 0 |
| ISO 20022 nested mapping with optional elements (MT103 to pacs.008) | `mtmx-instdamt-always`, `mtmx-rmtinf-empty`, `mtmx-71f-repeat`, `mtmx-chrgbr-sha` | 17 / 3 / 0 |
| Leap years | `accrual-feb-eom-leap`, `mtmx-feb29` | 0 / 0 / 9 |
| Negative rates | `accrual-negative-rate-floor` | 5 / 0 / 0 |
| Partial periods | `accrual-icma-stub-actual-period`, `accrual-actual-days-inclusive` | 0 / 4 / 6 |
| Day-count off-by-one (O12) | `accrual-actual-days-inclusive`, `accrual-isda-year-split` | 5 / 4 / 0 |
| Cut-off or time-zone slip (O12) | `payval-cutoff-ny-dst`, `payval-tz-utc-slip`, `payval-cutoff-equal-time`, `secsettle-late-trade-cutoff` | 4 / 2 / 8 |
| Rounding at the wrong FX leg (O12) | `recon-fx-usd-leg-rounding` | 0 / 2 / 0 |
| Name truncation and character set (O12) | `mtmx-wrap-boundary`, `mtmx-trunc-indicator`, `mtmx-join-space`, `mtmx-safe-start-dash`, `mtmx-charset-address` | 4 / 9 / 6 |
| Wrong charge-bearer mapping (O12) | `mtmx-chrgbr-sha` | 0 / 3 / 0 |
| Reconciliation tolerances and partial matches (O12) | `recon-tolerance-min-not-max`, `recon-tolerance-bps-wrong-amount`, `recon-tolerance-saturday-business-day`, `recon-value-window-compensating`, `recon-matcher-entry-reused`, `recon-matcher-partial-ids-unsorted` | 12 / 0 / 16 |

A defect can appear in more than one row, and a task can seed defects from
more than one row, so the counts do not add up to the split sizes.

## What the model sees, and what the grader sees

Only `messages` go to the model: a system prompt with the output format and
the Python subset, then the ticket, `SPEC.md` and every source file. The model
returns `### FILE: <path>` headers, each followed by one complete corrected
file. The grader also receives `repo_files` (the buggy sources),
`hidden_tests` and `reference_changed_lines`. `reference_patch` is for
reviewers and is never uploaded.

## Reward and pass@1

Reward is 0 unless every hidden test passes. A complete repair earns 1.0 minus
an edit penalty of at most 0.05 for lines changed beyond the reference fix.
pass@1 means every hidden test passes on the first response. The grader is a
bounded interpreter for a stated Python subset, never `exec` or `eval`.

## Limitations

- Synthetic codebases and defects; realism comes from public conventions and
  real incident classes, not customer code.
- Holiday tables and market rules are written from public sources and must be
  checked against official calendars before any real use.
- The interpreter supports a Python subset only; the prompt states it.
- 40 test tasks give wide intervals. Treat results as a smoke test, not an
  MVP decision.
- Known defect in the `recon` reference, found in review after the freeze
  (13 Dec 2026). When a candidate's FX rate is missing, `converted_minor()`
  returns `None` (SPEC 3.4), but `match_line()` passes that `None` to the
  tolerance and partial-match steps, so `reconcile()` raises `TypeError`
  instead of returning a result. For example, a USD line against a EUR ledger
  entry with an empty rate table. SPEC section 6 does not say what a missing
  rate means for matching. No hidden test reaches this path: every test
  passes on the reference, so no task's pass or fail depends on it: a model
  that also fixes it keeps the same pass@1. Its reward can still fall a
  little, because the grader's edit penalty charges for changed lines beyond
  the reference allowance (one extra filter line on a training task scored
  0.99986 instead of 1.0, still a pass). Frozen test sets never change after a result, so the frozen
  generator 1.3.0 pack and the `main1` run stay unchanged. The fix (treat a
  candidate with no rate as not convertible, say so in SPEC 6.3, and add a
  specification-based test) goes into the next generator version, before
  the pack is reused for MAI-Code-2-Flash.
