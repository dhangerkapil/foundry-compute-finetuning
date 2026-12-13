# Lab 3B paired examples: `base` against `tuned`

Examples are chosen by rule from the paired runs, realistic cases first. They illustrate the measured results; they are not a separate metric.

- Before: run `base` (measured), extract `fsi-lab01-base-mc6b`, code `fsi-lab01-base-mc6b`. untuned gpt-oss-20b v10, Managed Compute, T6 window. Hosting = this lab's busy GPU time on the shared A100 (union of call start to call end) x USD 3.95 per GPU-hour, a marginal share; the full deployment lifetime is in evidence/SPEND.md (T6).
- After: run `tuned` (measured), extract `fsi-lab01-a-extract-6a01`, code `fsi-lab02-a-code-6a01`. tuned gpt-oss-20b (training base v11): extract ftjob-4d63dc794f604600bcf5871f126ac20a, code ftjob-19daead453bb447cb7eb132a94034f49; Global Standard; served version UNREPORTED

## Wins: wrong ticket before, correct after

### `a-extract-realistic-0012` (realistic)

```text
[fax copy - poor quality]
MT548 SETTLEMENT STATUS ADVICE (synthetic)
:16R:GENL
:20C::SEME//SR66012290
:23G:INST
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//QUANTITY DlSAGREES WITH CPTY
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ1Q2W3E4R50
:36B::SETT//UNIT/8800,
:19A::SETT//EUR41888,00
:98A::TRAD//20261019
:98A::SETT//2026102l
:95P::DEAG//MKTMZZ4H
:95P::PSET//DPSTZZ9X
:16S:SETTRAN
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | SBR-TDM-01 | SBR-TDM-01 | SBR-TDM-01 |
| Fields wrong | settlement_date=UNKNOWN | none | settlement_date=2026-10-21 |
| Queue | intake-exception | desk:Trade support | desk:Trade support |
| Flags | none | none | none |
| Handled as | review: unknown critical fields: settlement_date | review: under 30 straight-through cases, so every case is reviewed | |
| Ticket correct | no | yes | |

### `a-extract-test-0058` (test)

```text
<Document xmlns="urn:example:synthetic:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>CLI-937963</AcctOwnrTxId><AcctSvcrTxId>CST22462784</AcctSvcrTxId></TxId>
  <SttlmSts><Sts>PEND</Sts><Rsn><AddtlRsnInf>SSI expired, needs updating</AddtlRsnInf></Rsn></SttlmSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ7ZI5ICZBI5</ISIN></FinInstrmId>
   <SttlmQty><Qty><Unit>96250</Unit></Qty></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">8591275.00</Amt></SttlmAmt>
   <TradDt>2026-02-09</TradDt>
   <SttlmDt>2026-02-10</SttlmDt>
   <SttlmPties>
    <Dpstry><Any [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | SBR-SSI-02 | SBR-SSI-02 | SBR-SSI-02 |
| Fields wrong | sender_reference=CLI-937963; related_reference=CST22462784 | none | sender_reference=CST22462784; related_reference=CLI-937963 |
| Queue | desk:Static data | desk:Static data | desk:Static data |
| Flags | none | none | none |
| Handled as | review: gate missed 95% precision on this split, so every case is reviewed | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | no | yes | |

### `a-extract-test-0066` (test)

```text
<Document xmlns="urn:example:synthetic:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>CLI-852951</AcctOwnrTxId><AcctSvcrTxId>SR64762609</AcctSvcrTxId></TxId>
  <SttlmSts><Sts>PEND</Sts><Rsn><AddtlRsnInf>Place of settlement mismatch</AddtlRsnInf></Rsn></SttlmSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ0Y9DFV1O34</ISIN></FinInstrmId>
   <SttlmQty><Qty><FaceAmt>240000</FaceAmt></Qty></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">236544.00</Amt></SttlmAmt>
   <TradDt>2026-05-05</TradDt>
   <SttlmDt>2026-05-07</SttlmDt>
   <SttlmPties>
    <Dpstr [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | SBR-SSI-03 | SBR-SSI-03 | SBR-SSI-03 |
| Fields wrong | sender_reference=UNKNOWN; related_reference=UNKNOWN | none | sender_reference=SR64762609; related_reference=CLI-852951 |
| Queue | intake-exception | desk:Settlements | desk:Settlements |
| Flags | none | none | none |
| Handled as | review: unknown critical fields: sender_reference | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | no | yes | |

### `a-extract-test-0082` (test)

```text
<Document xmlns="urn:example:synthetic:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>ORD-699429</AcctOwnrTxId><AcctSvcrTxId>SR95880288</AcctSvcrTxId></TxId>
  <MtchgSts><Sts>NMAT</Sts><Rsn><AddtlRsnInf>Wrong security code on the instruction</AddtlRsnInf></Rsn></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZOY8XFXQZY3</ISIN></FinInstrmId>
   <SttlmQty><Qty><Unit>25250</Unit></Qty></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">3359512.50</Amt></SttlmAmt>
   <TradDt>2026-06-12</TradDt>
   <SttlmDt>2026-06-16</SttlmDt>
   <SttlmPties>
    <D [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | SBR-TDM-07 | SBR-TDM-07 | SBR-TDM-07 |
| Fields wrong | message_type; sender_reference; related_reference; isin; quantity; settlement_date; trade_date; counterparty_bic; place_of_settlement; status; reason_text; settlement_amount; currency | none | message_type=sese.024; sender_reference=SR95880288; related_reference=ORD-699429; isin=ZZOY8XFXQZY3; quantity=25250; settlement_date=2026-06-16; trade_date=2026-06-12; counterparty_bic=NIGLZZF4001; place_of_settlement=BYARZZA2XXX; status=unmatched; reason_text=Wrong security code on the instruction; settlement_amount=3359512.50; currency=EUR |
| Queue | intake-exception | desk:Trade support | desk:Trade support |
| Flags | COMPARISON_INCOMPLETE, MANUAL_INTAKE | none | none |
| Handled as | review: extraction failed schema validation; flags COMPARISON_INCOMPLETE, MANUAL_INTAKE | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | no | yes | |

### `a-extract-test-0089` (test)

```text
Message: MT548 (synthetic training sample)   
{1:F01BBCBZZS9XXXX0000000000}{2:O548UNMDZZQ9XXXXN}{4:
:16R:GENL  
:20C::SEME//OPS75875005
:23G:INST

:16R:LINK   

:20C::RELA//INS-550352   
:16S:LINK 
:16R:STAT   
:25D::SETT//PENF
:16R:REAS 
:24B::PENF//NARR 
:70D::REAS//They changed settlement agent last month  
:16S:REAS  
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZAHGE5IMNE1
:36B::SETT//UNIT/67500,
:19A::SETT//USD10747350,00

:22F::SETR//TRAD   
:22H::REDE//DELI  

:22H::PAYM//APMT
:98A::SETT//20260223 
:98A::TRAD//20260220
:16R:SETPRTY 
:95P::REAG//HYWOZZS4001  
:16S:SETPRTY   
:16R:SETPRTY [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | UNKNOWN | SBR-SSI-02 | SBR-SSI-02 |
| Fields wrong | none | none | none |
| Queue | intake-exception | desk:Static data | desk:Static data |
| Flags | none | none | none |
| Handled as | review: coder returned UNKNOWN; COUNTERPARTY_MISMATCH found but break reason UNKNOWN does not explain it | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | no | yes | |


## Regressed or unchanged: correct before and wrong after, then wrong in both

### `a-extract-realistic-0009` (realistic)

```text
From: settlement.ops@custodian.example.com
To: middle.office@example.org
Date: 18 May 2026
Subject: FAILED - ZZ9TT1WE7HC6 - our ref SR20931177

Hi all,

Trade below failed to settle on value date, please review asap.

Our ref: SR20931177 / Your ref: CLI-500873
ISIN ZZ9TT1WE7HC6   Qty 75,000 units
TD 12 May 2026   SD 14 May 2026
Cash: GBP 1,104,750.00
Cpty (REAG): HOLDZZ3PXXX
PSET: SETLZZ1Q

Status: failed to settle
Reason: Counterparty SSI points to a different place of settlement

> -----Original advice----- 14 May 2026, ref SR20931101 (superseded)
> Qty 70,000 units, status pending, cpty OLD [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | SBR-SSI-03 | SBR-SSI-03 | SBR-SSI-03 |
| Fields wrong | none | message_type=email; sender_reference=SR20931177; related_reference=CLI-500873; isin=ZZ9TT1WE7HC6; quantity=75000; settlement_date=2026-05-14; trade_date=2026-05-12; counterparty_bic=HOLDZZ3PXXX; place_of_settlement=None; status=failed; reason_text=Counterparty SSI points to a different place of settlement; settlement_amount=1104750.00; currency=GBP | message_type=email; sender_reference=SR20931177; related_reference=CLI-500873; isin=ZZ9TT1WE7HC6; quantity=75000; settlement_date=2026-05-14; trade_date=2026-05-12; counterparty_bic=HOLDZZ3PXXX; place_of_settlement=SETLZZ1Q; status=failed; reason_text=Counterparty SSI points to a different place of settlement; settlement_amount=1104750.00; currency=GBP |
| Queue | desk:Settlements | intake-exception | desk:Settlements |
| Flags | none | COMPARISON_INCOMPLETE, MANUAL_INTAKE | none |
| Handled as | review: under 30 straight-through cases, so every case is reviewed | review: extraction failed schema validation; flags COMPARISON_INCOMPLETE, MANUAL_INTAKE | |
| Ticket correct | yes | no | |

### `a-extract-test-0014` (test)

```text
Message: MT548 (synthetic training sample)
{1:F01QPZHZZN5XXXX0000000000}{2:O548VVVXZZO8XXXXN}{4:
:16R:GENL
:20C::SEME//CST59828416
:23G:INST   
:16R:LINK
:20C::RELA//ORD-475187  
:16S:LINK
:16R:STAT
:25D::SETT//PENF
:16R:REAS  
:24B::PENF//NARR
:70D::REAS//Sanctions screening hold 
:16S:REAS

:16S:STAT
:16S:GENL  
:16R:SETTRAN 
:35B:ISIN ZZ2XSH7XC6Z3
:36B::SETT//FAMT/255000,  
:19A::SETT//USD231922,50
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT  
:98A::SETT//20260727
:98A::TRAD//20260724
:16R:SETPRTY
:95P::REAG//LXLIZZP1001

:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//NKILZZR8001

:16S:SETPRT [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | SBR-CAH-03 | SBR-CAH-03 | SBR-CAH-03 |
| Fields wrong | none | message_type=MT548; sender_reference=CST59828416; related_reference=ORD-475187; isin=ZZ2XSH7XC6Z3; quantity=255000; settlement_date=2026-07-27; trade_date=2026-07-24; counterparty_bic=O548VVVXZZO8XXXXN; place_of_settlement=NKILZZR8001; status=failed; reason_text=Sanctions screening hold; settlement_amount=231922.50; currency=USD | message_type=MT548; sender_reference=CST59828416; related_reference=ORD-475187; isin=ZZ2XSH7XC6Z3; quantity=255000; settlement_date=2026-07-27; trade_date=2026-07-24; counterparty_bic=LXLIZZP1001; place_of_settlement=NKILZZR8001; status=failed; reason_text=Sanctions screening hold; settlement_amount=231922.50; currency=USD |
| Queue | desk:Settlements | intake-exception | desk:Settlements |
| Flags | LEGAL_OR_REGULATORY_HOLD | COMPARISON_INCOMPLETE, LEGAL_OR_REGULATORY_HOLD, MANUAL_INTAKE | LEGAL_OR_REGULATORY_HOLD |
| Handled as | review: flags LEGAL_OR_REGULATORY_HOLD | review: extraction failed schema validation; flags COMPARISON_INCOMPLETE, LEGAL_OR_REGULATORY_HOLD, MANUAL_INTAKE | |
| Ticket correct | yes | no | |

## Sources

- Workshop plan, section 7: the evidence pack and examples.md (internal build note omitted)
- [Before scorecard](base/scorecard.md) and [after scorecard](tuned/scorecard.md)
