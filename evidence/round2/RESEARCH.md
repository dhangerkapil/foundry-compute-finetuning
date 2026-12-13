# Round 2: final-answer reliability research

Checked 12 December 2026 UTC for T78. This is a source review and a description of earlier diagnostics. It is not a model-selection result. Round-2 request settings and training settings must be chosen from the new validation split only. The frozen test, realistic and sealed-v2 sets do not select settings.

## What the current guidance says

The Microsoft Learn SFT guide, updated 24 November 2026, says: "Include the prompt and the desired assistant response in each example." Its example places the target in ordinary assistant `content` inside `messages`. It does not document a gpt-oss-specific `channel`, `reasoning` or `reasoning_content` field for Managed Training SFT records. Support for such an additional field is **UNVERIFIED**. Do not assume that a local validator accepting an extra field means that the service trains on it. [SFT data preparation](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/fine-tuning#prepare-your-data).

The SFT request schema lists `batch_size`, `learning_rate_multiplier` and `n_epochs` under `FineTuneSupervisedHyperparameters`. The separate `reasoning_effort` training hyperparameter is documented under `FineTuneReinforcementHyperparameters`. An RFT setting is not evidence that the same setting works for SFT. [Fine-tuning API schema](https://learn.microsoft.com/en-us/rest/api/microsoft-foundry/azureopenai/fine-tuning).

The model catalog lists reasoning, Chat Completions and structured outputs for gpt-oss. These are model capabilities. They do not establish that every fine-tuned deployment reliably emits a final answer. [gpt-oss capabilities](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss).

The general reasoning guide says that output limits "cover reasoning tokens, visible output tokens, and formatting tokens." A short final answer can therefore need more output budget than its visible length suggests. This describes a possible length-limit failure. It does not explain a response with empty final content and a normal `stop` reason. The guide also says supported effort values vary by model. [Reasoning cost controls](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning#control-costs), [reasoning effort](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning#reasoning-effort).

The upstream Harmony guide states: "The `final` channel will contain the answer to your user's request." It documents `low`, `medium` and `high` reasoning levels. Its advice to API users is that the inference provider handles Harmony formatting. It is not a direction to insert literal Harmony special tokens into the text of Managed Training records. [OpenAI Harmony guide](https://cookbook.openai.com/articles/openai-harmony).

The pinned Microsoft Foundry reference renderer maps ordinary assistant text to `final`, thinking parts to `analysis`, and terminates the last assistant training target with the return token. Its OpenAI adapter maps thinking to `reasoning_content`, leaving final text in `content`. This is source evidence for the **Programmed Training renderer**. The Managed Training service's internal renderer is **UNVERIFIED**. [Pinned gpt-oss renderer](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/renderers/gpt_oss.py#L449).

## What the existing code and earlier diagnostics establish

The [shared chat client](../../harness/fsi_ft/clients.py) uses only `message.content` as the final output and keeps reasoning in separate diagnostics. The [pattern evaluator](../../labs/lab01/evaluate.py) does the same. This separation is intentional: reasoning is not a replacement prediction. Round 1 used a 4,096-token completion cap for the pattern packs and did not explicitly set reasoning effort. Those old request contracts stay unchanged.

The earlier [Lab 0 diagnostic summary](../lab00/diagnosis/summary.json) records the following returned-response counts on its previously selected set of 44 problematic items. These are descriptive historical observations, **not round-2 validation results or independent holdout evidence**. Their SDK transport retries were not individually recorded, as the original summary explains.

| Earlier diagnostic | Returned responses | Empty final content | Invalid final output |
|---|---:|---:|---:|
| Original settings | 44 | 9 | 10 |
| `reasoning_effort=low` | 44 | 15 | 19 |
| Strict JSON schema | 44 | 17 | 17 |

All 44 low-effort responses ended with `stop`. The same summary records an HTTP 400 for `reasoning_effort=none`, with the error `Harmony does not support reasoning_effort='none'`. Low effort, strict JSON and disabled reasoning are therefore not established repairs. Increasing a token cap is also not established as a repair for the observed normal-stop omissions. The underlying training-versus-serving cause remains **UNVERIFIED**. [Original diagnostic summary and limitations](../lab00/diagnosis/summary.json).

## Round-2 measurement contract

The new [validation inference runner](../../labs/round2/infer.py) sends the frozen system and user messages with explicit supported effort and a recorded completion cap. Each independent sample has at most one dispatch, SDK retries are disabled, and empty or failed answers remain in the denominator. A pending dispatch with no saved response requires reconciliation before it can proceed. It cannot silently generate another answer. All responses are saved before scoring.

Only the first final answer is scored for task quality. A separately recorded second sample can supply an agreement signal without looking at gold. It is not an output retry. The scorer requires two distinct sample identifiers and rejects reuse of one reported service request identifier. [Round-2 scorer](../../labs/round2/evaluate.py).

The acceptance target is an observed empty-or-invalid output rate below 1% on all 200 validation items per pack, so at most one invalid item is allowed. This is an empirical threshold, not a guarantee about the true failure rate; the report also gives a 95% interval. No source review or configuration change alone establishes that this target has been met. [T78 scoring implementation](../../labs/round2/evaluate.py).

## Sources

- [Microsoft Learn: supervised fine-tuning](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/fine-tuning).
- [Microsoft Learn: fine-tuning API](https://learn.microsoft.com/en-us/rest/api/microsoft-foundry/azureopenai/fine-tuning).
- [Microsoft Learn: gpt-oss capabilities](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss).
- [Microsoft Learn: reasoning](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning).
- [OpenAI: Harmony format](https://cookbook.openai.com/articles/openai-harmony).
- [Microsoft Foundry reference, pinned gpt-oss renderer](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/renderers/gpt_oss.py).
- [Repository: earlier diagnostic summary](../lab00/diagnosis/summary.json).
