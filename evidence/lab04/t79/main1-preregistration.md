# T79 main RFT run `main1`: pre-registration

Status: FINAL. Written before the main-run POST, as the lead required in
Q55. Nothing below may change after submission. The hashes are those of the
generator 1.3.0 build (commit 5eda2dc); it is used only if probe 4 puts the
base Step 0 reward inside the calibration band.

Committed before submission: probe 4 measured the base Step 0 reward at
0.549 on the 20-task calibration split (11 of 20 pass;
[receipts](probe4/step0-event.json)), inside the 0.3 to 0.6 band. The pack
was frozen at 2026-12-13T04:45:10Z in commit 2731c3f, with exactly the three
hashes below ([manifest](../../../data/packs/mai-code-repair-r2/manifest.json),
`frozen` block). The upload files were prepared from the frozen splits at
04:48:06Z ([preparation](main1/preparation.json): train 83 rows, validation
40 rows from `test.jsonl`). This file is committed before the POST.

## What is fixed

| Item | Value |
|---|---|
| Base model | MAI-Code-1.1-Flash, version 2026-09-15, Developer training tier |
| Pack | generator 1.3.0, frozen in [manifest.json](../../../data/packs/mai-code-repair-r2/manifest.json) (`frozen` block) |
| Training file | `train.jsonl`, 83 tasks, SHA-256 `32fa6a5bb14656caf89af1f7b10f56d12497dc497d5de7e9452de35ba3cafb22` |
| Validation file | the frozen test split `test.jsonl`, 40 tasks, SHA-256 `7c085a358aaba4c1fd9b0406eecd971ee92abb2fc1797768a9da8e111999e2e4` |
| Calibration split | `validation.jsonl`, 20 tasks, SHA-256 `2978d7166fbb3a4c580cf345a575532778b9c42901e5e08216d602552e60683b`; used for difficulty only |
| Grader | revision 2.0.0, `repo_grader.py` SHA-256 `6fc0cd76a1f4b82f840321f0efa4cce09f263e2c3436244657c00df5f58e3c7d`, pass threshold 0.5 |
| System prompt | SHA-256 `7ed95b6b21b8cdbaedf92972d5dbc92bb3c775e3014520f2582be52c106c4d43` |
| Hyperparameters | `n_epochs` 1, `batch_size` 4, `learning_rate_multiplier` 1.0, `compute_multiplier` 1.0, `eval_interval` 1, `eval_samples` 1 |
| Cost guard | 26 job-hours, about USD 1,040 at USD 40 per Developer job-hour ([T75 pricing](../t75-retry1/pricing.json)): `run_r2.py watch --cap-minutes 1560` cancels at the cap. Lead decisions Q55 and Q56 |

The test split is the RFT validation file only because the task brief asks
the service to report Step 0 and final rewards on exactly those tasks.
Validation data is evaluated, not trained on
([RFT guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
O8 forbids any choice based on it.

## Rules

1. **The final step is the evaluated model**, whatever the validation curve
   shows. No early stop, no checkpoint choice and no setting change based on
   any validation or test reward.
2. **One epoch is a pre-registered default, not a selection.** No calibration
   training curve exists, and none is used.
3. **The cost guard is a cost and safety stop only.** If it fires, the run
   is reported as cost-stopped with no tuned model. Its per-step validation
   rewards are reported as descriptive only. Deploying a cancelled job's last
   checkpoint is UNVERIFIED for MAI and is not a fallback.
4. **Pace.** After training steps 1 and 2, minutes per step and projected
   job-hours are recorded (`main1/progress.json`) and reported to the lead.
   Above 26 h the run continues unless the projection exceeds about 40 h;
   then the lead decides, never on reward grounds. Why 26 h: the service's
   own estimated finish for a 1-epoch run was 14.4 h (probe 1) and 18.9 h
   (probe 2), and T75 trained about 2.4 times longer than its estimate.
5. **Primary paired result.** For each of the 40 test tasks, the service's
   Step 0 answer (the base model before any update) against its final-step
   answer (the tuned model), both graded by the same grader: McNemar and a
   paired bootstrap 95% interval of the pass-rate difference. Claim a gain only
   if the interval excludes zero; otherwise report "no significant
   difference". The base side comes from the service's Step 0 eval, not a
   separate base deployment, because MAI base inference is deprecated in this
   subscription ([catalog](../base-catalog.json)).
6. **Beside it.** Deployed tuned pass@1 on the same 40 tasks with a Wilson
   interval, the frontier reference (`gpt-6-astra`) with a Wilson interval,
   and failures split into wrong repairs and answers outside the Python
   subset (local regrade of the service's answers). T75's round-1 result stays
   beside it, unchanged.
7. **Every run is reported**, including a run with no gain or a cost-stopped
   run.

## Sources

- [RFT guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- T79 plan (internal build note omitted), [scorer](../../../labs/lab04/r2/score_r2.py), [regrade](../../../labs/lab04/r2/regrade_steps.py)
