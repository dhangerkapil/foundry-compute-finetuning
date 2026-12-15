# Lab 6: optional training and tuning previews

Start with [the guide](../../docs/labs/lab06.md), then open
[the offline notebook](lab06_optional.ipynb). It makes no Azure requests.

The optional live driver adapts the public pinned `llm_judge_rl` recipe with
a fixed untuned open-weight sampler as judge. It uses the existing independent
watchdog and two explicit execution flags. Follow the complete
[facilitator instructions](../../docs/facilitator/lab06-notes.md).

Read [the dated status](../../evidence/v2/hc10/status.json) before describing a
live result. Validation telemetry is not an independent quality claim.
Frontier Tuning and bring-your-own weights have public-source talk tracks.

## Sources

- [Pinned public recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/llm_judge_rl)
- [Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview)
