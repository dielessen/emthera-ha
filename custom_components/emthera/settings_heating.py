"""The settings panel's section Heating and boiler (1.4; settings.py registers it, the screens are
frontend/emthera-settings-heating.js; design docs/engineering/HA-INSTELPANEEL-ONTWERP.nl.md, chapter 5).

The screens (the panel's item; ``#heating/<item>``):

- ``None``: the list, what is set now from what Home Assistant already holds (the room plan it last read, the
  flow options the E32 last reported, the circuits of its telemetry); no E32
  read. Read-only: each row opens its screen. ``live.boiler_settings`` (1.4.1) is the Boiler settings row's line from
  the telemetry Home Assistant holds (off, on, busy or blocked, the changes of today), no E32 read.
- ``flow``: Smart warm-up, Weather compensation, the comfort style (firmware that has it) and the water temperature
  in hard frost (−10 °C): ``e32_flow.option_changes`` and ``async_save_options``, as Configure's step heating_flow.
- ``limits``: the water temperature limits with the tick "Lowest water temperature: automatic": ``e32_flow.limit_edits``,
  ``limit_warnings`` and ``async_save_limits`` (the room plan's revision and If-Match, only what changed), as
  Configure's step e32_flow_limits. A question (a highest water above 60 °C that is higher than the one that stood, 1.4.14 H3;
  above the boiler's own maximum) is a question in the panel; the save after it says ``confirmed``. 1.4.14 (H2): ``take_over``
  writes the boiler's own setting the Hub offers (``live.offer``) as the highest water, with no second question.
- ``circuits``: per heating circuit with a pump, Pump control by the E32, the highest water temperature to the floor
  and the run-on at most (``e32_shelly.pump_changes``, ``ShellyLink.async_pump_settings``). 1.4.13: only on a Hub without
  the feature ``manifolds.v1`` (and the old gateway), as in 1.4.12, with one line that the Hub must be updated first.
- ``manifold``, ``manifold/<id>``, ``manifold/new`` (1.4.13, MANIFOLD-HA, on a Hub with ``manifolds.v1``): the row
  "Manifold" replaces "Heating circuits"; the list of the manifolds and the form of one, drawn from the Hub's answer and
  saved as one request with the Hub's version (manifold_form.py).
- ``care``: Comfort and boiler care, every knob automatic or your value in one save (``e32_care.changes_for``), and
  the two actions "Back to automatic for all" and "Back to start values" (``{"action": "auto_all" | "reset"}``).
  Read from the E32 on every opening (its self-tuning moves the values), as Configure does.
- ``boiler`` (1.4.1): Boiler settings, the boiler's own settings changed by the E32 on the owner's word, as
  Configure → Heating and boiler → Boiler settings shows them (one read of the E32, the words of Configure in Home
  Assistant's language beside the raw values). Nothing is saved through ``settings/save``: every change is an action
  of ``settings/action`` (``ACTIONS``: boiler_allow, boiler_stop, boiler_advanced, boiler_write, boiler_watch,
  boiler_checked, boiler_put_back), each one the Configure step's own function from e32_boiler_settings_flow, so
  the same input sends the same E32 requests and gets the same refusal keys. The E32's boiler settings routes have
  no If-Match: the E32 guards them itself (one change at a time, the watcher's token, the daily cap).

Every model is plain JSON in the user's unit; what only informs (the lowest water temperature now, the boiler's own
maximum, the recognised boiler) is under ``live``, which the token leaves out (settings.LIVE), so a new reading never
makes a save "changed elsewhere". Errors are the flow's own keys with their placeholders (the panel has a sentence for
each one).
"""
from __future__ import annotations

from homeassistant.exceptions import HomeAssistantError

from . import valve_learn as vl
from .const import DOMAIN
from .settings import SettingsError, register_section

ITEMS = (None, "flow", "limits", "circuits", "care", "boiler", "water")


# -- what Home Assistant holds -------------------------------------------------------------------------------------

def _state(hass, entry):
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    return state if isinstance(state, dict) else {}


def _hub(hass, entry):
    return _state(hass, entry).get("heating_hub")


def _plan_link(hass, entry):
    """The room-plan link of the stored E32 connection (its sign-in and lock); SettingsError connect_e32 without."""
    from .room_plan import has_room_plan
    link = getattr(_hub(hass, entry), "plan", None) if has_room_plan(entry) else None
    if link is None:
        raise SettingsError("connect_e32")
    return link


def _flow_link(hass, entry, create=False):
    """The flow-options link (e32_flow); None while the platforms have not made it (``create``: make it, as
    Configure's forms do)."""
    from .e32_flow import KEY, flow_link
    link = _state(hass, entry).get(KEY)
    if link is None and create:
        _plan_link(hass, entry)
        link = flow_link(hass, entry)
    return link


def _plan_failure(err):
    """A refused or failed room-plan write as the flow's error key and placeholders (E32RoomFlow._e32_failure)."""
    from .e32_room_flow import E32RoomFlow
    key, placeholders = E32RoomFlow._e32_failure(None, err)
    return SettingsError(key, **placeholders)


def _boiler_maximum(hass, entry):
    """The boiler's own maximum heating temperature (°C) when it reports one (E32RoomFlow._boiler_maximum)."""
    client = getattr(_state(hass, entry).get("v1_connection"), "client", None)
    if client is None:
        return None
    from .heating_advice import boiler_maximum
    return boiler_maximum(client)


def _minimum_now(hub, unit):
    """{"value", "kind": standard | own | learned} of the lowest water temperature the E32 applies now, or None."""
    from .e32_room_flow import flow_shown, minimum_flow_now
    now = minimum_flow_now(getattr(hub, "summary", None))
    return None if now is None else {"value": flow_shown(round(now[0]), unit), "kind": now[1]}


def _options(settings):
    """The three options of the flow form as the panel shows them (the flow's field names)."""
    from .e32_flow import DESIGN_FLOW_AUTOMATIC, DESIGN_FLOW_KEY
    design = settings[DESIGN_FLOW_KEY]
    model = {"smart_warm_up": settings["apply_learned"], "weather_compensation": settings["weather_curve"],
             "hard_frost_water_temperature": DESIGN_FLOW_AUTOMATIC if design == 0 else str(design)}
    return model


# -- the list ------------------------------------------------------------------------------------------------------

def _card(hub, circuit_id, circuit):
    """One circuit of the Heating page row: its kind, and for a manifold (F-2a, G1) its name and number."""
    card = {"id": circuit_id, "kind": circuit.get("kind")}
    from .e32_shelly import manifold_label
    from .floor_circuits import circuits_of, known_record
    record = known_record(hub)
    circuits = circuits_of(record) if record is not None else []
    if manifold_label(hub, circuit_id, "en") is not None:
        card.update(slim=True, **_manifold_name(circuits, circuit_id))
    return card


def _manifold_name(circuits, circuit_id):
    """{"name": what the owner called it (alike names told apart), "n": its place among the floor circuits}."""
    from .floor_circuits import labels, named
    own = next((c for c in circuits if c["id"] == circuit_id), None)
    floors_ = [c["id"] for c in circuits if c.get("kind") == "floor"]
    number = floors_.index(circuit_id) + 1 if circuit_id in floors_ else 1
    return {"name": labels(circuits, "en").get(circuit_id) if own is not None and named(own) else None, "n": number}


def _list(hass, entry):
    from .e32_boiler_settings import offered as boiler_settings_offered
    from .e32_care import care_offered
    from .e32_flow import temperature_unit
    from .e32_room_flow import MINIMUM_AUTOMATIC_KEY, flow_shown
    from .e32_shelly import CIRCUIT_ID, pump_of
    hub, unit = _hub(hass, entry), temperature_unit(hass)
    plan = getattr(getattr(hub, "plan", None), "plan", None)
    limits = None
    if type(plan) is dict:
        low, high = plan.get("minimum_flow_c"), plan.get("maximum_flow_c")
        limits = {"automatic": plan.get(MINIMUM_AUTOMATIC_KEY) if type(plan.get(MINIMUM_AUTOMATIC_KEY)) is bool else None,
                  "minimum": flow_shown(low, unit) if type(low) is int else None,
                  "maximum": flow_shown(high, unit) if type(high) is int else None}
    link = _flow_link(hass, entry)
    settings = getattr(link, "settings", None)
    from .manifold_form import supported
    circuits = [_card(hub, circuit_id, circuit) for circuit_id, circuit in (getattr(hub, "circuits", None) or {}).items()
                if CIRCUIT_ID.fullmatch(str(circuit_id)) and pump_of(circuit) is not None]
    # 1.4.13 (H1): on a Hub with the manifolds' feature the row "Manifold" is always there (also without one); it replaces
    # "Heating circuits". Its line: the manifolds' names from the last record read (no Hub read here).
    manifolds = _manifold_names(hub) if supported(hub) else None
    return {"unit": unit, "limits": limits, **({"manifolds": manifolds} if manifolds is not None else {}),
            "flow_offered": link is not None and not link.unsupported,
            "flow": _options(settings) if type(settings) is dict else None,
            "care_offered": care_offered(hass, entry),
            "care": {"yours": len(settings["tuning_manual"])} if type(settings) is dict and "tuning_manual" in settings else None,
            "circuits": circuits if manifolds is None else [],
            "boiler_choice": _boiler_choice(hass, entry),
            "boiler_settings": boiler_settings_offered(hass, entry),
            # 1.4.4: Learn again: house (e32_learned.py), only on firmware that offers it.
            "relearn": _relearn(hub),
            "live": {"minimum_now": _minimum_now(hub, unit) if limits and limits["automatic"] else None,
                     "boiler_settings": _boiler_now(hass, entry), **_water_now(hub)}}


def _water_now(hub):
    """1.4.14 (own_water.py): {"water": is a sensor of your own chosen} for the row "Supply and return", only on a Hub that has the
    choice; {} for every other Hub (no row). No Hub read here."""
    from .own_water import SIDES, is_chosen
    if getattr(hub, "water_supported", None) is not True:
        return {}
    return {"water": any(is_chosen(hub, name) for name in SIDES)}


def _manifold_names(hub):
    """The manifolds of the last record read, for the row's line: [{id, name (its own, or None: the panel says the Hub's word
    by its place, n)}], the floor circuits in the record's order (an old floor circuit is a manifold on this Hub too, H8);
    [] before a record was read."""
    from .floor_circuits import circuits_of, known_record, named
    record = known_record(hub)
    floors_ = [c for c in (circuits_of(record) if record is not None else []) if c.get("kind") == "floor"]
    return [{"id": c["id"], "name": c["name"].strip() if named(c) else None, "n": i + 1} for i, c in enumerate(floors_)]


def _relearn(hub):
    from .e32_learned import supported
    return hub is not None and supported(hub)


def _boiler_now(hass, entry):
    """The Boiler settings row of the list (1.4.1): {state: off | on | busy | blocked, writes_today, preview} from the
    telemetry the E32 last sent (e32_boiler_settings), None while Configure offers no boiler settings. No E32 read."""
    from .e32_boiler_settings import boiler_settings_state, offered, reads_only
    telemetry = getattr(boiler_settings_state(hass, entry), "telemetry", None)
    if telemetry is None or not offered(hass, entry):
        return None
    state = ("blocked" if telemetry["unresolved"] else "busy" if telemetry["transaction"] is not None or telemetry["phase"] != "idle"
             else "on" if telemetry["persistent"] else "off")
    return {"state": state, "writes_today": telemetry["writes_today"],
            **({"ems_plus": True} if reads_only(hass, entry) else {})}


# -- Smart warm-up and heating curve ---------------------------------------------------------------------------

async def _flow_settings(hass, entry):
    """(link, the options as the E32 reported them last); read from the E32 once when Home Assistant has none yet."""
    link = _flow_link(hass, entry, create=True)
    if link is None or link.unsupported:
        raise SettingsError("e32_settings_update_required")
    settings = link.settings if type(link.settings) is dict else await link.async_read_now()
    return link, settings


async def _read_flow(hass, entry):
    _link, settings = await _flow_settings(hass, entry)
    return _options(settings)


async def _save_flow(hass, entry, values):
    from .e32_flow import (DESIGN_CHOICES, DESIGN_FLOW_AUTOMATIC, DESIGN_FLOW_KEY,
                           async_save_options, option_changes)
    link, stored = await _flow_settings(hass, entry)
    choice = values.get("hard_frost_water_temperature")
    if choice not in DESIGN_CHOICES:
        raise SettingsError("e32_flow_options_failed")
    wanted = {"apply_learned": values.get("smart_warm_up"), "weather_curve": values.get("weather_compensation"),
              DESIGN_FLOW_KEY: 0 if choice == DESIGN_FLOW_AUTOMATIC else int(choice)}
    try:
        # The token check just compared what the panel showed with what the E32 reports now: shown is stored.
        changes = option_changes(stored, stored, wanted)
    except ValueError as err:
        raise SettingsError(str(err)) from None
    if changes and (error := await async_save_options(link, changes)) is not None:
        raise SettingsError(error)
    return None


# -- the water temperature limits ------------------------------------------------------------------------------------

async def _limits_plan(hass, entry):
    link = _plan_link(hass, entry)
    if type(link.plan) is dict:
        return link, link.plan
    try:
        return link, await link.async_read()
    except HomeAssistantError as err:
        raise _plan_failure(err) from None


async def _limits_plan_now(hass, entry):
    """The plan as the Hub holds it now, for the opened screen (1.4.14, H2): the Hub's offer changes without a new revision (after a
    restart or an update it has not read the boiler's setting yet), so the plan read last can miss it. A Hub that does not answer
    now: the plan read last, when there is one."""
    link = _plan_link(hass, entry)
    try:
        return await link.async_read()
    except HomeAssistantError as err:
        if type(link.plan) is dict:
            return link.plan
        raise _plan_failure(err) from None


def _ranges(unit):
    from .e32_room_flow import E32RoomFlow
    return E32RoomFlow._flow_ranges(unit)


async def _read_limits(hass, entry):
    from .e32_flow import (ASK_ABOVE_C, FALLBACK_HIGHEST_C, highest_offer, standard_note, temperature_unit)
    from .e32_room_flow import FLOW_MAXIMUM_C, FLOW_MINIMUM_C, MINIMUM_AUTOMATIC_KEY, flow_shown
    plan = await _limits_plan_now(hass, entry)
    unit = temperature_unit(hass)
    low, high = plan.get("minimum_flow_c"), plan.get("maximum_flow_c")
    model = {"minimum_flow_temperature": flow_shown(low if type(low) is int else 30, unit),
             "maximum_flow_temperature": flow_shown(high if type(high) is int else FALLBACK_HIGHEST_C, unit), "unit": unit,
             "minimum_range": [flow_shown(v, unit) for v in FLOW_MINIMUM_C],
             "maximum_range": [flow_shown(v, unit) for v in FLOW_MAXIMUM_C],
             "ask_above": flow_shown(ASK_ABOVE_C, unit)}
    tick = type(plan.get(MINIMUM_AUTOMATIC_KEY)) is bool
    if tick:
        model[MINIMUM_AUTOMATIC_KEY] = plan[MINIMUM_AUTOMATIC_KEY]
    boiler = _boiler_maximum(hass, entry)
    # 1.4.14 (H2, H6): what the Hub offers (the boiler's own setting, a number or None), where the number comes from ("boiler"
    # or None) and whether a room has floor heating (the one sentence about the maximum thermostat). Under live: a new
    # reading of the boiler never makes a save "changed elsewhere".
    offer = highest_offer(plan)
    model["live"] = {"boiler_maximum": flow_shown(boiler, unit) if boiler is not None else None,
                     "minimum_now": _minimum_now(_hub(hass, entry), unit) if tick else None,
                     "offer": flow_shown(offer, unit) if offer is not None else None, "standard": standard_note(plan),
                     "floor": any(type(room) is dict and room.get("emitter") == "floor" for room in plan.get("rooms", []))}
    # KLEIN-8 punt 2: a raise on this screen is followed by the advice to learn again (the panel says it), only where it is true.
    from .e32_flow import smart_warm_up, warms_up_early_with_radiators
    if _relearn(_hub(hass, entry)) and warms_up_early_with_radiators(plan, smart_warm_up(hass, entry.entry_id) is not False):
        model["live"]["relearn"] = True
    return model


async def _save_limits(hass, entry, values):
    from .e32_flow import async_save_limits, limit_edits, limit_warnings, temperature_unit
    from .e32_room_flow import MINIMUM_AUTOMATIC_FIELD, FlowError
    if values.get("take_over") is True:
        return await _take_over(hass, entry)
    link, plan = await _limits_plan(hass, entry)
    unit = temperature_unit(hass)
    try:
        edits, _low, high = limit_edits(plan, values.get(MINIMUM_AUTOMATIC_FIELD), values.get("minimum_flow_temperature"),
                                        values.get("maximum_flow_temperature"), unit)
    except FlowError as err:
        raise SettingsError(err.key, **_ranges(unit)) from None
    if not edits:
        return None
    warnings = limit_warnings(plan, high, _boiler_maximum(hass, entry))
    if warnings and values.get("confirmed") is not True:
        # The panel asks first (its confirm); a save without that answer gets the flow's warning, on its field.
        field = next(iter(warnings))
        raise SettingsError(warnings[field], field, **_ranges(unit))
    try:
        await async_save_limits(link, edits)
    except HomeAssistantError as err:
        raise _plan_failure(err) from None
    return None


async def _take_over(hass, entry):
    """1.4.14 (H2): the button "Take over": the boiler's own setting the Hub offers becomes the highest water, read now from the
    Hub (never from what the screen showed). The button is the "yes": no second question (H3). Nothing offered now: nothing
    written (the screen reads again and the line is gone)."""
    from .e32_flow import async_save_limits, highest_offer
    link, _stale = await _limits_plan(hass, entry)
    try:
        plan = await link.async_read()
        offer = highest_offer(plan)
        if offer is not None:
            await async_save_limits(link, {"maximum_flow_c": offer})
    except HomeAssistantError as err:
        raise _plan_failure(err) from None
    return None


# -- the heating circuits --------------------------------------------------------------------------------------------

async def _circuit_record(hass, entry, write=False):
    from .e32_shelly import pump_settings, record_circuits, shelly_link
    _plan_link(hass, entry)
    link = shelly_link(hass, entry)
    try:
        record = await link.async_record()
    except HomeAssistantError as err:
        raise _circuit_failure(err, write=write) from None
    from .floor_circuits import kind
    pumps = [(c, pump_settings(record, c["id"])) for c in record_circuits(record)]
    # G4: a manifold not yet mounted is not offered. G3: a Smart manifold is shown only (kept in the record).
    return link, [(c, settings) for c, settings in pumps if settings is not None and kind(c) != "not_mounted"], record


# What a failed circuits request says, by the error's translation key (room_plan.LINK_ERRORS, e32_shelly.shelly_error):
# the sentences carry no code from the Hub. Other failures: nothing answered (a read) or nothing stored (a save).
_CIRCUIT_SENTENCES = {"e32_update_required": "e32_settings_update_required", "room_plan_password": "e32_password_changed",
                      "e32_no_free_session": "e32_settings_no_free_session", "e32_session_capacity": "e32_settings_no_free_session",
                      "e32_busy": "e32_settings_busy"}


def _circuit_failure(err, write):
    """The SettingsError of a failed read (write False) or save of the heating circuits, without a raw code."""
    key = getattr(err, "translation_key", None)
    if (getattr(err, "translation_placeholders", None) or {}).get("error") == "controller_update_required":
        key = "e32_update_required"
    if key in _CIRCUIT_SENTENCES:
        return SettingsError(_CIRCUIT_SENTENCES[key])
    if write and key == "shelly_unconfirmed":
        return SettingsError("e32_settings_unconfirmed")
    from .e32_shelly import PUMP_REFUSALS, refusal_code
    if write and refusal_code(err) in PUMP_REFUSALS:  # FLOOR-2A (G7): the Hub's sentence for that rule
        return SettingsError(PUMP_REFUSALS[refusal_code(err)])
    return SettingsError("heating_circuit_failed" if write else "heating_circuit_unreadable")


async def _read_circuits(hass, entry):
    from .floor_circuits import kind, labels, state_word
    _link, pumps, record = await _circuit_record(hass, entry)
    hub, cards, model, live = _hub(hass, entry), [], {}, {}
    for circuit, settings in pumps:
        if kind(circuit) == "slim":  # G3: its rooms, its highest temperature and its state are read only, from the record
            rooms = [{"id": r, "name": _room_name(hub, r)} for r in circuit.get("rooms") or []]
            card = {"id": circuit["id"], "kind": circuit.get("kind"), "slim": True, "rooms": rooms,
                    "highest": settings["max_supply_c"], "in_use": circuit.get("in_use") is not False,
                    **_manifold_name(record_circuits_of(record), circuit["id"])}
            doc = (getattr(hub, "circuits", None) or {}).get(circuit["id"])
            if vl.offered(circuit) and vl.capable(hub, circuit, doc):  # VALVE-PAGE-1: the one switch of the valve's learning, and what the Hub says about it (not in the token)
                model[f"{circuit['id']}:valve_learn"] = vl.is_on(circuit)
                live[f"learn:{circuit['id']}"] = vl.lines(circuit, doc)
            cards.append(card)
            continue
        cards.append({"id": circuit["id"], "kind": circuit.get("kind")})
        for key, value in settings.items():
            model[f"{key}:{circuit['id']}"] = value
    model["circuits"] = cards
    if _hub_without_manifolds(hub):
        model["update_hub"] = True  # H6: one line, the Hub must be updated before the manifold can be set here
    if live:
        model["live"] = live
    return model


def _hub_without_manifolds(hub):
    """A Hub (not the old gateway, which keeps its own words) whose software has no manifolds' form yet: known only once Home
    Assistant read its plan (ronde 4, V13: never "update the Hub" before that)."""
    from .manifold_form import supported
    plan = getattr(getattr(hub, "plan", None), "plan", None)
    return "-hub" in str(getattr(hub, "firmware_version", None) or "") and type(plan) is dict and not supported(hub)


def record_circuits_of(record):
    from .floor_circuits import circuits_of
    return circuits_of(record)


def _room_name(hub, room_id):
    item = (getattr(hub, "rooms", None) or {}).get(room_id)
    name = item.get("name") if type(item) is dict else None
    return name.strip() if type(name) is str and name.strip() else str(room_id)


async def _save_circuits(hass, entry, values):
    from .e32_shelly import pump_changes
    from .floor_circuits import kind
    link, pumps, _record = await _circuit_record(hass, entry)  # a failed read here changed nothing: the read's sentence
    writes = []
    learn = []
    for circuit, current in pumps:
        if kind(circuit) == "slim":
            # shown only: the Hub's room form owns the manifold; the one thing written from here is the valve's learning
            wanted = values.get(f"{circuit['id']}:valve_learn")
            if (vl.offered(circuit) and type(wanted) is bool and wanted is not vl.is_on(circuit)
                    and vl.capable(_hub(hass, entry), circuit, (getattr(_hub(hass, entry), "circuits", None) or {}).get(circuit["id"]))):
                learn.append((circuit, wanted))
            continue
        cid = circuit["id"]
        changes, errors, _wanted = pump_changes(
            current, values.get(f"control:{cid}", current["control"]),
            values.get(f"max_supply_c:{cid}", current["max_supply_c"]),
            values.get(f"run_on_max_minutes:{cid}", current["run_on_max_minutes"]))
        if errors:
            field = next(iter(errors))
            raise SettingsError(errors[field], "base" if field == "base" else f"{field}:{cid}", error="invalid_value")
        if changes:
            writes.append((cid, changes))
    for cid, changes in writes:
        try:
            await link.async_pump_settings(cid, changes)
        except HomeAssistantError as err:
            raise _circuit_failure(err, write=True) from None
    for circuit, wanted in learn:
        try:
            await link.async_valve_learn(circuit["id"], wanted)
        except HomeAssistantError as err:
            from .e32_shelly import refusal_code
            if refusal_code(err) == "valve_learn_valve_not_open":  # the valve's position, when the Hub tells it
                pos = await link.async_valve_position(circuit["manifold"]["valve"])
                field = f"{circuit['id']}:valve_learn"
                raise (SettingsError("heating_valve_not_open", field, n=pos) if pos is not None
                       else SettingsError("heating_valve_not_open_unknown", field)) from None
            raise _circuit_failure(err, write=True) from None
    return None


# -- Comfort and boiler care ----------------------------------------------------------------------------------------

def _care_failure(err):
    from .e32_care import _failure
    key, placeholders = _failure(err)
    return SettingsError(key, **placeholders)


async def _care_settings(hass, entry):
    """(link, settings) read from the E32 now (the self-tuning moves the values in effect)."""
    link = _flow_link(hass, entry, create=True)
    if link is None:
        raise SettingsError("connect_e32")
    try:
        settings = await link.async_read_now()
    except HomeAssistantError as err:
        raise _care_failure(err) from None
    if "tuning_manual" not in settings:
        raise SettingsError("care_update_required")
    return link, settings


async def _read_care(hass, entry):
    from .e32_care import KNOBS, shown_value, standard_leads_of
    standard = standard_leads_of(hass, entry)
    _link, settings = await _care_settings(hass, entry)
    tuning, manual = settings["tuning"], settings["tuning_manual"]
    model = {"knobs": [], "live": {}}
    for key, (auto, default, low, high, step, unit, _scale, _decimals) in KNOBS.items():
        model["knobs"].append({"key": key, "automatic_knob": auto, "standard": shown_value(key, default), "min": low,
                               "max": high, "step": step, "unit": unit})
        if key in standard:  # 1.4.14: the Hub keeps the standard value; the panel does not call it automatic
            model["knobs"][-1]["standard_value"] = True
        if auto:
            model[f"auto:{key}"] = key not in manual
        # 1.4.2 (P24): the value the self-tuning keeps moving is shown, not edited: under live, outside the token, so a
        # tune between reading and saving is no "changed elsewhere". Your own value stays in the model.
        where = model["live"] if auto and key not in manual else model
        where[f"value:{key}"] = shown_value(key, tuning[key])
    return model


async def _save_care(hass, entry, values):
    from .e32_care import KNOBS, changes_for, range_text, stored_value
    from .learned_overview import language
    link, settings = await _care_settings(hass, entry)
    action = values.get("action")
    if action is not None:
        if action not in ("auto_all", "reset"):
            raise SettingsError("care_rejected", error="invalid_action")
        change = {"tuning_manual": []} if action == "auto_all" else {"tuning": None}
    else:
        tuning, manual, wanted = settings["tuning"], settings["tuning_manual"], {}
        for key, knob in KNOBS.items():
            automatic = knob[0] and values.get(f"auto:{key}", key not in manual) is True
            if automatic:
                if key in manual:
                    wanted[key] = (True, tuning[key])
                continue
            try:
                wanted[key] = (False, stored_value(key, values.get(f"value:{key}")))
            except ValueError as err:
                raise SettingsError(str(err), f"value:{key}", range=range_text(key, language(hass))) from None
        change = changes_for(settings, wanted)
        if change is None:
            return None
    try:
        await link.async_change(change)
    except HomeAssistantError as err:
        raise _care_failure(err) from None
    return None


# -- your boiler (1.4.12): the choice the Hub keeps, shown here and made on the Hub -----------------------------------------

def _boiler_choice(hass, entry):
    """The line "Your boiler" (boiler_choice.py), language-neutral: {name, other, update}. Nothing is read from the Hub here and
    nothing is kept: the cache of the boiler values holds what the Hub said."""
    from .v1_boiler_fields import boiler_cache
    cache = boiler_cache(hass, entry.entry_id)
    shown = cache.shown() if hasattr(cache, "shown") else {"name": None, "other": None, "update": False}
    return {"name": shown["name"], "other": shown["other"], "update": shown["update"]}


async def _boiler_choice_page(hass, entry, item, values):
    """The page of the Hub where the boiler is chosen. Given only when the administrator taps the button: the address is
    not in the screen's model (as for the tester's test page)."""
    return {"url": f"{_boiler_link(hass, entry).address.rstrip('/')}/#boiler-model"}


# -- Boiler settings (1.4.1): the screen and the actions, on Configure's own functions (e32_boiler_settings_flow) --------

# Advanced (installer settings) stays open this long after its second confirmation (boiler_advanced), and closes
# when changing boiler settings is stopped or Home Assistant restarts. In memory only, per installation.
ADVANCED_KEY = "e32_boiler_settings_advanced"
ADVANCED_OPEN_S = 1800
# What a setting's value is shown in (the E32 table's units; a switch or a choice has none).
_UNITS = {"degC": "°C", "K": "K", "%": "%", "min": "min"}


def _when(moment):
    """A moment as ISO 8601 in UTC (the panel shows it in Home Assistant's locale and time format)."""
    from homeassistant.util import dt as dt_util
    return dt_util.as_utc(moment).replace(microsecond=0).isoformat() if moment is not None else None


def _boiler_link(hass, entry):
    """The E32 link for boiler settings; connect_e32 without a stored connection."""
    from .e32_system import link_for
    link = link_for(hass, entry)
    if link is None:
        raise SettingsError("connect_e32")
    return link


def _boiler_feature(hass, entry):
    """The link, on an E32 that sends boiler settings (Configure offers them only then); else the reason code."""
    from .e32_boiler_settings import offered
    link = _boiler_link(hass, entry)
    if not offered(hass, entry):
        raise SettingsError("e32_settings_update_required")
    return link


def _boiler_changeable(hass, entry):
    """Refuses a change on an EMS+ boiler with the Hub's own sentence: the Hub reads its settings only."""
    from .e32_boiler_settings import reads_only
    if reads_only(hass, entry):
        raise SettingsError("boiler_setting_plus")


def _link_failure(err):
    """A failed or refused E32 request as the flow's error key: a named refusal of the E32 as its form error
    (with the E32's word in ``error``), any other failure as e32_system.failure says."""
    from .controller_link import BoilerSettingsRejected
    from .e32_boiler_settings_flow import refusal
    from .e32_system import failure
    if isinstance(err, BoilerSettingsRejected):
        return SettingsError(refusal(err.error), error=err.error)
    key, placeholders = failure(err)
    return SettingsError(key, **placeholders)


async def _boiler_document(link):
    from .controller_link import ControllerLinkError
    from .e32_boiler_settings_flow import async_read_document
    try:
        return await async_read_document(link)
    except ControllerLinkError as err:
        raise _link_failure(err) from None


async def _boiler_texts(hass):
    """The words Configure shows (Home Assistant's language): strings.json selector.boiler_settings_text."""
    from .e32_boiler_settings_flow import TEXTS
    from .options_navigation import async_flow_texts
    return await async_flow_texts(hass, TEXTS)


def _advanced_unlocked(hass, entry):
    from homeassistant.util import dt as dt_util
    until = _state(hass, entry).get(ADVANCED_KEY)
    return until is not None and dt_util.utcnow() < until


def _advanced_until(hass, entry):
    """When Advanced closes by itself (ISO 8601 UTC), while it is open: the panel says "Advanced open, {n} min left"."""
    return _when(_state(hass, entry).get(ADVANCED_KEY)) if _advanced_unlocked(hass, entry) else None


def _set_advanced(hass, entry, unlocked):
    from datetime import timedelta
    from homeassistant.util import dt as dt_util
    data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if not isinstance(data, dict):
        return
    if unlocked:
        data[ADVANCED_KEY] = dt_util.utcnow() + timedelta(seconds=ADVANCED_OPEN_S)
    else:
        data.pop(ADVANCED_KEY, None)


def _allowed(row, low, high):
    """{min, max, step} of a number, or the list of values of a switch or a choice."""
    return {"min": low, "max": high, "step": 1} if row.kind == "number" else list(range(low, high + 1))


def _watch_model(texts, watch, doc):
    """The change Home Assistant watches (it holds the token): what to look for at the boiler, and until when."""
    from datetime import timedelta
    from .e32_boiler_settings import setting_name, value_text
    window = (doc or {}).get("watch_window_s", 900)
    setting = watch.setting
    return {"setting": setting, "name": setting_name(texts, setting), "value": watch.value,
            "value_text": value_text(texts, setting, watch.value), "before": watch.before,
            "before_text": value_text(texts, setting, watch.before),
            "since": _when(watch.until - timedelta(seconds=window)), "until": _when(watch.until),
            "state": (doc or {}).get("phase", "watching")}


def _said(texts, reason, last, setting, value):
    """The answer's words of a result: the reason key (strings.json options.abort) and its placeholders as
    Configure fills them, with the raw values beside them."""
    from .e32_boiler_settings import setting_name, value_text
    from .e32_boiler_settings_flow import result_values
    setting, value, before = result_values(last, setting, value)
    return {"result": reason, "setting": setting, "value": value, "before": before,
            "placeholders": {"setting": setting_name(texts, setting), "value": value_text(texts, setting, value),
                             "before": value_text(texts, setting, before)}}


def _unsupported(reason):
    return {"supported": False, "reason": reason, "allowed": False, "state": None,
            "writes_today": 0, "daily_cap": 12, "settings": [], "advanced_unlocked": False, "advanced_until": None,
            "watch": None}


async def _read_boiler(hass, entry):
    """The boiler settings as Configure's menu shows them (one read of the E32, as the menu does)."""
    from .controller_link import ControllerLinkError
    from .e32_boiler_settings import (ROWS, SWITCHES_OFF_WARNED, choices, is_opentherm, offered, read_only_text, setting_name,
                                      value_text, verification_text, warning_of, warning_text, watch_of, reads_only)
    from .e32_boiler_settings_flow import async_read_document, nothing_to_change, state_of
    from .e32_system import failure
    link = _boiler_link(hass, entry)
    if not offered(hass, entry):
        return _unsupported("e32_settings_update_required")  # firmware without boiler settings: Configure has none
    try:
        doc = await async_read_document(link)
    except ControllerLinkError as err:
        key, placeholders = failure(err)
        if key == "e32_settings_update_required":
            return _unsupported(key)  # older firmware with the retained telemetry still on the broker
        raise SettingsError(key, **placeholders) from None
    if not doc["compiled"]:
        return _unsupported("boiler_setting_unavailable")
    texts = await _boiler_texts(hass)
    watch = watch_of(hass, entry, doc)
    transaction = doc["transaction"]
    plus = reads_only(hass, entry)
    settings = []
    for setting, row in ROWS.items():
        item = doc["settings"].get(setting)
        if item is None:
            continue
        pending = None
        if transaction is not None and transaction.get("id") == setting:
            ours = watch is not None and watch.setting == setting
            pending = {"value": transaction.get("value"), "before": transaction.get("before"), "phase": doc["phase"],
                       "since": _watch_model(texts, watch, doc)["since"] if ours else None, "ours": ours}
        low, high = item["user_minimum"], item["user_maximum"]
        settings.append({
            "key": setting, "name": setting_name(texts, setting), "kind": row.kind, "unit": _UNITS.get(row.unit),
            "current": item["value"], "current_text": value_text(texts, setting, item["value"]),
            "allowed": _allowed(row, low, high), "allowed_advanced": _allowed(row, item["minimum"], item["maximum"]),
            "choices": None if row.kind == "number" else [
                {"value": int(c["value"]), "label": c["label"]}
                for c in choices(texts, setting, item["minimum"], item["maximum"])],
            "advanced": row.level == "installer",
            "verification": item["verification"], "verification_text": verification_text(texts, item["verification"]),
            "changeable": item["verification"] != "unsupported" and not item["read_only"] and not plus,
            "switch_off_question": SWITCHES_OFF_WARNED.get(setting),
            "last_result": item["last_result"], "changed_by_e32": item["last_result"] in ("written", "kept"),
            "pending": pending,
            # An OpenTherm Hub's rows only (an EMS row has neither key): why a row cannot be changed, and the sentence
            # that comes before changing the highest heating water.
            **({"read_only": item["read_only"], "read_only_text": read_only_text(texts, item["read_only"])}
               if item["read_only"] else {}),
            **({"warning": warning_of(setting, item), "warning_text": warning_text(texts, warning_of(setting, item))}
               if warning_of(setting, item) else {})})
    return {"supported": True, "reason": None, "allowed": doc["persistent"],
            "state": state_of(doc), "writes_today": doc["writes_today"], "daily_cap": doc["daily_cap"],
            "settings": settings, "advanced_unlocked": _advanced_unlocked(hass, entry),
            "advanced_until": _advanced_until(hass, entry),
            "watch": _watch_model(texts, watch, doc) if watch is not None else None,
            **({"nothing_to_change": True} if nothing_to_change(doc) else {}),
            **({"opentherm": True} if is_opentherm(doc) else {}),
            **({"ems_plus": True} if plus else {})}


def _flag(values, key):
    value = values.get(key)
    if type(value) is not bool:
        raise SettingsError("boiler_setting_refused", key, error="invalid_request")
    return value


async def _boiler_allow(hass, entry, item, values):
    """= the steps boiler_settings_allow (the tick ``confirm``) and boiler_settings_stop."""
    from .controller_link import ControllerLinkError
    from .e32_boiler_settings_flow import async_switch
    allow = _flag(values, "allow")
    link = _boiler_feature(hass, entry)
    if allow:
        _boiler_changeable(hass, entry)
    if allow and values.get("confirm") is not True:
        raise SettingsError("boiler_settings_confirm", "confirm")
    try:
        await async_switch(link, allow)
    except ControllerLinkError as err:
        raise _link_failure(err) from None
    if not allow:
        _set_advanced(hass, entry, False)
    return {"allowed": allow, "result": "boiler_settings_allowed" if allow else "boiler_settings_stopped"}


async def _boiler_stop(hass, entry, item, values):
    """= the step boiler_settings_stop (boiler_allow with allow false)."""
    return await _boiler_allow(hass, entry, item, {"allow": False})


async def _boiler_advanced(hass, entry, item, values):
    """The second confirmation of Advanced (installer settings): ``confirm`` true opens it, false closes it; without
    the answer, the step's refusal (boiler_settings_own_risk)."""
    confirm = values.get("confirm")
    _boiler_feature(hass, entry)
    if confirm is True:
        _boiler_changeable(hass, entry)
    if type(confirm) is not bool:
        raise SettingsError("boiler_settings_own_risk", "own_risk")
    _set_advanced(hass, entry, confirm)
    return {"advanced_unlocked": confirm}


async def _boiler_write(hass, entry, item, values):
    """= the steps boiler_settings_pick / _advanced, _value and _off: {setting, value, advanced?, confirm?}."""
    from .controller_link import ControllerLinkError
    from .e32_boiler_settings import SWITCHES_OFF_WARNED
    from .e32_boiler_settings_flow import after_write, async_write, candidates, result_reason, value_outcome
    link = _boiler_feature(hass, entry)
    _boiler_changeable(hass, entry)
    setting, advanced = values.get("setting"), values.get("advanced") is True
    if advanced and not _advanced_unlocked(hass, entry):
        raise SettingsError("boiler_settings_own_risk", "own_risk")
    doc = await _boiler_document(link)
    if setting not in candidates(doc, advanced):
        raise SettingsError("boiler_setting_unknown", "setting")
    value, outcome = value_outcome(setting, doc["settings"][setting], advanced, values.get("value"))
    if outcome == "out_of_range":
        raise SettingsError("boiler_setting_out_of_range", "value")
    texts = await _boiler_texts(hass)
    if outcome == "unchanged":
        return {"written": False, "watch": None, **_said(texts, "boiler_setting_unchanged", None, setting, value)}
    if outcome == "switch_off" and values.get("confirm") is not True:
        # Configure's "Really switch it off?": the panel asks first and sends confirm.
        raise SettingsError("boiler_setting_switch_off", "value", what=texts[SWITCHES_OFF_WARNED[setting]],
                            what_key=SWITCHES_OFF_WARNED[setting])
    try:
        doc, token = await async_write(link, setting, value, advanced)
    except ControllerLinkError as err:
        raise _link_failure(err) from None
    outcome, last = after_write(hass, entry, doc, token, setting)
    if outcome == "busy":
        raise SettingsError("boiler_setting_busy")
    if outcome == "watch":
        from .e32_boiler_settings import watch_of
        return {"written": True, "watch": _watch_model(texts, watch_of(hass, entry), doc), "result": None}
    reason = result_reason(hass, entry, last)
    return {"written": reason == "boiler_setting_saved", "watch": None, **_said(texts, reason, last, setting, value)}


async def _ended(hass, entry, link, texts, setting):
    """No watch Home Assistant holds for this setting: read the E32 and say what is going on (nothing is written)."""
    from .e32_boiler_settings import result_of, watch_of
    from .e32_boiler_settings_flow import RESULTS
    doc = await _boiler_document(link)
    watch = watch_of(hass, entry, doc)
    if watch is not None and (setting is None or watch.setting == setting):
        return {"state": "watching" if doc["phase"] == "watching" else "writing", "confirmed": doc["phase"] == "watching",
                "watch": _watch_model(texts, watch, doc), "result": None}
    transaction = doc["transaction"]
    if transaction is not None and (setting is None or transaction.get("id") == setting):
        return {"state": "elsewhere", "confirmed": False, "watch": None, "result": None,
                "setting": transaction.get("id")}
    last = result_of(doc, setting) if setting is not None else doc["last"]
    reason = RESULTS.get(last["result"]) if last is not None else None
    said = _said(texts, reason, last, setting, None) if reason is not None else {"result": None}
    return {"state": "ended", "confirmed": False, "watch": None, **said}


async def _boiler_watch(hass, entry, item, values):
    """= the step boiler_settings_watch: what to look for at the boiler and whether the boiler read it back
    (``state`` watching), or how the change ended. One read of the E32; call it when the dialog opens, never in a
    loop (the E32 has four web sessions)."""
    link = _boiler_feature(hass, entry)
    return await _ended(hass, entry, link, await _boiler_texts(hass), values.get("setting"))


async def _confirm(hass, entry, values, keep):
    """= the steps boiler_settings_keep / _put_back: one sign-in with the kept token, then the E32's result."""
    from .controller_link import ControllerLinkError
    from .e32_boiler_settings import watch_of
    from .e32_boiler_settings_flow import after_confirm, async_confirm, result_reason
    link = _boiler_feature(hass, entry)
    texts, setting = await _boiler_texts(hass), values.get("setting")
    watch = watch_of(hass, entry)
    if watch is None or setting is not None and watch.setting != setting:
        return {"done": False, **await _ended(hass, entry, link, texts, setting)}  # it ended meanwhile: say how
    try:
        doc = await async_confirm(link, watch, keep)
    except ControllerLinkError as err:
        raise _link_failure(err) from None
    last = after_confirm(hass, entry, doc, watch.setting)
    reason = result_reason(hass, entry, last)
    return {"done": True, "state": "ended" if last is not None else "writing", "watch": None,
            **_said(texts, reason, last, watch.setting, watch.value)}


async def _boiler_put_back(hass, entry, item, values):
    return await _confirm(hass, entry, values, False)


async def _boiler_checked(hass, entry, item, values):
    """With ``setting``: the watched change; ``ok`` true keeps it (boiler_settings_keep), false is Done for now
    (boiler_settings_leave: the watch goes on, the E32 puts it back at ``until``). Without ``setting``: the Repair
    after a put-back that failed (boiler_setting_checked); ``ok`` true says the boiler was checked."""
    from homeassistant.helpers import issue_registry as ir
    from .controller_link import ControllerLinkError
    from .e32_boiler_settings import FAILED_ISSUE, watch_of
    from .e32_boiler_settings_flow import async_acknowledge
    ok = _flag(values, "ok")
    link = _boiler_feature(hass, entry)
    if values.get("setting") is not None:
        if ok:
            return await _confirm(hass, entry, values, True)
        watch = watch_of(hass, entry)
        texts = await _boiler_texts(hass)
        if watch is None or watch.setting != values["setting"]:
            return {"done": False, **await _ended(hass, entry, link, texts, values["setting"])}
        return {"done": True, "state": "watching", "watch": _watch_model(texts, watch, None), "result": None}
    if not ok:
        return {"acknowledged": False}
    try:
        await async_acknowledge(link)
    except ControllerLinkError as err:
        raise _link_failure(err) from None
    ir.async_delete_issue(hass, DOMAIN, f"{FAILED_ISSUE}_{entry.entry_id}")
    return {"acknowledged": True}


ACTIONS = {"boiler_choice_page": _boiler_choice_page, "boiler_allow": _boiler_allow, "boiler_write": _boiler_write, "boiler_watch": _boiler_watch,
           "boiler_checked": _boiler_checked, "boiler_put_back": _boiler_put_back, "boiler_stop": _boiler_stop,
           "boiler_advanced": _boiler_advanced}


async def _read_water(hass, entry):
    from .own_water import read_form
    return await read_form(hass, entry, _plan_link(hass, entry))


async def _save_water(hass, entry, values):
    from .own_water import save_form
    await save_form(hass, entry, _plan_link(hass, entry), values)


# -- the section ----------------------------------------------------------------------------------------------------

READ = {"flow": _read_flow, "limits": _read_limits, "circuits": _read_circuits, "care": _read_care, "boiler": _read_boiler,
        "water": _read_water}
SAVE = {"flow": _save_flow, "limits": _save_limits, "circuits": _save_circuits, "care": _save_care, "water": _save_water}


async def _read_manifold(hass, entry, item):
    from . import manifold_form as mf
    _plan_link(hass, entry)
    if item == "manifold":
        return await mf.read_list(hass, entry)
    return await mf.read_form(hass, entry, item.split("/", 1)[1])


async def _save_manifold(hass, entry, item, values):
    from . import manifold_form as mf
    _plan_link(hass, entry)
    if item == "manifold" and "request" not in values:
        await mf.save_list(hass, entry, values)
        return None
    answer = await mf.save_form(hass, entry, values)
    gone = item.split("/", 1)[1] if "/" in item else None
    if gone not in (None, mf.NEW) and not any(type(m) is dict and m.get("id") == gone for m in answer.get("manifolds") or []):
        # removed (Remove manifold, or its last room left): the panel goes to the list; this screen is not read again
        return {"screen": "manifold", "removed": True, "id": gone, "live": {}}
    return None


def _manifold_item(item):
    """``manifold``, ``manifold/new`` or ``manifold/<id>`` (an id as the Hub makes them: floor, floor2)."""
    from .manifold_form import _ID
    return type(item) is str and (item == "manifold" or (item.startswith("manifold/") and _ID.fullmatch(item[9:]) is not None))


async def read_heating(hass, entry, item=None):
    if item == "model":
        item = None  # 1.4.12: the address of the screen "Boiler model", which is gone, comes out at the list ("Your boiler")
    if item is None:
        _plan_link(hass, entry)
        from .ems_devices import products
        await hass.async_add_executor_job(products)  # the list of types names the boiler: read once, off the loop
        return _list(hass, entry)
    if item == "circuits" and _manifolds_here(hass, entry):
        item = "manifold"  # 1.4.13: the old address of the circuits opens the manifolds on a Hub with their form
    if _manifold_item(item):
        return {**await _read_manifold(hass, entry, item), "screen": "manifolds" if item == "manifold" else "manifold"}
    if item not in READ:
        raise SettingsError("unknown_section")
    return {**await READ[item](hass, entry), "screen": item}  # the panel's module draws the screen its model names


def _manifolds_here(hass, entry):
    from .manifold_form import supported
    return supported(_hub(hass, entry))


async def save_heating(hass, entry, item, values):
    if item == "circuits" and _manifolds_here(hass, entry):
        item = "manifold"
    if _manifold_item(item):
        return await _save_manifold(hass, entry, item, values)  # None: the core reads the screen again
    if item not in SAVE:
        raise SettingsError("unknown_section")  # the list itself saves nothing
    await SAVE[item](hass, entry, values)
    return None  # the core reads the screen again: the fresh model


register_section("heating", read_heating, save_heating, actions=ACTIONS)
