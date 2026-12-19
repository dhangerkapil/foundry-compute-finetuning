"""ISO 4217 minor units and MT comma-decimal amounts and rates."""

MINOR_UNITS = {"EUR": 2, "USD": 2, "GBP": 2, "CHF": 2, "JPY": 0, "KRW": 0,
               "BHD": 3, "KWD": 3, "OMR": 3}


def minor_units(ccy):
    return MINOR_UNITS.get(ccy, 2)


def split_comma(text, max_len):
    if len(text) > max_len or text.count(",") != 1:
        return None
    whole, frac = text.split(",")
    if not whole.isdigit() or (frac != "" and not frac.isdigit()):
        return None
    return [whole, frac]


def mt_amount(text, ccy):
    """MT amount such as '1234,5' to an MX string such as '1234.50'; None if invalid."""
    parts = split_comma(text, 15)
    if parts is None:
        return None
    whole, frac = parts
    units = minor_units(ccy)
    frac = frac.rstrip("0")
    if len(frac) > units:
        return None
    if units == 0:
        return str(int(whole))
    return str(int(whole)) + "." + frac.ljust(units, "0")


def mt_rate(text):
    """Field 36 rate such as '0,912300' to '0.9123'; None if invalid."""
    parts = split_comma(text, 12)
    if parts is None:
        return None
    whole, frac = parts
    frac = frac.rstrip("0")
    if frac == "":
        return str(int(whole))
    return str(int(whole)) + "." + frac
