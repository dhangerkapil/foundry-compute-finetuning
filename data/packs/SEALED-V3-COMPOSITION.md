# Sealed-v3 composition against the round-3 targets (version 3.3)

This page compares the measured composition of every sealed-v3 subtask with every target in the round-3 build specification (not published) (internal build note omitted): tokens, documents per case, UNKNOWN share, structural shares and row counts. It answers review finding F459. The acceptance bar it is judged against is written in the spec's "Sealed-v3 sets" section (lead decision, task T81).

How measured: `scripts/measure_complexity.py` (`summarise`) run in memory on 12 December 2026 with `tiktoken` 0.12.0 and `o200k_harmony` (exact counts, packet text only). Structural shares come from each pack's `checks.json`, which the author scripts compute from the same facts they render. Aggregates only; no item text, id or gold value. Unknown share uses business values only (the corrected F461 denominator). `scripts/check_sealed_v3.py` uses a nearest-rank p90, so its p90s differ from these by a few tokens.

The sets were written for realism first. No item was written or chosen with a model, and no model has been scored on any sealed-v3 version.

Status key: **met**; **tail short** (p90 below target, an accepted deviation); **over** (above a band or row range, reported, not tuned); **short** (a lower bound not met; none remain).

## Card disputes (a-extract dispute, a-code dispute)

| Target (spec section 1) | a-extract dispute (n 34) | a-code dispute (n 25) | Status |
|---|---|---|---|
| Tokens median 1,500 | 1,725 | 1,632 | met |
| Tokens p90 3,000 | 3,652 | 2,971 | a-extract over; a-code 1% tail short |
| Documents 3 to 6 | 3 to 6, mean 4.76 | 3 to 6, mean 5.08 | met |
| Merchant reply 60% | 62% (21 of 34) | 64% | met |
| Receipt or cancellation proof 40% | 41% (14 of 34) | 44% | met |
| Superseded document 15% | 15% | 16% | met |
| Transactions 1 to 5 | 1 to 5 | 1 to 3 | met |
| UNKNOWN 8 to 15% | 10.9% | n/a (coding) | met |
| Multi-label at case level 25 to 35% | multi-issue 38% (no coding subtask) | 28% | a-extract over, reported |

## Securities settlement (a-extract settlement, a-code settlement_break)

| Target (spec section 2) | a-extract settlement (n 33) | a-code settlement_break (n 25) | Status |
|---|---|---|---|
| Tokens median 1,200 | 1,696 | 1,840 | met |
| Tokens p90 2,500 | 2,315 | 2,361 | tail short (7% and 6%) |
| Status advices 2 to 6 | timeline 2 to 5 lines | 2 to 6 advices | met |
| Desk chat 40% | 45% | 40% | met |
| Partial settlement 20 to 30% | 24% | 20% | met |
| Multi-reason 30% | 55% | n/a | over, reported |
| Coding multi-label 25 to 35% | n/a | 32% | met |
| Duplicate advice, out of order, cancel and re-send | 30%, 64%, present | 20%, 68%, 12% | met (noise present) |

## Descriptors and MCC (a-extract descriptor, a-code mcc)

| Target (spec section 1b) | Measured | Status |
|---|---|---|
| Descriptor: single line, realistic variants | median 18 tokens, 13 variants, n 33 | met |
| MCC: 2 to 3 documents | 2 to 3, mean 2.80, n 50 | met |
| MCC tokens median 500 (p90 900) | 538 (663) | median met; tail short 26% |
| MCC single label; mixed-business 10 to 15% | single label; 14% | met |

## Complaints (b-extract complaint, b-code complaint_us and complaint_uk)

| Target (spec section 3) | b-extract complaint (n 30) | b-code complaint_us (n 25) | b-code complaint_uk (n 25) | Status |
|---|---|---|---|---|
| Tokens median 900 | 929 | 1,314 | 1,232 | met |
| Tokens p90 1,800 | 1,486 | 1,998 | 1,863 | b-extract tail short 17% |
| Documents 2 to 5 | 2 to 5, mean 3.50 | 2 to 5, mean 4.12 | 2 to 5, mean 4.28 | met |
| Multi-issue 60 to 75%, mean 2 to 3 | 70%, mean 2.13 | 76%, mean 2.48 | 76%, mean 2.36 | b-code 1 point over |

## FNOL and commercial submissions (b-extract fnol and submission, b-code peril and lob)

| Target (spec section 4) | Measured | Status |
|---|---|---|
| FNOL documents 2 to 4 | 2 to 4, mean 3.20 (n 25) | met |
| FNOL tokens median 700 (p90 1,400) | 792 (985) | median met; **tail short 30%** |
| Submission documents 3 to 5 | b-extract 4 to 5; b-code peril 3 to 5, lob 3 to 5 | met |
| Submission tokens median 2,500 (p90 5,000) | b-extract 3,136 (3,943); peril 3,129 (6,185); lob 3,558 (5,579) | medians met; b-extract tail short 21% |
| Location rows 5 to 40 | b-extract 5 to 40; b-code SOV median 45 (peril), 35.5 (lob) | b-code peril over |
| Loss rows 0 to 30 | b-extract 0 to 30; b-code up to 40 | b-code over |
| Lines of business multi-label 30 to 50% | lob 40% | met |
| Peril multi-label at case level | 84% | met (no band) |

## KYC and loan (b-extract kyc_loan)

| Target (spec section 5) | Measured (n 20) | Status |
|---|---|---|
| Documents 4 to 8 | 4 to 8, mean 6.55 | met |
| Tokens median 2,000 (p90 4,000) | 2,489 (3,290) | median met; tail short 18% |
| Applicants 1 to 2; beneficial owners 0 to 4 | 1 to 2; 0 to 4 | met |
| UNKNOWN 5 to 12% | 5.1% | met |

## Lead disposition of the remaining deviations

- Every median, every UNKNOWN band, every documents-per-case range and every lower-bound structural share is met. This is the acceptance bar now written in the spec's "Sealed-v3 sets" section.
- Seven p90s are below target (tail short). The largest gap is FNOL (985 against 1,400). The spec limits FNOL to 2 to 4 documents, and the long FNOL cases already carry witness statements, third-party letters and police summaries; a longer tail would be filler, which spec rule 1 forbids. The submission tail is held down by the 12,000-token case ceiling (spec rule 6): the largest complete b-extract case is 11,405 tokens.
- Some subtasks run over a band: a-extract dispute tokens and multi-issue share, a-extract settlement multi-reason share, b-code complaint multi-label (1 point), and b-code row counts. These are reported, not tuned.
- These are disclosed limits of an agent-written set. Reports that use sealed-v3 must cite this page beside the results.

## Version history

| Version | Commit | Manifest | Why |
|---|---|---|---|
| 3.0 | 4704025 | `SEALED-V3.0.sha256` | first freeze |
| 3.1 | 99cd587 | `SEALED-V3.1.sha256` | pre-scoring reissue for review-round-1 findings |
| 3.2 | 92dfd37 | `SEALED-V3.2.sha256` | pre-scoring reissue for review-round-2 findings F457, F458, F459, F471 |
| 3.3 | this commit | `SEALED-V3.sha256` | pre-scoring reissue for review-round-3 findings F457, F458, F459, F474, F475 (lead decision logged on the bus) |
