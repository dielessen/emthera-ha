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
* 1.4.13 (M4): the Hub says why it sends nothing on the EMS wires (``address_in_use``, ``address_no_turn``,
  ``address_no_answer`` in ``active.warnings``), or that it waits for the owner's confirmation (``address_awaits_takeover``):
  at once, and then "Check the cable" does not stand beside it. R13: three messages in plain words, whose sentences about the
  heat follow ``active.should_control`` (see ADDRESS_WORDS);
* 1.4.14 (NA-EEN-STOP-1414 N5): the EMS+ route stopped itself until a restart (``active.demoted``, "foreign" or "readback"):
  at once, in the sentences of the Hub's Overview; "confirm again", "Check the cable", the measurement lost of the whole house
  and the advice on a cold room do not stand beside it;
* active control is chosen but the E32 waits for the owner to confirm that
  it may control the boiler (for example after a firmware update cleared the
  confirmation), for 10 minutes or more: it gives no heat until then
  (``active.awaiting_confirmation`` of the heating status). The reason speaks
  of the old thermostat only when the E32 ever heard another controller on the
  boiler bus (E32 rc.3 ``active.thermostat_seen``). Not on a new
  installation that never let the E32 control its boiler (E32 rc.2:
  ``active.taken_over_before`` false): a new plan starts active, and the
  confirmation is its next step (the boiler test on the Rooms page), not a problem;
* 1.4.14 (Z12): the Hub says the boiler kept burning while it asked for no heat, twice, and gave the boiler back
  (``active.kept_burning``: only its presence counts, ``0`` is a moment too). At once. It takes the place of every
  notice that says or suggests that the Hub controls the boiler or heats (see KEPT_BURNING_HIDES);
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

import re
from datetime import timedelta

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.restore_state import RestoredExtraData, RestoreEntity

from .const import DOMAIN, WARN_ROOM_SLOW_HOURS, WARN_ROOM_SLOW_MARGIN_C, WARN_SESSION_LOST_MINUTES
from .hub_controls import STOPS, hub_no_ask, hub_stopped
from .issue_sync import clear_issues, sync_issues
from .resume import lock_step, stop_step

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
# L98: one event when a problem begins, for the Logbook line with the reason (logbook.py).
EVENT_PROBLEM = "emthera_heating_problem"
# After a restart every wait starts again (the pressure advice the longest, 60 minutes): until then a problem that was logged
# before the restart is not yet proven gone.
SAID_SETTLE_SECONDS = 65 * 60
NO_ISSUE = ("pressure_low", "pressure_high")
CHECK_INTERVAL = timedelta(seconds=60)
ROOM_WITHOUT_MEASUREMENT = ("stale", "lost")
# Active-control warnings that mean the heating does not work as it should.
# (boiler_limit_unknown only says the E32 still waits for the boiler's maximum.)
ACTIVE_WARNINGS = ("foreign_controller", "measurement_lost", "boiler_no_response", "transmit_failed")
# 1.4.13 (M4): the Hub says why it sends nothing on the EMS wires: another device uses its address (the lock), or the boiler gives
# it no turn or no answer on its address. Most important first; shown at once, not after five minutes, and then "Check the cable"
# (boiler_no_response, transmit_failed) never stands beside it. An older Hub never sends them.
# R10, H2 of R13: ``address_awaits_takeover`` (the Hub should control the boiler, on either address, and waits for the owner's
# confirmation there) comes last: the three causes go first, and it is itself the question "confirm" (one message, not two).
ADDRESS_WARNINGS = ("address_in_use", "address_no_turn", "address_no_answer", "address_awaits_takeover")
# EISEN-EMS-MELDINGEN-GEWONE-TAAL-1413 (R13) A1: for the resident the four words are three messages: the lock; no turn and no
# answer (one message); the wait for the confirmation. Each says, in this order (T1): its head, what it means for the heat in the
# house, and the one sentence of Home Assistant's own (T7: it has not the Hub's buttons). The head and the sentences about the heat
# are the Hub's word for word, in both languages (T7, A3: test_ems_messages_plain_words.py); the short title is the head.
# The heat follows ``active.should_control`` (H1; fw/state/heating, the block ``active``, read from ``hub.active``): only an
# explicit false is the column "only watched"; true, or missing (an older Hub, the old gateway), is "should control" (T3).
ADDRESS_MESSAGE = {"address_in_use": "lock", "address_no_turn": "no_answer", "address_no_answer": "no_answer",
                   "address_awaits_takeover": "awaits"}
# 1.4.14: the Hub's own pieces (data/html/ems-address.js and its catalogue). Wherever a message says to disconnect something,
# the boiler's plug comes out first and goes back in after it. It says what to do with the loose ends and to ask the installer when in doubt (_loosen).
# The Hub draws each of its sentences on a line of its own; the stop and what it waits for do the same here (LINE).
PIECES = {
    "en": {
        "first": "First unplug the boiler.",
        "photo_thermo": "Then take a photo of the wires on that other thermostat.",
        "photo_device": "Then take a photo of the wires on that other device.",
        "terminals": "Are you taking wires off the boiler? Photograph those terminals too.",
        "thermo": "Disconnect that other thermostat from your boiler.",
        "device": "Disconnect that other device from your boiler.",
        "apart": "Keep the loose ends apart and away from the boiler's terminals.",
        "plug": "Plug the boiler in again.",
        "plug_resume": "Plug the boiler in again and tap Control again.",
        "plug_restart": "Plug the boiler in again and tap Restart Hub.",
        "ask": "Not sure? Ask your installer.",
        "cannot": "If you cannot disconnect that device, tap Choose address.",
    },
    "nl": {
        "first": "Haal eerst de stekker van de ketel eruit.",
        "photo_thermo": "Maak daarna een foto van de draden op die andere thermostaat.",
        "photo_device": "Maak daarna een foto van de draden op dat andere apparaat.",
        "terminals": "Maak je draden los op de ketel? Fotografeer dan ook die klemmen.",
        "thermo": "Koppel dan die andere thermostaat los van je ketel.",
        "device": "Koppel dan dat andere apparaat los van je ketel.",
        "apart": "Houd de losse einden uit elkaar en weg van de ketelklemmen.",
        "plug": "Steek de stekker van de ketel er weer in.",
        "plug_resume": "Steek de stekker van de ketel er weer in en tik op Weer regelen.",
        "plug_restart": "Steek de stekker van de ketel er weer in en tik op Hub herstarten.",
        "ask": "Twijfel je? Vraag het je installateur.",
        "cannot": "Kun je dat apparaat niet loskoppelen, tik dan op Adres kiezen.",
    },
}


LINE = "\n\n"


def _loosen(lang, what, end):
    words = PIECES[lang]
    photo = words["first"] + " " + words["photo_" + what]
    return LINE.join((photo, words["terminals"], words[what], words["apart"], words[end], words["ask"]))


ADDRESS_WORDS = {
    "en": {
        "head": {"lock": "Another device on your boiler uses the same address as the Hub.",
                 "no_answer": "Your boiler does not answer the Hub.",
                 "awaits": "The Hub is waiting for your confirmation."},
        "should": "So the Hub asks your boiler for no heat now. Not even if it gets colder than 8 °C in the house. "
                  "The Hub changes nothing about your hot water.",
        "watched": "The Hub does not control your boiler. So this changes nothing about the warmth in the house.",
        # The wait for the confirmation (H2: only while the Hub should control) says why first; its heat begins "Until you do".
        "awaits_why": "Confirm that the Hub may control your boiler. You also have to do that again when its address has changed.",
        "awaits_heat": "Until you confirm, the Hub asks for no heat. Not even if it gets colder than 8 °C in the house. "
                       "The Hub changes nothing about your hot water.",
        "do": "Open the Hub page. It tells you what you can do.",
        # P10 3 and 4: what to do, in the words of the Hub's page.
        "do_lock": LINE.join(("Open the Hub page.", _loosen("en", "device", "plug_restart"), PIECES["en"]["cannot"])),
        "do_no_answer": "Open the Hub page. If your boiler is off, switch it on and this message goes away.\n\nIf it stays, the Hub's "
                        "address may not suit your boiler. Then tap Choose address and choose the standard address again.",
    },
    "nl": {
        "head": {"lock": "Een ander apparaat aan je ketel gebruikt hetzelfde adres als de Hub.",
                 "no_answer": "Je ketel antwoordt de Hub niet.",
                 "awaits": "De Hub wacht op je bevestiging."},
        "should": "Daarom vraagt de Hub je ketel nu geen warmte. Ook niet als het in huis kouder wordt dan 8 °C. "
                  "Aan je warm water verandert de Hub niets.",
        "watched": "De Hub regelt je ketel niet, dus aan de warmte in huis verandert hierdoor niets.",
        "awaits_why": "Bevestig dat de Hub je ketel mag regelen. Dat moet ook opnieuw als zijn adres is veranderd.",
        "awaits_heat": "Tot je bevestigt, vraagt de Hub geen warmte. Ook niet als het in huis kouder wordt dan 8 °C. "
                       "Aan je warm water verandert de Hub niets.",
        "do": "Open de pagina van de Hub. Daar staat wat je kunt doen.",
        "do_lock": LINE.join(("Open de pagina van de Hub.", _loosen("nl", "device", "plug_restart"), PIECES["nl"]["cannot"])),
        "do_no_answer": "Open de pagina van de Hub. Staat je ketel uit, zet hem dan aan en de melding verdwijnt vanzelf.\n\nBlijft zij staan, "
                        "dan past het adres van de Hub misschien niet bij je ketel. Tik dan op Adres kiezen en kies weer het standaardadres.",
    },
}


def _address_texts(lang):
    """{text key: sentence} of the three messages in a language: ``active_<word>`` (should control) and
    ``active_<word>_watched`` (only watched); the wait for the confirmation has one column."""
    words, texts = ADDRESS_WORDS[lang], {}
    for word, message in ADDRESS_MESSAGE.items():
        head = words["head"][message]
        if message == "awaits":
            texts["active_" + word] = LINE.join((head + " " + words["awaits_why"], words["awaits_heat"], words["do"]))
            continue
        what = words["do_" + message]
        should = LINE.join((head, words["should"]))  # the head is a paragraph of its own: no more than three sentences in one
        texts["active_" + word] = LINE.join((should, what))
        texts["active_" + word + "_watched"] = LINE.join((head + " " + words["watched"], what))
        if message == "lock":
            for step, sentence in RESUME_LOCK[lang].items():
                texts["active_" + word + "_resume_" + step] = LINE.join((should, sentence))
                texts["active_" + word + "_watched_resume_" + step] = LINE.join((head + " " + words["watched"], sentence))
    return texts


def _address_short(lang):
    """{problem id: short title}: the head of the message (without its full stop, as the other short titles)."""
    return {"active_" + word: ADDRESS_WORDS[lang]["head"][message].rstrip(".") for word, message in ADDRESS_MESSAGE.items()}


# 1.4.14 (EISEN-NA-EEN-STOP-1414 N5, round 2): the EMS+ route stopped itself until a restart (``active.demoted``; only the Hub).
# The head, the sentence about the heat and what you do are the Hub's word for word (data/html/ems-address.js,
# test_stop_until_restart.py); "Open the Hub page." is Home Assistant's own, as with the address (it has not the Hub's button).
# After another thermostat a restart alone is not enough: the Hub dropped the confirmation, so letting it control again is the last
# step. Is that already done before the restart (``active.confirmation``), then only the thermostat and the restart are left.
# After the read-back stop the restart is enough. What happened and what it means are one paragraph, where you do it the next,
# then what you do: no paragraph has more than two sentences (the writing frame).
STOP_WORDS = {
    "en": {
        "head": {"foreign": "The Hub has stopped, because another thermostat also asked your boiler for heat.",
                 "readback": "The Hub has stopped, because your boiler twice did not do what the Hub asked."},
        "house": "The Hub is not heating your house now. The Hub changes nothing about your hot water.",
        "open": "Open the Hub page.",
        "do": {"foreign": _loosen("en", "thermo", "plug_restart"),
               "readback": "Tap Restart Hub. After that it controls your boiler again by itself."},
        "again": "After the restart, open Settings, then Heating and boiler, and confirm with Go to confirm.",
        "named": "that other thermostat",
        "may_be": "There may also be another thermostat on your boiler.",
        "heard": "The Hub also heard another thermostat on your boiler.",
    },
    "nl": {
        "head": {"foreign": "De Hub is gestopt, want een andere thermostaat vroeg je ketel ook om warmte.",
                 "readback": "De Hub is gestopt, want je ketel deed twee keer niet wat de Hub vroeg."},
        "house": "De Hub maakt je huis nu niet warm. Aan je warm water verandert de Hub niets.",
        "open": "Open de pagina van de Hub.",
        "do": {"foreign": _loosen("nl", "thermo", "plug_restart"),
               "readback": "Tik op Hub herstarten. Daarna regelt hij vanzelf weer je ketel."},
        "again": "Open na de herstart Instellingen, dan Verwarming en ketel, en bevestig bij 'Naar de bevestiging'.",
        "named": "die andere thermostaat",
        "may_be": "Er kan ook een andere thermostaat op je ketel zitten.",
        "heard": "De Hub hoorde ook een andere thermostaat op je ketel.",
    },
}


# 1.4.14 (WEER-REGELEN-1414): what you do, when the Hub tells what its stop or its address lock waits for (resume.py; GET
# /config/heating/resume). Word for word the Hub's own sentences; without that answer (older Hub software) the words above stay.
# Home Assistant's own: "where" (its button is not on a Hub page) and "on_page" (it has not the Hub's button Choose address).
# "_one": the sentence for one minute; "_asked": the owner pressed already; "_then": the lock opens by itself while the stop
# still waits for the press; "tried": the press at the lock is taken, the boiler's next turn has not come yet.
def _resume_stop(lang, *, quiet_one, quiet, already, not_yet, zero, no_confirm, nothing_now, check, address, pressed,
                 nothing, again, left, back_first, where):
    loose = LINE.join((already, not_yet, _loosen(lang, "thermo", "plug")))
    steps = {"disconnect": LINE.join((_loosen(lang, "thermo", "plug_resume"), where)), "again": LINE.join((again, where)),
             "left": left, "back": LINE.join((back_first, _loosen(lang, "thermo", "plug_restart"))),
             "zero": zero, "zero_asked": LINE.join((pressed, zero, nothing)),
             "address": address, "address_asked": LINE.join((pressed, address, nothing)),
             "no_confirm": no_confirm,
             "no_turns": LINE.join((nothing_now, PIECES[lang]["first"], check, PIECES[lang]["plug_restart"], PIECES[lang]["ask"]))}
    for key, say in (("quiet", quiet), ("quiet_one", quiet_one)):
        steps[key] = say + LINE + loose
        steps[key.replace("quiet", "quiet_asked")] = LINE.join((pressed, say, loose))
    return steps


def _resume_lock(lang, *, quiet_one, quiet, press_one, press, already, not_yet, turn, turn_only, then, then_fold, tried, button,
                 no_turns, on_page, where):
    escape = PIECES[lang]["cannot"] + " " + on_page
    opens = LINE.join((already, not_yet, _loosen(lang, "device", "plug")))
    after = LINE.join((not_yet, _loosen(lang, "device", "plug")))
    steps = {"turn": turn, "turn_then": LINE.join((turn_only, then, where)), "tried": tried, "no_turns": no_turns,
             "button": LINE.join((button, _loosen(lang, "device", "plug_resume"), escape, where))}
    for one, say, used in (("", quiet, press), ("_one", quiet_one, press_one)):
        steps["quiet" + one] = LINE.join((say, opens, escape))
        steps["quiet_then" + one] = LINE.join((say, after, then_fold, escape, where))
        steps["quiet_press" + one] = LINE.join((used, after, escape, where))
    return steps


RESUME_STOP = {
    "en": _resume_stop(
        "en",
        quiet_one="If that other thermostat stays quiet for {minutes} more minute, the Hub controls again by itself.",
        quiet="If that other thermostat stays quiet for {minutes} more minutes, the Hub controls again by itself.",
        already="Already disconnected that other thermostat? Then you only need to wait.",
        not_yet="Not disconnected yet?",
        zero="The Hub is waiting for an answer from your boiler. After that the Hub controls again by itself.",
        no_confirm="Your boiler gives the Hub no answer. Tap Restart Hub.",
        nothing_now="The Hub can ask your boiler nothing now.",
        check="Then check that the two wires to your boiler are attached.",
        address="The Hub is waiting for the first answer of your boiler.",
        pressed="The Hub received your tap on Control again.",
        nothing="You need not do anything.",
        again="Tap Control again to try once more. Does it happen again after that? Call your installer.",
        left="Tap Restart Hub. Only after that can you let the Hub control your boiler again.",
        back_first="Only after a restart can you let the Hub control your boiler again.",
        where="The button Control again is at the Hub device in Home Assistant."),
    "nl": _resume_stop(
        "nl",
        quiet_one="Blijft die andere thermostaat nog {minutes} minuut stil, dan regelt de Hub vanzelf weer.",
        quiet="Blijft die andere thermostaat nog {minutes} minuten stil, dan regelt de Hub vanzelf weer.",
        already="Heb je die andere thermostaat al losgekoppeld? Dan hoef je alleen te wachten.",
        not_yet="Nog niet losgekoppeld?",
        zero="De Hub wacht op antwoord van je ketel. Daarna regelt de Hub vanzelf weer.",
        no_confirm="Je ketel geeft geen antwoord aan de Hub. Tik op Hub herstarten.",
        nothing_now="De Hub kan nu niets aan je ketel vragen.",
        check="Kijk dan of de twee draden naar je ketel vastzitten.",
        address="De Hub wacht op het eerste antwoord van je ketel.",
        pressed="De Hub heeft je tik op Weer regelen ontvangen.",
        nothing="Je hoeft niets te doen.",
        again="Tik op Weer regelen om het opnieuw te proberen. Gebeurt het daarna weer? Bel je installateur.",
        left="Tik op Hub herstarten. Pas daarna kun je de Hub je ketel weer laten regelen.",
        back_first="Pas na een herstart kun je de Hub je ketel weer laten regelen.",
        where="De knop Weer regelen staat bij het apparaat van de Hub in Home Assistant."),
}
RESUME_LOCK_THEN = {"en": "After that, you still need to tap Control again once.",
                    "nl": "Daarna moet je nog een keer op Weer regelen tikken."}
# Where the steps are folded between the two sentences, "after that" says after what.
RESUME_LOCK_THEN_FOLD = {"en": "After that new try, you still need to tap Control again once.",
                         "nl": "Na die nieuwe poging moet je nog een keer op Weer regelen tikken."}
RESUME_LOCK = {
    "en": _resume_lock(
        "en",
        quiet_one="If that other device stays quiet for {minutes} more minute, the Hub tries again.",
        quiet="If that other device stays quiet for {minutes} more minutes, the Hub tries again.",
        press_one="If that other device stays quiet for {minutes} more minute, you can tap Control again.",
        press="If that other device stays quiet for {minutes} more minutes, you can tap Control again.",
        already="Already disconnected that other device? Then you only need to wait.",
        not_yet="Not disconnected yet?",
        turn="The Hub has not heard the other device for ten minutes. It tries again shortly, you need not do anything.",
        turn_only="The Hub has not heard the other device for ten minutes. It tries again shortly.",
        then=RESUME_LOCK_THEN["en"],
        then_fold=RESUME_LOCK_THEN_FOLD["en"],
        tried="The Hub received your tap on Control again. It tries at the next chance.",
        button="The Hub already tried three times.",
        no_turns="The Hub can ask your boiler nothing now, so it cannot check the address. Restart the Hub.",
        on_page="That button is on the Hub page.",
        where="The button Control again is at the Hub device in Home Assistant."),
    "nl": _resume_lock(
        "nl",
        quiet_one="Blijft dat andere apparaat nog {minutes} minuut stil, dan probeert de Hub het opnieuw.",
        quiet="Blijft dat andere apparaat nog {minutes} minuten stil, dan probeert de Hub het opnieuw.",
        press_one="Blijft dat andere apparaat nog {minutes} minuut stil, dan kun je op Weer regelen tikken.",
        press="Blijft dat andere apparaat nog {minutes} minuten stil, dan kun je op Weer regelen tikken.",
        already="Heb je dat andere apparaat al losgekoppeld? Dan hoef je alleen te wachten.",
        not_yet="Nog niet losgekoppeld?",
        turn="De Hub hoort het andere apparaat tien minuten niet meer. De Hub probeert het zo opnieuw, je hoeft niets te doen.",
        turn_only="De Hub hoort het andere apparaat tien minuten niet meer. De Hub probeert het zo opnieuw.",
        then=RESUME_LOCK_THEN["nl"],
        then_fold=RESUME_LOCK_THEN_FOLD["nl"],
        tried="De Hub heeft je tik op Weer regelen ontvangen. De Hub probeert het bij de volgende gelegenheid.",
        button="De Hub probeerde het al drie keer.",
        no_turns="De Hub kan nu niets aan je ketel vragen en het adres niet nakijken. Herstart de Hub.",
        on_page="Die knop staat op de pagina van de Hub.",
        where="De knop Weer regelen staat bij het apparaat van de Hub in Home Assistant."),
}


def stop_values(status):
    """Which steps the stop asks for. {"confirmed": True}: the Hub was already let control again after another thermostat, before
    the restart. {"unconfirmed": True} (P10): after the read-back stop another thermostat wiped the confirmation, so the steps are
    those after another thermostat."""
    why = hub_stopped(status)
    if not why:
        return {}
    confirmed = type(_active(status).get("confirmation")) is dict
    if why == "foreign":
        return {"confirmed": True} if confirmed else {}
    return {} if confirmed else {"unconfirmed": True}


def _stop_texts(lang):
    words = STOP_WORDS[lang]

    def text(why, *steps):
        return "\n\n".join((words["head"][why], words["house"], words["open"]) + steps)

    def restart_in_sight(lang_steps):
        """Before the step "after the restart" the order to restart comes after "Not sure?", as the Hub's pages show it: folded()
        then leaves it in sight."""
        plug, ask = PIECES[lang]["plug_restart"], PIECES[lang]["ask"]
        return lang_steps.replace(plug + LINE + ask, ask + LINE + plug)

    def introduced(said, sentence):
        """After the read-back stop: another thermostat is mentioned before anything calls it "that other" one."""
        lines = said.split(LINE)
        first = next((n for n, line in enumerate(lines) if words["named"] in line), None)
        return said if first is None else LINE.join((*lines[:first], words[sentence], *lines[first:]))

    resumed = {f"active_stop_{why}_resume_{step}": "\n\n".join((words["head"][why], words["house"], sentence))
               for why in STOPS for step, sentence in RESUME_STOP[lang].items()}
    for step in RESUME_STOP[lang]:
        key = "active_stop_readback_resume_" + step
        resumed[key] = introduced(resumed[key], "heard" if step.startswith("quiet") else "may_be")
    return {**resumed,
            "active_stop_foreign": text("foreign", restart_in_sight(words["do"]["foreign"]), words["again"]),
            "active_stop_foreign_confirmed": text("foreign", words["do"]["foreign"]),
            "active_stop_readback": text("readback", words["do"]["readback"]),
            "active_stop_readback_unconfirmed": introduced(text("readback", restart_in_sight(words["do"]["foreign"]), words["again"]), "may_be")}


def _stop_short(lang):
    return {"active_stop_" + why: STOP_WORDS[lang]["head"][why].rstrip(".") for why in STOPS}


# 1.4.14 (Z9, Z12): the boiler kept burning and the Hub gave it back. The first four paragraphs are the Hub's word for word, in
# both languages (data/html: window.otKeptSay); the last one is Home Assistant's own (it has no button for this).
KEPT_BURNING = {
    "en": ("Your boiler kept burning while the Hub asked for no heat. That happened twice.",
           "The Hub does not control your boiler now, so your house can cool down. The Hub changes nothing about your hot water.\n\n"
           "It asks the boiler for nothing, even if a room drops below 8 °C.",
           "Is the boiler still burning? Then switch it off on the boiler itself, or pull its plug out of the socket.",
           "Do you think something else caused it? Then you can let the Hub control again.",
           "You do that on the Hub page with 'Let the Hub control again'.",
           "Do you go back to your old thermostat? First unplug the boiler.",
           "Does your boiler have no plug? Then ask your installer.",
           "Take the Hub's two wires off the boiler.\n\nDo you want the Hub to keep watching? Then they may stay.",
           "Reconnect your old thermostat.",
           "Plug the boiler in again.",
           "Not sure? Ask your installer."),
    "nl": ("Je ketel bleef branden terwijl de Hub geen warmte vroeg. Dat gebeurde twee keer.",
           "De Hub regelt je ketel nu niet, dus je huis kan afkoelen. Aan je warm water verandert de Hub niets.\n\n"
           "Hij vraagt de ketel niets, ook niet als een ruimte onder 8 °C komt.",
           "Brandt de ketel nog door? Zet hem dan op de ketel zelf uit, of haal zijn stekker uit het stopcontact.",
           "Denk je dat iets anders de oorzaak was? Dan kun je de Hub weer laten regelen.",
           "Dat doe je op de pagina van de Hub met 'De Hub weer laten regelen'.",
           "Ga je terug naar je oude thermostaat? Haal dan eerst de stekker van de ketel eruit.",
           "Heeft je ketel geen stekker? Vraag dan je installateur.",
           "Haal de twee draden van de Hub van de ketel.\n\nWil je dat de Hub blijft meekijken? Dan mogen ze blijven zitten.",
           "Sluit je oude thermostaat weer aan.",
           "Steek de stekker van de ketel er weer in.",
           "Twijfel je? Vraag het je installateur."),
}
# On OpenTherm (hub.boiler_link) the Hub's words of that variant: the two wires come out of the Hub before the old thermostat goes back.
KEPT_BURNING_WIRES = {
    "en": ("Take the two wires out of the Hub's OpenTherm terminal.",
           "Never connect the two wires to each other.",
           "Did you use your old thermostat's wires?",
           "Put those wires back on that thermostat, as on your photo.",
           "If you used your own cable, take it off the boiler and put it away.",
           "Then put your old thermostat's wires back on the boiler, as on your photo.",
           "Check that their other ends are on your old thermostat.",
           "Check that no wire end hangs loose. Then plug the boiler in again."),
    "nl": ("Haal de twee draden uit de OpenTherm-klem van de Hub.",
           "Sluit de twee draden nooit op elkaar aan.",
           "Gebruikte je de draden van je oude thermostaat?",
           "Zet die draden terug op die thermostaat, zoals op je foto.",
           "Gebruikte je een eigen kabel, haal die dan van de ketel en berg hem op.",
           "Zet dan de draden van je oude thermostaat terug op de ketel, zoals op je foto.",
           "Kijk of hun andere einden op je oude thermostaat zitten.",
           "Kijk of er geen draadeinde los hangt. Steek dan de stekker van de ketel er weer in."),
}


def _kept_burning_texts(lang):
    said = KEPT_BURNING[lang]
    plug = said.index(PIECES[lang]["plug"])  # before it: the Hub's two wires and the old thermostat; all three make way for the OpenTherm steps
    return {"kept_burning": LINE.join(said),
            "kept_burning_wires": LINE.join((*said[:plug - 2], *KEPT_BURNING_WIRES[lang], *said[plug + 1:]))}


KEPT_BURNING_SHORT = {"en": "Your boiler kept burning", "nl": "Je ketel bleef branden"}
# The notices that would say or suggest that the Hub controls the boiler or heats; never beside KEPT_BURNING.
KEPT_BURNING_HIDES = tuple("active_" + word for word in (*ACTIVE_WARNINGS, "address_awaits_takeover")) + (
    "awaiting_confirmation", "room_slow")
# P2: for the messages of a stop, the number of opening paragraphs that say what happened and what it means; what follows
# are the steps the house card numbers. A message without an entry is shown as one text.
STEP_HEADS = {"active_stop_foreign": 2, "active_stop_readback": 2, "active_foreign_controller": 1, "kept_burning": 2,
              **{"active_address_" + word: 2 for word in ("in_use", "no_answer", "no_turn", "not_delivered", "lock")}}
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
        "room_without_measurement_quiet": "{room}: no measurement in this room. Check the sensor's battery and distance.",
        "room_without_measurement_quiet_source": "{room}: no measurement in this room. Check {source} in Home Assistant; "
                                                 "for a Bluetooth sensor, its battery and distance to the Hub.",
        "e32_offline": "The Hub has not reported for more than 10 minutes. Check its power and Wi-Fi.",
        "e32_stalled": "The Hub's room values have not come in for more than 15 minutes, so Home Assistant shows "
                       "them as unavailable. Restart the Hub.",
        "awaiting_confirmation": "The Hub is not controlling your boiler yet. Open the Hub page and confirm that it may do that.",
        "awaiting_confirmation_thermostat": LINE.join((
            "The Hub is not controlling your boiler yet.",
            "First unplug the boiler. Then take a photo of the wires on your old thermostat.",
            "Are you taking wires off the boiler? Photograph those terminals too.",
            "Disconnect your old thermostat from the boiler. Keep the loose ends apart and away from the boiler's terminals.",
            "Plug the boiler in again.",
            "Open the Hub page. Then tap 'Go to confirm' and confirm it.",
            "Not sure? Ask your installer.",)),
        "pressure_low": "The water pressure is low ({pressure} bar). Top up the heating system.",
        "pressure_high": "The water pressure is high ({pressure} bar). Have the expansion vessel checked.",
        "active_foreign_controller": LINE.join((
            "The Hub has stopped, because another thermostat also asked your boiler for heat. The Hub is not asking your boiler for heat now.",
            "First unplug the boiler. Then take a photo of the wires on that other thermostat.",
            "Are you taking wires off the boiler? Photograph those terminals too.",
            "Disconnect that other thermostat from the boiler. Keep the loose ends apart and away from the boiler's terminals.",
            "Plug the boiler in again.",
            "Open the Hub page. Then tap 'Go to confirm' and confirm again.",
            "Not sure? Ask your installer.",)),
        # R13 round 3 (P9): what is going on, what it means for the house, what to do. Which sentence about the heat follows the figure the
        # boiler gets (request.sent_flow_c, 30 or 0 while the Hub holds the boiler); a Hub of 1.4.12 cannot say it, so its sentence is
        # true in both cases.
        "active_measurement_lost": "The Hub no longer knows how warm it is in the house. It no longer gets a temperature from the rooms it heats.\n\nYour rooms are not being kept at the wanted temperature now.\n\nLook at Rooms to see which thermometer sends nothing, and check its battery.",
        "active_measurement_lost_heat": "The Hub no longer knows how warm it is in the house. It no longer gets a temperature from the rooms it heats.\n\nAnother room is below 8 °C, so it keeps the boiler on low. Your rooms are not being kept at the wanted temperature now.\n\nLook at Rooms to see which thermometer sends nothing, and check its battery.",
        "active_measurement_lost_none": "The Hub no longer knows how warm it is in the house. It no longer gets a temperature from the rooms it heats.\n\nSo it is not asking the boiler for heat now, and your house can cool down. Heating carries on by itself when it gets a temperature again.\n\nLook at Rooms to see which thermometer sends nothing, and check its battery.",
        "active_boiler_no_response": "The boiler does not respond to the Hub's heat request.\n\n"
                                   "Check that the boiler is on.\n\nIf it is, unplug the boiler, check the two wires and plug it in again.",
        "active_transmit_failed": "The Hub cannot send its heat request to the boiler. "
                                 "Unplug the boiler, check the two wires and plug it in again.",
        **_address_texts("en"),  # R13 A1: the three messages of the address
        **_stop_texts("en"),
        **_kept_burning_texts("en"),
        "room_slow": "{room} asks for heat but has stayed more than {margin} °C below its target for "
                     "{hours} hours. Check that the radiators or floor heating get warm and that the highest water "
                     "temperature (on the boiler and on the Hub under Settings → Heating and boiler → "
                     "Smart warm-up and heating curve) is high enough.",
        "session_lost": "The Hub still reports to Home Assistant. The connection for the rooms' targets does not "
                        "work. This has lasted more than {minutes} minutes.\n\nIf it does not recover by itself, open the integration: "
                        "Configure → Hub connection.",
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
        "room_without_measurement_quiet": "{room}: geen meting in deze ruimte. Controleer de batterij en de afstand van de "
                                          "sensor.",
        "room_without_measurement_quiet_source": "{room}: geen meting in deze ruimte. Controleer {source} in Home "
                                                 "Assistant; bij een Bluetooth-sensor de batterij en de afstand tot de Hub.",
        "e32_offline": "De Hub meldt zich al meer dan 10 minuten niet. Controleer de stroom en de wifi.",
        "e32_stalled": "De ruimtewaarden van de Hub komen al meer dan 15 minuten niet binnen, dus Home Assistant "
                       "toont ze als niet beschikbaar. Herstart de Hub.",
        "awaiting_confirmation": "De Hub regelt je ketel nog niet. Open de pagina van de Hub en bevestig dat hij het mag doen.",
        "awaiting_confirmation_thermostat": LINE.join((
            "De Hub regelt je ketel nog niet.",
            "Haal eerst de stekker van de ketel eruit. Maak daarna een foto van de draden op je oude thermostaat.",
            "Maak je draden los op de ketel? Fotografeer dan ook die klemmen.",
            "Koppel je oude thermostaat los van de ketel. Houd de losse einden uit elkaar en weg van de ketelklemmen.",
            "Steek de stekker van de ketel er weer in.",
            "Open de pagina van de Hub. Tik daarna op 'Naar de bevestiging' en bevestig dat.",
            "Twijfel je? Vraag het je installateur.",)),
        "pressure_low": "De waterdruk is laag ({pressure} bar). Vul de cv-installatie bij.",
        "pressure_high": "De waterdruk is hoog ({pressure} bar). Laat het expansievat controleren.",
        "active_foreign_controller": LINE.join((
            "De Hub is gestopt, want een andere thermostaat vroeg je ketel ook om warmte. De Hub vraagt je ketel nu geen warmte.",
            "Haal eerst de stekker van de ketel eruit. Maak daarna een foto van de draden op die andere thermostaat.",
            "Maak je draden los op de ketel? Fotografeer dan ook die klemmen.",
            "Koppel die andere thermostaat los van de ketel. Houd de losse einden uit elkaar en weg van de ketelklemmen.",
            "Steek de stekker van de ketel er weer in.",
            "Open de pagina van de Hub. Tik daarna op 'Naar de bevestiging' en bevestig opnieuw.",
            "Twijfel je? Vraag het je installateur.",)),
        "active_measurement_lost": "De Hub weet niet meer hoe warm het in huis is. Van de ruimtes die hij verwarmt, krijgt hij geen temperatuur meer door.\n\nJe ruimtes worden nu niet op de gewenste temperatuur gehouden.\n\nKijk bij Ruimtes welke thermometer niets meer stuurt, en controleer zijn batterij.",
        "active_measurement_lost_heat": "De Hub weet niet meer hoe warm het in huis is. Van de ruimtes die hij verwarmt, krijgt hij geen temperatuur meer door.\n\nIn een andere ruimte is het onder 8 °C, dus laat hij de ketel laag stoken. Je ruimtes worden nu niet op de gewenste temperatuur gehouden.\n\nKijk bij Ruimtes welke thermometer niets meer stuurt, en controleer zijn batterij.",
        "active_measurement_lost_none": "De Hub weet niet meer hoe warm het in huis is. Van de ruimtes die hij verwarmt, krijgt hij geen temperatuur meer door.\n\nDaarom vraagt hij de ketel nu geen warmte, en kan je huis afkoelen. Krijgt hij weer een temperatuur door, dan gaat het verwarmen vanzelf verder.\n\nKijk bij Ruimtes welke thermometer niets meer stuurt, en controleer zijn batterij.",
        "active_boiler_no_response": "De ketel reageert niet op de warmtevraag van de Hub.\n\n"
                                   "Controleer of de ketel aan staat.\n\nHaal dan de stekker van de ketel eruit en controleer de twee draden.\n\n"
                                   "Steek de stekker van de ketel er weer in.",
        "active_transmit_failed": "De Hub kan zijn warmtevraag niet naar de ketel sturen. "
                                 "Haal de stekker van de ketel eruit, controleer beide draden en steek hem er weer in.",
        **_address_texts("nl"),  # R13 A1: the three messages of the address
        **_stop_texts("nl"),
        **_kept_burning_texts("nl"),
        "room_slow": "{room} vraagt warmte, maar blijft al {hours} uur meer dan {margin} °C onder de gewenste "
                     "temperatuur. Kijk of de radiatoren of de vloerverwarming warm worden en of de hoogste "
                     "watertemperatuur (op de ketel en op de Hub onder Instellingen → Verwarming en ketel → "
                     "Slim opwarmen en stooklijn) hoog genoeg is.",
        "session_lost": "De Hub meldt zich nog. De verbinding voor de doeltemperaturen van de ruimtes werkt niet. "
                        "Dat duurt al meer dan {minutes} minuten.\n\nHerstelt het niet vanzelf, open dan de integratie: Configureren "
                        "→ Hub-verbinding.",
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


def measurement_lost_values(hub):
    """R13 round 3 (P9): {"lost": "heat", "sent": 30} while the Hub holds the boiler with a figure, {"lost": "none"} while it asks the
    boiler nothing (``request.sent_flow_c`` 0 or empty on a Hub of 1.4.13: it has ``request.frost_wanted``), and {} on a Hub of 1.4.12
    (it cannot say: its sentence is true in both cases)."""
    status = getattr(hub, "status", None)
    request = status.get("request") if type(status) is dict else None
    if type(request) is not dict or type(request.get("frost_wanted")) is not bool:
        return {}
    sent = _number(request.get("sent_flow_c")) if request.get("sent_flow_c") is not None else None
    return {"lost": "heat", "sent": int(sent)} if sent else {"lost": "none"}


def only_watched(hub):
    """R13 T3: the Hub says it should not control the boiler (``active.should_control`` false, H1): its messages of the address
    then say that nothing changes for the heat. True, missing (older Hub software, the old gateway) or any other value is the
    careful column: the Hub should control it."""
    active = getattr(hub, "active", None)
    active = active if type(active) is dict else _active(hub.status)
    return bool(active) and active.get("should_control") is False


def kept_burning(hub):
    """1.4.14 (Z12): the Hub gave the boiler back because it kept burning (``active.kept_burning``). The field is there only while
    that is so, and ``0`` (no time known) counts too. A Hub on 1.4.13 or older never has it."""
    active = getattr(hub, "active", None)
    active = active if type(active) is dict else _active(hub.status)
    return bool(active) and "kept_burning" in active


def kept_burning_values(hub):
    """{"wires": True} on a Hub whose boiler is on OpenTherm; {} on EMS and while the link is not known (as the Hub's own pages)."""
    link = getattr(hub, "boiler_link", None)
    return {"wires": True} if link is not None and link() == "opentherm" else {}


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


def takeover_over(hub):
    """The plan is on active and the guard does not hold the boiler: the takeover ended (or never was). Why: ``setup.takeover_ended``."""
    status = hub.status
    active = _active(status)
    return (type(status) is dict and status.get("mode") == "active"
            and (active.get("state") if active else None) not in ("active", "stopped_measurement_lost", "arming"))


def ended_by_thermostat(hub):
    """Another thermostat ended the takeover and it still is ended: ``setup.takeover_ended`` (read from /status, hub_reads.py)
    while the plan is on active and the guard does not hold the boiler again."""
    return getattr(hub, "takeover_ended", None) == "other_thermostat" and takeover_over(hub)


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
        self.ended = False  # another thermostat ended the takeover (takeover_ended): a fact, shown at once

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
        stopped = hub_stopped(hub.status)  # 1.4.14 N5: no room gets heat, so no advice on its radiators
        # S6 point 14: nor where no line may say a room asks for heat (the advice says "asks for heat").
        for room_id, room in hub.rooms.items() if not (stopped or hub_no_ask(hub)) else ():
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
        everything = active.get("warnings") if active else None
        everything = everything if type(everything) is list else []
        # The ordinary warnings count only in active mode, after five minutes (as before). 1.4.13 (M4): the cause of the address
        # counts in every mode, at once (the Hub sends nothing to the boiler under it, in whatever state it waits), and takes the
        # place of "Check the cable" and of "confirm the takeover" (confirming does not help while nothing can be sent).
        current = [w for w in everything if w in ACTIVE_WARNINGS] if status.get("mode") == "active" else []
        # R13 P12 C1: the warning measurement_lost comes as soon as ONE room lost its reading (the Hub still heats the others). The
        # notice about the whole house is true only while the guard stands in stopped_measurement_lost; one room has its own notice.
        # No guard state at all (older software): as before.
        guard_state = active.get("state") if active else None
        if type(guard_state) is str and guard_state != "stopped_measurement_lost":
            current = [w for w in current if w != "measurement_lost"]
        # R13 P12 C2: another thermostat stopped the Hub (takeover_ended, read from /status): the guard then waits in shadow while the
        # plan is still active (first a minute in stopping, then shadow; should_control is still true in that minute, so not on that). The notice
        # stays until a new confirmation (the reason goes) or the plan goes to watching only.
        # 1.4.14: it shows at once: after a stop and its restart it is the way to let the Hub control again.
        self.ended = ended_by_thermostat(hub)
        if self.ended and "foreign_controller" not in current:
            current.append("foreign_controller")
        cause = next((w for w in ADDRESS_WARNINGS if w in everything), None)
        if cause:
            current = [w for w in current if w not in ("boiler_no_response", "transmit_failed")] + [cause]
        # 1.4.14 N5: the stop until a restart, in every mode, as on the Hub's Overview (where the message of the address goes first).
        # It takes the place of "Check the cable" and, for another thermostat, of "confirm again": neither lifts the stop.
        stopped = hub_stopped(status)
        stop = "stop_" + stopped if not cause and stopped else None
        if stop:
            # "Check the cable" and "confirm again" do not lift the stop; "heating carries on by itself" is not so during it.
            gone = ("boiler_no_response", "transmit_failed", "foreign_controller", "measurement_lost")
            current = [stop] + [w for w in current if w not in gone]
        self.active = {w: self.active.get(w, now) for w in current}
        if cause or stop or not awaiting_confirmation(hub) or first_takeover(hub):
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
            if kept_burning(hub):
                result.append(("kept_burning", kept_burning_values(hub)))
            if self.awaiting is not None and now - self.awaiting >= AWAITING_CONFIRMATION_SECONDS:
                # The same problem id either way; the words name the old thermostat only when there was one.
                values = {"thermostat": True} if thermostat_seen(hub) else {}
                from .e32_reconfirm import reconfirm_required, story_facts
                if reconfirm_required(hub):  # P13: after a new confirmation is asked, one story (why, what for the house, what to do)
                    values["story"] = story_facts(hub)
                result.append(("awaiting_confirmation", values))
            watched = only_watched(hub)
            for warning, since in self.active.items():
                at_once = warning in ADDRESS_WARNINGS or warning.startswith("stop_") or warning == "foreign_controller" and self.ended
                if at_once or now - since > ACTIVE_WARNING_SECONDS:
                    # R13 T3: a message of the address in the column "only watched" (the wait for the confirmation has one).
                    values = {"watched": True} if watched and ADDRESS_MESSAGE.get(warning) in ("lock", "no_answer") else {}
                    if warning.startswith("stop_"):
                        values.update(stop_step(hub) or stop_values(hub.status))
                    if ADDRESS_MESSAGE.get(warning) == "lock":
                        values.update(lock_step(hub) or {})
                    if warning == "measurement_lost":
                        values.update(measurement_lost_values(hub))
                    result.append(("active_" + warning, values))
            from .heating_link import label
            for room_id, since in self.rooms.items():
                if now - since > ROOM_LOST_SECONDS:
                    room = hub.rooms.get(room_id) or {"id": room_id}
                    values = {"room": shown.get(room_id) or label(room), "room_id": room_id}
                    if room.get("along") is True and room.get("along_floor_waits") is not True:
                        # HA-AWAY-4C: the Hub heats this room along without a reading; while it asks the boiler nothing it heats
                        # nothing along, and says only that there is no measurement (the Hub's words, room-now.js).
                        # not beside "the boiler kept burning": there the room keeps the plain sentence ("along" is stripped below)
                        quiet = not kept_burning(hub) and hub_no_ask(hub)
                        values["quiet" if quiet else "along"] = True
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
        from .floor_circuits import known_record
        if (pumps := stop_pumps(known_record(hub))):  # L102: at a stop the Hub names the plug of the manifold's pump
            result = [(key, {**values, "pumps": pumps} if key == "kept_burning" or key.startswith("active_stop_") else values)
                      for key, values in result]
        if any(key == "kept_burning" for key, _ in result):
            result = [(key, {name: value for name, value in values.items() if name != "along"})
                      for key, values in result if key not in KEPT_BURNING_HIDES]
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
        "active_measurement_lost": "The Hub no longer knows how warm it is in the house",
        "active_boiler_no_response": "Boiler does not respond",
        "active_transmit_failed": "Cannot reach the boiler",
        **_address_short("en"),  # R13 A1: the short title is the head of the message
        **_stop_short("en"),
        "kept_burning": KEPT_BURNING_SHORT["en"],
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
        "active_measurement_lost": "De Hub weet niet meer hoe warm het in huis is",
        "active_boiler_no_response": "Ketel reageert niet",
        "active_transmit_failed": "Ketel niet bereikbaar",
        **_address_short("nl"),  # R13 A1: the short title is the head of the message
        **_stop_short("nl"),
        "kept_burning": KEPT_BURNING_SHORT["nl"],
        "room_slow": "{room} blijft te koud",
        "session_lost": "Home Assistant is de Hub kwijt",
        "short_cycling_persists": "Brander slaat te vaak aan en uit",
    },
}


# L102 (13F and P8 of the Hub's stop screens): what the Hub says at its stop behind one tap, word for word (data/html/ems-address.js).
# "Back to your old thermostat": the plug of the pump of each manifold whose pump the Hub switches, then what it no longer watches.
UNWATCHED = {
    "en": "The Hub then no longer watches the highest water temperature of this manifold. The water from the boiler can be up to the "
          "highest temperature set on the boiler. Floor heating needs a maximum thermostat at the pump.",
    "nl": "De Hub let dan niet meer op de hoogste watertemperatuur van deze verdeler. Het water van de ketel kan tot de hoogste "
          "temperatuur op de ketel warm zijn. Bij vloerverwarming hoort een maximaalthermostaat bij de pomp.",
}
# "Explanation" after the read-back stop, where no steps stand in the message.
ASKED = {"en": "Your boiler did not take the water temperature the Hub asked for.",
         "nl": "Je ketel nam de watertemperatuur die de Hub vroeg niet over."}
AGAIN_CALL = {"en": "Does it happen again after that? Call your installer.", "nl": "Gebeurt het daarna weer? Bel je installateur."}


def stop_pumps(record):
    """((name, "off" or "on") per manifold whose pump the Hub switches), from the Shelly record; () without the record or such a
    manifold. name: None with one manifold; its own name, else its number (int). "off": the pump ends off without the Hub."""
    from .floor_circuits import circuits_of
    floors = [c for c in circuits_of(record) if c.get("kind") == "floor"]
    found = []
    for number, circuit in enumerate(floors, 1):
        pump = circuit.get("pump") if type(circuit.get("pump")) is dict else {}
        if circuit.get("in_use") is False or pump.get("control") is not True:
            continue
        own = circuit.get("name") if type(circuit.get("name")) is str and circuit["name"].strip() else None
        found.append((None if len(floors) == 1 else own or number, "off" if pump.get("rest") == "off" else "on"))
    return tuple(found)


def stop_folds(key, values, lang, said):
    """[(title, [paragraphs])] behind one tap each, for the message ``key`` of a stop whose sentence is ``said``; [] for others."""
    from .floor_circuits import WORDS
    lang = lang if lang in FOLD_TITLE else "en"
    stop, folds = key.startswith("active_stop_"), []
    if values.get("pumps") and (stop or key == "kept_burning"):
        words = WORDS[lang]
        lines = []
        for name, rest in values["pumps"]:
            if type(name) is int:
                name = words["manifold"] if name == 1 else words["manifold_n"].format(n=name)
            lines.append((name + ": " if name else "") + words["plug_" + rest])
        folds.append((FOLD_TITLE[lang]["back"], [*lines, UNWATCHED[lang]]))
    if key == "active_stop_readback" and PIECES[lang]["photo_thermo"] not in said:
        folds.append((FOLD_TITLE[lang]["more"], [ASKED[lang], *([] if AGAIN_CALL[lang] in said else [AGAIN_CALL[lang]])]))
    return folds


def with_folds(text, folds, lang):
    """The Repairs sentence with these tap lines: into the line of the same title that stands there, else after the sentence."""
    for title, paragraphs in folds:
        added, opening = LINE.join(paragraphs), f"<details><summary>{title}</summary>"
        start = text.find(opening)
        if start >= 0:
            end = text.index("</details>", start)
            text = text[:end] + added + LINE + text[end:]
        else:
            gap = "<br>" + LINE if text.endswith("</details>") else ""
            text = f"{text}{LINE}{gap}{opening}{LINE}{added}{LINE}</details>"
    return text


def _number(value):
    from .heating_link import number
    return number(value, -40, 85)


def render(problems, lang):
    """The plain-language reasons in a language (English or Dutch; English otherwise)."""
    from .heating_advice import fmt
    texts = TEXT.get(lang, TEXT["en"])
    def text_key(key, values):
        if values.get("lost"):  # R13 round 3 (P9): what the boiler gets while every room that is on lost its reading
            return key + "_" + values["lost"]
        if values.get("resume"):  # 1.4.14: what the stop or the address lock waits for
            return key + ("_watched" if values.get("watched") else "") + "_resume_" + values["resume"]
        if values.get("watched"):  # R13 T3: a message of the address while the Hub only watched the boiler
            return key + "_watched"
        if values.get("confirmed"):  # the stop after another thermostat: let control again, the restart still to do
            return key + "_confirmed"
        if values.get("unconfirmed"):  # P10: the read-back stop and the confirmation is gone
            return key + "_unconfirmed"
        if values.get("wires"):  # the boiler that kept burning, on OpenTherm: the two wires come out of the Hub first
            return key + "_wires"
        if values.get("along"):  # HA-AWAY-4C: a room the Hub heats along without a reading
            key += "_along"
        if values.get("quiet"):  # the same room while the Hub asks the boiler nothing
            key += "_quiet"
        return key + "_thermostat" if values.get("thermostat") else key + "_source" if values.get("source") else key

    def one(key, values):
        if values.get("story"):  # P13: the Hub waits for the new confirmation: one story, the Hub page as the place
            from .e32_reconfirm import story_text
            return story_text(lang, do="page", **values["story"])
        return texts[text_key(key, values)].format(
            **{name: fmt(value, lang) if name in ("pressure", "margin") else value for name, value in values.items()})

    return [one(key, values) for key, values in problems]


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


# 1.4.14 (EISEN-KLEIN-8, chapter 7): under Repairs a long message (ten sentences or more) keeps what is going on and what you do in
# sight; the steps stand behind one tap. Only there: ``render`` (the reasons, the phone message) stays whole. No word changes and no
# sentence moves; a tap line goes around paragraphs of the sentence. Folded is only what is a choice (back to the old thermostat) or
# what you do when waiting does not help: waiting for the confirmation stays whole, its steps are what you do before you confirm.
FOLD_SENTENCES = 10
FOLD_TITLE = {
    "en": {"back": "Back to your old thermostat", "more": "Explanation"},
    "nl": {"back": "Terug naar je oude thermostaat", "more": "Uitleg"},
}


def folded(text, lang):
    """The sentence of a long message with its steps in sight (P3; only the way out of the address lock is behind
    "Explanation"; after a boiler that kept burning the way back is folded); a short message as it is."""
    lang = lang if lang in FOLD_TITLE else "en"
    if len(re.findall(r"[.?!]'?(?=\s|$)", text)) < FOLD_SENTENCES:
        return text
    parts, pieces = text.split(LINE), PIECES[lang]
    kept = parts[0] == KEPT_BURNING[lang][0]
    if kept:  # back to the old thermostat: from that question to the end
        folds = [("back", parts.index(KEPT_BURNING[lang][5]), len(parts))]
    else:  # P3: what to do, the boiler plug first of all, stays in sight; only the way out is behind "Explanation"
        words = STOP_WORDS[lang]
        if words["open"] in parts and pieces["plug_restart"] in parts:  # "Open the Hub page" belongs with the Hub's button
            parts.remove(words["open"])
            parts.insert(parts.index(pieces["plug_restart"]), words["open"])
        folds = []
        way_out = [n for n, part in enumerate(parts) if part.startswith(pieces["cannot"])]
        if way_out:
            # with "then tap Control again" still in sight, where that button is goes along
            then = RESUME_LOCK_THEN_FOLD[lang] in parts
            folds.append(("more", way_out[0], len(parts) if then else way_out[0] + 1))
    result, done = [], 0
    for title, start, end in folds:
        result += parts[done:start]
        if done and start == done:  # two lines one under the other: the room of a paragraph, so a finger hits the right one
            result.append("<br>")
        result.append(f"<details><summary>{FOLD_TITLE[lang][title]}</summary>{LINE}{LINE.join(parts[start:end])}{LINE}</details>")
        done = end
    return LINE.join(result + parts[done:])


# EISEN-KLEIN-8 chapter 14 (V8): eight sentences, so the last paragraph (what to try when the first step does not help) goes behind
# "Explanation": at most six in sight.
LAST_BEHIND = ("active_address_no_turn", "active_address_no_answer")


def last_behind(text, lang):
    lang = lang if lang in FOLD_TITLE else "en"
    head, _, last = text.rpartition(LINE)
    return f"{head}{LINE}<details><summary>{FOLD_TITLE[lang]['more']}</summary>{LINE}{last}{LINE}</details>"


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
        shown = (reason if key.startswith("awaiting_confirmation")
                 else last_behind(reason, lang) if key in LAST_BEHIND else folded(reason, lang))
        result[item] = ("heating_problem", {"reason": with_folds(shown, stop_folds(key, values, lang, reason), lang)})
    return result


# 1.4.14 (HA13): the same problems as the end of a sentence in the Logbook, behind LOGGED_HEAD. The same keys as SHORT.
LOGGED_HEAD = {"en": "Heating problem:", "nl": "Verwarmingsprobleem:"}
LOGGED_ELSE = {"en": "see the Overview.", "nl": "kijk op het Overzicht."}
LOGGED = {
    "en": {
        "room_without_measurement": "there is no measurement in {room}.",
        "e32_offline": "the Hub is not reporting.",
        "e32_stalled": "the Hub sends no values.",
        "awaiting_confirmation": "the Hub is waiting for your confirmation.",
        "pressure_low": "the water pressure is too low.",
        "pressure_high": "the water pressure is too high.",
        "active_foreign_controller": "another thermostat is still active.",
        "active_measurement_lost": "the Hub no longer knows how warm it is in the house.",
        "active_boiler_no_response": "the boiler does not respond.",
        "active_transmit_failed": "the Hub cannot reach the boiler.",
        "kept_burning": "your boiler kept burning.",
        "room_slow": "{room} stays too cold.",
        "session_lost": "Home Assistant lost the Hub.",
        "short_cycling_persists": "the burner switches on and off too often.",
    },
    "nl": {
        "room_without_measurement": "er is geen meting in {room}.",
        "e32_offline": "de Hub meldt zich niet.",
        "e32_stalled": "de Hub stuurt geen waarden.",
        "awaiting_confirmation": "de Hub wacht op je bevestiging.",
        "pressure_low": "de waterdruk is te laag.",
        "pressure_high": "de waterdruk is te hoog.",
        "active_foreign_controller": "een andere thermostaat is nog actief.",
        "active_measurement_lost": "de Hub weet niet meer hoe warm het in huis is.",
        "active_boiler_no_response": "de ketel reageert niet.",
        "active_transmit_failed": "de Hub bereikt de ketel niet.",
        "kept_burning": "je ketel bleef branden.",
        "room_slow": "{room} blijft te koud.",
        "session_lost": "Home Assistant is de Hub kwijt.",
        "short_cycling_persists": "de brander slaat te vaak aan en uit.",
    },
}
for _lang, _texts in LOGGED.items():  # the short titles of a stop and of an address are whole sentences already
    _texts.update({key: text[0].lower() + text[1:] + "." for key, text in SHORT[_lang].items() if key not in _texts})


def problem_line(data, lang):
    """(name, message) of the Logbook line of a problem that begins: together one sentence."""
    lang = lang if lang in LOGGED else "en"
    text, room = LOGGED[lang].get(data.get("problem")), data.get("room")
    if text is None or "{room}" in text and not room:
        return LOGGED_HEAD[lang], LOGGED_ELSE[lang]
    return LOGGED_HEAD[lang], text.format(room=room)


class HeatingProblemSensor(RestoreEntity, BinarySensorEntity):
    """On while the heating has a real problem; ``reasons`` says what (EN/NL)."""

    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_translation_key = "heating_problem"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    # The texts are shown and sent, not kept in the history.
    _unrecorded_attributes = frozenset({"reasons", "reason", "advice", "reason_heads", "reason_folds"})

    def __init__(self, entry, hub):
        from .room_plan import has_room_plan
        self.entry, self.hub = entry, hub
        self._attr_unique_id = f"{hub.prefix}_hub_heating_problem"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, hub.prefix)})
        self.tracker = ProblemTracker(hub.clock(), expect_telemetry=has_room_plan(entry))
        self.current = []
        self.advice = []  # (id, placeholders) of the advice conditions (ADVICE)
        self._record_asked = False  # L102: the Shelly record was asked for this stop
        self._said = set()  # L98: the problems that have their Logbook line
        self._restored = set()  # of those, the ones from before a restart that have not come back yet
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
        """The names of the room's Home Assistant sources in its E32 plan, or None (only thermometers of the Hub, not read)."""
        hass, link = getattr(self, "hass", None), getattr(self.hub, "plan", None)
        room = link.room(room_id) if hass is not None and link is not None else None
        from .zigbee_devices import is_entity
        ids = [s.get("id") for s in (room or {}).get("sources", []) if is_entity(s) and s.get("id")]
        if not ids:
            return None
        from homeassistant.helpers import entity_registry as er
        names = []
        for entity_id in ids:
            state, item = hass.states.get(entity_id), er.async_get(hass).async_get(entity_id)
            name = state.name if state is not None else (item.name or item.original_name) if item is not None else None
            names.append(name if type(name) is str and name else entity_id)
        return ", ".join(names)

    def _read_manifolds(self, stopped):
        """L102: a stop names the plug of a manifold's pump from the Shelly record, which Home Assistant otherwise reads only when
        its settings are opened: read it once when a stop begins (a GET; the record it keeps notifies the hub)."""
        if not stopped:
            self._record_asked = False
            return
        hass = getattr(self, "hass", None)
        state = hass.data.get(DOMAIN, {}).get(self.entry.entry_id) if hass is not None else None
        if self._record_asked or state is None:
            return
        from .e32_shelly import KEY, shelly_link
        if KEY not in state and getattr(self.hub, "plan", None) is None:
            return
        link = shelly_link(hass, self.entry)
        if link is None:
            return
        self._record_asked = True

        async def read():
            try:
                await link.async_record()
            except HomeAssistantError:
                pass  # no answer or a Hub without Shelly: then nothing is said about a plug

        hass.async_create_task(read())

    def _log_begins(self, now):
        """L98: fire EVENT_PROBLEM once for each problem that begins. A problem is over only while the Hub is heard and it is
        not there; a problem from before a restart gets the time to come back first."""
        found = {key + ("_" + values["room_id"] if "room_id" in values else ""): (key, values) for key, values in self.current}
        if self.hub.fresh:
            settled = now - self.tracker.started >= SAID_SETTLE_SECONDS
            self._said = {item for item in self._said if item in found or item in self._restored and not settled}
        self._restored -= set(found)
        for item, (key, values) in found.items():
            if item in self._said:
                continue
            self._said.add(item)
            data = {"problem": key, "entity_id": self.entity_id}
            if "room" in values:
                data["room"] = values["room"]
            self.hass.bus.async_fire(EVENT_PROBLEM, data)

    @property
    def extra_restore_state_data(self):
        return RestoredExtraData({"said": sorted(self._said)})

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
        self._read_manifolds(any(key == "kept_burning" or key.startswith("active_stop_") for key, _ in self.current))
        self.advice = [item for item in found if item[0] in ADVICE]
        from .e32_reconfirm import reconfirm_required, update_reconfirm_issue
        if getattr(self, "hass", None) is not None:
            update_reconfirm_issue(self.hass, self.entry, self.hub)
        if getattr(self, "hass", None) is not None and self.entity_id:
            reconfirm = reconfirm_required(self.hub)
            attributes = self.extra_state_attributes
            written = (self.is_on, tuple(key for key, _ in self.current), attributes.get("reasons"), attributes.get("advice"),
                       reconfirm)
            if written != self._written:
                self._written = written
                self.async_write_ha_state()
                from .heating_advice import language
                sync_issues(self.hass, self.entry.entry_id, ISSUE_GROUP,
                            issues(self.current, language(self.hass), reconfirm))
            self._log_begins(now)  # after the state, so the reason follows Home Assistant's own line

    @property
    def is_on(self):
        return bool(self.current)

    @property
    def extra_state_attributes(self):
        from .heating_advice import language
        lang = language(self.hass) if getattr(self, "hass", None) is not None else "en"
        # A list or sentence with nothing in it is left out: no empty "Reasons" or "What to do" row on the entity.
        said = {"reason_heads": [STEP_HEADS.get(key, 0) for key, _ in self.current],
                "reasons": render(self.current, lang), "reason": render_short(self.current, lang),
                "advice": render(self.advice, lang)}
        # L102: per reason the tap lines of the house card: [[title, [paragraph, ...]], ...].
        folds = [[[title, lines] for title, lines in stop_folds(key, values, lang, reason)]
                 for (key, values), reason in zip(self.current, said["reasons"])]
        if any(folds):
            said["reason_folds"] = folds
        return {"problems": [key for key, _ in self.current],
                "rooms": [values["room_id"] for key, values in self.current if "room_id" in values],
                **{key: value for key, value in said.items() if value}}

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last = await self.async_get_last_extra_data()
        said = last.as_dict().get("said") if last is not None else None
        if type(said) is list:
            self._said = {item for item in said if type(item) is str}
            self._restored = set(self._said)
        self.async_on_remove(self.hub.add_listener(self.evaluate))
        self.async_on_remove(async_track_time_interval(self.hass, self.evaluate, CHECK_INTERVAL))
        self.async_on_remove(lambda: clear_issues(self.hass, self.entry.entry_id, ISSUE_GROUP))
        self.evaluate()
