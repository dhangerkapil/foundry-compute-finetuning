"""Reference tables for the FX forward library (SPEC sections 2 to 6)."""

# ISO 4217 minor units for the currencies this desk books (SPEC 2.2).
MINOR_UNITS = {"EUR": 2, "USD": 2, "GBP": 2, "CAD": 2, "JPY": 0}

# Settlement calendar of each currency (SPEC 3.2).
CURRENCY_CALENDARS = {
    "EUR": "TARGET2",
    "USD": "USNY",
    "GBP": "GBLO",
    "CAD": "CATO",
    "JPY": "JPTO",
}

# Spot lag in business days, and the pairs that settle spot on T+1 (SPEC 4.1).
SPOT_LAG = 2
T1_PAIRS = ["USDCAD"]

# Pip factor by quote currency; every other quote currency uses the default (SPEC 6.1).
PIP_FACTOR = {"JPY": 100}
DEFAULT_PIP_FACTOR = 10000

# Decimal places of an outright rate, by pip factor (SPEC 6.2).
OUTRIGHT_DECIMALS = {100: 4, 10000: 6}

# Day tenors and the month length of a year tenor (SPEC 5.1).
DAY_TENORS = ["ON", "TN", "SP", "SN"]
MONTHS_PER_YEAR = 12
