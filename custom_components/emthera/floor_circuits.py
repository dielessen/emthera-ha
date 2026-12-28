"""FLOOR-2A (F-2a): what Home Assistant says about a floor circuit, true for the Hub as it is now.

Per circuit of the Shelly record (``GET /config/shelly``), from the record itself (no capability flag):

- a **Smart manifold**: ``kind`` "floor" and ``limited_by`` "hub" (the Hub's room form made it);
- **not yet mounted**: ``in_use`` false (the Hub does nothing with its valve, probe and plug);
- every other circuit (a floor circuit of before, a radiator group with a pump) is an **old circuit**: today's words
  and fields. A record of the old gateway (1.4.6) has none of these members, so it is all old circuits.

The words are the Hub's own (data/html/floor.js, shelly.js and their catalogues ui-messages*.js); test_floor_2a.py
reads them there, so a sentence or a pointer to a place cannot drift from the Hub's pages. Nothing here writes.
"""
from __future__ import annotations

import re

# The members only the Hub's room form (FLOOR-1) gave a circuit (src/control/ShellyConfig.h: "name" and "in_use" are
# FLOOR-1; "manifold", "limited_by", "hard_limit", "limiter" and "pump.rest" are MANIFOLD-1/2/3, Hub software from before
# the room form, whose pages still have the old place). A record without them is a record of before.
F1_MEMBERS = ("name", "in_use")
# The last firmware of the old gateway with the page Home → Heating settings (the place F-1 removed).
OLD_PLACE_UNTIL = (1, 4, 6)
# 1.4.13 (ronde 4, V13; ronde 5, V17): the Hub's software that sets a manifold at Settings → Heating and boiler → Manifold (1.4.12, its
# menu equal to Home Assistant's); a Hub 1.4.9 to 1.4.11 sets it at the room, under Heating type (WORDS "room_place", as its pages and
# Home Assistant 1.4.11 said it: the tags hub-v1.4.9 to hub-v1.4.11); for a Hub from before 1.4.9 Home Assistant knows no place and
# names none (WORDS "no_place"). No text names a place that Hub does not have.
AT_MANIFOLD_FROM = (1, 4, 12)
AT_ROOM_FROM = (1, 4, 9)
_VERSION = re.compile(r"v(\d+)\.(\d+)\.(\d+)-(e32v2|hub)(?:-.*)?")
# G7: ONE table of the Hub's refusal codes a user of Home Assistant can meet: code -> {where it is met: the error key of the
# Hub's own sentence}. "plan": a room's save (the room form, Configure and the panel); "valves": a room's radiator valves;
# "pump": a circuit's pump settings; "devices": a write of the Shelly devices; "in_manifold": the same code for a plug or
# probe that a manifold holds (said from the record before the write, the old key otherwise). The screens read their
# own column through ``refusals``; none keeps a copy.
REFUSALS = {
    "manifold_above_limit": {"pump": "heating_manifold_above_limit"},
    "manifold_pump_not_switched": {"pump": "heating_pump_not_switched"},
    "manifold_not_stored": {"plan": "e32_manifold_not_stored"},
    "record_too_large": {"plan": "e32_manifold_no_room", "devices": "shelly_record_too_large"},
    "valve_is_manifold_valve": {"valves": "e32_valve_is_manifold_valve"},
    "manifold_valve_in_room": {"valves": "e32_manifold_valve_in_room"},
    # 1.4.13 (a Shelly BLU TRV paired straight with the Hub): never a floor loop valve, never a manifold's valve.
    "direct_valve_no_loop": {"valves": "e32_direct_valve_no_loop"},
    "manifold_valve_via_gateway": {"valves": "e32_manifold_valve_via_gateway", "devices": "manifold_valve_via_gateway"},
    "keep_open_via_gateway": {"valves": "e32_keep_open_via_gateway"},
    "invalid_valve_label": {"valves": "e32_valve_label_invalid"},
    "unknown_manifold_valve": {"valves": "e32_valve_is_manifold_valve", "devices": "manifold_valve_taken"},
    "unknown_pump_device": {"devices": "shelly_pump_in_use", "in_manifold": "shelly_pump_in_manifold"},
    "unknown_circuit_probe": {"devices": "shelly_probe_in_use", "in_manifold": "shelly_probe_in_manifold"},
}


def refusals(where):
    """{code: error key} of the Hub's refusals met at ``where`` (see REFUSALS)."""
    return {code: keys[where] for code, keys in REFUSALS.items() if where in keys}


def lang_of(hass):
    value = str(getattr(getattr(hass, "config", None), "language", "en") or "en")[:2]
    return value if value in WORDS else "en"


def circuits_of(record):
    circuits = record.get("circuits") if type(record) is dict else None
    return [c for c in circuits if type(c) is dict and type(c.get("id")) is str] if type(circuits) is list else []


def kind(circuit):
    """"slim", "not_mounted" or "old" (see the module's text)."""
    if circuit.get("in_use") is False:
        return "not_mounted"
    return "slim" if circuit.get("kind") == "floor" and circuit.get("limited_by") == "hub" else "old"


def named(circuit):
    return type(circuit.get("name")) is str and circuit["name"].strip() != ""


def is_manifold(circuit):
    """A circuit Home Assistant words as a manifold: Smart, not yet mounted, or named on the Hub."""
    return kind(circuit) != "old" or named(circuit)


def hub_record(record):
    """True for a record the Hub's room form has touched (a circuit with a ``name`` or ``in_use``)."""
    return any(any(m in c for m in F1_MEMBERS) for c in circuits_of(record))


def is_hard(record, circuit_id):
    """True when the stored record says this circuit's limit is hard (``hard_limit``): only then the Hub's hold-off
    applies (CircuitControl hardHoldOff); the record is what the integration keeps of it (the circuit document's
    ``mix.hard`` is not kept, and exists only with a manifold valve). Not read yet: not hard (rule 7, said as before)."""
    return any(c.get("id") == circuit_id and c.get("hard_limit") is True for c in circuits_of(record))


def new_place(version, record=None):
    """True when the floor is set on the Hub's own place (1.4.13, H7: Settings → Heating and boiler → Manifold, the same place in
    Home Assistant's panel; the place "at the room" of before 1.4.12 is gone), False on the old gateway
    up to 1.4.6 (Home → Heating settings). A version above 1.4.6 decides; else the record does (G13: a
    record of before keeps today's words)."""
    found = _VERSION.fullmatch(version) if type(version) is str else None
    if found is not None:
        return (found.group(4) == "hub" or tuple(int(x) for x in found.groups()[:3]) > OLD_PLACE_UNTIL
                or hub_record(record))
    return hub_record(record)


# The Hub's own words (floor.js, shelly.js; the Dutch from ui-messages*.js), word for word: test_floor_2a.py checks each. "leaves",
# "leaves_removed": the words of a Hub of 1.4.12 (a newer Hub asks itself, ronde 8), with "verwijderd" (the slot, V10, Z2).
WORDS = {
    "en": {"manifold": "Manifold", "manifold_n": "Manifold {n}", "place": "Settings → Heating and boiler → Manifold",
           "room_place": "Rooms → the room → Heating type", "no_place": "the Hub's own pages",
           "not_mounted": "not yet mounted", "in_use": "in use", "smart": "Smart",
           "leaves": "When you save, this room leaves manifold {name}.",
           "leaves_removed": "When you save, this room leaves manifold {name}, and the manifold is removed: no other "
                             "room uses it.",
           "plug_off": "Within half an hour the pump of this manifold goes off and the floor stays cold. For a warm floor, take away the smart plug between the pump and the socket. If the pump had its own pump switch, connect the pump to it again.",
           "plug_on": "The Hub no longer controls the pump of this manifold, but you need not do anything. That pump goes on within half an hour and stays on.",
           "manifold_line": "Manifold {name}: {facts}",
           "set_at": "A Smart manifold (valve, probe and plug) is set on the Hub: {place}.",
           "in_manifold": "In manifold {name}", "valve_of": "Valve of manifold {name}",
           "pump": "Pump of manifold {name}."},
    "nl": {"manifold": "Verdeler", "manifold_n": "Verdeler {n}", "place": "Instellingen → Verwarming en ketel → Verdeler",
           "room_place": "Ruimtes → de ruimte → Verwarmingstype", "no_place": "de eigen pagina's van de Hub",
           "not_mounted": "nog niet gemonteerd", "in_use": "in gebruik", "smart": "Slim",
           "leaves": "Bij het opslaan gaat deze ruimte van verdeler {name} af.",
           "leaves_removed": "Bij het opslaan gaat deze ruimte van verdeler {name} af, en de verdeler wordt "
                             "verwijderd: geen andere ruimte gebruikt hem.",
           "plug_off": "Binnen een half uur gaat de pomp van deze verdeler uit en blijft de vloer koud. Voor een warme vloer haal je de slimme plug tussen de pomp en het stopcontact weg. Had de pomp een eigen pompschakelaar, sluit de pomp daar dan weer op aan.",
           "plug_on": "De Hub regelt de pomp van deze verdeler niet meer, maar je hoeft niets te doen. Die pomp gaat binnen een half uur aan en blijft aan.",
           "manifold_line": "Verdeler {name}: {facts}",
           "set_at": "Een verdeler op Slim (kraan, sonde en plug) stel je op de Hub in: {place}.",
           "in_manifold": "In verdeler {name}", "valve_of": "Kraan van verdeler {name}",
           "pump": "Pomp van verdeler {name}."},
}


def labels(circuits, lang, old=None):
    """{circuit id: label} of the manifolds: its name, else the Hub's \"Manifold\" / \"Manifold 2\" by its place among
    the floor circuits (floor.js nameOf). ``old`` ({kind: word}) also labels the old circuits. No two labels alike."""
    words, floors = WORDS[lang], [c["id"] for c in circuits if c.get("kind") == "floor"]
    found = {}
    for circuit in circuits:
        if named(circuit):
            found[circuit["id"]] = circuit["name"]
        elif is_manifold(circuit):
            place = floors.index(circuit["id"]) if circuit["id"] in floors else 0
            found[circuit["id"]] = words["manifold"] if place <= 0 else words["manifold_n"].format(n=place + 1)
        elif old is not None:
            found[circuit["id"]] = old.get(circuit.get("kind"), circuit["id"])
    seen = {}
    for circuit_id in [c["id"] for c in circuits if c["id"] in found]:
        text = found[circuit_id]
        seen[text] = seen.get(text, 0) + 1
        if seen[text] > 1:
            found[circuit_id] = f"{text} ({seen[text]})"
    return found


def room_names(circuit, rooms):
    """The names of a circuit's rooms for a sentence (``rooms``: {room id: its E32 document}); an id with no name stays."""
    names = []
    for room_id in circuit.get("rooms") or []:
        item = rooms.get(room_id) if type(rooms.get(room_id)) is dict else {}
        name = item.get("name")
        names.append(name.strip() if type(name) is str and name.strip() else str(room_id))
    return ", ".join(names)


def state_word(circuit, lang):
    return WORDS[lang]["not_mounted" if circuit.get("in_use") is False else "in_use"]



def pump_not_switched(circuit):
    """Whether the Hub may not switch this circuit's pump (\"pump control\" off in the Shelly record)."""
    pump = circuit.get("pump") if type(circuit) is dict else None
    return type(pump) is dict and pump.get("control") is False


def pump_only_read(record, device):
    """Whether this plug is the pump of a mounted manifold the Hub does not switch. Not a manifold that is not yet
    mounted: the Hub keeps its pump control off until it is, and the screen says "not yet mounted" then."""
    return any(is_manifold(c) and c.get("in_use") is not False and pump_not_switched(c) and c["pump"].get("device") == device
               for c in circuits_of(record))


def not_switched(record, device, status=None):
    """Why the Hub does not switch this plug now: "unused" (no circuit has it), "not_mounted", "off" (pump control off),
    "idle" (pump control on, but the Hub does not drive the boiler now: CircuitControl's ``acting`` is plug, pump control
    and that); None: it switches it, or the Hub's status does not say."""
    mine = [c for c in circuits_of(record) if type(c.get("pump")) is dict and c["pump"].get("device") == device]
    if not mine:
        return "unused"
    mounted = [c for c in mine if c.get("in_use") is not False]
    if not mounted:
        return "not_mounted"
    if all(pump_not_switched(c) for c in mounted):
        return "off"
    said = status.get("circuits") if type(status) is dict else None
    acting = [c["pump"].get("acting") for c in (said if type(said) is list else [])
              if type(c) is dict and type(c.get("pump")) is dict and c["pump"].get("device") == device]
    return "idle" if acting and all(a is False for a in acting) else None


def _device_state(status, device):
    said = status if type(status) is dict else {}
    return next((d for d in said.get("devices") or [] if type(d) is dict and d.get("n") == device), {})


def by_hand(device, status):
    """{"mode": "on"|"off", "left_s"} while someone switched the plug by hand (on the Hub, or from Home Assistant: the pump's
    mode, e32_shelly), else None."""
    said = _device_state(status, device).get("switch")
    if type(said) is not dict or said.get("manual") not in ("on", "off"):
        return None
    left = said.get("manual_left_s")
    return {"mode": said["manual"], "left_s": left if type(left) in (int, float) else 0}


def switching(device, status):
    """What the Hub does now with a plug it may switch (``not_switched`` gives None), as its status says it: "on" it switches it;
    "unreachable" it would, but the plug does not answer (yet) as it should; "unread" its status does not say."""
    said = status if type(status) is dict else {}
    acting = any(type(c) is dict and type(c.get("pump")) is dict and c["pump"].get("device") == device
                 and c["pump"].get("acting") is True for c in said.get("circuits") or [])
    health = _device_state(status, device).get("health")
    if not acting or health is None:
        return "unread"
    return "on" if health == "ok" else "unreachable"


def holder(record, lang, *, pump=None, role=None, valve=None):
    """(label, mounted) of the manifold that holds a plug (device n), a probe role or a gateway valve (\"g<n>:<id>\"),
    or None: no manifold holds it (an old circuit keeps today's words)."""
    circuits = circuits_of(record)
    names = labels(circuits, lang)
    for c in circuits:
        if not is_manifold(c):
            continue
        p, probes, m = c.get("pump"), c.get("probes"), c.get("manifold")
        if ((pump is not None and type(p) is dict and p.get("device") == pump)
                or (role is not None and type(probes) is dict and role in (probes.get("supply"), probes.get("return")))
                or (valve is not None and type(m) is dict and m.get("valve") == valve)):
            return names[c["id"]], c.get("in_use") is not False
    return None


def kept_for(record, lang, **part):
    """G4 for a list line (Configure): what a plug (``pump=n``), probe role or valve (``valve="g<n>:<id>"``) is kept for,
    in the Hub's words, or "" when no manifold holds it (an old circuit keeps today's list)."""
    found = holder(record, lang, **part)
    if found is None:
        return ""
    words = WORDS[lang]
    name, mounted = found
    # A plug's line says whose pump it is, whatever the Hub does with it now (A-K1: the device screen says that).
    text = words["pump"] if "pump" in part else words["valve_of"] if "valve" in part else words["in_manifold"]
    text = text.format(name=name).rstrip(".")
    return text + ("" if mounted else " · " + words["not_mounted"])


def manifold_valves(record):
    """The gateway valves (\"g<n>:<id>\") the manifolds hold: never offered as a room's radiator valve (G8)."""
    return {c["manifold"]["valve"] for c in circuits_of(record)
            if type(c.get("manifold")) is dict and type(c["manifold"].get("valve")) is str}


def room_manifold(record, room_id):
    """The floor circuit the room is on, or None."""
    return next((c for c in circuits_of(record) if c.get("kind") == "floor" and room_id in (c.get("rooms") or [])), None)


def leaving_facts(record, room_id, lang):
    """G9: what the Hub does when this room changes from floor heating to radiators (HeatingController: it leaves the
    manifold; one without rooms is removed and its plug is let go): {name, removed, plug: "off"|"on"|None} or None."""
    circuit = room_manifold(record, room_id)
    if circuit is None:
        return None  # the Hub's room form takes the room off any floor circuit, one of before too (floor.js ofRoom)
    pump = circuit.get("pump") if type(circuit.get("pump")) is dict else {}
    removed = len(circuit.get("rooms") or []) <= 1
    switched = circuit.get("in_use") is not False and pump.get("control") is True
    name = labels(circuits_of(record), lang, {"floor": WORDS[lang]["manifold"]})[circuit["id"]]
    return {"name": name, "removed": removed,
            "plug": ("off" if pump.get("rest") == "off" else "on") if removed and switched else None}


def leaving(record, room_id, lang):
    """G9 in the Hub's sentences (floor.js leaving and f13Words), or \"\" for a room on no manifold."""
    facts = leaving_facts(record, room_id, lang)
    if facts is None:
        return ""
    words = WORDS[lang]
    text = words["leaves_removed" if facts["removed"] else "leaves"].format(name=facts["name"])
    return text + (" " + words["plug_" + facts["plug"]] if facts["plug"] else "")


def room_floor(record, room_id, lang):
    """G10: the room's manifold, read only ({name, kind, state}), or None (the panel then says where a Smart manifold
    is set)."""
    circuit = room_manifold(record, room_id)
    if circuit is None or not is_manifold(circuit):
        return None
    return {"name": labels(circuits_of(record), lang)[circuit["id"]], "kind": WORDS[lang]["smart"],
            "state": state_word(circuit, lang)}


def room_line(record, room_id, lang, version=None):
    """G10 as one sentence (the panel's line under Heating type, same words): the room's manifold read only, else where
    a Smart manifold is set (the place that Hub has, ``version``)."""
    words = WORDS[lang]
    shown = room_floor(record, room_id, lang)
    if shown is None:
        return words["set_at"].format(place=hub_place(version, lang))
    smart = kind(room_manifold(record, room_id)) != "old"
    return words["manifold_line"].format(name=shown["name"], facts=", ".join(
        ([shown["kind"]] if smart else []) + [shown["state"]]))


def remember_record(hub, record):
    """Keep the last Shelly record read on the hub (names, kinds and parts for every screen; nothing is written)."""
    if hub is not None and type(record) is dict and type(record.get("devices")) is list:
        before = getattr(hub, "shelly_record", None)
        hub.shelly_record = record
        if before != record and callable(getattr(hub, "notify", None)):
            hub.notify()


def known_record(hub):
    record = getattr(hub, "shelly_record", None)
    return record if type(record) is dict else None


def telemetry_kind(circuit):
    """The kind from a circuit document (fw/state/circuit): it carries ``limited_by`` and ``pump.rest`` (no name, no
    in_use: a manifold not yet mounted publishes no document)."""
    return "slim" if circuit.get("kind") == "floor" and circuit.get("limited_by") == "hub" else "old"


def hub_place(version, lang):
    """Where a manifold is set on a Hub of this ``version``: Settings → Heating and boiler → Manifold from 1.4.12 (and when the version
    is not known), Rooms → the room → Heating type from 1.4.9 to 1.4.11, and no place before 1.4.9 (Home Assistant does not know it):
    ronde 4 (V13), ronde 5 (V17)."""
    found = _VERSION.fullmatch(version) if type(version) is str else None
    if found is None:
        return WORDS[lang]["place"]
    number = tuple(int(x) for x in found.groups()[:3])
    return WORDS[lang]["place" if number >= AT_MANIFOLD_FROM else "room_place" if number >= AT_ROOM_FROM else "no_place"]


def place(version, record, lang, old):
    """Where the floor is set on the Hub, in its words (the place that Hub has); ``old`` (the words of before) on the old gateway."""
    return hub_place(version, lang) if new_place(version, record) else old


# What the pointer said before F-2a (the old gateway's pages), per language: the place, and the Home page's card.
OLD_WORDS = {"en": ("Home → Heating settings", "the Hub's Home page, Heating circuits"),
             "nl": ("Huis → Verwarming", "de Home-pagina van de Hub, Verwarmingscircuits")}


# S1: the sentences of a circuit from before, per language. On the old gateway they are the words of before (G13). On a Hub
# with the room form, the Hub has no place that CHANGES such a circuit (its room form only shows an old floor circuit and
# a radiator group's plug says it "keeps working", shelly.js), so the sentences say only what is true and name no place.
OLD_SENTENCES = {
    "en": {"on_hub": " (on the Hub: Home → Heating settings)",
           "circuits_set": "The circuits are set up on the Hub's page Home → Heating settings.",
           "same_switch": " The same switch as on the Hub's page Home → Heating settings.",
           "same_setting": " The same setting as on the Hub's Home page, Heating circuits."},
    "nl": {"on_hub": " (op de Hub: Huis → Verwarming)",
           "circuits_set": "De circuits stel je in op de pagina Huis → Verwarming van de Hub.",
           "same_switch": " Dezelfde schakelaar als op de pagina Huis → Verwarming van de Hub.",
           "same_setting": " Dezelfde instelling als op de Home-pagina van de Hub, Verwarmingscircuits."}}
HUB_SENTENCES = {
    "en": {"on_hub": "", "circuits_set": "These were set up earlier. You change their pump here.",
           "same_switch": "", "same_setting": ""},
    "nl": {"on_hub": "", "circuits_set": "Deze zijn eerder ingesteld. Je wijzigt hun pomp hier.",
           "same_switch": "", "same_setting": ""}}


def old_circuit_words(lang, on_a_hub):
    """The placeholders of the sentences about a circuit from before (S1): {on_hub, circuits_set, same_switch, same_setting}."""
    return dict((HUB_SENTENCES if on_a_hub else OLD_SENTENCES)[lang])


def earlier_words(words, lang):
    """1.4.14 S3: the Hub's sentence about a circuit from before as a paragraph for its form, "" on the old gateway."""
    said = HUB_SENTENCES[lang]["circuits_set"]
    return "\n\n" + said if words.get("circuits_set") == said else ""


def place_words(hass, entry, record=None):
    """G5: {"place", "home_place", and the sentences of a circuit from before} for the sentences that tell where a circuit
    is set on the Hub: the Hub's own words for the room form on a Hub with F-1, the words of before on the old gateway
    (G13: its sentences do not change)."""
    from .heating_link import heating_hub
    lang = lang_of(hass)
    hub = heating_hub(hass, entry)
    if new_place(getattr(hub, "firmware_version", None), record if record is not None else known_record(hub)):
        here = hub_place(getattr(hub, "firmware_version", None), lang)
        return {"place": here, "home_place": ("the Hub: " if lang == "en" else "de Hub: ") + here,
                **old_circuit_words(lang, True)}
    return {"place": OLD_WORDS[lang][0], "home_place": OLD_WORDS[lang][1], **old_circuit_words(lang, False)}


def circuits_none(words):
    """The reason of Configure's abort "no heating circuit with a pump" for these ``place_words``: its sentence names the Hub's page
    ("on the Hub's page {place}"), so a Hub whose place Home Assistant does not know (before 1.4.9, ronde 5: V17) gets the same
    sentence without a page."""
    return "heating_circuits_none_hub" if words.get("place") in {w["no_place"] for w in WORDS.values()} else "heating_circuits_none"
