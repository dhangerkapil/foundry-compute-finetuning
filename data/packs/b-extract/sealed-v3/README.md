# b-extract sealed-v3 set (round 3, task T81)

This folder holds the sealed round-3 evaluation set for the `b-extract` pack: 100 realistic packets with gold labels in the round-3 schemas.

## Agent-written, not human gold

These items and their labels were written by an AI agent acting as the set's author, not by human subject-matter experts. Treat the gold as agent-written. An independent reviewer spot-checks at least 10% of the gold labels before the set counts as accepted.

## How it was written

- `author.py` is a deterministic script (fixed seed). It composes each packet from hand-written text fragments and computes the gold labels from the same facts it renders, so every gold value is recoverable from the packet.
- It was written blind to the round-3 training generator (generator 1.0), before that generator was committed. The author did not read the generator code or its outputs.
- `author.py` also writes the public round-3 contract for this pack: `data/schemas/round3/b-extract.<subtask>.schema.json` and `data/prompts/round3/b-extract.<subtask>.system.txt`. Do not rerun it casually: it would rewrite those shared files.
- Packet format follows the round-3 build specification (not published) (internal build note omitted): one header line `=== Document k of n: <type>, <date>, <source> ===` per document, `source_document` per extracted value, and a `consistency` list.
- Integrity checks: `.venv/Scripts/python.exe scripts/check_sealed_v3.py b-extract` (aggregates only).

Files: `src.jsonl` (id, subtask, renderer, difficulty, packet text, gold), `sealed.jsonl` (chat format), `sealed.meta.jsonl` (gold and composition metadata), `checks.json` (validation and composition numbers), `scan_v31.py`, `scan_v32.py` and `scan_v33.py` (coherence scans; the latest rewrites `checks.json`).

## Composition (from checks.json, version 3.3)

Exact tokens: `tiktoken` 0.12.0, `o200k_harmony`, user text only. UNKNOWN share is the business-value share computed as in `scripts/measure_complexity.py` (it skips `source_document` and the `consistency` block).

| Subtask | Cases | Tokens median (p90) | Spec target median (p90) | Documents per case | UNKNOWN share | Structure |
|---|---|---|---|---|---|---|
| complaint | 30 | 929 (1,486) | 900 (1,800) | 2 to 5, mean 3.5 | 6.4% | issues 1 to 4 (mean 2.1); contacts mean 3.1 |
| fnol | 25 | 792 (982) | 700 (1,400) | 2 to 4, mean 3.2 | 19.6% | prior-loss, lapsed-policy and third-party distractors |
| submission | 25 | 3,136 (3,903) | 2,500 (5,000) | 4 to 5, mean 4.8 | 1.8% | locations 5 to 40 (mean 21.5); losses 0 to 30 (mean 11.2) |
| kyc_loan | 20 | 2,489 (3,290) | 2,000 (4,000) | 4 to 8, mean 6.6 | 5.1% (target 5 to 12%) | applicants 1 to 2 (mean 1.5); owners 0 to 4; income lines 1 to 5 |

- Novel layouts: 33% overall (target at least 25%).
- Locales: US and UK in every subtask; EU in kyc_loan.
- Noise: quoted threads, customer corrections, OCR on scans, subtotal rows, broken table alignment, values in thousands, loss runs with different valuation dates, superseded earlier valuations, stale pay stubs, name variants and duplicated attachments.
- Every case is at or below 12,000 tokens (largest full case 11,405 with the system prompt). All checks in `scripts/check_sealed_v3.py` pass with 0 failures.

## Version 3.1 reissue (pre-scoring)

Version 3.0 is kept in git at commit 4704025. An independent reviewer reviewed it before any model was scored and found four problems. The lead approved a versioned reissue, so this is version 3.1. No model has been scored on either version.

Timing: the set was written and reissued on 12 December 2026, after generator 1.0 was committed at 01:53 local time. It stays blind to that generator: the author never read the generator code or its outputs.

What changed and why:

- **F455 (gold not in the packet).** The mobile app FNOL screen never showed an estimate, but the gold copied one. The app screen now shows its estimate field ("--" when empty), so the gold matches what is written. A scan checks every non-UNKNOWN text value against its cited document. It also found that the social media complaint layout did not always name the product; that layout now names it.
- **F456 (service failures in filler).** Some tone sentences described real service failures (for example a missed call back) that were not in the gold issues. The tone list is now emotion and context only. A scan confirms no service-failure phrase appears outside a gold `poor_service` quote.
- **F458 (incoherent packets).** Complaint issue sentences are now drawn only from those that fit the product family (credit card, debit card, current account, loan or savings). FNOL follow-up lines, photo captions, estimate lines, prior losses and injuries now follow the loss type (motor or property, and theft, glass, water, fire or storm). US motor descriptions use US terms. A scan confirms no motor words in property packets and no property words in motor packets.
- **F459 (short packets).** Content was added that real files carry, not padding: customer background and detail per issue, a fuller holding reply (UK: eight weeks and Financial Ombudsman Service; US: CFPB), structured call and case notes, and contact history lines in follow-ups, a statement-lines table of the disputed amounts, a short call transcript excerpt (security checks only, no new issue) and a "what happens next" paragraph in the holding reply. FNOL: an adjuster first-contact file note in most cases (cover, excess, checks, questions asked, next steps; no amounts or contact numbers), a "how to send documents" line in the acknowledgement, vehicle or property details, third-party details, emergency action, a cover check, a policy schedule excerpt and next steps in the acknowledgement, and a short police summary. Submissions: operations, risk and loss commentary and requested coverage in the broker email, loss run notes and expiring terms. KYC: declared assets and liabilities, housing and declarations, longer statements (32 to 50 rows), payslips with YTD deductions, a registry extract with the ownership table, and a fuller cover note and employer letter. KYC also gains real gaps: some applications give no loan purpose, and more applicants give no employer.

Item ids, counts and the subtask split are unchanged. The public schemas and prompts are byte-identical to version 3.0. The items themselves are new draws from the same script, so per-item text and gold differ from version 3.0. `scan_v31.py` reruns the scans and rewrites `checks.json`.

## Version 3.2 reissue (pre-scoring)

Version 3.1 is kept in git at commit 99cd587, with its hashes in `data/packs/SEALED-V3.1.sha256`. An independent reviewer reviewed it in round 2, before any model was scored, and found two problems. The lead approved a versioned reissue, so this is version 3.2. No model has been scored on any version. The author still never read the round-3 generator code or its outputs.

What changed and why:

- **F458 (cross-document coherence).**
  - Submissions: the current valuation date is drawn first and every loss falls before it and inside its policy period. An older valuation now lists only losses known at its own date, with lower paid, a higher case reserve and status open where it differs; the gold `consistency` list names each changed field (paid, reserved or status). The broker email is dated after every valuation, so its loss commentary never mentions a later event.
  - KYC payroll: each applicant has one employer, employee ID, bank account ending and locale-correct tax field (US filing status, UK tax code, EU tax basis). Pay dates sit on the pay-frequency grid, consecutive payslips are one period apart, and regular-pay YTD grows by exactly the period pay (it resets in January). Bank statement payroll credits fall on the same pay dates, net as on the payslips, to the same account.
  - KYC identity scans: licence class, restrictions and donor fields appear only on driving licences. Passports show type and country code. Residence permits show permit type. Passports and permits no longer show an address.
  - Complaints: when the first contact is a scanned letter (logged 2 to 5 days after it was written), the next contact now comes after that log date.
  - FNOL: photo timestamps never fall after the photo index date.
- **F459 (complexity).** Only content real files carry was added. FNOL: a witness statement, a third-party insurer letter and a fuller police report narrative (parties, road and lighting, or point of entry), still within 2 to 4 documents. Submissions: more locations (mean 21.5, up to 40), floor area and protection-class columns in the schedule, and reported date and location columns in loss runs. KYC: more two-applicant entity cases, a business account statement for most entities, two-month personal statements in some cases, and a supplier and receipts mix in business statements. The two largest schedules carry shorter loss histories so every complete case stays under 12,000 tokens.

`scan_v32.py` keeps every v3.1 scan and adds these checks, all with 0 failures: header and body dates against the document date (2,341 date checks, allowing stated future terms such as expiry, effective and note dates), complaint contact order (30), FNOL documents after the loss date (80), loss and reported dates against valuation and policy period (608 table dates, 281 gold rows), submission after every valuation (46), ID field conditioning (23 non-licence scans), tax field locale (27 payslips) and payroll continuity (13 consecutive payslip pairs). It rewrites `checks.json`. `scan_v31.py` is kept unchanged.

Item ids, counts and the subtask split are unchanged. The public schemas and prompts are byte-identical to version 3.1. Per-item text and gold differ from version 3.1.

## Version 3.3 reissue (pre-scoring)

Version 3.2 is kept in git at commit 92dfd37, with its hashes in `data/packs/SEALED-V3.2.sha256`. An independent reviewer reviewed it in round 3, before any model was scored, and found more cross-document defects. The lead approved a versioned reissue, so this is version 3.3. No model has been scored on any version. The author still never read the round-3 generator code or its outputs.

What changed and why (all part of **F458, cross-document coherence**):

- **Payslip net pay.** Net pay was a fixed 72% of gross while the listed deductions came to a different total (for example gross 7,291.67 less 1,677.08 of deductions, but net 5,250.00). Now each deduction is rounded to the cent and net is gross less their sum, exactly. YTD deductions and YTD regular pay are built from the same per-period figures and the number of periods to date, including a pay rise part way through the year. Bank payroll credits carry that same net.
- **Biweekly pay schedule.** Biweekly applicants got weekly bank payroll credits, and the stub dates were not in phase with them. Each applicant now has one pay schedule (weekly, biweekly, semi-monthly or monthly) with a fixed biweekly phase. Payslip dates and bank payroll credits both come from it.
- **FNOL received before the loss.** In two cases a call note was logged earlier on the same day than the stated loss time. The receipt time is now always after the stated loss time (and after a corrected time where the caller corrects it). A late-evening loss is reported the next day, and every later document moves with it. Photo times on the loss date fall after the loss.
- **Other shared facts found in the audit.** One excess per FNOL case (it was sometimes drawn twice with different values), one insured email domain across documents, a broker office line that differs from the insurer line, and third parties, witnesses, handlers and officers who never share the insured's surname.

Cases changed: all 20 kyc_loan cases (payslip and bank statement figures and dates) and 12 FNOL cases (0036 to 0039, 0041, 0042, 0044, 0047, 0050 to 0052, 0054). Gold changed in only two kyc_loan cases (document dates of biweekly payslips). Income gold is gross per period, so it did not change. Every complaint and submission item is byte-identical to version 3.2. Item ids, counts, subtasks and the difficulty mix are unchanged. The public schemas and prompts are byte-identical.

`scan_v33.py` keeps every v3.2 scan and adds these checks, all with 0 failures on version 3.3: payslip net equals gross less deductions (27 payslips), YTD regular pay (27) and YTD deductions (81), payroll credits equal payslip net and fall on the schedule (49 credits in 13 statements), credit intervals match the frequency (36), payslip dates appear as credits (16) and complete schedules (8), FNOL receipt after the stated loss time (5 cases with a same-day time), document order (25), photo times (18), acknowledgement report date (9), one excess (25), one insured email (25), broker line (2) and other-person surnames (39). Run against the version 3.2 file, the same new checks flag 27 payslip net failures, 81 YTD deduction failures, 8 off-schedule credits, 15 wrong intervals, 3 incomplete schedules, 2 receipts before the loss, 4 photo times, 5 excess, 1 email, 2 broker line and 3 surname failures.

## Limits

- Medians meet the spec for every subtask: complaint 929 (900), fnol 792 (700), submission 3,136 (2,500), kyc_loan 2,489 (2,000).
- The p90 targets are still missed. FNOL p90 is 982 against 1,400: the 2 to 4 document limit and short first notices cap the tail, and we did not pad. Submission p90 is 3,903 against 5,000: larger schedules would break the 12,000-token ceiling for the complete case. Kyc_loan p90 is 3,290 against 4,000. Complaint p90 is 1,486 against 1,800.
- kyc_loan UNKNOWN share is 5.1%, just inside the 5 to 12% target. Submission UNKNOWN share is 1.8%; the spec sets no share for it.
- The difficulty mix is uneven: 17 of 25 submissions are tagged `missing`, and kyc_loan has no `clean` or `ambiguous` cases.
- The coherence scans are pattern based. They show the reported defect classes are gone; they do not prove every packet is realistic. The reviewer's spot-check still applies.
- The lead writes the version 3.3 hash manifest, `data/packs/SEALED-V3.sha256`. Version 3.2 hashes are kept in `data/packs/SEALED-V3.2.sha256` and version 3.1 hashes in `data/packs/SEALED-V3.1.sha256`.
- Gold is agent-written. A confirmed gold error is the only reason to change an item.
- The FNOL receipt check needs a stated time on the loss date, so it runs on 5 cases; the others are checked by date only. Photos may be taken before the claim is reported, which is realistic, but never before the loss.
- All names, firms, carriers, brokers and identifiers are invented. Emails use `example.*` domains and phones use 555-01xx. No ACORD form is copied.
## Sealing

- Only the set's author, an independent reviewer and evaluation code read these items. The generator 1.0 author must not open them.
- The SHA-256 hashes are in `data/packs/SEALED-V3.sha256`. Check them with `python scripts/sealed_v3_hashes.py`.
- After the freeze, an item changes only to fix a gold error the reviewer confirms. Each fix is logged with before and after, and the manifest is rewritten.
- The set is scored once per model. It is never used to choose data, prompts, epochs or learning rates.
