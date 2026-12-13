"""BIC (ISO 9362) structure checks and SEPA reachability (SPEC 3)."""

# SPEC 3.3: BIC countries accepted for an IBAN country, beyond the IBAN country itself.
BIC_COUNTRY_ALIASES = {
    "GB": ["GB", "JE", "GG", "IM"],
    "FR": ["FR", "GF", "GP", "MQ", "RE", "YT"],
}


def check_bic(text):
    """SPEC 3.1 and 3.2: {"ok", "bic11", "country", "primary_office", "error"}."""
    bic = text.strip().upper()
    result = {"ok": False, "bic11": None, "country": None, "primary_office": False, "error": None}
    if len(bic) not in (8, 11) or not bic.isalnum():
        result["error"] = "LENGTH"
        return result
    if not bic[:4].isalpha():
        result["error"] = "INSTITUTION"
        return result
    if not bic[4:6].isalpha():
        result["error"] = "COUNTRY"
        return result
    if bic[7] == "0":
        result["error"] = "TEST_BIC"
        return result
    bic11 = bic if len(bic) == 11 else bic + "XXX"
    result["ok"] = True
    result["bic11"] = bic11
    result["country"] = bic[4:6]
    result["primary_office"] = bic11[8:] == "XXX"
    return result


def reachable(bic_country, iban_country):
    """SPEC 3.3: may a BIC in bic_country service an IBAN of iban_country?"""
    allowed = BIC_COUNTRY_ALIASES.get(iban_country, [iban_country])
    return bic_country in allowed
