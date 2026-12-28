"""Read-only boiler value entities: the runtime link's cache, or the retained E32 state without it."""
import asyncio
import json
import logging
from pathlib import Path
import time

from datetime import timedelta

from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.const import EntityCategory
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util
from .boiler_fields import (BoilerFieldCache, CATALOG_BASE, CATALOG_COUNTERS, INDEX_BY_NAME, INDEXES,
                            RAW_OFF_BY_DEFAULT, concept, off_by_default, request_only, spec)
from .const import DOMAIN, CONF_TOPIC_PREFIX
from .ot_fields import OT_NAMES

_LOGGER = logging.getLogger(__name__)

# Registry option (under our domain) set once a field delivered a real value.
REPORTED = "reported"
# Registry option of a record made, disabled, for a value this boiler's profile
# lists as not reported (yet): kept by the setup cleanup, removed once not fitted.
# Releases before 0.4.0b12 made these; apply_boiler_profile now removes them.
PLACEHOLDER = "not_reported_placeholder"
# Registry option: disabled and hidden by apply_boiler_profile (this boiler lacks
# the value); the record comes back by itself once the profile says supported.
PROFILE_HIDDEN = "hidden_by_boiler_profile"


# 1.4.3 (FIXES-143, issue #12): the hot water flow ("Hot water flow" / "Warmwaterdebiet", L/min) is an unreliable
# (quality 1) Classic field: adapters such as the Bosch EasyControl fill it with zero or a constant, so its entity was
# made disabled and nobody saw the flow of a boiler that does measure it. A flow that moves (two different values in
# one run, the E32's own "live flow" rule for counting taps) is the boiler's measurement: its entity is made on, under
# Diagnostic and hidden from automatic dashboards. A value that never moves makes none. A record an earlier release
# made disabled (by this integration, untouched by the user) is switched on and hidden once, when the flow moves
# (LIVE_FLOW_SHOWN; Home Assistant reloads the entry to add it, as native_entity_cleanup.note_value does).
# 1.4.5 (HA-DHW-FLOW-145, #12 again): the tester still did not see it: hidden, under Diagnostic, and on the dashboard
# among the raw values. A flow that moves is now an everyday hot-water value: on, shown, not under Diagnostic, with a
# tile on the Boiler view ("Tapping now" / "No tapping"). A record 1.4.3 hid (by this integration, untouched by the
# user) is shown again once (LIVE_FLOW_VISIBLE); a user's own choice is kept. Still made only for a flow that moves,
# so an adapter's constant never makes one.
LIVE_FLOW = frozenset({"dhw_flow"})
LIVE_FLOW_SHOWN = "live_flow_shown_v1"
LIVE_FLOW_VISIBLE = "live_flow_visible_v2"


def live_flow_field(index, cache=None):
    """Whether index is an unreliable member of the hot water flow (LIVE_FLOW): made only once its flow moves.
    Not for an OpenTherm boiler (cache.opentherm): its flow id is a real measurement, there is no adapter that
    fills it with a constant."""
    return off_by_default(index) and concept_name(index) in LIVE_FLOW and getattr(cache, "opentherm", False) is not True


def show_live_flow(hass, prefix, index):
    """The flow of index moves: an untouched record this integration disabled is switched on and hidden, once.
    A user's own choice (disabled, hidden, named) is kept. True when the record was switched on."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, index))
    record = registry.async_get(entity_id) if entity_id is not None else None
    if record is None:
        return False
    options = record.options.get(DOMAIN, {})
    if options.get(LIVE_FLOW_SHOWN):
        return False
    shown = record.disabled_by is _INTEGRATION and ours(record)
    if shown:
        registry.async_update_entity(entity_id, disabled_by=None)
        _LOGGER.info("Emthera: the boiler measures its hot water flow; %s is on", entity_id)
    registry.async_update_entity_options(entity_id, DOMAIN, {**options, LIVE_FLOW_SHOWN: True, LIVE_FLOW_VISIBLE: True})
    return shown


def unhide_live_flow(hass, prefix, index):
    """1.4.5: a hot water flow record 1.4.3 hid (hidden by this integration, on, not hidden for the boiler profile) is
    shown, once per installation (LIVE_FLOW_VISIBLE). A record the user hid, disabled or the profile hid stays as it
    is. True when the record was shown."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, index))
    record = registry.async_get(entity_id) if entity_id is not None else None
    if record is None:
        return False
    options = record.options.get(DOMAIN, {})
    if options.get(LIVE_FLOW_VISIBLE):
        return False
    shown = (record.hidden_by is _HIDDEN and record.disabled_by is None and not options.get(PROFILE_HIDDEN))
    if shown:
        registry.async_update_entity(entity_id, hidden_by=None)
        _LOGGER.info("Emthera 1.4.5: the hot water flow %s is shown again (with the hot water values)", entity_id)
    registry.async_update_entity_options(entity_id, DOMAIN, {**options, LIVE_FLOW_VISIBLE: True})
    return shown


def lifetime_counter(name):
    """The boiler's own running totals (burner starts and hours, hot water starts, its uptime)."""
    return not name.startswith("thermostat_") and (name.endswith(("_starts", "_runtime")) or name == "boiler_uptime")
_INTEGRATION = er.RegistryEntryDisabler.INTEGRATION
_HIDDEN = er.RegistryEntryHider.INTEGRATION


def boiler_cache(hass, entry_id):
    """The boiler-field cache of a config entry, or None."""
    state = hass.data.get(DOMAIN, {}).get(entry_id, {})
    if not isinstance(state, dict):
        return None
    client = getattr(state.get("v1_connection"), "client", None) or state.get(SOURCE_KEY)
    return getattr(client, "boiler_fields", None)


# hass.data[DOMAIN][entry_id] key of the RetainedBoilerSource (no runtime link).
SOURCE_KEY = "boiler_source"
SOURCE_LOCK = "boiler_source_lock"
STALE_CHECK = timedelta(seconds=15)


def boiler_values_live(client):
    """Whether this client's boiler readings may be shown at all.

    E32 beta.19 keeps the boiler values retained (fw/state/boiler_fields/<g>,
    fw/state/boiler): they need no shadow session, only a live E32 (heartbeat
    and availability), which BoilerFieldCache.reading() checks per value. The
    older session telemetry (fw/telemetry/boiler_fields) keeps its rule: a
    ready session that announced boiler.fields.
    """
    cache = getattr(client, "boiler_fields", None)
    if cache is None:
        return False
    if cache.state_mode:
        return True
    return bool(getattr(client, "ready", False) and getattr(client, "boiler_fields_supported", False))


class RetainedBoilerSource:
    """The retained boiler values of an E32 (beta.19) while the entry runs no shadow link.

    The same cache and entities as the link's ShadowClient, fed from the same
    retained topics (v1_wire.apply_boiler_state), so a stopped or never started
    link (shadow off, an unfinished Connect E32) never hides the boiler values.
    Read-only: it never sends anything and has no session.
    """
    ready = False
    boiler_fields_v2 = False

    def __init__(self, clock):
        self.clock = clock
        self.boiler_fields = BoilerFieldCache()
        self._listeners = []

    @property
    def boiler_fields_supported(self):
        return self.boiler_fields.state_mode

    def add_listener(self, listener):
        self._listeners.append(listener)

        def remove():
            if listener in self._listeners:
                self._listeners.remove(listener)
        return remove

    def receive(self, topic, raw, retained=False):
        """One message, topic after the prefix (fw/...)."""
        from .v1_wire import apply_boiler_state
        if topic == "fw/availability":
            if raw not in ("online", "offline"):
                return
            self.boiler_fields.availability(raw == "online", self.clock(), retained)
            changed = True
        else:
            changed, _ = apply_boiler_state(self.boiler_fields, topic, raw, retained, self.clock())
        if changed:
            for listener in list(self._listeners):
                try:
                    listener()
                except Exception:  # noqa: BLE001 - one failing listener never stops the others
                    _LOGGER.exception("Emthera: a boiler value listener failed")


async def async_retained_source(hass, entry, state):
    """The entry's RetainedBoilerSource, made once: the sensor and binary sensor platforms (boiler values and the
    OpenTherm values) share it, whichever of them sets up first."""
    async with state.setdefault(SOURCE_LOCK, asyncio.Lock()):
        return state.get(SOURCE_KEY) or await _async_retained_source(hass, entry, state)


async def _async_retained_source(hass, entry, state):
    """A RetainedBoilerSource subscribed to the entry's E32 topics (product entries only)."""
    from homeassistant.components import mqtt
    from .heating_link import topic_base
    base = topic_base(hass, entry)
    source = state[SOURCE_KEY] = RetainedBoilerSource(hass.loop.time)

    @callback
    def received(message):
        topic = getattr(message, "topic", "")
        if type(topic) is str and topic.startswith(base):
            source.receive(topic[len(base):], message.payload, retained=getattr(message, "retain", False))

    await mqtt.async_wait_for_mqtt_client(hass)
    # fw/state/ot_fields/+ and fw/config/boiler_link (boiler.fields.v3) stay silent on a device whose boiler is EMS.
    for suffix in ("fw/state/boiler_fields/+", "fw/state/boiler", "fw/config/boiler_profile", "fw/heartbeat",
                   "fw/availability", "fw/state/ot_fields/+", "fw/config/boiler_link", "fw/config/boiler_choice"):
        entry.async_on_unload(await mqtt.async_subscribe(hass, base + suffix, received))
    @callback
    def forget():
        # Returns None: Home Assistant awaits a truthy unload callback result as a coroutine.
        state.pop(SOURCE_KEY, None)
    entry.async_on_unload(forget)
    return source


def boiler_field_shown(hass, entry_id, name):
    """Dashboards: whether a tile for boiler field ``name`` (a field id) belongs on them.

    True without a boiler profile (older firmware, or before the retained profile
    arrived: every tile as before); with one only when this boiler has the value
    (supported, an EMS+ field and its Classic twin together). Regenerate when
    ``boiler_cache(...).profile_sequence`` changes.
    """
    index = INDEX_BY_NAME.get(name)
    cache = boiler_cache(hass, entry_id)
    if index is None or cache is None:
        return True
    state = cache.concept_state(concept(index))
    return state is None or state == "supported"


def field_unique_id(prefix, index):
    return f"{prefix}_boiler_fields_v1_{spec(index)[0]}"


def translation_key(name):
    """Every boiler field (Classic or catalog) is named by translation key field_<field id>."""
    return "field_" + name


def translated_fields():
    """The field ids strings.json names (read once per setup, in the executor)."""
    try:
        sensor = json.loads(Path(__file__).with_name("strings.json").read_text(encoding="utf-8"))["entity"]["sensor"]
    except (OSError, ValueError, KeyError):
        return frozenset()
    return frozenset(key.removeprefix("field_") for key in sensor if key.startswith("field_"))


def plausible(cache, index):
    """A real value: acquired and valid. An unreliable field's zero is no evidence:
    adapters such as EasyControl fill unsupported counter/bit bytes with 00. Nor is
    the zero of a field the boiler profile lists as not reported: since E32 1.0 that
    also means the boiler leaves it at 0 while it works (a selected flow of 0 while
    it heats), and a value it reports at all makes the field supported on the E32."""
    record = cache.records.get(index)
    if record is None:
        return False
    _, raw, observed, field_quality, _ = record[0]
    return (observed is not None and raw is not None and (field_quality != 1 or raw != 0)
            and not (raw == 0 and cache.field_state(index) == "not_reported"))


def observed(cache, index):
    """The field has a reading at all (0 included)."""
    record = cache.records.get(index)
    return record is not None and record[0][1] is not None and record[0][2] is not None


def kept_flow_record(registry, prefix, index):
    """An enabled registry record of a hot water flow field (LIVE_FLOW): made once its flow moved, or switched on."""
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, index))
    record = registry.async_get(entity_id) if entity_id is not None else None
    return record is not None and record.disabled_by is None


def concept_name(index):
    """The field id that names the entity of index (F28: one name per physical value).

    An EMS+ field with a reported Classic twin carries the Classic name, so the
    one entity reads "Flow temperature", not "Flow temperature (EMS+)". A pair
    with a Classic raw bit is named by its own field.
    """
    classic = next((m for m in concept(index) if m < CATALOG_BASE), None)
    if classic is None or classic == index or spec(classic)[0].startswith("raw_"):
        return spec(index)[0]
    return spec(classic)[0]


def _rank(record, index, members, reporting):
    """Which registry record of one physical value keeps it: lowest first.

    The record the user sees (enabled), then one that delivered a value
    before, then one that reports now, then the concept's preference order.
    """
    options = record.options.get(DOMAIN, {})
    return (record.disabled_by is not None, not options.get(REPORTED), index not in reporting,
            members.index(index))


def holder(registry, prefix, members, reporting):
    """The field index whose unique ID the one entity of members uses.

    An existing registry record keeps its entity ID and history; without one,
    the first reporting member in preference order.
    """
    records = {}
    for index in members:
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, index))
        if entity_id is not None:
            records[index] = registry.async_get(entity_id)
    if records:
        return min(records, key=lambda index: _rank(records[index], index, members, reporting))
    return next((index for index in members if index in reporting), members[0])


def duplicate_unique_ids(records, prefix, reporting_ids=frozenset()):
    """Unique IDs of boiler field records that another record of the same physical value replaces.

    records: this entry's registry records (other domains and platforms are
    ignored); reporting_ids: unique IDs of fields with a real value now. Of
    each EMS+ / Classic pair with two records, the one holder() keeps is not
    listed, so the entity the user already has stays.
    """
    head = f"{prefix}_boiler_fields_v1_"
    found = {}
    for record in records:
        if record.domain == "sensor" and record.platform == DOMAIN and record.unique_id.startswith(head):
            index = INDEX_BY_NAME.get(record.unique_id.removeprefix(head))
            if index is not None:
                found[index] = record
    reporting = {index for index in found if field_unique_id(prefix, index) in reporting_ids}
    duplicates = set()
    for index in found:
        members = concept(index)
        present = [member for member in members if member in found]
        if len(present) > 1:
            keep = min(present, key=lambda member: _rank(found[member], member, members, reporting))
            duplicates.update(field_unique_id(prefix, member) for member in present if member != keep)
    return frozenset(duplicates)


def confirm_reported(hass, prefix, indexes, cache=None):
    """Mark the registry records of fields that delivered a real value.

    The mark tells the setup cleanup this field reported once, so a record that
    is disabled (by default, or by an older release) is never removed for it.
    A record we disabled earlier comes back, except unreliable fields: those
    stay disabled by default. The record of an EMS+ / Classic pair comes back
    when a reliable member reports now (cache). Returns the indexes whose record
    does not exist yet (the platform registers new entities asynchronously);
    retried later.
    """
    registry = er.async_get(hass)
    pending = set()
    for index in indexes:
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, index))
        if entity_id is None:
            pending.add(index)
            continue
        record = registry.async_get(entity_id)
        options = record.options.get(DOMAIN, {})
        if not options.get(REPORTED) or options.get(PLACEHOLDER):
            registry.async_update_entity_options(
                entity_id, DOMAIN, {**{k: v for k, v in options.items() if k != PLACEHOLDER}, REPORTED: True})
        reporting = [m for m in concept(index) if cache is not None and plausible(cache, m)]
        # 1.4.2 (P7): a raw field that is off by default stays off as well (boiler_fields.off_by_default).
        reliable = any(not off_by_default(m) for m in reporting) if reporting else not off_by_default(index)
        # A record the boiler profile hid comes back through apply_boiler_profile (rate limited).
        if (reliable and record.disabled_by is er.RegistryEntryDisabler.INTEGRATION
                and not options.get(PROFILE_HIDDEN)):
            registry.async_update_entity(entity_id, disabled_by=None)
    return pending


def ours(record):
    """No user choice on this registry record: only this integration disabled or hid it."""
    return (record.name is None and record.icon is None and record.area_id is None and not record.labels
            and record.disabled_by in (None, _INTEGRATION) and record.hidden_by in (None, _HIDDEN))


def renamed_id(record):
    """The user changed this record's entity_id: it ends neither in the object ID Home
    Assistant generates from the entity's name (object_id_base) nor in the field's own key.

    Home Assistant overwrites object_id_base with the current name, so a record made by
    an older release (named after the field key, "Boiler <key>") or renamed in 1.0
    (Selected flow -> Water temperature target) still ends in the key of its unique ID or
    of a field of the same value. A device or area prefix may differ (a renamed device); a
    numbered or otherwise different ending counts as the user's own ID. Without any base
    nothing can be told: not renamed."""
    from homeassistant.util import slugify
    names = {record.object_id_base, record.original_name}
    index = INDEX_BY_NAME.get(record.unique_id.partition("_boiler_fields_v1_")[2])
    if index is not None:
        names.update(spec(member)[0] for member in concept(index))
    bases = {slugify(name) for name in names if name} - {""}
    object_id = record.entity_id.split(".", 1)[1]
    return bool(bases) and not any(object_id.endswith(base) for base in bases)


def profile_hides(cache, members):
    """True when the boiler profile says this boiler lacks the value of members (F28 concept).

    Not fitted (a sentinel instead of a value), or not reported once the profile
    settled. The E32's "Show anyway" makes a not-fitted value supported. A value
    that is real now (plausible) is never hidden.
    """
    state = cache.concept_state(members)
    return ((state == "not_fitted" or state == "not_reported" and cache.profile_settled)
            and not any(plausible(cache, member) for member in members))


class ReenableLimiter:
    """At most one batch of boiler records enabled again per hour, per entry.

    Home Assistant reloads the whole entry about 30 s after an entity is enabled
    again: a boiler profile that flaps must never cause a reload after each
    flip. Hiding is never limited (it reloads nothing). The limiter outlives
    those reloads (reenable_limiter); a batch it held back is applied once the
    hour has passed (pending).
    """
    INTERVAL = 3600

    def __init__(self, clock=time.monotonic):
        self.clock, self.last, self.pending = clock, None, False

    def allowed(self):
        return self.last is None or not 0 <= self.clock() - self.last < self.INTERVAL

    def used(self):
        self.last, self.pending = self.clock(), False


def reenable_limiter(hass, entry):
    """The entry's ReenableLimiter, kept across reloads of the entry."""
    return hass.data.setdefault(DOMAIN + "_boiler_reenable", {}).setdefault(entry.entry_id, ReenableLimiter())


def apply_boiler_profile(hass, entry, prefix, cache, limiter=None, kept=frozenset()):
    """This entry's boiler-field records follow the boiler profile (fw/config/boiler_profile).

    Universal for every EMS boiler: only what the profile says, never a list of
    this house. A value the boiler lacks (profile_hides) leaves no "unavailable"
    row behind: its record goes when it never delivered a value, else it is
    disabled and hidden (PROFILE_HIDDEN, keeping its history). A value that is
    supported again comes back: a record this integration disabled (hidden by
    the profile, an older placeholder, or any reliable value) is enabled and
    shown again, also when the user gave it a name or an area meanwhile (only
    what this integration did is undone). Records the user renamed, hid,
    disabled or placed, or whose entity_id the user changed, are never hidden or
    removed. Without a profile (older firmware) nothing happens. Returns the
    unique IDs that are removed or hidden. ``kept``: fields the owner chose a sensor of his own for
    (own_water.py, 1.4.14): the boiler lacks them, the house does not.
    """
    if cache is None or cache.field_profile is None:
        return frozenset()
    registry = er.async_get(hass)
    head = f"{prefix}_boiler_fields_v1_"
    gone, removed, hidden, shown = set(), [], [], []
    held = False
    for record in list(er.async_entries_for_config_entry(registry, entry.entry_id)):
        if record.domain != "sensor" or record.platform != DOMAIN or not record.unique_id.startswith(head):
            continue
        index = INDEX_BY_NAME.get(record.unique_id.removeprefix(head))
        if index is None:
            continue
        members = concept(index)
        options = record.options.get(DOMAIN, {})
        supported = cache.concept_state(members) == "supported"
        # A record the profile hid comes back whatever the user added to it since.
        if not ours(record) and not (supported and options.get(PROFILE_HIDDEN)):
            continue
        if supported:
            # An unreliable field (quality 1: adapters such as EasyControl zero-fill it)
            # stays disabled by default; it is only shown (unhidden) again.
            enable = not off_by_default(index)  # 1.4.2 (P7): also a raw field that is off by default
            if options.get(PROFILE_HIDDEN) or options.get(PLACEHOLDER) or (
                    record.disabled_by is _INTEGRATION and enable):
                # Only what this integration did is undone (never the user's own disable or hide).
                unhide = {"hidden_by": None} if record.hidden_by is _HIDDEN else {}
                if enable and record.disabled_by is _INTEGRATION:
                    # Enabling makes Home Assistant reload the entry: rate limited.
                    if limiter is not None and not limiter.allowed():
                        held = True  # held back: the next batch after the hour
                        continue
                    registry.async_update_entity(record.entity_id, disabled_by=None, **unhide)
                    shown.append(record.entity_id)
                elif unhide:
                    registry.async_update_entity(record.entity_id, **unhide)
                registry.async_update_entity_options(record.entity_id, DOMAIN, {
                    k: v for k, v in options.items() if k not in (PROFILE_HIDDEN, PLACEHOLDER)})
            continue
        if not profile_hides(cache, members) or renamed_id(record) or kept & set(members):
            continue  # still reported, or the user gave it an entity_id of their own
        gone.add(record.unique_id)
        if not options.get(REPORTED):
            registry.async_remove(record.entity_id)
            removed.append(record.entity_id)
        elif record.disabled_by is None or record.hidden_by is None or not options.get(PROFILE_HIDDEN):
            registry.async_update_entity(record.entity_id, disabled_by=_INTEGRATION, hidden_by=_HIDDEN)
            registry.async_update_entity_options(record.entity_id, DOMAIN, {**options, PROFILE_HIDDEN: True})
            hidden.append(record.entity_id)
    if removed or hidden:
        _LOGGER.info("Boiler profile: removed %d and hid %d Emthera boiler entities this boiler has "
                     "no sensor for or never reports: %s", len(removed), len(hidden),
                     ", ".join(sorted(removed + hidden)))
    if limiter is not None:
        if shown:
            limiter.used()
        limiter.pending = held  # nothing held back: no more passes for it
    if shown:
        _LOGGER.info("Boiler profile: %d Emthera boiler entities are reported again and shown: %s",
                     len(shown), ", ".join(sorted(shown)))
    return frozenset(gone)


# Registry option (under our domain): the one-time 1.4.2 migration (P7) looked at this raw field's record.
RAW_OFF_DONE = "raw_off_by_default_v1"


def disable_raw_once(hass, entry, prefix):
    """1.4.2 (P7): "Boiler status bits (raw)" was the only raw field enabled by default. New records are created
    disabled now; an existing record that is enabled is disabled once (by the integration), marked RAW_OFF_DONE so
    a user who enables it again keeps it. Home Assistant cannot tell whether the user enabled it before, so every
    enabled record is disabled once (the release notes say so). The dashboard's "Raw boiler data" section goes with
    it (dashboard: a disabled entity is no entry). Returns the entity IDs it disabled."""
    registry = er.async_get(hass)
    disabled = []
    for name in sorted(RAW_OFF_BY_DEFAULT):
        index = INDEX_BY_NAME.get(name)
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, index)) if index is not None else None
        record = registry.async_get(entity_id) if entity_id is not None else None
        if record is None or record.config_entry_id != entry.entry_id:
            continue
        options = record.options.get(DOMAIN, {})
        if options.get(RAW_OFF_DONE):
            continue
        if record.disabled_by is None:
            registry.async_update_entity(entity_id, disabled_by=_INTEGRATION)
            disabled.append(entity_id)
        registry.async_update_entity_options(entity_id, DOMAIN, {**options, RAW_OFF_DONE: True})
    if disabled:
        _LOGGER.info("Emthera 1.4.2: raw boiler values are off by default now; disabled %s (enable it again "
                     "under its entity settings if you use it)", ", ".join(disabled))
    return disabled


def mark_placeholders(hass, prefix, indexes):
    """Mark the new disabled records of not-reported values (PLACEHOLDER); the
    indexes whose record does not exist yet are returned, retried later."""
    registry = er.async_get(hass)
    pending = set()
    for index in indexes:
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, index))
        if entity_id is None:
            pending.add(index)
            continue
        options = registry.async_get(entity_id).options.get(DOMAIN, {})
        if not options.get(REPORTED) and not options.get(PLACEHOLDER):
            registry.async_update_entity_options(entity_id, DOMAIN, {**options, PLACEHOLDER: True})
    return pending


async def async_setup_boiler_fields(hass, entry, async_add_entities):
    state = hass.data[DOMAIN][entry.entry_id]
    runtime = state["v1_runtime"]
    connection = state.get("v1_connection")
    if runtime.enabled and connection is not None and connection.client is not None:
        client, add_listener = connection.client, runtime.add_listener
    else:
        # No running link (shadow off, Connect E32 not finished): the retained
        # boiler values of E32 beta.19 still show (product entries with a connected E32).
        from .room_plan import has_room_plan
        if not has_room_plan(entry):
            return
        client = await async_retained_source(hass, entry, state)
        add_listener = client.add_listener
    prefix = entry.data[CONF_TOPIC_PREFIX]
    disable_raw_once(hass, entry, prefix)  # 1.4.2 (P7): before any entity of this run is added
    translated = await hass.async_add_executor_job(translated_fields)
    entities = []
    last_profile = None
    limiter = reenable_limiter(hass, entry)
    unconfirmed = set()
    placeholders = set()
    # The hot water flow's raw values seen in this run (LIVE_FLOW): two different ones mean it moves.
    flow_values = {}
    own = OwnWaterFields(hass, entry, prefix, state)  # 1.4.14: the owner's own sensors on the supply and the return
    # One evaluation per pass, shared by every entity of it (client.ready costs ~1 ms).
    shared = {"valid": False, "live": False}

    def unloading():
        """The entry is unloading (heating_link.HeatingHub.close): a value entity added now would outlive its
        platform and block the next setup's entity with the same unique ID."""
        return getattr(state.get("heating_hub"), "closed", False)

    def refresh():
        nonlocal unconfirmed, placeholders, last_profile
        if unloading():
            return
        # A field (Classic or catalog) gets its entity only after its first real
        # value, like the BLE sensors: a boiler never shows rows it does not report.
        # Once created, an entity stays for this run even if a new session resets the cache.
        # One entity per physical value (F28): an EMS+ field and its Classic twin
        # share it, under the unique ID the registry already has.
        # The boiler profile (fw/config/boiler_profile) refines this: a value the
        # boiler has (supported) gets its entity at once and is shown again; one it
        # has no sensor for (not fitted) or never reports (not reported, once the
        # profile settled) never gets one, and its record goes or is hidden
        # (apply_boiler_profile). Unknown values wait for the profile or a real
        # value. Without a profile (older firmware) nothing changes.
        cache = client.boiler_fields
        if cache.field_profile is not None and (cache.profile_sequence != last_profile
                                                or limiter.pending and limiter.allowed()):
            last_profile = cache.profile_sequence
            removed = apply_boiler_profile(hass, entry, prefix, cache, limiter, own.kept())
            if removed:
                entities[:] = [entity for entity in entities if entity.unique_id not in removed]
        gone = own.drop(entities, cache)
        if gone:
            entities[:] = [entity for entity in entities if entity.unique_id not in gone]
        known = {member for entity in entities for member in entity.members}
        new = []
        registry = None
        for index in (INDEXES if client.boiler_fields_supported else ()):
            if live_flow_field(index, cache) and (record := cache.records.get(index)) and record[0][2] is not None:
                seen = flow_values.setdefault(index, set())
                if len(seen) < 2:
                    seen.add(record[0][1])
        moving = {index for index, seen in flow_values.items() if len(seen) > 1}
        for index in sorted(moving & {entity.index for entity in entities if not entity.added}):
            show_live_flow(hass, prefix, index)
        for index in INDEXES if client.boiler_fields_supported else ():
            if index in known:
                continue
            members = concept(index)
            known.update(members)
            reporting = {member for member in members if plausible(cache, member)}
            if not reporting:
                # 1.4.5: the hot water flow's 0 (no tap) is no evidence on its own, but an enabled record proves this
                # boiler measures it (it moved once): its entity comes back with the first report after a restart,
                # never an "Unavailable" record until the next tap.
                registry = registry or er.async_get(hass)
                reporting = {member for member in members if live_flow_field(member, cache) and observed(cache, member)
                             and kept_flow_record(registry, prefix, member)}
            state = cache.concept_state(members)
            placeholder = False
            by_sensor = not reporting and state != "supported" and own.wanted(members)
            if by_sensor:
                pass  # the boiler has no value here, the owner's sensor does (own_water.py)
            elif not reporting and state in ("not_fitted", "not_reported"):
                # Never a new entity; only a record the user customised stays and says why it has no value.
                registry = registry or er.async_get(hass)
                records = [registry.async_get(entity_id) for entity_id in (
                    registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, member))
                    for member in members) if entity_id is not None]
                if not any(record is not None and not ours(record) for record in records):
                    continue
            elif not reporting and state != "supported":
                continue
            registry = registry or er.async_get(hass)
            preferred = reporting or {member for member in members if cache.field_state(member) == "supported"}
            chosen = holder(registry, prefix, members, preferred)
            live = False
            if live_flow_field(chosen, cache):
                # The hot water flow: a record keeps its own state (1.4.3's hidden one is shown once); without one,
                # only a flow that moves.
                if registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(prefix, chosen)) is None:
                    if chosen not in moving:
                        continue
                    live = True
                else:
                    unhide_live_flow(hass, prefix, chosen)
            entity = BoilerFieldEntity(prefix, client, chosen, translated, placeholder=placeholder, shared=shared,
                                       live=live, water=own)
            entity.confirmed = bool(reporting) or state == "supported"
            entity.by_sensor = by_sensor
            new.append(entity)
        for entity in entities:
            # A placeholder (or a kept not-fitted record) whose value arrived after all.
            if not entity.confirmed and any(plausible(cache, member) for member in entity.members):
                entity.confirmed = True
                unconfirmed.add(entity.index)
        if new:
            entities.extend(new)
            unconfirmed |= {entity.index for entity in new if entity.confirmed}
            placeholders |= {entity.index for entity in new if entity.placeholder}
            from .product import is_product
            if is_product(entry):
                from .ems_devices import boiler_device_info, ensure_boiler_device
                from .installation_group import ensure_installation_group
                group = ensure_installation_group(hass, entry)
                # On the boiler device (1.1.1, V12-26): only the device changes; unique ID, entity ID and history stay.
                ensure_boiler_device(hass, entry, group)
                for entity in new:
                    entity._attr_device_info = boiler_device_info(prefix)
                async_add_entities(new, config_subentry_id=group)
            else:
                async_add_entities(new)
        else:
            if unconfirmed:
                unconfirmed = confirm_reported(hass, prefix, unconfirmed, cache)
            if placeholders:
                placeholders = mark_placeholders(hass, prefix, placeholders)
        own.mark(entities)
        # Only entities that are in Home Assistant now (never a disabled or removed
        # one) and whose state really changed are written: (available, value, reason).
        shared.update(valid=True, live=boiler_values_live(client))
        try:
            for entity in entities:
                entity.evaluate()
                if not entity.added:
                    continue
                signature = entity.signature()
                if signature != entity.written:
                    entity.written = signature
                    entity.async_write_ha_state()
        finally:
            shared["valid"] = False
            for entity in entities:
                entity.evaluate()

    @callback
    def check_stale(_now=None):
        # Retained values stay usable while the E32 is alive: three missed
        # heartbeats (or offline) make them unavailable without a new message.
        refresh()
    entry.async_on_unload(add_listener(refresh))
    entry.async_on_unload(async_track_time_interval(hass, check_stale, STALE_CHECK))
    refresh()
    entry.async_on_unload(own.follow(refresh))


def water_side(members):
    """The pipe (own_water.FIELDS) of a boiler field and its twins, or None for every other field."""
    from .own_water import FIELDS
    return next((FIELDS[spec(member)[0]] for member in members if spec(member)[0] in FIELDS), None)


# Registry option (under our domain): this record was made for the owner's own sensor; the boiler has no such value.
BY_SENSOR = "own_water"


class OwnWaterFields:
    """The supply and the return while the owner chose a sensor of his own for them (1.4.14, own_water.py).

    Their entities keep their name, unique ID and history and give the value that counts. A boiler without a return gets
    that entity once the owner's sensor gives a value, and loses it again when the choice goes: never a row that stays
    "unknown" or "unavailable". Home Assistant remembers what the user did to a removed record for when it returns.
    """

    def __init__(self, hass, entry, prefix, state):
        self.hass, self.entry, self.prefix, self._state = hass, entry, prefix, state
        self._seen = None

    @property
    def hub(self):
        return self._state.get("heating_hub")

    def shown(self, side):
        from .own_water import shown
        return shown(self.hub, side) if self.hub is not None else None

    def attributes(self, side):
        from .own_water import attributes
        return attributes(self.hass, self.hub, side) if self.hub is not None else {}

    def _chosen(self, side):
        from .own_water import is_chosen
        return is_chosen(self.hub, side)

    def kept(self):
        """The field indexes the boiler profile leaves alone: a pipe with a sensor, or where that is not known yet."""
        from .own_water import FIELDS
        found = set()
        for name, side in FIELDS.items():
            index = INDEX_BY_NAME[name]
            if self._chosen(side) or self._chosen(side) is None and self._marked(index):
                found.update(concept(index))
        return frozenset(found)

    def _record(self, index):
        registry = er.async_get(self.hass)
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, field_unique_id(self.prefix, index))
        return registry.async_get(entity_id) if entity_id is not None else None

    def _marked(self, index):
        record = self._record(index)
        return record is not None and record.options.get(DOMAIN, {}).get(BY_SENSOR) is True

    def wanted(self, members):
        """An entity for a pipe the boiler does not measure: its sensor gives a value, or it was there before (a restart)."""
        side = water_side(members)
        if side is None or self._chosen(side) is False:  # taken away: the Hub's last value may still stand for a moment
            return False
        return self.shown(side) is not None or any(self._marked(m) for m in members)

    def drop(self, entities, cache):
        """The unique IDs of the records made for a sensor that is no longer chosen, removed; a boiler that has the value
        after all keeps its record."""
        from .own_water import FIELDS
        gone = set()
        for name, side in FIELDS.items():
            if self._chosen(side) is not False:
                continue
            members = concept(INDEX_BY_NAME[name])
            for index in members:
                record = self._record(index)
                if record is None or not (self._marked(index) or any(e.by_sensor and e.index == index for e in entities)):
                    continue
                if cache.concept_state(members) == "supported" or any(plausible(cache, member) for member in members):
                    options = {k: v for k, v in record.options.get(DOMAIN, {}).items() if k != BY_SENSOR}
                    er.async_get(self.hass).async_update_entity_options(record.entity_id, DOMAIN, options)
                    for entity in entities:
                        if entity.unique_id == record.unique_id:
                            entity.by_sensor = False
                    continue
                gone.add(record.unique_id)
                er.async_get(self.hass).async_remove(record.entity_id)
        return gone

    def mark(self, entities):
        """Remember on the record that it was made for the sensor (once Home Assistant has it)."""
        for entity in entities:
            if entity.by_sensor and not self._marked(entity.index) and (record := self._record(entity.index)) is not None:
                er.async_get(self.hass).async_update_entity_options(
                    record.entity_id, DOMAIN, {**record.options.get(DOMAIN, {}), BY_SENSOR: True})

    def follow(self, refresh):
        """refresh() once what the Hub says of the water changed; not on its every message."""
        from .own_water import current
        if self.hub is None:
            from .room_plan import has_room_plan
            if not has_room_plan(self.entry):
                return lambda: None
            from .heating_link import heating_hub
            heating_hub(self.hass, self.entry)

        @callback
        def changed():
            seen = (current(self.hub), self.hub.water_chosen, self.hub.water_supported)
            if seen != self._seen:
                self._seen = seen
                refresh()
        remove = self.hub.add_listener(changed)
        changed()
        return remove


# How a whole-number code is shown: the state is a word that Home Assistant translates (entity.sensor.field_<id>.state).
# The raw Classic values as the E32 decodes them (ClassicBoilerMonitor), named as in the EMS-ESP entity list.
# Only fields without statistics (no state class, no unit) are shown this way, so recorded history keeps its
# meaning and no statistics change; the raw number stays in the raw_value attribute.
ON_OFF = "on_off"
MAINTENANCE = "maintenance"
CODE_STATES = {
    "configured_dhw_comfort_mode": {0x00: "hot", 0xD8: "eco", 0xEC: "intelligent"},  # 0x33 byte 9
    "configured_dhw_charge_type": {0: "charge_pump", 1: "three_way_valve"},           # 0x33 byte 10 bit 0
    "configured_dhw_circulation_mode": {0: "off", 1: "1x3min", 2: "2x3min", 3: "3x3min", 4: "4x3min",
                                        5: "5x3min", 6: "6x3min", 7: "continuous"},   # 0x33 byte 7
    "reported_dhw_type": {0: "off", 1: "flow", 2: "buffered_flow", 3: "buffer", 4: "layered_buffer"},  # 0x34 byte 8
    "configured_pump_mode": {0: "proportional", 1: "delta_p_1", 2: "delta_p_2", 3: "delta_p_3",
                             4: "delta_p_4"},                                         # 0x16 byte 11
}


def presentation(index):
    """ON_OFF, MAINTENANCE, the code table of the field, or None (a number)."""
    members = concept(index)
    if all(spec(member)[1] == "bool" for member in members):
        return ON_OFF
    name = spec(index)[0]
    if len(members) == 1 and name == "maintenance_message":
        return MAINTENANCE
    return CODE_STATES.get(name) if len(members) == 1 else None


def shown_value(kind, raw):
    """The state for raw value ``raw`` of a field shown as ``kind`` (see presentation)."""
    if kind == ON_OFF:
        return "on" if raw else "off"
    if kind == MAINTENANCE:
        return "none" if raw == 0 else f"H{raw:02d}"  # EMS-ESP's maintenance message format
    return kind.get(raw, str(raw))  # an unknown code: its number in every language (raw_value has it too)


# Service details that stay with the status group on the Boiler view, but are no everyday value.
SERVICE_FIELDS = frozenset({"service_number", "ionisation_current", "plus_flame_current"})


def secondary_field(name):
    """A boiler value for the Diagnostic part of the device page: a boiler setting, a counter, the
    thermostat on the bus, a fault history or a service detail (the Boiler view's groups, dashboard.py)."""
    from .dashboard import boiler_group
    return (boiler_group(name) in ("settings", "counters", "thermostat") or name in SERVICE_FIELDS
            or name.startswith("last_"))


class BoilerFieldEntity(SensorEntity):
    _attr_should_poll = False
    _attr_has_entity_name = True
    # Diagnostics that change with every sample: shown, not recorded with each state.
    _unrecorded_attributes = frozenset({"source_observed_at_ms", "age_basis", "raw_divisor", "source_ttl_ms",
                                        "protocol_profile", "source_fields", "last_read", "boiler_temperature"})

    def __init__(self, prefix, client, index, translated=None, placeholder=False, shared=None, live=False, water=None):
        # shared: the setup's per-pass evaluation (whether the values may show at all).
        self._shared = shared
        self._source = None  # this pass's source, while shared["valid"]
        # In Home Assistant now (added, not yet removed or disabled), and the last written state.
        self.added = False
        self.written = None
        # index: the field whose unique ID (so entity ID and history) this entity
        # keeps; members: every field that carries the same physical value.
        self.client, self.index = client, index
        self.members = concept(index)
        # 1.4.14: the pipe whose value this is (own_water.FIELDS) when the owner may have a sensor on it; by_sensor: made for
        # that sensor, the boiler has no such value.
        self._water, self.side, self.by_sensor = water, water_side(self.members) if water is not None else None, False
        # placeholder: made, disabled, for a value the boiler profile lists as not
        # reported; confirmed: its REPORTED mark is (being) set.
        self.placeholder, self.confirmed = placeholder, not placeholder
        name, unit, _, _ = spec(index)
        self._attr_unique_id = field_unique_id(prefix, index)
        # Named in English and Dutch by translation key; the unique ID (and so the
        # entity ID) is unchanged. A field newer than the translations it ships
        # with keeps an English name made from its id.
        shown = concept_name(index)
        self._attr_translation_key = translation_key(shown)
        if translated is not None and shown not in translated:
            self._attr_name = ("Boiler " + shown.replace("_", " ") if INDEX_BY_NAME[shown] < CATALOG_BASE
                               else shown.replace("_", " ").capitalize())
        # boiler.fields.v3: the values of an OpenTherm boiler. Its status bits and counters are real values (the boiler
        # reports them itself, not a byte an adapter fills with zero), so nothing is disabled, hidden or "never
        # counted" for it, and a counter keeps statistics.
        self._opentherm = bool(getattr(getattr(client, "boiler_fields", None), "opentherm", False))
        if self._opentherm and shown in OT_NAMES:
            self._attr_translation_key = OT_NAMES[shown]  # a real reading, not a raw bit: "Burner on", not "Burner bit (raw)"
        if off_by_default(index) and not self._opentherm:  # quality 1, or (1.4.2, P7) a raw field that is off by default
            self._attr_entity_registry_enabled_default = False
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        elif secondary_field(shown):
            # On the device page under Diagnostic, so the everyday values (temperatures, burner power,
            # pressure, display code) stay on top. Same unique ID: the registry entry follows on the next start.
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if placeholder:
            self._attr_entity_registry_enabled_default = False
        if live:  # LIVE_FLOW: a hot water flow that moves is measured: on
            self._attr_entity_registry_enabled_default = True
        if live_flow_field(index) and not self._opentherm:
            # 1.4.5: with the hot water values, never under Diagnostic (also an existing record: the registry follows).
            self._attr_entity_category = None
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN,prefix)})
        self._attr_native_unit_of_measurement = {"degC":"°C", "uA":"µA"}.get(unit,unit)
        if unit in ("bool", "bits", "text", "code", "starts"):
            self._attr_native_unit_of_measurement = None
        # On/off and known codes as words (see presentation); never for a field with statistics.
        self._presentation = presentation(index) if name not in CATALOG_COUNTERS else None
        # A display or error code: the state stays the raw code; its meaning, severity and
        # advice for this boiler are attributes (display_codes.py).
        from .display_codes import CODE_FIELDS
        self._cause_index = INDEX_BY_NAME.get(CODE_FIELDS[name]) if name in CODE_FIELDS else None
        self._code_field = name in CODE_FIELDS
        # The service number (cause code): 0 is none. Adapters such as the Bosch EasyControl Adapter pass none and
        # send 0, which would read as a service number "0" (R-L-01): unknown, with not_reported.
        self._cause_number = shown == "service_number"
        # A boiler counter that has read 0 since the first value: behind an adapter such as the Bosch EasyControl
        # the boiler's own counters are never filled in, and the E32's boiler profile counts a table counter's 0
        # as a value. Unknown (with not_reported) until it counts; once it did, every value shows.
        self._counter = not self._opentherm and any(lifetime_counter(spec(member)[0]) for member in self.members)
        self._counted = False
        # Other whole numbers on the wire (counts, minutes, %, state bits): "9" and "37 %", not "9.0" and
        # "37.0 %"; only when every wire family of the value sends whole numbers.
        if (self._presentation is None and unit != "text"
                and all(spec(member)[2] == 1 for member in self.members)):
            self._attr_suggested_display_precision = 0
        if unit == "degC":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
        # Table counters (EMS u24) keep statistics; the unqualified v1 OEM
        # counters and settings do not. No new energy identity.
        if name in CATALOG_COUNTERS or (self._opentherm and lifetime_counter(name)):
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
            if unit == "min":
                self._attr_device_class = SensorDeviceClass.DURATION

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.added, self.written = True, None

    async def async_will_remove_from_hass(self):
        # Also when the user or the boiler profile disables it: no writes from now on.
        self.added = False
        await super().async_will_remove_from_hass()

    def evaluate(self):
        """Forget this pass's cached source (the setup's refresh calls it per pass)."""
        self._source = None

    def _live(self):
        shared = self._shared
        return shared["live"] if shared is not None and shared["valid"] else boiler_values_live(self.client)

    def signature(self):
        """What a state write would change: availability, value and why there is none."""
        available = self.available
        value = self.native_value if available else None
        _, reading = self.source
        code = self.code_description()
        return (available, value, reading["availability_reason"] if reading else None, tuple(sorted(self._source_attributes().items())),
                tuple(sorted(code.items())) if code else None)

    def code_description(self):
        """What the display or error code means on this boiler (display_codes.describe); None otherwise."""
        if not self._code_field or not self.available:
            return None
        value = self.native_value
        if value is None:
            return None
        cache = self.client.boiler_fields
        cause = None
        if self._cause_index is not None:
            reading = cache.reading(self._cause_index, self.client.clock())
            cause = reading["raw"] if reading and reading["usable"] else None
        from .display_codes import describe
        language = self.hass.config.language if self.hass is not None else "en"
        return describe(value, cause, cache.display_model, language)

    @property
    def source(self):
        """(field index, reading) the value comes from: the freshest usable member,
        else this entity's own field, whose reading explains why there is no value."""
        shared = self._shared
        if self._source is not None and shared is not None and shared["valid"]:
            return self._source
        self._source = self._find_source()
        return self._source

    def _find_source(self):
        cache, now = self.client.boiler_fields, self.client.clock()
        readings = [(index, cache.reading(index, now)) for index in self.members]
        usable = [(index, value) for index, value in readings if value and value["usable"]]
        if usable:
            return max(usable, key=lambda item: item[1]["observed_at_ms"])  # ties: preference order
        own = dict(readings).get(self.index)
        if own is not None:
            return self.index, own
        return next(((index, value) for index, value in readings if value), (self.index, None))

    @property
    def reading(self):
        return self.source[1]

    def _own(self):
        """The °C of the owner's own sensor on this pipe while it counts, else None (own_water.shown)."""
        return self._water.shown(self.side) if self.side is not None else None

    def _source_attributes(self):
        return self._water.attributes(self.side) if self.side is not None else {}

    @property
    def available(self):
        if self._own() is not None:
            return True
        cache = self.client.boiler_fields
        if cache.state_mode:
            # Retained state (E32 beta.19): unavailable only while the E32 itself is
            # offline or silent; a value it has none of now reads unknown.
            return cache.alive(self.client.clock())
        value = self.reading
        return bool(self._live() and value and value["usable"])

    @property
    def native_value(self):
        if (own := self._own()) is not None:
            return own
        if not self.available:
            return None
        index, value = self.source
        if not value or not value["usable"]:
            return None
        raw = value["raw"]
        name, unit, divisor, _ = spec(index)
        if self._never_counted(raw) or self._no_cause(raw):
            return None
        if unit == "text":
            from .boiler_fields import text_value
            return text_value(index, raw)  # two characters, three for the EMS+ status display code
        if self._presentation is not None:
            return shown_value(self._presentation, raw)
        # A whole number on the wire stays one: Home Assistant shows a state without a unit as written, and
        # raw / 1 read "Service number 200.0" and "Boiler state bits (raw) 11.0".
        return raw if divisor == 1 else raw / divisor

    def _never_counted(self, raw):
        """True for a boiler counter that has read 0 since its first value (not reported by the boiler)."""
        if not self._counter or self._counted:
            return False
        if raw != 0:
            self._counted = True
            return False
        return True

    def _no_cause(self, raw):
        """True for a service number of 0: no service number (display_codes.describe reads it so too)."""
        return self._cause_number and raw == 0

    def _code_attributes(self):
        if not self._code_field:
            return {}
        from .display_codes import attributes
        return attributes(self.code_description())

    def _read_attributes(self, index, usable):
        """A setting the boiler reports only on request (read at start-up and every six hours): its value stays until
        the next reading, and when it was last read (UTC) is shown with it."""
        if not request_only(index):
            return {}
        age = self.client.boiler_fields.source_age_ms(index, self.client.clock()) if usable else None
        read = (dt_util.utcnow() - timedelta(milliseconds=age)).replace(microsecond=0) if age is not None else None
        return {"request_only": True, "last_read": read.isoformat() if read is not None else None}

    @property
    def extra_state_attributes(self):
        index, value = self.source
        name, unit, divisor, ttl = spec(index)
        profile = self.client.boiler_fields.concept_state(self.members)
        usable = bool(value and value["usable"])
        # The number behind a word (on/off, a code), and state bits also in hex ("0x09").
        raw = ({"raw_value": value["raw"]} if usable and self._presentation is not None else {}) | (
            {"hex": f"0x{value['raw']:02X}"} if usable and unit == "bits" else {})
        live = self._live()
        never = usable and (self._never_counted(value["raw"]) or self._no_cause(value["raw"]))
        reason = ("not_reported" if never else
                  "session_unavailable" if not live and not self.client.ready else
                  "capability_unavailable" if not live else
                  "not_fitted" if profile == "not_fitted" and not (value and value["usable"]) else
                  "not_reported" if profile == "not_reported" and not (value and value["usable"]) else
                  value["availability_reason"] if value else "not_received")
        return {"data_role":"read_only_boiler_field", "control_qualified":False,
                "field_name":name, "raw_divisor":divisor, "source_ttl_ms":ttl,
                **self._read_attributes(index, usable),
                **({"not_reported": True} if never else {}),
                "measurement_state":value["measurement_state"] if value else "unknown",
                "availability_reason":reason,
                "age_basis":"snapshot_plus_elapsed",   # a code word with words in the translations
                "quality":({0:"reported",1:"unreliable",2:"inferred"}.get(value["quality"]) if value else "unknown"),
                "source_type":value["source_type"] if value else None,
                "source_observed_at_ms":value["observed_at_ms"] if value else None,
                "protocol_profile":self.client.boiler_fields.profile,
                **({"boiler_profile":profile} if profile is not None else {}),
                **raw,
                **self._code_attributes(),
                **self._source_attributes(),
                **({"source_protocol":"opentherm"} if self._opentherm else
                   {"source_protocol":"ems_classic" if index < CATALOG_BASE else "ems_plus",
                    "source_fields":[spec(member)[0] for member in self.members]}
                   if len(self.members) > 1 else {})}
