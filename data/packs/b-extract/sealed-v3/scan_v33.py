"""v3.3 scans (aggregates only): every v3.2 scan plus the v3.3 coherence classes (payslip arithmetic, one pay schedule per applicant,
FNOL timeline and shared facts), and checks.json composition. Run from the repo root with .venv.

    .venv\\Scripts\\python.exe data\\packs\\b-extract\\sealed-v3\\scan_v33.py [--src OTHER.jsonl] [--debug]

With --src it scans that file only and does not write checks.json."""
import json
import re
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SRC = Path(sys.argv[sys.argv.index("--src") + 1]) if "--src" in sys.argv else HERE / "src.jsonl"
src = [json.loads(x) for x in SRC.read_text(encoding="utf-8").splitlines() if x.strip()]
HDR = re.compile(r"^=== Document (\d+) of \d+: .*===$", re.M)


def docs(text):
    parts = HDR.split(text)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}


def norm(x):
    return re.sub(r"[^0-9a-z]", "", x.lower())


SERVICE = ["call back", "on hold", "nobody", "no one", "never answered", "minutes just to", "promised", "still waiting", "dismissive",
           "different answer", "closed the conversation", "read the notes", "generic letter"]
AUTO_WORDS = ["car", "vehicle", "garage", "windscreen", "windshield", "bumper", "plate", "mileage", "bodyshop", "hire car"]
PROP_WORDS = ["dehumidifier", "ceiling", "plaster", "loft", "basement", "tiles", "flooring", "patio", "drying", "roof"]
bad = Counter()
for s in src:
    t, d = s["target"], docs(s["input"])
    # F455 class: every non-UNKNOWN wrapped value (numbers/strings) appears in its cited document.
    for k, v in t.items():
        if isinstance(v, dict) and "value" in v and v["value"] != "UNKNOWN" and v["source_document"]:
            val, body = v["value"], d[v["source_document"]]
            if k in ("injuries", "loan_purpose", "desired_outcome", "date_of_loss", "effective_date", "note_date", "time_of_loss"):
                continue
            if k in ("estimated_amount", "requested_limit", "loan_amount_requested"):
                ok = norm(val.split(".")[0]) in norm(body) or norm(f"{float(val):,.0f}") in norm(body)
            else:
                ok = norm(val) in norm(body)
            if not ok:
                bad[f"F455_{s['subtask']}_{k}"] += 1
    if s["subtask"] == "complaint":
        for it in t["issues"]:
            if it["evidence_quote"] not in d[it["source_document"]]:
                bad["complaint_quote_missing"] += 1
        codes = {i["issue"] for i in t["issues"]}
        cust = " ".join(b for b in d.values()).lower().replace("offered call back", "").replace("nobody else has access", "")
        quotes = " ".join(i["evidence_quote"].lower() for i in t["issues"])
        for ph in SERVICE:
            if ph in cust and ph not in quotes and "poor_service" not in codes:
                # only phrases outside the gold issue sentences count
                bad[f"F456_service_phrase:{ph}"] += 1
    if s["subtask"] == "fnol":
        lob = "auto" if any(w in t["loss_description"]["value"] for w in ["rear-ended", "deer", "side-swiped", "windscreen", "windshield", "stolen", "bollard", "cyclist", "hail"]) else "property"
        text = s["input"].lower()
        other = PROP_WORDS if lob == "auto" else AUTO_WORDS
        for w in other:
            if re.search(r"\b" + re.escape(w) + r"\b", text) and w not in t["loss_description"]["value"] and not (w == "roof" and "hood and roof" in text or w == "roof" and "bonnet and roof" in text):
                bad[f"F458_fnol_{lob}_has:{w}"] += 1
FW = {"Bi-weekly": "biweekly", "Biweekly": "biweekly", "Every 2 weeks": "biweekly", "Semi-monthly": "semi_monthly", "Twice monthly": "semi_monthly",
      "Monthly": "monthly", "Weekly": "weekly"}# ---------------- v3.2 coherence scans (F458)
from datetime import date as _date, timedelta

MON = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])}
MON.update({k[:3]: v for k, v in list(MON.items())})
MN = "|".join(sorted(MON, key=len, reverse=True))
DRE = re.compile(rf"\b(\d{{4}})-(\d{{2}})-(\d{{2}})\b|\b(\d{{2}})/(\d{{2}})/(\d{{4}})\b|\b({MN}) (\d{{1,2}}), (\d{{4}})\b|\b(\d{{1,2}}) ({MN}) (\d{{4}})\b|\b(\d{{2}})-({MN})-(\d{{4}})\b|\b(\d{{2}})\.(\d{{2}})\.(\d{{4}})\b")
HEAD = re.compile(r"^=== Document (\d+) of \d+: (.*) ===$", re.M)


def dates_in(text, locale):
    out = []
    for m in DRE.finditer(text):
        g = m.groups()
        try:
            if g[0]:
                d = _date(int(g[0]), int(g[1]), int(g[2]))
            elif g[3]:
                a, b, y = int(g[3]), int(g[4]), int(g[5])
                d = _date(y, a, b) if locale == "US" else _date(y, b, a)
            elif g[6]:
                d = _date(int(g[8]), MON[g[6]], int(g[7]))
            elif g[9]:
                d = _date(int(g[11]), MON[g[10]], int(g[9]))
            elif g[12]:
                d = _date(int(g[14]), MON[g[13]], int(g[12]))
            else:
                d = _date(int(g[17]), int(g[16]), int(g[15]))
        except ValueError:
            continue
        out.append(d)
    return out


def heads(text, locale):
    out = {}
    for m in HEAD.finditer(text):
        ds = dates_in(m.group(2), locale)
        out[int(m.group(1))] = (m.group(2).split(", ")[0], ds[0] if ds else None)
    return out


FUTURE_OK = re.compile(r"Expir|EXPIR|xpir|effective|Effective|eff |Policy periods|[Nn]ote date|NOTE_DATE|[Ee]xpected|Valid 30 days", re.M)
cnt = Counter()
DEBUG = "--debug" in sys.argv
for s in src:
    t, d, loc = s["target"], docs(s["input"]), s["meta"]["locale"]
    hd = heads(s["input"], loc)
    sub = s["subtask"]
    # documents never mention events after their own date (allowing stated future terms such as expiry, effective or note dates)
    for k, body in d.items():
        hdate = hd[k][1]
        cnt["headers_parsed"] += hdate is not None
        if hdate is None:
            bad["header_date_unparsed"] += 1
            continue
        for line in body.splitlines():
            if FUTURE_OK.search(line):
                continue
            if sub == "submission" and t["effective_date"]["value"] in line:
                continue
            for x in dates_in(line, loc):
                if sub == "submission" and x.isoformat() == t["effective_date"]["value"]:
                    continue
                cnt["doc_date_checks"] += 1
                if x > hdate and not (sub == "complaint" and "post room" in s["input"] and (x - hdate).days <= 0):
                    bad[f"F458_{sub}_date_after_document_date"] += 1
                    if DEBUG: print(s["id"][-4:], k, hd[k][0], line[:60].replace(str(x.year), "Y"))
    if sub == "complaint":
        ds = [hd[k][1] for k in sorted(hd) if hd[k][1]]
        cnt["complaint_order_checks"] += 1
        if any(b_ < a_ for a_, b_ in zip(ds, ds[1:])):
            bad["F458_complaint_contact_dates_out_of_order"] += 1
    if sub == "fnol":
        dol = _date.fromisoformat(t["date_of_loss"]["value"])
        for k, (typ, hdate) in hd.items():
            cnt["fnol_after_loss_checks"] += 1
            if hdate < dol:
                bad[f"F458_fnol_{typ}_before_loss"] += 1
    if sub == "submission":
        eff = _date.fromisoformat(t["effective_date"]["value"])
        vals = []
        for k, body in d.items():
            if not hd[k][0].startswith("loss run"):
                continue
            vm = re.search(r"(?:Valuation date:|Valued as of) (.+?)\.?$", body, re.M)
            val = dates_in(vm.group(1), loc)[0]
            vals.append(val)
            pm = re.search(r"Policy periods: (\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})", body)
            p0, p1 = _date.fromisoformat(pm.group(1)), _date.fromisoformat(pm.group(2))
            for line in body.splitlines():
                if line.count("|") >= 5 or (line[:2].strip() and dates_in(line, loc) and "Valu" not in line and "Policy" not in line):
                    for j_, x in enumerate(dates_in(line, loc)):
                        cnt["loss_vs_valuation_checks"] += 1
                        if x > val:
                            bad["F458_loss_or_report_after_valuation"] += 1
                        if j_ == 0 and not (p0 <= x <= p1):
                            bad["F458_loss_outside_policy_period"] += 1
        for r in t["losses"]:
            cnt["gold_loss_checks"] += 1
            if r["date_of_loss"] > r["valuation_date"]:
                bad["F458_gold_loss_after_valuation"] += 1
        email_date = hd[1][1]
        for v in vals:
            cnt["submission_after_valuation_checks"] += 1
            if not (v <= email_date < eff):
                bad["F458_submission_not_after_valuation"] += 1
    if sub == "kyc_loan":
        # ID fields conditioned on the document type
        for a in t["applicants"]:
            k = a["id_document_type"]["source_document"]
            if k and a["id_document_type"]["value"] != "drivers_license":
                cnt["id_field_checks"] += 1
                if re.search(r"restrictions|endorsements|donor", d[k], re.I):
                    bad["F458_licence_fields_on_non_licence_id"] += 1
        # payroll continuity per employee ID
        stubs = {}
        for k, body in d.items():
            if hd[k][0] != "pay stub":
                continue
            emp = re.search(r"Employee ID: (E\d+)\s+(Filing status|Tax code|Tax basis): (.+)", body)
            acct = re.search(r"account ending (\d{4})", body).group(1)
            pdte = dates_in(re.search(r"Pay date: (.+)", body).group(1), loc)[0]
            reg = re.search(r"Regular\s*\|?\s*([\d,\.]+)\s*\|?\s*([\d,\.]+)", body)
            per, ytd = (float(reg.group(1).replace(",", "").rstrip(".")), float(reg.group(2).replace(",", "").rstrip("."))) if reg else (None, None)
            employer = body.splitlines()[0]
            freq = re.search(r"Pay frequency: (.+)", body).group(1)
            stubs.setdefault(emp.group(1), []).append((pdte, per, ytd, employer, emp.group(2), emp.group(3), acct, freq, body))
            lbl = {"US": "Filing status", "UK": "Tax code", "EU": "Tax basis"}[loc]
            cnt["tax_field_checks"] += 1
            if emp.group(2) != lbl or (loc == "US" and emp.group(3) in ("1257L", "BR")) or (loc != "US" and "filing" in emp.group(3).lower()):
                bad["F458_tax_field_locale"] += 1
        for eid, ss in stubs.items():
            if len({x[0] for x in ss}) < 2:
                continue
            ss = sorted({x[0]: x for x in ss}.values())
            for a_, b_ in zip(ss, ss[1:]):
                cnt["payroll_pair_checks"] += 1
                if (a_[3], a_[6]) != (b_[3], b_[6]) or a_[4:6] != b_[4:6]:
                    bad["F458_payroll_identity_changes"] += 1
                if FW.get(a_[7]) != FW.get(b_[7]):
                    bad["F458_pay_frequency_changes"] += 1
                stale_pair = (b_[0] - a_[0]).days > 40
                if not stale_pair:
                    step = {"weekly": (7, 7), "biweekly": (14, 14), "semi_monthly": (13, 17), "monthly": (28, 31)}[FW[b_[7]]]
                    if not step[0] <= (b_[0] - a_[0]).days <= step[1]:
                        bad["F458_pay_dates_not_on_frequency"] += 1
                if a_[2] is not None and a_[0].year == b_[0].year:
                    if b_[2] < a_[2] or (not stale_pair and abs(b_[2] - a_[2] - b_[1]) > 0.011):
                        bad["F458_ytd_not_continuous"] += 1
# ---------------- v3.3 coherence scans (F458 reissue): payslip arithmetic, one pay schedule, FNOL timeline, shared facts
TIME = re.compile(r"\b(\d{1,2})[:.](\d{2})\s*(am|pm)?\b", re.I)


def tmin(txt):
    m = TIME.search(txt)
    if not m:
        return None
    h, mi, ap = int(m.group(1)), int(m.group(2)), (m.group(3) or "").lower()
    if ap:
        h = h % 12 + (12 if ap == "pm" else 0)
    return h * 60 + mi


def amt(txt, loc):
    txt = txt.strip()
    eu = txt.startswith("EUR ") and loc == "EU"
    s_ = re.sub(r"[^\d,.\-]", "", txt)
    if eu:
        s_ = s_.replace(".", "").replace(",", ".")
    else:
        s_ = s_.replace(",", "")
    return round(float(s_.rstrip(".")), 2)


def cells(line):
    return [c.strip() for c in line.split("|")]


def period_count(d, freq):
    if freq in ("weekly", "biweekly"):
        return (d.timetuple().tm_yday - 1) // (7 if freq == "weekly" else 14) + 1
    if freq == "monthly":
        return d.month
    return (d.month - 1) * 2 + (1 if d.day == 15 else 2)


STEP = {"weekly": (7, 7), "biweekly": (14, 14), "semi_monthly": (13, 17), "monthly": (28, 31)}
for s in src:
    t, d, loc, sub = s["target"], docs(s["input"]), s["meta"]["locale"], s["subtask"]
    hd = heads(s["input"], loc)
    if sub == "kyc_loan":
        stubs = []
        for k, body in d.items():
            if hd[k][0] != "pay stub":
                continue
            lines = body.splitlines()
            get = lambda lbl: next(cells(x) for x in lines if x.startswith(lbl))
            reg = get("Regular")
            per, ytd = amt(reg[1], loc), amt(reg[2], loc)
            gross_line = amt(re.search(r"Gross pay this period: (.+)", body).group(1), loc)
            ded = [get(l_) for l_ in ("Income tax", "Social security", "Retirement")]
            ded_cur = [amt(x[1], loc) for x in ded]
            ded_ytd = [amt(x[2], loc) for x in ded]
            oth = sum(amt(get(l_)[2], loc) for l_ in ("Overtime", "Holiday pay", "Bonus"))
            net = amt(re.search(r"Net pay: (.+)", body).group(1), loc)
            pdte = dates_in(re.search(r"Pay date: (.+)", body).group(1), loc)[0]
            freq = FW[re.search(r"Pay frequency: (.+)", body).group(1).strip()]
            eid = re.search(r"Employee ID: (E\d+)", body).group(1)
            cnt["v33_payslip_net_checks"] += 1
            if abs(per - sum(ded_cur) - net) > 0.005 or abs(gross_line - per) > 0.005:
                bad["F458_v33_payslip_net_not_gross_less_deductions"] += 1
            stubs.append(dict(k=k, per=per, ytd=ytd, ded_cur=ded_cur, ded_ytd=ded_ytd, oth=oth, net=net, date=pdte, freq=freq,
                              eid=eid, employer=next(x for x in lines if x.strip()).strip()))
        by_eid = {}
        for x in stubs:
            by_eid.setdefault(x["eid"], {})[x["date"]] = x
        for eid, m_ in by_eid.items():
            ss = sorted(m_.values(), key=lambda x: x["date"])
            for j, x in enumerate(ss):
                n = period_count(x["date"], x["freq"])
                cnt["v33_ytd_checks"] += 1
                segs = [(x["per"], n)]
                if abs(x["ytd"] - x["per"] * n) > 0.011:
                    # a pay rise: an earlier stub in the same year at the old rate
                    prev = ss[j - 1] if j else None
                    if prev and prev["date"].year == x["date"].year and prev["per"] != x["per"]:
                        n0 = period_count(prev["date"], prev["freq"])
                        segs = [(prev["per"], n0), (x["per"], n - n0)]
                    if abs(x["ytd"] - sum(r * c for r, c in segs)) > 0.011:
                        bad["F458_v33_ytd_not_rate_times_periods"] += 1
                for c_, y_ in zip(x["ded_cur"], x["ded_ytd"]):
                    r_ = round(c_ / x["per"], 2)
                    want = sum(round(rate * r_, 2) * cnum for rate, cnum in segs) + round(x["oth"] * r_, 2)
                    cnt["v33_ytd_deduction_checks"] += 1
                    if abs(y_ - want) > 0.011:
                        bad["F458_v33_ytd_deductions_inconsistent"] += 1
        # bank payroll credits: same net, same schedule as the stubs of the payee
        for k, body in d.items():
            if hd[k][0] != "bank statement extract" or body.startswith("Business"):
                continue
            pm = re.search(r"Period: (.+) to (.+)", body)
            p0, p1 = dates_in(pm.group(1), loc)[0], dates_in(pm.group(2), loc)[0]
            credits = []
            for line in body.splitlines():
                c = cells(line)
                if len(c) >= 4 and c[1].startswith("PAYROLL ") and c[1] != "PAYROLL RUN":
                    credits.append((dates_in(c[0], loc)[0], amt(c[3], loc), c[1][8:]))
            if not credits:
                continue
            emp = [x for x in stubs if x["employer"].upper()[:18].strip() == credits[0][2].strip()]
            cnt["v33_bank_payroll_statements"] += 1
            if not emp:
                bad["F458_v33_payroll_credit_without_matching_stub"] += 1
                continue
            latest = max(emp, key=lambda x: x["date"])
            freq = latest["freq"]
            for cd, ca, _ in credits:
                cnt["v33_payroll_credit_checks"] += 1
                if abs(ca - latest["net"]) > 0.005:
                    bad["F458_v33_payroll_credit_not_net_pay"] += 1
                on = ((cd - latest["date"]).days % STEP[freq][0] == 0 if freq in ("weekly", "biweekly")
                      else cd.day == latest["date"].day if freq == "monthly"
                      else cd.day == 15 or (cd + timedelta(days=1)).day == 1)
                if not on:
                    bad["F458_v33_payroll_credit_off_schedule"] += 1
            cds = sorted(c[0] for c in credits)
            for a_, b_ in zip(cds, cds[1:]):
                cnt["v33_payroll_interval_checks"] += 1
                if not STEP[freq][0] <= (b_ - a_).days <= STEP[freq][1]:
                    bad["F458_v33_payroll_interval_not_frequency"] += 1
            for x in emp:
                if p0 <= x["date"] <= p1:
                    cnt["v33_stub_date_in_statement_checks"] += 1
                    if x["date"] not in cds:
                        bad["F458_v33_stub_pay_date_without_credit"] += 1
            # the schedule must cover the statement: no missing credit inside the period
            if freq in ("weekly", "biweekly"):
                want = [x_ for x_ in (latest["date"] + timedelta(days=STEP[freq][0] * i_) for i_ in range(-30, 30)) if p0 <= x_ <= p1]
                cnt["v33_schedule_completeness_checks"] += 1
                if sorted(want) != cds:
                    bad["F458_v33_payroll_credits_not_full_schedule"] += 1
    if sub == "fnol":
        dol = _date.fromisoformat(t["date_of_loss"]["value"])
        body1 = d[1]
        stated = []
        m1 = re.search(r"^Time of loss: (.+)$", body1, re.M)
        if m1 and tmin(m1.group(1)) is not None:
            stated.append(tmin(m1.group(1)))
        for k, body in d.items():
            mc = re.search(r"it was actually (\S+(?: [ap]m)?)", body)
            if mc and tmin(mc.group(1)) is not None:
                stated.append(tmin(mc.group(1)))
        gt = t["time_of_loss"]["value"]
        true_min = int(gt[:2]) * 60 + int(gt[3:]) if gt != "UNKNOWN" else (stated[-1] if stated else None)
        mr = re.search(r"^Call received: (.+?) (\d{2}:\d{2})$", body1, re.M)
        if mr and stated:
            rd = dates_in(mr.group(1), loc)[0]
            cnt["v33_fnol_receipt_after_loss_checks"] += 1
            if (rd, tmin(mr.group(2))) <= (dol, max(stated)):
                bad["F458_v33_fnol_received_before_loss"] += 1
        # document dates in packet order never go backwards and never precede the loss
        ds = [hd[k][1] for k in sorted(hd)]
        cnt["v33_fnol_doc_order_checks"] += 1
        if any(b_ < a_ for a_, b_ in zip(ds, ds[1:])) or min(ds) < dol:
            bad["F458_v33_fnol_document_dates_out_of_order"] += 1
        for k, body in d.items():
            if hd[k][0] == "photo index" and true_min is not None:
                for line in body.splitlines():
                    mp = re.search(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})", line)
                    if mp:
                        cnt["v33_fnol_photo_time_checks"] += 1
                        pd_ = _date.fromisoformat(mp.group(1))
                        if (pd_, tmin(mp.group(2))) <= (dol, true_min) or pd_ > hd[k][1]:
                            bad["F458_v33_fnol_photo_before_loss_or_after_upload"] += 1
            mrep = re.search(r"Thank you for reporting your loss on (.+?)\. ", body)
            if mrep:
                cnt["v33_fnol_ack_report_date_checks"] += 1
                if dates_in(mrep.group(1), loc)[0] != hd[1][1]:
                    bad["F458_v33_fnol_ack_report_date_mismatch"] += 1
        # shared facts sampled once per case
        exc = set(re.findall(r"(?:Compulsory excess:|Excess \(deductible\)) (\S+(?: [\d,.]+)?)", s["input"]))
        cnt["v33_fnol_excess_checks"] += 1
        if len({amt(x, loc) for x in exc}) > 1:
            bad["F458_v33_fnol_excess_differs_across_documents"] += 1
        name = t["insured_name"]["value"]
        first, last = name.split(" ", 1)
        mails = set(re.findall(re.escape(first.lower()) + r"\." + re.escape(last.lower()) + r"@[\w.]+", s["input"]))
        cnt["v33_fnol_insured_email_checks"] += 1
        if len(mails) > 1:
            bad["F458_v33_fnol_insured_email_differs"] += 1
        mb = re.search(r"Our office line is (.+?)\.\n", s["input"])
        mi_ = re.search(r"If you need us sooner call (.+?)\.", s["input"])
        if mb and mi_:
            cnt["v33_fnol_broker_vs_insurer_line_checks"] += 1
            if mb.group(1)[-4:] == mi_.group(1)[-4:]:
                bad["F458_v33_fnol_broker_line_is_insurer_line"] += 1
        for pat in (r"^Adjuster: \S+ (\S+)$", r"^Name: \S+ (\S+)$", r"Third party: \S+ ([^,]+),", r"^Officer: (?:Ofc\.|PC) (\S+) \d+$",
                    r"Yours sincerely,\n\S+ (\S+)\n"):
            for o in re.findall(pat, s["input"], re.M):
                cnt["v33_fnol_other_person_surname_checks"] += 1
                if o == last:
                    bad["F458_v33_fnol_other_person_shares_insured_surname"] += 1
if DEBUG:
    print(json.dumps(dict(cnt)))
print(json.dumps({"items": len(src), "checks": dict(cnt), "scan_failures": dict(bad)}, indent=1))
if "--src" in sys.argv:
    sys.exit(0)
# composition for checks.json
measure = ROOT / ".venv-measure" / "Scripts" / "python.exe"
code = "import sys,json,tiktoken;e=tiktoken.get_encoding('o200k_harmony');print(json.dumps([len(e.encode(t)) for t in json.load(sys.stdin)]))"
toks = json.loads(subprocess.run([str(measure), "-c", code], input=json.dumps([s["input"] for s in src]), capture_output=True,
                                 text=True, encoding="utf-8", check=True).stdout)


def leaves(x):
    if isinstance(x, dict):
        return sum((leaves(v) for v in x.values()), [])
    if isinstance(x, list):
        return sum((leaves(v) for v in x), [])
    return [x]


per = {}
for s, tk in zip(src, toks):
    p = per.setdefault(s["subtask"], {"tok": [], "docs": [], "unk": [0, 0], "novel": 0, "sup": 0, "diff": Counter(), "loc": Counter(),
                                      "ren": Counter(), "noise": Counter(), "lists": {}})
    p["tok"].append(tk)
    p["docs"].append(s["meta"]["documents"])
    lv = [v for v in leaves(s["target"]) if isinstance(v, str)]
    p["unk"][0] += sum(v == "UNKNOWN" for v in lv)
    p["unk"][1] += len(lv)
    p["novel"] += s["meta"]["novel_layout"]
    p["sup"] += s["meta"]["superseded"]
    p["diff"][s["difficulty"]] += 1
    p["loc"][s["meta"]["locale"]] += 1
    p["ren"][s["renderer"]] += 1
    p["noise"].update(s["meta"]["noise"])
    for k, v in s["target"].items():
        if isinstance(v, list):
            p["lists"].setdefault(k, []).append(len(v))
out = {"items": len(src), "version": "3.3", "validation": {"checked_by": "scripts/check_sealed_v3.py"},
       "token_method": "tiktoken 0.12.0 o200k_harmony (exact), user text only",
       "overall_novel_layout_share": round(sum(s["meta"]["novel_layout"] for s in src) / len(src), 2), "per_subtask": {}}
for sub, p in per.items():
    v = sorted(p["tok"])
    n = len(v)
    out["per_subtask"][sub] = {
        "n": n, "tokens_median": statistics.median(v), "tokens_p90": v[int(0.9 * (n - 1))], "tokens_max": v[-1],
        "documents_mean": round(statistics.mean(p["docs"]), 2), "documents_min": min(p["docs"]), "documents_max": max(p["docs"]),
        "unknown_share_of_leaves": round(p["unk"][0] / p["unk"][1], 3), "novel_layout_share": round(p["novel"] / n, 2),
        "superseded_share": round(p["sup"] / n, 2), "difficulty": dict(p["diff"]), "locale": dict(p["loc"]), "renderer": dict(p["ren"]),
        "noise": dict(p["noise"]),
        "list_lengths_min_mean_max": {k: [min(x), round(statistics.mean(x), 2), max(x)] for k, x in p["lists"].items()}}
chk = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_sealed_v3.py"), "b-extract"], capture_output=True, text=True, cwd=ROOT)
r = json.loads(chk.stdout.strip().splitlines()[-1])
out["validation"].update({k: v for k, v in r["failures"].items()})
out["all_items_at_most_12000_tokens"] = r["failures"]["over_12000_tokens"] == 0
(HERE / "checks.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: {kk: out["per_subtask"][k][kk] for kk in ("tokens_median", "tokens_p90", "unknown_share_of_leaves", "difficulty", "documents_mean")} for k in out["per_subtask"]}))
