# MAI-3 serving: the incumbent agent model

This page records how the MAI agent hill-climb serves its model. It is part of
the HC-6 evidence pack. Numbers come from the receipts in [`serving/`](serving/).

## The model the agent runs

MAI-Code-1.1-Flash offers fine-tuning SKUs only, so the untuned base cannot be
deployed for inference ([MAI-1](../../../docs/mai/mai-01-meet-the-mai-models.md), [T79 evidence](../../lab04/t79/README.md#calibration-results-calibration-split-only)).
The agent therefore runs on the T79 `main2` tuned model, deployed again under
this lane. We call it "the deployable MAI package nearest the base", never
"the base". The service measured it as no different from the base on the
frozen test split: 17 of 40 at Step 0 against 16 of 40 after training, 95%
interval -12.5 to +5.0 points ([T79 result](../../lab04/t79/README.md#result-on-the-frozen-test-split)).

| Item | Value |
|---|---|
| Deployment | `fsi-mai03-agent-92a`, Global Standard, tag `workshop=fsi-ft`, owner T92 |
| Model | `MAI-Code-1.1-Flash-2026-09-15.ft-c174e6c485c24513876ac8aa07a75220-fsi-lab04-t79-main2` |
| Calling rules | system prompt under role `developer`, `reasoning_effort` `low`, `max_completion_tokens` 16,000, `finish_reason` checked ([T79 serving parity](../../lab04/t79/README.md#serving-parity-post-hoc-checks-labelled-as-such)) |
| Tool | `run_tests` ([code](../../../labs/mai03/run_tests.py)): runs tests the agent writes from `SPEC.md` in the grader's bounded interpreter; the hidden tests are never run or shown |
| Turns | at most 6 model calls per episode; only the final answer is graded by [`repo_grader`](../../../labs/lab04/r2/repo_grader.py) 2.0.0 on the hidden tests |
| Code | [`labs/mai03/serving.py`](../../../labs/mai03/serving.py), [`labs/mai03/agent_loop.py`](../../../labs/mai03/agent_loop.py) |

The model is one setting (`MODEL` in `serving.py`). The MAI-Code-2-Flash
catalog check is in [mai-catalog.json](mai-catalog.json).

Every result is bound to its package: the model, the deployment name, the
runtime settings, the tool schema and the SHA-256 of the prompt, tool and
grader code (`agent_loop.py`, `run_tests.py`, `repo_grader.py`). Each cached
episode stores the package hash and the hash of its task row, and a cached
episode of another package or row is refused. A changed model, token cap, turn
cap or code therefore starts a fresh cache folder and a fresh summary file,
and never relabels old episodes. Before scoring, the run reads the live
deployment from Azure Resource Manager and refuses it unless it is this lane's
own instance of `MODEL` (same model, SKU, capacity, tag and creation time).

If a model call fails mid-episode, the episode keeps the turns, tool calls and
tokens it already spent, and counts the failing call's usage as unknown rather
than zero. An episode refused with a rate limit is rerun from the start, and
each earlier attempt is kept whole, so the summary's tokens, tool calls and
latency include every attempt.

A malformed `run_tests` call (arguments of the wrong type, or arguments the
tool cannot run) gets an error reply, as a tool server would send, and the
episode goes on to a graded answer. It stays in the failure rate. A failure of
the grader or the harness itself is reported as `grader_error` or
`harness_error`, is never scored, and makes the run exit with an error, so a
defect never shrinks the failure rate's denominator unnoticed.

Each run writes every episode in full beside its summary
(`<summary>.episodes.jsonl.gz`): the exact graded answer, each turn's reply,
tool calls and tool results, and the usage. The summary records the file's
SHA-256 and each answer's SHA-256, and
`python labs/mai03/serving.py replay --summary <summary.json>` regrades every
answer from that file alone. It refuses to run when the grader's source differs
from the one recorded in the summary's package, and it counts a graded episode
without its answer, or whose row is not in the split, as a mismatch. A
candidate's summary (R1) was scored with the candidate's instructions in each
row, so replay uses them too: it finds them in the retained candidate beside
the summary (`candidates/*/instructions.md`) by the package's
`instructions_sha256`, or takes `--instructions <file>`, and refuses
instructions with another SHA-256 or instructions for an incumbent's summary.
The R1 summary replays this way: 120 episodes regraded, zero mismatches.

## Rate limits found live

The deployment's own rate limits, read from Azure Resource Manager
(`properties.rateLimits`), scale with capacity:

| Capacity | Requests per minute | Tokens per minute | Result |
|---|---|---|---|
| 10 | 10 | 10,000 | The first smoke call was refused with HTTP 429 after 3 SDK retries (238 s). One agent turn sends a prompt of about 6,000 tokens with a 16,000-token completion cap |
| 100 | 100 | 100,000 | Smoke test passed (below) |

T79 scored single-turn answers at capacity 10. Agent episodes resend the
growing conversation on every turn, so this lane deploys at capacity 100.
Hosting is billed per hour, not per capacity unit, in the T79 serving lines of
[SPEND.md](../../SPEND.md) (UNVERIFIED for capacities above 10).

## Lifecycles

| # | Capacity | Created (UTC) | Deleted (UTC) | Receipts |
|---|---|---|---|---|
| 1 | 10 | 15 Dec 04:51 | 15 Dec 05:00 | [released-2026-12-15T045124/](serving/released-2026-12-15T045124/) |
| 2 | 100 | 15 Dec 05:01 | 15 Dec 05:48, after calibration | [released-2026-12-15T050131/](serving/released-2026-12-15T050131/) |
| none | 100 | not created: at 16:33 the pre-create lookup timed out in the Azure CLI before any create was sent; `release` then found it absent | 15 Dec 16:35, `already_absent` | [released-2026-12-15T163239/](serving/released-2026-12-15T163239/) |
| 3 | 100 | 15 Dec 16:36, for the [D1 Agent Optimizer probe](optimizer-probe.md) | 15 Dec about 16:56 (ARM NotFound at 17:02; the first `release` timed out in the Azure CLI after its DELETE was sent) | [released-2026-12-15T163535/](serving/released-2026-12-15T163535/) |
| 4 | 100 | 16 Dec 01:31, for R0 and the formal G1 on development, after the owner deleted every earlier deployment | 16 Dec 02:57, released by the R0 run itself (`--release`) | [released-2026-12-16T013104/](serving/released-2026-12-16T013104/) |
| 5 | 100 | 16 Dec 04:11, for R1: the Agent Optimizer job and the rescoring of its candidates on development | delete-by 16 Dec 12:10 | [intent](serving/deployment-intent.json), [create](serving/deployment-create.json) |

Each lifecycle writes its intent before any request and deletes only the
deployment it created, as in T79's `finish_r2.py`. Every model call, with its
retries, waits and sign-in, ends by the delete-by time:

- A run, and each attempt of a call, starts only while the time is more than
  14 minutes (one attempt's 4-minute sign-in and 10-minute request timeouts)
  before the delete-by time, and while the build's stop switch still enables
  this repository.
- The client's own retries are off. The run retries a refused or failed
  attempt itself, after the server's `Retry-After` or a short backoff, only
  when the wait still ends before that point.
- Sign-in can take minutes, so each request is checked again as it leaves,
  after sign-in. It is sent only while its 10-minute timeout still ends before
  the delete-by time and the stop switch still enables this repository.
- An attempt still running at the delete-by time is abandoned and its usage
  counted as unknown. If its sign-in completes later, its request is not sent.
- A stop after an attempt was already sent (for example, the stop switch turns
  off during a retry wait) keeps the episode, with that call's usage counted as
  unknown.

A stopped episode is kept and can be rerun in a later lifecycle. With
`--release`, `smoke` and `calibrate` release the deployment whatever their
outcome.

If the runner itself is killed, the `t92-serving-sweep` monitor (M8, every 10
minutes) runs `python labs/mai03/serving.py sweep`. With nothing pending it
writes nothing and signs in to nothing. It releases a pending deployment at its
delete-by time. It releases earlier only when the scoring worker that promised
a release (`--release`) is gone and no T92 serving job runs. The worker
records its process ID and start time in the git-ignored
`outputs/t92-worker.json`. Monitors run only while the build's stop switch
enables this repository. If it is off while a deployment is live, release it
by hand: `python labs/mai03/serving.py release`. The monitor is removed when
T92 closes.

## Smoke test (validation task 1, one episode)

| Measure | Value |
|---|---|
| Tool calls | 5 `run_tests` calls, then a final answer with `finish_reason` `stop` on turn 6 |
| Grade | `incorrect` (reward 0): 50 of 53 hidden tests pass; the reward needs all of them |
| Tokens | 78,082 prompt, 31,690 completion |
| Time | 139 s |

Tool calling works on a fine-tuned MAI-Code-1.1-Flash deployment through Chat
Completions with `tools`. [Receipt](serving/released-2026-12-15T050131/smoke.json).

## Calibration (descriptive, validation only)

Twenty validation tasks, three rollouts each, with the settings above. It
previews the failure rate and confirms the runtime settings. It is not a gate
record and never admits training: the formal G1 is the R0 record on the
development split, as the [hill-climb engine](../../../docs/HILLCLIMB_API.md)
requires.

| Measure | Value |
|---|---|
| Episodes | 60 (20 tasks, 3 rollouts), no request errors |
| Failure rate (reward below 0.5) | 0.45 (27 of 60), inside the 25 to 50 percent band G1 asks for |
| Outcomes | 33 passed, 15 incorrect, 11 no files, 1 unsupported syntax |
| Finish | 49 `stop`, 10 reached the 6-turn limit, 1 `length` |
| Tool use | 205 `run_tests` calls, in 59 of 60 episodes; mean 4.25 turns |
| Tokens | 2,739,029 prompt, 1,795,677 completion |
| Time | 95th percentile episode 184 s |
| Descriptive G1 checks | all pass: mean reward 0.549, 95% case-bootstrap interval 0.399 to 0.716 |

[calibration.json](calibration.json). This run predates the package binding
above, so its file has no package hash. One package produced every episode in
its cache: the prompt, tool and grader code last changed at 04:47 UTC (commit
753c0fc), the first cached episode is from 05:06 UTC, and the model and
settings never changed. The second calibration pass in the same job found no
episode to rerun, so it made no model calls and wrote the same numbers. Later
runs write one summary per package under `calibration/`.

This calibration cannot be replayed. It ran before answers were retained: its
cached episodes and logs hold grades, counts and usage only, and the answers
themselves cannot be recovered from the service. Treat its 0.45 failure rate as
a preview only. Every later run keeps its answers and can be replayed, as
described above, and the formal G1 record on the development split will be one
of those runs.

## R0 and G1 (development, 3 rollouts)

The incumbent agent on the 40 development tasks (T79's frozen test), three
rollouts each, with the same model, settings, tool and grader as the
calibration. Lead job J1819 ran it from 01:45 to 02:57 UTC on lifecycle 4 and
released the deployment itself. [`baseline.py`](../../../labs/mai03/baseline.py)
recorded it once with `evaluate_baseline` and `rft: true`, so the one ledger
row is both the R0 baseline and the formal RFT G1 receipt
([ledger](ledger/ledger.md)).

| Measure | Value |
|---|---|
| Episodes | 120 (40 tasks, 3 rollouts), no request errors, no lifecycle stops, no harness defects |
| Mean `repair_reward` | 0.400, 95% case-bootstrap interval 0.275 to 0.533 |
| Failure rate (reward below 0.5) | 0.60 (72 of 120), above the 25 to 50 percent band |
| Outcomes | 48 passed, 55 incorrect, 13 no files, 3 unsupported syntax, 1 runtime error |
| Finish | 107 `stop`, 11 reached the 6-turn limit, 2 `length` |
| Tool use | 367 `run_tests` calls, in 118 of 120 episodes; mean 3.93 turns |
| Tokens | 5,162,644 prompt, 3,229,741 completion |
| Time | 95th percentile episode 172 s |
| G1 | **fail**: "Headroom fails: failure_rate_25_to_50". Every other check passes (40 cases, 3 rollouts, 120 observations, base mean below 0.90, measurable gap) |

[Summary](r0/development-48f5163fae6c78ca.json), [episodes with answers](r0/development-48f5163fae6c78ca.episodes.jsonl.gz).

What it means. Development is harder for this agent than validation was
(failure rate 0.60 against the calibration's 0.45 preview). The plan does not
recalibrate or tune on development (O8, decision D5), so the failed G1 stays
in the ledger as measured. `run_training` accepts only a passing RFT G1 for
the current incumbent, so the RFT rung is skipped for this incumbent. R1 still
runs: the Agent Optimizer's candidates are compared with this R0 by G2 to G5.
If R1 promotes a candidate, its G1 is refreshed on development, and the RFT
rung is reconsidered only if that refresh passes.

## R1 hosted agent (decision Q139, option A)

The tuned MAI deployment refuses the Responses API, so a prompt agent cannot
run on it ([D1 probe](optimizer-probe.md)). R1 therefore uses a hosted agent,
`fsi-mai03-hosted-92a`, that speaks the Responses protocol to Microsoft Foundry
and calls the MAI deployment through Chat Completions with the harness's own
agent loop and `run_tests` tool ([main.py](../../../labs/mai03/hosted/main.py),
[package builder](../../../labs/mai03/hosted_package.py), 3 offline tests in
[test_hosted.py](../../../labs/mai03/tests/test_hosted.py)). The folder holds
only the optimizer split, never development or sealed rows. Its baseline
instructions are the frozen system prompt; the agent loop appends the same
tool note as the harness.

| Step | Result |
|---|---|
| Deploy | `azd deploy` (code deploy, Python 3.13), version 1, 2 minutes 43 seconds, 16 Dec about 01:53 UTC. `azd` signed in through the in-memory token stand-in that the Lab 3 hosted agents use, because each `az` token request took 24 to 33 seconds on the loaded build machine |
| Permission | Foundry User on the Foundry account for the agent's instance identity, 01:54 UTC ([receipt](serving/role-assignment.json); the assignment name is kept out of the repository) |
| Live check | HTTP 200, response `completed`, cold session, 8.7 seconds. The input named no task, so the agent answered without calling the model ([receipt](serving/hosted-smoke-nomodel.json)). It was not given a real task while R0 was running, so that R0's latency and token budget stay its own |

So the hosted agent was live before R0 and G1 were recorded, which is the
time box the lead set. The first real-task call through it, and the Agent
Optimizer job, run after R0 ends. Both resources are in
[RESOURCES.md](../../RESOURCES.md) with owner T92 and a delete-by time.

## R1 Agent Optimizer job

| Step | Result |
|---|---|
| Models | Lifecycle 5 of `fsi-mai03-agent-92a` (above). The optimization and judge model `fsi-mai03-optmodel-92a` (gpt-5.4, Global Standard, capacity 100, created 04:15 UTC, delete-by 12:15 UTC; [receipt](r1/optimizer-model.json)). Its first create failed with an ARM error while the MAI create on the same account was still running; no deployment came of it, and the retry succeeded |
| Real task | One optimizer-split task through the hosted agent: HTTP 200, `completed`, 108.5 seconds on a cold session, 44,020 input and 24,403 output tokens ([receipt](serving/hosted-smoke-realtask.json)) |
| Dataset | The 20 optimizer rows (query only), published as project dataset `t92-opt` version 1.0 by `azd ai eval create` with a task-completion evaluation definition; nothing was run by it |
| Job | `opt_41f3af119113407498e28933ffe3a8c6`, submitted 16 Dec 04:26 UTC: `azd ai agent optimize fsi-mai03-hosted-92a --dataset t92-opt:1.0 --evaluator builtin.task_completion --eval-model fsi-mai03-optmodel-92a --optimize-model fsi-mai03-optmodel-92a --max-candidates 3 --no-wait`, the route that worked for the Lab 3 agents. Preparation passed and the baseline evaluation started |

`builtin.task_completion` judges the query, the response and the tool
definitions, without the hidden tests, so it only ranks candidates for the
search. The decision is the unit-test grader's: each nominated candidate is
rescored on development with 3 rollouts and compared with R0 by G2 to G5. A
watcher job follows the optimizer job, deletes the optimization model when
the job ends, and releases both deployments if the job is still running 15
minutes before the earlier delete-by.

Outcome (16 December). The job ended `succeeded` between 06:15 and 06:27 UTC
with termination reason `candidate_screening_stalled`, and its best candidate
is the baseline ([job receipt](r1/optimizer-job.json)):

| Candidate | Optimizer score (`task_completion`, gpt-5.4 judge, 20 optimizer tasks) | Change | Average tokens per task | Average latency |
|---|---|---|---|---|
| Baseline (agent version 1) | 0.45 | none | 76,245 | 98 s |
| Candidate 1 | 0.40 | instructions rewritten (93 lines; [configuration](r1/candidates/cand_opt_41f3af119113407498e28933ffe3a8c6_0001/instructions.md)) | 65,326 | 90 s |
| Candidate 2 | none | failed: "Candidate screening stopped without an accepted improvement before this candidate completed full validation" | | |

The job's own token counts: the agent (the tuned MAI model) 3,149,653 input
and 1,765,338 output tokens over 70 calls; the gpt-5.4 judge 750,834 input
and 12,635 output; the gpt-5.4 optimizer 104,775 input and 4,013 output. The
optimizer's score only ranks candidates for its search. The decision is the
unit-test grader's on development, so candidate 1 is still rescored there
with 3 rollouts and compared with R0 by G2 to G5, although the optimizer did
not nominate it. Candidate 1's `tools.json` differs from the baseline's only
in key order and one added empty description, and its mutation list names
instructions only, so it is rescored with the incumbent's tools.

The first watcher job (J1861) stopped at 05:48 UTC after 76 minutes with exit
code 1 and no error or EXIT line in its log (cause unknown); the optimizer job
was not affected. A finish chain (below, job J1875) found the job ended at
06:27 UTC, deleted the optimization model `fsi-mai03-optmodel-92a` at 06:27:36
UTC ([receipt](r1/optimizer-model-delete.json)), applied candidate 1 with
`azd ai agent optimize apply` (its `.agent_configs` folder was written and the
restored `azure.yaml` matched the saved copy) and started its rescoring at
06:27:56 UTC, releasing the MAI deployment afterwards. The hosted agent
`fsi-mai03-hosted-92a` and its Foundry User role assignment were deleted at
06:29 UTC (role absence confirmed by a list, agent GET 404;
[receipt](serving/hosted-teardown.json)): the rescoring, SELECT and FINAL call
the MAI deployment directly.

### R1 finish chain

The chain is a git-ignored helper (`outputs/t92/r1_chain.py`) run as a durable
job. It does not record results: each rescoring summary is recorded against R0
with [`r1.py`](../../../labs/mai03/r1.py) by the owner, after a check of the
summary. A candidate is not started when less than 85 minutes remain before
the lifecycle deadline (R0 took 73 minutes for 120 episodes).

### R1 candidate 1 on development, and SELECT

J1875 rescored candidate 1 (rewritten instructions, the incumbent's tools)
on development from 06:27:56 to 07:36:15 UTC: 120 episodes, no request
errors, 293 `run_tests` calls; 51 passed, 54 incorrect, 8 with no files,
6 runtime errors and 1 with unsupported syntax; failure rate 0.575; 4,287,297
input and 3,124,152 output tokens
([summary](r1/development-34eb436e7438d011.json)). The chain then released
`fsi-mai03-agent-92a` at 07:36:14 UTC
([receipt](serving/deployment-delete.json)).

[`r1.py`](../../../labs/mai03/r1.py) recorded it once as `r1-1` against R0
([ledger](ledger/ledger.md), [gates](ledger/gates.md)): mean repair reward
0.425 against 0.400, paired difference +0.025 (95% interval -0.050 to
+0.100), **no significant difference**. Decision **reject**: G2 fails (lower
bound not above 0, and the gain is below the run-to-run spread of 0.125) and
G3 fails (the `recon` slice drops 0.083, and 5 stable tasks are lost); G1
(headroom only for a prompt rung), G4 and G5 pass; G6 and G7 are not
evaluated. No attempt is promoted, so SELECT keeps R0
([dispositions](dispositions.md#select-r0-stays-the-incumbent)).

Reading the charts ([hillclimb.png](ledger/hillclimb.png),
[pareto.png](ledger/pareto.png)): the shared engine draws them, and
[`charts.py`](../../../labs/mai03/charts.py) labels this lane's copies for
what it measures, without changing the engine, whose source other lanes bind.
The right panel of `hillclimb.png` is titled "Synthetic development
differences and uncertainty", because every MAI-3 attempt is measured on the
development split, which is not a held-out set. `pareto.png` shows only
`r1-1`, because the R0 baseline record carries no cost or latency
measurement, and its latency axis is the p95 time of whole episodes (every
model call and `run_tests` run), not of single requests. The alt text in
[gates.md](ledger/gates.md) says the same. `r1.py` and `baseline.py` apply
these labels after each record, and `charts.py` refuses to render if the
engine stops writing a label it replaces or if a ledger gains another set,
such as a sealed final.

## AC10 comparators: the same agent with only the model changed

The model is one setting of the agent: `serving.py --model code2` or
`--model thinking1` runs the incumbent's prompt, `run_tests` tool, runtime
settings and grader unchanged on another model, on its own deployment with its
own receipts in [`comparators/`](comparators/). Comparator summaries are
descriptive: they are never gate records, and their answers are never
training data (O1 rule 6). [`baseline.py`](../../../labs/mai03/baseline.py)
refuses them, because their package differs from the incumbent's.

| Lane | Deployment (16 Dec) | Smoke (validation task 1, one episode) |
|---|---|---|
| MAI-Code-2-Flash 2026-11-17, the swap | `fsi-mai03-code2-92b`, Global Standard, capacity 100, created 06:15 UTC, delete-by 10:15 UTC ([receipt](comparators/code2/deployment-create.json)) | 6 turns, 8 `run_tests` calls, stopped at the turn cap without a final answer (`no_files`); 56,629 input and 14,673 output tokens in 114 seconds ([smoke](comparators/code2/smoke.json)) |
| MAI-Thinking-1 2026-06-01 | `fsi-mai03-think1-92a`, Global Standard, capacity 100, created 06:16 UTC, delete-by 10:15 UTC ([receipt](comparators/thinking1/deployment-create.json)) | 1 turn, no tool call: the reply reached the 16,000-token completion cap (`length`); 6,469 input tokens in 265 seconds ([smoke](comparators/thinking1/smoke.json)) |

One smoke episode shows only that each lane runs end to end; it is not a
score. The development runs (40 tasks, 3 rollouts, released by the run) are
durable jobs started 16 Dec. The same settings apply to every lane, including
the 16,000-token cap, so a reasoning model that spends the cap on one turn is
scored as it behaves under those settings; any other setting would be a
different comparison.

Development results (descriptive, synthetic data, never a gate record; the
interval is the gates' case-clustered paired bootstrap from
[`comparators.py`](../../../labs/mai03/comparators.py)):

| Model | Mean repair reward (95% interval) | Difference from R0 (95% interval) | Verdict | Failure rate | Tokens in / out |
|---|---|---|---|---|---|
| R0: tuned MAI-Code-1.1-Flash (incumbent) | 0.400 (0.275 to 0.525) | | | 0.60 | 5,162,644 / 3,229,741 |
| MAI-Code-2-Flash 2026-11-17, the swap path (job J1873, 06:27 to 07:23 UTC, deployment deleted 07:22:54 UTC) | 0.490 (0.399 to 0.582) | +0.091 (-0.017 to +0.199) | no significant difference | 0.51 | 4,947,173 / 1,553,249 |
| MAI-Thinking-1 2026-06-01 (job J1874, 06:28 to 08:41 UTC, deployment deleted 08:41:08 UTC) | 0.117 (0.058 to 0.183) | -0.283 (-0.408 to -0.167) | lower than R0 on development | 0.88 | 3,876,057 / 1,381,373 |

MAI-Code-2-Flash scored higher on average, but its interval includes zero, so
this is no significant difference on the development set. It ended 39 of 120
episodes without a final answer (`no_files`), against 13 for R0
([comparison](comparators/code2/comparison.json),
[summary](comparators/code2/development-01d124e0b12f3b48.json)).

MAI-Thinking-1 scored lower than R0, and its interval excludes zero, so this
is a development-set difference under these settings, not a verdict on the
model: 61 of 120 episodes ended without a final answer, 52 reached the 6-turn
limit and 12 the 16,000-token completion cap, and its p95 episode took 377
seconds ([comparison](comparators/thinking1/comparison.json),
[summary](comparators/thinking1/development-2de8cc40f42804a5.json)). The
calling rules were chosen for the tuned MAI-Code-1.1-Flash, and a reasoning
model may need a different turn limit or token cap; testing that would be a
different comparison.

The comparator runs did not record the `model` field of each response. The
MAI-Code-2-Flash access probe's response reported a different model name
(see the swap check below), so which model served the MAI-Code-2-Flash
episodes is UNVERIFIED beyond the deployment's own model and version.

## MAI-Code-2-Flash swap check (16 December)

The R1 milestone catalog check found `mai-code-2-flash` version 2026-11-17 listed in East US 2 (Preview, Global
Standard only; [receipt](mai-catalog-r1.json)). The earlier checks filtered on "MAI" in upper case and may have
missed its lower-case name. A one-request access probe created `fsi-mai03-code2-92a` (Global Standard, capacity 10),
got "OK" from Chat Completions in 9.9 seconds, and deleted it about a minute after creation
([probe](code2-access-probe.json)). The response's `model` field read a GPT-5.3 code model name (exact string in the probe receipt as a SHA-256); that is recorded as returned,
and its meaning is UNVERIFIED. The swap is therefore testable here: the same R0 (development, 3 rollouts, same agent
and tools) runs on it next, with the model as the only changed setting. Fine-tuning access was not tested.

## Sources

- [Make an agent optimizer-ready](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [MAI-1: meet the MAI models](../../../docs/mai/mai-01-meet-the-mai-models.md) and [T79 evidence](../../lab04/t79/README.md)
- [HILLCLIMB_API.md](../../../docs/HILLCLIMB_API.md)
- [Microsoft models price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)
- [Deployment types in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
