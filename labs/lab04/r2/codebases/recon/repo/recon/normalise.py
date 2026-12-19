"""Reference normalisation and end-to-end id extraction (SPEC section 4)."""

SEPARATORS = [" ", "-", "/", ".", "_"]
KNOWN_PREFIXES = ["INVOICE", "REF:", "INV", "REF", "PMT"]
MIN_NUMERIC_LENGTH = 6
E2E_MARKERS = ["/EREF/", "E2E:", "ENDTOENDID:"]
E2E_MAX_LENGTH = 35


def strip_separators(text):
    value = text.upper()
    for separator in SEPARATORS:
        value = value.replace(separator, "")
    return value


def strip_prefix(value):
    """Remove one known prefix, checked in list order (SPEC 4.2)."""
    for prefix in KNOWN_PREFIXES:
        if value.startswith(prefix) and len(value) > len(prefix):
            return value[len(prefix):]
    return value


def strip_leading_zeros(value):
    """All-digit references keep at least MIN_NUMERIC_LENGTH characters (SPEC 4.3)."""
    if not value.isdigit():
        return value
    while len(value) > MIN_NUMERIC_LENGTH and value.startswith("0"):
        value = value[1:]
    return value


def normalise_reference(text):
    """Canonical form used for reference equality (SPEC 4.1 to 4.3)."""
    if text is None:
        return ""
    return strip_leading_zeros(strip_prefix(strip_separators(text)))


def reference_matches(first, second):
    a = normalise_reference(first)
    return a != "" and a == normalise_reference(second)


def extract_e2e(narrative):
    """End-to-end id after the earliest marker in the narrative (SPEC 4.4)."""
    text = (narrative or "").upper()
    best = -1
    found = ""
    for marker in E2E_MARKERS:
        position = text.find(marker)
        if position >= 0 and (best < 0 or position < best):
            best = position
            found = marker
    if best < 0:
        return None
    rest = text[best + len(found):].lstrip()
    value = ""
    for char in rest:
        if not (char.isalnum() or char == "-"):
            break
        value += char
    if value == "":
        return None
    return value[:E2E_MAX_LENGTH]
