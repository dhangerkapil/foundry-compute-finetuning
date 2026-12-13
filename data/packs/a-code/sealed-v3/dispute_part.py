"""Card dispute packets (spec 1). Gold: code list (primary first) + per-transaction reasons."""
import datetime as dt
from common import R, pick, person, phone, email, fdate, dstyles, money, table, ocr, CITIES, ref, alnum

ONLINE = ["NORTHWIND OUTFITTERS", "BRIGHTCART ONLINE", "TALLPINE STREAMING", "GLOWFIT APP", "PARCELBAY STORE",
          "MERIDIAN TICKETS", "CASCADE HOME GOODS", "VELOUR BEAUTY BOX", "STACKREAD EBOOKS", "PIXELPRO SOFTWARE",
          "HARBOURLINE FERRIES", "KITEWING TRAVEL", "ORBIT GAMES STORE", "TRUEFORM SUPPLEMENTS"]
SHOPS = ["CORNERSTONE GROCERS", "FIREBRAND GRILL", "MAPLE AUTO SERVICE", "LUMEN ELECTRONICS", "QUAYSIDE BISTRO",
         "ROWAN HARDWARE", "SILVERLEAF HOTEL", "BLUEWATER FUEL", "THE GILDED FORK", "OAKTREE PHARMACY",
         "PEBBLE BEACH CAFE", "IRONGATE GYM"]
STORES = ["CORNERSTONE GROCERS", "LUMEN ELECTRONICS", "ROWAN HARDWARE", "BLUEWATER FUEL", "OAKTREE PHARMACY",
          "QUAYSIDE BISTRO", "THE GILDED FORK"]
GOODS = ["NORTHWIND OUTFITTERS", "BRIGHTCART ONLINE", "PARCELBAY STORE", "CASCADE HOME GOODS"]
DINE = ["FIREBRAND GRILL", "QUAYSIDE BISTRO", "THE GILDED FORK", "PEBBLE BEACH CAFE", "SILVERLEAF HOTEL"]
ITEMS = {"NORTHWIND OUTFITTERS": ["waterproof hiking jacket, size L", "trail running shoes, size 9", "down gilet, size M"],
         "BRIGHTCART ONLINE": ["Bluetooth soundbar", "air fryer 5.5 litre", "robot vacuum cleaner"],
         "PARCELBAY STORE": ["smartwatch 44 mm", "cordless drill kit", "noise-cancelling headphones"],
         "CASCADE HOME GOODS": ["oak sideboard", "king size duvet set", "pair of table lamps"],
         "VELOUR BEAUTY BOX": ["monthly beauty box"], "TRUEFORM SUPPLEMENTS": ["protein powder, monthly plan"],
         "TALLPINE STREAMING": ["Premium plan, monthly"], "GLOWFIT APP": ["GlowFit Pro plan"], "STACKREAD EBOOKS": ["Unlimited reading plan"],
         "PIXELPRO SOFTWARE": ["PixelPro Studio licence"], "MERIDIAN TICKETS": ["2 x standing tickets"], "KITEWING TRAVEL": ["return flights, 2 adults"],
         "HARBOURLINE FERRIES": ["car and 2 passengers, return crossing"], "ORBIT GAMES STORE": ["digital game bundle"], "IRONGATE GYM": ["monthly membership"]}
# merchant type decides which order lines a merchant can show: only shipped goods get delivery lines
SHIPPED = set(GOODS) | {"VELOUR BEAUTY BOX", "TRUEFORM SUPPLEMENTS"}
DIGITAL = {"TALLPINE STREAMING", "GLOWFIT APP", "STACKREAD EBOOKS", "PIXELPRO SOFTWARE", "ORBIT GAMES STORE"}
TRAVEL = {"MERIDIAN TICKETS", "KITEWING TRAVEL", "HARBOURLINE FERRIES"}
FAKE = {"NORTHWIND OUTFITTERS": "branded trainers", "BRIGHTCART ONLINE": "branded wireless earbuds", "PARCELBAY STORE": "designer handbag"}
ATMS = ["ATM WDL CITY CENTRE 0042", "ATM WDL STATION RD 0117", "ATM CASH HIGH ST 0388"]
FILLER = ["COFFEE CORNER", "TRANSIT FARE", "SUPERMART EXPRESS", "CITY PARKING", "BOOKNOOK", "FUEL STOP 24",
          "LUNCHBOX DELI", "PHARMAPLUS", "STREAMFLIX MONTHLY", "GYMPASS", "TAXI RIDE", "HOMEWARE HUB", "PET PANTRY",
          "WATER UTILITY DD", "MOBILE TOPUP", "CINEMA CITY"]

# per code: merchant pool, customer phrasing (m=merchant, a=amount, d=date), merchant reply, proof
C = {
 "DSP-AC-01": dict(pool=DINE, cust=["the charge from {m} on {d} is {a} but my receipt says {r}. They added something I never agreed to",
     "{m} charged me {a}. The bill I signed was for {r}, so the amount is wrong", "I was overcharged at {m}: I agreed {r} and they took {a}"],
     reply="We have reviewed the bill for this table/visit. The terminal shows a final amount of {a}. We are checking whether a gratuity was keyed in error.",
     proof=("Customer receipt", "ITEMISED RECEIPT\n{m}\nDate {d}\nSubtotal {r}\nTotal {r}\nCard **** {c4}\nThank you for visiting")),
 "DSP-AC-07": dict(pool=["SILVERLEAF HOTEL", "HARBOURLINE FERRIES"], cust=["{m} charged me in my home currency at a terrible rate: {a}. I asked to pay in the local currency and was not given the choice",
     "the {m} transaction for {a} was converted at the till without asking me, and the rate is far worse than the card rate"],
     reply="Our terminal offers dynamic currency conversion. Our records show the option was accepted on the terminal.",
     proof=("Card receipt", "{m}\nDate {d}\nCard **** {c4}\nAmount charged {a}\nExchange rate applied by terminal provider, includes margin\nCustomer copy")),
 "DSP-AP-01": dict(pool=GOODS, cust=["{m} took {a} twice. I only bought once. The second one has to go",
     "I can see two identical charges of {a} from {m}. I made one purchase", "double charge from {m}, {a} each time; one order only"],
     reply="We can see two authorisations for {a}. Our system shows one order. The second capture appears to be a duplicate submission from our payment system.",
     proof=("Order confirmation", "ORDER CONFIRMATION\n{m}\nOrder {o}  Date {d}\nItems: 1 x {it}\nOrder total {a}\nPaid by card **** {c4}\nOne payment taken for this order."), dup=True),
 "DSP-AP-02": dict(pool=DINE, cust=["I paid {m} in cash for this ({a}) but they also put it on my card",
     "{m} charged {a} to this card although I paid that bill with my other card; I have the receipt from the other card"],
     reply="Our till shows a card payment for {a}. We have no record of a cash payment for that bill.",
     proof=("Proof of other payment", "Receipt - {m}\n{d}\nPAID: CASH {a}\nChange given 0.00\nThank you")),
 # every variant states the card-not-present channel and that the cardholder still has the card
 "DSP-FR-01": dict(pool=ONLINE, cust=["I don't recognise the online payment of {a} to {m}. I've never used them and my card is in my wallet",
     "there is an online charge from {m} for {a} which I did not make. The card has not left my possession",
     "{m} {a} - not me. It was an internet order I never placed. I still have the card, so someone must have my details"], reply=None, proof=None),
 "DSP-FR-02": dict(pool=STORES, cust=["my purse was stolen on {d0} and someone then used the card at {m} for {a}",
     "I lost my card on {d0}; the {m} charge of {a} was after that and is not mine", "after my wallet was taken on {d0} someone spent {a} at {m}"], reply=None,
     proof=("Police report receipt", "POLICE CRIME REFERENCE\nReported by: cardholder\nDate reported: {d0}\nOffence: theft of purse/wallet including bank card ending {c4}\nCrime ref: {o}\nThis receipt confirms a report was made.")),
 "DSP-FR-03": dict(pool=STORES, cust=["{m} {a} was made in person in a city I wasn't in. I had my card with me the whole time",
     "an in-store payment at {m} for {a} shows up but I was at home and still hold the card. Someone must have copied the card"], reply=None, proof=None),
 "DSP-FR-05": dict(pool=ONLINE, cust=["my teenage son used my card at {m} without asking me: {a}. I did not give him permission",
     "my flatmate took my card details and paid {m} {a}. I never allowed this"], reply=None, proof=None),
 "DSP-GS-01": dict(pool=GOODS, cust=["I ordered from {m} ({a}) and the parcel never arrived. Delivery was promised by {d2}",
     "{m} took {a} for an order that has not turned up. It is now weeks past the delivery date"],
     reply="Our courier records show the parcel as dispatched on {d}. We have opened a trace with the carrier.",
     proof=("Order confirmation", "ORDER CONFIRMED - {m}\nOrder {o}\nTotal {a}\nEstimated delivery: by {d2}\nTrack your parcel in your account.")),
 "DSP-GS-02": dict(pool=["MERIDIAN TICKETS", "KITEWING TRAVEL", "HARBOURLINE FERRIES"], cust=["I paid {m} {a} for a booking that never happened; they cancelled and have not refunded",
     "{m} took {a} but the service was never provided. The event was called off"],
     reply="Due to circumstances beyond our control the booking could not go ahead. Customers will receive vouchers.",
     proof=("Cancellation notice", "Dear customer,\nWe regret that your booking {o} on {d2} has been cancelled.\nWe will be in touch about next steps.\n{m}")),
 "DSP-GS-03": dict(pool=GOODS, cust=["the {it} {m} sent is not what I ordered ({a}): wrong model and a different size from the listing",
     "the {it} from {m} ({a}) is materially different from the listing. The specification and finish are not what was advertised"],
     reply="Our listing describes the product accurately. Returns are accepted within 14 days in original packaging.",
     proof=("Product listing screenshot", "[screenshot of product page]\n{m}\n{it}\nPrice {a}\nSpecification as listed at time of order\nOrder {o}")),
 "DSP-GS-04": dict(pool=list(FAKE), cust=["the {fk} I bought from {m} ({a}) are fake. The brand confirmed they are counterfeit",
     "{m} sold me counterfeit {fk} for {a}; the serial number does not exist"], reply="All our stock is sourced from authorised suppliers.",
     proof=("Brand authenticity check", "Brand protection team - authenticity check\nProduct submitted: {fk}\nSeller named by customer: {m}\nResult: NOT GENUINE. The serial number is not one we issued.\nCase {o}")),
 "DSP-GS-05": dict(pool=["BRIGHTCART ONLINE", "PARCELBAY STORE"], cust=["the {it} from {m} ({a}) arrived smashed and I refused the delivery",
     "{m} delivered a broken {it} ({a}) that would not switch on; I sent it straight back"],
     reply="We have not yet received the returned item at our warehouse.", proof=("Courier return receipt", "RETURN TO SENDER - refused on delivery\nConsignment {o}\nFrom: customer\nTo: {m} returns\nDate {d2}")),
 "DSP-GS-06": dict(pool=["TALLPINE STREAMING", "GLOWFIT APP", "IRONGATE GYM", "VELOUR BEAUTY BOX"], cust=["I cancelled my {m} subscription on {d0} but they still charged {a}",
     "{m} keeps billing me ({a}) even though I cancelled before the renewal date", "I ended my subscription with {m} weeks ago and they took {a} anyway"],
     reply="Our records show the cancellation request was received after the billing cut-off for that period.",
     proof=("Cancellation confirmation", "Subject: Your cancellation is confirmed\n\nHi,\nWe're sorry to see you go. Your {m} subscription has been cancelled effective {d0}.\nCancellation reference: {o}\nYou will not be charged again.")),
 "DSP-GS-07": dict(pool=["GLOWFIT APP", "STACKREAD EBOOKS", "PIXELPRO SOFTWARE", "TRUEFORM SUPPLEMENTS"], cust=["I signed up to a free trial with {m} and was then charged {a}. Nobody told me it would turn into a paid plan",
     "{m} turned a 'free sample' into a subscription and charged {a}. I never agreed to a paid plan"],
     reply="Trial terms are shown at checkout and in the welcome email.",
     proof=("Sign-up screen screenshot", "[screenshot of sign-up page]\n{m}\nStart your FREE trial\nNo payment today\n[ Start free trial ]\nAccount created {d0}")),
 "DSP-GS-08": dict(pool=DINE, cust=["the service at {m} ({a}) was so poor that we left before the main course and were still charged in full",
     "the meal at {m} ({a}) was terrible quality. We ate it, but it was not acceptable"], reply="We are sorry to hear the customer was unhappy. The service was delivered as booked.", proof=None),
 "DSP-RC-01": dict(pool=ONLINE, cust=["{m} confirmed a refund of {a} on {d2} (ref {o}) but it never reached my card",
     "I have a refund confirmation from {m} for {a} and the credit is still not on my account"],
     reply="Refund {o} for {a} was processed by us on {d2}. Please allow the bank time to post it.",
     proof=("Refund confirmation", "Refund processed\nMerchant: {m}\nRefund reference: {o}\nAmount: {a}\nProcessed: {d2}")),
 "DSP-RC-02": dict(pool=GOODS, cust=["I returned the goods to {m} under their 30-day policy and they have not refunded {a}",
     "{m} received my return weeks ago (tracking shows signed for) and still no refund of {a}"],
     reply="We are reviewing the returned item. Refunds are issued after inspection.",
     proof=("Return proof", "Returns label\nRMA {o}\nRetailer: {m}\nDropped off {d2}\nStatus: delivered, signed for")),
 "DSP-ST-02": dict(pool=["MERCH SVCS 8842 LTD", "PMT*SERVICES 0417", "WWW PAYTR 5521"], cust=["there is a payment of {a} to '{m}' and I cannot tell who it is. I need the merchant's real name before I decide whether it is mine",
     "the line '{m}' for {a} doesn't say who the merchant is. Please identify it"], reply=None, proof=None),
 "DSP-ST-03": dict(pool=SHOPS + ONLINE, cust=["please send me a copy of the sales slip for {m}, {a}; I want to check what it was before I go further",
     "can you get me the receipt or proof for the {a} charge at {m}? I'm not saying it's fraud, I just need the detail"], reply=None, proof=None),
 "DSP-AC-02": dict(pool=ATMS, cust=["the cash machine ({m}) took {a} from my account but gave me no cash at all",
     "I tried to withdraw {a} at {m}; the machine whirred, said 'unable to dispense', but my account was debited"], reply=None,
     proof=("ATM slip", "{m}\nTRANSACTION {d}\nWITHDRAWAL {a}\nSTATUS: CASH NOT DISPENSED\nREF {o}")),
 "DSP-AC-03": dict(pool=ATMS, cust=["the ATM ({m}) debited {a} but only gave me {r}",
     "I asked {m} for {a} and got {r} out of the slot; the rest never came out"], reply=None,
     proof=("ATM slip", "{m}\nTRANSACTION {d}\nWITHDRAWAL REQUESTED {a}\nCARD **** {c4}\nREF {o}\nTAKE YOUR CASH")),
}
ATM_CODES = {"DSP-AC-02", "DSP-AC-03"}
FRAUD = {"DSP-FR-01", "DSP-FR-02", "DSP-FR-03", "DSP-FR-05"}
COMBOS = [("DSP-GS-06", "DSP-GS-07"), ("DSP-FR-01", "DSP-AP-01"), ("DSP-GS-01", "DSP-RC-02"), ("DSP-AC-01", "DSP-ST-03"),
          ("DSP-RC-01", "DSP-GS-03"), ("DSP-FR-02", "DSP-AC-02"), ("DSP-GS-02", "DSP-AC-07"), ("DSP-GS-05", "DSP-RC-01", "DSP-ST-02")]


def cust_text(code, m, a, d, d0, d2, r, o, it):
    t = pick(C[code]["cust"])
    return t.format(m=m.title() if R.random() < 0.6 else m, a=a, d=d, d0=d0, d2=d2, r=r, o=o, it=it, fk=FAKE.get(m, "goods"))


def build_dispute(i, plan):
    loc = pick(["US", "UK", "US", "UK", "EU"])
    styles = dstyles(loc)
    ds = pick(styles)
    cust = person()
    c4 = f"{R.randint(1000, 9999)}"
    stmt_end = dt.date(2026, R.randint(8, 11), R.randint(3, 27))
    noise, chans = [], []
    codes = plan["codes"]
    # disputed transactions: list of (code, merchant, amount, date)
    disputed = []
    counts = plan["counts"]
    used_m = set()
    for code, cnt in zip(codes, counts):
        m = pick([x for x in C[code]["pool"] if x not in used_m] or C[code]["pool"])
        used_m.add(m)
        for _ in range(cnt):
            if C[code].get("dup") and any(x[0] == code for x in disputed):
                continue
            a = float(R.choice([60, 80, 100, 120, 150, 200, 250, 300])) if code in ATM_CODES else round(R.uniform(12, 480), 2)
            disputed.append([code, m, a, stmt_end - dt.timedelta(days=R.randint(2, 27))])
    # make sure primary has largest total
    tot = {}
    for x in disputed:
        tot[x[0]] = tot.get(x[0], 0) + x[2]
    prim = codes[0]
    if max(tot.values()) > tot[prim] or list(tot.values()).count(tot[prim]) > 1:
        big = [x for x in disputed if x[0] == prim][0]
        big[2] = (float(20 * (int(max(tot.values()) // 20) + R.randint(1, 5))) if prim in ATM_CODES
                  else round(max(tot.values()) + R.uniform(20, 150), 2))
    # statement rows
    rows = []
    nfill = R.randint(14, 24) if not plan.get("heavy") else R.randint(45, 70)
    for _ in range(nfill):
        rows.append({"ref": None, "date": stmt_end - dt.timedelta(days=R.randint(0, 29)), "desc": pick(FILLER),
                     "amt": round(R.uniform(3, 160), 2), "code": None})
    for x in disputed:
        rows.append({"ref": None, "date": x[3], "desc": x[1], "amt": x[2], "code": x[0]})
        if C[x[0]].get("dup"):
            rows.append({"ref": None, "date": x[3] + dt.timedelta(days=R.choice([0, 1])), "desc": x[1], "amt": x[2], "code": None, "orig": True})
    # resolved / decoy transaction (mentioned but excluded)
    decoy = None
    if plan.get("decoy"):
        decoy = {"ref": None, "date": stmt_end - dt.timedelta(days=R.randint(3, 20)), "desc": pick(ONLINE), "amt": round(R.uniform(9, 90), 2), "code": None}
        rows.append(decoy)
    rows.sort(key=lambda r: (r["date"], r.get("orig") is None))
    # assign refs; duplicates: the earlier posting is the original
    pref = pick(["TRN", "TX", "REF", ""])
    for r in rows:
        r["ref"] = (pref + alnum(8)) if pref else ref("", 9)
    for x in disputed:
        if C[x[0]].get("dup"):
            pair = [r for r in rows if r["desc"] == x[1] and abs(r["amt"] - x[2]) < 1e-9]
            pair.sort(key=lambda r: (r["date"], 0 if r.get("orig") else 1))
            pair[0]["code"], pair[1]["code"] = None, x[0]
    disp_rows = [r for r in rows if r["code"]]
    sym_amt = lambda a: money(a, loc)
    # documents
    docs = []
    first_contact = stmt_end + dt.timedelta(days=R.randint(3, 20))
    fc_draw = R.randint(5, 12)
    d0 = stmt_end - dt.timedelta(days=R.randint(28, 40))
    # prepare per-transaction phrases
    phr = []
    for r in disp_rows:
        o = alnum(9)
        r["o"] = o
        if r["code"] in ATM_CODES:
            r["r"] = sym_amt(float(20 * max(1, int(r["amt"] * pick([0.5, 0.4, 0.6])) // 20)))
        else:
            r["r"] = sym_amt(round(r["amt"] * pick([0.85, 0.8, 0.5, 0.9]), 2))
        d2 = r["date"] + dt.timedelta(days=R.randint(2, 10))
        r["d2d"] = d2
        r["d2"] = fdate(d2, ds)
        r["it"] = pick(ITEMS.get(r["desc"], ["order"]))
        r["c4"] = c4
        phr.append(cust_text(r["code"], r["desc"], sym_amt(r["amt"]), fdate(r["date"], ds), fdate(d0, ds), r["d2"], r["r"], o, r["it"]))
    # the customer writes only after any promised delivery, refund or return date has passed
    first_contact = max([first_contact] + [r["d2d"] + dt.timedelta(days=fc_draw) for r in disp_rows])
    correction = plan.get("correction") and len(disp_rows) >= 1
    wrong_amt = None
    if correction:
        tgt = disp_rows[0]
        wrong_amt = sym_amt(round(tgt["amt"] + pick([20, 40, -20] if tgt["code"] in ATM_CODES else [9, 18, 27, 36, -9]), 2))
        phr0_wrong = phr[0].replace(sym_amt(tgt["amt"]), wrong_amt)
    ncont = plan["contacts"]
    channels = plan["channels"][:ncont]
    decoy_line = None
    if decoy:
        decoy_line = pick([f"Ignore the {decoy['desc'].title()} charge of {sym_amt(decoy['amt'])} - I remembered it was my own order.",
                           f"The {decoy['desc'].title()} one for {sym_amt(decoy['amt'])} has already been refunded, so that one is fine.",
                           f"I first thought {decoy['desc'].title()} ({sym_amt(decoy['amt'])}) was wrong as well, but that was my husband with my permission, so leave it."])
        noise.append("resolved_transaction")
    contact_texts = []
    for ci in range(ncont):
        if ci == 0:
            body_phr = list(phr)
            if correction:
                body_phr[0] = phr0_wrong
            if ncont > 1 and len(body_phr) > 1 and R.random() < 0.5:
                rest = body_phr[1:]
                body_phr = body_phr[:1]
                contact_texts.append(("first", body_phr, rest))
            else:
                contact_texts.append(("first", body_phr, []))
        else:
            prev_rest = contact_texts[-1][2] if contact_texts else []
            add = list(prev_rest)
            extra = []
            if correction and ci == 1:
                extra.append(pick([f"Correction: I gave the wrong amount before. The {disp_rows[0]['desc'].title()} charge is {sym_amt(disp_rows[0]['amt'])}, not {wrong_amt}.",
                                   f"Sorry, I misread the statement earlier - the amount is {sym_amt(disp_rows[0]['amt'])} not {wrong_amt}."]))
                noise.append("amount_correction")
            contact_texts.append(("follow", add + extra, []))
    if correction and ncont == 1:
        # put correction in same contact (postscript)
        contact_texts[0][1].append(f"PS: I typed {wrong_amt} above by mistake, the right figure is {sym_amt(disp_rows[0]['amt'])}.")
        noise.append("amount_correction")
    agent = person()
    when = first_contact
    for ci, (kind, lines, _) in enumerate(contact_texts):
        if ci:
            when = when + dt.timedelta(days=R.randint(2, 6))
        ch = channels[ci]
        if decoy_line and ci == len(contact_texts) - 1:
            lines = lines + [decoy_line]
        if not lines:
            lines = [pick(["Just chasing my dispute, any update?", "Following up on my earlier message, please confirm you are looking at it."])]
        elif ci > 0:
            lines = [f"I am following up on my earlier contact of {fdate(first_contact, ds)}"] + lines
        docs.append(render_contact(ch, cust, agent, loc, when, pick(styles) if R.random() < 0.3 else ds, lines, c4, ci, plan, first_contact))
        chans.append(ch)
    # statement
    pending_first = plan.get("superseded")
    stmt_style = plan.get("stmt", "table")
    if pending_first:
        prow = [dict(r) for r in rows if stmt_end - dt.timedelta(days=12) <= r["date"] <= stmt_end - dt.timedelta(days=1)]
        for r in prow:
            r["ref"] = "PEND-" + alnum(6)
        pdoc = {"type": "Pending transactions view (online banking)", "date": fdate(stmt_end - dt.timedelta(days=1), ds),
                "source": "online banking", "body": "PENDING - amounts and references may change when transactions post\n" +
                table(["Pending ref", "Date", "Merchant", "Amount"], [[r["ref"], fdate(r["date"], ds), r["desc"], money(r["amt"], loc, True)] for r in prow])}
        # ensure all disputed appear in posted statement (posted always has all rows)
        docs.insert(0, pdoc)
        chans.append("online banking")
        noise.append("superseded_pending_view")
    sdoc = render_statement(rows, loc, ds, stmt_end, c4, stmt_style, cust)
    docs.append(sdoc)
    chans.append(sdoc["ch"])
    stmt_idx = len(docs) - 1
    # merchant reply(s)
    if plan.get("reply"):
        r0 = next((r for r in disp_rows if C[r["code"]].get("reply")), None)
        if r0:
            docs.append(render_reply(r0, loc, ds, first_contact + dt.timedelta(days=R.randint(5, 14)), sym_amt))
            chans.append("merchant letter")
    if plan.get("proof"):
        r1 = next((r for r in disp_rows if C[r["code"]].get("proof")), None)
        if r1:
            pt, pb = C[r1["code"]]["proof"]
            body = pb.format(m=r1["desc"], d=fdate(r1["date"], ds), r=r1["r"], a=sym_amt(r1["amt"]), c4=c4, o=r1["o"], d0=fdate(d0, ds), d2=r1["d2"],
                            it=r1["it"], fk=FAKE.get(r1["desc"], "goods"))
            scanned = R.random() < 0.4
            if scanned:
                body = "[scanned image, OCR text]\n" + ocr(body, 0.06, protect=[r1["o"], r1["desc"]])
                noise.append("ocr")
            pd = {"Police report receipt": d0, "Cancellation confirmation": d0, "Sign-up screen screenshot": d0, "Refund confirmation": r1["d2d"],
                  "Return proof": r1["d2d"], "Courier return receipt": r1["d2d"], "Brand authenticity check": r1["d2d"],
                  "Cancellation notice": r1["date"] + (r1["d2d"] - r1["date"]) // 2}.get(pt, r1["date"])
            docs.append({"type": pt, "date": fdate(pd, ds), "source": "customer upload", "body": body, "ch": "scan" if scanned else "attachment"})
            chans.append("receipt/proof")
    if plan.get("ticket") or len(docs) < 3:
        notes = [f"{fdate(first_contact, 'iso')} 09:{R.randint(10, 59)} | intake | case opened from {channels[0]}",
                 f"{fdate(first_contact + dt.timedelta(days=1), 'iso')} 14:{R.randint(10, 59)} | analyst | statement pulled, {len(disp_rows)} line(s) flagged by customer",
                 f"{fdate(first_contact + dt.timedelta(days=2), 'iso')} 10:{R.randint(10, 59)} | analyst | provisional credit {pick(['considered', 'pending review', 'not yet decided'])}"]
        docs.append({"type": "Case management export", "date": fdate(first_contact + dt.timedelta(days=3), "iso"), "source": "dispute ticketing system",
                     "body": f"TICKET DSP-{R.randint(100000, 999999)} | status: OPEN | queue: {pick(['Card disputes', 'Chargebacks L1', 'Fraud ops'])}\n" +
                     table(["Timestamp", "Role", "Note"], [n.split(" | ") for n in notes]), "ch": "ticketing export"})
        chans.append("ticketing export")
    if plan.get("dup_attach"):
        dd = dict(docs[stmt_idx])
        dd["type"] = dd["type"] + " (same file attached again)"
        dd["dupflag"] = True
        docs.append(dd)
        noise.append("duplicate_attachment")
    for drop in ("dup", "ticketing export", "scan", "attachment", "merchant email"):
        if len(docs) <= 6:
            break
        idx = [k for k, d in enumerate(docs) if (d.get("dupflag") if drop == "dup" else d.get("ch") == drop)]
        if idx:
            del docs[idx[-1]]
    docs = docs[:6]
    stmt_idx = next(k for k, d in enumerate(docs) if d is sdoc)
    from common import assemble
    text = assemble(docs)
    k = stmt_idx + 1
    shown = [r for r in (sdoc.get("order") or rows) if r["code"]]
    tcodes = [r["code"] for r in shown]
    big = max(r["amt"] for r in shown)
    primc = next(r["code"] for r in shown if abs(r["amt"] - big) < 1e-9)
    order = [primc]
    for c in tcodes:
        if c not in order:
            order.append(c)
    gold = {"code": order, "transaction_codes": tcodes}
    gold_tx = tcodes
    diff = "clean"
    if plan.get("superseded") or decoy or correction:
        diff = "adversarial"
    elif len(order) > 1:
        diff = "ambiguous"
    elif noise:
        diff = "noisy"
    if "ocr" in noise and diff == "clean":
        diff = "noisy"
    if diff == "clean" and not any(d.get("ch") in ("merchant email", "scan", "attachment") for d in docs):
        diff = "missing"
    novel = any(d.get("ch") in ("ticketing export", "app screenshot", "spreadsheet paste", "fax scan", "voicemail transcript") for d in docs)
    meta = {"locale": loc, "channels": [d.get("ch", "") for d in docs], "documents": len(docs), "novel_layout": novel,
            "noise": sorted(set(noise)), "superseded": bool(pending_first), "transactions": len(gold_tx),
            "not_human_gold": True}
    return {"subtask": "dispute", "renderer": docs[0].get("ch", "chat"), "difficulty": diff, "input": text, "target": gold, "meta": meta}


def render_contact(ch, cust, agent, loc, when, ds, lines, c4, ci, plan, first_contact):
    acct = f"**** **** **** {c4}" if R.random() < 0.6 else f"card ending {c4}"
    body_core = " ".join(l[0].upper() + l[1:] + ("" if l.endswith(".") else ".") for l in lines)
    if ch == "chat":
        clock = [dt.datetime.combine(when, dt.time(R.randint(8, 20), R.randint(0, 40)))]
        fn, ag = cust.split()[0], f"Agent {agent.split()[0]}"

        def say(who, txt):
            clock[0] += dt.timedelta(minutes=R.randint(1, 3))
            t.append(f"[{clock[0].strftime('%H:%M')}] {who}: {txt}")
        t = []
        clock[0] -= dt.timedelta(minutes=1)
        say("Bot", "Hi! I'm your virtual assistant. What can I help with today?")
        say(fn, "dispute a transaction")
        say("Bot", "I can connect you to an agent. For security, please confirm the last 4 digits of your card.")
        say(fn, c4)
        say(ag, f"Thanks {fn}, you're through to the disputes team. How can I help?")
        for l in lines:
            say(fn, l)
            say(ag, pick(['Understood, noting that.', 'Thanks, I can see that line.', 'OK. Anything else on the statement?', 'Got it.']))
        say(ag, "Thanks. I'll attach your statement to the case. We may contact the merchant and ask you for more documents.")
        say(fn, pick(['How long does this usually take?', 'Do I need to do anything else?', 'Will I hear back by email?']))
        say(ag, "We'll update you in writing as the case moves on. Please keep any emails, receipts or tracking details you have.")
        say(ag, "I've raised this for review. You'll get a reference by email within 24 hours.")
        say(fn, pick(['ok thanks', 'Thank you.', 'great, thanks for your help']))
        say("Bot", f"Chat ended. Transcript ID {alnum(10)}. Please rate your experience.")
        return {"type": "Web chat transcript", "date": fdate(when, ds), "source": "online chat", "body": "\n".join(t), "ch": "chat"}
    if ch == "call":
        body = (f"CALL NOTE | Agent: {agent} | Inbound | Duration {R.randint(4, 19)}m\nID&V: passed ({pick(['DOB + postcode', 'one-time passcode', 'security questions'])})\n"
                f"Customer {cust} called about {acct}.\nCustomer states: {body_core}\n"
                f"Actions: {'card blocked and reissued' if set(plan['codes']) & FRAUD else pick(['dispute form sent', 'advised of process and timescales', 'no block requested'])}. "
                f"{pick(['Customer happy with next steps.', 'Customer frustrated about waiting time.', 'Told customer we may ask for more documents.'])}\n"
                f"Contact details confirmed: mobile {phone(loc)}, email on file.\n"
                f"Wrap code: {'DISPUTE-NEW' if ci == 0 else 'DISPUTE-FOLLOW-UP'} | Callback required: {pick(['No', 'Yes, within 2 working days'])}")
        return {"type": "Call note", "date": fdate(when, ds), "source": "contact centre", "body": body, "ch": "call note"}
    if ch == "voicemail":
        body = (f"[Voicemail transcript, auto-generated, confidence 0.{R.randint(71, 93)}]\nHi it's {cust}, um, calling about my card ending {c4}. "
                + body_core + f" Please call me back on {phone(loc)}. Thanks, bye.")
        return {"type": "Voicemail transcript", "date": fdate(when, ds), "source": "IVR voicemail", "body": body, "ch": "voicemail transcript"}
    if ch == "app":
        body = ("[Screenshot transcription - mobile banking app, 'Report a problem' form]\n"
                f"Card: {acct}\nWhat's wrong?  ( ) I don't recognise a payment  ( ) Problem with a purchase  (x) Other\nTell us more:\n  {body_core}\n"
                "[ Submit ]   Submitted " + fdate(when, ds))
        return {"type": "In-app dispute form screenshot", "date": fdate(when, ds), "source": "mobile app", "body": body, "ch": "app screenshot"}
    # letter / email
    if ch == "email":
        fw = plan.get("forward") and ci == 0
        body = (f"From: {email(cust)}\nTo: disputes@example.com\nSubject: {pick(['Dispute', 'Problem with my statement', 'Charges I want to query', 'URGENT - wrong charges'])}\n\n"
                f"{pick(['Hello,', 'Dear Sir or Madam,', 'Hi there,'])}\n\nI am writing about my {acct}. {body_core}\n\n"
                f"{pick(['Please sort this out as soon as possible.', 'I would like the money put back.', 'Please let me know what you need from me.'])}\n\n{cust}\n{phone(loc)}")
        if ci > 0:
            body += (f"\n\n> On {fdate(first_contact + dt.timedelta(days=R.randint(0, 1)), ds)}, Card Services <noreply@example.com> wrote:\n"
                     f"> Thank you for contacting us. Your dispute case reference is CASE-{R.randint(100000, 999999)}.\n"
                     "> We are reviewing the transactions you reported and will write to you with an update.\n"
                     "> Please do not reply to this automated message.")
        if fw:
            body = (f"From: {email(person(), 'example.com')}\nTo: card-disputes-queue@example.com\nSubject: FW: customer email\n\nForwarding from the branch mailbox, customer walked in as well.\n\n"
                    "-----Original Message-----\n" + body)
        return {"type": "Customer email" + (" (forwarded)" if fw else ""), "date": fdate(when, ds), "source": "email", "body": body, "ch": "email"}
    addr = f"{R.randint(3, 99)} {pick(['Larch Close', 'Kings Road', 'Maple Drive', 'Church Lane'])}"
    body = (f"{cust}\n{addr}\n\n{fdate(when, ds)}\n\nCard Services\nPO Box {R.randint(100, 999)}\n\nRe: {acct}\n\n{pick(['Dear Sir or Madam,', 'To whom it may concern,'])}\n\n"
            f"{body_core}\n\nI enclose what I have. {pick(['Please acknowledge this letter.', 'I look forward to your reply.'])}\n\nYours faithfully,\n{cust}")
    if plan.get("fax") and ci == 0:
        body = ("FAX - 2 pages\nTo: Card Disputes   From: " + cust + "\n[page 2: handwritten letter, transcribed]\n" + ocr(body, 0.04, protect=["****", c4]))
        return {"type": "Faxed letter", "date": fdate(when, ds), "source": "fax", "body": body, "ch": "fax scan"}
    return {"type": "Customer letter", "date": fdate(when, ds), "source": "post", "body": body, "ch": "letter"}


def render_statement(rows, loc, ds, stmt_end, c4, style, cust):
    cur = {"US": "USD", "UK": "GBP", "EU": "EUR"}[loc]
    if style == "sheet":
        lines = ["Pasted from statement download (spreadsheet), columns may be shifted"]
        lines.append(table(["Posted", "Reference", "Description", f"Amount {cur}"], [[fdate(r["date"], ds), r["ref"], r["desc"], money(r["amt"], loc, True)] for r in rows], misalign=True))
        return {"type": "Statement download (spreadsheet paste)", "date": fdate(stmt_end, ds), "source": "online banking export", "body": "\n".join(lines), "ch": "spreadsheet paste"}
    if style == "app":
        lines = ["[Screenshot transcription - banking app, card transactions]"]
        disp = sorted(rows, key=lambda r: r["date"], reverse=True)
        for r in disp:
            lines.append(f"{fdate(r['date'], ds)}\n  {r['desc']:<28} -{money(r['amt'], loc)}\n  Ref {r['ref']}")
        return {"type": "Banking app transaction list", "date": fdate(stmt_end, ds), "source": "mobile app", "body": "\n".join(lines), "ch": "app screenshot", "order": disp}
    purch = round(sum(r["amt"] for r in rows), 2)
    prev = round(R.uniform(300, 1800), 2)
    paid = round(prev * R.choice([1, 1, 0.5]), 2)
    limit = R.choice([3000, 5000, 7500, 10000])
    fees = 0.0
    # interest is charged only on the balance carried from last month
    interest = round((prev - paid) * 0.0199, 2) if paid < prev else 0.0
    newb = round(prev - paid + purch + fees + interest, 2)
    head = (f"STATEMENT EXTRACT | Card **** {c4} | Cardholder {cust.upper()}\nStatement period ending {fdate(stmt_end, ds)} | Currency {cur}\n"
            f"Previous balance {money(prev, loc, True)} | Payments {money(paid, loc, True)} CR | Purchases {money(purch, loc, True)} | "
            f"Fees {money(fees, loc, True)} | Interest {money(interest, loc, True)} | New balance {money(newb, loc, True)}\n"
            f"Credit limit {limit:,} | Available {money(max(0, limit - newb), loc, True)} | Minimum payment {money(max(25, round(newb * 0.03, 2)), loc, True)} | "
            f"Payment due {fdate(stmt_end + dt.timedelta(days=25), ds)}\n")
    trow = [[fdate(r["date"] - dt.timedelta(days=R.choice([0, 0, 1])), ds), fdate(r["date"], ds), r["ref"], r["desc"], money(r["amt"], loc, True)] for r in rows]
    pdate = stmt_end - dt.timedelta(days=R.randint(18, 26))
    pr = [fdate(pdate, ds), fdate(pdate, ds), "PMT" + alnum(7), "PAYMENT RECEIVED - THANK YOU", money(paid, loc, True) + " CR"]
    k = next((i for i, r in enumerate(rows) if r["date"] >= pdate), len(rows))
    trow.insert(k, pr)
    if interest:
        trow.append([fdate(stmt_end, ds), fdate(stmt_end, ds), "INT" + alnum(7), "INTEREST CHARGED", money(interest, loc, True)])
    tb = table(["Trans date", "Post date", "Reference", "Description", "Amount"], trow, wrap_col=3 if R.random() < 0.4 else None, wrap_at=16, misalign=R.random() < 0.2)
    return {"type": "Statement extract", "date": fdate(stmt_end, ds), "source": "card statement", "body": head + tb + f"\nClosing balance {money(newb, loc)}", "ch": "table"}


def render_reply(r, loc, ds, when, sym_amt):
    txt = C[r["code"]]["reply"].format(a=sym_amt(r["amt"]), d=fdate(r["date"], ds), o=r["o"], d2=r["d2"])
    if r["desc"] in ITEMS and r["code"] not in ("DSP-AC-01", "DSP-AC-07", "DSP-AP-02"):
        ship = {"DSP-GS-02": "Booking", "DSP-GS-06": "Billing", "DSP-GS-07": "Billing"}.get(r["code"], "Delivery")
        det = [["Order / booking", r["o"]], ["Order date", fdate(r["date"], ds)], ["Item", f"1 x {r['it']}" if not r["it"][0].isdigit() else r["it"]],
               ["Amount", sym_amt(r["amt"])], ["Payment", "card ending " + r["c4"]]]
        if ship == "Delivery":
            # same three-way draw for every merchant type, so the random stream is unchanged
            opts = (["standard courier, signature on delivery", "tracked 48 hour", "next day, tracked"] if r["desc"] in SHIPPED
                    else ["e-ticket issued to account email", "booking confirmed online", "e-ticket issued, booking cancelled on refund"] if r["desc"] in TRAVEL
                    else ["membership, club access card", "membership, app check-in", "membership ended when refund issued"] if r["desc"] == "IRONGATE GYM"
                    else ["digital access, no physical item", "account access via app", "access removed when refund issued"])
            det.append(["Delivery" if r["desc"] in SHIPPED else "Booking" if r["desc"] in TRAVEL
                        else "Membership" if r["desc"] == "IRONGATE GYM" else "Access", pick(opts)])
        elif ship == "Billing":
            det.append(["Billing", "recurring, monthly, card on file"])
        else:
            det.append(["Booking date", r["d2"]])
        txt = txt + "\n\nOrder details from our system:\n" + table(["Field", "Value"], det)
    who = person()
    body = (f"From: {email(who, 'example.org')}\nTo: chargebacks@example.com\nSubject: Retrieval / dispute response - {r['desc'].title()}\n\n"
            f"{pick(['Hello,', 'Dear Disputes Team,', 'Good afternoon,'])}\n\nRegarding the cardholder query on the transaction of {sym_amt(r['amt'])} dated {fdate(r['date'], ds)}:\n\n{txt}\n\n"
            f"{pick(['We trust this resolves the matter.', 'Please contact us if you need further information.', 'We do not accept this dispute.'])}\n\n{who}\nCustomer Relations, {r['desc'].title()}")
    return {"type": "Merchant response", "date": fdate(when, ds), "source": "merchant email", "body": body, "ch": "merchant email"}


def plan_disputes():
    singles = ["DSP-FR-01", "DSP-GS-06", "DSP-AP-01", "DSP-GS-01", "DSP-RC-01", "DSP-FR-02", "DSP-GS-03", "DSP-AC-01",
               "DSP-GS-05", "DSP-RC-02", "DSP-FR-03", "DSP-GS-07", "DSP-ST-02", "DSP-AP-02", "DSP-GS-02", "DSP-FR-05",
               "DSP-GS-04", "DSP-AC-03"]
    plans = []
    for c in singles:
        n = 1 if R.random() < 0.55 else R.randint(2, 4)
        if c in ("DSP-AP-01", "DSP-AC-01", "DSP-AP-02", "DSP-AC-03", "DSP-ST-02"):
            n = 1
        plans.append({"codes": [c], "counts": [n]})
    for combo in COMBOS[:7]:
        plans.append({"codes": list(combo), "counts": [R.randint(1, 2)] + [1] * (len(combo) - 1)})
    R.shuffle(plans)
    chan_opts = ["chat", "call", "email", "letter", "voicemail", "app"]
    for j, p in enumerate(plans):
        p["contacts"] = pick([2, 2, 3, 1, 2, 3])
        p["channels"] = [pick(chan_opts) for _ in range(3)]
        p["reply"] = R.random() < 0.85
        p["proof"] = any(C[c].get("proof") for c in p["codes"]) and (j % 2 == 0 or j in (1, 3))
        p["superseded"] = j in (2, 9, 15, 21)
        p["correction"] = j in (1, 6, 12, 18, 23)
        p["decoy"] = j in (4, 10, 17, 22)
        p["ticket"] = j % 4 == 3
        p["dup_attach"] = j in (5, 19)
        p["forward"] = R.random() < 0.3
        p["fax"] = j in (8, 14)
        if p["fax"]:
            p["channels"][0] = "letter"
        p["stmt"] = "sheet" if j in (7, 20) else ("app" if j in (11,) else "table")
        p["heavy"] = j in (0, 6, 13, 24)
        if p["heavy"]:
            # the long tail: a long statement, three contacts, and the merchant reply and case export when they exist
            p["contacts"] = 3
            p["reply"] = True
            p["ticket"] = True
    return plans
