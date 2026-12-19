# lab03a run `base-mc6c` (measured)

Date: 2026-12-11. Extract deployment: `fsi-lab01-base-mc6c`. Code deployment: `fsi-lab01-base-mc6c`. Price routes: {"extract": "managed-compute", "code": "managed-compute"}.

> untuned gpt-oss-20b v10, Managed Compute, T6 mc6c window; repeat of base, not the T8 before. Hosting = this lab's busy GPU time on the shared A100 (union of call start to call end) x USD 3.95 per GPU-hour, a marginal share; the full deployment lifetime is in evidence/SPEND.md (T6).

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 102 |
| Extract: JSON valid | 100.0% | 100.0% |
| Extract: all fields exact | 42.9% | 47.1% |
| Extract: critical fields exact | 71.4% | 72.5% |
| Code: accuracy | 85.7% | 76.5% |
| Code: invalid label | 0.0% | 1.0% |
| Ticket correct (end to end) | 57.1% | 54.9% |
| Gate rate (would go straight through) | 57.1% | 64.7% |
| Gate precision | 50.0% | 74.2% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 0.0% |
| Escalation-flag recall | 100.0% (4 gold flags) | 100.0% (10 gold flags) |
| Wrong tickets a reviewer must correct | 3 | 46 |
| Review minutes per case (from assumed minutes) | 8.0 | 8.0 |
| Manual-only minutes per case | 12.0 | 12.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | 1.30 | 1.30 |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | 8.00 | 8.00 |
| Manual-only cost per case (USD) | 12.00 | 12.00 |
| Latency p50 / p95 per call (s) | 4.4 / 10.0 | 4.8 / 10.5 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| cardholder_name | 100.0% | 100.0% |
| card_last4 | 100.0% | 100.0% |
| transaction_date | 100.0% | 98.0% |
| posting_date | 100.0% | 100.0% |
| amount | 100.0% | 100.0% |
| currency | 71.4% | 100.0% |
| merchant_name | 71.4% | 93.1% |
| notice_date | 100.0% | 98.0% |
| card_rail | 100.0% | 100.0% |
| claimed_issue | 100.0% | 80.4% |
| merchant_response | 71.4% | 69.6% |
| refund_amount | 100.0% | 96.1% |

Assumptions: review minutes {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
