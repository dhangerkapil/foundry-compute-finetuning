# B-pilot training telemetry

Pack: `b-code`.

**Supporting training telemetry, not quality or gain evidence.**

These are loss measurements reported by the training service. They are not task accuracy, extraction quality or held-out results. Missing validation measurements remain unavailable. No candidate is selected here.

| Candidate | Epochs | Last step | Train observations | Last train loss | Validation observations | Last validation loss (step) | Reported training seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| b-code-e1-lr03 | 1 | 75 | 75 | 0.0444 | 2 | 0.0208468 (75) | 698.633 |
| b-code-e2-lr03 | 2 | 150 | 150 | 0.0355 | 3 | 0.0278958 (150) | 1301.26 |
| b-code-e3-lr03 | 3 | 225 | 225 | 0.0144 | 4 | 0.0221828 (225) | 1887.11 |

![Recorded training loss and validation loss for all three B pilots](charts/training-loss.png)

Training curves show recorded optimizer steps. Validation markers show only saved eval_loss observations; absent evaluations are not interpolated. Each pilot is a separate training run.

Exact observations and job/model identifiers are in [training.json](training.json). Input and artifact SHA-256 hashes are in [manifest.json](manifest.json).

## Sources

- [b-code-e1-lr03: submit.json](../../training/b-code-e1-lr03/submit.json).
- [b-code-e1-lr03: status.json](../../training/b-code-e1-lr03/status.json).
- [b-code-e1-lr03: file-102ec324ffc8449a82df1e03122ec3af.csv](../../training/b-code-e1-lr03/results/file-102ec324ffc8449a82df1e03122ec3af.csv).
- [b-code-e2-lr03: submit.json](../../training/b-code-e2-lr03/submit.json).
- [b-code-e2-lr03: status.json](../../training/b-code-e2-lr03/status.json).
- [b-code-e2-lr03: file-e6e480f36bb1482a86930b22559c3bb9.csv](../../training/b-code-e2-lr03/results/file-e6e480f36bb1482a86930b22559c3bb9.csv).
- [b-code-e3-lr03: submit.json](../../training/b-code-e3-lr03/submit.json).
- [b-code-e3-lr03: status.json](../../training/b-code-e3-lr03/status.json).
- [b-code-e3-lr03: file-69f5bce09b724f6a903802201177127b.csv](../../training/b-code-e3-lr03/results/file-69f5bce09b724f6a903802201177127b.csv).
