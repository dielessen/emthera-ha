"""Whether the Hub really controls the boiler: the one rule for every place that says a room "heats".

R13 P11 point 5. It is the rule of the Hub's own page (``data/html/room-now.js``, ``holds``): the mode is active, the guard says
``active`` (or says nothing: older Hub software) and no warning of the address stands (``address_*``). While it is false, a room that
asks for heat "requests heat" and the thermostat of the room is idle. 1.4.14 (N1), as that page: so it is without contact with the
boiler (``boiler_silent``); only for those two words, the Hub does control the boiler then.

1.4.14 (NA-EEN-STOP-1414): the EMS+ route stopped itself until a restart (``active.demoted``): the Hub asks the boiler nothing,
whatever the mode and the guard say.
"""
from __future__ import annotations


# The two words of ``active.demoted``: the EMS+ route stopped itself until a restart (only the Hub).
STOPS = ("foreign", "readback")


def hub_stopped(status):
    """The word of that stop, or None. None too beside ``active.kept_burning``: the Hub never sends both (it gave the boiler back,
    so there is no stop any more), and what belongs to ``kept_burning`` is then what shows."""
    active = status.get("active") if type(status) is dict else None
    word = active.get("demoted") if type(active) is dict and "kept_burning" not in active else None
    return word if type(word) is str and word in STOPS else None


def stopped_not_watching(status) -> bool:
    """S6 point 23: the Hub is stopped, so no sentence says it watches: a route that stopped itself, a boiler given back after it kept
    burning, a message about its address, or a plan on active that is letting the boiler go."""
    active = status.get("active") if type(status) is dict else None
    if type(active) is not dict:
        return False
    warnings = active.get("warnings") if type(active.get("warnings")) is list else []
    return (hub_stopped(status) is not None or "kept_burning" in active or any(str(word).startswith("address_") for word in warnings)
            or active.get("state") == "stopping" and status.get("mode") == "active")


def lets_go_or_waits(status, ended=None) -> bool:
    """EISEN-KLEIN-8-1414 chapter 14, V2: the plan is on active, yet the Hub does not control the boiler because it waits for the
    confirmation after an update, or because another thermostat made it let go (``ended``: ``setup.takeover_ended`` of GET /status). Then it does not
    watch along, so no sentence says so."""
    active = status.get("active") if type(status) is dict else None
    if type(active) is not dict or status.get("mode") != "active":
        return False
    warnings = active.get("warnings") if type(active.get("warnings")) is list else []
    return (active.get("reconfirm_required") is True or active.get("state") == "blocked_foreign_controller"
            or "address_awaits_takeover" in warnings or ended == "other_thermostat")


def halted(status, ended=None) -> bool:
    """P1: the Hub has stopped controlling and asks the boiler for no heat: a route that stopped itself, a boiler given back after it
    kept burning, a message about its address, or (the plan on active) another thermostat. The house card then says so."""
    active = status.get("active") if type(status) is dict else None
    if type(active) is not dict:
        return False
    warnings = active.get("warnings") if type(active.get("warnings")) is list else []
    if (hub_stopped(status) is not None or "kept_burning" in active
            or any(str(word).startswith("address_") and word != "address_awaits_takeover" for word in warnings)):
        return True
    return status.get("mode") == "active" and (ended == "other_thermostat" or active.get("state") == "blocked_foreign_controller")


def watching_line(status):
    """1.4.14 (NA-EEN-STOP-1414 P8), for a Hub that watches along: the card's word for what the Hub knows: it does not control the
    boiler, or not yet (it never did). Never "your own thermostat controls the boiler": the Hub leaves the thermostat it hears out of
    fw/state/heating (HeatingTelemetry.h), and the integration reads none of those members (scripts/test_heating_state_unread.py)."""
    active = status.get("active") if type(status) is dict else None
    active = active if type(active) is dict else {}
    if _silent_on_its_address(status):  # it should control the boiler: the words of the message about its address, never "does not control"
        return "watching_no_request"
    # S6 point 16: waiting for the first confirmation says "yet" too, as the Hub's pages do.
    never = (active.get("reconfirm_required") is not True and (active.get("taken_over_before") is False
             or active.get("state") == "awaiting_confirmation" and active.get("taken_over_before") is not True))
    return "watching_not_yet" if never else "watching_none"


# What an EMS boiler says of itself, per telegram family: the page's burningGas, heatingActive and warmWaterActive (EMS+ gives the last
# one in the same telegram as the first two).
SPEAKS = {"classic_observed": ("raw_burner_bit", "heating_active", "dhw_active"), "plus_observed": ("plus_burner_on", "plus_heating_active")}
SPEAKS["unknown"] = SPEAKS["classic_observed"] + SPEAKS["plus_observed"]  # the Hub heard neither family yet


def boiler_silent(status, link, cache) -> bool:
    """1.4.14 N1: the Hub has no contact with the boiler. OpenTherm: ``request.sent_flow_c`` is there and empty. EMS: none of what the
    boiler says of itself has a value. The page reads that in the block ``ems`` of /status/heating, which is not on MQTT; ``cache``
    (BoilerFieldCache) holds the same values, and the Hub sends one that is too old as null. False while something is not known."""
    if link == "opentherm" or getattr(cache, "opentherm", False) is True:
        request = status.get("request") if type(status) is dict else None
        return type(request) is dict and "sent_flow_c" in request and request["sent_flow_c"] is None
    names = SPEAKS.get(getattr(cache, "profile", None)) if link != "none" and getattr(cache, "state_mode", False) is True else None
    if names is None:
        return False
    from .boiler_fields import INDEX_BY_NAME
    records = [cache.records.get(INDEX_BY_NAME[name]) for name in names]
    return all(record is not None and record[0][1] is None for record in records)


def hub_controls_boiler(status, silent=False) -> bool:
    if silent:  # no contact with the boiler (HeatingHub.boiler_silent), only given where the word "heating" is chosen
        return False
    if type(status) is not dict or status.get("mode") != "active" or hub_stopped(status):
        return False
    guard = status.get("active")
    guard = guard if type(guard) is dict else {}
    state = guard.get("state")
    if type(state) is str and state != "active":
        return False
    if "kept_burning" in guard:  # 1.4.14: the boiler is given back; the plan may stay on active for some minutes
        return False
    warnings = guard.get("warnings")
    if type(warnings) is list and any(str(word).startswith("address_") for word in warnings):
        return False
    return True


def hub_asks_boiler(status) -> bool:
    """Whether the Hub regulates the boiler and asks it for heat now (EISEN-KETEL-IN-STORING-1414 A1, A3)."""
    if not hub_controls_boiler(status) or hub_watches_along(status):
        return False
    request = status.get("request")
    return type(request) is dict and request.get("heat") is True


def _waits_for_confirmation(status) -> bool:
    """EISEN-KLEIN-5-1414 P9: the Hub should control the boiler but waits for the confirmation (again: ``active.reconfirm_required``;
    for its address: the warning ``address_awaits_takeover``) and asks the boiler nothing meanwhile. With a figure in
    ``request.sent_flow_c`` it does ask something (frost, while it waits to be confirmed again)."""
    guard = status.get("active")
    if type(guard) is not dict:
        return False
    request = status.get("request")
    if type(request) is dict and request.get("sent_flow_c"):
        return False
    # S6 point 11: it waits for a first confirmation too (no ``reconfirm_required``, or a Hub that does not say): nothing warms up.
    if guard.get("state") == "awaiting_confirmation":
        return True
    if guard.get("should_control") is not True:
        return False
    warnings = guard.get("warnings")
    return guard.get("reconfirm_required") is True or type(warnings) is list and "address_awaits_takeover" in warnings


def nothing_on_the_wires(status) -> bool:
    """P13: the Hub sends nothing on the EMS wires: another device has its address, or the boiler does not answer it. A room then
    does not ask for heat (the wait for the confirmation is ``_waits_for_confirmation``'s)."""
    active = status.get("active") if type(status) is dict else None
    warnings = active.get("warnings") if type(active) is dict else None
    return type(warnings) is list and any(word in ("address_in_use", "address_no_turn", "address_no_answer") for word in warnings)


def _silent_on_its_address(status) -> bool:
    """Only its address keeps the Hub silent (``nothing_on_the_wires``): it should control the boiler, so it does not "watch along"."""
    return nothing_on_the_wires(status) and not _holds_no_boiler(status)


def hub_watches_along(status) -> bool:
    """1.4.14: the one function for "the Hub asks the boiler nothing, and that lasts": it holds no boiler, or it sends nothing on the EMS
    wires (``nothing_on_the_wires``), as ``window.otWatching`` of the Hub's own pages. ``watching_line`` says which of the two."""
    return _holds_no_boiler(status) or nothing_on_the_wires(status)


def hub_asks_nothing(status) -> bool:
    """1.4.14: no sentence says that a room below 8 °C asks for heat: the Hub watches along, or it sends nothing now
    (``request.sent_flow_c`` there and empty: the first minutes after a restart, a boiler without contact). Only for those sentences:
    after a restart the Hub does control the boiler. A Hub that does not report the field: as before."""
    request = status.get("request") if type(status) is dict else None
    return hub_watches_along(status) or type(request) is dict and "sent_flow_c" in request and request["sent_flow_c"] is None


def hub_warms_nothing_up(status) -> bool:
    """1.4.14: the Hub controls the boiler and may keep a low setting, but does not warm up in time for the end of a holiday: it waits for
    the confirmation, or no room is measured. With ``hub_asks_nothing`` and ``boiler_silent`` the five conditions of its page House."""
    guard = status.get("active") if type(status) is dict else None
    return type(guard) is dict and (guard.get("reconfirm_required") is True
                                    or guard.get("state") in ("awaiting_confirmation", "stopped_measurement_lost"))


# S6 point 12: what may be said about starting and warming up.
SAYS_NOW, SAYS_WOULD, SAYS_NONE = "now", "would", "none"
# active.state of a Hub that works out what it would do and lets the boiler be
LETS_THE_BOILER_BE = ("shadow", "stopping", "awaiting_confirmation", "blocked_foreign_controller")


def hub_says(status, silent=False) -> str:
    """1.4.14 S6 point 12: the one ground for every sentence, time and word about a start or a warm-up; test/fixtures/would-states.json
    holds the answers, for the Hub and for Home Assistant. SAYS_NOW: the Hub asks the boiler for water, or does so as soon as a room
    wants warmth. SAYS_WOULD: it works out what it would do and lets the boiler be (trial run, watching along, a takeover that waits to be
    confirmed, a route that stopped itself). SAYS_NONE: it cannot know (no measurement, a boiler without contact: ``boiler_silent``).
    No place reads the fields of the status itself to decide this."""
    if type(status) is not dict:
        return SAYS_NOW
    guard = status.get("active")
    guard = guard if type(guard) is dict else {}
    warnings, request = guard.get("warnings"), status.get("request")
    # due again (also while water is still asked, or a Hub that does not say should_control), or another address that waits to be taken over
    waits = guard.get("reconfirm_required") is True or (type(warnings) is list and "address_awaits_takeover" in warnings
                                                        and not (type(request) is dict and request.get("sent_flow_c")))
    if (status.get("mode") == "shadow" or guard.get("state") in LETS_THE_BOILER_BE or "demoted" in guard or "kept_burning" in guard
            or waits or hub_watches_along(status)):
        return SAYS_WOULD
    return SAYS_NONE if silent or guard.get("state") == "stopped_measurement_lost" else SAYS_NOW


def hub_says_of(hub) -> str:
    """hub_says of a HeatingHub."""
    silent = getattr(hub, "boiler_silent", None)
    return hub_says(getattr(hub, "status", None), silent is not None and silent())


def no_ask(status, silent=False) -> bool:
    """1.4.14 S6 point 14: asking for heat follows the same ground: then no line says a room (or the Hub) asks for heat, heats or
    waits for the boiler. That is SAYS_WOULD, and of SAYS_NONE the measurements lost and OpenTherm without contact (as
    ``RoomNow.noAsk`` of the Hub's pages); a silent EMS boiler: the Hub does still ask."""
    says = hub_says(status, silent)
    if says != SAYS_NONE:
        return says == SAYS_WOULD
    active, burner = status.get("active"), status.get("burner")
    return (type(active) is dict and active.get("state") == "stopped_measurement_lost"
            or type(burner) is dict and "observed_window_s" in burner)


def hub_no_ask(hub) -> bool:
    """no_ask of a HeatingHub."""
    silent = getattr(hub, "boiler_silent", None)
    return no_ask(getattr(hub, "status", None), silent is not None and silent())


def no_start(status, silent=False) -> bool:
    """Nothing at all is said about starting or warming up (SAYS_NONE)."""
    return hub_says(status, silent) == SAYS_NONE


def hub_no_start(hub) -> bool:
    """no_start of a HeatingHub."""
    return hub_says_of(hub) == SAYS_NONE


def only_would(status, silent=False) -> bool:
    """The cards say "would" (SAYS_WOULD). Then Home Assistant shows no bare time, no plan and no "Smart warm-up" of its own."""
    return hub_says(status, silent) == SAYS_WOULD


def hub_only_would(hub) -> bool:
    """only_would of a HeatingHub."""
    return hub_says_of(hub) == SAYS_WOULD


def _holds_no_boiler(status) -> bool:
    """1.4.14: the Hub holds no boiler, so no sentence says it heats or asks for heat. The rule of the Hub's own pages
    (``window.otWatching``, data/html/index.html): the plan is a trial run; ``active.should_control`` false; a Hub that does not report that field: a plan that
    is not on active, or a guard that says shadow; a Hub without a guard: the mode shadow. Also during the stop until a restart
    (``hub_stopped``) and while it waits for the confirmation."""
    if type(status) is not dict:
        return False
    # P11: a plan that is not on active holds no boiler, also while a guard that is still stopping says it should (handed back
    # during a stop: it stays "stopping" until the restart).
    if hub_stopped(status) or _waits_for_confirmation(status) or status.get("mode") == "shadow":
        return True
    guard = status.get("active")
    if type(guard) is dict:
        if "kept_burning" in guard:  # 1.4.14: the boiler is given back, whatever else the guard still says
            return True
        if "should_control" in guard:
            return guard["should_control"] is False
        return status.get("mode") != "active" or guard.get("state") == "shadow"
    return False
