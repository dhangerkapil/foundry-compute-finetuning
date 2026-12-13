# Review sample, round 3 (generator 1.4.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 5. Verdicts are in data/REVIEW.md.

## a-code-r3train-0855 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 3: Web dispute form, 09/18/2026, Cardholder ===
Submitted: 18 Sep 2026
Name: Tova Templeby
Contact phone: (808) 555-0164
What happened: I returned my purchase (Cedar & Pine Outfitters) under the return policy, and I have not been credited. I have the courier's drop-off receipt for the return. The return was well within their 30-day window. This is on my credit card.
Anything else: I would appreciate it if someone could look into this quickly.

=== Document 2 of 3: Statement extract, 2026-09-25, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Tova Templeby
Card number: XXXX-XXXX-XXXX-8351
Closing date: 2026-09-25
Statement period: 2026-08-26 to 2026-09-25
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
2026-08-27 | 2026-08-28 | ROADMARK FUEL #1511 IL       | 28.04       
2026-08-28 | 2026-08-30 | QUILLMARK OFFICE SUPPLY      | 317.18      
           |            | SYNTHFIELD IL                |             
2026-08-28 | 2026-08-31 | CEDAR AND PINE               | 279.70      
           |            | cedar.example IL             |             
2026-08-30 | 2026-09-01 | TST* SALTGRASS KITCHEN       | 197.83      
           |            | SYNTHFIELD IL                |             
2026-08-31 | 2026-09-01 | SQ *MARLOW SHOE CO           | 92.10       
           |            | SYNTHFIELD IL                |             
2026-09-02 | 2026-09-02 | CORNER BASKET GROCERY        | 146.89      
           |            | SYNTHFIELD IL                |             
2026-09-01 | 2026-09-03 | LANTERN STREET D SYNTHFIELD  | 170.08      
           |            | IL                           |             
2026-09-04 | 2026-09-05 | ROADMARK FUEL #1511 IL       | 65.50       
2026-09-07 | 2026-09-08 | HARBOURSIDE HOME SYNTHFIELD  | 61.80       
           |            | IL                           |             
2026-09-08 | 2026-09-09 | LANTERN STREET D SYNTHFIELD  | 206.18      
           |            | IL                           |             
2026-09-08 | 2026-09-09 | TST* SALTGRASS KITCHEN       | 94.47       
           |            | SYNTHFIELD IL                |             
2026-09-10 | 2026-09-11 | CORNER BASKET GROCERY        | 212.02      
           |            | SYNTHFIELD IL                |             
2026-09-10 | 2026-09-11 | NORTHWAVE WIRELESS           | 50.00       
           |            | northwave.example IL         |             
2026-09-10 | 2026-09-12 | BRIGHTLOOM HOM SYNTHFIELD IL | 341.13      
2026-09-12 | 2026-09-12 | CORNER BASKET GROCERY        | 211.66      
           |            | SYNTHFIELD IL                |             
2026-09-14 | 2026-09-14 | HEARTH AND HARVEST FOODS     | 174.78      
           |            | #9096 IL                     |             
2026-09-14 | 2026-09-15 | HEARTH AND HARVEST FOODS     | 187.75      
           |            | #9096 IL                     |             
2026-09-15 | 2026-09-15 | PAYMENT - THANK YOU          | 334.82 CR   
2026-09-15 | 2026-09-17 | ROADMARK FUEL #1511 IL       | 28.61       
2026-09-16 | 2026-09-17 | FIELDSTONE MARKET            | 42.91       
           |            | SYNTHFIELD IL                |             
2026-09-17 | 2026-09-17 | BRIGHTCELL MOBILE 555-0189   | 45.00       
           |            | IL                           |             
2026-09-17 | 2026-09-17 | PRAIRIE GAS AND GO #8957 IL  | 64.75       
2026-09-16 | 2026-09-18 | FIELDSTONE MARKET            | 126.75      
           |            | SYNTHFIELD IL                |             
2026-09-17 | 2026-09-18 | PRAIRIE GAS AND GO #8957 IL  | 106.87      
2026-09-18 | 2026-09-18 | BRIGHTLOOM HOM SYNTHFIELD IL | 385.63      
2026-09-17 | 2026-09-19 | CEDARLINE STREAMING          | 17.99       
           |            | cedarline.example IL         |             
2026-09-18 | 2026-09-19 | FIELDSTONE MARKET            | 96.60       
           |            | SYNTHFIELD IL                |             
2026-09-20 | 2026-09-22 | QUILLMARK OFFICE SUPPLY      | 179.97      
           |            | SYNTHFIELD IL                |             
2026-09-22 | 2026-09-22 | ROADMARK FUEL #1511 IL       | 28.03       
2026-09-22 | 2026-09-23 | ORCHARD TABLE CAFE           | 33.70       
           |            | SYNTHFIELD IL                |

=== Document 3 of 3: Order confirmation, 28 Aug 2026, Cardholder upload ===
Cedar & Pine Outfitters
Date: 28 Aug 2026
Total: $279.70
Thank you for your purchase
```

Gold: `{"code": ["DSP-RC-02"], "transaction_codes": ["DSP-RC-02"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-RC-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-24", "notice_timely": "yes", "acknowledge_by": "2026-10-18", "resolve_by": "2026-12-17"}]}`

## a-code-r3train-2198 (dispute, layout contacts_first/post_trans_ref, noise forwarded, mixed_date_formats)

```text
=== Document 1 of 4: Email, 2026-11-21, Cardholder ===
From: Farah Quillfeather <farah.quillfeather@example.net>
To: disputes@bank.example
Date: 2026-11-21
Subject: Disputed charges

Hello,

I signed up for a free trial and it turned into a paid plan without my agreement: Pinecrest Fitness Club. Nothing on the sign-up page said the trial would turn into a paid plan. I never logged in after the first day. I was charged the wrong amount at Lantern Street Diner for £197.84. The bill I agreed was £187.84, but more was posted. I kept the receipt, which shows the correct total.

I have been a customer for years and this is the first time I have had to do this. Please let me know what else you need from me.

Thanks,
Farah Quillfeather

=== Document 2 of 4: Branch visit note, 2026-12-02, Branch ===
BRANCH VISIT NOTE, 02/12/2026, banker Priya S.
Customer Farah Quillfeather visited the branch and asked to dispute card transactions.
Customer says: Pixelgrove Store confirmed a refund of £627.36 for my purchase on 3 Sep 2026, but it has not appeared on my account.
Customer says: They gave me a refund reference and said it would take five days.
Customer says: I need to add to my dispute.
Customer says: This is on my credit card.
ID checked. Customer given dispute leaflet.

=== Document 3 of 4: Statement extract, 30/09/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Farah Quillfeather
Card number: XXXX-XXXX-XXXX-4127
Closing date: 30/09/2026
Statement period: 30/08/2026 to 30/09/2026
All amounts in GBP.

Posted     | Trans      | Reference  | Description                                | Amount (GBP)
-----------+------------+------------+--------------------------------------------+-------------
01/09/2026 | 31/08/2026 | 5834253568 | CORNER BASKET GROC EXAMPLEFORD GB          | 127.04      
01/09/2026 | 31/08/2026 | 9880334793 | SQ *TIDEWATER APPAREL #2401 GB             | 111.49      
02/09/2026 | 31/08/2026 | 9641927085 | SQ *ORCHARD TABLE CAFE EXAMPLEFORD GB      | 207.36      
02/09/2026 | 02/09/2026 | 3974942616 | HARBORVIEW BISTRO #9063 GB                 | 40.94       
03/09/2026 | 01/09/2026 | 4735969848 | CORNER BASKET GROC EXAMPLEFORD GB          | 19.68       
03/09/2026 | 03/09/2026 | 7445036107 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB    | 67.10       
04/09/2026 | 02/09/2026 | 8564560871 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB    | 184.33      
04/09/2026 | 03/09/2026 | 3226646437 | PIXELGROVE STORE EXAMPLEFORD GB            | 627.36      
04/09/2026 | 04/09/2026 | 9667622006 | ROADMARK FUEL #2529 GB                     | 99.79       
05/09/2026 | 03/09/2026 | 7384845587 | HARBORVIEW BISTRO #9063 GB                 | 110.88      
05/09/2026 | 03/09/2026 | 7356022638 | PRAIRIE GAS AND GO #7662 GB                | 36.31       
05/09/2026 | 05/09/2026 | 8824775794 | BRIGHTLOOM HOM #9757 GB                    | 51.51       
06/09/2026 | 06/09/2026 | 6087486548 | FIBREWAVE BROA 555-0105 GB                 | 39.99       
06/09/2026 | 06/09/2026 | 7126846556 | SQ *ORCHARD TABLE CAFE EXAMPLEFORD GB      | 28.35       
07/09/2026 | 06/09/2026 | 9594733614 | FIELDSTONE MARKET EXAMPLEFORD GB           | 71.03       
07/09/2026 | 06/09/2026 | 5081414833 | PRAIRIE GAS AND GO #7662 GB                | 108.99      
07/09/2026 | 06/09/2026 | 6759617510 | SQ *SALTGRASS KITCHEN EXAMPLEFORD GB       | 24.07       
08/09/2026 | 07/09/2026 | 4883365155 | PINECREST FITNESS CLUB EXAMPLEFORD GB      | 14.99       
08/09/2026 | 08/09/2026 | 6661455252 | PRAIRIE GAS AND GO #7662 GB                | 33.20       
08/09/2026 | 08/09/2026 | 5294129398 | SQ *ORCHARD TABLE CAFE EXAMPLEFORD GB      | 59.87       
09/09/2026 | 07/09/2026 | 4252039523 | FIELDSTONE MARKET EXAMPLEFORD GB           | 168.46      
09/09/2026 | 07/09/2026 | 1706222431 | SQ *TIDEWATER APPAREL #2401 GB             | 204.19      
09/09/2026 | 08/09/2026 | 3833370463 | TST* JUNIPER NOODLE BAR EXAMPLEFORD GB     | 157.80      
10/09/2026 | 10/09/2026 | 5145145051 | BRIGHTCELL MOBILE brightcell.example GB    | 55.00       
10/09/2026 | 10/09/2026 | 6880033003 | PRAIRIE GAS AND GO #7662 GB                | 35.14       
12/09/2026 | 12/09/2026 | 4974573718 | BRIGHTLOOM HOM #9757 GB                    | 328.60      
13/09/2026 | 11/09/2026 | 1431996591 | FERNHILL GARDEN CENTRE #2451 GB            | 446.47      
13/09/2026 | 11/09/2026 | 4731794793 | TST* JUNIPER NOODLE BAR EXAMPLEFORD GB     | 29.90       
13/09/2026 | 13/09/2026 | 3525221788 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB    | 208.82      
14/09/2026 | 12/09/2026 | 2765061847 | PAYPAL *CEDARLINE STREAMING EXAMPLEFORD GB | 15.49       
14/09/2026 | 14/09/2026 | 8567779334 | ROADMARK FUEL #2529 GB                     | 88.16       
15/09/2026 | 13/09/2026 | 6818241839 | SQ *TIDEWATER APPAREL #2401 GB             | 200.19      
16/09/2026 | 15/09/2026 | 9132564664 | CORNER BASKET GROC EXAMPLEFORD GB          | 86.77       
17/09/2026 | 17/09/2026 | 5471388755 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB    | 136.06      
17/09/2026 | 17/09/2026 | 1052956982 | SQ *SALTGRASS KITCHEN EXAMPLEFORD GB       | 80.25       
18/09/2026 | 16/09/2026 | 1422003094 | HARBOURSIDE HOM EXAMPLEFORD GB             | 52.10       
18/09/2026 | 18/09/2026 | 7191339927 | PAYMENT - THANK YOU                        | 485.41 CR   
18/09/2026 | 18/09/2026 | 6729733155 | ROADMARK FUEL #2529 GB                     | 25.92       
20/09/2026 | 18/09/2026 | 6094057451 | SQ *SALTGRASS KITCHEN EXAMPLEFORD GB       | 63.92       
20/09/2026 | 19/09/2026 | 4557793448 | ROADMARK FUEL #2529 GB                     | 48.27       
21/09/2026 | 19/09/2026 | 7206843349 | CORNER BASKET GROC EXAMPLEFORD GB          | 159.94      
21/09/2026 | 19/09/2026 | 4797865435 | FIELDSTONE MARKET EXAMPLEFORD GB           | 132.92      
21/09/2026 | 19/09/2026 | 1579438783 | ROADMARK FUEL #2529 GB                     | 79.87       
21/09/2026 | 21/09/2026 | 7577853129 | LATE PAYMENT FEE                           | 3.70        
22/09/2026 | 20/09/2026 | 9790916885 | CEDAR AND PINE OUTFITTERS #5362 GB         | 373.02      
22/09/2026 | 20/09/2026 | 7400107456 | FERNHILL GARDEN CENTRE #2451 GB            | 295.52      
22/09/2026 | 21/09/2026 | 5197239903 | LANTERN STREET DINER lantern.example GB    | 197.84      
23/09/2026 | 22/09/2026 | 2100328290 | ROADMARK FUEL #2529 GB                     | 108.90      
23/09/2026 | 22/09/2026 | 7500343117 | ROADMARK FUEL #2529 GB                     | 91.51       
23/09/2026 | 23/09/2026 | 1279978129 | CORNER BASKET GROC EXAMPLEFORD GB          | 207.68      
24/09/2026 | 24/09/2026 | 4852589539 | FIELDSTONE MARKET EXAMPLEFORD GB           | 15.27       
25/09/2026 | 24/09/2026 | 1027283278 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB    | 36.78       
25/09/2026 | 25/09/2026 | 6848518724 | CORNER BASKET GROC EXAMPLEFORD GB          | 19.41       
25/09/2026 | 25/09/2026 | 8805677761 | CORNER BASKET GROC EXAMPLEFORD GB          | 151.91      
27/09/2026 | 25/09/2026 | 1871065940 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB    | 212.55      
27/09/2026 | 25/09/2026 | 9257444305 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB    | 42.25       
27/09/2026 | 26/09/2026 | 8673864145 | PRAIRIE GAS AND GO #7662 GB                | 77.53       
27/09/2026 | 26/09/2026 | 8490709938 | SQ *SALTGRASS KITCHEN EXAMPLEFORD GB       | 230.81

=== Document 4 of 4: Merchant reply, 15 Nov 2026, Pinecrest Fitness Club ===
Please see the customer's email below.

---------- Forwarded message ----------
From: Farah Quillfeather <farah.quillfeather@example.net>
Date: 2026-11-16

> From: care@pinecrest.example
> To: farah.quillfeather@example.net
> Date: 15 Nov 2026
> Subject: Your request
>
> Dear Farah Quillfeather,
>
> Thank you for contacting Pinecrest Fitness Club customer care about your payment of £14.99 on 2026-09-07.
> We have looked into this and agree that a refund is due.
> We have agreed to refund 14.99 GBP to your card. Please allow 5 to 10 business days for it to appear.
> Please do not reply to this address; use the contact form on our website quoting your order reference.
>
> Order reference: ORD-429392
>
> Kind regards,
> Pinecrest Fitness Club Customer Care
```

Gold: `{"code": ["DSP-RC-01", "DSP-GS-07", "DSP-AC-01"], "transaction_codes": ["DSP-RC-01", "DSP-GS-07", "DSP-AC-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-RC-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-07", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-AC-01", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-2007 (mcc, layout three_docs, noise aggregator_prefix, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, 08/22/2026, ISO sales agent upload ===
Legal name: Sandboxer Holdings LLC
Doing business as (DBA): Laundrette Fixture City
Business address: 7420 Stub Close, Fixture City, AZ
Ownership type: LLC
Years in business: 15
Principal: Yusuf Sandboxer
Phone: (480) 555-0150
Email: info@laundrettefixturecity.example
Description of business: Laundry service.
Average ticket: $162.49
Projected annual card volume: $158,000
Sales channels: card present 100%, card not present 0%

Underwriter notes:
- Chargeback ratio on prior statements below 0.5%.
- Owner has prior processing history with another acquirer; statements on file.
- Site inspection completed; premises consistent with the description.

=== Document 2 of 3: Catalogue excerpt, 08/13/2026, Merchant upload (PDF) ===
Laundrette Fixture City has served customers in Fixture City and the surrounding area since 2011.

Selected lines (current catalogue):
- Washing and drying (from $5)
- Popular: laundry service

Customer reviews (from our site):
"Clear about what laundry service would cost before we paid." - C. M., Fixture City
"Second order with them for laundry service. No problems either time." - W. F., Fixture City

Opening hours: Mon-Fri 9:00-18:00, Sat 10:00-16:00.
Follow us for seasonal offers.

=== Document 3 of 3: Sample transaction descriptors, 08/22/2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                             | Amount | Entry       
-----------+----------------------------------------+--------+-------------
2026-08-13 | PFX*LAUNDRETTE FIXTURE FIXTURE CITY AZ | 130.18 | MAG         
2026-08-14 | PFX*LAUNDRETTE FIXTURE FIXTURE CITY AZ | 5.48   | TOKEN-WALLET
2026-08-16 | PFX*LAUNDRETTE FIXTURE FIXTURE CITY AZ | 5.39   | TOKEN-WALLET
2026-08-17 | PFX*LAUNDRETTE FIXTURE FIXTURE CITY AZ | 5.91   | CHIP        
2026-08-21 | PFX*LAUNDRETTE FIXTURE FIXTURE CITY AZ | 37.34  | TOKEN-WALLET
```

Gold: `{"code": ["7211"]}`

## a-code-r3train-0941 (dispute, layout statement_first/trans_post, noise mixed_date_formats, superseded_document)

```text
=== Document 1 of 6: Statement extract, 07/05/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Jun Quillfeather
Card number: XXXX-XXXX-XXXX-8078
Statement date: 07/05/2026
Statement period: 06/05/2026 to 07/05/2026
All amounts in USD.

Trans date | Post date  | Description                          | Amount (USD)
-----------+------------+--------------------------------------+-------------
06/06/2026 | 06/06/2026 | HEARTH AND HARVE #1729 OH            | 100.08      
06/06/2026 | 06/07/2026 | ROADMARK FUEL SAMPLETON OH           | 49.74       
06/07/2026 | 06/09/2026 | COPPERLEAF GRILL SAMPLETON OH        | 72.09       
06/09/2026 | 06/11/2026 | CORNER BASKET GROCERY #5054 OH       | 72.08       
06/09/2026 | 06/11/2026 | SQ *TIDEWATER APPA SAMPLETON OH      | 97.55       
06/10/2026 | 06/11/2026 | COPPERLEAF GRILL SAMPLETON OH        | 76.56       
06/10/2026 | 06/11/2026 | SQ *ORCHARD TABLE CAFE SAMPLETON OH  | 41.26       
06/10/2026 | 06/12/2026 | PRAIRIE GAS AND GO #9319 OH          | 24.93       
06/12/2026 | 06/13/2026 | FIELDSTONE MARKET SAMPLETON OH       | 64.15       
06/13/2026 | 06/14/2026 | PINECREST FITNE pinecrest.example OH | 12.99       
06/15/2026 | 06/15/2026 | ROADMARK FUEL SAMPLETON OH           | 71.94       
06/14/2026 | 06/16/2026 | FIELDSTONE MARKET SAMPLETON OH       | 139.16      
06/15/2026 | 06/16/2026 | ROADMARK FUEL SAMPLETON OH           | 37.09       
06/16/2026 | 06/16/2026 | BRIGHTLOOM HOME GOODS SAMPLETON OH   | 439.16      
06/16/2026 | 06/18/2026 | JUNIPER NOODLE BA #7824 OH           | 70.24       
06/16/2026 | 06/18/2026 | PRAIRIE GAS AND GO #9319 OH          | 66.82       
06/17/2026 | 06/18/2026 | MARLOW SHOE CO SAMPLETON OH          | 239.16      
06/18/2026 | 06/18/2026 | PAYPAL *READWISE DIGIT SAMPLETON OH  | 12.99       
06/18/2026 | 06/18/2026 | SQ *SALTGRASS KITCHEN SAMPLETON OH   | 147.58      
06/19/2026 | 06/19/2026 | HARBORVIEW BISTRO SAMPLETON OH       | 189.02      
06/20/2026 | 06/22/2026 | KEYSTONE AUTO INSU 555-0122 OH       | 112.75      
06/21/2026 | 06/22/2026 | SQ *QUILLMARK OFFIC SAMPLETON OH     | 386.15      
06/22/2026 | 06/22/2026 | SQ *SALTGRASS KITCHEN SAMPLETON OH   | 193.25      
06/22/2026 | 06/23/2026 | SQ *SALTGRASS KITCHEN SAMPLETON OH   | 236.11      
06/24/2026 | 06/24/2026 | HEARTH AND HARVE #1729 OH            | 202.72      
06/24/2026 | 06/24/2026 | PAYMENT - THANK YOU                  | 749.09 CR   
06/24/2026 | 06/24/2026 | SP VOLTMERE TECH SAMPLETON OH        | 841.58      
06/25/2026 | 06/25/2026 | FIELDSTONE MARKET SAMPLETON OH       | 66.22       
06/23/2026 | 06/26/2026 | MERIDIAN CAR RE meridian.example OH  | 969.66      
06/26/2026 | 06/27/2026 | CORNER BASKET GROCERY #5054 OH       | 44.75       
06/27/2026 | 06/27/2026 | ROADMARK FUEL SAMPLETON OH           | 68.15       
06/27/2026 | 06/27/2026 | SQ *FERNHILL GARDEN CENTRE #4582 OH  | 367.10      
06/26/2026 | 06/28/2026 | COPPERLEAF GRILL SAMPLETON OH        | 224.55      
06/28/2026 | 06/29/2026 | LANTERN STREET DI #423 OH            | 230.85      
06/29/2026 | 06/29/2026 | SQ *FERNHILL GARDEN CENTRE #4582 OH  | 36.15       
06/29/2026 | 06/30/2026 | FIELDSTONE MARKET SAMPLETON OH       | 144.62      
06/29/2026 | 06/30/2026 | HARBORVIEW BISTRO SAMPLETON OH       | 18.87       
06/29/2026 | 06/30/2026 | PRAIRIE GAS AND GO #9319 OH          | 94.64       
06/30/2026 | 06/30/2026 | FIELDSTONE MARKET SAMPLETON OH       | 160.30      
06/30/2026 | 06/30/2026 | PURCHASE INTEREST CHARGE             | 0.96        
06/29/2026 | 07/01/2026 | BAYSIDE SUITES SAMPLETON OH          | 1,558.39    
07/01/2026 | 07/01/2026 | CEDAR AND PINE OUTFITTERS #3785 OH   | 435.79

=== Document 2 of 6: Branch visit note, July 22, 2026, Branch ===
BRANCH VISIT NOTE, 07/22/2026, banker Elena V.
Customer Jun Quillfeather visited the branch and asked to dispute card transactions.
Customer says: There is a charge from Voltmere Tech that I did not make.
Customer says: My card is still in my wallet; it looks like my card details were used on a website.
Customer says: I have not shared my card details with anyone and I have not lost my card.
Customer says: I have never shopped with Voltmere Tech and I have no account with them.
Account opened 09/20/2020.
Case reference CS-2026489-442 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 3 of 6: Web dispute form, 2026-07-27, Cardholder ===
Submitted: 07/27/2026
Name: Jun Quillfeather
Contact phone: (512) 555-0138
What happened: There are charges from Meridian Car Rental for 969.66 USD and Bayside Suites Hotel for 1,558.39 USD on June 29, 2026 that I did not make. My card is still in my wallet; it looks like my card details were used on a website. I only noticed when I went through my statement. I need to add to my dispute.
Anything else: I am travelling for work next week but can be reached by email.

=== Document 4 of 6: Bank letter, July 28, 2026, First Example Bank ===
Dear Jun Quillfeather,

We have received your dispute and are investigating it.
Your case reference is CS-2026273-857.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank

=== Document 5 of 6: Bank letter, 31 Jul 2026, First Example Bank ===
Dear Jun Quillfeather,

We have received your dispute and are investigating it.
This letter replaces our letter of 28 Jul 2026, which showed the wrong case reference.
Your case reference is CS-2026489-442.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank

=== Document 6 of 6: Card status screen, 2026-07-24, Attachment ===
Card XXXX-XXXX-XXXX-8078 status: BLOCKED
Block reason: suspected fraud
Blocked on: 07/22/2026
Replacement card ordered.
```

Gold: `{"code": ["DSP-FR-01"], "transaction_codes": ["DSP-FR-01", "DSP-FR-01", "DSP-FR-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-09-03", "notice_timely": "yes", "acknowledge_by": "2026-08-21", "resolve_by": "2026-10-20"}, {"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-09-03", "notice_timely": "yes", "acknowledge_by": "2026-08-21", "resolve_by": "2026-10-20"}, {"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-09-03", "notice_timely": "yes", "acknowledge_by": "2026-08-21", "resolve_by": "2026-10-20"}]}`

## a-code-r3train-0412 (settlement_break, layout screen, noise mixed_date_formats)

```text
=== Document 1 of 4: Settlement instruction summary, 2026-08-10, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE.................. BO26285393
INSTRUCTION STATUS............. LIVE - AWAITING SETTLEMENT
FUND / CLIENT.................. Mockford Pension Fund
EXECUTING BROKER............... Example Securities
SETTLEMENT TYPE................ Deliver vs payment (DVP)
ISIN........................... ZZVUQKPSIZF1
SECURITY....................... NOTREAL CAPITAL 5.0% 2031
QUANTITY....................... 258,000 FAMT
SETTLEMENT AMOUNT.............. 236,017.26
CURRENCY....................... GBP
TRADE DATE..................... 10 Aug 2026
INTENDED SETTLEMENT DATE....... 12 Aug 2026
SAFEKEEPING ACCOUNT............ SK19273366
COUNTERPARTY RECEIVING AGENT... FNRRZZY4001
PLACE OF SETTLEMENT (PSET)..... ICSDZZB1XXX
FRONT OFFICE TRADE ID.......... OMS-2071283
BOOK........................... FI-RATES-04
INSTRUCTION ENTERED BY......... PD74
MATCHING....................... Required (CSD matching)

=== Document 2 of 4: MT548-style status advice, 10/08/2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-08-10 21:58:08
{1:F01ZXUPZZW6XXXX0000000000}{2:O548ADIGZZO8XXXXN}{4:
:16R:GENL
:20C::SEME//CST2523739665
:23G:INST
:98C::PREP//20260810215724
:16R:LINK
:20C::RELA//BO26285393
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZVUQKPSIZF1
NOTREAL CAPITAL 5.0% 2031
:36B::SETT//FAMT/258000,
:19A::SETT//GBP236017,26
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260812
:98A::TRAD//20260810
:16R:SETPRTY
:95P::REAG//FNRRZZY4001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK19273366
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 4: sese.024-style status advice, 2026-08-10, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST3782788178</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-10T23:24:27Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO26285393</AcctOwnrTxId><AcctSvcrTxId>CST3782788178</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZVUQKPSIZF1</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>258000</FaceAmt></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">236017.26</Amt></SttlmAmt>
   <TradDt>2026-08-10</TradDt>
   <SttlmDt>2026-08-12</SttlmDt>
   <SfkpgAcct>SK19273366</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>ICSDZZB1XXX</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>FNRRZZY4001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 4: sese.024-style status advice, 12 Aug 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2811550080</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-12T16:46:09Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO26285393</AcctOwnrTxId><AcctSvcrTxId>CST2811550080</AcctSvcrTxId></TxId>
  <SttlmSts><Flng><Rsn><Cd><Cd>BLOC</Cd></Cd><AddtlRsnInf>SECURITIES BLOCKED FOR CORPORATE ACTION ELECTION PERIOD</AddtlRsnInf></Rsn></Flng></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZVUQKPSIZF1</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>258000</FaceAmt></SttlmQty>
   <SttlmDt>2026-08-12</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-CAH-01"]}`

## a-code-r3train-0377 (settlement_break, layout kv, noise out_of_order)

```text
=== Document 1 of 4: Settlement instruction summary, 18 May 2026, Settlement system export ===
Our reference: SI34157347
Instruction status: LIVE - AWAITING SETTLEMENT
Executing broker: Placeholt Execution
Settlement type: Receive vs payment (RVP)
ISIN: ZZY5T9MRU2D3
Security: PLACEHOLT ENERGY 1.75% 2036
Quantity: 18,218,000 FAMT
Settlement amount: 17,299,073.59
Currency: EUR
Trade date: 2026-05-18
Intended settlement date: 2026-05-20
Counterparty delivering agent: OSGVZZA4XXX
Place of settlement (PSET): CSDEZZF1
Front office trade ID: OMS-2160275
Book: FI-CREDIT-01
Instruction entered by: JR44
Matching: Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, 18 May 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC6684644240</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-18T14:04:20Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI34157347</AcctOwnrTxId><AcctSvcrTxId>GC6684644240</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>COUNTERPARTY DOES NOT KNOW THIS TRADE (DK)</AddtlRsnInf></Rsn><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZY5T9MRU2D3</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>18218000</FaceAmt></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">17299073.59</Amt></SttlmAmt>
   <TradDt>2026-05-18</TradDt>
   <SttlmDt>2026-05-20</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZF1</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>OSGVZZA4XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: MT548-style status advice, 18 May 2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-05-18 16:38:00
{1:F01RIISZZX4XXXX0000000000}{2:O548WATAZZW5XXXXN}{4:
:16R:GENL
:20C::SEME//GC2874105539
:23G:INST
:98C::PREP//20260518163515
:16R:LINK
:20C::RELA//SI34157347
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//COUNTERPARTY DOES NOT KNOW THIS TRADE (DK)
:16S:REAS
:16R:REAS
:24B::NMAT//SAFE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZY5T9MRU2D3
:36B::SETT//FAMT/18218000,
:98A::SETT//20260520
:16S:SETTRAN
-}

=== Document 4 of 4: sese.024-style status advice, 18 May 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC2393439940</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-18T12:12:44Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI34157347</AcctOwnrTxId><AcctSvcrTxId>GC2393439940</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZY5T9MRU2D3</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>18218000</FaceAmt></SttlmQty>
   <SttlmDt>2026-05-20</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-CPM-04", "SBR-SSI-04"]}`

## a-code-r3val-0110 (settlement_break, layout table, noise cancel_resend, correction, out_of_order)

```text
=== Document 1 of 9: Settlement instruction summary, 26 May 2026, Settlement system export ===
Field                        | Value
-----------------------------+-------------------------
Our reference                | SI42278977
Instruction status           | CANCELLED
Executing broker             | Placeholt Execution
Settlement type              | Deliver vs payment (DVP)
ISIN                         | ZZH35IIXIW27
Security                     | EXAMPLETON HOLDINGS COM
Quantity                     | 68788 UNITS
Settlement amount            | 26,916,056.52
Currency                     | EUR
Intended settlement date     | 28 May 2026
Safekeeping account          | SK30662291
Counterparty receiving agent | VFWCZZS7XXX
Place of settlement (PSET)   | ICSDZZB1XXX
Our custodian                | Custodian Bank Example
Front office trade ID        | TRD-4732390
Book                         | FI-GOVT-02
Instruction entered by       | AG89
Matching                     | Required (CSD matching)

=== Document 2 of 9: sese.024-style status advice, 27 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC3280503855</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-27T06:17:24Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI29123147</AcctOwnrTxId><AcctSvcrTxId>GC3280503855</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZH35IIXIW27</ISIN></FinInstrmId>
   <SttlmQty><Unit>68788</Unit></SttlmQty>
   <SttlmDt>2026-05-28</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 9: sese.024-style status advice, 26 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7501669950</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-26T13:49:00Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI42278977</AcctOwnrTxId><AcctSvcrTxId>GC7501669950</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANI</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZH35IIXIW27</ISIN></FinInstrmId>
   <SttlmQty><Unit>68788</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">26916056.52</Amt></SttlmAmt>
   <SttlmDt>2026-05-28</SttlmDt>
   <SfkpgAcct>SK30662291</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>ICSDZZB1XXX</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>VFWCZZS7XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 9: Settlement instruction summary, 26 May 2026, Settlement system export ===
Field                        | Value
-----------------------------+---------------------------
Our reference                | SI29123147
Instruction status           | LIVE - AWAITING SETTLEMENT
Replaces                     | SI42278977 (cancelled)
Executing broker             | Placeholt Execution
Settlement type              | Deliver vs payment (DVP)
ISIN                         | ZZH35IIXIW27
Security                     | EXAMPLETON HOLDINGS COM
Quantity                     | 68788 UNITS
Settlement amount            | 26,916,056.52
Currency                     | EUR
Intended settlement date     | 28 May 2026
Safekeeping account          | SK30662291
Counterparty receiving agent | PKYEZZT0XXX
Place of settlement (PSET)   | ICSDZZB1XXX
Our custodian                | Custodian Bank Example
Front office trade ID        | TRD-4732390
Book                         | FI-GOVT-02
Instruction entered by       | AG89 (amendment)
Matching                     | Required (CSD matching)

=== Document 5 of 9: sese.024-style status advice, 27 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC4097787330</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-27T01:06:35Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI29123147</AcctOwnrTxId><AcctSvcrTxId>GC4097787330</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZH35IIXIW27</ISIN></FinInstrmId>
   <SttlmQty><Unit>68788</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">26916056.52</Amt></SttlmAmt>
   <SttlmDt>2026-05-28</SttlmDt>
   <SfkpgAcct>SK30662291</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>ICSDZZB1XXX</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>PKYEZZT0XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 9: sese.024-style status advice, 27 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC3688733852</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-27T06:50:10Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI29123147</AcctOwnrTxId><AcctSvcrTxId>GC3688733852</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZH35IIXIW27</ISIN></FinInstrmId>
   <SttlmQty><Unit>68788</Unit></SttlmQty>
   <SttlmDt>2026-05-28</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 9: MT548-style status advice, 26 May 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-05-26 12:26:00 UTC
{1:F01DYKSZZY6XXXX0000000000}{2:O548YNKMZZN8XXXXN}{4:
:16R:GENL
:20C::SEME//GC1976565247
:23G:INST
:16R:LINK
:20C::RELA//SI42278977
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZH35IIXIW27
EXAMPLETON HOLDINGS COM
:36B::SETT//UNIT/68788,
:19A::SETT//EUR26916056,52
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260528
:16R:SETPRTY
:95P::REAG//VFWCZZS7XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK30662291
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 8 of 9: sese.024-style status advice, 26 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC5172149824</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-26T21:54:36Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI29123147</AcctOwnrTxId><AcctSvcrTxId>GC5172149824</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZH35IIXIW27</ISIN></FinInstrmId>
   <SttlmQty><Unit>68788</Unit></SttlmQty>
   <SttlmDt>2026-05-28</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 9 of 9: Desk chat, 27 May 2026, Settlements desk chat ===
[07:48] Yusuf Dummer: SI29123147 still on the exceptions list, EXAMPLETON HOLDINGS COM
[07:52] Yusuf Dummer: is it on the fails report yet?
[07:56] Dee Fixtureson: yes, it's on today's
[07:58] Dee Fixtureson: I thought ISD was 29 May 2026, trader told me that this morning
[07:59] Yusuf Dummer: hmm, will check with FO
[08:02] Cyrus Fictor: place of settlement differs, per the latest advice
[08:08] Yusuf Dummer: sent an SSI request to Placeholt Execution's ops team
[08:15] Cyrus Fictor: ok thanks
```

Gold: `{"code": ["SBR-SSI-03"]}`

## a-code-r3train-2249 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 4: Web dispute form, 04/02/2026, Cardholder ===
Submitted: 04/02/2026
Name: Vik Notreal
Contact phone: (702) 555-0163
What happened: I do not recognise the charge from Circuitry Outlet for 403.62 USD. My card is still in my wallet; it looks like my card details were used on a website. I have never shopped with Circuitry Outlet and I have no account with them.
Anything else: Please let me know what else you need from me.

=== Document 2 of 4: Secure app message, 2026-04-11, Cardholder ===
Secure message from Vik Notreal via mobile app, 11 Apr 2026
Topic: Dispute a transaction

I paid Northfield Electronics for 1,249.01 USD for a laptop that never arrived. I ordered it online. The order number was ORD-901305 and delivery was promised within a week. I need to add to my dispute. My budget is tight this month, so this matters to me.

=== Document 3 of 4: Statement extract, 2026-04-04, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Vik Notreal
Account reference: 54517946
Closing date: 2026-04-04
Statement period: 2026-03-05 to 2026-04-04
All amounts in USD.

Trans date | Post date  | Description                             | Amount (USD)
-----------+------------+-----------------------------------------+-------------
2026-03-06 | 2026-03-06 | HEARTH AND HARVEST FOODS SAMPLETON OH   | 134.91      
2026-03-06 | 2026-03-06 | SQ *COPPERLEAF GRILL SAMPLETON OH       | 195.75      
2026-03-07 | 2026-03-07 | CEDAR AND PINE OUTFITTERS SAMPLETON OH  | 78.07       
2026-03-07 | 2026-03-07 | SQ *COPPERLEAF GRILL SAMPLETON OH       | 64.60       
2026-03-07 | 2026-03-09 | BRIGHTCELL MOBIL SAMPLETON OH           | 35.00       
2026-03-09 | 2026-03-10 | QUILLMARK OFFICE SUPPLY SAMPLETON OH    | 55.27       
2026-03-10 | 2026-03-10 | PURCHASE INTEREST CHARGE                | 4.94        
2026-03-11 | 2026-03-11 | PAYMENT - THANK YOU                     | 1,018.45 CR 
2026-03-10 | 2026-03-12 | MARLOW SHOE CO #9077 OH                 | 398.35      
2026-03-11 | 2026-03-13 | JUNIPER NOODLE BAR #3547 OH             | 85.40       
2026-03-13 | 2026-03-15 | SQ *LANTERN STREET D SAMPLETON OH       | 34.80       
2026-03-15 | 2026-03-15 | HEARTH AND HARVEST FOODS SAMPLETON OH   | 124.86      
2026-03-15 | 2026-03-15 | PRAIRIE GAS AND GO #6991 OH             | 60.42       
2026-03-14 | 2026-03-16 | JUNIPER NOODLE BAR #3547 OH             | 228.75      
2026-03-16 | 2026-03-17 | JUNIPER NOODLE BAR #3547 OH             | 83.12       
2026-03-17 | 2026-03-18 | ROADMARK FUEL SAMPLETON OH              | 45.36       
2026-03-18 | 2026-03-18 | ROADMARK FUEL SAMPLETON OH              | 69.52       
2026-03-19 | 2026-03-19 | CIRCUITRY OUTLET SAMPLETON OH           | 403.62      
2026-03-19 | 2026-03-20 | CEDAR AND PINE OUTFITTERS SAMPLETON OH  | 367.95      
2026-03-20 | 2026-03-21 | CORNER BASKET GR SAMPLETON OH           | 33.20       
2026-03-20 | 2026-03-21 | SQ *COPPERLEAF GRILL SAMPLETON OH       | 90.47       
2026-03-20 | 2026-03-22 | PRAIRIE GAS AND GO #6991 OH             | 36.37       
2026-03-21 | 2026-03-23 | ROADMARK FUEL SAMPLETON OH              | 107.23      
2026-03-22 | 2026-03-24 | SQ *COPPERLEAF GRILL SAMPLETON OH       | 101.00      
2026-03-22 | 2026-03-24 | SQ *HARBORVIEW BISTRO #1234 OH          | 40.64       
2026-03-23 | 2026-03-24 | HEARTH AND HARVEST FOODS SAMPLETON OH   | 215.80      
2026-03-23 | 2026-03-24 | NORTHFIELD ELEC SAMPLETON OH            | 1,249.01    
2026-03-24 | 2026-03-24 | CORNER BASKET GR SAMPLETON OH           | 43.65       
2026-03-24 | 2026-03-24 | SALTGRASS KITCHEN SAMPLETON OH          | 195.17      
2026-03-23 | 2026-03-25 | CORNER BASKET GR SAMPLETON OH           | 15.37       
2026-03-23 | 2026-03-25 | FIELDSTONE MARKET SAMPLETON OH          | 154.11      
2026-03-24 | 2026-03-25 | HARBOURSIDE HOME harbourside.example OH | 52.10       
2026-03-25 | 2026-03-25 | BRIGHTLOOM HOME GOODS #1682 OH          | 322.19      
2026-03-24 | 2026-03-26 | PRAIRIE GAS AND GO #6991 OH             | 109.00      
2026-03-26 | 2026-03-26 | ROADMARK FUEL SAMPLETON OH              | 38.84       
2026-03-27 | 2026-03-27 | HEARTH AND HARVEST FOODS SAMPLETON OH   | 63.57       
2026-03-27 | 2026-03-28 | FIBREWAVE BROADBAND 555-0184 OH         | 54.99       
2026-03-28 | 2026-03-28 | FERNHILL GARDEN CE SAMPLETON OH         | 68.77       
2026-03-28 | 2026-03-29 | QUILLMARK OFFICE SUPPLY SAMPLETON OH    | 131.60      
2026-03-29 | 2026-03-30 | CORNER BASKET GR SAMPLETON OH           | 78.99       
2026-03-29 | 2026-03-30 | HEARTH AND HARVEST FOODS SAMPLETON OH   | 70.16       
2026-03-30 | 2026-03-31 | TIDEWATER APPARE #8725 OH               | 32.34       
2026-03-31 | 2026-03-31 | ROADMARK FUEL SAMPLETON OH              | 28.28

=== Document 4 of 4: Bank acknowledgement letter, 5 Apr 2026, First Example Bank ===
Dear Vik Notreal,

We have received your dispute and are looking into it.
Your case reference is CS-2026834-317.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-GS-01", "DSP-FR-01"], "transaction_codes": ["DSP-FR-01", "DSP-GS-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-06-03", "notice_timely": "yes", "acknowledge_by": "2026-05-02", "resolve_by": "2026-07-01"}, {"code": "DSP-GS-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-06-03", "notice_timely": "yes", "acknowledge_by": "2026-05-02", "resolve_by": "2026-07-01"}]}`

## a-code-r3train-2016 (mcc, layout three_docs, noise processing_history, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, 2026-08-25, Underwriting queue ===
Legal name: Fakenham-Lowe & Sons LLC
Doing business as (DBA): Stubbington & Templeby Day Spa
Business address: 8093 Fixture Way, Stubbsville, GA
Ownership type: LLC
Years in business: 8
Principal: Xia Fakenham-Lowe
Phone: (770) 555-0166
Email: info@stubbingtontemplebydayspa.example
Description of business: Beauty therapies.
Average ticket: $104.40
Projected annual card volume: $617,000
Sales channels: card present 95%, card not present 5%

Prior processing history (from statements on file):
Month    | Sales count | Volume     | Chargebacks | Refunds
---------+-------------+------------+-------------+--------
Aug 2025 | 389         | $36,640.65 | 0           | 9      
Sep 2025 | 652         | $67,772.11 | 0           | 11     
Oct 2025 | 300         | $34,247.45 | 0           | 2      
Nov 2025 | 306         | $35,425.80 | 1           | 1      
Dec 2025 | 456         | $45,977.78 | 0           | 7      
Jan 2026 | 557         | $52,944.76 | 1           | 3      
Feb 2026 | 369         | $42,366.11 | 0           | 8      
Mar 2026 | 649         | $69,980.26 | 1           | 4      
Apr 2026 | 434         | $45,677.81 | 0           | 7      
May 2026 | 306         | $31,382.92 | 2           | 4      
Jun 2026 | 358         | $38,244.79 | 0           | 6      
Jul 2026 | 459         | $50,522.76 | 0           | 8      

Underwriter notes:
- Business banking account verified against a voided check.
- Principal credit check passed; no adverse filings found.
- Site inspection completed; premises consistent with the description.

=== Document 2 of 3: Website excerpt, 2026-08-24, www.stubbingtontemplebydayspa.example ===
Stubbington & Templeby Day Spa is locally owned and has operated from Stubbsville since 2018. Our team looks forward to serving you.

Our products and services:
- Popular: beauty therapies
- Spa treatments: $25 and up

Frequently asked questions:
Is there parking? Yes, free parking at the rear of the building.
Do you deliver? Yes, locally. Ask us about anything further out.
Do you offer gift vouchers? Yes, in any amount.

Customer reviews (from our site):
"Good experience with the beauty therapies. Would come back." - K. D., Stubbsville
"Second order with them for spa treatments. No problems either time." - N. C.

Questions? Call us at (770) 555-0166 or email info@stubbingtontemplebydayspa.example.
Free parking at the rear of the building.

=== Document 3 of 3: Sample transaction descriptors, 2026-08-25, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                               | Amount | Entry   
-----------+------------------------------------------+--------+---------
2026-07-11 | STUBBINGTON & TEMPLEBY DA STUBBSVILLE GA | 417.60 | CTLS    
2026-07-14 | STUBBINGTON & TEMPLEBY DA STUBBSVILLE GA | 417.60 | MAG     
2026-07-18 | STUBBINGTON & TEMPLEBY DA STUBBSVILLE GA | 30.88  | CTLS    
2026-07-23 | STUBBINGTON & TEMPLEBY DA STUBBSVILLE GA | 105.12 | CNP-ECOM
2026-07-27 | STUBBINGTON & TEMPLEBY DA STUBBSVILLE GA | 216.57 | CTLS
```

Gold: `{"code": ["7298"]}`

## a-code-r3train-0558 (mcc, layout app_and_samples, noise processing_history)

```text
=== Document 1 of 2: Merchant application summary, 2026-08-09, Underwriting queue ===
Legal name: Demoworth Inc.
Doing business as (DBA): Mockford & Stubbington Theatre Box Office
Business address: 8424 Example Street, Notrealton, NC
Ownership type: S corporation
Years in business: 31
Principal: Cyrus Demoworth
Phone: (919) 555-0120
Email: info@mockfordstubbingtontheatreboxoffice.example
Description of business: Theater tickets, plus concert tickets.
Average ticket: $381.39
Projected annual card volume: $1,297,000
Sales channels: card present 60%, card not present 40%

Prior processing history (from statements on file):
Month    | Sales count | Volume      | Chargebacks | Refunds
---------+-------------+-------------+-------------+--------
Aug 2025 | 232         | $98,854.22  | 0           | 3      
Sep 2025 | 192         | $69,042.56  | 1           | 1      
Oct 2025 | 258         | $106,882.44 | 1           | 6      
Nov 2025 | 271         | $103,433.39 | 1           | 3      
Dec 2025 | 227         | $89,133.18  | 0           | 3      
Jan 2026 | 233         | $87,969.19  | 0           | 5      
Feb 2026 | 286         | $96,094.46  | 1           | 0      
Mar 2026 | 194         | $83,134.54  | 1           | 3      
Apr 2026 | 197         | $77,151.35  | 2           | 2      
May 2026 | 343         | $124,285.73 | 1           | 6      
Jun 2026 | 327         | $139,160.45 | 0           | 5      
Jul 2026 | 257         | $104,777.69 | 1           | 3

=== Document 2 of 2: Sample transaction descriptors, 2026-08-09, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                              | Amount | Entry       
-----------+-----------------------------------------+--------+-------------
2026-07-25 | MOCKFORD & STUBBINGTON TH NOTREALTON NC | 241.17 | TOKEN-WALLET
2026-07-27 | MOCKFORD & STUBBINGTON TH NOTREALTON NC | 902.55 | CHIP        
2026-07-29 | MOCKFORD & STUBBINGTON TH NOTREALTON NC | 20.95  | CNP-ECOM    
2026-08-01 | MOCKFORD & STUBBINGTON TH NOTREALTON NC | 153.74 | CNP-ECOM    
2026-08-05 | MOCKFORD & STUBBINGTON TH NOTREALTON NC | 106.52 | CHIP        
2026-08-08 | MOCKFORD & STUBBINGTON TH NOTREALTON NC | 113.37 | CNP-ECOM    
2026-08-08 | MOCKFORD & STUBBINGTON TH NOTREALTON NC | 75.27  | CHIP        
2026-08-08 | MOCKFORD & STUBBINGTON TH NOTREALTON NC | 143.83 | MOTO
```

Gold: `{"code": ["7922"]}`
