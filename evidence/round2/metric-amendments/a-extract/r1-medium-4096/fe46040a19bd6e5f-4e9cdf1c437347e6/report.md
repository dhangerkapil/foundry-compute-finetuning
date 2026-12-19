# Validation reporting amendment: a-extract

This is an offline descriptive correction. The original result and captured responses are unchanged. It does not choose a model or change a gate.

| Measure | Original | Corrected |
|---|---:|---:|
| First attempts | 200 | 200 |
| Empty final answers | 11 | 9 |
| Request errors | separately counted in samples | 2 |
| Invalid first attempts | 15 | 15 |

A request error is not an empty final answer. Both remain invalid, with all first attempts in the denominator. No retry, excluded row or reasoning fallback was used.

Sources: [original result](original-result.json), [corrected report and hashes](report.json), [original evaluator](original-evaluate.py.txt), [corrected evaluator](scoring-source.py.txt).
