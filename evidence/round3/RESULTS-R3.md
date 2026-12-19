# Round-3 paired evaluation

Status at 17 December 2026, 09:00 UTC (T109, continuing T107 under O67,
O71 and O72): **closed, time-boxed**. All four packs have a registered
selection outcome. A-code selected epoch 2. A-extract and B-code are
`fallback_required`. B-extract is not completed (time-boxed): its grid is incomplete.
The A-code paired held-out comparison is **not completed (time-boxed)** after seven attempts (o67 to o67r7). The last attempt measured the untuned base on sealed-v3 (100 of 100), but the tuned model's sealed-v3 cell and both frozen-round1-test cells have no answers. There is
no measured round-3 gain, no-gain result or regression for any pack.
[Final outcome](#t109-final-outcome-17-december-0900-utc).
[T109 update](#t109-update-16-december-1540-utc),
[17:30 UTC addendum](#t109-addendum-16-december-1730-utc), [18:50 UTC addendum](#t109-addendum-16-december-1850-utc), [17 Dec 02:40 UTC addendum](#t109-addendum-17-december-0240-utc).
Training success and validation scores are not evidence of held-out improvement.
Execution plan (internal build note omitted),
[historical outcome](TIMEBOXED-RESULTS.md).

## Comparison and acceptance

For each complete validation grid, the registered selector chooses among
epochs 1, 2 and 3 using sample zero, with every retained error counted.
An incomplete grid remains unselected. If all three candidates fail the
invalid-output gate, the registered outcome is `fallback_required`;
T107 records the LR0.1 fallback as not run (time-boxed), without a substitute
model. The committed selection must precede every held-out call.
[Registration](preregistration.json), T107 plan (internal build note omitted).

The required comparison is fresh untuned gpt-oss-20b versus the selected
round-3 model on both sealed-v3 (100 cases per pack) and frozen-round1-test
(300 cases per pack), with matched prompts and request options. Existing
evaluation code supplies case-level paired 95% bootstrap intervals,
2,000 resamples and seed 42. A metric shows a gain only when its interval
excludes zero above it, and a regression only when the interval excludes
zero below it. Otherwise it is reported as no significant difference.
Both co-primary metrics remain visible, including mixed outcomes.
[Registration](preregistration.json),
[paired evaluator](../../labs/round3/heldout.py),
[report builder](../../labs/round3/heldout_capture.py).

These are pattern measurements: one sample per held-out item, with the
committed selection and evaluation freeze. Workflow acceptance calibration
is not established. There is no workflow acceptance or straight-through
claim. [Q167 scope decision](t107/Q167-decision.json).

## Current pack status

| Pack | Validation positions still missing at T107 start | Selected epoch | Sealed-v3 paired result | Frozen round-1 paired result |
|---|---:|---|---|---|
| A-extract | 301 | No qualified epoch; `fallback_required` | Not run: no qualified model | Not run: no qualified model |
| A-code | 600 | [2, committed in d51e3818](recovery/bs1-r1/selection/a-code.json) | Not completed (time-boxed): base measured 100 of 100, tuned 0 of 100, no paired interval | Not completed (time-boxed): neither arm measured |
| B-extract | 1,097 | Not completed (time-boxed): incomplete grid | Not run: incomplete grid | Not run: incomplete grid |
| B-code | 1,582 | [No qualified epoch; `fallback_required`, committed in 13f4f177](recovery/bs1-r1/selection/b-code.json) | Not run: no qualified model | Not run: no qualified model |

Counts cover both registered validation samples. A saved timeout or the
permanent Q99 unknown-dispatch closure is an observation, not a missing
position. No such request is replayed.
[Retained inventory](TIMEBOXED-RESULTS.md),
[frozen interrupted-candidate predecessors](t107/validation-predecessors.json).

### T109 final outcome (17 December 09:00 UTC)

**Retry o67r7 outcome.** The full `labs/round3` suite passed at `e990c5a5` (J2005), and the loader fix worked: no capture failed in the loader. The tuned host `a-code-selected-o67r7` was ready at about 06:34 UTC, and the base `fsi-lab03-a-code-base-109d` at 06:58 UTC. The plan `t109-a-code-o67r7` was published (`6322cb80`) and frozen at 07:17 UTC. Then:
- **Base, sealed-v3: complete**, 100 of 100 answers (07:17 to 07:59 UTC).
- **Tuned, sealed-v3: no answers.** At 07:28 UTC the capture stopped with `Measurement owner is stale, stopped, unready or expired`. The owner's last heartbeat was 07:23:32 UTC. At 07:25:33 the guard found it stale (over the 120 s budget), wrote a stop and deleted the host (absent at 07:26:12). The tuned cell has no `records.json` and no response file. Why the owner loop paused for over two minutes is **UNVERIFIED**. The base capture and another task's heavy job were running at the same time.
- **Base, frozen-round1-test: no answers.** Both attempts failed the pre-dispatch check `Pending Managed Compute requests do not fit the original hosting window`. About 22 minutes of the base host's 2-hour window were left.
- **Tuned, frozen-round1-test:** not attempted, because the tuned host was gone.

The pipeline stopped both hosts. The tuned host was deleted after 0.88 hours. The base host was deleted at 08:19:49 UTC, after about 1.7 hours. The offline report was built with no paired cell. Receipts: [report](heldout/t109-a-code-o67r7/report.json), [tuned state](measurement-hosts/a-code-selected-o67r7/state.json), [tuned guard state](measurement-hosts/a-code-selected-o67r7/guard-state.json), [base terminal receipt](managed/fsi-lab03-a-code-base-109d/terminal.json), base sealed-v3 capture (restricted to the source repository).

**Descriptive, not a comparison.** Untuned gpt-oss-20b (Managed Compute) on A-code sealed-v3 (n = 100, one sample): code-exact 0.87, code-set F1 0.888, invalid outputs 0.03, empty outputs 0.02. There is no tuned arm, so there is no paired interval and no claim of improvement, no difference or regression. The number was seen after the epoch-2 selection was committed (`d51e3818`). It was not used to select or tune anything (O8, O14).

**No further retry.** A full pipeline takes about 2.75 hours. A new attempt queued at 09:00 UTC would end at about 11:45 UTC at best, with the owner-stall cause unknown and no time left before the 12:00 UTC time-box. The lead recorded this decision in the decision log. The epoch-2 selection, the O67 wrapper, the loader fix and every receipt stay valid for a later re-run under a new operation name.

**Honest outcome per pack.**

| Pack | Outcome |
|---|---|
| A-extract | `fallback_required`: all three epochs fail the invalid-output gate (10, 16 and 15 against a maximum of 2). No qualified model, so no held-out run. The LR0.1 fallback is not completed (time-boxed). |
| A-code | Epoch 2 selected and held-out eligible. Paired held-out comparison **not completed (time-boxed)** after seven attempts: base sealed-v3 measured, tuned sealed-v3 and both frozen-round1-test cells not measured. |
| B-extract | **Not completed (time-boxed):** epoch-2 validation capture failed at 543 of 600 positions (J1894), cleanup confirmed (J1899). No selection, no held-out run. |
| B-code | `fallback_required` from the complete grid (J1928, `13f4f177`): epochs 1, 2 and 3 have 5, 3 and 3 invalid first answers against a maximum of 2. No held-out run. |

Round 3 therefore has **no held-out before/after result** for any pack. The workshop's paired results stay those of rounds 1 and 2 ([historical outcome](TIMEBOXED-RESULTS.md)). Validation scores are not held-out evidence.

**O67 amendment.** The 1,800 s round3 startup grace is in [`labs/round3/o67_grace.py`](../../labs/round3/o67_grace.py) (`7cf5309c`), with its focused test. It was committed before any held-out request. `measurement_host.py` is unchanged, at its pinned hash.

**Automated checks.** Full `labs/round3` suite at `e990c5a5`: J2005, 1,361 passed, exit 0. `labs/round3/tests/test_heldout.py`: 36 of 36 at `e990c5a5`.

**Spend.** No cost cap applies (O71). Estimates for o67r7: tuned hosting about USD 0.26 (0.88 h at the USD 0.30 planning rate), base A100 hosting about USD 6.6 (about 1.67 h at USD 3.95). The tuned sealed-v3 request estimate (USD 0.30) settles at USD 0 because no request was sent. Rows are in [SPEND](../SPEND.md) and [RESOURCES](../RESOURCES.md).

### T109 update (16 December 15:40 UTC)

T109 continues T107's scope because agent_b is unavailable (O70).

**B-code selection.** The B-code grid is complete:
- Epoch 3's lifecycle J1907 finished with both samples. Cleanup was confirmed at 12:13:05 UTC.
- Epoch 1's continuation was verified by J1913 at 600 of 600 positions and committed in `be8e72fa`.
- Epoch 2 had already been committed.

The existing selector ran under J1928 from the committed inputs (`4666fe1d`).
The registered gate requires a complete grid and at most 2 invalid first answers out of 300. Epochs 1, 2 and 3 have 5 (including one request error), 3 and 3, so all three fail. Their code-exact means are 0.773, 0.827 and 0.827, but these validation scores do not qualify a model.

The registered outcome is `fallback_required`, committed in `13f4f177`. No B-code held-out run follows, and the LR0.1 fallback is not run (time-box/scope). The Q173 baseline-timing dependency therefore no longer applies to any admitted candidate. J1926, an earlier attempt, failed before publication for the reason below, and its failure is preserved in the job log.
[Selection](recovery/bs1-r1/selection/b-code.json),
[publication](recovery/bs1-r1/selection/b-code-publication.json),
[inputs](t107/b-code-selection-inputs.json).

**O67 startup grace.** O67 authorizes one operational source change: an 1,800-second startup grace for the round3 role. The first implementation, `fbf23198`, edited `labs/round3/measurement_host.py`.

That broke proof. Every committed T107 continuation registration pins that file's SHA-256, so J1926 failed with "T107 continuation no longer reconstructs" for B-code epoch 1. A-code epoch 3 failed the same check in an offline run, so A-code preparation J1925 was cancelled before it could fail the same way.

The fix is commit `7cf5309c`:
- It restores `measurement_host.py` byte-for-byte to the pinned hash `fcd757fb…`.
- The grace moves to a new module, [`labs/round3/o67_grace.py`](../../labs/round3/o67_grace.py).
- The module wraps `startup_grace` in-process. It returns 1,800 s only for role `round3`, owner T107 and exactly 1,800, and otherwise defers to the unchanged original.
- A process that skips the wrapper fails closed: the 1,800-second specification is rejected.
- One focused test file was added; the targeted suites passed (201 tests).
- Proof, sealing, selection, lifetime, scoring and gates are unchanged.

Rejected alternatives:
- Editing `measurement_host.py`: it breaks every T107 proof.
- Relaxing the pinned-hash check: it changes proof, which O67 forbids.
- Preparing from a pre-amendment worktree: the owner must rebuild at HEAD with the new grace.

**A-code.** J1927 prepared the new tuned specification `a-code-selected-o67` offline. It finished at 15:51 UTC, with a measured preparation call of 1,095.66 s, no cloud mutation and no model request. The specification (SHA-256 `cd5198d5…`, grace 1,800 s) was committed in `875a51f2`. Its receipt records the wrapper source SHA-256 `966c3bee…`; `o67_grace.py` has not changed since `7cf5309c`. The Q177 specification `a-code-selected-t107` is retained unchanged.

The first guard and owner jobs, J1930 and J1931, failed before any cloud call. Their job shell lacks `Get-FileHash`. They were re-queued as guard J1932 and owner J1933 with the literal specification hash. Every later O67 job prints the wrapper and `measurement_host.py` hashes in its log.

The full `labs/round3` suite is queued as a job after the owner's startup (F1038). An earlier local run stopped at 53% (about 720 tests, 0 failures) to avoid contention with the owner's timed load, so it is not yet a full pass.

The agent_b inventory [`final-resource-inventory-20261216.json`](t107/final-resource-inventory-20261216.json) is the T107 inventory at 12:31 UTC, taken before T109's hosts existed. A fresh read-only inventory follows the A-code cleanup.

The guard, owner, untuned Managed Compute base host, evaluation plan, freeze, captures, cleanup and paired report all remain pending. None is claimed here. Paid steps follow the O69 SPEND line (USD 10.23 maximum estimate, under the USD 30 cap).
[Spend](../SPEND.md).

### T109 addendum (16 December 17:30 UTC)

**First tuned host failed before any held-out call.** Guard J1932 reached guarding at 16:26 UTC. Owner J1933 sent the PUT at 16:47:51, and the host was ready at about 16:49. At about 16:57 the owner failed with `ProcessLockBusy`. Its cleanup deleted the host, which was confirmed absent at 16:57:46. The guard J1932 closed. No held-out file was opened and no held-out call ran. The settled SPEND estimate is USD 0.049985. Receipts: [owner receipt](t107/o67-owner-J1933-receipt.json), [public state](measurement-hosts/a-code-selected-o67/state.json), [guard state](measurement-hosts/a-code-selected-o67/guard-state.json), commit `4c59bc63`.

Cause: the owner's poll loop updates its state under the non-blocking "state" lock. The guard takes the same lock to read and hash the 1.1 MB state file (4,409 artifact entries). The full test suite was running at the same time and loading the CPU, so the guard held the lock long enough for the owner's attempt to fail.

**Fix `3d1c1dbd`.** `measurement_host.py` stays byte-identical (pinned `fcd757fb…`). In [`o67_grace.py`](../../labs/round3/o67_grace.py), the wrapper now also patches `process_lock`: only the "state" lock waits, for up to 30 s (retrying every 0.25 s). Every other lock stays non-blocking. One focused test was added, and 53 targeted tests pass. The new wrapper SHA-256 is `35d24943…`.

Rejected alternatives:
- Editing `measurement_host.py`: it breaks every T107 proof.
- Re-running unchanged: the same race can recur whenever the guard is slow.
- Making every lock blocking: the other locks guard admission and must fail fast.

**Full suite (F1038).** J1936 ran the full `labs/round3` suite at `4cd542c3` (wrapper `966c3bee…`): 1,353 passed, exit 0. A re-run at the fix commit is queued and gates the retry: the retry guard does not start unless that run ends with exit 0.

**Retry.** Closed operation names cannot be reused, so a new operation, `a-code-selected-o67r2`, is queued. It uses the same epoch-2 selection, workload and 1,800 s grace, with owner T107, DeveloperTier, capacity 1,000 and lifetime 14,400 s. The chain runs as O59 jobs: the suite re-run, the offline preparation and commit of the specification, the guard, and the owner. A single pipeline job then waits for the tuned host to be ready and runs recipe sections 3–6: base Managed Compute prepare, guard and owner; plan build, commit and freeze; the four captures; stop markers for both hosts; and the offline paired report. The pipeline script is `outputs/T109/jobs/pipeline_o67r2.py` (local and git-ignored); each step's receipt is committed as it happens. None of these steps has a result yet.

### T109 addendum, 16 December 18:50 UTC

**Full suite at the fix commit (F1038).** J1944 ran the full `labs/round3` suite at `3d1c1dbd` (wrapper `35d24943…`): 1,354 passed in 1,228 s, exit 0 (log `.agents/coord/jobs/J1944/output.log`). No file under `labs/round3`, `labs/lab00/managed_base.py` or `fsi_ft` has changed since.

**Retry o67r2 outcome.** The spec was prepared offline and committed (J1949), the guard (J1946) and owner (J1947) brought `a-code-selected-o67r2` to ready at 18:12 UTC, and the pipeline (J1948) prepared the base `fsi-lab03-a-code-base-107a`. ARM then refused the base create: `HTTP 400 InvalidResourceProperties: DeploymentTemplate must use the '/labels/latest' format ... Versioned references (e.g., '/versions/4') are not supported` (J1952). Nothing was created, so its cost is USD 0. The pipeline stopped both hosts; the tuned host was deleted after about 0.08 hours with no held-out call ([state receipt](measurement-hosts/a-code-selected-o67r2/state.json), [base terminal receipt](managed/fsi-lab03-a-code-base-107a/terminal.json)). This is a live service change: the same versioned-template request was accepted on earlier days.

**Fix.** A new base workload, [`fsi-lab03-a-code-base-109a`](managed/fsi-lab03-a-code-base-109a/workload.json), differs only in its name and in using the `labels/latest` template reference. The model stays pinned at `openai--gpt-oss-20b` version 10 with `NoAutoUpgrade`, and the existing receipt checks already record the served template version that ARM resolves. The weights compared are therefore unchanged; only the serving-template revision may differ from earlier rounds, and it is recorded.

Rejected alternatives:
- Pinning another `versions/N`: ARM now refuses every versioned reference.
- Changing the base to serverless: the untuned gpt-oss-20b cannot be deployed serverless in this subscription (O3).

**Retry o67r3.** Same epoch-2 selection, workload, 1,800 s grace and pipeline as o67r2, with operation `a-code-selected-o67r3`, base `fsi-lab03-a-code-base-109a` and plan `t109-a-code-o67r3`. Queued as O59 jobs (prepare, guard, owner, pipeline); progress is in `outputs/T109/pipeline-o67r3.log`.

### T109 addendum, 16 December 22:50 UTC

**Retry o67r3 outcome.** The spec was prepared offline and committed (J1955, `1b20b111`). The guard J1956 reached guarding, then at 19:25:56 UTC stopped with `no_owner_started` and reason `project_disabled` ([guard state](measurement-hosts/a-code-selected-o67r3/guard-state.json)). The BuildCoordinator stop switch was enabled before and after, so one stop-switch check failed transiently; the guard treats any failure of that check as "disabled". The owner J1957 then found a stale guard and raised `ValueError` before writing an intent, so no host was created, no held-out file was opened and the cost is USD 0. The pipeline J1958 never saw a ready host and failed. The base `fsi-lab03-a-code-base-109a` was never prepared.

**Fix `4670566c`.** `measurement_host.py` stays byte-identical. The O67 wrapper now retries a failed stop-switch check every 5 s for up to 45 s and then re-raises the last failure, so a real disable still stops the guard inside its 120 s heartbeat budget. One focused test was added; 54 targeted tests pass. The lead recorded both wrapper amendments (state lock `3d1c1dbd`, stop switch `4670566c`) as one O67 amendment in the decision log, with undo `git revert`.

Rejected alternatives:
- Re-running unchanged: the same transient failure can recur.
- Ignoring stop-switch failures: a real disable must still stop the guard.

**Retry o67r4.** Same epoch-2 selection, workload, grace, base workload `fsi-lab03-a-code-base-109a` and pipeline, with operation `a-code-selected-o67r4` and plan `t109-a-code-o67r4`. The pipeline now also stops as soon as the tuned guard closes. Queued as O59 jobs; progress is in `outputs/T109/pipeline-o67r4.log`. No result yet.

### T109 addendum, 17 December 00:50 UTC

**Retry o67r4 outcome.** The spec was prepared and committed (J1965, `5c5d8cf0`). Guard J1966 and owner J1967 brought `a-code-selected-o67r4` to ready at 23:27 UTC. The pipeline J1968 prepared the base `fsi-lab03-a-code-base-109a` (`f07afb0b`), and its owner J1970 created it with the `labels/latest` template. ARM reported it `Succeeded` at about 23:33 UTC. At 23:47 UTC the owner's receipt check raised `ValueError: Managed live metadata needs a ready versioned template with NoAutoUpgrade`: ARM echoes `labels/latest` back instead of a resolved `versions/N`, and the live-metadata check still required a version. The owner deleted the base (absent at 23:48:01), the pipeline stopped the tuned host (deleted, about 0.37 hours), and no plan, held-out file or held-out call ran. Receipts: [base terminal receipt](managed/fsi-lab03-a-code-base-109a/terminal.json), [tuned state](measurement-hosts/a-code-selected-o67r4/state.json), commit `802f7308`. The tuned owner's own exit was `ProcessLockBusy` after the stop; its host cleanup is confirmed in the state receipt.

**Fix `802f7308`.** [`managed_transport.validate_receipt`](../../labs/round3/managed_transport.py) now accepts the live template when it equals the exact requested reference, as `managed_base.verify_owned` already did, or a resolved `versions/N`. A different label still fails. The applied numeric template version stays recorded as UNVERIFIED (`template_version_status`). One focused test was added; 75 targeted tests pass. Proof, sealing, selection and scoring are unchanged.

Rejected alternatives:
- Requesting `versions/N`: ARM refuses it (J1952).
- Accepting any template label: it would admit a host on a template that was not requested.

**Retry o67r5.** Same epoch-2 selection, workload, grace and pipeline, with operation `a-code-selected-o67r5`, base workload [`fsi-lab03-a-code-base-109b`](managed/fsi-lab03-a-code-base-109b/workload.json) (differs from 109a only in name) and plan `t109-a-code-o67r5`. A full `labs/round3` suite run at the fix commit gates the guard. Queued as O59 jobs; progress is in `outputs/T109/pipeline-o67r5.log`. No result yet.

### T109 addendum, 17 December 02:40 UTC

**Retry o67r5 outcome.** The full `labs/round3` suite passed at the fix commit (J1976, EXIT=0). The tuned host `a-code-selected-o67r5` reached ready at 01:11 UTC and the base `fsi-lab03-a-code-base-109b` at 01:36 UTC. The plan `t109-a-code-o67r5` was published and committed (`f61e91d5`) and frozen at 01:50 UTC. Both sealed-v3 captures, base and tuned, then failed with `ValueError` before any held-out request was sent: no `records.json`, response or dispatch intent exists for either cell. The capture CLI prints only the error type, by design, so the exact check that failed is not known. Offline replays at 02:20 UTC passed every static gate (plan admission for both roles, 19 source and registration bindings, 4,407 frozen candidate fingerprints, none changed during the capture window) and the base serial-window preflight (100 requests need 979 s of the 4,168 s left at 01:57 UTC). The failed check is therefore one of the live owner, guard or ARM identity checks. The pipeline then stopped both hosts: the tuned host was deleted after 0.80 hours (settled estimate USD 0.24) and the base host was deleted at 01:58 UTC. The base owner's own exit (J1978, guard absent) followed the stop. The offline report has no paired cell. Receipts: [report](heldout/t109-a-code-o67r5/report.json), [tuned state](measurement-hosts/a-code-selected-o67r5/state.json), [base terminal receipt](managed/fsi-lab03-a-code-base-109b/terminal.json), commit `04d707b5`.

**Retry o67r6.** Same epoch-2 selection, workloads, grace and gates, with operation `a-code-selected-o67r6`, base [`fsi-lab03-a-code-base-109c`](managed/fsi-lab03-a-code-base-109c/workload.json) (differs from 109b only in name) and plan `t109-a-code-o67r6`. `labs/` is unchanged since the passing suite, so the guard stays gated on that suite log. Each capture now goes through a pipeline wrapper that makes the same capture call, logs the repo-authored error message and frame locations to a git-ignored file, and retries a failure up to four times, 60 s apart, only while no `records.json` exists (no request sent). A failure after the first request is never retried, and the capture code never replays an unresolved dispatch. Proof, sealing, selection and scoring are unchanged. Queued as O59 jobs; progress is in `outputs/T109/pipeline-o67r6.log`.

Rejected alternatives:
- Re-running unchanged: the same unknown check would fail again with no message.
- Changing the capture CLI to echo messages: it deliberately avoids echoing service strings into public job logs; the wrapper logs only `ValueError` messages, which the repository writes, to a git-ignored path.

### T109 addendum, 17 December 05:55 UTC

**Retry o67r6 outcome.** Both hosts reached ready, and the plan `t109-a-code-o67r6` was published (`b659a702`) and frozen. Every sealed-v3 capture attempt, base and tuned, failed before any held-out request was sent; no held-out answer exists. The pipeline stopped both hosts and both are deleted (tuned host 1.45 hours, settled estimate USD 0.44; base `fsi-lab03-a-code-base-109c` deleted at 04:41 UTC). Receipts: [report](heldout/t109-a-code-o67r6/report.json), [tuned state](measurement-hosts/a-code-selected-o67r6/state.json), [base terminal receipt](managed/fsi-lab03-a-code-base-109c/terminal.json), commit `6ed9669f`.

**Cause, now known.** The wrapper's log shows the first attempts failed in the held-out loader, not in a live owner, guard or ARM check. The 02:40 UTC addendum's conclusion was wrong: the offline replay then never reached the loader, which runs after the live checks. Later retries failed on owner liveness only because the hosts' windows had run out. The loader found two deterministic gaps between the frozen sealed-v3.3 files (T81, frozen 12 December) and the round-3 contract:
1. The sealed-v3 metadata has no `pack` or `split` fields. Every other metadata file has them.
2. The sealed system prompts end with a newline, and the MCC prompt still carries the line `5561: Motorcycle Shops, Dealers`. The Q71 correction (T82 `f59badc5`, 13 December) changed that line to `5561: Camper, Recreational and Utility Trailer Dealers` in the frozen prompt file. Round-3 training and validation, and so the epoch-2 selection, use the corrected line (720 of 720 MCC training prompts, 90 of 90 validation prompts).

**Fix** (`6ed9669f`, `e990c5a5`, lead decision in the decision log). The loader accepts absent `pack`/`split` (the hash-bound path already binds both) but rejects a present, different value. It accepts a sealed prompt that equals the frozen prompt after removing the trailing newline and applying only the registered Q71 line, and then sends the frozen corrected prompt to both the base and the tuned model. Any other prompt difference still fails. Gold labels are unchanged. Two new parametrized tests (four cases); `labs/round3/tests/test_heldout.py` passes 36 of 36. An offline replay of the full loader on the real files (only the plan-source binding stubbed, because `heldout.py` changed) loads sealed-v3 100 of 100 and frozen-round1-test 300 of 300. No sealed-v3 score was seen, so nothing was selected or tuned on it (O8, O14).

Rejected alternatives:
- Sending the stale sealed prompt to both models: it tests the tuned model on a prompt line it was not trained or selected on, and needs a general relaxation of the prompt gate.
- Reissuing sealed-v3 with corrected bytes: a larger change to frozen evidence after selection.

**Retry o67r7.** Same epoch-2 selection, workloads, grace and gates, with operation `a-code-selected-o67r7`, base [`fsi-lab03-a-code-base-109d`](managed/fsi-lab03-a-code-base-109d/workload.json) (differs from 109c only in name) and plan `t109-a-code-o67r7`. A new full `labs/round3` suite run at `e990c5a5` (J2005) gates the guard. The wrapper now retries a pre-dispatch failure once, not four times. Queued as O59 jobs J2005 to J2010; progress is in `outputs/T109/pipeline-o67r7.log`. No result yet.

A-extract's complete grid passed fresh reconstruction and the formal
selector under J1897. All three epochs fail the unchanged gate: 10, 16 and
15 invalid first answers, against a maximum of 2 out of 300. The registered
outcome is `fallback_required`, committed in `cfed2e74` before any held-out
call. The LR0.1 fallback is not run (T107 time-box/scope); no substitute model
is admitted. J1897 finished successfully in 2,450 seconds. Its earlier failed
attempt J1885 remains preserved.
[Formal disposition](recovery/bs1-r1/selection/a-extract.json),
[fresh replay and job receipts](t107/selection-J1897/preservation.json).

B-extract epoch 2 stopped with 384 new responses and 159 unchanged prior
responses, covering 543 of 600 positions. There are 57 never-requested
positions and no unresolved intents. Capture J1894 failed with
`TimeoutExpired`; owner J1889 failed with `ProcessLockBusy`, and guard J1888
failed with `TimeoutExpired`. The underlying cause is unverified. Existing
cleanup J1899 then confirmed deletion at 09:31:17 UTC, before the fixed
14:00:14 deadline. This cleanup does not turn the capture or guard into a
success. No repeat capture is admitted. Epoch 1 remains unadmitted because
it cannot complete this grid alone. Partial validation supplies no quality
score or selected model.
[Preserved partial capture](t107/b-extract-e2-interruption-20261216/partial-audit.json),
[separate cleanup reconciliation](t107/b-extract-e2-interruption-20261216/closeout.json).

A-code's fresh formal selector J1900 completed at 09:40:37 UTC, exit 0,
after 578 seconds. It selected epoch 2 from the complete three-epoch grid.
Epochs 1, 2 and 3 have 4, 1 and 10 invalid first answers respectively;
only epoch 2 passes the registered maximum of 2. The exact selection and
publication were committed in `d51e3818` before any held-out call. The
selection records `heldout_eligible: true`; this is eligibility for evaluation,
not evidence of held-out improvement.
[Formal selection](recovery/bs1-r1/selection/a-code.json),
[exact publication reference](recovery/bs1-r1/selection/a-code-publication.json),
[fresh replay and job receipts](t107/selection-J1900/preservation.json).

Q177 offline preparation J1902 completed successfully at 10:04:08 UTC,
after 1,043 job seconds. The measured preparation call took 1,038.872
seconds. Its exact specification and timing/log receipts are committed in
`9741eb5f`, after the selection commit. Preparation duration is separate
from the subsequent timed `load_spec` measurement reported below.
[Exact preparation evidence](t107/q177-prepare-J1902/preservation.json),
[committed specification](measurement-hosts/a-code-selected-t107/spec.json).

The subsequent single timed load J1904 completed at 10:48:51 UTC, exit 0,
after 775 job seconds. `load_spec` reproduced the specification and took
771.401 seconds, exceeding the 300-second startup window. Q177 therefore
leaves the tuned A-code host unadmitted. No cloud hosting failure or
held-out quality result is implied. No guard, owner or held-out capture
was launched. Q179 permits no repeated timing run or implementation,
source, grace or proof change.
[Exact timed-load evidence](t107/q177-load-J1904/preservation.json),
[review-scope decision](t107/Q179-decision.json).
After Q177 settled A-code without a host, Q178's B-code complete-grid
admission checks passed. J1905 observed 0 of 1,000 shared regional units
used at 10:52:16 UTC, with 400 required. The job inventory had zero running
jobs against a six-slot limit, with four required. Admission evidence was
committed in `8dee8897`. Epoch 3's full lifecycle J1907 started at
10:58:05 UTC. Epoch 1 uses guard J1906 and owner J1908; its bind J1909
completed at 11:15:23 UTC. Both hosts use DeveloperTier, capacity 200.
[Admission evidence](t107/b-code-grid-admission-q178.json),
[fresh quota receipt](t107/developer-usage-q178.json),
[priority decision](t107/Q178-decision.json).

Epoch 1's host intent was committed in `da08c440` before binding. Its
382-position segment (82 sample-zero and 300 sample-one positions) was
committed in `b283bfd7`, before capture J1910 started at 11:20:23 UTC.
The segment excludes all 218 retained positions. At this checkpoint both
captures are active; no complete B-code grid or selection is claimed.
Epoch 3 must finish both 300-case samples and cleanup even if its candidate
file appears earlier. Epoch 1 needs complete capture, cleanup and existing
verification before selection. No partial grid is eligible.
[Binding audit](t107/b-code-e1-binding-20261216.json),
execution plan (internal build note omitted).

The fixed deletion deadlines are 14:59:00.510935 UTC for epoch 3 and
16:06:57.458455 UTC for epoch 1. Resource and spend rows remain open.
Completing validation alone will not resolve B-code's Q173 baseline
dependency, described below. No held-out host or request is admitted.
[Observed job snapshot](t107/b-code-capture-starts-20261216.json),
[resources](../RESOURCES.md), [spend estimates](../SPEND.md).

### Earlier progress through 16 December 08:20 UTC

The dated history below precedes the current dispositions above.

The first new validation capture, A-code epoch 3, stopped after 175 saved
sample-zero answers. Sample one did not start, leaving 425 positions
missing. The exact capture failure cause remains unverified. Its
DeveloperTier deployment was confirmed absent at 16 December 03:05:52 UTC.
Partial responses do not qualify a candidate or establish a paired result.
[Cleanup receipt](recovery/bs1-r1/hosting/a-code-e3-lr03-bs1-r1/state.json),
[execution checkpoint](t107/execution-checkpoint-20261216T0335.json).

Q168 authorizes exactly one missing-only continuation for A-code epoch 3.
All 175 saved answers and their request intents are archived unchanged;
at registration there were no unresolved intents and 425 never-requested positions.
The fresh T107 DeveloperTier host must be admitted by 16 December 13:00 UTC
and fit a 250-minute lifecycle including cleanup, leaving 50 minutes for
scoring. Its specification is committed at capacity 1,000. The earlier
quota check observed only 600 units free. Both B validation hosts and
A-extract have since closed. The fresh GET at 06:59:18 UTC confirms all
1,000 GlobalStandard Count units free. That GET used `.env.round3-secondary`
in `eastus2`, the A-code settings and regional pool. Both account settings
share that pool. A-code guard J1881 and owner J1882 hosted
`fsi-r3-measure-a-code-e3-t107` on DeveloperTier at capacity 1,000.
It became ready at 07:16:42 UTC with a fixed delete-by of 11:25:42 UTC.
The live identity check passed. The missing-only segment was committed in
`682dd5ca` before capture J1884 began at 07:26:02 UTC. Its 425 positions
are disjoint from the 175 retained answers. A freed job slot allowed the
offline A-extract selector J1885 to start alongside it at 07:26:03 UTC.
J1884 completed all 425 new responses at 07:45:43 UTC. The owner confirmed
deployment absence at 07:46:22 UTC, and both owner and guard exited
successfully. J1886 verified the complete 600-position candidate in 60
seconds. Epoch 3 has 10 invalid first answers, including 9 empty outputs,
so it fails the registered gate. Epochs 1 and 2 have 4 and 1 invalid first
answers respectively. The complete grid still requires formal selection.
[Verified candidate](recovery/bs1-r1/validation/a-code-e3-lr03-bs1-r1/continuations/a-code-e3-t107/candidate.json),
[complete selector inputs](t107/a-code-selection-inputs.json),
[cleanup receipt](measurement-hosts/a-code-e3-t107/state.json).
[Committed segment](recovery/bs1-r1/validation/a-code-e3-lr03-bs1-r1/continuations/a-code-e3-t107/segment-plan.json).
The completed continuation preserved the original failed attempt and its
175 responses without redispatching them.
[Decision](t107/Q168-decision.json),
[archive receipt](t107/a-code-e3-partial-archive.json),
[specification](measurement-hosts/a-code-e3-t107/spec.json),
[owned hosting intent](measurement-hosts/a-code-e3-t107/intent.json),
[quota check and hold](t107/q168-developer-usage.json),
[failure investigation](t107/J1834-cause-investigation.json),
[fixed admission order](t107/admission-order-20261216.json).

The remaining order is A-extract, A-code, B-extract, then B-code.
Confirmed early A-code cleanup allowed the whole remaining B-extract grid
to fit its unchanged bounds. Epoch 2 became ready at 08:01:10 UTC. Bind
J1891 produced 441 new positions, disjoint from 159 preserved answers.
The exact segment was committed in `cd0c6aa9` before capture J1894 started
at 08:10 UTC. Owner J1889 and guard J1888 keep the fixed 14:00:14 UTC
delete-by. Capture and cleanup remain in progress. B-extract epoch 1 and
the remaining B-code candidates have not been admitted. No partial grid
can produce a selected epoch.
[Binding and identity audit](t107/b-extract-e2-binding-20261216.json),
[whole-grid timing check](t107/b-extract-grid-admission-20261216.json),
schedule and cutoff rules (internal build note omitted).

A-extract epoch 2 now has its first score from 600 previously saved
validation responses. This is not equality with a prior score, a ranking,
an epoch selection or a held-out measurement. Earlier result-output
encoding and source-byte failures remain recorded. Corrected replay
reproduced A-code epochs 1 and 2 byte-for-byte from 600 saved records each.
A-extract epoch 1 exceeded the existing 1,200-second offline worker limit.
That failure is preserved. J1860 subsequently reproduced all 600 records
byte-for-byte through the existing API with a 2,400-second offline limit.
It completed successfully in 1,317 seconds without a model request or a
change to any hosting bound or candidate answer.
[Earlier execution checkpoint](t107/execution-checkpoint-20261216T0335.json),
[preserved earlier replay outcomes](t107/historical-replay-J1851/preservation.json),
[A-extract replay verification](t107/historical-replay-J1860/preservation.json).

All four unused registration/specification pairs are preserved. The
registrations were reissued with exactly two source hashes and their
derived canonical hash changed. All four specifications are now reissued
and committed, with exactly seven derived pin fields changed in each.
The subsequent verification passed all eight committed load checks and
45 tests under J1864. Its receipt is committed before the first guard.
[Verification receipt](t107/reissue-verification-q170.json),
[exact test evidence](t107/q170-verification/preservation.json).
B-code epoch 2 and B-extract epoch 3 validation captures have completed.
Their hosts were confirmed absent at 05:22:40 and 05:25:13 UTC respectively.
Both samples contain 300 saved responses per candidate. B-code epoch 2 has
3 invalid first answers; B-extract epoch 3 has 22. Both therefore fail the
registered maximum of 2 invalid first answers. All outputs remain in the
denominator, including the 8 empty first answers for B-extract.
These are validation captures only; neither complete pack grid nor paired
held-out measurement is established.
[Independent capture audit](t107/completed-b-captures-audit-20261216.json),
[B-code cleanup](recovery/bs1-r1/hosting/b-code-e2-lr03-bs1-r1/state.json),
[B-extract cleanup](recovery/bs1-r1/hosting/b-extract-e3-lr03-bs1-r1/state.json).
All final acceptance criteria remain pending.
[Original pairs](t107/Q169-preserved-prospective-files.json),
[registration field diffs](t107/registration-reissue-q170.json),
[specification field diffs](t107/Q168-Q170-pre-admission-amendment.json),
[authority](t107/Q170-decision.json).

A-extract epoch 3 has now saved all 301 previously missing responses under
J1872. The existing guard confirmed deployment deletion at 06:36:00 UTC.
The owner job J1870 still records exit 1 with `ProcessLockBusy`; successful
guard cleanup does not change that failed job outcome. The exact contended
lock is unverified. All 301 response hashes and 642 registration-bound
artifacts match. J1879 completed existing candidate verification in 213
seconds. Its 300 first answers include 15 invalid outputs, so epoch 3 fails
the unchanged maximum of 2. Epochs 1 and 2 had 10 and 16 invalid first answers under the registered
gate. Epoch 2 includes 14 request errors and 2 invalid outputs.
The registered selector J1885 failed before publication after both
historical reconstruction workers returned. Its Git provenance check tried
to find 1,046 later archived request/response files in the older snapshot's
commit. Independent checks found all 1,046 exact bytes in the committed
main archive. The narrow provenance correction is committed in `c210c500`.
The 57 existing selector tests passed, and all eight new archive tests now
pass after correcting Windows long-path setup in their temporary Git
repositories. Both failed fixture runs remain preserved. J1895 passed the
real saved-proof dependency check at 08:20:07 UTC: 5,872 files verified,
including all 1,046 later main archive files. This check did not perform
ranking or fresh replay. No formal selection or fallback
disposition is claimed. No capture is repeated.
[Repair and test history](t107/selector-q102-archive-repair/verification.json),
[preserved selector failure](t107/selection-J1885/preservation.json).
The fresh quota GET confirmed all
1,000 GlobalStandard Count units free.
[Capture and cleanup audit](t107/a-extract-e3-capture-cleanup-20261216.json),
[verified candidate](recovery/bs1-r1/validation/a-extract-e3-lr03-bs1-r1/continuations/a-extract-e3-t107/candidate.json),
[complete selector inputs](t107/a-extract-selection-inputs.json),
[fresh quota receipt](t107/q168-developer-usage-after-a-extract.json).

Every subsequent selection rebuild uses the existing 2,400-second offline
replay timeout. J1865 passed 57 focused tests; fresh process-local proof,
byte equality and the registered ranking rules remain required.
[Selector verification](t107/selector-offline-replay-window.json).
The 50-minute scoring reserve is a minimum, not a guarantee. A selection
committed after 18:00 UTC cannot authorize held-out access and is recorded
as not completed (time-boxed).
Runtime evidence and deadline rule (internal build note omitted).

## Model roles

| Role | T107 disposition at this checkpoint |
|---|---|
| Fresh untuned gpt-oss-20b on Managed Compute | Required; no capture. A-code's complete evaluation plan lacks an admitted tuned-host identity. B-code's Q173 baseline timing dependency is therefore unmet |
| Validation-selected round-3 model | A-code epoch 2 and its specification committed; timed load reproduced them but exceeded the startup window, leaving hosting unadmitted. Other pack dispositions are above |
| Available round-2 models | Secondary, after required comparisons; not run yet |
| Untrained round-2 A-code and B-extract | Unavailable; no surrogate |
| Historical round-1 results | Retain original set and schema labels; unpaired |
| Frontier comparator | Secondary; not run yet |
| gpt-oss-120b comparator | Secondary; not run yet |

Every secondary role unfinished at closure will remain in the final table
as `not run (T107 time-box/scope, lead decision Q167)`.
[Q167 scope decision](t107/Q167-decision.json).

The baseline inventory observed eight free Global A100 quota units and
resolved the exact A100 template to version 16. Catalog availability is
not a capacity reservation. The first model-metadata route returned
HTTP 400; that failure is preserved. The Azure ML registry lookup then
confirmed the exact gpt-oss-20b asset version 10. Deployment and inference
admission remain untested. No baseline measurement is implied.
[Read-only baseline inventory](t107/managed-inventory.json),
[exact model lookup](t107/managed-model-inventory.json).

The existing baseline path binds both splits to one host per pack: 400
serial calls within 7,200 seconds, including provisioning and cleanup.
An independent metadata check reproduced the inference timings from 1,200
historical validation calls on the same model version and accelerator
shape. The extraction-pack historical means exceed that forecast window.
The code-pack means fit the arithmetic, but current full dispatch latency
remains unverified: historical concurrency and request options differ, and
the current path adds a live identity check before each request. These
timings establish no baseline admission or held-out result. Estimates will
not be lowered to force a fit.
[Bounded-path decision](t107/Q171-decision.json),
[timing evidence](t107/managed-latency-prior.json),
[independent verification and retained failed attempt](t107/managed-latency-verification.json).

Q172 permits A-code's historical mean as the first provisional baseline
scenario, after a qualified selection is committed. B-code must then pass
its forecast using A-code's observed whole-dispatch timing. A-extract and
B-extract remain unadmitted under this bounded baseline path. Their paired
results remain incomplete. A-extract has its registered fallback disposition;
B-extract has an incomplete validation grid. No base host has been created and no held-out call
has run. [Q172 decision](t107/Q172-decision.json).

After Q177, the existing plan interface cannot run A-code's base alone:
both primary roles must have real ready deployment identities before the
plan is prepared and frozen. Those checks also apply to a base capture.
A separate Managed Compute workload supplies no exemption. Consequently,
the 400 successful A-code base calls required by Q173 cannot currently
provide B-code's baseline forecast. B-code validation remains permitted
under Q178; its paired measurement remains incomplete under this dependency.
No deployment identity, timing or held-out result is substituted.
[Plan validation](../../labs/round3/heldout.py),
[capture admission](../../labs/round3/heldout_capture.py),
[Q172 and Q173](t107/Q172-decision.json).

## Serving and interpretation

The untuned base uses Managed Compute and the tuned models use serverless
hosting. Weight and runtime identity are unverified, so the comparison
cannot isolate fine-tuning from serving differences. Historical validation
captures used GlobalStandard; T107 uses DeveloperTier where offered and
records each actual SKU in its capture identity. This serving deviation
also remains in selection evidence.
[Registration caveat](preregistration.json),
[live tuned-model catalog](t107/inventory.json),
[serving checks](../CHECKS.md#t107-round-3-serving-inventory-16-december-2026-utc).

Selection is due by 16 December 18:00 UTC and final review by
17 December 12:00 UTC. Unfinished work will be recorded as not completed
(time-boxed). The task is not complete until its resource rows are closed
and no T107 deployment is live. Plan (internal build note omitted).

## Sources

- [Round-3 registration](preregistration.json).
- T107 execution plan (internal build note omitted) and [Q167 decision](t107/Q167-decision.json).
- [T83 historical results](TIMEBOXED-RESULTS.md).
- [Held-out evaluator](../../labs/round3/heldout.py) and [capture/report code](../../labs/round3/heldout_capture.py).
- [Round-1 A-extract](../lab01/trackA/scorecard.md), [B-extract](../lab01/trackB/scorecard.md), [A-code](../lab02/trackA/scorecard.md), [B-code](../lab02/trackB/scorecard.md).
- [Round-2 results and attempt history](../round2/scorecard.md).
- [Managed Compute inventory](t107/managed-inventory.json) and [exact model lookup](t107/managed-model-inventory.json).
- [A-code formal selection](recovery/bs1-r1/selection/a-code.json), [publication](recovery/bs1-r1/selection/a-code-publication.json) and [J1900 receipts](t107/selection-J1900/preservation.json).
- [Q177 timing decision](t107/Q177-decision.json).
