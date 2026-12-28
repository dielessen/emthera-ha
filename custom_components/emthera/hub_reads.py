"""Facts the Hub only tells over its web interface, read when something says they may have changed.

* The names of its Shelly devices and valves (``GET /status/shelly``, e32_devices.remember_names): the Hub is the one
  place where they get their name, and it puts none on MQTT. Read once when the Hub is first heard after Home Assistant
  started and once after every reconnect (it was silent and is heard again, or it restarted), so the room card, the
  Repairs texts and the Batteries list show the Hub's names from the start, not only after the panel was opened.
* Why the takeover ended last (``GET /status``, member ``setup.takeover_ended``, the Hub only; the old gateway never has
  it): read at the same moments and whenever the Hub's active-control state changes, so the reason is there when the
  takeover has just ended and gone when the next confirmation cleared it. After MAX_TRIES failures it is asked again every
  END_AGAIN_SECONDS, only while the stop lasts: the message and the notice about another thermostat need it. It is shown as an attribute of the heat request
  sensor, where the takeover state (``control``) already is: no entity and no Repair of its own.

* A Bluetooth sensor's software version (1.4.14; ``GET /config/bluetooth``), on the device the sensor has. Read only when
  such a device exists: with the names at start-up and after a reconnect or restart, once more SENSORS_SOON_SECONDS later
  (a Hub that just started has not heard the sensors yet), then every SENSORS_AGAIN_SECONDS. A Hub 1.4.13 has no such
  member: it is asked once per reconnect.
* Whether the Hub has your own sensors for the supply and the return, and what is chosen (1.4.14; ``GET /config/water``,
  own_water.py): with the names, and again when Home Assistant's own connection to the broker is back, for the message that
  a choice was wiped may have been missed then; and when the Hub starts to report that a sensor has not counted for an hour
  (its ``notice``), for the repair then says why, and the sensor may have been chosen on the Hub's own page. It has its own count: WATER_TRIES tries RETRY_SECONDS apart, then one per
  WATER_AGAIN_SECONDS until the Hub answers; only this route, and a failure here holds up nothing else. A Hub without the
  route (404) is asked again only after it restarted or was silent.

* The Zigbee devices paired with the Hub (1.4.14; ``GET /radio/devices``, zigbee_devices.py): with the names, then every
  ``READ_SECONDS`` (5 minutes, the agreement ZH0), and at once when the room plan, its rooms with valves or the thermometer a room
  measures with changed. It has its own count and the same pace after failures as the sensors for the water. A Hub without Zigbee is asked again only after it
  restarted or was silent.

No timer: the reader is a listener of the hub's own telemetry. A read that fails (the Hub is busy, no free web session)
is tried again with a later telemetry message, at most RETRY_SECONDS apart and MAX_TRIES per cause; firmware without the
route (404) is asked once per reconnect. One sign-in serves both reads. Nothing is written to Home Assistant's registries:
the names and the reason live only in the hub's memory and in attributes. The one thing written to Home Assistant's
device registry is the sensor's software version; no device is made there and a name the user gave is never touched.
"""
from __future__ import annotations

import logging

from homeassistant.components import mqtt
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr

from .const import CONF_TOPIC_PREFIX, DOMAIN
from .controller_link import ControllerLinkError
from .heating_link import ble_device_identifier, registry_devices
from .zigbee_devices import READ_SECONDS as ZIGBEE_SECONDS, forget_gone, is_source, note_answer as note_zigbee

_LOGGER = logging.getLogger(__name__)

RETRY_SECONDS = 60
MAX_TRIES = 3
END_AGAIN_SECONDS = 5 * 60
WATER_TRIES = 3
WATER_AGAIN_SECONDS = 15 * 60
SENSORS_SOON_SECONDS = 15 * 60
SENSORS_AGAIN_SECONDS = 6 * 60 * 60
REASONS = ("owner", "other_thermostat", "trial_run", "never_reached_guard")

# What each reason says, in the words of the heat request sensor's attribute (and nowhere else).
TAKEOVER_ENDED_TEXT = {
    "en": {
        "owner": "You handed control back, so the Hub does not control the boiler.",
        "other_thermostat": "Another thermostat asked the boiler for heat, so the Hub stopped controlling it.\n\n"
                            "First unplug the boiler. Then take a photo of the wires on that thermostat.\n\n"
                            "Are you taking wires off the boiler? Photograph those terminals too.\n\n"
                            "Disconnect that thermostat from the boiler. Keep the loose ends apart and away from the boiler's terminals.\n\n"
                            "Plug the boiler in again.\n\n"
                            "Then confirm again.\n\nNot sure? Ask your installer.",
        "trial_run": "The Hub went back to watching only. It learns, but does not control "
                     "the boiler until you confirm again.",
        "never_reached_guard": "The Hub's own check did not accept the confirmation. The Hub "
                               "does not control the boiler, so confirm again that it may.",
    },
    "nl": {
        "owner": "Je hebt de regeling teruggegeven, dus de Hub regelt de ketel niet.",
        "other_thermostat": "Een andere thermostaat vroeg de ketel om warmte, dus de Hub is gestopt met regelen.\n\n"
                            "Haal eerst de stekker van de ketel eruit. Maak daarna een foto van de draden op die thermostaat.\n\n"
                            "Maak je draden los op de ketel? Fotografeer dan ook die klemmen.\n\n"
                            "Koppel die thermostaat los van de ketel. Houd de losse einden uit elkaar en weg van de ketelklemmen.\n\n"
                            "Steek de stekker van de ketel er weer in.\n\n"
                            "Bevestig daarna opnieuw.\n\nTwijfel je? Vraag het je installateur.",
        "trial_run": "De Hub ging terug naar meekijken. Hij leert, maar regelt de ketel "
                     "pas als je opnieuw bevestigt.",
        "never_reached_guard": "De eigen controle van de Hub accepteerde de bevestiging niet. De "
                               "Hub regelt de ketel niet, dus bevestig opnieuw dat hij dat mag.",
    },
}


def takeover_ended(status):
    """The reason of ``setup.takeover_ended`` in a ``GET /status`` answer, or None (absent, null, unknown word).

    The status line carries the reason word; a document-shaped ``{"reason": ..., "at": ...}`` is read the same way."""
    setup = status.get("setup") if type(status) is dict else None
    value = setup.get("takeover_ended") if type(setup) is dict else None
    if type(value) is dict:
        value = value.get("reason")
    return value if type(value) is str and value in REASONS else None


def takeover_ended_text(reason, lang="en"):
    """The sentence for a reason, in the user's language (English as the last resort); None for no reason."""
    return TAKEOVER_ENDED_TEXT.get(lang, TAKEOVER_ENDED_TEXT["en"]).get(reason)


def put_sensor_software(hass, entry, answer):
    """``software`` of each sensor in a GET /config/bluetooth answer onto its device; what the Hub does not tell stays.

    True when this Hub tells software at all (the member is there, also while it is null)."""
    registry, told = dr.async_get(hass), False
    rows = answer.get("devices") if type(answer) is dict else None
    for row in rows if type(rows) is list else []:
        if type(row) is not dict or "software" not in row:
            continue
        told = True
        software, address = row["software"], row.get("address")
        if type(software) is not str or not software.strip() or type(address) is not str:
            continue
        device = registry.async_get_device_by_identifier(
            ble_device_identifier(entry.data[CONF_TOPIC_PREFIX], address), entry.entry_id)
        if device is not None and device.sw_version != software:
            registry.async_update_device(device.id, sw_version=software)
    return told


class HubReads:
    """The reader of one hub; ``start`` hooks it to the hub, the returned function unhooks it."""

    def __init__(self, hass, hub):
        self.hass, self.hub = hass, hub
        self._task = None
        self._running = False    # set before the read starts: a task that finishes at once (eager start) cannot start a second
        self._names_wanted = self._end_wanted = True   # until the Hub is heard and answered once
        self._was_fresh = False
        self._seen = False       # the Hub was heard before: a return after silence is a reconnect
        self._boots = getattr(hub, "boots", 0)
        self._control = None
        self._direct = None      # which valves b1 to b8 stand in which room: a move or a new pairing asks for the names again (ER-4)
        self._tries = {"names": 0, "end": 0, "sensors": 0}
        self._sensors_wanted, self._sensors_first = True, True
        self._sensors_at = None  # when the sensors' software is due again (None: not planned)
        self._failed_at = None
        self._end_at = None      # when the last of the reason's tries failed (None: read, still trying, or a Hub without it)
        self._water_wanted, self._water_tries, self._water_at = True, 0, None  # the failures in a row, when it was last asked
        self._water_since = None  # back on the broker: ask once the Hub is heard after this moment
        self._broker_lost = False
        self._zigbee_wanted, self._zigbee_tries, self._zigbee_at = True, 0, None  # as for the water
        self._zigbee_seen = None  # what a change of a Zigbee device's room moves on MQTT
        self._zigbee_missing = {}  # {name: when an answer first missed it} (forget_gone)
        self._notices = set()    # the pipes whose sensor has not counted for an hour
        self.reads = 0  # sign-ins made (tests)

    @callback
    def start(self):
        remove = self.hub.add_listener(self.changed)
        remove_broker = mqtt.async_subscribe_connection_status(self.hass, self._broker)
        self.changed()

        @callback
        def stop():
            remove()
            remove_broker()
            if self._task is not None and not self._task.done():
                self._task.cancel()
        return stop

    @callback
    def _broker(self, connected):
        """Home Assistant's own connection to the MQTT broker went or came back."""
        returned, self._broker_lost = connected and self._broker_lost, not connected
        if returned and self.hub.water_supported is not False:
            # The count of the failures stays: a connection that blinks never makes the questions come faster.
            self._water_wanted, self._water_since = True, self.hub.clock()

    @callback
    def changed(self):
        hub = self.hub
        fresh = hub.fresh
        if fresh and not self._was_fresh and self._seen:
            self._reconnected()  # silent, then heard again
        boots = getattr(hub, "boots", 0)
        if boots != self._boots:
            self._boots = boots
            self._reconnected()  # restarted, perhaps on other firmware
        self._was_fresh = fresh
        if fresh:
            self._seen = True
            active = hub.status.get("active") if type(hub.status) is dict else None
            control = active.get("state") if type(active) is dict and type(active.get("state")) is str else None
            if self._control is not None and control != self._control:
                self._end_wanted, self._tries["end"], self._end_at = True, 0, None  # the takeover state moved: its reason may have
                hub.takeover_end_boots = None  # what was read is of the state before
            self._control = control
            direct = self._direct_valves()
            if self._direct is not None and direct != self._direct:
                self._names_wanted, self._tries["names"] = True, 0   # the owner's name of a valve is in the Hub's valve record
            self._direct = direct
        notices = {name for name in ("supply", "return") if hub.water is not None and hub.water[name]["notice"]}
        if notices - self._notices and hub.water_supported is not False:
            self._water_wanted = True
        self._notices = notices
        if fresh:
            self._zigbee_moved()
        if fresh and not self._sensors_wanted and self._sensors_at is not None and hub.clock() >= self._sensors_at:
            self._sensors_wanted, self._tries["sensors"] = True, 0
        if fresh and self._end_at is not None and hub.clock() - self._end_at >= END_AGAIN_SECONDS and self._stopped():
            self._end_wanted, self._end_at = True, None  # one more try (the count stays: a failure waits again)
        if not fresh or not (self._names_wanted or self._end_wanted or self._sensors_wanted or self._water_wanted or self._zigbee_wanted):
            return
        plan = hub.plan
        if plan is None or getattr(plan, "login_rejected", False):
            return
        if self._running:
            return
        if not self._water_due() and not self._others_due() and not self._zigbee_due():
            return
        self._running = True
        self._task = self.hass.async_create_task(self._read(), "Emthera Hub reads")

    def _stopped(self):
        """Whether the Hub controlled the boiler and its takeover is over: only then its reason is worth more tries."""
        from .heating_problem import first_takeover, takeover_over
        return takeover_over(self.hub) and not first_takeover(self.hub)

    def _others_due(self):
        """Whether the names, the reason or the sensors are to be read now."""
        if self._failed_at is not None and 0 <= self.hub.clock() - self._failed_at < RETRY_SECONDS:
            return False
        # No sensor device (yet): the sensors' list is asked once there is one.
        return self._names_wanted or self._end_wanted or self._sensors_wanted and self._sensor_entry() is not None

    def _water_due(self):
        if not self._water_wanted:
            return False
        heard = self.hub.last_seen
        if self._water_since is not None and (heard is None or heard < self._water_since):
            return False
        wait = RETRY_SECONDS if self._water_tries < WATER_TRIES else WATER_AGAIN_SECONDS
        return self._water_at is None or not 0 <= self.hub.clock() - self._water_at < wait

    def _zigbee_moved(self):
        """Whether the Zigbee devices are to be asked: every ZIGBEE_SECONDS, and when the plan or a room's source moved."""
        hub = self.hub
        if getattr(hub, "zigbee_supported", None) is False:
            return
        config, rooms = getattr(hub, "config", None) or {}, getattr(hub, "rooms", None) or {}
        seen = (getattr(hub, "revision", None), tuple(config.get("trv") or ()),
                tuple(sorted(r["source"] for r in rooms.values() if is_source(r.get("source")))))
        if self._zigbee_seen is not None and seen != self._zigbee_seen:
            self._zigbee_wanted, self._zigbee_tries, self._zigbee_at = True, 0, None
        elif not self._zigbee_wanted and self._zigbee_at is not None and not 0 <= hub.clock() - self._zigbee_at < ZIGBEE_SECONDS:
            self._zigbee_wanted, self._zigbee_tries, self._zigbee_at = True, 0, None
        self._zigbee_seen = seen

    def _zigbee_due(self):
        if not self._zigbee_wanted:
            return False
        # After its tries as rarely as the water: a Hub that lets nobody sign in gets one attempt per quarter for both, not one each.
        wait = RETRY_SECONDS if self._zigbee_tries < MAX_TRIES else WATER_AGAIN_SECONDS
        return self._zigbee_at is None or not 0 <= self.hub.clock() - self._zigbee_at < wait

    def _entry(self):
        for entry in self.hass.config_entries.async_entries(DOMAIN):
            if entry.data.get(CONF_TOPIC_PREFIX) == self.hub.prefix:
                return entry
        return None

    def _sensor_entry(self):
        """The config entry of this hub when it has a Bluetooth sensor device, else None."""
        entry = self._entry()
        return entry if entry is not None and registry_devices(self.hass, entry)("ble") else None

    def _direct_valves(self):
        from .e32_valves import is_direct
        found = []
        for room_id, room in (getattr(self.hub, "valves", None) or {}).items():
            valves = room.get("valves") if type(room) is dict else None
            found += [(room_id, v["name"]) for v in valves or [] if type(v) is dict and is_direct(v.get("name"))]
        return tuple(sorted(found))

    def _reconnected(self):
        self._names_wanted = self._end_wanted = True
        self.hub.takeover_end_boots = None
        self._sensors_wanted, self._sensors_first, self._sensors_at = True, True, None
        self._tries = {"names": 0, "end": 0, "sensors": 0}
        self._failed_at = self._end_at = None
        self._zigbee_wanted, self._zigbee_tries, self._zigbee_at = True, 0, None
        self._water_wanted, self._water_tries, self._water_at, self._water_since = True, 0, None, None

    async def _read(self):
        try:
            await self._read_once()
        finally:
            self._running = False

    async def _read_once(self):
        others, water, zigbee = self._others_due(), self._water_due(), self._zigbee_due()
        names, end = others and self._names_wanted, others and self._end_wanted
        sensors = others and self._sensors_wanted and self._sensor_entry() is not None
        state = self._control, self._boots
        if water:
            self._water_wanted, self._water_since, self._water_at = False, None, self.hub.clock()
        if zigbee:
            self._zigbee_wanted, self._zigbee_at = False, self.hub.clock()
        out = {}

        async def read(client):
            if names:
                try:
                    out["names"] = await client.async_shelly_status()
                except ControllerLinkError as err:
                    out["names_error"] = str(err)
                if type(out.get("names")) is dict and callable(getattr(client, "async_shelly", None)):
                    try:  # F-2a (G1): the Shelly record names the manifolds; one more read, in the same sign-in
                        out["record"] = await client.async_shelly()
                    except ControllerLinkError:
                        pass  # the old words stay until a screen reads the record
            if names and callable(getattr(client, "async_valves", None)):
                try:  # 1.4.13: the valve record holds the owner's name of a directly paired valve (``label``); same sign-in
                    from .e32_valves import decode_config
                    out["valves"] = decode_config(await client.async_valves())
                except ControllerLinkError:
                    pass  # the names stay as they were
            if water:
                try:  # 1.4.14: whether this Hub lets the owner choose a sensor for the supply and the return, and what is chosen
                    out["water"] = await client.async_water()
                except ControllerLinkError as err:
                    out["water_error"] = str(err)
            if zigbee and not callable(getattr(client, "async_radio_devices", None)):
                out["zigbee"] = {"devices": []}
            elif zigbee:
                try:
                    out["zigbee"] = await client.async_radio_devices()
                except ControllerLinkError as err:
                    out["zigbee_error"] = str(err)
            if sensors and callable(getattr(client, "async_bluetooth", None)):
                try:
                    out["sensors"] = (await client.async_bluetooth())[0]
                except ControllerLinkError as err:
                    out["sensors_error"] = str(err)
            if names or end:
                try:  # F-2a: the firmware version decides which words the floor sentences use; same sign-in
                    out["version"] = await client.async_read("/status/version")
                except ControllerLinkError:
                    pass  # the record decides, as before
            if end:
                try:
                    out["end"] = await client.async_read("/status")
                except ControllerLinkError as err:
                    out["end_error"] = str(err)
        try:
            self.reads += 1
            await self.hub.plan.async_call(read)
        except Exception:  # noqa: BLE001  a background task: nobody retrieves its exception
            _LOGGER.debug("Hub reads failed", exc_info=True)
            if others:
                self._failed_at = self.hub.clock()
            if water:
                self._water_failed()
            if zigbee:
                self._zigbee_failed()
            for key, wanted in (("names", names), ("end", end), ("sensors", sensors)):
                if wanted:
                    self._settle(key, "unreachable")
            return
        self._version_read(out.get("version"))
        if water:
            self._water_read(out)
        if zigbee:
            self._zigbee_read(out)
        if sensors:
            self._sensors_read(out)
        if names:
            if type(out.get("names")) is dict:
                from .e32_devices import remember_names
                remember_names(self.hub, out["names"])
                if type(out.get("valves")) is dict:
                    from .e32_valves import remember_labels
                    remember_labels(self.hub, out["valves"])
                if type(out.get("record")) is dict:
                    from .floor_circuits import remember_record
                    remember_record(self.hub, out["record"])
                self._names_wanted = False
            else:
                self._settle("names", out.get("names_error"))
        if end:
            if type(out.get("end")) is dict:
                reason = takeover_ended(out["end"])
                if state == (self._control, self._boots):  # else the state moved during the read: once more
                    self._end_wanted = False
                    self.hub.takeover_end_boots = self.hub.boots
                if reason != self.hub.takeover_ended:
                    self.hub.takeover_ended = reason
                    self.hub.notify()
            else:
                self._settle("end", out.get("end_error"))
        if others and (self._names_wanted or self._end_wanted or sensors and self._sensors_wanted):
            self._failed_at = self.hub.clock()

    def _sensors_read(self, out):
        """The sensors' software of this read onto their devices, and when to look again."""
        entry = self._sensor_entry()
        if type(out.get("sensors")) is not dict or entry is None:
            self._settle("sensors", out.get("sensors_error"))
            return
        self._sensors_wanted, self._sensors_at = False, None
        if put_sensor_software(self.hass, entry, out["sensors"]):
            wait = SENSORS_SOON_SECONDS if self._sensors_first else SENSORS_AGAIN_SECONDS
            self._sensors_at, self._sensors_first = self.hub.clock() + wait, False

    def _water_read(self, out):
        """/config/water of this read (own_water.py): a Hub that has it, one that has not (404), else a failure."""
        from .own_water import note_answer
        before = (self.hub.water_supported, self.hub.water_chosen, self.hub.water_sensors, self.hub.water)
        if "water" in out and note_answer(self.hub, out["water"]):
            self._water_tries = 0
        elif out.get("water_error") == "controller_update_required":
            self.hub.water_supported, self._water_tries = False, 0
        else:
            self._water_failed()
        if (self.hub.water_supported, self.hub.water_chosen, self.hub.water_sensors, self.hub.water) != before:
            self.hub.notify()

    def _zigbee_read(self, out):
        """/radio/devices of this read (zigbee_devices.py): an answer (with or without Zigbee), a Hub without the route, or a failure."""
        if out.get("zigbee_error") == "controller_update_required":  # the old gateway and a Hub from before 1.4.13
            answered = note_zigbee(self.hub, {"devices": []})
        else:
            answered = "zigbee" in out and note_zigbee(self.hub, out["zigbee"])
        if not answered:
            self._zigbee_failed()
            return
        self._zigbee_tries = 0
        entry = self._entry()
        if entry is not None:
            forget_gone(self.hass, entry, self.hub, self._zigbee_missing)

    def _zigbee_failed(self):
        self._zigbee_wanted, self._zigbee_tries = True, self._zigbee_tries + 1

    def _water_failed(self):
        self._water_wanted, self._water_tries = True, self._water_tries + 1

    def _version_read(self, answer):
        """The firmware version of this read: kept on the hub (a Hub with the room form is told from the old gateway by it)."""
        version = answer.get("version") if type(answer) is dict else None
        if type(version) is str and 0 < len(version) <= 64 and version != getattr(self.hub, "firmware_version", None):
            self.hub.firmware_version = version
            self.hub.notify()

    def _settle(self, key, error):
        """One read of ``key`` failed: firmware without the route is asked once per reconnect, others a few times."""
        self._tries[key] += 1
        if error == "controller_update_required" or self._tries[key] >= MAX_TRIES:
            if key == "names":
                self._names_wanted = False
            elif key == "end":
                self._end_wanted = False
                self._end_at = None if error == "controller_update_required" else self.hub.clock()
            else:  # busy for a while: the next try is hours later; a Hub without the list is not asked again
                self._sensors_wanted = False
                self._sensors_at = None if error == "controller_update_required" else self.hub.clock() + SENSORS_AGAIN_SECONDS


@callback
def start_reads(hass, hub):
    """Hook the reader to the hub; returns the function that unhooks it (for ``entry.async_on_unload``)."""
    return HubReads(hass, hub).start()
