"""Reference tables for the accrual engine (SPEC sections 2 and 3)."""

# ISO 4217 minor units for the currencies this desk books.
MINOR_UNITS = {"EUR": 2, "USD": 2, "GBP": 2, "CHF": 2, "JPY": 0}

# Settlement calendars per currency (SPEC 3.2).
CURRENCY_CALENDARS = {
    "EUR": ["TARGET2"],
    "USD": ["USNY"],
    "GBP": ["GBLO"],
}

# Day count names accepted from the trade feed, normalised (SPEC 6.1).
BASIS_ALIASES = {
    "ACT/360": "ACT/360",
    "A360": "ACT/360",
    "ACT/365F": "ACT/365F",
    "ACT/365 FIXED": "ACT/365F",
    "ACT/ACT ISDA": "ACT/ACT ISDA",
    "ACT/ACT ICMA": "ACT/ACT ICMA",
    "30/360": "30/360 US",
    "30/360 US": "30/360 US",
    "BOND BASIS": "30/360 US",
    "30E/360": "30E/360",
    "EUROBOND BASIS": "30E/360",
    "30E/360 ISDA": "30E/360 ISDA",
}

# Day basis of overnight indices used for compounding in arrears (SPEC 7.3).
RATE_DAY_BASIS = {"ESTR": 360, "SOFR": 360, "SONIA": 365}
