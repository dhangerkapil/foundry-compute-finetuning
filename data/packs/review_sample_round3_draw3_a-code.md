# Review sample, round 3 (generator 1.2.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 3. Verdicts are in data/REVIEW.md.

## a-code-r3train-1613 (dispute, layout contacts_first/posted_only, noise mixed_date_formats)

```text
=== Document 1 of 4: Letter, March 17, 2026, Cardholder ===
Mara Specimen
1722 Fixture Way
Fixture City AZ 00096

March 17, 2026

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I paid Meridian Car Rental for a booking that never happened. There was no car for me at the desk when I arrived. The booking reference was BK-146334. I waited all day and nobody came. I contacted Meridian Car Rental about this and they never replied.

If you need me to fill in a form, please send it to me. I have been a customer for years and this is the first time I have had to do this. My budget is tight this month, so this matters to me.

Yours faithfully,
Mara Specimen

=== Document 2 of 4: Web dispute form, 2026-03-31, Cardholder ===
Submitted: March 31, 2026
Name: Mara Specimen
Contact phone: (201) 555-0151
What happened: I am writing again about the charges I reported. I have not heard anything yet, so I am chasing this. This is on my credit card.
Anything else: I keep my receipts, so I can send anything you need.

=== Document 3 of 4: Statement extract, 03/21/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Mara Specimen
Card number: XXXX-XXXX-XXXX-4495
Statement date: 03/21/2026
Statement period: 02/20/2026 to 03/21/2026
All amounts in USD.

Posted     | Description                                 | Amount (USD)
-----------+---------------------------------------------+-------------
02/22/2026 | MARLOW SHOE CO #3955 AZ                     | 48.47       
02/23/2026 | LANTERN STREET DI FIXTURE CIT AZ            | 141.89      
02/24/2026 | KETTLEBELL ONLINE 555-0178 AZ               | 41.63       
02/24/2026 | HEARTH AND HARVEST FOODS FIXTURE CITY AZ    | 198.60      
02/26/2026 | MARLOW SHOE CO #3955 AZ                     | 105.65      
02/28/2026 | CORNER BASKET FIXTURE CITY AZ               | 179.78      
03/01/2026 | CEDARLINE STREAMING FIXTURE CITY AZ         | 26.59       
03/01/2026 | MARLOW SHOE CO #3955 AZ                     | 162.17      
03/02/2026 | SQ *QUILLMARK OFFICE SUPPLY FIXTURE CITY AZ | 155.33      
03/03/2026 | TST* ORCHARD TABLE CAF FIXTURE CITY AZ      | 162.45      
03/03/2026 | PAYMENT - THANK YOU                         | 144.38 CR   
03/04/2026 | MERIDIAN CAR RENTAL FIXTURE CITY AZ         | 854.94      
03/06/2026 | MARLOW SHOE CO #3955 AZ                     | 251.32      
03/06/2026 | READWISE DIGIT readwise.example AZ          | 51.61       
03/09/2026 | FERNHILL GARDEN CENTRE #5830 AZ             | 376.16      
03/09/2026 | SQ *QUILLMARK OFFICE SUPPLY FIXTURE CITY AZ | 49.64       
03/10/2026 | CLOUDNEST STORAGE PLAN 555-0193 AZ          | 48.12       
03/10/2026 | FIELDSTONE MARKET FIXTURE CITY AZ           | 64.21       
03/15/2026 | KETTLEBELL ONLINE 555-0178 AZ               | 61.79       
03/16/2026 | ROADMARK FUEL #424 AZ                       | 58.96

=== Document 4 of 4: Order confirmation, 3 Mar 2026, Cardholder upload ===
Meridian Car Rental
Date: 3 Mar 2026
Total: $854.94
Entry mode: Contactless
Thank you for your purchase
```

Gold: `{"code": ["DSP-GS-02"], "transaction_codes": ["DSP-GS-02"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-05-20", "notice_timely": "yes", "acknowledge_by": "2026-04-16", "resolve_by": "2026-06-15"}]}`

## a-code-r3train-1481 (settlement_break, layout screen, noise cancel_resend, mixed_date_formats, out_of_order)

```text
=== Document 1 of 8: Settlement instruction summary, 2026-07-06, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. BO67745467
INSTRUCTION STATUS............. CANCELLED
FUND / CLIENT.................. Testwood Wealth
EXECUTING BROKER............... Example Securities
SETTLEMENT TYPE................ DELIVER FREE - DFP
ISIN........................... ZZK9MITCISM2
SECURITY....................... FICTOR MINING ORD SHS
QUANTITY....................... 93,000 UNITS
SETTLEMENT AMOUNT.............. n/a (free of payment)
TRADE DATE..................... July 6, 2026
INTENDED SETTLEMENT DATE....... July 7, 2026
SAFEKEEPING ACCOUNT............ 49230199
COUNTERPARTY RECEIVING AGENT... SPIJZZJ5
PLACE OF SETTLEMENT (PSET)..... CSDUZZN2XXX

=== Document 2 of 8: sese.024-style status advice, 07/06/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7541837138</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-06T09:44:06Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO67745467</AcctOwnrTxId><AcctSvcrTxId>GC7541837138</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANI</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>FREE</Pmt>
   <FinInstrmId><ISIN>ZZK9MITCISM2</ISIN></FinInstrmId>
   <SttlmQty><Unit>93000</Unit></SttlmQty>
   <TradDt>2026-07-06</TradDt>
   <SttlmDt>2026-07-07</SttlmDt>
   <SfkpgAcct>49230199</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN2XXX</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>SPIJZZJ5</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 8: MT548-style status advice, July 6, 2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-07-06 22:15:11 UTC
{1:F01QYFCZZH2XXXX0000000000}{2:O548NQRYZZE4XXXXN}{4:
:16R:GENL
:20C::SEME//S7586537501
:23G:INST
:98C::PREP//20260706221242
:16R:LINK
:20C::RELA//STL20999466
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DQUA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZK9MITCISM2
:36B::SETT//UNIT/93000,
:98A::SETT//20260707
:16S:SETTRAN
-}

=== Document 4 of 8: Settlement instruction summary, July 6, 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. STL20999466
INSTRUCTION STATUS............. LIVE
REPLACES....................... BO67745467 (cancelled)
EXECUTING BROKER............... Example Securities
SETTLEMENT TYPE................ Deliver free of payment (DFP)
ISIN........................... ZZK9MITCISM2
SECURITY....................... FICTOR MINING ORD SHS
QUANTITY....................... 93,000 UNITS
SETTLEMENT AMOUNT.............. n/a (free of payment)
TRADE DATE..................... July 6, 2026
INTENDED SETTLEMENT DATE....... July 7, 2026
SAFEKEEPING ACCOUNT............ 49230199
COUNTERPARTY RECEIVING AGENT... MPJEZZI2001
PLACE OF SETTLEMENT (PSET)..... CSDUZZN2XXX

=== Document 5 of 8: MT548-style status advice, 07/07/2026, Global Custody Example via SWIFT ===
RCVD 2026-07-07 10:21:00 INPUT QUEUE CUSTODY-IN
{1:F01QYFCZZH2XXXX0000000000}{2:O548NQRYZZE4XXXXN}{4:
:16R:GENL
:20C::SEME//S2638158619
:23G:INST
:16R:LINK
:20C::RELA//STL20999466
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DQUA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZK9MITCISM2
FICTOR MINING ORD SHS
:36B::SETT//UNIT/93000,
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//FREE
:98A::SETT//20260707
:98A::TRAD//20260706
:16R:SETPRTY
:95P::REAG//MPJEZZI2001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN2XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//49230199
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 6 of 8: sese.024-style status advice, July 6, 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC2063457820</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-06T19:52:06Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL20999466</AcctOwnrTxId><AcctSvcrTxId>GC2063457820</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZK9MITCISM2</ISIN></FinInstrmId>
   <SttlmQty><Unit>93000</Unit></SttlmQty>
   <SttlmDt>2026-07-07</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 8: sese.024-style status advice, 07/07/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S2152534012</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-07T04:21:16Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL20999466</AcctOwnrTxId><AcctSvcrTxId>S2152534012</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DQUA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZK9MITCISM2</ISIN></FinInstrmId>
   <SttlmQty><Unit>93000</Unit></SttlmQty>
   <SttlmDt>2026-07-07</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 8 of 8: sese.024-style status advice, July 6, 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S7559333566</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-06T09:14:06Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO67745467</AcctOwnrTxId><AcctSvcrTxId>S7559333566</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>FREE</Pmt>
   <FinInstrmId><ISIN>ZZK9MITCISM2</ISIN></FinInstrmId>
   <SttlmQty><Unit>93000</Unit></SttlmQty>
   <TradDt>2026-07-06</TradDt>
   <SttlmDt>2026-07-07</SttlmDt>
   <SfkpgAcct>49230199</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN2XXX</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>SPIJZZJ5</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-TDM-01"]}`

## a-code-r3train-1469 (settlement_break, layout screen, noise mixed_date_formats)

```text
=== Document 1 of 5: Settlement instruction summary, 2026-01-05, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE.................. STL65726764
INSTRUCTION STATUS............. LIVE
FUND / CLIENT.................. Examplegate Asset Management
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ Deliver vs payment (DVP)
ISIN........................... ZZITEHUNEH93
SECURITY....................... MOCKRIDGE INDUSTRIAL 5.0% 2036
QUANTITY....................... 4277000 FAMT
SETTLEMENT AMOUNT.............. 3,751,400.43
CURRENCY....................... GBP
TRADE DATE..................... 05/01/2026
INTENDED SETTLEMENT DATE....... 07/01/2026
SAFEKEEPING ACCOUNT............ 29998501
COUNTERPARTY RECEIVING AGENT... EOCBZZO5
PLACE OF SETTLEMENT (PSET)..... CSDGZZL1

=== Document 2 of 5: sese.024-style status advice, 05/01/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC4559813726</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-05T23:20:58Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL65726764</AcctOwnrTxId><AcctSvcrTxId>GC4559813726</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZITEHUNEH93</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>4277000</FaceAmt></SttlmQty>
   <SttlmDt>2026-01-07</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 5: MT548-style status advice, 6 Jan 2026, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-01-06 00:05:49 UTC
{1:F01WHIMZZR5XXXX0000000000}{2:O548KBGBZZX8XXXXN}{4:
:16R:GENL
:20C::SEME//GC3777734771
:23G:INST
:98C::PREP//20260106000206
:16R:LINK
:20C::RELA//STL65726764
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZITEHUNEH93
:36B::SETT//FAMT/4277000,
:98A::SETT//20260107
:16S:SETTRAN
-}

=== Document 4 of 5: MT548-style status advice, 7 Jan 2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-01-07 05:36:38
{1:F01WHIMZZR5XXXX0000000000}{2:O548KBGBZZX8XXXXN}{4:
:16R:GENL
:20C::SEME//GC9806179884
:23G:INST
:16R:LINK
:20C::RELA//STL65726764
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//SETTLEMENT HALTED, SECURITY SUSPENDED FROM TRADING
:16S:REAS
:16R:REAS
:24B::PEND//FUTU
:70D::REAS//MARKET CLOSED ON INTENDED SETTLEMENT DATE, LOCAL HOLIDAY
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZITEHUNEH93
MOCKRIDGE INDUSTRIAL 5.0% 2036
:36B::SETT//FAMT/4277000,
:19A::SETT//GBP3751400,43
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260107
:98A::TRAD//20260105
:16R:SETPRTY
:95P::REAG//EOCBZZO5
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDGZZL1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//29998501
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 5 of 5: Desk chat, 07/01/2026, Settlements desk chat ===
[05:57] Nia Sandboxer: STL65726764 still on the exceptions list, MOCKRIDGE INDUSTRIAL 5.0% 2036
[05:59] Ivo Trialby: latest from the custodian: the security is suspended
[06:06] Nia Sandboxer: corporate actions team is confirming the event
[06:09] Ivo Trialby: also it's a market holiday there, both still open
[06:12] Otto Fixtureson: the earlier issue (we sent the instruction after the deadline) is fixed now
[06:19] Otto Fixtureson: cc'ing the client team
```

Gold: `{"code": ["SBR-CAH-02", "SBR-CPM-05"]}`

## a-code-r3train-2119 (dispute, layout contacts_first/post_trans_ref, noise mixed_date_formats)

```text
=== Document 1 of 3: Call note, 07/06/2026, Contact centre ===
CALL NOTE | agent: Sam O. | caller: Noor Ashgrove-Test | 6 Jul 2026
- Caller verified via security questions as Noor Ashgrove-Test.
- Caller states: the monitor I bought from Circuitry Outlet never turned up.
- I ordered it online.
- The order number was ORD-416581 and delivery was promised within a week.
- I see in-store purchases at Cedar & Pine Outfitters for 77.96 USD on June 18, 2026 that I did not make.
- I still have the card; it must have been cloned.
- A friend said card skimmers were found at petrol stations near me.
- The card has been in my wallet the whole time.
- Voltmere Tech confirmed a refund for my purchase, but it has not appeared on my account.
- It has now been more than three weeks.
- Explained provisional credit process. Caller understood.
- Call duration 9 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 3: Chat transcript, 19 Jul 2026, Contact centre ===
Chat session started 19 Jul 2026 09:00
[09:01] Agent (Priya): Hi, thanks for contacting us. How can I help today?
[09:02] Noor: Hi, I need to dispute something on my card.
[09:02] Agent (Priya): I can help with that. Can you confirm your full name and the first line of your address?
[09:03] Noor: Noor Ashgrove-Test, 2764 Placeholder Avenue.
[09:03] Agent (Priya): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[09:04] Noor: I am writing again about the charges I reported.
[09:06] Noor: Following up as promised.
[09:07] Noor: My budget is tight this month, so this matters to me.
[09:09] Agent (Priya): Thank you. Is there anything else you want to dispute?
[09:10] Noor: This has caused me a lot of stress and I would like it resolved.
[09:14] Agent (Priya): I have raised a dispute for you. You will get an update by email.

=== Document 3 of 3: Statement extract, 07/05/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Noor Ashgrove-Test
Card number: XXXX-XXXX-XXXX-4379
Statement date: 07/05/2026
Statement period: 06/05/2026 to 07/05/2026
All amounts in USD.

Posted     | Trans      | Reference  | Description                                         | Amount (USD)
-----------+------------+------------+-----------------------------------------------------+-------------
06/12/2026 | 06/11/2026 | 1467689957 | PAYPAL *READWISE DIGIT 555-0131 MN                  | 86.51       
06/12/2026 | 06/11/2026 | 3470550124 | PRAIRIE GAS AND GO #6304 MN                         | 87.94       
06/15/2026 | 06/13/2026 | 9944052977 | PAYPAL *PINECREST FITNESS CLUB pinecrest.example MN | 26.18       
06/16/2026 | 06/15/2026 | 2722483961 | CORNER BASKET GROCERY #6428 MN                      | 152.60      
06/16/2026 | 06/15/2026 | 9250905000 | KETTLEBELL ONLINE COACHING DEMO FALLS MN            | 16.83       
06/16/2026 | 06/16/2026 | 7056601973 | PAYPAL *CEDARLINE STREAMIN cedarline.example MN     | 12.82       
06/17/2026 | 06/17/2026 | 4714541915 | SQ *QUILLMARK OFFICE SUPPLY DEMO FALLS MN           | 324.63      
06/20/2026 | 06/18/2026 | 5088858509 | PRAIRIE GAS AND GO #6304 MN                         | 88.64       
06/21/2026 | 06/19/2026 | 6881214184 | CORNER BASKET GROCERY #6428 MN                      | 129.70      
06/21/2026 | 06/20/2026 | 4342579613 | PAYPAL *CEDARLINE STREAMIN cedarline.example MN     | 77.76       
06/21/2026 | 06/20/2026 | 1629923258 | SQ *QUILLMARK OFFICE SUPPLY DEMO FALLS MN           | 426.66      
06/22/2026 | 06/17/2026 | 6355664572 | CIRCUITRY OUTLET DEMO FALLS MN                      | 814.10      
06/22/2026 | 06/18/2026 | 1527933004 | SQ *CEDAR AND PINE OU DEMO FALLS MN                 | 77.96       
06/22/2026 | 06/21/2026 | 9548256587 | SQ *LANTERN STREET #7905 MN                         | 108.75      
06/22/2026 | 06/22/2026 | 4324427465 | COPPERLEAF GRILL #4985 MN                           | 219.75      
06/22/2026 | 06/22/2026 | 7329744847 | PAYMENT - THANK YOU                                 | 1,123.83 CR 
06/23/2026 | 06/22/2026 | 2426395468 | FIELDSTONE MARKET #5820 MN                          | 177.24      
06/23/2026 | 06/22/2026 | 9062062411 | VOLTMERE TECH DEMO FALLS MN                         | 98.32       
06/23/2026 | 06/23/2026 | 4619445090 | CORNER BASKET GROCERY #6428 MN                      | 31.94       
06/25/2026 | 06/25/2026 | 5790598140 | ROADMARK FUEL #6860 MN                              | 56.88       
06/26/2026 | 06/25/2026 | 9627980508 | PAYPAL *CEDARLINE STREAMIN cedarline.example MN     | 37.66       
06/27/2026 | 06/26/2026 | 2434182210 | PAYPAL *CEDARLINE STREAMIN cedarline.example MN     | 69.00       
06/28/2026 | 06/27/2026 | 1881571486 | TIDEWATER APPAREL DEMO FALLS MN                     | 51.16       
06/30/2026 | 06/29/2026 | 3483719574 | FIELDSTONE MARKET #5820 MN                          | 61.92       
07/01/2026 | 06/30/2026 | 7255383877 | FIELDSTONE MARKET #5820 MN                          | 194.70
```

Gold: `{"code": ["DSP-GS-01", "DSP-FR-03", "DSP-RC-01"], "transaction_codes": ["DSP-GS-01", "DSP-FR-03", "DSP-RC-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-09-03", "notice_timely": "yes", "acknowledge_by": "2026-08-05", "resolve_by": "2026-10-04"}, {"code": "DSP-FR-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-09-03", "notice_timely": "yes", "acknowledge_by": "2026-08-05", "resolve_by": "2026-10-04"}, {"code": "DSP-RC-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(4)", "statement_deadline": "2026-09-03", "notice_timely": "yes", "acknowledge_by": "2026-08-05", "resolve_by": "2026-10-04"}]}`

## a-code-r3train-2231 (settlement_break, layout table, noise mixed_date_formats)

```text
=== Document 1 of 4: Settlement instruction summary, August 20, 2026, Settlement system export ===
Field                         | Value
------------------------------+---------------------------
Our reference                 | INS17868583
Instruction status            | LIVE - AWAITING SETTLEMENT
Executing broker              | Example Securities
Settlement type               | Receive vs payment (RVP)
ISIN                          | ZZ7KRAMHR962
Security                      | STUBBINGTON MEDIA COM
Quantity                      | 23000 UNITS
Settlement amount             | 3,677,240.00
Currency                      | USD
Trade date                    | 08/20/2026
Intended settlement date      | 08/21/2026
Counterparty delivering agent | GEHOZZB7001
Place of settlement (PSET)    | CSDUZZN2XXX
Our custodian                 | Custodian Bank Example

=== Document 2 of 4: sese.024-style status advice, 2026-08-20, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7848667838</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-20T19:31:21Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS17868583</AcctOwnrTxId><AcctSvcrTxId>GC7848667838</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ7KRAMHR962</ISIN></FinInstrmId>
   <SttlmQty><Unit>23000</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">3677240.00</Amt></SttlmAmt>
   <TradDt>2026-08-20</TradDt>
   <SttlmDt>2026-08-21</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN2XXX</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>GEHOZZB7001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: MT548-style status advice, 2026-08-20, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-20 23:44:08
{1:F01ZKFNZZF1XXXX0000000000}{2:O548OGRVZZS1XXXXN}{4:
:16R:GENL
:20C::SEME//GC8317107926
:23G:INST
:98C::PREP//20260820234319
:16R:LINK
:20C::RELA//INS17868583
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ7KRAMHR962
:36B::SETT//UNIT/23000,
:98A::SETT//20260821
:16S:SETTRAN
-}

=== Document 4 of 4: sese.024-style status advice, 2026-08-21, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC5141132462</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-21T05:10:59Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS17868583</AcctOwnrTxId><AcctSvcrTxId>GC5141132462</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>CASH CAP REACHED AT SETTLEMENT AGENT, PAYMENT HELD</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ7KRAMHR962</ISIN></FinInstrmId>
   <SttlmQty><Unit>23000</Unit></SttlmQty>
   <SttlmDt>2026-08-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-CSH-02"]}`

## a-code-r3train-0649 (settlement_break, layout screen, noise none)

```text
=== Document 1 of 4: Settlement instruction summary, 2026-02-17, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. SI64295936
INSTRUCTION STATUS............. SENT
EXECUTING BROKER............... Example Securities
SETTLEMENT TYPE................ Deliver vs payment (DVP)
ISIN........................... ZZI3H37AC671
SECURITY....................... SANDBOXER LOGISTICS ORD
QUANTITY....................... 239,490 UNITS
SETTLEMENT AMOUNT.............. 24,997,966.20
CURRENCY....................... USD
TRADE DATE..................... 2026-02-17
INTENDED SETTLEMENT DATE....... 2026-02-18
SAFEKEEPING ACCOUNT............ 70572546
COUNTERPARTY RECEIVING AGENT... XGRDZZC4
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1

=== Document 2 of 4: MT548-style status advice, 2026-02-17, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-02-17 14:06:18
{1:F01ZCHNZZA6XXXX0000000000}{2:O548IMSOZZB1XXXXN}{4:
:16R:GENL
:20C::SEME//GC5322235184
:23G:INST
:16R:LINK
:20C::RELA//SI64295936
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZI3H37AC671
:36B::SETT//UNIT/239490,
:98A::SETT//20260218
:16S:SETTRAN
-}

=== Document 3 of 4: MT548-style status advice, 2026-02-17, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-02-17 19:55:10
{1:F01ZCHNZZA6XXXX0000000000}{2:O548IMSOZZB1XXXXN}{4:
:16R:GENL
:20C::SEME//GC9997263678
:23G:INST
:16R:LINK
:20C::RELA//SI64295936
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//CPTY INSTRUCTED FREE OF PAYMENT, OURS IS AGAINST PAYMENT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZI3H37AC671
:36B::SETT//UNIT/239490,
:98A::SETT//20260218
:16S:SETTRAN
-}

=== Document 4 of 4: MT548-style status advice, 2026-02-17, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-02-17 22:26:35 UTC
{1:F01ZCHNZZA6XXXX0000000000}{2:O548IMSOZZB1XXXXN}{4:
:16R:GENL
:20C::SEME//CST3702367954
:23G:INST
:16R:LINK
:20C::RELA//SI64295936
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//CPTY INSTRUCTED FREE OF PAYMENT, OURS IS AGAINST PAYMENT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZI3H37AC671
:36B::SETT//UNIT/239490,
:98A::SETT//20260218
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-TDM-08"]}`

## a-code-r3train-1576 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, ocr)

```text
=== Document 1 of 6: Email, 2026-04-06, Cardholder ===
From: Quin Quillfeather <quin.quillfeather@example.com>
To: disputes@bank.example
Date: 04/06/2026
Subject: Disputed charges

Hello,

There is a charge from Cedar & Pine Outfitters on February 16, 2026 that I did not make. My card is still in my wallet; it looks like my card details were used on a website. I have not shared my card details with anyone and I have not lost my card. I already phoned you about this on 2026-04-02 but nothing has happened.

My budget is tight this month, so this matters to me. Please let me know what else you need from me. Can you confirm you have received this and tell me what happens next?

Thanks,
Quin Quillfeather

=== Document 2 of 6: Letter, April 9, 2026, Cardholder ===
Quin Quillfeather
9887 Test Court
Sampleton OH 00063

04/09/2026

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I am writing again about the charges I reported. Following up as promised.

Honestly I am frustrated, because I only noticed this when I was going through my statement. I have checked with everyone in my household and nobody else uses this card. If you need me to fill in a form, please send it to me. I check my account every week and I am careful with my card.

Yours faithfully,
Quin Quillfeather

=== Document 3 of 6: Letter, 04/14/2026, Cardholder ===
Quin Quillfeather
9887 Test Court
Sampleton OH 00063

04/14/2026

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I am writing again about the charges I reported. Following up as promised. This is on my debit card.

Please let me know what else you need from me. Honestly I am frustrated, because I only noticed this when I was going through my statement. Can you confirm you have received this and tell me what happens next?

Yours faithfully,
Quin Quillfeather

=== Document 4 of 6: Statement extract, 03/15/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Quin Quillfeather
Account reference: 48763596
Closing date: 03/15/2026
Statement period: 02/12/2026 to 03/15/2026
All amounts in USD.

Trans date | Post date  | Description                                 | Amount (USD)
-----------+------------+---------------------------------------------+-------------
02/16/2026 | 02/19/2026 | SP CEDAR AND PINE OUTFITTERS 555-0118 OH    | 163.54      
02/18/2026 | 02/19/2026 | FERNHILL GARDEN CENTRE SAMPLETON OH         | 382.84      
02/18/2026 | 02/19/2026 | PRAIRIE GAS AND GO SAMPLETON OH             | 92.95       
02/20/2026 | 02/22/2026 | PAYPAL *READWISE DIGITAL SAMPLETON OH       | 43.40       
02/22/2026 | 02/22/2026 | PRAIRIE GAS AND GO SAMPLETON OH             | 44.90       
02/21/2026 | 02/23/2026 | ROADMARK FUEL SAMPLETON OH                  | 24.05       
02/22/2026 | 02/23/2026 | PRAIRIE GAS AND GO SAMPLETON OH             | 77.40       
02/23/2026 | 02/25/2026 | HEARTH AND HARVEST FOODS SAMPLETON OH       | 25.91       
02/23/2026 | 02/25/2026 | TIDEWATER APPAREL #722 OH                   | 145.15      
02/25/2026 | 02/25/2026 | BRIGHTLOOM HOME GOODS SAMPLETON OH          | 420.72      
02/25/2026 | 02/27/2026 | ROADMARK FUEL SAMPLETON OH                  | 85.07       
02/26/2026 | 02/27/2026 | ORCHARD TABLE CAFE #5409 OH                 | 149.17      
03/01/2026 | 03/02/2026 | TST* SALTGRASS KITCHEN #5014 OH             | 131.59      
03/03/2026 | 03/03/2026 | FERNHILL GARDEN CENTRE SAMPLETON OH         | 442.66      
03/02/2026 | 03/04/2026 | PAYPAL *CLOUDNEST STORAGE PLAN SAMPLETON OH | 67.88       
03/07/2026 | 03/09/2026 | FERNHILL GARDEN CENTRE SAMPLETON OH         | 161.85      
03/09/2026 | 03/10/2026 | FIELDSTONE MARKET #9152 OH                  | 139.30      
03/10/2026 | 03/10/2026 | FERNHILL GARDEN CENTRE SAMPLETON OH         | 404.80      
03/09/2026 | 03/11/2026 | CORNER BASKET GROCERY #2370 OH              | 196.78      
03/09/2026 | 03/11/2026 | SQ *QUILLMARK OFFICE SAMPLETON OH           | 325.08      
03/11/2026 | 03/12/2026 | ORCHARD TABLE CAFE #5409 OH                 | 29.25

=== Document 5 of 6: Bank letter, 10 Apr 2026, First Example Bank ===
Dear Quin Quillfeather,

We have received your dispute and are investigating it.
Your case reference is CS-2026066-543.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank

=== Document 6 of 6: Card status screen, 3 Apr 2026, Attachment ===
Card XXXX-XXXX-XXXX-9032 status: BLOCKED
Block reason: suspected fraud
Blocked on: 2026-04-02
Replacement card ordered.
```

Gold: `{"code": ["DSP-FR-01"], "transaction_codes": ["DSP-FR-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-05-14", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-04-16", "resolve_by": "2026-05-17"}]}`

## a-code-r3train-0180 (mcc, layout three_docs, noise agent_suggested_code, aggregator_prefix)

```text
=== Document 1 of 3: Merchant application summary, 2026-01-25, Acquirer onboarding portal ===
Legal name: Trialby Enterprises Inc.
Doing business as (DBA): Fixtureson's Car Spares
Business address: 2813 Sample Lane, Sampleton, OH
Ownership type: S corporation
Years in business: 18
Principal: Elio Trialby
Phone: (919) 555-0132
Email: info@fixturesonscarspares.example
Description of business: Vehicle accessories.
Average ticket: $352.11
Projected annual card volume: $1,147,000
Sales channels: card present 30%, card not present 70%
MCC suggested by sales agent (not verified): 5532

=== Document 2 of 3: Catalogue excerpt, 2026-01-09, Merchant upload (PDF) ===
Fixtureson's Car Spares is locally owned and has operated from Sampleton since 2008. Our team looks forward to serving you.

Selected lines (current catalogue):
- Car parts
- Vehicle accessories, typical order $323.49

Terms:
Prices include sales tax where it applies.
We keep card details on file only with written consent.
Quotes are valid for 30 days.

Order online at any time; our phone line is open Mon-Fri 9:00-17:00.
Appointments recommended; walk-ins welcome when we can fit you in.

=== Document 3 of 3: Sample transaction descriptors, 2026-01-25, Acquirer test log ===
Test and sample authorizations:
Date       | Descriptor                          | Amount   | Entry   
-----------+-------------------------------------+----------+---------
2025-12-31 | MKTPL*FIXTURESON'S CAR SAMPLETON OH | 1,062.80 | MAG     
2026-01-03 | MKTPL*FIXTURESON'S CAR SAMPLETON OH | 78.98    | CNP-ECOM
2026-01-04 | MKTPL*FIXTURESON'S CAR SAMPLETON OH | 9.35     | MOTO    
2026-01-11 | MKTPL*FIXTURESON'S CAR SAMPLETON OH | 11.96    | CHIP    
2026-01-12 | MKTPL*FIXTURESON'S CAR SAMPLETON OH | 412.62   | CNP-ECOM
2026-01-14 | MKTPL*FIXTURESON'S CAR SAMPLETON OH | 58.08    | CNP-ECOM
```

Gold: `{"code": ["5533"]}`

## a-code-r3train-0609 (dispute, layout contacts_first/posted_only, noise mixed_date_formats)

```text
=== Document 1 of 3: Branch visit note, 08/31/2026, Branch ===
BRANCH VISIT NOTE, 08/31/2026, banker Sam O.
Customer Cyrus Draftwell visited the branch and asked to dispute card transactions.
Customer says: I paid Lumen Coach Lines for 1,720.04 USD, Silverline Moving Co for USD 1237.88, Summit Photography Studio on August 8, 2026 and Greenleaf Lawn Care for $1,325.18 on 10 Aug 2026 for bookings that never happened.
Customer says: The coach was cancelled and no replacement was offered.
Customer says: The movers never turned up on the booked day.
Customer says: The photographer did not come to the session.
Customer says: Nobody came to do the work on the booked day.
Customer says: The booking reference was BK-278476.
Customer says: I contacted Summit Photography Studio about this and they never replied.
Case reference CS-2026963-168 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 3: Statement extract, 08/19/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Cyrus Draftwell
Card number: XXXX-XXXX-XXXX-7029
Statement date: 08/19/2026
Statement period: 07/19/2026 to 08/19/2026
All amounts in USD.

Posted     | Description                                      | Amount (USD)
-----------+--------------------------------------------------+-------------
07/21/2026 | ROADMARK FUEL SYNTHFIELD IL                      | 86.27       
07/22/2026 | ROADMARK FUEL SYNTHFIELD IL                      | 78.68       
07/23/2026 | HEARTH AND HARVEST FOODS #1057 IL                | 196.38      
07/24/2026 | LUMEN COACH LINES SYNTHFIELD IL                  | 1,720.04    
07/25/2026 | HARBORVIEW BISTRO SYNTHFIELD IL                  | 156.81      
07/25/2026 | JUNIPER NOODLE BAR SYNTHFIELD IL                 | 116.83      
07/27/2026 | SILVERLINE MOVING CO 555-0124 IL                 | 1,237.88    
07/27/2026 | HEARTH AND HARVEST FOODS #1057 IL                | 20.13       
07/28/2026 | QUILLMARK OFFICE SUPPLY SYNTHFIELD IL            | 111.54      
07/29/2026 | TIDEWATER APPAREL #8381 IL                       | 35.35       
07/30/2026 | LANTERN STREET D SYNTHFIELD IL                   | 170.07      
08/03/2026 | HEARTH AND HARVEST FOODS #1057 IL                | 40.42       
08/03/2026 | HEARTH AND HARVEST FOODS #1057 IL                | 100.47      
08/04/2026 | PRAIRIE GAS AND GO SYNTHFIELD IL                 | 51.81       
08/07/2026 | SQ *CEDAR AND PINE OU SYNTHFIELD IL              | 303.09      
08/08/2026 | PRAIRIE GAS AND GO SYNTHFIELD IL                 | 22.06       
08/10/2026 | PRAIRIE GAS AND GO SYNTHFIELD IL                 | 97.24       
08/11/2026 | SUMMIT PHOTOGRAPHY STUDIO SYNTHFIELD IL          | 557.82      
08/12/2026 | SQ *GREENLEAF LAWN CARE SYNTHFIELD IL            | 1,325.18    
08/16/2026 | CORNER BASKET GROC #1435 IL                      | 143.86      
08/16/2026 | PAYPAL *READWISE DIGITAL MAGAZINES SYNTHFIELD IL | 8.27        
08/16/2026 | ROADMARK FUEL SYNTHFIELD IL                      | 59.54

=== Document 3 of 3: Merchant reply, 31 Aug 2026, Greenleaf Lawn Care ===
From: care@greenleaf.example
To: cdraftwell@example.org
Date: 31 Aug 2026
Subject: Your request

Dear Cyrus Draftwell,

Thank you for contacting Greenleaf Lawn Care customer care about your payment of $1,325.18 on 08/10/2026.
We have reviewed your request and must decline it under our terms.
Our records show the booking was confirmed and the service was available as booked.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-640677

Kind regards,
Greenleaf Lawn Care Customer Care
```

Gold: `{"code": ["DSP-GS-02"], "transaction_codes": ["DSP-GS-02", "DSP-GS-02", "DSP-GS-02", "DSP-GS-02"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-1461 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 3: Secure app message, 27 Jun 2026, Cardholder ===
Secure message from Bram Fictor via mobile app, 2026-06-27
Topic: Dispute a transaction

Northfield Electronics confirmed a refund of $307.60 for my purchase, but it has not appeared on my account. Cedar & Pine Outfitters confirmed a refund of $436.07 for my purchase, but it has not appeared on my account. They gave me a refund reference and said it would take five days. It has now been more than three weeks. I already phoned you about this on 2026-06-23 but nothing has happened. I am travelling for work next week but can be reached by email.

=== Document 2 of 3: Letter, 2026-07-11, Cardholder ===
Bram Fictor
632 Fixture Way
Stubbsville GA 00067

11 Jul 2026

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

Brightloom Home Goods confirmed a refund of 381.64 USD for my purchase, but it has not appeared on my account. It has now been more than three weeks. They gave me a refund reference and said it would take five days. I have found more charges I need to dispute.

I have been a customer for years and this is the first time I have had to do this. This has caused me a lot of stress and I would like it resolved. I am travelling for work next week but can be reached by email. I tried to sort this out myself first but I am getting nowhere.

Yours faithfully,
Bram Fictor

=== Document 3 of 3: Statement extract, 05/04/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Bram Fictor
Card number: XXXX-XXXX-XXXX-4936
Statement date: 05/04/2026
Statement period: 04/04/2026 to 05/04/2026
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
04/05/2026 | 04/05/2026 | SQ *LANTERN STREET DIN       | 112.36      
           |            | STUBBSVILLE GA               |             
04/05/2026 | 04/07/2026 | SQ *LANTERN STREET DIN       | 194.92      
           |            | STUBBSVILLE GA               |             
04/06/2026 | 04/07/2026 | PAYPAL *CLOUDNEST STORAGE    | 11.72       
           |            | PLAN STUBBSVILLE GA          |             
04/06/2026 | 04/07/2026 | PAYPAL *NORTHFIELD           | 307.60      
           |            | ELECTRONICS STUBBSVILLE GA   |             
04/05/2026 | 04/08/2026 | PAYPAL *CEDAR AND PINE       | 436.07      
           |            | OUTFITTERS cedar.example GA  |             
04/08/2026 | 04/08/2026 | FOREIGN TRANSACTION FEE      | 1.63        
04/07/2026 | 04/09/2026 | PRAIRIE GAS AND GO           | 27.10       
           |            | STUBBSVILLE GA               |             
04/08/2026 | 04/10/2026 | HEARTH AND HARVEST FOODS     | 57.14       
           |            | STUBBSVILLE GA               |             
04/08/2026 | 04/10/2026 | ORCHARD TABLE CAFE #8430 GA  | 65.66       
04/10/2026 | 04/10/2026 | PRAIRIE GAS AND GO           | 46.32       
           |            | STUBBSVILLE GA               |             
04/10/2026 | 04/11/2026 | FIELDSTONE MARK #5439 GA     | 160.83      
04/11/2026 | 04/11/2026 | HEARTH AND HARVEST FOODS     | 48.90       
           |            | STUBBSVILLE GA               |             
04/12/2026 | 04/13/2026 | PRAIRIE GAS AND GO           | 74.25       
           |            | STUBBSVILLE GA               |             
04/13/2026 | 04/13/2026 | PAYPAL *READWISE DIGITAL     | 76.01       
           |            | readwise.example GA          |             
04/13/2026 | 04/13/2026 | PRAIRIE GAS AND GO           | 72.89       
           |            | STUBBSVILLE GA               |             
04/14/2026 | 04/14/2026 | ROADMARK FUEL STUBBSVILLE GA | 57.89       
04/14/2026 | 04/16/2026 | ORCHARD TABLE CAFE #8430 GA  | 176.51      
04/14/2026 | 04/16/2026 | PRAIRIE GAS AND GO           | 28.28       
           |            | STUBBSVILLE GA               |             
04/15/2026 | 04/16/2026 | CORNER BASKET GROCERY        | 162.01      
           |            | STUBBSVILLE GA               |             
04/15/2026 | 04/16/2026 | PRAIRIE GAS AND GO           | 60.88       
           |            | STUBBSVILLE GA               |             
04/16/2026 | 04/16/2026 | CORNER BASKET GROCERY        | 152.75      
           |            | STUBBSVILLE GA               |             
04/15/2026 | 04/17/2026 | JUNIPER NOODLE BAR           | 153.27      
           |            | STUBBSVILLE GA               |             
04/15/2026 | 04/17/2026 | ROADMARK FUEL STUBBSVILLE GA | 34.62       
04/16/2026 | 04/17/2026 | PAYPAL *CEDARLINE STREAMING  | 15.26       
           |            | cedarline.example GA         |             
04/18/2026 | 04/18/2026 | MARLOW SHOE CO #9305 GA      | 275.75      
04/18/2026 | 04/19/2026 | ORCHARD TABLE CAFE #8430 GA  | 116.42      
04/18/2026 | 04/19/2026 | PAYPAL *READWISE DIGITAL     | 40.84       
           |            | readwise.example GA          |             
04/18/2026 | 04/20/2026 | PRAIRIE GAS AND GO           | 107.25      
           |            | STUBBSVILLE GA               |             
04/19/2026 | 04/20/2026 | SQ *SALTGRASS KITCHEN        | 177.67      
           |            | STUBBSVILLE GA               |             
04/20/2026 | 04/21/2026 | PAYPAL *PINECREST FITNESS    | 69.83       
           |            | CLUB 555-0116 GA             |             
04/21/2026 | 04/21/2026 | ROADMARK FUEL STUBBSVILLE GA | 92.53       
04/22/2026 | 04/22/2026 | PRAIRIE GAS AND GO           | 58.68       
           |            | STUBBSVILLE GA               |             
04/24/2026 | 04/24/2026 | PRAIRIE GAS AND GO           | 104.34      
           |            | STUBBSVILLE GA               |             
04/23/2026 | 04/25/2026 | SQ *SALTGRASS KITCHEN        | 35.99       
           |            | STUBBSVILLE GA               |             
04/24/2026 | 04/27/2026 | PAYPAL *BRIGHTLOOM HOME      | 381.64      
           |            | GOODS STUBBSVILLE GA         |             
04/25/2026 | 04/27/2026 | SQ *QUILLMARK OFFIC #1746 GA | 187.99      
04/27/2026 | 04/27/2026 | HEARTH AND HARVEST FOODS     | 206.50      
           |            | STUBBSVILLE GA               |             
04/26/2026 | 04/28/2026 | ORCHARD TABLE CAFE #8430 GA  | 227.82      
04/28/2026 | 04/28/2026 | ROADMARK FUEL STUBBSVILLE GA | 37.31       
04/29/2026 | 04/30/2026 | FIELDSTONE MARK #5439 GA     | 97.90       
04/30/2026 | 04/30/2026 | PAYPAL *READWISE DIGITAL     | 58.82       
           |            | readwise.example GA          |             
04/30/2026 | 04/30/2026 | PRAIRIE GAS AND GO           | 52.25       
           |            | STUBBSVILLE GA               |             
04/29/2026 | 05/01/2026 | HEARTH AND HARVEST FOODS     | 92.64       
           |            | STUBBSVILLE GA               |             
04/29/2026 | 05/01/2026 | PAYPAL *CEDARLINE STREAMING  | 52.13       
           |            | cedarline.example GA         |             
04/30/2026 | 05/01/2026 | FIELDSTONE MARK #5439 GA     | 14.51       
04/30/2026 | 05/01/2026 | ROADMARK FUEL STUBBSVILLE GA | 67.96       
04/30/2026 | 05/01/2026 | SQ *FERNHILL GARDEN CE       | 268.47      
           |            | STUBBSVILLE GA               |             
04/30/2026 | 05/01/2026 | SQ *TIDEWATER APPAREL        | 417.52      
           |            | STUBBSVILLE GA               |             
04/30/2026 | 05/02/2026 | PAYPAL *PINECREST FITNESS    | 51.74       
           |            | CLUB 555-0116 GA             |             
04/30/2026 | 05/02/2026 | SQ *FERNHILL GARDEN CE       | 354.27      
           |            | STUBBSVILLE GA               |
```

Gold: `{"code": ["DSP-RC-01"], "transaction_codes": ["DSP-RC-01", "DSP-RC-01", "DSP-RC-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-RC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-07-03", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-07-08", "resolve_by": "2026-08-07"}, {"code": "DSP-RC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-07-03", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-07-08", "resolve_by": "2026-08-07"}, {"code": "DSP-RC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-07-03", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-07-08", "resolve_by": "2026-08-07"}]}`
