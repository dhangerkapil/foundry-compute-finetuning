# T78 training ownership windows

The former eight-hour creation limit could stop a queued or still-training pilot before it produced validation evidence. Training ownership now uses the frozen token-size estimate, with a separate queue allowance. This is an operational lifetime amendment. It changes no training record, epoch, learning rate, paid-token reserve or selection metric ([recipe](recipe.json), [deadline implementation](../../labs/round2/training_deadline.py)).

For each candidate, `training_hours = ceil(estimated_tokens_per_epoch x epochs / 1,000,000)`. The total creation-bound window is `min(48, 24 + training_hours)` hours. The 24-hour queue allowance and one-million-token/hour planning rate are conservative scheduling assumptions, not measured service guarantees. The recipe's token estimate already includes its 50% margin ([preparation estimate](preparation-estimate.json)).

| Candidate pack | 1 epoch | 2 epochs | 3 epochs |
|---|---:|---:|---:|
| a-extract pilot | 29 hours | 33 hours | 38 hours |
| b-code pilot | 32 hours | 39 hours | 46 hours |
| a-code final, selected epoch only | 32 hours | 40 hours | 48 hours |
| b-extract final, selected epoch only | 28 hours | 32 hours | 36 hours |

Each job's immutable `training/<candidate>/lifecycle.json` binds its exact service ID, creation time, files, account fingerprint, recipe hash, size calculation and cancellation deadline. It preserves the original intent, admission and POST journal in place and records their byte hashes. Recovery receipts also retain the former eight-hour deadline. Restarting a worker does not move a job's deadline.

The deadline module supports a 49-hour monitoring horizon, but BuildCoordinator currently caps one durable process at 24 hours. Active training and serving watchers therefore use honest 23-hour internal windows. Recurring monitor `t78-round2-safety` independently checks exact existing resources every five minutes through the fixed 14 December 13:00 UTC horizon ([fallback checker](../../labs/round2/scheduled_safety.py), [live receipt](scheduled-safety.json)). The owner must resume collectors and watchers before process expiry. A new admission still requires a fresh guard with enough proven coverage for that candidate's entire window plus five minutes; the fallback has no admission authority. No new final-model admission is allowed until that full coverage is established. Source and deadline-policy hashes must match the reviewed files. The worker no longer has a second, conflicting eight-hour cancellation path ([guard](../../labs/round2/guard.py), [admission checks](../../labs/round2/run.py)).

The offline `python -m labs.round2.run reconcile-lifecycles` command discovers only exact recorded admissions and POST responses. It makes no service calls. It freezes missing lifecycle receipts, extends the registered job deadlines, and retains shared uploads through the latest dependent job deadline plus one hour. It writes a timestamped migration receipt showing registry changes. It does not change or repeat the POST journals. Cached upload replay cannot continually roll an expiry forward. Terminal resource IDs remain terminal.

At a cap, the guard records `operational-cancellation.json` before dispatching the exact-job cancellation. An interrupted call remains marked as possibly sent. Later guard passes only read the job to reconcile that outcome; they never blindly repeat the cancellation. This marker identifies an operational interruption, including a race with service success, and must block validation and selection pending an explicit disposition. A cancelled candidate must not silently disappear from the predeclared grid ([guard](../../labs/round2/guard.py), [selection](../../labs/round2/select.py)).

The policy does not extend any deployment lifetime or authorize another training attempt. The eight-hour history remains part of the audit trail. The frozen recipe and original jobs continue to define the experiment.

## Sources

- [Frozen recipe](recipe.json) and [token-estimate basis](preparation-estimate.json).
- [Shared deadline policy](../../labs/round2/training_deadline.py), [independent guard](../../labs/round2/guard.py), [journalled runner](../../labs/round2/run.py).
- [Deadline regression tests](../../labs/round2/tests/test_training_deadline.py) and [guard tests](../../labs/round2/tests/test_guard.py).
