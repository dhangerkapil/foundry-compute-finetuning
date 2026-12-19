# Review sample, round 3 (generator 1.7.1)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 9. Verdicts are in data/REVIEW.md.

## b-code-r3train-2184 (peril, layout abbrev, noise valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 05/19/2026, submissions inbox ===
From: Kit Fakenham-Lowe <kfakenhamlowe@keystonerow.example.com>
To: submissions@example.com
Date: 05/19/2026
Subject: New business submission - Notreal Restaurants Inc. - eff 07/01/2026

Hi Kit,

Please find attached our new business submission for Notreal Restaurants Inc., which operates a group of casual dining restaurants from 6 locations.

Lines requested: Building and Contents and CGL
Proposed effective date: 07/01/2026
Requesting a loss limit of $9,500,000.00 per occurrence, all perils combined; flood and earthquake each subject to a sublimit of $2,000,000.00 per occurrence and annual aggregate.
The commercial auto stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- General liability: annual gross sales $65,250,000.00; 6 premises.

Risk details:
- Contracts include hold-harmless wording in the insured's favor.
- Certificates of insurance are collected from all subcontractors and vendors.
- Floors are inspected and logged every two hours during opening hours.

Attachments: Schedule of values; Commercial Property loss run; General Liability loss run; Prior coverage summary.
The general liability loss run is valued as of 01/29/2026; we have asked the carrier for an update.

Thanks,
Kit Fakenham-Lowe
Keystone Row Insurance Services, Inc.
(808) 555-0142

=== Document 2 of 5: Schedule of values, 05/19/2026, email attachment ===
STATEMENT OF VALUES - Notreal Restaurants Inc.
Values in USD

Loc | Address                                        | Const                  | Occ        | Yr   | Stry | Spr | Bldg       | BPP       | BI/EE     | TIV       
----+------------------------------------------------+------------------------+------------+------+------+-----+------------+-----------+-----------+-----------
001 | 5416 Demo Drive, Exampleport, WA 00064         | Masonry                | Restaurant | 1936 | 2    | Y   | 2,799,000  | 710,000   | 679,000   | 4,188,000 
002 | 7390 Placeholder Avenue, Exampleport, WA 00028 | Tilt-up Concrete       | Restaurant | 2006 | 1    | N   | 2,568,000  | 764,000   | 706,000   | 4,038,000 
003 | 5743 Dummy Terrace, Exampleport, WA 00009      | Fire Resistive         | Restaurant | 1958 | 1    | P   | 2,352,000  | 985,000   | 542,000   | 3,879,000 
004 | 354 Example Street, Exampleport, WA 00020      | Frame                  | Restaurant | 1996 | 1    | P   | 1,417,000  | 514,000   | 335,000   | 2,266,000 
005 | 2453 Synthetic Road, Exampleport, WA 00028     | ISO 6 - Fire Resistive | Restaurant | 1932 | 2    | P   | 3,967,000  | 1,897,000 | 1,289,000 | 7,153,000 
006 | 2794 Stub Close, Exampleport, WA 00035         | Fire Resistive         | Restaurant | 1932 | 1    |     | 1,775,000  | 737,000   | 358,000   | 2,870,000 
    | TOTAL                                          |                        |            |      |      |     | 14,878,000 | 5,607,000 | 3,909,000 | 24,394,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, 04/28/2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Notreal Restaurants Inc.
Policy: CPP5921534   Terms: 07/01/2021 to 07/01/2026
Valued as of: 04/28/2026

No claims reported for the policy terms shown.

=== Document 4 of 5: General Liability loss run, 01/29/2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Notreal Restaurants Inc.
Policy: GLP3907752   Terms: 07/01/2021 to 07/01/2026
Valued as of: 01/29/2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve  | Incurred 
----------+--------+-----------+----------+----------
2021-2022 | 1      | 20,829.16 | 0.00     | 20,829.16
2022-2023 | 0      | 0.00      | 0.00     | 0.00     
2023-2024 | 1      | 12,920.38 | 1,539.17 | 14,459.55
2024-2025 | 0      | 0.00      | 0.00     | 0.00     
2025-2026 | 0      | 0.00      | 0.00     | 0.00     

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                         | Status | Paid       | Reserve   | Incurred  
----------+-----------+--------------+-------------------------------------+--------+------------+-----------+-----------
GL-661387 | 2023-2024 | 09/04/2023   | Visitor tripped on floor mat        | REOPEN | $12,920.38 | $1,539.17 | $14,459.55
GL-732031 | 2021-2022 | 02/03/2022   | Customer slipped on ice at entrance | CLOSED | $20,829.16 | $0.00     | $20,829.16

Claims: 2   Total paid: 33,749.54   Total reserve: 1,539.17

=== Document 5 of 5: Prior coverage summary, 05/19/2026, broker ===
Line                | Carrier                            | Expiring term from | Limit                   | Premium    
--------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Auto     | Mockingbird Assurance Co.          | 07/01/2025         | $1,000,000 CSL          | $6,300.00  
Commercial Property | Example Mutual Insurance Co.       | 07/01/2025         | $24,400,000.00          | $47,500.00 
General Liability   | Placeholder Casualty Insurance Co. | 07/01/2025         | $1,000,000 / $2,000,000 | $116,900.00
```

Gold: `{"code": ["PRL-LIA-01"]}`

## b-code-r3train-1824 (complaint_uk, layout social_media, noise changed_request, quoted_thread, tone)

```text
=== Document 1 of 5: Social media message, 24 Oct 2026, Social media team ===
Direct message to @SampletonHelp from @galesyn68, sent 24 Oct 2026
I am writing about my travel insurance. My policy number ends 6790. When I called on 22/10/2026, I was told there was nothing they could do. They won't pay for my cancelled holiday. My medical bills abroad were refused. I still have the screenshots from when this happened. I want this put right, and quickly. I want a proper explanation of why this happened.
- Gale Synthby

=== Document 2 of 5: Email, 2 Nov 2026, Complaints mailbox ===
From: Gale Synthby <gale.synthby@example.org>
To: complaints@sampleton.example.com
Date: 02/11/2026
Subject: Re: my complaint

I am getting back to you because the problem has not gone away. The exclusions were buried in the small print.

I am travelling next week but I will be checking my email. I would appreciate a proper answer this time rather than a standard letter. Having thought about it, I have changed what I am asking for: rather than asking for a written explanation of your decision, I now want an apology and compensation for my time.

Thanks,
Gale Synthby
07700 900158

=== Document 3 of 5: Email, 11/11/2026, Complaints mailbox ===
From: Gale Synthby <gale.synthby@example.org>
To: complaints@sampleton.example.com
Date: 11 Nov 2026
Subject: Re: my complaint

I have had no proper answer since 2 Nov 2026, so I am writing again. My sister is helping me write this. Email is easier for me than phone calls.

I am happy to send you whatever paperwork helps. Honestly, I expected better from you.

Thanks,
Gale Synthby

On 2 Nov 2026, Gale Synthby wrote:
> From: Gale Synthby <gale.synthby@example.org>
> To: complaints@sampleton.example.com
> Date: 02/11/2026
> Subject: Re: my complaint
>
> I am getting back to you because the problem has not gone away. The exclusions were buried in the small print.
>
> I am travelling next week but I will be checking my email. I would appreciate a proper answer this time rather than a standard letter. Having thought about it, I have changed what I am asking for: rather than asking for a written explanation of your decision, I now want an apology and compensation for my time.
>
> Thanks,
> Gale Synthby
> 07700 900158

=== Document 4 of 5: Email (outbound), 17 Nov 2026, Customer relations ===
From: Customer Relations <customer.relations@sampleton.example.com>
To: gale.synthby@example.org
Date: 17 Nov 2026
Subject: Your complaint

Dear Gale Synthby,

Thank you for contacting us on 24/10/2026 about your complaint. We have logged your complaint under reference CR/7361432.

We may need to contact you for more information, and we may ask to see copies of letters or policy documents you hold. We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

If you need us to write to you in a different way, for example in large print, please let us know. We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

Yours sincerely,
Otto Mockford
Customer Relations
Sampleton General Insurance plc

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 5 of 5: Activity extract (internal), 18/11/2026, Policy administration system ===
PREMIUM COLLECTION HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 07/11/2025 to 03/10/2026    Currency: GBP
Printed: 18/11/2026 by complaints investigation

Date        Description                                              Amount   Status
23/11/2025  Monthly premium collected - direct debit                  60.53     Paid
23/12/2025  Monthly premium collected - direct debit                  60.53     Paid
23/01/2026  Monthly premium collected - direct debit                  60.53     Paid
23/02/2026  Monthly premium collected - direct debit                  60.53     Paid
23/03/2026  Monthly premium collected - direct debit                  60.53     Paid
23/04/2026  Monthly premium collected - direct debit                  60.53     Paid
23/05/2026  Monthly premium collected - direct debit                  60.53     Paid
23/06/2026  Monthly premium collected - direct debit                  60.53     Paid
23/07/2026  Monthly premium collected - direct debit                  60.53     Paid
23/08/2026  Monthly premium collected - direct debit                  60.53     Paid
23/09/2026  Monthly premium collected - direct debit                  60.53     Paid

Posted items only; pending and declined items are not shown. Collections by direct debit.
```

Gold: `{"code": ["FCA-TRV-01", "FCA-TRV-02"]}`

## b-code-r3val-0076 (lob, layout abbrev, noise broken_alignment, revaluation, thousands)

```text
=== Document 1 of 5: Broker covering email, 2026-07-27, submissions inbox ===
From: Pia Ashgrove-Test <pashgrovetest@bluefieldrisk.example.com>
To: submissions@example.com
Date: 2026-07-27
Subject: New business submission - Testwood Hardware Co. - eff 2026-10-01

Hi Dee,

Please find attached our new business submission for Testwood Hardware Co., which operates a chain of hardware and building supply stores from 7 locations, including a central warehouse.

Lines requested: Building and Contents
Proposed effective date: 2026-10-01
Requesting a loss limit of $32,600,000.00 per occurrence, all perils combined; flood subject to a sublimit of $11,000,000.00 per occurrence and annual aggregate.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Flood zone determinations show every location in zone X.
- All 7 locations have central station fire alarms; burglar alarms at the stores.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
We would like terms three weeks before the effective date if possible.

Thanks,
Pia Ashgrove-Test
Bluefield Risk Partners
(201) 555-0116

=== Document 2 of 5: Schedule of values, 2026-07-27, email attachment ===
Testwood Hardware Co. - SOV for new business submission
Values in USD 000s (thousands)

Loc | Address                                               | Const                   | Occ          | Yr   | Stry | Spr | Bldg   | BPP    | BI/EE  | TIV   
----+-------------------------------------------------------+-------------------------+--------------+------+------+-----+--------+--------+--------+-------
001 | 71 Mock Boulevard, Placeholder Springs, CO 00083 | Tilt-up Concrete | Warehouse | 2015 | 1 | N | 7,266 | 3,847 | 307 | 11,420
002 | 3438 Specimen Place, Placeholder Springs, CO 00096 | ISO 3 - Non-Combustible | Retail Store |  | 1 | N | 4,706 | 3,915 | 1,415 | 10,036
003 | 8192 Trial Parkway, Fixture City, AZ 00029            | ISO 3 - Non-Combustible | Retail Store | 1959 | 1    | Y   | 1,374  | 909    | 383    | 2,666 
004 | 8457 Demo Drive, Fixture City, AZ 00006               | Frame                   | Retail Store | 1963 | 2    | Y   | 8,521  | 9,259  | 3,192  | 20,972
005 | 9788 Stub Close, Fixture City, AZ 00022               | Masonry Non-Combustible | Retail Store | 1990 | 1    | Y   | 5,464  | 3,602  | 2,161  | 11,227
006 | 736 Placeholder Avenue, Placeholder Springs, CO 00087 | ISO 2 - Joisted Masonry | Retail Store | 1940 | 1    | P   | 3,059  | 2,817  | 385    | 6,261 
007 | 134 Example Street, Placeholder Springs, CO 00018     | ISO 6 - Fire Resistive  | Retail Store | 1970 | 2    | P   | 12,330 | 7,493  | 4,829  | 24,652
 | TOTAL |  |  |  |  |  | 42,720 | 31,842 | 12,672 | 87,234

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, 2026-06-29, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Testwood Hardware Co.
Policy: CPP9885779   Terms: 2023-10-01 to 2026-10-01
Valued as of: 2026-06-29

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve   | Incurred 
----------+--------+-----------+-----------+----------
2023-2024 | 4      | 76,054.69 | 18,431.66 | 94,486.35
2024-2025 | 2      | 28,628.84 | 47,580.00 | 76,208.84
2025-2026 | 0      | 0.00      | 0.00      | 0.00     

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                           | Status | Paid      | Reserve   | Incurred 
----------+-----------+--------------+---------------------------------------+--------+-----------+-----------+----------
PR-200399 | 2024-2025 | 2025-02-26   | Broken fitting on domestic water line | CLOSED | 28,628.84 | 0.00      | 28,628.84
PR-260725 | 2023-2024 | 2024-02-12   | Pipe burst in restroom                | CLOSED | 5,882.00  | 0.00      | 5,882.00 
PR-325920 | 2024-2025 | 2025-08-25   | Hail punctured single-ply roof        | OPEN   | 0.00      | 47,580.00 | 47,580.00
PR-369643 | 2023-2024 | 2024-02-25   | Air handler fan motor failure         | REOPEN | 25,176.97 | 18,431.66 | 43,608.63
PR-409283 | 2023-2024 | 2024-08-06   | Copper line split in mechanical room  | CLOSED | 28,421.72 | 0.00      | 28,421.72
PR-979751 | 2023-2024 | 2024-02-26   | Sewer line backup into restrooms      | CLOSED | 16,574.00 | 0.00      | 16,574.00

Claims: 6   Total paid: 104,683.53   Total reserve: 66,011.66

=== Document 4 of 5: Prior coverage summary, 2026-07-27, broker ===
Line                | Carrier                   | Expiring term from | Limit          | Premium    
--------------------+---------------------------+--------------------+----------------+------------
Commercial Property | Mockingbird Assurance Co. | 2025-10-01         | $87,200,000.00 | $150,700.00

=== Document 5 of 5: Commercial Property loss run (updated valuation), 2026-08-13, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Testwood Hardware Co.
Policy: CPP9885779   Terms: 2023-10-01 to 2026-10-01
Valued as of: 2026-08-13

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve   | Incurred 
----------+--------+-----------+-----------+----------
2023-2024 | 4      | 76,054.69 | 18,431.66 | 94,486.35
2024-2025 | 2      | 76,208.84 | 0.00      | 76,208.84
2025-2026 | 0      | 0.00      | 0.00      | 0.00     

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                           | Status | Paid      | Reserve   | Incurred 
----------+-----------+--------------+---------------------------------------+--------+-----------+-----------+----------
PR-200399 | 2024-2025 | 2025-02-26   | Broken fitting on domestic water line | CLOSED | 28,628.84 | 0.00      | 28,628.84
PR-260725 | 2023-2024 | 2024-02-12   | Pipe burst in restroom                | CLOSED | 5,882.00  | 0.00      | 5,882.00 
PR-325920 | 2024-2025 | 2025-08-25   | Hail punctured single-ply roof        | CLOSED | 47,580.00 | 0.00      | 47,580.00
PR-369643 | 2023-2024 | 2024-02-25   | Air handler fan motor failure         | REOPEN | 25,176.97 | 18,431.66 | 43,608.63
PR-409283 | 2023-2024 | 2024-08-06   | Copper line split in mechanical room  | CLOSED | 28,421.72 | 0.00      | 28,421.72
PR-979751 | 2023-2024 | 2024-02-26   | Sewer line backup into restrooms      | CLOSED | 16,574.00 | 0.00      | 16,574.00

Claims: 6   Total paid: 152,263.53   Total reserve: 18,431.66
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-2286 (peril, layout classic, noise correction)

```text
=== Document 1 of 5: Broker covering email, 10/29/2026, submissions inbox ===
From: Esme Stubbington <estubbington@westmark.example.com>
To: submissions@example.com
Date: 10/29/2026
Subject: New business submission - Testwood Properties Inc. - eff 12/01/2026

Hi Esme,

Please find attached our new business submission for Testwood Properties Inc., which operates a portfolio of light industrial, retail and office buildings from 28 locations.

Lines requested: Commercial Property (special form)
Proposed effective date: 12/01/2026
Requesting a blanket limit of $267,800,000.00 across all locations.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Tenants maintain their own spaces; the insured's property managers handle roofs, parking and HVAC.
- The incumbent's loss control visit in April 2025 made 3 recommendations; all are complied with.
- Roofs replaced at Loc 14 in the last 6 years.
- Fire and intrusion alarms are monitored by a UL-listed central station.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Please call me with any questions.

Thanks,
Esme Stubbington
Westmark Insurance Brokers LLC
(512) 555-0114

=== Document 2 of 5: Schedule of values, 10/29/2026, email attachment ===
Schedule of Values: Testwood Properties Inc.
Values in USD

Loc # | Street Address                               | Construction            | Occupancy                 | Year Built | Stories | Sprinklered | Building     | Contents   | Business Income | Total TIV  
------+----------------------------------------------+-------------------------+---------------------------+------------+---------+-------------+--------------+------------+-----------------+------------
001   | 2776 Example Street, Testville, TX 00036     | Masonry Non-Combustible | Retail Store              | 1950       | 1       | Partial     | $3,292,000   | $160,000   | $679,000        | $4,131,000 
002   | 3959 Sample Lane, Testville, TX 00066        | ISO 3 - Non-Combustible | Retail Store              | 2015       |         | Yes         | $5,490,000   | $61,000    | 870,000         | $6,421,000 
003   | 3909 Specimen Place, Testville, TX 00087     | Frame                   | Retail Store              | 1983       |         | Partial     | $2,730,000   | $132,000   | 993,000         | 3,855,000  
004   | 4111 Specimen Place, Testville, TX 00068     | Fire Resistive          | Warehouse                 | 1941       | 2       | Yes         | 32,538,000   | $1,369,000 | $0              | 33,907,000 
005   | 7163 Specimen Place, Testville, TX 00027     | Tilt-up Concrete        | Retail Store              | 1989       | 1       | No          | 1,953,000    | 55,000     | 779,000         | $2,787,000 
006   | 8267 Synthetic Road, Testville, TX 00072     | Masonry Non-Combustible | Retail Store              | 2003       | 1       | No          | 2,278,000    | $109,000   | $473,000        | $2,860,000 
007   | 515 Sample Lane, Testville, TX 00091         | Fire Resistive          | Office                    | 1951       | 6       | Partial     | 12,487,000   | 63,000     | $2,599,000      | 15,149,000 
008   | 7456 Dummy Terrace, Testville, TX 00093      | ISO 6 - Fire Resistive  | Office                    | 1978       | 1       | Yes         | 3,047,000    | $152,000   | 676,000         | 3,875,000  
009   | 3315 Sample Lane, Testville, TX 00016        | Fire Resistive          | Light Manufacturing       | 1945       | 1       | Yes         | 16,283,000   | $74,000    | 5,044,000       | $21,401,000
010   | 1774 Trial Parkway, Testville, TX 00090      | Masonry Non-Combustible | Retail Store              | 2000       | 1       | Partial     | 2,002,000    | $92,000    | 737,000         | $2,831,000 
011   | 198 Demo Drive, Testville, TX 00039          | Joisted Masonry         | Office                    | 1990       | 4       | Yes         | 7,076,000    | 330,000    | $1,856,000      | 9,262,000  
012   | 7207 Fixture Way, Testville, TX 00023        | Metal Building          | Office                    | 2006       | 2       | Partial     | $3,018,000   | 73,000     | $536,000        | $3,627,000 
013   | 7847 Dummy Terrace, Testville, TX 00006      | Masonry Non-Combustible | Office                    |            | 5       | Unk         | $8,538,000   | 171,000    | $0              | $8,709,000 
014   | 347 Specimen Place, Testville, TX 00076      | ISO 6 - Fire Resistive  | Office                    | 1929       | 5       | Partial     | $12,512,000  | $625,000   | $1,426,000      | $14,563,000
015   | 5048 Example Street, Testville, TX 00039     | Metal Building          | Office                    | 1997       | 1       | Yes         | $2,339,000   | 117,000    | 301,000         | 2,757,000  
016   | 9607 Dummy Terrace, Testville, TX 00052      | ISO 6 - Fire Resistive  | Office                    | 2020       | 6       | Yes         | $28,020,000  | $438,000   | $4,441,000      | 32,899,000 
017   | 69 Test Court, Testville, TX 00003           | ISO 2 - Joisted Masonry | Light Manufacturing       | 1940       | 2       | Unk         | $7,436,000   | 165,000    | 2,683,000       | $10,284,000
018   | 3447 Sample Lane, Testville, TX 00063        | ISO 6 - Fire Resistive  | Light Manufacturing       | 1985       | 1       | Yes         | $4,450,000   | 65,000     | $773,000        | 5,288,000  
019   | 8915 Stub Close, Testville, TX 00030         | Masonry                 | Mixed Use - Retail/Office | 2012       | 4       | Partial     | 7,364,000    | $98,000    | 835,000         | 8,297,000  
020   | 7648 Mock Boulevard, Testville, TX 00065     | Frame                   | Retail Store              | 1953       | 1       | Partial     | 1,234,000    | $8,000     | $384,000        | $1,626,000 
021   | 8748 Specimen Place, Testville, TX 00058     | ISO 6 - Fire Resistive  | Warehouse                 | 1943       | 1       | No          | $4,375,000   | 171,000    | $1,014,000      | 5,560,000  
022   | 6320 Placeholder Avenue, Testville, TX 00081 | Modified Fire Resistive | Mixed Use - Retail/Office | 1953       | 3       | Partial     | $8,280,000   | $130,000   | $945,000        | $9,355,000 
023   | 1697 Dummy Terrace, Testville, TX 00098      | Masonry Non-Combustible | Vacant                    | 2007       |         | Partial     | 1,262,000    | 0          | $0              | $1,262,000 
024   | 2078 Example Street, Testville, TX 00088     | ISO 2 - Joisted Masonry | Light Manufacturing       |            |         | Unk         | $10,927,000  | 407,000    | $1,427,000      | $12,761,000
025   | 8033 Sample Lane, Testville, TX 00093        | Tilt-up Concrete        | Office                    | 2013       | 2       | Partial     | $4,414,000   | 96,000     | 914,000         | 5,424,000  
026   | 1613 Specimen Place, Testville, TX 00077     | Masonry                 | Retail Store              | 1964       | 2       | No          | 9,890,000    | $116,000   | 3,578,000       | 13,584,000 
027   | 2656 Placeholder Avenue, Testville, TX 00025 | ISO 2 - Joisted Masonry | Office                    | 1992       | 4       | Partial     | $15,428,000  | 718,000    | $4,059,000      | $20,205,000
028   | 1034 Trial Parkway, Testville, TX 00074      | Metal Building          | Retail Store              | 1996       | 1       | Yes         | 4,142,000    | $51,000    | $893,000        | $5,086,000 
      | TOTAL                                        |                         |                           |            |         |             | $222,805,000 | 6,046,000  | 38,915,000      | 267,766,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, 09/11/2026, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Testwood Properties Inc.
Policy: CPP2374837   Terms: 12/01/2021 to 12/01/2026
Valued as of: 09/11/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 2      | 214,793.38 | 0.00      | 214,793.38
2022-2023 | 0      | 0.00       | 0.00      | 0.00      
2023-2024 | 2      | 50,488.03  | 39,156.02 | 89,644.05 
2024-2025 | 1      | 10,784.00  | 0.00      | 10,784.00 
2025-2026 | 0      | 0.00       | 0.00      | 0.00      

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                           | Status | Paid       | Reserve   | Incurred  
----------+-----------+--------------+---------------------------------------+--------+------------+-----------+-----------
PR-168634 | 2024-2025 | 09/11/2025   | Toilet supply line failed overnight   | CLOSED | 10,784.00  | 0.00      | 10,784.00 
PR-222389 | 2021-2022 | 02/25/2022   | Broken fitting on domestic water line | CLOSED | 178,388.00 | 0.00      | 178,388.00
PR-349595 | 2021-2022 | 04/05/2022   | Hail damage to roof and HVAC units    | CLOSED | 36,405.38  | 0.00      | 36,405.38 
PR-543373 | 2023-2024 | 12/22/2023   | Vehicle struck storefront             | REOPEN | 45,538.03  | 39,156.02 | 84,694.05 
PR-664251 | 2023-2024 | 04/11/2024   | Severe hail, roof cover replaced      | CLOSED | 4,950.00   | 0.00      | 4,950.00  

Claims: 5   Total paid: 276,065.41   Total reserve: 39,156.02

=== Document 4 of 5: Prior coverage summary, 10/29/2026, broker ===
Line                | Carrier                   | Expiring term from | Limit           | Premium    
--------------------+---------------------------+--------------------+-----------------+------------
Commercial Property | Mockingbird Assurance Co. | 12/01/2025         | $267,800,000.00 | $372,700.00

=== Document 5 of 5: Broker follow-up email, 11/01/2026, submissions inbox ===
From: Esme Stubbington <estubbington@westmark.example.com>
To: submissions@example.com
Date: 11/01/2026
Subject: RE: New business submission - Testwood Properties Inc.

Hi Esme,

One correction to the SOV we sent: the contents value for location 001 (2776 Example Street, Testville, TX 00036) should read $199,000.00, not $160,000.00. The insured's finance team sent us the updated figure this morning.

Everything else stands.

Esme Stubbington
Westmark Insurance Brokers LLC
```

Gold: `{"code": ["PRL-OTH-01", "PRL-WTH-04", "PRL-WTR-01"]}`

## b-code-r3train-1456 (complaint_us, layout email, noise correction, tone)

```text
=== Document 1 of 4: Email, February 8, 2026, Complaints mailbox ===
From: Hana Ashgrove-Test <hana19@example.net>
To: complaints@exampleford.example.com
Date: February 8, 2026
Subject: Formal complaint

This is about my store credit card with Exampleford Bank. The card number ends in 3887. I called your customer service line on 02/07/2026. They said there was nothing they could do.

They changed my card terms without notice. My card was switched to a different product. It meant I had to take time off work to sort it out.

Please call me after work if you need to speak to me. Next week is busy for me, so email is the surest way to reach me. I have been a loyal customer for 10 years and I am honestly disgusted by how this has been handled. I expect an apology and compensation for the trouble.

Regards,
Hana Ashgrove-Test

=== Document 2 of 4: Holding reply letter (copy), 02/19/2026, Correspondence system ===
Exampleford Bank
Customer Relations

02/17/2026

Dear Ms. Ashgrove-Test,

Thank you for contacting us on 02/08/2026 about your concerns. We have logged your complaint under reference CMP-2026-904853. We are sorry to hear about the problems you have described.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. If you need us to write to you in a different way, for example in large print, please let us know.

We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

Yours sincerely,
Mara Fictor
Customer Relations
Exampleford Bank

=== Document 3 of 4: Letter (scanned), February 23, 2026, Post room ===
Hana Ashgrove-Test
3332 Trial Parkway
Stubbsville, GA 00066

02/21/2026

Complaints Department
Exampleford Bank

To whom it may concern,

I am writing again about my complaint of 02/08/2026. Sorry, I gave the wrong number before: my card number actually ends in 3878, not 3887. I use this card for most of my day-to-day spending.

Honestly, I expected better from you.

Regards,
Hana Ashgrove-Test

=== Document 4 of 4: Activity extract (internal), 02/22/2026, Card account system ===
CARD ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 12/20/2025 to 02/04/2026    Currency: USD
Printed: 02/22/2026 by complaints investigation

Date        Description                                              Amount     Balance
12/24/2025  Card purchase Corner Pharmacy Stubbsville GA              37.84      948.41
12/24/2025  Card purchase Lakeview Grocery Stubbsville GA             88.63    1,037.04
12/30/2025  Card purchase Ridgeway Fuel Stubbsville GA                46.06    1,083.10
12/31/2025  Card purchase Lakeview Grocery Stubbsville GA             96.42    1,179.52
01/03/2026  Card purchase Lakeview Grocery Stubbsville GA            114.95    1,294.47
01/06/2026  Card purchase Brookside Pet Food Stubbsville GA           51.21    1,345.68
01/09/2026  Payment received - thank you                            -168.63    1,177.05
01/15/2026  Card purchase Harbor Fresh Market Stubbsville GA         137.37    1,314.42
01/18/2026  Card purchase Lakeview Grocery Stubbsville GA            139.18    1,453.60
01/21/2026  Card purchase Brookside Pet Food Stubbsville GA           64.19    1,517.79
01/23/2026  Card purchase Ridgeway Fuel Stubbsville GA                60.43    1,578.22
01/24/2026  Card purchase Brookside Pet Food Stubbsville GA           55.79    1,634.01
01/28/2026  Card purchase Elm Avenue Bakery Stubbsville GA            21.49    1,655.50
02/04/2026  Card purchase Brookside Pet Food Stubbsville GA           46.54    1,702.04
02/04/2026  Payment received - thank you                            -475.65    1,226.39

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["CFPB-CC-004"]}`

## b-code-r3train-0269 (complaint_us, layout email, noise correction, name_variant, quoted_thread, tone)

```text
=== Document 1 of 5: Email, 07/14/2026, Complaints mailbox ===
From: Rhea Ashgrove-Test <rhea.ashgrovetest@example.com>
To: complaints@sampleton.example.com
Date: July 14, 2026
Subject: Problem with my auto lease

This is about my auto lease with Sampleton Motor Credit. (loan account ending 8872) My car loan shows late payments I didn't make.

My paid off auto loan still shows a balance. When I raised this, your staff said someone would call me back the same day. On top of that, the dealer changed my interest rate after I signed.

I was denied even though I was preapproved. This is the main reason I got in touch. A different person then told me I should wait for my next statement. I ended up having to delay paying my rent.

I want this put right, and quickly. Please explain your decision to me in writing.

Kind regards,
Rhea Ashgrove-Test

=== Document 2 of 5: Call note, July 19, 2026, Call center system ===
CALL NOTE | outbound | agent: Cyrus Dummer | caller: Ms. Ashgrove-Test | July 19, 2026 11:34
- Outbound call to customer about the open complaint.
- Identity verified.
- Complaint logged under reference CMP-2026-420921.
- Customer frustrated at having to call again; call back offered.
- Talked the customer through the complaints process.
- Customer asked how long the review will take; explained we will write with an update.
- Advised that the customer relations team is reviewing the complaint.

=== Document 3 of 5: Email, 07/22/2026, Complaints mailbox ===
From: Rhea Ashgrove-Test <rhea.ashgrovetest@example.com>
To: complaints@sampleton.example.com
Date: July 22, 2026
Subject: Re: my complaint

This is a follow-up, as the problem is still there. Sorry, I gave the wrong number before: my loan account number actually ends in 8827, not 8872.

I have better things to do than argue about this.

Regards,
Rhea Ashgrove-Test

=== Document 4 of 5: Email (outbound), July 30, 2026, Customer relations ===
From: Customer Relations <customer.relations@sampleton.example.com>
To: rhea.ashgrovetest@example.com
Date: 07/30/2026
Subject: Your complaint

Dear Rhea Ashgrove-Test,

Thank you for contacting us on July 14, 2026 about your loan. We have passed your complaint to our customer relations team under reference CMP-2026-420921. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. If anything changes in the meantime, please tell us.

Yours sincerely,
Cyrus Dummer
Customer Relations
Sampleton Motor Credit

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 5 of 5: Email, 08/03/2026, Complaints mailbox ===
From: Rhea Ashgrove-Test <rhea.ashgrovetest@example.com>
To: complaints@sampleton.example.com
Date: August 3, 2026
Subject: Follow-up

I have had no proper answer since July 22, 2026, so I am writing again. Honestly, I expected better from you.

Kind regards,
Rhea Ashgrove-Test

On 07/30/2026, Customer Relations wrote:
> From: Customer Relations <customer.relations@sampleton.example.com>
> To: rhea.ashgrovetest@example.com
> Date: 07/30/2026
> Subject: Your complaint
>
> Dear Rhea Ashgrove-Test,
>
> Thank you for contacting us on July 14, 2026 about your loan. We have passed your complaint to our customer relations team under reference CMP-2026-420921. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.
>
> We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. If anything changes in the meantime, please tell us.
>
> Yours sincerely,
> Cyrus Dummer
> Customer Relations
> Sampleton Motor Credit
>
> This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.
```

Gold: `{"code": ["CFPB-VL-005", "CFPB-VL-004"]}`

## b-code-r3train-1162 (complaint_us, layout letter, noise changed_request, quoted_thread)

```text
=== Document 1 of 5: Letter (scanned), 04/01/2026, Post room ===
Nia Templeby
9294 Synthetic Road
Placeholder Springs, CO 00032

March 29, 2026

Complaints Department
Sampleton National Bank

To whom it may concern,

I am writing about my store credit card. The card number ends in 8969.

I called your customer service line on 03/15/2026. They said it was being looked into. The free score on my card account won't update. They won't tell me which score they used. Please treat this as the main reason for my complaint.

A different person then told me someone would call me back the same day. Also, the sign-up bonus was never credited. They didn't honor the balance transfer promo.

I use this card for most of my day-to-day spending. Please explain your decision to me in writing.

Sincerely,
Nia Templeby

=== Document 2 of 5: Email, April 7, 2026, Complaints mailbox ===
From: Nia Templeby <nia.templeby@example.net>
To: complaints@sampleton.example.com
Date: 04/07/2026
Subject: Complaint - still waiting

I have had no proper answer since March 29, 2026, so I am writing again. I kept a log of my calls to you.

Best,
Nia Templeby
(719) 555-0172

=== Document 3 of 5: Email, April 16, 2026, Complaints mailbox ===
From: Nia Templeby <nia.templeby@example.net>
To: complaints@sampleton.example.com
Date: 04/16/2026
Subject: Follow-up

Sorry to write again, but this is still not fixed. Evenings are the easiest time to reach me by phone.

I am changing my request. Instead of asking for a written explanation of your decision, I now want the payment released.

Thanks,
Nia Templeby

On April 7, 2026, Nia Templeby wrote:
> From: Nia Templeby <nia.templeby@example.net>
> To: complaints@sampleton.example.com
> Date: 04/07/2026
> Subject: Complaint - still waiting
>
> I have had no proper answer since March 29, 2026, so I am writing again. I kept a log of my calls to you.
>
> Best,
> Nia Templeby
> (719) 555-0172

=== Document 4 of 5: Letter (scanned), 05/01/2026, Post room ===
Nia Templeby
9294 Synthetic Road
Placeholder Springs, CO 00032

04/25/2026

Complaints Department
Sampleton National Bank

To whom it may concern,

I am following up because this is still not resolved.

Regards,
Nia Templeby

=== Document 5 of 5: Activity extract (internal), 04/25/2026, Card account system ===
CARD ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 01/15/2026 to 03/03/2026    Currency: USD
Printed: 04/25/2026 by complaints investigation

Date        Description                                              Amount     Balance
01/18/2026  Card purchase Harbor Fresh Market Placeholder Spring     134.42    1,807.95
01/21/2026  Card purchase Elm Avenue Bakery Placeholder Springs       27.70    1,835.65
01/29/2026  Card purchase Ridgeway Fuel Placeholder Springs CO        29.20    1,864.85
02/01/2026  Card purchase Elm Avenue Bakery Placeholder Springs        7.38    1,872.23
02/04/2026  Payment received - thank you                            -784.18    1,088.05
02/09/2026  Card purchase Elm Avenue Bakery Placeholder Springs       24.72    1,112.77
02/12/2026  Card purchase Elm Avenue Bakery Placeholder Springs       15.65    1,128.42
02/17/2026  Card purchase Harbor Fresh Market Placeholder Spring     114.85    1,243.27
02/18/2026  Card purchase Harbor Fresh Market Placeholder Spring      72.30    1,315.57
02/19/2026  Card purchase Harbor Fresh Market Placeholder Spring      75.27    1,390.84
02/19/2026  Card purchase Elm Avenue Bakery Placeholder Springs        5.01    1,395.85
02/20/2026  Card purchase Summit Hardware Placeholder Springs CO      65.09    1,460.94
02/21/2026  Card purchase Ridgeway Fuel Placeholder Springs CO        37.65    1,498.59
02/23/2026  Card purchase Lakeview Grocery Placeholder Springs C     171.68    1,670.27
03/01/2026  Card purchase Ridgeway Fuel Placeholder Springs CO        60.33    1,730.60
03/02/2026  Card purchase Ridgeway Fuel Placeholder Springs CO        44.16    1,774.76
03/03/2026  Payment received - thank you                            -640.62    1,134.14

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["CFPB-CC-015", "CFPB-CC-009"]}`

## b-code-r3val-0101 (complaint_uk, layout email, noise correction, name_variant, quoted_thread, tone)

```text
=== Document 1 of 5: Email, 24 Mar 2026, Complaints mailbox ===
From: Mara Pseudon <mara48@example.org>
To: complaints@demoshire.example.com
Date: 24 Mar 2026
Subject: Complaint about my account

This is about my motor policy with Demoshire Insurance Services. My policy number ends 1771. I phoned you on 20/03/2026 and was told it was a system error that would be fixed.

They're refusing to cover the damage. They've declined my claim on a technicality. The next time I called, I was told there was nothing they could do.

I've had no courtesy car despite being promised one. My car has been at the garage for weeks waiting on the insurer. The premium is way out of line for what I get.

New customers get a better deal than me. Of everything here, this is the main reason I am unhappy.

It meant I had to leave work early twice to deal with this. If this is not sorted out I will take it further. I want my claim reconsidered.

Regards,
Mara Pseudon

=== Document 2 of 5: Email (outbound), 29 Mar 2026, Customer relations ===
From: Customer Relations <customer.relations@demoshire.example.com>
To: mara48@example.org
Date: 29/03/2026
Subject: Your complaint

Dear Ms Pseudon,

Thank you for contacting us on 24 Mar 2026 about your policy. We have logged your complaint under reference CR/2545561.

A member of our customer relations team, Gus Specimen, is now handling your complaint. We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

We aim to resolve complaints as quickly as we can and will keep you updated on our progress. You can call us on 0808 157 0615 between 8am and 8pm, Monday to Saturday. We may need to contact you for more information, and we may ask to see copies of letters or policy documents you hold. If anything changes in the meantime, please tell us.

We have attached a leaflet that explains how we handle complaints.

Yours sincerely,
Gus Specimen
Customer Relations
Demoshire Insurance Services

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 5: Call note, 2 Apr 2026, Contact centre system ===
CALL NOTE | outbound | agent: Gus Specimen | caller: M. Pseudon | 2 Apr 2026 18:46
- Outbound call to customer about the open complaint.
- Identity verified.
- Confirmed contact preferences: email.
- Customer became upset; agreed to call back the next day.
- Advised customer we will write within the usual timescale.

=== Document 4 of 5: Case note (internal), 05/04/2026, Case management system ===
Case note added 05/04/2026 by Gus Specimen (complaints handler).
Internal note, not customer facing.
Next update to the customer due in five working days.
Requested the policy file and the sales call recording.
Vulnerability check completed; no support needs recorded.

=== Document 5 of 5: Email, 09/04/2026, Complaints mailbox ===
From: Mara Pseudon <mara48@example.org>
To: complaints@demoshire.example.com
Date: 09/04/2026
Subject: Re: my complaint

I have had no proper answer since 24/03/2026, so I am writing again. Sorry, I gave the wrong number before: my policy number actually ends in 1717, not 1771. My sister is helping me write this. If you need to call me, the best time is after six in the evening.

I have kept copies of everything, including screenshots. I am really stressed about this and it has kept me up at night.

Kind regards,
Mara Pseudon
07700 900325

On 29/03/2026, Customer Relations wrote:
> From: Customer Relations <customer.relations@demoshire.example.com>
> To: mara48@example.org
> Date: 29/03/2026
> Subject: Your complaint
>
> Dear Ms Pseudon,
>
> Thank you for contacting us on 24 Mar 2026 about your policy. We have logged your complaint under reference CR/2545561.
>
> A member of our customer relations team, Gus Specimen, is now handling your complaint. We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.
>
> We aim to resolve complaints as quickly as we can and will keep you updated on our progress. You can call us on 0808 157 0615 between 8am and 8pm, Monday to Saturday. We may need to contact you for more information, and we may ask to see copies of letters or policy documents you hold. If anything changes in the meantime, please tell us.
>
> We have attached a leaflet that explains how we handle complaints.
>
> Yours sincerely,
> Gus Specimen
> Customer Relations
> Demoshire Insurance Services
>
> This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.
```

Gold: `{"code": ["FCA-MOT-03", "FCA-MOT-02", "FCA-MOT-01"]}`

## b-code-r3train-1868 (peril, layout classic, noise broken_alignment, duplicate_attachment, thousands)

```text
=== Document 1 of 5: Broker covering email, 05/14/2026, submissions inbox ===
From: Cleo Testwood <ctestwood@keystonerow.example.com>
To: submissions@example.com
Date: 05/14/2026
Subject: New business submission - Quillfeather Logistics Co. - eff 07/01/2026

Hi Ines,

Please find attached our new business submission for Quillfeather Logistics Co., which operates regional warehousing and third-party logistics from 21 locations, including the head office.

Lines requested: Commercial Property (special form) and Network Security and Privacy
Proposed effective date: 07/01/2026
Requesting a loss limit of $97,700,000.00 per occurrence, all perils, with flood and earthquake in the annual aggregate at the same figure.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- Cyber: revenue $1,103,050,000.00; about 25,000 customer records; no cyber incidents in the last five years.

Risk details:
- Locs 5 and 16 were acquired in 2025 and are included in the schedule.
- Multi-factor authentication is on email and remote access.
- All staff take phishing training every year.
- Offline backups are tested every quarter.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The insured is open to a site visit by your loss control team.

Thanks,
Cleo Testwood
Keystone Row Insurance Services, Inc.
(808) 555-0112

=== Document 2 of 5: Schedule of values, 05/14/2026, email attachment ===
Schedule of Values: Quillfeather Logistics Co.
Values in USD 000s (thousands)

Loc # | Street Address                                 | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building | Contents | Business Income | Total TIV
------+------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+----------+----------+-----------------+----------
001 | 5933 Demo Drive, Exampleport, WA 00063 | ISO 3 - Non-Combustible | Distribution Center | 2001 | 1 | Yes | 9,279 | 3,540 | 1,842 | 14,661
002 | 6239 Trial Parkway, Testville, TX 00092 | Fire Resistive | Distribution Center | 1985 | 1 | Partial | 9,877 | 12,441 | 1,669 | 23,987
003 | 927 Demo Drive, Exampleport, WA 00087 | Metal Building | Warehouse | 1978 | 1 | Yes | 6,884 | 9,694 | 2,517 | 19,095
004   | 1644 Fixture Way, Testville, TX 00082          | Masonry Non-Combustible | Warehouse           | 1964       | 1       | Partial     | 9,454    | 4,409    | 1,747           | 15,610   
005 | 5518 Fixture Way, Stubbsville, GA 00046 | Joisted Masonry | Warehouse | 1960 | 1 | No | 3,715 | 2,553 | 1,117 | 7,385
006   | 7221 Fixture Way, Testville, TX 00023          | Metal Building          | Warehouse           | 2005       | 1       | Yes         | 9,370    | 7,169    | 3,318           | 19,857   
007   | 4141 Test Court, Stubbsville, GA 00083         | Fire Resistive          | Distribution Center | 1999       | 2       | Partial     | 24,599   | 23,273   | 2,976           | 50,848   
008 | 9570 Synthetic Road, Stubbsville, GA 00061 | Non-Combustible | Distribution Center | 2001 | 1 | Partial | 10,214 | 14,577 | 3,454 | 28,245
009   | 6053 Placeholder Avenue, Stubbsville, GA 00061 | Masonry                 | Office              | 1993       | 2       | Partial     | 1,742    | 402      | 0               | 2,144    
010 | 3366 Trial Parkway, Stubbsville, GA 00066 | Non-Combustible | Warehouse | 1966 | 2 | Yes | 36,215 | 43,767 | 7,593 | 87,575
011 | 9317 Demo Drive, Testville, TX 00060 | ISO 6 - Fire Resistive | Distribution Center | 1932 | 1 | No | 7,505 | 7,978 | 1,363 | 16,846
012 | 849 Demo Drive, Testville, TX 00098 | Tilt-up Concrete | Distribution Center | 1994 | 1 | Yes | 9,780 | 10,022 | 1,283 | 21,085
013   | 6485 Stub Close, Stubbsville, GA 00044         | Masonry Non-Combustible | Warehouse           | 1999       | 1       | Partial     | 2,775    | 1,696    | 924             | 5,395    
014 | 6692 Fixture Way, Exampleport, WA 00013 | Masonry Non-Combustible | Distribution Center | 1999 | 1 | Yes | 12,783 | 11,291 | 1,328 | 25,402
015 | 2403 Synthetic Road, Stubbsville, GA 00006 | Fire Resistive | Distribution Center | 1959 |  | Partial | 9,209 | 6,093 | 1,516 | 16,818
016 | 2436 Placeholder Avenue, Testville, TX 00042 | Modified Fire Resistive | Distribution Center | 2011 | 1 | No | 8,132 | 10,928 | 2,063 | 21,123
017   | 4256 Stub Close, Exampleport, WA 00033         | Fire Resistive          | Distribution Center | 1997       | 1       | Yes         | 15,565   | 9,540    | 3,977           | 29,082   
018   | 5791 Demo Drive, Testville, TX 00012           | ISO 3 - Non-Combustible | Distribution Center | 1993       | 1       | Partial     | 24,964   | 36,486   | 2,904           | 64,354   
019 | 6124 Dummy Terrace, Testville, TX 00021 | ISO 6 - Fire Resistive | Warehouse | 1938 | 2 | Partial | 14,279 | 20,365 | 2,864 | 37,508
020   | 4117 Trial Parkway, Stubbsville, GA 00013      | Metal Building          | Warehouse           | 2016       |         | Yes         | 11,699   | 3,518    | 3,422           | 18,639   
021   | 7956 Fixture Way, Testville, TX 00086          | Masonry                 | Distribution Center | 2006       | 1       | Yes         | 23,459   | 29,104   | 2,430           | 54,993   
      | TOTAL                                          |                         |                     |            |         |             | 261,499  | 268,846  | 50,307          | 580,652  

Values per insured; not appraised.

=== Document 3 of 5: Commercial Property loss run, 04/28/2026, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Quillfeather Logistics Co.
Policy: CP5091196   Terms: 07/01/2023 to 07/01/2026
Valued as of: 04/28/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2023-2024 | 8      | 725,001.78 | 11,698.00 | 736,699.78
2024-2025 | 5      | 99,453.75  | 22,784.99 | 122,238.74
2025-2026 | 3      | 318,721.13 | 0.00      | 318,721.13

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                  | Status   | Paid       | Reserve   | Incurred  
----------+-----------+--------------+----------------------------------------------+----------+------------+-----------+-----------
PR-153982 | 2023-2024 | 03/27/2024   | Arson - fire set at rear door overnight      | Closed   | 355,455.00 | 0.00      | 355,455.00
PR-191846 | 2023-2024 | 04/07/2024   | Broken fitting on domestic water line        | Closed   | 111,039.00 | 0.00      | 111,039.00
PR-206912 | 2025-2026 | 04/13/2026   | Rooftop HVAC condensate line overflow        | Closed   | 8,333.00   | 0.00      | 8,333.00  
PR-257237 | 2024-2025 | 04/23/2025   | Ponding water leaked through roof seams      | Closed   | 14,659.00  | 0.00      | 14,659.00 
PR-298951 | 2023-2024 | 02/28/2024   | Toilet supply line failed overnight          | Closed   | 16,925.67  | 0.00      | 16,925.67 
PR-336663 | 2023-2024 | 01/11/2024   | Gutters and canopy torn down by ice          | Closed   | 65,260.00  | 0.00      | 65,260.00 
PR-410727 | 2024-2025 | 11/04/2024   | Burst pipe in ceiling, stock wet             | Closed   | 26,069.00  | 0.00      | 26,069.00 
PR-413652 | 2024-2025 | 12/28/2024   | Canopy collapse under ice and snow           | Reopened | 37,038.75  | 22,784.99 | 59,823.74 
PR-538909 | 2023-2024 | 09/10/2023   | Vandalism - fence cut and trailers tagged    | Closed   | 56,320.19  | 0.00      | 56,320.19 
PR-547419 | 2025-2026 | 12/18/2025   | Frozen pipes during cold snap                | Closed   | 250,576.78 | 0.00      | 250,576.78
PR-591364 | 2023-2024 | 02/26/2024   | Smoke damage from fire at neighboring unit   | Closed   | 4,106.00   | 0.00      | 4,106.00  
PR-773880 | 2023-2024 | 09/11/2023   | Suspected arson at rear loading dock         | Closed   | 50,392.92  | 0.00      | 50,392.92 
PR-799499 | 2024-2025 | 10/14/2024   | Rooftop HVAC condensate line overflow        | Closed   | 10,990.00  | 0.00      | 10,990.00 
PR-801852 | 2024-2025 | 09/06/2024   | Electrical arcing in main distribution panel | Closed   | 10,697.00  | 0.00      | 10,697.00 
PR-849095 | 2023-2024 | 06/23/2024   | Hail damage to roof and HVAC units           | Reopened | 65,503.00  | 11,698.00 | 77,201.00 
PR-879452 | 2025-2026 | 07/24/2025   | Straight-line winds tore off roof edge       | Closed   | 59,811.35  | 0.00      | 59,811.35 

Claims: 16   Total paid: 1,143,176.66   Total reserve: 34,482.99

=== Document 4 of 5: Prior coverage summary, 05/14/2026, broker ===
Line                | Carrier                        | Expiring term from | Limit           | Premium      
--------------------+--------------------------------+--------------------+-----------------+--------------
Commercial Property | Sample Indemnity Company       | 07/01/2025         | $580,700,000.00 | $1,510,800.00
Cyber               | Testbridge Specialty Insurance | 07/01/2025         | $1,000,000      | $16,400.00

=== Document 5 of 5: Commercial Property loss run, 04/28/2026, email attachment (duplicate) ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Quillfeather Logistics Co.
Policy: CP5091196   Terms: 07/01/2023 to 07/01/2026
Valued as of: 04/28/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2023-2024 | 8      | 725,001.78 | 11,698.00 | 736,699.78
2024-2025 | 5      | 99,453.75  | 22,784.99 | 122,238.74
2025-2026 | 3      | 318,721.13 | 0.00      | 318,721.13

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                  | Status   | Paid       | Reserve   | Incurred  
----------+-----------+--------------+----------------------------------------------+----------+------------+-----------+-----------
PR-153982 | 2023-2024 | 03/27/2024   | Arson - fire set at rear door overnight      | Closed   | 355,455.00 | 0.00      | 355,455.00
PR-191846 | 2023-2024 | 04/07/2024   | Broken fitting on domestic water line        | Closed   | 111,039.00 | 0.00      | 111,039.00
PR-206912 | 2025-2026 | 04/13/2026   | Rooftop HVAC condensate line overflow        | Closed   | 8,333.00   | 0.00      | 8,333.00  
PR-257237 | 2024-2025 | 04/23/2025   | Ponding water leaked through roof seams      | Closed   | 14,659.00  | 0.00      | 14,659.00 
PR-298951 | 2023-2024 | 02/28/2024   | Toilet supply line failed overnight          | Closed   | 16,925.67  | 0.00      | 16,925.67 
PR-336663 | 2023-2024 | 01/11/2024   | Gutters and canopy torn down by ice          | Closed   | 65,260.00  | 0.00      | 65,260.00 
PR-410727 | 2024-2025 | 11/04/2024   | Burst pipe in ceiling, stock wet             | Closed   | 26,069.00  | 0.00      | 26,069.00 
PR-413652 | 2024-2025 | 12/28/2024   | Canopy collapse under ice and snow           | Reopened | 37,038.75  | 22,784.99 | 59,823.74 
PR-538909 | 2023-2024 | 09/10/2023   | Vandalism - fence cut and trailers tagged    | Closed   | 56,320.19  | 0.00      | 56,320.19 
PR-547419 | 2025-2026 | 12/18/2025   | Frozen pipes during cold snap                | Closed   | 250,576.78 | 0.00      | 250,576.78
PR-591364 | 2023-2024 | 02/26/2024   | Smoke damage from fire at neighboring unit   | Closed   | 4,106.00   | 0.00      | 4,106.00  
PR-773880 | 2023-2024 | 09/11/2023   | Suspected arson at rear loading dock         | Closed   | 50,392.92  | 0.00      | 50,392.92 
PR-799499 | 2024-2025 | 10/14/2024   | Rooftop HVAC condensate line overflow        | Closed   | 10,990.00  | 0.00      | 10,990.00 
PR-801852 | 2024-2025 | 09/06/2024   | Electrical arcing in main distribution panel | Closed   | 10,697.00  | 0.00      | 10,697.00 
PR-849095 | 2023-2024 | 06/23/2024   | Hail damage to roof and HVAC units           | Reopened | 65,503.00  | 11,698.00 | 77,201.00 
PR-879452 | 2025-2026 | 07/24/2025   | Straight-line winds tore off roof edge       | Closed   | 59,811.35  | 0.00      | 59,811.35 

Claims: 16   Total paid: 1,143,176.66   Total reserve: 34,482.99
```

Gold: `{"code": ["PRL-CRM-06", "PRL-EQB-02", "PRL-FIR-04", "PRL-FIR-06", "PRL-WTH-01", "PRL-WTH-04", "PRL-WTH-06", "PRL-WTH-08", "PRL-WTR-01", "PRL-WTR-02", "PRL-WTR-03"]}`

## b-code-r3train-0256 (peril, layout abbrev, noise broken_alignment, ocr, revaluation)

```text
=== Document 1 of 5: Broker covering email, 2026-06-28, submissions inbox ===
From: Cleo Fixtureson <cfixtureson@northgaterisk.example.com>
To: submissions@example.com
Date: 2026-06-28
Subject: New business submission - Sandboxer Restaurants Co. - eff 2026-09-01

Hi Hana,

Please find attached our new business submission for Sandboxer Restaurants Co., which operates a group of casual dining restaurants from 14 locations, including a commissary kitchen and a central warehouse.

Lines requested: Commercial Property
Proposed effective date: 2026-09-01
Requesting a loss limit of $21,900,000.00 per occurrence, all perils, with flood and earthquake in the annual aggregate at the same figure.
The commercial auto and general liability stay with the incumbent and are not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- All 14 locations have central station fire alarms; burglar alarms at the operating sites.
- Flood zone determinations show every location in zone X.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Let me know if you need anything else.

Thanks,
Cleo Fixtureson
Northgate Risk Partners
(919) 555-0146

=== Document 2 of 5: Schedule of values, 2026-06-28, email attachment ===
STATEMENT OF VALUES - Sandboxer Restaurants Co.
Values in USD

Loc | Address                                    | Const                   | Occ             | Yr   | Stry | Spr     | Bldg       | BPP        | BI/EE      | TIV       
----+--------------------------------------------+-------------------------+-----------------+------+------+---------+------------+------------+------------+-----------
1   | 7123 Test Court, Exampleport, WA 00041     | Joisted Masonry         | Restaurant      | 1991 |      | None    | 3,165,000  | 906,000    | 529,000    | 4,600,000 
2   | 7201 Trial Parkway, Exampleport, WA 00029  | ISO 6 - Fire Resistive  | Restaurant      | 1965 | 2    | 100%    | 5,075,000  | 1,921,000  | 2,005,000  | 9,001,000 
3 | 1649 Example Street, Exampleport, WA 00095 | Frame | Restaurant | 1964 | 1 |  | 2,647,000 | 623,000 | 658,000 | 3,928,000
4 | 7014 Fixture Way, Exampleport, WA 00001 | Fire Resistive | Restaurant | 1942 | 1 | 100% | 2,883,000 | 1,234,000 | 645,000 | 4,762,000
5   | 4571 Mock Boulevard, Exampleport, WA 00049 | Tilt-up Concrete        | Restaurant      | 1992 | 1    | Partial | 2,863,000  | 830,000    | 920,000    | 4,613,000 
6   | 4130 Test Court, Exampleport, WA 00021     | Fire Resistive          | Food Processing | 2021 | 1    | Partial | 3,588,000  | 3,405,000  | 156,000    | 7,149,000 
7   | 2208 Mock Boulevard, Exampleport, WA 00058 | Metal Building          | Restaurant      |      | 1    | None    | 1,756,000  | 753,000    | 585,000    | 3,094,000 
8   | 4505 Sample Lane, Exampleport, WA 00071    | Masonry Non-Combustible | Warehouse       | 1944 | 1    | 100%    | 4,664,000  | 2,531,000  | 346,000    | 7,541,000 
9   | 245 Sample Lane, Exampleport, WA 00082     | Non-Combustible         | Restaurant      | 2018 | 1    | None    | 3,034,000  | 1,130,000  | 1,084,000  | 5,248,000 
10  | 1650 Sample Lane, Exampleport, WA 00071    | Tilt-up Concrete        | Restaurant      | 1992 | 2    | Partial | 4,719,000  | 2,202,000  | 1,563,000  | 8,484,000 
11 | 3217 Demo Drive, Exampleport, WA 00006 | ISO 6 - Fire Resistive | Restaurant | 1954 | 1 | Partial | 3,715,000 | 1,781,000 | 1,472,000 | 6,968,000
12  | 6177 Sample Lane, Exampleport, WA 00034    | ISO 3 - Non-Combustible | Restaurant      | 1977 | 1    | 100%    | 2,039,000  | 827,000    | 498,000    | 3,364,000 
13  | 3312 Dummy Terrace, Exampleport, WA 00024  | Joisted Masonry         | Restaurant      | 1976 | 1    |         | 2,104,000  | 746,000    | 478,000    | 3,328,000 
14  | 8514 Trial Parkway, Exampleport, WA 00073  | ISO 6 - Fire Resistive  | Restaurant      | 1964 | 1    | 100%    | 2,280,000  | 1,135,000  | 443,000    | 3,858,000 
    | TOTAL                                      |                         |                 |      |      |         | 44,532,000 | 20,024,000 | 11,382,000 | 75,938,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, 2026-05-30, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PR`OPERTY
Named insured: Sandboxer Restaurants Co.
Policy: CP8804716   Terms: 2021-09-01 to 2026-09-01
Valued as of: 2026-05-30

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------------+----------+-----------
2021-2022 | 5      | 143,`202.27 | 9,091.35 | 152,293.62
2022-2023 | 2   '   | 42,795.87  | 0.00     | 42,795.87 
2023-2O24 | 3      | 261.006.78 | 0.00      | 261,0O6.78
2024-2025 | 2      | 28,354.00  | 0.00     | 28,354.00 
2025-2026 | 1      | 13,387.00  | 0.00     | 13,387.00 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                   | Status | Paid       | Reserve  | Incurred  
----------+-----------+--------------+---------------------------------------.--------+--------+------------+----------+-----------
PR-267883 | 2021-2022 | 2021-10-06   | Freezer compressor failed, spoilage           | CLOSED | 116,344.00 | 0.00     | 116,344.00
PR-287626 | 2022-2023 | 2023-06-17   | Vandalism - windows smashed overnight         | CLOSED | 5,872.87
  | 0.00     | 5,872.87  
PR-334892 | 2021-2022 | 2022-01-12 .  | Broken fitting on domestic water line         | CLOSED | 5,926.40   | 0.00     | 5,926.40  
PR-363401 | 2025-2026 | 2025-09-09   | Power surge damaged POS terminals and servers | CLOSED | 13,387.00  | 0.00     | 13,387.00 
PR-553619 | 2023-2024 | 2024-06-20   | Severe hail, roof cover replaced              | CLOSED | 203,593.78 | 0.00     | 203,593.78
PR-615121 | 2024-2025 | 2025-03-03   | Floor drain backup                            | CLOSED | 14,347.00  | 0.00     | 14,347.00 
PR-632834 | 2023-2024 | 2024-05-06   | Hail damage to rooftop condenser fins         | CLOSED | 12,714.00  | 0.00     | 12,714.00 
PR-650667 | 2024-2025 | 2025-06-30    | Power surge damaged POS terminals and servers | CLOSED | 14,007.00  | 0.00     | 14,007.00 
PR-689063 | 2021-2022 | 2021-11-20  
| Burst pipe in ceiling, stock wet              | REOPEN | 14,842.85  | 8,895.35 | 23,738.20 
PR-690577 | 2021-2022 | 2022-02-12   | Walk-in cooler failed, product discarded      | CLOSED | 5,482.02   | 0.00     | 5,482.02  
PR-712146 | 2023-2024 | 2024-03-12   | Smoke from adjoining tenant fire              | CLOSED | 44,699.00  | 0.00     | 44,699.00 
PR-920749 | 2022-2023 | 2023-06-30   | Dumpster fire set against rear wall        .   | CLOSED | 36,923.00  | 0.00     | 36,923.00 
PR-963461 | 2021-2022 | 2022-01-06   | Vandalism - graffiti and broken windows       | REOPEN | 607.00      | 196.00   | 803.00    

Claims:. 13   Total paid: 488,745.92   Total reserve: 9,091.35

=== Document 4 of 5: Prior coverage summary, 2026-06-28, broker ===
Line                | Carrier                        | Expiring term from | Limit                   | Premium    
--------------------+--------------------------------+--------------------+-------------------------+------------
Commercial Auto     | Example Mutual Insurance Co.   | 2025-09-01         | $1,000,000 CSL          | $9,600.00  
Commercial Property | Mockingbird Assurance Co.      | 2025-09-01         | $75,900,000.00          | $265,600.00
General Liability   | Testbridge Specialty Insurance | 2025-09-01         | $1,000,000 / $2,000,000 | $278,600.00

=== Document 5 of 5: Commercial Property loss run (updated valuation), 2026-07-08, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Sandboxer Restaurants Co.
Policy: CP8804716   Terms: 2021-09-01 to 2026-09-01
Valued as of: 2026-07-08

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 5      | 143,202.27 | 14,188.35 | 157,390.62
2022-2023 | 2      | 42,795.87  | 0.00      | 42,795.87 
2023-2024 | 3      | 261,006.78 | 0.00      | 261,006.78
2024-2025 | 2      | 28,354.00  | 0.00      | 28,354.00 
2025-2026 | 1      | 13,387.00  | 0.00      | 13,387.00 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                   | Status | Paid       | Reserve  | Incurred  
----------+-----------+--------------+-----------------------------------------------+--------+------------+----------+-----------
PR-267883 | 2021-2022 | 2021-10-06   | Freezer compressor failed, spoilage           | CLOSED | 116,344.00 | 0.00     | 116,344.00
PR-287626 | 2022-2023 | 2023-06-17   | Vandalism - windows smashed overnight         | CLOSED | 5,872.87   | 0.00     | 5,872.87  
PR-334892 | 2021-2022 | 2022-01-12   | Broken fitting on domestic water line         | CLOSED | 5,926.40   | 0.00     | 5,926.40  
PR-363401 | 2025-2026 | 2025-09-09   | Power surge damaged POS terminals and servers | CLOSED | 13,387.00  | 0.00     | 13,387.00 
PR-553619 | 2023-2024 | 2024-06-20   | Severe hail, roof cover replaced              | CLOSED | 203,593.78 | 0.00     | 203,593.78
PR-615121 | 2024-2025 | 2025-03-03   | Floor drain backup                            | CLOSED | 14,347.00  | 0.00     | 14,347.00 
PR-632834 | 2023-2024 | 2024-05-06   | Hail damage to rooftop condenser fins         | CLOSED | 12,714.00  | 0.00     | 12,714.00 
PR-650667 | 2024-2025 | 2025-06-30   | Power surge damaged POS terminals and servers | CLOSED | 14,007.00  | 0.00     | 14,007.00 
PR-689063 | 2021-2022 | 2021-11-20   | Burst pipe in ceiling, stock wet              | REOPEN | 14,842.85  | 8,895.35 | 23,738.20 
PR-690577 | 2021-2022 | 2022-02-12   | Walk-in cooler failed, product discarded      | REOPEN | 5,482.02   | 5,097.00 | 10,579.02 
PR-712146 | 2023-2024 | 2024-03-12   | Smoke from adjoining tenant fire              | CLOSED | 44,699.00  | 0.00     | 44,699.00 
PR-920749 | 2022-2023 | 2023-06-30   | Dumpster fire set against rear wall           | CLOSED | 36,923.00  | 0.00     | 36,923.00 
PR-963461 | 2021-2022 | 2022-01-06   | Vandalism - graffiti and broken windows       | REOPEN | 607.00     | 196.00   | 803.00    

Claims: 13   Total paid: 488,745.92   Total reserve: 14,188.35
```

Gold: `{"code": ["PRL-CRM-06", "PRL-EQB-04", "PRL-EQB-05", "PRL-FIR-04", "PRL-FIR-06", "PRL-WTH-04", "PRL-WTR-01", "PRL-WTR-04"]}`
