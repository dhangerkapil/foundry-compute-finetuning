# Review sample, round 3 (generator 1.7.4)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 11. Verdicts are in data/REVIEW.md.

## a-code-r3train-1124 (dispute, layout contacts_first/trans_post, noise forwarded, mixed_date_formats, superseded_document, wrapped_table)

```text
=== Document 1 of 6: Call note, 2026-10-04, Contact center ===
CALL NOTE | agent: Marcus T. | caller: Elio Fakenham-Lowe | 10/04/2026
- Caller verified via security questions as Elio Fakenham-Lowe.
- Account opened Jan 19, 2020.
- Caller states: I returned my purchase (Marlow Shoe Co for $76.65) under the return policy, and I have not been credited.
- I ordered it online.
- I can send the courier's drop-off receipt for the return.
- Marlow Shoe Co refused to give me a refund.
- Case reference CS-2026251-757 given to the customer.
- Advised caller of the dispute process and that we may contact the merchant.
- Call duration 16 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 6: Email, 10/08/2026, Cardholder ===
From: Elio Fakenham-Lowe <efakenhamlowe@example.org>
To: disputes@bank.example
Date: 2026-10-08
Subject: Disputed charges

Hello,

The desk chair from Quillmark Office Supply for $215.25 on 09/04/2026 is not what the listing described: it is a different size and color from the listing. I have photos of what arrived next to the listing.

I offered to send it back at my own cost. I need to add to my dispute. This is on my credit card.

Please keep me updated, I would prefer email to letters. Do I need to do anything else at this point? Please let me know what else you need from me. I tried to sort this out myself first but I am getting nowhere.

Thanks,
Elio Fakenham-Lowe

=== Document 3 of 6: Statement extract, 09/24/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Elio Fakenham-Lowe
Card number: XXXX-XXXX-XXXX-5897
Closing date: 09/24/2026
Statement period: 08/24/2026 to 09/24/2026
All amounts in USD.

Trans date | Post date  | Description                 | Amount (USD)
-----------+------------+-----------------------------+-------------
08/26/2026 | 08/26/2026 | SQ *SALTGRASS KITCHEN       | 211.55      
           |            | SAMPLETON OH                |             
08/25/2026 | 08/27/2026 | FIELDSTONE MARKET SAMPLETON | 61.46       
           |            | OH                          |             
08/26/2026 | 08/28/2026 | HARBORSIDE HOME INSURANCE   | 38.25       
           |            | WWW.HARBORSIDE.EXAMPLE      |             
08/27/2026 | 08/29/2026 | SQ *CEDAR AND PINE          | 244.61      
           |            | OUTFITTERS SAMPLETON OH     |             
08/28/2026 | 08/29/2026 | HEARTH AND HARVEST FOODS    | 107.29      
           |            | SAMPLETON OH                |             
08/29/2026 | 08/29/2026 | ROADMARK FUEL SAMPLETON OH  | 64.95       
08/28/2026 | 08/30/2026 | ROADMARK FUEL SAMPLETON OH  | 28.64       
08/29/2026 | 08/30/2026 | CORNER BASKET GROCERY       | 100.14      
           |            | SAMPLETON OH                |             
08/30/2026 | 08/31/2026 | FERNHILL GARDEN CENTER      | 411.64      
           |            | SAMPLETON OH                |             
08/30/2026 | 08/31/2026 | LANTERN STREET DIN          | 209.64      
           |            | SAMPLETON OH                |             
08/31/2026 | 08/31/2026 | HEARTH AND HARVEST FOODS    | 134.71      
           |            | SAMPLETON OH                |             
08/30/2026 | 09/01/2026 | PRAIRIE GAS AN SAMPLETON OH | 85.62       
08/31/2026 | 09/01/2026 | BRIGHTCELL MOBILE           | 45.00       
           |            | brightcell.example OH       |             
09/01/2026 | 09/01/2026 | CORNER BASKET GROCERY       | 58.52       
           |            | SAMPLETON OH                |             
09/02/2026 | 09/03/2026 | PRAIRIE GAS AN SAMPLETON OH | 84.61       
09/02/2026 | 09/04/2026 | ORCHARD TABLE CAFE          | 206.20      
           |            | SAMPLETON OH                |             
09/02/2026 | 09/04/2026 | SQ *JUNIPER NOODLE          | 219.33      
           |            | SAMPLETON OH                |             
09/04/2026 | 09/04/2026 | HEARTH AND HARVEST FOODS    | 211.08      
           |            | SAMPLETON OH                |             
09/03/2026 | 09/05/2026 | SQ *SALTGRASS KITCHEN       | 161.82      
           |            | SAMPLETON OH                |             
09/04/2026 | 09/05/2026 | FIELDSTONE MARKET SAMPLETON | 78.28       
           |            | OH                          |             
09/05/2026 | 09/05/2026 | HEARTH AND HARVEST FOODS    | 60.59       
           |            | SAMPLETON OH                |             
09/05/2026 | 09/05/2026 | HEARTH AND HARVEST FOODS    | 26.88       
           |            | SAMPLETON OH                |             
09/04/2026 | 09/06/2026 | FERNHILL GARDEN CENTER      | 70.61       
           |            | SAMPLETON OH                |             
09/05/2026 | 09/06/2026 | PINECREST FITNE             | 9.99        
           |            | pinecrest.example OH        |             
09/06/2026 | 09/07/2026 | HEARTH AND HARVEST FOODS    | 80.77       
           |            | SAMPLETON OH                |             
09/06/2026 | 09/07/2026 | LANTERN STREET DIN          | 77.17       
           |            | SAMPLETON OH                |             
09/04/2026 | 09/08/2026 | PAYPAL *QUILLMARK OFFICE    | 215.25      
           |            | SUPPLY quillmark.example OH |             
09/06/2026 | 09/08/2026 | FIELDSTONE MARKET SAMPLETON | 68.03       
           |            | OH                          |             
09/07/2026 | 09/08/2026 | SQ *TIDEWATER APPAREL       | 321.44      
           |            | SAMPLETON OH                |             
09/08/2026 | 09/09/2026 | BRIGHTLOOM HOME GOODS       | 98.71       
           |            | SAMPLETON OH                |             
09/09/2026 | 09/09/2026 | HEARTH AND HARVEST FOODS    | 54.40       
           |            | SAMPLETON OH                |             
09/09/2026 | 09/10/2026 | CORNER BASKET GROCERY       | 80.52       
           |            | SAMPLETON OH                |             
09/09/2026 | 09/10/2026 | KEYSTONE AUTO INSURANCE     | 148.90      
           |            | 555-0120 OH                 |             
09/10/2026 | 09/10/2026 | PAYMENT - THANK YOU         | 252.54 CR   
09/10/2026 | 09/10/2026 | READWISE DIGITAL M          | 9.99        
           |            | WWW.READWISE.EXAMPLE        |             
09/10/2026 | 09/10/2026 | SQ *SALTGRASS KITCHEN       | 126.61      
           |            | SAMPLETON OH                |             
09/10/2026 | 09/11/2026 | FIELDSTONE MARKET SAMPLETON | 77.68       
           |            | OH                          |             
09/10/2026 | 09/11/2026 | ROADMARK FUEL SAMPLETON OH  | 33.11       
09/10/2026 | 09/12/2026 | BRIGHTLOOM HOME GOODS       | 53.54       
           |            | SAMPLETON OH                |             
09/10/2026 | 09/12/2026 | BRIGHTLOOM HOME GOODS       | 256.34      
           |            | SAMPLETON OH                |             
09/12/2026 | 09/12/2026 | ROADMARK FUEL SAMPLETON OH  | 76.42       
09/12/2026 | 09/12/2026 | SQ *CEDAR AND PINE          | 213.62      
           |            | OUTFITTERS SAMPLETON OH     |             
09/12/2026 | 09/14/2026 | HEARTH AND HARVEST FOODS    | 164.94      
           |            | SAMPLETON OH                |             
09/13/2026 | 09/15/2026 | CORNER BASKET GROCERY       | 48.67       
           |            | SAMPLETON OH                |             
09/15/2026 | 09/15/2026 | FIELDSTONE MARKET SAMPLETON | 147.59      
           |            | OH                          |             
09/15/2026 | 09/15/2026 | TST* HARBORVIEW BISTRO      | 30.06       
           |            | #3080 OH                    |             
09/15/2026 | 09/15/2026 | TST* HARBORVIEW BISTRO      | 184.40      
           |            | #3080 OH                    |             
09/15/2026 | 09/16/2026 | SQ *SALTGRASS KITCHEN       | 133.74      
           |            | SAMPLETON OH                |             
09/16/2026 | 09/16/2026 | BRIGHTLOOM HOME GOODS       | 199.60      
           |            | SAMPLETON OH                |             
09/15/2026 | 09/17/2026 | SP MARLOW SHOE CO           | 76.65       
           |            | marlow.example OH           |             
09/16/2026 | 09/17/2026 | FIELDSTONE MARKET SAMPLETON | 79.45       
           |            | OH                          |             
09/17/2026 | 09/17/2026 | FIELDSTONE MARKET SAMPLETON | 159.52      
           |            | OH                          |             
09/18/2026 | 09/18/2026 | SQ *JUNIPER NOODLE          | 88.99       
           |            | SAMPLETON OH                |             
09/18/2026 | 09/19/2026 | LANTERN STREET DIN          | 57.72       
           |            | SAMPLETON OH                |             
09/19/2026 | 09/21/2026 | CORNER BASKET GROCERY       | 178.26      
           |            | SAMPLETON OH                |             
09/19/2026 | 09/21/2026 | CORNER BASKET GROCERY       | 42.62       
           |            | SAMPLETON OH                |             
09/24/2026 | 09/24/2026 | PURCHASE INTEREST CHARGE    | 92.65

=== Document 4 of 6: Merchant reply, 10/11/2026, Cardholder email (forwarding Marlow Shoe Co) ===
From: Elio Fakenham-Lowe <efakenhamlowe@example.org>
To: disputes@bank.example
Date: 10/11/2026
Subject: Fwd: dispute

This is what they sent me, see below.

---------- Forwarded message ----------
> From: care@marlow.example
> To: efakenhamlowe@example.org
> Date: 10/10/2026
> Subject: Your request
>
> Dear Elio Fakenham-Lowe,
>
> Thank you for contacting Marlow Shoe Co customer care about your payment of $76.65 on Sep 15, 2026.
> After review, we are unable to offer a refund for this purchase.
> Our records show the order was processed in line with the terms you accepted at checkout.
> Please quote your order reference if you contact us again.
>
> Order reference: ORD-127789
>
> Kind regards,
> Marlow Shoe Co Customer Care

=== Document 5 of 6: Merchant reply, Oct 17, 2026, Cardholder email (forwarding Marlow Shoe Co) ===
From: Elio Fakenham-Lowe <efakenhamlowe@example.org>
To: disputes@bank.example
Date: Oct 17, 2026
Subject: Fwd: dispute

This is what they sent me, see below.

---------- Forwarded message ----------
> From: care@marlow.example
> To: efakenhamlowe@example.org
> Date: 2026-10-16
> Subject: Your request
>
> Dear Elio Fakenham-Lowe,
>
> Thank you for contacting Marlow Shoe Co customer care about your payment of $76.65 on 2026-09-15.
> This email replaces our message of 2026-10-10.
> We are sorry for the trouble this has caused.
> We have agreed to refund 76.65 USD to your card. Your card issuer may take a few days to post it.
> If you have any further questions, reply to this email and keep the order reference in the subject line.
>
> Order reference: ORD-127789
>
> Kind regards,
> Marlow Shoe Co Customer Care

=== Document 6 of 6: Order confirmation, Sep 4, 2026, Cardholder upload ===
Quillmark Office Supply
Date: Sep 4, 2026
Total: $215.25
Thank you for your purchase
```

Gold: `{"code": ["DSP-GS-03", "DSP-RC-02"], "transaction_codes": ["DSP-GS-03", "DSP-RC-02"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-23", "notice_timely": "yes", "acknowledge_by": "2026-11-03", "resolve_by": "2027-01-02"}, {"code": "DSP-RC-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-23", "notice_timely": "yes", "acknowledge_by": "2026-11-03", "resolve_by": "2027-01-02"}]}`

## a-code-r3val-0269 (mcc, layout app_and_samples, noise processing_history)

```text
=== Document 1 of 2: Merchant application summary, 2026-06-08, ISO sales agent upload ===
Legal name: Placeholt Holdings LLC
Doing business as (DBA): Snowmobile Dealer by Mockford
Business address: 8210 Example Street, Synthfield, IL
Ownership type: LLC
Years in business: 25
Principal: Gus Placeholt
Phone: (312) 555-0130
Email: info@snowmobiledealerbymockford.example
Description of business: Snowmobile parts.
Average ticket: $1,496.20
Projected annual card volume: $275,000
Sales channels: card present 30%, card not present 70%

Prior processing history (from statements on file):
Month    | Sales count | Volume     | Chargebacks | Refunds
---------+-------------+------------+-------------+--------
Jun 2025 | 20          | $27,414.18 | 0           | 0      
Jul 2025 | 13          | $21,628.63 | 0           | 1      
Aug 2025 | 15          | $21,984.47 | 0           | 1      
Sep 2025 | 19          | $31,100.91 | 0           | 1      
Oct 2025 | 13          | $22,212.34 | 0           | 1      
Nov 2025 | 9           | $14,944.91 | 0           | 0      
Dec 2025 | 12          | $16,244.66 | 0           | 1      
Jan 2026 | 12          | $18,399.15 | 0           | 1      
Feb 2026 | 10          | $15,073.50 | 0           | 0      
Mar 2026 | 9           | $11,526.91 | 0           | 1      
Apr 2026 | 20          | $32,106.53 | 0           | 1      
May 2026 | 15          | $24,611.15 | 0           | 0

=== Document 2 of 2: Sample transaction descriptors, 2026-06-08, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                           | Amount   | Entry   
-----------+--------------------------------------+----------+---------
2026-05-19 | SNOWMOBILE DEALER BY M SYNTHFIELD IL | 1,738.53 | CNP-ECOM
2026-05-21 | SNOWMOBILE DEALER BY M SYNTHFIELD IL | 2,110.24 | MOTO    
2026-05-22 | SNOWMOBILE DEALER BY M SYNTHFIELD IL | 2,390.31 | CNP-ECOM
2026-05-26 | SNOWMOBILE DEALER BY M SYNTHFIELD IL | 1,095.54 | CNP-ECOM
2026-05-27 | SNOWMOBILE DEALER BY M SYNTHFIELD IL | 2,186.49 | CNP-ECOM
2026-05-27 | SNOWMOBILE DEALER BY M SYNTHFIELD IL | 799.09   | CNP-ECOM
2026-06-07 | SNOWMOBILE DEALER BY M SYNTHFIELD IL | 1,367.47 | CTLS
```

Gold: `{"code": ["5598"]}`

## a-code-r3train-2102 (dispute, layout statement_first/trans_post, noise correction, mixed_date_formats)

```text
=== Document 1 of 5: Statement extract, 2026-10-25, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Hugo Fakenham-Lowe
Card number: XXXX-XXXX-XXXX-6678
Statement date: 2026-10-25
Statement period: 2026-09-25 to 2026-10-25
All amounts in USD.

Trans date | Post date  | Description                                  | Amount (USD)
-----------+------------+----------------------------------------------+-------------
2026-09-26 | 2026-09-26 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 21.36       
2026-09-26 | 2026-09-26 | ROADMARK FUEL #5197 WA                       | 57.95       
2026-09-27 | 2026-09-27 | FIELDSTONE MARK EXAMPLEPORT WA               | 134.30      
2026-09-26 | 2026-09-28 | PRAIRIE GAS AND EXAMPLEPORT WA               | 78.41       
2026-09-27 | 2026-09-28 | FIELDSTONE MARK EXAMPLEPORT WA               | 215.57      
2026-09-28 | 2026-09-28 | SQ *ORCHARD TABLE CAFE EXAMPLEPORT WA        | 154.38      
2026-09-29 | 2026-09-29 | HEARTH AND HARVEST FOODS EXAMPLEPORT WA      | 202.23      
2026-09-28 | 2026-09-30 | CLOUDNEST STORAGE PLAN WWW.CLOUDNEST.EXAMPLE | 49.00       
2026-09-30 | 2026-09-30 | PAYMENT - THANK YOU                          | 1,140.71 CR 
2026-09-30 | 2026-10-01 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 158.14      
2026-09-30 | 2026-10-02 | ROADMARK FUEL #5197 WA                       | 43.26       
2026-09-30 | 2026-10-02 | SQ *ORCHARD TABLE CAFE EXAMPLEPORT WA        | 218.62      
2026-10-01 | 2026-10-02 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 155.76      
2026-10-01 | 2026-10-02 | PRAIRIE GAS AND EXAMPLEPORT WA               | 67.14       
2026-10-01 | 2026-10-03 | JUNIPER NOODLE B EXAMPLEPORT WA              | 26.60       
2026-10-02 | 2026-10-03 | CEDAR AND PINE OUTFITTERS #6941 WA           | 418.13      
2026-10-03 | 2026-10-03 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 125.70      
2026-10-02 | 2026-10-04 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 151.54      
2026-10-02 | 2026-10-04 | FIBERWAVE BROA fiberwave.example WA          | 39.99       
2026-10-02 | 2026-10-04 | FIELDSTONE MARK EXAMPLEPORT WA               | 133.70      
2026-10-03 | 2026-10-04 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 43.49       
2026-10-04 | 2026-10-04 | COPPERLEAF GRILL #8031 WA                    | 55.29       
2026-10-04 | 2026-10-04 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 197.97      
2026-10-04 | 2026-10-04 | HEARTH AND HARVEST FOODS EXAMPLEPORT WA      | 118.89      
2026-10-03 | 2026-10-05 | ROADMARK FUEL #5197 WA                       | 70.18       
2026-10-04 | 2026-10-05 | CEDARLINE STREAMING WWW.CEDARLINE.EXAMPLE    | 10.99       
2026-10-05 | 2026-10-05 | FIELDSTONE MARK EXAMPLEPORT WA               | 107.46      
2026-10-06 | 2026-10-06 | TIDEWATER APPAREL #2925 WA                   | 90.30       
2026-10-05 | 2026-10-07 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 61.94       
2026-10-05 | 2026-10-07 | SALTGRASS KITC EXAMPLEPORT WA                | 191.85      
2026-10-06 | 2026-10-07 | CEDAR AND PINE OUTFITTERS #6941 WA           | 23.67       
2026-10-06 | 2026-10-07 | JUNIPER NOODLE B EXAMPLEPORT WA              | 238.80      
2026-10-06 | 2026-10-08 | HARBORVIEW BISTRO #5943 WA                   | 106.05      
2026-10-08 | 2026-10-08 | FIELDSTONE MARK EXAMPLEPORT WA               | 86.55       
2026-10-08 | 2026-10-08 | TST* LANTERN STREET DINER EXAMPLEPORT WA     | 236.65      
2026-10-08 | 2026-10-09 | TST* LANTERN STREET DINER EXAMPLEPORT WA     | 170.69      
2026-10-08 | 2026-10-10 | SQ *ORCHARD TABLE CAFE EXAMPLEPORT WA        | 193.01      
2026-10-09 | 2026-10-10 | JUNIPER NOODLE B EXAMPLEPORT WA              | 132.60      
2026-10-10 | 2026-10-10 | TIDEWATER APPAREL #2925 WA                   | 300.07      
2026-10-13 | 2026-10-15 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 117.44      
2026-10-15 | 2026-10-15 | SQ *BRIGHTLOOM HOME EXAMPLEPORT WA           | 358.03      
2026-10-15 | 2026-10-16 | PRAIRIE GAS AND EXAMPLEPORT WA               | 54.23       
2026-10-17 | 2026-10-18 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 89.17       
2026-10-18 | 2026-10-19 | TIDEWATER APPAREL #2925 WA                   | 139.25      
2026-10-20 | 2026-10-20 | CORNER BASKET GROCERY EXAMPLEPORT WA         | 126.40      
2026-10-20 | 2026-10-20 | FERNHILL GARDEN CENTER #5670 WA              | 176.09      
2026-10-19 | 2026-10-21 | HEARTH AND HARVEST FOODS EXAMPLEPORT WA      | 181.45      
2026-10-20 | 2026-10-21 | FIELDSTONE MARK EXAMPLEPORT WA               | 127.18      
2026-10-21 | 2026-10-21 | COPPERLEAF GRILL #8031 WA                    | 91.35       
2026-10-22 | 2026-10-22 | PRAIRIE GAS AND EXAMPLEPORT WA               | 95.11       
2026-10-22 | 2026-10-22 | PRAIRIE GAS AND EXAMPLEPORT WA               | 42.72

=== Document 2 of 5: Chat transcript, Dec 14, 2026, Contact center ===
Chat transcript (12/14/2026)
11:01 Priya (Card Services): Hello, you're through to Card Services. What can I do for you?
11:02 Hugo: hi i need help with charges on my card
11:03 Priya (Card Services): Before we go on, can you confirm your full name and the first line of your address?
11:05 Hugo: Hugo Fakenham-Lowe, 3717 Example Street.
11:06 Priya (Card Services): Thanks, that's all matched. What's happened with the payments?
11:07 Hugo: I cancelled my Cedarline Streaming and Cloudnest Storage Plan subscriptions, but I was still charged: Cloudnest Storage Plan for $59.00 on September 28, 2026 and Cedarline Streaming for $10.99.
11:09 Hugo: I cancelled through their website and got a confirmation email.
11:11 Hugo: I have not used the account since I cancelled.
11:12 Hugo: I asked Cedarline Streaming for my money back and they refused.
11:13 Priya (Card Services): Thanks. Anything else?
11:15 Hugo: Is there a form I need to fill in, or is this enough?
11:17 Hugo: Will the money be put back while you look into it?
11:18 Priya (Card Services): One moment please, I'm just checking.
11:20 Priya (Card Services): Account opened January 22, 2023.
11:22 Priya (Card Services): That's the dispute logged. We'll be in touch by email with an update.
11:23 Hugo: Thank you, bye.
Chat ended by customer.

=== Document 3 of 5: Web dispute form, 2026-12-19, Cardholder ===
Submitted: Dec 19, 2026
Name: Hugo Fakenham-Lowe
Contact phone: (206) 555-0157
What happened: I am following up because the charges are still on my account. Correction to my earlier message: the Cloudnest Storage Plan charge is $49.00, not $59.00.
Anything else: I need this money back before my next bill is due.

=== Document 4 of 5: Email, 2026-12-23, Cardholder ===
From: Hugo Fakenham-Lowe <hugo39@example.com>
To: disputes@bank.example
Date: 12/23/2026
Subject: Disputed charges

Hello,

I am following up on my earlier contact. This is on my credit card.

I can be reached on my phone during the day if anything is unclear. I tried to sort this out myself first but I am getting nowhere. I would rather sort this out by email if possible.

Thanks,
Hugo Fakenham-Lowe

=== Document 5 of 5: Merchant reply, 2026-12-19, Cedarline Streaming ===
From: care@cedarline.example
To: hugo39@example.com
Date: 2026-12-19
Subject: Your request

Dear Hugo Fakenham-Lowe,

Thank you for contacting Cedarline Streaming customer care about your payment of 10.99 USD on 2026-10-04.
After review we can offer a partial refund.
We have agreed to refund $3.00 to your card. Please allow 5 to 10 business days for it to appear.
Any questions, just reply to this email with your order reference.

Order reference: ORD-505914

Kind regards,
Cedarline Streaming Customer Care
```

Gold: `{"code": ["DSP-GS-06"], "transaction_codes": ["DSP-GS-06", "DSP-GS-06"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-06", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-12-24", "notice_timely": "yes", "acknowledge_by": "2027-01-13", "resolve_by": "2027-03-14"}, {"code": "DSP-GS-06", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-12-24", "notice_timely": "yes", "acknowledge_by": "2027-01-13", "resolve_by": "2027-03-14"}]}`

## a-code-r3train-0451 (dispute, layout contacts_first/trans_post, noise forwarded, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Letter, 05/19/2026, Cardholder ===
Esme Notreal
9653 Dummy Terrace
Sampleton OH 00066

05/19/2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

My teenage son used my card without my permission to pay Cedar & Pine Outfitters. I did not authorize it. He has admitted it and I have taken the card back. I cancelled my Cloudnest Storage Plan subscription, but I was still charged: Cloudnest Storage Plan for $39.00 on Apr 4, 2026.

I have not used the account since I cancelled. I cancelled through their website and got a confirmation email.

Cedar & Pine Outfitters refused to give me a refund. This is on my debit card.

I need this money back before my next bill is due. Please let me know what else you need from me.

Sincerely,
Esme Notreal

=== Document 2 of 4: Web dispute form, 05/23/2026, Cardholder ===
Submitted: 05/23/2026
Name: Esme Notreal
Contact phone: (216) 555-0126
What happened: I am chasing this up as I have had no update. This is on my debit card.
Anything else: The best way to reach me is my cell phone, any time after 5pm.

=== Document 3 of 4: Statement extract, 04/13/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Esme Notreal
Card number: XXXX-XXXX-XXXX-3992
Statement date: 04/13/2026
Statement period: 03/14/2026 to 04/13/2026
All amounts in USD.

Trans date | Post date  | Description                 | Amount (USD)
-----------+------------+-----------------------------+-------------
03/15/2026 | 03/15/2026 | FIELDSTONE MARKET SAMPLETON | 215.85      
           |            | OH                          |             
03/16/2026 | 03/16/2026 | SQ *TIDEWATER APPAREL #5218 | 437.86      
           |            | OH                          |             
03/15/2026 | 03/17/2026 | CORNER BASKET GRO SAMPLETON | 63.59       
           |            | OH                          |             
03/15/2026 | 03/17/2026 | SQ *QUILLMARK OFFICE S #700 | 180.03      
           |            | OH                          |             
03/16/2026 | 03/18/2026 | HEARTH AND HARVEST FOODS    | 208.85      
           |            | #3119 OH                    |             
03/16/2026 | 03/18/2026 | HEARTH AND HARVEST FOODS    | 81.00       
           |            | #3119 OH                    |             
03/16/2026 | 03/18/2026 | SQ *QUILLMARK OFFICE S #700 | 418.00      
           |            | OH                          |             
03/18/2026 | 03/18/2026 | PRAIRIE GAS AND GO          | 105.04      
           |            | SAMPLETON OH                |             
03/18/2026 | 03/18/2026 | PRAIRIE GAS AND GO          | 21.96       
           |            | SAMPLETON OH                |             
03/19/2026 | 03/19/2026 | SQ *TIDEWATER APPAREL #5218 | 412.99      
           |            | OH                          |             
03/19/2026 | 03/20/2026 | ROADMARK FUEL SAMPLETON OH  | 43.42       
03/20/2026 | 03/21/2026 | SQ *TIDEWATER APPAREL #5218 | 237.74      
           |            | OH                          |             
03/22/2026 | 03/22/2026 | SQ *TIDEWATER APPAREL #5218 | 380.77      
           |            | OH                          |             
03/21/2026 | 03/23/2026 | CORNER BASKET GRO SAMPLETON | 116.67      
           |            | OH                          |             
03/22/2026 | 03/23/2026 | HEARTH AND HARVEST FOODS    | 118.36      
           |            | #3119 OH                    |             
03/23/2026 | 03/23/2026 | PRAIRIE GAS AND GO          | 98.87       
           |            | SAMPLETON OH                |             
03/23/2026 | 03/23/2026 | SQ *SALTGRASS KITCHEN #4955 | 78.16       
           |            | OH                          |             
03/22/2026 | 03/24/2026 | SQ *SALTGRASS KITCHEN #4955 | 138.74      
           |            | OH                          |             
03/24/2026 | 03/24/2026 | KEYSTONE AUTO INSURANCE     | 112.75      
           |            | 555-0163 OH                 |             
03/24/2026 | 03/24/2026 | SQ *SALTGRASS KITCHEN #4955 | 47.95       
           |            | OH                          |             
03/23/2026 | 03/25/2026 | FIELDSTONE MARKET SAMPLETON | 140.95      
           |            | OH                          |             
03/23/2026 | 03/25/2026 | TST* LANTERN STREET D       | 107.94      
           |            | SAMPLETON OH                |             
03/23/2026 | 03/25/2026 | TST* ORCHARD TABLE          | 92.55       
           |            | SAMPLETON OH                |             
03/25/2026 | 03/26/2026 | TST* LANTERN STREET D       | 50.27       
           |            | SAMPLETON OH                |             
03/27/2026 | 03/27/2026 | PRAIRIE GAS AND GO          | 30.96       
           |            | SAMPLETON OH                |             
03/26/2026 | 03/28/2026 | TST* JUNIPER NOODLE BAR     | 115.30      
           |            | SAMPLETON OH                |             
03/26/2026 | 03/28/2026 | TST* JUNIPER NOODLE BAR     | 226.72      
           |            | SAMPLETON OH                |             
03/27/2026 | 03/28/2026 | COPPERLEAF GRILL SAMPLETON  | 143.25      
           |            | OH                          |             
03/27/2026 | 03/28/2026 | HEARTH AND HARVEST FOODS    | 190.30      
           |            | #3119 OH                    |             
03/27/2026 | 03/29/2026 | HEARTH AND HARVEST FOODS    | 218.45      
           |            | #3119 OH                    |             
03/28/2026 | 03/30/2026 | FIELDSTONE MARKET SAMPLETON | 42.88       
           |            | OH                          |             
03/29/2026 | 03/30/2026 | TST* ORCHARD TABLE          | 221.17      
           |            | SAMPLETON OH                |             
03/30/2026 | 03/31/2026 | TST* LANTERN STREET D       | 158.06      
           |            | SAMPLETON OH                |             
04/02/2026 | 04/02/2026 | ROADMARK FUEL SAMPLETON OH  | 70.87       
04/01/2026 | 04/03/2026 | SQ *HARBORVIEW BISTRO       | 43.90       
           |            | SAMPLETON OH                |             
04/01/2026 | 04/03/2026 | SQ *SALTGRASS KITCHEN #4955 | 97.13       
           |            | OH                          |             
04/02/2026 | 04/03/2026 | HARBORSIDE HOME INSURANCE   | 38.25       
           |            | harborside.example OH       |             
04/02/2026 | 04/03/2026 | HEARTH AND HARVEST FOODS    | 109.62      
           |            | #3119 OH                    |             
04/02/2026 | 04/04/2026 | FIELDSTONE MARKET SAMPLETON | 199.62      
           |            | OH                          |             
04/04/2026 | 04/04/2026 | MARLOW SHOE CO SAMPLETON OH | 310.41      
04/03/2026 | 04/05/2026 | FIELDSTONE MARKET SAMPLETON | 73.08       
           |            | OH                          |             
04/04/2026 | 04/06/2026 | CEDAR AND PINE OUTFITTERS   | 218.09      
           |            | cedar.example OH            |             
04/04/2026 | 04/06/2026 | CLOUDNEST STORAGE PLAN      | 39.00       
           |            | cloudnest.example OH        |             
04/06/2026 | 04/07/2026 | CORNER BASKET GRO SAMPLETON | 152.08      
           |            | OH                          |             
04/06/2026 | 04/07/2026 | ROADMARK FUEL SAMPLETON OH  | 95.64       
04/07/2026 | 04/07/2026 | FIELDSTONE MARKET SAMPLETON | 81.61       
           |            | OH                          |             
04/06/2026 | 04/08/2026 | HEARTH AND HARVEST FOODS    | 195.79      
           |            | #3119 OH                    |             
04/07/2026 | 04/08/2026 | ROADMARK FUEL SAMPLETON OH  | 54.97       
04/08/2026 | 04/08/2026 | SQ *TIDEWATER APPAREL #5218 | 157.99      
           |            | OH                          |             
04/07/2026 | 04/09/2026 | FIELDSTONE MARKET SAMPLETON | 127.26      
           |            | OH                          |             
04/07/2026 | 04/09/2026 | ROADMARK FUEL SAMPLETON OH  | 90.36       
04/07/2026 | 04/09/2026 | TST* JUNIPER NOODLE BAR     | 64.76       
           |            | SAMPLETON OH                |             
04/09/2026 | 04/11/2026 | COPPERLEAF GRILL SAMPLETON  | 162.62      
           |            | OH                          |             
04/13/2026 | 04/13/2026 | PAPER STATEMENT FEE         | 2.00

=== Document 4 of 4: Merchant reply, May 27, 2026, Cardholder email (forwarding Cloudnest Storage Plan) ===
From: Esme Notreal <esme.notreal@example.com>
To: disputes@bank.example
Date: May 27, 2026
Subject: Fwd: dispute

Forwarding the reply I got from them.

---------- Forwarded message ----------
> From: care@cloudnest.example
> To: esme.notreal@example.com
> Date: 05/26/2026
> Subject: Your request
>
> Dear Esme Notreal,
>
> Thank you for contacting Cloudnest Storage Plan customer care about your payment of $39.00 on Apr 4, 2026.
> After review we can offer a partial refund.
> We have agreed to refund $16.00 to your card. It can take up to 10 business days to show on your account.
> Any questions, just reply to this email with your order reference.
>
> Order reference: ORD-131126
>
> Kind regards,
> Cloudnest Storage Plan Customer Care
```

Gold: `{"code": ["DSP-FR-05", "DSP-GS-06"], "transaction_codes": ["DSP-FR-05", "DSP-GS-06"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-05", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-06-12", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-06-03", "resolve_by": "2026-07-03"}, {"code": "DSP-GS-06", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-2150 (mcc, layout three_docs, noise processing_history)

```text
=== Document 1 of 3: Merchant application summary, 2026-06-23, Acquirer onboarding portal ===
Legal name: Synthby Enterprises Inc.
Doing business as (DBA): The Timeshare at Notrealton
Business address: 6649 Trial Parkway, Notrealton, NC
Ownership type: S corporation
Years in business: 24
Principal: Luca Synthby
Phone: (919) 555-0152
Email: info@thetimeshareatnotrealton.example
Description of business: Vacation timeshares.
Average ticket: $1,254.62
Projected annual card volume: $137,000
Sales channels: card present 70%, card not present 30%

Prior processing history (from statements on file):
Month    | Sales count | Volume     | Chargebacks | Refunds
---------+-------------+------------+-------------+--------
Dec 2025 | 6           | $7,210.30  | 0           | 1      
Jan 2026 | 12          | $16,079.74 | 0           | 1      
Feb 2026 | 10          | $10,880.87 | 0           | 1      
Mar 2026 | 6           | $7,941.43  | 0           | 1      
Apr 2026 | 12          | $17,096.77 | 0           | 1      
May 2026 | 6           | $6,938.46  | 0           | 0

=== Document 2 of 3: Website excerpt, 2026-06-04, www.thetimeshareatnotrealton.example ===
Welcome to The Timeshare at Notrealton. We are family-run and have been based in Notrealton since 2002.

Our services:
- Timeshare payments
- Vacation timeshares: $405 and up

Frequently asked questions:
Can I get a quote first? Yes, send us the details and we will come back within one working day.
How far ahead should I book? A week is usually enough; call us for anything urgent.
What payment methods do you accept? All major cards, contactless and bank transfer.

Follow us for seasonal offers.

=== Document 3 of 3: Sample transaction descriptors, 2026-06-23, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                              | Amount   | Entry       
-----------+-----------------------------------------+----------+-------------
2026-05-09 | THE TIMESHARE AT NOTREALT NOTREALTON NC | 968.71   | CNP-ECOM    
2026-05-16 | THE TIMESHARE AT NOTREALT NOTREALTON NC | 1,076.31 | CHIP        
2026-05-16 | THE TIMESHARE AT NOTREALT NOTREALTON NC | 2,316.23 | CTLS        
2026-05-17 | THE TIMESHARE AT NOTREALT NOTREALTON NC | 1,020.58 | CTLS        
2026-05-22 | THE TIMESHARE AT NOTREALT NOTREALTON NC | 793.67   | MAG         
2026-05-31 | THE TIMESHARE AT NOTREALT NOTREALTON NC | 1,493.17 | MAG         
2026-06-07 | THE TIMESHARE AT NOTREALT NOTREALTON NC | 1,401.79 | TOKEN-WALLET
```

Gold: `{"code": ["7012"]}`

## a-code-r3train-2310 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 3: Email, 11/25/2026, Cardholder ===
From: Jory Placeholt <jory13@example.org>
To: disputes@bank.example
Date: 11/25/2026
Subject: Please help - wrong charges

Hello,

I do not recognize the charges from Brightloom Home Goods for $100.94 on 08/28/2026 and Pixelgrove Store on 09/04/2026. My card is still in my wallet; it looks like my card details were used on a website. I had never heard of Brightloom Home Goods and Pixelgrove Store until I saw the charge.

Can you stop the card and issue a new number? The desk chair I ordered from Quillmark Office Supply on 09/01/2026 does not match the listing; it is a different size and color from the listing. I have a similar problem with the filing cabinet from Quillmark Office Supply for $103.27: the material is not what the listing said.

I offered to send it back at my own cost. I have photos of what arrived next to the listing.

I see in-store purchases at Prairie Gas & Go for $58.75 that I did not make. I still have the card; it must have been cloned.

The card has been in my wallet the whole time. A friend said card skimmers were found at fuel stations near me. This is on my debit card.

Thank you for looking into this for me. I am traveling for work next week but can be reached by email. Do I need to do anything else at this point?

Thanks,
Jory Placeholt

=== Document 2 of 3: Email, December 9, 2026, Cardholder ===
From: Jory Placeholt <jory13@example.org>
To: disputes@bank.example
Date: December 9, 2026
Subject: Card charge problem

Hello,

Just following up on the dispute I raised before.

I need this money back before my next bill is due. This has caused me a lot of stress and I would like it resolved. Could someone please get back to me on this, as it is a fair amount of money.

Thanks,
Jory Placeholt

=== Document 3 of 3: Statement extract, 2026-09-24, Card system ===
Statement extract - Debit Mastercard
Cardholder: Jory Placeholt
Card number: XXXX-XXXX-XXXX-4126
Statement date: 2026-09-24
Statement period: 2026-08-25 to 2026-09-24
All amounts in USD.

Trans date | Post date  | Description                                         | Amount (USD)
-----------+------------+-----------------------------------------------------+-------------
2026-08-26 | 2026-08-27 | MARLOW SHOE CO NOTREALTON NC                        | 365.75      
2026-08-27 | 2026-08-28 | HEARTH AND HARVEST NOTREALTON NC                    | 89.20       
2026-08-27 | 2026-08-29 | CEDAR AND PINE OUTFITTERS NOTREALTON NC             | 429.87      
2026-08-27 | 2026-08-29 | ROADMARK FUEL NOTREALTON NC                         | 63.87       
2026-08-28 | 2026-08-30 | ROADMARK FUEL NOTREALTON NC                         | 82.23       
2026-08-30 | 2026-08-30 | TIDEWATER APPAREL NOTREALTON NC                     | 152.33      
2026-08-28 | 2026-08-31 | SP BRIGHTLOOM HOME WWW.BRIGHTLOOM.EXAMPLE           | 100.94      
2026-09-01 | 2026-09-02 | LANTERN STREET D NOTREALTON NC                      | 184.10      
2026-09-01 | 2026-09-02 | MARLOW SHOE CO NOTREALTON NC                        | 360.44      
2026-09-01 | 2026-09-03 | SP QUILLMARK OFFICE SUPPLY quillmark.example NC     | 110.17      
2026-09-02 | 2026-09-03 | LANTERN STREET D NOTREALTON NC                      | 219.50      
2026-09-02 | 2026-09-04 | HEARTH AND HARVEST NOTREALTON NC                    | 160.57      
2026-09-02 | 2026-09-04 | HEARTH AND HARVEST NOTREALTON NC                    | 20.75       
2026-09-03 | 2026-09-04 | ROADMARK FUEL NOTREALTON NC                         | 46.67       
2026-09-05 | 2026-09-05 | JUNIPER NOODLE BAR #5003 NC                         | 219.28      
2026-09-04 | 2026-09-08 | SP PIXELGROVE STORE pixelgrove.example NC           | 502.83      
2026-09-06 | 2026-09-08 | CORNER BASKET GROC #9526 NC                         | 59.98       
2026-09-07 | 2026-09-09 | KEYSTONE AUTO INS WWW.KEYSTONE.EXAMPLE              | 148.90      
2026-09-08 | 2026-09-10 | PAYPAL *CLOUDNEST STORAGE PLAN cloudnest.example NC | 39.00       
2026-09-11 | 2026-09-11 | FERNHILL GARDEN CE NOTREALTON NC                    | 136.77      
2026-09-11 | 2026-09-12 | NORTHWAVE WIRELESS 555-0119 NC                      | 72.50       
2026-09-12 | 2026-09-13 | CEDAR AND PINE OUTFITTERS NOTREALTON NC             | 103.56      
2026-09-12 | 2026-09-14 | FIBERWAVE BROADBAND 555-0149 NC                     | 29.99       
2026-09-12 | 2026-09-14 | MARLOW SHOE CO NOTREALTON NC                        | 252.17      
2026-09-14 | 2026-09-15 | SQ *ORCHARD TABLE CAFE NOTREALTON NC                | 49.63       
2026-09-15 | 2026-09-17 | HEARTH AND HARVEST NOTREALTON NC                    | 170.36      
2026-09-16 | 2026-09-18 | PRAIRIE GAS AND GO NOTREALTON NC                    | 58.75       
2026-09-16 | 2026-09-18 | SP QUILLMARK OFFICE SUPPLY quillmark.example NC     | 103.27      
2026-09-18 | 2026-09-20 | CORNER BASKET GROC #9526 NC                         | 157.25      
2026-09-19 | 2026-09-20 | ROADMARK FUEL NOTREALTON NC                         | 38.37       
2026-09-20 | 2026-09-20 | CEDAR AND PINE OUTFITTERS NOTREALTON NC             | 125.45      
2026-09-19 | 2026-09-21 | JUNIPER NOODLE BAR #5003 NC                         | 210.50      
2026-09-21 | 2026-09-21 | FERNHILL GARDEN CE NOTREALTON NC                    | 208.79      
2026-09-21 | 2026-09-22 | FIELDSTONE MARKET #8143 NC                          | 118.83      
2026-09-24 | 2026-09-24 | MONTHLY MAINTENANCE FEE                             | 5.00
```

Gold: `{"code": ["DSP-FR-01", "DSP-GS-03", "DSP-FR-03"], "transaction_codes": ["DSP-FR-01", "DSP-GS-03", "DSP-FR-01", "DSP-FR-03", "DSP-GS-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-11-23", "notice_timely": "no", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-12-10", "resolve_by": "2027-01-09"}, {"code": "DSP-GS-03", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-11-23", "notice_timely": "no", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-12-10", "resolve_by": "2027-01-09"}, {"code": "DSP-FR-03", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-11-23", "notice_timely": "no", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-12-10", "resolve_by": "2027-02-23"}, {"code": "DSP-GS-03", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-1305 (dispute, layout contacts_first/posted_only, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Web dispute form, 2026-03-04, Cardholder ===
Submitted: 03/04/2026
Name: Luca Exampleton
Contact phone: (919) 555-0116
What happened: There are two identical charges from Fernhill Garden Center for $247.92 on Feb 1, 2026, but I only paid once. The later one should not be there. I ordered it online. The second one posted shortly after the first. I contacted Fernhill Garden Center about this and they never replied.
Anything else: Could someone please get back to me on this, as it is a fair amount of money.

=== Document 2 of 4: Branch visit note, 2026-03-18, Branch ===
BRANCH VISIT NOTE, 03/18/2026, banker Grace L.
Walk-in: Luca Exampleton wants to dispute charges on their card.
Customer says: Following up as promised.
Customer says: This is on my credit card.
ID checked. Customer given dispute leaflet.

=== Document 3 of 4: Statement extract, 02/14/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Luca Exampleton
Card number: XXXX-XXXX-XXXX-1368
Statement date: 02/14/2026
Statement period: 01/15/2026 to 02/14/2026
All amounts in USD.

Posted     | Description                 | Amount (USD)
-----------+-----------------------------+-------------
01/16/2026 | ROADMARK FUEL NOTREALTON NC | 67.49       
01/17/2026 | ROADMARK FUEL NOTREALTON NC | 77.36       
01/17/2026 | FIELDSTONE MARKET           | 207.08      
           | NOTREALTON NC               |             
01/19/2026 | SQ *SALTGRASS KITCHEN       | 153.42      
           | NOTREALTON NC               |             
01/19/2026 | ROADMARK FUEL NOTREALTON NC | 21.43       
01/20/2026 | COPPERLEAF GRILL #4418 NC   | 228.57      
01/20/2026 | QUILLMARK OFFICE SUPPLY     | 260.11      
           | NOTREALTON NC               |             
01/21/2026 | CORNER BASKET GROCERY       | 44.27       
           | NOTREALTON NC               |             
01/21/2026 | KEYSTONE AUTO I 555-0126 NC | 112.75      
01/22/2026 | PAYMENT - THANK YOU         | 296.47 CR   
01/23/2026 | BRIGHTLOOM HOME GOODS       | 84.68       
           | NOTREALTON NC               |             
01/23/2026 | PRAIRIE GAS AND GO          | 109.36      
           | NOTREALTON NC               |             
01/24/2026 | PRAIRIE GAS AND GO          | 77.89       
           | NOTREALTON NC               |             
01/26/2026 | FIELDSTONE MARKET           | 185.12      
           | NOTREALTON NC               |             
01/27/2026 | NORTHWAVE WIREL             | 50.00       
           | WWW.NORTHWAVE.EXAMPLE       |             
01/28/2026 | TIDEWATER APPAREL           | 288.41      
           | NOTREALTON NC               |             
01/28/2026 | HEARTH AND HARVEST FOODS    | 150.23      
           | #7136 NC                    |             
01/30/2026 | CORNER BASKET GROCERY       | 56.58       
           | NOTREALTON NC               |             
01/31/2026 | FIELDSTONE MARKET           | 178.55      
           | NOTREALTON NC               |             
01/31/2026 | PRAIRIE GAS AND GO          | 54.80       
           | NOTREALTON NC               |             
02/02/2026 | PAYPAL *FERNHILL GARDEN     | 247.92      
           | CENTER WWW.FERNHILL.EXAMPLE |             
02/03/2026 | PAYPAL *FERNHILL GARDEN     | 247.92      
           | CENTER WWW.FERNHILL.EXAMPLE |             
02/03/2026 | SQ *SALTGRASS KITCHEN       | 195.20      
           | NOTREALTON NC               |             
02/04/2026 | CORNER BASKET GROCERY       | 210.32      
           | NOTREALTON NC               |             
02/04/2026 | CORNER BASKET GROCERY       | 172.37      
           | NOTREALTON NC               |             
02/05/2026 | ROADMARK FUEL NOTREALTON NC | 21.67       
02/05/2026 | ROADMARK FUEL NOTREALTON NC | 55.57       
02/08/2026 | CORNER BASKET GROCERY       | 133.31      
           | NOTREALTON NC               |             
02/10/2026 | CORNER BASKET GROCERY       | 212.44      
           | NOTREALTON NC               |             
02/10/2026 | PRAIRIE GAS AND GO          | 34.49       
           | NOTREALTON NC               |             
02/10/2026 | PRAIRIE GAS AND GO          | 28.69       
           | NOTREALTON NC               |             
02/10/2026 | CORNER BASKET GROCERY       | 98.13       
           | NOTREALTON NC               |             
02/12/2026 | FIELDSTONE MARKET           | 53.32       
           | NOTREALTON NC               |             
02/12/2026 | SQ *MARLOW SHOE CO          | 185.05      
           | NOTREALTON NC               |

=== Document 4 of 4: Bank acknowledgement letter, 03/06/2026, First Example Bank ===
Dear Luca Exampleton,

We have received your dispute and are looking into it.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-AP-01"], "transaction_codes": ["DSP-AP-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-04-15", "notice_timely": "yes", "acknowledge_by": "2026-04-03", "resolve_by": "2026-06-02"}]}`

## a-code-r3train-1894 (settlement_break, layout screen, noise none)

```text
=== Document 1 of 3: Settlement instruction summary, 2026-06-30, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE.................. INS10754984
INSTRUCTION STATUS............. LIVE - AWAITING SETTLEMENT
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ Deliver vs payment (DVP)
ISIN........................... ZZTWB9OJAM70
SECURITY....................... TEMPLEBY UTILITIES CL A
QUANTITY....................... 39,000 UNITS
SETTLEMENT AMOUNT.............. 14,754,480.00
CURRENCY....................... USD
TRADE DATE..................... 2026-06-29
INTENDED SETTLEMENT DATE....... 2026-06-30
SAFEKEEPING ACCOUNT............ SAFE-10711494
COUNTERPARTY RECEIVING AGENT... JYWRZZV3XXX
PLACE OF SETTLEMENT (PSET)..... CSDUZZN2XXX
FRONT OFFICE TRADE ID.......... TRD-3153607
BOOK........................... CLIENT-SEG-07
INSTRUCTION ENTERED BY......... WW41
MATCHING....................... Required (CSD matching)

=== Document 2 of 3: MT548-style status advice, 2026-06-30, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-06-30 03:48:08 UTC
{1:F01MOOUZZL0XXXX0000000000}{2:O548OMKEZZF6XXXXN}{4:
:16R:GENL
:20C::SEME//CST1547549672
:23G:INST
:98C::PREP//20260630034507
:16R:LINK
:20C::RELA//INS10754984
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZTWB9OJAM70
:36B::SETT//UNIT/39000,
:98A::SETT//20260630
:16S:SETTRAN
-}

=== Document 3 of 3: MT548-style status advice, 2026-06-30, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-06-30 07:07:09 UTC
{1:F01MOOUZZL0XXXX0000000000}{2:O548OMKEZZF6XXXXN}{4:
:16R:GENL
:20C::SEME//CST1965873058
:23G:INST
:98C::PREP//20260630070438
:16R:LINK
:20C::RELA//INS10754984
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//SAFE
:16S:REAS
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//DUPLICATE OF AN EARLIER INSTRUCTION FOR THE SAME TRADE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZTWB9OJAM70
:36B::SETT//UNIT/39000,
:98A::SETT//20260630
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-SSI-04", "SBR-OPS-03"]}`

## a-code-r3train-1368 (settlement_break, layout table, noise out_of_order)

```text
=== Document 1 of 5: Settlement instruction summary, 2026-08-31, Settlement system export ===
Field                        | Value
-----------------------------+----------------------------
Our reference                | SI98112399
Instruction status           | SENT
Executing broker             | Sampleton Brokers
Settlement type              | Deliver vs payment (DVP)
ISIN                         | ZZ74K1OY3141
Security                     | DEMOWORTH RETAIL 1.75% 2035
Quantity                     | 17,990,000 FAMT
Settlement amount            | 19,343,720.55
Currency                     | EUR
Trade date                   | 31.08.2026
Intended settlement date     | 02.09.2026
Counterparty receiving agent | EGPHZZX8
Place of settlement (PSET)   | CSDEZZD2
Front office trade ID        | FO-7052560
Book                         | MULTI-ASSET-03
Instruction entered by       | LH27
Matching                     | Required (CSD matching)

=== Document 2 of 5: sese.024-style status advice, 2026-08-31, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC5235922837</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-31T21:02:05Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI98112399</AcctOwnrTxId><AcctSvcrTxId>GC5235922837</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ74K1OY3141</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>17990000</FaceAmt></SttlmQty>
   <SttlmDt>2026-09-02</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 5: sese.024-style status advice, 2026-08-31, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC6434746207</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-31T22:55:46Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI98112399</AcctOwnrTxId><AcctSvcrTxId>GC5235922837</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ74K1OY3141</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>17990000</FaceAmt></SttlmQty>
   <SttlmDt>2026-09-02</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: sese.024-style status advice, 2026-08-31, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC4593749626</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-31T16:43:09Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI98112399</AcctOwnrTxId><AcctSvcrTxId>GC5235922837</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ74K1OY3141</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>17990000</FaceAmt></SttlmQty>
   <SttlmDt>2026-09-02</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: Desk chat, 2026-08-31, Settlements desk chat ===
[23:04] Femi Fakenham-Lowe: who owns SI98112399? came in on the overnight file
[23:11] Femi Fakenham-Lowe: status just updated, the safekeeping account on one side is wrong
[23:19] Arlo Templeby: sent an SSI request to Sampleton Brokers's ops team
[23:21] Arlo Templeby: thanks, I'll put a note on the break
```

Gold: `{"code": ["SBR-SSI-04"]}`

## a-code-r3train-1346 (dispute, layout contacts_first/post_trans_ref, noise correction, forwarded, mixed_date_formats, superseded_document)

```text
=== Document 1 of 5: Web dispute form, May 24, 2026, Cardholder ===
Submitted: 2026-05-24
Name: Pia Mockridge
Contact phone: (719) 555-0171
What happened: The goods from Tidewater Apparel for $40.75 on March 29, 2026 are fake copies, not the genuine branded items I paid for. The logos are printed on, not sewn like the real ones. There is a charge from Bayside Suites Hotel on April 18, 2026 that I did not make. Nobody else has the card, so these must be online orders. I can only think the number was taken in a data breach. The only places I use this card online are a couple of stores I know. I only noticed when I went through my statement. The pair of boots from Marlow Shoe Co for $189.21 is not what the listing described: it is a different size and color from the listing. I offered to send it back at my own cost.
Anything else: Thank you for looking into this for me.

=== Document 2 of 5: Email, May 28, 2026, Cardholder ===
From: Pia Mockridge <pia.mockridge@example.com>
To: disputes@bank.example
Date: May 28, 2026
Subject: Disputed charges

Hello,

I am following up on my earlier contact. Correction to my earlier message: the Tidewater Apparel charge is 39.75 USD, not 40.75 USD. This is on my credit card.

Do I need to do anything else at this point? Can you confirm you have received this and tell me what happens next? How long does this usually take? I am happy to answer any questions, just let me know.

Thanks,
Pia Mockridge

=== Document 3 of 5: Statement extract, 04/27/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Pia Mockridge
Card number: XXXX-XXXX-XXXX-6897
Statement date: 04/27/2026
Statement period: 03/28/2026 to 04/27/2026
All amounts in USD.

Posted     | Trans      | Reference  | Description                                      | Amount (USD)
-----------+------------+------------+--------------------------------------------------+-------------
03/30/2026 | 03/29/2026 | 6515557071 | SP TIDEWATER APPAREL 555-0127 CO                 | 39.75       
03/30/2026 | 03/30/2026 | 4476781989 | SQ *BRIGHTLOOM HOME #205 CO                      | 81.90       
04/04/2026 | 04/02/2026 | 3435178723 | PRAIRIE GAS AND #7669 CO                         | 50.78       
04/04/2026 | 04/03/2026 | 3724387122 | FIELDSTONE MARKET PLACEHOLDER SPRINGS CO         | 53.14       
04/06/2026 | 04/04/2026 | 7347565281 | CORNER BASKET GRO PLACEHOLDER CO                 | 197.02      
04/06/2026 | 04/04/2026 | 6206499065 | HEARTH AND HARVES PLACEHOLDER CO                 | 138.03      
04/06/2026 | 04/05/2026 | 9331254823 | CORNER BASKET GRO PLACEHOLDER CO                 | 147.89      
04/06/2026 | 04/06/2026 | 3739927949 | COPPERLEAF GRILL #7375 CO                        | 54.00       
04/06/2026 | 04/06/2026 | 2279320726 | HEARTH AND HARVES PLACEHOLDER CO                 | 79.47       
04/07/2026 | 04/05/2026 | 3267994334 | HEARTH AND HARVES PLACEHOLDER CO                 | 98.46       
04/07/2026 | 04/06/2026 | 2280916747 | ROADMARK FUEL PLACEHOLDER CO                     | 87.48       
04/08/2026 | 04/07/2026 | 7870748462 | HEARTH AND HARVES PLACEHOLDER CO                 | 182.35      
04/08/2026 | 04/08/2026 | 8921038273 | PRAIRIE GAS AND #7669 CO                         | 98.35       
04/08/2026 | 04/08/2026 | 7506040668 | SQ *FERNHILL GARDEN PLACEHOLDER CO               | 60.65       
04/09/2026 | 04/07/2026 | 3555498238 | FIELDSTONE MARKET PLACEHOLDER SPRINGS CO         | 98.81       
04/09/2026 | 04/09/2026 | 2422233476 | FIELDSTONE MARKET PLACEHOLDER SPRINGS CO         | 31.29       
04/09/2026 | 04/09/2026 | 7540500044 | NORTHWAVE WIRELESS WWW.NORTHWAVE.EXAMPLE         | 40.00       
04/09/2026 | 04/09/2026 | 6085167508 | PRAIRIE GAS AND #7669 CO                         | 41.67       
04/10/2026 | 04/10/2026 | 5622195276 | CEDAR AND PINE OUTFITTERS PLACEHOLDER SPRINGS CO | 302.44      
04/10/2026 | 04/10/2026 | 9945567441 | PAYMENT - THANK YOU                              | 247.16 CR   
04/10/2026 | 04/10/2026 | 2496371324 | ROADMARK FUEL PLACEHOLDER CO                     | 101.52      
04/11/2026 | 04/09/2026 | 4558365100 | PRAIRIE GAS AND #7669 CO                         | 67.52       
04/12/2026 | 04/11/2026 | 4156577918 | CORNER BASKET GRO PLACEHOLDER CO                 | 203.64      
04/13/2026 | 04/13/2026 | 2659621890 | FIELDSTONE MARKET PLACEHOLDER SPRINGS CO         | 94.23       
04/13/2026 | 04/13/2026 | 6863811758 | HEARTH AND HARVES PLACEHOLDER CO                 | 219.97      
04/14/2026 | 04/12/2026 | 9998920580 | CEDAR AND PINE OUTFITTERS PLACEHOLDER SPRINGS CO | 97.55       
04/14/2026 | 04/13/2026 | 2514259491 | TST* JUNIPER NOODLE BAR #7640 CO                 | 140.86      
04/16/2026 | 04/15/2026 | 6651455471 | ORCHARD TABLE CAF PLACEHOLDER SPRINGS CO         | 53.41       
04/16/2026 | 04/15/2026 | 9003048709 | TST* JUNIPER NOODLE BAR #7640 CO                 | 106.63      
04/17/2026 | 04/16/2026 | 5969066185 | FIBERWAVE BROADBAND 555-0111 CO                  | 54.99       
04/18/2026 | 04/16/2026 | 2364679589 | QUILLMARK OFFICE SUPPLY #336 CO                  | 290.60      
04/18/2026 | 04/18/2026 | 3298895670 | HARBORVIEW BISTRO PLACEHOLDER SPRINGS CO         | 170.68      
04/18/2026 | 04/18/2026 | 7561312569 | QUILLMARK OFFICE SUPPLY #336 CO                  | 336.57      
04/19/2026 | 04/17/2026 | 1294105370 | FIELDSTONE MARKET PLACEHOLDER SPRINGS CO         | 140.03      
04/20/2026 | 04/18/2026 | 1806862378 | TST* JUNIPER NOODLE BAR #7640 CO                 | 71.30       
04/20/2026 | 04/18/2026 | 8121484904 | BAYSIDE SUITES HOTEL bayside.example CO          | 415.30      
04/20/2026 | 04/18/2026 | 7253416877 | MARLOW SHOE CO marlow.example CO                 | 189.21      
04/20/2026 | 04/19/2026 | 8095544586 | COPPERLEAF GRILL #7375 CO                        | 50.78       
04/20/2026 | 04/20/2026 | 1166924537 | ORCHARD TABLE CAF PLACEHOLDER SPRINGS CO         | 18.49       
04/20/2026 | 04/20/2026 | 8848650359 | PRAIRIE GAS AND #7669 CO                         | 97.33       
04/22/2026 | 04/20/2026 | 9684897604 | FIELDSTONE MARKET PLACEHOLDER SPRINGS CO         | 80.12       
04/24/2026 | 04/22/2026 | 4243099423 | ROADMARK FUEL PLACEHOLDER CO                     | 90.50       
04/24/2026 | 04/23/2026 | 1427963418 | CORNER BASKET GRO PLACEHOLDER CO                 | 191.60      
04/25/2026 | 04/23/2026 | 1871242007 | FIELDSTONE MARKET PLACEHOLDER SPRINGS CO         | 36.63

=== Document 4 of 5: Merchant reply, May 30, 2026, Tidewater Apparel ===
From: care@tidewater.example
To: pia.mockridge@example.com
Date: May 30, 2026
Subject: Your request

Dear Pia Mockridge,

Thank you for contacting Tidewater Apparel customer care about your payment of $39.75 on Mar 29, 2026.
After review, we are unable to offer a refund for this purchase.
Our records show the order was processed in line with the terms you accepted at checkout.
Any questions, just reply to this email with your order reference.

Order reference: ORD-558192

Kind regards,
Tidewater Apparel Customer Care

=== Document 5 of 5: Merchant reply, June 2, 2026, Cardholder email (forwarding Tidewater Apparel) ===
From: Pia Mockridge <pia.mockridge@example.com>
To: disputes@bank.example
Date: June 2, 2026
Subject: Fwd: dispute

Their answer is below.

---------- Forwarded message ----------
> From: care@tidewater.example
> To: pia.mockridge@example.com
> Date: Jun 1, 2026
> Subject: Your request
>
> Dear Pia Mockridge,
>
> Thank you for contacting Tidewater Apparel customer care about your payment of $39.75 on Mar 29, 2026.
> This email replaces our message of 05/30/2026.
> We have looked into this and agree that a refund is due.
> We have agreed to refund $39.75 to your card. Your card issuer may take a few days to post it.
> If you have any further questions, reply to this email and keep the order reference in the subject line.
>
> Order reference: ORD-558192
>
> Kind regards,
> Tidewater Apparel Customer Care
```

Gold: `{"code": ["DSP-FR-01", "DSP-GS-04", "DSP-GS-03"], "transaction_codes": ["DSP-GS-04", "DSP-FR-01", "DSP-GS-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-04", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-06-26", "notice_timely": "yes", "acknowledge_by": "2026-06-23", "resolve_by": "2026-08-22"}, {"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-06-26", "notice_timely": "yes", "acknowledge_by": "2026-06-23", "resolve_by": "2026-08-22"}, {"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-06-26", "notice_timely": "yes", "acknowledge_by": "2026-06-23", "resolve_by": "2026-08-22"}]}`
