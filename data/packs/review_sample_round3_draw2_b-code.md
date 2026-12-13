# Review sample, round 3 (generator 1.1.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 2. Verdicts are in data/REVIEW.md.

## b-code-r3train-0685 (complaint_uk, layout email, noise tone)

```text
=== Document 1 of 3: Email, 2026-02-07, Complaints mailbox ===
From: Elio Quillfeather <elio95@example.net>
To: complaints@exampleford.example.com
Date: 2026-02-07
Subject: Complaint

I am writing about my buildings and contents policy. My policy number ends 3518. I found out on 16 Jan 2026, when I looked at my policy documents. They didn't update my address when I moved.

When I raised this, your staff said it would be sorted within five working days. The broker filled in the form wrongly for me. I was never asked about the extension.

When I raised this, your staff said there was nothing they could do. Because of this I had to delay paying my rent. I have renewed this policy every year without a claim until now. This is the third time I have had to chase this and frankly I am running out of patience.

Please fix this and tell me when it is done.

Kind regards,
Elio Quillfeather

=== Document 2 of 3: Holding reply letter (copy), 14 Feb 2026, Correspondence system ===
Exampleford Bank plc
Customer Relations

12/02/2026

Dear Mx Quillfeather,

Thank you for contacting us on 7 Feb 2026 about your account. We have logged your complaint under reference CR/3847963. A member of our customer relations team, Femi Mockridge, is now handling your complaint.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

We aim to resolve complaints as quickly as we can and will keep you updated on our progress. You can call us on 0808 157 0156 between 8am and 8pm, Monday to Saturday. If you need us to write to you in a different way, for example in large print, please let us know.

Yours sincerely,
Femi Mockridge
Customer Relations
Exampleford Bank plc

=== Document 3 of 3: Email, 17/02/2026, Complaints mailbox ===
From: Elio Quillfeather <elio95@example.net>
To: complaints@exampleford.example.com
Date: 17/02/2026
Subject: Re: Your complaint

I have had no proper answer since 12/02/2026, so I am writing again. Also, they rejected my flood claim saying it was wear and tear.

They've applied an exclusion I was never told about. Because of this I had to spend most of a day on the phone.

The main reason for my complaint is that they rejected my flood claim saying it was wear and tear. I would appreciate a proper answer this time rather than a standard letter.

Best,
Elio Quillfeather
```

Gold: `{"code": ["FCA-BC-01", "FCA-BC-03", "FCA-BC-02"]}`

## b-code-r3train-1965 (peril, layout classic-fwd, noise broken_alignment, forwarded, ocr)

```text
=== Document 1 of 4: Broker covering email, 2026-08-15, submissions inbox ===
Please see the broker's submission below.

---------- Forwarded message ----------
From: Milo Sandboxer <milo.sandboxer@example.com>
Date: 2026-08-15

> From: Hana Trialby <hana.trialby@example.com>
> To: submissions@example.com
> Date: 2026-08-15
> Subject: New business submission - Samplefield Restaurants Corp. - eff 2026-10-01
>
> Hi Tova,
>
> Please find attached our new business submission for Samplefield Restaurants Corp., which operates a group of casual dining restaurants from 14 locations.
>
> Lines requested: Commercial Property (special form)
> Proposed effective date: 2026-10-01
> Requesting a blanket limit of $31,800,000.00 across all locations.
> The general liability stays with the incumbent and is not part of this submission.
>
> Risk details:
> - Hot work permit program and annual infrared electrical scans in place.
> - Electrical, plumbing and HVAC updated at most locations since 2010.
>
> Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
> Happy to set up a call with the CFO if helpful.
>
> Thanks,
> Hana Trialby
> Keystone Row Insurance Brokers LLC
> (808) 555-0175

=== Document 2 of 4: Schedule of values, 2026-08-15, email attachment ===
STATEMENT OF VALUES - Samplefield Restaurants Corp.
Values in USD

Loc # | Street Address                                    | Construction            | Occupancy  | Year Built | Stories | Sprinklered | Building    | Contents   | Business Income | Total TIV  
------+---------------------------------------------------+-------------------------+------------+------------+---------+-------------+-------------+------------+-----------------+------------
001   | 3206 Trial Parkway, Exampleport, WA 00085         | Non-Combustible         | Office     | 2016       | 2       | Yes         | 250,000     | $28,000    | 0               | 278,000    
002   | 7669 Example Street, Stubbsville, GA 00054        | Metal Building          | Restaurant | 1996       | 1       | Full        | 2,465,000   | $1,580,000 | 790,000         | 4,835,000  
003   | 5851 Example Street, Synthfield, IL 00051         | Metal Building          | Warehouse  | 1969       | 1       | P           | $1,137,000  | $321,000   | $374,000        | $1,832,000 
004 | 3146 Mock Boulevard, Sampleton, OH 00057 | ISO 2 - Joisted Masonry | Restaurant | 1994 | 1 | Partial | 3,201,000 | $879,000 | $98,000 | $4,178,000
005 | 6433 Demo Drive, Exampleport, WA 00057 | ISO 3 - Non-Combustible | Restaurant | 2016 | 1 | Full | $2,359,000 | $1,751,000 | 76,000 | $4,186,000
006 | 9566 Example Street, Exampleport, WA 00033 | Modified Fire Resistive | Restaurant | 2012 | 1 | P | $678,000 | 161,000 | 139,000 | 978,000
007 | 3922 Dummy Terrace, Placeholder Springs, CO 00009 | Tilt-up Concrete | Restaurant | 2017 | 1 | N | 250,000 | $90,000 | 0 | 340,000
008   | 3808 Dummy Terrace, Testville, TX 00008           | Fire Resistive          | Office     |            | 5       | Partial     | 279,000     | $170,000   | 35,000          | $484,000   
009 | 8353 Sample Lane, Synthfield, IL 00074 | Non-Combustible | Restaurant | 1994 | 1 | 100% | 729,000 | $388,000 | 84,000 | 1,201,000
010 | 9236 Trial Parkway, Demo Falls, MN 00015 | Tilt-up Concrete | Restaurant | 2009 | 1 | Partial | $445,000 | $354,000 | $113,000 | $912,000
011 | 2317 Demo Drive, Testville, TX 00034 | Frame | Office | 1970 | 1 | P | 448,000 | 140,000 | $54,000 | $642,000
012 | 5543 Demo Drive, Mockburg, PA 00002 | Modified Fire Resistive | Warehouse | 2011 | 1 |  | 1,425,000 | 849,000 | 163,000 | $2,437,000
013 | 7101 Placeholder Avenue, Sampleton, OH 00031 | Non-Combustible | Restaurant | 1979 | 1 | N | 3,179,000 | $2,225,000 | 1,088,000 | 6,492,000
014   | 166 Sample Lane, Demo Falls, MN 00036             | ISO 2 - Joisted Masonry | Restaurant | 2018       | 1       | Full        | $1,928,000  | 1,098,000  | $0              | $3,026,000 
 | TOTAL |  |  |  |  |  | $18,773,000 | 10,034,000 | 3,014,000 | $31,821,000

Business income is 12 months BI/EE.

=== Document 3 of 4: Commercial Property loss run, 2026-08-02, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Samplefield Restaurants Corp.
Policy: CP5604583   Terms: 2021-10-01 to 2026-10-01
Valued as of: 2026-08-02

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve   | Incurred 
----------+--------+-----------+-----------+----------
2021-2022 | 1      | 50,802.58 | 0.00      | 50,802.58
2022-2023 | 1      | 2,329.00  | 0.00      | 2,329.00 
2023-2024 | 0      | 0.00      | 0.00      | 0.00     
2024-2025 | 1      | 6,892.29  | 0.00      | 6,892.29 
2025-2026 | 1      | 6,606.00  | 53,701.00 | 60,307.00

CLAIM DETAIL
Claim No  | Terrn  '    | Date of Loss | Description                             | Status | Paid       | Reserve | Incurred  
----------+-----------+--------------+-----------------------------------------+--------+------------+---------+-----------
PR-355772 | 2022-2023 | 2023-02-26   | Lightning strike - alarm panel damaged  | CLOSED | $2,329     | 0       | 2,329     
PR240601  | 2024-2025 | 2025-08-01   | Vandalism - graffiti and broken windows | CLOSED | $6,892.29  | $0.00   |' $6,892.29 
PR558202  | 2025-2026 | 2026-05-16   | Suspected arson at rear loading dock    | OPEN   | 6,606      | 53,701  | 60,307    
PR968507  | 2021-'2022 | 2022-02-17   | Vehicle struck storefront               | C      | $50,802.58 | $0.00   | $50,802.58

Claims: 4   Total paid: 66,629.87   Total reserve: 53,701.00

=== Document 4 of 4: Prior coverage summary, 2026-08-15, broker ===
Line                | Carrier                        | Expiring term from | Limit                   | Premium   
--------------------+--------------------------------+--------------------+-------------------------+-----------
Commercial Property | Testbridge Specialty Insurance | 2025-10-01         | $31,800,000.00          | $29,900.00
General Liability   | Mockingbird Assurance Co.      | 2025-10-01         | $1,000,000 / $2,000,000 | $45,200.00
```

Gold: `{"code": ["PRL-CRM-06", "PRL-FIR-04", "PRL-OTH-01", "PRL-WTH-05"]}`

## b-code-r3val-0145 (complaint_uk, layout web_form, noise changed_request)

```text
=== Document 1 of 3: Web form, 26/03/2026, Complaints web form ===
Online complaint form
Submitted: 26 Mar 2026 07:34
Name: Dana Templeby
Email: dtempleby@example.net
Product: Visa debit card
Describe your complaint: This is about my Visa debit card with Exampleford Bank plc. I first noticed the problem on 2026-02-28 when I checked my statement. I phoned you on 08/03/2026 and was told I would need to put my complaint in writing. On top of that, every online payment is being stopped. They blocked my card for security and won't unblock it. When I raised this, your staff said I should wait for my next statement. The amount taken was more than I agreed. I was charged twice for the same purchase. Because of this I had to spend most of a day on the phone. On top of that, someone added my card to their phone wallet. My wallet was taken over and money spent. When I raised this, your staff said it would be sorted within five working days. Because of this I had to pay a late fee to another company. The main reason for my complaint is that someone added my card to their phone wallet. Please process my request properly.

=== Document 2 of 3: Email, 01/04/2026, Complaints mailbox ===
From: Dana Templeby <dtempleby@example.net>
To: complaints@exampleford.example.com
Date: 01/04/2026
Subject: Follow-up

I am following up because this is still not sorted out. Everything I have said can be checked against your own records.

If you need to call me, the best time is after six in the evening.

Thanks,
Dana Templeby
07700 900892

=== Document 3 of 3: Letter (scanned), 10/04/2026, Post room ===
Dana Templeby
231 Fixture Way
Testbury ZZ99 7WN

4 Apr 2026

Complaints Department
Exampleford Bank plc

Dear Sir or Madam,

I am following up because this is still not sorted out. I always pay the card on time. Having thought about it, I have changed what I am asking for. Please refund the money to my account.

Regards,
Dana Templeby
```

Gold: `{"code": ["FCA-DCC-05", "FCA-DCC-04", "FCA-DCC-02"]}`

## b-code-r3train-1635 (peril, layout classic, noise correction, subtotal_rows)

```text
=== Document 1 of 5: Broker covering email, April 13, 2026, submissions inbox ===
From: Xia Fictor <xfictor@example.com>
To: submissions@example.com
Date: April 13, 2026
Subject: New business submission - Placeholt Restaurants Corp. - eff June 1, 2026

Hi Cleo,

Please find attached our new business submission for Placeholt Restaurants Corp., which operates a group of casual dining restaurants from 30 locations.

Lines requested: Commercial Property
Proposed effective date: June 1, 2026
Requesting a blanket limit of $78,800,000.00 across all locations.
The commercial auto stays with the incumbent and is not part of this submission.

Risk details:
- Hot work permit program and annual infrared electrical scans in place.
- Several locations are leased; the insured is responsible for the building under the lease.
- Recent acquisitions are included in the schedule; one location is vacant pending sale.
- Operations run two shifts, five days a week; no hazardous materials stored above incidental amounts.
- Electrical, plumbing and HVAC updated at most locations since 2010.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Loss runs are currently valued; let me know if you need anything else.

Thanks,
Xia Fictor
Keystone Row Insurance Brokers LLC
(617) 555-0122

=== Document 2 of 5: Schedule of values, April 13, 2026, email attachment ===
Placeholt Restaurants Corp. - SOV for new business submission
Values in USD

Loc # | Street Address                                         | Construction            | Occupancy  | Year Built | Stories | Sprinklered | Building    | Contents   | Business Income | Total TIV  
------+--------------------------------------------------------+-------------------------+------------+------------+---------+-------------+-------------+------------+-----------------+------------
018   | 7520 Placeholder Avenue, Fixture City, AZ 00067        | Modified Fire Resistive | Restaurant | 1964       | 2       | None        | 1,323,000   | 1,010,000  | 109,000         | 2,442,000  
      | Subtotal AZ (1 locations)                              |                         |            |            |         |             | $1,323,000  | 1,010,000  | 109,000         | $2,442,000 
009   | 4706 Dummy Terrace, Placeholder Springs, CO 00013      | Modified Fire Resistive | Warehouse  | 1977       | 1       | P           | 357,000     | $205,000   | $92,000         | $654,000   
015   | 2414 Placeholder Avenue, Placeholder Springs, CO 00039 | Masonry Non-Combustible | Restaurant | 1945       | 2       | Y           | 485,000     | $405,000   | $96,000         | $986,000   
020   | 7398 Sample Lane, Placeholder Springs, CO 00012        | Masonry Non-Combustible | Warehouse  | 2005       | 2       | Y           | $3,467,000  | $1,361,000 | $636,000        | 5,464,000  
023   | 489 Example Street, Placeholder Springs, CO 00011      | Masonry Non-Combustible | Warehouse  | 1960       | 2       | Unk         | 2,032,000   | 687,000    | $451,000        | $3,170,000 
027   | 6750 Sample Lane, Placeholder Springs, CO 00098        | Masonry Non-Combustible | Restaurant | 1975       | 1       | N           | 2,582,000   | 887,000    | 816,000         | 4,285,000  
      | Subtotal CO (5 locations)                              |                         |            |            |         |             | $8,923,000  | 3,545,000  | $2,091,000      | 14,559,000 
001   | 5574 Trial Parkway, Stubbsville, GA 00034              | Masonry Non-Combustible | Restaurant | 2009       | 1       | No          | $3,750,000  | 2,394,000  | $225,000        | 6,369,000  
010   | 3404 Dummy Terrace, Stubbsville, GA 00095              | Non-Combustible         | Restaurant | 1971       | 1       | P           | 2,152,000   | $1,827,000 | $839,000        | 4,818,000  
012   | 9440 Demo Drive, Stubbsville, GA 00077                 | Modified Fire Resistive | Restaurant | 1992       | 2       | No          | $1,779,000  | $436,000   | $390,000        | 2,605,000  
028   | 7083 Stub Close, Stubbsville, GA 00080                 | ISO 2 - Joisted Masonry | Restaurant | 2011       | 1       | 100%        | $1,339,000  | $972,000   | 221,000         | 2,532,000  
029   | 4141 Test Court, Stubbsville, GA 00068                 | ISO 2 - Joisted Masonry | Restaurant | 1932       | 2       | No          | 3,126,000   | $2,078,000 | 166,000         | $5,370,000 
030   | 5067 Sample Lane, Stubbsville, GA 00032                | Frame                   | Restaurant | 1960       | 1       | P           | $635,000    | 452,000    | $90,000         | 1,177,000  
      | Subtotal GA (6 locations)                              |                         |            |            |         |             | $12,781,000 | $8,159,000 | 1,931,000       | $22,871,000
005   | 2973 Dummy Terrace, Synthfield, IL 00032               | Joisted Masonry         | Restaurant |            | 1       | Y           | $1,107,000  | $428,000   | $35,000         | $1,570,000 
026   | 9173 Fixture Way, Synthfield, IL 00098                 | Fire Resistive          | Restaurant | 2016       | 1       | N           | $274,000    | 52,000     | $79,000         | $405,000   
      | Subtotal IL (2 locations)                              |                         |            |            |         |             | $1,381,000  | $480,000   | 114,000         | 1,975,000  
004   | 9447 Test Court, Demo Falls, MN 00075                  | Masonry Non-Combustible | Restaurant | 2001       | 1       | No          | 1,575,000   | $975,000   | $427,000        | 2,977,000  
014   | 2686 Example Street, Demo Falls, MN 00065              | Masonry Non-Combustible | Office     | 1946       | 1       | Y           | $3,722,000  | $3,321,000 | $282,000        | 7,325,000  
025   | 4980 Trial Parkway, Demo Falls, MN 00005               | Tilt-up Concrete        | Warehouse  | 2003       | 1       | 100%        | 728,000     | 470,000    | 233,000         | 1,431,000  
      | Subtotal MN (3 locations)                              |                         |            |            |         |             | $6,025,000  | $4,766,000 | $942,000        | 11,733,000 
002   | 8032 Sample Lane, Notrealton, NC 00062                 | Modified Fire Resistive | Restaurant | 1988       | 2       | P           | $650,000    | 221,000    | $34,000         | $905,000   
006   | 1921 Sample Lane, Notrealton, NC 00014                 | ISO 2 - Joisted Masonry | Restaurant | 2007       | 1       | Y           | 855,000     | $522,000   | $0              | $1,377,000 
007   | 5135 Sample Lane, Notrealton, NC 00065                 | Non-Combustible         | Restaurant | 1988       | 1       | Partial     | $213,000    | 31,000     | $16,000         | 260,000    
011   | 6437 Example Street, Notrealton, NC 00064              | Modified Fire Resistive | Restaurant | 1955       | 1       | Partial     | 557,000     | $231,000   | $154,000        | 942,000    
013   | 9833 Stub Close, Notrealton, NC 00002                  | Tilt-up Concrete        | Restaurant | 1993       | 1       | 100%        | $3,188,000  | $2,176,000 | $884,000        | $6,248,000 
021   | 636 Dummy Terrace, Notrealton, NC 00098                | Joisted Masonry         | Restaurant | 2012       | 2       | Partial     | $1,816,000  | 1,156,000  | $370,000        | $3,342,000 
022   | 9808 Demo Drive, Notrealton, NC 00046                  | Modified Fire Resistive | Warehouse  | 1969       | 1       | No          | 1,178,000   | 659,000    | 220,000         | $2,057,000 
024   | 1701 Placeholder Avenue, Notrealton, NC 00041          | ISO 2 - Joisted Masonry | Restaurant | 1983       | 1       | No          | $509,000    | $39,000    | $0              | 548,000    
      | Subtotal NC (8 locations)                              |                         |            |            |         |             | 8,966,000   | 5,035,000  | 1,678,000       | 15,679,000 
008   | 9575 Mock Boulevard, Sampleton, OH 00058               | ISO 2 - Joisted Masonry | Restaurant | 2019       | 1       | Partial     | $1,145,000  | $352,000   | $317,000        | 1,814,000  
      | Subtotal OH (1 locations)                              |                         |            |            |         |             | $1,145,000  | $352,000   | 317,000         | 1,814,000  
003   | 3983 Example Street, Mockburg, PA 00002                | Frame                   | Restaurant | 1993       | 1       | Full        | 1,132,000   | 581,000    | 0               | $1,713,000 
017   | 7113 Test Court, Mockburg, PA 00091                    | Tilt-up Concrete        | Restaurant | 2003       |         | P           | 1,379,000   | $307,000   | 299,000         | 1,985,000  
      | Subtotal PA (2 locations)                              |                         |            |            |         |             | $2,511,000  | 888,000    | $299,000        | 3,698,000  
016   | 9050 Specimen Place, Testville, TX 00065               | Modified Fire Resistive | Restaurant | 1934       | 1       | Full        | $1,215,000  | 62,000     | $396,000        | $1,673,000 
      | Subtotal TX (1 locations)                              |                         |            |            |         |             | 1,215,000   | $62,000    | $396,000        | 1,673,000  
019   | 8522 Fixture Way, Exampleport, WA 00066                | Masonry                 | Restaurant | 1956       | 1       | 100%        | 1,554,000   | 651,000    | $200,000        | 2,405,000  
      | Subtotal WA (1 locations)                              |                         |            |            |         |             | $1,554,000  | $651,000   | $200,000        | $2,405,000 
      | TOTAL                                                  |                         |            |            |         |             | $45,824,000 | 24,948,000 | $8,077,000      | $78,849,000

Values per insured; not appraised.

=== Document 3 of 5: Commercial Property loss run, April 4, 2026, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Placeholt Restaurants Corp.
Policy: CPP8951960   Terms: June 1, 2021 to June 1, 2026
Valued as of: April 4, 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 4      | 143,081.40 | 0.00      | 143,081.40
2022-2023 | 2      | 16,675.11  | 0.00      | 16,675.11 
2023-2024 | 3      | 113,452.57 | 0.00      | 113,452.57
2024-2025 | 3      | 29,274.53  | 24,498.59 | 53,773.12 
2025-2026 | 1      | 902.57     | 19,631.47 | 20,534.04 

CLAIM DETAIL
Claim No  | Term      | Date of Loss      | Description                                   | Status   | Paid       | Reserve    | Incurred  
----------+-----------+-------------------+-----------------------------------------------+----------+------------+------------+-----------
PR-147501 | 2023-2024 | April 2, 2024     | Off-premises power outage, income loss        | C        | $5,968     | $0         | $5,968    
PR-174457 | 2024-2025 | January 7, 2025   | Power surge damaged POS terminals and servers | CLOSED   | $15,108    | $0         | 15,108    
PR-177350 | 2022-2023 | October 7, 2022   | Lightning strike - alarm panel damaged        | Closed   | 9,495.11   | $0.00      | $9,495.11 
PR-563656 | 2021-2022 | December 2, 2021  | Spoilage after refrigeration unit failure     | CLOSED   | 49,901     | 0          | $49,901   
PR-591843 | 2021-2022 | August 12, 2021   | Electrical breakdown - switchgear failure     | CLOSED   | 32,037     | 0          | 32,037    
PR-747716 | 2024-2025 | April 24, 2025    | Burst pipe in ceiling, stock wet              | Open     | $12,257.53 | $22,716.59 | 34,974.12 
PR-750937 | 2023-2024 | February 25, 2024 | Freeze-up of plumbing in vacant unit          | C        | $78,469.59 | $0.00      | 78,469.59 
PR143657  | 2022-2023 | October 3, 2022   | Vandalism to exterior lighting                | C        | 7,180      | 0          | 7,180     
PR210598  | 2021-2022 | October 20, 2021  | Water damage - burst supply pipe              | Closed   | 25,306     | 0          | 25,306    
PR328725  | 2025-2026 | January 3, 2026   | Pipe burst in restroom                        | OPEN     | 902.57     | 19,631.47  | $20,534.04
PR336963  | 2024-2025 | October 15, 2024  | Hailstorm - skylights broken                  | Reopened | $1,909     | 1,782      | 3,691     
PR423150  | 2023-2024 | November 12, 2023 | Dishwasher hose leak, floor damage            | Closed   | 29,014.98  | 0.00       | 29,014.98 
PR673398  | 2021-2022 | February 12, 2022 | Canopy collapse under ice and snow            | C        | $35,837.40 | $0.00      | 35,837.40 

Claims: 13   Total paid: 303,386.18   Total reserve: 44,130.06

=== Document 4 of 5: Prior coverage summary, April 13, 2026, broker ===
Line                | Carrier                   | Expiring term from | Limit          | Premium    
--------------------+---------------------------+--------------------+----------------+------------
Commercial Auto     | Sample Indemnity Company  | June 1, 2025       | $1,000,000 CSL | $82,100.00 
Commercial Property | Mockingbird Assurance Co. | June 1, 2025       | $78,800,000.00 | $160,000.00

=== Document 5 of 5: Broker follow-up email, April 16, 2026, submissions inbox ===
From: Xia Fictor <xfictor@example.com>
To: submissions@example.com
Date: April 16, 2026
Subject: RE: New business submission - Placeholt Restaurants Corp.

Hi Cleo,

One correction to the SOV we sent: the building value for location 026 (9173 Fixture Way, Synthfield, IL 00098) should read $204,000.00, not $274,000.00. The insured confirmed this after the appraisal.

Everything else stands.

Xia Fictor
Keystone Row Insurance Brokers LLC
```

Gold: `{"code": ["PRL-BIT-03", "PRL-CRM-06", "PRL-EQB-02", "PRL-EQB-04", "PRL-EQB-05", "PRL-WTH-04", "PRL-WTH-05", "PRL-WTH-06", "PRL-WTH-08", "PRL-WTR-01", "PRL-WTR-02"]}`

## b-code-r3train-0860 (lob, layout classic, noise correction, ocr, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, July 10, 2026, submissions inbox ===
From: Elio Fictor <elio.fictor@example.org>
To: submissions@example.com
Date: July 10, 2026
Subject: New business submission - Nullberg Fabrication Corp. - eff September 1, 2026

Hi Otto,

Please find attached our new business submission for Nullberg Fabrication Corp., which operates metal fabrication and powder coating from 15 locations.

Lines requested: CGL / Commercial Umbrella
Proposed effective date: September 1, 2026
Requesting limits of $2,000,000.00 per occurrence / $4,000,000.00 general aggregate.
The commercial auto stays with the incumbent and is not part of this submission.

Risk details:
- No locations in FEMA special flood hazard areas per the insured.
- Insured carries its own maintenance staff and a written loss control program.
- Electrical, plumbing and HVAC updated at most locations since 2010.

Attachments: Schedule of values; General Liability loss runs (current and prior carrier).
Happy to set up a call with the CFO if helpful.

Thanks,
Elio Fictor
Keystone Row Specialty Brokers
(702) 555-0193

=== Document 2 of 5: Schedule of values, July 10, 2026, email attachment ===
Schedule of Values: Nullberg Fabrication Corp.
Values in USD

Loc # | Street Address                                     | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building    | Contents   | Business Income | Total TIV  
------+----------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+-------------+------------+-----------------+------------
1     | 7419 Mock Boulevard, Notrealton, NC 00053          | Modified Fire Resistive | Machine Shop        | 1990       | 1       | Partial     | 851,000     | 740,000    | 212,000         | $1,803,000 
2     | 9558 Demo Drive, Testville, TX 00021               | Tilt-up Concrete        | Light Manufacturing | 1997       | 1       | P           | $3,064,000  | $1,149,000 | 280,000         | $4,493,000 
3     | 9257 Trial Parkway, Notrealton, NC 00089           | Modified Fire Resistive | Machine Shop        | 1959       | 1       | 100%        | 963,000     | $726,000   | 125,000         | 1,814,000  
4     | 5737 Synthetic Road, Notrealton, NC 00011          | Masonry                 | Light Manufacturing | 1938       | 1       | No          | $2,396,000  | 1,424,000  | 887,000         | 4,707,000  
5     | 4366 Test Court, Mockburg, PA 00014                | ISO 6 - Fire Resistive  | Light Manufacturing | 1963       | 1       | Partial     | 2,690,000   | 190,000    | 605,000         | $3,485,000 
6     | 66 Sample Lane, Sampleton, OH 00011                | Modified Fire Resistive | Machine Shop        | 1935       | 1       | Yes         | 1,529,000   | $304,000   | $583,000        | $2,416,000 
7     | 2906 Sample Lane, Synthfield, IL 00046             | Fire Resistive          | Machine Shop        | 1948       | 1       | P           | $3,435,000  | $1,559,000 | 390,000         | 5,384,000  
8     | 8795 Sample Lane, Placeholder Springs, CO 00006    | Metal Building          | Light Manufacturing | 2014       | 2       | No          | 749,000     | $99,000    | $272,000        | $1,120,000 
9     | 8737 Stub Close, Stubbsville, GA 00002             | Frame                   | Light Manufacturing | 1965       | 1       | Full        | $1,009,000  | $774,000   | 358,000         | 2,141,000  
10    | 5333 Example Street, Demo Falls, MN 00020          | Non-Combustible         | Warehouse           | 2022       |         | Full        | 1,230,000   | 352,000    | 0               | 1,582,000  
11    | 2751 Fixture Way, Synthfield, IL 00034             | Non-Combustible         | Light Manufacturing | 1989       | 1       | None        | 2,035,000   | 757,000    | 196,000         | 2,988,000  
12    | 186 Test Court, Stubbsville, GA 00018              | Masonry Non-Combustible | Light Manufacturing | 2010       | 1       | Full        | $2,598,000  | $2,147,000 | 0               | $4,745,000 
13    | 1903 Synthetic Road, Placeholder Springs, CO 00027 | ISO 3 - Non-Combustible | Machine Shop        | 1980       | 1       | N           | $1,764,000  | $1,478,000 | 277,000         | 3,519,000  
14    | 5315 Demo Drive, Placeholder Springs, CO 00068     | ISO 2 - Joisted Masonry | Light Manufacturing | 1948       | 1       | No          | $836,000    | 80,000     | 0               | 916,000    
15    | 1512 Sample Lane, Fixture City, AZ 00085           | Modified Fire Resistive | Office              | 1965       | 6       | No          | 3,792,000   | 3,265,000  | 1,102,000       | $8,159,000 
      | TOTAL                                              |                         |                     |            |         |             | $28,941,000 | 15,044,000 | $5,287,000      | $49,272,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: General Liability loss run, May 21, 2026, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Nullberg Fabrication Corp.
Policy: CGL3798278   Terms: September 1, 2024 to September 1, 2026
Valued as of: May 21, 2026

SUMMARY BY TERM
Term      | Claim.s | Paid       | Reserve    | Incurred    
----------+--------+------------+------------+----'---------
2024-2025 | 10     | 895,739.41 | 198,786.00 | 1,094,525.41
2025-2026 | 6      | 348.982.10 | 326,801.82 | 675,783.92  

CLAIM DETAIL
Claim No  | Term      | Date of Loss      | Description                                     | Status | Paid        | Reserve    | Incurred  
----------+----`-------+----------.---------+-------------------------------------------------+--------+-------------+------------+-----------
GL-182728 | 2024-2025 | June 28, 2025     | Damage to customer property during installation | C       | 35,509      | 0           | $35,509   
GL-202626 | 2024-2025 | July 23, 2025     | Product liability - customer injured by product | Closed | $52,241     | 0          | 52,241    
GL-475776 | 2024-2025 | March 11, 2025    | Product liability - customer injured by product | Closed | 44,960      | 0          | 44,960    
GL-505258 | 2025-2026 | February 5, 2026  | Product liability - customer injured by product | CLOSED | $38,665.89  | $0.00      | 38,665.89 
GL-526731 | 2024-2025 | May 1, 2025       | Trip and fall in parking lot                    | Open   | 0           | $198,786   | 198,786   
GL-564319 | 2024-2025 | August 2, 2025    | Product liability - customer injured by product | Closed | 7,715.70    | $0.00      | 7,715.70  
GL-732052 | 2024-2025 | November 6, 2024  | Damage to customer property during installation | CLOSED | $247,797    | 0          | 247,797   
GL171502  | 2024-202'5 | March 23, 2025    | Third-party property damaged at job site        | Closed | 27,444.71   | $0.00      | 27,444.71 
GL186277  | 2025-2026 | January 30, 2026  | Trip and fall in parking lot                    | Open   | 111,455     | $114,992   | 226,447   
GL330164  | 2024-2025 | December 10, 2024 | Product liability - customer injured by product | CLOSED | 45,068      | $0         | $45,068   
GL707215  | 2025-2026 | January 31, 2026  | Trip and fall in parking lot                    | Open   | 39,422      | 36,691     | 76,113    
GL916178  | 2024-2025 | October 2, 2024   | Trip and fall in parking lot                    | C      | $249,766    | 0          | 249,766   
GL927923  | 2024-2025 | August 4, 2025    | Trip and fall in parking lot                    | C      | 185,238     | $0         | $185,238  
GL954670  | 2025-2026 | February 2, 2026  | Product liability - customer injured by product | O      | 0.00  
     | 175,118.82 | 175,118.82
GL982558  | 2025-2`026 | April 8, 2026     | Trip and fall in parking lot                    | C      | $115,713.39 | 0.00        | 115,713.39
GL991274  | 2025-2026 | March 25, 2026    | Trip and fall in parking lot            
       | Closed | $43,725.82  | 0.00       | $43,725.82

Claims: 16   Total paid: 1,244,721.51   Total reserve: 525,587.82

=== Document 4 of 5: General Liability loss run, February 14, 2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Nullberg Fabrication Corp.
Policy: GLP6169165   Terms: September 1, 2023 to September 1, 2024
Valued as of: February 14, 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2023-2024 | 3      | 213,650.05 | 0.00    | 213,650.05

CLAIM DETAIL
Claim No  | Term      | Date of Loss   | Description                                     | Status | Paid       | Reserve | Incurred  
----------+-----------+----------------+-------------------------------------------------+--------+------------+---------+-----------
GL-161006 | 2023-2024 | May 29, 2024   | Product liability - customer injured by product | Closed | $66,696.47 | $0.00   | $66,696.47
GL503726  | 2023-2024 | August 6, 2024 | Product liability - customer injured by product | C      | 49,764.58  | $0.00   | 49,764.58 
GL676733  | 2023-2024 | March 17, 2024 | Trip and fall in parking lot                    | Closed | 97,189     | 0       | 97,189    

Claims: 3   Total paid: 213,650.05   Total reserve: 0.00

=== Document 5 of 5: Broker follow-up email, July 13, 2026, submissions inbox ===
From: Elio Fictor <elio.fictor@example.org>
To: submissions@example.com
Date: July 13, 2026
Subject: RE: New business submission - Nullberg Fabrication Corp.

Hi Otto,

One correction to the SOV we sent: the contents value for location 3 (9257 Trial Parkway, Notrealton, NC 00089) should read $586,000.00, not $726,000.00. The insured confirmed this after the appraisal.

Everything else stands.

Elio Fictor
Keystone Row Specialty Brokers
```

Gold: `{"code": ["LOB-GL", "LOB-UMB"]}`

## b-code-r3train-0688 (peril, layout abbrev, noise correction, ocr)

```text
=== Document 1 of 5: Broker covering email, April 18, 2026, submissions inbox ===
From: Xia Mockridge <xmockridge@example.net>
To: submissions@example.com
Date: April 18, 2026
Subject: New business submission - Placeholt Plastics Corp. - eff June 1, 2026

Hi Ivo,

Please find attached our new business submission for Placeholt Plastics Corp., which operates injection-molded plastic components from 19 locations.

Lines requested: Commercial Property (special form)
Proposed effective date: June 1, 2026
Requesting a blanket limit of $41,500,000.00 across all locations.

Risk details:
- Hot work permit program and annual infrared electrical scans in place.
- Insured carries its own maintenance staff and a written loss control program.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Xia Mockridge
Harborline Brokerage Group
(201) 555-0153

=== Document 2 of 5: Schedule of values, April 18, 2026, email attachment ===
Placeholt Plastics Corp. - SOV for new business submission
Values in USD

Loc | Address                                                | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg       | BPP        | BI/EE     | TIV       
----+--------------------------------------------------------+-------------------------+---------------------+------+------+---------+------------+------------+-----------+-----------
001 | 6815 Sample Lane, Demo Falls, MN 00041                 | Joisted Masonry         | Office              | 2008 | 4    | Y       | 449,000    | 105,000    | 45,000    | 599,000   
002 | 3064 Sample Lane, Testville, TX 00086                  | ISO 2 - Joisted Masonry | Light Manufacturing | 1969 | 1    | Full    | 751,000    | 367,000    | 268,000   | 1,386,000 
003 | 3286 Mock Boulevard, Testville, TX 00063               | Joisted Masonry         | Office              | 1944 | 1    | Full    | 352,000    | 254,000    | 11,000    | 617,000   
004 | 6756 Placeholder Avenue, Demo Falls, MN 00055          | Frame                   | Light Manufacturing | 1949 | 2    | No      | 3,258,000  | 1,080,000  | 763,000   | 5,101,000 
005 | 3505 Example Street, Demo Falls, MN 00058              | Masonry                 | Office              | 2016 | 4    | Yes     | 2,053,000  | 1,733,000  | 520,000   | 4,306,000 
006 | 2768 Specimen Place, Fixture City, AZ 00029            | ISO 2 - Joisted Masonry | Office              | 1994 | 4    |         | 1,010,000  | 863,000    | 244,000   | 2,117,000 
007 | 1045 Stub Close, Exampleport, WA 00027                 | Non-Combustible         | Office              | 2008 | 4    | Yes     | 1,856,000  | 1,513,000  | 417,000   | 3,786,000 
008 | 1327 Synthetic Road, Placeholder Springs, CO 00054     | Tilt-up Concrete        | Light Manufacturing | 2007 | 1    | No      | 469,000    | 199,000    | 0         | 668,000   
009 | 7242 Trial Parkway, Sampleton, OH 00016                | Fire Resistive          | Office              | 1980 | 6    | Full    | 122,000    | 26,000     | 18,000    | 166,000   
010 | 3941 Specimen Place, Placeholder Springs, CO 00029     | Joisted Masonry         | Light Manufacturing | 2015 | 1    | P       | 3,300,000  | 1,457,000  | 844,000   | 5,601,000 
011 | 6241 Sample Lane, Testville, TX 00013                  | Metal Building          | Light Manufacturing | 1991 | 1    | Y       | 1,582,000  | 120,000    | 226,000   | 1,928,000 
012 | 7545 Synthetic Road, Stubbsville, GA 00030             | Frame                   | Light Manufacturing | 1934 |      | 100%    | 738,000    | 70,000     | 99,000    | 907,000   
013 | 7357 Demo Drive, Placeholder Springs, CO 00029         | Non-Combustible         | Warehouse           | 2018 | 2    | None    | 1,528,000  | 626,000    | 225,000   | 2,379,000 
014 | 2696 Placeholder Avenue, Placeholder Springs, CO 00084 | ISO 2 - Joisted Masonry | Light Manufacturing | 1938 | 1    | N       | 860,000    | 321,000    | 0         | 1,181,000 
015 | 2809 Demo Drive, Exampleport, WA 00032                 | ISO 2 - Joisted Masonry | Light Manufacturing | 1935 | 1    | Yes     | 1,287,000  | 762,000    | 96,000    | 2,145,000 
016 | 2365 Placeholder Avenue, Fixture City, AZ 00075        | Fire Resistive          | Light Manufacturing | 1978 | 1    | Partial | 1,408,000  | 1,152,000  | 133,000   | 2,693,000 
017 | 5885 Stub Close, Synthfield, IL 00076                  | ISO 2 - Joisted Masonry | Light Manufacturing | 1965 | 1    | Full    | 1,755,000  | 810,000    | 434,000   | 2,999,000 
018 | 8516 Example Street, Demo Falls, MN 00048              | ISO 3 - Non-Combustible | Light Manufacturing | 1971 | 1    | No      | 924,000    | 127,000    | 218,000   | 1,269,000 
019 | 8149 Demo Drive, Fixture City, AZ 00014                | ISO 6 - Fire Resistive  | Light Manufacturing |      | 1    | Partial | 923,000    | 488,000    | 258,000   | 1,669,000 
    | TOTAL                                                  |                         |                     |      |      |         | 24,625,000 | 12,073,000 | 4,819,000 | 41,517,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, April 13, 2026, Sample Indemnity Company ===
Sam'ple Indemnity Company
LOSS RUN REPORT - COMMERCI.AL PROPERTY
Named insured: Placeholt Plastics Corp.
Policy: CP7328691   Terms: June 1, 2022 to June 1, 2026
Valued as of: April 13, 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred ' 
----------+--------+------------+-----------+-----------
2O22-2'023 | 3      | 37,955.60  | 0.00      | 3.7,955.60 
2023-2024 | 1      | 17,056.00  | 0.00      | 17,056.O0 
2024-2025 | 3      | 168,759.99 | 40,041..52 | 208,801.51
2025-2026 | 5      | 185,900.57 | 37,119.00 | 223,019.57

CLAIM DETAIL
Claim No  | Terrn      | Date of Loss       | Description                                | Status | Paid      | Reserve    | Incurred  
----------+-----------+--------------------+-----------------------------------------`---+--------+-----------+------------+-----------
PR-122406 | 2025-2026 | August 4, 2025     | Off-premises power outage, income loss     | Open   | 19,856    | $35,529    | $55,385   
PR-190426 | 2024-2025 | August 9, 2024     | Break-in through rear door, stock stolen   | C      | 22,584    | $0         | 22,584    
PR-270285 | 2022-2023 | August 31, 2022    | Lightning strike - alarm panel damaged     | CLOSED | 2,701.30  | 0.00       | $2,701.30 
PR-411251 | 2025-2026 | December 30, 2025  | Hailstorm - skylights broken               | Closed | 83,074.57 | $0.00      | 83,074.57 
PR-420686 | 2022-2023 | March 21, 2023     | Floor drain backup                         | C      | 16,919.86 | $0.00      | 16,919.86 
PR-477294 | 2025-2026 | February 14, 2026  | Delivery truck backed into building        | Open   | 1,259  
  | 1,590      | $2,849    
PR-827836 | 2022-2023 | September 30, 2022 | Smoke damage from fire at neighboring unit | C      | 18,334.44 | 0.00       | $18,334.44
PR-859650 | 2.025-2026 | December 24, 2025  | Sprinkler head leakage, no fire            | Closed | $70,771   | $0          | $70,771   
PR-960954 | 2024-2025 | March 7, 2025      | Hail damage to roof and HVAC units         | C      | $89,284   | $0         | $89,284   
PR598546  | 2025-2026 | November 24, 2025  | Compressor breakdown                       | Closed | $10,940   | $0         | 10,940    
PR606542  |` 2023-2024 | October 21, 2023   | Suspected arson at rear loading dock       | C      | 17,056    | $0         | $17,056   
PR776122  | 2024-2025 | March 21, 2025     | Hailstorm - skylights broken               | O      | 56,891.99 | $40,041.52 | $96,933.51

Claims: 12   Total paid: 409.672.16   Total reserve: 77,160.52

=== Document 4 of 5: Prior coverage summary, April 18, 2026, broker ===
Line                | Carrier                  | Expiring term from | Limit          | Premium   
--------------------+--------------------------+--------------------+----------------+-----------
Commercial Property | Sample Indemnity Company | June 1, 2025       | $41,500,000.00 | $93,200.00

=== Document 5 of 5: Broker follow-up email, April 21, 2026, submissions inbox ===
From: Xia Mockridge <xmockridge@example.net>
To: submissions@example.com
Date: April 21, 2026
Subject: RE: New business submission - Placeholt Plastics Corp.

Hi Ivo,

One correction to the SOV we sent: the building value for location 008 (1327 Synthetic Road, Placeholder Springs, CO 00054) should read $642,000.00, not $469,000.00. The insured confirmed this after the appraisal.

Everything else stands.

Xia Mockridge
Harborline Brokerage Group
```

Gold: `{"code": ["PRL-BIT-03", "PRL-CRM-01", "PRL-EQB-01", "PRL-FIR-04", "PRL-FIR-06", "PRL-OTH-01", "PRL-WTH-04", "PRL-WTH-05", "PRL-WTR-04", "PRL-WTR-07"]}`

## b-code-r3train-0428 (peril, layout classic-fwd, noise broken_alignment, forwarded, ocr, stale_total, subtotal_rows, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 2026-01-24, submissions inbox ===
Please see the broker's submission below.

---------- Forwarded message ----------
From: Nia Fictor <nia.fictor@example.net>
Date: 2026-01-24

> From: Ines Draftwell <ines.draftwell@example.net>
> To: submissions@example.com
> Date: 2026-01-24
> Subject: New business submission - Trialby Hardware Holdings LLC - eff 2026-03-01
>
> Hi Avery,
>
> Please find attached our new business submission for Trialby Hardware Holdings LLC, which operates a chain of hardware and building supply stores from 16 locations.
>
> Lines requested: Commercial Property
> Proposed effective date: 2026-03-01
> Requesting a blanket limit of $44,100,000.00 across all locations.
> The commercial auto stays with the incumbent and is not part of this submission.
>
> Risk details:
> - Central station fire and burglar alarms at all locations.
> - Several locations are leased; the insured is responsible for the building under the lease.
> - Recent acquisitions are included in the schedule; one location is vacant pending sale.
> - No locations in FEMA special flood hazard areas per the insured.
>
> Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
> Happy to set up a call with the CFO if helpful.
>
> Thanks,
> Ines Draftwell
> Lanternhill Insurance Brokers LLC
> (808) 555-0189

=== Document 2 of 5: Schedule of values, 2026-01-24, email attachment ===
STATEMENT OF VALUES - Trialby Hardware Holdings LLC
Values in USD

Loc # | Street Address                                         | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building    | Contents   | Business Income | Total TIV 
------+--------------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+-------------+------------+-----------------+-----------
2     | 304 Stub Close, Placeholder Springs, CO 00001          | Fire Resistive          | Retail Store        | 1958       | 1       | N           | $1,586,000  | $771,000   | $0              | $2,357,000
3     | 7938 Sample Lane, Placeholder Springs, CO 00094        | Masonry Non-Combustible | Distribution Center | 1985       | 1       | Y           | 662,000     | 383,000    | $149,000        | $1,194,000
12 | 5876 Placeholder Avenue, Placeholder Springs, CO 00075 | Metal Building | Retail Store | 1998 | 1 | Full | 598,000 | 463,000 | $120,000 | 1,181,000
16    | 4542 Demo Drive, Placeholder Springs, CO 00013         | Non-Combustible         | Retail Store        |            | 1       | No          | $470,000    | $211,000   | $112,000        | $793,000  
      | Subtotal CO (4 locations)                              |                         |                     |            |         |             | 3,316,000   | 1,828,000  | $381,000        | $5,525,000
1 | 3939 Mock Boulevard, Synthfield, IL 00012 | Joisted Masonry | Retail Store | 1998 | 2 | P | 1,701,000 | $487,000 | $284,000 | 2,472,000
9 | 4410 Sample Lane, Synthfield, IL 00054 | Non-Combustible | Retail Store | 1973 | 2 | Yes | 1,053,000 | $422,000 | $308,000 | 1,783,000
13 | 8396 Example Street, Synthfield, IL 00058 | Masonry | Retail Store | 1994 | 1 | Y | 156,000 | $30,000 | $54,000 | 240,000
14    | 6150 Stub Close, Synthfield, IL 00026                  | ISO 6 - Fire Resistive  | Distribution Center | 2016       | 1       | Full        | $612,000    | $400,000   | $38,000         | $1,050,000
      | Subtotal IL (4 locations)                              |                         |                     |            |         |             | $3,522,000  | 1,339,000  | $684,000        | $5,545,000
5     | 2827 Mock Boulevard, Demo Falls, MN 00029              | Non-Combustible         | Distribution Center | 1968       | 1       | None        | $3,166,000  | $1,707,000 | $444,000        | $5,317,000
      | Subtotal MN (1 locations)                              |                         |                     |            |         |             | $3,166,000  | 1,707,000  | $444,000        | $5,317,000
7     | 2301 Example Street, Notrealton, NC 00023              | Non-Combustible         | Retail Store        | 1970       | 1       | N           | 971,000     | $488,000   | 305,000         | 1,764,000 
10    | 6536 Specimen Place, Notrealton, NC 00042              | Non-Combustible         | Retail Store        | 1988       | 1       | No          | $1,240,000  | 1,035,000  | 303,000         | $2,578,000
15    | 5725 Test Court, Notrealton, NC 00063                  | Fire Resistive          | Retail Store        | 2008       | 2       | Yes         | 3,172,000   | $389,000   | $167,000        | $3,728,000
      | Subtotal NC (3 locations)                              |                         |                     |            |         |             | $5,383,000  | 1,912,000  | 775,000         | $8,070,000
6 | 9749 Dummy Terrace, Sampleton, OH 00002 | Fire Resistive | Warehouse | 1984 | 2 | Yes | 3,183,000 | 1,378,000 | 346,000 | 4,907,000
11    | 7007 Mock Boulevard, Sampleton, OH 00035               | Tilt-up Concrete        | Distribution Center |            | 1       | Y           | 3,717,000   | 2,627,000  | 580,000         | $6,924,000
 | Subtotal OH (2 locations) |  |  |  |  |  | $6,900,000 | $4,005,000 | $926,000 | 11,831,000
4 | 7759 Test Court, Mockburg, PA 00060 | Masonry Non-Combustible | Retail Store | 1992 | 2 | Yes | $1,781,000 | 1,544,000 | $107,000 | $3,432,000
      | Subtotal PA (1 locations)                              |                         |                     |            |         |             | $1,781,000  | $1,544,000 | $107,000        | 3,432,000 
8 | 733 Test Court, Testville, TX 00077 | Frame | Retail Store | 1945 | 1 | Partial | 2,610,000 | 1,383,000 | 349,000 | 4,342,000
 | Subtotal TX (1 locations) |  |  |  |  |  | 2,610,000 | 1,383,000 | $349,000 | $4,342,000
 | TOTAL |  |  |  |  |  | $25,496,000 | 12,220,000 | $3,308,000 | 41,024,000

Values per insured; not appraised.

=== Document 3 of 5: Commercial Property loss run, 2026-01-09, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Trialby Hardware Holdings LLC
Policy: CPP7274184   Terms: 2025-03-01 to 2026-03-01
Valued as of: 2026-01-09

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve    | Incurred  
----------+--------+------------+------------+-----------
2025-2026 | 9   `   | 442,25l.96 | 164,058.73 | 606,310.69

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                   | Status | Paid        | Reserve    | Incurred   
----------+-----------+--------------+-----------------------------------------------+--------+-------------+------------+------------
PR-351035 | 2025-2026 | 2025-04-20   | Burst pipe in ceiling, stock wet              | CLOSED | $170,355.73 | $0.00      | $170,355.73
PR-454946 | 2025-2026 | 2025-09-18   | Roof leak - water damage to inventory         | Open   | $9,280.54   | $40,973.55 | $50,254.09 
PR-575994 | 2025-2026 | 2025-05-29   | Roof leak - water damage to inventory         | C      | 149,785     | $0         | $149,785   
PR-807710 | 2025-2026
| 2025-10-27   | Hail damage to roof and HVAC units            | O      | 0.00        | 70,691.91  | $70,691.91 
PR-849840 | 2025-2026 | 2025-10-09   | Burglary - forced entry, tools stolen         | O      | 1,251.22    | $8,517.27  | $9,768.49  
PR226997  | 2025-2026 | 2025-05-21   | Hail damage to roof and HVAC units            | CLOSED | $23,812.47  | $0.00      | 23,812.47  
PR412252  | 2025-2026 | 2025-05-02   | Hailstorm - skylights broken                  | Open   | 42,383      | 43,876     | $86,259    
PR605512  | 2025-2026 | 2025-06-25   | Power surge damaged POS terminals and servers | CLOSED | $11,711     | 0          | 11,711     
PR843208  | 2025-2026 | 2025-11-06   | Hailstorm - skylights broken                  | C      | $33,673     | 0          | $33,673    

Claims: 9   Total paid: 442,251.96   Total reserve: 164,058.73

=== Document 4 of 5: Commercial Property loss run, 2025-11-12, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROP'ERTY
Named insured: Trialby Hardware Holdings LLC
Policy: CP5008691   Terms: 2023-03-01 to 2025-03-01
Valued as of: 2025-11-12

`SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2023-2024 | 0      | 0.00       | 0.00    | 0.00       
2024-2025 | 2      | 268,217.94 | 0.00    | 268,217.94

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                        | Status | Paid       | Reserve | Incurred 
---------+-----------+--------------+------------------------------------+--------+------------+---------+----------
PR169151 | 2024-2`025 | 2025-01-15   | Floor drain backup                 | Closed | $32,972.94 | 0.00    | 32,972.94
PR842334 | 2024-2025 | 2024-09-17   | Hail damage to roof and HVAC units | CLOSED | $235,245   | 0       | $235,245 

Claims: 2   Total paid: 268,217.94   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 2026-01-24, broker ===
Line                | Carrier                      | Expiring term from | Limit          | Premium   
--------------------+------------------------------+--------------------+----------------+-----------
Commercial Auto     | Sample Indemnity Company     | 2025-03-01         | $1,000,000 CSL | $98,400.00
Commercial Property | Example Mutual Insurance Co. | 2025-03-01         | $44,100,000.00 | $65,600.00
```

Gold: `{"code": ["PRL-CRM-01", "PRL-EQB-04", "PRL-WTH-04", "PRL-WTR-01", "PRL-WTR-03", "PRL-WTR-04"]}`

## b-code-r3train-1022 (lob, layout abbrev, noise correction)

```text
=== Document 1 of 4: Broker covering email, 2026-02-03, submissions inbox ===
From: Cyrus Demoworth <cyrus36@example.net>
To: submissions@example.com
Date: 2026-02-03
Subject: New business submission - Placeholt Equipment Rental LLC - eff 2026-04-01

Hi Quin,

Please find attached our new business submission for Placeholt Equipment Rental LLC, which operates construction equipment rental yards from 24 locations.

Lines requested: Commercial Property
Proposed effective date: 2026-04-01
Requesting a loss limit of $36,000,000.00 per occurrence and $72,000,000.00 in the annual aggregate for flood and earthquake.
The workers compensation stays with the incumbent and is not part of this submission.

Risk details:
- Several locations are leased; the insured is responsible for the building under the lease.
- Loss control survey from last year is available on request.
- Coastal exposure limited to one location; wind deductible 2% acceptable.
- Hot work permit program and annual infrared electrical scans in place.

Attachments: Schedule of values; Commercial Property loss run.
Loss runs are currently valued; let me know if you need anything else.

Thanks,
Cyrus Demoworth
Westmark Specialty Brokers
(201) 555-0186

=== Document 2 of 4: Schedule of values, 2026-02-03, email attachment ===
Schedule of Values: Placeholt Equipment Rental LLC
Values in USD

Loc | Address                                            | Const                   | Occ          | Yr   | Stry | Spr  | Bldg       | BPP        | BI/EE     | TIV       
----+----------------------------------------------------+-------------------------+--------------+------+------+------+------------+------------+-----------+-----------
1   | 1070 Test Court, Demo Falls, MN 00030              | Frame                   | Showroom     | 1960 | 1    | Yes  | 1,184,000  | 955,000    | 438,000   | 2,577,000 
2   | 5965 Fixture Way, Placeholder Springs, CO 00005    | Fire Resistive          | Warehouse    | 1928 | 1    | Y    | 3,070,000  | 685,000    | 1,000,000 | 4,755,000 
3   | 898 Mock Boulevard, Demo Falls, MN 00033           | Tilt-up Concrete        | Office       | 2010 |      | P    | 1,480,000  | 1,306,000  | 0         | 2,786,000 
4   | 3617 Sample Lane, Stubbsville, GA 00003            | ISO 6 - Fire Resistive  | Garage       | 2022 | 2    | P    | 1,950,000  | 361,000    | 579,000   | 2,890,000 
5   | 4755 Placeholder Avenue, Synthfield, IL 00054      | Fire Resistive          | Machine Shop | 1946 | 1    | Full | 256,000    | 196,000    | 32,000    | 484,000   
6   | 5912 Synthetic Road, Placeholder Springs, CO 00003 | Modified Fire Resistive | Warehouse    | 1983 | 1    | 100% | 3,958,000  | 2,875,000  | 1,540,000 | 8,373,000 
7   | 1932 Demo Drive, Placeholder Springs, CO 00060     | Masonry Non-Combustible | Vacant       | 1974 | 1    | P    | 2,173,000  | 0          | 0         | 2,173,000 
8   | 4637 Example Street, Synthfield, IL 00031          | ISO 3 - Non-Combustible | Machine Shop | 1994 | 2    | None | 1,999,000  | 1,407,000  | 345,000   | 3,751,000 
9   | 4712 Stub Close, Exampleport, WA 00033             | Frame                   | Office       | 1942 | 1    |      | 311,000    | 250,000    | 123,000   | 684,000   
10  | 1696 Fixture Way, Synthfield, IL 00030             | Joisted Masonry         | Warehouse    | 2014 | 1    | Y    | 3,183,000  | 2,162,000  | 0         | 5,345,000 
11  | 9350 Trial Parkway, Notrealton, NC 00086           | Joisted Masonry         | Showroom     | 2016 | 1    | N    | 2,010,000  | 446,000    | 544,000   | 3,000,000 
12  | 5892 Stub Close, Testville, TX 00025               | Non-Combustible         | Office       | 1988 | 1    | None | 770,000    | 96,000     | 293,000   | 1,159,000 
13  | 7602 Example Street, Stubbsville, GA 00058         | Non-Combustible         | Garage       | 2010 | 1    | P    | 1,775,000  | 1,549,000  | 304,000   | 3,628,000 
14  | 8407 Mock Boulevard, Sampleton, OH 00095           | ISO 6 - Fire Resistive  | Machine Shop | 1959 |      | 100% | 896,000    | 418,000    | 67,000    | 1,381,000 
15  | 136 Stub Close, Notrealton, NC 00062               | Non-Combustible         | Office       | 1962 | 4    | N    | 414,000    | 304,000    | 27,000    | 745,000   
16  | 4194 Demo Drive, Notrealton, NC 00078              | Joisted Masonry         | Showroom     | 2008 | 1    | Yes  | 1,152,000  | 637,000    | 273,000   | 2,062,000 
17  | 4277 Test Court, Stubbsville, GA 00049             | Non-Combustible         | Machine Shop |      | 1    | No   | 1,278,000  | 619,000    | 448,000   | 2,345,000 
18  | 5567 Trial Parkway, Testville, TX 00089            | Masonry                 | Garage       | 1966 | 1    | Y    | 2,875,000  | 2,441,000  | 809,000   | 6,125,000 
19  | 5985 Stub Close, Exampleport, WA 00015             | Tilt-up Concrete        | Garage       | 1998 | 1    | N    | 2,261,000  | 637,000    | 310,000   | 3,208,000 
20  | 5961 Trial Parkway, Synthfield, IL 00054           | Frame                   | Office       | 1986 | 1    | P    | 456,000    | 71,000     | 180,000   | 707,000   
21  | 5324 Example Street, Mockburg, PA 00011            | Fire Resistive          | Machine Shop | 1992 | 1    | P    | 2,974,000  | 780,000    | 855,000   | 4,609,000 
22  | 4005 Trial Parkway, Stubbsville, GA 00057          | Joisted Masonry         | Showroom     | 1958 | 2    | Y    | 1,748,000  | 880,000    | 416,000   | 3,044,000 
23  | 8720 Stub Close, Mockburg, PA 00075                | Tilt-up Concrete        | Showroom     | 2005 | 1    | No   | 1,917,000  | 278,000    | 506,000   | 2,701,000 
24  | 3120 Placeholder Avenue, Demo Falls, MN 00080      | Masonry                 | Office       | 1943 | 1    | N    | 1,514,000  | 1,222,000  | 434,000   | 3,170,000 
    | TOTAL                                              |                         |              |      |      |      | 41,604,000 | 20,575,000 | 9,523,000 | 71,702,000

Replacement cost values as provided by the insured.

=== Document 3 of 4: Commercial Property loss run, 2025-12-18, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Placeholt Equipment Rental LLC
Policy: CPP4457238   Terms: 2021-04-01 to 2026-04-01
Valued as of: 2025-12-18

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------------+----------+-----------
2021-2022 | 0      | 0.00       | 0.00     | 0.00      
2022-2023 | 0      | 0.00       | 0.00     | 0.00      
2023-2024 | 1      | 9,367.00   | 0.00     | 9,367.00  
2024-2025 | 1      | 219,188.00 | 0.00     | 219,188.00
2025-2026 | 2      | 158,916.00 | 9,279.00 | 168,195.00

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                | Status | Paid        | Reserve | Incurred   
----------+-----------+--------------+--------------------------------------------+--------+-------------+---------+------------
PR-901393 | 2024-2025 | 2024-07-21   | Hail damage to roof and HVAC units         | C      | $219,188.00 | 0.00    | $219,188.00
PR219850  | 2023-2024 | 2023-07-12   | Lightning strike - alarm panel damaged     | Closed | $9,367      | 0       | 9,367      
PR526209  | 2025-2026 | 2025-06-30   | Smoke damage from fire at neighboring unit | Open   | 12,106      | 9,279   | $21,385    
PR783239  | 2025-2026 | 2025-10-26   | Roof damage from snow load                 | CLOSED | 146,810     | 0       | 146,810    

Claims: 4   Total paid: 387,471.00   Total reserve: 9,279.00

=== Document 4 of 4: Broker follow-up email, 2026-02-06, submissions inbox ===
From: Cyrus Demoworth <cyrus36@example.net>
To: submissions@example.com
Date: 2026-02-06
Subject: RE: New business submission - Placeholt Equipment Rental LLC

Hi Quin,

One correction to the SOV we sent: the building value for location 2 (5965 Fixture Way, Placeholder Springs, CO 00005) should read $4,155,000.00, not $3,070,000.00. The insured confirmed this after the appraisal.

Everything else stands.

Cyrus Demoworth
Westmark Specialty Brokers
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-2350 (complaint_uk, layout letter, noise correction, ocr, quoted_thread)

```text
=== Document 1 of 4: Letter (scanned), 24/04/2026, Post room ===
Kemi Templeby
225 Specimen Place
Dummington ZZ99 4BH

18/04/2026

Complaints Department
Demoshire Building Society

Dear Sir or Madam,

I am writing about a money remittance service I made with Demoshire Building Society. The payment went from my account ending 9201. I first noticed the problem on 2026-03-20 when I checked my online banking.

The counter staff were rude and unhelpful. The fees were hidden in the rate. My family received far less than I expected.

Because of this I had to cancel a planned trip. The main reason for my complaint is that the counter staff were rude and unhelpful. Everything I have said can be checked against your own records.

I can send copies of anything you need. I need you to sort out my account so this stops happening.

Sincerely,
Kemi Templeby

=== Document 2 of 4: Email, 21 Apr 2026, Complaints mailbox ===
From: Kemi Templeby <kemi34@example.net>
To: complaints@demoshire.example.com
Date: 21 Apr 2026
Subject: Re: my complaint

I am writing again about my complaint of 2026-04-18. Sorry, I gave the wrong number before: my account number actually ends in 9200, not 9201.

Best,
Kemi Templeby

=== Document 3 of 4: Email, 2026-04-29, Complaints mailbox ===
From: Kemi Templeby <kemi34@example.net>
To: complaints@demoshire.example.com
Date: 29 Apr 2026
Subject: Follow-up

I am following up because this is still not sorted out. If you need to call me, the best time is after six in the evening.

I have kept copies of everything, including screenshots.

Kind regards,
Kemi Templeby

On 2026-04-21, Kemi Templeby wrote:
> From: Kemi Templeby <kemi34@example.net>
> To: complaints@demoshire.example.com
> Date: 21 Apr 2026
> Subject: Re: my complaint
>
> I am writing again about my complaint of 2026-04-18. Sorry, I gave the wrong number before: my account number actually ends in 9200, not 9201.
>
> Best,
> Kemi Templeby

=== Document 4 of 4: Letter (scanned), 13/05/2026, Post room ===
Kemi Templeby
225 Specimen Place
Dummington ZZ99 4BH

7 May 2026

Complaints Department
Demoshire Building Society

Dear Sir or Madam,

I am writing again about my complaint of 29/04/2026. Please reply in writing.

Yours faithfully,
Kemi Templeby
```

Gold: `{"code": ["FCA-MR-02", "FCA-MR-01"]}`

## b-code-r3train-0529 (lob, layout classic-fwd, noise forwarded, thousands)

```text
=== Document 1 of 4: Broker covering email, 02/08/2026, submissions inbox ===
FYI, broker submission below for clearance.

---------- Forwarded message ----------
From: Xia Trialby <xia21@example.net>
Date: 02/08/2026

> From: Mara Synthby <mara58@example.net>
> To: submissions@example.com
> Date: 02/08/2026
> Subject: New business submission - Fakenham-Lowe Printing Co. - eff 04/01/2026
>
> Hi Sami,
>
> Please find attached our new business submission for Fakenham-Lowe Printing Co., which operates commercial printing and packaging from 33 locations.
>
> Lines requested: Property
> Proposed effective date: 04/01/2026
> Requesting a loss limit of $32,000,000.00 per occurrence and $64,000,000.00 in the annual aggregate for flood and earthquake.
> The commercial auto and workers compensation stay with the incumbent and are not part of this submission.
>
> Risk details:
> - Recent acquisitions are included in the schedule; one location is vacant pending sale.
> - Insured carries its own maintenance staff and a written loss control program.
>
> Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
> Happy to set up a call with the CFO if helpful.
>
> Thanks,
> Mara Synthby
> Ironbridge Risk Partners
> (617) 555-0175

=== Document 2 of 4: Schedule of values, 02/08/2026, email attachment ===
Schedule of Values: Fakenham-Lowe Printing Co.
Values in USD 000s (thousands)

Loc # | Street Address                                    | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building | Contents | Business Income | Total TIV
------+---------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+----------+----------+-----------------+----------
1     | 4258 Placeholder Avenue, Fixture City, AZ 00034   | Non-Combustible         | Light Manufacturing | 1960       | 2       | Y           | 1,947    | 1,419    | 377             | 3,743    
2     | 4163 Sample Lane, Fixture City, AZ 00090          | Masonry Non-Combustible | Light Manufacturing | 1957       | 1       | None        | 1,445    | 922      | 448             | 2,815    
3     | 6305 Trial Parkway, Testville, TX 00048           | Frame                   | Light Manufacturing | 1977       | 1       | N           | 414      | 345      | 0               | 759      
4     | 6697 Trial Parkway, Mockburg, PA 00086            | Tilt-up Concrete        | Light Manufacturing | 1974       | 1       | Yes         | 896      | 630      | 337             | 1,863    
5     | 8390 Trial Parkway, Sampleton, OH 00087           | Tilt-up Concrete        | Light Manufacturing |            | 1       | N           | 1,119    | 978      | 190             | 2,287    
6     | 376 Mock Boulevard, Notrealton, NC 00067          | ISO 6 - Fire Resistive  | Light Manufacturing | 1993       | 1       | Full        | 3,225    | 700      | 297             | 4,222    
7     | 6366 Dummy Terrace, Sampleton, OH 00013           | Modified Fire Resistive | Office              | 2006       | 4       | None        | 326      | 286      | 78              | 690      
8     | 3137 Specimen Place, Stubbsville, GA 00073        | Metal Building          | Office              | 1975       |         | 100%        | 581      | 505      | 24              | 1,110    
9     | 1244 Fixture Way, Notrealton, NC 00004            | ISO 6 - Fire Resistive  | Light Manufacturing | 1951       | 1       | Unk         | 2,280    | 1,879    | 526             | 4,685    
10    | 3281 Sample Lane, Testville, TX 00001             | ISO 3 - Non-Combustible | Warehouse           | 2007       | 1       | Partial     | 673      | 451      | 71              | 1,195    
11    | 306 Test Court, Testville, TX 00035               | Fire Resistive          | Light Manufacturing | 2010       | 2       | N           | 425      | 209      | 33              | 667      
12    | 9838 Dummy Terrace, Synthfield, IL 00036          | Masonry Non-Combustible | Office              | 1948       | 3       | No          | 216      | 48       | 19              | 283      
13    | 141 Fixture Way, Placeholder Springs, CO 00090    | Masonry Non-Combustible | Office              | 1958       |         | P           | 806      | 386      | 101             | 1,293    
14    | 4678 Sample Lane, Sampleton, OH 00021             | ISO 6 - Fire Resistive  | Warehouse           | 2014       | 1       | No          | 2,497    | 2,080    | 202             | 4,779    
15    | 9158 Dummy Terrace, Synthfield, IL 00060          | Frame                   | Light Manufacturing | 1982       | 1       | P           | 1,626    | 1,238    | 357             | 3,221    
16    | 6875 Specimen Place, Fixture City, AZ 00016       | ISO 6 - Fire Resistive  | Light Manufacturing | 1962       | 1       | Y           | 2,627    | 416      | 857             | 3,900    
17    | 8925 Stub Close, Synthfield, IL 00042             | Metal Building          | Light Manufacturing | 2019       | 2       | N           | 3,884    | 883      | 844             | 5,611    
18    | 6577 Placeholder Avenue, Synthfield, IL 00087     | Masonry Non-Combustible | Office              | 2018       |         | 100%        | 1,368    | 174      | 296             | 1,838    
19    | 1489 Dummy Terrace, Testville, TX 00089           | Masonry Non-Combustible | Light Manufacturing | 1967       | 1       | N           | 203      | 102      | 29              | 334      
20    | 110 Trial Parkway, Stubbsville, GA 00087          | Modified Fire Resistive | Light Manufacturing | 1965       | 1       | No          | 2,216    | 1,042    | 752             | 4,010    
21    | 460 Example Street, Notrealton, NC 00083          | ISO 2 - Joisted Masonry | Light Manufacturing | 1934       | 1       | Full        | 366      | 21       | 46              | 433      
22    | 5568 Dummy Terrace, Mockburg, PA 00043            | Frame                   | Light Manufacturing | 1962       | 1       | N           | 1,361    | 127      | 146             | 1,634    
23    | 9480 Trial Parkway, Placeholder Springs, CO 00069 | Fire Resistive          | Light Manufacturing | 1971       | 1       | Partial     | 759      | 388      | 209             | 1,356    
24    | 3374 Fixture Way, Testville, TX 00031             | Fire Resistive          | Light Manufacturing | 2007       | 1       | 100%        | 2,282    | 429      | 709             | 3,420    
25    | 2387 Placeholder Avenue, Notrealton, NC 00005     | Non-Combustible         | Office              | 1979       | 4       | Yes         | 1,141    | 556      | 235             | 1,932    
26    | 277 Stub Close, Exampleport, WA 00040             | Masonry Non-Combustible | Office              | 1946       | 4       | 100%        | 1,507    | 231      | 356             | 2,094    
27    | 4372 Stub Close, Fixture City, AZ 00078           | ISO 6 - Fire Resistive  | Light Manufacturing | 2019       | 1       | Yes         | 2,319    | 2,087    | 658             | 5,064    
28    | 9132 Demo Drive, Notrealton, NC 00024             | Masonry                 | Light Manufacturing | 1977       |         | No          | 341      | 140      | 50              | 531      
29    | 6108 Fixture Way, Mockburg, PA 00051              | Tilt-up Concrete        | Light Manufacturing | 2010       | 1       |             | 1,209    | 603      | 454             | 2,266    
30    | 6406 Placeholder Avenue, Sampleton, OH 00011      | Modified Fire Resistive | Light Manufacturing | 1960       | 1       |             | 2,314    | 1,460    | 460             | 4,234    
31    | 5707 Fixture Way, Synthfield, IL 00070            | Fire Resistive          | Light Manufacturing | 1992       | 1       | No          | 3,183    | 2,640    | 924             | 6,747    
32    | 6078 Specimen Place, Fixture City, AZ 00070       | Masonry                 | Light Manufacturing | 1998       | 1       | Y           | 1,259    | 491      | 57              | 1,807    
33    | 6088 Specimen Place, Sampleton, OH 00059          | Masonry                 | Light Manufacturing | 1965       | 2       | P           | 2,086    | 1,503    | 822             | 4,411    
      | TOTAL                                             |                         |                     |            |         |             | 48,901   | 25,369   | 10,964          | 85,234   

Replacement cost values as provided by the insured.

=== Document 3 of 4: Commercial Property loss run, 01/06/2026, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Fakenham-Lowe Printing Co.
Policy: CPP1976812   Terms: 04/01/2022 to 04/01/2026
Valued as of: 01/06/2026

No claims reported for the policy terms shown.

=== Document 4 of 4: Prior coverage summary, 02/08/2026, broker ===
Line                 | Carrier                        | Expiring term from | Limit                  | Premium    
---------------------+--------------------------------+--------------------+------------------------+------------
Commercial Auto      | Testbridge Specialty Insurance | 04/01/2025         | $1,000,000 CSL         | $20,000.00 
Commercial Property  | Sample Indemnity Company       | 04/01/2025         | $85,200,000.00         | $157,100.00
Workers Compensation | Sample Indemnity Company       | 04/01/2025         | Statutory / $1,000,000 | $358,500.00
```

Gold: `{"code": ["LOB-CP"]}`
