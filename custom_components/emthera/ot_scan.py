"""The numbers the Hub's round over an OpenTherm boiler found that it has no name for (EISEN-EERSTE-HUIS punt 4, eis 8).

The Hub reads every number of the boiler once and keeps the outcome (``GET /config/boiler-link/scan``). The numbers it names
reach Home Assistant like always (ot_fields.py, over MQTT). A number it does not name (``known`` 0) becomes a sensor here ONLY
when the owner switched that number on, on the Hub's page Ketel under "Onbekende gegevens" (``ha`` 1 in the document): one
place for the switch, the Hub's. The value is the raw 16 bits, with the number in the name; nothing is guessed about its meaning.

What this module does with the document, and nothing else:

* ``wanted(document)``: the numbers that get a NEW sensor = switched on, not named by the Hub or this integration, a value now.
* ``OtScanReader``: reads the document (only on an OpenTherm boiler, never on EMS) and keeps one sensor per number the owner
  switched on (1.4.11, EISEN-WAARDEN-OPENTHERM-1411 H7). A sensor goes away only when the owner switches the number off on the
  Hub, when an entity with a name of this integration has a value for the same number, or when the boiler is an EMS boiler.
  It stays, with "no value", when the boiler gives no value for it now; with its last value while a new round has not reached
  it yet; and it is not touched at all when a read fails, the Hub answers "no such route", or Home Assistant has just started
  and not read yet. 1.4.10 took it away in all those cases.
* ``diagnostic_scan(document)``: the document as numbers for the diagnostics download.

What this version does not know in the document (a key, a seventh part of a row, a letter) is left out and told once
(unknown_parts.py).

Unique ID: ``{prefix}_ot_scan_<id>``. No Repairs item, no notification: this is information.
"""
from __future__ import annotations

import logging

_LOGGER = logging.getLogger(__name__)

READ_EVERY_S = 300          # an owner who switches a number on sees its sensor within this time
RETRY_S = 60                # after a read that failed
GONE_EVERY_S = 3600         # a Hub that answers "no such route" (older software) is asked again after this
IDS = 256
PREFIX = "_ot_scan_"
KEYS = ("schema", "state", "outcomes", "values")


def unique_id(prefix, ot_id):
    return f"{prefix}{PREFIX}{ot_id}"


LETTERS = "vnuxscw-"   # value, no value, unknown to the boiler, no answer, skipped, command, write only, not asked
ROUTE = "/config/boiler-link/scan"


def _bit(value):
    return type(value) is int and value in (0, 1)


def _row(row):
    """[id, raw, age_s, known, moved, ha] of the Hub's document, or None for a row that is not one. A later part than the sixth is
    one this version does not know: the first six are read (H5)."""
    if type(row) is not list or len(row) < 6:
        return None
    if len(row) > 6:
        _note("more parts in a row")
    ot_id, raw, age, known, moved, ha = row[:6]
    if (type(ot_id) is not int or not 0 <= ot_id < IDS or type(raw) is not int or not 0 <= raw <= 65535
            or (age is not None and (type(age) is not int or age < 0)) or not (_bit(known) and _bit(moved) and _bit(ha))):
        return None
    return ot_id, raw, age, known, moved, ha


def _note(part):
    from .unknown_parts import note
    note(ROUTE, part)


def validate(document):
    """The Hub's scan document, or ValueError when it is not one (the reader then changes nothing).

    What it must have: schema 1, a letter for each of the 256 numbers and a list of rows. A longer letter string or a key this
    version does not know is left out (told once); a "state" that is not a word reads as none."""
    if type(document) is not dict or document.get("schema") != 1:
        raise ValueError("scan schema")
    outcomes, values = document.get("outcomes"), document.get("values")
    if type(outcomes) is not str or len(outcomes) < IDS or type(values) is not list:
        raise ValueError("scan shape")
    if len(outcomes) > IDS:
        _note("more than 256 letters")
    for letter in set(outcomes[:IDS]) - set(LETTERS):
        _note("letter " + letter)
    if type(document.get("state")) is not str:
        _note("state")
    return document


def rows_of(document):
    """{id: (raw, known, moved, ha)} of the valid rows, each number once (its first row)."""
    rows = {}
    for row in document["values"]:
        row = _row(row)
        if row is not None and row[0] not in rows:
            ot_id, raw, _age, known, moved, ha = row
            rows[ot_id] = (raw, known, moved, ha)
    return rows


def wanted(document):
    """{id: (raw, moved)} of the numbers that get a NEW sensor: switched on by the owner, unknown to the Hub, a value now (v).

    Number 0 is the engine's own status and is never one of them; a number this integration names itself (ot_table.py) has its
    entity already and gets none, so nothing appears twice. (A sensor that is there already follows OtScanReader.apply_document.)
    """
    from .ot_fields import ROW_BY_ID
    outcomes = document["outcomes"]
    return {ot_id: (raw, moved) for ot_id, (raw, known, moved, ha) in rows_of(document).items()
            if ot_id and ha == 1 and known == 0 and outcomes[ot_id] == "v" and ot_id not in ROW_BY_ID}


def diagnostic_scan(document):
    """The outcome of the round for the diagnostics download: numbers and counts only (no name, no address, no time of day).

    ``outcomes`` is the Hub's 256 letters; ``values`` are ``[id, raw]`` of every number that has a value; ``parameters`` and
    ``faults`` are the counts and the raw values of the two lists; ``skip`` the numbers later rounds skip.
    """
    def pairs(rows):
        return [[row[0], row[1]] for row in rows if type(row) is list and len(row) >= 2
                and type(row[0]) is int and type(row[1]) is int and not isinstance(row[0], bool) and not isinstance(row[1], bool)]

    def listing(part):
        part = part if type(part) is dict else {}
        return {"said": part["said"] if type(part.get("said")) is int else None,
                "read": part["read"] if type(part.get("read")) is int else None,
                "outcomes": part["outcomes"] if type(part.get("outcomes")) is str and len(part["outcomes"]) <= 512 else None,
                "values": pairs(part["values"]) if type(part.get("values")) is list else []}

    skip = document.get("skip")
    return {"state": document["state"] if type(document.get("state")) is str else None, "outcomes": document["outcomes"][:IDS],
            "values": pairs(document["values"]),
            "parameters": listing(document.get("parameters")), "faults": listing(document.get("faults")),
            "skip": [n for n in skip if type(n) is int and not isinstance(n, bool)] if type(skip) is list else []}


class OtScanReader:
    """One per entry with an OpenTherm boiler: reads the document now and then and keeps the sensors of the numbers switched on.

    ``fetch`` is an async function that returns the Hub's document (raises ControllerLinkError when it cannot); ``make(ot_id)``
    makes the sensor of a number, ``add(entities)`` hands new ones to Home Assistant, ``clock()`` is seconds (monotonic);
    ``named_value(ot_id)`` says whether an entity with a name of this integration has a value for that number now.
    """

    def __init__(self, hass, prefix, fetch, make, add, clock, named_value=None):
        self.hass, self.prefix = hass, prefix
        self._fetch, self._make, self._add, self._clock = fetch, make, add, clock
        self._named_value = named_value or (lambda ot_id: False)
        self.entities = {}      # id: its sensor
        self.values = {}        # id: (raw or None, moved)
        self._next = 0          # not before this time
        self._running = False
        self._queued = False    # a read was asked for and has not started yet
        self.settled = False    # an EMS boiler was cleaned up
        self._cleaned = False   # the sensors registered before this start were looked at, after a read that worked
        self.document = None    # the last valid document read (for the diagnostics)
        self.reads = 0          # requests made (tests)

    @property
    def read_pending(self):
        return self._running

    def due(self):
        return not (self._running or self._queued) and self._clock() >= self._next

    def kick(self):
        """Read now if it is time (a callback of the entry's listener): starts the read as a task, once."""
        self.settled = False
        if self.due():
            self._queued = True
            self.hass.async_create_task(self.async_read(), "Emthera OpenTherm scan read")

    async def async_read(self):
        """One read now: the document into the sensors. Never raises; a read that fails changes nothing (H7)."""
        self._queued = False
        if self._running:
            return
        self._running = True
        try:
            self.reads += 1
            try:
                document = validate(await self._fetch())
            except Exception as err:  # noqa: BLE001  nothing here may take the other entities down
                code = str(err)
                # A Hub without the round answers "no such route" (controller_update_required): asked again after an hour. In
                # 1.4.10 that took every sensor away; now nothing changes (an EMS boiler is cleaned up by forget_all).
                self._next = self._clock() + (GONE_EVERY_S if code == "controller_update_required" else RETRY_S)
                _LOGGER.debug("OpenTherm scan not read: %s", code)
                return
            self._next = self._clock() + READ_EVERY_S
            self.document = document
            self.apply_document(document)
        finally:
            self._running = False

    def apply_document(self, document):
        """The sensors after a read that worked (1.4.11, H7). Per number with a sensor, or switched on with a value now:

        * a row with the owner's switch off, or an entity with a name of this integration that has a value: the sensor goes;
        * a value now (v): the sensor shows it (a new sensor only for what ``wanted`` gives);
        * not asked yet (-, a new round): the sensor keeps its last value;
        * anything else (no value now, no answer, a letter this version does not know, no row): the sensor stays with no value.
        The sensors registered before this start of Home Assistant are made again on the first such read, by the same rules."""
        outcomes = document["outcomes"]
        rows = rows_of(document)
        new_ones = wanted(document)
        registered = set() if self._cleaned else self._registered()
        self._cleaned = True
        new = []
        for ot_id in sorted(set(self.entities) | set(new_ones) | registered):
            row = rows.get(ot_id)
            if (row is not None and row[3] == 0) or self._named_value(ot_id):
                self.remove(ot_id)
                continue
            letter = outcomes[ot_id]
            if letter == "v" and row is not None:
                value = (row[0], row[2])
            elif letter == "-":
                value = self.values.get(ot_id, (None, 0))
            else:
                value = (None, 0)
            self.values[ot_id] = value
            entity = self.entities.get(ot_id)
            if entity is None:
                entity = self.entities[ot_id] = self._make(ot_id)
                new.append(entity)
            elif entity.added:
                entity.write_if_changed()
        if new:
            self._add(new)

    def apply(self, wanted_now):
        """Exactly ``wanted_now`` {id: (raw, moved)} has a sensor; every other one goes, also from the registry. Used for an EMS
        boiler (forget_all, with nothing wanted)."""
        new = []
        for ot_id, (raw, moved) in sorted(wanted_now.items()):
            self.values[ot_id] = (raw, moved)
            entity = self.entities.get(ot_id)
            if entity is None:
                entity = self.entities[ot_id] = self._make(ot_id)
                new.append(entity)
            elif entity.added:
                entity.write_if_changed()
        for ot_id in [n for n in self.entities if n not in wanted_now]:
            self.remove(ot_id)
        for ot_id in [n for n in self.values if n not in wanted_now]:
            del self.values[ot_id]
        if new:
            self._add(new)
        self._cleaned = True
        self.clean_registry(set(wanted_now))

    def remove(self, ot_id):
        entity = self.entities.pop(ot_id, None)
        self.values.pop(ot_id, None)
        from homeassistant.helpers import entity_registry as er
        registry = er.async_get(self.hass)
        entity_id = registry.async_get_entity_id("sensor", _domain(), unique_id(self.prefix, ot_id))
        if entity_id is not None:
            registry.async_remove(entity_id)   # takes the state with it
        elif entity is not None and entity.added:
            self.hass.async_create_task(entity.async_remove())

    def _ours(self):
        """{id: entity_id} of the registry entries of this entry's scan sensors."""
        from homeassistant.helpers import entity_registry as er
        registry = er.async_get(self.hass)
        head = f"{self.prefix}{PREFIX}"
        found = {}
        for entry in list(registry.entities.values()):
            uid = entry.unique_id
            if entry.platform == _domain() and entry.domain == "sensor" and isinstance(uid, str) and uid.startswith(head):
                tail = uid[len(head):]
                found[int(tail) if tail.isdigit() and 0 < int(tail) < IDS else tail] = entry.entity_id
        return found

    def _registered(self):
        return {ot_id for ot_id in self._ours() if type(ot_id) is int}

    def clean_registry(self, keep):
        """Take every registry entry of ours for a number not in ``keep`` (an EMS boiler: nothing is kept)."""
        from homeassistant.helpers import entity_registry as er
        registry = er.async_get(self.hass)
        for ot_id, entity_id in self._ours().items():
            if ot_id not in keep:
                registry.async_remove(entity_id)

    def forget_all(self):
        """The boiler is an EMS boiler: no sensor stays, nothing is asked. Done once until the boiler is OpenTherm again."""
        self.settled = True
        self.apply({})


def _domain():
    from .const import DOMAIN
    return DOMAIN
