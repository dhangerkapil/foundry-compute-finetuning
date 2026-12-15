# MC-3 post-delete Azure Monitor readings

The successful read-only queries cover 17:54:39 through 18:27:14 UTC on 15 December 2026. Both resources were already confirmed absent. Account definitions returned HTTP 200 and the queries filtered on each deployment name. This is historical telemetry, not a billing query ([Azure Monitor metrics API](https://learn.microsoft.com/rest/api/monitor/metrics/list)).

| Deployment | ModelRequests | InputTokens | OutputTokens | Minute samples per populated metric |
|---|---:|---:|---:|---:|
| Base target | 48 | 5,238 | 2,320 | 33 |
| Adapter | 60 | 32,450 | 2,941 | 33 |

Sources: [target receipt](monitor-target-postdelete-session.json) and [adapter receipt](monitor-adapter-postdelete-session.json). The request counts match 48 base load calls and 48 adapter load calls plus 12 teacher calls. The active receipts showed zero token samples before ingestion completed; those originals remain unchanged. Do not sum the active and post-delete windows: they overlap.

`GeneratedTokens` has no samples. No GPU metric was established. The target child-resource definition request returned HTTP 400; the adapter query deliberately uses only the account deployment dimension. Missing GPU utilization is not inferred from allocated GPU-hours or token usage.

The first detached post-delete query recorded `ClientAuthenticationError`. Those [target](monitor-target-postdelete.json) and [adapter](monitor-adapter-postdelete.json) receipts remain intact. The later query reused the already working signed-in session and obtained a bearer token in memory; no token was saved. No deployment was recreated and no model call was repeated.

## Sources

- [Azure Monitor metrics API](https://learn.microsoft.com/rest/api/monitor/metrics/list)
- The query receipts linked above.
- [Measured calls and cleanup reconciliation](measured/README.md)
