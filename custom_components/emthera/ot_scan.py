"""The numbers the Hub's round over an OpenTherm boiler found that it has no name for (EISEN-EERSTE-HUIS punt 4, eis 8).

The Hub reads every number of the boiler once and keeps the outcome (``GET /config/boiler-link/scan``). The numbers it names
reach Home Assistant like always (ot_fields.py, over MQTT). A number it does not name (``known`` 0) becomes a sensor here ONLY
when the owner switched that number on, on the Hub's page Ketel under "Onbekende gegevens" (``ha`` 1 in the document): one
place for the switch, the Hub's. The value is the raw 16 bits, with the number in the name; nothing is guessed about its meaning.

What this module does with the document, and nothing else:

* ``wanted(document)``: the numbers that have a sensor now = switched on, not named by the Hub, and with a value now.
* ``OtScanReader``: reads the document (only on an OpenTherm boiler, never on EMS), keeps one sensor per wanted number, and
  takes a sensor away, with its registry entry, when the owner switched the number off, or the boiler gives no value for it
  any more, or the Hub says there is nothing (an EMS boiler, a Hub without the round). A read that fails changes nothing.
* ``diagnostic_scan(document)``: the document as numbers for the diagnostics download.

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


def _bit(value):
    return type(value) is int and value in (0, 1)


def _row(row):
    """[id, raw, age_s, known, moved, ha] of the Hub's document, or None for a row that is not one."""
    if type(row) is not list or len(row) != 6:
        return None
    ot_id, raw, age, known, moved, ha = row
    if (type(ot_id) is not int or not 0 <= ot_id < IDS or type(raw) is not int or not 0 <= raw <= 65535
            or (age is not None and (type(age) is not int or age < 0)) or not (_bit(known) and _bit(moved) and _bit(ha))):
        return None
    return ot_id, raw, age, known, moved, ha


def validate(document):
    """The Hub's scan document, or ValueError when it is not one (the reader then changes nothing)."""
    if type(document) is not dict or document.get("schema") != 1 or type(document.get("state")) is not str:
        raise ValueError("scan schema")
    outcomes, values = document.get("outcomes"), document.get("values")
    if type(outcomes) is not str or len(outcomes) != IDS or type(values) is not list or len(values) > IDS:
        raise ValueError("scan shape")
    return document


def wanted(document):
    """{id: (raw, moved)} of the numbers that get a sensor: switched on by the owner, unknown to the Hub, a value now (outcome v).

    Number 0 is the engine's own status and is never one of them; a number this integration names itself (ot_table.py) has its
    entity already and is left out, so nothing appears twice.
    """
    from .ot_fields import ROW_BY_ID
    result = {}
    outcomes = document["outcomes"]
    for row in document["values"]:
        row = _row(row)
        if row is None:
            continue
        ot_id, raw, _age, known, moved, ha = row
        if ot_id and ha == 1 and known == 0 and outcomes[ot_id] == "v" and ot_id not in ROW_BY_ID:
            result[ot_id] = (raw, moved)
    return result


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
    return {"state": document["state"], "outcomes": document["outcomes"],
            "values": pairs(document["values"]),
            "parameters": listing(document.get("parameters")), "faults": listing(document.get("faults")),
            "skip": [n for n in skip if type(n) is int and not isinstance(n, bool)] if type(skip) is list else []}


class OtScanReader:
    """One per entry with an OpenTherm boiler: reads the document now and then and keeps the sensors of the wanted numbers.

    ``fetch`` is an async function that returns the Hub's document (raises ControllerLinkError when it cannot); ``make(ot_id)``
    makes the sensor of a number, ``add(entities)`` hands new ones to Home Assistant, ``clock()`` is seconds (monotonic).
    """

    def __init__(self, hass, prefix, fetch, make, add, clock):
        self.hass, self.prefix = hass, prefix
        self._fetch, self._make, self._add, self._clock = fetch, make, add, clock
        self.entities = {}      # id: its sensor
        self.values = {}        # id: (raw, moved)
        self._next = 0          # not before this time
        self._running = False
        self._queued = False    # a read was asked for and has not started yet
        self.settled = False    # an EMS boiler was cleaned up
        self._cleaned = False   # the registry was looked through once after a read that worked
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
        """One read now: the document into the sensors. Never raises; a failed read is tried again after RETRY_S."""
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
                if code == "controller_update_required":
                    # A Hub without the round, or a boiler that is not OpenTherm: no numbers, so no sensors.
                    self._next = self._clock() + GONE_EVERY_S
                    self.document = None
                    self.apply({})
                    return
                _LOGGER.debug("OpenTherm scan not read: %s", code)
                self._next = self._clock() + RETRY_S
                return
            self._next = self._clock() + READ_EVERY_S
            self.document = document
            self.apply(wanted(document))
        finally:
            self._running = False

    def apply(self, wanted_now):
        """Make, update and take away the sensors so that exactly ``wanted_now`` has one."""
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
        if not self._cleaned or not wanted_now:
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

    def clean_registry(self, keep):
        """Take every registry entry of ours for a number that is not wanted now (left from before a restart or an update)."""
        from homeassistant.helpers import entity_registry as er
        registry = er.async_get(self.hass)
        head = f"{self.prefix}{PREFIX}"
        for entry in list(registry.entities.values()):
            uid = entry.unique_id
            if entry.platform == _domain() and entry.domain == "sensor" and isinstance(uid, str) and uid.startswith(head):
                tail = uid[len(head):]
                if not (tail.isdigit() and int(tail) in keep):
                    registry.async_remove(entry.entity_id)

    def forget_all(self):
        """The boiler is an EMS boiler: no sensor stays, nothing is asked. Done once until the boiler is OpenTherm again."""
        self.settled = True
        self.apply({})


def _domain():
    from .const import DOMAIN
    return DOMAIN
