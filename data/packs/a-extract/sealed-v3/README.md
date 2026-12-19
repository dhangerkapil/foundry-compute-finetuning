# a-extract sealed-v3 set (round 3, task T81)

This folder holds the sealed round-3 evaluation set for the `a-extract` pack: 100 realistic packets with gold labels in the round-3 schemas.

## Agent-written, not human gold

These items and their labels were written by an AI agent acting as the set's author, not by human subject-matter experts. Treat the gold as agent-written. An independent reviewer spot-checks at least 10% of the gold labels before the set counts as accepted.

## How it was written

- `author.py` is a deterministic script (fixed seed). It composes each packet from hand-written text fragments and computes the gold labels from the same facts it renders, so every gold value is recoverable from the packet.
- It was written blind to the round-3 training generator (generator 1.0). The author did not read the generator code or its outputs.
- Schemas: `data/schemas/round3/a-extract.<subtask>.schema.json`. System prompts: `data/prompts/round3/a-extract.<subtask>.system.txt`.
- Packet format follows the round-3 build specification (not published) (internal build note omitted): one header line `=== Document k of n: <type>, <date>, <source> ===` per document, `source_document` per extracted value, and a `consistency` list.

Files:

| File | What it holds |
|---|---|
| `src.jsonl` | id, subtask, renderer, difficulty, packet text |
| `sealed.jsonl` | chat-format items (system, user packet, assistant gold) |
| `sealed.meta.jsonl` | id, subtask, gold target and composition metadata |
| `checks.json` | the author's validation and composition numbers |
| `author.py`, `make_contract.py` | the scripts that wrote the set |
| `scan_v32.py` | the v3.2 coherence and gold-grounding scan, kept unchanged for the record; superseded by `scan_v33.py` for v3.3 |
| `scan_v33.py` | the v3.3 scan: every v3.2 check plus the 3.3 classes; run it with no arguments to scan `src.jsonl`, or pass another `src.jsonl` path |
| `author_v30.py` | the frozen v3.0 script, kept unchanged; `author.py` replays its dispute step so settlement and descriptor items stay identical |

## Composition (from checks.json)

Exact tokens: `tiktoken` 0.12.0, `o200k_harmony`, user text only.

| Subtask | Cases | Tokens median (p90) | Documents per case | Notes |
|---|---|---|---|---|
| dispute | 34 | 1,725 (3,652) | 3 to 6, mean 4.76 | 1 to 5 transactions, mean 1.88; merchant reply 62% (21 of 34); receipt or cancellation 41% (14 of 34); superseded document 15%; amount corrected in a later contact 26%; UNKNOWN 10.88% of business values (96 of 882); statement rows median 28.5 |
| settlement | 33 | 1,696 (2,315) | 3 to 9, mean 5.3 | timeline 2 to 5 lines; partial settlement 24%; multi-reason 55%; desk chat 45%; duplicate advice 30%; out of order 64% |
| descriptor | 33 | 18 (36) | 1 | single descriptor lines, as the spec keeps them; 13 variants (payment facilitator, marketplace, truncated, foreign and others) |

- Difficulty per subtask: clean 11 to 12, noisy 7, ambiguous 5, missing 5, adversarial 5.
- Novel layouts: 44% overall (target at least 25%).
- Locales: US, UK and EU (EU only in settlement).
- Every case is at or below 12,000 tokens. Schema, header, `source_document` range, duplicate, card-number, phone and email checks all pass (0 failures).

## Version 3.1 reissue (pre-scoring)

The set was reissued as sealed-v3.1 on 12 December 2026, before any model was scored on it. The frozen v3.0 files stay in git at commit `4704025`. The lead authorised the reissue after an independent reviewer found two problems in the dispute items.

Timing, stated plainly: generator 1.0 was committed at 01:53 local time on 12 December 2026. This reissue came after that commit. The author still did not open the generator code, its outputs, the round-3 training packs or sealed-v2. The set stays blind to the generator.

What changed and why:

- **F457, merchant response gold.** v3.0 set `merchant_response` and `refund_amount` only from a merchant document or a "never replied" claim. It ignored refund agreements the cardholder reported, such as "their email said the refund would appear within five working days". Now every refund agreement the cardholder reports gives `accepted`, with the refund amount when one is written, cited to the lowest contact that says it. A merchant email for the same transaction still wins, and a different amount in that email is listed in `consistency`. "Never replied" claims now name the merchant, so they attach to one transaction.
- **F457, source documents.** `transaction_type` now cites the lowest document that states it, as the frozen prompt's tie rule requires. v3.0 always cited the statement when it had a type column. Type cues are now matched to the cardholder's own sentence about each transaction, so a cue is no longer lost when two transactions share a merchant. Each contact now restates the same account of a transaction, so a later contact no longer gives different details. The currency code is now always printed on the statement extract it is cited to.
- **F457, wording.** Phrases that hinted at a merchant stance without stating it ("they will not help", "they did not reply to that offer") and phrases that hinted at card-present use without stating it ("tapped the card again", "card terminal") were reworded, so the gold does not depend on inference.
- **F459, dispute length.** The dispute median was 1,134 tokens against a target of about 1,500. Length now comes from realistic content, not padding: longer cardholder messages, notes on when the cardholder raised it with the merchant, more agent turns in chats, merchant replies with purchase details, a returns or terms line and the quoted original message, receipts whose lines add up to the total with an auth code, a bank acknowledgement letter in some cases, and longer statement extracts (5 of 34 cases are a busy month with a full statement page).
- **F459, composition.** Merchant reply, receipt, superseded-document and long-packet cases are now set by fixed quotas (20, 14, 5 and 5 of 34) instead of chance, so the shares match the spec. The superseded share fell from 32% to 15%. (Historical, corrected in 3.3: the receipt quota was not met. The six-document cap and cases where every charge was denied as fraud dropped 3 of the 14, so 3.1 and 3.2 had 11 of 34, 32%.)
- Settlement and descriptor rows in `src.jsonl` and `sealed.meta.jsonl` are byte-identical to v3.0. Their numbers already met the spec. All 33 settlement rows in `sealed.jsonl` did change bytes in 3.1: the system message had literal backtick-n separators around "JSON schema:", and 3.1 replaced them with real newlines. Their inputs and gold did not change. (This bullet was corrected in 3.2; the 3.1 text said the items were byte-identical.) The ids, subtasks, difficulty mix and counts (34, 33, 33) are unchanged. The public schemas and prompts are unchanged.

## Version 3.2 reissue (pre-scoring)

The set was reissued again as sealed-v3.2, before any model was scored on it. The v3.1 files stay in git at commit `99cd587`, with their hashes in `data/packs/SEALED-V3.1.sha256`. The lead authorised the reissue after an independent reviewer found more problems in the dispute items. The author still did not open the generator code, its outputs, the round-3 training packs or sealed-v2.

What changed and why:

- **F457, transaction type.** v3.1 treated a merchant descriptor ending in a web domain as proof that a purchase was not at the point of sale. A domain does not show whether the card was present, so that inference is gone. `transaction_type` is now set only when a document states the channel: a statement Type column (POS or CNP), or words such as "online order", "over the phone", "in store", "chip and PIN" or "contactless" in the cardholder's message, a receipt or a merchant reply. It cites the lowest-numbered document that states it. Otherwise it is UNKNOWN with a null source. The 3.1 fix for refund agreements the cardholder reports is kept: they give `accepted` with the stated amount, and a merchant email for the same transaction still wins.
- **F458, coherence.** Each transaction now draws its facts from one shared set: merchant type (goods, tickets, travel, service or food), issue, channel, receipt, return method and narrative. A travel or service merchant is never returned by parcel. A receipt lists items that fit the merchant. A charge the cardholder says they never made gets no channel cue, no purchase story and no receipt. A second charge at the same merchant follows the first charge's issue. Dates are now ordered: the account opens before any transaction, contacts come after the transactions and the statement date, the complaint to the merchant comes after the purchase, a merchant reply comes after that complaint, a replacement reply comes after the one it replaces, and chat timestamps always move forward.
- **F458, scan.** `scan_v32.py` checks these classes on every dispute item, with keyword checks for the reported combinations, plus a gold-grounding check: every non-UNKNOWN value must appear in its cited document. It reports 0 failures on v3.2. On the v3.1 `src.jsonl` it reports 178.
- **F459, UNKNOWN share.** Measured as `scripts/measure_complexity.py` does (business values only, not `source_document` or `consistency`), v3.1 had 214 UNKNOWN of 936 values (22.86%), above the 8 to 15% target. Packets now state more of the facts real packets carry: the card rail on the statement and in the contact more often, account opening and first deposit lines in call and branch notes, the case reference on web forms, a Posted column on most app screens, and the merchant's stance (refused, offered a refund, or never replied) in the cardholder's message. Real gaps remain: first deposit dates for credit cards, posting dates on layouts without them, and channel or merchant response for many fraud claims. v3.2 has 101 UNKNOWN of 882 values (11.45%).
- **F459, length.** Dispute median is 1,725 tokens and p90 is 3,652 (`measure_complexity` method; 3,593 by `check_sealed_v3.py`). Targets are about 1,500 and 3,000. The long tail comes from cases with up to 5 disputed transactions, several contacts and full statement pages. The largest complete case (system, packet and gold) is 6,671 tokens, under the 12,000 limit.
- **F471.** The 3.1 section above wrongly said settlement and descriptor items were byte-identical to v3.0. It is corrected in place.
- In 3.2, settlement and descriptor rows are byte-identical to v3.1 in all three files (66 of 66). Ids, subtasks, difficulty mix and counts (34, 33, 33) are unchanged. The public schemas and prompts are byte-identical to the committed versions.

## Version 3.3 reissue (pre-scoring)

The set was reissued again as sealed-v3.3, before any model was scored on it. The v3.2 files stay in git at commit `92dfd37`, with their hashes in `data/packs/SEALED-V3.2.sha256`. The lead authorised the reissue after an independent reviewer found more problems in the dispute items. The author still did not open the generator code, its outputs, the round-3 training packs or sealed-v2.

What changed and why:

- **F457, recurring and subscription charges.** v3.2 ignored words that state the channel when they were part of the statement description. A line such as `COBALT GYM RECURRING`, with a merchant reply listing a "Monthly plan", gave `transaction_type` UNKNOWN. The frozen prompt counts recurring and subscription charges as `not_point_of_sale`. Now a statement description containing RECURRING, SUBSCR, MEMBERSHIP or ONLINE states `not_point_of_sale`, and so does "monthly plan" in a merchant reply, receipt or cancellation confirmation. Words such as "membership", "subscription" or "renewal" in the cardholder's own sentence already counted. The value cites the lowest-numbered document that states it. A merchant domain such as `.EXAMPLE.COM` in the description still does not count. Cancellation confirmations now say "Your monthly plan was cancelled". After the fix, 8 of 64 disputed transactions keep `transaction_type` UNKNOWN, and none of them has a channel word in any document.
- **F457, logged gold changes.** 6 `transaction_type` values changed from v3.2, in 5 cases. 5 went from UNKNOWN to `not_point_of_sale` (one RECURRING, one SUBSCR and one MEMBERSHIP description, and two lines with an ONLINE description in one case). 1 kept `not_point_of_sale` but now cites document 1, the statement, instead of document 2. 2 more gold values changed for the added merchant reply (see below), so 8 gold values changed in all.
- **F459, receipt or cancellation proof.** The spec asks for 40%. v3.2 had 11 of 34 (32%), not the 14 the 3.1 quota claimed. Now a cardholder who disputes a cancelled plan attaches the cancellation confirmation (2 more cases), and one more case gets the receipt for a purchase the cardholder made. No case gets a receipt for a charge the cardholder says they never made. The extra documents are rendered with their own fixed seed and placed last, so the rest of each case and every later case are unchanged. The realised share is now 14 of 34 (41%), recorded in `checks.json` as `receipt_or_cancellation_cases`.
- **F459, merchant reply share.** The spec asks for 60%. v3.2 had 20 of 34 (59%). Case 0009 now also attaches the merchant's email for the charge of 376.45 on 4 April 2026, which the cardholder paid in cash and says Quayside Autos agreed to refund. The email confirms that a refund of 376.45 was approved, and it is dated before the contact that reports it. It is rendered with its own fixed seed and placed last. The value does not change, but a merchant email is the source for what the merchant said, so `transactions[0].merchant_response` (accepted) and `refund_amount` (376.45) now cite document 5 instead of document 1. No consistency entry is needed because the two documents agree. The share is now 21 of 34 (62%), recorded in `checks.json` as `merchant_reply_share`.
- **Receipt coherence found by the new scan.** A point-of-sale receipt now prints the town on the statement line (3 receipts named a different town). The wrong-amount wording no longer says "the price on my receipt" was lower, since the attached receipt shows the charged total. A food cardholder who paid by other means no longer says the receipt shows cash when the packet states a different method. These are text-only changes. No gold value changed.
- **Proof documents that fit the claim.** All 11 quota receipts were audited against the claim they cover. A receipt for a payment made another way now shows that method: case 0011 (paid by bank transfer) has a paid invoice marked "PAID IN FULL BY BANK TRANSFER", with no card line or authorisation code, and a receipt for a cash or gift-voucher payment would show that. Return wording ("returns within 28 days", "Returns accepted") now appears only on receipts for goods, which fixes the cafe receipt in 0033 and the mobile plan receipt in 0013. A receipt for a repeated charge is now dated on the original charge, not the repeat (0025, 0026 and 0033). The wrong-amount sentence "The bill came to less than" the charged amount contradicted a receipt showing the charged total (0005); it now says the bill was more than the cardholder was told. In 0013 the original and repeat charges fall on the same day, so its receipt date did not change. Text-only changes, no gold value changed.
- **Scan.** `scan_v33.py` keeps every v3.2 check and adds: a recurring, subscription, membership, monthly-plan or online indicator for a transaction must give `not_point_of_sale`, cited no later than the first document that states it; a point-of-sale receipt names the statement town; a cancellation confirmation only covers a cancelled-plan claim; a receipt does not contradict the cardholder (including a wrong-amount bill that "came to less"); proof of a payment made another way shows that method and no card payment; return wording only on a receipt for goods; a receipt for a repeated charge is not dated on the repeat when an earlier charge exists; and the receipt or cancellation share is at least 40%. Two v3.2 checks were widened on purpose, and the scan's docstring says so: the grounding cues accept the four description words and "Monthly plan", and the "type from descriptor" check accepts a description that contains one of them, while a domain alone still fails. For v3.3, `scan_v33.py` supersedes `scan_v32.py`. The unchanged `scan_v32.py` reports 12 failures on v3.3 (6 type from descriptor, 6 grounding), all from those description words. `scan_v33.py` reports 0 failures on v3.3. On the v3.2 `src.jsonl` it reports 20: 5 recurring indicators without `not_point_of_sale`, 1 not cited to the lowest document, 3 receipt town mismatches, 2 receipt contradictions, 2 payment-method contradictions, 1 proof with the wrong payment method, 2 return wordings on non-goods receipts, 3 receipts dated on a repeat charge and the share below 40%.
- In 3.3, 17 dispute rows changed in `src.jsonl` and `sealed.jsonl` and 8 in `sealed.meta.jsonl` (the others changed packet text only). Settlement and descriptor rows are byte-identical to v3.2 in all three files (66 of 66). Ids, subtasks, difficulty mix and counts (34, 33, 33) are unchanged. The public schemas and prompts are unchanged.
## Limits

- Dispute p90 is 3,652 tokens by `measure_complexity` and 3,593 by `scripts/check_sealed_v3.py`, above the 3,000 target. The median, 1,725, is above the 1,500 target. The tail still rests on a few long cases.
- 38% of dispute cases name two or more different issues. That is above the 25 to 35% case-level multi-label band the spec gives for coding labels. a-extract has no coding subtask, so this is reported, not tuned.
- `transaction_type` still accepts a statement Type column (POS or CNP) as a stated channel. This was kept from 3.1. From 3.3 it also accepts the description words RECURRING, SUBSCR, MEMBERSHIP and ONLINE. ONLINE is the closest call: it names the channel in words, unlike a domain, but a reviewer could read it as the merchant's trading name. 2 transactions rest on it.
- `scan_v32.py` and `scan_v33.py` were written by the same author as `author.py`. They check the listed classes only. They do not prove every packet reads naturally.
- The receipt or cancellation share, 14 of 34, and the merchant reply share, 21 of 34, are each one case above the spec floor. The extra receipt case (0009) was picked by the author. The extra merchant reply goes to the first case with room and a reported merchant response, also a fixed rule rather than chance.
- ONLINE in the descriptor is a judgement call (see above). Case 0033 still says a cafe order was "ordered online for collection" and the receipt is an order receipt marked CARD NOT PRESENT; this is coherent but less common for a cafe.
- The 3.3 reissue changed the dispute items, so the lead rewrote the hashes in `data/packs/SEALED-V3.sha256` for version 3.3.
- Descriptor locales lean US (29 of 33).
- Gold is agent-written. A confirmed gold error is the only reason to change an item.
- All names, firms, card numbers, BIC, ISIN and IBAN values are invented. Emails use `example.*` domains and phones use 555-01xx.

## Sealing

- Only the set's author, an independent reviewer and evaluation code read these items. The generator 1.0 author must not open them.
- The SHA-256 hashes are in `data/packs/SEALED-V3.sha256`. Check them with `python scripts/sealed_v3_hashes.py`.
- After the freeze, an item changes only to fix a gold error the reviewer confirms. Each fix is logged with before and after, and the manifest is rewritten.
- The set is scored once per model. It is never used to choose data, prompts, epochs or learning rates.
