# Cost and latency

FIXTURE ONLY. Rates and latencies are illustrative.

| Run | Input tokens | Output tokens | p50 seconds | p95 seconds | USD / 1,000 items including amortised hosting |
|---|---:|---:|---:|---:|---:|
| base | 600 | 24 | 0.2825 | 0.3567 | 0.0540 |
| comparator_1 | 600 | 24 | 0.2825 | 0.3567 | 0.0540 |
| tuned | 360 | 24 | 0.2525 | 0.3267 | 0.0350 |

## Rate assumptions

base rate source: [harness/tests/fixtures/evidence/README.md](../../harness/tests/fixtures/evidence/README.md); as of 2026-12-10. Rate status: illustrative fixture, not a live price. Hosting hours: 0; amortisation items: 10000.

comparator_1 rate source: [harness/tests/fixtures/evidence/README.md](../../harness/tests/fixtures/evidence/README.md); as of 2026-12-10. Rate status: illustrative fixture, not a live price. Hosting hours: 0; amortisation items: 10000.

tuned rate source: [harness/tests/fixtures/evidence/README.md](../../harness/tests/fixtures/evidence/README.md); as of 2026-12-10. Rate status: illustrative fixture, not a live price. Hosting hours: 1; amortisation items: 10000.

Break-even volume: 1500 items.
Break-even uses (training cost + extra hosting over the stated time window) / token saving per item. It assumes the measured average token use remains constant. Review labour and quality costs are excluded.
## Sources

- Workshop evidence contract (internal build note omitted)
- [Training telemetry is supporting evidence](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
