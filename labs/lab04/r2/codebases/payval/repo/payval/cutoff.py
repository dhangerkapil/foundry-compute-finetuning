"""Cut-off times in local market time and the earliest execution date (SPEC 7)."""
from datetime import date, timedelta
from payval.calendars import is_business_day, next_business_day

# SPEC 7.1: internal cut-offs in local market time, before the scheme's own cut-off.
CUTOFFS = {
    "EUR": {"time": "16:00", "zone": "Europe/Berlin"},
    "GBP": {"time": "15:30", "zone": "Europe/London"},
    "USD": {"time": "17:00", "zone": "America/New_York"},
}
DEFAULT_CUTOFF = {"time": "12:00", "zone": "UTC"}

# SPEC 7.2: UTC offsets in minutes. Summer time applies from start (inclusive)
# to end (exclusive); both instants are in UTC.
ZONES = {
    "UTC": {"standard": 0, "summer": 0, "summer_periods": []},
    "Europe/Berlin": {"standard": 60, "summer": 120, "summer_periods": [
        ["2025-03-30T01:00", "2025-10-26T01:00"], ["2026-03-29T01:00", "2026-10-25T01:00"]]},
    "Europe/London": {"standard": 0, "summer": 60, "summer_periods": [
        ["2025-03-30T01:00", "2025-10-26T01:00"], ["2026-03-29T01:00", "2026-10-25T01:00"]]},
    "America/New_York": {"standard": -300, "summer": -240, "summer_periods": [
        ["2025-03-09T07:00", "2025-11-02T06:00"], ["2026-03-08T07:00", "2026-11-01T06:00"]]},
}


def cutoff_rule(currency):
    return CUTOFFS.get(currency, DEFAULT_CUTOFF)


def utc_offset(zone, instant):
    """Offset in minutes in force at a UTC instant written as YYYY-MM-DDTHH:MM."""
    rule = ZONES[zone]
    for start, end in rule["summer_periods"]:
        if start <= instant < end:
            return rule["summer"]
    return rule["standard"]


def clock_minutes(text):
    return int(text[:2]) * 60 + int(text[3:5])


def to_local(zone, instant):
    """SPEC 7.3: the local wall-clock time of a UTC instant, same text format."""
    day = date.fromisoformat(instant[:10])
    minutes = clock_minutes(instant[11:16]) + utc_offset(zone, instant)
    shift, minutes = divmod(minutes, 1440)
    day = day + timedelta(days=shift)
    return day.isoformat() + "T" + str(minutes // 60).zfill(2) + ":" + str(minutes % 60).zfill(2)


def local_receipt(currency, received_utc):
    return to_local(cutoff_rule(currency)["zone"], received_utc)


def earliest_execution(currency, received_utc, names):
    """SPEC 7.4: the first local business day on which the payment can still execute."""
    local = local_receipt(currency, received_utc)
    day = date.fromisoformat(local[:10])
    if not is_business_day(day, names):
        return next_business_day(day, names)
    if clock_minutes(local[11:16]) >= clock_minutes(cutoff_rule(currency)["time"]):
        return next_business_day(day, names)
    return day
