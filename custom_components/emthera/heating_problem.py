"""The "Heating problem" sensor: one calm yes/no for "is my heating OK?", on the product device.

A binary sensor (device class problem) that is on only for real problems,
each held long enough that a short hiccup never raises it:

* a room has had no usable temperature measurement for more than 30 minutes
  (the E32 reports it as ``stale`` and then ``lost``; an inactive room never counts);
* the E32 has not reported for more than 10 minutes (only once Home Assistant
  has heard from it, or when the E32 connection is stored);
* the heating advice reports a low or high water pressure (that advice already
  waits 30 / 60 minutes);
* in active mode (the E32 controls the boiler): a warning of the E32's active
  control for more than 5 minutes;
* active control is chosen but the E32 waits for the owner to confirm that
  it may control the boiler (for example after a firmware update cleared the
  confirmation), for 10 minutes or more: it gives no heat until then
  (``active.awaiting_confirmation`` of the heating status). The reason speaks
  of the old thermostat only when the E32 ever heard another controller on the
  boiler bus (E32 rc.3 ``active.thermostat_seen``). Not on a new
  installation that never let the E32 control its boiler (E32 rc.2:
  ``active.taken_over_before`` false): a new plan starts active, and the
  confirmation is its next step (the boiler test on the Rooms page), not a problem;
* a room that asks for heat stays more than WARN_ROOM_SLOW_MARGIN_C below its
  target for WARN_ROOM_SLOW_HOURS (with a working measurement; a gap in the
  E32's data starts the wait again, so nothing fires on a day with gaps);
* the E32 is online but Home Assistant has had no working session with it for
  WARN_SESSION_LOST_MINUTES (the shadow link is switched on but not ready);
* the burner keeps switching on and off too often after the E32's self-tuning had its
  chance (E32 1.0.1 ``tuning.short_cycling_persists``: its burner rest at its limit, or three
  days without fewer starts). Short cycling alone is learning information, never a problem.

Each problem is also a Repairs issue (issue_sync.py), created when the
problem starts and removed when it clears; the water pressure keeps its own
issue (heating_advice.py).

1.4.2 (HC-05, Repairs only for faults): the slow room and the burner that keeps
switching on and off are advice, not faults. They no longer turn the sensor on
and raise no Repairs item; they are the attribute ``advice`` (the same plain
sentences), which the dashboard's Learning view shows under "Worth checking".

Attributes: ``problems`` (stable ids, for automations) and ``reasons`` (the
same in plain English or Dutch, following the Home Assistant language), so a
user's own notification automation can say what is wrong.
"""
from __future__ import annotations

from datetime import timedelta

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval

from .const import DOMAIN, WARN_ROOM_SLOW_HOURS, WARN_ROOM_SLOW_MARGIN_C, WARN_SESSION_LOST_MINUTES
from .issue_sync import clear_issues, sync_issues

ROOM_LOST_SECONDS = 30 * 60
TELEMETRY_STALE_SECONDS = 10 * 60
ACTIVE_WARNING_SECONDS = 5 * 60
AWAITING_CONFIRMATION_SECONDS = 10 * 60
ROOM_SLOW_SECONDS = WARN_ROOM_SLOW_HOURS * 3600
SESSION_LOST_SECONDS = WARN_SESSION_LOST_MINUTES * 60
# Rooms whose temperature counts for "does not get warm" (no window open, not switched off).
ROOM_MEASURED = ("ok", "fallback")
# The Repairs group of these issues (issue_sync.py); the pressure has its own issue already.
ISSUE_GROUP = "heating_problem"
NO_ISSUE = ("pressure_low", "pressure_high")
CHECK_INTERVAL = timedelta(seconds=60)
ROOM_WITHOUT_MEASUREMENT = ("stale", "lost")
# Active-control warnings that mean the heating does not work as it should.
# (boiler_limit_unknown only says the E32 still waits for the boiler's maximum.)
ACTIVE_WARNINGS = ("foreign_controller", "measurement_lost", "boiler_no_response", "transmit_failed")
# 1.4.2 (HC-05): conditions that are advice, not a fault: in ``advice``, never on and never a Repairs item.
ADVICE = ("room_slow", "short_cycling_persists")

TEXT = {
    "en": {
        "room_without_measurement": "{room}: no temperature measurement for more than 30 minutes, so this room "
                                    "does not ask for heat. Check the sensor's battery and distance.",
        "room_without_measurement_source": "{room}: no temperature measurement for more than 30 minutes, so this "
                                           "room does not ask for heat. Check {source} in Home Assistant; for a "
                                           "Bluetooth sensor, its battery and distance to the Hub.",
        # HA-AWAY-4C: the Hub says (room "along") that it heats the room along without a reading.
        "room_without_measurement_along": "{room}: no temperature measurement for more than 30 minutes, so this room "
                                          "heats along without a reading. Check the sensor's battery and distance.",
        "room_without_measurement_along_source": "{room}: no temperature measurement for more than 30 minutes, so this "
                                                 "room heats along without a reading. Check {source} in Home Assistant; "
                                                 "for a Bluetooth sensor, its battery and distance to the Hub.",
        "e32_offline": "The Hub has not reported for more than 10 minutes. Check its power and Wi-Fi.",
        "e32_stalled": "The Hub's room values have not come in for more than 15 minutes, so Home Assistant shows "
                       "them as unavailable. Restart the Hub.",
        "awaiting_confirmation": "The Hub is waiting for you to confirm that it may control the boiler; it is not "
                                 "heating until you do. Open the Hub page Settings → Heating and boiler → Boiler test and takeover.",
        "awaiting_confirmation_thermostat": "The Hub is waiting for you to confirm that the old thermostat is "
                                            "disconnected; it is not heating until you do. Open the Hub page "
                                            "Settings → Heating and boiler → Boiler test and takeover.",
        "pressure_low": "The water pressure is low ({pressure} bar). Top up the heating system.",
        "pressure_high": "The water pressure is high ({pressure} bar). Have the expansion vessel checked.",
        "active_foreign_controller": "Another thermostat still sends heat requests to the boiler, so the Hub cannot control it. "
                                      "Disconnect that thermostat from the boiler.",
        "active_measurement_lost": "The Hub lost the room measurements and stopped asking for heat. Check the temperature "
                                   "sensors of your rooms: batteries and distance.",
        "active_boiler_no_response": "The boiler does not respond to the Hub's heat request. Check the cable between the Hub "
                                   "and the boiler, and that the boiler is on.",
        "active_transmit_failed": "The Hub cannot send its heat request to the boiler. Check the cable between the Hub and "
                                 "the boiler.",
        "room_slow": "{room} asks for heat but has stayed more than {margin} °C below its target for "
                     "{hours} hours. Check that the radiators or floor heating get warm and that the highest water "
                     "temperature (on the boiler and on the Hub under Settings → Heating and boiler → "
                     "Smart warm-up and heating curve) is high enough.",
        "session_lost": "The Hub is online, but Home Assistant has had no working connection with it for more "
                        "than {minutes} minutes, so rooms get no new targets from Home Assistant. If it does not "
                        "recover by itself, open the integration: Configure → Hub connection.",
        "short_cycling_persists": "The burner keeps switching on and off too often, even after the Hub lengthened its "
                                  "rest. Have the boiler's settings checked, for example by your installer.",
    },
    "nl": {
        "room_without_measurement": "{room}: al meer dan 30 minuten geen temperatuurmeting, dus deze ruimte "
                                    "vraagt geen warmte. Controleer de batterij en de afstand van de sensor.",
        "room_without_measurement_source": "{room}: al meer dan 30 minuten geen temperatuurmeting, dus deze ruimte "
                                           "vraagt geen warmte. Controleer {source} in Home Assistant; bij een "
                                           "Bluetooth-sensor de batterij en de afstand tot de Hub.",
        "room_without_measurement_along": "{room}: al meer dan 30 minuten geen temperatuurmeting, dus deze ruimte "
                                          "verwarmt mee zonder meting. Controleer de batterij en de afstand van de "
                                          "sensor.",
        "room_without_measurement_along_source": "{room}: al meer dan 30 minuten geen temperatuurmeting, dus deze "
                                                 "ruimte verwarmt mee zonder meting. Controleer {source} in Home "
                                                 "Assistant; bij een Bluetooth-sensor de batterij en de afstand tot de "
                                                 "Hub.",
        "e32_offline": "De Hub meldt zich al meer dan 10 minuten niet. Controleer de stroom en de wifi.",
        "e32_stalled": "De ruimtewaarden van de Hub komen al meer dan 15 minuten niet binnen, dus Home Assistant "
                       "toont ze als niet beschikbaar. Herstart de Hub.",
        "awaiting_confirmation": "De Hub wacht tot je bevestigt dat hij de ketel mag regelen; tot dan verwarmt hij "
                                 "niet. Open op de Hub de pagina Instellingen → Verwarming en ketel → Keteltest en overname.",
        "awaiting_confirmation_thermostat": "De Hub wacht tot je bevestigt dat de oude thermostaat is losgekoppeld; "
                                            "tot dan verwarmt hij niet. Open op de Hub de pagina "
                                            "Instellingen → Verwarming en ketel → Keteltest en overname.",
        "pressure_low": "De waterdruk is laag ({pressure} bar). Vul de cv-installatie bij.",
        "pressure_high": "De waterdruk is hoog ({pressure} bar). Laat het expansievat controleren.",
        "active_foreign_controller": "Een andere thermostaat stuurt nog warmtevragen naar de ketel, dus de Hub kan hem niet "
                                      "regelen. Koppel die thermostaat los van de ketel.",
        "active_measurement_lost": "De Hub heeft geen ruimtemetingen meer en vraagt geen warmte meer. Controleer de "
                                   "temperatuursensoren van je ruimtes: batterij en afstand.",
        "active_boiler_no_response": "De ketel reageert niet op de warmtevraag van de Hub. Controleer de kabel tussen de Hub en "
                                   "de ketel, en of de ketel aan staat.",
        "active_transmit_failed": "De Hub kan zijn warmtevraag niet naar de ketel sturen. Controleer de kabel tussen de Hub en "
                                 "de ketel.",
        "room_slow": "{room} vraagt warmte, maar blijft al {hours} uur meer dan {margin} °C onder de gewenste "
                     "temperatuur. Kijk of de radiatoren of de vloerverwarming warm worden en of de hoogste "
                     "watertemperatuur (op de ketel en op de Hub onder Instellingen → Verwarming en ketel → "
                     "Slim opwarmen en stooklijn) hoog genoeg is.",
        "session_lost": "De Hub is online, maar Home Assistant heeft al meer dan {minutes} minuten geen werkende "
                        "verbinding met hem, dus de ruimtes krijgen geen nieuwe gewenste temperaturen uit Home Assistant. "
                        "Herstelt het niet vanzelf, open dan de integratie: Configureren → Hub-verbinding.",
        "short_cycling_persists": "De brander slaat nog steeds te vaak aan en uit, ook nu de Hub de rusttijd heeft "
                                  "verlengd. Laat de instellingen van de ketel nakijken, bijvoorbeeld door je installateur.",
    },
}


def _active(status):
    active = status.get("active") if status else None
    return active if type(active) is dict else None


def awaiting_confirmation(hub):
    """Whether the E32's active control is chosen but waits for the owner's "thermostat disconnected".

    The E32 reports it in its heating status (``active.awaiting_confirmation``,
    or ``active.state`` ``awaiting_confirmation``); a hub that keeps the
    active-control block apart (``hub.active``) is read the same way.
    """
    active = getattr(hub, "active", None)
    active = active if type(active) is dict else _active(hub.status)
    return bool(active) and (active.get("awaiting_confirmation") is True
                             or active.get("state") == "awaiting_confirmation")


def thermostat_seen(hub):
    """Whether the E32 ever heard another controller ask the boiler for heat (E32 rc.3 ``active.thermostat_seen``)."""
    active = getattr(hub, "active", None)
    active = active if type(active) is dict else _active(hub.status)
    return bool(active) and active.get("thermostat_seen") is True


def short_cycling_persists(hub):
    """Whether the burner keeps switching on and off too often after the E32's self-tuning had its chance.

    E32 1.0.1 reports it in its tuning telemetry (``fw/telemetry/tuning``, merged into the summary as
    ``tuning``): ``short_cycling_persists`` true. Older firmware does not, and then short cycling stays
    learning information (the dashboard's learning area), as before.
    """
    tuning = getattr(hub, "tuning_doc", None)
    if type(tuning) is not dict:
        summary = getattr(hub, "summary", None)
        tuning = summary.get("tuning") if type(summary) is dict else None
    return type(tuning) is dict and tuning.get("short_cycling_persists") is True


def first_takeover(hub):
    """A new installation waiting for its first takeover: the E32 never controlled this boiler.

    E32 rc.2 reports ``active.taken_over_before``; older firmware does not, and then
    waiting counts as before. A firmware update after a takeover (``reconfirm_required``)
    is never a first one.
    """
    active = getattr(hub, "active", None)
    active = active if type(active) is dict else _active(hub.status)
    return bool(active) and active.get("taken_over_before") is False and active.get("reconfirm_required") is not True


class ProblemTracker:
    """Since when each condition holds (monotonic seconds); pure, so it is easy to test."""

    def __init__(self, now, expect_telemetry=False):
        self.started = now
        self.expect_telemetry = expect_telemetry
        self.rooms = {}          # room id -> since without a measurement
        self.active = {}         # warning -> since
        self.awaiting = None     # since active control waits for the owner's confirmation
        self.slow = {}           # room id -> since it asks for heat but stays well below its target
        self.session_lost = None  # since the E32 is online but the shadow link has no working session
        self.values_seen = False  # the E32's values were current at least once since this tracker started
        self.no_values = False  # "the Hub sends no values" was raised and its values have not been current since

    def observe(self, hub, now, session_ready=None):
        """Follow the hub's latest status (call on every hub change and periodically).

        ``session_ready``: True / False while the shadow link is switched on (its session works or
        not), None when it is off or unknown.
        """
        if not hub.fresh:
            # An outage is its own reason; keep the measurement timers as they were. The slow-room and
            # session waits start again after the gap: without data nothing is known about them.
            self.slow = {}
            self.session_lost = None
            return
        self.values_seen = True
        if session_ready is False:
            self.session_lost = self.session_lost if self.session_lost is not None else now
        else:
            self.session_lost = None
        slow = {}
        for room_id, room in hub.rooms.items():
            if room.get("status") not in ROOM_MEASURED or room.get("demand") is not True:
                continue
            comfort = room.get("comfort")
            if type(comfort) is dict and comfort.get("window") in ("open", "pending"):
                continue
            temperature, target = _number(room.get("temperature")), _number(room.get("setpoint"))
            if temperature is not None and target is not None and temperature < target - WARN_ROOM_SLOW_MARGIN_C:
                slow[room_id] = self.slow.get(room_id, now)
        self.slow = slow
        status = hub.status
        rooms = {}
        for room_id, room in hub.rooms.items():
            if room.get("status") in ROOM_WITHOUT_MEASUREMENT:
                rooms[room_id] = self.rooms.get(room_id, now)
        self.rooms = rooms
        active = _active(status)
        warnings = active.get("warnings") if active and status.get("mode") == "active" else None
        current = [w for w in warnings if w in ACTIVE_WARNINGS] if type(warnings) is list else []
        self.active = {w: self.active.get(w, now) for w in current}
        if not awaiting_confirmation(hub) or first_takeover(hub):
            self.awaiting = None
        elif self.awaiting is None:
            self.awaiting = now

    def problems(self, hub, now, advice_items=(), sources=None, names=None):
        """[(id, placeholders)] of the current problems, most important first.

        ``sources(room_id)``: the names of a room's Home Assistant sources, or None (Bluetooth only, unknown):
        the advice for a room without a measurement then points to them, not to a battery alone. ``names``:
        {room id: name} as the dashboard shows it (insight.room_names: renamed in Home Assistant or not), else
        the E32's own.
        """
        shown = names or {}
        result = []
        last = getattr(hub, "last_seen", None)
        if last is not None or self.expect_telemetry:
            since = last if last is not None else self.started
            if not hub.fresh and now - since > TELEMETRY_STALE_SECONDS:
                result.append(("e32_offline", {}))
        from .heating_link import HEATING_STALE_SECONDS
        offline = bool(result)  # "the Hub is not reporting"
        if hub.fresh or offline:
            self.no_values = False
        if getattr(hub, "stalled", False) or (
                not self.values_seen and not hub.fresh and getattr(hub, "alive", False)
                and now - self.started > HEATING_STALE_SECONDS) or self.no_values:
            # Heard (heartbeat) but its control sends nothing for HEATING_STALE_SECONDS (R4-33), or (NOTIFY-FIX-2 round
            # 4) heard but no values at all since the start for as long: what its sentence says ("more than 15 minutes").
            # Once raised it stays until the values are current again or "not reporting" takes its place (E2E-FAULT-1,
            # the lead): a Hub that goes quiet after it is never "no problem" in between.
            self.no_values = True
            result.append(("e32_stalled", {}))
        if hub.fresh:
            if self.awaiting is not None and now - self.awaiting >= AWAITING_CONFIRMATION_SECONDS:
                # The same problem id either way; the words name the old thermostat only when there was one.
                result.append(("awaiting_confirmation", {"thermostat": True} if thermostat_seen(hub) else {}))
            for warning, since in self.active.items():
                if now - since > ACTIVE_WARNING_SECONDS:
                    result.append(("active_" + warning, {}))
            from .heating_link import label
            for room_id, since in self.rooms.items():
                if now - since > ROOM_LOST_SECONDS:
                    room = hub.rooms.get(room_id) or {"id": room_id}
                    values = {"room": shown.get(room_id) or label(room), "room_id": room_id}
                    if room.get("along") is True and room.get("along_floor_waits") is not True:
                        values["along"] = True  # HA-AWAY-4C: the Hub heats this room along without a reading
                    if (names := sources(room_id) if sources is not None else None):
                        values["source"] = names
                    result.append(("room_without_measurement", values))
            for room_id, since in self.slow.items():
                if now - since >= ROOM_SLOW_SECONDS:
                    room = hub.rooms.get(room_id) or {"id": room_id}
                    result.append(("room_slow", {"room": shown.get(room_id) or label(room), "room_id": room_id,
                                                 "hours": WARN_ROOM_SLOW_HOURS, "margin": WARN_ROOM_SLOW_MARGIN_C}))
            if self.session_lost is not None and now - self.session_lost >= SESSION_LOST_SECONDS:
                result.append(("session_lost", {"minutes": WARN_SESSION_LOST_MINUTES}))
            if short_cycling_persists(hub):
                result.append(("short_cycling_persists", {}))
        for item in advice_items or ():
            if item.get("id") in ("pressure_low", "pressure_high"):
                result.append((item["id"], {"pressure": item.get("values", {}).get("pressure")}))
        return result


# What the problem tile says in a few words (the first problem); the long reasons are TEXT.
SHORT = {
    "en": {
        "room_without_measurement": "No measurement in {room}",
        "e32_offline": "The Hub is not reporting",
        "e32_stalled": "The Hub sends no values",
        "awaiting_confirmation": "Waiting for your confirmation",
        "pressure_low": "Water pressure low",
        "pressure_high": "Water pressure high",
        "active_foreign_controller": "Another thermostat is still active",
        "active_measurement_lost": "Room measurements lost",
        "active_boiler_no_response": "Boiler does not respond",
        "active_transmit_failed": "Cannot reach the boiler",
        "room_slow": "{room} stays too cold",
        "session_lost": "Home Assistant lost the Hub",
        "short_cycling_persists": "Burner switches on and off too often",
    },
    "nl": {
        "room_without_measurement": "Geen meting in {room}",
        "e32_offline": "De Hub meldt zich niet",
        "e32_stalled": "De Hub stuurt geen waarden",
        "awaiting_confirmation": "Wacht op jouw bevestiging",
        "pressure_low": "Waterdruk te laag",
        "pressure_high": "Waterdruk te hoog",
        "active_foreign_controller": "Andere thermostaat nog actief",
        "active_measurement_lost": "Ruimtemetingen kwijt",
        "active_boiler_no_response": "Ketel reageert niet",
        "active_transmit_failed": "Ketel niet bereikbaar",
        "room_slow": "{room} blijft te koud",
        "session_lost": "Home Assistant is de Hub kwijt",
        "short_cycling_persists": "Brander slaat te vaak aan en uit",
    },
}


def _number(value):
    from .heating_link import number
    return number(value, -40, 85)


def render(problems, lang):
    """The plain-language reasons in a language (English or Dutch; English otherwise)."""
    from .heating_advice import fmt
    texts = TEXT.get(lang, TEXT["en"])
    def text_key(key, values):
        if values.get("along"):  # HA-AWAY-4C: a room the Hub heats along without a reading
            key += "_along"
        return key + "_thermostat" if values.get("thermostat") else key + "_source" if values.get("source") else key

    return [texts[text_key(key, values)].format(
        **{name: fmt(value, lang) if name in ("pressure", "margin") else value for name, value in values.items()})
        for key, values in problems]


def render_short(problems, lang):
    """The first problem in a few words (``reason`` of the sensor: "Waiting for your confirmation"), or None.

    More problems add "+n"; the long sentences are ``reasons`` and the Repairs issues.
    """
    if not problems:
        return None
    texts = SHORT.get(lang, SHORT["en"])
    key, values = problems[0]
    text = texts[key].format(**{name: value for name, value in values.items() if name == "room"})
    return text + (f" (+{len(problems) - 1})" if len(problems) > 1 else "")


def issues(problems, lang, reconfirm=False):
    """{issue item: (translation key, placeholders)} for the Repairs issues of the current problems.

    reconfirm: the E32 asks to confirm the takeover again after an update; its own
    fixable issue (e32_reconfirm) then stands for awaiting_confirmation.
    """
    result = {}
    for (key, values), reason in zip(problems, render(problems, lang)):
        if key in NO_ISSUE or key in ADVICE or reconfirm and key == "awaiting_confirmation":
            continue
        item = key + ("_" + values["room_id"] if "room_id" in values else "")
        result[item] = ("heating_problem", {"reason": reason})
    return result


class HeatingProblemSensor(BinarySensorEntity):
    """On while the heating has a real problem; ``reasons`` says what (EN/NL)."""

    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_translation_key = "heating_problem"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    # The texts are shown and sent, not kept in the history.
    _unrecorded_attributes = frozenset({"reasons", "reason", "advice"})

    def __init__(self, entry, hub):
        from .room_plan import has_room_plan
        self.entry, self.hub = entry, hub
        self._attr_unique_id = f"{hub.prefix}_hub_heating_problem"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, hub.prefix)})
        self.tracker = ProblemTracker(hub.clock(), expect_telemetry=has_room_plan(entry))
        self.current = []
        self.advice = []  # (id, placeholders) of the advice conditions (ADVICE)
        self._written = None

    def _session_ready(self):
        """True / False while the shadow link is switched on; None when it is off or unknown."""
        hass = getattr(self, "hass", None)
        runtime = hass.data.get(DOMAIN, {}).get(self.entry.entry_id, {}).get("v1_runtime") if hass else None
        if runtime is None or getattr(runtime, "enabled", False) is not True:
            return None
        ready = getattr(runtime, "transport_ready", None)
        return ready if type(ready) is bool else None

    def _room_sources(self, room_id):
        """The names of the room's Home Assistant sources in its E32 plan, or None (Bluetooth only, not read)."""
        hass, link = getattr(self, "hass", None), getattr(self.hub, "plan", None)
        room = link.room(room_id) if hass is not None and link is not None else None
        ids = [s.get("id") for s in (room or {}).get("sources", []) if s.get("type") == "ha" and s.get("id")]
        if not ids:
            return None
        from homeassistant.helpers import entity_registry as er
        names = []
        for entity_id in ids:
            state, item = hass.states.get(entity_id), er.async_get(hass).async_get(entity_id)
            name = state.name if state is not None else (item.name or item.original_name) if item is not None else None
            names.append(name if type(name) is str and name else entity_id)
        return ", ".join(names)

    def _advice_items(self):
        hass = getattr(self, "hass", None)
        advice = hass.data.get(DOMAIN, {}).get(self.entry.entry_id, {}).get("heating_advice") if hass else None
        return getattr(advice, "items", ()) or ()

    @callback
    def evaluate(self, _now=None):
        now = self.hub.clock()
        self.tracker.observe(self.hub, now, self._session_ready())
        from .insight import room_names  # the dashboard's names: a room renamed in Home Assistant keeps its name
        names = room_names(self.hub, getattr(self, "hass", None), getattr(self.entry, "entry_id", None))
        found = self.tracker.problems(self.hub, now, self._advice_items(), self._room_sources, names)
        self.current = [item for item in found if item[0] not in ADVICE]
        self.advice = [item for item in found if item[0] in ADVICE]
        from .e32_reconfirm import reconfirm_required, update_reconfirm_issue
        if getattr(self, "hass", None) is not None:
            update_reconfirm_issue(self.hass, self.entry, self.hub)
        if getattr(self, "hass", None) is not None and self.entity_id:
            reconfirm = reconfirm_required(self.hub)
            attributes = self.extra_state_attributes
            written = (self.is_on, tuple(key for key, _ in self.current), attributes["reasons"], attributes["advice"],
                       reconfirm)
            if written != self._written:
                self._written = written
                self.async_write_ha_state()
                from .heating_advice import language
                sync_issues(self.hass, self.entry.entry_id, ISSUE_GROUP,
                            issues(self.current, language(self.hass), reconfirm))

    @property
    def is_on(self):
        return bool(self.current)

    @property
    def extra_state_attributes(self):
        from .heating_advice import language
        lang = language(self.hass) if getattr(self, "hass", None) is not None else "en"
        return {"problems": [key for key, _ in self.current], "reasons": render(self.current, lang),
                "reason": render_short(self.current, lang),
                "rooms": [values["room_id"] for key, values in self.current if "room_id" in values],
                "advice": render(self.advice, lang)}

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self.hub.add_listener(self.evaluate))
        self.async_on_remove(async_track_time_interval(self.hass, self.evaluate, CHECK_INTERVAL))
        self.async_on_remove(lambda: clear_issues(self.hass, self.entry.entry_id, ISSUE_GROUP))
        self.evaluate()
