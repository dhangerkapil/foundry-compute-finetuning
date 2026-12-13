# a-extract: observed examples

Available record-level wins: 114; regressions: 27; unchanged: 179. No examples are invented.

## Win: a-extract-test-0000 (test)

Input:
```text
<Document xmlns="urn:example:synthetic:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>ORD-724118</AcctOwnrTxId><AcctSvcrTxId>CST37140765</AcctSvcrTxId></TxId>
  <SttlmSts><Sts>PENF</Sts><Rsn><AddtlRsnInf>Trade instructed twice</AddtlRsnInf></Rsn></SttlmSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>

   <FinInstrmId><ISIN>ZZIEFTANG8R1</ISIN></FinInstrmId>

<SttlmQty><Qty><Unit>34750</Unit></Qty></SttlmQty>
<SttlmAmt><Amt Ccy="USD">3287350.00</Amt></SttlmAmt>
<TradDt>2026-06-29</TradDt>
   <SttlmDt>2026-06-30</SttlmDt>
<SttlmPties>
    <Dpstry><AnyBIC>WJTBZZX2XXX</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>URULZZB2001</AnyBIC></CtrPty>
</SttlmPties>
</TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;message_type&quot;:&quot;sese.024&quot;,&quot;sender_reference&quot;:&quot;ORD-724118&quot;,&quot;related_reference&quot;:&quot;UNKNOWN&quot;,&quot;isin&quot;:&quot;ZZIEFTANG8R1&quot;,&quot;quantity&quot;:&quot;34750&quot;,&quot;settlement_date&quot;:&quot;2026-06-30&quot;,&quot;trade_date&quot;:&quot;2026-06-29&quot;,&quot;counterparty_bic&quot;:&quot;URULZZB2001&quot;,&quot;place_of_settlement&quot;:&quot;WJTBZZX2XXX&quot;,&quot;status&quot;:&quot;failed&quot;,&quot;reason_text&quot;:&quot;Trade instructed twice&quot;,&quot;settlement_amount&quot;:&quot;3287350.00&quot;,&quot;currency&quot;:&quot;USD&quot;} | {&quot;message_type&quot;: &quot;sese.024&quot;, &quot;sender_reference&quot;: &quot;CST37140765&quot;, &quot;related_reference&quot;: &quot;ORD-724118&quot;, &quot;isin&quot;: &quot;ZZIEFTANG8R1&quot;, &quot;quantity&quot;: &quot;34750&quot;, &quot;settlement_date&quot;: &quot;2026-06-30&quot;, &quot;trade_date&quot;: &quot;2026-06-29&quot;, &quot;counterparty_bic&quot;: &quot;URULZZB2001&quot;, &quot;place_of_settlement&quot;: &quot;WJTBZZX2XXX&quot;, &quot;status&quot;: &quot;failed&quot;, &quot;reason_text&quot;: &quot;Trade instructed twice&quot;, &quot;settlement_amount&quot;: &quot;3287350.00&quot;, &quot;currency&quot;: &quot;USD&quot;} | {&quot;message_type&quot;: &quot;sese.024&quot;, &quot;sender_reference&quot;: &quot;CST37140765&quot;, &quot;related_reference&quot;: &quot;ORD-724118&quot;, &quot;isin&quot;: &quot;ZZIEFTANG8R1&quot;, &quot;quantity&quot;: &quot;34750&quot;, &quot;settlement_date&quot;: &quot;2026-06-30&quot;, &quot;trade_date&quot;: &quot;2026-06-29&quot;, &quot;counterparty_bic&quot;: &quot;URULZZB2001&quot;, &quot;place_of_settlement&quot;: &quot;WJTBZZX2XXX&quot;, &quot;status&quot;: &quot;failed&quot;, &quot;reason_text&quot;: &quot;Trade instructed twice&quot;, &quot;settlement_amount&quot;: &quot;3287350.00&quot;, &quot;currency&quot;: &quot;USD&quot;} |

## Win: a-extract-test-0001 (test)

Input:
```text
Raw descriptor: XPY*SP* MOCKFORD PARKING GARAGE SAMPLETON OH
Amount: 516.51
Date: 2026-05-15
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;merchant_name&quot;:&quot;Mockford Parking Garage&quot;,&quot;aggregator&quot;:&quot;SP&quot;,&quot;city&quot;:&quot;Sampleton&quot;,&quot;state&quot;:&quot;OH&quot;,&quot;country&quot;:&quot;US&quot;,&quot;phone&quot;:&quot;UNKNOWN&quot;,&quot;url&quot;:&quot;UNKNOWN&quot;,&quot;store_number&quot;:&quot;UNKNOWN&quot;,&quot;channel&quot;:&quot;in_store&quot;,&quot;descriptor_type&quot;:&quot;aggregated&quot;} | {&quot;merchant_name&quot;: &quot;Mockford Parking Garage&quot;, &quot;aggregator&quot;: &quot;XPY&quot;, &quot;city&quot;: &quot;Sampleton&quot;, &quot;state&quot;: &quot;OH&quot;, &quot;country&quot;: &quot;US&quot;, &quot;phone&quot;: &quot;UNKNOWN&quot;, &quot;url&quot;: &quot;UNKNOWN&quot;, &quot;store_number&quot;: &quot;UNKNOWN&quot;, &quot;channel&quot;: &quot;in_store&quot;, &quot;descriptor_type&quot;: &quot;aggregated&quot;} | {&quot;merchant_name&quot;: &quot;Mockford Parking Garage&quot;, &quot;aggregator&quot;: &quot;XPY&quot;, &quot;city&quot;: &quot;Sampleton&quot;, &quot;state&quot;: &quot;OH&quot;, &quot;country&quot;: &quot;US&quot;, &quot;phone&quot;: &quot;UNKNOWN&quot;, &quot;url&quot;: &quot;UNKNOWN&quot;, &quot;store_number&quot;: &quot;UNKNOWN&quot;, &quot;channel&quot;: &quot;in_store&quot;, &quot;descriptor_type&quot;: &quot;aggregated&quot;} |

## Win: a-extract-test-0003 (test)

Input:
```text
Raw descriptor: STUBBINGTON COMMERCIAL EQUIPMENT 919-555-0196 ONLINE TESTVILLE TX
Amount: 1,088.37
Date: 2026-03-02
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;merchant_name&quot;:&quot;Stubbington Commercial Equipment&quot;,&quot;aggregator&quot;:&quot;UNKNOWN&quot;,&quot;city&quot;:&quot;Testville&quot;,&quot;state&quot;:&quot;TX&quot;,&quot;country&quot;:&quot;US&quot;,&quot;phone&quot;:&quot;919-555-0196&quot;,&quot;url&quot;:&quot;UNKNOWN&quot;,&quot;store_number&quot;:&quot;UNKNOWN&quot;,&quot;channel&quot;:&quot;online&quot;,&quot;descriptor_type&quot;:&quot;direct&quot;} | {&quot;merchant_name&quot;: &quot;Stubbington Commercial Equipment&quot;, &quot;aggregator&quot;: &quot;none&quot;, &quot;city&quot;: &quot;Testville&quot;, &quot;state&quot;: &quot;TX&quot;, &quot;country&quot;: &quot;US&quot;, &quot;phone&quot;: &quot;919-555-0196&quot;, &quot;url&quot;: &quot;UNKNOWN&quot;, &quot;store_number&quot;: &quot;UNKNOWN&quot;, &quot;channel&quot;: &quot;online&quot;, &quot;descriptor_type&quot;: &quot;direct&quot;} | {&quot;merchant_name&quot;: &quot;Stubbington Commercial Equipment&quot;, &quot;aggregator&quot;: &quot;none&quot;, &quot;city&quot;: &quot;Testville&quot;, &quot;state&quot;: &quot;TX&quot;, &quot;country&quot;: &quot;US&quot;, &quot;phone&quot;: &quot;919-555-0196&quot;, &quot;url&quot;: &quot;UNKNOWN&quot;, &quot;store_number&quot;: &quot;UNKNOWN&quot;, &quot;channel&quot;: &quot;online&quot;, &quot;descriptor_type&quot;: &quot;direct&quot;} |

## Win: a-extract-test-0005 (test)

Input:
```text
=== Cardholder narrative ===
CALL NOTE | agent: Jory (desk 22) | caller: Otto Placeholt | 03/18/2026
- Caller is asking about their debit caard ending in 2230.
- Caller said: "I paid Dummer Bistro for this purchase by bank transfer, yet my card was also charged $195.06 on 03/03/2026. I only gave my card details to hold the booking. I have the bank transfer confirmation. Please reefund the chargee."

=== Transaction record ===
TXN DT: 03/03/2026
PST DT: 03/04/2026
CARD: XXXX-XXXX-XXXX-2230
CARD TYPE: Debit
MRCH: DUMMER BISTRO
AMT: 195.06
CCY: USD
AUTH: 790336

=== Merchant response ===
From: support@dummerbistro.example.com
To: otto.placeholt@example.com
Date: 03/14/2026
Subject: Re: your visit with Dummer Bistro

We have reviewed your request and are unable to offer a refund. Our records show no bank transfer received for this purchase, so the card payment stands.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;cardholder_name&quot;:&quot;Otto Placeholt&quot;,&quot;card_last4&quot;:&quot;2230&quot;,&quot;transaction_date&quot;:&quot;2026-03-03&quot;,&quot;posting_date&quot;:&quot;2026-03-04&quot;,&quot;amount&quot;:&quot;195.06&quot;,&quot;currency&quot;:&quot;USD&quot;,&quot;merchant_name&quot;:&quot;Dummer Bistro&quot;,&quot;notice_date&quot;:&quot;2026-03-18&quot;,&quot;card_rail&quot;:&quot;debit&quot;,&quot;claimed_issue&quot;:&quot;not_recognized&quot;,&quot;merchant_response&quot;:&quot;declined&quot;,&quot;refund_amount&quot;:&quot;0.00&quot;} | {&quot;cardholder_name&quot;: &quot;Otto Placeholt&quot;, &quot;card_last4&quot;: &quot;2230&quot;, &quot;transaction_date&quot;: &quot;2026-03-03&quot;, &quot;posting_date&quot;: &quot;2026-03-04&quot;, &quot;amount&quot;: &quot;195.06&quot;, &quot;currency&quot;: &quot;USD&quot;, &quot;merchant_name&quot;: &quot;Dummer Bistro&quot;, &quot;notice_date&quot;: &quot;2026-03-18&quot;, &quot;card_rail&quot;: &quot;debit&quot;, &quot;claimed_issue&quot;: &quot;paid_by_other_means&quot;, &quot;merchant_response&quot;: &quot;declined&quot;, &quot;refund_amount&quot;: &quot;UNKNOWN&quot;} | {&quot;cardholder_name&quot;: &quot;Otto Placeholt&quot;, &quot;card_last4&quot;: &quot;2230&quot;, &quot;transaction_date&quot;: &quot;2026-03-03&quot;, &quot;posting_date&quot;: &quot;2026-03-04&quot;, &quot;amount&quot;: &quot;195.06&quot;, &quot;currency&quot;: &quot;USD&quot;, &quot;merchant_name&quot;: &quot;Dummer Bistro&quot;, &quot;notice_date&quot;: &quot;2026-03-18&quot;, &quot;card_rail&quot;: &quot;debit&quot;, &quot;claimed_issue&quot;: &quot;paid_by_other_means&quot;, &quot;merchant_response&quot;: &quot;declined&quot;, &quot;refund_amount&quot;: &quot;UNKNOWN&quot;} |

## Win: a-extract-test-0007 (test)

Input:
```text
=== Cardholder narrative ===
Rhea Fictor
8979 Stub Close
Stubbsville, GA 00020

June 27, 2026

Sample Federal Credit Union
Card Disputes
PO Box 0001

Dear Sir or Madam,

I am writing about my credit card ending in 5194.

I cancelled my membership with Notreal Streaming on May 16, 2026, but they still took 20.17 USD on May 30, 2026.

I have the cancellation confirmation email.

I have not used the service since I cancelled.

Please refund the charge.

Sincerely,
Rhea Fictor

=== Transaction record ===
Transaction date: 05/30/2026
Card: XXXX-XXXX-XXXX-5194
Card type: Credit
Merchant: NOTREAL STREAMING
Amount: 20.17
Currency: USD
Auth code: 408416
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;cardholder_name&quot;:&quot;Rhea Fictor&quot;,&quot;card_last4&quot;:&quot;5194&quot;,&quot;transaction_date&quot;:&quot;2026-05-30&quot;,&quot;posting_date&quot;:&quot;UNKNOWN&quot;,&quot;amount&quot;:&quot;20.17&quot;,&quot;currency&quot;:&quot;USD&quot;,&quot;merchant_name&quot;:&quot;Notreal Streaming&quot;,&quot;notice_date&quot;:&quot;2026-06-27&quot;,&quot;card_rail&quot;:&quot;credit&quot;,&quot;claimed_issue&quot;:&quot;not_as_described&quot;,&quot;merchant_response&quot;:&quot;UNKNOWN&quot;,&quot;refund_amount&quot;:&quot;UNKNOWN&quot;} | {&quot;cardholder_name&quot;: &quot;Rhea Fictor&quot;, &quot;card_last4&quot;: &quot;5194&quot;, &quot;transaction_date&quot;: &quot;2026-05-30&quot;, &quot;posting_date&quot;: &quot;UNKNOWN&quot;, &quot;amount&quot;: &quot;20.17&quot;, &quot;currency&quot;: &quot;USD&quot;, &quot;merchant_name&quot;: &quot;Notreal Streaming&quot;, &quot;notice_date&quot;: &quot;2026-06-27&quot;, &quot;card_rail&quot;: &quot;credit&quot;, &quot;claimed_issue&quot;: &quot;cancelled_recurring&quot;, &quot;merchant_response&quot;: &quot;UNKNOWN&quot;, &quot;refund_amount&quot;: &quot;UNKNOWN&quot;} | {&quot;cardholder_name&quot;: &quot;Rhea Fictor&quot;, &quot;card_last4&quot;: &quot;5194&quot;, &quot;transaction_date&quot;: &quot;2026-05-30&quot;, &quot;posting_date&quot;: &quot;UNKNOWN&quot;, &quot;amount&quot;: &quot;20.17&quot;, &quot;currency&quot;: &quot;USD&quot;, &quot;merchant_name&quot;: &quot;Notreal Streaming&quot;, &quot;notice_date&quot;: &quot;2026-06-27&quot;, &quot;card_rail&quot;: &quot;credit&quot;, &quot;claimed_issue&quot;: &quot;cancelled_recurring&quot;, &quot;merchant_response&quot;: &quot;UNKNOWN&quot;, &quot;refund_amount&quot;: &quot;UNKNOWN&quot;} |

## Regression or unchanged: a-extract-test-0026 (test)

Input:
```text
=== Cardholder narrative ===
From: nia.pseudon@example.net
To: card.disputes@example.com
Date: 13/09/2026
Subject: Disputed charge Nullberg Hardware

Hello,

I am writing about my credit card ending in 0459.

At Nullberg Hardware on 03/09/2026 I agreed to pay GBP 570.30, but I was charged 734.31 GBP.

Nobody told me about any extra charge.

My receipt shows the lower amount.

Please refund the difference.

Kind regards,
Nia Pseudon

=== Transaction record ===
Transaction date: 03/09/2026
Posting date: 07/09/2026
Card: XXXX-XXXX-XXXX-0459
Card type: Credit
Merchant: NULLBERG HARDWARE
Amount: 734.31
Currency: GBP
Auth code: 477624
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;cardholder_name&quot;:&quot;Nia Pseudon&quot;,&quot;card_last4&quot;:&quot;0459&quot;,&quot;transaction_date&quot;:&quot;2026-09-03&quot;,&quot;posting_date&quot;:&quot;2026-09-07&quot;,&quot;amount&quot;:&quot;734.31&quot;,&quot;currency&quot;:&quot;GBP&quot;,&quot;merchant_name&quot;:&quot;Nullberg Hardware&quot;,&quot;notice_date&quot;:&quot;2026-09-13&quot;,&quot;card_rail&quot;:&quot;credit&quot;,&quot;claimed_issue&quot;:&quot;wrong_amount&quot;,&quot;merchant_response&quot;:&quot;UNKNOWN&quot;,&quot;refund_amount&quot;:&quot;UNKNOWN&quot;} | {&quot;cardholder_name&quot;: &quot;Nia Pseudon&quot;, &quot;card_last4&quot;: &quot;0459&quot;, &quot;transaction_date&quot;: &quot;2026-09-03&quot;, &quot;posting_date&quot;: &quot;2026-09-07&quot;, &quot;amount&quot;: &quot;734.31&quot;, &quot;currency&quot;: &quot;GBP&quot;, &quot;merchant_name&quot;: &quot;Nullberg Hardware&quot;, &quot;notice_date&quot;: &quot;2026-09-13&quot;, &quot;card_rail&quot;: &quot;credit&quot;, &quot;claimed_issue&quot;: &quot;wrong_amount&quot;, &quot;merchant_response&quot;: &quot;UNKNOWN&quot;, &quot;refund_amount&quot;: &quot;164.01&quot;} | {&quot;cardholder_name&quot;: &quot;Nia Pseudon&quot;, &quot;card_last4&quot;: &quot;0459&quot;, &quot;transaction_date&quot;: &quot;2026-09-03&quot;, &quot;posting_date&quot;: &quot;2026-09-07&quot;, &quot;amount&quot;: &quot;734.31&quot;, &quot;currency&quot;: &quot;GBP&quot;, &quot;merchant_name&quot;: &quot;Nullberg Hardware&quot;, &quot;notice_date&quot;: &quot;2026-09-13&quot;, &quot;card_rail&quot;: &quot;credit&quot;, &quot;claimed_issue&quot;: &quot;wrong_amount&quot;, &quot;merchant_response&quot;: &quot;UNKNOWN&quot;, &quot;refund_amount&quot;: &quot;UNKNOWN&quot;} |

## Regression or unchanged: a-extract-test-0027 (test)

Input:
```text
Message: MT548 (synthetic training sample)
{1:F01OHDEZZZ3XXXX0000000000}{2:O548ORBPZZG9XXXXN}{4:
:16R:GENL
:20C::SEME//SR26129009
:23G:INST
:16R:LINK
:20C::RELA//INS-886213
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//Back-to-back trade, incoming leg not settled
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZC8GF41MD53
:36B::SETT//UNIT/38250,
:19A::SETT//USD2589525,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260406
:98A::TRAD//20260402
:16R:SETPRTY
:95P::REAG//ICJJZZT8001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//VPGZZZK5XXX
:16S:SETPRTY
:16S:SETTRAN
-}
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;message_type&quot;:&quot;MT548&quot;,&quot;sender_reference&quot;:&quot;SR26129009&quot;,&quot;related_reference&quot;:&quot;INS-886213&quot;,&quot;isin&quot;:&quot;ZZC8GF41MD53&quot;,&quot;quantity&quot;:&quot;38250&quot;,&quot;settlement_date&quot;:&quot;2026-04-06&quot;,&quot;trade_date&quot;:&quot;2026-04-02&quot;,&quot;counterparty_bic&quot;:&quot;ICJJZZT8001&quot;,&quot;place_of_settlement&quot;:&quot;VPGZZZK5XXX&quot;,&quot;status&quot;:&quot;pending&quot;,&quot;reason_text&quot;:&quot;Back-to-back trade, incoming leg not settled&quot;,&quot;settlement_amount&quot;:&quot;2589525.00&quot;,&quot;currency&quot;:&quot;USD&quot;} |  | {&quot;message_type&quot;: &quot;MT548&quot;, &quot;sender_reference&quot;: &quot;SR26129009&quot;, &quot;related_reference&quot;: &quot;INS-886213&quot;, &quot;isin&quot;: &quot;ZZC8GF41MD53&quot;, &quot;quantity&quot;: &quot;38250&quot;, &quot;settlement_date&quot;: &quot;2026-04-06&quot;, &quot;trade_date&quot;: &quot;2026-04-02&quot;, &quot;counterparty_bic&quot;: &quot;ICJJZZT8001&quot;, &quot;place_of_settlement&quot;: &quot;VPGZZZK5XXX&quot;, &quot;status&quot;: &quot;pending&quot;, &quot;reason_text&quot;: &quot;Back-to-back trade, incoming leg not settled&quot;, &quot;settlement_amount&quot;: &quot;2589525.00&quot;, &quot;currency&quot;: &quot;USD&quot;} |
