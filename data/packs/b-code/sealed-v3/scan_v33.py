"""v3.3 coherence scan for b-code sealed-v3 (findings F458, F458 items 5 and 6).

Reads src.jsonl and sealed.meta.jsonl and checks dates, identities and domain fit across the
documents of every packet, from the rendered text. Keeps every v3.2 check and adds two classes:
prior_limits_fit_line (each expiring-coverage row has a limit form that fits its line of business) and
thread_times_forward (timestamps inside a chat, secure message thread, ticket export or call note never go backwards).
Prints counts per check class; exit code 1 on any failure.
Run: .venv\\Scripts\\python.exe data\\packs\\b-code\\sealed-v3\\scan_v33.py [src.jsonl sealed.meta.jsonl]
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MON = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
MNAME = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*"
PATS = [
    (re.compile(r"(?<![\d/.])(\d{4})-(\d{2})-(\d{2})(?![\d])"), lambda g, uk: (int(g[0]), int(g[1]), int(g[2]))),
    (re.compile(r"(?<![\d/.])(\d{1,2})/(\d{1,2})/(\d{4})(?![\d])"),
     lambda g, uk: (int(g[2]), int(g[1]), int(g[0])) if uk else (int(g[2]), int(g[0]), int(g[1]))),
    (re.compile(r"(?<![\d/.])(\d{1,2})/(\d{1,2})/(\d{2})(?![\d/])"), lambda g, uk: None if uk else (2000 + int(g[2]), int(g[0]), int(g[1]))),
    (re.compile(r"(?<![\d.])(\d{2})\.(\d{2})\.(\d{4})(?![\d])"), lambda g, uk: (int(g[2]), int(g[1]), int(g[0]))),
    (re.compile(MNAME + r" (\d{1,2}),? (\d{4})"), lambda g, uk: (int(g[2]), MON[g[0][:3].lower()], int(g[1]))),
    (re.compile(r"(?<!\d)(\d{1,2}) " + MNAME + r" (\d{4})"), lambda g, uk: (int(g[2]), MON[g[1][:3].lower()], int(g[0]))),
]
HDR = re.compile(r"^=== Document (\d+) of (\d+): ([^,\n]+), (.+), ([^,\n]+) ===$", re.M)


def dates_in(text, uk):
    out, taken = [], []
    for rx, fn in PATS:
        for m in rx.finditer(text):
            if any(a <= m.start() < b for a, b in taken):
                continue
            try:
                v = fn(m.groups(), uk)
                if v:
                    out.append((m.start(), dt.date(*v)))
                    taken.append((m.start(), m.end()))
            except ValueError:
                pass
    return [d for _, d in sorted(out)]


def split_docs(text):
    hs = list(HDR.finditer(text))
    docs = []
    for i, h in enumerate(hs):
        body = text[h.end():hs[i + 1].start() if i + 1 < len(hs) else len(text)]
        docs.append({"type": h.group(3), "date_s": h.group(4), "src": h.group(5), "body": body})
    return docs


def hdr_date(d, uk, prev):
    ds = dates_in(d["date_s"], uk)
    if ds:
        return ds[0]
    m = re.match(r"[A-Za-z]+ (\d{1,2}) ([A-Za-z]+)$", d["date_s"].strip())  # UK "Weekday d Month": year from previous doc
    if m and prev:
        for y in (prev.year, prev.year + 1):
            c = dt.date(y, MON[m.group(2)[:3].lower()], int(m.group(1)))
            if c >= prev:
                return c
    return None


US_FAMILY = {"CC": "card", "CR": "bureau", "CSA": "bank", "DC": "collector", "MT": "transfer", "MTG": "mortgage",
             "PL": "loan", "SL": "student", "VL": "auto", "PP": "prepaid"}
UK_FAMILY = {"PCA": "bank", "OD": "bank", "DCC": "bank", "FPS": "bank", "PKG": "bank", "ATM": "bank",
             "MOT": "insurer", "TRV": "insurer", "PET": "insurer", "BC": "insurer", "EM": "emoney", "MR": "remit"}
LINE_OF = {"WTR": "PROP", "FIR": "PROP", "WTH": "PROP", "CRM": "CRIME", "CYB": "CYBER", "EQB": "PROP", "LIA": "GL",
           "VEH": "AUTO", "WKC": "WC", "MAR": "CARGO", "OTH": "PROP", "FLD": "PROP", "ERT": "PROP", "BIT": "PROP"}
# independent keyword families: a loss description must name a cause that fits its peril family
KW = {"WTR": r"water|leak|pipe|copper line|split|drain|sewer|sprinkler|seepage|hose|membrane|roof|shower|ice machine|dishwasher",
      "FIR": r"fire|explosion|blast|flue|ignit", "WTH": r"wind|storm|hurricane|tornado|hail|lightning|snow|ice|froze|frozen",
      "CRM": r"break-in|burglar|forced|stole|stolen|missing|theft|holdup|threatened|diverted|fraud|impersonation|vandal|malicious|shortage",
      "CYB": r"ransomware|records|data|mailbox|email account|phishing", "EQB": r"compressor|gearbox|bearing|short circuit|breakdown|surge|spike|freezer|cooler|transformer",
      "LIA": r"slipped|tripped|fell|injured|allergic|alleges|deadline|advice|damaged neighbour|struck|cracked|bitten|claimant",
      "VEH": r"rear|collision|intersection|t-bone|side impact|left road|lost control|parked|deer|windshield|glass|stolen|break-in|struck",
      "WKC": r"employee|laceration|injury|carpal|hearing|strain", "MAR": r"container|cargo|cartons|reefer|vessel|overturned|derail|temperature",
      "OTH": r"truck backed|drove into|tree|crane|knocked|forklift", "FLD": r"river|flood|surface water|drains", "ERT": r"earthquake",
      "BIT": r"civil authority|cordon|utility outage|grid failure|outage"}
OCCUP = {"restaurants": ["Restaurant", "Restaurant - bar", "Central kitchen", "Office (admin)"],
         "warehousing": ["Warehouse", "Distribution center", "Cold storage", "Office"],
         "commercial real estate": ["Office building", "Mixed use - retail/office", "Parking structure"],
         "light manufacturing": ["Manufacturing", "Machine shop", "Warehouse", "Office"],
         "general contracting": ["Contractor yard", "Office", "Equipment storage"],
         "trucking": ["Truck terminal", "Maintenance garage", "Office", "Yard"],
         "accounting and consulting": ["Office", "Office suite", "Records storage"],
         "hospitality": ["Hotel", "Hotel - limited service", "Conference center"],
         "import and distribution": ["Warehouse", "Cold storage", "Office", "Bonded warehouse"],
         "retail": ["Retail store", "Retail - strip center unit", "Warehouse", "Office"]}
LOW_RISE = {"Frame", "Joisted masonry", "Non-combustible", "Masonry non-combustible"}
LOB_BY_BUSINESS = {"restaurants": ["LOB-CP", "LOB-GL", "LOB-WC", "LOB-UMB", "LOB-CA"],
                   "warehousing": ["LOB-CP", "LOB-GL", "LOB-CA", "LOB-WC", "LOB-UMB", "LOB-IM"],
                   "commercial real estate": ["LOB-CP", "LOB-GL", "LOB-UMB"],
                   "light manufacturing": ["LOB-CP", "LOB-GL", "LOB-WC", "LOB-UMB", "LOB-CY", "LOB-IM"],
                   "general contracting": ["LOB-GL", "LOB-CA", "LOB-WC", "LOB-IM", "LOB-UMB"],
                   "trucking": ["LOB-CA", "LOB-WC", "LOB-GL", "LOB-UMB", "LOB-IM"],
                   "accounting and consulting": ["LOB-PL", "LOB-CY", "LOB-BOP", "LOB-GL"],
                   "hospitality": ["LOB-CP", "LOB-GL", "LOB-UMB", "LOB-WC"],
                   "import and distribution": ["LOB-OM", "LOB-CP", "LOB-WC", "LOB-GL"],
                   "retail": ["LOB-CP", "LOB-GL", "LOB-BOP", "LOB-UMB", "LOB-WC"]}
CLASSES = ["header_dates_ordered", "no_doc_mentions_later_date", "complaint_events_before_first_contact",
           "holding_reply_after_first_contact", "complaint_one_firm_one_customer", "complaint_issues_fit_product",
           "loss_dates_before_valuation", "valuation_before_receipt", "losses_inside_policy_years", "claim_year_matches_loss_date",
           "recent_losses_open", "narrative_and_comments_match_loss_run", "loss_description_fits_peril", "loss_line_fits_peril",
           "occupancy_fits_business", "construction_fits_stories", "lob_fits_business",
           "prior_limits_fit_line", "thread_times_forward"]
# v3.3: limit forms a reader would expect for each line on an expiring-coverage summary (written independently of author.py)
N = r"\d{1,3}(?:,\d{3})+"
LIMIT_FIT = [
    (r"Property|Building and Contents|Commercial Property", rf"Blanket per SOV(, {N} AOP deductible)?"),
    (r"General Liability|CGL|Commercial General Liability", rf"{N}( each occurrence)? / {N}( aggregate)?"),
    (r"Workers Compensation|WC/EL|Workers' Comp", rf"Statutory / EL {N} / {N} / {N}"),
    (r"Umbrella|Excess Liability", rf"{N} xs primary|{N} each occurrence / aggregate"),
    (r"Business Auto|Commercial Auto|Fleet Auto", rf"{N} CSL"),
    (r"Equipment Floater|Contractors Equipment|Inland Marine", rf"{N} per occurrence|Per equipment schedule, {N} any one item|{N} any one loss, scheduled equipment"),
    (r"Ocean Cargo|Marine Cargo", rf"{N} any one (vessel or )?conveyance"),
    (r"Cyber|Cyber Liability", rf"{N} aggregate"),
    (r"Professional Liability|E&O \(Professional Liability\)", rf"{N} aggregate|{N} each claim / ({N} )?aggregate"),
    (r"Business Owners Policy|BOP", rf"Building and BPP per SOV; liability {N} / {N}"),
    (r"Crime", rf"{N} per (occurrence|loss)"),
]
THREAD_TYPES = {"chat transcript", "secure message thread", "ticket export", "call note"}
TS = re.compile(r"^(?:\[(\d{2}):(\d{2})\]|> \S+ (\d{2}):(\d{2})\s|(\d{2}):(\d{2}) \|)")


def main():
    sp, mp = (Path(sys.argv[1]), Path(sys.argv[2])) if len(sys.argv) > 2 else (HERE / "src.jsonl", HERE / "sealed.meta.jsonl")
    src = [json.loads(l) for l in sp.read_text(encoding="utf-8").splitlines()]
    meta = {m["id"]: m for m in map(json.loads, mp.read_text(encoding="utf-8").splitlines())}
    fails = {c: [] for c in CLASSES}
    checked = {c: 0 for c in CLASSES}

    def chk(cls, ok, iid, why=""):
        checked[cls] += 1
        if not ok:
            fails[cls].append(f"{iid}: {why}")

    for it in src:
        iid, sub, m = it["id"], it["subtask"], meta[it["id"]]
        mm = m["meta"]
        uk = mm["locale"] != "US"
        docs = split_docs(it["input"])
        prev = None
        for d in docs:
            d["date"] = hdr_date(d, uk, prev)
            prev = d["date"] or prev
        if docs and docs[0]["date"] is None:
            # a year-less first header ("Saturday 22 August") takes the latest year that keeps it before the next dated header
            nxt = next((d["date"] for d in docs if d["date"]), None)
            m0 = re.match(r"[A-Za-z]+ (\d{1,2}) ([A-Za-z]+)$", docs[0]["date_s"].strip())
            if nxt and m0:
                for y in (nxt.year, nxt.year - 1):
                    c = dt.date(y, MON[m0.group(2)[:3].lower()], int(m0.group(1)))
                    if c <= nxt:
                        docs[0]["date"] = c
                        break
                prev = docs[0]["date"]
                for d in docs[1:]:
                    d["date"] = hdr_date(d, uk, prev)
                    prev = d["date"] or prev
        for k, d in enumerate(docs):
            if d["type"] in THREAD_TYPES:
                # a short line that shows a date starts a new day; times compare as (day, hh:mm) and must not go backwards
                day, last, ok, n_ts = None, None, True, 0
                for ln in d["body"].splitlines():
                    m2 = TS.match(ln)
                    if m2 is None:
                        ds = dates_in(ln, uk) if len(ln) < 40 else []
                        if ds:
                            day = ds[0]
                        continue
                    g = [x for x in m2.groups() if x is not None]
                    cur = (day or dt.date.min, int(g[0]) * 60 + int(g[1]))
                    n_ts += 1
                    if last is not None and cur < last:
                        ok = False
                    last = cur
                if n_ts:
                    chk("thread_times_forward", ok, iid, f"doc {k + 1} {d['type']}")
            if d["type"] == "prior coverage summary":
                for ln in d["body"].splitlines():
                    p = [x.strip() for x in ln.split("|")]
                    if len(p) != 5 or p[0] in ("Line", "") or set(p[0]) <= set("-+"):
                        continue
                    pat = next((f for names, f in LIMIT_FIT if re.fullmatch(names, p[0])), None)
                    chk("prior_limits_fit_line", pat is not None and re.fullmatch(pat, p[3]) is not None, iid, f"doc {k + 1} {p[0]}: {p[3]}")
        hd = [d["date"] for d in docs]
        chk("header_dates_ordered", None not in hd and all(a <= b for a, b in zip(hd, hd[1:])), iid, str([d["date_s"] for d in docs]))
        if None in hd:
            continue
        if sub.startswith("complaint"):
            first = hd[0]
            for k, d in enumerate(docs):
                body = d["body"].split("-----Original Message-----")[0]
                later = [x for x in dates_in(body, uk) if x > d["date"]]
                chk("no_doc_mentions_later_date", not later, iid, f"doc {k + 1} {later}")
                if d["type"] not in ("firm holding reply",):
                    earlier_hdrs = set(hd[:k])
                    bad = [x for x in dates_in(body, uk) if x >= first and x not in earlier_hdrs]
                    chk("complaint_events_before_first_contact", not bad, iid, f"doc {k + 1} {bad}")
                if d["type"] == "firm holding reply":
                    mt = re.search(r"contacting us on (.+?)\. We are sorry", d["body"])
                    ok = k > 0 and mt is not None and hdr_date({"date_s": mt.group(1)}, uk, first) == first
                    chk("holding_reply_after_first_contact", ok, iid, f"doc {k + 1}")
            firm_src = {d["src"] for d in docs if d["type"] in ("call note", "ticket export", "CRM case export", "firm holding reply")}
            firm_mail = set(re.findall(r"complaints@[a-z.]+", it["input"]))
            cust_src = {d["src"] for d in docs if d["type"] not in ("call note", "ticket export", "CRM case export", "firm holding reply", "web complaint form")}
            accts = set(re.findall(r"Account reference: ending (\d+)|\[Account reference\]\n ending (\d+)", it["input"]))
            chk("complaint_one_firm_one_customer", len(firm_src) <= 1 and len(firm_mail) <= 1 and len(cust_src) <= 1 and len(accts) <= 1,
                iid, f"{len(firm_src)} {len(firm_mail)} {len(cust_src)} {len(accts)}")
            fam = UK_FAMILY if uk else US_FAMILY
            chk("complaint_issues_fit_product", len({fam[c.split('-')[1]] for c in m["target"]["code"]}) == 1, iid, str(m["target"]["code"]))
            continue
        # submissions
        eff, val = dt.date.fromisoformat(mm["effective"]), dt.date.fromisoformat(mm["valuation"])
        win = dt.date(eff.year - mm["policy_years"], eff.month, 1)
        vals = []
        for k, d in enumerate(docs):
            later = [x for x in dates_in(d["body"], uk) if x > d["date"] and x != eff]
            chk("no_doc_mentions_later_date", not later, iid, f"doc {k + 1} {later}")
            if d["type"].startswith("loss run"):
                body = d["body"]
                vm = re.search(r"(?:Valued as of|Valuation date:|val\.)\s*([^\n|(]+?)(?:\s{2,}|\s*\||\s*\(|\n|$)", body)
                v = (dates_in(vm.group(1), uk) or [None])[0] if vm else None
                vals.append(v)
                chk("valuation_before_receipt", v is not None and v <= min(hd), iid, f"doc {k + 1} val {v}")
                rows = [ln for ln in body.splitlines()[3:] if "|" in ln and not ln.startswith(("Subtotal", "Claim No", "CLAIM_NO"))]
                lds = [x for ln in rows for x in dates_in(ln.split("|")[1], uk)]
                chk("loss_dates_before_valuation", v is not None and all(x <= v for x in lds), iid, f"doc {k + 1}")
                chk("losses_inside_policy_years", all(x >= win for x in lds), iid, f"doc {k + 1}")
        if sub == "peril":
            em = re.search(r"last (three|five) policy years", it["input"])
            chk("losses_inside_policy_years", em is not None and {"three": 3, "five": 5}[em.group(1)] == mm["policy_years"], iid, "email years")
        text = it["input"]
        for claim, peril, line, ds, status in mm["row_facts"]:
            ld = dt.date.fromisoformat(ds)
            fam = peril.split("-")[1]
            yy = f"{ld.year % 100:02d}"
            chk("claim_year_matches_loss_date", re.search(r"(?<!\d)" + yy, claim) is not None, iid, claim)
            chk("loss_dates_before_valuation", ld <= val and val <= min(hd), iid, claim)
            chk("losses_inside_policy_years", win <= ld, iid, claim)
            chk("recent_losses_open", (val - ld).days >= 90 or status == "Open", iid, claim)
            chk("loss_line_fits_peril", LINE_OF[fam] == line, iid, claim)
            # the description cell(s) for this claim in the current loss runs (plus a wrapped continuation line)
            lines = text.splitlines()
            descs = []
            for j, ln in enumerate(lines):
                if ln.startswith(claim) or f"| {claim}" in ln or ln.split("|")[0].strip() == claim:
                    parts = ln.split("|")
                    if len(parts) > 4:
                        cont = lines[j + 1].strip() if j + 1 < len(lines) and "|" not in lines[j + 1] else ""
                        descs.append(parts[3] + " " + cont)
            narr = re.search(r"Claim " + re.escape(claim) + r" \(loss date ([^)]+)\):\n  Adjuster summary: ([^\n]+)", text)
            fit = lambda s: re.search(KW[fam], s, re.I) is not None
            ok = bool(descs) and all(fit(x) or ("see" in x.lower() and narr and fit(narr.group(2))) for x in descs)
            chk("loss_description_fits_peril", ok, iid, f"{claim} {peril}")
            if narr:
                chk("narrative_and_comments_match_loss_run", (dates_in(narr.group(1), uk) or [None])[0] == ld, iid, claim)
            for cm in re.finditer(r"- Claim " + re.escape(claim) + r" \(([^)]+)\)", text):
                chk("narrative_and_comments_match_loss_run", (dates_in(cm.group(1), uk) or [None])[0] == ld, iid, claim)
        for d in docs:
            if d["type"] != "schedule of values":
                continue
            for ln in d["body"].splitlines():
                p = [x.strip() for x in ln.split("|")]
                if len(p) == 11 and p[0].isdigit():
                    chk("occupancy_fits_business", p[3] in OCCUP[mm["business"]], iid, p[3])
                    chk("construction_fits_stories", p[4] in LOW_RISE or int(p[6]) >= 1, iid, p[4])
                    chk("construction_fits_stories", int(p[6]) <= 3 or p[4] not in ("Frame", "Joisted masonry", "Non-combustible"), iid, f"{p[4]} {p[6]}")
        if sub == "lob":
            chk("lob_fits_business", set(m["target"]["code"]) <= set(LOB_BY_BUSINESS[mm["business"]]), iid, str(m["target"]["code"]))
    total = sum(len(v) for v in fails.values())
    print(json.dumps({"items": len(src), "checks": {c: {"checked": checked[c], "failures": len(fails[c]), "examples": fails[c][:5]}
                                                    for c in CLASSES}, "total_failures": total}, indent=1))
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
