# Review sample, round 3 (generator 1.1.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 2. Verdicts are in data/REVIEW.md.

## b-extract-r3train-2163 (complaint, layout email, noise quoted_thread)

```text
=== Document 1 of 4: Email, 15 Jun 2026, Complaints mailbox ===
From: Xia Samplefield <xia.samplefield@example.net>
To: complaints@exampleford.example.com
Date: 15 Jun 2026
Subject: Complaint

I am writing about my Premier current account. I found out on 23 May 2026, when I looked at my online banking. I was told my account would stay open while the review was done, but it was closed anyway.

When I raised this, your staff said there was nothing they could do. Because of this I had to borrow money from a friend. My credit report now shows a late payment from you that never happened.

I have been passed between departments five times and nobody will take ownership. When I raised this, your staff said it was a system error that would be fixed. If you need to call me, the best time is after six in the evening.

My salary is paid into this account. I want my account reopened.

Regards,
Xia Samplefield

=== Document 2 of 4: Case note (internal), 24/06/2026, Case management system ===
Case note added 2026-06-24 by Jun Proxley (complaints handler).
Internal note, not customer facing.
Complaint reference CR/5178443.
Next update to the customer due in five working days.
Asked the payments team for the transfer trace.
Checked the account history; awaiting team leader review.

=== Document 3 of 4: Email (outbound), 28/06/2026, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: xia.samplefield@example.net
Date: 28/06/2026
Subject: Your complaint

Dear Mx Samplefield,

Thank you for contacting us on 2026-06-15 about your account. We have passed your complaint to our customer relations team. A member of our customer relations team, Jun Proxley, is now handling your complaint.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

If anything changes in the meantime, please tell us. You can call us on 0808 157 0308 between 8am and 8pm, Monday to Saturday.

Yours sincerely,
Jun Proxley
Customer Relations
Exampleford Bank plc

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 4: Email, 2026-07-06, Complaints mailbox ===
From: Xia Samplefield <xia.samplefield@example.net>
To: complaints@exampleford.example.com
Date: 06/07/2026
Subject: Follow-up

I have had no proper answer since 28 Jun 2026, so I am writing again. Please reply in writing.

I use this account for my wages and my household bills.

Thanks,
Xia Samplefield
07700 900774

On 28/06/2026, Customer Relations wrote:
> From: Customer Relations <customer.relations@exampleford.example.com>
> To: xia.samplefield@example.net
> Date: 28/06/2026
> Subject: Your complaint
>
> Dear Mx Samplefield,
>
> Thank you for contacting us on 2026-06-15 about your account. We have passed your complaint to our customer relations team. A member of our customer relations team, Jun Proxley, is now handling your complaint.
>
> We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.
>
> If anything changes in the meantime, please tell us. You can call us on 0808 157 0308 between 8am and 8pm, Monday to Saturday.
>
> Yours sincerely,
> Jun Proxley
> Customer Relations
> Exampleford Bank plc
>
> This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.
```

Gold: `{"complainant_name": {"value": "Xia Samplefield", "source_document": 1}, "account_last4": {"value": "UNKNOWN", "source_document": null}, "product": {"value": "Premier current account", "source_document": 1}, "firm_reference": {"value": "CR/5178443", "source_document": 2}, "desired_outcome": {"value": "reopen_account", "source_document": 1}, "issues": [{"issue": "account_closure", "evidence_quote": "I was told my account would stay open while the review was done, but it was closed anyway.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "credit_reporting_error", "evidence_quote": "My credit report now shows a late payment from you that never happened.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "poor_service", "evidence_quote": "I have been passed between departments five times and nobody will take ownership.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-06-15", "channel": "email", "party": "customer", "source_document": 1}, {"date": "2026-06-28", "channel": "email", "party": "firm", "source_document": 3}, {"date": "2026-07-06", "channel": "email", "party": "customer", "source_document": 4}], "consistency": []}`

## b-extract-r3val-0144 (complaint, layout letter, noise name_variant)

```text
=== Document 1 of 4: Letter (scanned), September 4, 2026, Post room ===
Rhea Samplefield
9710 Synthetic Road
Stubbsville, GA 00017

2026-09-01

Complaints Department
Sampleton National Bank

To whom it may concern,

This is about my Everyday Checking account with Sampleton National Bank. (account ending 0683)

I found out on 30 Jul 2026, when I looked at my online banking. I phoned you on August 19, 2026 and was told there was nothing they could do.

My statement lists a charge from Meadowgate Pet Supplies that is higher than the receipt I was given. Please refund the money to my account.

Regards,
Rhea Samplefield

=== Document 2 of 4: Case note (internal), September 9, 2026, Case management system ===
Case note added 09/09/2026 by Yusuf Stubbington (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-593175.
Allocated to the investigations queue.
Requested statements for the last three months.
Checked the account history; awaiting team leader review.

=== Document 3 of 4: Email (outbound), September 11, 2026, Customer relations ===
From: Customer Relations <customer.relations@sampleton.example.com>
To: rhea54@example.com
Date: 2026-09-11
Subject: Your complaint

Dear Mrs Samplefield,

Thank you for contacting us on September 1, 2026 about your complaint. We have passed your complaint to our customer relations team. We are sorry to hear about the problems you have described.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

Yours sincerely,
Yusuf Stubbington
Customer Relations
Sampleton National Bank

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 4: Call note, 18 Sep 2026, Contact centre system ===
CALL NOTE | inbound | agent: Yusuf Stubbington | caller: R. Samplefield | 2026-09-17 16:47
- Customer called in.
- Identity verified.
- Customer asked for written confirmation of the complaint.
- Explained the complaints process and what happens next.
- Customer asked how long the review will take; explained we will write with an update.
- Advised customer we will write within the usual timescale.
```

Gold: `{"complainant_name": {"value": "Rhea Samplefield", "source_document": 1}, "account_last4": {"value": "0683", "source_document": 1}, "product": {"value": "Everyday Checking account", "source_document": 1}, "firm_reference": {"value": "CMP-2026-593175", "source_document": 2}, "desired_outcome": {"value": "refund", "source_document": 1}, "issues": [{"issue": "billing_error", "evidence_quote": "My statement lists a charge from Meadowgate Pet Supplies that is higher than the receipt I was given.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-09-01", "channel": "letter", "party": "customer", "source_document": 1}, {"date": "2026-09-11", "channel": "email", "party": "firm", "source_document": 3}, {"date": "2026-09-17", "channel": "phone", "party": "customer", "source_document": 4}], "consistency": []}`

## b-extract-r3train-1793 (submission, layout abbrev, noise none)

```text
=== Document 1 of 5: Broker covering email, 2026-10-21, submissions inbox ===
From: Sami Dummer <sami16@example.net>
To: submissions@example.com
Date: 2026-10-21
Subject: New business submission - Nullberg Logistics Corp. - eff 2026-12-01

Hi Ivo,

Please find attached our new business submission for Nullberg Logistics Corp., which operates regional warehousing and third-party logistics from 8 locations.

Lines requested: Commercial Property (special form)
Proposed effective date: 2026-12-01
Requesting a blanket limit of $45,400,000.00 across all locations.
The commercial auto stays with the incumbent and is not part of this submission.

Risk details:
- Central station fire and burglar alarms at all locations.
- Insured carries its own maintenance staff and a written loss control program.
- Hot work permit program and annual infrared electrical scans in place.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Sami Dummer
Keystone Row Brokerage Group
(415) 555-0196

=== Document 2 of 5: Schedule of values, 2026-10-21, email attachment ===
Schedule of Values: Nullberg Logistics Corp.
Values in USD

Loc | Address                                    | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg       | BPP        | BI/EE     | TIV       
----+--------------------------------------------+-------------------------+---------------------+------+------+---------+------------+------------+-----------+-----------
1   | 5304 Trial Parkway, Mockburg, PA 00019     | ISO 3 - Non-Combustible | Garage              | 2005 | 1    | Unk     | 4,927,000  | 4,022,000  | 963,000   | 9,912,000 
2   | 8455 Fixture Way, Synthfield, IL 00066     | Modified Fire Resistive | Warehouse           |      | 1    | No      | 2,660,000  | 755,000    | 240,000   | 3,655,000 
3   | 581 Dummy Terrace, Synthfield, IL 00073    | ISO 2 - Joisted Masonry | Office              | 1929 |      | N       | 5,571,000  | 4,283,000  | 2,175,000 | 12,029,000
4   | 8003 Example Street, Exampleport, WA 00018 | Modified Fire Resistive | Distribution Center | 1949 |      | Full    | 3,559,000  | 1,329,000  | 729,000   | 5,617,000 
5   | 6472 Example Street, Exampleport, WA 00013 | Modified Fire Resistive | Distribution Center | 1942 | 1    | N       | 1,244,000  | 550,000    | 331,000   | 2,125,000 
6   | 4491 Dummy Terrace, Testville, TX 00062    | Fire Resistive          | Warehouse           | 1929 |      |         | 2,030,000  | 579,000    | 0         | 2,609,000 
7   | 4433 Demo Drive, Notrealton, NC 00074      | Fire Resistive          | Warehouse           | 1961 | 1    | No      | 4,749,000  | 950,000    | 543,000   | 6,242,000 
8   | 4923 Dummy Terrace, Sampleton, OH 00056    | Non-Combustible         | Warehouse           | 1995 | 2    | Partial | 2,393,000  | 251,000    | 584,000   | 3,228,000 
    | TOTAL                                      |                         |                     |      |      |         | 27,133,000 | 12,719,000 | 5,565,000 | 45,417,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, 2026-10-16, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Nullberg Logistics Corp.
Policy: CP1654195   Terms: 2024-12-01 to 2026-12-01
Valued as of: 2026-10-16

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve    | Incurred  
----------+--------+------------+------------+-----------
2024-2025 | 3      | 136,059.91 | 324,046.34 | 460,106.25
2025-2026 | 6      | 201,677.91 | 23,898.03  | 225,575.94

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                            | Status | Paid       | Reserve     | Incurred  
----------+-----------+--------------+----------------------------------------+--------+------------+-------------+-----------
PR-131482 | 2025-2026 | 2025-12-16   | Fire - electrical panel                | Closed | 52,569.17  | 0.00        | $52,569.17
PR-331480 | 2025-2026 | 2025-12-15   | Delivery truck backed into building    | Open   | $11,169.23 | $8,670.25   | 19,839.48 
PR-540518 | 2025-2026 | 2026-01-10   | Lightning strike - alarm panel damaged | O      | 311.72     | 1,574.78    | 1,886.50  
PR-897031 | 2024-2025 | 2025-11-09   | Windstorm - siding and signage damage  | C      | 95,889.98  | 0.00        | 95,889.98 
PR339272  | 2025-2026 | 2026-01-05   | Water damage - burst supply pipe       | OPEN   | $16,711    | 13,653      | $30,364   
PR364380  | 2024-2025 | 2025-11-04   | Suspected arson at rear loading dock   | OPEN   | $17,057.34 | $324,046.34 | 341,103.68
PR604439  | 2025-2026 | 2026-02-09   | Canopy collapse under ice and snow     | C      | $76,709.61 | $0.00       | $76,709.61
PR781200  | 2025-2026 | 2026-01-09   | Fire sprinkler pipe leak               | CLOSED | 44,207.18  | 0.00        | 44,207.18 
PR908074  | 2024-2025 | 2025-05-08   | Floor drain backup                     | Closed | 23,112.59  | $0.00       | 23,112.59 

Claims: 9   Total paid: 337,737.82   Total reserve: 347,944.37

=== Document 4 of 5: Commercial Property loss run, 2026-10-16, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Nullberg Logistics Corp.
Policy: CP9561742   Terms: 2021-12-01 to 2024-12-01
Valued as of: 2026-10-16

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve   | Incurred 
----------+--------+-----------+-----------+----------
2021-2022 | 0      | 0.00      | 0.00      | 0.00     
2022-2023 | 2      | 59,354.17 | 18,815.02 | 78,169.19
2023-2024 | 0      | 0.00      | 0.00      | 0.00     

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                           | Status   | Paid       | Reserve    | Incurred  
----------+-----------+--------------+---------------------------------------+----------+------------+------------+-----------
PR-308125 | 2022-2023 | 2023-11-08   | Suspected arson at rear loading dock  | Reopened | $51,016.10 | $18,815.02 | $69,831.12
PR767375  | 2022-2023 | 2022-12-08   | Water intrusion through roof membrane | Closed   | 8,338.07   | $0.00      | 8,338.07  

Claims: 2   Total paid: 59,354.17   Total reserve: 18,815.02

=== Document 5 of 5: Prior coverage summary, 2026-10-21, broker ===
Line                | Carrier                   | Expiring term from | Limit          | Premium    
--------------------+---------------------------+--------------------+----------------+------------
Commercial Auto     | Mockingbird Assurance Co. | 2025-12-01         | $1,000,000 CSL | $113,700.00
Commercial Property | Sample Indemnity Company  | 2025-12-01         | $45,400,000.00 | $106,800.00
```

Gold: `{"insured_name": {"value": "Nullberg Logistics Corp.", "source_document": 1}, "broker_name": {"value": "Keystone Row Brokerage Group", "source_document": 1}, "effective_date": {"value": "2026-12-01", "source_document": 1}, "line_of_business": {"value": "Commercial Property (special form)", "source_document": 1}, "requested_limit": {"value": "45400000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "5304 Trial Parkway, Mockburg, PA 00019", "construction": "ISO 3 - Non-Combustible", "occupancy": "Garage", "year_built": "2005", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "4927000.00", "contents_value": "4022000.00", "business_income_value": "963000.00", "source_document": 2}, {"location_number": "2", "address": "8455 Fixture Way, Synthfield, IL 00066", "construction": "Modified Fire Resistive", "occupancy": "Warehouse", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "no", "building_value": "2660000.00", "contents_value": "755000.00", "business_income_value": "240000.00", "source_document": 2}, {"location_number": "3", "address": "581 Dummy Terrace, Synthfield, IL 00073", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Office", "year_built": "1929", "stories": "UNKNOWN", "sprinklered": "no", "building_value": "5571000.00", "contents_value": "4283000.00", "business_income_value": "2175000.00", "source_document": 2}, {"location_number": "4", "address": "8003 Example Street, Exampleport, WA 00018", "construction": "Modified Fire Resistive", "occupancy": "Distribution Center", "year_built": "1949", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "3559000.00", "contents_value": "1329000.00", "business_income_value": "729000.00", "source_document": 2}, {"location_number": "5", "address": "6472 Example Street, Exampleport, WA 00013", "construction": "Modified Fire Resistive", "occupancy": "Distribution Center", "year_built": "1942", "stories": "1", "sprinklered": "no", "building_value": "1244000.00", "contents_value": "550000.00", "business_income_value": "331000.00", "source_document": 2}, {"location_number": "6", "address": "4491 Dummy Terrace, Testville, TX 00062", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "1929", "stories": "UNKNOWN", "sprinklered": "UNKNOWN", "building_value": "2030000.00", "contents_value": "579000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "7", "address": "4433 Demo Drive, Notrealton, NC 00074", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "1961", "stories": "1", "sprinklered": "no", "building_value": "4749000.00", "contents_value": "950000.00", "business_income_value": "543000.00", "source_document": 2}, {"location_number": "8", "address": "4923 Dummy Terrace, Sampleton, OH 00056", "construction": "Non-Combustible", "occupancy": "Warehouse", "year_built": "1995", "stories": "2", "sprinklered": "partial", "building_value": "2393000.00", "contents_value": "251000.00", "business_income_value": "584000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-12-08", "cause": "Water intrusion through roof membrane", "paid": "8338.07", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-16", "source_document": 4}, {"date_of_loss": "2023-11-08", "cause": "Suspected arson at rear loading dock", "paid": "51016.10", "reserved": "18815.02", "status": "reopened", "valuation_date": "2026-10-16", "source_document": 4}, {"date_of_loss": "2025-05-08", "cause": "Floor drain backup", "paid": "23112.59", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-16", "source_document": 3}, {"date_of_loss": "2025-11-04", "cause": "Suspected arson at rear loading dock", "paid": "17057.34", "reserved": "324046.34", "status": "open", "valuation_date": "2026-10-16", "source_document": 3}, {"date_of_loss": "2025-11-09", "cause": "Windstorm - siding and signage damage", "paid": "95889.98", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-16", "source_document": 3}, {"date_of_loss": "2025-12-15", "cause": "Delivery truck backed into building", "paid": "11169.23", "reserved": "8670.25", "status": "open", "valuation_date": "2026-10-16", "source_document": 3}, {"date_of_loss": "2025-12-16", "cause": "Fire - electrical panel", "paid": "52569.17", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-16", "source_document": 3}, {"date_of_loss": "2026-01-05", "cause": "Water damage - burst supply pipe", "paid": "16711.00", "reserved": "13653.00", "status": "open", "valuation_date": "2026-10-16", "source_document": 3}, {"date_of_loss": "2026-01-09", "cause": "Fire sprinkler pipe leak", "paid": "44207.18", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-16", "source_document": 3}, {"date_of_loss": "2026-01-10", "cause": "Lightning strike - alarm panel damaged", "paid": "311.72", "reserved": "1574.78", "status": "open", "valuation_date": "2026-10-16", "source_document": 3}, {"date_of_loss": "2026-02-09", "cause": "Canopy collapse under ice and snow", "paid": "76709.61", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-16", "source_document": 3}], "totals": {"location_count": "8", "total_building": "27133000.00", "total_contents": "12719000.00", "total_business_income": "5565000.00", "total_insured_value": "45417000.00", "loss_count": "11", "total_paid": "397091.99", "total_reserved": "366759.39", "total_incurred": "763851.38"}, "consistency": []}`

## b-extract-r3train-2255 (submission, layout classic, noise broken_alignment, correction, subtotal_rows, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 08/08/2026, submissions inbox ===
From: Arlo Synthby <asynthby@example.com>
To: submissions@example.com
Date: 08/08/2026
Subject: New business submission - Draftwell Plastics Co. - eff 10/01/2026

Hi Dana,

Please find attached our new business submission for Draftwell Plastics Co., which operates injection-molded plastic components from 33 locations.

Lines requested: Commercial General Liability
Proposed effective date: 10/01/2026
Requesting limits of $2,000,000.00 per occurrence / $4,000,000.00 general aggregate.
The workers compensation stays with the incumbent and is not part of this submission.

Risk details:
- Insured carries its own maintenance staff and a written loss control program.
- Operations run two shifts, five days a week; no hazardous materials stored above incidental amounts.
- Loss control survey from last year is available on request.

Attachments: Schedule of values; General Liability loss runs (current and prior carrier).
Loss runs are currently valued; let me know if you need anything else.

Thanks,
Arlo Synthby
Lanternhill Brokerage Group
(808) 555-0156

=== Document 2 of 5: Schedule of values, 08/08/2026, email attachment ===
Schedule of Values: Draftwell Plastics Co.
Values in USD

Loc # | Street Address                                     | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building   | Contents    | Business Income | Total TIV  
------+----------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+------------+-------------+-----------------+------------
13    | 8574 Fixture Way, Fixture City, AZ 00048           | ISO 2 - Joisted Masonry | Light Manufacturing | 1940       | 1       | Yes         | $2,783,000 | $657,000    | $721,000        | 4,161,000  
19 | 2060 Fixture Way, Fixture City, AZ 00049 | Non-Combustible | Light Manufacturing | 1982 | 1 | Y | $2,341,000 | $1,504,000 | 224,000 | $4,069,000
30    | 1331 Sample Lane, Fixture City, AZ 00067           | Non-Combustible         | Office              | 1965       | 1       | 100%        | 2,384,000  | 854,000     | $512,000        | 3,750,000  
      | Subtotal AZ (3 locations)                          |                         |                     |            |         |             | 7,508,000  | $3,015,000  | 1,457,000       | 11,980,000 
2     | 7040 Stub Close, Placeholder Springs, CO 00089     | Metal Building          | Warehouse           | 1989       | 1       | 100%        | 1,192,000  | 850,000     | $214,000        | $2,256,000 
5 | 6750 Mock Boulevard, Placeholder Springs, CO 00060 | Non-Combustible | Light Manufacturing | 1959 | 1 | Y | $1,446,000 | $1,171,000 | 471,000 | $3,088,000
27 | 715 Test Court, Placeholder Springs, CO 00016 | Metal Building | Light Manufacturing | 2017 | 1 | Y | $604,000 | 158,000 | $43,000 | 805,000
33 | 58 Demo Drive, Placeholder Springs, CO 00075 | Frame | Light Manufacturing | 2017 | 1 | Partial | $248,000 | $98,000 | 95,000 | $441,000
      | Subtotal CO (4 locations)                          |                         |                     |            |         |             | $3,490,000 | 2,277,000   | 823,000         | $6,590,000 
16 | 6219 Trial Parkway, Stubbsville, GA 00079 | Masonry | Light Manufacturing | 1962 | 1 | Yes | $779,000 | $594,000 | $258,000 | 1,631,000
28    | 611 Sample Lane, Stubbsville, GA 00033             | Non-Combustible         | Light Manufacturing | 1971       | 1       | 100%        | 1,295,000  | 711,000     | $96,000         | 2,102,000  
 | Subtotal GA (2 locations) |  |  |  |  |  | $2,074,000 | 1,305,000 | $354,000 | $3,733,000
1 | 5668 Trial Parkway, Synthfield, IL 00046 | Masonry | Light Manufacturing | 2005 | 1 | P | 1,023,000 | 176,000 | 391,000 | 1,590,000
12    | 2624 Mock Boulevard, Synthfield, IL 00047          | Modified Fire Resistive | Light Manufacturing | 1973       | 1       | Y           | 448,000    | $31,000     | $152,000        | $631,000   
18    | 3596 Dummy Terrace, Synthfield, IL 00038           | Modified Fire Resistive | Light Manufacturing | 1968       | 1       | Full        | $482,000   | 147,000     | 151,000         | 780,000    
29 | 4637 Stub Close, Synthfield, IL 00014 | ISO 3 - Non-Combustible | Light Manufacturing | 1999 | 2 | Full | 1,834,000 | 626,000 | $693,000 | 3,153,000
      | Subtotal IL (4 locations)                          |                         |                     |            |         |             | 3,787,000  | $980,000    | $1,387,000      | 6,154,000  
3     | 2980 Example Street, Demo Falls, MN 00010          | Modified Fire Resistive | Office              | 1965       | 4       | Partial     | 2,108,000  | 255,000     | 446,000         | $2,809,000 
8     | 2585 Synthetic Road, Demo Falls, MN 00095          | Modified Fire Resistive | Warehouse           | 1994       | 1       | No          | $1,284,000 | $526,000    | 383,000         | $2,193,000 
23    | 3657 Specimen Place, Demo Falls, MN 00005          | Non-Combustible         | Light Manufacturing | 1980       | 2       | N           | $1,795,000 | 475,000     | $0              | 2,270,000  
      | Subtotal MN (3 locations)                          |                         |                     |            |         |             | 5,187,000  | 1,256,000   | $829,000        | $7,272,000 
24    | 2662 Sample Lane, Notrealton, NC 00010             | Metal Building          | Light Manufacturing | 1982       | 1       | Full        | $2,078,000 | 1,795,000   | $0              | $3,873,000 
26 | 8082 Mock Boulevard, Notrealton, NC 00068 | Frame | Light Manufacturing | 1942 | 1 | None | $1,629,000 | $278,000 | 0 | $1,907,000
      | Subtotal NC (2 locations)                          |                         |                     |            |         |             | 3,707,000  | 2,073,000   | $0              | 5,780,000  
4 | 2657 Dummy Terrace, Sampleton, OH 00062 | Fire Resistive | Light Manufacturing | 1935 | 1 | Y | 1,912,000 | 240,000 | $596,000 | 2,748,000
10 | 6798 Sample Lane, Sampleton, OH 00080 | Metal Building | Light Manufacturing | 2011 | 1 | Full | $1,294,000 | $779,000 | $236,000 | 2,309,000
17    | 7204 Synthetic Road, Sampleton, OH 00003           | Fire Resistive          | Light Manufacturing | 1947       | 1       | Y           | $293,000   | $184,000    | 106,000         | $583,000   
 | Subtotal OH (3 locations) |  |  |  |  |  | $3,499,000 | 1,203,000 | 938,000 | 5,640,000
14    | 3847 Test Court, Mockburg, PA 00013                | ISO 3 - Non-Combustible | Warehouse           | 2000       | 1       |             | 548,000    | $108,000    | $114,000        | $770,000   
31    | 7023 Synthetic Road, Mockburg, PA 00047            | Frame                   | Warehouse           | 2021       |         | 100%        | 1,396,000  | $1,060,000  | 517,000         | $2,973,000 
      | Subtotal PA (2 locations)                          |                         |                     |            |         |             | 1,944,000  | $1,168,000  | $631,000        | 3,743,000  
6 | 5679 Demo Drive, Testville, TX 00017 | ISO 6 - Fire Resistive | Warehouse | 1974 | 2 | None | $2,077,000 | $1,650,000 | 225,000 | 3,952,000
11    | 6645 Specimen Place, Testville, TX 00013           | Tilt-up Concrete        | Warehouse           | 1970       | 1       | Full        | $480,000   | 118,000     | 150,000         | $748,000   
21 | 6958 Demo Drive, Testville, TX 00083 | ISO 2 - Joisted Masonry | Warehouse | 1987 | 1 | Yes | $307,000 | $17,000 | 62,000 | $386,000
25    | 4010 Mock Boulevard, Testville, TX 00020           | Tilt-up Concrete        | Light Manufacturing | 1988       | 1       | None        | 2,455,000  | $1,212,000  | $545,000        | 4,212,000  
32 | 923 Example Street, Testville, TX 00065 | Joisted Masonry | Light Manufacturing |  | 1 | Partial | $3,225,000 | 2,747,000 | $315,000 | $6,287,000
      | Subtotal TX (5 locations)                          |                         |                     |            |         |             | 8,544,000  | $5,744,000  | 1,297,000       | 15,585,000 
7     | 5719 Dummy Terrace, Exampleport, WA 00018          | ISO 6 - Fire Resistive  | Light Manufacturing | 1933       | 1       | No          | 3,168,000  | $1,742,000  | 0               | $4,910,000 
9     | 5142 Stub Close, Exampleport, WA 00070             | Masonry                 | Light Manufacturing | 1931       | 1       | 100%        | 2,920,000  | 945,000     | 158,000         | 4,023,000  
15    | 511 Synthetic Road, Exampleport, WA 00008          | Fire Resistive          | Light Manufacturing | 1999       | 1       | N           | 578,000    | $126,000    | $148,000        | $852,000   
20    | 9035 Synthetic Road, Exampleport, WA 00021         | ISO 2 - Joisted Masonry | Light Manufacturing | 1945       | 1       | 100%        | 466,000    | 283,000     | $30,000         | $779,000   
22    | 8002 Test Court, Exampleport, WA 00019             | ISO 6 - Fire Resistive  | Warehouse           | 1964       | 2       | Full        | $1,252,000 | 334,000     | 149,000         | $1,735,000 
 | Subtotal WA (5 locations) |  |  |  |  |  | $8,384,000 | 3,430,000 | $485,000 | 12,299,000
      | TOTAL                                              |                         |                     |            |         |             | 48,124,000 | $22,451,000 | $8,201,000      | $78,776,000

Values per insured; not appraised.

=== Document 3 of 5: General Liability loss run, 07/20/2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Draftwell Plastics Co.
Policy: CGL1457492   Terms: 10/01/2023 to 10/01/2026
Valued as of: 07/20/2026

No claims reported for the policy terms shown.

=== Document 4 of 5: General Liability loss run, 04/23/2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Draftwell Plastics Co.
Policy: CGL6847211   Terms: 10/01/2021 to 10/01/2023
Valued as of: 04/23/2026

No claims reported for the policy terms shown.

=== Document 5 of 5: Broker follow-up email, 08/11/2026, submissions inbox ===
From: Arlo Synthby <asynthby@example.com>
To: submissions@example.com
Date: 08/11/2026
Subject: RE: New business submission - Draftwell Plastics Co.

Hi Dana,

One correction to the SOV we sent: the contents value for location 33 (58 Demo Drive, Placeholder Springs, CO 00075) should read $153,000.00, not $98,000.00. The insured confirmed this after the appraisal.

Everything else stands.

Arlo Synthby
Lanternhill Brokerage Group
```

Gold: `{"insured_name": {"value": "Draftwell Plastics Co.", "source_document": 1}, "broker_name": {"value": "Lanternhill Brokerage Group", "source_document": 1}, "effective_date": {"value": "2026-10-01", "source_document": 1}, "line_of_business": {"value": "Commercial General Liability", "source_document": 1}, "requested_limit": {"value": "2000000.00", "source_document": 1}, "locations": [{"location_number": "13", "address": "8574 Fixture Way, Fixture City, AZ 00048", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1940", "stories": "1", "sprinklered": "yes", "building_value": "2783000.00", "contents_value": "657000.00", "business_income_value": "721000.00", "source_document": 2}, {"location_number": "19", "address": "2060 Fixture Way, Fixture City, AZ 00049", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1982", "stories": "1", "sprinklered": "yes", "building_value": "2341000.00", "contents_value": "1504000.00", "business_income_value": "224000.00", "source_document": 2}, {"location_number": "30", "address": "1331 Sample Lane, Fixture City, AZ 00067", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "1965", "stories": "1", "sprinklered": "yes", "building_value": "2384000.00", "contents_value": "854000.00", "business_income_value": "512000.00", "source_document": 2}, {"location_number": "2", "address": "7040 Stub Close, Placeholder Springs, CO 00089", "construction": "Metal Building", "occupancy": "Warehouse", "year_built": "1989", "stories": "1", "sprinklered": "yes", "building_value": "1192000.00", "contents_value": "850000.00", "business_income_value": "214000.00", "source_document": 2}, {"location_number": "5", "address": "6750 Mock Boulevard, Placeholder Springs, CO 00060", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1959", "stories": "1", "sprinklered": "yes", "building_value": "1446000.00", "contents_value": "1171000.00", "business_income_value": "471000.00", "source_document": 2}, {"location_number": "27", "address": "715 Test Court, Placeholder Springs, CO 00016", "construction": "Metal Building", "occupancy": "Light Manufacturing", "year_built": "2017", "stories": "1", "sprinklered": "yes", "building_value": "604000.00", "contents_value": "158000.00", "business_income_value": "43000.00", "source_document": 2}, {"location_number": "33", "address": "58 Demo Drive, Placeholder Springs, CO 00075", "construction": "Frame", "occupancy": "Light Manufacturing", "year_built": "2017", "stories": "1", "sprinklered": "partial", "building_value": "248000.00", "contents_value": "153000.00", "business_income_value": "95000.00", "source_document": 2}, {"location_number": "16", "address": "6219 Trial Parkway, Stubbsville, GA 00079", "construction": "Masonry", "occupancy": "Light Manufacturing", "year_built": "1962", "stories": "1", "sprinklered": "yes", "building_value": "779000.00", "contents_value": "594000.00", "business_income_value": "258000.00", "source_document": 2}, {"location_number": "28", "address": "611 Sample Lane, Stubbsville, GA 00033", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1971", "stories": "1", "sprinklered": "yes", "building_value": "1295000.00", "contents_value": "711000.00", "business_income_value": "96000.00", "source_document": 2}, {"location_number": "1", "address": "5668 Trial Parkway, Synthfield, IL 00046", "construction": "Masonry", "occupancy": "Light Manufacturing", "year_built": "2005", "stories": "1", "sprinklered": "partial", "building_value": "1023000.00", "contents_value": "176000.00", "business_income_value": "391000.00", "source_document": 2}, {"location_number": "12", "address": "2624 Mock Boulevard, Synthfield, IL 00047", "construction": "Modified Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1973", "stories": "1", "sprinklered": "yes", "building_value": "448000.00", "contents_value": "31000.00", "business_income_value": "152000.00", "source_document": 2}, {"location_number": "18", "address": "3596 Dummy Terrace, Synthfield, IL 00038", "construction": "Modified Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1968", "stories": "1", "sprinklered": "yes", "building_value": "482000.00", "contents_value": "147000.00", "business_income_value": "151000.00", "source_document": 2}, {"location_number": "29", "address": "4637 Stub Close, Synthfield, IL 00014", "construction": "ISO 3 - Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1999", "stories": "2", "sprinklered": "yes", "building_value": "1834000.00", "contents_value": "626000.00", "business_income_value": "693000.00", "source_document": 2}, {"location_number": "3", "address": "2980 Example Street, Demo Falls, MN 00010", "construction": "Modified Fire Resistive", "occupancy": "Office", "year_built": "1965", "stories": "4", "sprinklered": "partial", "building_value": "2108000.00", "contents_value": "255000.00", "business_income_value": "446000.00", "source_document": 2}, {"location_number": "8", "address": "2585 Synthetic Road, Demo Falls, MN 00095", "construction": "Modified Fire Resistive", "occupancy": "Warehouse", "year_built": "1994", "stories": "1", "sprinklered": "no", "building_value": "1284000.00", "contents_value": "526000.00", "business_income_value": "383000.00", "source_document": 2}, {"location_number": "23", "address": "3657 Specimen Place, Demo Falls, MN 00005", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1980", "stories": "2", "sprinklered": "no", "building_value": "1795000.00", "contents_value": "475000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "24", "address": "2662 Sample Lane, Notrealton, NC 00010", "construction": "Metal Building", "occupancy": "Light Manufacturing", "year_built": "1982", "stories": "1", "sprinklered": "yes", "building_value": "2078000.00", "contents_value": "1795000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "26", "address": "8082 Mock Boulevard, Notrealton, NC 00068", "construction": "Frame", "occupancy": "Light Manufacturing", "year_built": "1942", "stories": "1", "sprinklered": "no", "building_value": "1629000.00", "contents_value": "278000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "4", "address": "2657 Dummy Terrace, Sampleton, OH 00062", "construction": "Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1935", "stories": "1", "sprinklered": "yes", "building_value": "1912000.00", "contents_value": "240000.00", "business_income_value": "596000.00", "source_document": 2}, {"location_number": "10", "address": "6798 Sample Lane, Sampleton, OH 00080", "construction": "Metal Building", "occupancy": "Light Manufacturing", "year_built": "2011", "stories": "1", "sprinklered": "yes", "building_value": "1294000.00", "contents_value": "779000.00", "business_income_value": "236000.00", "source_document": 2}, {"location_number": "17", "address": "7204 Synthetic Road, Sampleton, OH 00003", "construction": "Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1947", "stories": "1", "sprinklered": "yes", "building_value": "293000.00", "contents_value": "184000.00", "business_income_value": "106000.00", "source_document": 2}, {"location_number": "14", "address": "3847 Test Court, Mockburg, PA 00013", "construction": "ISO 3 - Non-Combustible", "occupancy": "Warehouse", "year_built": "2000", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "548000.00", "contents_value": "108000.00", "business_income_value": "114000.00", "source_document": 2}, {"location_number": "31", "address": "7023 Synthetic Road, Mockburg, PA 00047", "construction": "Frame", "occupancy": "Warehouse", "year_built": "2021", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "1396000.00", "contents_value": "1060000.00", "business_income_value": "517000.00", "source_document": 2}, {"location_number": "6", "address": "5679 Demo Drive, Testville, TX 00017", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1974", "stories": "2", "sprinklered": "no", "building_value": "2077000.00", "contents_value": "1650000.00", "business_income_value": "225000.00", "source_document": 2}, {"location_number": "11", "address": "6645 Specimen Place, Testville, TX 00013", "construction": "Tilt-up Concrete", "occupancy": "Warehouse", "year_built": "1970", "stories": "1", "sprinklered": "yes", "building_value": "480000.00", "contents_value": "118000.00", "business_income_value": "150000.00", "source_document": 2}, {"location_number": "21", "address": "6958 Demo Drive, Testville, TX 00083", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "1987", "stories": "1", "sprinklered": "yes", "building_value": "307000.00", "contents_value": "17000.00", "business_income_value": "62000.00", "source_document": 2}, {"location_number": "25", "address": "4010 Mock Boulevard, Testville, TX 00020", "construction": "Tilt-up Concrete", "occupancy": "Light Manufacturing", "year_built": "1988", "stories": "1", "sprinklered": "no", "building_value": "2455000.00", "contents_value": "1212000.00", "business_income_value": "545000.00", "source_document": 2}, {"location_number": "32", "address": "923 Example Street, Testville, TX 00065", "construction": "Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "partial", "building_value": "3225000.00", "contents_value": "2747000.00", "business_income_value": "315000.00", "source_document": 2}, {"location_number": "7", "address": "5719 Dummy Terrace, Exampleport, WA 00018", "construction": "ISO 6 - Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1933", "stories": "1", "sprinklered": "no", "building_value": "3168000.00", "contents_value": "1742000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "9", "address": "5142 Stub Close, Exampleport, WA 00070", "construction": "Masonry", "occupancy": "Light Manufacturing", "year_built": "1931", "stories": "1", "sprinklered": "yes", "building_value": "2920000.00", "contents_value": "945000.00", "business_income_value": "158000.00", "source_document": 2}, {"location_number": "15", "address": "511 Synthetic Road, Exampleport, WA 00008", "construction": "Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1999", "stories": "1", "sprinklered": "no", "building_value": "578000.00", "contents_value": "126000.00", "business_income_value": "148000.00", "source_document": 2}, {"location_number": "20", "address": "9035 Synthetic Road, Exampleport, WA 00021", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1945", "stories": "1", "sprinklered": "yes", "building_value": "466000.00", "contents_value": "283000.00", "business_income_value": "30000.00", "source_document": 2}, {"location_number": "22", "address": "8002 Test Court, Exampleport, WA 00019", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1964", "stories": "2", "sprinklered": "yes", "building_value": "1252000.00", "contents_value": "334000.00", "business_income_value": "149000.00", "source_document": 2}], "losses": [], "totals": {"location_count": "33", "total_building": "48124000.00", "total_contents": "22506000.00", "total_business_income": "8201000.00", "total_insured_value": "78831000.00", "loss_count": "0", "total_paid": "0.00", "total_reserved": "0.00", "total_incurred": "0.00"}, "consistency": [{"field": "locations[6].contents_value", "documents": [2, 5], "authoritative_document": 5, "rule": "latest_correction_wins"}]}`

## b-extract-r3train-0101 (fnol, layout call_note, noise stale_reference)

```text
=== Document 1 of 3: Claim intake call note, 10/08/2026, Contact centre ===
CALL NOTE | agent: Bea Dummer | caller: Gale Sandboxer | 10/08/2026
- Policy number HO-9832738.
- Insured Gale Sandboxer reporting the loss.
- Loss occurred on 10/05/2026.
- Time of loss approx. 17:40.
- Location of loss: 5983 Test Court, Synthfield, IL 00010.
- Loss description: soot all over the walls from a furnace puffback.
- Dwelling: single-family home, built 2010, owner-occupied.
- Mortgage company listed on the policy: Specimen Home Lending.
- Caller says: They were at home when it happened. The fire department was called and has left. They are staying with family until the smell clears.
- Caller estimates damage at about $4,000.
- Best callback number (312) 555-0105.
- Call received at 13:06.
- Caller asked whether temporary accommodation is covered; explained it depends on the policy.
- Advised to take photos before any clean-up and to keep receipts.
- Explained the claim process and next steps.
- Caller verified identity with date of birth and ZIP code on file.
- Claim number CLM-2026-674466 given to the caller.

=== Document 2 of 3: Photo index, 10/12/2026, Claims document system ===
Photo index for claim CLM-2026-674466
Uploaded by: insured via portal
Times are when each photo was taken.
# | File         | Taken            | Caption           
--+--------------+------------------+-------------------
1 | IMG_6598.jpg | 10/05/2026 20:31 | Wider view        
2 | IMG_1388.jpg | 10/05/2026 21:19 | Kitchen           
3 | IMG_1290.jpg | 10/07/2026 14:22 | Close-up of damage
4 | IMG_4522.jpg | 10/07/2026 15:33 | Wider view

=== Document 3 of 3: Contractor estimate, 10/12/2026, Uploaded by insured ===
Exampleton Fire and Smoke Restoration
Phone (312) 555-0122
Estimate for: Gale Sandboxer

Item                                   | Qty  | Unit price | Amount (USD)
---------------------------------------+------+------------+-------------
Emergency board-up                     | 1    | 825.07     | 825.07      
Soot cleaning, walls and ceiling (SF)  | 981  | 1.48       | 1,451.88    
Smoke odor treatment, thermal fog (SF) | 1339 | 0.48       | 642.72      
Contents cleaning (box)                | 29   | 41.20      | 1,194.80    
Drywall replace (SF)                   | 175  | 4.91       | 859.25      
Electrical repair (hour)               | 8    | 128.62     | 1,028.96    
Subtotal                               |      |            | 6,002.68    
Sales tax                              |      |            | 495.22      

TOTAL ESTIMATE: $6,497.90
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-9832738", "source_document": 1}, "claim_number": {"value": "CLM-2026-674466", "source_document": 1}, "insured_name": {"value": "Gale Sandboxer", "source_document": 1}, "date_of_loss": {"value": "2026-10-05", "source_document": 1}, "time_of_loss": {"value": "17:40", "source_document": 1}, "loss_location": {"value": "5983 Test Court, Synthfield, IL 00010", "source_document": 1}, "loss_description": {"value": "soot all over the walls from a furnace puffback", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "UNKNOWN", "source_document": null}, "estimated_amount": {"value": "6497.90", "source_document": 3}, "contact_phone": {"value": "(312) 555-0105", "source_document": 1}, "consistency": [{"field": "estimated_amount", "documents": [1, 3], "authoritative_document": 3, "rule": "latest_estimate_wins"}]}`

## b-extract-r3train-0456 (submission, layout classic, noise subtotal_rows)

```text
=== Document 1 of 5: Broker covering email, 08/08/2026, submissions inbox ===
From: Otto Sandboxer <osandboxer@example.org>
To: submissions@example.com
Date: 08/08/2026
Subject: New business submission - Mockridge Restaurants Corp. - eff 10/01/2026

Hi Rhea,

Please find attached our new business submission for Mockridge Restaurants Corp., which operates a group of casual dining restaurants from 27 locations.

Lines requested: Property
Proposed effective date: 10/01/2026
Requesting a blanket limit of $67,000,000.00 across all locations.
The general liability stays with the incumbent and is not part of this submission.

Risk details:
- Hot work permit program and annual infrared electrical scans in place.
- Roofs replaced at the two oldest buildings in the last five years.
- Recent acquisitions are included in the schedule; one location is vacant pending sale.
- Loss control survey from last year is available on request.
- Central station fire and burglar alarms at all locations.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Otto Sandboxer
Westmark Specialty Brokers
(512) 555-0198

=== Document 2 of 5: Schedule of values, 08/08/2026, email attachment ===
Schedule of Values: Mockridge Restaurants Corp.
Values in USD

Loc # | Street Address                                 | Construction            | Occupancy       | Year Built | Stories | Sprinklered | Building    | Contents   | Business Income | Total TIV  
------+------------------------------------------------+-------------------------+-----------------+------------+---------+-------------+-------------+------------+-----------------+------------
003   | 8532 Dummy Terrace, Fixture City, AZ 00054     | Metal Building          | Food Processing | 2018       | 2       |             | $322,000    | $70,000    | 114,000         | $506,000   
007   | 680 Dummy Terrace, Fixture City, AZ 00078      | Metal Building          | Warehouse       | 1971       | 1       | Yes         | $960,000    | $545,000   | $382,000        | $1,887,000 
025   | 6850 Stub Close, Fixture City, AZ 00080        | Modified Fire Resistive | Food Processing | 1953       | 1       | None        | $1,370,000  | $1,232,000 | 385,000         | 2,987,000  
      | Subtotal AZ (3 locations)                      |                         |                 |            |         |             | 2,652,000   | $1,847,000 | 881,000         | 5,380,000  
013   | 7117 Stub Close, Placeholder Springs, CO 00002 | Masonry                 | Restaurant      | 2000       | 1       | Partial     | $526,000    | $316,000   | $156,000        | 998,000    
      | Subtotal CO (1 locations)                      |                         |                 |            |         |             | 526,000     | 316,000    | $156,000        | $998,000   
001   | 4585 Specimen Place, Stubbsville, GA 00088     | ISO 3 - Non-Combustible | Restaurant      | 2006       | 1       | None        | $1,371,000  | 1,090,000  | $283,000        | 2,744,000  
009   | 6220 Sample Lane, Stubbsville, GA 00041        | ISO 6 - Fire Resistive  | Office          | 1952       | 5       | N           | $676,000    | $452,000   | $97,000         | $1,225,000 
018   | 3842 Placeholder Avenue, Stubbsville, GA 00088 | Joisted Masonry         | Restaurant      | 2018       | 1       | Yes         | $1,655,000  | 843,000    | 481,000         | $2,979,000 
      | Subtotal GA (3 locations)                      |                         |                 |            |         |             | $3,702,000  | 2,385,000  | 861,000         | 6,948,000  
027   | 2726 Stub Close, Synthfield, IL 00035          | Metal Building          | Vacant          | 1971       |         | Full        | $1,224,000  | 0          | $0              | 1,224,000  
      | Subtotal IL (1 locations)                      |                         |                 |            |         |             | $1,224,000  | 0          | 0               | $1,224,000 
006   | 1909 Stub Close, Demo Falls, MN 00022          | Metal Building          | Vacant          | 2022       | 1       | Yes         | 2,927,000   | $0         | $0              | 2,927,000  
015   | 3950 Synthetic Road, Demo Falls, MN 00012      | ISO 2 - Joisted Masonry | Restaurant      | 1988       | 1       | None        | $2,598,000  | $562,000   | 618,000         | 3,778,000  
019   | 7832 Stub Close, Demo Falls, MN 00010          | Non-Combustible         | Restaurant      | 2009       | 1       |             | $1,937,000  | 1,615,000  | 421,000         | 3,973,000  
      | Subtotal MN (3 locations)                      |                         |                 |            |         |             | 7,462,000   | 2,177,000  | 1,039,000       | 10,678,000 
011   | 9311 Demo Drive, Notrealton, NC 00052          | ISO 3 - Non-Combustible | Food Processing | 1959       | 1       | Partial     | 1,500,000   | $558,000   | 409,000         | 2,467,000  
021   | 4168 Demo Drive, Notrealton, NC 00015          | Joisted Masonry         | Restaurant      | 1960       | 1       | Full        | $1,694,000  | 247,000    | 56,000          | 1,997,000  
024   | 7299 Example Street, Notrealton, NC 00025      | Fire Resistive          | Restaurant      | 1945       | 1       | P           | $2,152,000  | $613,000   | 104,000         | 2,869,000  
      | Subtotal NC (3 locations)                      |                         |                 |            |         |             | $5,346,000  | 1,418,000  | 569,000         | $7,333,000 
002   | 9822 Placeholder Avenue, Sampleton, OH 00057   | Tilt-up Concrete        | Restaurant      |            | 1       | Partial     | 1,319,000   | $1,043,000 | 380,000         | $2,742,000 
      | Subtotal OH (1 locations)                      |                         |                 |            |         |             | $1,319,000  | $1,043,000 | $380,000        | 2,742,000  
004   | 6453 Dummy Terrace, Mockburg, PA 00011         | Masonry Non-Combustible | Restaurant      | 1974       | 1       | Full        | $1,847,000  | 1,327,000  | $0              | 3,174,000  
005   | 6735 Trial Parkway, Mockburg, PA 00035         | Modified Fire Resistive | Restaurant      | 1940       | 1       | P           | 2,039,000   | $1,451,000 | $95,000         | $3,585,000 
008   | 4930 Stub Close, Mockburg, PA 00099            | Tilt-up Concrete        | Restaurant      | 2013       | 2       | No          | $1,752,000  | $1,003,000 | $188,000        | 2,943,000  
016   | 2240 Trial Parkway, Mockburg, PA 00007         | Joisted Masonry         | Restaurant      | 1991       | 1       | 100%        | 1,410,000   | 450,000    | 356,000         | 2,216,000  
022   | 7811 Sample Lane, Mockburg, PA 00051           | Masonry Non-Combustible | Restaurant      | 2013       | 1       | Yes         | 594,000     | $176,000   | $159,000        | $929,000   
023   | 1024 Specimen Place, Mockburg, PA 00073        | Modified Fire Resistive | Restaurant      | 2007       | 2       | Y           | 139,000     | 96,000     | 24,000          | 259,000    
      | Subtotal PA (6 locations)                      |                         |                 |            |         |             | $7,781,000  | 4,503,000  | $822,000        | 13,106,000 
010   | 5590 Demo Drive, Testville, TX 00059           | Masonry                 | Restaurant      | 1974       | 2       | Y           | $2,299,000  | $563,000   | 604,000         | 3,466,000  
012   | 4416 Placeholder Avenue, Testville, TX 00070   | Frame                   | Restaurant      | 2002       | 1       | Unk         | 1,939,000   | 102,000    | $697,000        | $2,738,000 
017   | 1235 Stub Close, Testville, TX 00070           | Masonry                 | Restaurant      | 1971       | 1       | Full        | $197,000    | $137,000   | $40,000         | 374,000    
020   | 9071 Fixture Way, Testville, TX 00035          | Joisted Masonry         | Restaurant      | 1964       | 1       | None        | 2,000,000   | $156,000   | $506,000        | $2,662,000 
026   | 2866 Specimen Place, Testville, TX 00074       | Masonry Non-Combustible | Restaurant      | 1960       | 1       | Y           | 2,408,000   | $1,185,000 | $435,000        | 4,028,000  
      | Subtotal TX (5 locations)                      |                         |                 |            |         |             | $8,843,000  | 2,143,000  | $2,282,000      | $13,268,000
014   | 6009 Example Street, Exampleport, WA 00042     | ISO 3 - Non-Combustible | Restaurant      | 1958       | 1       | N           | 3,284,000   | $1,540,000 | $484,000        | $5,308,000 
      | Subtotal WA (1 locations)                      |                         |                 |            |         |             | $3,284,000  | 1,540,000  | $484,000        | $5,308,000 
      | TOTAL                                          |                         |                 |            |         |             | $42,139,000 | 17,372,000 | 7,474,000       | $66,985,000

=== Document 3 of 5: Commercial Property loss run, 06/22/2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Mockridge Restaurants Corp.
Policy: CPP7193645   Terms: 10/01/2024 to 10/01/2026
Valued as of: 06/22/2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve   | Incurred  
----------+--------+-----------+-----------+-----------
2024-2025 | 1      | 80,554.00 | 0.00      | 80,554.00 
2025-2026 | 4      | 59,999.23 | 49,569.89 | 109,569.12

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                | Status | Paid       | Reserve    | Incurred  
----------+-----------+--------------+--------------------------------------------+--------+------------+------------+-----------
PR-692397 | 2025-2026 | 10/07/2025   | Off-premises power outage, income loss     | C      | 13,606     | 0          | $13,606   
PR-732680 | 2025-2026 | 12/08/2025   | Smoke damage from fire at neighboring unit | Closed | $16,851.23 | $0.00      | $16,851.23
PR-984182 | 2024-2025 | 12/14/2024   | Hailstorm - skylights broken               | Closed | 80,554     | 0          | 80,554    
PR701162  | 2025-2026 | 11/28/2025   | Sewer backup in basement                   | OPEN   | 29,542     | $36,032    | 65,574    
PR942835  | 2025-2026 | 10/21/2025   | Compressor breakdown                       | Open   | $0.00      | $13,537.89 | $13,537.89

Claims: 5   Total paid: 140,553.23   Total reserve: 49,569.89

=== Document 4 of 5: Commercial Property loss run, 06/22/2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Mockridge Restaurants Corp.
Policy: CPP1359854   Terms: 10/01/2022 to 10/01/2024
Valued as of: 06/22/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2022-2023 | 4      | 241,165.98 | 13,414.18 | 254,580.16
2023-2024 | 3      | 58,471.37  | 10,076.00 | 68,547.37 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                | Status | Paid       | Reserve   | Incurred   
----------+-----------+--------------+--------------------------------------------+--------+------------+-----------+------------
PR-199378 | 2023-2024 | 07/07/2024   | Compressor breakdown                       | R      | $6,543     | 3,604     | 10,147     
PR-475536 | 2022-2023 | 12/13/2022   | Suspected arson at rear loading dock       | C      | 136,027.25 | 0.00      | $136,027.25
PR-580517 | 2022-2023 | 02/14/2023   | Smoke damage from fire at neighboring unit | REOPEN | 36,127.63  | 13,414.18 | 49,541.81  
PR322981  | 2022-2023 | 03/19/2023   | Smoke damage from fire at neighboring unit | C      | 26,288.43  | $0.00     | $26,288.43 
PR455134  | 2023-2024 | 03/31/2024   | Compressor breakdown                       | Closed | 23,927.37  | 0.00      | 23,927.37  
PR573332  | 2022-2023 | 06/02/2023   | Spoilage after refrigeration unit failure  | C      | $42,722.67 | 0.00      | $42,722.67 
PR814293  | 2023-2024 | 05/07/2024   | Vehicle struck storefront                  | REOPEN | $28,001    | $6,472    | $34,473    

Claims: 7   Total paid: 299,637.35   Total reserve: 23,490.18

=== Document 5 of 5: Prior coverage summary, 08/08/2026, broker ===
Line                | Carrier                            | Expiring term from | Limit                   | Premium    
--------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Property | Example Mutual Insurance Co.       | 10/01/2025         | $67,000,000.00          | $119,900.00
General Liability   | Demo Fire and Marine Insurance Co. | 10/01/2025         | $1,000,000 / $2,000,000 | $91,600.00
```

Gold: `{"insured_name": {"value": "Mockridge Restaurants Corp.", "source_document": 1}, "broker_name": {"value": "Westmark Specialty Brokers", "source_document": 1}, "effective_date": {"value": "2026-10-01", "source_document": 1}, "line_of_business": {"value": "Property", "source_document": 1}, "requested_limit": {"value": "67000000.00", "source_document": 1}, "locations": [{"location_number": "003", "address": "8532 Dummy Terrace, Fixture City, AZ 00054", "construction": "Metal Building", "occupancy": "Food Processing", "year_built": "2018", "stories": "2", "sprinklered": "UNKNOWN", "building_value": "322000.00", "contents_value": "70000.00", "business_income_value": "114000.00", "source_document": 2}, {"location_number": "007", "address": "680 Dummy Terrace, Fixture City, AZ 00078", "construction": "Metal Building", "occupancy": "Warehouse", "year_built": "1971", "stories": "1", "sprinklered": "yes", "building_value": "960000.00", "contents_value": "545000.00", "business_income_value": "382000.00", "source_document": 2}, {"location_number": "025", "address": "6850 Stub Close, Fixture City, AZ 00080", "construction": "Modified Fire Resistive", "occupancy": "Food Processing", "year_built": "1953", "stories": "1", "sprinklered": "no", "building_value": "1370000.00", "contents_value": "1232000.00", "business_income_value": "385000.00", "source_document": 2}, {"location_number": "013", "address": "7117 Stub Close, Placeholder Springs, CO 00002", "construction": "Masonry", "occupancy": "Restaurant", "year_built": "2000", "stories": "1", "sprinklered": "partial", "building_value": "526000.00", "contents_value": "316000.00", "business_income_value": "156000.00", "source_document": 2}, {"location_number": "001", "address": "4585 Specimen Place, Stubbsville, GA 00088", "construction": "ISO 3 - Non-Combustible", "occupancy": "Restaurant", "year_built": "2006", "stories": "1", "sprinklered": "no", "building_value": "1371000.00", "contents_value": "1090000.00", "business_income_value": "283000.00", "source_document": 2}, {"location_number": "009", "address": "6220 Sample Lane, Stubbsville, GA 00041", "construction": "ISO 6 - Fire Resistive", "occupancy": "Office", "year_built": "1952", "stories": "5", "sprinklered": "no", "building_value": "676000.00", "contents_value": "452000.00", "business_income_value": "97000.00", "source_document": 2}, {"location_number": "018", "address": "3842 Placeholder Avenue, Stubbsville, GA 00088", "construction": "Joisted Masonry", "occupancy": "Restaurant", "year_built": "2018", "stories": "1", "sprinklered": "yes", "building_value": "1655000.00", "contents_value": "843000.00", "business_income_value": "481000.00", "source_document": 2}, {"location_number": "027", "address": "2726 Stub Close, Synthfield, IL 00035", "construction": "Metal Building", "occupancy": "Vacant", "year_built": "1971", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "1224000.00", "contents_value": "0.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "006", "address": "1909 Stub Close, Demo Falls, MN 00022", "construction": "Metal Building", "occupancy": "Vacant", "year_built": "2022", "stories": "1", "sprinklered": "yes", "building_value": "2927000.00", "contents_value": "0.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "015", "address": "3950 Synthetic Road, Demo Falls, MN 00012", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Restaurant", "year_built": "1988", "stories": "1", "sprinklered": "no", "building_value": "2598000.00", "contents_value": "562000.00", "business_income_value": "618000.00", "source_document": 2}, {"location_number": "019", "address": "7832 Stub Close, Demo Falls, MN 00010", "construction": "Non-Combustible", "occupancy": "Restaurant", "year_built": "2009", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "1937000.00", "contents_value": "1615000.00", "business_income_value": "421000.00", "source_document": 2}, {"location_number": "011", "address": "9311 Demo Drive, Notrealton, NC 00052", "construction": "ISO 3 - Non-Combustible", "occupancy": "Food Processing", "year_built": "1959", "stories": "1", "sprinklered": "partial", "building_value": "1500000.00", "contents_value": "558000.00", "business_income_value": "409000.00", "source_document": 2}, {"location_number": "021", "address": "4168 Demo Drive, Notrealton, NC 00015", "construction": "Joisted Masonry", "occupancy": "Restaurant", "year_built": "1960", "stories": "1", "sprinklered": "yes", "building_value": "1694000.00", "contents_value": "247000.00", "business_income_value": "56000.00", "source_document": 2}, {"location_number": "024", "address": "7299 Example Street, Notrealton, NC 00025", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1945", "stories": "1", "sprinklered": "partial", "building_value": "2152000.00", "contents_value": "613000.00", "business_income_value": "104000.00", "source_document": 2}, {"location_number": "002", "address": "9822 Placeholder Avenue, Sampleton, OH 00057", "construction": "Tilt-up Concrete", "occupancy": "Restaurant", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "partial", "building_value": "1319000.00", "contents_value": "1043000.00", "business_income_value": "380000.00", "source_document": 2}, {"location_number": "004", "address": "6453 Dummy Terrace, Mockburg, PA 00011", "construction": "Masonry Non-Combustible", "occupancy": "Restaurant", "year_built": "1974", "stories": "1", "sprinklered": "yes", "building_value": "1847000.00", "contents_value": "1327000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "005", "address": "6735 Trial Parkway, Mockburg, PA 00035", "construction": "Modified Fire Resistive", "occupancy": "Restaurant", "year_built": "1940", "stories": "1", "sprinklered": "partial", "building_value": "2039000.00", "contents_value": "1451000.00", "business_income_value": "95000.00", "source_document": 2}, {"location_number": "008", "address": "4930 Stub Close, Mockburg, PA 00099", "construction": "Tilt-up Concrete", "occupancy": "Restaurant", "year_built": "2013", "stories": "2", "sprinklered": "no", "building_value": "1752000.00", "contents_value": "1003000.00", "business_income_value": "188000.00", "source_document": 2}, {"location_number": "016", "address": "2240 Trial Parkway, Mockburg, PA 00007", "construction": "Joisted Masonry", "occupancy": "Restaurant", "year_built": "1991", "stories": "1", "sprinklered": "yes", "building_value": "1410000.00", "contents_value": "450000.00", "business_income_value": "356000.00", "source_document": 2}, {"location_number": "022", "address": "7811 Sample Lane, Mockburg, PA 00051", "construction": "Masonry Non-Combustible", "occupancy": "Restaurant", "year_built": "2013", "stories": "1", "sprinklered": "yes", "building_value": "594000.00", "contents_value": "176000.00", "business_income_value": "159000.00", "source_document": 2}, {"location_number": "023", "address": "1024 Specimen Place, Mockburg, PA 00073", "construction": "Modified Fire Resistive", "occupancy": "Restaurant", "year_built": "2007", "stories": "2", "sprinklered": "yes", "building_value": "139000.00", "contents_value": "96000.00", "business_income_value": "24000.00", "source_document": 2}, {"location_number": "010", "address": "5590 Demo Drive, Testville, TX 00059", "construction": "Masonry", "occupancy": "Restaurant", "year_built": "1974", "stories": "2", "sprinklered": "yes", "building_value": "2299000.00", "contents_value": "563000.00", "business_income_value": "604000.00", "source_document": 2}, {"location_number": "012", "address": "4416 Placeholder Avenue, Testville, TX 00070", "construction": "Frame", "occupancy": "Restaurant", "year_built": "2002", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "1939000.00", "contents_value": "102000.00", "business_income_value": "697000.00", "source_document": 2}, {"location_number": "017", "address": "1235 Stub Close, Testville, TX 00070", "construction": "Masonry", "occupancy": "Restaurant", "year_built": "1971", "stories": "1", "sprinklered": "yes", "building_value": "197000.00", "contents_value": "137000.00", "business_income_value": "40000.00", "source_document": 2}, {"location_number": "020", "address": "9071 Fixture Way, Testville, TX 00035", "construction": "Joisted Masonry", "occupancy": "Restaurant", "year_built": "1964", "stories": "1", "sprinklered": "no", "building_value": "2000000.00", "contents_value": "156000.00", "business_income_value": "506000.00", "source_document": 2}, {"location_number": "026", "address": "2866 Specimen Place, Testville, TX 00074", "construction": "Masonry Non-Combustible", "occupancy": "Restaurant", "year_built": "1960", "stories": "1", "sprinklered": "yes", "building_value": "2408000.00", "contents_value": "1185000.00", "business_income_value": "435000.00", "source_document": 2}, {"location_number": "014", "address": "6009 Example Street, Exampleport, WA 00042", "construction": "ISO 3 - Non-Combustible", "occupancy": "Restaurant", "year_built": "1958", "stories": "1", "sprinklered": "no", "building_value": "3284000.00", "contents_value": "1540000.00", "business_income_value": "484000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-12-13", "cause": "Suspected arson at rear loading dock", "paid": "136027.25", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-22", "source_document": 4}, {"date_of_loss": "2023-02-14", "cause": "Smoke damage from fire at neighboring unit", "paid": "36127.63", "reserved": "13414.18", "status": "reopened", "valuation_date": "2026-06-22", "source_document": 4}, {"date_of_loss": "2023-03-19", "cause": "Smoke damage from fire at neighboring unit", "paid": "26288.43", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-22", "source_document": 4}, {"date_of_loss": "2023-06-02", "cause": "Spoilage after refrigeration unit failure", "paid": "42722.67", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-22", "source_document": 4}, {"date_of_loss": "2024-03-31", "cause": "Compressor breakdown", "paid": "23927.37", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-22", "source_document": 4}, {"date_of_loss": "2024-05-07", "cause": "Vehicle struck storefront", "paid": "28001.00", "reserved": "6472.00", "status": "reopened", "valuation_date": "2026-06-22", "source_document": 4}, {"date_of_loss": "2024-07-07", "cause": "Compressor breakdown", "paid": "6543.00", "reserved": "3604.00", "status": "reopened", "valuation_date": "2026-06-22", "source_document": 4}, {"date_of_loss": "2024-12-14", "cause": "Hailstorm - skylights broken", "paid": "80554.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-22", "source_document": 3}, {"date_of_loss": "2025-10-07", "cause": "Off-premises power outage, income loss", "paid": "13606.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-22", "source_document": 3}, {"date_of_loss": "2025-10-21", "cause": "Compressor breakdown", "paid": "0.00", "reserved": "13537.89", "status": "open", "valuation_date": "2026-06-22", "source_document": 3}, {"date_of_loss": "2025-11-28", "cause": "Sewer backup in basement", "paid": "29542.00", "reserved": "36032.00", "status": "open", "valuation_date": "2026-06-22", "source_document": 3}, {"date_of_loss": "2025-12-08", "cause": "Smoke damage from fire at neighboring unit", "paid": "16851.23", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-22", "source_document": 3}], "totals": {"location_count": "27", "total_building": "42139000.00", "total_contents": "17372000.00", "total_business_income": "7474000.00", "total_insured_value": "66985000.00", "loss_count": "12", "total_paid": "440190.58", "total_reserved": "73060.07", "total_incurred": "513250.65"}, "consistency": []}`

## b-extract-r3train-1379 (complaint, layout chat, noise tone)

```text
=== Document 1 of 2: Chat transcript, 30 Aug 2026, Exampleford Bank web chat ===
Chat started 30 Aug 2026 12:06
Milo (Exampleford Bank): Hello, you are chatting with Milo. How can I help?
Customer (Kit Testwood): I am writing about my Cashback credit card.
Customer (Kit Testwood): (card ending 0228)
Customer (Kit Testwood): I found out on 08/23/2026, when I looked at my statement.
Customer (Kit Testwood): I phoned you on 26 Aug 2026 and was told it was a system error that would be fixed.
Customer (Kit Testwood): You closed my account without any warning and I cannot get to my money.
Milo (Exampleford Bank): I understand. Please go on.
Customer (Kit Testwood): I am really stressed about this and it has kept me up at night.
Milo (Exampleford Bank): I understand. Please go on.
Customer (Kit Testwood): I want my account reopened.
Milo (Exampleford Bank): Thank you, I have passed this to our complaints team.

=== Document 2 of 2: Email, 09/07/2026, Complaints mailbox ===
From: Kit Testwood <kit.testwood@example.org>
To: complaints@exampleford.example.com
Date: 7 Sep 2026
Subject: Still not resolved

I am writing again about my complaint of August 30, 2026. I sent a payment of $2,527.72 on August 16, 2026 and it has still not been credited to my account. When I raised this, your staff said someone would call me back the same day.

Your report to the credit bureaus still shows an account I closed last year as open. Because of this I had to delay paying my rent. I have been a customer for many years.

I have kept copies of everything, including screenshots. This is the third time I have had to chase this and frankly I am running out of patience.

Regards,
Kit Testwood
(919) 555-0117
```

Gold: `{"complainant_name": {"value": "Kit Testwood", "source_document": 1}, "account_last4": {"value": "0228", "source_document": 1}, "product": {"value": "Cashback credit card", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "reopen_account", "source_document": 1}, "issues": [{"issue": "account_closure", "evidence_quote": "You closed my account without any warning and I cannot get to my money.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "servicing_delay", "evidence_quote": "I sent a payment of $2,527.72 on August 16, 2026 and it has still not been credited to my account.", "amount": "2527.72", "amount_source_document": 2, "source_document": 2}, {"issue": "credit_reporting_error", "evidence_quote": "Your report to the credit bureaus still shows an account I closed last year as open.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 2}], "contacts": [{"date": "2026-08-30", "channel": "chat", "party": "customer", "source_document": 1}, {"date": "2026-09-07", "channel": "email", "party": "customer", "source_document": 2}], "consistency": []}`

## b-extract-r3train-0096 (complaint, layout web_form, noise correction, name_variant)

```text
=== Document 1 of 4: Web form, 04/28/2026, Complaints web form ===
Online complaint form
Submitted: April 28, 2026 07:49
Name: Kit Notreal
Email: kit6@example.net
Product: Premier Savings account
Describe your complaint: This is about my Premier Savings account with Exampleford Bank. My account number ends 8338. I first noticed the problem on 04/13/2026 when I checked my online banking. I phoned you on 18 Apr 2026 and was told it was a system error that would be fixed. A card payment I do not recognize has gone out to Northfield Fitness. My statement shows Northfield Fitness charged me $954.57 twice for one purchase. Because of this I had to spend most of a day on the phone. Please reply in writing. Please remove the transaction and credit it back.

=== Document 2 of 4: Holding reply letter (copy), May 3, 2026, Correspondence system ===
Exampleford Bank
Customer Relations

1 May 2026

Dear Mr Notreal,

Thank you for contacting us on April 28, 2026 about your account. We have logged your complaint under reference CMP-2026-932409. You can call us on (617) 555-0140 between 8am and 8pm, Monday to Saturday.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

Yours sincerely,
Xia Exampleton
Customer Relations
Exampleford Bank

=== Document 3 of 4: Call note, May 4, 2026, Contact centre system ===
CALL NOTE | inbound | agent: Xia Exampleton | caller: Mr Notreal | May 3, 2026 11:46
- Customer called in.
- Identity verified.
- Customer was upset during the call; offered a call back at a better time.
- Advised customer we will write within the usual timescale.

=== Document 4 of 4: Email, 2026-05-12, Complaints mailbox ===
From: Kit Notreal <kit6@example.net>
To: complaints@exampleford.example.com
Date: 05/12/2026
Subject: Re: my complaint

I am writing again about my complaint of 2026-05-03. Sorry, I gave the wrong figure before. It was $1,044.41, not $954.57.

Everything I have said can be checked against your own records.

Best,
Kit Notreal
(415) 555-0147
```

Gold: `{"complainant_name": {"value": "Kit Notreal", "source_document": 1}, "account_last4": {"value": "8338", "source_document": 1}, "product": {"value": "Premier Savings account", "source_document": 1}, "firm_reference": {"value": "CMP-2026-932409", "source_document": 2}, "desired_outcome": {"value": "reverse_charge", "source_document": 1}, "issues": [{"issue": "unauthorized_transaction", "evidence_quote": "A card payment I do not recognize has gone out to Northfield Fitness.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "billing_error", "evidence_quote": "My statement shows Northfield Fitness charged me $954.57 twice for one purchase.", "amount": "1044.41", "amount_source_document": 4, "source_document": 1}], "contacts": [{"date": "2026-04-28", "channel": "web_form", "party": "customer", "source_document": 1}, {"date": "2026-05-01", "channel": "letter", "party": "firm", "source_document": 2}, {"date": "2026-05-03", "channel": "phone", "party": "customer", "source_document": 3}, {"date": "2026-05-12", "channel": "email", "party": "customer", "source_document": 4}], "consistency": [{"field": "issues[1].amount", "documents": [1, 4], "authoritative_document": 4, "rule": "customer_correction_wins"}]}`

## b-extract-r3train-1175 (complaint, layout social_media, noise name_variant)

```text
=== Document 1 of 3: Social media message, 18/03/2026, Social media team ===
Direct message to @ExamplefordHelp from @xiasam34, sent 18/03/2026
I am writing about my basic bank account. My account number ends 7385. I first noticed the problem on 2026-02-07 when I checked my online banking. You closed my account without any warning and I cannot get to my money. When I raised this, your staff said I would need to put my complaint in writing. I have been a customer for many years. I can send copies of anything you need. I would like my account restored.
- Xia Samplefield

=== Document 2 of 3: Call note, 27 Mar 2026, Contact centre system ===
CALL NOTE | inbound | agent: Arlo Notreal | caller: XIA SAMPLEFIELD | 2026-03-26 08:07
- Customer called in.
- Identity verified.
- Customer was upset during the call; offered a call back at a better time.
- Checked recent transactions with the customer.
- Call duration 20 minutes.
- Advised that the customer relations team is reviewing the complaint.
- Advised customer we will write within the usual timescale.

=== Document 3 of 3: Case note (internal), 2026-03-30, Case management system ===
Case note added 2026-03-30 by Arlo Notreal (complaints handler).
Internal note, not customer facing.
Complaint reference CR/1477675.
Reviewed the call recordings from the last month.
Checked the account history; awaiting team leader review.
Asked the payments team for the transfer trace.
Allocated to the investigations queue.
```

Gold: `{"complainant_name": {"value": "Xia Samplefield", "source_document": 1}, "account_last4": {"value": "7385", "source_document": 1}, "product": {"value": "basic bank account", "source_document": 1}, "firm_reference": {"value": "CR/1477675", "source_document": 3}, "desired_outcome": {"value": "reopen_account", "source_document": 1}, "issues": [{"issue": "account_closure", "evidence_quote": "You closed my account without any warning and I cannot get to my money.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-03-18", "channel": "social_media", "party": "customer", "source_document": 1}, {"date": "2026-03-26", "channel": "phone", "party": "customer", "source_document": 2}], "consistency": []}`

## b-extract-r3train-0814 (kyc_loan, layout upload_order, noise name_variant, ocr)

```text
=== Document 1 of 5: Bank statement, 2026-11-18, Mobile app upload ===
Example Community Bank (specimen)
Account holder(s): Yusuf Proxley
Checking account ****3615
Statement period: 09/11/2026 to 11/10/2026
Opening balance: $2,983.80

Date       | Description                                 | Debit    | Credit   | Balance  
-----------+---------------------------------------------+----------+----------+----------
09/13/2026 | CELL PHONE AUTOPAY                          | 98.57    |          | 2,885.23 
09/13/2026 | CLOUDDRIVE STORAGE                          | 2.99     |          | 2,882.24 
09/15/2026 | UTILITY CO AUTOPAY                          | 224.15   |          | 2,658.09 
09/19/2026 | FUEL STOP #156                              | 46.00    |          | 2,612.09 
09/20/2026 | PHARMACY #806                               | 10.13    |          | 2,601.96 
09/23/2026 | SPECIMEN CREDIT UNION PAYMENT               | 375.97   |          | 2,225.99 
09/25/2026 | GROCERY OUTLET #571                         | 148.59   |          | 2,077.40 
09/26/2026 | CAFE 959                                    | 25.04    |          | 2,052.36 
09/28/2026 | NEWSPAPER DIGITAL                           | 7.99     |          | 2,044.37 
09/30/2026 | ACH CREDIT PAYROLL MOCKRIDGE LOGISTICS INC. |          | 8,767.28 | 10,811.65
09/30/2026 | CAFE 786                                    | 31.10    |          | 10,780.55
10/02/2026 | TUNEBOX MUSIC                               | 10.99    |          | 10,769.56
10/03/2026 | DEMOWORTH MORTGAGE COMPANY PAYMENT          | 2,832.46 |          | 7,937.10 
10/03/2026 | GROCERY OUTLET #389                         | 177.23   |          | 7,759.87 
10/03/2026 | GROCERY OUTLET #945                         | 99.20    |          | 7,660.67 
10/10/2026 | FUEL STOP #629                              | 43.88    |          | 7,616.79 
10/10/2026 | HARDWARE STORE #371                         | 129.38   |          | 7,487.41 
10/13/2026 | CELL PHONE AUTOPAY                          | 98.57    |          | 7,388.84 
10/13/2026 | CLOUDDRIVE STORAGE                          | 2.99     |          | 7,385.85 
10/14/2026 | GROCERY OUTLET #126                         | 123.42   |          | 7,262.43 
10/15/2026 | UTILITY CO AUTOPAY                          | 68.30    |          | 7,194.13 
10/17/2026 | CAFE 986                                    | 19.45    |          | 7,174.68 
10/18/2026 | CAFE 955                                    | 43.79    |          | 7,130.89 
10/18/2026 | FUEL STOP #425                              | 29.16    |          | 7,101.73 
10/19/2026 | CAFE 231                                    | 18.30    |          | 7,083.43 
10/19/2026 | GROCERY OUTLET #530                         | 197.93   |          | 6,885.50 
10/21/2026 | FUEL STOP #541                              | 60.30    |          | 6,825.20 
10/23/2026 | SPECIMEN CREDIT UNION PAYMENT               | 375.97   |          | 6,449.23 
10/25/2026 | GROCERY OUTLET #243                         | 219.20   |          | 6,230.03 
10/25/2026 | TRANSFER TO SAVINGS                         | 160.00   |          | 6,070.03 
10/27/2026 | GROCERY OUTLET #916                         | 93.27    |          | 5,976.76 
10/28/2026 | NEWSPAPER DIGITAL                           | 7.99     |          | 5,968.77 
10/29/2026 | CAFE 843                                    | 30.32    |          | 5,938.45 
10/29/2026 | FUEL STOP #180                              | 69.58    |          | 5,868.87 
10/29/2026 | FUEL STOP #550                              | 66.66    |          | 5,802.21 
10/30/2026 | ACH CREDIT PAYROLL MOCKRIDGE LOGISTICS INC. |          | 8,767.28 | 14,569.49
10/31/2026 | GROCERY OUTLET #116                         | 39.30    |          | 14,530.19
11/01/2026 | FUEL STOP #337                              | 70.40    |          | 14,459.79
11/02/2026 | TUNEBOX MUSIC                               | 10.99    |          | 14,448.80
11/03/2026 | DEMOWORTH MORTGAGE COMPANY PAYMENT          | 2,832.46 |          | 11,616.34

Closing balance: $11,616.34

=== Document 2 of 5: Driver's license scan, November 15, 2026, Branch scan ===
[scanned copy]
STATE OF CO  DRIVER LICENSE
DL NO: TEST-ID-BQJJGR
Name: YUSUF RAY PROXLEY
DOB: 12/26/1965
ADDRESS: 211' STUB CLOSE, PLACEHOLDER SPRIN.GS CO 00027
CLASS: D  SEX: X  HGT: S-05
Issued: 03/04/2004    Expires: 03/04/2012
[image of holder]  [signature]

=== Document 3 of 5: Application summary, 2026-11-17, Loan origination system ===
Application reference: LA-2026-162388
Application date: 11/15/2026
Product: Unsecured personal loan
Amount requested: 44,600.00 USD
Purpose: Debt consolidation
Primary applicant 1
  Name: Joe Proxley
  Date of birth: 12/26/1965
  Home address: 211 Stub Close
  City / State / ZIP: Placeholder Springs, CO 00027
  Phone: (512) 555-0115
  Employer: Mockridge Logistics
  Position: Office Administrator
  Stated annual income: see attached documents

Housing: Own with mortgage, monthly payment $2,832.46

Liabilities (monthly payments)
Creditor                   | Type      | Balance    | Monthly payment
---------------------------+-----------+------------+----------------
Demoworth Mortgage Company | Mortgage  | 409,641.14 | 2,832.46       
Specimen Credit Union      | Auto loan | 16,005.23  | 375.97         

Assets
  Checking and savings: $36,820.09
  Retirement accounts: $29,083.05

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 4 of 5: Pay stub, 2026-11-15, Loan origination system ===
Mockridge Logistics Inc.
956 Corporate Drive, Placeholder Springs, CO
Employee: Yusuf Proxley    Employee ID: E92017
Pay period: 09/01/2026 - 09/30/2026
Pay date: 09/30/2026    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate  | Current   | YTD       
---------+--------+-------+-----------+-----------
Regular  | 173.33 | 71.68 | 12,425.00 | 111,825.00

Deductions         | Current 
-------------------+---------
Federal income tax | 1,386.34
Social Security    | 770.35  
Medicare           | 180.16  
State income tax   | 575.37  
401(k)             | 745.50  

Gross pay (current): $12,425.00
Net pay: $8,767.28    Paid by direct deposit
YTD gross: $111,825.00    YTD net: $78,905.52

=== Document 5 of 5: Pay stub, November 21, 2026, Customer upload portal ===
Mockridge Logistics Inc.
956 Corporate Drive, Placeholder Springs, CO
Employee: Yusuf Proxley    Employee ID: E92017
Pay period: 10/01/2026 - 10/31/2026
Pay date: 10/30/2026    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate  | Current   | YTD       
---------+--------+-------+-----------+-----------
Regular  | 173.33 | 71.68 | 12,425.00 | 124,250.00

Deductions         | Current 
-------------------+---------
Federal income tax | 1,386.34
Social Security    | 770.35  
Medicare           | 180.16  
State income tax   | 575.37  
401(k)             | 745.50  

Gross pay (current): 12,425.00 USD
Net pay: 8,767.28 USD    Paid by direct deposit
YTD gross: 124,250.00 USD    YTD net: 87,672.79 USD
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "44600.00", "source_document": 3}, "loan_purpose": {"value": "debt_consolidation", "source_document": 3}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "YUSUF RAY PROXLEY", "source_document": 2}, "date_of_birth": {"value": "1965-12-26", "source_document": 3}, "id_document_type": {"value": "drivers_license", "source_document": 2}, "id_document_number": {"value": "TEST-ID-BQJJGR", "source_document": 2}, "address_line1": {"value": "211 Stub Close", "source_document": 3}, "city": {"value": "Placeholder Springs", "source_document": 3}, "postcode_or_zip": {"value": "00027", "source_document": 3}, "employer": {"value": "Mockridge Logistics", "source_document": 3}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Mockridge Logistics Inc.", "amount": "12425.00", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Mockridge Logistics Inc.", "amount": "12425.00", "frequency": "monthly", "basis": "gross", "source_document": 5}], "documents": [{"source_document": 1, "type": "bank_statement", "date": "2026-11-10"}, {"source_document": 2, "type": "identity_document", "date": "2004-03-04"}, {"source_document": 3, "type": "application_summary", "date": "2026-11-15"}, {"source_document": 4, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 5, "type": "pay_stub", "date": "2026-10-30"}], "consistency": [{"field": "applicants[0].full_name", "documents": [2, 3], "authoritative_document": 2, "rule": "identity_document_wins"}]}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {}}`
