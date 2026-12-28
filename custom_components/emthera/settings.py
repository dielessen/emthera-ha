"""The settings panel of the OpenThermostat dashboard (tab "Settings" / "Instellingen", 1.4).

The panel (frontend/emthera-settings.js) is one web component on one dashboard view; this module is its
backend: a small registry of sections and three websocket commands. The design is
docs/engineering/HA-INSTELPANEEL-ONTWERP.nl.md; chapter 10 ("Bouwen op het fundament") says how a section package
builds on it.

Sections, in the order of the overview: rooms, house, heating, devices, notifications, energy, installation
(1.4.1: "Dashboard and name" and "Advanced" of 1.4 live in Installation, settings_installation.py; their functions
stay here and in settings_advanced.py). A row of the overview is its icon, its name and the arrow (1.4.12: no line of
description under it). Each section has optionally an editor: ``read(hass, entry, item)`` returns the model of one screen, ``save(hass, entry, item,
values)`` validates and writes it and returns the fresh model. A section without an editor opens in the panel as
a page with a link to Configure.

- ``emthera/settings/overview`` (``entry_id``, optional ``language``): any signed-in user. Per section
  its ``title_key``, ``available`` (false with ``reason``), ``editable``; and ``admin``.
- ``emthera/settings/get`` (``entry_id``, ``section``, optional ``item``): any signed-in user (the panel
  shows a non-administrator a read-only page). ``{"model", "token"}``: the token is the SHA-256 of the model's
  canonical JSON.
- ``emthera/settings/save`` (``entry_id``, ``section``, ``item``, ``token``, ``values``): administrators
  only. The token must still match the model as it is now; otherwise error ``changed_elsewhere`` with the fresh
  model and token in the error's data. Answers ``{"model", "token"}`` after the write. A model's top-level ``live``
  (what a screen only shows beside its fields, such as a reading now) is left out of the token: a new reading never
  makes a save "changed elsewhere".

Errors are ``connection.send_error(id, code, message)``: the code from SettingsError (or the duck-typed
``FlowError`` of the options flow: ``key``, ``field``, ``placeholders``), or ``not_admin``, ``unknown_section``,
``unavailable``, ``e32_unreachable``, ``save_uncertain``. The error's data (the field, the
placeholders and, for ``changed_elsewhere``, the fresh model and token) travels in Home Assistant's
``translation_placeholders`` slot of the error, which the frontend receives as it is. 1.4.2: a refused save whose
earlier steps were stored already (the house mode screen writes holidays, then the temperature, then the mode) also
carries the fresh model and token, so the next save of that screen is not "changed elsewhere" about your own change;
a Home Assistant error a section lets through keeps its placeholders (``_failure``).

No answer ever carries a password, a passphrase, a bind key or the E32's connection data: ``_scrub`` removes every
key that contains "password", "passphrase", "secret", "bindkey" or "bind_key" and the controller_* connection keys
from every model, at any depth, whatever a section returns (a section that needs "a password is stored" names that
flag otherwise).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import inspect
import json
import logging
from typing import Any, Callable

import probatio as vol
from homeassistant.components import websocket_api
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError

from .const import CONF_CREATE_DASHBOARD, CONF_TOPIC_PREFIX, DOMAIN
from .failure_log import log_failure

_LOGGER = logging.getLogger(__name__)

# The panel's module, served and loaded with the dashboard cards (week_planner.card_modules); the release script
# moves the version in the name (tools/dev/prepare_release.py, "frontend URLs").
URL = "/emthera/emthera-settings-1.4.14.js"
# 1.4.1: the component kit (frontend/emthera-settings-kit.js) and the section modules are no longer loaded on every
# Home Assistant page: only the core is (URL above, week_planner.card_modules); the core loads the kit and the sections
# when the Settings tab opens, from the overview's ``modules`` list (modules()).
KIT_URL = "/emthera/emthera-settings-kit-1.4.14.js"
CARD_TYPE = "custom:openthermostat-settings"
# A section package's own module (frontend/emthera-settings-<section>.js, it calls the kit's defineSection), served
# with the panel and loaded by it on the first visit of the tab: one (URL, file) line per package, the URL versioned as
# the panel's.
SECTION_MODULES: tuple[tuple[str, str], ...] = (
    # ("/emthera/emthera-settings-<section>-<HA version>.js", "emthera-settings-<section>.js"),
    ("/emthera/emthera-settings-rooms-1.4.14.js", "emthera-settings-rooms.js"),
    # 1.4.5: Rooms' part the room's fields (the module budget); the section registers once it is here.
    ("/emthera/emthera-settings-rooms_fields-1.4.14.js", "emthera-settings-rooms_fields.js"),
    ("/emthera/emthera-settings-house-1.4.14.js", "emthera-settings-house.js"),
    ("/emthera/emthera-settings-heating-1.4.14.js", "emthera-settings-heating.js"),
    # 1.4.5: Heating and boiler's part Boiler settings (the module budget); the section registers once it is here.
    ("/emthera/emthera-settings-heating_boiler-1.4.14.js", "emthera-settings-heating_boiler.js"),
    # 1.4.13 (MANIFOLD-HA): Heating and boiler's part Manifold, the list and the form of the manifolds (the module budget).
    ("/emthera/emthera-settings-heating_manifold-1.4.14.js", "emthera-settings-heating_manifold.js"),
    # 1.4.14: Heating and boiler's part Supply and return, the choice of your own sensors (the module budget).
    ("/emthera/emthera-settings-heating_water-1.4.14.js", "emthera-settings-heating_water.js"),
    ("/emthera/emthera-settings-devices-1.4.14.js", "emthera-settings-devices.js"),
    # 1.4.5: Devices' part Shelly devices (the module budget); the section registers once it is here.
    ("/emthera/emthera-settings-devices_shelly-1.4.14.js", "emthera-settings-devices_shelly.js"),
    ("/emthera/emthera-settings-energy-1.4.14.js", "emthera-settings-energy.js"),
    ("/emthera/emthera-settings-notifications-1.4.14.js", "emthera-settings-notifications.js"),
    ("/emthera/emthera-settings-installation-1.4.14.js", "emthera-settings-installation.js"),
    # 1.4.5: Installation's part Maintenance (the module budget); the section registers once it is here.
    ("/emthera/emthera-settings-installation_maintenance-1.4.14.js", "emthera-settings-installation_maintenance.js"),
    # TESTER-P2: the tester run is its own part (the module budget); the section registers once it is here.
    ("/emthera/emthera-settings-installation_tester-1.4.14.js", "emthera-settings-installation_tester.js"),
    # TESTER-AUTO-5: the block "Share data with Emthera" is its own part of Installation (the module budget).
    ("/emthera/emthera-settings-installation_share-1.4.14.js", "emthera-settings-installation_share.js"),
)
VIEW_PATH = "settings"  # the dashboard view: /<dashboard>/settings#<route>
CONFIGURE_PATH = "/config/integrations/integration/" + DOMAIN
NAME_MAX = 80  # the installation name, as the options step "general" allows it
LANGUAGES = ("en", "nl")
# Keys that never leave Home Assistant in a panel answer (a section that returns one has a bug; the core drops it).
SECRET_PARTS = ("password", "passphrase", "secret", "bindkey", "bind_key")
SECRET_KEYS = frozenset({"controller_address", "controller_password", "controller_url"})
LIVE = "live"  # a model's values shown beside the fields, not edited: not part of the token


class SettingsError(Exception):
    """A panel error: the code the frontend explains, the field it belongs to ("base": the whole screen) and the
    placeholders of its sentence. The same shape as the options flow's FlowError (key, field, placeholders), so a
    section can raise either."""

    def __init__(self, key, field="base", **placeholders):
        super().__init__(key)
        self.key, self.field, self.placeholders = key, field, placeholders

    @property
    def code(self):
        return self.key


def as_settings_error(err):
    """A SettingsError for any error of FlowError's shape (key, field, placeholders), else None."""
    if isinstance(err, SettingsError):
        return err
    key = getattr(err, "key", None)
    if type(key) is str and key and isinstance(getattr(err, "placeholders", None), dict):
        field = getattr(err, "field", "base")
        return SettingsError(key, field if type(field) is str else "base", **err.placeholders)
    return None


@dataclass(slots=True)
class Section:
    """One section of the panel. ``available(hass, entry, hub) -> None | reason key``; ``read``/``save`` as the
    module docstring says (sync or async)."""
    name: str
    order: int
    available: Callable | None = None
    read: Callable | None = None
    save: Callable | None = None
    actions: dict[str, Callable] = field(default_factory=dict)


SECTIONS: dict[str, Section] = {}


def register_section(name, read=None, save=None, *, available=None, order=None, actions=None):
    """Add a section or complete one: what is given replaces, what is left out stays (a section package registers
    its editor, ``register_section("rooms", read_rooms, save_rooms)``, and keeps the core's place).
    ``actions`` adds operations that are not a save of the model (a scan, a probe, a restore step):
    ``{"scan": fn}`` with ``fn(hass, entry, item, values) -> dict`` (sync or async), reached through the websocket
    command ``settings/action``; a later call adds more actions, the same name replaces."""
    if type(name) is not str or not name.isidentifier():
        raise ValueError(f"invalid section name {name!r}")
    if actions is not None and (type(actions) is not dict or not all(
            type(k) is str and k.isidentifier() and callable(v) for k, v in actions.items())):
        raise ValueError(f"section {name}: actions must map identifiers to functions")
    section = SECTIONS.get(name)
    if save is not None and read is None and (section is None or section.read is None):
        raise ValueError(f"section {name}: save needs read (the token is made from what read returns)")
    section = section or Section(name, len(SECTIONS) if order is None else order)
    for key, value in (("read", read), ("save", save), ("available", available)):
        if value is not None:
            setattr(section, key, value)
    if order is not None:
        section.order = order
    if actions:
        section.actions = {**section.actions, **actions}
    SECTIONS[name] = section
    return section


def _load_sections():
    """The modules that add a section's editor; each calls register_section when it is imported. One import
    line per section package, so packages built side by side do not touch each other's lines."""
    from . import settings_rooms  # noqa: F401  (Rooms: the list, a room, add and remove)
    from . import settings_house  # noqa: F401  (House: presence, room defaults, house mode and holidays, contacts)
    from . import settings_heating  # noqa: F401
    from . import settings_devices  # noqa: F401
    from . import settings_energy  # noqa: F401
    from . import settings_notifications  # noqa: F401  (Notifications: people and phones, the house, the rooms)
    from . import settings_installation  # noqa: F401  (Installation: name, dashboard, Advanced's screens, maintenance)
    from . import room_advice  # noqa: F401  (Rooms: the action adopt_advice, "Use 18 °C", 1.4.2 HA-ADVICE)
    from . import e32_learned  # noqa: F401  (Rooms, Heating and boiler: the action relearn, "Learn again", 1.4.4)


# -- the token ------------------------------------------------------------------------------------------------

def canonical(model):
    """The model as canonical JSON: sorted keys, no spaces, UTF-8 (the same bytes for the same model)."""
    return json.dumps(model, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def token(model):
    """SHA-256 hex of the model's canonical JSON, without its ``live`` part (LIVE)."""
    if isinstance(model, dict) and LIVE in model:
        model = {key: value for key, value in model.items() if key != LIVE}
    return hashlib.sha256(canonical(model).encode("utf-8")).hexdigest()


def _scrub(value):
    """The value without passwords, passphrases, secrets, bind keys and the E32's connection keys, at any depth."""
    if isinstance(value, dict):
        return {key: _scrub(item) for key, item in value.items()
                if not (type(key) is str and (key.lower() in SECRET_KEYS
                                              or any(part in key.lower() for part in SECRET_PARTS)))}
    if isinstance(value, (list, tuple)):
        return [_scrub(item) for item in value]
    return value


async def _call(function, *args):
    result = function(*args)
    return await result if inspect.isawaitable(result) else result


async def read_model(hass, entry, section, item=None):
    """{"model", "token"} of a section's screen (SettingsError on a refusal)."""
    model = _scrub(await _call(section.read, hass, entry, item))
    if type(model) is not dict:
        raise SettingsError("save_uncertain")
    return {"model": model, "token": token(model)}


# -- language ----------------------------------------------------------------------------------------------------

def language(hass, wanted=None):
    """en or nl: the viewer's language when the panel names one, else Home Assistant's, else English."""
    for value in (wanted, getattr(getattr(hass, "config", None), "language", None)):
        if isinstance(value, str) and value[:2].lower() in LANGUAGES:  # not ``type``: from configuration.yaml it is a kind of str
            return str(value[:2]).lower()
    return "en"


# -- what Home Assistant already holds -----------------------------------------------------------------------------

def _entry(hass, entry_id):
    """The E32 installation, or SettingsError("unavailable")."""
    from .product import is_product
    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is None or entry.domain != DOMAIN or not is_product(entry):
        raise SettingsError("unavailable")
    return entry


def _hub(hass, entry):
    """The entry's heating hub while the installation runs (never created here), else None."""
    state = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    return state.get("heating_hub") if isinstance(state, dict) else None


def _plan(hub):
    """The room plan Home Assistant last read from the E32 (RoomPlanLink.plan), or None."""
    plan = getattr(getattr(hub, "plan", None), "plan", None)
    return plan if type(plan) is dict else None


def _connected(hass, entry, hub):
    """Rooms, House, Heating and Devices need the E32 connection (Configure → E32 connection)."""
    from .room_plan import has_room_plan
    return None if has_room_plan(entry) else "connect_e32"


BOILER = {"en": "Boiler", "nl": "Ketel"}  # the glance's name for a boiler that has no name of its own


def _boiler_name(hass, entry, lang):
    """The boiler device's name (named after the chosen model, or by the user), else "Boiler"."""
    from homeassistant.helpers import device_registry as dr
    from .ems_devices import boiler_identifier
    prefix = entry.data.get(CONF_TOPIC_PREFIX)
    device = dr.async_get(hass).async_get_device_by_identifier(boiler_identifier(prefix), entry.entry_id) if prefix else None
    return (device and (device.name_by_user or device.name)) or BOILER[lang]


def _room_name(hass, entry, room):
    """The room's name as Home Assistant shows its device (a rename by the user counts), else the E32's."""
    from homeassistant.helpers import device_registry as dr
    from .heating_link import label
    prefix = entry.data.get(CONF_TOPIC_PREFIX)
    device = dr.async_get(hass).async_get_device_by_identifier((DOMAIN, f"{prefix}_e32_room_{room['id']}"),
                                                                entry.entry_id) if prefix else None
    return (device and (device.name_by_user or device.name)) or label(room)


# -- Dashboard and name: the options step "general" and Installation's list (settings_installation.py) share these --

def general_values(values):
    """(name, dashboard) of Dashboard and name, validated as the options step "general" always did: a name of 1 to
    80 characters (surrounding spaces dropped), invalid_name on the field "name"; the tick a bool, else setup_invalid."""
    name = str(values.get("name", "")).strip()
    dashboard = values.get(CONF_CREATE_DASHBOARD, False)
    if not name or len(name) > NAME_MAX:
        raise SettingsError("invalid_name", "name")
    if type(dashboard) is not bool:
        raise SettingsError("setup_invalid")
    return name, dashboard


def general_unchanged(entry, name, dashboard):
    return name == entry.title and dashboard == entry.options.get(CONF_CREATE_DASHBOARD, False)


def commit_general(hass, entry, before, name, dashboard):
    """Store the name and the tick in one guarded configuration write (product.commit_configuration); a refusal is
    SettingsError setup_changed or setup_platform_unsupported, anything else it raises setup_save_uncertain."""
    from .product import commit_configuration
    try:
        commit_configuration(hass, entry, before, title=name, options={**entry.options, CONF_CREATE_DASHBOARD: dashboard})
    except ValueError as err:
        code = str(err)
        raise SettingsError(code if code in {"setup_changed", "setup_platform_unsupported"}
                            else "setup_save_uncertain") from None


def read_general(hass, entry, item=None):
    return {"name": entry.title, CONF_CREATE_DASHBOARD: entry.options.get(CONF_CREATE_DASHBOARD, False) is True}


# 1.4.1: the sections "general" (Dashboard and name) and "advanced" of 1.4 are retired; Installation (order 8, after
# energy) holds both (settings_installation.py). Their old routes #general and #advanced/<item> open #installation in
# the panel (frontend/emthera-settings-installation.js).
for _order, (_name, _available) in enumerate((
        ("rooms", _connected), ("house", _connected), ("heating", _connected), ("devices", _connected),
        ("notifications", None), ("energy", None))):
    register_section(_name, available=_available, order=_order)
_load_sections()


# -- the overview -------------------------------------------------------------------------------------------------

_FAILED: set[str] = set()  # sections whose check failed once in this run (logged once, not on every overview)


def overview(hass, entry, lang, admin):
    """The overview answer: per section whether it is available (and why not) and has an editor."""
    hub = _hub(hass, entry)
    sections = []
    for section in sorted(SECTIONS.values(), key=lambda s: s.order):
        try:
            reason = section.available(hass, entry, hub) if section.available else None
        except Exception:  # noqa: BLE001 - one section's check never breaks the overview
            if section.name not in _FAILED:
                _FAILED.add(section.name)
                _LOGGER.exception("The availability of the settings section %s could not be checked", section.name)
            reason = None
        sections.append({"name": section.name, "title_key": section.name,
                         "available": reason is None, "reason": reason,
                         "editable": section.read is not None and section.save is not None})
    return {"admin": admin, "language": lang, "module_url": URL, "configure_path": CONFIGURE_PATH,
            "sections": sections, "modules": modules(), "glance": glance(hass, entry, hub)}


def modules():
    """The modules the panel core loads when the Settings tab opens (CONTRACT-1.4.1 §2): the kit first, then every
    section module, each at its versioned URL: [{"name": "kit" | "<section>", "url"}]."""
    return [{"name": "kit", "url": KIT_URL}, *({"name": file.removeprefix("emthera-settings-").removesuffix(".js"),
                                                 "url": url} for url, file in SECTION_MODULES)]


def _glance_rooms(hass, entry, hub):
    """The rooms the E32 reports, in its order: id, name, state, heating type and the entity IDs of the room's thermostat,
    temperature and reason (their values are in hass.states)."""
    from homeassistant.helpers import entity_registry as er
    registry, prefix = er.async_get(hass), entry.data.get(CONF_TOPIC_PREFIX)
    emitters = {room.get("id"): room.get("emitter") for room in (_plan(hub) or {}).get("rooms") or [] if type(room) is dict}
    rooms = []
    for room_id, room in (getattr(hub, "rooms", None) or {}).items():
        found = {key: registry.async_get_entity_id(domain, DOMAIN, f"{prefix}_e32_room_{room_id}_{suffix}") if prefix else None
                 for key, domain, suffix in (("climate", "climate", "thermostat"), ("temperature", "sensor", "temperature"),
                                             ("reason", "sensor", "reason"))}
        rooms.append({"id": room_id, "name": _room_name(hass, entry, {**room, "id": room_id}),
                      "state": room.get("state") if room.get("state") in ("active", "follow", "inactive") else "active",
                      "emitter": "floor" if emitters.get(room_id) == "floor" else "radiator",
                      "entities": {key: value for key, value in found.items() if value}})
    return rooms


def glance(hass, entry, hub):
    """The installation at a glance, for the overview on a wide screen (1.4.1): from memory only, never an E32 read; the
    live values come from hass.states in the panel. {rooms, boiler: {name, activity}, smart_warm_up, weather_compensation,
    holiday: {from, until, running} | None}; None while the installation does not run (logged once on a failure)."""
    if hub is None:
        return None
    try:
        from homeassistant.helpers import entity_registry as er
        from homeassistant.util import dt as dt_util
        from .e32_flow import KEY as FLOW_KEY
        from .e32_house import holiday_periods, house_away, house_mode
        prefix = entry.data.get(CONF_TOPIC_PREFIX)
        activity = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{prefix}_hub_boiler_activity") if prefix else None
        link = (hass.data.get(DOMAIN, {}).get(entry.entry_id) or {}).get(FLOW_KEY)
        options = (link.telemetry_options() or link.settings or {}) if link is not None else {}
        away = house_away(hub)
        now, holiday = dt_util.utcnow().timestamp(), None

        def iso(epoch):
            return dt_util.as_local(dt_util.utc_from_timestamp(epoch)).isoformat()

        for start, end in holiday_periods((away or {}).get("holidays")):
            if end > now:
                holiday = {"from": iso(start), "until": iso(end), "running": start <= now}
                break
        if holiday is None and away is not None and house_mode(away) == "holiday" and type(away.get("until")) is int:
            holiday = {"from": None, "until": iso(away["until"]), "running": True}
        return {"rooms": _glance_rooms(hass, entry, hub),
                "boiler": {"name": _boiler_name(hass, entry, language(hass)), **({"activity": activity} if activity else {})},
                "smart_warm_up": options.get("apply_learned") if type(options.get("apply_learned")) is bool else None,
                "weather_compensation": options.get("weather_curve") if type(options.get("weather_curve")) is bool else None,
                "holiday": holiday}
    except Exception:  # noqa: BLE001 - the glance never breaks the overview
        if "glance" not in _FAILED:
            _FAILED.add("glance")
            _LOGGER.exception("The settings overview's glance could not be made")
        return None


# -- the websocket commands ----------------------------------------------------------------------------------------

def _send_error(connection, msg_id, err, data=None):
    """The error with its code; its field, placeholders and any extra data in the error's data slot."""
    if "error" in err.placeholders and not getattr(err, "logged", False):
        log_failure(err.key, err.placeholders["error"])  # the code is not in the sentence: one line in the log instead
    payload = {"field": err.field, "placeholders": {k: str(v) for k, v in err.placeholders.items()}, **(data or {})}
    connection.send_error(msg_id, err.key, f"Settings: {err.key}", translation_key=err.key,
                          translation_domain=DOMAIN, translation_placeholders=payload)


def _section(name):
    section = SECTIONS.get(name)
    if section is None:
        raise SettingsError("unknown_section")
    return section


# Home Assistant error keys of the E32 links that say the E32 did not answer, or did not confirm a write: the panel's
# own codes (e32_unreachable, save_uncertain) say it, with the link's key as {error}.
UNREACHABLE_KEYS = ("_unreachable", "e32_no_free_session")
UNCONFIRMED_KEYS = ("_unconfirmed",)
# Keys that say in plain words what is wrong, with a sentence of their own on every screen (the core's ERRORS): such a
# failure is not shown as "could not be reached" (the code that used to ride along in brackets is gone).
PLAIN_KEYS = {"e32_no_free_session": "e32_settings_no_free_session", "e32_session_capacity": "e32_settings_no_free_session",
              "e32_busy": "e32_settings_busy"}


def _failure(err):
    """A Home Assistant error of a read or write of the E32 that a section let through, as the panel's code: the room
    plan's keys as the room form names them (e32_room_flow.FAILURES), "... could not be reached" and "... not
    confirmed" as the core's two codes, any other key as it is; its placeholders go along (a sentence with {error}
    shows the reason, never the bare "{error}")."""
    from .e32_room_flow import FAILURES
    key = getattr(err, "translation_key", None)
    raw = getattr(err, "translation_placeholders", None)
    placeholders = {str(k): v for k, v in raw.items()} if isinstance(raw, dict) else {}
    if type(key) is not str or not key:
        key = "e32_unreachable"
    elif key in PLAIN_KEYS:
        key = PLAIN_KEYS[key]
    elif key in FAILURES:
        placeholders.setdefault("error", key)
        key = FAILURES[key]
    elif key.endswith(UNREACHABLE_KEYS):
        placeholders.setdefault("error", key)
        key = "e32_unreachable"
    elif key.endswith(UNCONFIRMED_KEYS):
        key = "save_uncertain"
    failure = SettingsError(key)
    failure.placeholders = placeholders
    failure.logged = True  # the Home Assistant error it comes from wrote its log line when it was made
    return failure


@websocket_api.websocket_command({vol.Required("type"): "emthera/settings/overview",
                                  vol.Required("entry_id"): str, vol.Optional("language"): str})
@callback
def ws_overview(hass, connection, msg):
    try:
        entry = _entry(hass, msg["entry_id"])
    except SettingsError as err:
        _send_error(connection, msg["id"], err)
        return
    admin = bool(getattr(connection.user, "is_admin", False))
    connection.send_result(msg["id"], overview(hass, entry, language(hass, msg.get("language")), admin))


@websocket_api.websocket_command({vol.Required("type"): "emthera/settings/get",
                                  vol.Required("entry_id"): str, vol.Required("section"): str,
                                  vol.Optional("item"): vol.Any(None, str)})
@websocket_api.async_response
async def ws_get(hass, connection, msg):
    try:
        entry = _entry(hass, msg["entry_id"])
        section = _section(msg["section"])
        if section.read is None:
            raise SettingsError("unknown_section")
        result = await read_model(hass, entry, section, msg.get("item"))
    except HomeAssistantError as err:
        _send_error(connection, msg["id"], _failure(err))
    except Exception as err:  # noqa: BLE001 - a section's refusal (SettingsError or FlowError)
        if (known := as_settings_error(err)) is None:
            raise
        _send_error(connection, msg["id"], known)
    else:
        connection.send_result(msg["id"], result)


@websocket_api.websocket_command({vol.Required("type"): "emthera/settings/save",
                                  vol.Required("entry_id"): str, vol.Required("section"): str,
                                  vol.Optional("item"): vol.Any(None, str),
                                  vol.Required("token"): vol.Match(r"^[a-f0-9]{64}$"), vol.Required("values"): dict})
@websocket_api.async_response
async def ws_save(hass, connection, msg):
    # Administrators only, at the backend (the panel's read-only page is a courtesy, not the rule).
    if not getattr(connection.user, "is_admin", False):
        _send_error(connection, msg["id"], SettingsError("not_admin"))
        return
    try:
        entry = _entry(hass, msg["entry_id"])
        section = _section(msg["section"])
        if section.save is None or section.read is None:
            raise SettingsError("unknown_section")
        item = msg.get("item")
        current = await read_model(hass, entry, section, item)
        if current["token"] != msg["token"]:
            _send_error(connection, msg["id"], SettingsError("changed_elsewhere"), current)
            return
        try:
            saved = await _call(section.save, hass, entry, item, msg["values"])
        except Exception as err:  # noqa: BLE001 - said below, with the screen as it is now when part of it was stored
            # 1.4.13 (ronde 4, V11; ronde 5, V17): a refusal or failure that names the item it stored (a new room whose second step
            # failed, also when the Hub could not be reached then) is answered with that item's screen and its name: the panel stays on
            # what exists, and the next save changes it. The name goes along even when that screen cannot be read now.
            moved = getattr(err, "item", None) if type(getattr(err, "item", None)) is str and getattr(err, "item") != item else None
            fresh = await _fresh(hass, entry, section, moved or item, current["token"],
                                 getattr(err, "reread", False) is True or moved is not None) if _refusal(err) or moved is not None else None
            if moved is not None:
                fresh = {**(fresh or {}), "item": moved}
            raise _Refused(err, fresh) from err
        try:
            model = _scrub(saved) if type(saved) is dict else (await read_model(hass, entry, section, item))["model"]
        except Exception:  # noqa: BLE001 - 1.4.13 (ronde 8, S6): stored, then not read: the panel reads again (never "nothing saved")
            raise _Refused(SettingsError("saved_reread"), None) from None
    except _Refused as refused:
        _send_refusal(connection, msg, refused.error, refused.fresh)
    except Exception as err:  # noqa: BLE001 - a refusal before the save itself (an unknown section, an unreadable screen)
        _send_refusal(connection, msg, err, None)
    else:
        connection.send_result(msg["id"], {"model": model, "token": token(model)})


class _Refused(Exception):
    """A section's save that was refused (or failed) after the token check: the error, and the fresh {model, token}
    when an earlier step of that save was stored already (None when the screen did not change)."""

    def __init__(self, error, fresh):
        super().__init__(str(error))
        self.error, self.fresh = error, fresh


def _refusal(err):
    """A section's own refusal (SettingsError or FlowError) that is not "the E32 could not be reached": only after
    such a refusal can an earlier step of the save have been stored, and reading the screen again is worth it."""
    known = None if isinstance(err, HomeAssistantError) else as_settings_error(err)
    return known is not None and not known.key.endswith(UNREACHABLE_KEYS)


async def _fresh(hass, entry, section, item, before, always=False):
    """{"model", "token"} of the screen as it is now, when that is not what the panel was shown (a part of the save was
    stored before a later step was refused); None when nothing changed or the screen cannot be read now. ``always`` (1.4.13,
    a refusal whose ``reread`` is true: the Hub's manifolds changed meanwhile, and their version is under ``live``, outside
    the token): the screen as it is now in any case, so the panel lays what was typed over what the Hub has now."""
    try:
        now = await read_model(hass, entry, section, item)
    except Exception:  # noqa: BLE001 - the refusal itself is what the panel shows
        return None
    return now if always or now["token"] != before else None


def _send_refusal(connection, msg, err, fresh):
    """A save's refusal: its code, field and placeholders, and the fresh model and token when part of it was stored. 1.4.13
    (ronde 8, S2): a refusal of the Hub that asks a question carries its facts (``would_go``)."""
    if type(getattr(err, "would_go", None)) is dict:
        fresh = {**(fresh or {}), "would_go": err.would_go}
    if isinstance(err, HomeAssistantError):
        _send_error(connection, msg["id"], _failure(err), fresh)
    elif (known := as_settings_error(err)) is not None:
        _send_error(connection, msg["id"], known, fresh)
    else:
        _LOGGER.error("The settings section %s could not be saved", msg.get("section"), exc_info=err)
        _send_error(connection, msg["id"], SettingsError("save_uncertain"), fresh)


@websocket_api.websocket_command({vol.Required("type"): "emthera/settings/action",
                                  vol.Required("entry_id"): str, vol.Required("section"): str,
                                  vol.Optional("item"): vol.Any(None, str),
                                  vol.Required("action"): str, vol.Optional("values"): dict})
@websocket_api.async_response
async def ws_action(hass, connection, msg):
    """An operation of a section that is not a save of its model: a scan, a probe, a restore step, a progress
    read. Administrators only. The section registered it with ``register_section(name, actions={...})``; the
    answer is the function's dict, scrubbed like a model. No token: an action that writes checks its own
    preconditions on the E32 and the panel asks its question before calling it."""
    if not getattr(connection.user, "is_admin", False):
        _send_error(connection, msg["id"], SettingsError("not_admin"))
        return
    try:
        entry = _entry(hass, msg["entry_id"])
        section = _section(msg["section"])
        function = section.actions.get(msg["action"])
        if function is None:
            raise SettingsError("unknown_action")
        result = await _call(function, hass, entry, msg.get("item"), msg.get("values") or {})
        if type(result) is not dict:
            raise SettingsError("save_uncertain")
    except HomeAssistantError as err:
        _send_error(connection, msg["id"], _failure(err))
    except Exception as err:  # noqa: BLE001 - a refusal has a code; anything else is logged and said plainly
        if (known := as_settings_error(err)) is not None:
            _send_error(connection, msg["id"], known)
            return
        _LOGGER.exception("The settings action %s of %s failed", msg.get("action"), msg.get("section"))
        _send_error(connection, msg["id"], SettingsError("save_uncertain"))
    else:
        connection.send_result(msg["id"], _scrub(result))


COMMANDS = (ws_overview, ws_get, ws_save, ws_action)
