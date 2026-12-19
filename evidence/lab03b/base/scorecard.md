# lab03b run `base` (measured)

Date: 2026-12-11. Extract deployment: `fsi-lab01-base-mc6b`. Code deployment: `fsi-lab01-base-mc6b`. Price routes: {"extract": "managed-compute", "code": "managed-compute"}.

> untuned gpt-oss-20b v10, Managed Compute, T6 window. Hosting = this lab's busy GPU time on the shared A100 (union of call start to call end) x USD 3.95 per GPU-hour, a marginal share; the full deployment lifetime is in evidence/SPEND.md (T6).

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 99 |
| Extract: JSON valid | 85.7% | 97.0% |
| Extract: all fields exact | 42.9% | 67.7% |
| Extract: critical fields exact | 42.9% | 69.7% |
| Code: accuracy | 71.4% | 81.8% |
| Code: invalid label | 0.0% | 1.0% |
| Ticket correct (end to end) | 28.6% | 56.6% |
| Gate rate (would go straight through) | 57.1% | 76.8% |
| Gate precision | 50.0% | 67.1% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 0.0% |
| Escalation-flag recall | n/a (0 gold flags) | 100.0% (5 gold flags) |
| Wrong tickets a reviewer must correct | 5 | 43 |
| Review minutes per case (from assumed minutes) | 7.0 | 7.0 |
| Manual-only minutes per case | 10.0 | 10.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | 1.96 | 1.96 |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | 7.00 | 7.00 |
| Manual-only cost per case (USD) | 10.00 | 10.00 |
| Latency p50 / p95 per call (s) | 5.5 / 16.4 | 5.5 / 18.2 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| message_type | 85.7% | 97.0% |
| sender_reference | 71.4% | 75.8% |
| related_reference | 71.4% | 74.7% |
| isin | 85.7% | 97.0% |
| quantity | 85.7% | 97.0% |
| settlement_date | 71.4% | 96.0% |
| trade_date | 85.7% | 96.0% |
| counterparty_bic | 71.4% | 94.9% |
| place_of_settlement | 71.4% | 91.9% |
| status | 85.7% | 97.0% |
| reason_text | 71.4% | 96.0% |
| settlement_amount | 85.7% | 97.0% |
| currency | 85.7% | 97.0% |

Assumptions: review minutes {"manual": 10.0, "review": 7.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
