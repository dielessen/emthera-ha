"""MANIFOLD-HA (1.4.13, deel 3): the manifolds ("verdelers") of the floor heating in the settings panel, on a Hub with the
feature ``manifolds.v1`` (GET /config/heating ``features``).

Home Assistant draws, the Hub decides (F-2b, H4): every rule of a manifold is the Hub's, in ONE place
(src/control/ManifoldForm.h). The screens are drawn from the Hub's answer (GET /config/manifolds: the version, per manifold
what may be chosen, whether "switch on" and "The Hub learns the valve" may, what a save or a removal brings, whether a
manifold can be added) and the record (GET /config/shelly: the names of the parts); every change goes to the Hub as ONE
POST /config/manifolds with the version that was read. The panel (frontend/emthera-settings-heating_manifold.js) builds
that request as the Hub's own page does (data/html/floor.js request); this module only checks its shape and sends it.

The screens are items of the section Heating and boiler (settings_heating.py):

- ``manifold``: the list (one row per manifold, "Add manifold" or why not, a radiator group with its own pump keeps its
  three fields of 1.4.12: decision 7, saved as before through the record);
- ``manifold/<id>``: the form of one manifold; ``manifold/new``: a new one.

The version is the Hub's: a form's model puts everything the Hub said under ``live`` (outside the panel's token), so the
panel's own "changed elsewhere" never stands beside it (H5). A save refused because the manifolds changed meanwhile
(``manifolds_changed``) is answered with the screen read again; the panel lays what was typed over it, so the Hub's
sentence "What you entered is still there: check it and save again" is true. A save that gets no answer is read again
and said: on the Hub, or not. A save that waited for a free web session and was replaced by a newer one says so.
"""
from __future__ import annotations

import re

from homeassistant.exceptions import HomeAssistantError

from .settings import SettingsError

FEATURE = "manifolds.v1"
# Every code GET/POST /config/manifolds can answer (ManifoldForm.h answers[]); the panel has the Hub's sentence of each
# (docs/modern-thermostat/manifold-refusals.json; test_manifold_panel.py holds the two together). A code a newer Hub adds
# keeps the general sentence (``mf_refused``) and goes to the log.
CODES = (
    "invalid_json", "unknown_field", "invalid_request", "manifolds_changed", "unknown_manifold", "duplicate_circuit",
    "manifold_room_not_floor", "duplicate_circuit_room", "invalid_circuit_rooms", "invalid_circuits", "invalid_manifold_name",
    "manifold_needs_parts", "invalid_max_supply", "manifold_above_limit", "manifold_needs_room", "unknown_circuit_probe",
    "manifold_probe_busy", "manifold_probe_no_place", "manifold_parts_not_reporting", "manifold_hub_not_controlling",
    "valve_learn_needs_parts", "duplicate_pump", "duplicate_manifold_valve", "unknown_pump_device", "unknown_manifold_valve",
    "duplicate_circuit_probe", "duplicate_probe_role", "invalid_circuit_probe", "manifold_pump_not_switched", "invalid_valve_learn",
    "manifold_valve_in_room", "valve_learn_needs_report", "valve_learn_valve_not_open", "record_too_large", "save_unconfirmed",
    "manifold_would_go", "manifold_left_out")
# A change made meanwhile: the screen is read again (the panel keeps what was typed). Ronde 4 (V10): also a room that is no floor room
# any more (the panel sends the rooms of the Hub's answer as they are; the Hub refuses a room that is no floor room on another manifold
# or newly named; since ronde 5, V15, it takes one that stands on that same manifold already, from before).
STALE = ("manifolds_changed", "unknown_manifold", "manifold_room_not_floor")
_CODE = re.compile(r"[a-z0-9_]{1,48}")
_ID = re.compile(r"[a-z0-9_]{1,16}")
NEW = "new"
# The radiator group with its own pump (decision 7): its three fields, as #heating/circuits had them in 1.4.12.
RADIATOR_KEYS = ("control", "max_supply_c", "run_on_max_minutes")
# Ronde 8 (S2): the refusal that asks a question; the panel and Configure ask from it once, "Yes" sends the same again naming them.
ASK = "manifold_would_go"

# Ronde 8 (Z1 to Z5, X6; the slot V2, V8; V13 after the reading test: which pump, no sentence of the parts): the Hub's words of a
# removal (docs/modern-thermostat/manifold-refusals.json, word for word: test_manifold_round8.py), for Configure's sentence and the
# backup's check; the panel has its own copy (emthera-settings-heating_manifold.js). A sentence that starts with a name gets a capital
# letter, as the Hub's page does. plug_before: one sentence before a removal; plug, radiator_plug: the full one after it.
REMOVAL = {"en": {
           "what": {
                    "manifold": "manifold '{name}'",
                    "manifold_own": "'{name}'",
                    "radiators": "radiator group '{name}'",
                    "radiators_unnamed": "the radiator group"},
           "would_go": {
                    "question": "Remove {what}?",
                    "manifold": "{rooms} leaves this manifold. Then no room is on it any more.",
                    "manifold_many": "{rooms} leave this manifold. Then no room is on it any more.",
                    "radiators": "{rooms} leaves this radiator group. Then no room is on it any more.",
                    "radiators_many": "{rooms} leave this radiator group. Then no room is on it any more.",
                    "two_question": "Remove {what} and {what2}?",
                    "two_room": "{rooms} leaves {what}. Then no room is on it any more.",
                    "two_room_many": "{rooms} leave {what}. Then no room is on it any more.",
                    "two_yes": "Yes, remove both",
                    "two_no": "No, keep them",
                    "last_room": "This is the last room on {what}. The manifold is then removed too.",
                    "last_room_save": "If you save this, {what} is removed too, because this is the last room on it.",
                    "removed": "{what} is removed."},
           "plug": {
                    "off": "The pump of this manifold goes off within half an hour, and then the floor stays cold. If you want the floor to be warm, take away the smart plug between the pump and the socket. If the pump had its own pump switch, connect the pump to it again.",
                    "on": "The Hub no longer controls the pump of this manifold: that pump goes on within half an hour and stays on. You do not need to do anything."},
           "restore": {
                    "removed": "{what} is removed when you restore this backup."},
           "plug_before": {
                    "off": "The pump of this manifold then goes off within half an hour, and then the floor stays cold.",
                    "on": "The Hub then no longer controls the pump of this manifold: that pump goes on within half an hour and stays on.",
                    "radiators_off": "The pump of these radiators then goes off within half an hour, and then these radiators stay cold.",
                    "radiators_on": "The Hub then no longer controls the pump of these radiators: that pump goes on within half an hour and stays on."},
           "radiator_plug": {
                    "off": "The pump of these radiators goes off within half an hour, and then these radiators stay cold. If you want the radiators to be warm, take away the smart plug between the pump and the socket.",
                    "on": "The Hub no longer controls the pump of these radiators: that pump goes on within half an hour and stays on. You do not need to do anything."}},
    "nl": {
           "what": {
                    "manifold": "verdeler '{name}'",
                    "manifold_own": "'{name}'",
                    "radiators": "radiatorgroep '{name}'",
                    "radiators_unnamed": "de radiatorgroep"},
           "would_go": {
                    "question": "{what} verwijderen?",
                    "manifold": "{rooms} gaat van deze verdeler af. Dan hangt er geen ruimte meer aan.",
                    "manifold_many": "{rooms} gaan van deze verdeler af. Dan hangt er geen ruimte meer aan.",
                    "radiators": "{rooms} gaat van deze radiatorgroep af. Dan hangt er geen ruimte meer aan.",
                    "radiators_many": "{rooms} gaan van deze radiatorgroep af. Dan hangt er geen ruimte meer aan.",
                    "two_question": "{what} en {what2} verwijderen?",
                    "two_room": "{rooms} gaat van {what} af. Dan hangt er geen ruimte meer aan.",
                    "two_room_many": "{rooms} gaan van {what} af. Dan hangt er geen ruimte meer aan.",
                    "two_yes": "Ja, allebei verwijderen",
                    "two_no": "Nee, laat ze staan",
                    "last_room": "Dit is de laatste ruimte op {what}. De verdeler wordt dan ook verwijderd.",
                    "last_room_save": "Sla je dit op, dan wordt ook {what} verwijderd, want dit is de laatste ruimte eraan.",
                    "removed": "{what} is verwijderd."},
           "plug": {
                    "off": "De pomp van deze verdeler gaat binnen een half uur uit, en dan blijft de vloer koud. Wil je dat de vloer warm wordt, haal dan de slimme plug tussen de pomp en het stopcontact weg. Had de pomp een eigen pompschakelaar, sluit de pomp daar dan weer op aan.",
                    "on": "De Hub regelt de pomp van deze verdeler niet meer: die pomp gaat binnen een half uur aan en blijft aan. Je hoeft niets te doen."},
           "restore": {
                    "removed": "{what} wordt verwijderd als je deze back-up terugzet."},
           "plug_before": {
                    "off": "De pomp van deze verdeler gaat daarna binnen een half uur uit, en dan blijft de vloer koud.",
                    "on": "De Hub regelt de pomp van deze verdeler dan niet meer: die pomp gaat binnen een half uur aan en blijft aan.",
                    "radiators_off": "De pomp van deze radiatoren gaat daarna binnen een half uur uit, en dan blijven deze radiatoren koud.",
                    "radiators_on": "De Hub regelt de pomp van deze radiatoren dan niet meer: die pomp gaat binnen een half uur aan en blijft aan."},
           "radiator_plug": {
                    "off": "De pomp van deze radiatoren gaat binnen een half uur uit, en dan blijven deze radiatoren koud. Wil je dat de radiatoren warm worden, haal dan de slimme plug tussen de pomp en het stopcontact weg.",
                    "on": "De Hub regelt de pomp van deze radiatoren niet meer: die pomp gaat binnen een half uur aan en blijft aan. Je hoeft niets te doen."}}}
# V13 (the director's finding): before a room that is not the last one leaves its manifold, the Hub's sentence (floor.js, its Dutch in
# ui-messages-manifold.js), with the name between quotes (Z5).
LEAVES = {"en": "When you save, this room leaves {what}.", "nl": "Bij het opslaan gaat deze ruimte van {what} af."}
# Z5: a name that starts with the word itself (the Hub's own name "Verdeler 2", "Manifold") is not preceded by it.
_OWN = ("verdeler", "manifold")
_AND = {"en": " and ", "nl": " en "}


def supported(hub):
    """True on a Hub that names the feature in the room plan Home Assistant last read."""
    from .e32_house import plan_features
    return hub is not None and FEATURE in plan_features(hub)


def _hub(hass, entry):
    from .const import DOMAIN
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    return state.get("heating_hub") if isinstance(state, dict) else None


def _link(hass, entry):
    from .e32_shelly import shelly_link
    link = shelly_link(hass, entry)
    if link is None:
        raise SettingsError("connect_e32")
    return link


def refused(code, document=None, hub=None):
    """The SettingsError of a code of the Hub: its own sentence (``mf_<code>``), the general one for a code this release does
    not know (the code goes to the log), and a screen to read again for a change made meanwhile. Ronde 8 (S2): the refusal
    ``manifold_would_go`` carries what would go (``would_go``, would_go_view) for the screen's one question."""
    if code in CODES:
        err = SettingsError("mf_" + code)
    else:
        err = SettingsError("mf_refused", error=code if type(code) is str and _CODE.fullmatch(code) else "unknown")
    err.reread = code in STALE
    if code == ASK and (view := would_go_view(document, hub)) is not None:
        err.would_go = view
    return err


def plan_refusal(err, hub):
    """Ronde 8: a plan write the Hub refused for a circuit (one it would remove unnamed, or a name with an old version) in the
    words of the manifolds, with the question's facts; None for any other failure of the plan write."""
    code = (getattr(err, "translation_placeholders", None) or {}).get("error")
    if getattr(err, "translation_key", None) != "room_plan_rejected" or code not in (ASK, "manifolds_changed"):
        return None
    return refused(code, getattr(err, "would_go", None), hub)


def would_go_view(document, hub):
    """The Hub's refusal of X2 as the screens ask from it: its version, and per circuit its number, kind, own name (else its place
    among the floor circuits, ``index``: the screen says the Hub's "Manifold 2"), the names of the rooms that go and what its plug
    does afterwards (V13: not its parts). None when the answer is not of that shape: then the refusal's sentence alone."""
    if (type(document) is not dict or type(document.get("version")) is not str or type(document.get("manifolds")) is not list
            or not document["manifolds"]):
        return None
    from .floor_circuits import circuits_of, known_record
    rooms = _room_names(hub, _plan(hub))
    floors = [c["id"] for c in circuits_of(known_record(hub)) if c.get("kind") == "floor"]
    out = []
    for m in document["manifolds"]:
        if type(m) is not dict or type(m.get("id")) is not str or _ID.fullmatch(m["id"]) is None:
            return None
        item = {"id": m["id"], "kind": "radiators" if m.get("kind") == "radiators" else "floor",
                "rooms": [rooms.get(r, r) for r in m.get("rooms") or [] if type(r) is str]}
        if _named(m.get("name")):
            item["name"] = _named(m["name"])
        elif item["kind"] == "floor":
            item["index"] = floors.index(m["id"]) if m["id"] in floors else 0
        if m.get("plug") in ("off", "on"):
            item["plug"] = m["plug"]
        out.append(item)
    return {"version": document["version"], "manifolds": out}


def _first_up(text):
    return text[:1].upper() + text[1:]


def what(item, lang):
    """Z5: a circuit in a sentence: "manifold 'Beneden'", "'Verdeler 2'", "radiator group 'Boven'", "the radiator group"."""
    from .floor_circuits import WORDS as FLOOR
    words, name = REMOVAL[lang]["what"], _named(item.get("name"))
    if item.get("kind") == "radiators":
        return words["radiators"].format(name=name) if name else words["radiators_unnamed"]
    if name is None:
        place = item.get("index") if type(item.get("index")) is int else 0
        name = FLOOR[lang]["manifold"] if place <= 0 else FLOOR[lang]["manifold_n"].format(n=place + 1)
    return words["manifold_own" if name.split(" ")[0].casefold() in _OWN else "manifold"].format(name=name)


def joined(names, lang):
    """The rooms in a sentence: "'Woonkamer'", "'Hal' and 'Keuken'", "'A', 'B' and 'C'"."""
    quoted = [f"'{name}'" for name in names]
    return quoted[0] if len(quoted) == 1 else ", ".join(quoted[:-1]) + _AND[lang] + quoted[-1] if quoted else ""


def own_leaving(hub, record, room_id, lang):
    """G9: the sentence Home Assistant says itself before a room leaves its manifold, from the last record read. A Hub with the rule
    (ronde 8): a room that is not the last one: the Hub's sentence with the name between quotes (V13); the last one: nothing (the
    Hub asks itself, V10). A Hub of 1.4.12: its own words (floor_circuits.leaving)."""
    from . import floor_circuits as floors
    if not supported(hub):
        return floors.leaving(record, room_id, lang)
    circuit = floors.room_manifold(record, room_id)
    if circuit is None or len(circuit.get("rooms") or []) <= 1:
        return ""
    ids = [c["id"] for c in floors.circuits_of(record) if c.get("kind") == "floor"]
    return LEAVES[lang].format(what=what({"kind": "floor", "name": circuit.get("name"), "index": ids.index(circuit["id"])}, lang))


def _pump_before(item, lang):
    """The slot (V2), V13: in one short sentence what the pump of this manifold or of these radiators does; only for a pump whose
    plug the Hub switched (the full sentence comes after the removal, removed_now)."""
    if item.get("plug") not in ("off", "on"):
        return []
    return [REMOVAL[lang]["plug_before"][("radiators_" if item.get("kind") == "radiators" else "") + item["plug"]]]


def would_go_lines(item, rooms, lang):
    """Z1 to Z4: the question about one circuit, then its rooms that leave it and what its pump does (V13: no sentence of the parts).
    V16 (1): "Remove X?" without "too"; the rooms first, "leaves" or (more rooms) "leave"."""
    words, radiators = REMOVAL[lang]["would_go"], item.get("kind") == "radiators"
    key = ("radiators" if radiators else "manifold") + ("_many" if len(rooms) > 1 else "")
    return [_first_up(words["question"].format(what=what(item, lang))), words[key].format(rooms=joined(rooms, lang))] + _pump_before(item, lang)


def removed_now(item, lang):
    """The slot (V2, V8): the message after a removal: the circuit is removed, and the full sentence of what its plug does now
    and what to do with it (a radiator group's own sentence); no plug the Hub switched: no such sentence."""
    words = REMOVAL[lang]
    lines = [_first_up(words["would_go"]["removed"].format(what=what(item, lang)))]
    plug = words["radiator_plug" if item.get("kind") == "radiators" else "plug"]
    if item.get("plug") in plug:
        lines.append(plug[item["plug"]])
    return lines


def removed_text(view, lang):
    """The slot (V2): Configure's message after a save that removed the circuits of the Hub's question: one paragraph each."""
    return "\n\n".join(" ".join(removed_now(m, lang)) for m in view["manifolds"])


def would_go_text(view, lang):
    """S3: the whole question of a refusal in one text (Configure's sentence). One circuit: one paragraph. V16 (2): more: one title
    ("Remove X and Y?"; a third joins the first with a comma), then per circuit a paragraph that starts with its rooms and names it,
    with its pump; never a second title."""
    circuits = view["manifolds"]
    if len(circuits) == 1:
        return " ".join(would_go_lines(circuits[0], circuits[0]["rooms"], lang))
    words = REMOVAL[lang]["would_go"]
    title = _first_up(words["two_question"].format(what=", ".join(what(m, lang) for m in circuits[:-1]), what2=what(circuits[-1], lang)))
    return "\n\n".join([title] + [" ".join([words["two_room_many" if len(m["rooms"]) > 1 else "two_room"].format(
        rooms=joined(m["rooms"], lang), what=what(m, lang))] + _pump_before(m, lang)) for m in circuits])


def removed_lines(circuits, lang):
    """X6: the backup's check, a circuit the restore removes: "Verdeler 'Beneden' wordt verwijderd als je deze back-up terugzet."."""
    return [_first_up(REMOVAL[lang]["restore"]["removed"].format(what=what(c, lang))) for c in circuits if type(c) is dict]


def gone_of(values):
    """S1, S2: the manifolds the screen said it removes, with the version it read then ({"version", "ids"}), or None."""
    named = values.get("manifolds_gone") if type(values) is dict else None
    if named is None:
        return None
    if (type(named) is not dict or set(named) != {"version", "ids"} or type(named["version"]) is not str
            or not 0 < len(named["version"]) <= 32 or type(named["ids"]) is not list or not 0 < len(named["ids"]) <= 2
            or any(type(i) is not str or _ID.fullmatch(i) is None for i in named["ids"])):
        raise refused("invalid_request")
    return {"version": named["version"], "ids": list(dict.fromkeys(named["ids"]))}


def _failure(err, write=False):
    """A failed request as the panel says it: a refusal in the Hub's words, else the link's own key (settings._failure)."""
    from .controller_link import HeatingPlanRejected
    from .e32_shelly import shelly_error
    if isinstance(err, HeatingPlanRejected):
        return refused(err.error)
    if str(err) == "controller_update_required":
        return SettingsError("mf_update_required")
    return shelly_error(err)


async def read_all(link, record=True, status=True):
    """(record, answer, status) of one sign-in: the record and the Hub's answer of the same version (read again when a write
    came in between, at most three times, as the Hub's page does), and the parts' status (None when it cannot be read).
    Ronde 4 (V14): only what a screen needs: ``record`` False reads the answer alone (the room's choice: one request),
    ``status`` False leaves the parts' status out (the list)."""
    async def call(client):
        shelly = answer = None
        for _ in range(3):
            shelly = await client.async_shelly() if record else None
            answer = await client.async_manifolds()
            if not record or (type(shelly) is dict and type(answer) is dict and shelly.get("version") == answer.get("version")):
                break
        found = None
        if status:
            try:
                found = await client.async_shelly_status()
            except Exception:  # noqa: BLE001 - the parts' words only; the form stands without them
                found = None
        return shelly, answer, found
    from .controller_link import ControllerLinkError
    from .floor_circuits import remember_record
    try:
        shelly, answer, found = await link.plan.async_call(call)
    except ControllerLinkError as err:
        raise _failure(err) from None
    if (record and type(shelly) is not dict) or type(answer) is not dict or type(answer.get("manifolds")) is not list \
            or type(answer.get("version")) is not str:
        raise SettingsError("mf_unreadable")
    if record:
        remember_record(link.hub, shelly)
    return shelly, answer, found if type(found) is dict else None


# -- what the screens show --------------------------------------------------------------------------------------------

def _room_names(hub, plan):
    rooms = {}
    for room in (plan or {}).get("rooms") or []:
        if type(room) is dict and type(room.get("id")) is str:
            name = room.get("name")
            rooms[room["id"]] = name.strip() if type(name) is str and name.strip() else room["id"]
    for room_id, item in (getattr(hub, "rooms", None) or {}).items():
        if room_id not in rooms and type(item) is dict and type(item.get("name")) is str and item["name"].strip():
            rooms[room_id] = item["name"].strip()
    return rooms


def _plan(hub):
    plan = getattr(getattr(hub, "plan", None), "plan", None)
    return plan if type(plan) is dict else {}


def _named(value):
    return value.strip() if type(value) is str and value.strip() else None


def _devices(record, status):
    """The names of the parts, from the record and the status: {"gateways": {n: {label, display, valves: {id: name}}},
    "pills": {n: {label, display}}, "plugs": {n: {label, display}}} (None: the panel says the Hub's word)."""
    shown = {d.get("n"): d.get("display") for d in (status or {}).get("devices") or [] if type(d) is dict}
    out = {"gateways": {}, "pills": {}, "plugs": {}}
    for d in (record or {}).get("devices") or []:
        if type(d) is not dict or type(d.get("n")) is not int:
            continue
        item = {"label": _named(d.get("label")), "display": _named(shown.get(d["n"]))}
        if d.get("kind") == "gateway":
            item["valves"] = {str(v["id"]): _named(v.get("name")) for v in d.get("valves") or [] if type(v) is dict and type(v.get("id")) is int}
            out["gateways"][str(d["n"])] = item
        elif d.get("kind") == "probes":
            out["pills"][str(d["n"])] = item
        elif d.get("kind") == "switch":
            out["plugs"][str(d["n"])] = item
    return out


def _now(status):
    """What each part reports now, as the Hub's page reads /status/shelly (floor-manifold.js valveNow, probeNow, plugNow): the
    facts only, the panel words them."""
    out = {"valves": {}, "probes": {}, "plugs": {}, "devices": {}}
    for d in (status or {}).get("devices") or []:
        if type(d) is not dict or type(d.get("n")) is not int:
            continue
        n = str(d["n"])
        out["devices"][n] = {"health": d.get("health"), "unreachable_since_s": d.get("unreachable_since_s"),
                             "last_answer_s": d.get("last_answer_s")}
        for v in d.get("valves") or []:
            if type(v) is dict and type(v.get("id")) is int:
                out["valves"][f"g{n}:{v['id']}"] = {"health": v.get("health"), "pos": v.get("pos"), "age_s": v.get("age_s")}
        for p in d.get("probes") or []:
            if type(p) is dict and type(p.get("c")) is int:
                out["probes"][f"{n}:{p['c']}"] = {"health": p.get("health"), "t_c": p.get("t_c")}
        if type(d.get("switch")) is dict:
            out["plugs"][n] = {"health": d.get("health"), "output": d["switch"].get("output"),
                               "unreachable_since_s": d.get("unreachable_since_s")}
        elif d.get("kind") == "switch" or "unreachable_since_s" in d:
            out["plugs"].setdefault(n, {"health": d.get("health"), "output": None, "unreachable_since_s": d.get("unreachable_since_s")})
    return out


def _circuit(record, circuit_id):
    from .floor_circuits import circuits_of
    return next((c for c in circuits_of(record) if c["id"] == circuit_id), None)


def _radiator_groups(record):
    """The radiator groups with their own pump (decision 7: not a manifold; their three fields stay)."""
    from .e32_shelly import pump_settings
    from .floor_circuits import circuits_of
    return [(c, pump_settings(record, c["id"])) for c in circuits_of(record)
            if c.get("kind") == "radiators" and pump_settings(record, c["id"]) is not None]


def _entry(item, record, rooms):
    """One manifold of the answer, with the names the panel shows and what the record says beside it."""
    c = _circuit(record, item.get("id")) or {}
    pump = c.get("pump") if type(c.get("pump")) is dict else {}
    out = {k: item[k] for k in ("id", "name", "rooms", "in_use", "smart", "valve", "probe", "plug", "max_c", "learn",
                               "valves", "probes", "plugs", "switch_on", "learn_switch", "on_save", "on_remove") if k in item}
    out["room_names"] = {r: rooms.get(r, r) for r in item.get("rooms") or [] if type(r) is str}
    # What the Hub's page says from the record (floor.js): whether it switches the pump, whether its plug's "off" stays off,
    # the hard limit, and the earlier answer of a circuit from before.
    out["switched"] = c.get("in_use") is not False and pump.get("control") is True
    out["rest_off"] = pump.get("rest") == "off"
    out["hard_limit"] = c.get("hard_limit") is True
    if not item.get("smart"):
        limited = c.get("limited_by")
        out["earlier"] = "manifold" if limited == "manifold" else "nothing" if limited == "nothing" else None if limited else "none"
    return out


def _index(answer):
    return [m for m in answer.get("manifolds") or [] if type(m) is dict and type(m.get("id")) is str]


async def read_list(hass, entry):
    """The list: the manifolds, "Add manifold" (or why not) and a radiator group's three fields (decision 7)."""
    hub = _hub(hass, entry)
    if not supported(hub):
        raise SettingsError("mf_update_required")
    record, answer, _status = await read_all(_link(hass, entry), status=False)
    rooms = _room_names(hub, _plan(hub))
    model = {"screen": "manifolds", "radiators": []}
    groups = {g["id"]: g for g in answer.get("groups") or [] if type(g) is dict and type(g.get("id")) is str}
    for circuit, settings in _radiator_groups(record):
        item = {"id": circuit["id"], "name": _named(circuit.get("name")),
                "rooms": [rooms.get(r, r) for r in circuit.get("rooms") or [] if type(r) is str]}
        # V17 (X5): a group the Hub may remove (no room of the plan on it) is said on the list, with what its plug does
        group = groups.get(circuit["id"]) or {}
        if group.get("removable") is True:
            item["removable"] = True
            if type(group.get("plug")) is str:
                item["plug"] = group["plug"]
        model["radiators"].append(item)
        for key in RADIATOR_KEYS:
            model[f"{key}:{circuit['id']}"] = settings[key]
    model["live"] = {"version": answer.get("version"), "add": answer.get("add") or {},
                     "manifolds": [_entry(m, record, rooms) for m in _index(answer)],
                     "free_rooms": [{"id": r, "name": rooms.get(r, r)} for r in answer.get("free_rooms") or [] if type(r) is str]}
    return model


async def read_form(hass, entry, manifold_id):
    """The form of one manifold (``new``: a new one), everything of the Hub under ``live`` (outside the token: H5)."""
    from .e32_flow import temperature_unit  # noqa: F401  (the unit is always °C here: the Hub's manifold speaks °C)
    from . import valve_learn as vl
    hub = _hub(hass, entry)
    if not supported(hub):
        raise SettingsError("mf_update_required")
    record, answer, status = await read_all(_link(hass, entry))
    plan, items = _plan(hub), _index(answer)
    rooms = _room_names(hub, plan)
    live = {"version": answer.get("version"), "new": answer.get("new") or {}, "add": answer.get("add") or {},
            # V10: the rooms of every manifold as the Hub's answer gives them; the request carries them as they are (only this screen's
            # choice changes them), never filtered with a reading of the plan
            "manifolds": [{"id": m["id"], "rooms": [r for r in m.get("rooms") or [] if type(r) is str], "name": m.get("name")} for m in items],
            "plan_max": plan.get("maximum_flow_c") if type(plan.get("maximum_flow_c")) is int else None,
            "free_rooms": [{"id": r, "name": rooms.get(r, r)} for r in answer.get("free_rooms") or [] if type(r) is str],
            "devices": _devices(record, status), "now": _now(status), "status_read": status is not None}
    if manifold_id == NEW:
        live["manifold"] = None
    else:
        found = next((m for m in items if m["id"] == manifold_id), None)
        if found is None:
            raise SettingsError("mf_unknown_manifold")
        live["manifold"] = _entry(found, record, rooms)
        circuit = _circuit(record, manifold_id)
        doc = (getattr(hub, "circuits", None) or {}).get(manifold_id)
        live["learn_lines"] = vl.lines(circuit, doc) if circuit is not None else []
    return {"screen": "manifold", "id": "" if manifold_id == NEW else manifold_id, "live": live}


# -- the one write ----------------------------------------------------------------------------------------------------

def request_of(values):
    """The request the panel built ({"version", "manifolds": [...]}, ronde 8: with ``gone``, the manifolds it removes, and ``from``,
    the place it showed for each room it moves), checked for its shape only (the Hub checks the rest). V10: the panel builds none
    without the Hub's answer read (no version): then nothing is written, it is said and the screen read again."""
    sent = values.get("request") if type(values) is dict else None
    if sent is None or (type(sent) is dict and sent.get("version") == ""):
        failed = SettingsError("mf_unreadable")
        failed.reread = True
        raise failed
    if (type(sent) is not dict or not {"version", "manifolds"} <= set(sent) <= {"version", "manifolds", "gone", "from"}
            or type(sent["version"]) is not str or type(sent["manifolds"]) is not list
            or ("gone" in sent and (type(sent["gone"]) is not list or any(type(i) is not str for i in sent["gone"])))
            or ("from" in sent and type(sent["from"]) is not dict)):
        raise refused("invalid_request")
    return sent


def landed(sent, after):
    """True when the Hub's answer after a write shows the change: a new version, every manifold named with its rooms (and its
    form, switch on and valve switch as asked), the ones left out gone. Used only when the write got no answer (H5)."""
    if type(after) is not dict or after.get("version") == sent.get("version"):
        return False
    now = {m["id"]: m for m in _index(after)}
    named = {e.get("id") for e in sent["manifolds"] if type(e) is dict and e.get("id")}
    new = [m for i, m in now.items() if i not in named]
    for e in sent["manifolds"]:
        if type(e) is not dict:
            return False
        m = now.get(e.get("id")) if e.get("id") else (new.pop(0) if new else None)
        rooms = e.get("rooms") or []
        if m is None:
            if e.get("id") and not rooms:
                continue  # its last room left: the Hub removed it, as meant (ronde 4, V12)
            return False
        # the rooms the request names, no more and no less (one that had to go off is gone): the request carries the Hub's rooms
        # as they were, changed only by this screen's choice (V10)
        if set(rooms) != set(m.get("rooms") or []):
            return False
        form = e.get("form")
        if type(form) is dict:
            name = form.get("name").strip() if type(form.get("name")) is str else ""
            if (name and m.get("name") != name) or m.get("valve") != (form.get("valve") or None) \
                    or m.get("probe") != (form.get("probe") or None) or m.get("plug") != (form.get("plug") or None) \
                    or m.get("max_c") != form.get("max_c"):
                return False
        if e.get("switch_on") is True and m.get("in_use") is not True:
            return False
        if type(e.get("learn")) is bool and m.get("learn") is not e["learn"]:
            return False
    return not new


async def write(link, sent):
    """POST the one request; the Hub's answer after the save. No answer: read again and say whether the change is on the Hub."""
    from .controller_link import ControllerLinkError, HeatingPlanRejected
    from .room_plan import WriteSuperseded
    posted = {"sent": False}

    async def call(client):
        posted["sent"] = True
        return await client.async_manifolds(sent)
    try:
        answer = await link.plan.async_call(call, write=True, key=("manifolds",))
    except WriteSuperseded:
        raise SettingsError("mf_superseded") from None
    except HeatingPlanRejected as err:
        raise refused(err.error, err.document, link.hub) from None
    except ControllerLinkError as err:
        if not posted["sent"] or str(err) not in ("controller_unreachable", "controller_response_invalid", "controller_response_too_large"):
            raise _failure(err, write=True) from None
        try:  # sent, no answer: what does the Hub show now?
            _record, after, _status = await read_all(link)
        except (SettingsError, HomeAssistantError):
            raise SettingsError("mf_no_answer_unknown") from None
        if not landed(sent, after):
            raise SettingsError("mf_no_answer_not_saved") from None
        return after
    if type(answer) is not dict or type(answer.get("version")) is not str:
        raise SettingsError("mf_no_answer_unknown")
    return answer


async def save_form(hass, entry, values):
    """A save of the form, "switch on", the valve switch or "Remove manifold": the request the panel built, sent as it is. Ronde 8
    (S2): "Yes" to the Hub's question sends the same request again, naming them (``manifolds_gone``) with the refusal's version."""
    if not supported(_hub(hass, entry)):
        raise SettingsError("mf_update_required")
    sent, named = request_of(values), gone_of(values)
    if named is not None:
        sent = {**sent, "version": named["version"], "gone": list(dict.fromkeys([*(sent.get("gone") or []), *named["ids"]]))}
    return await write(_link(hass, entry), sent)


async def save_list(hass, entry, values):
    """The list saves only a radiator group's three fields (decision 7), through the record as in 1.4.12."""
    from .settings_heating import _circuit_failure
    from .e32_shelly import pump_changes
    hub = _hub(hass, entry)
    if not supported(hub):
        raise SettingsError("mf_update_required")
    link = _link(hass, entry)
    try:
        record = await link.async_record()
    except HomeAssistantError as err:
        raise _circuit_failure(err, write=True) from None
    writes = []
    for circuit, current in _radiator_groups(record):
        cid = circuit["id"]
        changes, errors, _wanted = pump_changes(current, *(values.get(f"{k}:{cid}", current[k]) for k in RADIATOR_KEYS))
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


# -- the room's "Which manifold?" (H3) --------------------------------------------------------------------------------

def room_choice(answer, record, room_id, hub):
    """What the room screen shows of its manifold on a Hub with the feature: the manifolds (id, name, the other rooms on it,
    what its plug does when it is removed) and the one the room is on now ('' none). None while it cannot be read."""
    if type(answer) is not dict:
        return None
    rooms = _room_names(hub, _plan(hub))
    items = _index(answer)
    current = next((m["id"] for m in items if room_id and room_id in (m.get("rooms") or [])), "")
    return {"version": answer.get("version"), "current": current,
            "list": [{"id": m["id"], "name": m.get("name"), "rooms": [r for r in m.get("rooms") or [] if type(r) is str],
                      "room_names": {r: rooms.get(r, r) for r in m.get("rooms") or [] if type(r) is str},
                      "in_use": m.get("in_use") is True, "plug": (m.get("on_remove") or {}).get("plug")} for m in items]}


async def read_room_choice(hass, entry, hub, room_id):
    """room_choice from one read of the Hub (None on a Hub without the feature, or when it cannot be read now)."""
    if not supported(hub):
        return None
    try:
        _record, answer, _status = await read_all(_link(hass, entry), record=False, status=False)
    except (SettingsError, HomeAssistantError):
        return {"unreadable": True}
    return room_choice(answer, None, room_id, hub)


async def save_room_choice(hass, entry, room_id, target, shown=None, gone=None):
    """After the room's plan write (the Hub may have taken rooms off a manifold then): the Hub's answer as it is now, this
    room on ``target`` ('' none) and every other room as the answer gives it (V10: never filtered with a reading of the plan), one
    write with the version read (floor.js save). Without the answer read nothing is written (the read's error). V14: the answer
    alone, one request. Ronde 8: ``shown`` is the place the screen showed ('' none; X7: the Hub moves the room only from there;
    None: not told, nothing named); ``gone`` the manifolds the screen said it removes ({version, ids}: S1, or "Yes" to the Hub's
    question): named with the version the screen read, the ones the plan write removed already left out."""
    link = _link(hass, entry)
    _record, answer, _status = await read_all(link, record=False, status=False)
    present = {m.get("id") for m in [*_index(answer), *(answer.get("groups") or [])] if type(m) is dict}
    named = [i for i in (gone or {}).get("ids") or [] if i in present]
    entries, changed = [], False
    for m in _index(answer):
        rooms = [r for r in m.get("rooms") or [] if type(r) is str]
        if room_id in rooms and m["id"] != target:
            rooms.remove(room_id)
            changed = True
        elif m["id"] == target and room_id not in rooms:
            rooms.append(room_id)
            changed = True
        entries.append({"id": m["id"], "rooms": rooms})
    if target and not any(e["id"] == target for e in entries):
        raise refused("unknown_manifold")
    if changed:
        sent = {"version": gone["version"] if named else answer["version"], "manifolds": entries}
        if named:
            sent["gone"] = named
        if shown is not None:
            sent["from"] = {room_id: shown or None}
        await write(link, sent)
