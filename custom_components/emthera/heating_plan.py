"""The E32's heating plan in Home Assistant (1.1.1 stage B: SL-B3's planner, the owner's decision D5).

The E32 plans the heating itself; Home Assistant only shows the plan and carries the owner's one confirmation.

What the E32 sends, ``fw/telemetry/plan`` (retained, on change at most once a minute, at most 660 B;
heating_link.HEATING_PLAN_TOPIC; the same object is "heat_plan" in /status/heating), as SL-B3 built it
(HeatPlanner::addJson, its report section 2)::

    {"schema":1,"state":"checking","applied":false,"why":"checking","days":[3,7],"mornings":[2,5],"made":1794099600,
     "blocks":[[90,245,52,"warmup"]],"confidence":"good","err_3h":0.18,
     "reason":{"key":"warmup","room":"woonkamer","start":1794105000,"flow":52,"target":20.5,"time":1794128400,
               "arrival":1794127800,"alt_flow":37,"alt_start":1794094200,"alt_starts":70},
     "last":{"room":"woonkamer","rise":1794042000,"plan":-165,"e32":-175,"arrived":-9,"predicted":-20,
             "week_min":[-27,-1,4,-9]},
     "guards":0,"learn":"refused"}

``state``: collecting / checking (the plan in shadow) / ready (ready for your confirmation) / planning / demoted; the
plan mode is "planning" exactly when the state is (no mode key on MQTT). ``why`` only while not applied: checking,
memory, clock, model, plant, outdoor, stale, guard. ``days`` and ``mornings``: [have, need]. ``blocks``: at most three
not over yet, [start, end] in minutes from ``made``, the water temperature and the purpose (warmup / hold / preheat /
learn). ``confidence`` (high / good / fair) and ``err_3h`` only with a planned room. ``reason``: the explainer's key
(warmup / preheat / learn / hold / coast / none) and its figures, the predicted arrival in ``arrival``. ``last``: the
last judged morning, ``rise`` in unix seconds, the rest minutes from the rise (signed; absent when unknown);
``week_min`` (E32 1.3, the morning check) that room's last judged mornings (at most 7, oldest first) in minutes from
their rise, 180 for a room not warm within 3 hours. Every field is optional; what is not known is left out, never
shown as a raw code.

``locked`` (1.4.14: "checking" or "met"; the Hub sends it while it is built to never plan by itself) means that planning ahead is
off: the plan's line says so, the sensor says "Not planning" and no planned start, arrival or block line is promised. A Hub
without the key reads as before.

The sentences are the E32 House page's (house.html stateText / whyText / reasonText and its last morning line), in
English and in its Dutch (ui-messages-house.js), so the page and Home Assistant say the same. While the E32 does not plan, the reason reads "If the E32 planned the heating: ...", as on the page.

What Home Assistant adds, all on the E32 device:

- the sensor "Heating plan": state = the next planned start, else a few words ("Not planning (still learning)"; never Unknown); attributes: the planner's state and its plain line,
  the next blocks (and one line each), the expected arrival, the confidence, the reason sentence, the last morning
  and the morning check ("This morning: 6 minutes early.", with the last seven mornings in minutes);
- when the E32 reports ``ready``: the button "Let the E32 plan the heating", which exists only in that state, also
  on the dashboard's Learning view under Today's plan (1.4.2: no Repairs item any more, an invitation is no fault;
  issue_sync.RETIRED removes one an older version left). It POSTs ``/config/heating/plan``
  {"mode": "planning"} (controller_link.async_plan_mode, over the stored connection; the E32 answers 409
  plan_not_ready unless it is ready). The E32 never plans by itself; after a demotion it reports ``checking``
  again and the invitation returns once it is ready;
- the notification "The E32 is ready to plan" (notifications.py, the Maintenance group), once per readiness.

No stale entities: the plan sensor is removed when the E32 has been online for PLAN_GRACE_S in this Home
Assistant run without a plan (firmware without the planner, a downgrade), the button whenever the E32 reports
another state.
"""
from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta, timezone

from homeassistant.components.button import ButtonEntity
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, on_time
from .failure_log import coded_error
from .heating_link import HubEntity, decode_document

_LOGGER = logging.getLogger(__name__)

MAX_PLAN_BYTES = 1024
MAX_BLOCKS = 3
PLAN_STATES = ("collecting", "checking", "ready", "planning", "demoted")
WHY = ("checking", "memory", "clock", "model", "plant", "outdoor", "stale", "guard")
PURPOSES = ("warmup", "hold", "preheat", "learn")
REASON_KEYS = ("warmup", "preheat", "learn", "hold", "coast")  # "none": nothing planned, no sentence
CONFIDENCES = ("fair", "good", "high")
LOCKED = ("checking", "met")
PLAN_MODES = ("checking", "planning")  # POST /config/heating/plan {"mode"} (SL-B3 item 3)
PLAN_GRACE_S = 15 * 60  # online this long without a plan: the firmware has no planner (the sensor goes)
UTC_LIMITS = (1e9, 4.2e9)
MINUTE_LIMITS = (-1440 * 3, 1440 * 3)

TEXT = {
    "en": {
        # house.html stateText and whyText
        "state.collecting": "The Hub plans the heating itself once it trusts the model of {room} and knows your "
                            "boiler. Until then it heats as it does now.",
        "state.checking": "The Hub is checking its plans against what really happens. Nothing changes in the heating yet.",
        "days.checking": "Days: {d} of {dd}. Mornings predicted within 20 minutes: {m} of {mm}",
        "state.ready": "The Hub's predictions have been good for a week. It can plan the heating now: warm on time, "
                       "with fewer burner starts. You decide.",
        "state.planning": "The Hub plans the heating.",
        "state.locked": "Planning ahead is off in this version. The Hub heats as it does without a plan.",
        "state.demoted": "The plan was not good enough. The Hub heats as before and checks again for a "
                         "week. After that it asks you again.",
        "days.demoted": "Days: {d} of {dd}",
        "state.paused": "The Hub plans the heating, but right now it heats as before: {why}.",
        "why.model": "it is checking its model of the room again", "why.plant": "it is checking the boiler again",
        "why.outdoor": "there is no outside temperature", "why.stale": "it has no fresh plan",
        "why.clock": "it has no fresh plan", "why.memory": "it has no fresh plan",
        "why.guard": "a room was colder than planned",
        # house.html reasonText
        "reason.warmup": "Starts at {start} with {flow} °C water so {room} is {target} °C at {time}.",
        "reason.alt": "With {alt_flow} °C water it would have needed to start at about {alt_start}. The boiler "
                      "would have started about {alt_starts} times.",
        "reason.learn": "Tries {flow} °C water this time to learn how fast {room} warms. It starts at {start}, so "
                        "{room} is still {target} °C at {time}.",
        "reason.preheat": "Starts at {start} with {flow} °C water so {room} is {target} °C when you are back at "
                          "{time}.",
        "reason.hold": "Keeps {room} gently warm with {flow} °C water so it is {target} °C at {time}. That is cheaper than "
                       "letting it cool and warming it again.",
        "reason.coast": "{room} stays warm enough: no warm-up is needed before {time}.",
        "if_planned": "If the Hub planned the heating: {plan}",
        "last_plan": "Last time the plan would have started at {plan}. The Hub started at {e32}.",
        "last_e32": "Last time the Hub started at {e32}.",
        "last_warm": "{room} was warm at {arrived}.", "last_cold": "{room} was not warm within 3 hours.",
        # Home Assistant's own lines
        # The morning check (E32 1.3, "last.arrived" and "week_min"): when the room was warm, in minutes from the rise.
        "morning_today": "This morning: {how}.", "morning_yesterday": "Yesterday morning: {how}.",
        "morning_date": "On {date}: {how}.",
        "day_today": "This morning", "day_yesterday": "Yesterday morning", "day_date": "On {date}",
        "warm_on": "{day} {room} was warm on time.", "warm_on_after": "{day} {room} was warm on time, {n} after {at}.",
        "warm_on_before": "{day} {room} was warm on time, {n} before {at}.",
        "warm_late": "{day} {room} was warm {n} late.", "warm_early": "{day} {room} was warm {n} early.",
        "morning_cold": "not warm within 3 hours",
        "block": "{from}–{until}: {flow} °C water", "tomorrow": "tomorrow {time}",
        "purpose.warmup": "warm-up", "purpose.hold": "keep warm", "purpose.preheat": "warm up for your return",
        "purpose.learn": "learning",
        "arrival": "{room} is expected to be warm at {time}.",
        "confidence": "Confidence: {word}.",
        "confidence.fair": "fair", "confidence.good": "good", "confidence.high": "high",
        "your_home": "your home",
        # 1.4.6: the sensor's state in a few words while there is no next start to show (never Unknown)
        "word.collecting": "Not planning (still learning)", "word.checking": "Not planning (checking its plans)",
        "word.ready": "Not planning (ready for your confirmation)", "word.demoted": "Not planning (checking again)",
        "word.planning": "Planning (nothing to start)", "word.none": "Not planning", "word.waiting": "Waiting for the Hub",
    },
    "nl": {
        "state.collecting": "De Hub plant de verwarming zelf zodra hij het model van {room} vertrouwt en je ketel "
                            "kent. Tot dan verwarmt hij zoals nu.",
        "state.checking": "De Hub controleert zijn plannen tegen wat er echt gebeurt. Er verandert nog niets aan de "
                          "verwarming.",
        "days.checking": "Dagen: {d} van {dd}. Ochtenden binnen 20 minuten voorspeld: {m} van {mm}",
        "state.ready": "De voorspellingen van de Hub zijn al een week goed. Hij kan de verwarming nu plannen: op tijd "
                       "warm, met minder branderstarts. Jij beslist.",
        "state.planning": "De Hub plant de verwarming.",
        "state.locked": "Vooruit plannen staat in deze versie uit. De Hub verwarmt zoals zonder plan.",
        "state.demoted": "Het plan was niet goed genoeg. De Hub verwarmt weer zoals eerst en "
                         "controleert een week lang opnieuw. Daarna vraagt hij het je weer.",
        "days.demoted": "Dagen: {d} van {dd}",
        "state.paused": "De Hub plant de verwarming, maar verwarmt nu even zoals eerst: {why}.",
        "why.model": "hij controleert het model van de ruimte opnieuw", "why.plant": "hij controleert de ketel opnieuw",
        "why.outdoor": "er is geen buitentemperatuur", "why.stale": "hij heeft geen vers plan",
        "why.clock": "hij heeft geen vers plan", "why.memory": "hij heeft geen vers plan",
        "why.guard": "een ruimte was kouder dan gepland",
        "reason.warmup": "Begint om {start} met water van {flow} °C, zodat {room} om {time} {target} °C is.",
        "reason.alt": "Met water van {alt_flow} °C had hij rond {alt_start} moeten beginnen. De ketel was dan ongeveer "
                      "{alt_starts} keer gestart.",
        "reason.learn": "Probeert deze keer water van {flow} °C om te leren hoe snel {room} opwarmt. Hij begint om "
                        "{start}, dus {room} is toch om {time} {target} °C.",
        "reason.preheat": "Begint om {start} met water van {flow} °C. Dan is {room} {target} °C als je om {time} "
                          "terug bent.",
        "reason.hold": "Houdt {room} rustig warm met water van {flow} °C, zodat het om {time} {target} °C is. Dat "
                       "is goedkoper dan laten afkoelen en weer opwarmen.",
        "reason.coast": "{room} blijft warm genoeg: voor {time} hoeft er niet opgewarmd te worden.",
        "if_planned": "Als de Hub de verwarming plande: {plan}",
        "last_plan": "Vorige keer zou het plan om {plan} zijn begonnen. De Hub begon om {e32}.",
        "last_e32": "Vorige keer begon de Hub om {e32}.",
        "last_warm": "{room} was om {arrived} warm.", "last_cold": "{room} was niet binnen 3 uur warm.",
        "morning_today": "Vanochtend: {how}.", "morning_yesterday": "Gisterochtend: {how}.",
        "morning_date": "Op {date}: {how}.",
        "day_today": "Vanochtend", "day_yesterday": "Gisterochtend", "day_date": "Op {date}",
        "warm_on": "{day} was {room} op tijd warm.", "warm_on_after": "{day} was {room} op tijd warm, {n} na {at}.",
        "warm_on_before": "{day} was {room} op tijd warm, {n} voor {at}.",
        "warm_late": "{day} was {room} {n} te laat warm.", "warm_early": "{day} was {room} {n} te vroeg warm.",
        "morning_cold": "niet binnen 3 uur warm",
        "block": "{from}–{until}: water van {flow} °C", "tomorrow": "morgen {time}",
        "purpose.warmup": "opwarmen", "purpose.hold": "warm houden", "purpose.preheat": "opwarmen voor je terugkomst",
        "purpose.learn": "leren",
        "arrival": "{room} is naar verwachting om {time} warm.",
        "confidence": "Zekerheid: {word}.",
        "confidence.fair": "redelijk", "confidence.good": "goed", "confidence.high": "hoog",
        "your_home": "je huis",
        "word.collecting": "Plant niet (leert nog)", "word.checking": "Plant niet (controleert zijn plannen)",
        "word.ready": "Plant niet (klaar voor je bevestiging)", "word.demoted": "Plant niet (controleert opnieuw)",
        "word.planning": "Plant (niets te starten)", "word.none": "Plant niet", "word.waiting": "Wacht op de Hub",
    },
}


# -- what the E32 sends ---------------------------------------------------------------------------------------------


def _number(value, low, high):
    if type(value) is bool or not isinstance(value, (int, float)) or value != value or not low <= value <= high:
        return None
    return int(value) if value == int(value) else value


def _utc(value):
    return _number(value, *UTC_LIMITS)


def _room(value):
    from .heating_link import ROOM_ID
    return value if type(value) is str and ROOM_ID.fullmatch(value) else None


def _pair(value):
    """[have, need] as (have, need), or None."""
    if type(value) is not list or len(value) != 2:
        return None
    have, need = _number(value[0], 0, 365), _number(value[1], 1, 365)
    return (have, need) if have is not None and need is not None else None


def _block(item, made):
    """[start_min, end_min, flow_c, purpose] (minutes from ``made``) -> {"start", "end", "flow_c", "purpose"}."""
    if made is None or type(item) is not list or len(item) != 4:
        return None
    start, end = _number(item[0], 0, 2 * 1440), _number(item[1], 0, 2 * 1440)
    if start is None or end is None or end <= start:
        return None
    return {"start": made + int(start) * 60, "end": made + int(end) * 60, "flow_c": _number(item[2], 10, 90),
            "purpose": item[3] if item[3] in PURPOSES else None}


def _reason(value):
    if type(value) is not dict or value.get("key") not in REASON_KEYS:
        return None
    reason = {"key": value["key"], "room": _room(value.get("room"))}
    for key in ("start", "time", "arrival", "alt_start"):
        reason[key] = _utc(value.get(key))
    for key, low, high in (("flow", 10, 90), ("alt_flow", 10, 90), ("target", 5, 30), ("alt_starts", 0, 9999)):
        reason[key] = _number(value.get(key), low, high)
    return reason


WEEK_MORNINGS = 7  # HeatPlanner::weekMornings


def _week(value):
    """``last.week_min`` (E32 1.3): the room's last judged mornings in whole minutes from the rise, oldest first, or
    None (older firmware, or anything else than a list of at most WEEK_MORNINGS such numbers)."""
    if type(value) is not list or not 0 < len(value) <= WEEK_MORNINGS:
        return None
    week = [_number(x, *MINUTE_LIMITS) for x in value]
    return [int(x) for x in week] if all(x is not None and x == int(x) for x in week) else None


def _last(value):
    if type(value) is not dict or _utc(value.get("rise")) is None:
        return None
    return {"room": _room(value.get("room")), "rise": _utc(value["rise"]),
            **{key: _number(value.get(key), *MINUTE_LIMITS) for key in ("plan", "e32", "arrived", "predicted")},
            "week": _week(value.get("week_min"))}


def decode_heating_plan(payload):
    """``fw/telemetry/plan`` (schema 1), checked, or None when it is no plan document.

    1.4.11 (EISEN-WAARDEN-OPENTHERM-1411, Deel 2, H5): a state this version does not know is None ("no value", told once in the
    log) and the rest of the plan is read; 1.4.10 refused the whole plan.

    {"state", "applied", "why", "days": (have, need) or None, "mornings": (have, need) or None, "made", "blocks":
    [{"start", "end" (unix s), "flow_c", "purpose"}] (at most MAX_BLOCKS, in time order), "confidence",
    "error_3h_c", "reason": {...} or None, "last": {...} or None, "guards", "learn_refused", "room" (the plan's
    room: the reason's, else the last morning's)}. A value of the wrong type is left out.
    """
    value = decode_document(payload, MAX_PLAN_BYTES)
    if value is None:
        return None
    from .heating_link import HEATING_PLAN_TOPIC, _word
    value = _word(HEATING_PLAN_TOPIC, value, "state", PLAN_STATES)
    made = _utc(value.get("made"))
    blocks = [b for b in (_block(item, made) for item in (value.get("blocks") if type(value.get("blocks")) is list
                                                         else [])) if b is not None]
    blocks.sort(key=lambda b: b["start"])
    reason, last = _reason(value.get("reason")), _last(value.get("last"))
    locked = {"locked": value["locked"]} if value.get("locked") in LOCKED else {}
    return {**locked, "state": value["state"], "applied": value.get("applied") is True,
            "why": value.get("why") if value.get("why") in WHY else None,
            "days": _pair(value.get("days")), "mornings": _pair(value.get("mornings")), "made": made,
            "blocks": blocks[:MAX_BLOCKS],
            "confidence": value.get("confidence") if value.get("confidence") in CONFIDENCES else None,
            "error_3h_c": _number(value.get("err_3h"), 0, 20), "reason": reason, "last": last,
            "guards": _number(value.get("guards"), 0, 1000), "learn_refused": value.get("learn") == "refused",
            "room": (reason or {}).get("room") or (last or {}).get("room")}


def plan_state(hub):
    """The plan's state (PLAN_STATES) while the E32 reports a plan, else None (also for a state this version does not know)."""
    plan = getattr(hub, "heating_plan", None) if getattr(hub, "fresh", False) else None
    return plan["state"] if plan is not None else None


def plan_ready(hub):
    return plan_state(hub) == "ready"


def lead_room(hub):
    """The first room that is on (the House page's "lead" room for the state line), or None. A room on Heat along
    only (E32 1.3, "follow") is no planner input."""
    return next((room_id for room_id, room in getattr(hub, "rooms", {}).items()
                 if room.get("state") not in ("inactive", "follow")), None)


# -- in words ---------------------------------------------------------------------------------------------------


def _clock(utc, local):
    return local(utc).strftime("%H:%M")


def _when(utc, t, local, today):
    """"06:15", or "tomorrow 06:15" for a time on a later local day (the block lines)."""
    moment = local(utc)
    text = moment.strftime("%H:%M")
    return t["tomorrow"].format(time=text) if moment.date() > today else text


def state_line(plan, lang, names, lead=None):
    """The planner's state in one line, as the House page says it, or None."""
    t, state = TEXT[lang], plan.get("state")
    if state not in PLAN_STATES:
        return None
    if plan.get("locked"):
        return t["state.locked"]
    if state == "planning" and not plan.get("applied") and plan.get("why") in WHY and f"why.{plan['why']}" in t:
        return t["state.paused"].format(why=t[f"why.{plan['why']}"])
    room = names.get(lead) or lead or t["your_home"]
    return t["state." + state].format(room=room)


def days_line(plan, lang):
    """The planner's count on its own line, as the House page shows it, or None."""
    t, state = TEXT[lang], plan.get("state")
    if plan.get("locked") or f"days.{state}" not in t:
        return None
    d, dd = plan.get("days") or (0, 0)
    m, mm = plan.get("mornings") or (0, 0)
    return t["days." + state].format(d=d, dd=dd or 7, m=m, mm=mm or 5)


def reason_sentence(plan, lang, names, local):
    """The explainer's sentence as the House page renders it, or None (no reason, or a figure it needs is missing).

    While the E32 does not plan: "If the E32 planned the heating: starts at ..."; nothing while it collects.
    """
    from .learned_overview import number
    reason = plan.get("reason")
    # Nothing while it collects; nothing for a state this version does not know (whether it plans decides the sentence).
    if not reason or plan.get("state") in ("collecting", None):
        return None
    t, key = TEXT[lang], reason["key"]
    values = {"room": names.get(reason["room"]) or reason["room"] or "",
              "start": _clock(reason["start"], local) if reason["start"] is not None else None,
              "flow": str(round(reason["flow"])) if reason["flow"] is not None else None,
              "target": number(reason["target"], lang, 1) if reason["target"] is not None else None,
              "time": _clock(reason["time"], local) if reason["time"] is not None else None}
    if values["time"] is None or (key != "coast" and None in values.values()):
        return None
    text = t["reason." + key].format(**values)
    if key == "warmup" and None not in (reason["alt_flow"], reason["alt_start"], reason["alt_starts"]):
        text += " " + t["reason.alt"].format(alt_flow=round(reason["alt_flow"]),
                                            alt_start=_clock(reason["alt_start"], local),
                                            alt_starts=round(reason["alt_starts"]))
    if plan.get("state") != "planning":
        lower = text if key == "coast" else text[:1].lower() + text[1:]
        text = t["if_planned"].format(plan=lower)
    return text


def last_line(last, lang, names, local):
    """The last judged morning as the House page says it ("Last time the plan would have started at 06:15; the E32
    started at 06:05. Woonkamer was warm at 08:51."), or None while the E32's own start is not known."""
    if not last or last.get("e32") is None:
        return None
    t = TEXT[lang]

    def at(minutes):
        return _clock(last["rise"] + minutes * 60, local) if minutes is not None else None
    values = {"room": names.get(last["room"]) or last["room"] or "", "plan": at(last.get("plan")),
              "e32": at(last["e32"]), "arrived": at(last.get("arrived"))}
    start = t["last_plan" if values["plan"] else "last_e32"].format(**values)
    return start + " " + t["last_warm" if values["arrived"] else "last_cold"].format(**values)


NOT_WARM_MIN = 180  # the planner judges a room not warm within 3 hours at its rise + 3 h (HeatPlanner::judge)


def morning_line(last, lang, local, today, names=None):
    """The morning check in one line ("This morning: 6 minutes early."), from the last judged morning: when the room
    was warm, in minutes from its program time; None while no warm-up was judged. The day is the rise's local day:
    today, yesterday, or its date. A warm room is named, in the words of the dashboard's line of yesterday."""
    from .insight import minutes
    from .learned_overview import TEXT as LEARNED_TEXT, morning_words, whole_minutes
    if not last or last.get("e32") is None:
        return None
    t = TEXT[lang]
    arrived = last.get("arrived")
    day = local(last["rise"]).date()
    months = LEARNED_TEXT[lang]["months"].split()
    date = f"{day.day} {months[day.month - 1]}"
    if arrived is None or arrived >= NOT_WARM_MIN:
        how = t["morning_cold"]
    else:
        late = int(round(arrived))
        n = abs(late)
        words = minutes(n, lang) if n < 60 else whole_minutes(n, lang)
        room = (names or {}).get(last.get("room")) or last.get("room")
        if room:
            key = ("warm_on" if not late else ("warm_on_after" if late > 0 else "warm_on_before") if on_time(late)
                   else "warm_late" if late > 0 else "warm_early")
            said = (t["day_today"] if day == today else t["day_yesterday"] if day == today - timedelta(days=1)
                    else t["day_date"].format(date=date))
            return t[key].format(day=said, room=room, n=words, at=_clock(last["rise"], local))
        how = morning_words(late, lang)
    if day == today:
        return t["morning_today"].format(how=how)
    if day == today - timedelta(days=1):
        return t["morning_yesterday"].format(how=how)
    return t["morning_date"].format(date=date, how=how)


def block_line(block, lang, local, today):
    from .learned_overview import number
    t = TEXT[lang]
    values = {"from": _when(block["start"], t, local, today), "until": _when(block["end"], t, local, today),
              "flow": number(block["flow_c"], lang, 0) if block.get("flow_c") is not None else None}
    if values["flow"] is None:
        return None
    text = t["block"].format(**values)
    word = t.get(f"purpose.{block.get('purpose')}")
    return f"{text} ({word})" if word else text


def next_start(plan, now):
    """The next planned start (unix seconds) after ``now``, or None; none while planning ahead is off."""
    if (plan or {}).get("locked"):
        return None
    starts = [b["start"] for b in (plan or {}).get("blocks") or [] if b["start"] > now]
    return min(starts) if starts else None


def state_word(plan, lang, fresh=True):
    """The sensor's state in a few words while no next start is known: it is never Unknown (1.4.6), except for a state this
    version does not know (1.4.11, H5: no value rather than a word that may be wrong)."""
    t = TEXT[lang]
    if plan is None:
        return t["word.none" if fresh else "word.waiting"]
    if plan.get("state") not in PLAN_STATES:
        return None
    return t["word.none" if plan.get("locked") else "word." + plan["state"]]


def plan_view(plan, lang, names, local, today, now, lead=None, stuck=False, would=False):
    """The plan sensor's attributes in a language (local: utc -> local datetime; today: the local date).

    ``stuck`` (1.4.14 S6, hub_controls.no_start): the Hub warms nothing up, so no block, no arrival and, while it plans, no
    sentence with a start; "if the Hub planned the heating" stays.
    ``would`` (point 9, hub_controls.only_would): the cards say "would", so no block, no arrival, not "the Hub plans the
    heating", and the sentence with a start says "if"."""
    t = TEXT[lang]

    def iso(utc):
        return datetime.fromtimestamp(utc, timezone.utc).isoformat() if utc is not None else None
    blocks = [] if stuck or would else [b for b in plan.get("blocks") or [] if b["end"] > now]
    locked = bool(plan.get("locked"))  # nothing is planned: the sentences that expect it are left out
    reason = plan.get("reason") or {}
    room = plan.get("room")
    arrival = None if stuck or would else reason.get("arrival")
    arrival_room = names.get(reason.get("room")) or reason.get("room")
    confidence = plan.get("confidence")
    days, mornings = plan.get("days") or (None, None), plan.get("mornings") or (None, None)
    return {
        "plan_state": plan.get("state"), "plan_state_text": None if would and plan.get("state") == "planning" else state_line(plan, lang, names, lead),
        "plan_days_text": days_line(plan, lang),
        "plan_mode": None if plan.get("state") not in PLAN_STATES else "planning" if plan["state"] == "planning" else "checking",
        "applied": plan.get("applied"),
        "why": plan.get("why"), "room_id": room, "room": names.get(room) or room if room else None,
        "days_checked": days[0], "days_needed": days[1], "mornings_on_time": mornings[0],
        "mornings_needed": mornings[1],
        "blocks": [{"start": iso(b["start"]), "end": iso(b["end"]), "flow_c": b.get("flow_c"),
                    "purpose": b.get("purpose")} for b in blocks],
        "block_lines": [line for line in (block_line(b, lang, local, today) for b in blocks) if line and not locked],
        "arrival": iso(arrival), "arrival_room": arrival_room,
        "arrival_program_time": iso(reason.get("time")), "arrival_target_c": reason.get("target"),
        "arrival_text": t["arrival"].format(room=arrival_room, time=_when(arrival, t, local, today))
        if arrival is not None and arrival_room and not locked else None,
        "confidence": confidence, "prediction_error_3h_c": plan.get("error_3h_c"),
        "confidence_text": t["confidence"].format(word=t["confidence." + confidence]) if confidence else None,
        "reason": None if stuck and plan.get("state") == "planning" else reason_sentence(
            {**plan, "state": "checking"} if would and plan.get("state") == "planning" else plan, lang, names, local),
        "last_text": last_line(plan.get("last"), lang, names, local),
        "morning_text": morning_line(plan.get("last"), lang, local, today, names),
        "morning_minutes": ((plan.get("last") or {}).get("week") or None),
        "comfort_guards_today": plan.get("guards"),
    }


def _local():
    from homeassistant.util import dt as dt_util
    return (lambda utc: dt_util.as_local(datetime.fromtimestamp(utc, timezone.utc))), dt_util.now().date()


# -- the entities -----------------------------------------------------------------------------------------------


class HeatingPlanSensor(HubEntity, SensorEntity):
    """The E32's heating plan: state = the next planned start; the plan in words as attributes."""

    _attr_translation_key = "heating_plan"
    _attr_icon = "mdi:calendar-clock"
    # The texts are shown, not kept in the history (the state and the plan's state are).
    _unrecorded_attributes = frozenset({"plan_state_text", "plan_days_text", "blocks", "block_lines", "arrival_text", "confidence_text",
                                        "reason", "room", "arrival_room", "last_text", "morning_text",
                                        "morning_minutes", "comfort_guards_today"})

    def __init__(self, hub, clock=time.time):
        self._attach(hub, "hub_heating_plan")  # unique id <prefix>_hub_heating_plan: the dashboard's heating_plan
        self._clock = clock

    @property
    def plan(self):
        return self.hub.heating_plan if self.hub.fresh else None

    @property
    def available(self):
        return True  # 1.4.6: a state in words while the E32 does not plan or is silent, never Unavailable

    def _lang(self):
        from .learned_overview import language
        return language(getattr(self, "hass", None))

    def _stuck(self):
        from .hub_controls import hub_no_start
        return hub_no_start(self.hub)

    def _would(self):
        from .hub_controls import hub_only_would
        return hub_only_would(self.hub)

    def _start(self):
        plan = self.plan
        return next_start(plan, self._clock()) if plan is not None and not self._stuck() and not self._would() else None

    @property
    def device_class(self):
        """A timestamp only while a next start is shown; the words are no timestamp."""
        return SensorDeviceClass.TIMESTAMP if self._start() is not None else None

    def _write_token(self):
        """Written when the plan, the next start or a room's name changes, not on every E32 message (R4-08)."""
        plan = self.plan
        return (plan is not None, repr(plan), self._start(), self._lang(), bool(self.hub.fresh),
                tuple(sorted(self._names().items())), lead_room(self.hub), self._stuck(), self._would())

    def _names(self):
        from .insight import room_names
        entry = getattr(getattr(self, "platform", None), "config_entry", None)
        return room_names(self.hub, getattr(self, "hass", None), getattr(entry, "entry_id", None))

    @property
    def native_value(self):
        start = self._start()
        if start is not None:
            return datetime.fromtimestamp(start, timezone.utc)
        plan = self.plan
        if plan is not None and plan.get("state") == "planning" and self._would():  # "Planning" would claim it does
            plan = {**plan, "locked": True}
        return state_word(plan, self._lang(), bool(self.hub.fresh))

    @property
    def extra_state_attributes(self):
        plan = self.plan
        lang = self._lang()
        if plan is None:
            return {"plan_state": None, "plan_state_text": state_word(None, lang, bool(self.hub.fresh))}
        local, today = _local()
        return plan_view(plan, lang, self._names(), local, today, self._clock(), lead_room(self.hub), self._stuck(), self._would())


class PlanConfirmButton(HubEntity, ButtonEntity):
    """"Let the E32 plan the heating": exists only while the E32 reports that it is ready for that confirmation."""

    _attr_translation_key = "plan_confirm"
    _attr_icon = "mdi:calendar-check"

    def __init__(self, entry, hub):
        self._attach(hub, "hub_plan_confirm")
        self._entry = entry

    @property
    def available(self):
        return plan_ready(self.hub)

    async def async_press(self):
        await async_confirm_planning(self.hass, self._entry, self.hub)


async def async_confirm_planning(hass, entry, hub):
    """POST the plan mode ``planning`` to the E32 (the owner's one confirmation) over the stored connection, which
    waits for a free E32 web session; a clear HomeAssistantError when it fails."""
    from .controller_link import ControllerLinkError, HeatingPlanRejected
    link = getattr(hub, "plan", None)
    if link is None:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="plan_confirm_unavailable")
    try:
        answer = await link.async_call(lambda client: client.async_plan_mode("planning"), write=True)
    except HeatingPlanRejected as err:
        raise coded_error(HomeAssistantError, "plan_confirm_refused", err.error) from None
    except ControllerLinkError as err:
        from .room_plan import link_error
        raise link_error(str(err)) or HomeAssistantError(
            translation_domain=DOMAIN, translation_key="plan_confirm_unavailable") from None
    mode = answer.get("mode") if type(answer) is dict else None
    if mode not in (None, "planning"):
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="plan_confirm_unconfirmed")
    return answer


# -- set-up and tidying -----------------------------------------------------------------------------------------


def _remove(hass, entry, domain, unique_id):
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(domain, DOMAIN, unique_id)
    if entity_id is not None:
        record = registry.async_get(entity_id)
        if record is not None and record.config_entry_id == entry.entry_id:
            registry.async_remove(entity_id)


@callback
def remove_stale(hass, entry, hub, fresh_since):
    """The button outside the ready state; the plan sensor once the E32 was online PLAN_GRACE_S without a plan."""
    if not hub.fresh:
        return
    if not plan_ready(hub):
        _remove(hass, entry, "button", f"{hub.prefix}_hub_plan_confirm")
    if (hub.heating_plan is None and not getattr(hub, "heating_plan_seen", False) and fresh_since is not None
            and hub.clock() - fresh_since >= PLAN_GRACE_S):
        _remove(hass, entry, "sensor", f"{hub.prefix}_hub_heating_plan")


def wanted_sensors(hub):
    from .heating_link import kept_while_unknown  # 1.4.2 (HC-03): also while the E32's status is not known
    if hub.heating_plan is not None or kept_while_unknown(hub, "hub_heating_plan"):
        yield ("heating_plan",), lambda: HeatingPlanSensor(hub)


def watch(hass, entry, hub):
    """Once per entry: the tidying follows the hub. Returns the unsubscribe."""
    fresh_since = None

    @callback
    def changed():
        nonlocal fresh_since
        if hub.fresh and fresh_since is None:
            fresh_since = hub.clock()
        elif not hub.fresh:
            fresh_since = None
        remove_stale(hass, entry, hub, fresh_since)

    remove = hub.add_listener(changed)
    changed()

    @callback
    def stop():
        remove()
    return stop


async def async_setup_buttons(hass, entry, async_add_entities):
    """Product entries: the confirmation button, only while the E32 is ready for it."""
    from .heating_link import add_options, heating_hub, track_entities
    from .product import is_product
    if not is_product(entry):
        return
    hub = heating_hub(hass, entry)

    def wanted(hub):
        if plan_ready(hub):
            yield ("plan_confirm",), lambda: PlanConfirmButton(entry, hub)
    entry.async_on_unload(track_entities(hub, async_add_entities, add_options(hass, entry), wanted))
