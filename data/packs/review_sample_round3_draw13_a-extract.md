# Review sample, round 3 (generator 1.7.6)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 13. Verdicts are in data/REVIEW.md.

## a-extract-r3train-0628 (settlement, layout table, noise duplicate_advice)

```text
=== Document 1 of 4: Settlement instruction summary, 2026-02-02, Settlement system export ===
Field                         | Value
------------------------------+---------------------------
Our reference                 | INS79391992
Instruction status            | LIVE - AWAITING SETTLEMENT
Executing broker              | Example Securities
Settlement type               | RECEIVE FREE - RFP
ISIN                          | ZZRYR1EU7GK3
Security                      | PROXLEY FOODS COM
Quantity                      | 35,000 UNITS
Settlement amount             | n/a (free of payment)
Trade date                    | February 2, 2026
Intended settlement date      | February 3, 2026
Safekeeping account           | 24758832
Counterparty delivering agent | JGFJZZZ0XXX
Place of settlement (PSET)    | CSDUZZN2XXX
Front office trade ID         | FO-8194455
Book                          | MULTI-ASSET-03
Instruction entered by        | GH35
Matching                      | Required (CSD matching)

=== Document 2 of 4: MT548-style status advice, 2026-02-03, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-02-03 00:52:24 UTC
{1:F01ZGOMZZM0XXXX0000000000}{2:O548IKVQZZG1XXXXN}{4:
:16R:GENL
:20C::SEME//S6224364643
:23G:INST
:16R:LINK
:20C::RELA//INS79391992
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZRYR1EU7GK3
:36B::SETT//UNIT/35000,
:98A::SETT//20260203
:16S:SETTRAN
-}

=== Document 3 of 4: MT548-style status advice, 2026-02-03, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-02-03 05:18:54 UTC
{1:F01ZGOMZZM0XXXX0000000000}{2:O548IKVQZZG1XXXXN}{4:
:16R:GENL
:20C::SEME//S2315172409
:23G:INST
:16R:LINK
:20C::RELA//INS79391992
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZRYR1EU7GK3
:36B::SETT//UNIT/35000,
:98A::SETT//20260203
:16S:SETTRAN
-}

=== Document 4 of 4: MT548-style status advice, 2026-02-03, Global Custody Example via SWIFT (re-delivered) ===
Received via SWIFT gateway 2026-02-03 05:27:10 UTC
{1:F01ZGOMZZM0XXXX0000000000}{2:O548IKVQZZG1XXXXN}{4:
:16R:GENL
:20C::SEME//S2315172409
:23G:INST
:16R:LINK
:20C::RELA//INS79391992
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZRYR1EU7GK3
:36B::SETT//UNIT/35000,
:98A::SETT//20260203
:16S:SETTRAN
-}{5:{PDE:}}
```

Gold: `{"instruction_reference": {"value": "INS79391992", "source_document": 1}, "safekeeping_account": {"value": "24758832", "source_document": 1}, "isin": {"value": "ZZRYR1EU7GK3", "source_document": 1}, "settlement_type": {"value": "RFP", "source_document": 1}, "quantity": {"value": "35000", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-02-02", "source_document": 1}, "intended_settlement_date": {"value": "2026-02-03", "source_document": 1}, "counterparty_bic": {"value": "JGFJZZZ0XXX", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN2XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-02-03T00:52:24", "source_document": 2}, {"status": "cancelled", "reason_codes": ["CANI"], "timestamp": "2026-02-03T05:18:54", "source_document": 3}], "latest_status": {"value": "cancelled", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1990 (settlement, layout screen, noise mixed_date_formats)

```text
=== Document 1 of 3: Settlement instruction summary, January 26, 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. STL85546859
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Placeholt Execution
SETTLEMENT TYPE................ DELIVER FREE - DFP
ISIN........................... ZZ8KMQFPKS02
SECURITY....................... PROXLEY FOODS 1.75% 2029
QUANTITY....................... 17711000 FAMT
SETTLEMENT AMOUNT.............. n/a (free of payment)
TRADE DATE..................... 2026-01-26
INTENDED SETTLEMENT DATE....... 2026-01-27
SAFEKEEPING ACCOUNT............ SAFE-86832894
COUNTERPARTY RECEIVING AGENT... CSZBZZB9
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
OUR CUSTODIAN.................. Sub-custodian Example

=== Document 2 of 3: MT548-style status advice, January 26, 2026, Sub-custodian Example via SWIFT ===
RCVD 2026-01-26 20:09:17 INPUT QUEUE CUSTODY-IN
{1:F01MXTSZZI5XXXX0000000000}{2:O548DHFCZZW2XXXXN}{4:
:16R:GENL
:20C::SEME//S8011232904
:23G:INST
:16R:LINK
:20C::RELA//STL85546859
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ8KMQFPKS02
:36B::SETT//FAMT/17711000,
:98A::SETT//20260127
:16S:SETTRAN
-}

=== Document 3 of 3: MT548-style status advice, 01/27/2026, Sub-custodian Example via SWIFT ===
RCVD 2026-01-27 02:13:52 INPUT QUEUE CUSTODY-IN
{1:F01MXTSZZI5XXXX0000000000}{2:O548DHFCZZW2XXXXN}{4:
:16R:GENL
:20C::SEME//S4805492765
:23G:INST
:98C::PREP//20260127021157
:16R:LINK
:20C::RELA//STL85546859
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ8KMQFPKS02
:36B::SETT//FAMT/17711000,
:98A::SETT//20260127
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL85546859", "source_document": 1}, "safekeeping_account": {"value": "SAFE-86832894", "source_document": 1}, "isin": {"value": "ZZ8KMQFPKS02", "source_document": 1}, "settlement_type": {"value": "DFP", "source_document": 1}, "quantity": {"value": "17711000", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-01-26", "source_document": 1}, "intended_settlement_date": {"value": "2026-01-27", "source_document": 1}, "counterparty_bic": {"value": "CSZBZZB9", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-01-26T20:09:17", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-01-27T02:13:52", "source_document": 3}], "latest_status": {"value": "matched", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1465 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Web dispute form, August 1, 2026, Cardholder ===
Submitted: Aug 1, 2026
Name: Luca Placeholt
Contact phone: (214) 555-0131
What happened: I paid Bayside Suites Hotel on 07/22/2026 for a booking that never happened. When I arrived the hotel had no record of my booking and no room for me. The booking reference was BK-650286. After my wallet was stolen, someone used my card in store at Corner Basket Grocery for $133.13 on 07/28/2026. I did not make this purchase. Please block the card straight away. I reported the theft to the police and have a crime reference. I emailed Bayside Suites Hotel first, but they never replied. This is on my debit card.
Anything else: This has caused me a lot of stress and I would like it resolved.

=== Document 2 of 4: Letter, Aug 4, 2026, Cardholder ===
Luca Placeholt
6469 Demo Drive
Testville TX 00031

August 4, 2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

I am chasing this up as I have had no update. This is on my debit card.

Will the money be put back while you look into it? Please let me know what else you need from me.

Sincerely,
Luca Placeholt

=== Document 3 of 4: Transaction history export, 08/24/2026, Card system ===
Online transaction history (export) - Visa Debit
Cardholder: Luca Placeholt
Account reference: 83213639
Showing transactions 07/08/2026 to 08/07/2026. Printed 08/24/2026.
All amounts in USD.

Trans date | Post date  | Description                 | Amount (USD)
-----------+------------+-----------------------------+-------------
07/10/2026 | 07/11/2026 | PRAIRIE GAS AND GO #4191 TX | 91.58       
07/10/2026 | 07/12/2026 | FIELDSTONE MARKET TESTVILLE | 18.97       
           |            | TX                          |             
07/12/2026 | 07/13/2026 | FERNHILL GARDEN CENTER      | 354.38      
           |            | TESTVILLE TX                |             
07/13/2026 | 07/14/2026 | PRAIRIE GAS AND GO #4191 TX | 85.02       
07/15/2026 | 07/16/2026 | FIELDSTONE MARKET TESTVILLE | 75.07       
           |            | TX                          |             
07/17/2026 | 07/17/2026 | BRIGHTLOOM HOME GOODS       | 413.79      
           |            | TESTVILLE TX                |             
07/17/2026 | 07/18/2026 | FIELDSTONE MARKET TESTVILLE | 154.56      
           |            | TX                          |             
07/17/2026 | 07/18/2026 | HEARTH AND HARVES TESTVILLE | 42.62       
           |            | TX                          |             
07/18/2026 | 07/19/2026 | TIDEWATER APPA TESTVILLE TX | 361.10      
07/19/2026 | 07/19/2026 | MARLOW SHOE CO TESTVILLE TX | 340.08      
07/19/2026 | 07/19/2026 | ROADMARK FUEL #2176 TX      | 38.34       
07/18/2026 | 07/20/2026 | SQ *JUNIPER NOODLE BA       | 144.45      
           |            | TESTVILLE TX                |             
07/19/2026 | 07/20/2026 | CEDAR AND PINE OUTFITTERS   | 32.99       
           |            | TESTVILLE TX                |             
07/20/2026 | 07/20/2026 | PRAIRIE GAS AND GO #4191 TX | 34.87       
07/20/2026 | 07/20/2026 | ROADMARK FUEL #2176 TX      | 53.94       
07/21/2026 | 07/21/2026 | FIELDSTONE MARKET TESTVILLE | 139.10      
           |            | TX                          |             
07/21/2026 | 07/21/2026 | TIDEWATER APPA TESTVILLE TX | 136.10      
07/20/2026 | 07/22/2026 | BRIGHTLOOM HOME GOODS       | 258.84      
           |            | TESTVILLE TX                |             
07/20/2026 | 07/22/2026 | FIELDSTONE MARKET TESTVILLE | 111.43      
           |            | TX                          |             
07/21/2026 | 07/22/2026 | PAYPAL *CEDARLINE STREAMING | 49.00       
           |            | WWW.CEDARLINE.EXAMPLE       |             
07/21/2026 | 07/22/2026 | PRAIRIE GAS AND GO #4191 TX | 62.35       
07/21/2026 | 07/22/2026 | TST* HARBORVIEW BISTRO      | 92.39       
           |            | #9895 TX                    |             
07/22/2026 | 07/22/2026 | BAYSIDE SUITES              | 1,812.38    
           |            | bayside.example TX          |             
07/21/2026 | 07/23/2026 | KEYSTONE AUTO INSURANCE     | 131.20      
           |            | WWW.KEYSTONE.EXAMPLE        |             
07/23/2026 | 07/23/2026 | ROADMARK FUEL #2176 TX      | 72.09       
07/23/2026 | 07/24/2026 | TST* HARBORVIEW BISTRO      | 141.49      
           |            | #9895 TX                    |             
07/24/2026 | 07/24/2026 | BRIGHTCELL MOBILE 555-0175  | 45.00       
           |            | TX                          |             
07/25/2026 | 07/25/2026 | ROADMARK FUEL #2176 TX      | 28.81       
07/26/2026 | 07/27/2026 | FIELDSTONE MARKET TESTVILLE | 126.96      
           |            | TX                          |             
07/28/2026 | 07/29/2026 | CORNER BASKET GROC          | 133.13      
           |            | TESTVILLE TX                |             
08/02/2026 | 08/04/2026 | PAYPAL *PINECREST FITN      | 12.99       
           |            | pinecrest.example TX        |

=== Document 4 of 4: Bank acknowledgement letter, 2026-08-03, First Example Bank ===
Dear Luca Placeholt,

We have received your dispute and are looking into it.
Your case reference is CS-2026546-125.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Luca Placeholt", "source_document": 3}, "card_last4": {"value": "UNKNOWN", "source_document": null}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "UNKNOWN", "source_document": null}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "web_form", "source_document": 1}, "notice_date": {"value": "2026-08-01", "source_document": 1}, "case_reference": {"value": "CS-2026546-125", "source_document": 4}, "transactions": [{"transaction_date": {"value": "2026-07-22", "source_document": 3}, "posting_date": {"value": "2026-07-22", "source_document": 3}, "amount": {"value": "1812.38", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "BAYSIDE SUITES bayside.example TX", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_received", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-28", "source_document": 3}, "posting_date": {"value": "2026-07-29", "source_document": 3}, "amount": {"value": "133.13", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "CORNER BASKET GROC TESTVILLE TX", "source_document": 3}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-FR-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-08-14", "resolve_by": "2026-10-30"}]}`

## a-extract-r3train-0942 (settlement, layout kv, noise out_of_order)

```text
=== Document 1 of 3: Settlement instruction summary, 13/01/2026, Settlement system export ===
Our reference: BO39520267
Instruction status: SENT
Fund / client: Samplefield Investments
Executing broker: Mockridge Markets
Settlement type: DVP
ISIN: ZZI2ND702QO6
Security: QUILLFEATHER PHARMA CL A
Quantity: 96491 UNITS
Settlement amount: 26,160,639.92
Currency: GBP
Intended settlement date: 15/01/2026
Counterparty receiving agent: ONEFZZG0001
Place of settlement (PSET): ICSDZZB1XXX
Front office trade ID: OMS-1616962
Book: EQ-LONG-ONLY
Instruction entered by: MP57
Matching: Required (CSD matching)

=== Document 2 of 3: MT548-style status advice, 15/01/2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-01-15 07:57:41
{1:F01EGFIZZM7XXXX0000000000}{2:O548VZZHZZE1XXXXN}{4:
:16R:GENL
:20C::SEME//S3524662291
:23G:INST
:98C::PREP//20260115075350
:16R:LINK
:20C::RELA//BO39520267
:16S:LINK
:16R:STAT
:25D::SETT//SETT
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZI2ND702QO6
QUILLFEATHER PHARMA CL A
:36B::SETT//UNIT/96491,
:36B::PSTA//UNIT/96491,
:36B::RSTA//UNIT/0,
:19A::SETT//GBP26160639,92
:19A::PSTA//GBP26160639,92
:19A::RSTA//GBP0,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260115
:16R:SETPRTY
:95P::REAG//ONEFZZG0001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 3: MT548-style status advice, 13/01/2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-01-13 19:17:41
{1:F01EGFIZZM7XXXX0000000000}{2:O548VZZHZZE1XXXXN}{4:
:16R:GENL
:20C::SEME//S8320941917
:23G:INST
:16R:LINK
:20C::RELA//BO39520267
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZI2ND702QO6
:36B::SETT//UNIT/96491,
:98A::SETT//20260115
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "BO39520267", "source_document": 1}, "safekeeping_account": {"value": "UNKNOWN", "source_document": null}, "isin": {"value": "ZZI2ND702QO6", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "96491", "source_document": 1}, "settlement_amount": {"value": "26160639.92", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "trade_date": {"value": "UNKNOWN", "source_document": null}, "intended_settlement_date": {"value": "2026-01-15", "source_document": 1}, "counterparty_bic": {"value": "ONEFZZG0001", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "matched", "reason_codes": [], "timestamp": "2026-01-13T19:17:41", "source_document": 3}, {"status": "settled", "reason_codes": [], "timestamp": "2026-01-15T07:57:41", "source_document": 2}], "latest_status": {"value": "settled", "source_document": 2}, "settled_quantity": {"value": "96491", "source_document": 2}, "remaining_quantity": {"value": "0", "source_document": 2}, "settled_amount": {"value": "26160639.92", "source_document": 2}, "remaining_amount": {"value": "0.00", "source_document": 2}, "consistency": []}`

## a-extract-r3train-1141 (settlement, layout kv, noise duplicate_advice)

```text
=== Document 1 of 7: Settlement instruction summary, 19.01.2026, Settlement system export ===
Our reference: SI99549996
Instruction status: SENT
Executing broker: Example Securities
Settlement type: DELIVER AGAINST PAYMENT - DVP
ISIN: ZZT8P3NIPUT5
Security: DEMOWORTH RETAIL COM
Quantity: 48,500 UNITS
Settlement amount: 1,169,820.00
Currency: EUR
Trade date: 19.01.2026
Intended settlement date: 21.01.2026
Safekeeping account: SK75142774
Counterparty receiving agent: PGDSZZI2001
Place of settlement (PSET): CSDEZZF1
Our custodian: Global Custody Example
Front office trade ID: OMS-8953444
Book: CLIENT-SEG-07
Instruction entered by: NB14
Matching: Required (CSD matching)

=== Document 2 of 7: MT548-style status advice, 19.01.2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-19 21:18:54
{1:F01MGALZZH7XXXX0000000000}{2:O548FFUPZZZ0XXXXN}{4:
:16R:GENL
:20C::SEME//CST2268688220
:23G:INST
:16R:LINK
:20C::RELA//SI99549996
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZT8P3NIPUT5
DEMOWORTH RETAIL COM
:36B::SETT//UNIT/48500,
:19A::SETT//EUR1169820,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260121
:98A::TRAD//20260119
:16R:SETPRTY
:95P::REAG//PGDSZZI2001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZF1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK75142774
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 7: sese.024-style status advice, 20.01.2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST5982374234</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-20T01:57:28Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI99549996</AcctOwnrTxId><AcctSvcrTxId>CST5982374234</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZT8P3NIPUT5</ISIN></FinInstrmId>
   <SttlmQty><Unit>48500</Unit></SttlmQty>
   <SttlmDt>2026-01-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 7: MT548-style status advice, 20.01.2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-20 03:46:30
{1:F01MGALZZH7XXXX0000000000}{2:O548FFUPZZZ0XXXXN}{4:
:16R:GENL
:20C::SEME//CST4536823470
:23G:INST
:16R:LINK
:20C::RELA//SI99549996
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZT8P3NIPUT5
DEMOWORTH RETAIL COM
:36B::SETT//UNIT/48500,
:19A::SETT//EUR1169820,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260121
:98A::TRAD//20260119
:16R:SETPRTY
:95P::REAG//PGDSZZI2001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZF1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK75142774
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 5 of 7: MT548-style status advice, 21.01.2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-21 09:31:44
{1:F01MGALZZH7XXXX0000000000}{2:O548FFUPZZZ0XXXXN}{4:
:16R:GENL
:20C::SEME//CST5379377588
:23G:INST
:16R:LINK
:20C::RELA//SI99549996
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//CYCL
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZT8P3NIPUT5
:36B::SETT//UNIT/48500,
:98A::SETT//20260121
:16S:SETTRAN
-}

=== Document 6 of 7: MT548-style status advice, 19.01.2026, Global Custody Example via SWIFT (re-delivered) ===
Gateway receipt time: 2026-01-19 21:45:43
{1:F01MGALZZH7XXXX0000000000}{2:O548FFUPZZZ0XXXXN}{4:
:16R:GENL
:20C::SEME//CST2268688220
:23G:INST
:16R:LINK
:20C::RELA//SI99549996
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZT8P3NIPUT5
DEMOWORTH RETAIL COM
:36B::SETT//UNIT/48500,
:19A::SETT//EUR1169820,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260121
:98A::TRAD//20260119
:16R:SETPRTY
:95P::REAG//PGDSZZI2001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZF1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK75142774
:16S:SETPRTY
:16S:SETTRAN
-}{5:{PDE:}}

=== Document 7 of 7: MT548-style status advice, 21.01.2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-21 17:36:02
{1:F01MGALZZH7XXXX0000000000}{2:O548FFUPZZZ0XXXXN}{4:
:16R:GENL
:20C::SEME//CST8407465240
:23G:INST
:98C::PREP//20260121173524
:16R:LINK
:20C::RELA//SI99549996
:16S:LINK
:16R:STAT
:25D::SETT//PENF
:16R:REAS
:24B::PENF//LATE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZT8P3NIPUT5
:36B::SETT//UNIT/48500,
:98A::SETT//20260121
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "SI99549996", "source_document": 1}, "safekeeping_account": {"value": "SK75142774", "source_document": 1}, "isin": {"value": "ZZT8P3NIPUT5", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "48500", "source_document": 1}, "settlement_amount": {"value": "1169820.00", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-01-19", "source_document": 1}, "intended_settlement_date": {"value": "2026-01-21", "source_document": 1}, "counterparty_bic": {"value": "PGDSZZI2001", "source_document": 1}, "place_of_settlement": {"value": "CSDEZZF1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-01-19T21:18:54", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DEPT"], "timestamp": "2026-01-20T01:57:28", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-01-20T03:46:30", "source_document": 4}, {"status": "pending", "reason_codes": ["CYCL"], "timestamp": "2026-01-21T09:31:44", "source_document": 5}, {"status": "failed", "reason_codes": ["LATE"], "timestamp": "2026-01-21T17:36:02", "source_document": 7}], "latest_status": {"value": "failed", "source_document": 7}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0999 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 3: Letter, 05/19/2026, Cardholder ===
Avery Specimen
4095 Trial Parkway
Testville TX 00088

May 19, 2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

I signed up for a free trial and it turned into a paid plan without my agreement: Cedarline Streaming for $15.49. I never logged in after the first day. Nothing on the sign-up page said the trial would turn into a paid plan.

I see in-store purchases at Tidewater Apparel for $74.99 on May 10, 2026 that I did not make. I still have the card; it must have been cloned.

I was at work all that day, nowhere near the store. A friend said card skimmers were found at fuel stations near me. I emailed Cedarline Streaming first, but they never replied.

I have been a customer for years and this is the first time I have had to do this. Please let me know what else you need from me. Please keep me updated, I would prefer email to letters. Thank you for looking into this for me.

Sincerely,
Avery Specimen

=== Document 2 of 3: Statement extract, 2026-05-19, Card system ===
Statement extract - Visa Debit
Cardholder: Avery Specimen
Card number: XXXX-XXXX-XXXX-0162
Statement date: 2026-05-19
Statement period: 2026-04-19 to 2026-05-19
All amounts in USD.

Trans date | Post date  | Description                 | Amount (USD)
-----------+------------+-----------------------------+-------------
2026-04-20 | 2026-04-21 | FIBERWAVE BROADBA 555-0197  | 54.99       
           |            | TX                          |             
2026-04-20 | 2026-04-22 | HEARTH AND HARVEST          | 29.07       
           |            | TESTVILLE TX                |             
2026-04-22 | 2026-04-22 | CORNER BASKET GROCERY #5035 | 41.15       
           |            | TX                          |             
2026-04-23 | 2026-04-24 | PRAIRIE GAS AND GO          | 61.99       
           |            | TESTVILLE TX                |             
2026-04-24 | 2026-04-25 | HEARTH AND HARVEST          | 115.53      
           |            | TESTVILLE TX                |             
2026-04-24 | 2026-04-25 | PRAIRIE GAS AND GO          | 75.60       
           |            | TESTVILLE TX                |             
2026-04-27 | 2026-04-27 | FIELDSTONE MARKET TESTVILLE | 170.79      
           |            | TX                          |             
2026-04-28 | 2026-04-28 | PRAIRIE GAS AND GO          | 43.70       
           |            | TESTVILLE TX                |             
2026-04-29 | 2026-04-30 | FIELDSTONE MARKET TESTVILLE | 192.46      
           |            | TX                          |             
2026-04-29 | 2026-04-30 | HARBORVIEW BISTR TESTVILLE  | 98.47       
           |            | TX                          |             
2026-04-30 | 2026-04-30 | LANTERN STREET DINER        | 236.73      
           |            | TESTVILLE TX                |             
2026-04-29 | 2026-05-01 | FIELDSTONE MARKET TESTVILLE | 160.58      
           |            | TX                          |             
2026-04-30 | 2026-05-02 | FERNHILL GARDEN CENTER      | 143.15      
           |            | TESTVILLE TX                |             
2026-04-30 | 2026-05-02 | PRAIRIE GAS AND GO          | 46.73       
           |            | TESTVILLE TX                |             
2026-04-30 | 2026-05-02 | ROADMARK FUEL #4586 TX      | 44.00       
2026-05-01 | 2026-05-02 | FIELDSTONE MARKET TESTVILLE | 12.57       
           |            | TX                          |             
2026-05-02 | 2026-05-03 | QUILLMARK OFFICE TESTVILLE  | 99.42       
           |            | TX                          |             
2026-05-02 | 2026-05-04 | LANTERN STREET DINER        | 76.40       
           |            | TESTVILLE TX                |             
2026-05-05 | 2026-05-05 | FERNHILL GARDEN CENTER      | 171.40      
           |            | TESTVILLE TX                |             
2026-05-05 | 2026-05-05 | SQ *CEDAR AND PINE          | 58.67       
           |            | OUTFITTERS TESTVILLE TX     |             
2026-05-05 | 2026-05-07 | PRAIRIE GAS AND GO          | 32.27       
           |            | TESTVILLE TX                |             
2026-05-07 | 2026-05-08 | HEARTH AND HARVEST          | 199.49      
           |            | TESTVILLE TX                |             
2026-05-09 | 2026-05-09 | FERNHILL GARDEN CENTER      | 88.47       
           |            | TESTVILLE TX                |             
2026-05-08 | 2026-05-10 | FIELDSTONE MARKET TESTVILLE | 28.91       
           |            | TX                          |             
2026-05-10 | 2026-05-10 | MARLOW SHOE CO TESTVILLE TX | 171.54      
2026-05-09 | 2026-05-11 | PAYPAL *CEDARLINE STREAMING | 15.49       
           |            | WWW.CEDARLINE.EXAMPLE       |             
2026-05-10 | 2026-05-11 | CORNER BASKET GROCERY #5035 | 141.94      
           |            | TX                          |             
2026-05-10 | 2026-05-11 | SQ *TIDEWATER APPAREL #4873 | 74.99       
           |            | TX                          |             
2026-05-11 | 2026-05-11 | ROADMARK FUEL #4586 TX      | 75.72       
2026-05-10 | 2026-05-12 | TST* COPPERLEAF GRILL       | 116.60      
           |            | TESTVILLE TX                |             
2026-05-12 | 2026-05-13 | PRAIRIE GAS AND GO          | 89.19       
           |            | TESTVILLE TX                |             
2026-05-13 | 2026-05-15 | CORNER BASKET GROCERY #5035 | 206.90      
           |            | TX                          |             
2026-05-13 | 2026-05-15 | MARLOW SHOE CO TESTVILLE TX | 324.44      
2026-05-13 | 2026-05-15 | QUILLMARK OFFICE TESTVILLE  | 341.98      
           |            | TX                          |             
2026-05-13 | 2026-05-15 | TST* COPPERLEAF GRILL       | 183.61      
           |            | TESTVILLE TX                |             
2026-05-14 | 2026-05-15 | CORNER BASKET GROCERY #5035 | 132.47      
           |            | TX                          |             
2026-05-14 | 2026-05-16 | PRAIRIE GAS AND GO          | 27.63       
           |            | TESTVILLE TX                |             
2026-05-16 | 2026-05-16 | HEARTH AND HARVEST          | 190.68      
           |            | TESTVILLE TX                |             
2026-05-16 | 2026-05-17 | ROADMARK FUEL #4586 TX      | 39.84

=== Document 3 of 3: Bank acknowledgement letter, May 22, 2026, First Example Bank ===
Dear Avery Specimen,

We have received your dispute and are looking into it.
Your case reference is CS-2026389-707.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Avery Specimen", "source_document": 2}, "card_last4": {"value": "0162", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 2}, "statement_date": {"value": "2026-05-19", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "letter", "source_document": 1}, "notice_date": {"value": "2026-05-19", "source_document": 1}, "case_reference": {"value": "CS-2026389-707", "source_document": 3}, "transactions": [{"transaction_date": {"value": "2026-05-09", "source_document": 2}, "posting_date": {"value": "2026-05-11", "source_document": 2}, "amount": {"value": "15.49", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *CEDARLINE STREAMING WWW.CEDARLINE.EXAMPLE", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "other", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-10", "source_document": 2}, "posting_date": {"value": "2026-05-11", "source_document": 2}, "amount": {"value": "74.99", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SQ *TIDEWATER APPAREL #4873 TX", "source_document": 2}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-07", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-FR-03", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-07-18", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-06-03", "resolve_by": "2026-08-17"}]}`

## a-extract-r3train-2096 (descriptor, layout form, noise fx_line)

```text
Raw descriptor: QUILLFEATHER SHOPPING AGE TESTMORE IRL
Amount: 106.06
Foreign currency: 94.76 EUR @ 1.11922
Date: 2026-05-01
```

Gold: `{"merchant_name": "Quillfeather Shopping Age", "aggregator": "none", "city": "Testmore", "state": "UNKNOWN", "country": "IE", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "direct"}`

## a-extract-r3train-1735 (settlement, layout screen, noise correction, duplicate_advice, forwarded)

```text
=== Document 1 of 6: Settlement instruction summary, 2026-06-03, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  SAMPLEFIELD INVESTMENTS
============================================================
OUR REFERENCE................... STL17527046
INSTRUCTION STATUS.............. LIVE
FUND / CLIENT................... Samplefield Investments
EXECUTING BROKER................ Sampleton Brokers
SETTLEMENT TYPE................. Receive vs payment (RVP)
ISIN............................ ZZ76H92PWEF2
SECURITY........................ EXAMPLETON HOLDINGS 5.0% 2029
QUANTITY........................ 11,653,000 FAMT
SETTLEMENT AMOUNT............... 13,330,964.88
CURRENCY........................ USD
INTENDED SETTLEMENT DATE........ 2026-06-03
SAFEKEEPING ACCOUNT............. 39439272
COUNTERPARTY DELIVERING AGENT... IZYPZZL0001
PLACE OF SETTLEMENT (PSET)...... CSDUZZN1
FRONT OFFICE TRADE ID........... FO-6431014
BOOK............................ FI-CREDIT-01
INSTRUCTION ENTERED BY.......... LB23
MATCHING........................ Required (CSD matching)

=== Document 2 of 6: MT548-style status advice, 2026-06-03, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-06-03 01:50:49 UTC
{1:F01UDXSZZN8XXXX0000000000}{2:O548PZNHZZZ3XXXXN}{4:
:16R:GENL
:20C::SEME//CST8179277212
:23G:INST
:16R:LINK
:20C::RELA//STL17527046
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ76H92PWEF2
EXAMPLETON HOLDINGS 5.0% 2029
:36B::SETT//FAMT/11653000,
:19A::SETT//USD13330964,88
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260603
:16R:SETPRTY
:95P::DEAG//IZYPZZL0001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//39439272
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 6: Desk chat, 2026-06-03, Settlements desk chat ===
[02:27] Kemi Trialby: got a query from the client team on STL17527046
[02:32] Tova Notreal: who's the contact on their side?
[02:37] Kemi Trialby: their settlements group mailbox, same as usual
[02:38] Kemi Trialby: isn't it 11,654,000 nominal? that's what I have on my blotter
[02:43] Kemi Trialby: the confirm matches the system, not the blotter
[02:44] Kemi Trialby: custodian shows it unmatched at the CSD: Sampleton Brokers hasn't instructed yet
[02:51] Kemi Trialby: Sampleton Brokers ops promised an ETA by noon
[02:55] Kemi Trialby: thanks, I'll put a note on the break

=== Document 4 of 6: Custodian email, 2026-06-03, Global Custody Example client service ===
From: client.service@global.example
Subject: Status advice for your ref STL17527046

Forwarding for the case file.

---------- Forwarded message ----------
From: settlements@global.example
Date: 2026-06-03

> <AppHdr><BizMsgIdr>CST4895734900</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-03T04:20:36Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>STL17527046</AcctOwnrTxId><AcctSvcrTxId>CST4895734900</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZ76H92PWEF2</ISIN></FinInstrmId>
>    <SttlmQty><FaceAmt>11653000</FaceAmt></SttlmQty>
>    <SttlmDt>2026-06-03</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 5 of 6: sese.024-style status advice, 2026-06-03, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST9175676906</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-03T05:52:34Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL17527046</AcctOwnrTxId><AcctSvcrTxId>CST4895734900</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>PART</Cd></Cd></Rsn></Pdg></SttlmSts>
  <PrtlSttlm>
   <SttldQty><FaceAmt>9309000</FaceAmt></SttldQty>
   <RmngQty><FaceAmt>2344000</FaceAmt></RmngQty>
   <SttldAmt Ccy="USD">10649442.38</SttldAmt>
   <RmngAmt Ccy="USD">2681522.50</RmngAmt>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ76H92PWEF2</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>11653000</FaceAmt></SttlmQty>
   <SttlmDt>2026-06-03</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 6: sese.024-style status advice, 2026-06-03, Global Custody Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-06-03 06:51:12 UTC
<AppHdr><BizMsgIdr>CST9175676906</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-03T05:52:34Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL17527046</AcctOwnrTxId><AcctSvcrTxId>CST4895734900</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>PART</Cd></Cd></Rsn></Pdg></SttlmSts>
  <PrtlSttlm>
   <SttldQty><FaceAmt>9309000</FaceAmt></SttldQty>
   <RmngQty><FaceAmt>2344000</FaceAmt></RmngQty>
   <SttldAmt Ccy="USD">10649442.38</SttldAmt>
   <RmngAmt Ccy="USD">2681522.50</RmngAmt>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ76H92PWEF2</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>11653000</FaceAmt></SttlmQty>
   <SttlmDt>2026-06-03</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "STL17527046", "source_document": 1}, "safekeeping_account": {"value": "39439272", "source_document": 1}, "isin": {"value": "ZZ76H92PWEF2", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "11653000", "source_document": 1}, "settlement_amount": {"value": "13330964.88", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "UNKNOWN", "source_document": null}, "intended_settlement_date": {"value": "2026-06-03", "source_document": 1}, "counterparty_bic": {"value": "IZYPZZL0001", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "unmatched", "reason_codes": ["CMIS"], "timestamp": "2026-06-03T01:50:49", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-06-03T04:20:36", "source_document": 4}, {"status": "partially_settled", "reason_codes": ["PART"], "timestamp": "2026-06-03T05:52:34", "source_document": 5}], "latest_status": {"value": "partially_settled", "source_document": 5}, "settled_quantity": {"value": "9309000", "source_document": 5}, "remaining_quantity": {"value": "2344000", "source_document": 5}, "settled_amount": {"value": "10649442.38", "source_document": 5}, "remaining_amount": {"value": "2681522.50", "source_document": 5}, "consistency": [{"field": "quantity", "documents": [1, 3], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-1600 (settlement, layout screen, noise forwarded, mixed_date_formats)

```text
=== Document 1 of 5: Settlement instruction summary, 23/04/2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE................... INS92395712
INSTRUCTION STATUS.............. SENT
FUND / CLIENT................... Examplegate Asset Management
EXECUTING BROKER................ Mockridge Markets
SETTLEMENT TYPE................. RVP
ISIN............................ ZZTYKXJEWKI3
SECURITY........................ DEMOWORTH RETAIL ORD SHS
QUANTITY........................ 133,294 UNITS
SETTLEMENT AMOUNT............... 23,442,415.78
CURRENCY........................ GBP
INTENDED SETTLEMENT DATE........ 27/04/2026
SAFEKEEPING ACCOUNT............. SAFE-76220314
COUNTERPARTY DELIVERING AGENT... FDILZZS7
PLACE OF SETTLEMENT (PSET)...... ICSDZZB1XXX
FRONT OFFICE TRADE ID........... TRD-5251160
BOOK............................ MULTI-ASSET-03
INSTRUCTION ENTERED BY.......... DF39
MATCHING........................ Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 23 Apr 2026, Custodian Bank Example via SWIFT ===
RCVD 2026-04-23 18:14:57 INPUT QUEUE CUSTODY-IN
{1:F01KLZTZZV6XXXX0000000000}{2:O548VZTYZZI6XXXXN}{4:
:16R:GENL
:20C::SEME//CST7586581253
:23G:INST
:16R:LINK
:20C::RELA//INS92395712
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZTYKXJEWKI3
:36B::SETT//UNIT/133294,
:98A::SETT//20260427
:16S:SETTRAN
-}

=== Document 3 of 5: Custodian email, 23/04/2026, Custodian Bank Example client service ===
From: client.service@custodian.example
Subject: Status advice for your ref INS92395712

FYI, see below.

---------- Forwarded message ----------
From: settlements@custodian.example
Date: 23/04/2026

> <AppHdr><BizMsgIdr>CST1257143191</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-23T23:42:14Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>INS92395712</AcctOwnrTxId><AcctSvcrTxId>CST1257143191</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZTYKXJEWKI3</ISIN></FinInstrmId>
>    <SttlmQty><Unit>133294</Unit></SttlmQty>
>    <SttlmDt>2026-04-27</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 4 of 5: Desk chat, 2026-04-24, Settlements desk chat ===
[00:05] Uma Fixtureson: got a query from the client team on INS92395712
[00:10] Uma Fixtureson: custodian shows it matched, should go on ISD
[00:19] Jun Fakenham-Lowe: will check again after the night cycle
[00:26] Uma Fixtureson: understood, I'll let the client team know

=== Document 5 of 5: MT548-style status advice, 2026-04-27, Custodian Bank Example via SWIFT ===
RCVD 2026-04-27 08:31:39 INPUT QUEUE CUSTODY-IN
{1:F01KLZTZZV6XXXX0000000000}{2:O548VZTYZZI6XXXXN}{4:
:16R:GENL
:20C::SEME//CST5962252236
:23G:INST
:98C::PREP//20260427082850
:16R:LINK
:20C::RELA//INS92395712
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//PART
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZTYKXJEWKI3
DEMOWORTH RETAIL ORD SHS
:36B::SETT//UNIT/133294,
:36B::PSTA//UNIT/66100,
:36B::RSTA//UNIT/67194,
:19A::SETT//GBP23442415,78
:19A::PSTA//GBP11625007,00
:19A::RSTA//GBP11817408,78
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260427
:16R:SETPRTY
:95P::DEAG//FDILZZS7
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SAFE-76220314
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "INS92395712", "source_document": 1}, "safekeeping_account": {"value": "SAFE-76220314", "source_document": 1}, "isin": {"value": "ZZTYKXJEWKI3", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "133294", "source_document": 1}, "settlement_amount": {"value": "23442415.78", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "trade_date": {"value": "UNKNOWN", "source_document": null}, "intended_settlement_date": {"value": "2026-04-27", "source_document": 1}, "counterparty_bic": {"value": "FDILZZS7", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-04-23T18:14:57", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-04-23T23:42:14", "source_document": 3}, {"status": "partially_settled", "reason_codes": ["PART"], "timestamp": "2026-04-27T08:31:39", "source_document": 5}], "latest_status": {"value": "partially_settled", "source_document": 5}, "settled_quantity": {"value": "66100", "source_document": 5}, "remaining_quantity": {"value": "67194", "source_document": 5}, "settled_amount": {"value": "11625007.00", "source_document": 5}, "remaining_amount": {"value": "11817408.78", "source_document": 5}, "consistency": []}`

## a-extract-r3val-0288 (settlement, layout kv, noise cancel_resend, out_of_order)

```text
=== Document 1 of 9: Settlement instruction summary, 16/01/2026, Settlement system export ===
Our reference: STL29096919
Instruction status: CANCELLED
Fund / client: Mockford Pension Fund
Executing broker: Sampleton Brokers
Settlement type: DELIVER AGAINST PAYMENT - DVP
ISIN: ZZGBVP42XZF4
Security: DEMOWORTH RETAIL ORD SHS
Quantity: 191,131 UNITS
Settlement amount: 59,994,109.59
Currency: GBP
Trade date: 2026-01-16
Intended settlement date: 2026-01-20
Safekeeping account: 23230361
Counterparty receiving agent: MYIUZZS7001
Place of settlement (PSET): ICSDZZB1XXX
Our custodian: Global Custody Example
Front office trade ID: FO-4293955
Book: EQ-CASH-01
Instruction entered by: PL60
Matching: Required (CSD matching)

=== Document 2 of 9: MT548-style status advice, 20/01/2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-20 06:25:31
{1:F01IPSDZZI0XXXX0000000000}{2:O548XDDRZZS0XXXXN}{4:
:16R:GENL
:20C::SEME//CST4449262900
:23G:INST
:98C::PREP//20260120062216
:16R:LINK
:20C::RELA//STL60136740
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//PART
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZGBVP42XZF4
:36B::SETT//UNIT/191131,
:36B::PSTA//UNIT/122200,
:36B::RSTA//UNIT/68931,
:19A::PSTA//GBP38357358,00
:19A::RSTA//GBP21636751,59
:98A::SETT//20260120
:16S:SETTRAN
-}

=== Document 3 of 9: Settlement instruction summary, 16/01/2026, Settlement system export ===
Our reference: STL60136740
Instruction status: SENT
Replaces: STL29096919 (cancelled)
Fund / client: Mockford Pension Fund
Executing broker: Sampleton Brokers
Settlement type: DELIVER AGAINST PAYMENT - DVP
ISIN: ZZGBVP42XZF4
Security: DEMOWORTH RETAIL ORD SHS
Quantity: 191,131 UNITS
Settlement amount: 59,994,109.59
Currency: GBP
Trade date: 2026-01-16
Intended settlement date: 2026-01-20
Safekeeping account: 23230361
Counterparty receiving agent: MYIUZZS7001
Place of settlement (PSET): CSDGZZL1
Our custodian: Global Custody Example
Front office trade ID: FO-4293955
Book: EQ-CASH-01
Instruction entered by: PL60 (amendment)
Matching: Required (CSD matching)

=== Document 4 of 9: sese.024-style status advice, 20/01/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST3102532151</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-20T07:56:16Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL60136740</AcctOwnrTxId><AcctSvcrTxId>CST3102532151</AcctSvcrTxId></TxId>
  <SttlmSts><Sttld/></SttlmSts>
  <PrtlSttlm>
   <SttldQty><Unit>191131</Unit></SttldQty>
   <RmngQty><Unit>0</Unit></RmngQty>
   <SttldAmt Ccy="GBP">59994109.59</SttldAmt>
   <RmngAmt Ccy="GBP">0.00</RmngAmt>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZGBVP42XZF4</ISIN></FinInstrmId>
   <SttlmQty><Unit>191131</Unit></SttlmQty>
   <SttlmDt>2026-01-20</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 9: MT548-style status advice, 16/01/2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-16 16:07:00
{1:F01IPSDZZI0XXXX0000000000}{2:O548XDDRZZS0XXXXN}{4:
:16R:GENL
:20C::SEME//CST8715549702
:23G:INST
:16R:LINK
:20C::RELA//STL29096919
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZGBVP42XZF4
DEMOWORTH RETAIL ORD SHS
:36B::SETT//UNIT/191131,
:19A::SETT//GBP59994109,59
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260120
:98A::TRAD//20260116
:16R:SETPRTY
:95P::REAG//MYIUZZS7001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//23230361
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 6 of 9: MT548-style status advice, 16/01/2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-16 18:02:15
{1:F01IPSDZZI0XXXX0000000000}{2:O548XDDRZZS0XXXXN}{4:
:16R:GENL
:20C::SEME//CST9905770318
:23G:INST
:16R:LINK
:20C::RELA//STL60136740
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DQUA
:16S:REAS
:16R:REAS
:24B::NMAT//DDAT
:16S:REAS
:16R:REAS
:24B::NMAT//DCUR
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZGBVP42XZF4
:36B::SETT//UNIT/191131,
:98A::SETT//20260120
:16S:SETTRAN
-}

=== Document 7 of 9: Desk chat, 16/01/2026, Settlements desk chat ===
[21:48] Kemi Sandboxer: Sampleton Brokers emailed about STL60136740, do we know where it is?
[21:56] Kemi Sandboxer: has the client been told?
[22:05] Vik Mockridge: not yet, waiting until we know more
[22:11] Kemi Sandboxer: custodian shows it matched, should go on ISD
[22:12] Vik Mockridge: will check again after the night cycle
[22:17] Kemi Sandboxer: ok, leave it with me

=== Document 8 of 9: MT548-style status advice, 16/01/2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-16 17:51:44
{1:F01IPSDZZI0XXXX0000000000}{2:O548XDDRZZS0XXXXN}{4:
:16R:GENL
:20C::SEME//CST7642446556
:23G:INST
:98C::PREP//20260116175052
:16R:LINK
:20C::RELA//STL60136740
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZGBVP42XZF4
:36B::SETT//UNIT/191131,
:98A::SETT//20260120
:16S:SETTRAN
-}

=== Document 9 of 9: MT548-style status advice, 16/01/2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-01-16 21:37:24
{1:F01IPSDZZI0XXXX0000000000}{2:O548XDDRZZS0XXXXN}{4:
:16R:GENL
:20C::SEME//CST9528010320
:23G:INST
:98C::PREP//20260116213342
:16R:LINK
:20C::RELA//STL60136740
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZGBVP42XZF4
:36B::SETT//UNIT/191131,
:98A::SETT//20260120
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL60136740", "source_document": 3}, "safekeeping_account": {"value": "23230361", "source_document": 3}, "isin": {"value": "ZZGBVP42XZF4", "source_document": 3}, "settlement_type": {"value": "DVP", "source_document": 3}, "quantity": {"value": "191131", "source_document": 3}, "settlement_amount": {"value": "59994109.59", "source_document": 3}, "currency": {"value": "GBP", "source_document": 3}, "trade_date": {"value": "2026-01-16", "source_document": 3}, "intended_settlement_date": {"value": "2026-01-20", "source_document": 3}, "counterparty_bic": {"value": "MYIUZZS7001", "source_document": 3}, "place_of_settlement": {"value": "CSDGZZL1", "source_document": 3}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-01-16T17:51:44", "source_document": 8}, {"status": "unmatched", "reason_codes": ["DQUA", "DDAT", "DCUR"], "timestamp": "2026-01-16T18:02:15", "source_document": 6}, {"status": "matched", "reason_codes": [], "timestamp": "2026-01-16T21:37:24", "source_document": 9}, {"status": "partially_settled", "reason_codes": ["PART"], "timestamp": "2026-01-20T06:25:31", "source_document": 2}, {"status": "settled", "reason_codes": [], "timestamp": "2026-01-20T07:56:16", "source_document": 4}], "latest_status": {"value": "settled", "source_document": 4}, "settled_quantity": {"value": "191131", "source_document": 4}, "remaining_quantity": {"value": "0", "source_document": 4}, "settled_amount": {"value": "59994109.59", "source_document": 4}, "remaining_amount": {"value": "0.00", "source_document": 4}, "consistency": [{"field": "instruction_reference", "documents": [1, 3, 5], "authoritative_document": 3, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "place_of_settlement", "documents": [1, 3, 5], "authoritative_document": 3, "rule": "A cancelled instruction is replaced by its re-sent instruction."}]}`
