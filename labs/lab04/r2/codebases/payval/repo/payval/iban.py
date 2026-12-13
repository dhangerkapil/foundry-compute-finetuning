"""IBAN checks: electronic format, country length and ISO 7064 mod 97-10 (SPEC 2)."""

IBAN_LENGTHS = {
    "AT": 20, "BE": 16, "CH": 21, "DE": 22, "ES": 24, "FI": 18, "FR": 27,
    "GB": 22, "IE": 22, "IT": 27, "LU": 20, "MC": 27, "MT": 31, "NL": 18,
    "NO": 15, "PL": 28, "PT": 25, "SA": 24, "SE": 24,
}
SEPA_COUNTRIES = {
    "AT", "BE", "CH", "DE", "ES", "FI", "FR", "GB", "IE", "IT", "LU", "MC",
    "MT", "NL", "NO", "PL", "PT", "SE",
}
RESERVED_CHECK_DIGITS = ("00", "01", "99")


def electronic_format(text):
    """SPEC 2.1: drop spaces and upper-case letters."""
    return text.replace(" ", "").strip().upper()


def letter_value(ch):
    """SPEC 2.4: A=10, B=11, ... Z=35."""
    return ord(ch) - 55


def mod97(text):
    remainder = 0
    for ch in text:
        if ch.isdigit():
            remainder = (remainder * 10 + int(ch)) % 97
        else:
            remainder = (remainder * 100 + letter_value(ch)) % 97
    return remainder


def check_iban(text):
    """SPEC 2.5: {"ok", "iban", "country", "error"}."""
    iban = electronic_format(text)
    result = {"ok": False, "iban": iban, "country": iban[:2], "error": None}
    if len(iban) < 5 or not iban.isalnum():
        result["error"] = "FORMAT"
        return result
    if not iban[:2].isalpha() or not iban[2:4].isdigit():
        result["error"] = "FORMAT"
        return result
    country = iban[:2]
    if country not in IBAN_LENGTHS:
        result["error"] = "COUNTRY"
        return result
    if len(iban) != IBAN_LENGTHS[country]:
        result["error"] = "LENGTH"
        return result
    if iban[2:4] in RESERVED_CHECK_DIGITS:
        result["error"] = "CHECKSUM"
        return result
    if mod97(iban[4:] + iban[:4]) != 1:
        result["error"] = "CHECKSUM"
        return result
    result["ok"] = True
    return result


def print_format(text):
    """SPEC 2.1: groups of four characters from the left, separated by one space."""
    iban = electronic_format(text)
    groups = [iban[i:i + 4] for i in range(0, len(iban), 4)]
    return " ".join(groups)
