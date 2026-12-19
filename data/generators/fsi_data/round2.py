"""Round-2 train and validation splits (generator 0.5.0, task T77).

Usage (from data/generators):
    python -m fsi_data.round2 build                  # all packs, default seed
    python -m fsi_data.round2 build --out <dir>      # build somewhere else
    python -m fsi_data.round2 candidates --out f.jsonl  # items that still need a paraphrase
    python -m fsi_data.round2 validate --determinism

Round 1 taught the generator's templates: tuned models rose sharply on the
synthetic test sets and not on the realistic sets. Round 2 keeps the pack
generators and their code-made gold labels, and adds variety on top:

- a style layer that changes layout without touching gold values: case-system
  wrappers, forwarded and quoted mail, signatures and footers, other key and
  bullet separators, re-wrapped lines, stamps, and light OCR noise that never
  touches a gold value;
- more UNKNOWN and distractor items (difficulty mix 30/25/15/15/15);
- a paraphrase of a share of prose items by gpt-oss-120b (O1 rule 6), read from
  a committed cache and kept only when it passes ``verify_paraphrase`` and the
  pack's ``check_item``;
- 2,400 train and 200 validation items per pack.

The round-1 files (train, val, frozen test, realistic and the Lab 2 sweep sets)
are never written. Round-2 items never repeat a round-1 input, and never match
a frozen test item even once digits and punctuation are removed. The sealed-v2
folders are not read. The same seed and the same committed paraphrase cache
always give the same files and SHA-256 hashes.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib
import inspect
import json
import random
import re
import sys
import tempfile
from pathlib import Path

from . import DEFAULT_SEED, UNKNOWN, common
from .build import (PACK_MODULES, allocate, chat_record, coverage_need, system_prompts)

R2_VERSION = "0.6.0"
TRAIN_SIZE = 2400
VAL_SIZE = 200
MIX = {"clean": 0.30, "noisy": 0.25, "ambiguous": 0.15, "missing": 0.15, "adversarial": 0.15}
PROSE = ("email", "letter", "call_note", "chat")
PARAPHRASE_SHARE = 0.20
# Share of items sent for a paraphrase, so about PARAPHRASE_SHARE are accepted. The extraction packs
# reject more outputs (every gold value must stay verbatim), so they send more; a-extract sends all prose.
PICK_SHARE = {"a-code": 0.21, "a-extract": 0.45, "b-code": 0.24, "b-extract": 0.35}
MAX_ATTEMPTS = 80
MAX_COVERAGE_DRAWS = 50_000
OUT_NAME = "round2"
CACHE_NAME = "paraphrase-cache.jsonl"
PARAPHRASE_MODEL = "gpt-oss-120b"
# Builds of the same round-2 items. "a" is the build round-2 training started on (folder round2) and never
# changes. "c" is the lead's option C (Q35): about half of the prose items paraphrased, train and validation
# only. It picks a share of the prose items (a superset of the "a" picks, as both use the same seeded rolls)
# and sends a second attempt when the first output fails a check. It reads the "a" cache and adds its own.
VARIANTS = {
    "a": {"out": OUT_NAME, "prose_pick": None, "attempts": 1, "id": "r2"},
    "c": {"out": "round2-c", "prose_pick": {"a-code": 0.53, "a-extract": 1.0, "b-code": 0.58, "b-extract": 0.7},
          "attempts": 2, "id": "r2c"},
}


def loose_key(text: str) -> str:
    return re.sub(r"[\d\W_]+", " ", common.normalise_text(text)).strip()


def input_key(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def round1_inputs(pack_dir: Path) -> tuple[dict[str, str], set[str]]:
    """Normalised inputs of every round-1 file, and loose keys of the frozen test.

    Lists the files by name so the sealed-v2 folder is never opened.
    """
    files = [pack_dir / f"{s}.jsonl" for s in ("train", "val", "test", "realistic")]
    files += sorted((pack_dir / "label_subsets").glob("*/*.jsonl"))
    seen: dict[str, str] = {}
    test_loose: set[str] = set()
    for path in files:
        if path.name.endswith(".meta.jsonl"):
            continue
        for row in common.read_jsonl(path):
            text = row["messages"][1]["content"]
            seen[common.normalise_text(text)] = f"round1:{path.relative_to(pack_dir).as_posix()}"
            if path.name == "test.jsonl":
                test_loose.add(loose_key(text))
    return seen, test_loose


# ------------------------------------------------------------- gold helpers

def gold_strings(target) -> list[str]:
    """Every string value in a target, longest first (UNKNOWN excluded)."""
    out: list[str] = []
    if isinstance(target, dict):
        for k in sorted(target):
            out += gold_strings(target[k])
    elif isinstance(target, list):
        for v in target:
            out += gold_strings(v)
    elif isinstance(target, str) and target and target != UNKNOWN:
        out.append(target)
    return sorted(set(out), key=lambda s: (-len(s), s))


def verbatim_gold(text: str, target: dict) -> list[str]:
    return [g for g in gold_strings(target) if len(g) > 1 and g in text]


def run_check(mod, subtask: str, text: str, target: dict, meta: dict, renderer: str) -> list[str]:
    fn = getattr(mod, "check_item", None)
    if fn is None:
        return []
    full_meta = {**meta, "renderer": renderer}
    try:
        if "renderer" in inspect.signature(fn).parameters:
            return fn(subtask, text, target, full_meta, renderer=renderer)
        return fn(subtask, text, target, full_meta)
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        # Noise can make a number unparseable for the checker; treat it as a failed check.
        return [f"check_item raised {type(exc).__name__}"]


# -------------------------------------------------------------- style layer

_CASE_QUEUES = ["Disputes", "Card servicing", "Complaints intake", "Claims FNOL", "Ops exceptions",
                "Back office", "Customer care", "Settlements", "Onboarding"]
_EXPORT_HEADS = [
    "=== Case system export (read only) ===",
    "[CRM] Case record - printed copy",
    "-- exported from ticketing tool --",
    "Ticket #{n} | Queue: {q} | Priority: P{p}",
    "Work item {n} ({q})",
    "Case {n} - {q} - status: open",
]
_EXPORT_TAILS = ["-- end of record --", "Printed by: ops user {p}{n2}", "[end of export]",
                 "Record locked for editing by another user.", "Page 1 of 1"]
# Gmail and Apple Mail forward blocks keep the original From, Date, Subject and To lines as the item has them.
_EMAIL_HEADS = ["---------- Forwarded message ---------", "Begin forwarded message:"]
_EMAIL_INTROS = ["Forwarding to the right team, see below.", "FYI - can someone pick this up?",
                 "Please action, customer chasing.", "Passing this on from the shared inbox.",
                 "See below. Not sure which queue this belongs to.", "Hi team, raising this one for review."]
# Footers fit the sender: a consumer writes from a phone, a firm (broker, merchant, counterparty)
# adds its own disclaimer. The receiving firm's external-sender banner sits above the body.
_CONSUMER_SUBTASKS = {"dispute", "complaint", "complaint_us", "complaint_uk", "fnol", "peril", "kyc_loan"}
_EMAIL_TAILS = {
    "consumer": ["Sent from my iPhone", "Sent from my phone", "Sent from my Galaxy", "Get Outlook for Android",
                 "Sent from Yahoo Mail on Android"],
    "firm": ["This email and any attachments are confidential. If you received it in error, please tell the sender "
             "and delete it.", "Please consider the environment before printing this email.", "Sent from my iPhone"],
}
_EXTERNAL_BANNERS = ["[EXTERNAL] This message came from outside the organisation. Be careful with links and attachments.",
                     "CAUTION: External email. Do not click links or open attachments unless you know the sender."]
_LETTER_STAMPS = ["RECEIVED - MAILROOM", "SCANNED", "[stamp: RECEIVED]", "COPY", "[handwritten: urgent?]",
                  "Mail ref: inbound post"]
_NOTE_TAILS = ["Wrap-up code: pending review", "Call transferred to back office.", "Agent note: customer verified (2 of 3).",
               "Disposition: follow-up needed", "Callback offered."]
_CHAT_HEADS = ["Live chat transcript (bot handover)", "Chat session - web", "Secure messaging thread"]
# An earlier, unrelated thread the writer replied on (people reply to an old email to reach a team).
# It is quoted under a real mail-client header, dated the year before, comes from a team that fits
# the sender, and carries no number or label cue, so it never changes a gold value.
_THREAD_FAMILY = {"dispute": "card", "kyc_loan": "bank", "complaint": "bank", "complaint_us": "bank",
                  "complaint_uk": "bank", "descriptor": "merchant", "mcc": "merchant", "settlement": "ops",
                  "settlement_break": "ops", "fnol": "policy", "peril": "policy", "lob": "broker",
                  "submission": "broker"}
_THREADS = {
    "card": [("Card Services", "cardservices@example.com", "Change of address",
              "We have updated the mailing address on your account as you asked."),
             ("Online Banking", "onlinebanking@example.com", "Your password was changed",
              "Your online banking password was changed. If this was you, there is nothing more to do."),
             ("Card Services", "cardservices@example.com", "Paperless statements",
              "You are now set up for paperless statements. We will email you when each one is ready.")],
    "bank": [("Customer Care", "customercare@example.com", "Contact preferences",
              "Thanks for updating your contact preferences. We will now contact you by email first."),
             ("Online Banking", "onlinebanking@example.com", "Your password was changed",
              "Your online banking password was changed. If this was you, there is nothing more to do."),
             ("Customer Care", "customercare@example.com", "Change of address",
              "We have updated your address on all your accounts.")],
    "merchant": [("Merchant Services", "merchantservices@example.com", "Contact details",
                  "Thanks, we have updated the contact name on your merchant account."),
                 ("Merchant Services", "merchantservices@example.com", "Statement preferences",
                  "Your merchant statements will now be sent by email instead of post.")],
    "ops": [("Settlements Team", "settlements.team@example.com", "Distribution list",
             "Thanks, I have added you to the daily distribution list."),
            ("Operations Support", "ops.support@example.com", "Mailbox change",
             "Please note the team mailbox is moving. Both addresses will work for now.")],
    "policy": [("Policy Services", "policyservices@example.com", "Your policy documents",
                "Your policy documents are now in your online account."),
               ("Policy Services", "policyservices@example.com", "Paperless documents",
                "Thanks for choosing paperless. We will email you when new documents are ready."),
               ("Customer Care", "customercare@example.com", "Contact details",
                "We have updated the email address on your policy as you asked.")],
    "broker": [("Underwriting Support", "uw.support@example.com", "Agency contact update",
                "Thanks, we have updated our records with your new agency contact."),
               ("Broker Services", "brokerservices@example.com", "Portal access",
                "Your access to the broker portal has been set up. Let us know if you have any trouble logging in.")],
}


def _ref(rng) -> str:
    return f"{rng.choice(['Q', 'REF', 'INC', 'CS'])}{rng.randint(100000, 999999)}"


_QUEUES_BY_SUBTASK = {
    "dispute": ["Disputes", "Chargebacks", "Card disputes"], "descriptor": ["Card servicing", "Merchant data"],
    "settlement": ["Settlements", "Ops exceptions", "Back office"], "mcc": ["Merchant data", "Card servicing"],
    "settlement_break": ["Settlements", "Ops exceptions", "Back office"], "complaint": ["Complaints intake"],
    "complaint_us": ["Complaints intake", "Customer care"], "complaint_uk": ["Complaints intake", "Customer care"],
    "fnol": ["Claims FNOL", "Claims intake"], "peril": ["Claims intake", "Claims FNOL"],
    "lob": ["Underwriting intake", "Broker submissions"], "submission": ["Underwriting intake", "Broker submissions"],
    "kyc_loan": ["Onboarding", "Lending ops"],
}


def _fill(rng, s: str, subtask: str = "") -> str:
    # randrange(len(_CASE_QUEUES)) draws exactly as rng.choice(_CASE_QUEUES) did, so streams stay stable.
    queues = _QUEUES_BY_SUBTASK.get(subtask, _CASE_QUEUES)
    return s.format(n=rng.randint(100000, 999999), q=queues[rng.randrange(len(_CASE_QUEUES)) % len(queues)],
                    p=rng.randint(1, 4), n2=rng.randint(10, 99), ref=_ref(rng))


def _kv_variant(rng, text: str) -> str:
    """Change the key and value separator of `Key: value` lines, and sometimes the key case."""
    sep = rng.choice([" - ", ":\t", " = ", ":  ", " : ", " .... "])
    upper = rng.random() < 0.3
    out = []
    for line in text.split("\n"):
        m = re.match(r"^([A-Za-z][A-Za-z0-9 /()#'&.-]{1,38}): (\S.*)$", line)
        if m and not line.lower().startswith(("from:", "to:", "cc:", "date:", "subject:", "http")):
            key = m.group(1).upper() if upper else m.group(1)
            out.append(f"{key}{sep}{m.group(2)}")
        else:
            out.append(line)
    return "\n".join(out)


def _bullet_variant(rng, text: str) -> str:
    style = rng.choice(["* ", "• ", "o ", "num", "", "* "])  # never "> ", which reads as an email quote
    out, n = [], 0
    for line in text.split("\n"):
        if line.startswith("- "):
            n += 1
            out.append((f"{n}) " if style == "num" else style) + line[2:])
        else:
            out.append(line)
    return "\n".join(out)


_HEADER_RE = re.compile(r"(?i)^(from|to|cc|sent|date|subject):")


def _rewrap(rng, text: str, protect: list[str]) -> str:
    """Re-wrap long paragraph lines at a random width, never inside a gold value."""
    width = rng.randint(60, 80)  # mail clients and word processors wrap at about 60 to 80 characters
    out = []
    for line in text.split("\n"):
        if len(line) <= width or any(p in line for p in protect if " " in p) or _HEADER_RE.match(line):
            out.append(line)
            continue
        words, cur = line.split(" "), ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > width:
                out.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}" if cur else w
        out.append(cur)
    return "\n".join(out)


_SCANNED = ("letter", "form", "ocr")
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"]
_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _quoted_thread(rng, subtask: str, text: str) -> str:
    """An earlier unrelated message under a real mail-client reply header."""
    name, addr, subject, body = rng.choice(_THREADS[_THREAD_FAMILY.get(subtask, "bank")])
    date_line = next((ln for ln in text.split("\n") if ln.lower().startswith("date:")), "")
    year = re.search(r"\b(20\d\d)\b", date_line)
    if not year:
        return f"{name} <{addr}> wrote:\n> {body}"
    d = dt.date(int(year.group(1)) - 1, rng.randint(1, 12), rng.randint(1, 28))
    h, m = rng.randint(8, 17), rng.choice(range(0, 60, 5))
    style = rng.randrange(3)
    if style == 0:  # Gmail
        return f"On {_DAYS[d.weekday()][:3]}, {d.day} {_MONTHS[d.month - 1][:3]} {d.year} at {h:02d}:{m:02d}, " \
               f"{name} <{addr}> wrote:\n> {body}"
    if style == 1:  # Apple Mail
        return f"On {_MONTHS[d.month - 1][:3]} {d.day}, {d.year}, at {(h - 1) % 12 + 1}:{m:02d} " \
               f"{'AM' if h < 12 else 'PM'}, {name} <{addr}> wrote:\n\n> {body}"
    return (f"-----Original Message-----\nFrom: {name} <{addr}>\nSent: {_DAYS[d.weekday()]}, "  # Outlook
            f"{_MONTHS[d.month - 1]} {d.day}, {d.year} {(h - 1) % 12 + 1}:{m:02d} {'AM' if h < 12 else 'PM'}\n"
            f"Subject: {subject}\n\n{body}")


_cue_cache: dict[str, list[str]] = {}


def label_cues(mod, subtask: str) -> list[str]:
    """Lower-case label names, cue phrases and name stems of a code pack's taxonomy."""
    stem = mod.TAXONOMY[subtask]
    if stem not in _cue_cache:
        phrases = set()
        for lab in common.load_taxonomy(stem)["labels"]:
            for p in [lab.get("name", ""), *lab.get("cues", []), *lab.get("name_stems", [])]:
                p = str(p).strip().rstrip(".").lower()
                if len(p) > 3:
                    phrases.add(p)
        _cue_cache[stem] = sorted(phrases, key=lambda s: (-len(s), s))
    return _cue_cache[stem]


def cue_spans(mod, subtask: str, text: str) -> list[str]:
    """The label-cue phrases in a code-pack text, in the text's own casing, so OCR noise leaves them alone."""
    low = text.lower()
    return sorted({text[i:i + len(p)] for p in label_cues(mod, subtask) for i in [low.find(p)] if i >= 0})


def odd_layout(item: dict) -> bool:
    """A short email cut by [page N] markers reads like a scan, not an email; the build draws again."""
    text = item["input"]
    return item.get("renderer") == "email" and len(text) < 1000 and bool(re.search(r"^\[page \d", text, re.M))


def restyle(rng, mod, subtask: str, item: dict, difficulty: str) -> dict:
    """Apply gold-preserving layout variety. Returns a new item with meta.r2_style.

    Every op is drawn at the same rate for every difficulty and gold label, so no layout
    feature hints at the answer (``style_balance`` checks this in every validation).
    """
    text, renderer, target = item["input"], item.get("renderer", ""), item["target"]
    protect = verbatim_gold(text, target)
    ops: list[str] = []
    extract = mod.KIND == "extract"
    sender = "consumer" if subtask in _CONSUMER_SUBTASKS else "firm"

    if renderer == "email" and rng.random() < 0.45:
        roll = rng.random()
        if roll < 0.4:
            text = f"{rng.choice(_EMAIL_INTROS)}\n\n{rng.choice(_EMAIL_HEADS)}\n{text}"
            ops.append("forwarded")
        elif roll < 0.8:
            text = f"{text}\n\n{rng.choice(_EMAIL_TAILS[sender])}"
            ops.append("email_footer")
        elif "\n\n" in text:
            head, body = text.split("\n\n", 1)
            text = f"{head}\n\n{rng.choice(_EXTERNAL_BANNERS)}\n\n{body}"
            ops.append("external_banner")
    elif renderer == "letter" and rng.random() < 0.4:
        text = f"{rng.choice(_LETTER_STAMPS)}\n{text}" if rng.random() < 0.6 else f"{text}\n\nPage 1 of 1"
        ops.append("letter_stamp")
    elif renderer == "call_note" and rng.random() < 0.4:
        text = f"{text}\n{rng.choice(_NOTE_TAILS)}"
        ops.append("note_tail")
    elif renderer == "chat" and rng.random() < 0.4:
        text = f"{rng.choice(_CHAT_HEADS)}\n{text}"
        ops.append("chat_head")
    elif renderer in ("form", "table", "xml", "swift", "auth_log", "raw_line", "ocr") and rng.random() < 0.4:
        head = _fill(rng, rng.choice(_EXPORT_HEADS), subtask)
        tail = _fill(rng, rng.choice(_EXPORT_TAILS), subtask) if rng.random() < 0.5 else ""
        text = f"{head}\n{text}" + (f"\n{tail}" if tail else "")
        ops.append("export_wrapper")

    # Separator variants fit typed forms and agents' notes; mail and letters keep the writer's own layout.
    # The draw stays for letters and emails so their later style ops keep the same stream.
    if renderer in ("form", "call_note", "letter", "email") and rng.random() < 0.35 and renderer in ("form", "call_note"):
        new = _kv_variant(rng, text)
        if new != text:
            text, _ = new, ops.append("kv_separator")
    if "\n- " in text and rng.random() < 0.5:
        text = _bullet_variant(rng, text)
        ops.append("bullets")
    if renderer in ("email", "letter") and rng.random() < 0.3:
        # Recorded when drawn: only long lines change, and line length is the pack's own property.
        text = _rewrap(rng, text, protect)
        ops.append("rewrap")
    # Only on a single message: a quote under a merchant's or a colleague's reply would not fit.
    single = len(re.findall(r"(?m)^From:", text)) <= 1
    if renderer == "email" and rng.random() < 0.2 and single:
        text = f"{text}\n\n{_quoted_thread(rng, subtask, text)}"
        ops.append("quoted_thread")
    # Scan noise only on paper that was scanned; noisy items already carry the pack's own noise.
    # Code packs protect their label cues.
    if rng.random() < 0.2 and renderer in _SCANNED and difficulty != "noisy":
        keep = protect if extract else cue_spans(mod, subtask, text)
        text = common.ocr_noise(rng, text, rate=0.01, protect=keep)
        ops.append("ocr_light")
    if rng.random() < 0.15:
        text = re.sub(r"\n\n", "\n\n\n", text, count=1) if rng.random() < 0.5 else text.replace("\n", " \n", 2)
        ops.append("whitespace")
    meta = {**item.get("meta", {}), "r2_style": ops}
    return {**item, "input": text, "meta": meta}


# ------------------------------------------------------------- paraphrases

_UNICODE = {"\u00a0": " ", "\u202f": " ", "\u2009": " ", "\u2007": " ", "\u2011": "-", "\u2010": "-",
            "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u2018": "'", "\u2019": "'",
            "\u201c": '"', "\u201d": '"', "\u2026": "..."}
_NUM_RE = re.compile(r"\d+(?:[.,:/-]\d+)*")
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def clean_paraphrase(text: str) -> str:
    for a, b in _UNICODE.items():
        text = text.replace(a, b)
    text = text.replace("**", "").replace("__", "")
    text = re.sub(r"^#+\s*", "", text, flags=re.M)
    text = re.sub(r"[ \t]+\n", "\n", text)
    return text.strip()


def must_keep(text: str, target: dict) -> list[str]:
    """Strings a paraphrase must keep verbatim: gold values, numbers, emails, codes."""
    # Short enum values ("no", "yes") match inside other words ("not"), so only longer gold or gold with a digit.
    keep = {g for g in verbatim_gold(text, target) if len(g) > 3 or any(c.isdigit() for c in g)}
    keep |= set(_EMAIL_RE.findall(text))
    keep |= {t for t in re.findall(r"\b[A-Z0-9][A-Za-z0-9*#/_.-]*\d[A-Za-z0-9*#/_.-]*\b", text) if len(t) > 2}
    return sorted(keep, key=lambda s: (-len(s), s))


def verify_paraphrase(original: str, para: str, target: dict) -> list[str]:
    """Why a paraphrase cannot replace the original (empty when it can)."""
    probs: list[str] = []
    if not para.strip():
        return ["empty"]
    ratio = len(para) / max(1, len(original))
    if not 0.55 <= ratio <= 1.9:
        probs.append(f"length ratio {ratio:.2f}")
    missing = [k for k in must_keep(original, target) if k not in para]
    if missing:
        probs.append("dropped or changed: " + ", ".join(missing[:4]))
    new_nums = sorted(set(_NUM_RE.findall(para)) - set(_NUM_RE.findall(original)))
    if new_nums:
        probs.append("new numbers: " + ", ".join(new_nums[:4]))
    lost_nums = sorted(set(_NUM_RE.findall(original)) - set(_NUM_RE.findall(para)))
    if lost_nums:
        probs.append("lost numbers: " + ", ".join(lost_nums[:4]))
    new_mail = sorted(set(_EMAIL_RE.findall(para)) - set(_EMAIL_RE.findall(original)))
    if new_mail:
        probs.append("new email address")
    if UNKNOWN in para and UNKNOWN not in original:
        probs.append("says UNKNOWN")
    if re.search(r"(?i)\b(paraphrase|rewritten|here is|as an ai)\b", para) and not re.search(
            r"(?i)\b(paraphrase|rewritten|here is|as an ai)\b", original):
        probs.append("model commentary")
    return probs


def model_is_paraphraser(name: str) -> bool:
    """True for gpt-oss-120b and its dated or versioned names (gpt-oss-120b-2025-08-05), nothing else."""
    return bool(re.fullmatch(re.escape(PARAPHRASE_MODEL) + r"([-:@./][\w.-]*)?", (name or "").strip().lower()))


# How the inference endpoint was tied to the account whose deployment ARM checked: before the calls
# (paraphrase_round2.check_binding), or once after them for the J628 to J633 rows (see data/README.md).
ENDPOINT_CHECKS = ("checked-before-calls", "checked-after-calls")


def provenance_issues(row: dict) -> list[str]:
    """O1 rule 6: admit a cached output only when the service itself said gpt-oss-120b made it.

    paraphrase_round2.py writes ``deployment_model`` (the model the deployment serves, read from
    Azure Resource Manager before any call) and ``response_model`` (what the response named: the
    deployment itself on the Azure OpenAI v1 endpoint). Rows without both, or with any other
    model or deployment, are never used.
    """
    dep, resp = row.get("deployment_model") or {}, row.get("response_model", "")
    if row.get("endpoint_bound") not in ENDPOINT_CHECKS:
        return ["provenance: inference endpoint not bound to the checked account"]
    if row.get("provenance") != "verified" or not model_is_paraphraser(dep.get("name", ""))             or not (resp == row.get("deployment") or model_is_paraphraser(resp)):
        return ["provenance: model not verified as gpt-oss-120b"]
    return []


def load_cache(*paths: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for path in paths:
        if not path.exists():
            continue
        for row in common.read_jsonl(path):
            if row["key"] not in out or not provenance_issues(row):  # a verified row wins over an older one
                out[row["key"]] = row
    return out


def cache_paths(pack_dir: Path, variant: str = "a") -> list[Path]:
    """The "a" cache, then the variant's own cache (attempt-2 rows and the extra picks)."""
    paths = [pack_dir / OUT_NAME / CACHE_NAME]
    if VARIANTS[variant]["out"] != OUT_NAME:
        paths.append(pack_dir / VARIANTS[variant]["out"] / CACHE_NAME)
    return paths


def attempt_keys(text: str, variant: str = "a") -> list[str]:
    """Cache keys of the paraphrase attempts for one input: the first has the plain input key."""
    key = input_key(text)
    return [key] + [f"{key}:{n}" for n in range(2, VARIANTS[variant]["attempts"] + 1)]


def paraphrase_problems(mod, it: dict, row: dict | None) -> list[str]:
    """Why a cached output cannot replace the item's text, before the duplicate and identity checks."""
    if not row:
        return ["not cached"]
    para = clean_paraphrase(row.get("output", ""))
    probs = provenance_issues(row) or verify_paraphrase(it["input"], para, it["target"])
    if not probs:
        probs = [f"check_item: {p}" for p in run_check(mod, it["subtask"], para, it["target"], it.get("meta", {}),
                                                        it.get("renderer", ""))]
    return probs


# -------------------------------------------------------------------- build

def _draw(mod, rng, subtask, difficulty, seen, test_loose, need=None):
    for _ in range(MAX_COVERAGE_DRAWS if need else MAX_ATTEMPTS):
        base = mod.generate_one(rng, subtask, difficulty)
        # The style layer has its own stream (one draw per item), so a style change never shifts the base items.
        srng = random.Random(rng.getrandbits(64))
        if (need is not None and base["target"]["code"] not in need) or odd_layout(base):
            continue
        item = restyle(srng, mod, subtask, base, difficulty)
        key = common.normalise_text(item["input"])
        if key in seen or common.normalise_text(base["input"]) in seen or loose_key(item["input"]) in test_loose:
            continue
        if run_check(mod, subtask, item["input"], item["target"], item.get("meta", {}), item.get("renderer", "")):
            # The style layer must not break a plausibility rule; fall back to the base item.
            item = {**base, "meta": {**base.get("meta", {}), "r2_style": ["none:check_item"]}}
            key = common.normalise_text(item["input"])
            if key in seen or loose_key(item["input"]) in test_loose or run_check(
                    mod, subtask, item["input"], item["target"], item["meta"], item.get("renderer", "")):
                continue
        if need is not None:
            code = item["target"]["code"]
            need[code] -= 1
            if not need[code]:
                del need[code]
        return item, key
    raise RuntimeError(f"{mod.PACK}/{subtask}: could not draw a unique {difficulty} item")


def build_items(pack: str, seed: int, pack_dir: Path) -> tuple[object, dict, dict[str, list[dict]]]:
    mod = importlib.import_module(PACK_MODULES[pack])
    taxonomies = {}
    if mod.KIND == "code":
        for stem in sorted(set(mod.TAXONOMY.values())):
            taxonomies[stem] = common.load_taxonomy(stem)
    sys_prompts, _ = system_prompts(mod, taxonomies)
    seen, test_loose = round1_inputs(pack_dir)
    splits: dict[str, list[dict]] = {}
    for split, size in (("val", VAL_SIZE), ("train", TRAIN_SIZE)):
        items: list[dict] = []
        for subtask, n in sorted(allocate(size, mod.SUBTASKS).items()):
            rng = common.derive_rng(seed, "r2", pack, subtask, split)
            diffs = [d for d, k in allocate(n, MIX).items() for _ in range(k)]
            rng.shuffle(diffs)
            need = coverage_need(mod, taxonomies, subtask, diffs) if split == "train" else {}
            for difficulty in diffs:
                use_need = need if (need and difficulty != "missing") else None
                item, key = _draw(mod, rng, subtask, difficulty, seen, test_loose, use_need)
                seen[key] = f"r2-{split}"
                items.append({"subtask": subtask, "difficulty": difficulty, **item})
        common.derive_rng(seed, "r2", pack, split, "order").shuffle(items)
        splits[split] = items
    return mod, sys_prompts, splits


def paraphrase_plan(seed: int, pack: str, split: str, items: list[dict], variant: str = "a") -> list[int]:
    """Indices of prose items picked for a paraphrase (a fixed share, by seed)."""
    rng = common.derive_rng(seed, "r2", pack, split, "paraphrase")
    prose_pick = VARIANTS[variant]["prose_pick"]
    cut = prose_pick[pack] if prose_pick else PICK_SHARE.get(pack, PARAPHRASE_SHARE) / prose_share(items)
    picks = []
    for i, it in enumerate(items):
        roll = rng.random()
        if it.get("renderer") in PROSE and roll < cut:
            picks.append(i)
    return picks


def prose_share(items: list[dict]) -> float:
    n = sum(1 for it in items if it.get("renderer") in PROSE)
    return max(n / max(1, len(items)), PARAPHRASE_SHARE)


def apply_paraphrases(mod, seed: int, pack: str, split: str, items: list[dict], cache: dict,
                      seen: set[str], test_loose: set[str], variant: str = "a") -> dict:
    from .validate import identity_issues
    stats = {"picked": 0, "cached": 0, "accepted": 0, "rejected": {}}
    if VARIANTS[variant]["attempts"] > 1:
        stats["accepted_on_a_later_attempt"] = 0
    originals: dict[int, dict] = {}
    for i in paraphrase_plan(seed, pack, split, items, variant):
        stats["picked"] += 1
        it = originals[i] = items[i]
        keys = attempt_keys(it["input"], variant)
        if keys[0] not in cache:
            continue
        stats["cached"] += 1
        for n, ckey in enumerate(keys, 1):  # the first attempt that passes every check is used
            if ckey not in cache:
                break
            row = cache[ckey]
            para = clean_paraphrase(row.get("output", ""))
            probs = paraphrase_problems(mod, it, row)
            key = common.normalise_text(para)
            if not probs and (key in seen or loose_key(para) in test_loose):
                probs = ["duplicate"]
            if not probs:
                probs = [f"identity: {p}" for p in identity_issues(para)]
            if not probs:
                break
        if probs:
            reason = probs[0].split(":")[0]
            stats["rejected"][reason] = stats["rejected"].get(reason, 0) + 1
            continue
        seen.add(key)
        extra = {"paraphrase_attempt": n} if n > 1 else {}
        items[i] = {**it, "input": para, "meta": {**it.get("meta", {}), "paraphrased": PARAPHRASE_MODEL,
                                                  "paraphrase_key": row["key"], **extra}}
        stats["accepted"] += 1
        if n > 1:
            stats["accepted_on_a_later_attempt"] += 1
    stats["balanced_out"] = balance_paraphrases(mod, seed, pack, split, items, originals)
    stats["accepted"] -= stats["balanced_out"]
    stats["rejected"] = dict(sorted(stats["rejected"].items()))
    return stats


def _has_unknown(mod, target: dict) -> bool:
    return target.get("code") == UNKNOWN if mod.KIND == "code" else UNKNOWN in json.dumps(target)


def balance_paraphrases(mod, seed: int, pack: str, split: str, items: list[dict], originals: dict[int, dict]) -> int:
    """Keep the paraphrase share equal for UNKNOWN and known gold, so paraphrased wording never hints at the answer.

    Acceptance differs by gold class (an UNKNOWN item fails the checks more often), so a seeded
    share of accepted paraphrases in the over-accepted class goes back to its code-rendered text.
    """
    groups: dict[bool, list[int]] = {}
    for i in originals:
        groups.setdefault(_has_unknown(mod, originals[i]["target"]), []).append(i)
    if len(groups) < 2:
        return 0
    floor = min(sum(1 for i in idx if items[i] is not originals[i]) / len(idx) for idx in groups.values())
    rng = common.derive_rng(seed, "r2", pack, split, "paraphrase-balance")
    reverted = 0
    for g in sorted(groups):
        accepted = [i for i in groups[g] if items[i] is not originals[i]]
        for i in rng.sample(accepted, max(0, len(accepted) - round(floor * len(groups[g])))):
            items[i] = originals[i]
            reverted += 1
    return reverted


def build_round2(pack: str, seed: int, packs_root: Path, out_root: Path, variant: str = "a") -> dict:
    pack_dir = packs_root / pack
    v = VARIANTS[variant]
    out_dir = out_root / pack / v["out"]
    mod, sys_prompts, splits = build_items(pack, seed, pack_dir)
    cache = load_cache(*cache_paths(pack_dir, variant))
    seen_r1, test_loose = round1_inputs(pack_dir)
    seen = set(seen_r1) | {common.normalise_text(it["input"]) for s in splits.values() for it in s}
    para_stats = {split: apply_paraphrases(mod, seed, pack, split, splits[split], cache, seen, test_loose, variant)
                  for split in ("val", "train")}
    files, counts = {}, {}
    for split in ("train", "val"):
        chat, meta_rows = [], []
        for i, item in enumerate(splits[split]):
            chat.append(chat_record(sys_prompts[item["subtask"]], item["input"], item["target"]))
            meta_rows.append({"id": f"{pack}-{v['id']}{split}-{i:04d}", "pack": pack, "split": f"{v['id']}-{split}",
                              "subtask": item["subtask"], "difficulty": item["difficulty"],
                              "renderer": item.get("renderer", ""), "target": item["target"],
                              "meta": item.get("meta", {})})
        common.write_jsonl(out_dir / f"{split}.jsonl", chat)
        common.write_jsonl(out_dir / f"{split}.meta.jsonl", meta_rows)
        by = lambda f: dict(sorted(_count(f(it) for it in splits[split]).items()))  # noqa: E731
        counts[split] = {"total": len(splits[split]), "by_subtask": by(lambda it: it["subtask"]),
                         "by_difficulty": by(lambda it: it["difficulty"]),
                         "by_renderer": by(lambda it: it.get("renderer", "")),
                         "unknown_gold_items": sum(1 for it in splits[split] if UNKNOWN in json.dumps(it["target"])),
                         "style_ops": dict(sorted(_count(op for it in splits[split]
                                                          for op in it["meta"].get("r2_style", [])).items()))}
    for split in ("train", "val"):
        for suffix in (".jsonl", ".meta.jsonl"):
            files[f"{split}{suffix}"] = common.sha256_file(out_dir / f"{split}{suffix}")
    cache_path = pack_dir / OUT_NAME / CACHE_NAME
    paraphrase = {"model": PARAPHRASE_MODEL, "share_of_items_picked": PICK_SHARE.get(pack, PARAPHRASE_SHARE),
                  "renderers": list(PROSE), "cache": f"{CACHE_NAME}",
                  "cache_sha256": common.sha256_file(cache_path) if cache_path.exists() else None,
                  "cache_entries": len(cache), "by_split": para_stats}
    if variant != "a":
        prose = {split: sum(1 for it in splits[split] if it.get("renderer") in PROSE) for split in splits}
        paraphrase = {"model": PARAPHRASE_MODEL, "share_of_prose_items_picked": v["prose_pick"][pack],
                      "attempts_per_item": v["attempts"], "renderers": list(PROSE),
                      "caches": {f"{p.parent.name}/{p.name}": common.sha256_file(p) if p.exists() else None
                                 for p in cache_paths(pack_dir, variant)},
                      "cache_entries": len(cache),
                      "share_of_prose_paraphrased": {
                          split: round(para_stats[split]["accepted"] / max(1, prose[split]), 3)
                          for split in ("train", "val")},
                      "by_split": para_stats}
    manifest = {
        "pack": pack, "kind": mod.KIND, "generator_version": R2_VERSION, "seed": seed,
        "round": 2, "task": "T77",
        **({"variant": f"{variant}: option C of lead decision Q35, about half of the prose items paraphrased, "
                       f"same base items as {OUT_NAME}/"} if variant != "a" else {}),
        "format": "chat JSONL, same system prompts as round 1 (data/prompts); metadata in <split>.meta.jsonl",
        "difficulty_mix": MIX, "counts": counts,
        "paraphrase": paraphrase,
        "round1_files_unchanged": "round-1 train, val, frozen test, realistic and sweep files are read, never written",
        "sha256": files,
    }
    common.write_json(out_dir / "manifest.json", manifest)
    return manifest


def _count(values) -> dict:
    out: dict = {}
    for v in values:
        out[v] = out.get(v, 0) + 1
    return out


# --------------------------------------------------------------- validation

# Ops allowed to skip a group, with the reason: noisy items already carry the pack's own scan noise.
BALANCE_EXEMPT = {"ocr_light": {"difficulty=noisy"}}
BALANCE_Z = 4.0


def style_balance(meta_rows: list[dict], kind: str) -> tuple[list[str], dict]:
    """No style op (or the paraphrase) may cluster in one difficulty or one gold class.

    For each op, among items of the renderers it is used on, the count in every difficulty
    and in UNKNOWN versus known gold must sit within BALANCE_Z binomial standard deviations
    of the op's overall rate. A layout feature that marks hard or UNKNOWN items fails here.
    """
    def has(m: dict, op: str) -> bool:
        return bool(m["meta"].get("paraphrased")) if op == "paraphrased" else op in m["meta"].get("r2_style", [])

    def unknown(m: dict) -> bool:
        return m["target"].get("code") == UNKNOWN if kind == "code" else UNKNOWN in json.dumps(m["target"])

    errors, worst = [], {}
    ops = sorted({op for m in meta_rows for op in m["meta"].get("r2_style", []) if not op.startswith("none:")})
    for op in ops + ["paraphrased"]:
        renderers = {m["renderer"] for m in meta_rows if has(m, op)}
        exempt = BALANCE_EXEMPT.get(op, set())
        pool = [m for m in meta_rows if m["renderer"] in renderers and f"difficulty={m['difficulty']}" not in exempt]
        if not pool:
            continue
        rate = sum(has(m, op) for m in pool) / len(pool)
        groups: dict[str, list[dict]] = {}
        for m in pool:
            groups.setdefault(f"difficulty={m['difficulty']}", []).append(m)
            groups.setdefault(f"gold={'UNKNOWN' if unknown(m) else 'known'}", []).append(m)
        z_max = 0.0
        for g, rows in sorted(groups.items()):
            if len(rows) < 30 or rate in (0.0, 1.0):
                continue
            exp = rate * len(rows)
            z = abs(sum(has(m, op) for m in rows) - exp) / (exp * (1 - rate)) ** 0.5
            z_max = max(z_max, z)
            if z > BALANCE_Z:
                errors.append(f"style balance: {op} is {sum(has(m, op) for m in rows)}/{len(rows)} in {g} "
                              f"against {rate:.1%} overall (z {z:.1f})")
        worst[op] = round(z_max, 1)
    return errors, worst


def validate_round2(pack: str, packs_root: Path, variant: str = "a") -> tuple[list[str], dict]:
    from jsonschema import Draft202012Validator

    from .validate import identity_issues
    mod = importlib.import_module(PACK_MODULES[pack])
    pack_dir = packs_root / pack
    out_dir = pack_dir / VARIANTS[variant]["out"]
    errors: list[str] = []
    seen_r1, test_loose = round1_inputs(pack_dir)
    keys: dict[str, str] = {}
    stats: dict = {}
    train_codes: dict[str, dict[str, int]] = {}
    for split, size in (("train", TRAIN_SIZE), ("val", VAL_SIZE)):
        chat = common.read_jsonl(out_dir / f"{split}.jsonl")
        meta = common.read_jsonl(out_dir / f"{split}.meta.jsonl")
        if len(chat) != size or len(meta) != size:
            errors.append(f"{split}: {len(chat)} rows and {len(meta)} meta rows, expected {size}")
        problems = 0
        for row, m in zip(chat, meta):
            msgs = row["messages"]
            if [x["role"] for x in msgs] != ["system", "user", "assistant"]:
                errors.append(f"{m['id']}: wrong roles")
                continue
            sub = m["subtask"]
            prompt = (common.PROMPT_DIR / f"{pack}.{sub}.system.txt").read_text(encoding="utf-8").rstrip("\n")
            if msgs[0]["content"] != prompt:
                errors.append(f"{m['id']}: system prompt differs from round 1")
            target = json.loads(msgs[2]["content"])
            if target != m["target"]:
                errors.append(f"{m['id']}: assistant content differs from meta target")
            schema = json.loads((common.SCHEMA_DIR / f"{pack}.{sub}.schema.json").read_text(encoding="utf-8"))
            errs = common.check_schema(target, schema) + [e.message for e in Draft202012Validator(schema).iter_errors(target)]
            errs += run_check(mod, sub, msgs[1]["content"], target, m.get("meta", {}), m.get("renderer", ""))
            errs += identity_issues(msgs[1]["content"])
            if errs:
                problems += 1
                if problems <= 10:
                    errors.append(f"{m['id']}: {'; '.join(errs[:3])}")
            k = common.normalise_text(msgs[1]["content"])
            if k in seen_r1:
                errors.append(f"{m['id']}: repeats a round-1 input ({seen_r1[k]})")
            if loose_key(msgs[1]["content"]) in test_loose:
                errors.append(f"{m['id']}: matches a frozen test item once digits and punctuation are removed")
            if k in keys:
                errors.append(f"{m['id']}: duplicate of {keys[k]}")
            keys[k] = m["id"]
            if split == "train" and mod.KIND == "code":
                c = train_codes.setdefault(sub, {})
                c[target["code"]] = c.get(target["code"], 0) + 1
        if problems > 10:
            errors.append(f"{split}: {problems} items fail checks (first 10 listed)")
        stats[split] = len(chat)
        stats[f"{split}_paraphrased"] = sum(1 for m in meta if m.get("meta", {}).get("paraphrased"))
        if split == "train":
            bal_errors, worst = style_balance(meta, mod.KIND)
            errors += bal_errors
            stats["style_balance_max_z"] = worst
    if mod.KIND == "code":
        for sub in sorted(mod.SUBTASKS):
            codes = [lab["code"] for lab in common.load_taxonomy(mod.TAXONOMY[sub])["labels"]]
            low = min(train_codes.get(sub, {}).get(c, 0) for c in codes)
            stats[f"coverage_{sub}"] = f"{sum(1 for c in codes if train_codes.get(sub, {}).get(c))}/{len(codes)}, min {low}"
            if low < 1:
                errors.append(f"train coverage {sub}: a label has no round-2 train example")
    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    for name, digest in manifest["sha256"].items():
        if common.sha256_file(out_dir / name) != digest:
            errors.append(f"{name}: SHA-256 differs from manifest")
    return errors, stats


def check_determinism(seed: int, packs: list[str], variant: str = "a") -> list[str]:
    errors = []
    with tempfile.TemporaryDirectory() as tmp:
        for pack in packs:
            fresh = build_round2(pack, seed, common.PACK_DIR, Path(tmp), variant)
            committed = json.loads((common.PACK_DIR / pack / VARIANTS[variant]["out"] / "manifest.json")
                                   .read_text(encoding="utf-8"))
            if fresh["sha256"] != committed["sha256"]:
                errors.append(f"{pack}: rebuild with seed {seed} gives different hashes")
    return errors


def candidates(seed: int, packs: list[str], variant: str = "a") -> list[dict]:
    """Picked items with no cached paraphrase yet, for the paraphrase job.

    With more than one attempt per item, an item whose cached attempts all fail a check
    (before the duplicate check, which depends on the rest of the build) gets the next one.
    """
    out = []
    for pack in packs:
        mod, _, splits = build_items(pack, seed, common.PACK_DIR / pack)
        cache = load_cache(*cache_paths(common.PACK_DIR / pack, variant))
        for split in ("val", "train"):
            for i in paraphrase_plan(seed, pack, split, splits[split], variant):
                it = splits[split][i]
                for n, key in enumerate(attempt_keys(it["input"], variant), 1):
                    if key not in cache or provenance_issues(cache[key]):
                        out.append({"pack": pack, "split": split, "key": key, "attempt": n, "subtask": it["subtask"],
                                    "renderer": it.get("renderer", ""), "kind": mod.KIND, "input": it["input"],
                                    "keep": must_keep(it["input"], it["target"])})
                        break
                    if not paraphrase_problems(mod, it, cache[key]):
                        break
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=["build", "candidates", "validate"])
    ap.add_argument("--pack", choices=sorted(PACK_MODULES), action="append")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--determinism", action="store_true")
    ap.add_argument("--variant", choices=sorted(VARIANTS), default="a",
                    help="a: the build round-2 training started on (round2/); c: about half of prose paraphrased")
    args = ap.parse_args(argv)
    packs = args.pack or sorted(PACK_MODULES)
    if args.command == "build":
        out = (args.out or common.PACK_DIR).resolve()
        for pack in packs:
            m = build_round2(pack, args.seed, common.PACK_DIR, out, args.variant)
            p = m["paraphrase"]["by_split"]
            print(f"{pack}: train {m['counts']['train']['total']}, val {m['counts']['val']['total']}, "
                  f"paraphrased train {p['train']['accepted']}/{p['train']['picked']}, "
                  f"val {p['val']['accepted']}/{p['val']['picked']}")
        return 0
    if args.command == "candidates":
        rows = candidates(args.seed, packs, args.variant)
        if args.out:
            common.write_jsonl(args.out, rows)
        print(f"{len(rows)} candidates")
        return 0
    failed = False
    flags = (" --determinism" if args.determinism else "") + (f" --variant {args.variant}" if args.variant != "a" else "")
    lines = ["# Round-2 validation report" + (f" (variant {args.variant})" if args.variant != "a" else ""), "",
             f"Generated by `python -m fsi_data.round2 validate{flags}`.", ""]
    for pack in packs:
        errors, stats = validate_round2(pack, common.PACK_DIR, args.variant)
        failed |= bool(errors)
        lines += [f"## {pack}", "", f"- Result: {'FAIL' if errors else 'PASS'}",
                  "- " + ", ".join(f"{k} {v}" for k, v in stats.items())]
        lines += [f"- {e}" for e in errors[:30]] + [""]
        print(pack, "FAIL" if errors else "PASS", stats)
        for e in errors[:30]:
            print("  ", e)
    if args.determinism:
        det = check_determinism(args.seed, packs, args.variant)
        failed |= bool(det)
        lines += ["## Determinism", "", f"- Rebuilt with seed {args.seed} in a temporary folder: "
                  + ("PASS (identical hashes)" if not det else "FAIL: " + "; ".join(det)), ""]
        print("determinism", "PASS" if not det else det)
    report = "VALIDATION-ROUND2.md" if args.variant == "a" else f"VALIDATION-ROUND2-{args.variant.upper()}.md"
    common.write_text(common.PACK_DIR / report, "\n".join(lines))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
