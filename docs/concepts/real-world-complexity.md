# Are the workshop use cases real? How the data compares with real FSI work

This page explains why each workshop use case is a genuine financial-services task, what the real documents, messages and code look like, and how the workshop data compares. It is honest about the gaps. The short version: the **tasks are real**, but most round-1 and round-2 **inputs are shorter and simpler than real ones**. Real cases arrive as packets of several documents with tables and message sequences. The workshop already has miniature versions of some of this: each card dispute bundles a cardholder narrative, a transaction record and, in some cases, a merchant reply, and each commercial submission includes a location schedule and a loss-run table. Most other items are one document, and most outputs are flat records. Round 3 closes the gap in scale and structure (see the [data guide](../../data/README.md)).

All FSI pack data (Labs 1 to 4) is synthetic or agent-written. None of it is human gold, and none of it is customer data. Lab 0 is the exception: it uses the public Banking77 benchmark, described [below](#banking-intents-lab-0).

## How we measured

The script `scripts/measure_complexity.py` reads every split (round-1 train, validation, test and realistic; round-2 train and validation; sealed-v2) and writes aggregate statistics to `evidence/complexity/stats.md` and `stats.json`. It reports counts only, never item text, so the sealed-v2 sets stay sealed. It measures everything from the data: documents per case are counted from the `=== <title> ===` section headers in each input (1 when there are none), tables and table rows from the fixed-width table rules, labels per case from the gold codes, and functions per task in Lab 4 by parsing the code.

Token counts are exact, using the gpt-oss tokenizer (`o200k_harmony` in `tiktoken`). `tiktoken` has no wheel for the repository's Python 3.14 on Windows ARM64, so the script runs in a separate Python 3.12 environment pinned in `setup/requirements-measure.txt`. From the repository root:

```
py -V:3.12-64 -m venv .venv-measure
.venv-measure/Scripts/python.exe -m pip install -r setup/requirements-measure.txt
.venv-measure/Scripts/python.exe scripts/measure_complexity.py
```

An earlier draft of this page used an approximate count. Exact counts showed its errors exceeded 20% on some subtasks (for example settlement messages), so every token figure here is now exact.

Scores come from the committed scorecards in `evidence/`. Base is untuned gpt-oss-20b, tuned is the round-1 fine-tuned gpt-oss-20b, and frontier is a larger proprietary model used only as a comparator. The untuned model runs on Managed Compute and the tuned model runs serverless, so the comparison is between the model you can run without fine-tuning and the model you run after fine-tuning.

## What the workshop data looks like today

Medians are for the frozen test split. "Realistic" is the 20-item agent-written set per pack; "sealed-v2" is the 100-item agent-written set per pack.

| Use case (lab) | Input tokens, median (max) | Documents per case, mean (max) | Output structure | UNKNOWN share of fields | Labels |
|---|---|---|---|---|---|
| Card dispute extraction (1A, 3A) | 272 (654) | 2.4 (3): narrative, transaction record (rendered as a statement table in some cases, 0.43 tables per case on average), merchant reply in some | flat, 12 fields | 11% | n/a |
| Settlement exception extraction (1A, 3B) | 333 (378) | 1 | flat, 13 fields, one status | 1% | n/a |
| Card descriptor extraction (1A) | 41 (113) | 1 | flat, 10 fields | 32% | n/a |
| Complaint extraction (1B, 3C) | 123 (240) | 1 | 6 fields plus an `issues` list, mean 1.8 issues, 56% with more than one | 5% | n/a |
| First notice of loss (1B, 3D) | 127 (191) | 1 | flat, 11 fields | 16% | n/a |
| Commercial submission (1B) | 408 (576) | 1 email with 2 tables: a location schedule and a loss run by policy year (median 7, max 12 table rows) | flat, 10 fields, including totals the model must compute from the tables; no row-level output | 6% | n/a |
| KYC and loan application (1B) | 150 (209) | 1 | flat, 11 fields; one applicant, no owners | 1% | n/a |
| Merchant category (2A) | 87 (121) | 1 | one code | 10% | 282 IRS MCCs |
| Dispute category (2A) | 115 (162) | 1 | one code | 9% | 36 |
| Settlement break reason (2A) | 164 (232) | 1 | one code | 9% | 43 |
| CFPB product and issue (2B) | 100 (145) | 1 | one code | 10% | 121 |
| FCA complaint category slice (2B) | 100 (120) | 1 | one code | 10% | 40 |
| Peril (2B) | 63 (87) | 1 | one code | 10% | 84 |
| Line of business (2B) | 45 (88) | 1 | one code | 10% | 16 |
| Banking intent (Lab 0) | 10.5 (49) | 1 | one intent | none | 77 |
| Finance code repair (Lab 4) | prompt 79 (120); code 3.5 non-blank lines (max 12). Realistic cohort: prompt 100 (147); code 7 lines (max 9) | 1 file, 1 function | one seeded edit, 3 hidden tests | n/a | n/a |

Lab 4 figures are for the test split (10 synthetic and 10 realistic tasks); the training split's longest function has 13 non-blank lines. Every code-pack item has exactly one gold label (measured multi-label share 0%). The sealed-v2 inputs use more layouts and some are longer (for example b-code medians of 189 to 207 tokens per subtask), but they are still one document per case except for a few disputes (sealed-v2 disputes average 1.1 documents). The round-2 validation splits have the same shape as round-1 test (for example disputes 2.1 documents on average, submissions 2 tables).

### Scores on each lab's primary metric

| Lab | Primary metric | Base: test / realistic | Tuned: test / realistic | Frontier: test / realistic | Flag |
|---|---|---|---|---|---|
| 0 Banking intents | accuracy | 0.83 / n/a | 0.71 / n/a | 0.85 (gpt-6-astra) / n/a | inputs far shorter than real contact-centre text |
| 1A extraction | field F1 (record exact match) | **0.95** (0.51) / **0.92** (0.45) | 0.96 (0.78) / 0.96 (0.65) | 0.99 (0.90) / 0.97 (0.75) | **base 90% or more on field F1**; inputs simpler than real |
| 1B extraction | field F1 (record exact match) | **0.93** (0.46) / **0.91** (0.35) | 0.99 (0.92) / 0.92 (0.35) | 0.96 (0.67) / 0.93 (0.55) | **base 90% or more on field F1**; inputs simpler than real |
| 2A codes | accuracy | 0.72 / **0.95** | 0.92 / 1.00 | 0.96 / 1.00 | **base 90% or more on the realistic set**; single label |
| 2B codes | accuracy | 0.72 / **0.90** | 0.86 / 0.75 | 0.94 / 0.95 | **base 90% or more on the realistic set**; single label |
| 3A disputes workflow | ticket correct end to end | 0.57 / 0.57 | 0.66 / 0.71 | n/a | inputs simpler than real |
| 3B settlement workflow | ticket correct end to end | 0.57 / 0.29 | 0.72 / 0.29 | n/a | inputs simpler than real |
| 3C complaints workflow | ticket exact agreement | 0.00 / 0.00 | 0.61 / 0.00 | n/a | inputs simpler than real; the 0.00 base reflects a strict exact-quote rule, see [interpretation](../../evidence/lab03c/INTERPRETATION.md) |
| 3D claims workflow | ticket exact agreement | 0.49 / 0.50 | 0.86 / 0.50 | n/a | primary metric below the flag; its code step alone scores 0.92 for the base; inputs simpler than real |
| 4 Code repair | pass@1 | no deployed base score; the service's step-0 mean validation reward was 0.896 (a reward, not pass@1) | 1.00 (20 of 20) | 1.00 (20 of 20) | **ceiling reached by tuned and frontier**; functions far smaller than real code |

Realistic sets have 20 items per pack (6 to 10 per workflow lab), so their confidence intervals are wide. Scores on the sealed-v2 sets are not yet published; they are scored by the evaluation code in the round-2 task.

**What the flags mean.** Field F1 sits above 90% for the untuned model because most fields in a short, single document are easy to copy. Record exact match, where one wrong field fails the record, is only 35% to 51% for the base, so the extraction labs still show real errors. But the workshop's validity rule is that a base score of 90% or more on a primary metric means the task is too easy to demonstrate anything. Labs 1A and 1B (field F1) and 2A and 2B (realistic sets) meet that flag. The Lab 3D code step also scores 0.92 for the base, although the 3D primary metric (ticket exact agreement, 0.49) is below the flag. Lab 4 has no base pass@1; it is flagged because the tuned and frontier models both reach the ceiling (20 of 20) and the code is far smaller than real code. Every lab also has inputs shorter and simpler than real work, as the next section shows.

## What real work looks like

### Card and payment disputes (Labs 1A, 2A, 3A)

**Why it is valid.** Banks must investigate consumer disputes on fixed legal timelines, so they read and classify a large volume of claims.

- Under Regulation E, a consumer's error notice generally must reach the institution within 60 days after the statement showing the error. The institution generally has 10 business days to investigate, or 45 days if it gives provisional credit. Two separate exceptions apply ([12 CFR 1005.11(c)(3), CFPB](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)): the 10 business days become 20 business days only when the transfer occurred within 30 days after the first deposit to the account; and the 45 days become 90 days when the transfer was not initiated within a state, resulted from a point-of-sale debit card transaction, or occurred within 30 days after the first deposit. An ordinary point-of-sale dispute therefore keeps the 10-business-day initial period but has up to 90 days to complete the investigation.
- Under Regulation Z, a written billing-error notice generally must arrive within 60 days. The creditor must acknowledge it within 30 days and resolve it within two complete billing cycles and no more than 90 days ([12 CFR 1026.13, CFPB](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)).

**What a real case contains.** A dispute file is a packet: the customer's notice (often a chat, call note or letter, sometimes several contacts), the statement or transaction record, and supporting evidence such as receipts, cancellation proof and merchant correspondence. Agents must reconcile dates across them, because the legal clock depends on which rule applies and when notice arrived.

**How the workshop compares.** The workshop already builds a miniature packet: every test dispute bundles a cardholder narrative and a transaction record, and some add a merchant reply (2.4 documents per case on average, at most 3; median 272 tokens). The transaction record is sometimes a statement table with several rows. Lab 3A then selects the regulation and computes the statement deadline and investigation clocks in deterministic code, outside the model (`labs/lab03a_disputes/rules.py`). What is missing is scale and depth: several contacts from the same customer, receipts or cancellation proof, more than one disputed transaction per case, conflicting or superseded documents, and output that grounds each value in its source document. The extraction output is a flat 12-field record. The task is valid; the packet is smaller than a real one.

### Card descriptors and merchant categories (Labs 1A, 2A)

**Why it is valid.** Banks and fintechs turn the short merchant descriptor on a card transaction into a clean merchant name, location and channel, and acquirers assign each merchant a Merchant Category Code. Visa defines the MCC as a four-digit number that describes a merchant's primary business, and requires the MCC that most accurately describes it; multiple MCCs apply only in named cases such as automated fuel dispensers or ATM cash disbursements ([Visa Merchant Data Standards Manual, October 2026](https://usa.visa.com/content/dam/VCOM/download/merchants/visa-merchant-data-standards-manual.pdf)).

**How the workshop compares.** Real descriptors are short strings, so the short inputs (median 41 tokens) are realistic for this subtask, and the base model is not at ceiling on its hardest fields (merchant name field accuracy 0.71 and aggregator 0.42 on test, see `evidence/lab01/trackA/field-class-details.md`). One MCC per case is also realistic, because an MCC describes one primary business. The gap is in context: real MCC assignment reads a merchant's onboarding information (business description, website, sample transactions), not only one descriptor-style line (median 87 tokens).

### Securities settlement exceptions (Labs 1A, 2A, 3B)

**Why it is valid.** Settlement operations teams triage status messages from custodians and central securities depositories every day, and in the EU, settlement fails attract cash penalties under the CSDR settlement-discipline rules ([Delegated Regulation (EU) 2018/1229, EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02018R1229-20261207)).

**What a real case contains.**
- An MT548 settlement status and processing advice is organised in sequences: general information, linkages to the original instruction, a status block with optional coded reasons, optional settlement transaction details and optional additional information. Status lines such as `:25D::SETT//PEND` (pending) or `PENF` (failing) carry reason codes in a separate field, for example lack of securities or no matching counterparty instruction ([MT548 structure, secondary source](https://mt-mx-parser.zagtrader.com/mt/mt548)). The full SWIFT standard is behind a member login; the specific reason-code list is **UNVERIFIED** against the primary SWIFT source.
- The ISO 20022 equivalent, sese.024, reports processing, matching and settlement statuses with coded or narrative reasons ([sese.024, secondary source](https://mt-mx-parser.zagtrader.com/mx/sese.024)).
- Partial settlement is common in T2S: part of the quantity and cash settles and the rest stays pending and is recycled ([ECB, insights on partial settlement](https://www.ecb.europa.eu/paym/target/target-professional-use-documents-links/t2s/shared/pdf/insights_on_partial_settlement.pdf)).

A real exception is therefore a **sequence** of messages about one instruction (matched, then pending, then partially settled, then failing), often with more than one reason, plus the original instruction and sometimes desk chat.

**How the workshop compares.** One message per case (median 333 tokens), one status, one reason text, no partial-settlement quantities, and only 1% UNKNOWN fields. That is clearly simpler than real work.

### Complaints (Labs 1B, 2B, 3C)

**Why it is valid.** Firms must record and categorise complaints for regulators.
- CFPB complaint records carry a product, sub-product, issue and sub-issue ([CFPB complaint database field reference](https://cfpb.github.io/api/ccdb/fields.html)).
- The FCA recognises that one complaint can raise several issues, and asks firms to report it under its primary or root cause ([FCA, reporting complaints](https://www.fca.org.uk/firms/regulatory-reporting/reporting-complaints)). FCA PS25/19 changes complaints reporting, and the unified return starts with the January to June 2027 period ([FCA PS25/19](https://www.fca.org.uk/publications/consultation-papers/ps25-19-improving-complaints-reporting-process)).

**What a real case contains.** A complaint file often has several contacts (an initial email, a call note, a follow-up), several issues with different root causes, and money amounts that must match the account history.

**How the workshop compares.** The extraction lab already has a multi-issue list (56% of test complaints have more than one issue, grounded by quotes). The coding lab gives one code per complaint, so the "primary cause among several" decision that the FCA describes is not tested. Inputs are one document of about 123 tokens.

### First notice of loss and commercial submissions (Labs 1B, 2B, 3D)

**Why it is valid.** Claims and underwriting teams turn unstructured notices and broker submissions into structured records before anyone can act on them.

**What a real case contains.**
- A first notice of loss typically records policy and contact details, date and location of loss, a description, damage or injuries, other parties and any incident-report number; photos may follow ([FNOL overview, secondary source](https://foxello.com/blog/post/what-is-fnol-process)).
- A commercial property submission usually includes a statement (schedule) of values: one row per location with address, construction, occupancy, year built, stories, protection and building, contents and business-income values ([statement of values, secondary source](https://www.4jinsurance.com/commercial-property-portfolio-insurance/sov-readiness)).
- Loss runs list claims by policy period with loss date, description, paid, reserved and status as at a valuation date, and five years of history is commonly requested ([loss runs glossary, secondary source](https://www.menloinsurance.com/library/glossary/loss-runs)).
- Industry standard forms such as ACORD forms exist for these; the workshop describes their structure only and copies none of them.

**How the workshop compares.** Submissions are the longest inputs (median 408 tokens) and already contain two tables: a schedule of locations (address, occupancy, construction and total insured value per location) and a loss run of 3 to 5 policy years (claim count, paid and reserved per year). The target asks for totals the model must compute from those rows, such as total insured value and total paid losses. What is missing: the schedule lacks columns such as year built, stories, sprinklers and separate building, contents and business-income values; the loss run is summarised per year rather than listed per claim; the documents arrive as one email rather than separate attachments; and the output has no row-level records to check. FNOL is one call note or form of about 127 tokens.

### KYC and loan packets (Lab 1B)

**Why it is valid.** Account opening and lending depend on collecting and checking identity and income evidence.
- Bank customer identification programmes generally collect name, address, identification number and, for individuals, date of birth ([31 CFR 1020.220](https://www.law.cornell.edu/cfr/text/31/1020.220)).
- For legal-entity customers, beneficial owners include each person owning 25% or more and one person with significant control ([31 CFR 1010.230](https://www.law.cornell.edu/cfr/text/31/1010.230)).
- A mortgage application packet may include pay stubs, W-2s, tax returns and bank statements ([CFPB, loan application packet](https://www.consumerfinance.gov/owning-a-home/prepare/create-a-loan-application-packet/)), alongside the Uniform Residential Loan Application ([Fannie Mae Form 1003](https://singlefamily.fanniemae.com/delivering/uniform-mortgage-data-program/uniform-residential-loan-application)). Fannie Mae generally requires credit, employment, income and asset documents to be no more than four months old on the note date ([Fannie Mae Selling Guide B1-1-03](https://selling-guide.fanniemae.com/sel/b1-1-03/allowable-age-credit-documents-and-federal-income-tax-returns)).

**How the workshop compares.** One form or email of about 150 tokens with one applicant and 11 flat fields. There are no supporting documents to cross-check (income on the application against the pay stub), no document-age check, and no beneficial-owner table. This is the largest gap of all six use cases.

### FSI engineering code (Lab 4)

**Why it is valid.** Payment and treasury engineering teams maintain validation, conversion and accrual code where a one-character bug moves money.
- Cross-border MT and ISO 20022 coexistence ended on 22 November 2025 under CBPR+ ([pacs.008 and CBPR+, secondary source](https://mt-mx-parser.zagtrader.com/mx/pacs.008)), and Fedwire completed its move to ISO 20022 in July 2025 ([Federal Reserve Financial Services press release, 15 July 2025](https://www.frbservices.org/news/press-releases/071525-iso20022-migration-announcement/)).
- A pacs.008 credit transfer has a group header and per-transaction blocks with references, parties, amounts, accounts and routing ([pacs.008, secondary source](https://mt-mx-parser.zagtrader.com/mx/pacs.008)).
- Payment validation checks such as the IBAN mod-97 checksum and the 8- or 11-character BIC format are routine ([BIC structure, secondary source](https://iso-library.com/standard/9362/)).
- Accrual engines must implement day-count conventions such as Actual/360, 30/360 and Actual/Actual ISDA, which differ in how they count days and years ([day-count conventions, secondary source](https://support.treasurysystems.com/support/solutions/articles/103000058036-day-count-conventions)). The ISDA definitions themselves are not public, so the exact rules are **UNVERIFIED** against ISDA.

**How the workshop compares.** On the test split the functions are a median of 3.5 non-blank lines (at most 12) for the synthetic cohort and 7 (at most 9) for the realistic cohort; the longest training function has 13. Each task is one file with one function, one seeded edit and three hidden tests. Real defects sit in modules with several functions, shared helpers and message-mapping tables. Both the tuned model and the frontier pass 20 of 20. The topics are right; the code is far smaller than real code.

### Banking intents (Lab 0)

Lab 0 uses Banking77, a public dataset of 13,083 single-domain customer queries across 77 intents ([Casanueva et al., 2020](https://arxiv.org/abs/2003.04807)). It is real customer-style text, and it is meant as a short warm-up. Its inputs (median 10.5 tokens) are much shorter than real contact-centre transcripts. We keep it as an introduction and do not use it to argue that fine-tuning helps on complex documents.

## Summary

| Use case | Task valid? | Input realism today | Main gaps |
|---|---|---|---|
| Card disputes | Yes | Partly realistic | a 2 to 3 document mini-packet; one transaction, no repeated contacts, receipts or superseded documents; flat output |
| Card descriptors and MCC | Yes | Realistic length for descriptors | MCC coding reads one short line, not onboarding information |
| Settlement exceptions | Yes | Thin | one message; no message sequence, partial settlement or multiple reasons |
| Complaints | Yes | Partly realistic | single contact; coding is single-label |
| FNOL and submissions | Yes | Thin | small schedule and per-year loss run in one email; totals only, no row-level output; FNOL is one note |
| KYC and loan packets | Yes | Very thin | one form; no supporting documents or owner table |
| FSI engineering code | Yes | Very thin | one function of 2 to 13 lines; ceiling reached |

Round 3 fixes these gaps with realistic multi-document packets, tables and message sequences, without making any task artificially hard. The [data guide](../../data/README.md) describes the round-3 packs and how they were built.

## Sources

- [12 CFR 1005.11, Regulation E error resolution (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)
- [12 CFR 1026.13, Regulation Z billing error resolution (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
- [Visa Merchant Data Standards Manual, October 2026 (MCC assignment)](https://usa.visa.com/content/dam/VCOM/download/merchants/visa-merchant-data-standards-manual.pdf)
- [Delegated Regulation (EU) 2018/1229, CSDR settlement discipline (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02018R1229-20261207)
- [ECB, insights on partial settlement in T2S](https://www.ecb.europa.eu/paym/target/target-professional-use-documents-links/t2s/shared/pdf/insights_on_partial_settlement.pdf)
- [MT548 structure (secondary)](https://mt-mx-parser.zagtrader.com/mt/mt548)
- [sese.024 (secondary)](https://mt-mx-parser.zagtrader.com/mx/sese.024)
- [CFPB complaint database fields](https://cfpb.github.io/api/ccdb/fields.html)
- [FCA, reporting complaints](https://www.fca.org.uk/firms/regulatory-reporting/reporting-complaints)
- [FCA PS25/19, improving the complaints reporting process](https://www.fca.org.uk/publications/consultation-papers/ps25-19-improving-complaints-reporting-process)
- [FNOL overview (secondary)](https://foxello.com/blog/post/what-is-fnol-process)
- [Statement of values (secondary)](https://www.4jinsurance.com/commercial-property-portfolio-insurance/sov-readiness)
- [Loss runs glossary (secondary)](https://www.menloinsurance.com/library/glossary/loss-runs)
- [31 CFR 1020.220, customer identification programmes](https://www.law.cornell.edu/cfr/text/31/1020.220)
- [31 CFR 1010.230, beneficial ownership](https://www.law.cornell.edu/cfr/text/31/1010.230)
- [CFPB, create a loan application packet](https://www.consumerfinance.gov/owning-a-home/prepare/create-a-loan-application-packet/)
- [Fannie Mae, Uniform Residential Loan Application](https://singlefamily.fanniemae.com/delivering/uniform-mortgage-data-program/uniform-residential-loan-application)
- [Fannie Mae Selling Guide B1-1-03, allowable age of documents](https://selling-guide.fanniemae.com/sel/b1-1-03/allowable-age-credit-documents-and-federal-income-tax-returns)
- [Federal Reserve Financial Services, Fedwire ISO 20022 migration press release (15 July 2025)](https://www.frbservices.org/news/press-releases/071525-iso20022-migration-announcement/)
- [pacs.008 and CBPR+ (secondary)](https://mt-mx-parser.zagtrader.com/mx/pacs.008)
- [ISO 9362 BIC (secondary)](https://iso-library.com/standard/9362/)
- [Day-count conventions (secondary)](https://support.treasurysystems.com/support/solutions/articles/103000058036-day-count-conventions)
- [Casanueva et al., 2020, Banking77 (arXiv)](https://arxiv.org/abs/2003.04807)
- Measured statistics: `evidence/complexity/stats.md`, produced by `scripts/measure_complexity.py`

Sources marked "secondary" are public summaries used because the primary standard (SWIFT, ISO, ISDA or ACORD) is behind a login or paywall. They were fetched on 11 December 2026. An automated link check that day returned HTTP 200 for every source except the Fannie Mae Form 1003 page, which returned HTTP 403 to the script but loaded in a browser-based fetch. The Visa manual was downloaded and searched on 12 December 2026 (UTC).
