# Lab 3C priced step decisions

Evidence run: `tuned`. A paired difference describes these runs only, subject to their serving qualification.

Amounts below are USD per 1,000 workflow cases, shown as synthetic test / realistic stand-ins. The decision uses the common 10,000-cases/day, 24-hour-retention scenario in [cost and latency](cost_latency.md). Historical base-lifetime and tuned busy-window allocations are reported separately and do not drive these prices. Review labour is assumed; training amortisation is excluded.

| Step | Decision | Price | Evidence required |
|---|---|---|---|
| Ingest | Keep deterministic validation | USD 0 model calls; CPU/storage unpriced | Frozen manifests and case IDs are validated before scoring |
| Extract | Synthetic: improvement; realistic: no significant difference. Keep the untuned base model for this PoC; the realistic evidence does not establish a gain | Base USD 4.7400 / USD 4.7400; selected tuned USD 0.9403 / USD 1.0178 | Compare all-field and critical-field exact match, plus quotes or page references |
| Rules | Keep deterministic rules and conservative review | USD 0 model calls; CPU unpriced | Model output cannot authorize an outcome or remove an ingress flag |
| Code | Synthetic: no significant difference; realistic: no significant difference. Keep the untuned base model for this PoC; the realistic evidence does not establish a gain; evaluate label-definition retrieval on validation data | Base USD 4.7400 / USD 4.7400; selected tuned USD 1.0350 / USD 1.0503 | Review invalid labels, class errors and whole-ticket accuracy |
| Route/review | Keep the simulated human queue | USD 8,000.0000 / USD 8,000.0000 assumed labour/1,000 cases | No actual messages, claim outcomes, credit outcomes or payments are sent |

## Repeatability beside the step prices

The repeat uses the same untuned deployments with fresh calls. Its interval measures run-to-run variation, not a tuning benefit. Compare it with any later tuned result before a priced decision; neither interval alone establishes a causal fine-tuning gain.

| Split | Step | Selected model cost/1,000 cases | Repeat minus base | Repeat paired 95% CI |
|---|---|---:|---:|---|
| test | extract | USD 0.9403 | +0.0000 | [+0.0000, +0.0000] |
| test | code | USD 1.0350 | +0.0222 | [-0.0556, +0.1000] |
| realistic | extract | USD 1.0178 | -0.1667 | [-0.5000, +0.0000] |
| realistic | code | USD 1.0503 | +0.3333 | [+0.0000, +0.6667] |

Repeat receipts: [base](base/manifest.json) and [base-repeat](base-repeat/manifest.json).


**MVP gate:** stop automatic acceptance if the fixed precision target is not demonstrated, if any escalation flag is missed or if an outcome is proposed. Obtain subject-matter-expert gold data and measured review effort before an investment decision. A correct result can be to keep prompting.

## Sources

- [Scored manifest](tuned/manifest.json)
- [Per-case snapshots](tuned/cases.jsonl)
- [Frozen data provenance](../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../docs/labs/lab03c.md)
- [Dated price evidence](../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
