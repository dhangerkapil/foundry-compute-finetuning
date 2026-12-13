# lab03a run `oracle` (offline rules check)

Date: 2026-12-11. Extract deployment: `oracle-extract`. Code deployment: `oracle-code`. Price routes: null.

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 102 |
| Extract: JSON valid | 100.0% | 100.0% |
| Extract: all fields exact | 100.0% | 100.0% |
| Extract: critical fields exact | 100.0% | 100.0% |
| Code: accuracy | 100.0% | 100.0% |
| Code: invalid label | 0.0% | 0.0% |
| Ticket correct (end to end) | 100.0% | 100.0% |
| Gate rate (would go straight through) | 57.1% | 89.2% |
| Gate precision | 100.0% | 100.0% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 89.2% |
| Escalation-flag recall | 100.0% (4 gold flags) | 100.0% (10 gold flags) |
| Wrong tickets a reviewer must correct | 0 | 0 |
| Review minutes per case (from assumed minutes) | 8.0 | 2.6 |
| Manual-only minutes per case | 12.0 | 12.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | n/a (no price route given) | n/a (no price route given) |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | n/a (no price route given) | n/a (no price route given) |
| Manual-only cost per case (USD) | n/a | n/a |
| Latency p50 / p95 per call (s) | 0.0 / 0.0 | 0.0 / 0.0 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| cardholder_name | 100.0% | 100.0% |
| card_last4 | 100.0% | 100.0% |
| transaction_date | 100.0% | 100.0% |
| posting_date | 100.0% | 100.0% |
| amount | 100.0% | 100.0% |
| currency | 100.0% | 100.0% |
| merchant_name | 100.0% | 100.0% |
| notice_date | 100.0% | 100.0% |
| card_rail | 100.0% | 100.0% |
| claimed_issue | 100.0% | 100.0% |
| merchant_response | 100.0% | 100.0% |
| refund_amount | 100.0% | 100.0% |

Assumptions: review minutes {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
