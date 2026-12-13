# Offline evidence fixture

Every query, prediction, latency, token count, training curve and price in this directory is authored test data. Nothing was submitted to a model or training service. The realistic-style set is also authored fixture data and is not human gold.

The main set has twelve paired rows, with seven wins, one regression and four unchanged cases. The separate realistic-style set demonstrates how to place a weaker result beside the synthetic result. The small sets test the report generator; they do not establish model quality.

From the repository root after installing the harness:

```powershell
python -m fsi_ft evidence --config harness/tests/fixtures/evidence/config.json --output evidence/fixture
```

The generator computes metrics and intervals from saved paired outputs, checks frozen test-set and prompt hashes, and writes every artifact required by the workshop evidence contract (internal build note omitted).

To rebuild the authored JSON inputs after changing the generator, run `python harness/tests/fixtures/evidence/generate_fixture.py`.

The fixture's base and tuned rate cards use arbitrary arithmetic inputs: $1 per million input tokens and $2 per million output tokens. The tuned fixture adds $0.01 per hour of hosting. These are not Microsoft prices. Live estimates need a dated rate card for the selected model, region and deployment, following [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management). A missing rate is reported as unavailable.

## Sources

- Workshop plan (internal build note omitted)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
