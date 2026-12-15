# Lab 6 facilitator notes

Use the [participant guide](../labs/lab06.md) and
[notebook](../../labs/lab06/lab06_optional.ipynb). The guided path is offline.
The [status receipt](../../evidence/v2/hc10/status.json) is the source of truth
for the demonstrated outcome and cleanup, including failed attempts.

## Learn

### Teach the boundary, then the loop

Programmed Training controls a custom Python learning loop. Frontier Tuning's
public announcement describes an agent-improvement workflow in an expanded
private preview. Imported weights need
a supported serving route. These are separate choices, with separate access
requirements. Use the participant guide's diagram and public-source talk
tracks; do not infer service approval from an installed plugin.
[Programmed Training](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview)
· [Frontier Tuning](https://devblogs.microsoft.com/microsoft365dev/frontier-tuning-opens-to-more-customers-with-new-tools-for-your-teams/)
· [Adapter provenance](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)

The local adaptation deliberately uses one untuned open-weight sampler as its
fixed judge. The policy and judge have the same base model, so correlated
mistakes are possible. The two validation cases demonstrate selection, not
independent evidence of a better model. This is the rejected alternative to
avoid: narrating the highest validation reward as a measured business gain.
[Implementation](../../labs/lab06/demo.py)

Allow 45 minutes for teaching. The optional live integration run reserves
USD 5 as a planning estimate. No billing amount is claimed. It has two updates,
at most 28 sampling calls, a 20-minute loop boundary and a separate 30-minute
unload deadline. Model admission and local imports add time. Good operation
includes a complete result or an honest failure receipt, then verified cleanup.
Do not begin a cloud run in the last minutes of a session.
[Run limits](../../labs/lab06/demo.py)

The pinned cookbook's Fireworks deployment helper has a separate
[inference-consent gate](https://aka.ms/fireworks-consent). This lab uses only
in-session sampling. It does not create a Fireworks host or ask the participant
to accept consent as part of the offline exercise.
[Pinned deployment guide](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/deployment-and-inference.md)

## Do

### 1. Check the isolated runtime without Azure

**Do this.** Follow the existing
[isolated x64 cookbook setup](../labs/day03-preview.md#optional-facilitator-setup-the-isolated-x64-cookbook-runtime).
From the repository root, run [demo.preflight()](../../labs/lab06/demo.py):

```powershell
& .\.venv\programmed-x64\Scripts\python.exe labs\lab06\launch.py --output outputs\lab06-preflight-new
```

**You should see.** `preflight.json` with zero Azure requests, rendered prompt
counts and a passed factuality-cap fixture. Use a fresh output folder each time.

**What just happened.** The actual pinned recipe imported, rendered its prompts
and checked its strict grader locally. Tokenizer download may need internet.

**If it goes wrong.** Repair the isolated environment and rerun with a fresh
folder. Do not modify the pinned reference checkout or substitute a private
preview repository.

### 2. Start independent cleanup before the paid operation

**Do this.** Record the USD 5 estimate, the session's owner and its 30-minute
delete-by bound. Use a durable runner approved for your environment. In a
separate terminal, start [programmed_watchdog.main()](../../labs/preview/programmed_watchdog.py)
with one fresh pair of paths:

```powershell
& .\.venv\Scripts\python.exe -m labs.preview.programmed_watchdog --output outputs\lab06-live-new --state outputs\lab06-watch-new.json
```

In the worker terminal, verify readiness with
[_check_watchdog()](../../labs/preview/programmed_smoke.py):

```powershell
& .\.venv\Scripts\python.exe -c "from pathlib import Path; from labs.preview.programmed_smoke import _check_watchdog; _check_watchdog(Path('outputs/lab06-watch-new.json'), Path('outputs/lab06-live-new'))"
```

**You should see.** A fresh `watching` state tied to this exact output folder.
The readiness check returns without an exception.

**What just happened.** A separate process can unload the owned session if the
worker stops responding. The watchdog is a client safeguard, not a billing cap.

**If it goes wrong.** Do not start the worker. A stale or mismatched watchdog
cannot protect this run. In an automated delivery, use separate durable jobs,
not a watchdog child that dies with the worker.

### 3. Run the explicitly approved bounded integration

**Do this.** Confirm training access for your project and run
[demo.main()](../../labs/lab06/demo.py) with both execution flags:

```powershell
& .\.venv\programmed-x64\Scripts\python.exe labs\lab06\launch.py --output outputs\lab06-live-new --watchdog-state outputs\lab06-watch-new.json --execute --approve-billable
```

**You should see.** A recorded creation intent, one accepted session, fixed-base
judge calls, policy samples, two updates, three complete validation points and
a selected checkpoint, or a failure receipt that identifies how far it reached.

**What just happened.** The pinned recipe's environment, reward checks and
trajectory conversion ran with our bounded driver and fixed-base judge.

**If it goes wrong.** Never rerun against an existing output directory. A failed
judgment aborts; it is not reward zero. Inspect the original lifecycle first,
let the watchdog finish, and preserve failed attempts. `summary.json` reports
sample calls and nonzero advantages separately from optimizer calls.

### 4. Verify unload, archive, delete and verify absence

**Do this.** Wait for the separate watchdog's `finished` state. Read its
`cleanup_receipt`: it must show terminal `succeeded` or `failed` after an owned
unload request. Then run [cleanup.main()](../../labs/lab06/cleanup.py), first
without deletion, then with deletion:

```powershell
& .\.venv\Scripts\python.exe -m labs.lab06.cleanup --run outputs\lab06-live-new
& .\.venv\Scripts\python.exe -m labs.lab06.cleanup --run outputs\lab06-live-new --execute
```

**You should see.** Checkpoint metadata archived before deletion, followed by
`session_absence_confirmed: true` and `checkpoint_scope_absent: true` in
`deletion.json`. Update the resource and spend records with the outcome.

**What just happened.** The code deleted only the locally recorded, terminal
session owned by this lab. Its checkpoints are no longer available to serve
or resume. Saved receipts are evidence, not live resources.

**If it goes wrong.** A notebook exit or client close is insufficient. Keep the
exact session ID and the original ownership receipt; reconcile it before any
new run. Do not enumerate and delete another lab's sessions or deployments.

### 5. Deliver the gated-topic talk tracks

**Do this.** Use the two talk tracks in the [participant guide](../labs/lab06.md).
Open the public Frontier Tuning plugin README and its access link. For weights,
contrast a Foundry-produced adapter with an external full-weight model using
the public provenance and import pages.

**You should see.** A clear statement of access status and the next documented
route, with no unsupported CLI command or live-demo claim.

**What just happened.** Participants learned which prerequisite is missing and
which documented route applies to their artifact.

**If it goes wrong.** A broken or changed preview page means recheck the source;
do not substitute private preview materials. Do not repeat an existing access
request simply because a service demonstration is unavailable.

## Sources

- [Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview)
- [Pinned llm_judge_rl recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/llm_judge_rl)
- [Pinned checkpoint deployment](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/deployment-and-inference.md)
- [Frontier Tuning public announcement](https://devblogs.microsoft.com/microsoft365dev/frontier-tuning-opens-to-more-customers-with-new-tools-for-your-teams/)
- [Frontier Tuning plugin](https://github.com/microsoft/frontier-tuning-ghcp-plugin)
- [Adapter overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)
- [Fireworks custom import](https://learn.microsoft.com/azure/foundry/how-to/fireworks/import-custom-models)
- [Lab status and receipts](../../evidence/v2/hc10/status.json)
