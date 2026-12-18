# Lab 3B: serving

R0 and R1 ran on the same specialist deployments, role by role (serverless, decision D3), so the gate comparison here is same-serving for the specialists. R2 (Managed Compute adapters) is not available: T90 closed with zero adapters (Q158, O63).

| Rung | Hosted agent | Agent version | Candidate config | Orchestrator (effective) | Extractor | Coder |
|---|---|---|---|---|---|---|
| R0 | `fsi-lab03b-agent-91a` | 1 | baseline | `fsi-lab03-orch-91a` (gpt-5.4-mini) | `fsi-lab03-oss120b-91a` | `fsi-lab03-oss120b-91a` |
| R1 | `fsi-lab03b-agent-91a` | 2 | cand_opt_f69bb65833d142e7ab9779c72101ba41_0003 | `fsi-lab03-optmodel-91a` (gpt-5.4) | `fsi-lab03-oss120b-91a` | `fsi-lab03-oss120b-91a` |

R1 ran its orchestrator on `fsi-lab03-optmodel-91a`, which the candidate's metadata.yaml names in place of the agent's `fsi-lab03-orch-91a`. The run manifest's serving check covered only `fsi-lab03-orch-91a`, `fsi-lab03-oss120b-91a`, so that deployment's lifecycle was not checked during the run; its lifecycle receipt is listed below. The capture is kept as it was (F1045); runs from now on add the candidate's deployment to the check.

| Deployment | Model | SKU, capacity | Content filter | Created (service) | Deleted |
|---|---|---|---|---|---|
| `fsi-lab03-optmodel-91a` | gpt-5.4 2026-03-05 | GlobalStandard, 100 | Microsoft.DefaultV2 | 2026-12-15T23:16:22.0730967Z | 2026-12-16T03:11:45+00:00 |
| `fsi-lab03-optmodel-91a` | gpt-5.4 2026-03-05 | GlobalStandard, 100 | Microsoft.DefaultV2 | 2026-12-16T12:16:58.7868266Z | 2026-12-16T15:24:30+00:00 |
| `fsi-lab03-orch-91a` | gpt-5.4-mini 2026-03-17 | GlobalStandard, 500 | Microsoft.DefaultV2 | 2026-12-15T19:56:27.3022227Z | 2026-12-16T03:41:42+00:00 |
| `fsi-lab03-orch-91a` | gpt-5.4-mini 2026-03-17 | GlobalStandard, 500 | Microsoft.DefaultV2 | 2026-12-16T08:29:45.3265238Z | 2026-12-16T15:25:03+00:00 |
| `fsi-lab03-oss120b-91a` | gpt-oss-120b 1 | GlobalStandard, 1000 | Microsoft.DefaultV2 | 2026-12-15T19:55:08.4702489Z | 2026-12-16T03:41:29+00:00 |
| `fsi-lab03-oss120b-91a` | gpt-oss-120b 1 | GlobalStandard, 1000 | Microsoft.DefaultV2 | 2026-12-16T08:29:33.9389176Z | 2026-12-16T15:25:34+00:00 |

Lifecycle receipts: [serving](../serving/). Cost is never compared across serving modes.
