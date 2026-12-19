# Optional Lab 6 evidence

The 15 December 2026 integration completed. It produced **no nonzero learning
signal** and makes **no quality claim**. This mechanics-only scope is the
explicit Q157/F908 exception to the full quality evidence pack.

## Observed result

The [run receipt](live1/summary.json) records 28 sampling calls: 14 policy
summaries and 14 judgments from the fixed untuned base checkpoint. Both
optimizer calls succeeded. All 14 summaries contained 179 to 251 words,
exceeding the fixed 175-word cap. Every eligibility-adjusted reward was zero,
so both updates had zero advantages and gradient norms. All three complete
two-item validation points tied at zero, retaining the base checkpoint.
This is **selection telemetry, not a quality result**. The run does not
demonstrate learned weight change. [Interpretation](live1/interpretation.json)

The model loop took 274.36 seconds. Its worker log reported a final completion
feed acknowledgement timeout, but the worker exited successfully and saved
the final training checkpoint. The later server metadata lists all four
checkpoints as completed. The warning is retained in the interpretation
receipt; no operation was replayed because of it.

## Cleanup and cost

The [independent guard](live1/independent-unload.json) observed terminal unload
at 20:25:59 UTC. The [deletion receipt](live1/deletion.json) contains the
terminal session and four checkpoint records archived before DELETE returned
200; subsequent session and checkpoint-scope GETs both returned 404 at
20:29:55 UTC. No serving deployment was created. The archive contains sampled
outputs and checkpoint metadata, not downloaded model weights. The remote
checkpoints cannot be served or resumed.

USD 5 is the planning estimate for this operation, not billed cost. Billing
is unverified. See the [dated status](status.json), [spend record](../../SPEND.md)
and [resource record](../../RESOURCES.md).

## Access and provenance

Frontier Tuning remains a public-source talk track: sign-up was submitted,
but approval is not confirmed. Fireworks checkpoint-serving consent was not
granted and no Fireworks deployment was attempted. The bring-your-own weights
talk track distinguishes the documented Managed Compute adapter provenance
restriction from the supported Fireworks import route. [Status](status.json)

The [public-source checks](public-sources.json) record HTTP 200 responses and
claim checks. [Preflight](preflight.json) used the pinned public recipe and
made zero Azure requests. [Archive manifest](live1/manifest.json) binds the
source and published files and lists the omitted local absolute path.

## Sources

The [verification receipt](verification.json) records nine passing tests,
the executed offline notebook, resolved local links, confidentiality scans,
the site build and inspected browser screenshots.

- [Pinned public llm_judge_rl recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/llm_judge_rl)
- [Participant guide and public talk tracks](../../../docs/labs/lab06.md)
- [Dated access and run status](status.json)
- [Live receipts](live1/manifest.json)
