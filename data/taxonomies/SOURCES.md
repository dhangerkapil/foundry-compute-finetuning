# Taxonomy sources

This folder holds three public taxonomies (retrieved on 2026-12-10) and four original lists written for this workshop. Each file uses the same format: name, version, source, source_url, licence, retrieved, notes and a list of labels sorted by code. No file contains an UNKNOWN label. The pipeline adds it.

What is copied and what is original:

- Copied from the source, with the attribution and licence given below: in `irs_mcc.json`, `name` (the IRS description), `definition` (the edited description from the greggles/mcc-codes transcription) and `irs_reportable`; in `cfpb_product_issue.json`, `name`, `parent`, `product` and `issue` (the exact CFPB category text); in `fca_ps25_19_slice.json`, `name`, `parent`, `product` and `issue` (the exact PS25/19 category text).
- Original text written for this workshop and not copied from any source: every `cues` and `name_stems` list, the `definition` field in every file except `irs_mcc.json`, and every field of the four original lists (`dispute_categories.json`, `settlement_break_reasons.json`, `perils.json`, `lines_of_business.json`).

## irs_mcc.json

- Source: IRS merchant category code list from Rev. Proc. 2004-43, as transcribed in greggles/mcc-codes (mcc_codes.csv).
- Source URL: https://github.com/greggles/mcc-codes
- IRS origin: Internal Revenue Bulletin 2004-31, https://www.irs.gov/pub/irs-irbs/irb04-31.pdf. It returned HTTP 200 on 2026-12-10. Its text cites Rev. Proc. 2004-43 at page 124.
- Retrieved: 2026-12-10
- Licence: The Unlicense for the transcription. The IRS list is a US government work.
- Selection rule: keep rows with a non-empty irs_description. Drop codes 3000 to 3999, which are brand-specific airlines, car rental firms and hotels.
- Fields: name is the IRS description. definition is the edited description. parent is a coarse group set only by MCC range. The ranges are listed in the file notes.
- Count: 282 labels in 10 parent groups.
- Note: code 4723 has a brand name in its IRS text. Its name stems are generic.

## cfpb_product_issue.json

- Source: CFPB Consumer Complaint Database, public search API aggregations.
- Source URL: https://www.consumerfinance.gov/data-research/consumer-complaints/
- API used: https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/?size=0 with a product filter and date_received_min=2024-01-01.
- Retrieved: 2026-12-10
- Licence: US government work, public domain (CFPB data).
- Selection rule: use the 11 products with complaints received on or after 2024-01-01. Keep every product and issue pair with at least 50 complaints in that period. This gave 126 pairs, so no trimming was needed. Every product keeps at least 6 issues.
- Alias merge (generator 0.3.0): five pairs had the same product and issue texts that differ only in wording, so a model could not tell them apart and exact-code scoring would reject a valid answer. Each pair keeps one code, and the merged code and its CFPB issue text are kept in that label's `source_aliases`: CFPB-CR-007 into CFPB-CR-003, CFPB-CR-008 into CFPB-CR-006, CFPB-PL-022 into CFPB-PL-001, CFPB-PL-014 into CFPB-PL-002, and CFPB-PL-028 into CFPB-PL-018.
- Codes are numbered within each product by complaint count, highest first.
- Count: 121 labels after the alias merge (126 before). Per product: credit reporting 6, debt collection 7, credit card 15, checking or savings 10, money transfer 16, mortgage 9, vehicle loan or lease 10, student loan 10, payday and personal loans 26, prepaid card 6, debt or credit management 6.
- Consumer complaint narratives are not used. Only aggregate counts and the category names are used.
- The complaint counts will change as the database grows.

## fca_ps25_19_slice.json

- Source: FCA Policy Statement PS25/19, Annex 2 "Product and service categories".
- Source URL: https://www.fca.org.uk/publication/policy/ps25-19.pdf
- Retrieved: 2026-12-10
- Licence: the PDF states "Financial Conduct Authority 2025" copyright. Category names are quoted as facts for reference.
- Where the categories appear: Annex 2, PDF pages 33 to 68. Banking and savings products are on pages 33 to 35 and their complaint issues on pages 35 to 36. General insurance products are on pages 39 to 42 and insurance complaint issues on pages 44 to 45. Payment services products are on page 54 and their complaint issues on pages 55 to 57.
- Selection rule: 40 product and issue pairs chosen by hand. They cover current accounts, overdrafts, packaged accounts, debit cards, Faster Payments, international transfers, money remittance, e-money, ATM withdrawals and personal general insurance (motor, home, travel, pet, card protection and gadget).
- Product and issue text is copied exactly from the PDF. Each label also records the PDF page of its product and its issue.
- Count: 40 labels across 15 products.
- Limitation: the PDF lists products and issues as separate lists for each sector. Pairing a product with an issue is a workshop choice, not an FCA mapping.
- Limitation: consumer credit lending, including credit cards, has product categories in Annex 2 but no separate complaint issue table. Credit cards are therefore not in this slice.

## UNVERIFIED items

- None. Every URL above was fetched successfully on 2026-12-10.

## Original workshop lists

The four files below were written from scratch for this workshop on 2026-12-10. Their labels, definitions and cues are original text. They carry the same licence as this repository. They do not copy any card-network rulebook or reason code list, ACORD form, message standard code list, or vendor list.

### dispute_categories.json

- 36 network-neutral card and account dispute categories in six families: Fraud and unauthorized, Authorization and processing, Goods and services, Refunds and credits, Amount and calculation, Statement and documentation.
- Each label has `regulation`, `reg_ref` and `rail`. `regulation` names the US rule that most closely treats the category as an error. The values are "Reg E", "Reg Z", "Reg E and Reg Z" or "Neither (bank policy)". `reg_ref` gives the paragraph.
- Primary sources for the error types and paragraph numbers (both returned HTTP 200 and were read on 2026-12-10):
  - Regulation E error types, 12 CFR 1005.11(a)(1)(i) to (vii): https://www.consumerfinance.gov/rules-policy/regulations/1005/11/
  - Regulation Z billing error types, 12 CFR 1026.13(a)(1) to (7): https://www.consumerfinance.gov/rules-policy/regulations/1026/13/
  - One label (quality dispute after acceptance) cites 12 CFR 1026.12(c), the cardholder's right to assert claims and defenses: https://www.consumerfinance.gov/rules-policy/regulations/1026/12/ (HTTP 200 on 2026-12-10).
- Paragraph check: 1026.13(a)(2) is a credit not identified as required by 1026.7 and 1026.8, and 1026.13(a)(6) is the consumer's request for additional clarification and documentary evidence. The labels use those numbers.
- The `reg_ref` values are teaching alignments, not legal advice. Some categories could be argued under a neighbouring paragraph.

### settlement_break_reasons.json

- 43 securities settlement break and fail reasons in eight families: Standing settlement instructions, Securities availability, Cash and funding, Trade details mismatch, Counterparty and market, Corporate actions and holds, Static data and reference, Operational.
- The kinds of status and reason information carried in settlement status messages inspired the list. No code list text from any message standard was copied. `typical_desk` names the team that would usually own the break.

### perils.json

- 84 peril or cause-of-loss codes for personal and commercial property and casualty claims in 17 peril families.
- `lines` lists codes from lines_of_business.json where the peril commonly appears. Every value exists in that file.

### lines_of_business.json

- 16 property and casualty lines of business. Parents are Personal lines, Commercial lines and Specialty.
