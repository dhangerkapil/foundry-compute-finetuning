# Reading the pattern-lab runtime and cost evidence

The recorded latency is client elapsed time around `rate_limited_request`.
It includes any HTTP 429 waits and retries made before that saved response.
It excludes credential warm-up. A reconstructed failure with unknown latency
does not enter the latency percentiles. Read the observation counts beside
p50 and p95; these are neither isolated model compute times nor measured
steady-state throughput ([implementation](../../labs/lab01/evaluate.py),
[pacing audit](t65-pacing-audit.md)).

The untuned baseline used Managed Compute. The tuned artifacts use
GlobalStandard serving. Their recorded base-version identifiers are 10 and 11
from different systems. Weight, runtime and quantization equivalence remain
unverified. A paired quality difference therefore does not isolate the effect
of fine-tuning, and a latency difference does not isolate tuning speed
([route evidence](../CHECKS.md),
[baseline receipt](managed-base-v3-deployment.json),
[actual tuned handoff](trackA/workflow-handoff.json)).

The coding deployments initially had capacity 100. Both temporarily changed
to 350 at 13:36 UTC on 11 December 2026, with the same creation timestamps,
model artifacts and SKU. Request workers also changed as the operator resolved
rate limits. The dated receipts and audit record those phases. They do not
prove that the service used a particular token-admission formula or that a
future workload will sustain the same rate
([quota check](tuned-capacity-check.json),
[capacity change](coding-capacity-350.json),
[worker observations](t65-pacing-audit.json)).

Each report's hosting comparison is a common **24-hour, 1,000-item scenario**.
It is separate from the experiment's measured lifetime and the retained future
hosting allowance. Break-even volume is the algebraic intersection of the two
stated cost curves; it is not a claim that the deployment processed that many
items in 24 hours. Review minutes saved use an explicit three-minute assumption
and count only a gate whose held-out precision meets the target. They are
scenario values, not measured labor savings
([scenario implementation](../../labs/lab01/finalize.py),
[cost ledger](../SPEND.md),
[Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Known prompt and completion usage can be priced from the dated retail card.
Missing usage stays unavailable. Saved failures keep their full reservation;
unsettled attempts also keep their ceilings. The ledger alone cannot distinguish
a rejected 429 attempt from an interrupted request with an unknown outcome.
No unknown charge is declared zero, and a retained ceiling is not an invoice
([accounting method](../../labs/lab01/TUNED_RECONCILIATION.md),
[dated rate card](../lab00/prices.json)).

Both coding capacities returned to 100 at 14:09 UTC after collection
completed. The same creation timestamps and model artifacts were confirmed.
The temporary capacity lease was released; original retention windows still
apply ([restoration receipt](coding-capacity-100.json)).

## Sources

- [Evaluation runner](../../labs/lab01/evaluate.py)
- [Common cost scenario](../../labs/lab01/finalize.py)
- [Independent pacing audit](t65-pacing-audit.md)
- [Accounting method](../../labs/lab01/TUNED_RECONCILIATION.md)
- [Runtime route checks](../CHECKS.md)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
