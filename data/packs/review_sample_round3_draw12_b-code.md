# Review sample, round 3 (generator 1.7.5)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 12. Verdicts are in data/REVIEW.md.

## b-code-r3train-0006 (complaint_uk, layout email, noise name_variant)

```text
=== Document 1 of 4: Email, 2 Jul 2026, Complaints mailbox ===
From: Dana Samplefield <dana94@example.net>
To: complaints@sampleton.example.com
Date: 02/07/2026
Subject: Formal complaint

I am writing about my packaged account. My account number ends 1489.

The paperwork didn't mention the exclusions. My son is helping me write this. Email is easier for me than phone calls.

Kind regards,
Dana Samplefield

=== Document 2 of 4: Call note, 04/07/2026, Contact centre system ===
CALL NOTE | inbound | agent: Sami Testwood | caller: DANA SAMPLEFIELD | 3 Jul 2026 10:20
- Customer called in.
- Identity verified.
- Talked the customer through the complaints process.

=== Document 3 of 4: Call note, 07/07/2026, Contact centre system ===
CALL NOTE | inbound | agent: Sami Testwood | caller: D. Samplefield | 07/07/2026 15:15
- Customer called again about the open complaint.
- Identity verified.
- Complaint logged under reference CR/2707891.
- Advised that the customer relations team is reviewing the complaint.
- Customer asked how long the review will take; explained we will write with an update.

=== Document 4 of 4: Activity extract (internal), 08/07/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 13/05/2026 to 02/07/2026    Currency: GBP
Printed: 08/07/2026 by complaints investigation

Date        Description                                              Amount     Balance
14/05/2026  DD Bluewater Energy                                      -97.45    2,952.77
14/05/2026  Monthly account fee                                      -22.07    2,930.70
15/05/2026  Card purchase Maple Street Cafe MOCKCHESTER               -5.30    2,925.40
17/05/2026  Card purchase Maple Street Cafe MOCKCHESTER              -17.59    2,907.81
18/05/2026  Salary - Westbrook Logistics payroll                   3,455.61    6,363.42
19/05/2026  Card purchase Maple Street Cafe MOCKCHESTER              -17.08    6,346.34
21/05/2026  Card purchase Corner Pharmacy MOCKCHESTER                -37.87    6,308.47
22/05/2026  DD Northline Mobile                                      -42.49    6,265.98
26/05/2026  Card purchase Harbour Fresh Market MOCKCHESTER           -80.49    6,185.49
28/05/2026  Card purchase Lakeview Grocers MOCKCHESTER               -76.08    6,109.41
28/05/2026  Card purchase Ridgeway Fuel MOCKCHESTER                  -45.01    6,064.40
29/05/2026  Card purchase Lakeview Grocers MOCKCHESTER               -68.24    5,996.16
29/05/2026  Card purchase Corner Pharmacy MOCKCHESTER                -18.53    5,977.63
05/06/2026  Card purchase Lakeview Grocers MOCKCHESTER              -104.78    5,872.85
05/06/2026  Card purchase Summit DIY MOCKCHESTER                     -70.61    5,802.24
07/06/2026  Card purchase Corner Pharmacy MOCKCHESTER                -13.65    5,788.59
08/06/2026  Card purchase Ridgeway Fuel MOCKCHESTER                  -49.49    5,739.10
11/06/2026  Card purchase Ridgeway Fuel MOCKCHESTER                  -41.46    5,697.64
13/06/2026  Monthly account fee                                      -16.41    5,681.23
14/06/2026  Card purchase Brookside Pet Supplies MOCKCHESTER         -39.50    5,641.73
15/06/2026  DD Bluewater Energy                                      -97.45    5,544.28
15/06/2026  Salary - Westbrook Logistics payroll                   3,455.61    8,999.89
22/06/2026  DD Northline Mobile                                      -42.49    8,957.40
24/06/2026  Card purchase Corner Pharmacy MOCKCHESTER                -33.64    8,923.76
26/06/2026  Card purchase Corner Pharmacy MOCKCHESTER                 -6.83    8,916.93
29/06/2026  Card purchase Maple Street Cafe MOCKCHESTER               -7.63    8,909.30
29/06/2026  Card purchase Harbour Fresh Market MOCKCHESTER           -32.18    8,877.12
30/06/2026  Card purchase Lakeview Grocers MOCKCHESTER              -106.30    8,770.82

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["FCA-PKG-02"]}`

## b-code-r3train-1113 (complaint_us, layout email, noise changed_request, ocr)

```text
=== Document 1 of 4: Email, March 27, 2026, Complaints mailbox ===
From: Noor Testwood <noor.testwood@example.net>
To: complaints@demoridge.example.com
Date: March 27, 2026
Subject: Complaint about my account

I am writing about my debt settlement program. I can't reach my debt relief company. They took a big enrollment fee. Please treat this as the main reason for my complaint.

My creditors were never contacted. Your representative said there was nothing they could do. On top of that, I didn't know they'd stop paying my creditors.

I have kept copies of everything, including screenshots. I expect an apology and compensation for the trouble.

Thanks,
Noor Testwood

=== Document 2 of 4: Email (outbound), April 6, 2026, Customer relations ===
From: Customer Relations <customer.relations@demoridge.example.com>
To: noor.testwood@example.net
Date: 04/06/2026
Subject: Your complaint

Dear Noor Testwood,

Thank you for contacting us on March 27, 2026 about your account. We have logged your complaint under reference CMP-2026-943121. We are sorry to hear about the problems you have described.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

Please keep this email, as you may need the reference if you contact us again. A member of our customer relations team, Vik Quillfeather, is now handling your complaint.

We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

Yours sincerely,
Vik Quillfeather
Customer Relations
Demoridge Debt Relief

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 4: Letter (scanned), April 12, 2026, Post room ===
Noor Testwood
7279 Dummy Terrace
Placeholder Spring`s, CO 000O6

04/08/2026

Complaints De`partment
Demoridge Debt Relief

Dear Sir or Madam,

I have had no proper answer since March 27, 2026, so I am writing again. Please reply by email` rather than calling.

I`f you need documents from me, let me know which ones. Having thought about it, I have change'd what I am asking for: rather than asking for an apology and compensa`tion, I now want a full refund.

Sincerely,
Noor Testwood

=== Document 4 of 4: Debt relief program record (internal), 04/09/2026, Program management system ===
DEBT RELIEF PROGRAM RECORD - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Printed: 04/09/2026 by complaints investigation    Currency: USD
Program: debt settlement    Enrolled: 08/12/2025    Status: Active
Scheduled deposit: 451.78 on day 24 of each month

Enrolled debt                          Enrolled balance  Status       Last creditor contact
Bluewater Medical Group                        6,593.77  Not settled  none
Sampleton National Bank credit card            4,582.07  Not settled  none
Exampleford Bank credit card                   6,433.51  Not settled  none
Northline Personal Loans                       5,542.31  Not settled  none
Total enrolled                                23,151.66

Date        Dedicated account activity                       Amount     Balance
09/24/2025  Client deposit - scheduled draft                 451.78      451.78
09/24/2025  Program enrollment fee                        -1,137.82     -686.04
09/24/2025  Dedicated account maintenance fee                 -9.85     -695.89
10/24/2025  Client deposit - scheduled draft                 451.78     -244.11
10/24/2025  Dedicated account maintenance fee                 -9.85     -253.96
11/24/2025  Client deposit - scheduled draft                 451.78      197.82
11/24/2025  Dedicated account maintenance fee                 -9.85      187.97
12/24/2025  Client deposit - scheduled draft                 451.78      639.75
12/24/2025  Dedicated account maintenance fee                 -9.85      629.90
01/26/2026  Client deposit - scheduled draft                 451.78    1,081.68
01/26/2026  Dedicated account maintenance fee                 -9.85    1,071.83
02/24/2026  Client deposit - scheduled draft                 451.78    1,523.61
02/24/2026  Dedicated account maintenance fee                 -9.85    1,513.76
03/24/2026  Client deposit - scheduled draft                 451.78    1,965.54
03/24/2026  Dedicated account maintenance fee                 -9.85    1,955.69

Creditor calls and client contacts are logged separately and are not shown.
```

Gold: `{"code": ["CFPB-DCM-004", "CFPB-DCM-003", "CFPB-DCM-001", "CFPB-DCM-002"]}`

## b-code-r3train-1786 (peril, layout classic-fwd, noise forwarded, ocr, subtotal_rows, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, April 21, 2026, submissions inbox ===
New submission from Lanternhill Insurance Brokers LLC below, please log and clear.

---------- Forwarded message ----------
From: Femi Fakenham-Lowe <femi69@example.org>
Date: April 21, 2026

> From: Arlo Mockridge <amockridge@lanternhill.example.com>
> To: submissions@example.com
> Date: April 21, 2026
> Subject: New business submission - Nullberg Plastics Group, Inc. - eff June 1, 2026
>
> Hi Mara,
>
> Please find attached our new business submission for Nullberg Plastics Group, Inc., which operates injection-molded plastic components from 24 locations, including the head office and a central warehouse.
>
> Lines requested: Commercial Property (special form)
> Proposed effective date: June 1, 2026
> Requesting a blanket limit of $490,000,000.00 across all locations.
> The general liability stays with the incumbent and is not part of this submission.
>
> Exposures:
> - Property: building, contents and business income values per the attached schedule.
>
> Risk details:
> - Loc 12 was acquired in 2025 and is included in the schedule.
> - The insured leases Locs 1, 4, 5, 7, 9, 13, 14, 16, 17, 18, 19 and 22 on triple-net terms and insures the building there.
> - Regrind and resin stock are kept 10 feet from the molding presses.
> - A facilities manager covers all 24 sites; preventive maintenance is logged in a work-order system.
>
> Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
> The commercial property loss run is valued as of December 20, 2025; we have asked the carrier for an update.
>
> Thanks,
> Arlo Mockridge
> Lanternhill Insurance Brokers LLC
> (201) 555-0184

=== Document 2 of 5: Schedule of values, April 21, 2026, email attachment ===
Schedule of Values: Nullberg Plastics Group, Inc.
Values in USD

Loc # | Street Address                                 | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building    | Contents    | Business Income | Total TIV  
------+------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+-------------+-------------+-----------------+------------
7     | 7600 Trial Parkway, Stubbsville, GA 00091      | Masonry Non-Combustible | Light Manufacturing | 1988       | 1       | Y           | $4,515,000  | 4,055,000   | $1,059,000      | $9,629,000 
8     | 2199 Placeholder Avenue, Stubbsville, GA 00015 | Fire Resistive          | Light Manufacturing | 2016       | 1       | P           | $3,578,000  | $4,828,000  | $0              | 8,406,000  
18    | 5257 Stub Close, Stubbsville, GA 00071         | ISO 3 - Non-Combustible | Warehouse           | 1971       | 1       | Y           | 1,624,000   | $1,120,000  | 33,000          | 2,777,000  
22    | 5792 Test Court, Stubbsville, GA 00003         | Tilt-up Concrete        | Light Manufacturing | 1991       | 1       | N           | 10,180,000  | 6,069,000   | 3,309,000       | $19,558,000
24    | 3953 Synthetic Road, Stubbsville, GA 00053     | ISO 2 - Joisted Masonry | Light Manufacturing | 1983       | 1       | P           | $5,752,000  | 5,536,000   | 1,027,000       | 12,315,000 
      | Subtotal GA (5 locations)                      |                         |                     |            |         |             | $25,649,000 | $21,608,000 | 5,428,000       | $52,685,000
1     | 3328 Synthetic Road, Notrealton, NC 00009      | Fire Resistive          | Light Manufacturing | 1979       | 1       | Y           | 3,944,000   | 5,379,000   | $1,319,000      | $10,642,000
2     | 9204 Test Court, Notrealton, NC 00082          | ISO 3 - Non-Combustible | Office              | 2022       | 1       | P           | $3,148,000  | $770,000    | 0               | 3,918,000  
3     | 4470 Mock Boulevard, Notrealton, NC 00099      | Non-Combustible         | Light Manufacturing | 1976       | 2       | Y           | 12,878,000  | 7,796,000   | $2,458,000      | $23,132,000
4     | 4878 Fixture Way, Notrealton, NC 00074         | Non-Combustible         | Light Manufacturing | 1974       | 1       | P           | 9,334,000   | $7,875,000  | $3,492,000      | 20,701,000 
5     | 2624 Mock Boulevard, Notrealton, NC 00059      | ISO 2 - Joisted Masonry | Light Manufacturing | 1977       | 1       | Y           | 8,318,000   | 10,919,000  | $2,087,000      | 21,324,000 
6     | 5729 Demo Drive, Notrealton, NC 00001          | Fire Resistive          | Light Manufacturing | 1974       | 1       | P           | 14,022,000  | 11,449,000  | $4,388,000      | $29,859,000
9     | 7934 Sample Lane, Notrealton, NC 00088         | Tilt-up Concrete        | Light Manufacturing | 1967       | 1       |             | $7,406,000  | 7,262,000   | 1,558,000       | $16,226,000
10    | 1710 Demo Drive, Notrealton, NC 00036          | ISO 2 - Joisted Masonry | Light Manufacturing | 1993       | 1       | Y           | $3,682,000  | 2,219,000   | $1,262,000      | 7,163,000  
11    | 5627 Example Street, Notrealton, NC 00090      | Joisted Masonry         | Light Manufacturing | 1970       | 1       | Y           | $17,881,000 | 18,025,000  | 4,204,000       | 40,110,000 
12    | 4816 Sample Lane, Notrealton, NC 00069         | Metal Building          | Light Manufacturing | 2021       | 1       | Y           | $13,695,000 | $11,328,000 | $3,847,000      | $28,870,000
13    | 1429 Demo Drive, Notrealton, NC 00025          | Fire Resistive          | Light Manufacturing | 2017       | 1       | Y           | 20,291,000  | 22,992,000  | 4,643,000       | $47,926,000
14    | 6378 Specimen Place, Notrealton, NC 00012      | Modified Fire Resistive | Light Manufacturing | 1959       | 1       | N           | 13,480,000  | $15,430,000 | $1,822,000      | 30,732,000 
15    | 37 Demo Drive, Notrealton, NC 00046            | ISO 2 - Joisted Masonry | Light Manufacturing | 1950       | 1       | Y           | 14,373,000  | $7,198,000  | $3,759,000      | 25,330,000 
16    | 1049 Stub Close, Notrealton, NC 00091          | ISO 3 - Non-Combustible | Light Manufacturing | 1974       | 1       | Y           | 10,502,000  | $9,682,000  | $3,764,000      | $23,948,000
17    | 3532 Sample Lane, Notrealton, NC 00003         | Masonry Non-Combustible | Light Manufacturing | 1962       | 1       | P           | 15,791,000  | 10,342,000  | $4,377,000      | $30,510,000
19    | 9549 Dummy Terrace, Notrealton, NC 00072       | Fire Resistive          | Light Manufacturing | 1963       | 1       | Y           | $15,190,000 | 13,077,000  | 2,538,000       | 30,805,000 
20    | 4187 Specimen Place, Notrealton, NC 00097      | Non-Combustible         | Light Manufacturing | 2022       | 1       | N           | $13,202,000 | $9,385,000  | $2,173,000      | 24,760,000 
21    | 3426 Stub Close, Notrealton, NC 00059          | ISO 3 - Non-Combustible | Light Manufacturing | 1955       | 1       | Y           | $6,626,000  | $5,243,000  | $1,013,000      | $12,882,000
23    | 9026 Example Street, Notrealton, NC 00094      | Masonry Non-Combustible | Light Manufacturing | 2017       | 1       | Y           | 3,764,000   | $3,945,000  | 808,000         | 8,517,000  
      | Subtotal NC (19 locations)                     |                         |                     |            |         |             | 207,527,000 | 180,316,000 | $49,512,000     | 437,355,000
      | TOTAL                                          |                         |                     |            |         |             | 233,176,000 | 201,924,000 | $54,940,000     | 490,040,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, March 28, 2026, Mockingbird Assurance Co. ===
[scanned copy]
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Nullberg Plastics Group, Inc.
Policy: CP2639617   Terms: June 1, 2025 to June 1, 2026
Valued as of: March 28, 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve    | Incurred  
----------+-'-------+------------+------------+-----------
2025-2026 | 8      | 298,614.24 | 210,165.26 | 508,779.50

CLAIM DETAIL
Claim No  | Term       | Date of Loss      | Description                                | Status | Paid      | Reserve   | Incurred  
----------+-----------+-------------------+--------------------------------------------+--------+-----------+-----------+-----------
PR-204314 | 2025-20`26 | December 30, 2025 | Utility outage - closed two days           | OPEN   | 3,148.00  | 4,627.00  | 7,775.00  
PR-238506 | 2025-2026 | January 29, 2026  | Utility surge damaged controls and VFDs    | OPEN   | 48,638.36 | 68,716.19 | 117,354.55
PR-300628 | 2025-2026 | December 5, 2025  | Vandalism - windows smashed overnight      | CLOSED | 40,664.07 | 0.00      | 40,664.07 
PR-422638 | 2025-2026 | June 4, 2025      | Suspected arson at rear loading dock       | OPEN   | 20,831.70 | 70,478.38 | 91,310.08 
PR-596787 | 2025-2026 | July 29, 2025     | Smoke damage from fire at neighboring unit | CLOSED | 59,397.87 | 0.00      | 59,397.87 
PR-656524 | 2O25-2026 | June 15, 2025     | Transformer failure at main service        | CLOSED | 29,981.24 | 0.00      | 29,981.24 
PR-804526 | 2025.-2026 | February 22, 2026 | Straight-line winds tore off roof edge     | CLOSED | 95,953.00 | 0.00      | 95,953.00 
PR-899344 | 2025-2026 | November 20, 2025 | Rooftop unit displaced by high winds       | OPEN   | 0.00      | 66,343.69 | 66,343.69 

Claims: 8   Total paid: 298,614.24   Total reserve: 210,165.26

=== Document 4 of 5: Commercial Property loss run, December 20, 2025, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Nullberg Plastics Group, Inc.
Policy: CPP9874285   Terms: June 1, 2022 to June 1, 2025
Valued as of: December 20, 2025

SUMMARY BY TERM
Term      | Claims | Paid     | Reserve | Incurred
----------+--------+----------+---------+---------
2022-2023 | 0      | 0.00     | 0.00    | 0.00    
2023-2024 | 0      | 0.00     | 0.00    | 0.00    
2024-2025 | 2      | 8,065.00 | 0.00    | 8,065.00

CLAIM DETAIL
Claim No | Term      | Date of Loss  | Description                             | Status | Paid   | Reserve | Incurred
---------+-----------+---------------+-----------------------------------------+--------+--------+---------+---------
PR426171 | 2024-2025 | July 20, 2024 | Cooking fire in break room              | Closed | $1,969 | $0      | $1,969  
PR925139 | 2024-2025 | July 3, 2024  | Arson - fire set at rear door overnight | Closed | $6,096 | $0      | $6,096  

Claims: 2   Total paid: 8,065.00   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, April 21, 2026, broker ===
Line                | Carrier                      | Expiring term from | Limit                   | Premium      
--------------------+------------------------------+--------------------+-------------------------+--------------
Commercial Property | Mockingbird Assurance Co.    | June 1, 2025       | $490,000,000.00         | $1,219,500.00
General Liability   | Example Mutual Insurance Co. | June 1, 2025       | $1,000,000 / $2,000,000 | $1,021,900.00
```

Gold: `{"code": ["PRL-BIT-03", "PRL-CRM-06", "PRL-EQB-02", "PRL-EQB-04", "PRL-FIR-01", "PRL-FIR-04", "PRL-FIR-06", "PRL-WTH-01"]}`

## b-code-r3train-0963 (complaint_us, layout social_media, noise tone)

```text
=== Document 1 of 4: Social media message, 04/03/2026, Social media team ===
Direct message to @ExamplefordHelp from @maraspe42, sent 04/03/2026
This is about my auto loan with Exampleford Auto Finance. (loan account ending 9110) I can't afford my car payment after losing hours. My neighbor is helping me write this. I cannot believe a company of your size treats people like this. An apology would be a start, and I think some compensation for my time is fair.
- Mara Specimen

=== Document 2 of 4: Email, April 8, 2026, Complaints mailbox ===
From: Mara Specimen <mara55@example.org>
To: complaints@exampleford.example.com
Date: 04/08/2026
Subject: Still not resolved

I have had no proper answer since April 3, 2026, so I am writing again. If you need to call me, the best time is after six in the evening.

My contact details are the same as on your file. I am fed up with having to explain this again and again.

Best,
Mara Specimen
(612) 555-0122

=== Document 3 of 4: Email (outbound), April 10, 2026, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: mara55@example.org
Date: April 10, 2026
Subject: Your complaint

Dear Ms. Specimen,

Thank you for contacting us on 04/03/2026 about your concerns. We have logged your complaint under reference CMP-2026-248700. A member of our customer relations team, Luca Exampleton, is now handling your complaint. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. We are sorry to hear about the problems you have described.

You can call us on (702) 555-0164 between 8am and 8pm, Monday to Saturday.

Yours sincerely,
Luca Exampleton
Customer Relations
Exampleford Auto Finance

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 4: Activity extract (internal), 04/13/2026, Loan servicing system ===
LOAN PAYMENT HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 05/08/2025 to 04/03/2026    Currency: USD
Printed: 04/13/2026 by complaints investigation

Date        Description                                              Amount     Balance
05/21/2025  Interest charged                                         105.47    8,646.75
05/21/2025  Scheduled payment received - ACH autopay                -232.35    8,414.40
06/21/2025  Interest charged                                         103.91    8,518.31
06/23/2025  Scheduled payment received - ACH autopay                -232.35    8,285.96
07/21/2025  Interest charged                                         102.32    8,388.28
07/21/2025  Scheduled payment received - ACH autopay                -232.35    8,155.93
08/21/2025  Interest charged                                         100.72    8,256.65
08/21/2025  Scheduled payment received - ACH autopay                -232.35    8,024.30
09/21/2025  Interest charged                                          99.09    8,123.39
09/22/2025  Scheduled payment received - ACH autopay                -232.35    7,891.04
10/21/2025  Interest charged                                          97.44    7,988.48
10/21/2025  Scheduled payment received - ACH autopay                -232.35    7,756.13
11/21/2025  Interest charged                                          95.78    7,851.91
11/21/2025  Scheduled payment received - ACH autopay                -232.35    7,619.56
12/21/2025  Interest charged                                          94.09    7,713.65
12/22/2025  Scheduled payment received - ACH autopay                -232.35    7,481.30
01/21/2026  Interest charged                                          92.38    7,573.68
01/21/2026  Scheduled payment received - ACH autopay                -232.35    7,341.33
02/21/2026  Interest charged                                          90.66    7,431.99
02/23/2026  Scheduled payment received - ACH autopay                -232.35    7,199.64
03/21/2026  Interest charged                                          88.91    7,288.55
03/23/2026  Scheduled payment received - ACH autopay                -232.35    7,056.20

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["CFPB-VL-006"]}`

## b-code-r3val-0291 (peril, layout classic, noise ocr)

```text
=== Document 1 of 4: Broker covering email, 05/19/2026, submissions inbox ===
From: Quin Specimen <qspecimen@ironbridgespecialty.example.com>
To: submissions@example.com
Date: 05/19/2026
Subject: New business submission - Proxley Properties Corp. - eff 07/01/2026

Hi Jun,

Please find attached our new business submission for Proxley Properties Corp., which operates a portfolio of light industrial, retail and office buildings from 26 locations.

Lines requested: Property
Proposed effective date: 07/01/2026
Requesting a blanket limit of $371,800,000.00 across all locations.
The commercial auto stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- One location sits in a 500-year flood zone; none in a 100-year zone.
- Wind: the 10 locations in North Carolina and Texas carry a 2% named storm deductible on the expiring program.
- The oldest buildings (Locs 13, 15 and 26) had their roof, wiring and plumbing updated in 2022.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The insured is open to a site visit by your loss control team.

Thanks,
Quin Specimen
Ironbridge Specialty Brokers
(919) 555-0148

=== Document 2 of 4: Schedule of values, 05/19/2026, email attachment ===
Proxley Properties Corp. - SOV for new business submission
Values in USD

Loc # | Street Address                                  | Construction            | Occupancy                 | Year Built | Stories | Sprinklered | Building     | Contents  | Business Income | Total TIV   
------+-------------------------------------------------+-------------------------+---------------------------+------------+---------+-------------+--------------+-----------+-----------------+-------------
1     | 3297 Stub Close, Notrealton, NC 00023           | Joisted Masonry         | Retail Store              | 1965       | 1       | 100%        | $2,581,000   | $42,000   | 671,000         | $3,294,000  
2     | 3458 Mock Boulevard, Testville, TX 00013        | Non-Combustible         | Mixed Use - Retail/Office | 2019       | 2       | None        | $4,575,000   | 208,000   | 1,669,000       | $6,452,000  
3     | 8829 Sample Lane, Fixture City, AZ 00014        | ISO 2 - Joisted Masonry | Light Manufacturing       | 1968       | 1       |             | 13,551,000   | 236,000   | 0               | $13,787,000 
4     | 4838 Trial Parkway, Fixture City, AZ 00050      | Modified Fire Resistive | Light Manufacturing       | 1967       | 2       | Partial     | $24,375,000  | 104,000   | $5,905,000      | 30,384,000  
5     | 1222 Test Court, Fixture City, AZ 00082         | Fire Resistive          | Office                    | 2007       | 1       | 100%        | 2,564,000    | $125,000  | $908,000        | 3,597,000   
6     | 2063 Dummy Terrace, Mockburg, PA 00091          | Masonry                 | Retail Store              | 2019       | 1       | 100%        | $2,308,000   | $1,000    | $237,000        | $2,546,000  
7     | 7162 Demo Drive, Mockburg, PA 00060             | ISO 3 - Non-Combustible | Warehouse                 | 2003       | 1       | 100%        | $13,392,000  | 208,000   | $3,675,000      | 17,275,000  
8     | 2803 Test Court, Mockburg, PA 00078             | Metal Building          | Retail Store              | 1975       | 1       | None        | 5,551,000    | 274,000   | 1,502,000       | 7,327,000   
9     | 3370 Demo Drive, Fixture City, AZ 00039         | Frame                   | Retail Store              | 1951       | 1       | Partial     | $5,922,000   | $180,000  | $1,904,000      | $8,006,000  
10    | 7242 Example Street, Mockburg, PA 00016         | Joisted Masonry         | Warehouse                 | 1944       | 1       | Partial     | 3,484,000    | 99,000    | 1,080,000       | 4,663,000   
11    | 9719 Demo Drive, Fixture City, AZ 00046         | Masonry                 | Light Manufacturing       | 1959       | 1       | 100%        | 14,541,000   | 568,000   | $4,739,000      | $19,848,000 
12    | 3260 Placeholder Avenue, Fixture City, AZ 00090 | Fire Resistive          | Office                    | 1981       | 5       | 100%        | 16,565,000   | 811,000   | 3,847,000       | 21,223,000  
13    | 7500 Placeholder Avenue, Mockburg, PA 00078     | Joisted Masonry         | Retail Store              | 1935       | 1       | None        | $7,293,000   | 135,000   | 2,865,000       | 10,293,000  
14    | 4275 Fixture Way, Testville, TX 00002           | Masonry Non-Combustible | Office                    | 1980       | 2       | Partial     | $11,741,000  | $571,000  | 3,511,000       | $15,823,000 
15    | 8067 Dummy Terrace, Notrealton, NC 00060        | Masonry                 | Office                    | 1936       | 4       | None        | 5,133,000    | $94,000   | $1,617,000      | 6,844,000   
16    | 3491 Demo Drive, Mockburg, PA 00022             | ISO 2 - Joisted Masonry | Warehouse                 | 1980       | 1       | None        | 10,374,000   | 253,000   | $3,117,000      | $13,744,000 
17    | 6810 Specimen Place, Testville, TX 00070        | Masonry                 | Mixed Use - Retail/Office | 2005       | 4       | 100%        | 10,932,000   | 505,000   | $3,379,000      | 14,816,000  
18    | 4249 Placeholder Avenue, Fixture City, AZ 00050 | ISO 2 - Joisted Masonry | Mixed Use - Retail/Office | 1944       | 2       |             | $3,906,000   | 60,000    | $1,416,000      | $5,382,000  
19    | 4231 Mock Boulevard, Mockburg, PA 00065         | ISO 6 - Fire Resistive  | Light Manufacturing       | 2015       | 1       | None        | 6,920,000    | $150,000  | 1,922,000       | $8,992,000  
20    | 8399 Placeholder Avenue, Notrealton, NC 00023   | Non-Combustible         | Warehouse                 | 2000       | 1       | None        | $7,129,000   | $233,000  | $2,710,000      | $10,072,000 
21    | 1735 Dummy Terrace, Fixture City, AZ 00046      | Fire Resistive          | Office                    | 2009       | 6       | 100%        | 32,955,000   | 1,234,000 | 8,032,000       | $42,221,000 
22    | 6328 Sample Lane, Testville, TX 00055           | Fire Resistive          | Retail Store              | 1984       | 1       | Partial     | $5,576,000   | 207,000   | 2,001,000       | 7,784,000   
23    | 5536 Test Court, Notrealton, NC 00088           | Fire Resistive          | Warehouse                 | 1999       | 2       | Partial     | 41,465,000   | 1,783,000 | 16,037,000      | $59,285,000 
24    | 939 Example Street, Testville, TX 00047         | Non-Combustible         | Office                    | 1958       | 1       | None        | $4,297,000   | 183,000   | 1,517,000       | $5,997,000  
25    | 5436 Specimen Place, Fixture City, AZ 00092     | Masonry                 | Light Manufacturing       | 2022       | 1       | Full        | 16,560,000   | $246,000  | 3,441,000       | $20,247,000 
26    | 9090 Mock Boulevard, Testville, TX 00012        | Masonry Non-Combustible | Warehouse                 | 1942       | 1       | Full        | 9,190,000    | $292,000  | 2,412,000       | $11,894,000 
      | TOTAL                                           |                         |                           |            |         |             | $282,880,000 | 8,802,000 | 80,114,000      | $371,796,000

Replacement cost values as provided by the insured.

=== Document 3 of 4: Commercial Property loss run, 04/27/2026, Mockingbird Assurance Co. ===
[scanned copy]
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Proxley Properties Corp.
Policy: CP4782283   Terms: 07/01/2021 to 07/01/2026
Valued as of: 04/27/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve    | Incurred  
----------+--------+------------+-----.-------+-----------
2021-2022 | 0      | 0.00       | 0.00       | 0.00      
2022-2023 | 0      | 0.00       | 0.00       | 0.00      
2023-2024 | 2      | 108,604.00 | 0.00       | 108,604.00
2024-2025 | 0      | 0.00       | 0.00       | 0.00      
2025-2026 | 2      | 3,076.62   | 153,709.10 | 156,785.72

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                           | Status | Paid       | Reserve    | Incurred  
---------+-----------+--------------+---------------------------------------+--------+`------------+------------+-----------
PR161144 | 2025-2026 | 07/30/2025   | Rooftop HVAC condensate line overflow | REOPEN | 3,076.62   | 1,249.91   | 4,326.53  
PR161228 | 2023-2024 | 02/28/2024   | Water damage - burst supply pipe      | CLOSED | 100,050.00 | 0.00       | 100,050.00
PR325720 | 2023-2024 | 05/01/2024   | Gust blew in storefront glass         | CLOSED |` 8,554.00   | 0.00       | 8,554.00  
PR628897 | 2025-2026 | 09/02/2025   |  Sprinkler riser fitting failure       | OPEN   | 0.00     
 | 152,459.19 | 152,459.19

Claims: 4   Total paid: 111,680.62   Total reservc: 153,709.10

=== Document 4 of 4: Prior coverage summary, 05/19/2026, broker ===
Line                | Carrier                   | Expiring term from | Limit           | Premium    
--------------------+---------------------------+--------------------+-----------------+------------
Commercial Auto     | Mockingbird Assurance Co. | 07/01/2025         | $1,000,000 CSL  | $13,100.00 
Commercial Property | Mockingbird Assurance Co. | 07/01/2025         | $371,800,000.00 | $577,900.00
```

Gold: `{"code": ["PRL-WTH-01", "PRL-WTR-01", "PRL-WTR-02", "PRL-WTR-07"]}`

## b-code-r3train-0849 (complaint_us, layout letter, noise name_variant, ocr, quoted_thread, tone)

```text
=== Document 1 of 5: Letter (scanned), 05/04/2026, Post room ===
Gale Samplefield
7379 Test Court
Demo Falls, MN 00080

April 29, 2026

Complaints Department
Sampleton National Bank

Dear 5ir or Madam,

This is about my Everyday Checking account with Sampleton National Bank. (account ending 3465) I saw that something was wrong on 03/24/2026, when an application for credit was turned down.

They pulled my report to open an account I didn't request. The bank reported me for an account I closed in good standing. It meant I had to delay paying my rent.

My salary is paid into this account. Tell me what you need from me and I will send it. I am really stressed about thi.s and it has kept me up at night.

I am asking for an apology and a payment for the time this has cost me.

Regards,
Gale Samplefield

=== Document 2 of 5: Email, 05/01/2026, Complaints mailbox ===
From: Gale Samplefield <gale6@example.net>
To: complaints@sampleton.example.com
Date: 05/01/2026
Subject: Still not resolved

I have had no proper answer since 04/29/2026, so I am writing again. I cannot believe a company of your size treats people like this.

Thanks,
Gale Samplefield

=== Document 3 of 5: Email, May 7, 2026, Complaints mailbox ===
From: Gale Samplefield <gale6@example.net>
To: complaints@sampleton.example.com
Date: 05/07/2026
Subject: Complaint - still waiting

I have had no proper answer since May 1, 2026, so I am writing again. I want this put right, and quickly.

Best,
Gale Samplefield
(218) 555-0185

On 05/01/2026, Gale Samplefield wrote:
> From: Gale Samplefield <gale6@example.net>
> To: complaints@sampleton.example.com
> Date: 05/01/2026
> Subject: Still not resolved
>
> I have had no proper answer since 04/29/2026, so I am writing again. I cannot believe a company of your size treats people like this.
>
> Thanks,
> Gale Samplefield

=== Document 4 of 5: Case note (internal), 05/15/2026, Case management system ===
Case note added 05/15/2026 by Gus Exampleton (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-305640.
Allocated to the investigations queue.
Checked the account history; awaiting team leader review.
Vulnerability check completed; no support needs recorded.

=== Document 5 of 5: Call note, 05/16/2026, Call center system ===
CALL NOTE | inbound | agent: Gus Exampleton | caller: G. Samplefield | May 16, 2026 15:32
- Customer called in.
- Identity verified.
- Call duration 26 minutes.
- Customer asked us to confirm the complaint by email.
- Customer frustrated at having to call again; call back offered.
- Confirmed contact preferences: email.
```

Gold: `{"code": ["CFPB-CSA-008", "CFPB-CSA-006"]}`

## b-code-r3train-1595 (peril, layout classic, noise subtotal_rows, thousands)

```text
=== Document 1 of 4: Broker covering email, 2026-06-29, submissions inbox ===
From: Tova Fakenham-Lowe <tfakenhamlowe@lanternhill.example.com>
To: submissions@example.com
Date: 2026-06-29
Subject: New business submission - Dummer Restaurants Inc. - eff 2026-09-01

Hi Hana,

Please find attached our new business submission for Dummer Restaurants Inc., which operates a group of casual dining restaurants from 19 locations, including the head office, a commissary kitchen and a central warehouse.

Lines requested: Commercial Property (special form)
Proposed effective date: 2026-09-01
Requesting a blanket limit of $109,500,000.00 across all locations.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Each site has a maintenance lead; roofs and electrical are inspected every year by outside contractors.
- The insured leases Locs 3, 5, 6, 8 and 16 on triple-net terms and insures the building there.
- All 19 locations have central station fire alarms; burglar alarms at the operating sites.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Tova Fakenham-Lowe
Lanternhill Insurance Brokers LLC
(617) 555-0169

=== Document 2 of 4: Schedule of values, 2026-06-29, email attachment ===
STATEMENT OF VALUES - Dummer Restaurants Inc.
Values in USD 000s (thousands)

Loc # | Street Address                                | Construction            | Occupancy       | Year Built | Stories | Sprinklered | Building | Contents | Business Income | Total TIV
------+-----------------------------------------------+-------------------------+-----------------+------------+---------+-------------+----------+----------+-----------------+----------
1     | 1377 Synthetic Road, Demo Falls, MN 00022     | Masonry                 | Restaurant      | 1962       | 1       | Y           | 1,415    | 392      | 150             | 1,957    
2     | 594 Demo Drive, Demo Falls, MN 00061          | Masonry                 | Restaurant      | 1997       | 2       | N           | 6,455    | 2,866    | 1,655           | 10,976   
3     | 2181 Demo Drive, Demo Falls, MN 00007         | Masonry                 | Restaurant      | 2011       | 1       | P           | 1,387    | 306      | 0               | 1,693    
4     | 5910 Demo Drive, Demo Falls, MN 00007         | Masonry Non-Combustible | Restaurant      | 1968       | 1       | Y           | 2,199    | 894      | 649             | 3,742    
5     | 6341 Placeholder Avenue, Demo Falls, MN 00012 | ISO 2 - Joisted Masonry | Restaurant      | 1930       | 1       | Y           | 2,297    | 575      | 285             | 3,157    
6     | 5890 Placeholder Avenue, Demo Falls, MN 00069 | Masonry Non-Combustible | Restaurant      | 2014       | 2       | Y           | 5,552    | 1,947    | 880             | 8,379    
7     | 635 Fixture Way, Demo Falls, MN 00066         | Masonry Non-Combustible | Restaurant      | 1989       | 1       |             | 1,868    | 626      | 640             | 3,134    
8     | 6058 Stub Close, Demo Falls, MN 00085         | ISO 6 - Fire Resistive  | Restaurant      | 1971       | 1       | P           | 2,252    | 595      | 261             | 3,108    
9     | 5350 Example Street, Demo Falls, MN 00030     | Masonry                 | Restaurant      | 1949       | 1       | Y           | 3,171    | 1,491    | 452             | 5,114    
10    | 5949 Fixture Way, Demo Falls, MN 00006        | ISO 6 - Fire Resistive  | Restaurant      |            | 2       | N           | 5,458    | 2,012    | 566             | 8,036    
11    | 3792 Synthetic Road, Demo Falls, MN 00020     | Metal Building          | Office          | 1969       | 2       | N           | 3,419    | 969      | 212             | 4,600    
12    | 1515 Synthetic Road, Demo Falls, MN 00029     | Masonry Non-Combustible | Restaurant      | 1985       | 1       | N           | 2,548    | 1,089    | 437             | 4,074    
13    | 7830 Placeholder Avenue, Demo Falls, MN 00042 | ISO 3 - Non-Combustible | Food Processing | 2000       | 1       | Y           | 4,434    | 5,323    | 0               | 9,757    
14    | 7144 Sample Lane, Demo Falls, MN 00082        | Fire Resistive          | Restaurant      | 1934       | 2       | N           | 4,631    | 1,635    | 532             | 6,798    
15    | 4060 Fixture Way, Demo Falls, MN 00089        | Masonry                 | Warehouse       | 1948       | 1       | Y           | 8,732    | 3,679    | 0               | 12,411   
16    | 5137 Stub Close, Demo Falls, MN 00072         | Fire Resistive          | Restaurant      | 2010       | 1       | P           | 3,592    | 1,226    | 1,348           | 6,166    
17    | 4550 Sample Lane, Demo Falls, MN 00088        | Non-Combustible         | Restaurant      | 2019       | 1       | N           | 1,697    | 456      | 529             | 2,682    
18    | 7660 Fixture Way, Demo Falls, MN 00014        | ISO 6 - Fire Resistive  | Restaurant      | 1968       | 2       | Y           | 5,649    | 2,293    | 1,055           | 8,997    
19    | 6226 Placeholder Avenue, Demo Falls, MN 00016 | ISO 6 - Fire Resistive  | Restaurant      | 1980       | 2       | P           | 2,889    | 860      | 957             | 4,706    
      | Subtotal MN (19 locations)                    |                         |                 |            |         |             | 69,645   | 29,234   | 10,608          | 109,487  
      | TOTAL                                         |                         |                 |            |         |             | 69,645   | 29,234   | 10,608          | 109,487

=== Document 3 of 4: Commercial Property loss run, 2026-06-13, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Dummer Restaurants Inc.
Policy: CPP5026331   Terms: 2021-09-01 to 2026-09-01
Valued as of: 2026-06-13

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2021-2022 | 0      | 0.00      | 0.00    | 0.00     
2022-2023 | 0      | 0.00      | 0.00    | 0.00     
2023-2024 | 1      | 14,720.00 | 0.00    | 14,720.00
2024-2025 | 0      | 0.00      | 0.00    | 0.00     
2025-2026 | 1      | 4,078.43  | 0.00    | 4,078.43 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                          | Status | Paid      | Reserve | Incurred 
---------+-----------+--------------+--------------------------------------+--------+-----------+---------+----------
PR239210 | 2025-2026 | 2025-12-25   | Copper line split in mechanical room | CLOSED | 4,078.43  | 0.00    | 4,078.43 
PR422023 | 2023-2024 | 2024-05-02   | Fire - electrical panel              | CLOSED | 14,720.00 | 0.00    | 14,720.00

Claims: 2   Total paid: 18,798.43   Total reserve: 0.00

=== Document 4 of 4: Prior coverage summary, 2026-06-29, broker ===
Line                | Carrier                            | Expiring term from | Limit           | Premium    
--------------------+------------------------------------+--------------------+-----------------+------------
Commercial Property | Demo Fire and Marine Insurance Co. | 2025-09-01         | $109,500,000.00 | $223,600.00
```

Gold: `{"code": ["PRL-FIR-02", "PRL-WTR-01"]}`

## b-code-r3train-1780 (complaint_us, layout chat, noise tone)

```text
=== Document 1 of 3: Chat transcript, March 23, 2026, Demoridge Pay web chat ===
Chat started March 23, 2026 17:49
Xia (Demoridge Pay): Hello, you are chatting with Xia. How can I help?
Customer (Nia Synthby): Hi, it's about a wire transfer I made with Demoridge Pay.
Customer (Nia Synthby): The payment went from my account ending 4920.
Customer (Nia Synthby): I phoned you on March 12, 2026 and was told there was nothing they could do.
Xia (Demoridge Pay): Can you tell me a bit more?
Customer (Nia Synthby): They never respond to my emails.
Xia (Demoridge Pay): Bear with me a moment.
Customer (Nia Synthby): Of everything here, this is the main reason I am unhappy.
Customer (Nia Synthby): When I called again, someone else said it was being looked into.
Customer (Nia Synthby): The receipt didn't show the exchange rate.
Customer (Nia Synthby): I would like compensation for the stress this has caused.
Xia (Demoridge Pay): Thanks for explaining. I've passed this to the team that handles complaints.

=== Document 2 of 3: Case note (internal), March 30, 2026, Case management system ===
Case note added March 30, 2026 by Farah Sandboxer (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-833607.
Reviewed the call recordings from the last month.
Allocated to the investigations queue.

=== Document 3 of 3: Activity extract (internal), 03/31/2026, Payments platform ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 01/21/2026 to 03/23/2026    Currency: USD
Printed: 03/31/2026 by complaints investigation

Date        Description                                              Amount     Balance
01/21/2026  ACH Rent - Oakridge Apartments                        -1,932.06      477.99
01/22/2026  Card purchase Harbor Fresh Market Exampleport WA        -114.06      363.93
01/22/2026  Card purchase Maple Street Diner Exampleport WA          -19.14      344.79
01/23/2026  Card purchase Brookside Pet Food Exampleport WA          -37.46      307.33
01/26/2026  Salary - Westbrook Logistics payroll                   1,712.45    2,019.78
01/27/2026  Card purchase Lakeview Grocery Exampleport WA            -73.46    1,946.32
01/28/2026  Card purchase Summit Hardware Exampleport WA             -56.79    1,889.53
02/01/2026  Card purchase Summit Hardware Exampleport WA             -88.17    1,801.36
02/04/2026  Card purchase Lakeview Grocery Exampleport WA           -104.61    1,696.75
02/04/2026  ACH Northline Mobile                                     -70.13    1,626.62
02/06/2026  Card purchase Corner Pharmacy Exampleport WA             -41.57    1,585.05
02/09/2026  Card purchase Elm Avenue Bakery Exampleport WA           -14.78    1,570.27
02/09/2026  Salary - Westbrook Logistics payroll                   1,712.45    3,282.72
02/10/2026  Card purchase Lakeview Grocery Exampleport WA           -171.27    3,111.45
02/13/2026  Card purchase Brookside Pet Food Exampleport WA          -62.52    3,048.93
02/14/2026  Card purchase Lakeview Grocery Exampleport WA            -45.15    3,003.78
02/16/2026  Card purchase Elm Avenue Bakery Exampleport WA           -16.01    2,987.77
02/16/2026  Card purchase Summit Hardware Exampleport WA            -132.63    2,855.14
02/16/2026  Transfer to Ines Draftwell                              -230.74    2,624.40
02/20/2026  ACH Rent - Oakridge Apartments                        -1,932.06      692.34
02/23/2026  Card purchase Lakeview Grocery Exampleport WA           -103.21      589.13
02/23/2026  Salary - Westbrook Logistics payroll                   1,712.45    2,301.58
03/01/2026  Card purchase Brookside Pet Food Exampleport WA          -24.52    2,277.06
03/06/2026  ACH Northline Mobile                                     -70.13    2,206.93
03/08/2026  Card purchase Elm Avenue Bakery Exampleport WA           -25.40    2,181.53
03/09/2026  Salary - Westbrook Logistics payroll                   1,712.45    3,893.98
03/10/2026  Card purchase Elm Avenue Bakery Exampleport WA           -10.86    3,883.12
03/12/2026  Card purchase Brookside Pet Food Exampleport WA          -52.31    3,830.81
03/13/2026  Card purchase Elm Avenue Bakery Exampleport WA           -22.81    3,808.00
03/23/2026  ACH Rent - Oakridge Apartments                        -1,932.06    1,875.94
03/23/2026  Salary - Westbrook Logistics payroll                   1,712.45    3,588.39

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["CFPB-MT-010", "CFPB-MT-008"]}`

## b-code-r3val-0275 (complaint_us, layout letter, noise name_variant)

```text
=== Document 1 of 5: Letter (scanned), July 23, 2026, Post room ===
Gus Specimen
8457 Dummy Terrace
Placeholder Springs, CO 00097

July 20, 2026

Complaints Department
Sampleton National Bank

To whom it may concern,

This is about my checking account with Sampleton National Bank. My account number ends 9194. A company keeps debiting my account after I canceled.

Because of this I had to keep calling back because nobody called me as promised. I usually pick up my cell phone in the afternoon. I want an apology and some compensation for my time.

Sincerely,
Gus Specimen

=== Document 2 of 5: Email, July 22, 2026, Complaints mailbox ===
From: Gus Specimen <gus.specimen@example.com>
To: complaints@sampleton.example.com
Date: July 22, 2026
Subject: Still not resolved

I have had no proper answer since 07/20/2026, so I am writing again. My partner is helping me write this.

I made notes of every conversation I had about this.

Kind regards,
Gus Specimen

=== Document 3 of 5: Holding reply letter (copy), July 29, 2026, Correspondence system ===
Sampleton National Bank
Customer Relations

July 27, 2026

Dear Mr. Specimen,

Thank you for contacting us on July 20, 2026 about your account. We have logged your complaint under reference CMP-2026-353029. A member of our customer relations team, Cyrus Quillfeather, is now handling your complaint.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

We are sorry to hear about the problems you have described.

Yours sincerely,
Cyrus Quillfeather
Customer Relations
Sampleton National Bank

=== Document 4 of 5: Call note, 08/06/2026, Call center system ===
CALL NOTE | outbound | agent: Cyrus Quillfeather | caller: Mr. Specimen | August 5, 2026 18:09
- Outbound call to customer about the open complaint.
- Identity verified.
- Confirmed contact preferences: email.
- Advised that the customer relations team is reviewing the complaint.
- Advised customer we will write within the usual time frame.

=== Document 5 of 5: Activity extract (internal), 08/07/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 06/05/2026 to 07/20/2026    Currency: USD
Printed: 08/07/2026 by complaints investigation

Date        Description                                              Amount     Balance
06/08/2026  Card purchase Summit Hardware Placeholder Springs CO     -86.94    1,688.21
06/08/2026  Salary - Westbrook Logistics payroll                   3,589.46    5,277.67
06/10/2026  Card purchase Summit Hardware Placeholder Springs CO    -125.63    5,152.04
06/15/2026  ACH Rent - Oakridge Apartments                        -1,628.75    3,523.29
06/16/2026  Card purchase Corner Pharmacy Placeholder Springs CO     -11.39    3,511.90
06/17/2026  ACH Northline Mobile                                     -67.19    3,444.71
06/22/2026  Card purchase Summit Hardware Placeholder Springs CO     -74.77    3,369.94
06/22/2026  Card purchase Summit Hardware Placeholder Springs CO     -23.69    3,346.25
06/22/2026  Salary - Westbrook Logistics payroll                   3,589.46    6,935.71
06/23/2026  Card purchase Ridgeway Fuel Placeholder Springs CO       -30.77    6,904.94
06/24/2026  Card purchase Brookside Pet Food Placeholder Springs     -51.99    6,852.95
06/28/2026  Card purchase Elm Avenue Bakery Placeholder Springs      -15.31    6,837.64
07/03/2026  Card purchase Elm Avenue Bakery Placeholder Springs       -9.85    6,827.79
07/06/2026  Salary - Westbrook Logistics payroll                   3,589.46   10,417.25
07/14/2026  Card purchase Harbor Fresh Market Placeholder Spring    -104.79   10,312.46
07/15/2026  ACH Rent - Oakridge Apartments                        -1,628.75    8,683.71
07/17/2026  Card purchase Brookside Pet Food Placeholder Springs     -36.34    8,647.37
07/17/2026  ACH Northline Mobile                                     -67.19    8,580.18
07/19/2026  Card purchase Brookside Pet Food Placeholder Springs     -22.49    8,557.69
07/20/2026  Card purchase Corner Pharmacy Placeholder Springs CO     -16.41    8,541.28
07/20/2026  Salary - Westbrook Logistics payroll                   3,589.46   12,130.74

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["CFPB-CSA-003"]}`

## b-code-r3train-2192 (complaint_uk, layout email, noise correction, ocr, tone)

```text
=== Document 1 of 4: Email, 24/01/2026, Complaints mailbox ===
From: Otto Synthby <otto93@example.com>
To: complaints@sampleton.example.com
Date: 24/01/2026
Subject: Problem with my card protection policy

I am writing about my card protection policy. My policy number ends 3229. I phoned you on 13 Jan 2026 and was told it was a system error that would be fixed. The cover duplicates what my bank already gives.

As a result I had to spend most of a day on the phone. I have been with you for many years.

Email is easier for me than phone calls. I have better things to do than argue about this.

I would like compensation for the stress this has caused.

Regards,
Otto Synthby

=== Document 2 of 4: Email (outbound), 2 Feb 2026, Customer relations ===
From: Customer Relations <customer.relations@sampleton.example.com>
To: otto93@example.com
Date: 2 Feb 2026
Subject: Your complaint

Dear Mr Synthby,

Thank you for contacting us on 24 Jan 2026 about your complaint. We have logged your complaint under reference CR/6220287.

A member of our customer relations team, Nia Nullberg, is now handling your complaint. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

We have attached a leaflet that explains how we handle complaints.

Yours sincerely,
Nia Nullberg
Customer Relations
Sampleton General Insurance plc

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 4: Letter (scanned), 06/02/2026, Post room ===
Otto Synthby
63 Synthetic Road
Mockchester ZZ99 1EL

4 Feb 2026

Complaints Department
Sampleton General Insurance plc

Dear S.ir or Madam,

I have had no proper answer since 24 Jan 2026. so I am writing. again. Sorry, I gave the wrong number before: my policy nurnber actually ends in 3292, not 3229.

I am really stressed about this and it has kept mc up at night.

Kind regards,
Otto Synthby

=== Document 4 of 4: Activity extract (internal), 04/02/2026, Policy administration system ===
PREMIUM COLLECTION HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 28/02/2025 to 24/01/2026    Currency: GBP
Printed: 04/02/2026 by complaints investigation

Date        Description                                              Amount   Status
28/02/2025  Monthly premium collected - direct debit                  59.09     Paid
28/03/2025  Monthly premium collected - direct debit                  59.09     Paid
28/04/2025  Monthly premium collected - direct debit                  59.09     Paid
28/05/2025  Monthly premium collected - direct debit                  59.09     Paid
30/06/2025  Monthly premium collected - direct debit                  59.09     Paid
28/07/2025  Monthly premium collected - direct debit                  59.09     Paid
28/08/2025  Monthly premium collected - direct debit                  59.09     Paid
29/09/2025  Monthly premium collected - direct debit                  59.09     Paid
28/10/2025  Monthly premium collected - direct debit                  59.09     Paid
28/11/2025  Monthly premium collected - direct debit                  59.09     Paid
29/12/2025  Monthly premium collected - direct debit                  59.09     Paid

Posted items only; pending and declined items are not shown. Collections by direct debit.
```

Gold: `{"code": ["FCA-CPI-01"]}`
