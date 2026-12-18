# Lab 3D: serving

Only R0 is measured here (R1: optimizer kept the baseline), so no rungs are compared. R2 (Managed Compute adapters) is not available: T90 closed with zero adapters (Q158, O63).

| Rung | Hosted agent | Agent version | Candidate config | Orchestrator (effective) | Extractor | Coder |
|---|---|---|---|---|---|---|
| R0 | `fsi-lab03d-agent-91a` | 1 | baseline | `fsi-lab03-orch-91a` (gpt-5.4-mini) | `fsi-lab03-oss120b-91a` | `fsi-lab03-oss120b-91a` |

R0 was captured before run manifests existed (F942): its agent version and deployments are what its post-hoc check read from the service after the run, not a record made during it.

| Deployment | Model | SKU, capacity | Content filter | Created (service) | Deleted |
|---|---|---|---|---|---|
| `fsi-lab03-optmodel-91a` | gpt-5.4 2026-03-05 | GlobalStandard, 100 | Microsoft.DefaultV2 | 2026-12-15T23:16:22.0730967Z | 2026-12-16T03:11:45+00:00 |
| `fsi-lab03-optmodel-91a` | gpt-5.4 2026-03-05 | GlobalStandard, 100 | Microsoft.DefaultV2 | 2026-12-16T12:16:58.7868266Z | 2026-12-16T15:24:30+00:00 |
| `fsi-lab03-orch-91a` | gpt-5.4-mini 2026-03-17 | GlobalStandard, 500 | Microsoft.DefaultV2 | 2026-12-15T19:56:27.3022227Z | 2026-12-16T03:41:42+00:00 |
| `fsi-lab03-orch-91a` | gpt-5.4-mini 2026-03-17 | GlobalStandard, 500 | Microsoft.DefaultV2 | 2026-12-16T08:29:45.3265238Z | 2026-12-16T15:25:03+00:00 |
| `fsi-lab03-oss120b-91a` | gpt-oss-120b 1 | GlobalStandard, 1000 | Microsoft.DefaultV2 | 2026-12-15T19:55:08.4702489Z | 2026-12-16T03:41:29+00:00 |
| `fsi-lab03-oss120b-91a` | gpt-oss-120b 1 | GlobalStandard, 1000 | Microsoft.DefaultV2 | 2026-12-16T08:29:33.9389176Z | 2026-12-16T15:25:34+00:00 |

Lifecycle receipts: [serving](../serving/). Cost is never compared across serving modes.
