# Lab 2: large-taxonomy coding

Open [lab02_coding.ipynb](lab02_coding.ipynb) and follow the
[participant guide](../../docs/labs/lab02.md). Select Track A (`a-code`) or
Track B (`b-code`). Review mode checks frozen data and reads saved evidence
without cloud calls. Missing evidence remains **INCOMPLETE**.

Use the environment from [Lab 1](../lab01/README.md), then launch:

```powershell
.\.venv\Scripts\python.exe -m jupyterlab labs/lab02/lab02_coding.ipynb
```

The shared modules `labs.lab01.live` and `labs.lab01.evaluate` also support the
coding packs. Train once on the full label set, then evaluate the frozen subsets.
Only Track A merchant categories have a 150-label point. Other subtasks use
their actual supported sizes. The 99% precision gate is selected on validation
only; held-out precision and coverage are reported separately
([Track A subsets](../../data/packs/a-code/README.md#lab-2-label-space-sweep),
[Track B subsets](../../data/packs/b-code/README.md#lab-2-label-space-sweep)).

Evidence lives in `evidence/lab02/trackA/` and `trackB/`. Notebook review renders
go to `outputs/lab02/review-<pack>/`. Keep the tuned coders for the workflow labs
until their recorded owners release them. See the
[facilitator notes](../../docs/facilitator/lab01-lab02.md).

## Sources

- [Participant guide](../../docs/labs/lab02.md)
- [Track A provenance](../../data/packs/a-code/README.md)
- [Track B provenance](../../data/packs/b-code/README.md)
- [Workshop evidence standard](../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
