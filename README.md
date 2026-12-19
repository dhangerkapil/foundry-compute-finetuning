# Fine-tuning workshop on Microsoft Foundry

A hands-on workshop for any industry. Learn which steps of a business workflow are worth fine-tuning in Microsoft Foundry. The examples cover payments, capital markets, banking and insurance. You can apply the same steps to your own documents, labels and graders. Explore [Managed Compute](docs/managed-compute/mc-01-deploy-and-call.md) and [MAI models](docs/mai/mai-01-meet-the-mai-models.md) alongside the fine-tuning labs.

Use the [evidence guide](docs/concepts/04-reading-the-evidence.md) to compare the base model and the tuned model on the same frozen examples. Look for the paired 95% confidence interval and check which measurements are incomplete.

All data is synthetic or public. The workshop builds a PoC, not a live system. In the financial-services examples, no model decides credit, underwriting, pricing, claims, AML or sanctions outcomes.

## Start here

If you received the workshop as a core and numbered supplement files,
[restore the full workshop](#prepare-the-delivered-folder) before setup.
The core alone supports reading. All labs need the supplement to run.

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

See [the recorded checks](evidence/CHECKS.md) for what ran in the build environment.

## Produce a customer copy

The core lets you read the guides, notebook examples and summary reports.
**Every lab needs all supplement volumes to run.** They hold the larger
datasets and run records. Keeping the parts together preserves every
public round and the original charts.

```text
Core alone                    -> Restore with --core-only -> Reading copy
Core + all supplement volumes -> Restore and verify       -> Workshop for labs
```

The **17 December 2026 build** kept the core below 40 MB. The complete
workshop includes the core and 2 supplement volumes, **74,353,306 bytes
combined**. The original whole-folder target was not met. The earlier
[single-folder trial](evidence/packaging/f1105-stage2.json) measured
86,786,113 bytes. Even [compressing by category](evidence/packaging/f1105-sizes.json)
exceeded the largest allowed folder by 27,833,609 bytes before the index
and restore tools. The project lead changed the limit to less than
40,000,000 bytes for the whole core and for each supplement volume.

| Part or workspace | Size in bytes |
|---|---:|
| Entire `core` folder | 20,177,086 |
| `offline-evidence-and-data-supplement/evidence.tar.xz.001` | 39,000,000 |
| `offline-evidence-and-data-supplement/evidence.tar.xz.002` | 15,176,220 |
| Restored workshop, before Python environments | 877,819,100 |

These sizes belong to `e3842941d81138bb03d18beb098b854998f6e6fc`.
The [verification record](evidence/packaging/validation-split.json) was
added after the two exports. A later checkout produces its own size report.

### Build the two folders

**Do this.** Use a clean maintainer checkout at the commit you want to
deliver. To reproduce the sizes above, use a separate checkout at that
exact commit. On Windows, enable long paths and use `core.autocrlf=false`
when cloning. The build needs Git, Node.js, PowerShell, a Python
environment with the pinned
[restore dependency](setup/restore-requirements.txt), and the maintainer's
nonempty local scan list at `outputs/publish-terms.txt`. Keep that list private.
Run the [export script](scripts/export-customer-copy.ps1) from the root.

```powershell
$pin = git rev-parse HEAD
pwsh -NoProfile -File scripts/export-customer-copy.ps1 -Revision $pin -Destination outputs/customer-copy
```

**You should see** a size report and two folders inside `outputs/customer-copy`.
Deliver both folders together. The generated `core/README.md` gives the
volume count and total packed size. `core/WORKSHOP.json` lists the revision,
filenames in order, byte counts and SHA-256 hashes. `core/CONTENTS.md`
lists each restored path and its part.

**What just happened.** The [exporter](scripts/customer_delivery.py) read
committed files, compressed the large raw runs and tested both restores.
It excluded history, credentials, internal plans and sealed evaluation items.
It kept the API guide used by the labs and the original PNGs.

**If it goes wrong**, check the first failed scan or missing prerequisite.
Use a new destination for each build. Check the [verification steps](#validate-a-build-offline)
before distributing a new version.

### Prepare the delivered folder

**Do this.** Open PowerShell in the folder containing both parts. Obtain the pinned
`zlib-ng==1.1.0` wheel for your Python version and platform from the
facilitator and put it in a local folder called `wheels`. The restore uses
local files and needs no cloud sign-in or Git checkout. Allow room for
both the packed and restored files, plus the Python environments. The
first full restore took about six minutes on the test machine.

```powershell
python -m venv .restore
.\.restore\Scripts\python.exe -m pip install --no-index --find-links wheels -r core/setup/restore-requirements.txt
.\.restore\Scripts\python.exe -B core/scripts/customer_delivery.py restore --packet . --workspace workshop
```

**You should see** a verified file count and a new `workshop` folder.
The measured build restores 16,738 files. Start [Module 0](setup/README.md)
inside that folder.

**What just happened.** The restore checked the volumes, unpacked them in
a temporary directory and verified every file before placing the result
in `workshop`. Running the command again checks the existing files.

**If it goes wrong**, replace any missing or damaged volume from the
same delivery. If you edited the workspace, choose a new destination to
preserve your work.

Every lab needs the full supplement for execution.
For a reading copy, use the last command with `--core-only` and
`--workspace reading` in place of `--workspace workshop`. Notebook code is
shown as examples and a message explains which supplement to obtain.
When all volumes are available, run the full restore in a separate folder.

We tested restoration on Windows with Python 3.12 on ARM64 and x64, and
3.14 on ARM64. The x64 Python 3.14 environment ran the Programmed Training
notebook. Restoration on x64 Python 3.14, Linux and macOS is UNVERIFIED
for this build.

### Validate a build offline

Run these checks in the maintainer checkout. Use new output folders each
time. The commands assume Windows, Node.js 26, a clean source snapshot at
`f61e91d59d16d8d3f5508fd6a3388d49fbd1e4ec`, Python 3.14 and separate
Windows x64 Python 3.14 for Programmed Training. Prepare local wheels for
both sets of pinned requirements, the harness build tools, and Programmed
Training 0.2.1 from the pinned cookbook. Set the paths to your local copies.

**Prepare the site dependencies while connected.** Customer and CI installs
with the shared `site/package-lock.json` need registry access. In a separate
folder, copy `site/package.json` and `site/package-lock.json`, then run
`npm ci --prefer-offline --no-audit --no-fund --ignore-scripts` there.
Keep the installed reference tree and populated npm cache outside the
delivery. The offline check requires the recorded reference tree, cached
registry metadata and package archives described in the
[packaging record](evidence/packaging/README.md#site-dependencies).

**Build the site offline.** Restore the packet to a fresh folder first.
The checker verifies that folder, creates a disposable install lock and
fills only missing download locations and integrity fields. It checks
each added archive, denies Node.js network access and runs `npm ci --offline`.
It compares installed package names and versions to the reference install.
It leaves the source and delivered lockfiles unchanged.

```powershell
.\.venv\Scripts\python.exe -B outputs/customer-copy/core/scripts/customer_delivery.py restore `
  --packet outputs/customer-copy --workspace outputs/workshop
.\.venv\Scripts\python.exe -B internal/packaging/check_site.py `
  --packet outputs/customer-copy --workspace outputs/workshop --output outputs/site-check `
  --cached-metadata --reference-install outputs/site-reference
```

**Check the complete workshop.** Use the site receipt from that exact packet.

```powershell
.\.venv\Scripts\python.exe -B scripts/validate_customer_copy.py `
  --baseline outputs/pre-migration --existing-export outputs/customer-copy `
  --wheels outputs/wheels --programmed-wheels outputs/wheels-x64 `
  --programmed-python C:\Python314-x64\python.exe --site-receipt outputs/site-check/site.json
```

The validator checks a repeat restore, creates fresh environments, runs
each test folder and notebook, verifies the site receipt and compares raw
evidence rebuilds. It runs both tracks for Labs 1 and 2. Check the receipt in
`outputs/t74-validation` together with the separate repeat-export and
source-only report checks before treating a build as complete. See the
[packaging record](evidence/packaging/README.md) for current limitations.

## Licence and attribution

Parts of the code adapt [microsoft-foundry/fine-tuning](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6) (MIT licence) at commit 295bda3. See [NOTICE](NOTICE).

## Sources

- [Workshop agenda](docs/AGENDA.md)
- [Harness API sources](docs/HARNESS_API.md)
- [All workshop citations](docs/sources.md)
- [Reference repo microsoft-foundry/fine-tuning at commit 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6)
