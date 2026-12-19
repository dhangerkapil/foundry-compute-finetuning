# lab03c `tuned`

Status: **measured**.

Fine-tuned extractor and coder. An improvement claim requires a paired comparison with the untuned base.

Synthetic and agent-written realistic stand-ins are shown side by side. Neither is human gold.

| Measure | realistic | test |
|---|---|---|
| n | 6 | 90 |
| extract_json_valid | 1.0000 | 1.0000 |
| extract_all_fields_exact | 0.0000 | 0.8222 |
| extract_critical_fields_exact | 0.0000 | 0.8444 |
| code_accuracy | 0.5000 | 0.6778 |
| code_invalid_rate | 0.0000 | 0.0222 |
| ticket_correct | 0.0000 | 0.6111 |
| gate_precision | unavailable | 0.8889 |
| stp_rate_at_target | unavailable | unavailable |
| flag_recall | 1.0000 | 1.0000 |
| flag_precision | 0.6364 | 0.9053 |
| gold_flags | 7 | 86 |
| flags_missed | 0 | 0 |
| flags_extra | 4 | 9 |
| review_minutes_per_case | 8.0000 | 8.0000 |
| latency_p50_seconds | 3.6685 | 2.6823 |
| latency_p95_seconds | 11.1442 | 8.2286 |
| call_errors | 0 | 0 |
| model_usd_per_1000_cases | 1.2473 | 1.1545 |
| per_accepted_case_usd | 8.0012 | 8.0012 |

The precision gate needs at least 30 eligible cases. Below that count it is not judged and every case goes to review.
Review minutes and perfect reviewer correction are assumptions.
Complaint clocks use a separate frozen simulated mailroom receipt, not a letter date.
Complaint detector cues are template-derived. Test/realistic diagnostics followed rule development and do not prove independent generalization to new language.

## Sources

- [Frozen manifest](manifest.json)
- [Per-case evidence](cases.jsonl)
- Workshop evidence standard (internal build note omitted)
- [Dated model prices](../../lab00/prices.json)
