# Paired examples

FIXTURE ONLY. These outputs were authored for offline tests.

## Wins


| ID | Input | Base output | Tuned output | Gold |
|---|---|---|---|---|
| fixture-00 | Authored simple test query 0: card. | transfer | card | card |
| fixture-01 | Authored simple test query 1: transfer. | balance | transfer | transfer |
| fixture-02 | Authored simple test query 2: balance. | card | balance | balance |
| fixture-03 | Authored simple test query 3: card. | transfer | card | card |
| fixture-04 | Authored simple test query 4: transfer. | balance | transfer | transfer |

## Regressed or unchanged


| ID | Input | Base output | Tuned output | Gold |
|---|---|---|---|---|
| fixture-07 | Authored simple test query 7: transfer. | transfer | balance | transfer |
| fixture-08 | Authored simple test query 8: balance. | balance | balance | balance |
## Sources

- Workshop evidence contract (internal build note omitted)
- [Training telemetry is supporting evidence](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
