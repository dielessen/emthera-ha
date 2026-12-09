"""boiler.fields.v3: the values of an OpenTherm boiler, read-only (wire specification: OT-FIT-plan.md section 6).

A device whose boiler is OpenTherm publishes its values on ``fw/state/ot_fields/<g>`` (retained, group g = id // 16)
and its link on ``fw/config/boiler_link``. Every row is ``[id, raw16, age_ms, state]``; this module knows what an id
is from ONE generated table (ot_table.py, scripts/generate_ot_fields.py): no code per id. A value that means the same
as an existing boiler field (flow, return, modulation, pressure, hot water, outdoor, the status bits, the counters)
is handed to that field's cache record in the unit of that field, so its entity, history, dashboard tile and advice
stay the same ones; only what has no counterpart gets an entity of its own (v1_ot_fields.py).

Nothing here sends anything or grants anything: like every boiler field these values are read-only evidence.
"""
import json
import math
from collections import namedtuple

from .boiler_fields import INDEX_BY_NAME, spec
from .ot_table import POINTS, ROWS
from .unknown_parts import note

CAPABILITY = "boiler.fields.v3"
PROFILE = "opentherm_observed"
FIELDS_TOPIC = "fw/state/ot_fields/"
LINK_TOPIC = "fw/config/boiler_link"
GROUPS = 8                    # g = id // 16, ids 0..127
MAX_ROWS = 16                 # one bucket
MAX_BYTES = 1200              # a group document (the firmware's maximumBoilerGroupBytes)
LINK_MAX_BYTES = 600
LINKS = ("ems", "opentherm", "none")
STAGES = ("reading", "testing", "awaiting_confirmation", "active", "stopping")
CONTACTS = ("never", "in_contact", "lost")
LIMIT_SOURCES = ("reported", "assumed", "none")
VALUE, NO_VALUE, STALE = 0, 1, 2
# Ids the Hub no longer reads or reports (70: its read carries the master's ventilation status; EISEN-EERSTE-HUIS punt 4), but that a Hub
# on older software still sends in its group document. Such a row is not an error: the document is accepted and the row is left out.
RETIRED_IDS = frozenset({70})

Point = namedtuple("Point", "id part kind bit key unit show concept factor cls device_class en nl")
POINT_LIST = tuple(Point(*row) for row in POINTS)
ROW_BY_ID = {row[0]: row for row in ROWS}
POINTS_BY_ID = {}
for _point in POINT_LIST:
    POINTS_BY_ID.setdefault(_point.id, []).append(_point)
CONCEPT_POINTS = tuple(point for point in POINT_LIST if point.concept)
OWN_POINTS = tuple(point for point in POINT_LIST if point.show and not point.concept)
# A status bit that feeds an existing sensor and has a name of its own on an OpenTherm boiler: {boiler field: key}.
OT_NAMES = {point.concept: "ot_" + point.key for point in POINT_LIST if point.concept and point.en}


def _integer(value, low=0, high=9007199254740991):
    return type(value) is int and low <= value <= high


def _small_number(value):
    """An identity part: a whole number or a version like 2.2, never a bool, NaN or infinity."""
    return type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 65535


def readable(ot_id):
    """True for an id of the table that is verified, may be read and needs no index."""
    row = ROW_BY_ID.get(ot_id)
    return row is not None and row[2]


def validate_group(value, group):
    """The ``values`` of one ``fw/state/ot_fields/<g>`` document, or ValueError (then the whole document is refused).

    What says which document it is must be right: schema 1, profile opentherm_observed, this group, and the snapshot's clock
    ``sampled_at_ms`` (without it no row can be placed in time). Everything else is read part by part (1.4.11, EISEN-WAARDEN-
    OPENTHERM-1411 H5): a key this version does not know, a row of a number it does not read, a row in the wrong group or a
    repeated one is left out; a row of a number it reads with a state or a value it does not understand is "no value" for that
    number; a missing ``fields`` is a bucket with no rows. Each part left out is told once (unknown_parts.py). A valid row is
    ``[id, raw16, age_ms, state]``: state 0 (a value: raw and age), 1 (no value now: neither) or 2 (stale: the age, and the raw it
    had, may be missing); an age is never more than the snapshot's own clock. Returns ``value`` itself when every part was
    understood, else a copy with only what was.
    """
    if (type(value) is not dict or not _integer(value.get("schema"), 1, 1) or not _integer(value.get("sampled_at_ms"))
            or value.get("profile") != PROFILE or not _integer(group, 0, GROUPS - 1)):
        raise ValueError("ot group schema")
    topic = FIELDS_TOPIC + str(group)
    changed = False
    for key in value:
        if key not in ("schema", "sampled_at_ms", "profile", "fields"):
            note(topic, "key " + str(key))
            changed = True
    fields = value.get("fields")
    if type(fields) is not list:
        note(topic, "fields")
        fields, changed = [], True
    rows, seen = [], set()
    for field in fields:
        row = _group_row(field, group, value["sampled_at_ms"], topic, seen)
        if row is not None:
            seen.add(row[0])
            rows.append(row)
        if row is None or row is not field:
            changed = True
    if not changed:
        return value
    return {"schema": 1, "sampled_at_ms": value["sampled_at_ms"], "profile": PROFILE, "fields": rows}


def _group_row(field, group, sampled, topic, seen):
    """One row as this version reads it: the row itself, a "no value" row of its number, or None (left out)."""
    if type(field) is not list or not field:
        note(topic, "row")
        return None
    ot_id = field[0]
    if not _integer(ot_id, 0, 127) or ot_id // 16 != group or ot_id in seen:
        note(topic, "row of number " + str(ot_id))
        return None
    if ot_id not in ROW_BY_ID or (not readable(ot_id) and ot_id not in RETIRED_IDS):
        note(topic, "number " + str(ot_id))   # a number this version does not read
        return None
    if len(field) > 4:
        note(topic, "more parts in the row of number " + str(ot_id))
        field = field[:4]
    if len(field) == 4:
        _, raw, age, state = field
        if (_integer(state, 0, 2) and (raw is None or _integer(raw, 0, 65535)) and (age is None or _integer(age, 0, sampled))
                and not (state == VALUE and (raw is None or age is None))
                and not (state == NO_VALUE and (raw is not None or age is not None))
                and not (state == STALE and raw is not None and age is None)):
            return field
        what = "state " + str(state) if not _integer(state, 0, 2) else "value"
    else:
        what = "row"
    note(topic, what + " of number " + str(ot_id))   # a number it reads, with something it does not understand: no value
    return [ot_id, None, None, NO_VALUE]


def validate_group_document(raw, group):
    """A whole ``fw/state/ot_fields/<g>`` payload (text): its ``values`` (validate_group), or ValueError."""
    if not isinstance(raw, str) or not raw or len(raw) > MAX_BYTES:
        raise ValueError("ot group bytes")
    document = json.loads(raw)
    if (type(document) is not dict or not _integer(document.get("schema"), 1, 1) or type(document.get("group")) is not int
            or document["group"] != group or "values" not in document):
        raise ValueError("ot group envelope")
    for key in document:
        if key not in ("schema", "group", "values"):
            note(FIELDS_TOPIC + str(group), "key " + str(key))
    return validate_group(document["values"], group)


LINK_KEYS = ("schema", "link", "stage", "contact", "identity", "config", "limit", "test")
_LINK_PARTS = {"identity": ("member", "type", "version", "ot", "digest"), "config": ("dhw", "modulating", "cooling", "ch2"),
               "limit": ("c", "source"), "test": ("passed", "at_age_s")}


def _link_part(name, key, item):
    if name == "identity":
        return item is not None and _small_number(item)
    if name == "config" or (name, key) == ("test", "passed"):
        return type(item) is bool
    if (name, key) == ("limit", "c"):
        return item is not None and type(item) in (int, float) and math.isfinite(item) and 0 <= item <= 150
    if (name, key) == ("limit", "source"):
        return item in LIMIT_SOURCES
    return item is not None and _integer(item)   # test.at_age_s


def validate_link(raw):
    """``fw/config/boiler_link`` (retained): the document with every known part, or ValueError.

    Refused whole only when it cannot be this document: not JSON, not an object, too long, schema not 1, or ``link`` not one of
    ems, opentherm, none (that word decides "one boiler bus per device", boiler_fields.BoilerFieldCache.accept_link). Every other
    part is read on its own (1.4.11, H5): a word or a value this version does not know, or a part that is missing, is None ("no
    value") and told once (unknown_parts.py); a key it does not know is left out. The result always has the same keys, so the
    sensor "Ketelverbinding" and its attributes read it the same way; a stage it does not know reads "no value", never a refusal.
    """
    if not isinstance(raw, str) or not raw or len(raw) > LINK_MAX_BYTES:
        raise ValueError("boiler link bytes")
    value = json.loads(raw)
    if type(value) is not dict or not _integer(value.get("schema"), 1, 1) or value.get("link") not in LINKS:
        raise ValueError("boiler link schema")
    for key in value:
        if key not in LINK_KEYS:
            note(LINK_TOPIC, "key " + str(key))
    result = {"schema": 1, "link": value["link"]}
    for key, words in (("stage", STAGES), ("contact", CONTACTS)):
        result[key] = value.get(key) if value.get(key) in words else None
        if result[key] is None:
            note(LINK_TOPIC, key + " " + str(value.get(key)))
    for name, keys in _LINK_PARTS.items():
        part = value.get(name)
        if type(part) is not dict:
            note(LINK_TOPIC, name)
            part = {}
        for key in part:
            if key not in keys:
                note(LINK_TOPIC, f"key {name}.{key}")
        result[name] = {}
        for key in keys:
            item = part.get(key)
            ok = _link_part(name, key, item) or (item is None and key in part and _LINK_NULL.get((name, key), False))
            result[name][key] = item if ok else None
            if not ok:
                note(LINK_TOPIC, f"{name}.{key}")
    return result


# The parts of the link document that may be null (no value): every identity part, limit.c, test.at_age_s.
_LINK_NULL = {**{("identity", key): True for key in _LINK_PARTS["identity"]}, ("limit", "c"): True, ("test", "at_age_s"): True}


def signed(raw, bits):
    return raw - (1 << bits) if raw >= 1 << (bits - 1) else raw


def part_of(point, raw):
    """The bits of ``raw`` this point is made of: the whole 16 bits, or one byte."""
    return raw if point.part == "w" else raw >> 8 & 255 if point.part == "hi" else raw & 255


def decode(point, raw):
    """The value of a point from the raw 16 bits of its id: a number, or for a bit 0 or 1."""
    part = part_of(point, raw)
    if point.kind == "bit":
        return part >> point.bit & 1
    if point.kind == "f88":
        return round(signed(raw, 16) / 256, 2)
    if point.kind == "s16":
        return signed(raw, 16)
    if point.kind == "s8":
        return signed(part, 8)
    return part


def concept_raw(point, raw):
    """The raw value of the boiler field this point feeds, in that field's own unit (boiler_fields.FIELDS)."""
    value = decode(point, raw)
    if point.kind == "bit":
        return value
    return round(value * spec(INDEX_BY_NAME[point.concept])[2] * point.factor)


class OtFieldCache:
    """What the boiler link reported: the last row of every id and the link document (retained configuration)."""

    def __init__(self):
        self.link = None   # the last valid fw/config/boiler_link document
        self.clear()

    def clear(self):
        self.records = {}   # id: (raw or None, observed_ms or None, state)
        self.sampled = {}   # group: sampled_at_ms of the newest document

    def __eq__(self, other):
        return (isinstance(other, OtFieldCache)
                and (self.link, self.records, self.sampled) == (other.link, other.records, other.sampled))

    __hash__ = None

    def value(self, point):
        """The decoded value of a point, only for a row that holds one now (state 0)."""
        record = self.records.get(point.id)
        if record is None or record[2] != VALUE or record[0] is None:
            return None
        return decode(point, record[0])

    def has_value(self, point):
        record = self.records.get(point.id)
        return record is not None and record[2] == VALUE and record[0] is not None


def apply_group(cache, value, group, now):
    """A validated group (``validate_group``) into a BoilerFieldCache: the id rows, and their share of the existing
    boiler fields. Returns False for a document older than one already seen (retained redelivery)."""
    sampled = value["sampled_at_ms"]
    ot = cache.ot
    if sampled < ot.sampled.get(group, -1):
        return False
    if not cache.state_mode:
        cache.reset()
        cache.state_mode = True
    ot.sampled[group] = sampled
    fields = [field for field in value["fields"] if field[0] not in RETIRED_IDS]
    listed = {field[0] for field in fields}
    for gone in [ot_id for ot_id in ot.records if ot_id // 16 == group and ot_id not in listed]:
        # No longer supported by the boiler (a group document lists every supported id of its bucket).
        del ot.records[gone]
        for point in POINTS_BY_ID.get(gone, ()):
            if point.concept:
                _store(cache, point, (INDEX_BY_NAME[point.concept], None, None, 0, 0), None, sampled, now)
    for ot_id, raw, age, state in fields:
        observed = sampled - age if age is not None else None
        ot.records[ot_id] = (raw, observed, state)
        for point in POINTS_BY_ID.get(ot_id, ()):
            if not point.concept:
                continue
            index = INDEX_BY_NAME[point.concept]
            if state == VALUE:
                field = (index, concept_raw(point, raw), observed, 0, ot_id)
            else:  # the boiler has no value now, or it is stale: seen, without a value (an entity shows unknown)
                field = (index, None, observed if observed is not None else sampled, 0, ot_id)
            _store(cache, point, field, math.inf, sampled, now)
    cache.profile = PROFILE
    cache.sampled = max(cache.sampled, sampled)
    cache.received = now
    cache.invalid = False
    cache.sequence += 1
    if cache.first_state_at is None:
        cache.first_state_at = now
    return True


def _store(cache, point, field, deadline, sampled, now):
    index = field[0]
    if sampled < cache.sampled_by_index.get(index, -1):
        return
    cache.records[index] = (tuple(field), deadline)
    cache.sampled_by_index[index] = sampled
    cache.read_at[index] = (sampled, now)


def diagnostic_rows(cache):
    """The OpenTherm part of the diagnostics file: every id that answered (raw value, age at the Hub's sampling, state
    0 value, 1 the boiler has no value, 2 stale) and what the boiler says about itself. Numbers only: no names, no
    addresses."""
    ot = cache.ot
    rows = []
    for ot_id in sorted(ot.records):
        raw, observed, state = ot.records[ot_id]
        sampled = ot.sampled.get(ot_id // 16)
        age = sampled - observed if observed is not None and sampled is not None else None
        rows.append({"id": ot_id, "raw": raw, "age_ms": age, "state": state})
    link = ot.link or {}
    identity = link.get("identity") or {}
    return {"rows": rows,
            "boiler": {key: identity.get(key) for key in ("member", "type", "version", "ot")},
            "link": {key: link.get(key) for key in ("stage", "contact")}}
