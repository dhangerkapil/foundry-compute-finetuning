# Lab 0: missing final answers

The new responses reproduce an intermittent output failure: the tuned endpoint
sometimes returns a normal `stop` with no final content. Eight of the nine empty
answers contain separate reasoning text. One contains neither. The original
44 failures cannot all be attributed to this mechanism with certainty because
run 1 did not save these response fields. The underlying training-versus-serving
cause remains **UNVERIFIED** ([summary](summary.json), [run 1 failures](../output-failures.json)).

## What was measured

Each diagnostic uses exactly the 44 IDs whose original tuned outputs were
invalid. The frozen prompt and test records are unchanged. These selected
responses diagnose format; they are not a new accuracy benchmark. No diagnostic
accuracy was used to select a correction ([reproduction code](../../../labs/lab00/diagnose_outputs.py)).

| Settings | Responses | Empty final answers | Invalid final answers | Finish reasons |
|---|---:|---:|---:|---|
| Original: maximum completion tokens 2048 | 44 | 9 | 10 | 44 stop |
| Original plus low reasoning effort | 44 | 15 | 19 | 44 stop |
| Original plus strict JSON label schema | 44 | 17 | 17 | 43 stop; 1 length |

Sources: [original responses](original-settings-responses.json),
[low-effort responses](low-settings-responses.json),
[schema responses](schema-settings-responses.json).

The nine empty original-setting responses used 26 to 318 completion tokens,
below the 2048 limit, and reported no refusal. For example, `lab00-test-001`
returned `content: null`, a separate reasoning field mentioning `change_pin`,
26 completion tokens and `finish_reason: stop`. The service response itself
lacked a final answer. This was not a final answer discarded by our parser.
The schema diagnostic did include one length-limited answer; that is a separate
observed failure ([full capture](original-settings-responses.json), [summary](summary.json)).

Disabling reasoning was also tried. The service returned HTTP 400:
`Harmony does not support reasoning_effort='none'`. It is not used in run 2
([error receipt](none-settings-error.json)).

The raw captures retain content, separate reasoning when returned, refusal,
finish reason and usage, including null or missing detail fields. Connection
identifiers are sanitized. A missing reasoning-token breakdown remains missing.
These three 44-item diagnostic captures used SDK retries (`max_retries=2`)
that were not logged. Hidden resampling after a transport or service parser
error cannot be ruled out, so these counts describe returned responses
([capture code](../../../labs/lab00/diagnose_outputs.py), [historical limit](summary.json)).
The reference renderer treats analysis and final as different channels; it is
not evidence that this deployment uses that exact implementation
([pinned channel parser](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/renderers/gpt_oss.py#L759)).

## Correction and its limit

The later audited all-300 comparison captures both models with SDK retries
disabled. It shows that separate reasoning alone is not a sufficient explanation:
every base response includes reasoning, and 300 of its 301 attempts return valid
final labels. In the tuned capture, the common failure is missing final content
despite separate reasoning. One response has neither channel, so that separate
loss path remains **UNVERIFIED** ([full cross-tabs](../run-comparison.json)).

| First-attempt final state | Base: reasoning present / absent | Tuned: reasoning present / absent |
|---|---:|---:|
| Valid label | 299 / 0 | 248 / 0 |
| Empty final | 0 / 0 | 47 / 1 |
| Other invalid text or label | 1 / 0 | 2 / 2 |

Across all attempts, tuned returned 300 valid labels, 63 empty answers (62 with
reasoning), and nine other invalid outputs. Base returned 300 valid labels and
one other invalid output. Tuned completion-token medians were 69 for valid,
41 for empty and 165 for other invalid responses; base medians were 108 for
valid and 154 for its one invalid response. Base reported 301 normal stops;
tuned reported 368 normal stops and four length limits. Do not generalize the
original nine normal-stop failures into a claim that no later attempt hit a
token limit ([all-attempt summary](../run-comparison.json),
[base capture](../run2/base-responses.json.gz), [tuned capture](../run2/tuned-responses.json.gz)).

Run 2 keeps the original request options and prompt. The harness validates the
final answer against the frozen label list and permits at most five identical
attempts. It accepts the first valid label even when wrong. It never extracts a
label from reasoning or retries a valid but incorrect answer. Both models use
the same policy on all 300 items, with every completed model call included in
usage and latency totals. Residual invalid answers remain failures
([frozen policy](../run2/policy.json), [runner](../../../labs/lab00/evaluate_run2.py)).

This is an output reliability workaround, not a repair to the trained model or
the service. Run 2 measures a different evaluation protocol, not a corrected copy
of run 1. Its first-attempt results are reported separately so that repeated
sampling is visible. The original one-shot evidence remains unchanged
([run 1](../run1/README.md)).

Always inspect empty and invalid outputs before concluding that fine-tuning
helped or hurt. Keep them in the denominator, account for retries, and re-score
both models under the same policy. The comparison still spans different serving
routes; weight identity, runtime and quantization equivalence remain unverified
([original pairing caveat](../manifest.json)).

Reproduce the diagnostic summary without cloud calls:

```powershell
.venv\Scripts\python.exe -m labs.lab00.summarize_run2 --diagnosis-only
```

## Sources

- [Audited full-sample comparison](../run-comparison.json)
- [Diagnostic summary and response hashes](summary.json)
- [Original response capture](original-settings-responses.json)
- [Low-effort capture](low-settings-responses.json), [schema capture](schema-settings-responses.json), [unsupported setting](none-settings-error.json)
- [Pinned GPT-OSS renderer](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/renderers/gpt_oss.py#L759)
- [Frozen correction policy](../run2/policy.json)
