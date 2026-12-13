"""Statement-to-ledger matching (SPEC section 6)."""
from decimal import Decimal
from recon.currency import to_minor, from_minor
from recon.fx import convert
from recon.normalise import reference_matches, extract_e2e
from recon.tolerance import within_tolerance, dates_within_window

VALUE_DATE_WINDOW = 1


def sign(amount):
    value = Decimal(amount)
    if value < 0:
        return -1
    if value > 0:
        return 1
    return 0


def line_reference(line):
    """The statement reference, or the end-to-end id from the narrative (SPEC 6.2)."""
    e2e = extract_e2e(line.get("narrative", ""))
    if e2e is not None:
        return e2e
    return line.get("reference", "")


def converted_minor(entry, code, rates):
    """Ledger amount in the statement currency, as whole minor units (SPEC 6.3)."""
    amount = convert(entry["amount"], entry["currency"], code, rates)
    if amount is None:
        return None
    return to_minor(amount, code)


def candidates(line, ledger, used):
    """Unused entries with matching reference, sign and value date, by (date, id)."""
    found = []
    reference = line_reference(line)
    for index, entry in enumerate(ledger):
        if entry["id"] in used:
            continue
        if sign(entry["amount"]) != sign(line["amount"]):
            continue
        if not reference_matches(reference, entry["reference"]):
            continue
        if not dates_within_window(line["date"], entry["date"], VALUE_DATE_WINDOW):
            continue
        found.append((entry["date"], entry["id"], index))
    return [ledger[item[2]] for item in sorted(found)]


def result(line, status, ids, total_minor):
    code = line["currency"]
    difference = to_minor(line["amount"], code) - total_minor
    return {"statement_id": line["id"], "status": status, "ledger_ids": ids,
            "difference": from_minor(difference, code)}


def match_line(line, ledger, rates, used):
    code = line["currency"]
    target = to_minor(line["amount"], code)
    pool = candidates(line, ledger, used)
    values = {}
    for entry in pool:
        values[entry["id"]] = converted_minor(entry, code, rates)
    for entry in pool:
        if values[entry["id"]] == target:
            return result(line, "MATCHED", [entry["id"]], values[entry["id"]])
    for entry in pool:
        fx_converted = entry["currency"] != code
        if within_tolerance(line["amount"], from_minor(values[entry["id"]], code), code, fx_converted):
            return result(line, "MATCHED_TOLERANCE", [entry["id"]], values[entry["id"]])
    if len(pool) >= 2:
        total = sum([values[entry["id"]] for entry in pool])
        fx_converted = any([entry["currency"] != code for entry in pool])
        if within_tolerance(line["amount"], from_minor(total, code), code, fx_converted):
            return result(line, "PARTIAL", sorted([entry["id"] for entry in pool]), total)
    return result(line, "UNMATCHED", [], 0)


def reconcile(statement, ledger, rates):
    """Match every statement line in (date, id) order; each entry is used once."""
    order = sorted([(line["date"], line["id"], index) for index, line in enumerate(statement)])
    used = set()
    results = []
    for item in order:
        outcome = match_line(statement[item[2]], ledger, rates, used)
        for entry_id in outcome["ledger_ids"]:
            used.add(entry_id)
        results.append(outcome)
    return results
