# lab03d `oracle`

Status: **offline oracle, not model evidence**.

Gold answers supplied by a deterministic oracle. No model was called; these are rule checks, not model evidence.

Synthetic and agent-written realistic stand-ins are shown side by side. Neither is human gold.

| Measure | realistic | test |
|---|---|---|
| n | 10 | 150 |
| extract_json_valid | 1.0000 | 1.0000 |
| extract_all_fields_exact | 1.0000 | 1.0000 |
| extract_critical_fields_exact | 1.0000 | 1.0000 |
| code_accuracy | 1.0000 | 1.0000 |
| code_invalid_rate | 0.0000 | 0.0000 |
| ticket_correct | 1.0000 | 1.0000 |
| gate_precision | 1.0000 | 1.0000 |
| stp_rate_at_target | unavailable | 0.4733 |
| flag_recall | 1.0000 | 1.0000 |
| flag_precision | 1.0000 | 1.0000 |
| gold_flags | 5 | 13 |
| flags_missed | 0 | 0 |
| flags_extra | 0 | 0 |
| review_minutes_per_case | 10.0000 | 6.6867 |
| latency_p50_seconds | 0.0000 | 0.0000 |
| latency_p95_seconds | 0.0000 | 0.0000 |
| call_errors | 0 | 0 |
| model_usd_per_1000_cases | unavailable | unavailable |
| per_accepted_case_usd | unavailable | unavailable |

The precision gate needs at least 30 eligible cases. Below that count it is not judged and every case goes to review.
Review minutes and perfect reviewer correction are assumptions.
Completeness rules prepare human-owned claims and submission tickets. Coverage, liability and payment are outside the lab.
FNOL page references are checked against source pages. The submission schema has no page-reference target; literal spans are supplementary evidence.
Appetite is a prompted advisory check on submissions. It never skips human review.

## Sources

- [Frozen manifest](manifest.json)
- [Per-case evidence](cases.jsonl)
- Workshop evidence standard (internal build note omitted)
- [Dated model prices](../../lab00/prices.json)
