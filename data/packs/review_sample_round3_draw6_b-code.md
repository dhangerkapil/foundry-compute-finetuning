# Review sample, round 3 (generator 1.5.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 6. Verdicts are in data/REVIEW.md.

## b-code-r3train-1189 (lob, layout abbrev, noise none)

```text
=== Document 1 of 4: Broker covering email, 09/02/2026, submissions inbox ===
From: Bea Proxley <bea.proxley@example.net>
To: submissions@example.com
Date: 09/02/2026
Subject: New business submission - Testwood Properties Corp. - eff 10/01/2026

Hi Jun,

Please find attached our new business submission for Testwood Properties Corp., which operates a portfolio of light industrial, retail and office buildings from 8 locations.

Lines requested: Building and Contents
Proposed effective date: 10/01/2026
Requesting a blanket limit of $86,000,000.00 across all locations.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- 2 of the 8 locations are in Georgia; the insured accepts a 5% named storm deductible at those locations.
- All 8 locations have central station fire alarms; burglar alarms at the operating sites.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Bea Proxley
Copperleaf Insurance Services, Inc.
(617) 555-0113

=== Document 2 of 4: Schedule of values, 09/02/2026, email attachment ===
Schedule of Values: Testwood Properties Corp.
Values in USD

Loc | Address                                            | Const                   | Occ                       | Yr   | Stry | Spr     | Bldg       | BPP       | BI/EE      | TIV       
----+----------------------------------------------------+-------------------------+---------------------------+------+------+---------+------------+-----------+------------+-----------
001 | 2371 Test Court, Stubbsville, GA 00063             | Non-Combustible         | Office                    | 1957 | 1    | No      | 3,688,000  | 134,000   | 1,104,000  | 4,926,000 
002 | 2255 Fixture Way, Fixture City, AZ 00098           | Masonry                 | Office                    | 1942 | 4    | Unk     | 5,703,000  | 32,000    | 1,845,000  | 7,580,000 
003 | 6610 Trial Parkway, Fixture City, AZ 00046         | Masonry Non-Combustible | Retail Store              | 1963 | 1    | Y       | 927,000    | 9,000     | 369,000    | 1,305,000 
004 | 3837 Specimen Place, Placeholder Springs, CO 00091 | Masonry Non-Combustible | Office                    | 1975 | 6    | 100%    | 25,269,000 | 619,000   | 8,358,000  | 34,246,000
005 | 9782 Dummy Terrace, Exampleport, WA 00038          | Joisted Masonry         | Warehouse                 | 1967 | 1    | Partial | 16,831,000 | 327,000   | 4,716,000  | 21,874,000
006 | 3466 Fixture Way, Exampleport, WA 00034            | Fire Resistive          | Office                    | 2006 | 2    | Partial | 3,534,000  | 165,000   | 675,000    | 4,374,000 
007 | 7160 Demo Drive, Placeholder Springs, CO 00050     | Modified Fire Resistive | Mixed Use - Retail/Office | 1935 | 2    | N       | 7,823,000  | 200,000   | 1,110,000  | 9,133,000 
008 | 549 Trial Parkway, Stubbsville, GA 00086           | Metal Building          | Office                    | 1997 | 1    | Full    | 1,851,000  | 92,000    | 653,000    | 2,596,000 
    | TOTAL                                              |                         |                           |      |      |         | 65,626,000 | 1,578,000 | 18,830,000 | 86,034,000

Business income is 12 months BI/EE.

=== Document 3 of 4: Commercial Property loss run, 08/03/2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Testwood Properties Corp.
Policy: CP7656946   Terms: 10/01/2023 to 10/01/2026
Valued as of: 08/03/2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2023-2024 | 0      | 0.00      | 0.00    | 0.00     
2024-2025 | 1      | 14,455.00 | 0.00    | 14,455.00
2025-2026 | 0      | 0.00      | 0.00    | 0.00     

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                         | Status | Paid    | Reserve | Incurred
----------+-----------+--------------+-------------------------------------+--------+---------+---------+---------
PR-578191 | 2024-2025 | 02/22/2025   | Toilet supply line failed overnight | CLOSED | $14,455 | $0      | $14,455 

Claims: 1   Total paid: 14,455.00   Total reserve: 0.00

=== Document 4 of 4: Prior coverage summary, 09/02/2026, broker ===
Line                | Carrier                            | Expiring term from | Limit          | Premium   
--------------------+------------------------------------+--------------------+----------------+-----------
Commercial Property | Placeholder Casualty Insurance Co. | 10/01/2025         | $86,000,000.00 | $88,300.00
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-0389 (complaint_us, layout social_media, noise name_variant)

```text
=== Document 1 of 4: Social media message, April 9, 2026, Social media team ===
Direct message to @SampletonHelp from @averymoc45, sent 04/09/2026
I am writing about my home loan. My loan account number ends 1388. I first noticed the problem on 03/25/2026 when I checked my credit report. A hard pull for a refinance I didn't request. The answer I got was that I should wait for my next statement. Because of this I had to spend most of a day on the phone. The closing papers had the wrong rate. My closing got delayed at the last minute. The main reason for my complaint is that a hard pull for a refinance I didn't request. I would like compensation for the stress this has caused.
- Avery Mockford

=== Document 2 of 4: Call note, 04/15/2026, Call center system ===
CALL NOTE | inbound | agent: Cleo Fictor | caller: AVERY MOCKFORD | 04/15/2026 16:30
- Customer called in.
- Identity verified.
- Complaint logged under reference CMP-2026-392604.
- Customer was upset during the call; offered a call back at a better time.
- Explained the complaints process and what happens next.
- Customer asked how long the review will take; explained we will write with an update.
- Customer asked for written confirmation of the complaint.

=== Document 3 of 4: Email, 04/16/2026, Complaints mailbox ===
From: Avery Mockford <avery.mockford@example.net>
To: complaints@sampleton.example.com
Date: April 16, 2026
Subject: Complaint - still waiting

I have had no proper answer since 04/09/2026, so I am writing again.

Thanks,
Avery Mockford
(509) 555-0134

=== Document 4 of 4: Activity extract (internal), 04/16/2026, Loan servicing system ===
LOAN PAYMENT HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 05/01/2025 to 03/27/2026    Currency: USD
Printed: 04/16/2026 by complaints investigation

Date        Description                                              Amount     Balance
05/22/2025  Interest charged                                          75.77    8,759.75
05/22/2025  Scheduled repayment received - direct debit             -305.84    8,453.91
06/22/2025  Interest charged                                          73.76    8,527.67
06/22/2025  Scheduled repayment received - direct debit             -305.84    8,221.83
07/22/2025  Interest charged                                          71.73    8,293.56
07/22/2025  Scheduled repayment received - direct debit             -305.84    7,987.72
08/22/2025  Interest charged                                          69.69    8,057.41
08/22/2025  Scheduled repayment received - direct debit             -305.84    7,751.57
09/22/2025  Interest charged                                          67.63    7,819.20
09/22/2025  Scheduled repayment received - direct debit             -305.84    7,513.36
10/22/2025  Interest charged                                          65.55    7,578.91
10/22/2025  Scheduled repayment received - direct debit             -305.84    7,273.07
11/22/2025  Interest charged                                          63.46    7,336.53
11/22/2025  Scheduled repayment received - direct debit             -305.84    7,030.69
12/22/2025  Interest charged                                          61.34    7,092.03
12/22/2025  Scheduled repayment received - direct debit             -305.84    6,786.19
01/22/2026  Interest charged                                          59.21    6,845.40
01/22/2026  Scheduled repayment received - direct debit             -305.84    6,539.56
02/22/2026  Interest charged                                          57.06    6,596.62
02/22/2026  Scheduled repayment received - direct debit             -305.84    6,290.78
03/22/2026  Interest charged                                          54.89    6,345.67
03/22/2026  Scheduled repayment received - direct debit             -305.84    6,039.83

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["CFPB-MTG-007", "CFPB-MTG-004"]}`

## b-code-r3train-1419 (complaint_us, layout email, noise none)

```text
=== Document 1 of 4: Email, 10/02/2026, Complaints mailbox ===
From: Vik Notreal <vik60@example.com>
To: complaints@sampleton.example.com
Date: October 2, 2026
Subject: Formal complaint

This is about my home loan with Sampleton National Bank. They started foreclosure while I was applying for help. They lost my hardship paperwork again.

Your adviser said it would be sorted within five business days. It meant I had to cancel a planned trip. The escrow shortage doesn't make sense.

When I called again, someone else said there was nothing they could do. I also have a credit report with you, and there is a problem with that as well.

On top of that, the monitoring service missed a new account. I would rather deal with this by email if possible. I have kept copies of everything, including screenshots.

I want my account reopened.

Thanks,
Vik Notreal
(614) 555-0173

=== Document 2 of 4: Letter (scanned), October 7, 2026, Post room ===
Vik Notreal
2393 Sample Lane
Sampleton, OH 00087

October 3, 2026

Complaints Department
Sampleton National Bank

Dear Sir or Madam,

I have had no proper answer since October 2, 2026, so I am writing again.

Regards,
Vik Notreal

=== Document 3 of 4: Email, October 7, 2026, Complaints mailbox ===
From: Vik Notreal <vik60@example.com>
To: complaints@sampleton.example.com
Date: October 7, 2026
Subject: Still not resolved

I am writing again about my complaint of October 2, 2026. I have never missed a repayment on this loan. I am away for a few days next week but will check my email.

Best,
Vik Notreal

=== Document 4 of 4: Activity extract (internal), 10/09/2026, Loan servicing system ===
LOAN PAYMENT HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 10/09/2025 to 09/04/2026    Currency: USD
Printed: 10/09/2026 by complaints investigation

Date        Description                                              Amount     Balance
10/28/2025  Interest charged                                         126.76   13,522.57
10/28/2025  Scheduled repayment received - direct debit             -358.93   13,163.64
11/28/2025  Interest charged                                         124.56   13,288.20
11/28/2025  Scheduled repayment received - direct debit             -358.93   12,929.27
12/28/2025  Interest charged                                         122.35   13,051.62
12/28/2025  Scheduled repayment received - direct debit             -358.93   12,692.69
01/28/2026  Interest charged                                         120.11   12,812.80
01/28/2026  Scheduled repayment received - direct debit             -358.93   12,453.87
02/28/2026  Interest charged                                         117.85   12,571.72
02/28/2026  Scheduled repayment received - direct debit             -358.93   12,212.79
03/28/2026  Interest charged                                         115.57   12,328.36
03/28/2026  Scheduled repayment received - direct debit             -358.93   11,969.43
04/28/2026  Interest charged                                         113.26   12,082.69
04/28/2026  Scheduled repayment received - direct debit             -358.93   11,723.76
05/28/2026  Interest charged                                         110.94   11,834.70
05/28/2026  Scheduled repayment received - direct debit             -358.93   11,475.77
06/28/2026  Interest charged                                         108.59   11,584.36
06/28/2026  Scheduled repayment received - direct debit             -358.93   11,225.43
07/28/2026  Interest charged                                         106.22   11,331.65
07/28/2026  Scheduled repayment received - direct debit             -358.93   10,972.72
08/28/2026  Interest charged                                         103.83   11,076.55
08/28/2026  Scheduled repayment received - direct debit             -358.93   10,717.62

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["CFPB-MTG-002", "CFPB-MTG-001", "CFPB-CR-006"]}`

## b-code-r3train-0428 (peril, layout abbrev, noise subtotal_rows, thousands)

```text
=== Document 1 of 5: Broker covering email, 2026-01-24, submissions inbox ===
From: Ines Draftwell <ines.draftwell@example.com>
To: submissions@example.com
Date: 2026-01-24
Subject: New business submission - Trialby Hardware Holdings LLC - eff 2026-03-01

Hi Avery,

Please find attached our new business submission for Trialby Hardware Holdings LLC, which operates a chain of hardware and building supply stores from 16 locations, including a central warehouse.

Lines requested: Commercial Property
Proposed effective date: 2026-03-01
Requesting a blanket limit of $140,000,000.00 across all locations.
The commercial auto stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Loc 4 is leased; the lease makes the insured responsible for insuring the building.
- The insured will host a loss control survey before binding.
- Maintenance is done by in-house staff at the larger sites and by local contractors elsewhere.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
All loss runs attached are currently valued.

Thanks,
Ines Draftwell
Lanternhill Insurance Brokers LLC
(808) 555-0140

=== Document 2 of 5: Schedule of values, 2026-01-24, email attachment ===
Trialby Hardware Holdings LLC - SOV for new business submission
Values in USD 000s (thousands)

Loc | Address                                       | Const                   | Occ          | Yr   | Stry | Spr     | Bldg   | BPP    | BI/EE  | TIV    
----+-----------------------------------------------+-------------------------+--------------+------+------+---------+--------+--------+--------+--------
1   | 6238 Trial Parkway, Stubbsville, GA 00029     | Modified Fire Resistive | Retail Store | 2009 | 1    | Y       | 6,265  | 6,377  | 2,227  | 14,869 
2   | 4259 Specimen Place, Stubbsville, GA 00095    | Masonry                 | Retail Store | 1976 | 1    | Yes     | 3,417  | 2,248  | 815    | 6,480  
3   | 3279 Trial Parkway, Stubbsville, GA 00001     | Non-Combustible         | Retail Store | 1972 | 1    | 100%    | 2,096  | 1,744  | 544    | 4,384  
5   | 2879 Trial Parkway, Stubbsville, GA 00024     | Frame                   | Retail Store | 1959 | 1    | Unk     | 2,007  | 2,115  | 610    | 4,732  
7   | 570 Trial Parkway, Stubbsville, GA 00078      | Fire Resistive          | Retail Store | 1934 | 1    | Unk     | 8,710  | 9,513  | 1,616  | 19,839 
10  | 6561 Specimen Place, Stubbsville, GA 00075    | ISO 2 - Joisted Masonry | Retail Store | 1976 | 1    | 100%    | 4,863  | 2,684  | 1,251  | 8,798  
14  | 4813 Dummy Terrace, Stubbsville, GA 00069     | ISO 6 - Fire Resistive  | Retail Store | 1975 | 1    | P       | 5,857  | 2,376  | 811    | 9,044  
16  | 1548 Demo Drive, Stubbsville, GA 00014        | Tilt-up Concrete        | Retail Store | 1974 | 1    | Y       | 1,333  | 1,382  | 505    | 3,220  
    | Subtotal GA (8 locations)                     |                         |              |      |      |         | 34,548 | 28,439 | 8,379  | 71,366 
4   | 9833 Demo Drive, Notrealton, NC 00083         | Joisted Masonry         | Retail Store | 1990 | 1    |         | 1,094  | 576    | 294    | 1,964  
6   | 6228 Sample Lane, Notrealton, NC 00039        | Non-Combustible         | Retail Store | 2010 | 1    | Yes     | 6,966  | 4,337  | 2,446  | 13,749 
8   | 5725 Test Court, Notrealton, NC 00063         | Joisted Masonry         | Retail Store | 2013 | 1    | Yes     | 6,228  | 6,048  | 1,305  | 13,581 
9   | 6443 Fixture Way, Notrealton, NC 00010        | Masonry Non-Combustible | Retail Store | 2004 | 1    | No      | 1,420  | 878    | 361    | 2,659  
11  | 8326 Test Court, Notrealton, NC 00086         | Non-Combustible         | Retail Store | 1969 | 1    | P       | 1,944  | 1,646  | 459    | 4,049  
12  | 5306 Placeholder Avenue, Notrealton, NC 00066 | Modified Fire Resistive | Warehouse    | 1941 | 1    | P       | 4,061  | 5,651  | 0      | 9,712  
13  | 3877 Placeholder Avenue, Notrealton, NC 00073 | Joisted Masonry         | Retail Store | 1981 | 1    | No      | 7,266  | 5,496  | 1,191  | 13,953 
15  | 8904 Fixture Way, Notrealton, NC 00048        | Masonry Non-Combustible | Retail Store | 1960 | 2    | Partial | 3,812  | 4,178  | 1,013  | 9,003  
    | Subtotal NC (8 locations)                     |                         |              |      |      |         | 32,791 | 28,810 | 7,069  | 68,670 
    | TOTAL                                         |                         |              |      |      |         | 67,339 | 57,249 | 15,448 | 140,036

=== Document 3 of 5: Commercial Property loss run, 2026-01-01, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Trialby Hardware Holdings LLC
Policy: CPP4010133   Terms: 2024-03-01 to 2026-03-01
Valued as of: 2026-01-01

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2024-2025 | 4      | 104,703.69 | 1,574.00  | 106,277.69
2025-2026 | 3      | 91,846.00  | 12,926.78 | 104,772.78

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                           | Status | Paid       | Reserve   | Incurred  
---------+-----------+--------------+---------------------------------------+--------+------------+-----------+-----------
PR247387 | 2025-2026 | 2025-06-11   | Roof leak - water damage to inventory | CLOSED | $37,407.00 | $0.00     | $37,407.00
PR334223 | 2025-2026 | 2025-03-31   | Severe hail, roof cover replaced      | REOPEN | $54,439.00 | $6,282.00 | $60,721.00
PR466666 | 2024-2025 | 2025-01-13   | Canopy collapse under ice and snow    | CLOSED | $82,503.00 | $0.00     | $82,503.00
PR521541 | 2024-2025 | 2024-09-01   | Pipe burst in restroom                | CLOSED | $7,153.06  | $0.00     | $7,153.06 
PR602636 | 2024-2025 | 2025-01-09   | Utility outage - closed two days      | OPEN   | $713.00    | $1,574.00 | $2,287.00 
PR713632 | 2024-2025 | 2024-10-06   | Air handler fan motor failure         | CLOSED | $14,334.63 | $0.00     | $14,334.63
PR802237 | 2025-2026 | 2025-12-02   | Rooftop HVAC condensate line overflow | OPEN   | $0.00      | $6,644.78 | $6,644.78 

Claims: 7   Total paid: 196,549.69   Total reserve: 14,500.78

=== Document 4 of 5: Commercial Property loss run, 2026-01-01, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Trialby Hardware Holdings LLC
Policy: CP6082452   Terms: 2022-03-01 to 2024-03-01
Valued as of: 2026-01-01

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2022-2023 | 2      | 103,630.00 | 0.00    | 103,630.00
2023-2024 | 3      | 195,489.58 | 0.00    | 195,489.58

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                                | Status | Paid      | Reserve | Incurred 
---------+-----------+--------------+--------------------------------------------+--------+-----------+---------+----------
PR132558 | 2023-2024 | 2023-03-07   | Air handler fan motor failure              | CLOSED | 83,035.16 | 0.00    | 83,035.16
PR344195 | 2022-2023 | 2022-03-13   | Hailstorm - skylights broken               | CLOSED | 83,741.00 | 0.00    | 83,741.00
PR787821 | 2023-2024 | 2023-08-27   | Vehicle struck storefront                  | CLOSED | 26,634.79 | 0.00    | 26,634.79
PR862840 | 2023-2024 | 2023-12-07   | Pipe froze in exterior wall, burst on thaw | CLOSED | 85,819.63 | 0.00    | 85,819.63
PR880641 | 2022-2023 | 2022-05-12   | Hail broke skylights and dented RTUs       | CLOSED | 19,889.00 | 0.00    | 19,889.00

Claims: 5   Total paid: 299,119.58   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 2026-01-24, broker ===
Line                | Carrier                            | Expiring term from | Limit           | Premium    
--------------------+------------------------------------+--------------------+-----------------+------------
Commercial Auto     | Example Mutual Insurance Co.       | 2025-03-01         | $1,000,000 CSL  | $50,800.00 
Commercial Property | Placeholder Casualty Insurance Co. | 2025-03-01         | $140,000,000.00 | $198,300.00
```

Gold: `{"code": ["PRL-BIT-03", "PRL-EQB-01", "PRL-OTH-01", "PRL-WTH-04", "PRL-WTH-06", "PRL-WTH-08", "PRL-WTR-01", "PRL-WTR-02", "PRL-WTR-03"]}`

## b-code-r3train-1110 (peril, layout abbrev, noise revaluation)

```text
=== Document 1 of 5: Broker covering email, October 8, 2026, submissions inbox ===
From: Otto Fixtureson <otto.fixtureson@example.org>
To: submissions@example.com
Date: October 8, 2026
Subject: New business submission - Samplefield Plastics Co. - eff December 1, 2026

Hi Otto,

Please find attached our new business submission for Samplefield Plastics Co., which operates injection-molded plastic components from 6 locations, including the head office.

Lines requested: Commercial Property (special form)
Proposed effective date: December 1, 2026
Requesting a loss limit of $35,200,000.00 per occurrence and $46,500,000.00 in the annual aggregate for flood.
The commercial auto and general liability stay with the incumbent and are not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- A facilities manager covers all 6 sites; preventive maintenance is logged in a work-order system.
- Fire and intrusion alarms are monitored by a UL-listed central station.
- Welding and cutting are done under a written hot work permit with a fire watch.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Let me know if you need anything else.

Thanks,
Otto Fixtureson
Lanternhill Insurance Brokers LLC
(312) 555-0130

=== Document 2 of 5: Schedule of values, October 8, 2026, email attachment ===
STATEMENT OF VALUES - Samplefield Plastics Co.
Values in USD

Loc | Address                                            | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg       | BPP        | BI/EE     | TIV       
----+----------------------------------------------------+-------------------------+---------------------+------+------+---------+------------+------------+-----------+-----------
001 | 6873 Sample Lane, Fixture City, AZ 00065           | ISO 3 - Non-Combustible | Light Manufacturing | 1988 | 1    | Full    | 6,673,000  | 9,870,000  | 2,362,000 | 18,905,000
002 | 9222 Specimen Place, Placeholder Springs, CO 00077 | Tilt-up Concrete        | Light Manufacturing | 1976 | 1    | Partial | 5,231,000  | 7,052,000  | 671,000   | 12,954,000
003 | 7303 Test Court, Fixture City, AZ 00030            | Joisted Masonry         | Light Manufacturing | 1980 | 1    | N       | 13,496,000 | 12,762,000 | 2,373,000 | 28,631,000
004 | 1963 Stub Close, Placeholder Springs, CO 00054     | ISO 6 - Fire Resistive  | Light Manufacturing | 1948 | 1    | Full    | 8,229,000  | 10,672,000 | 1,096,000 | 19,997,000
005 | 4810 Dummy Terrace, Fixture City, AZ 00027         | Metal Building          | Light Manufacturing | 1966 | 2    | Full    | 7,772,000  | 7,955,000  | 2,546,000 | 18,273,000
006 | 7213 Specimen Place, Fixture City, AZ 00013        | Masonry                 | Office              | 2012 | 1    | N       | 718,000    | 100,000    | 42,000    | 860,000   
    | TOTAL                                              |                         |                     |      |      |         | 42,119,000 | 48,411,000 | 9,090,000 | 99,620,000

Values per insured; not appraised.

=== Document 3 of 5: Commercial Property loss run, August 24, 2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Samplefield Plastics Co.
Policy: CPP9750143   Terms: December 1, 2021 to December 1, 2026
Valued as of: August 24, 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2021-2022 | 1      | 2,635.58   | 0.00    | 2,635.58  
2022-2023 | 0      | 0.00       | 0.00    | 0.00      
2023-2024 | 3      | 137,242.58 | 0.00    | 137,242.58
2024-2025 | 0      | 0.00       | 0.00    | 0.00      
2025-2026 | 1      | 68,261.00  | 0.00    | 68,261.00 

CLAIM DETAIL
Claim No | Term      | Date of Loss      | Description                               | Status | Paid        | Reserve | Incurred   
---------+-----------+-------------------+-------------------------------------------+--------+-------------+---------+------------
PR104917 | 2023-2024 | February 12, 2024 | Water heater tank failure                 | Closed | $5,714.00   | $0.00   | $5,714.00  
PR478845 | 2023-2024 | April 8, 2024     | Break-in through rear door, stock stolen  | Closed | $2,073.58   | $0.00   | $2,073.58  
PR711327 | 2023-2024 | August 26, 2024   | Fire - electrical panel                   | Closed | $129,455.00 | $0.00   | $129,455.00
PR747012 | 2021-2022 | December 15, 2021 | Roof drain blocked, water through ceiling | Closed | $2,635.58   | $0.00   | $2,635.58  
PR918841 | 2025-2026 | March 13, 2026    | Water damage - burst supply pipe          | Closed | $68,261.00  | $0.00   | $68,261.00 

Claims: 5   Total paid: 208,139.16   Total reserve: 0.00

=== Document 4 of 5: Prior coverage summary, October 8, 2026, broker ===
Line                | Carrier                        | Expiring term from | Limit                   | Premium    
--------------------+--------------------------------+--------------------+-------------------------+------------
Commercial Auto     | Mockingbird Assurance Co.      | December 1, 2025   | $1,000,000 CSL          | $40,900.00 
Commercial Property | Testbridge Specialty Insurance | December 1, 2025   | $99,600,000.00          | $71,500.00 
General Liability   | Mockingbird Assurance Co.      | December 1, 2025   | $1,000,000 / $2,000,000 | $291,600.00

=== Document 5 of 5: Commercial Property loss run (updated valuation), September 19, 2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Samplefield Plastics Co.
Policy: CPP9750143   Terms: December 1, 2021 to December 1, 2026
Valued as of: September 19, 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------------+----------+-----------
2021-2022 | 1      | 2,635.58   | 4,123.00 | 6,758.58  
2022-2023 | 0      | 0.00       | 0.00     | 0.00      
2023-2024 | 3      | 137,242.58 | 0.00     | 137,242.58
2024-2025 | 0      | 0.00       | 0.00     | 0.00      
2025-2026 | 1      | 68,261.00  | 0.00     | 68,261.00 

CLAIM DETAIL
Claim No | Term      | Date of Loss      | Description                               | Status   | Paid        | Reserve   | Incurred   
---------+-----------+-------------------+-------------------------------------------+----------+-------------+-----------+------------
PR104917 | 2023-2024 | February 12, 2024 | Water heater tank failure                 | Closed   | $5,714.00   | $0.00     | $5,714.00  
PR478845 | 2023-2024 | April 8, 2024     | Break-in through rear door, stock stolen  | Closed   | $2,073.58   | $0.00     | $2,073.58  
PR711327 | 2023-2024 | August 26, 2024   | Fire - electrical panel                   | Closed   | $129,455.00 | $0.00     | $129,455.00
PR747012 | 2021-2022 | December 15, 2021 | Roof drain blocked, water through ceiling | Reopened | $2,635.58   | $4,123.00 | $6,758.58  
PR918841 | 2025-2026 | March 13, 2026    | Water damage - burst supply pipe          | Closed   | $68,261.00  | $0.00     | $68,261.00 

Claims: 5   Total paid: 208,139.16   Total reserve: 4,123.00
```

Gold: `{"code": ["PRL-CRM-01", "PRL-FIR-02", "PRL-WTR-01", "PRL-WTR-02", "PRL-WTR-03"]}`

## b-code-r3train-2231 (peril, layout abbrev, noise ocr, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 9 Aug 2026, submissions inbox ===
From: Hana Fixtureson <hana81@example.net>
To: submissions@example.com
Date: 9 Aug 2026
Subject: New business submission - Quillfeather Properties Holdings LLC - eff 1 Oct 2026

Hi Tova,

Please find attached our new business submission for Quillfeather Properties Holdings LLC, which operates a portfolio of light industrial, retail and office buildings from 14 locations.

Lines requested: CGL
Proposed effective date: 1 Oct 2026
Requesting limits of $1,000,000.00 per occurrence / $2,000,000.00 general aggregate.
The property is insured separately; the schedule of values is attached for the premises.

Exposures:
- General liability: annual rental income $17,740,000.00; 14 premises.

Risk details:
- Certificates of insurance are collected from all subcontractors and vendors.
- Contracts include hold-harmless wording in the insured's favor.
- Floors are inspected and logged every two hours during opening hours.

Attachments: Schedule of values; General Liability loss runs (current and prior carrier); Prior coverage summary.
Loss runs are valued within the last 90 days; let me know if you need anything else.

Thanks,
Hana Fixtureson
Ridgeway Risk Partners
(808) 555-0166

=== Document 2 of 5: Schedule of values, 9 Aug 2026, email attachment ===
STATEMENT OF VALUES - Quillfeather Properties Holdings LLC
Values in USD

Loc | Address                                     | Const                   | Occ                       | Yr   | Stry | Spr     | Bldg       | BPP       | BI/EE      | TIV        
----+---------------------------------------------+-------------------------+---------------------------+------+------+---------+------------+-----------+------------+------------
1   | 4163 Demo Drive, Mockburg, PA 00094         | Non-Combustible         | Retail Store              | 1962 | 1    | Yes     | 5,796,000  | 284,000   | 2,133,000  | 8,213,000  
2   | 6575 Sample Lane, Sampleton, OH 00018       | ISO 6 - Fire Resistive  | Office                    | 2015 | 5    | N       | 10,946,000 | 398,000   | 4,102,000  | 15,446,000 
3   | 9043 Trial Parkway, Sampleton, OH 00018     | Masonry Non-Combustible | Office                    | 2012 | 6    | Partial | 28,016,000 | 260,000   | 6,217,000  | 34,493,000 
4   | 2393 Test Court, Sampleton, OH 00020        | Modified Fire Resistive | Warehouse                 | 1967 | 1    | P       | 5,325,000  | 262,000   | 869,000    | 6,456,000  
5   | 9418 Example Street, Mockburg, PA 00079     | Joisted Masonry         | Light Manufacturing       | 1940 | 2    | P       | 8,572,000  | 258,000   | 3,090,000  | 11,920,000 
6   | 8970 Mock Boulevard, Mockburg, PA 00079     | Frame                   | Retail Store              | 2020 | 1    | N       | 1,236,000  | 53,000    | 418,000    | 1,707,000  
7   | 1136 Dummy Terrace, Mockburg, PA 00027      | Fire Resistive          | Mixed Use - Retail/Office | 1940 | 3    | P       | 4,916,000  | 200,000   | 1,568,000  | 6,684,000  
8   | 1978 Stub Close, Mockburg, PA 00063         | Masonry                 | Retail Store              | 1972 | 1    | P       | 4,719,000  | 61,000    | 1,267,000  | 6,047,000  
9   | 2657 Dummy Terrace, Mockburg, PA 00043      | Metal Building          | Office                    |      | 1    | Partial | 2,292,000  | 24,000    | 630,000    | 2,946,000  
10  | 2659 Trial Parkway, Sampleton, OH 00074     | Metal Building          | Light Manufacturing       | 2019 | 2    | Full    | 7,394,000  | 91,000    | 1,954,000  | 9,439,000  
11  | 6015 Fixture Way, Mockburg, PA 00011        | Non-Combustible         | Warehouse                 | 1962 | 1    | None    | 14,267,000 | 671,000   | 4,587,000  | 19,525,000 
12  | 7521 Test Court, Sampleton, OH 00047        | Modified Fire Resistive | Retail Store              | 1942 | 1    | Full    | 1,551,000  | 74,000    | 433,000    | 2,058,000  
13  | 3792 Stub Close, Mockburg, PA 00043         | Masonry Non-Combustible | Retail Store              | 2013 | 1    | Yes     | 1,926,000  | 11,000    | 671,000    | 2,608,000  
14  | 832 Placeholder Avenue, Sampleton, OH 00082 | Modified Fire Resistive | Vacant                    | 1970 | 1    | Y       | 2,850,000  | 0         | 0          | 2,850,000  
    | TOTAL                                       |                         |                           |      |      |         | 99,806,000 | 2,647,000 | 27,939,000 | 130,392,000

Business income is 12 months BI/EE.

=== Document 3 of 5: General Liability loss run, 5 Jul 2026, Sample Indemnity Company ===
Sample |ndemnity Company
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Quillfeather Properties Holdings LLC
Policy: GLP3910735   Terms: 1 Oct 2025 to 1 Oct 2026
Valued as of: 5 Jul 2026

SUMMARY BY TERM
Term      | Claims | Paid  
   | Reserve   | Incu'rred 
----------+--------+-----------+-----------+----------
2O25-2026 | 11     | 23,080.46 | 24,011.28 | 47,091.74

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                         | Status | Paid     | Reserve   | Incurred 
---------+-----------+--------------+-------------------------------------+--------+----------+-----------+----------
GL178696 | 2025-2026 | 9 Jun 2026   | Trip and fall in parking lot        | Open   | 313.00   | 740.00    | 1,053.00 
GL204584 | 2025-2026 | 21 Apr 2026  | Fall on stairs - handrail loose     | Open   | 866.53   | 2,820.55  | 3,687.08 
GL279496 | 2025-2026 | 10 Jan 2026  | Customer slipped on ice at entrance | Open   | 2,614.56 | 4,253.40  | 6,867.96 
GL376224 | 2025-2026 | 11 Feb 2026  | Visitor tripped on floor mat        | Closed | 915.00   | 0.00      | 915.00   
GL410871 | 2025-2026 | 17 May 2026  | Customer fell on wet floor          | Closed | 3,634.35 | 0.00      | 3,634.35 
GL601651 | 2025-2026 | 2 Nov 2025    | Trip and fall in parking lot        | Open   | 0.00     | 10,433.00 | 10,433.00
GL698269 | 2025-2026 | 5 Jan 2026   | Visitor tripped on floor mat        | Open   | 180.00   | 420.00    | 600.00   
GL784070 | 2025-2026 | 18 Oct 2025 
| Fall on stairs - handrail loose     | Open   | 2,037.00 | 1,457.00  | 3,494.00 
GL829089 | 2025-2026 | 14 Jan 2026  | Customer slipped on ice at entrance | Open   | 139.00   | 461.00    | 600.00   
GL850895 |
2025-2026 | 5 Oct 2025   | Trip and fall in parking lot        | Open   | 2,612.79 | 3,426.33  | 6,039.12 
GL914409 | 2025-2026 | 10 Nov 2025  | Customer fell on wet floor          | Closed | 9,768.23 | 0.00      | 9,768.23 

Claims: 11   Total paid: 23,080.46   Total reser.ve: 24,011.28

=== Document 4 of 5: General Liability loss run, 13 May 2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Quillfeather Properties Holdings LLC
Policy: GLP3237532   Terms: 1 Oct 2023 to 1 Oct 2025
Valued as of: 13 May 2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2023-2024 | 1      | 27,997.00 | 0.00    | 27,997.00
2024-2025 | 1      | 18,278.38 | 0.00    | 18,278.38

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                     | Status | Paid       | Reserve | Incurred  
---------+-----------+--------------+---------------------------------+--------+------------+---------+-----------
GL839838 | 2023-2024 | 13 Apr 2024  | Fall on stairs - handrail loose | CLOSED | $27,997.00 | $0.00   | $27,997.00
GL840742 | 2024-2025 | 6 Feb 2025   | Trip and fall in parking lot    | CLOSED | $18,278.38 | $0.00   | $18,278.38

Claims: 2   Total paid: 46,275.38   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 9 Aug 2026, broker ===
Line              | Carrier                  | Expiring term from | Limit                   | Premium   
------------------+--------------------------+--------------------+-------------------------+-----------
General Liability | Sample Indemnity Company | 1 Oct 2025         | $1,000,000 / $2,000,000 | $53,900.00
```

Gold: `{"code": ["PRL-LIA-01"]}`

## b-code-r3train-0847 (complaint_uk, layout web_form, noise name_variant)

```text
=== Document 1 of 5: Web form, 06/09/2026, Complaints web form ===
Online complaint form
Submitted: 06/09/2026 17:00
Name: Ines Draftwell
Email: ines.draftwell@example.com
Product: debit card cash withdrawal
Describe your complaint: I am writing about my debit card cash withdrawal. The card number ends in 1272. I first noticed the problem on 11/08/2026 when I checked my statement. I rang your helpline on 5 Sep 2026. They said it was being looked into. The cash machine fee wasn't shown on screen. Two withdrawal fees for one transaction. If you need to call me, the best time is after six in the evening. I want a full refund.

=== Document 2 of 5: Email (outbound), 12/09/2026, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: ines.draftwell@example.com
Date: 12 Sep 2026
Subject: Your complaint

Dear Ines Draftwell,

Thank you for contacting us on 6 Sep 2026 about your complaint. We have logged your complaint under reference CR/5481357. Please keep this email, as you may need the reference if you contact us again.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

If anything changes in the meantime, please tell us. We have attached a leaflet that explains how we handle complaints.

Yours sincerely,
Otto Placeholt
Customer Relations
Exampleford Bank plc

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 5: Call note, 15/09/2026, Contact centre system ===
CALL NOTE | outbound | agent: Otto Placeholt | caller: I. Draftwell | 15 Sep 2026 13:10
- Outbound call to customer about the open complaint.
- Identity verified.
- Advised that the customer relations team is reviewing the complaint.

=== Document 4 of 5: Case note (internal), 23/09/2026, Case management system ===
Case note added 23 Sep 2026 by Otto Placeholt (complaints handler).
Internal note, not customer facing.
Checked the card account history; awaiting team leader review.
Allocated to the investigations queue.

=== Document 5 of 5: Email, 02/10/2026, Complaints mailbox ===
From: Ines Draftwell <ines.draftwell@example.com>
To: complaints@exampleford.example.com
Date: 02/10/2026
Subject: Re: my complaint

I am following up because this is still not sorted out. My contact details are the same as on your file.

Best,
Ines Draftwell
07700 900497
```

Gold: `{"code": ["FCA-ATM-01"]}`

## b-code-r3train-1987 (complaint_us, layout web_form, noise none)

```text
=== Document 1 of 3: Web form, February 17, 2026, Complaints web form ===
Online complaint form
Submitted: February 17, 2026 22:08
Name: Sami Fakenham-Lowe
Email: sami81@example.com
Product: reloadable prepaid card
Describe your complaint: I am writing about my reloadable prepaid card. (card ending 4432) I rang your helpline on February 8, 2026. They said it would be sorted within five business days. My prepaid card never arrived. When I called again, someone else said there was nothing they could do. They charged an inactivity fee. The main reason for my complaint is that my prepaid card never arrived. My brother is helping me write this. I can send copies of anything you need. I made notes of every conversation I had about this. I expect an apology and compensation for the trouble.

=== Document 2 of 3: Case note (internal), 02/20/2026, Case management system ===
Case note added February 20, 2026 by Arlo Sandboxer (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-518773.
Vulnerability check completed; no support needs recorded.
Next update to the customer due in five business days.

=== Document 3 of 3: Activity extract (internal), 02/20/2026, Card account system ===
CARD ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 12/15/2025 to 02/04/2026    Currency: USD
Printed: 02/20/2026 by complaints investigation

Date        Description                                              Amount     Balance
12/15/2025  Card purchase Elm Avenue Bakery Exampleport WA            22.48      969.66
12/16/2025  Card purchase Brookside Pet Food Exampleport WA           32.84    1,002.50
12/17/2025  Card purchase Harbor Fresh Market Exampleport WA          96.27    1,098.77
12/26/2025  Card purchase Ridgeway Fuel Exampleport WA                35.98    1,134.75
12/27/2025  Card purchase Brookside Pet Food Exampleport WA           58.30    1,193.05
01/04/2026  Card purchase Elm Avenue Bakery Exampleport WA            29.13    1,222.18
01/04/2026  Payment received - thank you                            -855.53      366.65
01/05/2026  Card purchase Elm Avenue Bakery Exampleport WA            27.67      394.32
01/07/2026  Card purchase Harbor Fresh Market Exampleport WA          98.59      492.91
01/07/2026  Card purchase Summit Hardware Exampleport WA             117.47      610.38
01/12/2026  Card purchase Maple Street Diner Exampleport WA           36.37      646.75
01/16/2026  Card purchase Lakeview Grocery Exampleport WA             56.29      703.04
01/19/2026  Card purchase Summit Hardware Exampleport WA             106.13      809.17
01/23/2026  Card purchase Summit Hardware Exampleport WA              92.88      902.05
02/01/2026  Payment received - thank you                            -631.43      270.62
02/03/2026  Card purchase Harbor Fresh Market Exampleport WA          66.47      337.09

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["CFPB-PP-003", "CFPB-PP-004"]}`

## b-code-r3train-0366 (complaint_uk, layout email, noise quoted_thread)

```text
=== Document 1 of 5: Email, 17 Jan 2026, Complaints mailbox ===
From: Kemi Specimen <kemi.specimen@example.org>
To: complaints@demoshire.example.com
Date: 17 Jan 2026
Subject: Problem with my packaged account

This is about my packaged account with Demoshire Building Society. (account ending 6485) I only found out what I was paying for after a year.

I was told I should wait for my next statement. Nobody told me I was paying for extras.

I also have a Classic current account with you, and there is a problem with that as well. I'm still waiting for my new debit card. It's been weeks and my account switch still isn't done. I want an apology and some compensation for my time.

Kind regards,
Kemi Specimen

=== Document 2 of 5: Email, 26/01/2026, Complaints mailbox ===
From: Kemi Specimen <kemi.specimen@example.org>
To: complaints@demoshire.example.com
Date: 26/01/2026
Subject: Complaint - still waiting

I am following up because this is still not sorted out. I have kept copies of everything, including screenshots.

Thanks,
Kemi Specimen
07700 900892

On 17 Jan 2026, Kemi Specimen wrote:
> From: Kemi Specimen <kemi.specimen@example.org>
> To: complaints@demoshire.example.com
> Date: 17 Jan 2026
> Subject: Problem with my packaged account
>
> This is about my packaged account with Demoshire Building Society. (account ending 6485) I only found out what I was paying for after a year.
>
> I was told I should wait for my next statement. Nobody told me I was paying for extras.
>
> I also have a Classic current account with you, and there is a problem with that as well. I'm still waiting for my new debit card. It's been weeks and my account switch still isn't done. I want an apology and some compensation for my time.
>
> Kind regards,
> Kemi Specimen

=== Document 3 of 5: Letter (scanned), 06/02/2026, Post room ===
Kemi Specimen
85 Test Court
Testbury ZZ99 7WT

01/02/2026

Complaints Department
Demoshire Building Society

Dear Sir or Madam,

I have had no proper answer since 26 Jan 2026, so I am writing again. I can send copies of anything you need.

Regards,
Kemi Specimen

=== Document 4 of 5: Holding reply letter (copy), 02/02/2026, Correspondence system ===
Demoshire Building Society
Customer Relations

2 Feb 2026

Dear Kemi Specimen,

Thank you for contacting us on 17/01/2026 about your concerns. We have logged your complaint under reference CR/9511970. If you need us to write to you in a different way, for example in large print, please let us know.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

A member of our customer relations team, Nia Fictor, is now handling your complaint. Please keep this letter, as you may need the reference if you contact us again.

We have enclosed a leaflet that explains how we handle complaints.

Yours sincerely,
Nia Fictor
Customer Relations
Demoshire Building Society

=== Document 5 of 5: Activity extract (internal), 04/02/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 19/10/2025 to 14/12/2025    Currency: GBP
Printed: 04/02/2026 by complaints investigation

Date        Description                                              Amount     Balance
20/10/2025  Card purchase Summit DIY TESTBURY                        -68.71    3,132.40
20/10/2025  Monthly account fee                                      -16.68    3,115.72
22/10/2025  Salary - Westbrook Logistics payroll                   2,610.76    5,726.48
24/10/2025  DD Northline Mobile                                      -20.60    5,705.88
25/10/2025  Card purchase Ridgeway Fuel TESTBURY                     -75.87    5,630.01
25/10/2025  Card purchase Brookside Pet Supplies TESTBURY            -49.14    5,580.87
27/10/2025  Card purchase Corner Pharmacy TESTBURY                   -32.00    5,548.87
27/10/2025  Card purchase Maple Street Cafe TESTBURY                 -20.33    5,528.54
28/10/2025  Card purchase Corner Pharmacy TESTBURY                   -36.32    5,492.22
02/11/2025  Card purchase Maple Street Cafe TESTBURY                 -10.17    5,482.05
03/11/2025  Card purchase Summit DIY TESTBURY                        -71.05    5,411.00
06/11/2025  Card purchase Brookside Pet Supplies TESTBURY            -10.27    5,400.73
09/11/2025  Card purchase Corner Pharmacy TESTBURY                   -27.59    5,373.14
12/11/2025  Card purchase Ridgeway Fuel TESTBURY                     -39.38    5,333.76
12/11/2025  DD Council Tax                                          -200.34    5,133.42
15/11/2025  Card purchase Summit DIY TESTBURY                        -38.30    5,095.12
19/11/2025  Salary - Westbrook Logistics payroll                   2,610.76    7,705.88
19/11/2025  Monthly account fee                                      -15.82    7,690.06
23/11/2025  DD Northline Mobile                                      -20.60    7,669.46
01/12/2025  Card purchase Ridgeway Fuel TESTBURY                     -45.51    7,623.95
01/12/2025  Card purchase Ridgeway Fuel TESTBURY                     -54.81    7,569.14
03/12/2025  Card purchase Elm Road Bakery TESTBURY                    -4.95    7,564.19
08/12/2025  Card purchase Elm Road Bakery TESTBURY                   -12.65    7,551.54
12/12/2025  Card purchase Maple Street Cafe TESTBURY                 -14.20    7,537.34
12/12/2025  DD Council Tax                                          -200.34    7,337.00

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["FCA-PKG-02", "FCA-PKG-01", "FCA-PCA-05"]}`

## b-code-r3train-2031 (complaint_us, layout email, noise name_variant, quoted_thread)

```text
=== Document 1 of 5: Email, 03/31/2026, Complaints mailbox ===
From: Elio Exampleton <elio77@example.com>
To: complaints@demoridge.example.com
Date: 03/31/2026
Subject: Formal complaint

I am writing about my installment loan. (loan account ending 7288) I saw that something was wrong on 03/18/2026, when I checked my credit report. The ad said no credit check but they ran one.

The marketing promised guaranteed approval. I made notes of every conversation I had about this. I expect an apology and compensation for the trouble.

Regards,
Elio Exampleton

=== Document 2 of 5: Case note (internal), 04/07/2026, Case management system ===
Case note added April 7, 2026 by Dana Mockford (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-241616.
Allocated to the investigations queue.
Next update to the customer due in five business days.
Vulnerability check completed; no support needs recorded.
Checked the loan account history; awaiting team leader review.

=== Document 3 of 5: Call note, April 10, 2026, Call center system ===
CALL NOTE | inbound | agent: Dana Mockford | caller: Mr. Exampleton | April 9, 2026 19:09
- Customer called in.
- Identity verified.
- Customer asked how long the review will take; explained we will write with an update.

=== Document 4 of 5: Email, April 11, 2026, Complaints mailbox ===
From: Elio Exampleton <elio77@example.com>
To: complaints@demoridge.example.com
Date: April 11, 2026
Subject: Complaint - still waiting

I am following up because this is still not sorted out. My son is helping me write this.

I am away for a few days next week but will check my email. I would rather deal with this by email if possible.

Regards,
Elio Exampleton

On March 31, 2026, Elio Exampleton wrote:
> From: Elio Exampleton <elio77@example.com>
> To: complaints@demoridge.example.com
> Date: 03/31/2026
> Subject: Formal complaint
>
> I am writing about my installment loan. (loan account ending 7288) I saw that something was wrong on 03/18/2026, when I checked my credit report. The ad said no credit check but they ran one.
>
> The marketing promised guaranteed approval. I made notes of every conversation I had about this. I expect an apology and compensation for the trouble.
>
> Regards,
> Elio Exampleton

=== Document 5 of 5: Activity extract (internal), 04/11/2026, Loan servicing system ===
LOAN PAYMENT HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 04/26/2025 to 03/22/2026    Currency: USD
Printed: 04/11/2026 by complaints investigation

Date        Description                                              Amount     Balance
05/18/2025  Interest charged                                         177.50   11,876.59
05/18/2025  Scheduled repayment received - direct debit             -526.16   11,350.43
06/18/2025  Interest charged                                         172.21   11,522.64
06/18/2025  Scheduled repayment received - direct debit             -526.16   10,996.48
07/18/2025  Interest charged                                         166.84   11,163.32
07/18/2025  Scheduled repayment received - direct debit             -526.16   10,637.16
08/18/2025  Interest charged                                         161.39   10,798.55
08/18/2025  Scheduled repayment received - direct debit             -526.16   10,272.39
09/18/2025  Interest charged                                         155.85   10,428.24
09/18/2025  Scheduled repayment received - direct debit             -526.16    9,902.08
10/18/2025  Interest charged                                         150.23   10,052.31
10/18/2025  Scheduled repayment received - direct debit             -526.16    9,526.15
11/18/2025  Interest charged                                         144.53    9,670.68
11/18/2025  Scheduled repayment received - direct debit             -526.16    9,144.52
12/18/2025  Interest charged                                         138.74    9,283.26
12/18/2025  Scheduled repayment received - direct debit             -526.16    8,757.10
01/18/2026  Interest charged                                         132.86    8,889.96
01/18/2026  Scheduled repayment received - direct debit             -526.16    8,363.80
02/18/2026  Interest charged                                         126.90    8,490.70
02/18/2026  Scheduled repayment received - direct debit             -526.16    7,964.54
03/18/2026  Interest charged                                         120.84    8,085.38
03/18/2026  Scheduled repayment received - direct debit             -526.16    7,559.22

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["CFPB-PL-019"]}`
