# Interpreting the complaint exact-match result

The primary `ticket_correct` metric means exact agreement with the frozen
reference, including critical fields, the proposed code and the derived ticket.
It is not a human assessment of semantic or operational correctness
([scoring contract](../../labs/lab03_trackb/run.py), [base results](base/summary.json)).

The `issues` critical field includes an ordered array of issue labels and exact
quoted evidence strings. A different verbatim quote boundary or a final period
can therefore make the entire field, and the primary ticket metric, fail even
when the quote is grounded. For example, `b-extract-test-0007` quotes the same
account-closure statement but includes its final period, which the reference
omits ([case snapshots](base/cases.jsonl),
[frozen source](../../data/packs/b-extract/test.meta.jsonl)).

The following is a **post-hoc diagnostic**, added after inspecting the first
base results. It does not replace the preregistered metric or establish a new
acceptance gate. Prompts, rules and scoring are unchanged.

| First base pass | Synthetic test | Agent-written realistic stand-ins |
|---|---:|---:|
| Cases | 90 | 6 |
| Exact issue array, including quotes and order | 0/90 | 1/6 |
| Same issue-label multiset, ignoring quote text and order | 79/90 | 4/6 |
| Every model issue quote appears verbatim in the input | 90/90 | 5/6 |
| Primary exact ticket agreement | 0/90 | 0/6 |

Counts can be checked from the [scored snapshots](base/cases.jsonl) and frozen
metadata. Alternative grounded spans have not been adjudicated by a human.
The realistic set is small and is not human gold. A later tuned model can gain
exact agreement by learning this output style; that alone would not establish
an operational accuracy gain. Read any paired interval beside the base repeat,
the grounding metric and these limitations. An independent human evaluation
remains needed (workshop evidence standard (internal build note omitted)).

## Sources

- [Track B scorer](../../labs/lab03_trackb/run.py)
- [Base summary](base/summary.json)
- [Base case snapshots](base/cases.jsonl)
- [Frozen complaint metadata](../../data/packs/b-extract/test.meta.jsonl)
- Workshop plan (internal build note omitted)
