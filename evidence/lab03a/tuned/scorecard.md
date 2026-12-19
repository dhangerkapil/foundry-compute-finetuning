# lab03a run `tuned` (measured)

Date: 2026-12-11. Extract deployment: `fsi-lab01-a-extract-6a01`. Code deployment: `fsi-lab02-a-code-6a01`. Price routes: {"extract": "tuned", "code": "tuned"}.

> tuned gpt-oss-20b (training base v11): extract ftjob-4d63dc794f604600bcf5871f126ac20a, code ftjob-19daead453bb447cb7eb132a94034f49; Global Standard; served version UNREPORTED

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 102 |
| Extract: JSON valid | 100.0% | 97.1% |
| Extract: all fields exact | 57.1% | 82.4% |
| Extract: critical fields exact | 71.4% | 85.3% |
| Code: accuracy | 100.0% | 78.4% |
| Code: invalid label | 0.0% | 1.0% |
| Ticket correct (end to end) | 71.4% | 65.7% |
| Gate rate (would go straight through) | 57.1% | 65.7% |
| Gate precision | 75.0% | 88.1% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 0.0% |
| Escalation-flag recall | 100.0% (4 gold flags) | 100.0% (10 gold flags) |
| Wrong tickets a reviewer must correct | 2 | 35 |
| Review minutes per case (from assumed minutes) | 8.0 | 8.0 |
| Manual-only minutes per case | 12.0 | 12.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | 0.78 | 0.64 |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | 8.00 | 8.00 |
| Manual-only cost per case (USD) | 12.00 | 12.00 |
| Latency p50 / p95 per call (s) | 4.5 / 12.0 | 3.7 / 17.6 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| cardholder_name | 100.0% | 97.1% |
| card_last4 | 100.0% | 97.1% |
| transaction_date | 100.0% | 97.1% |
| posting_date | 85.7% | 97.1% |
| amount | 100.0% | 97.1% |
| currency | 100.0% | 97.1% |
| merchant_name | 71.4% | 90.2% |
| notice_date | 100.0% | 96.1% |
| card_rail | 100.0% | 97.1% |
| claimed_issue | 100.0% | 93.1% |
| merchant_response | 100.0% | 97.1% |
| refund_amount | 100.0% | 94.1% |

Assumptions: review minutes {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
