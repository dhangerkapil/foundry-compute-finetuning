# Review sample, round 3 (generator 1.5.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 6. Verdicts are in data/REVIEW.md.

## a-code-r3train-1255 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, superseded_document)

```text
=== Document 1 of 5: Call note, September 15, 2026, Contact centre ===
CALL NOTE | agent: Tomas K. | caller: Gale Draftwell | 15 Sep 2026
- Caller verified via security questions as Gale Draftwell.
- Account opened May 8, 2019.
- Caller states: I was charged twice by Voltmere Tech. I only made one purchase, so the second charge is the wrong one.
- I think the payment went through twice.
- Both charges are for exactly the same amount.
- I already phoned you about this on September 8, 2026 but nothing has happened.
- I emailed Voltmere Tech first, but they never replied.
- This is on my credit card.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 13 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 5: Statement extract, 08/26/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Gale Draftwell
Card number: XXXX-XXXX-XXXX-1690
Statement date: 08/26/2026
Statement period: 07/26/2026 to 08/26/2026
All amounts in USD.

Trans date | Post date  | Description                                  | Amount (USD)
-----------+------------+----------------------------------------------+-------------
07/27/2026 | 07/29/2026 | CORNER BASKET GROCERY NOTREALTON NC          | 12.60       
07/29/2026 | 07/31/2026 | TST* SALTGRASS KITCHEN NOTREALTON NC         | 64.72       
07/31/2026 | 07/31/2026 | VOLTMERE TECH NOTREALTON NC                  | 394.12      
07/31/2026 | 08/03/2026 | VOLTMERE TECH NOTREALTON NC                  | 394.12      
08/02/2026 | 08/04/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC       | 70.53       
08/02/2026 | 08/04/2026 | PRAIRIE GAS AND GO NOTREALTON NC             | 97.78       
08/03/2026 | 08/04/2026 | SQ *TIDEWATER APPAREL #2374 NC               | 104.03      
08/04/2026 | 08/05/2026 | SQ *TIDEWATER APPAREL #2374 NC               | 124.87      
08/05/2026 | 08/06/2026 | COPPERLEAF GRILL NOTREALTON NC               | 114.09      
08/06/2026 | 08/06/2026 | BRIGHTLOOM HOME NOTREALTON NC                | 139.34      
08/05/2026 | 08/07/2026 | CORNER BASKET GROCERY NOTREALTON NC          | 215.21      
08/06/2026 | 08/08/2026 | ROADMARK FUEL #9116 NC                       | 63.23       
08/07/2026 | 08/08/2026 | ROADMARK FUEL #9116 NC                       | 77.86       
08/07/2026 | 08/09/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC       | 91.11       
08/08/2026 | 08/09/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC       | 66.66       
08/08/2026 | 08/10/2026 | LANTERN STREET DINER NOTREALTON NC           | 221.71      
08/08/2026 | 08/10/2026 | SQ *TIDEWATER APPAREL #2374 NC               | 29.91       
08/09/2026 | 08/10/2026 | MARLOW SHOE CO NOTREALTON NC                 | 103.25      
08/10/2026 | 08/11/2026 | LANTERN STREET DINER NOTREALTON NC           | 92.99       
08/11/2026 | 08/11/2026 | ROADMARK FUEL #9116 NC                       | 23.43       
08/11/2026 | 08/12/2026 | COPPERLEAF GRILL NOTREALTON NC               | 147.25      
08/11/2026 | 08/13/2026 | PRAIRIE GAS AND GO NOTREALTON NC             | 53.89       
08/12/2026 | 08/13/2026 | MARLOW SHOE CO NOTREALTON NC                 | 139.48      
08/13/2026 | 08/13/2026 | PAYMENT - THANK YOU                          | 1,149.18 CR 
08/14/2026 | 08/14/2026 | CORNER BASKET GROCERY NOTREALTON NC          | 162.00      
08/14/2026 | 08/15/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC       | 66.15       
08/15/2026 | 08/15/2026 | SQ *CEDAR AND PINE OUTFITTERS NOTREALTON NC  | 302.91      
08/15/2026 | 08/17/2026 | MARLOW SHOE CO NOTREALTON NC                 | 342.96      
08/15/2026 | 08/17/2026 | PRAIRIE GAS AND GO NOTREALTON NC             | 104.02      
08/16/2026 | 08/17/2026 | FIELDSTONE MARKET NOTREALTON NC              | 150.57      
08/16/2026 | 08/17/2026 | SQ *TIDEWATER APPAREL #2374 NC               | 213.85      
08/17/2026 | 08/17/2026 | PRAIRIE GAS AND GO NOTREALTON NC             | 98.85       
08/16/2026 | 08/18/2026 | CORNER BASKET GROCERY NOTREALTON NC          | 41.93       
08/16/2026 | 08/18/2026 | CORNER BASKET GROCERY NOTREALTON NC          | 174.23      
08/16/2026 | 08/18/2026 | KEYSTONE AUTO INSURANCE WWW.KEYSTONE.EXAMPLE | 86.40       
08/16/2026 | 08/18/2026 | ROADMARK FUEL #9116 NC                       | 96.53       
08/16/2026 | 08/18/2026 | SQ *TIDEWATER APPAREL #2374 NC               | 408.79      
08/17/2026 | 08/18/2026 | BRIGHTCELL MOBILE WWW.BRIGHTCELL.EXAMPLE     | 55.00       
08/17/2026 | 08/18/2026 | HARBORVIEW BISTRO NOTREALTON NC              | 115.08      
08/19/2026 | 08/19/2026 | PRAIRIE GAS AND GO NOTREALTON NC             | 100.83      
08/20/2026 | 08/20/2026 | CORNER BASKET GROCERY NOTREALTON NC          | 106.22      
08/20/2026 | 08/22/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC       | 40.74       
08/21/2026 | 08/23/2026 | ROADMARK FUEL #9116 NC                       | 72.88       
08/22/2026 | 08/23/2026 | CORNER BASKET GROCERY NOTREALTON NC          | 188.31

=== Document 3 of 5: Merchant reply, September 17, 2026, Voltmere Tech ===
From: care@voltmere.example
To: gale38@example.net
Date: September 17, 2026
Subject: Your request

Dear Gale Draftwell,

Thank you for contacting Voltmere Tech customer care about your payment of $394.12 on 31 Jul 2026.
We can see the payment was taken twice and have cancelled the second one.
We have agreed to refund 189.00 USD to your card. Please allow 5 to 10 business days for it to appear.
Please do not reply to this address; use the contact form on our website quoting your receipt number.

Receipt number: 9592-453

Kind regards,
Voltmere Tech Customer Care

=== Document 4 of 5: Merchant reply, September 22, 2026, Voltmere Tech ===
From: care@voltmere.example
To: gale38@example.net
Date: September 22, 2026
Subject: Your request

Dear Gale Draftwell,

Thank you for contacting Voltmere Tech customer care about your payment of $394.12 on July 31, 2026.
This email replaces our message of 09/17/2026.
We can see the payment was taken twice and have cancelled the second one.
We have agreed to refund $394.12 to your card. Please allow 5 to 10 business days for it to appear.
Please do not reply to this address; use the contact form on our website quoting your receipt number.

Receipt number: 9592-453

Kind regards,
Voltmere Tech Customer Care

=== Document 5 of 5: Bank acknowledgement letter, 2026-09-17, First Example Bank ===
Dear Gale Draftwell,

We have received your dispute and are looking into it.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-AP-01"], "transaction_codes": ["DSP-AP-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-10-25", "notice_timely": "yes", "acknowledge_by": "2026-10-08", "resolve_by": "2026-12-07"}]}`

## a-code-r3val-0196 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 6: Chat transcript, 2026-03-13, Contact centre ===
Web chat, 03/13/2026, started 14:00
(14:01) Agent (Elena): Hello, you're through to Card Services. What can I do for you?
(14:02) Hana Specimen: hi i need help with charges on my card
(14:03) Agent (Elena): For security I've sent a one-time code to the mobile number we hold. Can you type it in when it arrives?
(14:04) Hana Specimen: Ok, done.
(14:05) Agent (Elena): Thanks, I've verified the account.
(14:05) Agent (Elena): Go ahead and tell me about the transactions.
(14:07) Hana Specimen: The printer from Circuitry Outlet is not what the listing described: it is a US-plug version with no adapter.
(14:08) Hana Specimen: I ordered it online.
(14:09) Hana Specimen: I offered to send it back at my own cost.
(14:11) Agent (Elena): Looking at the account now. Account opened June 18, 2023.
(14:12) Agent (Elena): Your case reference is CS-2026888-748.
(14:14) Agent (Elena): I have raised a dispute for you. You will get an update by email.

=== Document 2 of 6: Call note, March 19, 2026, Contact centre ===
CALL NOTE | agent: Elena V. | caller: Hana Specimen | 2026-03-19
- Caller verified via security questions as Hana Specimen.
- Caller states: I am getting in touch again about the charges I reported.
- I am following up on my earlier contact.
- This is on my credit card.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 20 min. Wrap code: DISPUTE-INTAKE.

=== Document 3 of 6: Branch visit note, March 28, 2026, Branch ===
BRANCH VISIT NOTE, 03/28/2026, banker Elena V.
Customer Hana Specimen visited the branch and asked to dispute card transactions.
Customer says: The laptop from Northfield Electronics is not what the listing described: it is an older model than the one listed.
Customer says: I have photos of what arrived next to the listing.
Customer says: I need to add to my dispute.
Customer says: I emailed Northfield Electronics first, but they never replied.
ID checked. Customer given dispute leaflet.

=== Document 4 of 6: Statement extract, 01/22/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Hana Specimen
Card number: XXXX-XXXX-XXXX-1353
Statement date: 01/22/2026
Statement period: 12/24/2025 to 01/22/2026
All amounts in USD.

Trans date | Post date  | Description                                    | Amount (USD)
-----------+------------+------------------------------------------------+-------------
12/26/2025 | 12/27/2025 | SQ *SALTGRASS KITCHE FIXTURE CITY AZ           | 39.20       
12/27/2025 | 12/28/2025 | TST* LANTERN STREET DINER FIXTURE CIT AZ       | 157.30      
12/27/2025 | 12/29/2025 | SQ *SALTGRASS KITCHE FIXTURE CITY AZ           | 112.13      
12/29/2025 | 12/29/2025 | FIELDSTONE MARKET FIXTURE CIT AZ               | 163.90      
12/29/2025 | 12/30/2025 | SQ *MARLOW SHOE CO FIXTURE CIT AZ              | 434.86      
12/30/2025 | 01/01/2026 | FIELDSTONE MARKET FIXTURE CIT AZ               | 201.93      
12/30/2025 | 01/01/2026 | FIELDSTONE MARKET FIXTURE CIT AZ               | 112.22      
12/30/2025 | 01/01/2026 | TST* LANTERN STREET DINER FIXTURE CIT AZ       | 131.24      
12/30/2025 | 01/02/2026 | SP NORTHFIELD ELECT northfield.example AZ      | 999.95      
12/31/2025 | 01/02/2026 | PAYPAL *CIRCUITRY OUTLET WWW.CIRCUITRY.EXAMPLE | 83.54       
01/01/2026 | 01/02/2026 | CORNER BASKET GROCERY FIXTURE CIT AZ           | 20.50       
01/01/2026 | 01/02/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ       | 137.51      
01/03/2026 | 01/05/2026 | CORNER BASKET GROCERY FIXTURE CIT AZ           | 74.78       
01/04/2026 | 01/05/2026 | PRAIRIE GAS AND FIXTURE CITY AZ                | 107.29      
01/05/2026 | 01/05/2026 | FIELDSTONE MARKET FIXTURE CIT AZ               | 38.74       
01/05/2026 | 01/05/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ       | 13.67       
01/04/2026 | 01/06/2026 | CORNER BASKET GROCERY FIXTURE CIT AZ           | 218.32      
01/04/2026 | 01/06/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ       | 178.14      
01/06/2026 | 01/07/2026 | COPPERLEAF GRILL FIXTURE CIT AZ                | 163.85      
01/07/2026 | 01/07/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ       | 31.53       
01/08/2026 | 01/08/2026 | PAYMENT - THANK YOU                            | 276.04 CR   
01/08/2026 | 01/09/2026 | KEYSTONE AUTO INSURANCE keystone.example AZ    | 112.75      
01/11/2026 | 01/12/2026 | PRAIRIE GAS AND FIXTURE CITY AZ                | 36.19       
01/13/2026 | 01/14/2026 | PRAIRIE GAS AND FIXTURE CITY AZ                | 35.21       
01/15/2026 | 01/16/2026 | SQ *HARBORVIEW BISTRO FIXTURE CITY AZ          | 176.69      
01/16/2026 | 01/16/2026 | CORNER BASKET GROCERY FIXTURE CIT AZ           | 160.48      
01/16/2026 | 01/17/2026 | FIELDSTONE MARKET FIXTURE CIT AZ               | 16.73       
01/16/2026 | 01/17/2026 | FIELDSTONE MARKET FIXTURE CIT AZ               | 62.67       
01/16/2026 | 01/18/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ       | 203.18      
01/17/2026 | 01/19/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ       | 72.14       
01/18/2026 | 01/19/2026 | TIDEWATER APPAR FIXTURE CITY AZ                | 386.43      
01/20/2026 | 01/20/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ       | 73.35       
01/19/2026 | 01/21/2026 | FIELDSTONE MARKET FIXTURE CIT AZ               | 214.17      
01/20/2026 | 01/21/2026 | CORNER BASKET GROCERY FIXTURE CIT AZ           | 81.39       
01/20/2026 | 01/21/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ       | 148.23

=== Document 5 of 6: Merchant reply, 3 Apr 2026, Northfield Electronics ===
From: care@northfield.example
To: hana99@example.com
Date: 3 Apr 2026
Subject: Your request

Dear Hana Specimen,

Thank you for contacting Northfield Electronics customer care about your payment of 999.95 USD on 30 Dec 2025.
We cannot refund the full amount, but as a goodwill gesture we can offer a partial refund.
We have agreed to refund 634.00 USD to your card. Please allow 5 to 10 business days for it to appear.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-475643

Kind regards,
Northfield Electronics Customer Care

=== Document 6 of 6: Bank acknowledgement letter, 2026-03-16, First Example Bank ===
Dear Hana Specimen,

We have received your dispute and are looking into it.
Your case reference is CS-2026888-748.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-GS-03"], "transaction_codes": ["DSP-GS-03", "DSP-GS-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-03-23", "notice_timely": "yes", "acknowledge_by": "2026-04-12", "resolve_by": "2026-06-11"}, {"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-03-23", "notice_timely": "yes", "acknowledge_by": "2026-04-12", "resolve_by": "2026-06-11"}]}`

## a-code-r3train-1550 (mcc, layout three_docs, noise none)

```text
=== Document 1 of 3: Merchant application summary, 09/18/2026, Partner referral file ===
Legal name: Ashgrove-Test Group LLC
Doing business as (DBA): Ashgrove-Test & Exampleton Car Rental
Business address: 8671 Dummy Terrace, Placeholder Springs, CO
Ownership type: LLC
Years in business: 20
Principal: Esme Ashgrove-Test
Phone: (719) 555-0136
Email: info@ashgrovetestexampletoncarrental.example
Description of business: Vehicle rental, plus car rental.
Average ticket: $291.73
Projected annual card volume: $1,018,000
Sales channels: card present 95%, card not present 5%

=== Document 2 of 3: Website excerpt, 08/19/2026, www.ashgrovetestexampletoncarrental.example ===
Founded in 2006, Ashgrove-Test & Exampleton Car Rental is an independent business based in Placeholder Springs, CO.

Services and prices:
- Car rental
- Vehicle rental

Frequently asked questions:
How far ahead should I book? A week is usually enough; call us for anything urgent.
Do you offer gift vouchers? Yes, in any amount.

We accept all major cards and contactless payments.

=== Document 3 of 3: Sample transaction descriptors, 09/18/2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                                 | Amount | Entry       
-----------+--------------------------------------------+--------+-------------
2026-09-07 | ASHGROVE-TEST & EXAMPLETO PLACEHOLDER S CO | 297.02 | TOKEN-WALLET
2026-09-07 | ASHGROVE-TEST & EXAMPLETO PLACEHOLDER S CO | 273.55 | TOKEN-WALLET
2026-09-13 | ASHGROVE-TEST & EXAMPLETO PLACEHOLDER S CO | 237.34 | CTLS
```

Gold: `{"code": ["7512"]}`

## a-code-r3train-1063 (dispute, layout contacts_first/posted_only, noise forwarded, mixed_date_formats, superseded_document)

```text
=== Document 1 of 4: Branch visit note, 25 Jan 2026, Branch ===
BRANCH VISIT NOTE, 25 Jan 2026, banker Tomas K.
Customer Otto Draftwell visited the branch and asked to dispute card transactions.
Customer says: A charge from Brightloom Home Goods for $150.37 on January 9, 2026 is not mine.
Customer says: I have the card with me, so someone is using the number for online orders.
Customer says: I have not shared my card details with anyone and I have not lost my card.
Customer says: Can you stop the card and issue a new number?
Case reference CS-2026769-366 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 4: Statement extract, 01/25/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Otto Draftwell
Card number: XXXX-XXXX-XXXX-9358
Closing date: 01/25/2026
Statement period: 12/25/2025 to 01/25/2026
All amounts in USD.

Posted     | Description                                 | Amount (USD)
-----------+---------------------------------------------+-------------
12/29/2025 | PRAIRIE GAS AND GO #1593 OH                 | 42.72       
01/01/2026 | HEARTH AND HARVEST FOODS SAMPLETON OH       | 12.41       
01/01/2026 | CORNER BASKET GROCERY SAMPLETON OH          | 115.51      
01/01/2026 | PRAIRIE GAS AND GO #1593 OH                 | 36.31       
01/03/2026 | PRAIRIE GAS AND GO #1593 OH                 | 21.39       
01/03/2026 | ROADMARK FUEL SAMPLETON OH                  | 69.62       
01/04/2026 | HEARTH AND HARVEST FOODS SAMPLETON OH       | 140.65      
01/05/2026 | FIELDSTONE MARKET SAMPLETON OH              | 202.13      
01/06/2026 | PRAIRIE GAS AND GO #1593 OH                 | 30.51       
01/07/2026 | HEARTH AND HARVEST FOODS SAMPLETON OH       | 196.34      
01/08/2026 | ROADMARK FUEL SAMPLETON OH                  | 64.69       
01/08/2026 | SQ *HARBORVIEW BISTRO #311 OH               | 116.09      
01/10/2026 | BRIGHTCELL MOBILE brightcell.example OH     | 55.00       
01/11/2026 | HEARTH AND HARVEST FOODS SAMPLETON OH       | 111.68      
01/11/2026 | PRAIRIE GAS AND GO #1593 OH                 | 21.12       
01/11/2026 | ROADMARK FUEL SAMPLETON OH                  | 102.60      
01/12/2026 | BRIGHTLOOM HOME WWW.BRIGHTLOOM.EXAMPLE      | 150.37      
01/14/2026 | SQ *COPPERLEAF GRILL SAMPLETON OH           | 180.85      
01/15/2026 | MARLOW SHOE CO SAMPLETON OH                 | 247.01      
01/15/2026 | FIELDSTONE MARKET SAMPLETON OH              | 190.82      
01/15/2026 | HARBOURSIDE HOME I WWW.HARBOURSIDE.EXAMPLE  | 61.80       
01/15/2026 | ORCHARD TABLE CAFE #9997 OH                 | 62.37       
01/16/2026 | CORNER BASKET GROCERY SAMPLETON OH          | 106.90      
01/19/2026 | CLOUDNEST STORAGE PLAN 555-0160 OH          | 7.99        
01/19/2026 | KEYSTONE AUTO INSURANCE keystone.example OH | 112.75      
01/19/2026 | QUILLMARK OFFIC SAMPLETON OH                | 335.82      
01/20/2026 | TST* JUNIPER NOODLE BAR SAMPLETON OH        | 147.25      
01/20/2026 | TST* SALTGRASS KITCHEN SAMPLETON OH         | 32.66       
01/21/2026 | HEARTH AND HARVEST FOODS SAMPLETON OH       | 137.88      
01/22/2026 | MARLOW SHOE CO SAMPLETON OH                 | 441.52      
01/25/2026 | MONTHLY MAINTENANCE FEE                     | 5.00

=== Document 3 of 4: Bank letter, 27 Jan 2026, First Example Bank ===
Dear Otto Draftwell,

We have received your dispute and are investigating it.
Your case reference is CS-2026361-750.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank

=== Document 4 of 4: Bank letter, January 31, 2026, Cardholder email ===
From: Otto Draftwell <otto36@example.com>
To: disputes@bank.example
Date: January 31, 2026
Subject: Re: your dispute

Thanks, I have this. Quoting it below so it is on the case.

---------- Original message ----------
> Dear Otto Draftwell,
>
> We have received your dispute and are investigating it.
> This letter replaces our letter of 2026-01-27, which showed the wrong case reference.
> Your case reference is CS-2026769-366.
> Please quote it whenever you contact us.
> We may ask you to confirm details of the transactions in writing.
>
> Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-FR-01"], "transaction_codes": ["DSP-FR-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-03-26", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-02-06", "resolve_by": "2026-03-11"}]}`

## a-code-r3train-0792 (mcc, layout three_docs, noise underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, 2026-04-29, Partner referral file ===
Legal name: Quillfeather Group LLC
Doing business as (DBA): Upholstery Studio by Mockridge
Business address: 4175 Stub Close, Demo Falls, MN
Ownership type: LLC
Years in business: 17
Principal: Kemi Quillfeather
Phone: (218) 555-0104
Email: info@upholsterystudiobymockridge.example
Description of business: Washing machines and fridges and curtains and blinds.
Approximate share of card sales: washing machines and fridges 72%, curtains and blinds 28%.
Average ticket: $414.47
Projected annual card volume: $84,000
Sales channels: card present 30%, card not present 70%

Underwriter notes:
- Site inspection completed; premises consistent with the description.

=== Document 2 of 3: Website excerpt, 2026-04-21, www.upholsterystudiobymockridge.example ===
Founded in 2009, Upholstery Studio by Mockridge is an independent business based in Demo Falls, MN.

What we sell:
- Washing machines and fridges (from $30)
- Household appliances
- Curtains and blinds

Orders placed by 2 p.m. ship the same working day.

=== Document 3 of 3: Sample transaction descriptors, 2026-04-29, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                              | Amount | Entry   
-----------+-----------------------------------------+--------+---------
2026-03-12 | UPHOLSTERY STUDIO BY MOCK DEMO FALLS MN | 623.42 | CNP-ECOM
2026-03-12 | UPHOLSTERY STUDIO BY MOCK DEMO FALLS MN | 500.59 | CNP-ECOM
2026-03-15 | UPHOLSTERY STUDIO BY MOCK DEMO FALLS MN | 726.98 | MOTO    
2026-03-16 | UPHOLSTERY STUDIO BY MOCK DEMO FALLS MN | 31.74  | CNP-ECOM
2026-03-16 | UPHOLSTERY STUDIO BY MOCK DEMO FALLS MN | 486.61 | CNP-ECOM
2026-03-19 | UPHOLSTERY STUDIO BY MOCK DEMO FALLS MN | 330.29 | CHIP    
2026-04-05 | UPHOLSTERY STUDIO BY MOCK DEMO FALLS MN | 530.30 | MOTO    
2026-04-05 | UPHOLSTERY STUDIO BY MOCK DEMO FALLS MN | 263.23 | CTLS
```

Gold: `{"code": ["5722"]}`

## a-code-r3train-2217 (settlement_break, layout kv, noise cancel_resend, correction, mixed_date_formats)

```text
=== Document 1 of 8: Settlement instruction summary, 6 May 2026, Settlement system export ===
Our reference: STL99520489
Instruction status: CANCELLED
Fund / client: Samplefield Investments
Executing broker: Placeholt Execution
Settlement type: DVP
ISIN: ZZQYR47XOHC0
Security: STUBBINGTON MEDIA ORD
Quantity: 230,529 UNITS
Settlement amount: 12,469,313.61
Currency: GBP
Trade date: 2026-05-06
Intended settlement date: 2026-05-08
Safekeeping account: 47084656
Counterparty receiving agent: ZRRKZZL7XXX
Place of settlement (PSET): ICSDZZB1XXX
Front office trade ID: TRD-9074782
Book: CLIENT-SEG-07
Instruction entered by: JR70
Matching: Required (CSD matching)

=== Document 2 of 8: sese.024-style status advice, 6 May 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S5058763622</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-06T16:47:00Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL99520489</AcctOwnrTxId><AcctSvcrTxId>S5058763622</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANI</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQYR47XOHC0</ISIN></FinInstrmId>
   <SttlmQty><Unit>230529</Unit></SttlmQty>
   <SttlmDt>2026-05-08</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 8: Settlement instruction summary, 6 May 2026, Settlement system export ===
Our reference: STL57799915
Instruction status: SENT
Replaces: STL99520489 (cancelled)
Fund / client: Samplefield Investments
Executing broker: Placeholt Execution
Settlement type: DVP
ISIN: ZZQYR47XOHC0
Security: STUBBINGTON MEDIA ORD
Quantity: 230,529 UNITS
Settlement amount: 12,469,313.61
Currency: GBP
Trade date: 2026-05-06
Intended settlement date: 2026-05-08
Safekeeping account: 47084656
Counterparty receiving agent: PIXSZZG6001
Place of settlement (PSET): ICSDZZB1XXX
Front office trade ID: TRD-9074782
Book: CLIENT-SEG-07
Instruction entered by: JR70 (amendment)
Matching: Required (CSD matching)

=== Document 4 of 8: MT548-style status advice, 6 May 2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-05-06 18:59:47
{1:F01HWKIZZE2XXXX0000000000}{2:O548DNMIZZO3XXXXN}{4:
:16R:GENL
:20C::SEME//S3003141472
:23G:INST
:16R:LINK
:20C::RELA//STL57799915
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQYR47XOHC0
:36B::SETT//UNIT/230529,
:98A::SETT//20260508
:16S:SETTRAN
-}

=== Document 5 of 8: sese.024-style status advice, 06/05/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S4383710674</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-06T21:34:16Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL57799915</AcctOwnrTxId><AcctSvcrTxId>S4383710674</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQYR47XOHC0</ISIN></FinInstrmId>
   <SttlmQty><Unit>230529</Unit></SttlmQty>
   <SttlmDt>2026-05-08</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 8: sese.024-style status advice, 7 May 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S6918323069</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-07T01:13:01Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL57799915</AcctOwnrTxId><AcctSvcrTxId>S6918323069</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZQYR47XOHC0</ISIN></FinInstrmId>
   <SttlmQty><Unit>230529</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">12469313.61</Amt></SttlmAmt>
   <TradDt>2026-05-06</TradDt>
   <SttlmDt>2026-05-08</SttlmDt>
   <SfkpgAcct>47084656</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>ICSDZZB1XXX</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>PIXSZZG6001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 8: sese.024-style status advice, 7 May 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S1641825429</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-07T06:03:53Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL57799915</AcctOwnrTxId><AcctSvcrTxId>S1641825429</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQYR47XOHC0</ISIN></FinInstrmId>
   <SttlmQty><Unit>230529</Unit></SttlmQty>
   <SttlmDt>2026-05-08</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 8 of 8: Desk chat, 2026-05-07, Settlements desk chat ===
[07:01] Sami Pseudon: quick one on STL57799915 - Placeholt Execution just called the desk
[07:05] Farah Proxley: isn't it 231,029 shares? that's what I have on my blotter
[07:07] Sami Pseudon: hmm, will check with FO
[07:11] Mara Ashgrove-Test: the safekeeping account on one side is wrong, per the latest advice
[07:13] Sami Pseudon: sent an SSI request to Placeholt Execution's ops team
[07:15] Mara Ashgrove-Test: and the counterparty still hasn't instructed as well
[07:22] Sami Pseudon: it's NOT that we sent the instruction after the deadline, checked already
[07:23] Farah Proxley: ok, leave it with me
```

Gold: `{"code": ["SBR-SSI-04", "SBR-CPM-01"]}`

## a-code-r3train-0360 (mcc, layout app_and_samples, noise aggregator_prefix, misleading_name, processing_history)

```text
=== Document 1 of 2: Merchant application summary, 03/17/2026, ISO sales agent upload ===
Legal name: Stubbington LLC
Doing business as (DBA): Steel Centre by Proxley
Business address: 9526 Stub Close, Fixture City, AZ
Ownership type: LLC
Years in business: 20
Principal: Kemi Stubbington
Phone: (520) 555-0163
Email: info@steelcentrebyproxley.example
Description of business: Electrical parts and components.
Average ticket: $640.06
Projected annual card volume: $257,000
Sales channels: card present 50%, card not present 50%

Prior processing history (from statements on file):
Month    | Sales count | Volume     | Chargebacks | Refunds
---------+-------------+------------+-------------+--------
Mar 2025 | 24          | $17,496.62 | 0           | 1      
Apr 2025 | 25          | $14,259.17 | 0           | 0      
May 2025 | 34          | $19,572.16 | 0           | 0      
Jun 2025 | 32          | $21,186.01 | 0           | 1      
Jul 2025 | 23          | $16,814.19 | 0           | 0      
Aug 2025 | 32          | $21,740.17 | 1           | 1      
Sep 2025 | 29          | $19,866.21 | 0           | 1      
Oct 2025 | 40          | $26,837.26 | 0           | 1      
Nov 2025 | 35          | $23,497.61 | 2           | 1      
Dec 2025 | 34          | $23,459.76 | 1           | 0      
Jan 2026 | 33          | $20,579.46 | 0           | 0      
Feb 2026 | 44          | $25,286.84 | 0           | 1

=== Document 2 of 2: Sample transaction descriptors, 03/17/2026, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                             | Amount | Entry   
-----------+----------------------------------------+--------+---------
2026-02-11 | PFX*STEEL CENTRE BY PR FIXTURE CITY AZ | 701.69 | MOTO    
2026-02-12 | PFX*STEEL CENTRE BY PR FIXTURE CITY AZ | 464.10 | CHIP    
2026-02-13 | PFX*STEEL CENTRE BY PR FIXTURE CITY AZ | 562.98 | MOTO    
2026-02-13 | PFX*STEEL CENTRE BY PR FIXTURE CITY AZ | 540.31 | CTLS    
2026-02-13 | PFX*STEEL CENTRE BY PR FIXTURE CITY AZ | 573.16 | CHIP    
2026-02-14 | PFX*STEEL CENTRE BY PR FIXTURE CITY AZ | 848.30 | CTLS    
2026-02-20 | PFX*STEEL CENTRE BY PR FIXTURE CITY AZ | 399.54 | CNP-ECOM
2026-02-22 | PFX*STEEL CENTRE BY PR FIXTURE CITY AZ | 472.40 | CNP-ECOM
```

Gold: `{"code": ["5065"]}`

## a-code-r3train-2023 (settlement_break, layout screen, noise duplicate_advice, forwarded)

```text
=== Document 1 of 5: Settlement instruction summary, 9 Feb 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  DRAFTWELL CAPITAL PARTNERS
============================================================
OUR REFERENCE................... SI28959152
INSTRUCTION STATUS.............. SENT
EXECUTING BROKER................ Sampleton Brokers
SETTLEMENT TYPE................. RVP
ISIN............................ ZZAZDTPRSEM5
SECURITY........................ QUILLFEATHER PHARMA COM
QUANTITY........................ 202925 UNITS
SETTLEMENT AMOUNT............... 69,146,693.75
CURRENCY........................ EUR
TRADE DATE...................... 9 Feb 2026
INTENDED SETTLEMENT DATE........ 11 Feb 2026
SAFEKEEPING ACCOUNT............. SK45264383
COUNTERPARTY DELIVERING AGENT... JAJEZZN8XXX
PLACE OF SETTLEMENT (PSET)...... CSDEZZF1
FRONT OFFICE TRADE ID........... FO-4176019
BOOK............................ CLIENT-SEG-07
INSTRUCTION ENTERED BY.......... DK48
MATCHING........................ Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 9 Feb 2026, Global Custody Example via SWIFT ===
RCVD 2026-02-09 17:19:02 INPUT QUEUE CUSTODY-IN
{1:F01CIJAZZD7XXXX0000000000}{2:O548JCGQZZO0XXXXN}{4:
:16R:GENL
:20C::SEME//CST7162375214
:23G:INST
:98C::PREP//20260209171505
:16R:LINK
:20C::RELA//SI28959152
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZAZDTPRSEM5
:36B::SETT//UNIT/202925,
:98A::SETT//20260211
:16S:SETTRAN
-}

=== Document 3 of 5: MT548-style status advice, 9 Feb 2026, Global Custody Example via SWIFT ===
RCVD 2026-02-09 19:21:12 INPUT QUEUE CUSTODY-IN
{1:F01CIJAZZD7XXXX0000000000}{2:O548JCGQZZO0XXXXN}{4:
:16R:GENL
:20C::SEME//CST2475620136
:23G:INST
:98C::PREP//20260209192014
:16R:LINK
:20C::RELA//SI28959152
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZAZDTPRSEM5
:36B::SETT//UNIT/202925,
:98A::SETT//20260211
:16S:SETTRAN
-}

=== Document 4 of 5: Custodian email, 11 Feb 2026, Global Custody Example client service ===
From: client.service@global.example
Subject: Status advice for your ref SI28959152

FYI, see below.

---------- Forwarded message ----------
From: settlements@global.example
Date: 11 Feb 2026

> <AppHdr><BizMsgIdr>CST2438752152</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-11T07:09:16Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>SI28959152</AcctOwnrTxId><AcctSvcrTxId>CST2438752152</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <SttlmSts><Pdg><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>CURRENCY NOT FUNDED, FX SPOT FOR CASH LEG NOT SETTLED</AddtlRsnInf></Rsn><Rsn><Cd><Cd>CYCL</Cd></Cd><AddtlRsnInf>DEPOSITORY BATCH DELAYED BY OUTAGE, AWAITING NEXT CYCLE</AddtlRsnInf></Rsn></Pdg></SttlmSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZAZDTPRSEM5</ISIN></FinInstrmId>
>    <SttlmQty><Unit>202925</Unit></SttlmQty>
>    <SttlmDt>2026-02-11</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 5 of 5: MT548-style status advice, 9 Feb 2026, Global Custody Example via SWIFT (re-delivered) ===
RCVD 2026-02-09 18:47:56 INPUT QUEUE CUSTODY-IN
{1:F01CIJAZZD7XXXX0000000000}{2:O548JCGQZZO0XXXXN}{4:
:16R:GENL
:20C::SEME//CST7162375214
:23G:INST
:98C::PREP//20260209171505
:16R:LINK
:20C::RELA//SI28959152
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZAZDTPRSEM5
:36B::SETT//UNIT/202925,
:98A::SETT//20260211
:16S:SETTRAN
-}{5:{PDE:}}
```

Gold: `{"code": ["SBR-CSH-03", "SBR-CPM-06"]}`

## a-code-r3train-1068 (mcc, layout three_docs, noise agent_suggested_code, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, April 24, 2026, ISO sales agent upload ===
Legal name: Quillfeather & Sons LLC
Doing business as (DBA): Samplefield Footwear Store
Business address: 8581 Specimen Place, Notrealton, NC
Ownership type: LLC
Years in business: 25
Principal: Xia Quillfeather
Phone: (336) 555-0125
Email: info@samplefieldfootwearstore.example
Description of business: Shoes and boots, plus sneakers and sandals.
Average ticket: $51.39
Projected annual card volume: $149,000
Sales channels: card present 40%, card not present 60%
MCC suggested by sales agent (not verified): 5655

Underwriter notes:
- Refund policy published on the website; returns accepted within 30 days.
- Site inspection completed; premises consistent with the description.
- Chargeback ratio on prior statements below 0.5%.

=== Document 2 of 3: Website excerpt, March 31, 2026, www.samplefieldfootwearstore.example ===
Welcome to Samplefield Footwear Store. We are family-run and have been based in Notrealton since 2001.

What we sell:
- Sneakers and sandals, most lines in stock
- Shoes and boots. Ask us for a quote on larger orders.

Terms:
We keep card details on file only with written consent.
Orders over $500 may need a signature on delivery.

Orders placed by 2 p.m. ship the same working day.
Gift cards available in store and online.

=== Document 3 of 3: Sample transaction descriptors, April 24, 2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                           | Amount | Entry   
-----------+--------------------------------------+--------+---------
2026-03-27 | SAMPLEFIELD FOOTWEAR S NOTREALTON NC | 76.13  | MOTO    
2026-03-31 | SAMPLEFIELD FOOTWEAR S NOTREALTON NC | 79.64  | CNP-ECOM
2026-04-01 | SAMPLEFIELD FOOTWEAR S NOTREALTON NC | 56.24  | CNP-ECOM
2026-04-02 | SAMPLEFIELD FOOTWEAR S NOTREALTON NC | 45.36  | MOTO    
2026-04-02 | SAMPLEFIELD FOOTWEAR S NOTREALTON NC | 71.59  | CHIP    
2026-04-08 | SAMPLEFIELD FOOTWEAR S NOTREALTON NC | 49.32  | CNP-ECOM
```

Gold: `{"code": ["5661"]}`

## a-code-r3train-0854 (settlement_break, layout kv, noise forwarded, mixed_date_formats)

```text
=== Document 1 of 5: Settlement instruction summary, 08/05/2026, Settlement system export ===
Our reference: STL36394022
Instruction status: LIVE - AWAITING SETTLEMENT
Executing broker: Mockridge Markets
Settlement type: DELIVER AGAINST PAYMENT - DVP
ISIN: ZZJ5SHXVOJS8
Security: PROXLEY FOODS CL A
Quantity: 76,514 UNITS
Settlement amount: 9,525,993.00
Currency: USD
Trade date: 08/05/2026
Intended settlement date: 08/06/2026
Safekeeping account: SK57883072
Counterparty receiving agent: BJVOZZZ7001
Place of settlement (PSET): CSDUZZN1
Our custodian: Global Custody Example
Front office trade ID: OMS-8112435
Book: EQ-LONG-ONLY
Instruction entered by: ME57
Matching: Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 2026-08-05, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-08-05 21:31:46
{1:F01WUPTZZH2XXXX0000000000}{2:O548QJUKZZX2XXXXN}{4:
:16R:GENL
:20C::SEME//CST4833522950
:23G:INST
:98C::PREP//20260805212839
:16R:LINK
:20C::RELA//STL36394022
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZJ5SHXVOJS8
:36B::SETT//UNIT/76514,
:98A::SETT//20260806
:16S:SETTRAN
-}

=== Document 3 of 5: MT548-style status advice, August 5, 2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-08-05 23:33:29
{1:F01WUPTZZH2XXXX0000000000}{2:O548QJUKZZX2XXXXN}{4:
:16R:GENL
:20C::SEME//CST7196795950
:23G:INST
:16R:LINK
:20C::RELA//STL36394022
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZJ5SHXVOJS8
:36B::SETT//UNIT/76514,
:98A::SETT//20260806
:16S:SETTRAN
-}

=== Document 4 of 5: Custodian email, 08/06/2026, Global Custody Example client service ===
From: client.service@global.example
Subject: Status advice for your ref STL36394022

Fwd for review.

---------- Forwarded message ----------
From: settlements@global.example
Date: 08/06/2026

> <AppHdr><BizMsgIdr>CST6462934774</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-06T06:15:05Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>STL36394022</AcctOwnrTxId><AcctSvcrTxId>CST6462934774</AcctSvcrTxId></TxId>
>   <SttlmSts><Pdg><Rsn><Cd><Cd>CYCL</Cd></Cd><AddtlRsnInf>DEPOSITORY BATCH DELAYED BY OUTAGE, AWAITING NEXT CYCLE</AddtlRsnInf></Rsn><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>SECURITIES ON LOAN, RECALL NOT YET RETURNED</AddtlRsnInf></Rsn></Pdg></SttlmSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZJ5SHXVOJS8</ISIN></FinInstrmId>
>    <SttlmQty><Unit>76514</Unit></SttlmQty>
>    <SttlmDt>2026-08-06</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 5 of 5: MT548-style status advice, 2026-08-06, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-08-06 09:46:02
{1:F01WUPTZZH2XXXX0000000000}{2:O548QJUKZZX2XXXXN}{4:
:16R:GENL
:20C::SEME//CST7314996813
:23G:INST
:16R:LINK
:20C::RELA//STL36394022
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//CYCL
:70D::REAS//DEPOSITORY BATCH DELAYED BY OUTAGE, AWAITING NEXT CYCLE
:16S:REAS
:16R:REAS
:24B::PEND//NARR
:70D::REAS//SECURITIES ON LOAN, RECALL NOT YET RETURNED
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZJ5SHXVOJS8
:36B::SETT//UNIT/76514,
:98A::SETT//20260806
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-CPM-06", "SBR-SEC-03"]}`
