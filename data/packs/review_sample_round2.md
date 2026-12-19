# Review sample

10 items per pack drawn with seed 20261210 for review round 10. Verdicts are in data/REVIEW.md.

## a-code-r2ctrain-0349 (mcc, missing, email)

```text
From: vik.notreal@example.net
To: mcc-review@example.com
Date: August 10, 2026
Subject: Boarding check

New sub-merchant boarded under our aggregator program.

Descriptor: PP-ZZ*ORDER 7492-20
Location: Mockburg, PA
Expected average ticket: $144.00
Business description: pending, questionnaire not returned.

Best,
Vik

-----Original Message-----
From: Merchant Services <merchantservices@example.com>
Sent: Friday, July 25, 2025 3:10 PM
Subject: Statement preferences

Your merchant statements will now be sent by email instead of post.
```

Gold: `{"code": "UNKNOWN"}`

Meta: `{"workflow": "3A", "difficulty": "missing", "renderer": "email", "linked_codes": {"mcc": "UNKNOWN"}, "r2_style": ["quoted_thread"]}`

## a-code-r2ctrain-0945 (mcc, adversarial, call_note)

```text
CALL NOTE | agent: agent 423 | caller: Quin Quillfeather | 2026-05-16 13:17
- New merchant called to confirm its category before going live.
- Merchant descriptor: AGGR*SECURITY SERVICES EXAMPLEPORT INC (Exampleport WA).
- Merchant says: We bought the business and kept its old name, but we no longer offer private investigation. Our business is tool and machinery rental.
- Ticket logged for the merchant team.
```

Gold: `{"code": "7394"}`

Meta: `{"workflow": "3A", "difficulty": "adversarial", "renderer": "call_note", "linked_codes": {"mcc": "7394"}, "distractor_code": "7393", "r2_style": []}`

## a-code-r2ctrain-0355 (dispute, missing, call_note)

```text
CALL NOTE | agent: Pia (ext 422) | caller: Bram Testwood | 2026-08-16 22:38
Caller verified (DOB + last4).
Cust says: I need to talk to someone about a charge.
Provisional credit discussed.
Callback offered.
```

Gold: `{"code": "UNKNOWN"}`

Meta: `{"workflow": "3A", "difficulty": "missing", "renderer": "call_note", "linked_codes": {"dispute_category": "UNKNOWN"}, "r2_style": ["note_tail", "bullets"]}`

## a-code-r2ctrain-1705 (mcc, noisy, auth_log)

```text
[CRM] Case record - printed copy
AUTH_TS=2026-02-16T01:20:55Z
MERCH_DESC=DRAFTWELL LAWN SUPPLIES
MERCH_CITY=EXAMPLEPORT
MERCH_ST=WA
AMT=USD 71.12
ENTRY=CHIP
TERM_ID=T293678
RESP=APPROVED
ANALYST_NOTE=Acquirer fie lists the biz as plants and seeds.
-- end of record --
```

Gold: `{"code": "5261"}`

Meta: `{"workflow": "3A", "difficulty": "noisy", "renderer": "auth_log", "linked_codes": {"mcc": "5261"}, "r2_style": ["export_wrapper"]}`

## a-code-r2ctrain-2001 (dispute, clean, chat)

```text
CHAT TRANSCRIPT
[19:31] Agent: Hello, thanks for reaching out. What can I do for you today?
[19:32] Avery: Hi, I'd like to question a payment.
[19:33] Avery: I'm disputing it because an overdraft fee was applied even though there were sufficient funds.
[19:34] Avery: I expect this to be fixed promptly.
[19:36] Avery: It's the March 7, 2026 OVERDRAFT FEE $38.52 (account ending 8629).
[19:38] Agent: Got it, I'll make a note of that.
```

Gold: `{"code": "DSP-AC-06"}`

Meta: `{"workflow": "3A", "difficulty": "clean", "renderer": "chat", "linked_codes": {"dispute_category": "DSP-AC-06"}, "regulation": "Reg E and Reg Z", "rail": "both", "r2_style": [], "paraphrased": "gpt-oss-120b", "paraphrase_key": "843d9c5706ed139697e88dda9d856b8f193b580f9b39b3058fc6900e57921a87"}`

## a-code-r2ctrain-2324 (settlement_break, noisy, swift)

```text
MT548 settlement status (excerpt)
:16R:GENL
:20C::SEME//TRD69648041
:23G:INST
:16S:GENL
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//STATUS NARRATIVE: CROSS-BORDER REALIGNMENT NOT COMPLETE.
:16S:REAS
:16S:STAT
:16R:SETTRAN
:35B:ISIN ZZ7WKY5S6R55
:36B::SETT//UNIT/24200,
:98A::TRAD//20260209
:98A::SETT//20260211
:95P::DEAG//TRUFZZW0
:16S:SETTRAN
Ops comment: Please see the pending slmt below.
```

Gold: `{"code": "SBR-SEC-06"}`

Meta: `{"workflow": "3B", "difficulty": "noisy", "renderer": "swift", "linked_codes": {"settlement_break_reason": "SBR-SEC-06"}, "typical_desk": "Settlements", "r2_style": []}`

## a-code-r2ctrain-2382 (dispute, noisy, call_note)

```text
CALL NOTE | agent: Nia (ext 290) | caller: Nia Placeholt | 2026-04-10 21:26
* Caller verified (DOB + last4).
* Cust says: Hi, I want to qery a payment.
* Basicallly, the ATM took the money from my account but gave me nothing.
* pls investigate and put this right.
* Txn confirmed with caller: ATM WITHDRAWAL 2026-03-26 ATM #7483 300.00 USD (account ending 8813)
* Dispute form sent.
```

Gold: `{"code": "DSP-AC-02"}`

Meta: `{"workflow": "3A", "difficulty": "noisy", "renderer": "call_note", "linked_codes": {"dispute_category": "DSP-AC-02"}, "regulation": "Reg E", "rail": "debit", "r2_style": ["bullets"]}`

## a-code-r2ctrain-0768 (settlement_break, noisy, ocr)

```text
-- exported from ticketing tool --
OPS BREAK NOTE
Ticket: BRK-2026-866490
Desk: Settlements
Trade ref: TRD86995809
ISIN: ZZI5'KOI770O5
Qty: 35,300
Trade date: 08/19/2026
ISD: 08/20/2026
Type: RVP
stlmt amt: $2,976,496.00
Cpty BIC: GCSQZZY9XXX
Notes: pls see the pending settlement below. Agent comment - pending in our outbound queue.
Printed by: ops user 423
```

Gold: `{"code": "SBR-OPS-02"}`

Meta: `{"workflow": "3B", "difficulty": "noisy", "renderer": "ocr", "linked_codes": {"settlement_break_reason": "SBR-OPS-02"}, "typical_desk": "Settlements", "r2_style": ["export_wrapper"]}`

## a-code-r2cval-0124 (settlement_break, clean, form)

```text
OPS BREAK NOTE 
Ticket: BRK-2026-713173 
Desk: Trade support
Trade ref: TRD17242895
ISIN: ZZ7ZO0XTCX46
Qty: 73,800
Trade date: 2026-05-13
ISD: 2026-05-15
Type: FOP
Cpty BIC: BQSXZZL2001
Notes: Please see the pending settlement below. Break reason as reported: wrong settle date on our side. Next check 14:00.
```

Gold: `{"code": "SBR-TDM-06"}`

Meta: `{"workflow": "3B", "difficulty": "clean", "renderer": "form", "linked_codes": {"settlement_break_reason": "SBR-TDM-06"}, "typical_desk": "Trade support", "r2_style": ["whitespace"]}`

## a-code-r2ctrain-1790 (mcc, adversarial, form)

```text
Ticket #974173 | Queue: Card servicing | Priority: P4
MERCHANT ONBOARDING FORM
Application ID: ONB-818899
DBA / descriptor: NULLBERG & NOTREAL HARDWARE STORE #2051
Address: 9603 Specimen Place, Synthfield, IL 00014
Contact phone: (312) 555-0132
Average ticket: $81.00
Business description: We kept the trading name from the previous owner's business; we do not offer hand tools and hardware. What we do: plants and seeds.
Printed by: ops user 376
```

Gold: `{"code": "5261"}`

Meta: `{"workflow": "3A", "difficulty": "adversarial", "renderer": "form", "linked_codes": {"mcc": "5261"}, "distractor_code": "5251", "r2_style": ["export_wrapper", "whitespace"]}`

## a-extract-r2ctrain-0208 (settlement, clean, swift)

```text
-- exported from ticketing tool --
Message: MT548 (synthetic training sample)
{1:F01IEEDZZZ2XXXX0000000000}{2:O548BLRRZZD1XXXXN}{4:
:16R:GENL
:20C::SEME//CST93111721
:23G:INST
:16R:LINK
:20C::RELA//ORD-722071
:16S:LINK
:16R:STAT
:25D::SETT//PENF
:16R:REAS
:24B::PENF//NARR
:70D::REAS//Using an obsolete instruction for this broker
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZDYGUIB0GV7
:36B::SETT//FAMT/44000,
:19A::SETT//GBP44066,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260921
:98A::TRAD//20260917
:16R:SETPRTY
:95P::REAG//JYYPZZP6001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//YAHJZZW7XXX
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"message_type": "MT548", "sender_reference": "CST93111721", "related_reference": "ORD-722071", "isin": "ZZDYGUIB0GV7", "quantity": "44000", "settlement_date": "2026-09-21", "trade_date": "2026-09-17", "counterparty_bic": "JYYPZZP6001", "place_of_settlement": "YAHJZZW7XXX", "status": "failed", "reason_text": "Using an obsolete instruction for this broker", "settlement_amount": "44066.00", "currency": "GBP"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-SSI-02"}, "expected_pset": "YAHJZZW7XXX", "expected_counterparty_bic": "OAWGZZW5XXX", "expected_quantity": "44000", "market": "UK", "variant": "clean", "r2_style": ["export_wrapper"]}`

## a-extract-r2cval-0101 (dispute, clean, call_note)

```text
=== Cardholder narrative ===
CALL NOTE | agent: Esme (desk 23) | caller: Yusuf Demoworth | 07/16/2026
o Caller is asking about their credit card ending in 1690.
o Caller said: "Please send me the receipt or sales slip for the $297.26 charge from Nullberg Outfitters on 06/28/2026, so I can check whether it is right. I would like a copy of the sales record for this charge. I contacted Nullberg Outfitters on 07/14/2026 and they never replied. Please look into it and let me know."

=== Transaction record ===
Transaction date: 06/28/2026
Posting date: 06/30/2026
Card: XXXX-XXXX-XXXX-1690
Card type: Credit
Merchant: NULLBERG OUTFITTERS
Amount: 297.26
Currency: USD
Auth code: 296882
Callback offered.
```

Gold: `{"cardholder_name": "Yusuf Demoworth", "card_last4": "1690", "transaction_date": "2026-06-28", "posting_date": "2026-06-30", "amount": "297.26", "currency": "USD", "merchant_name": "Nullberg Outfitters", "notice_date": "2026-07-16", "card_rail": "credit", "claimed_issue": "other", "merchant_response": "no_response", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-ST-03"}, "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(6)", "notice_date": "2026-07-16", "statement_date": "2026-07-12", "statement_deadline": "2026-09-10", "transaction_date": "2026-06-28", "card_rail": "credit", "locale": "US", "narrative_style": "call_note", "variant": "clean", "r2_style": ["note_tail", "bullets"]}`

## a-extract-r2ctrain-1032 (dispute, noisy, ocr)

```text
Work item 629424 (Disputes)
=== Cardholder narrative ===
Mara Specimen
2262 Placeholder Avenue
Notrealton, NC 00098

2026-04-10

Sample Federal Credit Union
Card Disputes
PO Box 0001

Dear Sir or Madam,

I am writing about my credit card ending in 0532.

At Quillfeather Auto Repair on 2026-03-31 I agreed to pay $1,446.37, but I was charged USD 1522.06.

My receipt shows the lower amount.

Please refund the difference.

Sincerely,
Mara Specimen

=== Transaction record ===
TXN DT: 2026-03-31
PST DT: 2026-04-01
CARD: XXXX-XXXX-XXXX-0532
CARD TYPE: Credit
MRCH: QUILLFEATHER AUTO REPAIR
AMT: 1,522.06
CCY: USD
AUTH: 316827
```

Gold: `{"cardholder_name": "Mara Specimen", "card_last4": "0532", "transaction_date": "2026-03-31", "posting_date": "2026-04-01", "amount": "1522.06", "currency": "USD", "merchant_name": "Quillfeather Auto Repair", "notice_date": "2026-04-10", "card_rail": "credit", "claimed_issue": "wrong_amount", "merchant_response": "UNKNOWN", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-AC-01"}, "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(2)", "notice_date": "2026-04-10", "statement_date": "2026-04-28", "statement_deadline": "2026-06-27", "transaction_date": "2026-03-31", "card_rail": "credit", "locale": "US", "narrative_style": "letter", "variant": "noisy", "r2_style": ["export_wrapper"]}`

## a-extract-r2ctrain-0421 (dispute, noisy, ocr)

```text
=== Cardholder narrative === 
Dana Samplefield 
44 Demo Drive
Sampleham
ZZ99 9N.B

03/04/2026

Example Bank
Card Disputes
PO Box 0001

Dear Sir or Madam,

I am writing about my debit card ending in 7165.

I paid Exampleton Garden Center GBP 36.21 on 04/03/2026 for an order that never arrived, and the delivery date has long passed.

Nothing was left with a neighbour or at the front desk.

Please refund the charge.

Yours faithfully,
Dana Samplefield

=== Transaction record ===
TXN DT: 04/03/2026
PST DT: 05/03/2026
CARD: XXXX-XXXX-XXXX-7165
CARD TYPE: Debit
MRCH: EXAMPLETON GARDEN CENTER
AMT: 36.21
CCY: GBP
AUTH: 305833

=== Merchant response ===
From: support@exampletongardencenter.example.com
To: dana20@example.org
Date: 30/03/2026
Subject: Re: your order with Exampleton Garden Center

We have reviewed your request and are unable to offer a refund. Our records show the order was fulfilled in line with our terms.
```

Gold: `{"cardholder_name": "Dana Samplefield", "card_last4": "7165", "transaction_date": "2026-03-04", "posting_date": "2026-03-05", "amount": "36.21", "currency": "GBP", "merchant_name": "Exampleton Garden Center", "notice_date": "2026-04-03", "card_rail": "debit", "claimed_issue": "not_received", "merchant_response": "declined", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-GS-01"}, "regulation": "Card network rules", "reg_ref": "", "notice_date": "2026-04-03", "statement_date": "2026-03-11", "statement_deadline": "UNKNOWN", "transaction_date": "2026-03-04", "card_rail": "debit", "locale": "UK", "narrative_style": "letter", "variant": "noisy", "r2_style": ["whitespace"]}`

## a-extract-r2ctrain-0729 (descriptor, missing, form)

```text
-- exported from ticketing tool --
Raw descriptor: NULLBERG CIVIC ASSOCIATION MEMBERSHIP 7025550139
Amount: 350.48
Date: 2026-09-20
[end of export]
```

Gold: `{"merchant_name": "Nullberg Civic Association", "aggregator": "none", "city": "UNKNOWN", "state": "UNKNOWN", "country": "UNKNOWN", "phone": "702-555-0139", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "recurring", "descriptor_type": "direct"}`

Meta: `{"workflow": "3A", "linked_codes": {"mcc": "8641"}, "amount": "350.48", "locale": "US", "variant": "no_location", "r2_style": ["export_wrapper"]}`

## a-extract-r2ctrain-2101 (dispute, missing, letter)

```text
=== Cardholder narrative ===
Gale Draftwell
5974 Example Street
Sampleton, OH 00023

Example Bank
Card Disputes
PO Box 0001

Dear Sir or Madam,

I'm writing regarding my debit card ending in 5058.

On 05/04/2026 I was charged USD 13.08 by Fakenham-Lowe Hardware. The item I received is a different model and size than what was shown on their website.

It's still sealed in its original packaging, and I'm ready to return it.

I reached out to Fakenham-Lowe Hardware on 05/08/2026 but got no response.

Please issue a refund for this charge.

Sincerely,
Gale Draftwell

=== Transaction record ===
Transaction date: 05/04/2026
Posting date: 05/06/2026
Card: XXXX-XXXX-XXXX-5058
Card type: Debit
Merchant: FAKENHAM-LOWE HARDWARE
Amount: 13.08
Currency: USD
Auth code: 413729
```

Gold: `{"cardholder_name": "Gale Draftwell", "card_last4": "5058", "transaction_date": "2026-05-04", "posting_date": "2026-05-06", "amount": "13.08", "currency": "USD", "merchant_name": "Fakenham-Lowe Hardware", "notice_date": "UNKNOWN", "card_rail": "debit", "claimed_issue": "not_as_described", "merchant_response": "no_response", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-GS-03"}, "regulation": "Card network rules", "reg_ref": "", "notice_date": "2026-05-14", "statement_date": "2026-05-07", "statement_deadline": "UNKNOWN", "transaction_date": "2026-05-04", "card_rail": "debit", "locale": "US", "narrative_style": "letter", "variant": "notice", "r2_style": [], "paraphrased": "gpt-oss-120b", "paraphrase_key": "3924975a73b608dfb731e8f47b7ae8f7952a80829563ec38c5b82c19970ab646"}`

## a-extract-r2ctrain-0683 (dispute, clean, email)

```text
=== Cardholder narrative ===
From: mashgrovetest@example.net
To: card.disputes@example.com
Date: 05/16/2026
Subject: Disputed charge Fictor Travel Co

Hello,

I am writing about my credit card ending in 0471.

At Fictor Travel Co on 04/26/2026 I agreed to pay USD 498.61, but I was charged $799.52.

Nobody told me about any extra charge.

My receipt shows the lower amount.

Fictor Travel Co emailed me on 04/29/2026 to say they had processed a refund, but it has still not reached my account.

Please refund the difference.

Regards,
Milo Ashgrove-Test

=== Transaction record ===
Transaction date | Posting date | Card                | Card type | Merchant         | Amount | Currency | Auth code
-----------------+--------------+---------------------+-----------+------------------+--------+----------+----------
04/17/2026       | 04/18/2026   | XXXX-XXXX-XXXX-0471 | Credit    | TEMPLEBY BOOKS   | 10.60  | USD      | 618864   
04/26/2026       | 04/28/2026   | XXXX-XXXX-XXXX-0471 | Credit    | FICTOR TRAVEL CO | 799.52 | USD      | 274525

=== Merchant response ===
From: support@fictortravelco.example.com
To: mashgrovetest@example.net
Date: 04/29/2026
Subject: Re: your booking with Fictor Travel Co

We have reviewed your request and processed a refund of USD 300.91 to the card ending 0471. Please allow 5 to 10 business days.
```

Gold: `{"cardholder_name": "Milo Ashgrove-Test", "card_last4": "0471", "transaction_date": "2026-04-26", "posting_date": "2026-04-28", "amount": "799.52", "currency": "USD", "merchant_name": "Fictor Travel Co", "notice_date": "2026-05-16", "card_rail": "credit", "claimed_issue": "wrong_amount", "merchant_response": "accepted", "refund_amount": "300.91"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-AC-01"}, "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(2)", "notice_date": "2026-05-16", "statement_date": "2026-05-08", "statement_deadline": "2026-07-07", "transaction_date": "2026-04-26", "card_rail": "credit", "locale": "US", "narrative_style": "email", "variant": "clean", "r2_style": ["none:check_item"]}`

## a-extract-r2ctrain-0657 (settlement, missing, swift)

```text
Message: MT548 (synthetic training sample) 
{1:F01TCXUZZX5XXXX0000000000}{2:O548NQXGZZV3XXXXN}{4: 
:16R:GENL
:20C::SEME//OPS40076507
:23G:INST
:16R:LINK
:20C::RELA//INS-381744
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//Past the payment system cut-off
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZT4PN828H98
:36B::SETT//FAMT/75000,
:19A::SETT//EUR75315,00
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20261014
:16R:SETPRTY
:95P::DEAG//OOMRZZC9001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//JUBKZZW9001
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"message_type": "MT548", "sender_reference": "OPS40076507", "related_reference": "INS-381744", "isin": "ZZT4PN828H98", "quantity": "75000", "settlement_date": "2026-10-14", "trade_date": "UNKNOWN", "counterparty_bic": "OOMRZZC9001", "place_of_settlement": "JUBKZZW9001", "status": "pending", "reason_text": "Past the payment system cut-off", "settlement_amount": "75315.00", "currency": "EUR"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-CSH-04"}, "expected_pset": "JUBKZZW9001", "expected_counterparty_bic": "OOMRZZC9001", "expected_quantity": "75000", "market": "BOTH", "variant": "no_trade", "r2_style": ["whitespace"]}`

## a-extract-r2ctrain-0033 (settlement, noisy, email)

```text
From: settlement.ops@custodian.example.com
To: middle.office@example.org
Date: 17 Apr 2026
Subject: settlement breeak ZZU5RFEJEOO4 our ref OPS98178247

hello team,

please see the settlement break below (our ref OPS98178247, your ref CLI-682632).

isin: ZZU5RFEJEOO4
quantity: 99,750 units
trade date: 15 apr 20226
settlement datte: 17 Apr 2026
settlement amount: GBP 2,470,807.50
settlement typpe: receipt against payment
counterparty (DEAG): ODLWZZJ8XXX
place of settlement (PSET): FNJCZZK3

Status: pending settlement.
Reason: Agent will not extend more credit today

please check your instruction and amend or confirm.

settlements operations
custodian ops dessk, bic iqitzz9
```

Gold: `{"message_type": "email", "sender_reference": "OPS98178247", "related_reference": "CLI-682632", "isin": "ZZU5RFEJEOO4", "quantity": "99750", "settlement_date": "2026-04-17", "trade_date": "2026-04-15", "counterparty_bic": "ODLWZZJ8XXX", "place_of_settlement": "FNJCZZK3", "status": "pending", "reason_text": "Agent will not extend more credit today", "settlement_amount": "2470807.50", "currency": "GBP"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-CSH-02"}, "expected_pset": "FNJCZZK3", "expected_counterparty_bic": "ODLWZZJ8XXX", "expected_quantity": "99750", "market": "UK", "variant": "noisy", "r2_style": []}`

## a-extract-r2ctrain-1705 (descriptor, noisy, ocr)

```text
Raw descriptor: MOCKFORD   GAMES   DEN   STORE   0406   TESTVILLE   TX
Amount: 732.27
Date: 2026-02-02
```

Gold: `{"merchant_name": "Mockford Games Den", "aggregator": "none", "city": "Testville", "state": "TX", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "0406", "channel": "in_store", "descriptor_type": "direct"}`

Meta: `{"workflow": "3A", "linked_codes": {"mcc": "5945"}, "amount": "732.27", "locale": "US", "variant": "noisy", "r2_style": []}`

## b-code-r2ctrain-1937 (peril, clean, call_note)

```text
CALL NOTE | FNOL-2026-329646 | handler: claims desk | caller: broker
BROKER CALLED FOR THE INSURED .... a propane tank exploding on 2026-08-14, affecting the roof. Estimate $38,000. Claim set up.
Call transferred to back office.
```

Gold: `{"code": "PRL-FIR-07"}`

Meta: `{"workflow": "3D", "difficulty": "clean", "r2_style": ["note_tail", "kv_separator"]}`

## b-code-r2ctrain-0495 (complaint_uk, missing, form)

```text
SUBMITTED - 14 March 2026
NAME - Femi Samplefield
PHONE - 07700 900009
CHANNEL - web form
WHAT HAPPENED - I am really unhappy with the way I have been treated.

Please call me back as soon as possible. My reference is CMP-2026-160755.
DESIRED RESOLUTION - Compensation
```

Gold: `{"code": "UNKNOWN"}`

Meta: `{"workflow": "3C", "difficulty": "missing", "r2_style": ["kv_separator"]}`

## b-code-r2ctrain-2020 (lob, clean, form)

```text
[CRM] Case record - printed copy
Ref: SUB-2026-456050
Broker: Demo Insurance Agency
Summary: Application received January 16, 2026. Applicant: Hana Pseudon for the Pseudon household. Cover requested: a family vacation overseas. Requested limit $10,000.
Page 1 of 1
```

Gold: `{"code": "LOB-TRV"}`

Meta: `{"workflow": "3D", "difficulty": "clean", "r2_style": ["export_wrapper"]}`

## b-code-r2ctrain-1496 (lob, clean, form)

```text
Ref: SUB-2026-322797 
Broker: Example Brokers LLC 
Summary: Broker note 09/29/2026: client is a roofing contractor looking to place vehicles owned by the business and driven by staff. Prior carrier non-renewed.
```

Gold: `{"code": "LOB-CA"}`

Meta: `{"workflow": "3D", "difficulty": "clean", "r2_style": ["whitespace"]}`

## b-code-r2cval-0051 (complaint_us, noisy, ocr)

```text
Ticket #796038 | Queue: Complaints intake | Priority: P4
Ivo Demoworth
5729 Test Court
Testville TX 00045

08/30/2026

Complaints Team
Example Financial Inc.

To whom it may concern,

Hello, I'm hoping someone can finally look at the payroll card my employer uses. As far as I can tell, your team won't send me my balance after closing. On top of that, I can't activate the card. The amount involved is 863.15 USD. Pls look into it and put it right.

Thanks,
Ivo Demoworth
```

Gold: `{"code": "CFPB-PP-003"}`

Meta: `{"workflow": "3C", "difficulty": "noisy", "r2_style": ["export_wrapper"]}`

## b-code-r2ctrain-0190 (lob, adversarial, form)

```text
Ticket #583963 | Queue: Underwriting intake | Priority: P1
Previous submission (declined 2021) was for a family vacation overseas. Renewal summary - policyholder: Tova Fictor for the Fictor household. Policy covers the home we own, including the detached shed. Expiring premium $4,025.57; renewal date January 11, 2026.
Record locked for editing by another user.
```

Gold: `{"code": "LOB-HO"}`

Meta: `{"workflow": "3D", "difficulty": "adversarial", "r2_style": ["export_wrapper"]}`

## b-code-r2ctrain-0989 (complaint_us, clean, form)

```text
[scanned copy]
Submitted: 2026-08-23
Name: Rhea Testwood
Phone: (808) 555-0174
Channcl: web form
What happened: Filing this because nobody in the app cha't could help with the student loan servicer. Your company says I don't qualify for a lower payment, and nobody has explained why. On top of that, my loans went into default while I asked for help. I have uploaded screenshots. Please look into it and put it right.
Desired resolution: Fix it
```

Gold: `{"code": "CFPB-SL-002"}`

Meta: `{"workflow": "3C", "difficulty": "clean", "r2_style": ["ocr_light"]}`

## b-code-r2ctrain-1207 (peril, adversarial, call_note)

```text
CALL NOTE | CL-2026-576587 | handler: FNOL team | caller: insured
Insured called on 04/01/2026: a car fire while charging. Main item claimed: the insured's car. Rough estimate $24,000. Caller mentions a prior claim in 2019 for another car hitting the insured car from behind at the lights; not related.
Call transferred to back office.
```

Gold: `{"code": "PRL-VEH-10"}`

Meta: `{"workflow": "3D", "difficulty": "adversarial", "r2_style": ["note_tail"]}`

## b-code-r2ctrain-1432 (lob, noisy, form)

```text
Work item 973810 (Underwriting intake) 
Submissionn: a software consultancy, 26 empoyees, revenue $6,480,000. Requested coover: privacy notification costs after a breach. Effective August 31, 2026. 
Printed by: ops user 136
```

Gold: `{"code": "LOB-CY"}`

Meta: `{"workflow": "3D", "difficulty": "noisy", "r2_style": ["export_wrapper", "whitespace"]}`

## b-code-r2cval-0176 (peril, ambiguous, call_note)

```text
CALL NOTE | CLM-2026-755849 | handler: FNOL team | caller: insured (policyholder)
Policyholder phoned to report a loss on 2026-10-09: a phone grabbed with threats in the street. Claim is for a wallet and phone, about $700.
Wrap-up code .... pending review
```

Gold: `{"code": "PRL-CRM-03"}`

Meta: `{"workflow": "3D", "difficulty": "ambiguous", "r2_style": ["note_tail", "kv_separator"]}`

## b-extract-r2ctrain-0728 (complaint, missing, email)

```text
From: Milo Synthby <milo79@example.net> 
To: complaints@example.com 
Date: June 22, 2026
Subject: Complaint - please read

I am writing to complain about my old credit card debt in collections. Specifically, my credit report still shows this debt as unpaid even though I settled it.

Please correct what you reported to the credit bureaus.

Regards,
Milo Synthby
```

Gold: `{"customer_name": "Milo Synthby", "account_last4": "UNKNOWN", "product": "old credit card debt in collections", "date_of_complaint": "2026-06-22", "amount_disputed": "UNKNOWN", "desired_outcome": "correct_credit_report", "issues": [{"issue": "credit_reporting_error", "evidence": "my credit report still shows this debt as unpaid even though I settled it"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "missing", "linked_codes": {"cfpb_code": "CFPB-CR-001"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": false, "vulnerability": false, "regulator_mentioned": false}, "jurisdiction": "US", "r2_style": ["whitespace"]}`

## b-extract-r2ctrain-1568 (complaint, noisy, email)

```text
from: Hana Ashgrove-Test <hashgrovetest@example.org>
To: complaints@example.com
Date: 2026-11-10
Subject: Dispute

This is a formal complint about my collection account (account ending 6336). To be clear, you reported a debt to the credit bureaus that I do not owe.

Please correct what you reported to the credit bureaus.

Regards,
Hana Ashgrove-Test

Sent from Yahoo Mail on Android
```

Gold: `{"customer_name": "Hana Ashgrove-Test", "account_last4": "6336", "product": "collection account", "date_of_complaint": "2026-11-10", "amount_disputed": "UNKNOWN", "desired_outcome": "correct_credit_report", "issues": [{"issue": "credit_reporting_error", "evidence": "you reported a debt to the credit bureaus that I do not owe"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "noisy", "linked_codes": {"cfpb_code": "CFPB-CR-001"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": false, "vulnerability": false, "regulator_mentioned": false}, "jurisdiction": "US", "r2_style": ["email_footer"]}`

## b-extract-r2ctrain-0198 (submission, clean, email)

```text
From: otto21@example.org
To: submissions@example.com
Date: April 11, 2026
Subject: Submission - Pseudon Florist LLC - Business owners policy

Hi team,

Attached is our submission for Pseudon Florist LLC's Business owners policy.

- Line of business: Business owners policy
- Proposed effective date: May 31, 2026
- Requested liability limit: $1,000,000.00 per occurrence.
- Largest single loss: 2024-2025 theft of equipment, 52,070.51 USD paid.

SCHEDULE OF LOCATIONS
Loc | Address                                 | Occupancy | Construction    | TIV
----+-----------------------------------------+-----------+-----------------+------
1   | 3066 Stub Close, Sampleton, OH 00032    | Retail    | Joisted masonry | $100,000.00
2   | 2614 Sample Lane, Stubbsville, GA 00086 | Retail    | Frame           | $960,000.00

LOSS RUN (5 years, valued April 7, 2026)
Policy year | Claims | Paid       | Reserved
------------+--------+------------+----------
2021-2022   | 2      | $4,349.36  | $0.00
2022-2023   | 0      | $0.00      | $0.00
2023-2024   | 1      | $5,829.83  | $0.00
2024-2025   | 3      | $63,886.90 | $0.00
2025-2026   | 1      | $690.72    | $17,236.75

Thanks,
Otto Testwood
Ashgrove-Test & Co Insurance Brokers
(206) 555-0173

This email and any attachments are confidential. If you received it in error, please tell the sender and delete it.
```

Gold: `{"insured_name": "Pseudon Florist LLC", "broker_name": "Ashgrove-Test & Co Insurance Brokers", "effective_date": "2026-05-31", "line_of_business": "Business owners policy", "total_insured_value": "1060000.00", "number_of_locations": "2", "loss_years_reported": "5", "total_paid_losses": "74756.81", "largest_single_loss": "52070.51", "requested_limit": "1000000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "clean", "linked_codes": {"lob": "LOB-BOP"}, "r2_style": ["email_footer"], "paraphrased": "gpt-oss-120b", "paraphrase_key": "5a57fba656f456e8e3e339f14c6131d0f5f6f1d787c3ff555ddae097c485c9e1"}`

## b-extract-r2ctrain-1584 (complaint, missing, email)

```text
From: Milo Testwood <milo38@example.org>
To: complaints@example.com
Date: May 11, 2026
Subject: Complaint - please read

I am writing to make a formal complaint about the account ending in 2524. Specifically, my payment of $493.36 on April 11, 2026 was applied as the wrong amount.

The amount in dispute is $493.36. I want the charge reversed.

Regards,
Milo Testwood

On Oct 9, 2025, at 3:20 PM, Online Banking <onlinebanking@example.com> wrote:

> Your online banking password was changed. If this was you, there is nothing more to do.
```

Gold: `{"customer_name": "Milo Testwood", "account_last4": "2524", "product": "UNKNOWN", "date_of_complaint": "2026-05-11", "amount_disputed": "493.36", "desired_outcome": "reverse_charge", "issues": [{"issue": "billing_error", "evidence": "my payment of $493.36 on April 11, 2026 was applied as the wrong amount"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "missing", "linked_codes": {"cfpb_code": "CFPB-VL-001"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": false, "vulnerability": false, "regulator_mentioned": false}, "jurisdiction": "US", "r2_style": ["quoted_thread"]}`

## b-extract-r2ctrain-1112 (submission, noisy, email)

```text
From: esme.stubbington@example.net
To: submissions@example.com
Date: 2026-08-12
Subject: Submission - Templeby Hardware LLC - Inland marine


[page 1]
Hi team,

Attached is our submission for Templeby Hardware LLC's Inland marine coverage.
Line of business: Inland marine
proposed effectie date: 2026-10-01
Requested lmit: $140,000.00 any one ocurrence.
Largest sinngle loss: 2023-2024 theft of equipment, $58,421.68 paid.

Thanks,
Esme Stubbington
Sandboxer & Co Insurance Brokers
(215) 555-0156

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                               | Kept at   | Equipment value
----+---------------------------------------+-----------+----------------
1   | 7894 Stub Close, Notrealton, NC 00038 | Warehouse | $140,000.00
    | TOTAL                                 |           | $140,000.00

[page 3]
LSS RUN (5 years, valued 2026-08-09)
Policy year | Claims | Paid       | Reserved
------------+--------+------------+---------
2021-2022   | 0      | $0.00      | $0.00
2022-2023   | 1      | $4,462.00  | $0.00
2023-2024   | 1      | $58,421.68 | $0.00
2024-2025   | 2      | $6,369.72  | $0.00
2025-2026   | 0      | $0.00      | $0.00
```

Gold: `{"insured_name": "Templeby Hardware LLC", "broker_name": "Sandboxer & Co Insurance Brokers", "effective_date": "2026-10-01", "line_of_business": "Inland marine", "total_insured_value": "140000.00", "number_of_locations": "1", "loss_years_reported": "5", "total_paid_losses": "69253.40", "largest_single_loss": "58421.68", "requested_limit": "140000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "noisy", "linked_codes": {"lob": "LOB-IM"}, "r2_style": ["whitespace"], "paraphrased": "gpt-oss-120b", "paraphrase_key": "29798f7ac80950816bd05e9a074f4703461c8035ed89095e1ec8ca4e58990b4e"}`

## b-extract-r2ctrain-2215 (kyc_loan, clean, form)

```text
LOAN APPLICATION AND KYC PACKET
Application ref: TEST-AP-561284
[page 1] APPLICANT DETAILS
Full name: Cyrus Proxley
Date of birth: 1999-09-27
ID document: Driving licence
ID number: TEST-ID-5D5MY8
Address: 70 Example Street
Town/City: Sampleham
Postcode: ZZ99 7DD

[page 2] EMPLOYMENT AND INCOME
Employer: Mockridge Logistics Ltd
Annual gross income: 85,000.00 GBP

[page 3] LOAN REQUEST
Loan amount  requested: 5,000.00 GBP
Purpose of loan: Buy a used car
```

Gold: `{"applicant_name": "Cyrus Proxley", "date_of_birth": "1999-09-27", "id_document_type": "drivers_license", "id_document_number": "TEST-ID-5D5MY8", "address_line1": "70 Example Street", "city": "Sampleham", "postcode_or_zip": "ZZ99 7DD", "employer": "Mockridge Logistics Ltd", "annual_income": "85000.00", "loan_amount_requested": "5000.00", "loan_purpose": "vehicle_purchase"}`

Meta: `{"workflow": "3C", "subtask": "kyc_loan", "difficulty": "clean", "linked_codes": {}, "jurisdiction": "UK", "r2_style": ["ocr_light"]}`

## b-extract-r2ctrain-1677 (submission, ambiguous, email)

```text
From: zora.templeby@example.org
To: submissions@example.com
Date: 2026-08-29
Subject: Submission - Testwood Hardware Inc. - Umbrella and excess liability

[page 1]
Hi team,

Attached is our submission for Testwood Hardware Inc., Umbrella and excess liability.
Line of business: Umbrella and excess liability
Proposed effective date: 2026-10-18
We need quotes by 2026-09-20.
Requesting an umbrella limit of $1,000,000.00 each occurrence and in the aggregate.
Largest single loss: 2022-2023 auto liability claim, $246,691.08 paid.

Thanks,
Zora Templeby
Stubbington & Co Insurance Brokers
(512) 555-0106

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                                    | Occupancy | Employees
----+--------------------------------------------+-----------+---------
1   | 7357 Synthetic Road, Stubbsville, GA 00014 | Retail    | 31
2   | 1774 Dummy Terrace, Stubbsville, GA 00071  | Warehouse | 35

[page 3]
LOSS RUN (5 years, valued 2026-08-04)
Policy year | Claims | Paid        | Reserved | Incurred
------------+--------+-------------+----------+------------
2021-2022   | 0      | $0.00       | $0.00    | $0.00
2022-2023   | 2      | $252,601.55 | $0.00    | $252,601.55
2023-2024   | 0      | $0.00       | $0.00    | $0.00
2024-2025   | 0      | $0.00       | $0.00    | $0.00
2025-2026   | 0      | $0.00       | $0.00    | $0.00
```

Gold: `{"insured_name": "Testwood Hardware Inc.", "broker_name": "Stubbington & Co Insurance Brokers", "effective_date": "2026-10-18", "line_of_business": "Umbrella and excess liability", "total_insured_value": "UNKNOWN", "number_of_locations": "2", "loss_years_reported": "5", "total_paid_losses": "252601.55", "largest_single_loss": "246691.08", "requested_limit": "1000000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "ambiguous", "linked_codes": {"lob": "LOB-UMB"}, "r2_style": ["rewrap"], "paraphrased": "gpt-oss-120b", "paraphrase_key": "361baf053141bfde252f0869e20506f4511d40918f997b7b303eeb15a02d304d"}`

## b-extract-r2ctrain-1313 (fnol, noisy, form)

```text
FRST NTICE OF LOSS - ONLINE FORM
[page 1]
Policy number: HO-9366908
Insured: Milo Sandboxer

[page 2]
Date of loss: August 16, 2026
Loss location: 9192 Placeholder Avenue, Testville, TX 00099
desription: water weeping in at the base of the walls
Injuuries: No injuries
Estimated daamage: $9,200
Callback number: (512) 555-0148
```

Gold: `{"policy_number": "HO-9366908", "insured_name": "Milo Sandboxer", "date_of_loss": "2026-08-16", "time_of_loss": "UNKNOWN", "loss_location": "9192 Placeholder Avenue, Testville, TX 00099", "loss_description": "water weeping in at the base of the walls", "police_report_number": "UNKNOWN", "injuries": "no", "estimated_amount": "9200.00", "contact_phone": "(512) 555-0148", "page_ref": "p2"}`

Meta: `{"workflow": "3D", "subtask": "fnol", "difficulty": "noisy", "linked_codes": {"peril": "PRL-FLD-04", "lob": "LOB-HO"}, "r2_style": []}`

## b-extract-r2cval-0161 (complaint, noisy, letter)

```text
Xia Proxley
59229 Test Court
Synthfield IL 000588

03/04/2026

Customer Relatios
Demo Mortgage Servicing

Dear Sir or Madam,

I am writing to complain about my home loan ending in 1427. Specifically, my credit report shows a balance I paid off in full.
also, my payment on 01/24/2026 was applied as the wrong amount. On top of that, my payment sent on 01/24/2026 was not applied to my loan for 3 weeks. Please correct what you reported to the credit bureaus.

Sincerely,
Xia Proxley
```

Gold: `{"customer_name": "Xia Proxley", "account_last4": "1427", "product": "home loan", "date_of_complaint": "2026-03-04", "amount_disputed": "UNKNOWN", "desired_outcome": "correct_credit_report", "issues": [{"issue": "credit_reporting_error", "evidence": "my credit report shows a balance I paid off in full"}, {"issue": "billing_error", "evidence": "my payment on 01/24/2026 was applied as the wrong amount"}, {"issue": "servicing_delay", "evidence": "my payment sent on 01/24/2026 was not applied to my loan for 3 weeks"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "noisy", "linked_codes": {"cfpb_code": "CFPB-MTG-005"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": true, "vulnerability": false, "regulator_mentioned": false}, "jurisdiction": "US", "r2_style": []}`

## b-extract-r2ctrain-1035 (submission, missing, email)

```text
FYI - can someone pick this up?

---------- Forwarded message ----------
From: mara.ashgrovetest@example.net
To: submissions@example.com
Date: 2026-07-03
Subject: Submission - Pseudon Bookshop Co. - Business owners policy

Hi team,

Attached is our submission for Pseudon Bookshop Co., Business owners policy.
Line of business: Business owners policy
We're asking for liability limits of $300,000.00 per occurrence / $600,000.00 aggregate.

SCHEDULE OF LOCATIONS
Loc | Address                                 | Occupancy | Construction    | TIV
----+-----------------------------------------+-----------+-----------------+------------
1   | 8105 Sample Lane, Exampleport, WA 00055 | Retail    | Joisted masonry | $980,000.00
    | TOTAL                                   |           |                 | $980,000.00

LOSS RUN (5 years, valued 2026-06-27)
Policy year | Claims | Paid       | Reserved
------------+--------+------------+----------
2021-2022   | 4      | $52,174.51 | $0.00
2022-2023   | 1      | $1,752.32  | $0.00
2023-2024   | 3      | $19,867.47 | $2,380.60
2024-2025   | 0      | $0.00      | $0.00
2025-2026   | 4      | $25,098.03 | $1,304.13

Thanks,
Mara Ashgrove-Test
Exampleport Insurance Services
7301 Demo Drive, Synthfield, IL 00071
(312) 555-0146
```

Gold: `{"insured_name": "Pseudon Bookshop Co.", "broker_name": "Exampleport Insurance Services", "effective_date": "UNKNOWN", "line_of_business": "Business owners policy", "total_insured_value": "980000.00", "number_of_locations": "1", "loss_years_reported": "5", "total_paid_losses": "98892.33", "largest_single_loss": "UNKNOWN", "requested_limit": "300000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "missing", "linked_codes": {"lob": "LOB-BOP"}, "r2_style": ["forwarded"], "paraphrased": "gpt-oss-120b", "paraphrase_key": "7406cd5d09f08487ae9968ed7bbfccdfd803ab477cd857e9614c9e573f75c092"}`
