# Model-lane preparation and calibration evidence

## Learn

The baseline calibration completed 3,600 observations and the separate frontier
reference completed 1,500. Banking77 and B-code have valid headroom. Extraction
stops above the frozen 90 percent threshold; A-code is inadmissible because one
answer was empty. No adapter or final improvement is claimed. Read the
[calibration results](CALIBRATION.md), [seven slot outcomes](gates.md) and
[descriptive reference ledger](reference-ledger.md).

The calibration target was confirmed absent at 01:30:54 UTC on 15 December,
before its deadline ([lifecycle summary](calibration-summary.json)). The first
numeric-template create was refused before any resource or model call; its
executed estimate remains USD 0 ([refusal receipt](numeric-template-refusal.json)).

The four packet-development contracts were frozen before model evaluation.
Their generated README and provenance retain the original draft-stage wording;
the subsequent adoption is recorded in [preparation.json](preparation.json).
Optimizer, training, validation and sealed-final bytes remain unchanged.

| Pack | Development cases | Planned R0 repeats |
|---|---:|---:|
| Banking77 | 300 | 2 |
| Track A extraction | 300 | 2 |
| Track B extraction | 300 | 2 |
| Track A coding | 300 | 3 |
| Track B coding | 300 | 3 |

The service requires the template's `latest` label and refuses a numeric template
URI. The successor records **observed template resolution at create and
readiness**, with version and payload checks. The target echoes the label, so
its applied numeric template version is unreported. These observations cannot
enforce a template pin. The base model is independently pinned to version 7.
Final comparisons must rerun the baseline and selected rungs on the same final
target ([refusal](numeric-template-refusal.json), [earlier serving receipt](../hc2/lifecycle.json)).

The [R1 execution preparation](r1-preparation.json) includes a schedule for both
eligible packs and 40 passing offline checks, including the real gate engine.
Live prompt search, training, final-target comparisons and the once-only sealed
evaluation remain pending. Preparation is not evidence of an adapter or a gain.

The [frontier result](frontier-summary.json) retains one failed request with
missing usage. The [native-grader probe](grader-service-probe.json) passed all
15 primary-resource checks and 14 of 15 secondary checks; one timeout remains
unknown, so the overall probe is incomplete. No training was submitted.
The [verified historical Decision binding](decision-reference-verified.json)
reproduces 247/300 correct, and a GET-only catalog check confirms version `1`.
It is a **HISTORICAL comparator, captured 10 Dec 2026, Choice API**. Its API and
settings differ from target Chat Completions; historical latency and cost are
not comparable for G5. It never authorizes a gate or training.

## Do

### 1. Trace a slot outcome

**Do this:** Open the [gate outcomes](gates.md) and run the saved-ledger command
in that page's hands-on step.

**You should see:** A retained G1 result or an explicit invalidity disposition.

**What just happened:** You connected the measurement to its admission decision.

**If it goes wrong:** Restore the saved evidence before interpreting a missing
gate. A missing result is never a pass.

## Sources

- [Data and preparation record](preparation.json).
- [Numeric-template refusal](numeric-template-refusal.json).
- [Registry template observations](../hc1/templates.json).
- [Earlier target behavior](../hc2/lifecycle.json).
- [Completed calibration](calibration-summary.json).
- [Verified historical comparator](decision-reference-verified.json).
- [Native-grader service result](grader-service-probe.json).
