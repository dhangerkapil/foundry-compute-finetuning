# lab03b run `provisional-oss120b` (provisional: prompted stand-in, not the Lab 3 base)

Date: 2026-12-11. Extract deployment: `fsi-lab00-oss120b-b77a`. Code deployment: `fsi-lab00-oss120b-b77a`. Price routes: {"extract": "oss120b", "code": "oss120b"}.

> PROVISIONAL. Both steps use the untuned gpt-oss-120b GlobalStandard deployment as a prompted stand-in, scored before the W5 base and tuned Track A deployments existed. This is not the base-versus-tuned before/after; the measured untuned gpt-oss-20b base is the run base.

Synthetic test results are smoke tests. Read them beside the realistic split.

| Measure | realistic | test |
|---|---|---|
| Cases | 7 | 99 |
| Extract: JSON valid | 71.4% | 100.0% |
| Extract: all fields exact | 42.9% | 83.8% |
| Extract: critical fields exact | 42.9% | 86.9% |
| Code: accuracy | 85.7% | 80.8% |
| Code: invalid label | 0.0% | 0.0% |
| Ticket correct (end to end) | 28.6% | 71.7% |
| Gate rate (would go straight through) | 57.1% | 82.8% |
| Gate precision | 50.0% | 80.5% |
| Straight-through rate at 95% precision | not judged (under 30 straight-through cases; all go to review) | 0.0% |
| Escalation-flag recall | n/a (0 gold flags) | 100.0% (5 gold flags) |
| Wrong tickets a reviewer must correct | 5 | 28 |
| Review minutes per case (from assumed minutes) | 7.0 | 7.0 |
| Manual-only minutes per case | 10.0 | 10.0 |
| Model cost per 1,000 cases (USD, tokens and hosting) | 0.85 | 0.93 |
| Cost per accepted case (USD, model + review; assumes review fixes every reviewed case) | 7.00 | 7.00 |
| Manual-only cost per case (USD) | 10.00 | 10.00 |
| Latency p50 / p95 per call (s) | 2.2 / 13.8 | 1.6 / 15.4 |
| Call errors | 0 | 0 |

Field accuracy (exact match):

| Field | realistic | test |
|---|---|---|
| message_type | 71.4% | 100.0% |
| sender_reference | 57.1% | 88.9% |
| related_reference | 57.1% | 86.9% |
| isin | 71.4% | 98.0% |
| quantity | 71.4% | 100.0% |
| settlement_date | 57.1% | 100.0% |
| trade_date | 57.1% | 100.0% |
| counterparty_bic | 71.4% | 100.0% |
| place_of_settlement | 71.4% | 99.0% |
| status | 71.4% | 100.0% |
| reason_text | 71.4% | 99.0% |
| settlement_amount | 71.4% | 100.0% |
| currency | 71.4% | 100.0% |

Assumptions: review minutes {"manual": 10.0, "review": 7.0, "stp_check": 2.0}; labour USD 1.00 per minute. These are planning inputs, not measurements.
