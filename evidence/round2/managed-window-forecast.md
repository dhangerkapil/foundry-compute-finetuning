# T78 separate Managed Compute windows: planning amendment

Prepared 12 December 2026 UTC after lead decision Q38. This is an offline
planning scenario. It changes no allowance and admits no cloud operation.
The frozen experiment and held-out lock remain unchanged.

The earlier [forecast](evaluation-forecast.md) considered one four-hour A100
window. Q38 instead keeps every incarnation's original lifetime at at most
two hours. Each pack must complete its two-sample calibration on one
incarnation. Later held-out work uses separately declared slots. This
supersedes the earlier four-hour baseline suggestion; it does not extend any
receipt (evaluation plan (internal build note omitted)).

| Planning component | Maximum reserved lifetime | USD estimate |
|---|---:|---:|
| Four calibration incarnations, one per pack | 8 A100 hours | 31.60 |
| Four held-out incarnations, one per pack | 8 A100 hours | 31.60 |
| Six pilot serverless deployments | 12 hours | 3.60 |
| Four final serverless deployments | 16 hours | 4.80 |
| Eight-window hosting scenario | | **71.60** |

The A100 assumption is USD 3.95/hour, whose current validity remains
**UNVERIFIED**. The tuned serverless estimate is USD 0.30/hour. These are
dated planning rates, not invoices or newly verified tariffs
([historical A100 estimate](../lab00/managed-base-cost.json),
[serverless card](../lab00/prices.json),
[Managed Compute billing](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

The current hosting allowance is USD 35. It cannot fund this scenario. A
prospective USD 80 hosting allowance would replace that USD 35, increasing
the existing conservative project envelope from USD 1,388.03 to USD 1,433.03.
An additional 24-hour retention of all four round-1 pattern deployments would
add USD 28.80, giving USD 1,461.83. That retention is a separate scenario,
not an action or current charge. Keep the existing T75 reserve treatment to
avoid counting its measured cost twice
([current allowance](allowance.json), [spend ledger](../SPEND.md)).

Each new held-out incarnation adds 20 predeclared validation-only health
requests. Four such slots add 80 requests to the original 27,600-request
scope, for 27,680 planned requests. The probes check readiness, final answers
and schema only. They may abort a slot but may not alter gates, prompts or
settings. Failed probes and their costs remain in evidence
(Q38 conditions (internal build note omitted)).

One held-out window per pack is **not yet shown to fit**. Each would need 840
evaluation requests plus its 20 probes, provisioning and confirmed deletion
within its original two-hour lifetime. Measure complete calibration
throughput, including request checks and persistence, before declaring slot
counts. Each extra full A100 window adds USD 7.90 and another 20 probes.
Do not reduce evidence coverage or replay answered items to fit a window.

Before any Managed Compute admission, write a concrete costed slot plan and
its matching allowance amendment, reconcile concurrent reservations, and
record the resulting project envelope in SPEND. The implementation refuses
plans that cannot prove that funding. No such plan, allowance amendment,
GPU lease or new Managed Compute receipt exists at this checkpoint.

## Sources

- [Earlier complete-scope calculation](evaluation-forecast.json).
- [Current T78 allowance](allowance.json) and [SPEND](../SPEND.md).
- Evaluation plan and Q38 conditions (internal build note omitted).
- [Historical A100 planning rate](../lab00/managed-base-cost.json).
- [Dated token and serverless rate card](../lab00/prices.json).
- [Managed Compute billing](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview).
