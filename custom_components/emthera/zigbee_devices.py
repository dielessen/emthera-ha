"""The Zigbee devices of the Hub in Home Assistant (1.4.14, the agreement ZH0).

The Hub tells them in ``GET /radio/devices`` only: a device with ``tech`` "zigbee" in ``devices`` and the block ``zigbee``. Nothing of
them is on MQTT but the temperature of the room they measure (its ``source`` is ``zigbee.<name>``). hub_reads.py asks that route every
READ_SECONDS; this module keeps the answer on the hub and hands it to the places that show a device paired straight with the Hub:

- a valve (``kind`` "valve") stands among the radiator valves of its room (``with_valves``), as one paired over Bluetooth. It is in no valve
  record: nothing here is ever written there;
- a thermometer (``kind`` "thermometer") is a device of its own with its temperature and battery (``ZigbeeSensor``), as a Bluetooth sensor.
  In the room plan it is the source ``{"type": "ha", "id": "zigbee.<name>"}``: no entity of Home Assistant (``is_source``), so it is never
  looked up, asked, judged or reported missing as one, and always sent back as it was.

The way is chosen by ``tech``, never by the name. A Hub without the block has no Zigbee: nothing here shows. No answer holds an address, and
only the fields named here are kept.
"""
from __future__ import annotations

import logging
import re

from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.util.unit_conversion import TemperatureConverter

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

PREFIX = "zigbee."
NAME = re.compile(r"zb([1-9][0-9]{0,3})")
MODEL = "zigbee"  # the model of a Zigbee valve among a room's valves; never one of the valve record (e32_valves.MODELS)
READ_SECONDS = 5 * 60
STALE_SECONDS = 4 * READ_SECONDS  # this long without an answer: what it said no longer counts
GONE_SECONDS = 60  # a device missing from two answers at least this far apart is forgotten on the Hub
OFFLINE_SECONDS = 2 * 60 * 60  # a valve not heard for so long is "offline", as the Hub says it of a Bluetooth valve
STATES = ("paired", "found", "pair_again", "leaving", "unknown")
LINKS = ("silent", "no_answer", "stays_off", "radio")  # stays_off: a valve that answers and still stands on "off" after two commands
BLOCK_STATES = ("off", "starting", "on", "failed", "radio_needs_update", "no_radio")
METRICS = ("temperature", "battery")
# The same names as the Hub's own pages (ui-messages-zigbee.js).
NAMES = {"en": {"valve": "Zigbee valve {n}", "thermometer": "Zigbee thermometer {n}"},
         "nl": {"valve": "Zigbee-kraan {n}", "thermometer": "Zigbee-thermometer {n}"}}
# What is wrong with a thermometer (its attribute ``problem``); a valve's words are e32_valves.LINK_TEXT.
PROBLEMS = {
    "en": {"found": "This device has no room yet, so it does nothing.",
           "pair_again": "The Hub cannot reach this device any more. Pair it again on the Hub.",
           "silent": "The Hub has not heard this thermometer for a while. Check its battery and its distance.",
           "radio": "Zigbee does not work on the Hub now."},
    "nl": {"found": "Dit apparaat heeft nog geen ruimte en doet dus niets.",
           "pair_again": "De Hub bereikt dit apparaat niet meer. Koppel het opnieuw op de Hub.",
           "silent": "De Hub hoorde deze thermometer al een tijd niet. Controleer de batterij en de afstand.",
           "radio": "Zigbee werkt nu niet op de Hub."}}
# HA1: the Hub lost the pairing with all of them (its reason "network_gone"), and what the heating does meanwhile. A room without a
# reading keeps its last one for half an hour and then asks for no heat (src/control/RoomDemand.h); a valve keeps what it was sent.
GONE = {"en": "The Hub lost the pairing with your Zigbee devices. Pair them again on the Hub. Their rooms stay.",
        "nl": "De Hub is de koppeling met je Zigbee-apparaten kwijt. Koppel ze opnieuw op de Hub. Hun ruimte blijft bewaard."}
MEANWHILE = {"en": {"thermometer": "A room with only a Zigbee thermometer asks for no heat after half an hour.",
                    "valve": "Your Zigbee valves keep the last temperature they got."},
             "nl": {"thermometer": "Een ruimte met alleen een Zigbee-thermometer vraagt na een half uur geen warmte meer.",
                    "valve": "Je Zigbee-kranen houden de laatste temperatuur die ze kregen."}}
GONE_ISSUE = "e32_zigbee_gone"
# What is wrong in a few words, behind a temperature or a name (HA2, HA3).
SHORT = {"en": {"pair_again": "cannot be reached, pair it again on the Hub", "radio": "Zigbee does not work now"},
         "nl": {"pair_again": "niet bereikbaar, koppel hem opnieuw op de Hub", "radio": "Zigbee werkt nu niet"}}
NOT_HEARD = {"en": ("not heard", "not heard for {n} {unit}", (("day", "days"), ("hour", "hours"), ("minute", "minutes"))),
             "nl": ("niet gehoord", "{n} {unit} niet gehoord", (("dag", "dagen"), ("uur", "uur"), ("minuut", "minuten")))}
# The states of the entity "Status" of a thermometer; their words are its translation (the sentences of PROBLEMS).
STATUSES = ("fine", "found", "pair_again", "silent", "radio", "waiting")
SAME_MOMENT_SECONDS = 30  # two answers about the same message differ by the time the answer took


# -- names and sources ------------------------------------------------------------------------------------------------

def is_name(name):
    return type(name) is str and NAME.fullmatch(name) is not None


def is_source(entity_id):
    """Whether a source of type "ha" is a Zigbee thermometer of the Hub: never an entity of Home Assistant."""
    return type(entity_id) is str and entity_id.startswith(PREFIX)


def is_entity(source):
    """Whether a source of the plan is an entity of Home Assistant."""
    return type(source) is dict and source.get("type") == "ha" and not is_source(source.get("id"))


def own_source(source):
    """Whether the Hub reads this source of the plan itself (over Bluetooth or Zigbee)."""
    return type(source) is dict and (source.get("type") == "ble" or source.get("type") == "ha" and is_source(source.get("id")))


def shown_name(name, kind, lang="en", device=None):
    """The one name of a device on every screen: the owner's (given on the Hub), else its kind and its fixed number within that kind
    ("Zigbee valve 2"). Without the Hub's word on it: the number of its key."""
    if device is not None and device["label"]:
        return device["label"]
    if device is not None and device["number"]:
        return NAMES.get(lang, NAMES["en"])[kind].format(n=device["number"])
    match = NAME.fullmatch(name) if type(name) is str else None
    return NAMES.get(lang, NAMES["en"])[kind].format(n=match.group(1)) if match is not None else name


# -- the answer of the Hub --------------------------------------------------------------------------------------------

def _number(value, low, high):
    return value if type(value) in (int, float) and low <= value <= high else None


def _words(value):
    return value.strip()[:64] or None if type(value) is str else None


def decode(answer):
    """(the block ``zigbee`` or None without Zigbee, {name: device}) of a GET /radio/devices answer; None when it is no such answer.

    A device of an unknown kind is left out; one in a state this version does not know stays, as "unknown"; a value that is missing or
    not to be read is None."""
    if type(answer) is not dict or type(answer.get("devices")) is not list:
        return None
    block = answer.get("zigbee")
    if type(block) is not dict:
        return None, {}
    found = {}
    for row in answer["devices"]:
        if (type(row) is not dict or row.get("tech") != "zigbee" or not is_name(row.get("name")) or type(row.get("state")) is not str
                or row.get("kind") not in ("valve", "thermometer") or row["name"] in found):
            continue
        room, heard, link, number = row.get("room"), row.get("heard_s"), row.get("link"), row.get("kind_number")
        found[row["name"]] = {
            "name": row["name"], "kind": row["kind"], "label": _words(row.get("label")),
            "number": number if type(number) is int and 0 < number < 10000 else None,
            "state": row["state"] if row["state"] in STATES else "unknown", "room": room if type(room) is str and room else None,
            "maker": _words(row.get("maker")), "model": _words(row.get("model")), "software": _words(row.get("software")),
            "tested": row.get("tested") is not False, "battery": _number(row.get("battery"), 0, 100),
            "heard_s": heard if type(heard) is int and heard >= 0 else None, "measured_c": _number(row.get("measured_c"), -40, 85),
            "target_c": _number(row.get("target_c"), 4, 35), "link": link if link in LINKS and (link != "stays_off" or row["kind"] == "valve") else None}
    state = block.get("state")
    return {"state": state if state in BLOCK_STATES else None, "reason": _words(block.get("reason"))}, found


@callback
def note_answer(hub, answer):
    """Keep one answer on the hub and tell its listeners; False when it was no answer to read."""
    decoded = decode(answer)
    if decoded is None:
        return False
    block, devices = decoded
    hub.zigbee_supported = block is not None
    hub.zigbee_block, hub.zigbee_devices = block, devices
    hub.zigbee_read_at = hub.clock() if block is not None else None
    hub.refresh_valves()
    hub.notify()
    return True


def in_use(hub):
    """Whether this Hub uses Zigbee; None while it has not said it. The same rule as the Hub's own page (data/html/radio.js): with a
    radio chip that does not run the state is "no_radio", also when Zigbee is off, so the Hub's list of devices counts as well."""
    if getattr(hub, "zigbee_supported", None) is None:
        return None
    return bool(hub.zigbee_devices) or (hub.zigbee_block or {}).get("state") in ("on", "starting", "failed")


def current(hub):
    """{name: device} while the last answer still counts, else {}."""
    at = getattr(hub, "zigbee_read_at", None)
    if at is None or not 0 <= hub.clock() - at <= STALE_SECONDS:
        return {}
    return hub.zigbee_devices


def problem(device):
    """Why a device does not do its work: "found" (no room), "pair_again", or its link (LINKS), or None."""
    return device["state"] if device["state"] in ("found", "pair_again") else device["link"]


def pairing_lost(hub):
    """HA1: None, or what the lost pairing means for the heating: a word of MEANWHILE ("" when it means nothing for it)."""
    block = getattr(hub, "zigbee_block", None) or {}
    kinds = {d["kind"] for d in hub.zigbee_devices.values() if d["state"] != "leaving"} if block.get("state") == "failed" else set()
    if block.get("reason") != "network_gone" or not kinds:
        return None
    return "thermometer" if room_devices(hub, "thermometer") else "valve" if room_devices(hub) else ""


def not_heard(seconds, lang="en"):
    """How long a device is silent, in words ("not heard for 2 hours")."""
    plain, text, units = NOT_HEARD.get(lang, NOT_HEARD["en"])
    for size, names in zip((86400, 3600, 60), units):
        if seconds is not None and seconds >= size:
            return text.format(n=seconds // size, unit=names[seconds // size != 1])
    return plain


def short_problem(item, lang="en"):
    """The few words behind the temperature of a thermometer (HA3), or None."""
    if item["problem"] in ("silent", "no_answer"):
        return not_heard(item["age_s"], lang)
    return SHORT.get(lang, SHORT["en"]).get(item["problem"])


# -- valves -----------------------------------------------------------------------------------------------------------

def valve_row(device, counts=True, heard=None):
    """A Zigbee valve as a row of its room's valve document (e32_valves). The Hub says ``silent`` after a quarter
    of an hour: that stands with the valve, and only OFFLINE_SECONDS without a word (``heard``) makes it "offline", with its Repair, as for
    a Bluetooth valve. ``counts``: False once the last answer is too old, then only the valve itself is known."""
    row = {"name": device["name"], "model": MODEL, "role": "radiator", "health": "unknown"}
    if not counts:
        return row
    link = "not_paired" if device["state"] == "pair_again" else device["link"]
    if device["state"] != "unknown":
        row["health"] = "ok" if link != "silent" else "unknown" if heard is None else "offline" if heard >= OFFLINE_SECONDS else "ok"
    if device["battery"] is not None:
        row["battery_pct"] = round(device["battery"])
    if device["target_c"] is not None:
        row["setpoint_c"] = device["target_c"]
    if link is not None:
        row["link"] = link
    return row


def is_valve(row):
    return type(row) is dict and row.get("model") == MODEL


def room_devices(hub, kind="valve"):
    """{room id: [device, ...]} of the devices of a kind that are in a room (also one to pair again, not one that leaves)."""
    rooms = {}
    for device in (getattr(hub, "zigbee_devices", None) or {}).values():
        if device["kind"] == kind and device["room"] and device["state"] in ("paired", "pair_again", "unknown"):
            rooms.setdefault(device["room"], []).append(device)
    return rooms


def with_valves(hub, valves):
    """The rooms' valve documents of the telemetry with the Zigbee valves in them. A new dict: the telemetry's own stays as it was."""
    rooms = room_devices(hub)
    if not rooms:
        return valves
    counts, valves = bool(current(hub)), dict(valves)
    for room_id, devices in rooms.items():
        document = valves.get(room_id) or {"id": room_id, "room": room_id, "valves": []}
        valves[room_id] = {**document, "valves": [*document.get("valves", []), *(valve_row(d, counts, age(hub, d)) for d in devices)]}
    return valves


def only_valves(room):
    """Whether a room has valves and all of them are Zigbee valves: the Hub keeps no valve control for it."""
    rows = (room or {}).get("valves") or []
    return bool(rows) and all(is_valve(row) for row in rows)


def valve_names(hub, lang):
    return {name: shown_name(name, "valve", lang, d) for name, d in (getattr(hub, "zigbee_devices", None) or {}).items() if d["kind"] == "valve"}


def valve_entities_wait(hub, room_id):
    """Whether it is too early to say that a room has no valves left: its Zigbee valves are not known (yet).

    Not asked yet: only a room that had a battery entity and no valve control can have had Zigbee valves alone. Asked before: a plan
    that came after the last answer waits for the next one."""
    supported = getattr(hub, "zigbee_supported", None)
    if supported is None:
        head = f"{hub.prefix}_e32_room_{room_id}_valve_"
        return hub.has_record("sensor", head + "battery") and not hub.has_record("switch", head + "control")
    return supported and (hub.zigbee_read_at is None or hub.config_received is not None and hub.config_received > hub.zigbee_read_at)


# -- thermometers -----------------------------------------------------------------------------------------------------

def thermometers(hub):
    """{name: device} of the thermometers of the last answer, also when it is old; not one that leaves."""
    return {name: d for name, d in (getattr(hub, "zigbee_devices", None) or {}).items()
            if d["kind"] == "thermometer" and d["state"] != "leaving"}


def thermometer(hub, source_id):
    """The device of a source ``zigbee.<name>`` while the last answer counts, else None."""
    device = current(hub).get(source_id.removeprefix(PREFIX)) if is_source(source_id) else None
    return device if device is not None and device["kind"] == "thermometer" and device["state"] != "leaving" else None


def works(hub, source_id):
    """Whether this thermometer measures now; None while the Hub did not say anything about it."""
    device = thermometer(hub, source_id)
    if device is None:
        return None
    return device["state"] == "paired" and device["link"] is None and device["measured_c"] is not None


def device_identifier(prefix, name):
    return DOMAIN, f"{prefix}_e32_zigbee_{name}"


def temperature_entity(hass, hub, name):
    from homeassistant.helpers import entity_registry as er
    return er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{hub.prefix}_e32_zigbee_{name}_temperature")


def source_name(hass, entry, hub, source_id, lang="en"):
    """The name of a Zigbee thermometer for a screen or a sentence: its device in Home Assistant, else the Hub's own word."""
    name = source_id.removeprefix(PREFIX)
    prefix, entry_id = getattr(hub, "prefix", None), getattr(entry, "entry_id", None)
    device = (dr.async_get(hass).async_get_device_by_identifier(device_identifier(prefix, name), entry_id)
              if hass is not None and prefix and entry_id else None)
    return (device and (device.name_by_user or device.name)) or shown_name(name, "thermometer", lang, thermometers(hub).get(name))


def thermometer_list(hass, entry, hub, plan=None, lang="en"):
    """[{"id": "zigbee.<name>", "name", "entity_id"?}] of the thermometers the Hub has, and of those a room of the plan still names."""
    names = list(thermometers(hub))
    for room in (plan or {}).get("rooms") or []:
        for source in room.get("sources") or []:
            if type(source) is dict and is_source(source.get("id")) and source["id"].removeprefix(PREFIX) not in names:
                names.append(source["id"].removeprefix(PREFIX))
    found = []
    for name in names:
        entity = temperature_entity(hass, hub, name)
        found.append({"id": PREFIX + name, "name": source_name(hass, entry, hub, PREFIX + name, lang),
                      **({"entity_id": entity} if entity else {})})
    return found


def panel_devices(hass, entry, hub, rooms, lang="en"):
    """The screen Zigbee of the panel: {"state", "devices": [...]}, or None on a Hub without Zigbee. ``rooms``: {id: name}."""
    if getattr(hub, "zigbee_supported", None) is not True:
        return None
    shown, unit = [], hass.config.units.temperature_unit
    for name, device in hub.zigbee_devices.items():
        thermometer_ = device["kind"] == "thermometer"
        shown.append({"name": name, "kind": device["kind"], "tested": device["tested"], "room": rooms.get(device["room"]),
                      "shown": source_name(hass, entry, hub, PREFIX + name, lang) if thermometer_ else shown_name(name, "valve", lang, device),
                      "type": " ".join(filter(None, (device["maker"], device["model"]))) or None,
                      "problem": "leaving" if device["state"] == "leaving" else "unknown" if device["state"] == "unknown" else problem(device),
                      "battery": device["battery"], "heard_s": age(hub, device),
                      "measured": None if device["measured_c"] is None else round(TemperatureConverter.convert(device["measured_c"], "°C", unit), 1),
                      "unit": unit})
    return {"state": hub.zigbee_block["state"], "reason": hub.zigbee_block["reason"], "devices": shown,
            **({"meanwhile": word} if (word := pairing_lost(hub)) else {})}


def age(hub, device):
    """Seconds since the Hub heard the device, in whole minutes once it is a minute (it changes no state more often than that)."""
    if device["heard_s"] is None or hub.zigbee_read_at is None:
        return None
    seconds = int(device["heard_s"] + max(0, hub.clock() - hub.zigbee_read_at))
    return seconds if seconds < 60 else seconds // 60 * 60


def sensor_item(hub, name, device):
    """A thermometer in the form of a Bluetooth sensor of the telemetry (heating_link.BleSensor)."""
    return {"id": PREFIX + name, "name": shown_name(name, "thermometer", _language(hub), device), "tech": "zigbee",
            "temperature": device["measured_c"], "battery": device["battery"], "age_s": age(hub, device), "problem": problem(device),
            "status": "waiting" if device["state"] == "unknown" else "silent" if problem(device) == "no_answer" else problem(device) or "fine",
            "last_heard": None if device["heard_s"] is None or hub.zigbee_read_at is None else hub.zigbee_read_at - device["heard_s"],
            "maker": device["maker"], "model": device["model"], "software": device["software"]}


def hass_language(hass):
    from .e32_valves import language
    return language(hass)


def _language(hub):
    return hass_language(getattr(getattr(hub, "plan", None), "hass", None))


def known_thermometers(hub):
    """{name: item} of every thermometer whose entities exist: those of the last answer, else the devices Home Assistant has of them."""
    found = {name: {"id": PREFIX + name, "name": shown or shown_name(name, "thermometer", _language(hub)), "tech": "zigbee"}
             for name, shown in hub.devices("zigbee").items() if is_name(name)}
    found.update({name: sensor_item(hub, name, device) for name, device in thermometers(hub).items()})
    return found


def wanted_sensors(hub):
    from .heating_link import entity_was_there
    for name, item in known_thermometers(hub).items():
        for metric in (*METRICS, "last_heard", "status"):
            if item.get(metric) is not None or entity_was_there(hub, f"e32_zigbee_{name}_{metric}"):
                yield ("zigbee", name, metric), lambda name=name, item=item, metric=metric: _sensor(hub, name, item, metric)


def _sensor(hub, name, item, metric):
    from .zigbee_sensor import KINDS, ZigbeeSensor
    return KINDS.get(metric, ZigbeeSensor)(hub, name, item, metric)


def shape(hub):
    """What wanted_sensors decides on (heating_link.hub_shape)."""
    return (getattr(hub, "zigbee_supported", None),
            tuple((name, d["measured_c"] is not None, d["battery"] is not None, d["heard_s"] is not None) for name, d in thermometers(hub).items()))


@callback
def forget_gone(hass, entry, hub, missing):
    """After an answer: the device of a thermometer the Hub no longer has goes, with its entities (its name may be given again later).

    Only on an answer of a Hub whose list can be read, and only when a second one, GONE_SECONDS later or more, says the same.
    ``missing``: {name: when it was first missed}, kept by the caller."""
    if hub.zigbee_supported is not True or hub.zigbee_block["state"] not in ("on", "off"):
        return
    now, listed = hub.clock(), thermometers(hub)
    gone = [name for name in hub.devices("zigbee") if is_name(name) and name not in listed]
    for name in [name for name in missing if name not in gone]:
        del missing[name]
    registry = dr.async_get(hass)
    for name in gone:
        if now - missing.setdefault(name, now) < GONE_SECONDS:
            continue
        del missing[name]
        device = registry.async_get_device_by_identifier(device_identifier(hub.prefix, name), entry.entry_id)
        if device is not None:
            _LOGGER.info("%s is no longer paired with the Hub; its device in Home Assistant is removed", device.name)
            registry.async_remove_device(device.id)
