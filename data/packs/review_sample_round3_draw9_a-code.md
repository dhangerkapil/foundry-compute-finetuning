# Review sample, round 3 (generator 1.7.1)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 9. Verdicts are in data/REVIEW.md.

## a-code-r3train-0089 (dispute, layout contacts_first/post_trans_ref, noise mixed_date_formats)

```text
=== Document 1 of 5: Branch visit note, March 3, 2026, Branch ===
BRANCH VISIT NOTE, 2026-03-03, banker Elena V.
Walk-in: Hana Proxley wants to dispute charges on their card.
Customer says: My bag was stolen with my wallet in it, and the card was then used in stores: Corner Basket Grocery for $194.32 and Prairie Gas & Go.
Customer says: I did not make any of these purchases.
Customer says: I reported the theft to the police and have a crime reference.
Account opened 01/23/2022.
Case reference CS-2026202-896 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 5: Call note, March 8, 2026, Contact center ===
CALL NOTE | agent: Elena V. | caller: Hana Proxley | 2026-03-08
- Caller verified via security questions as Hana Proxley.
- Caller states: my bag was stolen with my wallet in it, and the card was then used in stores: Circuitry Outlet for 568.69 USD on 03/01/2026.
- I did not make this purchase.
- Please cancel the card if that has not happened already.
- I need to add to my dispute.
- Advised caller of the dispute process and that we may contact the merchant.
- Call duration 21 min. Wrap code: DISPUTE-INTAKE.

=== Document 3 of 5: Statement extract, 2026-03-15, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Hana Proxley
Account reference: 12276820
Closing date: 2026-03-15
Statement period: 2026-02-13 to 2026-03-15
All amounts in USD.

Posted     | Trans      | Reference  | Description                              | Amount (USD)
-----------+------------+------------+------------------------------------------+-------------
2026-02-15 | 2026-02-14 | 7560617136 | CEDAR AND PINE OUTFITTERS DEMO FALLS MN  | 251.66      
2026-02-16 | 2026-02-16 | 6724227376 | PAYMENT - THANK YOU                      | 488.12 CR   
2026-02-17 | 2026-02-16 | 6227006776 | FIELDSTONE MARKE #4827 MN                | 171.70      
2026-02-17 | 2026-02-17 | 6075026274 | ROADMARK FUEL DEMO FALLS MN              | 101.05      
2026-02-18 | 2026-02-16 | 2246487384 | MARLOW SHOE CO DEMO FALLS MN             | 206.32      
2026-02-18 | 2026-02-18 | 4757541243 | QUILLMARK OFFICE DEMO FALLS MN           | 325.01      
2026-02-19 | 2026-02-19 | 3373551900 | HEARTH AND HARV #6363 MN                 | 137.43      
2026-02-19 | 2026-02-19 | 3056064829 | MARLOW SHOE CO DEMO FALLS MN             | 414.99      
2026-02-19 | 2026-02-19 | 1386952657 | ROADMARK FUEL DEMO FALLS MN              | 55.39       
2026-02-20 | 2026-02-18 | 1896352147 | FIELDSTONE MARKE #4827 MN                | 178.05      
2026-02-20 | 2026-02-18 | 4247125085 | HEARTH AND HARV #6363 MN                 | 49.39       
2026-02-20 | 2026-02-18 | 6554119000 | ROADMARK FUEL DEMO FALLS MN              | 76.37       
2026-02-20 | 2026-02-18 | 3030085651 | ROADMARK FUEL DEMO FALLS MN              | 65.45       
2026-02-20 | 2026-02-18 | 2443070436 | TST* HARBORVIEW BISTRO DEMO FALLS MN     | 176.42      
2026-02-20 | 2026-02-19 | 2359183461 | FIELDSTONE MARKE #4827 MN                | 194.30      
2026-02-20 | 2026-02-20 | 8459317262 | ROADMARK FUEL DEMO FALLS MN              | 33.23       
2026-02-20 | 2026-02-20 | 4454398358 | ROADMARK FUEL DEMO FALLS MN              | 29.75       
2026-02-21 | 2026-02-21 | 1370605982 | SQ *BRIGHTLOOM HOME GOODS DEMO FALLS MN  | 292.52      
2026-02-23 | 2026-02-21 | 6696845933 | FIELDSTONE MARKE #4827 MN                | 150.77      
2026-02-23 | 2026-02-21 | 6915879617 | SQ *JUNIPER NOODLE BAR DEMO FALLS MN     | 50.21       
2026-02-23 | 2026-02-23 | 5911630752 | ORCHARD TABLE CAFE DEMO FALLS MN         | 90.93       
2026-02-25 | 2026-02-25 | 1942327479 | ROADMARK FUEL DEMO FALLS MN              | 95.66       
2026-02-27 | 2026-02-25 | 6734931505 | FIELDSTONE MARKE #4827 MN                | 128.88      
2026-02-27 | 2026-02-25 | 1159301696 | SQ *FERNHILL GARDEN CENTER #2081 MN      | 161.57      
2026-03-02 | 2026-02-27 | 6605385480 | CORNER BASKET GROCERY DEMO FALLS MN      | 194.32      
2026-03-02 | 2026-02-28 | 1425098607 | BRIGHTCELL MOBIL brightcell.example MN   | 45.00       
2026-03-02 | 2026-02-28 | 2363446588 | PRAIRIE GAS AND GO DEMO FALLS MN         | 77.08       
2026-03-02 | 2026-03-01 | 6671276972 | CIRCUITRY OUTLET DEMO FALLS MN           | 568.69      
2026-03-05 | 2026-03-05 | 6054718890 | LATE PAYMENT FEE                         | 41.00       
2026-03-07 | 2026-03-07 | 8338210719 | FIBERWAVE BROADBAND fiberwave.example MN | 54.99       
2026-03-12 | 2026-03-11 | 8587894724 | KETTLEBELL ONLI WWW.KETTLEBELL.EXAMPLE   | 14.99

=== Document 4 of 5: Bank letter, 03/06/2026, First Example Bank ===
Dear Hana Proxley,

We have received your dispute and are investigating it.
Your case reference is CS-2026202-896.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank

=== Document 5 of 5: Card status screen, 2026-03-05, Attachment ===
Card XXXX-XXXX-XXXX-4833 status: BLOCKED
Block reason: suspected fraud
Blocked on: March 3, 2026
Replacement card ordered.
```

Gold: `{"code": ["DSP-FR-02"], "transaction_codes": ["DSP-FR-02", "DSP-FR-02", "DSP-FR-02"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-05-14", "notice_timely": "yes", "acknowledge_by": "2026-04-02", "resolve_by": "2026-06-01"}, {"code": "DSP-FR-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-05-14", "notice_timely": "yes", "acknowledge_by": "2026-04-02", "resolve_by": "2026-06-01"}, {"code": "DSP-FR-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-05-14", "notice_timely": "yes", "acknowledge_by": "2026-04-02", "resolve_by": "2026-06-01"}]}`

## a-code-r3train-1102 (dispute, layout contacts_first/post_trans_ref, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 5: Call note, April 24, 2026, Contact center ===
CALL NOTE | agent: Priya S. | caller: Nia Demoworth | 2026-04-24
- Caller verified via security questions as Nia Demoworth.
- Caller states: I do not recognize the charge from Voltmere Tech on Jan 5, 2026.
- Nobody else has the card, so these must be online orders. I can only think the number was taken in a data breach.
- I had never heard of Voltmere Tech until I saw the charge.
- I already phoned you about this on Apr 15, 2026 but nothing has happened.
- Case reference CS-2026311-109 given to the customer.
- Explained provisional credit process. Caller understood.
- Call duration 8 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 5: Web dispute form, Apr 30, 2026, Cardholder ===
Submitted: April 30, 2026
Name: Nia Demoworth
Contact phone: (217) 555-0104
What happened: I am following up on my earlier contact.
Anything else: Could someone please get back to me on this, as it is a fair amount of money.

=== Document 3 of 5: Secure app message, May 11, 2026, Cardholder ===
Secure message from Nia Demoworth via mobile app, 2026-05-11
Topic: Dispute a transaction

I am following up because the charge is still on my account. I would appreciate it if someone could look into this quickly.

=== Document 4 of 5: Statement extract, 02/03/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Nia Demoworth
Card number: XXXX-XXXX-XXXX-2131
Statement date: 02/03/2026
Statement period: 01/03/2026 to 02/03/2026
All amounts in USD.

Posted     | Trans      | Reference  | Description                  | Amount (USD)
-----------+------------+------------+------------------------------+-------------
01/04/2026 | 01/04/2026 | 2177542022 | CORNER BASKET GRO #1043 IL   | 198.09      
01/05/2026 | 01/04/2026 | 3583337598 | HEARTH AND HARVEST FOODS     | 18.88       
           |            |            | #9594 IL                     |             
01/05/2026 | 01/04/2026 | 1903758584 | PRAIRIE GAS AND GO           | 97.23       
           |            |            | SYNTHFIELD IL                |             
01/06/2026 | 01/05/2026 | 5331013478 | SQ *SALTGRASS KITCHEN        | 198.45      
           |            |            | SYNTHFIELD IL                |             
01/07/2026 | 01/05/2026 | 7239681307 | ROADMARK FUEL SYNTHFIELD IL  | 81.54       
01/07/2026 | 01/06/2026 | 8973153185 | SQ *SALTGRASS KITCHEN        | 93.21       
           |            |            | SYNTHFIELD IL                |             
01/08/2026 | 01/05/2026 | 5833267638 | VOLTMERE TECH                | 559.15      
           |            |            | voltmere.example IL          |             
01/08/2026 | 01/06/2026 | 9669179643 | PRAIRIE GAS AND GO           | 41.65       
           |            |            | SYNTHFIELD IL                |             
01/08/2026 | 01/08/2026 | 2192570423 | CORNER BASKET GRO #1043 IL   | 44.05       
01/09/2026 | 01/07/2026 | 6174886749 | FIBERWAVE BROADB 555-0162 IL | 54.99       
01/09/2026 | 01/08/2026 | 7080382280 | TST* LANTERN STREET DINER    | 105.07      
           |            |            | #5771 IL                     |             
01/09/2026 | 01/09/2026 | 5159086838 | FIELDSTONE MARK #9721 IL     | 190.83      
01/10/2026 | 01/10/2026 | 2320225142 | FIELDSTONE MARK #9721 IL     | 160.42      
01/10/2026 | 01/10/2026 | 8776462117 | PAYMENT - THANK YOU          | 1,326.01 CR 
01/11/2026 | 01/09/2026 | 3199337380 | SQ *SALTGRASS KITCHEN        | 180.83      
           |            |            | SYNTHFIELD IL                |             
01/11/2026 | 01/11/2026 | 8965193980 | PRAIRIE GAS AND GO           | 80.49       
           |            |            | SYNTHFIELD IL                |             
01/12/2026 | 01/11/2026 | 4407993408 | ORCHARD TABLE C #3471 IL     | 121.68      
01/13/2026 | 01/11/2026 | 5570948659 | CORNER BASKET GRO #1043 IL   | 151.97      
01/13/2026 | 01/12/2026 | 7423457064 | HEARTH AND HARVEST FOODS     | 95.05       
           |            |            | #9594 IL                     |             
01/13/2026 | 01/13/2026 | 5822167596 | PRAIRIE GAS AND GO           | 101.42      
           |            |            | SYNTHFIELD IL                |             
01/14/2026 | 01/12/2026 | 6964746508 | FIELDSTONE MARK #9721 IL     | 192.01      
01/14/2026 | 01/12/2026 | 4853146139 | HEARTH AND HARVEST FOODS     | 138.55      
           |            |            | #9594 IL                     |             
01/14/2026 | 01/13/2026 | 1793556346 | HEARTH AND HARVEST FOODS     | 157.72      
           |            |            | #9594 IL                     |             
01/14/2026 | 01/14/2026 | 3468441947 | HEARTH AND HARVEST FOODS     | 185.36      
           |            |            | #9594 IL                     |             
01/15/2026 | 01/13/2026 | 1338367370 | TIDEWATER APPAR SYNTHFIELD   | 122.98      
           |            |            | IL                           |             
01/15/2026 | 01/15/2026 | 7191252812 | PRAIRIE GAS AND GO           | 42.49       
           |            |            | SYNTHFIELD IL                |             
01/15/2026 | 01/15/2026 | 9914271580 | PRAIRIE GAS AND GO           | 100.75      
           |            |            | SYNTHFIELD IL                |             
01/17/2026 | 01/15/2026 | 2628196827 | ROADMARK FUEL SYNTHFIELD IL  | 73.37       
01/17/2026 | 01/17/2026 | 5039511973 | ORCHARD TABLE C #3471 IL     | 171.00      
01/18/2026 | 01/16/2026 | 5347734271 | COPPERLEAF GRILL #4067 IL    | 47.96       
01/18/2026 | 01/18/2026 | 8031021148 | SQ *CEDAR AND PINE OU        | 225.21      
           |            |            | SYNTHFIELD IL                |             
01/19/2026 | 01/17/2026 | 5784764853 | SQ *SALTGRASS KITCHEN        | 42.98       
           |            |            | SYNTHFIELD IL                |             
01/19/2026 | 01/18/2026 | 2714538712 | HEARTH AND HARVEST FOODS     | 119.52      
           |            |            | #9594 IL                     |             
01/19/2026 | 01/19/2026 | 7864050239 | PAYPAL *PINECREST FITN       | 22.99       
           |            |            | 555-0164 IL                  |             
01/20/2026 | 01/18/2026 | 8598941292 | SQ *SALTGRASS KITCHEN        | 38.35       
           |            |            | SYNTHFIELD IL                |             
01/21/2026 | 01/21/2026 | 8013106188 | NORTHWAVE WIRELESS           | 72.50       
           |            |            | northwave.example IL         |             
01/22/2026 | 01/20/2026 | 9835892082 | HEARTH AND HARVEST FOODS     | 147.76      
           |            |            | #9594 IL                     |             
01/24/2026 | 01/22/2026 | 5142799256 | BRIGHTCELL MOBILE            | 35.00       
           |            |            | brightcell.example IL        |             
01/24/2026 | 01/22/2026 | 2333110751 | HEARTH AND HARVEST FOODS     | 123.83      
           |            |            | #9594 IL                     |             
01/25/2026 | 01/23/2026 | 9795703311 | CORNER BASKET GRO #1043 IL   | 212.86      
01/25/2026 | 01/23/2026 | 3526865793 | ORCHARD TABLE C #3471 IL     | 103.42      
01/25/2026 | 01/24/2026 | 3532573644 | FIELDSTONE MARK #9721 IL     | 48.10       
01/25/2026 | 01/25/2026 | 4168507840 | SQ *MARLOW SHOE CO           | 282.27      
           |            |            | SYNTHFIELD IL                |             
01/28/2026 | 01/26/2026 | 2160859037 | SQ *MARLOW SHOE CO           | 440.93      
           |            |            | SYNTHFIELD IL                |             
01/28/2026 | 01/27/2026 | 6745546180 | FIELDSTONE MARK #9721 IL     | 201.40      
01/28/2026 | 01/28/2026 | 7865827848 | CORNER BASKET GRO #1043 IL   | 174.18      
01/28/2026 | 01/28/2026 | 1244156768 | HEARTH AND HARVEST FOODS     | 114.62      
           |            |            | #9594 IL                     |             
01/28/2026 | 01/28/2026 | 2646829581 | SQ *SALTGRASS KITCHEN        | 85.56       
           |            |            | SYNTHFIELD IL                |             
01/29/2026 | 01/28/2026 | 7081257815 | HEARTH AND HARVEST FOODS     | 186.63      
           |            |            | #9594 IL                     |             
01/29/2026 | 01/28/2026 | 8671199224 | HEARTH AND HARVEST FOODS     | 199.36      
           |            |            | #9594 IL                     |             
01/29/2026 | 01/29/2026 | 3882237240 | SQ *HARBORVIEW BISTRO        | 224.56      
           |            |            | SYNTHFIELD IL                |             
01/30/2026 | 01/28/2026 | 9690744399 | FIELDSTONE MARK #9721 IL     | 19.01       
01/30/2026 | 01/28/2026 | 2390941371 | HEARTH AND HARVEST FOODS     | 70.16       
           |            |            | #9594 IL                     |             
01/30/2026 | 01/29/2026 | 8413633407 | ROADMARK FUEL SYNTHFIELD IL  | 69.57       
01/31/2026 | 01/30/2026 | 6665828923 | BRIGHTLOOM HOME GO #7245 IL  | 392.41      
02/03/2026 | 02/03/2026 | 5528503094 | PURCHASE INTEREST CHARGE     | 96.01

=== Document 5 of 5: Bank letter, 04/29/2026, First Example Bank ===
Dear Nia Demoworth,

We have received your dispute and are investigating it.
Your case reference is CS-2026311-109.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-FR-01"], "transaction_codes": ["DSP-FR-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-04-04", "notice_timely": "no", "acknowledge_by": "2026-05-15", "resolve_by": "2026-07-14"}]}`

## a-code-r3train-0511 (mcc, layout three_docs, noise none)

```text
=== Document 1 of 3: Merchant application summary, September 20, 2026, Partner referral file ===
Legal name: Pseudon Holdings LLC
Doing business as (DBA): Sampleton Ambulance Services
Business address: 1034 Fixture Way, Sampleton, OH
Ownership type: LLC
Years in business: 16
Principal: Yusuf Pseudon
Phone: (614) 555-0199
Email: info@sampletonambulanceservices.example
Description of business: Emergency ambulance transport.
Average ticket: $1,181.73
Projected annual card volume: $314,000
Sales channels: card present 90%, card not present 10%

=== Document 2 of 3: Website excerpt, September 3, 2026, www.sampletonambulanceservices.example ===
Sampleton Ambulance Services: emergency ambulance transport, from a team that has worked in Sampleton since 2010.

Our services:
- Patient transfer services, by appointment
- Emergency ambulance transport. Ask us for a quote.

Opening hours: Mon-Fri 9:00-18:00, Sat 10:00-16:00.
Appointments recommended; walk-ins welcome when we can fit you in.

=== Document 3 of 3: Sample transaction descriptors, September 20, 2026, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                             | Amount   | Entry   
-----------+----------------------------------------+----------+---------
2026-08-01 | SAMPLETON AMBULANCE SERVI SAMPLETON OH | 1,543.69 | CTLS    
2026-08-03 | SAMPLETON AMBULANCE SERVI SAMPLETON OH | 1,260.94 | CNP-ECOM
2026-08-03 | SAMPLETON AMBULANCE SERVI SAMPLETON OH | 1,005.26 | CNP-ECOM
```

Gold: `{"code": ["4119"]}`

## a-code-r3train-2327 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Secure app message, Aug 15, 2026, Cardholder ===
Secure message from Jun Demoworth via mobile app, 08/15/2026
Topic: Dispute a transaction

I cancelled my Cloudnest Storage Plan and Kettlebell Online Coaching subscriptions, but I was still charged: Kettlebell Online Coaching for $29.99 and Cloudnest Storage Plan. I have not used the account since I cancelled. I already phoned you about this on 08/12/2026 but nothing has happened. Kettlebell Online Coaching refused to give me a refund. I would appreciate it if someone could look into this quickly.

=== Document 2 of 4: Web dispute form, 08/21/2026, Cardholder ===
Submitted: 2026-08-21
Name: Jun Demoworth
Contact phone: (206) 555-0121
What happened: Following up as promised.
Anything else: Is there a form I need to fill in, or is this enough?

=== Document 3 of 4: Branch visit note, 2026-09-02, Branch ===
BRANCH VISIT NOTE, 09/02/2026, banker Priya S.
Customer Jun Demoworth attended the branch to raise a card dispute.
Customer says: I have not heard anything yet, so I am chasing this.
ID checked. Customer given dispute leaflet.

=== Document 4 of 4: Transaction history export, 08/09/2026, Card system ===
Online transaction history (export) - Debit Mastercard
Cardholder: Jun Demoworth
Card number: XXXX-XXXX-XXXX-3329
Showing transactions 07/03/2026 to 08/02/2026. Printed 08/09/2026.
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
07/05/2026 | 07/06/2026 | HEARTH AND HARVES #1129 WA   | 214.41      
07/06/2026 | 07/06/2026 | HEARTH AND HARVES #1129 WA   | 205.62      
07/06/2026 | 07/06/2026 | ORCHARD TABLE CAFE           | 111.80      
           |            | EXAMPLEPORT WA               |             
07/05/2026 | 07/07/2026 | FIELDSTONE MARKET            | 180.20      
           |            | EXAMPLEPORT WA               |             
07/05/2026 | 07/07/2026 | ORCHARD TABLE CAFE           | 46.55       
           |            | EXAMPLEPORT WA               |             
07/07/2026 | 07/07/2026 | HEARTH AND HARVES #1129 WA   | 158.96      
07/06/2026 | 07/08/2026 | HEARTH AND HARVES #1129 WA   | 12.03       
07/06/2026 | 07/08/2026 | SQ *FERNHILL GARDEN CENTER   | 26.44       
           |            | EXAMPLEPORT WA               |             
07/07/2026 | 07/08/2026 | CORNER BASKET #4991 WA       | 12.82       
07/08/2026 | 07/08/2026 | CORNER BASKET #4991 WA       | 211.79      
07/07/2026 | 07/09/2026 | SQ *FERNHILL GARDEN CENTER   | 447.76      
           |            | EXAMPLEPORT WA               |             
07/09/2026 | 07/11/2026 | HEARTH AND HARVES #1129 WA   | 44.19       
07/09/2026 | 07/11/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 199.50      
           |            | #2453 WA                     |             
07/10/2026 | 07/11/2026 | CORNER BASKET #4991 WA       | 207.16      
07/11/2026 | 07/11/2026 | TIDEWATER APPAREL            | 420.79      
           |            | EXAMPLEPORT WA               |             
07/11/2026 | 07/12/2026 | BRIGHTCELL MOBILE 555-0170   | 45.00       
           |            | WA                           |             
07/11/2026 | 07/13/2026 | CORNER BASKET #4991 WA       | 31.77       
07/12/2026 | 07/13/2026 | HEARTH AND HARVES #1129 WA   | 181.21      
07/12/2026 | 07/14/2026 | FIELDSTONE MARKET            | 18.07       
           |            | EXAMPLEPORT WA               |             
07/13/2026 | 07/14/2026 | CORNER BASKET #4991 WA       | 14.20       
07/13/2026 | 07/14/2026 | PRAIRIE GAS AND GO #7877 WA  | 40.80       
07/13/2026 | 07/15/2026 | HEARTH AND HARVES #1129 WA   | 158.32      
07/13/2026 | 07/15/2026 | KETTLEBELL ONLI              | 29.99       
           |            | WWW.KETTLEBELL.EXAMPLE       |             
07/15/2026 | 07/15/2026 | JUNIPER NOODLE BAR           | 92.46       
           |            | EXAMPLEPORT WA               |             
07/15/2026 | 07/15/2026 | PRAIRIE GAS AND GO #7877 WA  | 75.19       
07/15/2026 | 07/17/2026 | JUNIPER NOODLE BAR           | 199.09      
           |            | EXAMPLEPORT WA               |             
07/17/2026 | 07/17/2026 | PRAIRIE GAS AND GO #7877 WA  | 101.64      
07/18/2026 | 07/19/2026 | CORNER BASKET #4991 WA       | 89.87       
07/18/2026 | 07/19/2026 | HEARTH AND HARVES #1129 WA   | 101.53      
07/18/2026 | 07/19/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 308.36      
           |            | #2453 WA                     |             
07/18/2026 | 07/20/2026 | SQ *FERNHILL GARDEN CENTER   | 362.08      
           |            | EXAMPLEPORT WA               |             
07/20/2026 | 07/21/2026 | CLOUDNEST STOR               | 49.00       
           |            | cloudnest.example WA         |             
07/22/2026 | 07/22/2026 | CORNER BASKET #4991 WA       | 165.67      
07/22/2026 | 07/22/2026 | JUNIPER NOODLE BAR           | 37.58       
           |            | EXAMPLEPORT WA               |             
07/21/2026 | 07/23/2026 | BRIGHTLOOM HOME EXAMPLEPORT  | 415.14      
           |            | WA                           |             
07/21/2026 | 07/23/2026 | PRAIRIE GAS AND GO #7877 WA  | 34.01       
07/21/2026 | 07/23/2026 | TIDEWATER APPAREL            | 122.83      
           |            | EXAMPLEPORT WA               |             
07/23/2026 | 07/23/2026 | TST* LANTERN STREET DINER    | 65.38       
           |            | #5903 WA                     |             
07/24/2026 | 07/24/2026 | FIELDSTONE MARKET            | 82.69       
           |            | EXAMPLEPORT WA               |             
07/24/2026 | 07/25/2026 | JUNIPER NOODLE BAR           | 155.65      
           |            | EXAMPLEPORT WA               |             
07/24/2026 | 07/26/2026 | HEARTH AND HARVES #1129 WA   | 216.54      
07/24/2026 | 07/26/2026 | ORCHARD TABLE CAFE           | 93.44       
           |            | EXAMPLEPORT WA               |             
07/24/2026 | 07/26/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 183.68      
           |            | #2453 WA                     |             
07/25/2026 | 07/26/2026 | PRAIRIE GAS AND GO #7877 WA  | 90.46       
07/26/2026 | 07/26/2026 | ROADMARK FUEL EXAMPLEPORT WA | 84.18       
07/27/2026 | 07/27/2026 | HEARTH AND HARVES #1129 WA   | 15.92       
07/26/2026 | 07/28/2026 | HEARTH AND HARVES #1129 WA   | 107.42      
07/27/2026 | 07/28/2026 | FIELDSTONE MARKET            | 91.76       
           |            | EXAMPLEPORT WA               |             
07/27/2026 | 07/29/2026 | CORNER BASKET #4991 WA       | 79.66       
07/28/2026 | 07/29/2026 | CORNER BASKET #4991 WA       | 213.44      
07/30/2026 | 07/30/2026 | FIELDSTONE MARKET            | 100.62      
           |            | EXAMPLEPORT WA               |
```

Gold: `{"code": ["DSP-GS-06"], "transaction_codes": ["DSP-GS-06", "DSP-GS-06"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-06", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-06", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-1440 (settlement_break, layout screen, noise cancel_resend, duplicate_advice)

```text
=== Document 1 of 7: Settlement instruction summary, 21/05/2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE................... STL94598895
INSTRUCTION STATUS.............. CANCELLED
FUND / CLIENT................... Examplegate Asset Management
EXECUTING BROKER................ Sampleton Brokers
SETTLEMENT TYPE................. RVP
ISIN............................ ZZTZ666V4WC5
SECURITY........................ QUILLFEATHER PHARMA 2.25% 2028
QUANTITY........................ 9,101,000 FAMT
SETTLEMENT AMOUNT............... 10,089,860.57
CURRENCY........................ GBP
TRADE DATE...................... 21/05/2026
INTENDED SETTLEMENT DATE........ 27/05/2026
SAFEKEEPING ACCOUNT............. SK98174659
COUNTERPARTY DELIVERING AGENT... DQYQZZE9XXX
PLACE OF SETTLEMENT (PSET)...... ICSDZZB1XXX
FRONT OFFICE TRADE ID........... TRD-4048709
BOOK............................ FI-CREDIT-IG-02
INSTRUCTION ENTERED BY.......... ST89
MATCHING........................ Required (CSD matching)

=== Document 2 of 7: MT548-style status advice, 21/05/2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-05-21 11:10:00
{1:F01ITOKZZZ4XXXX0000000000}{2:O548AJNGZZM7XXXXN}{4:
:16R:GENL
:20C::SEME//GC6344205453
:23G:INST
:16R:LINK
:20C::RELA//STL94598895
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DDAT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZTZ666V4WC5
QUILLFEATHER PHARMA 2.25% 2028
:36B::SETT//FAMT/9101000,
:19A::SETT//GBP10089860,57
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260527
:98A::TRAD//20260521
:16R:SETPRTY
:95P::DEAG//DQYQZZE9XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK98174659
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 7: MT548-style status advice, 21/05/2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-05-21 11:47:00
{1:F01ITOKZZZ4XXXX0000000000}{2:O548AJNGZZM7XXXXN}{4:
:16R:GENL
:20C::SEME//GC5485305939
:23G:INST
:16R:LINK
:20C::RELA//STL94598895
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZTZ666V4WC5
QUILLFEATHER PHARMA 2.25% 2028
:36B::SETT//FAMT/9101000,
:19A::SETT//GBP10089860,57
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260527
:98A::TRAD//20260521
:16R:SETPRTY
:95P::DEAG//DQYQZZE9XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK98174659
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 4 of 7: Settlement instruction summary, 21/05/2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE................... STL14394497
INSTRUCTION STATUS.............. LIVE - AWAITING SETTLEMENT
REPLACES........................ STL94598895 (cancelled)
FUND / CLIENT................... Examplegate Asset Management
EXECUTING BROKER................ Sampleton Brokers
SETTLEMENT TYPE................. RVP
ISIN............................ ZZTZ666V4WC5
SECURITY........................ QUILLFEATHER PHARMA 2.25% 2028
QUANTITY........................ 9,101,000 FAMT
SETTLEMENT AMOUNT............... 10,089,860.57
CURRENCY........................ GBP
TRADE DATE...................... 21/05/2026
INTENDED SETTLEMENT DATE........ 26/05/2026
SAFEKEEPING ACCOUNT............. SK98174659
COUNTERPARTY DELIVERING AGENT... DQYQZZE9XXX
PLACE OF SETTLEMENT (PSET)...... ICSDZZB1XXX
FRONT OFFICE TRADE ID........... TRD-4048709
BOOK............................ FI-CREDIT-IG-02
INSTRUCTION ENTERED BY.......... ST89 (amendment)
MATCHING........................ Required (CSD matching)

=== Document 5 of 7: sese.024-style status advice, 21/05/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC4003487060</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-21T16:53:22Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL14394497</AcctOwnrTxId><AcctSvcrTxId>GC4003487060</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZTZ666V4WC5</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>9101000</FaceAmt></SttlmQty>
   <SttlmDt>2026-05-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 7: sese.024-style status advice, 26/05/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC6652222706</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-26T07:11:25Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL14394497</AcctOwnrTxId><AcctSvcrTxId>GC4003487060</AcctSvcrTxId></TxId>
  <SttlmSts><Pdg><Rsn><Cd><Cd>CLAC</Cd></Cd></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZTZ666V4WC5</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>9101000</FaceAmt></SttlmQty>
   <SttlmDt>2026-05-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 7: sese.024-style status advice, 21/05/2026, Sub-custodian Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-05-21 17:33:05 UTC
<AppHdr><BizMsgIdr>GC4003487060</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-21T16:53:22Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL14394497</AcctOwnrTxId><AcctSvcrTxId>GC4003487060</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZTZ666V4WC5</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>9101000</FaceAmt></SttlmQty>
   <SttlmDt>2026-05-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-CPM-02"]}`

## a-code-r3train-2302 (mcc, layout three_docs, noise aggregator_prefix)

```text
=== Document 1 of 3: Merchant application summary, 09/29/2026, Acquirer onboarding portal ===
Legal name: Notreal Group LLC
Doing business as (DBA): Demo Falls Hospital Supplies
Business address: 3959 Trial Parkway, Demo Falls, MN
Ownership type: LLC
Years in business: 18
Principal: Otto Notreal
Phone: (651) 555-0125
Email: info@demofallshospitalsupplies.example
Description of business: Hospital supplies.
Average ticket: $1,124.34
Projected annual card volume: $139,000
Sales channels: card present 80%, card not present 20%

=== Document 2 of 3: Website excerpt, 09/05/2026, www.demofallshospitalsupplies.example ===
Demo Falls Hospital Supplies opened in 2008. We focus on hospital supplies and keep our prices clear.

What we sell:
- Medical and dental equipment, most lines in stock
- Hospital supplies: $365 and up

Terms:
Sales tax is added at checkout where it applies.
We keep card details on file only with written consent.

Customer reviews (from our site):
"Good experience with the medical and dental equipment. Would come back." - B. D.
"Fair prices for hospital supplies compared with others nearby." - G. M., Demo Falls
"Second order with them for hospital supplies. No problems either time." - B. S., Demo Falls

Questions? Call us at (651) 555-0125 or email info@demofallshospitalsupplies.example.
Follow us for seasonal offers.

=== Document 3 of 3: Sample transaction descriptors, 09/29/2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                              | Amount   | Entry   
-----------+-----------------------------------------+----------+---------
2026-08-13 | PP-ZZ*DEMO FALLS HOSPITAL DEMO FALLS MN | 1,613.02 | CHIP    
2026-08-13 | PP-ZZ*DEMO FALLS HOSPITAL DEMO FALLS MN | 867.31   | CHIP    
2026-08-14 | PP-ZZ*DEMO FALLS HOSPITAL DEMO FALLS MN | 1,197.44 | CNP-ECOM
2026-08-15 | PP-ZZ*DEMO FALLS HOSPITAL DEMO FALLS MN | 726.09   | CHIP    
2026-08-17 | PP-ZZ*DEMO FALLS HOSPITAL DEMO FALLS MN | 1,496.18 | MAG     
2026-08-21 | PP-ZZ*DEMO FALLS HOSPITAL DEMO FALLS MN | 1,182.96 | CHIP    
2026-08-25 | PP-ZZ*DEMO FALLS HOSPITAL DEMO FALLS MN | 1,238.61 | MOTO    
2026-09-09 | PP-ZZ*DEMO FALLS HOSPITAL DEMO FALLS MN | 1,669.70 | CHIP
```

Gold: `{"code": ["5047"]}`

## a-code-r3train-0405 (dispute, layout contacts_first/posted_only, noise forwarded, mixed_date_formats, superseded_document)

```text
=== Document 1 of 6: Letter, 2026-03-06, Cardholder ===
Gus Demoworth
113 Example Street
Exampleford  ZZ99 6YY

2026-03-06

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

My teenage son used my card without my permission to pay Readwise Digital Magazines and Brightloom Home Goods for 127.95 GBP. I did not authorise these payments. He has admitted it and I have taken the card back. I want it reversed; I never agreed to it.

This is on my debit card.

I need this money back before my next bill is due. Thank you for looking into this for me. This has caused me a lot of stress and I would like it resolved. I have checked with everyone in my household and nobody else uses this card.

Yours faithfully,
Gus Demoworth

=== Document 2 of 6: Web dispute form, 12 Mar 2026, Cardholder ===
Submitted: 2026-03-12
Name: Gus Demoworth
Contact phone: 07700 900298
What happened: I have not heard anything yet, so I am chasing this. This is on my debit card.
Anything else: I would appreciate it if someone could look into this quickly.

=== Document 3 of 6: Branch visit note, 2026-03-14, Branch ===
BRANCH VISIT NOTE, 2026-03-14, banker Grace L.
Customer Gus Demoworth attended the branch to raise a card dispute.
Customer says: I have not heard anything yet, so I am chasing this.
ID checked. Customer given dispute leaflet.

=== Document 4 of 6: Statement extract, 19/01/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Gus Demoworth
Card number: XXXX-XXXX-XXXX-4167
Statement date: 19/01/2026
Statement period: 19/12/2025 to 19/01/2026
All amounts in GBP.

Posted     | Description                                       | Amount (GBP)
-----------+---------------------------------------------------+-------------
20/12/2025 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 210.77      
21/12/2025 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 214.65      
21/12/2025 | FERNHILL GARDEN CENTRE EXAMPLEFORD GB             | 357.32      
22/12/2025 | READWISE DIGITAL MAGAZINES EXAMPLEFORD GB         | 29.99       
23/12/2025 | ORCHARD TABLE CAFE #7348 GB                       | 27.66       
23/12/2025 | ROADMARK FUEL EXAMPLEFORD GB                      | 57.03       
23/12/2025 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 86.26       
23/12/2025 | KEYSTONE MOTOR INSURANCE keystone.example GB      | 38.40       
23/12/2025 | ROADMARK FUEL EXAMPLEFORD GB                      | 64.88       
24/12/2025 | SQ *BRIGHTLOOM HOME GOODS EXAMPLEFORD GB          | 127.95      
25/12/2025 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 127.08      
27/12/2025 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 44.55       
27/12/2025 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 125.43      
27/12/2025 | SQ *MARLOW SHOE CO EXAMPLEFORD GB                 | 48.19       
28/12/2025 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB           | 19.16       
29/12/2025 | BRIGHTCELL MOB WWW.BRIGHTCELL.EXAMPLE             | 12.00       
30/12/2025 | CEDAR AND PINE OUTFITTERS #835 GB                 | 415.39      
01/01/2026 | HARBORVIEW BISTR #7849 GB                         | 115.13      
02/01/2026 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 41.90       
03/01/2026 | SQ *MARLOW SHOE CO EXAMPLEFORD GB                 | 195.21      
06/01/2026 | QUILLMARK OFFICE SUPPLY EXAMPLEFORD GB            | 222.43      
06/01/2026 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB           | 40.70       
07/01/2026 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 192.49      
07/01/2026 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB           | 181.97      
07/01/2026 | SALTGRASS KITCHEN EXAMPLEFORD GB                  | 178.30      
07/01/2026 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB           | 40.13       
07/01/2026 | SQ *JUNIPER NOODLE EXAMPLEFORD GB                 | 181.09      
08/01/2026 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB           | 120.61      
08/01/2026 | QUILLMARK OFFICE SUPPLY EXAMPLEFORD GB            | 68.33       
12/01/2026 | HARBOURSIDE HOME INSURANCE harbourside.example GB | 19.80       
13/01/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 27.52       
13/01/2026 | COPPERLEAF GRILL #5127 GB                         | 18.43       
15/01/2026 | SQ *MARLOW SHOE CO EXAMPLEFORD GB                 | 410.46      
17/01/2026 | QUILLMARK OFFICE SUPPLY EXAMPLEFORD GB            | 114.67

=== Document 5 of 6: Merchant reply, 10 Mar 2026, Readwise Digital Magazines ===
From: care@readwise.example
To: gus95@example.com
Date: 10 Mar 2026
Subject: Your request

Dear Gus Demoworth,

Thank you for contacting Readwise Digital Magazines customer care about your payment of 29.99 GBP on 2025-12-20.
We have reviewed your request and must decline it under our terms.
Our staff confirmed the sale in store was completed as agreed.
Please quote your receipt number if you contact us again.

Receipt number: 2534-773

Kind regards,
Readwise Digital Magazines Customer Care

=== Document 6 of 6: Merchant reply, 16/03/2026, Cardholder email (forwarding Readwise Digital Magazines) ===
From: Gus Demoworth <gus95@example.com>
To: disputes@bank.example
Date: 16/03/2026
Subject: Fwd: dispute

FYI, below is what I received.

---------- Forwarded message ----------
> From: care@readwise.example
> To: gus95@example.com
> Date: 15 Mar 2026
> Subject: Your request
>
> Dear Gus Demoworth,
>
> Thank you for contacting Readwise Digital Magazines customer care about your payment of GBP 29.99 on 2025-12-20.
> This email replaces our message of 2026-03-10.
> We have looked into this and agree that a refund is due.
> We have agreed to refund 29.99 GBP to your card.
> Please quote your receipt number if you contact us again.
>
> Receipt number: 2534-773
>
> Kind regards,
> Readwise Digital Magazines Customer Care
```

Gold: `{"code": ["DSP-FR-05"], "transaction_codes": ["DSP-FR-05", "DSP-FR-05"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-05", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-FR-05", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-0610 (settlement_break, layout screen, noise forwarded)

```text
=== Document 1 of 5: Settlement instruction summary, May 11, 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. INS22492888
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Placeholt Execution
SETTLEMENT TYPE................ DELIVER AGAINST PAYMENT - DVP
ISIN........................... ZZ6DDTLYQKJ8
SECURITY....................... PLACEHOLT ENERGY CL A
QUANTITY....................... 12800 UNITS
SETTLEMENT AMOUNT.............. 2,118,400.00
CURRENCY....................... USD
TRADE DATE..................... May 11, 2026
INTENDED SETTLEMENT DATE....... May 12, 2026
COUNTERPARTY RECEIVING AGENT... BTIKZZZ8XXX
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
OUR CUSTODIAN.................. Custodian Bank Example
FRONT OFFICE TRADE ID.......... OMS-8168961
BOOK........................... EQ-CASH-01
INSTRUCTION ENTERED BY......... CE65
MATCHING....................... Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, May 11, 2026, Custodian Bank Example via SWIFT ===
RCVD 2026-05-11 21:26:05 INPUT QUEUE CUSTODY-IN
{1:F01TPMQZZQ6XXXX0000000000}{2:O548JTDUZZF4XXXXN}{4:
:16R:GENL
:20C::SEME//S2243230768
:23G:INST
:98C::PREP//20260511212508
:16R:LINK
:20C::RELA//INS22492888
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//SAFE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ6DDTLYQKJ8
PLACEHOLT ENERGY CL A
:36B::SETT//UNIT/12800,
:19A::SETT//USD2118400,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260512
:98A::TRAD//20260511
:16R:SETPRTY
:95P::REAG//BTIKZZZ8XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN1
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 5: MT548-style status advice, May 12, 2026, Custodian Bank Example via SWIFT ===
RCVD 2026-05-12 01:35:19 INPUT QUEUE CUSTODY-IN
{1:F01TPMQZZQ6XXXX0000000000}{2:O548JTDUZZF4XXXXN}{4:
:16R:GENL
:20C::SEME//S4969927265
:23G:INST
:98C::PREP//20260512013236
:16R:LINK
:20C::RELA//INS22492888
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//SAFE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ6DDTLYQKJ8
:36B::SETT//UNIT/12800,
:98A::SETT//20260512
:16S:SETTRAN
-}

=== Document 4 of 5: Custodian email, May 12, 2026, Custodian Bank Example client service ===
From: client.service@custodian.example
Subject: Status advice for your ref INS22492888

Forwarding for the case file.

---------- Forwarded message ----------
From: settlements@custodian.example
Date: May 12, 2026

> <AppHdr><BizMsgIdr>S1808538513</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-12T03:42:08Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>INS22492888</AcctOwnrTxId><AcctSvcrTxId>S1808538513</AcctSvcrTxId></TxId>
>   <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn></Umtchd></MtchgSts>
>   <TxDtls>
>    <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
>    <FinInstrmId><ISIN>ZZ6DDTLYQKJ8</ISIN></FinInstrmId>
>    <SttlmQty><Unit>12800</Unit></SttlmQty>
>    <SttlmAmt><Amt Ccy="USD">2118400.00</Amt></SttlmAmt>
>    <TradDt>2026-05-11</TradDt>
>    <SttlmDt>2026-05-12</SttlmDt>
>    <SttlmPties>
>     <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
>     <CtrPty Role="REAG"><AnyBIC>BTIKZZZ8XXX</AnyBIC></CtrPty>
>    </SttlmPties>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 5 of 5: Desk chat, May 12, 2026, Settlements desk chat ===
[04:36] Lena Demoworth: got a query from the client team on INS22492888
[04:38] Avery Quillfeather: latest from the custodian: the safekeeping account on one side is wrong
[04:43] Lena Demoworth: sent an SSI request to Placeholt Execution's ops team
[04:52] Lena Demoworth: understood, I'll let the client team know
```

Gold: `{"code": ["SBR-SSI-04"]}`

## a-code-r3train-0769 (settlement_break, layout table, noise correction, mixed_date_formats)

```text
=== Document 1 of 4: Settlement instruction summary, 05/01/2026, Settlement system export ===
Field                        | Value
-----------------------------+---------------------------
Our reference                | BO51882551
Instruction status           | LIVE - AWAITING SETTLEMENT
Fund / client                | Draftwell Capital Partners
Executing broker             | Example Securities
Settlement type              | DVP
ISIN                         | ZZUHCP8M7BL9
Security                     | PROXLEY FOODS ORD SHS
Quantity                     | 104679 UNITS
Settlement amount            | 20,232,357.12
Currency                     | USD
Trade date                   | May 1, 2026
Intended settlement date     | May 4, 2026
Counterparty receiving agent | HDDZZZK8XXX
Place of settlement (PSET)   | CSDUZZN2XXX
Front office trade ID        | FO-1250172
Book                         | MULTI-ASSET-03
Instruction entered by       | ER52
Matching                     | Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, May 1, 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC9496815309</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-01T19:39:22Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO51882551</AcctOwnrTxId><AcctSvcrTxId>GC9496815309</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DCUR</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZUHCP8M7BL9</ISIN></FinInstrmId>
   <SttlmQty><Unit>104679</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">20232357.12</Amt></SttlmAmt>
   <TradDt>2026-05-01</TradDt>
   <SttlmDt>2026-05-04</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN2XXX</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>HDDZZZK8XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: sese.024-style status advice, 05/04/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC2576998325</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-04T06:57:55Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO51882551</AcctOwnrTxId><AcctSvcrTxId>GC9496815309</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>FUTU</Cd></Cd><AddtlRsnInf>MARKET CLOSED ON INTENDED SETTLEMENT DATE, LOCAL HOLIDAY, WILL SETTLE NEXT BUSINESS DAY</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZUHCP8M7BL9</ISIN></FinInstrmId>
   <SttlmQty><Unit>104679</Unit></SttlmQty>
   <SttlmDt>2026-05-04</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 4: Desk chat, May 4, 2026, Settlements desk chat ===
[07:50] Avery Stubbington: custodian pinged us about BO51882551
[07:52] Gus Quillfeather: isn't it 106,579 shares? that's what I have on my blotter
[08:01] Avery Stubbington: checked the system, the instruction is right, ignore my blotter
[08:09] Avery Stubbington: last advice we have: it's a market holiday there
[08:13] Bram Ashgrove-Test: chased Example Securities again
[08:22] Avery Stubbington: thanks, I'll put a note on the break
```

Gold: `{"code": ["SBR-CPM-05"]}`

## a-code-r3train-1702 (mcc, layout three_docs, noise misleading_name, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, May 14, 2026, ISO sales agent upload ===
Legal name: Fakenham-Lowe LLC
Doing business as (DBA): Dummer Campaign Fund
Business address: 38 Specimen Place, Stubbsville, GA
Ownership type: LLC
Years in business: 30
Principal: Gus Fakenham-Lowe
Phone: (770) 555-0114
Email: info@dummercampaignfund.example
Description of business: Club events.
Average ticket: $79.02
Projected annual card volume: $165,000
Sales channels: card present 0%, card not present 100%

Underwriter notes:
- Chargeback ratio on prior statements below 0.5%.

=== Document 2 of 3: Website excerpt, May 3, 2026, www.dummercampaignfund.example ===
Welcome to Dummer Campaign Fund. We are family-run and have been based in Stubbsville since 1996.

Our services:
- Membership dues (from $25)
- Club events: $25 and up

Follow us for seasonal offers.

=== Document 3 of 3: Sample transaction descriptors, May 14, 2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                           | Amount | Entry   
-----------+--------------------------------------+--------+---------
2026-04-29 | DUMMER CAMPAIGN FUND 770-555-0114 GA | 77.09  | CNP-ECOM
2026-04-29 | DUMMER CAMPAIGN FUND 770-555-0114 GA | 76.01  | MOTO    
2026-05-04 | DUMMER CAMPAIGN FUND 770-555-0114 GA | 67.81  | MOTO    
2026-05-05 | DUMMER CAMPAIGN FUND 770-555-0114 GA | 77.59  | MOTO    
2026-05-06 | DUMMER CAMPAIGN FUND 770-555-0114 GA | 143.05 | MOTO    
2026-05-13 | DUMMER CAMPAIGN FUND 770-555-0114 GA | 72.96  | CNP-ECOM
```

Gold: `{"code": ["8641"]}`
