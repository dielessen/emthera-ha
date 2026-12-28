"""Radiator valves (TRVs) per E32 room: through Zigbee2MQTT by the E32, others by Home Assistant (E32 beta.24).

The E32 owns the valve record (``GET/POST /config/heating/trv``, ``src/control/TrvConfig.h``):
per room the Zigbee2MQTT friendly names and models of its valves, and whether the
E32 drives them ("valve control", off until switched on). The E32 itself talks to
Zigbee2MQTT on the same broker; Home Assistant only shows and configures:

- per room with valves, on the room's device: "Valve position" (the mean opening
  of the valves that report one, each valve in the attributes), "Valve battery"
  (the lowest, diagnostic), "Valve problem" (a low battery or a valve that stopped
  reporting, diagnostic) and the switch "Valve control" (configuration; its entity
  ID ends in ``_valve_control``);
- Repairs: a valve that stopped reporting, a BLU Gateway that does not answer and a
  valve the gateway does not know. A low battery is no Repairs item since 1.4.2
  (upcoming maintenance, not a fault): the Batteries list under Devices, the
  "Batteries low" entity and the room's battery message say it
  (device_battery.py); "Valve problem" keeps the firmware's 20 %;
- the valves of a room are chosen in the room's own form, section Radiator valves
  (Configure → Rooms → Edit or remove a room → Edit room, e32_room_flow.py): just
  their climate entities; valve_routes.py decides per valve whether the E32
  drives it over Zigbee2MQTT or Home Assistant does.

A valve Home Assistant controls (ZHA, Z-Wave, Shelly, a cloud integration) is model
``ha_climate`` with its climate entity id as name: the E32 only lists it, Home
Assistant drives it on the E32's rules and reports its health, battery and opening
in the same entities (ha_valves.py).

E32 1.1 (Shelly): a Shelly BLU TRV behind a BLU Gateway Gen3 that the E32 drives
itself over local HTTP is model ``shelly_blu_trv`` named ``g<n>:<id>`` (gateway
device n of the E32's Shelly record, component blutrv:<id>), with its role
(``radiator``, or ``loop`` for a floor loop valve on the manifold) and, for a
radiator, ``keep_open`` (kept open as the water's path). A room takes up to 8
valves, more than 4 only through the gateway; 24 in all. Its room document adds
``role`` and ``link`` (the route's problem: the gateway does not answer, the
valve is silent, missing or not paired); the signal strength stays on the E32's
own page. Repairs: the gateway does not answer, a valve the gateway does not know.

Everything comes from ``fw/state/trv/<room>`` (HeatingHub.valves): without valves
there is no entity and no issue, and an entity of a room whose valves were removed
is removed again.
"""
from __future__ import annotations

import logging
import re
import time

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EVENT_STATE_CHANGED, PERCENTAGE, EntityCategory
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er, issue_registry as ir

from . import zigbee_devices as zigbee
from .const import DOMAIN
from .failure_log import coded_error
from .heating_link import ROOM_ID, RoomEntity, add_options, heating_hub, label, track_entities

_LOGGER = logging.getLogger(__name__)

KEY = "e32_valves"
# Our model ids (TrvConfig.h trvModels); what each can do is the E32's to know.
ZIGBEE_MODELS = ("bosch_bth_ra", "sonoff_trvzb", "sonoff_trv_zbt", "tuya_tv02", "generic")
HA_MODEL = "ha_climate"  # a climate entity Home Assistant drives (ha_valves.py)
GATEWAY_MODEL = "shelly_blu_trv"  # E32 1.1: a Shelly BLU TRV through the BLU Gateway Gen3 (TrvConfig.h)
MODELS = (*ZIGBEE_MODELS, HA_MODEL, GATEWAY_MODEL)
# Models without a position readback (TrvConfig.h positionKey nullptr): the E32 drives the valve by temperature (it
# sends the target), the valve opens and closes, and it reports no opening (Sonoff confirmed it for the TRV Gen2 /
# TRV-ZBT).
NO_POSITION_MODELS = ("sonoff_trvzb", "sonoff_trv_zbt", "tuya_tv02", "generic")
CLIMATE_ID = re.compile(r"climate\.[a-z0-9_]+")
# "g<gateway device number 1-99>:<blutrv component id 200-299>" (TrvConfig.h parseGatewayValveName).
GATEWAY_NAME = re.compile(r"g([1-9][0-9]?):(2[0-9]{2})")
# 1.4.13: a Shelly BLU TRV paired straight with the Hub is named "b1" to "b8" (the same model; the name picks the way).
DIRECT_NAME = re.compile(r"b[1-8]")
MAX_LABEL = 32  # bytes: the name the owner gave a directly paired valve (``label`` in its line of the record)
ROLES = ("radiator", "loop")
MAX_VALVES_PER_ROOM = 8  # E32 1.1; more than MAX_CLASSIC_VALVES_PER_ROOM only through the BLU Gateway
MAX_CLASSIC_VALVES_PER_ROOM = 4
MAX_VALVES = 24
MAX_VALVES_WITHOUT_GATEWAY = 16  # an E32 without the BLU Gateway (before 1.1, or esp32dev)
MAX_NAME = 64
# 1.4.4 (FW-TRV-STATE, issue #15): "message_too_large", a valve whose Zigbee2MQTT state the E32 could not read (too
# large to scan), with its size in ``bytes``; it clears itself after the next readable state.
HEALTH = ("ok", "low_battery", "offline", "unknown", "message_too_large")
TOO_LARGE = "message_too_large"
# A BLU Gateway valve's route problem in its room document (TrvControl.h "link").
# 1.4.13 (directly paired valves): radio (the way to the valve is down, as "gateway": since 1.4.14 Bluetooth of the Hub itself,
# for a Zigbee valve the radio chip or Zigbee), own_network (1.4.14: the Hub broadcasts its own Wi-Fi network, at most 15 minutes),
# update (the valve lacks the data of software 1.5.0 and was let go), not_paired, pairing_lost, budget (the day's
# connections are used up: information only, no problem) and no_answer. 1.4.14: stays_off, a Zigbee valve that answers and stays off.
DIRECT_LINKS = ("radio", "own_network", "update", "not_paired", "pairing_lost", "budget", "no_answer", "stays_off", "listening_off")
LINKS = ("gateway", "silent", "missing", "unpaired", "unknown", *DIRECT_LINKS)
NOTE_LINKS = ("budget", "own_network")  # a link that is a note, not a problem
ENTITY_KEYS = ("valve_position", "valve_battery", "valve_problem", "valve_control")
# A room with one temperature source is no Repairs item (1.4): the room form's help text says what it means.
ISSUES = ("valve_offline", "valve_gateway_silent", "valve_not_found")
# A switched control shows its new state until the E32's telemetry agrees (at most this long).
PENDING_SECONDS = 30


def guess_model(text):
    """Our model id from a Zigbee2MQTT device's manufacturer/model text, or None (the installer chooses).

    By the model number only: a Bosch room thermostat (BTH-RM) is no BTH-RA valve.
    """
    text = text.lower()
    if "bth-ra" in text:
        return "bosch_bth_ra"
    if "trv-zbt" in text:  # Sonoff TRV Gen2, before the TRVZB match
        return "sonoff_trv_zbt"
    if "trvzb" in text:
        return "sonoff_trvzb"
    return "tuya_tv02" if "tv02" in text else None


def valid_name(name):
    """A Zigbee2MQTT friendly name the E32 takes (TrvConfig::validName)."""
    return (type(name) is str and 0 < len(name) <= MAX_NAME and name == name.strip() and not name.startswith("/")
            and not name.endswith("/") and "//" not in name and name != "bridge" and not name.startswith("bridge/")
            and all(0x20 <= ord(c) <= 0x7E and c not in '#+"\\' for c in name))


def valid_entity(name):
    """A climate entity id the E32 takes as an ha_climate valve (TrvConfig::validClimate)."""
    return type(name) is str and len(name) <= MAX_NAME and CLIMATE_ID.fullmatch(name) is not None


def valid_gateway_name(name):
    """A BLU Gateway valve's name the E32 takes ("g1:200")."""
    return type(name) is str and GATEWAY_NAME.fullmatch(name) is not None


def is_direct(name):
    """A valve paired straight with the Hub ("b1" to "b8"), 1.4.13."""
    return type(name) is str and DIRECT_NAME.fullmatch(name) is not None


def valid_label(label):
    """The owner's name of a directly paired valve: at most 32 bytes, no control character, quote or backslash."""
    if type(label) is not str or not label.strip() or len(label.encode("utf-8")) > MAX_LABEL:
        return False
    return all(ord(c) >= 0x20 and ord(c) != 0x7F and c not in '"\\' for c in label)


def valid_valve(name, model):
    if model == HA_MODEL:
        return valid_entity(name)
    return valid_gateway_name(name) or is_direct(name) if model == GATEWAY_MODEL else valid_name(name)


def valve_record(valve):
    """One valve as the E32 stores it: name and model, and for a BLU Gateway valve its role and keep_open."""
    record = {"name": valve["name"], "model": valve["model"]}
    if valve["model"] == GATEWAY_MODEL:
        if valve.get("role") == "loop":
            record["role"] = "loop"
        if valve.get("keep_open") is True:
            record["keep_open"] = True
        if is_direct(valve["name"]) and valid_label(valve.get("label")):
            record["label"] = valve["label"]  # the Hub keeps the owner's name in the line; a write must not wipe it
    return record


def _valid_record(valve):
    if type(valve) is not dict or valve.get("model") not in MODELS or not valid_valve(valve.get("name"), valve.get("model")):
        return False
    role, keep, label = valve.get("role"), valve.get("keep_open"), valve.get("label")
    if valve["model"] != GATEWAY_MODEL:
        return role is None and keep is None and label is None
    if label is not None and not (is_direct(valve["name"]) and valid_label(label)):
        return False
    if is_direct(valve["name"]) and (role == "loop" or keep is True):
        return False  # 1.4.13: a directly paired valve is a radiator valve only (direct_valve_no_loop, keep_open_via_gateway)
    return role in (None, *ROLES) and keep in (None, True, False) and not (keep is True and role == "loop")


def decode_config(value):
    """The stored record of a GET/POST answer ({"schema","base_topic","rooms"}), or None."""
    if type(value) is not dict or value.get("schema") != 1 or type(value.get("base_topic")) is not str:
        return None
    rooms = value.get("rooms")
    if type(rooms) is not list or len(rooms) > 8:
        return None
    result = []
    for room in rooms:
        valves = room.get("valves") if type(room) is dict else None
        if (type(room) is not dict or type(room.get("room")) is not str or type(room.get("control")) is not bool
                or type(valves) is not list or len(valves) > MAX_VALVES_PER_ROOM
                or not all(_valid_record(v) for v in valves)
                or sum(v["model"] != GATEWAY_MODEL for v in valves) > MAX_CLASSIC_VALVES_PER_ROOM):
            return None
        result.append({"room": room["room"], "control": room["control"], "valves": [valve_record(v) for v in valves]})
    return {"schema": 1, "base_topic": value["base_topic"], "rooms": result}


def with_room(config, room_id, control=None, valves=None):
    """The record with one room changed: its control and/or its valves (an empty list removes the room)."""
    rooms = [dict(r) for r in config["rooms"]]
    room = next((r for r in rooms if r["room"] == room_id), None)
    if room is None:
        room = {"room": room_id, "control": False, "valves": []}
        rooms.append(room)
    if valves is not None:
        room["valves"] = [valve_record(v) for v in valves]
    if control is not None:
        room["control"] = control
    if not room["valves"]:
        rooms.remove(room)  # the E32 keeps no control without a valve
    return {"schema": 1, "base_topic": config["base_topic"], "rooms": rooms}


def valve_error(err):
    """A clear Home Assistant error for a refused or failed write."""
    from .controller_link import ControllerLoginRejected, HeatingPlanRejected
    if isinstance(err, ControllerLoginRejected):
        return HomeAssistantError(translation_domain=DOMAIN, translation_key="room_plan_password")
    if str(err) == "controller_no_free_session":
        return HomeAssistantError(translation_domain=DOMAIN, translation_key="e32_no_free_session")
    if isinstance(err, HeatingPlanRejected):
        if err.error == "save_unconfirmed":
            return HomeAssistantError(translation_domain=DOMAIN, translation_key="valves_unconfirmed")
        return coded_error(ServiceValidationError, "valves_rejected", err.error)
    from .room_plan import link_error
    return link_error(str(err)) or coded_error(HomeAssistantError, "valves_unreachable", str(err))


class ValveLink:
    """Reads and writes the E32's valve record over the stored controller connection.

    The record is read right before every change, so another writer (the E32
    page) is never overwritten with an old copy.
    """

    def __init__(self, hass, hub, plan):
        self.hass, self.hub, self.plan = hass, hub, plan
        self.config = None

    async def async_read(self):
        from .controller_link import ControllerLinkError
        try:
            value = decode_config(await self.plan.async_call(lambda client: client.async_valves()))
        except ControllerLinkError as err:
            raise valve_error(err) from None
        if value is None:
            raise unreadable()
        self.config = value
        remember_labels(self.hub, value)
        return value

    async def async_change(self, room_id, control=None, valves=None):
        """POST the record with one room changed; the E32 answers with what it stored.

        The read, the change and the POST share one lock hold and one sign-in, so
        two switches changed at once each build on the other's stored record. A
        change waits for a free E32 web session (RoomPlanLink.async_call).
        """
        from .controller_link import ControllerLinkError

        async def change(client):
            current = decode_config(await client.async_valves())
            if current is None:
                raise unreadable()
            self.config = current
            return decode_config(await client.async_valves(with_room(current, room_id, control, valves)))
        try:
            answer = await self.plan.async_call(change, write=True)
        except ControllerLinkError as err:
            raise valve_error(err) from None
        if answer is None:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="valves_unconfirmed")
        self.config = answer
        remember_labels(self.hub, answer)
        return answer


    async def async_read_with_gateway(self):
        """(the record, the BLU Gateway valves the E32 lists, or None) on one sign-in, for the room form.

        The valves come from ``GET /status/shelly`` (E32 1.1): firmware without Shelly gives None.
        """
        from .controller_link import ControllerLinkError

        async def read(client):
            value = decode_config(await client.async_valves())
            if value is None:
                return None, None, None, []  # no valve record: no gateway valves either
            try:
                status = await client.async_shelly_status()
            except ControllerLinkError:
                status = None  # firmware without Shelly, or its status not readable now: no gateway valves
            direct = []
            if callable(getattr(client, "async_radio_devices", None)):
                try:  # 1.4.13: the valves paired straight with the Hub, offered like the gateway's (same sign-in)
                    direct = direct_valves(await client.async_radio_devices())
                except ControllerLinkError:
                    pass  # a Hub without the route, or a radio chip that cannot be asked now: none offered
            record = None
            if status is not None and callable(getattr(client, "async_shelly", None)):
                try:  # F-2a (S2): the Shelly record the room screens judge a manifold by, read in this same sign-in
                    record = await client.async_shelly()
                except ControllerLinkError:
                    pass  # a failed read: the screen is what it was without it (the last record read stays)
            return value, status, record, direct
        try:
            value, status, record, direct = await self.plan.async_call(read)
        except ControllerLinkError as err:
            raise valve_error(err) from None
        if value is None:
            raise unreadable()
        self.config = value
        remember_labels(self.hub, value)
        from .e32_devices import remember_names
        remember_names(self.hub, status)
        if type(record) is dict:
            from .floor_circuits import remember_record
            remember_record(self.hub, record)
        found = gateway_valves(status, language(self.hass)) if status is not None else None
        if direct:  # 1.4.13: a Hub without a gateway still lists its directly paired valves (more than 4 per room)
            found = [*(found or []), *[v for v in direct if not any(g["name"] == v["name"] for g in found or [])]]
        return value, found


def gateway_valves(status, lang="en"):
    """[{"name": "g1:200", "label", "gateway", "health", "battery"?}] of the BLU Gateways in /status/shelly.

    Only the valves the E32's Shelly record lists for each gateway (its own page adds them). The label and the gateway are
    the one name the E32 says to show (``display``, SH-NAME-1; its English standard text translated by its parts); the
    owner's own name without a ``display`` (firmware before it).
    """
    from .e32_devices import standard_name
    found = []
    devices = status.get("devices") if type(status) is dict else None
    for device in devices if type(devices) is list else []:
        if type(device) is not dict or device.get("kind") != "gateway" or type(device.get("valves")) is not list:
            continue
        own_gateway = type(device.get("label")) is str and device["label"].strip() != ""
        gateway = standard_name(device.get("display"), own_gateway, lang) if type(device.get("display")) is str and device["display"] else (
            device["label"] if own_gateway else None)
        for valve in device["valves"]:
            name = valve.get("trv") if type(valve) is dict else None
            if not valid_gateway_name(name) or any(v["name"] == name for v in found):
                continue
            own = type(valve.get("name")) is str and valve["name"].strip() != ""
            label = standard_name(valve.get("display"), own, lang) if type(valve.get("display")) is str and valve["display"] else (
                valve["name"] if own else None)
            item = {"name": name, "label": label, "gateway": gateway, "health": valve.get("health")}
            if type(valve.get("battery")) in (int, float):
                item["battery"] = valve["battery"]
            found.append(item)
    return found


def remember_labels(hub, config):
    """1.4.13: keep the owner's name of each directly paired valve (``label`` in its line of the valve record) on the hub,
    as {"b1": "Bathroom"}: the Hub puts no names on MQTT, so the room card, the batteries list and Repairs read them from
    here (e32_devices.valve_labels). Listeners run only when something changed."""
    found = {v["name"]: v["label"] for room in (config or {}).get("rooms") or [] for v in room.get("valves") or []
             if type(v) is dict and is_direct(v.get("name")) and type(v.get("label")) is str and v["label"]}
    if found != (getattr(hub, "direct_labels", None) or {}):
        hub.direct_labels = found
        hub.notify()


def direct_valves(answer):
    """[{"name": "b1", "label": None, "gateway": None, "health"?, "battery"?}] of the Shelly BLU TRVs paired straight with the
    Hub in ``GET /radio/devices`` (state ``paired``): shaped like gateway_valves, so the room form offers both alike. The
    owner's name is the ``label`` in the valve record; a valve in no room has none yet."""
    devices = answer.get("devices") if type(answer) is dict else None
    found = []
    for device in devices if type(devices) is list else []:
        if type(device) is not dict or device.get("tech", "bluetooth") != "bluetooth":
            continue  # 1.4.14: a Zigbee valve has its room on the Hub, not in the valve record (zigbee_devices.py)
        name = device.get("name")
        if (not is_direct(name) or device.get("state") != "paired" or device.get("row") not in (None, GATEWAY_MODEL)
                or any(v["name"] == name for v in found)):
            continue
        item = {"name": name, "label": None, "gateway": None, "health": device.get("health")}
        if type(device.get("battery")) in (int, float):
            item["battery"] = device["battery"]
        found.append(item)
    return found


def unreadable():
    from .room_plan import link_error
    return link_error("controller_response_invalid")


def valve_link(hass, entry):
    """The entry's one link; None without a stored controller connection."""
    state = hass.data[DOMAIN][entry.entry_id]
    link = state.get(KEY)
    if link is None:
        hub = heating_hub(hass, entry)
        if hub.plan is None:
            return None
        link = state[KEY] = ValveLink(hass, hub, hub.plan)
    return link


def room_valves(hub, room_id):
    """A room's ``fw/state/trv/<room>`` with Home Assistant's view of its ha_climate valves, or None."""
    room = hub.valves.get(room_id)
    driver = getattr(hub, "ha_valves", None)
    return driver.overlay(room) if room is not None and driver is not None else room


def positions(room):
    return [v["position_pct"] for v in room.get("valves", []) if type(v.get("position_pct")) in (int, float)]


def batteries(room):
    return [v["battery_pct"] for v in room.get("valves", []) if type(v.get("battery_pct")) in (int, float)]


def problems(room):
    """[(valve name, "low_battery" | "offline" | "message_too_large")] of a room's valves. 1.4.4: a valve whose state the
    E32 cannot read (message_too_large) is a problem too (its battery and setting are unknown); no Repairs item (only
    "offline" raises one, sync_issues)."""
    return [(v["name"], v.get("health")) for v in room.get("valves", [])
            if v.get("health") in ("low_battery", "offline", TOO_LARGE)]


def link_problems(room):
    """[(valve name, link)] of a room's BLU Gateway valves whose route has a problem (LINKS); a note (budget) is none."""
    return [(v["name"], v["link"]) for v in room.get("valves", []) if v.get("link") in LINKS and v["link"] not in NOTE_LINKS]


def link_notes(room):
    """[(valve name, link)] of a room's valves with a link that is only information (NOTE_LINKS)."""
    return [(v["name"], v["link"]) for v in room.get("valves", []) if v.get("link") in NOTE_LINKS]


def only_direct(room):
    """True when a room has valves and every one is paired straight with the Hub (over Bluetooth or Zigbee): none of them
    reports an opening."""
    valves = (room or {}).get("valves") or []
    return bool(valves) and all(type(v) is dict and (is_direct(v.get("name")) or zigbee.is_valve(v)) for v in valves)


# A BLU Gateway valve in a sentence: the E32 knows it as g<n>:<id> (the room's own name says where it is).
GATEWAY_VALVE_TEXT = {"en": "valve {id} on BLU Gateway {n}", "nl": "kraan {id} aan BLU Gateway {n}"}
# A valve paired straight with the Hub ("b3"), without a name of the owner: the word the Hub's own pages use.
DIRECT_VALVE_TEXT = {"en": "radiator valve {n}", "nl": "radiatorkraan {n}"}
# The route's problem in plain words (the Valve problem attributes).
LINK_TEXT = {
    "en": {"gateway": "the BLU Gateway does not answer", "silent": "the valve has not reported to the gateway",
           "missing": "the gateway does not know this valve", "unpaired": "the valve is not paired with the gateway",
           "unknown": "the gateway is not among the Hub's Shelly devices",
           **{"radio": "Bluetooth of the Hub is not working now, so this valve gets no new temperature. If it stays like this, "
                       "restart the Hub.",
              "own_network": "The Hub is broadcasting its own Wi-Fi network. This valve gets temperatures again once the Hub is on your network.",
              "update": "This valve has software that is too old, so it is no longer paired with the Hub. Update the valve with "
                        "the Shelly app, then pair it again on the Hub.",
              "not_paired": "This valve is no longer paired with the Hub. Pair it again on the Hub.",
              "pairing_lost": "This valve is no longer paired with the Hub. Pair it again on the Hub.",
              "budget": "The Hub does not adjust this valve any more today, to save the battery. "
                        "The valve keeps its last temperature. You do not need to do anything.",
              "no_answer": "The Hub sent this valve a command twice in a row and got no answer. Check the battery of the valve. If that does not help, the valve may be too far from the Hub.",
              "stays_off": "This valve is off and does not take what the Hub sets. Switch it on again at the valve itself.",
              "listening_off": "The Hub is not listening to Bluetooth now. Under Settings → System → Network → Advanced on the Hub, set the Bluetooth scan time to 30 seconds."}},
    "nl": {"gateway": "de BLU Gateway antwoordt niet", "silent": "de kraan heeft zich niet bij de gateway gemeld",
           "missing": "de gateway kent deze kraan niet", "unpaired": "de kraan is niet gekoppeld aan de gateway",
           "unknown": "de gateway staat niet bij de Shelly-apparaten van de Hub",
           **{"radio": "Bluetooth van de Hub werkt nu niet, dus deze kraan krijgt geen nieuwe temperatuur. Blijft dat zo, start de "
                       "Hub dan opnieuw.",
              "own_network": "De Hub zendt nu zijn eigen wifi-netwerk uit. Deze kraan krijgt weer temperaturen zodra de Hub op je eigen netwerk zit.",
              "update": "Deze kraan heeft te oude software en is daarom niet meer aan de Hub gekoppeld. Werk de kraan bij met de "
                        "app van Shelly en koppel hem daarna opnieuw op de Hub.",
              "not_paired": "Deze kraan is niet meer aan de Hub gekoppeld. Koppel hem opnieuw op de Hub.",
              "pairing_lost": "Deze kraan is niet meer aan de Hub gekoppeld. Koppel hem opnieuw op de Hub.",
              "budget": "De Hub stuurt deze kraan vandaag niet meer bij, om de batterij te sparen. "
                        "De kraan houdt zijn laatste temperatuur. Je hoeft niets te doen.",
              "no_answer": "De Hub stuurde deze kraan twee keer achter elkaar een opdracht en kreeg geen antwoord. Controleer de batterij van de kraan. Helpt dat niet, dan staat de kraan misschien te ver van de Hub.",
              "stays_off": "Deze kraan staat op uit en neemt de stand van de Hub niet over. Zet hem op de kraan zelf weer aan.",
              "listening_off": "De Hub luistert nu niet naar Bluetooth. Zet bij Instellingen → Systeem → Netwerk → Geavanceerd op de Hub de Bluetooth-scantijd op 30 seconden."}},
}


# ``silent`` of a valve paired straight with the Hub (b1 to b8): the Hub's own sentence, not the gateway's.
DIRECT_SILENT_TEXT = {"en": "The Hub has not heard this valve for a while. Check its battery. If that does not help, the valve may be too far from the Hub.",
                      "nl": "De Hub heeft deze kraan al een tijd niet gehoord. Controleer de batterij. Helpt dat niet, dan staat de kraan misschien te ver van de Hub."}


# After a restart of the radio chip a sleeping Zigbee valve joins again only after about an hour (measured 1.4.14).
AFTER_RESTART = {"en": "After a restart of the radio chip a valve can stay away for over an hour.",
                 "nl": "Na een herstart van de radiochip kan een kraan ruim een uur wegblijven."}


def link_sentence(texts, name, link):
    """The plain words of a valve's route problem; a valve paired straight with the Hub never speaks of a gateway, and a Zigbee
    valve never of Bluetooth."""
    if link == "radio" and zigbee.is_name(name):
        return zigbee.PROBLEMS["nl" if texts is LINK_TEXT["nl"] else "en"]["radio"]
    if link == "silent" and (is_direct(name) or zigbee.is_name(name)):
        return DIRECT_SILENT_TEXT["nl" if texts is LINK_TEXT["nl"] else "en"]
    if link == "no_answer" and zigbee.is_name(name):
        return texts[link] + " " + AFTER_RESTART["nl" if texts is LINK_TEXT["nl"] else "en"]
    return texts[link]


# 1.4.14 (HA2): the same problems in a few words, for the valve's own line in a room and on Diagnostics: what it is and what you do.
LINK_SHORT = {
    "en": {"gateway": "the BLU Gateway does not answer, check its power", "silent": "not heard, check its battery",
           "missing": "the gateway does not know it, pair it in the Shelly app", "unpaired": "not paired, pair it in the Shelly app",
           "unknown": "the gateway is not on the Hub, add it there", "radio": "Bluetooth does not work now, restart the Hub",
           "update": "its software is too old, update it in the Shelly app", "not_paired": zigbee.SHORT["en"]["pair_again"],
           "pairing_lost": zigbee.SHORT["en"]["pair_again"], "no_answer": "does not answer, check its battery",
           "stays_off": "off, switch it on again at the valve itself",
           "listening_off": "not heard, the Hub does not listen to Bluetooth"},
    "nl": {"gateway": "de BLU Gateway antwoordt niet, controleer zijn stroom", "silent": "niet gehoord, controleer de batterij",
           "missing": "de gateway kent hem niet, koppel hem in de Shelly-app", "unpaired": "niet gekoppeld, koppel hem in de Shelly-app",
           "unknown": "de gateway staat niet op de Hub, voeg hem daar toe", "radio": "Bluetooth werkt nu niet, start de Hub opnieuw",
           "update": "zijn software is te oud, werk hem bij in de Shelly-app", "not_paired": zigbee.SHORT["nl"]["pair_again"],
           "pairing_lost": zigbee.SHORT["nl"]["pair_again"], "no_answer": "antwoordt niet, controleer de batterij",
           "stays_off": "staat op uit, zet hem op de kraan zelf weer aan",
           "listening_off": "niet gehoord, de Hub luistert niet naar Bluetooth"}}


def link_short(lang, name, link):
    """The few words of a valve's problem, or None without one."""
    if link == "radio" and zigbee.is_name(name):
        return zigbee.SHORT[lang]["radio"]
    return LINK_SHORT[lang].get(link)


# The Valves open sensor's note for such a valve (1.3: the E32 decides, the valve opens and closes; never "regulates
# itself"). The same sentence as the E32's Rooms page.
POSITION_NOTE = {"en": "Driven by temperature; the position cannot be read",
                 "nl": "Gestuurd op temperatuur; de stand is niet uit te lezen"}
# 1.4.2 (plan 3.1, one role per valve): why the Valve control switch stays off (CONTRACT-1.4.2 device_two_roles, EN).
TWO_ROLES_TEXT = "You set the room with a device, or the Hub drives it as a valve. Choose one of the two."
# 1.4.2 (HC-11): a valve Home Assistant drives (ha_climate) that reports no opening, such as a Sonoff TRV in ZHA, gets
# the target and regulates on its own sensor: the same kind of note, in the panel and the Valves open attribute.
SELF_REGULATING_NOTE = {"en": "Regulates itself to the target; the position cannot be read",
                        "nl": "Regelt zichzelf naar de gewenste temperatuur. De stand is niet uit te lezen"}
# 1.4.14 (B13): a Zigbee valve gets the target and regulates on its own sensor. The same sentence as the Hub's Devices page.
OWN_SENSOR_NOTE = {"en": "This valve regulates with its own temperature sensor.",
                   "nl": "Deze kraan regelt met zijn eigen temperatuursensor."}
# 1.3 (NEXT-RELEASE 1f): the temperature the E32 gave such valves, and in a mixed room how many there are, as
# sentences the dashboard's valve tile shows (state_content).
SET_TO_TEXT = {"en": ("Set to {t} °C", "Set to {t} °C (lowest setting)"),
               "nl": ("Ingesteld op {t} °C", "Ingesteld op {t} °C (laagste stand)")}
DRIVEN_TEXT = {"en": ("{n} valve driven by temperature", "{n} valves driven by temperature"),
               "nl": ("{n} kraan op temperatuur gestuurd", "{n} kranen op temperatuur gestuurd")}


def language(hass):
    value = str(getattr(getattr(hass, "config", None), "language", "en") or "en")[:2]
    return value if value in LINK_TEXT else "en"


def shown_name(name, lang="en", labels=None):
    """A valve's name for a sentence: the one name the E32 shows for it (``labels``, e32_devices.valve_labels: the owner's
    name, else the E32's standard text), else a BLU Gateway valve as "valve 200 on BLU Gateway 1"."""
    if labels and labels.get(name):
        return labels[name]
    if is_direct(name):
        return DIRECT_VALVE_TEXT.get(lang, DIRECT_VALVE_TEXT["en"]).format(n=name[1:])
    if zigbee.is_name(name):
        return zigbee.shown_name(name, "valve", lang)
    match = GATEWAY_NAME.fullmatch(name) if type(name) is str else None
    if match is None:
        return name
    return GATEWAY_VALVE_TEXT.get(lang, GATEWAY_VALVE_TEXT["en"]).format(n=match.group(1), id=match.group(2))


def driven(room):
    """The valves of a room document that are driven by temperature and report no opening: the E32's own models without
    a position readback, and (1.4.2, HC-11) Home Assistant's valves that report none while they are there."""
    shortened = (room or {}).get("trimmed") is True  # 1.4.5: a shortened room may have lost a valve's model
    return [v for v in (room or {}).get("valves", []) if type(v.get("position_pct")) not in (int, float) and (
        v.get("model") in NO_POSITION_MODELS or v.get("model") == HA_MODEL and v.get("health") in ("ok", "low_battery")
        or zigbee.is_valve(v)
        or v.get("model") == GATEWAY_MODEL and is_direct(v.get("name"))  # 1.4.13: a directly paired valve sends no position
        or shortened and "model" not in v and type(v.get("setpoint_c")) in (int, float))]


def self_regulating(room):
    """The valves of driven() that Home Assistant drives (ha_climate): they regulate themselves to the target."""
    return [v for v in driven(room) if v.get("model") == HA_MODEL]


def position_note(room, lang="en"):
    """The note on the valves of a room document that report no opening, or None: the E32's ("Driven by temperature;
    …"), Home Assistant's ("Regulates itself to the target; …"), or both."""
    found = driven(room)
    notes = [text.get(lang, text["en"]) for text, there in (
        (POSITION_NOTE, any(v.get("model") != HA_MODEL and not zigbee.is_valve(v) for v in found)),
        (SELF_REGULATING_NOTE, bool(self_regulating(room))), (OWN_SENSOR_NOTE, any(map(zigbee.is_valve, found)))) if there]
    return " · ".join(notes) or None


def set_to(room, status_room):
    """(°C, frost protection) the E32 gave the valves driven by temperature, or None while unknown.

    The setpoint the valves report back (the most common one), else the room's target, or 8 °C frost protection
    while the room is off (ha_valves.room_target, TrvControl::step).
    """
    from .ha_valves import FROST_C, room_target
    reported = [v["setpoint_c"] for v in driven(room) if type(v.get("setpoint_c")) in (int, float)]
    if reported:
        value = max(reported, key=reported.count)
    elif type(status_room) is dict:
        value = room_target(status_room)
    else:
        return None
    off = type(status_room) is dict and (status_room.get("status") == "inactive" or status_room.get("state") == "inactive")
    return float(value), off and float(value) == FROST_C


def degrees(value, lang="en"):
    """20.5 → "20.5" (English) or "20,5"; a whole number without decimals."""
    text = f"{value:.0f}" if float(value).is_integer() else f"{value:.1f}"
    return text if lang == "en" else text.replace(".", ",")


def set_to_text(value, frost, lang="en"):
    return SET_TO_TEXT.get(lang, SET_TO_TEXT["en"])[1 if frost else 0].format(t=degrees(value, lang))


def driven_text(count, lang="en"):
    forms = DRIVEN_TEXT.get(lang, DRIVEN_TEXT["en"])
    return forms[0 if count == 1 else 1].format(n=count)


# E32 1.4.2 (B21, TrvControl.h): the watch's finding on a driven valve, ``held`` = [state, corrections since start, unix
# s | null], present only once there is one. ok: nothing wrong now; put_back: a turned setpoint was put back to the
# room's; own_schedule: it shows its own program (being set to manual); off_by_user: someone switched it off (left
# alone); gave_up: three tries did not hold. E32 1.4.6 (FW-TRV-READBACK, issue #19): own_sensor: the valve fell back to
# its own temperature sensor (a Sonoff TRV-ZBT after a restart) and the E32 is putting it back on the room's sensor.
HELD = ("ok", "put_back", "own_schedule", "own_sensor", "off_by_user", "gave_up")


def held(valve):
    """(state, count, ISO time | None) of a valve's ``held``, or (None, None, None) without a valid one (firmware
    before 1.4.2, or nothing found since the E32 started)."""
    value = (valve or {}).get("held")
    if (type(value) is not list or len(value) != 3 or value[0] not in HELD or type(value[1]) is not int
            or value[1] < 0 or not (value[2] is None or type(value[2]) is int)):
        return None, None, None
    from datetime import datetime, timezone
    at = datetime.fromtimestamp(value[2], timezone.utc).isoformat() if type(value[2]) is int and value[2] > 0 else None
    return value[0], value[1], at


def _number(value):
    return value if type(value) in (int, float) else None


@callback
def _is_climate_event(data):
    return str(data.get("entity_id", "")).startswith("climate.")


def own_program_names(hass, room):
    """The valves of a room document whose climate entity in Home Assistant reports its own program right now
    (HA-OWN-PROGRAM, 1.4.6: hvac_mode "auto" or a schedule preset, e32_setting_device.schedule_mode): the valve named
    by an entity id (Home Assistant's own valves), else the one climate entity whose friendly name is the valve's
    name (a Zigbee2MQTT valve), if exactly one has it. Empty without hass (or a test stand-in without states)."""
    if getattr(hass, "states", None) is None:
        return set()
    from .e32_setting_device import schedule_mode
    out, states = set(), None
    for v in (room or {}).get("valves", []):
        name = v.get("name")
        if type(name) is not str:
            continue
        state = hass.states.get(name) if name.startswith("climate.") else None
        if state is None and not name.startswith("climate."):
            if states is None:
                states = hass.states.async_all("climate")
            found = [s for s in states if str(s.attributes.get("friendly_name") or "").casefold() == name.casefold()]
            state = found[0] if len(found) == 1 else None
        if state is not None and schedule_mode(state) is not None:
            out.add(name)
    return out


def valve_attributes(room, status_room=None, hass=None, labels=None):
    """The Valve position sensor's attributes: per valve the E32's own keys (as reported) and, 1.4.3 (CONTRACT-1.4.3
    §2, the Rooms view's room card), ``position`` (0..100 or None), ``set_to_c`` (the temperature it was given, only
    for a valve driven by temperature), ``battery`` (% or None) and the watch's finding ``held``, ``held_count`` and
    ``held_at`` (None on firmware without it).

    1.4.4 (issue #16, plan 2.4): a valve driven by temperature that reports no setpoint of its own gets the room's
    (``set_to``: the most common one its room's valves report, else the room's target, 8 °C frost protection while
    the room is off) so its tile never stands empty; ``set_to_source`` says which: "valve" (its own report) or "room"
    (None for a valve that reports its opening). ``bytes``: the size of the state the E32 could not read, only with
    ``health`` "message_too_large" (FW-TRV-STATE, plan chapter 4).

    1.4.5 (FW-TRV-DOC-145): ``trimmed`` (True or False): the E32 shortened the room's valve document to fit its size
    limit (a moment, old readings, the model, a finding or readings left out, the valve heard least recently first);
    only the Diagnostics valve list says so. False on firmware without it.

    1.4.6 (HA-OWN-PROGRAM, issue #15): a valve whose climate entity reports its own program right now (own_program_names)
    is shown as ``held`` "own_schedule" at once, instead of "ok", "put_back" or "own_sensor" (the E32 says it only at its
    next write of the mode, up to an hour later); "off_by_user" and "gave_up" stay the E32's. It goes with the entity's
    report.

    1.4.6 (FW-TRV-READBACK, issue #19): ``held`` "own_sensor" is the E32's own finding that a valve fell back to its own
    temperature sensor (and is being put back on the room's): shown, not dropped. The order where two findings could
    show: gave_up and off_by_user (the E32's, as reported) first, then own_schedule (what the valve's climate entity
    reports now), then own_sensor, put_back, ok.

    SH-NAME-4: ``label`` is the one name the E32 shows for a BLU Gateway valve (its owner's name, else its standard text;
    ``labels`` from e32_devices.valve_labels), only for a valve whose name is known: the key ``name`` ("g1:200") stays.

    1.4.14 (HA2): ``problem``: what is wrong with the way to the valve and what you do, in a few words (LINK_SHORT); only with one."""
    found = {id(v) for v in driven(room)}
    own_program = own_program_names(hass, room)
    given = set_to(room, status_room) if found else None
    out = []
    for v in room.get("valves", []):
        state, count, at = held(v)
        if v.get("name") in own_program and state in (None, "ok", "put_back", "own_sensor"):
            state, count = "own_schedule", count if count is not None else 0
        own = _number(v.get("setpoint_c")) if id(v) in found else None
        source = "valve" if own is not None else "room" if id(v) in found and given is not None else None
        size = v.get("bytes") if v.get("health") == TOO_LARGE and type(v.get("bytes")) is int and v["bytes"] > 0 else None
        out.append({**{key: v.get(key) for key in ("name", "model", "role", "health", "link", "position_pct",
                                                   "battery_pct", "battery_low", "setpoint_c") if v.get(key) is not None},
                    "position": _number(v.get("position_pct")),
                    "set_to_c": own if own is not None else given[0] if source == "room" else None,
                    "set_to_source": source,
                    "battery": _number(v.get("battery_pct")),
                    "held": state, "held_count": count, "held_at": at,
                    **({"bytes": size} if size is not None else {}),
                    **({"problem": short} if (short := link_short(language(hass), v.get("name"), v.get("link"))) else {}),
                    **({"label": labels[v.get("name")]} if labels and labels.get(v.get("name")) else {})})
    return {"valves": out,
            "control": room.get("control"), "degraded": room.get("degraded"), "single_source": room.get("single_source"),
            "trimmed": room.get("trimmed") is True}


# -- entities -----------------------------------------------------------------------------


class ValveEntity(RoomEntity):
    """One room's radiator valves; available while the E32 reports them."""

    def __init__(self, hub, room, key):
        self._attach_room(hub, room, key)

    @property
    def valves(self):
        return room_valves(self.hub, self.room_id)

    @property
    def available(self):
        return self.hub.fresh and self.room is not None and self.valves is not None

    def valve_attributes_all(self):
        from .e32_devices import valve_labels
        lang = language(getattr(self, "hass", None))
        labels = valve_labels(self.hub, lang)
        attributes = valve_attributes(self.valves or {}, self.room, getattr(self, "hass", None), labels)
        from .e32_devices import device_labels
        gateways = device_labels(self.hub, lang)
        if gateways:  # the Hub's one name of the gateway a valve hangs on, once its status was read
            for valve in attributes["valves"]:
                match = GATEWAY_NAME.fullmatch(valve["name"]) if type(valve.get("name")) is str else None
                if match is not None and gateways.get(int(match.group(1))):
                    valve["gateway_label"] = gateways[int(match.group(1))]
        found = driven(self.valves)
        itself = [shown_name(v["name"], lang, labels) for v in found if v.get("model") == HA_MODEL or zigbee.is_valve(v)]
        own = [shown_name(v["name"], lang, labels) for v in found if v.get("model") != HA_MODEL and not zigbee.is_valve(v)]
        if found:  # these valves are not in the average: say why, and what they were given, in words
            if own:
                attributes["driven_by_temperature"] = own
            if itself:
                attributes["regulates_itself"] = itself
            attributes["position_note"] = position_note(self.valves, lang)
            attributes["driven_text"] = driven_text(len(found), lang)
            given = set_to(self.valves, self.room)
            if given is not None:
                attributes["set_to_c"] = given[0]
                attributes["set_to_text"] = set_to_text(*given, lang)
        return attributes


class ValvePositionSensor(ValveEntity, SensorEntity):
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:valve"

    def __init__(self, hub, room):
        super().__init__(hub, room, "valve_position")
        self._own_program = frozenset()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        # HA-OWN-PROGRAM (1.4.6): a valve's climate entity going to (or off) its own program shows at once, not with
        # the E32's next report. Only a change of the set of such valves writes (_hub_changed does the rest).
        self._own_program = frozenset(own_program_names(self.hass, self.valves))
        self.async_on_remove(self.hass.bus.async_listen(
            EVENT_STATE_CHANGED, self._climate_changed, event_filter=_is_climate_event))

    @callback
    def _climate_changed(self, _event):
        now = frozenset(own_program_names(self.hass, self.valves))
        if now != self._own_program:
            self._own_program = now
            self._hub_changed()

    @property
    def native_value(self):
        values = positions(self.valves or {})
        return round(sum(values) / len(values)) if values else None

    @property
    def extra_state_attributes(self):
        return self.valve_attributes_all()


class ValveBatterySensor(ValveEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hub, room):
        super().__init__(hub, room, "valve_battery")

    @property
    def native_value(self):
        values = batteries(self.valves or {})
        return min(values) if values else None

    @property
    def extra_state_attributes(self):
        # 1.4.13: a room with only directly paired valves has no "Valve position" (nothing to average): the valves'
        # attributes (the room card, Diagnostics, the batteries list) are read from here then, never from both.
        return self.valve_attributes_all() if only_direct(self.valves) else None


class ValveProblemBinarySensor(ValveEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hub, room):
        super().__init__(hub, room, "valve_problem")

    @property
    def is_on(self):
        return bool(problems(self.valves or {}) or link_problems(self.valves or {}))

    @property
    def extra_state_attributes(self):
        found = [{"name": name, "health": health} for name, health in problems(self.valves or {})]
        texts = LINK_TEXT[language(getattr(self, "hass", None))]
        found += [{"name": name, "link": link, "problem": link_sentence(texts, name, link)} for name, link in link_problems(self.valves or {})]
        notes = [{"name": name, "link": link, "note": link_sentence(texts, name, link)} for name, link in link_notes(self.valves or {})]
        return {"problems": found, **({"notes": notes} if notes else {})}


class ValveControlSwitch(ValveEntity, SwitchEntity):
    """The room's valve control: on, the E32 drives its valves (while its output is enabled)."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, room, link, clock=time.monotonic):
        super().__init__(hub, room, "valve_control")  # unique id <prefix>_e32_room_<id>_valve_control
        self.link, self._clock, self._pending = link, clock, None

    @property
    def is_on(self):
        reported = (self.valves or {}).get("control")
        if self._pending is not None:
            value, since = self._pending
            if reported is value or self._clock() - since > PENDING_SECONDS:
                self._pending = None
            else:
                return value
        return reported if type(reported) is bool else None

    @property
    def extra_state_attributes(self):
        trv = (self.hub.status or {}).get("trv")
        return {"output": trv.get("output") if type(trv) is dict else None}

    async def _set(self, value):
        await self.link.async_change(self.room_id, control=value)
        self._pending = (value, self._clock())
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs):
        # One role per valve (1.4.2, plan 3.1): never on while a valve of the room is its setting device too; the room
        # form and the settings panel refuse it the same way (valve_routes.two_roles).
        both = await self._two_roles()
        if both is not None:
            _LOGGER.warning("Valve control of room %s stays off: %s is the room's setting device and one of its "
                            "radiator valves", self.room_id, both)
            raise HomeAssistantError(TWO_ROLES_TEXT)
        await self._set(True)

    async def _two_roles(self):
        """The room's setting device when it is also one of the valves valve control would drive, else None."""
        from .e32_room_flow import valve_context
        from .room_plan import plan_room
        from .valve_routes import two_roles
        plan = getattr(getattr(self.hub, "plan", None), "plan", None)
        room = plan_room(plan, self.room_id) if type(plan) is dict else None
        setpoint = (room or {}).get("setpoint_entity")
        entry = getattr(getattr(self, "platform", None), "config_entry", None)
        if not (type(setpoint) is str and setpoint.startswith("climate.")) or entry is None or self.hass is None:
            return None
        config, gateway = await self.link.async_read_with_gateway()
        if config is None:
            return None
        ctx = valve_context(self.hass, entry, config, self.room_id, room, gateway)
        return two_roles(self.room_id, setpoint, [*ctx.stored, *ctx.gateway_stored], True, ctx, plan)

    async def async_turn_off(self, **kwargs):
        await self._set(False)


def _valve_rooms(hub):
    for room_id, valves in hub.valves.items():
        room = hub.rooms.get(room_id)
        if room is not None and valves.get("valves"):
            yield room_id, room
    if hub.status is None or hub.zigbee_supported is None:
        # 1.4.2 (HC-03): while the E32's status is not known (Home Assistant started while it is offline), a room's
        # valve entities that existed are made again (heating_link.entity_was_there), unavailable until it reports.
        from .heating_link import entity_was_there
        for room_id, room in hub.known_rooms.items():
            if hub.status is not None and (hub.valves.get(room_id) or not zigbee.valve_entities_wait(hub, room_id)):
                continue  # 1.4.14: the Hub is heard, but its Zigbee valves were not asked yet: only a room that may have them
            if entity_was_there(hub, f"e32_room_{room_id}_valve_position") or entity_was_there(
                    hub, f"e32_room_{room_id}_valve_battery"):
                yield room_id, room


def wanted_sensors(hub):
    for room_id, room in _valve_rooms(hub):
        doc = hub.valves.get(room_id)
        if not only_direct(doc) and not (doc is None and zigbee.valve_entities_wait(hub, room_id)):  # 1.4.13: directly paired valves send no position: nothing to show
            yield ("valve", room_id, "position"), lambda room=room: ValvePositionSensor(hub, room)
        yield ("valve", room_id, "battery"), lambda room=room: ValveBatterySensor(hub, room)


def wanted_binary_sensors(hub):
    for room_id, room in _valve_rooms(hub):
        yield ("valve", room_id, "problem"), lambda room=room: ValveProblemBinarySensor(hub, room)


def wanted_switches(link):
    def wanted(hub):
        for room_id, room in _valve_rooms(hub):
            doc = hub.valves.get(room_id)
            if zigbee.only_valves(doc) or doc is None and zigbee.valve_entities_wait(hub, room_id):
                continue  # 1.4.14: Zigbee valves alone: the Hub keeps no valve control for them
            yield ("valve", room_id, "control"), lambda room=room: ValveControlSwitch(hub, room, link)
    return wanted


# -- issues and removed valves --------------------------------------------------------------


def issue_id(kind, entry, room_id):
    return f"{kind}_{entry.entry_id}_{room_id}"


@callback
def sync_issues(hass, entry, hub, raised):
    """Raise and clear the valve issues of the current telemetry; raised: the ids this entry raised."""
    if not hub.fresh:
        return  # an offline E32 says nothing about its valves; "E32 offline" is its own problem
    wanted = {}
    from .insight import room_names  # the dashboard's names: a room renamed in Home Assistant keeps its name
    names = room_names(hub, hass, entry.entry_id) if hub.valves else {}
    lang = language(hass)
    from .e32_devices import valve_labels
    labels = valve_labels(hub, lang)  # the one name of a valve, once the E32's status was read (else the key in words)
    silent_gateway = []
    for room_id in hub.valves:
        valves = room_valves(hub, room_id)
        room = hub.rooms.get(room_id) or {"id": room_id}
        name = names.get(room_id) or label(room) or room_id
        # 1.4.2: a low battery is no Repairs item (the Batteries list and the battery message, device_battery.py).
        gone = [n for n, h in problems(valves) if h == "offline"]
        if gone:
            # HA12: that the room keeps heating is said only of a room that heats and has a reading now.
            heats = room.get("state") == "active" and room.get("status") in ("ok", "fallback")
            wanted[issue_id("valve_offline", entry, room_id)] = ("valve_offline" if heats else "valve_offline_room", ir.IssueSeverity.WARNING,
                                                                 {"room": name, "valves": ", ".join(
                                                                     shown_name(n, lang, labels) for n in gone)})
        # BLU Gateway valves: a gateway that does not answer (one issue for the house, below), a valve the
        # gateway does not know or that is not paired. A silent valve waits for "offline" (2 hours) above.
        links = link_problems(valves)
        silent_gateway += [f"{name}: {shown_name(n, lang, labels)}" for n, link in links if link in ("gateway",)]
        lost = [shown_name(n, lang, labels) for n, link in links if link in ("missing", "unpaired", "unknown")]
        if lost:
            wanted[issue_id("valve_not_found", entry, room_id)] = ("valve_not_found", ir.IssueSeverity.WARNING,
                                                                   {"room": name, "valves": ", ".join(lost)})
    if silent_gateway:
        wanted[f"valve_gateway_silent_{entry.entry_id}"] = ("valve_gateway_silent", ir.IssueSeverity.WARNING,
                                                            {"valves": ", ".join(silent_gateway)})
    lost = zigbee.pairing_lost(hub)  # HA1
    if lost is not None:
        wanted[f"{zigbee.GONE_ISSUE}_{entry.entry_id}"] = (zigbee.GONE_ISSUE, ir.IssueSeverity.WARNING,
                                                           {"meanwhile": zigbee.MEANWHILE[lang].get(lost, "")})
    for issue in [i for i in raised if i not in wanted]:
        ir.async_delete_issue(hass, DOMAIN, issue)
        raised.discard(issue)
    for issue, (key, severity, placeholders) in wanted.items():
        ir.async_create_issue(hass, DOMAIN, issue, is_fixable=False, is_persistent=False, severity=severity,
                              translation_key=key, translation_placeholders=placeholders)
        raised.add(issue)


TRV_ABSENT_CONFIRM_S = 600  # R-C-02: two plan messages without ``trv`` at least this far apart mean "no valves"


def _valves_gone(hub):
    """True once two plan messages at least TRV_ABSENT_CONFIRM_S apart had no ``trv`` (R-C-02).

    Firmware 1.1.0 leaves ``trv`` out of fw/config/plan once the last valve is removed (later firmware sends
    an empty list). It also leaves it out during start-up, so one such plan proves nothing; the firmware
    sends its plan on every change and at least once an hour. Counts only while the heating document has no
    valve block either; a plan that lists ``trv`` or a heating document with one starts again.
    """
    heating = hub.heating if type(hub.heating) is dict else {}
    if "trv" in hub.config or hub.config_received is None or type(heating.get("trv")) is dict:
        hub.trv_missing_since = None
        return False
    if hub.trv_missing_since is None:
        hub.trv_missing_since = hub.config_received
        return False
    return hub.config_received - hub.trv_missing_since >= TRV_ABSENT_CONFIRM_S


@callback
def remove_stale_entities(hass, entry, hub):
    """Remove the valve entities of rooms the E32 no longer lists with valves (fw/config/plan ``trv``).

    Only while the E32 is online and its plan known: an offline E32 never removes anything. One plan
    without a ``trv`` list says nothing about the valves (R4-04: the firmware leaves the key out while its
    status has no valve block, for example during start-up), so it keeps every valve entity; an explicit
    list removes the rooms it leaves out, an empty one all of them. Older firmware never sends an empty
    list: a ``trv`` missing from two plan messages at least 10 minutes apart counts as one (_valves_gone).
    """
    if not hub.fresh or hub.config is None:
        return
    listed = hub.config.get("trv")
    if type(listed) is list:
        hub.trv_missing_since = None
    elif _valves_gone(hub):
        listed = []
    else:
        return
    keep = set(listed)
    with_zigbee = set(zigbee.room_devices(hub)) if hub.zigbee_supported else set()
    head = f"{hub.prefix}_e32_room_"
    registry, waits = er.async_get(hass), {}
    records = [r for r in er.async_entries_for_config_entry(registry, entry.entry_id)
               if r.platform == DOMAIN and (r.unique_id or "").startswith(head)]
    for record in records:  # asked of every room before anything goes: the answer reads the very records that go below
        uid = record.unique_id
        if uid.endswith("_valve_battery") or uid.endswith("_valve_problem"):
            room_id = uid[len(head):-len("_valve_battery")]
            if room_id not in waits:
                waits[room_id] = room_id in with_zigbee or zigbee.valve_entities_wait(hub, room_id)
    for record in records:
        uid = record.unique_id
        rest = uid[len(head):]
        for key in ENTITY_KEYS:
            room_id = rest[:-len(key) - 1] if rest.endswith("_" + key) else None
            if room_id and ROOM_ID.fullmatch(room_id) and room_id not in keep:
                if key in ("valve_battery", "valve_problem") and waits[room_id]:
                    break  # 1.4.14: Zigbee valves are not in the plan's list; the answer that names them may still have to come
                registry.async_remove(record.entity_id)
                break


@callback
def remove_position_of_direct_rooms(hass, entry, hub):
    """1.4.13: a room whose valves are now all paired straight with the Hub (a valve moved from the gateway) has no
    "Valve position" any more: its registry entry goes, so nothing of ours stays Unavailable or Unknown. Only while the
    Hub reports the room's valves."""
    if not hub.fresh:
        return
    gone = {room_id for room_id, doc in hub.valves.items() if only_direct(doc)}
    if not gone:
        return
    head = f"{hub.prefix}_e32_room_"
    registry = er.async_get(hass)
    for record in er.async_entries_for_config_entry(registry, entry.entry_id):
        uid = record.unique_id or ""
        if record.platform == DOMAIN and uid.startswith(head) and uid.endswith("_valve_position") and uid[len(head):-len("_valve_position")] in gone:
            registry.async_remove(record.entity_id)


def watch(hass, entry):
    """Once per entry: keep the issues and the entities in step with the telemetry."""
    state = hass.data[DOMAIN][entry.entry_id]
    if state.get(KEY + "_watch"):
        return
    state[KEY + "_watch"] = True
    hub = heating_hub(hass, entry)
    raised = set()
    from .ha_valves import HaValveDriver
    driver = hub.ha_valves = HaValveDriver(hass, hub)
    stop_driver = driver.start()

    @callback
    def changed():
        sync_issues(hass, entry, hub, raised)
        remove_stale_entities(hass, entry, hub)
        remove_position_of_direct_rooms(hass, entry, hub)

    entry.async_on_unload(hub.add_listener(changed))

    @callback
    def unload():
        stop_driver()
        if hub.ha_valves is driver:
            hub.ha_valves = None
        for issue in list(raised):
            ir.async_delete_issue(hass, DOMAIN, issue)
        raised.clear()
        state.pop(KEY + "_watch", None)
    entry.async_on_unload(unload)
    changed()


def _product(entry):
    from .product import is_product
    return is_product(entry)


async def async_setup_sensors(hass, entry, async_add_entities):
    if not _product(entry):
        return
    hub = heating_hub(hass, entry)
    entry.async_on_unload(track_entities(hub, async_add_entities, add_options(hass, entry), wanted_sensors))
    watch(hass, entry)


async def async_setup_binary_sensors(hass, entry, async_add_entities):
    if not _product(entry):
        return
    hub = heating_hub(hass, entry)
    entry.async_on_unload(track_entities(hub, async_add_entities, add_options(hass, entry), wanted_binary_sensors))


async def async_setup_switches(hass, entry, async_add_entities):
    if not _product(entry):
        return
    link = valve_link(hass, entry)
    if link is None:
        return  # no stored controller connection: the control cannot be written
    hub = heating_hub(hass, entry)
    entry.async_on_unload(track_entities(hub, async_add_entities, add_options(hass, entry), wanted_switches(link)))
