# lab03a run `base` (measured)

Date: 2026-12-11. Extract deployment: `fsi-lab01-base-mc6b`. Code deployment: `fsi-lab01-base-mc6b`. Price routes: {"extract": "managed-compute", "code": "managed-compute"}.

> untuned gpt-oss-20b v10, Managed Compute, T6 window. Hosting = this lab's busy GPU time on the shared A100 (union of call start to call end) x USD 3.95 per GPU-hour, a marginal share; the full deployment lifetime is in evidence/SPEND.md (T6).

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 102 |
| Extract: JSON valid | 100.0% | 100.0% |
| Extract: all fields exact | 28.6% | 51.0% |
| Extract: critical fields exact | 57.1% | 80.4% |
| Code: accuracy | 85.7% | 76.5% |
| Code: invalid label | 0.0% | 0.0% |
| Ticket correct (end to end) | 57.1% | 56.9% |
| Gate rate (would go straight through) | 57.1% | 59.8% |
| Gate precision | 50.0% | 80.3% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 0.0% |
| Escalation-flag recall | 100.0% (4 gold flags) | 100.0% (10 gold flags) |
| Wrong tickets a reviewer must correct | 3 | 44 |
| Review minutes per case (from assumed minutes) | 8.0 | 8.0 |
| Manual-only minutes per case | 12.0 | 12.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | 1.70 | 1.70 |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | 8.00 | 8.00 |
| Manual-only cost per case (USD) | 12.00 | 12.00 |
| Latency p50 / p95 per call (s) | 5.0 / 10.7 | 4.2 / 22.9 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| cardholder_name | 100.0% | 99.0% |
| card_last4 | 100.0% | 100.0% |
| transaction_date | 100.0% | 99.0% |
| posting_date | 100.0% | 100.0% |
| amount | 100.0% | 100.0% |
| currency | 42.9% | 100.0% |
| merchant_name | 57.1% | 99.0% |
| notice_date | 100.0% | 97.1% |
| card_rail | 100.0% | 100.0% |
| claimed_issue | 100.0% | 83.3% |
| merchant_response | 100.0% | 67.6% |
| refund_amount | 85.7% | 97.1% |

Assumptions: review minutes {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
