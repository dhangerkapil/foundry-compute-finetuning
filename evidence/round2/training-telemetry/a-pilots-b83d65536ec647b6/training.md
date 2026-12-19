# A-pilot training telemetry

**Supporting training telemetry, not quality or gain evidence.**

These are loss measurements reported by the training service. They are not task accuracy, extraction quality or held-out results. Missing validation measurements remain unavailable. No candidate is selected here.

| Candidate | Epochs | Last step | Train observations | Last train loss | Validation observations | Last validation loss (step) | Reported training seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| a-extract-e1-lr03 | 1 | 75 | 75 | 0.0002 | 2 | 0.000299041 (75) | 438.435 |
| a-extract-e2-lr03 | 2 | 150 | 150 | 0.0005 | 3 | 0.000852497 (150) | 783.728 |
| a-extract-e3-lr03 | 3 | 225 | 225 | 0 | 4 | 0.000804579 (225) | 1137.47 |

![Recorded training loss and validation loss for all three A pilots](charts/training-loss.png)

Training curves show recorded optimizer steps. Validation markers show only saved eval_loss observations; absent evaluations are not interpolated. Each pilot is a separate training run.

Exact observations and job/model identifiers are in [training.json](training.json). Input and artifact SHA-256 hashes are in [manifest.json](manifest.json).

## Sources

- [a-extract-e1-lr03: status.json](../../training/a-extract-e1-lr03/status.json).
- [a-extract-e1-lr03: file-45a0d74d6f1342038896300dc412b785.csv](../../training/a-extract-e1-lr03/results/file-45a0d74d6f1342038896300dc412b785.csv).
- [a-extract-e2-lr03: status.json](../../training/a-extract-e2-lr03/status.json).
- [a-extract-e2-lr03: file-931f9135006a40a7a9618646a906cf22.csv](../../training/a-extract-e2-lr03/results/file-931f9135006a40a7a9618646a906cf22.csv).
- [a-extract-e3-lr03: status.json](../../training/a-extract-e3-lr03/status.json).
- [a-extract-e3-lr03: file-58e1b8ee45f847528baa0c4e60704c15.csv](../../training/a-extract-e3-lr03/results/file-58e1b8ee45f847528baa0c4e60704c15.csv).
