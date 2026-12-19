# Lab 3D: claims and submission intake

Start with [lab03d.ipynb](lab03d.ipynb) or the
[participant guide](../../docs/labs/lab03d.md). The notebook uses the
repository `.venv` and runs an offline oracle by default. Cloud cells require
`RUN_LIVE = True` and verified deployment settings.

This lab reuses the Track B extractor and coder. Fixed code checks
completeness and prepares review tickets. The submission appetite guideline
stays prompted on an untuned model and is evaluated separately. It only
requests information or human review. Coverage, liability and payment are
outside the lab scope (internal build note omitted).

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest labs/lab03d_claims/tests -q
.\.venv\Scripts\python.exe -m labs.lab03_trackb.run score --lab 3d --run oracle --oracle
```

Read the [evidence index](../../evidence/lab03d/README.md) for measured runs
and source-reference limits. An oracle is not a model result. Keep base-only
runs provisional until the tuned comparison exists.

For tuned and mixed `score` commands, pass `--appetite-source-run base` to
reuse the exact saved base appetite calls. The runner checks source cases,
requests and deployment provenance. Keeping only the appetite deployment
fixed would allow new advisory samples to change the end-to-end comparison.
Run `base-repeat` without that option to measure fresh-sample variation and
appetite agreement separately. The [comparison step](../../docs/labs/lab03d.md#7-compare-the-base-and-tuned-extractor-and-coder)
shows both commands. The notebook's tuned cell sets the source option; its
base and repeat cells do not. All paid cells remain disabled by default.

## Sources

- [Participant guide](../../docs/labs/lab03d.md)
- [Facilitator notes](../../docs/facilitator/lab03cd-notes.md)
- Workshop plan (internal build note omitted)
