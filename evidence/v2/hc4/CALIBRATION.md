# Model-lane calibration results

## Learn

This is a development calibration checkpoint. No SFT or RFT adapter has been created in this capture. No prompt promotion, paired gain, final same-target comparison or sealed-final outcome is claimed. Synthetic-development scores are shown with the explicit unmeasured realistic-final result beside them.

| Pack | Metric | Mean | Cases / observations | SFT G1 | RFT G1 | Safety errors | Realistic final |
|---|---|---:|---:|---|---|---:|---|
| [banking77](banking77/gates.md) | accuracy | 0.820000 | 300 / 600 | pass | not applicable | 0 | Not evaluated |
| [a-extract](a-extract/gates.md) | structured_field_f1 | 0.908098 | 300 / 600 | fail | not applicable | 0 | Not evaluated |
| [b-extract](b-extract/gates.md) | structured_field_f1 | 0.926952 | 300 / 600 | fail | not applicable | 5 | Not evaluated |
| [a-code](a-code/gates.md) | exact_code_accuracy | 0.754444 | 300 / 900 | invalid admission | invalid admission | 0 | Not evaluated |
| [b-code](b-code/gates.md) | exact_code_accuracy | 0.534444 | 300 / 900 | pass | pass | 0 | Not evaluated |

## Seven planned slots

- Slot 1, banking77 SFT: G1 passed; R1 and fresh training-admission G1 pending; no adapter.
- Slot 2, a-extract SFT: Stopped: base score is at least 90%; no adapter.
- Slot 3, b-extract SFT: Stopped: base score is at least 90%; five Content Safety errors also remain; no adapter.
- Slot 4, a-code SFT: Blocked: one empty final answer invalidates headroom admission; no adapter.
- Slot 5, b-code SFT: G1 passed; R1 and fresh training-admission G1 pending; no adapter.
- Slot 6, a-code RFT: Blocked: one empty final answer invalidates headroom admission; no adapter.
- Slot 7, b-code RFT: RFT G1 passed (46.56% failure); R1, fresh G1, service grader and training remain prerequisites; no adapter.

## Descriptive frontier reference

The existing gpt-6-astra reference completed one pass over each 300-case development set. It is separate from all gates. The one B-extract request failure remains a zero-score observation; its usage is unavailable. Known-usage costs below use the [dated rates](../../lab00/prices.json), with all input conservatively priced as uncached. They exclude separate safety operations and are not invoices.

| Pack | Descriptive mean | Cases | Operational failures | Known usage estimate USD | Missing usage observations |
|---|---:|---:|---:|---:|---:|
| banking77 | 0.863333 | 300 | 0 | 1.547410 | 0 |
| a-extract | 0.972645 | 300 | 0 | 17.356180 | 0 |
| b-extract | 0.978855 | 300 | 1 | 27.648840 | 1 |
| a-code | 0.986667 | 300 | 0 | 11.248340 | 0 |
| b-code | 0.813333 | 300 | 0 | 12.114500 | 0 |

Microsoft-Decision-1.1 is a **HISTORICAL comparator**, captured on 10 December 2026 through the Choice API, not a new same-day model call. Exact development-case, prompt and 77-label bindings were regraded: 247/300 (82.3333%). The later read-only model catalog check lists the same version `1`; it does not prove deployment readiness or immutable weights. The historical Choice API uses structured state, instructions and choice criteria, with no recorded inference options. The target uses Chat Completions, low reasoning and an 8192-token cap. Historical latency and cost are not comparable for G5. It cannot authorize training, prompt selection, a gate or a paired gain. See the [verified receipt](decision-reference-verified.json), [lossless binding proof](decision-reference-binding.json.gz), and the preserved [original proposal](decision-reference-proposed.json.gz).


The target was confirmed absent at 2026-12-15T01:30:54+00:00, before its fixed delete-by. Create-request to absence was 93.70 minutes. The corresponding planning estimate is USD 24.705567, using two H100 GPUs at USD 7.91 per GPU-hour ([dated rate receipt](../hc1/prices.json)). No adapter was attached during calibration. The detailed lifecycle is in [calibration-summary.json](calibration-summary.json) and [serving.md](serving.md). Separate safety allowances remain estimates, not measured charges.

## Chart limitations

The preserved hill-climb images contain baseline measurements only. No paired interval is supplied. The two B-code points are the same capture evaluated for two admission rules, not two trained packages. Preserved Pareto images have no cost or latency points: those fields were absent from the original baseline ledger. Their empty latency axes include negative tick labels; these are plotting defaults, not observations. New client-latency summaries are in the additive JSON report; they do not retroactively alter any gate.

## Do

### 1. Read the slot decision

**Do this:** Follow the [gate outcomes](gates.md) and use the saved-ledger command in its hands-on step.

**You should see:** Seven slot dispositions, with no adapter or final-result claim.

**What just happened:** You traced a measured score to its admission decision.

**If it goes wrong:** Check the [preservation manifest](report-manifest.json) and restore missing evidence before interpreting a result.

## Sources

- [Frozen execution plan](../../../docs/T90-PLAN.md).
- Per-pack byte-preserved ledgers and measurement vectors.
- [Frontier summary](frontier-summary.json).
- [File preservation manifest](report-manifest.json).
