"""Security identifier normalisation, check digits and conversion (SPEC 2)."""

CUSIP_SPECIAL = {"*": 36, "@": 37, "#": 38}
SEDOL_WEIGHTS = [1, 3, 1, 7, 3, 9]
SEDOL_VOWELS = "AEIOU"
CUSIP_ISIN_COUNTRIES = ["US", "CA"]
SEDOL_ISIN_PREFIX = "GB00"


def normalise(value):
    """Remove spaces and hyphens and upper-case the identifier (SPEC 2.1)."""
    return value.replace(" ", "").replace("-", "").strip().upper()


def char_value(ch):
    """Digits keep their value; letters A=10 to Z=35 (SPEC 2.1)."""
    if ch.isdigit():
        return int(ch)
    return ord(ch) - ord("A") + 10


def isin_check_digit(body):
    """Check digit for the first 11 characters of an ISIN (SPEC 2.2)."""
    digits = ""
    for ch in body:
        digits += str(char_value(ch))
    total = 0
    double = True
    for ch in reversed(digits):
        d = int(ch)
        if double:
            d = d * 2
            if d > 9:
                d = d - 9
        total += d
        double = not double
    check = (10 - total % 10) % 10
    return str(check)


def cusip_check_digit(body):
    """Check digit for the first 8 characters of a CUSIP (SPEC 2.3)."""
    total = 0
    for i, ch in enumerate(body):
        if ch.isdigit():
            v = int(ch)
        elif ch in CUSIP_SPECIAL:
            v = CUSIP_SPECIAL[ch]
        else:
            v = ord(ch) - ord("A") + 10
        if i % 2 == 1:
            v = v * 2
        total += v // 10 + v % 10
    return str((10 - (total % 10)) % 10)


def sedol_check_digit(body):
    """Check digit for the first 6 characters of a SEDOL (SPEC 2.4)."""
    total = 0
    for ch, weight in zip(body, SEDOL_WEIGHTS):
        total += char_value(ch) * weight
    return str((10 - total % 10) % 10)


def validate_isin(value):
    """Return reason strings for an already normalised ISIN; empty means valid."""
    if len(value) != 12:
        return ["LENGTH"]
    if not value[:2].isalpha():
        return ["COUNTRY"]
    if not value[2:11].isalnum() or not value[11].isdigit():
        return ["FORMAT"]
    if isin_check_digit(value[:11]) != value[11]:
        return ["CHECK_DIGIT"]
    return []


def validate_cusip(value):
    if len(value) != 9:
        return ["LENGTH"]
    for ch in value[:8]:
        if not ch.isalnum() and ch not in CUSIP_SPECIAL:
            return ["FORMAT"]
    if not value[8].isdigit():
        return ["FORMAT"]
    if cusip_check_digit(value[:8]) != value[8]:
        return ["CHECK_DIGIT"]
    return []


def validate_sedol(value):
    if len(value) != 7:
        return ["LENGTH"]
    if not value.isalnum() or not value[6].isdigit():
        return ["FORMAT"]
    if any(ch in SEDOL_VOWELS for ch in value[:6]):
        return ["FORMAT"]
    if sedol_check_digit(value[:6]) != value[6]:
        return ["CHECK_DIGIT"]
    return []


def validate_identifier(id_type, value):
    """Validate one identifier of type ISIN, CUSIP or SEDOL (SPEC 2.5)."""
    value = normalise(value)
    if id_type == "ISIN":
        return validate_isin(value)
    if id_type == "CUSIP":
        return validate_cusip(value)
    if id_type == "SEDOL":
        return validate_sedol(value)
    return ["UNKNOWN_TYPE"]


def to_isin(id_type, value, country):
    """Convert a valid identifier to an ISIN, or return None (SPEC 2.6)."""
    value = normalise(value)
    if id_type == "ISIN":
        return value
    if id_type == "CUSIP":
        if country not in CUSIP_ISIN_COUNTRIES:
            return None
        body = country + value
        return body + isin_check_digit(body)
    if id_type == "SEDOL":
        body = SEDOL_ISIN_PREFIX + value
        return body + isin_check_digit(body)
    return None
