# Realism review of the Lab 1 to 3 data packs

**Method.** `python -m fsi_data.review_sample` draws 10 items per pack (seed 20261210) from the train, validation and test splits and writes them to `data/packs/review_sample.md` (round 1 copy: `data/packs/review_sample_round1.md`). A reviewer with no part in writing the generators (a separate AI reviewer) read every item and judged three things:

- **Realism:** realistic, acceptable (plausible but templated or stilted) or unrealistic (an operations analyst would find it odd).
- **Gold:** correct, debatable or wrong. Extraction gold was checked field by field and submission totals were recomputed. Code gold was checked against the label name and definition.
- **Identity:** does anything look like real personal data, a real card number or a real firm.

This is an AI review. It is not a subject-matter-expert review, and nothing here is human gold.

## Round 1: generator 0.1.0 (commit ef11966)

**Result.** Gold is sound: 37 correct, 3 debatable, 0 wrong. No item looks like real personal data. Realism is weak: 2 realistic, 20 acceptable, 18 unrealistic. The main causes were taxonomy cue sentences pasted into stories they contradict, dates that do not fit together, and business types that do not match the story.

### a-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-code-train-0461 | settlement_break, adversarial | unrealistic | correct | no | Email dated 29 Apr 2026 reports a broker failing to deliver for an ISD of 27/09/2026, five months in the future. |
| a-code-train-0775 | mcc, ambiguous | acceptable | correct | no | 66% foundation pouring makes 1771 right; "Joinery" is a UK word in PA and a single transaction amount is odd on a merchant categorisation call. |
| a-code-train-0899 | mcc, clean | acceptable | correct | no | 7922 fits; "Per the acquirer file the merchant does theatre tickets" is stilted and a USD 1,745.86 average ticket is high. |
| a-code-train-0256 | mcc, ambiguous | unrealistic | correct | no | A cardholder statement would never carry the merchant's sales mix, and insurance by mail plus antiques is an implausible business. |
| a-code-train-0516 | mcc, noisy | acceptable | correct | no | 5051 fits "cut metal products"; the auth log is plausible but labelled ocr. |
| a-code-train-0577 | mcc, adversarial | acceptable | correct | no | 5942 is right since the note rules out counselling; the name already says BOOKSHOP so the trap is weak, and it is an auth log labelled form. |
| a-code-test-0248 | dispute, missing | unrealistic | correct | no | Email dated 12 Feb 2026 quotes a transaction dated 16 Oct 2026. |
| a-code-train-0263 | mcc, noisy | acceptable | debatable | no | 7311 rests only on the trading name "MEDIA BUYERS" with no business description, where the prompt's UNKNOWN rule could apply. |
| a-code-train-0411 | dispute, noisy | acceptable | correct | no | DSP-FR-01 fits "unauthorised internet transaction", but no merchant, amount or card is given. |
| a-code-train-0990 | dispute, clean | unrealistic | debatable | no | "A payment I made last week does not appear" (DSP-ST-01 cue) clashes with "reverse this charge" on a merchant charge posted a month after the email date. |

### a-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-extract-test-0070 | settlement, noisy | acceptable | correct | no | All 13 fields match; six doubled-letter typos in a short email is mechanical, and meta expected_counterparty_bic FVZUZZG4XXX differs from the document for a cash-shortfall break. |
| a-extract-train-0163 | dispute, missing | unrealistic | correct | no | A "returned purchase" to a streaming service plus a pasted DSP-RC-04 cue ("applied my payment after the cutoff"); meta code DSP-RC-04 disagrees with gold refund_not_credited. |
| a-extract-train-0678 | settlement, ambiguous | unrealistic | correct | no | Gold correctly uses SETT not ESET, but an unmatched (NMAT) instruction cannot carry an effective settlement date. |
| a-extract-train-0235 | dispute, clean | unrealistic | correct | no | Two verbatim account takeover cues ("transferred money out", "funds gone") bolted onto a credit card pet-store charge; meta claims Reg E on a credit card. |
| a-extract-train-0505 | dispute, missing | unrealistic | correct | no | First-person text inside a call note, and "took a direct debit" (DSP-FR-06, no card) contradicts a debit card purchase with an auth code. |
| a-extract-train-0107 | settlement, clean | realistic | correct | no | Coherent MT548 with PENF, DEAG and PSET; all fields match. |
| a-extract-test-0179 | dispute, clean | unrealistic | correct | no | Merchant partially refunds 112.97 for a complaint that "a payment does not appear", and replies to a different email address (gale72 vs gale45). |
| a-extract-val-0017 | settlement, missing | acceptable | correct | no | Simplified sese.024 fragment; trade_date UNKNOWN and depository as PSET are right. |
| a-extract-train-0794 | dispute, missing | unrealistic | correct | no | A USD 2,346.55 "membership" at a bistro is implausible; fields including card_last4 UNKNOWN are right. |
| a-extract-test-0047 | descriptor, clean | acceptable | correct | no | All fields right; a "Pound Shop" in Arizona is a UK concept transplanted. |

### b-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-code-train-0178 | complaint_us, missing | realistic | correct | no | Placeholder call note with no product or issue; UNKNOWN is right. |
| b-code-val-0030 | complaint_us, clean | acceptable | correct | no | CFPB-CR-005 fits; slot fill produces "deal with my report request has been pending for weeks". |
| b-code-train-0473 | complaint_us, noisy | unrealistic | correct | no | MTG-002 fits lost hardship paperwork, but "cust haave neever had to complain" is a broken pronoun substitution plus heavy mechanical typos. |
| b-code-test-0186 | complaint_uk, adversarial | unrealistic | correct | no | FCA-DCC-02 fits, but "not because my medical bills abroad were refused; that has never happened" is not something a customer writes. |
| b-code-train-0145 | lob, noisy | acceptable | correct | no | LOB-UMB fits; "higher liability limits for a large claim" reads like insuring a known loss, and there is no noise despite the label. |
| b-code-train-0014 | peril, clean | unrealistic | debatable | no | Vandalism cue on a fence, yet "cash in the safe affected" for USD 52,679.18 points to burglary (PRL-CRM-01). |
| b-code-train-0689 | complaint_us, clean | acceptable | correct | no | PL-028 fits loan funds not received; the request repeats the problem sentence verbatim. |
| b-code-train-0892 | peril, clean | acceptable | correct | no | PRL-WKC-01 fits; USD 90,522.31 for a cut hand is high. |
| b-code-test-0198 | complaint_us, noisy | acceptable | correct | no | Payroll card advertised features maps to CFPB-PP-005; noise is mechanical but readable. |
| b-code-train-0471 | peril, clean | acceptable | correct | no | Drought fits; a drought dated to a single day is stilted. |

### b-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-extract-train-0197 | submission, noisy | unrealistic | correct | no | Totals check (TIV 7,140,000.00, paid 120,911.74), but a bakery buying professional liability with a property schedule is odd and the loss run is valued after the email date. |
| b-extract-train-0407 | kyc_loan, noisy | acceptable | correct | no | All fields right; header says "page 1 of 2" but there are three pages. |
| b-extract-train-0608 | complaint, ambiguous | unrealistic | correct | no | The same 327.58 payment is both "not authorized" and a duplicate of a purchase the customer made, which contradicts itself. |
| b-extract-train-0629 | submission, clean | unrealistic | correct | no | Totals check (17,510,000.00, 149,750.79), but a BOP for 17.5M TIV across six sites with manufacturing exceeds normal BOP eligibility, and the loss run is valued after the email. |
| b-extract-train-0364 | kyc_loan, clean | acceptable | correct | no | All fields right; "Schools District" is stilted. |
| b-extract-train-0804 | complaint, adversarial | unrealistic | correct | no | Gold handles the old card and quoted complaint correctly, but a postal letter containing "-----Original Message-----" is not real. |
| b-extract-train-0369 | kyc_loan, clean | unrealistic | correct | no | UK postcode and GBP mixed with "Driver's license", "Schools District" and a GBP 54,000 medical loan for a 74-year-old employee. |
| b-extract-train-0822 | fnol, adversarial | acceptable | correct | no | All fields right including policy vs claim number and callback vs agent phone; "Caller reports" inside an emailed notice is stilted. |
| b-extract-train-0137 | submission, ambiguous | acceptable | correct | no | Totals check (4,710,000.00 from the total row, 137,609.47), effective date not quote date; loss run valued after the email date. |
| b-extract-train-0627 | complaint, ambiguous | acceptable | correct | no | All fields and evidence quotes exact; a "transfer" on a credit card is slightly odd. |

### Patterns

- Verbatim taxonomy cue sentences are pasted into narratives and contradict the scenario: a-extract-train-0235 (two account takeover cues on a credit card pet-store charge), a-extract-train-0505 ("took a direct debit" on a card purchase), a-extract-train-0163 (late payment cue in a refund case), a-code-train-0990 and a-extract-test-0179 ("a payment I made last week does not appear" next to a merchant charge), b-code-train-0014 (fence vandalism plus cash in the safe).
- Dates are internally incoherent: a-code-test-0248 (transaction eight months after the email), a-code-train-0990 (posting a month after the email), a-code-train-0461 (fail reported five months before ISD), and loss runs valued after the submission email in b-extract-train-0197, 0629 and 0137.
- Merchant or business type does not fit the story: a returned purchase to a streaming service (0163), a USD 2,346.55 bistro membership (0794), insurance by mail plus antiques (0256), a bakery buying professional liability (0197), a 17.5M TIV BOP with manufacturing (0629).
- Metadata disagrees with the document or the gold: a-extract-train-0505 meta DSP-FR-06 (no card involved) on a card transaction, 0163 meta DSP-RC-04 vs gold refund_not_credited, 0235 meta Reg E on a credit card, a-extract-test-0070 expected_counterparty_bic differs for a cash break, UK complaints 0804 and 0627 carry cfpb_code meta. Harmless for training today, but wrong if meta is ever used for labels or stratification.
- US and UK conventions are mixed in one document: b-extract-train-0369 (UK postcode with "Driver's license" and a schools district), a-extract-test-0047 ("Pound Shop" in AZ), a-code-train-0775 ("Joinery" in PA), b-extract-train-0804 (email quote block inside a postal letter).
- Template artifacts are visible: ungrammatical slot fills (b-code-val-0030, b-code-train-0473), the problem sentence repeated as the request (0030, 0689, 0198), context lines the document type would not carry (0256 sales mix on a statement, 0775 transaction amount on a merchant call), first-person text in call notes (0505), mechanical doubled-letter typos (0070, 0473, 0198).
- Adversarial and ambiguous devices are stilted rather than natural: b-code-test-0186 denies an unrelated travel claim, b-extract-train-0608 makes one payment both unauthorized and a duplicate, a-extract-train-0678 puts an ESET on an unmatched MT548.
- Labels are loose in places: a-code-train-0263 coded from the trading name alone, format and difficulty tags that do not match the content (0577 and 0516 are auth logs tagged form and ocr, 0145 tagged noisy has no noise, 0407 says "page 1 of 2" over three pages). No gold value is plainly wrong; extraction fields and totals all verified.

Counts per pack (realistic / acceptable / unrealistic; correct / debatable / wrong):

- a-code: 0 / 6 / 4; 8 / 2 / 0
- a-extract: 1 / 3 / 6; 10 / 0 / 0
- b-code: 1 / 6 / 3; 9 / 1 / 0
- b-extract: 0 / 5 / 5; 10 / 0 / 0
- Total: 2 / 20 / 18; 37 / 3 / 0. Synthetic identity: 0 of 40 look real (example.* emails, 555-01xx phones, masked cards, ZZ ISINs and BICs, ZZ99 postcodes, 000xx ZIPs, invented names and firms).


## Round 2: generator 0.2.0 (commit 253b2ca)

**What changed after round 1.** Dispute narratives use scenario-consistent sentences, and their linked category agrees with the claimed issue and the card rail. Dates are coherent. Merchants and lines of business fit the story. There are no card-network brand names. US and UK wording is kept apart. Renderer tags match the layout, and noisy items always carry noise. Liability-type submissions no longer carry a property schedule, so their `total_insured_value` gold is UNKNOWN.

**Result.** The same seeded draw (same item ids, regenerated contents) was reviewed again by a fresh reviewer. Gold: 39 correct, 1 debatable, 0 wrong. Realism: 5 realistic, 26 acceptable, 9 unrealistic (round 1: 2, 20, 18). No item looks like real personal data.

| Pack | Round 1 realism (R / A / U) | Round 2 realism (R / A / U) | Round 2 gold (C / D / W) |
|---|---|---|---|
| a-code | 0 / 6 / 4 | 1 / 6 / 3 | 10 / 0 / 0 |
| a-extract | 1 / 3 / 6 | 1 / 9 / 0 | 10 / 0 / 0 |
| b-code | 1 / 6 / 3 | 1 / 4 / 5 | 9 / 1 / 0 |
| b-extract | 0 / 5 / 5 | 2 / 7 / 1 | 10 / 0 / 0 |
| Total | 2 / 20 / 18 | 5 / 26 / 9 | 39 / 1 / 0 |

**Still open (known limits, not blocking the labs).** Channel wording sometimes does not match the renderer (a call note that says "Cust is writing"). A few amounts do not fit the story (a USD 181k estimate for a broken screen). Some template sentences are reused where they do not fit ("nobody at the branch could help" about a payment app). b-code is the weakest pack for realism. Synthetic scores will overstate accuracy, so every lab must report the `realistic` split beside them, and the planned 200-item expert gold set (PLAN section 8) remains the real test.

### a-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-code-train-0461 | settlement_break, adversarial | acceptable | correct | no | CPM-01 fits "no counterparty instruction", but "Cpty confirmed this is not ISIN changed after the merger, instruction uses the old one" is a garbled negation that reads almost like an affirmation of CAH-04. |
| a-code-train-0775 | mcc, ambiguous | acceptable | correct | no | 1750 follows the 83% doors and frames revenue; descriptor says "AT NOTREALTON" while Location says Fixture City, and the 55-character descriptor is far beyond a real descriptor length. |
| a-code-train-0899 | mcc, clean | acceptable | correct | no | 7535 Auto Paint Shops fits "vehicle respray"; an issuer call agent quoting the acquirer boarding file to a cardholder is unusual. |
| a-code-train-0256 | mcc, ambiguous | acceptable | correct | no | 5999 over 5964 is right with catalog at 32%; "specialty retail goods" is vague and "catalog orders accounts" is ungrammatical. |
| a-code-train-0516 | mcc, noisy | acceptable | correct | no | 5611 fits men's clothing; the 50-character descriptor would be truncated on a real statement line. |
| a-code-train-0577 | mcc, adversarial | unrealistic | correct | no | 5521 is right, but a cardholder call note at 04:21 explaining "The word in the name is historical. No lawn mowing and planting on site" is an injected distractor rebuttal no agent would write. |
| a-code-test-0248 | dispute, missing | realistic | correct | no | UNKNOWN is right since no reason is given; header labels it call_note but the text is a chat transcript. |
| a-code-train-0263 | mcc, noisy | acceptable | correct | no | 5713 Floor Covering fits carpets and rugs; letter doubling inside the year ("20026") and labels ("CLL", "aget") is mechanical rather than human typo noise. |
| a-code-train-0411 | dispute, noisy | unrealistic | correct | no | DSP-GS-04 Counterfeit goods fits "replica", but the letter names no merchant, amount, date or card, and backticks are not OCR noise. |
| a-code-train-0990 | dispute, clean | unrealistic | correct | no | DSP-ST-01 fits, but the letter says "the transaction below" with nothing below, and a missing transfer to savings is sent to the Card Disputes Team. |

### a-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-extract-test-0070 | settlement, noisy | acceptable | correct | no | All 13 fields match (amount normalised from ".5785.50"); "Message failed validation" with NMAT is odd since a validation failure is a rejection, and the item is XML though labelled ocr. |
| a-extract-train-0163 | dispute, missing | acceptable | correct | no | card_last4 UNKNOWN ("on file"), accepted and 187.06 correct; the merchant had already refunded three days before the call yet the caller still asks for a refund and does not mention it. |
| a-extract-train-0678 | settlement, ambiguous | acceptable | correct | no | SETT 2026-04-27 correctly beats ESET and amount 219198.00 is right; trade date 2026-04-26 is a Sunday. |
| a-extract-train-0235 | dispute, clean | acceptable | correct | no | All fields right including notice 2026-04-26 from "26/04/2026"; a Minnesota cardholder using DD/MM dates and "Yours faithfully" is inconsistent. |
| a-extract-train-0505 | dispute, missing | acceptable | correct | no | posting_date and merchant fields UNKNOWN are right; "the ATM at Fictor Savings Bank ATM" is a templated doubling. |
| a-extract-train-0107 | settlement, clean | realistic | correct | no | Every field matches the MT548 tags (SEME, RELA, DEAG, PSET, NMAT, 19A amount). |
| a-extract-test-0179 | dispute, clean | acceptable | correct | no | Fields correct; cardholder writes 10 days after the merchant's refund email without mentioning it. |
| a-extract-val-0017 | settlement, missing | acceptable | correct | no | Amount and currency UNKNOWN are right for a document with no SttlmAmt; header labels the XML as swift. |
| a-extract-train-0794 | dispute, missing | acceptable | correct | no | Fields correct; "I only gave my card details to hold the booking" is a travel template line reused for a furniture store. |
| a-extract-test-0047 | descriptor, clean | acceptable | correct | no | All fields right under the store-number and city-state rule for in_store; a dental lab with "STORE 180" selling to a cardholder is odd (labs bill dentists). |

### b-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-code-train-0178 | complaint_us, missing | realistic | correct | no | UNKNOWN is right; a thin "details to follow" call note is common. |
| b-code-val-0030 | complaint_us, clean | unrealistic | debatable | no | Earned wage advance handled at a branch, and the discovery, the call and the "nobody called back" complaint all fall on 2026-11-01; "took repayment before my payday" fits PL-017 (taken on the wrong day) as well as PL-024, so not clean. |
| b-code-train-0473 | complaint_us, noisy | acceptable | correct | no | CSA-003 fits an unauthorised automatic withdrawal from savings; OCR-style backticks and "O3" inside a typed web form are not plausible noise. |
| b-code-test-0186 | complaint_uk, adversarial | unrealistic | correct | no | EM-03 fits money stuck after closure of an app wallet, but the salutation is duplicated, a UK letter uses US date format with "Cheers", and the unanswered callback is the same day as the letter. |
| b-code-train-0145 | lob, noisy | acceptable | correct | no | Business interruption from an attack on an online retailer is Cyber; very terse. |
| b-code-train-0014 | peril, clean | unrealistic | correct | no | Vehicle theft is right, but "the car stolen ... the pickup truck affected" contradicts itself and USD 80,727.13 for a recovered pickup is high. |
| b-code-train-0689 | complaint_us, clean | unrealistic | correct | no | CC-002 fits both reporting issues, but a call note says "Cust is writing" and "Cust has attached screenshots". |
| b-code-train-0892 | peril, clean | unrealistic | correct | no | Accidental damage fits a toy through a screen, but a USD 181,246.94 estimate with "Items affected: the ground floor" is absurd. |
| b-code-test-0198 | complaint_us, noisy | acceptable | correct | no | MT-007 fits a removed app feature; "nobody at the branch could help" with a payment app is the same template line as b-code-val-0030. |
| b-code-train-0471 | peril, clean | acceptable | correct | no | Weight of snow fits the roof collapse; "Contents of unit 4 is the main item claimed" is stilted. |

### b-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-extract-train-0197 | submission, noisy | acceptable | correct | no | TIV 1700000.00 and paid 170875.03 recomputed correctly; a "small fire" paying 123,805.19 and a logistics firm with manufacturing and office sites only are odd. |
| b-extract-train-0407 | kyc_loan, noisy | acceptable | correct | no | All fields right; a council employee earning GBP 160,000 asking for a business start-up loan is unusual. |
| b-extract-train-0608 | complaint, ambiguous | acceptable | correct | no | Fields and exact evidence right, balance correctly excluded; GBP 1,849.53 at a streaming service is implausible. |
| b-extract-train-0629 | submission, clean | acceptable | correct | no | TIV UNKNOWN and paid 144674.00 are right; a cold storage company whose sites are mostly retail is inconsistent. |
| b-extract-train-0364 | kyc_loan, clean | realistic | correct | no | All fields right; "Wedding costs" correctly maps to other. |
| b-extract-train-0804 | complaint, adversarial | acceptable | correct | no | Gold follows the letter, but "I want the charge reversed" for a misapplied mortgage payment is incoherent and the enclosure cites account 6898 while the text names the previous account as 0364. |
| b-extract-train-0369 | kyc_loan, clean | realistic | correct | no | DOB 01/12/1972 read as 1972-01-12 relies on the US MM/DD convention, which the AZ address supports. |
| b-extract-train-0822 | fnol, adversarial | acceptable | correct | no | All 11 fields right; an email that says "Caller reports" and "Caller estimates" mixes channels. |
| b-extract-train-0137 | submission, ambiguous | unrealistic | correct | no | Sum 700000.00, paid 40405.38 and per-occurrence 5000000.00 are right, but a dental practice with retail occupancy, a "broken shop window" and a BOP at 5M/10M limits is not credible. |
| b-extract-train-0627 | complaint, ambiguous | acceptable | correct | no | Three issues with exact evidence and UNKNOWN amount are right; "reported me as 30 days late" on a debt already in collections is incoherent. |

### Patterns

- Channel and format mismatches: call notes that say "writing" and "attached screenshots" (b-code-train-0689), an email FNOL written as "Caller reports" (b-extract-train-0822), OCR noise inside a typed web form (b-code-train-0473), and header format labels that do not match the text (a-code-test-0248 chat as call_note, a-extract-val-0017 XML as swift, a-extract-test-0070 XML as ocr).
- Dispute letters with no transaction details, including one that points to "the transaction below" with nothing below (a-code-train-0411, a-code-train-0990).
- Amounts out of scale with the story: toy through a screen at USD 181k (b-code-train-0892), streaming at GBP 1,849 (b-extract-train-0608), recovered pickup at USD 80k (b-code-train-0014), "small fire" at USD 124k (b-extract-train-0197), BOP at 5M/10M (b-extract-train-0137).
- Template lines reused where they do not fit: "hold the booking" for furniture (a-extract-train-0794), "nobody at the branch could help" for EWA and a payment app (b-code-val-0030, b-code-test-0198), same-day "called and nobody called back" (b-code-val-0030, b-code-test-0186).
- Distractor rebuttals injected unnaturally or garbled: a-code-train-0577 ("The word in the name is historical"), a-code-train-0461 (negation reads as affirmation), a-code-train-0899 (acquirer file quoted on a cardholder call).
- Internal contradictions: car vs pickup (b-code-train-0014), descriptor city vs location (a-code-train-0775), dental practice as retail (b-extract-train-0137), cold storage as retail (b-extract-train-0629), Sunday trade date (a-extract-train-0678), US letter with DD/MM and UK sign-off (a-extract-train-0235), 30 days late on a collections debt (b-extract-train-0627), mismatched previous account numbers (b-extract-train-0804).

### Counts

- a-code: realism 1 realistic / 6 acceptable / 3 unrealistic; gold 10 correct / 0 debatable / 0 wrong.
- a-extract: realism 1 realistic / 9 acceptable / 0 unrealistic; gold 10 correct / 0 debatable / 0 wrong.
- b-code: realism 1 realistic / 4 acceptable / 5 unrealistic; gold 9 correct / 1 debatable / 0 wrong.
- b-extract: realism 2 realistic / 7 acceptable / 1 unrealistic; gold 10 correct / 0 debatable / 0 wrong.
- Total (40): realism 5 realistic / 26 acceptable / 9 unrealistic; gold 39 correct / 1 debatable / 0 wrong. Identity: 0 of 40 look like real personal data, card numbers or brands.

## Round 3: generator 0.3.0, first draw (commit 735e0f8 for Track B; Track A before its second pass)

**What changed after round 2.** Every pack module now has `check_item`, run by `python -m fsi_data.validate` on every row and sweep item, which fails the build on the round-2 patterns: amounts outside per-merchant, per-product, per-peril and per-line ranges; call-note wording in written documents and the reverse; US and UK date, currency and spelling mixing; trade and settlement dates that are not business days (`common.is_business_day`, US and UK holidays 2025 to 2027); vehicle and firm-type contradictions; "days late" on debts in collections; and exact-copy gold missing from the input. Track A also fixed the independent review's gold findings (F21, F24, F25, F27) and the lead reviewer's F18; Track B fixed F22, F23, F25 and F26.

**Method.** A fresh seeded draw (`python -m fsi_data.review_sample --round 3`), 10 items per pack, judged by a new reviewer agent with no part in writing the generators, on the same three questions as before.

**Result.** Gold: 39 correct, 1 debatable, 0 wrong. Realism: 1 realistic, 29 acceptable, 10 unrealistic. This misses the target of at most 4 unrealistic. The unrealistic items were new kinds of problem that `check_item` did not encode: a free-of-payment trade with a cash break, an effective settlement date after the email date, a duplicate charge with only one matching record row, a bond quantity in units, stitched merchant names with UK words, stitched two-issue complaints that contradict each other, a summer freeze loss, an out-of-scale personal loan and templated loss runs.

#### a-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-code-train-0860 | mcc, missing | acceptable | correct | no | UNKNOWN is right since nothing describes the business, though an onboarding application with no business description and a token-style DBA (TOK_Z0VCQRG97GYZ) would not pass KYB intake, and the 617 phone does not match the GA address. |
| a-code-train-0193 | mcc, adversarial | acceptable | correct | no | 6513 follows the "description wins" rule, but the DBA "Kitchen Appliances Rental Homes" reads as two business names stitched together. |
| a-code-val-0022 | mcc, clean | acceptable | correct | no | 5811 Caterers is right; the cue "offers food for functions" is the taxonomy cue pasted verbatim, which makes the call note stilted. |
| a-code-train-0861 | mcc, adversarial | unrealistic | correct | no | 7217 is right, but a Texas DBA "Testville Lettings Agency Upholstery Care & Co" mixes the UK term lettings into a US merchant and stitches two businesses together, and an applicant's own business description would never say "The name is misleading". |
| a-code-test-0042 | mcc, noisy | acceptable | correct | no | 5441 is right; the scan is flagged low quality but has no OCR errors beyond a line break, and "LTD" is an unusual suffix for an Ohio merchant. |
| a-code-train-0559 | mcc, noisy | acceptable | correct | no | 5977 Cosmetic Stores fits "makeup"; plausible cardholder call with typing errors, though routing a cardholder recognition query to MCC review is an odd workflow step. |
| a-code-train-0308 | mcc, noisy | acceptable | correct | no | 7623 fits refrigeration repairs; the "THE X AT <CITY>" name pattern is templated and the cue is again copied straight from the taxonomy. |
| a-code-train-0508 | mcc, missing | acceptable | correct | no | UNKNOWN is right for a marketplace order-number descriptor, though putting "Merchant name not supplied" in the business description field of an onboarding form that has an address and phone is a little contradictory. |
| a-code-train-0852 | mcc, clean | acceptable | correct | no | 5935 fits a salvage yard; a USD 44.19 purchase is in scale, but the website "offers scrap materials" is a pasted cue and "LTD" is odd for a North Carolina business. |
| a-code-test-0090 | settlement_break, noisy | unrealistic | debatable | no | The email reports a "money break" and a EUR 7,957,769.34 settlement amount on a trade marked "Type: FOP", but a free-of-payment instruction carries no cash leg, so a settlement amount mismatch (SBR-TDM-02) cannot occur as written. |

#### a-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-extract-train-0025 | dispute, noisy | acceptable | correct | no | All 12 fields match the text and rules, but the merchant reply says "your order" and "order was fulfilled" for a gym membership, and the distractor merchant QUILFEATHER AUTO REPAIR reuses the cardholder's surname. |
| a-extract-train-0557 | settlement, ambiguous | unrealistic | correct | no | Gold correctly takes SETT 25/09 over ESET, but an email dated 25/09/2026 cannot report an effective (actual) settlement date of 29/09/2026 in the future, and T+3 for UK shares is off the 2026 UK T+2 cycle. |
| a-extract-train-0280 | dispute, noisy | unrealistic | correct | no | Gold follows the rules, but the cardholder says both charges show the same merchant and amount while the record has only one Testwood charge (the other row is a different auto repair shop and amount), and a partial refund of USD 512.10 on a USD 686.14 duplicate makes no sense. |
| a-extract-train-0402 | settlement, ambiguous | acceptable | correct | no | All fields correct, including AcctSvcrTxId as sender reference and Dpstry as PSET; simplified sese.024 is plausible, though T+2 for a US trade in 2026 is off the US T+1 cycle. |
| a-extract-train-0125 | dispute, noisy | acceptable | correct | no | All fields correct, with merchant_response UNKNOWN because there is no merchant reply or statement that none came; the bank's own transaction table being lowercased and misspelled ("xn dt", "card tpe") is noise in the wrong place. |
| a-extract-train-0659 | settlement, missing | acceptable | correct | no | All fields correct, with amount and currency UNKNOWN for a free-of-payment status; the MT548 is a fair sketch but omits the mandatory 22F/22H indicators and has a truncated block 2. |
| a-extract-train-0399 | settlement, missing | unrealistic | correct | no | Fields match the text, but a bond quantity in "units" with a USD 7,397,280.00 amount implies a price of 168.12, which is out of scale, and 03/11/2026 can only be read as 11 March by inferring US format from the currency. |
| a-extract-train-0617 | descriptor, clean | acceptable | correct | no | All 10 fields correct, but a US card statement would not use the UK-style "20 Sep 2026" date, and the merchant name runs past the usual 25-character descriptor limit. |
| a-extract-train-0066 | dispute, clean | acceptable | correct | no | Fields correct (keeping "ATM" in capitals rather than strict "Atm" Title Case is reasonable but may trip exact-match scoring); "the ATM at Stubbington Savings Bank ATM" is stilted, and a three-day Saturday posting for an ATM debit is unusual. |
| a-extract-test-0014 | settlement, noisy | acceptable | correct | no | All fields correct, with NMAT mapped to unmatched; the custodian's reason "Wrong currency on our instruction" is written from the wrong perspective, and the noise is only whitespace. |

#### Counts

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 0 | 8 | 2 | 9 | 1 | 0 |
| a-extract | 0 | 7 | 3 | 10 | 0 | 0 |
| Total | 0 | 15 | 5 | 19 | 1 | 0 |

Identity: no item looks like real personal data, a real card number or a real firm (names are placeholder-style, phones use 555-01NN, ZIPs are 000NN, emails use example domains, BICs and ISINs use the non-country prefix ZZ, cards show last 4 only).

#### Patterns

- Taxonomy cue phrases are pasted verbatim into MCC narratives ("food for functions", "scrap materials", "refrigeration repairs", "nuts and confectionery", "property management fees"), so items read as templated and clean items can be solved by keyword lookup.
- Adversarial MCC distractors stitch two business names into one DBA and put analyst language into the applicant's own description field ("The name is misleading"), including the UK term "lettings agency" in a US merchant.
- Settlement side is drawn at random regardless of the break reason (generators/fsi_data/packs/a_code.py line 1004 picks DVP/RVP/FOP/DFP/RFP), so FOP trades can carry a settlement amount and a cash break, as in a-code-test-0090.
- Settlement cycles do not follow 2026 market conventions: a US trade at T+2 (0402) and UK shares at T+3 (0557), when the standard is T+1 in the US and T+2 in the UK.
- The ESET variant can put the effective settlement date after the message date (0557), which contradicts what ESET means.
- Dispute bundles have consistency gaps: the duplicate-charge story does not match the record (0280), partial refunds appear on full duplicates (0280), and one merchant reply template ("your order", "order was fulfilled") is reused for gyms and garages (0025, 0280).
- Distractor merchant names sometimes reuse the cardholder's surname (QUILFEATHER AUTO REPAIR for Pia Quillfeather, PLACEHOLT PET SUPPLY for Luca Placeholt), which suggests a shared name pool.
- Noise is injected into system-generated text (the bank's own transaction table, the merchant's own name in its reply) rather than only into human-typed text.
- Locale signals are mixed: "LTD" on Ohio and North Carolina merchants, UK-style "20 Sep 2026" on a US statement, and phone area codes that do not match the address state (617 for GA and OH, 702 for TX, 415 for OH).
- Slash dates with a day of 12 or less (03/11/2026 in 0399) depend on inferring US or UK format from the currency; the prompts give no rule for this.
- Bond quantities are given in "units" with amounts that imply prices out of scale for a bond (0399).

#### b-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-code-train-0163 | lob, noisy | acceptable | correct | no | Florist with $750,000 revenue and 7 staff fits a BOP well, but the text says "BOP for a low-hazard retail risk", which echoes the label definition and hands the answer over. |
| b-code-train-0517 | peril, noisy | acceptable | correct | no | Early-season hurricane roof loss is plausible, but a record already showing "Status: Open" that then asks to "open a claim" is slightly contradictory. |
| b-code-train-0799 | complaint_uk, ambiguous | acceptable | correct | no | Delay is correctly chosen as the cause to fix now, but "accepting" the loss of access while chasing the delay in restoring it reads oddly, and "Re: our joint current account" is odd in a web form field. |
| b-code-train-0755 | complaint_us, missing | acceptable | correct | no | A letter that says "see the enclosed letter for details" is a plausible cover letter, and UNKNOWN is right, but an ISO date on a US letter is a little unusual. |
| b-code-train-0946 | complaint_uk, missing | acceptable | correct | no | A vague "details to follow" email correctly gives UNKNOWN, but a customer copying an internal ops-queue address is unlikely. |
| b-code-train-0535 | complaint_us, ambiguous | unrealistic | correct | no | Internal contradiction: the customer says they never applied for the card yet complains the sign-up bonus was not credited, and the header date 10/05/2026 sits next to an ISO date in the body. |
| b-code-train-0383 | complaint_us, missing | acceptable | correct | no | UNKNOWN is right, and the 555-01xx phone is fictional, but "Details to follow" typed into a web form, with compensation requested, is stilted. |
| b-code-train-0826 | complaint_uk, noisy | acceptable | correct | no | Both causes are APP fraud via a UK bank transfer, so FPS-01 is right, but two different scams (solicitor impersonation and safe account) with one single amount look stitched together. |
| b-code-test-0192 | complaint_us, ambiguous | acceptable | correct | no | "Told the debt would never expire" is a false statement, so DC-004 fits, but a call note written in the second person ("your team", "needs you to fix") and "customer for 14 years" of a collector are stilted. |
| b-code-train-0450 | peril, noisy | unrealistic | correct | no | The tornado "destroying the barn" is "discovered" later and the only item affected is an "office fit-out", which is inconsistent, and the call-note channel has no call-note wording at all. |

#### b-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-extract-train-0874 | kyc_loan, clean | realistic | correct | no | A consistent US packet with a passport ID, $128,000 income and a $22,000 moving loan; every gold field matches the text. |
| b-extract-test-0224 | submission, missing | acceptable | correct | no | Paid total 5,561.16 + 0 + 127,657.02 = 133,218.18 checks out, and UNKNOWN for effective date and TIV is right, but a $116k professional liability claim from the current policy year already closed with zero reserve is unusual. |
| b-extract-train-0183 | kyc_loan, missing | unrealistic | correct | no | A $46,000 loan for "moving costs" on $65,000 income is out of scale for that purpose; the gold (US DOB 07/06 read as July 6, blank employer as UNKNOWN) is right. |
| b-extract-train-0325 | kyc_loan, clean | acceptable | correct | no | Gold is right (15/04/1971 and vehicle_purchase), but a UK applicant using a "National identity card" is uncommon, and £37,000 unsecured for a used car on £59,000 income is high. |
| b-extract-val-0059 | kyc_loan, clean | acceptable | correct | no | Gold is right, but a 25-year-old at a health provider earning $137,000 is a stretch, and the form mixes "$137,000.00" with "USD 8000.00". |
| b-extract-test-0020 | kyc_loan, clean | acceptable | correct | no | "DL" maps to drivers_license and business start-up maps to business correctly, but a system-printed form with mixed currency formats ("USD 55000.00" and "$10,000.00") looks templated. |
| b-extract-test-0057 | fnol, clean | unrealistic | correct | no | A frozen pipe bursting on June 14 in Colorado is out of season for a freeze loss, and the caller's "about $41,429.11" to the cent is stilted; every gold field, including the verbatim description, is right. |
| b-extract-train-0356 | submission, noisy | acceptable | correct | no | Paid total 9,103.13 and per-occurrence limit 1,000,000.00 are right, but a "broken shop window" at a dental practice and 11 claims in 5 years are a bit odd. |
| b-extract-train-0061 | kyc_loan, adversarial | acceptable | correct | no | Co-applicant details are correctly ignored and state_id is right, but adding a co-applicant to a $3,000 debt consolidation loan on $101,000 income is unusual. |
| b-extract-test-0273 | submission, noisy | unrealistic | correct | no | Paid total 140,132.00 is right, but exactly 3 cyber claims every year for 4 years ($140k paid) at an 82-employee plastics firm is a frequency no cyber underwriter would treat as normal, and the pattern looks templated. |

#### Counts

- b-code: realistic 0 / acceptable 8 / unrealistic 2; gold correct 10 / debatable 0 / wrong 0.
- b-extract: realistic 1 / acceptable 6 / unrealistic 3; gold correct 10 / debatable 0 / wrong 0.
- Identity: no item looks like real personal data, a real card number or a real firm (fictional 555-01xx and 07700 900xxx numbers, 000xx ZIPs, ZZ99 postcode, example.* domains).

#### Patterns

- Gold quality is strong: all 20 labels and extractions check out, including recomputed loss-run totals and US vs UK date parsing.
- Coherence between sentences is the main weakness: stitched two-issue complaints contradict each other (0535, 0799), and a peril loss names an item that does not match the damaged structure (0450).
- Seasonality and scale are not tied to the peril or the purpose: a freeze loss in June (0057), a $46k moving loan (0183), and cyber claim frequency of 3 a year (0273).
- Submission loss runs use a uniform claim count per year (0273) and close every claim with zero reserve even in the current year (0224, 0356).
- KYC forms mix currency formats inside one system-printed form ("USD 46000.00" next to "65,000.00 USD"), which a real form would not do.
- Channel wording still leaks: call notes in the second person (0192), a "call_note" peril item with no call-note wording (0450), and customers copying an internal ops-queue address on emails (0946, 0535).
- Label leakage in lob items: "BOP for a low-hazard retail risk" repeats the label definition (0163).
- Amounts given "about" but to the cent (0057) still read as generated.

**Second pass.** Each of those patterns was then fixed in the generators (commits 0c14d4f and the commit that adds this section): free-of-payment trades never carry a cash break or amount; T+1 for US and T+2 for UK and EU settlement, with the effective date never after the message date; duplicate-charge records show two identical rows and refunds equal the duplicate; bonds settle in face amount priced 90 to 110; reply templates follow goods or services merchants; distractor merchants never reuse the cardholder's surname; no UK words or LTD on US merchants; noise only on human-typed text; two-issue complaints never pair "never applied" with an account-holder complaint; one date style per complaint; third-person call notes; no internal addresses on customer emails; no label names pasted into the text; and the b-extract fixes (loan size by purpose and income, seasonal perils, varied loss runs with open current-year reserves, one money format per packet).

## Round 3b: generator 0.3.0 after the second pass, fresh draw (commit 4c572ae)

**Method.** A new seeded draw (`python -m fsi_data.review_sample --round 4`), so no item repeats round 3, judged by two new reviewer agents (one per track) on the same three questions. `python -m fsi_data.validate --determinism` passed on this build, with `check_item` reporting 0 problems on every row and sweep item.

**Result.** Gold: 36 correct, 4 debatable, 0 wrong. Realism: 8 realistic, 20 acceptable, 12 unrealistic. **The F6 target (at most 4 of 40 unrealistic) is not met.** The second pass removed every pattern named in round 3, and no reviewer found any of them again, but each fresh draw finds new kinds of incoherence. `check_item` catches only the rules it encodes, so a hand-written rule list cannot keep up with template combinations.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 3 | 3 | 4 | 8 | 2 | 0 |
| a-extract | 1 | 7 | 2 | 9 | 1 | 0 |
| b-code | 2 | 5 | 3 | 9 | 1 | 0 |
| b-extract | 2 | 5 | 3 | 10 | 0 | 0 |
| Total | 8 | 20 | 12 | 36 | 4 | 0 |

#### a-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-code-train-0304 | mcc, adversarial | unrealistic | debatable | no | A raw_line carrying a sentence that the cardholder "expected cigars from the name" makes no sense (the cardholder knows what they bought), and 5964 rests on one receipt rather than the merchant's actual business. |
| a-code-train-0368 | settlement_break, ambiguous | acceptable | correct | no | EUR trade 10-27 Tue to ISD 10-29 Thu is a valid T+2, cash cap cleared and late euro funding fits SBR-CSH-03, though an Asset Servicing signatory writing to Treasury is a slightly odd routing. |
| a-code-val-0072 | dispute, noisy | acceptable | correct | no | Late-applied card payment maps cleanly to DSP-RC-04, typos are plausible noise, and the "Refund request" subject is generic but fine. |
| a-code-train-0774 | mcc, adversarial | unrealistic | debatable | no | An "Emergency Response" group onboarding as an airline with a contrived "we do not offer patient transfer" denial and a 702 phone on a PA address is odd, and a ticket seller that is not a carrier would usually be 4722 rather than 4511. |
| a-code-train-0569 | dispute, ambiguous | acceptable | correct | no | Paid by bank transfer then charged on the card is DSP-AP-02, but the quoted resolved issue reads like a taxonomy label rather than customer language. |
| a-code-train-0911 | mcc, clean | realistic | correct | no | Ambulance transport via a payfac with a USD 2,320 average ticket is plausible and 4119 is right. |
| a-code-train-0192 | dispute, missing | realistic | correct | no | A one-line complaint with no reason or transaction correctly yields UNKNOWN. |
| a-code-train-0225 | dispute, ambiguous | unrealistic | correct | no | The caller says "Good morning" on a call logged at 20:43, which contradicts the timestamp, although hacked online banking plus an outbound transfer does fit DSP-FR-04. |
| a-code-train-0465 | settlement_break, clean | realistic | correct | no | Fri 06-26 to Mon 06-29 is a valid T+1, and "not enough position to deliver" on a DFP is SBR-SEC-01. |
| a-code-train-0352 | dispute, clean | unrealistic | correct | no | The narrative complains about a missing direct deposit and ATM withdrawal but the cited transaction is an outgoing wire, which is also outside Reg E, so the evidence contradicts the complaint even though the code matches the narrative. |

#### a-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-extract-train-0002 | descriptor, ambiguous | acceptable | correct | no | Head office address is correctly kept out of city, state and country under the descriptor-only rule, and the phone is copied in the required format. |
| a-extract-test-0132 | settlement, clean | acceptable | correct | no | Columbus Day trade date to Tue T+1 is valid for US equity, all fields match, though the counterparty sits in the DEAG role while the reason reads as our own pending receipt. |
| a-extract-train-0786 | dispute, clean | realistic | correct | no | Clean debit card-not-present claim with the record row matching narrative and every field extracted correctly. |
| a-extract-train-0315 | dispute, adversarial | acceptable | correct | no | Fields are right and the Pseudon distractor is handled, but "delivery long passed" and "not updated in weeks" only 14 days after purchase and statement dates of 07/14 then 08-22 on a debit card stretch plausibility. |
| a-extract-train-0122 | settlement, noisy | acceptable | correct | no | GBP Mon 03-09 to Wed 03-11 is a valid T+2 and NMAT with an identifier mismatch is coherent, though a faxed MT548 is a contrived source. |
| a-extract-test-0236 | settlement, clean | acceptable | correct | no | GBP Thu 06-25 to Mon 06-29 is a valid T+2 with a face amount priced near 108.6, and all fields are correct. |
| a-extract-train-0195 | descriptor, clean | unrealistic | correct | no | A matchmaking service (MCC 7273) with a chain-style "STORE 6933" and an in-store channel is not how such a merchant would appear, although the parse follows the rules. |
| a-extract-train-0552 | settlement, clean | unrealistic | debatable | no | "Rejected for syntax error" under SETT//PENF is contradictory, since a syntax rejection would be IPRC//REJT and never reach pending failing, so the gold status "failed" is forced by the doc rather than the real state. |
| a-extract-train-0820 | dispute, ambiguous | acceptable | correct | no | Gold correctly takes 16.52 from the record over the narrative 26.52, but a merchant reply to the cardholder that Cc's the bank's ops queue is odd. |
| a-extract-val-0003 | descriptor, noisy | acceptable | correct | no | OCR spacing is plausible, aggregator and store parsing follow the rules, and the phone is normalised to the required NNN-555-01NN form. |

#### b-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-code-test-0152 | lob, noisy | acceptable | correct | no | Jeweler's stock on display and in transit is a classic jeweler's block (inland marine) risk, though the note is thin and templated. |
| b-code-train-0744 | lob, ambiguous | realistic | correct | no | Fleet of 12 box trucks for a parcel carrier is commercial auto, and the BOP distractor is a believable underwriting referral detail. |
| b-code-test-0206 | peril, ambiguous | unrealistic | debatable | no | Stitched causation: a wire-fraud supplier payment cannot "lead to" graffiti, and saying graffiti caused most of a $228,911.34 claim contradicts the stated payment loss, so the primary-cause gold is arguable. |
| b-code-train-0594 | lob, clean | acceptable | correct | no | Accounting firm seeking data-theft liability is cyber, but the referral is a bare one-line template. |
| b-code-train-0792 | complaint_us, ambiguous | acceptable | correct | no | Fraud alert issue maps to PL-027 by name, though "won't recognize their identity theft alert" only loosely fits the definition (loan approved despite an alert) and "their" is odd for one caller. |
| b-code-val-0031 | complaint_us, clean | acceptable | correct | no | Prepaid account closure complaint fits PP-003; "I have the paperwork to show it" is a templated phrase that fits a closure problem poorly. |
| b-code-train-0722 | complaint_us, clean | acceptable | correct | no | Overdraft switched on for a prepaid card fits PP-006, but "Stub Close" and "sort this out" give a UK flavour to a US letter. |
| b-code-train-0951 | peril, ambiguous | unrealistic | correct | no | A sprinkler line freezing over the weekend in July is a wrong-season peril, and a call note from the insured reporting adjuster findings mixes channel voices. |
| b-code-test-0055 | complaint_us, adversarial | realistic | correct | no | Rejects the mis-recorded annual-fee issue in favour of the misapplied payment and autopay amount, both payment problems under CC-008. |
| b-code-train-0366 | peril, ambiguous | unrealistic | correct | no | A street phone robbery cannot be "resulting damage" from a shed theft, and a $23,636.71 cash box kept in an unlocked shed is out of scale. |

#### b-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-extract-train-0838 | fnol, adversarial | unrealistic | correct | no | $4,900 for a single phone taken in a street robbery is out of scale for the item, and the robbery gives the insured's home as the loss location with no police report; field extraction correctly ignores the agent phone, claim reference and prior loss. |
| b-extract-train-0406 | fnol, clean | acceptable | correct | no | HVAC failure on an HO policy is usually a wear-and-tear exclusion but still a plausible FNOL; page_ref p1 matches the date-of-loss page per the task definition. |
| b-extract-train-0891 | complaint, clean | realistic | correct | no | Clean unauthorized card charge complaint; amount, date and verbatim evidence all match. |
| b-extract-test-0027 | kyc_loan, clean | acceptable | correct | no | UK packet is coherent, but a salaried employee seeking £33,000 for business start-up costs is something many UK personal-loan lenders exclude. |
| b-extract-test-0184 | complaint, clean | realistic | correct | no | Written Reg Z billing-error dispute within 60 days; all fields and the verbatim evidence check out. |
| b-extract-train-0500 | complaint, ambiguous | acceptable | correct | no | Gold uses the letter date per the task definition, though a UK DISP handler would log receipt from the 2026-05-21 call; the GBP 2641.89 statement total is correctly ignored. |
| b-extract-train-0176 | submission, ambiguous | unrealistic | correct | no | A commercial property submission requesting $1M per occurrence / $2M aggregate is liability limit wording against a $10.41M TIV schedule; TIV sum (10,410,000) and paid total (148,087.88) recompute correctly. |
| b-extract-train-0731 | submission, ambiguous | acceptable | correct | no | Lawyers PL usually uses per-claim (not per-occurrence) wording, and $1M/$2M is low for a 98-person firm; paid total and largest loss of 167,642.83 recompute correctly. |
| b-extract-train-0297 | fnol, noisy | acceptable | correct | no | Fuse box fire with $35,000 contents loss is plausible for a renter on an HO-prefixed (HO-4) policy; the typos are realistic noise and the 808 callback for a CO address repeats a pattern seen across items. |
| b-extract-test-0255 | submission, clean | unrealistic | correct | no | A "design error claim" does not fit an accounting firm (an architect/engineer claim type); paid total and largest loss of 150,378.26 and the 2 locations recompute correctly. |

### Patterns still open

- Cue sentences that do not fit the channel or speaker: a statement line that says the cardholder "expected cigars from the name" (a-code-train-0304), "Good morning" on a call logged at 20:43 (a-code-train-0225), and an insured who reports the adjuster's site findings on a call (b-code-train-0951).
- Label and scenario mismatches inside one item: a direct deposit and ATM complaint that cites an outgoing wire (a-code-train-0352), a matchmaking service with a chain store number (a-extract-train-0195), and an emergency response group onboarded as an airline (a-code-train-0774).
- Peril stories that combine incompatible cues: a fraudulent wire with graffiti (b-code-test-0206), a street phone robbery described as theft from a shed (b-code-train-0366), and a July sprinkler freeze in the peril coder (the season rule is in b-extract only).
- Amount and limit scale: USD 4,900 for one phone (b-extract-train-0838), liability-style per-occurrence limits on a property submission (b-extract-train-0176), and a design-error claim at an accounting firm (b-extract-test-0255).
- Status semantics: a syntax rejection reported under a pending-failing status (a-extract-train-0552). The settlement status list has no "rejected" value.

### Status after round 3

Gold is sound: 0 wrong labels in 80 reviewed items across rounds 3 and 3b. Realism is still short of the target. The next step is to cap the number of cue sentences that can be combined per item, tie each cue to the channel and speaker that can say it, and re-run a fresh 40-item draw. The frozen test sets are not yet frozen: they will change again when the generators change, so downstream labs should not hash them until F6 closes.

## Round 5: generator 0.4.0, fresh draw (commit 83a5072)

**Changes before this round.** Each round 3b pattern was fixed in its pack generator, with new `check_item` rules that FAIL on violation: store numbers and channels that fit the merchant type, status reasons that fit the status family, counterparty role from the break direction, no time-of-day greetings and call times in staffed hours, misleading-name cues only on caller notes, peril cues grouped by setting and season, per-item value ranges, limits worded per line, claim types that fit the trade, and phone area codes that match the state. The Reg Z statement clock now applies only to the billing-error procedure (F65).

**Method.** A new seeded draw (`python -m fsi_data.review_sample --round 5`; round 3b used `--round 4`), so no item repeats an earlier round. Four new reviewer agents, one per pack, none of which wrote the generators, judged the same three questions. `python -m fsi_data.validate --determinism` passed on this build, and 13 unit tests pass.

**Result.** Gold: 37 correct, 3 debatable, 0 wrong. Realism: 5 realistic, 26 acceptable, 9 unrealistic. **The F6 target (at most 4 of 40 unrealistic) is still not met.** None of the round 3b patterns recurred.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 1 | 6 | 3 | 9 | 1 | 0 |
| a-extract | 2 | 6 | 2 | 10 | 0 | 0 |
| b-code | 2 | 7 | 1 | 9 | 1 | 0 |
| b-extract | 0 | 7 | 3 | 9 | 1 | 0 |
| Total | 5 | 26 | 9 | 37 | 3 | 0 |

#### a-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-code-test-0201 | mcc, noisy | acceptable | correct | no | "Sports equipment" maps cleanly to 5941, but a marketplace e-commerce sub-merchant carries a store number and a terminal ID, which is templated. |
| a-code-test-0095 | dispute, clean | unrealistic | debatable | no | Two FR-03 cues are joined so the customer says "I was at home" and "I was abroad" in one sentence, "in-store purchases" is plural against one charge, and the card staying with the cardholder is never stated, so FR-02 is open. |
| a-code-train-0778 | dispute, missing | realistic | correct | no | A vague "please look at the charge" email with no transaction or complaint is typical, so UNKNOWN is right. |
| a-code-train-0508 | mcc, missing | unrealistic | correct | no | The Business description field holds a remark about the merchant name, and an application with no name or business type would be sent back at intake; UNKNOWN is right. |
| a-code-train-0701 | mcc, noisy | acceptable | correct | no | Pay-at-pump fuel is 5542, but the trading name repeats the category cue and the noise is one doubled letter. |
| a-code-train-0433 | mcc, adversarial | unrealistic | correct | no | A golf course trading as "FIXTURESON'S ARCADE SUPPLIES INC" is a name no such business would have; it exists only to plant the 7993 distractor. |
| a-code-train-0685 | settlement_break, noisy | acceptable | correct | no | The STA-04 cue is pasted word for word; Tue 18 Aug to Thu 20 Aug is a correct T+2 for a GBP trade, but "Trade below" points the wrong way. |
| a-code-train-0558 | dispute, noisy | acceptable | correct | no | Counterfeit sneakers is clearly GS-04, but two cue strings are joined with a grammar seam ("and sold me a knock-off"). |
| a-code-train-0307 | mcc, noisy | acceptable | correct | no | 4812 is right for a phone retailer, but a small shop behind a payfac prefix carries a chain-style store number and an average ticket to the cent. |
| a-code-test-0004 | mcc, clean | acceptable | correct | no | The 5969 cue is pasted in ("the business is online and mail offers"), where an agent would say what the merchant sells. |

#### a-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| a-extract-train-0274 | descriptor, noisy | acceptable | correct | no | A USD 20 ATM withdrawal under 6011 is plausible and every field follows the rules, but "#2879" on an ATM line reads as a terminal ID, not a store number. |
| a-extract-train-0363 | settlement, noisy | acceptable | correct | no | RECE with a DEAG counterparty failing to deliver, T+1 and the price all fit, but the MT548 code PENF appears inside sese.024-style XML. |
| a-extract-train-0565 | settlement, adversarial | acceptable | correct | no | Underfunded cash on a receive-against-payment fits PENF, the bond face amount and T+1 fit, and the PrvsTxId distractor is ignored correctly. |
| a-extract-test-0099 | settlement, clean | acceptable | correct | no | DELI with REAG, NMAT with a consideration difference, a bond at FAMT and T+1 are coherent; the MT548 omits the safekeeping account. |
| a-extract-train-0163 | dispute, missing | acceptable | correct | no | notice_date UNKNOWN is right, but a call note header saying "(date not recorded)" is odd because telephony systems stamp every call. |
| a-extract-train-0786 | dispute, clean | acceptable | correct | no | Every field matches and the dates fit, but the caller's long first-person quote is reused almost word for word from 0163. |
| a-extract-train-0650 | dispute, noisy | realistic | correct | no | A book order that never arrived, with a letter about four weeks later, is a believable bundle; merchant_response UNKNOWN is right. |
| a-extract-val-0024 | dispute, clean | unrealistic | correct | no | The merchant email confirms a full refund on Feb 9, yet the Feb 26 letter neither mentions it nor says the credit is missing, and the record has no credit row. |
| a-extract-train-0144 | dispute, noisy | realistic | correct | no | A wrong model and size with a screenshot and no merchant reply is a typical case, and the posting date after Presidents Day fits. |
| a-extract-train-0254 | descriptor, clean | unrealistic | correct | no | TST* is a restaurant point-of-sale payfac prefix, so pairing it with a dry goods merchant (5131) is a mismatch; the parse follows the rules. |

#### b-code

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-code-train-0114 | complaint_us, clean | acceptable | correct | no | The CR-006 cue is used almost word for word, the writer switches from "me" to "our", and "sort this out" is British on a US form. |
| b-code-train-0632 | peril, missing | realistic | correct | no | A broker holding notice with no cause is a normal first notification, so UNKNOWN is right. |
| b-code-train-0595 | peril, clean | acceptable | debatable | no | "A collision at the traffic circle" never names a second vehicle, so a single-vehicle code is open; the estimate to the cent reads as a template slot. |
| b-code-train-0777 | complaint_uk, missing | acceptable | correct | no | A posted letter that only says "details to follow" is plausible but unusual; UNKNOWN is right. |
| b-code-train-0730 | lob, missing | acceptable | correct | no | A warehouse renewal with no schedule names no cover, so UNKNOWN is right, though a one-line note is tagged as a form. |
| b-code-train-0823 | complaint_us, ambiguous | unrealistic | correct | no | Two pasted cues are settled by "Only the first one needs action from you", though the payment problem is still open, so no real cardholder would drop it. |
| b-code-train-0167 | peril, clean | acceptable | correct | no | A t-bone at an intersection is clearly VEH-02, but "Getting t-boned at the intersection on 2026-07-07" is a gerund cue in a template. |
| b-code-train-0835 | lob, clean | acceptable | correct | no | Cyber fits an online retailer seeking interruption cover, but the cue is the taxonomy wording word for word. |
| b-code-train-0943 | peril, clean | acceptable | correct | no | A furnace fire in March fits the season, but USD 154,600 quoted at first notice for a basement-only loss is precise and high. |
| b-code-train-0106 | complaint_us, missing | realistic | correct | no | A short "got cut off, call me back" email with a reference number is very typical; UNKNOWN is right. |

#### b-extract

| Item | Subtask, difficulty | Realism | Gold | Identity | Note |
|---|---|---|---|---|---|
| b-extract-test-0196 | submission, noisy | unrealistic | correct | no | An architects firm with Distribution and Warehouse occupancies on a cyber submission; totals and the per-claim limit recompute correctly. |
| b-extract-val-0093 | kyc_loan, noisy | acceptable | correct | no | A "[fax copy]" UK packet is dated for 2026 and the noise is very light; the driving licence and "other" purpose mappings are right. |
| b-extract-train-0150 | complaint, clean | unrealistic | correct | no | "A late fee" with USD 257.97 disputed and "these fees" is out of scale and inconsistent; the gold fields match the text. |
| b-extract-train-0591 | submission, ambiguous | acceptable | debatable | no | Paid losses recompute to 18,550.02, but gold largest_single_loss takes the broker's 5,627.93 while the loss run has larger incurred claims, and the rule does not say paid or incurred. |
| b-extract-train-0254 | fnol, clean | acceptable | correct | no | A January frozen pipe in Illinois fits the season, but page markers inside a homeowner's email and USD 52,000 for a split pipe are odd. |
| b-extract-train-0276 | fnol, noisy | acceptable | correct | no | A rear-end collision with no injuries rarely reaches USD 21,000, and the description reads like a template fragment. |
| b-extract-train-0701 | complaint, ambiguous | unrealistic | correct | no | A payoff request pending for 9 weeks asks for "apply my payment correctly", and the disputed amount is never explained. |
| b-extract-train-0148 | kyc_loan, adversarial | acceptable | correct | no | A joint application gives no relationship between the applicants, and the co-applicant distractor is weak; the US date reading is right. |
| b-extract-test-0118 | fnol, noisy | acceptable | correct | no | An agent's third-person call note says "our street", which is the caller's voice. |
| b-extract-train-0425 | complaint, noisy | acceptable | correct | no | Plausible but thin, and every complaint opens with the same "(account ending NNNN). Specifically," template. |

Identity: no item looks like real personal data, a real card number or a real firm. The a-code reviewer noted that 555-01NN numbers under toll-free prefixes (800, 877) are not in the reserved fictional range, so they could be real numbers.

#### Patterns

- Taxonomy cue phrases are still pasted in word for word, with grammar seams where two are joined (a-code 0095, 0558; b-code 0114, 0167, 0835). This also lets string matching recover some clean gold, which inflates accuracy.
- Template slots are filled without checking that they fit together: an issue and a remedy that do not match (b-extract 0701), a fee amount out of scale (0150), occupancies that do not fit the trade (0196), a payfac prefix on the wrong merchant type (a-extract 0254), and a merchant refund the cardholder never mentions (0024).
- Ambiguity is sometimes settled by an instruction to the reader ("Only the first one needs action from you", b-code 0823) rather than a natural cue.
- Channel artifacts still leak: page markers in emails, a call note in the caller's voice, "(date not recorded)" on a stamped call, MT548 codes inside ISO 20022 XML.
- One debatable gold needs a clearer rule: largest_single_loss when the broker's figure disagrees with the loss run (b-extract 0591).

## Round 6: second pass on the round 5 patterns, fresh draw (commit 727c598)

**Changes before this round.** Each round 5 pattern was fixed in its generator: no clashing cue pairs or comma splices, a blank description on missing MCC forms, state area codes instead of toll-free numbers, no store numbers on aggregator sub-merchants, TST only on eating places, letters that address a confirmed refund, natural settlement of two-issue complaints, collision cues that name the other vehicle, rounded caller estimates, loss runs that agree with the broker's largest loss (new `check_item` rule), office occupancies for professional firms, fee amounts in scale, and remedies that follow the issue. Some round 5 notes were not fixed in this pass: MT548 codes inside sese.024 XML, first-person quotes in call notes, page markers in emails, and some high FNOL estimates.

**Method.** A new seeded draw (`python -m fsi_data.review_sample --round 6`), judged by four new reviewer agents, one per pack. `python -m fsi_data.validate --determinism` passed on this build, and 13 unit tests pass.

**Result.** Gold: 36 correct, 4 debatable, 0 wrong. Realism: 2 realistic, 26 acceptable, 12 unrealistic. **The F6 target is not met, and the count went up from round 5.** None of the round 5 patterns that were fixed came back.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 0 | 7 | 3 | 10 | 0 | 0 |
| a-extract | 2 | 6 | 2 | 8 | 2 | 0 |
| b-code | 0 | 4 | 6 | 8 | 2 | 0 |
| b-extract | 0 | 9 | 1 | 10 | 0 | 0 |
| Total | 2 | 26 | 12 | 36 | 4 | 0 |

#### Unrealistic and debatable items

| Item | Subtask, difficulty | Realism | Gold | Note |
|---|---|---|---|---|
| a-code-test-0117 | dispute, adversarial | unrealistic | correct | A distractor case dated September 2025 has a 2026 case reference, because `common.case_ref` always writes 2026. |
| a-code-train-0930 | mcc, ambiguous | unrealistic | correct | A USD 28 average ticket does not fit TV and audio repair, and air conditioning repair as an add-on at a "GADGET FIX" shop is odd. |
| a-code-train-0646 | mcc, clean | unrealistic | correct | TST* (a restaurant point-of-sale prefix) on an optometrist, with a USD 2,170.77 chip charge for eye care. |
| a-extract-train-0319 | dispute, adversarial | acceptable | debatable | The excluded merchant is not in the record, and an undated "last call" with a case reference makes notice_date arguable under the earliest-contact rule. |
| a-extract-test-0039 | dispute, adversarial | unrealistic | debatable | A mailed letter contains an email reply quote, and the same undated "last call" line makes notice_date arguable. |
| a-extract-train-0833 | settlement, ambiguous | unrealistic | correct | MACH (matched) is paired with an ISIN mismatch on one side, which would leave the trade unmatched. |
| b-code-test-0242 | lob, clean | unrealistic | correct | Revenue and headcount about 6 times too high for a 900-acre grain farm. |
| b-code-train-0583 | complaint_us, ambiguous | unrealistic | correct | A broken splice ("there was the agent hung up on me"), an opening about a money transfer that neither problem is, and a hang-up that is "still not fixed". |
| b-code-train-0221 | complaint_uk, ambiguous | unrealistic | debatable | A handler's call note in the customer's voice, and an undisclosed exclusion that many firms would log as a sales complaint. |
| b-code-val-0094 | peril, ambiguous | unrealistic | debatable | A factory owner cannot mistake a grid outage at their own plant for a supplier outage, and the first-event rule and the cue point to different codes. |
| b-code-train-0252 | lob, clean | unrealistic | correct | A USD 100 homeowners deductible and one combined limit for dwelling and liability. |
| b-code-val-0005 | peril, clean | unrealistic | correct | Subsidence pinned to one date like a quake, with a claim for contents rather than the building. |
| b-extract-train-0500 | complaint, ambiguous | unrealistic | correct | A payment "not applied for 3 weeks" in an email sent 9 days after the payment. |

The other 27 items were judged acceptable (25; the 26th acceptable item, a-extract-train-0319, is in the table above) or realistic (2, both a-extract: an ATM no-cash dispute and a US T+1 MT548), with correct gold. Identity: no item looks like real personal data, a real card number or a real firm.

#### Patterns

- Taxonomy cue phrases still appear word for word in most items (9 of 10 in a-code and in b-code), so clean items can be solved by string matching and the noisy and ambiguous labels add little real difficulty.
- Context fields are drawn without regard to the line, peril or business: farm revenue and staff, homeowners deductibles, merchant prefixes, ticket sizes, descriptor lengths beyond network field limits, and loss-run maturity.
- One two-issue complaint script is reused for every channel, so handler notes read in the customer's voice and letters carry email quotes.
- Two debatable golds share one cause: the adversarial "case reference quoted on my last call" line implies an undated earlier contact, which conflicts with the earliest-contact rule for notice_date.

### Status after round 6

Gold stays sound: 0 wrong labels in 160 reviewed items across rounds 3, 3b, 5 and 6. Realism has not converged: 12, 9 and 12 unrealistic of 40 on the last three fresh draws. Every fixed pattern stayed fixed, but each fresh draw and each new reviewer finds new combinations, and reviewers differ in strictness (b-code was 1 of 10 in round 5 and 6 of 10 in round 6). Template rules alone are unlikely to reach at most 4 of 40 soon. The options, for the lead to decide, are in the T2 bus question. The frozen test sets are still not frozen.

## Disposition: packs frozen at generator 0.4.1

The lead chose to freeze the packs rather than run more template passes or add a paraphrase pass now. The reasons: the at-most-4-of-40 target came from the review finding, not from PLAN (the W4 done criteria are a passing validator, sizes that match section 8 and reviewed samples); PLAN already makes the 20 realistic stand-ins the realism control; gold was wrong in 0 of 160 reviewed items; and three template passes did not converge. A gpt-oss-120b paraphrase pass was set aside for now because it needs a Managed Compute deployment and a cost estimate, and it would delay the test hashes that downstream labs need.

Generator 0.4.1 also caps a property loss limit at the total insured value on small schedules (a later review found one alternative seed that broke this). The default-seed split files did not change, so the frozen test hashes in `data/README.md` are the same bytes as at commit `7a31b48`. The templated-text limitation, with these measured rates, is now in `data/README.md` and in every pack README. Optional v2: a paraphrase of train and validation only, versioned separately, which never changes the frozen test sets.

## Round 7: round-2 training data, generator 0.5.0, fresh draw (task T77)

**What changed.** Round 2 adds new train (2,400) and validation (200) splits per pack in `packs/<pack>/round2/`, built by `fsi_data/round2.py` on top of the frozen 0.4.1 generators. It adds a style layer (case-system wrappers, forwarded mail, footers, stamps, separators, re-wrapping, light OCR noise, quoted unrelated replies), more UNKNOWN and adversarial items (mix 30/25/15/15/15), and a verified gpt-oss-120b paraphrase of 1,319 train and 112 validation items. Gold labels still come from code. The round-1 files and the frozen test hashes did not change. See "Round-2 training data" in `data/README.md`.

**Method.** A fresh seeded draw of 10 round-2 train items per pack (`python -m fsi_data.review_sample --round2-data`, written to `packs/review_sample_round2.md`). Four new reviewer agents, one per pack, saw only the item text, the gold label and the pack's system prompts. They did not see the generator code, the style metadata or which items were paraphrased (4 of the 40 were). `python -m fsi_data.round2 validate --determinism` passed on this build (`packs/VALIDATION-ROUND2.md`), the W1 harness checks (`validate_jsonl`, `validate_split_isolation` against round-1 train, validation, test and realistic) found 0 errors and 0 overlaps, and 21 generator unit tests pass.

**Result.** Gold: 34 correct, 6 debatable, 0 wrong. Realism: 6 realistic, 25 acceptable, 9 unrealistic. **The target of at most 4 unrealistic items out of 40 is not met.** The count is within the range of the last three round-1 reviews (12, 9 and 12).

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 1 | 6 | 3 | 9 | 1 | 0 |
| a-extract | 1 | 8 | 1 | 8 | 2 | 0 |
| b-code | 1 | 6 | 3 | 8 | 2 | 0 |
| b-extract | 3 | 5 | 2 | 9 | 1 | 0 |
| Total | 6 | 25 | 9 | 34 | 6 | 0 |

#### Unrealistic and debatable items

| Item | Subtask, difficulty | Realism | Gold | Note |
|---|---|---|---|---|
| a-code-r2train-2078 | settlement_break, adversarial | unrealistic | correct | The negated decoy restates a label in quotes ("cause is not 'depository rejected the format'"), and a counterparty cannot confirm a rejection at our own depository. |
| a-code-r2train-0056 | mcc, adversarial | unrealistic | correct | A mangled trading name and the fill-in frame "we do not offer X. What we do: Y." |
| a-code-r2train-1290 | mcc, adversarial | unrealistic | correct | The same "we do not offer X. What we do: Y." frame, and a USD 273 average ticket is low for a masonry contractor. |
| a-code-r2train-1560 | mcc, adversarial | acceptable | debatable | The text says what one purchase was, not what the merchant does, so the "description wins" rule has no description to apply. |
| a-extract-r2train-0864 | settlement, ambiguous | unrealistic | correct | A matched trade with a cancel-and-rebook break reads as unmatched, and the quoted header "On an earlier date, the service team wrote:" is not a mail-client header. |
| a-extract-r2train-0555 | descriptor, ambiguous | acceptable | debatable | With only a head office address, the prompt does not say whether location is that address or UNKNOWN. |
| a-extract-r2train-1985 | dispute, ambiguous | acceptable | debatable | A confirmed refund that never posted fits refund_not_credited as well as not_received, and the prompt has no rule between them. |
| b-code-r2train-1483 | lob, adversarial | unrealistic | correct | A dental practice with a declined crop submission, and broken fragments ("Policy summary."). |
| b-code-r2train-0749 | peril, ambiguous | unrealistic | correct | No one would mistake a red-light collision for a dashboard fire, and the note mixes the caller's and the adjuster's voice. |
| b-code-r2train-0025 | complaint_us, noisy | unrealistic | correct | A typo in a system field label ("Whaat happened"), agent shorthand in the customer's own form, and a fee refund demand with no fee. |
| b-code-r2train-0639 | complaint_us, ambiguous | acceptable | debatable | The text never says the line of credit was approved, so two other codes fit about as well. |
| b-code-r2train-2061 | complaint_us, clean | acceptable | debatable | Two live issues share one request, and a wrong amount could also sit under false statements. |
| b-extract-r2train-0213 | fnol, missing | unrealistic | correct | A short customer email split across three page markers, a fragment as the description, and a quoted auto-reply on a new claim. |
| b-extract-r2train-0217 | submission, adversarial | unrealistic | correct | A commercial auto submission with no vehicle schedule, signed off with "do not reply - not monitored" and a quoted password-reset message. |
| b-extract-r2train-1938 | complaint, clean | acceptable | debatable | A stated complaint about phone menus (poor service) is not in the gold issues list. |

The other 25 items were judged realistic (6) or acceptable (19) with correct gold. Identity: no item looks like real personal data, a real card number or a real firm.

#### Patterns

- **New in round 2, from the style layer:** the quoted tail "On an earlier date, the service team wrote:" appeared in 5 of the 40 items, often with content that does not fit the sender (a password reset inside a broker submission). The "do not reply - not monitored" footer was added to a broker's email. Page markers split short emails. These are fixable in `round2.py` and should be fixed before training: real mail-client reply headers, quoted content that fits the queue, and footers that fit the sender.
- **Carried over from round 1, inside the pack templates:** adversarial items name and negate the decoy in near-label wording ("we do not offer X. What we do: Y", "cause is not '...'"), stock sentences repeat across items, the writer's voice does not fit the channel (first person in adjuster notes, "cust" in customer forms), typos land in system field labels, and context does not always fit the line of business (a dentist with a crop submission, a commercial auto submission with no vehicles).
- **Prompt gaps behind the debatable golds:** a head office as the only address, refund_not_credited versus not_received, and a secondary complaint issue left untagged. These need explicit rules in the system prompts. The prompts are shared with the frozen test sets, so changing them is a lead decision.
- **Paraphrases:** 4 of the 40 were paraphrased; the reviewers flagged none of them as unrealistic, but 4 items are too few to measure the paraphrase effect.

### Status after round 7

The round-2 splits validate, are deterministic by seed and are committed with hashes. Gold stays sound: 0 wrong in 200 reviewed items across rounds 3, 3b, 5, 6 and 7. The realism target is not met (9 of 40). The next pass should fix the three style-layer patterns above, raise the paraphrase share, and move the adversarial decoys away from near-label wording, then take a fresh 40-item draw.

## Round 8: interim generator 0.6.0 build, fresh draw (task T77)

**What changed after round 7.** The fixes for the three style-layer patterns of round 7 and for the review findings on T77 (F381 to F385): the style layer draws from its own seeded stream per item; quoted earlier threads use real mail-client reply headers (Gmail, Outlook and Apple Mail forms, dated the year before the email), come from a team that fits the sender, carry no number, and are drawn at the same rate for every difficulty; email footers fit the sender (a phone signature for a consumer, a disclaimer for a firm), and the "do not reply" footer is gone; an external-sender banner sits above the body; short emails cut by `[page N]` markers are drawn again; OCR noise in the code packs leaves every label cue alone; more items are sent for a paraphrase in the extraction packs; and a cached paraphrase is used only when Azure Resource Manager confirmed that the deployment serves gpt-oss-120b.

**Method.** A fresh seeded draw of 10 round-2 train items per pack (`python -m fsi_data.review_sample --round2-data --round 8`). Four new reviewer agents, one per pack, saw only the item text, the gold label and the pack's system prompts, and were told to judge as strictly as a model-risk reviewer. They did not see the generator code, the style metadata or which items were paraphrased.

**Result.** Gold: 38 correct, 2 debatable, 0 wrong. Realism: 3 realistic, 16 acceptable, 21 unrealistic. **The target of at most 4 is not met, and the count rose from 9 in round 7.** These reviewers were stricter than those of round 7: they counted stock phrasing, placeholder-looking tokens and difficulty labels that do not match the text, which earlier rounds mostly accepted.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 0 | 3 | 7 | 10 | 0 | 0 |
| a-extract | 2 | 4 | 4 | 10 | 0 | 0 |
| b-code | 0 | 2 | 8 | 9 | 1 | 0 |
| b-extract | 1 | 7 | 2 | 9 | 1 | 0 |
| Total | 3 | 16 | 21 | 38 | 2 | 0 |

**Style-layer causes (in 5 of the 21 items, most of them beside a template cause), all fixed before the committed build:**

- OCR noise on emails, system tables and a commercial auto submission labelled clean (a-extract-r2train-1812, b-extract-r2train-0304). Light OCR noise now goes only on scanned paper (letters, forms and OCR renderers).
- An earlier thread quoted under a merchant's reply inside a dispute packet (a-extract-r2train-1254). The quoted thread now goes only on an email with a single message.
- Forwarded header lines re-wrapped at about 40 characters (b-code-r2train-1712). Re-wrapping now uses 60 to 80 characters and never touches header lines.
- `> ` bullets in a paper letter, which read as an email quote (b-code-r2val-0037). That bullet style is gone.

**Template causes, carried over from the frozen 0.4.1 generators (the other 16 items, and part of the 5 above):** typos inside system field labels on noisy items ("Cllaim:", "Sumitted ="), taxonomy wording in a customer's or merchant's voice ("miscellaneous apparel", "direct marketing purchases"), `TOK_` test tokens as merchant descriptors, call notes that copy a caller's words in email style, an MT548 ticket that says "synthetic training sample", stock sentences and decoys pasted word for word across items, a commercial auto submission with a property schedule, crop insurance that starts in June, invalid ZIP codes such as 00064, and page markers forced onto short FNOL forms. These sit inside the pack generators that also made the frozen test sets.

**Debatable gold:** b-code-r2train-1712 (a card that will not activate fits PP-001 as well as PP-003) and b-extract-r2train-0845 (the product "old credit card debt in collections" keeps modifiers that "credit card debt" would drop). None is wrong.

**Identity:** no item looks like real personal data, a real card number or a real firm. Two reviewers noted that "Stubbington" is a real UK place name used in a made-up firm name, and one noted that "QPAY" matches real payment brands in some markets.

## Round 9: committed generator 0.6.0 build, fresh draw (task T77)

**What changed after round 8.** The five style-layer causes of round 8 were fixed (scan noise only on scanned paper, quoted threads only on single-message emails, re-wrapping at 60 to 80 characters that skips header lines, no `> ` bullets), a styled item whose unstyled fallback also fails `check_item` is drawn again, and accepted paraphrases are balanced so UNKNOWN and known gold are paraphrased at the same rate. `python -m fsi_data.round2 validate --determinism` passes on all four packs (`packs/VALIDATION-ROUND2.md`), including the new style-balance check. The W1 harness checks (`validate_jsonl`, and `validate_split_isolation` against round-1 train, validation, frozen test and realistic) found 0 errors and 0 overlaps. All 30 generator unit tests pass.

**Method.** As in round 8, with a fresh draw (`python -m fsi_data.review_sample --round2-data --round 9`, in `packs/review_sample_round2.md`) and four new blind reviewer agents told to judge as strictly as a model-risk reviewer.

**Result.** Gold: 39 correct, 1 debatable, 0 wrong. Realism: 3 realistic, 24 acceptable, 13 unrealistic. **The target of at most 4 is not met.**

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 0 | 7 | 3 | 10 | 0 | 0 |
| a-extract | 0 | 7 | 3 | 9 | 1 | 0 |
| b-code | 1 | 4 | 5 | 10 | 0 | 0 |
| b-extract | 2 | 6 | 2 | 10 | 0 | 0 |
| Total | 3 | 24 | 13 | 39 | 1 | 0 |

#### Unrealistic and debatable items

| Item | Subtask, difficulty | Realism | Gold | Cause | Note |
|---|---|---|---|---|---|
| a-code-r2train-1306 | dispute, noisy | unrealistic | correct | template | A mailed letter whose only fact is a fragment ("In short: roommate took my card from the drawer.") and an amount written "489.75 USD". |
| a-code-r2train-0665 | mcc, noisy | unrealistic | correct | template | A 40-character descriptor with the restaurant prefix TST* on a software developer. |
| a-code-r2train-1737 | dispute, clean | unrealistic | correct | template | The cardholder uses the bank's category wording ("counterfeit card used, original in my possession"). |
| a-extract-r2train-0427 | descriptor, clean | unrealistic | correct | template | One descriptor packs a name, RECURRING, a URL, a phone, a city and a state into about 110 characters. |
| a-extract-r2train-2301 | dispute, clean | unrealistic | correct | template | The "Caller said" block is a word-for-word written-style quote, not an agent's paraphrase. |
| a-extract-r2train-1434 | descriptor, adversarial | unrealistic | debatable | template | An overpacked descriptor and an implausible interest charge; the Title Case rule turns the acronym "IT" into "It" in the gold. |
| b-code-r2train-1019 | complaint_us, clean | unrealistic | correct | template | A loan that "was denied" is later "stuck in the verification stage" and called "my payday loan". |
| b-code-r2train-1279 | peril, ambiguous | unrealistic | correct | template | No insured mistakes a sewer backup for a roof leak; "the cause above was confirmed later" is a template seam. |
| b-code-r2train-1872 | peril, ambiguous | unrealistic | correct | template | No caller confuses being t-boned with an engine fire; "now says it was the above" is not how a handler writes. |
| b-code-r2train-1891 | complaint_uk, ambiguous | unrealistic | correct | template | The firm's agent calls the firm "they", and the "Two things have gone wrong" block is reused. |
| b-code-r2train-0625 | complaint_uk, ambiguous | unrealistic | correct | template | A broken fragment ("Second, there was the overdraft fees keep piling up") in the same reused block. |
| b-extract-r2train-1102 | submission, clean | unrealistic | correct | style layer | Dot-leader key separators (" .... ") in a broker's email, even inside the external-sender banner. |
| b-extract-r2train-1008 | fnol, clean | unrealistic | correct | style layer and template | Upper-case, tab-separated labels in an insured's own email, beside call-centre shorthand from the template. |

The other 27 items were judged realistic (3) or acceptable (24) with correct gold. Identity: no item looks like real personal data, a real card number or a real firm. Reviewers noted that "FAKENHAM-LOWE'S" contains the styling of a real US retailer's name and that "Testwood Engineering Ltd" could match a real small UK company by chance; both names come from the frozen name pools.

#### Patterns

- **Style layer (2 of 13):** the key and value separator op also ran on emails, where dot leaders and upper-case tab-separated labels do not occur. The fix is to limit it to forms and call notes and to skip banner and header lines. Minor notes on acceptable items: a forwarded Outlook block keeps the original `Date:` line where Outlook shows `Sent:`, and the generic "-- exported from ticketing tool --" wrapper names no system.
- **Pack templates (11 of 13, and part of 1 more):** the ambiguous peril and complaint templates add a ruled-out cause that no one would confuse ("t-boned" taken for an engine fire, a sewer backup for a roof leak) with stock seams ("now says it was the above", "Two things have gone wrong. First... Second..."); call notes quote callers word for word in written style; cardholders use the bank's category wording; descriptors are longer and fuller than network fields allow. These templates also made the frozen test sets.
- **Debatable gold:** the descriptor Title Case rule turns an acronym ("IT") into "It". This is a system-prompt rule shared with the frozen test sets.
- **Paraphrases:** the reviewers flagged no paraphrased item as unrealistic in rounds 7 to 9.

### Status after round 9

The round-2 splits validate, are deterministic by seed, pass the style-balance check and are committed with hashes. Gold stays sound: 0 wrong in 280 reviewed items across rounds 3 to 9. The realism target is not met: 9, 21 and 13 unrealistic in rounds 7, 8 and 9, with reviewer strictness varying between rounds. In round 9, 11 of the 13 unrealistic items come from the frozen 0.4.1 pack templates and 2 from one style op. Bringing the count to at most 4 would need template rewrites in the pack generators (ambiguous peril and complaint scripts, call-note voice, descriptor lengths) for the round-2 splits only, or a larger paraphrase share. F381 asked for a lead decision between those and accepting the measured rate. The lead decided on Q35; see "Lead decision and revised criterion" under round 10.

**After round 9 (fix without a fresh draw).** The two style-layer causes in round 9 were fixed in the next commit: the key and value separator op now runs only on forms and call notes, never on emails or letters, and the forwarded-mail head "-----Original Message-----" (an Outlook reply form whose `Sent:` line the item does not have) is gone. Items with those ops were rebuilt and their paraphrases topped up (J632, J633). `round2 validate --determinism` passes on the rebuilt splits (style balance max z 2.9) and all 30 generator unit tests pass. No fresh 40-item draw was taken after this change, so round 9 remains the latest measured rate.

**Correction to the round 9 method.** The W1 harness check reported above for round 9 read `validate_jsonl` results as a dictionary, so it counted 0 errors without reading the report; the split-isolation part was read correctly. Re-run on the rebuilt splits: `validate_jsonl` gives valid, 0 errors, 0 warnings, 0 duplicate rows and 0 duplicate prompts for every round-2 train and validation file, and `validate_split_isolation` against round-1 train, validation, frozen test and realistic finds 0 overlaps.

## Round 10: build C (about half of the prose paraphrased), fresh draw (task T77)

### Lead decision and revised criterion

After round 9 the lead decided on Q35 (11 December 2026): keep the committed build for round-2 training (build A, `packs/<pack>/round2/`), then raise the paraphrase share to about half of the prose items in train and validation only (option C), and take one more blind 40-item draw as a measurement, not a gate. The lead did not choose to rewrite the pack templates for round 2 only (option B). The revised done criterion is: **at most 4 of 40 unrealistic items caused by round-2 code or the style layer**. Template-origin items are counted separately and documented in the data card as a known limitation shared with the frozen test sets.

**What changed.** Build C (`packs/<pack>/round2-c/`) has the same 2,400 train and 200 validation base items as build A, with the same style layer and gold labels. Only the paraphrase share differs. Build C picks a share of the prose items (email, letter, call note, chat) by the same seeded rolls as build A, so its picks include every build A pick: a-code 53%, b-code 58%, b-extract 70% and a-extract 100%. When the first output fails a check, it sends a second attempt. It reads build A's cache plus its own (`round2-c/paraphrase-cache.jsonl`, 1,949 new outputs from jobs J638 and J639, 0 errors, all with `provenance: verified` and `endpoint_bound: checked-before-calls`). Build A did not change: its files rebuild byte-identical, and it has no outstanding candidates.

| Pack | Train prose items | Paraphrased, build A | Paraphrased, build C | Accepted on a second attempt, before balancing | Validation, build C |
|---|---|---|---|---|---|
| a-code | 1,256 | 464 (36.9%) | 650 (51.8%) | 4 | 48 of 98 (49.0%) |
| a-extract | 989 | 318 (32.2%) | 433 (43.8%) | 102 | 31 of 80 (38.8%) |
| b-code | 1,321 | 456 (34.5%) | 651 (49.3%) | 29 | 38 of 104 (36.5%) |
| b-extract | 1,697 | 466 (27.5%) | 751 (44.3%) | 85 | 60 of 139 (43.2%) |
| Total | 5,263 | 1,704 (32.4%) | 2,485 (47.2%) | 220 | 177 of 421 (42.0%) |

a-extract stays below half because its `check_item` rules reject most failed outputs even on a second attempt (318 of its 440 train rejections). The balancing step that keeps UNKNOWN and known gold at the same paraphrase rate returned 155 train and 15 validation paraphrases to their code-rendered text (116 of the train ones in a-extract).

**Checks.** `python -m fsi_data.round2 validate --variant c --determinism` passes on all four packs (`packs/VALIDATION-ROUND2-C.md`; style balance max z 3.2 against a limit of 4, on the a-extract paraphrase). Job J640 ran the W1 harness checks: `validate_jsonl` found 0 issues, 0 duplicate rows and 0 duplicate prompts in every build C file. `validate_split_isolation` against round-1 train, validation, frozen test and realistic found 0 overlaps. The 32 round-1 frozen files are byte-identical to the freeze commit `36f2a24`, and builds A and C both rebuild to identical hashes. All 32 generator unit tests pass.

**Method.** As in rounds 8 and 9: a fresh seeded draw of 10 build C items per pack (`python -m fsi_data.review_sample --round2-data --variant c --round 10`, in `packs/review_sample_round2.md`), and four new reviewer agents, one per pack, told to judge as strictly as a model-risk reviewer. They saw only the item text, the subtask, renderer and difficulty names, the gold label and the pack's system prompts. They did not see the generator code, the style metadata or which items were paraphrased. Causes were assigned afterwards from the item metadata and, for the paraphrased item, from its code-rendered original. 6 of the 40 drawn items were paraphrased. That is below the build's 25.9% of all train items, but the draw is seeded and was not re-drawn.

**Result.** Gold: 37 correct, 3 debatable, 0 wrong. Realism: 1 realistic, 30 acceptable, 9 unrealistic.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 0 | 7 | 3 | 10 | 0 | 0 |
| a-extract | 0 | 8 | 2 | 8 | 2 | 0 |
| b-code | 1 | 7 | 2 | 10 | 0 | 0 |
| b-extract | 0 | 8 | 2 | 9 | 1 | 0 |
| Total | 1 | 30 | 9 | 37 | 3 | 0 |

#### Unrealistic and debatable items

An item counts against round-2 code when any reason the reviewer gave names a style-layer feature, even beside a template cause.

| Item | Subtask, difficulty | Realism | Gold | Cause | Note |
|---|---|---|---|---|---|
| a-code-r2ctrain-0945 | mcc, adversarial | unrealistic | correct | template | "We bought the business and kept its old name, but we no longer offer private investigation", with SECURITY SERVICES left as the descriptor. |
| a-code-r2ctrain-2001 | dispute, clean | unrealistic | correct | template | An overdraft fee of $38.52 (fee schedules use flat amounts), called "a payment" by the customer. Paraphrased, but both points are in the code-rendered original, which the paraphrase had to keep. |
| a-code-r2ctrain-1790 | mcc, adversarial | unrealistic | correct | template and style layer | A store-numbered DBA, and the decoy frame "we do not offer hand tools and hardware. What we do: plants and seeds." (template). The case wrapper files a merchant onboarding form under "Queue: Card servicing" (style layer). |
| a-extract-r2ctrain-0729 | descriptor, missing | unrealistic | correct | template and style layer | A 37-character merchant name with no truncation and an appended MEMBERSHIP (template). The reviewer also noted a ticketing-export wrapper around a form (style layer). |
| a-extract-r2ctrain-0033 | settlement, noisy | unrealistic | debatable | template | Four doubled-letter typos in about 90 words, a lowercase 7-character BIC in the signature, and a typo inside the date ("15 apr 20226") that the gold reads as 2026-04-15. |
| a-extract-r2ctrain-0683 | dispute, clean | acceptable | debatable | template | The letter shares sentences word for word with another drawn letter. A refund the merchant agreed that never posted fits refund_not_credited at least as well as the gold's wrong_amount; the prompt has no rule between them (seen in round 7). |
| b-code-r2cval-0051 | complaint_us, noisy | unrealistic | correct | template | Two greetings, a balance after closing beside a card never activated, "Pls ... put it right" in a formal letter, and no noise on an item labelled noisy. |
| b-code-r2ctrain-0190 | lob, adversarial | unrealistic | correct | template and style layer | First-person "the home we own" in an underwriting renewal summary, and a pasted declined travel quote (template). The case wrapper marks a routine renewal "Priority: P1" (style layer). |
| b-extract-r2ctrain-1584 | complaint, missing | unrealistic | correct | template and style layer | A misapplied payment called a charge to be reversed (template). The quoted earlier thread is an online-banking password notice under a mail sent to the complaints address (style layer). |
| b-extract-r2ctrain-1313 | fnol, noisy | unrealistic | correct | template | Typos inside fixed web-form labels ("FRST NTICE OF LOSS", "Injuuries:"). |
| b-extract-r2ctrain-0728 | complaint, missing | acceptable | debatable | template | The product "old credit card debt in collections" is long against the prompt's "short"; seen before in round 8. |

The other 29 items were judged realistic (1) or acceptable (28) with correct gold. Identity: no item looks like real personal data, a real card number or a real firm. Reviewers noted again that "Fakenham-Lowe" joins a real UK town with a name close to a US retailer, and that "PP-ZZ*" resembles a real payment prefix; both come from the frozen name pools.

#### Cause breakdown, rounds 7 to 10

| Round | Build | Unrealistic | With a style-layer or other round-2 cause | Template only | Paraphrased items drawn | Paraphrased items judged unrealistic |
|---|---|---|---|---|---|---|
| 7 | 0.5.0 | 9 | 3 (all also had a template cause) | 6 | 4 | 0 |
| 8 | interim 0.6.0 | 21 | 5 (most also had a template cause) | 16 | not recorded | 0 |
| 9 | 0.6.0, build A | 13 | 2 (one also had a template cause) | 11 | 4 | 0 |
| 10 | 0.6.0, build C | 9 | 4 (all also had a template cause; none from the style layer alone) | 5 | 6 | 1 (template cause, kept from the original) |

No unrealistic item in any round was caused by a paraphrase.

#### Patterns

- **Style layer (4 of 9, each beside a template cause):** the case wrapper's queue and priority do not always fit the document. An MCC onboarding form sits under "Card servicing", and a routine renewal is P1. A ticketing wrapper sits around a form. A quoted earlier thread comes from a mailbox the reply is not addressed to. These are small fixes in `round2.py`, but any change to the style layer changes build A, which round-2 training already uses. They are recorded here for a later build and not fixed in round 2.
- **Pack templates (all 9):** adversarial decoy frames ("we do not offer X. What we do: Y", "kept the old name"), injected typos on fixed labels and inside dates, voice that does not fit the channel, and overlong descriptors. These are the round 9 patterns. They also made the frozen test sets.
- **Paraphrase share:** the reviewers flagged 1 of 6 paraphrased items, for wording and an amount that were already in the code-rendered text. The count fell from 13 in round 9 to 9 here, and template-only items fell from 11 to 5. Reviewer strictness varied between rounds (9, 21 and 13 in rounds 7 to 9), and only 6 of the 40 items were paraphrased. So this draw does not show that option C cut the template-origin count.

### Status after round 10

Against the revised criterion, 4 of 40 unrealistic items have a round-2 cause, at the limit of 4, so the criterion is met. Each of the 4 also has a template cause, and none comes from the style layer alone. Template-origin items (9 of 40 in round 10, 12 of 40 in round 9, counting every item with a template cause) remain a known limitation, shared with the frozen test sets, and are documented in `data/README.md`. Gold stays sound: 0 wrong in 320 reviewed items across rounds 3 to 10. Builds A and C both validate, are deterministic by seed and are committed with hashes. Following the lead's instruction, no further draw was taken.

## Round 11: round-3 packets, generator 1.0.0, first draw (task T82)

**What was built.** Generator 1.0.0 (`data/generators/fsi_data/round3/`) builds the round-3 packets in ROUND3-SPEC.md (internal build note omitted): multi-document packets with `=== Document k of n ===` headers, grounded `{value, source_document}` gold, `consistency` lists, nested transaction, timeline, issue, location, loss and owner lists, and multi-label code lists. Gold is computed by code. Rules outputs (Reg E and Reg Z deadlines, owners at 25% or more, document age, income mismatch) are kept in item meta and never in an extractor target; the build refuses them. Each pack has 2,400 training and 300 validation packets (commit 5d37607), with 0 validation problems (schema, grounding, gold checks, noise and layout balance) and identical digests on a second build from seed 20261210. No paraphrase was used. Generator 1.0 never opened sealed-v2 or sealed-v3 items.

**Method.** `python -m fsi_data.round3.review_sample` drew 10 items per pack from the round-3 train and validation splits (`packs/review_sample_round3.md`). Two new blind reviewer agents, told to judge as strictly as a model-risk reviewer, each took two packs. Their full tables are in [realism-review-a.md](../evidence/round3/realism-review-a.md) and [realism-review-b.md](../evidence/round3/realism-review-b.md).

**Result.** Gold: 28 correct, 6 debatable, 6 wrong. Realism: 1 realistic, 11 acceptable, 28 unrealistic. **The target of at most 4 unrealistic is not met.** The arithmetic held everywhere the reviewers checked it (schedule totals, loss-run summaries, pay-stub year-to-date figures, estimate totals); the failures are in the prose and the business facts around the numbers.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 0 | 6 | 4 | 8 | 1 | 1 |
| a-extract | 1 | 4 | 5 | 6 | 3 | 1 |
| b-code | 0 | 1 | 9 | 7 | 1 | 2 |
| b-extract | 0 | 0 | 10 | 7 | 1 | 2 |
| Total | 1 | 11 | 28 | 28 | 6 | 6 |

#### Patterns

- **Stitched customer prose (disputes, complaints):** channel sentences pasted into fraud claims ("I ordered it online" for a charge the cardholder never made), one damage or non-delivery paragraph repeated for each merchant, stock complaint sentences repeated within a letter, and impossible product phrasing ("I hold a online bank transfer", a home loan with a card number).
- **Timelines:** chat messages earlier than the session start, contacts before the problem was first noticed, an account opened after its own statement transactions, a forward wrapper dated before the document it forwards.
- **Business facts not tied to the customer:** premiums far too low for the limits, auto policy prefixes on property policies, crime losses on property loss runs, occupancies that contradict the insured's business, repair estimates unrelated to the peril, an average ticket below the cheapest product, cash reasons on free-of-payment settlements.
- **KYC statements:** overdrafts and spending far above deposits, payroll deposits that match no pay stub, one employer with two addresses and two employee IDs.
- **Gold (6 wrong):** a Germany-only MCC for a US travel agency, complaint codes for products the packet never describes (mortgage, e-money, a home loan coded as a personal loan), a refund the cardholder reported left UNKNOWN, an employer left UNKNOWN although the pay stubs name it, and location rows sorted by number instead of schedule order.

#### Measured complexity against the spec

Exact o200k_harmony tokens from `scripts/measure_round3.py` (the functions of `scripts/measure_complexity.py`, round-3 splits only), training split; validation is within a few percent ([complexity.md](../evidence/round3/complexity.md)).

| Use case | Documents per case (target) | Tokens median (target) | Tokens p90 (target) | Other measures (target) |
|---|---|---|---|---|
| Card disputes | 4.4, max 6 (3 to 6) | 1,542 (1,500) | 2,315 (3,000) | UNKNOWN leaf share 10.5% (8 to 15%); code multi-label 31% train, 25% validation (25 to 35%); 18 of 36 dispute categories used |
| Descriptors | 1 (single line, kept) | 45 (unchanged format) | 102 | UNKNOWN leaf share 33% (round 1: 32%) |
| MCC onboarding | 2.8, max 3 (2 to 3) | 541 (500) | 756 (900) | 266 distinct MCCs; mixed-business 12% (10 to 15%) |
| Settlement | 5.3, max 10 (instruction, 2 to 6 advices, chat) | 1,405 (1,200) | 2,148 (2,500) | partial 22% (20 to 30%); multi-reason 29% (30%); break-code multi-label 29% train, 36% validation (25 to 35%); 43 of 43 codes |
| Complaints | 3.7, max 5 (2 to 5) | 864 (900) | 1,549 (1,800) | multi-issue 74% (60 to 75%), 2.3 issues per case (2 to 3); US codes 121 of 121, UK 40 of 40 |
| FNOL | 3.3, max 4 (2 to 4) | 790 (700) | 1,078 (1,400) | |
| KYC and loan | 6.8, max 8 (4 to 8) | 2,474 (2,000) | 3,596 (4,000) | UNKNOWN leaf share 3.4%, 5.2% counting value fields only (5 to 12%) |
| Submissions | 4.6, max 5 (3 to 5) | 2,647 (2,500) | 3,623 (5,000) | location rows median 16 (5 to 40); loss rows median 7 (0 to 30); lines multi-label 42% (30 to 50%) but 7 of 16 lines used; peril multi-label 88% |

Documents per case and median tokens meet the targets. Every p90 is short of its target, submissions most (held near 3,600 so the largest case with its output stays inside the 12,000-token budget). Label coverage is short for dispute categories (18 of 36) and lines of business (7 of 16). The KYC UNKNOWN share is below the target range.

### Status after round 11

Generator 1.0.0 meets the structural acceptance checks (format, schemas, grounding, rules separation, balance, determinism, sizes) but fails the realism review. The round-3 splits in commit 5d37607 must not be used for training. A realism fix pass on every module is in progress (task T82), followed by a rebuild, a fresh 40-item draw and the base measurement on the rebuilt validation split. The code-pack contracts will also change to the specification author's published shapes (Q44), so the code packs will be rebuilt in any case. The untuned base on the 1.0.0 validation split (jobs J788 and J789) is recorded as a pipeline test of that build, not as the acceptance measurement.

## Round 12: round-3 packets, generator 1.1.0, fresh draw (task T82)

**What was built.** Generator 1.1.0 (commit 488a5f6) rebuilt all four packs on 12 December: 2,400 training and 300 validation packets per pack, 0 validation problems per pack (schema, grounding, gold checks, noise and layout balance). `--determinism` built each pack twice more in memory, and every train and validation digest matched the written manifest (train/val, first 8 hex digits: a-code `b361956e`/`ed3a4a8d`, a-extract `64b13bed`/`5d708d65`, b-code `11ef1a43`/`c50c44d8`, b-extract `00a6dfe6`/`4cb4ee75`). No paraphrase was used. Because the realism review below fails, the 1.1.0 splits are **not committed** and must not be used for training. The committed round-3 splits are still the 1.0.0 build (5d37607), which round 11 failed.

**Method.** `review_sample --draw 2` drew a fresh 10 items per pack (draw 1 was the round-11 sample). Each pack is seeded on its own, so `--pack` gives the same items as a full draw. Three new blind reviewer agents took the a-packs, b-code and b-extract. They were told to judge as strictly as a model-risk reviewer and not to open the generator code, the earlier reviews or any sealed folder. The samples are `packs/review_sample_round3_draw2_{a,b-code,b-extract}.md`. The full tables are in [realism-review-c.md](../evidence/round3/realism-review-c.md), [realism-review-d.md](../evidence/round3/realism-review-d.md) and [realism-review-e.md](../evidence/round3/realism-review-e.md).

**Result.** Gold: 36 correct, 3 debatable, 1 wrong. Realism: 5 realistic, 22 acceptable, 13 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is not met.** It is a large improvement on round 11 (28 unrealistic, 6 wrong). The b-code pack has 1 unrealistic item and no wrong gold. The reviewers found the arithmetic, ordering, timeline sorting, duplicate and cancelled-reference handling and UNKNOWN handling right in every item. The card-dispute prose and the settlement lifecycle are now the main failures.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 2 | 6 | 9 | 1 | 0 |
| a-extract | 2 | 4 | 4 | 8 | 1 | 1 |
| b-code | 0 | 9 | 1 | 10 | 0 | 0 |
| b-extract | 1 | 7 | 2 | 9 | 1 | 0 |
| Total | 5 | 22 | 13 | 36 | 3 | 1 |

#### Patterns

- **Dispute contacts from a sentence bank (template):** one claim sentence repeated for several merchants, or four times in one call note ("is not what the listing described: it is a different model"). Lines that do not fit the claim ("I have also changed my online banking password" on overcharges, "Nobody turned up" for tickets and a hotel, "only noticed on my statement" for an event the customer would have known about). Defect phrases that do not fit the item (headphones with a cracked screen). Items a-code-r3train-0534, a-code-r3val-0040, a-extract-r3train-2292, a-extract-r3val-0132, a-extract-r3val-0246.
- **Merchant replies:** one stock "processed in line with the terms you accepted at checkout" sentence beside a full refund and for in-person purchases, and refund offers unrelated to the disputed difference (a-code-r3val-0040).
- **Settlement lifecycle (contradiction):** pre-matching reasons (security not on static data, no SSI held) in a pending advice after the instruction was accepted and matched (a-code-r3train-1071, a-code-r3train-2041). A system cancel (CANS) of a live instruction 81 minutes after the first unmatched advice (a-extract-r3train-0009). Our own cancel and re-send returned as CANS instead of CANI.
- **MCC onboarding (template):** the same catalogue intro and the same customer reviews with the same initials in unrelated merchants, a catalogue line that copies the application description, and an LLC with ownership type "Corporation" and a DBA ending in INC (a-code-r3train-0606, a-code-r3train-1332).
- **Complaint letters (acceptable, recurring):** stock lines ("When I raised this, your staff said", "Because of this I had to") that sometimes contradict the product (a debit card "paid on time", rent delayed by an address error on a buildings policy), and ISO dates in UK customer letters (b-code-r3val-0145, b-code-r3train-0685).
- **Submissions (acceptable, recurring):** one broker correction email reused across items, a "two shifts, five days a week" bullet for restaurants, a vacant-location remark with no vacant row, and multi-storey fire-resistive offices valued under USD 300,000.
- **Submissions and KYC (contradiction):** a GL-only request backed only by a property schedule of values, and a contents value corrected "after the appraisal" three days after a schedule marked not appraised (b-extract-r3train-2255). An ID document scanned in 2026 that expired in 2012, a debt-consolidation loan with nothing to consolidate, and an office administrator earning USD 149,100 (b-extract-r3train-0814). Template lines that do not fit the product (a card payment from a savings account) and carrier loss runs that mix status codes and dollar formats.
- **Gold (1 wrong):** in a-extract-r3train-0873 the case reference is stated in the chat (document 1) and repeated unchanged in a later bank letter (document 4). Gold gave source_document 4; the lowest-k rule gives 1. Cause: the "later bank letter replaces an earlier one" authority fired even when the documents agreed. Fixed in code (see the status below). Debatable: MCC 5111 against 5943 with nothing saying wholesale (a-code-r3train-0606), and transaction_type UNKNOWN where a cashier took the card payment (a-extract-r3val-0246).

#### Measured complexity (generator 1.1.0) against the spec

Exact o200k_harmony tokens from `scripts/measure_round3.py`, training split ([complexity.md](../evidence/round3/complexity.md)). Changes from round 11 are noted.

| Use case | Documents per case (target) | Tokens median (target) | Tokens p90 (target) | Other measures (target) |
|---|---|---|---|---|
| Card disputes | 4.4, max 6 (3 to 6) | 1,468 (1,500), was 1,542 | 2,166 (3,000) | UNKNOWN leaf share 11.1% (8 to 15%); code multi-label 31% train, 25% validation (25 to 35%); 18 of 36 categories |
| Descriptors | 1 (single line, kept) | 46 | 102 | UNKNOWN leaf share 30% |
| MCC onboarding | 2.8, max 3 (2 to 3) | 531 (500) | 718 (900) | 255 distinct MCCs in train |
| Settlement | 5.3, max 11 (instruction, 2 to 6 advices, chat) | 1,418 (1,200) | 2,151 (2,500) | break-code multi-label 29% train, 32% validation (25 to 35%); 43 of 43 codes |
| Complaints | 3.7, max 5 (2 to 5) | 623 extract, 597 to 615 code (900), was 864 | 986 (1,800) | multi-issue 64 to 69% train (60 to 75%), 2.1 to 2.3 issues per case; US codes 121 of 121, UK 40 of 40 |
| FNOL | 3.3, max 4 (2 to 4) | 745 (700) | 1,004 (1,400) | |
| KYC and loan | 6.8, max 8 (4 to 8) | 2,503 (2,000) | 3,445 (4,000) | UNKNOWN leaf share 3.0% (5 to 12%) |
| Submissions | 4.6, max 5 (3 to 5) | 2,645 (2,500) | 3,616 (5,000) | target rows median 25; lines multi-label 42% but 7 of 16 lines used; peril multi-label 85% |

The 1.1.0 complaint fixes (coherent prose, no stitched repeats) shortened complaint packets to about 600 tokens, below the 900-token median target. Card disputes are now just under 1,500. Documents per case still meet every target. Every p90 is still short of its target. Label coverage is still short for dispute categories (18 of 36) and lines of business (7 of 16), and the KYC UNKNOWN share is below its range.

**Untuned base.** The base on the round-3 validation split has only been measured on the 1.0.0 build (J789, a pipeline test, [evidence/round3/base](../evidence/round3/base)): a-code primary-code accuracy 0.777, a-extract field F1 0.816, b-code primary-code accuracy 0.693, b-extract field F1 0.896. b-code lines of business scored 1.000 on that build, so under O11 that subtask is too easy and needs realistic difficulty (more lines in play, fewer packets that state the lines outright). The base will be measured again on the build that passes the review.

### Status after round 12

Generator 1.1.0 passes the structural checks and determinism but fails the realism review. Fixes have started in generator 1.2.0. The authority rule for replacing documents now applies only when documents disagree (`Claims.resolve` in `dispute.py`). Breaks an agent reports before it can accept or match an instruction (security not on static data, no SSI held, account not set up, agent changed, held in repair) no longer follow an acceptance or a match, and our own cancellations use CANI (`settlement.py`). MCC packets now get reviews written for the merchant's own products with fresh initials, more varied introductions that name what the business does, an ownership type that matches the legal-name suffix, and no corporate suffix on the DBA (`merchant.py`). Four new unit tests cover these. Still to fix before the next rebuild and a fresh draw 3: the dispute sentence bank and merchant replies, unmatched reasons that change between advices with no amendment, catalogue lines that copy the application description, the complaint and submission stock lines, the complaint token length, and the b-code lines-of-business difficulty. Round-3 training (T83) stays blocked on a passing review.

## Round 13: round-3 packets, generator 1.2.0, fresh draw (task T82)

**What was built.** Generator 1.2.0 rebuilt all four packs on 12 December (jobs J818 to J821): 2,400 training and 300 validation packets per pack, 0 validation problems per pack. `--determinism` built each pack twice more in memory, and every digest matched the written manifest (train/val, first 8 hex digits: a-code `da870bc8`/`a2d7cf1d`, a-extract `cb420b10`/`0078a90a`, b-code `91c60939`/`f82ef7d8`, b-extract `f3daaaf5`/`1dc292b9`). No paraphrase was used. The 1.2.0 fixes were the round-12 patterns: dispute damage and listing mismatches per item, a per-merchant account of a booking that never happened, small talk that fits the claim, merchant replies that fit their decision and channel, a settlement status that keeps its reason when it repeats, no ISO dates or "paid on time" lines in complaint letters, and varied broker correction emails. Each fix has a unit test that fails on the 1.1.0 code. Because the review below fails, the 1.2.0 splits are **not committed** and must not be used for training.

**Method.** `review_sample --draw 3` drew a fresh 10 items per pack. Four new blind reviewer agents (F, G, H and I) took one pack each, judged as strictly as a model-risk reviewer, and did not open the generator code, the earlier reviews or any sealed folder. The samples are `packs/review_sample_round3_draw3_<pack>.md`. The full tables are in [realism-review-f.md](../evidence/round3/realism-review-f.md), [realism-review-g.md](../evidence/round3/realism-review-g.md), [realism-review-h.md](../evidence/round3/realism-review-h.md) and [realism-review-i.md](../evidence/round3/realism-review-i.md).

**Result.** Gold: 36 correct, 3 debatable, 1 wrong. Realism: 5 realistic, 20 acceptable, 15 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is not met, and the count did not improve on round 12 (13 unrealistic, 1 wrong).** The card-dispute packs improved (a-code 6 to 3 unrealistic). The b-packs got worse (b-code 1 to 5, b-extract 2 to 4): the new reviewers judged the complaint letters and the loss runs more strictly than reviewers D and E, and the fixes did not touch those patterns. Different reviewers on different draws are part of the method, so the count is reported as measured.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 5 | 3 | 10 | 0 | 0 |
| a-extract | 3 | 4 | 3 | 7 | 2 | 1 |
| b-code | 0 | 5 | 5 | 10 | 0 | 0 |
| b-extract | 0 | 6 | 4 | 9 | 1 | 0 |
| Total | 5 | 20 | 15 | 36 | 3 | 1 |

#### Patterns

- **Gold (1 wrong, caused by a 1.2.0 line):** in a-extract-r3train-1312 a new merchant decline says "the payment was completed in store", which states point_of_sale, but gold left transaction_type UNKNOWN because the merchant line added no claim. On a debit card that also leaves the rules stage on the 45-day clock. Fixed in 1.3.0: the in-store line now grounds the type, with a test. Debatable: the same cause in a-extract-r3train-1311; a superseded merchant reply cited for an unchanged merchant_response (a-extract-r3train-1193); applicant 2 date_of_birth UNKNOWN when only the passport states it (b-extract-r3train-0317, a contract question: the field rule names the application).
- **Complaint letters (b-code, b-extract):** the first or only issue opens with "On top of that" or "Also"; "I found out on <date>" never says what was found; handler notes that do not fit the product ("Requested statements" on gadget insurance); a handler who shares the customer's surname; remedies that do not fit the issue; US and UK conventions mixed. Items b-code-r3train-0419, -1886, -0211, -1506, b-extract-r3train-1471.
- **Dispute packets:** a merchant admits a duplicate and then refunds exactly half (a-extract-r3train-0812); several same-code charges from unrelated merchants in one month (four no-shows in a-code-r3train-0609, four duplicate pairs in a-extract-r3val-0088); "It has now been more than three weeks" 14 days after the purchase (a-code-r3train-2119); singular lines after several charges; bank letters with no case reference.
- **Settlement:** a desk chat calls an issue "fixed" that no advice ever reported (a-code-r3train-1469); reference prefixes that change within one source.
- **Submissions and loss runs:** one carrier report mixes status codes, "$" signs and claim-number formats; a small pool of loss descriptions repeats within and across items; requested lines with no supporting material (a GL and WC request backed by a property schedule, b-extract-r3train-0795, -r3val-0025); an expiring premium far below the losses (b-code-r3train-2302).
- **KYC and FNOL:** job titles paired with unrelated employers and pay; name collisions between applicants, lenders and agents; one FNOL whose photos and estimate disagree with the loss description (b-extract-r3train-1151).

### Status after round 13

Generator 1.2.0 fails the realism review. Generator 1.3.0 (code committed with this round, no splits built yet) has started on the round-13 patterns: the wrong-gold cause (in-store merchant decline grounds transaction_type), no half refund after an admitted duplicate and no round-fraction partial refunds, merchant declines that answer duplicate and paid-in-cash claims, follow-ups that fit the channel and the number of charges, no "three weeks" line, singular detail lines only for one charge, no connector on the first complaint issue, "I saw that something was wrong on <date>", handler notes per product, handlers who never share the customer's surname, one status vocabulary, amount format and claim-number format per carrier loss run, KYC job titles that the employer's trade employs, with a pay band per title and no employer named after the applicant, and US complaint files written the US way (sign-off, business days, call center). The 1.3.0 code of commit 4ff2b67 validates with 0 problems on all four packs (job J832, `--all --check`); the later loss-run, KYC and complaint changes are checked on the b-packs by jobs J836, J837 and J845. Still open for 1.3.0: same-code charges from unrelated merchants (needs care, because it moves the multi-label share), settlement chat issues that no advice reported, the loss-description pool, requested lines without support, name collisions across parties, FNOL photo and estimate scope, complaint remedies, and complaint remedies that do not fit the issue. Round-3 training (T83) stays blocked on a passing review.

## Round 14: round-3 packets, generator 1.3.0, fresh draw (task T82)

**What was built.** Generator 1.3.0 (code in commits 4ff2b67, fa4589e, fa8a728 and 92b9be8) rebuilt all four packs on 12 December (jobs J862, J863, J865 and J866): 2,400 training and 300 validation packets per pack, 0 validation problems per pack. `--determinism` built each pack twice more in memory, and every digest matched the written manifest (train/val, first 8 hex digits: a-code `ddc9a57f`/`e56b8f1c`, a-extract `dff80ee7`/`c3bcd053`, b-code `9509d117`/`817e195e`, b-extract `11a173a1`/`d5f57d95`). No paraphrase was used. The 1.3.0 fixes cover every round-13 pattern, each with a unit test that fails on the 1.2.0 code:

- **Disputes:** three or more charges with one reason only for card compromise (stolen, cloned or card-not-present fraud, or a family member), never four no-shows or four duplicate pairs at unrelated merchants; item prices that fit the item; one date and amount style per cardholder message; one order reference per payment however many replies quote it; no stock line repeated across contacts; account fees that fit the card instead of a foreign transaction fee with no foreign charge; receipts, order and booking confirmations that fit the channel; a merchant reply that a later reply replaces is no longer a source, even where the replacement repeats its value (prompt rule "the latest non-superseded document wins"). The multi-label share is unchanged (33.8% of 600 a-code items before and after); the share of cases whose primary code is fraud rises from 24% to 35%.
- **Settlement:** a desk chat calls an issue fixed only when an earlier advice reported it; a market holiday stands alone instead of stacking with another reason; one reference prefix, one message-ID prefix, one print style and one SWIFT banner per source; messages on trade date only after the market could have traded.
- **MCC onboarding:** sample rows come from the prior processor statement or a gateway export and predate the application; no marketplace prefix on card-present sales; US sites add sales tax at checkout.
- **Complaints:** remedies that fit the issue (a refund only when money was taken); a changed request says what the new request is; firms whose names fit the products; no repeated case or call notes; salutations that fit the customer; letter-only wording only in letters; holding replies that give the reference they ask the customer to quote; follow-ups that cite the actual complaint date; notes and consequences that fit the issue.
- **Submissions and loss runs:** every requested line has its material (exposures for GL, WC payroll by class and an experience mod, cyber controls, auto units, scheduled equipment); risk notes only for requested lines; about 95 loss descriptions instead of about 45, fitted to the buildings and the season; premiums set before losses so loss ratios are plausible; annual aggregates below the total insured value; contents that fit the occupancy; producers and forwarders who never share the insured's name.
- **KYC and FNOL:** no surname shared across applicants, employers, lenders, landlords and staff unless a family tie is stated; FNOL photos, contractor lines and mitigation steps that fit the described loss.

Effect on labels: b-code peril codes per item 5.0 to 5.4 (35 distinct codes either way), b-code lines of business unchanged; settlement_break multi-label share 25.4% to 27.6%, and the market-holiday code appears as a second code no more.

**Method.** `review_sample --draw 4` drew a fresh 10 items per pack. Four new blind reviewer agents (J, K, L and M) took one pack each, judged as strictly as a model-risk reviewer, and did not open the generator code, the earlier reviews, REVIEW.md or any sealed folder. The a-pack reviews started while the b-packs were still building. The samples are `packs/review_sample_round3_draw4_<pack>.md`. The full tables are in [realism-review-j.md](../evidence/round3/realism-review-j.md), [realism-review-k.md](../evidence/round3/realism-review-k.md), [realism-review-l.md](../evidence/round3/realism-review-l.md) and [realism-review-m.md](../evidence/round3/realism-review-m.md).

**Result.** In the three packs reviewed so far (30 items): gold 27 correct, 3 debatable, 0 wrong; realism 4 realistic, 14 acceptable, 12 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is already missed**, whatever reviewer M finds in b-extract. a-code got worse (3 to 6, all three MCC items fail on stock website lines), a-extract improved (3 to 2 and no wrong gold), and b-code improved (5 to 4).

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 2 | 6 | 10 | 0 | 0 |
| a-extract | 1 | 7 | 2 | 7 | 3 | 0 |
| b-code | 1 | 5 | 4 | 10 | 0 | 0 |
| b-extract | 0 | 5 | 5 | 10 | 0 | 0 |
| Total (40 items) | 4 | 19 | 17 | 37 | 3 | 0 |

Reviewer M did not finish in the first session. A new blind reviewer M (same brief, same sample) reviewed b-extract on 13 December and wrote [realism-review-m.md](../evidence/round3/realism-review-m.md). The full draw: **17 unrealistic and 0 wrong gold in 40.**

#### Patterns

- **Gold (0 wrong).** Debatable in a-extract: settled_quantity left UNKNOWN beside a settlement confirmation that states it (a-extract-r3train-1491, a contract question to check against the prompt); a Roadmark Fuel charge included only on a repeated merchant name (a-extract-r3train-0446); transaction_type UNKNOWN where the cardholder mentions "the listing" and "the photos" of a PayPal purchase (a-extract-r3train-2106).
- **MCC onboarding (a-code, all three items unrealistic):** the website reuses one FAQ and footer whatever the business ("Do you deliver? Yes, locally" for a respray shop and a bus line; "Orders placed by 2 p.m. ship the same working day" for a PR firm with a "catalogue"); prices with odd cents ("$66.59 and up") and a sample sale of 6.78 below the listed "from" price; "a small AZ business"; "GROUP" on a DBA; area codes that do not match the state.
- **Dispute packets:** a pending amount that differs from the posted amount for a shoe purchase or a fixed subscription; "I only noticed when I went through my statement" beside a same-day app screenshot; "I was still charged: Cedarline Streaming."; a "[fax copy]" of an emailed order confirmation; one merchant named twice in one sentence ("Roadmark Fuel, Roadmark Fuel"); two date formats in one person's message; chats that run on one script; filler merchants billed at random amounts.
- **Settlement:** a custodian narrative that states what only our own desk could know ("TRADE AMENDED BY FRONT OFFICE, INSTRUCTION NOT UPDATED"); narratives that echo taxonomy phrases; desk chat lines repeated across items; desk staff who share the firm's name. The message structure itself (MT548 blocks, status chains, identifiers) was judged the strongest part of the packs.
- **Submissions (b-code):** the arithmetic of every schedule, subtotal and loss-run summary reconciles. The seams are now domain fit: a WC loss run with "No claims reported" beside about USD 11.7M of payroll and an experience mod of 1.09 (b-code-r3train-1812); "Customer slipped on ice at entrance" in June (b-code-r3train-1075); flood and earthquake aggregates exactly double the per-occurrence limit in several broker emails.
- **FNOL (b-extract):** supporting documents that do not fit the loss: a front-end estimate for a reversing loss, board-up, drywall and a hotel stay after a smoke smell in clothes, adjuster photos dated before the claim was reported, and a police report that "responded and documented the scene" for a crash reported two days late (b-extract-r3train-1394, -2248).
- **KYC and loans (b-extract):** licences that expired years before the application with no comment ("Expires: 2014-09-25"); state income tax withheld in Washington and an ISO date on a Washington licence; cover notes dated before the documents they call attached, and channels that contradict the source labels ("uploaded by the customer" beside a "Branch scan"); overtime off by 7 to 9 cents (b-extract-r3train-1998, -1574). Pay stubs, bank statements and debt payments otherwise reconcile.
- **Submissions (b-extract):** values and operations that do not fit the buildings or the business: a 6-storey office with a building value of $376,000, an equipment rental firm with no inland marine line, a six-restaurant group with one restaurant in each of six distant states and box trucks on a 200-mile radius, auto loss descriptions repeated word for word, and large paid amounts on not-at-fault rear-end claims with no subrogation (b-extract-r3train-1472, -r3val-0230).
- **Complaints (b-extract):** "I first noticed the problem ... when I checked my statement" for a credit bureau default, and a changed request that does not fit the issue ("not my credit file corrected", b-extract-r3train-1501).
- **Complaints (b-code):** issue combinations that contradict each other ("I didn't apply for this card" beside "a much lower limit than promised" and "the sign-up bonus was never credited", b-code-r3train-0796); a "loyal customer for 21 years" of a debt relief firm that has just taken its enrolment fee, who found the fees "on my credit report" (b-code-r3train-2067); linking lines ("When I raised this, your staff said...", "Because of this I had to...") in four of five complaint items.

**Complexity (scripts/measure_round3.py, 1.3.0 splits, train medians).** Correction, 13 December: job J867 ran the script in `.venv`, which has no `tiktoken`, so these token figures are the approximate fallback and must not be compared with the targets (ROUND3-SPEC, method note). Round 15 gives exact counts. Approximate tokens: a-code dispute 1,330 (1.1.0: 1,474), settlement_break 1,162 (1,403), MCC 547 (531); a-extract dispute 1,346, settlement 1,196; b-code complaint_uk 674 (615), complaint_us 662 (597), lob 2,588, peril 2,584; b-extract complaint 682 (623), fnol 777 (745), kyc_loan 2,168 (2,503), submission 2,594. Labels per case: a-code dispute 1.5 (multi-label 31.1%), settlement_break 1.2 (25.0%), b-code peril 5.7 (87.0%), lob 1.6 (42.3%), complaints 2.1 to 2.3. Removing repeated stock lines shortened the dispute, settlement and KYC packets; the dispute median is now further below the 1,500 target, and complaints (about 670) stay below 900. Full table: [complexity.md](../evidence/round3/complexity.md).

### Status after round 14

Generator 1.3.0 fails the realism review: 17 unrealistic in 40 (12 in the first 30) against a limit of 4. Gold stayed clean (0 wrong in 40, against 1 in rounds 12 and 13). The 1.3.0 splits are **not committed** and must not be used for training. Generator 1.4.0 (commits 1623665, 1ac0e97, 4453838, c83c648 and e4838c5) fixes the a-code patterns and part of the rest, each with a unit test: website lines that fit goods or services, round listed prices with a "from" price that never exceeds the smallest sample sale, no corporate tail on the DBA, on-site businesses never card-not-present; pending amounts that differ only for tips, fuel and travel holds; no statement line beside an app screenshot; only paper receipts scanned or faxed; no empty "still charged:" fill; one date style for every date in a contact; each merchant named once in a list of charges; a custodian narrative that states what a custodian can see; ice slips only in winter; flood and earthquake aggregates that are not always double the per-occurrence limit; varied complaint linking lines; three different chat participants, none named after the firm. Still open for 1.4.0: WC loss runs that fit the payroll, complaint issue combinations that cannot co-occur and customer tenure that fits the firm, dispute chat scripts and desk-chat lines that repeat across items, filler merchants with fixed recurring amounts, area codes by state, the settled_quantity contract question, and the token medians below target. Next: finish those, rebuild with `--determinism`, and a fresh draw 5 with new reviewers. Round-3 training (T83) stays blocked on a passing review.

## Round 15: round-3 packets, generator 1.4.0, fresh draw (task T82)

**What was built.** Generator 1.4.0 (commits 1623665, 1ac0e97, 4453838, c83c648, e4838c5, 1972651, 402db8c, b651c6a, 95cf85d and 7219995) rebuilt all four packs on 13 December (jobs J874, J875, J878 and J879): 2,400 training and 300 validation packets per pack, 0 validation problems per pack. `--determinism` built each pack twice more in memory, and every digest matched the written manifest (train/val, first 8 hex digits: a-code `5822ac23`/`8cce6275`, a-extract `c4a6c0d9`/`26f7ea57`, b-code `7115469d`/`b4823cef`, b-extract `97e0a869`/`341cce4a`). No paraphrase was used. Beyond the fixes listed under round 14, the later 1.4.0 commits cover every remaining round-14 pattern, each with a unit test:

- **MCC onboarding:** the application phone has an area code of the business's state.
- **Disputes:** chats vary in opening, verification, prompts, holds and closings instead of one script; subscriptions and bills post once per period at one list price; longer statement extracts (everyday rows only, never gold).
- **Settlement:** desk chats with varied speakers and lines; booking rows on the instruction summaries (front office trade ID, book, entered by, matching; never gold).
- **Submissions:** WC claim counts scale with payroll and class, and the experience mod follows the loss history (no claims gives a credit mod); auto losses, fleets and radius fit the insured's operations, with small not-at-fault claims and subrogation; broker notes depend on the schedule (no stock coastal, maintenance or trended lines); building values from floor area, storeys and construction; regional insureds sit in one or two neighbouring states.
- **Complaints:** an exclusion table stops issues that cannot co-occur ("I didn't apply for this card" beside a promised limit); "explain your decision" only where a decision exists; consequences that follow from the issue; tenure capped by firm and product (no 21-year customer of a debt relief firm); one customer phone with a state area code; "first noticed" and changed-request lines that fit the issue; an internal activity extract (ordinary account activity before the issue period; a test shows it changes no target).
- **FNOL:** repairs, photos and scope follow the impact zone and the peril (smoke without fire is a cleaning job); adjuster photos come after the report; police wording and status fit when the report was made.
- **KYC and loans:** IDs valid on the application date; no state income tax in states without one; US card date style; exact overtime and YTD net; cover notes dated after their attachments, with channels that match the source labels.
- **Contract question (a-extract-r3train-1491):** the lead decided (Q57) that a full settlement confirmation which repeats only the instruction quantity leaves the four settled and remaining fields UNKNOWN, so the gold was right and the generator is unchanged. The lead will make the shared prompt line explicit in both the training and the sealed-v3 contract.

**Method.** `review_sample --draw 5` drew a fresh 10 items per pack. Four new blind reviewer agents (N, P, Q and R) took one pack each, judged as strictly as a model-risk reviewer, and did not open the generator code, the earlier reviews, REVIEW.md or any sealed folder. The samples are `packs/review_sample_round3_draw5_<pack>.md`. The full tables are in [realism-review-n.md](../evidence/round3/realism-review-n.md), [realism-review-p.md](../evidence/round3/realism-review-p.md), [realism-review-q.md](../evidence/round3/realism-review-q.md) and [realism-review-r.md](../evidence/round3/realism-review-r.md).

**Result.** In 40 items: gold 38 correct, 2 debatable, 0 wrong; realism 4 realistic, 22 acceptable, 14 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is missed again**, though by less than in round 14 (17). a-code improved from 6 to 3, a-extract stayed at 2, b-code stayed at 4 and b-extract stayed at 5. Complaints account for 7 of the 14 unrealistic items.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 5 | 3 | 10 | 0 | 0 |
| a-extract | 2 | 6 | 2 | 9 | 1 | 0 |
| b-code | 0 | 6 | 4 | 10 | 0 | 0 |
| b-extract | 0 | 5 | 5 | 9 | 1 | 0 |
| Total (40 items) | 4 | 22 | 14 | 38 | 2 | 0 |

#### Patterns

- **Gold.** Debatable in a-extract: "on 08/23/2026" written after a list of three merchants is given to one transaction only (a-extract-r3val-0271).
- **Stolen-card disputes (a-extract, both unrealistic items):** "My wallet was stolen and the thief used my card in person", yet the statement shows the cardholder using the same card for weeks afterwards, and two "thief" charges post before the stated theft date (a-extract-r3val-0271, -r3train-2160). One app message bundles five dispute types.
- **Forwarded merchant replies (a-code and a-extract):** a document headed "Merchant reply, 15 Nov" opens "Please see the customer's email below" and quotes a forward dated 16 Nov (a-code-r3train-2198; also a-extract 0959 and 0016).
- **Stock cardholder and merchant lines** still repeat across packets ("My card is still in my wallet; it looks like my card details were used on a website", "I need to add to my dispute", "Please allow 5 to 10 business days"), and merchant names are slotted after a colon or in brackets.
- **Cardholder phones** in dispute packets still use area codes of other states (the 1.4.0 area-code fix covered MCC applications and complaints only).
- **Statements:** purchase interest posts mid-cycle in token amounts; a UK card carries a US-style late fee and the GBP statement reuses US merchants.
- **MCC (a-code-r3train-2007):** an average ticket of $162.49 for a laundrette whose prices start at $5 and whose sample tickets average $36.86; retail boilerplate ("Catalogue excerpt", "Second order with them", "Popular: <description>") on service businesses.
- **Settlement:** books that do not fit the security (common stock in "FI-GOVT-02"); a "fails report" a day before the intended settlement date (a-code-r3val-0110); a matched, not-yet-due instruction treated as a break in the desk chat. The message sequences themselves (references, T+1 and T+2 cycles, DVP and RVP agents, XML and SWIFT timelines) were again judged the strongest part.
- **Gold.** Debatable in b-extract: a dangling opener ("when the money had still not arrived") that could be read as a first issue (b-extract-r3train-1676).
- **Complaints (b-code 3 of 4 and b-extract 4 of 5 unrealistic):** the new internal activity extract is itself a seam. In five of five b-extract items it stops just before the event under review, and its product does not match (an "Everyday Saver" with card spend and salary, a packaged account with no fee, a loan with the same interest every month on a falling balance); a US extract shows a live account and no charge for the identity service complained of (b-code-r3train-0727). Chats still run on one script ("I understand. Please go on." three or four times, letter phrases typed into a live chat). Stock sentences repeat word for word across items ("I phoned you on ... and was told I should wait for my next statement", "I have had no proper answer since ...", "I have renewed this policy every year without a claim until now"). Remedies and consequences still do not follow (a customer who cannot make a claim wants "my claim reconsidered"; an account closed in good standing to be reopened; "ask a relative to help me with the paperwork" after a lost card).
- **KYC (b-extract-r3train-2090):** Pennsylvania withholding at 4.19% and 2.30% where the flat rate is 3.07%; applicant phones with out-of-state area codes; ACH debits posting on 25 December and 1 January; renters borrowing for basement waterproofing; one cover note line in all three KYC items.
- **Submissions (b-code-r3train-0461):** a "group of casual dining restaurants" whose schedule is 7 restaurants, two offices, two vacant buildings and a food plant holding half the TIV. Loss descriptions still come from one fixed list and repeat word for word across packets; stock broker lines remain ("No hazardous materials stored above incidental amounts", "Loss control survey from last year is available on request"); hail in Minnesota in early March.
- **What held.** Every schedule, loss run, pay stub, bank statement, activity extract and estimate reconciles; the WC, auto, police, photo and licence fixes drew no finding in this draw.

**Complexity (scripts/measure_round3.py in `.venv-measure`, exact o200k_harmony, 1.4.0 splits, train medians; [complexity.md](../evidence/round3/complexity.md)).** Every token median now meets its ROUND3-SPEC target. Tokens (target in brackets): a-code dispute 1,811 (1,500), settlement_break 1,397 (1,200), MCC 533 (500); a-extract dispute 1,818 (1,500), settlement 1,477 (1,200), descriptor 46 (single-line format kept, as the spec says); b-code complaint_uk 1,022 and complaint_us 920 (900), lob 2,754 and peril 2,671 (2,500); b-extract complaint 1,110 (900), FNOL 744 (700), KYC and loan 2,415 (2,000), submission 2,669 (2,500). Validation medians are within a few percent; the thinnest margins are b-code complaint_us validation (910) and b-extract FNOL validation (700, exactly at target). Documents per case: disputes 4.4, settlement 5.1 to 5.4, MCC 2.8, complaints 4.2 to 4.5, FNOL 3.3, KYC 6.8, submissions 4.7. Labels per case: a-code dispute 1.5 (multi-label 31.1%), settlement_break 1.2 (25.0%); b-code peril 5.5 (84.0%), lob 1.6 (42.3%), complaints 2.1 to 2.3 (about 66%).

### Status after round 15

Generator 1.4.0 fails the realism review: 14 unrealistic in 40 against a limit of 4, with 0 wrong gold. The 1.4.0 splits meet every token target and are deterministic, but they are **not committed** and must not be used for training; round-3 training (T83) stays blocked. The next fix pass (1.5.0) should start with complaints: drop or rebuild the activity extract so it covers the period of the disputed item and matches the product (or reach the token target with documents the case already implies), vary chat turns and the stock complaint sentences per item, and tie remedies and consequences to the issue. Then: cardholder phones by state and statement conventions in disputes; forwarded replies in date order; stolen-card stories that fit the statement; books that fit the security and no fails report before the settlement date; average ticket tied to the price list in MCC; occupancy mix that fits the business, loss-description variety and conditional broker lines in submissions; state tax rates, holiday posting dates and loan purposes in KYC. When the specification author's clarified a-extract settlement prompt line lands (Q57), a-extract must be rebuilt, because the system prompt is part of every training row.

## Round 16: round-3 packets, generator 1.5.0, fresh draw (task T82)

**What was built.** Generator 1.5.0 (commits 57e238f, b1790b2, 65114a1, d0c772a, 60ae409, a7a3764, cb676bc, 2f80f17, cfa52fe and ca1ba2e) rebuilt all four packs on 13 December (jobs J894, J895, J898 and J899): 2,400 training and 300 validation packets per pack, 0 validation problems per pack. `--determinism` built each pack twice more in memory, and every digest matched the written manifest (train/val, first 8 hex digits: a-code `45aacf7c`/`9e8bb2db`, a-extract `15097a08`/`4bb82c8d`, b-code `2ea39271`/`76df1565`, b-extract `2331cfa9`/`84cf70c8`). The a-packs were built with `--module dispute --module settlement --module merchant`, because the complaint and submission fixes were still being edited; those three modules are the only ones the a-packs use, and commit ca1ba2e reproduces all four packs. No paraphrase was used. All 189 round-3 generator unit tests pass (job J901). The fixes, one unit test or more each, against the round-15 patterns:

- **Disputes:** card-not-present descriptors end in a web address or a phone number; interest and monthly fees post on the closing date at a card APR on a carried balance; flat late fees (12.00 GBP on UK cards) and UK bills and merchants on GBP statements; a forwarded merchant reply is the cardholder's own email, dated on the forward date; an agreed refund comes after the first contact; thief charges fall on or after the stated theft date and the cardholder's own spending stops there; wider sentence variants, no sentence repeated within a packet, and a receipt claimed only when one is attached.
- **Settlement:** books that fit the security; no fails report before the intended settlement date; a matched trade that is not yet due is no break.
- **MCC onboarding:** the average ticket sits at the centre of the sample sales; service businesses (including laundries, spas and salons in the 5xxx range) get service pages, with no catalogue, "Second order" review or "Popular:" echo; no website line twice; annual volume follows sales per day by ticket band.
- **Complaints:** chats read like chats (chat openers, ID checks, agent replies that never repeat in one chat, no letter phrases); "noticed", chasing and "I was told" lines depend on the issue and the contact history; remedies and consequences have conditions (no claim reconsideration without a claim decision, no reopening after the customer's own closure); code-mode charge complaints get a matching charge row; loan prints charge interest on the reducing balance; the activity extract covers the disputed event and fits the product; debt relief complaints never say "credit repair".
- **KYC and loans:** each state withholds under its own rule (Pennsylvania flat 3.07%, no wage tax in Texas and Washington) with local tax lines; no posting on a bank holiday; home improvement only for homeowners and loan amounts by purpose; varied cover notes; licence class and term by state.
- **Submissions:** schedules are mostly the insured's own kind of site with a few small support sites; about 45 new loss wordings limited to the trades they fit; broker risk lines follow the schedule; weather losses in season for the state (no Minnesota hail before May).
- **Phones:** cardholder and loan-applicant phones use an area code of their state.

**Method.** `review_sample --draw 6` drew a fresh 10 items per pack. Four new blind reviewer agents (S, T, U and V) took one pack each, judged as strictly as a model-risk reviewer, and did not open the generator code, the earlier reviews, REVIEW.md or any sealed folder. The a-pack reviews started while the b-packs were still building. The samples are `packs/review_sample_round3_draw6_<pack>.md`. The full tables are in [realism-review-s.md](../evidence/round3/realism-review-s.md), [realism-review-t.md](../evidence/round3/realism-review-t.md), [realism-review-u.md](../evidence/round3/realism-review-u.md) and [realism-review-v.md](../evidence/round3/realism-review-v.md).

**Result.** In 40 items: gold 37 correct, 3 debatable, 0 wrong; realism 4 realistic, 28 acceptable, 8 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is missed again**, but the count fell from 14 in round 15 (17 in round 14) and gold stayed clean for the third draw running. a-code stayed at 3, a-extract fell from 2 to 1, b-code fell from 4 to 3 and b-extract fell from 5 to 1. Complaints went from 7 of the 14 unrealistic items to 3 of the 8.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 3 | 4 | 3 | 10 | 0 | 0 |
| a-extract | 1 | 8 | 1 | 9 | 1 | 0 |
| b-code | 0 | 7 | 3 | 8 | 2 | 0 |
| b-extract | 0 | 9 | 1 | 10 | 0 | 0 |
| Total (40 items) | 4 | 28 | 8 | 37 | 3 | 0 |

#### Patterns

- **Gold.** Debatable in a-extract: a transaction type of not_point_of_sale inferred from "the number was taken in a data breach", where the prompt asks for UNKNOWN when nothing says which (a-extract-r3train-1991). Debatable in b-code: two genuine taxonomy overlaps ("Roof drain blocked" against drain backup, "Water heater tank failure" against a pressure vessel, b-code-r3train-1110; two packaged-account sentences that could be one grievance, -0366).
- **MCC (a-code, 2 of 3 unrealistic):** "Description of business: Vehicle rental, plus car rental" restates one business as two lines, and the website lists both under "Services and prices" with no prices (a-code-r3train-1550); white goods "from $30" against a $414.47 average ticket, and a run-on "Washing machines and fridges and curtains and blinds." (-0792).
- **Settlement (a-code-r3train-2217):** SAFE (a field difference between two instructions) beside CMIS (no counterparty instruction) on one unmatched advice; a desk chat rule-out phrased for the reader ("it's NOT that ..., checked already"). The message sequences, T+1 and T+2 cycles, duplicates and cancel and re-send were again judged the strongest part.
- **Disputes (a-extract-r3train-1461):** the cardholder's order number and the merchant's order reference differ; a "goodwill" partial refund on a parcel that never arrived. Smaller seams: a branch visit on a Sunday, British spellings in US packets, stock merchant reply and chaser wording.
- **US complaints (b-code, all 3 unrealistic):** the account print still does not fit the product or the story: a "home loan" printed as a short instalment loan with no escrow (0389, 1419), foreclosure on a loan with no missed payment (1419), a prepaid card that "never arrived" printed as a credit card used every few days, with no inactivity fee (1987). UK wording ("rang your helpline", "sorted", "direct debit") in US files; a slot fill that repeats the first issue ("The main reason for my complaint is that a hard pull ..."); stock customer sentences still recur across items; names reused across roles in one draw.
- **Submissions (b-extract-r3train-0806):** a warehousing and third-party logistics insured with a contractor's equipment loss run, and USD 683 million TIV against USD 5.3 million payroll. Smaller: a flood aggregate above the occurrence limit, thin expiring rates, sprinkler column conventions mixed.
- **FNOL and KYC (acceptable):** stock follow-up lines across items; generic numbered merchants on every bank statement; employer letters dated before the application.
- **What held.** Every schedule, loss run, pay stub, bank statement and estimate reconciles to the cent; holidays move paydays and rent the way payroll does; seasons fit the states; the settled-quantity rule, latest-advice rule, insured and broker corrections and duplicate attachments were applied right in every item.

**Complexity (scripts/measure_round3.py in `.venv-measure`, exact o200k_harmony, 1.5.0 splits, train medians; [complexity.md](../evidence/round3/complexity.md)).** Every token median meets its ROUND3-SPEC target. Tokens (target in brackets): a-code dispute 1,817 (1,500), settlement_break 1,400 (1,200), MCC 521 (500); a-extract dispute 1,847 (1,500), settlement 1,471 (1,200), descriptor 46 (single-line format kept, as the spec says); b-code complaint_uk 1,039 and complaint_us 1,015 (900), lob 2,782 and peril 2,761 (2,500); b-extract complaint 1,122 (900), FNOL 744 (700), KYC and loan 2,417 (2,000), submission 2,722 (2,500). The complaint_us margin widened (920 to 1,015). The thinnest margins are b-extract FNOL validation (700, exactly at target) and MCC (521 train, 520 validation). Documents per case: disputes 4.4, settlement 5.1 to 5.4, MCC 2.8, complaints 4.2 to 4.5, FNOL 3.3, KYC 6.8, submissions 4.7. Labels per case: a-code dispute 1.5 (multi-label 31.1%), settlement_break 1.2 (25.0%); b-code peril 5.7 (85.5%), lob 1.6 (42.3%), complaints 2.1 to 2.3 (about 66%).

### Status after round 16

Generator 1.5.0 fails the realism review: 8 unrealistic in 40 against a limit of 4, with 0 wrong gold. The 1.5.0 splits meet every token target, validate and are deterministic, but they are **not committed** and must not be used for training; round-3 training (T83) stays blocked. Generator 1.6.0 has started (commit cad6040): single-line MCC descriptions with no synonym "plus" line and one website line per service, "Services and prices" only above prices, "; also" between two lines that contain "and", main-line "from" prices at 0.25 to 0.35 of the average ticket, no CMIS or DK paired with another settlement reason, and colleague phrasing for desk-chat rule-outs, each with a test. Still open for 1.6.0: US complaint prints that fit the product (escrow and amortisation on a mortgage, a prepaid card print with its fee, no foreclosure on a current loan) and US wording in US files; the cardholder's order number quoted in the merchant reply, a reason for a part refund on a non-delivery, no Sunday branch visits; the data-breach transaction type left UNKNOWN; submission loss runs that fit the insured's operations and TIV that fits payroll; stock FNOL follow-up lines and numbered statement merchants. The MCC token margin (521 against 500) must be checked after the 1.6.0 description change. Then rebuild with `--determinism`, measure in `.venv-measure`, and a fresh draw 7 with new reviewers. a-extract must also be rebuilt once the specification author's clarified settlement prompt line (Q57) lands.

## Round 17: round-3 packets, generator 1.6.0, fresh draw (task T82)

**What was built.** Generator 1.6.0 (commits cad6040, 0472886, 6a30976, a8d86f9, 6923a41, 8a6ed2d and 5de2abe) rebuilt all four packs on 13 December (jobs J909, J910, J911 and J912): 2,400 training and 300 validation packets per pack, 0 validation problems per pack. `--determinism` built each pack twice more in memory, and every digest matched the written manifest (train/val, first 8 hex digits: a-code `93dc3fc6`/`8294a014`, a-extract `16a09354`/`8141d787`, b-code `70deca9b`/`c9d19c8d`, b-extract `04a1def2`/`d390822d`). No paraphrase was used. All 209 round-3 generator unit tests pass (job J913). The fixes, one unit test or more each, against the round-16 patterns:

- **MCC onboarding:** one-line business descriptions with no synonym "plus" line; "Services and prices" only above prices; main-line "from" prices at about a quarter to a third of the average ticket.
- **Settlement:** CMIS and DK never paired with another reason on the latest advice; desk-chat rule-outs phrased to a colleague.
- **Disputes:** the merchant reply quotes the cardholder's order number; a part refund on a non-delivery gives its reason; the channel is stated in the document wherever gold types a transaction (no gold changed); no branch visits on Sundays or bank holidays; US English in US packets; varied merchant-reply and chaser wording.
- **Complaints:** mortgage prints with escrow and amortisation, no prepaid card print, no "never missed a repayment" beside arrears; US wording in US files; a short main-reason marker instead of a repeated clause; wider customer sentence variants; one name per role.
- **Submissions:** inland marine losses fit the trade (transit and goods in care for logistics, contractor's equipment only for contractors); payroll banded against TIV by trade; flood sublimit never above the loss limit; one sprinkler convention per schedule.
- **FNOL and KYC:** follow-up lines that fit the file, three acknowledgement templates (FNOL validation median 700 to 726 tokens); named regular statement merchants; employer verification dated after the application.

**Method.** `review_sample --draw 7` drew a fresh 10 items per pack. Four new blind reviewer agents (W, X, Y and Z) took one pack each, judged as strictly as a model-risk reviewer, and did not open the generator code, the earlier reviews, REVIEW.md or any sealed folder. The a-pack reviews started while the b-packs were still building. The samples are `packs/review_sample_round3_draw7_<pack>.md`. The full tables are in [realism-review-w.md](../evidence/round3/realism-review-w.md), [realism-review-x.md](../evidence/round3/realism-review-x.md), [realism-review-y.md](../evidence/round3/realism-review-y.md) and [realism-review-z.md](../evidence/round3/realism-review-z.md).

**Result.** In 40 items: gold 35 correct, 4 debatable, 1 wrong; realism 4 realistic, 25 acceptable, 11 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is missed, and by more than in round 16 (8 unrealistic, 0 wrong).** a-code fell from 3 to 2, a-extract rose from 1 to 2, b-code stayed at 3 and b-extract rose from 1 to 4. The round-16 seams that were fixed (synonym MCC descriptions, US complaint prints that did not fit the product, order numbers out of step, a logistics insured with a contractor's equipment loss run) drew no finding. Most of the new findings are stories whose parts each pass a check but do not fit together.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 6 | 2 | 10 | 0 | 0 |
| a-extract | 2 | 6 | 2 | 8 | 2 | 0 |
| b-code | 0 | 7 | 3 | 8 | 2 | 0 |
| b-extract | 0 | 6 | 4 | 9 | 0 | 1 |
| Total (40 items) | 4 | 25 | 11 | 35 | 4 | 1 |

#### Patterns

- **Wrong gold (b-extract-r3train-1470, KYC).** The cover note (document 1) says "Please find the full package for Templeby Coffee Roasters Corp. attached", but gold gives business_name source_document 2. The prompt says the source is "the earliest document that states the final value", so the source should be 1. The varied cover notes can name the business, and the gold source did not follow them. This is a labelling error in the generator, not a reviewer choice; 1.7.0 fixes it before any split is committed.
- **Gold, debatable.** a-extract: one date written after two merchants that posted on different dates (2124, as in round 15); a second copy of an attachment listed in a consistency entry although the prompt says a second copy "adds nothing" (0439). b-code: two codes that the incoherent complaint stories below make arguable (0903, 1206).
- **Stories that do not fit together (7 of the 11).** Complaints stack issue sentences that contradict each other: a declined application beside the closure of an account with a balance (b-code 1738); income-share-agreement wording and a servicer credit pull on a federal student loan (0903); a settlement offer and a refusal for non-disclosure on one claim (1206); a credit-report late payment and duplicated card purchases on a savings account (b-extract 1781). Disputes: "my card never left my possession" beside "my wallet was stolen" in one call (a-extract 1852). FNOL: a tenant claims the building's windows on a homeowners form, with earthquake damage and no endorsement (b-extract 0969). KYC: a "Corp." whose owners are a managing member, a partner and a member, and whose 50% owner is not the control person (1470).
- **Narratives that contradict the packet's own facts.** A DDAT narrative blames our calendar for an intended settlement date that is exactly T+2 with no holiday (a-code 2226); CMIS beside DEPT and DSEC on an earlier advice, and a pending FUTU created on the settlement date itself (a-extract 1308); a loan payment extract for complaint review that runs past the statement and shows no trace of the disputed late fee (b-extract 2144).
- **MCC (a-code-r3val-0123):** retail boilerplate ("gift vouchers", 30-day returns, "from $640", sales tax at checkout) on a manufactured home dealer; chargebacks near 2% of sales with no underwriter comment.
- **Stock wording still repeats across items:** settlement desk-chat lines, complaint filler ("told it would be sorted within five working days", "I took screenshots at the time and still have them"), loss-run descriptions ("Cooking fire in break room" in three items), UK conventions in US dispute letters ("driving license", "Yours faithfully", day-month-year dates).
- **What held.** Every schedule, loss run, pay stub, statement, estimate and settlement quantity reconciles; holidays move paydays; the hard gold rules (latest advice, partial quantities, identity document wins, duplicate payslips, repeat charge on a duplicate) were applied right in every item.

**Complexity (scripts/measure_round3.py in `.venv-measure`, exact o200k_harmony with tiktoken 0.12.0, 1.6.0 splits, train medians; [complexity.md](../evidence/round3/complexity.md)).** Every token median meets its ROUND3-SPEC target. Tokens (target in brackets): a-code dispute 1,818 (1,500), settlement_break 1,395 (1,200), MCC 520 (500); a-extract dispute 1,846 (1,500), settlement 1,471 (1,200), descriptor 46 (single-line format kept, as the spec says); b-code complaint_uk 1,008 and complaint_us 978 (900), lob 2,732 and peril 2,758 (2,500); b-extract complaint 1,103 (900), FNOL 749 (700), KYC and loan 2,490 (2,000), submission 2,671 (2,500). The thinnest margins are b-code complaint_us validation (936), MCC (520 train, 523 validation) and b-extract FNOL validation (726, up from 700). From this round, complexity.json records the SHA-256 of every split it measured, the generator version, the tiktoken version and the hashes of the measuring scripts (T74 question Q62). The round 15 and 16 complexity figures were measured on splits that were never committed because they failed review; they are reproducible byte for byte from commits 7219995 (1.4.0) and ca1ba2e (1.5.0) with seed 20261210, and the earlier versions of complexity.md and .json stay in git history as published.

### Status after round 17

Generator 1.6.0 fails the realism review: 11 unrealistic in 40 against a limit of 4, and 1 wrong gold. The 1.6.0 splits meet every token target, validate and are deterministic, but they are **not committed** and must not be used for training; round-3 training (T83) stays blocked. Generator 1.7.0 has started on every round-17 pattern, with the wrong-gold source rule first.

**Contract ruling on the wrong-gold fix (lead answer Q65, 13 December).** Sealed-v3 gold applies the KYC prompt's source rule literally: a wrapped value's source_document is the earliest document whose text states the exact final value, whatever the document type. A cover note that names the business, or a pay-stub employer header that is the business's exact legal name, counts when it comes earlier in the packet. An upper-case payroll line on a bank statement does not copy the name as written, so it does not state it. Generator 1.7.0 (c975b00) applies this to business_name, loan_amount_requested and note_date; 1.7.1 applies it to loan_purpose as well, so every wrapped field without a per-field rule in the prompt follows one contract (no purpose source moved in a 600-item check, because no earlier document writes the purpose text). The fields the prompt ties to a document (full_name and the identity fields from the identity document; date of birth, address and employer from the application) keep those rules.

## Round 18 (partial): round-3 a-packs, generator 1.7.0, fresh draw (task T82)

**What was built.** The 1.7.0 fixes for the a-pack modules (commits 144deff for disputes, 7898b26 for settlement and MCC) rebuilt a-code and a-extract on 13 December (jobs J915 and J916): 2,400 training and 300 validation packets per pack, 0 validation problems, and `--determinism` matched every digest (train/val, first 8 hex digits: a-code `e53936ac`/`baa3d267`, a-extract `646e7b52`/`4f8b2261`). The fixes, each with a unit test: one card-possession story per dispute, counterfeit claims only for branded clothing and shoes, one sentence per duplicate pair, US dates and salutations in US letters, no doubled sentences, merchant dates never shared; a calendar-break narrative only with an off-cycle intended settlement date, CMIS always alone, no FUTU on or after the settlement date, desk-chat timing that fits the advices, a custodian forward of its own advice; deposits and financing instead of retail boilerplate for big-ticket dealers, chargebacks capped at 0.5% of sales.

**This round is partial.** The b-pack fixes (c975b00 for KYC and FNOL, including the fix for the round-17 wrong gold; d6502a5 for complaints and submissions) were committed, but `--check` on b-extract still reports one balance problem (the quoted-thread noise share is 0.53 in the poor_service class against 0.36 overall), so the b-packs were not rebuilt and were not reviewed. A full 40-item draw is still needed before any split can pass.

**Method.** `review_sample --draw 8` drew a fresh 10 items from each a-pack. Two new blind reviewer agents (AA for a-code, AB for a-extract) worked under the same rules as before: no generator code, no earlier review, no REVIEW.md and no sealed folder. The samples are `packs/review_sample_round3_draw8_<pack>.md`; the tables are in [realism-review-aa.md](../evidence/round3/realism-review-aa.md) and [realism-review-ab.md](../evidence/round3/realism-review-ab.md).

**Result (20 items).** a-code 2 unrealistic, a-extract 1 unrealistic (round 17: 2 and 2); gold 16 correct, 4 debatable, 0 wrong. With 3 unrealistic in the a-packs, draw 8 can pass only if the two b-packs together have at most 1.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 6 | 2 | 10 | 0 | 0 |
| a-extract | 1 | 8 | 1 | 6 | 4 | 0 |
| Total (20 items) | 3 | 14 | 3 | 16 | 4 | 0 |

#### Patterns

- **Multi-merchant dispute stories still read assembled:** "The same happened with Pixelgrove Store: the games console never came" for a second console at another price, with a merchant reply offering a part refund on an order whose tracking says "label created" (a-code-r3train-1156); a run-on letter of slotted claims, "I paid at the counter with my card" for a moving booking, and a bank acknowledgement on a Sunday a day after a posted Saturday letter (-1913).
- **Descriptor (a-extract-r3train-0594):** a 786.77 charge at an in-store movie rental merchant, and name and city fields longer than the fixed widths networks truncate to.
- **Gold, debatable (all in a-extract, where the prompt is loose):** whether a second copy of an attachment and a receipt total belong in a consistency entry (1338; the lead is asked in Q63); whether a pending-screen date can fill an unstated transaction date (0599); whether a WWW descriptor says a charge was online (1402); whether a settled advice's quantity is a stated settled quantity (0295, the Q57 rule).
- **Smaller seams:** online order confirmations carrying a POS "Entry mode" line; the custodian's transaction reference changes on every sese.024; debit statements with card purchases only; retail boilerplate still on an airfield's website.
- **What held:** settlement cycles, latest-advice logic, cancelled references and every gold for settlement and MCC.

### Status after round 18 (partial)

No round-3 split has passed the realism review; the 1.6.0 and 1.7.0 splits in the working tree are **not committed**, and round-3 training (T83) stays blocked. Next: fix the round-18 a-pack patterns above and the b-extract balance problem, rerun the full unit tests, rebuild all four packs with `--determinism`, measure in `.venv-measure`, and review a fresh full draw 9 with new reviewers.

## Round 19: round-3 packets, generator 1.7.1, fresh draw (task T82)

**What was built.** Generator 1.7.1 (commits 211ad73, 38ec42b and 4f81aea, on top of the 1.7.0 commits 144deff, 7898b26, c975b00 and d6502a5) rebuilt all four packs on 13 December: b-extract (job J946), b-code (run in the session because the repo's six-job limit was reached) and the two a-packs (job J953). Each pack has 2,400 training and 300 validation packets, 0 validation problems and 0 balance problems, and `--determinism` built each pack twice more in memory with matching digests (train/val, first 8 hex digits of the row digest: a-code `5b7a6228`/`4a2f0089`, a-extract `20a41343`/`596144b0`, b-code `9924b54b`/`b71fe332`, b-extract `39c37024`/`2419c107`). No paraphrase was used. All 241 round-3 unit tests pass (dispute and build 57, KYC 37, the other five modules 147). The fixes, each with a unit test, against the round-18 patterns and the contract answers:

- **Disputes:** a second copy of an attachment is never a source and never listed in a consistency entry (lead answer Q63; the prompt line now says so); goods differ per merchant and a second merchant gets its own sentence; no part refund on a parcel still at "label created"; letters in short paragraphs; payment wording that fits a booked service; bank letters and acknowledgements on bank business days; "Entry mode" only on card-present receipts; varied duplicate and follow-up lines that agree in number; restaurants card-present.
- **Descriptors and MCC:** merchant name and city cut to the 25- and 13-character clearing fields, with gold following the printed text; amounts drawn from per-MCC ranges (a video rental charge stays small); gift-card, returns and sales-tax lines only on retail sellers.
- **Settlement:** the custodian's AcctSvcrTxId stays the same across the status advices of one instruction.
- **KYC:** loan_purpose follows the same earliest-exact-text source rule as the other wrapped fields (lead answer Q65; no source moved in a 600-item check).
- **Balance check (lead answer Q67, disclosed as a change made after the fact).** The 1.7.0 b-extract build flagged one feature: quoted_thread noise at 0.53 in the poor_service class (n=70) against 0.36 overall, a gap of 0.171 against the old fixed 3-sigma tolerance of 0.172. Quoting depends only on the document plan, which is drawn before the class, and an independent 2,400-item sample of the same generator gave 0.33 against 0.32. With about 80 feature-by-class tests per subtask and split, a fixed 3-sigma bound expects about one chance flag per build. The bound is now Bonferroni-corrected, z = inv_cdf(1 - 0.005/m) for the m tests actually run (about 3.8 sigma for 80 tests), with the 0.15 floor kept, identically for every pack and split. Seeds and generator code were not changed for this check. Planted-leak tests (a noise op in one class only, a 0.30 share gap) still fail under the new bound.
- **Caught during the rebuild:** one new duplicate-charge sentence named "the statement", so a filter that drops such sentences beside a pending-transactions screen removed it and left a gold transaction date with no sentence in its source document. `check()` caught it in two items (a-code-r3train-1142, a-extract-r3train-2143) before anything was reviewed; the sentence no longer names the statement, and all 2,160 dispute items pass.

**Method.** `review_sample --draw 9` drew a fresh 10 items per pack. Four new blind reviewer agents (AC for a-code, AD for a-extract, AE for b-code, AF for b-extract) worked under the same rules as before: no generator code, no earlier review, no REVIEW.md and no sealed folder. The samples are `packs/review_sample_round3_draw9_<pack>.md`; the tables are in [realism-review-ac.md](../evidence/round3/realism-review-ac.md), [realism-review-ad.md](../evidence/round3/realism-review-ad.md), [realism-review-ae.md](../evidence/round3/realism-review-ae.md) and [realism-review-af.md](../evidence/round3/realism-review-af.md).

**Result.** In 40 items: gold 37 correct, 3 debatable, 0 wrong; realism 3 realistic, 28 acceptable, 9 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is missed** (round 17: 11 unrealistic and 1 wrong). The a-packs improved (a-code 2, a-extract 0, against 2 and 1 in the round-18 a-pack draw); the b-packs, built at 1.7.x for the first time, did not (b-code 2, b-extract 5). None of the round-18 seams that 1.7.1 fixed came back as an unrealistic finding, but descriptor widths still overflow in places: names with prefixes or store numbers reach 27 to 30 characters on dispute statements, and one descriptor line carries a URL as well as a city (reviewer AD, acceptable items).

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 0 | 8 | 2 | 10 | 0 | 0 |
| a-extract | 0 | 10 | 0 | 8 | 2 | 0 |
| b-code | 1 | 7 | 2 | 9 | 1 | 0 |
| b-extract | 2 | 3 | 5 | 10 | 0 | 0 |
| Total (40 items) | 3 | 28 | 9 | 37 | 3 | 0 |

#### Patterns

- **KYC (b-extract, all 5 unrealistic).** A joint household bank statement is attached to co-applicants who give different home addresses in different states, with both payrolls, one rent and local spending (2251, 0172, 1297). Owner titles ignore the ownership certification (two "Owner and managing member" guarantors against one 20% owner; two "Owner and president" against a President and a Treasurer), and owner-officers are paid hourly with overtime, a 60% owner earning half a 30% owner's pay (1297). An HR employment letter dated on a Saturday (0740). A purpose of "Consolidate two credit card balances" with one card listed and a request above all listed debts, and both applicants named by initials only (0527). "Relocation for a new job" with no new job in the packet (0740, 0172).
- **Complaints (b-code, both unrealistic).** Issue slots still stack into one impossible account: an "auto lease" with a "loan account", a paid-off loan that still shows a balance, a rate changed after signing and a denied preapproval (0269); a changed request ("I now want the payment released") that fits no stated issue (1162). Firm-side documents fall on weekends and holidays (a case note on Easter Sunday, an outbound call on a Sunday, extracts printed at weekends), and a store credit card is used at pharmacies and fuel stations and carries a balance-transfer promotion.
- **Submissions and FNOL.** Two of five broker emails greet the recipient with the sender's own first name ("From: Kit ... Hi Kit"); broker emails on Sundays say "this morning". FNOL estimate lines do not fit the loss (an awning priced as shingles and fence; a snow-sagged flat roof priced as shingles with no structural line).
- **a-extract (0 unrealistic).** The two debatable golds are both transaction_type left UNKNOWN where the packet implies an online order (an order confirmation and a URL descriptor, 1988; "terms you accepted at checkout", 0639): the prompt's "never infer" rule supports UNKNOWN, its "online, card-not-present" wording supports not_point_of_sale. Smaller seams: the MT548 header layout, desk chats with no time zone, padded statement extracts, some dispute statement names longer than the 25-character field, and locale slips on one UK statement.
- **a-code (2 unrealistic).** An MCC website for an emergency ambulance service with office hours, "Appointments recommended; walk-ins welcome" and a large contactless tap (0511): the website lines do not fit an emergency service. A family-use dispute letter that names the teenage son and then says nobody in the household uses the card, and a magazine merchant replying about "the sale in store" (0405). Smaller: a 2.25% bond priced near 111% of face and a cancellation status under an instruction advice (1440); desk chats where one speaker answers her own message (0610, 0769); online merchants that carry the cardholder's own state.
- **What held.** Every pay stub, bank running balance (239 rows over six statements), schedule of values, loss run, foreign-currency line, partial settlement and settlement quantity reconciles; payroll dates follow business-day rules; every peril and line-of-business gold is right; the hard extraction rules (identity document wins, inner document dates, duplicate attachments adding no rows, latest advice) were applied right in every item.

**Complexity (scripts/measure_round3.py in `.venv-measure`, exact o200k_harmony with tiktoken 0.12.0, 1.7.1 splits, job J955; [complexity.md](../evidence/round3/complexity.md)).** Train medians meet every target: a-code dispute 1,804 (1,500), settlement_break 1,397 (1,200), MCC 520 (500); a-extract dispute 1,841 (1,500), settlement 1,469 (1,200), descriptor 45 (single-line format kept); b-code complaint_uk 1,017 and complaint_us 978 (900), lob 2,738 and peril 2,762 (2,500); b-extract complaint 1,097 (900), FNOL 754 (700), KYC and loan 2,497 (2,000), submission 2,675 (2,500). **One validation median misses: b-code complaint_us validation is 822 against 900** (n=75; 1.6.0 was 936). The 1.7.0 complaint changes, first built for b-code in this round, shortened some US files; 1.7.2 must restore the margin with realistic content, not filler. Documents per case: disputes 4.2 to 4.4, settlement 5.1 to 5.4, MCC 2.8, complaints 4.1 to 4.5, FNOL 3.3, KYC 6.7 to 6.8, submissions 4.7. Labels per case: a-code dispute 1.44 (multi-label 30.5%), settlement_break 1.23 (23.1%); b-code peril 5.6 (86.3%), lob 1.6 (42.3%), complaints 2.15 to 2.26 (about 66%).

### Status after round 19

Generator 1.7.1 fails the realism review: 9 unrealistic in 40 against a limit of 4, with 0 wrong gold, and the b-code complaint_us validation token median misses its target. The a-packs are close (a-extract 0 unrealistic) but the b-packs are not (KYC 5 of 10). The 1.7.1 splits validate and are deterministic but are **not committed**, and round-3 training (T83) stays blocked. Generator 1.7.2 has started on the b-pack patterns above (complaints and submissions, KYC, FNOL). Next: finish 1.7.2, restore the complaint_us validation margin, run the full unit tests, rebuild all four packs with `--determinism`, measure in `.venv-measure`, and review a fresh full draw 10 with new reviewers.

**Update, same session.** The 1.7.2 fixes for every draw-9 pattern are committed with unit tests (806b5b3 KYC, b57e69a FNOL, f6d1876 complaints and submissions, 89d11ef MCC and disputes), and the version is 1.7.2. Job J973 rebuilds all four packs with `--determinism` and measures them; job J974 runs the full unit tests. Two items remain open before draw 10:

- **A structural noise correlate in b-code lob.** In 1,200 independent lob items, valuation_date_mismatch noise appears in 45% of multi_line packets against 22% of single_line ones (0.31 overall). Multi-line submissions carry more loss runs, so they get more chances of a mismatched valuation date. The balance check does not flag it because the gap (about 0.14 from the overall share) sits under the 0.15 absolute floor, which was there before the Q67 change. It is a real correlate a model could learn, so 1.7.2 must draw the noise once per packet, independent of the number of loss runs, and the next build must show the class shares level.
- **The complaint_us validation token median** (822 against 900), to be restored with realistic content.

**Update, session of 13 December (01:00 local).** J973 (1.7.2: rebuild, `--determinism`, measure) and J974 (255 unit tests) passed, but the complaint_us validation median was still short, so 1.7.2 went no further. Generator 1.7.3 fixes both open items:

- **b-code lob valuation noise:** the older valuation is drawn once per packet (35%): on the second run when there are two, else on the only run, which then predates the email by months. In 1,200 independent lob items the share is now 0.33 multi_line against 0.37 single_line (was 0.45 against 0.22). New unit test.
- **US debt-collection files:** the collector now prints its collection account summary for the complaint file, as banks print the account history. It shows the client, the debt type, the placement file dates and the Regulation F itemization (12 CFR 1006.34(c)(2)), with the letters and checks on file. It names no call or credit report. It is left out after a garnishment, and it lists no letter when the customer disputes a letter or notice. The median for these files rose from about 550 to 744 tokens. New unit test.

## Round 20: round-3 packets, generator 1.7.3, fresh draw (task T82)

**What was built.** Generator 1.7.3 (1.7.2 plus the two fixes above) rebuilt all four packs on 13 December (job J984): 2,400 training and 300 validation packets per pack, 0 validation problems per pack. `--determinism` built each pack twice more in memory, and every digest matched (train/val, first 8 hex digits: a-code `de990006`/`1b72b705`, a-extract `f023ff44`/`9ec67b72`, b-code `cbe499fe`/`5649580d`, b-extract `8c843b17`/`69f1bb8c`). The a-packs are byte-identical to 1.7.2 apart from the version stamp. No paraphrase was used. Unit tests (job J985): 256 of 257 pass. The failure is `test_loss_descriptions_vary_and_fit`: the new rng stream of the lob fix gave one b-extract submission 4 "Customer slipped on ice at entrance" rows in 11, against a limit of 3.

**Method.** `review_sample --draw 10` drew a fresh 10 items per pack. Four new blind reviewer agents (AG for a-code, AH for a-extract, AI for b-code, AJ for b-extract) worked under the same rules as before: no generator code, no earlier review, no REVIEW.md and no sealed folder. The samples are `packs/review_sample_round3_draw10_<pack>.md`. The tables are in [realism-review-ag.md](../evidence/round3/realism-review-ag.md), [realism-review-ah.md](../evidence/round3/realism-review-ah.md), [realism-review-ai.md](../evidence/round3/realism-review-ai.md) and [realism-review-aj.md](../evidence/round3/realism-review-aj.md).

**Result.** In 40 items: gold 38 correct, 1 debatable, 1 wrong. Realism: 6 realistic, 25 acceptable, 9 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is missed** (round 19: 9 unrealistic and 0 wrong).

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 6 | 2 | 10 | 0 | 0 |
| a-extract | 2 | 7 | 1 | 9 | 0 | 1 |
| b-code | 1 | 5 | 4 | 10 | 0 | 0 |
| b-extract | 1 | 7 | 2 | 9 | 1 | 0 |
| Total (40 items) | 6 | 25 | 9 | 38 | 1 | 1 |

#### Patterns

- **Wrong gold (a-extract-r3train-2217).** A paid-by-other-means claim says "The cashier said the card payment had failed, so I paid cash". That is a card-present attempt in store, so the prompt gives point_of_sale from the letter, but gold left transaction_type UNKNOWN. The generator added the cashier line after it had decided which claims state their type.
- **Complaints (b-code, all 4 unrealistic).** Two cues of the same code stand side by side and contradict each other: "only gave back half" then "won't refund me" (0081), "discharged" then "paid off years ago" (0040), "stuck while they verified me" then "the system was down" (1985). Cues of different codes clash with the customer's situation: "lost my job" then "take time off work" (0573). Cue phrases keep a third-person voice in messages to the firm. Impact and remedy lines are shared between the US and UK templates, so British wording appears in US files. Account prints sometimes end before the disputed event. The new collector summary on 0040 shows the last payment in 2025, so it contradicts "paid off years ago" (a 1.7.3 seam: the summary does not yet follow what the customer says about the debt's age).
- **Disputes (a-extract 0175).** One rental firm carries a fraud claim ("someone must have used my details to buy online") and a no-show booking in the same packet. The same stock sentence is used for two claims.
- **Settlement (a-code 0378).** A counterparty "NOT SET UP AT AGENT" fail follows an earlier PEND//CMON. A static-data break is found before matching, and CMON needs a matched instruction.
- **MCC (a-code 0417).** A local newsagent with 0% card present and about 5,500 mail or phone sales a month at $5, and a MOTO sample on a Saturday when the phone line is closed.
- **FNOL and KYC (b-extract 0271, 0576).** FNOL slot lines are attached to stories they do not fit: "A neighbor called us about it while we were out" for paint on one sofa inside a condo, and "we do not know yet how much of the contents is damaged" for one $400 sofa. A $646,000 small business term loan to a data services LLC for "New car purchase", with the 60% owner neither guarantor nor identified.
- **Debatable (b-extract 2355).** The kyc_loan prompt says date_of_birth comes from the application, while the general rule allows UNKNOWN only when no document states the fact. When the application says "(not provided)" and the ID prints the date of birth, both readings hold. The prompt should say which rule wins (a question for the lead).
- **What held.** Every SOV row and total, every loss-run term summary and total, every pay stub, running balance and itemization reconciles. Every date of loss falls in its term. All peril, line-of-business, MCC, settlement and complaint codes are correct and in the prompt's order. Settlement timelines are sorted by timestamp. Consistency entries follow their rules in every extraction item.

**Complexity (scripts/measure_round3.py in `.venv-measure`, exact o200k_harmony with tiktoken 0.12.0, 1.7.3 splits, job J984; [complexity.md](../evidence/round3/complexity.md)).** Train medians meet every target (b-code complaint_us 988, was 978). **b-code complaint_us validation is 857 against 900** (1.7.1: 822). The cause is structural, not chance alone. Four US complaint families have no account record: debt collection (now 744 with the collector summary), debt or credit management (547 train median), credit reporting (575) and prepaid cards (589). The other seven families are 1,040 to 1,260. The validation split drew more of the three families with no record (27 of 75, 36%, against 26% of train). Other figures are as in round 19.

### Status after round 20

Generator 1.7.3 fails the realism review (9 unrealistic, 1 wrong gold in 40), and the complaint_us validation median is still short. The 1.7.3 splits validate and are deterministic but are **not committed**, and round-3 training (T83) stays blocked. Work in progress for 1.7.4 (in git, not yet built): the cashier line now states point_of_sale for the claims it covers (fixes the wrong gold); a merchant never carries two different claims in one packet; a pre-matching settlement break is reported from the first advice and never pairs with a post-matching reason; small-ticket trades (ticket range up to $60) are never remote, and MOTO samples fall on weekdays; a loss wording appears at most max(3, n/3) times in one run. Each has a unit test; job J988 runs the full suite. Still open for 1.7.4: same-code complaint cues that contradict each other and situation clashes across codes; US and UK impact lines; the collector summary following what the customer says about the debt; FNOL slot lines tied to the peril and the setting; KYC loan purpose that fits the product and every 25% owner identified; an account record (or other realistic document) for the debt-management, credit-reporting and prepaid families to restore the validation median; and the date_of_birth prompt question. Then rebuild with `--determinism`, measure, and review a fresh full draw 11 with new reviewers.

**Update, same session.** The date_of_birth question (b-extract-r3train-2355) is resolved by the lead (answer Q70): the field rule wins (option A), so applicant date_of_birth comes only from the application and is UNKNOWN when the application says "(not provided)". The gold was correct, and the prompt stays unchanged because it is shared verbatim with the sealed-v3 evaluation prompt. Draw 10 therefore stands at 38 correct, 1 wrong (2217) and 1 debatable item since resolved as correct. Further 1.7.4 work in progress, each with a unit test: business loans buy business vehicles ("Purchase of two service vans", USD 60,000 to 280,000) and never "New car purchase", "Wedding costs" or other personal purposes; an owner who is not a guarantor holds less than 25% (0576); the household's own accidental damage gets no "a neighbor called" line and no "how much of the contents" line, and a neighbor reports only a leak, a fire, a break-in or storm damage (0271). The dispute test that checks a point_of_sale source now accepts "cashier" as an in-person cue.

## Round 21: round-3 packets, generator 1.7.4, fresh draw (task T82)

**What was built.** Generator 1.7.4 adds the draw-10 fixes listed above and these complaint changes (commits d9162de, 5c12f2a, e29f417, c989c06): one cue per code (a second cue of the same code told a different story); at most one impact line per file, and none about time off work for a customer who has lost their job; US wording for the impact lines; a refused application never sits beside an existing-account story, and a transfer held for identity checks never sits beside an outage; account prints run to the last message that raises a problem, start at least 10 days before the event, and repeat salary, bills and payments across the whole period; an identity or monitoring service the customer never agreed to shows its fee on the print. Two US families that had no account record now have one: prepaid files carry the prepaid system's print (loads, purchases and the available balance; fee rows only for the fees the customer raises; no print when there is no card, no activity or an overdraft), and debt relief files carry the program record (enrolled debts, none settled, dedicated account deposits; fees, extra drafts and a cancellation only when the customer raises them). Credit reporting files still have no record.

Builds: a-code and a-extract by job J989 and b-extract by J990 (at d9162de), b-code by J998 (at c989c06). The later commits change only US code-mode complaint output: J999 rebuilt b-extract in memory at c989c06 and matched J990's digests, and the a-packs use no changed module. Every pack has 2,400 training and 300 validation packets and 0 validation problems, and `--determinism` matched every digest (train/val, first 8 hex digits: a-code `ff1c5e1e`/`fdcc0f51`, a-extract `763dc616`/`4c198365`, b-code `09a6c1be`/`1863a968`, b-extract `4e76f4a9`/`f509aee1`). No paraphrase was used. Unit tests: J992 (d9162de) 262 of 263 pass; its failure (an identity service fee missing from the print once one cue per code dropped the "charged" wording) is fixed in e29f417. J1000 (c989c06) failed two test heuristics, not generator behaviour: the firm check matched "Card Services" as a creditor inside the new program record, and a print-size bound of 3,200 characters predates prints that run to the last raised problem. Both tests were adjusted and J1001 passes all 54 complaint tests.

**Method.** `review_sample --draw 11` drew a fresh 10 items per pack. Four new blind reviewer agents (AK for a-code, AL for a-extract, AM for b-code, AN for b-extract) worked under the same rules as before: no generator code, no earlier review, no REVIEW.md and no sealed folder. The samples are `packs/review_sample_round3_draw11_<pack>.md`. The tables are in [realism-review-ak.md](../evidence/round3/realism-review-ak.md), [realism-review-al.md](../evidence/round3/realism-review-al.md), [realism-review-am.md](../evidence/round3/realism-review-am.md) and [realism-review-an.md](../evidence/round3/realism-review-an.md).

**Result.** In 40 items: gold 36 correct, 4 debatable, 0 wrong. Realism: 11 realistic, 21 acceptable, 8 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is missed** (round 20: 9 unrealistic and 1 wrong). The a-packs pass on their own (0 unrealistic in 20); every unrealistic item is a complaint file except one FNOL file.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 1 | 9 | 0 | 10 | 0 | 0 |
| a-extract | 6 | 4 | 0 | 10 | 0 | 0 |
| b-code | 3 | 2 | 5 | 8 | 2 | 0 |
| b-extract | 1 | 6 | 3 | 8 | 2 | 0 |
| Total (40 items) | 11 | 21 | 8 | 36 | 4 | 0 |

#### Patterns

- **Account prints contradict the complaint (b-code 1086, 0973, 1615, 2061; b-extract 1276, 1281).** Overdraft complaints come with an account that is thousands in credit and never overdrawn, because the print rule says "never overdrawn". UK files show one flat "Unarranged overdraft fee", which reviewer AM says UK banks may not charge since the FCA's April 2020 overdraft pricing rules (one interest rate, no fixed fees; UNVERIFIED here, source not yet checked), and the overdraft interest the customer complains about never appears. A double-posted debit card payment is raised on a savings account whose print has no card activity. A customer says "my salary is paid into this account" and the print shows no salary; fees complained of are absent. Savings interest jumps from 2.54 to 11.77 on similar balances.
- **Issues that do not fit the product (b-extract 1276, 1281; b-code 1615).** Credit reporting errors and collector calls land on savings and checking accounts in credit; "a checking account was opened in my name despite my freeze" sits on the customer's own salary account.
- **Timeline seams.** "Pending for hours" (an FCA-FPS-02 cue) beside a call about the same payment 19 days earlier (1770); a letter that complains of "a standard letter" before the firm's first written reply (1281).
- **Debatable gold.** The stock line "I was told there was nothing they could do" reads as a service complaint, but extraction gold never codes it (1276, 1281). Two code items have a cue that fits a neighbouring label: a 37.08 GBP premium for "accidental damage" without naming a gadget (1761, GAD-01 against BC-02), and "they promised to cut my debt in half" (0308, DCM-005 against DCM-001).
- **FNOL (b-extract 0594).** A contents-only renters theft claim carries an 11,000 contractor repair estimate for a door the landlord owns.
- **What held.** Every running balance, schedule of values, loss-run term summary and total, pay stub and the new debt program record reconcile. Payment dates roll over UK weekends and US holidays. Code order follows the prompt in every complaint (UK main reason first, US first raised). Disputes, settlement and MCC gold was correct in all 20 a-pack items.

**Complexity (scripts/measure_round3.py in `.venv-measure`, exact o200k_harmony with tiktoken 0.12.0, 1.7.4 splits, job J998; [complexity.md](../evidence/round3/complexity.md)).** Every token median now meets its target on both splits. b-code complaint_us validation is **959** against 900 (round 20: 857), training 1,043; complaint_uk is 961.5 training and 938 validation (one cue per code shortened UK files: 1,016.5 and 1,099 before); b-extract FNOL is 755.5 and 726 against 700. The prepaid print and the debt program record lifted the two shortest US families (debt relief files from about 550 to about 1,100 tokens in a 700-item check).

### Status after round 21

Generator 1.7.4 fails the realism review (8 unrealistic, 0 wrong gold in 40) but meets every complexity median. The 1.7.4 splits validate and are deterministic but are **not committed as final**, and round-3 training (T83) stays blocked. Work for 1.7.5: overdraft complaints get a print that is overdrawn, with UK overdraft interest and no flat unarranged fee, and US overdraft fees only where the customer raises them; prints show the item the customer raises (double posting, salary, fee) or the file gets no print; a savings account never carries card, overdraft or credit reporting issues (the product becomes a checking or current account); "pending for hours" never sits beside an earlier call about the same payment; savings interest follows the balance; US payroll is biweekly. Then rebuild b-code and b-extract with `--determinism`, measure, and review a fresh full draw 12.

## Round 22: round-3 packets, generator 1.7.5, fresh draw (task T82)

**What was built.** Generator 1.7.5 (commit c0e6f3c) adds the draw-11 complaint fixes: an overdraft complaint gets an overdrawn print (a customer stuck in the overdraft never gets back into credit); UK prints charge overdraft interest and never a flat unarranged overdraft fee, US prints an overdraft fee; one print row per charge type; a savings account never carries a card, overdraft, cheque or credit report story (the product becomes a checking account) and never a salary line; the "pending for hours" cue is not used; US payroll is biweekly. Jobs J1002 (b-code), J1003 (b-extract) and J1004 (a-code and a-extract) rebuilt every pack: 2,400 training and 300 validation packets per pack, 0 validation problems, and `--determinism` matched every digest (train/val, first 8 hex digits: a-code `ff1c5e1e`/`fdcc0f51`, a-extract `763dc616`/`4c198365`, both identical to 1.7.4; b-code `5ce19a60`/`8d005efb`; b-extract `6c1ee708`/`a4b3122b`). No paraphrase was used. Unit tests: J1000 on 1.7.4 passed 262 of 264, and both failures were test heuristics fixed in d606523 (J1001: 54 of 54 complaint tests pass); J1005 passed the full suite on 1.7.5: 265 of 265.

**Method.** `review_sample --draw 12` drew a fresh 10 items per pack. Four new blind reviewer agents (AO for a-code, AP for a-extract, AQ for b-code, AR for b-extract) worked under the same rules as before. The samples are `packs/review_sample_round3_draw12_<pack>.md`; the tables are in [realism-review-ao.md](../evidence/round3/realism-review-ao.md), [realism-review-ap.md](../evidence/round3/realism-review-ap.md), [realism-review-aq.md](../evidence/round3/realism-review-aq.md) and [realism-review-ar.md](../evidence/round3/realism-review-ar.md).

**Result.** In 40 items: gold 38 correct, 2 debatable, 0 wrong. Realism: 12 realistic, 21 acceptable, 7 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is missed** (round 21: 8 unrealistic, 0 wrong). Gold has now been free of errors in two full draws.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 6 | 4 | 0 | 10 | 0 | 0 |
| a-extract | 3 | 6 | 1 | 9 | 1 | 0 |
| b-code | 3 | 4 | 3 | 10 | 0 | 0 |
| b-extract | 0 | 7 | 3 | 9 | 1 | 0 |
| Total (40 items) | 12 | 21 | 7 | 38 | 2 | 0 |

#### Patterns

- **Supporting records that do not fit the story (b-code 0006, 2192, 0849; b-extract 0127, 0109, 0059).** A packaged account's monthly fee changes from 22.07 to 16.41; card protection costs 59.09 a month; a print runs past the date the bank closed the account and shows card purchases after it (0127, a 1.7.4 seam: prints now run to the last raised message, but a closed account's print must stop at the closure); a workers' compensation loss run closes a repetitive strain claim with 122,481.47 paid 14 days after the loss, and two open lost-time claims show nothing paid after 3 to 4 months; a "beam collapse" FNOL estimate has no beam, framing or shoring line and a 6.25% tax rate that is not North Carolina's. A debt relief dedicated account goes overdrawn to pay a fee (1113, acceptable).
- **Stories that do not fit the account named (b-code 0849).** The letter names an open checking account, but both issues are about other accounts; a US case note says "Vulnerability check completed" (UK wording).
- **Timelines.** A chasing email arrives before the post room logs the letter (0849, 0275); salary and debit dates drift without a weekend reason (0006, 1780); a stolen card is not blocked for 17 days while two other disputes are raised (a-extract 0535).
- **Debatable gold.** A service complaint ("a promised same-day callback never came", "make call after call") is not coded as a second poor_service issue (b-extract 0127); a consistency entry lists the receipt but not the cardholder's letter, which states the same amount (a-extract 1218).
- **What held.** All a-code gold, every settlement timeline and cycle, every running balance (117 rows in b-code alone), schedule of values, loss-run subtotal, pay stub and estimate line reconciles; code order follows the prompt in every complaint; the new overdrawn prints, debt program records and prepaid prints raised no gold problem.

**Complexity (scripts/measure_round3.py in `.venv-measure`, exact o200k_harmony, 1.7.5 splits, job J1006; [complexity.md](../evidence/round3/complexity.md)).** Every token median meets its target on both splits: b-code complaint_us 1,054.5 training and 968 validation, complaint_uk 963.5 and 972 (target 900); b-extract FNOL 755.5 and 726 (700); a-code MCC 520.5 and 524 (500); every other subtask well above its target.

### Status after round 22

Generator 1.7.5 fails the realism review (7 unrealistic, 0 wrong gold in 40) and meets every complexity median. The splits validate and are deterministic but are **not committed as final**, and round-3 training (T83) stays blocked. Work for 1.7.6: a print of an account the bank closed stops at the closure date; packaged-account fees are fixed per month and card protection is priced per year at a realistic level; a print shows the item the customer complains about (wire, exchange-rate debit, the debiting company) or the file gets no print; recurring debits keep their day of the month unless a weekend or holiday moves them; a chasing message never predates the post-room log of the letter it chases; US case notes use US wording; workers' compensation loss runs keep lost-time claims open and paid in line with their age; FNOL estimates price the damage named (a beam for a beam collapse) with the state's tax rate; a debt relief dedicated account never goes negative; the poor_service line in extraction files either becomes a coded issue or reads as no complaint. Then rebuild with `--determinism`, measure, and review a fresh full draw 13. The untuned-base measurement on the round-3 validation split (labs/round3/run_base.sh, a bounded Managed Compute deployment) runs on the build that passes.

**Update, same session.** 1.7.6 work in progress (in git, not yet built; commits deb160f and 48fa821, each with a unit test): bills keep their day of the month; a packaged account carries one fixed monthly fee; a debt relief dedicated account never goes negative (deposits at least 150, the enrollment fee in instalments); US case files carry no UK vulnerability note; a print of an account the firm closed stops at the closure, which is the latest issue date in extraction files. Still open for 1.7.6: a realistic card protection premium; prints that show the wire, exchange-rate or debiting-company item complained of (or no print); chasing messages that never predate the post-room log; the account a US letter names matching its issues; workers' compensation loss runs that keep lost-time claims open and paid in line with their age; FNOL estimates that price the damage named, with the state's tax rate; the poor_service line in extraction files; stacked unrelated dispute stories (a-extract 0535).

## Round 23: round-3 packets, generator 1.7.6, fresh draw (task T82)

**What was built.** Generator 1.7.6 (commits deb160f, 48fa821, eb8c93d and b1b1922, each with unit tests) adds the draw-12 fixes. Complaints: bills keep their day of the month; a packaged account carries one fixed monthly fee; a debt relief dedicated account never goes negative; US case files carry no UK vulnerability note; a print of an account the firm closed stops at the closure; monthly premiums sit at the product's market level (card protection 2.50 to 4.50 a month); no "system error that would be fixed" line unless an issue is a charge, payment or service fault; account prints show the company debits complained of, and transfer prints show the payment complained about with the wire fee and currency where it went abroad; the post room logs a letter within two business days and nothing chases it before then; report and other-account stories never name the salary account; extraction files with no poor_service issue carry no broken callback or "call after call" line. Disputes: a stolen card is reported and blocked in the first contact, never shares a case with family use, and a theft case has at most one other kind of problem. FNOL: collapse estimates price the member that failed, with shoring; sales tax comes from the loss state's approximate combined rate (the rate table is UNVERIFIED against a tax source); photo captions show the damage; no party shares a name with the insured. Submissions: loss-run status and paid amounts follow claim age (no closure within 60 days, 365 for gradual injuries, 180 for large claims; open lost-time claims older than 30 days show indemnity paid), and safety notes fit the trade.

Builds: J1010 (a-code and a-extract), J1011 (b-code) and J1012 (b-extract) built every pack from the 1.7.6 code: 2,400 training and 300 validation packets per pack, 0 validation problems, and `--determinism` matched every digest (train/val, first 8 hex digits: a-code `487a867f`/`5b639cad`, a-extract `408da746`/`f2db3325`, b-code `9262c025`/`db6f610a`, b-extract `76a7a1fe`/`21f4b36d`). J1010 ran before the version line and the FNOL, submission and complaint changes were committed in b1b1922. Those changes do not touch the a-packs' modules (dispute, settlement, merchant), and the a-pack manifests already record version 1.7.6. No paraphrase was used. Unit tests: J1013 passed the full suite on b1b1922: 274 of 274.

**Method.** `review_sample --draw 13` drew a fresh 10 items per pack. Four new blind reviewer agents (AS for a-code, AT for a-extract, AU for b-code, AV for b-extract) worked under the same rules as before: no generator code, no earlier review, no REVIEW.md and no sealed folder. The samples are `packs/review_sample_round3_draw13_<pack>.md`. The tables are in [realism-review-as.md](../evidence/round3/realism-review-as.md), [realism-review-at.md](../evidence/round3/realism-review-at.md), [realism-review-au.md](../evidence/round3/realism-review-au.md) and [realism-review-av.md](../evidence/round3/realism-review-av.md).

**Result.** In 40 items: gold 35 correct, 5 debatable, 0 wrong. Realism: 12 realistic, 24 acceptable, 4 unrealistic. **The target (at most 4 unrealistic and 0 wrong gold in 40) is met** (round 22: 7 unrealistic, 0 wrong). Gold has now been free of errors in three full draws.

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 6 | 2 | 8 | 2 | 0 |
| a-extract | 4 | 6 | 0 | 9 | 1 | 0 |
| b-code | 5 | 4 | 1 | 8 | 2 | 0 |
| b-extract | 1 | 8 | 1 | 10 | 0 | 0 |
| Total (40 items) | 12 | 24 | 4 | 35 | 5 | 0 |

#### Patterns

- **The four unrealistic items.** A settlement break adds LATE ("market deadline missed") after the instruction matched on trade date, beside a suspension narrative (a-code 1742; the gold follows the reason-block rule, but a practitioner would code the suspension alone). An MCC catalogue applies vehicle-sale wording (deposits, closing, titles) to a riding gear and parts line (a-code 0999). A UK debit card complaint comes with a credit-card style print ("Payment received", "amount owed") that shows none of the items raised (b-code 2284). A savings account carries a replacement card, monthly fees and a credit-file default (b-extract 0037). Each is a supporting record or slot that does not fit the product.
- **Debatable gold (5).** The prompt list labels both 5561 and 5571 as motorcycle dealers, so a motorcycle item has two allowed codes with the same meaning (0999; raised with the lead as Q71: the taxonomy names 5561 "Motorcycle Shops, Dealers" but defines it as trailer and camp dealers). LATE stacked on a matched instruction (1742). An exclusion "I was never told about" with no claim in the file coded as claim outcome rather than non-disclosure (b-code 2190). An "Other transaction problem" code where "money not available when promised" fits (b-code 0098). A prepaid hotel line with a URL coded UNKNOWN for transaction type (a-extract 1465).
- **What held.** Every amount, price per unit, partial settlement, FX line, running balance, schedule of values, state subtotal, loss-run term summary and pay stub reconciles in all 40 items. Settlement dates are the right T+1 or T+2 on business days. Direct debits and payroll roll to Monday when the usual day is a weekend. Code order follows the prompt in every complaint. The new FNOL collapse estimate, loss-run ages and stolen-card notices raised no problem.
- **Template feel that remains (acceptable).** Stacked issue sentences with stock links in complaint letters; two unrelated dispute stories on one card (each plausible alone); loss-run causes from a small phrase bank that do not always fit the region or occupancy; a General Liability premium of 1,268,300 on 1M/2M limits (b-extract 2257); prompt wording "balances are not issue amounts" beside a settled debt's balance used as an amount (b-extract 1661).

**Complexity (scripts/measure_round3.py in `.venv-measure`, exact o200k_harmony with tiktoken 0.12.0, 1.7.6 splits, job J1018; [complexity.md](../evidence/round3/complexity.md)).** Every token median meets its target on both splits: b-code complaint_us 1,053.5 training and 994 validation, complaint_uk 964 and 950 (target 900); b-extract FNOL 757.5 and 751 (700); a-code MCC 520.5 and 524 (500); every other subtask well above its target.

### Status after round 23

Generator 1.7.6 passes the realism review (4 unrealistic, 0 wrong gold in 40) and meets every complexity median. The splits validate, are deterministic by seed and are committed as final with their SHA-256 hashes in each `data/packs/<pack>/round3/manifest.json`. They are handed to round-3 training (T83). Known limitations carried forward, not fixed in 1.7.6 so that the trained splits stay the reviewed ones: LATE can stack on an instruction matched on trade date (settlement code task); big-ticket MCC parts lines can carry vehicle-sale wording; a UK debit card complaint can get a credit-card style print; a savings account can still carry card or credit-file slots in extraction files; the 5561 label question (Q71) is with the lead. Next: the untuned-base measurement on the round-3 validation split (labs/round3/run_base.sh, a bounded Managed Compute deployment).

**Update, same session: generator 1.7.7 (a-code MCC only).** The lead approved the 5561 fix (Q71): card-network MCC lists name 5561 camper, recreational and utility trailer dealers and 5571 motorcycle shops and dealers (sources cited by the lead in Q71 are secondary mirrors; the primary Visa and Mastercard lists were not opened, so this stays UNVERIFIED against a primary source). The round-3 a-code prompt line now reads "5561: Camper, Recreational and Utility Trailer Dealers". In round 3 only, the merchant module overrides the shared taxonomy entry with trailer cues and trading names, so 5571 is the only motorcycle code. The shared `data/taxonomies/irs_mcc.json` is unchanged, so rounds 1 and 2 stay untouched. Job J1023 rebuilt a-code with `--determinism` (0 problems; train/val digests `5c73ff20`/`69680042`). The change touches exactly 2 packets (1 training and 1 validation item that had gold 5561 with motorcycle text, now trailer dealers) and the system prompt line in every MCC packet; no other packet changed. The lead checked the sealed-v3 a-code gold and found no item with gold 5561 or 5571. In-memory builds under 1.7.7 reproduce the committed a-extract, b-code and b-extract digests, so those packs keep their 1.7.6 manifests. The base check J1022 reads each pack when it reaches it and had not started scoring when a-code was rebuilt, so it scores the 1.7.7 a-code split. A re-measure on the 1.7.7 splits leaves every median as reported above (a-code MCC 520.5 training and 524 validation). New SHA-256 hashes are in data/packs/a-code/round3/manifest.json (train.jsonl 339806a53321..., val.jsonl 36879ab46856...). Unit tests: J1024 passed the full suite on 1.7.7 (f59badc): 275 of 275.

## Round 24: review round 2 findings, untuned-base check and known deviations (task T82)

This round answers the second T82 review (findings F524 to F533 and F550 to F552). It adds no new realism draw; draw 13 (round 23) stays the review of record for every packet that 1.7.8 leaves unchanged.

### Generator 1.7.8: gold fixes from review round 2

Five defects found in review, each fixed with a regression test and a new `check()` rule. No random draw was added, removed or reordered, so every packet the fixes do not touch is byte-identical to 1.7.6 / 1.7.7.

| Finding | Defect | Fix | Packets changed (train / val) |
|---|---|---|---|
| F527 | A complaint whose body leaves the product out could still have the subject "Problem with my <product>", while the gold said UNKNOWN | The subject states the product, so the gold takes it from document 1; `check()` rejects an UNKNOWN product that a document states | b-extract gold only: 3 / 1 (train 0151, 1818, 2100; val 0269) |
| F528 | A coding file could leave the product out, so nothing in it supported the code's product family (b-code val 0269, coded credit reporting) | Only extraction files may leave the product out; every coding file states it in document 1; `check()` requires the first code's product family in the text | b-code text: 40 / 10 (val 0061, 0145, 0160, 0197, 0199, 0214, 0245, 0253, 0269, 0285); no code changed |
| F529 | A transaction added in a later contact took its Reg E / Reg Z clocks from the first contact, so a deadline could fall before the customer raised it (a-extract val 0000) | Each transaction's clocks start at the contact that first names it; the rules row records that date when it differs. Rules stay in `meta.rules`, never in a target | meta only: a-extract 149 / 13, a-code 105 / 9 (with F552) |
| F530 | An ATM receipt printed the withdrawal date but did not register it as evidence, so the date could be UNKNOWN | The receipt's date and amount are claims (the statement still wins when both state them) | none in the committed splits (as the review found); generator reproduction seed 1771 now gives 2026-03-03 |
| F552 | A cardholder's email forwarding a merchant reply is a contact with the bank, but the gold notice ignored it when it came first | Forwarding emails count as notice candidates; the earliest contact sets `notice_date` and `notice_channel` (a same-day tie keeps the first contact) | a-extract gold: 28 / 3 (val 0025, 0176, 0225) |

Edge cases left as they are (text unchanged): in a 2,000-packet probe, 1.2% of dispute packets take the notice from a forwarding email; in 0.4% the forwarded merchant reply is later replaced by a newer one; the forward line "Please see their reply below for my case" can come before any case exists, which reads oddly but does not make the gold wrong.

Builds: J1041 (a-code and a-extract), J1042 (b-code) and J1043 (b-extract) built every pack from the 1.7.8 code: 2,400 training and 300 validation packets per pack, 0 validation problems, and `--determinism` matched every digest (train/val, first 8 hex digits: a-code `78e098ac`/`70bbe151`, a-extract `a24e4fa8`/`b5be3a39`, b-code `a9b54de7`/`e18f2dac`, b-extract `1df1cf09`/`6d9f556d`). The a-pack digests equal those of the in-memory comparison build made while fixing. J1045 then ran `--verify-written` on the files on disk: 0 problems in all 10,800 packets. The a-code validation chats (`val.jsonl`) are byte-identical to 1.7.7; only their meta rows changed. Unit tests: J1044 passed the full round-3 suite on the 1.7.8 code: 284 of 284 (275 before, plus the new dispute and complaint regressions). No paraphrase was used. Draw 13 stays the realism review of record: 1.7.8 changes gold or meta only, except the product line now written into 50 b-code complaint files, which is the same line every other coding file already carries.

**Targeted gold audit (lead decision O25).** `scripts/audit_round3_gold.py 3a003f0^` compares every 1.7.8 split with the 1.7.6 / 1.7.7 build and checks each changed target against its packet text, independently of the generator's `check()` ([gold-audit-1.7.8.json](../evidence/round3/gold-audit-1.7.8.json)). Counts (train / val): a-extract targets 28 / 3, each now the earliest dated customer-to-bank contact with the matching channel and document, and only `notice_date` and `notice_channel` changed; b-extract targets 3 / 1, each product stated in its source document; b-code packet text 40 / 10 with no target changed; meta changed with the same target in a-code 105 / 9, a-extract 121 / 10 and, inside the b-code text changes, 11 / 1. No packet text changed in a-code, a-extract or b-extract. Problems: 0. The per-transaction clocks (F529) are checked by the generator's `check()` and the hand-worked rules tests, not by this audit.

**Validation of the written files (F532).** `build.py --check` builds in memory and writes nothing, and its description now says so. A new `--verify-written` option reads the files on disk: SHA-256 and sizes against the manifest, each chat record against its meta row and the current system prompt, the row digest, then the schemas, `check()` rules and the balance check. On the committed 1.7.6 b-extract split it found exactly the four F527 packets.

**Scorer (F531).** An invalid output, or a list that is missing or is not a list, now scores 0 row F1 even when the gold list is empty; only an explicit empty list earns the empty-list match. Three new tests; `labs/round3/tests/test_score.py` passes 6 of 6.

**Paraphrase (F526).** No paraphrase was applied, by design. Every round-3 packet comes from the code templates, and each manifest says so (`"paraphrase": "none: ..."`), so the round-2 paraphrase checks did not run and did not need to.

### Untuned-base check on the round-3 validation split (F525, F550, F551)

Untuned gpt-oss-20b on Managed Compute, bounded deployment `fsi-lab01-r3base-82b` (one A100, created 08:54:43 UTC, deleted 10:58:22 UTC by its lifecycle job J1021; [receipt](../evidence/round3/base/managed-base-deployment-82b.json)). Scoring job J1022 ran 09:18 to 09:53 UTC on the validation split only: 1,200 items, 0 request errors. The a-code pack scored the 1.7.7 split (commit e679217); the other three scored the 1.7.6 split (commit 7916a53). Each result file now records the build it scored (`build`: generator version, val.jsonl SHA-256 and commit). This is a realism check (ROUND3-SPEC acceptance check 5), never a target to tune against.

The scores below are rescored with the F531 scorer fix against the 1.7.8 validation gold (`labs/round3/rescore_base.py`, from the cached raw completions, no new calls). On the 1.7.6 / 1.7.7 splits all 1,200 completions matched their packets and every metric except row F1 was identical to J1022 (commit cf0b760 keeps that rescore). On 1.7.8, 1,190 match: the 10 b-code validation packets whose text F528 changed (0061, 0145, 0160, 0197, 0199, 0214, 0245, 0253, 0269, 0285) are listed as unmatched in the result file and left out of the b-code aggregates, because the base never saw their new text. The 1.7.8 gold changes move a-extract dispute field F1 from 0.743 to 0.742 and b-extract complaint field F1 from 0.915 to 0.916. Row F1 fell where the model's output was invalid or left a list out: a-extract dispute consistency 0.496 to 0.400; b-extract kyc_loan beneficial owners 1.000 to 0.947 and consistency 0.560 to 0.533; complaint consistency 0.876 to 0.849; submission consistency 0.912 to 0.899.

| Pack, subtask | n | Primary metric (base) | Other scores | ROUND3-SPEC base target | Verdict |
|---|---:|---|---|---|---|
| a-extract dispute | 135 | record exact 0.015 | field F1 0.742; transactions row F1 0.084; parsed 87% | record exact 20 to 60%; field F1 below 0.90 | field F1 in band; **record exact below band** |
| a-extract settlement | 120 | record exact 0.350 | field F1 **0.932**; status-timeline row F1 0.885 | record exact 20 to 60%; timeline exact 30 to 70% | record exact in band; field F1 at or above 0.90 (no spec band); timeline measured as row F1, not exact |
| a-extract descriptor | 45 | field F1 0.842 | record exact 0.178 | no change; report again | reported |
| a-code dispute | 105 | primary accuracy **0.971** | code exact 0.971; transaction codes row F1 0.965 | none stated; acceptance check 5 applies | **at ceiling** |
| a-code mcc | 90 | accuracy 0.467 | | below 0.85 | in band |
| a-code settlement_break | 105 | primary accuracy 0.771 | code exact 0.752; code-set F1 0.811 | none stated | below 0.90 |
| b-extract complaint | 75 | issues row F1 0.708 | field F1 **0.916**; record exact 0.267 | issue-set F1 50 to 80% | in band (row F1 needs the whole issue, quote included) |
| b-extract fnol | 75 | field F1 **0.944** | record exact 0.747 | none stated beyond round 1 | **at or above 0.90** |
| b-extract kyc_loan | 75 | record exact 0.040 | field F1 0.874; consistency row F1 0.533 | record exact 15 to 50%; consistency F1 below 0.85 | consistency in band; **record exact below band** |
| b-extract submission | 75 | location row F1 0.952, loss row F1 0.867 | field F1 **0.944**; record exact 0.373 | row F1 40 to 80%; totals exact below 0.85 | **row F1 above band**; totals exact not scored separately |
| b-code complaint_us | 70 | primary accuracy 0.514 | code-set F1 0.550; code exact 0.257 | primary below 0.85; issue-set F1 50 to 80% | in band |
| b-code complaint_uk | 70 | primary accuracy 0.600 | code-set F1 0.773; code exact 0.514 | primary below 0.85; issue-set F1 50 to 80% | in band |
| b-code peril | 75 | code-set F1 0.841 | primary 0.707; code exact 0.400 | none stated | below 0.90 |
| b-code lob | 75 | code exact **1.000** | primary 0.987 | none stated; acceptance check 5 applies | **at ceiling** |

Pack level (all subtasks): a-extract field F1 0.833, record exact 0.173; a-code primary 0.750; b-extract field F1 0.919, record exact 0.357; b-code (290 matched items) primary 0.707, code exact 0.548.

**Causes of the at-ceiling scores (ROUND3-SPEC acceptance check 5).**

- **b-code lob (1.000).** Every broker covering email has a "Lines requested:" line that names each line outright or by a common short form (CGL, Workers' Comp, Excess Liability), and the generator uses only 7 of the 16 line codes. Naming the lines in the covering email is how a broker asks for quotes. **Realistic: yes.** The task is easy because the real artefact states the answer, which is itself a workshop lesson: evaluate first, and don't fine-tune what the base already does (O25). No generator change. **For T83: control, no gain expected.**
- **a-code dispute (0.971).** The generator writes 18 of the 36 categories: card and merchant disputes the customer states in plain words (not received, cancelled, charged twice, card stolen). It never writes the 18 bank-side, statement, transfer and scam categories (for example DSP-AC-05 interest miscalculated, DSP-AP-05 debit after a stop-payment order, DSP-FR-07 authorised payment scam, DSP-ST-01 to ST-05), where neighbouring codes are hard to tell apart. **Realistic: yes** for the categories it covers; the narrow coverage is a spec deviation (table below), not a realism defect, so under O25 it gets no new generator work. **For T83: control, no gain expected** on the primary code; the per-transaction codes (row F1 0.965) leave little room either.
- **b-extract fnol and submission field F1 (0.944), a-extract settlement field F1 (0.932).** Field F1 counts every leaf, and most leaves are printed once in a clear place (names, policy numbers, addresses, schedule-of-values cells, instruction fields). The hard parts sit in whole-record and row scores: FNOL record exact 0.747, submission record exact 0.373, settlement record exact 0.350. Submission row F1 (0.952 locations, 0.867 losses) is above the spec's 40 to 80% band because each table row is printed once with clear columns. **Realistic: yes** (schedules and loss runs are tables). Under O25 record exact (the straight-through rate) and field F1 are co-primary for extraction: field F1 is a control on these three subtasks, and record exact is the gain target.
- **Below-band record exact (a-extract dispute 0.015, kyc_loan 0.040).** A record is exact only when every nested transaction, applicant, owner and `source_document` matches. A dispute packet has 1 to 5 nested transactions, and the base gets a whole transaction row right only 8% of the time; a KYC packet has a median of 12 to 13 target rows (up to 19). **Realistic: yes.** These are long packets, and the low straight-through rate is the business problem fine-tuning should address, so no change is made.

### Deviations against every ROUND3-SPEC band (F524, lead decision O25)

Generator 1.7.8 splits, exact o200k_harmony tokens (job J1045), train / validation. Every band the spec sets for medians, p90s, UNKNOWN shares, multi-label shares and label coverage is listed with its measured value and one cause. Following the lead decision of 13 December (O25), a band is not chased with new generator work unless the deviation is unrealistic; none of the deviations below is a realism defect. Structural shares (merchant reply, proof, partial settlement, desk chat, superseded document, mixed-business MCC) and location and loss row counts are not in this table.

| Use case | Band | Measured, train / val | State | Cause |
|---|---|---|---|---|
| Disputes | token median 1,500 | a-extract 1,842.5 / 1,813; a-code 1,805 / 1,825 | met | |
| Settlement | token median 1,200 | a-extract 1,468.5 / 1,455; a-code 1,410.5 / 1,503 | met | |
| MCC | token median 500 | 520.5 / 524 | met | |
| Complaints | token median 900 | b-extract 1,090 / 1,193; complaint_us 1,053.5 / 994; complaint_uk 964.5 / 950 | met | |
| FNOL | token median 700 | 757.5 / 751 | met | |
| Submissions | token median 2,500 | b-extract 2,666 / 2,772; peril 2,763 / 2,828; lob 2,742 / **2,482** | lob val 18 tokens below | sampling: 75 lob validation packets; the training median is 2,742 |
| KYC and loan | token median 2,000 | 2,427.5 / 2,454 | met | |
| Descriptor | single line kept (spec 1b) | median 45 / 44 | met | |
| Disputes | token p90 3,000 | a-extract 2,413 / 2,411; a-code 2,431 / 2,566 | below | the longest packets are long because of more documents and transactions, not filler; reaching the p90 would need filler or more documents than the 3 to 6 range (the sealed-v3 rule accepts this) |
| Settlement | token p90 2,500 | a-extract 2,257 / 2,145; a-code 2,135 / 2,364 | below | as above: advices are short messages, and more of them would exceed the 2 to 6 range |
| MCC | token p90 900 | 737 / 728 | below | an onboarding packet has 2 to 3 documents with 3 to 8 sample descriptors; a longer tail would need filler catalogue text |
| Complaints | token p90 1,800 | b-extract 1,443 / 1,516; complaint_us 1,425 / 1,444; complaint_uk 1,393 / 1,354 | below | earlier rounds removed repeated stock lines that the reviewers marked as template text; the tail would need them back |
| FNOL | token p90 1,400 | 1,071 / 985 | below | a 2 to 4 document FNOL file is short in practice; the tail would need filler |
| Submissions | token p90 5,000 | b-extract 3,750 / 3,944; lob 3,637 / 3,636; peril 3,761 / 3,803 | below | schedules and loss runs stay within the 5 to 40 location and 0 to 30 loss row ranges; the tail would need more rows than those ranges |
| KYC and loan | token p90 4,000 | 3,493 / 3,575 | below | 4 to 8 documents; the tail would need more documents than the range |
| Disputes | UNKNOWN share 8 to 15% | 11.0% / 10.8% | met | |
| KYC and loan | UNKNOWN share 5 to 12% | **3.3% / 3.1%** | below | every packet carries the application, ID, pay stubs, statement and employer letter, which state almost every field, as a complete loan package does. Realistic; raising the share would need applications with blanks no document fills |
| a-code dispute | multi-label 25 to 35% | 30.5% / **24.8%** | val one item short | sampling: 26 of 105 validation packets; training is in band |
| a-code settlement_break | multi-label 25 to 35% | **20.0% / 16.2%** | below | same metric in every round (`multi_label_share`); the generator changed: 1.3.0 stopped stacking a market holiday on another reason and 1.7.4 (c3fb0d7) never pairs a pre-matching break with a post-matching reason, both after realism findings; draw 13 still marked a stacked reason unrealistic (a-code 1742). Realistic as built; more stacking would be less realistic |
| Complaints (code) | multi-issue 60 to 75%, mean 2 to 3 | US 65.8% / 68.0%, mean 2.3 / 2.1; UK 66.0% / 70.7%, mean 2.1 / 2.2 | met | |
| b-code lob | multi-label 30 to 50% | 42.5% / 36.0% | met | |
| b-code peril | multi-label at case level (no band) | 87.5% / 85.3%, 5.7 / 5.8 codes per case | reported | |
| Disputes | the same 36 categories | **18 of 36** | 18 unused | the generator writes card and merchant disputes the customer states in plain words; it writes no bank-side error, statement, transfer or scam story (DSP-AC-03 to 07, AP-03 to 05, FR-04, FR-06, FR-07, RC-03, RC-04, ST-01 to 05). A coverage gap, not a realism defect |
| Settlement breaks | the same 43 codes | 43 / 40 | met (val by sampling) | |
| MCC | 282 IRS MCCs | 255 / 81 | 27 unused in training | not traced code by code |
| Complaints | CFPB 121, FCA 40 | 121 / 80; 40 / 38 | met (val by sampling) | |
| Lines of business | 16 lines | **7 of 16** | 9 unused | the submission module writes property, general liability, umbrella, workers' compensation, cyber, commercial auto and inland marine material only. A coverage gap, not a realism defect |
| Peril | 84 perils (no band) | 37 of 84 | reported | perils come from the loss-run causes the submission module writes for those lines |
| Settlement | documents: instruction, 2 to 6 advices, chat | mean 5.4, max 11 (a-extract train) | max above 8 | the duplicate-advice and cancel-and-resend noise the spec asks for adds documents (not traced item by item) |
| All others | documents per case | disputes max 6, complaints 5, FNOL 4, submissions 5, KYC 8, MCC 3 | met | |

### Status after round 24

Generator 1.7.8 fixes the five gold and rules defects from review round 2 without changing any other packet. The splits validate on disk (`--verify-written`, 0 problems), are deterministic by seed and are committed with their SHA-256 hashes in each `data/packs/<pack>/round3/manifest.json`. The untuned base is recorded against every spec band, with causes for the two ceiling scores (b-code lob, a-code dispute) and for the out-of-band record-exact scores. Every band deviation has its cause in the table above; none is a realism defect, so under O25 none gets new generator work. For round-3 training (T83), on its O25 pre-registration: use the 1.7.8 splits; b-code lob (code exact 1.000) and the a-code dispute primary code (0.971) are controls with no gain expected; FNOL, submission and a-extract settlement field F1 (0.93 to 0.94) are controls while their record exact is a gain target; report the settlement-break multi-label share (20% / 16%) beside results.
