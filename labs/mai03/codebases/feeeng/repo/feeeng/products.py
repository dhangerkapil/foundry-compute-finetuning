"""The rate card: pricing method, tiers, limits, pass-through and tax flags (SPEC 4.1 to 4.3, 6.4)."""

FX_TIERS = [
    {"up_to": "10000", "bps": "40"},
    {"up_to": "100000", "bps": "25"},
    {"up_to": "1000000", "bps": "15"},
    {"up_to": None, "bps": "10"},
]

CUSTODY_TIERS = [
    {"up_to": "5000000", "bps": "2"},
    {"up_to": "20000000", "bps": "1.5"},
    {"up_to": None, "bps": "1"},
]

PRODUCTS = {
    "SEPA_CT": {"method": "flat", "flat": "0.20", "bps": None, "tiers": None,
                "item_min": None, "item_max": None, "monthly_min": "5.00", "monthly_max": None,
                "pass_through": None, "aggregate": False, "taxable": False},
    "XBORDER_WIRE": {"method": "flat_bps", "flat": "12.00", "bps": "5", "tiers": None,
                     "item_min": "20.00", "item_max": "80.00", "monthly_min": None, "monthly_max": "150.00",
                     "pass_through": "6.50", "aggregate": False, "taxable": False},
    "FX_CONVERSION": {"method": "banded", "flat": None, "bps": None, "tiers": FX_TIERS,
                      "item_min": "2.00", "item_max": None, "monthly_min": None, "monthly_max": None,
                      "pass_through": None, "aggregate": False, "taxable": False},
    "CUSTODY": {"method": "marginal", "flat": None, "bps": None, "tiers": CUSTODY_TIERS,
                "item_min": None, "item_max": None, "monthly_min": "250.00", "monthly_max": None,
                "pass_through": None, "aggregate": True, "taxable": True},
    "DATA_FEED": {"method": "flat", "flat": "40.00", "bps": None, "tiers": None,
                  "item_min": None, "item_max": None, "monthly_min": None, "monthly_max": None,
                  "pass_through": None, "aggregate": False, "taxable": True},
}

# VAT or GST by the client's country, as a percentage (SPEC 6.4)
TAX_RATES = {"GB": "20", "DE": "19", "LU": "17", "CH": "8.1", "SG": "9"}


def product(code):
    """The rate card entry for a product code, matched after trimming and upper-casing, or None."""
    return PRODUCTS.get(code.strip().upper())


def tax_rate(country):
    """The tax rate percentage for a country code, or None when it is unknown."""
    return TAX_RATES.get(country.strip().upper())
