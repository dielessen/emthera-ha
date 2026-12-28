"""Notifications per room and for the house, on the phones of the people of the house (1.1.1).

Configure → Notifications. While nothing was ever saved there only the house message about a boiler fault is on
(EISEN-KETEL-IN-STORING-1414 A6); everything else waits until the owner switches it on. A room's
messages go to its own recipients (1.4.2: ``notifications.rooms[<room id>].recipients``, chosen on the room's screen
in the settings panel, apart from the persons used for presence): a list is exactly those people, an empty list is
nobody (the message shows in Home Assistant only), and a room that never had a list sends to everyone who has a phone
chosen. Recipients that Home Assistant no longer knows are skipped and never make a message wait; when none of the
chosen people is left, the room falls back to everyone with a phone. The one-time migration add_recipients copies
each room's persons into its list (settings_notifications.add_recipients), so nothing changes at the update.

Room messages:

* ``window``: a window or door open while the room heats: the E32 paused the room after the room's own
  delay (``comfort.window`` ``open``, ``comfort.opening`` window or door), and the room was colder than its
  target before the pause. Once per opening, no "closed again" message. Only for people at home.
* ``cold``: the room stays cold: more than COLD_MARGIN_C below its target for over an hour while the E32
  asks heat for it; a rise of its target (the switch point of its week program) starts the hour again, so it
  is also "still too cold an hour after the program time". Once per episode, only for people at home.
* ``sensor``: the room's temperature sensor has not reported for 30 minutes (the E32's ``stale`` / ``lost``,
  the heating problem sensor's ``room_without_measurement``); and (1.4.2) a device of the room with a battery that
  usually reports and has been silent or unavailable for device_battery.STALE_S (24 h): "probably empty", one
  message per device (key ``sensor:<room id>|<device id>``, values ``device`` (its name) and ``kind``). Home or not.
* ``battery`` (1.4.2: every kind): a device of the room reports a battery below the one limit of device_battery
  (``limit_pct``: the Devices setting ``battery_low_pct``, default 20; ``is_low``: ``pct < limit``; ``recovered``:
  back to normal from ``limit + 5``): a thermometer, a radiator valve, a window or door contact, the setting device, a
  Home Assistant temperature source or a gateway (``kind``, device_battery.KINDS). One message per device (key
  ``battery:<room id>|<device id>``, the row ids of device_battery.collect; values ``device`` (its name), ``kind``,
  ``battery``), and once more after BATTERY_REPEAT_S while it stays low. The devices come from battery_rows. Home or
  not.

House messages (Configure → Notifications → The house), only for the people with the tick "Also messages
about the house" (Configure → Notifications → People and phones, off by default). When the house is switched on
and nobody has the tick, a house message shows in Home Assistant instead, as for someone without a phone.
Two groups: the problems


* ``boiler_stop``: the Hub stopped controlling the boiler and does not begin again by itself (boiler_stop_why: the EMS+
  route's stop, another thermostat, the boiler that kept burning, the address lock once it waits for "Control again" or
  kept the Hub from controlling for STOP_LOCK_SECONDS), under the tick of ``boiler_fault``; one message while it stays
  stopped, also when its reason changes (only the notice in Home Assistant then gets the new words);
* ``boiler_fault``: the boiler's display code is a fault (display_codes.FAULTS: the severity of its row in
  the boiler's table; the unconfirmed 0P is never one), for FAULT_SECONDS; an OpenTherm boiler's fault flag (1.4.10,
  ot_fault: with its maker's fault code when it gives one);
* ``e32_offline``: the E32 has not reported for 10 minutes, and ``e32_back`` when it reports again;
* ``awaiting_confirmation``: the E32 waits for the owner's confirmation before it controls the boiler;
* ``frost``: the E32 heats against frost (its active-control command ``frost_minimum`` or
  ``frost_unconfirmed``), for FROST_SECONDS;
* ``pressure_low``: the heating advice's low water pressure;

and the maintenance:

* ``maintenance``: the boiler's own maintenance message (the boiler field ``maintenance_message``, "H01".."H99";
  "none" is none), for MAINTENANCE_SECONDS, once per code; an OpenTherm boiler's two service signs (1.4.10);
* ``update``: a new version is available: the E32 Firmware update entity (``update:``) or the integration's own
  update entity (``update_ha:``, the Marketplace's entity of OpenThermostat) turns on; once per version, never
  again for the same version (kept over restarts);
* ``backup``: the daily backup of the E32 settings keeps failing (the Repairs item ``e32_backup_failing`` is
  raised); once per episode, over when a backup succeeds again;
* ``plan_ready`` (1.1.1 stage B): the E32 is ready to plan the heating and waits for the owner's one
  confirmation (heating_plan.py, its Repairs item); once per readiness: after a demotion the E32 checks again,
  and it is a new message when it is ready again;
* ``season`` (1.4.1): the E32's season hint (season_hint.py): "Five days above 17 °C outside on average. Switch
  summer mode on?" or "It is getting colder. Switch summer mode off?"; once per hint (its ``since_day``), never
  again for the same one, gone once answered or after seven days. On a Home Assistant app with the answers as
  actions (Switch summer mode on / off, Not now); elsewhere the sentence alone. Never a Repairs item. In the
  Maintenance group; an installation whose house messages were on before 1.4.1 gets it ticked once
  (settings_notifications.add_season).

The heating problem sensor's tracker (heating_problem.ProblemTracker) decides the E32 silence, the waiting
confirmation, the low pressure and the silent sensor, with its own hold times, so a hiccup never notifies;
this module runs its own tracker of that class, so a disabled "Heating problem" entity changes nothing here.

Delivery: ``notify.<service>`` per person (the "Phone or app" chosen in Configure), a short title and one
plain sentence in the Home Assistant language (English or Dutch, the catalogue below). One message
per episode; the same message for the same room at most once per COOLDOWN_SECONDS; room messages wait while
it is QUIET_HOURS and go out in the morning if the cause is still there (house messages always). A message
for people at home waits until one of them is home. Every message also fires the event
``emthera_notification`` with the same data, for automations. When someone it is for has no phone
chosen, it shows as a persistent notification in Home Assistant instead (once per episode; it goes away
when the cause is gone; Home Assistant keeps those in memory only, so after a start the notice of an open episode is
put back once its cause shows again, unless the owner had dismissed it). No entities: nothing to go stale on an upgrade.

Each kind is judged on the freshness of its own inputs (NOTIFY-FIX-1, KIND_INPUTS): the boiler fault from the display
code sensor itself (unavailable: not current; no severity of a fault: no fault), the maintenance from the maintenance
sensor, the water pressure from the heating advice (the boiler fields, with their own liveness), the updates and the
backup from Home Assistant; only the rooms, the frost protection, the confirmation, the plan, the season hint and the
batteries (whose room the Hub's status names) come from the Hub's heating status. While an input is not current (or
could not be read) what held before still holds for ITS kinds and their messages wait; the other kinds go on.

A restart is not news (NOTIFY-FIX-2, NotificationRules._settle, one rule for every kind): after a start of Home
Assistant, a reload, the move from the old domain or an update, an episode that was open stays open until its own inputs
are current again and show that it ended; a cause that holds at the first current reading of an open episode is that
same episode (no new hold time, no new message); a hold time never counts the time its input was away; "no value" (a
sensor without a state or "unknown", no water pressure known) is not "no fault"; one message that cannot be written or
sent never holds another back.

Nothing is skipped silently: a message that is due and does not reach a phone leaves one line in Home Assistant's log
per episode, with the reason, in plain English and without personal data (no names, no phone services, no room ids):
INFO for a rule (quiet hours, the cooldown, nobody of the room home, an input that is not current, a room with nobody
chosen), WARNING for a fault (no phone set, nobody with the house tick, a phone service that is gone, a failed call, an
input that cannot be read, a check that fails, a notifier that does not run while messages are switched on). The
notifier's state is in the diagnostics download (``diagnostics``).
"""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.core import callback

from .boiler_history import WINDOW_SECONDS as HISTORY_WINDOW_SECONDS
from .const import DOMAIN
from .device_battery import DEFAULT_LIMIT, KINDS as BATTERY_KINDS, STALE_S, is_low, recovered
from .heating_problem import ACTIVE_WARNING_SECONDS, ProblemTracker
from .hub_controls import hub_controls_boiler, hub_stopped

_LOGGER = logging.getLogger(__name__)

CONF_NOTIFICATIONS = "notifications"
# Entry options: the house message "season" (1.4.1) was offered or added once (settings_notifications.add_season).
SEASON_ADDED = "notifications_season_added"
EVENT = "emthera_notification"
BATTERY_READ_SECONDS = 60  # the notifier reads the batteries at most this often (they hold 30 minutes anyway)
# Entry options (1.4.2): the rooms' recipients were copied once from their persons (settings_notifications.add_recipients).
RECIPIENTS_ADDED = "notifications_recipients_v1"
ROOM_KINDS = ("window", "cold", "sensor", "battery")
HOUSE_PROBLEMS = ("boiler_fault", "e32_offline", "awaiting_confirmation", "frost", "pressure_low")
HOUSE_MAINTENANCE = ("maintenance", "update", "backup", "plan_ready", "season")
HOUSE_KINDS = HOUSE_PROBLEMS + HOUSE_MAINTENANCE
# 1.4.14: "the Hub is ready to plan the heating" never comes while the Hub does not plan: not offered to choose.
HOUSE_SHOWN = tuple(kind for kind in HOUSE_MAINTENANCE if kind != "plan_ready")
# Message kinds that follow the tick of another kind (its key's first part -> the tick).
FOLLOWS = {"e32_back": "e32_offline", "update_ha": "update", "boiler_stop": "boiler_fault"}
# Only for the people of the room who are home now; the others go to them home or not.
HOME_ONLY = frozenset({"window", "cold"})
# The heating problems (heating_problem.ProblemTracker) that are a message here: problem id -> kind.
PROBLEM_KINDS = {"e32_offline": "e32_offline", "awaiting_confirmation": "awaiting_confirmation",
                 "pressure_low": "pressure_low", "room_without_measurement": "sensor"}
COLD_MARGIN_C = 1.0
COLD_SECONDS = 3600
# The battery limit, its one comparison, the kinds and the 24-hour silence are device_battery's (HA-BATTERIES, HC-04).
BATTERY_SECONDS = 30 * 60
BATTERY_REPEAT_S = 7 * 24 * 3600  # once more while it stays low
FROST_SECONDS = 10 * 60
MAINTENANCE_SECONDS = 10 * 60
STOP_LOCK_SECONDS = 30 * 60  # the address lock is a stop once it kept the Hub from controlling this long at a stretch
FAULT_SECONDS = ACTIVE_WARNING_SECONDS  # the heating problem sensor's hold for a warning of the boiler route
# An announced fault code that comes back within this window of leaving is the same episode; it ends once it has stayed
# away this long (NOTIFY-FIX-2 round 3, G4). The same rule as the history of boiler messages, so the figure is read
# from it (boiler_history.WINDOW_SECONDS, 300 s): the phone and the Boiler tab use the same figure for the window. Two
# accepted differences remain: this window pauses from check to check while the display code is not current or has
# no value (the history counts on the clock), and the history splits an episode when the service number changes (here
# the episode is the code). The history's own imports never reach this module, so reading it here adds no import cycle
# (INTEGRATE-149).
FAULT_WINDOW_SECONDS = HISTORY_WINDOW_SECONDS
FROST_COMMANDS = ("frost_minimum", "frost_unconfirmed")
COOLDOWN_SECONDS = 2 * 3600
QUIET_HOURS = (23, 7)     # local time, room messages only
CHECK_INTERVAL = timedelta(seconds=60)
# The people a message can go to: persons and device trackers (groups and on/off helpers say "someone").
PERSON_DOMAINS = ("person", "device_tracker")
# Notify services that are not one phone or app.
NOT_A_PHONE = ("send_message", "persistent_notification")
STORE_VERSION = 1
# hass.data: {entry id: why} of the installations whose notifier does not run (notifier_check, the diagnostics).
NOT_RUNNING = f"{DOMAIN}_notifier_not_running"

# NOTIFY-FIX-1/2: what each kind is judged from. A kind waits only while one of ITS inputs is not current, could not be
# read or has no value, never because another one is stale.
#   hub: the Hub's heating status (HeatingHub.fresh): the rooms, the frost protection, the confirmation, the plan, the
#        season hint, and the room each battery belongs to;
#   problems: the heating problem tracker with the heating advice: the Hub's silence, a room without a measurement, the
#        waiting confirmation and the water pressure item;
#   pressure: the boiler's water pressure of the heating advice's newest sample (HeatingAdviceSensor.latest_pressure),
#        so "no pressure item" says "the pressure is fine" only while a pressure is known;
#   batteries: device_battery's list (battery_rows);
#   display_code, maintenance: the boiler's display code and maintenance message sensors (v1_boiler_fields: unavailable
#        while the Hub is not heard, unknown while it has no value), read from Home Assistant's state; for an OpenTherm
#        boiler its fault flag and its two service signs (v1_ot_fields, the same rules; OPENTHERM below);
#   updates, backup, season: the update entities, the backup Repairs item, the season hint;
#   firmware_update, integration_update: the Hub's own update entity and the Marketplace's update entity of this
#        integration have a state (after a start they may not have one yet: no value, not "no new version");
#   plan: the Hub's heating plan (heating_plan.plan_state: none reported is not "no longer ready").
KIND_INPUTS = {
    "window": ("hub",), "cold": ("hub",), "sensor": ("hub", "problems"), "battery": ("hub", "batteries"),
    "boiler_fault": ("display_code",), "boiler_stop": ("hub",), "e32_offline": ("problems",), "e32_back": ("problems",),
    "awaiting_confirmation": ("hub", "problems"), "frost": ("hub",), "pressure_low": ("problems", "pressure"),
    "maintenance": ("maintenance",), "update": ("updates", "firmware_update"),
    "update_ha": ("updates", "integration_update"), "backup": ("backup",), "plan_ready": ("hub", "plan"),
    "season": ("hub", "season"),
}
# One device of a room (key "kind:room id|device id"): its battery and its silence come from the battery list; the
# room's own "no measurement" (key "sensor:room id") never waits for that list (NOTIFY-FIX-2, F6).
DEVICE_INPUTS = {"sensor": ("hub", "batteries"), "battery": ("hub", "batteries")}
# The log lines (plain English, no personal data). An input that is not current: (what is not current, once it is).
INPUT_WORDS = {"hub": ("the Hub's values are", "they are"), "problems": ("the heating problem list is", "it is"),
               "pressure": ("the boiler's water pressure is", "it is"),
               "batteries": ("the battery list is", "it is"), "display_code": ("the boiler's display code is", "it is"),
               "maintenance": ("the boiler's maintenance message is", "it is"),
               "updates": ("the update list is", "it is"), "backup": ("the backup status is", "it is"),
               "season": ("the season hint is", "it is"), "plan": ("the Hub's heating plan is", "it is"),
               "firmware_update": ("the Hub's software update entity is", "it is"),
               "integration_update": ("the Marketplace's update entity is", "it is")}
READ_WORDS = {"problems": "the heating problems", "batteries": "the batteries", "display_code": "the boiler's display code",
              "maintenance": "the boiler's maintenance message", "updates": "the update entities",
              "backup": "the backup status", "season": "the season hint", "names": "the room names",
              "pressure": "the boiler's water pressure"}
# A message in a log line: its words as the user knows it, never its internal kind (NOTIFY-FIX-2, rule 7). "silent": a
# device of a room that stopped reporting (kind sensor with a device).
KIND_WORDS = {"window": "window open", "cold": "room stays cold", "sensor": "no measurement",
              "silent": "device stopped reporting", "battery": "battery low", "boiler_fault": "boiler fault",
              "boiler_stop": "Hub stopped controlling",
              "e32_offline": "Hub not reporting", "e32_back": "Hub is back",
              "awaiting_confirmation": "waiting for your confirmation", "frost": "a room below 8 °C",
              "pressure_low": "water pressure low", "maintenance": "boiler maintenance", "update": "new Hub software",
              "update_ha": "new Emthera version", "backup": "no recent backup", "plan_ready": "ready to plan",
              "season": "summer mode"}
LOG = "Emthera notifications: "
# Why a message that is due stays away: (level, text); one line per episode (Notifier._note_waiting).
WAIT_TEXT = {
    "quiet_hours": (logging.INFO, 'the "%(words)s" message for a room waits for the morning (quiet hours, '
                                  '%(start)02d:00 to %(end)02d:00)'),
    "cooldown": (logging.INFO, 'the "%(words)s" message waits because the same message went out less than %(hours)d '
                               'hours ago'),
    "nobody_home": (logging.INFO, 'the "%(words)s" message for a room waits until one of its recipients is home'),
    "not_current": (logging.INFO, 'the "%(words)s" message waits because %(input)s not current; it goes out once '
                                  '%(once)s, if its cause still holds'),
    "no_value": (logging.INFO, 'the "%(words)s" message waits because %(subject)s has no value; it goes out once it '
                               'has one, if its cause still holds'),
    "failed": (logging.WARNING, 'the "%(words)s" message could not be written or sent (%(error)s); the other messages '
                                'go on, and it is tried again every minute'),
}
# Boiler messages ticked while the entity they are read from is switched off (disabled): no message can ever come
# (NOTIFY-FIX-2, F8). field -> (the kind, the entity's name as the integration gives it).
SWITCHED_OFF = {"display_code": ("boiler_fault", "Display code"),
                "maintenance_message": ("maintenance", "Maintenance message")}
# 1.4.10 (EISEN-STORINGSMELDING-OPENTHERM-1410): an OpenTherm boiler has no display code and no maintenance message.
# Its fault flag (id 0) is the boiler fault and its two service signs (id 0 bit 6, id 5 bit 0) the maintenance, read
# from their own entities (v1_ot_fields) while the Hub says its boiler is an OpenTherm one (v1_ot_fields.boiler_link).
# Their episode is this word, never a display code: the flag is the fault; the maker's fault code (id 5) is only shown.
OPENTHERM = "opentherm"
OT_FAULT, OT_CODE, OT_SERVICE = "fault", "oem_fault_code", ("service_request", "diagnostic_event")
OFF_TEXT = ('"%(words)s" messages are switched on, but the boiler\'s %(entity)s entity is switched off, so none can be '
            'sent; switch that entity on again to get them')
# Why a message reached no phone (or not every phone): (level, cause).
NO_PHONE = {
    "no_one_ticked": (logging.WARNING, "house messages are on but nobody has 'Also messages about the house'"),
    "no_phone": (logging.WARNING, "a person who gets it has no phone set"),
    "nobody_chosen": (logging.INFO, "its room has nobody chosen to receive it"),
    "no_phones": (logging.WARNING, "nobody has a phone set"),
    "service_missing": (logging.WARNING, "the phone chosen for a person is no longer in Home Assistant"),
    "call_failed": (logging.WARNING, "sending it to a phone failed (%(error)s)"),
}
# hass.data: the entry ids whose set-up already said why its notifier does not run (one line per set-up, F7).
NOT_RUNNING_SAID = f"{DOMAIN}_notifier_not_running_said"
NOT_RUNNING_WORDS = {"not_a_hub_installation": "it is not set up as a Hub installation",
                     "no_control_route": "its connection to the Hub is not running",
                     "setup_failed": "starting the notifier failed",
                     "not_started": "the notifier was not started"}

TITLE = {
    "en": {
        "window": "Window open in {room}",
        "door": "Door open in {room}",
        "cold": "{room} stays cold",
        "battery": "Battery low in {room}",
        "silent": "{device} stopped reporting",
        "boiler_fault": "Boiler fault {display_code}",
        "boiler_stop": "The Hub stopped controlling your boiler",
        "e32_back": "The Hub is back",
        "awaiting_confirmation": "The Hub waits for your confirmation",
        "frost": "A room is below 8 °C",
        "maintenance": "Boiler maintenance {display_code}",
        "maintenance_ot": "Boiler maintenance",
        "update": "New Hub software {version}",
        "update_ha": "New Emthera version {version}",
        "backup": "No recent backup of the Hub settings",
        "plan_ready": "The Hub can control by its own plan",
        "season": "Summer mode",
    },
    "nl": {
        "window": "Raam open in {room}",
        "door": "Deur open in {room}",
        "cold": "{room} blijft koud",
        "battery": "Batterij bijna leeg in {room}",
        "silent": "{device} meldt niets meer",
        "boiler_fault": "Ketelstoring {display_code}",
        "boiler_stop": "De Hub is gestopt met regelen",
        "e32_back": "De Hub is weer bereikbaar",
        "awaiting_confirmation": "De Hub wacht op je bevestiging",
        "frost": "Een ruimte is onder 8 °C",
        "maintenance": "Onderhoud ketel {display_code}",
        "maintenance_ot": "Onderhoud ketel",
        "update": "Nieuwe Hub-software {version}",
        "update_ha": "Nieuwe versie van Emthera {version}",
        "backup": "Geen recente back-up van de Hub-instellingen",
        "plan_ready": "De Hub kan volgens zijn plan regelen",
        "season": "Zomerstand",
    },
}
TEXT = {
    "en": {
        "window": "A window in {room} is open, so the heating there is paused. It starts again once the window "
                  "is closed.",
        "door": "A door in {room} is open, so the heating there is paused. It starts again once the door is "
                "closed.",
        "cold": "{room} is at {temperature} °C while you want {target} °C, and has been too cold for over an hour. "
                "Check that the radiators or the floor get warm.",
        # 1.4.2: one sentence per kind of device ({level}: LEVEL, the percentage or "low").
        "battery_thermometer": "The battery of the thermometer {device} in {room} {level}. Replace it soon, so the "
                               "Hub keeps measuring this room.",
        "battery_valve": "The battery of the radiator valve {device} in {room} {level}. Replace it soon, so the valve "
                         "keeps working.",
        "battery_contact": "The battery of the window or door contact {device} in {room} {level}. Replace it soon, so "
                           "the heating keeps pausing while a window or door is open.",
        "battery_setting_device": "The battery of {device} in {room} {level}. Replace it soon, so "
                                  "you can keep setting the room's temperature with it.",
        "battery_temperature_source": "The battery of the thermometer {device} in {room} {level}. Replace it soon, so "
                                      "the room keeps its temperature measurement.",
        "battery_gateway": "The battery of the gateway {device} in {room} {level}. Replace it soon, so the devices "
                           "behind it keep working.",
        # A device with a battery that usually reports and has been silent for a day (kind sensor).
        "silent_thermometer": "The thermometer {device} in {room} has not reported for 24 hours, so its battery is "
                              "probably empty.",
        "silent_valve": "The radiator valve {device} in {room} has not reported for 24 hours, so its battery is "
                        "probably empty.",
        "silent_contact": "The window or door contact {device} in {room} has not reported for 24 hours, so its "
                          "battery is probably empty.",
        "silent_setting_device": "{device}, which you set {room} with, has not reported for 24 hours, so its battery "
                                 "is probably empty.",
        "silent_temperature_source": "The thermometer {device} in {room} has not reported for 24 hours, so its "
                                     "battery is probably empty.",
        "silent_gateway": "The gateway {device} in {room} has not reported for 24 hours, so its battery is probably "
                          "empty.",
        "boiler_fault": "The boiler reports a fault, code {display_code}: {meaning}",
        # 1.4.10: an OpenTherm boiler, with or without its maker's fault code; there is no list of those codes.
        "boiler_fault_ot": "The boiler reports a fault.",
        "boiler_fault_ot_code": "The boiler reports a fault, number from the boiler: {display_code}. Look at the "
                                "boiler's display.",
        # EISEN-KETEL-IN-STORING-1414: in place of the sentences above while the boiler is not heating and the Hub asks for heat.
        "boiler_fault_cold": "Your boiler has a fault and is not heating your home now.",
        "boiler_fault_cold_ot_code": "Your boiler has a fault and is not heating your home now. Look at the boiler's "
                                     "display.",
        # KLEIN-8 punt 1 and 5: the Hub stopped controlling (boiler_stop_why); all but the last sentence are the screens' own.
        "boiler_stop_foreign": "The Hub has stopped, because another thermostat also asked your boiler for heat. The Hub "
                               "is not heating your house now. Open Emthera to see what you can do.",
        "boiler_stop_readback": "The Hub has stopped, because your boiler twice did not do what the Hub asked. The Hub "
                                "is not heating your house now. Open Emthera to see what you can do.",
        "boiler_stop_address": "Another device on your boiler uses the same address as the Hub. So the Hub asks your boiler "
                               "for no heat now. Not even if it gets colder than 8 °C in the house.\n\nOpen Emthera to see "
                               "what you can do.",
        "boiler_stop_kept_burning": "Your boiler kept burning while the Hub asked for no heat. The Hub asks the boiler for "
                                    "nothing, even if a room drops below 8 °C.\n\nIs the boiler still burning? Then switch "
                                    "it off on the boiler itself, or pull its plug out of the socket.\n\nOpen Emthera to see what you can do.",
        "e32_back": "The Hub is reachable again and sends its values to Home Assistant.",
        "frost": "A room has cooled below 8 °C, so the Hub asks the boiler for heat. Check for an open window "
                 "and that the heating works.",
        # R13 A4: the request for 8 °C stands, but the boiler is sent nothing (the lock, no answer, waiting for the confirmation).
        "frost_unsent": "A room has cooled below 8 °C, and the Hub is not asking your boiler for heat now. Open the Hub "
                        "page. It tells you what you can do.",
        "maintenance": "Your boiler asks for service ({display_code}). Make an appointment with your installer.",
        "maintenance_ot": "Your boiler asks for service. Make an appointment with your installer.",
        "update": "A new version of the Hub software is available ({version}). Install it from Settings > Updates "
                  "when it suits you.\n\nThe Hub keeps controlling the boiler afterwards. It asks you "
                  "to confirm again only if the boiler, the connection or the conditions changed.",
        "update_ha": "A new version of the Emthera integration is available ({version}). Install it from "
                     "the Marketplace (Settings > Updates) when it suits you.",
        "backup": "Home Assistant could not back up the Hub settings for more than 3 days (last backup: {last}). "
                  "Check that the Hub is on and its web page opens, and that its password in Home Assistant is "
                  "still right; then press Back up Hub settings now on the Hub device.",
        "plan_ready": "The Hub's predictions for {room} have been good for a week. To let it plan the heating, press "
                      "Let the Hub plan the heating under Today's plan on the Emthera dashboard (Learning), or "
                      "leave it as it is.",
        "season_on": "Five days above 17 °C outside on average. Switch summer mode on?",
        "season_off": "It is getting colder. Switch summer mode off?",
    },
    "nl": {
        "window": "In {room} staat een raam open, dus de verwarming daar is gepauzeerd. Die gaat weer aan zodra "
                  "het raam dicht is.",
        "door": "In {room} staat een deur open, dus de verwarming daar is gepauzeerd. Die gaat weer aan zodra de "
                "deur dicht is.",
        "cold": "In {room} is het {temperature} °C, terwijl je {target} °C wilt, en dat al meer dan een uur. Kijk "
                "of de radiatoren of de vloer warm worden.",
        "battery_thermometer": "De batterij van de thermometer {device} in {room} {level}. Vervang hem binnenkort, "
                               "dan blijft de Hub deze ruimte meten.",
        "battery_valve": "De batterij van de radiatorkraan {device} in {room} {level}. Vervang hem binnenkort, dan "
                         "blijft de kraan werken.",
        "battery_contact": "De batterij van het raam- of deurcontact {device} in {room} {level}. Vervang hem "
                           "binnenkort, dan blijft de verwarming pauzeren als er een raam of deur openstaat.",
        "battery_setting_device": "De batterij van {device} in {room} {level}. Vervang hem "
                                  "binnenkort, dan kun je de temperatuur van de ruimte ermee blijven instellen.",
        "battery_temperature_source": "De batterij van de thermometer {device} in {room} {level}. Vervang hem "
                                      "binnenkort, dan blijft de ruimte haar temperatuur meten.",
        "battery_gateway": "De batterij van de gateway {device} in {room} {level}. Vervang hem binnenkort, dan blijven "
                           "de apparaten erachter werken.",
        "silent_thermometer": "De thermometer {device} in {room} meldt al 24 uur niets, dus de batterij is "
                              "waarschijnlijk leeg.",
        "silent_valve": "De radiatorkraan {device} in {room} meldt al 24 uur niets, dus de batterij is waarschijnlijk "
                        "leeg.",
        "silent_contact": "Het raam- of deurcontact {device} in {room} meldt al 24 uur niets, dus de batterij is "
                          "waarschijnlijk leeg.",
        "silent_setting_device": "{device}, waarmee je {room} instelt, meldt al 24 uur niets, dus de batterij is "
                                 "waarschijnlijk leeg.",
        "silent_temperature_source": "De thermometer {device} in {room} meldt al 24 uur niets, dus de batterij is "
                                     "waarschijnlijk leeg.",
        "silent_gateway": "De gateway {device} in {room} meldt al 24 uur niets, dus de batterij is waarschijnlijk "
                          "leeg.",
        "boiler_fault": "De ketel meldt een storing, code {display_code}: {meaning}",
        "boiler_fault_ot": "De ketel meldt een storing.",
        "boiler_fault_ot_code": "De ketel meldt een storing, getal van de ketel: {display_code}. Kijk op het display "
                                "van de ketel.",
        "boiler_fault_cold": "Je ketel staat in storing en verwarmt je huis nu niet.",
        "boiler_fault_cold_ot_code": "Je ketel staat in storing en verwarmt je huis nu niet. Kijk op het display van de "
                                     "ketel.",
        "boiler_stop_foreign": "De Hub is gestopt, want een andere thermostaat vroeg je ketel ook om warmte. De Hub "
                               "maakt je huis nu niet warm. Open Emthera en kijk wat je kunt doen.",
        "boiler_stop_readback": "De Hub is gestopt, want je ketel deed twee keer niet wat de Hub vroeg. De Hub maakt je "
                                "huis nu niet warm. Open Emthera en kijk wat je kunt doen.",
        "boiler_stop_address": "Een ander apparaat aan je ketel gebruikt hetzelfde adres als de Hub. Daarom vraagt de Hub "
                               "je ketel nu geen warmte. Ook niet als het in huis kouder wordt dan 8 °C.\n\nOpen Emthera en "
                               "kijk wat je kunt doen.",
        "boiler_stop_kept_burning": "Je ketel bleef branden terwijl de Hub geen warmte vroeg. De Hub vraagt de ketel niets, "
                                    "ook niet als een ruimte onder 8 °C komt.\n\nBrandt de ketel nog door? Zet hem dan op "
                                    "de ketel zelf uit, of haal zijn stekker uit het stopcontact.\n\nOpen Emthera en kijk wat je kunt doen.",
        "e32_back": "De Hub is weer bereikbaar en stuurt zijn waarden weer naar Home Assistant.",
        "frost": "Een ruimte is afgekoeld tot onder 8 °C, dus de Hub vraagt de ketel om warmte. Kijk of er "
                 "een raam openstaat en of de verwarming werkt.",
        "frost_unsent": "Een ruimte is afgekoeld tot onder 8 °C, en de Hub vraagt je ketel nu geen warmte. Open de pagina "
                        "van de Hub. Daar staat wat je kunt doen.",
        "maintenance": "Je ketel vraagt om onderhoud ({display_code}). Maak een afspraak met je installateur.",
        "maintenance_ot": "Je ketel vraagt om onderhoud. Maak een afspraak met je installateur.",
        "update": "Er is een nieuwe versie van de Hub-software ({version}). Installeer hem via Instellingen "
                  "> Updates als het je uitkomt.\n\nDe Hub blijft de ketel daarna regelen. Hij vraagt "
                  "alleen opnieuw om bevestiging als de ketel, de aansluiting of de voorwaarden veranderd zijn.",
        "update_ha": "Er is een nieuwe versie van de Emthera-integratie ({version}). Installeer hem via "
                     "de Marketplace (Instellingen > Updates) als het je uitkomt.",
        "backup": "Home Assistant kon al meer dan 3 dagen geen back-up van de Hub-instellingen maken (laatste "
                  "back-up: {last}). Controleer of de Hub aan staat en zijn webpagina opent, en of zijn wachtwoord "
                  "in Home Assistant nog klopt; druk daarna op Nu een back-up van de Hub maken op het Hub-apparaat.",
        "plan_ready": "De voorspellingen van de Hub voor {room} zijn al een week goed. Wil je dat hij de verwarming "
                      "plant, druk dan op Laat de Hub de verwarming plannen bij Plan voor vandaag op het "
                      "Emthera-dashboard (Leren), of laat het zoals het is.",
        "season_on": "Al vijf dagen gemiddeld boven 17 °C buiten. Zomerstand aanzetten?",
        "season_off": "Het wordt kouder. Zomerstand uitzetten?",
    },
}
# The battery's level in a battery sentence: its percentage, or "low" for a device that only says low or not.
LEVEL = {"en": {"pct": "is at {battery} %", "low": "is low"},
         "nl": {"pct": "staat op {battery} %", "low": "is bijna leeg"}}
# The title of a persistent notification (no phone chosen): the product name first, as the insight notes do.
PERSISTENT_TITLE = "Emthera: {title}"
# The kinds whose cause can change inside one open episode: their notification in Home Assistant follows the words of
# the cause as it is now (E2E-FAULT-1; the Hub heard without values, then not heard, or the reverse; a stop's reason).
CURRENT_WORDS = ("e32_offline:", "frost:", "boiler_stop:")


def _words_known(key, values):
    """Whether these values of an open episode of CURRENT_WORDS name its cause (it can hold while its cause is not known)."""
    return key == "frost:" or values.get("stop" if key == "boiler_stop:" else "problem") is not None


# -- the settings ------------------------------------------------------------------------------------------------

# The house while nothing was ever saved under Notifications (EISEN-KETEL-IN-STORING-1414 A6).
DEFAULT_HOUSE = {"on": True, "kinds": ["boiler_fault"]}


def notification_options(entry):
    """{"phones": {person: notify service}, "house_people": [person], "house": {"on", "kinds"},
    "rooms": {room id: {"on", "kinds", "recipients"?}}}.

    Nothing ever saved: the house is on with only ``boiler_fault`` chosen (EISEN-KETEL-IN-STORING-1414 A6, A7). A saved
    choice stays as it is (A8). Unknown or invalid values fall back to: off, every kind chosen once it is switched on,
    nobody with the tick "Also messages about the house". A room's ``recipients`` (1.4.2) is kept only when it is a
    list (of person and device tracker ids, each once, in the chosen order); absent: never chosen (everyone with a
    phone).
    """
    options = getattr(entry, "options", None) or {}
    raw = options.get(CONF_NOTIFICATIONS) if CONF_NOTIFICATIONS in options else {"house": DEFAULT_HOUSE}
    raw = raw if type(raw) is dict else {}
    phones = raw.get("phones") if type(raw.get("phones")) is dict else {}
    out = {"phones": {person: service for person, service in phones.items()
                      if type(person) is str and person.split(".")[0] in PERSON_DOMAINS
                      and type(service) is str and service and "." not in service},
           "house_people": [], "house": _switch(raw.get("house"), HOUSE_KINDS), "rooms": {}}
    ticked = raw.get("house_people") if type(raw.get("house_people")) is list else []
    out["house_people"] = sorted({p for p in ticked if type(p) is str and p.split(".")[0] in PERSON_DOMAINS})
    rooms = raw.get("rooms") if type(raw.get("rooms")) is dict else {}
    for room_id, value in rooms.items():
        if type(room_id) is str and room_id:
            out["rooms"][room_id] = _switch(value, ROOM_KINDS)
            chosen = value.get("recipients") if type(value) is dict else None
            if type(chosen) is list:
                out["rooms"][room_id]["recipients"] = _people_ids(chosen)
    return out


def _people_ids(values):
    """The person and device tracker ids of a list, each once, in their order."""
    return list(dict.fromkeys(p for p in values if type(p) is str and p.split(".")[0] in PERSON_DOMAINS
                              and "." in p))


def _switch(value, kinds):
    value = value if type(value) is dict else {}
    chosen = value.get("kinds")
    chosen = [k for k in kinds if k in chosen] if type(chosen) is list else list(kinds)
    return {"on": value.get("on") is True, "kinds": chosen}


def anything_on(settings):
    return settings["house"]["on"] or any(room["on"] for room in settings["rooms"].values())


def enabled(settings, kind, room_id):
    """Whether a message of this kind for this room ("" for the house) is switched on."""
    if room_id:
        room = settings["rooms"].get(room_id)
        return room is not None and room["on"] and kind in room["kinds"]
    house = settings["house"]
    return house["on"] and FOLLOWS.get(kind, kind) in house["kinds"]


def with_room(settings, room_id, on, kinds):
    rooms = dict(settings["rooms"])
    before = rooms.get(room_id) or {}
    rooms[room_id] = {"on": bool(on), "kinds": [k for k in ROOM_KINDS if k in kinds],
                      **({"recipients": list(before["recipients"])} if "recipients" in before else {})}
    return {**settings, "rooms": rooms}


def with_recipients(settings, room_id, people):
    """The settings with a room's own recipients (a list; None: never chosen, so everyone with a phone)."""
    rooms = dict(settings["rooms"])
    room = dict(rooms.get(room_id) or {"on": False, "kinds": list(ROOM_KINDS)})
    if people is None:
        room.pop("recipients", None)
    else:
        room["recipients"] = _people_ids(people)
    rooms[room_id] = room
    return {**settings, "rooms": rooms}


def room_choice(settings, room_id):
    """A room's own recipients (a list, maybe empty), or None when it never had a list (everyone with a phone)."""
    room = settings["rooms"].get(room_id) or {}
    return list(room["recipients"]) if type(room.get("recipients")) is list else None


def with_house(settings, on, kinds):
    return {**settings, "house": {"on": bool(on), "kinds": [k for k in HOUSE_KINDS if k in kinds]}}


def with_house_person(settings, person, on):
    """The tick "Also messages about the house" of one person."""
    people = set(settings.get("house_people") or [])
    (people.add if on else people.discard)(person)
    return {**settings, "house_people": sorted(people)}


def with_phone(settings, person, service):
    phones = dict(settings["phones"])
    if service:
        phones[person] = service
    else:
        phones.pop(person, None)
    return {**settings, "phones": phones}


@callback
def save_notifications(hass, entry, settings):
    """Store the settings without a reload; the notifier reads them on its next check. A list chosen from 1.4.1 on
    offers the message ``season``, so it carries the marker SEASON_ADDED: the one-time migration never touches it;
    from 1.4.2 on a room's recipients are its own (RECIPIENTS_ADDED: their one-time copy never runs again)."""
    from .energy_input import ENERGY_ONLY_UPDATE
    if (entry.options or {}).get(CONF_NOTIFICATIONS) == settings:
        return False
    options = {**entry.options, CONF_NOTIFICATIONS: settings, SEASON_ADDED: True, RECIPIENTS_ADDED: True}
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if state is not None:
        state[ENERGY_ONLY_UPDATE] = dict(options)  # the same no-reload marker as the comfort settings
    if not hass.config_entries.async_update_entry(entry, options=options) and state is not None:
        state.pop(ENERGY_ONLY_UPDATE, None)
    if state is not None and (notifier := state.get("notifier")) is not None:
        notifier.evaluate()
    return True


# -- the people ----------------------------------------------------------------------------------------------------


def room_people(entry, room_id):
    """The persons of a room (Configure → Rooms → the room → Persons, its presence) who can get a message: what the
    one-time copy of 1.4.2 puts in the room's own recipients (settings_notifications.add_recipients)."""
    from .e32_comfort import room_persons
    return [p for p in room_persons(entry, room_id) if p.split(".")[0] in PERSON_DOMAINS]


def house_people(hass, entry):
    """Everyone a phone can be chosen for: every person in Home Assistant, the people of the house and rooms, and
    the rooms' recipients Home Assistant still knows."""
    from .e32_comfort import comfort_options, people_of
    settings = notification_options(entry)
    people = {p for p in people_of(comfort_options(entry)) if p.split(".")[0] in PERSON_DOMAINS}
    people.update(state.entity_id for state in hass.states.async_all("person"))
    people.update(settings["phones"])
    for room in settings["rooms"].values():
        people.update(p for p in room.get("recipients") or () if person_found(hass, p))
    return sorted(people)


def person_found(hass, person):
    """Whether Home Assistant still knows a person or device tracker (its state, or its registry record while it
    starts): a removed one is skipped as a recipient (HC-15)."""
    if hass.states.get(person) is not None:
        return True
    from homeassistant.helpers import entity_registry as er
    return er.async_get(hass).async_get(person) is not None


def recipients(kind, room_id, people, phones, home, found=None):
    """(people, notify services, persistent) of one message, or None to wait (nobody of the room is home).

    ``people``: for a room its own recipients (a list: exactly those, empty: nobody, so it shows in Home Assistant
    only; None: never chosen, everyone with a phone); for the house the persons with the tick "Also messages about the
    house" (empty: nobody, so it shows in Home Assistant only, except a boiler fault and the Hub's stop: everyone with a phone); ``phones``: {person: service}; ``home(person)``: True
    while that person is home; ``found(person)``: False for a person Home Assistant no longer knows, who is skipped
    for a room (HC-15: never a message that waits for good; when nobody chosen is left, everyone with a phone gets it).
    ``persistent``: someone it is for has no phone, or nobody is known at all; the message then also shows in Home
    Assistant.
    """
    found = found or (lambda person: True)
    if not room_id:
        chosen = list(people or ())
        if not chosen and FOLLOWS.get(kind, kind) == "boiler_fault":  # A9: nobody ticked, so everyone with a phone
            chosen = [p for p in phones if found(p)]
    else:
        chosen = [p for p in (phones if people is None else people) if found(p)]
        if people and not chosen:  # everyone chosen is gone
            chosen = [p for p in phones if found(p)]
    if kind in HOME_ONLY and chosen:
        chosen = [p for p in chosen if home(p)]
        if not chosen:
            return None
    services = list(dict.fromkeys(phones[p] for p in chosen if p in phones))
    return chosen, services, not chosen or any(p not in phones for p in chosen)


def quiet(local):
    """Between 23:00 and 07:00 local time: room messages wait."""
    start, end = QUIET_HOURS
    return local.hour >= start or local.hour < end


# -- what holds now ------------------------------------------------------------------------------------------------


def _number(value, low=-40, high=85):
    from .heating_link import number
    return number(value, low, high)


def frost_protection(hub):
    """Whether the E32 heats against frost now (its active-control command, ActiveHeatGuard)."""
    active = getattr(hub, "active", None)
    if type(active) is not dict:
        status = getattr(hub, "status", None)
        active = status.get("active") if type(status) is dict else None
    command = active.get("command") if type(active) is dict else None
    return (type(command) is dict and command.get("why") in FROST_COMMANDS
            and (_number(command.get("flow_c"), 1, 90) or 0) > 0)


def frost_state(hub):
    """R13 round 3 (A4): None while no message about 8 °C is due, else its values: ``{"unsent": True}`` when the Hub asks the boiler
    nothing now, else ``{}``.

    A Hub of 1.4.13 says it itself (``request.frost_wanted``, always there, true or false): it decides, in every state of the guard
    (the lock, no answer, waiting for the confirmation, plain heating). The sentence of A4 only when the member is true and the boiler
    is sent nothing (``request.sent_flow_c`` empty or 0). A Hub without the member (1.4.12) is as it was: the reasons of the active
    command (``frost_protection``) and always the sentence of 1.4.12."""
    status = getattr(hub, "status", None)
    request = status.get("request") if type(status) is dict else None
    if type(request) is dict and type(request.get("frost_wanted")) is bool:
        if not request["frost_wanted"]:
            return None
        sent = request.get("sent_flow_c")  # a Hub of 1.4.13 always has the member
        return {"unsent": True} if sent is None or (type(sent) in (int, float) and sent == 0) else {}
    return {} if frost_protection(hub) else None


def boiler_fault(state):
    """{code, meaning, advice} while the display code sensor's state is a fault (display_codes.FAULTS), else None."""
    from .display_codes import FAULTS
    if state is None or state.state in ("unknown", "unavailable", ""):
        return None
    attributes = state.attributes
    if attributes.get("severity") not in FAULTS:
        return None
    return {"code": state.state, "meaning": attributes.get("meaning") or "", "advice": attributes.get("advice") or ""}


def ot_fault(flag, code):
    """The boiler fault of an OpenTherm boiler, in the form boiler_fault gives it of an EMS one: while its fault flag
    (id 0) is on, {code: OPENTHERM (its episode), oem_code: its maker's fault code as the boiler gives it, "" without
    one}, else None. Never a meaning: there is no list of the makers' codes (EISEN-STORINGSMELDING-OPENTHERM-1410 S1)."""
    if flag is None or flag.state != "on":
        return None
    return {"code": OPENTHERM, "oem_code": oem_code(code), "meaning": "", "advice": ""}


def oem_code(state):
    """The maker's fault code (id 5, low byte: 1..255) as the boiler gives it, as text; "" without a current one. 0 is
    no code (the lead's decision, 7 December 2026): the sentence without a code; 255 and every other code literally."""
    try:
        value = float(state.state) if state is not None else None
    except (TypeError, ValueError):
        return ""
    return str(int(value)) if value is not None and value.is_integer() and 1 <= value <= 255 else ""


def maintenance_code(state):
    """The boiler's maintenance code ("H01".."H99") while its maintenance message sensor shows one, else None."""
    if state is None or type(state.state) is not str:
        return None
    code = state.state.strip().upper()
    return code if len(code) == 3 and code[0] == "H" and code[1:].isdigit() and code != "H00" else None


def new_version(state):
    """The newer version an update entity offers while it is on (a new version available), else None."""
    if state is None or state.state != "on":
        return None
    version = state.attributes.get("latest_version")
    return version if type(version) is str and version.strip() else None


def integration_update(state):
    """Whether an update entity of another integration (the Marketplace) is the one of this integration itself.

    The Marketplace names its update entity after the repository (Emthera from the repository dielessen/emthera-ha,
    OpenThermostat from the old repository) and gives it the picture of the integration's domain, so either the title or
    the picture recognises it: the new repository is a different one from the old one, and the old entry may still be there."""
    title = state.attributes.get("title") or state.attributes.get("friendly_name") or ""
    compact = title.lower().replace(" ", "") if type(title) is str else ""
    picture = state.attributes.get("entity_picture")
    domains = ("/integration/emthera/", "/integration/open_thermostat/")
    return "emthera" in compact or "openthermostat" in compact or (type(picture) is str and any(d in picture for d in domains))


# -- the batteries (1.4.2) ---------------------------------------------------------------------------------------------


def battery_rows(hass, entry, hub, limit=None):
    """Every battery of the installation: device_battery.collect's rows ({id, name, room, room_name, kind, pct, low,
    reported_at, source, entity_id}; ``low`` with the limit applied). A Home Assistant device whose battery entity is
    unavailable has no ``reported_at``; its ``unavailable_since`` (device_battery.battery_of) is added as
    ``silent_since``, so "unavailable for 24 hours" is a silence too."""
    from .device_battery import battery_of, collect
    rows = collect(hass, entry, hub, limit=limit)
    for row in rows:
        if row.get("source") == "home_assistant" and row.get("reported_at") is None and row.get("entity_id"):
            found = battery_of(hass, row["entity_id"])
            if found and found.get("unavailable_since"):
                row["silent_since"] = found["unavailable_since"]
    return rows


def _when(value):
    """Unix seconds of an ISO time (``reported_at``), or None."""
    from homeassistant.util import dt as dt_util
    moment = dt_util.parse_datetime(value) if type(value) is str else None
    return moment.timestamp() if moment is not None and moment.tzinfo is not None else None


def key_parts(key):
    """(kind, room id, device id or "") of a message key "kind:room id" or "kind:room id|device id"."""
    kind, rest = key.split(":", 1)
    room_id, _, device = rest.partition("|")
    return kind, room_id, device


def key_inputs(key):
    """The inputs (KIND_INPUTS, DEVICE_INPUTS) a message key is judged from."""
    kind, _room_id, device = key_parts(key)
    return DEVICE_INPUTS[kind] if device and kind in DEVICE_INPUTS else KIND_INPUTS.get(kind, ("hub",))


def words(key):
    """A message key in a log line: its words (KIND_WORDS), never its kind, room or device."""
    kind, _room_id, device = key_parts(key)
    return KIND_WORDS.get("silent" if kind == "sensor" and device else kind, "Emthera")


def _address_locked(hub):
    active = hub.status.get("active") if type(hub.status) is dict else None
    warnings = active.get("warnings") if type(active) is dict else None
    return type(warnings) is list and "address_in_use" in warnings


def _lock_holds_the_hub(hub):
    """Whether the address lock keeps a Hub from controlling that controlled before it. The guard holds the boiler; or the Hub
    restarted and keeps the takeover of before (``arming`` with a restored confirmation); or it asks for a new confirmation
    of that takeover (``reconfirm_required``: under the lock it cannot recognise the boiler, so 15 minutes after a restart);
    or its stop cannot go out while it keeps the takeover (``stopping``; one the owner or another thermostat ended has no
    confirmation). Not a Hub that watches, tries, or was never confirmed (on another address its state is then "shadow"
    while ``should_control`` is true)."""
    from .heating_problem import only_watched
    if not _address_locked(hub) or hub.status.get("mode") != "active" or only_watched(hub):
        return False
    active = hub.status["active"]
    state, confirmation = active.get("state"), active.get("confirmation")
    held = type(confirmation) is dict
    return (state in ("active", "stopped_measurement_lost")
            or state == "arming" and held and confirmation.get("restored") is True
            or state == "awaiting_confirmation" and active.get("reconfirm_required") is True
            or state == "stopping" and held)


def _thermostat_ended_it(hub):
    """Another thermostat ended the takeover, and the state of now says so too: the reason (``setup.takeover_ended``) was
    read in this state (hub_reads) and the Hub neither holds nor waits for a confirmation. The guard itself is in
    ``blocked_foreign_controller`` at most for a moment: it goes on to ``stopping`` and ``shadow``."""
    from .heating_problem import awaiting_confirmation, ended_by_thermostat
    active = hub.status.get("active")
    return (ended_by_thermostat(hub) and hub.takeover_end_boots == hub.boots and not awaiting_confirmation(hub)
            and type(active) is dict and type(active.get("confirmation")) is not dict)


def boiler_stop_why(hub, lasted):
    """Why the Hub stopped controlling the boiler without beginning again by itself, or None (EISEN-KLEIN-8-1414 punt 5):
    "kept_burning" (it gave the boiler back), "foreign" or "readback" (the EMS+ route's stop; "foreign" also for another
    thermostat that ended the takeover) or "address" (``lasted``: the lock held the Hub for STOP_LOCK_SECONDS, from the
    telemetry alone; or it waits for "Control again", which only the web interface says, with the password)."""
    from .heating_problem import kept_burning
    from .resume import current
    if kept_burning(hub):
        return "kept_burning"
    if stopped := hub_stopped(hub.status):
        return stopped
    if _thermostat_ended_it(hub):
        return "foreign"
    doc = current(hub)
    waits_for_press = bool(doc and doc["lock"] and doc["lock"]["waits"] == "button")
    return "address" if (lasted or waits_for_press) and _lock_holds_the_hub(hub) else None


def boiler_stop_unknown(hub):
    """Whether an open stop cannot be called over: the lock still stands (it may be disturbed again, or its document is not
    read yet), or the Hub does not control and why the takeover ended is not read yet (since the start of Home Assistant or
    of the Hub, or since its state changed)."""
    if _address_locked(hub):
        return True
    return (hub.status.get("mode") == "active" and not hub_controls_boiler(hub.status)
            and getattr(hub, "plan", None) is not None and hub.takeover_end_boots != hub.boots)


class NotificationRules:
    """Which messages are due: when each cause started and which messages went out. Pure, so the tests can
    drive it with fake clocks (``now``: monotonic seconds as the hub's clock; ``wall``: unix seconds;
    ``local``: the local time of day)."""

    def __init__(self, sent=None, open_keys=(), episodes=None, announced=None):
        self.since = {}         # key -> since its cause holds (frost, fault per code, battery, maintenance per code)
        self.gone = {}          # open key -> since its cause is gone on current readings (the fault's window)
        self.paused = {}        # (clock, key) -> since its input is away: the clock pauses (_pause)
        self.checked_at = None  # the hub clock of the last check (found)
        self.fault_seen = None  # the hub clock of the last check that read the announced fault code
        self.cold = {}          # room id -> (target, since it is too cold for that target)
        self.before = {}        # room id -> its target before a pause (did it want heat?)
        self.low = set()        # battery keys whose device's battery is low (device_battery.is_low / recovered)
        self.sent = dict(sent or {})   # key -> unix time of its last message
        self.open = set(open_keys)     # keys whose message went out and whose cause still holds
        self.last = {key: {} for key in self.open}  # what held at the last check
        self.fresh = None       # the E32's values were current at the last check (None: no check yet)
        self.stale = set()      # the inputs (KIND_INPUTS) that were not current or not readable at the last check
        self.blank = set()      # the inputs that had no value at the last check (no value is not "no fault")
        # key -> values of every cause that held at the last check, whether it held long enough or not: an open episode
        # whose cause holds is the same episode (settle).
        self.holding = {}
        self.unknown = {}       # key -> the first of its inputs that was not current or had no value at the last check
        # The "Hub is back" message is due (its silence ended) and did not go out yet: tried at every check until it is
        # sent, or until the Hub's silence holds again (the news is no longer true).
        self.back = False
        self.waiting = {}       # key -> why its message, due at the last check, did not go out (quiet_hours, cooldown, ...)
        # key -> the episode of its open message (the maintenance code): another one is a new message.
        self.episodes = {k: v for k, v in (episodes or {}).items() if k in self.open}
        # key -> the version whose "new version" message went out: never again for that version.
        self.announced = dict(announced or {})

    def found(self, hub, problems, fault, now, house=None, batteries=None, limit=DEFAULT_LIMIT, wall=None, stale=(),
              blank=(), moves=None):
        """{key: values} of every cause that holds now as far as it is known; key "kind:room id" ("kind:" for the
        house, "kind:room id|device id" for one device of a room).

        ``house``: what Home Assistant itself knows of the house's maintenance: ``maintenance`` (the boiler's
        maintenance code or None), ``updates`` ({key: version} of the update entities that are on), ``backup`` (the
        placeholders of the backup Repairs item, or None), ``season`` (the hint shown) and ``pressure`` (the boiler's
        water pressure of the heating advice's newest sample, bar, or None). ``batteries``: battery_rows (None: no
        battery known), judged against ``limit``; ``wall``: unix seconds now, for a device's silence. ``stale``: the
        inputs (KIND_INPUTS) that are not current or could not be read now (the Hub's status is one while it is not
        fresh); ``blank``: the inputs that have no value now (a display code or maintenance sensor without a state or
        "unknown", no water pressure known, a backup Repairs item not raised again since the start).

        Each kind is judged from its own inputs (the boiler fault from the display code sensor whatever the Hub's
        status says) and the outcome follows ONE rule, ``_settle``: a restart is not news.
        """
        from .heating_advice import PRESSURE_LOW_BAR, PRESSURE_LOW_HOLD_SECONDS, PRESSURE_PLAUSIBLE_BAR
        from .heating_plan import plan_ready, plan_state
        self.fresh = hub.fresh
        self.stale = set(stale) | (set() if self.fresh else {"hub"})
        self.blank = set(blank) | ({"plan"} if self.fresh and plan_state(hub) is None else set())
        self._pause(now)  # before any hold is judged
        self.holding = {}
        house = house or {}
        found = {}
        for key, values in problems:
            kind = PROBLEM_KINDS.get(key)
            if kind is None:
                continue
            if kind == "e32_offline" and values.get("heard"):
                # The Hub heard but sending no values: the same kind and episode as a silent Hub (its tick, hold,
                # cooldown and "back"), in the words the Heating problem sensor has for that case ("The Hub sends no
                # values"), not "not reporting ... check its power and Wi-Fi" (round 4 follow-up, the lead).
                key, values = "e32_stalled", {}
            room_id = values.get("room_id", "") if kind == "sensor" else ""
            found[f"{kind}:{room_id}"] = {"problem": (key, values), **({"room_id": room_id} if room_id else {})}
        self._silence(hub, now)
        found.update(self._house(house, now))
        found.update(self._fault(fault, now, moves))
        pressure = _number(house.get("pressure"), 0, 6)
        low = pressure is not None and PRESSURE_PLAUSIBLE_BAR <= pressure < PRESSURE_LOW_BAR
        if "pressure_low:" in found or low:
            self.holding["pressure_low:"] = dict(found.get("pressure_low:") or {})
        # Beside the advice's item, the notifier's own hold of that pressure, which pauses while no pressure is known: a
        # drop-out of the boiler's values breaks the advice's 30-minute run (heating_advice.rule_pressure), and that
        # never keeps the message away (round 3).
        if self._missing("pressure_low:") is None and \
                self._held("pressure_low:", low, now, PRESSURE_LOW_HOLD_SECONDS) and "pressure_low:" not in found:
            found["pressure_low:"] = {"problem": ("pressure_low", {"pressure": pressure})}
        if self.fresh:
            self._hub_causes(hub)
            found.update(self._rooms(hub, now))
            if "batteries" not in self.stale:
                found.update(self._batteries(hub, batteries or (), now, limit, wall, found))
            self._stop(hub, found, now)
            frost = frost_state(hub)  # holding and found carry the same value (a start must not change the words)
            if frost is not None:
                self.holding["frost:"] = dict(frost)
            if self._held("frost:", frost is not None, now, FROST_SECONDS):
                found["frost:"] = dict(frost)
            if plan_ready(hub):  # once per readiness: the episode ends when the E32 plans, or checks again
                found["plan_ready:"] = self.holding["plan_ready:"] = {
                    "plan_room": (hub.heating_plan or {}).get("room") or ""}
        return self._settle(found)

    def _settle(self, found):
        """THE rule for every kind alike (NOTIFY-FIX-2): a restart is not news. A start of Home Assistant, a reload,
        the move from the old domain and an update all begin with the open episodes of the store and no clocks; an
        outage of an input mid-run is the same question.

        1. A key whose input is not current or has no value (``unknown``): nothing new is known of it, so what held
           before holds (an open episode is never ended, nothing is sent again) and a new cause waits.
        2. A key held long enough (``found``): it holds.
        3. An open episode whose cause holds now (``holding``, with the same episode): the SAME episode, whatever its
           hold time, so a cause that is true at the first current reading after a start is never a second message.
        4. Anything else ends (``due``: an ended E32 silence is the "Hub is back" message).

        A hold time never counts the time its input was away: it pauses (``_pause``)."""
        self.unknown = {}
        out = {}
        for key in sorted(set(found) | set(self.last) | self.open):
            missing = self._missing(key)
            if missing is not None:
                self.unknown[key] = missing
                if key in self.last or key in self.open:
                    out[key] = self.last.get(key) or {}
            elif key in found:
                out[key] = found[key]
            elif key in self.open and key in self.holding and \
                    self.holding[key].get("episode") in (None, self.episodes.get(key)):
                out[key] = self.holding[key]
        return out

    def _pause(self, now):
        """Rule 3 (NOTIFY-FIX-2 round 3, the lead): a hold PAUSES while its input is away. Every running clock (the
        holds in ``since``, the cold rooms, the time a fault's code has been gone) whose key's input is not current or
        has no value is marked away; once its input is back, the clock moves forward by the time it was away, so the
        time the cause was seen before and after counts and the time away does not. A cause that is not there at the
        first current reading after that ends as before (its hold function)."""
        clocks = [("since", self.since, key, key) for key in self.since] + \
            [("gone", self.gone, key, key) for key in self.gone] + \
            [("cold", self.cold, room_id, f"cold:{room_id}") for room_id in self.cold]
        # Away since the last check that read it: what happened between that check and this one is not known.
        last = self.checked_at if self.checked_at is not None else now
        self.checked_at = now
        for tag, store, name, key in clocks:
            mark = (tag, name)
            if self._missing(key) is not None:
                self.paused.setdefault(mark, last)
            elif mark in self.paused:
                away = now - self.paused.pop(mark)
                value = store[name]
                store[name] = (value[0], value[1] + away) if type(value) is tuple else value + away
        alive = {(tag, name) for tag, _store, name, _key in clocks}
        self.paused = {mark: at for mark, at in self.paused.items() if mark in alive}

    def _fault(self, fault, now, moves=None):
        """The boiler fault (NOTIFY-FIX-2 round 3): its episode is its code, as in the history of boiler messages.
        Each code holds its own FAULT_SECONDS (two codes that alternate never send at each change); a code held after
        another one was announced is news. The announced code that left the display less than FAULT_WINDOW_SECONDS ago
        (an ignition try between two faults) is still the same episode; it ends once it has stayed away for the window.
        An open episode whose code was never stored (a store of 1.4.8 or of this branch before round 3) takes the first
        code it reads as its own (rule 2).

        Round 4 (H3): the window counts from the moment the code LEFT the display, the sensor's own change, as the
        history counts it, not from the first check that saw it gone (``moves``: {"left": {code: t}, "back": {code: t}}
        on the hub's clock, Notifier._display_moved; without them, as before, from the check). A code that came back
        only after its window had run out is a new episode, also when no check saw it gone that long."""
        found = {}
        key = "boiler_fault:"
        code = fault["code"] if fault is not None else None
        current = self._missing(key) is None
        moves = moves or {}
        if current:
            for clock in [k for k in self.since if k.startswith(key) and k != f"{key}{code}"]:
                del self.since[clock]  # another code (or none) on a current reading: its hold starts again
        if fault is not None:
            values = {**fault, "episode": code}
            self.holding[key] = values
            if self._held(f"{key}{code}", True, now, FAULT_SECONDS):
                found[key] = values
        if key not in self.open:
            self.gone.pop(key, None)
            return found
        if not current:
            return found  # nothing new is known: the window pauses with it (_pause)
        opened = self.episodes.get(key)
        if opened is None and code is not None:
            opened = self.episodes[key] = code
        if opened is None or code == opened:
            start, back = self.gone.pop(key, None), moves.get("back", {}).get(opened)
            if start is not None and back is not None and start <= back <= now and back - start >= FAULT_WINDOW_SECONDS:
                self.holding.pop(key, None)  # back only after its window ran out: that episode ended, this is a new one
            else:
                self.fault_seen = now
            return found
        if key not in self.gone:
            left = moves.get("left", {}).get(opened)
            seen = self.fault_seen
            self.gone[key] = left if left is not None and (seen is None or seen <= left) and left <= now else now
        if now - self.gone[key] < FAULT_WINDOW_SECONDS:
            self.holding[key] = {"code": opened, "episode": opened}  # its code left less than the window ago
        return found

    def _missing(self, key):
        """The first input of a key that is not current or has no value now, or None."""
        return next((name for name in key_inputs(key) if name in self.stale or name in self.blank), None)

    def _silence(self, hub, now):
        """The E32's silence holds until its values are current again (NOTIFY-FIX-2 round 3, G3): a heartbeat alone is
        not "back and sends its values", and after a start nothing is known until they are."""
        if not hub.fresh:
            self.holding["e32_offline:"] = {}

    def _hub_causes(self, hub):
        """What holds now of the causes whose hold is the problem tracker's: a room without a measurement (its status,
        before the tracker's 30 minutes) and the waiting confirmation (before its 10 minutes)."""
        from .heating_problem import ROOM_WITHOUT_MEASUREMENT, awaiting_confirmation, first_takeover
        for room_id, room in hub.rooms.items():
            if room.get("status") in ROOM_WITHOUT_MEASUREMENT:
                self.holding[f"sensor:{room_id}"] = {"room_id": room_id}
        if awaiting_confirmation(hub) and not first_takeover(hub):
            self.holding["awaiting_confirmation:"] = {}

    def _stop(self, hub, found, now):
        """The Hub stopped controlling the boiler: at once (the address lock after STOP_LOCK_SECONDS), and one episode while
        it stays stopped (no ``episode`` value: a reason that changes is not a new message). An open episode also holds while
        its end cannot be known yet. Beside the wait for a confirmation: due()."""
        key = "boiler_stop:"
        lasted = self._held(key + "address", _lock_holds_the_hub(hub), now, STOP_LOCK_SECONDS)
        if why := boiler_stop_why(hub, lasted or key in self.open):
            found[key] = self.holding[key] = {"stop": why}
        elif key in self.open and boiler_stop_unknown(hub):
            self.holding[key] = {}

    def _house(self, house, now):
        """The causes Home Assistant itself knows (they hold also while the E32 is silent)."""
        found = {}
        code = house.get("maintenance")
        if self._missing("maintenance:") is None:  # a current reading (else its hold pauses)
            for key in [k for k in self.since if k.startswith("maintenance:") and k != f"maintenance:{code}"]:
                del self.since[key]  # another code (or none): its hold starts again
        if type(code) is str and code:
            self.holding["maintenance:"] = {"code": code, "episode": code}
            if self._held(f"maintenance:{code}", True, now, MAINTENANCE_SECONDS):
                found["maintenance:"] = {"code": code, "episode": code}
        for key, version in (house.get("updates") or {}).items():
            if type(version) is str and version:
                self.holding[key] = {"version": version, "episode": version}  # open until installed (or a newer one)
                if self.announced.get(key) != version:
                    found[key] = {"version": version, "episode": version}
        if type(house.get("backup")) is dict:
            found["backup:"] = self.holding["backup:"] = dict(house["backup"])
        hint = house.get("season")
        if type(hint) is dict:
            # Once per hint (its since_day): open while it holds, never again once its message went out and ended.
            episode = f"{hint['kind']}:{hint['since_day']}"
            self.holding["season:"] = {"hint": hint["kind"], "since_day": hint["since_day"], "episode": episode}
            if "season:" in self.open or self.announced.get("season:") != episode:
                found["season:"] = dict(self.holding["season:"])
        return found

    def _held(self, key, on, now, seconds):
        if not on:
            self.since.pop(key, None)
            return False
        return now - self.since.setdefault(key, now) >= seconds

    def _rooms(self, hub, now):
        from .heating_problem import ROOM_MEASURED
        found, cold = {}, {}
        for room_id, room in hub.rooms.items():
            comfort = room.get("comfort") if type(room.get("comfort")) is dict else {}
            window = comfort.get("window")
            temperature, target = _number(room.get("temperature")), _number(room.get("setpoint"))
            if window != "open" and target is not None:
                self.before[room_id] = target
            key = f"window:{room_id}"
            if room.get("state") == "active" and window == "open":
                before = self.before.get(room_id)
                self.holding[key] = {"room_id": room_id, "opening": "door" if comfort.get("opening") == "door"
                                     else "window"}
                # Only while the room heats: colder than its target before the pause (unknown: yes).
                if key in self.last or temperature is None or before is None or temperature < before:
                    found[key] = dict(self.holding[key])
            if (room.get("status") in ROOM_MEASURED and room.get("demand") is True and window not in ("open", "pending")
                    and temperature is not None and target is not None and temperature < target - COLD_MARGIN_C):
                previous = self.cold.get(room_id)
                rise = previous is not None and target > previous[0]  # its program stepped up: a new hour, a new episode
                since = now if previous is None or rise else previous[1]
                cold[room_id] = (target, since)
                values = {"room_id": room_id, "temperature": temperature, "target": target}
                if not rise:
                    self.holding[f"cold:{room_id}"] = values
                if now - since >= COLD_SECONDS:
                    found[f"cold:{room_id}"] = values
        self.cold = cold
        return found

    def _batteries(self, hub, rows, now, limit, wall, found):
        """One battery message per device of a room whose battery is low for BATTERY_SECONDS (its row's ``low``, or
        is_low with the limit; once low, until ``recovered``: limit + 5), and one "silent" message (kind sensor) per
        device that usually reports and has not for STALE_S (``reported_at``, or ``silent_since`` while unavailable).
        A thermometer whose room has no measurement (its status, ``holding``) is the room's sensor message already. A
        device without a room is never a room message."""
        out, seen = {}, set()
        for row in rows if type(rows) in (list, tuple) else ():
            room_id, device_id = row.get("room"), row.get("id")
            if type(room_id) is not str or room_id not in hub.rooms or type(device_id) is not str or not device_id:
                continue
            kind = row.get("kind") if row.get("kind") in BATTERY_KINDS else "thermometer"
            name = row.get("name") if type(row.get("name")) is str and row.get("name").strip() else device_id
            key = f"battery:{room_id}|{device_id}"
            seen.add(key)
            pct = _number(row.get("pct"), 0, 100)
            if pct is not None:
                low = row.get("low") is True or is_low(pct, limit) or (key in self.low and not recovered(pct, limit))
            elif type(row.get("low")) is bool:
                low = row["low"]
            else:
                low = key in self.low  # nothing reported now (silent): as it was
            (self.low.add if low else self.low.discard)(key)
            values = {"room_id": room_id, "device": name, "kind": kind, "battery": pct}
            if low:
                self.holding[key] = values
            if self._held(key, low, now, BATTERY_SECONDS):
                out[key] = values
            reported = _when(row.get("reported_at")) or _when(row.get("silent_since"))
            room_lost = f"sensor:{room_id}" in found or f"sensor:{room_id}" in self.holding
            silent = (wall is not None and reported is not None and wall - reported >= STALE_S
                      and not (kind in ("thermometer", "temperature_source") and room_lost))
            if silent:
                out[f"sensor:{room_id}|{device_id}"] = self.holding[f"sensor:{room_id}|{device_id}"] = {
                    "room_id": room_id, "device": name, "kind": kind}
        for key in [k for k in self.low if k not in seen]:  # a device that is gone
            self.low.discard(key)
            self.since.pop(key, None)
        return out

    def due(self, found, settings, wall, local):
        """([(key, values)] to send now, [keys] whose cause is gone).

        A cause that is gone ends its episode; the E32's silence ending is the "E32 back" message. A cause
        whose message is switched off, falls in the quiet hours (rooms) or was sent less than
        COOLDOWN_SECONDS ago waits: it goes out later if it still holds then. While an input of a key is not
        current or has no value (found, ``unknown``) its cause is what held before, not news: an open episode stays as
        it is and a new message waits. Every message that is due and waits is in ``waiting`` with its reason (the
        notifier logs it once per episode); a kind switched off is not due.
        """
        self.waiting = {}
        messages, ended = [], sorted(self.open - set(found))
        for key in ended:
            self.open.discard(key)
            if key == "e32_offline:" and enabled(settings, "e32_back", ""):
                self.back = True
        if self.back and ("e32_offline:" in self.holding or not enabled(settings, "e32_back", "")):
            self.back = False  # silent again (or switched off) before it went out: the news is no longer true
        if self.back:
            messages.append(("e32_back:", {}))  # until it is sent (done)
        # One message for a stop during which the Hub also waits for a confirmation: the stop's (the tracker names no wait then),
        # unless the wait was told before the stop.
        told = "awaiting_confirmation:" in self.open and "awaiting_confirmation:" in found
        for key, values in sorted(found.items()):
            kind, room_id, _device = key_parts(key)
            if key == "boiler_stop:" and told and key not in self.open:
                continue
            if key in self.open and key in self.unknown:
                continue  # nothing new is known of it: the same episode, no repeat
            cool = self._cooldown_key(key, values)
            if key in self.open and values.get("episode") not in (None, self.episodes.get(key)):
                self.open.discard(key)  # another maintenance code, version or fault code: a new message
                if cool == key:
                    self.sent.pop(key, None)  # (a fault code keeps its own cooldown: round 4, H1b)
            if key in self.open and kind == "battery" and wall - self.sent.get(key, wall) >= BATTERY_REPEAT_S:
                self.open.discard(key)  # still low a week later: once more
            if key in self.open or not enabled(settings, kind, room_id):
                continue
            if room_id and quiet(local):
                self.waiting[key] = "quiet_hours"
                continue
            if key in self.unknown:
                name = self.unknown[key]
                self.waiting[key] = f"{'not_current' if name in self.stale else 'no_value'}:{name}"
                continue
            last = self.sent.get(cool)
            if last is None and cool != key and self.episodes.get(key) == values.get("episode"):
                last = self.sent.get(key)  # a store from before round 4 kept only the kind's own time
            if last is not None and 0 <= wall - last < COOLDOWN_SECONDS:
                self.waiting[key] = "cooldown"
                continue
            messages.append((key, values))
        self.last = found
        self.sent = {key: at for key, at in self.sent.items() if 0 <= wall - at < COOLDOWN_SECONDS or key in self.open}
        return messages, ended

    @staticmethod
    def _cooldown_key(key, values):
        """What the 2-hour cooldown is kept for: the key; for the boiler fault each code (round 4, H1b and H2: two codes
        that take turns send each code at most once per cooldown, and a new code never waits for another one's)."""
        episode = (values or {}).get("episode")
        return f"{key}{episode}" if key == "boiler_fault:" and episode else key

    def done(self, key, wall, values=None):
        """The message of ``key`` went out: once per episode, and its cooldown starts (for the fault: its code's, and its
        window starts afresh from this announcement)."""
        self.sent[key] = wall
        self.sent[self._cooldown_key(key, values)] = wall
        if key == "e32_back:":
            self.back = False
        else:
            self.open.add(key)
        if key == "boiler_fault:":
            self.gone.pop(key, None)
            self.fault_seen = self.checked_at
        episode = (values or {}).get("episode")
        if episode is not None:
            self.episodes[key] = episode
            if key.split(":", 1)[0] in ("update", "update_ha", "season"):
                self.announced[key] = episode

    def reset(self):
        """Nothing is switched on: forget the episodes (the cooldowns and the announced versions stay)."""
        self.open.clear()
        self.episodes.clear()
        self.last = {}
        self.back = False
        self.gone.clear()


# -- the texts ------------------------------------------------------------------------------------------------------


def _figure(value, lang):
    from .heating_advice import fmt
    return fmt(round(float(value), 1), lang) if type(value) in (int, float) else "?"


def message(key, values, lang, names):
    """(title, sentence) of one message in a language; ``names``: {room id: name} as the dashboard shows it."""
    from .heating_problem import SHORT, render
    kind, room_id, _device = key_parts(key)
    lang = lang if lang in TEXT else "en"
    room = names.get(room_id) or room_id
    if kind == "plan_ready":  # a house message about the plan's room
        from .heating_plan import TEXT as PLAN_TEXT
        plan_room = values.get("plan_room") or ""
        room = names.get(plan_room) or plan_room or PLAN_TEXT[lang]["your_home"]
    problem = values.get("problem")
    if problem is not None:
        problem_key, problem_values = problem
        problem_values = {**problem_values, **({"room": room} if room_id else {})}
        body = render([(problem_key, problem_values)], lang)[0]
        title = TITLE[lang].get(kind) or SHORT[lang][problem_key]
        return title.format(room=room), body
    if kind == "window":
        kind = values.get("opening", "window")
    fields = {"room": room, "temperature": _figure(values.get("temperature"), lang),
              "target": _figure(values.get("target"), lang), "battery": _figure(values.get("battery"), lang),
              "display_code": values.get("code", ""), "meaning": (values.get("meaning") or "").strip(),
              "version": values.get("version", ""), "last": values.get("last") or "?",
              "device": values.get("device") or ""}
    text = kind
    if kind in ("battery", "sensor"):  # one device: its kind's sentence (a silent device is kind sensor)
        device_kind = values.get("kind") if values.get("kind") in BATTERY_KINDS else "thermometer"
        text = f"{'battery' if kind == 'battery' else 'silent'}_{device_kind}"
        level = LEVEL[lang]["pct" if type(values.get("battery")) in (int, float) else "low"]
        fields["level"] = level.format(battery=fields["battery"])
        if kind == "sensor":
            kind = "silent"
    if kind == "boiler_stop":
        text = f"boiler_stop_{values['stop']}"
    if kind == "season":
        text = "season_off" if values.get("hint") == "summer_off" else "season_on"
    title = kind
    if kind in ("boiler_fault", "maintenance") and values.get("code") == OPENTHERM:  # 1.4.10: an OpenTherm boiler
        fields["display_code"] = values.get("oem_code") or ""
        text = ("boiler_fault_ot_code" if fields["display_code"] else "boiler_fault_ot") if kind == "boiler_fault"             else "maintenance_ot"
        title = kind if kind == "boiler_fault" else "maintenance_ot"
    if kind == "boiler_fault" and values.get("no_heat"):
        text = "boiler_fault_cold_ot_code" if text == "boiler_fault_ot_code" else "boiler_fault_cold"
    if kind == "frost" and values.get("unsent"):
        text = "frost_unsent"  # R13 A4
    body = TEXT[lang][text].format(**fields)
    if kind == "boiler_fault":
        body = body if body.endswith((".", "!", "?")) else body.rstrip(":").rstrip() + "."
        if (advice := (values.get("advice") or "").strip()):
            body += " " + advice
    return TITLE[lang][title].format(**fields).strip(), body


# -- the notifier -------------------------------------------------------------------------------------------------


def notification_id(entry_id, key):
    kind, room_id = key.split(":", 1)
    room_id = room_id.replace("|", "_")  # one device of a room: kind_room_device
    return f"{DOMAIN}_notification_{kind}{'_' + room_id if room_id else ''}_{entry_id}"


class NotifierTracker(ProblemTracker):
    """The notifier's own problem tracker (the Heating problem sensor keeps its own): a hold PAUSES while the Hub's
    values are away (NOTIFY-FIX-2 round 3, rule 3): once they are back, a room's "no measurement" clock and the waiting
    confirmation's move forward by the time they were away (the time seen before and after counts); a room measured
    again or a confirmation no longer awaited at that first reading ends as before (ProblemTracker.observe)."""

    def __init__(self, now, expect_telemetry=False):
        super().__init__(now, expect_telemetry)
        self.away = None  # since when the Hub's values are away: the last time they were read
        self.read = None  # the last time its values were current

    def observe(self, hub, now, session_ready=None):
        if not hub.fresh:
            self.away = self.away if self.away is not None else (self.read if self.read is not None else now)
        else:
            if self.away is not None:
                away, self.away = now - self.away, None
                self.rooms = {room_id: since + away for room_id, since in self.rooms.items()}
                self.awaiting = self.awaiting + away if self.awaiting is not None else None
            self.read = now
        super().observe(hub, now, session_ready)

    def problems(self, hub, now, advice_items=(), sources=None, names=None):
        """As ProblemTracker's, and (round 4, H4) the Hub's silence also while it is heard but its values have not been
        current for TELEMETRY_STALE_SECONDS: for the user a Hub that sends no values is a silent Hub. It counts from
        the last time they were current (``read``), or from the start of this tracker on a Hub installation. While it is
        heard (``alive``) the problem carries ``heard``: its message then has the words of ``e32_stalled``.

        Round 5 (the lead): a sentence is true at the moment it shows. Heard without values, it is raised once the values
        have not come in for as long as those words say ("more than 15 minutes": HEATING_STALE_SECONDS, the stall the
        Heating problem sensor reads), counted from the earlier of their last current reading and the Hub's last heating
        document; a Hub not heard at all keeps its own TELEMETRY_STALE_SECONDS and its own words.

        Round 6 (K1): for those words ("has not reported for more than 10 minutes") the time counts also from the Hub's
        last sign of life (``hub.last_seen``, its last heartbeat): from the later of that and the values' last current
        reading (or the start), so a Hub heard without values that goes quiet is not "not reporting" before it is."""
        from .heating_link import HEATING_STALE_SECONDS
        from .heating_problem import TELEMETRY_STALE_SECONDS
        result = super().problems(hub, now, advice_items, sources, names)
        if not hub.fresh and not any(key == "e32_offline" for key, _values in result):
            last = getattr(hub, "last_seen", None)
            since = self.read if self.read is not None else (
                self.started if self.expect_telemetry or last is not None else None)
            if getattr(hub, "alive", False):
                came = [self.read if self.read is not None else self.started]
                if getattr(hub, "heating", None) is not None and getattr(hub, "heating_received", None) is not None:
                    came.append(hub.heating_received)
                if now - min(came) > HEATING_STALE_SECONDS:
                    result.insert(0, ("e32_offline", {"heard": True}))
            elif since is not None and now - max(since, last if last is not None else since) > TELEMETRY_STALE_SECONDS:
                result.insert(0, ("e32_offline", {}))
        return result


class Notifier:
    """Follows the hub and sends the messages that are due (on every E32 message and every minute)."""

    def __init__(self, hass, entry, hub, store=None, stored=None, wall=None, local=None):
        from .room_plan import has_room_plan
        from homeassistant.util import dt as dt_util
        self.hass, self.entry, self.hub, self.store = hass, entry, hub, store
        self.wall = wall or (lambda: dt_util.utcnow().timestamp())
        self.local = local or dt_util.now
        self.tracker = NotifierTracker(hub.clock(), expect_telemetry=has_room_plan(entry))
        stored = stored if type(stored) is dict else {}
        sent = stored.get("sent") if type(stored.get("sent")) is dict else {}
        opened = stored.get("open") if type(stored.get("open")) is list else []

        def texts(name):
            value = stored.get(name)
            return {k: v for k, v in value.items() if type(k) is str and type(v) is str} if type(value) is dict else {}
        self._batteries = (None, [])  # (when read: wall seconds, battery_rows)
        self.rules = NotificationRules({k: v for k, v in sent.items() if type(k) is str and type(v) in (int, float)},
                                       [k for k in opened if type(k) is str and ":" in k],
                                       texts("episodes"), texts("announced"))
        # NOTIFY-FIX-1, for the diagnostics and the log: kind -> unix time of its last message (kept over a restart;
        # the cooldowns in ``sent`` are pruned after two hours), the last check, the episodes that wait and why.
        last = stored.get("last_sent") if type(stored.get("last_sent")) is dict else {}
        self.last_sent = {k: v for k, v in last.items() if type(k) is str and type(v) in (int, float)}
        # Round 5: key -> {"title", "message"} of the notices in Home Assistant of open episodes (persistent
        # notifications, which Home Assistant keeps in memory only: a start loses them). Each one of the store is put
        # back once after the start (``_restore``, ``_put_back``); one the owner dismissed is forgotten
        # (``notification_changed``).
        notices = stored.get("shown") if type(stored.get("shown")) is dict else {}
        self.shown = {k: {"title": v["title"], "message": v["message"]} for k, v in notices.items()
                      if type(k) is str and k in self.rules.open and type(v) is dict
                      and type(v.get("title")) is str and type(v.get("message")) is str}
        self._restore = set(self.shown)
        self.checked = None        # unix time of the last check
        self.checked_ok = None     # whether it ran to its end
        self.last_skip = None      # {"kind", "reason", "at"} of the last message that waited
        self.last_delivery = {}    # kind -> phone, home_assistant or event_only
        self._waiting = {}         # key -> reason, of the messages that waited at the last check
        self._unreadable = set()   # inputs whose reading failed at the last check (logged once)
        self._failing = False      # the last check failed (logged once)
        self._off = set()          # boiler fields whose ticked messages wait on a switched-off entity (logged once)
        self._mute = False         # the Hub is heard but sends no values (logged once per episode)
        # Round 4 (H3): when each display code left and came back, on the hub's clock, from the sensor's own changes;
        # changes to "unknown" or "unavailable" are no value and move nothing (as the history of boiler messages reads
        # them).
        self._moves = {"left": {}, "back": {}}
        self._display = (None, None, None)  # (watched entity id, its undo, the last code it showed)
        self._saved = self._saved_data()

    def _snapshot(self):
        return {"sent": dict(self.rules.sent), "open": sorted(self.rules.open),
                "episodes": dict(self.rules.episodes), "announced": dict(self.rules.announced)}

    def _saved_data(self):
        """What the store keeps: the rules' bookkeeping, when each kind last went out (once one did), and the notices
        that show in Home Assistant (while there are)."""
        return {**self._snapshot(), **({"last_sent": dict(self.last_sent)} if self.last_sent else {}),
                **({"shown": {k: dict(v) for k, v in sorted(self.shown.items())}} if self.shown else {})}

    def _battery_rows(self, wall, limit):
        """battery_rows, read again at most every BATTERY_READ_SECONDS (an E32 message comes far more often)."""
        read, rows = self._batteries
        if read is None or not 0 <= wall - read < BATTERY_READ_SECONDS:
            self._batteries = (wall, battery_rows(self.hass, self.entry, self.hub, limit))
        return self._batteries[1]

    def _advice_items(self):
        advice = self.hass.data.get(DOMAIN, {}).get(self.entry.entry_id, {}).get("heating_advice")
        return getattr(advice, "items", ()) or ()

    def _sensor(self, field):
        """The state of the boiler field sensor (v1_boiler_fields, unique id <prefix>_boiler_fields_v1_<field>), or
        None while it is not in the registry or has no state (disabled, not added yet)."""
        from homeassistant.helpers import entity_registry as er
        entity_id = er.async_get(self.hass).async_get_entity_id(
            "sensor", DOMAIN, f"{self.hub.prefix}_boiler_fields_v1_{field}")
        return self.hass.states.get(entity_id) if entity_id else None

    def _boiler_sensor(self, field, name, stale, blank):
        """A boiler field sensor as an input of the check: unavailable (the Hub not heard) is not current (``stale``);
        no state (not created yet, switched off, not added yet after a start), "unknown" or empty is no value
        (``blank``): neither a fault nor "no fault", so it never ends an episode (NOTIFY-FIX-2, rule 4)."""
        return _judged(self._sensor(field), name, stale, blank)

    def _opentherm(self):
        """Whether the Hub says its boiler is an OpenTherm one (1.4.10): then the boiler fault and the maintenance are
        read from the OpenTherm values, else (EMS, or not known yet) from the display code and maintenance message."""
        from .v1_ot_fields import boiler_link
        return boiler_link(self.hass, self.entry) == OPENTHERM

    def _ot_state(self, key):
        """The state of the entity of one of an OpenTherm boiler's own values (v1_ot_fields: unique id
        <prefix>_ot_field_<id>_<part>[_<bit>], made once the boiler reported it), or None while it has none."""
        from homeassistant.helpers import entity_registry as er
        from .ot_fields import OWN_POINTS
        from .v1_ot_fields import unique_id
        point = next(point for point in OWN_POINTS if point.key == key)
        entity_id = er.async_get(self.hass).async_get_entity_id(
            "binary_sensor" if point.kind == "bit" else "sensor", DOMAIN, unique_id(self.hub.prefix, point))
        return self.hass.states.get(entity_id) if entity_id else None

    def _fault_input(self, stale, blank):
        """The boiler fault (boiler_fault, ot_fault) and the freshness of its input "display_code": an OpenTherm
        boiler's fault flag is judged as the display code sensor is (unavailable, unknown or none: not "no fault")."""
        if not self._opentherm():
            fault = boiler_fault(self._boiler_sensor("display_code", "display_code", stale, blank))
        else:
            fault = ot_fault(_judged(self._ot_state(OT_FAULT), "display_code", stale, blank), self._ot_state(OT_CODE))
        if fault is not None and self._not_heating():
            fault["no_heat"] = True
        return fault

    def _not_heating(self):
        """EISEN-KETEL-IN-STORING-1414 A1: the Hub asks its boiler for heat while the boiler's "heating" is off now."""
        from .hub_controls import hub_asks_boiler
        if not self.hub.fresh or not hub_asks_boiler(self.hub.status):
            return False
        state = self._sensor("heating_active") or self._sensor("plus_heating_active")
        return state is not None and state.state == "off"

    def _maintenance_input(self, stale, blank):
        """The boiler's maintenance (its code, OPENTHERM for an OpenTherm boiler) and the freshness of the input
        "maintenance". An OpenTherm boiler asks for it with either of its two service signs; "no maintenance" only
        while every sign it reported is current and off."""
        if not self._opentherm():
            return maintenance_code(self._boiler_sensor("maintenance_message", "maintenance", stale, blank))
        signs = [state for state in (self._ot_state(key) for key in OT_SERVICE) if state is not None]
        if any(state.state == "on" for state in signs):
            return OPENTHERM
        if any(state.state == "unavailable" for state in signs):
            stale.add("maintenance")
        elif not signs or any(state.state in ("unknown", "") for state in signs):
            blank.add("maintenance")
        return None

    def _watch_display(self):
        """Follow the display code sensor's own changes (once it is in the registry; again if its entity id changes)."""
        from homeassistant.helpers import entity_registry as er
        from homeassistant.helpers.event import async_track_state_change_event
        entity_id = er.async_get(self.hass).async_get_entity_id(
            "sensor", DOMAIN, f"{self.hub.prefix}_boiler_fields_v1_display_code")
        if entity_id == self._display[0]:
            return
        if self._display[1] is not None:
            self._display[1]()
        state = self.hass.states.get(entity_id) if entity_id else None
        code = state.state if state is not None and state.state not in ("unknown", "unavailable", "") else None
        undo = async_track_state_change_event(self.hass, [entity_id], self._display_moved) if entity_id else None
        self._display = (entity_id, undo, code)

    @callback
    def _display_moved(self, event):
        """The display code changed: the moment the code before it left and this one came back (the hub's clock)."""
        new = event.data.get("new_state")
        code = new.state if new is not None else None
        if code in (None, "unknown", "unavailable", ""):
            return  # no value: nothing left, nothing came
        entity_id, undo, before = self._display
        if code == before:
            return
        now = self.hub.clock()
        for name, value in (("left", before), ("back", code)):
            if value is not None:
                moves = self._moves[name]
                moves.pop(value, None)
                moves[value] = now
                while len(moves) > 16:  # a few codes are enough: the window is minutes
                    del moves[next(iter(moves))]
        self._display = (entity_id, undo, code)

    @callback
    def close(self):
        """The entry unloads: stop following the display code."""
        if self._display[1] is not None:
            self._display[1]()
        self._display = (None, None, None)

    def _switched_off(self, field):
        """Whether the boiler field sensor is in the registry and switched off (disabled): it never gets a state."""
        from homeassistant.helpers import entity_registry as er
        registry = er.async_get(self.hass)
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{self.hub.prefix}_boiler_fields_v1_{field}")
        record = registry.async_get(entity_id) if entity_id else None
        return record is not None and record.disabled_by is not None

    def _pressure(self):
        """The boiler's water pressure of the heating advice's newest sample (bar), or None: no advice yet (its
        platform not set up, or its history not read yet after a start), no sample yet, or no live value then."""
        advice = self.hass.data.get(DOMAIN, {}).get(self.entry.entry_id, {}).get("heating_advice")
        latest = getattr(advice, "latest_pressure", None)
        return latest() if callable(latest) else None

    def _season(self):
        """The E32's season hint while Home Assistant shows it (season_hint.shown_hint), or None."""
        from .e32_house import house_away
        from .season_hint import shown_hint
        away = house_away(self.hub)
        return shown_hint(self.entry, away, self.local().date()) if away is not None else None

    def _updates(self, blank):
        """{key: version} of the update entities that offer a new version. While the Hub's own update entity has no
        state yet (a start), it has no value (``firmware_update``); so has the Marketplace's while an update entity of
        another integration that is switched on has none yet and a "new version" message of this integration is open
        (``integration_update``: which entity it is shows only in its state). What was announced stays as it was."""
        from homeassistant.helpers import entity_registry as er
        registry = er.async_get(self.hass)
        found = {}
        firmware = registry.async_get_entity_id("update", DOMAIN, f"{self.hub.prefix}_e32_firmware")
        state = self.hass.states.get(firmware) if firmware else None
        if firmware and state is None and getattr(registry.async_get(firmware), "disabled_by", None) is None:
            blank.add("firmware_update")
        if (version := new_version(state)) is not None:
            found["update:"] = version
        for state in self.hass.states.async_all("update"):
            record = registry.async_get(state.entity_id)
            if record is not None and record.platform != DOMAIN and integration_update(state):
                if (version := new_version(state)) is not None:
                    found["update_ha:"] = version
                    break
        if "update_ha:" not in found and "update_ha:" in self.rules.open:
            if any(row.domain == "update" and row.platform != DOMAIN and row.disabled_by is None
                   and self.hass.states.get(row.entity_id) is None for row in registry.entities.values()):
                blank.add("integration_update")
        return found

    def _backup(self, blank):
        """The placeholders of the backup Repairs item while it is raised, or None. An item Home Assistant restored at
        its start (not active until the backup check raises it again) has no value yet."""
        from homeassistant.helpers import issue_registry as ir
        from .e32_backup import ISSUE
        issue = ir.async_get(self.hass).async_get_issue(DOMAIN, f"{ISSUE}_{self.entry.entry_id}")
        if issue is None:
            return None
        if getattr(issue, "active", True) is False:
            blank.add("backup")
            return None
        return {"last": (issue.translation_placeholders or {}).get("last") or "?"}

    def _home(self, person):
        from .e32_comfort import presence_home
        return presence_home(self.hass.states.get(person)) is True

    @callback
    def evaluate(self, _now=None):
        """One check (on every E32 message and every minute). A check that fails is logged once per episode (no
        traceback in the log: it may hold names; at DEBUG it has one) and tried again at the next."""
        self.checked = self.wall()
        try:
            self._evaluate(self.checked)
        except Exception as err:  # noqa: BLE001 - the next check tries again; one line per episode
            self.checked_ok = False
            if not self._failing:
                self._failing = True
                _LOGGER.warning(LOG + "checking the messages failed (%s); it is tried again every minute",
                                type(err).__name__)
                _LOGGER.debug("the failed check", exc_info=True)
            return
        self.checked_ok, self._failing = True, False

    def _read(self, name, read, default, stale):
        """One input of the check: its value, or ``default`` with the input marked not current (``stale``) when reading
        it fails, so only ITS kinds wait; logged once per episode."""
        try:
            value = read()
        except Exception as err:  # noqa: BLE001 - one input never stops the others
            stale.add(name)
            if name not in self._unreadable:
                self._unreadable.add(name)
                tail = ("messages name the rooms by their id" if name == "names"
                        else "their messages wait until it can be read again")
                _LOGGER.warning(LOG + "reading %s failed (%s); %s", READ_WORDS[name], type(err).__name__, tail)
                _LOGGER.debug("the failed reading", exc_info=True)
            return default
        self._unreadable.discard(name)
        return value

    def _evaluate(self, wall):
        settings = notification_options(self.entry)
        if not anything_on(settings):
            self.rules.reset()
            self._note_waiting({}, wall)
            self._save()
            return
        from .device_battery import limit_pct
        from .heating_advice import language
        from .insight import room_names
        now = self.hub.clock()
        stale, blank, unread = set(), set(), set()
        names = self._read("names", lambda: room_names(self.hub, self.hass, self.entry.entry_id), {}, unread)

        def problems():
            self.tracker.observe(self.hub, now)
            return self.tracker.problems(self.hub, now, self._advice_items(), None, names)
        problems = self._read("problems", problems, [], stale)
        fault = self._read("display_code", lambda: self._fault_input(stale, blank), None, stale)
        house = {"maintenance": self._read("maintenance", lambda: self._maintenance_input(stale, blank), None, stale),
                 "updates": self._read("updates", lambda: self._updates(blank), {}, stale),
                 "backup": self._read("backup", lambda: self._backup(blank), None, stale),
                 "season": self._read("season", self._season, None, stale),
                 "pressure": self._read("pressure", self._pressure, None, stale)}
        from .heating_advice import PRESSURE_PLAUSIBLE_BAR
        pressure = house["pressure"]
        if ((type(pressure) not in (int, float) or pressure < PRESSURE_PLAUSIBLE_BAR)
                and not any(key in ("pressure_low", "pressure_high") for key, _ in problems)):
            # No pressure known (no advice yet, no sample yet, or below what a sensor reads: the advice's "no sensor
            # rather than an empty system"): not "the pressure is fine".
            blank.add("pressure")
        self._note_switched_off(settings)
        self._note_mute(problems)
        try:
            self._watch_display()
        except Exception:  # noqa: BLE001 - without its changes the window counts from the checks, as before round 4
            _LOGGER.debug("following the display code failed", exc_info=True)
        limit = limit_pct(self.entry)
        batteries = self._read("batteries", lambda: self._battery_rows(wall, limit), None, stale)
        found = self.rules.found(self.hub, problems, fault, now, house, batteries, limit, wall, stale, blank,
                                 self._moves)
        messages, ended = self.rules.due(found, settings, wall, self.local())
        waiting = dict(self.rules.waiting)
        lang = language(self.hass)
        for key in ended:
            from homeassistant.components import persistent_notification
            self.shown.pop(key, None)  # before the dismissal: it is ours, not the owner's (notification_changed)
            persistent_notification.async_dismiss(self.hass, notification_id(self.entry.entry_id, key))
        for key, values in messages:
            try:
                if not self._one(key, values, settings, lang, names, wall):
                    waiting[key] = "nobody_home"  # nobody of this room is home: it waits
            except Exception as err:  # noqa: BLE001 - one message never holds the others back (rule 5)
                waiting[key] = f"failed:{type(err).__name__}"
                if self._waiting.get(key) != waiting[key]:
                    _LOGGER.debug("the message that failed", exc_info=True)
        sent = {key for key, _values in messages}
        self._put_back(found, problems, fault, sent, lang, names)
        self._keep_current(found, sent, lang, names)
        self._note_waiting(waiting, wall)
        self._save()

    @staticmethod
    def _notice(key, values, lang, names):
        """Home Assistant's own notification of a message: its title and words."""
        title, text = message(key, values, lang, names)
        return {"title": PERSISTENT_TITLE.format(title=title), "message": text}

    def _keep_current(self, found, sent, lang, names):
        """E2E-FAULT-1 (the lead): Home Assistant's own notification shows the words of its cause as they are now. The
        Hub's silence can change its cause inside its one open episode (heard without values, then not heard at all, or
        the reverse): its notification is then written again in place (the same id) with the sentence that is true
        now, once the tracker names that cause (its own hold has passed). It is not a message: no phone, no event, no
        cooldown, no new episode; the store's words of the notice follow."""
        from homeassistant.components import persistent_notification
        for key in CURRENT_WORDS:
            values = found.get(key) or {}
            if (key not in self.rules.open or key not in self.shown or key in self._restore or key in sent
                    or key not in found or not _words_known(key, values)):
                continue
            notice = self._notice(key, values, lang, names)
            if notice != self.shown[key]:
                persistent_notification.async_create(self.hass, notice["message"], title=notice["title"],
                                                     notification_id=notification_id(self.entry.entry_id, key))
                self.shown[key] = notice
                _LOGGER.debug(LOG + 'the "%s" message in Home Assistant now has the words of its cause as it is now',
                              words(key))

    def _put_back(self, found, problems, fault, sent, lang, names):
        """Round 5: the notice in Home Assistant of an episode that was open before the start (the store's ``shown``)
        is put back once, with its id and its words, at the first check at which that kind's inputs are current and
        still show its cause: not before (nothing of this run read yet), never sent or counted as a message (no phone,
        no event, no cooldown), at DEBUG only. One whose episode ended meanwhile is not (``ended`` above, or another
        episode of its kind now), nor one the owner dismissed (it left ``shown``).

        "Shows its cause": the kind is in this check's outcome with its inputs current; for the boiler fault its code is
        on the display (not only within the five-minute window after it left), and for the Hub's silence the tracker
        names it (the silence holds from the start until values come, but the Hub has not been silent for 10 minutes
        then). Its words: the stored ones; for the Hub's silence, whose cause can change, the words of its cause now
        (E2E-FAULT-1, ``_keep_current``)."""
        if not self._restore:
            return
        from homeassistant.components import persistent_notification
        for key in sorted(self._restore):
            if key not in self.rules.open or key not in self.shown or key in sent:
                # Ended, another episode, dismissed, or a new message of this check (which makes its own notice): its
                # old notice is not in Home Assistant (the start lost it) and does not come back.
                self._restore.discard(key)
                self.shown.pop(key, None)
                continue
            if key not in found or key in self.rules.unknown:
                continue  # its inputs are not current yet
            if key == "boiler_fault:" and (fault is None or fault.get("code") != self.rules.episodes.get(key)):
                continue
            if key == "e32_offline:" and not any(problem == "e32_offline" for problem, _values in problems):
                continue
            current = key in CURRENT_WORDS and _words_known(key, found[key])
            notice = self._notice(key, found[key], lang, names) if current else self.shown[key]
            persistent_notification.async_create(self.hass, notice["message"], title=notice["title"],
                                                 notification_id=notification_id(self.entry.entry_id, key))
            self.shown[key] = notice
            self._restore.discard(key)
            _LOGGER.debug(LOG + 'the "%s" message shows again in Home Assistant after the start', words(key))

    @callback
    def notification_changed(self, update_type, notifications):
        """Home Assistant's notifications changed (persistent_notification.async_register_callback): one of ours that
        was removed by the owner leaves ``shown``, so it does not come back after a start."""
        if update_type != "removed":
            return
        ours = {notification_id(self.entry.entry_id, key): key for key in self.shown}
        gone = [ours[notice] for notice in notifications if notice in ours]
        for key in gone:
            self.shown.pop(key, None)
            self._restore.discard(key)
        if gone:
            self._save()

    def _one(self, key, values, settings, lang, names, wall):
        """Decide who gets one message, write it and send it; only then is it done (True). False: nobody of its room
        is home, it waits. A message that cannot be decided, written or sent is tried again at the next check and never
        holds another one back (NOTIFY-FIX-2, rule 5)."""
        kind, room_id, _device = key_parts(key)
        choice = room_choice(settings, room_id) if room_id else settings["house_people"]
        chosen = recipients(kind, room_id, choice, settings["phones"], self._home,
                            lambda person: person_found(self.hass, person))
        if chosen is None:
            return False
        people, services, persistent = chosen
        title, text = message(key, values, lang, names)
        data = None
        if kind == "season":  # the answers as actions on a Home Assistant app (season_hint.listen)
            from .season_hint import notification_data
            data = notification_data(self.entry.entry_id, values, lang)
        self._send(key, names.get(room_id) or room_id, title, text, people, services, persistent, data,
                   values.get("device"), _no_phone(kind, room_id, choice, people, settings["phones"]))
        self.rules.done(key, wall, values)
        self.last_sent[kind] = wall
        return True

    def _note_mute(self, problems):
        """One WARNING while the Hub is heard (its heartbeat comes) but its values have not come in for the hold of that
        case (round 4, H4; round 5: HEATING_STALE_SECONDS): "Hub not reporting" is then due, in the words "The Hub sends
        no values", and every message that needs its values waits."""
        mute = (not self.hub.fresh and getattr(self.hub, "alive", False)
                and any(key == "e32_offline" for key, _values in problems))
        if mute and not self._mute:
            from .heating_link import HEATING_STALE_SECONDS  # its hold (round 5): as long as the message's words say
            _LOGGER.warning(LOG + 'the Hub is heard but has sent no values for %d minutes, so the "%s" message is due '
                            'and the messages that need its values wait until they come',
                            HEATING_STALE_SECONDS // 60, KIND_WORDS["e32_offline"])
        self._mute = mute or (self._mute and not self.hub.fresh)

    def _note_switched_off(self, settings):
        """One WARNING while boiler messages are ticked and the entity they are read from is switched off: no such
        message can ever come (NOTIFY-FIX-2, F8). Not for an entity that does not exist yet: the integration creates
        it once the boiler reports that value."""
        for field, (kind, entity) in SWITCHED_OFF.items():
            off = enabled(settings, kind, "") and self._switched_off(field)
            if off and field not in self._off:
                self._off.add(field)
                _LOGGER.warning(LOG + OFF_TEXT, {"words": KIND_WORDS[kind], "entity": entity})
            elif not off:
                self._off.discard(field)

    def _note_waiting(self, waiting, wall):
        """One log line when a message that is due starts to wait, or waits for another reason (WAIT_TEXT: INFO for a
        rule, WARNING for a message that could not be written or sent)."""
        for key, reason in sorted(waiting.items()):
            if self._waiting.get(key) == reason:
                continue
            self.last_skip = {"kind": key_parts(key)[0], "reason": reason, "at": wall}
            why, _, detail = reason.partition(":")
            level, text = WAIT_TEXT[why]
            said = INPUT_WORDS.get(detail, ("its input is", "it is"))
            _LOGGER.log(level, LOG + text, {"words": words(key), "start": QUIET_HOURS[0], "end": QUIET_HOURS[1],
                                            "hours": COOLDOWN_SECONDS // 3600, "input": said[0], "once": said[1],
                                            "subject": said[0].rsplit(" ", 1)[0], "error": detail})
        self._waiting = dict(waiting)

    def waiting(self):
        """{kind: reason} of the messages that waited at the last check."""
        out = {}
        for key, reason in sorted(self._waiting.items()):
            out.setdefault(key_parts(key)[0], reason)
        return out

    def diagnostics(self):
        """The notifier's state for the diagnostics download: kinds, times and reasons, never a name, a phone service,
        a room or a device."""
        open_kinds = {}
        for key in self.rules.open:
            kind = key_parts(key)[0]
            open_kinds[kind] = open_kinds.get(kind, 0) + 1
        return {"last_evaluation": _iso(self.checked), "last_evaluation_ok": self.checked_ok,
                "hub_values_current": self.rules.fresh, "inputs_not_current": sorted(self.rules.stale - {"hub"}),
                "inputs_without_value": sorted(self.rules.blank),
                "inputs": self._inputs(),
                "open": dict(sorted(open_kinds.items())), "waiting": self.waiting(),
                "last_sent": {kind: _iso(at) for kind, at in sorted(self.last_sent.items())},
                "last_skip": {**self.last_skip, "at": _iso(self.last_skip["at"])} if self.last_skip else None,
                "last_delivery": dict(sorted(self.last_delivery.items()))}

    def _inputs(self):
        """How the boiler sensors the messages read are now; at an OpenTherm Hub its own values (1.4.10, S5)."""
        if not self._opentherm():
            return {"display_code_sensor": _input_state(self._sensor("display_code"), boiler_fault, "fault", "no_fault"),
                    "maintenance_sensor": _input_state(self._sensor("maintenance_message"), maintenance_code, "message",
                                                       "no_message")}
        on = lambda state: True if state.state == "on" else None  # noqa: E731
        return {"boiler": OPENTHERM, "fault_flag_sensor": _input_state(self._ot_state(OT_FAULT), on, "fault", "no_fault"),
                "fault_code_sensor": _input_state(self._ot_state(OT_CODE), lambda state: oem_code(state) or None, "code",
                                                  "no_code"),
                **{f"{key}_sensor": _input_state(self._ot_state(key), on, "message", "no_message") for key in OT_SERVICE}}

    @callback
    def _send(self, key, room, title, text, people, services, persistent, data=None, device=None, no_phone=None):
        kind, room_id, _device = key_parts(key)
        from .domain_move import fire_event  # the event under its old name too, while an installation that was moved has automations on it
        fire_event(self.hass, EVENT, {
            "entry_id": self.entry.entry_id, "kind": kind, "room_id": room_id or None, "room": room or None,
            "title": title, "message": text, "people": list(people), **({"device": device} if device else {})})
        if key == "e32_back:":
            from homeassistant.components import persistent_notification
            self.shown.pop("e32_offline:", None)  # before the dismissal: ours, not the owner's
            self._restore.discard("e32_offline:")
            persistent_notification.async_dismiss(self.hass, notification_id(self.entry.entry_id, "e32_offline:"))
            persistent = False
        self.hass.async_create_task(self._deliver(key, title, text, services, persistent, data, no_phone),
                                    f"{DOMAIN} notification {kind}")

    async def _deliver(self, key, title, text, services, persistent, data=None, no_phone=None):
        """Each phone, then Home Assistant's own notification when someone has no phone or a phone failed. Every
        reason a phone was not reached is one log line of this message (its episode), without the service's name."""
        kind = key_parts(key)[0]
        causes = [(no_phone, {})] if no_phone else []
        reached = False
        for service in services:
            if not self.hass.services.has_service("notify", service):
                causes.append(("service_missing", {}))
                persistent = True
                continue
            payload = {"title": title, "message": text}
            if data and service.startswith("mobile_app_"):  # only the Home Assistant app shows actions
                payload["data"] = data
            try:
                await self.hass.services.async_call("notify", service, payload, blocking=True)
                reached = True
            except Exception as err:  # noqa: BLE001 - a phone that is gone never stops the others
                causes.append(("call_failed", {"error": type(err).__name__}))  # its text may hold the phone's name
                persistent = True
        where = "it shows as a notification in Home Assistant" if persistent else "it reached no phone"
        logged = []
        for cause, values in causes:
            level, said = NO_PHONE[cause]
            line = (LOG + 'the "%s" message: ' + said % values + ", so %s") % (words(key), where)
            if line not in logged:
                logged.append(line)
                _LOGGER.log(level, "%s", line)
        self.last_delivery[kind] = "phone" if reached else "home_assistant" if persistent else "event_only"
        if persistent:
            from homeassistant.components import persistent_notification
            notice = {"title": PERSISTENT_TITLE.format(title=title), "message": text}
            persistent_notification.async_create(self.hass, text, title=notice["title"],
                                                 notification_id=notification_id(self.entry.entry_id, key))
            # Kept for a start (round 5): Home Assistant keeps it in memory only. (This can run before the check marks
            # the episode open, an eager task; a key whose episode is not open is not put back.)
            self.shown[key] = notice
            self._restore.discard(key)
            self._save()

    @callback
    def _save(self):
        snapshot = self._saved_data()
        if snapshot != self._saved and self.store is not None:
            self._saved = snapshot
            self.store.async_delay_save(lambda: snapshot, 1)


def _store(hass, entry_id):
    from homeassistant.helpers.storage import Store
    return Store(hass, STORE_VERSION, f"{DOMAIN}.notifications_{entry_id}")


async def async_setup_notifications(hass, entry, hub):
    """Product entries: the notifier, which reads its settings (Configure → Notifications) on every check."""
    from homeassistant.helpers.event import async_track_time_interval
    from .settings_notifications import add_recipients, add_season
    add_season(hass, entry)  # 1.4.1, once: house messages that are on also get the summer-mode question
    add_recipients(hass, entry)  # 1.4.2, once: each room's persons become its own recipients
    store = _store(hass, entry.entry_id)
    notifier = Notifier(hass, entry, hub, store, await store.async_load())
    hass.data[DOMAIN][entry.entry_id]["notifier"] = notifier
    hass.data.get(NOT_RUNNING, {}).pop(entry.entry_id, None)
    hass.data.get(NOT_RUNNING_SAID, set()).discard(entry.entry_id)
    entry.async_on_unload(notifier.close)
    from homeassistant.components import persistent_notification
    entry.async_on_unload(persistent_notification.async_register_callback(hass, notifier.notification_changed))
    entry.async_on_unload(hub.add_listener(notifier.evaluate))
    entry.async_on_unload(async_track_time_interval(hass, notifier.evaluate, CHECK_INTERVAL))
    from .season_hint import listen
    entry.async_on_unload(listen(hass, entry))  # the answers to the season hint from a phone
    notifier.evaluate()
    return notifier


async def async_remove_notifications(hass, entry_id):
    """A removed installation: what its messages kept (the cooldowns, the open episodes) is forgotten."""
    await _store(hass, entry_id).async_remove()


def _iso(unix):
    """UTC ISO time (seconds) of unix seconds, or None."""
    from datetime import datetime, timezone
    return datetime.fromtimestamp(unix, timezone.utc).isoformat(timespec="seconds") if unix is not None else None


def _judged(state, name, stale, blank):
    """A sensor's state as an input of the check (Notifier._boiler_sensor): unavailable is not current (``stale``);
    none, "unknown" or empty is no value (``blank``)."""
    if state is not None and state.state == "unavailable":
        stale.add(name)
    elif state is None or state.state in ("unknown", ""):
        blank.add(name)
    return state


def _input_state(state, judge, yes, no):
    """How a boiler sensor the notifier reads is now: missing (not in the registry, disabled or not added yet),
    unavailable, no_value (unknown), or ``yes`` / ``no`` as ``judge`` reads its state."""
    if state is None:
        return "missing"
    if state.state == "unavailable":
        return "unavailable"
    if state.state in ("unknown", ""):
        return "no_value"
    return yes if judge(state) is not None else no


def _no_phone(kind, room_id, choice, people, phones):
    """Why a message reaches no phone, or not every phone it is for (NO_PHONE), or None. ``choice``: the house's
    ticked people, or the room's own recipients (None: never chosen)."""
    if not people:
        if not room_id:
            return "no_phones" if FOLLOWS.get(kind, kind) == "boiler_fault" else "no_one_ticked"
        return "nobody_chosen" if choice == [] else "no_phones"
    return "no_phone" if any(person not in phones for person in people) else None


def _notifier(hass, entry):
    return (hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}).get("notifier")


@callback
def notifier_check(hass, entry, reason=None):
    """Where an installation's notifier is not made (with ``reason``), and after its set-up (``reason`` None): when its
    messages are switched on and no notifier runs, nothing would ever be sent, so that is one WARNING per set-up
    (NOT_RUNNING_WORDS), and the reason is kept for the diagnostics. The call after the set-up says nothing when a call
    with a reason in that set-up said it already (NOTIFY-FIX-2, F7)."""
    if _notifier(hass, entry) is not None:
        return
    said = hass.data.setdefault(NOT_RUNNING_SAID, set())
    if reason is None and entry.entry_id in said:
        said.discard(entry.entry_id)  # the end of this set-up: the next one says it again
        return
    if reason is not None:
        said.add(entry.entry_id)
    reason = reason or hass.data.get(NOT_RUNNING, {}).get(entry.entry_id) or "not_started"
    hass.data.setdefault(NOT_RUNNING, {})[entry.entry_id] = reason
    chosen = CONF_NOTIFICATIONS in (entry.options or {}) or reason != "not_a_hub_installation"
    if chosen and anything_on(notification_options(entry)):  # the default alone says nothing where it cannot work
        _LOGGER.warning("Emthera notifications are switched on, but no message can be sent for this installation: %s",
                        NOT_RUNNING_WORDS.get(reason, reason))


def diagnostics(hass, entry):
    """The notifications part of the diagnostics download: whether the notifier runs (and why not), the settings in
    counts, and its state (Notifier.diagnostics). No names, phone services, rooms or devices."""
    settings = notification_options(entry)
    phones = settings["phones"]
    services = hass.services.async_services_for_domain("notify")
    notifier = _notifier(hass, entry)
    out = {"running": notifier is not None,
           "not_running_reason": None if notifier is not None else hass.data.get(NOT_RUNNING, {}).get(entry.entry_id),
           "switched_on": anything_on(settings),
           "settings": {"house_on": settings["house"]["on"], "house_kinds": list(settings["house"]["kinds"]),
                        "rooms_on": sum(1 for room in settings["rooms"].values() if room["on"]),
                        "people_with_house_messages": len(settings["house_people"]),
                        "people_with_a_phone": len(phones),
                        "house_people_without_a_phone": sum(1 for p in settings["house_people"] if p not in phones),
                        "phones_missing_in_home_assistant": sum(1 for s in set(phones.values()) if s not in services)}}
    if notifier is not None:
        return {**out, **notifier.diagnostics()}
    return {**out, "last_evaluation": None, "last_evaluation_ok": None, "hub_values_current": None,
            "inputs_not_current": [], "inputs_without_value": [], "inputs": {}, "open": {}, "waiting": {},
            "last_sent": {}, "last_skip": None, "last_delivery": {}}


# -- the phones (Configure → Notifications → People and phones) ---------------------------------------------------


PHONE_APP = {"en": "{name} (Home Assistant app)", "nl": "{name} (Home Assistant-app)"}


def phone_apps(hass):
    """{service: the phone's name, or None} of the notify services that reach one phone or app, sorted: a Home
    Assistant app by the name of its phone, any other service (Telegram, e-mail …) without one."""
    from homeassistant.util import slugify
    apps = {}
    for app in hass.config_entries.async_entries("mobile_app"):
        name = app.data.get("device_name")
        if type(name) is str and name:
            apps[f"mobile_app_{slugify(name)}"] = name
    return {service: apps.get(service)
            for service in sorted(hass.services.async_services_for_domain("notify")) if service not in NOT_A_PHONE}


def phone_services(hass, lang=None):
    """{service: label} of the notify services that reach one phone or app, the app's devices by their name (in
    Home Assistant's language, or ``lang``)."""
    from .heating_advice import language
    words = PHONE_APP[lang if lang in PHONE_APP else language(hass)]
    return {service: words.format(name=name) if name else f"notify.{service}"
            for service, name in phone_apps(hass).items()}


def suggested_phone(hass, person, services):
    """The app on the person's own phone (a mobile app device tracker of that person), or None."""
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er
    from homeassistant.util import slugify
    state = hass.states.get(person)
    trackers = state.attributes.get("device_trackers") if state is not None else None
    for tracker in trackers if type(trackers) is list else []:
        item = er.async_get(hass).async_get(tracker) if type(tracker) is str else None
        device = dr.async_get(hass).async_get(item.device_id) if item is not None and item.device_id else None
        if item is None or item.platform != "mobile_app" or device is None:
            continue
        # The app names its notify service after the phone's own name (not a name given in Home Assistant).
        service = f"mobile_app_{slugify(device.name or '')}"
        if service in services:
            return service
    return None
