# T11 optional preview demonstrations

Use these lanes after the main SFT labs. Teach the evidence that exists at the
time of the workshop. An accepted job is not a trained model, and an admitted
session is not a completed training loop. The participant guides are
[Lab 2 RFT](../labs/lab02-preview.md) and [Day 3](../labs/day03-preview.md).

For this delivery, Q29 route A closes the RFT lane as a documented limitation
of the bounded preview. No more training is planned. The Programmed Training
smoke is complete. Present the saved pilot evidence and its unavailable
comparison plainly; final review still requires corrected guard behavior and
confirmed cleanup (delivery disposition (internal build note omitted),
[Q29 receipt](../../evidence/lab02/preview/oss120b-pilot-v3/delivery-disposition.json)).

## Lab 2 exact-code RFT

Track A uses the frozen 1,000 training and 100 validation examples. The grader
returns 1 only for one JSON string field whose code exactly matches the label.
Duplicate keys, extra fields and malformed output return 0. The service's
known-pass, known-fail and extra-field checks passed
([grader receipt](../../evidence/lab02/preview/oss120b-user-v2/grader-check.json),
[grader source](../../labs/lab02/preview_rft.py)).

The first admitted job failed before training: the service does not accept
system messages in reinforcement examples. The repaired preparation follows
the [pinned countdown format](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown/notebooks/demo.ipynb).
It places the unchanged instructions and source text in one user message.
The frozen evaluation prompts and labels stay unchanged. Keep the
[failed attempt](../../evidence/lab02/preview/oss120b-project-v1/training-events.json)
beside any later result.

The full-pack repair was cancelled at 15:52:05 UTC with no trained model or
checkpoint. J471 hit a status-read timeout and its fail-safe cancelled the job.
The terminal results file has only the `step,timestamp` header and no data rows.
The fixed watcher now tolerates two consecutive transient read failures and
cancels after a third; retries cannot extend the deadline. The historical Q25
handoff had raised the same job's allowance to USD 280, with an 18:40:47 UTC
cancellation trigger and 18:55:47 UTC absolute deadline. Those deadlines no
longer imply an active job. A fresh experiment requires a new journal and
reservation. At that checkpoint T11 remained incomplete. Serving and the RFT
comparison remain unavailable
([handoff](../../evidence/lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/handoff.json),
[terminal probe](../../evidence/lab02/preview/oss120b-user-v2/result-file-probe-1797004463.json),
[evidence index](../../evidence/lab02/preview/trackA/README.md),
[CHECKS](../../evidence/CHECKS.md)).

Q28 selects a fresh 364-row label-coverage pilot, one seeded training example
for each taxonomy/code label, while retaining all 100 validation rows and the
full 300 test plus 20 realistic scoring rows. This replaces Q25's measured-sizing
prerequisite because the cancelled run yielded no step timings. It is a
feasibility experiment, NOT a throughput-sized run or a completed comparison.
The separate USD 280 allowance brought the recorded project envelope to
USD 775.03 at submission. Use the spend log for the current total.
An independent durable guard must be ready before create, and
the absolute cap and measured-forecast early stop remain in force
([pilot preparation](../../evidence/lab02/preview/oss120b-pilot-v3/preparation/manifest.json),
[budget](../../evidence/lab02/preview/budget-pilot-v3.json),
[guarded runner](../../labs/lab02/run_pilot.py)).

The pilot was accepted at 16:08:35 UTC. Its first guard failed at 16:08:39 UTC,
and the temporary guard did not start until 16:09:36 UTC. The roughly 57-second
gap was not protected. J496 later adopted the same accepted job after the
nullable-method fix, with no new training POST or allowance. J496 then died
with the preceding agent session at 16:17:38 UTC; its last heartbeat was
16:17:32 UTC. The old recovery receipt is historical, not evidence of a live
guard. The original cancellation trigger was 19:23:35 UTC, with absolute
confirmation by 19:38:35 UTC. Admission is not an adapter or quality result
([admission](../../evidence/lab02/preview/oss120b-pilot-v3/training-submit.json),
[bound](../../evidence/lab02/preview/oss120b-pilot-v3/active-bound.json),
[initial failure](../../evidence/lab02/preview/oss120b-pilot-v3/watcher-error.json),
[historical recovery](../../evidence/lab02/preview/oss120b-pilot-v3/guard-recovery.json),
[guard loss](../../evidence/lab02/preview/oss120b-pilot-v3/guard-loss-rescue.json)).

The service's estimate was **07:18:35 UTC on 12 December 2026**, 15 hours 10
minutes after creation and **4.67 times** the 195-minute cancellation window.
Queue time counts against that window. This estimate is not measured step
throughput; it made cancellation without an adapter the likely outcome under
the allowance. Check the continuation guide (internal build note omitted) and terminal
receipt before any further action. Do not leave a remote job running under a
stale guard or replay a training submission
([service estimate](../../evidence/lab02/preview/oss120b-pilot-v3/training-submit.json)).

The pilot was cancelled at **17:24:31 UTC** with one cancellation request and
no replacement. The terminal job has no fine-tuned model or checkpoint.
Training had started at 16:20:10 UTC while protection was absent. Rewards at
steps 1, 6 and 10 are available as supporting telemetry; no total step count
was reported for the guarded completion forecast
([terminal result](../../evidence/lab02/preview/oss120b-pilot-v3/result.json),
[checkpoints](../../evidence/lab02/preview/oss120b-pilot-v3/checkpoints-99999.json),
[events](../../evidence/lab02/preview/oss120b-pilot-v3/events-99999.json)).

Show the [saved reward curve](../../evidence/lab02/preview/oss120b-pilot-v3/training-telemetry.png)
with its [source data](../../evidence/lab02/preview/oss120b-pilot-v3/training-telemetry.json).
The result file has ten training observations and only two validation points;
missing values are not filled. This is supporting telemetry, not frozen-test
quality. The service estimated many hours, so use this saved demonstration or
a separately completed run for a later workshop. Do not present the estimate
as a measured full-run duration. RFT quality and adapter latency remain
unavailable. The saved baseline reuse audit checks every
source and prompt hash for 420 examples per model. OSS120b is the RFT baseline;
the 20b SFT model is an additional comparator
([audit](../../evidence/lab02/preview/baseline-reuse.json)).

Explain the comparison as “the model you can run without fine-tuning compared
with the model you run after fine-tuning.” Keep model version and serving
qualifications in the evidence. A missing comparison is unavailable, not
“no significant difference.” Follow the
paired evidence standard (internal build note omitted).

Any future paid RFT experiment needs a telemetry-informed batch-size design,
a separate reviewed allowance and proof that its guard survives the owner
session. The independent liveness monitor checks every five minutes and flags
a heartbeat older than 60 seconds; it cannot guarantee detection within
60 seconds. The cancelled pilot is a read-only terminal no-op for that monitor
(continuation and operating limits (internal build note omitted)).

Pilot cleanup deleted both input files, the result file and both generated
evaluation scopes after retaining the archive. The latter three have GET 404
confirmation. The cancelled job record remains available for the saved demo
([input deletion](../../evidence/lab02/preview/oss120b-pilot-v3/inputs-cleanup.json),
[generated-artifact deletion](../../evidence/lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json)).

## Day 3 Programmed Training

Start with the offline notebook. Its correct and deliberately wrong outputs
are grader fixtures, not model measurements. The native cloud adaptation uses
the reference recipe's actual environments, renderer and trajectory conversion
with eight original synthetic notices. Four are training cases and four are
held out. It allows two updates and at most 32 sampling calls, two turns per
rollout and 512 generated tokens per turn
([native driver](../../labs/preview/programmed_native.py),
[pinned recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/tool_ner_rl)).

GlobalStandard token-native admission succeeded. DeveloperTier admission and
text-only mode were rejected. Do not treat these mode-specific results as a
project-wide access denial. The admission session was unloaded and independently
observed terminal; billing remains unverified
([admission](../../evidence/preview/programmed/native-admission-globalstandard.json),
[cleanup](../../evidence/preview/programmed/native-global-cleanup.json)).

The completed smoke made two optimizer updates and 32 sampling calls in about
three minutes. The same three of four held-out cases scored 1.0 before and after;
the remaining case scored -0.1 both times. One training group had nonzero relative
advantages, so this exercised the update path. There is no observed held-out
improvement. The independent unload check returned terminal `succeeded`
([summary](../../evidence/preview/programmed/native-smoke-1/summary.json),
[cleanup](../../evidence/preview/programmed/native-smoke-1/cleanup.json)). Four held-out synthetic templates cannot
establish an FSI quality improvement. Report updates, valid tool use, rewards,
reserved tokens and cleanup separately. Equal rewards within a training group
produce zero relative advantage; completing optimizer calls alone does not
prove a useful model change
([trajectory and update code](../../labs/preview/programmed_native.py)).

Both completed sessions were subsequently deleted. The smoke's three sampler
checkpoints and final training checkpoint were listed and their metadata archived
before deletion. Independent reads then returned HTTP 404 for the sessions and
checkpoint scopes. The saved checkpoints are no longer available to resume or
serve. Repeat a live demonstration with a fresh session and allowance check
([admission deletion](../../evidence/preview/programmed/native-global-deletion.json),
[smoke deletion and checkpoint metadata](../../evidence/preview/programmed/native-smoke-1-deletion.json)).

## Operating the demonstration

### Repeat the native smoke with fresh paths

Complete the [isolated runtime setup](../labs/day03-preview.md#optional-facilitator-setup-the-isolated-x64-cookbook-runtime)
first. Record a fresh USD 1 allowance, owner and 15-minute compute deadline.
Use the current reviewed ledger total below; do not reuse the historical
smoke's reservation. These commands launch paid work only at the final step.
The [checked-in launcher](../../labs/preview/run_native.py) exposes the local
configuration package to the isolated interpreter without installing the
entire workshop into that environment.

This facilitator-only live recipe has not been repeated against cloud
resources from the customer copy. Keep the offline path as the default.
Preserve the fresh allowance, owner, deadlines and watchdog checks before
a live repeat.

In terminal 1, choose a fresh path and start the independent watchdog.
Keep this terminal open. The watchdog has a 35-minute local window and
requests cleanup at the session's original 15-minute deadline.

```powershell
$suffix = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss')
$run = "outputs/preview/native-smoke-$suffix"
$state = "$run-watchdog.json"
Write-Output $run
& .\.venv\Scripts\python.exe -m labs.preview.programmed_watchdog --output $run --state $state
```

In terminal 2 at the same root, copy the exact printed path. Wait for
the state file, then verify the watchdog is live, fresh and bound to that
path. Stop if readiness fails.

```powershell
$run = Read-Host 'Exact output path printed by terminal 1'
$state = "$run-watchdog.json"
$cumulativeBefore = [double](Read-Host 'Reviewed cumulative USD total before the new USD 1 allowance')
& .\.venv\Scripts\python.exe -c 'import sys; from pathlib import Path; from labs.preview.programmed_smoke import _check_watchdog; _check_watchdog(Path(sys.argv[1]), Path(sys.argv[2]))' $state $run
if ($LASTEXITCODE -ne 0) { throw 'Watchdog readiness failed' }
& .\.venv\programmed-x64\Scripts\python.exe labs/preview/run_native.py --output $run --execute --training-type GlobalStandard --watchdog-state $state --cumulative-before-usd $cumulativeBefore
```

Do not close the watchdog when the worker finishes. Read its owned
cleanup receipt and verify the terminal service observation; an exit code
alone is insufficient. Archive metrics and checkpoint metadata, then
delete only the recorded completed session after its final consumer
finishes. Verify absence and update the registry. The saved run's
[deletion receipt](../../evidence/preview/programmed/native-smoke-1-deletion.json)
shows what to retain; never reuse its IDs for a new run.

### Shared operating rules

Run long operations in separate terminals that stay running, use bounded
command timeouts, and retain their receipts. Every
creation needs its spend entry, named owner and deletion deadline before
dispatch. A fresh independent watchdog must be alive before the runner starts.
Never repeat a creation after an ambiguous response: reconcile its exact
recorded identity first. The runners preserve failed attempts and keep cleanup
available when training stops
([RFT runner](../../labs/lab02/run_preview.py),
[session lifecycle](../../labs/preview/programmed_smoke.py),
[session watchdog](../../labs/preview/programmed_watchdog.py)).

The historical build allowance was USD 300 per operation and USD 1,500
cumulative before additional approval. A customer delivery needs its own
recorded allowance and approval owner; these historical figures authorize no new spend. T11's smaller recorded allowances remain in force for
its current dispatches. The allowance and watchdog are client controls, not
an Azure billing cap. Reconcile actual charges when available. The historical retention policy kept the
five shared SFT deployments until the dependent workflow reviews finished;
they expire on their recorded delete-by times, and this preview does not
expire them. T41 served a LoRA adapter separately, as an infrastructure demo
with no quality claim ([Lab 5 step 6](../labs/lab05.md#6-check-v4-managed-compute-quota-and-the-gpt-oss-120b-route),
[spend](../../evidence/SPEND.md), [resources](../../evidence/RESOURCES.md),
T11 plan (internal build note omitted)).

## Sources

- [Reinforcement fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Pinned countdown example](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown/notebooks/demo.ipynb)
- [Programmed Training quickstart](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/quickstart)
- [Pinned tool_ner_rl recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/tool_ner_rl)
- [Dated checks](../../evidence/CHECKS.md)
- [Pilot guard loss and cancellation](../../evidence/lab02/preview/oss120b-pilot-v3/guard-loss-rescue.json)
- [Pilot service estimate](../../evidence/lab02/preview/oss120b-pilot-v3/training-submit.json)
- [Pilot supporting reward data](../../evidence/lab02/preview/oss120b-pilot-v3/training-telemetry.json)
- [Independent monitor registration](../../evidence/lab02/preview/oss120b-pilot-v3/independent-monitor.json)
- [Pilot cleanup](../../evidence/lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json)
- [Spend](../../evidence/SPEND.md) and [resource registry](../../evidence/RESOURCES.md)
