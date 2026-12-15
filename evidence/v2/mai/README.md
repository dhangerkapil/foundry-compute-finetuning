# MAI-1 evidence: meet the MAI models

Owner: T101. Region: East US 2 (the E7 build subscription). Produced by
[`labs/mai01/mai01_meet_the_mai_models.ipynb`](../../../labs/mai01/mai01_meet_the_mai_models.ipynb), executed with
nbclient on 14 December 2026 with `MAI01_BUILD=1`. Without that flag the notebook writes to the git-ignored `outputs/mai01/`, so a learner's run never overwrites these files. Account, subscription and resource-group names are replaced with `<account>`,
`<subscription>` and `<rg>` before anything is written.

| File | What it holds |
|---|---|
| [catalog.json](catalog.json) | MAI and Microsoft-Decision models in the East US 2 catalog: version, lifecycle, SKUs, retirement dates, capabilities |
| [quota.json](quota.json) | Quota rows (used and limit) for those models in this subscription |
| [retail-prices.json](retail-prices.json) | Retail Prices API snapshot (East US 2, products `MAI Models` and `Microsoft Decision Models`) |
| [mai01-run-12141139.json](mai01-run-12141139.json) | Live run 1. The streaming step failed with a notebook bug (`asyncio.run()` inside Jupyter's event loop), fixed in `labs/mai01/mai01.py` before run 2. Every other step matches run 2 |
| [mai01-run-12141142.json](mai01-run-12141142.json) | Live run 2. Every step ran. Its clean-up was recorded by the old helper, which reported the refused, never-created `fsi-mai01-codebase-12141142` as `deleted: true`: three deployments were created and deleted, the fourth never existed |
| [mai01-run-12141316.json](mai01-run-12141316.json) | Live run 3, after review round 1. Every step ran. Clean-up reports `deleted` or `never_created` per name |
| [mai01-run-12141406-03c1fc.json](mai01-run-12141406-03c1fc.json) | Live run 4, after review round 2. Deployment names carry a unique run id (`MMDDHHMM-<6 hex>`), the record is saved after every step, and clean-up deletes only names this run created |
| [mai01-run-12141529-8a2e53.json](mai01-run-12141529-8a2e53.json) | Live run 5 of the build, after review round 3. Each deployment carries a random creation token in its tags (`mai01-creation`); clean-up deletes a deployment only when the live resource at the same full resource ID still carries that token and model, and `left_after_cleanup` lists every `fsi-mai01-` deployment with who created it. A rehearsal of the same code just before it (run id `12141527-715c9f`, written to the git-ignored `outputs/mai01/`) also deleted its three deployments |
| [mai01-run-12141613-853ce9.json](mai01-run-12141613-853ce9.json) | Live run 6 of the build, after review round 4, the run saved in the notebook and quoted on the Learn page. Each kernel keeps its ownership receipts in its own git-ignored file (`outputs/mai01/receipts/<run id>.json`) under an OS lock, so a second open notebook can never delete this one's deployments; a closed kernel's receipts are adopted only on request with `recover_receipts` |

## What run 6 shows

| Step | Result |
|---|---|
| Catalog | 5 model versions: MAI-Code-1.1-Flash (Preview), MAI-Thinking-1 (Preview), MAI-Transcribe-2-Streaming (Preview), Microsoft-Decision-1 (Deprecating), Microsoft-Decision-1.1 (GA). MAI-Code-2-Flash is not listed |
| Quota | MAI-Thinking-1 Global Standard 0 of 500, so no access request was made (the route for a subscription at 0 is the form at https://aka.ms/mai-thinking-1-access; the notebook prints it when the limit is 0). MAI-Transcribe-2-Streaming 0 of 10. MAI-Code-1.1-Flash has only `-finetune` quota rows |
| MAI-Thinking-1 | Deployed (capacity 10) and answered "5 working days" on `/mai/v1/chat/completions` in 32.7 s: 51 input, 901 output tokens (876 reasoning). The same prompt used 378 output tokens (357 reasoning) in run 5, 1,072 (1,061 reasoning) in run 4, 223 (199 reasoning) in run 3 and 365 (339 reasoning) in run 2, so reasoning length varies from run to run |
| MAI-Code-1.1-Flash base | Refused, HTTP 400 `SpecialFeatureOrQuotaIdRequired`: "The current subscription does not have feature required by this model ... and SKU 'GlobalStandard'." |
| Microsoft-Decision-1.1 | Deployed and chose `disputes` (probability 0.975; fraud 0.024) in 1.4 s, 105 input tokens |
| MAI-Transcribe-2-Streaming | Deployed and transcribed the 10.6 s clip over the realtime WebSocket in 3.3 s; the transcript matches the script |
| MAI-Transcribe-2 file route | Refused, HTTP 400 `InvalidRequest`: "Enhanced mode with model is currently not supported yet." East US 2 is not in the model's [supported regions](https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe) |
| Clean-up | Three deployments deleted (DELETE 200, then 404); the refused MAI-Code base reported `never_created`; no deployment with this run's id left |

Cost of all seven live runs (builds 1 to 6 and the round-3 rehearsal): about USD 0.0395 (run 6 about USD 0.0089, run 5 about USD 0.0047, its rehearsal about USD 0.0055, run 4 about USD 0.0103, run 3 about USD 0.0035) ([SPEND.md](../../SPEND.md)). Deployments: [RESOURCES.md](../../RESOURCES.md).

The audio clip `data/mai01/clip-en.wav` is synthetic: generated on the build machine with Windows text-to-speech
(16 kHz, mono, 16-bit PCM) from a neutral sentence. It contains no customer or personal data.
