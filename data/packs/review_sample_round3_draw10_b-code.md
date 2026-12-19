# Review sample, round 3 (generator 1.7.3)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 10. Verdicts are in data/REVIEW.md.

## b-code-r3train-1124 (lob, layout abbrev, noise broken_alignment, correction)

```text
=== Document 1 of 4: Broker covering email, 21 Jul 2026, submissions inbox ===
From: Farah Mockford <fmockford@bluefield.example.com>
To: submissions@example.com
Date: 21 Jul 2026
Subject: New business submission - Proxley Cold Storage Inc. - eff 1 Oct 2026

Hi Ines,

Please find attached our new business submission for Proxley Cold Storage Inc., which operates temperature-controlled storage from 9 locations, including a distribution center.

Lines requested: Property
Proposed effective date: 1 Oct 2026
Limits to be discussed once the values are confirmed.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Fire and intrusion alarms are monitored by a UL-listed central station.
- The insured leases Locs 4, 7 and 9 on triple-net terms and insures the building there.
- The oldest buildings (Locs 2, 5 and 6) had their roof, wiring and plumbing updated in 2018.
- No locations in FEMA special flood hazard areas per the insured.
- Locs 1 and 8 were acquired in 2025 and are included in the schedule.

Attachments: Schedule of values; Commercial Property loss run.
Loss runs are valued within the last 90 days; let me know if you need anything else.

Thanks,
Farah Mockford
Bluefield Brokerage Group
(201) 555-0146

=== Document 2 of 4: Schedule of values, 21 Jul 2026, email attachment ===
STATEMENT OF VALUES - Proxley Cold Storage Inc.
Values in USD

Loc | Address                                   | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg        | BPP         | BI/EE      | TIV        
----+-------------------------------------------+-------------------------+---------------------+------+------+---------+-------------+-------------+------------+------------
001 | 9424 Sample Lane, Mockburg, PA 00021 | Masonry | Cold Storage |  | 1 | Unk | 6,455,000 | 6,064,000 | 1,185,000 | 13,704,000
002 | 6396 Mock Boulevard, Notrealton, NC 00025 | Masonry                 | Cold Storage        | 1959 | 2    | Partial | 30,740,000  | 30,284,000  | 11,617,000 | 72,641,000 
003 | 534 Mock Boulevard, Notrealton, NC 00055  | Metal Building          | Cold Storage        | 1988 | 1    | Full    | 17,157,000  | 10,354,000  | 2,512,000  | 30,023,000 
004 | 7137 Test Court, Notrealton, NC 00095     | Metal Building          | Distribution Center | 1976 | 1    | None    | 12,655,000  | 8,447,000   | 553,000    | 21,655,000 
005 | 9844 Demo Drive, Testville, TX 00059 | Non-Combustible | Cold Storage | 1957 | 2 | Full | 49,646,000 | 39,016,000 | 0 | 88,662,000
006 | 2508 Test Court, Testville, TX 00042      | Metal Building          | Cold Storage        | 1972 | 1    | Full    | 22,260,000  | 20,294,000  | 6,136,000  | 48,690,000 
007 | 6535 Mock Boulevard, Notrealton, NC 00091 | Masonry Non-Combustible | Cold Storage | 1976 |  | Full | 25,374,000 | 34,980,000 | 9,790,000 | 70,144,000
008 | 4836 Mock Boulevard, Notrealton, NC 00065 | Masonry Non-Combustible | Cold Storage        | 1995 | 1    | Full    | 6,065,000   | 6,656,000   | 1,829,000  | 14,550,000 
009 | 1784 Sample Lane, Testville, TX 00003     | Metal Building          | Cold Storage        |      | 1    | Partial | 6,307,000   | 3,399,000   | 2,280,000  | 11,986,000 
    | TOTAL                                     |                         |                     |      |      |         | 176,659,000 | 159,494,000 | 35,902,000 | 372,055,000

Values per insured; not appraised.

=== Document 3 of 4: Commercial Property loss run, 16 Jun 2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Proxley Cold Storage Inc.
Policy: CP8820707   Terms: 1 Oct 2021 to 1 Oct 2026
Valued as of: 16 Jun 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2021-2022 | 1      | 121,617.00 | 0.00    | 121,617.00
2022-2023 | 1      | 30,338.00  | 0.00    | 30,338.00 
2023-2024 | 0      | 0.00       | 0.00    | 0.00      
2024-2025 | 0      | 0.00       | 0.00    | 0.00      
2025-2026 | 1      | 8,212.40   | 0.00    | 8,212.40  

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                            | Status | Paid       | Reserve | Incurred  
----------+-----------+--------------+----------------------------------------+--------+------------+---------+-----------
PR-756793 | 2022-2023 | 2 Sep 2023   | Off-premises power outage, income loss | Closed | 30,338.00  | 0.00    | 30,338.00 
PR-764070 | 2025-2026 | 7 Nov 2025   | Pipe burst in restroom                 | Closed | 8,212.40   | 0.00    | 8,212.40  
PR-904508 | 2021-2022 | 30 Aug 2022  | Severe hail, roof cover replaced       | Closed | 121,617.00 | 0.00    | 121,617.00

Claims: 3   Total paid: 160,167.40   Total reserve: 0.00

=== Document 4 of 4: Broker follow-up email, 24 Jul 2026, submissions inbox ===
From: Farah Mockford <fmockford@bluefield.example.com>
To: submissions@example.com
Date: 24 Jul 2026
Subject: RE: New business submission - Proxley Cold Storage Inc.

Hi Ines,

Please note a change to the SOV in our submission: the building value for location 002 (6396 Mock Boulevard, Notrealton, NC 00025) should read $25,738,000.00, not $30,740,000.00. We picked up last year's figure by mistake.

All other values are as sent.

Farah Mockford
Bluefield Brokerage Group
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-0081 (complaint_uk, layout letter, noise correction, name_variant, ocr, quoted_thread)

```text
=== Document 1 of 5: Letter (scanned), 12/06/2026, Post room ===
[scan quality: low]
Gus Samplefield
1.53 Synt.hetic Road
Sampleham ZZ99 3HU

06/06/2026

Complaint`s Department
Exampleford Bank plc

Dear Sir or Madam,

I am writing about my Classic current account. My account number ends 3629.

When I called on 04/06/2026, I was told someone would call me back the same day. The branch staff were unhelpful and rude.

I kcep getting passed between` departments. A different  person then told me it was being looked into. I can't set up standing orders online. I ended up having to take an unpaid afternoon off work to deal with it.

I was scammed and the bank only gave back half. Someone emptied my account and  the bank won't refund me. This is the main reason I got in touch. Becausc of this I had to move money from my savings to cover my `bills.

They refused my application to open a current account. I e'ndcd up having to spend a whole af'ternoon on the phone to you.

I want an apology and some compensation for my time.

Yours faithf.ully,
Gus Samplefield

=== Document 2 of 5: Email, 09/06/2026, Complaints mailbox ===
From: Gus Samplefield <gsamplefield@example.com>
To: complaints@exampleford.example.com
Date: 9 Jun 2026
Subject: Re: my complaint

I am following up because this is still not sorted out. Sorry, I gave the wrong number before: my account number actually ends in 3692, not 3629. You have my current contact details on file. Please send any reply to my email address.

Best,
Gus Samplefield
07700 900269

=== Document 3 of 5: Call note, 12/06/2026, Contact centre system ===
CALL NOTE | outbound | agent: Yusuf Draftwell | caller: G. Samplefield | 11 Jun 2026 17:09
- Outbound call to customer about the open complaint.
- Identity verified.
- Talked the customer through the complaints process.
- Customer asked how long the review will take; explained we will write with an update.

=== Document 4 of 5: Email, 16 Jun 2026, Complaints mailbox ===
From: Gus Samplefield <gsamplefield@example.com>
To: complaints@exampleford.example.com
Date: 16/06/2026
Subject: Still not resolved

I have had no proper answer since 09/06/2026, so I am writing again. My salary is paid into this account. My mobile is the best number for me.

Best,
Gus Samplefield

On 9 Jun 2026, Gus Samplefield wrote:
> From: Gus Samplefield <gsamplefield@example.com>
> To: complaints@exampleford.example.com
> Date: 9 Jun 2026
> Subject: Re: my complaint
>
> I am following up because this is still not sorted out. Sorry, I gave the wrong number before: my account number actually ends in 3692, not 3629. You have my current contact details on file. Please send any reply to my email address.
>
> Best,
> Gus Samplefield
> 07700 900269

=== Document 5 of 5: Letter (scanned), 20 Jun 2026, Post room ===
[scan quality: low]
Gus Samplefield
153 Synthetic Road
S`ampleham ZZ99 3HU

18/06/2026

Complaints Department
Exampleford Bank plc

Dear Sir. or Madam,

I have had no proper answer since 16/06/2026, so I am writ'ing again.

Kind regards,
Gus Samplefield
```

Gold: `{"code": ["FCA-PCA-07", "FCA-PCA-06", "FCA-PCA-02", "FCA-PCA-01"]}`

## b-code-r3train-0040 (complaint_us, layout chat, noise ocr)

```text
=== Document 1 of 4: Chat transcript, February 19, 2026, Sampleton Recovery Services web chat ===
Chat started 02/19/2026 16:52
Nia (Sampleton Recovery Services): Hi there, Nia here. How can I help today?
Customer (Bea Demoworth): Hello, I need help with my collection account.
Customer (Bea Demoworth): I first noticed the problem on January 28, 2026 when the calls started.
Customer (Bea Demoworth): They threatened to tell my neighbors.
Nia (Sampleton Recovery Services): That's frustrating, I understand.
Customer (Bea Demoworth): They called my mother about my debt.
Customer (Bea Demoworth): Your representative said the problem would be cleared up by the end of the week.
Customer (Bea Demoworth): They're collecting on a bill that was discharged.
Customer (Bea Demoworth): I already paid this off years ago.
Nia (Sampleton Recovery Services): I see. Go on.
Customer (Bea Demoworth): They pretended to be an attorney.
Customer (Bea Demoworth): The caller lied about the amount I owed.
Customer (Bea Demoworth): I ended up having to spend a whole afternoon on the phone to you.
Customer (Bea Demoworth): I want an apology and some compensation for my time.
Nia (Sampleton Recovery Services): Thanks for explaining. I've passed this to the team that handles complaints.

=== Document 2 of 4: Letter (scanned), 02/25/2026, Post room ===
Bea Demoworth
1903 Mock Bouleva.rd
Exarnpleport, WA 00014

February 20, 2026

Complaints Department
Sampleton Recovery Services

Dear Sir or Madam,

I am writing again about my complaint of February 19, 2026. You have my current con'tact details on file. I am at work during the day, so please call after 6 if you need to.

S'incerely,
Bea Demoworth

=== Document 3 of 4: Email, 02/27/2026, Complaints mailbox ===
From: Bea Demoworth <bea.demoworth@example.com>
To: complaints@sampleton.example.com
Date: February 27, 2026
Subject: Re: my complaint

I have had no proper answer since February 20, 2026, so I am writing again. I have a note of every call, with dates.

Best,
Bea Demoworth

=== Document 4 of 4: Collection account summary (internal), 03/02/2026, Collections system ===
COLLECTION ACCOUNT SUMMARY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Printed: 03/02/2026 by complaints investigation    Currency: USD
Client: Crestwave Wireless (client 1744)    Debt type: Telecommunications

Client account details (from the placement file)
Account opened with client: 06/12/2024
Last payment to client: 02/23/2025
Itemization date: 03/21/2025 (last statement date)
Placed with agency: 09/10/2025

Itemization                                      Amount
Amount owed on itemization date                  107.67
Interest charged since itemization                 0.00
Fees charged since itemization                     0.00
Payments and credits since itemization             0.00
Current amount of the debt                       107.67

Date        Account history
09/10/2025  Account placed by client; placement file loaded
09/11/2025  Address confirmed by skip trace

Calls and messages are logged separately and are not shown.
```

Gold: `{"code": ["CFPB-DC-007", "CFPB-DC-001", "CFPB-DC-004"]}`

## b-code-r3train-0435 (complaint_uk, layout chat, noise name_variant)

```text
=== Document 1 of 5: Chat transcript, 4 Oct 2026, Demoshire Insurance Services web chat ===
Chat started 4 Oct 2026 12:11
Ivo (Demoshire Insurance Services): Hi there, Ivo here. How can I help today?
Customer (Noor Proxley): Hi. I have a problem with my motor policy.
Customer (Noor Proxley): The valuation is well below what similar cars sell for.
Customer (Noor Proxley): I ended up having to use a day of my leave to sort it out.
Customer (Noor Proxley): I'm paying a fortune for very basic cover.
Ivo (Demoshire Insurance Services): Right, I'm adding that to my notes.
Customer (Noor Proxley): The premium is way out of line for what I get.
Customer (Noor Proxley): Because of this I had to use a morning off work waiting on hold.
Customer (Noor Proxley): Nobody updates me on my claim.
Ivo (Demoshire Insurance Services): OK. Anything else?
Customer (Noor Proxley): I've had no courtesy car despite being promised one.
Ivo (Demoshire Insurance Services): Bear with me a moment.
Customer (Noor Proxley): Because of this I had to chase you by phone and email several times.
Ivo (Demoshire Insurance Services): Thanks, I'm just looking at your account now.
Customer (Noor Proxley): I want a proper explanation of why this happened.
Ivo (Demoshire Insurance Services): I've raised this as a complaint for you. The complaints team will be in touch.

=== Document 2 of 5: Call note, 13/10/2026, Contact centre system ===
CALL NOTE | inbound | agent: Uma Demoworth | caller: NOOR PROXLEY | 12/10/2026 17:26
- Customer called in.
- Identity verified.
- Account ending 4199 confirmed.
- Complaint logged under reference CR/1798995.
- Confirmed the policy number and cover dates with the customer.
- Customer asked how long the review will take; explained we will write with an update.
- Explained the complaints process and what happens next.
- Customer asked for written confirmation of the complaint.
- Advised customer we will write within the usual timescale.

=== Document 3 of 5: Email (outbound), 13 Oct 2026, Customer relations ===
From: Customer Relations <customer.relations@demoshire.example.com>
To: noor70@example.net
Date: 13/10/2026
Subject: Your complaint

Dear Noor Proxley,

Thank you for contacting us on 4 Oct 2026 about your concerns. We have passed your complaint to our customer relations team under reference CR/1798995. If anything changes in the meantime, please tell us.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. A member of our customer relations team, Uma Demoworth, is now handling your complaint.

We may need to contact you for more information, and we may ask to see copies of letters or policy documents you hold. Please keep this email, as you may need the reference if you contact us again.

Yours sincerely,
Uma Demoworth
Customer Relations
Demoshire Insurance Services

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 5: Call note, 15 Oct 2026, Contact centre system ===
CALL NOTE | inbound | agent: Uma Demoworth | caller: NOOR PROXLEY | 14/10/2026 19:28
- Customer called again about the open complaint.
- Identity verified.
- Call duration 11 minutes.
- Confirmed contact preferences: email.
- Advised that the customer relations team is reviewing the complaint.

=== Document 5 of 5: Call note, 18/10/2026, Contact centre system ===
CALL NOTE | inbound | agent: Uma Demoworth | caller: N. Proxley | 18 Oct 2026 16:32
- Customer phoned to chase the complaint.
- Identity verified.
- Customer was upset during the call; offered a call back at a better time.
```

Gold: `{"code": ["FCA-MOT-02", "FCA-MOT-03", "FCA-MOT-01"]}`

## b-code-r3train-1709 (lob, layout classic-fwd, noise forwarded)

```text
=== Document 1 of 5: Broker covering email, 14 Jul 2026, submissions inbox ===
Forwarding for the underwriting file.

---------- Forwarded message ----------
From: Gale Placeholt <gplaceholt@example.org>
Date: 14 Jul 2026

> From: Wren Fictor <wfictor@westmarkrisk.example.com>
> To: submissions@example.com
> Date: 14 Jul 2026
> Subject: New business submission - Mockford Hardware Group, Inc. - eff 1 Sep 2026
>
> Hi Kit,
>
> Please find attached our new business submission for Mockford Hardware Group, Inc., which operates a chain of hardware and building supply stores from 9 locations, including a central warehouse.
>
> Lines requested: Property
> Proposed effective date: 1 Sep 2026
> Requesting a loss limit of $21,500,000.00 per occurrence, all perils combined; flood subject to an annual aggregate of the same amount.
>
> Exposures:
> - Property: building, contents and business income values per the attached schedule.
>
> Risk details:
> - All 9 locations have central station fire alarms; burglar alarms at the stores.
> - No locations in FEMA special flood hazard areas per the insured.
> - Maintenance is done by in-house staff at the larger sites and by local contractors elsewhere.
> - 6 of the 9 locations are in Georgia, North Carolina and Texas; the insured accepts a 5% named storm deductible at those locations.
>
> Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
> The account is marketed to three carriers; quotes needed two weeks before inception.
>
> Thanks,
> Wren Fictor
> Westmark Risk Partners
> (512) 555-0136

=== Document 2 of 5: Schedule of values, 14 Jul 2026, email attachment ===
Schedule of Values: Mockford Hardware Group, Inc.
Values in USD

Loc # | Street Address                                | Construction            | Occupancy    | Year Built | Stories | Sprinklered | Building    | Contents    | Business Income | Total TIV  
------+-----------------------------------------------+-------------------------+--------------+------------+---------+-------------+-------------+-------------+-----------------+------------
1     | 545 Test Court, Mockburg, PA 00011            | Joisted Masonry         | Retail Store | 1955       | 1       | 100%        | $4,747,000  | $4,933,000  | $1,078,000      | $10,758,000
2     | 4808 Sample Lane, Notrealton, NC 00071        | ISO 2 - Joisted Masonry | Retail Store | 1961       | 1       | 100%        | 3,577,000   | $3,594,000  | 439,000         | 7,610,000  
3     | 2261 Sample Lane, Mockburg, PA 00029          | ISO 2 - Joisted Masonry | Retail Store | 1954       | 1       | 100%        | 3,280,000   | 1,893,000   | 778,000         | 5,951,000  
4     | 5670 Placeholder Avenue, Notrealton, NC 00081 | Modified Fire Resistive | Retail Store | 1937       | 1       | Partial     | $1,137,000  | 1,077,000   | 395,000         | $2,609,000 
5     | 470 Stub Close, Notrealton, NC 00024          | ISO 3 - Non-Combustible | Retail Store |            | 1       | 100%        | 7,312,000   | 6,934,000   | 1,677,000       | 15,923,000 
6     | 2923 Demo Drive, Mockburg, PA 00008           | ISO 3 - Non-Combustible | Warehouse    | 1984       | 2       | Partial     | $11,814,000 | $3,654,000  | $0              | $15,468,000
7     | 9091 Specimen Place, Testville, TX 00046      | Fire Resistive          | Retail Store | 1993       | 1       | Partial     | 8,164,000   | 8,034,000   | $2,968,000      | $19,166,000
8     | 1719 Stub Close, Notrealton, NC 00015         | ISO 3 - Non-Combustible | Retail Store | 2022       | 1       | Unk         | $3,136,000  | $1,486,000  | $327,000        | 4,949,000  
9     | 229 Demo Drive, Stubbsville, GA 00089         | ISO 2 - Joisted Masonry | Retail Store | 2016       | 1       | None        | $5,903,000  | $6,641,000  | 1,794,000       | 14,338,000 
      | TOTAL                                         |                         |              |            |         |             | 49,070,000  | $38,246,000 | 9,456,000       | 96,772,000 

Values per insured; not appraised.

=== Document 3 of 5: Commercial Property loss run, 3 Jul 2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Mockford Hardware Group, Inc.
Policy: CP6173602   Terms: 1 Sep 2024 to 1 Sep 2026
Valued as of: 3 Jul 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2024-2025 | 7      | 122,063.26 | 22,908.09 | 144,971.35
2025-2026 | 5      | 21,620.32  | 60,434.86 | 82,055.18 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                                   | Status | Paid      | Reserve   | Incurred 
---------+-----------+--------------+-----------------------------------------------+--------+-----------+-----------+----------
PR145988 | 2024-2025 | 30 Aug 2025  | Off-premises utility failure, shutdown        | Open   | 447.26    | 14,500.09 | 14,947.35
PR153422 | 2025-2026 | 6 Jun 2026   | Power surge damaged POS terminals and servers | Closed | 4,851.03  | 0.00      | 4,851.03 
PR222294 | 2025-2026 | 15 Dec 2025  | Air handler fan motor failure                 | Closed | 14,741.00 | 0.00      | 14,741.00
PR222501 | 2025-2026 | 11 Nov 2025  | Wind damage to roof                           | Open   | 0.00      | 39,939.00 | 39,939.00
PR298611 | 2024-2025 | 8 Feb 2025   | Utility outage - closed two days              | Closed | 1,326.00  | 0.00      | 1,326.00 
PR306182 | 2024-2025 | 12 Aug 2025  | Water damage - burst supply pipe              | Closed | 46,940.00 | 0.00      | 46,940.00
PR338952 | 2024-2025 | 12 Jul 2025  | Vandalism - windows smashed overnight         | Open   | 6,533.00  | 8,408.00  | 14,941.00
PR484059 | 2025-2026 | 12 Jan 2026  | Smoke damage from fire at neighboring unit    | Open   | 2,028.29  | 2,078.86  | 4,107.15 
PR491537 | 2025-2026 | 8 Jun 2026   | Electrical fire in rooftop unit               | Open   | 0.00      | 18,417.00 | 18,417.00
PR634975 | 2024-2025 | 14 Apr 2025  | Break-in through rear door, stock stolen      | Closed | 14,080.00 | 0.00      | 14,080.00
PR650068 | 2024-2025 | 5 Jun 2025   | Smoke from adjoining tenant fire              | Closed | 50,239.00 | 0.00      | 50,239.00
PR874064 | 2024-2025 | 26 Mar 2025  | Pipe burst in restroom                        | Closed | 2,498.00  | 0.00      | 2,498.00 

Claims: 12   Total paid: 143,683.58   Total reserve: 83,342.95

=== Document 4 of 5: Commercial Property loss run, 3 Jul 2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Mockford Hardware Group, Inc.
Policy: CP3875987   Terms: 1 Sep 2023 to 1 Sep 2024
Valued as of: 3 Jul 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2023-2024 | 5      | 171,094.35 | 0.00    | 171,094.35

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                               | Status | Paid       | Reserve | Incurred  
----------+-----------+--------------+-------------------------------------------+--------+------------+---------+-----------
PR-181949 | 2023-2024 | 1 Jul 2024   | Broken fitting on domestic water line     | Closed | $47,154.00 | $0.00   | $47,154.00
PR-264379 | 2023-2024 | 16 Jul 2024  | Electrical breakdown - switchgear failure | Closed | $32,585.96 | $0.00   | $32,585.96
PR-364825 | 2023-2024 | 15 Jun 2024  | Sewer line backup into restrooms          | Closed | $52,233.00 | $0.00   | $52,233.00
PR-466238 | 2023-2024 | 1 Jun 2024   | Fire in lighting ballast                  | Closed | $25,113.49 | $0.00   | $25,113.49
PR-859781 | 2023-2024 | 3 Jan 2024   | Main breaker failed, arc damage           | Closed | $14,007.90 | $0.00   | $14,007.90

Claims: 5   Total paid: 171,094.35   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 14 Jul 2026, broker ===
Line                | Carrier                      | Expiring term from | Limit          | Premium    
--------------------+------------------------------+--------------------+----------------+------------
Commercial Property | Example Mutual Insurance Co. | 1 Sep 2025         | $96,800,000.00 | $208,500.00
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-1985 (complaint_uk, layout email, noise correction, quoted_thread)

```text
=== Document 1 of 3: Email, 14/05/2026, Complaints mailbox ===
From: Uma Fictor <uma.fictor@example.org>
To: complaints@demoshire.example.com
Date: 14/05/2026
Subject: Formal complaint

I am writing about an online bank transfer I made with Demoshire Building Society. The payment went from my account ending 7234. I rang your helpline on 13 May 2026. They said there was nothing they could do.

The house deposit was stuck while they verified me. Nobody told me how long the checks would take.

I want an apology and some compensation for my time.

Thanks,
Uma Fictor
07700 900617

=== Document 2 of 3: Email, 19 May 2026, Complaints mailbox ===
From: Uma Fictor <uma.fictor@example.org>
To: complaints@demoshire.example.com
Date: 19/05/2026
Subject: Re: my complaint

I have had no proper answer since 14/05/2026, so I am writing again. My transfer didn't arrive because their system was down. The payment has been pending for hours.

Because of this I had to spend a whole afternoon on the phone to you. Sorry, I gave the wrong number before: my account number actually ends in 7243, not 7234.

Best,
Uma Fictor

On 14 May 2026, Uma Fictor wrote:
> From: Uma Fictor <uma.fictor@example.org>
> To: complaints@demoshire.example.com
> Date: 14/05/2026
> Subject: Formal complaint
>
> I am writing about an online bank transfer I made with Demoshire Building Society. The payment went from my account ending 7234. I rang your helpline on 13 May 2026. They said there was nothing they could do.
>
> The house deposit was stuck while they verified me. Nobody told me how long the checks would take.
>
> I want an apology and some compensation for my time.
>
> Thanks,
> Uma Fictor
> 07700 900617

=== Document 3 of 3: Activity extract (internal), 19/05/2026, Payments platform ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 12/03/2026 to 07/05/2026    Currency: GBP
Printed: 19/05/2026 by complaints investigation

Date        Description                                              Amount     Balance
12/03/2026  Card purchase Elm Road Bakery MOCKCHESTER                -12.07    3,359.00
13/03/2026  Card purchase Lakeview Grocers MOCKCHESTER               -85.31    3,273.69
15/03/2026  Card purchase Harbour Fresh Market MOCKCHESTER           -30.76    3,242.93
16/03/2026  Card purchase Lakeview Grocers MOCKCHESTER              -105.92    3,137.01
16/03/2026  Salary - Westbrook Logistics payroll                   2,142.77    5,279.78
25/03/2026  Card purchase Ridgeway Fuel MOCKCHESTER                  -65.60    5,214.18
26/03/2026  Transfer to Tova Fixtureson                              -74.26    5,139.92
28/03/2026  Card purchase Lakeview Grocers MOCKCHESTER               -35.54    5,104.38
01/04/2026  Card purchase Lakeview Grocers MOCKCHESTER               -48.91    5,055.47
01/04/2026  SO Rent - Oakridge Lettings                             -719.76    4,335.71
03/04/2026  Card purchase Corner Pharmacy MOCKCHESTER                -10.71    4,325.00
07/04/2026  DD Bluewater Energy                                      -79.91    4,245.09
13/04/2026  Salary - Westbrook Logistics payroll                   2,142.77    6,387.86
14/04/2026  Card purchase Corner Pharmacy MOCKCHESTER                -14.43    6,373.43
24/04/2026  Card purchase Corner Pharmacy MOCKCHESTER                 -8.33    6,365.10
29/04/2026  Card purchase Harbour Fresh Market MOCKCHESTER           -21.64    6,343.46
30/04/2026  Card purchase Summit DIY MOCKCHESTER                     -56.15    6,287.31
01/05/2026  SO Rent - Oakridge Lettings                             -719.76    5,567.55
04/05/2026  Card purchase Summit DIY MOCKCHESTER                     -81.59    5,485.96
05/05/2026  DD Bluewater Energy                                      -79.91    5,406.05

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["FCA-FPS-03", "FCA-FPS-02"]}`

## b-code-r3train-1397 (peril, layout abbrev-fwd, noise forwarded)

```text
=== Document 1 of 5: Broker covering email, 08/31/2026, submissions inbox ===
New submission from Westmark Specialty Brokers below, please log and clear.

---------- Forwarded message ----------
From: Luca Proxley <luca.proxley@example.org>
Date: 08/31/2026

> From: Femi Draftwell <fdraftwell@westmarkspecialty.example.com>
> To: submissions@example.com
> Date: 08/31/2026
> Subject: New business submission - Ashgrove-Test Restaurants Holdings LLC - eff 10/01/2026
>
> Hi Gale,
>
> Please find attached our new business submission for Ashgrove-Test Restaurants Holdings LLC, which operates a group of casual dining restaurants from 19 locations, including a commissary kitchen.
>
> Lines requested: Building and Contents and GL
> Proposed effective date: 10/01/2026
> Requesting a blanket limit of $92,900,000.00 across all locations.
> The umbrella stays with the incumbent and is not part of this submission.
>
> Exposures:
> - Property: building, contents and business income values per the attached schedule.
> - General liability: annual gross sales $155,690,000.00; 19 premises.
>
> Risk details:
> - Floors are inspected and logged every two hours during opening hours.
> - The last engineering report is attached to our portal upload, not this email.
>
> Attachments: Schedule of values; Commercial Property loss run; General Liability loss run; Prior coverage summary.
> Happy to set up a call with the CFO if helpful.
>
> Thanks,
> Femi Draftwell
> Westmark Specialty Brokers
> (512) 555-0176

=== Document 2 of 5: Schedule of values, 08/31/2026, email attachment ===
Ashgrove-Test Restaurants Holdings LLC - SOV for new business submission
Values in USD

Loc | Address                                       | Const                   | Occ             | Yr   | Stry | Spr | Bldg       | BPP        | BI/EE      | TIV       
----+-----------------------------------------------+-------------------------+-----------------+------+------+-----+------------+------------+------------+-----------
001 | 100 Stub Close, Synthfield, IL 00074          | Joisted Masonry         | Restaurant      | 1990 | 1    |     | 2,741,000  | 818,000    | 718,000    | 4,277,000 
002 | 7960 Trial Parkway, Synthfield, IL 00096      | Masonry                 | Restaurant      | 1941 | 1    | N   | 2,162,000  | 997,000    | 651,000    | 3,810,000 
003 | 9512 Fixture Way, Synthfield, IL 00077        | Tilt-up Concrete        | Restaurant      | 1973 | 1    | P   | 1,862,000  | 545,000    | 483,000    | 2,890,000 
004 | 8358 Specimen Place, Synthfield, IL 00060     | ISO 3 - Non-Combustible | Restaurant      | 1978 | 2    | N   | 3,946,000  | 1,802,000  | 991,000    | 6,739,000 
005 | 2627 Placeholder Avenue, Synthfield, IL 00041 | Non-Combustible         | Restaurant      | 1973 | 1    |     | 1,156,000  | 247,000    | 268,000    | 1,671,000 
006 | 3327 Demo Drive, Synthfield, IL 00053         | Non-Combustible         | Restaurant      | 1963 | 1    | N   | 1,966,000  | 632,000    | 537,000    | 3,135,000 
007 | 8388 Trial Parkway, Synthfield, IL 00068      | Joisted Masonry         | Restaurant      | 1938 | 1    | Y   | 2,511,000  | 663,000    | 589,000    | 3,763,000 
008 | 4489 Trial Parkway, Synthfield, IL 00004      | Masonry Non-Combustible | Restaurant      | 2021 | 2    | Y   | 6,656,000  | 2,319,000  | 1,632,000  | 10,607,000
009 | 3798 Synthetic Road, Synthfield, IL 00039     | Masonry                 | Restaurant      | 2000 | 1    | N   | 2,051,000  | 606,000    | 462,000    | 3,119,000 
010 | 3381 Specimen Place, Synthfield, IL 00038     | Masonry Non-Combustible | Restaurant      | 2003 | 1    | Y   | 1,218,000  | 244,000    | 363,000    | 1,825,000 
011 | 6817 Dummy Terrace, Synthfield, IL 00027      | Masonry Non-Combustible | Restaurant      | 1994 | 2    |     | 3,232,000  | 1,556,000  | 364,000    | 5,152,000 
012 | 2823 Test Court, Synthfield, IL 00005         | Joisted Masonry         | Food Processing | 1981 | 1    | P   | 6,077,000  | 8,111,000  | 0          | 14,188,000
013 | 7347 Test Court, Synthfield, IL 00094         | Non-Combustible         | Restaurant      | 2017 | 2    | N   | 3,189,000  | 1,489,000  | 916,000    | 5,594,000 
014 | 7965 Specimen Place, Synthfield, IL 00088     | Tilt-up Concrete        | Restaurant      | 2010 | 1    | Y   | 1,485,000  | 483,000    | 471,000    | 2,439,000 
015 | 9692 Synthetic Road, Synthfield, IL 00043     | Modified Fire Resistive | Restaurant      | 1946 | 1    | P   | 3,147,000  | 1,368,000  | 827,000    | 5,342,000 
016 | 6810 Sample Lane, Synthfield, IL 00038        | Tilt-up Concrete        | Restaurant      | 1979 | 2    | P   | 3,897,000  | 1,933,000  | 446,000    | 6,276,000 
017 | 3193 Stub Close, Synthfield, IL 00021         | Tilt-up Concrete        | Restaurant      | 1998 | 2    | N   | 3,957,000  | 1,299,000  | 1,455,000  | 6,711,000 
018 | 8748 Sample Lane, Synthfield, IL 00074        | Fire Resistive          | Restaurant      | 1929 |      | Y   | 2,098,000  | 694,000    | 400,000    | 3,192,000 
019 | 6872 Synthetic Road, Synthfield, IL 00019     | Tilt-up Concrete        | Restaurant      | 2010 | 1    | N   | 1,497,000  | 470,000    | 167,000    | 2,134,000 
    | TOTAL                                         |                         |                 |      |      |     | 54,848,000 | 26,276,000 | 11,740,000 | 92,864,000

Business income is 12 months BI/EE.

=== Document 3 of 5: Commercial Property loss run, 08/04/2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Ashgrove-Test Restaurants Holdings LLC
Policy: CPP1761599   Terms: 10/01/2021 to 10/01/2026
Valued as of: 08/04/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2021-2022 | 0      | 0.00       | 0.00    | 0.00      
2022-2023 | 1      | 2,521.00   | 0.00    | 2,521.00  
2023-2024 | 0      | 0.00       | 0.00    | 0.00      
2024-2025 | 2      | 214,244.60 | 0.00    | 214,244.60
2025-2026 | 0      | 0.00       | 0.00    | 0.00      

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                               | Status | Paid       | Reserve | Incurred  
---------+-----------+--------------+-------------------------------------------+--------+------------+---------+-----------
PR411154 | 2024-2025 | 03/23/2025   | Canopy collapse under ice and snow        | CLOSED | 204,547.77 | 0.00    | 204,547.77
PR644623 | 2024-2025 | 07/21/2025   | Roof drain blocked, water through ceiling | CLOSED | 9,696.83   | 0.00    | 9,696.83  
PR874704 | 2022-2023 | 04/16/2023   | Water damage - burst supply pipe          | CLOSED | 2,521.00   | 0.00    | 2,521.00  

Claims: 3   Total paid: 216,765.60   Total reserve: 0.00

=== Document 4 of 5: General Liability loss run, 08/04/2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Ashgrove-Test Restaurants Holdings LLC
Policy: CGL7872076   Terms: 10/01/2021 to 10/01/2026
Valued as of: 08/04/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 3      | 199,229.60 | 0.00      | 199,229.60
2022-2023 | 2      | 96,417.00  | 0.00      | 96,417.00 
2023-2024 | 2      | 21,180.98  | 289.10    | 21,470.08 
2024-2025 | 1      | 53,354.00  | 21,994.00 | 75,348.00 
2025-2026 | 2      | 0.00       | 91,298.09 | 91,298.09 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                     | Status | Paid        | Reserve    | Incurred   
----------+-----------+--------------+-------------------------------------------------+--------+-------------+------------+------------
GL-143270 | 2022-2023 | 10/02/2022   | Fall on stairs - handrail loose                 | CLOSED | $94,109.00  | $0.00      | $94,109.00 
GL-205663 | 2023-2024 | 09/22/2024   | Delivery driver slipped on loading dock         | REOPEN | $1,854.51   | $289.10    | $2,143.61  
GL-209025 | 2025-2026 | 11/14/2025   | Trip and fall in parking lot                    | OPEN   | $0.00       | $32,952.09 | $32,952.09 
GL-209070 | 2023-2024 | 12/12/2023   | Customer fell on wet floor                      | CLOSED | $19,326.47  | $0.00      | $19,326.47 
GL-416302 | 2022-2023 | 09/18/2023   | Visitor tripped on floor mat                    | CLOSED | $2,308.00   | $0.00      | $2,308.00  
GL-597884 | 2021-2022 | 04/03/2022   | Trip and fall in parking lot                    | CLOSED | $103,841.35 | $0.00      | $103,841.35
GL-693001 | 2025-2026 | 03/14/2026   | Customer slipped on ice at entrance             | OPEN   | $0.00       | $58,346.00 | $58,346.00 
GL-735634 | 2021-2022 | 04/01/2022   | Customer alleges illness from food product      | CLOSED | $52,682.00  | $0.00      | $52,682.00 
GL-756564 | 2024-2025 | 01/18/2025   | Product liability - customer injured by product | REOPEN | $53,354.00  | $21,994.00 | $75,348.00 
GL-912092 | 2021-2022 | 03/04/2022   | Customer fell on wet floor                      | CLOSED | $42,706.25  | $0.00      | $42,706.25 

Claims: 10   Total paid: 370,181.58   Total reserve: 113,581.19

=== Document 5 of 5: Prior coverage summary, 08/31/2026, broker ===
Line                | Carrier                            | Expiring term from | Limit                   | Premium    
--------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Property | Demo Fire and Marine Insurance Co. | 10/01/2025         | $92,900,000.00          | $191,500.00
General Liability   | Placeholder Casualty Insurance Co. | 10/01/2025         | $1,000,000 / $2,000,000 | $190,900.00
Umbrella            | Example Mutual Insurance Co.       | 10/01/2025         | $5,000,000              | $27,300.00
```

Gold: `{"code": ["PRL-LIA-01", "PRL-LIA-02", "PRL-WTH-06", "PRL-WTR-01", "PRL-WTR-03"]}`

## b-code-r3train-2059 (peril, layout abbrev, noise correction, ocr)

```text
=== Document 1 of 5: Broker covering email, 22 Oct 2025, submissions inbox ===
From: Hana Synthby <hsynthby@copperleafspecialty.example.com>
To: submissions@example.com
Date: 22 Oct 2025
Subject: New business submission - Specimen Logistics Inc. - eff 1 Jan 2026

Hi Noor,

Please find attached our new business submission for Specimen Logistics Inc., which operates regional warehousing and third-party logistics from 26 locations, including the head office and a truck garage.

Lines requested: Commercial Property / Workers Compensation
Proposed effective date: 1 Jan 2026
Requesting a blanket limit of $948,800,000.00 across all locations.
The general liability stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- Workers compensation: estimated annual payroll $80,042,000.00 (office and clerical $5,523,000.00, warehouse $57,372,000.00, drivers $17,147,000.00); experience mod 0.96.
Loss runs for the workers compensation are requested from the incumbent and will follow.

Risk details:
- Forklift and machine operators are trained and recertified every three years.
- The insured leases Locs 1, 4, 5, 11, 15, 20 and 26 on triple-net terms and insures the building there.
- A safety committee meets monthly and a return-to-work program is in place.
- The oldest building (Loc 13) had its roof, wiring and plumbing updated in 2020.
- A facilities manager covers all 26 sites; preventive maintenance is logged in a work-order system.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Loss runs are valued within the last 90 days; let me know if you need anything else.

Thanks,
Hana Synthby
Copperleaf Specialty Brokers
(201) 555-0127

=== Document 2 of 5: Schedule of values, 22 Oct 2025, email attachment ===
Specimen Logistics Inc. - SOV for new business submission
Values in USD

Loc | Address                                   | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg        | BPP         | BI/EE       | TIV        
----+-------------------------------------------+-------------------------+---------------------+------+------+---------+-------------+-------------+-------------+------------
1   | 1863 Sample Lane, Demo Falls, MN 00050    | Masonry Non-Combustible | Warehouse           |      | 1    | Unk     | 16,286,000  | 19,838,000  | 5,690,000   | 41,814,000 
2   | 9576 Dummy Terrace, Demo Falls, MN 00008  | Masonry Non-Combustible | Distribution Center | 1997 | 1    | Full    | 30,163,000  | 20,525,000  | 9,029,000   | 59,717,000 
3   | 6023 Test Court, Demo Falls, MN 00031     | ISO 2 - Joisted Masonry | Warehouse           | 2010 | 2    | Partial | 31,155,000  | 12,579,000  | 10,114,000  | 53,848,000 
4   | 8346 Synthetic Road, Demo Falls, MN 00098 | Tilt-up Concrete        | Warehouse           | 2015 | 1    | None    | 2,465,000   | 1,502,000   | 550,000     | 4,517,000  
5   | 1750 Example Street, Demo Falls, MN 00077 | Non-Combustible         | Warehouse           | 1961 | 1    | None    | 4,815,000   | 4,157,000   | 1,760,000   | 10,732,000 
6   | 5931 Sample Lane, Demo Falls, MN 00076    | Metal Building          | Distribution Center | 1966 | 1    | Full    | 9,098,000   | 13,480,000  | 2,398,000   | 24,976,000 
7   | 7609 Dummy Terrace, Demo Falls, MN 00086  | ISO 6 - Fire Resistive  | Warehouse           | 1987 | 2    | Full    | 35,528,000  | 52,970,000  | 7,723,000   | 96,221,000 
8   | 6666 Trial Parkway, Demo Falls, MN 00082  | Joisted Masonry         | Warehouse           | 1953 | 2    | Full    | 11,845,000  | 17,673,000  | 2,454,000   | 31,972,000 
9   | 3963 Synthetic Road, Demo Falls, MN 00085 | Metal Building          | Distribution Center | 2000 | 2    | Full    | 13,580,000  | 15,366,000  | 2,468,000   | 31,414,000 
10  | 3580 Synthetic Road, Demo Falls, MN 00008 | Joisted Masonry         | Office              | 1983 | 1    | Partial | 2,495,000   | 479,000     | 63,000      | 3,037,000  
11  | 4703 Dummy Terrace, Demo Falls, MN 00013  | Joisted Masonry         | Distribution Center | 2022 | 1    | Full    | 30,379,000  | 28,593,000  | 7,652,000   | 66,624,000 
12  | 2495 Mock Boulevard, Demo Falls, MN 00085 | Masonry                 | Warehouse           | 1942 | 1    | Full    | 8,044,000   | 5,106,000   | 1,336,000   | 14,486,000 
13  | 5316 Demo Drive, Demo Falls, MN 00046     | Masonry Non-Combustible | Distribution Center | 1940 | 2    | Full    | 60,763,000  | 19,115,000  | 11,884,000  | 91,762,000 
14  | 9325 Synthetic Road, Demo Falls, MN 00095 | Masonry                 | Warehouse           | 1967 | 1    | Full    | 4,804,000   | 2,224,000   | 1,902,000   | 8,930,000  
15  | 5395 Dummy Terrace, Demo Falls, MN 00081  | Joisted Masonry         | Garage              | 2005 | 1    | None    | 915,000     | 710,000     | 21,000      | 1,646,000  
16  | 3048 Stub Close, Demo Falls, MN 00011     | Masonry                 | Warehouse           | 1997 | 1    | Full    | 15,455,000  | 20,789,000  | 2,479,000   | 38,723,000 
17  | 9891 Example Street, Demo Falls, MN 00005 | Non-Combustible         | Warehouse           | 1954 | 1    | Full    | 10,140,000  | 10,377,000  | 2,434,000   | 22,951,000 
18  | 2149 Dummy Terrace, Demo Falls, MN 00080  | Tilt-up Concrete        | Distribution Center | 1981 | 1    | Full    | 24,085,000  | 23,880,000  | 8,465,000   | 56,430,000 
19  | 3169 Specimen Place, Demo Falls, MN 00042 | Tilt-up Concrete        | Warehouse           | 1982 | 1    | None    | 5,890,000   | 3,959,000   | 2,315,000   | 12,164,000 
20  | 2424 Sample Lane, Demo Falls, MN 00046    | ISO 6 - Fire Resistive  | Distribution Center | 2014 | 1    | Full    | 33,097,000  | 49,491,000  | 4,428,000   | 87,016,000 
21  | 8202 Mock Boulevard, Demo Falls, MN 00052 | Joisted Masonry         | Warehouse           | 2019 | 1    | Full    | 19,445,000  | 23,861,000  | 4,265,000   | 47,571,000 
22  | 8603 Mock Boulevard, Demo Falls, MN 00030 | ISO 6 - Fire Resistive  | Warehouse           | 2021 | 1    | None    | 11,255,000  | 5,114,000   | 1,365,000   | 17,734,000 
23  | 2131 Synthetic Road, Demo Falls, MN 00068 | Metal Building          | Warehouse           | 2001 | 2    | 100%    | 15,561,000  | 7,804,000   | 3,784,000   | 27,149,000 
24  | 5887 Mock Boulevard, Demo Falls, MN 00039 | ISO 3 - Non-Combustible | Distribution Center |      | 1    | None    | 8,347,000   | 4,576,000   | 2,325,000   | 15,248,000 
25  | 5365 Sample Lane, Demo Falls, MN 00083    | Tilt-up Concrete        | Distribution Center | 1991 | 1    | Partial | 28,354,000  | 13,183,000  | 9,345,000   | 50,882,000 
26  | 9605 Synthetic Road, Demo Falls, MN 00060 | ISO 3 - Non-Combustible | Warehouse           | 2001 | 2    | 100%    | 12,949,000  | 15,042,000  | 3,247,000   | 31,238,000 
    | TOTAL                                     |                         |                     |      |      |         | 446,913,000 | 392,393,000 | 109,496,000 | 948,802,000

=== Document 3 of 5: Commercial Property loss run, 15 Sep 2025, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Specimen Logistics Inc.
Policy: CP9056228   Terms: 1 Jan 2022 to 1 Jan 2026
Valued as of: 15 Sep 2025

SUMMARY BY TERM
Term      | Claims | Paid  
    | Reserve | Incurred  
----------+--------+------------+---------+-----------
2022-2023 | 3      | 258,987.71 | 0.00    | 258,987.71
2023-2024 | 4   
  | 237,208.27 | 0.00    | 237,208.27
2O24-2025 | 3      | 252,746.66 | 0.00    | 252,746.66
2025-2026 | 1      | 83,631.41  | 0.00    | 83,631.41 

CLAIM DETAIL
Claim No | Term      | D'ate of Loss | Description                                | Status | Paid        | Reserve | Incurred   
---------+-----------+--------------+--------------------------------------------+--------+-------------+---------+------------
PR173929 |. 2024-2025 | 24 Jan 2024  | Arson - fire set at rear door overnight    | Closed | $215,394.36 | $0.00   | $215,394.36
PR215153 | 2024-2025 | 2 Dec 2024   | Copper line split in mechanical room       | Closed | $14,108.85  | $0.00   | $14,108.85  
PR394737 | 2025-2026 | 23 May 2025  | Hail damage to roof and HVAC units         | Closed | $83,631.41  | $0.00   | $83,631.41 
PR465207 | 2023-2024 | 8 Jul 2023   | Golf-ball hail - roof and gutters          | Closed | $56,161.27  | $0.00   | $56,161.27 
PR494058 | 2024-2025 | 26 Jul 2024  | Smoke damage from fire at neighboring unit | Closed | $23,243.45  | $0.00   | $23,243.45 
PR555730 | 2023-2024 | 22 Jul 2023  | Lightning strike - alarm panel damaged     | Closed | $12,877.00  | $0.00   | $12,877.00 
PR717510 | 2023-2024 | 7 Nov 2023   | Sprinkler branch line froze and split      | Closed | $162,753.00 | $0.00   | $162,753.00
PR722121 | 2023-2024 | 9 Nov 2023   | Toilet supply line failed overnight        | Closed | $5,417.00   | $0.00   | $5,417.00  
PR898096 | 2022-2023 | 25 Aug 2022  | Hail dented metal roof panels              | Closed | $43,727.40  | $0.00   | $43,727.40 
PR980961 | 2022-2023 | 25 Jun 2022  | Rain entered at failed roof flashing       | Closed | $149,580.00 | $0.00   | $149,580.00
PR992818 | 2022-2023 | 16 May 2022  | Off-premises utility failure, shutdown     | Closed | $65,680.31  | $0.00   | $65,680.31 

Claims: 11   Total paid: 832,574..05   Total reserve: 0.00

=== Document 4 of 5: Prior coverage summary, 22 Oct 2025, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium      
---------------------+------------------------------------+--------------------+-------------------------+--------------
Commercial Property  | Testbridge Specialty Insurance     | 1 Jan 2025         | $948,800,000.00         | $2,035,600.00
General Liability    | Mockingbird Assurance Co.          | 1 Jan 2025         | $1,000,000 / $2,000,000 | $2,413,100.00
Workers Compensation | Placeholder Casualty Insurance Co. | 1 Jan 2025         | Statutory / $1,000,000  | $3,209,900.00

=== Document 5 of 5: Broker follow-up email, 27 Oct 2025, submissions inbox ===
From: Hana Synthby <hsynthby@copperleafspecialty.example.com>
To: submissions@example.com
Date: 27 Oct 2025
Subject: RE: New business submission - Specimen Logistics Inc.

Hi Noor,

Please note a change to the SOV in our submission: the contents value for location 15 (5395 Dummy Terrace, Demo Falls, MN 00081) should read $579,000.00, not $710,000.00. We copied the wrong column when we built the schedule.

All other values are as sent.

Hana Synthby
Copperleaf Specialty Brokers
```

Gold: `{"code": ["PRL-BIT-03", "PRL-FIR-04", "PRL-FIR-06", "PRL-WTH-04", "PRL-WTH-05", "PRL-WTH-08", "PRL-WTR-01", "PRL-WTR-03"]}`

## b-code-r3train-0573 (complaint_us, layout chat, noise ocr, tone)

```text
=== Document 1 of 5: Chat transcript, April 20, 2026, Exampleford Bank web chat ===
Chat started April 20, 2026 13:50
Jory (Exampleford Bank): Hello, you are chatting with Jory. How can I help?
Jory (Exampleford Bank): To check it's you, can you give me your full name and ZIP code?
Customer (Ines Specimen): Ines Specimen, 00073
Jory (Exampleford Bank): Thanks, that's all fine. Go ahead.
Customer (Ines Specimen): Hi, this is about my store credit card with Exampleford Bank.
Customer (Ines Specimen): I lost my job and can't make the minimum.
Customer (Ines Specimen): The autopay pulled the wrong amount.
Jory (Exampleford Bank): OK. Anything else?
Customer (Ines Specimen): The website won't take my payment.
Customer (Ines Specimen): On the phone they said it was being looked into.
Customer (Ines Specimen): Because of this I had to take time off work to sort it out.
Jory (Exampleford Bank): Right, I'm adding that to my notes.
Customer (Ines Specimen): I cannot believe a company of your size treats people like this.
Customer (Ines Specimen): An apology would be a start, and I think some compensation for my time is fair.
Jory (Exampleford Bank): OK, I've put this through as a complaint. Is there anything else I can help with today?

=== Document 2 of 5: Email (outbound), 04/22/2026, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: ines80@example.com
Date: April 22, 2026
Subject: Your complaint

Dear Ines Specimen,

Thank you for contacting us on April 20, 2026 about your card. We have logged your complaint under reference CMP-2026-236239.

If anything changes in the meantime, please tell us. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. You can call us on (617) 555-0181 between 8am and 8pm, Monday to Saturday. A member of our customer relations team, Hugo Trialby, is now handling your complaint.

We are sorry to hear about the problems you have described.

Yours sincerely,
Hugo Trialby
Customer Relations
Exampleford Bank

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 5: Letter (scanned), 05/04/2026, Post room ===
[scan quality: low]
Ines Specimen
6956 Mock. Boulevard
Sampleton, OH 00073

May 1, 2026

Complaints Depar.tment
Exampleford Bank

Dear Sir or Madam,

I am getting back to you becausc the problem has not gone away. (card ending 0951) The card stopped working while I was traveling. My card keeps getting declined.

This is the main reason for my complaint. I saved the email's and screenshots, so | can show you what happened.

I would appreciate a proper answer' this time rathcr than a standard letter.

Thank you,
Ines Specimen

=== Document 4 of 5: Case note (internal), May 6, 2026, Case management system ===
Case note added 05/06/2026 by Hugo Trialby (complaints handler).
Internal note, not customer facing.
Allocated to the investigations queue.
Requested statements for the last three months.
Checked the card account history; awaiting team leader review.

=== Document 5 of 5: Activity extract (internal), 05/06/2026, Card account system ===
CARD ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 02/11/2026 to 03/31/2026    Currency: USD
Printed: 05/06/2026 by complaints investigation

Date        Description                                              Amount     Balance
02/16/2026  Card purchase Harborview Home Store Sampleton OH          30.02      490.46
02/17/2026  Card purchase Harborview Home Store Sampleton OH         154.62      645.08
02/20/2026  Card purchase Harborview Home Store Sampleton OH          59.82      704.90
02/22/2026  Card purchase Harborview Home Store Sampleton OH         120.27      825.17
02/25/2026  Card purchase Harborview Home Store Sampleton OH         211.58    1,036.75
03/02/2026  Card purchase Harborview Home Store Sampleton OH         151.74    1,188.49
03/03/2026  Payment received - thank you                            -416.28      772.21
03/07/2026  Card purchase Harborview Home Store Sampleton OH          76.61      848.82
03/11/2026  Card purchase Harborview Home Store Sampleton OH         196.10    1,044.92
03/18/2026  Card purchase Harborview Home Store Sampleton OH          90.86    1,135.78
03/19/2026  Card purchase Harborview Home Store Sampleton OH          64.98    1,200.76
03/19/2026  Card purchase Harborview Home Store Sampleton OH          98.57    1,299.33
03/23/2026  Card purchase Harborview Home Store Sampleton OH          24.39    1,323.72
03/24/2026  Card purchase Harborview Home Store Sampleton OH         101.01    1,424.73
03/25/2026  Card purchase Harborview Home Store Sampleton OH         153.05    1,577.78
03/29/2026  Card purchase Harborview Home Store Sampleton OH         184.25    1,762.03
03/31/2026  Card purchase Harborview Home Store Sampleton OH         197.68    1,959.71
03/31/2026  Payment received - thank you                            -539.29    1,420.42

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["CFPB-CC-011", "CFPB-CC-008", "CFPB-CC-010"]}`

## b-code-r3train-2348 (complaint_us, layout web_form, noise name_variant, tone)

```text
=== Document 1 of 5: Web form, August 9, 2026, Complaints web form ===
Online complaint form
Submitted: 08/09/2026 08:58
Name: Dee Draftwell
Email: dee.draftwell@example.net
Product: checking account
Describe your complaint: I am writing about my checking account. I called your customer service line on 07/21/2026. They said I should wait for my next statement. The bank denied my fraud claim without explanation. I ended up having to use a day of my leave to sort it out. Please explain your decision to me in writing.

=== Document 2 of 5: Call note, August 15, 2026, Call center system ===
CALL NOTE | inbound | agent: Kit Mockridge | caller: DEE DRAFTWELL | August 14, 2026 10:50
- Customer called in.
- Identity verified.
- Complaint logged under reference CMP-2026-775433.
- Explained next steps and how the complaint will be handled.
- Call duration 15 minutes.
- Customer wants confirmation of the complaint in writing.
- Advised customer we will write within the usual time frame.

=== Document 3 of 5: Call note, August 17, 2026, Call center system ===
CALL NOTE | inbound | agent: Kit Mockridge | caller: DEE DRAFTWELL | August 17, 2026 08:57
- Customer called again about the open complaint.
- Identity verified.
- Customer asked how long the review will take; explained we will write with an update.
- Customer frustrated at having to call again; call back offered.
- Confirmed contact preferences: email.
- Advised that the customer relations team is reviewing the complaint.

=== Document 4 of 5: Letter (scanned), 08/20/2026, Post room ===
Dee Draftwell
8566 Trial Parkway
Notrealton, NC 00048

August 19, 2026

Complaints Department
Sampleton National Bank

Dear Sir or Madam,

I have had no proper answer since 08/09/2026, so I am writing again. I use this account for my wages and my household bills.

Your own records will show what I have described. Please read this properly before replying.

Thank you,
Dee Draftwell

=== Document 5 of 5: Activity extract (internal), 08/21/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 05/29/2026 to 07/28/2026    Currency: USD
Printed: 08/21/2026 by complaints investigation

Date        Description                                              Amount     Balance
05/30/2026  Card purchase Maple Street Diner Notrealton NC           -42.31    2,684.82
06/01/2026  Salary - Westbrook Logistics payroll                   2,151.81    4,836.63
06/02/2026  Card purchase Harbor Fresh Market Notrealton NC          -78.56    4,758.07
06/04/2026  Card purchase Harbor Fresh Market Notrealton NC         -149.30    4,608.77
06/08/2026  ACH Northline Mobile                                     -70.92    4,537.85
06/09/2026  Card purchase Elm Avenue Bakery Notrealton NC            -18.30    4,519.55
06/11/2026  ACH Rent - Oakridge Apartments                        -1,132.81    3,386.74
06/15/2026  Card purchase Harbor Fresh Market Notrealton NC         -148.94    3,237.80
06/17/2026  Card purchase Lakeview Grocery Notrealton NC            -131.11    3,106.69
06/21/2026  Card purchase Elm Avenue Bakery Notrealton NC            -17.67    3,089.02
06/21/2026  Card purchase Lakeview Grocery Notrealton NC            -164.41    2,924.61
06/27/2026  Card purchase Ridgeway Fuel Notrealton NC                -28.37    2,896.24
06/28/2026  Card purchase Lakeview Grocery Notrealton NC            -104.47    2,791.77
06/29/2026  Salary - Westbrook Logistics payroll                   2,151.81    4,943.58
07/02/2026  Card purchase Maple Street Diner Notrealton NC           -21.36    4,922.22
07/05/2026  Card purchase Harbor Fresh Market Notrealton NC          -44.19    4,878.03
07/06/2026  Card purchase Elm Avenue Bakery Notrealton NC            -18.77    4,859.26
07/07/2026  Card purchase Maple Street Diner Notrealton NC           -12.00    4,847.26
07/08/2026  ACH Northline Mobile                                     -70.92    4,776.34
07/13/2026  ACH Rent - Oakridge Apartments                        -1,132.81    3,643.53
07/14/2026  Card purchase Ridgeway Fuel Notrealton NC                -65.00    3,578.53
07/20/2026  Card purchase Brookside Pet Food Notrealton NC           -41.02    3,537.51
07/24/2026  Card purchase Harbor Fresh Market Notrealton NC         -156.64    3,380.87
07/26/2026  Card purchase Ridgeway Fuel Notrealton NC                -36.60    3,344.27
07/27/2026  Card purchase Corner Pharmacy Notrealton NC              -39.29    3,304.98
07/28/2026  Card purchase Brookside Pet Food Notrealton NC           -55.84    3,249.14

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["CFPB-CSA-007"]}`
