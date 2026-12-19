# Lab 3C: complaints and regulatory notices

Start with [lab03c.ipynb](lab03c.ipynb) or the
[participant guide](../../docs/labs/lab03c.md). The notebook uses the
repository `.venv` and runs an offline oracle by default. Cloud cells require
`RUN_LIVE = True` and verified deployment settings.

This lab reuses the Track B extraction and coding prompts. Deterministic
rules add possible notice flags and preserve them through a simulated human
queue. A frozen simulated receipt envelope starts supported clock calculations;
missing receipt or applicability facts remain UNKNOWN. A model
cannot clear an existing escalation flag. See the
workflow scope (internal build note omitted).

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest labs/lab03c_complaints/tests -q
.\.venv\Scripts\python.exe -m labs.lab03_trackb.run score --lab 3c --run oracle --oracle
```

Read the [evidence index](../../evidence/lab03c/README.md) for measured runs
and limitations. An oracle is not model evidence, and a base-only run is
provisional until the tuned comparison exists.

## Sources

- [Participant guide and primary regulatory sources](../../docs/labs/lab03c.md#sources)
- [Facilitator notes](../../docs/facilitator/lab03cd-notes.md)
- Workshop plan (internal build note omitted)
