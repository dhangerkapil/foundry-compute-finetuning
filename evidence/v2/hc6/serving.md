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
without its answer as a mismatch.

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
| 3 | 100 | 15 Dec 16:36, for the [D1 Agent Optimizer probe](optimizer-probe.md) | 15 Dec about 16:56 (ARM NotFound at 17:02; the first `release` timed out in the Azure CLI after its DELETE was sent) | [intent](serving/deployment-intent.json), [create](serving/deployment-create.json), [delete](serving/deployment-delete.json) |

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

## Sources

- [MAI-1: meet the MAI models](../../../docs/mai/mai-01-meet-the-mai-models.md) and [T79 evidence](../../lab04/t79/README.md)
- [HILLCLIMB_API.md](../../../docs/HILLCLIMB_API.md)
- [Microsoft models price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)
- [Deployment types in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
