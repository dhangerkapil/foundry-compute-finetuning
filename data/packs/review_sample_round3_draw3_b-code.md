# Review sample, round 3 (generator 1.2.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 3. Verdicts are in data/REVIEW.md.

## b-code-r3train-0419 (complaint_uk, layout web_form, noise correction, name_variant, quoted_thread, tone)

```text
=== Document 1 of 5: Web form, 19 Jul 2026, Complaints web form ===
Online complaint form
Submitted: 19 Jul 2026 22:38
Name: Hana Nullberg
Email: hnullberg@example.org
Product: online bank transfer
Describe your complaint: I am writing about an online bank transfer I made with Sampleton Bank UK. The payment went from my account ending 6589. I found out on 23/06/2026, when I looked at my online banking. I phoned you on 6 Jul 2026 and was told there was nothing they could do. On top of that, my payment was held for security checks. Please reply in writing. I have kept copies of everything, including screenshots. If this is not sorted out I will take it further. I would like compensation for the stress this has caused.

=== Document 2 of 5: Email, 21 Jul 2026, Complaints mailbox ===
From: Hana Nullberg <hnullberg@example.org>
To: complaints@sampleton.example.com
Date: 21/07/2026
Subject: Re: my complaint

I am writing again about my complaint of 19 Jul 2026. If you need to call me, the best time is after six in the evening. Everything I have said can be checked against your own records. I cannot believe a bank of your size treats people like this.

Best,
Hana Nullberg

=== Document 3 of 5: Call note, 30 Jul 2026, Contact centre system ===
CALL NOTE | outbound | agent: Ivo Specimen | caller: Mrs Nullberg | 30 Jul 2026 10:25
- Outbound call to customer about the open complaint.
- Identity verified.
- Complaint logged under reference CR/9844224.
- Customer was upset during the call; offered a call back at a better time.
- Advised customer we will write within the usual timescale.

=== Document 4 of 5: Email (outbound), 6 Aug 2026, Customer relations ===
From: Customer Relations <customer.relations@sampleton.example.com>
To: hnullberg@example.org
Date: 06/08/2026
Subject: Your complaint

Dear Mrs Nullberg,

Thank you for contacting us on 19/07/2026 about your concerns. We have passed your complaint to our customer relations team. We are sorry to hear about the problems you have described.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. Please keep this letter, as you may need the reference if you contact us again.

We have enclosed a leaflet that explains how we handle complaints.

Yours sincerely,
Ivo Specimen
Customer Relations
Sampleton Bank UK

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 5 of 5: Email, 09/08/2026, Complaints mailbox ===
From: Hana Nullberg <hnullberg@example.org>
To: complaints@sampleton.example.com
Date: 09/08/2026
Subject: Re: my complaint

I have had no proper answer since 6 Aug 2026, so I am writing again. Sorry, I gave the wrong number before: my account number actually ends in 6588, not 6589. I can send copies of anything you need.

I have been a customer for many years. This is the third time I have had to chase this and frankly I am running out of patience.

Best,
Hana Nullberg
07700 900370

On 6 Aug 2026, Customer Relations wrote:
> From: Customer Relations <customer.relations@sampleton.example.com>
> To: hnullberg@example.org
> Date: 06/08/2026
> Subject: Your complaint
>
> Dear Mrs Nullberg,
>
> Thank you for contacting us on 19/07/2026 about your concerns. We have passed your complaint to our customer relations team. We are sorry to hear about the problems you have described.
>
> We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. Please keep this letter, as you may need the reference if you contact us again.
>
> We have enclosed a leaflet that explains how we handle complaints.
>
> Yours sincerely,
> Ivo Specimen
> Customer Relations
> Sampleton Bank UK
>
> This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.
```

Gold: `{"code": ["FCA-FPS-03"]}`

## b-code-r3train-1886 (complaint_us, layout chat, noise none)

```text
=== Document 1 of 3: Chat transcript, 11 Jul 2026, Demoridge Card Services web chat ===
Chat started July 11, 2026 10:18
Lena (Demoridge Card Services): Hello, you are chatting with Lena. How can I help?
Customer (Otto Exampleton): I am writing about my student loan.
Customer (Otto Exampleton): (loan account ending 0677)
Customer (Otto Exampleton): I found out on 19 Jun 2026, when I looked at my loan statement.
Customer (Otto Exampleton): On top of that, my application is stuck in review.
Customer (Otto Exampleton): They denied my cosigner without reason.
Customer (Otto Exampleton): When I raised this, your staff said it was a system error that would be fixed.
Customer (Otto Exampleton): On top of that, my income share payments are higher than promised.
Customer (Otto Exampleton): Because of this I had to delay paying my rent.
Customer (Otto Exampleton): Please refund the money to my account.
Lena (Demoridge Card Services): I understand. Please go on.
Lena (Demoridge Card Services): Thank you, I have passed this to our complaints team.

=== Document 2 of 3: Email, 16 Jul 2026, Complaints mailbox ===
From: Otto Exampleton <otto.exampleton@example.com>
To: complaints@demoridge.example.com
Date: 07/16/2026
Subject: Re: my complaint

I am writing again about my complaint of July 11, 2026. My loans were transferred and the records are a mess. I have been a customer for many years.

Best,
Otto Exampleton

=== Document 3 of 3: Email (outbound), July 17, 2026, Customer relations ===
From: Customer Relations <customer.relations@demoridge.example.com>
To: otto.exampleton@example.com
Date: 17 Jul 2026
Subject: Your complaint

Dear Mr Exampleton,

Thank you for contacting us on July 11, 2026 about your account. We have logged your complaint under reference CMP-2026-666050. A member of our customer relations team, Xia Samplefield, is now handling your complaint.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. Please keep this letter, as you may need the reference if you contact us again. We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

If you need us to write to you in a different way, for example in large print, please let us know.

Yours sincerely,
Xia Samplefield
Customer Relations
Demoridge Card Services

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.
```

Gold: `{"code": ["CFPB-SL-006", "CFPB-SL-008", "CFPB-SL-001"]}`

## b-code-r3train-0211 (complaint_uk, layout email, noise name_variant)

```text
=== Document 1 of 5: Email, 10/06/2026, Complaints mailbox ===
From: Ines Testwood <ines32@example.net>
To: complaints@sampleton.example.com
Date: 10/06/2026
Subject: Problem with my gadget insurance

I am writing about my gadget insurance. My policy number ends 6931. I found out on 3 Jun 2026, when I looked at my policy documents.

Also, the cover doesn't include accidental damage after all. If you need to call me, the best time is after six in the evening. I expect the money to be paid back to me.

Kind regards,
Ines Testwood

=== Document 2 of 5: Case note (internal), 14/06/2026, Case management system ===
Case note added 14 Jun 2026 by Nia Specimen (complaints handler).
Internal note, not customer facing.
Complaint reference CR/9152459.
Requested statements for the last three months.
Allocated to the investigations queue.
Reviewed the call recordings from the last month.

=== Document 3 of 5: Call note, 19/06/2026, Contact centre system ===
CALL NOTE | inbound | agent: Nia Specimen | caller: INES TESTWOOD | 18/06/2026 09:33
- Customer called in.
- Identity verified.
- Customer asked for written confirmation of the complaint.
- Explained the complaints process and what happens next.
- Customer asked how long the review will take; explained we will write with an update.
- Checked recent transactions with the customer.
- Advised customer we will write within the usual timescale.

=== Document 4 of 5: Call note, 27/06/2026, Contact centre system ===
CALL NOTE | inbound | agent: Nia Specimen | caller: INES TESTWOOD | 26/06/2026 10:55
- Customer called in.
- Identity verified.
- Customer asked how long the review will take; explained we will write with an update.
- Advised that the customer relations team is reviewing the complaint.
- Customer asked for written confirmation of the complaint.

=== Document 5 of 5: Case note (internal), 04/07/2026, Case management system ===
Case note added 4 Jul 2026 by Nia Specimen (complaints handler).
Internal note, not customer facing.
Requested statements for the last three months.
Reviewed the call recordings from the last month.
```

Gold: `{"code": ["FCA-GAD-01"]}`

## b-code-r3train-0339 (lob, layout abbrev, noise none)

```text
=== Document 1 of 3: Broker covering email, 1 Oct 2026, submissions inbox ===
From: Jun Fixtureson <jun.fixtureson@example.net>
To: submissions@example.com
Date: 1 Oct 2026
Subject: New business submission - Mockford Fabrication Inc. - eff 1 Dec 2026

Hi Sami,

Please find attached our new business submission for Mockford Fabrication Inc., which operates metal fabrication and powder coating from 16 locations.

Lines requested: Property
Proposed effective date: 1 Dec 2026
Requesting a loss limit of $27,500,000.00 per occurrence and $55,000,000.00 in the annual aggregate for flood and earthquake.
The workers compensation and commercial auto stay with the incumbent and are not part of this submission.

Risk details:
- Hot work permit program and annual infrared electrical scans in place.
- Central station fire and burglar alarms at all locations.
- Values were trended this year; the insured will sign a statement of values.
- Electrical, plumbing and HVAC updated at most locations since 2010.
- Coastal exposure limited to one location; wind deductible 2% acceptable.

Attachments: Schedule of values; Commercial Property loss run.
Happy to set up a call with the CFO if helpful.

Thanks,
Jun Fixtureson
Copperleaf Brokerage Group
(702) 555-0144

=== Document 2 of 3: Schedule of values, 1 Oct 2026, email attachment ===
Mockford Fabrication Inc. - SOV for new business submission
Values in USD

Loc | Address                                                | Const                   | Occ                 | Yr   | Stry | Spr  | Bldg       | BPP        | BI/EE     | TIV       
----+--------------------------------------------------------+-------------------------+---------------------+------+------+------+------------+------------+-----------+-----------
001 | 5904 Specimen Place, Fixture City, AZ 00048            | Frame                   | Warehouse           | 1970 | 1    | No   | 3,433,000  | 3,062,000  | 1,250,000 | 7,745,000 
002 | 7413 Fixture Way, Demo Falls, MN 00081                 | ISO 3 - Non-Combustible | Office              | 1998 | 1    | N    | 2,291,000  | 1,727,000  | 663,000   | 4,681,000 
003 | 9091 Trial Parkway, Mockburg, PA 00014                 | Non-Combustible         | Light Manufacturing | 1964 | 1    |      | 1,527,000  | 131,000    | 436,000   | 2,094,000 
004 | 186 Demo Drive, Mockburg, PA 00014                     | Tilt-up Concrete        | Machine Shop        | 2008 | 1    | 100% | 2,055,000  | 735,000    | 559,000   | 3,349,000 
005 | 978 Synthetic Road, Testville, TX 00084                | Masonry Non-Combustible | Machine Shop        | 2022 | 1    | No   | 1,706,000  | 1,468,000  | 497,000   | 3,671,000 
006 | 9443 Stub Close, Notrealton, NC 00072                  | ISO 2 - Joisted Masonry | Light Manufacturing | 2021 | 1    | 100% | 1,457,000  | 141,000    | 153,000   | 1,751,000 
007 | 4566 Trial Parkway, Sampleton, OH 00055                | Modified Fire Resistive | Office              | 1960 | 6    | Full | 3,223,000  | 2,032,000  | 586,000   | 5,841,000 
008 | 8615 Demo Drive, Exampleport, WA 00096                 | Modified Fire Resistive | Machine Shop        | 1983 | 1    | N    | 1,636,000  | 1,159,000  | 158,000   | 2,953,000 
009 | 6862 Specimen Place, Stubbsville, GA 00050             | Metal Building          | Machine Shop        | 1989 | 1    | Yes  | 2,641,000  | 171,000    | 256,000   | 3,068,000 
010 | 6914 Placeholder Avenue, Placeholder Springs, CO 00045 | ISO 6 - Fire Resistive  | Machine Shop        | 1998 | 1    | P    | 1,604,000  | 1,127,000  | 399,000   | 3,130,000 
011 | 866 Demo Drive, Mockburg, PA 00007                     | Masonry                 | Light Manufacturing | 1969 | 1    | Full | 2,620,000  | 237,000    | 1,048,000 | 3,905,000 
012 | 7926 Mock Boulevard, Demo Falls, MN 00005              | Frame                   | Light Manufacturing | 2018 | 2    | None | 1,190,000  | 577,000    | 390,000   | 2,157,000 
013 | 7655 Trial Parkway, Notrealton, NC 00003               | Joisted Masonry         | Machine Shop        |      | 1    | Y    | 1,406,000  | 841,000    | 0         | 2,247,000 
014 | 1290 Dummy Terrace, Notrealton, NC 00090               | Masonry                 | Machine Shop        | 1959 | 2    | P    | 826,000    | 366,000    | 252,000   | 1,444,000 
015 | 1500 Mock Boulevard, Placeholder Springs, CO 00002     | Non-Combustible         | Light Manufacturing | 1969 | 1    | N    | 2,495,000  | 2,081,000  | 188,000   | 4,764,000 
016 | 5719 Fixture Way, Synthfield, IL 00021                 | Frame                   | Light Manufacturing | 1970 | 2    | No   | 1,866,000  | 1,576,000  | 665,000   | 4,107,000 
    | TOTAL                                                  |                         |                     |      |      |      | 31,976,000 | 17,431,000 | 7,500,000 | 56,907,000

=== Document 3 of 3: Commercial Property loss run, 16 Sep 2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Mockford Fabrication Inc.
Policy: CP5562980   Terms: 1 Dec 2021 to 1 Dec 2026
Valued as of: 16 Sep 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 2      | 19,401.75  | 0.00      | 19,401.75 
2022-2023 | 2      | 35,733.12  | 0.00      | 35,733.12 
2023-2024 | 2      | 289,754.59 | 0.00      | 289,754.59
2024-2025 | 1      | 194,223.00 | 0.00      | 194,223.00
2025-2026 | 2      | 30,767.00  | 19,323.00 | 50,090.00 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                           | Status | Paid       | Reserve | Incurred  
----------+-----------+--------------+---------------------------------------+--------+------------+---------+-----------
PR-176628 | 2022-2023 | 13 Jun 2023  | Roof leak - water damage to inventory | Closed | $22,426.12 | 0.00    | $22,426.12
PR-819097 | 2021-2022 | 7 Dec 2021   | Delivery truck backed into building   | Closed | $13,950.75 | $0.00   | 13,950.75 
PR-998192 | 2023-2024 | 9 Aug 2024   | Hail damage to roof and HVAC units    | C      | 79,156     | $0      | $79,156   
PR456211  | 2023-2024 | 20 Mar 2024  | Roof damage from snow load            | CLOSED | 210,598.59 | $0.00   | 210,598.59
PR478822  | 2021-2022 | 26 Jul 2022  | Burglary - forced entry, tools stolen | CLOSED | 5,451      | 0       | 5,451     
PR578978  | 2022-2023 | 13 Feb 2023  | Hail damage to roof and HVAC units    | CLOSED | $13,307    | 0       | 13,307    
PR686190  | 2025-2026 | 16 Mar 2026  | Delivery truck backed into building   | OPEN   | $5,565     | 19,323  | $24,888   
PR849348  | 2025-2026 | 22 Jul 2026  | Suspected arson at rear loading dock  | CLOSED | 25,202     | 0       | 25,202    
PR992580  | 2024-2025 | 3 May 2025   | Frozen pipes during cold snap         | Closed | $194,223   | 0       | $194,223  

Claims: 9   Total paid: 569,879.46   Total reserve: 19,323.00
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-0658 (peril, layout classic, noise ocr, subtotal_rows)

```text
=== Document 1 of 4: Broker covering email, 2026-07-13, submissions inbox ===
From: Jun Demoworth <jdemoworth@example.com>
To: submissions@example.com
Date: 2026-07-13
Subject: New business submission - Notreal Cold Storage Corp. - eff 2026-09-01

Hi Sami,

Please find attached our new business submission for Notreal Cold Storage Corp., which operates temperature-controlled storage from 28 locations.

Lines requested: Commercial Property / WC/EL
Proposed effective date: 2026-09-01
Requesting a blanket limit of $156,600,000.00 across all locations.
The general liability stays with the incumbent and is not part of this submission.

Risk details:
- Hot work permit program and annual infrared electrical scans in place.
- Coastal exposure limited to one location; wind deductible 2% acceptable.
- Insured carries its own maintenance staff and a written loss control program.
- No hazardous materials stored above incidental amounts.
- No locations in FEMA special flood hazard areas per the insured.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Jun Demoworth
Copperleaf Specialty Brokers
(512) 555-0139

=== Document 2 of 4: Schedule of values, 2026-07-13, email attachment ===
Notreal Cold Storage Corp. - SOV for new business submission
Values in USD

Loc # | Street Address                                  | Construction            | Occupancy    | Year Built | Stories | Sprinklered | Building    | Contents    | Business Income | Total TIV   
------+-------------------------------------------------+-------------------------+--------------+------------+---------+-------------+-------------+-------------+-----------------+-------------
005   | 4674 Fixture Way, Fixture City, AZ 00099        | Fire Resistive          | Cold Storage | 1937       | 2       | Unk         | $1,822,000  | $874,000    | $448,000        | $3,144,000  
016   | 2794 Stub Close, Fixture City, AZ 00044         | Masonry                 | Cold Storage | 1977       | 1       | Yes         | 6,544,000   | 5,209,000   | 1,298,000       | 13,051,000  
019   | 5786 Mock Boulevard, Fixture City, AZ 00098     | ISO 3 - Non-Combustible | Cold Storage | 1953       | 1       | N           | 1,415,000   | 98,000      | 0               | $1,513,000  
022   | 7704 Sample Lane, Fixture City, AZ 00070        | ISO 2 - Joisted Masonry | Cold Storage |            | 1       | Partial     | $5,476,000  | $1,498,000  | 175,000         | 7,149,000   
      | Subtotal AZ (4 locations)                       |                         |              |            |         |             | $15,257,000 | $7,679,000  | 1,921,000       | 24,857,000  
002   | 5128 Fixture Way, Placeholder Springs, CO 00014 | Tilt-up Concrete        | Office       | 2017       | 1       | Partial     | $2,476,000  | $1,401,000  | $247,000        | 4,124,000   
004   | 8891 Demo Drive, Placeholder Springs, CO 00010  | Non-Combustible         | Cold Storage | 1952       | 1       | Full        | $3,541,000  | $2,267,000  | $436,000        | 6,244,000   
027   | 5841 Sample Lane, Placeholder Springs, CO 00050 | Fire Resistive          | Office       | 2008       | 5       | P           | $6,612,000  | 929,000     | 2,626,000       | 10,167,000  
      | Subtotal CO (3 locations)                       |                         |              |            |         |             | $12,629,000 | 4,597,000   | 3,309,000       | 20,535,000  
011   | 3125 Test Court, Stubbsville, GA 00089          | Non-Combustible         | Cold Storage | 2006       | 1       | N           | $5,232,000  | $1,909,000  | 197,000         | $7,338,000  
017   | 1353 Demo Drive, Stubbsville, GA 00041          | ISO 2 - Joisted Masonry | Cold Storage | 1989       | 2       |             | 2,919,000   | 1,024,000   | 760,000         | 4,703,000   
024   | 4876 Placeholder Avenue, Stubbsville, GA 00090  | ISO 3 - Non-Combustible | Cold Storage | 2020       | 1       | None        | 3,075,000   | $1,492,000  | 936,000         | $5,503,000  
      | Subtotal GA (3 locations)                       |                         |              |            |         |             | $11,226,000 | $4,425,000  | $1,893,000      | $17,544,000 
001   | 7857 Dummy Terrace, Synthfield, IL 00024        | ISO 2 - Joisted Masonry | Warehouse    | 1939       | 1       |             | $5,594,000  | 1,009,000   | $1,001,000      | 7,604,000   
015   | 5146 Specimen Place, Synthfield, IL 00093       | Modified Fire Resistive | Cold Storage | 1993       | 1       | Yes         | 1,028,000   | $203,000    | 207,000         | $1,438,000  
020   | 7657 Example Street, Synthfield, IL 00071       | Joisted Masonry         | Cold Storage |            | 1       | None        | $4,533,000  | 1,402,000   | $1,371,000      | 7,306,000   
      | Subtotal IL (3 locations)                       |                         |              |            |         |             | $11,155,000 | 2,614,000   | $2,579,000      | $16,348,000 
007   | 4505 Sample Lane, Demo Falls, MN 00040          | Non-Combustible         | Warehouse    | 1969       | 1       | Y           | $1,934,000  | 707,000     | $190,000        | $2,831,000  
009   | 3766 Trial Parkway, Demo Falls, MN 00039        | ISO 6 - Fire Resistive  | Office       | 1973       | 1       | No          | $343,000    | 274,000     | $59,000         | $676,000    
013   | 3280 Specimen Place, Demo Falls, MN 00024       | ISO 3 - Non-Combustible | Cold Storage | 2021       | 1       | 100%        | $2,671,000  | $1,075,000  | $179,000        | 3,925,000   
      | Subtotal MN (3 locations)                       |                         |              |            |         |             | 4,948,000   | $2,056,000  | $428,000        | 7,432,000   
008   | 1664 Placeholder Avenue, Notrealton, NC 00035   | Fire Resistive          | Office       | 2005       | 6       | None        | 697,000     | $477,000    | $149,000        | $1,323,000  
      | Subtotal NC (1 locations)                       |                         |              |            |         |             | 697,000     | 477,000     | 149,000         | 1,323,000   
010   | 2118 Trial Parkway, Sampleton, OH 00001         | Frame                   | Cold Storage | 2022       | 2       | Full        | $3,335,000  | 2,315,000   | $1,183,000      | $6,833,000  
      | Subtotal OH (1 locations)                       |                         |              |            |         |             | $3,335,000  | $2,315,000  | 1,183,000       | 6,833,000   
003   | 3926 Example Street, Mockburg, PA 00017         | Masonry Non-Combustible | Cold Storage | 2005       | 1       | Full        | $883,000    | $131,000    | $0              | $1,014,000  
006   | 1439 Demo Drive, Mockburg, PA 00049             | Frame                   | Cold Storage | 1936       | 2       | Yes         | $1,846,000  | $1,282,000  | 274,000         | $3,402,000  
018   | 4267 Fixture Way, Mockburg, PA 00089            | ISO 2 - Joisted Masonry | Vacant       | 1968       | 1       | Full        | $3,102,000  | $0          | 0               | $3,102,000  
      | Subtotal PA (3 locations)                       |                         |              |            |         |             | 5,831,000   | 1,413,000   | 274,000         | $7,518,000  
012   | 869 Stub Close, Testville, TX 00099             | ISO 2 - Joisted Masonry | Cold Storage | 1951       | 1       | N           | 3,323,000   | $2,392,000  | $346,000        | 6,061,000   
021   | 7405 Test Court, Testville, TX 00088            | Frame                   | Cold Storage | 1961       | 1       | P           | 7,685,000   | 2,376,000   | 2,835,000       | 12,896,000  
026   | 9229 Fixture Way, Testville, TX 00004           | Metal Building          | Warehouse    | 1972       | 1       | None        | $6,257,000  | $2,382,000  | $0              | $8,639,000  
      | Subtotal TX (3 locations)                       |                         |              |            |         |             | $17,265,000 | 7,150,000   | 3,181,000       | $27,596,000 
014   | 1399 Stub Close, Exampleport, WA 00071          | ISO 3 - Non-Combustible | Cold Storage | 1969       | 1       |             | $5,261,000  | $519,000    | $839,000        | $6,619,000  
023   | 364 Mock Boulevard, Exampleport, WA 00023       | ISO 6 - Fire Resistive  | Cold Storage | 1969       | 2       | Y           | $3,819,000  | $3,316,000  | 0               | 7,135,000   
025   | 5825 Sample Lane, Exampleport, WA 00077         | Non-Combustible         | Cold Storage | 1997       | 1       | Full        | $3,290,000  | $2,665,000  | 1,278,000       | 7,233,000   
028   | 7696 Fixture Way, Exampleport, WA 00090         | Tilt-up Concrete        | Cold Storage | 1976       |         | No          | $2,962,000  | $1,521,000  | $1,164,000      | $5,647,000  
      | Subtotal WA (4 locations)                       |                         |              |            |         |             | $15,332,000 | $8,021,000  | 3,281,000       | 26,634,000  
      | TOTAL                                           |                         |              |            |         |             | $97,675,000 | $40,747,000 | 18,198,000      | $156,620,000

Replacement cost values as provided by the insured.

=== Document 3 of 4: Commercial Property loss run, 2026-06-27, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REP'ORT - COMMERCIAL PROPERTY
Named insured: Notreal Cold Storage Corp.
Policy: CPP8154793   Terms: 2023-09-01 to 2026-09-01
Valued as of: 2026-06-27

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2023-2024 | 1      | 33,370.05 | 0.00    | 33,370.05
2024-2025 | 0      | 0.00      | 0.00    | O.00     
2025-2O26 | 0      | 0.00      | 0.00    | 0.00     

CLAIM DETAIL
Claim No | Terrn      | Date of Loss | Description                        | Status | Paid      | Reserve | Incurred  
---------+-----------+--------------+------------------------------------+--------+-----------+---------+-----------
PR681360 | 2023-2024 | 2023-12-27   | Canopy collapse under ice and snow | CLOSED | 33,370.05 | $0.00   | $33,370.05

Claims: 1   Total paid: 33,370.05   Total reserve: 0.00

=== Document 4 of 4: Prior coverage summary, 2026-07-13, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium    
---------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Property  | Testbridge Specialty Insurance     | 2025-09-01         | $156,600,000.00         | $230,600.00
General Liability    | Demo Fire and Marine Insurance Co. | 2025-09-01         | $1,000,000 / $2,000,000 | $44,900.00 
Workers Compensation | Example Mutual Insurance Co.       | 2025-09-01         | Statutory / $1,000,000  | $211,800.00
```

Gold: `{"code": ["PRL-WTH-06"]}`

## b-code-r3train-2302 (peril, layout abbrev, noise thousands)

```text
=== Document 1 of 4: Broker covering email, 2026-10-26, submissions inbox ===
From: Elio Ashgrove-Test <elio.ashgrovetest@example.org>
To: submissions@example.com
Date: 2026-10-26
Subject: New business submission - Samplefield Properties Holdings LLC - eff 2026-12-01

Hi Sami,

Please find attached our new business submission for Samplefield Properties Holdings LLC, which operates a portfolio of light industrial, retail and office buildings from 11 locations.

Lines requested: Property / General Liability
Proposed effective date: 2026-12-01
Requesting a blanket limit of $56,500,000.00 across all locations.
The workers compensation stays with the incumbent and is not part of this submission.

Risk details:
- Several locations are leased; the insured is responsible for the building under the lease.
- Electrical, plumbing and HVAC updated at most locations since 2010.
- Coastal exposure limited to one location; wind deductible 2% acceptable.
- No locations in FEMA special flood hazard areas per the insured.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Elio Ashgrove-Test
Bluefield Brokerage Group
(312) 555-0164

=== Document 2 of 4: Schedule of values, 2026-10-26, email attachment ===
Schedule of Values: Samplefield Properties Holdings LLC
Values in USD 000s (thousands)

Loc | Address                                        | Const                   | Occ                       | Yr   | Stry | Spr     | Bldg   | BPP    | BI/EE | TIV   
----+------------------------------------------------+-------------------------+---------------------------+------+------+---------+--------+--------+-------+-------
001 | 4425 Synthetic Road, Exampleport, WA 00096     | Tilt-up Concrete        | Mixed Use - Retail/Office | 1969 | 2    | 100%    | 3,066  | 1,303  | 0     | 4,369 
002 | 1952 Sample Lane, Testville, TX 00028          | Modified Fire Resistive | Office                    |      | 4    | Full    | 1,865  | 1,313  | 514   | 3,692 
003 | 1655 Demo Drive, Testville, TX 00032           | Masonry                 | Light Manufacturing       | 1996 | 1    | 100%    | 4,439  | 3,716  | 0     | 8,155 
004 | 9450 Mock Boulevard, Demo Falls, MN 00013      | Frame                   | Retail Store              |      | 1    | Partial | 355    | 192    | 112   | 659   
005 | 8251 Demo Drive, Sampleton, OH 00016           | Masonry                 | Mixed Use - Retail/Office | 1947 | 3    | Y       | 869    | 253    | 98    | 1,220 
006 | 9567 Sample Lane, Fixture City, AZ 00076       | ISO 3 - Non-Combustible | Retail Store              | 1965 | 1    | No      | 4,829  | 3,226  | 685   | 8,740 
007 | 1349 Demo Drive, Exampleport, WA 00086         | ISO 2 - Joisted Masonry | Light Manufacturing       | 1975 | 1    | Yes     | 5,586  | 5,000  | 688   | 11,274
008 | 7717 Example Street, Exampleport, WA 00058     | Fire Resistive          | Office                    | 2003 | 2    | 100%    | 5,149  | 3,739  | 0     | 8,888 
009 | 8596 Trial Parkway, Synthfield, IL 00048       | Fire Resistive          | Office                    | 1962 | 1    | P       | 1,202  | 1,023  | 480   | 2,705 
010 | 2275 Dummy Terrace, Notrealton, NC 00001       | Tilt-up Concrete        | Retail Store              | 1985 | 2    | 100%    | 2,289  | 1,183  | 507   | 3,979 
011 | 3565 Demo Drive, Placeholder Springs, CO 00072 | Frame                   | Retail Store              | 1971 | 1    | Y       | 1,846  | 773    | 156   | 2,775 
    | TOTAL                                          |                         |                           |      |      |         | 31,495 | 21,721 | 3,240 | 56,456

Values per insured; not appraised.

=== Document 3 of 4: Commercial Property loss run, 2026-10-04, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Samplefield Properties Holdings LLC
Policy: CP3361938   Terms: 2023-12-01 to 2026-12-01
Valued as of: 2026-10-04

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2023-2024 | 6      | 866,788.61 | 9,874.08  | 876,662.69
2024-2025 | 3      | 296,498.68 | 46,245.52 | 342,744.20
2025-2026 | 3      | 418,874.53 | 49,778.10 | 468,652.63

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                | Status | Paid        | Reserve    | Incurred   
----------+-----------+--------------+--------------------------------------------+--------+-------------+------------+------------
PR-246519 | 2023-2024 | 2024-04-21   | Wind damage to roof                        | Closed | $83,585.11  | 0.00       | $83,585.11 
PR-338912 | 2025-2026 | 2026-01-13   | Canopy collapse under ice and snow         | R      | $78,904.19  | $49,778.10 | 128,682.29 
PR-435921 | 2023-2024 | 2024-02-19   | Sprinkler head leakage, no fire            | CLOSED | $152,356.89 | 0.00       | 152,356.89 
PR-633114 | 2024-2025 | 2025-11-26   | Smoke damage from fire at neighboring unit | OPEN   | $5,308.39   | $43,995.46 | $49,303.85 
PR-813965 | 2024-2025 | 2025-08-10   | Pipe burst in restroom                     | Open   | 974.74      | 2,250.06   | 3,224.80   
PR-902406 | 2023-2024 | 2024-01-01   | Hail damage to roof and HVAC units         | Closed | 218,527     | $0         | 218,527    
PR-909851 | 2025-2026 | 2026-07-10   | Hailstorm - skylights broken               | CLOSED | $85,262.24  | 0.00       | $85,262.24 
PR-935598 | 2023-2024 | 2024-05-14   | Hail damage to roof and HVAC units         | R      | $17,989.29  | 9,874.08   | 27,863.37  
PR156046  | 2024-2025 | 2025-05-06   | Suspected arson at rear loading dock       | C      | $290,215.55 | $0.00      | 290,215.55 
PR156706  | 2025-2026 | 2026-06-13   | Hailstorm - skylights broken               | C      | $254,708.10 | $0.00      | $254,708.10
PR652978  | 2023-2024 | 2024-07-19   | Fire - electrical panel                    | Closed | 340,578.30  | $0.00      | $340,578.30
PR721760  | 2023-2024 | 2024-03-17   | Canopy collapse under ice and snow         | C      | $53,752.02  | 0.00       | $53,752.02 

Claims: 12   Total paid: 1,582,161.82   Total reserve: 105,897.70

=== Document 4 of 4: Prior coverage summary, 2026-10-26, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium   
---------------------+------------------------------------+--------------------+-------------------------+-----------
Commercial Property  | Sample Indemnity Company           | 2025-12-01         | $56,500,000.00          | $87,900.00
General Liability    | Mockingbird Assurance Co.          | 2025-12-01         | $1,000,000 / $2,000,000 | $33,100.00
Workers Compensation | Demo Fire and Marine Insurance Co. | 2025-12-01         | Statutory / $1,000,000  | $53,700.00
```

Gold: `{"code": ["PRL-FIR-02", "PRL-FIR-04", "PRL-FIR-06", "PRL-WTH-01", "PRL-WTH-04", "PRL-WTH-06", "PRL-WTR-01", "PRL-WTR-07"]}`

## b-code-r3train-2290 (peril, layout classic-fwd, noise broken_alignment, forwarded, revaluation)

```text
=== Document 1 of 5: Broker covering email, 3 Sep 2026, submissions inbox ===
Forwarding for the underwriting file.

---------- Forwarded message ----------
From: Milo Quillfeather <milo.quillfeather@example.com>
Date: 3 Sep 2026

> From: Tova Dummer <tova.dummer@example.net>
> To: submissions@example.com
> Date: 3 Sep 2026
> Subject: New business submission - Quillfeather Hardware Group, Inc. - eff 1 Oct 2026
>
> Hi Farah,
>
> Please find attached our new business submission for Quillfeather Hardware Group, Inc., which operates a chain of hardware and building supply stores from 18 locations.
>
> Lines requested: Building and Contents
> Proposed effective date: 1 Oct 2026
> Requesting a blanket limit of $56,200,000.00 across all locations.
> The general liability and workers compensation stay with the incumbent and are not part of this submission.
>
> Risk details:
> - Insured carries its own maintenance staff and a written loss control program.
> - No locations in FEMA special flood hazard areas per the insured.
>
> Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
> The account is marketed to three carriers; quotes needed two weeks before inception.
>
> Thanks,
> Tova Dummer
> Bluefield Specialty Brokers
> (919) 555-0173

=== Document 2 of 5: Schedule of values, 3 Sep 2026, email attachment ===
STATEMENT OF VALUES - Quillfeather Hardware Group, Inc.
Values in USD

Loc # | Street Address                                  | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building   | Contents   | Business Income | Total TIV 
------+-------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+------------+------------+-----------------+-----------
001   | 2946 Dummy Terrace, Stubbsville, GA 00013       | Tilt-up Concrete        | Warehouse           | 1972       | 2       | N           | 3,560,000  | 2,188,000  | 985,000         | $6,733,000
002   | 4467 Specimen Place, Demo Falls, MN 00031       | ISO 3 - Non-Combustible | Retail Store        | 2006       | 1       | Partial     | 1,424,000  | $110,000   | $286,000        | $1,820,000
003 | 7052 Trial Parkway, Mockburg, PA 00069 | Tilt-up Concrete | Retail Store | 1969 | 1 | None | $366,000 | 304,000 | 55,000 | $725,000
004   | 1551 Fixture Way, Placeholder Springs, CO 00041 | Joisted Masonry         | Distribution Center | 1987       | 1       | Full        | $1,148,000 | $623,000   | $224,000        | $1,995,000
005   | 1094 Test Court, Sampleton, OH 00076            | Tilt-up Concrete        | Retail Store        | 2019       | 2       | No          | $3,552,000 | 205,000    | $658,000        | 4,415,000 
006   | 3450 Stub Close, Exampleport, WA 00086          | Tilt-up Concrete        | Retail Store        |            | 2       | Partial     | $2,881,000 | $2,138,000 | $266,000        | $5,285,000
007   | 1768 Dummy Terrace, Mockburg, PA 00050          | ISO 2 - Joisted Masonry | Warehouse           | 1943       | 1       | Y           | 855,000    | 68,000     | 219,000         | 1,142,000 
008   | 2791 Fixture Way, Demo Falls, MN 00080          | Fire Resistive          | Retail Store        | 1998       | 1       | No          | 2,193,000  | 254,000    | $135,000        | $2,582,000
009 | 3364 Specimen Place, Sampleton, OH 00009 | ISO 6 - Fire Resistive | Retail Store | 2011 | 1 | Yes | 1,450,000 | $1,267,000 | $571,000 | $3,288,000
010 | 8934 Stub Close, Stubbsville, GA 00080 | ISO 3 - Non-Combustible | Retail Store | 2006 | 1 | N | 3,033,000 | 320,000 | $621,000 | $3,974,000
011   | 8799 Test Court, Sampleton, OH 00089            | Joisted Masonry         | Distribution Center | 2018       | 1       | Y           | 3,811,000  | $720,000   | 385,000         | 4,916,000 
012   | 5447 Placeholder Avenue, Sampleton, OH 00041    | Joisted Masonry         | Retail Store        | 1959       | 1       | P           | $1,371,000 | 274,000    | $179,000        | $1,824,000
013   | 9313 Example Street, Exampleport, WA 00076      | ISO 3 - Non-Combustible | Distribution Center | 2006       | 2       | None        | 554,000    | 383,000    | $73,000         | $1,010,000
014 | 6293 Specimen Place, Mockburg, PA 00054 | Tilt-up Concrete | Warehouse | 2005 | 1 | N | 1,315,000 | $1,069,000 | 0 | $2,384,000
015 | 6191 Placeholder Avenue, Testville, TX 00026 | Modified Fire Resistive | Distribution Center | 1947 | 2 | N | 458,000 | $206,000 | $39,000 | $703,000
016 | 4064 Sample Lane, Fixture City, AZ 00050 | Frame | Retail Store | 1957 | 1 | Yes | 3,269,000 | 431,000 | 263,000 | $3,963,000
017 | 5431 Stub Close, Notrealton, NC 00094 | Non-Combustible | Retail Store | 1975 | 1 | 100% | $3,908,000 | 3,054,000 | 1,155,000 | $8,117,000
018 | 8722 Placeholder Avenue, Mockburg, PA 00020 | Metal Building | Retail Store | 1995 | 1 | Yes | 792,000 | $490,000 | $81,000 | $1,363,000
      | TOTAL                                           |                         |                     |            |         |             | 35,940,000 | 14,104,000 | $6,195,000      | 56,239,000

=== Document 3 of 5: Commercial Property loss run, 11 Aug 2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Quillfeather Hardware Group, Inc.
Policy: CPP6876823   Terms: 1 Oct 2021 to 1 Oct 2026
Valued as of: 11 Aug 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2021-2022 | 1      | 7,938.00   | 0.00    | 7,938.00  
2022-2023 | 3      | 169,809.72 | 0.00    | 169,809.72
2023-2024 | 2      | 44,221.70  | 0.00    | 44,221.70 
2024-2025 | 2      | 250,685.68 | 0.00    | 250,685.68
2025-2026 | 2      | 140,099.84 | 0.00    | 140,099.84

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                               | Status | Paid       | Reserve | Incurred  
----------+-----------+--------------+-------------------------------------------+--------+------------+---------+-----------
PR-237940 | 2022-2023 | 22 Oct 2022  | Sprinkler head leakage, no fire           | CLOSED | 49,533     | $0      | 49,533    
PR-283862 | 2024-2025 | 2 Feb 2025   | Electrical breakdown - switchgear failure | CLOSED | 53,098.68  | 0.00    | 53,098.68 
PR-554154 | 2023-2024 | 22 Dec 2023  | Floor drain backup                        | CLOSED | 18,844.05  | $0.00   | 18,844.05 
PR-596903 | 2025-2026 | 6 Apr 2026   | Wind damage to roof                       | CLOSED | $55,416.84 | $0.00   | $55,416.84
PR-937449 | 2023-2024 | 18 Mar 2024  | Delivery truck backed into building       | CLOSED | $25,377.65 | $0.00   | $25,377.65
PR494349  | 2021-2022 | 14 May 2022  | Sprinkler head leakage, no fire           | C      | $7,938     | $0      | 7,938     
PR571578  | 2025-2026 | 19 Nov 2025  | Hail damage to roof and HVAC units        | C      | $84,683    | 0       | $84,683   
PR589095  | 2022-2023 | 16 Feb 2023  | Hailstorm - skylights broken              | C      | 32,453.53  | 0.00    | 32,453.53 
PR626971  | 2022-2023 | 29 Oct 2022  | Sewer backup in basement                  | CLOSED | 87,823.19  | $0.00   | $87,823.19
PR741785  | 2024-2025 | 30 Dec 2024  | Frozen pipes during cold snap             | Closed | $197,587   | 0       | 197,587   

Claims: 10   Total paid: 612,754.94   Total reserve: 0.00

=== Document 4 of 5: Prior coverage summary, 3 Sep 2026, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium    
---------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Property  | Testbridge Specialty Insurance     | 1 Oct 2025         | $56,200,000.00          | $136,500.00
General Liability    | Example Mutual Insurance Co.       | 1 Oct 2025         | $1,000,000 / $2,000,000 | $29,400.00 
Workers Compensation | Demo Fire and Marine Insurance Co. | 1 Oct 2025         | Statutory / $1,000,000  | $123,800.00

=== Document 5 of 5: Commercial Property loss run (updated valuation), 16 Sep 2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Quillfeather Hardware Group, Inc.
Policy: CPP6876823   Terms: 1 Oct 2021 to 1 Oct 2026
Valued as of: 16 Sep 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------------+----------+-----------
2021-2022 | 1      | 7,938.00   | 0.00     | 7,938.00  
2022-2023 | 3      | 169,809.72 | 0.00     | 169,809.72
2023-2024 | 2      | 44,221.70  | 0.00     | 44,221.70 
2024-2025 | 2      | 250,685.68 | 0.00     | 250,685.68
2025-2026 | 2      | 140,099.84 | 4,331.00 | 144,430.84

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                               | Status | Paid       | Reserve  | Incurred  
----------+-----------+--------------+-------------------------------------------+--------+------------+----------+-----------
PR-237940 | 2022-2023 | 22 Oct 2022  | Sprinkler head leakage, no fire           | C      | 49,533     | $0       | 49,533    
PR-283862 | 2024-2025 | 2 Feb 2025   | Electrical breakdown - switchgear failure | Closed | 53,098.68  | $0.00    | 53,098.68 
PR-554154 | 2023-2024 | 22 Dec 2023  | Floor drain backup                        | Closed | 18,844.05  | $0.00    | $18,844.05
PR-596903 | 2025-2026 | 6 Apr 2026   | Wind damage to roof                       | R      | 55,416.84  | 4,331.00 | 59,747.84 
PR-937449 | 2023-2024 | 18 Mar 2024  | Delivery truck backed into building       | C      | 25,377.65  | $0.00    | 25,377.65 
PR494349  | 2021-2022 | 14 May 2022  | Sprinkler head leakage, no fire           | Closed | 7,938      | $0       | 7,938     
PR571578  | 2025-2026 | 19 Nov 2025  | Hail damage to roof and HVAC units        | CLOSED | $84,683    | 0        | $84,683   
PR589095  | 2022-2023 | 16 Feb 2023  | Hailstorm - skylights broken              | CLOSED | 32,453.53  | 0.00     | 32,453.53 
PR626971  | 2022-2023 | 29 Oct 2022  | Sewer backup in basement                  | C      | $87,823.19 | 0.00     | $87,823.19
PR741785  | 2024-2025 | 30 Dec 2024  | Frozen pipes during cold snap             | CLOSED | $197,587   | 0        | 197,587   

Claims: 10   Total paid: 612,754.94   Total reserve: 4,331.00
```

Gold: `{"code": ["PRL-EQB-02", "PRL-OTH-01", "PRL-WTH-01", "PRL-WTH-04", "PRL-WTH-08", "PRL-WTR-04", "PRL-WTR-07"]}`

## b-code-r3train-0286 (complaint_uk, layout letter, noise name_variant, tone)

```text
=== Document 1 of 5: Letter (scanned), 03/06/2026, Post room ===
Gale Fictor
60 Placeholder Avenue
Fixturby ZZ99 8YP

30/05/2026

Complaints Department
Demoshire Building Society

Dear Sir or Madam,

I am writing about my current account. (account ending 6010) I first noticed the problem on 12/05/2026 when I checked my online banking.

I phoned you on 21 May 2026 and was told it would be sorted within five working days. I can't set up standing orders online.

When I raised this, your staff said someone would call me back the same day. Because of this I had to cancel a planned trip.

Please reply in writing. I have been a customer for many years. I cannot believe a bank of your size treats people like this.

Sincerely,
Gale Fictor

=== Document 2 of 5: Case note (internal), 1 Jun 2026, Case management system ===
Case note added 01/06/2026 by Arlo Testwood (complaints handler).
Internal note, not customer facing.
Complaint reference CR/6198826.
Allocated to the investigations queue.
Next update to the customer due in five working days.

=== Document 3 of 5: Case note (internal), 06/06/2026, Case management system ===
Case note added 6 Jun 2026 by Arlo Testwood (complaints handler).
Internal note, not customer facing.
Asked the payments team for the transfer trace.
Requested statements for the last three months.
Checked the account history; awaiting team leader review.

=== Document 4 of 5: Call note, 11/06/2026, Contact centre system ===
CALL NOTE | inbound | agent: Arlo Testwood | caller: GALE FICTOR | 11 Jun 2026 19:32
- Customer called in.
- Identity verified.
- Customer asked how long the review will take; explained we will write with an update.
- Checked recent transactions with the customer.

=== Document 5 of 5: Letter (scanned), 21 Jun 2026, Post room ===
Gale Fictor
60 Placeholder Avenue
Fixturby ZZ99 8YP

17 Jun 2026

Complaints Department
Demoshire Building Society

Dear Sir or Madam,

I am writing again about my complaint of 11/06/2026. I am really stressed about this and it has kept me up at night.

Sincerely,
Gale Fictor
```

Gold: `{"code": ["FCA-PCA-02"]}`

## b-code-r3train-1506 (complaint_us, layout letter, noise changed_request, correction, ocr, quoted_thread)

```text
=== Document 1 of 5: Letter (scanned), 06/27/2026, Post room ===
Rhea Notreal
6704 Placeholder Avenue
Fixture City,. AZ 00073

06/24/2026

Complaints Department
Sampleton National Bank

Dear Sir or M'adam,

I am writ'ing about my store credit card. (card ending 0949) I found out on May 18, 2026, when I looked at my statement. On top of that, they closed my card without warning.

Because of this I had to spend most of a day` on the phone. Please refund the money to my account.

R`egards,
Rhea Notreal

=== Document 2 of 5: Holding reply letter (copy), 06/29/2026, Correspondence system ===
Sampleton National Bank
Customer Relations

27 Jun 2026

Dear Mx Notreal,

Thank you for contacting us on 24 Jun 2026 about your complaint. We have logged your complaint under reference CMP-2026-278581. If you need us to write to you in a different way, for example in large print, please let us know.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

We may need to contact you for more information, and we may ask to see copies of letters or statements you hold. If anything changes in the meantime, please tell us.

Yours sincerely,
Nia Notreal
Customer Relations
Sampleton National Bank

=== Document 3 of 5: Email, 2 Jul 2026, Complaints mailbox ===
From: Rhea Notreal <rhea50@example.org>
To: complaints@sampleton.example.com
Date: 2 Jul 2026
Subject: Still not resolved

I have had no proper answer since 06/27/2026, so I am writing again. Sorry, I gave the wrong number before: my card number actually ends in 0994, not 0949.

Regards,
Rhea Notreal

=== Document 4 of 5: Email, 07/11/2026, Complaints mailbox ===
From: Rhea Notreal <rhea50@example.org>
To: complaints@sampleton.example.com
Date: July 11, 2026
Subject: Still not resolved

I have had no proper answer since 2 Jul 2026, so I am writing again. If you need to call me, the best time is after six in the evening.

Thanks,
Rhea Notreal

On July 2, 2026, Rhea Notreal wrote:
> From: Rhea Notreal <rhea50@example.org>
> To: complaints@sampleton.example.com
> Date: 2 Jul 2026
> Subject: Still not resolved
>
> I have had no proper answer since 06/27/2026, so I am writing again. Sorry, I gave the wrong number before: my card number actually ends in 0994, not 0949.
>
> Regards,
> Rhea Notreal

=== Document 5 of 5: Email, July 13, 2026, Complaints mailbox ===
From: Rhea Notreal <rhea50@example.org>
To: complaints@sampleton.example.com
Date: 07/13/2026
Subject: Follow-up

I am writing again about my complaint of 11 Jul 2026. Please reply in writing.

Having thought about it, I have changed what I am asking for. Please process my request properly.

Regards,
Rhea Notreal

On July 11, 2026, Rhea Notreal wrote:
> From: Rhea Notreal <rhea50@example.org>
> To: complaints@sampleton.example.com
> Date: July 11, 2026
> Subject: Still not resolved
>
> I have had no proper answer since 2 Jul 2026, so I am writing again. If you need to call me, the best time is after six in the evening.
>
> Thanks,
> Rhea Notreal
>
> On July 2, 2026, Rhea Notreal wrote:
> > From: Rhea Notreal <rhea50@example.org>
> > To: complaints@sampleton.example.com
> > Date: 2 Jul 2026
> > Subject: Still not resolved
> >
> > I have had no proper answer since 06/27/2026, so I am writing again. Sorry, I gave the wrong number before: my card number actually ends in 0994, not 0949.
> >
> > Regards,
> > Rhea Notreal
```

Gold: `{"code": ["CFPB-CC-007"]}`

## b-code-r3train-0155 (peril, layout classic, noise ocr, revaluation)

```text
=== Document 1 of 5: Broker covering email, 7 Apr 2026, submissions inbox ===
From: Esme Stubbington <esme23@example.org>
To: submissions@example.com
Date: 7 Apr 2026
Subject: New business submission - Quillfeather Plastics Corp. - eff 1 Jun 2026

Hi Bea,

Please find attached our new business submission for Quillfeather Plastics Corp., which operates injection-molded plastic components from 10 locations.

Lines requested: Property and Network Security and Privacy
Proposed effective date: 1 Jun 2026
Requesting a blanket limit of $32,300,000.00 across all locations.
The workers compensation and general liability stay with the incumbent and are not part of this submission.

Risk details:
- Roofs replaced at the two oldest buildings in the last five years.
- Central station fire and burglar alarms at all locations.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Esme Stubbington
Ridgeway Insurance Services, Inc.
(415) 555-0168

=== Document 2 of 5: Schedule of values, 7 Apr 2026, email attachment ===
STATEMENT OF VALUES - Quillfeather Plastics Corp.
Values in USD

Loc # | Street Address                             | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building   | Contents   | Business Income | Total TIV 
------+--------------------------------------------+-------------------------+---------------------+------------+---------+-------------+------------+------------+-----------------+-----------
1     | 3240 Trial Parkway, Synthfield, IL 00027   | ISO 6 - Fire Resistive  | Warehouse           | 2022       | 1       | Partial     | $2,656,000 | 272,000    | $332,000        | $3,260,000
2     | 4536 Dummy Terrace, Testville, TX 00054    | Masonry Non-Combustible | Warehouse           | 2018       | 1       | Y           | 3,233,000  | $2,550,000 | $680,000        | 6,463,000 
3     | 7075 Example Street, Exampleport, WA 00033 | Frame                   | Office              | 1930       | 2       | Unk         | $1,413,000 | 188,000    | 547,000         | $2,148,000
4     | 8886 Mock Boulevard, Stubbsville, GA 00011 | Joisted Masonry         | Light Manufacturing | 2011       |         | 100%        | $2,474,000 | $331,000   | $224,000        | $3,029,000
5     | 9408 Trial Parkway, Notrealton, NC 00017   | Tilt-up Concrete        | Light Manufacturing | 1973       | 1       | Yes         | 3,821,000  | 3,196,000  | 1,211,000       | 8,228,000 
6     | 3711 Dummy Terrace, Synthfield, IL 00052   | ISO 2 - Joisted Masonry | Light Manufacturing | 1946       | 1       | N           | 1,456,000  | $185,000   | 0               | $1,641,000
7     | 1135 Stub Close, Notrealton, NC 00063      | Masonry                 | Light Manufacturing | 1964       | 1       | Partial     | $939,000   | $268,000   | $327,000        | $1,534,000
8     | 6545 Specimen Place, Stubbsville, GA 00028 | Fire Resistive          | Light Manufacturing | 1955       | 1       | P           | $1,239,000 | $1,060,000 | 326,000         | $2,625,000
9     | 5508 Demo Drive, Notrealton, NC 00035      | Metal Building          | Light Manufacturing | 2000       | 1       | Yes         | 951,000    | $495,000   | 127,000         | $1,573,000
10    | 1003 Dummy Terrace, Sampleton, OH 00005    | Masonry                 | Light Manufacturing | 2016       | 1       | Y           | 1,240,000  | $320,000   | $279,000        | 1,839,000 
      | TOTAL                                      |                         |                     |            |         |             | 19,422,000 | $8,865,000 | 4,053,000       | 32,340,000

Business income is 12 months BI/EE.

=== Document 3 of 5: Commercial Property loss run, 16 Feb 2026, Demo Fire and Marine Insurance Co. ===
[scanned copy]
Demo Fire and Marine Insurancc Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Quillfeather Plastics Corp.
Policy: CP3936060   Terms: 1 Jun 2021 to 1 Jun 2026
Valued as of: 16 Feb 2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve   | Incurred 
----------+--------+-----------+-----------+----------
2021-2022 | 1      | 83,526.51 | 16,015.12 | 99,541.63
2022-2023 | 0      | 0.00      | 0.00      | 0.00     
2023-2024 | 0      | 0.00      | 0.00      | 0.00     
2024-2025 | 1      | 31,190.00 | 0.00      | 31,190.00
2025-2026 | 2      | 36,419.00 | 0.00      | 36,419.00

CLAIM DETAIL
Claim N.o  | Term      | Date of Loss | Description                            | Status | Paid      | Reserve    | Incurred  
----------+-----------+--------------+----------------------------------------+--------+-----------+------------+-----------
PR-369948 | 2024-2025 | 21 Jun 2024  | Off-premises power outage, income loss | Closed | $31,190   | 0          | $31,190   
PR-462477 | 2025-2026 | 17 Jan 2026  | Fire sprinkler pipe leak               | Closed | 28,693    | 0          | 28,693    
PR-882288 | 2025-2.026 | 11 Jan 2026  | Lightning strike - alarm panel damaged | C      | $7,726    | 0          | 7,726     
PR-920649 | 2021-2022 | 11 Feb 2022  | Hailstorm - skylights broken           | R      | 83,526.51 | $16,015.12 | $99,541.63

Clairns: 4   Total paid: 151,135.51   Total reserve: 16,015.12

=== Document 4 of 5: Prior coverage summary, 7 Apr 2026, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium   
---------------------+------------------------------------+--------------------+-------------------------+-----------
Commercial Property  | Demo Fire and Marine Insurance Co. | 1 Jun 2025         | $32,300,000.00          | $35,600.00
Cyber                | Mockingbird Assurance Co.          | 1 Jun 2025         | $1,000,000              | $14,900.00
General Liability    | Placeholder Casualty Insurance Co. | 1 Jun 2025         | $1,000,000 / $2,000,000 | $31,800.00
Workers Compensation | Mockingbird Assurance Co.          | 1 Jun 2025         | Statutory / $1,000,000  | $71,600.00

=== Document 5 of 5: Commercial Property loss run (updated valuation), 15 Mar 2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Quillfeather Plastics Corp.
Policy: CP3936060   Terms: 1 Jun 2021 to 1 Jun 2026
Valued as of: 15 Mar 2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve   | Incurred 
----------+--------+-----------+-----------+----------
2021-2022 | 1      | 83,526.51 | 16,015.12 | 99,541.63
2022-2023 | 0      | 0.00      | 0.00      | 0.00     
2023-2024 | 0      | 0.00      | 0.00      | 0.00     
2024-2025 | 1      | 31,190.00 | 0.00      | 31,190.00
2025-2026 | 2      | 36,419.00 | 6,950.00  | 43,369.00

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                            | Status | Paid      | Reserve    | Incurred 
----------+-----------+--------------+----------------------------------------+--------+-----------+------------+----------
PR-369948 | 2024-2025 | 21 Jun 2024  | Off-premises power outage, income loss | CLOSED | 31,190    | $0         | 31,190   
PR-462477 | 2025-2026 | 17 Jan 2026  | Fire sprinkler pipe leak               | CLOSED | 28,693    | $0         | $28,693  
PR-882288 | 2025-2026 | 11 Jan 2026  | Lightning strike - alarm panel damaged | R      | 7,726     | 6,950      | $14,676  
PR-920649 | 2021-2022 | 11 Feb 2022  | Hailstorm - skylights broken           | REOPEN | 83,526.51 | $16,015.12 | 99,541.63

Claims: 4   Total paid: 151,135.51   Total reserve: 22,965.12
```

Gold: `{"code": ["PRL-BIT-03", "PRL-WTH-04", "PRL-WTH-05", "PRL-WTR-07"]}`
