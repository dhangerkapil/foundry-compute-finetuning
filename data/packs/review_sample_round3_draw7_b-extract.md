# Review sample, round 3 (generator 1.6.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 7. Verdicts are in data/REVIEW.md.

## b-extract-r3train-2164 (complaint, layout email, noise changed_request, name_variant, quoted_thread, tone)

```text
=== Document 1 of 5: Email, 17/01/2026, Complaints mailbox ===
From: Gale Nullberg <gale.nullberg@example.net>
To: complaints@demoshire.example.com
Date: 17 Jan 2026
Subject: Complaint

This is about my Cashback credit card with Demoshire Building Society. The card number ends in 8220.

I first noticed the problem on 12 Dec 2025 when I checked and nothing had happened. When I called on 13 Dec 2025, I was told it would be sorted within five working days. I asked for copies of my old statements a month ago and they have still not come. A card payment I do not recognise has gone out to Lantern Bay Cafe.

I have better things to do than argue about this. Please sort this out now and confirm when it is done.

Best,
Gale Nullberg
07700 900706

=== Document 2 of 5: Call note, 25 Jan 2026, Contact centre system ===
CALL NOTE | inbound | agent: Avery Fictor | caller: G. Nullberg | 25/01/2026 09:18
- Customer called in.
- Identity verified.
- Checked recent transactions with the customer.
- Customer asked for written confirmation of the complaint.
- Customer asked how long the review will take; explained we will write with an update.
- Confirmed contact preferences: email.

=== Document 3 of 5: Email, 03/02/2026, Complaints mailbox ===
From: Gale Nullberg <gale.nullberg@example.net>
To: complaints@demoshire.example.com
Date: 3 Feb 2026
Subject: Follow-up

This is a follow-up, as the problem is still there. I have had this card for several years. I am really stressed about this and it has kept me up at night.

Having thought about it, I have changed what I am asking for: rather than asking you to deal with my request, I now want a full refund.

Regards,
Gale Nullberg

=== Document 4 of 5: Email, 9 Feb 2026, Complaints mailbox ===
From: Gale Nullberg <gale.nullberg@example.net>
To: complaints@demoshire.example.com
Date: 09/02/2026
Subject: Re: my complaint

I have had no proper answer since 03/02/2026, so I am writing again. Your own records will show what I have described. Tell me what you need from me and I will send it.

I want this put right, and quickly.

Regards,
Gale Nullberg
07700 900706

On 3 Feb 2026, Gale Nullberg wrote:
> From: Gale Nullberg <gale.nullberg@example.net>
> To: complaints@demoshire.example.com
> Date: 3 Feb 2026
> Subject: Follow-up
>
> This is a follow-up, as the problem is still there. I have had this card for several years. I am really stressed about this and it has kept me up at night.
>
> Having thought about it, I have changed what I am asking for: rather than asking you to deal with my request, I now want a full refund.
>
> Regards,
> Gale Nullberg

=== Document 5 of 5: Activity extract (internal), 10/02/2026, Card account system ===
CARD ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 12/10/2025 to 13/12/2025    Currency: GBP
Printed: 10/02/2026 by complaints investigation

Date        Description                                              Amount     Balance
17/10/2025  Card purchase Brookside Pet Supplies TESTBURY             40.86      773.49
21/10/2025  Card purchase Summit DIY TESTBURY                         91.62      865.11
24/10/2025  Card purchase Corner Pharmacy TESTBURY                    11.85      876.96
24/10/2025  Card purchase Maple Street Cafe TESTBURY                   7.87      884.83
27/10/2025  Card purchase Brookside Pet Supplies TESTBURY             33.12      917.95
28/10/2025  Card purchase Elm Road Bakery TESTBURY                    13.13      931.08
29/10/2025  Card purchase Corner Pharmacy TESTBURY                    11.13      942.21
30/10/2025  Card purchase Brookside Pet Supplies TESTBURY             21.48      963.69
01/11/2025  Card purchase Corner Pharmacy TESTBURY                     9.40      973.09
01/11/2025  Payment received - thank you                            -681.16      291.93
04/11/2025  Card purchase Corner Pharmacy TESTBURY                     9.27      301.20
07/11/2025  Card purchase Elm Road Bakery TESTBURY                    10.50      311.70
19/11/2025  Card purchase Corner Pharmacy TESTBURY                    15.26      326.96
20/11/2025  Card purchase Ridgeway Fuel TESTBURY                      73.25      400.21
29/11/2025  Payment received - thank you                            -280.15      120.06
02/12/2025  Card purchase Elm Road Bakery TESTBURY                     4.75      124.81
05/12/2025  Card purchase Elm Road Bakery TESTBURY                     4.33      129.14
11/12/2025  Card purchase Ridgeway Fuel TESTBURY                      65.80      194.94

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"complainant_name": {"value": "Gale Nullberg", "source_document": 1}, "account_last4": {"value": "8220", "source_document": 1}, "product": {"value": "Cashback credit card", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "refund", "source_document": 3}, "issues": [{"issue": "servicing_delay", "evidence_quote": "I asked for copies of my old statements a month ago and they have still not come.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "unauthorized_transaction", "evidence_quote": "A card payment I do not recognise has gone out to Lantern Bay Cafe.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-01-17", "channel": "email", "party": "customer", "source_document": 1}, {"date": "2026-01-25", "channel": "phone", "party": "customer", "source_document": 2}, {"date": "2026-02-03", "channel": "email", "party": "customer", "source_document": 3}, {"date": "2026-02-09", "channel": "email", "party": "customer", "source_document": 4}], "consistency": [{"field": "desired_outcome", "documents": [1, 3], "authoritative_document": 3, "rule": "latest_customer_statement_wins"}]}`

## b-extract-r3train-1549 (complaint, layout letter, noise name_variant, ocr, quoted_thread)

```text
=== Document 1 of 5: Letter (scanned), 13/05/2026, Post room ===
Sami Placeholt
1 Stub Close
Fixturby ZZ99 5JJ

Complaints Department
Sampleton Bank UK

To whom it may concern,

This is about my Cashback credit card with Sampleton Bank UK. I saw that something was wrong on 17/04/2026, when my card was declined and I could not log in. You blocked my account and then closed it, and I still have not been told why.

I would like my account restored.

`Kind regards,
Sami Placeholt

=== Document 2 of 5: Email, 11 May 2026, Complaints mailbox ===
From: Sami Placeholt <sami40@example.com>
To: complaints@sampleton.example.com
Date: 11/05/2026
Subject: Follow-up

I am writing again about my complaint of 07/05/2026. I took screenshots at the time and still have them.

Best,
Sami Placeholt

=== Document 3 of 5: Case note (internal), 14/05/2026, Case management system ===
Case note added 14/05/2026 by Yusuf Mockridge (complaints handler).
Internal note, not customer facing.
Complaint reference CR/4735804.
Allocated to the investigations queue.
Reviewed the call recordings from the last month.
Next update to the customer due in five working days.

=== Document 4 of 5: Email, 20/05/2026, Complaints mailbox ===
From: Sami Placeholt <sami40@example.com>
To: complaints@sampleton.example.com
Date: 20 May 2026
Subject: Complaint - still waiting

I have had no proper answer since 11 May 2026, so I am writing again. I use this card for most of my day-to-day spending.

Best,
Sami Placeholt

On 11/05/2026, Sami Placeholt wrote:
> From: Sami Placeholt <sami40@example.com>
> To: complaints@sampleton.example.com
> Date: 11/05/2026
> Subject: Follow-up
>
> I am writing again about my complaint of 07/05/2026. I took screenshots at the time and still have them.
>
> Best,
> Sami Placeholt

=== Document 5 of 5: Call note, 22/05/2026, Contact centre system ===
CALL NOTE | inbound | agent: Yusuf Mockridge | caller: SAMI PLACEHOLT | 22 May 2026 09:23
- Customer called in.
- Identity verified.
- Explained the complaints process and what happens next.
- Customer was upset during the call; offered a call back at a better time.
- Customer asked how long the review will take; explained we will write with an update.
- Confirmed contact preferences: email.
- Advised customer we will write within the usual timescale.
```

Gold: `{"complainant_name": {"value": "Sami Placeholt", "source_document": 1}, "account_last4": {"value": "UNKNOWN", "source_document": null}, "product": {"value": "Cashback credit card", "source_document": 1}, "firm_reference": {"value": "CR/4735804", "source_document": 3}, "desired_outcome": {"value": "reopen_account", "source_document": 1}, "issues": [{"issue": "account_closure", "evidence_quote": "You blocked my account and then closed it, and I still have not been told why.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "UNKNOWN", "channel": "letter", "party": "customer", "source_document": 1}, {"date": "2026-05-11", "channel": "email", "party": "customer", "source_document": 2}, {"date": "2026-05-20", "channel": "email", "party": "customer", "source_document": 4}, {"date": "2026-05-22", "channel": "phone", "party": "customer", "source_document": 5}], "consistency": []}`

## b-extract-r3train-0969 (fnol, layout fax, noise mixed_date_formats, ocr)

```text
=== Document 1 of 4: Faxed loss notice, 2026-04-07, Fax inbound ===
[scan quality: low]
FAX FROM (206) 555-0141  2026-04-07  PAGE 1 OF 1
PROPERTY LOSS NOTICE
POL|CY NUMBER: HO-8013247
NAME OF INSURED: Otto Stubbington
DATE OF LOSS: 2026-04-05
TIME OF
LOSS: 3:35 pm
LOCATION OF LOSS: 429 Mock Boulevard, Exampleport, WA 00053
DESCRIPTION OF LOSS: shaking from the earthquake breaking the windows
INJURIES: No injuries
POLICE / FIRE DEPT. REPORT NO.: 
ESTIMATED AMOUNT: $25,000
INSURED PHONE (BEST): (206) 555-0156
REPORTED BY: Insured
REMARKS: The insured heard it happen and went to look straight away. The insured would like someone to look at it before any repairs start. Lives in a' rented house; told the landlord the same day.

=== Document 2 of 4: Claim acknowledgement, April 7, 2026, Claims system ===
Dear Otto Stubbington,

Re: your claim

Claim number   | CLM-2026-511962
Policy         | HO-8013247
Reported on    | 04/07/2026
Your adjuster  | Vik Specimen
Direct line    | (206) 555-0199

We have received your report and your adjuster will be in touch within one to two business days. Please quote your claim number whenever you contact us.

While you wait, please keep receipts for emergency repairs, hotel and meal receipts if you cannot stay at home and a list of damaged items with their age and where you bought them, and take photos before anything is repaired or thrown away. If you need to move out while repairs are done, call your adjuster first.

Nothing in this letter waives any of the terms or conditions of your policy. It is a crime to knowingly provide false, incomplete or misleading information to an insurance company for the purpose of defrauding it.

Customer Claims Center

=== Document 3 of 4: Email from insured, April 8, 2026, Claims mailbox ===
From: otto83@example.com
To: claims@example.com
Date: April 8, 2026
Subject: More information

Hello,

Thank you for the letter with my claim number.

I can be there to let the adjuster in any weekday after 4.

Let me know if it is easier to talk on the phone.

Best,
Otto Stubbington

=== Document 4 of 4: Photo index, April 9, 2026, Claims document system ===
Photo index for claim CLM-2026-511962
Uploaded by: insured via portal
Times are when each photo was taken.
#  | File         | Taken            | Caption           
---+--------------+------------------+-------------------
1  | IMG_5505.jpg | 2026-04-05 19:40 | Close-up of damage
2  | IMG_3938.jpg | 2026-04-06 08:38 | Damaged items     
3  | IMG_4442.jpg | 2026-04-06 13:50 | Back yard         
4  | IMG_8807.jpg | 2026-04-06 17:53 | Damaged items     
5  | IMG_4146.jpg | 2026-04-06 18:22 | Close-up of damage
6  | IMG_1578.jpg | 2026-04-07 08:46 | Close-up of damage
7  | IMG_8874.jpg | 2026-04-07 09:04 | Damaged items     
8  | IMG_3059.jpg | 2026-04-07 12:48 | Roof              
9  | IMG_7452.jpg | 2026-04-07 16:49 | Roof              
10 | IMG_1713.jpg | 2026-04-07 17:29 | Roof              
11 | IMG_2998.jpg | 2026-04-07 17:57 | Exterior front    
12 | IMG_2309.jpg | 2026-04-07 20:10 | Roof              
13 | IMG_8562.jpg | 2026-04-08 11:55 | Roof              
14 | IMG_6072.jpg | 2026-04-08 14:00 | Roof              
15 | IMG_5386.jpg | 2026-04-08 15:03 | Roof              
16 | IMG_3904.jpg | 2026-04-08 18:14 | Wider view        
17 | IMG_5926.jpg | 2026-04-09 08:01 | Roof              
18 | IMG_7269.jpg | 2026-04-09 09:47 | Close-up of damage
19 | IMG_3671.jpg | 2026-04-09 11:17 | Close-up of damage
20 | IMG_7317.jpg | 2026-04-09 13:09 | Exterior front
```

Gold: `{"policy_number": {"value": "HO-8013247", "source_document": 1}, "claim_number": {"value": "CLM-2026-511962", "source_document": 2}, "insured_name": {"value": "Otto Stubbington", "source_document": 1}, "date_of_loss": {"value": "2026-04-05", "source_document": 1}, "time_of_loss": {"value": "15:35", "source_document": 1}, "loss_location": {"value": "429 Mock Boulevard, Exampleport, WA 00053", "source_document": 1}, "loss_description": {"value": "shaking from the earthquake breaking the windows", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "25000.00", "source_document": 1}, "contact_phone": {"value": "(206) 555-0156", "source_document": 1}, "consistency": []}`

## b-extract-r3train-2353 (complaint, layout web_form, noise none)

```text
=== Document 1 of 3: Web form, June 20, 2026, Complaints web form ===
Online complaint form
Submitted: June 20, 2026 12:11
Name: Hana Draftwell
Email: hana.draftwell@example.net
Product: student credit card
Describe your complaint: I am writing about my student credit card. (card ending 2609) I saw that something was wrong on 05/28/2026, when an application for credit was turned down. Your report to the credit bureaus still shows an account I closed last year as open. It meant I had to take time off work to sort it out. Please call me after work if you need to speak to me. I want the wrong entry removed from my credit report.

=== Document 2 of 3: Case note (internal), June 21, 2026, Case management system ===
Case note added June 21, 2026 by Zora Trialby (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-480335.
Reviewed the call recordings from the last month.
Vulnerability check completed; no support needs recorded.

=== Document 3 of 3: Case note (internal), June 23, 2026, Case management system ===
Case note added June 23, 2026 by Zora Trialby (complaints handler).
Internal note, not customer facing.
Allocated to the investigations queue.
Checked the card account history; awaiting team leader review.
Next update to the customer due in five business days.
```

Gold: `{"complainant_name": {"value": "Hana Draftwell", "source_document": 1}, "account_last4": {"value": "2609", "source_document": 1}, "product": {"value": "student credit card", "source_document": 1}, "firm_reference": {"value": "CMP-2026-480335", "source_document": 2}, "desired_outcome": {"value": "correct_credit_report", "source_document": 1}, "issues": [{"issue": "credit_reporting_error", "evidence_quote": "Your report to the credit bureaus still shows an account I closed last year as open.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-06-20", "channel": "web_form", "party": "customer", "source_document": 1}], "consistency": []}`

## b-extract-r3train-1781 (complaint, layout email, noise changed_request, ocr)

```text
=== Document 1 of 3: Email, 29/09/2026, Complaints mailbox ===
From: Luca Mockridge <luca51@example.com>
To: complaints@demoshire.example.com
Date: 29 Sep 2026
Subject: Formal complaint

I am writing about my Everyday Saver account. (account ending 4165)

I saw that something was wrong on 06/09/2026, when I checked my credit report. I phoned you on 7 Sep 2026 and was told it would be sorted within five working days. My credit report now shows a late payment from you that never happened. A different person then told me I should wait for my next statement.

My statement shows Copperleaf Outdoor charged me 1,782.86 GBP twice for one purchase. I usually pick up my mobile in the afternoon. Please correct my credit file.

Thanks,
Luca Mockridge

=== Document 2 of 3: Letter (scanned), 12 Oct 2026, Post room ===
[scanned copy]
Luca Mockridge
117 Specimen Pla'ce
Dummington ZZ99 5SZ

06/10/2026

Co`mp1aints Department
Demoshire Building Society

Dear 5ir or Madam,

I am writing' again about my complaint of 29 Sep 2026. I am changing my request. Instead o'f asking you to correct my credit file, I now w'ant an apology and compensation for my time.

Yours faithfully.,
Luca Mockridge

=== Document 3 of 3: Activity extract (internal), 06/10/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 18/07/2026 to 13/09/2026    Currency: GBP
Printed: 06/10/2026 by complaints investigation

Date        Description                                              Amount     Balance
20/07/2026  Transfer to current account                             -133.65    3,597.58
20/07/2026  Transfer to current account                             -399.03    3,198.55
25/07/2026  Transfer to current account                             -330.39    2,868.16
28/07/2026  Transfer from current account                            414.70    3,282.86
29/07/2026  Transfer from current account                            566.36    3,849.22
04/08/2026  Transfer to current account                             -260.44    3,588.78
07/08/2026  Transfer to current account                             -369.75    3,219.03
11/08/2026  Transfer from current account                            106.01    3,325.04
14/08/2026  Interest paid                                              5.34    3,330.38
16/08/2026  Transfer from current account                            348.24    3,678.62
25/08/2026  Transfer from current account                            245.77    3,924.39
26/08/2026  Transfer from current account                            468.11    4,392.50
26/08/2026  Transfer from current account                            410.07    4,802.57
04/09/2026  Card purchase Copperleaf Outdoor                      -1,782.86    3,019.71
04/09/2026  Card purchase Copperleaf Outdoor                      -1,782.86    1,236.85
05/09/2026  Transfer from current account                            207.49    1,444.34
06/09/2026  Transfer from current account                            485.85    1,930.19
13/09/2026  Interest paid                                              3.22    1,933.41

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Luca Mockridge", "source_document": 1}, "account_last4": {"value": "4165", "source_document": 1}, "product": {"value": "Everyday Saver account", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "apology_compensation", "source_document": 2}, "issues": [{"issue": "credit_reporting_error", "evidence_quote": "My credit report now shows a late payment from you that never happened.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "billing_error", "evidence_quote": "My statement shows Copperleaf Outdoor charged me 1,782.86 GBP twice for one purchase.", "amount": "1782.86", "amount_source_document": 1, "source_document": 1}], "contacts": [{"date": "2026-09-29", "channel": "email", "party": "customer", "source_document": 1}, {"date": "2026-10-06", "channel": "letter", "party": "customer", "source_document": 2}], "consistency": [{"field": "desired_outcome", "documents": [1, 2], "authoritative_document": 2, "rule": "latest_customer_statement_wins"}]}`

## b-extract-r3train-0566 (submission, layout classic, noise none)

```text
=== Document 1 of 4: Broker covering email, 01/04/2026, submissions inbox ===
From: Kit Fakenham-Lowe <kit40@example.org>
To: submissions@example.com
Date: 01/04/2026
Subject: New business submission - Demoworth Restaurants Co. - eff 03/01/2026

Hi Dana,

Please find attached our new business submission for Demoworth Restaurants Co., which operates a group of casual dining restaurants from 7 locations.

Lines requested: Building and Contents, CGL, Excess Liability
Proposed effective date: 03/01/2026
Requesting a loss limit of $8,800,000.00 per occurrence, all perils, with flood in the annual aggregate at the same figure.
The commercial auto stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- General liability: annual gross sales $44,850,000.00; 7 premises.
- Umbrella: over the general liability and auto liability; follow form.

Risk details:
- Contracts include hold-harmless wording in the insured's favor.
- Locs 1 and 6 are leased; the lease makes the insured responsible for insuring the building.
- Certificates of insurance are collected from all subcontractors and vendors.
- Floors are inspected and logged every two hours during opening hours.

Attachments: Schedule of values; Commercial Property loss run; General Liability loss run.
Please call me with any questions.

Thanks,
Kit Fakenham-Lowe
Bluefield Risk Partners
(919) 555-0136

=== Document 2 of 4: Schedule of values, 01/04/2026, email attachment ===
STATEMENT OF VALUES - Demoworth Restaurants Co.
Values in USD

Loc # | Street Address                             | Construction            | Occupancy  | Year Built | Stories | Sprinklered | Building    | Contents   | Business Income | Total TIV 
------+--------------------------------------------+-------------------------+------------+------------+---------+-------------+-------------+------------+-----------------+-----------
001   | 4028 Stub Close, Stubbsville, GA 00094     | ISO 6 - Fire Resistive  | Restaurant | 2019       | 2       | P           | 4,044,000   | 903,000    | $620,000        | $5,567,000
002   | 344 Demo Drive, Stubbsville, GA 00020      | Fire Resistive          | Restaurant | 1999       | 1       | P           | $2,407,000  | $831,000   | 414,000         | 3,652,000 
003   | 2769 Trial Parkway, Stubbsville, GA 00047  | Non-Combustible         | Restaurant | 1959       | 1       | N           | 1,775,000   | $785,000   | $410,000        | $2,970,000
004   | 6920 Dummy Terrace, Stubbsville, GA 00065  | Non-Combustible         | Restaurant | 1964       | 1       | P           | $1,585,000  | $732,000   | $477,000        | 2,794,000 
005   | 5998 Trial Parkway, Stubbsville, GA 00048  | Masonry                 | Restaurant | 1948       | 1       | P           | 1,488,000   | $554,000   | $247,000        | $2,289,000
006   | 6958 Trial Parkway, Stubbsville, GA 00062  | Fire Resistive          | Restaurant | 1944       | 2       | P           | $3,527,000  | $1,502,000 | $1,110,000      | 6,139,000 
007   | 5745 Mock Boulevard, Stubbsville, GA 00031 | Modified Fire Resistive | Restaurant | 1986       | 2       | Y           | 4,679,000   | $2,128,000 | 0               | $6,807,000
      | TOTAL                                      |                         |            |            |         |             | $19,505,000 | $7,435,000 | 3,278,000       | 30,218,000

=== Document 3 of 4: Commercial Property loss run, 12/22/2025, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Demoworth Restaurants Co.
Policy: CP2048983   Terms: 03/01/2022 to 03/01/2026
Valued as of: 12/22/2025

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve   | Incurred  
----------+--------+-----------+-----------+-----------
2022-2023 | 4      | 31,281.93 | 0.00      | 31,281.93 
2023-2024 | 2      | 27,732.63 | 0.00      | 27,732.63 
2024-2025 | 6      | 80,226.05 | 58,626.03 | 138,852.08
2025-2026 | 2      | 5,592.70  | 8,123.96  | 13,716.66 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                                  | Status   | Paid      | Reserve   | Incurred 
---------+-----------+--------------+----------------------------------------------+----------+-----------+-----------+----------
PR195404 | 2024-2025 | 05/21/2024   | Ice machine supply line leak                 | Closed   | 3,171.00  | 0.00      | 3,171.00 
PR410049 | 2022-2023 | 09/01/2022   | Water damage - burst supply pipe             | Closed   | 2,250.93  | 0.00      | 2,250.93 
PR465983 | 2024-2025 | 12/10/2024   | PVC water main cracked under slab            | Open     | 0.00      | 33,762.07 | 33,762.07
PR488148 | 2025-2026 | 11/04/2025   | Floor drain backup                           | Closed   | 5,592.70  | 0.00      | 5,592.70 
PR566216 | 2024-2025 | 04/18/2024   | Severe hail, roof cover replaced             | Closed   | 26,025.35 | 0.00      | 26,025.35
PR580938 | 2024-2025 | 02/20/2025   | Toilet supply line failed overnight          | Open     | 1,017.00  | 2,209.00  | 3,226.00 
PR620297 | 2022-2023 | 03/07/2022   | Hail damage to rooftop condenser fins        | Closed   | 4,019.00  | 0.00      | 4,019.00 
PR640645 | 2022-2023 | 08/26/2022   | Car jumped curb into storefront              | Closed   | 10,635.00 | 0.00      | 10,635.00
PR789741 | 2023-2024 | 04/15/2023   | Floor drain backup                           | Closed   | 18,388.63 | 0.00      | 18,388.63
PR828465 | 2023-2024 | 02/02/2024   | Broken fitting on domestic water line        | Closed   | 9,344.00  | 0.00      | 9,344.00 
PR885562 | 2024-2025 | 05/28/2024   | Water line to roof unit burst                | Closed   | 27,353.00 | 0.00      | 27,353.00
PR961356 | 2025-2026 | 10/18/2025   | Electrical arcing in main distribution panel | Open     | 0.00      | 8,123.96  | 8,123.96 
PR973974 | 2022-2023 | 11/18/2022   | Fire in lighting ballast                     | Closed   | 14,377.00 | 0.00      | 14,377.00
PR974036 | 2024-2025 | 05/03/2024   | Sprinkler head leakage, no fire              | Reopened | 22,659.70 | 22,654.96 | 45,314.66

Claims: 14   Total paid: 144,833.31   Total reserve: 66,749.99

=== Document 4 of 4: General Liability loss run, 12/22/2025, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Demoworth Restaurants Co.
Policy: CGL6993231   Terms: 03/01/2022 to 03/01/2026
Valued as of: 12/22/2025

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2022-2023 | 0      | 0.00       | 0.00    | 0.00      
2023-2024 | 0      | 0.00       | 0.00    | 0.00      
2024-2025 | 1      | 207,919.00 | 0.00    | 207,919.00
2025-2026 | 1      | 49,754.00  | 0.00    | 49,754.00 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                     | Status | Paid    | Reserve | Incurred
---------+-----------+--------------+---------------------------------+--------+---------+---------+---------
GL138434 | 2024-2025 | 04/04/2024   | Fall on stairs - handrail loose | Closed | 207,919 | 0       | 207,919 
GL570150 | 2025-2026 | 05/26/2025   | Fall on stairs - handrail loose | Closed | 49,754  | 0       | 49,754  

Claims: 2   Total paid: 257,673.00   Total reserve: 0.00
```

Gold: `{"insured_name": {"value": "Demoworth Restaurants Co.", "source_document": 1}, "broker_name": {"value": "Bluefield Risk Partners", "source_document": 1}, "effective_date": {"value": "2026-03-01", "source_document": 1}, "line_of_business": {"value": "Building and Contents, CGL, Excess Liability", "source_document": 1}, "requested_limit": {"value": "8800000.00", "source_document": 1}, "locations": [{"location_number": "001", "address": "4028 Stub Close, Stubbsville, GA 00094", "construction": "ISO 6 - Fire Resistive", "occupancy": "Restaurant", "year_built": "2019", "stories": "2", "sprinklered": "partial", "building_value": "4044000.00", "contents_value": "903000.00", "business_income_value": "620000.00", "source_document": 2}, {"location_number": "002", "address": "344 Demo Drive, Stubbsville, GA 00020", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1999", "stories": "1", "sprinklered": "partial", "building_value": "2407000.00", "contents_value": "831000.00", "business_income_value": "414000.00", "source_document": 2}, {"location_number": "003", "address": "2769 Trial Parkway, Stubbsville, GA 00047", "construction": "Non-Combustible", "occupancy": "Restaurant", "year_built": "1959", "stories": "1", "sprinklered": "no", "building_value": "1775000.00", "contents_value": "785000.00", "business_income_value": "410000.00", "source_document": 2}, {"location_number": "004", "address": "6920 Dummy Terrace, Stubbsville, GA 00065", "construction": "Non-Combustible", "occupancy": "Restaurant", "year_built": "1964", "stories": "1", "sprinklered": "partial", "building_value": "1585000.00", "contents_value": "732000.00", "business_income_value": "477000.00", "source_document": 2}, {"location_number": "005", "address": "5998 Trial Parkway, Stubbsville, GA 00048", "construction": "Masonry", "occupancy": "Restaurant", "year_built": "1948", "stories": "1", "sprinklered": "partial", "building_value": "1488000.00", "contents_value": "554000.00", "business_income_value": "247000.00", "source_document": 2}, {"location_number": "006", "address": "6958 Trial Parkway, Stubbsville, GA 00062", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1944", "stories": "2", "sprinklered": "partial", "building_value": "3527000.00", "contents_value": "1502000.00", "business_income_value": "1110000.00", "source_document": 2}, {"location_number": "007", "address": "5745 Mock Boulevard, Stubbsville, GA 00031", "construction": "Modified Fire Resistive", "occupancy": "Restaurant", "year_built": "1986", "stories": "2", "sprinklered": "yes", "building_value": "4679000.00", "contents_value": "2128000.00", "business_income_value": "0.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-03-07", "cause": "Hail damage to rooftop condenser fins", "paid": "4019.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2022-08-26", "cause": "Car jumped curb into storefront", "paid": "10635.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2022-09-01", "cause": "Water damage - burst supply pipe", "paid": "2250.93", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2022-11-18", "cause": "Fire in lighting ballast", "paid": "14377.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2023-04-15", "cause": "Floor drain backup", "paid": "18388.63", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2024-02-02", "cause": "Broken fitting on domestic water line", "paid": "9344.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2024-04-04", "cause": "Fall on stairs - handrail loose", "paid": "207919.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 4}, {"date_of_loss": "2024-04-18", "cause": "Severe hail, roof cover replaced", "paid": "26025.35", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2024-05-03", "cause": "Sprinkler head leakage, no fire", "paid": "22659.70", "reserved": "22654.96", "status": "reopened", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2024-05-21", "cause": "Ice machine supply line leak", "paid": "3171.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2024-05-28", "cause": "Water line to roof unit burst", "paid": "27353.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2024-12-10", "cause": "PVC water main cracked under slab", "paid": "0.00", "reserved": "33762.07", "status": "open", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2025-02-20", "cause": "Toilet supply line failed overnight", "paid": "1017.00", "reserved": "2209.00", "status": "open", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2025-05-26", "cause": "Fall on stairs - handrail loose", "paid": "49754.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 4}, {"date_of_loss": "2025-10-18", "cause": "Electrical arcing in main distribution panel", "paid": "0.00", "reserved": "8123.96", "status": "open", "valuation_date": "2025-12-22", "source_document": 3}, {"date_of_loss": "2025-11-04", "cause": "Floor drain backup", "paid": "5592.70", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-22", "source_document": 3}], "totals": {"location_count": "7", "total_building": "19505000.00", "total_contents": "7435000.00", "total_business_income": "3278000.00", "total_insured_value": "30218000.00", "loss_count": "16", "total_paid": "402506.31", "total_reserved": "66749.99", "total_incurred": "469256.30"}, "consistency": []}`

## b-extract-r3train-0607 (fnol, layout web_form, noise prior_loss_mention)

```text
=== Document 1 of 3: Web claim form, February 16, 2026, Customer portal ===
FIRST NOTICE OF LOSS - ONLINE FORM
Submitted February 16, 2026 10:21
Policy number: HO-9117987
Policyholder name: Luca Stubbington
Date of loss: February 12, 2026
Time of loss: Not sure
Where did it happen: 8823 Dummy Terrace, Mockburg, PA 00076
What happened (short description): ice along the gutters and water coming through the wall
Was anyone injured: Nobody was hurt
Estimated damage: $1,200
Best phone number: (215) 555-0198
Preferred contact time: Morning
Property or vehicle details: Dwelling: townhouse, built 2008, owner-occupied. Mortgage company listed on the policy: Sandboxer Home Lending.
Additional details: We noticed the damage when we came home from work. We have put buckets under the drips and moved the furniture away. We do not know yet how much of the contents is damaged. We had a previous claim, CLM-2023-052574, for a kitchen fire; it is closed.

=== Document 2 of 3: Claim acknowledgement, February 16, 2026, Claims system ===
Dear Luca Stubbington,

Thank you for reporting your loss. We have opened claim C268739338 under policy HO-9117987. Your claim is assigned to Hugo Mockridge, who will contact you within one business day. You can reach your adjuster directly on (215) 555-0157.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. Any person who knowingly and with intent to defraud files a claim containing false information may be committing a crime.

Claims Service Team

=== Document 3 of 3: Contractor estimate, February 22, 2026, Uploaded by insured ===
Templeby Roofing and Restoration
Phone (215) 555-0136
Estimate for: Luca Stubbington

Item                      | Qty | Unit price | Amount (USD)
--------------------------+-----+------------+-------------
Insulation replace (SF)   | 187 | 1.95       | 364.65      
Paint ceiling (SF)        | 139 | 1.27       | 176.53      
Dehumidifier rental (day) | 3   | 93.04      | 279.12      
Subtotal                  |     |            | 820.30      
Sales tax                 |     |            | 67.67       

TOTAL ESTIMATE: $887.97
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-9117987", "source_document": 1}, "claim_number": {"value": "C268739338", "source_document": 2}, "insured_name": {"value": "Luca Stubbington", "source_document": 1}, "date_of_loss": {"value": "2026-02-12", "source_document": 1}, "time_of_loss": {"value": "UNKNOWN", "source_document": null}, "loss_location": {"value": "8823 Dummy Terrace, Mockburg, PA 00076", "source_document": 1}, "loss_description": {"value": "ice along the gutters and water coming through the wall", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "887.97", "source_document": 3}, "contact_phone": {"value": "(215) 555-0198", "source_document": 1}, "consistency": [{"field": "estimated_amount", "documents": [1, 3], "authoritative_document": 3, "rule": "latest_estimate_wins"}]}`

## b-extract-r3train-0624 (kyc_loan, layout application_first, noise mixed_date_formats)

```text
=== Document 1 of 5: Loan application summary, February 19, 2027, Loan origination system ===
Application reference: LA-2027-394057
Application date: 19 Feb 2027
Product: Unsecured personal loan
Amount requested: $4,000.00
Purpose: Wedding costs
Expected note date: 3 Apr 2027
Primary applicant 1
  Name: Bea Draftwell
  Date of birth: 16 Jul 1971
  Home address: 3004 Trial Parkway
  City / State / ZIP: Synthfield, IL 00013
  Phone: (630) 555-0192
  Employer: Fixtureson Coffee Roasters
  Position: Roaster
  Stated annual income (gross): $64,700.00

Housing: Own with mortgage, monthly payment $707.65

Liabilities (monthly payments)
Creditor                          | Type         | Balance    | Monthly payment
----------------------------------+--------------+------------+----------------
Mockford Mortgage Servicing       | Mortgage     | 170,168.02 | 707.65         
Dummer Credit Union               | Auto loan    | 7,942.79   | 199.28         
Exampleton Student Loan Servicing | Student loan | 8,371.95   | 90.00          

Assets
  Checking and savings: $26,455.70
  Retirement accounts: $116,964.14

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 2 of 5: Earnings statement, 02/19/2027, Loan origination system ===
Fixtureson Coffee Roasters Holdings Inc.
557 Corporate Drive, Synthfield, IL
Employee: Bea Draftwell    Employee I'D: E88415
Pay period: 1 Feb 2027 - 15 Feb 2027
Pay date: 12 Feb 2027    Pay frequency: Semimonthly

Earnings | Hours | Rate    | Current  | YTD     
---------+-------+---------+----------+---------
Regular  | 86.67 | 23.7010 | 2,054.17 | 6,162.51
Overtime | 2.00  | 35.55   | 71.10    | 426.60  

Deductions         | Current
-------------------+--------
Federal income tax | 171.55 
Social 5ecurity    | 131.77 
Medicare           | 30.82  
State income tax   | 94.06  
401(k)             | 106.26 

Gross' pay (current): $2,125.27
Net pay: $1,590.81    Paid by direct deposit
YTD gross: $6,589.11    YTD nct: $4,931.50

=== Document 3 of 5: Pay stub, February 25, 2027, Branch scan ===
[scanned copy]
Fixtureson Coffee Roasters Holdings Inc.
557 Corporate Drive, Synthfield, IL
Employee: Bea Draftwell    Employee ID: E88415
Pay period: 01/16/2027 - 01/31/2027
Pay date: 01/29/2027    Pay frequency: Twice monthly (15th and last day)

Earnings | Hours | Rate    | Current  | YTD     
---------+-------+---------+----------+---------
Regular  | 86.67 | 23.7010 | 2.,054.17 | 4,108.34
Overtime | 10.O0 | 35.55   | 355.50   | 355.50  

Deductions         | Current
-------------------+--------
Federal income tax | 194.50 
Social Security    | 149.40 
Medicare           | 34.94  
State income tax   | 107.44 
401(k)           
 | 120.48 

Gross pay (current): $2,409.67
Net pay: $1,802.91    Paid by direct deposit
YTD gross: $4,463.84    YTD n`et: $3,340.69

=== Document 4 of 5: Bank statement extract, 2027-02-24, Customer upload portal ===
Example Community Bank (specimen)
Account holder(s): Bea Draftwell
Checking account ****8553
Statement period: December 2, 2026 to January 31, 2027
Opening balance: $3,098.08

Date              | Description                                               | Debit  | Credit   | Balance 
------------------+-----------------------------------------------------------+--------+----------+---------
December 3, 2026  | MOCKFORD MORTGAGE SERVICIN PAYMENT                        | 707.65 |          | 2,390.43
December 5, 2026  | DEBIT CARD PURCHASE EXPRESS FUEL MART #2363 SYNTHFIELD IL | 50.86  |          | 2,339.57
December 6, 2026  | DEBIT CARD PURCHASE EXPRESS FUEL MART #2363 SYNTHFIELD IL | 40.61  |          | 2,298.96
December 7, 2026  | STREAMFLIX                                                | 15.49  |          | 2,283.47
December 8, 2026  | DEBIT CARD PURCHASE WELLCARE PHARMACY #2701 SYNTHFIELD IL | 16.36  |          | 2,267.11
December 11, 2026 | EXAMPLETON STUDENT LOAN SE PAYMENT                        | 90.00  |          | 2,177.11
December 11, 2026 | ATM WITHDRAWAL                                            | 200.00 |          | 1,977.11
December 15, 2026 | PAYROLL DEP FIXTURESON COFFEE ROASTE                      |        | 1,537.78 | 3,514.89
December 17, 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET SYNTHFIELD IL         | 38.35  |          | 3,476.54
December 17, 2026 | DEBIT CARD PURCHASE VALLEY LUMBER & SUPPLY SYNTHFIELD IL  | 50.43  |          | 3,426.11
December 19, 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET SYNTHFIELD IL         | 157.07 |          | 3,269.04
December 21, 2026 | COUNTY ELECTRIC COOP AUTOPAY                              | 78.59  |          | 3,190.45
December 21, 2026 | DUMMER CREDIT UNION PAYMENT                               | 199.28 |          | 2,991.17
December 22, 2026 | BEACON CELLULAR AUTOPAY                                   | 83.18  |          | 2,907.99
December 24, 2026 | ATM WITHDRAWAL                                            | 120.00 |          | 2,787.99
December 27, 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET SYNTHFIELD IL         | 119.19 |          | 2,668.80
December 28, 2026 | TUNEBOX MUSIC                                             | 10.99  |          | 2,657.81
December 28, 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET SYNTHFIELD IL         | 109.88 |          | 2,547.93
December 29, 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART #2363 SYNTHFIELD IL | 51.59  |          | 2,496.34
December 31, 2026 | PAYROLL DEP FIXTURESON COFFEE ROASTE                      |        | 1,537.78 | 4,034.12
December 31, 2026 | DEBIT CARD PURCHASE BEAN THERE COFFEE SYNTHFIELD IL       | 27.29  |          | 4,006.83
January 2, 2027   | DEBIT CARD PURCHASE FRESHWAY MARKET SYNTHFIELD IL         | 56.79  |          | 3,950.04
January 3, 2027   | DEBIT CARD PURCHASE EXPRESS FUEL MART #2363 SYNTHFIELD IL | 46.09  |          | 3,903.95
January 4, 2027   | CLOUDDRIVE STORAGE                                        | 2.99   |          | 3,900.96
January 4, 2027   | MOCKFORD MORTGAGE SERVICIN PAYMENT                        | 707.65 |          | 3,193.31
January 5, 2027   | STREAMFLIX                                                | 15.49  |          | 3,177.82
January 5, 2027   | DEBIT CARD PURCHASE THE SANDWICH SHOP SYNTHFIELD IL       | 40.27  |          | 3,137.55
January 10, 2027  | DEBIT CARD PURCHASE PIZZA PALACE SYNTHFIELD IL            | 9.17   |          | 3,128.38
January 10, 2027  | DEBIT CARD PURCHASE VALLEY LUMBER & SUPPLY SYNTHFIELD IL  | 71.97  |          | 3,056.41
January 11, 2027  | EXAMPLETON STUDENT LOAN SE PAYMENT                        | 90.00  |          | 2,966.41
January 14, 2027  | DEBIT CARD PURCHASE BEAN THERE COFFEE SYNTHFIELD IL       | 29.98  |          | 2,936.43
January 15, 2027  | PAYROLL DEP FIXTURESON COFFEE ROASTE                      |        | 1,537.78 | 4,474.21
January 16, 2027  | DEBIT CARD PURCHASE FRESHWAY MARKET SYNTHFIELD IL         | 182.52 |          | 4,291.69
January 17, 2027  | DEBIT CARD PURCHASE FRESHWAY MARKET SYNTHFIELD IL         | 56.84  |          | 4,234.85
January 19, 2027  | ATM WITHDRAWAL                                            | 160.00 |          | 4,074.85
January 19, 2027  | DEBIT CARD PURCHASE FRESHWAY MARKET SYNTHFIELD IL         | 189.54 |          | 3,885.31
January 20, 2027  | COUNTY ELECTRIC COOP AUTOPAY                              | 178.37 |          | 3,706.94
January 21, 2027  | DUMMER CREDIT UNION PAYMENT                               | 199.28 |          | 3,507.66
January 22, 2027  | BEACON CELLULAR AUTOPAY                                   | 83.18  |          | 3,424.48
January 24, 2027  | ATM WITHDRAWAL                                            | 100.00 |          | 3,324.48
January 24, 2027  | DEBIT CARD PURCHASE EXPRESS FUEL MART #2363 SYNTHFIELD IL | 64.04  |          | 3,260.44
January 25, 2027  | TUNEBOX MUSIC                                             | 10.99  |          | 3,249.45
January 25, 2027  | DEBIT CARD PURCHASE BEAN THERE COFFEE SYNTHFIELD IL       | 44.84  |          | 3,204.61
January 28, 2027  | ATM WITHDRAWAL                                            | 140.00 |          | 3,064.61
January 28, 2027  | DEBIT CARD PURCHASE WELLCARE PHARMACY #2701 SYNTHFIELD IL | 45.11  |          | 3,019.50
January 29, 2027  | PAYROLL DEP FIXTURESON COFFEE ROASTE                      |        | 1,802.91 | 4,822.41

Closing balance: $4,822.41

=== Document 5 of 5: Loan officer note, 02/26/2027, Loan origination system ===
Date: February 26, 2027
To: Underwriting queue
From: Esme Specimen, loan officer

Please find the full package for Bea Draftwell attached.
Happy to discuss on a call if anything is unclear.
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "4000.00", "source_document": 1}, "loan_purpose": {"value": "other", "source_document": 1}, "note_date": {"value": "2027-04-03", "source_document": 1}, "applicants": [{"full_name": {"value": "Bea Draftwell", "source_document": 1}, "date_of_birth": {"value": "1971-07-16", "source_document": 1}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "3004 Trial Parkway", "source_document": 1}, "city": {"value": "Synthfield", "source_document": 1}, "postcode_or_zip": {"value": "00013", "source_document": 1}, "employer": {"value": "Fixtureson Coffee Roasters", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Fixtureson Coffee Roasters", "amount": "64700.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Fixtureson Coffee Roasters Holdings Inc.", "amount": "2125.27", "frequency": "semi_monthly", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Fixtureson Coffee Roasters Holdings Inc.", "amount": "2409.67", "frequency": "semi_monthly", "basis": "gross", "source_document": 3}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2027-02-19"}, {"source_document": 2, "type": "pay_stub", "date": "2027-02-12"}, {"source_document": 3, "type": "pay_stub", "date": "2027-01-29"}, {"source_document": 4, "type": "bank_statement", "date": "2027-01-31"}, {"source_document": 5, "type": "cover_note", "date": "2027-02-26"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": true}}`

## b-extract-r3train-1470 (kyc_loan, layout cover_first, noise duplicate_attachment, name_variant, ocr, stale_document)

```text
=== Document 1 of 8: Cover note, January 25, 2027, Loan origination system ===
Date: 01/25/2027
To: Business banking credit
From: Gus Draftwell, loan officer

Please find the full package for Templeby Coffee Roasters Corp. attached.
Requested amount is $620,000.00.
Note signing is booked for 02/14/2027.
Timing is tight, so an early look would help.

=== Document 2 of 8: Application summary, 2027-01-20, Loan origination system ===
Application reference: LA-2027-390013
Application date: 01/18/2027
Product: Small business term loan
Borrower (legal name): Templeby Coffee Roasters Corp.
Entity type: corporation
Amount requested: 620,000.00 USD
Purpose: Working capital
Note date (scheduled): 02/14/2027
Guarantor 1
  Name: E. Stubbington
  Date of birth: 01/16/1981
  Home address: 1585 Demo Drive
  City / State / ZIP: Sampleton, OH 00029
  Phone: (216) 555-0115
  Employer: Templeby Coffee Roasters Corp.
  Position: Owner and managing member
  Stated annual income (gross): $127,500.00

Housing: Own with mortgage, monthly payment $2,901.52

Liabilities (monthly payments)
Creditor                 | Type           | Balance    | Monthly payment
-------------------------+----------------+------------+----------------
Trialby Mortgage Company | Mortgage       | 409,570.86 | 2,901.52       
Fictor Credit Union      | Auto loan      | 30,239.74  | 726.47         
Nullberg Credit Union    | Personal loan  | 10,080.34  | 285.38         
Dummer Bank              | Line of credit | 14,985.30  | 321.40         

Assets
  Checking and savings: $36,975.38
  Retirement accounts: $89,993.78

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 3 of 8: Driver's license scan, January 18, 2027, Customer upload portal ===
[scanned copy]
STATE OF OH  DRIVER LICENSE
DL NO: TEST-ID-APEDHX
Name: ELIO ANN STUBBINGTON
DOB: 01/16/1981
ADDRESS: 1585 DEMO DRIVE, SAMPLETON OH 000`29
CLASS: D  SEX: X  HGT: 5-09
Expires: 09/10/2028
[image of holder]  [signature]

=== Document 4 of 8: Earnings statement, 2027-01-23, Secure message attachment ===
Templeby Coffee Roasters Corp.
721 Main Street, Sampleton, OH
Employee: Elio Stubbington    Employee ID: E50600
Pay period: 01/01/2027 - 01/15/2027
Pay date: 01/15/2027    Pay frequency: Semi-monthly

Earnings | Hours | Rate    | Current  | YTD     
---------+-------+---------+----------+---------
Regular  | 86.67 | 61.2957 | 5,312.50 | 5,312.50

Deductions         | Current
-------------------+--------
Federal income tax | 721.74 
Social Security    | 329.38 
Medicare           | 77.03  
State income tax   | 143.44 
City income tax    | 132.81 

Gross pay (current): $5,312.50
Net pay: $3,908.10    Paid by direct deposit
YTD gross: $5,312.50    YTD net: $3,908.10

=== Document 5 of 8: Payslip, 01/19/2027, Branch scan ===
Templeby Coffee Roasters Corp.
721 Main Street, Sampleton, OH
Employee: Elio Stubbington    Employee ID: E50600
Pay period: 06/16/2026 - 06/30/2026
Pay date: 06/30/2026    Pay frequency: Twice monthly (15th and last day)

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 61.2957 | 5,312.50 | 63,750.00

Deductions         | Current
-------------------+--------
Federal income tax | 721.74 
Social Security    | 329.38 
Medicare           | 77.03  
State income tax   | 143.44 
City income tax    | 132.81 

Gross pay (current): 5,312.50 USD
Net pay: 3,908.10 USD    Paid by direct deposit
YTD gross: 63,750.00 USD    YTD net: 46,897.20 USD

=== Document 6 of 8: Bank statement, 2027-01-20, Loan origination system ===
Example Community Bank (specimen)
Account holder(s): Elio Stubbington
Checking account ****1041
Statement period: 12/03/2026 to 01/02/2027
Opening balance: $1,878.40

Date       | Description                         | Debit  | Credit   | Balance 
-----------+-------------------------------------+--------+----------+---------
12/07/2026 | FICTOR CREDIT UNION PAYMENT         | 726.47 |          | 1,151.93
12/10/2026 | NORTHERN GAS CO AUTOPAY             | 219.33 |          | 932.60  
12/11/2026 | DUMMER BANK PAYMENT                 | 321.40 |          | 611.20  
12/11/2026 | SUNRISE SUPERMARKET SAMPLETON OH    | 131.66 |          | 479.54  
12/13/2026 | MAIN ST BAGELS SAMPLETON OH         | 14.82  |          | 464.72  
12/13/2026 | SUNRISE SUPERMARKET SAMPLETON OH    | 76.38  |          | 388.34  
12/15/2026 | DIRECT DEP TEMPLEBY COFFEE ROASTERS |        | 3,908.10 | 4,296.44
12/17/2026 | BEACON CELLULAR AUTOPAY             | 67.53  |          | 4,228.91
12/22/2026 | NULLBERG CREDIT UNION PAYMENT       | 285.38 |          | 3,943.53
12/22/2026 | MAIN ST BAGELS SAMPLETON OH         | 8.52   |          | 3,935.01
12/24/2026 | CROSSROADS GAS SAMPLETON OH         | 64.26  |          | 3,870.75
12/24/2026 | GOLDEN WOK SAMPLETON OH             | 13.62  |          | 3,857.13
12/26/2026 | ATM WITHDRAWAL                      | 120.00 |          | 3,737.13
12/27/2026 | GOLDEN WOK SAMPLETON OH             | 39.33  |          | 3,697.80
12/31/2026 | DIRECT DEP TEMPLEBY COFFEE ROASTERS |        | 3,908.10 | 7,605.90
01/02/2027 | SMOKEHOUSE BBQ OH                   | 42.01  |          | 7,563.89

Closing balance: $7,563.89

=== Document 7 of 8: Payslip, 01/19/2027, Mobile app upload ===
Templeby Coffee Roasters Corp.
721 Main Street, Sampleton, OH
Employee: Elio Stubbington    Employee ID: E50600
Pay period: 06/16/2026 - 06/30/2026
Pay date: 06/30/2026    Pay frequency: Twice monthly (15th and last day)

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 61.2957 | 5,312.50 | 63,750.00

Deductions         | Current
-------------------+--------
Federal income tax | 721.74 
Social Security    | 329.38 
Medicare           | 77.03  
State income tax   | 143.44 
City income tax    | 132.81 

Gross pay (current): 5,312.50 USD
Net pay: 3,908.10 USD    Paid by direct deposit
YTD gross: 63,750.00 USD    YTD net: 46,897.20 USD

=== Document 8 of 8: Ownership certification, January 18, 2027, Mobile app upload ===
CERTIFICATION REGARDING BENEFICIAL OWNERS OF LEGAL ENTITY CUSTOMERS (summary)
Legal name of entity: Templeby Coffee Roasters Corp.
Section I: individuals owning 25 percent or more, and Section II: one individual with significant control, as listed by the certifying person.

Name             | Title     | Ownership % | Control person
-----------------+-----------+-------------+---------------
Elio Stubbington | Partner   | 50%         | NO            
Bea Quillfeather | Secretary | 12.5%       | No            
Dana Demoworth   | CFO       | 30%         |               
Elio Testwood    | Member    | 7.5%        | Yes           

Certified by: Elio Stubbington
Date of certification: 01/12/2027
```

Gold: `{"business_name": {"value": "Templeby Coffee Roasters Corp.", "source_document": 2}, "loan_amount_requested": {"value": "620000.00", "source_document": 1}, "loan_purpose": {"value": "business", "source_document": 2}, "note_date": {"value": "2027-02-14", "source_document": 1}, "applicants": [{"full_name": {"value": "ELIO ANN STUBBINGTON", "source_document": 3}, "date_of_birth": {"value": "1981-01-16", "source_document": 2}, "id_document_type": {"value": "drivers_license", "source_document": 3}, "id_document_number": {"value": "TEST-ID-APEDHX", "source_document": 3}, "address_line1": {"value": "1585 Demo Drive", "source_document": 2}, "city": {"value": "Sampleton", "source_document": 2}, "postcode_or_zip": {"value": "00029", "source_document": 2}, "employer": {"value": "Templeby Coffee Roasters Corp.", "source_document": 2}}], "beneficial_owners": [{"name": "Elio Stubbington", "ownership_percent": "50", "control_person": "no", "source_document": 8}, {"name": "Bea Quillfeather", "ownership_percent": "12.5", "control_person": "no", "source_document": 8}, {"name": "Dana Demoworth", "ownership_percent": "30", "control_person": "UNKNOWN", "source_document": 8}, {"name": "Elio Testwood", "ownership_percent": "7.5", "control_person": "yes", "source_document": 8}], "income": [{"applicant": 1, "payer": "Templeby Coffee Roasters Corp.", "amount": "127500.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Templeby Coffee Roasters Corp.", "amount": "5312.50", "frequency": "semi_monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Templeby Coffee Roasters Corp.", "amount": "5312.50", "frequency": "semi_monthly", "basis": "gross", "source_document": 5}], "documents": [{"source_document": 1, "type": "cover_note", "date": "2027-01-25"}, {"source_document": 2, "type": "application_summary", "date": "2027-01-18"}, {"source_document": 3, "type": "identity_document", "date": "UNKNOWN"}, {"source_document": 4, "type": "pay_stub", "date": "2027-01-15"}, {"source_document": 5, "type": "pay_stub", "date": "2026-06-30"}, {"source_document": 6, "type": "bank_statement", "date": "2027-01-02"}, {"source_document": 7, "type": "pay_stub", "date": "2026-06-30"}, {"source_document": 8, "type": "beneficial_ownership_table", "date": "2027-01-12"}], "consistency": [{"field": "applicants[0].full_name", "documents": [2, 3], "authoritative_document": 3, "rule": "identity_document_wins"}]}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": ["Elio Stubbington", "Dana Demoworth"], "credit_documents_older_than_four_months": [5, 7], "income_mismatch_by_applicant": {"1": false}}`

## b-extract-r3train-2144 (complaint, layout chat, noise quoted_thread)

```text
=== Document 1 of 5: Chat transcript, April 21, 2026, Sampleton National Bank web chat ===
Chat started 04/21/2026 18:08
Noor (Sampleton National Bank): Hi, I'm Noor. What can I help you with today?
Noor (Sampleton National Bank): Can I just take your name and the ZIP code on the account?
Customer (Yusuf Fictor): Sure, Yusuf Fictor, 00007
Noor (Sampleton National Bank): Thanks for that. How can I help?
Customer (Yusuf Fictor): Hi. I have a problem with my personal loan.
Customer (Yusuf Fictor): My loan account number ends 4961.
Noor (Sampleton National Bank): Can you tell me a bit more?
Customer (Yusuf Fictor): I first noticed the problem on 03/24/2026 when I checked my loan statement.
Customer (Yusuf Fictor): When I called on April 16, 2026, I was told it was being looked into.
Customer (Yusuf Fictor): You charged me a late fee of $30.86 even though my payment was made on time.
Noor (Sampleton National Bank): Thank you, I have passed this to our complaints team.

=== Document 2 of 5: Email, April 28, 2026, Complaints mailbox ===
From: Yusuf Fictor <yfictor@example.org>
To: complaints@sampleton.example.com
Date: April 28, 2026
Subject: Re: my complaint

I am getting back to you because the problem has not gone away. My daughter is helping me write this.

I took screenshots at the time and still have them. If you need to call me, the best time is after six in the evening.

Best,
Yusuf Fictor
(704) 555-0124

=== Document 3 of 5: Email, May 4, 2026, Complaints mailbox ===
From: Yusuf Fictor <yfictor@example.org>
To: complaints@sampleton.example.com
Date: 05/04/2026
Subject: Still not resolved

I am writing again about my complaint of April 21, 2026.

Best,
Yusuf Fictor

On April 28, 2026, Yusuf Fictor wrote:
> From: Yusuf Fictor <yfictor@example.org>
> To: complaints@sampleton.example.com
> Date: April 28, 2026
> Subject: Re: my complaint
>
> I am getting back to you because the problem has not gone away. My daughter is helping me write this.
>
> I took screenshots at the time and still have them. If you need to call me, the best time is after six in the evening.
>
> Best,
> Yusuf Fictor
> (704) 555-0124

=== Document 4 of 5: Case note (internal), May 11, 2026, Case management system ===
Case note added May 11, 2026 by Zora Stubbington (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-439801.
Allocated to the investigations queue.
Reviewed the call recordings from the last month.
Requested the loan payment history from servicing.

=== Document 5 of 5: Activity extract (internal), 05/11/2026, Loan servicing system ===
LOAN PAYMENT HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 05/04/2025 to 03/30/2026    Currency: USD
Printed: 05/11/2026 by complaints investigation

Date        Description                                              Amount     Balance
05/20/2025  Interest charged                                         131.22   12,693.85
05/20/2025  Scheduled payment received - ACH autopay                -341.39   12,352.46
06/20/2025  Interest charged                                         129.03   12,481.49
06/20/2025  Scheduled payment received - ACH autopay                -341.39   12,140.10
07/20/2025  Interest charged                                         126.81   12,266.91
07/20/2025  Scheduled payment received - ACH autopay                -341.39   11,925.52
08/20/2025  Interest charged                                         124.57   12,050.09
08/20/2025  Scheduled payment received - ACH autopay                -341.39   11,708.70
09/20/2025  Interest charged                                         122.30   11,831.00
09/20/2025  Scheduled payment received - ACH autopay                -341.39   11,489.61
10/20/2025  Interest charged                                         120.01   11,609.62
10/20/2025  Scheduled payment received - ACH autopay                -341.39   11,268.23
11/20/2025  Interest charged                                         117.70   11,385.93
11/20/2025  Scheduled payment received - ACH autopay                -341.39   11,044.54
12/20/2025  Interest charged                                         115.36   11,159.90
12/20/2025  Scheduled payment received - ACH autopay                -341.39   10,818.51
01/20/2026  Interest charged                                         113.00   10,931.51
01/20/2026  Scheduled payment received - ACH autopay                -341.39   10,590.12
02/20/2026  Interest charged                                         110.62   10,700.74
02/20/2026  Scheduled payment received - ACH autopay                -341.39   10,359.35
03/20/2026  Interest charged                                         108.21   10,467.56
03/20/2026  Scheduled payment received - ACH autopay                -341.39   10,126.17

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"complainant_name": {"value": "Yusuf Fictor", "source_document": 1}, "account_last4": {"value": "4961", "source_document": 1}, "product": {"value": "personal loan", "source_document": 1}, "firm_reference": {"value": "CMP-2026-439801", "source_document": 4}, "desired_outcome": {"value": "UNKNOWN", "source_document": null}, "issues": [{"issue": "fees_charged", "evidence_quote": "You charged me a late fee of $30.86 even though my payment was made on time.", "amount": "30.86", "amount_source_document": 1, "source_document": 1}], "contacts": [{"date": "2026-04-21", "channel": "chat", "party": "customer", "source_document": 1}, {"date": "2026-04-28", "channel": "email", "party": "customer", "source_document": 2}, {"date": "2026-05-04", "channel": "email", "party": "customer", "source_document": 3}], "consistency": []}`
