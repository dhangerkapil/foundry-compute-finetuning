# T79 main2 serving-parity diagnosis: pre-registration (calibration split only)

Status: FINAL. Committed before the first call. Lead decision Q104,
14 December 2026. Nothing below changes after the first call.

## Why

The deployed main2 model returned no answer on 39 of the 40 frozen test
tasks. It spent all 16,000 completion tokens on reasoning and ended with
`finish_reason` `length` ([diagnosis](../deployed-diagnosis.json)). The early
answers of the approved post-hoc rescoring at reasoning effort `medium`
(BuildCoordinator job J1485, Q103) show the same failure. Two settings differ between
training and the scoring harness. The RFT upload turned the system message
into a `developer` message ([preparation](../preparation.json), `transform`),
and the scoring harness sends role `system`. The job sampled at effort
`medium`. The service sampler's own token limit is not reported, so it is
UNVERIFIED.

## What is fixed

| Item | Value |
|---|---|
| Model | main2's final-step model, `fine_tuned_model` in [collect.json](../collect.json) |
| Deployment | one short-lived Global Standard deployment `fsi-lab04-tuned-79m2c`, capacity 10, tagged `workshop=fsi-ft`, owner T79, delete-by 2 hours after creation, deleted in the same run |
| Split | calibration only: `data/packs/mai-code-repair-r2/validation.jsonl`, SHA-256 `2978d7166fbb3a4c580cf345a575532778b9c42901e5e08216d602552e60683b`, its first 5 rows in file order. No test or sealed item is read |
| Grid | message role `system` or `developer` (the system message's role only; the user message is unchanged), times reasoning effort `medium` or `low`: 4 cells, one call per task per cell, 20 calls |
| Held fixed | `max_completion_tokens` 16,000, no temperature or other parameter, the same messages |
| Comparison cell | `system` / `medium`, the setting J1485 scores the test tasks with |
| Recorded per call | `finish_reason`, reasoning tokens, completion tokens, answer length, and the grader's outcome |
| Code | [`calibration_parity.py`](../../../../../labs/lab04/r2/calibration_parity.py) (`decide`) |

## Decision rule

1. A call **finishes with content** when `finish_reason` is `stop` and the
   answer text is not empty. An answer cut off at the token limit does not
   count.
2. A candidate cell (`developer`/`medium`, `developer`/`low` or
   `system`/`low`) **wins** only if at least 4 of its 5 calls finish with
   content and the comparison cell manages at most 1 of 5.
3. If more than one cell wins, the one with the most calls that finish with
   content wins. A tie goes to the first in this fixed order:
   `developer`/`medium`, `developer`/`low`, `system`/`low`.
4. Whether the calibration repairs pass is recorded but decides nothing.
5. **No winner:** stop. The deployed gap is reported as an open
   serving-parity issue (option D in Q104).
6. **A winner:** exactly one more labelled post-hoc parity rescoring of the
   40 frozen test tasks with the winning setting. It is reported beside the
   rule-6 deployed score and J1485, never in their place. No further
   iteration on the test set follows, whatever it shows.
7. The primary pre-registered result does not change: the service's paired
   Step 0 against final-step comparison, no significant difference
   ([pre-registration](../../main1-preregistration.md), rule 5).
8. Every call and every run is reported.
