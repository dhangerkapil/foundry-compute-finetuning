"""MT103 block 4 parsing, value dates and party fields."""
from datetime import date

MANDATORY = ("20", "23B", "32A", "71A")
PARTY_OPTIONS = {"50": ("50K", "50F"), "59": ("59", "59F")}
REPEATABLE = ("71F",)
CHARGE_CODES = ("OUR", "BEN", "SHA")


def parse_block4(text):
    fields = {}
    current = None
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.rstrip()
        if line == "" or line == "-":
            continue
        end = line.find(":", 1) if line.startswith(":") else -1
        if end > 1:
            tag, value = line[1:end], line[end + 1:]
            if tag in REPEATABLE:
                fields.setdefault(tag, []).append(value)
            else:
                fields[tag] = value
            current = tag
        elif current is not None:
            if current in REPEATABLE:
                fields[current][-1] = fields[current][-1] + "\n" + line
            else:
                fields[current] = fields[current] + "\n" + line
    errors = ["MISSING " + tag for tag in MANDATORY if tag not in fields]
    for group, options in PARTY_OPTIONS.items():
        if not any(option in fields for option in options):
            errors.append("MISSING " + group)
    if "71A" in fields and fields["71A"] not in CHARGE_CODES:
        errors.append("INVALID 71A")
    return {"ok": not errors, "fields": fields, "errors": sorted(errors)}


def days_in_month(year, month):
    if month == 2:
        leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
        return 29 if leap else 28
    return 30 if month in (4, 6, 9, 11) else 31


def value_date(text):
    """YYMMDD to an ISO date; YY 00-79 is 20YY, 80-99 is 19YY; None if impossible."""
    if len(text) != 6 or not text.isdigit():
        return None
    yy, mm, dd = int(text[0:2]), int(text[2:4]), int(text[4:6])
    year = 2000 + yy if yy <= 79 else 1900 + yy
    if mm < 1 or mm > 12 or dd < 1 or dd > days_in_month(year, mm):
        return None
    return date(year, mm, dd).isoformat()


def party(value, structured):
    lines = value.split("\n")
    account = None
    if lines and lines[0].startswith("/"):
        account = lines[0][1:]
        lines = lines[1:]
    if structured:
        names = [line[2:] for line in lines if line.startswith("1/")]
        address = [line[2:] for line in lines if line.startswith("2/") or line.startswith("3/")]
        return {"account": account, "name": " ".join(names), "address": address}
    name = lines[0] if lines else ""
    return {"account": account, "name": name, "address": lines[1:]}
