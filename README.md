# Fine-tuning workshop on Microsoft Foundry

A hands-on workshop for any industry. You learn which steps of a business workflow are worth fine-tuning in Microsoft Foundry, and you prove it with before/after numbers. The worked examples use financial-services scenarios (payments, capital markets, banking and insurance), and the same steps apply to your own documents, labels and graders. Sections on Managed Compute and on MAI models are being added. Every fine-tuning lab scores the same base model with no fine-tuning against the fine-tuned model, on the same frozen test set, with a paired 95% confidence interval (evidence standard (internal build note omitted)).

All data is synthetic or public. The workshop builds a PoC, not a live system. In the financial-services examples, no model decides credit, underwriting, pricing, claims, AML or sanctions outcomes.

## Start here

If you received a customer delivery folder, [restore its archived files](#prepare-the-delivered-folder)
before setup, viewing evidence figures or running a notebook.

For a delivery whose `CONTENTS.md` declares PNG archive stage 3, restore only on
a runtime that packet's `CONTENTS.md` lists. The verified runtimes are Windows
ARM64 with Python 3.12 or 3.14, and Windows x64 with Python 3.12. Other
runtimes, including Linux and macOS, are UNVERIFIED and not supported for that
packet. Check this prerequisite before creating the environment; the other
archive stages do not impose this PNG restriction.

| You are | Start with | Then |
|---|---|---|
| A participant | [Module 0: setup and readiness](setup/README.md) (60 to 90 minutes, before the event) | [M1 When to fine-tune](docs/concepts/01-when-to-fine-tune.md), then the labs in agenda order |
| A facilitator | [Facilitator runbook](docs/facilitator/RUNBOOK.md) | [Agenda](docs/AGENDA.md), [troubleshooting](docs/facilitator/TROUBLESHOOTING.md) |
| A business or risk reader | [Reading the evidence](docs/concepts/04-reading-the-evidence.md) | [Capstone worked example](docs/capstone/worked-example.md), [M3 Governance](docs/concepts/03-governance-and-risk.md) |

## The workshop at a glance

![The workshop's labs and the Microsoft Foundry services they use](docs/images/diagrams/03-workshop-lab-architecture.png)

| Session | What you do | Guide |
|---|---|---|
| M1 | When to fine-tune, and when prompting, retrieval or Agent Optimizer is enough | [M1](docs/concepts/01-when-to-fine-tune.md) |
| M2 | Training types, tiers, deployment options and model lanes | [M2](docs/concepts/02-training-types-and-where-they-run.md) |
| Lab 0 | Evaluate first on 77 banking intents | [Lab 0](docs/labs/lab00.md) |
| Lab 1 | Turn documents into checked JSON records | [Lab 1](docs/labs/lab01.md) |
| Lab 2 | Code against a closed label list; optional RFT variant | [Lab 2](docs/labs/lab02.md), [RFT variant](docs/labs/lab02-preview.md) |
| Lab 3 | Workflow labs: 3A disputes, 3B settlement exceptions (Track A); 3C complaints, 3D claims (Track B) | [3A](docs/labs/lab03a.md), [3B](docs/labs/lab03b.md), [3C](docs/labs/lab03c.md), [3D](docs/labs/lab03d.md) |
| Lab 4 | MAI reinforcement fine-tuning for finance code repair | [Lab 4](docs/labs/lab04.md) |
| Lab 5 | Serving choices and the cost break-even | [Lab 5](docs/labs/lab05.md) |
| M3 | Governance and risk clinic | [M3](docs/concepts/03-governance-and-risk.md) |
| Capstone | A priced decision record and a 12-week MVP plan | [Template](docs/capstone/decision-record.md) |
| Day 3 (optional) | Preview lanes: Programmed Training and more | [Day 3](docs/labs/day03-preview.md) |

New words are defined in the [glossary](docs/concepts/glossary.md). Every citation is listed in [docs/sources.md](docs/sources.md).

## What is where

| Folder | Contents |
|---|---|
| `docs/concepts/` | M1, M2, M3, reading the evidence, glossary |
| `docs/labs/` | Participant guides. Each step has four parts: Do this, You should see, What just happened, If it goes wrong |
| `docs/facilitator/` | Runbook, troubleshooting, per-lab facilitator notes |
| `docs/capstone/` | Decision-record template and a worked example from real evidence |
| `labs/` | Notebooks and lab code |
| `harness/` | The shared `fsi_ft` Python package and its [CLI guide](harness/README.md) |
| `data/` | Seeded generators and the frozen data packs |
| `evidence/` | Before/after evidence packs from the build environment, plus the [checks](evidence/CHECKS.md), [spend](evidence/SPEND.md) and [resource](evidence/RESOURCES.md) ledgers |
| `setup/` | Module 0, the readiness check, pinned requirements and the link checker |

## Quick offline checks

From the repository root in PowerShell, after [Module 0](setup/README.md#2-create-a-python-environment):

```powershell
# Offline unit tests of the harness
.\.venv\Scripts\python.exe -m pytest harness/tests -q

# Build a labelled example evidence pack from offline fixtures
.\.venv\Scripts\python.exe -m fsi_ft evidence --config harness/tests/fixtures/evidence/config.json --output evidence/fixture

# Check every link in the guides (writes outputs/link-check/links.md)
.\.venv\Scripts\python.exe setup\check_links.py --output outputs\link-check
```

Live-check receipts from the build environment are in [evidence/CHECKS.md](evidence/CHECKS.md). The full plan, decisions and work breakdown are in the build plan (not published) (internal build note omitted).

## Produce a customer copy

From the source repository, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/export-customer-copy.ps1 -Destination outputs/customer-copy
```

The destination must be new. The script includes tracked workshop files and
prints the delivery size and the expanded workspace size. Delivery must be
below 40,000,000 bytes. Data, evidence and program files travel in a lossless archive.
Git history, local credentials, coordination state and internal build notes
are excluded. The participant API guide is included because the labs use it.
The size report records exclusions, document transformations and file hashes.
If needed, the exporter archives notebooks and generated reports first, then
guides and other non-bootstrap assets. It stops at the first stage below the
limit and preserves failed stage snapshots. The delivered `CONTENTS.md` lists
archived paths, titles, byte counts and hashes before you restore anything.
The README, licenses, setup README and restore bootstrap stay readable.
For a repeatable delivery from a completed commit, add `-Revision <commit-SHA>`.
This reads that commit's files and records its full SHA in the report. Later
working-tree edits are excluded from that snapshot.

If those stages exceed the limit, opt in to the verified PNG archive encoding:

```powershell
$pngProofSha = (Get-FileHash evidence/packaging/png-runtime-matrix.json -Algorithm SHA256).Hash.ToLowerInvariant()
powershell -ExecutionPolicy Bypass -File scripts/export-customer-copy.ps1 -Destination outputs/customer-copy-png -PngProofMatrix evidence/packaging/png-runtime-matrix.json -PngProofSha256 $pngProofSha
```

This additional stage runs only after the earlier stages fail. It restores
every PNG to its original bytes and keeps unproved images verbatim. Its packet
supports only the Windows Python runtimes named in its proof matrix and
requires the pinned Pillow restore dependency. Linux and macOS restoration of
this encoding is UNVERIFIED and unsupported. The bootstrap rejects undeclared
runtimes before restoring files. A complete new size and clean-runtime check
is still required before delivery; the runtime proof alone is not acceptance.

### Prepare the delivered folder

**Do this.** Open a terminal in the delivered folder. Create a clean Python
environment and install the small, pinned restore dependency before following
[Module 0](setup/README.md). Restoration needs neither Git nor a cloud sign-in.

The package uses the same pinned gzip encoder across Python versions. Restore
checks encoder compatibility and exact original file hashes before writing.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r setup/restore-requirements.txt
.\.venv\Scripts\python.exe scripts/customer_copy.py restore --root .
```

**You should see.** A count of restored files and verified SHA-256 hashes.
Running the command again verifies the existing files. The expanded workspace
is larger than the delivery folder; the Python environment adds further space.

**What just happened.** The command restored the exact datasets, charts,
program files and raw evidence used by the notebooks. Then follow Module 0 to
install the full requirements before opening the labs. Evidence pages opened before this step
can show missing images. Compressed model responses remain in `.json.gz` files;
the workshop readers open them automatically. Training data hashes stay the
same. The archive remains available for verification.

**If it goes wrong.** A hash mismatch or changed destination file stops the
restore. Keep your edited files and restore another fresh delivery folder.
Do not bypass the integrity check. If the encoder is missing or has the wrong
version, rerun the pinned restore-dependency installation command above.

Maintainers validate a provisional copy with
`python scripts/validate_customer_copy.py --baseline <pre-change-snapshot>`.
The validation creates a fresh `.venv`, executes all notebooks offline and
compares evidence rebuilds with the baseline. Its receipt distinguishes a
tested snapshot from a final delivery containing all completed experiment rounds.

## Licence and attribution

Parts of the code adapt [microsoft-foundry/fine-tuning](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6) (MIT licence) at commit 295bda3. See [NOTICE](NOTICE).

## Sources

- Workshop plan (internal build note omitted)
- [Harness API sources](docs/HARNESS_API.md)
- [All workshop citations](docs/sources.md)
- [Reference repo microsoft-foundry/fine-tuning at commit 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6)
