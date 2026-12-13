# lab03a run `tuned-extract-only` (measured)

Date: 2026-12-11. Extract deployment: `fsi-lab01-a-extract-6a01`. Code deployment: `fsi-lab01-base-mc6b`. Price routes: {"extract": "tuned", "code": "managed-compute"}.

> tuned extractor (ftjob-4d63dc794f604600bcf5871f126ac20a) with the base coder answers from run base (untuned gpt-oss-20b v10, Managed Compute mc6b); no new base call

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 102 |
| Extract: JSON valid | 100.0% | 97.1% |
| Extract: all fields exact | 57.1% | 82.4% |
| Extract: critical fields exact | 71.4% | 85.3% |
| Code: accuracy | 85.7% | 76.5% |
| Code: invalid label | 0.0% | 0.0% |
| Ticket correct (end to end) | 57.1% | 64.7% |
| Gate rate (would go straight through) | 57.1% | 63.7% |
| Gate precision | 50.0% | 89.2% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 0.0% |
| Escalation-flag recall | 100.0% (4 gold flags) | 100.0% (10 gold flags) |
| Wrong tickets a reviewer must correct | 3 | 36 |
| Review minutes per case (from assumed minutes) | 8.0 | 8.0 |
| Manual-only minutes per case | 12.0 | 12.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | 2.13 | 2.00 |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | 8.00 | 8.00 |
| Manual-only cost per case (USD) | 12.00 | 12.00 |
| Latency p50 / p95 per call (s) | 4.6 / 12.0 | 2.9 / 12.1 |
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
