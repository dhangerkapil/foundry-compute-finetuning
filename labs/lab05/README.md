# Lab 5: serving choices

Start with the [participant guide](../../docs/labs/lab05.md), then open
[lab05_serving_choices.ipynb](lab05_serving_choices.ipynb) with the repository's
`.venv` kernel. The notebook starts with `RUN_CLOUD = False`: it reads the saved
receipts and makes no cloud call. With `RUN_CLOUD = True` it calls an existing
deployment and runs the read-only quota check. The notebook and the check scripts
never create, change or delete a cloud resource. The one exception is
`lora_demo.py`, a maintainer helper that participants do not run: it attached and
deleted the step 6 LoRA demonstration deployments (GPU-billed, logged in
`evidence/SPEND.md`).

| File | Purpose |
|---|---|
| `serving_costs.py` | Serverless, Developer and Managed Compute cost models; break-even calculator with dated rates |
| `call_base.py` | Call a deployment with no fine-tuning and price the calls (three short calls at most). Any deployment other than the default needs `--rate`; use `--rate none` for Managed Compute, which bills GPU-hours |
| `check_v4.py` | Check V4: read-only Managed Compute quota, capacity, deployments and catalog SKUs |
| `check_adapter_source.py` | Read-only: fine-tuning jobs, registered LoRA models and LoRA template flags |
| `lora_demo.py` | Maintainer only, mutating: delete-by guard and lifecycle for the step 6 LoRA demonstration (attach adapter, two calls, delete adapter then target) |
| `build_notebook.py` | Rebuild the notebook from reviewable cell source |
| `validate_clean_venv.py` | Maintainer check: fresh venv, tests and an offline notebook run, with a receipt |
| `tests/` | Offline tests for the calculator, the V4 summaries and the call receipt |

Run the tests with `.\.venv\Scripts\python.exe -m pytest labs/lab05/tests -q`.

The rates in `serving_costs.py` are dated retail estimates for East US 2 from
10 December 2026, copied from the [Lab 0 rate card](../../evidence/lab00/prices.json)
and [rate research](../../evidence/lab00/research.md). Check current prices on the
[Foundry Models pricing page](https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/)
and the [Azure OpenAI pricing page](https://azure.microsoft.com/pricing/details/azure-openai/)
before you use the numbers for a decision.

## Sources

- [Fine-tuning deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#deployment-options)
- [Managed Compute billing and quota](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#billing-quota-and-deployment-scopes)
- [Build evidence for this lab](../../evidence/lab05/)
