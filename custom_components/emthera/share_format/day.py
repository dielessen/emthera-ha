"""The short day report, "boiler-day 1" and "boiler-day 2" (EISEN-MEEKIJKEN-TESTERS D, step 3; EISEN-PER-OPWARMING-DELEN-1414): the third format of the Hub's automatic sharing, beside the bundle
(material.py) and the request to forget (forget.py). Once a day, while the permission is on, the Hub sends the figures of the day before (and of
the days a send did not get through, at most seven). day.json is the fixed list of form 1 (Hub software up to 1.4.13), day2.json of form 2 (one line per
warm-up); a key that is not listed makes the whole report invalid. Each form goes only with the texts of the yes that say it (TEXTS). The walk is the bundle's (material._walk: the same kinds of node, the same text guard). Standard library only."""
import json
from pathlib import Path

from . import fmt, material

FILES = {"boiler-day 1": "day.json", "boiler-day 2": "day2.json"}
TEXTS = {"boiler-day 1": (1, 6), "boiler-day 2": (7, 7)}   # F6: the first and the last version of the text that a form goes with
VENDOR_IDS = (200, 202, 204, 220)                          # EISEN-MEER-DELEN-1414: the maker's own numbers a day may name (src/opentherm/OtScan.h kVendorIds), no other
DATA = Path(__file__).resolve().parent
_CACHE = {}


def spec(schema="boiler-day 2"):
    if schema not in _CACHE:
        _CACHE[schema] = fmt.load_json_file(DATA / FILES[schema])
    return _CACHE[schema]


def parse(data):
    """The report of the bytes, or raise ValueError (not JSON, larger than the limit, or not an object)."""
    if len(data) > spec()["limits"]["report_bytes"]:
        raise ValueError("larger than the limit of a day report")
    doc = json.loads(data)
    if type(doc) is not dict:
        raise ValueError("not an object")
    return doc


def validate(doc):
    """The problems of a day report (an empty list: well formed and consistent)."""
    p = fmt.Problems()
    schema = doc.get("schema") if type(doc) is dict else None
    if type(schema) is not str or schema not in FILES:
        p.add("schema", "word", "must be one of " + ", ".join(FILES))
        return p
    material._walk(p, "", doc, spec(schema)["root"], 0)
    if p:
        return p
    if doc["permission"]["yes"] is not True:
        p.add("permission.yes", "consent", "a report is only valid with the permission")
    first, last = TEXTS[schema]
    if not first <= doc["permission"]["text_version"] <= last:
        p.add("permission.text_version", "consent", "the text of this yes does not go with this form of the report")
    days = [d["day"] for d in doc["days"]]
    if days != sorted(set(days)):
        p.add("days", "order", "the days come once each, the oldest first")
    for i, d in enumerate(doc["days"]):
        for k, r in enumerate(d["rooms"]):
            if schema == "boiler-day 1":
                if len(r["warmups"]) + r["not_warm"] > 4:
                    p.add(f"days[{i}].rooms[{k}]", "size", "at most four warm-ups a day")
                continue
            for n, w in enumerate(r["warmups"]):                 # form 2: at most four lines (day2.json says so)
                if (w["early_min"] is None) != (w["end"] == "not_warm"):
                    p.add(f"days[{i}].rooms[{k}].warmups[{n}]", "cross", "the minutes early or late go with a room that got warm, and only with that")
        if schema != "boiler-day 1" and d["boiler"]["ot_vendor"]:
            ids = [v["id"] for v in d["boiler"]["ot_vendor"]]
            if ids != sorted(set(ids)) or not set(ids) <= set(VENDOR_IDS):
                p.add(f"days[{i}].boiler.ot_vendor", "order", "only the numbers " + ", ".join(map(str, VENDOR_IDS)) + ", each at most once and in rising order")
            if d["boiler"]["link"] != "opentherm":
                p.add(f"days[{i}].boiler.ot_vendor", "cross", "only an OpenTherm boiler has these numbers")
        if d["boiler"]["asked_min_c"] is not None and d["boiler"]["asked_max_c"] is not None and d["boiler"]["asked_min_c"] > d["boiler"]["asked_max_c"]:
            p.add(f"days[{i}].boiler", "cross", "the lowest water temperature asked is above the highest")
        if d["learned_not_saved"] > d["learned_saves"]:
            p.add(f"days[{i}].learned_not_saved", "cross", "more saves that did not store everything than saves")
    return p
