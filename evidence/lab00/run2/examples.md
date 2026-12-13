# Paired examples

Examples are selected from the frozen paired results. They are illustrative, not a separate metric.

**Cross-serving pairing caveat. Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning.**

Base: gpt-oss-20b, AzureML registry asset version 10, Managed Compute. Tuned lineage: gpt-oss-20b, Managed Training ARM catalog version 11, Global Standard serverless. Untuned 20B Global Standard was rejected. The lead accepted Managed Compute baseline and serverless tuned hosting. Different serving runtimes and possible quantization differences prevent isolating the effect of training. [Pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure).

## Wins


| ID | Input | Base output | Tuned output | Gold |
|---|---|---|---|---|
| lab00-test-003 | Are there charges for receiving a SEPA transfer? | transfer_fee_charged | top_up_by_bank_transfer_charge | top_up_by_bank_transfer_charge |
| lab00-test-030 | i want to track the card you sent | card_delivery_estimate | card_arrival | card_arrival |
| lab00-test-031 | What happens if a merchant doesn&#x27;t accept a payment? | declined_card_payment | reverted_card_payment? | reverted_card_payment? |
| lab00-test-032 | How much am I charged to receive money? | receiving_money | top_up_by_bank_transfer_charge | top_up_by_bank_transfer_charge |
| lab00-test-053 | Please stop my purchase. | pending_card_payment | request_refund | request_refund |

## Regressed or unchanged


| ID | Input | Base output | Tuned output | Gold |
|---|---|---|---|---|
| lab00-test-001 | I&#x27;d like to make a new PIN selection. | change_pin | change_pin | change_pin |
| lab00-test-002 | How do I make contactless work | contactless_not_working | contactless_not_working | contactless_not_working |
## Sources

- [Workshop evidence contract](../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry is supporting evidence](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Cross-serving pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [base GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [base GPU deletion receipt](managed-base-deployment.json)
