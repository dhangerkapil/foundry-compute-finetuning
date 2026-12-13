# Lab 1: document-to-data extraction

Open [lab01_extraction.ipynb](lab01_extraction.ipynb) and follow the
[participant guide](../../docs/labs/lab01.md). Select Track A (`a-extract`) or
Track B (`b-extract`). Start in review mode. It checks frozen data and reads saved
evidence without cloud calls. Missing evidence remains **INCOMPLETE**.

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r setup/requirements.txt
.\.venv\Scripts\python.exe -m pip install -e harness --no-deps
.\.venv\Scripts\python.exe -m jupyterlab labs/lab01/lab01_extraction.ipynb
```

`live.py` is the facilitator's resumable four-pack training/deployment helper.
`evaluate.py` is the shared Lab 1/2 evaluator. Participants submit their own job
through the harness using a separate team-specific local journal. See the
[facilitator recipe](../../docs/facilitator/lab01-lab02.md).

The evidence folders are `evidence/lab01/trackA/` and `trackB/`. Notebook review
renders go to `outputs/lab01/review-<pack>/`. The notebook does not overwrite
committed evidence in review mode.

The build contract is PLAN sections 6 and 7 (internal build note omitted):
both tracks, identical frozen contracts for base/tuned, paired 95% intervals,
realistic scores beside synthetic scores, sourced costs, raw error examples,
training telemetry and explicit deployment lineage. Both tracks must execute
locally, with live cloud receipts verified separately.

## Sources

- [Participant guide](../../docs/labs/lab01.md)
- [Track A provenance](../../data/packs/a-extract/README.md)
- [Track B provenance](../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
