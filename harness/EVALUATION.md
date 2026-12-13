# Evaluation and evidence API

The shared harness implements the workshop evidence contract (internal build note omitted). Every run saves input IDs, inputs, gold answers, predictions, model identity, a hash of the frozen input records, a hash of the prompt, inference options, latency and token counts. A hash detects accidental changes; it does not certify provenance.

## Saved evaluation results

`run_evaluation(settings, deployment, records, prompt, *, model_id, model_version, ...)` takes records in this form:

```json
{"id": "case-01", "input": "The text to classify", "gold": "card"}
```

Set `kind="classification"` with `labels=[...]`, `kind="extraction"` with optional flattened `fields=[...]`, or `kind="code"`. Code records also need a `tests` string containing Python assertions. Gold and tests are never sent to the chat endpoint. Inference concurrency is limited to the `concurrency` argument, between 1 and 32. Results stay in input order. A failed chat request aborts evaluation, so the report cannot silently score only successful responses.

For a tuned run, record both `base_model_id` and `base_model_version` in addition to the tuned `model_id` and `model_version`. Evidence generation verifies that these identify the exact base run. It also checks identical inputs, prompts, label/field definitions and inference options. These are checks on the supplied metadata; the live deployment's lineage should also be verified in the lab's receipts.

The default evaluator shares one SDK client and token provider across the run,
then closes it after all workers finish. Latency is elapsed request time, including
any token refresh and SDK retry. A cold first request may therefore be slower.
The custom `chat_fn` hook remains responsible for its own client lifecycle.

Record `dataset_type` explicitly as `benchmark`, `synthetic`, or `realistic`. Base and tuned results must have the same marker. A nonfixture evidence pack rejects missing or unspecified provenance, and a synthetic result needs the paired realistic result. The marker is a declaration by the dataset author, not an automated provenance certification.

## Metrics

- Classification reports accuracy, macro-F1 over the declared label set, invalid-label rate and recall per class. Invalid labels count as errors. A class absent from a sample has recall and F1 zero, keeping the macro denominator fixed during resampling.
- Extraction compares exact JSON field/value pairs. A wrong known value counts as both a false positive and a false negative. `UNKNOWN` and `null` make no factual assertion. Missing keys still fail exact match. Non-object JSON, duplicate keys and nonfinite JSON numbers are invalid. Unknown schema keys lower precision. Invented-field rate counts filled values where gold has no known value, divided by all filled values. Nested object fields use dotted names; arrays are compared as whole ordered values.
- Code evaluation reports pass@1: the fraction of first responses that pass all authored assertions. Rejected source and timeouts count as failures.
- Latency reports p50 and p95 by linear interpolation. Token totals count observed usage; missing usage makes the cost estimate unavailable.

## Abstention and a fixed precision target

Select the confidence threshold on a separate calibration split, then freeze it before evaluating the test set. `calibrate_threshold(gold, predictions, confidences, labels=frozen_labels, target_precision=.99)` chooses the greatest observed calibration coverage that meets the target, respecting tied confidence values. The required `labels` list must match the test label set, including labels absent from calibration gold. Invalid labels are never accepted in either calibration or test scoring. It returns `None` when no threshold qualifies. This is an empirical calibration rule, not a guarantee of future precision.

Pass this metadata as the optional `abstention` argument to `run_evaluation`:

```json
{
  "threshold": 0.95,
  "target_precision": 0.99,
  "calibration_sha256": "<SHA-256 of the separate calibration records>",
  "calibration_n": 100
}
```

For this mode, the fixed prompt must request JSON such as `{"label":"card","confidence":0.98}`. Malformed output is an invalid label and cannot be accepted. Base and tuned models may use different thresholds selected on the same calibration data and precision target. Each model keeps its threshold unchanged on the main and realistic sets. The report preserves the threshold and calibration provenance, shows the observed accepted share and precision, and explicitly reports whether the precision target was met. A failed target does not establish accepted coverage at that target.

## Code runner limits

The local runner supports workshop-authored pure functions and assertion tests. It starts an isolated Python subprocess with a temporary working directory, no inherited credentials, a timeout, restricted builtins, an allowlist of public attributes and read-only sanitized module exports. It supports selected math, decimal, date, regex, collections and statistics functions. Classes, private attributes, frame access, arbitrary imports, filesystem functions and subprocess functions are rejected. Binding a builtin name such as `all` or `len` is also rejected, so candidate definitions, assignments, arguments and import aliases cannot replace the builtins used by authored tests. Imported module exports cannot be replaced or deleted to alter the tests. These limits are enforced in this harness in addition to [Python subprocess timeouts](https://docs.python.org/3/library/subprocess.html).

The local runner is not an OS security boundary for arbitrary hostile code. POSIX gets CPU and address-space limits; Windows gets the timeout but no memory cap. Use a disposable VM or container without credentials or network for adversarial code. The harness does not claim that a Python allowlist is a general security sandbox.

## Costs

`harness/prices.json` contains the rate-card schema. Live rates start as `null`, with status `UNVERIFIED`; the harness never substitutes zero for an unknown price. Supply dated rates for the selected model, region, deployment type and contract from the applicable [Microsoft Foundry cost source](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management). Fixture rates are authored arithmetic inputs, not Microsoft prices.

Cost per 1,000 items is `1000 * (observed token cost / evaluated items + hosting cost / amortization items)`. Break-even is `(training cost + extra hosting cost over the stated window) / token saving per item`. With no positive saving or incomplete prices, it is unavailable. The calculation excludes review labour and quality differences.

## Evidence pack

```powershell
python -m fsi_ft evidence --config harness/tests/fixtures/evidence/config.json --output evidence/fixture
```

The config supplies saved `base` and `tuned` results, optional `comparators`, a `realistic` pair, recorded `training` telemetry and job metadata. Paths resolve relative to the config file. See the [authored fixture](tests/fixtures/evidence/README.md) for a complete example.

The generator recomputes every metric and confidence interval from saved outputs. Main and realistic sets must have distinct inputs. Both sets use the same model versions, prompts, inference options and scoring definitions. A synthetic live result requires a realistic result beside it. The fixture mode labels every artifact and makes no model-quality claim. If fewer than five wins or two unchanged/regressed cases exist, the examples report says so rather than inventing cases. Missing training telemetry creates an explicitly unavailable chart.

Paired bootstrap intervals resample the same item positions in both runs. They use 95% percentile bounds, with a fixed seed and the resample count in the manifest. An interval including zero yields `no significant difference`. These intervals assume independent items and are exploratory across multiple metrics; they are not adjusted for multiple comparisons. Use a grouped analysis for related documents or repeated templates. Training loss is supporting telemetry, not held-out quality evidence, as in the [reference RFT notebook](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown).

## Sources

- Workshop evidence contract (internal build note omitted)
- [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Reference RFT notebook at the pinned commit](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
