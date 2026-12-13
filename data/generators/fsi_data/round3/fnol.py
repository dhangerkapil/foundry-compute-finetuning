"""Round-3 FNOL packets (b-extract fnol), per the round-3 build specification (not published) section 4.

A packet holds 2 to 4 documents in date order: the first notice (call note,
web form, voicemail transcript, broker email or faxed loss notice), then some
of: the insurer's claim acknowledgement, a follow-up email from the insured, a
photo index, a repair or contractor estimate and a police incident summary.

Gold follows data/prompts/round3/b-extract.fnol.system.txt: the insured's
explicit correction wins, a later estimate replaces an earlier one, and the
police document wins over a number repeated elsewhere. Every other restated
value agrees with the first statement, so the only conflicts are the ones the
consistency list reports. Perils, cues and estimate ranges come from the
round-1 pack (fsi_data.packs.b_extract), so plausibility rules stay the same.
"""
from __future__ import annotations

import datetime as _dt
import random
import re

from .. import UNKNOWN
from .. import common
from ..packs import b_extract as r1
from .packet import Doc, assemble, scanned, forwarded, split_documents, sv, appears

PACK, SUBTASK = "b-extract", "fnol"
LAYOUTS = ("call_note", "web_form", "voicemail", "broker_email", "fax")
US_STYLES = ("iso", "us", "long")
FIELDS = ("policy_number", "claim_number", "insured_name", "date_of_loss", "time_of_loss", "loss_location",
          "loss_description", "police_report_number", "injuries", "estimated_amount", "contact_phone")
INJURY = {"yes": ["Driver reports minor neck pain", "Passenger taken to urgent care"],
          "no": ["No injuries", "Nobody was hurt", "No one was injured"]}
CLAIM_RX = re.compile(r"\b(?:CLM-\d{4}-\d{6}|\d{2}-[A-Z]{2}-\d{7}|C\d{9})\b")
POLICE_RX = re.compile(r"\b(?:PD|SO|RPT)-\d{6}\b")
AMOUNT_RX = re.compile(r"(?:\$|USD ?)(\d{1,3}(?:,\d{3})*(?:\.\d{2})?|\d+(?:\.\d{2})?)")

HOME_LINES = ["Advised to take photos before any clean-up and to keep receipts.",
              "Advised to make temporary repairs to prevent further damage.",
              "Explained that a field adjuster may inspect the property.",
              "Caller asked whether temporary accommodation is covered; explained it depends on the policy.",
              "Mitigation vendor offered; caller will use their own contractor.",
              "Caller says the home is still habitable.",
              "Caller asked about the deductible; read the amount from the declarations page."]
AUTO_LINES = ["Vehicle is drivable.", "Vehicle was towed to a repair shop chosen by the caller.",
              "Rental coverage discussed; caller will confirm if a rental is needed.",
              "Advised not to authorise repairs before the estimate is reviewed.",
              "Caller asked about the deductible; read the amount from the declarations page.",
              "Explained that photos of all four sides of the vehicle help the appraiser."]
GENERIC_LINES = ["Caller verified identity with date of birth and ZIP code on file.",
                 "Explained the claim process and next steps.",
                 "Caller was calm and cooperative.",
                 "Caller prefers contact by phone rather than email.",
                 "Sent the photo upload link by text message.",
                 "Reminded caller that the claim is subject to policy terms and conditions."]
# How the loss was found. A "found it later" line only fits when the time of loss is unknown.
DISCOVERY_LATE = ["{S} noticed the damage when {s} came home from work.",
                  "{S} found it on waking up and going downstairs.",
                  "{S} had been away for a few days and found it on {p} return.",
                  "A neighbor called {o} about it while {s} {were} out."]
ACCIDENT_LATE = ["{S} {were} out at the time; one of the children told {o} about it later.",
                 "{S} found it on getting home; a family member had knocked it over and owned up."]
DISCOVERY_NOW = ["{S} heard it happen and went to look straight away.",
                 "{S} {were} at home when it happened.",
                 "{S} {were} in the next room and heard the noise.",
                 "{S} saw it happen and reported it within the hour.",
                 "{S} {were} home with the family at the time and checked on everyone first.",
                 "{S} {were} just getting ready for bed when it happened.",
                 "{S} came straight out when {s} heard it."]
# Renters risk line (review round 16, reviewer V: one stock sentence in three of ten items)
RENTERS_LINES = ["Rented {home}; renters policy covers contents only.",
                 "Insured rents the {home}; the landlord insures the building. Contents and loss of use only.",
                 "Tenant in a {home}. Building is the landlord's; this policy covers personal property.",
                 "Renter ({home}). Explained the building damage goes to the landlord's insurer.",
                 "Lives in a rented {home}; told the landlord the same day.",
                 "Renters policy, {home}. Landlord has been told and is arranging the building side."]
NARRATIVE_HOME = {
    "water": ["{S} {have} moved valuables out of the affected room.",
              "{S} {do} not know yet how much of the contents is damaged.",
              "{MITIGATE}",
              "{S} would like someone to look at it before any repairs start."],
    "fire": ["{S} {are} staying with family until the smell clears.",
             "{S} {do} not know yet how much of the contents is damaged.",
             "The fire department was called and has left.",
             "{S} would like someone to look at it before any cleaning starts."],
    "crime": ["{S} {are} making a list of what is missing.",
              "{S} {have} had the locks changed as a precaution.",
              "{S} would like someone to look at it before anything is repaired."],
    "structure": ["{S} {have} kept everyone out of the damaged area.",
                  "{S} {do} not know yet how much of the contents is damaged.",
                  "{S} would like someone to look at it before any repairs start."]}
NARRATIVE_AUTO_PARKED = ["The vehicle was parked when it happened.",
                         "{S} would like to use {p} usual repair shop if possible.",
                         "{S} {have} photos of the damage on {p} phone."]
NARRATIVE_AUTO = ["{S} {were} alone in the vehicle.", "A family member was driving at the time.",
                  "{S} {have} dashcam footage and can send it.",
                  "{S} {are} not sure whether the frame is damaged.",
                  "{S} would like to use {p} usual repair shop if possible."]
VOICE = {"they": dict(S="They", s="they", o="them", p="their", were="were", have="have", do="do", are="are"),
         "we": dict(S="We", s="we", o="us", p="our", were="were", have="have", do="do", are="are"),
         "i": dict(S="I", s="I", o="me", p="my", were="was", have="have", do="do", are="am"),
         "insured": dict(S="The insured", s="the insured", o="the insured", p="their", were="was", have="has",
                         do="does", are="is")}


def _say(templates: list[str], voice: str) -> str:
    return " ".join(t.format(**VOICE[voice]) for t in templates)


# What a caller did to stop the damage, by the kind of water loss: nobody shuts the
# water off for wind-driven rain or a roof leak (review round 13, b-extract-r3train-1151).
MITIGATE = {
    "plumbing": "{S} {have} turned off the water and electricity to that part of the house as a precaution.",
    "flood": "{S} {have} turned off the electricity at the main panel as a precaution.",
    "door_rain": "{S} {have} wedged the door shut and put towels down.",
    "window_rain": "{S} {have} taped plastic sheeting over the broken window.",
    "skylight": "{S} {have} put a tarp over the skylight and buckets under the drip.",
    "rain": "{S} {have} put buckets under the drips and moved the furniture away.",
}
_PLUMBING = {"PRL-WTR-01", "PRL-WTR-02", "PRL-WTR-06", "PRL-WTH-08"}
_RAIN = {"PRL-WTH-07", "PRL-WTH-09", "PRL-WTR-03"}


def _scope(code: str, phrase: str) -> str:
    """The part of the home wind-driven rain reached, read from the loss description."""
    low = phrase.lower()
    if code == "PRL-WTH-09":
        for word, key in (("door", "door_rain"), ("skylight", "skylight"), ("window", "window_rain")):
            if word in low:
                return key
    return ""


def _mitigation(code: str, phrase: str) -> str:
    scope = _scope(code, phrase)
    if scope:
        return MITIGATE[scope]
    if code in _PLUMBING:
        return MITIGATE["plumbing"]
    if code in _RAIN:
        return MITIGATE["rain"]
    return MITIGATE["flood"]


HOME_EST_LINES = ["Emergency water extraction", "Drywall removal and replacement", "Insulation replacement",
                  "Paint walls and ceiling", "Flooring removal and replacement", "Roof shingle repair",
                  "Debris removal and haul-away", "Contents cleaning", "Dehumidifier rental (3 days)",
                  "Gutter and downspout replacement", "Window glass replacement", "Electrical inspection",
                  "Fence panel replacement", "Smoke and odor treatment"]
AUTO_EST_LINES = ["Front bumper cover repair", "Rear bumper cover replace", "Refinish labor",
                  "Body labor", "Paint and materials", "Headlamp assembly", "Windshield replace",
                  "Wheel alignment", "Quarter panel repair", "Door shell repair", "Sensor recalibration",
                  "Hazardous waste disposal"]
OTHER_LOSSES = {"auto": ["a broken windshield", "a minor fender-bender", "a stolen catalytic converter",
                         "hail damage to the hood"],
                "home": ["a burst pipe", "hail damage to the roof", "a stolen bike", "a kitchen fire"]}
OFFENSE = {"crime": ["Burglary", "Theft", "Theft from vehicle", "Vandalism", "Criminal mischief"],
           "collision": ["Traffic collision", "Motor vehicle crash, property damage", "Hit and run"]}


# Repair trades per peril. Each line: (item, unit, qty range, unit price range in USD).
# A peril with no trade gets no repair or contractor estimate document (a theft
# of contents or a total-loss vehicle is valued, not repaired).
_WATER = [("Water extraction", "SF", (150, 900), (0.9, 1.6)), ("Dehumidifier rental", "day", (3, 5), (65, 95)),
          ("Air mover rental", "day", (6, 18), (28, 40)), ("Antimicrobial application", "SF", (150, 900), (0.3, 0.6)),
          ("Drywall flood cut 2 ft and replace", "LF", (20, 140), (9, 16)),
          ("Baseboard remove and replace", "LF", (20, 140), (5, 9)),
          ("Carpet pad remove and dispose", "SF", (100, 600), (0.5, 0.9)),
          ("Paint walls, two coats", "SF", (200, 1200), (0.9, 1.5)),
          ("Contents pack-out and storage", "hour", (4, 16), (55, 75))]
_TRADES = {
    "water": ("Water Restoration", _WATER),
    "pipe": ("Plumbing and Water Restoration", [("Emergency plumber call-out", "each", (1, 1), (180, 350)),
                                               ("Pipe section repair", "each", (1, 3), (220, 650))] + _WATER),
    "sump": ("Basement Waterproofing", [("Sump pump replace with check valve", "each", (1, 1), (650, 1400)),
                                        ("Battery backup pump", "each", (1, 1), (450, 900))] + _WATER),
    "sewer": ("Water Restoration", [("Category 3 sewage cleanup", "SF", (100, 600), (3.5, 6.5)),
                                    ("Drain line camera and clear", "each", (1, 1), (250, 600))] + _WATER),
    "seep": ("Foundation and Waterproofing", [("Foundation crack injection", "LF", (6, 40), (45, 90)),
                                              ("Interior drain tile", "LF", (20, 120), (55, 95)),
                                              ("Sump pit and pump install", "each", (1, 1), (1200, 2400))] + _WATER[:6]),
    "roof": ("Roofing and Exteriors", [("Tear off and replace shingles", "SQ", (4, 32), (380, 620)),
                                       ("Synthetic underlayment", "SQ", (4, 32), (35, 60)),
                                       ("Drip edge", "LF", (60, 240), (3, 5)), ("Step flashing", "LF", (10, 60), (8, 14)),
                                       ("Ridge cap", "LF", (20, 80), (6, 10)), ("Gutter replace", "LF", (40, 180), (8, 14)),
                                       ("Dumpster and haul-away", "each", (1, 1), (450, 750))]),
    "roof_int": ("Roofing and Restoration", [("Roof repair, shingles and flashing", "SQ", (1, 6), (420, 700)),
                                             ("Ceiling drywall replace", "SF", (40, 300), (3.5, 6)),
                                             ("Insulation replace", "SF", (40, 300), (1.2, 2.2)),
                                             ("Paint ceiling", "SF", (60, 400), (0.9, 1.5)),
                                             ("Dehumidifier rental", "day", (3, 5), (65, 95))]),
    "door_rain": ("Water Restoration and Carpentry", [("Exterior door slab replace", "each", (1, 1), (450, 1100)),
                                                      ("Door frame and weatherstrip repair", "each", (1, 1), (180, 420)),
                                                      ("Water extraction", "SF", (80, 400), (0.9, 1.6)),
                                                      ("Carpet and pad remove and replace", "SF", (80, 400), (3.5, 6.5)),
                                                      ("Dehumidifier rental", "day", (3, 5), (65, 95)),
                                                      ("Air mover rental", "day", (4, 12), (28, 40)),
                                                      ("Baseboard remove and replace", "LF", (12, 60), (5, 9))]),
    "window_rain": ("Glass and Water Restoration", [("Window glass replace", "each", (1, 2), (250, 700)),
                                                    ("Window sill and trim repair", "each", (1, 2), (120, 300)),
                                                    ("Water extraction", "SF", (60, 300), (0.9, 1.6)),
                                                    ("Drywall replace below window", "SF", (16, 64), (3.5, 6)),
                                                    ("Carpet and pad remove and replace", "SF", (60, 300), (3.5, 6.5)),
                                                    ("Dehumidifier rental", "day", (3, 5), (65, 95)),
                                                    ("Paint walls, two coats", "SF", (60, 300), (0.9, 1.5))]),
    "skylight": ("Roofing and Restoration", [("Skylight replace", "each", (1, 1), (700, 1800)),
                                             ("Roof repair around skylight", "SQ", (1, 2), (420, 700)),
                                             ("Ceiling drywall replace", "SF", (20, 120), (3.5, 6)),
                                             ("Paint ceiling", "SF", (20, 160), (0.9, 1.5)),
                                             ("Debris removal", "hour", (1, 4), (60, 85))]),
    "collapse": ("General Contractors", [("Shoring, temporary", "each", (1, 2), (400, 1200)),
                                         ("Structural engineer report", "each", (1, 1), (450, 900)),
                                         ("Joist sistering", "LF", (8, 60), (35, 70)),
                                         ("Subfloor replace", "SF", (32, 240), (4, 7)),
                                         ("Drywall replace", "SF", (40, 300), (3.5, 6)),
                                         ("Paint", "SF", (60, 400), (0.9, 1.5))]),
    "wind": ("Roofing and Exteriors", [("Shingle repair", "SQ", (2, 20), (380, 620)),
                                       ("Siding replace", "SF", (60, 600), (6, 11)),
                                       ("Window glass replace", "each", (1, 4), (250, 700)),
                                       ("Fence panel replace", "each", (1, 6), (140, 260)),
                                       ("Gutter replace", "LF", (20, 120), (8, 14)), ("Debris removal", "hour", (3, 12), (60, 85))]),
    "fire": ("Fire and Smoke Restoration", [("Emergency board-up", "each", (1, 1), (350, 900)),
                                            ("Soot cleaning, walls and ceiling", "SF", (200, 1500), (0.8, 1.6)),
                                            ("Smoke odor treatment, thermal fog", "SF", (200, 1500), (0.3, 0.6)),
                                            ("Contents cleaning", "box", (10, 60), (30, 55)),
                                            ("Drywall replace", "SF", (60, 600), (3.5, 6)),
                                            ("Paint, seal and two coats", "SF", (200, 1500), (1.2, 2)),
                                            ("Electrical repair", "hour", (3, 12), (95, 140))]),
    "kitchen": ("Fire and Smoke Restoration", [("Kitchen cabinets replace", "LF", (6, 24), (180, 380)),
                                               ("Countertop replace", "SF", (15, 50), (45, 90)),
                                               ("Range hood replace", "each", (1, 1), (300, 900)),
                                               ("Soot cleaning, walls and ceiling", "SF", (150, 800), (0.8, 1.6)),
                                               ("Smoke odor treatment, thermal fog", "SF", (150, 800), (0.3, 0.6)),
                                               ("Paint, seal and two coats", "SF", (150, 800), (1.2, 2))]),
    "chimney": ("Chimney and Masonry", [("Chimney liner replace", "LF", (15, 35), (60, 110)),
                                        ("Crown and flue repair", "each", (1, 1), (600, 1800)),
                                        ("Soot cleaning, walls and ceiling", "SF", (100, 600), (0.8, 1.6)),
                                        ("Smoke odor treatment, thermal fog", "SF", (100, 600), (0.3, 0.6))]),
    "electric": ("Electrical Contractors", [("Electrician diagnostic", "each", (1, 1), (150, 300)),
                                            ("Panel breaker replace", "each", (1, 6), (90, 220)),
                                            ("Whole-house surge protector", "each", (1, 1), (350, 700)),
                                            ("Wiring repair", "hour", (2, 10), (95, 140)),
                                            ("HVAC control board replace", "each", (1, 1), (400, 900))]),
    "appliance": ("Appliance and HVAC Service", [("Diagnostic visit", "each", (1, 1), (90, 180)),
                                                 ("Compressor replace", "each", (1, 1), (1200, 2600)),
                                                 ("Control board replace", "each", (1, 1), (300, 800)),
                                                 ("Refrigerant recharge", "lb", (2, 8), (60, 120)),
                                                 ("Labor", "hour", (2, 8), (95, 140))]),
    "foundation": ("Foundation Repair", [("Structural engineer report", "each", (1, 1), (450, 900)),
                                         ("Steel pier install", "each", (4, 16), (1100, 1900)),
                                         ("Crack repair, epoxy injection", "LF", (10, 60), (45, 90)),
                                         ("Door frame adjust", "each", (1, 4), (150, 350)),
                                         ("Drywall crack repair and paint", "SF", (40, 300), (3, 6))]),
    "impact": ("General Contractors", [("Shoring, temporary", "each", (1, 2), (400, 1200)),
                                       ("Wall framing repair", "LF", (8, 30), (60, 120)),
                                       ("Exterior siding or brick repair", "SF", (40, 250), (9, 22)),
                                       ("Garage door replace", "each", (1, 1), (1200, 2800)),
                                       ("Drywall replace", "SF", (40, 300), (3.5, 6)), ("Paint", "SF", (60, 400), (0.9, 1.5))]),
    "tree": ("Tree Service and Roofing", [("Tree removal from structure, crane", "each", (1, 1), (1500, 4500)),
                                          ("Roof decking replace", "SF", (64, 320), (4, 7)),
                                          ("Shingle replace", "SQ", (1, 6), (380, 620)),
                                          ("Gutter replace", "LF", (20, 80), (8, 14)),
                                          ("Debris haul-away", "each", (1, 1), (300, 650))]),
    "body": ("Collision Center", [("Bumper cover repair", "hour", (1, 4), (55, 70)),
                                  ("Bumper cover replace", "each", (1, 1), (350, 900)),
                                  ("Quarter panel repair", "hour", (2, 8), (55, 70)), ("Door shell repair", "hour", (1, 6), (55, 70)),
                                  ("Refinish labor", "hour", (2, 10), (55, 70)), ("Paint and materials", "hour", (2, 10), (38, 48)),
                                  ("Headlamp assembly", "each", (1, 1), (250, 1100)),
                                  ("Sensor recalibration", "each", (1, 1), (180, 450)),
                                  ("Hazardous waste disposal", "each", (1, 1), (5, 15))]),
    "frame": ("Collision Center", [("Frame setup and measure", "each", (1, 1), (250, 450)),
                                   ("Frame straighten", "hour", (3, 12), (65, 85)),
                                   ("Wheel alignment", "each", (1, 1), (120, 180)),
                                   ("Front bumper cover replace", "each", (1, 1), (350, 900)),
                                   ("Hood replace", "each", (1, 1), (450, 1100)), ("Refinish labor", "hour", (3, 12), (55, 70)),
                                   ("Paint and materials", "hour", (3, 12), (38, 48))]),
    "glass": ("Auto Glass", [("Windshield replace", "each", (1, 1), (280, 900)), ("Moulding kit", "each", (1, 1), (35, 90)),
                             ("ADAS camera calibration", "each", (1, 1), (180, 400)),
                             ("Urethane and primer", "each", (1, 1), (25, 45))]),
    "door_glass": ("Auto Glass", [("Door glass replace", "each", (1, 1), (220, 480)),
                                  ("Glass cleanup and vacuum", "each", (1, 1), (40, 90)),
                                  ("Window regulator check", "each", (1, 1), (60, 140))]),
    "scratch": ("Collision Center", [("Refinish door", "each", (1, 4), (300, 550)),
                                     ("Refinish quarter panel", "each", (1, 2), (320, 600)),
                                     ("Blend adjacent panel", "each", (1, 2), (150, 300)),
                                     ("Paint and materials", "hour", (3, 10), (38, 48))]),
    "hail": ("Paintless Dent Repair", [("PDR hood", "each", (1, 1), (300, 900)), ("PDR roof", "each", (1, 1), (450, 1500)),
                                       ("PDR trunk lid", "each", (1, 1), (200, 700)), ("PDR fenders", "each", (1, 2), (150, 450)),
                                       ("R&I headliner", "each", (1, 1), (150, 300))]),
}
_HOME_TRADE = {"WTR-01": "pipe", "WTR-02": "water", "WTR-03": "roof_int", "WTR-04": "sewer", "WTR-05": "sump",
               "WTR-06": "water", "WTH-08": "pipe", "FLD-01": "water", "FLD-02": "water", "FLD-03": "water",
               "FLD-04": "seep", "WTH-01": "wind", "WTH-02": "wind", "WTH-03": "wind", "WTH-04": "roof",
               "WTH-06": "roof_int", "WTH-07": "roof_int", "WTH-09": "roof_int", "WTH-05": "electric",
               "FIR-01": "kitchen", "FIR-02": "fire", "FIR-03": "fire", "FIR-05": "chimney", "FIR-06": "fire",
               "FIR-07": "fire", "FIR-04": "fire", "EQB-01": "appliance", "EQB-02": "electric", "EQB-04": "electric",
               "ERT-01": "foundation", "ERT-02": "foundation", "ERT-03": "foundation", "OTH-01": "impact",
               "OTH-02": "tree", "OTH-03": "collapse"}
_AUTO_TRADE = {"VEH-01": "body", "VEH-02": "body", "VEH-03": "frame", "VEH-04": "body", "VEH-05": "frame",
               "VEH-06": "glass", "VEH-07": "scratch", "VEH-09": "door_glass", "WTH-04": "hail", "OTH-02": "body",
               "WTH-03": "body"}
# Damage that builds up over time: nobody can give a time of loss.
_GRADUAL_CODES = {"PRL-FLD-04", "PRL-WTR-06", "PRL-ERT-02", "PRL-WTH-07"}
# Parts of the building a tenant does not insure.
_BUILDING_RX = re.compile(r"window|roof|siding|shingle|gutter|fence|foundation|chimney|garage door|deck|porch", re.I)
_QUAKE_RX = re.compile(r"earthquake|quake|tremor", re.I)
# Losses usually found after the event (away, overnight, parked): time mostly unknown.
_FOUND_LATER = {"PRL-CRM-01", "PRL-CRM-02", "PRL-CRM-06", "PRL-CRM-07", "PRL-VEH-04", "PRL-VEH-07", "PRL-VEH-08",
                "PRL-VEH-09", "PRL-WTR-01", "PRL-WTR-02", "PRL-WTR-04", "PRL-WTR-05", "PRL-WTH-08", "PRL-EQB-01",
                "PRL-EQB-02", "PRL-EQB-04", "PRL-WTR-03", "PRL-ERT-03", "PRL-OTH-04"}
_DRIVING = {"PRL-VEH-01", "PRL-VEH-02", "PRL-VEH-03", "PRL-VEH-05", "PRL-VEH-06", "PRL-VEH-10"}
_OTHER_PARTY = {"PRL-VEH-01", "PRL-VEH-02"}
_REPORT_TYPE = {"PRL-CRM-01": ["Burglary", "Residential burglary"], "PRL-CRM-02": ["Theft", "Larceny"],
                "PRL-CRM-03": ["Robbery"], "PRL-CRM-06": ["Vandalism", "Criminal mischief"],
                "PRL-VEH-04": ["Hit and run, property damage"],
                "PRL-VEH-07": ["Vandalism to vehicle", "Criminal mischief"],
                "PRL-VEH-08": ["Motor vehicle theft"], "PRL-VEH-09": ["Theft from motor vehicle"],
                "PRL-FIR-04": ["Arson"], "PRL-VEH-01": ["Traffic collision, property damage"],
                "PRL-VEH-02": ["Traffic collision, property damage"],
                "PRL-VEH-03": ["Single-vehicle crash"], "PRL-VEH-05": ["Animal strike, property damage"]}


# Where on the vehicle the damage is, read from the loss description, so the estimate
# and the photos fit it (review round 14, b-extract-r3train-1394: "reversing into a
# bollard" with a front bumper, a hood and frame straightening on the estimate).
_REAR_RX = re.compile(r"revers|backing|from behind|rear-ended|behind not stopping", re.I)
_SIDE_RX = re.compile(r"t-boned|sideswipe|my door|dented door|one side|wing mirror", re.I)
_ZONE_SWAP = {"rear": {"Front bumper cover replace": "Rear bumper cover replace", "Hood replace": "Trunk lid replace",
                       "Headlamp assembly": "Tail lamp assembly", "Bumper cover repair": "Rear bumper cover repair",
                       "Bumper cover replace": "Rear bumper cover replace"},
              "front": {"Bumper cover repair": "Front bumper cover repair",
                        "Bumper cover replace": "Front bumper cover replace"}}


def _zone(phrase: str) -> str:
    return "rear" if _REAR_RX.search(phrase) else "side" if _SIDE_RX.search(phrase) else "front"


# Smoke without fire is a cleaning job, not a rebuild (review round 14,
# b-extract-r3train-2248: "a smoke smell in all the clothes" with board-up and drywall).
_SMOKE = ("Fire and Smoke Restoration", [("Contents cleaning", "box", (10, 60), (30, 55)),
                                         ("Garment and soft goods cleaning", "lb", (40, 300), (2.5, 4.5)),
                                         ("Smoke odor treatment, hydroxyl generator", "day", (2, 5), (95, 160)),
                                         ("Soot cleaning, walls and ceiling", "SF", (200, 1500), (0.8, 1.6)),
                                         ("HVAC duct cleaning", "each", (1, 1), (350, 900)),
                                         ("Seal and paint, one coat", "SF", (200, 1200), (0.7, 1.2))])
_CONTENTS_ONLY_RX = re.compile(r"clothes|stock", re.I)


# Home estimate lines follow the damaged item and the roof type the caller names (review
# round 19, reviewer AF: an awning loss priced as roof shingles and a fence; a snow-sagged
# flat roof priced with shingles and no structural line). Shingles only on a pitched
# shingle roof; a flat roof gets membrane lines; snow sagging gets a structural line.
_ENGINEER = ("Structural engineer inspection", "each", (1, 1), (450, 900))
_DEBRIS = ("Debris removal", "hour", (1, 4), (60, 85))
_CEILING = [("Ceiling drywall replace", "SF", (40, 300), (3.5, 6)), ("Paint ceiling", "SF", (60, 400), (0.9, 1.5))]
_SHINGLE_ROOF = [("Shingle repair", "SQ", (2, 20), (380, 620)), ("Synthetic underlayment", "SQ", (2, 20), (35, 60)),
                 ("Ridge cap", "LF", (20, 80), (6, 10)), ("Drip edge", "LF", (60, 240), (3, 5)), _DEBRIS]
_FLAT_ROOF = [("Modified bitumen membrane replace", "SQ", (2, 12), (550, 900)),
              ("Membrane seam and flashing repair", "LF", (10, 80), (12, 22)),
              ("Roof drain and flashing repair", "each", (1, 2), (180, 450)),
              ("Roof insulation board replace", "SQ", (2, 12), (120, 220))]
_ROOFS = {"wind", "roof", "roof_int"}
# A collapse estimate prices the member that gave way, under shoring (review round 22,
# b-extract-r3val-0059: a termite beam collapse priced with no beam, framing or shoring line).
_SHORING = ("Shoring, temporary", "each", (1, 2), (400, 1200))
_ENG_REPORT = ("Structural engineer report", "each", (1, 1), (450, 900))
_COLLAPSE_BEAM = [_SHORING, _ENG_REPORT, ("Damaged framing remove and dispose", "hour", (4, 12), (60, 85)),
                  ("Beam replace, LVL", "LF", (8, 24), (85, 160)), ("Joist sistering", "LF", (8, 60), (35, 70)),
                  ("Drywall replace", "SF", (40, 300), (3.5, 6)), ("Paint", "SF", (60, 400), (0.9, 1.5))]
_COLLAPSE_JOIST = [_SHORING, _ENG_REPORT, ("Rotted joist remove and dispose", "hour", (3, 10), (60, 85)),
                   ("Floor joist replace", "LF", (24, 160), (18, 34)), ("Subfloor replace", "SF", (32, 240), (4, 7)),
                   ("Floor covering replace", "SF", (32, 240), (5, 11))]
_COLLAPSE_BALCONY = [_SHORING, _ENG_REPORT, ("Balcony ledger board and flashing replace", "LF", (8, 24), (45, 90)),
                     ("Balcony joists replace", "LF", (40, 160), (18, 35)),
                     ("Balcony decking replace", "SF", (40, 160), (14, 28)),
                     ("Guardrail replace", "LF", (8, 30), (55, 110)), _DEBRIS]
_COLLAPSE_CEILING = [_DEBRIS, _ENG_REPORT, ("Ceiling joist repair, sistered", "LF", (8, 40), (35, 70)),
                     ("Ceiling drywall replace", "SF", (40, 300), (3.5, 6)),
                     ("Insulation replace", "SF", (40, 300), (1.2, 2.2)),
                     ("Paint ceiling", "SF", (60, 400), (0.9, 1.5))]
# (phrase pattern, the trades it applies to, the lines)
_PHRASE_POOLS = [
    (re.compile(r"beam", re.I), {"collapse"}, _COLLAPSE_BEAM),
    (re.compile(r"joist", re.I), {"collapse"}, _COLLAPSE_JOIST),
    (re.compile(r"balcony", re.I), {"collapse"}, _COLLAPSE_BALCONY),
    (re.compile(r"ceiling", re.I), {"collapse"}, _COLLAPSE_CEILING),
    (re.compile(r"flat roof.*(sag|snow)|(sag|snow).*flat roof", re.I), _ROOFS,
     _FLAT_ROOF + [_ENGINEER, ("Rafter sistering", "LF", (8, 60), (35, 70))] + _CEILING),
    (re.compile(r"flat roof", re.I), _ROOFS, _FLAT_ROOF + _CEILING),
    (re.compile(r"awning", re.I), {"wind", "impact"}, [("Awning frame repair", "each", (1, 1), (450, 1400)),
                                   ("Awning fabric replace", "SF", (40, 160), (9, 16)),
                                   ("Wall bracket and fascia repair", "LF", (6, 30), (14, 26)), _DEBRIS]),
    (re.compile(r"canopy", re.I), {"wind", "impact"}, [("Canopy frame repair", "each", (1, 1), (900, 2800)),
                                   ("Canopy roof panel replace", "SF", (60, 300), (6, 12)),
                                   ("Post and footing repair", "each", (1, 3), (250, 600)), _DEBRIS]),
    (re.compile(r"carport", re.I), _ROOFS, [("Carport frame replace", "each", (1, 1), (1800, 4500)),
                                    ("Carport roof panels replace", "SF", (120, 400), (4, 8)),
                                    ("Debris haul-away", "each", (1, 1), (300, 650))]),
    (re.compile(r"truss", re.I), _ROOFS, [_ENGINEER, ("Truss repair, sistered", "each", (1, 4), (450, 1200)),
                                  ("Gutter replace", "LF", (20, 120), (8, 14))] + _CEILING),
    (re.compile(r"caving in|roof off|taking the roof|roof gone", re.I), _ROOFS,
     [_ENGINEER, ("Roof decking replace", "SF", (64, 640), (4, 7)), ("Shingle replace", "SQ", (2, 20), (380, 620)),
      ("Synthetic underlayment", "SQ", (2, 20), (35, 60))] + _CEILING),
    (re.compile(r"metal roof", re.I), _ROOFS, [("Metal roof panel replace", "SQ", (2, 20), (450, 850)),
                                       ("Metal ridge cap", "LF", (20, 80), (9, 16)),
                                       ("Synthetic underlayment", "SQ", (2, 20), (35, 60)),
                                       ("Dumpster and haul-away", "each", (1, 1), (450, 750))]),
    (re.compile(r"fence", re.I), {"wind"}, [("Fence panel replace", "each", (2, 10), (140, 260)),
                                  ("Fence post replace, set in concrete", "each", (1, 6), (90, 180)),
                                  ("Gate rehang", "each", (1, 1), (120, 260)), _DEBRIS]),
    (re.compile(r"siding", re.I), {"wind"}, [("Siding replace", "SF", (60, 600), (6, 11)), ("House wrap", "SF", (60, 600), (0.4, 0.8)),
                                   ("J-channel and trim", "LF", (20, 120), (4, 8)), _DEBRIS]),
    (re.compile(r"windows", re.I), {"wind"}, [("Window glass replace", "each", (1, 4), (250, 700)),
                                    ("Window sill and trim repair", "each", (1, 3), (120, 300)),
                                    ("Emergency board-up", "each", (1, 1), (350, 900)), _DEBRIS]),
    (re.compile(r"skylight", re.I), {"roof"}, [("Skylight replace", "each", (1, 2), (700, 1800)),
                                     ("Roof repair around skylight", "SQ", (1, 2), (420, 700)), _DEBRIS]),
    (re.compile(r"shingles|roof covering", re.I), {"wind", "roof"}, _SHINGLE_ROOF),
]
_PHRASE_POOL_IDS = {id(lines) for _, _, lines in _PHRASE_POOLS}
# Lines an estimate always carries when its pool has them.
_ALWAYS_LINES = {"Structural engineer inspection", "Awning frame repair", "Canopy frame repair",
                 "Modified bitumen membrane replace", "Carport frame replace", "Fence panel replace",
                 "Metal roof panel replace", "Siding replace", "Window glass replace"}
# Lines one pool always carries (names other pools share, so not in _ALWAYS_LINES).
_POOL_ALWAYS = {id(_COLLAPSE_BEAM): {"Shoring, temporary", "Beam replace, LVL", "Drywall replace"},
                id(_COLLAPSE_JOIST): {"Shoring, temporary", "Floor joist replace", "Subfloor replace"},
                id(_COLLAPSE_BALCONY): {"Shoring, temporary", "Balcony ledger board and flashing replace",
                                        "Balcony joists replace", "Balcony decking replace"},
                id(_COLLAPSE_CEILING): {"Ceiling joist repair, sistered", "Ceiling drywall replace"}}
# Sales tax on a repair estimate: the combined state and typical local rate where the
# risk is (approximate 2026 rates for the states the generator uses). Some contractors
# quote tax-inclusive, so a share of estimates carry no tax line.
_SALES_TAX = {"AZ": 0.084, "CO": 0.0775, "GA": 0.07, "IL": 0.0825, "MN": 0.07875, "NC": 0.0725,
              "OH": 0.0725, "PA": 0.06, "TX": 0.0825, "WA": 0.101}


def _home_pool(key: str, phrase: str, pool: list) -> list:
    """The lines that fit the damaged item; water, fire and other jobs keep their own pools."""
    for rx, keys, lines in _PHRASE_POOLS:
        if key in keys and rx.search(phrase):
            return lines
    return pool


def _trade(code: str, auto: bool, lob_code: str, phrase: str = ""):
    if lob_code == "LOB-RN":  # a renter insures contents, not the building
        return None
    if code == "PRL-FIR-06":
        if _CONTENTS_ONLY_RX.search(phrase):
            return (_SMOKE[0], _SMOKE[1][:3])
        return _SMOKE
    key = (_AUTO_TRADE if auto else _HOME_TRADE).get(code[4:])
    if key and not auto:
        key = _scope(code, phrase) or key
    if not key:
        return None
    name, pool = _TRADES[key]
    if not auto:
        pool = _home_pool(key, phrase, pool)
    if auto and key in ("body", "frame"):
        zone = _zone(phrase)
        if zone == "rear":  # a low-speed rear hit is body work, not a frame pull
            pool = [x for x in pool if not x[0].startswith("Frame") and x[0] != "Wheel alignment"]
        elif zone == "side":
            pool = [x for x in pool if "umper" not in x[0] and x[0] not in ("Headlamp assembly", "Hood replace")]
        pool = [(_ZONE_SWAP.get(zone, {}).get(x[0], x[0]), *x[1:]) for x in pool]
    return name, pool


# Areas that follow another line on the same estimate: the ceiling painted is at least
# the ceiling replaced (review round 13 saw 88 SF painted after 174 SF replaced).
_LINKED_QTY = {"Insulation replace": ("Ceiling drywall replace", 1.0, 1.0),
               "Paint ceiling": ("Ceiling drywall replace", 1.0, 1.5),
               "Paint, seal and two coats": ("Drywall replace", 1.0, 1.6),
               "Paint": ("Drywall replace", 1.0, 1.5),
               "Smoke odor treatment, thermal fog": ("Soot cleaning, walls and ceiling", 1.0, 1.0),
               "Antimicrobial application": ("Water extraction", 0.8, 1.0),
               "Carpet pad remove and dispose": ("Water extraction", 0.6, 1.0),
               "Carpet and pad remove and replace": ("Water extraction", 0.8, 1.0),
               "Paint walls, two coats": ("Drywall replace below window", 1.5, 3.0)}


# Roof coverings and the layers under them: the same number of squares (review round 19).
_COVERS_ROOF = ("Tear off and replace shingles", "Shingle repair", "Shingle replace", "Metal roof panel replace",
                "Modified bitumen membrane replace")
_UNDER_ROOF = {"Synthetic underlayment", "Roof insulation board replace"}


def _photo_captions(code: str, group: str, trade_key: str, phrase: str) -> list[str]:
    """Photo captions that show the damage the caller described."""
    scope = _scope(code, phrase)
    if scope == "door_rain":
        return ["Front door", "Door frame", "Wet carpet", "Floor", "Moisture meter reading", "Close-up of damage",
                "Wider view"]
    if scope == "window_rain":
        return ["Broken window", "Window frame", "Wet carpet", "Wall below window", "Moisture meter reading",
                "Wider view"]
    if scope == "skylight":
        return ["Skylight", "Branch on roof", "Ceiling", "Affected room", "Close-up of damage", "Wider view"]
    if group == "water":
        if trade_key == "roof_int":
            return ["Ceiling stain", "Ceiling", "Attic", "Roof", "Affected room", "Close-up of damage", "Wider view"]
        caps = ["Affected room", "Floor", "Wall base", "Close-up of damage", "Damaged items",
                "Moisture meter reading", "Wider view"]
        if "ceiling" in phrase.lower():
            caps.append("Ceiling")
        return caps
    if code == "PRL-FIR-06":
        return ["Closet", "Clothes", "Soft furnishings", "Close-up of residue", "Affected room", "Wider view"]
    if code == "PRL-FIR-03":
        return ["Exterior front", "Roof", "Burned fence line", "Close-up of damage", "Damaged items", "Wider view"]
    low = phrase.lower()
    if group == "structure" and "window" not in low:  # what failed (review round 22, b-extract-r3val-0059)
        if code == "PRL-OTH-04":  # accidental damage to an item, not the building
            return ["Damaged item", "Close-up of damage", "Model and serial plate", "Wider view"]
        if "chimney" in low:
            return ["Chimney", "Fallen bricks", "Roof", "Exterior front", "Close-up of damage", "Wider view"]
        if "sinkhole" in low or "hole appearing" in low or "ground collapse" in low:
            return ["Sinkhole", "Driveway" if "driveway" in low else "Foundation", "Exterior front",
                    "Close-up of damage", "Wider view"]
        if trade_key == "tree":
            hit = "Shed" if "shed" in low else "Garage" if "garage" in low else "Roof"
            return ["Fallen pole" if "pole" in low else "Fallen tree", hit, "Debris", "Exterior front",
                    "Close-up of damage", "Wider view"]
        if trade_key == "collapse":
            for word, caps in (("beam", ["Collapsed beam", "Sagging ceiling", "Damaged wood", "Affected room"]),
                               ("joist", ["Sagging floor", "Floor joists from below", "Rotted wood", "Affected room"]),
                               ("balcony", ["Collapsed balcony", "Ledger board", "Debris below", "Exterior rear"]),
                               ("ceiling", ["Collapsed ceiling", "Debris on floor", "Ceiling framing",
                                            "Affected room"])):
                if word in low:
                    return caps + ["Close-up of damage", "Wider view"]
        extra = {"impact": ["Damaged wall", "Garage door", "Tire marks", "Exterior front"],
                 "foundation": ["Foundation crack", "Wall cracks", "Door frame", "Exterior front"],
                 "appliance": ["Appliance", "Model and serial plate", "Affected room"],
                 "electric": ["Oven control panel" if "oven" in low else "Electrical panel", "Damaged equipment",
                              "Affected room"]}.get(trade_key)
        if extra:
            return extra + ["Close-up of damage", "Wider view"]
    kitchen = code == "PRL-FIR-01" or "kitchen" in low
    return {"fire": ["Kitchen" if kitchen else "Room of origin", "Ceiling soot", "Close-up of damage", "Damaged items",
                     "Hallway", "Wider view"],
            "crime": ["Entry point", "Door frame", "Empty shelf", "Close-up of damage", "Wider view"],
            "structure": (["Broken window", "Window frame", "Glass on the floor", "Exterior front",
                           "Close-up of damage", "Wider view"] if "window" in phrase.lower() else
                          ["Exterior front", "Close-up of damage", "Roof", "Back yard", "Damaged items",
                           "Wider view"])}[group]


def _group(code: str, auto: bool) -> str:
    if auto:
        return "auto_drive" if code in _DRIVING else "auto_parked"
    fam = code[4:7]
    if fam in ("WTR", "FLD") or code in ("PRL-WTH-07", "PRL-WTH-08", "PRL-WTH-09"):
        return "water"
    if fam == "FIR" or code == "PRL-WTH-05":
        return "fire"
    if fam == "CRM":
        return "crime"
    return "structure"


def _ds(rng, d: _dt.date) -> str:
    return common.fmt_date(d, rng.choice(US_STYLES))


def _time_forms(hhmm: str) -> list[str]:
    h, m = (int(x) for x in hhmm.split(":"))
    h12, ap = h % 12 or 12, "AM" if h < 12 else "PM"
    return [f"{h:02d}:{m:02d}", f"{h12}:{m:02d} {ap}", f"{h12}:{m:02d}{ap.lower()}", f"{h12}:{m:02d} {ap.lower()}",
            f"{h12}:{m:02d}{ap}"]


def _amounts(text: str) -> list[float]:
    return [float(a.replace(",", "")) for a in AMOUNT_RX.findall(text)]


def _round_est(v: float) -> float:
    return float(round(v, -2) if v < 10000 else round(v, -3)) or 100.0


def _claim_no(rng, line: str, year: int = 2026) -> str:
    k = rng.randint(0, 2)
    if k == 0:
        return f"CLM-{year}-{rng.randint(1, 999999):06d}"
    if k == 1:
        return f"{year % 100:02d}-{line}-{rng.randint(1000000, 9999999)}"
    return f"C{year % 100:02d}{rng.randint(1000000, 9999999)}"


def _police_no(rng) -> str:
    return f"{rng.choice(['PD', 'SO', 'RPT'])}-{rng.randint(100000, 999999)}"


def _transpose(rng, ref: str) -> str:
    pre, digits = ref.split("-")
    for _ in range(20):
        i = rng.randint(0, len(digits) - 2)
        if digits[i] != digits[i + 1]:
            return f"{pre}-{digits[:i]}{digits[i + 1]}{digits[i]}{digits[i + 2:]}"
    return f"{pre}-{digits[:-1]}{(int(digits[-1]) + 1) % 10}"


def _new_person(rng, names: set[str]) -> dict:
    """A person whose first and last names no one else in the file has (review round 22:
    a mortgagee named after the insured, an insured thanking an adjuster of the same name)."""
    for _ in range(50):
        q = common.person(rng)
        if q["first"] not in names and q["last"] not in names:
            break
    names.update((q["first"], q["last"]))
    return q


def _other_phone(rng, state: str, avoid: set[str]) -> str:
    for _ in range(100):
        p = r1._phone(rng, state)
        if p not in avoid:
            avoid.add(p)
            return p
    raise RuntimeError("no free phone number")


def generate(rng: random.Random) -> dict:
    lob, peril, auto, _real = r1._pick_fnol_codes(rng)
    code = peril["code"]
    family = "-".join(code.split("-")[:2])
    crime, collision = code in r1._CRIME_PERILS, code in r1._COLLISION_PERILS
    p = common.person(rng)
    names = {p["first"], p["last"]}  # nobody else in the file shares the insured's names
    a = common.us_address(rng)
    for _ in range(60):
        if a["state"] in r1._PERIL_STATES.get(code, {a["state"]}):
            break
        a = common.us_address(rng)
    cues = r1._fnol_cues(peril, lob["code"]) or r1._cues(peril)
    phrase = rng.choice(cues)
    if lob["code"] == "LOB-RN" and _BUILDING_RX.search(phrase):
        # A tenant claims contents; the windows and roof are the landlord's building (review
        # round 17, b-extract-r3train-0969: a renter claiming earthquake-broken windows).
        contents = [c for c in cues if not _BUILDING_RX.search(c)]
        if contents:
            phrase = rng.choice(contents)
        else:  # every cue names the building: the tenant claims what it damaged inside
            phrase += rng.choice(["; my belongings inside were damaged", "; my furniture and belongings were damaged",
                                  "; it damaged my things inside"])
    street = bool(r1._STREET_CUE_RX.search(phrase))
    if street:
        s1, s2 = rng.sample(common.STREETS, 2)
        loc = f"{s1} and {s2}, {a['city']}, {a['state']}"
    else:
        loc = f"{a['line1']}, {a['city']}, {a['state']} {a['zip']}"
    pol = f"{'PA' if auto else 'HO'}-{rng.randint(1000000, 9999999)}"
    d_loss = common.date_between(rng)
    for _ in range(60):
        if d_loss.month in r1._season(code):
            break
        d_loss = common.date_between(rng)
    gradual = bool(r1._GRADUAL_CUE_RX.search(phrase)) or code in _GRADUAL_CODES
    found_later = code in _FOUND_LATER
    group = _group(code, auto)
    trade = _trade(code, auto, lob["code"], phrase)
    h = rng.choice([21, 22, 23, 0, 1, 2, 3, 4, 5]) if r1._NIGHT_CUE_RX.search(phrase) else rng.randint(0, 23)
    m = rng.choice(range(0, 60, 5))
    unknown_time = gradual or rng.random() < (0.6 if found_later else 0.12)
    time_gold = UNKNOWN if unknown_time else f"{h:02d}:{m:02d}"
    phone = r1._phone(rng, a["state"])
    phones = {phone}
    injuries = rng.choice(["yes", "no", "no"]) if collision else "no"
    if rng.random() < 0.15:
        injuries = UNKNOWN
    p_police = 0.8 if crime else 0.5 if collision else 0.0
    police = _police_no(rng) if rng.random() < p_police else None
    lo, hi = r1._est_range(code, auto, phrase, lob["code"] == "LOB-RN")
    if code in ("PRL-FLD-04", "PRL-WTR-06"):  # seepage and slow leaks are local damage
        lo, hi = min(lo, 2000), min(hi, 35000)

    layout = rng.choice(LAYOUTS)
    noise: list[str] = []
    distract: dict[str, str] = {}
    conflicts: list[str] = []

    # ---- which documents follow the first notice (independent of the peril)
    r0 = d_loss + _dt.timedelta(days=rng.randint(1, 4))
    extra_pool = ["ack", "followup", "photos"] + (["estimate"] if trade else [])
    n_extra = rng.choice([1, 2, 2, 2, 3, 3])
    chosen = rng.sample(extra_pool, n_extra)
    if police and rng.random() < 0.6:
        if len(chosen) == 3:
            chosen[rng.randrange(3)] = "police"
        else:
            chosen.append("police")
    dates = {"first": r0}
    for kind in chosen:
        dates[kind] = r0 + _dt.timedelta(days={"ack": rng.randint(0, 1), "followup": rng.randint(1, 6),
                                                "photos": rng.randint(0, 5), "estimate": rng.randint(2, 10),
                                                "police": rng.randint(1, 7)}[kind])
    # Who took the photos decides when (review round 14, b-extract-r3train-2248: a field
    # adjuster's photos taken before the claim was reported).
    photo_by = (rng.choice(["insured via mobile app", "field adjuster", "insured via portal"])
                if "photos" in chosen else None)
    if photo_by == "field adjuster":
        dates["photos"] = max(dates["photos"], r0 + _dt.timedelta(days=1))
    rank ={"first": 0, "ack": 1, "photos": 2, "followup": 3, "police": 4, "estimate": 5}
    order = ["first"] + sorted(chosen, key=lambda k: (dates[k], rank[k]))
    idx = {k: i + 1 for i, k in enumerate(order)}

    # ---- gold values and where each is stated
    first_has_time = time_gold != UNKNOWN
    line_code = "PA" if auto else rng.choice(["HO", "DW"])
    claim = _claim_no(rng, line_code)
    claim_docs = []
    if layout == "call_note" and rng.random() < 0.35:  # given to the caller at the end of the call
        claim_docs.append("first")
    if "ack" in idx:
        claim_docs.append("ack")
    known_from = min((idx[k] for k in claim_docs), default=99)
    for k in ("photos", "followup", "estimate"):
        if k not in idx:
            continue
        if (known_from < idx[k] and rng.random() < 0.7) or (k == "photos" and rng.random() < 0.5):
            claim_docs.append(k)
            known_from = min(known_from, idx[k])

    # correction by the insured in the follow-up email
    correction = None
    if "followup" in idx and rng.random() < 0.45:
        options = ["loss_location", "contact_phone", "date_of_loss"] + (["time_of_loss"] if first_has_time else [])
        correction = rng.choice(options)
        noise.append("correction")
    first_vals = {"loss_location": loc, "contact_phone": phone, "date_of_loss": d_loss, "time_of_loss": time_gold}
    if correction == "loss_location":
        if street:
            s3 = rng.choice([s for s in common.STREETS if s not in loc])
            first_vals["loss_location"] = loc.split(" and ")[0] + f" and {s3}, {a['city']}, {a['state']}"
        else:
            num = a["line1"].split(" ", 1)[0]
            wrong = num[:-2] + num[-1] + num[-2] if len(num) > 2 and num[-1] != num[-2] else str(int(num) + 10)
            first_vals["loss_location"] = loc.replace(num, wrong, 1)
    elif correction == "contact_phone":
        first_vals["contact_phone"] = _other_phone(rng, a["state"], phones)
    elif correction == "date_of_loss":
        first_vals["date_of_loss"] = d_loss + _dt.timedelta(days=1)
        if first_vals["date_of_loss"] >= r0:
            first_vals["date_of_loss"] = d_loss - _dt.timedelta(days=1)
    elif correction == "time_of_loss":
        hh = (h + rng.choice([1, 2, 3, -1, -2, 12])) % 24
        first_vals["time_of_loss"] = f"{hh:02d}:{m:02d}"

    # estimates: the caller's round figure, an update in the follow-up, a shop or contractor total
    est_docs: dict[str, float] = {}
    base = common.amount(rng, lo, hi)
    if rng.random() < 0.6:
        est_docs["first"] = _round_est(base)
    if "followup" in idx and rng.random() < 0.3:
        for _ in range(20):
            upd = _round_est(min(max(base * rng.uniform(0.8, 1.4), lo), hi))
            if upd != est_docs.get("first"):
                est_docs["followup"] = upd
                break
    est_lines: list[tuple[str, int, float, float]] = []
    if "estimate" in idx:
        pool = trade[1]
        picks = rng.sample(range(len(pool)), rng.randint(min(3, len(pool)), len(pool)))
        if id(pool) in _PHRASE_POOL_IDS:  # the damaged item's own line is always on its estimate
            always = _ALWAYS_LINES | _POOL_ALWAYS.get(id(pool), set())
            picks += [i for i, x in enumerate(pool) if x[0] in always and i not in picks]
        picks = sorted(picks)
        est_lines = []
        qtys: dict[str, int] = {}
        for i in picks:
            nm, unit_name, (q0, q1), (u0, u1) = pool[i]
            qty = rng.randint(q0, q1)
            link = _LINKED_QTY.get(nm)
            if link and link[0] in qtys:
                qty = max(1, int(round(qtys[link[0]] * rng.uniform(link[1], link[2]))))
            under = next((a for a in _COVERS_ROOF if a in qtys), None) if nm in _UNDER_ROOF else None
            if under:  # underlayment and insulation cover the same squares as the roof they sit under
                qty = qtys[under]
            qtys[nm] = qty
            unit = round(rng.uniform(u0, u1), 2)
            est_lines.append((nm if unit_name == "each" else f"{nm} ({unit_name})", qty, unit, round(qty * unit, 2)))
        subtotal = round(sum(line[3] for line in est_lines), 2)
        tax = round(subtotal * (_SALES_TAX[a["state"]] if rng.random() >= 0.25 else 0.0), 2)
        est_docs["estimate"] = round(subtotal + tax, 2)
        est_meta = (subtotal, tax)
        # a caller's rough figure is anchored on the real repair cost
        anchor = est_docs["estimate"]
        if "first" in est_docs:
            est_docs["first"] = _round_est(anchor * rng.uniform(0.6, 1.4))
        if "followup" in est_docs:
            est_docs["followup"] = _round_est(anchor * rng.uniform(0.85, 1.2))
            if est_docs["followup"] == est_docs.get("first"):
                est_docs["followup"] += 100.0
    est_gold = UNKNOWN
    est_src = None
    if est_docs:
        latest = max(est_docs, key=lambda k: idx[k])
        est_gold_v = est_docs[latest]
        est_gold = common.money_str(est_gold_v)
        holders = sorted((k for k in est_docs if abs(est_docs[k] - est_gold_v) < 0.005), key=lambda k: idx[k])
        est_src = idx[holders[0]]
        differing = sorted({idx[k] for k in est_docs if abs(est_docs[k] - est_gold_v) >= 0.005})
        if differing:
            conflicts.append("estimate")

    # police number: the incident document is the source of record
    police_in_first = police_in_followup = None
    police_conflict = False
    if police:
        if "police" in idx:
            rr = rng.random()
            if rr < 0.35:
                police_in_first = police
            elif rr < 0.6:
                police_in_first = _transpose(rng, police)
                police_conflict = True
                conflicts.append("police")
        elif "followup" in idx and rng.random() < 0.5:
            police_in_followup = police
        else:
            police_in_first = police

    # ---- distractors (drawn independently of the peril)
    if rng.random() < 0.3:
        noise.append("prior_loss_mention")
        distract["prior_claim"] = _claim_no(rng, line_code, rng.choice([2023, 2024, 2025]))
    if rng.random() < 0.25:
        noise.append("stale_reference")
        distract["old_policy"] = f"{'PA' if auto else 'HO'}-{rng.randint(1000000, 9999999)}"
    mixed = rng.random() < 0.5
    if mixed:
        noise.append("mixed_date_formats")
    style0 = rng.choice(US_STYLES)

    def dfmt(d: _dt.date) -> str:
        return common.fmt_date(d, rng.choice(US_STYLES) if mixed else style0)

    def tfmt(hhmm: str) -> str:
        return rng.choice(_time_forms(hhmm))

    docs: dict[str, Doc] = {}
    gold_strings = [pol, p["full"], loc, phrase, phone, claim, police or ""]
    # -------------------------------------------------------------- first notice
    fv = first_vals
    dol_s = dfmt(fv["date_of_loss"])
    tol_s = tfmt(fv["time_of_loss"]) if fv["time_of_loss"] != UNKNOWN else None
    est_first = est_docs.get("first")
    est_s = f"${est_first:,.0f}" if est_first is not None else None
    inj_s = rng.choice(INJURY[injuries]) if injuries != UNKNOWN else None
    taken = set(_time_forms(time_gold) if time_gold != UNKNOWN else []) |         set(_time_forms(fv["time_of_loss"]) if fv["time_of_loss"] != UNKNOWN else [])
    call_time = f"{rng.randint(8, 19):02d}:{rng.choice(range(1, 60, 5)):02d}"
    while call_time in taken:
        call_time = f"{rng.randint(8, 19):02d}:{rng.choice(range(1, 60, 5)):02d}"
    agent = _new_person(rng, names)
    if auto:
        narrative = rng.sample(NARRATIVE_AUTO if group == "auto_drive" else NARRATIVE_AUTO_PARKED, rng.randint(1, 2))
        if code in _OTHER_PARTY:
            narrative.append("Details were exchanged with the other party at the scene.")
    else:
        narrative = [_mitigation(code, phrase) if t == "{MITIGATE}" else t
                     for t in rng.sample(NARRATIVE_HOME[group], rng.randint(1, 2))]
        if code == "PRL-FIR-06":  # smoke without fire here: no fire department, no move-out
            narrative = [t for t in narrative if "fire department" not in t and "staying with family" not in t] or \
                ["{S} {have} opened the windows to air the rooms out."]
        if code == "PRL-OTH-04":  # the household's own accident: one item, no neighbor (review round 20, 0271)
            narrative = [t for t in narrative if "contents" not in t] or \
                ["{S} would like someone to look at it before anything is replaced."]
        if time_gold == UNKNOWN:
            # A neighbor sees a leak, a fire, a break-in or storm damage, not damage inside the home.
            late = (ACCIDENT_LATE if code == "PRL-OTH-04" else DISCOVERY_LATE
                    if group in ("water", "fire", "crime") or code[4:7] == "WTH" else DISCOVERY_LATE[:3])
            narrative.insert(0, rng.choice(late))
        elif not found_later and not gradual:
            narrative.insert(0, rng.choice(DISCOVERY_NOW))
    step_pool = AUTO_LINES if auto else HOME_LINES
    if code in ("PRL-VEH-08", "PRL-VEH-10"):  # stolen or burnt out: no drivable or repair-shop talk
        step_pool = ["Rental coverage discussed; caller will confirm if a rental is needed.",
                     "Advised that a total-loss valuation may be needed.",
                     "Asked caller to send both keys and the title details."]
    elif not auto and group != "water":
        step_pool = [x for x in HOME_LINES if "Mitigation" not in x]
    elif auto and group == "auto_parked":
        step_pool = [x for x in AUTO_LINES if "towed" not in x]
    steps = rng.sample(step_pool, min(len(step_pool), rng.randint(2, 4))) + \
        rng.sample(GENERIC_LINES, rng.randint(1, 3))
    other = _new_person(rng, names)
    vehicle = (f"{rng.choice(['2016', '2018', '2019', '2021', '2022', '2024'])} "
               f"{rng.choice(['sedan', 'SUV', 'pickup', 'hatchback', 'minivan'])}")
    if auto:
        risk = [f"Vehicle: {vehicle}, VIN ending "
                f"{rng.randint(100000, 999999)}, garaged at the policy address."]
        if code in _OTHER_PARTY:
            risk.append(f"Other party: {other['full']}, insured with {other['last']} Mutual (policy number not "
                        f"known), plate {rng.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}{rng.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}"
                        f"{rng.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}-{rng.randint(1000, 9999)}.")
    else:
        if lob["code"] == "LOB-RN":
            risk = [rng.choice(RENTERS_LINES).format(home=rng.choice(['apartment', 'house', 'condo unit']))]
        else:
            risk = [f"Dwelling: {rng.choice(['single-family home', 'townhouse', 'duplex'])}, "
                    f"built {rng.randint(1950, 2018)}, owner-occupied."]
        if lob["code"] != "LOB-RN" and rng.random() < 0.5:
            risk.append(f"Mortgage company listed on the policy: {other['last']} Home Lending.")
        if _QUAKE_RX.search(phrase):  # earthquake is excluded unless the policy carries the endorsement
            risk.append("Earthquake endorsement is on the policy; the separate earthquake deductible applies.")
    police_line = None
    if police_in_first:
        police_line = f"Police report filed, report number {police_in_first}."
    elif police and not police_in_first:
        police_line = rng.choice(["Police have been told; no report number yet.",
                                  "Insured will send the police report number when they have it."])
    elif collision and rng.random() < 0.5:
        police_line = "No police report was made."
    prior_loss = rng.choice(["a stolen bike", "water damage to contents", "a stolen laptop"]
                            if lob["code"] == "LOB-RN" else OTHER_LOSSES["auto" if auto else "home"])
    prior_line = (f"Mentions a previous claim, {distract['prior_claim']}, for {prior_loss}; "
                  f"that claim is closed.") if "prior_claim" in distract else None
    claim_line = f"Claim number {claim} given to the caller." if "first" in claim_docs else None
    fax_no = None
    if layout == "call_note":
        lines = [f"Policy number {pol}.", f"Insured {p['full']} reporting the loss.",
                 f"Loss occurred on {dol_s}."]
        if tol_s:
            lines.append(f"Time of loss approx. {tol_s}.")
        elif gradual:
            lines.append("Caller cannot say when it started; damage built up over time.")
        else:
            lines.append("Caller is not sure what time it happened.")
        lines += [f"Location of loss: {fv['loss_location']}.", f"Loss description: {phrase}."] + risk
        lines.append("Caller says: " + _say(narrative, "they"))
        if police_line:
            lines.append(police_line)
        if inj_s:
            lines.append(f"{inj_s}.")
        if est_s:
            lines.append(f"Caller estimates damage at about {est_s}.")
        lines.append(f"Best callback number {fv['contact_phone']}.")
        if prior_line:
            lines.append(prior_line)
        lines.append(f"Call received at {call_time}.")
        lines += steps
        if claim_line:
            lines.append(claim_line)
        body = common.render_call_note(rng, agent["full"], p["full"], common.fmt_date(r0, style0), lines)
        doc_type, source = "Claim intake call note", "Contact centre"
    elif layout == "web_form":
        kv = [("Policy number", pol), ("Policyholder name", p["full"]), ("Date of loss", dol_s),
              ("Time of loss", tol_s or "Not sure"), ("Where did it happen", fv["loss_location"]),
              ("What happened (short description)", phrase)]
        kv.append(("Was anyone injured", inj_s or "Prefer to discuss by phone"))
        if police_in_first:
            kv.append(("Police report number", police_in_first))
        elif police:
            kv.append(("Police report number", "Not yet available"))
        kv.append(("Estimated damage", est_s or "Don't know"))
        kv.append(("Best phone number", fv["contact_phone"]))
        kv.append(("Preferred contact time", rng.choice(["Morning", "Afternoon", "Evening", "Any time"])))
        kv.append(("Property or vehicle details", " ".join(risk)))
        details = _say(narrative, "we")
        if prior_line:
            details += f" We had a previous claim, {distract['prior_claim']}, for {prior_loss}; it is closed."
        body = ("FIRST NOTICE OF LOSS - ONLINE FORM\nSubmitted " + common.fmt_date(r0, style0) + f" {call_time}\n"
                + common.render_kv(kv) + f"\nAdditional details: {details}")
        doc_type, source = "Web claim form", "Customer portal"
    elif layout == "voicemail":
        when = f"on {dol_s}" + (f" at about {tol_s}" if tol_s else "")
        parts = [f"Hi, this is {p['full']}, my policy number is {pol}.",
                 f"I need to report a claim. It happened {when}, at {fv['loss_location']}.",
                 f"Basically, {phrase}.",
                 _say(narrative, "i")]
        if police_in_first:
            parts.append(f"I did report it to the police, the report number is {police_in_first}.")
        elif police:
            parts.append("I have told the police but I don't have a report number yet.")
        if inj_s:
            parts.append(f"{inj_s}.")
        if est_s:
            parts.append(f"I think it's going to be about {est_s}.")
        if prior_line:
            parts.append(f"We had a claim before, {distract['prior_claim']}, but that's closed.")
        parts.append(f"Please call me back on {fv['contact_phone']}. Thanks, bye.")
        body = ("Voicemail transcript (automatic speech-to-text, may contain errors)\n"
                f"Received {common.fmt_date(r0, style0)} {call_time}, length {rng.randint(1, 3)}m {rng.randint(0, 59)}s\n\n"
                + " ".join(parts) + f"\n\nSummary tags: new claim; Loss description: {phrase}")
        doc_type, source = "Voicemail transcript", "Claims line"
    elif layout == "broker_email":
        broker = _new_person(rng, names)
        broker_phone = _other_phone(rng, a["state"], phones)
        lines = [f"Insured: {p['full']}", f"Policy: {pol}", f"Date of loss: {dol_s}",
                 f"Time of loss: {tol_s or 'unknown'}", f"Loss location: {fv['loss_location']}",
                 f"Loss description: {phrase}"]
        if inj_s:
            lines.append(f"Injuries: {inj_s}")
        if police_in_first:
            lines.append(f"Police report: {police_in_first}")
        elif police:
            lines.append("Police report: number to follow")
        if est_s:
            lines.append(f"Insured's estimate: {est_s}")
        lines.append(f"Insured's best contact number: {fv['contact_phone']}")
        intro = rng.choice(["Please set up a new claim for our client below.",
                            "Our client has asked us to notify you of the loss below.",
                            "Notice of loss for your action, details below."])
        extra = _say(narrative, "insured") + "\n" + "\n".join(risk)
        tail = (f"\n\nPrior history: one earlier claim, {distract['prior_claim']}, for {prior_loss}, closed."
                if prior_line else "")
        body_txt = (f"Hello claims team,\n\n{intro}\n\n" + "\n".join(lines) + f"\n\nNotes: {extra}{tail}\n\n"
                    f"Kind regards,\n{broker['full']}\nAccount executive, {broker['last']} Insurance Agency\n"
                    f"Direct: {broker_phone}")
        body = r1._email(rng, f"{broker['first'].lower()}.{broker['last'].lower()}@agency.example.com",
                         "newclaims@example.com", f"New loss notice - {p['full']} - {pol}", body_txt,
                         common.fmt_date(r0, style0))
        distract["broker_phone"] = broker_phone
        doc_type, source = "Broker email", "Broker"
    else:  # fax
        fax_no = _other_phone(rng, a["state"], phones)
        distract["fax_phone"] = fax_no
        title = "AUTOMOBILE LOSS NOTICE" if auto else "PROPERTY LOSS NOTICE"
        kv = [("POLICY NUMBER", pol), ("NAME OF INSURED", p["full"]), ("DATE OF LOSS", dol_s),
              ("TIME OF LOSS", tol_s or ""), ("LOCATION OF LOSS", fv["loss_location"]),
              ("DESCRIPTION OF LOSS", phrase), ("INJURIES", inj_s or ""),
              ("POLICE / FIRE DEPT. REPORT NO.", police_in_first or ""),
              ("ESTIMATED AMOUNT", est_s or ""), ("INSURED PHONE (BEST)", fv["contact_phone"]),
              ("REPORTED BY", rng.choice(["Insured", "Agent on behalf of insured"]))]
        remarks = _say(narrative, "insured") + " " + " ".join(risk)
        if prior_line:
            remarks += f" Prior loss: {prior_loss}, claim {distract['prior_claim']}, closed."
        body = (f"FAX FROM {fax_no}  {common.fmt_date(r0, style0)}  PAGE 1 OF {rng.randint(1, 3)}\n"
                f"{title}\n" + common.render_kv(kv) + f"\nREMARKS: {remarks}")
        protect = [x for x in (pol, p["full"], dol_s, tol_s, fv["loss_location"], phrase, inj_s, police_in_first,
                               est_s, fv["contact_phone"], fax_no, distract.get("prior_claim")) if x]
        body = scanned(rng, body, protect, rate=0.02)
        noise.append("ocr")
        doc_type, source = "Faxed loss notice", "Fax inbound"
    docs["first"] = Doc(doc_type, common.fmt_date(r0, style0), source, body)

    # --------------------------------------------------------- acknowledgement
    adjuster = _new_person(rng, names)
    if "ack" in idx:
        adj_phone = _other_phone(rng, a["state"], phones)
        distract["adjuster_phone"] = adj_phone
        # Insurers send templated letters; three templates (review round 16, reviewer V: stock text
        # across items). The details block repeats only the claim, policy and adjuster, never a gold rival.
        keep = (["towing and storage bills", "rental car receipts", "the repair shop's details"] if auto else
                ["receipts for emergency repairs", "hotel and meal receipts if you cannot stay at home",
                 "a list of damaged items with their age and where you bought them"])
        fraud = rng.choice([
            "Any person who knowingly presents a false or fraudulent claim may be guilty of a crime and subject "
            "to fines and penalties.",
            "Any person who knowingly and with intent to defraud files a claim containing false information may "
            "be committing a crime.",
            "It is a crime to knowingly provide false, incomplete or misleading information to an insurance "
            "company for the purpose of defrauding it."])
        template = rng.randrange(3)
        if template == 0:
            body = (f"Dear {p['full']},\n\nThank you for reporting your loss. We have opened claim {claim} under "
                    f"policy {pol}. Your claim is assigned to {adjuster['full']}, who will contact you within one "
                    f"business day. You can reach your adjuster directly on {adj_phone}.\n\nPlease upload photos "
                    "of the damage and any receipts through the app or the customer portal. Keep damaged items "
                    "until we have seen them.\n\nWhat happens next:\n- Your adjuster reviews the policy and the "
                    "information you gave us.\n- We may arrange an inspection or ask for estimates, invoices or a "
                    "police report.\n- If you need emergency repairs, keep the receipts and take photos first.\n\n"
                    f"This letter is not an admission of coverage. {fraud}\n\nClaims Service Team")
        elif template == 1:
            body = (f"Claim number: {claim}\nPolicy number: {pol}\nDate reported: {dfmt(r0)}\n"
                    f"Adjuster: {adjuster['full']}, {adj_phone}\n\nDear {p['first']},\n\nWe are sorry to hear "
                    f"about your loss. Your claim is set up and {adjuster['first']} will call you within one "
                    "business day to talk through what happened and arrange the next steps.\n\nTo help us move "
                    "quickly, please keep:\n" + "\n".join(f"- {k}" for k in keep) + "\n\nYou may have to pay a "
                    "deductible before we make any payment; your adjuster will confirm it once the claim is "
                    "reviewed. Please do not throw away damaged items until we say so.\n\nThis letter does not "
                    f"confirm coverage. {fraud}\n\nSincerely,\n{adjuster['full']}\nClaims Department")
        else:
            body = (f"Dear {p['full']},\n\nRe: your claim\n\nClaim number   | {claim}\nPolicy         | {pol}\n"
                    f"Reported on    | {dfmt(r0)}\nYour adjuster  | {adjuster['full']}\nDirect line    | "
                    f"{adj_phone}\n\nWe have received your report and your adjuster will be in touch within one "
                    "to two business days. Please quote your claim number whenever you contact us.\n\nWhile you "
                    "wait, please keep " + ", ".join(keep[:-1]) + f" and {keep[-1]}, and take photos before "
                    "anything is repaired or thrown away. "
                    + ("If you need a rental car" if auto else "If you need to move out while repairs are done")
                    + ", call your adjuster first.\n\n"
                    f"Nothing in this letter waives any of the terms or conditions of your policy. {fraud}\n\n"
                    "Customer Claims Center")
        docs["ack"] = Doc("Claim acknowledgement", dfmt(dates["ack"]), "Claims system", body)

    # ---------------------------------------------------------- follow-up email
    if "followup" in idx:
        has_claim = "followup" in claim_docs
        subj = f"Re: Claim {claim}" if has_claim else rng.choice([f"Policy {pol} - update on my claim",
                                                                    "Follow up on my claim", "More information"])
        # Openers, corrections and closings vary and fit the packet (review round 16, reviewer V:
        # the same stock lines in several items; "add a few details" with none added).
        adds = bool(correction or "followup" in est_docs or police_in_followup)
        openers = ["Following up on the loss I reported.", "Just a quick update on my claim.",
                   "I am writing about the claim I opened with you this week.",
                   "Sorry to email again so soon, but I have an update."]
        openers += {"call_note": ["Thanks for your help on the phone.", "Thank you for taking my call the other day."],
                    "voicemail": ["I left a voicemail about this but wanted to put it in writing too.",
                                  "I called and left a message, so I am following up by email."],
                    "web_form": ["I reported this through your website, and I have a few more things to say.",
                                 "I filled in the online form but it did not leave room for everything."],
                    "broker_email": ["My agent sent you the details, but I wanted to write to you myself.",
                                     "My insurance agent reported this for me; this is my own update."],
                    "fax": ["My agent faxed the report over, but I wanted to write to you directly.",
                            "My agent's office sent you the first report; here is an update from me."]}[layout]
        if "ack" in idx and idx["ack"] < idx["followup"]:
            openers += [f"Thanks for your letter and for assigning {adjuster['first']}.",
                        "Thank you for the letter with my claim number."]
        if adds:
            openers += ["I wanted to add a few details to my claim.", "I need to update a couple of things.",
                        "There are a couple of things I need to correct or add."]
        paras = [rng.choice(openers)]
        corr_lines = {
            "loss_location": ["Correction: the location you have is wrong. The loss happened at {new}.",
                              "The address on the report is not right. It happened at {new}.",
                              "One thing to fix: the loss was at {new}, not the address you have.",
                              "Please change the loss location to {new}; the one on file is wrong."],
            "contact_phone": ["Please note the phone number you have for me is wrong. The right number is {new}.",
                              "Can you update my phone number? The best number for me is {new}.",
                              "I think the number you have for me has a typo. Please use {new}.",
                              "Please call me on {new}; the number on the report is wrong."],
            "date_of_loss": ["I need to correct the date of loss. It was actually {new}, not {old}.",
                             "The date on my report is wrong. It happened on {new}, not {old}.",
                             "Sorry, I gave you the wrong date. It was {new}, not {old}."],
            "time_of_loss": ["One correction: it happened at {new}, not {old} as I said before.",
                             "I gave the time as {old}, but it was actually {new}.",
                             "The time on the report is off. It was {new}, not {old}."],
        }
        if correction:
            tmpl = rng.choice(corr_lines[correction])
            if correction == "date_of_loss":
                new_v, old_v = dfmt(d_loss), dfmt(fv["date_of_loss"])
            elif correction == "time_of_loss":
                new_v, old_v = tfmt(time_gold), tfmt(fv["time_of_loss"])
            else:
                new_v, old_v = (loc if correction == "loss_location" else phone), ""
            paras.append(tmpl.format(new=new_v, old=old_v))
        if "followup" in est_docs:
            who = "the body shop" if auto else "a contractor"
            amt = f"${est_docs['followup']:,.0f}"
            paras.append(rng.choice([f"I spoke to {who} and the estimate is now about {amt}.",
                                     f"{who[0].upper() + who[1:]} has looked at it and thinks it will be about "
                                     f"{amt} to fix.",
                                     f"The repair estimate I got from {who} is about {amt}."]))
        if police_in_followup:
            paras.append(rng.choice([f"I now have the police report number: {police_in_followup}.",
                                     f"The police report number is {police_in_followup}.",
                                     f"The officer gave me the report number, {police_in_followup}."]))
        if "old_policy" in distract:
            paras.append(rng.choice([
                f"My old policy number {distract['old_policy']} lapsed when I switched to this policy, "
                "in case it shows up on your system.",
                f"You may see my old policy, {distract['old_policy']}, on file; that one lapsed when I moved "
                "to this policy."]))
        renter = lob["code"] == "LOB-RN"
        extra_paras = {
            "water": (["The fans and dehumidifiers are still running in the affected rooms.",
                       "The landlord's plumber has been out; I have moved my things into the dry rooms.",
                       "I have kept the wet rugs and the damaged furniture on the balcony for now.",
                       "Some of my clothes and books were soaked; I have kept them in bags in case you need to see them."]
                      if renter else
                      ["We have done some temporary repairs to stop it getting worse and kept the receipts.",
                       "The fans and dehumidifiers are still running in the affected rooms.",
                       "We have moved the furniture out of the wet rooms and into the garage.",
                       "The carpets are still damp, so we have lifted them in the worst room.",
                       "The drying company says it will take a few more days before they can measure again."]),
            "fire": ["We have kept the receipts for the hotel and meals since the fire.",
                     "I have made a list of the damaged items and will send it with the receipts I can find.",
                     "We are staying with family until the smell is gone.",
                     "The power is back on in the rest of the house, but the kitchen is still closed off."],
            "crime": ["I have made a list of the stolen items and will send it with the receipts I can find.",
                      "We have had the locks changed and kept the receipt.",
                      "I have found some of the receipts and the serial numbers for the electronics.",
                      "A neighbor's doorbell camera may have caught something; they are checking."],
            "structure": (["The landlord has had the damaged part boarded up.",
                           "I can be there to let the adjuster in any weekday after 4."]
                          if renter else
                          ["We have covered the damaged area to stop rain getting in and kept the receipts.",
                           "I am working from home this week, so I can be there for an inspection any day.",
                           "A handyman has boarded up the broken part for now.",
                           "We have taken photos of everything before anything was moved."]),
            "auto_drive": ["The other driver's insurer has called me; I gave them your claim details."
                           if code in _OTHER_PARTY else "I am using my partner's car for now.",
                           "The repair shop says they can start as soon as you approve the estimate.",
                           "I can bring the car in for an inspection any weekday after 3.",
                           "I have been getting rides to work, so I would like to know about a rental."],
            "auto_parked": ["I am working from home this week, so the car can be inspected any day.",
                            "I have checked with the neighbors but nobody saw anything.",
                            "There is a camera on the building; the manager is checking the footage.",
                            "The car is still parked where it was; I have not moved it."],
        }[group]
        if code == "PRL-FIR-06":
            extra_paras = ["I have made a list of the clothes and soft furnishings that smell of smoke.",
                           "We have had some of the clothes dry-cleaned and kept the receipts.",
                           "The smell is worst in the bedrooms; we have opened the windows as much as we can."]
        if code == "PRL-VEH-08":
            extra_paras = ["I have both keys and can send photos of them.",
                           "I have checked with the neighbors but nobody saw anything.",
                           "The car had a toll tag on it, so I have asked the toll company to flag any use."]
        paras.append(rng.choice(extra_paras))
        uploaded = {"insured via mobile app": ["I have uploaded the photos through the app."],
                    "insured via portal": ["I have uploaded the photos through the portal."]}.get(photo_by, [])
        closing = ["Please let me know if you need anything else.", "When can I expect the adjuster to call?",
                   "Is there anything else you need from me?", "I am around most afternoons if the adjuster wants to call.",
                   "Could someone let me know what happens next?", "Can you tell me roughly how long this usually takes?",
                   "Let me know if it is easier to talk on the phone."]
        if "estimate" in idx and idx["estimate"] < idx["followup"] or "followup" in est_docs:
            closing.append("Do I need to get a second quote?")
        paras.append(rng.choice(uploaded + closing))
        sig = f"{p['full']}"
        if correction != "contact_phone" and rng.random() < 0.4:
            sig += f"\nCell: {phone}"
        hello = rng.choice(["Hello,", "Hi,", "Good morning,", "Hi there,"] +
                           ([f"Hi {adjuster['first']},"] if "ack" in idx and idx["ack"] < idx["followup"] else []))
        thanks = rng.choice(["Thanks,", "Thank you,", "Regards,", "Best,", "Many thanks,"])
        body_txt = f"{hello}\n\n" + "\n\n".join(paras) + f"\n\n{thanks}\n{sig}"
        if "ack" in idx and rng.random() < 0.4:
            noise.append("quoted_thread")
            body_txt += (f"\n\n> On {dfmt(dates['ack'])}, Claims Service Team wrote:\n> Thank you for reporting your "
                         f"loss. We have opened claim {claim}.\n> Your adjuster is {adjuster['full']}.")
        when = dfmt(dates["followup"])
        if rng.random() < 0.3:
            noise.append("forwarded")
            fwd = _new_person(rng, names)
            # the insured wrote to the agent, who forwards it (review round 14, -2248)
            inner = r1._email(rng, common.email(rng, p), f"{fwd['first'].lower()}@agency.example.com", subj, body_txt, when)
            body = r1._email(rng, f"{fwd['first'].lower()}@agency.example.com", "claims@example.com",
                             f"Fwd: {subj}", forwarded(rng, inner, f"{fwd['full']} <{fwd['first'].lower()}@agency.example.com>", when),
                             when)
        else:
            body = r1._email(rng, common.email(rng, p), "claims@example.com", subj, body_txt, when)
        docs["followup"] = Doc("Email from insured", when, "Claims mailbox", body)

    # -------------------------------------------------------------- photo index
    if "photos" in idx:
        n = rng.randint(4, 9) if rng.random() < 0.7 else rng.randint(12, 24)
        rows = []
        caps = (["Parking spot", "Broken glass on the ground", "Both keys", "Street view"]
                if code == "PRL-VEH-08" else
                {"rear": ["Rear", "Rear bumper", "Tail lamp", "Close-up of damage", "Odometer", "VIN plate", "Scene"],
                 "side": ["Driver side", "Passenger side", "Door", "Close-up of damage", "Odometer", "VIN plate",
                          "Scene"]}.get(_zone(phrase), ["Front", "Front bumper", "Hood", "Close-up of damage",
                                                        "Odometer", "VIN plate", "Scene"])
                if auto and code in _DRIVING | {"PRL-VEH-04"} else
                ["Front left", "Rear", "Driver side", "Passenger side", "Close-up of damage", "Odometer",
                 "Interior", "VIN plate", "Damage detail", "Scene"] if auto else
                _photo_captions(code, group, _HOME_TRADE.get(code[4:]) or "", phrase))
        stamps = []
        visit = rng.randint(9, 15)
        for i in range(n):
            if photo_by == "field adjuster":  # taken on the inspection visit
                mi = rng.randint(0, 119)
                stamps.append((dates["photos"], visit + mi // 60, mi % 60))
                continue
            # taken after the loss: the loss day only after the time of loss, else a later day
            day0 = 0 if time_gold != UNKNOWN and h <= 19 else 1
            td = d_loss + _dt.timedelta(days=rng.randint(day0, max(day0, (dates["photos"] - d_loss).days)))
            hr = rng.randint(h + 1, 21) if td == d_loss else rng.randint(7, 20)
            stamps.append((td, hr, rng.randint(0, 59)))
        for i, (td, hr, mi) in enumerate(sorted(stamps)):
            rows.append([str(i + 1), f"IMG_{rng.randint(1000, 9999)}.jpg",
                         f"{common.fmt_date(td, style0)} {hr:02d}:{mi:02d}", rng.choice(caps)])
        head = f"Photo index for claim {claim}" if "photos" in claim_docs else f"Photo index, policy {pol}"
        body = (f"{head}\nUploaded by: {photo_by}\n"
                "Times are when each photo was taken.\n" + common.render_table(["#", "File", "Taken", "Caption"], rows))
        docs["photos"] = Doc("Photo index", dfmt(dates["photos"]), "Claims document system", body)
        if len(order) < 4 and rng.random() < 0.35:
            noise.append("duplicate_attachment")

    # ------------------------------------------------------------ repair estimate
    if "estimate" in idx:
        shop = f"{_new_person(rng, names)['last']} {trade[0]}"
        shop_phone = _other_phone(rng, a["state"], phones)
        distract["shop_phone"] = shop_phone
        subtotal, tax = est_meta
        rows = [[nm, str(q), f"{u:,.2f}", f"{v:,.2f}"] for nm, q, u, v in est_lines]
        rows.append(["Subtotal", "", "", f"{subtotal:,.2f}"])
        if tax:
            rows.append(["Sales tax", "", "", f"{tax:,.2f}"])
        head = [f"{shop}", f"Phone {shop_phone}", f"Estimate for: {p['full']}"]
        if "estimate" in claim_docs:
            head.append(f"Claim: {claim}")
        if auto:
            head.append(f"Vehicle: {vehicle}")
        body = ("\n".join(head) + "\n\n" + common.render_table(["Item", "Qty", "Unit price", "Amount (USD)"], rows)
                + f"\n\nTOTAL ESTIMATE: ${est_docs['estimate']:,.2f}\nValid for 30 days. Hidden damage may change the total.")
        docs["estimate"] = Doc("Repair estimate" if auto else "Contractor estimate", dfmt(dates["estimate"]),
                               "Uploaded by insured", body)

    # ------------------------------------------------------------- police summary
    if "police" in idx:
        report_types = _REPORT_TYPE.get(code, ["Incident report"])
        officer = _new_person(rng, names)
        rep_date = d_loss if rng.random() < 0.7 else \
            d_loss + _dt.timedelta(days=rng.randint(0, max(0, (r0 - d_loss).days)))
        # An officer attends only a loss reported at the time; a later report is taken at the
        # desk or by phone. Leads are pending only when the offender is unknown (review round
        # 14, b-extract-r3train-1394: a crash reported two days late, "Officer responded and
        # documented the scene", "Inactive pending leads" for a single-vehicle crash).
        unknown_offender = crime or code in ("PRL-VEH-04", "PRL-VEH-07", "PRL-VEH-08", "PRL-VEH-09", "PRL-FIR-04")
        status = rng.choice(["Open", "Inactive pending leads", "Closed, report only"] if unknown_offender
                            else ["Closed, report only", "Closed"])
        body = common.render_kv([
            ("Agency", f"{a['city']} Police Department"), ("Report number", police),
            ("Report type", rng.choice(report_types)), ("Date reported", dfmt(rep_date)),
            ("Reporting party", p["full"]), ("Officer", f"{officer['full']}, badge {rng.randint(1000, 9999)}"),
            ("Status", status)])
        if rep_date == d_loss:
            synopsis = rng.choice([
                "Synopsis: Officer responded and documented the scene. Photos taken. Report provided to R/P for "
                "insurance purposes.",
                "Synopsis: Officer responded to the listed location and took a statement from R/P. "
                + ("Area canvassed; no witnesses located." if unknown_offender else "Parties identified on scene.")])
        else:
            synopsis = rng.choice([
                f"Synopsis: R/P came to the front desk to report an incident that occurred on {dfmt(d_loss)}. "
                "No officer attended the scene. Report taken for insurance purposes.",
                f"Synopsis: Report taken by telephone for an incident on {dfmt(d_loss)}. "
                "R/P advised to contact their insurer."])
        body += "\n" + synopsis
        body = "INCIDENT REPORT SUMMARY (copy for insurance purposes)\n" + body
        docs["police"] = Doc("Police incident summary", dfmt(dates["police"]), "Uploaded by insured", body)

    doc_list = [docs[k] for k in order]
    if "duplicate_attachment" in noise:
        pos = order.index("photos")
        dup = docs["photos"]
        doc_list.insert(pos + 1, Doc(dup.doc_type + " (duplicate upload)", dup.date, dup.source, dup.body))
        order.insert(pos + 1, "photos_dup")
    idx = {k: i + 1 for i, k in enumerate(order)}
    text = assemble(doc_list)

    # ---- gold
    claim_src = min((idx[k] for k in claim_docs), default=None)
    first = idx["first"]
    cons = []

    def corr(field_name: str) -> int:
        cons.append({"field": field_name, "documents": sorted({first, idx["followup"]}),
                     "authoritative_document": idx["followup"], "rule": "insured_correction_wins"})
        return idx["followup"]

    loc_src = corr("loss_location") if correction == "loss_location" else first
    phone_src = corr("contact_phone") if correction == "contact_phone" else first
    date_src = corr("date_of_loss") if correction == "date_of_loss" else first
    time_src = (corr("time_of_loss") if correction == "time_of_loss" else first) if time_gold != UNKNOWN else None
    if police:
        if "police" in idx:
            police_src = first if police_in_first == police else idx["police"]
            if police_conflict:
                cons.append({"field": "police_report_number", "documents": sorted([first, idx["police"]]),
                             "authoritative_document": idx["police"], "rule": "source_of_record_wins"})
        elif police_in_followup:
            police_src = idx["followup"]
        else:
            police_src = first
        police_gold = police
    else:
        police_gold, police_src = UNKNOWN, None
    if "estimate" in conflicts:
        docs_inv = sorted(idx[k] for k in est_docs)
        cons.append({"field": "estimated_amount", "documents": docs_inv,
                     "authoritative_document": idx[max(est_docs, key=lambda k: idx[k])], "rule": "latest_estimate_wins"})
        est_src = idx[max(est_docs, key=lambda k: idx[k])]
    elif est_docs:
        est_src = min(idx[k] for k in est_docs)
    cons.sort(key=lambda c: FIELDS.index(c["field"]))
    target = {
        "policy_number": sv(pol, first),
        "claim_number": sv(claim if claim_src else UNKNOWN, claim_src),
        "insured_name": sv(p["full"], first),
        "date_of_loss": sv(d_loss.isoformat(), date_src),
        "time_of_loss": sv(time_gold, time_src),
        "loss_location": sv(loc, loc_src),
        "loss_description": sv(phrase, first),
        "police_report_number": sv(police_gold, police_src),
        "injuries": sv(injuries, first if injuries != UNKNOWN else None),
        "estimated_amount": sv(est_gold, est_src),
        "contact_phone": sv(phone, phone_src),
        "consistency": cons,
    }
    meta = {"workflow": "3D", "layout": layout, "noise_ops": sorted(set(noise)), "gold_class": family,
            "linked_codes": {"peril": code, "lob": lob["code"]}, "documents": order,
            "conflicts": sorted({c["field"] for c in cons}), "distractors": distract, "locale": "US"}
    return {"text": text, "target": target, "renderer": layout, "meta": meta}


GENERATORS = {(PACK, SUBTASK): generate}


# ------------------------------------------------------------------- checks

def _doc(text: str, k: int | None) -> str:
    docs = split_documents(text)
    return docs[k - 1] if k and 1 <= k <= len(docs) else ""


def check(pack: str, subtask: str, item: dict) -> list[str]:
    text, t, meta = item["text"], item["target"], item["meta"]
    errs: list[str] = []
    docs = split_documents(text)
    n = len(docs)
    if not 2 <= n <= 4:
        errs.append(f"{n} documents, expected 2 to 4")
    v = {f: t[f]["value"] for f in FIELDS}
    s = {f: t[f]["source_document"] for f in FIELDS}
    for f in ("policy_number", "claim_number", "insured_name", "loss_location", "loss_description",
              "police_report_number", "contact_phone"):
        if v[f] != UNKNOWN and not appears(v[f], _doc(text, s[f])):
            errs.append(f"{f} {v[f]!r} not in document {s[f]}")
    if v["loss_description"] != UNKNOWN and s["loss_description"] != 1:
        errs.append("loss_description must come from the first notice")
    if v["date_of_loss"] != UNKNOWN and not appears(v["date_of_loss"], _doc(text, s["date_of_loss"]), "date"):
        errs.append("date_of_loss not in its source document")
    if v["time_of_loss"] != UNKNOWN:
        body = _doc(text, s["time_of_loss"])
        if not any(tf in body for tf in _time_forms(v["time_of_loss"])):
            errs.append("time_of_loss not in its source document")
    elif re.search(r"Time of loss( approx\.)?:?\s+\d", docs[0] if docs else "", re.I):
        errs.append("time of loss stated but gold is UNKNOWN")
    if v["injuries"] != UNKNOWN:
        body = _doc(text, s["injuries"]).lower()
        if not any(ph.lower() in body for ph in INJURY[v["injuries"]]):
            errs.append("injuries statement not in its source document")
        other = "no" if v["injuries"] == "yes" else "yes"
        if any(ph.lower() in text.lower() for ph in INJURY[other]):
            errs.append("packet also states the opposite injuries answer")
    elif any(ph.lower() in text.lower() for ph in INJURY["yes"] + INJURY["no"]):
        errs.append("injuries stated but gold is UNKNOWN")
    if v["estimated_amount"] != UNKNOWN:
        if float(v["estimated_amount"]) not in _amounts(_doc(text, s["estimated_amount"])):
            errs.append("estimated_amount not in its source document")
        code = meta["linked_codes"]["peril"]
        est_docs = [d for d in docs if re.match(r"=== Document \d+ of \d+: (Repair|Contractor) estimate,", d)]
        if est_docs:
            # a priced estimate must come from the trade that fits the peril and add up
            trade = _trade(code, v["policy_number"].startswith("PA"), meta["linked_codes"]["lob"],
                           v["loss_description"])
            body = est_docs[0]
            if trade is None or trade[0] not in body:
                errs.append(f"estimate vendor does not fit {code}")
            rows = re.findall(r"^(.+?)\s*\|.*\|\s*([\d,]+\.\d{2})\s*$", body, re.M)
            items = sum(float(a.replace(",", "")) for n, a in rows if n.strip() not in ("Subtotal", "Sales tax"))
            extra = sum(float(a.replace(",", "")) for n, a in rows if n.strip() == "Sales tax")
            total = re.search(r"TOTAL ESTIMATE: \$([\d,]+\.\d{2})", body)
            if not total or abs(items + extra - float(total.group(1).replace(",", ""))) > 0.011:
                errs.append("estimate lines do not add up to the total")
        else:
            lo, hi = r1._est_range(code, v["policy_number"].startswith("PA"), v["loss_description"],
                                   meta["linked_codes"]["lob"] == "LOB-RN")
            if code in ("PRL-FLD-04", "PRL-WTR-06"):
                lo, hi = min(lo, 2000), min(hi, 35000)
            if not lo * 0.8 <= float(v["estimated_amount"]) <= hi * 1.3:
                errs.append(f"estimate {v['estimated_amount']} implausible for {code}")
    elif re.search(r"estimat\w*[^.\n]{0,30}?\$\d", text, re.I):
        errs.append("estimate stated but estimated_amount is UNKNOWN")
    if v["police_report_number"] == UNKNOWN and POLICE_RX.search(text):
        errs.append("police report number stated but gold is UNKNOWN")
    claims = set(CLAIM_RX.findall(text)) - {meta["distractors"].get("prior_claim")}
    if v["claim_number"] == UNKNOWN and claims:
        errs.append("claim number stated but gold is UNKNOWN")
    if v["claim_number"] != UNKNOWN and claims != {v["claim_number"]}:
        errs.append(f"more than one current claim number: {sorted(claims)}")
    for name, val in meta["distractors"].items():
        if val in (v["contact_phone"], v["policy_number"], v["claim_number"]):
            errs.append(f"distractor {name} equals gold")
    dl = v["date_of_loss"]
    rep = re.search(r"^=== Document 1 of \d+: [^,]+, (.+?), [^,=]+ ===", text)
    if dl != UNKNOWN and rep:
        got = r1._dates(rep.group(1), False)
        if got and _dt.date.fromisoformat(dl) >= got[0]:
            errs.append("date_of_loss is not before the first report")
    if "£" in text or "GBP" in text:
        errs.append("UK currency in a US FNOL")
    # consistency entries
    seen_fields = set()
    for c in t["consistency"]:
        f = c["field"]
        seen_fields.add(f)
        if f not in FIELDS:
            errs.append(f"consistency field {f} is not an output field")
            continue
        if c["documents"] != sorted(set(c["documents"])) or any(not 1 <= d <= n for d in c["documents"]):
            errs.append(f"consistency {f}: bad document list {c['documents']}")
        if c["authoritative_document"] not in c["documents"] or c["authoritative_document"] != s[f]:
            errs.append(f"consistency {f}: authoritative document is not the gold source")
        for d in c["documents"]:
            if d == c["authoritative_document"]:
                continue
            body = _doc(text, d)
            if f == "estimated_amount":
                if float(v[f]) in _amounts(body):
                    errs.append(f"consistency {f}: document {d} does not conflict")
            elif f in ("loss_location", "contact_phone", "police_report_number") and appears(v[f], body):
                errs.append(f"consistency {f}: document {d} states the gold value")
    if set(meta.get("conflicts", [])) != seen_fields:
        errs.append("meta conflicts and consistency list disagree")
    return errs
