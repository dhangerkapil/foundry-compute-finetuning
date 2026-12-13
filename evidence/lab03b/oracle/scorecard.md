# lab03b run `oracle` (offline rules check)

Date: 2026-12-11. Extract deployment: `oracle-extract`. Code deployment: `oracle-code`. Price routes: null.

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 99 |
| Extract: JSON valid | 100.0% | 100.0% |
| Extract: all fields exact | 100.0% | 100.0% |
| Extract: critical fields exact | 100.0% | 100.0% |
| Code: accuracy | 100.0% | 100.0% |
| Code: invalid label | 0.0% | 0.0% |
| Ticket correct (end to end) | 100.0% | 100.0% |
| Gate rate (would go straight through) | 85.7% | 94.9% |
| Gate precision | 100.0% | 100.0% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 94.9% |
| Escalation-flag recall | n/a (0 gold flags) | 100.0% (5 gold flags) |
| Wrong tickets a reviewer must correct | 0 | 0 |
| Review minutes per case (from assumed minutes) | 7.0 | 2.3 |
| Manual-only minutes per case | 10.0 | 10.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | n/a (no price route given) | n/a (no price route given) |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | n/a (no price route given) | n/a (no price route given) |
| Manual-only cost per case (USD) | n/a | n/a |
| Latency p50 / p95 per call (s) | 0.0 / 0.0 | 0.0 / 0.0 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| message_type | 100.0% | 100.0% |
| sender_reference | 100.0% | 100.0% |
| related_reference | 100.0% | 100.0% |
| isin | 100.0% | 100.0% |
| quantity | 100.0% | 100.0% |
| settlement_date | 100.0% | 100.0% |
| trade_date | 100.0% | 100.0% |
| counterparty_bic | 100.0% | 100.0% |
| place_of_settlement | 100.0% | 100.0% |
| status | 100.0% | 100.0% |
| reason_text | 100.0% | 100.0% |
| settlement_amount | 100.0% | 100.0% |
| currency | 100.0% | 100.0% |

Assumptions: review minutes {"manual": 10.0, "review": 7.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
