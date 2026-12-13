"""Byte-preserving T83 spend entries for versioned collection workers.

The live, hash-pinned training modules remain unchanged. Their successors may
use ``record_spend``, ``settle_spend`` and ``spend`` with the original call
signatures. Every read/modify/write holds the same shared spend lock as those
modules. Only the chosen operation's single entry is replaced.
"""
from __future__ import annotations

from datetime import UTC, datetime
from difflib import SequenceMatcher
import math
from pathlib import Path
import re

from labs.lab04.run_cloud import resource_lock

ROOT = Path(__file__).resolve().parents[2]
RATE_USD_PER_MILLION = 3.60
RATE_SOURCE = "https://azure.microsoft.com/en-us/pricing/details/azure-openai/"
ORIGINAL_ID = r"(?:a-extract|a-code|b-extract|b-code)-e[123]-lr03"


def _body(line):
    return line[:-2] if line.endswith(b"\r\n") else line[:-1] if line.endswith(b"\n") else line


def _lines(raw):
    # Unlike bytes.splitlines(), split only the ledger's newline byte. Other
    # control bytes in an unrelated entry must not acquire new line boundaries.
    pieces = raw.split(b"\n")
    return [part + b"\n" for part in pieces[:-1]] + ([pieces[-1]] if pieces[-1] else [])


def normalize_against_committed(existing_bytes, committed_bytes):
    """Restore committed endings on unchanged logical lines; keep all edits.

    This pure helper takes an explicit committed baseline. It never reads Git,
    changes evidence or decides which concurrent changes belong to this task.
    Changed and added lines retain their current bytes, including their endings.
    """
    old, current = _lines(committed_bytes), _lines(existing_bytes)
    matcher = SequenceMatcher(a=[_body(line) for line in old],
                              b=[_body(line) for line in current], autojunk=False)
    fixed = list(current)
    for old_at, current_at, count in matcher.get_matching_blocks():
        fixed[current_at:current_at + count] = old[old_at:old_at + count]
    return b"".join(fixed)


def _id(cid, recovery=False):
    suffix = r"-bs1-r1" if recovery else ""
    if not isinstance(cid, str) or not re.fullmatch(ORIGINAL_ID + suffix, cid):
        raise ValueError("Unknown T83 ledger candidate")
    return cid


def _number(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("A known training estimate must be finite and nonnegative")
    return f"{value:.6f}"


def _single_line(value):
    value = str(value)
    if "\n" in value or "\r" in value:
        raise ValueError("Ledger metadata must fit on one line")
    return value


def _entry(raw, marker):
    """Return byte offsets for exactly the marked one-line operation."""
    encoded = marker.encode("utf-8")
    lines = _lines(raw)
    positions = [i for i, line in enumerate(lines) if _body(line) == encoded]
    if not positions:
        return None
    if len(positions) != 1:
        raise ValueError("Duplicate T83 spend entry")
    index = positions[0]
    if index + 1 >= len(lines) or not _body(lines[index + 1]):
        raise ValueError("T83 spend marker has no operation line")
    start = sum(map(len, lines[:index]))
    line_start = start + len(lines[index])
    body = _body(lines[index + 1])
    return start, line_start, line_start + len(body), line_start + len(lines[index + 1])


def _replace(raw, marker, line):
    location = _entry(raw, marker)
    content = line.encode("utf-8") if isinstance(line, str) else line
    if b"\n" in content or b"\r" in content:
        raise ValueError("An operation entry must be one line")
    if location is None:
        separator = b"\n" if raw.endswith(b"\n") else b"\n\n" if raw else b""
        return raw + separator + marker.encode("utf-8") + b"\n" + content + b"\n"
    _, start, end, _ = location
    return raw[:start] + content + raw[end:]


def _edit(transform):
    with resource_lock("spend.lock"):
        path = ROOT / "evidence/SPEND.md"
        raw = path.read_bytes() if path.exists() else b"# Workshop spend\n"
        changed = transform(raw)
        if changed != raw:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(changed)


def record_spend(cid, intent):
    """Record one original pre-operation estimate, preserving unrelated bytes."""
    _id(cid)
    marker = f"<!-- T83 training {cid} -->"
    line = (f"- {_single_line(intent['created_at'])}: T83 `{cid}` SFT, estimated USD "
            f"{_number(intent['estimated_training_usd'])}. "
            f"{_single_line(intent['estimate_basis'])}. "
            f"{_single_line(intent['hyperparameters']['n_epochs'])} epochs, "
            f"USD {RATE_USD_PER_MILLION:.2f}/million training tokens "
            f"([dated pricing basis]({RATE_SOURCE})). "
            f"[Operation intent](round3/training/{cid}/intent.json). "
            "Reconcile against terminal telemetry; this is not an invoice.")
    def update(raw):
        return raw if _entry(raw, marker) is not None else _replace(raw, marker, line)
    _edit(update)


def _terminal(summary, amount, summary_link):
    status = _single_line(summary["status"])
    if amount is None:
        outcome = "service-token cost unknown; the earlier estimate remains unreconciled"
    else:
        tokens = summary.get("billed_training_tokens")
        usage = f"{tokens} reported training tokens; " if type(tokens) is int and tokens >= 0 else ""
        outcome = f"{usage}settled estimate USD {_number(amount)}, replacing the earlier estimate"
    return (f" Terminal receipt: `{status}`, {outcome}. "
            f"[Terminal summary]({summary_link}). Service telemetry, not an invoice.").encode("utf-8")


def settle_spend(cid, summary):
    """Settle the original estimate in place; unknown usage remains explicit."""
    _id(cid)
    marker = f"<!-- T83 training {cid} -->"
    ending = _terminal(summary, summary["cost_estimate_usd"], f"round3/training/{cid}/summary.json")
    def update(raw):
        location = _entry(raw, marker)
        if location is None:
            raise ValueError("Cannot reconcile a missing training estimate")
        _, start, end, _ = location
        original = raw[start:end].split(b" Terminal receipt: ", 1)[0]
        return _replace(raw, marker, original + ending)
    _edit(update)


def _admission_time(binding):
    # created_epoch is the guard-window start, not the service admission time.
    value = binding.get("response", {}).get("created_at")
    if value is None:
        return None
    if type(value) in (int, float) and math.isfinite(value):
        return datetime.fromtimestamp(value, UTC).isoformat(timespec="seconds")
    if isinstance(value, str):
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is not None:
            return parsed.astimezone(UTC).isoformat(timespec="seconds")
    raise ValueError("Recovery admission time must be a service timestamp")


def spend(cid, amount, binding, *, summary=None):
    """Record or settle a recovery operation in its single original block.

    For a settlement, ``binding`` is the saved admission, as supplied by the
    original collector. The earlier amount is read from its estimate entry,
    never replaced by a terminal cost passed as ``amount``. Before admission,
    an estimate timestamp is labelled "recorded", rather than "admitted".
    """
    _id(cid, recovery=True)
    marker = f"<!-- T83 recovery bs1-r1 {cid} -->"
    legacy_marker = f"<!-- T83 recovery settled bs1-r1 {cid} -->"
    prefix = f"round3/recovery/bs1-r1/training/{cid}"
    admitted = _admission_time(binding)
    def update(raw):
        location = _entry(raw, marker)
        if location is None:
            if summary is not None:
                raise ValueError("Cannot reconcile a missing recovery estimate")
            estimate = _number(amount)
            recorded = datetime.now(UTC).isoformat(timespec="seconds")
        else:
            _, start, end, _ = location
            body = raw[start:end]
            matches = re.findall(rb"USD ([0-9]+(?:\.[0-9]+)?) training estimate", body)
            if len(matches) != 1:
                raise ValueError("Recovery entry has no unambiguous original estimate")
            estimate = matches[0].decode("ascii")
            recorded_match = re.match(rb"- ([^ ]+) \(recorded\):", body)
            recorded = recorded_match[1].decode("ascii") if recorded_match else None
            # A pre-admission repeat is idempotent and cannot remove a terminal
            # receipt. Collection always has the service admission timestamp.
            if summary is None and admitted is None:
                return raw
        if admitted is not None:
            when = f"{admitted} (admitted)"
        elif recorded is not None:
            when = f"{recorded} (recorded)"
        else:
            raise ValueError("Recovery reconciliation needs its admission timestamp")
        line = (f"- {when}: Recovery `{cid}`: USD {estimate} training estimate, "
                "batch size 1, LR 0.3; planning bytes estimate, not an invoice. "
                f"[Operation intent]({prefix}/intent.json). "
                f"[Dated training rate]({RATE_SOURCE}).").encode("utf-8")
        if summary is not None:
            line += _terminal(summary, amount, prefix + "/summary.json")
        elif location is not None:
            # Updating legacy estimate metadata must preserve any settlement.
            prior = raw[location[1]:location[2]].split(b" Terminal receipt: ", 1)
            if len(prior) == 2:
                line += b" Terminal receipt: " + prior[1]
        result = _replace(raw, marker, line)
        legacy = _entry(result, legacy_marker)
        if legacy is not None:
            if summary is None:
                raise ValueError("A legacy settlement needs a terminal summary to reconcile")
            # Remove only the duplicate operation block, retaining all adjacent
            # blank lines and other agents' entries verbatim.
            result = result[:legacy[0]] + result[legacy[3]:]
        return result
    _edit(update)
