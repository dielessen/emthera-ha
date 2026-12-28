"""The owner's own sensors for the supply and the return (1.4.14, EISEN-EIGEN-SENSOR-AANVOER-RETOUR-1414 stap 5, H1 to H4).

The Hub keeps the choice and decides (GET and POST /config/water, src/control/OwnWater.h and OwnWaterForm.h): per pipe the
boiler, a free probe of a Shelly Pill, or a temperature sensor of Home Assistant. What it says goes to ``fw/state/water``.
A chosen sensor only shows: nothing in the heating reads it. In Home Assistant that is:

- the choice, on the settings panel (Heating and boiler, item ``water``: ``read_form``, ``save_form``);
- the value of a chosen Home Assistant sensor, with the room sources (heating_link.publish). A sensor only the water uses
  counts as frozen after SILENT_S, not after the three hours of a room (``silence_limit``: one rule for the sending and
  for HeatingInputWatch._expected). When such a sensor falls away the Hub gets one empty message, so it does not count the
  old value for another 11 minutes (``send_empty``);
- the value that counts in the existing entities of the supply and the return, with where it comes from
  (``attributes``; v1_boiler_fields, sensor.HubMetric, heating.HeatingTracker, heating_advice.take_sample);
- one repair per pipe while its sensor has not counted for a long time (the Hub's ``notice``), in the words of the reason. The
  Hub only hears "no value"; that the unit is wrong or the value too high, Home Assistant sees itself (``sensor_reason``);
- a chosen sensor that is renamed in Home Assistant keeps its place (``async_rename``).

A Hub without it (1.4.13 and older) answers 404 and sends nothing: the row is not there, and a message it left on the broker
does not count. WORDS is the one place of the sentences, the same as on the Hub's own page (data/html/own-water.js): the panel's part and strings.json are held to it by
test_own_water.py.
"""
from __future__ import annotations

import json
import logging
import re

from homeassistant.core import CoreState, callback

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

TOPIC = "fw/state/water"
SIDES = ("supply", "return")
STATES = ("ok", "waiting", "returning", "no_value", "in_use", "gone", "list_full")
# A sensor that only the water uses and that reported nothing for this long froze (a room's source: SOURCE_SILENT_S, 3 h).
# Not shorter: a sensor that only reports changes is silent while the boiler burns steadily.
SILENT_S = 3600
# At most one empty message per sensor in this time, counted from when it was handed over. The pace of the values is
# heating_link.REFRESH_SECONDS (300 s); 5 s less, so a refresh a moment early does not wait for the one after it.
EMPTY_S = 295
HIGHEST_C = 85  # the Hub takes no higher value of Home Assistant (HeatingInput.h)
# The boiler field behind each pipe (its first member, boiler_fields; the EMS+ twin has the same concept).
FIELDS = {"measured_flow_temperature": "supply", "measured_return_temperature": "return"}
ENTITY_ID = re.compile(r"sensor\.[a-z0-9_]{1,73}")
ID_MIN, ID_MAX = 8, 80
DEVICE_ID = re.compile(r"[A-Za-z0-9_.:-]{1,64}")
CODES = ("invalid_json", "unknown_field", "invalid_request", "invalid_sensor", "same_sensor", "unknown_probe", "probe_in_use",
         "ha_list_full", "water_changed", "storage_full", "save_unconfirmed")
_CODE = re.compile(r"[a-z0-9_]{1,48}")
ISSUES = {"supply": "own_water_supply_lost", "return": "own_water_return_lost"}
# The states with words of their own in the repair; every other one is a sensor that gives no value.
ISSUE_REASONS = ("gone", "in_use", "list_full")
SENSOR_REASONS = ("wrong_unit", "too_hot")  # what only Home Assistant sees (sensor_reason): words of their own too

WORDS = {
    "en": {
        "title": "Supply and return",
        "supply": "Supply (water to heating)",
        "return": "Return (water back)",
        "shows_only": "See for yourself how warm the water is, while the Hub regulates on what the boiler reports.",
        "place": "Put the sensor close to the boiler, before the pipe splits. Wrap insulation around it.",
        "states": {
            "waiting": "The Hub is waiting for your sensor. You do not have to do anything.",
            "returning": "Your sensor is back and counts after 2 minutes. You do not have to do anything.",
            "no_value": "Your sensor gives no value, so you see the boiler's. Check that your sensor is on.",
            "in_use": "The manifold uses this probe now. Choose another sensor.",
            "gone": "Your sensor's device was removed. Choose another sensor.",
            "list_full": "Home Assistant cannot send more values. Remove a sensor from a room.",
            "none": "Your sensor gives no value, so there is no temperature now. Check that your sensor is on.",
            "in_use_loop": "A floor loop uses this probe now. Choose another sensor.",
            "notice": "No value for an hour, so you see the boiler's. Check that your sensor is on.",
            "notice_none": "No value for an hour, so there is no temperature now. Check that your sensor is on.",
            # Home Assistant's own (sensor_reason): the Hub only hears that there is no value.
            "wrong_unit": "Your sensor does not give °C, °F or K, so you see the boiler's value. Choose another sensor.",
            "wrong_unit_none": "Your sensor does not give °C, °F or K, so there is no temperature now. Choose another sensor.",
            "too_hot": "Your sensor gives more than {limit}, so you see the boiler's value. Check your sensor.",
            "too_hot_none": "Your sensor gives more than {limit}, so there is no temperature now. Check your sensor."},
        "swapped": "The return is warmer than the supply. Swap your two choices yourself. The heating itself does not notice it.",
        "unreadable": "Your earlier choice cannot be read. Choose again.",
        "refused": "The Hub could not save your choice. Reload the page.",
        "codes": {
            "same_sensor": "Choose two different sensors.",
            "unknown_probe": "The Hub cannot find this probe. Choose another one.",
            "probe_in_use": "The manifold already uses this probe. Choose another one.",
            "ha_list_full": "Home Assistant cannot send more values. Remove a sensor from a room.",
            "water_changed": "The choice changed in the meantime. Check it and choose again.",
            "storage_full": "The Hub has no memory left for this choice. Your old choice stays.",
            "save_unconfirmed": "The Hub could not confirm the save. Reload the page and check.",
            # Home Assistant's own: the Hub's page has no list to choose from.
            "invalid_sensor": "The Hub cannot read this sensor. Choose another one.",
            "own_sensor": "This sensor comes from the Hub itself. Choose another one.",
            "no_sensor": "Choose a temperature sensor.",
            "not_saved": "The Hub gave no answer and your choice is not on it. Try again.",
            "unreadable_answer": "The Hub's answer could not be read. Reload the page.",
            "update_required": "Update the Hub first. Then you can choose a sensor here."},
        "issue_title": {"supply": "Your sensor for the supply gives no value",
                        "return": "Your sensor for the return gives no value"},
        "issue": "It has given no value for an hour. Check your sensor. You can also choose another one in Settings, Heating and boiler.",
        # The Hub's notice stands for every reason its sensor does not count: another reason, other words.
        "issue_other_title": {"supply": "Your sensor for the supply does not count", "return": "Your sensor for the return does not count"},
        "issue_other": {
            "gone": "Your sensor's device was removed. Choose another one in Settings, Heating and boiler.",
            "in_use": "The manifold or a floor loop uses this probe now. Choose another sensor in Settings, Heating and boiler.",
            "list_full": "Home Assistant cannot send more values. Remove a sensor from a room.",
            "wrong_unit": "Your sensor does not give °C, °F or K. Choose another one in Settings, Heating and boiler.",
            "too_hot": "Your sensor gives more than {limit}. The Hub does not take that. Check your sensor."},
    },
    "nl": {
        "title": "Aanvoer en retour",
        "supply": "Aanvoer (water naar de verwarming)",
        "return": "Retour (water terug)",
        "shows_only": "Zie zelf hoe warm het water is, terwijl de Hub regelt op wat de ketel meldt.",
        "place": "Zet de sensor dicht bij de ketel, voordat de buis zich splitst. Doe er isolatie omheen.",
        "states": {
            "waiting": "De Hub wacht op je sensor. Je hoeft niets te doen.",
            "returning": "Je sensor meldt zich weer en telt na 2 minuten. Je hoeft niets te doen.",
            "no_value": "Je sensor geeft geen waarde, dus je ziet die van de ketel. Kijk of je sensor aanstaat.",
            "in_use": "De verdeler gebruikt deze sonde nu. Kies een andere sensor.",
            "gone": "Het apparaat van je sensor is verwijderd. Kies een andere sensor.",
            "list_full": "Home Assistant kan niet meer waarden sturen. Haal bij een ruimte een sensor weg.",
            "none": "Je sensor geeft geen waarde, dus er is nu geen temperatuur. Kijk of je sensor aanstaat.",
            "in_use_loop": "Een vloerlus gebruikt deze sonde nu. Kies een andere sensor.",
            "notice": "Al een uur geen waarde, dus je ziet die van de ketel. Kijk of je sensor aanstaat.",
            "notice_none": "Al een uur geen waarde, dus er is nu geen temperatuur. Kijk of je sensor aanstaat.",
            "wrong_unit": "Je sensor geeft geen °C, °F of K, dus je ziet de waarde van de ketel. Kies een andere sensor.",
            "wrong_unit_none": "Je sensor geeft geen °C, °F of K, dus er is nu geen temperatuur. Kies een andere sensor.",
            "too_hot": "Je sensor geeft meer dan {limit}, dus je ziet de waarde van de ketel. Controleer je sensor.",
            "too_hot_none": "Je sensor geeft meer dan {limit}, dus er is nu geen temperatuur. Controleer je sensor."},
        "swapped": "De retour is warmer dan de aanvoer. Wissel zelf je twee keuzes om. De verwarming merkt er niets van.",
        "unreadable": "Je eerdere keuze is niet te lezen. Kies opnieuw.",
        "refused": "De Hub kon je keuze niet opslaan. Laad de pagina opnieuw.",
        "codes": {
            "same_sensor": "Kies twee verschillende sensoren.",
            "unknown_probe": "De Hub vindt deze sonde niet. Kies een andere.",
            "probe_in_use": "De verdeler gebruikt deze sonde al. Kies een andere.",
            "ha_list_full": "Home Assistant kan niet meer waarden sturen. Haal bij een ruimte een sensor weg.",
            "water_changed": "De keuze is intussen veranderd. Kijk en kies opnieuw.",
            "storage_full": "De Hub heeft geen geheugen meer voor deze keuze. Je oude keuze blijft.",
            "save_unconfirmed": "De Hub kon het opslaan niet bevestigen. Laad de pagina opnieuw en controleer.",
            "invalid_sensor": "De Hub kan deze sensor niet lezen. Kies een andere.",
            "own_sensor": "Deze sensor komt van de Hub zelf. Kies een andere.",
            "no_sensor": "Kies een temperatuursensor.",
            "not_saved": "De Hub gaf geen antwoord en je keuze staat er niet op. Probeer het opnieuw.",
            "unreadable_answer": "Het antwoord van de Hub is niet te lezen. Laad de pagina opnieuw.",
            "update_required": "Werk eerst de Hub bij. Daarna kun je hier een sensor kiezen."},
        "issue_title": {"supply": "Je sensor voor de aanvoer geeft geen waarde",
                        "return": "Je sensor voor de retour geeft geen waarde"},
        "issue": "Hij geeft al een uur geen waarde. Controleer je sensor. Je kunt ook een andere kiezen bij Instellingen, Verwarming en "
                 "ketel.",
        "issue_other_title": {"supply": "Je sensor voor de aanvoer telt niet mee", "return": "Je sensor voor de retour telt niet mee"},
        "issue_other": {
            "gone": "Het apparaat van je sensor is verwijderd. Kies een andere bij Instellingen, Verwarming en ketel.",
            "in_use": "De verdeler of een vloerlus gebruikt deze sonde nu. Kies een andere sensor bij Instellingen, Verwarming en ketel.",
            "list_full": "Home Assistant kan niet meer waarden sturen. Haal bij een ruimte een sensor weg.",
            "wrong_unit": "Je sensor geeft geen °C, °F of K. Kies een andere bij Instellingen, Verwarming en ketel.",
            "too_hot": "Je sensor geeft meer dan {limit}. De Hub neemt dat niet aan. Controleer je sensor."},
    },
}


# -- what the Hub says (fw/state/water) ----------------------------------------------------------------------------------

def decode(payload):
    """``fw/state/water`` as {"supply": side, "return": side, "swapped": bool}, or None (no or a broken document).

    A side: {"t_c": the value that counts or None, "own": it comes from the sensor, "boiler_c", "chosen": a sensor is chosen,
    "state": the sensor's (None when a newer Hub says one this release does not know), "notice"}."""
    from .heating_link import decode_document, number
    value = decode_document(payload)
    if value is None:
        return None
    out = {}
    for name in SIDES:
        side = value.get(name)
        if type(side) is not dict or side.get("from") not in ("sensor", "boiler"):
            return None

        def degrees(key, side=side):
            return number(side[key], 0, 110) if type(side.get(key)) in (int, float) else None
        own, state = side["from"] == "sensor", side.get("sensor")
        out[name] = {"t_c": degrees("t_c"), "own": own and degrees("t_c") is not None, "boiler_c": degrees("boiler_c"),
                     "chosen": own or type(state) is str, "state": state if state in STATES else None,
                     "notice": side.get("notice") is True}
    return {**out, "swapped": value.get("swapped") is True}


def current(hub):
    """What the Hub says of the water now (decode), or None: no choice, no such Hub, or the Hub is away."""
    water = getattr(hub, "water", None)
    return water if water is not None and getattr(hub, "water_supported", None) is not False and hub.alive else None


def side_of(hub, name):
    water = current(hub) if hub is not None else None
    return water[name] if water is not None else None


def shown(hub, name):
    """The °C of the owner's sensor on this pipe while it counts, else None: the boiler's own value then stands."""
    side = side_of(hub, name)
    return side["t_c"] if side is not None and side["own"] else None


def is_chosen(hub, name):
    """True, False, or None while it is not known whether a sensor is chosen on this pipe."""
    if hub is None or getattr(hub, "water_supported", None) is False:
        return False if hub is not None else None
    known = getattr(hub, "water_chosen", None)
    return known[name] if known is not None else None


def entry_hub(hass, entry):
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id) if hass is not None and entry is not None else None
    return state.get("heating_hub") if isinstance(state, dict) else None


def in_user_unit(hass, celsius):
    """A temperature as this Home Assistant shows it (°C or °F), one decimal; None stays None."""
    if celsius is None:
        return None
    from homeassistant.const import UnitOfTemperature
    unit = hass.config.units.temperature_unit if hass is not None else UnitOfTemperature.CELSIUS
    if unit != UnitOfTemperature.CELSIUS:
        from homeassistant.util.unit_conversion import TemperatureConverter
        celsius = TemperatureConverter.convert(celsius, UnitOfTemperature.CELSIUS, unit)
    return round(celsius, 1)


def swapped(water):
    """Supply and return swapped, as the screen "Supply and return" says it: the Hub says so and both numbers are of your own
    sensors."""
    return water is not None and water["swapped"] and all(water[name]["own"] for name in SIDES)


def attributes(hass, hub, name):
    """Where the value of this pipe comes from; {} while no sensor is chosen on either pipe (then as in 1.4.13)."""
    side = side_of(hub, name)
    if side is None:
        return {}
    return {"source": "own_sensor" if side["own"] else "boiler", "boiler_temperature": in_user_unit(hass, side["boiler_c"]),
            **({"sensor_state": side["state"] or "unknown"} if side["chosen"] else {}),
            **({"swapped": True} if swapped(current(hub)) else {})}


# -- the values Home Assistant sends (H2) -----------------------------------------------------------------------------------

def _plan_uses(plan, entity_id):
    from .room_plan import _uses
    return any(_uses(room, entity_id) for room in plan.get("rooms") or [] if type(room) is dict)


def _certain_plan(hub):
    """The room plan, only when it is certain: readable, and of the Hub's own revision; else None (a room may use anything)."""
    from .heating_link import _readable_room
    plan = getattr(getattr(hub, "plan", None), "plan", None)
    if type(plan) is not dict or plan.get("revision") != hub.revision:
        return None
    rooms = plan.get("rooms")
    return plan if type(rooms) is list and all(map(_readable_room, rooms)) else None


def only_water(hub, entity_id):
    """Whether certainly no room uses this sensor, only the supply or the return."""
    if current(hub) is None or not entity_id.startswith("sensor."):
        return False
    plan = _certain_plan(hub)
    return plan is not None and not _plan_uses(plan, entity_id)


def without_unit(state):
    """A sensor that gives no unit."""
    return state is not None and state.domain == "sensor" and state.attributes.get("unit_of_measurement") in (None, "")


def does_not_count(hub, state):
    """A sensor without a unit that only the water uses (1.4.14): nobody says what its number is, and the boiler's own value is
    there to show instead. For a room such a number counts as °C, as it always did (room_plan.RoomSourceWatch tells the owner)."""
    return without_unit(state) and only_water(hub, state.entity_id)


def rooms_use_values(hub):
    """Whether a room uses a value of Home Assistant (a source or its setting); None while the plan is not certain."""
    from .zigbee_devices import is_entity
    plan = _certain_plan(hub)
    return None if plan is None else any(
        room.get("setpoint_entity") or any(is_entity(source) for source in room.get("sources") or [])
        for room in plan["rooms"])


def silence_limit(hub, entity_id):
    """After how many silent seconds this source counts as frozen: SILENT_S for a sensor only the water uses, else a room's
    limit."""
    from .heating_link import SOURCE_SILENT_S
    return SILENT_S if only_water(hub, entity_id) else SOURCE_SILENT_S


class Emptied:
    """What went out about one sensor without a value. ``told``: the Hub knows of this time it fell away; ``sent``: when the
    last one the connection took was handed over; ``tried``: when the last was; ``time``: counts the times it fell away."""

    def __init__(self):
        self.told, self.sent, self.tried, self.time = False, None, None, 0


def has_value(hub, entity_id):
    """The sensor gives a value (again): the next time it falls away is a new one."""
    note = hub.source_life.empties.get(entity_id)
    if note is not None:
        note.told, note.time = False, note.time + 1


def send_empty(hass, hub, entity_id, send):
    """R6: the Hub hears once that a water sensor has no value (OwnWater.h haValue), so it drops the old one at once.

    Only for a sensor that certainly no room uses: a room would lose its source on it. Not while Home Assistant starts, when
    many sensors are away for a moment; at most one in EMPTY_S. What was held back goes with a later refresh, while the
    sensor is still away. It counts as told once the connection took it, and never as a value the Hub should have taken
    (``watched``). A message that is lost after that: the Hub's own 11 minutes."""
    from .heating_link import PUBLISH_TIMEOUT_S
    if hass.state is not CoreState.running or not only_water(hub, entity_id):
        return
    note, now = hub.source_life.empties.setdefault(entity_id, Emptied()), hub.clock()
    if (note.told or note.sent is not None and now - note.sent < EMPTY_S
            or note.tried is not None and now - note.tried < PUBLISH_TIMEOUT_S):  # perhaps still on its way
        return
    note.tried, time = now, note.time

    def sent():
        note.sent, note.told = now, note.time == time
    send(json.dumps({"entity": entity_id, "temperature": None, "target": None}), watched=False, sent=sent)


def sensor_reason(hass, hub, name):
    """Why the Hub gets no value of this pipe's Home Assistant sensor, when that is not the sensor being away: its unit is no
    temperature (or it gives none, does_not_count), or it gives more than the Hub takes. None: neither, or not certain which sensor it is (the choice as last read,
    and the Hub still reads that sensor)."""
    from .heating_link import TEMPERATURE_UNITS, celsius
    entity_id = getattr(hub, "water_sensors", {}).get(name)
    state = hass.states.get(entity_id) if entity_id else None
    if (state is None or state.state in ("unavailable", "unknown")
            or entity_id not in ((getattr(hub, "status", None) or {}).get("ha_entities") or [])):
        return None
    unit = state.attributes.get("unit_of_measurement")
    if unit not in (None, "", *TEMPERATURE_UNITS) or does_not_count(hub, state):
        return "wrong_unit"
    value = celsius(state.state, unit, -1e6, 1e6)
    return "too_hot" if value is not None and value > HIGHEST_C else None


# -- a chosen sensor renamed in Home Assistant --------------------------------------------------------------------------------

def may_follow(hub, old, new, entities):
    """Whether a rename can concern the water: the Hub may have it, and it reads the sensor (or had no room for it)."""
    if getattr(hub, "water_supported", None) is False or not ENTITY_ID.fullmatch(new) or not ID_MIN <= len(new) <= ID_MAX:
        return False
    water = getattr(hub, "water", None)
    return old in entities or (water is not None and any(water[name]["state"] == "list_full" for name in SIDES))


async def async_rename(link, old, new):
    """The choice follows the new name: True when a pipe had the old one. Raises ControllerLinkError when the Hub refuses."""
    from .controller_link import ControllerLinkError, HeatingPlanRejected

    async def call(client):
        for attempt in (1, 2, 3):
            answer = await client.async_water()
            if not _readable(answer):
                raise ControllerLinkError("controller_response_invalid")
            change = {name: {"type": "ha", "id": new} for name in SIDES
                      if _same(answer, name, {"type": "ha", "id": old})}
            if not change:
                return False
            try:
                await client.async_water({"version": answer["version"], **change})
                return True
            except HeatingPlanRejected as err:
                if err.error != "water_changed" or attempt == 3:
                    raise
    try:
        return await link.async_call(call, write=True)
    except ControllerLinkError as err:
        if str(err) == "controller_update_required":
            return False  # a Hub without it: nothing chosen
        raise


# -- the screen (H1) -----------------------------------------------------------------------------------------------------------

def _readable(answer):
    return (type(answer) is dict and type(answer.get("version")) is str
            and all(type(answer.get(name)) is dict and answer[name].get("type") in ("boiler", "probe", "ha") for name in SIDES))


def _same(answer, name, choice):
    """Whether the Hub's answer has exactly this choice on the pipe (whatever else a later Hub puts beside it)."""
    return {key: answer[name].get(key) for key in choice} == choice


def note_answer(hub, answer):
    """The Hub answered /config/water: it has it, and this is what is chosen. True when the answer could be read.

    Nothing chosen: the last value goes too (R8), for the message that took it away may have been missed. Its text stays, so
    an old message the broker still keeps does not bring it back (HeatingHub._receive_water)."""
    if not _readable(answer):
        return False
    hub.water_supported = True
    hub.water_chosen = {name: answer[name]["type"] != "boiler" for name in SIDES}
    hub.water_sensors = {name: answer[name].get("id") if answer[name]["type"] == "ha" else None for name in SIDES}
    if not any(hub.water_chosen.values()):
        hub.water = None
    return True


def _key(choice):
    """A choice as the screen's list has it: "boiler", "probe:<part>:<device>" or "ha" (with the sensor in its own field)."""
    return f"probe:{choice.get('c')}:{choice.get('device')}" if choice["type"] == "probe" else choice["type"]


def _choice(name, values):
    """The Hub's choice for the values of one pipe; SettingsError for one that cannot be."""
    from .settings import SettingsError
    key, entity = values.get(name), values.get(name + "_sensor") or ""
    if key == "boiler":
        return {"type": "boiler"}
    if key == "ha":
        if type(entity) is not str or not entity:
            raise SettingsError("water_no_sensor", name + "_sensor")
        if not ENTITY_ID.fullmatch(entity) or not ID_MIN <= len(entity) <= ID_MAX:
            raise SettingsError("water_invalid_sensor", name + "_sensor")
        return {"type": "ha", "id": entity}
    kind, _, rest = key.partition(":") if type(key) is str else ("", "", "")
    part, _, device = rest.partition(":")
    if kind != "probe" or not re.fullmatch(r"[0-9]{1,3}", part) or not DEVICE_ID.fullmatch(device):
        raise SettingsError("water_refused", name)
    return {"type": "probe", "device": device, "c": int(part)}


def own_entity(hass, entity_id):
    """An entity of this integration: the Hub would read its own number back."""
    from homeassistant.helpers import entity_registry as er
    record = er.async_get(hass).async_get(entity_id)
    return record is not None and record.platform == DOMAIN


def sensors(hass):
    """The temperature sensors of Home Assistant that can be chosen, by name; never one of this integration."""
    from .heating_link import TEMPERATURE_UNITS
    return [state.entity_id for state in sorted(hass.states.async_all("sensor"), key=lambda s: (s.name.casefold(), s.entity_id))
            if state.attributes.get("device_class") == "temperature"
            and state.attributes.get("unit_of_measurement") in TEMPERATURE_UNITS
            and ENTITY_ID.fullmatch(state.entity_id) and ID_MIN <= len(state.entity_id) <= ID_MAX
            and not own_entity(hass, state.entity_id)]


def refused(code, field="base"):
    """The SettingsError of a code of the Hub; one this release does not know gets the general sentence and goes to the log."""
    from .settings import SettingsError
    if code in WORDS["en"]["codes"]:
        err = SettingsError("water_" + code, field)
    else:
        if code not in CODES:
            from .failure_log import log_failure_once
            log_failure_once("own_water", code if type(code) is str and _CODE.fullmatch(code) else "unknown")
        err = SettingsError("water_refused", field)
    err.reread = code == "water_changed"
    return err


def _failure(err):
    from .controller_link import HeatingPlanRejected
    if isinstance(err, HeatingPlanRejected):
        return refused(err.error)
    if str(err) == "controller_update_required":
        return refused("update_required")
    from .e32_shelly import shelly_error
    return shelly_error(err)


def _boiler_c(hass, entry, name):
    """The boiler's own temperature of a pipe the Hub says nothing about (nothing chosen), or None."""
    from .heating_advice import _either
    from .v1_boiler_fields import SOURCE_KEY
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}
    client = getattr(state.get("v1_connection"), "client", None) or state.get(SOURCE_KEY)
    names = {"supply": ("measured_flow_temperature", "plus_flow_temperature"),
             "return": ("measured_return_temperature", "plus_return_temperature")}[name]
    return _either(client, names, 0, 110) if client is not None else None


def _reason(side, boiler_c, probe, own=None):
    """Which sentence of WORDS[...]["states"] says why the sensor does not count (None: it does, or nothing is chosen). The hour's
    only for a sensor without a value: every other state keeps its own reason. Without a value of the boiler none is promised.
    ``own``: what Home Assistant itself sees of its sensor (sensor_reason); it goes before "gives no value" and "waiting"."""
    if side is None or not side["chosen"]:
        return None
    state = side["state"]
    if state == "in_use" and probe is not None and probe.get("busy") == "loop":
        return "in_use_loop"
    if own is not None and state in ("no_value", "waiting", None):
        return own if boiler_c is not None else own + "_none"
    if state not in ("no_value", None):
        return state
    if side["notice"]:
        return "notice" if boiler_c is not None else "notice_none"
    return state if state is None or boiler_c is not None else "none"


def _model(hass, entry, hub, answer):
    if not _readable(answer):
        raise refused("unreadable_answer")
    note_answer(hub, answer)
    model = {"screen": "water"}
    for name in SIDES:
        model[name] = _key(answer[name])
        model[name + "_sensor"] = answer[name].get("id", "") if answer[name]["type"] == "ha" else ""
    water, probes, by_key = current(hub), [], {}
    for probe in answer.get("probes") if type(answer.get("probes")) is list else []:
        if type(probe) is dict and type(probe.get("device")) is str and type(probe.get("c")) is int:
            t_c = probe.get("t_c")
            by_key[_key({**probe, "type": "probe"})] = probe
            probes.append({"key": _key({**probe, "type": "probe"}), "name": probe.get("name") if type(probe.get("name")) is str else "",
                           "n": probe.get("n"), "c": probe["c"], "busy": probe.get("busy") is not None, "at": probe.get("busy"),
                           "temperature": in_user_unit(hass, t_c) if type(t_c) in (int, float) else None})
    now = {}
    for name in SIDES:
        side = water[name] if water is not None else None
        boiler_c = side["boiler_c"] if side is not None else _boiler_c(hass, entry, name)
        now[name] = {"sensor": in_user_unit(hass, side["t_c"]) if side is not None and side["own"] else None,
                     "boiler": in_user_unit(hass, boiler_c),
                     "state": _reason(side, boiler_c, by_key.get(model[name]), sensor_reason(hass, hub, name))}
    model["live"] = {"unit": hass.config.units.temperature_unit, "highest": in_user_unit(hass, HIGHEST_C), "probes": probes, "sensors": sensors(hass), "now": now,
                     "swapped": swapped(water), "unreadable": answer.get("unreadable") is True}
    return model


async def read_form(hass, entry, link):
    """The screen "Supply and return": what is chosen, what can be chosen, and what each says now."""
    from .controller_link import ControllerLinkError
    try:
        answer = await link.async_call(lambda client: client.async_water())
    except ControllerLinkError as err:
        raise _failure(err) from None
    return _model(hass, entry, link.hub, answer)


async def save_form(hass, entry, link, values):
    """Send the pipes whose choice differs from the Hub's, in one request; nothing when nothing differs."""
    from .controller_link import ControllerLinkError, HeatingPlanRejected
    wanted = {name: _choice(name, values) for name in SIDES}
    for name in SIDES:
        if wanted[name]["type"] == "ha" and own_entity(hass, wanted[name]["id"]):
            raise refused("own_sensor", name + "_sensor")

    async def call(client):
        answer = await client.async_water()
        if not _readable(answer):
            raise refused("unreadable_answer")
        change = {name: wanted[name] for name in SIDES if not _same(answer, name, wanted[name])}
        if not change:
            return answer
        return await client.async_water({"version": answer["version"], **change})
    try:
        answer = await link.async_call(call, write=True)
    except HeatingPlanRejected as err:
        raise _failure(err) from None
    except ControllerLinkError as err:
        # No answer: the Hub may have stored it. Read it back before saying anything.
        if str(err) == "controller_update_required":
            raise _failure(err) from None
        try:
            answer = await link.async_call(lambda client: client.async_water())
        except ControllerLinkError:
            raise _failure(err) from None
        if not _readable(answer) or not all(_same(answer, name, wanted[name]) for name in SIDES):
            raise refused("not_saved") from None
    note_answer(link.hub, answer)


# -- the repairs (T3) and who else listens ---------------------------------------------------------------------------------

class WaterWatch:
    """One repair per pipe while the Hub's notice stands, saying why; the older route's entities hear a change."""

    def __init__(self, hass, entry, hub):
        self.hass, self.entry, self.hub = hass, entry, hub
        self._shown, self._raised = None, {}

    @callback
    def start(self):
        remove = self.hub.add_listener(self.changed)
        self.changed()

        @callback
        def stop():
            remove()
            self._issues({})
        return stop

    @callback
    def changed(self):
        water, wanted = current(self.hub), {}
        for name in SIDES:
            if water is not None and water[name]["notice"]:
                state = water[name]["state"]
                # On its way back: what the repair says stays until the Hub takes the notice away.
                wanted[name] = (self._raised[name] if state in ("waiting", "returning") and name in self._raised
                                else state if state in ISSUE_REASONS else sensor_reason(self.hass, self.hub, name) or "lost")
        self._issues(wanted)
        if water == self._shown:
            return
        self._shown = water
        state = self.hass.data.get(DOMAIN, {}).get(self.entry.entry_id)
        tracker = state.get("heating_tracker") if isinstance(state, dict) else None
        if tracker is not None:
            tracker.water_changed()

    def _issues(self, wanted):
        from homeassistant.helpers import issue_registry as ir
        for name in set(self._raised) - set(wanted):
            ir.async_delete_issue(self.hass, DOMAIN, f"{ISSUES[name]}_{self.entry.entry_id}")
        limit = f"{in_user_unit(self.hass, HIGHEST_C):g} {self.hass.config.units.temperature_unit}"
        for name, reason in wanted.items():
            if self._raised.get(name) != reason:  # also a new reason: the same issue, other words
                ir.async_create_issue(self.hass, DOMAIN, f"{ISSUES[name]}_{self.entry.entry_id}", is_fixable=False,
                                      is_persistent=False, severity=ir.IssueSeverity.WARNING,
                                      translation_key=ISSUES[name] if reason == "lost" else f"own_water_{name}_{reason}",
                                      translation_placeholders={"limit": limit} if reason == "too_hot" else None)
        self._raised = dict(wanted)
