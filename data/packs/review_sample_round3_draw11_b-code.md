# Review sample, round 3 (generator 1.7.4)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 11. Verdicts are in data/REVIEW.md.

## b-code-r3train-1761 (complaint_uk, layout email, noise tone)

```text
=== Document 1 of 3: Email, 3 Oct 2026, Complaints mailbox ===
From: Bram Quillfeather <bram60@example.org>
To: complaints@demoshire.example.com
Date: 03/10/2026
Subject: Complaint about my account

My policy number ends 0043. I phoned you on 11/09/2026 and was told I would need to put my complaint in writing. The cover doesn't include accidental damage after all.

Please send any reply to my email address. I have better things to do than argue about this. I am asking for an apology and a payment for the time this has cost me.

Kind regards,
Bram Quillfeather

=== Document 2 of 3: Case note (internal), 12 Oct 2026, Case management system ===
Case note added 12/10/2026 by Vik Sandboxer (complaints handler).
Internal note, not customer facing.
Complaint reference CR/5622724.
Requested the policy file and the sales call recording.
Next update to the customer due in five working days.
Allocated to the investigations queue.

=== Document 3 of 3: Activity extract (internal), 13/10/2026, Policy administration system ===
PREMIUM COLLECTION HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 07/11/2025 to 03/10/2026    Currency: GBP
Printed: 13/10/2026 by complaints investigation

Date        Description                                              Amount   Status
19/11/2025  Monthly premium collected - direct debit                  37.08     Paid
19/12/2025  Monthly premium collected - direct debit                  37.08     Paid
19/01/2026  Monthly premium collected - direct debit                  37.08     Paid
19/02/2026  Monthly premium collected - direct debit                  37.08     Paid
19/03/2026  Monthly premium collected - direct debit                  37.08     Paid
20/04/2026  Monthly premium collected - direct debit                  37.08     Paid
19/05/2026  Monthly premium collected - direct debit                  37.08     Paid
19/06/2026  Monthly premium collected - direct debit                  37.08     Paid
20/07/2026  Monthly premium collected - direct debit                  37.08     Paid
19/08/2026  Monthly premium collected - direct debit                  37.08     Paid
21/09/2026  Monthly premium collected - direct debit                  37.08     Paid

Posted items only; pending and declined items are not shown. Collections by direct debit.
```

Gold: `{"code": ["FCA-GAD-01"]}`

## b-code-r3train-1038 (complaint_uk, layout social_media, noise correction)

```text
=== Document 1 of 3: Social media message, 17/10/2026, Social media team ===
Direct message to @ExamplefordHelp from @vikmoc91, sent 17/10/2026
This is about my pet policy with Exampleford Insurance Ltd. My policy number ends 3474. I first noticed the problem on 3 Oct 2026 when I checked my policy documents. I phoned you on 14/10/2026 and was told I would need to put my complaint in writing. They added a fee for paying monthly. I expect the money to be paid back to me.
- Vik Mockford

=== Document 2 of 3: Letter (scanned), 28 Oct 2026, Post room ===
Vik Mockford
151 Synthetic Road
Testbury ZZ99 3ZU

22 Oct 2026

Complaints Department
Exampleford Insurance Ltd

To whom it may concern,

I am writing again about my complaint of 17/10/2026. Sorry, I gave the wrong number before: my policy number actually ends in 3447, not 3474.

Kind regards,
Vik Mockford

=== Document 3 of 3: Activity extract (internal), 22/10/2026, Policy administration system ===
PREMIUM COLLECTION HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 21/11/2025 to 17/10/2026    Currency: GBP
Printed: 22/10/2026 by complaints investigation

Date        Description                                              Amount   Status
24/11/2025  Monthly premium collected - direct debit                  57.35     Paid
22/12/2025  Monthly premium collected - direct debit                  57.35     Paid
22/01/2026  Monthly premium collected - direct debit                  57.35     Paid
23/02/2026  Monthly premium collected - direct debit                  57.35     Paid
23/03/2026  Monthly premium collected - direct debit                  57.35     Paid
22/04/2026  Monthly premium collected - direct debit                  57.35     Paid
22/05/2026  Monthly premium collected - direct debit                  57.35     Paid
22/06/2026  Monthly premium collected - direct debit                  57.35     Paid
22/07/2026  Monthly premium collected - direct debit                  57.35     Paid
24/08/2026  Monthly premium collected - direct debit                  57.35     Paid
22/09/2026  Monthly premium collected - direct debit                  57.35     Paid

Posted items only; pending and declined items are not shown. Collections by direct debit.
```

Gold: `{"code": ["FCA-PET-02"]}`

## b-code-r3train-1826 (complaint_us, layout email, noise name_variant, quoted_thread)

```text
=== Document 1 of 4: Email, June 10, 2026, Complaints mailbox ===
From: Femi Testwood <ftestwood@example.com>
To: complaints@exampleford.example.com
Date: 06/10/2026
Subject: Problem with my credit report

I am writing about my credit report. I first noticed the problem on May 20, 2026 when an application for credit was turned down. I called your customer service line on May 26, 2026. They said it would be put right within a week. My report shows an account I never opened.

A different person then told me it was being looked into. Everything I have said can be checked against your own records. Please tell the agencies to fix my record.

Kind regards,
Femi Testwood
(217) 555-0182

=== Document 2 of 4: Email, June 18, 2026, Complaints mailbox ===
From: Femi Testwood <ftestwood@example.com>
To: complaints@exampleford.example.com
Date: June 18, 2026
Subject: Still not resolved

Nothing has been fixed yet, so I am getting in touch again.

Best,
Femi Testwood

On June 10, 2026, Femi Testwood wrote:
> From: Femi Testwood <ftestwood@example.com>
> To: complaints@exampleford.example.com
> Date: 06/10/2026
> Subject: Problem with my credit report
>
> I am writing about my credit report. I first noticed the problem on May 20, 2026 when an application for credit was turned down. I called your customer service line on May 26, 2026. They said it would be put right within a week. My report shows an account I never opened.
>
> A different person then told me it was being looked into. Everything I have said can be checked against your own records. Please tell the agencies to fix my record.
>
> Kind regards,
> Femi Testwood
> (217) 555-0182

=== Document 3 of 4: Email, June 20, 2026, Complaints mailbox ===
From: Femi Testwood <ftestwood@example.com>
To: complaints@exampleford.example.com
Date: 06/20/2026
Subject: Follow-up

I am writing again because nothing has changed. I can send copies of anything you need.

Kind regards,
Femi Testwood

On June 18, 2026, Femi Testwood wrote:
> From: Femi Testwood <ftestwood@example.com>
> To: complaints@exampleford.example.com
> Date: June 18, 2026
> Subject: Still not resolved
>
> Nothing has been fixed yet, so I am getting in touch again.
>
> Best,
> Femi Testwood
>
> On June 10, 2026, Femi Testwood wrote:
> > From: Femi Testwood <ftestwood@example.com>
> > To: complaints@exampleford.example.com
> > Date: 06/10/2026
> > Subject: Problem with my credit report
> >
> > I am writing about my credit report. I first noticed the problem on May 20, 2026 when an application for credit was turned down. I called your customer service line on May 26, 2026. They said it would be put right within a week. My report shows an account I never opened.
> >
> > A different person then told me it was being looked into. Everything I have said can be checked against your own records. Please tell the agencies to fix my record.
> >
> > Kind regards,
> > Femi Testwood
> > (217) 555-0182

=== Document 4 of 4: Call note, June 22, 2026, Call center system ===
CALL NOTE | inbound | agent: Gale Synthby | caller: FEMI TESTWOOD | 06/22/2026 08:47
- Customer called in.
- Identity verified.
- Complaint logged under reference CMP-2026-672464.
- Explained next steps and how the complaint will be handled.
- Advised that the customer relations team is reviewing the complaint.
- Confirmed contact preferences: email.
```

Gold: `{"code": ["CFPB-CR-001"]}`

## b-code-r3train-0308 (complaint_us, layout letter, noise name_variant, ocr, tone)

```text
=== Document 1 of 5: Letter (scanned), 06/15/2026, Post room ===
[scanned copy]
Milo Sandboxer
5699 Example S'treet
Placeholder Springs, CO 00088

06/14/2026

Complaints Department
Sampleton Credit Solutions

To whom it may concern,

I am writing about my debt relief program. I called your customer service line on June 10, 2026. They said I would need to put my complaint in writing.

They promised to cut my debt in half. The next time I called, I was told someone wou.ld call me back the. same day. I ended up having t'o spend most of a day on the phone. I want this put right, and quickly.

Please explain your decision to me in writing.

Sincerely,
Milo Sandboxer

=== Document 2 of 5: Case note (internal), 06/22/2026, Case management system ===
Case note added June 22, 2026 by Wren Mockridge (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-849330.
Reviewed the call recordings from the last month.
Checked the case history; awaiting team leader review.

=== Document 3 of 5: Call note, 07/01/2026, Call center system ===
CALL NOTE | inbound | agent: Wren Mockridge | caller: M. Sandboxer | July 1, 2026 13:30
- Customer called in.
- Identity verified.
- Confirmed contact preferences: email.

=== Document 4 of 5: Letter (scanned), 07/06/2026, Post room ===
[scanned copy]
Milo Sandboxer
5699 Example Street
Placehol.der Springs, CO 00088

07/04/2026

Complaints Depa.rtment
Sampleton Credit Solutions

Dear Sir or Madam,

I have had no proper answer since June 14, 2026, so I am writing again. I am traveling next week but I will be checking my email.

If this is not resolved I wil1 take it further.

Regards,
Milo Sandboxer

=== Document 5 of 5: Debt relief program record (internal), 07/06/2026, Program management system ===
DEBT RELIEF PROGRAM RECORD - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Printed: 07/06/2026 by complaints investigation    Currency: USD
Program: debt settlement    Enrolled: 11/03/2025    Status: Active
Scheduled deposit: 646.19 on day 19 of each month

Enrolled debt                          Enrolled balance  Status       Last creditor contact
Northline Personal Loans                       9,148.80  Not settled  03/19/2026
Copperfield Outfitters card                    3,633.93  Not settled  01/05/2026
Sampleton National Bank credit card            2,018.64  Not settled  none
Harborview Home Store card                     3,931.25  Not settled  03/11/2026
Bluewater Medical Group                        7,408.55  Not settled  03/26/2026
Total enrolled                                26,141.17

Date        Dedicated account activity                       Amount     Balance
11/19/2025  Client deposit - scheduled draft                 646.19      646.19
11/19/2025  Dedicated account maintenance fee                 -9.85      636.34
12/19/2025  Client deposit - scheduled draft                 646.19    1,282.53
12/19/2025  Dedicated account maintenance fee                 -9.85    1,272.68
01/20/2026  Client deposit - scheduled draft                 646.19    1,918.87
01/20/2026  Dedicated account maintenance fee                 -9.85    1,909.02
02/19/2026  Client deposit - scheduled draft                 646.19    2,555.21
02/19/2026  Dedicated account maintenance fee                 -9.85    2,545.36
03/19/2026  Client deposit - scheduled draft                 646.19    3,191.55
03/19/2026  Dedicated account maintenance fee                 -9.85    3,181.70
04/20/2026  Client deposit - scheduled draft                 646.19    3,827.89
04/20/2026  Dedicated account maintenance fee                 -9.85    3,818.04
05/19/2026  Client deposit - scheduled draft                 646.19    4,464.23
05/19/2026  Dedicated account maintenance fee                 -9.85    4,454.38
06/22/2026  Client deposit - scheduled draft                 646.19    5,100.57
06/22/2026  Dedicated account maintenance fee                 -9.85    5,090.72

Creditor calls and client contacts are logged separately and are not shown.
```

Gold: `{"code": ["CFPB-DCM-005"]}`

## b-code-r3val-0077 (lob, layout classic, noise ocr, thousands)

```text
=== Document 1 of 5: Broker covering email, 22 Oct 2025, submissions inbox ===
From: Jun Fakenham-Lowe <jfakenhamlowe@bluefieldspecialty.example.com>
To: submissions@example.com
Date: 22 Oct 2025
Subject: New business submission - Draftwell Plastics Corp. - eff 1 Jan 2026

Hi Dana,

Please find attached our new business submission for Draftwell Plastics Corp., which operates injection-molded plastic components from 10 locations, including the head office.

Lines requested: Commercial Property
Proposed effective date: 1 Jan 2026
Requesting a blanket limit of $256,300,000.00 across all locations.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Hot work permit program and annual infrared electrical scans in place.
- Wind: the 10 locations in Georgia carry a 5% named storm deductible on the expiring program.
- Central station fire and burglar alarms at all locations.
- Regrind and resin stock are kept 10 feet from the molding presses.
- A facilities manager covers all 10 sites; preventive maintenance is logged in a work-order system.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier); Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Jun Fakenham-Lowe
Bluefield Specialty Brokers
(919) 555-0100

=== Document 2 of 5: Schedule of values, 22 Oct 2025, email attachment ===
Schedule of Values: Draftwell Plastics Corp.
Values in USD 000s (thousands)

Loc # | Street Address                                | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building | Contents | Business Income | Total TIV
------+-----------------------------------------------+-------------------------+---------------------+------------+---------+-------------+----------+----------+-----------------+----------
1     | 8009 Dummy Terrace, Stubbsville, GA 00009     | ISO 6 - Fire Resistive  | Light Manufacturing | 1937       | 1       | Y           | 15,757   | 17,739   | 3,308           | 36,804   
2     | 5027 Sample Lane, Stubbsville, GA 00059       | ISO 6 - Fire Resistive  | Light Manufacturing | 1962       | 1       | N           | 8,668    | 11,455   | 1,211           | 21,334   
3     | 4020 Specimen Place, Stubbsville, GA 00007    | Masonry                 | Light Manufacturing | 1978       | 2       | P           | 24,226   | 26,072   | 8,281           | 58,579   
4     | 9258 Specimen Place, Stubbsville, GA 00009    | Masonry                 | Office              | 1952       |         | Y           | 1,911    | 443      | 77              | 2,431    
5     | 7969 Synthetic Road, Stubbsville, GA 00087    | Masonry Non-Combustible | Light Manufacturing | 1951       | 1       | N           | 12,122   | 10,677   | 2,515           | 25,314   
6     | 4974 Example Street, Stubbsville, GA 00032    | ISO 2 - Joisted Masonry | Light Manufacturing | 1989       | 1       | P           | 7,254    | 8,530    | 1,947           | 17,731   
7     | 686 Placeholder Avenue, Stubbsville, GA 00081 | Joisted Masonry         | Light Manufacturing | 1962       | 1       | Y           | 13,896   | 17,189   | 4,604           | 35,689   
8     | 5341 Fixture Way, Stubbsville, GA 00015       | ISO 3 - Non-Combustible | Light Manufacturing | 2012       | 1       | Y           | 11,362   | 14,684   | 3,782           | 29,828   
9     | 3486 Test Court, Stubbsville, GA 00007        | Joisted Masonry         | Light Manufacturing | 2008       | 1       | Y           | 5,791    | 6,014    | 1,827           | 13,632   
10    | 1585 Trial Parkway, Stubbsville, GA 00080     | Fire Resistive          | Light Manufacturing | 1939       | 1       | Y           | 6,271    | 7,061    | 1,671           | 15,003   
      | TOTAL                                         |                         |                     |            |         |             | 107,258  | 119,864  | 29,223          | 256,345  

Replacement cost values as provided by the insured.

=== Document 3 of 5: Commercial Property loss run, 5 Sep 2025, Sample Indemnity Company ===
[fax copy]
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PR`OPERTY
Named
insured: Draftwell Plastics Corp.
Policy: CPP6721695   Terms: 1 Jan 2024 to 1 Jan 2026
Valued as of: 5 Sep 2025

S`UMMARY BY TERM
Term      | Claim's | Paid       | Reserve    | Incurred  
----------+--------+------------+------------+-----------
2024-2025 | 10     | 795,770.57 | 6,024.18   | 8.01,794.75
2025-2026 | 6      | 24,877.08  | 198,722.80 | 223,599.88

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                | Status   | Paid       | Reserve   | Incurred  
----------+-----------+--------------+--------------------------------------------+----------`+------------+-----------+-----------
PR-190804 | 2024-2025 | 26 Oct 2024  | Cooking fire in break room                 | Closed   | 7,789.00   | 0.00      | 7,789.00  
PR-210850 | 2024-2025 | 27 Apr 2024  | Utility outage - closed two days           | Closed   | 10,438.38  | 0.00      | 10,438.38 
PR-298027 | 2024-2025 | 24 Jul 2024 ` | Utility surge damaged controls and VFDs    | Reopened | 15,792.46  | 6,024.18  | 21,816.64 
PR-379311 | 2025-2026 | 24 May 2025  | Sewer backup in basement                   | Open     | 0.00       | 34,963.00 | 34,963.00 
PR-522909 | 2025-2026 | 18 Jun 2025  | Hail damage to roof and HVAC units         | Open     | 1,001.09   | 3,420.18  | 4,421.27  
PR-562229 | 2025-2026 | 17 Jun 2025  | Sewer line backup into restrooms           | Open     | 12,994.17  | 34,222.61 | 47,216.78 
PR-614492 | 2025-2026 | 20 May 2025  | Water heater tank failure                  | Open     | 8,438.55   | 20,864.46 | 29,303.01 
PR-624920 | 2024-2025 | 28 May 2024  | Hailstorm - skylights broken               | Closed   | 44,366.84  | 0.00      | 44,366.84 
PR-653675 | 2024-2025 | 24 Feb 2024  | Frozen pipes during cold snap              | Closed '  | 74,191.16  | 0.00      | 74,191.16 
PR-702479 | 2024-2025 | 6 Sep 2024   | Water heater tank failure                  | Closed   | 9,032.00   | 0.00      | 9,032.00  
PR-760900 | 2024-2025 | 17 Aug 2024  | Lightning hit RTU, compressor burned out   | Closed   | 221,705.00 | 0.00      | 221,705.00
PR-819682 | 2025-2026 | 25 Jun 2025  | Smoke damage from fire at neighboring unit | Open     | 2,443.27   | 6,993.32  | 9,436.59  
PR-821431 | 2024-2025 | 21 Jan 2024  | Rooftop HVAC condensate line overflow      | Closed   | 9,989.26   | 0.00      | 9,989.26  
PR-845006 | 2024-2025 | 13 Sep 2024  | Electrical fire in office area             | Closed   | 386,484.00 | 0.00      | 386,484.00
PR-859309 | 2024-2025 | 8 Jul 2024   | Utility surge damaged controls and VFDs    | Closed   | 15,982.47  | 0.00      | 15,982.47 
PR-976822 |
2025-2026 | 1 Aug 2025   | Fire sprinkler pipe leak                   | Open     | 0.00       | 98,259.23 | 98,259.23 

Claims: 16   Total paid: 820,647.65   Total reserve: 204,746.98

=== Document 4 of 5: Commercial Property loss run, 5 Sep 2025, Testbridge Specialty Insurance ===
[scanned copy]
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Draftwell Plastics Corp.
Policy: CP1622829   Terms: 1 Jan 2023 to 1 Jan 2024
Valued as of: 5 Sep 2025

SUMMARY BY TERM
Tcrm      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------.------+----------+-----------
2023-2024 | 2      | 193,963.54 | 7,578.97 | 201,542.51

CLAIM DETAIL
Claim No | Term      | Date of Loss` | Description                           | Status   | Paid        | Reserve   | Incurred   
---------+-`----------+--------------+-------------------------------'--------+----------+-------------+-----------+------------
.PR381613 | 2023-2024 | 7 Oct 2023   | Sprinkler line struck by forklift     | Closed   | $167,688.00 | $0.00     | $167,688.00
PR970242 | 2023-2024 | 28 Jul 2023  | Broken fitting on domestic water line | Reopened | $26,275.54  | $7,578.97 | $33,854.51 

Claims: 2   Total paid: 193,963.54   Total reserve: 7,578.97

=== Document 5 of 5: Prior coverage summary, 22 Oct 2025, broker ===
Line                | Carrier                  | Expiring term from | Limit           | Premium    
--------------------+--------------------------+--------------------+-----------------+------------
Commercial Property | Sample Indemnity Company | 1 Jan 2025         | $256,300,000.00 | $602,600.00
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-1770 (complaint_uk, layout email, noise changed_request, name_variant, tone)

```text
=== Document 1 of 5: Email, 6 May 2026, Complaints mailbox ===
From: Wren Mockridge <wmockridge@example.net>
To: complaints@sampleton.example.com
Date: 06/05/2026
Subject: Formal complaint

I am writing about an online bank transfer I made with Sampleton Bank UK. I rang your helpline on 17/04/2026. They said it would be fixed in three to five working days. The payment has been pending for hours.

The next time I called, I was told it was a system error that would be fixed. Everything I have said can be checked against your own records. If you need to call me, the best time is after six in the evening.

Please release the payment straight away.

Best,
Wren Mockridge
07700 900694

=== Document 2 of 5: Email, 09/05/2026, Complaints mailbox ===
From: Wren Mockridge <wmockridge@example.net>
To: complaints@sampleton.example.com
Date: 09/05/2026
Subject: Complaint - still waiting

I am writing again about my complaint of 6 May 2026. My contact details are the same as on your file.

I am fed up with having to explain this again and again. I am changing my request. Instead of asking you to release the payment, I now want an apology and compensation for my time.

Best,
Wren Mockridge
07700 900694

=== Document 3 of 5: Call note, 12 May 2026, Contact centre system ===
CALL NOTE | outbound | agent: Elio Quillfeather | caller: WREN MOCKRIDGE | 11/05/2026 10:09
- Outbound call to customer about the open complaint.
- Identity verified.
- Customer asked for written confirmation of the complaint.
- Confirmed contact preferences: email.
- Advised customer we will write within the usual timescale.

=== Document 4 of 5: Call note, 16/05/2026, Contact centre system ===
CALL NOTE | inbound | agent: Elio Quillfeather | caller: WREN MOCKRIDGE | 15/05/2026 09:06
- Customer called again about the open complaint.
- Identity verified.
- Complaint logged under reference CR/5160618.
- Checked the payment details with the customer.
- Call duration 23 minutes.
- Advised that the customer relations team is reviewing the complaint.
- Customer was upset during the call; offered a call back at a better time.

=== Document 5 of 5: Activity extract (internal), 18/05/2026, Payments platform ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 07/03/2026 to 06/05/2026    Currency: GBP
Printed: 18/05/2026 by complaints investigation

Date        Description                                              Amount     Balance
08/03/2026  Card purchase Elm Road Bakery EXAMPLEFORD                -14.94    3,904.12
10/03/2026  Salary - Westbrook Logistics payroll                   3,069.90    6,974.02
11/03/2026  Card purchase Brookside Pet Supplies EXAMPLEFORD         -29.44    6,944.58
12/03/2026  Card purchase Corner Pharmacy EXAMPLEFORD                -17.50    6,927.08
17/03/2026  DD Bluewater Energy                                      -77.97    6,849.11
20/03/2026  DD Council Tax                                          -124.79    6,724.32
23/03/2026  Card purchase Ridgeway Fuel EXAMPLEFORD                  -44.67    6,679.65
23/03/2026  Card purchase Ridgeway Fuel EXAMPLEFORD                  -47.27    6,632.38
27/03/2026  Card purchase Elm Road Bakery EXAMPLEFORD                 -3.75    6,628.63
27/03/2026  Card purchase Summit DIY EXAMPLEFORD                     -89.85    6,538.78
28/03/2026  Card purchase Maple Street Cafe EXAMPLEFORD              -20.98    6,517.80
02/04/2026  Card purchase Ridgeway Fuel EXAMPLEFORD                  -37.35    6,480.45
07/04/2026  Salary - Westbrook Logistics payroll                   3,069.90    9,550.35
10/04/2026  Card purchase Harbour Fresh Market EXAMPLEFORD           -46.47    9,503.88
13/04/2026  Card purchase Summit DIY EXAMPLEFORD                     -50.99    9,452.89
14/04/2026  Card purchase Lakeview Grocers EXAMPLEFORD               -21.00    9,431.89
16/04/2026  DD Bluewater Energy                                      -77.97    9,353.92
19/04/2026  Transfer to Farah Notreal                               -284.03    9,069.89
20/04/2026  DD Council Tax                                          -124.79    8,945.10
21/04/2026  Card purchase Summit DIY EXAMPLEFORD                     -23.71    8,921.39
22/04/2026  Card purchase Brookside Pet Supplies EXAMPLEFORD         -36.10    8,885.29
23/04/2026  Card purchase Maple Street Cafe EXAMPLEFORD              -18.50    8,866.79
24/04/2026  Card purchase Ridgeway Fuel EXAMPLEFORD                  -48.79    8,818.00
29/04/2026  Card purchase Summit DIY EXAMPLEFORD                     -10.27    8,807.73
04/05/2026  Card purchase Maple Street Cafe EXAMPLEFORD              -11.27    8,796.46
05/05/2026  Salary - Westbrook Logistics payroll                   3,069.90   11,866.36

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["FCA-FPS-02"]}`

## b-code-r3train-1086 (complaint_uk, layout letter, noise none)

```text
=== Document 1 of 3: Letter (scanned), 20 Aug 2026, Post room ===
Jory Samplefield
70 Synthetic Road
Fixturby ZZ99 7WL

19/08/2026

Complaints Department
Sampleton Bank UK

To whom it may concern,

(account ending 1677) They keep chasing me even though I'm in hardship. As a result I had to use a day of my leave to sort it out.

The overdraft fees keep piling up. Please treat this as the main reason for my complaint. My address and phone number have not changed.

I am asking for an apology and a payment for the time this has cost me.

Kind regards,
Jory Samplefield

=== Document 2 of 3: Email (outbound), 28 Aug 2026, Customer relations ===
From: Customer Relations <customer.relations@sampleton.example.com>
To: jory38@example.org
Date: 28 Aug 2026
Subject: Your complaint

Dear Jory Samplefield,

Thank you for contacting us on 19/08/2026 about your account. We have logged your complaint under reference CR/6986847. You can call us on 0808 157 0602 between 8am and 8pm, Monday to Saturday.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. If anything changes in the meantime, please tell us. Please keep this email, as you may need the reference if you contact us again.

We aim to resolve complaints as quickly as we can and will keep you updated on our progress. If you need us to write to you in a different way, for example in large print, please let us know.

Yours sincerely,
Uma Trialby
Customer Relations
Sampleton Bank UK

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 3: Activity extract (internal), 01/09/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 23/06/2026 to 19/08/2026    Currency: GBP
Printed: 01/09/2026 by complaints investigation

Date        Description                                              Amount     Balance
26/06/2026  Salary - Westbrook Logistics payroll                   3,396.69    7,276.83
27/06/2026  Card purchase Elm Road Bakery FIXTURBY                   -11.28    7,265.55
29/06/2026  Card purchase Elm Road Bakery FIXTURBY                   -10.14    7,255.41
02/07/2026  Card purchase Brookside Pet Supplies FIXTURBY            -16.61    7,238.80
03/07/2026  Card purchase Lakeview Grocers FIXTURBY                  -23.53    7,215.27
06/07/2026  Card purchase Harbour Fresh Market FIXTURBY              -19.73    7,195.54
06/07/2026  DD Bluewater Energy                                     -120.58    7,074.96
08/07/2026  Card purchase Ridgeway Fuel FIXTURBY                     -30.55    7,044.41
08/07/2026  Card purchase Corner Pharmacy FIXTURBY                    -5.86    7,038.55
11/07/2026  Unarranged overdraft fee                                 -29.59    7,008.96
13/07/2026  Card purchase Maple Street Cafe FIXTURBY                  -6.93    7,002.03
16/07/2026  SO Rent - Oakridge Lettings                           -1,404.43    5,597.60
19/07/2026  Card purchase Summit DIY FIXTURBY                        -68.14    5,529.46
19/07/2026  Card purchase Elm Road Bakery FIXTURBY                   -11.68    5,517.78
20/07/2026  Card purchase Brookside Pet Supplies FIXTURBY            -22.89    5,494.89
21/07/2026  Card purchase Corner Pharmacy FIXTURBY                    -7.25    5,487.64
24/07/2026  Salary - Westbrook Logistics payroll                   3,396.69    8,884.33
25/07/2026  Card purchase Ridgeway Fuel FIXTURBY                     -36.73    8,847.60
28/07/2026  Card purchase Brookside Pet Supplies FIXTURBY            -25.04    8,822.56
03/08/2026  Card purchase Brookside Pet Supplies FIXTURBY            -38.04    8,784.52
03/08/2026  Card purchase Summit DIY FIXTURBY                        -60.93    8,723.59
03/08/2026  DD Bluewater Energy                                     -120.58    8,603.01
06/08/2026  Card purchase Elm Road Bakery FIXTURBY                    -5.94    8,597.07
06/08/2026  Card purchase Corner Pharmacy FIXTURBY                   -10.47    8,586.60
14/08/2026  Card purchase Maple Street Cafe FIXTURBY                 -11.35    8,575.25
17/08/2026  SO Rent - Oakridge Lettings                           -1,404.43    7,170.82

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["FCA-OD-02", "FCA-OD-03"]}`

## b-code-r3train-1615 (complaint_us, layout web_form, noise quoted_thread)

```text
=== Document 1 of 5: Web form, 03/12/2026, Complaints web form ===
Online complaint form
Submitted: March 12, 2026 16:14
Name: Elio Samplefield
Email: elio.samplefield@example.com
Product: checking account
Describe your complaint: This is about my checking account with Exampleford Bank. My account number ends 6068. A checking account was opened in my name despite my freeze. On the phone they said there was nothing they could do. I never opted in to overdraft coverage. When I called again, someone else said it was a system error that would be fixed. It meant I had to leave work early twice to deal with this. Money disappeared from my checking account. My neighbor is helping me write this. I am happy to send you whatever paperwork helps. I have kept copies of everything, including screenshots. I want an apology and some compensation for my time.

=== Document 2 of 5: Email, March 19, 2026, Complaints mailbox ===
From: Elio Samplefield <elio.samplefield@example.com>
To: complaints@exampleford.example.com
Date: 03/19/2026
Subject: Follow-up

I am writing again about my complaint of March 12, 2026.

Kind regards,
Elio Samplefield
(303) 555-0178

=== Document 3 of 5: Email, March 23, 2026, Complaints mailbox ===
From: Elio Samplefield <elio.samplefield@example.com>
To: complaints@exampleford.example.com
Date: 03/23/2026
Subject: Follow-up

I am writing again about my complaint of 03/12/2026. Please call me after work if you need to speak to me. My address and phone number have not changed.

Thanks,
Elio Samplefield

On March 19, 2026, Elio Samplefield wrote:
> From: Elio Samplefield <elio.samplefield@example.com>
> To: complaints@exampleford.example.com
> Date: 03/19/2026
> Subject: Follow-up
>
> I am writing again about my complaint of March 12, 2026.
>
> Kind regards,
> Elio Samplefield
> (303) 555-0178

=== Document 4 of 5: Case note (internal), 04/01/2026, Case management system ===
Case note added April 1, 2026 by Hana Templeby (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-583137.
Vulnerability check completed; no support needs recorded.
Reviewed the call recordings from the last month.

=== Document 5 of 5: Activity extract (internal), 04/02/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 01/24/2026 to 03/12/2026    Currency: USD
Printed: 04/02/2026 by complaints investigation

Date        Description                                              Amount     Balance
01/25/2026  Card purchase Maple Street Diner Placeholder Springs     -15.70    2,872.68
01/27/2026  Salary - Westbrook Logistics payroll                   2,990.82    5,863.50
02/02/2026  ACH Rent - Oakridge Apartments                        -1,745.65    4,117.85
02/04/2026  Card purchase Ridgeway Fuel Placeholder Springs CO       -38.31    4,079.54
02/05/2026  Card purchase Maple Street Diner Placeholder Springs     -38.29    4,041.25
02/08/2026  Card purchase Lakeview Grocery Placeholder Springs C     -89.93    3,951.32
02/11/2026  Card purchase Maple Street Diner Placeholder Springs     -24.54    3,926.78
02/12/2026  Card purchase Maple Street Diner Placeholder Springs     -19.08    3,907.70
02/12/2026  Card purchase Brookside Pet Food Placeholder Springs     -62.79    3,844.91
02/12/2026  Card purchase Harbor Fresh Market Placeholder Spring    -107.57    3,737.34
02/14/2026  Card purchase Harbor Fresh Market Placeholder Spring     -58.06    3,679.28
02/16/2026  Card purchase Harbor Fresh Market Placeholder Spring     -85.86    3,593.42
02/17/2026  Card purchase Corner Pharmacy Placeholder Springs CO     -14.18    3,579.24
02/17/2026  ACH Bluewater Utilities                                 -129.99    3,449.25
02/23/2026  Card purchase Elm Avenue Bakery Placeholder Springs      -26.86    3,422.39
02/23/2026  Card purchase Maple Street Diner Placeholder Springs     -34.66    3,387.73
02/24/2026  Salary - Westbrook Logistics payroll                   2,990.82    6,378.55
02/25/2026  Card purchase Harbor Fresh Market Placeholder Spring     -91.83    6,286.72
02/25/2026  Card purchase Harbor Fresh Market Placeholder Spring     -57.27    6,229.45
02/26/2026  Card purchase Ridgeway Fuel Placeholder Springs CO       -34.55    6,194.90
03/01/2026  Card purchase Maple Street Diner Placeholder Springs     -47.02    6,147.88
03/04/2026  ACH Rent - Oakridge Apartments                        -1,745.65    4,402.23
03/05/2026  Card purchase Harbor Fresh Market Placeholder Spring    -110.04    4,292.19
03/08/2026  Card purchase Brookside Pet Food Placeholder Springs     -21.48    4,270.71
03/09/2026  Card purchase Brookside Pet Food Placeholder Springs     -50.76    4,219.95

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["CFPB-CSA-009", "CFPB-CSA-004", "CFPB-CSA-001"]}`

## b-code-r3train-2061 (complaint_us, layout email, noise none)

```text
=== Document 1 of 4: Email, May 28, 2026, Complaints mailbox ===
From: Milo Draftwell <milo.draftwell@example.net>
To: complaints@demoridge.example.com
Date: 05/28/2026
Subject: Complaint

This is about my savings account with Demoridge Savings Bank. My account number ends 8044.

I first noticed the problem on May 21, 2026 when an application for credit was turned down. They pulled my report to open an account I didn't request.

Your representative said I would need to put my complaint in writing. My debit card transaction was posted twice. That is the main reason I am complaining.

The next time I called, I was told it was a system error that would be fixed. As a result I had to spend most of a day on the phone.

Please use my cell phone number if you need to call. I want an apology and some compensation for my time.

Kind regards,
Milo Draftwell

=== Document 2 of 4: Case note (internal), June 1, 2026, Case management system ===
Case note added June 1, 2026 by Dee Templeby (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-487960.
Next update to the customer due in five business days.
Vulnerability check completed; no support needs recorded.

=== Document 3 of 4: Holding reply letter (copy), June 10, 2026, Correspondence system ===
Demoridge Savings Bank
Customer Relations

06/08/2026

Dear Milo Draftwell,

Thank you for contacting us on 05/28/2026 about your complaint. We have passed your complaint to our customer relations team under reference CMP-2026-487960. If anything changes in the meantime, please tell us. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. You can call us on (312) 555-0154 between 8am and 8pm, Monday to Saturday.

Yours sincerely,
Dee Templeby
Customer Relations
Demoridge Savings Bank

=== Document 4 of 4: Activity extract (internal), 06/10/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 04/01/2026 to 05/28/2026    Currency: USD
Printed: 06/10/2026 by complaints investigation

Date        Description                                              Amount     Balance
04/03/2026  Transfer to checking account                             -157.41    2,100.87
04/06/2026  Transfer from checking account                            447.29    2,548.16
04/07/2026  Transfer from checking account                            280.35    2,828.51
04/08/2026  Transfer to checking account                             -255.10    2,573.41
04/19/2026  Transfer from checking account                            437.69    3,011.10
04/23/2026  Transfer to checking account                             -188.67    2,822.43
04/24/2026  Transfer to checking account                             -116.81    2,705.62
04/28/2026  Interest paid                                              2.54    2,708.16
04/30/2026  Transfer to checking account                             -266.58    2,441.58
05/02/2026  Transfer from checking account                             83.14    2,524.72
05/10/2026  Transfer to checking account                             -381.55    2,143.17
05/11/2026  Transfer from checking account                            445.23    2,588.40
05/18/2026  Transfer to checking account                              -71.14    2,517.26
05/18/2026  Transfer to checking account                             -245.49    2,271.77
05/27/2026  Transfer to checking account                             -195.03    2,076.74
05/28/2026  Interest paid                                             11.77    2,088.51

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["CFPB-CSA-008", "CFPB-CSA-001"]}`

## b-code-r3train-0973 (complaint_uk, layout email, noise quoted_thread)

```text
=== Document 1 of 4: Email, 12 Jul 2026, Complaints mailbox ===
From: Arlo Templeby <arlo82@example.com>
To: complaints@sampleton.example.com
Date: 12 Jul 2026
Subject: Problem with my overdraft

This is about my overdraft with Sampleton Bank UK. My account number ends 2658.

I first noticed the problem on 6 Jun 2026 when I checked my online banking. They won't freeze the interest while I get back on my feet. This is the main reason for my complaint. The overdraft interest rate is shocking.

I want a full refund.

Kind regards,
Arlo Templeby
07700 900389

=== Document 2 of 4: Email, 14 Jul 2026, Complaints mailbox ===
From: Arlo Templeby <arlo82@example.com>
To: complaints@sampleton.example.com
Date: 14/07/2026
Subject: Still not resolved

I am writing again about my complaint of 12 Jul 2026. My brother is helping me write this.

Best,
Arlo Templeby
07700 900389

=== Document 3 of 4: Email, 17/07/2026, Complaints mailbox ===
From: Arlo Templeby <arlo82@example.com>
To: complaints@sampleton.example.com
Date: 17 Jul 2026
Subject: Still not resolved

I have had no proper answer since 14 Jul 2026, so I am writing again. You have my current contact details on file.

Regards,
Arlo Templeby
07700 900389

On 14/07/2026, Arlo Templeby wrote:
> From: Arlo Templeby <arlo82@example.com>
> To: complaints@sampleton.example.com
> Date: 14/07/2026
> Subject: Still not resolved
>
> I am writing again about my complaint of 12 Jul 2026. My brother is helping me write this.
>
> Best,
> Arlo Templeby
> 07700 900389

=== Document 4 of 4: Activity extract (internal), 20/07/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 24/05/2026 to 12/07/2026    Currency: GBP
Printed: 20/07/2026 by complaints investigation

Date        Description                                              Amount     Balance
25/05/2026  Card purchase Lakeview Grocers TESTBURY                 -117.67    1,918.22
26/05/2026  Card purchase Brookside Pet Supplies TESTBURY            -46.97    1,871.25
27/05/2026  Card purchase Ridgeway Fuel TESTBURY                     -66.46    1,804.79
27/05/2026  Salary - Westbrook Logistics payroll                   3,195.65    5,000.44
28/05/2026  Card purchase Corner Pharmacy TESTBURY                   -22.19    4,978.25
28/05/2026  Card purchase Elm Road Bakery TESTBURY                   -12.87    4,965.38
01/06/2026  SO Rent - Oakridge Lettings                           -1,010.35    3,955.03
01/06/2026  DD Northline Mobile                                      -43.17    3,911.86
02/06/2026  Unarranged overdraft fee                                 -27.38    3,884.48
06/06/2026  Card purchase Lakeview Grocers TESTBURY                  -66.32    3,818.16
20/06/2026  Card purchase Elm Road Bakery TESTBURY                    -3.69    3,814.47
24/06/2026  Card purchase Ridgeway Fuel TESTBURY                     -61.59    3,752.88
24/06/2026  Salary - Westbrook Logistics payroll                   3,195.65    6,948.53
27/06/2026  Card purchase Lakeview Grocers TESTBURY                 -120.30    6,828.23
29/06/2026  SO Rent - Oakridge Lettings                           -1,010.35    5,817.88
29/06/2026  DD Northline Mobile                                      -43.17    5,774.71
30/06/2026  Card purchase Maple Street Cafe TESTBURY                 -22.82    5,751.89
01/07/2026  Card purchase Maple Street Cafe TESTBURY                  -7.53    5,744.36
02/07/2026  Card purchase Elm Road Bakery TESTBURY                   -12.82    5,731.54
12/07/2026  Card purchase Lakeview Grocers TESTBURY                  -42.56    5,688.98

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"code": ["FCA-OD-03", "FCA-OD-02"]}`
