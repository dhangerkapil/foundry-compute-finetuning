"""MCC onboarding packets (spec 1b). Gold: single IRS MCC string."""
import datetime as dt
from common import R, pick, person, phone, email, fdate, dstyles, money, table, ocr, CITIES

# code, business noun, description sentences, catalogue items, descriptor words, ticket range, name words
P = [
    ("0742", "veterinary practice", "small-animal veterinary clinic offering consultations, vaccinations, dental work and routine surgery for dogs, cats and rabbits", ["Annual booster vaccination", "Consultation, 15 minutes", "Dental scale and polish", "Neutering, cat", "Microchipping"], ["VET", "ANIMAL CLINIC"], (35, 420), ["Paws", "Meadowbank", "Willowcroft"]),
    ("0780", "landscaping business", "garden design and landscaping for homeowners, including turf laying, hedge work, planting schemes and seasonal maintenance visits", ["Lawn re-turf per sq m", "Hedge reduction, half day", "Planting scheme design", "Monthly maintenance visit", "Leaf clearance"], ["LANDSCAPES", "GARDEN DESIGN"], (80, 1800), ["Greenline", "Hollybrook", "Fernside"]),
    ("1711", "heating and plumbing contractor", "installs and services gas boilers, central heating systems and air conditioning units for homes and small offices; call-outs for leaks and blocked pipes", ["Boiler service", "Emergency call-out", "Radiator replacement", "Split AC unit install", "Power flush"], ["HEATING", "PLUMBING"], (90, 3200), ["Thermaflow", "Copperpipe", "Northwarm"]),
    ("1731", "electrical contractor", "domestic and light-commercial electrical work: rewires, consumer unit upgrades, EV charger installs and safety certificates", ["Consumer unit upgrade", "EV charger install", "Full rewire, 3-bed", "Electrical safety certificate", "Socket addition"], ["ELECTRICAL", "SPARKS"], (85, 4500), ["Brightwire", "Volt & Co", "Circuitline"]),
    ("1761", "roofing contractor", "roof repairs, re-roofing, guttering, fascias and sheet-metal flashing for residential properties", ["Slipped tile repair", "Gutter replacement per m", "Flat roof re-felt", "Lead flashing", "Chimney repointing"], ["ROOFING", "ROOF REPAIRS"], (120, 6000), ["Ridgeway", "Topslate", "Eavesmark"]),
    ("2741", "independent publisher", "publishes and prints local-history books, maps and a quarterly magazine, sold by subscription and at events", ["Quarterly magazine subscription", "Local walks map", "Hardback history title", "Print-on-demand reprint", "Back issue bundle"], ["PRESS", "PUBLISHING"], (8, 120), ["Inkwell", "Harbourside", "Old Mill"]),
    ("4121", "taxi and private hire firm", "licensed taxi and private-hire service with airport transfers, account work for local firms and a booking app", ["Airport transfer", "Local journey", "Executive car hire per hour", "School run contract", "Late-night fare"], ["TAXIS", "CARS"], (9, 160), ["Citylink", "Swift Cabs", "Blue Arrow"]),
    ("4215", "courier service", "same-day and next-day courier collection and delivery of parcels and documents for businesses and individuals", ["Same-day local parcel", "Next-day document", "Pallet delivery", "Timed delivery surcharge", "Return collection"], ["COURIER", "DELIVERIES"], (6, 240), ["Dashpoint", "Relay", "Parcelwise"]),
    ("4722", "tour operator", "sells guided walking holidays and city tours, packaging accommodation, guides and transfers into one price", ["Three-day coastal walk", "City food tour", "Weekend highlands break", "Private guide day", "Group booking deposit"], ["TOURS", "HOLIDAYS"], (40, 2600), ["Wayfarer", "Trailhead", "Compass Rose"]),
    ("4814", "mobile and broadband provider", "resells mobile airtime, SIM-only plans and home broadband on monthly contracts and prepaid top-ups", ["SIM-only 30GB monthly", "Prepaid top-up", "Fibre broadband monthly", "Roaming add-on", "Router replacement"], ["MOBILE", "TELECOM"], (10, 90), ["Skyreach", "Signalbox", "Netlink"]),
    ("4900", "community energy supplier", "supplies electricity and heat-network services to households and bills monthly; customers pay bills by card", ["Monthly electricity bill", "Heat network standing charge", "Prepayment top-up", "Final bill", "Meter exchange fee"], ["ENERGY", "UTILITY"], (25, 400), ["Riverside Energy", "Solway Power", "Greenhaven Heat"]),
    ("5045", "IT hardware reseller", "sells laptops, monitors, networking kit and peripherals to small businesses, mostly by quote and online order", ["Business laptop 14in", "27in monitor", "Wi-Fi access point", "Docking station", "Network switch 24-port"], ["IT SUPPLIES", "COMPUTERS"], (40, 5200), ["Bytecrate", "Deskstack", "Kernel Supply"]),
    ("5047", "dental and medical supplies distributor", "supplies gloves, instruments, impression materials and small equipment to dental surgeries and clinics", ["Nitrile gloves box of 200", "Impression material kit", "Autoclave pouches", "Curing light", "Disposable bibs"], ["DENTAL SUPPLY", "MEDSUPPLY"], (30, 2400), ["Clinica", "Bluepoint Dental", "Medisource"]),
    ("5094", "precious metals dealer", "buys and sells bullion bars and coins and scrap gold to trade and private customers", ["1oz gold coin", "100g silver bar", "Scrap gold purchase", "Coin capsule set", "Vault storage annual"], ["BULLION", "METALS"], (60, 9500), ["Sovereign Vault", "Aurum", "Mintline"]),
    ("5122", "pharmaceutical wholesaler", "wholesales prescription and over-the-counter medicines to independent pharmacies and clinics", ["Case of paracetamol 500mg", "Prescription-only order", "Vaccine cold-chain box", "OTC allergy range", "Wound-care pack"], ["PHARMA", "WHOLESALE MED"], (150, 8000), ["Pillbox", "Carewell Wholesale", "Remedia"]),
    ("5211", "builders merchant", "sells timber, plasterboard, cement, bricks and insulation to tradespeople and self-builders, with yard collection and delivery", ["Treated timber 47x100", "Plasterboard sheet", "Cement 25kg", "Loft insulation roll", "Facing bricks per pack"], ["BUILDERS MERCH", "TIMBER"], (20, 3800), ["Yardley", "Stonegate", "Joistworks"]),
    ("5251", "hardware store", "high-street hardware shop selling hand tools, fixings, paint brushes, garden tools and household items, plus key cutting", ["Claw hammer", "Box of screws", "Paint brush set", "Key cutting", "Extension lead"], ["HARDWARE", "DIY"], (3, 140), ["Nuts & Bolts", "Corner Hardware", "Toolhouse"]),
    ("5261", "garden centre", "garden centre selling plants, compost, seeds, pots and garden furniture", ["Bedding plants tray", "Multi-purpose compost 50L", "Fruit tree", "Glazed pot", "Seed potatoes"], ["GARDEN CTR", "NURSERY"], (8, 600), ["Bloomfield", "Greenacre", "Old Orchard"]),
    ("5411", "neighbourhood supermarket", "full-range grocery store selling fresh produce, chilled food, household goods and an in-store bakery counter", ["Weekly shop", "Fresh produce", "Chilled ready meals", "Household cleaning", "Bakery counter"], ["SUPERMKT", "FOODSTORE"], (4, 220), ["Freshway", "Daily Basket", "Market Square Foods"]),
    ("5462", "bakery", "craft bakery baking bread, pastries and celebration cakes on site for walk-in customers and pre-orders", ["Sourdough loaf", "Croissant", "Celebration cake 8in", "Bread subscription weekly", "Pastry box"], ["BAKERY", "BAKEHOUSE"], (3, 95), ["Crumb", "Rising Loaf", "Flour & Fire"]),
    ("5499", "specialty food shop", "delicatessen selling cheese, cured meats, olive oil and imported jars, plus hampers", ["Cheese selection 500g", "Extra virgin olive oil", "Gift hamper", "Charcuterie board pack", "Artisan crackers"], ["DELI", "FINE FOODS"], (5, 180), ["Larder", "Olive & Rind", "Provender"]),
    ("5533", "auto parts retailer", "sells car parts and accessories: brake pads, batteries, filters, wipers and oils, with click-and-collect", ["Brake pad set", "Car battery 70Ah", "Oil filter", "Wiper blades pair", "Engine oil 5L"], ["AUTO PARTS", "MOTOR SPARES"], (6, 380), ["Partsmart", "Gearbox Spares", "Axle & Co"]),
    ("5541", "fuel station", "attended fuel station with forecourt pumps, a small shop and a car wash bay", ["Unleaded per litre", "Diesel per litre", "Car wash token", "Screenwash", "Snacks"], ["SERVICE STN", "FUEL"], (10, 150), ["Roadstop", "Crossways Fuel", "Westgate Services"]),
    ("5651", "family clothing store", "sells everyday clothing for men, women and children, plus school uniforms in season", ["Kids school jumper", "Women's jeans", "Men's shirt", "Baby bodysuit pack", "Rain jacket"], ["CLOTHING", "FASHIONS"], (6, 160), ["Threadline", "Hearth & Home Clothing", "Kinwear"]),
    ("5661", "shoe shop", "independent shoe retailer with children's fitting service, work boots and casual footwear", ["Children's school shoes", "Leather work boots", "Running trainers", "Slippers", "Shoe care kit"], ["SHOES", "FOOTWEAR"], (10, 220), ["Stride", "Sole Mates", "Bootroom"]),
    ("5712", "furniture retailer", "showroom selling sofas, beds, dining tables and storage furniture with home delivery", ["Three-seat sofa", "King bed frame", "Oak dining table", "Wardrobe", "Mattress"], ["FURNITURE", "INTERIORS"], (60, 4800), ["Oakhaven", "Loungeworks", "Settle & Co"]),
    ("5732", "electronics retailer", "sells televisions, headphones, smart-home devices and phone accessories in store and online", ["55in television", "Wireless headphones", "Smart speaker", "Phone case", "Soundbar"], ["ELECTRONICS", "TECH STORE"], (10, 2200), ["Pixelworks", "Volta Electronics", "Signal Street"]),
    ("5733", "music shop", "sells guitars, keyboards, drums, sheet music and accessories, with instrument hire", ["Acoustic guitar", "Digital piano", "Guitar strings", "Drum sticks", "Sheet music book"], ["MUSIC", "INSTRUMENTS"], (5, 2600), ["Fretboard", "Tempo", "Bluenote Music"]),
    ("5812", "restaurant", "sit-down restaurant with table service serving lunch and dinner, plus private dining bookings", ["Two-course lunch", "Tasting menu", "Private dining deposit", "Wine pairing", "Sunday roast"], ["RESTAURANT", "KITCHEN"], (18, 650), ["Saffron Table", "The Linden", "Copper Pot"]),
    ("5813", "bar", "late-licence bar serving beer, wine and cocktails, with live music at weekends", ["Pint of lager", "Cocktail", "Bottle of wine", "Bar tab", "Event entry"], ["BAR", "TAPROOM"], (5, 320), ["Lantern", "The Tap & Barrel", "Night Owl"]),
    ("5814", "fast food outlet", "counter-service burger and wrap shop with takeaway and delivery-app orders", ["Burger meal", "Wrap", "Fries", "Milkshake", "Family bucket"], ["BURGERS", "GRILL"], (4, 45), ["Smash Shack", "Grill Box", "Quickbite"]),
    ("5912", "pharmacy", "community pharmacy dispensing prescriptions and selling over-the-counter medicines, with flu vaccinations", ["Prescription charge", "Flu vaccination", "Pain relief", "Allergy tablets", "First-aid kit"], ["PHARMACY", "CHEMIST"], (3, 80), ["Wellbeing Pharmacy", "Greenfield Chemist", "Carepoint"]),
    ("5940", "bicycle shop", "sells road, hybrid and electric bikes, parts and accessories", ["Hybrid bike", "E-bike", "Inner tube", "Bike lights set", "Helmet"], ["CYCLES", "BIKES"], (8, 3400), ["Spokes", "Chainline", "Freewheel"]),
    ("5941", "sporting goods store", "sells football, tennis, running and gym equipment and team kit", ["Football boots", "Tennis racket", "Yoga mat", "Dumbbell set", "Team kit order"], ["SPORTS", "SPORT"], (6, 600), ["Goalpost", "Matchday Sports", "Endurance"]),
    ("5942", "bookshop", "independent bookshop selling new fiction, non-fiction and children's books, with author events", ["Paperback novel", "Hardback non-fiction", "Children's picture book", "Book token", "Author event ticket"], ["BOOKS", "BOOKSHOP"], (5, 90), ["Chapter & Verse", "Dog-Ear Books", "Marginalia"]),
    ("5944", "jewellery store", "sells rings, necklaces and watches, with engraving", ["Engagement ring", "Silver necklace", "Wristwatch", "Earrings", "Engraving"], ["JEWELLERS", "JEWELRY"], (25, 7500), ["Goldcrest", "Facet", "Lustre"]),
    ("5945", "toy and game shop", "sells toys, board games, jigsaws and model kits", ["Board game", "Construction set", "Jigsaw 1000pc", "Model kit", "Soft toy"], ["TOYS", "GAMES"], (4, 160), ["Playbox", "Meeple & Co", "Tin Soldier"]),
    ("5992", "florist", "florist selling bouquets, wedding flowers and funeral tributes, with local delivery", ["Hand-tied bouquet", "Wedding buttonholes", "Funeral wreath", "Plant gift", "Delivery charge"], ["FLORIST", "FLOWERS"], (15, 900), ["Petal & Stem", "Bloom Room", "Larkspur"]),
    ("5995", "pet shop", "sells pet food, bedding, toys and aquarium supplies", ["Dry dog food 12kg", "Cat litter", "Aquarium filter", "Dog bed", "Bird seed"], ["PET STORE", "PET SUPPLIES"], (4, 260), ["Whiskers", "Tailwaggers", "Fin & Feather"]),
    ("5977", "cosmetics shop", "sells skincare, make-up and fragrances, with in-store consultations", ["Moisturiser", "Foundation", "Eau de parfum", "Lip set", "Gift set"], ["BEAUTY", "COSMETICS"], (6, 180), ["Glow Lab", "Blush", "Velvet"]),
    ("7011", "hotel", "independent hotel with 28 rooms, breakfast included, and a small function room", ["Double room per night", "Family room per night", "Function room hire", "Late checkout", "Breakfast for non-residents"], ["HOTEL", "INN"], (60, 1400), ["Harbour View", "The Granary", "Kingsmead"]),
    ("7230", "hair salon", "hair and beauty salon offering cuts, colour, blow-dries and barbering", ["Cut and finish", "Full colour", "Blow-dry", "Beard trim", "Bridal trial"], ["SALON", "HAIR"], (12, 260), ["Mane Street", "Shears", "Studio Nine"]),
    ("7298", "day spa", "day spa offering massages, facials and spa packages", ["60-minute massage", "Facial", "Spa day package", "Couples treatment", "Gift voucher"], ["SPA", "WELLNESS"], (40, 480), ["Serenity", "Stillwater Spa", "Lotus"]),
    ("7372", "software developer", "builds custom web and mobile applications for clients on fixed-price projects and monthly retainers", ["Discovery sprint", "Monthly retainer", "App build milestone", "Support hours bundle", "Hosting setup"], ["SOFTWARE", "DIGITAL"], (400, 12000), ["Codewright", "Pixel & Pine", "Stackhaus"]),
    ("7538", "auto repair garage", "independent garage doing servicing, MOT-style inspections, brakes, clutches and diagnostics", ["Full service", "Brake pads fitted", "Clutch replacement", "Diagnostic check", "Annual inspection"], ["GARAGE", "AUTO REPAIR"], (40, 1600), ["Mile End Motors", "Torque", "Piston Lane"]),
    ("7542", "car wash", "hand car wash and valeting with subscription washes", ["Exterior wash", "Full valet", "Monthly wash plan", "Interior shampoo", "Wax"], ["CAR WASH", "VALET"], (6, 140), ["Suds", "Shine Station", "Gleam"]),
    ("7832", "cinema", "two-screen independent cinema with bar and snacks", ["Adult ticket", "Child ticket", "Popcorn large", "Membership annual", "Private screening"], ["CINEMA", "PICTUREHOUSE"], (6, 400), ["Regent", "Electric Lantern", "Starlight"]),
    ("7997", "golf and country club", "members' golf club with annual subscriptions, green fees for visitors, and a clubhouse", ["Annual membership", "Visitor green fee", "Buggy hire", "Lesson with pro", "Locker rental"], ["GOLF CLUB", "COUNTRY CLUB"], (20, 2400), ["Heathfield", "Oakmere", "Links End"]),
    ("8021", "dental practice", "private dental practice offering check-ups, hygiene, fillings, whitening and orthodontics", ["Check-up", "Hygienist visit", "White filling", "Teeth whitening", "Aligner treatment deposit"], ["DENTAL", "DENTISTS"], (45, 3500), ["Bright Smile", "Molar & Co", "Pearl Dental"]),
    ("8043", "opticians", "opticians selling glasses and contact lenses, with eye tests", ["Eye test", "Single-vision glasses", "Varifocals", "Contact lenses monthly", "Sunglasses"], ["OPTICIANS", "EYEWEAR"], (20, 650), ["Clearview", "Focus Optical", "Lens & Frame"]),
    ("8220", "private college", "private college running accredited diploma and degree programmes with termly tuition fees", ["Term tuition fee", "Application fee", "Exam resit fee", "Library fine", "Graduation gown hire"], ["COLLEGE", "INSTITUTE"], (40, 9000), ["Westbrook College", "Ashworth Institute", "Northgate College"]),
    ("8299", "tutoring and course provider", "runs short courses and tutoring in languages, coding and exam preparation, online and in person", ["Ten-week language course", "Coding bootcamp deposit", "Exam prep session", "Private tutoring hour", "Course materials"], ["ACADEMY", "LEARNING"], (25, 3000), ["Brightpath", "Learnwell", "Polyglot Hub"]),
    ("8398", "charity", "registered charity running a food bank and youth programmes, taking card donations online and at events", ["One-off donation", "Monthly donation", "Event ticket", "Charity shop voucher", "Sponsorship"], ["CHARITY", "FOUNDATION"], (5, 500), ["Open Door Trust", "Hearthstone Foundation", "Kindred"]),
    ("8931", "bookkeeping firm", "bookkeeping, payroll and year-end accounts for sole traders and small companies", ["Monthly bookkeeping", "Payroll per employee", "Year-end accounts", "VAT return", "Software setup"], ["ACCOUNTANTS", "BOOKKEEPING"], (60, 2400), ["Ledgerline", "Tally & Co", "Balance Books"]),
]
PD = {p[0]: p for p in P}

# mixed businesses: (primary, secondary, primary_share)
MIXED = [("5261", "5812", 70), ("5812", "5462", 64), ("5940", "7538", 58), ("5912", "5977", 76),
         ("5942", "5814", 55), ("5541", "7542", 71), ("0742", "5995", 68)]

PREFIX = ["SQ *", "SP *", "PAYFAC*", "TST* ", "PP*", "", "", "", "ZTL*"]
CHANNELS = ["chip", "contactless", "e-commerce", "MOTO", "chip", "contactless"]


def trade_name(p):
    return pick(p[6]) + pick(["", " Ltd" if True else "", " & Co", ""]).strip() if R.random() < 0.3 else pick(p[6])


def descriptor(name, loc, city):
    pre = pick(PREFIX)
    nm = name.upper().replace("&", "AND")
    if R.random() < 0.4:
        nm = nm[:R.randint(10, 16)]
    tail = city.upper()[:10] if R.random() < 0.6 else pick(["555-01%02d" % R.randint(0, 99), "WWW.EXAMPLE.COM"])
    return f"{pre}{nm} {tail}".strip()


def descriptor_rows(p, name, loc, city, n, d0, ds, mixed_p=None):
    rows = []
    for i in range(n):
        pp = mixed_p if (mixed_p and R.random() < 0.35) else p
        lo, hi = pp[5]
        amt = round(R.uniform(lo, min(hi, lo * 6 + 20)), 2)
        d = d0 + dt.timedelta(days=R.randint(0, 25))
        rows.append([fdate(d, ds), descriptor(name, loc, city), money(amt, loc, plain=True), pick(CHANNELS),
                     pick(pp[3])])
    rows.sort(key=lambda r: r[0])
    return rows


def app_summary(p, legal, trade, loc, city, ds, d0, mixed=None, desc_override=None, layout=None, unknown=False):
    owner = person()
    yrs = R.randint(1, 22)
    vol = R.choice([8, 15, 22, 40, 65, 120]) * 1000
    if unknown:
        desc = pick(["See attached business plan (not received).", "General trading - details to follow.",
                     "Various. Merchant to confirm.", "As per website."])
    elif desc_override:
        desc = desc_override
    elif mixed:
        sp, ss, share = mixed
        desc = (f"We operate a {sp[1]} ({sp[2]}). We also run a {ss[1]} on the same premises. "
                + pick([f"Roughly {share}% of card takings come from the {sp[1]} side and {100 - share}% from the {ss[1]}.",
                        f"Expected card volume split: {ss[1]} {100 - share}%, {sp[1]} {share}%.",
                        f"The {ss[1]} accounts for about {100 - share} per cent of turnover; the rest is the {sp[1]}."]))
    else:
        desc = pick([f"We are a {p[1]}: {p[2]}.", f"{p[2][0].upper() + p[2][1:]}.",
                     f"Business type: {p[1]}. We {pick(['provide', 'run', 'offer'])} {p[2]}."])
    city_s = city[0] + (", " + city[1] if city[1] else "")
    fields = [("Legal name", legal), ("Trading name", trade), ("Registered address", f"{R.randint(2, 240)} {pick(['High Street', 'Mill Lane', 'Station Road', 'Commerce Way', 'Elm Avenue', 'Harbour Road'])}, {city_s}"),
              ("Principal", owner), ("Phone", phone(loc)), ("Email", email(owner)), ("Years trading", str(yrs)),
              ("Business description", desc), ("Expected monthly card volume", money(vol, loc)),
              ("Average ticket", money(round(sum(p[5]) / 4, 2), loc)),
              ("Card present / not present", pick(["90 / 10", "70 / 30", "40 / 60", "15 / 85", "100 / 0"])),
              ("Website", f"www.{trade.lower().replace(' ', '').replace('&', 'and')[:18]}.example.com")]
    layout = layout or pick(["form", "email", "crm", "fax", "app", "sheet"])
    if layout == "form":
        body = "MERCHANT APPLICATION - SUMMARY\n" + "\n".join(f"{k}: {v}" for k, v in fields) + \
            f"\nSubmitted: {fdate(d0, ds)}\nSales rep: {person()}"
        return ("Merchant application summary", body, "web form", "acquirer onboarding portal", False)
    if layout == "email":
        rep = person()
        body = (f"From: {email(rep, 'example.net')}\nTo: underwriting@example.net\nSubject: New merchant - {trade}\n\n"
                f"Hi team,\n\nPlease see the new application below. I met {owner} on site{pick([' last week', '', ' on Tuesday'])}.\n\n"
                + "\n".join(f"- {k}: {v}" for k, v in fields[:9]) +
                f"\n\n{pick(['Happy to answer questions.', 'Let me know if you need more.', 'Thanks, shout if anything is missing.'])}\n{rep}")
        return ("Sales rep email", body, "email", rep, False)
    if layout == "crm":
        rows = [[k, v] for k, v in fields]
        body = f"CRM export | Case {pick(['ONB', 'MER', 'APP'])}-{R.randint(10000, 99999)} | Stage: Underwriting\n" + \
            table(["Field", "Value"], rows, wrap_col=1, wrap_at=70)
        return ("Application record export", body, "CRM export", "onboarding CRM", True)
    if layout == "fax":
        body = (f"FAX COVER SHEET\nTo: Merchant Services Underwriting   From: {owner}\nPages: 3 (incl. cover)\nRe: card terminal application\n"
                f"Message: {pick(['form attached, sorry for handwriting', 'please call if unclear', 'second page is my notes'])}\n\n"
                "[Scanned page 2 - handwritten notes, transcribed]\n"
                + ocr("\n".join(f"{k} - {v}" for k, v in fields), 0.05, protect=[legal, trade, desc]))
        return ("Faxed application", body, "fax scan", owner, True)
    if layout == "app":
        body = ("[Screenshot transcription - merchant sign-up app, step 3 of 4]\n"
                f"< Back                     Your business\n\n" + "\n".join(f"{k.upper()}\n  {v}\n" for k, v in fields[:9])
                + "\n[ Continue ]")
        return ("Mobile app sign-up screenshot", body, "app screenshot", "merchant sign-up app", True)
    body = "Pasted from onboarding tracker (spreadsheet)\n" + table([k for k, _ in fields[:8]], [[v for _, v in fields[:8]]], misalign=True)
    return ("Onboarding tracker paste", body, "spreadsheet paste", "onboarding tracker", True)


def website(p, trade, loc, mixed=None, long=False, parked=False):
    if parked:
        return ("Website excerpt", f"{trade}\n\nSite coming soon. Sign up for updates!\n\n(c) {trade}. All rights reserved.", "website")
    style = pick(["about", "catalogue", "social", "listing"])
    items = list(p[3])
    R.shuffle(items)
    paras = [f"Welcome to {trade}. " + pick([f"We are a {p[1]} and we {pick(['love', 'take pride in', 'focus on'])} what we do.",
                                              f"Family-run since {R.randint(1985, 2022)}, we are a {p[1]} serving the local area.",
                                              f"Your local {p[1]}."]),
             pick([f"What we do: {p[2]}.", f"We specialise in this: {p[2]}.", f"Services and products: {p[2]}."])]
    if mixed:
        ss = mixed[1]
        paras.append(pick([f"Don't miss our {ss[1]} - {ss[2]}.", f"New this year: our {ss[1]}, offering {ss[2]}."]))
    if long:
        paras += [pick(["Opening hours: Mon-Fri 8:30-18:00, Sat 9:00-17:00, Sun closed.", "Open seven days. Bank holidays 10:00-16:00."]),
                  "FAQ\nQ: Do you deliver? A: " + pick(["Yes, within 10 miles.", "Not at the moment.", "Ask in store."]) +
                  "\nQ: Can I pay by card? A: Yes, all major cards and phone wallets.\nQ: Do you offer gift vouchers? A: " +
                  pick(["Yes, from 10 upwards.", "Yes, in store only."]),
                  pick(["Our team has more than 40 years of combined experience.", "We are proud to be independent and locally owned.",
                        "Rated 4.8 out of 5 by our customers."]),
                  "Customer review: \"" + pick(["Friendly, quick and fair prices.", "Will definitely come back.", "Sorted everything in one visit."]) + "\""]
    if style == "catalogue" or (long and R.random() < 0.5):
        lo, hi = p[5]
        rows = [[f"{pick('ABCDEFG')}{R.randint(100, 999)}", it, money(round(R.uniform(lo, hi), 2), loc)] for it in items]
        if mixed:
            ss = mixed[1]
            rows += [[f"X{R.randint(100, 999)}", it, money(round(R.uniform(*ss[5]), 2), loc)] for it in ss[3][:2]]
        paras.append("Price list (extract)\n" + table(["Code", "Item", "Price"], rows))
    else:
        paras.append("Popular: " + ", ".join(items[:4]) + ".")
    if style == "social":
        head = f"[Social media profile, transcribed]\n@{trade.lower().replace(' ', '')[:15]} | {R.randint(200, 9000)} followers\nBio: {p[1].capitalize()} | {pick(['DM for bookings', 'Link below', 'Est. locally'])}\n\nPinned post:\n"
        return ("Social media profile", head + "\n\n".join(paras), "social media")
    if style == "listing":
        head = f"[Marketplace storefront listing]\nSeller: {trade}   Rating: {R.randint(40, 50) / 10}   Category (seller-chosen): {pick(['Home', 'Shopping', 'Local services', 'Other'])}\n\n"
        return ("Marketplace storefront listing", head + "\n\n".join(paras), "marketplace page")
    return ("Website excerpt", "\n\n".join(paras), "website")


def build_mcc(i, spec):
    """spec: dict(kind=normal|mixed|superseded|unknown|misleading, code)"""
    loc = pick(["US", "UK", "UK", "US", "EU"])
    city = pick(CITIES[loc])
    ds = pick(dstyles(loc))
    d0 = dt.date(2026, R.randint(8, 11), R.randint(1, 26))
    kind = spec["kind"]
    noise, novel = [], False
    mixed = None
    if kind == "mixed":
        a, b, share = spec["mixed"]
        p, ps = PD[a], PD[b]
        mixed = (p, ps, share)
        nm_src = ps if R.random() < 0.5 else p
    elif kind == "unknown":
        p = PD[pick(["5399" if False else "5651", "5045", "8931", "5499"])]
        nm_src = None
    else:
        p = PD[spec["code"]]
        nm_src = p
    trade = pick(nm_src[6]) if nm_src else pick(["Northfield Trading", "Alder Holdings", "Kestrel Ventures", "Bramley Group"])
    if kind == "misleading":
        mis = PD[spec["mislead"]]
        trade = pick(p[6]).split()[0] + " " + pick([w for w in mis[4]]).title()
        noise.append("misleading_trading_name")
    legal = trade + pick([" Ltd", " LLC", " Limited", " Inc.", " SARL", " BV"]) if R.random() < 0.6 else person() + " t/a " + trade
    docs = []
    superseded = False
    lay = spec.get("layout")
    if kind == "superseded":
        old = PD[spec["old"]]
        t, b, ch, src, nv = app_summary(old, legal, trade, loc, city, ds, d0, layout=lay)
        docs.append({"type": t, "date": fdate(d0, ds), "source": src, "body": b, "ch": ch, "novel": nv})
        superseded = True
        noise.append("superseded_application")
    else:
        t, b, ch, src, nv = app_summary(p, legal, trade, loc, city, ds, d0, mixed=mixed, layout=lay, unknown=(kind == "unknown"))
        docs.append({"type": t, "date": fdate(d0, ds), "source": src, "body": b, "ch": ch, "novel": nv})
    ds2 = pick(dstyles(loc)) if R.random() < 0.4 else ds
    if ds2 != ds:
        noise.append("mixed_date_formats")
    long = R.random() < 0.35
    wt, wb, wch = website(p, trade, loc, mixed=mixed, long=long, parked=(kind == "unknown"))
    nrows = R.randint(3, 8)
    rows = descriptor_rows(p, trade, loc, city[0], nrows, d0 - dt.timedelta(days=30), ds2,
                           mixed_p=(mixed[1] if mixed else None))
    if kind == "unknown":
        for r in rows:
            r[1] = pick(PREFIX) + "MERCHANT " + str(R.randint(1000, 9999))
            r[4] = "n/a"
    desc_as_table = R.random() < 0.6
    if desc_as_table:
        dtext = table(["Date", "Descriptor", "Amount", "Entry", "Item note"], rows, misalign=R.random() < 0.3)
        noise += ["table"]
    else:
        dtext = "\n".join(f"{r[0]}  {r[1]}  {r[2]}  ({r[3]})" for r in rows)
    dtext = pick(["Sample transactions from the merchant's previous processor:", "Test transactions (pilot terminal):",
                  "Sample descriptors supplied by the merchant:", "Statement extract provided by applicant:"]) + "\n" + dtext
    d1 = d0 + dt.timedelta(days=R.randint(1, 6))
    if kind == "superseded":
        rep = person()
        amend = pick([f"Correction to our application: we have changed what we do. {p[2][0].upper() + p[2][1:]}. Please ignore the earlier business description.",
                      f"Update: the earlier form described our old business, which closed. We now run a {p[1]}: {p[2]}.",
                      f"Please replace the business description on file. Correct description: {p[1]} - {p[2]}. The previous one was from the old owner."])
        body = (f"From: {email(rep)}\nTo: onboarding@example.net\nSubject: RE: Application {trade} - amended details\n\n"
                f"Hello,\n\n{amend}\n\nUpdated sample transactions below.\n\n{dtext}\n\nRegards,\n{rep}")
        docs.append({"type": wt, "date": fdate(d0, ds2), "source": wch, "body": wb, "ch": wch, "novel": False})
        docs.append({"type": "Amended application email", "date": fdate(d1, ds2), "source": "email", "body": body, "ch": "email", "novel": False})
    else:
        three = R.random() < 0.7
        if three:
            docs.append({"type": wt, "date": fdate(d0, ds2), "source": wch, "body": wb, "ch": wch, "novel": False})
            docs.append({"type": "Sample transaction descriptors", "date": fdate(d1, ds2), "source": pick(["previous processor statement", "pilot terminal log", "merchant upload"]), "body": dtext, "ch": "table" if desc_as_table else "log", "novel": False})
        else:
            docs[0]["body"] += "\n\n" + dtext
            docs.append({"type": wt, "date": fdate(d0, ds2), "source": wch, "body": wb, "ch": wch, "novel": False})
    if R.random() < 0.1 and len(docs) < 3:
        docs.append(dict(docs[0]))
        docs[-1]["type"] += " (duplicate attachment)"
        noise.append("duplicate_attachment")
    if any(d["ch"] in ("fax scan",) for d in docs):
        noise.append("ocr")
    novel = any(d["novel"] for d in docs) or wch == "marketplace page"
    gold = "UNKNOWN" if kind == "unknown" else p[0]
    diff = {"normal": "clean", "mixed": "ambiguous", "superseded": "adversarial", "unknown": "missing",
            "misleading": "adversarial"}[kind]
    if diff == "clean" and ("ocr" in noise or "mixed_date_formats" in noise or "duplicate_attachment" in noise):
        diff = "noisy"
    meta = {"locale": loc, "channels": [d["ch"] for d in docs], "documents": len(docs), "novel_layout": novel,
            "noise": sorted(set(noise)), "superseded": superseded, "mixed_business": kind == "mixed",
            "not_human_gold": True}
    return {"subtask": "mcc", "renderer": docs[0]["ch"], "difficulty": diff, "input": assemble_docs(docs),
            "target": {"code": [gold]}, "meta": meta}


def assemble_docs(docs):
    from common import assemble
    return assemble(docs)


def plan_mcc():
    codes = [p[0] for p in P]
    specs = []
    for a, b, s in MIXED:
        specs.append({"kind": "mixed", "mixed": (a, b, s)})
    sup_pairs = [("5812", "5813"), ("8299", "8220"), ("5945", "5942"), ("7298", "7230")]
    for new, old in sup_pairs:
        specs.append({"kind": "superseded", "code": new, "old": old})
    mis = [("5812", "7011"), ("7230", "5912"), ("5814", "5541")]
    for c, m in mis:
        specs.append({"kind": "misleading", "code": c, "mislead": m})
    specs += [{"kind": "unknown"}, {"kind": "unknown"}]
    used = {s.get("code") for s in specs} | {s["mixed"][0] for s in specs if s["kind"] == "mixed"}
    rest = [c for c in codes if c not in used]
    R.shuffle(rest)
    while len(specs) < 50:
        specs.append({"kind": "normal", "code": rest.pop() if rest else pick(codes)})
    R.shuffle(specs)
    return specs
