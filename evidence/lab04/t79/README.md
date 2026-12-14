# T79 evidence: Lab 4 round 2, repository-level code repair

Status: calibration finished; the main RFT run is training. The frozen
before/after result is not yet available. The test split has not been scored
by any model outside the service's own validation evaluation of the main run.

T79 builds harder repository-level code-repair tasks, because in T75 the
MAI base already solved the round-1 tasks, so reinforcement fine-tuning (RFT)
had no room to show a gain ([T75 evidence](../README.md),
[RFT guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
Design, splits and acceptance criteria are in the T79 plan (internal build note omitted).
The task format and generator versions are in
[FORMAT.md](../../../labs/lab04/r2/FORMAT.md#generator-versions-and-calibration).

## Calibration results (calibration split only)

The MAI base cannot be called directly here, so a probe RFT job measures it:
the service scores the validation file at Step 0, before any training update,
and a durable BuildCoordinator job cancels the run right after that.

| Generator | Calibration tasks | MAI-Code-1.1-Flash base, Step 0 | gpt-oss-120b pass@1 | gpt-6-astra (frontier) pass@1 |
|---|---:|---|---|---|
| 1.0.0 | 16 | reward 0.874, 14 of 16 pass ([probe 1](probe1/collect.json), [per task](probe1/per-task.json)) | 11 of 16 ([receipt](calibration-oss120b-probe.json)) | 16 of 16 ([receipt](calibration-frontier-probe.json)) |
| 1.1.0 | 20 | reward 0.749, 15 of 20 pass ([probe 2](probe2/collect.json), [per task](probe2/per-task.json)) | 14 of 20 ([receipt](calibration-oss120b-g110.json)) | 20 of 20 ([receipt](calibration-frontier-g110.json)) |
| 1.2.0 | 20 | reward 0.749, 15 of 20 pass ([probe 3](probe3/collect.json), [per task](probe3/per-task.json), [local regrade](probe3/regrade.json)) | 6 of 20 ([receipt](calibration-oss120b-g120.json)) | 16 of 20; all 4 failures are answers outside the Python subset ([receipt](calibration-frontier-g120.json)) |
| 1.3.0 | 20 | reward 0.549, 11 of 20 pass ([probe 4](probe4/collect.json), [per task](probe4/per-task.json), [local regrade](probe4/regrade.json)) | 4 of 20 ([receipt](calibration-oss120b-g130.json)) | 16 of 20; all 4 failures are answers outside the Python subset ([receipt](calibration-frontier-g130.json)) |

The target is a base reward of about 0.3 to 0.6. Generators 1.0.0, 1.1.0
and 1.2.0 were all too easy for the MAI base. **Generator 1.3.0 is inside the
band at 0.549**, so the splits were frozen and the main run submitted. Generator 1.2.0 leaves one defect of each multi-defect release
out of the incident ticket, as operations would not have reported it yet,
and the ticket says the nightly regression run also fails elsewhere. The
unreported defect is chosen by hash order, never by any model's result.
That change cut gpt-oss-120b from 14 to 6 of 20, but the MAI base kept a
Step 0 reward of 0.749: its answers used about 6,200 reasoning tokens per
task, up from about 4,900, and it found the unreported defects. So, as the
lead required before any main run (Q55), the splits are not frozen and no
main run is submitted. The next generator version is chosen from the
calibration split and the specifications only.

Probe 3's per-task results show where the MAI base fails: all 5 misses are
in the MT-to-MX translator (3 of 4) and the reconciliation matcher (2 of 4).
It passed every accrual, payment-validation and securities-settlement task,
including the defect the ticket left out. Probes 2 and 3 used the same
defect combinations with different tickets, and 6 of 20 tasks changed outcome between them (3 each way), so
a single task's result is noisy. The local regrade of probe 3's Step 0
answers agrees with the service on all 20 tasks.

Which defects the failed answers left unfixed
([`missed_defects.py`](../../../labs/lab04/r2/missed_defects.py), calibration
only): each still-failing hidden test is traced to the seeded defects that
break it on their own. In probe 3 the 4 wrong repairs missed 7 defects, 3
reported and 4 unreported, all among five defects: the MT line wrap at
character 35, the field 70 truncation marker, the remittance line join, the
71A SHA charge-bearer mapping, and the matcher's (date, id) tie-break
([receipt](probe3/missed-defects.json)). The fifth failure was an answer
outside the Python subset. In probe 2, where every defect was reported, the 3
wrong mtmx repairs missed the same kind of defect, and one securities
settlement answer missed all 4 of its defects and broke 6 other tests
([receipt](probe2/missed-defects.json)). So the base model's misses come
mostly from subtle conventions, reported or not, rather than from what the
ticket leaves out.

Generator 1.3.0 makes the ticket closer to a real first report. Operations
report one defect of each multi-defect release, and the nightly regression
run catches the rest, so 40 of the 60 calibration defects are unreported
(1.2.0: 20 of 60). The reported defect is chosen by hash order. Tickets
also drop the reasoning clause operations had attached ("..., because D2
stays 31 when D1 is below 30"), keeping the observed and expected figures;
this changes 3 of the 78 ticket texts. Mix and site assignment are
unchanged.

Probe 4 measured it: the MAI base scored a Step 0 reward of **0.549**, 11 of
20 tasks ([step 0 event](probe4/step0-event.json),
[per task](probe4/per-task.json)). That is inside the 0.3 to 0.6 target band,
so the lead's calibration gate (Q55) passed. The local regrade of probe 4's
Step 0 answers agrees with the service on all 20 tasks: 11 pass, 6 wrong
repairs and 3 answers outside the Python subset
([regrade](probe4/regrade.json)). Its 9 misses spread across all five
codebases, not only the two that failed in probe 3. Wrong repairs: 3 of 4
MT-to-MX tasks, 2 of 4 securities settlement and 1 of 4 accrual. Answers
outside the Python subset: 2 of 4 reconciliation and 1 of 4 payment
validation.

The 6 wrong repairs missed 13 defects, 3 reported and 10 unreported
([receipt](probe4/missed-defects.json)). Both securities settlement answers
fixed none of their defects, the reported one included, and passed 33 of 50
hidden tests. The MT-to-MX misses are again the line wrap at character 35
and the field 70 truncation marker; the accrual miss is the unreported
30/360 US D2 rule. So on 1.3.0 most misses are defects the ticket did not
report, on top of the same subtle conventions as before.

From 1.2.0 to 1.3.0 every signal except the frontier fell: MAI base 15 to
11 of 20, MAI-Thinking-1 13 to 8, gpt-oss-120b 6 to 4. The frontier stayed
at 16 of 20, and its 4 failures are answers outside the Python subset, not
wrong repairs, so the tasks remain solvable. The splits were then frozen
([manifest](../../../data/packs/mai-code-repair-r2/manifest.json), `frozen`
block, commit 2731c3f) and the main run submitted; nothing in the pack may
change from that point (O8).

## Main run `main1`

Submitted 13 December 2026 at 04:51 UTC, after the pre-registration was
committed ([pre-registration](main1-preregistration.md), commit c2e6f8c):
`ftjob-1418667cd2984c53b972db75bb7d26c3`, MAI-Code-1.1-Flash on the
Developer tier, 1 epoch, 83 training tasks, and the frozen 40-task test split
as the validation file ([request](main1/training-request.json),
[response](main1/training-submit.json)). The service's own estimated finish
was 19.0 hours after submission; the cost guard was set to cancel at 26 job-hours, later extended to 52 hours after submission (see below). The
final step is the evaluated model, whatever the validation curve shows.

Pace at 08:26 UTC ([progress](main1/progress.json)): training started at
05:10, the Step 0 evaluation ended at 05:53, and steps 1 to 4 took 27 to 37
minutes each. At 33 minutes a step on average, 11 steps take about 6.6
training hours, far inside the guard. The step count is an assumption: T75
trained 40 rows in 5 steps at batch size 4, so 83 rows give about 11.
That assumption was wrong: attempt 1 reached step 20 at 19:29 UTC.

Attempt 1 then failed at 19:51 UTC with no error detail, and the service
retried by itself: preprocessing (retry 1) at 19:58 and training (retry 1)
at 20:05 UTC ([retry receipt](main1/retry.json)). The lead extended the cost
guard to 52 hours after submission, an absolute deadline of
2026-12-15T08:51:05Z, before any held-out result existed (O31,
[amendment 1](main1-preregistration.md)). Nothing else changed: the final
step is still the evaluated model, and no reward is read for any decision.
Whether the failed attempt billed training hours is recorded when the job
ends.

The retry then logged no step event at all. Under the lead's stall rule
(O32, set at 00:40 UTC on 14 Dec), no step event by 06:00 UTC means the
retry is stalled. The check at 06:09 UTC found the job still running with no
step since the retry started ([check](main1/o32-check.json)), so main1 was
cancelled at 06:18:36 UTC ([cancel receipt](main1/cancel.json)). It has no
deployable model. Its attempt-1 rewards are descriptive only.

The descriptive record ([scorecard](main1/scorecard.json)) uses attempt 1's
own service evaluations, because the retry reached no step. On the 40 frozen
test tasks, Step 0 passed 18 (45%, Wilson 95% interval 30.7% to 60.2%, mean
reward 0.450) and Step 20 passed 22 (55%, 39.8% to 69.3%, mean reward
0.549). This is not a before/after result: attempt 1 left no model to deploy,
so no paired interval is reported and no claim is made. main2 is the
evaluated run.

## Main run `main2`

The identical recipe, resubmitted at 06:21:41 UTC on 14 December 2026 as
`ftjob-c174e6c485c24513876ac8aa07a75220`
([request](main2/training-request.json), [response](main2/training-submit.json),
[amendment 2](main1-preregistration.md)). `run_r2.py submit --same-as main1`
checks before any upload that the model, hyperparameters, grader, pass
threshold and the prepared files' hashes equal main1's, and reuses main1's
seed (956002718, kept by the service). Only two things differ. The training
tier is Global, which O32 prefers for capacity and the service accepted. The
cost guard is 30 hours from submission, to 2026-12-15T12:21:41Z
([guard](main2/watch-guard.json)). main2's final step is the evaluated model.

Pace at 09:37 UTC ([progress](main2/progress.json)): training started at
06:57 UTC, the Step 0 evaluation ended at 07:57, and steps 1 to 3 took 28 to
31 minutes each. The projection is about 13.6 training hours for 21 steps,
finishing about 20:34 UTC on 14 December, inside the guard. This is pace
only; no reward is read for any decision.

The pre-registered frontier reference was scored on the frozen test split
while main1 trained; no decision depends on it. `gpt-6-astra` passed 33 of
40 tasks (82.5%, Wilson 95% interval 68.1% to 91.3%). Of the 7 failures, 6
were answers outside the Python subset and 1 was a wrong repair, with no
request errors ([receipt](test-frontier.json)).

MAI-Thinking-1 is a further difficulty signal: 13 of 20 on the 1.2.0
calibration split, mean reward 0.649 ([receipt](calibration-maithinking-g120.json)),
and 8 of 20 on 1.3.0, mean reward 0.400 ([receipt](calibration-maithinking-g130.json)).
Its short-lived deployments and receipts are in [signals/](signals/). It is a
comparator only and never a source of training data.

## What the probes show

- **Per-task Step 0 results exist.** Each RFT job links an evaluation whose
  runs are named "Step 0" to "Step N", with one output item per validation
  task ([probe 2 per task](probe2/per-task.json)). The main run uses this for
  a paired comparison of the base (Step 0) and the tuned model (final step)
  on the same test tasks.
- **Cost of a probe.** The cancelled jobs emit no billed-hours event. From the
  job's own event times, probes 1 to 4 ran 0.613 h, 0.761 h, 0.851 h and
  1.274 h from "Job started" to cancel. At USD 40 per Developer job-hour
  ([T75 pricing](../t75-retry1/pricing.json)) that is about USD 24.50,
  USD 30.46, USD 34.06 and USD 50.96. The billing basis is UNVERIFIED
  ([spend record](spend.json)).
- **Clean-up.** Each probe's uploaded training and validation files are
  deleted after collection ([probe 1](probe1/cleanup-files.json),
  [probe 2](probe2/cleanup-files.json), [probe 3](probe3/cleanup-files.json),
  [probe 4](probe4/cleanup-files.json)); the cancelled jobs are marked in
  [RESOURCES.md](../../RESOURCES.md).

## Replay bundle

The local regrades and missed-defect reports read the service's own answers
from the evaluation linked to each job. Those answers are not kept anywhere
else, so [replay/](replay/) keeps a copy: for each probe, the task rows it
uploaded and its Step 0 answers (`sample.output` only; the rows are the
inputs). The rows are checked byte for byte against each probe's
`preparation.json`. Probe 1's rows are rebuilt with `build_pack.py` from
commit cd280fb, the build it uploaded; its committed reports keep their
historical label 2c72653, and its 16 rows are byte-identical there
([manifest](replay/manifest.json)).

`regrade_steps.py` and `missed_defects.py` take `--offline <bundle>` and
`--out <file>`; offline they use no client, no sign-in and no git.
[`replay_bundle.py`](../../../labs/lab04/r2/replay_bundle.py) replays every
committed report in a child process that cannot import a client, open a
socket or call git. All 4 regrades and 3 missed-defect reports rebuild equal
in every field except `at`, with no score mismatches, and the committed
reports are left unchanged ([replay check](replay/replay-check.json)). The
bundle passes the export's confidentiality check. A live regrade also saves
its answers here, so the main run's report is replayable too. MAI base
outputs are evaluation evidence only, never training data (O1 rule 6).

## Files

| File | What it holds |
|---|---|
| `probeN/preparation.json` | Hashes of the uploaded train and validation files |
| `probeN/training-request.json`, `training-submit.json` | The exact request and the service response |
| `probeN/step0-event.json`, `cancel.json` | The Step 0 metrics event and the cancel receipt |
| `probeN/collect.json`, `per-task.json` | Job events and per-task Step 0 results |
| `probeN/regrade.json`, `missed-defects.json` | Local regrade of the service's answers; defects the base model left unfixed (calibration only) |
| `replay/<run>/` | Uploaded task rows and the service's saved answers, for offline replay |
| `replay/manifest.json`, `replay-check.json` | Hashes, sources and replay commands; the offline replay result |
| `main1/progress.json` | Main run pace: minutes per step and projected training hours |
| `main1/o32-check.json`, `main1/cancel.json` | The O32 stall check (pace only) and main1's cancel receipt |
| `main1/scorecard.json` | main1's descriptive service record: attempt 1's Step 0 and Step 20 on the frozen test tasks, no claim |
| `main2/progress.json`, `main2/watch-guard.json` | main2's pace and its 30-hour guard deadline |
| `test-<key>.json` | Deployed pass@1 on the frozen test split, with every answer's outcome |
| `calibration-<model>-<generator>.json` | Difficulty signals on the calibration split, with every answer's outcome |
| `spend.json` | Cost estimates per operation; the ledger is [SPEND.md](../../SPEND.md) |

## Sources

- [RFT guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- T79 plan (internal build note omitted) and [task format](../../../labs/lab04/r2/FORMAT.md)
- [T75 evidence](../README.md) and [T75 pricing](../t75-retry1/pricing.json)
