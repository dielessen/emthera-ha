"""Configure → E32 devices (1.3, NEXT-RELEASE 1e): what the E32 talks to itself, as on its page Settings → Devices.

- **Bluetooth sensors** (``e32_bluetooth.py``): moved here from Advanced and diagnostics, unchanged.
- **Shelly devices**: the devices the E32 knows (``GET /config/shelly``, their state from ``GET /status/shelly``),
  and adding or removing a BLU Gateway, a valve, the Plug and The Pill with the requests the E32's own page makes
  (``data/html/shelly.js``): the address is tested with ``POST /config/shelly/probe {"ip"}`` and then
  ``GET /status/shelly`` until its ``probe`` answers (up to 16 s, "Test connection"); every change posts the whole
  record back, ``POST /config/shelly`` ({"schema": 1, "devices", "circuits" when there are any}), the devices
  without their ``"password": true|false`` (the E32 keeps each stored one) and a new device with its password as
  text. The read, the change and the write share one sign-in, so a change made on the E32 page meanwhile is not
  lost. A device's password goes to the E32 only; Home Assistant neither keeps nor shows it.
- **On the boiler bus**: read-only, a line in the menu's text with the devices the E32 heard (the retained
  ``fw/config/ems_devices``, named as their Home Assistant devices, ems_devices.py).

The settings panel (1.4.1, settings_devices.py) also gives The Pill's probes their roles (the whole record, as the
E32 page's "Save probe roles") and looks for the valves paired at a BLU Gateway (``POST /config/shelly/scan {"n"}``,
the result in ``GET /status/shelly`` "scan"), with the helpers below. The rest stays on the E32's page: the pump by
hand, a device's new name, address or password, and renewing the key for instant updates.
"""
from __future__ import annotations

import asyncio
import re

from .const import DOMAIN
from . import floor_circuits as floors
from .failure_log import log_failure

KINDS = ("switch", "probes", "gateway")
MAX_DEVICES = 6           # ShellyConfig::maxDevices
MAX_VALVES = 5            # ShellyConfig::maxValves, per gateway
VALVE_IDS = (200, 299)    # blutrv:<id>, ShellyConfig firstValve..lastValve
LABEL_BYTES = 32          # ShellyConfig::maxLabelBytes, also a valve's name (maxValveNameBytes)
PASSWORD_BYTES = 64       # ShellyConfig::maxPasswordBytes, printable ASCII
PROBE_IDS = (100, 299)    # temperature:<id>, ShellyConfig firstProbe..lastProbe: a real Pill's probe is 200 (13 Nov 2026)
MAX_PROBES = 5            # ShellyConfig::maxProbes: The Pill takes up to five DS18B20 probes
# Why a search at the gateway found nothing (the firmware's scan "error"), as the E32 page words it (shelly.js scanWord).
SCAN_REASONS = ((re.compile(r"^(timeout|connect_failed|closed)$"), "no_answer"), (re.compile(r"busy|interrupted"), "interrupted"),
                (re.compile(r"^wrong_device$"), "wrong_device"), (re.compile(r"pass|realm|auth"), "password"))
# "Test connection": the E32 asks the device, then this many reads of /status/shelly this far apart (shelly.js).
PROBE_READS, PROBE_PAUSE = 16, 1.0
IP = re.compile(r"(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})")

# The E32's refusals and the probe's outcomes (shelly.js refusals) as form errors; the rest name the E32's code.
ERRORS = {"invalid_ip": "shelly_ip_invalid", "duplicate_ip": "shelly_ip_duplicate",
          "connect_failed": "shelly_connect_failed", "timeout": "shelly_timeout", "closed": "shelly_timeout",
          "auth_required": "shelly_auth_required", "not_a_shelly": "shelly_not_a_shelly",
          "probe_busy": "shelly_probe_busy", "duplicate_device": "shelly_duplicate_device",
          "invalid_devices": "shelly_full",
          "invalid_label": "shelly_label_invalid", "invalid_password": "shelly_password_invalid",
          **floors.refusals("devices"),  # FLOOR-2A (G7): the Hub's refusals of a device write, the one table
          "invalid_valve": "shelly_valve_invalid", "duplicate_valve": "shelly_valve_duplicate",
          "invalid_valve_name": "shelly_valve_name_invalid", "invalid_valves": "shelly_valves_full"}
# The field a form error belongs to (else the whole form).
FIELDS = {"shelly_ip_invalid": "ip", "shelly_ip_duplicate": "ip", "shelly_label_invalid": "label",
          "shelly_password_invalid": "password", "shelly_valve_invalid": "valve", "shelly_valve_duplicate": "valve",
          "shelly_valve_name_invalid": "name"}

# Words for the lists this module builds itself (menu texts), as on the E32's page (ui-messages-devices.js).
WORDS = {
    "en": {"kinds": {"switch": "Plug", "probes": "The Pill", "gateway": "BLU Gateway"},
           "health": {"waiting": "waiting for the first answer", "ok": "connected", "unreachable": "not reachable",
                      "wrong_device": "another device answers at this address",
                      "auth_failed": "the password is not accepted", "error": "the device reports an error"},
           "valve_health": {"waiting": "waiting for a report", "ok": "reporting", "silent": "silent for 15 minutes",
                            "offline": "not reporting", "missing": "not found at the gateway",
                            "unpaired": "not paired with the gateway", "gateway": "gateway not reachable"},
           "valve": "Valve {id}", "in_room": "in {room}", "no_devices": "No Shelly devices yet.",
           "bus_unknown": "the Hub has not reported them yet.", "bus_none": "nothing heard yet.",
           "boiler": "Boiler", "thermostat": "Thermostat", "device": "EMS device", "none": "-"},
    "nl": {"kinds": {"switch": "Plug", "probes": "The Pill", "gateway": "BLU Gateway"},
           "health": {"waiting": "wacht op het eerste antwoord", "ok": "verbonden", "unreachable": "niet bereikbaar",
                      "wrong_device": "op dit adres antwoordt een ander apparaat",
                      "auth_failed": "het wachtwoord wordt niet geaccepteerd", "error": "het apparaat meldt een fout"},
           "valve_health": {"waiting": "wacht op een melding", "ok": "meldt zich", "silent": "al 15 minuten stil",
                            "offline": "meldt zich niet", "missing": "niet gevonden bij de gateway",
                            "unpaired": "niet gekoppeld aan de gateway", "gateway": "gateway niet bereikbaar"},
           "valve": "Kraan {id}", "in_room": "in {room}", "no_devices": "Nog geen Shelly-apparaten.",
           "bus_unknown": "de Hub heeft ze nog niet gemeld.", "bus_none": "nog niets gehoord.",
           "boiler": "Ketel", "thermostat": "Thermostaat", "device": "EMS-apparaat", "none": "-"},
}


def language(hass):
    value = str(getattr(getattr(hass, "config", None), "language", "en") or "en")[:2]
    return value if value in WORDS else "en"


def valid_ip(text):
    match = IP.fullmatch(text) if type(text) is str else None
    return match is not None and all(int(part) <= 255 for part in match.groups())


def valid_label(text, limit=LABEL_BYTES, quotes=False):
    """A name the E32 takes: up to 32 UTF-8 bytes, no control characters, not only spaces (a valve's name: no quotes
    or backslashes either)."""
    return (type(text) is str and text.strip() != "" and len(text.encode()) <= limit
            and not any(ord(c) < 32 or ord(c) == 127 or (quotes and c in '"\\') for c in text))


def name_bytes(text):
    """The bytes a name takes on the E32 (it counts UTF-8 bytes, not characters: a letter with an accent is two)."""
    return len(text.encode()) if type(text) is str else 0


def suggested_name(info):
    """The name a device told about itself (``probe.info.name``, already fitted by the E32), when the E32 would take it
    as a label; else "". Offered, never stored without the owner's save."""
    name = (info or {}).get("name")
    return name.strip() if type(name) is str and valid_label(name) else ""


def valid_password(text):
    return type(text) is str and len(text) <= PASSWORD_BYTES and all(0x20 <= ord(c) <= 0x7E for c in text)


def decode_record(value):
    """The Shelly record of a GET/POST answer ({"devices", "circuits"}), or None."""
    if type(value) is not dict or type(value.get("devices")) is not list:
        return None
    devices = []
    for device in value["devices"]:
        if (type(device) is not dict or device.get("kind") not in KINDS or type(device.get("id")) is not str
                or type(device.get("ip")) is not str or type(device.get("n")) is not int):
            return None
        devices.append(device)
    circuits = value.get("circuits")
    return {"devices": devices, "circuits": [c for c in circuits if type(c) is dict] if type(circuits) is list else []}


def save_document(devices, circuits):
    """POST /config/shelly as the E32's page sends it (shelly.js record()): each device without a stored-password
    flag (a text password is a new one), the circuits only when there are any (left out, they would be removed)."""
    clean = [{k: v for k, v in d.items() if not (k == "password" and type(v) is not str)} for d in devices]
    return {"schema": 1, "devices": clean, **({"circuits": circuits} if circuits else {})}


def kind_of(info):
    """The kind the E32's page proposes from the probe's answer (its "app"): The Pill, a gateway, or a Plug."""
    app = str((info or {}).get("app") or (info or {}).get("model") or "")
    return "probes" if re.search("pill", app, re.I) else "gateway" if re.search("gw|gateway", app, re.I) else "switch"


def gateway_valves(record):
    """[(device n, valve id, valve name)] of every BLU Gateway in the record."""
    return [(d["n"], v["id"], v.get("name") or "") for d in record["devices"] if d["kind"] == "gateway"
            for v in d.get("valves") or [] if type(v) is dict and type(v.get("id")) is int]


def find_device(record, wanted, kind):
    """The record's device of ``kind`` named by its id or its number (int or digits), else None."""
    for device in record["devices"]:
        if device["kind"] == kind and (device["id"] == wanted or str(device["n"]) == str(wanted)):
            return device
    return None


def circuit_roles(record):
    """{probe role: circuit id} of the roles the heating circuits measure with (supply and return)."""
    return {role: c.get("id") for c in record["circuits"] if type(c.get("probes")) is dict
            for role in (c["probes"].get("supply"), c["probes"].get("return")) if type(role) is str}


def pill_probes(device, state):
    """The Pill's probes by number: the record's assigned ones and those its state shows (assigned or present, as the
    E32 page lists them), each [{"c", "role" (None: not used), "health", "t_c"}] (health and t_c None when unknown)."""
    from .heating_link import PROBE_ROLES
    rows = {}
    for probe in device.get("probes") or []:
        if type(probe) is dict and type(probe.get("c")) is int:
            rows[probe["c"]] = {"c": probe["c"], "role": probe.get("role") if probe.get("role") in PROBE_ROLES else None,
                                "health": None, "t_c": None}
    for probe in (state or {}).get("probes") or []:
        if type(probe) is not dict or type(probe.get("c")) is not int:
            continue
        if probe.get("health") == "missing" and not probe.get("role") and probe["c"] not in rows:
            continue  # not on this Pill
        row = rows.setdefault(probe["c"], {"c": probe["c"], "role": None, "health": None, "t_c": None})
        row["health"] = probe.get("health") if type(probe.get("health")) is str else None
        row["t_c"] = probe.get("t_c") if type(probe.get("t_c")) in (int, float) else None
    return [rows[c] for c in sorted(rows)]


def setting_roles(device_id, roles):
    """change() for async_change: The Pill ``device_id`` with exactly ``roles`` ({probe number: role}), as the E32
    page's "Save probe roles" sends it. Refused as the E32 would: duplicate_probe_role (a role used on another
    Pill), unknown_circuit_probe (a circuit measures with a role that would be gone), unknown_device."""
    def change(record):
        device = next((d for d in record["devices"] if d["id"] == device_id and d["kind"] == "probes"), None)
        if device is None:
            raise Refused("unknown_device")
        others = {p.get("role") for d in record["devices"] if d is not device for p in d.get("probes") or []
                  if type(p) is dict}
        if others & set(roles.values()):
            raise Refused("duplicate_probe_role")
        if set(circuit_roles(record)) - others - set(roles.values()):
            raise Refused("unknown_circuit_probe")
        probes = [{"c": c, "role": role} for c, role in sorted(roles.items())]
        return [{**d, "probes": probes} if d is device else d for d in record["devices"]]
    return change


async def async_gateway_scan(link, n):
    """Look for the valves paired at BLU Gateway ``n`` (POST /config/shelly/scan, one sign-in). Returns the Shelly
    status. A search already running for this gateway counts as started; Refused with the E32's code otherwise
    (scan_busy, unknown_device, unknown_command on firmware before the search)."""
    from .controller_link import HeatingPlanRejected

    async def call(client):
        try:
            return await client.async_shelly_scan(n)
        except HeatingPlanRejected as err:
            if err.error == "scan_busy":
                status = await client.async_shelly_status()
                scan = status.get("scan") if type(status) is dict else None
                if type(scan) is dict and scan.get("n") == n and scan.get("state") == "pending":
                    return status
            raise Refused(err.error) from None
    return await link.async_call(call, write=True)


# The steps and the problem codes of a search (ShellyDevices.h); anything else is dropped, never shown as a made-up text.
SCAN_STEPS = ("list", "ids", "names")
SCAN_FLAGS = ("name_cut", "name_cleaned", "name_unread")


def _scan_problems(value):
    """[{"step", "error", "id"?}] of a search's ``problems`` (at most 8, as the E32 keeps them), shaped and bounded."""
    found = []
    for problem in value[:8] if type(value) is list else []:
        if type(problem) is not dict or type(problem.get("error")) is not str or not re.fullmatch(r"[a-z_]{1,32}", problem["error"]):
            continue
        step = problem.get("step")
        item = {"step": step if step in SCAN_STEPS else "", "error": problem["error"]}
        if type(problem.get("id")) is int and VALVE_IDS[0] <= problem["id"] <= VALVE_IDS[1]:
            item["id"] = problem["id"]
        found.append(item)
    return found


def scan_found(status, device):
    """The search at gateway ``device`` as the E32's status shows it: {"state": "pending"|"ok"|"partial"|"failed"|"none",
    "done", "valves": [{"id", "name", "display", "known", "known_as"?, "name_cut"?, "name_cleaned"?, "name_unread"?}], "more",
    "reason"?, "error"?, "step"?, "problems"?, "list_missed"?, "by_id"?, "unsupported_ids"?}. "partial": finished with what it
    found, a step failed or the list was cut (SH-FIND-1); the valves found are listed in every state but "failed" without
    any, also while "pending" (the count so far). "none": no search of this gateway is known (not started yet, or its
    result expired after 10 minutes). The members after "reason" are the E32's, passed through only when it sends them
    (S-SHELLY-FW report, section 2), so a search without trouble is the document it always was."""
    scan = (status or {}).get("scan")
    if type(scan) is not dict or scan.get("n") != device["n"] or scan.get("state") not in ("pending", "ok", "partial", "failed"):
        return {"state": "none", "done": False, "valves": [], "more": False}
    listed = {v.get("id"): v for v in device.get("valves") or [] if type(v) is dict}
    valves = []
    for v in scan.get("valves") or []:
        if type(v) is not dict or type(v.get("id")) is not int or not VALVE_IDS[0] <= v["id"] <= VALVE_IDS[1]:
            continue
        item = {"id": v["id"], "name": v["name"] if type(v.get("name")) is str else "",
                **({"display": v["display"]} if type(v.get("display")) is str and v["display"] else {}), "known": v["id"] in listed}
        own = listed[v["id"]].get("name") if v["id"] in listed else None
        if type(own) is str and own.strip() and own != item["name"]:
            item["known_as"] = own
        item.update({flag: True for flag in SCAN_FLAGS if v.get(flag) is True})
        valves.append(item)
    found = {"state": scan["state"], "done": scan["state"] != "pending", "valves": valves, "more": scan.get("more") is True}
    if scan["state"] == "pending" and scan.get("step") in SCAN_STEPS:
        found["step"] = scan["step"]
    if scan["state"] in ("partial", "failed"):
        code = str(scan.get("error") or "timeout")
        found["reason"] = next((reason for pattern, reason in SCAN_REASONS if pattern.search(code)), "no_list")
        found["error"] = code
        if scan["state"] == "partial":
            found["reason"] = "partial"
    problems = _scan_problems(scan.get("problems"))
    if problems:
        found["problems"] = problems
    for flag in ("list_missed", "by_id"):
        if scan.get(flag) is True:
            found[flag] = True
    unsupported = [i for i in (scan.get("unsupported_ids") or [])[:4] if type(i) is int and 0 <= i <= 99999] if type(scan.get("unsupported_ids")) is list else []
    if unsupported:
        found["unsupported_ids"] = unsupported
    return found


def valve_rooms(hub):
    """{"g<n>:<id>": room name} of the gateway valves in the E32's rooms (fw/state/trv; the names of the room plan)."""
    plan = getattr(getattr(hub, "plan", None), "plan", None)
    names = {r.get("id"): r.get("name") for r in (plan.get("rooms") or []) if type(r) is dict} if type(plan) is dict else {}
    found = {}
    for room_id, room in (getattr(hub, "valves", None) or {}).items():
        name = names.get(room_id) or ((getattr(hub, "rooms", None) or {}).get(room_id) or {}).get("name") or room_id
        for valve in (room or {}).get("valves", []):
            if valve.get("model") == "shelly_blu_trv" and type(valve.get("name")) is str:
                found[valve["name"]] = name
    return found


_STANDARD_KIND = re.compile(r"(Plug|The Pill|BLU Gateway)(?: (\d+))?")
_STANDARD_VALVE = re.compile(r"Valve (\d+)(?: · (.+))?")


def standard_name(display, own, lang):
    """The name of a Shelly device or valve as the E32 says to show it (``display`` in /status/shelly, SH-NAME-1): the
    owner's name as it is; the E32's English standard text ("Plug 4", "Valve 201 · BLU Gateway") by its parts in the
    other language. One text for every screen: no screen makes up a name of its own."""
    if type(display) is not str or own:
        return display
    kind = _STANDARD_KIND.fullmatch(display)
    if kind is not None:
        return display  # the kinds are the same words in both languages
    valve = _STANDARD_VALVE.fullmatch(display)
    if valve is None:
        return display
    text = WORDS[lang]["valve"].format(id=valve.group(1))
    return text + (f" · {standard_name(valve.group(2), False, lang)}" if valve.group(2) else "")


def device_name(device, lang, state=None):
    """A device's one name: its label, else the E32's ``display`` from its status (translated), else its kind."""
    if device.get("label"):
        return device["label"]
    shown = state.get("display") if type(state) is dict else None
    return standard_name(shown, False, lang) if type(shown) is str and shown else WORDS[lang]["kinds"][device["kind"]]


def describe(record, status, rooms, lang):
    """The menu's list: one line per device (its job, address and state), a gateway's valves below it."""
    words = WORDS[lang]
    states = {s.get("n"): s for s in (status or {}).get("devices", []) if type(s) is dict}
    lines = []
    for device in record["devices"]:
        state = states.get(device["n"]) or {}
        health = words["health"].get(state.get("health"), "")
        lines.append(f"- **{device_name(device, lang, state)}** ({words['kinds'][device['kind']]}, {device['ip']})"
                     + (f": {health}" if health else ""))
        if device["kind"] == "gateway":
            live = {v.get("id"): v for v in state.get("valves", []) if type(v) is dict}
            for n, valve_id, name in gateway_valves({"devices": [device]}):
                shown = (live.get(valve_id) or {}).get("display")
                text = standard_name(shown, bool(name), lang) if type(shown) is str and shown else (
                    words["valve"].format(id=valve_id) + (f" · {name}" if name else ""))
                where = rooms.get(f"g{n}:{valve_id}")
                facts = [fact for fact in (words["valve_health"].get((live.get(valve_id) or {}).get("health"), ""),
                                           words["in_room"].format(room=where) if where else "") if fact]
                lines.append(f"  - {text}" + (": " + ", ".join(facts) if facts else ""))
    return "\n".join(lines) or words["no_devices"]


def bus_line(hass, entry, lang):
    """The devices the E32 heard on the boiler bus, named as their Home Assistant devices (ems_devices.py)."""
    from homeassistant.helpers import device_registry as dr
    from .const import CONF_TOPIC_PREFIX
    from .ems_devices import ROLES
    words = WORDS[lang]
    devices = (hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}).get("ems_devices")
    if devices is None:
        return words["bus_unknown"]
    # As on the E32's page: the boiler and the devices that said who they are; other senders are traffic.
    shown = sorted((d for d in devices if d["address"] == 8 or d["product_id"] is not None), key=lambda d: d["address"])
    if not shown:
        return words["bus_none"]
    registry, prefix = dr.async_get(hass), entry.data.get(CONF_TOPIC_PREFIX)
    names = []
    for device in shown:
        found = registry.async_get_device_by_identifier((DOMAIN, f"{prefix}_ems_{device['address']:02x}"), entry.entry_id)
        name = (found.name_by_user or found.name) if found is not None else None
        names.append(f"{name or words[ROLES.get(device['address'], 'device')]} (0x{device['address']:02X})")
    return ", ".join(names)


class Refused(Exception):
    """The E32 refused a Shelly change or test; ``code`` is its error name."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


# -- shared by Configure and the settings panel (1.4, settings_devices.py): the requests of the E32's own page ------

async def async_read(link):
    """(record, status) in one sign-in: the Shelly record (GET /config/shelly) and, when it answers, the devices'
    state (GET /status/shelly, else None). ControllerLinkError when the record cannot be read
    (controller_response_invalid for an answer this version cannot read)."""
    from .controller_link import ControllerLinkError

    async def read(client):
        record = await client.async_shelly()
        try:
            status = await client.async_shelly_status()
        except ControllerLinkError:
            status = None  # the list without its state is still the list
        return record, status
    value, status = await link.async_call(read)
    record = decode_record(value)
    if record is None:
        raise ControllerLinkError("controller_response_invalid")
    return record, status


async def async_change(link, change):
    """Read the record, change it (change(record) -> devices, or raise Refused) and POST it, in one sign-in.

    Returns the stored record. Raises Refused (the E32's refusal or change's own) or ControllerLinkError.
    """
    from .controller_link import ControllerLinkError, HeatingPlanRejected

    async def call(client):
        record = decode_record(await client.async_shelly())
        if record is None:
            raise ControllerLinkError("controller_response_invalid")
        try:
            stored = await client.async_shelly(save_document(change(record), record["circuits"]))
        except HeatingPlanRejected as err:
            raise Refused(err.error) from None
        stored = decode_record(stored)
        if stored is None:
            raise ControllerLinkError("controller_settings_unconfirmed")
        return stored
    return await link.async_call(call, write=True)


async def async_probe(link, ip):
    """Test connection: the E32 asks the device at ``ip`` who it is (POST /config/shelly/probe), then /status/shelly is
    read until the probe answers (up to 16 s). The device's info ({"id", "app", "ver", "auth_en", ...}); Refused with
    the probe's error (connect_failed, timeout, auth_required, not_a_shelly, probe_busy), or ControllerLinkError."""
    from .controller_link import HeatingPlanRejected

    async def test(client):
        try:
            await client.async_shelly_probe(ip)
        except HeatingPlanRejected as err:
            raise Refused(err.error) from None
        for _ in range(PROBE_READS):
            await asyncio.sleep(PROBE_PAUSE)
            probe = (await client.async_shelly_status() or {}).get("probe")
            if type(probe) is not dict or probe.get("ip") != ip or probe.get("state") == "pending":
                continue
            info = probe.get("info")
            if probe.get("state") != "ok" or type(info) is not dict or not info.get("id"):
                raise Refused(probe.get("error") or "not_a_shelly")
            return info
        raise Refused("timeout")
    return await link.async_call(test, write=True)


def new_device(info, ip, kind, label, password):
    """The record entry of a device the probe found: its id, what it does, its address, an optional name and, when
    given, its password as text (it goes to the E32 only; the E32 keeps it and never sends it back)."""
    return {"id": info["id"], "kind": kind, "ip": ip, "host": info["id"],
            **({"label": label} if label else {}), **({"password": password} if password else {})}


def adding(device):
    """change() for async_change: the record with ``device`` added (Refused when its id or address is listed)."""
    def add(record):
        if any(d["id"] == device["id"] for d in record["devices"]):
            raise Refused("duplicate_device")
        if any(d["ip"] == device["ip"] for d in record["devices"]):
            raise Refused("duplicate_ip")
        return [*record["devices"], device]
    return add


def removing(device_id):
    """change() for async_change: the record without the device ``device_id`` (Refused unknown_device when gone)."""
    def remove(record):
        if not any(d["id"] == device_id for d in record["devices"]):
            raise Refused("unknown_device")
        return [d for d in record["devices"] if d["id"] != device_id]
    return remove


def adding_valve(gateway_id, valve, name=""):
    """change() for async_change: valve number ``valve`` (with an optional name) added to the gateway ``gateway_id``."""
    entry = {"id": valve, **({"name": name} if name else {})}

    def add(record):
        device = next((d for d in record["devices"] if d["id"] == gateway_id), None)
        if device is None:
            raise Refused("unknown_device")
        valves = list(device.get("valves") or [])
        if any(type(v) is dict and v.get("id") == valve for v in valves):
            raise Refused("duplicate_valve")
        if len(valves) >= MAX_VALVES:
            raise Refused("invalid_valves")
        return [{**d, "valves": [*valves, entry]} if d is device else d for d in record["devices"]]
    return add


def removing_valves(gone, ids):
    """change() for async_change: the gateways' valves ``gone`` ({(device n, valve id)}) removed; ``ids`` maps a
    device's n to its id as the list showed it."""
    def remove(record):
        return [{**d, "valves": [v for v in d.get("valves") or []
                                 if not (type(v) is dict and (d["n"], v.get("id")) in gone)]}
                if d["kind"] == "gateway" and d["id"] in {ids[n] for n, _ in gone} else d
                for d in record["devices"]]
    return remove


def renaming_device(device_id, label):
    """change() for async_change: the device ``device_id`` with its name ``label`` ("" removes it: the standard name
    shows again). Only the name of this one device changes; its id, kind, address, probes and valves stay."""
    def rename(record):
        device = next((d for d in record["devices"] if d["id"] == device_id), None)
        if device is None:
            raise Refused("unknown_device")
        named = {k: v for k, v in device.items() if k != "label"}
        if label:
            named["label"] = label
        return [named if d is device else d for d in record["devices"]]
    return rename


def renaming_valve(gateway_id, valve, name):
    """change() for async_change: valve ``valve`` of gateway ``gateway_id`` with its name ``name`` ("" removes it)."""
    def rename(record):
        device = next((d for d in record["devices"] if d["id"] == gateway_id and d["kind"] == "gateway"), None)
        if device is None:
            raise Refused("unknown_device")
        listed = [v for v in device.get("valves") or [] if type(v) is dict]
        if not any(v.get("id") == valve for v in listed):
            raise Refused("unknown_valve")
        valves = [({k: v for k, v in item.items() if k != "name"} | ({"name": name} if name else {})) if item.get("id") == valve else item
                  for item in device.get("valves") or []]
        return [{**d, "valves": valves} if d is device else d for d in record["devices"]]
    return rename


async def async_rename(link, change):
    """async_change for a rename, and the E32's Shelly status read in the same sign-in: (stored record, status or None).
    The status carries the one name to show (``display``) after the change, for the screens that follow it."""
    from .controller_link import ControllerLinkError, HeatingPlanRejected

    async def call(client):
        record = decode_record(await client.async_shelly())
        if record is None:
            raise ControllerLinkError("controller_response_invalid")
        try:
            stored = decode_record(await client.async_shelly(save_document(change(record), record["circuits"])))
        except HeatingPlanRejected as err:
            raise Refused(err.error) from None
        if stored is None:
            raise ControllerLinkError("controller_settings_unconfirmed")
        try:
            status = await client.async_shelly_status()
        except ControllerLinkError:
            status = None  # the rename is stored; its new standard text is read with the next status
        return stored, status
    return await link.async_call(call, write=True)


# -- the one name of a valve for the screens that have only its key (the room card, Repairs) ---------------------------

def remember_names(hub, status):
    """Keep the E32's one name for each BLU Gateway valve (``display`` and whether the owner named it, from
    /status/shelly) on the hub, as {"g<n>:<id>": (display, own)}. The E32 puts no names on MQTT, so the room card's valve
    attribute and the Repairs texts read them from here; every read of /status/shelly the integration makes keeps them
    fresh (the panel, the room form, a rename). Listeners run only when something changed."""
    devices = status.get("devices") if type(status) is dict else None
    if type(devices) is not list:
        return  # a status that could not be read says nothing: the names stay
    found, found_devices = {}, {}
    for device in devices:
        if type(device) is dict and type(device.get("n")) is int and type(device.get("display")) is str and device["display"]:
            own_device = type(device.get("label")) is str and device["label"].strip() != ""
            found_devices[device["n"]] = (device["display"], own_device)
        if type(device) is not dict or device.get("kind") != "gateway" or type(device.get("n")) is not int:
            continue
        for valve in device.get("valves") or []:
            if type(valve) is not dict or type(valve.get("id")) is not int or type(valve.get("display")) is not str or not valve["display"]:
                continue
            own = type(valve.get("name")) is str and valve["name"].strip() != ""
            found[f"g{device['n']}:{valve['id']}"] = (valve["display"], own)
    if found == getattr(hub, "valve_names", None) and found_devices == getattr(hub, "device_names", None):
        return
    hub.valve_names, hub.device_names = found, found_devices
    hub.notify()


def valve_labels(hub, lang):
    """{"g<n>:<id>": the valve's one name} the hub remembers (remember_names), the E32's standard text translated."""
    found = {key: standard_name(display, own, lang) for key, (display, own) in (getattr(hub, "valve_names", None) or {}).items()}
    from .zigbee_devices import valve_names
    found.update(valve_names(hub, lang))  # 1.4.14: the Hub's own word for a Zigbee valve ("Zigbee valve 1")
    found.update(getattr(hub, "direct_labels", None) or {})  # 1.4.13: the owner's name of a valve paired straight with the Hub
    return found


def device_labels(hub, lang):
    """{gateway number: the Shelly device's one name} the hub remembers (remember_names), standard text translated."""
    return {n: standard_name(display, own, lang) for n, (display, own) in (getattr(hub, "device_names", None) or {}).items()}


class DevicesOptionsSteps:
    """Mixin for the product options flow: Configure → E32 devices and its Shelly steps."""

    def _devices_link(self):
        from .e32_system import link_for
        return link_for(self.hass, self.config_entry)

    async def async_step_e32_devices(self, user_input=None):
        if self._devices_link() is None:
            return self.async_abort(reason="e32_rooms_unavailable")
        return self.async_show_menu(step_id="e32_devices", menu_options=["ble_sensors", "shelly_devices"],
                                    description_placeholders={"bus": bus_line(self.hass, self.config_entry,
                                                                              language(self.hass))})

    # -- reading and writing the record -----------------------------------------------------------------

    def _shelly_abort(self, err):
        """An abort for a failed read: no Shelly in this firmware, or the E32's own reason."""
        from .e32_system import ABORTS, failure
        if str(err) == "controller_update_required":
            return self.async_abort(reason="shelly_unsupported")
        key, placeholders = failure(err)
        return self.async_abort(reason=key if key in ABORTS else "e32_settings_unreachable",
                                description_placeholders=placeholders)

    async def _shelly_change(self, change):
        """async_change over the stored connection (read, change and POST the record in one sign-in)."""
        return await async_change(self._devices_link(), change)

    def _shelly_form_error(self, err, errors, placeholders):
        """A refusal or a failed write as a form error (the field it belongs to), or an abort result."""
        from .e32_system import ABORTS, failure
        if isinstance(err, Refused):
            key = ERRORS.get(err.code, "shelly_rejected")
            errors[FIELDS.get(key, "base")] = key
            placeholders["error"] = err.code
            log_failure(key, err.code)
            return None
        if str(err) == "controller_update_required":
            return self.async_abort(reason="shelly_unsupported")
        key, values = failure(err)
        if key in ABORTS:
            return self.async_abort(reason=key, description_placeholders=values)
        errors["base"] = key
        placeholders.update(values)
        return None

    # -- Shelly devices -----------------------------------------------------------------------------

    async def async_step_shelly_devices(self, user_input=None):
        """The devices the E32 knows, and what can be added or removed here."""
        from .controller_link import ControllerLinkError
        from .heating_link import heating_hub
        link = self._devices_link()
        if link is None:
            return self.async_abort(reason="e32_rooms_unavailable")
        try:
            record, status = await async_read(link)
        except ControllerLinkError as err:
            if str(err) == "controller_response_invalid":
                return self.async_abort(reason="e32_settings_unreachable",
                                        description_placeholders={"error": "controller_response_invalid"})
            return self._shelly_abort(err)
        self._shelly = record
        lang = language(self.hass)
        rooms = valve_rooms(heating_hub(self.hass, self.config_entry))
        valves = gateway_valves(record)
        gateways = [d for d in record["devices"] if d["kind"] == "gateway"]
        options = (["shelly_add"] if len(record["devices"]) < MAX_DEVICES else []) \
            + (["shelly_valve_add"] if any(len(d.get("valves") or []) < MAX_VALVES for d in gateways) else []) \
            + (["shelly_valve_remove"] if valves else []) + (["shelly_remove"] if record["devices"] else [])
        return self.async_show_menu(step_id="shelly_devices", menu_options=options,
                                    description_placeholders={"devices": describe(record, status, rooms, lang)})

    async def async_step_shelly_add(self, user_input=None):
        """The device's address; "Test connection": the E32 asks the device who it is."""
        from homeassistant.helpers import selector
        import probatio as vol
        from .controller_link import ControllerLinkError
        record = getattr(self, "_shelly", None)
        if record is None:
            return await self.async_step_shelly_devices()
        errors, placeholders = {}, {"error": ""}
        ip = str((user_input or {}).get("ip") or "").strip()
        if user_input is not None:
            if not valid_ip(ip):
                errors["ip"] = "shelly_ip_invalid"
            elif any(d["ip"] == ip for d in record["devices"]):
                errors["ip"] = "shelly_ip_duplicate"
            else:
                try:
                    info = await async_probe(self._devices_link(), ip)
                except (Refused, ControllerLinkError) as err:
                    aborted = self._shelly_form_error(err, errors, placeholders)
                    if aborted is not None:
                        return aborted
                else:
                    self._shelly_found = {"ip": ip, "info": info}
                    return await self.async_step_shelly_add_device()
        return self.async_show_form(step_id="shelly_add", errors=errors, description_placeholders=placeholders,
                                    data_schema=vol.Schema({vol.Required("ip", default=ip): selector.TextSelector()}))

    async def async_step_shelly_add_device(self, user_input=None):
        """What the found device does, its name and its password; then the whole record is saved."""
        from homeassistant.helpers import selector
        import probatio as vol
        from .controller_link import ControllerLinkError
        found = getattr(self, "_shelly_found", None)
        if found is None:
            return await self.async_step_shelly_devices()
        info, lang = found["info"], language(self.hass)
        errors = {}
        placeholders = {"model": str(info.get("app") or info.get("model") or "?"), "version": str(info.get("ver") or "-"),
                        "ip": found["ip"], "error": ""}
        kind = (user_input or {}).get("kind") or kind_of(info)
        # No invented name: empty (the standard name), or the name the device itself told, offered in the field.
        label = str((user_input or {}).get("label") or "").strip() if user_input is not None else suggested_name(info)
        if user_input is not None:
            password = user_input.get("password") or ""
            if kind not in KINDS:
                errors["kind"] = "shelly_rejected"
            elif label and not valid_label(label):
                errors["label"] = "shelly_label_invalid"
            elif not valid_password(password):
                errors["password"] = "shelly_password_invalid"
            elif info.get("auth_en") is True and not password:
                errors["password"] = "shelly_password_needed"
            else:
                device = new_device(info, found["ip"], kind, label, password)
                try:
                    stored = await self._shelly_change(adding(device))
                except (Refused, ControllerLinkError) as err:
                    aborted = self._shelly_form_error(err, errors, placeholders)
                    if aborted is not None:
                        return aborted
                else:
                    self._shelly_found = None
                    if not any(d["id"] == device["id"] for d in stored["devices"]):
                        return self.async_abort(reason="e32_settings_unconfirmed")
                    return self.async_abort(reason="shelly_device_added",
                                            description_placeholders={"name": label or WORDS[lang]["kinds"][kind]})
        return self.async_show_form(step_id="shelly_add_device", errors=errors, description_placeholders=placeholders,
                                    data_schema=vol.Schema({
                                        vol.Required("kind", default=kind): selector.SelectSelector(
                                            selector.SelectSelectorConfig(options=list(KINDS), translation_key="shelly_kind",
                                                                          mode=selector.SelectSelectorMode.LIST)),
                                        vol.Optional("label", default=label): selector.TextSelector(),
                                        vol.Optional("password"): selector.TextSelector(
                                            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
                                    }))

    async def async_step_shelly_remove(self, user_input=None):
        """Remove a device: the E32 stops reading and switching it (a circuit's pump plug first leaves its circuit)."""
        from homeassistant.helpers import selector
        import probatio as vol
        from .controller_link import ControllerLinkError
        record = getattr(self, "_shelly", None)
        if record is None or not record["devices"]:
            return await self.async_step_shelly_devices()
        lang = language(self.hass)
        from .floor_circuits import kept_for, place_words
        choices = [{"value": str(d["n"]), "label": f"{device_name(d, lang)} ({WORDS[lang]['kinds'][d['kind']]}, {d['ip']})"
                    + (f" · {kept}" if (kept := kept_for(record, lang, pump=d["n"])) else "")}
                   for d in record["devices"]]
        errors, placeholders = {}, {"error": "", **place_words(self.hass, self.config_entry, record)}
        chosen = str((user_input or {}).get("device") or choices[0]["value"])  # 1.4.14 S1: a list, so a long line wraps on a phone
        if user_input is not None:
            device = next((d for d in record["devices"] if str(d["n"]) == chosen), None)
            pumps = {c["pump"].get("device") for c in record["circuits"] if type(c.get("pump")) is dict}
            if device is None:
                errors["device"] = "shelly_rejected"
            elif device["n"] in pumps:  # a manifold's plug has the Hub's sentence for a manifold (F-2a G4)
                errors["base"] = floors.refusals("in_manifold")["unknown_pump_device"] if kept_for(record, lang, pump=device["n"]) else "shelly_pump_in_use"
            elif any(kept_for(record, lang, role=p.get("role")) for p in device.get("probes") or []
                     if type(p) is dict and type(p.get("role")) is str):
                errors["base"] = floors.refusals("in_manifold")["unknown_circuit_probe"]
            elif not user_input.get("confirm"):
                errors["base"] = "care_confirm"
            else:
                try:
                    stored = await self._shelly_change(removing(device["id"]))
                except (Refused, ControllerLinkError) as err:
                    aborted = self._shelly_form_error(err, errors, placeholders)
                    if aborted is not None:
                        return aborted
                else:
                    if any(d["id"] == device["id"] for d in stored["devices"]):
                        return self.async_abort(reason="e32_settings_unconfirmed")
                    return self.async_abort(reason="shelly_device_removed",
                                            description_placeholders={"name": device_name(device, lang)})
        return self.async_show_form(step_id="shelly_remove", errors=errors, description_placeholders=placeholders,
                                    data_schema=vol.Schema({
                                        vol.Required("device", default=chosen): selector.SelectSelector(
                                            selector.SelectSelectorConfig(options=choices,
                                                                          mode=selector.SelectSelectorMode.LIST)),
                                        vol.Required("confirm", default=False): selector.BooleanSelector()}))

    async def async_step_shelly_valve_add(self, user_input=None):
        """Add a valve to a BLU Gateway by its number (paired in the Shelly app first), as "Add valve" on the E32."""
        from homeassistant.helpers import selector
        import probatio as vol
        from .controller_link import ControllerLinkError
        record = getattr(self, "_shelly", None)
        gateways = [d for d in (record or {}).get("devices", []) if d["kind"] == "gateway"
                    and len(d.get("valves") or []) < MAX_VALVES]
        if not gateways:
            return await self.async_step_shelly_devices()
        lang = language(self.hass)
        choices = [{"value": str(d["n"]), "label": f"{device_name(d, lang)} ({d['ip']})"} for d in gateways]
        gateway = str((user_input or {}).get("gateway") or choices[0]["value"])
        target = next((d for d in gateways if str(d["n"]) == gateway), gateways[0])
        used = {v.get("id") for v in target.get("valves") or [] if type(v) is dict}
        first = next(i for i in range(VALVE_IDS[0], VALVE_IDS[1] + 1) if i not in used)
        errors, placeholders = {}, {"error": ""}
        valve, name = (user_input or {}).get("valve", first), str((user_input or {}).get("name") or "").strip()
        if user_input is not None:
            if isinstance(valve, float) and valve.is_integer():
                valve = int(valve)
            if str(target["n"]) != gateway:
                errors["gateway"] = "shelly_rejected"
            elif type(valve) is not int or not VALVE_IDS[0] <= valve <= VALVE_IDS[1]:
                errors["valve"] = "shelly_valve_invalid"
            elif valve in used:
                errors["valve"] = "shelly_valve_duplicate"
            elif name and not valid_label(name, quotes=True):
                errors["name"] = "shelly_valve_name_invalid"
            else:
                try:
                    stored = await self._shelly_change(adding_valve(target["id"], valve, name))
                except (Refused, ControllerLinkError) as err:
                    aborted = self._shelly_form_error(err, errors, placeholders)
                    if aborted is not None:
                        return aborted
                else:
                    if (target["n"], valve) not in {(n, i) for n, i, _ in gateway_valves(stored)}:
                        return self.async_abort(reason="e32_settings_unconfirmed")
                    return self.async_abort(reason="shelly_valve_added", description_placeholders={
                        "name": WORDS[lang]["valve"].format(id=valve) + (f" · {name}" if name else "")})
        return self.async_show_form(step_id="shelly_valve_add", errors=errors, description_placeholders=placeholders,
                                    data_schema=vol.Schema({
                                        vol.Required("gateway", default=gateway): selector.SelectSelector(
                                            selector.SelectSelectorConfig(options=choices,
                                                                          mode=selector.SelectSelectorMode.DROPDOWN)),
                                        vol.Required("valve", default=valve if type(valve) is int else first):
                                            selector.NumberSelector({"min": VALVE_IDS[0], "max": VALVE_IDS[1], "step": 1,
                                                                     "mode": "box"}),
                                        vol.Optional("name", default=name): selector.TextSelector()}))

    async def async_step_shelly_valve_remove(self, user_input=None):
        """Remove valves from their gateway; a valve chosen for a room stays there until it is removed under Rooms."""
        from homeassistant.helpers import selector
        import probatio as vol
        from .controller_link import ControllerLinkError
        from .heating_link import heating_hub
        record = getattr(self, "_shelly", None)
        valves = gateway_valves(record) if record is not None else []
        if not valves:
            return await self.async_step_shelly_devices()
        lang = language(self.hass)
        names = {d["n"]: device_name(d, lang) for d in record["devices"]}
        rooms = valve_rooms(heating_hub(self.hass, self.config_entry))
        from .floor_circuits import kept_for
        choices = [{"value": f"{n}:{i}", "label": WORDS[lang]["valve"].format(id=i) + (f" · {name}" if name else "")
                    + f" ({names[n]})" + (f" · {kept}" if (kept := kept_for(record, lang, valve=f"g{n}:{i}")) else "")}
                   for n, i, name in valves]
        in_rooms = []
        for choice in choices:
            room = rooms.get("g" + choice["value"])
            if room is not None:
                in_rooms.append(f"- {choice['label']}: " + WORDS[lang]["in_room"].format(room=room))
        errors, placeholders = {}, {"error": "", "rooms": "\n".join(in_rooms) or WORDS[lang]["none"]}
        if user_input is not None:
            chosen = [str(v) for v in user_input.get("valves") or []]
            if not chosen or any(v not in {c["value"] for c in choices} for v in chosen):
                errors["valves"] = "shelly_valve_invalid"
            elif not user_input.get("confirm"):
                errors["base"] = "care_confirm"
            else:
                gone = {tuple(int(x) for x in v.split(":")) for v in chosen}
                ids = {d["n"]: d["id"] for d in record["devices"]}
                try:
                    stored = await self._shelly_change(removing_valves(gone, ids))
                except (Refused, ControllerLinkError) as err:
                    aborted = self._shelly_form_error(err, errors, placeholders)
                    if aborted is not None:
                        return aborted
                else:
                    if gone & {(n, i) for n, i, _ in gateway_valves(stored)}:
                        return self.async_abort(reason="e32_settings_unconfirmed")
                    return self.async_abort(reason="shelly_valves_removed",
                                            description_placeholders={"count": str(len(gone))})
        return self.async_show_form(step_id="shelly_valve_remove", errors=errors, description_placeholders=placeholders,
                                    data_schema=vol.Schema({
                                        vol.Required("valves"): selector.SelectSelector(selector.SelectSelectorConfig(
                                            options=choices, multiple=True, mode=selector.SelectSelectorMode.LIST)),
                                        vol.Required("confirm", default=False): selector.BooleanSelector()}))
