# lab03d `tuned-extract-only`

Status: **measured, composed from saved calls**.

Controlled saved-answer ablation: extractor from `tuned`, coder from `base`. No new model calls. Failed calls remain failures; tokens, latency and hosting describe a replayed serving scenario.

Synthetic and agent-written realistic stand-ins are shown side by side. Neither is human gold.

| Measure | realistic | test |
|---|---|---|
| n | 10 | 150 |
| extract_json_valid | 1.0000 | 1.0000 |
| extract_all_fields_exact | 0.5000 | 0.9467 |
| extract_critical_fields_exact | 0.6000 | 0.9467 |
| code_accuracy | 1.0000 | 0.9200 |
| code_invalid_rate | 0.0000 | 0.0000 |
| ticket_correct | 0.5000 | 0.8133 |
| gate_precision | 0.5000 | 0.8406 |
| stp_rate_at_target | unavailable | 0.0000 |
| flag_recall | 1.0000 | 0.9231 |
| flag_precision | 0.7143 | 0.8000 |
| gold_flags | 5 | 13 |
| flags_missed | 0 | 1 |
| flags_extra | 2 | 3 |
| review_minutes_per_case | 10.0000 | 10.0000 |
| latency_p50_seconds | 1.4606 | 1.7230 |
| latency_p95_seconds | 4.2600 | 4.8716 |
| call_errors | 0 | 0 |
| model_usd_per_1000_cases | 2.9279 | 2.9428 |
| per_accepted_case_usd | 10.0029 | 10.0029 |

The precision gate needs at least 30 eligible cases. Below that count it is not judged and every case goes to review.
Review minutes and perfect reviewer correction are assumptions.
Completeness rules prepare human-owned claims and submission tickets. Coverage, liability and payment are outside the lab.
FNOL page references are checked against source pages. The submission schema has no page-reference target; literal spans are supplementary evidence.
Appetite is a prompted advisory check on submissions. It never skips human review.
Appetite answers are frozen from `base`. Their original tokens and latency describe a reused serving scenario, not new paid inference.

## Sources

- [Frozen manifest](manifest.json)
- [Per-case evidence](cases.jsonl)
- Workshop evidence standard (internal build note omitted)
- [Dated model prices](../../lab00/prices.json)
