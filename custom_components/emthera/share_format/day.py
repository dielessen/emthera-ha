"""The short day report "boiler-day 1" (EISEN-MEEKIJKEN-TESTERS D, step 3): the third format of the Hub's automatic sharing, beside the bundle
(material.py) and the request to forget (forget.py). Once a day, while the permission is on, the Hub sends the figures of the day before (and of
the days a send did not get through, at most seven). day.json is the fixed list; a key that is not listed makes the whole report invalid. The walk
is the bundle's (material._walk: the same kinds of node, the same text guard). Standard library only."""
import json
from pathlib import Path

from . import fmt, material

SCHEMA = "boiler-day 1"
DATA = Path(__file__).resolve().parent
_CACHE = {}


def spec():
    if "spec" not in _CACHE:
        _CACHE["spec"] = fmt.load_json_file(DATA / "day.json")
    return _CACHE["spec"]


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
    if type(doc) is not dict or doc.get("schema") != SCHEMA:
        p.add("schema", "word", f'must be "{SCHEMA}"')
        return p
    material._walk(p, "", doc, spec()["root"], 0)
    if p:
        return p
    if doc["permission"]["yes"] is not True:
        p.add("permission.yes", "consent", "a report is only valid with the permission")
    days = [d["day"] for d in doc["days"]]
    if days != sorted(set(days)):
        p.add("days", "order", "the days come once each, the oldest first")
    for i, d in enumerate(doc["days"]):
        for k, r in enumerate(d["rooms"]):
            if len(r["warmups"]) + r["not_warm"] > 4:
                p.add(f"days[{i}].rooms[{k}]", "size", "at most four warm-ups a day")
        if d["boiler"]["asked_min_c"] is not None and d["boiler"]["asked_max_c"] is not None and d["boiler"]["asked_min_c"] > d["boiler"]["asked_max_c"]:
            p.add(f"days[{i}].boiler", "cross", "the lowest water temperature asked is above the highest")
        if d["learned_not_saved"] > d["learned_saves"]:
            p.add(f"days[{i}].learned_not_saved", "cross", "more saves that did not store everything than saves")
    return p
