# lab03b run `tuned` (measured)

Date: 2026-12-11. Extract deployment: `fsi-lab01-a-extract-6a01`. Code deployment: `fsi-lab02-a-code-6a01`. Price routes: {"extract": "tuned", "code": "tuned"}.

> tuned gpt-oss-20b (training base v11): extract ftjob-4d63dc794f604600bcf5871f126ac20a, code ftjob-19daead453bb447cb7eb132a94034f49; Global Standard; served version UNREPORTED

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 99 |
| Extract: JSON valid | 57.1% | 88.9% |
| Extract: all fields exact | 57.1% | 82.8% |
| Extract: critical fields exact | 57.1% | 82.8% |
| Code: accuracy | 71.4% | 87.9% |
| Code: invalid label | 0.0% | 2.0% |
| Ticket correct (end to end) | 28.6% | 71.7% |
| Gate rate (would go straight through) | 57.1% | 78.8% |
| Gate precision | 50.0% | 85.9% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 0.0% |
| Escalation-flag recall | n/a (0 gold flags) | 100.0% (5 gold flags) |
| Wrong tickets a reviewer must correct | 5 | 28 |
| Review minutes per case (from assumed minutes) | 7.0 | 7.0 |
| Manual-only minutes per case | 10.0 | 10.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | 0.82 | 0.79 |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | 7.00 | 7.00 |
| Manual-only cost per case (USD) | 10.00 | 10.00 |
| Latency p50 / p95 per call (s) | 4.4 / 8.2 | 5.1 / 17.7 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| message_type | 57.1% | 88.9% |
| sender_reference | 57.1% | 83.8% |
| related_reference | 57.1% | 83.8% |
| isin | 57.1% | 88.9% |
| quantity | 57.1% | 88.9% |
| settlement_date | 57.1% | 88.9% |
| trade_date | 57.1% | 88.9% |
| counterparty_bic | 57.1% | 87.9% |
| place_of_settlement | 57.1% | 87.9% |
| status | 57.1% | 88.9% |
| reason_text | 57.1% | 88.9% |
| settlement_amount | 57.1% | 88.9% |
| currency | 57.1% | 88.9% |

Assumptions: review minutes {"manual": 10.0, "review": 7.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
