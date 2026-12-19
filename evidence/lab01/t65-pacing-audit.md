# T65: independent tuned evaluation pacing audit

Audited 11 December 2026. This is a read-only operational audit for T6, using
the existing [implementation plan](../../docs/T6-IMPLEMENTATION.md). It made
no cloud or inference calls and changed no cache, budget or implementation
file. The [validation receipt](t65-pacing-audit.json) binds the inspected
source bytes, seven mocked dispatch checks and three frozen pack checks.

## Recommendation

Retain A coding at one worker. B coding's two-worker job has stopped on a
generic HTTP 500 at the recorded snapshot. Its owner must investigate and
record an evidence-preserving disposition before collecting the remaining requests. B extraction completed successfully at two workers.
This audit makes no runtime change. The parent pipeline stays stopped until
every pack has a successful collection or recovery job and a validated full
`runs/tuned.json`, including every required coding sweep. A failed or merely
stopped job does not satisfy this gate
([current state and completion gate](t65-pacing-audit.json)).

The decision uses observed fresh-response cadence, observed input/output
usage, rate events, current workload mix and the actual critical path. The
earlier B coding increase was a provisional step based on a small sample.
Current A coding sweeps have accelerated, so increasing its concurrency is
not justified merely by the earlier slower main-set sample. The completion-cap
scenario below remains a sensitivity calculation for every pack, not the
selection rule or a claim about the service's admission formula.

Do not use the earlier 3.80-second coding mean to justify three workers.
The timer in `run_live.call` starts before `rate_limited_request`, so saved
latency includes HTTP 429 waits, retries, reserve writes and request time.
It excludes the threadpool queue, cache lookup and response persistence after
the request returns. It measures client elapsed time, not isolated model
serving latency ([evaluator](../../labs/lab01/evaluate.py)).

In J354, the completed single-worker window from 13:40:14 through 13:42:02 UTC
contains 123 new saved responses and no logged 429 waits. Mean saved latency
is 0.891 seconds, with a 0.681-second median and 2.354-second p95. Mean usage
is 1,874.95 input plus 151.33 output tokens. Three workers projected from
that mean would target about 202 requests and 409,000 actual tokens per
minute, exceeding the recorded 350,000 TPM coding limit. One worker projects
about 67 requests and 136,000 actual tokens per minute before outer overhead
([measurements](t65-pacing-audit.json), [capacity receipt](coding-capacity-350.json)).

The precise admission token estimate was not observed. Treat input tokens
plus the 4,096-token completion cap only as a conservative scenario, not as
a proven service formula. A fixed concurrency is not a token bucket; changing
prompt lengths, completion lengths, other consumers or service conditions
can still cause rate limiting. Watch actual fresh response timestamps and
429 events, rather than the counter that also counts reused cache rows
([request options and loop](../../labs/lab01/evaluate.py)).

### Same sensitivity calculation for every pack

Projected requests per minute are `workers * 60 / mean client latency`.
The observed-usage projection multiplies that rate by mean input plus mean
output tokens. The cap scenario instead multiplies it by mean input plus
4,096. Both omit outer-loop overhead and are projections, not measured
minute-window token totals. All figures below use the same formulas and the
frozen samples in the [audit receipt](t65-pacing-audit.json).

| Pack and sample | Workers | Projected requests/min | Observed-usage projection, TPM | Input + 4,096 scenario, TPM | Recorded limit, TPM |
|---|---:|---:|---:|---:|---:|
| A coding, faster J354 sample | 1 | 67.34 | 136,447 | 402,077 | 350,000 |
| A coding, J355 at 13:44:15 | 1 | 24.14 | 54,385 | 150,339 | 350,000 |
| B coding, J356 at 13:44:15 | 2, projected from 1 | 49.99 | 108,831 | 302,769 | 350,000 |
| B extraction, J357 at 13:44:15 | 2 | 39.77 | 56,044 | 196,485 | 100,000 |

The cap scenario exceeds the recorded limit for faster A coding and for B
extraction at their recommended settings. It stays below the limit for the
later A coding sample and projected B coding at two workers. This prevents
treating it as a consistently satisfied admission bound. The earlier text
used that scenario to justify only B coding's setting; that justification
was incomplete and is replaced by the common observed-cadence basis above.
Limits come from the [coding capacity receipt](coding-capacity-350.json) and
the [B extraction deployment receipt](trackB/deployment.json).

### B coding cadence update at 13:44:15 UTC

J356 produced 42 fresh B coding responses from 13:42:36 through 13:44:14 UTC,
with no logged 429 waits. Mean saved latency is 2.400 seconds, median 1.888
seconds and p95 6.535 seconds. Mean usage is 1,960.5 input plus 216.52 output
tokens. This differs from A coding's earlier sample, so the recommendation
uses B coding's own observations ([bound sample](t65-pacing-audit.json)).

Two B coding workers project about 50 requests and 109,000 tokens per minute
using observed usage. This supports the provisional small step to two,
retaining the same request options, receipts and unknown attempt ceilings.
The input-plus-cap scenario is reported uniformly in the table above; it
does not establish that two workers will avoid every 429.
Reassess from rate events and request timestamps if conditions change; this
is operational pacing, independent of answer quality
([sample and projections](t65-pacing-audit.json),
[rate limits](coding-capacity-350.json)).

The earlier 51-minute single-worker and 26-minute two-worker estimates used
only this 42-case main-set sample. They did not adequately cover B coding's
900 sweep cases and are superseded by the common method and ranges below.
The frozen totals are A coding 1,220, B coding 1,320 and B extraction 420;
each has that many unique requests ([frozen checks](t65-pacing-audit.json)).

The same timestamped snapshot contains 63 B extraction responses at two
workers. Mean latency is 3.018 seconds and mean total usage is 1,409.38 tokens,
projecting about 56,000 actual TPM. Its two-worker collection has since
completed. The unknown service admission formula remains a
limitation ([cadence snapshot](t65-pacing-audit.json),
[B extraction receipt](trackB/deployment.json)).

At 13:48:37 UTC, an independent read-only cache check confirmed all 420 main
A coding cases were saved: 100 validation, 300 test and 20 realistic cases.
It also found 27 of the 800 sweep cases saved, all in the first dispute
10-label sweep. The sweep taxonomy lengths and workload mix differ from
the timing samples above, so those averages do not establish remaining
sweep throughput. Continue observing fresh timestamps, actual token usage
and rate events as the workload changes. This audit changes no running job
or scorer ([workload transition receipt](t65-pacing-audit.json)).

### Common remaining-time estimate at 13:56:29 UTC

The new immutable sample indices confirm A coding has 843 saved cases,
including all 420 main cases and 423 sweeps. B coding has 270 saved main
cases and no sweeps. J360 failed at 13:50:57 on a generic HTTP 500, with
1,050 cases still needed. The parent reported its Q20 recovery decision
pending in the 13:54 handoff. B extraction has all 420 cases, J357 exited
successfully, and its complete frozen run passes an independent read-only
validation ([state, hashes and validation](t65-pacing-audit.json)).

A coding slowed when the three independent jobs began: the 98 new main
cases after that point averaged 2.714 seconds, compared with 0.891 seconds
in J354. This timing association does not prove shared-service contention.
Its 423 later sweep cases average 1.334 seconds; the latest capture minute
contains 91 responses averaging 0.659 seconds. Main prompts average 1,955
tokens, all observed sweep prompts 719, and the latest minute 1,074. This
phase change, and B coding's failure, now justify keeping A coding at one
worker rather than restarting a faster, noncritical pack
([exact phase indices](t65-pacing-indices.json)).

Apply one forecasting method to both coding packs. Measure each selected
same-worker phase by `(count - 1) * 60 / (last_capture - first_capture)`.
Use the fastest observed phase as the high planning rate and 75% of the
slowest as the low rate. The 25% slowdown margin is an explicit planning
assumption for changing workload mix. Divide remaining requests by those
rates. These are scenario endpoints, not confidence intervals or guaranteed
bounds. Unobserved sweeps can fall outside them for either coding pack
([formulas and inputs](t65-pacing-audit.json)).

| Pack | Remaining at snapshot | Observed phase rates, requests/min | Planning rate range | Conditional collection time |
|---|---:|---|---|---|
| A coding, one worker | 377 | Main 22.05; sweeps 44.81; latest minute 90.00 | 16.53 to 90.00 | About 4 to 23 minutes |
| B coding, two workers after recovery | 1,050 | J360 overall 37.41; last capture minute 20.00 | 15.00 to 37.41 | About 28 to 70 minutes after successful restart |
| B extraction | 0 | Complete run 41.83 | No collection remains | 0 minutes |

B coding still needs 150 main cases plus 900 sweeps. Its sweep rate is
unobserved; the same uncertainty treatment applies as for A coding's
remaining sweep mix. The two collections overlap, so their conditional
combined collection estimate is the larger range, about 28 to 70 minutes.
Adding an assumed 10 to 20 minutes for remaining rendering, accounting and
service/review checks gives about 38 to 90 minutes after B coding can resume.
That finalization allowance is a planning assumption, not a measured result.
Q20/recovery wait and any further failure are additional and unbounded, so
there is no finite unconditional completion bound. B coding recovery is now
the critical path ([conditional estimates](t65-pacing-audit.json)).

## Contract and writer isolation

All three saved submit/readiness receipts match the original successful job,
model and deployment creation. Reconstructed run contracts equal the current
cache contracts exactly, including endpoint hash, model, version, incarnation,
frozen data and taxonomy hashes, and unchanged request options
([receipt checks](t65-pacing-audit.json)).

The reviewed `outputs/lab01/finish_one.py` wrapper calls `checked_submit`,
gets that same job, checks success, then calls `finish_tuned_run`. With the
existing readiness receipts, the original finalizer checks the current
deployment incarnation before collection and retains the coding `--sweep`
argument. The wrapper makes no training submission. This audit inspected
the wrapper but did not execute it or make the current ARM check; those
calls belong to the parent jobs ([wrapper hash](t65-pacing-audit.json),
[finalizer](../../labs/lab01/finalize.py)).

| Pack | Cache and per-process budget lock | Saved run |
|---|---|---|
| A coding | `outputs/pattern-evaluation/a-code/tuned` | `evidence/lab02/trackA/runs/tuned.json` |
| B coding | `outputs/pattern-evaluation/b-code/tuned` | `evidence/lab02/trackB/runs/tuned.json` |
| B extraction | `outputs/pattern-evaluation/b-extract/tuned` | `evidence/lab01/trackB/runs/tuned.json` |

The three directories and output files are distinct. `CostBudget` holds an
OS lock on each directory's `budget.lock`; response writes use unique temporary
files and replacement. Concurrency is absent from both the run and request
contracts. The seven mocked dispatch checks cover an unset environment
variable, values 1, 2 and 8, and rejection of 0, 9 and nonnumeric text before
dispatch. The default remains eight and all other tested CLI arguments remain
unchanged ([dispatch checks](t65-pacing-audit.json),
[batch dispatcher](../../labs/lab01/batch.py),
[atomic writer](../../labs/lab00/run_cloud.py)).

AgentBus reported J354 cancelled and no longer alive at 13:42:03 UTC.
J355, J356 and J357 started at 13:42:17, 13:42:18 and 13:42:19 respectively,
with coding concurrency 1 and extraction concurrency 2. The parent owns
these jobs and keeps the finalizer stopped until every pack passes the full gate
([job-order observation](t65-pacing-audit.json)).

The full gate is stricter than stopping. Each pack's current or recovery
collection job must exit successfully with no remaining writer. Its saved
run must have `complete=true`, `key=tuned`, and pass `validate_frozen_run`.
Also compare the exact ID set and count against `load_records(pack,
sweep=True)` for both coding packs: 1,220 A coding rows and 1,320 B coding
rows, including all eight or nine 100-row sweeps. The generic validator can
accept a main-only run when no sweeps are present, so this explicit full-set
check is required. Extraction requires all 420 rows. Confirm the original
job, model, endpoint and creation contract before parent reuse/rescore/render
([completion-gate receipt](t65-pacing-audit.json),
[validator and finalizer](../../labs/lab01/finalize.py)).

If a collection job fails, keep the parent stopped. The owner investigates and records an evidence-preserving
disposition, retains any unknown reservation, then reruns only that pack through the
original wrapper with its explicit bounded concurrency. The parent command
should also set `FSI_PATTERN_EVAL_CONCURRENCY` explicitly as a fallback
precaution. Its default of eight must never silently collect unfinished
cases. At this snapshot, the missing A and B coding runs keep the gate
closed ([gate state](t65-pacing-audit.json)).

### Post-snapshot disposition update, 14:04 UTC

J366 resumed B coding at two workers after the parent reconstructed the one
uniquely bound generic HTTP 500 as an invalid empty sentinel. Its cause
remains unknown. Copilot confirmed Q20 with conditions at 13:58:21 UTC; the
parent read those conditions after provisional continuation had begun and
disclosed that sequence. The targeted actual-cache check is dated 14:02:46,
not backdated ([recovery](../lab02/trackB/serving-error-recovery.json),
[skip check](../lab02/trackB/generic500-skip-validation.json)).

The old 28 to 70-minute interval is **superseded** and must not be
re-anchored to J366. By 14:04:22, the job had saved 523 fresh,
unreconstructed responses over 343 seconds from its start, about 91.49
requests/min with no logged 429 waits. The reconstructed generic sentinel is
excluded from this rate. There were 526 requests left; using that observed
sweep rate and the same 25% slowdown margin gave about
5.7 to 7.7 minutes remaining at that snapshot.
The main-set-only planning high rate of 37.41 requests/min was already
outdated when the previous note was written. Future sweep estimates must
use sweep-phase observations ([indexed cadence](t65-pacing-audit.json)).

J366 then exited successfully at **14:08:47 UTC**, about 10.1 minutes after
its start. This actual result supersedes both scenarios for collection;
final evidence validation and rendering remain separate. The gate requires
an evidenced disposition, not proof of a cause the service did not disclose.
No generic 500 catcher is permitted. Any new generic 500 still stops the run;
a second requires a deployment health check and a bus notice before another
resume ([Q20 disposition record](t65-pacing-audit.json)).

## Reproducing the evidence hashes

[The index receipt](t65-pacing-indices.json) lists every sample's exact
request filenames and maps every file to its SHA-256 over raw bytes. It
contains no prompt or response text. Verify those individual file hashes,
then reproduce each sample's set hash as follows:

```python
entries = [{"name": Path(path).name, "sha256": index["envelopes"][path]}
           for path in sample["paths"]]
payload = json.dumps(sorted(entries, key=lambda x: x["name"]),
                     sort_keys=True, ensure_ascii=False,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
assert hashlib.sha256(payload).hexdigest() == sample["source_envelopes_sha256"]
```

All earlier set digests reproduce, including the 447-envelope historical
workload snapshot. Each log entry now names its path, byte-prefix length
and raw-prefix SHA-256. Verify `sha256(Path(path).read_bytes()[:length])`;
later appends do not change that prefix. The three older `source_log_sha256`
fields are retained and explicitly labelled as UTF-8 text hashes after
universal-newline normalization: CRLF and CR become LF. Historical progress
prefixes are labelled as reconstructions through a named counter, not as
exact timestamped log captures. The newer prefixes are bounded timestamped
reads ([hash methods and indices](t65-pacing-audit.json)).

## Retry and accounting limits

J344 logged 69 retry waits averaging 4.575 seconds; J351 logged 54 averaging
4.601 seconds. Both exhausted the existing five-retry policy. Their delay
logs are not a complete request or billing ledger and do not establish how
the service's rate window works ([log hashes and counts](t65-pacing-audit.json)).

The observed saved response is still the only basis for settling a known
usage charge. Prior 429 attempts, the cancellation's possible in-flight
attempt and any other unobserved outcomes retain their full budget ceilings.
They are not imputed free or treated as successful model answers. At the
moving audit snapshot, A coding had 127 pending reservations totaling
USD 0.22778443; this includes active work and historical unknowns and is
not a final bill. Subsequent reconciliation belongs to T6/T64
([budget snapshot](t65-pacing-audit.json),
[reservation and settlement logic](../../labs/lab01/evaluate.py)).

## Sources

- [Machine-readable audit and exact source hashes](t65-pacing-audit.json)
- [Exact sample membership and raw envelope hashes](t65-pacing-indices.json)
- [Coding capacity change and confirmed rate limits](coding-capacity-350.json)
- [Read-only regional quota receipt](tuned-capacity-check.json)
- [Original finalizer guards](../../labs/lab01/finalize.py)
- [Frozen evaluator, caching, latency and retry policy](../../labs/lab01/evaluate.py)
- [Batch dispatcher](../../labs/lab01/batch.py)
- [Atomic JSON writer](../../labs/lab00/run_cloud.py)
- [T6 implementation plan](../../docs/T6-IMPLEMENTATION.md)
