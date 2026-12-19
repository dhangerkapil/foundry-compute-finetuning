# a-code sealed-v3

This folder holds the round-3 sealed evaluation set for the a-code pack. It has 100 packets with gold codes.

The labels are agent-written, not human gold.

## How it was written

- `author.py` builds every packet. It is deterministic and uses a fixed seed (in `common.py`).
- It composes hand-written fragments: customer contacts, statement tables, merchant replies, status advices, desk chats, onboarding forms, website text and sample descriptors.
- The gold codes are computed from the same facts that drive the text. No model wrote or labelled any item.
- The set was written blind to the round-3 training generator. The author did not open the generator, its outputs, or the round-3 and sealed-v2 data of any pack.
- Timing, stated plainly: the scripts were started on 11 December, before generator 1.0 was committed (12 December, 01:53 local). They were finished and run on 12 December, after generator 1.0 existed, still without reading it.
- Run it from the repo root: `.venv\Scripts\python.exe data\packs\a-code\sealed-v3\author.py`.
- Parts: `common.py` (shared helpers), `dispute_part.py`, `settlement_part.py`, `mcc_part.py`.

## Files

- `src.jsonl`: one line per item with id, subtask, renderer, difficulty, input, target and meta.
- `sealed.jsonl`: chat format. System prompt from `data/prompts/round3/a-code.<subtask>.system.txt`, the packet as the user turn, the gold JSON as the assistant turn.
- `sealed.meta.jsonl`: id, subtask, difficulty, renderer, target and meta (locale, channels, documents, novel layout, noise, superseded, `not_human_gold: true`).
- `checks.json`: validation counts and measured composition.

| File | What it is |
|---|---|
| `author.py` | Builds all 100 packets, validates gold and writes the files above. |
| `common.py`, `dispute_part.py`, `settlement_part.py`, `mcc_part.py` | Shared helpers and the three subtask parts. |
| `mcc_rng_state.json` | Random state restored before the MCC part, so MCC items stay identical to v3.0. |
| `settlement_rng_state.json` | Random state restored before the settlement part (v3.3), so settlement items stay identical to v3.2. |
| `scan_v32.py` | v3.2 coherence scan (kept for reference). |
| `scan_v33.py` | Current coherence scan: all v3.2 checks plus the v3.3 fraud channel and merchant type checks. |

## Composition

Numbers come from `checks.json` (v3.3) and match `scripts/measure_complexity.py` (summarise). The v3.3 reissue changed wording in four dispute packets only, so every number below is the same as in v3.2. Tokens are exact (tiktoken o200k_harmony), user text only.

| Subtask | Items | Median tokens | p90 tokens | Max tokens | Documents | Multi-label share |
|---|---|---|---|---|---|---|
| dispute | 25 | 1,632 | 2,971 | 3,258 | 3 to 6 | 0.28 |
| settlement_break | 25 | 1,840 | 2,361 | 3,042 | up to 9 (2 to 6 advices) | 0.32 |
| mcc | 50 | 538 | 663 | 830 | 2 to 3 | single label |

- Disputes: one to three customer contacts (chat, call note, email thread, letter, voicemail, app form, fax), a statement extract with an account summary and a payment row, and in some cases a merchant reply with order details, a receipt or proof, a ticket export or a superseded pending view. Each disputed transaction gets a code. Merchant reply in 64% of cases, receipt or proof in 44%. Every card-not-present fraud claim states the online channel, and every counterfeit claim states in-person use. Four cases carry long statements (45 to 70 rows).
- Settlement breaks: an instruction summary with counterparty SSI, custodian and cash correspondent, MT548-style and sese.024-style status advices with settlement parties, amount and dates (plus portal and forwarded copies), a holdings or cash projection export in some cases, and a desk chat in 40% of cases. Noise includes out-of-order advices (68%), duplicate advices (20%), a cancelled and re-sent instruction (12%) and an earlier reason superseded by a later advice. Partial settlement in 20% of cases.
- MCC: an application summary, a website, social or marketplace excerpt, and 3 to 8 sample descriptors. 14% are mixed-business merchants with a stated sales split. 4% are UNKNOWN (the packet does not describe the business). Some have a misleading trading name or a superseded application.
- Novel layouts: 73% of all items. Locales are US, UK and EU.
- Validation: 0 schema failures, 0 taxonomy failures, 0 header failures, 0 duplicate inputs, 0 PAN-like digit runs, 0 bad phones, 0 bad email domains. Every item is at most 12,000 tokens; the largest complete case (system, packet and gold) is 5,694. `scripts/check_sealed_v3.py a-code` reports 0 failures. `scan_v33.py` reports 0 failures.

## Version 3.3 reissue (pre-scoring)

This set was reissued as sealed-v3.3 on 12 December 2026, before any model was scored on it. Version 3.2 stays in git at commit 92dfd37, with hashes in `data/packs/SEALED-V3.2.sha256`. The lead rewrote the hashes for 3.3. The author still did not open the round-3 generator. Same 100 ids, same split, same difficulty mix and same gold. The public schemas and prompts are unchanged.

What changed, per finding:

- F474 (card-not-present fraud channel). The frozen dispute prompt defines DSP-FR-01 as fraud where the cardholder still has the card and the use was online or by phone. In v3.2, two of the three customer phrasings for DSP-FR-01 named no channel, so a-code-sealed3-0004 (KITEWING TRAVEL) and a-code-sealed3-0005 (Northwind Outfitters) had the gold label without the evidence. All three phrasings now state the channel ("the online payment of", "an online charge", "an internet order I never placed") and that the card is still held. The channel is stated in the packet, not implied by the merchant name. Both DSP-FR-03 phrasings already state in-person use ("made in person", "an in-store payment") and a copied card; they did not change. Audit result: 2 DSP-FR-01 packets and 1 DSP-FR-03 packet in the set, all now carry the channel.
- F458 item (4) (delivery lines for non-goods merchants). The merchant reply added a courier line based on the dispute code, not on what the merchant sells. a-code-sealed3-0008 showed "tracked 48 hour" for a ferry crossing and a-code-sealed3-0013 for a GlowFit app plan. The order details now follow the merchant type: shipped goods get a delivery line, travel and tickets get a booking line, apps and digital content get an access line, the gym gets a membership line.
- Audit of the other dispute fragments for the same kind of mismatch. Subscription and booking codes already used billing and booking lines. Restaurant receipts, ATM slips, return receipts and parcel stories were already limited to the right merchant types by the v3.2 scan. One unused template (DSP-GS-08, poor service) mixed a repair job with shops such as a grocer; it now uses restaurants only. It does not appear in any packet.
- Changed packets: a-code-sealed3-0004, -0005, -0008 and -0013 (input text only; gold, difficulty and meta unchanged). The other 21 dispute packets, all 25 settlement packets and all 50 MCC packets are byte-identical to v3.2. The replacement delivery wording uses a draw of the same size, and `settlement_rng_state.json` restores the v3.2 random state before the settlement part runs.
- `scan_v33.py` keeps every v3.2 check and adds two classes. Fraud channel: every DSP-FR-01 packet has a fraud denial for a named merchant with an online, internet, phone or card-not-present phrase in the same or next sentence, and no in-person wording; every DSP-FR-03 packet names the shop with in-person or copied-card wording and no card-not-present wording. Merchant type: no delivery, courier, parcel, tracked, shipping or dispatch wording in a merchant document or customer sentence about a non-goods merchant. It reports 0 failures on v3.3. Run against v3.2 it flags 4 failures in the new classes (2 fraud channel: 0004, 0005; 2 merchant type: 0008, 0013) and 0 in the v3.2 classes.

v3.3 numbers (exact tokens, user text only): dispute median 1,632, p90 2,971. Settlement median 1,840, p90 2,361. MCC median 538, p90 663. Multi-label share: dispute 0.28 (7 of 25), settlement 0.32, MCC single label. All unchanged from v3.2.

### Limits (v3.3)

- The channel check is a phrase check. It confirms the channel is stated, not that every reader would read it the same way.
- The merchant type lists in `scan_v33.py` are fixed by hand. A merchant added later must be added there too.
- The DSP-FR-03 shop pool includes a bistro, so one counterfeit claim reads "an in-store payment at Quayside Bistro". It is card-present and coherent, but the wording is less natural than for a shop.
- The v3.2 limits below still apply.

## Version 3.2 reissue (pre-scoring)

This set was reissued as sealed-v3.2 on 12 December 2026, before any model was scored on it. Version 3.1 stays in git at commit 99cd587 and in `data/packs/SEALED-V3.1.sha256`. The author still did not open the round-3 generator. Same 100 ids, same split (25 dispute, 25 settlement, 50 MCC). The public schemas and prompts are unchanged.

Why: reviewer finding F458 (incoherent facts) and F459 (complexity).

What changed, per finding:

- Statement balances. The summary line and the closing balance now come from one computation: previous balance, minus payments, plus purchases (all debit rows, disputed lines included), plus fees, plus interest. Interest is charged only when last month was not paid in full, and it appears as its own row. The new balance, the closing balance and the available credit print the same number.
- Bond cash. Bonds now settle dirty: nominal times clean price over 100, plus accrued interest. Accrued interest follows the coupon in the bond name and the stated days (ACT/365). The summary shows the clean consideration, the accrued interest and the settlement amount. Every status advice, portal view and cash projection shows that same amount. Equity cash is quantity times price, checked the same way.
- Partial settlement. Advices now carry the settled cash next to the settled quantity, and the portal shows settled and open quantity and cash. They add up to the full amount.
- Chat times. Web chat lines now run on one clock that moves forward with every message. Desk chats already did.
- Dates. Trade and settlement dates fall on weekdays, and settlement is one or two business days after trade. The instruction is sent on trade date before its first advice. A cancelled instruction and its cancellation come before the re-sent one. Past events in narratives (recall, court order, merger) are dated before the trade. Customer contacts come after the statement and after any promised delivery, refund or return date, and follow-ups are in order. Merchant replies and case exports come after the first contact. Quoted acknowledgements fall between the first contact and the email. Pending views show only rows dated before the view. Proof documents carry the date of the event they record (police report on the theft date, refund confirmation on the refund date).
- Merchant and story fit. Card-present fraud and lost-card fraud now use shops where a card is used in person. The currency conversion story uses a hotel or ferry desk, not an online travel site. Cash machine amounts are whole notes, including the amount a customer misreads. A fraud call note always records that the card was blocked.
- Long tail. The four long-statement dispute cases now also carry the merchant reply and a case export. The three cancelled and re-sent settlement cases run the full advice sequence with a holdings or cash export and a longer desk chat. Three more settlement cases get the matched "awaiting settlement date" advices.
- `scan_v32.py` re-reads `src.jsonl` and checks every class above. It reports 0 failures on v3.2. Run against v3.1 it flags the balance, bond cash, chat time, date and fragment problems the reviewer found.
- The 50 MCC items are byte-identical to v3.1 and v3.0.

v3.2 numbers (exact tokens, user text only): dispute median 1,632, p90 2,971 (target 1,500 and 3,000). Settlement median 1,840, p90 2,361 (target 1,200 and 2,500). MCC median 538, p90 663. The largest complete case (system, packet and gold) is 5,694 tokens.

### Limits (v3.2)

- The settlement p90 (2,361) is still below the 2,500 target, and the dispute p90 (2,971) is just below 3,000. The author did not add filler to close the gap.
- `scan_v32.py` checks patterns it knows about. It is not a read of every item, and it cannot prove there is no other contradiction.
- Fees are always zero, and interest uses one flat monthly rate.
- The labels are still agent-written, not human gold.

## Version 3.1 reissue (pre-scoring)

This set was reissued as sealed-v3.1 on 12 December 2026, before any model was scored on it. Version 3.0 stays in git at commit 4704025. The reissue was written after generator 1.0 was committed (12 December, 01:53 local) and the author still did not open it.

Why: reviewer finding F459. In v3.0 the settlement median was 1,017 tokens (target 1,200) and the dispute median was 1,255 (target 1,500). Dispute receipt or proof coverage was 28% (target 40%). Settlement advices reached 5, not 6, and no settlement item was in the `missing` class.

What changed:

- Settlement advices now carry the fields a real status advice carries: direction, payment type, settlement amount, trade date, place of settlement. Up to 6 advices per case. Some cases add a matched "awaiting settlement date" advice before the fail.
- The instruction summary now has the trade ID, book, trader, counterparty SSI, custodian, cash correspondent and accrued interest for bonds. Some cases add a custodian holdings export or a treasury cash projection. These only appear where they are neutral or support the gold code.
- Desk chats have more ordinary desk talk (fails report, client service query, CSDR penalty reminder in EU cases). None of it raises a new break reason.
- Three settlement cases send bare reason codes with no narrative and no chat (`missing` class; one ends up there after the difficulty rules).
- Disputes: follow-up contacts refer back to the first contact, emails quote the bank's acknowledgement, chats and call notes have the normal closing steps. Statements have an account summary and a payment row. Merchant replies for online merchants include order details. New proof types: order confirmation, police report receipt, product listing, brand authenticity check, sign-up screen, ATM slip, card receipt.
- Coherence fixes found in the same pass:
  - Settlement direction now follows the codes. In v3.0 a "we deliver" problem could sit on a "we receive" instruction.
  - Two settlement code pairs could not both be true on one instruction. They were replaced with pairs that can: counterparty lacks cash with pending receipt, and counterparty lacks securities with currency not funded.
  - Advice timestamps now strictly increase, so the latest advice is always the one the gold is built from. In v3.0 the timestamps could overlap.
  - Desk chat no longer "rules out" a stock or cash problem on the wrong side of the trade.
  - Accrued interest cases always use a bond, and corporate action cases always use an equity.
  - Dispute merchants now fit the story. For example, a missing or counterfeit parcel comes from a goods retailer, not a streaming service, and an added tip comes from a restaurant or hotel.
- The 50 MCC items are byte-identical to v3.0. `mcc_rng_state.json` restores the v3.0 random state before the MCC part runs.
- Same 100 ids and split. The public schemas and prompts are unchanged.

## Limits

- Current numbers (v3.3): both medians are above target (dispute 1,632 against 1,500, settlement 1,840 against 1,200). The p90 values are below target (dispute 2,971 against 3,000, settlement 2,361 against 2,500). Real advices in tag and XML form are token-dense, so a few advices already pass 1,200.
- Three settlement items land in the `missing` class, and none in `clean`.
- The settlement reason codes inside advices are a small, plausible set (for example LACK, MONY, CMIS, DQUA, DMON). Codes the author was not sure of are sent as NARR with a narrative, so the narrative decides. FUTU (awaiting settlement date) appears only on earlier advices.
- Gold-support checks were scripted for settlement (the latest live advice holds the gold reasons). For disputes, `scan_v33.py` checks balances, dates, fragments, fraud channel and merchant type; it is not a read of every item.
- The set reuses one author's phrasing, so its variety is narrower than real traffic.

## Sealing rules

- Only the set's author, an independent reviewer and evaluation code read these items. The training-data author must not open them.
- Round-3 training-data authors must not open them.
- The set is scored once per model and is never used to choose data, prompts, epochs or learning rates, for example on Microsoft Foundry fine-tuning runs.
- After freeze, items change only for gold errors the reviewer confirms. Each change is logged with the item id, the old and new gold, and the reason.
