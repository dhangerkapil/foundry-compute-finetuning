# Review sample, round 3 (generator 1.4.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 5. Verdicts are in data/REVIEW.md.

## b-code-r3train-1026 (lob, layout classic, noise valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 30 Oct 2025, submissions inbox ===
From: Hana Trialby <hana.trialby@example.net>
To: submissions@example.com
Date: 30 Oct 2025
Subject: New business submission - Fictor Fabrication Holdings LLC - eff 1 Jan 2026

Hi Pia,

Please find attached our new business submission for Fictor Fabrication Holdings LLC, which operates metal fabrication and powder coating from 26 locations.

Lines requested: Commercial Property / Commercial General Liability / Umbrella
Proposed effective date: 1 Jan 2026
Requesting a blanket limit of $493,000,000.00 across all locations.
The commercial auto and workers compensation stay with the incumbent and are not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- General liability: annual gross sales $831,860,000.00; 26 premises.
- Umbrella: over the general liability, auto liability and employers liability; follow form.

Risk details:
- Recent acquisitions are included in the schedule.
- Maintenance is done by in-house staff at the larger sites and by local contractors elsewhere.
- Certificates of insurance are collected from all subcontractors and vendors.

Attachments: Schedule of values; Commercial Property loss run; General Liability loss run; Prior coverage summary.
The general liability loss run is valued as of 2 Jun 2025; we have asked the carrier for an update.

Thanks,
Hana Trialby
Copperleaf Insurance Brokers LLC
(702) 555-0107

=== Document 2 of 5: Schedule of values, 30 Oct 2025, email attachment ===
Fictor Fabrication Holdings LLC - SOV for new business submission
Values in USD

Loc # | Street Address                                 | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building     | Contents    | Business Income | Total TIV  
------+------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+--------------+-------------+-----------------+------------
001   | 1474 Synthetic Road, Notrealton, NC 00060      | ISO 2 - Joisted Masonry | Machine Shop        | 2020       | 1       | Unk         | $4,207,000   | 2,693,000   | $488,000        | $7,388,000 
002   | 3038 Specimen Place, Notrealton, NC 00021      | ISO 6 - Fire Resistive  | Light Manufacturing |            | 1       | Yes         | $7,432,000   | $10,949,000 | $2,056,000      | 20,437,000 
003   | 1469 Trial Parkway, Stubbsville, GA 00082      | ISO 2 - Joisted Masonry | Machine Shop        | 1969       | 1       | N           | 4,692,000    | 3,933,000   | 306,000         | 8,931,000  
004   | 6988 Stub Close, Stubbsville, GA 00095         | ISO 6 - Fire Resistive  | Machine Shop        | 1937       | 1       | 100%        | 2,176,000    | 1,298,000   | $868,000        | $4,342,000 
005   | 3442 Trial Parkway, Notrealton, NC 00062       | ISO 3 - Non-Combustible | Office              | 1985       | 4       | Partial     | $15,363,000  | 1,792,000   | 3,782,000       | $20,937,000
006   | 3256 Synthetic Road, Notrealton, NC 00018      | Masonry Non-Combustible | Light Manufacturing | 2018       | 1       | P           | $9,332,000   | $10,689,000 | $0              | $20,021,000
007   | 9420 Test Court, Notrealton, NC 00017          | ISO 3 - Non-Combustible | Warehouse           | 1997       | 1       |             | $13,158,000  | 4,277,000   | $2,706,000      | $20,141,000
008   | 5578 Example Street, Stubbsville, GA 00083     | Fire Resistive          | Machine Shop        | 1988       |         | Full        | $1,519,000   | $1,270,000  | $475,000        | $3,264,000 
009   | 5121 Demo Drive, Stubbsville, GA 00021         | Masonry Non-Combustible | Warehouse           | 1958       | 1       | Partial     | 16,709,000   | $18,929,000 | 4,419,000       | $40,057,000
010   | 5042 Mock Boulevard, Stubbsville, GA 00077     | ISO 3 - Non-Combustible | Machine Shop        | 2007       | 2       | N           | 5,762,000    | 8,361,000   | 1,064,000       | 15,187,000 
011   | 6647 Mock Boulevard, Notrealton, NC 00040      | Metal Building          | Light Manufacturing | 1991       | 2       | None        | 8,958,000    | $11,499,000 | $2,240,000      | $22,697,000
012   | 3206 Dummy Terrace, Stubbsville, GA 00083      | Fire Resistive          | Light Manufacturing | 1930       | 1       | P           | $21,937,000  | 25,306,000  | $2,508,000      | $49,751,000
013   | 4163 Mock Boulevard, Notrealton, NC 00034      | Frame                   | Machine Shop        | 1967       | 2       | Full        | 1,909,000    | $1,249,000  | 599,000         | 3,757,000  
014   | 5677 Dummy Terrace, Stubbsville, GA 00060      | Fire Resistive          | Office              | 1944       | 6       | P           | $38,278,000  | $7,819,000  | 13,238,000      | 59,335,000 
015   | 2342 Trial Parkway, Notrealton, NC 00043       | Joisted Masonry         | Machine Shop        | 2022       | 1       | Yes         | 5,947,000    | 3,181,000   | $560,000        | 9,688,000  
016   | 8384 Sample Lane, Notrealton, NC 00097         | Joisted Masonry         | Warehouse           | 1959       |         | P           | $5,191,000   | 6,384,000   | $1,195,000      | $12,770,000
017   | 1564 Placeholder Avenue, Stubbsville, GA 00059 | ISO 2 - Joisted Masonry | Warehouse           | 1990       |         | N           | $13,721,000  | $11,594,000 | $620,000        | $25,935,000
018   | 4719 Mock Boulevard, Notrealton, NC 00022      | Non-Combustible         | Light Manufacturing | 1952       |         | P           | $4,445,000   | 4,708,000   | 667,000         | 9,820,000  
019   | 5210 Trial Parkway, Stubbsville, GA 00041      | ISO 3 - Non-Combustible | Light Manufacturing | 1997       | 1       | Full        | 6,134,000    | $7,265,000  | 222,000         | 13,621,000 
020   | 5918 Example Street, Notrealton, NC 00006      | Joisted Masonry         | Machine Shop        | 2009       | 1       | Partial     | $3,063,000   | 2,822,000   | $1,209,000      | $7,094,000 
021   | 8801 Mock Boulevard, Notrealton, NC 00099      | Fire Resistive          | Vacant              | 1974       | 1       | Y           | 2,388,000    | 0           | $0              | $2,388,000 
022   | 2433 Trial Parkway, Stubbsville, GA 00048      | Modified Fire Resistive | Machine Shop        |            | 2       | Full        | 13,564,000   | 7,895,000   | 4,826,000       | $26,285,000
023   | 6579 Stub Close, Stubbsville, GA 00069         | ISO 6 - Fire Resistive  | Light Manufacturing | 1987       | 1       | None        | $15,438,000  | 10,842,000  | 4,140,000       | 30,420,000 
024   | 8189 Fixture Way, Stubbsville, GA 00071        | Modified Fire Resistive | Light Manufacturing | 1943       | 1       | P           | 13,048,000   | $16,793,000 | $506,000        | 30,347,000 
025   | 266 Placeholder Avenue, Notrealton, NC 00087   | Fire Resistive          | Warehouse           | 1955       | 1       | No          | $14,428,000  | $7,123,000  | $2,946,000      | $24,497,000
026   | 1601 Fixture Way, Notrealton, NC 00031         | Fire Resistive          | Machine Shop        | 1995       | 1       | Y           | $1,577,000   | $1,860,000  | $470,000        | 3,907,000  
      | TOTAL                                          |                         |                     |            |         |             | $250,376,000 | 190,531,000 | $52,110,000     | 493,017,000

Business income is 12 months BI/EE.

=== Document 3 of 5: Commercial Property loss run, 18 Sep 2025, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Fictor Fabrication Holdings LLC
Policy: CPP9610951   Terms: 1 Jan 2022 to 1 Jan 2026
Valued as of: 18 Sep 2025

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2022-2023 | 0      | 0.00       | 0.00    | 0.00      
2023-2024 | 2      | 122,199.10 | 0.00    | 122,199.10
2024-2025 | 0      | 0.00       | 0.00    | 0.00      
2025-2026 | 1      | 26,557.59  | 0.00    | 26,557.59 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                            | Status | Paid      | Reserve | Incurred 
----------+-----------+--------------+----------------------------------------+--------+-----------+---------+----------
PR-101859 | 2025-2026 | 16 Aug 2025  | Wind lifted roof membrane              | Closed | 26,557.59 | 0.00    | 26,557.59
PR-812411 | 2023-2024 | 14 Oct 2023  | Delivery truck backed into building    | Closed | 50,606.10 | 0.00    | 50,606.10
PR-874168 | 2023-2024 | 24 Jan 2023  | Off-premises power outage, income loss | Closed | 71,593.00 | 0.00    | 71,593.00

Claims: 3   Total paid: 148,756.69   Total reserve: 0.00

=== Document 4 of 5: General Liability loss run, 2 Jun 2025, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Fictor Fabrication Holdings LLC
Policy: GLP5994409   Terms: 1 Jan 2022 to 1 Jan 2026
Valued as of: 2 Jun 2025

SUMMARY BY TERM
Term      | Claims | Paid     | Reserve   | Incurred 
----------+--------+----------+-----------+----------
2022-2023 | 1      | 7,702.70 | 0.00      | 7,702.70 
2023-2024 | 0      | 0.00     | 0.00      | 0.00     
2024-2025 | 0      | 0.00     | 0.00      | 0.00     
2025-2026 | 2      | 1,800.59 | 82,404.16 | 84,204.75

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                                     | Status | Paid      | Reserve    | Incurred  
---------+-----------+--------------+-------------------------------------------------+--------+-----------+------------+-----------
GL744274 | 2025-2026 | 3 Apr 2025   | Damage to customer property during installation | Open   | $1,800.59 | $1,631.81  | $3,432.40 
GL789594 | 2025-2026 | 3 Jan 2025   | Delivery driver slipped on loading dock         | Open   | $0.00     | $80,772.35 | $80,772.35
GL885223 | 2022-2023 | 28 May 2022  | Customer cut by defective product               | Closed | $7,702.70 | $0.00      | $7,702.70 

Claims: 3   Total paid: 9,503.29   Total reserve: 82,404.16

=== Document 5 of 5: Prior coverage summary, 30 Oct 2025, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium      
---------------------+------------------------------------+--------------------+-------------------------+--------------
Commercial Auto      | Sample Indemnity Company           | 1 Jan 2025         | $1,000,000 CSL          | $136,700.00  
Commercial Property  | Sample Indemnity Company           | 1 Jan 2025         | $493,000,000.00         | $493,200.00  
General Liability    | Testbridge Specialty Insurance     | 1 Jan 2025         | $1,000,000 / $2,000,000 | $2,911,200.00
Umbrella             | Placeholder Casualty Insurance Co. | 1 Jan 2025         | $5,000,000              | $41,200.00   
Workers Compensation | Sample Indemnity Company           | 1 Jan 2025         | Statutory / $1,000,000  | $287,000.00
```

Gold: `{"code": ["LOB-CP", "LOB-GL", "LOB-UMB"]}`

## b-code-r3train-0509 (peril, layout abbrev, noise broken_alignment, correction, thousands)

```text
=== Document 1 of 5: Broker covering email, October 27, 2025, submissions inbox ===
From: Milo Templeby <milo.templeby@example.com>
To: submissions@example.com
Date: October 27, 2025
Subject: New business submission - Ashgrove-Test Cold Storage Group, Inc. - eff January 1, 2026

Hi Dee,

Please find attached our new business submission for Ashgrove-Test Cold Storage Group, Inc., which operates temperature-controlled storage from 14 locations.

Lines requested: Property
Proposed effective date: January 1, 2026
Requesting a loss limit of $86,500,000.00 per occurrence and in the annual aggregate for flood and earthquake.
The general liability and commercial auto stay with the incumbent and are not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- No hazardous materials stored above incidental amounts.
- Loss control survey from last year is available on request.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Loss runs are valued within the last 90 days; let me know if you need anything else.

Thanks,
Milo Templeby
Stillwater Brokerage Group
(512) 555-0135

=== Document 2 of 5: Schedule of values, October 27, 2025, email attachment ===
Ashgrove-Test Cold Storage Group, Inc. - SOV for new business submission
Values in USD 000s (thousands)

Loc | Address                                       | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg    | BPP     | BI/EE  | TIV    
----+-----------------------------------------------+-------------------------+---------------------+------+------+---------+---------+---------+--------+--------
001 | 9494 Mock Boulevard, Demo Falls, MN 00094 | Fire Resistive | Warehouse | 1985 | 1 | N | 10,656 | 5,696 | 3,132 | 19,484
002 | 5992 Placeholder Avenue, Demo Falls, MN 00064 | Masonry Non-Combustible | Cold Storage        | 1984 | 1    | N       | 10,091  | 6,486   | 3,809  | 20,386 
003 | 3529 Test Court, Demo Falls, MN 00068 | Fire Resistive | Cold Storage | 2012 | 1 | 100% | 38,979 | 47,238 | 10,389 | 96,606
004 | 2288 Mock Boulevard, Demo Falls, MN 00055     | Joisted Masonry         | Cold Storage        | 1962 | 2    | P       | 10,548  | 12,132  | 1,825  | 24,505 
005 | 3400 Placeholder Avenue, Demo Falls, MN 00054 | ISO 3 - Non-Combustible | Office | 1991 | 1 | Partial | 3,018 | 782 | 452 | 4,252
006 | 2625 Mock Boulevard, Demo Falls, MN 00098     | Frame                   | Office              | 1937 | 3    | Full    | 10,363  | 2,002   | 4,024  | 16,389 
007 | 5246 Stub Close, Demo Falls, MN 00020         | Frame                   | Warehouse           |      | 1    | Full    | 12,009  | 5,223   | 2,663  | 19,895 
008 | 5680 Specimen Place, Demo Falls, MN 00008 | ISO 3 - Non-Combustible | Warehouse | 1988 | 2 | None | 11,191 | 14,289 | 765 | 26,245
009 | 2044 Demo Drive, Demo Falls, MN 00070 | Tilt-up Concrete | Warehouse |  | 1 | N | 8,256 | 4,628 | 262 | 13,146
010 | 2732 Sample Lane, Demo Falls, MN 00096 | Non-Combustible | Cold Storage | 1977 |  | Partial | 8,247 | 10,731 | 3,043 | 22,021
011 | 8852 Fixture Way, Demo Falls, MN 00021 | Tilt-up Concrete | Cold Storage | 1988 | 1 | Y | 6,775 | 10,152 | 1,559 | 18,486
012 | 4172 Stub Close, Demo Falls, MN 00033 | Tilt-up Concrete | Distribution Center | 1989 | 2 | Yes | 51,131 | 40,410 | 0 | 91,541
013 | 6949 Example Street, Demo Falls, MN 00067     | ISO 3 - Non-Combustible | Cold Storage        |      | 1    | 100%    | 31,437  | 41,249  | 9,688  | 82,374 
014 | 4260 Synthetic Road, Demo Falls, MN 00058     | Modified Fire Resistive | Warehouse           | 1987 | 1    | No      | 19,614  | 24,963  | 0      | 44,577 
    | TOTAL                                         |                         |                     |      |      |         | 232,315 | 225,981 | 41,611 | 499,907

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, September 12, 2025, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Ashgrove-Test Cold Storage Group, Inc.
Policy: CP6568599   Terms: January 1, 2021 to January 1, 2026
Valued as of: September 12, 2025

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 2      | 20,445.00  | 0.00      | 20,445.00 
2022-2023 | 4      | 77,482.99  | 590.00    | 78,072.99 
2023-2024 | 1      | 23,618.00  | 0.00      | 23,618.00 
2024-2025 | 1      | 4,326.97   | 0.00      | 4,326.97  
2025-2026 | 2      | 102,136.16 | 15,340.97 | 117,477.13

CLAIM DETAIL
Claim No  | Term      | Date of Loss    | Description                                | Status | Paid       | Reserve    | Incurred  
----------+-----------+-----------------+--------------------------------------------+--------+------------+------------+-----------
PR-162398 | 2022-2023 | June 30, 2022   | Electrical breakdown - switchgear failure  | CLOSED | $26,616.17 | $0.00      | $26,616.17
PR-229043 | 2023-2024 | August 15, 2023 | Hail damage to roof and HVAC units         | CLOSED | $23,618.00 | $0.00      | $23,618.00
PR-410403 | 2022-2023 | June 21, 2022   | Compressor breakdown                       | CLOSED | $40,703.00 | $0.00      | $40,703.00
PR-494423 | 2025-2026 | April 16, 2025  | Hailstorm - skylights broken               | CLOSED | $99,602.68 | $0.00      | $99,602.68
PR-564531 | 2021-2022 | May 26, 2021    | Smoke damage from fire at neighboring unit | CLOSED | $9,912.00  | $0.00      | $9,912.00 
PR-631547 | 2022-2023 | January 2, 2022 | Transformer failure at main service        | CLOSED | $8,918.82  | $0.00      | $8,918.82 
PR-791434 | 2025-2026 | March 13, 2025  | Canopy collapse under ice and snow         | OPEN   | $2,533.48  | $15,340.97 | $17,874.45
PR-807437 | 2022-2023 | April 19, 2022  | Hailstorm - skylights broken               | REOPEN | $1,245.00  | $590.00    | $1,835.00 
PR-879749 | 2024-2025 | March 2, 2024   | Hail damage to rooftop condenser fins      | CLOSED | $4,326.97  | $0.00      | $4,326.97 
PR-923596 | 2021-2022 | July 11, 2021   | Off-premises power outage, income loss     | CLOSED | $10,533.00 | $0.00      | $10,533.00

Claims: 10   Total paid: 228,009.12   Total reserve: 15,930.97

=== Document 4 of 5: Prior coverage summary, October 27, 2025, broker ===
Line                | Carrier                            | Expiring term from | Limit                   | Premium      
--------------------+------------------------------------+--------------------+-------------------------+--------------
Commercial Auto     | Mockingbird Assurance Co.          | January 1, 2025    | $1,000,000 CSL          | $84,000.00   
Commercial Property | Placeholder Casualty Insurance Co. | January 1, 2025    | $499,900,000.00         | $789,800.00  
General Liability   | Demo Fire and Marine Insurance Co. | January 1, 2025    | $1,000,000 / $2,000,000 | $1,570,900.00

=== Document 5 of 5: Broker follow-up email, October 30, 2025, submissions inbox ===
From: Milo Templeby <milo.templeby@example.com>
To: submissions@example.com
Date: October 30, 2025
Subject: RE: New business submission - Ashgrove-Test Cold Storage Group, Inc.

Hi Dee,

Quick fix to the schedule of values: the business income value for location 007 (5246 Stub Close, Demo Falls, MN 00020) should read $3,191,000.00, not 2,663 (thousands). We picked up last year's figure by mistake.

No other changes.

Milo Templeby
Stillwater Brokerage Group
```

Gold: `{"code": ["PRL-BIT-03", "PRL-EQB-01", "PRL-EQB-02", "PRL-FIR-06", "PRL-WTH-04", "PRL-WTH-06"]}`

## b-code-r3train-1836 (complaint_us, layout chat, noise ocr, tone)

```text
=== Document 1 of 3: Chat transcript, 01/16/2026, Demoridge Debt Relief web chat ===
Chat started 01/16/2026 16:02
Noor (Demoridge Debt Relief): Hello, you are chatting with Noor. How can I help?
Customer (Quin Quillfeather): I am writing about my credit repair service.
Customer (Quin Quillfeather): I first noticed the problem on December 13, 2025 when I checked my bank statement.
Noor (Demoridge Debt Relief): I understand. Please go on.
Customer (Quin Quillfeather): I phoned you on December 17, 2025 and was told there was nothing they could do.
Customer (Quin Quillfeather): They charged me before settling any debt.
Noor (Demoridge Debt Relief): I understand. Please go on.
Customer (Quin Quillfeather): The fees were much higher than they said.
Noor (Demoridge Debt Relief): I understand. Please go on.
Customer (Quin Quillfeather): On top of that, nothing was removed from my credit like they promised.
Customer (Quin Quillfeather): They took my money and settled nothing.
Customer (Quin Quillfeather): Please read this properly before replying.
Customer (Quin Quillfeather): I want a full refund.
Noor (Demoridge Debt Relief): I understand. Please go on.
Noor (Demoridge Debt Relief): Thank you, I have passed this to our complaints team.

=== Document 2 of 3: Holding reply letter (copy), 01/19/2026, Correspondence system ===
Demoridge Debt Relief
Customer Relations

01/19/2026

Dear Quin Quillfeather,

Thank you for contacting us on 01/16/2026 about your account. We have logged your complaint under reference CMP-2026-353128. We are sorry to hear about the problems you have described. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

Yours sincerely,
Dana Exampleton
Customer Relations
Demoridge Debt Relief

=== Document 3 of 3: Letter (scanned), February 1, 2026, Post room ===
[fax copy]
Quin Quillfeather
5898 Fixture Way
Mockburg, PA 00019

January 26, 2026

Complaints Department
Demoridge Debt Relief

Dear Sir or Madam,

I am following up because this is still not sorted out. If you` need to call me, the best time is after six in the evening. Please reply in writing.

I am really stressed about this and it has kept me up at night.

Regards,
Quin Quillfeather
```

Gold: `{"code": ["CFPB-DCM-003", "CFPB-DCM-001"]}`

## b-code-r3train-0931 (peril, layout abbrev, noise none)

```text
=== Document 1 of 4: Broker covering email, 11/14/2025, submissions inbox ===
From: Bea Trialby <bea.trialby@example.com>
To: submissions@example.com
Date: 11/14/2025
Subject: New business submission - Demoworth Plastics Inc. - eff 01/01/2026

Hi Yusuf,

Please find attached our new business submission for Demoworth Plastics Inc., which operates injection-molded plastic components from 14 locations.

Lines requested: Commercial Property (special form)
Proposed effective date: 01/01/2026
Requesting a blanket limit of $493,600,000.00 across all locations.
The general liability and commercial auto stay with the incumbent and are not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Loss control survey from last year is available on request.
- No hazardous materials stored above incidental amounts.
- Recent acquisitions are included in the schedule.
- Electrical, plumbing and HVAC updated at most locations since 2010.
- Roofs replaced at the two oldest buildings in the last five years.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Bea Trialby
Northgate Specialty Brokers
(702) 555-0192

=== Document 2 of 4: Schedule of values, 11/14/2025, email attachment ===
Schedule of Values: Demoworth Plastics Inc.
Values in USD

Loc | Address                                       | Const                   | Occ                 | Yr   | Stry | Spr  | Bldg        | BPP         | BI/EE      | TIV        
----+-----------------------------------------------+-------------------------+---------------------+------+------+------+-------------+-------------+------------+------------
001 | 4452 Demo Drive, Synthfield, IL 00013         | Joisted Masonry         | Light Manufacturing | 1992 | 2    | None | 37,048,000  | 37,166,000  | 6,215,000  | 80,429,000 
002 | 6123 Specimen Place, Synthfield, IL 00037     | ISO 3 - Non-Combustible | Light Manufacturing | 1969 | 1    | No   | 18,789,000  | 15,776,000  | 4,779,000  | 39,344,000 
003 | 9518 Fixture Way, Synthfield, IL 00068        | ISO 6 - Fire Resistive  | Light Manufacturing | 1992 | 1    | P    | 13,380,000  | 19,892,000  | 2,691,000  | 35,963,000 
004 | 4829 Trial Parkway, Synthfield, IL 00041      | Tilt-up Concrete        | Light Manufacturing | 1976 | 1    | Yes  | 2,250,000   | 2,572,000   | 297,000    | 5,119,000  
005 | 7062 Placeholder Avenue, Synthfield, IL 00038 | Modified Fire Resistive | Light Manufacturing | 1938 | 1    | No   | 12,000,000  | 7,229,000   | 1,005,000  | 20,234,000 
006 | 75 Dummy Terrace, Synthfield, IL 00052        | Masonry                 | Warehouse           | 1963 | 1    | No   | 8,048,000   | 4,667,000   | 2,341,000  | 15,056,000 
007 | 5250 Demo Drive, Synthfield, IL 00010         | Frame                   | Light Manufacturing |      | 2    | Full | 9,872,000   | 11,934,000  | 0          | 21,806,000 
008 | 1593 Dummy Terrace, Synthfield, IL 00009      | Tilt-up Concrete        | Light Manufacturing | 2019 | 2    | Yes  | 30,748,000  | 18,162,000  | 6,268,000  | 55,178,000 
009 | 7468 Dummy Terrace, Synthfield, IL 00059      | ISO 3 - Non-Combustible | Light Manufacturing | 1952 | 1    | P    | 5,267,000   | 5,418,000   | 1,025,000  | 11,710,000 
010 | 8143 Demo Drive, Synthfield, IL 00029         | Fire Resistive          | Light Manufacturing | 2006 | 2    | None | 31,912,000  | 43,824,000  | 12,687,000 | 88,423,000 
011 | 1143 Test Court, Synthfield, IL 00006         | Frame                   | Light Manufacturing | 1988 | 1    | Y    | 10,636,000  | 11,954,000  | 676,000    | 23,266,000 
012 | 3227 Sample Lane, Synthfield, IL 00067        | Tilt-up Concrete        | Light Manufacturing | 1998 | 1    | Yes  | 9,529,000   | 10,398,000  | 766,000    | 20,693,000 
013 | 798 Trial Parkway, Synthfield, IL 00054       | Masonry Non-Combustible | Light Manufacturing |      | 1    | N    | 18,073,000  | 10,165,000  | 4,749,000  | 32,987,000 
014 | 9651 Trial Parkway, Synthfield, IL 00033      | Frame                   | Warehouse           | 1948 | 2    | Yes  | 32,750,000  | 10,613,000  | 0          | 43,363,000 
    | TOTAL                                         |                         |                     |      |      |      | 240,302,000 | 209,770,000 | 43,499,000 | 493,571,000

=== Document 3 of 4: Commercial Property loss run, 10/09/2025, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Demoworth Plastics Inc.
Policy: CPP1334266   Terms: 01/01/2021 to 01/01/2026
Valued as of: 10/09/2025

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 0      | 0.00       | 0.00      | 0.00      
2022-2023 | 3      | 141,828.62 | 0.00      | 141,828.62
2023-2024 | 2      | 316,944.20 | 0.00      | 316,944.20
2024-2025 | 0      | 0.00       | 0.00      | 0.00      
2025-2026 | 3      | 41,738.51  | 62,898.00 | 104,636.51

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                              | Status | Paid        | Reserve    | Incurred   
---------+-----------+--------------+------------------------------------------+--------+-------------+------------+------------
PR104303 | 2025-2026 | 03/29/2025   | Hailstorm - skylights broken             | Open   | $5,241.00   | $62,898.00 | $68,139.00 
PR312758 | 2023-2024 | 11/05/2023   | Suspected arson at rear loading dock     | Closed | $293,189.62 | $0.00      | $293,189.62
PR345091 | 2022-2023 | 04/08/2022   | Cooking fire in break room               | Closed | $7,501.87   | $0.00      | $7,501.87  
PR446940 | 2025-2026 | 07/28/2025   | Break-in through rear door, stock stolen | Closed | $10,484.25  | $0.00      | $10,484.25 
PR487485 | 2022-2023 | 03/27/2022   | Forklift struck interior wall            | Closed | $22,083.75  | $0.00      | $22,083.75 
PR779473 | 2022-2023 | 06/26/2022   | Burst pipe in ceiling, stock wet         | Closed | $112,243.00 | $0.00      | $112,243.00
PR868768 | 2025-2026 | 09/03/2025   | Off-premises power outage, income loss   | Closed | $26,013.26  | $0.00      | $26,013.26 
PR936253 | 2023-2024 | 09/08/2023   | Break-in through rear door, stock stolen | Closed | $23,754.58  | $0.00      | $23,754.58 

Claims: 8   Total paid: 500,511.33   Total reserve: 62,898.00

=== Document 4 of 4: Prior coverage summary, 11/14/2025, broker ===
Line                | Carrier                            | Expiring term from | Limit                   | Premium    
--------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Auto     | Placeholder Casualty Insurance Co. | 01/01/2025         | $1,000,000 CSL          | $47,700.00 
Commercial Property | Testbridge Specialty Insurance     | 01/01/2025         | $493,600,000.00         | $536,700.00
General Liability   | Demo Fire and Marine Insurance Co. | 01/01/2025         | $1,000,000 / $2,000,000 | $924,700.00
```

Gold: `{"code": ["PRL-BIT-03", "PRL-CRM-01", "PRL-FIR-01", "PRL-FIR-04", "PRL-OTH-01", "PRL-WTH-04", "PRL-WTR-01"]}`

## b-code-r3val-0279 (complaint_uk, layout web_form, noise name_variant, tone)

```text
=== Document 1 of 5: Web form, 16/08/2026, Complaints web form ===
Online complaint form
Submitted: 16/08/2026 09:33
Name: Quin Mockford
Email: quin33@example.com
Product: travel insurance
Describe your complaint: I am writing about my travel insurance. My policy number ends 3279. I first noticed the problem on 19/07/2026 when I checked my policy documents. I phoned you on 14/08/2026 and was told I would need to put my complaint in writing. They paid nowhere near the cost of my lost luggage. They won't pay for my cancelled holiday. I ended up having to spend most of a day on the phone. Also, the policy summary was confusing. The exclusions were buried in the small print. It meant I had to chase you by phone and email several times. The main reason for my complaint is that they paid nowhere near the cost of my lost luggage. I have renewed this policy every year without a claim until now. This is the third time I have had to chase this and frankly I am running out of patience. Please explain your decision to me in writing.

=== Document 2 of 5: Call note, 24/08/2026, Contact centre system ===
CALL NOTE | outbound | agent: Dana Specimen | caller: QUIN MOCKFORD | 23 Aug 2026 10:44
- Outbound call to customer about the open complaint.
- Identity verified.
- Complaint logged under reference CR/9319683.
- Confirmed contact preferences: email.
- Customer asked for written confirmation of the complaint.
- Call duration 45 minutes.
- Advised customer we will write within the usual timescale.

=== Document 3 of 5: Email (outbound), 26/08/2026, Customer relations ===
From: Customer Relations <customer.relations@demoshire.example.com>
To: quin33@example.com
Date: 26 Aug 2026
Subject: Your complaint

Dear Quin Mockford,

Thank you for contacting us on 16/08/2026 about your complaint. We have passed your complaint to our customer relations team under reference CR/9319683. If anything changes in the meantime, please tell us. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. We are sorry to hear about the problems you have described. Please keep this email, as you may need the reference if you contact us again.

We have attached a leaflet that explains how we handle complaints.

Yours sincerely,
Dana Specimen
Customer Relations
Demoshire Insurance Services

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 5: Call note, 03/09/2026, Contact centre system ===
CALL NOTE | inbound | agent: Dana Specimen | caller: QUIN MOCKFORD | 2 Sep 2026 11:16
- Customer called again about the open complaint.
- Identity verified.
- Explained the complaints process and what happens next.

=== Document 5 of 5: Activity extract (internal), 02/09/2026, Policy administration system ===
PREMIUM COLLECTION HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 15/08/2025 to 11/07/2026    Currency: GBP
Printed: 02/09/2026 by complaints investigation

Date        Description                                              Amount   Status
18/08/2025  Monthly premium collected - direct debit                  14.44     Paid
18/09/2025  Monthly premium collected - direct debit                  14.44     Paid
18/10/2025  Monthly premium collected - direct debit                  14.44     Paid
18/11/2025  Monthly premium collected - direct debit                  14.44     Paid
18/12/2025  Monthly premium collected - direct debit                  14.44     Paid
18/01/2026  Monthly premium collected - direct debit                  14.44     Paid
18/02/2026  Monthly premium collected - direct debit                  14.44     Paid
18/03/2026  Monthly premium collected - direct debit                  14.44     Paid
18/04/2026  Monthly premium collected - direct debit                  14.44     Paid
18/05/2026  Monthly premium collected - direct debit                  14.44     Paid
18/06/2026  Monthly premium collected - direct debit                  14.44     Paid

Posted items only; pending items are not shown. Collections by direct debit.
```

Gold: `{"code": ["FCA-TRV-01", "FCA-TRV-02"]}`

## b-code-r3train-0461 (peril, layout classic, noise broken_alignment)

```text
=== Document 1 of 4: Broker covering email, 2026-09-27, submissions inbox ===
From: Dee Proxley <dee60@example.com>
To: submissions@example.com
Date: 2026-09-27
Subject: New business submission - Sandboxer Restaurants Inc. - eff 2026-12-01

Hi Gale,

Please find attached our new business submission for Sandboxer Restaurants Inc., which operates a group of casual dining restaurants from 13 locations.

Lines requested: Building and Contents
Proposed effective date: 2026-12-01
Requesting a blanket limit of $100,600,000.00 across all locations.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- No hazardous materials stored above incidental amounts.
- Loss control survey from last year is available on request.
- Several locations are leased; the leases make the insured responsible for insuring the building.
- Hot work permit program and annual infrared electrical scans in place.
- No locations in FEMA special flood hazard areas per the insured.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
All loss runs attached are currently valued.

Thanks,
Dee Proxley
Lanternhill Specialty Brokers
(808) 555-0155

=== Document 2 of 4: Schedule of values, 2026-09-27, email attachment ===
STATEMENT OF VALUES - Sandboxer Restaurants Inc.
Values in USD

Loc # | Street Address                                     | Construction            | Occupancy       | Year Built | Stories | Sprinklered | Building   | Contents    | Business Income | Total TIV  
------+----------------------------------------------------+-------------------------+-----------------+------------+---------+-------------+------------+-------------+-----------------+------------
001 | 9218 Synthetic Road, Placeholder Springs, CO 00051 | ISO 3 - Non-Combustible | Restaurant | 1952 | 1 | Y | $1,331,000 | 556,000 | 0 | 1,887,000
002   | 1767 Fixture Way, Placeholder Springs, CO 00032    | ISO 2 - Joisted Masonry | Restaurant      | 1969       | 1       | No          | 2,196,000  | 907,000     | $627,000        | 3,730,000  
003 | 1489 Stub Close, Placeholder Springs, CO 00098 | Tilt-up Concrete | Restaurant | 1967 | 1 | 100% | $2,071,000 | $450,000 | $796,000 | $3,317,000
004   | 5139 Dummy Terrace, Placeholder Springs, CO 00064  | Frame                   | Office          | 2007       | 3       | P           | $6,106,000 | 1,767,000   | 1,800,000       | $9,673,000 
005   | 3658 Trial Parkway, Placeholder Springs, CO 00068  | Fire Resistive          | Office          | 1993       | 5       | N           | 7,124,000  | $1,696,000  | $595,000        | 9,415,000  
006   | 8921 Fixture Way, Placeholder Springs, CO 00034    | Joisted Masonry         | Vacant          | 1958       | 1       | Y           | 1,713,000  | 0           | $0              | $1,713,000 
007 | 6194 Mock Boulevard, Placeholder Springs, CO 00035 | Tilt-up Concrete | Vacant | 2021 | 1 | Y | 893,000 | 0 | $0 | 893,000
008 | 2136 Example Street, Placeholder Springs, CO 00091 | Metal Building | Warehouse | 1981 | 1 | P | 3,421,000 | $1,930,000 | $245,000 | $5,596,000
009   | 8998 Specimen Place, Placeholder Springs, CO 00008 | Modified Fire Resistive | Restaurant      | 1977       |         | 100%        | $2,851,000 | $930,000    | $545,000        | $4,326,000 
010 | 8684 Example Street, Placeholder Springs, CO 00048 | ISO 2 - Joisted Masonry | Food Processing | 2004 | 1 | Y | 19,083,000 | 23,969,000 | $4,489,000 | $47,541,000
011 | 3769 Fixture Way, Placeholder Springs, CO 00036 | Masonry Non-Combustible | Restaurant | 1952 | 1 | Unk | 2,763,000 | $941,000 | 446,000 | $4,150,000
012   | 7178 Stub Close, Placeholder Springs, CO 00041     | Masonry Non-Combustible | Restaurant      | 1961       | 1       | Partial     | 2,907,000  | 1,070,000   | 304,000         | $4,281,000 
013   | 8463 Sample Lane, Placeholder Springs, CO 00003    | ISO 6 - Fire Resistive  | Restaurant      | 1991       | 1       | Partial     | 2,827,000  | $767,000    | $533,000        | 4,127,000  
 | TOTAL |  |  |  |  |  | 55,286,000 | $34,983,000 | $10,380,000 | 100,649,000

Business income is 12 months BI/EE.

=== Document 3 of 4: Commercial Property loss run, 2026-09-12, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Sandboxer Restaurants Inc.
Policy: CPP6303215   Terms: 2021-12-01 to 2026-12-01
Valued as of: 2026-09-12

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------------+----------+-----------
2021-2022 | 0      | 0.00       | 0.00     | 0.00      
2022-2023 | 1      | 66,176.55  | 0.00     | 66,176.55 
2023-2024 | 1      | 255,497.00 | 0.00     | 255,497.00
2024-2025 | 0      | 0.00       | 0.00     | 0.00      
2025-2026 | 1      | 3,149.22   | 6,246.09 | 9,395.31  

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                            | Status | Paid        | Reserve   | Incurred   
---------+-----------+--------------+----------------------------------------+--------+-------------+-----------+------------
PR578818 | 2022-2023 | 2023-02-01   | Roof leak - water damage to inventory  | Closed | $66,176.55  | $0.00     | $66,176.55 
PR718405 | 2025-2026 | 2026-07-21   | Lightning strike - alarm panel damaged | Open   | $3,149.22   | $6,246.09 | $9,395.31  
PR791719 | 2023-2024 | 2024-07-24   | Hailstorm - skylights broken           | Closed | $255,497.00 | $0.00     | $255,497.00

Claims: 3   Total paid: 324,822.77   Total reserve: 6,246.09

=== Document 4 of 4: Prior coverage summary, 2026-09-27, broker ===
Line                | Carrier                        | Expiring term from | Limit           | Premium    
--------------------+--------------------------------+--------------------+-----------------+------------
Commercial Property | Testbridge Specialty Insurance | 2025-12-01         | $100,600,000.00 | $144,200.00
```

Gold: `{"code": ["PRL-WTH-04", "PRL-WTH-05", "PRL-WTR-03"]}`

## b-code-r3train-2265 (complaint_us, layout letter, noise name_variant)

```text
=== Document 1 of 2: Letter (scanned), 04/11/2026, Post room ===
Dana Quillfeather
1541 Placeholder Avenue
Stubbsville, GA 00097

04/06/2026

Complaints Department
Sampleton Consumer Reporting

To whom it may concern,

I first noticed the problem on 03/26/2026 when I checked my credit report. I phoned you on 04/05/2026 and was told it would be sorted within five business days. The PIN for my freeze doesn't work.

My fraud alert was never added. Your adviser said it was being looked into. As a result I had to ask a relative to help me with the paperwork.

I can send copies of anything you need.

Sincerely,
Dana Quillfeather

=== Document 2 of 2: Call note, April 12, 2026, Call center system ===
CALL NOTE | inbound | agent: Kit Proxley | caller: DANA QUILLFEATHER | April 12, 2026 08:32
- Customer called in.
- Identity verified.
- Customer states: "Someone checked my credit without asking."
- Explained the complaints process and what happens next.
- Call duration 18 minutes.
- Customer was upset during the call; offered a call back at a better time.
- Advised customer we will write within the usual time frame.
```

Gold: `{"code": ["CFPB-CR-004", "CFPB-CR-002"]}`

## b-code-r3train-1131 (complaint_uk, layout chat, noise correction)

```text
=== Document 1 of 5: Chat transcript, 21 Jun 2026, Exampleford Insurance Ltd web chat ===
Chat started 21/06/2026 13:39
Yusuf (Exampleford Insurance Ltd): Hello, you are chatting with Yusuf. How can I help?
Customer (Wren Notreal): I am writing about my mobile phone insurance.
Customer (Wren Notreal): My policy number ends 9053.
Customer (Wren Notreal): I phoned you on 20 Jun 2026 and was told it would be sorted within five working days.
Yusuf (Exampleford Insurance Ltd): I understand. Please go on.
Customer (Wren Notreal): I can't make a claim through the app.
Yusuf (Exampleford Insurance Ltd): I understand. Please go on.
Customer (Wren Notreal): On the phone they said I would need to put my complaint in writing.
Yusuf (Exampleford Insurance Ltd): I understand. Please go on.
Customer (Wren Notreal): I want my claim reconsidered.
Yusuf (Exampleford Insurance Ltd): Thank you, I have passed this to our complaints team.

=== Document 2 of 5: Email (outbound), 26/06/2026, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: wnotreal@example.com
Date: 26 Jun 2026
Subject: Your complaint

Dear Wren Notreal,

Thank you for contacting us on 21/06/2026 about your concerns. We have logged your complaint under reference CR/5085575. Please keep this email, as you may need the reference if you contact us again.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. We are sorry to hear about the problems you have described.

If anything changes in the meantime, please tell us. We aim to resolve complaints as quickly as we can and will keep you updated on our progress. We have attached a leaflet that explains how we handle complaints.

Yours sincerely,
Milo Fictor
Customer Relations
Exampleford Insurance Ltd

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 5: Email, 05/07/2026, Complaints mailbox ===
From: Wren Notreal <wnotreal@example.com>
To: complaints@exampleford.example.com
Date: 5 Jul 2026
Subject: Still not resolved

I have had no proper answer since 21/06/2026, so I am writing again. Sorry, I gave the wrong number before: my policy number actually ends in 9035, not 9053. Please reply in writing.

I have renewed this policy every year without a claim until now.

Thanks,
Wren Notreal

=== Document 4 of 5: Email, 10 Jul 2026, Complaints mailbox ===
From: Wren Notreal <wnotreal@example.com>
To: complaints@exampleford.example.com
Date: 10 Jul 2026
Subject: Follow-up

I am writing again about my complaint of 21 Jun 2026. I have been a customer for many years.

Thanks,
Wren Notreal

=== Document 5 of 5: Activity extract (internal), 11/07/2026, Policy administration system ===
PREMIUM COLLECTION HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 10/07/2025 to 05/06/2026    Currency: GBP
Printed: 11/07/2026 by complaints investigation

Date        Description                                              Amount   Status
08/08/2025  Monthly premium collected - direct debit                  14.08     Paid
08/09/2025  Monthly premium collected - direct debit                  14.08     Paid
08/10/2025  Monthly premium collected - direct debit                  14.08     Paid
08/11/2025  Monthly premium collected - direct debit                  14.08     Paid
08/12/2025  Monthly premium collected - direct debit                  14.08     Paid
08/01/2026  Monthly premium collected - direct debit                  14.08     Paid
08/02/2026  Monthly premium collected - direct debit                  14.08     Paid
08/03/2026  Monthly premium collected - direct debit                  14.08     Paid
08/04/2026  Monthly premium collected - direct debit                  14.08     Paid
08/05/2026  Monthly premium collected - direct debit                  14.08     Paid

Posted items only; pending items are not shown. Collections by direct debit.
```

Gold: `{"code": ["FCA-GAD-01"]}`

## b-code-r3train-0727 (complaint_us, layout email, noise quoted_thread, tone)

```text
=== Document 1 of 5: Email, 02/14/2026, Complaints mailbox ===
From: Ines Fixtureson <ines5@example.org>
To: complaints@demoridge.example.com
Date: 02/14/2026
Subject: Complaint

I am writing about my checking account. (account ending 7978) I saw that something was wrong on January 12, 2026, when I checked my credit report.

They listed a negative balance I never had. The bank reported me for an account I closed in good standing.

On the phone they said it was being looked into. The bank charges me for an identity service I didn't want. Please reply in writing.

Everything I have said can be checked against your own records. I would appreciate a proper answer this time rather than a standard letter. Please reopen my account straight away.

Kind regards,
Ines Fixtureson
(651) 555-0168

=== Document 2 of 5: Case note (internal), February 23, 2026, Case management system ===
Case note added 02/23/2026 by Jun Notreal (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-794342.
Vulnerability check completed; no support needs recorded.
Next update to the customer due in five business days.
Checked the account history; awaiting team leader review.
Requested statements for the last three months.

=== Document 3 of 5: Email, February 27, 2026, Complaints mailbox ===
From: Ines Fixtureson <ines5@example.org>
To: complaints@demoridge.example.com
Date: 02/27/2026
Subject: Re: Your complaint

I am writing again about my complaint of February 14, 2026. I have kept copies of everything, including screenshots. I work long shifts and I do not have time to keep calling your helpline.

Best,
Ines Fixtureson

=== Document 4 of 5: Email, March 3, 2026, Complaints mailbox ===
From: Ines Fixtureson <ines5@example.org>
To: complaints@demoridge.example.com
Date: 03/03/2026
Subject: Still not resolved

I have had no proper answer since 02/27/2026, so I am writing again. If you need to call me, the best time is after six in the evening. Please read this properly before replying.

Regards,
Ines Fixtureson

On February 27, 2026, Ines Fixtureson wrote:
> From: Ines Fixtureson <ines5@example.org>
> To: complaints@demoridge.example.com
> Date: 02/27/2026
> Subject: Re: Your complaint
>
> I am writing again about my complaint of February 14, 2026. I have kept copies of everything, including screenshots. I work long shifts and I do not have time to keep calling your helpline.
>
> Best,
> Ines Fixtureson

=== Document 5 of 5: Activity extract (internal), 03/04/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 11/13/2025 to 01/07/2026    Currency: USD
Printed: 03/04/2026 by complaints investigation

Date        Description                                              Amount     Balance
11/15/2025  Card purchase Summit Hardware Demo Falls MN              -52.14    3,904.47
11/16/2025  Card purchase Summit Hardware Demo Falls MN              -95.38    3,809.09
11/16/2025  Salary - Westbrook Logistics payroll                   2,623.87    6,432.96
11/18/2025  Card purchase Ridgeway Fuel Demo Falls MN                -28.12    6,404.84
11/19/2025  Card purchase Ridgeway Fuel Demo Falls MN                -27.26    6,377.58
11/19/2025  Card purchase Harbor Fresh Market Demo Falls MN         -105.98    6,271.60
11/25/2025  Card purchase Summit Hardware Demo Falls MN              -59.79    6,211.81
12/02/2025  Card purchase Elm Avenue Bakery Demo Falls MN             -7.02    6,204.79
12/11/2025  Card purchase Summit Hardware Demo Falls MN              -93.73    6,111.06
12/14/2025  Card purchase Lakeview Grocery Demo Falls MN             -63.34    6,047.72
12/14/2025  Salary - Westbrook Logistics payroll                   1,536.91    7,584.63
12/17/2025  Card purchase Harbor Fresh Market Demo Falls MN          -59.05    7,525.58
12/20/2025  Card purchase Summit Hardware Demo Falls MN              -30.93    7,494.65
12/22/2025  Card purchase Corner Pharmacy Demo Falls MN              -34.26    7,460.39
12/22/2025  Card purchase Ridgeway Fuel Demo Falls MN                -27.10    7,433.29
12/23/2025  ACH Rent - Oakridge Apartments                          -976.99    6,456.30
12/26/2025  ACH Bluewater Utilities                                 -134.68    6,321.62
01/03/2026  Card purchase Maple Street Diner Demo Falls MN           -30.40    6,291.22
01/07/2026  Card purchase Harbor Fresh Market Demo Falls MN          -97.00    6,194.22

Posted items only; pending items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["CFPB-CSA-006", "CFPB-CSA-010"]}`

## b-code-r3train-0855 (peril, layout classic-fwd, noise forwarded, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 27 Jan 2026, submissions inbox ===
FYI, broker submission below for clearance.

---------- Forwarded message ----------
From: Cyrus Samplefield <csamplefield@example.com>
Date: 27 Jan 2026

> From: Cyrus Draftwell <cyrus28@example.org>
> To: submissions@example.com
> Date: 27 Jan 2026
> Subject: New business submission - Pseudon Fabrication Inc. - eff 1 Apr 2026
>
> Hi Kemi,
>
> Please find attached our new business submission for Pseudon Fabrication Inc., which operates metal fabrication and powder coating from 18 locations.
>
> Lines requested: Property
> Proposed effective date: 1 Apr 2026
> Requesting a loss limit of $119,900,000.00 per occurrence and $223,500,000.00 in the annual aggregate for flood and earthquake.
> The commercial auto stays with the incumbent and is not part of this submission.
>
> Exposures:
> - Property: building, contents and business income values per the attached schedule.
>
> Risk details:
> - Several locations are leased; the leases make the insured responsible for insuring the building.
> - Hot work permit program and annual infrared electrical scans in place.
>
> Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
> We would like terms three weeks before the effective date if possible.
>
> Thanks,
> Cyrus Draftwell
> Stillwater Specialty Brokers
> (512) 555-0129

=== Document 2 of 5: Schedule of values, 27 Jan 2026, email attachment ===
STATEMENT OF VALUES - Pseudon Fabrication Inc.
Values in USD

Loc # | Street Address                                | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building    | Contents    | Business Income | Total TIV  
------+-----------------------------------------------+-------------------------+---------------------+------------+---------+-------------+-------------+-------------+-----------------+------------
001   | 502 Sample Lane, Synthfield, IL 00016         | Frame                   | Light Manufacturing |            | 1       | 100%        | $14,307,000 | $13,873,000 | 4,138,000       | 32,318,000 
002   | 2803 Trial Parkway, Synthfield, IL 00008      | Frame                   | Machine Shop        | 1982       | 1       | Partial     | $735,000    | 658,000     | $0              | $1,393,000 
003   | 3590 Test Court, Synthfield, IL 00028         | Masonry                 | Light Manufacturing | 1980       | 1       | Yes         | $9,966,000  | 5,607,000   | $3,203,000      | $18,776,000
004   | 1827 Sample Lane, Synthfield, IL 00067        | Fire Resistive          | Light Manufacturing | 1978       | 1       | P           | 10,775,000  | $9,041,000  | $1,632,000      | $21,448,000
005   | 2531 Trial Parkway, Synthfield, IL 00053      | Masonry                 | Light Manufacturing | 1992       | 1       | Unk         | $7,091,000  | 6,379,000   | 2,775,000       | 16,245,000 
006   | 1303 Trial Parkway, Synthfield, IL 00089      | Masonry                 | Light Manufacturing | 1961       | 1       | None        | $11,464,000 | $15,142,000 | $1,850,000      | $28,456,000
007   | 9441 Trial Parkway, Synthfield, IL 00086      | ISO 3 - Non-Combustible | Machine Shop        | 1974       | 1       | 100%        | 4,036,000   | 4,349,000   | $1,538,000      | $9,923,000 
008   | 5303 Trial Parkway, Synthfield, IL 00039      | Frame                   | Machine Shop        | 1936       | 1       | P           | $955,000    | $1,309,000  | 0               | 2,264,000  
009   | 5544 Sample Lane, Synthfield, IL 00048        | Fire Resistive          | Light Manufacturing | 1941       | 1       | Y           | 13,132,000  | 13,946,000  | $0              | 27,078,000 
010   | 9096 Test Court, Synthfield, IL 00005         | Frame                   | Warehouse           | 1955       | 1       | Yes         | 13,003,000  | $10,987,000 | $4,926,000      | 28,916,000 
011   | 4026 Example Street, Synthfield, IL 00093     | ISO 3 - Non-Combustible | Machine Shop        | 1979       | 1       | Partial     | $5,100,000  | $3,915,000  | 1,631,000       | $10,646,000
012   | 1995 Example Street, Synthfield, IL 00074     | Non-Combustible         | Light Manufacturing |            |         | P           | 8,612,000   | $7,088,000  | 3,084,000       | $18,784,000
013   | 7102 Stub Close, Synthfield, IL 00008         | Masonry Non-Combustible | Machine Shop        | 1966       | 1       | 100%        | 4,657,000   | 6,972,000   | $993,000        | $12,622,000
014   | 5716 Stub Close, Synthfield, IL 00042         | Modified Fire Resistive | Machine Shop        | 1978       | 1       | 100%        | $4,182,000  | $3,845,000  | $1,626,000      | $9,653,000 
015   | 4800 Synthetic Road, Synthfield, IL 00023     | ISO 2 - Joisted Masonry | Vacant              | 1937       | 2       | Yes         | 5,101,000   | 0           | $0              | $5,101,000 
016   | 1873 Placeholder Avenue, Synthfield, IL 00084 | ISO 3 - Non-Combustible | Warehouse           | 1964       | 1       | N           | 8,493,000   | $4,033,000  | 2,098,000       | $14,624,000
017   | 2608 Example Street, Synthfield, IL 00007     | Tilt-up Concrete        | Machine Shop        | 2016       | 1       | No          | 2,621,000   | 2,706,000   | $515,000        | $5,842,000 
018   | 4719 Specimen Place, Synthfield, IL 00023     | Masonry Non-Combustible | Machine Shop        | 2021       | 1       | No          | 4,214,000   | $3,301,000  | 1,309,000       | 8,824,000  
      | TOTAL                                         |                         |                     |            |         |             | 128,444,000 | 113,151,000 | 31,318,000      | 272,913,000

=== Document 3 of 5: Commercial Property loss run, 15 Jan 2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Pseudon Fabrication Inc.
Policy: CPP2585957   Terms: 1 Apr 2024 to 1 Apr 2026
Valued as of: 15 Jan 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve    | Incurred  
----------+--------+------------+------------+-----------
2024-2025 | 5      | 152,458.59 | 17,921.73  | 170,380.32
2025-2026 | 6      | 51,635.80  | 119,168.21 | 170,804.01

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                             | Status | Paid       | Reserve    | Incurred  
---------+-----------+--------------+-----------------------------------------+--------+------------+------------+-----------
PR189577 | 2024-2025 | 10 Jun 2024  | Delivery truck backed into building     | CLOSED | $6,607.97  | $0.00      | $6,607.97 
PR229805 | 2024-2025 | 6 Sep 2024   | Roof leak - water damage to inventory   | CLOSED | $52,373.00 | $0.00      | $52,373.00
PR247755 | 2025-2026 | 15 Nov 2025  | Supply line burst above office ceiling  | OPEN   | $21,263.00 | $48,999.00 | $70,262.00
PR324238 | 2025-2026 | 27 Jun 2025  | Burst pipe in ceiling, stock wet        | OPEN   | $0.00      | $43,831.21 | $43,831.21
PR326705 | 2024-2025 | 26 Jan 2025  | Canopy collapse under ice and snow      | CLOSED | $53,459.00 | $0.00      | $53,459.00
PR397977 | 2025-2026 | 23 Oct 2025  | Rooftop HVAC condensate line overflow   | CLOSED | $5,892.80  | $0.00      | $5,892.80 
PR599780 | 2025-2026 | 14 May 2025  | Vandalism - graffiti and broken windows | CLOSED | $3,391.00  | $0.00      | $3,391.00 
PR773918 | 2024-2025 | 7 May 2024   | Hail damage to rooftop condenser fins   | CLOSED | $11,131.63 | $0.00      | $11,131.63
PR832048 | 2025-2026 | 4 Jun 2025   | Hail damage to roof and HVAC units      | OPEN   | $2,353.00  | $26,338.00 | $28,691.00
PR901109 | 2025-2026 | 1 Oct 2025   | Suspected arson at rear loading dock    | CLOSED | $18,736.00 | $0.00      | $18,736.00
PR985319 | 2024-2025 | 22 Aug 2024  | Broken fitting on domestic water line   | REOPEN | $28,886.99 | $17,921.73 | $46,808.72

Claims: 11   Total paid: 204,094.39   Total reserve: 137,089.94

=== Document 4 of 5: Commercial Property loss run, 10 Dec 2025, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Pseudon Fabrication Inc.
Policy: CPP2262604   Terms: 1 Apr 2021 to 1 Apr 2024
Valued as of: 10 Dec 2025

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2021-2022 | 0      | 0.00      | 0.00    | 0.00     
2022-2023 | 1      | 30,760.62 | 0.00    | 30,760.62
2023-2024 | 2      | 28,176.65 | 0.00    | 28,176.65

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                           | Status | Paid      | Reserve | Incurred 
---------+-----------+--------------+---------------------------------------+--------+-----------+---------+----------
PR124390 | 2022-2023 | 10 Oct 2022  | Burst pipe in ceiling, stock wet      | CLOSED | 30,760.62 | 0.00    | 30,760.62
PR233027 | 2023-2024 | 31 Jul 2023  | Water intrusion through roof membrane | CLOSED | 2,961.68  | 0.00    | 2,961.68 
PR524938 | 2023-2024 | 11 Mar 2024  | Delivery truck backed into building   | CLOSED | 25,214.97 | 0.00    | 25,214.97

Claims: 3   Total paid: 58,937.27   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 27 Jan 2026, broker ===
Line                | Carrier                            | Expiring term from | Limit           | Premium    
--------------------+------------------------------------+--------------------+-----------------+------------
Commercial Auto     | Mockingbird Assurance Co.          | 1 Apr 2025         | $1,000,000 CSL  | $113,300.00
Commercial Property | Placeholder Casualty Insurance Co. | 1 Apr 2025         | $272,900,000.00 | $454,200.00
```

Gold: `{"code": ["PRL-CRM-06", "PRL-FIR-04", "PRL-OTH-01", "PRL-WTH-04", "PRL-WTH-06", "PRL-WTR-01", "PRL-WTR-02", "PRL-WTR-03"]}`
