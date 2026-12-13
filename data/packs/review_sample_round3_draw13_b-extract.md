# Review sample, round 3 (generator 1.7.6)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 13. Verdicts are in data/REVIEW.md.

## b-extract-r3train-1504 (kyc_loan, layout application_first, noise mixed_date_formats, ocr)

```text
=== Document 1 of 6: Loan application summary, 2027-02-10, Loan origination system ===
Application reference: LA-2027-594197
Application date: February 7, 2027
Product: Unsecured personal loan
Amount requested: $8,400.00
Purpose: Basement waterproofing and finishing
Expected note date: April 5, 2027
Primary applicant 1
  Name: Yusuf Proxley
  Date of birth: October 4, 1969
  Home address: 4566 Fixture Way
  City / State / ZIP: Placeholder Springs, CO 00065
  Phone: (970) 555-0187
  Employer: Samplefield Tooling Co.
  Position: Toolmaker
  Stated annual income (gross): $55,400.00

Housing: Own with mortgage, monthly payment $1,040.12

Liabilities (monthly payments)
Creditor                         | Type         | Balance    | Monthly payment
---------------------------------+--------------+------------+----------------
Ashgrove-Test Home Loans         | Mortgage     | 249,729.18 | 1,040.12       
Nullberg Bank                    | Credit card  | 2,045.84   | 60.73          
Pseudon Card Services            | Credit card  | 6,547.99   | 212.81         
Draftwell Student Loan Servicing | Student loan | 13,855.27  | 147.79         

Assets
  Checking and savings: $736.26
  Retirement accounts: $33,282.43

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 2 of 6: State ID scan, 2027-02-08, Customer upload portal ===
STATE OF CO  IDENTIFICATION CARD
ID NO: TEST-ID-MM7VQE
Name: Yusuf Proxley
DOB: 10/04/1969
ADDRESS: 4566 FIXTURE WAY, PLACEHOLDER SPRINGS CO 00065
CLASS: ID  SEX: X  HGT: 5-06
Issued: 08/23/2023    Expires: 08/23/2028
[image of holder]  [signature]

=== Document 3 of 6: Payslip, February 13, 2027, Secure message attachment ===
Samplefield Tooling Co.
679 Industrial Parkway, Placeholder Springs, CO
Employee: Yusuf Proxley    Employee ID: E86885
Pay period: 1 Dec 2026 - 31 Dec 2026
Pay date: 31 Dec 2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 |       | 4,616.67 | 55,400.04
Overtime | 3.00   | 39.95 | 119.85   | 119.85   

Deductions         | Current
-------------------+--------
Federal income tax | 559.72 
Social Security    | 293.66 
Medicare           | 68.68  
State income tax   | 197.99 
401(k)             | 236.83 

Gross pay (current): $4,736.52
Net pay: $3,379.64    Paid by direct deposit
YTD gross: $55,519.89    YTD net: $39,615.07

=== Document 4 of 6: Earnings statement, February 12, 2027, Secure message attachment ===
Samplefield Tooling Co.
679 Industrial Parkway, Placeholder Springs, CO
Employee: Yusuf Proxley    Employee ID: E86885
Pay period: 11/01/2026 - 11/30/2026
Pay date: 11/30/2026    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate | Current  | YTD      
---------+--------+------+----------+----------
Regular  | 173.33 |      | 4,616.67 | 50,783.37

Deductions         | Current
-------------------+--------
Federal income tax | 545.56 
Social Security    | 286.23 
Medicare           | 66.94  
State income tax   | 192.98 
401(k)             | 230.83 

Gross pay (current): 4,616.67 USD
Net pay: 3,294.13 USD    Paid by direct deposit
YTD gross: 50,783.37 USD    YTD net: 36,235.43 USD

=== Document 5 of 6: Bank statement extract, February 7, 2027, Branch scan ===
Example Community Bank (specimen)
Account holder(s): Yusuf Proxley
Checking account ****9098
Statement period: November 7, 2026 to January 6, 2027
Opening balance: $2,499.62

Date              | Description                                                 | Debit    | Credit   | Balance 
------------------+-------------------------------------------------------------+----------+----------+---------
November 8, 2026  | DEBIT CARD PURCHASE VALLEY FOODS #3268 PLACEHOLDER S CO     | 193.60   |          | 2,306.02
November 8, 2026  | TRANSFER TO SAVINGS                                         | 340.00   |          | 1,966.02
November 10, 2026 | DEBIT CARD PURCHASE MAIN ST PHARMACY #3947 PLACEHOLDER S CO | 20.64    |          | 1,945.38
November 10, 2026 | DEBIT CARD PURCHASE QUIKFILL #2479 PLACEHOLDER S CO         | 59.34    |          | 1,886.04
November 12, 2026 | NULLBERG BANK PAYMENT                                       | 60.73    |          | 1,825.31
November 13, 2026 | ATM WITHDRAWAL                                              | 180.00   |          | 1,645.31
November 14, 2026 | ATM WITHDRAWAL                                              | 120.00   |          | 1,525.31
November 16, 2026 | DRAFTWELL STUDENT LOAN SER PAYMENT                          | 147.79   |          | 1,377.52
November 18, 2026 | NORTHERN GAS CO AUTOPAY                                     | 126.32   |          | 1,251.20
November 18, 2026 | STREAMFLIX                                                  | 15.49    |          | 1,235.71
November 18, 2026 | TUNEBOX MUSIC                                               | 10.99    |          | 1,224.72
November 23, 2026 | CLEARWAVE MOBILE AUTOPAY                                    | 112.12   |          | 1,112.60
November 27, 2026 | NEWSPAPER DIGITAL                                           | 7.99     |          | 1,104.61
November 27, 2026 | DEBIT CARD PURCHASE QUIKFILL #2479 PLACEHOLDER S CO         | 49.99    |          | 1,054.62
November 29, 2026 | DEBIT CARD PURCHASE VALLEY FOODS #3268 PLACEHOLDER S CO     | 177.37   |          | 877.25  
November 30, 2026 | PAYROLL DEP SAMPLEFIELD TOOLING CO.                         |          | 3,294.13 | 4,171.38
December 2, 2026  | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO            | 40.71    |          | 4,130.67
December 3, 2026  | ASHGROVE-TEST HOME LOANS PAYMENT                            | 1,040.12 |          | 3,090.55
December 7, 2026  | PSEUDON CARD SERVICES PAYMENT                               | 212.81   |          | 2,877.74
December 7, 2026  | DEBIT CARD PURCHASE MAIN ST PHARMACY #3947 PLACEHOLDER S CO | 40.12    |          | 2,837.62
December 10, 2026 | DEBIT CARD PURCHASE VALLEY FOODS #3268 PLACEHOLDER S CO     | 82.10    |          | 2,755.52
December 14, 2026 | DRAFTWELL STUDENT LOAN SER PAYMENT                          | 147.79   |          | 2,607.73
December 14, 2026 | NULLBERG BANK PAYMENT                                       | 60.73    |          | 2,547.00
December 17, 2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO            | 7.51     |          | 2,539.49
December 18, 2026 | NORTHERN GAS CO AUTOPAY                                     | 91.39    |          | 2,448.10
December 18, 2026 | STREAMFLIX                                                  | 15.49    |          | 2,432.61
December 18, 2026 | TUNEBOX MUSIC                                               | 10.99    |          | 2,421.62
December 22, 2026 | CLEARWAVE MOBILE AUTOPAY                                    | 112.12   |          | 2,309.50
December 26, 2026 | DEBIT CARD PURCHASE VALLEY FOODS #3268 PLACEHOLDER S CO     | 134.47   |          | 2,175.03
December 28, 2026 | NEWSPAPER DIGITAL                                           | 7.99     |          | 2,167.04
December 31, 2026 | PAYROLL DEP SAMPLEFIELD TOOLING CO.                         |          | 3,379.64 | 5,546.68
January 4, 2027   | ASHGROVE-TEST HOME LOANS PAYMENT                            | 1,040.12 |          | 4,506.56
January 5, 2027   | PSEUDON CARD SERVICES PAYMENT                               | 212.81   |          | 4,293.75
January 5, 2027   | DEBIT CARD PURCHASE VALLEY FOODS #3268 PLACEHOLDER S CO     | 49.42    |          | 4,244.33
January 5, 2027   | TRANSFER TO SAVINGS                                         | 280.00   |          | 3,964.33

Closing balance: $3,964.33

=== Document 6 of 6: Employer letter, February 17, 2027, Email from employer ===
Samplefield Tooling Co.
679 Industrial Parkway, Placeholder Springs, CO
Human Resources | hr@samplefield.example.com

02/16/2027

To whom it may concern,

This letter confirms that Yusuf Proxley has been employed by Samplefield Tooling Co. since 05/27/2017 as a full-time Toolmaker. Their current annual base salary is $55,400.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Kemi Draftwell
HR Generalist
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "8400.00", "source_document": 1}, "loan_purpose": {"value": "home_improvement", "source_document": 1}, "note_date": {"value": "2027-04-05", "source_document": 1}, "applicants": [{"full_name": {"value": "Yusuf Proxley", "source_document": 2}, "date_of_birth": {"value": "1969-10-04", "source_document": 1}, "id_document_type": {"value": "state_id", "source_document": 2}, "id_document_number": {"value": "TEST-ID-MM7VQE", "source_document": 2}, "address_line1": {"value": "4566 Fixture Way", "source_document": 1}, "city": {"value": "Placeholder Springs", "source_document": 1}, "postcode_or_zip": {"value": "00065", "source_document": 1}, "employer": {"value": "Samplefield Tooling Co.", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Samplefield Tooling Co.", "amount": "55400.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Samplefield Tooling Co.", "amount": "4736.52", "frequency": "monthly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Samplefield Tooling Co.", "amount": "4616.67", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Samplefield Tooling Co.", "amount": "55400.00", "frequency": "annual", "basis": "gross", "source_document": 6}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2027-02-07"}, {"source_document": 2, "type": "identity_document", "date": "2023-08-23"}, {"source_document": 3, "type": "pay_stub", "date": "2026-12-31"}, {"source_document": 4, "type": "pay_stub", "date": "2026-11-30"}, {"source_document": 5, "type": "bank_statement", "date": "2027-01-06"}, {"source_document": 6, "type": "employer_letter", "date": "2027-02-16"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [4], "income_mismatch_by_applicant": {"1": false}}`

## b-extract-r3train-2307 (submission, layout classic-fwd, noise correction, forwarded, ocr, subtotal_rows)

```text
=== Document 1 of 5: Broker covering email, 07/23/2026, submissions inbox ===
Please see the broker's submission below.

---------- Forwarded message ----------
From: Mara Fakenham-Lowe <mara20@example.net>
Date: 07/23/2026

> From: Avery Quillfeather <aquillfeather@ridgewayrisk.example.com>
> To: submissions@example.com
> Date: 07/23/2026
> Subject: New business submission - Pseudon Plastics Holdings LLC - eff 09/01/2026
>
> Hi Cleo,
>
> Please find attached our new business submission for Pseudon Plastics Holdings LLC, which operates injection-molded plastic components from 26 locations, including the head office and a central warehouse.
>
> Lines requested: Building and Contents / Commercial General Liability / Excess Liability
> Proposed effective date: 09/01/2026
> Requesting a blanket limit of $474,800,000.00 across all locations.
> The workers compensation stays with the incumbent and is not part of this submission.
>
> Exposures:
> - Property: building, contents and business income values per the attached schedule.
> - General liability: annual gross sales $410,850,000.00; 26 premises.
> - Umbrella: over the general liability and employers liability; follow form.
>
> Risk details:
> - Fire and intrusion alarms are monitored by a UL-listed central station.
> - Loc 24 was acquired in 2025 and is included in the schedule.
>
> Attachments: Schedule of values; Commercial Property loss run; General Liability loss run.
> The account is marketed to three carriers; quotes needed two weeks before inception.
>
> Thanks,
> Avery Quillfeather
> Ridgeway Risk Partners
> (415) 555-0180

=== Document 2 of 5: Schedule of values, 07/23/2026, email attachment ===
STATEMENT OF VALUES - Pseudon Plastics Holdings LLC
Values in USD

Loc # | Street Address                                 | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building    | Contents     | Business Income | Total TIV  
------+------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+-------------+--------------+-----------------+------------
1     | 7636 Fixture Way, Exampleport, WA 00009        | Masonry                 | Light Manufacturing | 1986       | 1       |             | 4,622,000   | 5,017,000    | 1,736,000       | 11,375,000 
2     | 568 Synthetic Road, Exampleport, WA 00066      | Non-Combustible         | Light Manufacturing | 1975       | 1       | 100%        | $9,135,000  | $9,437,000   | $3,066,000      | $21,638,000
3     | 1754 Fixture Way, Exampleport, WA 00079        | Masonry                 | Light Manufacturing | 1989       | 1       | 100%        | 3,757,000   | $3,798,000   | $1,279,000      | $8,834,000 
4     | 548 Sample Lane, Exampleport, WA 00043         | Modified Fire Resistive | Light Manufacturing | 2000       | 1       | 100%        | $10,222,000 | $5,459,000   | 2,487,000       | $18,168,000
5     | 2072 Sample Lane, Exampleport, WA 00011        | Masonry Non-Combustible | Light Manufacturing | 1968       | 1       | Partial     | 6,906,000   | $9,495,000   | $1,254,000      | $17,655,000
6     | 7438 Fixture Way, Exampleport, WA 00091        | Fire Resistive          | Light Manufacturing | 1944       | 1       | Partial     | 11,602,000  | 15,121,000   | 1,419,000       | 28,142,000 
7     | 8825 Trial Parkway, Exampleport, WA 00004      | Masonry Non-Combustible | Light Manufacturing | 1967       | 1       | Partial     | 5,777,000   | 4,246,000    | 999,000         | 11,022,000 
8     | 2236 Fixture Way, Exampleport, WA 00014        | Masonry Non-Combustible | Light Manufacturing | 2013       | 2       | 100%        | $5,949,000  | 7,224,000    | 0               | 13,173,000 
9     | 5728 Mock Boulevard, Exampleport, WA 00011     | Joisted Masonry         | Office              | 1934       | 2       | 100%        | $2,312,000  | $355,000     | 85,000          | $2,752,000 
10    | 1296 Example Street, Exampleport, WA 00092     | ISO 6 - Fire Resistive  | Light Manufacturing | 1968       | 1       | 100%        | 10,992,000  | 6,003,000    | $3,198,000      | 20,193,000 
11    | 4664 Example Street, Exampleport, WA 00040     | ISO 6 - Fire Resistive  | Light Manufacturing | 1951       | 1       | 100%        | 6,102,000   | 8,073,000    | 1,633,000       | 15,808,000 
12    | 9257 Mock Boulevard, Exampleport, WA 00052     | ISO 2 - Joisted Masonry | Light Manufacturing | 1979       | 1       | None        | $2,347,000  | $1,363,000   | 321,000         | 4,031,000  
13    | 7287 Fixture Way, Exampleport, WA 00095        | Modified Fire Resistive | Light Manufacturing | 1997       | 1       | 100%        | 8,497,000   | $12,453,000  | $2,864,000      | 23,814,000 
14    | 8917 Placeholder Avenue, Exampleport, WA 00096 | ISO 6 - Fire Resistive  | Light Manufacturing | 1973       | 2       | Partial     | $25,146,000 | 33,387,000   | 3,184,000       | $61,717,000
15    | 1984 Synthetic Road, Exampleport, WA 00055     | ISO 2 - Joisted Masonry | Light Manufacturing | 1945       | 1       | None        | $11,582,000 | $10,131,000  | $4,582,000      | $26,295,000
16    | 217 Test Court, Exampleport, WA 00022          | ISO 3 - Non-Combustible | Light Manufacturing | 1963       | 1       | 100%        | $8,772,000  | $4,920,000   | 1,853,000       | 15,545,000 
17    | 4128 Placeholder Avenue, Exampleport, WA 00056 | ISO 3 - Non-Combustible | Light Manufacturing | 1987       | 1       | 100%        | $14,575,000 | $16,713,000  | 2,160,000       | $33,448,000
18    | 3345 Stub Close, Exampleport, WA 00029         | Joisted Masonry         | Light Manufacturing | 1973       | 1       | Partial     | $9,676,000  | $8,256,000   | 1,786,000       | $19,718,000
19    | 4277 Sample Lane, Exampleport, WA 00035        | Fire Resistive          | Light Manufacturing | 1984       | 1       | 100%        | $5,644,000  | $6,755,000   | $1,335,000      | 13,734,000 
20    | 74 Synthetic Road, Exampleport, WA 00035       | Masonry Non-Combustible | Light Manufacturing | 1978       | 1       | 100%        | $7,603,000  | $4,311,000   | $3,002,000      | $14,916,000
21    | 5226 Test Court, Exampleport, WA 00002         | Tilt-up Concrete        | Light Manufacturing | 2010       | 1       | Partial     | 7,114,000   | 9,481,000    | $1,573,000      | $18,168,000
22    | 6885 Trial Parkway, Exampleport, WA 00033      | Joisted Masonry         | Light Manufacturing |            | 1       | 100%        | $11,650,000 | 7,864,000    | $3,222,000      | 22,736,000 
23    | 4571 Mock Boulevard, Exampleport, WA 00052     | ISO 3 - Non-Combustible | Light Manufacturing | 2014       | 1       | None        | 3,538,000   | 1,909,000    | $1,138,000      | 6,585,000  
24    | 5846 Test Court, Exampleport, WA 00005         | ISO 6 - Fire Resistive  | Warehouse           | 1973       | 1       | 100%        | $5,466,000  | $4,961,000   | 425,000         | 10,852,000 
25    | 4489 Specimen Place, Exampleport, WA 00062     | Fire Resistive          | Light Manufacturing | 1936       | 2       | 100%        | 9,541,000   | $9,721,000   | $991,000        | $20,253,000
26    | 3673 Synthetic Road, Exampleport, WA 00027     | ISO 2 - Joisted Masonry | Light Manufacturing | 1957       | 1       | Partial     | $8,264,000  | $4,443,000   | 1,555,000       | $14,262,000
      | Subtotal WA (26 locations)                     |                         |                     |            |         |             | 216,791,000 | $210,896,000 | 47,147,000      | 474,834,000
      | TOTAL                                          |                         |                     |            |         |             | 216,791,000 | $210,896,000 | 47,147,000      | 474,834,000

=== Document 3 of 5: Commercial Property loss run, 06/19/2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPO`RT - COMMERCI.AL PROPERTY
Named insured: Pseudon Plastics Holdings LLC
Policy: CPP7253945   Terms: 09/01/2021 to 09/01/2026
Valued as of: 06/19/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve    | Incurred  
---.-------+--------+------------+------------+-----------
2021-2022 | 2      | 47.344.40  | 0.00      
| 47,344.40 
2022-2O23 | 0      | 0.00       | 0.00       | 0.00      
2023-2024 | 3      | 52,287.62  | 10,790.23  | 63,077.85 
2024-2025  | 6      | 190,496.55 | 0.00       | 190,496.55
2025-2026 | 2      | 91,478.92  | 167,600.91 | 259,079.83

CLAIM DETAIL
Claim No | Term      | Date of` Loss | Description                             | Status | Paid      | Reserve   | Incurred  
---------+-----------+--------------+-----------------------------------------+--------+-----------+-----------+-----------
PR180762 | 2024-2025 | 07/25/2025   | Water damage - burst supply pipe     
  | CLOSED | 20,732.00 | 0.00      | 20,732.00 
PR333831 | 2023-2024 | 11/29/2023   | Floor drain backup                      | CLOSED | 4,937.00  | 0.00      | 4,937.00 ` 
PR359546 | 2024-2025 | 05/12/2025   | Hail broke skylights and dented RTUs    | CLOSED | 71,334.00 | 0.00      | 71,334.00 
PR413265 | 2O23-2024 | 03/26/2024   | Cooking fire in break room              | CLOSED | 19,560.92  | 0.00      | 19,560.92 
PR465793 | 2024-2025 | 05/03/2025   | Lightning damaged fire alarm panel .     | CLOSED | 5,082.00  | 0.00      | 5,082.00  
PR468181 | 2021-2O22 | 06/11/2022   |  Hail damage to roof and HVAC units      | CLOSED | 43,277.00
| 0.00      | 43,277.00 
PR501037 | 2024-2025 | 11/15/2024   | Cooking fire in break room              | CLOSED | 5,455.00  | 0.00      | 5,455.00  
PR564307 | 2025-2O26. | 11/20/2025   | Sewer backup in basement                | OPEN   | 87,405.49 | 89,752.54 | 177,158.03
PR716299 | 2024-2025 | 02/23/2025   | Burst pipe in ceiling, stock wet        | CLOSED | 46,025.58 | 0.00       | 46,025.58 
PR748237 | 2025-2026 | 05/21/2026   | Hail damage to roof and HVAC units      | OPEN   | 4,073.43  | 77,848.37 | 81,921.80 
PR755118 | 2023-2024 | 09/08/2023   | Utility surge damaged controls and VFDs | REOPEN | 27,789.70 | 10,790.23 | 38,579.93 
PR921989 | 2024-2025 | 06/22/2025   | Hailstorm - skylights broken            | CLOSED | 41,867.97 | 0.00      | 41,867.97 
PR970084 | 2021-2022 | 08/21/2022   | Vandalism - graffiti and broken windows | CLOSED | 4,067.40  | 0.00      | 4,067.40  

Claims: 13   Total  paid: 381,607.49   Total reserve: 178,391.14.

=== Document 4 of 5: General Liability loss run, 06/19/2026, Placeholder Casualty Insurance Co. ===
[fax copy]
Placeholder Casualty Insuran'ce Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insure.d: Pseudon Plastics Holdings LLC
Policy: GLP3565994   Terms: 09/01/2021 to 09/01/2026
Valued as of: 06/19/2026

No claims reported for the policy terms shown.

=== Document 5 of 5: Broker follow-up email, 07/27/2026, submissions inbox ===
From: Avery Quillfeather <aquillfeather@ridgewayrisk.example.com>
To: submissions@example.com
Date: 07/27/2026
Subject: RE: New business submission - Pseudon Plastics Holdings LLC

Hi Cleo,

One correction to the SOV we sent: the contents value for location 21 (5226 Test Court, Exampleport, WA 00002) should read $7,441,000.00, not $9,481,000.00. The insured's finance team sent us the updated figure this morning.

No other changes.

Avery Quillfeather
Ridgeway Risk Partners
```

Gold: `{"insured_name": {"value": "Pseudon Plastics Holdings LLC", "source_document": 1}, "broker_name": {"value": "Ridgeway Risk Partners", "source_document": 1}, "effective_date": {"value": "2026-09-01", "source_document": 1}, "line_of_business": {"value": "Building and Contents / Commercial General Liability / Excess Liability", "source_document": 1}, "requested_limit": {"value": "474800000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "7636 Fixture Way, Exampleport, WA 00009", "construction": "Masonry", "occupancy": "Light Manufacturing", "year_built": "1986", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "4622000.00", "contents_value": "5017000.00", "business_income_value": "1736000.00", "source_document": 2}, {"location_number": "2", "address": "568 Synthetic Road, Exampleport, WA 00066", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1975", "stories": "1", "sprinklered": "yes", "building_value": "9135000.00", "contents_value": "9437000.00", "business_income_value": "3066000.00", "source_document": 2}, {"location_number": "3", "address": "1754 Fixture Way, Exampleport, WA 00079", "construction": "Masonry", "occupancy": "Light Manufacturing", "year_built": "1989", "stories": "1", "sprinklered": "yes", "building_value": "3757000.00", "contents_value": "3798000.00", "business_income_value": "1279000.00", "source_document": 2}, {"location_number": "4", "address": "548 Sample Lane, Exampleport, WA 00043", "construction": "Modified Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "2000", "stories": "1", "sprinklered": "yes", "building_value": "10222000.00", "contents_value": "5459000.00", "business_income_value": "2487000.00", "source_document": 2}, {"location_number": "5", "address": "2072 Sample Lane, Exampleport, WA 00011", "construction": "Masonry Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1968", "stories": "1", "sprinklered": "partial", "building_value": "6906000.00", "contents_value": "9495000.00", "business_income_value": "1254000.00", "source_document": 2}, {"location_number": "6", "address": "7438 Fixture Way, Exampleport, WA 00091", "construction": "Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1944", "stories": "1", "sprinklered": "partial", "building_value": "11602000.00", "contents_value": "15121000.00", "business_income_value": "1419000.00", "source_document": 2}, {"location_number": "7", "address": "8825 Trial Parkway, Exampleport, WA 00004", "construction": "Masonry Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1967", "stories": "1", "sprinklered": "partial", "building_value": "5777000.00", "contents_value": "4246000.00", "business_income_value": "999000.00", "source_document": 2}, {"location_number": "8", "address": "2236 Fixture Way, Exampleport, WA 00014", "construction": "Masonry Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "2013", "stories": "2", "sprinklered": "yes", "building_value": "5949000.00", "contents_value": "7224000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "9", "address": "5728 Mock Boulevard, Exampleport, WA 00011", "construction": "Joisted Masonry", "occupancy": "Office", "year_built": "1934", "stories": "2", "sprinklered": "yes", "building_value": "2312000.00", "contents_value": "355000.00", "business_income_value": "85000.00", "source_document": 2}, {"location_number": "10", "address": "1296 Example Street, Exampleport, WA 00092", "construction": "ISO 6 - Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1968", "stories": "1", "sprinklered": "yes", "building_value": "10992000.00", "contents_value": "6003000.00", "business_income_value": "3198000.00", "source_document": 2}, {"location_number": "11", "address": "4664 Example Street, Exampleport, WA 00040", "construction": "ISO 6 - Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1951", "stories": "1", "sprinklered": "yes", "building_value": "6102000.00", "contents_value": "8073000.00", "business_income_value": "1633000.00", "source_document": 2}, {"location_number": "12", "address": "9257 Mock Boulevard, Exampleport, WA 00052", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1979", "stories": "1", "sprinklered": "no", "building_value": "2347000.00", "contents_value": "1363000.00", "business_income_value": "321000.00", "source_document": 2}, {"location_number": "13", "address": "7287 Fixture Way, Exampleport, WA 00095", "construction": "Modified Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1997", "stories": "1", "sprinklered": "yes", "building_value": "8497000.00", "contents_value": "12453000.00", "business_income_value": "2864000.00", "source_document": 2}, {"location_number": "14", "address": "8917 Placeholder Avenue, Exampleport, WA 00096", "construction": "ISO 6 - Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1973", "stories": "2", "sprinklered": "partial", "building_value": "25146000.00", "contents_value": "33387000.00", "business_income_value": "3184000.00", "source_document": 2}, {"location_number": "15", "address": "1984 Synthetic Road, Exampleport, WA 00055", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1945", "stories": "1", "sprinklered": "no", "building_value": "11582000.00", "contents_value": "10131000.00", "business_income_value": "4582000.00", "source_document": 2}, {"location_number": "16", "address": "217 Test Court, Exampleport, WA 00022", "construction": "ISO 3 - Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1963", "stories": "1", "sprinklered": "yes", "building_value": "8772000.00", "contents_value": "4920000.00", "business_income_value": "1853000.00", "source_document": 2}, {"location_number": "17", "address": "4128 Placeholder Avenue, Exampleport, WA 00056", "construction": "ISO 3 - Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1987", "stories": "1", "sprinklered": "yes", "building_value": "14575000.00", "contents_value": "16713000.00", "business_income_value": "2160000.00", "source_document": 2}, {"location_number": "18", "address": "3345 Stub Close, Exampleport, WA 00029", "construction": "Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1973", "stories": "1", "sprinklered": "partial", "building_value": "9676000.00", "contents_value": "8256000.00", "business_income_value": "1786000.00", "source_document": 2}, {"location_number": "19", "address": "4277 Sample Lane, Exampleport, WA 00035", "construction": "Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1984", "stories": "1", "sprinklered": "yes", "building_value": "5644000.00", "contents_value": "6755000.00", "business_income_value": "1335000.00", "source_document": 2}, {"location_number": "20", "address": "74 Synthetic Road, Exampleport, WA 00035", "construction": "Masonry Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1978", "stories": "1", "sprinklered": "yes", "building_value": "7603000.00", "contents_value": "4311000.00", "business_income_value": "3002000.00", "source_document": 2}, {"location_number": "21", "address": "5226 Test Court, Exampleport, WA 00002", "construction": "Tilt-up Concrete", "occupancy": "Light Manufacturing", "year_built": "2010", "stories": "1", "sprinklered": "partial", "building_value": "7114000.00", "contents_value": "7441000.00", "business_income_value": "1573000.00", "source_document": 2}, {"location_number": "22", "address": "6885 Trial Parkway, Exampleport, WA 00033", "construction": "Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "yes", "building_value": "11650000.00", "contents_value": "7864000.00", "business_income_value": "3222000.00", "source_document": 2}, {"location_number": "23", "address": "4571 Mock Boulevard, Exampleport, WA 00052", "construction": "ISO 3 - Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "2014", "stories": "1", "sprinklered": "no", "building_value": "3538000.00", "contents_value": "1909000.00", "business_income_value": "1138000.00", "source_document": 2}, {"location_number": "24", "address": "5846 Test Court, Exampleport, WA 00005", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1973", "stories": "1", "sprinklered": "yes", "building_value": "5466000.00", "contents_value": "4961000.00", "business_income_value": "425000.00", "source_document": 2}, {"location_number": "25", "address": "4489 Specimen Place, Exampleport, WA 00062", "construction": "Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1936", "stories": "2", "sprinklered": "yes", "building_value": "9541000.00", "contents_value": "9721000.00", "business_income_value": "991000.00", "source_document": 2}, {"location_number": "26", "address": "3673 Synthetic Road, Exampleport, WA 00027", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1957", "stories": "1", "sprinklered": "partial", "building_value": "8264000.00", "contents_value": "4443000.00", "business_income_value": "1555000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-06-11", "cause": "Hail damage to roof and HVAC units", "paid": "43277.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2022-08-21", "cause": "Vandalism - graffiti and broken windows", "paid": "4067.40", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2023-09-08", "cause": "Utility surge damaged controls and VFDs", "paid": "27789.70", "reserved": "10790.23", "status": "reopened", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2023-11-29", "cause": "Floor drain backup", "paid": "4937.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2024-03-26", "cause": "Cooking fire in break room", "paid": "19560.92", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2024-11-15", "cause": "Cooking fire in break room", "paid": "5455.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2025-02-23", "cause": "Burst pipe in ceiling, stock wet", "paid": "46025.58", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2025-05-03", "cause": "Lightning damaged fire alarm panel", "paid": "5082.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2025-05-12", "cause": "Hail broke skylights and dented RTUs", "paid": "71334.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2025-06-22", "cause": "Hailstorm - skylights broken", "paid": "41867.97", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2025-07-25", "cause": "Water damage - burst supply pipe", "paid": "20732.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2025-11-20", "cause": "Sewer backup in basement", "paid": "87405.49", "reserved": "89752.54", "status": "open", "valuation_date": "2026-06-19", "source_document": 3}, {"date_of_loss": "2026-05-21", "cause": "Hail damage to roof and HVAC units", "paid": "4073.43", "reserved": "77848.37", "status": "open", "valuation_date": "2026-06-19", "source_document": 3}], "totals": {"location_count": "26", "total_building": "216791000.00", "total_contents": "208856000.00", "total_business_income": "47147000.00", "total_insured_value": "472794000.00", "loss_count": "13", "total_paid": "381607.49", "total_reserved": "178391.14", "total_incurred": "559998.63"}, "consistency": [{"field": "locations[20].contents_value", "documents": [2, 5], "authoritative_document": 5, "rule": "latest_correction_wins"}]}`

## b-extract-r3train-2291 (complaint, layout chat, noise none)

```text
=== Document 1 of 3: Chat transcript, April 11, 2026, Exampleford Bank web chat ===
Chat started April 11, 2026 12:05
Gale (Exampleford Bank): Hi there, Gale here. How can I help today?
Customer (Wren Synthby): Hello, I need help with my Premier Savings account.
Customer (Wren Synthby): (account ending 1630)
Customer (Wren Synthby): I saw that something was wrong on March 10, 2026, when I tried to pay a bill.
Gale (Exampleford Bank): Can you tell me a bit more?
Customer (Wren Synthby): My account was closed on 03/07/2026 and nobody has told me why.
Customer (Wren Synthby): I want my account reopened.
Gale (Exampleford Bank): I've raised this as a complaint for you. The complaints team will be in touch.

=== Document 2 of 3: Holding reply letter (copy), 04/22/2026, Correspondence system ===
Exampleford Bank
Customer Relations

04/20/2026

Dear Wren Synthby,

Thank you for contacting us on April 11, 2026 about your account. We have logged your complaint under reference CMP-2026-624161.

We may need to contact you for more information, and we may ask to see copies of letters or statements you hold. We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

A member of our customer relations team, Ivo Nullberg, is now handling your complaint. If anything changes in the meantime, please tell us.

Yours sincerely,
Ivo Nullberg
Customer Relations
Exampleford Bank

=== Document 3 of 3: Activity extract (internal), 04/21/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 01/17/2026 to 03/07/2026    Currency: USD
Printed: 04/21/2026 by complaints investigation

Date        Description                                              Amount     Balance
01/19/2026  Transfer from checking account                            150.27    2,589.98
01/19/2026  Transfer to checking account                              -45.43    2,544.55
01/20/2026  Transfer to checking account                              -41.39    2,503.16
01/24/2026  Transfer from checking account                            266.49    2,769.65
01/30/2026  Transfer to checking account                             -199.16    2,570.49
01/30/2026  Transfer to checking account                             -298.95    2,271.54
02/12/2026  Transfer to checking account                             -180.15    2,091.39
02/13/2026  Interest paid                                              2.56    2,093.95
02/15/2026  Transfer to checking account                             -179.45    1,914.50
02/20/2026  Transfer from checking account                            513.79    2,428.29
02/28/2026  Transfer from checking account                            434.52    2,862.81
03/02/2026  Transfer to checking account                             -286.70    2,576.11
03/03/2026  Transfer from checking account                            178.11    2,754.22

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Wren Synthby", "source_document": 1}, "account_last4": {"value": "1630", "source_document": 1}, "product": {"value": "Premier Savings account", "source_document": 1}, "firm_reference": {"value": "CMP-2026-624161", "source_document": 2}, "desired_outcome": {"value": "reopen_account", "source_document": 1}, "issues": [{"issue": "account_closure", "evidence_quote": "My account was closed on 03/07/2026 and nobody has told me why.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-04-11", "channel": "chat", "party": "customer", "source_document": 1}, {"date": "2026-04-20", "channel": "letter", "party": "firm", "source_document": 2}], "consistency": []}`

## b-extract-r3train-1661 (complaint, layout chat, noise changed_request, correction, name_variant)

```text
=== Document 1 of 5: Chat transcript, 16/07/2026, Exampleford Bank plc web chat ===
Chat started 16 Jul 2026 18:42
Zora (Exampleford Bank plc): Hello, you are chatting with Zora. How can I help?
Zora (Exampleford Bank plc): Can I just take your name and the postcode on the account?
Customer (Hana Draftwell): Hana Draftwell, ZZ99 9EL
Zora (Exampleford Bank plc): Thanks for that. How can I help?
Customer (Hana Draftwell): Hi. I have a problem with my Cashback credit card.
Customer (Hana Draftwell): The card number ends in 4700.
Zora (Exampleford Bank plc): Bear with me a moment.
Customer (Hana Draftwell): I saw that something was wrong on 12 Jun 2026, when I checked and nothing had happened.
Zora (Exampleford Bank plc): I see. Go on.
Customer (Hana Draftwell): I rang your helpline on 11/07/2026. They said I would need to put my complaint in writing.
Customer (Hana Draftwell): The replacement card I was promised three weeks ago has still not been sent.
Zora (Exampleford Bank plc): OK, I've noted that.
Customer (Hana Draftwell): Your agents keep phoning me late in the evening about a balance of £1,996.09 that was settled.
Customer (Hana Draftwell): Please fix this and tell me when it is done.
Zora (Exampleford Bank plc): OK, I've put this through as a complaint. Is there anything else I can help with today?

=== Document 2 of 5: Call note, 22 Jul 2026, Contact centre system ===
CALL NOTE | inbound | agent: Elio Trialby | caller: HANA DRAFTWELL | 22/07/2026 19:19
- Customer called in.
- Identity verified.
- Complaint logged under reference CR/6751329.
- Call duration 9 minutes.
- Advised that the customer relations team is reviewing the complaint.
- Customer asked how long the review will take; explained we will write with an update.

=== Document 3 of 5: Letter (scanned), 27/07/2026, Post room ===
Hana Draftwell
169 Sample Lane
Testbury ZZ99 9EL

Complaints Department
Exampleford Bank plc

To whom it may concern,

Sorry to write again, but this is still not fixed. Correction to my earlier message: the amount was £2,111.04, not 1,996.09 GBP. Having thought about it, I have changed what I am asking for: rather than asking you to deal with my request, I now want the calls and letters stopped.

Yours faithfully,
Hana Draftwell

=== Document 4 of 5: Call note, 28 Jul 2026, Contact centre system ===
CALL NOTE | outbound | agent: Elio Trialby | caller: HANA DRAFTWELL | 28/07/2026 15:49
- Called the customer back as promised.
- Identity verified.
- Confirmed contact preferences: email.
- Checked recent transactions with the customer.
- Talked the customer through the complaints process.
- Customer frustrated at waiting for a call back; call back offered.
- Advised customer we will write within the usual timescale.

=== Document 5 of 5: Holding reply letter (copy), 04/08/2026, Correspondence system ===
Exampleford Bank plc
Customer Relations

3 Aug 2026

Dear Hana Draftwell,

Thank you for contacting us on 16/07/2026 about your concerns. We have passed your complaint to our customer relations team under reference CR/6751329. You can call us on 0808 157 0847 between 8am and 8pm, Monday to Saturday. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold. Please keep this letter, as you may need the reference if you contact us again.

Yours sincerely,
Elio Trialby
Customer Relations
Exampleford Bank plc
```

Gold: `{"complainant_name": {"value": "Hana Draftwell", "source_document": 1}, "account_last4": {"value": "4700", "source_document": 1}, "product": {"value": "Cashback credit card", "source_document": 1}, "firm_reference": {"value": "CR/6751329", "source_document": 2}, "desired_outcome": {"value": "stop_contact", "source_document": 3}, "issues": [{"issue": "servicing_delay", "evidence_quote": "The replacement card I was promised three weeks ago has still not been sent.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "collection_contact", "evidence_quote": "Your agents keep phoning me late in the evening about a balance of £1,996.09 that was settled.", "amount": "2111.04", "amount_source_document": 3, "source_document": 1}], "contacts": [{"date": "2026-07-16", "channel": "chat", "party": "customer", "source_document": 1}, {"date": "2026-07-22", "channel": "phone", "party": "customer", "source_document": 2}, {"date": "UNKNOWN", "channel": "letter", "party": "customer", "source_document": 3}, {"date": "2026-07-28", "channel": "phone", "party": "firm", "source_document": 4}, {"date": "2026-08-03", "channel": "letter", "party": "firm", "source_document": 5}], "consistency": [{"field": "desired_outcome", "documents": [1, 3], "authoritative_document": 3, "rule": "latest_customer_statement_wins"}, {"field": "issues[1].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "customer_correction_wins"}]}`

## b-extract-r3train-1184 (complaint, layout letter, noise correction, ocr, quoted_thread)

```text
=== Document 1 of 4: Letter (scanned), 05/08/2026, Post room ===
Xia Sandboxer
238 Fixture Way
Exampleford ZZ99 2ZE

3 Aug 2026

Complaints Department
Demoshire Building Society

To whom it may concern,

This is about my Cashback credit card with Demoshire Building Society. (card ending 5917)

I saw that something was wrong on 18 Jul 2026, when the money had still not arrived. I sent a payment of £2,055.44 on 14 Jul 2026 and it has still not been credited to my account. I took screenshots at the time and still have them.

I would rather deal with this by email if possible. I need you to sort out my account so this stops happening.

Kind regards,
Xia Sandboxer

=== Document 2 of 4: Letter (scanned), 13 Aug 2026, Post room ===
Xia Sandboxer
.238 Fixture Way
Exampleford ZZ99 2ZE

12/08/2026

Complaints Department
Demoshire Building Society

Dear Sir or Madam,

This is a follow-up, as the problem is still there. Your report to the credit reference agencies still shows an account I closed last year as open.

I am at work during the day, so pleas.e` call after 6 if you need to. I have been a customer for many years.

Yours faithfully,
Xia Sandboxer

=== Document 3 of 4: Email, 21 Aug 2026, Complaints mailbox ===
From: Xia Sandboxer <xia56@example.net>
To: complaints@demoshire.example.com
Date: 21 Aug 2026
Subject: Still not resolved

I have had no proper answer since 12 Aug 2026, so I am writing again. Sorry, I gave the wrong figure before. It was £2,481.92, not £2,055.44. I will be out of town for a few days next week, but email still reaches me.

I am happy to send you whatever paperwork helps.

Kind regards,
Xia Sandboxer

=== Document 4 of 4: Email, 23 Aug 2026, Complaints mailbox ===
From: Xia Sandboxer <xia56@example.net>
To: complaints@demoshire.example.com
Date: 23/08/2026
Subject: Re: my complaint

This is a follow-up, as the problem is still there. My contact details are the same as on your file.

Kind regards,
Xia Sandboxer

On 21/08/2026, Xia Sandboxer wrote:
> From: Xia Sandboxer <xia56@example.net>
> To: complaints@demoshire.example.com
> Date: 21 Aug 2026
> Subject: Still not resolved
>
> I have had no proper answer since 12 Aug 2026, so I am writing again. Sorry, I gave the wrong figure before. It was £2,481.92, not £2,055.44. I will be out of town for a few days next week, but email still reaches me.
>
> I am happy to send you whatever paperwork helps.
>
> Kind regards,
> Xia Sandboxer
```

Gold: `{"complainant_name": {"value": "Xia Sandboxer", "source_document": 1}, "account_last4": {"value": "5917", "source_document": 1}, "product": {"value": "Cashback credit card", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "fix_servicing", "source_document": 1}, "issues": [{"issue": "servicing_delay", "evidence_quote": "I sent a payment of £2,055.44 on 14 Jul 2026 and it has still not been credited to my account.", "amount": "2481.92", "amount_source_document": 3, "source_document": 1}, {"issue": "credit_reporting_error", "evidence_quote": "Your report to the credit reference agencies still shows an account I closed last year as open.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 2}], "contacts": [{"date": "2026-08-03", "channel": "letter", "party": "customer", "source_document": 1}, {"date": "2026-08-12", "channel": "letter", "party": "customer", "source_document": 2}, {"date": "2026-08-21", "channel": "email", "party": "customer", "source_document": 3}, {"date": "2026-08-23", "channel": "email", "party": "customer", "source_document": 4}], "consistency": [{"field": "issues[0].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "customer_correction_wins"}]}`

## b-extract-r3train-0132 (kyc_loan, layout upload_order, noise ocr, stale_document)

```text
=== Document 1 of 6: Payslip, 2026-08-04, Email from broker ===
Quillfeather Cabinetry Inc.
165 Industrial Parkway, Notrealton, NC
Employee: Quin Pseudon    Employee ID: E95746
Pay period: July 5, 2026 - July 18, 2026
Pay date: July 24, 2026    Pay frequency: Bi-weekly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 80.00 | 26.5385 | 2,123.08 | 31,846.20

Deductions         | Current
-------------------+--------
Federal income tax | 226.29 
Social Security    | 131.63 
Medicare           | 30.78  
State income tax   | 62.60  
401(k)             | 63.69  

Gross pay (current): 2,123.08 USD
Net pay: 1,608.09 USD    Paid by direct deposit
YTD gross: 31,886.01 USD    YTD net: 24,151.13 USD

=== Document 2 of 6: Loan application summary, 2026-08-01, Loan origination system ===
Application reference: LA-2026-678247
Application date: July 31, 2026
Product: Unsecured personal loan
Amount requested: 13,300.00 USD
Purpose: Roof replacement
Primary applicant 1
  Name: Quin Pseudon
  Date of birth: September 15, 1968
  Home address: 7244 Example Street
  City / State / ZIP: Notrealton, NC 00096
  Phone: (704) 555-0137
  Employer: Quillfeather Cabinetry
  Position: Installer
  Stated annual income (gross): $55,200.00
Co-applicant 2
  Name: Lena Fictor
  Date of birth: March 22, 1985
  Home address: 7244 Example Street
  City / State / ZIP: Notrealton, NC 00096
  Phone: (336) 555-0108
  Employer: Synthby Cabinetry Partners LLC
  Position: Cabinet Maker
  Stated annual income (gross): $55,600.00

Housing: Own with mortgage, monthly payment $1,853.58

Liabilities (monthly payments)
Creditor                        | Type          | Balance    | Monthly payment
--------------------------------+---------------+------------+----------------
Fakenham-Lowe Mortgage Company  | Mortgage      | 427,355.68 | 1,853.58       
Placeholt Finance               | Personal loan | 2,205.69   | 75.95          
Nullberg Student Loan Servicing | Student loan  | 55,013.73  | 543.92         

Assets
  Checking and savings: $16,627.34
  Retirement accounts: $15,862.64

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 3 of 6: Payslip, 2026-08-03, Loan origination system ===
Synthby Cabinetry Partners LLC
775 Corporate Drive, Notrealton, NC
Employee: Lena Fictor    Employee ID: E64587
Pay period: June 16, 2026 - June 30, 2026
Pay date: June 30, 2026    Pay frequency: Semimonthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 26.7298 | 2,316.67 | 27,800.04

Deductions         | Current
-------------------+--------
Federal income tax | 290.78 
Social Security    | 143.63 
Medicare           | 33.59  
State income tax   | 66.62  
401(k)             | 115.83 

Gross pay (current): 2,316.67 USD
Net pay: 1,666.22 USD    Paid by direct deposit
YTD gross: 27,800.04 USD    YTD net: 19,994.64 USD

=== Document 4 of 6: Earnings statement, 08/03/2026, Customer upload portal ===
Quillfeather Cabinetry Inc.
165 Industrial Parkway, Notrealton, NC
Employee: Quin Pseudon    Employee ID: E95746
Pay period: March 1, 2026 - March 14, 2026
Pay date: March 20, 2026    Pay frequency: Biweekly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 80.00 | 26.5385 | 2,123.08 | 12,738.48
Overtime | 1.00  | 39.81   | 39.81    | 39.81    

Deductions         | Current
-------------------+--------
Federal income tax | 230.53 
Social Security    | 134.10 
Medicare           | 31.36  
State income tax   | 64.14  
401(k)             | 64.89  

Gross pay (current): $2,162.89
Net pay: $1,637.87    Paid by direct deposit
YTD gross: $12,778.29    YTD net: $9,678.32

=== Document 5 of 6: Bank statement, August 4, 2026, Email from broker ===
Example Community Bank (specimen)
Account holder(s): Quin Pseudon and Lena Fictor
Checking account ****2395
Statement period: April 22, 2026 to June 21, 2026
Opening balance: $1,286.43

Date           | Description                                 | Debit    | Credit   | Balance 
---------------+---------------------------------------------+----------+----------+---------
April 24, 2026 | POS QUIKFILL #3314 NOTREALTON NC            | 54.13    |          | 1,232.30
April 26, 2026 | POS BLUE PLATE DINER NOTREALTON NC          | 41.50    |          | 1,190.80
April 26, 2026 | POS TACO CORNER NOTREALTON NC               | 27.15    |          | 1,163.65
April 27, 2026 | STREAMFLIX                                  | 15.49    |          | 1,148.16
April 27, 2026 | TUNEBOX MUSIC                               | 10.99    |          | 1,137.17
April 28, 2026 | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 79.62    |          | 1,057.55
April 28, 2026 | POS QUIKFILL #3314 NOTREALTON NC            | 62.93    |          | 994.62  
April 30, 2026 | PAYROLL DEP SYNTHBY CABINETRY PARTNE        |          | 1,666.22 | 2,660.84
May 1, 2026    | DIRECT DEP QUILLFEATHER CABINETRY I         |          | 1,608.09 | 4,268.93
May 2, 2026    | ATM WITHDRAWAL                              | 80.00    |          | 4,188.93
May 2, 2026    | POS DAILY GRIND CAFE NOTREALTON NC          | 31.25    |          | 4,157.68
May 2, 2026    | POS QUIKFILL #3314 NOTREALTON NC            | 34.93    |          | 4,122.75
May 3, 2026    | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 112.41   |          | 4,010.34
May 3, 2026    | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 123.49   |          | 3,886.85
May 4, 2026    | FAKENHAM-LOWE MORTGAGE COM PAYMENT          | 1,853.58 |          | 2,033.27
May 4, 2026    | TRANSFER TO SAVINGS                         | 400.00   |          | 1,633.27
May 6, 2026    | POS PARKSIDE APOTHECARY #0405 NOTREALTON NC | 21.40    |          | 1,611.87
May 7, 2026    | PLACEHOLT FINANCE PAYMENT                   | 75.95    |          | 1,535.92
May 7, 2026    | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 71.90    |          | 1,464.02
May 9, 2026    | POS QUIKFILL #3314 NOTREALTON NC            | 56.83    |          | 1,407.19
May 12, 2026   | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 105.32   |          | 1,301.87
May 12, 2026   | POS PARKSIDE APOTHECARY #0405 NOTREALTON NC | 25.26    |          | 1,276.61
May 13, 2026   | CLEARWAVE MOBILE AUTOPAY                    | 75.10    |          | 1,201.51
May 15, 2026   | DIRECT DEP QUILLFEATHER CABINETRY I         |          | 1,608.09 | 2,809.60
May 15, 2026   | PAYROLL DEP SYNTHBY CABINETRY PARTNE        |          | 1,666.22 | 4,475.82
May 15, 2026   | PEOPLES ENERGY CO AUTOPAY                   | 149.74   |          | 4,326.08
May 15, 2026   | POS TACO CORNER NOTREALTON NC               | 24.65    |          | 4,301.43
May 15, 2026   | TRANSFER TO SAVINGS                         | 420.00   |          | 3,881.43
May 18, 2026   | NULLBERG STUDENT LOAN SERV PAYMENT          | 543.92   |          | 3,337.51
May 18, 2026   | ATM WITHDRAWAL                              | 160.00   |          | 3,177.51
May 19, 2026   | POS TACO CORNER NOTREALTON NC               | 43.71    |          | 3,133.80
May 22, 2026   | POS QUIKFILL #3314 NOTREALTON NC            | 41.13    |          | 3,092.67
May 24, 2026   | POS TACO CORNER NOTREALTON NC               | 9.29     |          | 3,083.38
May 26, 2026   | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 157.99   |          | 2,925.39
May 27, 2026   | STREAMFLIX                                  | 15.49    |          | 2,909.90
May 27, 2026   | TUNEBOX MUSIC                               | 10.99    |          | 2,898.91
May 27, 2026   | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 93.21    |          | 2,805.70
May 29, 2026   | DIRECT DEP QUILLFEATHER CABINETRY I         |          | 1,608.09 | 4,413.79
May 29, 2026   | PAYROLL DEP SYNTHBY CABINETRY PARTNE        |          | 1,666.22 | 6,080.01
May 29, 2026   | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 210.69   |          | 5,869.32
May 30, 2026   | ATM WITHDRAWAL                              | 200.00   |          | 5,669.32
May 30, 2026   | TRANSFER TO SAVINGS                         | 300.00   |          | 5,369.32
May 31, 2026   | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 206.15   |          | 5,163.17
May 31, 2026   | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 194.95   |          | 4,968.22
June 3, 2026   | FAKENHAM-LOWE MORTGAGE COM PAYMENT          | 1,853.58 |          | 3,114.64
June 5, 2026   | POS PARKSIDE APOTHECARY #0405 NOTREALTON NC | 56.47    |          | 3,058.17
June 8, 2026   | PLACEHOLT FINANCE PAYMENT                   | 75.95    |          | 2,982.22
June 11, 2026  | POS DAILY GRIND CAFE NOTREALTON NC          | 16.51    |          | 2,965.71
June 12, 2026  | DIRECT DEP QUILLFEATHER CABINETRY I         |          | 1,608.09 | 4,573.80
June 13, 2026  | POS QUIKFILL #3314 NOTREALTON NC            | 70.33    |          | 4,503.47
June 13, 2026  | TRANSFER TO SAVINGS                         | 380.00   |          | 4,123.47
June 14, 2026  | POS BUILDRIGHT HOME CENTER NOTREALTON NC    | 50.74    |          | 4,072.73
June 14, 2026  | POS QUIKFILL #3314 NOTREALTON NC            | 41.49    |          | 4,031.24
June 15, 2026  | PAYROLL DEP SYNTHBY CABINETRY PARTNE        |          | 1,666.22 | 5,697.46
June 15, 2026  | CLEARWAVE MOBILE AUTOPAY                    | 75.10    |          | 5,622.36
June 15, 2026  | PEOPLES ENERGY CO AUTOPAY                   | 203.71   |          | 5,418.65
June 18, 2026  | NULLBERG STUDENT LOAN SERV PAYMENT          | 543.92   |          | 4,874.73
June 18, 2026  | POS QUIKFILL #3314 NOTREALTON NC            | 42.60    |          | 4,832.13
June 20, 2026  | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 209.95   |          | 4,622.18
June 20, 2026  | POS COUNTY LINE FOODS #4013 NOTREALTON NC   | 206.70   |          | 4,415.48

Closing balance: $4,415.48

=== Document 6 of 6: State ID scan, August 1, 2026, Mobile app upload ===
STATE OF NC  IDENTIFICATION CARD
ID NO: TEST-ID-D3XPEK
Name: Lena Fictor
DOB: 03/22/1985
ADDRESS: 7244 EXAMPLE STREET, NOTREALTON NC 00096
CLASS: ID  SEX: M  HGT: 5-06
Issued: 12/04/2022    Expires: 12/04/2030
[image of holder]  [signature]
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "13300.00", "source_document": 2}, "loan_purpose": {"value": "home_improvement", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Quin Pseudon", "source_document": 2}, "date_of_birth": {"value": "1968-09-15", "source_document": 2}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "7244 Example Street", "source_document": 2}, "city": {"value": "Notrealton", "source_document": 2}, "postcode_or_zip": {"value": "00096", "source_document": 2}, "employer": {"value": "Quillfeather Cabinetry", "source_document": 2}}, {"full_name": {"value": "Lena Fictor", "source_document": 6}, "date_of_birth": {"value": "1985-03-22", "source_document": 2}, "id_document_type": {"value": "state_id", "source_document": 6}, "id_document_number": {"value": "TEST-ID-D3XPEK", "source_document": 6}, "address_line1": {"value": "7244 Example Street", "source_document": 2}, "city": {"value": "Notrealton", "source_document": 2}, "postcode_or_zip": {"value": "00096", "source_document": 2}, "employer": {"value": "Synthby Cabinetry Partners LLC", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Quillfeather Cabinetry Inc.", "amount": "2123.08", "frequency": "biweekly", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Quillfeather Cabinetry", "amount": "55200.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Synthby Cabinetry Partners LLC", "amount": "55600.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Synthby Cabinetry Partners LLC", "amount": "2316.67", "frequency": "semi_monthly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Quillfeather Cabinetry Inc.", "amount": "2162.89", "frequency": "biweekly", "basis": "gross", "source_document": 4}], "documents": [{"source_document": 1, "type": "pay_stub", "date": "2026-07-24"}, {"source_document": 2, "type": "application_summary", "date": "2026-07-31"}, {"source_document": 3, "type": "pay_stub", "date": "2026-06-30"}, {"source_document": 4, "type": "pay_stub", "date": "2026-03-20"}, {"source_document": 5, "type": "bank_statement", "date": "2026-06-21"}, {"source_document": 6, "type": "identity_document", "date": "2022-12-04"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-1570 (submission, layout abbrev, noise ocr, thousands, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 2025-11-10, submissions inbox ===
From: Quin Ashgrove-Test <qashgrovetest@westmark.example.com>
To: submissions@example.com
Date: 2025-11-10
Subject: New business submission - Notreal Restaurants Holdings LLC - eff 2026-01-01

Hi Gus,

Please find attached our new business submission for Notreal Restaurants Holdings LLC, which operates a group of casual dining restaurants from 7 locations, including the head office.

Lines requested: Commercial Property (special form)
Proposed effective date: 2026-01-01
Requesting a loss limit of $10,500,000.00 per occurrence, all perils, with flood sublimited to $2,000,000.00 per occurrence and in the annual aggregate.
The commercial auto stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Central station fire and burglar alarms at all locations.
- The insured leases Locs 1, 2, 5 and 7 on triple-net terms and insures the building there.
- The oldest building (Loc 5) had its roof, wiring and plumbing updated in 2019.
- The incumbent's loss control visit in August 2025 made 3 recommendations; all are complied with.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
The commercial property loss run is valued as of 2025-08-04; we have asked the carrier for an update.

Thanks,
Quin Ashgrove-Test
Westmark Insurance Brokers LLC
(201) 555-0125

=== Document 2 of 5: Schedule of values, 2025-11-10, email attachment ===
STATEMENT OF VALUES - Notreal Restaurants Holdings LLC
Values in USD 000s (thousands)

Loc | Address                                         | Const                   | Occ        | Yr   | Stry | Spr     | Bldg   | BPP   | BI/EE | TIV   
----+-------------------------------------------------+-------------------------+------------+------+------+---------+--------+-------+-------+-------
1   | 3967 Test Court, Fixture City, AZ 00015         | Fire Resistive          | Restaurant | 2001 | 2    | Yes     | 3,834  | 1,848 | 981   | 6,663 
2   | 163 Fixture Way, Placeholder Springs, CO 00006  | Non-Combustible         | Office     | 1964 | 1    | No      | 2,147  | 599   | 0     | 2,746 
3   | 6198 Dummy Terrace, Fixture City, AZ 00035      | Metal Building          | Restaurant |      | 1    | Partial | 900    | 417   | 132   | 1,449 
4   | 7350 Demo Drive, Placeholder Springs, CO 00066  | ISO 3 - Non-Combustible | Restaurant | 1968 | 2    | Yes     | 4,910  | 2,263 | 0     | 7,173 
5   | 2312 Sample Lane, Placeholder Springs, CO 00064 | Fire Resistive          | Restaurant | 1945 | 1    | Yes     | 2,930  | 1,079 | 418   | 4,427 
6   | 8456 Demo Drive, Fixture City, AZ 00063         | ISO 6 - Fire Resistive  | Restaurant | 2021 | 1    | No      | 2,889  | 833   | 652   | 4,374 
7   | 8239 Demo Drive, Fixture City, AZ 00037         | Tilt-up Concrete        | Restaurant | 1967 | 1    | Yes     | 3,039  | 1,154 | 741   | 4,934 
    | TOTAL                                           |                         |            |      |      |         | 20,649 | 8,193 | 2,924 | 31,766

=== Document 3 of 5: Commercial Property loss run, 2025-10-05, Example Mutual Insurance Co. ===
Example Mutual Insura.nce Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Notreal Restaurants Holdings LLC
Policy: CPP7485793   Terms: 2025-01-01 to 2026-01-01
Valued as of: 2025-10-05

SUMMARY BY TERM
Term      | Claims | Paid    | Reserve   | Incurred 
----------+--------+--------+-----------+----------
2025-2026 | 5      | 110.00 | 61,718.34 | 61,828.`34

CLAIM DETAIL
Claim No | Term      | Date of Loss | Descriptio'n                                | Status | Paid   | Reserve   |' Incurred 
---------+-----------+-----------.---+--------------------------------------------+--------+--------+-----------+----------
PR358316 | 2025-2026 | 2025-08-15   | Hailstorm - skylights broken                | Open   | 0.00   | 10,551.00 | 10,551.00
PR374274 | 2025-2026 | 2025-06-13   | Lightning damaged fire alarm panel         | Open   | 0.00   | 6,887.29  | 6,887.29 
PR434675 | 2025-2026 | 2025-03-12   | Frozen pipes during cold snap              | Open   | 110.00 | 15,902.00 | 16,012.00
PR461942 | 2025-2026 | 2025-08-20   | Freezer compressor failed, spoilage        | Open   | 0.00   | 12,649.05 | 12,649.05
PR860818 | 2025-2026 | 2025-08-05   | Smoke damage from fire at neighboring unit | Open   | 0.00   | 15,729.00 | 15,729.00

Claims: 5   Total paid: 110.00   Total reserve: 61,718.34

=== Document 4 of 5: Commercial Property loss run, 2025-08-04, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marinc Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Notreal Restaurants Holdings LLC
Policy: CP5125361   Terms: 2021-01-01 t'o 2025-01-01
Valued as of: 2025-08-04

SUMMARY BY TERM
Term      | Claims | Paid      | R'eserve | Incurred 
----------+--------+-----------+---------+----------
2021-2022 | 3      | 67,689.03 | 0.00    | 67,689.03
2022-2023 | 1      | 13,348.00 | 0.00    | 13,348.00
2023-2024 | `1      | 5,130.97  | 0.00    | 5,130.97 
2024-2025 | 2       | 56,620.00 | 0.00    | 56,620.00

CLAIM DETAIL
Claim No | Term      | Date of Loss |
Description                                   | Status | Paid      | Reserve | Incurred 
---------+-----------+--------------+----------------------.-------------------------+--------+----`-------+---------+----------
PR104649 | 2021-.2022  | 2021-08-01   | Lightning hit RTU, compressor burned out      | CLOSED | 26,351.03 | 0.00    | 26,351.03
PR141643 | 2021-2022 | 2021-11-15   | Arson - fire set at rear door overnight       | CLOSED |` 12,317.00 | 0.00    | 12,317.00
PR196256 | 2024-2025 | 2024-03-19   | Canopy collapse under ice and snow            | CLOSED | 14,845.00 | 0.00    | 14,845.00
PR618011 | 2021-2022 | 2021-06-11   | Power surge damaged POS terminals and servers | CLOSED | 29,021.00 | 0.00    | 29,021.00
PR735513 | 2022-2023 | 2022-04-22   | Water damage - burst supply pipe              | CLOSED | 13,348.00 | 0.00    | 13,348.00
PR850475 | 2023-2024 | 2023-08-01   | Water heater tank failure                     | CLOSED | 5,130.97  | 0.00    | 5,130.97 
PR875967 | 2024-2025 | 2024-10-22   | Toilet supply line failed overnight  
        | CLOSED | 41,775.00 | 0.00    | 41,775.00

Claims: 7   Total paid: 142,788.00   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 2025-11-10, broker ===
Line                | Carrier                            | Expiring term from | Limit          | Premium    
--------------------+------------------------------------+--------------------+----------------+------------
Commercial Auto     | Placeholder Casualty Insurance Co. | 2025-01-01         | $1,000,000 CSL | $8,400.00  
Commercial Property | Example Mutual Insurance Co.       | 2025-01-01         | $31,800,000.00 | $105,600.00
```

Gold: `{"insured_name": {"value": "Notreal Restaurants Holdings LLC", "source_document": 1}, "broker_name": {"value": "Westmark Insurance Brokers LLC", "source_document": 1}, "effective_date": {"value": "2026-01-01", "source_document": 1}, "line_of_business": {"value": "Commercial Property (special form)", "source_document": 1}, "requested_limit": {"value": "10500000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "3967 Test Court, Fixture City, AZ 00015", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "2001", "stories": "2", "sprinklered": "yes", "building_value": "3834000.00", "contents_value": "1848000.00", "business_income_value": "981000.00", "source_document": 2}, {"location_number": "2", "address": "163 Fixture Way, Placeholder Springs, CO 00006", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "1964", "stories": "1", "sprinklered": "no", "building_value": "2147000.00", "contents_value": "599000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "3", "address": "6198 Dummy Terrace, Fixture City, AZ 00035", "construction": "Metal Building", "occupancy": "Restaurant", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "partial", "building_value": "900000.00", "contents_value": "417000.00", "business_income_value": "132000.00", "source_document": 2}, {"location_number": "4", "address": "7350 Demo Drive, Placeholder Springs, CO 00066", "construction": "ISO 3 - Non-Combustible", "occupancy": "Restaurant", "year_built": "1968", "stories": "2", "sprinklered": "yes", "building_value": "4910000.00", "contents_value": "2263000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "5", "address": "2312 Sample Lane, Placeholder Springs, CO 00064", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1945", "stories": "1", "sprinklered": "yes", "building_value": "2930000.00", "contents_value": "1079000.00", "business_income_value": "418000.00", "source_document": 2}, {"location_number": "6", "address": "8456 Demo Drive, Fixture City, AZ 00063", "construction": "ISO 6 - Fire Resistive", "occupancy": "Restaurant", "year_built": "2021", "stories": "1", "sprinklered": "no", "building_value": "2889000.00", "contents_value": "833000.00", "business_income_value": "652000.00", "source_document": 2}, {"location_number": "7", "address": "8239 Demo Drive, Fixture City, AZ 00037", "construction": "Tilt-up Concrete", "occupancy": "Restaurant", "year_built": "1967", "stories": "1", "sprinklered": "yes", "building_value": "3039000.00", "contents_value": "1154000.00", "business_income_value": "741000.00", "source_document": 2}], "losses": [{"date_of_loss": "2021-06-11", "cause": "Power surge damaged POS terminals and servers", "paid": "29021.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-08-04", "source_document": 4}, {"date_of_loss": "2021-08-01", "cause": "Lightning hit RTU, compressor burned out", "paid": "26351.03", "reserved": "0.00", "status": "closed", "valuation_date": "2025-08-04", "source_document": 4}, {"date_of_loss": "2021-11-15", "cause": "Arson - fire set at rear door overnight", "paid": "12317.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-08-04", "source_document": 4}, {"date_of_loss": "2022-04-22", "cause": "Water damage - burst supply pipe", "paid": "13348.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-08-04", "source_document": 4}, {"date_of_loss": "2023-08-01", "cause": "Water heater tank failure", "paid": "5130.97", "reserved": "0.00", "status": "closed", "valuation_date": "2025-08-04", "source_document": 4}, {"date_of_loss": "2024-03-19", "cause": "Canopy collapse under ice and snow", "paid": "14845.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-08-04", "source_document": 4}, {"date_of_loss": "2024-10-22", "cause": "Toilet supply line failed overnight", "paid": "41775.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-08-04", "source_document": 4}, {"date_of_loss": "2025-03-12", "cause": "Frozen pipes during cold snap", "paid": "110.00", "reserved": "15902.00", "status": "open", "valuation_date": "2025-10-05", "source_document": 3}, {"date_of_loss": "2025-06-13", "cause": "Lightning damaged fire alarm panel", "paid": "0.00", "reserved": "6887.29", "status": "open", "valuation_date": "2025-10-05", "source_document": 3}, {"date_of_loss": "2025-08-05", "cause": "Smoke damage from fire at neighboring unit", "paid": "0.00", "reserved": "15729.00", "status": "open", "valuation_date": "2025-10-05", "source_document": 3}, {"date_of_loss": "2025-08-15", "cause": "Hailstorm - skylights broken", "paid": "0.00", "reserved": "10551.00", "status": "open", "valuation_date": "2025-10-05", "source_document": 3}, {"date_of_loss": "2025-08-20", "cause": "Freezer compressor failed, spoilage", "paid": "0.00", "reserved": "12649.05", "status": "open", "valuation_date": "2025-10-05", "source_document": 3}], "totals": {"location_count": "7", "total_building": "20649000.00", "total_contents": "8193000.00", "total_business_income": "2924000.00", "total_insured_value": "31766000.00", "loss_count": "12", "total_paid": "142898.00", "total_reserved": "61718.34", "total_incurred": "204616.34"}, "consistency": []}`

## b-extract-r3train-0037 (complaint, layout letter, noise ocr, tone)

```text
=== Document 1 of 3: Letter (scanned), 28 Sep 2026, Post room ===
Pia Exampleton
143 Dummy Terrace
Exampleford ZZ99 6SW

24 Sep 2026

Complaints Departmcnt
Sampleton Bank UK

To w`hom it may concern,

I am writing
about my Everyday Saver account. (account ending 9634) I f`irst noticed the problem on 20 Aug 2026 when I checked my online banking.

I phoned you on 07/09/2026 and was told I would need  to put my complaint in  writing. I was charged £133.88 for a subscription to Quayside Electronics that I cancelled before the renewal date.
.
The adviser I spoke to was rude and ended the call while I was still talking. The next time I called, I was told the problem would be cleared up by the end of the week. You keep adding monthly account fees that I was told would be waived.

The replacement card I was promised three weeks ago has still not been sent. Please reply in writing.

I would rather deal with this by email if possible. I want a full refund.

Regards,
Pia Exampleton

=== Document 2 of 3: Letter (scanned), 2 Oct 2026, Post room ===
Pia Exampleton
143 Dummy Terrace
Exampleford ZZ99 6SW

1 Oct 2026

Complaints Department
Sampleton Bank UK

To whom it may concern,

I am writing again about my complaint of 24/09/2026. You reported my account as in default to the credit reference agencies although it is up to date. I am really stressed about this and it has kept me up at night.

Kind regards,
Pia Exampleton

=== Document 3 of 3: Activity extract (internal), 02/10/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 31/07/2026 to 01/10/2026    Currency: GBP
Printed: 02/10/2026 by complaints investigation

Date        Description                                              Amount     Balance
31/07/2026  Transfer from current account                             97.79    3,484.72
01/08/2026  Transfer from current account                            195.54    3,680.26
04/08/2026  Transfer from current account                            228.70    3,908.96
05/08/2026  Transfer to current account                             -219.42    3,689.54
17/08/2026  Quayside Electronics subscription renewal               -133.88    3,555.66
17/08/2026  Transfer to current account                             -101.20    3,454.46
22/08/2026  Transfer from current account                            334.36    3,788.82
27/08/2026  Interest paid                                             12.51    3,801.33
01/09/2026  Transfer from current account                            369.94    4,171.27
01/09/2026  Transfer from current account                            587.23    4,758.50
10/09/2026  Transfer to current account                             -102.87    4,655.63
13/09/2026  Transfer to current account                             -113.58    4,542.05
14/09/2026  Transfer from current account                            305.81    4,847.86
14/09/2026  Transfer to current account                             -326.17    4,521.69
20/09/2026  Transfer to current account                             -305.85    4,215.84
26/09/2026  Interest paid                                              6.20    4,222.04

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Pia Exampleton", "source_document": 1}, "account_last4": {"value": "9634", "source_document": 1}, "product": {"value": "Everyday Saver account", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "refund", "source_document": 1}, "issues": [{"issue": "billing_error", "evidence_quote": "I was charged £133.88 for a subscription to Quayside Electronics that I cancelled before the renewal date.", "amount": "133.88", "amount_source_document": 1, "source_document": 1}, {"issue": "poor_service", "evidence_quote": "The adviser I spoke to was rude and ended the call while I was still talking.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "fees_charged", "evidence_quote": "You keep adding monthly account fees that I was told would be waived.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "servicing_delay", "evidence_quote": "The replacement card I was promised three weeks ago has still not been sent.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "credit_reporting_error", "evidence_quote": "You reported my account as in default to the credit reference agencies although it is up to date.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 2}], "contacts": [{"date": "2026-09-24", "channel": "letter", "party": "customer", "source_document": 1}, {"date": "2026-10-01", "channel": "letter", "party": "customer", "source_document": 2}], "consistency": []}`

## b-extract-r3train-0177 (fnol, layout voicemail, noise correction, mixed_date_formats, stale_reference)

```text
=== Document 1 of 2: Voicemail transcript, February 13, 2026, Claims line ===
Voicemail transcript (automatic speech-to-text, may contain errors)
Received February 13, 2026 08:21, length 3m 40s

Hi, this is Mara Demoworth, my policy number is HO-3197056. I need to report a claim. It happened on 02/11/2026 at about 4:30 AM, at 4496 Synthetic Road, Fixture City, AZ 00088. Basically, river flooding with two feet of water inside. I was at home when it happened. I do not know yet how much of the contents is damaged. Please call me back on (602) 555-0105. Thanks, bye.

Summary tags: new claim; Loss description: river flooding with two feet of water inside

=== Document 2 of 2: Email from insured, 02/15/2026, Claims mailbox ===
From: mara66@example.net
To: claims@example.com
Date: 02/15/2026
Subject: Policy HO-3197056 - update on my claim

Hello,

Following up on the loss I reported.

The date on my report is wrong. It happened on February 12, 2026, not February 11, 2026.

A contractor has looked at it and thinks it will be about $79,000 to fix.

My old policy number HO-6645571 lapsed when I switched to this policy, in case it shows up on your system.

We have done some temporary repairs to stop it getting worse and kept the receipts.

Let me know if it is easier to talk on the phone.

Thanks,
Mara Demoworth
Cell: (602) 555-0105
```

Gold: `{"policy_number": {"value": "HO-3197056", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Mara Demoworth", "source_document": 1}, "date_of_loss": {"value": "2026-02-12", "source_document": 2}, "time_of_loss": {"value": "04:30", "source_document": 1}, "loss_location": {"value": "4496 Synthetic Road, Fixture City, AZ 00088", "source_document": 1}, "loss_description": {"value": "river flooding with two feet of water inside", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "UNKNOWN", "source_document": null}, "estimated_amount": {"value": "79000.00", "source_document": 2}, "contact_phone": {"value": "(602) 555-0105", "source_document": 1}, "consistency": [{"field": "date_of_loss", "documents": [1, 2], "authoritative_document": 2, "rule": "insured_correction_wins"}]}`

## b-extract-r3train-2257 (submission, layout abbrev, noise subtotal_rows)

```text
=== Document 1 of 5: Broker covering email, 04/27/2026, submissions inbox ===
From: Uma Templeby <utempleby@harborline.example.com>
To: submissions@example.com
Date: 04/27/2026
Subject: New business submission - Trialby Logistics LLC - eff 06/01/2026

Hi Zora,

Please find attached our new business submission for Trialby Logistics LLC, which operates regional warehousing and third-party logistics from 16 locations, including the head office and a truck garage.

Lines requested: Property
Proposed effective date: 06/01/2026
Requesting a loss limit of $102,300,000.00 per occurrence, all perils, with flood and earthquake each sublimited to $48,000,000.00 per occurrence and in the annual aggregate.
The commercial auto and general liability stay with the incumbent and are not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Locs 2, 4, 5, 6, 7, 9 and 15 are leased; the lease makes the insured responsible for insuring the building.
- Roofs replaced at Locs 4, 6 and 15 in the last 3 years.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
The insured is open to a site visit by your loss control team.

Thanks,
Uma Templeby
Harborline Insurance Services, Inc.
(617) 555-0161

=== Document 2 of 5: Schedule of values, 04/27/2026, email attachment ===
Schedule of Values: Trialby Logistics LLC
Values in USD

Loc | Address                                       | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg        | BPP         | BI/EE      | TIV        
----+-----------------------------------------------+-------------------------+---------------------+------+------+---------+-------------+-------------+------------+------------
1   | 2559 Test Court, Demo Falls, MN 00075         | Joisted Masonry         | Warehouse           | 1961 | 1    | Full    | 9,564,000   | 11,712,000  | 1,738,000  | 23,014,000 
3   | 546 Fixture Way, Demo Falls, MN 00056         | Masonry Non-Combustible | Warehouse           | 2011 | 1    | Unk     | 16,148,000  | 6,664,000   | 3,470,000  | 26,282,000 
9   | 3833 Dummy Terrace, Demo Falls, MN 00080      | Fire Resistive          | Warehouse           | 1965 | 1    | Full    | 12,964,000  | 16,375,000  | 2,781,000  | 32,120,000 
14  | 6162 Placeholder Avenue, Demo Falls, MN 00047 | Masonry Non-Combustible | Warehouse           | 1997 | 2    | P       | 15,180,000  | 22,481,000  | 5,541,000  | 43,202,000 
16  | 7241 Stub Close, Demo Falls, MN 00016         | Non-Combustible         | Distribution Center | 2015 | 1    | Y       | 16,929,000  | 18,296,000  | 2,354,000  | 37,579,000 
    | Subtotal MN (5 locations)                     |                         |                     |      |      |         | 70,785,000  | 75,528,000  | 15,884,000 | 162,197,000
5   | 9049 Trial Parkway, Notrealton, NC 00017      | Metal Building          | Distribution Center | 2018 | 1    | Partial | 17,303,000  | 5,335,000   | 3,896,000  | 26,534,000 
6   | 5606 Stub Close, Notrealton, NC 00044         | Masonry                 | Warehouse           | 1932 | 2    | None    | 8,167,000   | 11,250,000  | 1,698,000  | 21,115,000 
15  | 7992 Mock Boulevard, Notrealton, NC 00064     | ISO 2 - Joisted Masonry | Warehouse           | 1953 | 2    | Y       | 41,505,000  | 39,662,000  | 8,015,000  | 89,182,000 
    | Subtotal NC (3 locations)                     |                         |                     |      |      |         | 66,975,000  | 56,247,000  | 13,609,000 | 136,831,000
2   | 2461 Specimen Place, Mockburg, PA 00065       | ISO 2 - Joisted Masonry | Distribution Center | 1961 | 1    | Full    | 15,032,000  | 6,314,000   | 1,947,000  | 23,293,000 
8   | 4221 Dummy Terrace, Mockburg, PA 00090        | ISO 6 - Fire Resistive  | Office              |      | 2    | Partial | 6,020,000   | 983,000     | 387,000    | 7,390,000  
10  | 5398 Mock Boulevard, Mockburg, PA 00077       | ISO 6 - Fire Resistive  | Warehouse           | 2008 |      | Full    | 19,447,000  | 15,931,000  | 4,470,000  | 39,848,000 
    | Subtotal PA (3 locations)                     |                         |                     |      |      |         | 40,499,000  | 23,228,000  | 6,804,000  | 70,531,000 
4   | 2086 Test Court, Exampleport, WA 00010        | ISO 2 - Joisted Masonry | Distribution Center | 1932 | 1    | Partial | 19,833,000  | 17,182,000  | 5,734,000  | 42,749,000 
7   | 1312 Test Court, Exampleport, WA 00014        | Non-Combustible         | Warehouse           | 1969 | 1    | Full    | 11,506,000  | 8,954,000   | 3,113,000  | 23,573,000 
11  | 2590 Specimen Place, Exampleport, WA 00046    | Frame                   | Garage              | 1993 | 1    | None    | 440,000     | 144,000     | 0          | 584,000    
12  | 3211 Stub Close, Exampleport, WA 00053        | Joisted Masonry         | Warehouse           | 2019 | 1    | Unk     | 13,362,000  | 11,750,000  | 3,364,000  | 28,476,000 
13  | 683 Trial Parkway, Exampleport, WA 00034      | Metal Building          | Warehouse           | 2001 | 2    |         | 14,936,000  | 21,161,000  | 2,660,000  | 38,757,000 
    | Subtotal WA (5 locations)                     |                         |                     |      |      |         | 60,077,000  | 59,191,000  | 14,871,000 | 134,139,000
    | TOTAL                                         |                         |                     |      |      |         | 238,336,000 | 214,194,000 | 51,168,000 | 503,698,000

Business income is 12 months BI/EE.

=== Document 3 of 5: Commercial Property loss run, 03/29/2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Trialby Logistics LLC
Policy: CPP6727138   Terms: 06/01/2025 to 06/01/2026
Valued as of: 03/29/2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve    | Incurred  
----------+--------+-----------+------------+-----------
2025-2026 | 5      | 86,277.45 | 145,784.92 | 232,062.37

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                           | Status | Paid       | Reserve    | Incurred  
----------+-----------+--------------+---------------------------------------+--------+------------+------------+-----------
PR-292575 | 2025-2026 | 09/07/2025   | Delivery truck backed into building   | CLOSED | $23,246.00 | $0.00      | $23,246.00
PR-329662 | 2025-2026 | 01/16/2026   | Sprinkler line struck by forklift     | OPEN   | $6,653.32  | $61,775.92 | $68,429.24
PR-458921 | 2025-2026 | 08/08/2025   | Sewer backup in basement              | OPEN   | $15,857.00 | $40,733.00 | $56,590.00
PR-486187 | 2025-2026 | 11/07/2025   | Water intrusion through roof membrane | CLOSED | $40,521.13 | $0.00      | $40,521.13
PR-751410 | 2025-2026 | 01/29/2026   | Transformer failure at main service   | OPEN   | $0.00      | $43,276.00 | $43,276.00

Claims: 5   Total paid: 86,277.45   Total reserve: 145,784.92

=== Document 4 of 5: Commercial Property loss run, 03/29/2026, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Trialby Logistics LLC
Policy: CPP6921435   Terms: 06/01/2023 to 06/01/2025
Valued as of: 03/29/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2023-2024 | 0      | 0.00       | 0.00    | 0.00      
2024-2025 | 2      | 104,564.45 | 0.00    | 104,564.45

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                          | Status | Paid      | Reserve | Incurred 
----------+-----------+--------------+--------------------------------------+--------+-----------+---------+----------
PR-628791 | 2024-2025 | 04/11/2025   | Copper line split in mechanical room | CLOSED | 55,293.88 | 0.00    | 55,293.88
PR-676842 | 2024-2025 | 02/03/2025   | Roof damage from snow load           | CLOSED | 49,270.57 | 0.00    | 49,270.57

Claims: 2   Total paid: 104,564.45   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 04/27/2026, broker ===
Line                | Carrier                            | Expiring term from | Limit                   | Premium      
--------------------+------------------------------------+--------------------+-------------------------+--------------
Commercial Auto     | Sample Indemnity Company           | 06/01/2025         | $1,000,000 CSL          | $47,100.00   
Commercial Property | Placeholder Casualty Insurance Co. | 06/01/2025         | $503,700,000.00         | $1,103,200.00
General Liability   | Testbridge Specialty Insurance     | 06/01/2025         | $1,000,000 / $2,000,000 | $1,268,300.00
```

Gold: `{"insured_name": {"value": "Trialby Logistics LLC", "source_document": 1}, "broker_name": {"value": "Harborline Insurance Services, Inc.", "source_document": 1}, "effective_date": {"value": "2026-06-01", "source_document": 1}, "line_of_business": {"value": "Property", "source_document": 1}, "requested_limit": {"value": "102300000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "2559 Test Court, Demo Falls, MN 00075", "construction": "Joisted Masonry", "occupancy": "Warehouse", "year_built": "1961", "stories": "1", "sprinklered": "yes", "building_value": "9564000.00", "contents_value": "11712000.00", "business_income_value": "1738000.00", "source_document": 2}, {"location_number": "3", "address": "546 Fixture Way, Demo Falls, MN 00056", "construction": "Masonry Non-Combustible", "occupancy": "Warehouse", "year_built": "2011", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "16148000.00", "contents_value": "6664000.00", "business_income_value": "3470000.00", "source_document": 2}, {"location_number": "9", "address": "3833 Dummy Terrace, Demo Falls, MN 00080", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "1965", "stories": "1", "sprinklered": "yes", "building_value": "12964000.00", "contents_value": "16375000.00", "business_income_value": "2781000.00", "source_document": 2}, {"location_number": "14", "address": "6162 Placeholder Avenue, Demo Falls, MN 00047", "construction": "Masonry Non-Combustible", "occupancy": "Warehouse", "year_built": "1997", "stories": "2", "sprinklered": "partial", "building_value": "15180000.00", "contents_value": "22481000.00", "business_income_value": "5541000.00", "source_document": 2}, {"location_number": "16", "address": "7241 Stub Close, Demo Falls, MN 00016", "construction": "Non-Combustible", "occupancy": "Distribution Center", "year_built": "2015", "stories": "1", "sprinklered": "yes", "building_value": "16929000.00", "contents_value": "18296000.00", "business_income_value": "2354000.00", "source_document": 2}, {"location_number": "5", "address": "9049 Trial Parkway, Notrealton, NC 00017", "construction": "Metal Building", "occupancy": "Distribution Center", "year_built": "2018", "stories": "1", "sprinklered": "partial", "building_value": "17303000.00", "contents_value": "5335000.00", "business_income_value": "3896000.00", "source_document": 2}, {"location_number": "6", "address": "5606 Stub Close, Notrealton, NC 00044", "construction": "Masonry", "occupancy": "Warehouse", "year_built": "1932", "stories": "2", "sprinklered": "no", "building_value": "8167000.00", "contents_value": "11250000.00", "business_income_value": "1698000.00", "source_document": 2}, {"location_number": "15", "address": "7992 Mock Boulevard, Notrealton, NC 00064", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "1953", "stories": "2", "sprinklered": "yes", "building_value": "41505000.00", "contents_value": "39662000.00", "business_income_value": "8015000.00", "source_document": 2}, {"location_number": "2", "address": "2461 Specimen Place, Mockburg, PA 00065", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Distribution Center", "year_built": "1961", "stories": "1", "sprinklered": "yes", "building_value": "15032000.00", "contents_value": "6314000.00", "business_income_value": "1947000.00", "source_document": 2}, {"location_number": "8", "address": "4221 Dummy Terrace, Mockburg, PA 00090", "construction": "ISO 6 - Fire Resistive", "occupancy": "Office", "year_built": "UNKNOWN", "stories": "2", "sprinklered": "partial", "building_value": "6020000.00", "contents_value": "983000.00", "business_income_value": "387000.00", "source_document": 2}, {"location_number": "10", "address": "5398 Mock Boulevard, Mockburg, PA 00077", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "2008", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "19447000.00", "contents_value": "15931000.00", "business_income_value": "4470000.00", "source_document": 2}, {"location_number": "4", "address": "2086 Test Court, Exampleport, WA 00010", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Distribution Center", "year_built": "1932", "stories": "1", "sprinklered": "partial", "building_value": "19833000.00", "contents_value": "17182000.00", "business_income_value": "5734000.00", "source_document": 2}, {"location_number": "7", "address": "1312 Test Court, Exampleport, WA 00014", "construction": "Non-Combustible", "occupancy": "Warehouse", "year_built": "1969", "stories": "1", "sprinklered": "yes", "building_value": "11506000.00", "contents_value": "8954000.00", "business_income_value": "3113000.00", "source_document": 2}, {"location_number": "11", "address": "2590 Specimen Place, Exampleport, WA 00046", "construction": "Frame", "occupancy": "Garage", "year_built": "1993", "stories": "1", "sprinklered": "no", "building_value": "440000.00", "contents_value": "144000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "12", "address": "3211 Stub Close, Exampleport, WA 00053", "construction": "Joisted Masonry", "occupancy": "Warehouse", "year_built": "2019", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "13362000.00", "contents_value": "11750000.00", "business_income_value": "3364000.00", "source_document": 2}, {"location_number": "13", "address": "683 Trial Parkway, Exampleport, WA 00034", "construction": "Metal Building", "occupancy": "Warehouse", "year_built": "2001", "stories": "2", "sprinklered": "UNKNOWN", "building_value": "14936000.00", "contents_value": "21161000.00", "business_income_value": "2660000.00", "source_document": 2}], "losses": [{"date_of_loss": "2025-02-03", "cause": "Roof damage from snow load", "paid": "49270.57", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-29", "source_document": 4}, {"date_of_loss": "2025-04-11", "cause": "Copper line split in mechanical room", "paid": "55293.88", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-29", "source_document": 4}, {"date_of_loss": "2025-08-08", "cause": "Sewer backup in basement", "paid": "15857.00", "reserved": "40733.00", "status": "open", "valuation_date": "2026-03-29", "source_document": 3}, {"date_of_loss": "2025-09-07", "cause": "Delivery truck backed into building", "paid": "23246.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-29", "source_document": 3}, {"date_of_loss": "2025-11-07", "cause": "Water intrusion through roof membrane", "paid": "40521.13", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-29", "source_document": 3}, {"date_of_loss": "2026-01-16", "cause": "Sprinkler line struck by forklift", "paid": "6653.32", "reserved": "61775.92", "status": "open", "valuation_date": "2026-03-29", "source_document": 3}, {"date_of_loss": "2026-01-29", "cause": "Transformer failure at main service", "paid": "0.00", "reserved": "43276.00", "status": "open", "valuation_date": "2026-03-29", "source_document": 3}], "totals": {"location_count": "16", "total_building": "238336000.00", "total_contents": "214194000.00", "total_business_income": "51168000.00", "total_insured_value": "503698000.00", "loss_count": "7", "total_paid": "190841.90", "total_reserved": "145784.92", "total_incurred": "336626.82"}, "consistency": []}`
