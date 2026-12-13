# lab03d `base-repeat`

Status: **provisional**.

Actual untuned 20B catalog version 10; W5 training version 11 pending. Serving and weight equivalence UNVERIFIED. Base repeat diagnoses sampling variability.

Synthetic and agent-written realistic stand-ins are shown side by side. Neither is human gold.

| Measure | realistic | test |
|---|---|---|
| n | 10 | 150 |
| extract_json_valid | 1.0000 | 1.0000 |
| extract_all_fields_exact | 0.4000 | 0.5867 |
| extract_critical_fields_exact | 0.4000 | 0.5867 |
| code_accuracy | 1.0000 | 0.9467 |
| code_invalid_rate | 0.0000 | 0.0067 |
| ticket_correct | 0.3000 | 0.5133 |
| gate_precision | 0.0000 | 0.4000 |
| stp_rate_at_target | unavailable | 0.0000 |
| flag_recall | 1.0000 | 0.7692 |
| flag_precision | 1.0000 | 0.9091 |
| gold_flags | 5 | 13 |
| flags_missed | 0 | 3 |
| flags_extra | 0 | 1 |
| review_minutes_per_case | 10.0000 | 10.0000 |
| latency_p50_seconds | 1.7081 | 2.0940 |
| latency_p95_seconds | 6.2480 | 6.0432 |
| call_errors | 0 | 0 |
| model_usd_per_1000_cases | 4.6119 | 4.5923 |
| per_accepted_case_usd | 10.0046 | 10.0046 |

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
