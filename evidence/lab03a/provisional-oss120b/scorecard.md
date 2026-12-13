# lab03a run `provisional-oss120b` (provisional: prompted stand-in, not the Lab 3 base)

Date: 2026-12-11. Extract deployment: `fsi-lab00-oss120b-b77a`. Code deployment: `fsi-lab00-oss120b-b77a`. Price routes: {"extract": "oss120b", "code": "oss120b"}.

> PROVISIONAL. Both steps use the untuned gpt-oss-120b GlobalStandard deployment as a prompted stand-in, scored before the W5 base and tuned Track A deployments existed. This is not the base-versus-tuned before/after; the measured untuned gpt-oss-20b base is the run base.

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 102 |
| Extract: JSON valid | 100.0% | 100.0% |
| Extract: all fields exact | 14.3% | 41.2% |
| Extract: critical fields exact | 57.1% | 79.4% |
| Code: accuracy | 100.0% | 86.3% |
| Code: invalid label | 0.0% | 1.0% |
| Ticket correct (end to end) | 57.1% | 64.7% |
| Gate rate (would go straight through) | 42.9% | 67.6% |
| Gate precision | 66.7% | 79.7% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 0.0% |
| Escalation-flag recall | 100.0% (4 gold flags) | 100.0% (10 gold flags) |
| Wrong tickets a reviewer must correct | 3 | 36 |
| Review minutes per case (from assumed minutes) | 8.0 | 8.0 |
| Manual-only minutes per case | 12.0 | 12.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | 0.71 | 0.69 |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | 8.00 | 8.00 |
| Manual-only cost per case (USD) | 12.00 | 12.00 |
| Latency p50 / p95 per call (s) | 4.9 / 10.2 | 1.1 / 17.5 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| cardholder_name | 100.0% | 100.0% |
| card_last4 | 100.0% | 100.0% |
| transaction_date | 100.0% | 98.0% |
| posting_date | 100.0% | 99.0% |
| amount | 100.0% | 100.0% |
| currency | 42.9% | 100.0% |
| merchant_name | 57.1% | 99.0% |
| notice_date | 100.0% | 99.0% |
| card_rail | 100.0% | 100.0% |
| claimed_issue | 85.7% | 82.4% |
| merchant_response | 71.4% | 54.9% |
| refund_amount | 85.7% | 95.1% |

Assumptions: review minutes {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
