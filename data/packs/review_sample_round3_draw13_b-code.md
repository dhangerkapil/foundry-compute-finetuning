# Review sample, round 3 (generator 1.7.6)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 13. Verdicts are in data/REVIEW.md.

## b-code-r3train-2080 (complaint_us, layout social_media, noise name_variant)

```text
=== Document 1 of 4: Social media message, 08/03/2026, Social media team ===
Direct message to @DemoridgeHelp from @jorysam46, sent 08/03/2026
I am writing about my checking account. My account number ends 6663. The bank won't let me withdraw my own funds. The answer I got was that I would need to put my complaint in writing. As a result I had to leave work early twice to deal with this. Also, they won't send me my remaining balance. On top of that, a company keeps debiting my account after I canceled. The next time I called, I was told it was being looked into. They never got back to me on my dispute. Please treat this as the main reason for my complaint. Please explain your decision to me in writing.
- Jory Samplefield

=== Document 2 of 4: Call note, August 5, 2026, Call center system ===
CALL NOTE | inbound | agent: Tova Exampleton | caller: J. Samplefield | August 5, 2026 12:13
- Customer called in.
- Identity verified.
- Complaint logged under reference CMP-2026-627658.
- Explained next steps and how the complaint will be handled.
- Customer became upset; agreed to call back the next day.

=== Document 3 of 4: Email (outbound), 08/10/2026, Customer relations ===
From: Customer Relations <customer.relations@demoridge.example.com>
To: jory.samplefield@example.net
Date: 08/10/2026
Subject: Your complaint

Dear Jory Samplefield,

Thank you for contacting us on August 3, 2026 about your account. We have passed your complaint to our customer relations team under reference CMP-2026-627658. A member of our customer relations team, Tova Exampleton, is now handling your complaint. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. If you need us to write to you in a different way, for example in large print, please let us know.

Yours sincerely,
Tova Exampleton
Customer Relations
Demoridge Savings Bank

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 4: Activity extract (internal), 08/12/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 06/15/2026 to 08/03/2026    Currency: USD
Printed: 08/12/2026 by complaints investigation

Date        Description                                              Amount     Balance
06/18/2026  Salary - Westbrook Logistics payroll                   1,992.02    4,311.78
06/20/2026  Card purchase Ridgeway Fuel Placeholder Springs CO       -61.02    4,250.76
06/20/2026  Card purchase Elm Avenue Bakery Placeholder Springs      -17.16    4,233.60
06/21/2026  Card purchase Elm Avenue Bakery Placeholder Springs      -13.31    4,220.29
06/23/2026  Card purchase Harbor Fresh Market Placeholder Spring    -144.03    4,076.26
06/29/2026  ACH Northfield Fitness membership                        -24.33    4,051.93
07/02/2026  Card purchase Maple Street Diner Placeholder Springs     -54.06    3,997.87
07/02/2026  ACH Northline Mobile                                     -77.49    3,920.38
07/02/2026  Salary - Westbrook Logistics payroll                   1,992.02    5,912.40
07/06/2026  Card purchase Maple Street Diner Placeholder Springs     -31.82    5,880.58
07/07/2026  Card purchase Corner Pharmacy Placeholder Springs CO     -50.80    5,829.78
07/07/2026  Card purchase Harbor Fresh Market Placeholder Spring    -113.59    5,716.19
07/08/2026  Card purchase Corner Pharmacy Placeholder Springs CO     -48.87    5,667.32
07/10/2026  Card purchase Corner Pharmacy Placeholder Springs CO     -27.13    5,640.19
07/13/2026  ACH Bluewater Utilities                                 -128.74    5,511.45
07/16/2026  Salary - Westbrook Logistics payroll                   1,992.02    7,503.47
07/20/2026  Card purchase Summit Hardware Placeholder Springs CO     -10.96    7,492.51
07/22/2026  Card purchase Maple Street Diner Placeholder Springs     -44.28    7,448.23
07/26/2026  Card purchase Corner Pharmacy Placeholder Springs CO     -30.08    7,418.15
07/28/2026  ACH Northfield Fitness membership                        -24.33    7,393.82
07/30/2026  Salary - Westbrook Logistics payroll                   1,992.02    9,385.84
08/01/2026  Card purchase Corner Pharmacy Placeholder Springs CO     -16.78    9,369.06
08/03/2026  ACH Northline Mobile                                     -77.49    9,291.57

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["CFPB-CSA-001", "CFPB-CSA-002", "CFPB-CSA-003", "CFPB-CSA-007"]}`

## b-code-r3val-0247 (complaint_uk, layout social_media, noise name_variant, tone)

```text
=== Document 1 of 5: Social media message, 20/07/2026, Social media team ===
Direct message to @SampletonHelp from @yusufsam6, sent 20/07/2026
This is about my packaged account with Sampleton Bank UK. My account number ends 9274. I rang your helpline on 23 Jun 2026. They said there was nothing they could do. I didn't know what benefits came with the account. I ended up having to use a day of my leave to sort it out. Email is easier for me than phone calls. If this is not sorted out I will take it further. I want an apology and some compensation for my time.
- Yusuf Samplefield

=== Document 2 of 5: Case note (internal), 28 Jul 2026, Case management system ===
Case note added 28 Jul 2026 by Wren Trialby (complaints handler).
Internal note, not customer facing.
Complaint reference CR/4496284.
Reviewed the call recordings from the last month.
Vulnerability check completed; no support needs recorded.

=== Document 3 of 5: Email, 5 Aug 2026, Complaints mailbox ===
From: Yusuf Samplefield <yusuf.samplefield@example.com>
To: complaints@sampleton.example.com
Date: 5 Aug 2026
Subject: Still not resolved

I have had no proper answer since 20/07/2026, so I am writing again. I will be out of town for a few days next week, but email still reaches me.

I use this account for my wages and my household bills. Honestly, I expected better from you.

Thanks,
Yusuf Samplefield

=== Document 4 of 5: Holding reply letter (copy), 11/08/2026, Correspondence system ===
Sampleton Bank UK
Customer Relations

10/08/2026

Dear Mr Samplefield,

Thank you for contacting us on 20 Jul 2026 about your complaint. We have passed your complaint to our customer relations team under reference CR/4496284. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. You can call us on 0808 157 0509 between 8am and 8pm, Monday to Saturday. Please keep this letter, as you may need the reference if you contact us again. If you need us to write to you in a different way, for example in large print, please let us know.

We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

Yours sincerely,
Wren Trialby
Customer Relations
Sampleton Bank UK

=== Document 5 of 5: Call note, 18/08/2026, Contact centre system ===
CALL NOTE | outbound | agent: Wren Trialby | caller: YUSUF SAMPLEFIELD | 17/08/2026 09:39
- Outbound call to customer about the open complaint.
- Identity verified.
- Confirmed contact preferences: email.
- Call duration 15 minutes.
- Explained the complaints process and what happens next.
- Customer was upset during the call; offered a call back at a better time.
- Advised customer we will write within the usual timescale.
```

Gold: `{"code": ["FCA-PKG-02"]}`

## b-code-r3train-0693 (complaint_us, layout letter, noise name_variant, quoted_thread)

```text
=== Document 1 of 5: Letter (scanned), November 10, 2026, Post room ===
Zora Fixtureson
4422 Demo Drive
Demo Falls, MN 00024

November 8, 2026

Complaints Department
Sampleton Credit Solutions

Dear Sir or Madam,

I am writing about my debt relief program. No one returns my calls. I ended up having to spend most of a day on the phone. Nobody told me my credit would drop.

I am at work during the day, so please call after 6 if you need to. Please send any reply to my email address.

I am asking for an apology and a payment for the time this has cost me.

Sincerely,
Zora Fixtureson

=== Document 2 of 5: Email, November 17, 2026, Complaints mailbox ===
From: Zora Fixtureson <zfixtureson@example.com>
To: complaints@sampleton.example.com
Date: 11/17/2026
Subject: Re: my complaint

I am writing again because nothing has changed. My daughter is helping me write this.

Best,
Zora Fixtureson

=== Document 3 of 5: Email (outbound), 11/23/2026, Customer relations ===
From: Customer Relations <customer.relations@sampleton.example.com>
To: zfixtureson@example.com
Date: November 23, 2026
Subject: Your complaint

Dear Ms. Fixtureson,

Thank you for contacting us on November 8, 2026 about your complaint. We have logged your complaint under reference CMP-2026-173224. A member of our customer relations team, Ines Dummer, is now handling your complaint.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

If anything changes in the meantime, please tell us. Please keep this email, as you may need the reference if you contact us again. If you need us to write to you in a different way, for example in large print, please let us know.

Yours sincerely,
Ines Dummer
Customer Relations
Sampleton Credit Solutions

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 5: Call note, 12/01/2026, Call center system ===
CALL NOTE | inbound | agent: Ines Dummer | caller: Z. Fixtureson | 12/01/2026 16:31
- Customer called in.
- Identity verified.
- Customer asked how long the review will take; explained we will write with an update.
- Explained the complaints process and what happens next.
- Confirmed contact preferences: email.

=== Document 5 of 5: Email, 12/09/2026, Complaints mailbox ===
From: Zora Fixtureson <zfixtureson@example.com>
To: complaints@sampleton.example.com
Date: 12/09/2026
Subject: Re: Your complaint

I am getting back to you because the problem has not gone away. On top of that, there are withdrawals I didn't approve. The answer I got was that there was nothing they could do.

I kept a log of my calls to you.

Kind regards,
Zora Fixtureson

On November 23, 2026, Customer Relations wrote:
> From: Customer Relations <customer.relations@sampleton.example.com>
> To: zfixtureson@example.com
> Date: November 23, 2026
> Subject: Your complaint
>
> Dear Ms. Fixtureson,
>
> Thank you for contacting us on November 8, 2026 about your complaint. We have logged your complaint under reference CMP-2026-173224. A member of our customer relations team, Ines Dummer, is now handling your complaint.
>
> We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.
>
> If anything changes in the meantime, please tell us. Please keep this email, as you may need the reference if you contact us again. If you need us to write to you in a different way, for example in large print, please let us know.
>
> Yours sincerely,
> Ines Dummer
> Customer Relations
> Sampleton Credit Solutions
>
> This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.
```

Gold: `{"code": ["CFPB-DCM-004", "CFPB-DCM-002", "CFPB-DCM-006"]}`

## b-code-r3train-1850 (lob, layout abbrev, noise revaluation, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 27 Apr 2026, submissions inbox ===
From: Avery Placeholt <aplaceholt@keystonerow.example.com>
To: submissions@example.com
Date: 27 Apr 2026
Subject: New business submission - Draftwell Printing Co. - eff 1 Jun 2026

Hi Lena,

Please find attached our new business submission for Draftwell Printing Co., which operates commercial printing and packaging from 13 locations, including a central warehouse.

Lines requested: Property
Proposed effective date: 1 Jun 2026
Requesting a blanket limit of $352,900,000.00 across all locations.
The commercial auto stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Fire and intrusion alarms are monitored by a UL-listed central station.
- Loc 13 was acquired in 2025 and is included in the schedule.
- The insured leases Locs 3, 5 and 7 on triple-net terms and insures the building there.
- Roofs replaced at Loc 6 in the last 3 years.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Avery Placeholt
Keystone Row Risk Partners
(512) 555-0111

=== Document 2 of 5: Schedule of values, 27 Apr 2026, email attachment ===
STATEMENT OF VALUES - Draftwell Printing Co.
Values in USD

Loc | Address                                     | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg        | BPP         | BI/EE      | TIV        
----+---------------------------------------------+-------------------------+---------------------+------+------+---------+-------------+-------------+------------+------------
001 | 3496 Dummy Terrace, Mockburg, PA 00083      | Tilt-up Concrete        | Light Manufacturing | 1974 | 1    | Full    | 2,969,000   | 3,109,000   | 577,000    | 6,655,000  
002 | 742 Example Street, Mockburg, PA 00008      | ISO 6 - Fire Resistive  | Light Manufacturing | 2015 | 1    | Full    | 10,261,000  | 11,005,000  | 2,644,000  | 23,910,000 
003 | 3784 Synthetic Road, Mockburg, PA 00052     | ISO 3 - Non-Combustible | Light Manufacturing | 2011 | 1    | Unk     | 13,802,000  | 8,029,000   | 2,265,000  | 24,096,000 
004 | 6948 Sample Lane, Mockburg, PA 00014        | ISO 2 - Joisted Masonry | Light Manufacturing | 1993 | 1    | Partial | 15,761,000  | 21,961,000  | 3,937,000  | 41,659,000 
005 | 1120 Sample Lane, Mockburg, PA 00035        | Masonry Non-Combustible | Light Manufacturing | 1955 | 1    | None    | 5,828,000   | 4,114,000   | 1,401,000  | 11,343,000 
006 | 8886 Sample Lane, Mockburg, PA 00063        | Modified Fire Resistive | Warehouse           | 1952 | 1    | Full    | 5,899,000   | 7,745,000   | 437,000    | 14,081,000 
007 | 5850 Placeholder Avenue, Mockburg, PA 00092 | Masonry Non-Combustible | Light Manufacturing | 1988 |      | Partial | 5,758,000   | 7,742,000   | 977,000    | 14,477,000 
008 | 5580 Demo Drive, Mockburg, PA 00092         | Fire Resistive          | Light Manufacturing |      | 2    | Full    | 25,022,000  | 25,624,000  | 7,158,000  | 57,804,000 
009 | 3752 Stub Close, Mockburg, PA 00033         | Masonry Non-Combustible | Light Manufacturing | 1978 | 2    | Partial | 25,473,000  | 17,017,000  | 9,030,000  | 51,520,000 
010 | 9504 Sample Lane, Mockburg, PA 00013        | ISO 6 - Fire Resistive  | Light Manufacturing | 2019 | 1    | Full    | 23,588,000  | 33,465,000  | 8,669,000  | 65,722,000 
011 | 7691 Dummy Terrace, Mockburg, PA 00079      | ISO 2 - Joisted Masonry | Light Manufacturing | 1959 | 2    | Partial | 8,554,000   | 5,795,000   | 1,982,000  | 16,331,000 
012 | 4816 Sample Lane, Mockburg, PA 00003        | Modified Fire Resistive | Light Manufacturing | 1987 | 1    | Full    | 7,616,000   | 5,271,000   | 1,896,000  | 14,783,000 
013 | 7900 Test Court, Mockburg, PA 00019         | ISO 2 - Joisted Masonry | Light Manufacturing | 2015 | 1    | Unk     | 4,955,000   | 3,955,000   | 1,610,000  | 10,520,000 
    | TOTAL                                       |                         |                     |      |      |         | 155,486,000 | 154,832,000 | 42,583,000 | 352,901,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, 26 Dec 2025, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Draftwell Printing Co.
Policy: CP1479134   Terms: 1 Jun 2021 to 1 Jun 2026
Valued as of: 26 Dec 2025

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 0      | 0.00       | 0.00      | 0.00      
2022-2023 | 2      | 235,985.82 | 841.54    | 236,827.36
2023-2024 | 2      | 75,858.48  | 0.00      | 75,858.48 
2024-2025 | 0      | 0.00       | 0.00      | 0.00      
2025-2026 | 2      | 34,481.00  | 82,390.00 | 116,871.00

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                               | Status | Paid        | Reserve    | Incurred   
---------+-----------+--------------+-------------------------------------------+--------+-------------+------------+------------
PR104010 | 2023-2024 | 17 Aug 2023  | Electrical breakdown - switchgear failure | CLOSED | $62,271.00  | $0.00      | $62,271.00 
PR363535 | 2025-2026 | 13 Jun 2025  | Hail broke skylights and dented RTUs      | OPEN   | $34,319.00  | $66,423.00 | $100,742.00
PR434204 | 2022-2023 | 31 Jan 2023  | Rooftop HVAC condensate line overflow     | REOPEN | $2,634.82   | $841.54    | $3,476.36  
PR438295 | 2022-2023 | 20 May 2023  | Hail damage to roof and HVAC units        | CLOSED | $233,351.00 | $0.00      | $233,351.00
PR456448 | 2023-2024 | 3 Dec 2023   | Water heater tank failure                 | CLOSED | $13,587.48  | $0.00      | $13,587.48 
PR727612 | 2025-2026 | 13 Nov 2025  | Air handler fan motor failure             | OPEN   | $162.00     | $15,967.00 | $16,129.00 

Claims: 6   Total paid: 346,325.30   Total reserve: 83,231.54

=== Document 4 of 5: Prior coverage summary, 27 Apr 2026, broker ===
Line                | Carrier                            | Expiring term from | Limit           | Premium    
--------------------+------------------------------------+--------------------+-----------------+------------
Commercial Auto     | Example Mutual Insurance Co.       | 1 Jun 2025         | $1,000,000 CSL  | $50,500.00 
Commercial Property | Placeholder Casualty Insurance Co. | 1 Jun 2025         | $352,900,000.00 | $652,200.00

=== Document 5 of 5: Commercial Property loss run (updated valuation), 3 Feb 2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Draftwell Printing Co.
Policy: CP1479134   Terms: 1 Jun 2021 to 1 Jun 2026
Valued as of: 3 Feb 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2021-2022 | 0      | 0.00       | 0.00    | 0.00      
2022-2023 | 2      | 235,985.82 | 841.54  | 236,827.36
2023-2024 | 2      | 75,858.48  | 0.00    | 75,858.48 
2024-2025 | 0      | 0.00       | 0.00    | 0.00      
2025-2026 | 2      | 116,871.00 | 0.00    | 116,871.00

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                               | Status | Paid        | Reserve | Incurred   
---------+-----------+--------------+-------------------------------------------+--------+-------------+---------+------------
PR104010 | 2023-2024 | 17 Aug 2023  | Electrical breakdown - switchgear failure | CLOSED | $62,271.00  | $0.00   | $62,271.00 
PR363535 | 2025-2026 | 13 Jun 2025  | Hail broke skylights and dented RTUs      | CLOSED | $100,742.00 | $0.00   | $100,742.00
PR434204 | 2022-2023 | 31 Jan 2023  | Rooftop HVAC condensate line overflow     | REOPEN | $2,634.82   | $841.54 | $3,476.36  
PR438295 | 2022-2023 | 20 May 2023  | Hail damage to roof and HVAC units        | CLOSED | $233,351.00 | $0.00   | $233,351.00
PR456448 | 2023-2024 | 3 Dec 2023   | Water heater tank failure                 | CLOSED | $13,587.48  | $0.00   | $13,587.48 
PR727612 | 2025-2026 | 13 Nov 2025  | Air handler fan motor failure             | CLOSED | $16,129.00  | $0.00   | $16,129.00 

Claims: 6   Total paid: 428,715.30   Total reserve: 841.54
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-2190 (complaint_uk, layout chat, noise correction, name_variant)

```text
=== Document 1 of 5: Chat transcript, 03/06/2026, Exampleford Insurance Ltd web chat ===
Chat started 03/06/2026 09:49
Zora (Exampleford Insurance Ltd): Hello, you are chatting with Zora. How can I help?
Zora (Exampleford Insurance Ltd): Can I just take your name and the postcode on the account?
Customer (Rhea Trialby): Yes, Rhea Trialby, ZZ99 2NA
Zora (Exampleford Insurance Ltd): Thank you, I've found your details. What's happened?
Customer (Rhea Trialby): Hi, it's about my home insurance with Exampleford Insurance Ltd.
Customer (Rhea Trialby): My policy number ends 3780.
Zora (Exampleford Insurance Ltd): Bear with me a moment.
Customer (Rhea Trialby): I rang your helpline on 23/05/2026. They said it would be fixed in three to five working days.
Customer (Rhea Trialby): Nobody answers my emails about the policy.
Zora (Exampleford Insurance Ltd): Can you tell me a bit more?
Customer (Rhea Trialby): A different person then told me it was being looked into.
Zora (Exampleford Insurance Ltd): OK, I've noted that.
Customer (Rhea Trialby): Because of this I had to use a day of my leave to sort it out.
Customer (Rhea Trialby): They've applied an exclusion I was never told about.
Customer (Rhea Trialby): The broker filled in the form wrongly for me.
Customer (Rhea Trialby): Of everything here, this is the main reason I am unhappy.
Customer (Rhea Trialby): I want a proper explanation of why this happened.
Zora (Exampleford Insurance Ltd): I've logged all of that and sent it to our complaints team. You'll hear from them soon.

=== Document 2 of 5: Call note, 8 Jun 2026, Contact centre system ===
CALL NOTE | inbound | agent: Arlo Dummer | caller: Ms Trialby | 07/06/2026 14:22
- Customer called in.
- Identity verified.
- Complaint logged under reference CR/8534031.
- Call duration 28 minutes.
- Confirmed contact preferences: email.
- Customer asked how long the review will take; explained we will write with an update.
- Confirmed the policy number and cover dates with the customer.

=== Document 3 of 5: Email, 10/06/2026, Complaints mailbox ===
From: Rhea Trialby <rtrialby@example.com>
To: complaints@exampleford.example.com
Date: 10 Jun 2026
Subject: Follow-up

I am writing again about my complaint of 3 Jun 2026. Sorry, I gave the wrong number before: my policy number actually ends in 3708, not 3780.

Best,
Rhea Trialby
07700 900167

=== Document 4 of 5: Call note, 19 Jun 2026, Contact centre system ===
CALL NOTE | outbound | agent: Arlo Dummer | caller: Ms Trialby | 19 Jun 2026 11:43
- Called the customer back as promised.
- Identity verified.
- Advised that the customer relations team is reviewing the complaint.
- Explained the complaints process and what happens next.
- Advised customer we will write within the usual timescale.

=== Document 5 of 5: Activity extract (internal), 22/06/2026, Policy administration system ===
PREMIUM COLLECTION HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 08/07/2025 to 03/06/2026    Currency: GBP
Printed: 22/06/2026 by complaints investigation

Date        Description                                              Amount   Status
16/07/2025  Monthly premium collected - direct debit                  37.31     Paid
18/08/2025  Monthly premium collected - direct debit                  37.31     Paid
16/09/2025  Monthly premium collected - direct debit                  37.31     Paid
16/10/2025  Monthly premium collected - direct debit                  37.31     Paid
17/11/2025  Monthly premium collected - direct debit                  37.31     Paid
16/12/2025  Monthly premium collected - direct debit                  37.31     Paid
16/01/2026  Monthly premium collected - direct debit                  37.31     Paid
16/02/2026  Monthly premium collected - direct debit                  37.31     Paid
16/03/2026  Monthly premium collected - direct debit                  37.31     Paid
16/04/2026  Monthly premium collected - direct debit                  37.31     Paid
18/05/2026  Monthly premium collected - direct debit                  37.31     Paid

Posted items only; pending and declined items are not shown. Collections by direct debit.
```

Gold: `{"code": ["FCA-BC-02", "FCA-BC-03", "FCA-BC-01"]}`

## b-code-r3train-0030 (complaint_uk, layout email, noise name_variant, ocr, tone)

```text
=== Document 1 of 4: Email, 10/02/2026, Complaints mailbox ===
From: Otto Stubbington <otto.stubbington@example.net>
To: complaints@sampleton.example.com
Date: 10/02/2026
Subject: Complaint

This is about my gadget insurance with Sampleton General Insurance plc. My policy number ends 5820. I rang your helpline on 07/02/2026. They said someone would call me back the same day. I can't make a claim through the app.

I would rather deal with this by email if possible. Honestly, I expected better from you. Please fix this and tell me when it is done.

Kind regards,
Otto Stubbington
07700 900342

=== Document 2 of 4: Letter (scanned), 19/02/2026, Post room ===
Otto Stubbington
27 Spccimen Place
Sampleham ZZ99 1'NZ

18/02/2026

Complaints Department
Sampleton General Insurance plc

To whom it may concern,

I have had no proper answer since 10 Feb 2026, so I am writing again. I would appreciate a proper answer this time rather than a stand'ard letter.

Regards,
Otto Stubbington

=== Document 3 of 4: Call note, 23 Feb 2026, Contact centre system ===
CALL NOTE | inbound | agent: Zora Quillfeather | caller: O. Stubbington | 23 Feb 2026 17:43
- Customer called in.
- Identity verified.
- Call duration 26 minutes.
- Advised customer we will write within the usual timescale.

=== Document 4 of 4: Activity extract (internal), 23/02/2026, Policy administration system ===
PREMIUM COLLECTION HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 17/03/2025 to 10/02/2026    Currency: GBP
Printed: 23/02/2026 by complaints investigation

Date        Description                                              Amount   Status
14/04/2025  Monthly premium collected - direct debit                   7.78     Paid
12/05/2025  Monthly premium collected - direct debit                   7.78     Paid
12/06/2025  Monthly premium collected - direct debit                   7.78     Paid
14/07/2025  Monthly premium collected - direct debit                   7.78     Paid
12/08/2025  Monthly premium collected - direct debit                   7.78     Paid
12/09/2025  Monthly premium collected - direct debit                   7.78     Paid
13/10/2025  Monthly premium collected - direct debit                   7.78     Paid
12/11/2025  Monthly premium collected - direct debit                   7.78     Paid
12/12/2025  Monthly premium collected - direct debit                   7.78     Paid
12/01/2026  Monthly premium collected - direct debit                   7.78     Paid

Posted items only; pending and declined items are not shown. Collections by direct debit.
```

Gold: `{"code": ["FCA-GAD-01"]}`

## b-code-r3train-0098 (complaint_us, layout email, noise correction, quoted_thread)

```text
=== Document 1 of 4: Email, April 5, 2026, Complaints mailbox ===
From: Jun Placeholt <jplaceholt@example.org>
To: complaints@exampleford.example.com
Date: April 5, 2026
Subject: Complaint

I am writing about a money transfer app account I made with Exampleford Money Transfer. The payment went from my account ending 0371. I called your customer service line on 04/02/2026. They said I would need to put my complaint in writing.

My boost offer wasn't applied. I ended up having to ask a relative to help me with the paperwork. My transfer is stuck in pending. The next time I called, I was told it was a system error that would be fixed.

Please call me after work if you need to speak to me. You should be able to see all of this on your system.

Thanks,
Jun Placeholt

=== Document 2 of 4: Holding reply letter (copy), April 15, 2026, Correspondence system ===
Exampleford Money Transfer
Customer Relations

04/14/2026

Dear Jun Placeholt,

Thank you for contacting us on 04/05/2026 about your complaint. We have logged your complaint under reference CMP-2026-761028.

If anything changes in the meantime, please tell us. We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

We are sorry to hear about the problems you have described. If you need us to write to you in a different way, for example in large print, please let us know.

A member of our customer relations team, Gus Fixtureson, is now handling your complaint. Please keep this letter, as you may need the reference if you contact us again.

Yours sincerely,
Gus Fixtureson
Customer Relations
Exampleford Money Transfer

=== Document 3 of 4: Email, April 15, 2026, Complaints mailbox ===
From: Jun Placeholt <jplaceholt@example.org>
To: complaints@exampleford.example.com
Date: April 15, 2026
Subject: Re: Your complaint

I still have not had this put right, so I am writing again. Sorry, I gave the wrong number before: my account number actually ends in 0317, not 0371. My partner is helping me write this.

Regards,
Jun Placeholt
(770) 555-0139

On April 5, 2026, Jun Placeholt wrote:
> From: Jun Placeholt <jplaceholt@example.org>
> To: complaints@exampleford.example.com
> Date: April 5, 2026
> Subject: Complaint
>
> I am writing about a money transfer app account I made with Exampleford Money Transfer. The payment went from my account ending 0371. I called your customer service line on 04/02/2026. They said I would need to put my complaint in writing.
>
> My boost offer wasn't applied. I ended up having to ask a relative to help me with the paperwork. My transfer is stuck in pending. The next time I called, I was told it was a system error that would be fixed.
>
> Please call me after work if you need to speak to me. You should be able to see all of this on your system.
>
> Thanks,
> Jun Placeholt

=== Document 4 of 4: Activity extract (internal), 04/16/2026, Payments platform ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 02/04/2026 to 04/05/2026    Currency: USD
Printed: 04/16/2026 by complaints investigation

Date        Description                                              Amount     Balance
02/04/2026  ACH Rent - Oakridge Apartments                        -1,352.34    2,376.78
02/09/2026  Salary - Westbrook Logistics payroll                   3,451.34    5,828.12
02/17/2026  ACH Bluewater Utilities                                 -116.39    5,711.73
02/19/2026  Card purchase Brookside Pet Food Stubbsville GA          -53.54    5,658.19
02/23/2026  Salary - Westbrook Logistics payroll                   3,451.34    9,109.53
02/25/2026  Card purchase Maple Street Diner Stubbsville GA          -21.61    9,087.92
02/26/2026  Card purchase Summit Hardware Stubbsville GA             -72.58    9,015.34
03/03/2026  Card purchase Corner Pharmacy Stubbsville GA              -9.53    9,005.81
03/04/2026  Card purchase Brookside Pet Food Stubbsville GA          -52.77    8,953.04
03/04/2026  ACH Rent - Oakridge Apartments                        -1,352.34    7,600.70
03/07/2026  Card purchase Elm Avenue Bakery Stubbsville GA           -23.30    7,577.40
03/09/2026  Salary - Westbrook Logistics payroll                   3,451.34   11,028.74
03/10/2026  Card purchase Lakeview Grocery Stubbsville GA           -127.43   10,901.31
03/11/2026  Card purchase Summit Hardware Stubbsville GA             -31.29   10,870.02
03/11/2026  Card purchase Harbor Fresh Market Stubbsville GA         -18.65   10,851.37
03/16/2026  ACH Bluewater Utilities                                 -116.39   10,734.98
03/23/2026  Salary - Westbrook Logistics payroll                   3,451.34   14,186.32
03/23/2026  Transfer to Kemi Templeby                               -294.40   13,891.92
03/24/2026  Card purchase Summit Hardware Stubbsville GA             -91.71   13,800.21
03/25/2026  Card purchase Brookside Pet Food Stubbsville GA          -44.00   13,756.21
03/30/2026  Card purchase Corner Pharmacy Stubbsville GA             -45.36   13,710.85
04/05/2026  Card purchase Elm Avenue Bakery Stubbsville GA           -18.14   13,692.71

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["CFPB-MT-015", "CFPB-MT-001"]}`

## b-code-r3train-2284 (complaint_uk, layout email, noise changed_request, quoted_thread)

```text
=== Document 1 of 4: Email, 10 Mar 2026, Complaints mailbox ===
From: Ines Pseudon <ines.pseudon@example.net>
To: complaints@demoshire.example.com
Date: 10 Mar 2026
Subject: Complaint

This is about my debit card with Demoshire Building Society. (card ending 1366) I saw that something was wrong on 1 Feb 2026, when I checked my statement.

I asked for a chargeback and heard nothing. Your adviser said it was being looked into. A recurring payment came out after I cancelled. I use this card for most of my day-to-day spending.

I want a full refund.

Kind regards,
Ines Pseudon
07700 900288

=== Document 2 of 4: Holding reply letter (copy), 21 Mar 2026, Correspondence system ===
Demoshire Building Society
Customer Relations

19/03/2026

Dear Ines Pseudon,

Thank you for contacting us on 10/03/2026 about your card. We have logged your complaint under reference CR/4033051. We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold. Please keep this letter, as you may need the reference if you contact us again.

We have enclosed a leaflet that explains how we handle complaints.

Yours sincerely,
Rhea Nullberg
Customer Relations
Demoshire Building Society

=== Document 3 of 4: Email, 23/03/2026, Complaints mailbox ===
From: Ines Pseudon <ines.pseudon@example.net>
To: complaints@demoshire.example.com
Date: 23/03/2026
Subject: Re: my complaint

I have had no proper answer since 10/03/2026, so I am writing again. I was stuck abroad with a suspended card.

That is the main reason I am complaining. Because of this I had to spend my lunch breaks for a week on hold. The amount taken was more than I agreed.

I will be out of town for a few days next week, but email still reaches me. I have a note of every call, with dates. Having thought about it, I have changed what I am asking for: rather than asking for a full refund, I now want an apology and compensation for my time.

Kind regards,
Ines Pseudon

On 10/03/2026, Ines Pseudon wrote:
> From: Ines Pseudon <ines.pseudon@example.net>
> To: complaints@demoshire.example.com
> Date: 10 Mar 2026
> Subject: Complaint
>
> This is about my debit card with Demoshire Building Society. (card ending 1366) I saw that something was wrong on 1 Feb 2026, when I checked my statement.
>
> I asked for a chargeback and heard nothing. Your adviser said it was being looked into. A recurring payment came out after I cancelled. I use this card for most of my day-to-day spending.
>
> I want a full refund.
>
> Kind regards,
> Ines Pseudon
> 07700 900288

=== Document 4 of 4: Activity extract (internal), 23/03/2026, Card account system ===
CARD ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 19/01/2026 to 23/03/2026    Currency: GBP
Printed: 23/03/2026 by complaints investigation

Date        Description                                              Amount     Balance
23/01/2026  Card purchase Maple Street Cafe EXAMPLEFORD                8.66    1,620.90
24/01/2026  Card purchase Lakeview Grocers EXAMPLEFORD               121.11    1,742.01
26/01/2026  Card purchase Maple Street Cafe EXAMPLEFORD               18.62    1,760.63
27/01/2026  Card purchase Maple Street Cafe EXAMPLEFORD               21.64    1,782.27
31/01/2026  Card purchase Maple Street Cafe EXAMPLEFORD               14.21    1,796.48
06/02/2026  Card purchase Elm Road Bakery EXAMPLEFORD                  9.83    1,806.31
07/02/2026  Card purchase Elm Road Bakery EXAMPLEFORD                  3.10    1,809.41
08/02/2026  Payment received - thank you                            -584.33    1,225.08
14/02/2026  Card purchase Elm Road Bakery EXAMPLEFORD                 10.28    1,235.36
21/02/2026  Card purchase Harbour Fresh Market EXAMPLEFORD            68.76    1,304.12
25/02/2026  Card purchase Lakeview Grocers EXAMPLEFORD                98.35    1,402.47
06/03/2026  Card purchase Lakeview Grocers EXAMPLEFORD                43.65    1,446.12
07/03/2026  Card purchase Summit DIY EXAMPLEFORD                      23.37    1,469.49
08/03/2026  Payment received - thank you                            -600.01      869.48
13/03/2026  Card purchase Lakeview Grocers EXAMPLEFORD                61.03      930.51
14/03/2026  Card purchase Brookside Pet Supplies EXAMPLEFORD          41.41      971.92
19/03/2026  Card purchase Elm Road Bakery EXAMPLEFORD                  6.93      978.85
20/03/2026  Card purchase Lakeview Grocers EXAMPLEFORD               126.51    1,105.36

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"code": ["FCA-DCC-04", "FCA-DCC-01", "FCA-DCC-06", "FCA-DCC-02"]}`

## b-code-r3train-0221 (lob, layout classic, noise broken_alignment, subtotal_rows, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, March 23, 2026, submissions inbox ===
From: Tova Quillfeather <tquillfeather@bluefield.example.com>
To: submissions@example.com
Date: March 23, 2026
Subject: New business submission - Exampleton Properties Corp. - eff June 1, 2026

Hi Arlo,

Please find attached our new business submission for Exampleton Properties Corp., which operates a portfolio of light industrial, retail and office buildings from 11 locations.

Lines requested: Commercial Property
Proposed effective date: June 1, 2026
Requesting a loss limit of $23,600,000.00 per occurrence, all perils combined; flood and earthquake subject to an annual aggregate of the same amount.
The general liability stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- The oldest building (Loc 4) had its roof, wiring and plumbing updated in 2023.
- All 11 locations have central station fire alarms; burglar alarms at the operating sites.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
The commercial property loss run is valued as of October 31, 2025; we have asked the carrier for an update.

Thanks,
Tova Quillfeather
Bluefield Brokerage Group
(312) 555-0189

=== Document 2 of 5: Schedule of values, March 23, 2026, email attachment ===
STATEMENT OF VALUES - Exampleton Properties Corp.
Values in USD

Loc # | Street Address                               | Construction            | Occupancy                 | Year Built | Stories | Sprinklered | Building    | Contents  | Business Income | Total TIV  
------+----------------------------------------------+-------------------------+---------------------------+------------+---------+-------------+-------------+-----------+-----------------+------------
5 | 829 Mock Boulevard, Synthfield, IL 00056 | Joisted Masonry | Light Manufacturing | 1956 | 1 | Partial | $8,267,000 | 327,000 | 2,890,000 | $11,484,000
9 | 1370 Fixture Way, Synthfield, IL 00066 | ISO 2 - Joisted Masonry | Office | 1993 | 3 | None | $4,940,000 | 75,000 | $1,770,000 | 6,785,000
      | Subtotal IL (2 locations)                    |                         |                           |            |         |             | 13,207,000  | 402,000   | $4,660,000      | $18,269,000
1     | 35 Placeholder Avenue, Sampleton, OH 00014   | Frame                   | Retail Store              | 1975       | 1       | None        | 1,284,000   | $14,000   | 348,000         | 1,646,000  
2 | 2395 Stub Close, Sampleton, OH 00054 | Masonry | Office | 1974 | 3 | Partial | $6,884,000 | $310,000 | $1,599,000 | 8,793,000
7 | 3565 Placeholder Avenue, Sampleton, OH 00007 | Non-Combustible | Office | 1969 | 1 | None | $1,763,000 | $55,000 | $697,000 | 2,515,000
10    | 5221 Fixture Way, Sampleton, OH 00045        | Metal Building          | Warehouse                 | 1979       | 1       | Unk         | $3,524,000  | 1,000     | $1,120,000      | $4,645,000 
      | Subtotal OH (4 locations)                    |                         |                           |            |         |             | 13,455,000  | $380,000  | $3,764,000      | $17,599,000
3     | 4122 Placeholder Avenue, Mockburg, PA 00076  | ISO 2 - Joisted Masonry | Retail Store              | 1958       | 1       | Partial     | $2,338,000  | $6,000    | 769,000         | $3,113,000 
6     | 3174 Dummy Terrace, Mockburg, PA 00044       | ISO 6 - Fire Resistive  | Warehouse                 |            | 1       | Partial     | $16,266,000 | $570,000  | 3,940,000       | 20,776,000 
11    | 7793 Test Court, Mockburg, PA 00014          | Metal Building          | Light Manufacturing       | 2018       | 1       | Unk         | 4,376,000   | $7,000    | $774,000        | 5,157,000  
 | Subtotal PA (3 locations) |  |  |  |  |  | $22,980,000 | 583,000 | 5,483,000 | $29,046,000
4 | 1593 Trial Parkway, Exampleport, WA 00005 | Joisted Masonry | Warehouse | 1933 | 1 | Full | 6,872,000 | $227,000 | $1,258,000 | 8,357,000
8 | 2136 Fixture Way, Exampleport, WA 00050 | ISO 6 - Fire Resistive | Mixed Use - Retail/Office | 2021 | 4 | Full | $16,101,000 | $106,000 | $2,580,000 | 18,787,000
      | Subtotal WA (2 locations)                    |                         |                           |            |         |             | 22,973,000  | $333,000  | $3,838,000      | $27,144,000
      | TOTAL                                        |                         |                           |            |         |             | 72,615,000  | 1,698,000 | $17,745,000     | $92,058,000

=== Document 3 of 5: Commercial Property loss run, February 5, 2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Exampleton Properties Corp.
Policy: CP3014826   Terms: June 1, 2022 to June 1, 2026
Valued as of: February 5, 2026

No claims reported for the policy terms shown.

=== Document 4 of 5: Commercial Property loss run, October 31, 2025, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Exampleton Properties Corp.
Policy: CPP5296721   Terms: June 1, 2021 to June 1, 2022
Valued as of: October 31, 2025

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2021-2022 | 4      | 81,748.09 | 0.00    | 81,748.09

CLAIM DETAIL
Claim No  | Term      | Date of Loss      | Description                      | Status | Paid      | Reserve | Incurred 
----------+-----------+-------------------+----------------------------------+--------+-----------+---------+----------
PR-167376 | 2021-2022 | April 22, 2022    | Boiler tube failure              | Closed | 30,860.48 | 0.00    | 30,860.48
PR-183771 | 2021-2022 | January 24, 2022  | Car jumped curb into storefront  | Closed | 31,016.00 | 0.00    | 31,016.00
PR-339268 | 2021-2022 | November 20, 2021 | Roof leak over warehouse racking | Closed | 14,890.97 | 0.00    | 14,890.97
PR-617431 | 2021-2022 | August 27, 2021   | Floor drain backup               | Closed | 4,980.64  | 0.00    | 4,980.64 

Claims: 4   Total paid: 81,748.09   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, March 23, 2026, broker ===
Line                | Carrier                      | Expiring term from | Limit                   | Premium    
--------------------+------------------------------+--------------------+-------------------------+------------
Commercial Property | Example Mutual Insurance Co. | June 1, 2025       | $92,100,000.00          | $161,400.00
General Liability   | Sample Indemnity Company     | June 1, 2025       | $1,000,000 / $2,000,000 | $15,200.00
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-1595 (peril, layout classic, noise duplicate_attachment, subtotal_rows, thousands)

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
- All 19 locations have central station fire alarms; burglar alarms at the operating sites.

Attachments: Schedule of values; Commercial Property loss run.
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
Term      | Claims | Paid      | Reserve  | Incurred 
----------+--------+-----------+----------+----------
2021-2022 | 0      | 0.00      | 0.00     | 0.00     
2022-2023 | 0      | 0.00      | 0.00     | 0.00     
2023-2024 | 1      | 10,908.00 | 3,812.00 | 14,720.00
2024-2025 | 0      | 0.00      | 0.00     | 0.00     
2025-2026 | 1      | 4,078.00  | 0.00     | 4,078.00 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                          | Status | Paid   | Reserve | Incurred
---------+-----------+--------------+--------------------------------------+--------+--------+---------+---------
PR214659 | 2023-2024 | 2024-05-02   | Fire - electrical panel              | REOPEN | 10,908 | 3,812   | 14,720  
PR339475 | 2025-2026 | 2025-12-25   | Copper line split in mechanical room | CLOSED | 4,078  | 0       | 4,078   

Claims: 2   Total paid: 14,986.00   Total reserve: 3,812.00

=== Document 4 of 4: Commercial Property loss run, 2026-06-13, email attachment (duplicate) ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Dummer Restaurants Inc.
Policy: CPP5026331   Terms: 2021-09-01 to 2026-09-01
Valued as of: 2026-06-13

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve  | Incurred 
----------+--------+-----------+----------+----------
2021-2022 | 0      | 0.00      | 0.00     | 0.00     
2022-2023 | 0      | 0.00      | 0.00     | 0.00     
2023-2024 | 1      | 10,908.00 | 3,812.00 | 14,720.00
2024-2025 | 0      | 0.00      | 0.00     | 0.00     
2025-2026 | 1      | 4,078.00  | 0.00     | 4,078.00 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                          | Status | Paid   | Reserve | Incurred
---------+-----------+--------------+--------------------------------------+--------+--------+---------+---------
PR214659 | 2023-2024 | 2024-05-02   | Fire - electrical panel              | REOPEN | 10,908 | 3,812   | 14,720  
PR339475 | 2025-2026 | 2025-12-25   | Copper line split in mechanical room | CLOSED | 4,078  | 0       | 4,078   

Claims: 2   Total paid: 14,986.00   Total reserve: 3,812.00
```

Gold: `{"code": ["PRL-FIR-02", "PRL-WTR-01"]}`
