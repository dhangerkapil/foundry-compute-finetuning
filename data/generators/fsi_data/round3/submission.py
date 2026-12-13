"""Round-3 commercial property submissions (the round-3 build specification (not published), section 4).

One packet per case: a broker covering email, a schedule of values (SOV), one
or two loss runs listed per claim, usually a prior coverage summary, and in
some cases a follow-up email that corrects a schedule value, an updated
valuation of a loss run, or a duplicate attachment. Three targets share it:

- b-extract/submission: insured, broker, effective date, lines as written,
  requested limit, location rows, loss rows, totals computed from the rows and
  the cross-document `consistency` list;
- b-code/peril: the distinct perils of the final loss rows (case-level
  multi-label, sorted by code; an empty list when there are no losses);
- b-code/lob: the lines of business the broker asks to quote now (sorted by
  code; multi-label in about 40% of packets). Lines on the prior coverage
  summary that the broker is not marketing are distractors, not labels.

Gold comes from the generator state, never from the rendered text. Noise
(scanned loss runs, broken table alignment, subtotal rows, values in
thousands, a stale printed total, a different valuation date per loss run)
only touches surface text; gold strings are protected.
"""
from __future__ import annotations

import datetime as _dt
import json
import random
import re
from functools import lru_cache

from .. import UNKNOWN
from ..common import (TAXONOMY_DIR, SURNAMES, email, fmt_amount, fmt_date, next_business_day, person, phone_us,
                      render_table, us_address)
from .packet import Doc, amount_variants, appears, assemble, date_style, scanned, \
    split_documents, sv

WORKFLOW = "3D"

# ----------------------------------------------------------------- lines

# Written forms a broker uses for each line requested.
LINE_NAMES = {
    "LOB-CP": ["Commercial Property", "Property", "Commercial Property (special form)", "Building and Contents"],
    "LOB-GL": ["General Liability", "Commercial General Liability", "CGL", "GL"],
    "LOB-UMB": ["Umbrella", "Commercial Umbrella", "Excess Liability"],
    "LOB-WC": ["Workers Compensation", "Workers' Comp", "WC/EL"],
    "LOB-CA": ["Commercial Auto", "Business Auto", "Auto Liability and Physical Damage"],
    "LOB-IM": ["Inland Marine (contractors equipment)", "Inland Marine", "Equipment Floater",
               "Inland Marine (transit floater)"],
    "LOB-CY": ["Cyber Liability", "Cyber", "Network Security and Privacy"],
}
LINE_LABEL = {"LOB-CP": "Commercial Property", "LOB-GL": "General Liability", "LOB-UMB": "Umbrella",
              "LOB-WC": "Workers Compensation", "LOB-CA": "Commercial Auto", "LOB-IM": "Inland Marine",
              "LOB-CY": "Cyber"}
ADD_ON_LINES = ["LOB-GL", "LOB-UMB", "LOB-WC", "LOB-CA", "LOB-IM", "LOB-CY"]
# Lines that have a per-claim loss run in this packet family.
LOSS_RUN_LINES = ("LOB-CP", "LOB-GL", "LOB-WC", "LOB-CA", "LOB-IM")

# --------------------------------------------------------------- perils

# Terse loss-run cause descriptions, each mapping to exactly one peril code.
CAUSES = {
    "LOB-CP": {
        "PRL-WTR-01": ["Water damage - burst supply pipe", "Burst pipe in ceiling, stock wet", "Pipe burst in restroom",
                       "Supply line burst above office ceiling", "Broken fitting on domestic water line",
                       "Copper line split in mechanical room", "Toilet supply line failed overnight",
                       "PVC water main cracked under slab", "Water line to roof unit burst"],
        "PRL-WTR-02": ["Ice machine supply line leak", "Dishwasher hose leak, floor damage", "Water heater tank failure",
                       "Rooftop HVAC condensate line overflow"],
        "PRL-WTR-03": ["Roof leak - water damage to inventory", "Water intrusion through roof membrane",
                       "Roof leak over warehouse racking", "Roof drain blocked, water through ceiling",
                       "Rain entered at failed roof flashing", "Ponding water leaked through roof seams"],
        "PRL-WTR-04": ["Sewer backup in basement", "Floor drain backup", "Sewer line backup into restrooms"],
        "PRL-WTR-07": ["Sprinkler head leakage, no fire", "Fire sprinkler pipe leak", "Sprinkler line struck by forklift",
                       "Sprinkler riser fitting failure"],
        "PRL-WTH-01": ["Wind damage to roof", "Windstorm - siding and signage damage", "Overhead door blown in by wind",
                       "Wind lifted roof membrane", "Rooftop unit displaced by high winds", "Straight-line winds tore off roof edge",
                       "Wind damage to pylon sign", "Gust blew in storefront glass"],
        "PRL-WTH-04": ["Hail damage to roof and HVAC units", "Hailstorm - skylights broken", "Hail dented metal roof panels",
                       "Hail damage to rooftop condenser fins", "Hail punctured single-ply roof",
                       "Golf-ball hail - roof and gutters", "Hail broke skylights and dented RTUs",
                       "Severe hail, roof cover replaced"],
        "PRL-WTH-05": ["Lightning strike - alarm panel damaged", "Lightning hit RTU, compressor burned out",
                       "Lightning strike took out phone and camera system", "Lightning damaged fire alarm panel"],
        "PRL-WTH-06": ["Roof damage from snow load", "Canopy collapse under ice and snow",
                       "Snow drift collapsed roof section", "Gutters and canopy torn down by ice"],
        "PRL-WTH-08": ["Frozen pipes during cold snap", "Freeze-up of plumbing in vacant unit",
                       "Sprinkler branch line froze and split", "Pipe froze in exterior wall, burst on thaw"],
        "PRL-FIR-02": ["Fire - electrical panel", "Electrical fire in office area", "Fire in lighting ballast",
                       "Electrical fire in rooftop unit"],
        "PRL-FIR-01": ["Kitchen grease fire", "Cooking fire in break room", "Fryer fire in kitchen"],
        "PRL-FIR-04": ["Suspected arson at rear loading dock", "Dumpster fire set against rear wall",
                       "Arson - fire set at rear door overnight"],
        "PRL-FIR-06": ["Smoke damage from fire at neighboring unit", "Smoke from adjoining tenant fire"],
        "PRL-CRM-01": ["Burglary - forced entry, tools stolen", "Break-in through rear door, stock stolen",
                       "Break-in, cash drawer and safe damaged", "Burglars cut through roof, copper wire taken",
                       "Overnight break-in, inventory stolen"],
        "PRL-CRM-06": ["Vandalism - graffiti and broken windows", "Vandalism to exterior lighting",
                       "Vandalism - windows smashed overnight", "Vandalism - fence cut and trailers tagged"],
        "PRL-EQB-01": ["Compressor breakdown", "Mechanical breakdown of production line motor",
                       "Overhead crane gearbox failure", "Air handler fan motor failure", "Boiler tube failure",
                       "Air compressor motor burned out"],
        "PRL-EQB-02": ["Electrical breakdown - switchgear failure", "Transformer failure at main service",
                       "Main breaker failed, arc damage", "Electrical arcing in main distribution panel"],
        "PRL-EQB-04": ["Power surge damaged POS terminals and servers", "Utility surge damaged controls and VFDs"],
        "PRL-EQB-05": ["Spoilage after refrigeration unit failure", "Walk-in cooler failed, product discarded",
                       "Freezer compressor failed, spoilage"],
        "PRL-OTH-01": ["Vehicle struck storefront", "Delivery truck backed into building", "Forklift struck interior wall",
                       "Car jumped curb into storefront", "Semi trailer struck dock door frame", "Yard truck backed into overhead door",
                       "Customer car hit building column in drive-through"],
        "PRL-BIT-03": ["Off-premises power outage, income loss", "Utility outage - closed two days",
                       "Grid outage after storm, lost production", "Off-premises utility failure, shutdown"],
    },
    "LOB-GL": {
        "PRL-LIA-01": ["Slip and fall - customer in aisle", "Trip and fall in parking lot", "Customer fell on wet floor",
                       "Customer slipped on ice at entrance", "Visitor tripped on floor mat", "Fall on stairs - handrail loose",
                       "Delivery driver slipped on loading dock", "Patron tripped over floor display"],
        "PRL-LIA-02": ["Product liability - customer injured by product", "Customer alleges illness from food product",
                       "Customer cut by defective product"],
        "PRL-LIA-04": ["Damage to customer property during installation", "Third-party property damaged at job site",
                       "Customer vehicle damaged during loading"],
    },
    "LOB-WC": {
        "PRL-WKC-01": ["Employee hand laceration", "Forklift injury to employee", "Employee fell from ladder",
                       "Employee struck by falling stock", "Burn from fryer oil", "Finger caught in press",
                       "Employee twisted ankle on dock plate", "Back strain lifting carton", "Eye injury from metal shaving",
                       "Employee slipped on wet kitchen floor", "Employee cut by box cutter"],
        "PRL-WKC-02": ["Repetitive strain injury", "Gradual back injury from lifting", "Carpal tunnel - packing line",
                       "Noise-induced hearing loss", "Shoulder strain from repeated overhead work"],
    },
    "LOB-CA": {
        "PRL-VEH-01": ["Rear-end collision", "Insured vehicle rear-ended at light", "Box truck rear-ended stopped vehicle",
                       "Insured van rear-ended in traffic", "Driver followed too closely, rear-ended car",
                       "Insured pickup struck from behind at stop sign", "Insured truck rear-ended car in slow traffic",
                       "Claimant rear-ended insured van, subrogation recovered"],
        "PRL-VEH-02": ["Intersection collision", "Side-impact collision turning left", "Insured truck struck at intersection",
                       "Insured van ran red light, struck car", "Failure to yield at intersection",
                       "Insured pickup T-boned turning into lot"],
        "PRL-VEH-04": ["Parked vehicle struck", "Insured vehicle struck while parked at job site", "Truck hit in customer lot",
                       "Parked van struck overnight on street", "Insured vehicle hit in parking lot, other party unknown"],
        "PRL-VEH-06": ["Windshield breakage", "Windshield cracked by road debris", "Stone chip spread across windshield"],
        "PRL-VEH-08": ["Vehicle stolen from yard", "Service van stolen overnight", "Pickup stolen from employee driveway"],
    },
    "LOB-IM": {
        "PRL-VEH-09": ["Tools stolen from work truck", "Generator stolen from pickup bed",
                       "Laser level stolen from service truck"],
        "PRL-MAR-06": ["Equipment damaged in transit", "Equipment fell from trailer in transit",
                       "Load shifted on flatbed, equipment damaged", "Trailer overturned on ramp, goods damaged",
                       "Customer goods damaged in transit", "Trailer jackknifed, load damaged",
                       "Load shifted in trailer, pallets crushed"],
        "PRL-OTH-04": ["Contractors equipment accidentally damaged on site", "Scissor lift tipped on site",
                       "Excavator damaged by operator error", "Pallets dropped during cross-dock transfer",
                       "Customer goods punctured by forklift tine"],
        "PRL-MAR-01": ["Goods wet from trailer roof leak", "Cartons soaked when trailer door seal failed",
                       "Rain got into open trailer at delivery"],
        "PRL-MAR-02": ["Trailer load stolen from drop yard", "Pallets short on delivery, theft suspected",
                       "Shipment stolen while driver on break"],
    },
}
# Causes that only fit some insureds (no grease fire at a hardware chain). Others fit every business.
_FOOD = ("Restaurants", "Foods")
_PLANT = ("Fabrication", "Plastics", "Printing", "Foods")
_YARD = ("Fabrication", "Equipment Rental", "Logistics", "Printing")
CAUSE_TRADES = {
    "Kitchen grease fire": _FOOD,
    "Ice machine supply line leak": _FOOD, "Dishwasher hose leak, floor damage": _FOOD,
    "Spoilage after refrigeration unit failure": _FOOD + ("Cold Storage",),
    "Compressor breakdown": _FOOD + ("Cold Storage", "Fabrication", "Plastics"),
    "Mechanical breakdown of production line motor": _PLANT,
    "Power surge damaged POS terminals and servers": ("Hardware", "Restaurants"),
    "Burglary - forced entry, tools stolen": ("Fabrication", "Equipment Rental", "Hardware"),
    "Break-in through rear door, stock stolen": ("Hardware", "Foods", "Logistics", "Printing", "Plastics"),
    "Delivery truck backed into building": ("Logistics", "Foods", "Hardware", "Cold Storage", "Printing", "Plastics",
                                            "Fabrication", "Restaurants"),
    "Slip and fall - customer in aisle": ("Hardware", "Foods"),
    "Customer fell on wet floor": ("Restaurants", "Hardware", "Foods", "Properties"),
    "Product liability - customer injured by product": ("Fabrication", "Plastics", "Foods", "Hardware", "Restaurants"),
    "Damage to customer property during installation": ("Hardware", "Fabrication"),
    "Third-party property damaged at job site": ("Fabrication", "Equipment Rental"),
    "Forklift injury to employee": ("Logistics", "Cold Storage", "Foods", "Hardware", "Fabrication", "Plastics",
                                    "Printing", "Equipment Rental"),
    "Repetitive strain injury": ("Logistics", "Foods", "Fabrication", "Plastics", "Printing", "Restaurants",
                                 "Cold Storage"),
    "Fryer fire in kitchen": ("Restaurants",), "Burn from fryer oil": ("Restaurants", "Foods"),
    "Employee slipped on wet kitchen floor": ("Restaurants",), "Finger caught in press": _PLANT,
    "Eye injury from metal shaving": ("Fabrication",), "Noise-induced hearing loss": _PLANT,
    "Carpal tunnel - packing line": ("Foods", "Plastics", "Printing", "Logistics"),
    "Customer alleges illness from food product": _FOOD,
    "Customer cut by defective product": ("Hardware", "Plastics", "Fabrication"),
    "Overhead crane gearbox failure": ("Fabrication", "Plastics", "Printing"),
    "Break-in, cash drawer and safe damaged": ("Hardware", "Restaurants"),
    "Vandalism - fence cut and trailers tagged": _YARD,
    "Car jumped curb into storefront": ("Hardware", "Restaurants", "Properties"),
    "Forklift struck interior wall": ("Logistics", "Cold Storage", "Foods", "Hardware", "Printing", "Plastics"),
    "Sprinkler line struck by forklift": ("Logistics", "Cold Storage", "Foods", "Hardware", "Printing", "Plastics"),
    "Roof leak over warehouse racking": ("Logistics", "Cold Storage", "Hardware", "Foods", "Properties", "Printing",
                                         "Plastics"),
    "Customer vehicle damaged during loading": ("Hardware", "Logistics", "Equipment Rental"),
    "Patron tripped over floor display": ("Hardware", "Foods"),
    "Employee struck by falling stock": ("Logistics", "Hardware", "Foods", "Cold Storage", "Printing", "Plastics"),
    "Employee twisted ankle on dock plate": ("Logistics", "Cold Storage", "Foods", "Hardware", "Printing", "Plastics"),
    "Shoulder strain from repeated overhead work": ("Fabrication", "Logistics", "Hardware", "Equipment Rental",
                                                    "Printing"),
    "Delivery driver slipped on loading dock": ("Logistics", "Cold Storage", "Foods", "Hardware", "Printing",
                                                "Plastics", "Fabrication", "Restaurants"),
    # Auto losses fit what the fleet does (review round 14: a property lessor's trucks hit
    # "at job site" and "in customer lot").
    "Insured vehicle struck while parked at job site": ("Fabrication", "Equipment Rental", "Hardware"),
    "Truck hit in customer lot": ("Logistics", "Foods", "Hardware", "Cold Storage", "Printing", "Plastics",
                                  "Equipment Rental", "Fabrication"),
    "Box truck rear-ended stopped vehicle": ("Logistics", "Foods", "Hardware", "Cold Storage", "Printing",
                                             "Plastics"),
    "Vehicle stolen from yard": _YARD + ("Cold Storage", "Foods", "Hardware"),
    "Insured truck rear-ended car in slow traffic": ("Logistics", "Foods", "Hardware", "Cold Storage", "Printing",
                                                     "Plastics", "Fabrication", "Equipment Rental"),
    "Insured pickup T-boned turning into lot": ("Fabrication", "Equipment Rental", "Hardware", "Properties"),
    # Draw-5 reviewer Q: loss descriptions came from one short list per peril and repeated
    # word for word across packets; the wider list keeps each wording to the trades it fits.
    "Walk-in cooler failed, product discarded": ("Restaurants", "Foods"),
    "Freezer compressor failed, spoilage": _FOOD + ("Cold Storage",),
    "Boiler tube failure": _PLANT + ("Properties",),
    "Air compressor motor burned out": _PLANT + ("Equipment Rental",),
    "Utility surge damaged controls and VFDs": _PLANT + ("Cold Storage",),
    "Grid outage after storm, lost production": _PLANT,
    "Customer car hit building column in drive-through": ("Restaurants",),
    "Semi trailer struck dock door frame": ("Logistics", "Cold Storage", "Foods", "Hardware", "Printing", "Plastics"),
    "Yard truck backed into overhead door": ("Logistics", "Cold Storage", "Foods", "Equipment Rental"),
    "Wind damage to pylon sign": ("Hardware", "Restaurants", "Properties", "Equipment Rental"),
    "Gust blew in storefront glass": ("Hardware", "Restaurants", "Properties"),
    "Burglars cut through roof, copper wire taken": ("Fabrication", "Hardware", "Equipment Rental", "Properties"),
    "Smoke from adjoining tenant fire": ("Hardware", "Restaurants", "Properties"),
    # Inland marine losses fit what the floater covers (draw-6 reviewer V, b-extract-r3train-0806:
    # a warehousing and 3PL insured with excavator and scissor-lift losses). Contractors
    # equipment for the fabricators and rental yards; transit and goods in care for the rest.
    "Tools stolen from work truck": ("Fabrication", "Equipment Rental", "Hardware"),
    "Generator stolen from pickup bed": ("Fabrication", "Equipment Rental"),
    "Laser level stolen from service truck": ("Fabrication", "Hardware"),
    "Equipment damaged in transit": ("Fabrication", "Equipment Rental", "Printing"),
    "Equipment fell from trailer in transit": ("Fabrication", "Equipment Rental"),
    "Load shifted on flatbed, equipment damaged": ("Fabrication", "Equipment Rental"),
    "Contractors equipment accidentally damaged on site": ("Fabrication", "Equipment Rental"),
    "Scissor lift tipped on site": ("Fabrication", "Equipment Rental"),
    "Excavator damaged by operator error": ("Equipment Rental",),
    "Trailer overturned on ramp, goods damaged": ("Logistics", "Hardware", "Printing"),
    "Customer goods damaged in transit": ("Logistics", "Printing", "Hardware"),
    "Pallets dropped during cross-dock transfer": ("Logistics",),
    "Goods wet from trailer roof leak": ("Logistics", "Printing", "Hardware"),
    "Trailer load stolen from drop yard": ("Logistics", "Hardware"),
    "Pallets short on delivery, theft suspected": ("Logistics", "Hardware", "Printing"),
    "Trailer jackknifed, load damaged": ("Logistics", "Hardware", "Printing"),
    "Load shifted in trailer, pallets crushed": ("Logistics", "Hardware", "Printing"),
    "Customer goods punctured by forklift tine": ("Logistics",),
    "Cartons soaked when trailer door seal failed": ("Logistics", "Printing", "Hardware"),
    "Rain got into open trailer at delivery": ("Logistics", "Printing", "Hardware"),
    "Shipment stolen while driver on break": ("Logistics", "Hardware", "Printing"),
}
# Causes that need a kind of building in the schedule: no basement sewer backup in a
# slab-on-grade tilt-up warehouse (review round 13, b-extract-r3val-0025).
_BASEMENT_OCC = {"Office", "Retail Store", "Mixed Use - Retail/Office", "Restaurant", "Medical Office", "Showroom"}
_SLAB = {"Tilt-up Concrete", "Metal Building"}
_ADJOINING_OCC = {"Retail Store", "Mixed Use - Retail/Office", "Restaurant", "Office", "Medical Office", "Showroom"}
_DOCK_OCC = {"Warehouse", "Distribution Center", "Garage", "Cold Storage", "Light Manufacturing", "Machine Shop",
             "Food Processing"}
CAUSE_LOCS = {
    "Sewer backup in basement": lambda r: r["occupancy"] in _BASEMENT_OCC and r["construction"] not in _SLAB,
    "Freeze-up of plumbing in vacant unit": lambda r: r["occupancy"] == "Vacant",
    "Smoke damage from fire at neighboring unit": lambda r: r["occupancy"] in _ADJOINING_OCC,
    "Overhead door blown in by wind": lambda r: r["occupancy"] in _DOCK_OCC,
    "Roof leak over warehouse racking": lambda r: r["occupancy"] in ("Warehouse", "Distribution Center", "Cold Storage"),
    "Slip and fall - customer in aisle": lambda r: r["occupancy"] == "Retail Store",
    "Patron tripped over floor display": lambda r: r["occupancy"] in ("Retail Store", "Showroom"),
    "Vehicle struck storefront": lambda r: r["occupancy"] in ("Retail Store", "Restaurant", "Showroom",
                                                              "Mixed Use - Retail/Office"),
    "Car jumped curb into storefront": lambda r: r["occupancy"] in ("Retail Store", "Restaurant", "Showroom",
                                                                    "Mixed Use - Retail/Office"),
    "Hail dented metal roof panels": lambda r: r["construction"] == "Metal Building",
    "Smoke from adjoining tenant fire": lambda r: r["occupancy"] in _ADJOINING_OCC,
    "Gust blew in storefront glass": lambda r: r["occupancy"] in ("Retail Store", "Restaurant", "Showroom",
                                                                  "Mixed Use - Retail/Office"),
    "Customer car hit building column in drive-through": lambda r: r["occupancy"] == "Restaurant",
    "Semi trailer struck dock door frame": lambda r: r["occupancy"] in _DOCK_OCC,
    "Yard truck backed into overhead door": lambda r: r["occupancy"] in _DOCK_OCC,
    "Sprinkler branch line froze and split": lambda r: r["sprinklered"] in ("yes", "partial"),
}
# Incurred ranges (USD) for causes whose cost has a narrower realistic band than their peril group.
CAUSE_RANGE = {
    "Lightning strike - alarm panel damaged": (1500, 25000), "Windshield breakage": (250, 2500),
    "Power surge damaged POS terminals and servers": (2000, 45000), "Vandalism to exterior lighting": (500, 8000),
    "Vandalism - graffiti and broken windows": (800, 20000), "Dishwasher hose leak, floor damage": (1500, 30000),
    "Ice machine supply line leak": (1500, 40000), "Pipe burst in restroom": (1500, 40000),
    "Tools stolen from work truck": (500, 15000), "Employee hand laceration": (500, 25000),
    "Parked vehicle struck": (800, 12000), "Compressor breakdown": (3000, 60000), "Floor drain backup": (2000, 50000),
    "Cooking fire in break room": (1000, 30000), "Kitchen grease fire": (5000, 250000),
    "Smoke damage from fire at neighboring unit": (2000, 60000),
    "Windshield cracked by road debris": (250, 2500), "Laser level stolen from service truck": (500, 6000),
    "Generator stolen from pickup bed": (800, 8000), "Employee cut by box cutter": (300, 12000),
    "Burn from fryer oil": (500, 30000), "Customer cut by defective product": (1000, 40000),
    "Fire in lighting ballast": (1500, 40000), "Rooftop HVAC condensate line overflow": (1500, 30000),
    "Water heater tank failure": (1500, 35000), "Hail damage to rooftop condenser fins": (3000, 60000),
    "Visitor tripped on floor mat": (1500, 60000),
    # Not-at-fault auto claims: the other driver's insurer pays, so the net paid is small
    # (review round 14: large paid amounts on rear-end claims with no recovery).
    "Insured vehicle rear-ended at light": (300, 4000), "Insured van rear-ended in traffic": (300, 4000),
    "Insured pickup struck from behind at stop sign": (300, 4000),
    "Claimant rear-ended insured van, subrogation recovered": (250, 2500),
    "Insured truck struck at intersection": (500, 8000), "Parked van struck overnight on street": (500, 5000),
    "Insured vehicle struck while parked at job site": (500, 8000), "Truck hit in customer lot": (500, 8000),
    "Insured vehicle hit in parking lot, other party unknown": (500, 6000),
    "Stone chip spread across windshield": (250, 1800),
    "Lightning strike took out phone and camera system": (1500, 30000),
    "Lightning damaged fire alarm panel": (1500, 25000), "Wind damage to pylon sign": (2000, 45000),
    "Gust blew in storefront glass": (1500, 25000), "Toilet supply line failed overnight": (1500, 45000),
    "Utility outage - closed two days": (3000, 40000), "Walk-in cooler failed, product discarded": (1500, 25000),
    "Dumpster fire set against rear wall": (2000, 60000),
}
POLICY_PREFIX = {"LOB-CP": ["CPP", "CP"], "LOB-GL": ["GLP", "CGL"], "LOB-WC": ["WC", "WCP"], "LOB-CA": ["BAP", "CA"],
                 "LOB-IM": ["IM", "IMF"]}
# Industries that buy an inland marine (contractors equipment or transit) cover. The
# fabricators and rental yards insure contractors equipment; the others a transit floater
# for goods in their care (draw-6 reviewer V: a 3PL with a contractors equipment run).
IM_TRADES = ("Fabrication", "Equipment Rental", "Logistics", "Printing", "Hardware")
IM_CONTRACTOR = ("Fabrication", "Equipment Rental")
IM_TRANSIT_NAMES = ["Inland Marine", "Inland Marine (transit floater)"]
IM_TRANSIT_NOTES = ["Loaded trailers are sealed and parked in a fenced, lit yard overnight.",
                    "Drivers may not leave a loaded trailer unattended at a truck stop."]


def _line_names(code: str, industry: str) -> list[str]:
    """Written forms of a line that fit the insured (no contractors equipment for a 3PL)."""
    if code == "LOB-IM" and industry not in IM_CONTRACTOR:
        return IM_TRANSIT_NAMES
    return LINE_NAMES[code]
CLAIM_PREFIX = {"LOB-CP": "PR", "LOB-GL": "GL", "LOB-WC": "WC", "LOB-CA": "AU", "LOB-IM": "IM"}
CAUSE_TO_PERIL = {c: code for line in CAUSES.values() for code, cs in line.items() for c in cs}
# Incurred range (USD) per peril group, so a windshield is never six figures.
LOSS_RANGE = {"PRL-WTR": (2500, 180000), "PRL-WTH": (4000, 260000), "PRL-FIR": (3000, 400000),
              "PRL-CRM": (800, 60000), "PRL-EQB": (2000, 120000), "PRL-OTH": (2000, 90000),
              "PRL-BIT": (5000, 80000), "PRL-LIA": (1500, 250000), "PRL-WKC": (800, 150000),
              "PRL-VEH": (600, 85000), "PRL-MAR": (1500, 60000)}

CONSTRUCTION = ["Frame", "Joisted Masonry", "Non-Combustible", "Masonry Non-Combustible", "Modified Fire Resistive",
                "Fire Resistive", "ISO 2 - Joisted Masonry", "ISO 3 - Non-Combustible", "ISO 6 - Fire Resistive",
                "Masonry", "Tilt-up Concrete", "Metal Building"]
OCCUPANCY = ["Office", "Warehouse", "Light Manufacturing", "Retail Store", "Distribution Center", "Restaurant",
             "Cold Storage", "Machine Shop", "Showroom", "Self Storage", "Mixed Use - Retail/Office", "Garage",
             "Food Processing", "Medical Office", "Vacant"]
INDUSTRY = [("Fabrication", "metal fabrication and powder coating"),
            ("Logistics", "regional warehousing and third-party logistics"),
            ("Foods", "wholesale bakery and food distribution"),
            ("Plastics", "injection-molded plastic components"),
            ("Hardware", "a chain of hardware and building supply stores"),
            ("Printing", "commercial printing and packaging"),
            ("Properties", "a portfolio of light industrial, retail and office buildings"),
            ("Cold Storage", "temperature-controlled storage"),
            ("Restaurants", "a group of casual dining restaurants"),
            ("Equipment Rental", "construction equipment rental yards")]
# Occupancies each kind of insured has (a restaurant group has no machine shop).
IND_OCC = {
    "Fabrication": ["Light Manufacturing"] * 3 + ["Machine Shop"] * 2 + ["Warehouse", "Office"],
    "Logistics": ["Warehouse"] * 4 + ["Distribution Center"] * 3 + ["Office", "Garage"],
    "Foods": ["Food Processing"] * 3 + ["Warehouse", "Distribution Center", "Cold Storage", "Retail Store"],
    "Plastics": ["Light Manufacturing"] * 4 + ["Warehouse", "Office"],
    "Hardware": ["Retail Store"] * 5 + ["Warehouse", "Distribution Center"],
    "Printing": ["Light Manufacturing"] * 4 + ["Warehouse", "Office"],
    "Properties": ["Warehouse", "Light Manufacturing", "Retail Store", "Retail Store", "Mixed Use - Retail/Office",
                   "Office", "Office"],
    "Cold Storage": ["Cold Storage"] * 6 + ["Warehouse"] * 2 + ["Distribution Center", "Office"],
    "Restaurants": ["Restaurant"] * 9 + ["Food Processing", "Office", "Warehouse"],
    "Equipment Rental": ["Garage"] * 2 + ["Warehouse", "Showroom", "Office", "Machine Shop"],
}
SUFFIX = ["Inc.", "LLC", "Holdings LLC", "Corp.", "Group, Inc.", "Co."]
BROKER_WORDS = ["Harborline", "Northgate", "Keystone Row", "Bluefield", "Ridgeway", "Lanternhill", "Copperleaf",
                "Westmark", "Stillwater", "Ironbridge"]
BROKER_KIND = ["Insurance Brokers LLC", "Risk Partners", "Insurance Services, Inc.", "Brokerage Group",
               "Specialty Brokers"]
CARRIERS = ["Example Mutual Insurance Co.", "Sample Indemnity Company", "Placeholder Casualty Insurance Co.",
            "Testbridge Specialty Insurance", "Demo Fire and Marine Insurance Co.", "Mockingbird Assurance Co."]

RISK_NOTES = [
    "Central station fire and burglar alarms at all locations.",
    "Roofs replaced at the two oldest buildings in the last five years.",
    "No locations in FEMA special flood hazard areas per the insured.",
    "Hot work permit program and annual infrared electrical scans in place.",
    "Electrical, plumbing and HVAC updated at most locations since 2010.",
    "Several locations are leased; the leases make the insured responsible for insuring the building.",
    "No hazardous materials stored above incidental amounts.",
    "Recent acquisitions are included in the schedule.",
    "Loss control survey from last year is available on request.",
]
# Notes for the other lines, so a liability-only request carries no wind or flood notes.
LINE_NOTES = {
    "LOB-GL": ["Certificates of insurance are collected from all subcontractors and vendors.",
               "Floors are inspected and logged every two hours during opening hours.",
               "Contracts include hold-harmless wording in the insured's favor."],
    "LOB-WC": ["A safety committee meets monthly and a return-to-work program is in place."],
    "LOB-CA": ["Motor vehicle records are pulled every year for all drivers.",
               "Vehicles are parked overnight in a fenced yard.", "Telematics are installed in every power unit."],
    "LOB-CY": ["Multi-factor authentication is on email and remote access.",
               "Offline backups are tested every quarter.", "All staff take phishing training every year."],
    "LOB-IM": ["Equipment is GPS tracked and stored in a fenced, lit yard.",
               "Equipment is inspected before it leaves the yard."],
}
# Workers compensation safety notes that follow the trade (draw-12 b-extract-r3val-0109:
# forklift operators at a casual dining restaurant group).
WC_TRADE_NOTES = {
    "Restaurants": "Kitchen staff wear non-slip shoes and cut-resistant gloves, and every fryer has a splash guard.",
    "Properties": "Maintenance staff are trained in ladder safety and lockout/tagout every year.",
}
WC_FORKLIFT_NOTE = "Forklift and machine operators are trained and recertified every three years."
# What the payroll of each kind of insured is mostly paid for (workers compensation exposure).
PAYROLL_CLASS = {"Fabrication": "shop and production", "Logistics": "warehouse", "Foods": "production and delivery",
                 "Plastics": "plant and production", "Hardware": "store employees", "Printing": "plant and production",
                 "Properties": "building maintenance", "Cold Storage": "warehouse",
                 "Restaurants": "kitchen and wait staff", "Equipment Rental": "yard and mechanics"}
_DRIVER_TRADES = ("Logistics", "Foods", "Equipment Rental", "Hardware")
# Expected workers compensation claims (medical-only included) per USD 1M of payroll a year,
# from injury rates per 100 full-time workers and typical wages in each class. The loss
# run's claim count and the experience mod follow from it (review round 14: USD 11.7M of
# warehouse payroll, no claims in three years and a debit mod of 1.09).
WC_FREQ = {"Fabrication": 1.0, "Logistics": 1.1, "Foods": 1.0, "Plastics": 0.9, "Hardware": 0.8, "Printing": 0.7,
           "Properties": 0.6, "Cold Storage": 1.1, "Restaurants": 1.2, "Equipment Rental": 0.8}
WC_FREQ_OFFICE, WC_FREQ_DRIVERS = 0.08, 1.0
# Share of workers compensation claims with lost time (the rest are medical-only).
LOST_TIME_SHARE = 0.3
# Total insured value per USD of annual payroll by kind of insured: asset-heavy storage and
# lessors have few staff per dollar of property; restaurants and stores many.
TIV_PER_PAYROLL = {"Fabrication": (4, 10), "Logistics": (6, 16), "Foods": (4, 10), "Plastics": (5, 12),
                   "Hardware": (4, 10), "Printing": (4, 10), "Properties": (40, 110), "Cold Storage": (10, 25),
                   "Restaurants": (1.5, 3.5), "Equipment Rental": (3, 8)}
# States with a named storm (hurricane) deductible on property.
STORM_STATES = {"TX": "Texas", "GA": "Georgia", "NC": "North Carolina"}
# Kind of heavy unit each trade runs, if any (a restaurant group runs no box trucks).
HEAVY_UNITS = {"Logistics": "box trucks", "Foods": "box trucks", "Hardware": "box trucks",
               "Cold Storage": "refrigerated box trucks", "Printing": "box trucks", "Plastics": "box trucks",
               "Fabrication": "flatbed trucks", "Equipment Rental": "flatbed and rollback trucks"}
SPRINKLER = {"yes": ["Y", "Yes", "Full", "100%"], "no": ["N", "No", "None"], "partial": ["P", "Partial"],
             UNKNOWN: ["", "Unk"]}
SPRINKLER_STYLES = [{"yes": "Y", "no": "N", "partial": "P", UNKNOWN: ""},
                    {"yes": "Yes", "no": "No", "partial": "Partial", UNKNOWN: "Unk"},
                    {"yes": "100%", "no": "None", "partial": "Partial", UNKNOWN: ""},
                    {"yes": "Full", "no": "None", "partial": "Partial", UNKNOWN: "Unk"}]


def _agency_email(p: dict, firm: str) -> str:
    """A producer's address at the agency's own domain (first initial and surname), never a personal mailbox."""
    local = re.sub(r"[^a-z]", "", (p["first"][0] + p["last"]).lower())
    words = [w for w in re.sub(r"[^a-z ]", "", firm.lower()).split()
             if w not in ("insurance", "agency", "brokers", "brokerage", "services", "group", "inc", "llc", "and", "the")]
    return f"{local}@{''.join(words[:2]) or 'agency'}.example.com"


@lru_cache(maxsize=None)
def _taxonomy(name: str) -> dict:
    data = json.loads((TAXONOMY_DIR / f"{name}.json").read_text(encoding="utf-8"))
    return {lab["code"]: lab for lab in data["labels"]}


def _money(v: float) -> str:
    return f"{v:.2f}"


def _poisson(rng: random.Random, lam: float) -> int:
    if lam <= 0:
        return 0
    if lam > 30:
        return max(0, round(rng.gauss(lam, lam ** 0.5)))
    limit, k, p = 2.718281828459045 ** -lam, 0, rng.random()
    while p > limit:
        k += 1
        p *= rng.random()
    return k


def _round_to(v: float, step: int) -> float:
    return float(max(step, int(round(v / step)) * step))


# ------------------------------------------------------------- the packet

# Storeys by occupancy: industrial and food buildings are low-rise; offices can be taller.
_LOW_RISE = {"Warehouse", "Distribution Center", "Cold Storage", "Light Manufacturing", "Machine Shop", "Garage",
             "Food Processing", "Showroom", "Self Storage"}
# Construction class: highest storey count and earliest year it is plausible for.
_CONSTRUCTION_LIMITS = {
    "Frame": (3, 1900), "Joisted Masonry": (4, 1900), "ISO 2 - Joisted Masonry": (4, 1900), "Masonry": (4, 1900),
    "Non-Combustible": (4, 1950), "ISO 3 - Non-Combustible": (4, 1950), "Masonry Non-Combustible": (6, 1940),
    "Modified Fire Resistive": (12, 1930), "Fire Resistive": (20, 1925), "ISO 6 - Fire Resistive": (20, 1925),
    "Tilt-up Concrete": (2, 1965), "Metal Building": (2, 1960),
}


# Contents as a share of the building value by occupancy: stock and machinery in plants,
# stores and warehouses, little in offices. A landlord insures no tenant contents.
CONTENTS_SHARE = {"Retail Store": (0.4, 1.2), "Light Manufacturing": (0.5, 1.5), "Machine Shop": (0.5, 1.5),
                  "Food Processing": (0.5, 1.4), "Warehouse": (0.3, 1.5), "Distribution Center": (0.3, 1.5),
                  "Cold Storage": (0.5, 1.5), "Office": (0.1, 0.3), "Restaurant": (0.2, 0.5), "Showroom": (0.3, 1.0),
                  "Garage": (0.2, 0.8), "Mixed Use - Retail/Office": (0.1, 0.4), "Medical Office": (0.2, 0.6),
                  "Self Storage": (0.02, 0.08)}
# Floor area per storey (sq ft) and replacement cost per sq ft (USD) by occupancy, with a
# factor for the construction class.
FLOOR_AREA = {"Office": (6000, 22000), "Warehouse": (30000, 180000), "Light Manufacturing": (20000, 120000),
              "Retail Store": (6000, 40000), "Distribution Center": (60000, 300000), "Restaurant": (3500, 8000),
              "Cold Storage": (25000, 150000), "Machine Shop": (8000, 40000), "Showroom": (6000, 25000),
              "Self Storage": (30000, 90000), "Mixed Use - Retail/Office": (5000, 15000), "Garage": (5000, 20000),
              "Food Processing": (20000, 100000), "Medical Office": (5000, 15000), "Vacant": (5000, 40000)}
COST_PSF = {"Office": (180, 320), "Warehouse": (70, 130), "Light Manufacturing": (100, 180),
            "Retail Store": (120, 220), "Distribution Center": (80, 140), "Restaurant": (250, 450),
            "Cold Storage": (150, 260), "Machine Shop": (100, 170), "Showroom": (140, 240), "Self Storage": (50, 90),
            "Mixed Use - Retail/Office": (170, 280), "Garage": (80, 140), "Food Processing": (170, 300),
            "Medical Office": (250, 400), "Vacant": (60, 120)}
CONSTRUCTION_COST = {"Frame": 0.85, "Metal Building": 0.8, "Tilt-up Concrete": 0.95, "Fire Resistive": 1.15,
                     "Modified Fire Resistive": 1.1, "ISO 6 - Fire Resistive": 1.15}
# Neighbouring states in the address list (each state has one town), and the trades that
# run locations nationally.
STATE_CLUSTERS = [("OH", "PA"), ("GA", "NC"), ("AZ", "CO"), ("TX",), ("WA",), ("IL",), ("MN",)]
NATIONAL_TRADES = ("Logistics", "Properties", "Cold Storage", "Hardware")


def _stories(rng: random.Random, occ: str) -> int:
    if occ in _LOW_RISE:
        return rng.choice([1, 1, 1, 1, 2])
    if occ in ("Retail Store", "Restaurant", "Vacant"):
        return rng.choice([1, 1, 1, 2])
    if occ == "Mixed Use - Retail/Office":
        return rng.choice([2, 2, 3, 4])
    return rng.choice([1, 1, 2, 2, 3, 4, 5, 6])


# What each insured mainly does: most rows of its schedule are these occupancies, and the
# rest are a few support sites (draw-5 reviewer Q, b-code-r3train-0461: a "group of casual
# dining restaurants" with 7 restaurants of 13 and a food plant holding half the values).
CORE_OCC = {"Fabrication": {"Light Manufacturing", "Machine Shop"},
            "Logistics": {"Warehouse", "Distribution Center"},
            "Foods": {"Food Processing", "Distribution Center"},
            "Plastics": {"Light Manufacturing"}, "Hardware": {"Retail Store"},
            "Printing": {"Light Manufacturing"}, "Cold Storage": {"Cold Storage"},
            "Restaurants": {"Restaurant"}, "Equipment Rental": {"Garage", "Showroom"}}
# How the broker names a support site in the covering email.
SUPPORT_NAME = {"Office": "the head office", "Warehouse": "a central warehouse", "Distribution Center":
                "a distribution center", "Cold Storage": "a cold store", "Retail Store": "a retail outlet",
                "Machine Shop": "a repair shop", "Garage": "a truck garage", "Showroom": "a showroom",
                "Food Processing": "a production plant"}
_INDUSTRIAL = {"Warehouse", "Distribution Center", "Light Manufacturing", "Machine Shop", "Food Processing",
               "Cold Storage"}


def _occupancies(rng: random.Random, n: int, industry: str) -> list[str]:
    """One occupancy per row: the insured's own operations, plus at most a few support sites,
    each kind once. A lessor portfolio mixes freely and sometimes has a vacant building."""
    pool = IND_OCC[industry]
    if industry not in CORE_OCC:
        occs = [rng.choice(pool) for _ in range(n)]
        if rng.random() < 0.25:
            occs[rng.randrange(1, n)] = "Vacant"
        return occs
    core = [o for o in pool if o in CORE_OCC[industry]]
    support = sorted({o for o in pool if o not in CORE_OCC[industry]})
    k = rng.choice([0, 1, 1]) if n < 8 else rng.randint(1, min(3, len(support), max(1, n // 5)))
    occs = rng.sample(support, k) + [rng.choice(core) for _ in range(n - k)]
    rng.shuffle(occs)
    return occs


def _support_phrase(locs: list[dict], industry: str) -> str:
    """", including a commissary kitchen and the head office" for the support sites, or ""."""
    names = []
    for r in locs:
        occ = r["occupancy"]
        if industry in CORE_OCC and occ not in CORE_OCC[industry] and occ != "Vacant":
            name = ("a commissary kitchen" if industry == "Restaurants" and occ == "Food Processing" else
                    "a bakery outlet store" if industry == "Foods" and occ == "Retail Store" else SUPPORT_NAME[occ])
            if name not in names:
                names.append(name)
    if not names:
        return ""
    return ", including " + (names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1])


def _construction(rng: random.Random, stories: int, occ: str = "") -> tuple[str, int]:
    # No wood-frame plants or warehouses (draw-5 reviewer Q: Frame powder-coating plants and a
    # USD 32.75M Frame warehouse).
    fits = [c for c in CONSTRUCTION if _CONSTRUCTION_LIMITS[c][0] >= stories
            and not (c == "Frame" and occ in _INDUSTRIAL)]
    c = rng.choice(fits)
    return c, rng.randint(max(1928, _CONSTRUCTION_LIMITS[c][1]), 2022)


def _states_for(rng: random.Random, industry: str) -> set[str]:
    """States an insured's locations sit in: regional businesses cluster in one or two
    neighbouring states, national ones spread wider (review round 14: six restaurants in six
    distant states)."""
    if industry in NATIONAL_TRADES and rng.random() < 0.6:
        return set(rng.sample(sorted(s for c in STATE_CLUSTERS for s in c), rng.randint(3, 6)))
    cluster = rng.choice(STATE_CLUSTERS)
    return set(rng.sample(cluster, min(len(cluster), rng.choice([1, 2]))))


def _locations(rng: random.Random, n: int, industry: str) -> list[dict]:
    rows = []
    used = set()
    states = _states_for(rng, industry)
    occs = _occupancies(rng, n, industry)
    for i in range(n):
        while True:
            a = us_address(rng)
            addr = f"{a['line1']}, {a['city']}, {a['state']} {a['zip']}"
            if a["state"] in states and addr not in used:
                used.add(addr)
                break
        occ = occs[i]
        # Support sites (a head office, a commissary) are smaller than the operating sites
        # and earn little business income of their own (draw-5 reviewer Q: the largest BI at
        # an office; a five-storey office for a restaurant group).
        support = industry in CORE_OCC and occ not in CORE_OCC[industry]
        stories = min(_stories(rng, occ), 2) if support else _stories(rng, occ)
        construction, year = _construction(rng, stories, occ)
        # Building value is floor area times a replacement cost per square foot, so a
        # six-storey office is never valued like a corner shop (review round 14).
        lo_a, hi_a = FLOOR_AREA.get(occ, (6000, 40000))
        if support:
            lo_a, hi_a = lo_a * 0.5, hi_a * 0.5
        lo_r, hi_r = COST_PSF.get(occ, (90, 180))
        building = _round_to(rng.uniform(lo_a, hi_a) * stories * rng.uniform(lo_r, hi_r)
                             * CONSTRUCTION_COST.get(construction, 1.0), 1000)
        lo_c, hi_c = (0.0, 0.05) if industry == "Properties" else CONTENTS_SHARE.get(occ, (0.1, 0.6))
        contents = 0.0 if occ == "Vacant" else _round_to(building * rng.uniform(lo_c, hi_c), 1000)
        lo_b, hi_b, none_b = (0.0, 0.08, 0.35) if support else (0.1, 0.4, 0.04)
        bi = (0.0 if occ == "Vacant" or rng.random() < none_b
              else _round_to(building * rng.uniform(max(lo_b, 0.02), hi_b), 1000))
        # A large plant is sprinklered (draw-5 reviewer Q: an unsprinklered USD 80M plant).
        spr = ["yes", "yes", "yes", "partial"] if building > 15_000_000 else ["yes", "yes", "no", "partial"]
        rows.append({"addr": a, "address": addr, "construction": construction, "occupancy": occ,
                     "year_built": str(year), "stories": str(stories),
                     "sprinklered": rng.choice(spr) if rng.random() > 0.05 else UNKNOWN,
                     "building": building, "contents": contents, "bi": bi})
    if industry in CORE_OCC:
        top = max((r["bi"] for r in rows if r["occupancy"] in CORE_OCC[industry]), default=0.0)
        for r in rows:
            if r["occupancy"] not in CORE_OCC[industry] and r["bi"] > 0.5 * top:
                r["bi"] = _round_to(0.5 * top, 1000)
    return rows


# Months a weather peril happens in (review round 13: frozen pipes in July).
CAUSE_SEASON = {"PRL-WTH-08": {12, 1, 2, 3}, "PRL-WTH-06": {12, 1, 2, 3}, "PRL-WTH-04": {3, 4, 5, 6, 7, 8},
                "PRL-WTH-05": {4, 5, 6, 7, 8, 9}}
# Causes whose wording names the season, under a code that has none (review round 14: ice in June).
CAUSE_MONTHS = {"Customer slipped on ice at entrance": {11, 12, 1, 2, 3}}
# Months each weather peril happens in, by state of the schedule (draw-5 reviewer Q: hail on
# 2 March in Minnesota). A state missing from a table never has that loss (no snow-load
# collapse in Texas). Hail follows the spring storm season in the south and summer in the north.
_FREEZE = {"MN": {11, 12, 1, 2, 3}, "CO": {11, 12, 1, 2, 3}, "WA": {12, 1, 2}, "IL": {12, 1, 2, 3},
           "OH": {12, 1, 2, 3}, "PA": {12, 1, 2, 3}, "NC": {12, 1, 2}, "GA": {12, 1, 2}, "TX": {1, 2},
           "AZ": {12, 1}}
STATE_SEASON = {
    "PRL-WTH-04": {"MN": {5, 6, 7, 8}, "CO": {5, 6, 7, 8}, "IL": {4, 5, 6, 7, 8}, "OH": {5, 6, 7, 8},
                   "PA": {5, 6, 7, 8}, "WA": {5, 6}, "TX": {3, 4, 5, 6}, "GA": {3, 4, 5, 6}, "NC": {4, 5, 6, 7},
                   "AZ": {7, 8, 9}},
    "PRL-WTH-05": {s: ({6, 7, 8, 9} if s == "AZ" else {4, 5, 6, 7, 8, 9} if s in ("TX", "GA", "NC")
                       else {5, 6, 7, 8, 9}) for s in _FREEZE},
    "PRL-WTH-06": {"MN": {12, 1, 2, 3}, "CO": {12, 1, 2, 3}, "WA": {12, 1, 2}, "IL": {12, 1, 2, 3},
                   "OH": {12, 1, 2, 3}, "PA": {12, 1, 2, 3}, "NC": {1, 2}},
    "PRL-WTH-08": _FREEZE,
    "Customer slipped on ice at entrance": _FREEZE,
}


def _season_table(cause: str, code: str) -> dict | None:
    return STATE_SEASON.get(cause, STATE_SEASON.get(code))


def _fits_locations(cause: str, locs: list[dict] | None, code: str = "") -> bool:
    need = CAUSE_LOCS.get(cause)
    if locs is not None and need is not None and not any(need(r) for r in locs):
        return False
    table = _season_table(cause, code)
    return table is None or locs is None or any(r["addr"]["state"] in table for r in locs)


def _loss_season(rng: random.Random, cause: str, code: str, locs: list[dict] | None) -> set | None:
    """Months the loss can happen in: from a schedule state where the peril occurs."""
    table = _season_table(cause, code)
    if table is None or not locs:
        return CAUSE_MONTHS.get(cause, CAUSE_SEASON.get(code))
    states = sorted({r["addr"]["state"] for r in locs if r["addr"]["state"] in table})
    return table[rng.choice(states)] if states else CAUSE_MONTHS.get(cause, CAUSE_SEASON.get(code))


def _settle_days(code: str, incurred: float) -> int:
    """Fewest days from loss to closure: cumulative trauma claims run for a year, large
    claims for six months, and nothing closes inside two months."""
    return 365 if code == "PRL-WKC-02" else 180 if incurred > 50000 else 60


def _losses(rng: random.Random, line: str, terms: list[_dt.date], valuation: _dt.date, n: int,
            used_dates: set, until: _dt.date | None = None, industry: str = "", locs: list[dict] | None = None,
            budget: float | None = None, lost_time: bool = False, used_causes: dict | None = None) -> list[dict]:
    """Loss rows for one run. `budget` caps total incurred so the losses fit the premium
    (review round 13: $1.69M incurred against an $87,900 expiring premium)."""
    out = []
    causes = {code: [c for c in cs if industry in CAUSE_TRADES.get(c, (industry,)) and _fits_locations(c, locs, code)]
              for code, cs in CAUSES[line].items()}
    causes = {code: cs for code, cs in causes.items() if cs}
    codes = sorted(causes)
    weights = [3 if c in ("PRL-WTR-01", "PRL-LIA-01", "PRL-WKC-01", "PRL-VEH-01", "PRL-WTH-04") else 1 for c in codes]
    start, end = terms[0], min(valuation - _dt.timedelta(days=10), until or valuation)
    hyphen = rng.choice(["-", ""])
    used_causes = {} if used_causes is None else used_causes   # shared by the runs of one packet
    drafts = []
    for _ in range(n):
        code = rng.choices(codes, weights=weights, k=1)[0]
        cap = max(3, n // 3)
        if all(used_causes.get(c, 0) >= cap for c in causes[code]):
            # every wording of this peril is used up: another peril (a code with one wording, such
            # as ice slips, gave four rows in eleven)
            room = [(c, w) for c, w in zip(codes, weights) if any(used_causes.get(x, 0) < cap for x in causes[c])]
            if room:
                code = rng.choices([c for c, _ in room], weights=[w for _, w in room], k=1)[0]
        least = min(used_causes.get(c, 0) for c in causes[code])
        fresh = [c for c in causes[code] if used_causes.get(c, 0) == least]
        # Adjusters word each loss their own way: repeats are the exception.
        # No wording more than max(3, n // 3) times in one run (review round 13 rule, broken by one
        # 1.7.3 item: four "slipped on ice" rows in eleven).
        pool = fresh if rng.random() < 0.85 else [c for c in causes[code] if used_causes.get(c, 0) < max(3, n // 3)]
        cause = rng.choice(pool or fresh)
        used_causes[cause] = used_causes.get(cause, 0) + 1
        season = _loss_season(rng, cause, code, locs)
        span = max(1, (end - start).days)
        fit = [start + _dt.timedelta(days=k) for k in range(span + 1)
               if (start + _dt.timedelta(days=k)).month in season
               and start + _dt.timedelta(days=k) not in used_dates] if season is not None else []
        if fit:
            d = rng.choice(fit)
            used_dates.add(d)
        else:
            for tries in range(200):
                d = start + _dt.timedelta(days=rng.randint(0, span))
                if d not in used_dates and (season is None or d.month in season or tries >= 150):
                    used_dates.add(d)
                    break
        lo, hi = CAUSE_RANGE.get(cause, LOSS_RANGE[code[:7]])
        if lost_time:
            lo = max(lo, 3000)
        elif line == "LOB-WC" and rng.random() < 0.65:
            # Most workers compensation claims are medical-only and small.
            lo, hi = 250, 4500
        incurred = round(rng.uniform(lo, hi) * (0.4 if rng.random() < 0.5 else 1.0), 2)
        incurred = max(lo * 0.4, incurred)
        drafts.append({"date": d, "cause": cause, "code": code, "incurred": incurred, "floor": lo * 0.4})
    if budget is not None and drafts and sum(x["incurred"] for x in drafts) > budget:
        f = budget / sum(x["incurred"] for x in drafts)
        for x in drafts:
            x["incurred"] = round(max(x["floor"], x["incurred"] * f), 2)
        while len(drafts) > 1 and sum(x["incurred"] for x in drafts) > budget * 1.15:
            big = max(drafts, key=lambda x: x["incurred"])
            drafts.remove(big)
            used_dates.discard(big["date"])
    for x in drafts:
        d, cause, code, incurred = x["date"], x["cause"], x["code"], x["incurred"]
        whole = rng.random() < 0.5
        if whole:
            incurred = float(max(1, round(incurred)))
        age = (valuation - d).days
        # Status follows the claim's age at the valuation (draw-12 b-extract-r3val-0109: a repetitive
        # strain claim closed with 122,481.47 paid 14 days after the loss).
        settle = _settle_days(code, incurred)
        if age > 420:
            p_close = 1.0
        elif age < settle:
            p_close = 0.0
        else:
            p_close = 0.35 + 0.55 * (age - settle) / max(1, 420 - settle)
        if rng.random() < p_close:
            status = "closed" if rng.random() < 0.93 else "reopened"
        else:
            status = "open"
        if status == "closed":
            paid, reserved = incurred, 0.0
        elif status == "reopened":
            paid = round(incurred * rng.uniform(0.5, 0.9), 0 if whole else 2)
            reserved = round(incurred - paid, 2)
        elif line == "LOB-WC" and age > 30:
            # An open workers compensation claim a month old has medical bills and, on a lost-time
            # claim, weekly indemnity paid (two lost-time claims showed 0.00 after 3 to 4 months).
            cap = min(0.6, max(0.15, age / 300))
            paid = max(1.0 if whole else 0.01, round(incurred * rng.uniform(0.3 * cap, cap), 0 if whole else 2))
            reserved = round(incurred - paid, 2)
        else:
            cap = min(0.6, age / 240)
            paid = round(incurred * rng.uniform(0.0, cap), 0 if whole else 2) if rng.random() < 0.7 else 0.0
            reserved = round(incurred - paid, 2)
        out.append({"date": d, "cause": cause, "code": code, "paid": paid, "reserved": reserved, "status": status,
                    "line": line, "claim": f"{CLAIM_PREFIX[line]}{hyphen}{rng.randint(100000, 999999)}",
                    "whole": whole})
    return out


def _sov_doc(rng: random.Random, locs: list[dict], thousands: bool, layout: str, broken: bool, subtotals: bool,
             stale_total: bool, insured: str) -> tuple[str, list[str], list[float]]:
    """Render the schedule of values. Returns (body, protect strings, printed totals, printed order)."""
    k = 1000.0 if thousands else 1.0

    def val(v: float) -> str:
        if thousands:
            return f"{v / 1000:,.0f}"
        return rng.choice([f"{v:,.0f}", f"${v:,.0f}"]) if layout != "abbrev" else f"{v:,.0f}"

    # One sprinkler convention per schedule; sometimes the last rows (sites added from
    # another spreadsheet) use a second one (draw-6 reviewer U: seven conventions in eight rows).
    styles = rng.sample(SPRINKLER_STYLES, 2)
    cut = rng.randint(max(1, len(locs) - 4), len(locs)) if len(locs) > 4 and rng.random() < 0.3 else len(locs)
    sprink = {i: (styles[0] if i < cut else styles[1])[r["sprinklered"]] for i, r in enumerate(locs)}
    numbering = rng.choice(["plain", "pad"])
    for i, r in enumerate(locs):
        r["location_number"] = str(i + 1) if numbering == "plain" else f"{i + 1:03d}"
    if layout == "abbrev":
        headers = ["Loc", "Address", "Const", "Occ", "Yr", "Stry", "Spr", "Bldg", "BPP", "BI/EE", "TIV"]
    else:
        headers = ["Loc #", "Street Address", "Construction", "Occupancy", "Year Built", "Stories", "Sprinklered",
                   "Building", "Contents", "Business Income", "Total TIV"]
    rows: list[list[str]] = []
    protect: list[str] = []
    shown = []
    for i, r in enumerate(locs):
        cells = [r["location_number"], r["address"], r["construction"], r["occupancy"],
                 r["year_built_shown"], r["stories_shown"], sprink[i], val(r["building_shown"]),
                 val(r["contents_shown"]), val(r["bi_shown"]),
                 val(r["building_shown"] + r["contents_shown"] + r["bi_shown"])]
        shown.append(cells)
        protect += [c for c in cells if c]
    totals = [sum(r["building_shown"] for r in locs), sum(r["contents_shown"] for r in locs),
              sum(r["bi_shown"] for r in locs)]
    if stale_total:
        # A total carried over from last year's schedule: it disagrees with the rows.
        totals = [_round_to(t * rng.uniform(0.86, 0.97), 1000) for t in totals]
    order = list(range(len(locs)))
    if subtotals:
        order = []
        by_state: dict[str, list[int]] = {}
        for i, r in enumerate(locs):
            by_state.setdefault(r["addr"]["state"], []).append(i)
        for st in sorted(by_state):
            idx = by_state[st]
            order += idx
            rows.extend(shown[i] for i in idx)
            b = sum(locs[i]["building_shown"] for i in idx)
            c = sum(locs[i]["contents_shown"] for i in idx)
            e = sum(locs[i]["bi_shown"] for i in idx)
            rows.append(["", f"Subtotal {st} ({len(idx)} locations)", "", "", "", "", "", val(b), val(c), val(e),
                         val(b + c + e)])
    else:
        rows.extend(shown)
    rows.append(["", "TOTAL", "", "", "", "", "", val(totals[0]), val(totals[1]), val(totals[2]), val(sum(totals))])
    table = render_table(headers, rows)
    if broken:
        # Broken alignment from a spreadsheet pasted as text: padding is lost on some lines.
        lines = table.splitlines()
        out = [lines[0], lines[1]]
        for ln in lines[2:]:
            if rng.random() < 0.5:
                ln = " | ".join(c.strip() for c in ln.split(" | "))
            out.append(ln)
        table = "\n".join(out)
    unit = "Values in USD 000s (thousands)" if thousands else "Values in USD"
    head = rng.choice([f"STATEMENT OF VALUES - {insured}", f"Schedule of Values: {insured}",
                       f"{insured} - SOV for new business submission"])
    note = rng.choice(["Values per insured; not appraised.", "Replacement cost values as provided by the insured.",
                       "Business income is 12 months BI/EE.", ""])
    body = f"{head}\n{unit}\n\n{table}\n" + (f"\n{note}" if note else "")
    protect += [str(int(k))]
    return body, protect, totals, order


def _loss_run_doc(rng: random.Random, carrier: str, line: str, insured: str, terms: list[_dt.date],
                  valuation: _dt.date, losses: list[dict], dstyle: str, policy: str,
                  lost_time: bool = False) -> tuple[str, list[str]]:
    lname = LINE_LABEL[line]
    hdr = [f"{carrier}", f"LOSS RUN REPORT - {lname.upper()}", f"Named insured: {insured}",
           f"Policy: {policy}   Terms: {fmt_date(terms[0], dstyle)} to "
           f"{fmt_date(terms[-1].replace(year=terms[-1].year + 1), dstyle)}",
           f"Valued as of: {fmt_date(valuation, dstyle)}"]
    if lost_time:
        hdr.append("Claims shown: lost-time (indemnity) claims only; medical-only claims are not listed.")
    protect = [f"Valued as of: {fmt_date(valuation, dstyle)}", f"Policy: {policy}"]
    if not losses:
        body = "\n".join(hdr) + "\n\nNo claims reported for the policy terms shown.\n"
        return body, protect
    rows = []
    house = sum(map(ord, carrier))
    words = [{"closed": "Closed", "open": "Open", "reopened": "Reopened"},
             {"closed": "CLOSED", "open": "OPEN", "reopened": "REOPEN"},
             {"closed": "C", "open": "O", "reopened": "R"}][house % 3]
    sign = "$" if house % 2 else ""
    cents = not all(ls["whole"] for ls in losses)

    def shown(v: float) -> str:
        return f"{sign}{v:,.2f}" if cents else f"{sign}{v:,.0f}"
    for ls in sorted(losses, key=lambda x: (x["claim"])):
        term_start = max(t for t in terms if t <= ls["date"])
        paid_s = shown(ls["paid"])
        res_s = shown(ls["reserved"])
        inc_s = shown(ls["paid"] + ls["reserved"])
        dl = fmt_date(ls["date"], dstyle)
        st = words[ls["status"]]
        ls["status_shown"] = st
        rows.append([ls["claim"], f"{term_start.year}-{term_start.year + 1}", dl, ls["cause"], st, paid_s, res_s,
                     inc_s])
        # The space before each amount is protected too: OCR noise must not glue a stray
        # character onto a small amount (".406.00").
        protect += [ls["claim"], dl, ls["cause"], st, paid_s, res_s, inc_s, f" {paid_s}", f" {res_s}", f" {inc_s}"]
    table = render_table(["Claim No", "Term", "Date of Loss", "Description", "Status", "Paid", "Reserve",
                          "Incurred"], rows)
    tp = sum(x["paid"] for x in losses)
    tr = sum(x["reserved"] for x in losses)
    foot = f"Claims: {len(losses)}   Total paid: {tp:,.2f}   Total reserve: {tr:,.2f}"
    # Summary by policy term, as carrier loss runs print it (terms with no claims included).
    summ = []
    for t in terms:
        inside = [x for x in losses if max(u for u in terms if u <= x["date"]) == t]
        p_ = sum(x["paid"] for x in inside)
        r_ = sum(x["reserved"] for x in inside)
        summ.append([f"{t.year}-{t.year + 1}", str(len(inside)), f"{p_:,.2f}", f"{r_:,.2f}", f"{p_ + r_:,.2f}"])
    summary = render_table(["Term", "Claims", "Paid", "Reserve", "Incurred"], summ)
    return ("\n".join(hdr) + "\n\nSUMMARY BY TERM\n" + summary + "\n\nCLAIM DETAIL\n" + table + "\n\n" + foot + "\n",
            protect)


def _build(rng: random.Random) -> dict:
    ins_word, ops = rng.choice(INDUSTRY)
    ins_surname = rng.choice(SURNAMES)
    insured = f"{ins_surname} {ins_word} {rng.choice(SUFFIX)}"
    broker_firm = f"{rng.choice(BROKER_WORDS)} {rng.choice(BROKER_KIND)}"
    producer = _other_person(rng, ins_surname)
    # never "From: Kit ... Hi Kit" (review round 19, b-code reviewer AE): the underwriter has
    # another first name as well as another surname
    underwriter = _other_person(rng, ins_surname, producer["last"], first_avoid=(producer["first"],))
    eff = _dt.date(2026, rng.choice([1, 3, 4, 6, 7, 9, 10, 12]), 1)
    # brokers send submissions and corrections on business days (review round 19: Sunday emails
    # saying "this morning")
    received = next_business_day(eff - _dt.timedelta(days=rng.randint(25, 75)))
    corrected = next_business_day(received + _dt.timedelta(days=3))
    dstyle = date_style(rng)
    noise_ops: list[str] = []

    # Lines requested: property first in most packets; multi-line in about 40%.
    primary = "LOB-CP" if rng.random() < 0.85 else rng.choice(
        ["LOB-GL", "LOB-IM"] if ins_word in IM_TRADES else ["LOB-GL"])
    lines = [primary]
    if rng.random() < 0.40:
        extra = [x for x in ADD_ON_LINES if x != primary]
        if ins_word not in IM_TRADES:
            extra = [x for x in extra if x != "LOB-IM"]
        lines += rng.sample(extra, rng.choice([1, 1, 2]))
        if "LOB-UMB" in lines and "LOB-GL" not in lines:
            # An umbrella sits over primary liability, so the GL is marketed with it.
            lines.insert(lines.index("LOB-UMB"), "LOB-GL")
    requested = sorted(set(lines))
    written = [rng.choice(_line_names(c, ins_word)) for c in lines]
    joiner = rng.choice([", ", " / ", "; "]) if len(written) > 2 else rng.choice([", ", " and ", " / "])
    lob_written = joiner.join(written)
    # Lines on the expiring program the broker is not marketing now (lob distractors).
    elsewhere = [x for x in ("LOB-CA", "LOB-WC", "LOB-GL", "LOB-UMB") if x not in requested
                 and (x != "LOB-UMB" or "LOB-GL" in requested)]
    kept_elsewhere = rng.sample(elsewhere, min(len(elsewhere), rng.choice([0, 1, 1, 2])))
    if ins_word == "Equipment Rental" and "LOB-IM" not in requested:
        # A rental fleet sits on an inland marine form; when it is not marketed here the
        # broker says it stays with the incumbent (review round 14).
        kept_elsewhere.append("LOB-IM")

    n_loc = 5 + int(rng.betavariate(1.5, 2.6) * 35)
    locs = _locations(rng, n_loc, ins_word)
    tiv_rows = sum(r["building"] + r["contents"] + r["bi"] for r in locs)
    exposure = _exposures(rng, ins_word, n_loc, tiv_rows, requested, kept_elsewhere,
                          sum(r["bi"] for r in locs))
    premiums = exposure["premiums"]
    for r in locs:
        r["year_built_shown"] = r["year_built"] if rng.random() > 0.06 else ""
        r["stories_shown"] = r["stories"] if rng.random() > 0.05 else ""
        r["building_shown"], r["contents_shown"], r["bi_shown"] = r["building"], r["contents"], r["bi"]
    thousands = rng.random() < 0.22
    layout = rng.choice(["classic", "abbrev"])
    broken = rng.random() < 0.25
    subtotals = n_loc >= 8 and rng.random() < 0.35
    stale_total = rng.random() < 0.15

    # Correction by the broker after the SOV was sent.
    correction = None
    if rng.random() < 0.22:
        i = rng.randrange(n_loc)
        fld = rng.choice(["building", "contents", "bi"]) if locs[i]["contents"] and locs[i]["bi"] else "building"
        old = locs[i][fld]
        new = _round_to(old * rng.choice([rng.uniform(0.6, 0.9), rng.uniform(1.1, 1.6)]), 1000)
        if new != old:
            # The SOV shows the old value (the *_shown copy); gold carries the corrected one.
            correction = {"index": i, "field": fld, "old": old, "new": new}
            locs[i][fld] = new

    # Loss runs: per line on the expiring program, at most two documents.
    years = rng.choice([3, 4, 5, 5])
    terms = [_dt.date(eff.year - years + j, eff.month, 1) for j in range(years)]
    valuation_base = received - _dt.timedelta(days=rng.randint(5, 50))
    run_lines = [x for x in requested if x in LOSS_RUN_LINES] or ["LOB-CP"]
    # One or two loss-run documents: each of the first two requested lines with a loss
    # history gets its own run; a single line sometimes has the prior carrier's run too.
    two = len(run_lines) >= 2 or rng.random() < 0.45
    if two and len(run_lines) == 1:
        split = rng.randint(1, years - 1)
        run_specs = [(run_lines[0], terms[split:], None), (run_lines[0], terms[:split], terms[split])]
    elif two:
        run_specs = [(run_lines[0], terms, None), (run_lines[1], terms, None)]
    else:
        run_specs = [(run_lines[0], terms, None)]
    used_dates: set = set()
    runs = []
    # Context budget (spec rule 6): input plus output must stay well inside the
    # 12,000-token case limit with the system prompt, so long schedules carry
    # fewer loss rows. About 160 tokens per location and 115 per loss row.
    loss_budget = min(30, max(0, (7600 - 160 * n_loc) // 115))
    # Workers compensation claims follow the payroll (review round 14). A run whose
    # expected count does not fit the budget is left to follow from the incumbent.
    # A large payroll's carrier run lists lost-time claims only, as carriers often print for
    # brokers; medical-only claims are left off and the header says so.
    wc_n = None
    wc_lost_time = False
    wc_spec = next((s for s in run_specs if s[0] == "LOB-WC"), None)
    if wc_spec:
        expected = exposure["wc_freq"] * len(wc_spec[1])
        if expected > 0.8 * min(24, max(0, loss_budget - 2)):
            expected *= LOST_TIME_SHARE
            wc_lost_time = True
        wc_n = min(_poisson(rng, expected), 24, max(0, loss_budget - 2))
        if wc_n < 0.4 * expected:
            run_specs = [s for s in run_specs if s[0] != "LOB-WC"]
            wc_n = None
        else:
            loss_budget -= wc_n
    carriers = rng.sample(CARRIERS, 2)
    used_causes: dict = {}
    # An older valuation on one run, drawn once per packet so its share does not follow the
    # number of runs (and so the multi-line class; review round 19): the second run when
    # there are two, else the only run, which then predates the email by months.
    mismatch_run = (1 if len(run_specs) > 1 else 0) if rng.random() < 0.35 else None
    for j, (line, rterms, until) in enumerate(run_specs):
        if line == "LOB-WC":
            n = wc_n
        else:
            n = 0 if rng.random() < 0.08 else min(30, int(rng.betavariate(1.4, 2.6) * (22 if j == 0 else 12)))
            n = min(n, loss_budget)
            loss_budget -= n
        if j == mismatch_run:
            val_d = valuation_base - _dt.timedelta(days=rng.randint(20, 120))
            noise_ops.append("valuation_date_mismatch")
        else:
            val_d = valuation_base
        budget = premiums[line] * len(rterms) * rng.uniform(0.45, 1.3)
        lost_time = line == "LOB-WC" and wc_lost_time
        runs.append({"line": line, "carrier": carriers[j], "valuation": val_d, "terms": rterms,
                     "policy": f"{rng.choice(POLICY_PREFIX[line])}{rng.randint(1000000, 9999999)}",
                     "lost_time": lost_time,
                     "losses": _losses(rng, line, rterms, val_d, n, used_dates, until, ins_word, locs, budget,
                                       lost_time, used_causes)})

    # An updated valuation of the first run (later date wins).
    reval = None
    if runs[0]["losses"] and rng.random() < 0.18:
        later = runs[0]["valuation"] + _dt.timedelta(days=rng.randint(20, 60))
        old_losses = [dict(x) for x in runs[0]["losses"]]
        new_losses = [dict(x) for x in runs[0]["losses"]]
        changed = []
        for x in new_losses:
            if x["status"] == "open" and rng.random() < 0.7:
                step = round(x["reserved"] * rng.uniform(0.2, 0.9), 0 if x["whole"] else 2)
                ripe = (later - x["date"]).days >= _settle_days(x["code"], x["paid"] + x["reserved"])
                if rng.random() < 0.4 and ripe:
                    x["paid"], x["reserved"], x["status"] = round(x["paid"] + x["reserved"], 2), 0.0, "closed"
                else:
                    x["paid"], x["reserved"] = round(x["paid"] + step, 2), round(x["reserved"] - step, 2)
                changed.append(x["claim"])
        if not changed:
            x = new_losses[rng.randrange(len(new_losses))]
            x["status"], x["reserved"] = "reopened", float(round(rng.uniform(2000, 15000)))
            changed.append(x["claim"])
        reval = {"valuation": later, "old": old_losses, "new": new_losses, "changed": changed}
        runs[0]["losses_final"] = new_losses
    for r in runs:
        r.setdefault("losses_final", r["losses"])
    wc_run = next((r for r in runs if r["line"] == "LOB-WC"), None)
    if wc_run and "LOB-WC" in requested:
        _fit_mod(rng, exposure, premiums, wc_run)

    # Packet shape: 3 to 5 documents. Extras (a correction, an updated valuation
    # or a duplicate attachment) sometimes displace the prior coverage summary.
    has_cov = rng.random() < 0.85
    extras = [e for e, on in (("correction", correction), ("revaluation", reval)) if on]
    if not extras and rng.random() < 0.15:
        extras.append("duplicate")
    room = 5 - (2 + len(runs) + has_cov)
    if extras and room < len(extras) and has_cov and rng.random() < 0.5:
        has_cov, room = False, room + 1
    extras = extras[:max(room, 0)]
    if correction and "correction" not in extras:
        locs[correction["index"]][correction["field"]] = correction["old"]
        correction = None
    if reval and "revaluation" not in extras:
        runs[0]["losses_final"] = reval["old"]
        reval = None

    # Limits.
    tiv_total = sum(r["building_shown"] + r["contents_shown"] + r["bi_shown"] for r in locs)
    m = lambda v: fmt_amount(v, "USD", 0)  # noqa: E731
    limit_val, limit_sent = None, None
    if rng.random() < 0.07:
        limit_sent = "Limits to be discussed once the values are confirmed."
    elif primary == "LOB-CP":
        if rng.random() < 0.6:
            limit_val = _round_to(tiv_total, 100000)
            limit_sent = f"Requesting a blanket limit of {m(limit_val)} across all locations."
        else:
            # An aggregate never exceeds the values at risk (review round 13, b-extract-r3val-0025).
            # A loss limit covers at least the largest single location (draw-5 reviewer Q: a
            # USD 86.5M loss limit under a USD 96.6M location).
            top = max(r["building_shown"] + r["contents_shown"] + r["bi_shown"] for r in locs)
            limit_val = _round_to(max(tiv_total * rng.uniform(0.15, 0.45), top * rng.uniform(1.0, 1.25)), 100000)
            if limit_val < top:
                limit_val += 100000
            limit_val = min(limit_val, _round_to(tiv_total, 100000))
            # Flood and earthquake share the occurrence figure as an annual aggregate, or sit
            # under a smaller round sublimit; never above the loss limit (draw-6 reviewers U and
            # V: a USD 76.5M flood aggregate over a USD 41.6M loss limit, all sites in zone X).
            agg = limit_val
            if rng.random() < 0.6:
                agg = _round_to(limit_val * rng.uniform(0.1, 0.5), 1000000 if limit_val >= 5000000 else 250000)
                if agg >= limit_val:
                    agg = limit_val
            # The loss limit is for all perils; flood (and earthquake where the schedule has
            # quake exposure) carry an annual aggregate (draw-5 reviewer Q: a "loss limit for
            # flood and earthquake" as the only limit on a Minnesota property submission).
            cat = ("flood and earthquake" if any(r["addr"]["state"] in ("WA", "IL") for r in locs)
                   else "flood")
            if agg == limit_val:
                limit_sent = rng.choice([
                    f"Requesting a loss limit of {m(limit_val)} per occurrence, all perils, with {cat} in the "
                    "annual aggregate at the same figure.",
                    f"Requesting a loss limit of {m(limit_val)} per occurrence, all perils combined; {cat} "
                    "subject to an annual aggregate of the same amount."])
            else:
                each = "each " if " and " in cat else ""
                limit_sent = rng.choice([
                    f"Requesting a loss limit of {m(limit_val)} per occurrence, all perils, with {cat} {each}"
                    f"sublimited to {m(agg)} per occurrence and in the annual aggregate.",
                    f"Requesting a loss limit of {m(limit_val)} per occurrence, all perils combined; {cat} "
                    f"{each}subject to a sublimit of {m(agg)} per occurrence and annual aggregate."])
    elif primary == "LOB-GL":
        limit_val = rng.choice([1000000.0, 2000000.0])
        limit_sent = f"Requesting limits of {m(limit_val)} per occurrence / {m(limit_val * 2)} general aggregate."
    else:
        limit_val = rng.choice([250000.0, 500000.0, 1000000.0])
        limit_sent = f"Requested limit: {m(limit_val)} any one occurrence."

    # ------------------------------------------------------- render documents
    docs: list[Doc] = []
    eff_known = rng.random() > 0.06
    eff_sent = (f"Proposed effective date: {fmt_date(eff, dstyle)}" if eff_known
                else "Effective date: to be confirmed with the insured.")
    run_names = [f"{LINE_LABEL[r['line']]} loss run" for r in runs]
    if len(runs) == 2 and runs[0]["line"] == runs[1]["line"]:
        run_names = [f"{LINE_LABEL[runs[0]['line']]} loss runs (current and prior carrier)"]
    attach = ["Schedule of values"] + run_names
    if has_cov:
        attach.append("Prior coverage summary")
    elsewhere_sent = ""
    if kept_elsewhere:
        names = " and ".join(LINE_LABEL[x].lower() for x in kept_elsewhere)
        elsewhere_sent = (f"The {names} {'stay' if len(kept_elsewhere) > 1 else 'stays'} with the incumbent and "
                          f"{'are' if len(kept_elsewhere) > 1 else 'is'} not part of this submission.")
    body_lines = [
        f"Hi {underwriter['first']},",
        "",
        f"Please find attached our new business submission for {insured}, which operates {ops} "
        f"from {n_loc} locations{_support_phrase(locs, ins_word)}.",
        "",
        f"Lines requested: {lob_written}",
        eff_sent,
        limit_sent,
    ]
    if elsewhere_sent:
        body_lines.append(elsewhere_sent)
    if "LOB-CP" not in requested:
        body_lines.append("The property is insured separately; the schedule of values is attached for the premises.")
    body_lines += ["", "Exposures:"] + [f"- {x}" for x in exposure["lines"]]
    no_run = [x for x in requested if x in LOSS_RUN_LINES and x not in {r["line"] for r in runs}]
    if no_run:
        names = " and ".join(LINE_LABEL[x].lower() for x in no_run)
        body_lines.append(f"Loss runs for the {names} are requested from the incumbent and will follow.")
    notes = []
    for c in requested:
        pool = (_risk_notes(rng, locs, ins_word, eff) if c == "LOB-CP" else
                IM_TRANSIT_NOTES if c == "LOB-IM" and ins_word not in IM_CONTRACTOR else LINE_NOTES.get(c, []))
        if c == "LOB-WC":
            pool = pool + [WC_TRADE_NOTES.get(ins_word) or
                           (WC_FORKLIFT_NOTE if ins_word in CAUSE_TRADES["Forklift injury to employee"] else
                            "New hires get safety training before their first shift.")]
        notes += [x for x in pool if x not in notes]
    if "LOB-CP" in requested:
        notes += _property_notes(rng, locs, ins_word)
    body_lines += ["", "Risk details:"] + [f"- {x}" for x in rng.sample(notes, min(len(notes), rng.randint(2, 5)))]
    body_lines += [
        "",
        "Attachments: " + "; ".join(attach) + ".",
        _closing_line(rng, runs, received, dstyle),
        "",
        "Thanks,",
        producer["full"],
        broker_firm,
        phone_us(rng),
    ]
    email_body = "\n".join(body_lines)
    eff_subject = f" - eff {fmt_date(eff, dstyle)}" if eff_known else ""
    email(rng, producer)  # keeps the draw sequence; brokers write from the agency's domain (review round 17)
    sender = f"{producer['full']} <{_agency_email(producer, broker_firm)}>"
    email_text = (f"From: {sender}\nTo: submissions@example.com\nDate: {fmt_date(received, dstyle)}\n"
                  f"Subject: New business submission - {insured}"
                  f"{eff_subject}\n\n{email_body}")
    fwd = rng.random() < 0.25
    if fwd:
        assistant = _other_person(rng, ins_surname, producer["last"])
        email_text = _forward(rng, email_text, f"{assistant['full']} <{email(rng, assistant)}>",
                              fmt_date(received, dstyle), broker_firm)
        noise_ops.append("forwarded")
    docs.append(Doc("Broker covering email", fmt_date(received, dstyle), "submissions inbox", email_text))
    email_doc = 1

    sov_body, sov_protect, printed, order = _sov_doc(rng, locs, thousands, layout, broken, subtotals, stale_total,
                                                     insured)
    # Gold follows the schedule as printed (grouped by state when it has subtotals).
    locs = [locs[i] for i in order]
    if correction:
        correction["index"] = order.index(correction["index"])
    docs.append(Doc("Schedule of values", fmt_date(received, dstyle), "email attachment", sov_body))
    sov_doc = len(docs)
    if thousands:
        noise_ops.append("thousands")
    if broken:
        noise_ops.append("broken_alignment")
    if subtotals:
        noise_ops.append("subtotal_rows")
    if stale_total:
        noise_ops.append("stale_total")

    run_docs = []
    scanned_any = False
    for j, r in enumerate(runs):
        body, prot = _loss_run_doc(rng, r["carrier"], r["line"], insured, r["terms"], r["valuation"],
                                   reval["old"] if (j == 0 and reval) else r["losses"], dstyle, r["policy"],
                                   r.get("lost_time", False))
        if rng.random() < 0.3:
            body = scanned(rng, body, prot + [insured], rate=0.02)
            scanned_any = True
        docs.append(Doc(f"{LINE_LABEL[r['line']]} loss run", fmt_date(r["valuation"], dstyle), r["carrier"], body))
        run_docs.append(len(docs))
    if scanned_any:
        noise_ops.append("ocr")

    # Expiring premiums: property is rated per 100 of TIV, loaded for loss history;
    # the other lines sit in bands typical for a mid-market account.
    cp_incurred = sum(x["paid"] + x["reserved"] for r in runs if r["line"] == "LOB-CP" for x in r["losses"])
    cp_rate = exposure["cp_rate"] + (0.04 if cp_incurred > 0.005 * tiv_total else 0.0) + (
        0.03 if sum(len(r["losses"]) for r in runs if r["line"] == "LOB-CP") >= 6 else 0.0)
    premiums["LOB-CP"] = max(5000.0, _round_to(tiv_total * cp_rate / 100, 100))
    if has_cov:
        cov_rows = []
        for c in sorted(set(requested) | set(kept_elsewhere)):
            lim = {"LOB-CP": m(_round_to(tiv_total, 100000)), "LOB-GL": "$1,000,000 / $2,000,000",
                   "LOB-UMB": "$5,000,000", "LOB-WC": "Statutory / $1,000,000", "LOB-CA": "$1,000,000 CSL",
                   "LOB-IM": m(exposure["equipment"]), "LOB-CY": "$1,000,000"}[c]
            prem = m(premiums[c])
            incumbent = next((r["carrier"] for r in runs if r["line"] == c), None) or rng.choice(CARRIERS)
            cov_rows.append([LINE_LABEL[c], incumbent, f"{fmt_date(terms[-1], dstyle)}",
                             lim, prem])
        cov = render_table(["Line", "Carrier", "Expiring term from", "Limit", "Premium"], cov_rows)
        docs.append(Doc("Prior coverage summary", fmt_date(received, dstyle), "broker", cov))

    correction_doc = reval_doc = None
    if "correction" in extras:
        i, fld = correction["index"], correction["field"]
        what = {"building": "building value", "contents": "contents value", "bi": "business income value"}[fld]
        r = locs[i]
        old_s = f"{correction['old'] / 1000:,.0f}" if thousands else fmt_amount(correction["old"], "USD", 0)
        opening = rng.choice(["One correction to the SOV we sent:", "Quick fix to the schedule of values:",
                              "Please note a change to the SOV in our submission:",
                              "Sorry, one figure in the SOV was wrong:"])
        why = rng.choice(["The insured spotted a typing error in their spreadsheet.",
                          "The insured's finance team sent us the updated figure this morning.",
                          "We picked up last year's figure by mistake.",
                          "We copied the wrong column when we built the schedule."])
        close = rng.choice(["Everything else stands.", "No other changes.", "All other values are as sent.",
                            "Let me know if you need a revised SOV."])
        txt = (f"From: {sender}\nTo: submissions@example.com\nDate: {fmt_date(corrected, dstyle)}\n"
               f"Subject: RE: New business submission - {insured}\n\n"
               f"Hi {underwriter['first']},\n\n{opening} the {what} for location "
               f"{r['location_number']} ({r['address']}) should read {fmt_amount(correction['new'], 'USD', 0)}, "
               f"not {old_s}{' (thousands)' if thousands else ''}. {why}\n\n"
               f"{close}\n\n{producer['full']}\n{broker_firm}")
        docs.append(Doc("Broker follow-up email", fmt_date(corrected, dstyle),
                        "submissions inbox", txt))
        correction_doc = len(docs)
        noise_ops.append("correction")
    if "revaluation" in extras:
        r = runs[0]
        body, prot = _loss_run_doc(rng, r["carrier"], r["line"], insured, r["terms"], reval["valuation"], reval["new"],
                                   dstyle, r["policy"], r.get("lost_time", False))
        docs.append(Doc(f"{LINE_LABEL[r['line']]} loss run (updated valuation)", fmt_date(reval["valuation"], dstyle),
                        r["carrier"], body))
        reval_doc = len(docs)
        noise_ops.append("revaluation")
    if "duplicate" in extras:
        src = rng.choice(([sov_doc] if n_loc <= 20 else []) + run_docs)
        d = docs[src - 1]
        docs.append(Doc(d.doc_type, d.date, "email attachment (duplicate)", d.body))
        noise_ops.append("duplicate_attachment")

    text = assemble(docs)

    # ---------------------------------------------------------------- gold
    loc_rows = []
    for i, r in enumerate(locs):
        loc_rows.append({
            "location_number": r["location_number"], "address": r["address"], "construction": r["construction"],
            "occupancy": r["occupancy"], "year_built": r["year_built_shown"] or UNKNOWN,
            "stories": r["stories_shown"] or UNKNOWN, "sprinklered": r["sprinklered"],
            "building_value": _money(r["building"]), "contents_value": _money(r["contents"]),
            "business_income_value": _money(r["bi"]), "source_document": sov_doc})

    final_losses = []
    for j, r in enumerate(runs):
        src = reval_doc if (j == 0 and reval_doc) else run_docs[j]
        val_d = reval["valuation"] if (j == 0 and reval_doc) else r["valuation"]
        for x in r["losses_final"]:
            final_losses.append({"x": x, "doc": src, "valuation": val_d})
    final_losses.sort(key=lambda e: e["x"]["date"])
    loss_rows = [{"date_of_loss": e["x"]["date"].isoformat(), "cause": e["x"]["cause"],
                  "paid": _money(e["x"]["paid"]), "reserved": _money(e["x"]["reserved"]),
                  "status": e["x"]["status"], "valuation_date": e["valuation"].isoformat(),
                  "source_document": e["doc"]} for e in final_losses]

    consistency = []
    if correction_doc:
        fld = {"building": "building_value", "contents": "contents_value", "bi": "business_income_value"}[
            correction["field"]]
        consistency.append({"field": f"locations[{correction['index']}].{fld}",
                            "documents": sorted([sov_doc, correction_doc]), "authoritative_document": correction_doc,
                            "rule": "latest_correction_wins"})
    if reval_doc:
        old_by = {x["claim"]: x for x in reval["old"]}
        for pos, e in enumerate(final_losses):
            x = e["x"]
            if e["doc"] != reval_doc or x["claim"] not in old_by:
                continue
            o = old_by[x["claim"]]
            for key, out in (("paid", "paid"), ("reserved", "reserved"), ("status", "status")):
                if o[key] != x[key]:
                    consistency.append({"field": f"losses[{pos}].{out}", "documents": sorted([run_docs[0], reval_doc]),
                                        "authoritative_document": reval_doc, "rule": "latest_valuation_wins"})

    def tot(key):
        return sum(float(row[key]) for row in loc_rows if row[key] != UNKNOWN)

    tb, tc, tbi = tot("building_value"), tot("contents_value"), tot("business_income_value")
    tp = sum(float(r["paid"]) for r in loss_rows)
    tr = sum(float(r["reserved"]) for r in loss_rows)
    totals = {"location_count": str(len(loc_rows)), "total_building": _money(tb), "total_contents": _money(tc),
              "total_business_income": _money(tbi), "total_insured_value": _money(tb + tc + tbi),
              "loss_count": str(len(loss_rows)), "total_paid": _money(tp), "total_reserved": _money(tr),
              "total_incurred": _money(tp + tr)}
    target = {
        "insured_name": sv(insured, email_doc),
        "broker_name": sv(broker_firm, email_doc),
        "effective_date": sv(eff.isoformat() if eff_known else UNKNOWN, email_doc),
        "line_of_business": sv(lob_written, email_doc),
        "requested_limit": sv(_money(limit_val) if limit_val is not None else UNKNOWN, email_doc),
        "locations": loc_rows,
        "losses": loss_rows,
        "totals": totals,
        "consistency": consistency,
    }
    perils = sorted({CAUSE_TO_PERIL[r["cause"]] for r in loss_rows})
    layout_name = f"{layout}{'-fwd' if fwd else ''}"
    return {"text": text, "target": target, "perils": perils, "lines": requested, "lob_written": lob_written,
            "kept_elsewhere": kept_elsewhere, "noise_ops": sorted(set(noise_ops)), "layout": layout_name,
            "thousands": thousands, "n_docs": len(docs), "sov_doc": sov_doc, "run_docs": run_docs,
            "reval_doc": reval_doc, "correction_doc": correction_doc,
            "cp_rate": round(cp_rate, 4) if has_cov else None, "premiums": premiums, "years": years,
            "correction": ({"index": correction["index"], "field": correction["field"],
                            "old": _money(correction["old"]), "new": _money(correction["new"])}
                           if correction_doc else None)}


def _other_person(rng: random.Random, *avoid: str, first_avoid: tuple[str, ...] = ()) -> dict:
    """A broker or underwriter who never shares a surname with the insured (review round 13),
    nor a first name with first_avoid."""
    p_ = person(rng)
    while p_["last"] in avoid or p_["first"] in first_avoid:
        p_ = person(rng)
    return p_


def _exposures(rng: random.Random, industry: str, n_loc: int, tiv: float, requested: list[str],
               kept: list[str], bi_total: float = 0.0) -> dict:
    """Rating exposures the broker states for each line asked for, and the expiring premiums
    they imply. Every requested line has supporting material in the packet (review round 13:
    a GL and WC request came with only a property schedule)."""
    m = lambda v: fmt_amount(v, "USD", 0)  # noqa: E731
    rent = industry == "Properties"
    # Payroll follows the values at risk for the kind of business, so the staff fit the
    # sites (draw-6 reviewer V: 16 warehouses, USD 683M TIV and USD 5.3M of payroll).
    lo_r, hi_r = TIV_PER_PAYROLL[industry]
    payroll_target = tiv / rng.uniform(lo_r, hi_r)
    office = _round_to(payroll_target * (rng.uniform(0.25, 0.45) if rent else rng.uniform(0.06, 0.15)), 1000)
    drivers = (_round_to(payroll_target * rng.uniform(0.10, 0.25), 1000) if industry in _DRIVER_TRADES else 0.0)
    main = _round_to(max(payroll_target - office - drivers, payroll_target * 0.4), 1000)
    # Sales carry the payroll and the business income the schedule declares.
    sales = _round_to(tiv * (rng.uniform(0.08, 0.15) if rent else rng.uniform(0.5, 2.0)), 10000)
    if not rent:
        sales = max(sales, _round_to((office + main + drivers) * rng.uniform(2.5, 4.5), 10000),
                    _round_to(bi_total * rng.uniform(1.2, 2.0), 10000))
    mod = round(rng.uniform(0.78, 1.18), 2)
    # A fleet that fits the operations: a lessor runs maintenance vans, a restaurant group
    # a few catering vans, the distributors and contractors their trucks (review round 14).
    if industry in ("Properties", "Restaurants"):
        units = max(2, int(n_loc * rng.uniform(0.15, 0.5)))
        heavy = 0
    else:
        units = max(2, int(n_loc * rng.uniform(0.6, 2.5)))
        heavy = rng.randint(1, max(1, units // 2))
    wc_freq = (office * WC_FREQ_OFFICE + main * WC_FREQ[industry] + drivers * WC_FREQ_DRIVERS) / 1e6
    transit = industry not in IM_CONTRACTOR
    # A transit floater's limit is per vehicle or trailer; a contractors equipment floater's
    # is the scheduled equipment.
    equipment = (_round_to(rng.uniform(100000, 500000), 50000) if transit
                 else _round_to(rng.uniform(250000, 2500000), 10000))
    records = rng.choice([5000, 12000, 25000, 40000, 80000, 150000])
    payroll = office + main + drivers
    # Mid-market property rates per USD 100 of TIV (draw-6 reviewer U: 7 to 14 cents was
    # thin for unsprinklered masonry with a named storm deductible).
    cp_rate = rng.uniform(0.12, 0.28)
    premiums = {"LOB-CP": max(5000.0, _round_to(tiv * cp_rate / 100, 100)),
                "LOB-GL": max(2500.0, _round_to(sales / 1000 * rng.uniform(1.2, 4.0), 100)),
                "LOB-UMB": _round_to(rng.uniform(12000, 45000), 100),
                "LOB-WC": max(2500.0, _round_to(payroll * rng.uniform(1.0, 4.5) / 100 * mod, 100)),
                "LOB-CA": _round_to(units * rng.uniform(1800, 4200), 100),
                "LOB-IM": max(1500.0, _round_to(equipment * (rng.uniform(0.02, 0.05) if transit
                                                             else rng.uniform(0.010, 0.025)), 100)),
                "LOB-CY": _round_to(rng.uniform(4000, 18000), 100)}
    lines = []
    for c in requested:
        if c == "LOB-CP":
            lines.append("Property: building, contents and business income values per the attached schedule.")
        elif c == "LOB-GL":
            basis = "annual rental income" if rent else "annual gross sales"
            lines.append(f"General liability: {basis} {m(sales)}; {n_loc} premises.")
        elif c == "LOB-WC":
            parts = [f"office and clerical {m(office)}", f"{PAYROLL_CLASS[industry]} {m(main)}"]
            if drivers:
                parts.append(f"drivers {m(drivers)}")
            lines.append(f"Workers compensation: estimated annual payroll {m(payroll)} ({', '.join(parts)}); "
                         f"experience mod {mod:.2f}.")
        elif c == "LOB-UMB":
            under = ["general liability"] + (["auto liability"] if "LOB-CA" in requested + kept else []) + (
                ["employers liability"] if "LOB-WC" in requested + kept else [])
            lines.append("Umbrella: over the " + (", ".join(under[:-1]) + " and " + under[-1] if len(under) > 1
                                                  else under[0]) + "; follow form.")
        elif c == "LOB-CA":
            mix = (f"{units - heavy} light trucks and vans, {heavy} {HEAVY_UNITS[industry]}" if heavy else
                   "light trucks and vans" + (" for building maintenance" if rent else ""))
            radius = rng.choice([25, 50]) if heavy == 0 else rng.choice([50, 100, 200])
            lines.append(f"Commercial auto: {units} power units ({mix}); radius under {radius} miles.")
        elif c == "LOB-IM" and transit:
            lines.append(f"Inland marine: transit floater for goods in the insured's care, {m(equipment)} any one "
                         f"vehicle or trailer; about {rng.randint(8, 60) * 50:,} loads a year.")
        elif c == "LOB-IM":
            lines.append(f"Inland marine: scheduled equipment {m(equipment)}, largest single item "
                         f"{m(_round_to(equipment * rng.uniform(0.08, 0.25), 1000))}.")
        elif c == "LOB-CY":
            basis = "annual rental income" if rent else "revenue"
            lines.append(f"Cyber: {basis} {m(sales)}; about {records:,} customer records; "
                         "no cyber incidents in the last five years.")
    return {"lines": lines, "premiums": premiums, "cp_rate": cp_rate, "equipment": equipment, "mod": mod,
            "wc_freq": wc_freq, "heavy": heavy}


_HOT_WORK = ("Fabrication", "Plastics", "Printing", "Equipment Rental")
_HAZMAT = {"Fabrication": ["Powder coating materials and solvents are kept in a rated flammable liquids room.",
                           "Paint and powder are stored in fire-rated cabinets; oxygen and acetylene in a caged area "
                           "outside."],
           "Plastics": ["Resin is stored in silos and bulk boxes; no flammable liquids beyond mold-release sprays.",
                        "Regrind and resin stock are kept 10 feet from the molding presses."],
           "Printing": ["Inks and press-wash solvents are kept in a separate cut-off room with its own sprinkler "
                        "zone.", "Solvent waste is collected weekly by a licensed hauler."],
           "Foods": ["Ammonia refrigeration at the production plant is under a PSM program.",
                     "Fryer oil is stored in a sealed tank outside the building."],
           "Cold Storage": ["The ammonia refrigeration systems are under a PSM program with annual third-party "
                            "audits.", "Insulated metal panels are non-combustible (FM approved) at the newer "
                            "buildings."]}


def _loc_list(nums: list[int]) -> str:
    s = [str(n) for n in nums]
    return "Loc " + s[0] if len(s) == 1 else "Locs " + ", ".join(s[:-1]) + " and " + s[-1]


def _risk_notes(rng: random.Random, locs: list[dict], industry: str, eff: _dt.date) -> list[str]:
    """Property risk details that follow from this schedule and trade, each worded several
    ways (draw-5 reviewer Q: the same broker lines in every submission whatever the facts)."""
    out = []
    n = len(locs)
    out.append(rng.choice(["Central station fire and burglar alarms at all locations.",
                           f"All {n} locations have central station fire alarms; burglar alarms at the "
                           f"{'stores' if industry == 'Hardware' else 'operating sites'}.",
                           "Fire and intrusion alarms are monitored by a UL-listed central station."]))
    by_age = sorted(range(n), key=lambda i: int(locs[i]["year_built"]))
    old = [i for i in by_age if int(locs[i]["year_built"]) < 1990]
    if old and rng.random() < 0.6:
        k = min(len(old), rng.choice([1, 2, 3]))
        yrs = rng.randint(2, 8)
        out.append(rng.choice([
            f"Roofs replaced at {_loc_list(sorted(i + 1 for i in old[:k]))} in the last {yrs} years.",
            f"The oldest building{'s' if k > 1 else ''} ({_loc_list(sorted(i + 1 for i in old[:k]))}) "
            f"had {'their' if k > 1 else 'its'} roof, wiring and plumbing updated in {eff.year - yrs}."]))
    if industry in _HOT_WORK:
        out.append(rng.choice(["Hot work permit program and annual infrared electrical scans in place.",
                               "Welding and cutting are done under a written hot work permit with a fire watch.",
                               "Infrared scans of the switchgear are done every year by an outside contractor."]))
    if industry in _HAZMAT:
        out.append(rng.choice(_HAZMAT[industry]))
    leased = [i + 1 for i in range(n) if rng.random() < 0.3] if industry != "Properties" else []
    if leased and rng.random() < 0.7:
        out.append(rng.choice([
            f"{_loc_list(leased)} {'are' if len(leased) > 1 else 'is'} leased; the lease makes the insured "
            "responsible for insuring the building.",
            f"The insured leases {_loc_list(leased)} on triple-net terms and insures the building there."]))
    if rng.random() < 0.4:
        out.append(rng.choice(["No locations in FEMA special flood hazard areas per the insured.",
                               "Flood zone determinations show every location in zone X.",
                               rng.choice(["One location sits", "Two locations sit"]) + " in a 500-year "
                               "flood zone; none in a 100-year zone."]))
    if n >= 8 and rng.random() < 0.3:
        new = sorted(rng.sample(range(1, n + 1), rng.choice([1, 2])))
        out.append(f"{_loc_list(new)} {'were' if len(new) > 1 else 'was'} acquired in {eff.year - 1} and "
                   f"{'are' if len(new) > 1 else 'is'} included in the schedule.")
    if rng.random() < 0.4:
        out.append(rng.choice([
            f"The incumbent's loss control visit in {_dt.date(eff.year - 1, rng.randint(1, 12), 1):%B %Y} "
            f"made {rng.choice([1, 2, 3])} recommendations; all are complied with.",
            "The insured will host a loss control survey before binding.",
            "The last engineering report is attached to our portal upload, not this email."]))
    return out


def _property_notes(rng: random.Random, locs: list[dict], industry: str) -> list[str]:
    """Property notes that follow from the schedule instead of one stock wording in every
    packet (review round 14: "Coastal exposure limited to one location" for any schedule)."""
    out = []
    storm = [r for r in locs if r["addr"]["state"] in STORM_STATES]
    if storm and rng.random() < 0.6:
        k, d = len(storm), rng.choice([2, 2, 5])
        states = sorted({STORM_STATES[r["addr"]["state"]] for r in storm})
        where = states[0] if len(states) == 1 else ", ".join(states[:-1]) + " and " + states[-1]
        if k == 1:
            out.append(rng.choice([
                f"Named storm exposure is limited to one location ({storm[0]['address']}); a {d}% wind deductible "
                "is acceptable.",
                f"Only the {where} location has named storm exposure; the insured accepts a {d}% deductible there."]))
        else:
            out.append(rng.choice([
                f"{k} of the {len(locs)} locations are in {where}; the insured accepts a {d}% named storm "
                "deductible at those locations.",
                f"Wind: the {k} locations in {where} carry a {d}% named storm deductible on the expiring program."]))
    if rng.random() < 0.4:
        out.append(rng.choice(
            ["The property manager inspects every building each quarter and keeps a roof maintenance log.",
             "Tenants maintain their own spaces; the insured's property managers handle roofs, parking and HVAC.",
             "A third-party roofer inspects the roofs every spring and after major storms."]
            if industry == "Properties" else
            [f"A facilities manager covers all {len(locs)} sites; preventive maintenance is logged in a work-order "
             "system.",
             "Each site has a maintenance lead; roofs and electrical are inspected every year by outside contractors.",
             "Maintenance is done by in-house staff at the larger sites and by local contractors elsewhere."]))
    if rng.random() < 0.25:
        p = rng.choice([3, 4, 5, 6, 8, 10])
        out.append(rng.choice([f"Building values were trended {p}% over last year's schedule.",
                               f"The insured applied a {p}% construction cost trend to building values this year.",
                               f"Building values are up about {p}% on last year after trending."]))
    return out


def _closing_line(rng: random.Random, runs: list[dict], received: _dt.date, dstyle: str) -> str:
    """The broker's last line, true to the loss runs attached: a run valued months before the
    email is not "currently valued" (review round 14)."""
    stale = [r for r in runs if (received - r["valuation"]).days > 90]
    if stale and rng.random() < 0.7:
        r = stale[0]
        return rng.choice([
            f"The {LINE_LABEL[r['line']].lower()} loss run is valued as of {fmt_date(r['valuation'], dstyle)}; "
            "we have asked the carrier for an update.",
            f"We are chasing a fresh {LINE_LABEL[r['line']].lower()} loss run; the attached one is the latest "
            "the carrier has sent."])
    opts = ["Happy to set up a call with the CFO if helpful.",
            "The account is marketed to three carriers; quotes needed two weeks before inception.",
            "Let me know if you need anything else.",
            "Please call me with any questions.",
            "We would like terms three weeks before the effective date if possible.",
            "The insured is open to a site visit by your loss control team."]
    if not stale:
        opts += ["Loss runs are valued within the last 90 days; let me know if you need anything else.",
                 "All loss runs attached are currently valued."]
    return rng.choice(opts)


def _fit_mod(rng: random.Random, exposure: dict, premiums: dict, wc_run: dict) -> None:
    """Set the experience mod the broker quotes from the workers compensation loss run:
    fewer or cheaper claims than the payroll predicts give a credit mod, more give a debit,
    and a small account moves less because its experience carries less credibility."""
    years = len(wc_run["terms"])
    expected = max(0.1, exposure["wc_freq"] * years * (LOST_TIME_SHARE if wc_run.get("lost_time") else 1.0))
    losses = wc_run["losses"]
    incurred = sum(x["paid"] + x["reserved"] for x in losses)
    lr = incurred / max(1.0, premiums["LOB-WC"] * years)
    score = 0.6 * len(losses) / expected + 0.4 * lr / 0.55
    z = expected / (expected + 8)
    new = round(min(1.40, max(0.72, 1 + z * (score - 1) + rng.uniform(-0.03, 0.03))), 2)
    if not losses:
        new = min(new, 0.98)
    old = exposure["mod"]
    exposure["lines"] = [x.replace(f"experience mod {old:.2f}.", f"experience mod {new:.2f}.")
                         for x in exposure["lines"]]
    premiums["LOB-WC"] = max(2500.0, _round_to(premiums["LOB-WC"] / old * new, 100))
    exposure["mod"] = new


def _forward(rng: random.Random, body: str, forwarder: str, when: str, broker: str) -> str:
    """The submissions desk forwards the broker's email on the day it arrives."""
    quoted = "\n".join("> " + ln if ln.strip() else ">" for ln in body.strip().splitlines())
    lead = rng.choice([f"New submission from {broker} below, please log and clear.",
                       "Forwarding for the underwriting file.", "FYI, broker submission below for clearance.",
                       "Please see the broker's submission below."])
    return f"{lead}\n\n---------- Forwarded message ----------\nFrom: {forwarder}\nDate: {when}\n\n{quoted}"


_SPR_MAP = {"y": "yes", "yes": "yes", "full": "yes", "100%": "yes", "n": "no", "no": "no", "none": "no",
            "p": "partial", "partial": "partial", "": UNKNOWN, "unk": UNKNOWN}


def _sov_cells(sov_text: str) -> dict[str, list[str]]:
    """Location rows of the SOV table, keyed by address."""
    out = {}
    for ln in sov_text.splitlines():
        if " | " not in ln:
            continue
        cells = [c.strip() for c in ln.split(" | ")]
        if (len(cells) >= 11 and cells[0] and cells[1] and cells[1] not in ("Address", "Street Address")
                and not cells[1].startswith(("Subtotal", "TOTAL"))):
            out[cells[1]] = cells
    return out


# ------------------------------------------------------------- generators

def _meta(state: dict, gold_class: str) -> dict:
    return {"workflow": WORKFLOW, "noise_ops": state["noise_ops"], "layout": state["layout"], "gold_class": gold_class,
            "documents": state["n_docs"], "locations": len(state["target"]["locations"]),
            "losses": len(state["target"]["losses"]), "lines": state["lines"], "perils": state["perils"],
            "kept_elsewhere": state["kept_elsewhere"], "thousands": state["thousands"],
            "correction": state["correction"], "cp_rate": state["cp_rate"], "linked_codes": {"lob": state["lines"], "peril": state["perils"]}}


def _lob_class(state: dict) -> str:
    return "multi_line" if len(state["lines"]) > 1 else "single_line"


def gen_submission(rng: random.Random) -> dict:
    st = _build(rng)
    return {"text": st["text"], "target": st["target"], "renderer": "submission_packet",
            "meta": _meta(st, _lob_class(st))}


def gen_peril(rng: random.Random) -> dict:
    st = _build(rng)
    if st["perils"]:
        cls = _taxonomy("perils")[st["perils"][0]]["parent"] if len(st["perils"]) == 1 else "multi_peril"
    else:
        cls = "no_losses"
    return {"text": st["text"], "target": {"code": st["perils"]}, "renderer": "submission_packet",
            "meta": _meta(st, cls)}


def gen_lob(rng: random.Random) -> dict:
    st = _build(rng)
    return {"text": st["text"], "target": {"code": st["lines"]}, "renderer": "submission_packet",
            "meta": _meta(st, _lob_class(st))}


GENERATORS = {("b-extract", "submission"): gen_submission, ("b-code", "peril"): gen_peril,
              ("b-code", "lob"): gen_lob}


# ------------------------------------------------------------------ checks

def _thousands_variants(value: str) -> list[str]:
    v = float(value)
    return [f"{v / 1000:,.0f}"] if v % 1000 == 0 else []


def _value_in(value: str, doc_text: str, thousands: bool) -> bool:
    if thousands:
        return any(re.search(rf"(?<![\d,]){re.escape(t)}(?![\d,])", doc_text) for t in _thousands_variants(value))
    return any(re.search(rf"(?<![\d,.]){re.escape(a.lstrip('$'))}(?![\d])", doc_text)
               for a in amount_variants(value) if a.lstrip("$")[:1].isdigit())


def check(pack: str, subtask: str, item: dict) -> list[str]:
    text, target, meta = item["text"], item["target"], item["meta"]
    docs = split_documents(text)
    probs: list[str] = []
    n = len(docs)
    if not 3 <= n <= 5:
        probs.append(f"{n} documents, expected 3 to 5")
    if pack == "b-code":
        codes = target.get("code")
        if not isinstance(codes, list) or codes != sorted(set(codes)):
            return probs + ["code list must be sorted and unique"]
        tax = _taxonomy("perils" if subtask == "peril" else "lines_of_business")
        probs += [f"code {c} not in taxonomy" for c in codes if c not in tax]
        if subtask == "peril":
            if codes != meta["perils"]:
                probs.append("peril codes differ from the loss rows")
            if bool(codes) != (meta["losses"] > 0):
                probs.append("peril list empty iff no losses")
            # Every cause of a coded peril must be printed in a loss run.
            for c in codes:
                if not any(cause in text for line in CAUSES.values() for cause in line.get(c, [])):
                    probs.append(f"no cause for {c} in the packet")
        else:
            if codes != meta["lines"]:
                probs.append("lob codes differ from the lines requested")
            m = re.search(r"Lines requested: (.+)", docs[0])
            if not m:
                probs.append("no 'Lines requested' line in the covering email")
            else:
                said = m.group(1)
                for c in codes:
                    if not any(nm in said for nm in LINE_NAMES[c]):
                        probs.append(f"{c} not named in the lines requested")
            for c in meta["kept_elsewhere"]:
                if c in codes:
                    probs.append(f"{c} kept elsewhere but coded as requested")
        return probs

    # ---- extract
    email_doc = docs[0]
    for key in ("insured_name", "broker_name", "line_of_business"):
        v = target[key]
        if v["value"] != UNKNOWN and not appears(v["value"], docs[v["source_document"] - 1]):
            probs.append(f"{key} {v['value']!r} not in document {v['source_document']}")
    if target["effective_date"]["value"] != UNKNOWN and not appears(target["effective_date"]["value"], email_doc, "date"):
        probs.append("effective_date not in the covering email")
    if target["requested_limit"]["value"] != UNKNOWN and not appears(target["requested_limit"]["value"], email_doc,
                                                                     "amount"):
        probs.append("requested_limit not in the covering email")
    corr = meta.get("correction")
    rows_ = target["locations"]
    thousands = meta.get("thousands", False)
    for i, row in enumerate(target["locations"]):
        k = row["source_document"]
        if not 1 <= k <= n or "Schedule of values" not in docs[k - 1].splitlines()[0]:
            probs.append(f"locations[{i}] source_document {k} is not a schedule of values")
            continue
        body = docs[k - 1]
        cells = _sov_cells(body).get(row["address"])
        if cells is None:
            probs.append(f"locations[{i}] address not a row of the SOV")
            continue
        for key in ("location_number", "construction", "occupancy"):
            if row[key] not in cells:
                probs.append(f"locations[{i}].{key} {row[key]!r} not in its SOV row")
        for key, col in (("year_built", 4), ("stories", 5)):
            if (row[key] if row[key] != UNKNOWN else "") != cells[col]:
                probs.append(f"locations[{i}].{key} differs from the SOV cell")
        if _SPR_MAP.get(cells[6].lower()) != row["sprinklered"]:
            probs.append(f"locations[{i}].sprinklered differs from the SOV cell {cells[6]!r}")
        for key, col in (("building_value", 7), ("contents_value", 8), ("business_income_value", 9)):
            corrected = corr and corr["index"] == i and {"building": "building_value", "contents": "contents_value",
                                                         "bi": "business_income_value"}[corr["field"]] == key
            if corrected:
                fix = [d for d in docs if "Broker follow-up email" in d.splitlines()[0]]
                if row[key] != corr["new"] or not fix or not appears(corr["new"], fix[0], "amount"):
                    probs.append(f"locations[{i}].{key} correction not applied")
                continue
            cell = cells[col].lstrip("$")
            want = f"{float(row[key]) / 1000:,.0f}" if thousands else f"{float(row[key]):,.0f}"
            if cell != want:
                probs.append(f"locations[{i}].{key} {row[key]} does not match the SOV cell {cells[col]!r}")
    sov_rows = [d for d in docs if "Schedule of values" in d.splitlines()[0]]
    if sov_rows and [r["address"] for r in rows_] != list(_sov_cells(sov_rows[0])):
        probs.append("locations not in schedule order")
    if "LOB-UMB" in meta["lines"] and "LOB-GL" not in meta["lines"]:
        probs.append("umbrella requested without general liability")
    for i, row in enumerate(target["losses"]):
        k = row["source_document"]
        if not 1 <= k <= n or "loss run" not in docs[k - 1].splitlines()[0]:
            probs.append(f"losses[{i}] source_document {k} is not a loss run")
            continue
        body = docs[k - 1]
        if row["cause"] not in body:
            probs.append(f"losses[{i}].cause not in its loss run")
        if not appears(row["date_of_loss"], body, "date"):
            probs.append(f"losses[{i}].date_of_loss not in its loss run")
        if not appears(row["valuation_date"], body, "date") or "Valued as of" not in body:
            probs.append(f"losses[{i}].valuation_date not in its loss run")
        for key in ("paid", "reserved"):
            v = float(row[key])
            forms = {f"{v:,.2f}", f"{v:,.0f}"} if v == int(v) else {f"{v:,.2f}"}
            if not any(re.search(rf"(?<![\d,.]){re.escape(f)}(?![\d])", body) for f in forms):
                probs.append(f"losses[{i}].{key} {row[key]} not in its loss run")
        if row["cause"] not in CAUSE_TO_PERIL:
            probs.append(f"losses[{i}].cause has no peril mapping")
    dates = [r["date_of_loss"] for r in target["losses"]]
    if dates != sorted(dates) or len(set(dates)) != len(dates):
        probs.append("losses not ordered by unique date of loss")
    # Totals are computed from the rows.
    t = target["totals"]
    rows = target["locations"]
    s = lambda key: sum(float(r[key]) for r in rows if r[key] != UNKNOWN)  # noqa: E731
    want = {"location_count": str(len(rows)), "total_building": f"{s('building_value'):.2f}",
            "total_contents": f"{s('contents_value'):.2f}", "total_business_income": f"{s('business_income_value'):.2f}",
            "total_insured_value": f"{s('building_value') + s('contents_value') + s('business_income_value'):.2f}",
            "loss_count": str(len(target["losses"])),
            "total_paid": f"{sum(float(r['paid']) for r in target['losses']):.2f}",
            "total_reserved": f"{sum(float(r['reserved']) for r in target['losses']):.2f}"}
    want["total_incurred"] = f"{float(want['total_paid']) + float(want['total_reserved']):.2f}"
    for k2, v in want.items():
        if t[k2] != v:
            probs.append(f"totals.{k2} {t[k2]} != {v} from the rows")
    for c in target["consistency"]:
        ds = c["documents"]
        if ds != sorted(set(ds)) or any(not 1 <= d <= n for d in ds) or c["authoritative_document"] not in ds:
            probs.append(f"consistency {c['field']}: bad document list")
        if c["authoritative_document"] != max(ds):
            probs.append(f"consistency {c['field']}: authoritative document is not the later one")
    if meta["losses"] != len(target["losses"]) or meta["locations"] != len(rows):
        probs.append("meta counts differ from the target")
    if not 5 <= len(rows) <= 40:
        probs.append(f"{len(rows)} locations, expected 5 to 40")
    if len(target["losses"]) > 30:
        probs.append(f"{len(target['losses'])} losses, expected at most 30")
    return probs
