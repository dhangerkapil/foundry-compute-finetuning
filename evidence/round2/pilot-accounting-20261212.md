# T78 pilot accounting, 12 December 2026 UTC

Six successful pilots used **45,370,332 service-reported billed tokens**, estimated at **USD 163.33319520**. The separate trained-token count is 40,478,514. Explicit billing events replace earlier trained-token spending estimates for the same jobs. These are dated-rate estimates, not invoices ([receipts and source hashes](pilot-accounting-20261212.json)).

The rates are dated 10 December 2026: USD 3.60 per million training tokens, USD 0.07 per million input tokens, USD 0.30 per million output tokens and USD 0.30 per hosting hour. Service-tier billing still needs reconciliation ([rate card](../lab00/prices.json), [Azure pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).

| Pilot | Trained tokens | Billed tokens | Estimated USD |
|---|---:|---:|---:|
| [a-extract-e1-lr03](training/a-extract-e1-lr03/events.json) | 2,582,557 | 2,900,122 | 10.44043920 |
| [a-extract-e2-lr03](training/a-extract-e2-lr03/events.json) | 5,165,114 | 5,800,244 | 20.88087840 |
| [a-extract-e3-lr03](training/a-extract-e3-lr03/events.json) | 7,747,671 | 8,700,366 | 31.32131760 |
| [b-code-e1-lr03](training/b-code-e1-lr03/events.json) | 4,163,862 | 4,661,600 | 16.78176000 |
| [b-code-e2-lr03](training/b-code-e2-lr03/events.json) | 8,327,724 | 9,323,200 | 33.56352000 |
| [b-code-e3-lr03](training/b-code-e3-lr03/events.json) | 12,491,586 | 13,984,800 | 50.34528000 |

The earlier four-pilot total of USD 70.77313440 is superseded by **USD 79.42439520** for those same jobs. B2 and B3 are now included in the six-job total. Neither total is added to the old estimates or reservations.

Twelve completed inference configurations retain **USD 0.78922522**: USD 0.73290886 from reported usage and USD 0.05631636 retained for unknown usage. There are 21 saved error reservations and no pending dispatch reservation. Five confirmed-deleted deployments account for **USD 1.78974343** observed-lifetime hosting. The combined estimate and retained amount is **USD 165.91216385**. The A2 worker-loss interval is already inside its full lifetime ([accounting snapshot](pilot-accounting-20261212.json)).

The task reserve stays **USD 635**: training 400, inference 200 and hosting 35. The recorded project envelope remains USD 1,388.03 as the unchanged reserve calculation, with USD 111.97 to the recorded cap. This is not a fresh whole-project reconciliation: later T79/T82 operations and retention still need assignment to existing commitments. No allowance changes here ([allowance](allowance.json), [SPEND](../SPEND.md)).

If the predeclared validation trigger permits the A learning-rate 0.1 grid, epochs 1, 2 and 3 cost nominal USD 64.21573440, or conservative **USD 96.32360160**, using the frozen per-epoch estimate. Retaining USD 124.18446960 for the two final models at up to three epochs leaves USD 112.48233520 after known pilot training, and USD 16.15873360 after fallback. The fallback also needs USD 6 inference and USD 1.80 hosting reservations inside those categories ([frozen estimate](preparation-estimate.json)).

The live training ledger still retains USD 249.82199280 of original pilot estimates, leaving only USD 25.99353760 after the final models. A receipt-bound settlement is required before treating the difference as available. Preserve original reservations. This report does not release them or authorize training ([training reservations](training-reservations.json)).

Current USD 35 hosting cannot fund the Q38 eight-window scenario of USD 71.60 before fallback hosting. The prospective USD 80 amendment remains unapplied ([window forecast](managed-window-forecast.md)).

## Sources

- [Detailed accounting and source hashes](pilot-accounting-20261212.json).
- [Dated rate card](../lab00/prices.json) and [Azure pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/).
- [Current allowance](allowance.json), [frozen estimates](preparation-estimate.json) and [SPEND](../SPEND.md).
