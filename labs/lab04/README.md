# Lab 4: MAI finance code repair

Start with the [participant guide](../../docs/labs/lab04.md), then open
[lab04_mai_code_repair.ipynb](lab04_mai_code_repair.ipynb) using the repository's
`.venv` kernel. The notebook defaults to `CLOUD_ACTION = None`; its data checks,
grader demonstration, evidence generation and cost calculator run without a
cloud mutation. Cloud launch cells belong to the original facilitator build and its private
coordination and cancellation services. Keep `CLOUD_ACTION = None` in a customer
copy. The offline cells do not require those services.

The [evidence summary](../../evidence/lab04/README.md) retains the historical,
cancelled Developer Python-grader admission probe. The later
T75 plan (internal build note omitted) authorizes one Developer RFT run
with revision 1.2.0, 40 training tasks and all 10 validation tasks despite
missing untuned serving. The new experiment's receipts live in
`evidence/lab04/t75/`; preparation does not imply job acceptance or completion.

The first attempt failed because the Python grader lacked an explicit pass
threshold. No model or rewards were produced. The service reports 0.000 billed
training hours; both uploaded inputs are deleted. The future runner adds
`pass_threshold: 0.5` without changing grader code or rewards. Its cloud
acceptance is unverified; no second job is automatically authorized
(terminal record and correction (internal build note omitted)).

There is no deployed MAI base score. First/final service validation reward,
tuned pass@1 on 20 frozen tasks, and the frontier-reference score are separate
sources. The first validation step may follow an update; report step-0
presence explicitly. A frontier comparison cannot establish a MAI
fine-tuning gain (T75 evidence contract (internal build note omitted)).

| File | Purpose |
|---|---|
| `prepare_data.py` | Rebuild the original 70-function pack and split audit |
| `grader.py` | Evaluate hidden tests in a restricted, bounded interpreter |
| `run_cloud.py` | Historical T5 operations and shared evaluation helpers |
| `run_t75.py` | Single approved run, immutable preparation, catalog preflight and exact-job guards |
| `finish_t75.py`, `cleanup_t75.py` | Final-model serving, frozen scoring and exact owned-resource cleanup |
| `summarize_t75.py`, `account_serving_t75.py`, `report_t75.py` | Separate service rewards, billing, serving usage and rendered evidence |
| `model-config.json`, `model_config.py` | Model ID, version and SFT/RFT choice in one config; exact-model method validation |
| `probe_access.py` | GET-only catalog, quota, MAI feature registration and deployment probe; optional change notice |
| `evidence_pack.py` | Validate receipts and generate paired results or a blocker pack |
| `validate_local.py` | Maintainer checks: hashes, grader, offline notebook and privacy |
| `tests/` | Offline regression tests with mocked cloud boundaries |

The data is original synthetic workshop material, not human gold. See the
[data README](../../data/packs/mai-code-repair/README.md) for scope, hashes and
limitations, and [facilitator notes](../../docs/facilitator/lab04-notes.md) for
the source-labelled walkthrough and cost assumptions. The
[cost guide](../../docs/labs/lab04-cost-model.md) separates job-hour training
cost, reported billing and uncertain estimates for larger datasets.

The T75 run is not an automatic retraining loop. Its durable watcher and
independent scheduled guard must be ready before submission. Cancellation
begins at 170 elapsed minutes against a 180-minute absolute creation-based
bound ([implementation](run_t75.py)). Keep today's journals and evidence when
switching model. Use a fresh `--run-key NEW` for successor folders and restore
the normal same-model baseline and paired evidence requirements. Follow the participant guide's
[successor switch](../../docs/labs/lab04.md#switch-when-mai-code-2-flash-access-arrives)
for the exact config, method evidence, SFT/RFT data preparation and new-run steps.
Never change frozen evaluation tasks in response to model scores.

## Sources

- T75 implementation and acceptance plan (internal build note omitted)
- [Model config](model-config.json), [read-only probe](probe_access.py), [customer cost guide](../../docs/labs/lab04-cost-model.md)
- [Microsoft Foundry RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Pinned MAI code-repair workflow](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair)
- [Live admission and serving evidence](../../evidence/lab04/README.md)
