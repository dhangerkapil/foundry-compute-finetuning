# b-code sealed-v3

This folder holds the round-3 sealed set for the b-code pack. It has 100 packets with gold codes.

Agent-written, not human gold.

## How it was written

- `author.py` builds every packet. It is deterministic: one fixed seed, and the output is the same on every run and under any `PYTHONHASHSEED`.
- It composes each packet from hand-written fragments: customer sentences, call notes, holding replies, broker emails, schedules of values, loss runs, prior coverage summaries and large loss reports.
- The gold is computed in code from the same facts that drive the text. The text is never parsed to get the gold.
- It was written blind to the round-3 training generator. The author did not open the generator, its outputs, or other packs' round-3 or sealed sets. The a-extract sealed-v3 `author.py` and `checks.json` were read only as a format reference.
- Timing, stated plainly: `author.py` was started on 11 December, before generator 1.0 was committed (12 December, 01:53 local). It was finished and run on 12 December, after generator 1.0 existed, still without reading it.
- Run it from the repo root: `.venv\Scripts\python.exe data\packs\b-code\sealed-v3\author.py`. It calls `.venv-measure` for exact token counts.

## Files

- `src.jsonl`: id, subtask, renderer, difficulty and packet text.
- `sealed.jsonl`: chat records (system prompt from `data/prompts/round3`, packet, gold JSON).
- `sealed.meta.jsonl`: id, subtask, difficulty, renderer, gold and metadata (locale, channels, documents, novel layout, noise, superseded, root causes; for submissions also business, policy years, effective date, valuation date and per-row claim, peril, line, date and status).
- `scan_v33.py`: the v3.3 cross-document coherence scan (see below). It keeps every v3.2 check and adds two. Run it with `.venv\Scripts\python.exe`; it exits 1 on any failure. Pass a `src.jsonl` and a `sealed.meta.jsonl` path to scan another copy.
- `scan_v32.py`: the v3.2 scan, kept for the record.
- `checks.json`: validation counts and measured composition.

## Composition (measured, from checks.json)

Tokens are exact o200k_harmony counts of the packet text.

| Subtask | n | Tokens median | Tokens p90 | Max | Docs mean (range) | Labels per case | Multi-label share |
|---|---|---|---|---|---|---|---|
| complaint_us | 25 | 1,314 | 1,998 | 2,592 | 4.12 (2 to 5) | 2.48 | 0.76 |
| complaint_uk | 25 | 1,232 | 1,863 | 2,208 | 4.28 (2 to 5) | 2.36 | 0.76 |
| peril | 25 | 3,129 | 6,185 | 6,352 | 3.72 (3 to 5) | 5.76 | 0.84 |
| lob | 25 | 3,558 | 5,579 | 6,699 | 4.24 (3 to 5) | 1.88 | 0.40 |

These are v3.3 figures. The p90 uses the same rank as `scripts/measure_complexity.py` (its `summarise` function gives the same numbers). `scripts/check_sealed_v3.py b-code` takes p90 at a slightly lower rank, so it reports p90 of 1,886, 1,821, 5,379 and 5,332 for the same items. Both use exact tokens.

- Difficulty per subtask: 8 clean, 6 noisy, 4 ambiguous, 4 missing, 3 adversarial (the a-extract mix).
- Novel layouts: 51% of all cases (SMS threads, app screenshots, handwritten faxes, ticket and CRM exports, fax and portal loss runs, spreadsheet pastes, portal checkbox forms).
- Locales: complaints are US (CFPB codes) or UK (FCA codes). Peril and lob use US, UK and EU packets.
- Peril packets have 0 to 40 loss rows (median 15). Lob packets have 3 to 40 loss rows (median 17). Schedules of values have a median of 45 location rows in peril and 35.5 in lob.
- Validation: 0 schema failures, 0 codes outside the taxonomies, 0 recoverability failures, 0 header failures, 0 duplicates, 0 PAN-like digit runs, 0 bad phones, 0 non-example emails. Every case is under 12,000 tokens. The largest full case (system prompt, packet and answer) is 8,380 tokens.

## Version 3.1 reissue (pre-scoring)

This folder now holds sealed-v3.1 for b-code. The frozen v3.0 set stays in git at commit 4704025. No model had been scored on it.

Why it was reissued:

- F456: complaint filler raised real service failures that the gold did not code. For example, a current account case complained about repeated failed call backs, but the gold left out the customer support code (FCA-PCA-06). An independent reviewer found this and related defects.
- F459: token lengths and other composition figures were below the targets in `the round-3 build specification (not published)`.

What changed in `author.py`:

- Tone, background and impact sentences are now neutral. They state feelings, context and consequences only. They no longer mention hold times, missed call backs, unanswered messages, chat bots or conflicting answers. Service failure now appears only through a bank issue whose code is in the gold (for example FCA-PCA-06).
- One issue text was trimmed for the same reason (a frozen wallet complaint no longer adds a point about automated replies).
- Each complaint goes to one firm, and every issue comes from a product family that firm offers. Card, bureau, bank, collector, transfer, mortgage, loan, student loan, auto and prepaid families are separate in the US. In the UK, current account, overdraft, debit card, payments, packaged account and cash machine issues share a bank family; motor, travel, pet and home insurance share an insurer family. This removes mixes such as overdraft fees in a personal loan complaint.
- Earlier resolved problems and quoted old emails also come from the same family, so they read as plausible history.
- Merchants fit the sentence they appear in: retailers for purchases, subscriptions for recurring debits, lenders for credit inquiries. A debt collection complaint names the collector it is sent to.
- Firm letters and call notes restate issues in the firm's voice ("your card", not "my card").
- Complaints are fuller: a key dates line built from the issue facts, a remedy request, more issue detail, longer neutral context, and more four and five document files. About a third of complainants write a long letter.
- Call notes record account checks and next steps. Holding replies explain how the case will be reviewed. None of this raises an issue.
- Submissions are fuller: more loss rows, larger schedules of values, a short description of the insured's operations, and broker comments on the largest claims. The comments repeat the loss run description of a claim that is already listed, so they add no peril. Vague rows explained in a large loss report are never commented on.
- A kitchen hood sentence in peril emails now appears only for restaurants and hotels.

What did not change: the 100 ids, the subtask split (25 each), the difficulty mix, the gold rules below, and the frozen prompts and schemas in `data/prompts/round3` and `data/schemas/round3` (byte-identical to the v3.0 commit).

Timing: v3.1 was reissued on 12 December 2026. Generator 1.0 had been committed at 01:53 local that day. The author still did not open the generator or its outputs.

Checks run on v3.1:

- `author.py` validation and `scripts/check_sealed_v3.py b-code`: 0 failures.
- A keyword scan of every customer-written complaint document for service-failure wording (hold, call back, no reply, automated replies, chat bot, escalated, conflicting answers, and similar). It found no case where such text appears without a matching service code. The only hits were "after I lost my job" inside a hardship issue, which is that issue's own fact.
- A scan for product words (overdraft, mortgage, escrow, student loan, repossession, prepaid, credit report, vet, motor, travel, remittance) without a matching gold code. The only hit was one quoted old email that the customer says was sorted out, which the prompt says not to code.

## Version 3.2 reissue (pre-scoring)

This folder now holds sealed-v3.2 for b-code. The v3.1 set stays in git at commit 99cd587, with its hashes in `data/packs/SEALED-V3.1.sha256`. No model had been scored on v3.1. The lead logged the reissue decision.

Why it was reissued:

- F458: facts did not agree across documents. For example, one packet was received in early November and its loss run was valued in October, yet the loss run listed a closed claim with a December loss date, and a large loss report already described it. Loss dates were drawn on their own, not from the packet's receipt and valuation dates.
- F459: complaint and submission token p90 values were below the targets in `the round-3 build specification (not published)` (complaints 1,800; submissions 5,000).

What changed in `author.py` for F458:

- Each submission now has one timeline, built first: effective date, receipt date, valuation date (3 to 25 days before receipt) and the policy years the loss runs cover (three or five, the same number the broker email states). Every loss date falls inside those policy years and at least 10 days before the valuation date. The earlier valuation shows only claims dated before it.
- Claim status fits the claim's age. A loss less than 90 days before the valuation date is open. Reopened claims are more than 400 days old. An earlier valuation shows a claim as open if it was less than 120 days old at that date.
- A large loss report says "Repairs complete" only for a closed claim. Its loss dates, and the broker's comments on the largest claims, match the loss run.
- Construction fits the building: buildings over three stories are masonry non-combustible, modified fire resistive or fire resistive, never frame, joisted masonry or plain non-combustible. Yards, garages, terminals and equipment storage are one story.
- Every complaint event (a transaction, payment, debit or application) is at least 25 days before the first contact, so durations the customer states ("it took three weeks") fit. Follow-up wording no longer says a new issue "came up since my last message".
- Each complaint keeps one customer, one address, one account ending and one complaints handler across all its documents.

What changed for F459:

- 10 of 25 complaint files in each locale are long files. They raise two to four issues over four or five contacts, and later customer contacts recount the contact history with the dates of the earlier documents.
- 5 of 25 peril and 5 of 25 lob packets are large accounts: 26 to 40 loss rows across two carriers and a schedule of 50 to 70 locations. These are real account sizes, not repeated text.

New check, `scan_v32.py`. It reads the rendered packets and checks, for every item: header dates in order; no document mentions a date after its own date (a future policy effective date is allowed); complaint events before first contact; holding replies after the first contact and quoting its date; one firm and one customer per complaint; issues from one product family; loss dates before the valuation date; valuation before receipt; losses inside the stated policy years; claim number years matching loss dates; recent losses open; large loss reports and broker comments matching the loss run; each loss description naming a cause that fits its peril family (an independent keyword list); each loss line fitting its peril; occupancy fitting the business; construction fitting stories; requested lines fitting the business. Result on v3.2: 0 failures across all 17 classes.

What did not change: the 100 ids, the subtask split (25 each), the difficulty mix, the gold rules below, and the frozen prompts and schemas (byte-identical to HEAD; `git diff --stat data/schemas data/prompts` is empty).

Timing: v3.2 was reissued on 12 December 2026. The author still did not open the generator or its outputs.

## Version 3.3 reissue (pre-scoring)

This folder now holds sealed-v3.3 for b-code. The v3.2 set stays in git at commit 92dfd37, with its hashes in `data/packs/SEALED-V3.2.sha256`. No model had been scored on v3.2. The lead logged the reissue decision and rewrites the hashes for 3.3.

Why it was reissued:

- F458 item 5: limits on the prior coverage summary did not fit the line. For example, WC/EL showed "Blanket per SOV", Umbrella showed "Statutory / 1,000,000", and Property and CGL showed "Statutory / 1,000,000". Each row drew its limit from one shared list. `scan_v33.py` finds 110 of 128 rows in v3.2 that do not fit their line.
- F458 item 6: secure message threads went back in time with no date change, for example 18:27, 14:51, 19:25, 11:05. Each message drew its time on its own. `scan_v33.py` finds 8 such threads in v3.2.
- F475: the Limits section gave a complaint multi-label share of 0.60 to 0.68, but the composition table shows 0.76.

What changed in `author.py`:

- `prior_doc` now calls `limit_for`, which picks a limit form for the row's line: Property "Blanket per SOV" (with or without an AOP deductible); CGL "1,000,000 each occurrence / 2,000,000 aggregate" or similar; WC/EL "Statutory / EL 1,000,000 / 1,000,000 / 1,000,000" (each accident, disease policy limit, disease each employee); Umbrella "5,000,000 xs primary" or "10,000,000 each occurrence / aggregate"; Business Auto "1,000,000 CSL"; Cyber and professional liability aggregate or per-claim limits; cargo per conveyance; equipment per item or per loss; BOP building and BPP per SOV with a liability limit; Crime per occurrence or per loss. A v3.2 value that already fit its line is kept.
- `cust_sms` sorts the message times so a thread runs forward through one day (07:00 to 23:00), with no two messages at the same minute. No thread spans days, so no date lines were added.
- The random draws are the same as in v3.2, in the same order, so every other fact in the pack is unchanged. Only the limit cells of prior coverage summaries (7 peril and 19 lob packets) and the times in secure message threads (5 complaint_us and 2 complaint_uk packets) differ from v3.2. All 100 gold targets are identical to v3.2. No limit text is evidence for a lob label, so the lob gold did not need rechecking beyond that.

New checks in `scan_v33.py`, written independently of `author.py`:

- `prior_limits_fit_line`: every row of every prior coverage summary has a limit form allowed for its line.
- `thread_times_forward`: inside each chat transcript, secure message thread, ticket export and call note, timestamps never go backwards. A short line with a date starts a new day. Call notes carry no timestamps, so 39 documents are checked (25 chats, 8 secure message threads, 6 ticket exports).

Result on v3.3: 0 failures across all 19 classes (128 limit rows, 39 thread documents). Result on the v3.2 files: 118 failures, all in the two new classes (110 limit rows in 26 packets, 8 threads in 7 packets); the 17 v3.2 classes still pass. `scripts/check_sealed_v3.py b-code`: 0 failures, every full case at most 8,380 tokens.

What did not change: the 100 ids, the subtask split (25 each), the difficulty mix, the gold, the gold rules below, and the frozen prompts and schemas.

Timing: v3.3 was reissued on 12 December 2026. The author still did not open the generator or its outputs.

## Gold rules

- The gold follows each system prompt and schema. Every target is `{"code": [...]}`.
- US complaints: codes in the order first raised. UK complaints: the primary root cause first (the issue the customer calls the main one, else the first raised), then the rest in order first raised. The FCA root-cause category is kept in the metadata, not in the gold, because the schema has only `code`.
- Only the customer's own messages raise issues. Call notes, CRM exports and holding replies only repeat them. Quoted older emails and past resolved problems are noise and are not coded.
- Peril: the sorted distinct perils of the claims in the loss runs. Earlier valuations and duplicate attachments add nothing. Vague rows are explained by claim number in a large loss report.
- Lob: the sorted lines the broker asks to quote now. A follow-up email can add or drop a line. Lines placed elsewhere, prior coverage and loss runs for other lines add nothing.

## Limits

- Token targets are met by the v3.3 figures above. With 25 items per subtask, p90 rests on the third largest item, so it is sensitive to a few long cases. The long tail is assigned (10 of 25 complaints, 5 of 25 submissions), not sampled.
- Loss rows (up to 40) and schedule rows (up to 70) in large accounts go past the spec's 0 to 30 and 5 to 40 ranges. This was already true in v3.1.
- Lob multi-label share is 0.40, inside the 30 to 50% target. Peril cases code every peril in the loss run, so they are mostly multi-label.
- Complaint multi-label share is 0.76 for both complaint_us and complaint_uk. That is 1 point above the 60 to 75% target. Families with few issues (for example student loans or remittance) can only give one or two codes.
- US complaints and UK complaints use one issue bank each, so some issue sentences repeat across cases with different amounts, dates and firms.
- The noise is fragment-based. It does not reproduce real scanned documents.
- The gold was checked by code and keyword scans only. The scans catch listed wording, not every way a customer could hint at another issue. No human has reviewed it yet.
- Customer contacts that add no new issue can read as repetitive, because they draw on the same neutral pools.
- `scripts/measure_complexity.py` has no pack or split filter and writes to `evidence/complexity`, so it was not run as a script for this folder. Its `summarise` function was called in memory with `.venv-measure` (exact tokens) and matches `checks.json`.
- `scan_v33.py` checks the classes it lists. It parses the date formats the author writes. A UK header with no year is placed in the year that keeps headers in order. It does not judge prose plausibility beyond those classes, and no human has read every packet.
- Prior coverage limits are typical forms per line. They are not tied to the schedule of values or to premium size. Secure message threads all fall within one day.
- Secure message threads still label the customer as either "Me" or their first name, as in v3.2.
- The complaint money figures are independent per issue. Nothing ties them to a stated balance or statement total, because the packets do not show balances.

## Sealing rules

- Only the set's author, an independent reviewer and evaluation code read the items. The training-data author must not open them.
- Round-3 training-data authors must not open them.
- The set is scored once per model. It is never used to choose data, prompts, epochs or learning rates.
- After freeze, items change only for gold errors the reviewer confirms. Each change is logged with the item id, the old and new gold, and the reason.
